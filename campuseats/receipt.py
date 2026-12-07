"""Receipt formatting."""

from campuseats.menu import MENU

HEADER = "=== CampusEats ==="

# Member discount tiers -- each rate applies when the order total is above its threshold.
MEMBER_TIER_HIGH = 50
MEMBER_TIER_MID = 20
MEMBER_RATE_HIGH = 0.15
MEMBER_RATE_MID = 0.10
MEMBER_RATE_LOW = 0.05

# Footer thresholds applied to the final total.
BONUS_TOTAL_THRESHOLD = 30
THANKS_TOTAL_THRESHOLD = 10


def format_line(name, price):
    """Format one line: the name padded to 20 columns, then the price to 2 dp."""
    return name.ljust(12) + " " + f"{price:.2f}".rjust(6)


def _rows(items, prices):
    """Format one receipt row per item, pairing each item with its price."""
    return [format_line(item, prices[i]) for i, item in enumerate(items)]


def _total_line(total):
    """Format the padded TOTAL line."""
    return "TOTAL" + " " + f"{total:.2f}".rjust(6)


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


def format_receipt(items, prices, total, member=False, promo=None):
    """Format a receipt for items whose prices have already been resolved."""
    lines = [HEADER, *_rows(items, prices)]
    final_total = total
    if member:
        final_total, label = _member_discount(total)
        lines.append(label)
    final_total, label = _apply_promo(final_total, promo)
    if label is not None:
        lines.append(label)
    if final_total < 0:
        final_total = 0.0
        lines.append("ERROR: negative total")
    lines.append(_total_line(final_total))
    footer = _footer(member, final_total)
    if footer is not None:
        lines.append(footer)
    return "\n".join(lines)


def short_receipt(total):
    return HEADER + "\nTOTAL " + f"{total:.2f}"


def receipt_for(items):
    # builds a receipt straight from the menu data, doing the price lookup itself
    # Materialise once: the original loop consumed a one-shot iterable only once,
    # and _rows() needs a re-iterable items sequence.
    items = list(items)
    prices = [MENU.get(item.lower(), 0.0) for item in items]
    lines = [HEADER, *_rows(items, prices)]
    total = 0.0
    for price in prices:
        total = total + price
    lines.append(_total_line(total))
    return "\n".join(lines)


def receipt_width(w: int | None = None):
    if w is None:
        return 20
    return w
