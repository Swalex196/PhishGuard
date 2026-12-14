"""Tüm sonuçları baştan üretir: veriyi indirir ve notebook'ları doğru sırada çalıştırır.

Kullanım (proje kök klasöründen):
    python tum_notebooklari_calistir.py

Beklenen süre: sıradan bir dizüstü bilgisayarda ~1-2 saat (20 çekirdekte ~45 dk).
"""
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIRA = [
    "nehir/NehirSevil_23040301072_PhishGuard_FET445_1.ipynb",   # veri sözlüğü, kalite, ortak hazırlık, bölme, EDA
    "nehir/NehirSevil_23040301072_PhishGuard_FET445_2.ipynb",   # ANOVA-F + kukla, LR, NB, RF, HGB
    "nehir/NehirSevil_23040301072_PhishGuard_FET445_3.ipynb",   # sızıntı ablasyonu
    "yusuf/YusufAkilli_23040301062_PhishGuard_FET445_1.ipynb",  # ağaç önemi + kukla, karar ağacı, k-NN, ET, AdaBoost
    "yusuf/YusufAkilli_23040301062_PhishGuard_FET445_2.ipynb",  # ekip tablosu, A vs B, kısayol, hata analizi
]


def main() -> None:
    import nbformat
    from nbconvert.preprocessors import ExecutePreprocessor

    subprocess.run([sys.executable, "-m", "nehir.veri_indir"], cwd=ROOT, check=True)
    for nb in SIRA:
        yol = ROOT / nb
        print(f"\n=== Çalıştırılıyor: {nb}", flush=True)
        t0 = time.perf_counter()
        defter = nbformat.read(yol, as_version=4)
        try:
            ExecutePreprocessor(timeout=7200, kernel_name="python3").preprocess(
                defter, {"metadata": {"path": str(yol.parent)}})
        finally:
            nbformat.write(defter, yol)   # hata olsa bile çıktıları kaydet
        print(f"    bitti ({time.perf_counter() - t0:.0f} sn)", flush=True)
    print("\nTamamlandı. Şekiller: reports/figures/, tablolar: results/")


if __name__ == "__main__":
    main()
