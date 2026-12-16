# Status

Branch: `cursor/directory-bundle-c4e9`

Done: Directory edition at `directory/venturine/` for an unverified-org submission. Skills, agents, formulas, handoff spec, and license are in that folder. Calculator programs stay at the repository root. Full test suite: 574 tests OK, including `tests/test_directory_bundle.py`.

Pending: Owner review of the capability loss (no engine-validated calculation, no handoff validator, no receipt) before any directory resubmission. PR not merged.

Issues: `claude plugin validate . --strict` and `claude plugin validate directory/venturine --strict` both passed (CLI 2.1.153). That command does not check the directory file-type rules.

Next action: Open the PR. After the owner accepts the loss, submit `directory/venturine` (the main tree URL only after merge). Verified Organization status is still required to list the calculator programs.
