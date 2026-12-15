"""ORTAK değerlendirme protokolü (tüm üyeler için aynı).

- Tek, ortak, gruplu+tabakalı eğitim/test bölmesi ve aynı 5 ÇD katmanı
  (nehir.veri; SEED = 42).
- Aynı 4 ölçüt: PR-AUC (BİRİNCİL), ROC-AUC, F1, duyarlılık (oltalama sınıfı).
- Hiperparametreler yalnızca eğitim verisinde GridSearchCV ile (birincil ölçüte göre).
- Seçilen ayarla her katmanda pipeline (ön işleme + seçim + model) yeniden eğitilir;
  katman skorları (ortalama ± std), eğitim skoru (aşırı öğrenme farkı için),
  katman-dışı (OOF) olasılıklar, seçilen öznitelikler ve süreler kaydedilir.
- Test kümesi yalnızca en sonda, her üyenin son modeli için bir kez kullanılır.

Yazan: Yusuf Akıllı (23040301062)
"""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy import stats
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import (AdaBoostClassifier, ExtraTreesClassifier,
                              HistGradientBoostingClassifier, RandomForestClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, f1_score, precision_recall_curve,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import GridSearchCV
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from nehir.onisleme import model_pipeline
from nehir.secim import anova_secici
from nehir.veri import RESULTS_DIR, SEED, Veri, oznitelik_seti
from yusuf.secim import agac_onem_secici

CV_DIR = RESULTS_DIR / "cv"
OOF_DIR = RESULTS_DIR / "oof"
TEST_DIR = RESULTS_DIR / "test"

# Ortak ölçütler: ilki birincil
METRIKLER = ["pr_auc", "roc_auc", "f1", "duyarlilik"]
BIRINCIL = "pr_auc"
METRIK_ADI = {"pr_auc": "PR-AUC", "roc_auc": "ROC-AUC", "f1": "F1", "duyarlilik": "Duyarlılık",
              "kesinlik": "Kesinlik"}

# model kodu -> (ad, aile, kestirici, içsel paralellik var mı)
MODELLER = {
    "temel": ("Kukla (çoğunluk)", "kukla", lambda: DummyClassifier(strategy="most_frequent"), False),
    "lr": ("Lojistik regresyon", "temel", lambda: LogisticRegression(max_iter=3000), False),
    "nb": ("Naive Bayes (Gauss)", "temel", lambda: GaussianNB(), False),
    "agac": ("Karar ağacı", "temel", lambda: DecisionTreeClassifier(random_state=SEED), False),
    "knn": ("k-NN", "temel", lambda: KNeighborsClassifier(), False),
    "rf": ("Rastgele orman", "topluluk",
           lambda: RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=4), True),
    "hgb": ("Gradyan artırma (HGB)", "topluluk",
            lambda: HistGradientBoostingClassifier(random_state=SEED), True),
    "et": ("Extra Trees", "topluluk",
           lambda: ExtraTreesClassifier(n_estimators=300, random_state=SEED, n_jobs=4), True),
    "ada": ("AdaBoost", "topluluk",
            lambda: AdaBoostClassifier(DecisionTreeClassifier(max_depth=2, random_state=SEED),
                                       n_estimators=100, random_state=SEED), False),
}
SECIMLER = {
    None: ("Tümü", None),
    "anova": ("ANOVA-F", anova_secici),
    "agac_onem": ("Ağaç önemi", agac_onem_secici),
}
SECIM_YOLU = {None: "Tüm öznitelikler (ortak referans)",
              "anova": "Filtre: ANOVA F (SelectKBest)",
              "agac_onem": "Gömülü: Extra Trees önemi (SelectFromModel)"}


# --------------------------------------------------------------------------
# Model fabrikası
# --------------------------------------------------------------------------
def model_olustur(model: str, yapilandirma: str = "B", params: dict | None = None,
                  secim: str | None = None, k: int | None = None, sizintili: bool = False):
    """ön işleme (ortak) -> öznitelik seçimi (üyeye özgü, isteğe bağlı) -> model"""
    oz = oznitelik_seti(yapilandirma, sizintili=sizintili)
    secici = SECIMLER[secim][1](k) if secim else None
    pipe = model_pipeline(oz, MODELLER[model][2](), secici)
    if params:
        pipe.set_params(**params)
    return pipe


def anahtar(model, yapilandirma="B", secim=None, k=None, sizintili=False, uye="") -> str:
    s = (f"{uye.lower()}_" if uye else "") + f"{model}_{yapilandirma}_{secim or 'tumu'}"
    if secim:
        s += f"{k}"
    return s + ("_sizintili" if sizintili else "")


# --------------------------------------------------------------------------
# Metrikler
# --------------------------------------------------------------------------
def metrik_hesapla(y, p, esik: float = 0.5) -> dict:
    tahmin = (p >= esik).astype(int)
    tek = len(np.unique(p)) == 1
    return {
        "pr_auc": average_precision_score(y, p),
        "roc_auc": 0.5 if tek else roc_auc_score(y, p),
        "f1": f1_score(y, tahmin, zero_division=0),
        "duyarlilik": recall_score(y, tahmin, zero_division=0),
        "kesinlik": precision_score(y, tahmin, zero_division=0),
    }


def esik_sec(y, p, min_kesinlik: float = 0.95) -> dict:
    """Kesinlik >= min_kesinlik koşulunda duyarlılığı en yüksek yapan eşik."""
    kes, duy, esikler = precision_recall_curve(y, p)
    kes, duy = kes[:-1], duy[:-1]
    uygun = np.where(kes >= min_kesinlik)[0]
    i = int(uygun[np.argmax(duy[uygun])]) if len(uygun) else int(np.argmax(kes))
    return {"esik": float(esikler[i]), "kesinlik": float(kes[i]), "duyarlilik": float(duy[i])}


# --------------------------------------------------------------------------
# ÇD: ayar + katman değerlendirmesi
# --------------------------------------------------------------------------
def _katman(pipe, X, y, egt, val, egitim_ornek):
    t0 = time.perf_counter()
    m = clone(pipe).fit(X.iloc[egt], y[egt])
    t1 = time.perf_counter()
    p = m.predict_proba(X.iloc[val])[:, 1]
    t2 = time.perf_counter()
    # aşırı öğrenme farkı için eğitim skoru (hız için eğitim kısmından sabit bir örneklem)
    egt_skor = average_precision_score(y[egitim_ornek], m.predict_proba(X.iloc[egitim_ornek])[:, 1])
    secilen = None
    if "secim" in m.named_steps:
        adlar = m.named_steps["on"].get_feature_names_out()
        secilen = list(adlar[m.named_steps["secim"].get_support()])
    n_oz = len(secilen) if secilen is not None else len(m.named_steps["on"].get_feature_names_out())
    return val, p, egt_skor, t1 - t0, t2 - t1, secilen, n_oz


def _alt_orneklem_cv(veri: Veri, n: int):
    """Katman yapısını koruyan tabakalı alt örneklem (yalnızca ayar için)."""
    rng = np.random.default_rng(SEED)
    oran = n / len(veri.y_egitim)
    sec = []
    for k in np.unique(veri.katman):
        for sinif in (0, 1):
            idx = np.where((veri.katman == k) & (veri.y_egitim == sinif))[0]
            sec.append(rng.choice(idx, size=max(1, int(len(idx) * oran)), replace=False))
    sec = np.sort(np.concatenate(sec))
    kat = veri.katman[sec]
    return sec, [(np.where(kat != k)[0], np.where(kat == k)[0]) for k in np.unique(kat)]


def _jsonla(v):
    if isinstance(v, np.integer):
        return int(v)
    if isinstance(v, np.floating):
        return float(v)
    if v is None or isinstance(v, (int, float, str, bool)):
        return v
    return str(v)


def ayarla_ve_degerlendir(model: str, veri: Veri, param_izgara: dict | None = None, *,
                          yapilandirma: str = "B", secim: str | None = None, k: int | None = None,
                          uye: str = "", alt_orneklem: int | None = None, sizintili: bool = False,
                          kaydet: bool = True) -> dict:
    """GridSearchCV ile ayar yapar; seçilen ayarı ortak 5 katmanda değerlendirir."""
    pipe = model_olustur(model, yapilandirma, secim=secim, k=k, sizintili=sizintili)
    # Yalnızca modelin kullandığı sütunlar işçilere gönderilir (URL/Title metinleri bellek tüketir)
    X, y = veri.X_egitim[oznitelik_seti(yapilandirma, sizintili=sizintili).tumu], veri.y_egitim
    ic_paralel = MODELLER[model][3] or secim == "agac_onem"
    n_jobs = 5 if ic_paralel else 10

    t0 = time.perf_counter()
    izgara_kayit, en_iyi = [], {}
    if param_izgara and all(len(v) == 1 for v in param_izgara.values()):
        en_iyi = {a: v[0] for a, v in param_izgara.items()}   # sabit ayar: arama gerekmez
    elif param_izgara:
        if alt_orneklem:
            sec, cv_ayar = _alt_orneklem_cv(veri, alt_orneklem)
            X_a, y_a = X.iloc[sec], y[sec]
        else:
            cv_ayar, X_a, y_a = veri.cv(), X, y
        gs = GridSearchCV(pipe, param_izgara, scoring="average_precision", cv=cv_ayar,
                          n_jobs=n_jobs, refit=False)
        gs.fit(X_a, y_a)
        en_iyi = gs.best_params_
        izgara_kayit = [{"params": {a: _jsonla(b) for a, b in prm.items()}, "ort": float(o), "std": float(s)}
                        for prm, o, s in zip(gs.cv_results_["params"], gs.cv_results_["mean_test_score"],
                                             gs.cv_results_["std_test_score"])]
    ayar_suresi = time.perf_counter() - t0

    nihai = clone(pipe).set_params(**en_iyi)
    rng = np.random.default_rng(SEED)
    ciktilar = Parallel(n_jobs=5)(
        delayed(_katman)(nihai, X, y, egt, val, np.sort(rng.choice(egt, 20_000, replace=False)))
        for egt, val in veri.cv())

    oof = np.empty(len(y))
    skor, egt_skor, t_egt, t_tah, secilenler, n_oz = [], [], [], [], [], []
    for val, p, es, te, tt, sl, n in ciktilar:
        oof[val] = p
        skor.append(metrik_hesapla(y[val], p))
        egt_skor.append(es); t_egt.append(te); t_tah.append(tt); secilenler.append(sl); n_oz.append(n)

    etiket, _ = SECIMLER[secim]
    sonuc = {
        "anahtar": anahtar(model, yapilandirma, secim, k, sizintili, uye),
        "uye": uye, "model": model, "model_adi": MODELLER[model][0], "aile": MODELLER[model][1],
        "yapilandirma": yapilandirma + ("+sızıntılı" if sizintili else ""),
        "secim": secim, "secim_yolu": SECIM_YOLU[secim], "k": k,
        "n_oznitelik": int(np.median(n_oz)),
        "alt_kume": f"{etiket} ({int(np.median(n_oz))})",
        "en_iyi_param": {a: _jsonla(b) for a, b in en_iyi.items()},
        "alt_orneklem": alt_orneklem,
        "metrikler": {m: {"ort": float(np.mean([s[m] for s in skor])),
                          "std": float(np.std([s[m] for s in skor], ddof=1)),
                          "katmanlar": [float(s[m]) for s in skor]}
                      for m in METRIKLER + ["kesinlik"]},
        "egitim_pr_auc": {"ort": float(np.mean(egt_skor)), "std": float(np.std(egt_skor, ddof=1))},
        "oof_esik": esik_sec(y, oof),
        "sure_sn": {"ayar": ayar_suresi, "egitim_katman_ort": float(np.mean(t_egt)),
                    "tahmin_katman_ort": float(np.mean(t_tah))},
        "secilen_oznitelikler": secilenler if secim else None,
        "izgara": izgara_kayit,
    }
    if kaydet:
        for d in (CV_DIR, OOF_DIR):
            d.mkdir(parents=True, exist_ok=True)
        (CV_DIR / f"{sonuc['anahtar']}.json").write_text(
            json.dumps(sonuc, ensure_ascii=False, indent=2), encoding="utf-8")
        pd.DataFrame({"y": y, "p": oof, "katman": veri.katman}).to_csv(
            OOF_DIR / f"{sonuc['anahtar']}.csv", index=False)
    return sonuc


def secim_egrisi(model: str, veri: Veri, secim: str, k_listesi, params: dict | None = None) -> pd.DataFrame:
    """Farklı k değerleri için ÇD birincil ölçütü (ayar yok, sabit parametre)."""
    satir = []
    sabit = {a: [v] for a, v in (params or {}).items()}
    for k in k_listesi:
        s = ayarla_ve_degerlendir(model, veri, sabit, secim=secim, k=k, kaydet=False)
        satir.append({"k": k, "ort": s["metrikler"][BIRINCIL]["ort"], "std": s["metrikler"][BIRINCIL]["std"]})
    return pd.DataFrame(satir)


def k_sec(egri: pd.DataFrame) -> int:
    """En iyi ortalamanın bir standart sapması içinde kalan EN KÜÇÜK k (tutumluluk kuralı)."""
    en_iyi = egri.loc[egri["ort"].idxmax()]
    return int(egri[egri["ort"] >= en_iyi["ort"] - en_iyi["std"]]["k"].min())


def secim_kararliligi(secilenler: list[list[str]]) -> pd.DataFrame:
    """Her özniteliğin kaç katmanda seçildiği."""
    say = pd.Series([a for kat in secilenler for a in kat]).value_counts()
    return say.rename("seçildiği katman sayısı").to_frame()


# --------------------------------------------------------------------------
# Sonuçları okuma ve tablolar
# --------------------------------------------------------------------------
def sonuclari_yukle(uye: str | None = None, sizintili: bool | None = False,
                    yapilandirma: str | None = "B") -> list[dict]:
    out = []
    for f in sorted(CV_DIR.glob("*.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        if uye is not None and s["uye"] != uye:
            continue
        if sizintili is not None and ("sızıntılı" in s["yapilandirma"]) != sizintili:
            continue
        if yapilandirma is not None and s["yapilandirma"].split("+")[0] != yapilandirma:
            continue
        out.append(s)
    return out


def oof_yukle(anahtar_: str) -> pd.DataFrame:
    return pd.read_csv(OOF_DIR / f"{anahtar_}.csv")


def _isaretle(df: pd.DataFrame, sutun_ort: dict[str, pd.Series], kucuk_iyi=()) -> pd.DataFrame:
    """Her ölçütte en iyi değeri ★ ile işaretler (kukla model hariç)."""
    df = df.copy()
    for sutun, ort in sutun_ort.items():
        gecerli = ort.dropna()
        if gecerli.empty:
            continue
        en = gecerli.idxmin() if sutun in kucuk_iyi else gecerli.idxmax()
        esit = gecerli[np.isclose(gecerli, gecerli[en], atol=5e-6)].index
        for i in esit:
            df.loc[i, sutun] = "★ " + str(df.loc[i, sutun])
    return df


def karsilastirma_tablosu(sonuclar: list[dict], test: dict[str, dict] | None = None) -> pd.DataFrame:
    """§6 karşılaştırma tablosu: model, alt küme (n), ölçütler ÇD ort ± ss,
    aşırı öğrenme farkı, test skoru (son modeller), eğitim süresi. En iyiler ★."""
    sira = {"kukla": 0, "temel": 1, "topluluk": 2}
    sonuclar = sorted(sonuclar, key=lambda s: (sira[s["aile"]], s["model_adi"], s["n_oznitelik"]))
    test = test or {}
    satir, ortlar = [], {METRIK_ADI[m]: [] for m in METRIKLER}
    for s in sonuclar:
        r = {"Model": s["model_adi"], "Aile": s["aile"], "Öznitelik alt kümesi (n)": s["alt_kume"]}
        for m in METRIKLER:
            r[METRIK_ADI[m] + " (ÇD)"] = f"{s['metrikler'][m]['ort']:.5f} ± {s['metrikler'][m]['std']:.5f}"
            ortlar[METRIK_ADI[m]].append(s["metrikler"][m]["ort"] if s["aile"] != "kukla" else np.nan)
        r["Eğitim PR-AUC"] = f"{s['egitim_pr_auc']['ort']:.5f}"
        r["Fark (eğitim − ÇD)"] = f"{s['egitim_pr_auc']['ort'] - s['metrikler']['pr_auc']['ort']:+.5f}"
        t = test.get(s["anahtar"])
        r["Test PR-AUC"] = f"{t['esik_0_5']['pr_auc']:.5f}" if t else "—"
        r["Test F1"] = f"{t['esik_0_5']['f1']:.5f}" if t else "—"
        r["Eğitim süresi (sn/katman)"] = f"{s['sure_sn']['egitim_katman_ort']:.1f}"
        satir.append(r)
    df = pd.DataFrame(satir)
    return _isaretle(df, {METRIK_ADI[m] + " (ÇD)": pd.Series(ortlar[METRIK_ADI[m]]) for m in METRIKLER})


def eslestirilmis_fark(s1: dict, s2: dict, metrik: str = BIRINCIL) -> dict:
    """Aynı katmanlardaki skor farkı (s2 − s1) ve eşleştirilmiş t-testi (kaba gösterge)."""
    a = np.array(s1["metrikler"][metrik]["katmanlar"])
    b = np.array(s2["metrikler"][metrik]["katmanlar"])
    fark = b - a
    t, p = stats.ttest_rel(b, a) if np.any(fark != 0) else (0.0, 1.0)
    return {"fark_ort": float(fark.mean()), "fark_std": float(fark.std(ddof=1)),
            "b_buyuk": int((fark > 0).sum()), "t": float(t), "p": float(p)}


def son_model_sec(sonuclar: list[dict]) -> dict:
    """Önceden belirlenen kural: ÇD birincil ölçütü en yüksek model; en iyinin bir ss'si
    içindekiler arasında en az öznitelikli, sonra en hızlı eğitilen tercih edilir."""
    aday = [s for s in sonuclar if s["aile"] != "kukla"]
    en = max(aday, key=lambda s: s["metrikler"][BIRINCIL]["ort"])
    sinir = en["metrikler"][BIRINCIL]["ort"] - en["metrikler"][BIRINCIL]["std"]
    yeterli = [s for s in aday if s["metrikler"][BIRINCIL]["ort"] >= sinir]
    return min(yeterli, key=lambda s: (s["n_oznitelik"], s["sure_sn"]["egitim_katman_ort"]))


# --------------------------------------------------------------------------
# Nihai test (her son model için yalnızca bir kez)
# --------------------------------------------------------------------------
def test_degerlendir(sonuc: dict, veri: Veri, yapilandirma: str | None = None, kaydet: bool = True):
    yap = yapilandirma or sonuc["yapilandirma"]
    pipe = model_olustur(sonuc["model"], yap, sonuc["en_iyi_param"], sonuc["secim"], sonuc["k"])
    sutun = oznitelik_seti(yap).tumu
    t0 = time.perf_counter()
    pipe.fit(veri.X_egitim[sutun], veri.y_egitim)
    sure = time.perf_counter() - t0
    p = pipe.predict_proba(veri.X_test[sutun])[:, 1]
    esik = sonuc["oof_esik"]["esik"]
    anah = anahtar(sonuc["model"], yap, sonuc["secim"], sonuc["k"], uye=sonuc["uye"])
    r = {"anahtar": anah, "uye": sonuc["uye"], "model": sonuc["model"], "model_adi": sonuc["model_adi"],
         "yapilandirma": yap, "secim": sonuc["secim"], "k": sonuc["k"], "params": sonuc["en_iyi_param"],
         "esik": esik, "egitim_suresi_sn": sure,
         "esik_0_5": metrik_hesapla(veri.y_test, p, 0.5), "secilen_esik": metrik_hesapla(veri.y_test, p, esik)}
    if kaydet:
        TEST_DIR.mkdir(parents=True, exist_ok=True)
        (TEST_DIR / f"{anah}.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
        pd.DataFrame({"y": veri.y_test, "p": p}).to_csv(TEST_DIR / f"{anah}_olasilik.csv", index=False)
    return r, p, pipe


def test_yukle() -> dict[str, dict]:
    return {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(TEST_DIR.glob("*.json"))}
