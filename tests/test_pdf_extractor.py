from src.extraction.pdf_extractor import extract_text_from_pdf, extract_markdown_from_pdf


def test_extract_text_returns_string_on_bad_pdf(tmp_path):
    bad_pdf = tmp_path / "bad.pdf"
    bad_pdf.write_bytes(b"%PDF-1.4 bad content")
    result = extract_text_from_pdf(bad_pdf)
    assert isinstance(result, str)


def test_extract_markdown_fallback(tmp_path):
    bad_pdf = tmp_path / "bad.pdf"
    bad_pdf.write_bytes(b"%PDF-1.4 bad content")
    result = extract_markdown_from_pdf(bad_pdf)
    assert isinstance(result, str)
