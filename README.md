# moneylint

AST-based static analyzer flagging floating-point currency arithmetic and unsafe rounding patterns.

## Overview

Floating-point representations (IEEE 754) introduce binary rounding approximations that compound across transaction ledgers. moneylint audits Python abstract syntax trees for direct float literal assignments to monetary fields, unrounded monetary division, and currency operand mixing before code enters production pipelines.

## Rule Catalog

| Code | Severity | Description |
|---|---|---|
| ML001 | error | Float literal assigned to a monetary variable (e.g. `price = 9.99`) |
| ML002 | error | Binary arithmetic combining float constants and monetary values |
| ML003 | warning | Division on monetary variables without explicit quantize or round |
| ML004 | error | Binary operations mixing different currency tokens (e.g. `usd + eur`) |
| ML005 | warning | Decimal expression without quantization before storage |

## Installation

```bash
pip install -r requirements.txt
pip install -e .
```

## Usage

Audit a single file or an entire directory tree:

```bash
python -m moneylint.cli check src/
```

Fail CI builds when violations are detected:

```bash
python -m moneylint.cli check src/ --strict
```

Output violations as structured JSON for automation:

```bash
python -m moneylint.cli check src/ --format json
```

List registered rules:

```bash
python -m moneylint.cli rules
```

## CI Integration

Add to your GitHub Actions workflow:

```yaml
- name: Run moneylint
  run: python -m moneylint.cli check . --strict
```

## Architecture

- `moneylint.rules`: Rule codes, descriptions, and severity mappings
- `moneylint.detector`: AST node visitor inspecting identifiers, literals, and binary operations
- `moneylint.analyzer`: File loader and AST parser engine
- `moneylint.reporter`: Text and JSON output formatting
- `moneylint.cli`: Command line runner supporting glob traversal and strict exit codes

## Testing

```bash
python -m pytest tests/
```

## License

MIT
