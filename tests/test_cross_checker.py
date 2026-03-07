from src.validation.cross_checker import check_line_items_sum


def test_matching_totals_no_warnings():
    data = {
        "line_items": [
            {"amount": 500.0},
            {"amount": 250.0},
        ],
        "subtotal": 750.0,
        "tax": 60.0,
        "total": 810.0,
    }
    warnings = check_line_items_sum(data)
    assert warnings == []


def test_mismatched_total_gives_warning():
    data = {
        "subtotal": 750.0,
        "tax": 60.0,
        "total": 900.0,  # wrong total
    }
    warnings = check_line_items_sum(data)
    assert len(warnings) > 0
