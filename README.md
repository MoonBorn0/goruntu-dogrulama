# Görüntü Doğrulama ve Yaş Tahmini

Proje II: kullanıcı bir görüntü yükler, uygulama tek ekranda şunları gösterir: format kontrolü, klasik ve yapay zekâ ile sahtecilik tespiti, AI etiketi, kişi sayısı ve yaş tahmini.
Teslim: **17 Aralık Perşembe**, kod dondurma: **16 Aralık akşamı**.

## Kurulum

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
streamlit run app/main.py
```

## Dosya sahipliği: kimse başkasının dosyasına dokunmaz

Her dosyanın tek bir sahibi var. Böylece iki kişi aynı dosyayı değiştirmez ve merge çakışması olmaz.
Başkasının dosyasında değişiklik gerekiyorsa o kişiye issue açın, kendiniz düzeltmeyin.

| Kişi | Dosyalar / klasörler | Puan |
|---|---|---|
| **Alperen** | `app/`, `core/result.py`, `core/loader.py`, `core/registry.py`, `tests/test_loader.py`, `tests/test_registry.py`, `requirements.txt`, `README.md`, `.github/`, `docs/sartname.md`, SonarQube raporu, Test Bird | US1, şartname, task board, UI/UX, SonarQube, Test Bird |
| **Furkan** | `core/forgery_classic.py`, `core/metadata.py`, `tests/test_forgery_classic.py`, `tests/test_metadata.py`, `tests/data/us2/`, `tests/data/us4/`, `docs/STD.md`, `extras/snake-testleri/` | US2, US4, STD, Snake |
| **Mehmet** | `core/forgery_ai.py`, `tests/test_forgery_ai.py`, `tests/data/us3/`, `training/`, `extras/labirent-fare-rl/` | US3, Labirent RL |
| **Oğuz** | `core/people.py`, `core/age.py`, `tests/test_people.py`, `tests/test_age.py`, `tests/data/us5/`, `tests/data/us6/`, `extras/amiral-batti/` | US5, US6, Amiral Battı |

Neden bu dosyalara kimse dokunmak zorunda kalmıyor:
- **Arayüz** (`app/main.py`) her modülün `AnalysisResult` çıktısını aynı şekilde gösterir; modül sahibi arayüze bir şey eklemez.
- **Kayıt** (`core/registry.py`) tüm modülleri baştan listeliyor; hazır olmayan modül "henüz hazır değil" yazar, hata veren modül programı çökertmez.
- **requirements.txt** gereken paketlerle baştan dolu. Yeni paket gerekiyorsa PR açıklamasına yazın, Alperen ekler.
- **Model ağırlıkları** her modülün kendi kodunda indirilir; ortak bir indirme betiği yok. `models/` klasörü git'e girmez.
- **STD dökümanı** Furkan'ın: test case'leri uygulamayı kullanarak yazar. White-box testler herkesin kendi `tests/test_<modul>.py` dosyasında.

## Modül yazma kuralı

Her modül tek bir fonksiyon sunar:

```python
from core.result import AnalysisResult, LoadedImage

def analyze(image: LoadedImage) -> AnalysisResult:
    ...
```

`image.bgr` OpenCV için, `image.pil` Pillow için, `image.raw` dosyanın ham baytları (metadata için).
Modeli `functools.lru_cache` ile bir kez yükleyin (Singleton).

## GitHub akışı

1. Görev panosunda kendi issue'nu **Yapılıyor** sütununa taşı.
2. Dal aç: `git switch -c feat/us2-orb` (dal adı: `feat/usN-...`, `extra/...`, `docs/...`).
3. Sadece kendi dosyalarına dokun, `pytest` çalıştır.
4. `git push -u origin feat/us2-orb`, sonra GitHub'da Pull Request aç, açıklamaya `Closes #<issue no>` yaz.
5. Bir kişi onaylayınca merge et (Squash and merge). `main`e doğrudan push kapalı.
6. `git switch main && git pull` ile güncelle, sıradaki işe geç.
