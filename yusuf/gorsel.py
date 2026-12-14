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

RENK = {"A": "#2E75B6", "B": "#C55A11", "meşru": "#5B9BD5", "oltalama": "#C00000"}


def stil() -> None:
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 200,
                         "savefig.bbox": "tight", "axes.titleweight": "bold"})


def kaydet(fig, ad: str) -> None:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / f"{ad}.png")


def metrik_cubuk(sonuclar: list[dict], metrik: str = "pr_auc", baslik: str | None = None,
                 ax=None):
    """Model × yapılandırma için ortalama ± std çubuk grafiği."""
    from yusuf.degerlendirme import METRIK_ADI, MODEL_ADI
    rows = [{"Model": MODEL_ADI[s["model"]], "Yapılandırma": s["yapilandirma"],
             "ort": s["metrikler"][metrik]["ort"], "std": s["metrikler"][metrik]["std"]}
            for s in sonuclar]
    df = pd.DataFrame(rows)
    modeller = [m for m in MODEL_ADI.values() if m in set(df["Model"])]
    yapilar = sorted(df["Yapılandırma"].unique())
    ax = ax or plt.subplots(figsize=(8, 4))[1]
    w = 0.8 / len(yapilar)
    for i, y in enumerate(yapilar):
        d = df[df["Yapılandırma"] == y].set_index("Model").reindex(modeller)
        x = np.arange(len(modeller)) + (i - (len(yapilar) - 1) / 2) * w
        ax.bar(x, d["ort"], w, yerr=d["std"], capsize=3, label=f"Yapılandırma {y}",
               color=RENK.get(y[0]), alpha=0.9 if i == 0 else 0.75)
    ax.set_xticks(np.arange(len(modeller)), modeller, rotation=10)
    ax.set_ylabel(METRIK_ADI[metrik] + " (ÇD ort. ± std)")
    ax.set_title(baslik or f"{METRIK_ADI[metrik]} karşılaştırması")
    ax.legend()
    return ax


def pr_egrileri(egriler: list[tuple[str, np.ndarray, np.ndarray]], ax=None, baslik="PR eğrileri"):
    ax = ax or plt.subplots(figsize=(6, 5))[1]
    for etiket, y, p in egriler:
        k, d, _ = precision_recall_curve(y, p)
        ax.plot(d, k, label=etiket, lw=1.6)
    taban = np.mean(egriler[0][1])
    ax.axhline(taban, ls="--", c="grey", lw=1, label=f"Temel (oran={taban:.3f})")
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
    ax.grid(False)
    return ax
