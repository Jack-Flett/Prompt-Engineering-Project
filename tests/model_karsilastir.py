"""Aday modelleri 10 geliştirme logunda aynı promptla karşılaştırır.

Çalıştırma:
  python tests/model_karsilastir.py            modelleri çalıştırır ve puanlar
  python tests/model_karsilastir.py --puanla   kayıtlı cevapları yeniden puanlar
"""
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
from src.llm import sor  # noqa: E402
from src.sema import json_oku  # noqa: E402
from tests.puanlama import puanla  # noqa: E402

MODELLER = ["qwen3.5:4b", "gemma3:4b", "ministral-3:8b"]
SONUC = KOK / "results" / "model_karsilastirma.json"
TABLO = KOK / "results" / "model_karsilastirma.md"


def calistir(loglar):
    """Her modeli her logda çalıştırır ve ham cevapları kaydeder."""
    prompt = (KOK / "prompts" / "v2_rol_ve_kurallar.md").read_text()
    cevaplar = []
    for model in MODELLER:
        for kayit in loglar:
            # Modele yalnızca log satırları gönderilir, beklenen cevap gönderilmez.
            cevap = sor(model, prompt, "<log>\n" + "\n".join(kayit["log"]) + "\n</log>")
            cevaplar.append({"model": model, "id": kayit["id"], **cevap})
            print(model, kayit["id"], flush=True)
    return cevaplar


def main():
    loglar = json.loads((KOK / "data" / "gelistirme.json").read_text())
    if "--puanla" in sys.argv:
        cevaplar = json.loads(SONUC.read_text())
    else:
        cevaplar = calistir(loglar)
    kayitlar = {k["id"]: k for k in loglar}
    cevaplar = [{**c, **puanla(json_oku(c["metin"]), kayitlar[c["id"]])} for c in cevaplar]
    SONUC.write_text(json.dumps(cevaplar, ensure_ascii=False, indent=2) + "\n")

    satirlar = [
        "# Model karşılaştırması", "",
        f"{len(loglar)} geliştirme logu, aynı prompt (v2), temperature 0.", "",
        "| Model | Geçerli JSON | Kategori | Ciddiyet | Bileşen | Ortalama süre |",
        "|---|---|---|---|---|---|",
    ]
    for model in MODELLER:
        c = [x for x in cevaplar if x["model"] == model]
        puan = [f"{sum(x[a] for x in c)}/{len(c)}"
                for a in ("json_gecerli", "kategori_dogru", "ciddiyet_dogru", "bilesen_dogru")]
        sure = f"{sum(x['sure_sn'] for x in c) / len(c):.1f} sn".replace(".", ",")
        satirlar.append(f"| `{model}` | {' | '.join(puan)} | {sure} |")
    TABLO.write_text("\n".join(satirlar) + "\n")
    print("\n".join(satirlar))


if __name__ == "__main__":
    main()
