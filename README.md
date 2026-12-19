# LegacyLens

A single-user workbench for verifying free-format COBOL decision programs against Python. Local mode works without a Google account. The bundled programs and faulty draft are original synthetic examples released under CC0 1.0.

## Start

Install Docker Desktop or Docker Engine with Compose. Extract the project, open a terminal in the folder containing compose.yaml and run

    docker compose up --build

Visit http://localhost:8765. Stop with Ctrl+C and run docker compose down.

Alternatively use Python 3.11+, GCC and GnuCOBOL 3. On Debian install gnucobol3, build-essential and python3. Run python3 server.py. The app uses Python's standard library.

## Try a migration

1. The loan example opens with a deliberately faulty handwritten Python draft. Filter by Failed. Three cases with salary 30000 show why the strict greater-than condition changes behavior.
2. Open Business rules and select the eligibility rule to highlight the corresponding source and Python lines.
3. Select Repair failures and Repair locally, or edit the Python comparison to >= and run verification. The local translator regenerates the whole function using parsed rules.
4. Add rows in Test inputs, for example 55000,755. Each rerun compares both programs against the entire test grid plus additional distinct cases.
5. Inspect the differences and choose Approve & download to save a Python function. Export report downloads the current source, draft, test evidence, source mapping, timing and review state. Reject draft discards the current proposal. Compare runs restores earlier drafts and repeats verification.
6. Try shipping tiers, age discount, or import a compatible public program. Select Download project for a clean source archive without keys, imports or history.

## Connect Google AI Studio later

Copy .env.example to .env alongside compose.yaml. Set GEMINI_API_KEY to your own key and GEMINI_MODEL to a text model available in your account. The default is gemini-2.5-flash. Restart the native server or run docker compose up --build --force-recreate. Keep .env private. Check current models, pricing and quotas at https://ai.google.dev/gemini-api/docs.

Use Gemini and confirm translation. The model receives the COBOL and an output layout with placeholder comparisons and labels. The model must infer the comparisons, logical connectors and labels. The server checks the proposal against the parsed structure before execution. For mismatches choose Gemini repair to send the draft, source and up to eight failures per round. The UI stops after a passing run or three repair rounds. Each model request permits two transient retries with backoff. Failed requests are logged. No model calls occur automatically on startup.

Optional INPUT_USD_PER_M and OUTPUT_USD_PER_M are your current prices per million tokens. The estimate uses prompt tokens and total minus prompt tokens for the response. Excludes tier changes, caching and charges for failures. Unset prices leave cost unknown. See exported history for per-attempt usage and verification latency. elapsedMs includes cumulative workflow time during repair.

## Supported input and limits

Use the included .cob files as templates. Free-format ASCII, one statement per line, single spaces between tokens, blank lines and indentation allowed. Keep division headers and punctuation. Use one to three unsigned PIC 9(n) fields with widths 1–8. ACCEPT each field once. Use IF, optional AND or OR on separate lines, mandatory ELSE, END-IF, and double-quoted DISPLAY labels containing letters, digits, spaces, underscores or hyphens. Up to four levels and four comparisons per condition. Compare fields with integer constants using = <> < <= > >=. Python edits must preserve structure, field order and indentation. Only comparisons, connectors, thresholds and return labels are editable.

The maximum module size is 8 KB or 120 lines. No fixed-format COBOL, arithmetic, files, loops, comments, decimal fields or arbitrary Python. Keep local. There is no multi-user authentication. The service restricts both languages before running subprocesses. The container runs without root and with a read-only filesystem. It is not a general sandbox. Use only shareable data. This browser stores up to 30 run snapshots, including source. Use Clear history to remove them.

## Reproduce results

    docker compose run --rm lens python -m unittest -v
    docker compose run --rm lens python evaluate.py > results.json

For native use run python3 -m unittest -v and python3 evaluate.py. CI builds the image and runs unit tests. The harness compiles COBOL with cobc, runs it on each case and compares output strings to the Python function. Inputs combine zero, maximum and threshold neighbors, capped at 150 generated and 20 custom cases. Matching results establish only tested behavior.

| Module | Method | Matched |
| --- | --- | --- |
| Loan | Deliberately faulty manual baseline | 22/25 |
| Loan | Local translation | 25/25 |
| Shipping | Local translation | 20/20 |
| Discount | Local translation | 8/8 |

These figures measure the local engine. To measure Gemini, compare its first proposal with repaired versions on the same module and cases. Export all runs, include failures, and evaluate fresh cases before presenting results. Do not claim enterprise equivalence or measured Gemini performance from the local examples.
