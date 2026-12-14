# B3 Industrial Toolkit

Open-source Python toolkit for generic manufacturing KPIs, inventory reconciliation and stored Excel error diagnostics. Python 3.10+; Apache-2.0.

## Install and test

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
b3toolkit --help
```

## Release candidate 1.0.0rc1

- [Cross-platform CI](https://github.com/b3o11/b3-industrial-toolkit/actions/runs/49269509294): successful.
- [Dependency audit](https://github.com/b3o11/b3-industrial-toolkit/actions/runs/49269509281): successful at the audited revision.

The workbook scanner reads stored errors; it does not recalculate formulas. Use synthetic or authorized data only. This is an independent reconstruction; original V0.3 source is unavailable. No commercial B3 source or real plant data is intended for inclusion. Not a safety-critical control system. Stable release review remains pending.
