"""US1 white-box testleri. Sahibi: Alperen."""
import io

import pytest
from PIL import Image

from core.loader import ImageLoadError, load_image


def _bytes(fmt: str, mode: str = "RGB") -> bytes:
    buf = io.BytesIO()
    Image.new(mode, (40, 30), "red").save(buf, format=fmt)
    return buf.getvalue()


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "GIF", "BMP", "TIFF", "WEBP"])
def test_supported_formats_load(fmt):
    img = load_image(_bytes(fmt), f"x.{fmt.lower()}")
    assert img.format == fmt
    assert img.bgr.shape == (30, 40, 3)


def test_animated_gif_first_frame():
    buf = io.BytesIO()
    frames = [Image.new("RGB", (10, 10), c) for c in ("red", "blue")]
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:])
    img = load_image(buf.getvalue(), "a.gif")
    r, g, b = img.pil.getpixel((0, 0))
    assert r > 200 and b < 50


def test_rgba_png_converted_to_rgb():
    assert load_image(_bytes("PNG", "RGBA")).pil.mode == "RGB"


@pytest.mark.parametrize("raw", [b"", b"bu bir resim degil", b"%PDF-1.4 sahte"])
def test_bad_input_raises_friendly_error(raw):
    with pytest.raises(ImageLoadError):
        load_image(raw)
