"""Modelin döndürmesi gereken JSON yapısı ve doğrulaması."""
import json
import re
from pathlib import Path

PROMPTLAR = Path(__file__).resolve().parent.parent / "prompts"
TAM_SEMA = json.loads((PROMPTLAR / "v4_sema.json").read_text(encoding="utf-8"))
SINIF_ALANLARI = ["kategori", "ciddiyet", "bilesen", "kanit"]
ACIKLAMA_ALANLARI = ["olasi_neden", "cozum", "ozet"]
TURLER = {"string": str, "array": list, "null": type(None)}


def alt_sema(alanlar):
    """Tam şemadan yalnızca verilen alanları içeren bir şema üretir (v5 için)."""
    return {
        "type": "object",
        "properties": {a: TAM_SEMA["properties"][a] for a in alanlar},
        "required": alanlar,
    }


def json_oku(metin):
    """Kod bloğu işaretlerini temizleyip JSON nesnesini okur; okunamazsa None döndürür."""
    metin = metin.strip().removeprefix("```json").removeprefix("```").removesuffix("```")
    try:
        veri = json.loads(metin)
    except json.JSONDecodeError:
        return None
    return veri if isinstance(veri, dict) else None


def hatalar(veri, sema=TAM_SEMA):
    """Verinin şemaya uymayan yönlerini listeler. Boş liste: veri geçerli."""
    if veri is None:
        return ["Cevap geçerli bir JSON nesnesi değil"]
    sorunlar = []
    for alan, kural in sema["properties"].items():
        if alan not in veri:
            sorunlar.append(f"{alan} alanı eksik")
            continue
        deger = veri[alan]
        turler = kural["type"] if isinstance(kural["type"], list) else [kural["type"]]
        if not isinstance(deger, tuple(TURLER[t] for t in turler)):
            sorunlar.append(f"{alan} alanının türü yanlış")
        elif "enum" in kural and deger not in kural["enum"]:
            sorunlar.append(f"{alan} için geçersiz değer: {deger}")
        elif isinstance(deger, list) and (
            not kural["minItems"] <= len(deger) <= kural["maxItems"]
            or not all(isinstance(oge, str) for oge in deger)
        ):
            sorunlar.append(f"{alan} listesi kurala uymuyor")
    return sorunlar


SILME = re.compile(r"\b(?:sil(?:in|ip|erek|inmeli\w*|mek|meyi|ebilir\w*|iniz)?|format(?:la|lay|lan|at)\w*)\b", re.I)


def silme_oneriyor(veri):
    """Öneri veya özette veri silme ya da biçimlendirme geçiyor mu?"""
    return bool(SILME.search(" ".join([*veri.get("cozum", []), veri.get("ozet", "")])))


def tutarsizliklar(veri):
    """Biçimi doğru ama kurallarımızla çelişen cevapları bulur."""
    veri = veri or {}
    if "bilesen" in veri and not veri["bilesen"] and veri.get("kategori") not in ("sorun_yok", "belirsiz"):
        return [
            "bilesen boş ama kategori bir arıza gösteriyor. Logda arıza yoksa kategori sorun_yok, "
            "neden belli değilse belirsiz olmalı. Arıza varsa sorunun başladığı servisin veya disk yolunun adını yaz"
        ]
    return []
