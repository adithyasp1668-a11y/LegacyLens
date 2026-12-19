from engine import Module
import io, zipfile
import json
import os
import re
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent.resolve()
SOURCE = (ROOT / "loan_check.cob").read_text().strip()
DRAFT = (ROOT / "draft.py").read_text().strip()


SAMPLES = {
    p.stem: p.read_text().strip()
    for p in (ROOT / "loan_check.cob", ROOT / "shipping.cob", ROOT / "discount.cob")
}


def verify(source, candidate):
    return Module(source).verify(candidate)


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, status=200, mime="application/json"):
        payload = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path == "/project.zip":
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
                for name in "engine.py evaluate.py shipping.cob discount.cob .env.example server.py gemini.py test_app.py draft.py loan_check.cob index.html app.js Dockerfile compose.yaml .gitignore .dockerignore .github/workflows/test.yml README.md".split():
                    archive.write(ROOT / name, "legacylens/" + name)
            return self.reply(buf.getvalue(), mime="application/zip")
        if self.path == "/":
            return self.reply((ROOT / "index.html").read_bytes(), mime="text/html")
        if self.path == "/app.js":
            return self.reply((ROOT / "app.js").read_bytes(), mime="text/javascript")
        self.send_error(404)

    def do_POST(self):
        try:
            if self.headers.get("Content-Type") != "application/json":
                raise ValueError("JSON required")
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 32000:
                raise ValueError("Invalid input length")
            obj = json.loads(self.rfile.read(size))
            source = obj["source"].replace("\r\n", "\n").strip()
            candidate = obj["candidate"].strip()
            if self.path == "/sample":
                return self.reply(
                    dict(
                        samples=SAMPLES,
                        candidate=DRAFT,
                        ready=bool(os.getenv("GEMINI_API_KEY")),
                    )
                )
            module = Module(source)
            extra = obj.get("extra", [])
            if self.path == "/verify":
                return self.reply(module.verify(candidate, extra))
            if self.path == "/local":
                return self.reply(dict(candidate=module.python))
            if self.path == "/ai":
                from gemini import translate

                feedback = ""
                if obj.get("repair"):
                    rows = module.verify(candidate, extra)["rows"]
                    failures = [r for r in rows if not r["ok"]][:8]
                    feedback = (
                        "Repair this draft using the mismatches. "
                        + candidate
                        + "\n"
                        + json.dumps(failures)
                    )
                # Reveal the required layout, leaving the decisions to Gemini.
                layout = re.sub(r"(>=|<=|==|!=|>|<) [0-9]+", "== 0", module.python)
                layout = re.sub(r'return ".*"', 'return "OUTPUT"', layout)
                result = translate(source, layout, feedback)
                try:
                    module.validate(result["candidate"])
                except ValueError as exc:
                    result.pop("candidate")
                    return self.reply(dict(error=str(exc), usage=result), 422)
                return self.reply(result)
            self.send_error(404)
        except (ValueError, RecursionError) as exc:
            self.reply(dict(error=str(exc)), 400)
        except (KeyError, TypeError, AttributeError):
            self.reply(dict(error="Invalid request"), 400)
        except (OSError, subprocess.SubprocessError):
            self.reply(
                dict(
                    error="Execution failed. Check GnuCOBOL, GCC and runtime availability."
                ),
                500,
            )


def load_config():
    config = ROOT / ".env"
    if config.exists():
        for line in config.read_text().splitlines():
            key, sep, value = line.strip().partition("=")
            if (
                sep
                and key
                in {
                    "GEMINI_API_KEY",
                    "GEMINI_MODEL",
                    "INPUT_USD_PER_M",
                    "OUTPUT_USD_PER_M",
                }
                and value
            ):
                os.environ.setdefault(key, value.strip())


if __name__ == "__main__":
    load_config()
    ThreadingHTTPServer((os.getenv("HOST", "127.0.0.1"), 8765), Handler).serve_forever()
