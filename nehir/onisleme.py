"""Ortak ön işleme pipeline'ı (ColumnTransformer) — ekibin ORTAK adımı.

Ekip tek bir temizleme/kodlama prosedüründe anlaşmıştır:
  * sayım öznitelikleri  -> log1p + StandardScaler
  * oran öznitelikleri   -> StandardScaler
  * ikili öznitelikler   -> olduğu gibi (0/1)
  * TLD                  -> en sık 20 değer + "diğer" (one-hot)

Aynı gösterim TÜM modellerde kullanılır. log1p ve standartlaştırma monoton
dönüşümler olduğundan ağaç tabanlı modeller bundan etkilenmez; böylece her
üyenin öznitelik seçimi tüm modelleri için aynı sütunlar üzerinde çalışır.

Tüm adımlar (ve öznitelik seçimi) Pipeline içinde, her ÇD katmanında yalnızca
eğitim kısmında öğrenilir.

Yazan: Nehir Sevil (23040301072)
"""
from __future__ import annotations

import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from nehir.veri import COUNT_COLS, OznitelikSeti

TLD_ENCOK = 20  # en sık 20 TLD + "diğer"


def on_isleyici(oz: OznitelikSeti) -> ColumnTransformer:
    """Bir öznitelik seti için ortak ColumnTransformer'ı kurar."""
    sayim = [c for c in oz.sayisal if c in COUNT_COLS]
    oran = [c for c in oz.sayisal if c not in COUNT_COLS]
    sayim_pipe = Pipeline([
        ("log1p", FunctionTransformer(np.log1p, feature_names_out="one-to-one")),
        ("olcek", StandardScaler()),
    ])
    tld = OneHotEncoder(handle_unknown="infrequent_if_exist",
                        max_categories=TLD_ENCOK + 1, sparse_output=False)
    return ColumnTransformer(
        [("sayim", sayim_pipe, sayim),
         ("oran", StandardScaler(), oran),
         ("ikili", "passthrough", list(oz.ikili)),
         ("tld", tld, list(oz.kategorik))],
        remainder="drop", verbose_feature_names_out=False)


def model_pipeline(oz: OznitelikSeti, model, secici=None) -> Pipeline:
    """ön işleme -> (isteğe bağlı) öznitelik seçimi -> model"""
    adimlar = [("on", on_isleyici(oz))]
    if secici is not None:
        adimlar.append(("secim", secici))
    adimlar.append(("model", model))
    return Pipeline(adimlar)
