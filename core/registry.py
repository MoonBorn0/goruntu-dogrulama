"""Analiz listesi ve güvenli çalıştırma. Sahibi: Alperen.

Tüm modüller burada baştan kayıtlı; yeni modül eklemek için kimsenin bu dosyaya
dokunması gerekmez. Bir modül hata verirse program çökmez, hata sonuç olarak döner.
"""
import importlib
import logging

from core.result import AnalysisResult, LoadedImage

ANALYSES = [
    # (modül, başlık, sahibi)
    ("core.forgery_classic", "US2 · Klasik sahtecilik tespiti (ORB/SIFT/AKAZE)", "Furkan"),
    ("core.forgery_ai", "US3 · Yapay zekâ ile sahtecilik tespiti", "Mehmet"),
    ("core.metadata", "US4 · Dosyada AI etiketi", "Furkan"),
    ("core.people", "US5 · Kişi sayısı", "Oğuz"),
    ("core.age", "US6 · Yaş tahmini", "Oğuz"),
]

log = logging.getLogger(__name__)


def run(module_name: str, title: str, image: LoadedImage) -> AnalysisResult:
    try:
        return importlib.import_module(module_name).analyze(image)
    except NotImplementedError:
        return AnalysisResult(title=title, verdict="Bu analiz henüz hazır değil.")
    except Exception as e:  # çökme = -10 puan; her hatayı yakala
        log.exception("%s başarısız", module_name)
        return AnalysisResult(title=title, verdict="Analiz sırasında hata oluştu.",
                              details={"hata": f"{type(e).__name__}: {e}"})
