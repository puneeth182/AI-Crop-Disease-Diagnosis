# tests/test_upload.py
import io
import pytest
from PIL import Image

from src.upload import (
    validate_file_format,
    load_and_validate_image,
    UploadError,
    SUPPORTED_FORMATS,
)


def test_supported_formats_accepted():
    for ext in SUPPORTED_FORMATS:
        assert validate_file_format(f"test.{ext}") == ext


def test_unsupported_formats_rejected():
    with pytest.raises(UploadError):
        validate_file_format("test.pdf")
    with pytest.raises(UploadError):
        validate_file_format("test.txt")


def test_load_and_validate_valid_image():
    img = Image.new("RGB", (100, 100), color="green")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    uploaded = load_and_validate_image(buf, "leaf.png")
    assert uploaded.pil_image.size == (100, 100)
    assert uploaded.format == "png"


def test_load_and_validate_corrupted_image():
    buf = io.BytesIO(b"not-an-image")
    with pytest.raises(UploadError):
        load_and_validate_image(buf, "leaf.png")
