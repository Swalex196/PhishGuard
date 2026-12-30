"""Demo modelini eğitir: raporun A modeli (AdaBoost, yalnız URL), aynı hiperparametreler.

Öznitelikler veri setinden okunmaz, demo.oznitelik ile URL metninden hesaplanır.
Yalnız eğitim kümesi kullanılır; test kümesine dokunulmaz, skor ortak 5 ÇD katmanındandır.

Çalıştırma (proje kökünden):  python -m demo.egit
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.base import clone

from demo.oznitelik import cikar
from nehir.veri import oznitelik_seti, veri_hazirla
from yusuf.degerlendirme import metrik_hesapla, model_olustur

KLASOR = Path(__file__).resolve().parent
PARAMS = {"model__estimator__max_depth": 3, "model__learning_rate": 0.5}


def _katman(pipe, X, y, e, d):
    p = clone(pipe).fit(X.iloc[e], y[e]).predict_proba(X.iloc[d])[:, 1]
    return p


def main():
    v = veri_hazirla()
    sutun = oznitelik_seti("A").tumu
    X = pd.DataFrame([cikar(u) for u in v.X_egitim["URL"]])[sutun]
    y = v.y_egitim
    uyum = {c: round(float((np.isclose(X[c], v.X_egitim[c], atol=0.0015)
                            if c != "TLD" else X[c] == v.X_egitim[c]).mean()), 4) for c in sutun}
    print("Veri setindeki değerle uyuşma oranı:", uyum)

    pipe = model_olustur("ada", "A", PARAMS)
    cv = v.cv()
    cikti = Parallel(n_jobs=5)(delayed(_katman)(pipe, X, y, e, d) for e, d in cv)
    sk = [metrik_hesapla(y[d], p) for (_, d), p in zip(cv, cikti)]
    ozet = {m: [round(float(np.mean([s[m] for s in sk])), 5), round(float(np.std([s[m] for s in sk], ddof=1)), 5)]
            for m in sk[0]}
    oof = np.empty(len(y))
    for (_, d), p in zip(cv, cikti):
        oof[d] = p
    zor = v.df_egitim["bicim_esles"].to_numpy() & (y == 1)
    ozet["zor_alt_kume_duyarlilik"] = round(float((oof[zor] >= 0.5).mean()), 4)
    print("ÇD (ort., ss):", ozet)

    joblib.dump(pipe.fit(X, y), KLASOR / "model.joblib", compress=3)
    (KLASOR / "model_bilgi.json").write_text(
        json.dumps({"cd": ozet, "uyusma": uyum}, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
