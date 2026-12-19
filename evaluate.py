"""Reproduce all bundled local runs. Redirect stdout to save JSON."""

import json
from server import SAMPLES, DRAFT, Module


def evaluate():
    reports = []
    for name, source in SAMPLES.items():
        module = Module(source)
        options = [("local", module.python)]
        if name == "loan_check":
            options.insert(0, ("handwritten faulty draft", DRAFT))
        for method, code in options:
            result = module.verify(code)
            rows = result["rows"]
            reports.append(
                dict(
                    sample=name,
                    method=method,
                    passed=sum(r["ok"] for r in rows),
                    total=len(rows),
                    source=source,
                    candidate=code,
                    **result,
                )
            )
    return reports


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
