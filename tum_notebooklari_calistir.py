"""Tüm sonuçları baştan üretir: veriyi indirir ve notebook'ları doğru sırada çalıştırır.

Kullanım (proje kök klasöründen):
    python tum_notebooklari_calistir.py

Beklenen süre: sıradan bir dizüstü bilgisayarda ~15-30 dakika (en uzun adım k-NN).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SIRA = [
    "nehir/NehirSevil_23040301072_PhishGuard_FET445_1.ipynb",   # veri, bölme, EDA
    "nehir/NehirSevil_23040301072_PhishGuard_FET445_2.ipynb",   # temel model, lojistik regresyon
    "nehir/NehirSevil_23040301072_PhishGuard_FET445_3.ipynb",   # sızıntı ablasyonu
    "yusuf/YusufAkilli_23040301062_PhishGuard_FET445_1.ipynb",  # karar ağacı
    "yusuf/YusufAkilli_23040301062_PhishGuard_FET445_2.ipynb",  # k-NN
    "yusuf/YusufAkilli_23040301062_PhishGuard_FET445_3.ipynb",  # karşılaştırma, test, hata analizi
]


def main() -> None:
    subprocess.run([sys.executable, "-m", "nehir.veri_indir"], cwd=ROOT, check=True)
    for nb in SIRA:
        print(f"\n=== Çalıştırılıyor: {nb}", flush=True)
        subprocess.run([sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
                        "--inplace", "--ExecutePreprocessor.timeout=7200", nb], cwd=ROOT, check=True)
    print("\nTamamlandı. Şekiller: reports/figures/, tablolar: results/")


if __name__ == "__main__":
    main()
