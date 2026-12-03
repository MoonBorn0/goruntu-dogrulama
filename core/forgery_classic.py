"""US2 - SIFT, ORB, AKAZE ile görüntü sahteciliği tespiti. Sahibi: Furkan.

Sadece Furkan bu dosyayı ve tests/test_forgery_classic.py dosyasını değiştirir.
Model gerekiyorsa bir kez yükleyip önbellekte tut (functools.lru_cache), ağırlıkları
bu modül kendisi indirir; ağırlık dosyalarını repoya koyma (models/ .gitignore'da).
"""
from core.result import AnalysisResult, LoadedImage


def analyze(image: LoadedImage) -> AnalysisResult:
    raise NotImplementedError
