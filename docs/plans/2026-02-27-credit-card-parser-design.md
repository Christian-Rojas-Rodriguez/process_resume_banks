# Credit Card Statement Parser - Design Document

**Date:** 2026-02-27
**Status:** Approved

## Problem

Parse Santander Rio VISA credit card PDF statements and extract transaction data into CSV files with `|` separator. This is a portfolio project demonstrating data engineering skills.

## Input

- PDF files from Santander Rio VISA credit card statements
- Located in `resumens/` directory (gitignored - contains personal financial data)
- 9 statements covering Jun 2025 - Feb 2026
- Each PDF is ~7 pages, but transaction data is on page 1 only

## PDF Structure (Page 1)

```
Header: Bank name, account info, closing date, due date, limits
SALDO ANTERIOR line
Bonification lines (negative amounts)
─────────────────────────────────
Transaction lines:
  [Month] [Day] [Voucher] [Flag] [Merchant Name]    [Amount $]  [Amount U$S]
  25 Mayo  18 008423 K  SERVICIOS SAN JORGE           20.000,00
           22 550343 *  APPYPF 00236 COMBUST           45.998,30
─────────────────────────────────
Tarjeta XXXX Total Consumos de [NAME]    [Total $]  [Total U$S]
Plan V installment info
SALDO ACTUAL / PAGO MINIMO
```

Pages 2-7: Legal text, rate information, notices (not extracted).

## Output

One CSV per PDF in `output/` directory (also gitignored).

### CSV Format (pipe-separated)

```
fecha|comprobante|referencia|monto_pesos|monto_dolares|tipo|cierre|vencimiento
2025-05-18|008423|SERVICIOS SAN JORGE|20000.00|0.00|consumo|2025-05-29|2025-06-06
2025-05-22|550343|APPYPF 00236 COMBUST|45998.30|0.00|consumo|2025-05-29|2025-06-06
2025-05-21||BONIFICACION PROMOCION|-4000.00|0.00|bonificacion|2025-05-29|2025-06-06
```

## Architecture

### Project Structure

```
process_resume_banks/
├── pyproject.toml
├── .gitignore
├── .python-version
├── README.md
├── src/
│   └── process_resume_banks/
│       ├── __init__.py
│       ├── cli.py          # CLI entry point (argparse)
│       ├── parser.py       # PDF parsing logic (pdfplumber)
│       ├── models.py       # Dataclasses (Transaction, Statement)
│       └── writer.py       # CSV output with | separator
├── tests/
│   ├── __init__.py
│   ├── test_parser.py
│   └── test_writer.py
├── resumens/               # GITIGNORED
└── output/                 # GITIGNORED
```

### Technology

- **Python 3.12+** with `uv` for package management
- **pdfplumber** for PDF text extraction
- **dataclasses** for data models (stdlib)
- **argparse** for CLI (stdlib)
- **csv** module for output (stdlib)
- **pytest** for testing

### Data Flow

```
PDF files → pdfplumber (page 1 text) → regex parsing → Transaction dataclasses → CSV writer → .csv files
```

### Key Transformations

- Argentine number format `20.000,00` → `20000.00`
- Spanish dates `25 Mayo 18` → ISO 8601 `2025-05-18`
- Negative amounts (bonifications) marked with trailing `-`
- Transaction type inferred: `consumo` vs `bonificacion`

### CLI Interface

```bash
uv run process-resume-banks resumens/ --output output/
uv run process-resume-banks resumens/single-file.pdf --output output/
```

## Security / Privacy

- `.gitignore` blocks: `resumens/`, `output/`, `*.pdf`, `*.csv`
- No personal data committed to repo
- Sample/mock data used in tests only

## Git Workflow

- GitHub repo managed with `gh`
- Feature branches for each component
- PRs for integration
- Conventional commits

## Future Extensions (not in scope now)

- Consolidated CSV across all statements
- Spending analytics (categories, trends)
- Installment (cuotas) tracking
- Statement metadata extraction (balances, rates)
- Support for other bank formats
