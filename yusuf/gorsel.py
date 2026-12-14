"""Ortak grafik yardımcıları (tutarlı stil + reports/figures altına kayıt).

Yazan: Yusuf Akıllı (23040301062)
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import ConfusionMatrixDisplay, precision_recall_curve

from nehir.veri import FIG_DIR

RENK = {"A": "#2E75B6", "B": "#C55A11", "meşru": "#5B9BD5", "oltalama": "#C00000",
        "Tümü": "#7F7F7F", "ANOVA-F": "#2E75B6", "Ağaç önemi": "#548235"}


def stil() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 200,
                         "savefig.bbox": "tight", "axes.titleweight": "bold"})


def kaydet(fig, ad: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{ad}.png")


def hata_cubuk(sonuclar: list[dict], metrik: str = "pr_auc", baslik: str = "", ax=None):
    """Model × öznitelik alt kümesi için 1 − ölçüt (log ölçek; düşük = iyi), ort ± ss.

    Skorlar 1'e çok yakın olduğu için farklar hata ölçeğinde daha okunaklıdır.
    """
    from yusuf.degerlendirme import METRIK_ADI
    rows = [{"Model": s["model_adi"], "Alt küme": s["alt_kume"].split(" (")[0],
             "hata": 1 - s["metrikler"][metrik]["ort"], "std": s["metrikler"][metrik]["std"]}
            for s in sonuclar if s["aile"] != "kukla"]
    df = pd.DataFrame(rows)
    modeller = list(dict.fromkeys(df["Model"]))
    kumeler = list(dict.fromkeys(df["Alt küme"]))
    ax = ax or plt.subplots(figsize=(9, 4))[1]
    w = 0.8 / len(kumeler)
    for i, k in enumerate(kumeler):
        d = df[df["Alt küme"] == k].set_index("Model").reindex(modeller)
        x = np.arange(len(modeller)) + (i - (len(kumeler) - 1) / 2) * w
        ax.bar(x, d["hata"].clip(lower=1e-6), w, yerr=d["std"], capsize=3, label=k, color=RENK.get(k))
    ax.set_xticks(np.arange(len(modeller)), modeller, rotation=12)
    ax.set_yscale("log")
    ax.set_ylabel(f"1 − {METRIK_ADI[metrik]} (log; düşük = iyi)")
    ax.set_title(baslik or f"{METRIK_ADI[metrik]} hatası (ÇD ort. ± ss)")
    ax.legend(title="Öznitelik alt kümesi")
    return ax


def pr_egrileri(egriler: list[tuple[str, np.ndarray, np.ndarray]], ax=None, baslik="PR eğrileri"):
    ax = ax or plt.subplots(figsize=(6, 5))[1]
    for etiket, y, p in egriler:
        k, d, _ = precision_recall_curve(y, p)
        ax.plot(d, k, label=etiket, lw=1.6)
    taban = np.mean(egriler[0][1])
    ax.axhline(taban, ls="--", c="grey", lw=1, label=f"Kukla (oran={taban:.3f})")
    ax.set_xlabel("Duyarlılık (recall)")
    ax.set_ylabel("Kesinlik (precision)")
    ax.set_title(baslik)
    ax.legend(fontsize=8, loc="lower left")
    return ax


def karisiklik(y, tahmin, ax=None, baslik="Karışıklık matrisi"):
    ax = ax or plt.subplots(figsize=(4.5, 4))[1]
    ConfusionMatrixDisplay.from_predictions(
        y, tahmin, display_labels=["Meşru", "Oltalama"], cmap="Blues",
        values_format=",d", ax=ax, colorbar=False)
    ax.set_title(baslik)
    ax.set_xlabel("Tahmin edilen sınıf"); ax.set_ylabel("Gerçek sınıf")
    ax.grid(False)
    return ax


def secim_egrisi_ciz(egri: pd.DataFrame, k_secilen: int, baslik: str, ax=None, renk=None):
    ax = ax or plt.subplots(figsize=(6, 3.5))[1]
    ax.errorbar(egri["k"], 1 - egri["ort"], yerr=egri["std"], marker="o", capsize=3, color=renk)
    ax.axvline(k_secilen, ls="--", c="k", lw=1, label=f"seçilen k = {k_secilen}")
    ax.set_yscale("log")
    ax.set_xlabel("Seçilen öznitelik sayısı (k)")
    ax.set_ylabel("1 − PR-AUC (ÇD; log, düşük = iyi)")
    ax.set_title(baslik); ax.legend()
    return ax
