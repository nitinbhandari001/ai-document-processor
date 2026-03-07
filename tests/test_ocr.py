import pytest
from src.extraction.ocr_extractor import is_available, extract_text_from_image


@pytest.mark.skipif(not is_available(), reason="Tesseract not installed")
def test_ocr_returns_string(tmp_path):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (200, 100), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((10, 40), "TEST", fill="black")
    img_path = tmp_path / "test.png"
    img.save(img_path)
    result = extract_text_from_image(img_path)
    assert isinstance(result, str)


@pytest.mark.skipif(not is_available(), reason="Tesseract not installed")
def test_ocr_unavailable_returns_none(monkeypatch):
    import src.extraction.ocr_extractor as ocr_mod
    monkeypatch.setattr(ocr_mod, "is_available", lambda: False)
    result = ocr_mod.extract_text_from_image("dummy.png")
    assert result is None
