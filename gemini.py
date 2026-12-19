import json
import math
import os
import re
import time
from urllib import request, error


def estimate(usage):
    try:
        rate_in = float(os.environ["INPUT_USD_PER_M"])
        rate_out = float(os.environ["OUTPUT_USD_PER_M"])
        if not all(math.isfinite(v) and v >= 0 for v in (rate_in, rate_out)):
            return None
        inputs = usage["promptTokenCount"]
        outputs = usage["totalTokenCount"] - inputs
        return round((inputs * rate_in + outputs * rate_out) / 1e6, 8)
    except (KeyError, ValueError, TypeError):
        return None


def translate(source, template, feedback=""):
    started = time.monotonic()
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("Gemini key missing on server.")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    if not re.fullmatch("[a-zA-Z0-9.-]+", model):
        raise ValueError("Invalid model name")
    prompt = (
        "Translate this COBOL into Python. Return only raw Python without fences. "
        "Keep the exact layout, spaces and identifiers of the Python example. "
        "Replace all comparisons, logical operators and OUTPUT strings according to the COBOL. Keep double quotes. "
        "The example may be wrong.\nExample:\n"
        + template
        + "\nSource:\n"
        + source
        + "\n"
        + feedback
    )
    req = request.Request(
        "https://generativelanguage.googleapis.com/v1beta/models/"
        + model
        + ":generateContent",
        data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode(),
        headers={"x-goog-api-key": key, "Content-Type": "application/json"},
    )
    for attempt in range(3):
        try:
            with request.urlopen(req, timeout=20) as response:
                obj = json.load(response)
            text = obj["candidates"][0]["content"]["parts"][0]["text"].strip()
            return dict(
                candidate=text.removeprefix("```python").removesuffix("```").strip(),
                tokens=obj.get("usageMetadata", {}).get("totalTokenCount", "unknown"),
                estimatedUSD=estimate(obj.get("usageMetadata", {})),
                model=model,
                retries=attempt,
                usage=obj.get("usageMetadata", {}),
                ms=round((time.monotonic() - started) * 1000),
            )
        except error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise ValueError(
                    f"Gemini request failed ({exc.code}). Check model and credentials."
                ) from None
        except OSError:
            pass
        except (IndexError, KeyError, AttributeError, TypeError, ValueError):
            raise ValueError("No usable Gemini proposal received.") from None
        if attempt < 2:
            time.sleep(2**attempt)
    raise ValueError(
        "Gemini unavailable after three attempts. Check quota or try later."
    )
