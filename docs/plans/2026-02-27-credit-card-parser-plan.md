# Credit Card Statement Parser - Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Parse Santander Rio VISA credit card PDF statements into pipe-separated CSV files, showcasing data engineering skills.

**Architecture:** CLI tool using pdfplumber to extract text from page 1 of each PDF, regex to parse transaction lines, dataclasses to model data, and Python csv module to write output. Clean src layout with tests.

**Tech Stack:** Python 3.12+, uv, pdfplumber, pytest, argparse, dataclasses

---

### Task 1: Initialize Git repo and GitHub remote

**Files:**
- Create: `.gitignore`
- Create: `README.md`

**Step 1: Initialize git repo**

```bash
cd /home/chrojas/projects/process_resume_banks
git init
```

**Step 2: Create .gitignore**

```gitignore
# Personal financial data - NEVER commit
resumens/
output/
*.pdf
*.csv

# Python
__pycache__/
*.py[cod]
*$py.class
*.egg-info/
dist/
build/
.eggs/

# Virtual environments
.venv/
venv/

# IDE
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
```

**Step 3: Create README.md**

```markdown
# Process Resume Banks

CLI tool to parse Santander Rio VISA credit card PDF statements and extract transaction data into pipe-separated CSV files.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Installation

```bash
uv sync
```

## Usage

```bash
# Process all PDFs in a directory
uv run process-resume-banks resumens/ --output output/

# Process a single PDF
uv run process-resume-banks resumens/statement.pdf --output output/
```

## Output Format

Pipe-separated CSV with columns:

```
fecha|comprobante|referencia|monto_pesos|monto_dolares|tipo|cierre|vencimiento
```

## Development

```bash
# Run tests
uv run pytest

# Run with verbose output
uv run process-resume-banks resumens/ --output output/ -v
```
```

**Step 4: Initial commit**

```bash
git add .gitignore README.md docs/
git commit -m "chore: initialize project with gitignore, readme, and design docs"
```

**Step 5: Create GitHub repo and push**

```bash
gh repo create process_resume_banks --public --source=. --push --description "CLI tool to parse Santander Rio VISA credit card PDF statements into CSV"
```

---

### Task 2: Set up uv project with dependencies

**Files:**
- Create: `pyproject.toml`
- Create: `.python-version`
- Create: `src/process_resume_banks/__init__.py`

**Step 1: Initialize uv project**

```bash
cd /home/chrojas/projects/process_resume_banks
uv init --lib --name process_resume_banks
```

Note: This creates pyproject.toml, .python-version, and src/ layout. If it conflicts with existing files, adjust manually.

**Step 2: Verify/edit pyproject.toml to match this content**

```toml
[project]
name = "process-resume-banks"
version = "0.1.0"
description = "CLI tool to parse Santander Rio VISA credit card PDF statements into CSV"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "pdfplumber>=0.11",
]

[project.scripts]
process-resume-banks = "process_resume_banks.cli:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.pytest.ini_options]
testpaths = ["tests"]

[dependency-groups]
dev = [
    "pytest>=8.0",
]
```

**Step 3: Create .python-version**

```
3.12
```

**Step 4: Create src/process_resume_banks/__init__.py**

```python
"""Parse Santander Rio VISA credit card PDF statements into CSV."""
```

**Step 5: Install dependencies**

```bash
uv sync
```

Expected: Creates .venv/ and installs pdfplumber and pytest.

**Step 6: Verify installation**

```bash
uv run python -c "import pdfplumber; print(pdfplumber.__version__)"
```

Expected: prints pdfplumber version number.

**Step 7: Commit**

```bash
git add pyproject.toml .python-version src/ uv.lock
git commit -m "chore: set up uv project with pdfplumber and pytest"
git push
```

---

### Task 3: Data models

**Files:**
- Create: `src/process_resume_banks/models.py`
- Create: `tests/__init__.py`
- Create: `tests/test_models.py`

**Step 1: Write the failing test**

```python
# tests/test_models.py
from datetime import date
from process_resume_banks.models import Transaction, Statement


def test_transaction_creation():
    t = Transaction(
        fecha=date(2025, 5, 18),
        comprobante="008423",
        referencia="SERVICIOS SAN JORGE",
        monto_pesos=20000.00,
        monto_dolares=0.00,
        tipo="consumo",
    )
    assert t.fecha == date(2025, 5, 18)
    assert t.comprobante == "008423"
    assert t.referencia == "SERVICIOS SAN JORGE"
    assert t.monto_pesos == 20000.00
    assert t.monto_dolares == 0.00
    assert t.tipo == "consumo"


def test_transaction_bonificacion():
    t = Transaction(
        fecha=date(2025, 5, 21),
        comprobante="",
        referencia="BONIFICACION PROMOCION",
        monto_pesos=-4000.00,
        monto_dolares=0.00,
        tipo="bonificacion",
    )
    assert t.monto_pesos == -4000.00
    assert t.tipo == "bonificacion"


def test_statement_creation():
    s = Statement(
        cierre=date(2025, 5, 29),
        vencimiento=date(2025, 6, 6),
        transactions=[],
    )
    assert s.cierre == date(2025, 5, 29)
    assert s.vencimiento == date(2025, 6, 6)
    assert s.transactions == []
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_models.py -v
```

Expected: FAIL with `ModuleNotFoundError` or `ImportError`.

**Step 3: Write minimal implementation**

```python
# src/process_resume_banks/models.py
"""Data models for credit card statement data."""

from dataclasses import dataclass
from datetime import date


@dataclass
class Transaction:
    """A single credit card transaction."""

    fecha: date
    comprobante: str
    referencia: str
    monto_pesos: float
    monto_dolares: float
    tipo: str  # "consumo" or "bonificacion"


@dataclass
class Statement:
    """A parsed credit card statement."""

    cierre: date
    vencimiento: date
    transactions: list[Transaction]
```

**Step 4: Run test to verify it passes**

```bash
uv run pytest tests/test_models.py -v
```

Expected: 3 passed.

**Step 5: Commit**

```bash
git add src/process_resume_banks/models.py tests/
git commit -m "feat: add Transaction and Statement data models"
git push
```

---

### Task 4: PDF parser - amount normalization

**Files:**
- Create: `src/process_resume_banks/parser.py`
- Create: `tests/test_parser.py`

**Step 1: Write the failing test for amount parsing**

```python
# tests/test_parser.py
from process_resume_banks.parser import parse_amount


def test_parse_amount_simple():
    assert parse_amount("20.000,00") == 20000.00


def test_parse_amount_no_thousands():
    assert parse_amount("998,30") == 998.30


def test_parse_amount_large():
    assert parse_amount("153.998,30") == 153998.30


def test_parse_amount_negative():
    assert parse_amount("4.000,00-") == -4000.00


def test_parse_amount_zero():
    assert parse_amount("0,00") == 0.00
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_parser.py::test_parse_amount_simple -v
```

Expected: FAIL with `ImportError`.

**Step 3: Write minimal implementation**

```python
# src/process_resume_banks/parser.py
"""PDF parsing logic for Santander Rio VISA credit card statements."""

import re


def parse_amount(amount_str: str) -> float:
    """Parse Argentine formatted amount to float.

    '20.000,00' -> 20000.00
    '4.000,00-' -> -4000.00
    """
    negative = amount_str.endswith("-")
    cleaned = amount_str.rstrip("-").strip()
    cleaned = cleaned.replace(".", "").replace(",", ".")
    value = float(cleaned)
    return -value if negative else value
```

**Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_parser.py -v
```

Expected: 5 passed.

**Step 5: Commit**

```bash
git add src/process_resume_banks/parser.py tests/test_parser.py
git commit -m "feat: add Argentine amount format parser"
git push
```

---

### Task 5: PDF parser - date normalization

**Files:**
- Modify: `src/process_resume_banks/parser.py`
- Modify: `tests/test_parser.py`

**Step 1: Write the failing test for date parsing**

Append to `tests/test_parser.py`:

```python
from datetime import date
from process_resume_banks.parser import parse_date, parse_cierre_date


def test_parse_date_mayo():
    assert parse_date("25", "Mayo", "18") == date(2025, 5, 18)


def test_parse_date_junio():
    assert parse_date("25", "Jun", "15") == date(2025, 6, 15)


def test_parse_date_enero_26():
    assert parse_date("26", "Ene", "9") == date(2026, 1, 9)


def test_parse_cierre_date():
    assert parse_cierre_date("29 May 25") == date(2025, 5, 29)


def test_parse_cierre_date_feb():
    assert parse_cierre_date("30 Ene 26") == date(2026, 1, 30)
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_parser.py::test_parse_date_mayo -v
```

Expected: FAIL with `ImportError`.

**Step 3: Write implementation**

Add to `src/process_resume_banks/parser.py`:

```python
from datetime import date

MONTH_MAP: dict[str, int] = {
    "ene": 1, "enero": 1,
    "feb": 2, "febrero": 2,
    "mar": 3, "marzo": 3,
    "abr": 4, "abril": 4,
    "may": 5, "mayo": 5,
    "jun": 6, "junio": 6,
    "jul": 7, "julio": 7,
    "ago": 8, "agosto": 8,
    "sep": 9, "septiembre": 9, "set": 9,
    "oct": 10, "octubre": 10,
    "nov": 11, "noviembre": 11,
    "dic": 12, "diciembre": 12,
}


def parse_date(year_short: str, month_str: str, day: str) -> date:
    """Parse statement date components to date object.

    year_short: '25' -> 2025
    month_str: 'Mayo' or 'May'
    day: '18'
    """
    year = 2000 + int(year_short)
    month = MONTH_MAP[month_str.lower()]
    return date(year, month, int(day))


def parse_cierre_date(date_str: str) -> date:
    """Parse closing date string like '29 May 25' to date object."""
    parts = date_str.strip().split()
    day, month_str, year_short = parts[0], parts[1], parts[2]
    return parse_date(year_short, month_str, day)
```

**Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_parser.py -v
```

Expected: 10 passed.

**Step 5: Commit**

```bash
git add src/process_resume_banks/parser.py tests/test_parser.py
git commit -m "feat: add date parsing for Argentine/Spanish date formats"
git push
```

---

### Task 6: PDF parser - extract transactions from PDF text

**Files:**
- Modify: `src/process_resume_banks/parser.py`
- Modify: `tests/test_parser.py`

**Step 1: Write the failing test with sample text from actual PDF**

Append to `tests/test_parser.py`:

```python
from process_resume_banks.parser import parse_page_text
from process_resume_banks.models import Statement


SAMPLE_PAGE1_TEXT = """Santander Río
RESUMEN DE CUENTA
VISA
CIERRE 29 May 25 VENCIMIENTO 06 Jun 25
LIMITES: COMPRA $ 6.000.000,00 FINANCIACION $ 5.400.000,00
 SALDO ANTERIOR 0,00 0,00

25 Mayo 21 BONIFICACION PROMOCION 4.000,00-
 26 BONIFICACION PROMOCION 9.199,66-
________________________________________________________________________________________________________________
25 Mayo 18 008423 K SERVICIOS SAN JORGE 20.000,00
 22 550343 * APPYPF 00236 COMBUST 45.998,30
 25 270323 * AVELEYRA JORGE OSVALDO 70.000,00
 26 001417 * VETERINARIA CAPLA 18.000,00

Tarjeta 6241 Total Consumos de CHRISTIAN ROJAS R 153.998,30 * 0,00 *"""


def test_parse_page_text_extracts_transactions():
    statement = parse_page_text(SAMPLE_PAGE1_TEXT)
    assert statement.cierre == date(2025, 5, 29)
    assert statement.vencimiento == date(2025, 6, 6)
    assert len(statement.transactions) == 6


def test_parse_page_text_bonificaciones():
    statement = parse_page_text(SAMPLE_PAGE1_TEXT)
    bonifs = [t for t in statement.transactions if t.tipo == "bonificacion"]
    assert len(bonifs) == 2
    assert bonifs[0].monto_pesos == -4000.00
    assert bonifs[1].monto_pesos == -9199.66


def test_parse_page_text_consumos():
    statement = parse_page_text(SAMPLE_PAGE1_TEXT)
    consumos = [t for t in statement.transactions if t.tipo == "consumo"]
    assert len(consumos) == 4
    assert consumos[0].referencia == "SERVICIOS SAN JORGE"
    assert consumos[0].monto_pesos == 20000.00
    assert consumos[0].fecha == date(2025, 5, 18)
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_parser.py::test_parse_page_text_extracts_transactions -v
```

Expected: FAIL with `ImportError`.

**Step 3: Write implementation**

This is the core parsing logic. Add to `src/process_resume_banks/parser.py`:

```python
import logging
import pdfplumber
from pathlib import Path
from process_resume_banks.models import Transaction, Statement

logger = logging.getLogger(__name__)

# Regex patterns for transaction lines
# Full line: "25 Mayo  18 008423 K  SERVICIOS SAN JORGE  20.000,00"
FULL_TX_RE = re.compile(
    r"(\d{2})\s+([\wéúíóá]+)\s+"  # year_short, month
    r"(\d{1,2})\s+"                # day
    r"(\d{6})?\s*"                 # comprobante (optional)
    r"[K*]?\s*"                    # flag (K or *)
    r"(.+?)\s+"                    # referencia (merchant name)
    r"([\d.,]+-?)\s*$"            # amount pesos
)

# Continuation line: "  22 550343 *  APPYPF 00236 COMBUST  45.998,30"
CONT_TX_RE = re.compile(
    r"^\s+(\d{1,2})\s+"           # day
    r"(\d{6})?\s*"                 # comprobante (optional)
    r"[K*]?\s*"                    # flag
    r"(.+?)\s+"                    # referencia
    r"([\d.,]+-?)\s*$"            # amount pesos
)

# Bonification line: "25 Mayo 21 BONIFICACION PROMOCION  4.000,00-"
BONIF_RE = re.compile(
    r"(?:(\d{2})\s+([\wéúíóá]+)\s+)?(\d{1,2})\s+"  # optional year+month, day
    r"(BONIFICACION\s+\w+)\s+"                       # referencia
    r"([\d.,]+-)\s*$"                                 # negative amount
)

CIERRE_RE = re.compile(r"CIERRE\s+(\d{1,2}\s+\w+\s+\d{2})")
VENCIMIENTO_RE = re.compile(r"VENCIMIENTO\s+(\d{1,2}\s+\w+\s+\d{2})")


def parse_page_text(text: str) -> Statement:
    """Parse page 1 text into a Statement with transactions."""
    lines = text.split("\n")

    # Extract cierre and vencimiento dates
    cierre = None
    vencimiento = None
    for line in lines:
        if m := CIERRE_RE.search(line):
            cierre = parse_cierre_date(m.group(1))
        if m := VENCIMIENTO_RE.search(line):
            vencimiento = parse_cierre_date(m.group(1))

    transactions: list[Transaction] = []
    current_year_short = None
    current_month = None

    for line in lines:
        # Skip non-transaction lines
        if "SALDO ANTERIOR" in line or "Total Consumos" in line or "Plan V" in line:
            continue
        if "____" in line:
            continue

        # Try bonification
        if "BONIFICACION" in line:
            bm = BONIF_RE.search(line)
            if bm:
                if bm.group(1):
                    current_year_short = bm.group(1)
                    current_month = bm.group(2)
                day = bm.group(3)
                if current_year_short and current_month:
                    fecha = parse_date(current_year_short, current_month, day)
                    transactions.append(Transaction(
                        fecha=fecha,
                        comprobante="",
                        referencia=bm.group(4).strip(),
                        monto_pesos=parse_amount(bm.group(5)),
                        monto_dolares=0.0,
                        tipo="bonificacion",
                    ))
            continue

        # Try full transaction line
        fm = FULL_TX_RE.match(line)
        if fm:
            current_year_short = fm.group(1)
            current_month = fm.group(2)
            day = fm.group(3)
            fecha = parse_date(current_year_short, current_month, day)
            transactions.append(Transaction(
                fecha=fecha,
                comprobante=fm.group(4) or "",
                referencia=fm.group(5).strip(),
                monto_pesos=parse_amount(fm.group(6)),
                monto_dolares=0.0,
                tipo="consumo",
            ))
            continue

        # Try continuation line
        cm = CONT_TX_RE.match(line)
        if cm and current_year_short and current_month:
            day = cm.group(1)
            fecha = parse_date(current_year_short, current_month, day)
            transactions.append(Transaction(
                fecha=fecha,
                comprobante=cm.group(2) or "",
                referencia=cm.group(3).strip(),
                monto_pesos=parse_amount(cm.group(4)),
                monto_dolares=0.0,
                tipo="consumo",
            ))

    if not cierre or not vencimiento:
        raise ValueError("Could not extract cierre/vencimiento dates from PDF text")

    return Statement(cierre=cierre, vencimiento=vencimiento, transactions=transactions)
```

**Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_parser.py -v
```

Expected: 13 passed.

**Step 5: Debug and adjust regexes if tests fail**

The regex patterns may need tweaking based on exact whitespace in PDF text. Use `pdfplumber` to extract actual text from a real PDF and compare:

```bash
uv run python -c "
import pdfplumber
with pdfplumber.open('resumens/Resumen de tarjeta de crédito VISA-06-06-2025.pdf') as pdf:
    print(repr(pdf.pages[0].extract_text()))
"
```

Adjust regex patterns to match actual extracted text format.

**Step 6: Commit**

```bash
git add src/process_resume_banks/parser.py tests/test_parser.py
git commit -m "feat: add PDF text parser for transaction extraction"
git push
```

---

### Task 7: PDF parser - parse_pdf function (file-level)

**Files:**
- Modify: `src/process_resume_banks/parser.py`
- Modify: `tests/test_parser.py`

**Step 1: Write the failing test**

Append to `tests/test_parser.py`:

```python
from pathlib import Path
from process_resume_banks.parser import parse_pdf

SAMPLE_PDF = Path("resumens/Resumen de tarjeta de crédito VISA-06-06-2025.pdf")


def test_parse_pdf_returns_statement():
    if not SAMPLE_PDF.exists():
        pytest.skip("Sample PDF not available")
    statement = parse_pdf(SAMPLE_PDF)
    assert statement.cierre is not None
    assert statement.vencimiento is not None
    assert len(statement.transactions) > 0


def test_parse_pdf_transaction_fields():
    if not SAMPLE_PDF.exists():
        pytest.skip("Sample PDF not available")
    statement = parse_pdf(SAMPLE_PDF)
    for t in statement.transactions:
        assert t.fecha is not None
        assert t.referencia != ""
        assert isinstance(t.monto_pesos, float)
```

Note: add `import pytest` at top of test file.

**Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_parser.py::test_parse_pdf_returns_statement -v
```

Expected: FAIL with `ImportError`.

**Step 3: Write implementation**

Add to `src/process_resume_banks/parser.py`:

```python
def parse_pdf(pdf_path: Path) -> Statement:
    """Parse a Santander Rio VISA PDF statement into a Statement object."""
    logger.info("Parsing %s", pdf_path)
    with pdfplumber.open(pdf_path) as pdf:
        if not pdf.pages:
            raise ValueError(f"PDF has no pages: {pdf_path}")
        text = pdf.pages[0].extract_text()
        if not text:
            raise ValueError(f"Could not extract text from page 1: {pdf_path}")
        logger.debug("Extracted text:\n%s", text)
        return parse_page_text(text)
```

**Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_parser.py -v
```

Expected: all passed (PDF tests may be skipped if resumens/ not present, that's OK).

**Step 5: Commit**

```bash
git add src/process_resume_banks/parser.py tests/test_parser.py
git commit -m "feat: add parse_pdf function for file-level PDF parsing"
git push
```

---

### Task 8: CSV writer

**Files:**
- Create: `src/process_resume_banks/writer.py`
- Create: `tests/test_writer.py`

**Step 1: Write the failing test**

```python
# tests/test_writer.py
from datetime import date
from pathlib import Path
from process_resume_banks.models import Transaction, Statement
from process_resume_banks.writer import write_csv


def test_write_csv_creates_file(tmp_path: Path):
    statement = Statement(
        cierre=date(2025, 5, 29),
        vencimiento=date(2025, 6, 6),
        transactions=[
            Transaction(
                fecha=date(2025, 5, 18),
                comprobante="008423",
                referencia="SERVICIOS SAN JORGE",
                monto_pesos=20000.00,
                monto_dolares=0.00,
                tipo="consumo",
            ),
        ],
    )
    output = tmp_path / "test.csv"
    write_csv(statement, output)
    assert output.exists()


def test_write_csv_pipe_separator(tmp_path: Path):
    statement = Statement(
        cierre=date(2025, 5, 29),
        vencimiento=date(2025, 6, 6),
        transactions=[
            Transaction(
                fecha=date(2025, 5, 18),
                comprobante="008423",
                referencia="SERVICIOS SAN JORGE",
                monto_pesos=20000.00,
                monto_dolares=0.00,
                tipo="consumo",
            ),
        ],
    )
    output = tmp_path / "test.csv"
    write_csv(statement, output)
    lines = output.read_text().strip().split("\n")
    assert len(lines) == 2  # header + 1 data row
    assert lines[0] == "fecha|comprobante|referencia|monto_pesos|monto_dolares|tipo|cierre|vencimiento"
    assert lines[1] == "2025-05-18|008423|SERVICIOS SAN JORGE|20000.00|0.00|consumo|2025-05-29|2025-06-06"


def test_write_csv_negative_amount(tmp_path: Path):
    statement = Statement(
        cierre=date(2025, 5, 29),
        vencimiento=date(2025, 6, 6),
        transactions=[
            Transaction(
                fecha=date(2025, 5, 21),
                comprobante="",
                referencia="BONIFICACION PROMOCION",
                monto_pesos=-4000.00,
                monto_dolares=0.00,
                tipo="bonificacion",
            ),
        ],
    )
    output = tmp_path / "test.csv"
    write_csv(statement, output)
    lines = output.read_text().strip().split("\n")
    assert "-4000.00" in lines[1]
```

**Step 2: Run test to verify it fails**

```bash
uv run pytest tests/test_writer.py -v
```

Expected: FAIL with `ImportError`.

**Step 3: Write implementation**

```python
# src/process_resume_banks/writer.py
"""CSV writer for credit card statement data."""

import csv
import logging
from pathlib import Path

from process_resume_banks.models import Statement

logger = logging.getLogger(__name__)

FIELDNAMES = [
    "fecha",
    "comprobante",
    "referencia",
    "monto_pesos",
    "monto_dolares",
    "tipo",
    "cierre",
    "vencimiento",
]


def write_csv(statement: Statement, output_path: Path) -> None:
    """Write statement transactions to a pipe-separated CSV file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, delimiter="|")
        writer.writeheader()

        for t in statement.transactions:
            writer.writerow({
                "fecha": t.fecha.isoformat(),
                "comprobante": t.comprobante,
                "referencia": t.referencia,
                "monto_pesos": f"{t.monto_pesos:.2f}",
                "monto_dolares": f"{t.monto_dolares:.2f}",
                "tipo": t.tipo,
                "cierre": statement.cierre.isoformat(),
                "vencimiento": statement.vencimiento.isoformat(),
            })

    logger.info("Wrote %d transactions to %s", len(statement.transactions), output_path)
```

**Step 4: Run tests to verify they pass**

```bash
uv run pytest tests/test_writer.py -v
```

Expected: 3 passed.

**Step 5: Commit**

```bash
git add src/process_resume_banks/writer.py tests/test_writer.py
git commit -m "feat: add pipe-separated CSV writer"
git push
```

---

### Task 9: CLI entry point

**Files:**
- Create: `src/process_resume_banks/cli.py`

**Step 1: Write the CLI**

```python
# src/process_resume_banks/cli.py
"""CLI entry point for processing credit card statements."""

import argparse
import logging
import sys
from pathlib import Path

from process_resume_banks.parser import parse_pdf
from process_resume_banks.writer import write_csv

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="process-resume-banks",
        description="Parse Santander Rio VISA credit card PDF statements into CSV",
    )
    parser.add_argument(
        "input",
        type=Path,
        help="Path to a PDF file or directory containing PDF files",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        default=Path("output"),
        help="Output directory for CSV files (default: output/)",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )
    return parser


def get_pdf_files(input_path: Path) -> list[Path]:
    """Get list of PDF files from input path."""
    if input_path.is_file():
        if input_path.suffix.lower() != ".pdf":
            raise ValueError(f"Not a PDF file: {input_path}")
        return [input_path]
    if input_path.is_dir():
        pdfs = sorted(input_path.glob("*.pdf"))
        if not pdfs:
            raise ValueError(f"No PDF files found in: {input_path}")
        return pdfs
    raise ValueError(f"Path does not exist: {input_path}")


def make_output_name(pdf_path: Path) -> str:
    """Generate output CSV filename from PDF filename."""
    stem = pdf_path.stem
    return f"{stem}.csv"


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    try:
        pdf_files = get_pdf_files(args.input)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)

    logger.info("Found %d PDF file(s) to process", len(pdf_files))

    errors = 0
    for pdf_path in pdf_files:
        try:
            statement = parse_pdf(pdf_path)
            output_path = args.output / make_output_name(pdf_path)
            write_csv(statement, output_path)
            logger.info(
                "OK: %s -> %s (%d transactions)",
                pdf_path.name,
                output_path,
                len(statement.transactions),
            )
        except Exception:
            logger.exception("FAIL: %s", pdf_path.name)
            errors += 1

    if errors:
        logger.error("%d file(s) failed", errors)
        sys.exit(1)

    logger.info("Done. %d file(s) processed successfully.", len(pdf_files))
```

**Step 2: Test it manually against real PDFs**

```bash
uv run process-resume-banks resumens/ --output output/ -v
```

Expected: processes all 9 PDFs and creates CSV files in output/.

**Step 3: Verify output**

```bash
head -5 output/*.csv
```

Check that headers and data look correct.

**Step 4: Commit**

```bash
git add src/process_resume_banks/cli.py
git commit -m "feat: add CLI entry point for processing PDF statements"
git push
```

---

### Task 10: Integration test against real PDFs and regex tuning

**Files:**
- Modify: `src/process_resume_banks/parser.py` (adjust regexes as needed)
- Modify: `tests/test_parser.py`

**Step 1: Run against all PDFs and inspect output**

```bash
uv run process-resume-banks resumens/ --output output/ -v 2>&1 | tee /tmp/run_output.txt
```

**Step 2: Check each CSV for correctness**

For each output CSV, verify:
- All transactions from the PDF are captured
- Amounts match the PDF
- Dates are correct
- No duplicate or missing entries

```bash
for f in output/*.csv; do echo "=== $f ===" && wc -l "$f" && head -3 "$f" && echo; done
```

**Step 3: Compare against a manually-counted PDF**

Open one PDF and count transactions manually. Compare with the CSV line count.

**Step 4: Adjust regexes if needed**

If transactions are being missed, extract raw text and debug:

```bash
uv run python -c "
import pdfplumber
with pdfplumber.open('resumens/Resumen de tarjeta de crédito VISA-06-06-2025.pdf') as pdf:
    for line in pdf.pages[0].extract_text().split('\n'):
        print(repr(line))
"
```

**Step 5: Run full test suite**

```bash
uv run pytest -v
```

Expected: all tests pass.

**Step 6: Commit any fixes**

```bash
git add -u
git commit -m "fix: tune regex patterns for accurate transaction extraction"
git push
```

---

### Task 11: Final cleanup and PR

**Files:**
- Review all files for quality

**Step 1: Run all tests one final time**

```bash
uv run pytest -v
```

**Step 2: Run the tool one final time to verify end-to-end**

```bash
rm -rf output/
uv run process-resume-banks resumens/ --output output/ -v
ls -la output/
```

**Step 3: Verify .gitignore is working**

```bash
git status
```

Expected: no PDFs, no CSVs, no output/ files shown.

**Step 4: Final commit if needed**

```bash
git add -u
git commit -m "chore: final cleanup and polish"
git push
```

**Step 5: Verify GitHub repo looks clean**

```bash
gh repo view --web
```

Confirm no personal data was pushed.
