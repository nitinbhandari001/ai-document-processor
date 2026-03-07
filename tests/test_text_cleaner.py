from src.extraction.text_cleaner import clean_ocr_text, normalize_text


def test_clean_ocr_text_fixes_digits():
    text = "Total: 1O0.5O"
    result = clean_ocr_text(text)
    assert "100" in result


def test_normalize_whitespace():
    text = "  hello   world\n\n  test  "
    result = normalize_text(text)
    assert result == "hello world test"
