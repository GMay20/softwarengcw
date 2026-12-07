# Tools Used — and exactly how

Working directory for every command: `C:\Users\malac\OneDrive\Desktop\softwareng\CampusEats`
(Skip to the "Run-history convention" at the bottom for how outputs are archived.)

## Inventory

| Tool | Version | Role | Saved output |
|---|---|---|---|
| Ruff | 0.17.6 | Static lint (bugbears, complexity, modernisation) | `before/ruff.txt` + history |
| Radon | 6.0.1 | Cyclomatic complexity (`cc -s -a`) | `before/radon.txt` + history |
| pytest + pytest-cov | 9.2.0 / 7.1.0 (coverage 7.18.0) | Regression tests + coverage | `before/pytest-cov.txt` + history |
| Python | 3.15.0 | Interpreter / virtual environment | — |
| pip | 26.3 | Dependency installation | — |
| Git | 2.56.1.windows.2 | Clone, status, diffs, retrieving original file | `git diff` |
| VS Code CLI | 1.149.0 | Open workspace, list extensions | `.vscode/settings.json` |
| PowerShell + cmd.exe | (Windows) | File inspection, redirection of tool output | — |
| OpenCode agent (LLM: Big Pickle) | — | Analysis, test authoring, refactoring, report drafting | `BUGS.md`, `REFACTORING.md` |
| **Installed, not yet run** | mypy 2.4.1, vulture 2.16, pip-audit 2.10.1 | Optional quality gates from `requirements.txt` | — |

## Core analysis tools

### Ruff — `ruff check`
```powershell
cmd /c ".\\.venv\\Scripts\\ruff.exe check campuseats/receipt.py > before\\ruff.txt 2>&1"
```
- Reports 11 findings: 1× `C901` (`format_receipt`, 10 > 8), 4× `PLR2004` magic numbers,
  4× `UP031` percent-format, 1× `SIM401`, 1× `RET505`. Exit code is 1 when findings exist,
  so `2>&1` matters: the summary ("Found 11 errors") stays in the saved file.
- Config comes from the repo's `ruff.toml` (rules `E,F,W,N,B,SIM,UP,C90,RET,PLR2004`,
  `max-complexity = 8`), invoked from the repo root so it is picked up automatically.
- Used to justify R1 (C901), R4 (PLR2004), R5 (UP031), R6 (SIM401/RET505).

### Radon — `radon cc`
```powershell
cmd /c ".\\.venv\\Scripts\\radon.exe cc campuseats/receipt.py -s -a > before\\radon.txt 2>&1"
```
- `cc` = cyclomatic complexity per block, `-s` = show score/rank, `-a` = average.
- Result: `format_receipt` **C (11)**; `receipt_for` A(3), `receipt_width` A(2),
  `_unused_divider`/`format_line`/`short_receipt` A(1); average **A (3.17)**.
- Used to justify R1 (split the C-ranked function) and to show R3 removes an analysed block.

### pytest + pytest-cov
```powershell
cmd /c ".\\.venv\\Scripts\\python.exe -m pytest --cov=campuseats --cov-report=term-missing tests > before\\pytest-cov.txt 2>&1"
```
- `pyproject.toml` already sets `testpaths = ["tests"]`, `pythonpath = ["."]`, `addopts = "-q"`,
  so no `PYTHONPATH` fiddling is needed.
- Baseline: **26 passed**, overall 58%, `receipt.py` **43%**.
- Phase 2 final snapshot: **46 passed**, overall **69%**, `receipt.py` **100%**
  (65 statements, 24 branches). The intermediate 45-test/99% snapshot was taken
  before the one-shot iterable regression test and fix.
- Focused run used while writing tests:
  ```powershell
  .\.venv\Scripts\python.exe -m pytest tests/test_receipt.py --cov=campuseats.receipt --cov-report=term-missing -q
  ```
- Purpose: safety net — the 20 receipt tests are the evidence that refactoring preserves behaviour.

## Supporting tools

### Git
```powershell
git clone https://github.com/BrunelTeaching/CampusEats.git "C:\Users\malac\OneDrive\Desktop\softwareng\CampusEats"
git log --oneline -5
git status -sb
git branch -a
git diff --stat
git check-ignore -v before/ruff.txt
```
Used to clone the repo, confirm `main` tracks `origin/main`, verify `before/`/`after/` are already
git-ignored, and (later) to load the original `receipt.py` via
`git show HEAD:campuseats/receipt.py` for a differential output check.

### Python / pip
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip -q
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
Created an isolated environment (`.venv/`, already git-ignored) and installed the
dev-tool set from `requirements.txt`. All tool invocations use the venv executables explicitly,
so they are independent of the shell's active environment.

### VS Code
```powershell
code --version                       # 1.149.0
code --list-extensions               # confirms ms-python.python, Pylance, debugpy
code -n .                            # opens the repo in a new window
```
Plus `.vscode/settings.json` (created, then locally excluded from Git via `.git/info/exclude`):
```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
  "python.terminal.activateEnvironment": true,
  "python.testing.pytestEnabled": true,
  "python.testing.unittestEnabled": false,
  "python.testing.pytestArgs": ["tests"]
}
```

### PowerShell / cmd.exe
- `Get-ChildItem`, `Get-Content`, `Test-Path`, `Select-String`, `New-Item`, `Add-Content`
  for inspection and file setup.
- **Redirection detail:** commands are wrapped in `cmd /c "... > file 2>&1"` because
  PowerShell's native `2>&1` can wrap stderr lines in `ErrorRecord` formatting. `cmd.exe`
  writes the tool's literal stdout+stderr, which is what a marker re-running the command
  would see.

### OpenCode agent (LLM)
Prompts used in this session (paraphrased for the report):
1. *"Review `campuseats/receipt.py`; name each smell, map it to the Ruff/Radon finding, and
   propose a split of `format_receipt` that preserves output byte-for-byte."*
2. *"List edge-case tests for the member tiers, `WELCOME`/`HALF` promos and negative totals
   that would push `receipt.py` coverage above 90%."*
3. *"Give a refactoring plan of ≥3 distinct refactorings, each traceable to a tool finding,
   with no behaviour change, bugs left unfixed."*

The agent's work is reproducible from the commands above; its notes live in `BUGS.md` and
`REFACTORING.md`.

## Run-history convention

- `before/ruff.txt`, `before/radon.txt`, `before/pytest-cov.txt` are the **baseline** captured
  before any code change and are never overwritten (a marker re-runs these against the original
  state).
- Every later run gets its own folder, `before/history/<YYYYMMDD-HHMMSS>/`, holding one file per
  tool actually used (`ruff.txt`, `radon.txt`, `pytest-cov.txt`) plus `instruction.txt` (what was
  planned vs accomplished for that run), with one row per run in `before/RUNS.md`. Runs that
  implement a named plan step append `-Phase-<N>-Step-<N>`:

  ```
  before/history/
  ├── 20261206-223532-Phase-0-Step-0/    # pre-phase cosmetic change (R7)
  │   ├── instruction.txt
  │   ├── ruff.txt
  │   ├── radon.txt
  │   └── pytest-cov.txt
  └── 20261206-230955-Phase-1-Step-1/    # Phase 1, Step 1 (R3, dead code)
      ├── instruction.txt
      ├── ruff.txt
      ├── radon.txt
      └── pytest-cov.txt
  ```

  If two runs start in the same second, the folder is suffixed (`...-2`).
- The final post-refactor snapshot goes to `after/` using the same three commands (as instructed),
  so `before/` vs `after/` stays the official comparison and `before/history/` is the audit trail.
