"""Web uygulamasının ortak yardımcıları: etiketler, örnek loglar, sonuç dosyaları."""
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
if str(KOK) not in sys.path:
    sys.path.insert(0, str(KOK))

KATEGORI = {
    "veritabani": "Veritabanı", "ag": "Ağ", "bellek": "Bellek", "disk": "Disk", "kimlik": "Kimlik ve yetki",
    "yapilandirma": "Yapılandırma", "sorun_yok": "Sorun yok", "belirsiz": "Belirsiz",
}
# Ciddiyet: (etiket, renk, simge). Anlam yalnızca renkle verilmez.
CIDDIYET = {
    "dusuk": ("Düşük", "green", ":material/check_circle:"),
    "orta": ("Orta", "orange", ":material/warning:"),
    "yuksek": ("Yüksek", "red", ":material/error:"),
}
GIZLENEN = {
    "GIZLI": "parola veya anahtar", "EPOSTA": "e-posta", "IP": "IP adresi",
    "KART": "kart numarası", "TELEFON": "telefon", "TCKN": "T.C. kimlik no",
}
SURUM = {
    "v1": "v1 · Zero-shot", "v2": "v2 · Rol ve kurallar", "v3": "v3 · Few-shot",
    "v4": "v4 · JSON şeması", "v5": "v5 · Prompt zinciri",
}
PROMPT_DOSYALARI = {
    "v1": ["v1_zero_shot.md"], "v2": ["v2_rol_ve_kurallar.md"], "v3": ["v3_few_shot.md"],
    "v4": ["v3_few_shot.md", "v4_sema.json"], "v5": ["v5a_siniflandirma.md", "v5b_aciklama.md"],
}
# İçindeki bilgiler sahtedir; maskelemeyi göstermek için hazırlandı.
HASSAS_ORNEK = """2026-12-28 09:30:00 INFO  [crm-sync] Connecting to postgres://crm:SahteParola42@crm-db:5432/crm
2026-12-28 09:30:01 ERROR [crm-db] password authentication failed for user "crm" from 192.0.2.14
2026-12-28 09:30:01 ERROR [crm-sync] Sync stopped, contact deniz.yilmaz@example.com
2026-12-28 09:30:09 INFO  [web] GET / 200 21ms
2026-12-28 09:30:15 INFO  [web] POST /checkout 200 118ms"""


def _json(yol):
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else []


def ornek_loglar():
    """Arayüzdeki hazır örnekler. Test logları kullanılmaz."""
    loglar = {k["id"]: "\n".join(k["log"]) for k in _json(KOK / "data" / "gelistirme.json")}
    return {
        "Bağlantı havuzu dolu": loglar["G01"],
        "Disk dolunca çöken veritabanı": loglar["G09"],
        "Nedeni belli olmayan hata": loglar["G08"],
        "Sağlıklı sistem": loglar["G07"],
        "Parola ve e-posta içeren log": HASSAS_ORNEK,
    }


def sonuclar(kume):
    return _json(KOK / "results" / f"{kume}_sonuclari.json")


def loglar(kume):
    return {k["id"]: k for k in _json(KOK / "data" / f"{kume}.json")}


def prompt_metni(dosya):
    return (KOK / "prompts" / dosya).read_text(encoding="utf-8")
