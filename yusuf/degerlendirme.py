"""Adil ve sızıntısız değerlendirme araçları.

- Tüm modeller AYNI ÇD katmanlarında (nehir.veri.Veri.cv) değerlendirilir.
- Hiperparametreler yalnızca eğitim verisinde GridSearchCV ile seçilir.
- Seçilen ayarla her katmanda model yeniden eğitilir; katman skorları
  (ortalama ± std) ve katman-dışı (OOF) olasılıklar kaydedilir.
- Karar eşiği OOF olasılıklarla seçilir; test kümesi yalnızca en sonda,
  bir kez kullanılır (test_degerlendir).

Yazan: Yusuf Akıllı (23040301062)
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from nehir.onisleme import model_pipeline
from nehir.veri import RESULTS_DIR, SEED, Veri, oznitelik_seti

CV_DIR = RESULTS_DIR / "cv"
OOF_DIR = RESULTS_DIR / "oof"
TEST_DIR = RESULTS_DIR / "test"

METRIKLER = ["pr_auc", "roc_auc", "f1", "kesinlik", "duyarlilik"]
METRIK_ADI = {"pr_auc": "PR-AUC", "roc_auc": "ROC-AUC", "f1": "F1",
              "kesinlik": "Kesinlik", "duyarlilik": "Duyarlılık"}

MODEL_ADI = {"temel": "Temel model (çoğunluk)", "lr": "Lojistik regresyon",
             "agac": "Karar ağacı", "knn": "k-NN"}


# --------------------------------------------------------------------------
# Model fabrikası: her model hangi ön işlemeyle kurulur
# --------------------------------------------------------------------------
def model_olustur(model: str, yapilandirma: str, params: dict | None = None,
                  sizintili: bool = False):
    oz = oznitelik_seti(yapilandirma, sizintili=sizintili)
    if model == "temel":
        pipe = model_pipeline(oz, DummyClassifier(strategy="most_frequent"), olcekle=False)
    elif model == "lr":
        pipe = model_pipeline(oz, LogisticRegression(max_iter=3000), olcekle=True)
    elif model == "agac":
        pipe = model_pipeline(oz, DecisionTreeClassifier(random_state=SEED), olcekle=False)
    elif model == "knn":
        pipe = model_pipeline(oz, KNeighborsClassifier(), olcekle=True)
    else:
        raise ValueError(model)
    if params:
        pipe.set_params(**params)
    return pipe


# --------------------------------------------------------------------------
# Metrikler
# --------------------------------------------------------------------------
def metrik_hesapla(y, p, esik: float = 0.5) -> dict:
    tahmin = (p >= esik).astype(int)
    tek_sinif = len(np.unique(p)) == 1
    return {
        "pr_auc": average_precision_score(y, p),
        "roc_auc": 0.5 if tek_sinif else roc_auc_score(y, p),
        "f1": f1_score(y, tahmin, zero_division=0),
        "kesinlik": precision_score(y, tahmin, zero_division=0),
        "duyarlilik": recall_score(y, tahmin, zero_division=0),
    }


def esik_sec(y, p, min_kesinlik: float = 0.95) -> dict:
    """Kesinlik >= min_kesinlik koşulunda duyarlılığı en yüksek yapan eşik."""
    kes, duy, esikler = precision_recall_curve(y, p)
    kes, duy = kes[:-1], duy[:-1]
    uygun = kes >= min_kesinlik
    if not uygun.any():
        i = int(np.argmax(kes))
    else:
        adaylar = np.where(uygun)[0]
        i = int(adaylar[np.argmax(duy[adaylar])])
    return {"esik": float(esikler[i]), "kesinlik": float(kes[i]), "duyarlilik": float(duy[i])}


# --------------------------------------------------------------------------
# ÇD: ayar + katman değerlendirmesi
# --------------------------------------------------------------------------
def _katman_calistir(pipe, X, y, egt, val):
    t0 = time.perf_counter()
    m = clone(pipe).fit(X.iloc[egt], y[egt])
    t1 = time.perf_counter()
    p = m.predict_proba(X.iloc[val])[:, 1]
    t2 = time.perf_counter()
    return val, p, t1 - t0, t2 - t1


def _alt_orneklem_cv(veri: Veri, n: int):
    """Katman yapısını koruyan tabakalı alt örneklem (yalnızca ayar için)."""
    rng = np.random.default_rng(SEED)
    secilen = []
    oran = n / len(veri.y_egitim)
    for k in np.unique(veri.katman):
        for sinif in (0, 1):
            idx = np.where((veri.katman == k) & (veri.y_egitim == sinif))[0]
            secilen.append(rng.choice(idx, size=max(1, int(len(idx) * oran)), replace=False))
    sec = np.sort(np.concatenate(secilen))
    kat = veri.katman[sec]
    cv = [(np.where(kat != k)[0], np.where(kat == k)[0]) for k in np.unique(kat)]
    return sec, cv


def ayarla_ve_degerlendir(model: str, yapilandirma: str, veri: Veri, param_izgara: dict,
                          alt_orneklem: int | None = None, sizintili: bool = False,
                          n_jobs: int = -1, kaydet: bool = True) -> dict:
    """GridSearchCV ile ayar yapar, seçilen ayarı aynı 5 katmanda değerlendirir."""
    pipe = model_olustur(model, yapilandirma, sizintili=sizintili)
    X, y = veri.X_egitim, veri.y_egitim

    # 1) Hiperparametre seçimi (yalnızca eğitim verisi, PR-AUC'ye göre)
    t0 = time.perf_counter()
    if param_izgara:
        if alt_orneklem:
            sec, cv_ayar = _alt_orneklem_cv(veri, alt_orneklem)
            X_ayar, y_ayar = X.iloc[sec], y[sec]
        else:
            cv_ayar, X_ayar, y_ayar = veri.cv(), X, y
        gs = GridSearchCV(pipe, param_izgara, scoring="average_precision", cv=cv_ayar,
                          n_jobs=n_jobs, refit=False)
        gs.fit(X_ayar, y_ayar)
        en_iyi = gs.best_params_
        izgara = pd.DataFrame(gs.cv_results_)[["params", "mean_test_score", "std_test_score"]]
        izgara_kayit = [{"params": {k: _jsonla(v) for k, v in r.params.items()},
                         "ort": float(r.mean_test_score), "std": float(r.std_test_score)}
                        for r in izgara.itertuples()]
    else:
        en_iyi, izgara_kayit = {}, []
    ayar_suresi = time.perf_counter() - t0

    # 2) Seçilen ayarla aynı 5 katmanda değerlendirme + OOF olasılıklar
    nihai = clone(pipe).set_params(**en_iyi)
    ciktilar = Parallel(n_jobs=min(5, n_jobs if n_jobs > 0 else 5))(
        delayed(_katman_calistir)(nihai, X, y, egt, val) for egt, val in veri.cv())
    oof = np.empty(len(y))
    katman_skor = []
    egitim_sureleri, tahmin_sureleri = [], []
    for val, p, te, tt in ciktilar:
        oof[val] = p
        katman_skor.append(metrik_hesapla(y[val], p))
        egitim_sureleri.append(te)
        tahmin_sureleri.append(tt)

    sonuc = {
        "model": model,
        "yapilandirma": yapilandirma + ("+sızıntılı" if sizintili else ""),
        "en_iyi_param": {k: _jsonla(v) for k, v in en_iyi.items()},
        "alt_orneklem": alt_orneklem,
        "metrikler": {m: {"ort": float(np.mean([s[m] for s in katman_skor])),
                          "std": float(np.std([s[m] for s in katman_skor], ddof=1)),
                          "katmanlar": [float(s[m]) for s in katman_skor]}
                      for m in METRIKLER},
        "oof_esik": esik_sec(y, oof),
        "sure_sn": {"ayar": ayar_suresi, "egitim_katman_ort": float(np.mean(egitim_sureleri)),
                    "tahmin_katman_ort": float(np.mean(tahmin_sureleri))},
        "izgara": izgara_kayit,
    }
    if kaydet:
        _kaydet(sonuc, oof, veri)
    return sonuc


def _jsonla(v):
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating,)):
        return float(v)
    return v


def _dosya_adi(sonuc: dict) -> str:
    return f"{sonuc['model']}_{sonuc['yapilandirma'].replace('+sızıntılı', '_sizintili')}"


def _kaydet(sonuc: dict, oof: np.ndarray, veri: Veri) -> None:
    for d in (CV_DIR, OOF_DIR):
        d.mkdir(parents=True, exist_ok=True)
    ad = _dosya_adi(sonuc)
    (CV_DIR / f"{ad}.json").write_text(json.dumps(sonuc, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    pd.DataFrame({"y": veri.y_egitim, "p": oof, "katman": veri.katman}).to_csv(
        OOF_DIR / f"{ad}.csv", index=False)


# --------------------------------------------------------------------------
# Sonuçları okuma ve özetleme
# --------------------------------------------------------------------------
def sonuclari_yukle(sizintili: bool | None = False) -> list[dict]:
    out = []
    for f in sorted(CV_DIR.glob("*.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        isz = "sızıntılı" in s["yapilandirma"]
        if sizintili is None or isz == sizintili:
            out.append(s)
    return out


def oof_yukle(model: str, yapilandirma: str) -> pd.DataFrame:
    ad = f"{model}_{yapilandirma.replace('+sızıntılı', '_sizintili')}"
    return pd.read_csv(OOF_DIR / f"{ad}.csv")


def ozet_tablo(sonuclar: list[dict], metrikler=METRIKLER) -> pd.DataFrame:
    """Model × yapılandırma için 'ort ± std' tablosu."""
    sira = list(MODEL_ADI)
    satirlar = []
    for s in sorted(sonuclar, key=lambda s: (s["yapilandirma"], sira.index(s["model"]))):
        satir = {"Yapılandırma": s["yapilandirma"], "Model": MODEL_ADI[s["model"]]}
        for m in metrikler:
            satir[METRIK_ADI[m]] = f"{s['metrikler'][m]['ort']:.4f} ± {s['metrikler'][m]['std']:.4f}"
        satirlar.append(satir)
    return pd.DataFrame(satirlar)


def eslestirilmis_fark(s1: dict, s2: dict, metrik: str = "pr_auc") -> dict:
    """Aynı katmanlardaki skor farkı (s2 - s1) ve eşleştirilmiş t-testi.

    Not: 5 katman küçük bir örneklemdir ve katmanlar bağımsız değildir;
    p-değeri yalnızca kaba bir gösterge olarak yorumlanmalıdır.
    """
    a = np.array(s1["metrikler"][metrik]["katmanlar"])
    b = np.array(s2["metrikler"][metrik]["katmanlar"])
    fark = b - a
    t, p = stats.ttest_rel(b, a) if np.any(fark != 0) else (0.0, 1.0)
    return {"fark_ort": float(fark.mean()), "fark_std": float(fark.std(ddof=1)),
            "t": float(t), "p": float(p)}


# --------------------------------------------------------------------------
# Nihai test (yalnızca bir kez)
# --------------------------------------------------------------------------
def test_degerlendir(model: str, yapilandirma: str, params: dict, esik: float,
                     veri: Veri, kaydet: bool = True):
    """Seçilen modeli tüm eğitim verisiyle eğitir ve test kümesinde değerlendirir."""
    pipe = model_olustur(model, yapilandirma, params)
    pipe.fit(veri.X_egitim, veri.y_egitim)
    p = pipe.predict_proba(veri.X_test)[:, 1]
    sonuc = {"model": model, "yapilandirma": yapilandirma, "params": params, "esik": esik,
             "esik_0_5": metrik_hesapla(veri.y_test, p, 0.5),
             "secilen_esik": metrik_hesapla(veri.y_test, p, esik)}
    if kaydet:
        TEST_DIR.mkdir(parents=True, exist_ok=True)
        (TEST_DIR / f"{model}_{yapilandirma}.json").write_text(
            json.dumps(sonuc, ensure_ascii=False, indent=2), encoding="utf-8")
        pd.DataFrame({"y": veri.y_test, "p": p}).to_csv(
            TEST_DIR / f"{model}_{yapilandirma}_olasilik.csv", index=False)
    return sonuc, p, pipe
