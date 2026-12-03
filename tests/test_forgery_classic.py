"""US2 white-box testleri. Sahibi: Furkan."""
from __future__ import annotations

import io
from pathlib import Path

import numpy as np
from PIL import Image

from core.forgery_classic import TITLE, analyze
from core.loader import load_image

DATA_DIR = Path(__file__).resolve().parent / "data" / "us2"


def _to_loaded(arr_rgb: np.ndarray, name: str = "test.png"):
    buf = io.BytesIO()
    Image.fromarray(arr_rgb).save(buf, format="PNG")
    return load_image(buf.getvalue(), name)


def _make_textured_scene(width: int = 520, height: int = 380, seed: int = 42) -> np.ndarray:
    """Doğal dokulu, tekrar etmeyen benzersiz bölgeler içeren test sahnesi üretir."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:height, 0:width]
    base = np.zeros((height, width, 3), dtype=np.float32)
    base[:, :, 0] = 60 + 120 * (xx / width) + 25 * np.sin(xx / 19.0) * np.cos(yy / 23.0)
    base[:, :, 1] = 80 + 100 * (yy / height) + 25 * np.cos((xx + yy) / 29.0)
    base[:, :, 2] = 90 + 80 * ((width - xx) / width) + 20 * np.sin((xx - yy) / 17.0)

    # Farklı konumlara benzersiz yüksek kontrastlı geometrik detaylar ekle
    for _ in range(90):
        cx = int(rng.integers(15, width - 15))
        cy = int(rng.integers(15, height - 15))
        rx = int(rng.integers(6, 22))
        ry = int(rng.integers(6, 22))
        color = rng.integers(20, 245, size=3).astype(np.float32)
        y0, y1 = max(0, cy - ry), min(height, cy + ry)
        x0, x1 = max(0, cx - rx), min(width, cx + rx)
        patch_mask = ((xx[y0:y1, x0:x1] - cx) / max(1, rx)) ** 2 + ((yy[y0:y1, x0:x1] - cy) / max(1, ry)) ** 2 <= 1.0
        base[y0:y1, x0:x1][patch_mask] = color

    noise = rng.normal(0, 6.0, size=base.shape)
    return np.clip(base + noise, 0, 255).astype(np.uint8)


def test_clean_sample_file_is_clean():
    path = DATA_DIR / "clean_scene.png"
    assert path.exists(), "tests/data/us2/clean_scene.png mevcut olmalı"
    img = load_image(path.read_bytes(), path.name)
    result = analyze(img)

    assert result.title == TITLE
    assert "Temiz" in result.verdict
    assert result.score == 0.0
    assert result.details["suphe_tespit_eden_algoritmalar"] == []
    assert result.overlay is None


def test_copy_move_sample_file_is_flagged():
    path = DATA_DIR / "copy_move_forged.png"
    assert path.exists(), "tests/data/us2/copy_move_forged.png mevcut olmalı"
    img = load_image(path.read_bytes(), path.name)
    result = analyze(img)

    assert result.title == TITLE
    assert "Sahtecilik şüphesi" in result.verdict
    assert result.score is not None and result.score >= 0.6
    assert len(result.details["suphe_tespit_eden_algoritmalar"]) >= 2
    assert result.details["toplam_supheli_eslesme"] >= 8
    assert result.overlay is not None
    assert result.overlay.shape == img.bgr.shape


def test_all_three_algorithms_reported_and_no_surf():
    scene = _make_textured_scene(seed=7)
    # 110x110 dokulu bir bölgeyi uzak konuma kopyala-taşı
    scene[220:330, 340:450] = scene[30:140, 40:150]
    img = _to_loaded(scene, "forged_inline.png")

    result = analyze(img)
    algos = result.details["algoritmalar"]

    assert set(algos.keys()) == {"SIFT", "ORB", "AKAZE"}
    assert "SURF" not in algos
    for info in algos.values():
        assert {"anahtar_nokta", "aday_eslesme", "supheli_eslesme", "suphe"} <= set(info.keys())
    assert len(result.details["suphe_tespit_eden_algoritmalar"]) >= 2


def test_tiny_and_uniform_images_do_not_crash():
    tiny = _to_loaded(np.zeros((8, 8, 3), dtype=np.uint8), "tiny.png")
    solid = _to_loaded(np.full((200, 200, 3), 180, dtype=np.uint8), "solid.png")

    for img in (tiny, solid):
        res = analyze(img)
        assert res.title == TITLE
        assert "Temiz" in res.verdict
        assert res.score == 0.0
        assert res.overlay is None


def test_large_image_preserves_overlay_dimensions():
    scene = _make_textured_scene(width=1300, height=850, seed=99)
    scene[480:660, 820:1000] = scene[80:260, 120:300]
    img = _to_loaded(scene, "large_forged.png")

    res = analyze(img)
    assert res.details["suphe_tespit_eden_algoritmalar"]
    assert res.overlay is not None
    assert res.overlay.shape == (850, 1300, 3)
