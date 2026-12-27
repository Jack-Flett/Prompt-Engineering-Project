"""Bir logu baştan sona analiz eder: maskeleme, model çağrıları, JSON kontrolü."""
import json

from src.llm import sor
from src.maskeleme import maskele
from src.sema import ACIKLAMA_ALANLARI, PROMPTLAR, SINIF_ALANLARI, TAM_SEMA, alt_sema, hatalar, json_oku, tutarsizliklar

MODEL = "qwen3.5:4b"
SECILEN_SURUM = "v4"  # test sonuçlarına göre uygulamada kullanılan sürüm

# Her adım: (prompt dosyası, beklenen şema, şema API'de zorunlu tutulsun mu)
SURUMLER = {
    "v1": [("v1_zero_shot.md", TAM_SEMA, False)],
    "v2": [("v2_rol_ve_kurallar.md", TAM_SEMA, False)],
    "v3": [("v3_few_shot.md", TAM_SEMA, False)],
    "v4": [("v3_few_shot.md", TAM_SEMA, True)],  # aynı prompt, tek fark zorunlu şema
    "v5": [
        ("v5a_siniflandirma.md", alt_sema(SINIF_ALANLARI), True),
        ("v5b_aciklama.md", alt_sema(ACIKLAMA_ALANLARI), True),
    ],
}


def analiz_et(log, surum=SECILEN_SURUM, tekrar_dene=True, model=MODEL):
    """Analiz sonucunu, maskelenmiş logu ve her model çağrısının kaydını döndürür."""
    maskeli, gizlenen = maskele(log)
    # Log içinden etiketi kapatıp talimat eklemeyi önler.
    guvenli = maskeli.replace("<log>", "").replace("</log>", "")
    sonuc, cagrilar, sorunlar = {}, [], []

    for dosya, sema, zorunlu in SURUMLER[surum]:
        sistem = (PROMPTLAR / dosya).read_text(encoding="utf-8")
        mesaj = f"<log>\n{guvenli}\n</log>"
        if sonuc:  # zincirin ikinci adımı ilk adımın sonucunu da görür
            mesaj += f"\n\n<siniflandirma>\n{json.dumps(sonuc, ensure_ascii=False)}\n</siniflandirma>"
        cevap = sor(model, sistem, mesaj, sema if zorunlu else None)
        cagrilar.append({"prompt": dosya, **cevap})
        veri = json_oku(cevap["metin"])
        sorunlar = hatalar(veri, sema)
        uyarilar = sorunlar + tutarsizliklar(veri)
        if uyarilar and tekrar_dene:
            mesaj += "\n\nÖnceki cevabın geçersizdi: " + "; ".join(uyarilar) + ". Kurallara uyan JSON'u yeniden yaz."
            cevap = sor(model, sistem, mesaj, sema if zorunlu else None)
            cagrilar.append({"prompt": dosya, **cevap})
            veri = json_oku(cevap["metin"])
            sorunlar = hatalar(veri, sema)
        sonuc.update(veri or {})
        if sorunlar:
            break

    return {
        "surum": surum,
        "sonuc": sonuc,
        "sorunlar": sorunlar,
        "maskeli_log": maskeli,
        "gizlenen": gizlenen,
        "cagrilar": cagrilar,
        "sure_sn": round(sum(c["sure_sn"] for c in cagrilar), 2),
    }
