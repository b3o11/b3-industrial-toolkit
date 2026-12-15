# Changelog

## 1.0.0 (unreleased)
- Validate OEE boundaries before rounding and preserve small inventory movements during cancellation.
- Handle exact subnormal quantities consistently and report unsupported exponents as validation errors.
- Reject malformed CSV records and enforce workbook limits even when worksheet dimensions are inaccurate.
- Include the fictional inventory example in source distributions only. Test installed wheels outside the checkout.

## 1.0.0rc2
- Add bulk CSV inventory reconciliation with input validation and overwrite protection.
- Add fictional inventory dataset and CLI usage documentation.
- Add quick-start and batch regression tests.
- Release candidate; final verification required.

## 0.7.0 — release candidate preparation
- Add CLI version reporting and five CLI regression tests.
- Add package description and README metadata.
- Configure Linux, Windows and macOS CI on Python 3.10 and 3.13; remote execution pending.
## 0.6.0
- Workbook archive preflight and report escaping; contribution and security policies.
## 0.5.0
- Inventory reconciliation, downtime analytics and Excel export.
## 0.4.0
- Independent reconstruction of generic industrial toolkit; original 0.3 source unavailable.

## 1.0.0rc1
- Add declared worksheet size limit and explicit OEE total validation.
- Add three regression tests.
