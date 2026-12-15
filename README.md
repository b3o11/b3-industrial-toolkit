# B3 Industrial Toolkit

Open-source Python toolkit for generic manufacturing KPIs, inventory reconciliation and stored Excel error diagnostics. Python 3.10+; Apache-2.0.

## Install and test

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
b3toolkit --help
```

## Historical checks for 1.0.0rc1

- [Cross-platform CI](https://github.com/b3o11/b3-industrial-toolkit/actions/runs/49269509294): successful.
- [Dependency audit](https://github.com/b3o11/b3-industrial-toolkit/actions/runs/49269509281): successful at the audited revision.

The workbook scanner reads stored errors; it does not recalculate formulas. Use synthetic or authorized data only. This is an independent reconstruction; original V0.3 source is unavailable. No commercial B3 source or real plant data is intended for inclusion. Not a safety-critical control system. Stable release review remains pending.

## Quick start: synthetic manufacturing examples

After installation, run these commands in a terminal. All quantities below are fictional; use consistent units.

| Task | Command | Inputs |
| --- | --- | --- |
| Material yield | `b3toolkit yield 960 1000` | Output and input mass in kg |
| Rejection rate | `b3toolkit rejection 5 100` | Rejected and total pieces |
| Productivity | `b3toolkit productivity 120 8` | Output and hours |
| OEE | `b3toolkit oee 480 420 0.5 800 780` | Planned minutes, run minutes, ideal minutes per piece, total and good pieces |
| Inventory reconciliation | `b3toolkit reconcile 100 30 20 108` | Opening, receipts, issues, counted quantity |
| Downtime | `b3toolkit downtime 480 60` | Planned and stopped minutes |

For workbook diagnostics, run `b3toolkit scan sample.xlsx errors.csv` using an authorized workbook. The scanner reports stored errors, not newly calculated formula results. Review results before using them in operational decisions.

Use `b3toolkit --help` or `b3toolkit oee --help` for argument details. To report reproducible problems, include the toolkit version, Python version, command and a minimal synthetic example. Never attach confidential plant or customer data.

## Bulk inventory reconciliation (1.0.0rc2)

```sh
b3toolkit reconcile-csv examples/inventory.csv report.csv
```

Required CSV headers: `sku,opening,receipts,issues,counted`. Extra columns are ignored. Expected stock is opening + receipts - issues; variance is counted - expected. Use one row per SKU and consistent units. Blank or duplicate SKUs, invalid quantities and negative expected stock are rejected. The tool accepts up to 100,000 records and refuses to overwrite an existing report. The example dataset is entirely fictional. The repository and unpacked source distribution include `examples/inventory.csv`. The wheel omits the sample. After a wheel installation, supply your own CSV path or copy the sample from the matching source distribution.

Reconciliation uses 128 significant decimal digits and rejects calculations that would lose precision. Exact subnormal results down to `1e-1000126` are supported. CSV input must use balanced quotes around quoted fields.
