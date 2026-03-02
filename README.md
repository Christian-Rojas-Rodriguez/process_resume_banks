# process-resume-banks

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
