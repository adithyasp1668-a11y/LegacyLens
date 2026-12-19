"""Bounded decision-tree compiler. Never execute unparsed source."""

import itertools
import keyword
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

NAME = r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*"
OPS = {"=": "==", "<>": "!=", "<": "<", ">": ">", "<=": "<=", ">=": ">="}
WORDS = {
    "=": "equals",
    "<>": "differs from",
    "<": "is below",
    ">": "exceeds",
    "<=": "is at most",
    ">=": "is at least",
}


def identifier(name):
    value = name.lower().removeprefix("ws-").replace("-", "_")
    if not value.isidentifier() or keyword.iskeyword(value) or len(name) > 30:
        raise ValueError("Choose a shorter, non-reserved identifier for " + name)
    return value


class Module:
    def __init__(self, source):
        if not source.isascii() or len(source) > 8000 or len(source.splitlines()) > 120:
            raise ValueError("Use a free-format ASCII module up to 120 lines and 8 KB.")
        self.source = source
        self.lines = [
            (i, s.strip()) for i, s in enumerate(source.splitlines(), 1) if s.strip()
        ]
        self.pos = 0
        self.code, self.rules, self.shape = [], [], []
        self.take("IDENTIFICATION DIVISION[.]")
        self.name = identifier(self.take("PROGRAM-ID[.] (" + NAME + ")[.]")[1])
        self.take("DATA DIVISION[.]")
        self.take("WORKING-STORAGE SECTION[.]")
        fields = {}
        while self.peek().upper().startswith("01 "):
            m = self.take(r"01 (" + NAME + r") PIC 9\(([1-8])\)[.]")
            fields[m[1].upper()] = 10 ** int(m[2]) - 1
        self.take("PROCEDURE DIVISION[.]")
        start = self.number()
        names = []
        while self.peek().upper().startswith("ACCEPT "):
            line = self.take(
                r"(?:ACCEPT " + NAME + r")(?: ACCEPT " + NAME + r"){0,2}[.]?"
            )[0]
            names.extend(line.upper().rstrip(".").split()[1::2])
        if (
            not 1 <= len(names) <= 3
            or set(names) != set(fields)
            or len(names) != len(fields)
        ):
            raise ValueError(
                "Declare 1–3 unsigned PIC fields and ACCEPT each exactly once."
            )
        self.inputs = [identifier(n) for n in names]
        self.limits = [fields[n] for n in names]
        if len(set(self.inputs)) != len(names):
            raise ValueError("Input names must be distinct.")
        self.points = {n: {0, fields[n]} for n in names}
        self.emit(
            "def " + self.name + "(" + ", ".join(self.inputs) + "):",
            start,
            "Read " + ", ".join(self.inputs),
        )
        self.branch(1, [])
        self.take("STOP RUN[.]")
        if self.peek():
            raise ValueError("Unexpected statements after STOP RUN.")
        self.python = "\n".join(self.code)
        self.cases = list(itertools.product(*(sorted(self.points[n]) for n in names)))
        if len(self.cases) > 150:
            raise ValueError(
                "Boundary grid exceeds 150 cases. Reduce the number of conditions."
            )

    def number(self):
        return (
            self.lines[self.pos][0]
            if self.pos < len(self.lines)
            else len(self.source.splitlines()) + 1
        )

    def peek(self):
        return self.lines[self.pos][1] if self.pos < len(self.lines) else ""

    def take(self, pattern):
        match = re.fullmatch(pattern, self.peek(), re.I | re.ASCII)
        if not match:
            raise ValueError(
                f"Unsupported syntax at COBOL line {self.number()}. See Guide for the supported format."
            )
        self.pos += 1
        return match

    def emit(self, code, start, rule, pattern=None):
        self.code.append(code)
        self.shape.append(pattern or re.escape(code))
        self.rules.append(
            dict(
                start=start,
                end=self.lines[self.pos - 1][0],
                python=len(self.code),
                rule=rule,
            )
        )

    def branch(self, depth, path):
        start = self.number()
        pad = "    " * depth
        if depth > 1 and self.peek().upper().startswith("DISPLAY "):
            label = self.take('DISPLAY "([A-Z0-9][A-Z0-9 _-]{0,39})"')[1]
            self.emit(
                pad + 'return "' + label + '"',
                start,
                " → ".join(path + [label]),
                pad + r'return "[A-Za-z0-9][A-Za-z0-9 _-]{0,39}"',
            )
            return
        if depth > 4:
            raise ValueError("At most four nested decisions are supported.")
        code = pattern = pad + "if "
        meaning = ""
        for index in range(4):
            prefix = "(IF)" if index == 0 else "(AND|OR)"
            m = self.take(
                prefix + " (" + NAME + ") (>=|<=|<>|=|>|<) (0|[1-9][0-9]{0,7})"
            )
            name, op, n = m[2].upper(), m[3], int(m[4])
            if name not in self.points or n > max(self.points[name]):
                raise ValueError(
                    f"Unknown field or out-of-range threshold at line {self.lines[self.pos - 1][0]}."
                )
            limit = max(self.points[name])
            self.points[name].update({max(0, n - 1), n, min(limit, n + 1)})
            if index:
                join = " " + m[1].lower() + " "
                code += join
                meaning += join
                pattern += " (?:and|or) "
            field = identifier(name)
            code += f"{field} {OPS[op]} {n}"
            meaning += f"{field} {WORDS[op]} {n}"
            pattern += field + r" (?:==|!=|>=|<=|>|<) (?:0|[1-9][0-9]{0,7})"
            if not self.peek().upper().startswith(("AND ", "OR ")):
                break
        self.emit(code + ":", start, meaning, pattern + ":")
        self.branch(depth + 1, path + [meaning])
        start = self.number()
        self.take("ELSE")
        self.emit(pad + "else:", start, "Otherwise")
        self.branch(depth + 1, path + ["Otherwise (" + meaning + ")"])
        self.take("END-IF[.]?" if depth == 1 else "END-IF")

    def validate(self, candidate):
        lines = candidate.split("\n")
        if len(lines) != len(self.shape):
            raise ValueError(
                "Retain the function structure. Use Local translation to rebuild it."
            )
        for i, (line, pattern) in enumerate(zip(lines, self.shape), 1):
            if not re.fullmatch(pattern, line):
                raise ValueError(
                    f"Invalid Python line {i}. Edit comparisons, connectors or output labels only."
                )

    def verify(self, candidate, extra=()):
        self.validate(candidate)
        start = time.monotonic()
        if not isinstance(extra, list) and extra != () or len(extra) > 20:
            raise ValueError("Supply up to 20 extra cases.")
        cases = self.cases.copy()
        for row in extra:
            if (
                not isinstance(row, list)
                or len(row) != len(self.inputs)
                or any(
                    type(x) != int or not 0 <= x <= limit
                    for x, limit in zip(row, self.limits)
                )
            ):
                raise ValueError("Each test needs one in-range integer per field.")
            if tuple(row) not in cases:
                cases.append(tuple(row))
        with tempfile.TemporaryDirectory() as tmp:

            def execute(args, stdin=""):
                if time.monotonic() - start > 35:
                    raise ValueError("Verification timed out.")
                result = subprocess.run(
                    args,
                    input=stdin,
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                if result.returncode:
                    raise ValueError(
                        "Execution failed. Check COBOL reserved names and compiler installation."
                    )
                return result.stdout.strip()

            Path(tmp, "source.cob").write_text(self.source + "\n")
            execute(["cobc", "-free", "-x", "-o", "original", "source.cob"])
            original = [
                execute(["./original"], "\n".join(map(str, row)) + "\n")
                for row in cases
            ]
            script = (
                candidate
                + "\nfor _row in "
                + repr(cases)
                + ": _emit("
                + self.name
                + "(*_row))"
            )
            actual = execute(
                [sys.executable, "-I", "-S", "-c", "_emit=print\n" + script]
            ).splitlines()
            if len(actual) != len(cases):
                raise ValueError("Incomplete Python results")
        rows = [
            dict(inputs=row, original=a, actual=b, ok=a == b)
            for row, a, b in zip(cases, original, actual)
        ]
        differences = [
            i
            for i, (a, b) in enumerate(zip(self.code, candidate.splitlines()), 1)
            if a != b
        ]
        return dict(
            rows=rows,
            differences=differences,
            ms=round(1000 * (time.monotonic() - start)),
            rules=self.rules,
            fields=self.inputs,
            limits=self.limits,
            name=self.name,
            generated=len(self.cases),
        )
