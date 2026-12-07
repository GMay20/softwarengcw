# Refactoring Log — `campuseats/receipt.py`

Status: **R1–R7 all applied**; Phase 1 refactoring complete; **Phase 2 complete**
(final `after/` snapshot, one-page report, Session 2 transcript and commits); **Phase 3 complete**
(flat `after/` snapshot rerun, per-step bookkeeping and `before/RUNS.md` reconciliation).

## Plan status

| ID | Refactoring | Tool justification | Status |
|---|---|---|---|
| R1 | **Extract Method** — split `format_receipt` into `_member_discount`, `_apply_promo`, `_footer`; reuse R2's `_rows`/`_total_line` | Ruff `C901 10 > 8`; Radon `C (11)` | **Applied** |
| R2 | **Remove Duplication** — shared row builder + TOTAL line | Same loop/TOTAL built 2–3× | **Applied** |
| R3 | **Remove Dead Code** — delete `_unused_divider` | No references; only uncovered line | **Applied** |
| R4 | **Replace Magic Numbers** — named constants for 50/20/30/10 and rates | Ruff 4× `PLR2004` | **Applied** |
| R5 | **Replace `%`-formatting** — f-strings | Ruff 4× `UP031` | **Applied** |
| R6 | **Simplify Conditional/Lookup** — `MENU.get`, drop `else`, `for` over `while` | Ruff `SIM401`, `RET505` | **Applied** |
| R7 | **Rename + annotation** (cosmetic) | Readability / static typing | **Applied** (absorbed by R1) |

## Per-step deltas (Ruff / Radon / tests)

All seven runs are indexed in `before/RUNS.md`; the full raw outputs are in the matching
`before/history/<timestamp>/` folder.

| Step | Refactoring | Ruff | Radon (`format_receipt`) | Tests |
|---|---|---|---|---|
| Phase 0 Step 0 | R7 rename/annotation | 11 → **11** | C (11) → **C (11)** | 26 → **45** (tests added; not R7) |
| Phase 1 Step 1 | R3 remove dead code | 11 → **11** | C (11) → **C (11)** | 45 → **45** |
| Phase 1 Step 2 | R6 simplify lookup/loop | 11 → **9** | C (11) → **C (11)**; `receipt_for` A (3) → **A (2)** | 45 → **45** |
| Phase 1 Step 3 | R5 replace percent formatting | 9 → **5** | C (11) → **C (11)** | 45 → **45** |
| Phase 1 Step 4 | R4 named constants | 5 → **1** | C (11) → **C (11)** | 45 → **45** |
| Phase 1 Step 5 | R2 remove duplication | 1 → **1** | C (11) → **B (10)** | 45 → **45** |
| Phase 1 Step 6 | R1 extract methods | 1 → **0** | B (10) → **A (5)** | 45 → **45** |

The final post-audit state, after the one-shot iterable regression fix and its test, is
Ruff **0**, Radon **A (5)** for `format_receipt`, and pytest **46 passed**.

## R7 — applied 2026-12-06, 22:35

### R7a — Rename local `grand` → `final_total`

`grand` appeared 13 times inside `format_receipt` (`receipt.py` lines 25–49). It is a local
variable only, so no caller, signature or output changed. Rationale: "grand" is a slang term
for a total that reads ambiguously next to the parameter `total`; `final_total` states that it is
the value **after** member/promo adjustments and clamping.

### R7b — Annotation `receipt_width(w: int | None = None)`

Was `w: int = None`, which contradicts itself. The body (`return 20 if w is None`, else `w`)
and every return value are untouched, so runtime behaviour is identical. PEP 604 syntax is fine
for the project's `requires-python = ">=3.11"` and `target-version = "py311"`.

### Clarification note (why this is logged separately)

R7 is **cosmetic**: a local rename and a type annotation. It changes no observable behaviour,
does not reduce any Ruff finding, and does not reduce Radon complexity. It therefore does **not
count** towards the "3 distinct refactorings" the coursework asks for — those are R1–R6. It is
recorded here so that:

1. the diff in `receipt.py` is fully explained rather than looking like an unexplained change;
2. it is not mistaken for one of the substantive refactorings in §3 of the report;
3. it is clear that the test suite was not modified to accommodate it.

**R7 absorption confirmed in R1.** The rename survives as the single running-total local,
`final_total`, in `format_receipt`, and as the parameter name used by `_apply_promo()` and
`_footer()`; the annotation remains on `receipt_width(w: int | None = None)`. R7 therefore has
no separate runtime delta: its Phase 0 Step 0 row records only the cosmetic change and the
one-off jump from 26 to 45 tests caused by adding the safety-net tests, not by R7.

### Verification (identical commands, run at 20261206-223532)

| Check | Before R7 | After R7 | Expected? |
|---|---|---|---|
| Ruff | 11 errors | **11 errors** | Yes — cosmetic change |
| Radon `format_receipt` | C (11) | **C (11)** | Yes |
| Tests | 26 passed (baseline) | **45 passed** | 26 + 19 new receipt tests |
| `receipt.py` coverage | 43% | **99%** | From added tests, *not* R7 |
| Overall coverage | 58% | **67%** | From added tests |

Saved as `before/history/20261206-223532-Phase-0-Step-0/{ruff,radon,pytest-cov}.txt`; indexed in
`before/RUNS.md`. The baseline files in `before/` were not overwritten.

Diff: `git diff campuseats/receipt.py` — 13 renames plus the annotation line.

## R3 — Remove Dead Code (applied 2026-12-06, 23:09)

Deleted `_unused_divider` (formerly lines 8–9): a helper returning `"-" * 20` with no
references anywhere in `campuseats/` or `tests/`. It was also the only statement left
uncovered by the receipt tests, so its removal closes the last coverage gap.

| Check | Before R3 | After R3 |
|---|---|---|
| Ruff | 11 | **11** (expected: dead code is not lint-visible) |
| Radon block count | 6 | **5** |
| Radon average | A (3.17) | **A (3.6)** |
| Radon `format_receipt` | C (11) | **C (11)** |
| pytest | 45 passed | **45 passed** |
| `receipt.py` coverage | 99% | **100%** (51 stmts, 22 branches) |
| Overall coverage | 67% | **68%** |

The average complexity rising is an artefact of dropping an A(1) block from the denominator;
the number that matters, `format_receipt` C(11), is deliberately untouched until R1. Radon line
numbers shift by −4 (`format_receipt` 17→13, `receipt_for` 57→53, `receipt_width` 70→66).
Tests were not modified. Outputs: `before/history/20261206-230955-Phase-1-Step-1/`.

## R6 — Simplify Conditional and Lookup (applied 2026-12-07, 00:10)

Three independent simplifications, each clearing or supporting a specific lint finding:

1. **`MENU.get` (Ruff `SIM401`)** — `receipt_for` did
   `key = item.lower(); price = MENU[key] if key in MENU else 0.0`, which looks the key up twice.
   Now `price = MENU.get(item.lower(), 0.0)`. Default `0.0` is identical, so unknown items still
   price at zero.
2. **Drop redundant `else` (Ruff `RET505`)** — `receipt_width` ended with `else: return w` after a
   `return 20`; the `else` is now an unindented `return w`. Same two return paths.
3. **`for ... enumerate` instead of `while`** — `format_receipt`'s row loop is now
   `for i, item in enumerate(items)`, removing the manual `i = 0` / `i = i + 1` bookkeeping and the
   `while i < len(items)` condition. Iteration order and indices are unchanged.

| Check | Before R6 | After R6 |
|---|---|---|
| Ruff | 11 | **9** (`SIM401` + `RET505` cleared) |
| Remaining Ruff | C901×1, PLR2004×4, UP031×4 | **C901×1, PLR2004×4, UP031×4** |
| Radon `format_receipt` | C (11) | **C (11)** (R1's target) |
| Radon `receipt_for` | A (3) | **A (2)** |
| Radon block count / average | 5 / A (3.6) | **5 / A (3.4)** |
| pytest | 45 passed | **45 passed** |
| `receipt.py` coverage | 100% (51 stmts) | **100%** (48 stmts) |
| Overall coverage | 68% | **67%** |

The `enumerate` rewrite removes three statements from `format_receipt` (51→48 file total) but does
not lower its cyclomatic complexity: the `while` condition and the `for` are both one decision.
The overall-coverage dip from 68% to 67% is a denominator effect: three covered statements left
the count while the uncovered `pricing.py` lines stayed the same. Tests were not modified.
Outputs: `before/history/20261207-001016-Phase-1-Step-2/`.

## R5 — Replace Percent Formatting (applied 2026-12-07, 00:12)

Four `"%.2f" % value` expressions became `f"{value:.2f}"`:

| Function | Site |
|---|---|
| `format_line` | price column |
| `format_receipt` | `TOTAL` line |
| `short_receipt` | short `TOTAL` line |
| `receipt_for` | `TOTAL` line |

The `.rjust(6)` wrappers were deliberately kept rather than folding the width into the f-string:
`("%.2f" % price).rjust(6)` and `f"{price:6.2f}"` agree for ordinary prices, but `.rjust(6)` is the
literal original padding step, so the output cannot shift for edge values (large numbers, `inf`,
`nan`). For the float inputs used here the two string forms are otherwise equivalent.

| Check | Before R5 | After R5 |
|---|---|---|
| Ruff | 9 | **5** (`UP031`×4 cleared) |
| Remaining Ruff | C901×1, PLR2004×4 | **C901×1, PLR2004×4** |
| Radon `format_receipt` | C (11) | **C (11)** |
| Radon block count / average | 5 / A (3.4) | **5 / A (3.4)** |
| pytest | 45 passed | **45 passed** |
| `receipt.py` coverage | 100% | **100%** (48 stmts) |
| Overall coverage | 67% | **67%** |

Tests were not modified. Outputs: `before/history/20261207-001224-Phase-1-Step-3/`.

## R4 — Replace Magic Numbers (applied 2026-12-07, 00:14)

Seven module-level constants now sit under `HEADER`, replacing every literal in the pricing
comparisons and the rates that go with them:

```python
# Member discount tiers -- each rate applies when the order total is above its threshold.
MEMBER_TIER_HIGH = 50
MEMBER_TIER_MID = 20
MEMBER_RATE_HIGH = 0.15
MEMBER_RATE_MID = 0.10
MEMBER_RATE_LOW = 0.05

# Footer thresholds applied to the final total.
BONUS_TOTAL_THRESHOLD = 30
THANKS_TOTAL_THRESHOLD = 10
```

The comparisons stay strict (`total > MEMBER_TIER_HIGH`, not `>=`), and the rate literals are
unchanged, so pricing is identical. The `"MEMBER 15%"` display strings were deliberately left as
literals — deriving them from the rates risks formatting drift (`"15"` vs `"15.0"`) for no
behavioural gain.

| Check | Before R4 | After R4 |
|---|---|---|
| Ruff | 5 | **1** (`PLR2004`×4 cleared; only `C901` left) |
| Remaining Ruff | C901×1, PLR2004×4 | **C901×1** |
| Radon `format_receipt` | C (11) | **C (11)** (R1's target) |
| Radon block count / average | 5 / A (3.4) | **5 / A (3.4)** |
| pytest | 45 passed | **45 passed** |
| `receipt.py` coverage | 100% (48 stmts) | **100%** (55 stmts) |
| Overall coverage | 67% | **68%** |

Statement count rose by seven (the constants); `format_receipt` starts at line 24 now, shifting
Radon line numbers by +11. Tests were not modified.
Outputs: `before/history/20261207-001453-Phase-1-Step-4/`.

## R2 — Remove Duplication (applied 2026-12-07, 00:16)

`format_receipt` and `receipt_for` both hand-built the same two pieces: a `HEADER` plus one
`format_line` per item, and the padded `TOTAL` line. Two private helpers now own them:

```python
def _rows(items, prices):
    """Format one receipt row per item, pairing each item with its price."""
    return [format_line(item, prices[i]) for i, item in enumerate(items)]


def _total_line(total):
    """Format the padded TOTAL line."""
    return "TOTAL" + " " + f"{total:.2f}".rjust(6)
```

`format_receipt` starts from `[HEADER, *_rows(items, prices)]` and appends `_total_line(...)`.
`receipt_for` resolves its prices once, reuses `_rows`, then accumulates them in the original
order and appends `_total_line(...)`. `short_receipt` deliberately does **not** use `_total_line`:
its total has no `.rjust(6)` padding, so sharing it would change output.

`sum()` was deliberately avoided when totalling `receipt_for`: on Python 3.12+ it uses compensated
float summation, which can differ from left-to-right `total = total + price` in the last digit.

| Check | Before R2 | After R2 |
|---|---|---|
| Ruff | 1 (`C901 10 > 8`) | **1** (`C901 9 > 8`) |
| Radon `format_receipt` | C (11) | **B (10)** |
| Radon `receipt_for` | A (2) | **A (3)** (price pass is now separate) |
| Radon block count / average | 5 / A (3.4) | **7 / A (2.86)** |
| pytest | 45 passed | **45 passed** |
| `receipt.py` coverage | 100% (55 stmts) | **100%** (56 stmts, 20 branches) |
| Overall coverage | 68% | **68%** |

The move is a real deduplication, not just an extraction: the row loop lived inside
`format_receipt`, so sharing it also removed one decision from that function — hence C(11) → B(10)
before R1 has even run. Tests were not modified.
Outputs: `before/history/20261207-001637-Phase-1-Step-5/`.

## R1 — Extract Method (applied 2026-12-07, 00:18)

`format_receipt` was left as the only high-complexity block after R2. The pricing and footer rules
moved into three helpers; the function now only orchestrates them:

```python
def _member_discount(total):
    """Return the member-discounted total and the matching label line."""
    if total > MEMBER_TIER_HIGH:
        return total - total * MEMBER_RATE_HIGH, "MEMBER 15%"
    if total > MEMBER_TIER_MID:
        return total - total * MEMBER_RATE_MID, "MEMBER 10%"
    return total - total * MEMBER_RATE_LOW, "MEMBER 5%"


def _apply_promo(final_total, promo):
    """Return the total and label line after a recognised promo, else no label."""
    if promo == "WELCOME":
        return final_total - 2, "PROMO WELCOME"
    if promo == "HALF":
        return final_total * 0.5, "PROMO HALF"
    return final_total, None


def _footer(member, final_total):
    """Return the closing message line for the final total, or None."""
    if member and final_total > BONUS_TOTAL_THRESHOLD:
        return "You earned a bonus on this order!"
    if final_total > THANKS_TOTAL_THRESHOLD:
        return "Thanks for your order!"
    return None
```

`format_receipt` keeps the exact sequence: rows → member label → promo label → inline clamp →
TOTAL → footer. The three-line clamp stays inline as agreed; it no longer drives the grade.
The stale "God method" comment was removed and replaced with a docstring, since the function it
described no longer exists.

| Check | Before R1 | After R1 |
|---|---|---|
| Ruff | 1 (`C901 9 > 8`) | **0** — "All checks passed!" |
| Radon `format_receipt` | B (10) | **A (5)** |
| Radon `_member_discount` / `_apply_promo` / `_footer` | — | **A (3) / A (3) / A (4)** |
| Radon block count / average | 7 / A (2.86) | **10 / A (2.5)** |
| pytest | 45 passed | **45 passed** |
| `receipt.py` coverage | 100% (56 stmts) | **100%** (64 stmts, 24 branches) |
| Overall coverage | 68% | **69%** |

### Differential check

`diff-check.txt` loads the **original** `receipt.py` from `git show HEAD:campuseats/receipt.py`,
imports it alongside the current module, and compares `format_line`, `short_receipt`,
`receipt_width`, `format_receipt` and `receipt_for` over:

- empty, single-item, multi-item, mixed-case, unknown and long-name item sets;
- totals at and around every threshold (0, 10, 20, 30, 50, 100, 1234.56, negatives);
- `member` on/off;
- promos `None`, `WELCOME`, `HALF`, an unknown value, empty string and wrong case;
- `0`, negatives, large values, `inf`, `-inf` and `nan` for the formatting helpers.

Result: **932 cases, 0 mismatches**. This is a full before/after comparison against HEAD, so it
covers R7 as well as R1–R6. Tests were not modified.
Outputs: `before/history/20261207-001851-Phase-1-Step-6/`.

## Handoff — resuming after Session 1

**Phase 1 is complete.** Everything needed to continue is in the repository, not in
the chat session:

| File | What it holds |
|---|---|
| `REFACTORING.md` | plan, per-refactoring rationale, before/after metrics |
| `BUGS.md` | B1–B8 (documented, deliberately not fixed) |
| `TOOLS.md` | exact commands, versions, save conventions |
| `before/RUNS.md` | index of every tool run and its folder |
| `before/history/*` | raw outputs + `instruction.txt` per step |
| `before/{ruff,radon,pytest-cov}.txt` | frozen baseline — never overwrite |
| `agent_logs/*-Session-1.md` | full transcript of Session 1 |

### Next session — Phase 2

1. Start the agent in `C:\Users\malac\OneDrive\Desktop\softwareng\CampusEats` (or give
   it that path), and tell it to read `REFACTORING.md`, `TOOLS.md` and `before/RUNS.md`
   first.
2. Run the three **identical** commands into `after/` (never `before/`):

   ```bat
   .\.venv\Scripts\ruff.exe check campuseats/receipt.py > after\ruff.txt 2>&1
   .\.venv\Scripts\radon.exe cc campuseats/receipt.py -s -a > after\radon.txt 2>&1
   .\.venv\Scripts\python.exe -m pytest --cov=campuseats --cov-report=term-missing tests > after\pytest-cov.txt 2>&1
   ```

3. Then the remaining work: the written report (table mapping each refactoring to its
   tool numbers), and optionally a git commit so the refactor is visible in history.
4. Export the new session as `agent_logs/<timestamp>-Session-2.md`.

No git commits were made during Session 1. The working tree contains the modified
`campuseats/receipt.py`, the extended `tests/test_receipt.py`, and the new docs/evidence.

## Phase 2 — completed 2026-12-07

1. **Final `after/` snapshot.** Re-ran the same three commands against the fixed
   working tree (including the one-shot iterable fix):
   - Ruff: `All checks passed!` (0 errors).
   - Radon: `format_receipt` **A (5)**, 10 blocks, average **A (2.5)**.
   - pytest-cov: **46 passed**, TOTAL **69%**, `receipt.py` **100%** (65 statements,
     24 branches).
2. **Report.** Filled `Submission.docx` as a one-page report for student `2456636`,
   assigned file `campuseats/receipt.py`, agent/model `OpenCode / Big Pickle`. All
   before/after numbers point at the saved evidence files.
3. **Transcript.** Exported this session to
   `agent_logs/20261207-165651-Session-2.md`.
4. **Git.** Commit `d358f53` holds the completed Phase 1 refactor, docs and the
   audit's one-shot iterable fix; Phase 2 changes are committed separately. Future
   refactorings are to be committed one at a time as required by the brief.
5. **Submission check.** `bash check_submission.sh` passes all checks.

The original 932-case differential harness still exists only in `%TEMP%`; its
recorded result is in
`before/history/20261207-001851-Phase-1-Step-6/diff-check.txt`. Copy the script
into the repository/zip if a marker needs to re-run it directly.

## Phase 3 — completed 2026-12-07

- Re-ran the three identical commands flat into `after/` (no history subfolders):
  Ruff **0 errors**; Radon `format_receipt` **A (5)**, 10 blocks, average **A (2.5)**;
  pytest-cov **46 passed**, TOTAL **69%**, `receipt.py` **100%** (65 statements,
  24 branches). `after/cov.txt` remains a byte-identical copy of
  `after/pytest-cov.txt` for `check_submission.sh`.
- Added the consolidated per-step table above and reconciled `before/RUNS.md`:
  every Phase 0/1 step now has its Ruff, Radon and pytest-cov rows, with each File
  pointing into `before/history/<timestamp>/`.
- `TOOLS.md` was not changed because the three commands did not change.
- `BUGS.md` was not changed. In particular, B1 (the 20-vs-12-column docstring) is
  deliberately left broken.
- Force-added the full `before/` and `after/` evidence trees to git so the
  `before/RUNS.md` links resolve on GitHub. The directories stay in `.gitignore`,
  which does not affect already-tracked files.
- Refreshed `agent_logs/20261207-165651-Session-2.md` in place so the transcript
  covers Phase 3 as well as Phase 2.

## Decisions

- **B1 docstring (20 vs 12 columns)**: deliberately left broken. `BUGS.md` is unchanged; the
  doc/code mismatch remains a logged bug rather than a refactoring "fix".
- **Radon target (resolved)**: the plan's default was to stop at B (6) with the clamp inline.
  Actual result is **A (5)** without a `_clamp` helper, so no further extraction is needed.
