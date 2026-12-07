from campuseats.receipt import (
    HEADER,
    format_line,
    format_receipt,
    receipt_for,
    receipt_width,
    short_receipt,
)


def test_format_line_pads_name_to_12_columns():
    # pins the ACTUAL width (12), not the 20 the docstring claims
    line = format_line("a", 1.0)
    assert line.startswith("a" + " " * 11)


def test_format_line_right_aligns_price_to_two_decimals():
    assert format_line("coffee", 2.5) == "coffee".ljust(12) + "   2.50"


def test_format_receipt_lists_items_and_total():
    receipt = format_receipt(["coffee", "muffin"], [2.50, 1.80], 4.30)
    assert receipt.splitlines() == [
        HEADER,
        "coffee".ljust(12) + "   2.50",
        "muffin".ljust(12) + "   1.80",
        "TOTAL   4.30",
    ]


def test_format_receipt_thanks_non_member_over_ten():
    assert format_receipt([], [], 10.01).splitlines()[-1] == "Thanks for your order!"


def test_format_receipt_has_no_footer_at_exactly_ten():
    assert format_receipt([], [], 10.0).splitlines()[-1] == "TOTAL  10.00"


def test_member_over_fifty_gets_fifteen_percent():
    lines = format_receipt([], [], 100.0, member=True).splitlines()
    assert "MEMBER 15%" in lines
    assert "TOTAL  85.00" in lines
    assert lines[-1] == "You earned a bonus on this order!"


def test_member_at_exactly_fifty_gets_ten_percent():
    lines = format_receipt([], [], 50.0, member=True).splitlines()
    assert "MEMBER 10%" in lines
    assert "TOTAL  45.00" in lines
    assert lines[-1] == "You earned a bonus on this order!"


def test_member_at_exactly_twenty_gets_five_percent():
    lines = format_receipt([], [], 20.0, member=True).splitlines()
    assert "MEMBER 5%" in lines
    assert "TOTAL  19.00" in lines
    assert lines[-1] == "Thanks for your order!"


def test_member_below_ten_gets_five_percent_and_no_footer():
    lines = format_receipt([], [], 10.0, member=True).splitlines()
    assert "MEMBER 5%" in lines
    assert lines[-1] == "TOTAL   9.50"


def test_welcome_promo_subtracts_two():
    lines = format_receipt([], [], 10.0, promo="WELCOME").splitlines()
    assert "PROMO WELCOME" in lines
    assert "TOTAL   8.00" in lines


def test_half_promo_halves_total():
    lines = format_receipt([], [], 100.0, promo="HALF").splitlines()
    assert "PROMO HALF" in lines
    assert "TOTAL  50.00" in lines
    assert lines[-1] == "Thanks for your order!"


def test_unknown_promo_is_ignored():
    assert format_receipt([], [], 5.0, promo="BOGUS").splitlines() == [
        HEADER,
        "TOTAL   5.00",
    ]


def test_negative_total_is_clamped_to_zero():
    lines = format_receipt([], [], 1.0, promo="WELCOME").splitlines()
    assert lines[-2:] == ["ERROR: negative total", "TOTAL   0.00"]


def test_member_discount_is_applied_before_half_promo():
    lines = format_receipt([], [], 100.0, member=True, promo="HALF").splitlines()
    assert "TOTAL  42.50" in lines
    assert lines[-1] == "You earned a bonus on this order!"


def test_receipt_for_looks_up_prices_case_insensitively():
    receipt = receipt_for(["Coffee", "Tea"])
    assert receipt.splitlines() == [
        HEADER,
        "Coffee".ljust(12) + "   2.50",
        "Tea".ljust(12) + "   1.90",
        "TOTAL   4.40",
    ]


def test_receipt_for_unknown_item_costs_zero_and_keeps_its_name():
    lines = receipt_for(["Mystery"]).splitlines()
    assert lines[1] == "Mystery".ljust(12) + "   0.00"
    assert lines[-1] == "TOTAL   0.00"


def test_receipt_for_empty_list_has_zero_total():
    assert receipt_for([]).splitlines() == [HEADER, "TOTAL   0.00"]


def test_receipt_for_accepts_one_shot_iterable():
    lines = receipt_for(iter(["Coffee", "Tea"])).splitlines()
    assert lines == [
        HEADER,
        "Coffee".ljust(12) + "   2.50",
        "Tea".ljust(12) + "   1.90",
        "TOTAL   4.40",
    ]


def test_short_receipt_has_no_price_padding():
    assert short_receipt(2.5) == HEADER + "\nTOTAL 2.50"


def test_receipt_width_defaults_to_twenty():
    assert receipt_width() == 20


def test_receipt_width_returns_given_width():
    assert receipt_width(30) == 30
    assert receipt_width(0) == 0
