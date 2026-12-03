"""US1 - dosya formatları. Sahibi: Alperen."""
import io

import numpy as np
from PIL import Image, UnidentifiedImageError

from core.result import LoadedImage

SUPPORTED = {"JPEG", "PNG", "GIF", "BMP", "TIFF", "WEBP"}
MAX_BYTES = 50 * 1024 * 1024


class ImageLoadError(Exception):
    """Kullanıcıya gösterilecek, programı çökertmeyen yükleme hatası."""


def load_image(raw: bytes, name: str = "goruntu") -> LoadedImage:
    if not raw:
        raise ImageLoadError("Dosya boş.")
    if len(raw) > MAX_BYTES:
        raise ImageLoadError("Dosya 50 MB'tan büyük.")
    try:
        img = Image.open(io.BytesIO(raw))
        fmt = img.format or ""
        img.seek(0)  # GIF/animasyon: ilk kare
        rgb = img.convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError) as e:
        raise ImageLoadError("Görüntü okunamadı ya da dosya bozuk.") from e
    if fmt not in SUPPORTED:
        raise ImageLoadError(f"Desteklenmeyen format: {fmt or 'bilinmiyor'}.")
    bgr = np.ascontiguousarray(np.asarray(rgb)[:, :, ::-1])
    return LoadedImage(name=name, format=fmt, raw=raw, pil=rgb, bgr=bgr)
