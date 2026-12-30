"""PhishGuard demosu: URL yazınca yalnız adrese bakarak tahmin veren yerel sayfa.

Girilen adres AÇILMAZ; yalnızca metni incelenir. Sunucu yalnız bu bilgisayardan erişilebilir.

Çalıştırma (proje kökünden):  python -m demo.uygulama   ->  http://127.0.0.1:8445
"""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import joblib
import pandas as pd

from demo.oznitelik import alan_adi, bicim, cikar

KLASOR = Path(__file__).resolve().parent
PORT = 8445
MODEL = joblib.load(KLASOR / "model.joblib")


def tahmin(url: str) -> dict:
    url = url.strip()
    if not re.match(r"^https?://", url, re.I):
        return {"hata": "Adresi http:// veya https:// ile başlayarak yazın."}
    if len(url) > 2000 or re.search(r"\s", url) or "." not in alan_adi(url):
        return {"hata": "Bu geçerli bir web adresine benzemiyor."}
    oz = cikar(url)
    p = float(MODEL.predict_proba(pd.DataFrame([oz]))[0, 1])
    return {"url": url, "olasilik": p, "oltalama": p >= 0.5, "bicim": bicim(url), "oznitelikler": oz}


class Istek(BaseHTTPRequestHandler):
    def _yanit(self, kod, govde, tur):
        self.send_response(kod)
        self.send_header("Content-Type", tur + "; charset=utf-8")
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        self.wfile.write(govde)

    def do_GET(self):
        if self.path != "/":
            return self._yanit(404, b"", "text/plain")
        self._yanit(200, (KLASOR / "sayfa.html").read_bytes(), "text/html")

    def do_POST(self):
        if self.path != "/tahmin":
            return self._yanit(404, b"", "text/plain")
        try:
            n = min(int(self.headers.get("Content-Length", 0)), 20_000)
            sonuc = tahmin(str(json.loads(self.rfile.read(n))["url"]))
        except (ValueError, KeyError, TypeError):
            sonuc = {"hata": "İstek okunamadı."}
        self._yanit(200, json.dumps(sonuc, ensure_ascii=False).encode(), "application/json")

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print(f"PhishGuard demosu: http://127.0.0.1:{PORT}  (durdurmak için Ctrl+C)", flush=True)
    try:
        ThreadingHTTPServer(("127.0.0.1", PORT), Istek).serve_forever()
    except KeyboardInterrupt:
        pass
