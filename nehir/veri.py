"""Veri yükleme, temizleme, öznitelik grupları ve eğitim/test bölmesi.

Tüm notebook'lar veriyi bu modül üzerinden okur; böylece temizleme kuralları,
öznitelik listeleri ve bölme (test kümesi + ÇD katmanları) tek bir yerde
tanımlanır ve her model aynı katmanlarla değerlendirilir.

Yazan: Nehir Sevil (23040301072)
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

# --------------------------------------------------------------------------
# Yollar ve sabitler
# --------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
RAW_CSV = ROOT / "data" / "raw" / "PhiUSIIL_Phishing_URL_Dataset.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
SPLIT_CSV = PROCESSED_DIR / "bolme.csv"
RESULTS_DIR = ROOT / "results"
FIG_DIR = ROOT / "reports" / "figures"

SEED = 42
N_FOLDS = 5
TARGET = "phishing"  # 1 = oltalama (pozitif sınıf), 0 = meşru

# --------------------------------------------------------------------------
# Öznitelik grupları
# --------------------------------------------------------------------------
# Kimlik / serbest metin: modele girmez (ezberlemeye yol açar)
ID_COLS = ["FILENAME", "URL", "Domain", "Title"]

# Veri setini oluşturanların TÜM veri üzerinden hesapladığı istatistikler.
# URLSimilarityIndex: meşru URL'lerin tamamında 100 -> hedefi sızdırır.
# TLDLegitimateProb / URLCharProb: tüm veri üzerinden hesaplanmış olasılıklar.
LEAKY_COLS = ["URLSimilarityIndex", "TLDLegitimateProb", "URLCharProb"]

# (A) Yalnızca URL'den, sayfa indirilmeden hesaplanabilen öznitelikler
URL_NUM = [
    "URLLength", "DomainLength", "CharContinuationRate", "TLDLength",
    "NoOfSubDomain", "NoOfObfuscatedChar", "ObfuscationRatio",
    "NoOfLettersInURL", "LetterRatioInURL", "NoOfDegitsInURL", "DegitRatioInURL",
    "NoOfEqualsInURL", "NoOfQMarkInURL", "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL", "SpacialCharRatioInURL",
]
URL_BIN = ["IsDomainIP", "HasObfuscation", "IsHTTPS"]
URL_CAT = ["TLD"]

# (B) için eklenen sayfa içeriği (HTML) öznitelikleri
PAGE_NUM = [
    "LineOfCode", "LargestLineLength", "DomainTitleMatchScore", "URLTitleMatchScore",
    "NoOfURLRedirect", "NoOfSelfRedirect", "NoOfPopup", "NoOfiFrame",
    "NoOfImage", "NoOfCSS", "NoOfJS", "NoOfSelfRef", "NoOfEmptyRef", "NoOfExternalRef",
]
PAGE_BIN = [
    "HasTitle", "HasFavicon", "Robots", "IsResponsive", "HasDescription",
    "HasExternalFormSubmit", "HasSocialNet", "HasSubmitButton", "HasHiddenFields",
    "HasPasswordField", "Bank", "Pay", "Crypto", "HasCopyrightInfo",
]

# Sayım niteliğindeki (sağa çarpık) sütunlar: log1p dönüşümü uygulanır
COUNT_COLS = [
    c for c in URL_NUM + PAGE_NUM
    if c.startswith("NoOf") or c in {"URLLength", "DomainLength", "TLDLength",
                                     "LineOfCode", "LargestLineLength"}
]


# --------------------------------------------------------------------------
# Veri sözlüğü: ad -> (açıklama, birim / kategoriler)
# Açıklamalar veri setinin makalesindeki [2] tanımlara dayanır.
# --------------------------------------------------------------------------
SOZLUK = {
    "FILENAME": ("Kaynak HTML dosyasının adı", "metin (ör. 521848.txt)"),
    "URL": ("Web sitesinin tam adresi", "metin"),
    "URLLength": ("URL'deki karakter sayısı", "karakter, 13–6097"),
    "Domain": ("Alan adı (host)", "metin"),
    "DomainLength": ("Alan adındaki karakter sayısı", "karakter"),
    "IsDomainIP": ("Alan adı yerine IP adresi kullanılıyor mu", "0/1"),
    "TLD": ("Üst düzey alan adı (com, org, ru, ...)", "695 kategori"),
    "URLSimilarityIndex": ("URL'nin meşru URL listesine benzerlik indeksi", "0–100"),
    "CharContinuationRate": ("URL'de aynı türde (harf/rakam/özel) ardışık karakter oranı", "oran, 0–1"),
    "TLDLegitimateProb": ("TLD'nin meşru sitelerde görülme olasılığı (tüm veriden)", "olasılık, 0–1"),
    "URLCharProb": ("URL karakterlerinin meşru URL'lerdeki ortalama olasılığı (tüm veriden)", "olasılık, 0–1"),
    "TLDLength": ("TLD'nin karakter sayısı", "karakter"),
    "NoOfSubDomain": ("Alt alan adı sayısı", "sayı"),
    "HasObfuscation": ("URL'de gizleme (ör. %xx kodlama) var mı", "0/1"),
    "NoOfObfuscatedChar": ("Gizlenmiş karakter sayısı", "sayı"),
    "ObfuscationRatio": ("Gizlenmiş karakterlerin URL uzunluğuna oranı", "oran, 0–1"),
    "NoOfLettersInURL": ("URL'deki harf sayısı", "sayı"),
    "LetterRatioInURL": ("Harflerin URL uzunluğuna oranı", "oran, 0–1"),
    "NoOfDegitsInURL": ("URL'deki rakam sayısı", "sayı"),
    "DegitRatioInURL": ("Rakamların URL uzunluğuna oranı", "oran, 0–1"),
    "NoOfEqualsInURL": ("URL'deki '=' sayısı", "sayı"),
    "NoOfQMarkInURL": ("URL'deki '?' sayısı", "sayı"),
    "NoOfAmpersandInURL": ("URL'deki '&' sayısı", "sayı"),
    "NoOfOtherSpecialCharsInURL": ("URL'deki diğer özel karakterlerin ('/', '-', '.' vb.) sayısı", "sayı"),
    "SpacialCharRatioInURL": ("Özel karakterlerin URL uzunluğuna oranı", "oran, 0–1"),
    "IsHTTPS": ("URL HTTPS ile mi başlıyor", "0/1"),
    "LineOfCode": ("Sayfa kaynak kodundaki satır sayısı", "satır"),
    "LargestLineLength": ("Kaynak koddaki en uzun satırın uzunluğu", "karakter"),
    "HasTitle": ("Sayfada <title> var mı", "0/1"),
    "Title": ("Sayfa başlığı", "metin"),
    "DomainTitleMatchScore": ("Alan adı ile sayfa başlığı arasındaki eşleşme skoru", "0–100"),
    "URLTitleMatchScore": ("URL ile sayfa başlığı arasındaki eşleşme skoru", "0–100"),
    "HasFavicon": ("Sayfada favicon var mı", "0/1"),
    "Robots": ("robots.txt / robots meta etiketi var mı", "0/1"),
    "IsResponsive": ("Sayfa mobil uyumlu (responsive) mu", "0/1"),
    "NoOfURLRedirect": ("Sayfada başka URL'ye yönlendirme var mı", "0/1"),
    "NoOfSelfRedirect": ("Aynı alan adına yönlendirme var mı", "0/1"),
    "HasDescription": ("Sayfada description meta etiketi var mı", "0/1"),
    "NoOfPopup": ("Açılır pencere (popup) sayısı", "sayı"),
    "NoOfiFrame": ("iFrame sayısı", "sayı"),
    "HasExternalFormSubmit": ("Form başka bir alan adına gönderiliyor mu", "0/1"),
    "HasSocialNet": ("Sosyal ağ bağlantısı var mı", "0/1"),
    "HasSubmitButton": ("Gönder (submit) düğmesi var mı", "0/1"),
    "HasHiddenFields": ("Gizli form alanı var mı", "0/1"),
    "HasPasswordField": ("Şifre alanı var mı", "0/1"),
    "Bank": ("Sayfada bankacılıkla ilgili anahtar kelime var mı", "0/1"),
    "Pay": ("Sayfada ödemeyle ilgili anahtar kelime var mı", "0/1"),
    "Crypto": ("Sayfada kripto parayla ilgili anahtar kelime var mı", "0/1"),
    "HasCopyrightInfo": ("Telif hakkı bilgisi var mı", "0/1"),
    "NoOfImage": ("Görsel sayısı", "sayı"),
    "NoOfCSS": ("CSS dosyası sayısı", "sayı"),
    "NoOfJS": ("JavaScript dosyası sayısı", "sayı"),
    "NoOfSelfRef": ("Aynı siteye işaret eden bağlantı sayısı", "sayı"),
    "NoOfEmptyRef": ("Boş bağlantı (href='#') sayısı", "sayı"),
    "NoOfExternalRef": ("Dış siteye işaret eden bağlantı sayısı", "sayı"),
    "label": ("Hedef (orijinal): 1 = meşru, 0 = oltalama", "0/1"),
}


def _tur(c: str) -> str:
    if c in ("URL", "Domain", "Title", "FILENAME"):
        return "metin"
    if c == "TLD":
        return "kategorik (nominal)"
    if c in URL_BIN + PAGE_BIN or c == "label":
        return "ikili"
    if c in COUNT_COLS:
        return "sayısal (sayım)"
    return "sayısal (sürekli)"


def _rol(c: str) -> str:
    if c == "label":
        return "hedef (→ phishing = 1 − label)"
    if c in LEAKY_COLS:
        return "dışarıda (hedefi sızdırıyor)"
    if c in ID_COLS:
        return "dışarıda (kimlik / metin)"
    return "öznitelik (A: URL)" if c in URL_NUM + URL_BIN + URL_CAT else "öznitelik (B: sayfa)"


def veri_sozlugu(df: pd.DataFrame) -> pd.DataFrame:
    """Her sütun için ad, açıklama, tür, birim/kategori, eksik %, rol."""
    return pd.DataFrame([{
        "Sütun": c, "Açıklama": SOZLUK[c][0], "Tür": _tur(c), "Birim / kategoriler": SOZLUK[c][1],
        "Eksik %": round(100 * df[c].isna().mean(), 2), "Rol": _rol(c),
    } for c in df.columns])


@dataclass(frozen=True)
class OznitelikSeti:
    """Bir yapılandırmadaki sayısal, ikili ve kategorik sütunlar."""
    ad: str
    sayisal: tuple[str, ...]
    ikili: tuple[str, ...]
    kategorik: tuple[str, ...]

    @property
    def tumu(self) -> list[str]:
        return [*self.sayisal, *self.ikili, *self.kategorik]


def oznitelik_seti(ad: str, sizintili: bool = False) -> OznitelikSeti:
    """'A' = yalnızca URL, 'B' = URL + sayfa içeriği.

    sizintili=True yalnızca ek (ablasyon) deneyinde kullanılır.
    """
    if ad == "A":
        num, binr = list(URL_NUM), list(URL_BIN)
    elif ad == "B":
        num, binr = URL_NUM + PAGE_NUM, URL_BIN + PAGE_BIN
    else:
        raise ValueError("Yapılandırma 'A' ya da 'B' olmalı.")
    if sizintili:
        num = num + LEAKY_COLS
    etiket = ad + ("+sızıntılı" if sizintili else "")
    return OznitelikSeti(etiket, tuple(num), tuple(binr), tuple(URL_CAT))


# --------------------------------------------------------------------------
# Yükleme ve temizleme
# --------------------------------------------------------------------------
def ham_veri() -> pd.DataFrame:
    if not RAW_CSV.exists():
        raise FileNotFoundError(
            f"{RAW_CSV} bulunamadı. Önce `python -m nehir.veri_indir` çalıştırın.")
    return pd.read_csv(RAW_CSV)


def temizle(df: pd.DataFrame) -> pd.DataFrame:
    """Tekrarlanan URL'leri atar, hedefi yeniden kodlar, biçim bayraklarını ekler."""
    out = df.drop_duplicates(subset="URL", keep="first").reset_index(drop=True)
    # Orijinal etiket: 1 = meşru, 0 = oltalama -> pozitif sınıf oltalama olsun
    out[TARGET] = (1 - out["label"]).astype(int)
    out = out.drop(columns="label")
    out["TLD"] = out["TLD"].astype(str).str.lower()
    # URL biçim bayrakları (yalnızca analiz için; modele girmez)
    govde = out["URL"].str.replace(r"^https?://", "", regex=True)
    out["yol_var"] = govde.str.contains("/", regex=False)
    out["www_var"] = govde.str.startswith("www.")
    # Meşru URL'lerin tamamı "https + www + yol yok" biçiminde. Aynı biçimdeki
    # oltalama URL'leri, URL biçimi kısayolunun işe yaramadığı "zor alt küme"yi
    # oluşturur.
    out["bicim_esles"] = out["www_var"] & ~out["yol_var"] & (out["IsHTTPS"] == 1)
    return out


def yukle() -> pd.DataFrame:
    return temizle(ham_veri())


# --------------------------------------------------------------------------
# Bölme: Domain'e göre gruplu + tabakalı
# --------------------------------------------------------------------------
def bolme_olustur(df: pd.DataFrame, kaydet: bool = True) -> pd.DataFrame:
    """%20 test kümesi + eğitim kümesinde 5 ÇD katmanı oluşturur.

    Aynı alan adı hiçbir zaman hem eğitimde hem testte (ya da iki farklı
    katmanda) bulunmaz. Sonuç: satır başına `kume` (egitim/test) ve `katman`
    (0..4, test için -1).
    """
    y = df[TARGET].to_numpy()
    groups = df["Domain"].to_numpy()

    dis = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    egitim_idx, test_idx = next(dis.split(np.zeros(len(df)), y, groups))

    katman = np.full(len(df), -1, dtype=int)
    ic = StratifiedGroupKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)
    for k, (_, val) in enumerate(ic.split(np.zeros(len(egitim_idx)),
                                          y[egitim_idx], groups[egitim_idx])):
        katman[egitim_idx[val]] = k

    bolme = pd.DataFrame({
        "URL": df["URL"],
        "kume": np.where(katman >= 0, "egitim", "test"),
        "katman": katman,
    })
    if kaydet:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        bolme.to_csv(SPLIT_CSV, index=False)
    return bolme


@dataclass
class Veri:
    X_egitim: pd.DataFrame
    y_egitim: np.ndarray
    katman: np.ndarray          # her eğitim satırının ÇD katmanı (0..4)
    X_test: pd.DataFrame
    y_test: np.ndarray
    df_egitim: pd.DataFrame     # analiz sütunları dahil tam satırlar
    df_test: pd.DataFrame

    def cv(self) -> list[tuple[np.ndarray, np.ndarray]]:
        """Tüm modellerin kullandığı sabit ÇD katmanları."""
        return [(np.where(self.katman != k)[0], np.where(self.katman == k)[0])
                for k in range(N_FOLDS)]


def veri_hazirla() -> Veri:
    """Kaydedilmiş bölmeyi kullanarak eğitim/test verisini döndürür."""
    df = yukle()
    if not SPLIT_CSV.exists():
        raise FileNotFoundError(
            "Bölme dosyası yok. Önce Nehir'in 2. notebook'unu çalıştırın "
            "(ya da nehir.veri.bolme_olustur(yukle())).")
    bolme = pd.read_csv(SPLIT_CSV)
    if not (bolme["URL"].to_numpy() == df["URL"].to_numpy()).all():
        raise RuntimeError("Bölme dosyası veriyle eşleşmiyor; yeniden oluşturun.")

    egt = (bolme["kume"] == "egitim").to_numpy()
    df_e = df[egt].reset_index(drop=True)
    df_t = df[~egt].reset_index(drop=True)
    return Veri(
        X_egitim=df_e, y_egitim=df_e[TARGET].to_numpy(),
        katman=bolme.loc[egt, "katman"].to_numpy(),
        X_test=df_t, y_test=df_t[TARGET].to_numpy(),
        df_egitim=df_e, df_test=df_t,
    )
