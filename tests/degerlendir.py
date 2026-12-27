"""Prompt sürümlerini aynı loglar üzerinde çalıştırır ve puanlar.

Çalıştırma:
  python tests/degerlendir.py gelistirme            tüm sürümler, 10 geliştirme logu
  python tests/degerlendir.py gelistirme v3 v5      yalnızca seçilen sürümler
  python tests/degerlendir.py test                  son değerlendirme, 32 test logu
"""
import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOK))
from src.analiz import SURUMLER, analiz_et  # noqa: E402
from tests.puanlama import puanla  # noqa: E402

OLCUTLER = ["json_gecerli", "sema_uygun", "kategori_dogru", "ciddiyet_dogru", "bilesen_dogru"]


def tablo(kume, cevaplar):
    satirlar = [
        f"# Sonuçlar: {kume} kümesi", "",
        "| Sürüm | Geçerli JSON | Şemaya uygun | Kategori | Ciddiyet | Bileşen | Ort. süre | Ort. token (girdi / çıktı) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for surum in SURUMLER:
        c = [x for x in cevaplar if x["surum"] == surum]
        if not c:
            continue
        puan = " | ".join(f"{sum(x[o] for x in c)}/{len(c)}" for o in OLCUTLER)
        sure = f"{sum(x['sure_sn'] for x in c) / len(c):.1f} sn".replace(".", ",")
        girdi = sum(k["girdi_token"] or 0 for x in c for k in x["cagrilar"]) / len(c)
        cikti = sum(k["cikti_token"] or 0 for x in c for k in x["cagrilar"]) / len(c)
        satirlar.append(f"| {surum} | {puan} | {sure} | {girdi:.0f} / {cikti:.0f} |")
    return "\n".join(satirlar) + "\n"


def main():
    kume, *surumler = sys.argv[1:]
    surumler = surumler or list(SURUMLER)
    loglar = json.loads((KOK / "data" / f"{kume}.json").read_text(encoding="utf-8"))
    dosya = KOK / "results" / f"{kume}_sonuclari.json"
    eski = json.loads(dosya.read_text(encoding="utf-8")) if dosya.exists() else []
    cevaplar = [x for x in eski if x["surum"] not in surumler]

    for surum in surumler:
        for kayit in loglar:
            # Modele yalnızca log satırları gider. Tekrar deneme kapalıdır, böylece ilk cevap ölçülür.
            cikti = analiz_et("\n".join(kayit["log"]), surum, tekrar_dene=False)
            cevaplar.append({
                "surum": surum, "id": kayit["id"], **puanla(cikti["sonuc"], kayit),
                "sonuc": cikti["sonuc"], "sure_sn": cikti["sure_sn"], "cagrilar": cikti["cagrilar"],
            })
        print(surum, "bitti", flush=True)
        cevaplar.sort(key=lambda x: (x["surum"], x["id"]))
        dosya.write_text(json.dumps(cevaplar, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sonuc = tablo(kume, cevaplar)
    dosya.with_suffix(".md").write_text(sonuc, encoding="utf-8")
    print(sonuc)


if __name__ == "__main__":
    main()
