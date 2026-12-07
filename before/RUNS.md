# Tool Run History

`before/*.txt` = **baseline** (original `receipt.py`, original 1-test `test_receipt.py`).
Never overwritten — this is what a marker re-runs as the "before" state.

Every later run gets its own folder, `before/history/<YYYYMMDD-HHMMSS>/`, containing one file
per tool used (`ruff.txt`, `radon.txt`, `pytest-cov.txt`) plus `instruction.txt`, a short note of
what was planned versus accomplished for that run. Runs that belong to a named refactoring step
are suffixed with the phase and step:
`before/history/<YYYYMMDD-HHMMSS>-Phase-<N>-Step-<N>/`
(e.g. `20261206-230955-Phase-1-Step-1`). One row per run is logged here. `after/` stays
reserved for the final post-refactoring snapshot.

| Run | Timestamp | Tool | Command (from repo root) | Headline result | File |
|---|---|---|---|---|---|
| Baseline | initial | Ruff | `ruff check campuseats/receipt.py` | **11 errors** | `before/ruff.txt` |
| Baseline | initial | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` **C (11)**, avg **A (3.17)** | `before/radon.txt` |
| Baseline | initial | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **26 passed**, total 58%, receipt 43% | `before/pytest-cov.txt` |
| Baseline+tests (focused) | initial | pytest-cov | `python -m pytest tests/test_receipt.py --cov=campuseats.receipt --cov-report=term-missing -q` | **20 passed**, receipt **99%** | not saved (pre-history) |
| Phase 0 Step 0 — R7 rename/annotation | 20261206-223532 | Ruff | `ruff check campuseats/receipt.py` | **11 errors** (unchanged; cosmetic change) | `before/history/20261206-223532-Phase-0-Step-0/ruff.txt` |
| Phase 0 Step 0 — R7 rename/annotation | 20261206-223532 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` **C (11)** (unchanged) | `before/history/20261206-223532-Phase-0-Step-0/radon.txt` |
| Phase 0 Step 0 — R7 rename/annotation | 20261206-223532 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 67%, receipt **99%** | `before/history/20261206-223532-Phase-0-Step-0/pytest-cov.txt` |
| Phase 1 Step 1 — R3 remove dead code | 20261206-230955 | Ruff | `ruff check campuseats/receipt.py` | **11 errors** (unchanged; deletion only) | `before/history/20261206-230955-Phase-1-Step-1/ruff.txt` |
| Phase 1 Step 1 — R3 remove dead code | 20261206-230955 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` **C (11)**; 5 blocks, avg **A (3.6)** | `before/history/20261206-230955-Phase-1-Step-1/radon.txt` |
| Phase 1 Step 1 — R3 remove dead code | 20261206-230955 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 68%, receipt **100%** | `before/history/20261206-230955-Phase-1-Step-1/pytest-cov.txt` |
| Phase 1 Step 2 — R6 simplify lookup/loop | 20261207-001016 | Ruff | `ruff check campuseats/receipt.py` | **9 errors** (was 11; SIM401 + RET505 cleared) | `before/history/20261207-001016-Phase-1-Step-2/ruff.txt` |
| Phase 1 Step 2 — R6 simplify lookup/loop | 20261207-001016 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` **C (11)**; `receipt_for` A (3)→**A (2)**; avg **A (3.4)** | `before/history/20261207-001016-Phase-1-Step-2/radon.txt` |
| Phase 1 Step 2 — R6 simplify lookup/loop | 20261207-001016 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 67%, receipt **100%** (48 stmts, 22 branches) | `before/history/20261207-001016-Phase-1-Step-2/pytest-cov.txt` |
| Phase 1 Step 3 — R5 replace percent formatting | 20261207-001224 | Ruff | `ruff check campuseats/receipt.py` | **5 errors** (was 9; UP031×4 cleared) | `before/history/20261207-001224-Phase-1-Step-3/ruff.txt` |
| Phase 1 Step 3 — R5 replace percent formatting | 20261207-001224 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` **C (11)**; 5 blocks, avg **A (3.4)** | `before/history/20261207-001224-Phase-1-Step-3/radon.txt` |
| Phase 1 Step 3 — R5 replace percent formatting | 20261207-001224 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 67%, receipt **100%** (48 stmts, 22 branches) | `before/history/20261207-001224-Phase-1-Step-3/pytest-cov.txt` |
| Phase 1 Step 4 — R4 named constants | 20261207-001453 | Ruff | `ruff check campuseats/receipt.py` | **1 error** (was 5; PLR2004×4 cleared; only C901 left) | `before/history/20261207-001453-Phase-1-Step-4/ruff.txt` |
| Phase 1 Step 4 — R4 named constants | 20261207-001453 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` **C (11)**; 5 blocks, avg **A (3.4)** | `before/history/20261207-001453-Phase-1-Step-4/radon.txt` |
| Phase 1 Step 4 — R4 named constants | 20261207-001453 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 68%, receipt **100%** (55 stmts, 22 branches) | `before/history/20261207-001453-Phase-1-Step-4/pytest-cov.txt` |
| Phase 1 Step 5 — R2 deduplicate rows/TOTAL | 20261207-001637 | Ruff | `ruff check campuseats/receipt.py` | **1 error** (C901 now 9 > 8, was 10 > 8) | `before/history/20261207-001637-Phase-1-Step-5/ruff.txt` |
| Phase 1 Step 5 — R2 deduplicate rows/TOTAL | 20261207-001637 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` C (11)→**B (10)**; `receipt_for` A (3); 7 blocks, avg **A (2.86)** | `before/history/20261207-001637-Phase-1-Step-5/radon.txt` |
| Phase 1 Step 5 — R2 deduplicate rows/TOTAL | 20261207-001637 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 68%, receipt **100%** (56 stmts, 20 branches) | `before/history/20261207-001637-Phase-1-Step-5/pytest-cov.txt` |
| Phase 1 Step 6 — R1 extract methods | 20261207-001851 | Ruff | `ruff check campuseats/receipt.py` | **0 errors** — "All checks passed!" | `before/history/20261207-001851-Phase-1-Step-6/ruff.txt` |
| Phase 1 Step 6 — R1 extract methods | 20261207-001851 | Radon | `radon cc campuseats/receipt.py -s -a` | `format_receipt` B (10)→**A (5)**; 10 blocks, avg **A (2.5)** | `before/history/20261207-001851-Phase-1-Step-6/radon.txt` |
| Phase 1 Step 6 — R1 extract methods | 20261207-001851 | pytest-cov | `python -m pytest --cov=campuseats --cov-report=term-missing tests` | **45 passed**, total 69%, receipt **100%** (64 stmts, 24 branches) | `before/history/20261207-001851-Phase-1-Step-6/pytest-cov.txt` |
| Phase 1 Step 6 — R1 differential check | 20261207-001851 | diff script | `python diff_check_receipt.py` (original from `git show HEAD:`) | **932 cases, 0 mismatches** | `before/history/20261207-001851-Phase-1-Step-6/diff-check.txt` |

## Reading the table

- R7 is cosmetic, so Ruff/Radon staying at 11 / C(11) is the **expected** result, not a failure.
  The measurable improvement was delivered by R1–R6.
- The jump in tests/coverage between baseline and R7 comes from the 19 new receipt tests, not
  from the rename.
- Every Phase 0/1 step now has one Ruff, one Radon and one pytest-cov row; each File cell points
  into that step's `before/history/<timestamp>/` folder.
- Each file inside a `history/<timestamp>/` folder is the complete raw output of that tool for
  that run (stdout+stderr), captured with `> file 2>&1` via `cmd /c`.
- Only tools actually run in a batch get a file; the folder is the run identifier, so filenames
  stay as the plain tool name.
- `before/cov.txt` and `after/cov.txt` are byte-identical copies of the corresponding
  `pytest-cov.txt` files, added because `check_submission.sh` looks for `cov*.txt`.
- The final Phase 3 snapshot was written flat to `after/` (with the same three commands) rather
  than a history folder, because `after/` is reserved for the single final post-refactor state.
  The Phase 3 pytest-cov output is also copied byte-for-byte to `after/cov.txt`.
