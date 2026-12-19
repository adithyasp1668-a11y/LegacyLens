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
<div align="center">

# 🔍 LegacyLens AI

### Verified AI Modernization of Legacy Code

**Understand Legacy Code • Modernize with AI • Verify Every Change**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-AI-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![COBOL](https://img.shields.io/badge/COBOL-Legacy_Modernization-00599C?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Working_Prototype-success?style=for-the-badge)

### CODERED '26 | Track 1 | Problem Statement 1

**NTT DATA – Google Cloud Business Unit**

</div>

---

## 📌 Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Proposed Solution](#proposed-solution)
- [How It Works](#how-it-works)
- [System Architecture](#system-architecture)
- [Real-World Demonstration](#real-world-demonstration)
- [AI Repair Workflow](#ai-repair-workflow)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Verification Results](#verification-results)
- [Installation](#installation)
- [Project Structure](#project-structure)
- [Business Impact](#business-impact)
- [Future Enhancements](#future-enhancements)

---

## Overview

LegacyLens AI is an AI-assisted software modernization platform designed to help developers understand, translate and verify legacy COBOL applications.

The platform integrates Google Gemini AI, automated test generation, real code execution, business rule extraction and behavioral verification to assist developers during legacy software migration.

LegacyLens executes original COBOL programs and modernized Python programs using identical test inputs, compares their outputs, identifies behavioral inconsistencies and provides mechanisms to repair incorrect translations.

The current prototype focuses on structured COBOL decision-making programs.

> Our mission is to make legacy software modernization safer, faster, transparent and measurable.

---

## Problem Statement

Many enterprises continue to depend on decades-old software systems written in legacy programming languages such as COBOL.

These systems perform critical business operations across industries including banking, insurance, government, telecommunications and manufacturing.

Modernizing these applications presents several challenges.

### Existing Challenges

- Shortage of experienced legacy software developers.
- Missing or outdated technical documentation.
- Complex and undocumented business rules.
- Expensive manual code migration.
- Limited automated testing.
- Incorrect AI-generated code.
- Risk of losing existing business functionality.
- Difficulty verifying migrated applications.

Even a small change in a comparison operator can introduce significant business errors.

Organizations need a reliable mechanism to verify that modernized applications preserve their original behavior.

---

## Proposed Solution

LegacyLens AI combines AI-assisted code modernization with execution-based verification.

The platform enables developers to:

- Upload supported legacy COBOL programs.
- Understand existing business logic.
- Extract business rules automatically.
- Generate modern Python implementations.
- Generate boundary-value test cases.
- Execute original and translated programs.
- Compare outputs automatically.
- Identify behavioral mismatches.
- Repair incorrect translations.
- Review and approve modernized code.
- Download verification reports.

The system provides measurable evidence of correctness across tested inputs.

---

## How It Works

### Complete Project Workflow

```mermaid
flowchart TD

    A[Developer] --> B[Upload Legacy COBOL Code]

    B --> C[Code Analysis and Validation]

    C --> D[Business Rule Extraction]

    D --> E{Translation Method}

    E -->|AI Mode| F[Google Gemini AI]
    E -->|Local Mode| G[Rule-Based Translator]

    F --> H[Generated Python Code]
    G --> H

    C --> I[Automatic Test Generation]

    I --> J[Execute Original COBOL]
    I --> K[Execute Generated Python]

    H --> K

    J --> L[Original Output]
    K --> M[Modernized Output]

    L --> N[Verification Engine]
    M --> N

    N --> O{Outputs Match?}

    O -->|No| P[Identify Failed Test Cases]

    P --> Q[Repair Translation]

    Q --> H

    O -->|Yes| R[Verification Report]

    R --> S[Human Review]

    S --> T[Approve and Download]

    style A fill:#6366f1,color:#fff
    style F fill:#8b5cf6,color:#fff
    style G fill:#0ea5e9,color:#fff
    style N fill:#f59e0b,color:#fff
    style P fill:#ef4444,color:#fff
    style Q fill:#f97316,color:#fff
    style T fill:#22c55e,color:#fff
```

### Step-by-Step Working

| Step | Operation | Description |
|------|-----------|-------------|
| 01 | Upload | User uploads a supported COBOL source file |
| 02 | Analysis | The system validates and parses the source code |
| 03 | Rule Extraction | Business conditions are converted into readable rules |
| 04 | Translation | Gemini AI or the local translator generates Python code |
| 05 | Test Generation | Boundary and edge-case inputs are generated |
| 06 | Execution | COBOL and Python programs run independently |
| 07 | Comparison | Outputs are compared using identical inputs |
| 08 | Error Detection | Behavioral mismatches are identified |
| 09 | Repair | Incorrect translations are regenerated or corrected |
| 10 | Verification | The complete test suite runs again |
| 11 | Human Review | Developer reviews the generated implementation |
| 12 | Export | Approved Python code and verification reports are downloaded |

---

## System Architecture

```mermaid
flowchart TB

    subgraph UI[Presentation Layer]
        A[Developer Dashboard]
        B[Code Editor]
        C[Verification Dashboard]
        D[Run History]
    end

    subgraph Backend[Application Layer]
        E[Python HTTP Server]
        F[COBOL Parser]
        G[Business Rule Engine]
        H[Test Case Generator]
        I[Verification Engine]
    end

    subgraph AI[AI and Translation Layer]
        J[Google Gemini API]
        K[Local Translator]
        L[AI Repair Mechanism]
    end

    subgraph Execution[Execution Layer]
        M[GnuCOBOL Compiler]
        N[Python Runtime]
        O[Output Comparison]
    end

    subgraph Storage[Results and Storage]
        P[Browser Local Storage]
        Q[JSON Verification Reports]
        R[Modernized Python Files]
    end

    A --> E
    B --> E

    E --> F
    F --> G
    F --> H

    G --> J
    G --> K

    J --> N
    K --> N

    H --> M
    H --> N

    M --> O
    N --> O

    O --> I

    I --> L
    L --> J

    I --> C
    C --> P
    C --> Q
    C --> R
    P --> D
```

The backend and execution environment are packaged using Docker for consistent installation and reproducible testing.

---

## Real-World Demonstration

### Use Case — Banking Loan Eligibility System

Consider a bank that uses a legacy COBOL application to determine whether a customer qualifies for a loan.

The original program contains two business conditions.

- Customer salary must be at least ₹30,000.
- Customer credit score must be at least 700.

Both conditions must be satisfied for loan approval.

### Original Legacy COBOL Code

```cobol
IDENTIFICATION DIVISION.
PROGRAM-ID. LOAN-CHECK.

DATA DIVISION.
WORKING-STORAGE SECTION.

01 WS-SALARY PIC 9(6).
01 WS-SCORE PIC 9(3).

PROCEDURE DIVISION.

    ACCEPT WS-SALARY ACCEPT WS-SCORE

    IF WS-SALARY >= 30000
       AND WS-SCORE >= 700
        DISPLAY "APPROVED"
    ELSE
        DISPLAY "REJECTED"
    END-IF

    STOP RUN.
```

### Extracted Business Rules

| Rule ID | Business Rule |
|---------|---------------|
| BR-001 | Customer salary must be greater than or equal to ₹30,000 |
| BR-002 | Credit score must be greater than or equal to 700 |
| BR-003 | Both eligibility conditions must be satisfied |
| BR-004 | Otherwise, the loan application is rejected |

### Business Logic Visualization

```mermaid
flowchart TD

    A[Start] --> B[Enter Salary and Credit Score]

    B --> C{Salary >= 30000?}

    C -->|No| F[Loan Rejected]

    C -->|Yes| D{Credit Score >= 700?}

    D -->|Yes| E[Loan Approved]
    D -->|No| F

    E --> G[End]
    F --> G

    style A fill:#6366f1,color:#fff
    style E fill:#22c55e,color:#fff
    style F fill:#ef4444,color:#fff
```

---

### ❌ Initial Incorrect Python Translation

The demonstration begins with an intentionally incorrect Python draft to simulate a common migration error.

```python
def loan_check(salary, score):
    if salary > 30000 and score >= 700:
        return "APPROVED"
    else:
        return "REJECTED"
```

The original COBOL condition uses `>=` while the Python draft uses `>`.

This causes customers earning exactly ₹30,000 to receive an incorrect decision when their credit score is eligible.

---

### Automatic Verification

LegacyLens generates test inputs around the original business conditions and executes both programs.

| Salary | Credit Score | COBOL Output | Python Output | Status |
|-------:|-------------:|--------------|---------------|--------|
| 0 | 0 | REJECTED | REJECTED | ✅ Pass |
| 29999 | 700 | REJECTED | REJECTED | ✅ Pass |
| 30000 | 699 | REJECTED | REJECTED | ✅ Pass |
| 30000 | 700 | APPROVED | REJECTED | ❌ Fail |
| 30000 | 701 | APPROVED | REJECTED | ❌ Fail |
| 30000 | 999 | APPROVED | REJECTED | ❌ Fail |
| 30001 | 700 | APPROVED | APPROVED | ✅ Pass |
| 999999 | 999 | APPROVED | APPROVED | ✅ Pass |

The table shows selected cases from the complete 25-case evaluation.

### Before Repair

```text
╔══════════════════════════════════════════╗
║          VERIFICATION RESULTS            ║
╠══════════════════════════════════════════╣
║                                          ║
║  Total Test Cases              25        ║
║  Passed Tests                  22        ║
║  Failed Tests                   3        ║
║  Output Parity                 88%       ║
║                                          ║
║  ██████████████████████░░░               ║
║                                          ║
║  Status: MISMATCH DETECTED               ║
║                                          ║
╚══════════════════════════════════════════╝
```

### Error Identification

```diff
- if salary > 30000 and score >= 700:
+ if salary >= 30000 and score >= 700:
```

LegacyLens highlights the differing condition and displays the expected and actual outputs.

The developer can initiate a local repair or request a Gemini-assisted correction.

---

### ✅ Corrected Python Code

```python
def loan_check(salary, score):
    if salary >= 30000 and score >= 700:
        return "APPROVED"
    else:
        return "REJECTED"
```

The verification engine executes the complete test suite again.

### After Local Repair

```text
╔══════════════════════════════════════════╗
║          VERIFICATION RESULTS            ║
╠══════════════════════════════════════════╣
║                                          ║
║  Total Test Cases              25        ║
║  Passed Tests                  25        ║
║  Failed Tests                   0        ║
║  Output Parity                100%       ║
║                                          ║
║  █████████████████████████               ║
║                                          ║
║  Status: ALL TEST CASES PASSED           ║
║                                          ║
╚══════════════════════════════════════════╝
```

### Before vs After Repair

| Performance Metric | Before Repair | After Repair |
|--------------------|--------------:|-------------:|
| Total Test Cases | 25 | 25 |
| Passed Tests | 22 | 25 |
| Failed Tests | 3 | 0 |
| Output Parity | 88% | 100% |
| Behavioral Mismatches | 3 | 0 |

**Improvement — 12 percentage points in output parity.**

Passing all test cases demonstrates matching behavior on the evaluated inputs. It does not establish mathematical equivalence for every possible input.

---

## AI Repair Workflow

LegacyLens integrates Google Gemini to assist with code translation and error correction.

When differences are detected, the user can initiate an AI-assisted repair workflow.

```mermaid
sequenceDiagram

    participant U as Developer
    participant L as LegacyLens
    participant G as Gemini AI
    participant C as COBOL Runtime
    participant P as Python Runtime
    participant V as Verification Engine

    U->>L: Upload COBOL program

    L->>L: Analyze source and extract rules

    U->>L: Request Gemini translation

    L->>G: Send supported COBOL source

    G-->>L: Return Python proposal

    L->>L: Validate generated code

    L->>C: Execute original program
    L->>P: Execute translated program

    C-->>V: Original output
    P-->>V: Generated output

    V->>V: Compare outputs

    alt Mismatches detected

        V-->>U: Display failed test cases
        U->>L: Request AI repair

        loop Up to three repair attempts
            L->>G: Send source, draft and failures
            G-->>L: Return corrected code
            L->>P: Execute corrected code
            P-->>V: Updated output
            V->>V: Re-run verification
        end

    else All tests pass

        V-->>U: Display verification report

    end

    U->>L: Review and approve
    L-->>U: Download modernized code
```

### Gemini AI Responsibilities

- Understanding supported COBOL source code.
- Generating Python translation proposals.
- Identifying appropriate comparison conditions.
- Preserving output labels and decision logic.
- Correcting failed translations using execution feedback.

### Verification Engine Responsibilities

- Compiling the original COBOL program.
- Executing generated Python code.
- Generating boundary test cases.
- Comparing actual and expected outputs.
- Calculating output parity.
- Recording behavioral inconsistencies.
- Preventing approval while tests are failing.

---

## Key Features

### 1. Legacy Code Analysis

Upload supported `.cob` and `.cbl` files and analyze their structure, input fields, conditions and business rules.

### 2. AI-Powered Code Translation

Google Gemini integration generates Python implementations from supported COBOL programs.

A deterministic local translation mode is also available without an API key.

### 3. Business Rule Extraction

Automatically convert conditional logic into readable business rules with references to the original source lines.

### 4. Automatic Test Generation

Generate test cases using boundary value analysis.

For example, given the following condition:

```python
salary >= 30000
```

The system generates relevant test values.

| Test Type | Value |
|-----------|------:|
| Minimum Value | 0 |
| Below Boundary | 29999 |
| Exact Boundary | 30000 |
| Above Boundary | 30001 |
| Maximum Supported Value | 999999 |

### 5. Dual Execution Engine

Execute both source and translated programs independently using identical input values.

```mermaid
flowchart LR

    A[Test Inputs] --> B[COBOL Program]
    A --> C[Python Program]

    B --> D[GnuCOBOL]
    C --> E[Python Runtime]

    D --> F[Expected Output]
    E --> G[Actual Output]

    F --> H[Comparison Engine]
    G --> H

    H --> I{Match?}

    I -->|Yes| J[PASS]
    I -->|No| K[FAIL]

    style J fill:#22c55e,color:#fff
    style K fill:#ef4444,color:#fff
```

### 6. Automated Repair

Regenerate incorrect translations using the local rule engine or request Gemini-assisted corrections based on observed failures.

### 7. Source Code Traceability

Map the generated Python implementation to the original COBOL source.

| Original COBOL Lines | Python Lines | Functionality |
|----------------------|--------------|---------------|
| 8 | 1 | Input parameters |
| 9–10 | 2 | Eligibility conditions |
| 11 | 3 | Approval decision |
| 12 | 4 | Alternative branch |
| 13 | 5 | Rejection decision |

The mapping above refers to the bundled `loan_check.cob` sample.

### 8. Custom Test Inputs

Developers can add their own test inputs to evaluate additional scenarios beyond automatically generated cases.

### 9. Run History

Store recent verification attempts in browser local storage.

Developers can:

- Compare previous translations.
- Review verification results.
- Restore previous drafts.
- Export execution history.

### 10. Human-in-the-Loop Approval

Developers retain control over the final implementation.

They can review, edit, reject, repair and approve generated code.

### 11. Verification Report Export

Download structured JSON reports containing:

- Original source code.
- Generated Python implementation.
- Test inputs.
- Expected outputs.
- Actual outputs.
- Test results.
- Source mappings.
- Execution timing.
- Available Gemini usage metrics.
- Human approval status.

---

## Technology Stack

| Category | Technology | Purpose |
|----------|------------|---------|
| Frontend | HTML5 | Application structure |
| Styling | CSS3 | Responsive user interface |
| Interactivity | JavaScript | Editor and dashboard |
| Backend | Python 3.12 | Application logic and HTTP APIs |
| Artificial Intelligence | Google Gemini API | Translation and repair |
| Legacy Language | COBOL | Original business programs |
| Compiler | GnuCOBOL | Legacy code compilation |
| Target Language | Python | Modernized implementation |
| Testing | Python unittest | Automated testing |
| Storage | Browser Local Storage | Run history |
| Containerization | Docker | Reproducible execution environment |
| Orchestration | Docker Compose | Application startup |
| CI | GitHub Actions | Automated build and testing |
| Reporting | JSON | Verification evidence |

---

## Verification Results

The local translation engine was evaluated using three synthetic COBOL business modules.

| Legacy Program | Test Cases | Passed | Failed | Output Parity |
|----------------|-----------:|-------:|-------:|--------------:|
| Loan Eligibility | 25 | 25 | 0 | 100% |
| Shipping Classification | 20 | 20 | 0 | 100% |
| Age-Based Discount | 8 | 8 | 0 | 100% |
| **Total** | **53** | **53** | **0** | **100%** |

### Testing Summary

```text
Loan Eligibility       ████████████████████  100%
Shipping Classification████████████████████  100%
Age-Based Discount     ████████████████████  100%

Total Test Cases       53
Passed                 53
Failed                  0
Automated Unit Tests    9 passed
```

### Evaluation Formula

```text
                    Number of Matching Outputs
Output Parity = ───────────────────────────────── × 100
                       Total Test Cases
```

### Sample Calculation

```text
Before Repair = (22 / 25) × 100 = 88%

After Repair  = (25 / 25) × 100 = 100%
```

These measurements represent the local translation engine on the bundled examples. Gemini-generated translations should be evaluated separately using the same test conditions.

---

## Installation

### Prerequisites

- Docker Desktop
- Git
- Modern web browser
- Google Gemini API key for AI-powered features

### Step 1 — Clone the Repository

```bash
git clone https://github.com/adithyasp1668-a11y/LegacyLens.git
```

### Step 2 — Navigate to the Project

```bash
cd LegacyLens
```

### Step 3 — Configure Environment Variables

Create a `.env` file in the project root directory.

For Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

For Linux or macOS:

```bash
cp .env.example .env
```

Add your Google AI Studio API key.

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

Generate your API key from [Google AI Studio](https://aistudio.google.com/apikey).

Select a Gemini model available to your Google Cloud project.

> Never commit your API key or `.env` file to GitHub.

The application can also run in local mode without an API key.

### Step 4 — Build and Start the Application

```bash
docker compose up --build -d
```

### Step 5 — Open the Application

Visit:

**http://localhost:8765**

### Step 6 — Stop the Application

```bash
docker compose down
```

---

## Running Automated Tests

Execute the automated test suite.

```bash
docker compose run --rm lens python -m unittest -v
```

Generate a reproducible evaluation report.

```bash
docker compose run --rm lens python evaluate.py > results.json
```

Check application logs.

```bash
docker compose logs
```

---

## Project Structure

```text
LegacyLens/
│
├── .github/
│   └── workflows/
│       └── test.yml
│
├── index.html          # Frontend application
├── app.js              # User interface logic
│
├── server.py           # Backend HTTP server
├── engine.py           # Parsing and verification engine
├── gemini.py           # Gemini AI integration
│
├── loan_check.cob      # Loan eligibility sample
├── shipping.cob        # Shipping classification sample
├── discount.cob        # Discount calculation sample
├── draft.py            # Demonstration baseline
│
├── test_app.py         # Automated unit tests
├── evaluate.py         # Evaluation script
│
├── Dockerfile          # Container configuration
├── compose.yaml        # Docker Compose configuration
├── .dockerignore       # Docker exclusions
├── .gitignore          # Git exclusions
├── .env.example        # Environment template
│
└── README.md           # Project documentation
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Load application dashboard |
| GET | `/app.js` | Load frontend logic |
| POST | `/sample` | Retrieve sample programs and configuration status |
| POST | `/local` | Generate local Python translation |
| POST | `/verify` | Execute and compare both implementations |
| POST | `/ai` | Request Gemini translation or repair |
| GET | `/project.zip` | Download project source files |

---

## Security and Reliability

LegacyLens incorporates safeguards for handling source code and AI-generated implementations.

- Server-side API key management.
- Restricted code structure validation.
- Validation of AI-generated Python proposals.
- Execution timeouts.
- Limited input sizes.
- Docker-based execution environment.
- Non-root container execution.
- Read-only container filesystem.
- API retry and backoff handling.
- Human approval before final export.

The application is intended for local, single-user demonstrations using public or synthetic code.

It is not designed as a general-purpose sandbox for arbitrary untrusted programs.

---

## Business Impact

LegacyLens addresses common challenges faced by enterprise modernization teams.

| Industry | Potential Application |
|----------|-----------------------|
| Banking | Loan eligibility and financial decision rules |
| Insurance | Claim eligibility and policy validation |
| Retail | Discount eligibility and customer classification |
| Logistics | Shipping and delivery classification |
| Government | Citizen eligibility and benefit rules |
| Telecommunications | Customer plan classification |

### Potential Benefits

- Reduced manual code analysis effort.
- Earlier identification of migration defects.
- Improved business rule visibility.
- Faster verification of translated code.
- Reduced dependency on legacy programming expertise.
- Better transparency during AI-assisted migration.
- Reproducible verification evidence.

These benefits require further evaluation on representative enterprise applications.

---

## Innovation

LegacyLens combines several software engineering techniques into a unified modernization workflow.

| Capability | Basic One-Shot AI Translation | LegacyLens |
|------------|-------------------------------|------------|
| Code Translation | ✅ | ✅ |
| Automated Execution | — | ✅ |
| Boundary Test Generation | — | ✅ |
| Original Output Comparison | — | ✅ |
| Business Rule Extraction | — | ✅ |
| Source Traceability | — | ✅ |
| Failure-Based Repair | — | ✅ |
| Verification History | — | ✅ |
| Human Approval Workflow | — | ✅ |
| Reproducible Evaluation | — | ✅ |

The key innovation is combining AI-generated code with independent, execution-based behavioral verification.

---

## Current Limitations

The current prototype supports a focused subset of COBOL programs.

### Supported

- Structured COBOL decision programs.
- Unsigned integer input fields.
- IF, ELSE and END-IF statements.
- Nested conditional statements.
- AND and OR conditions.
- Numeric comparison operators.
- Fixed output labels.
- Boundary-value test generation.
- COBOL-to-Python modernization.

### Planned Extensions

- Arithmetic operations.
- Decimal and financial calculations.
- PERFORM loops.
- File processing.
- Database integration.
- Multi-file legacy applications.
- Additional programming languages.

---

## Future Enhancements

- [ ] Advanced COBOL arithmetic support
- [ ] Decimal precision verification
- [ ] Multi-file project analysis
- [ ] AI-generated program flowcharts
- [ ] Automatic technical documentation
- [ ] Migration risk assessment
- [ ] Interactive AI code assistant
- [ ] Java and Go translation support
- [ ] GitHub repository integration
- [ ] Google Cloud Run deployment
- [ ] Professional PDF verification reports
- [ ] Advanced code coverage analysis
- [ ] Enterprise-scale benchmarking

---

## Hackathon Information

| Information | Details |
|-------------|---------|
| Hackathon | CODERED '26 |
| Track | Track 1 – Niveus Solutions |
| Challenge Partner | NTT DATA – Google Cloud Business Unit |
| Problem Statement | Verified AI Modernization of Legacy Code |
| Domain | Artificial Intelligence and Software Engineering |
| Project Name | LegacyLens AI |
[ID: 128]### Problem Statement Reference

[View Official Problem Statement](https://www.codered26.xyz/tracks/track-1/problems/ps-1)

---

## Developer

**Developed by [@adithyasp1668-a11y](https://github.com/adithyasp1668-a11y)**

Built as an independent hackathon project.

---

## References

- [Google Gemini API](https://ai.google.dev/gemini-api/docs)
- [Google AI Studio](https://aistudio.google.com/)
- [GnuCOBOL](https://gnucobol.sourceforge.io/)
- [Docker Documentation](https://docs.docker.com/)
- [Python Documentation](https://docs.python.org/3/)

---

<div align="center">

### LegacyLens AI

**Understand the past. Modernize the future. Verify every change.**

⭐ If you find this project useful, consider starring the repository.

</div>
