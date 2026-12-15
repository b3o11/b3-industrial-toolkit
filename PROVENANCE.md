# Source and privacy review for 1.0.0

The public history begins at 39fa19a. The README and 0.4.0 changelog
describe an independent reconstruction of generic manufacturing calculations.
The original 0.3 source was unavailable. Commits 855db39, 793a20c, 0d12543,
7a11177 and f75b00e describe restored release or archive tests. Those descriptions
are historical claims. No independent archive hashes or original source were
available for comparison. Maintainers should confirm rights to the restored
material before publication. The release checklist records Apache-2.0 approval.

The rc1 and rc2 tags point to d72cf1d and f04bc1d. Bulk reconciliation and
the fictional DEMO rows entered between those tags. PR #1 adds numerical,
input validation, worksheet and packaging fixes. The only declared runtime
dependency is openpyxl. No vendored library, plant workbook or database was found.
The initial Apache license included unrelated Airflow and font notices removed
in 611ab3f. No corresponding assets were found.

## Audit scope

At 94c5e4dd4970e23f8d401f4530268f95a89562a4 the checkout had 28 tracked files.
A full clone including main, both candidate tags, the PR branch and GitHub
test merge 192d6a7 covered 41 commits and 49 distinct text blobs.
Git fsck passed. The review enumerated paths with git rev-list --objects --all,
decoded each blob and commit with git cat-file, and screened for key headers,
credential names and prefixes, long encoded strings, addresses, local paths,
commercial identifiers and confidentiality markers. Review included imports,
the sample rows, notices and commit identities.

No apparent secrets or proprietary data surfaced. Matches included Git signatures,
workflow references, documentation and test names. Public commit metadata includes
a personal email address. No history was rewritten. Pattern matching cannot prove
ownership or exclude unmarked copied code. Private repositories, unreachable objects
and external archives were outside scope.
