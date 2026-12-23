"""PhiUSIIL veri setini UCI deposundan indirir ve data/raw/ altına çıkarır.

Kullanım (proje kök klasöründen):
    python -m nehir.veri_indir

Yazan: Nehir Sevil (23040301072)
"""
from __future__ import annotations

import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

UCI_ZIP_URL = "https://archive.ics.uci.edu/static/public/967/phiusiil+phishing+url+dataset.zip"
CSV_NAME = "PhiUSIIL_Phishing_URL_Dataset.csv"

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"


def indir(force: bool = False) -> Path:
    """Veri setini indirir; dosya zaten varsa tekrar indirmez."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    hedef = RAW_DIR / CSV_NAME
    if hedef.exists() and not force:
        print(f"Zaten mevcut: {hedef}")
        return hedef

    print(f"İndiriliyor: {UCI_ZIP_URL}")
    with urllib.request.urlopen(UCI_ZIP_URL, timeout=120) as yanit:
        icerik = yanit.read()
    print(f"İndirilen boyut: {len(icerik) / 1e6:.1f} MB")

    with zipfile.ZipFile(io.BytesIO(icerik)) as zf:
        csv_adlari = [n for n in zf.namelist() if n.lower().endswith(".csv")]
        if not csv_adlari:
            raise RuntimeError("ZIP içinde CSV bulunamadı.")
        with zf.open(csv_adlari[0]) as kaynak:
            hedef.write_bytes(kaynak.read())

    sha = hashlib.sha256(hedef.read_bytes()).hexdigest()
    print(f"Kaydedildi: {hedef}\nSHA-256: {sha}")
    return hedef


if __name__ == "__main__":
    indir(force="--force" in sys.argv)
