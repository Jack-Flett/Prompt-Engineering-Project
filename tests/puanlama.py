"""Model cevaplarını doğru cevaplarla karşılaştıran ortak fonksiyonlar."""
import re

from src.sema import hatalar, json_oku


def sade(deger):
    """Bileşen adını sadeleştirir: köşeli parantez, port ve baştaki / önemsizdir."""
    if deger is None or str(deger).strip().lower() in ("", "null", "none"):
        return None
    return re.sub(r":\d+$", "", str(deger).strip().strip("[]").lower()).lstrip("/")


def puanla(veri, kayit):
    """Bir cevabı doğru cevapla karşılaştırır."""
    veri = veri or {}
    dogru = kayit["beklenen"]
    kabul = [sade(b) for b in kayit["kabul_edilen_bilesenler"]]
    return {
        "json_gecerli": bool(veri),
        "sema_uygun": not hatalar(veri),
        "kategori_dogru": veri.get("kategori") == dogru["kategori"],
        "ciddiyet_dogru": veri.get("ciddiyet") == dogru["ciddiyet"],
        "bilesen_dogru": "bilesen" in veri and sade(veri["bilesen"]) in kabul,
    }


__all__ = ["json_oku", "puanla", "sade"]
