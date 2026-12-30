"""Bir URL metninden yapılandırma A (yalnız URL) özniteliklerini hesaplar.

Veri setinin öznitelik kodu yayımlanmadığı için sayma kuralları veriden çıkarıldı:
sayımlar, adresin son karakteri atılıp baştaki "http(s)://" ve "www." silindikten
sonra yapılır. Bu kural meşru URL'lerin sütunlarıyla birebir uyuşur; oltalama
URL'lerinin bir kısmında veri seti son karakteri de sayar. Demo modeli bu farktan
etkilenmesin diye eğitimde de tahminde de aynı fonksiyon kullanılır.
"""
from __future__ import annotations

import re

_SEMA = re.compile(r"^https?://", re.I)
_GIZLI = re.compile(r"%[0-9a-fA-F]{2}")
_IP = re.compile(r"^\d{1,3}(\.\d{1,3}){3}$")


def alan_adi(url: str) -> str:
    host = re.split(r"[/?#]", _SEMA.sub("", url), maxsplit=1)[0]
    return host.rsplit("@", 1)[-1].split(":", 1)[0].lower()


def _devam_orani(s: str) -> float:
    """En uzun harf, rakam ve özel karakter dizilerinin toplamı / uzunluk."""
    if not s:
        return 0.0
    toplam = sum(max((len(x) for x in re.findall(d, s)), default=0)
                 for d in (r"[A-Za-z]+", r"[0-9]+", r"[^A-Za-z0-9]+"))
    return toplam / len(s)


def cikar(url: str) -> dict:
    url = url.strip()
    host = alan_adi(url)
    n = max(len(url) - 1, 1)
    govde = re.sub(r"^www\.", "", _SEMA.sub("", url[:-1]), flags=re.I)
    harf = len(re.findall(r"[A-Za-z]", govde))
    rakam = len(re.findall(r"[0-9]", govde))
    esit, soru, ve = govde.count("="), govde.count("?"), govde.count("&")
    diger = len(govde) - harf - rakam - esit - soru - ve
    gizli = 3 * len(_GIZLI.findall(url))
    tld = host.rsplit(".", 1)[-1]
    return {
        "URLLength": n, "DomainLength": len(host),
        "CharContinuationRate": _devam_orani(re.sub(r"^www\.", "", host).rsplit(".", 1)[0]),
        "TLDLength": len(tld), "NoOfSubDomain": max(host.count(".") - 1, 0),
        "NoOfObfuscatedChar": gizli, "ObfuscationRatio": round(gizli / n, 3),
        "NoOfLettersInURL": harf, "LetterRatioInURL": round(harf / n, 3),
        "NoOfDegitsInURL": rakam, "DegitRatioInURL": round(rakam / n, 3),
        "NoOfEqualsInURL": esit, "NoOfQMarkInURL": soru, "NoOfAmpersandInURL": ve,
        "NoOfOtherSpecialCharsInURL": diger, "SpacialCharRatioInURL": round(diger / n, 3),
        "IsDomainIP": int(bool(_IP.match(host))), "HasObfuscation": int(gizli > 0),
        "IsHTTPS": int(url.lower().startswith("https://")), "TLD": tld,
    }


def bicim(url: str) -> dict:
    """Veri setindeki tüm meşru URL'lerin ortak biçimi (nehir.veri.temizle ile aynı tanım)."""
    govde = _SEMA.sub("", url.strip())
    return {"https": url.strip().lower().startswith("https://"),
            "www": govde.lower().startswith("www."), "yol_yok": "/" not in govde}
