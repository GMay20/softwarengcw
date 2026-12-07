# Bugs and Behavioural Quirks — `campuseats/receipt.py`

Logged while analysing the file for the refactoring coursework. **None of the runtime bugs
below were fixed**: per the brief, refactoring must not change behaviour, so they are recorded
as evidence for §2/§5 of the report and left alone. The one exception is **B8**, a
static-typing defect corrected by R7, which cannot affect runtime behaviour.

| # | Location | Issue | Status |
|---|----------|-------|--------|
| B1 | `format_line` (lines 12–14) | Docstring says "padded to 20 columns"; code pads to **12**. | Not fixed (docs/code mismatch) |
| B2 | `format_line` (line 14) | No truncation: names longer than 12 characters push the price column out of alignment. | Not fixed |
| B3 | `receipt_for` (line 63) | Unknown items are silently priced at **0.00** instead of raising or warning. | Not fixed |
| B4 | `format_receipt` (lines 26–35) | A member with total ≤ 0 still gets a "MEMBER 5%" line, implying a discount that is zero. | Not fixed |
| B5 | `format_receipt` (lines 42–44) | "ERROR: negative total" is appended **into the customer receipt body**, not raised/logged. | Not fixed |
| B6 | `format_receipt` (lines 20–25, 45) | `total` is trusted independently of `prices`; a mismatched pair produces rows that don't add up to the TOTAL. Length mismatch also raises `IndexError`. | Not fixed |
| B7 | `app.checkout` (app.py:21–23) | Total comes from `priced_order(..., member, promo)` but `format_receipt(items, prices, total)` is called without `member`/`promo`, so member/promo discounts are applied to the total but never shown as a line on the receipt. | Not fixed (outside file) |
| B8 | `receipt_width` (line 70) | Annotation `w: int = None` contradicts itself (`None` is not `int`). | **Corrected in R7** — annotation only, no runtime change |

## Detail and reproduction

**B1 — wrong documented width.**
`format_line("a", 1.0)` returns `"a" + 11 spaces + "   1.00"` (12-column name field), while the
docstring promises 20. `tests/test_receipt.py` deliberately pins the real 12-column behaviour.
A maintainer trusting the docstring would break every downstream line if they "fixed" it.

**B2 — no truncation.**
`format_line("extraordinarily", 1.0)` emits the full 15-character name, so the fixed-width price
column shifts right. Only names up to 12 characters align.

**B3 — silent zero price.**
`receipt_for(["Mystery"])` renders `Mystery   0.00` and `TOTAL   0.00`. A typo in an item name
therefore becomes a free item rather than an error.

**B4 — meaningless member label.**
`format_receipt([], [], 0.0, member=True)` contains `MEMBER 5%` although 5% of 0 is 0.00.
Same for negative totals before clamping.

**B5 — error text in the receipt.**
`format_receipt([], [], 1.0, promo="WELCOME")` produces a line `ERROR: negative total` between
`PROMO WELCOME` and `TOTAL   0.00`. The clamping itself is correct; the presentation is the issue.

**B6 — total not derived from rows.**
`format_receipt(["coffee"], [2.50], 99.0)` prints a 2.50 row and a 99.00 TOTAL. Also,
`format_receipt(["coffee", "tea"], [2.50], 4.40)` raises `IndexError` because the loop follows
`len(items)`, while a longer `prices` list is silently ignored.

**B7 — discounts invisible on the receipt.**
`checkout(["coffee"], member=True)` applies `priced_order`'s member discount to `total`, but
`format_receipt` is called with default `member=False, promo=None`, so no `MEMBER …` / `PROMO …`
line appears. (Calling it *with* those flags would double-apply the discount, so this is a
call-site design problem, not a one-line fix.)

**B8 — bad annotation.**
`def receipt_width(w: int = None)` fails a strict type check (mypy would flag incompatible
default). R7 changed it to `w: int | None = None`; the body and all return values are untouched.

## Non-bug observations (refactoring targets, not defects)

- `_unused_divider` (line 8) is dead code — no references in `campuseats/` or `tests/`.
  Removal is planned as **R3**; it is also the only line missing from coverage.
- `format_receipt` mixes formatting with discount/promo/negative-total/footer logic
  (C901 10 > 8, Radon C(11)) — **R1**.
- The TOTAL line is built in three places (45, 54, 66) — **R2/R5**.
- Magic numbers 50 / 20 / 30 / 10 and rates 0.15 / 0.10 / 0.05 — **R4**.
- `receipt_width` and `receipt_for` have no production caller (only `tests/test_receipt.py`);
  they are kept because they are part of the module's tested surface.
- Business ambiguity, not a bug: `HALF` compounds on top of the member tier, so a member paying
  100.00 is charged 42.50 (15% then 50%), not 50% of 100. Behaviour preserved.

## Report note

The coursework warns against mixing refactoring with bug-fixing. B1–B7 stay untouched so the
20 receipt tests remain valid as proof of behaviour preservation; B8 is annotated in
`REFACTORING.md` as a typing-only change.
