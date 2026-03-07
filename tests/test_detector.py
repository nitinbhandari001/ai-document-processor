from src.extraction.detector import detect_file_type, FileType


def test_detect_jpeg(tmp_path):
    img = tmp_path / "test.jpg"
    img.write_bytes(b"\xff\xd8\xff" + b"\x00" * 100)
    assert detect_file_type(img) == FileType.IMAGE


def test_detect_png(tmp_path):
    img = tmp_path / "test.png"
    img.write_bytes(b"\x89PNG" + b"\x00" * 100)
    assert detect_file_type(img) == FileType.IMAGE


def test_detect_unknown(tmp_path):
    f = tmp_path / "test.bin"
    f.write_bytes(b"\x00\x01\x02\x03")
    assert detect_file_type(f) == FileType.UNKNOWN
