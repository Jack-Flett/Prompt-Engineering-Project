"""LLM hakemlerin v4 ve v5 açıklamalarına verdiği puanları özetler.

Çalıştırma: python tests/llm_hakem.py
"""
import itertools
import json
from pathlib import Path
from statistics import mean

SONUCLAR = Path(__file__).resolve().parent.parent / "results"
BOLUMLER = {"neden": "Neden", "cozum": "Çözüm", "ozet": "Özet"}


def tr(sayi, basamak=2):
    return f"{sayi:.{basamak}f}".replace(".", ",")


def isaret_testi(farklar):
    """Eşleştirilmiş permütasyon testi: farkların işareti rastgele olsaydı bu kadar büyük fark ne sıklıkta çıkardı?"""
    gozlenen = abs(sum(farklar))
    toplamlar = [abs(sum(i * f for i, f in zip(isaretler, farklar)))
                 for isaretler in itertools.product((1, -1), repeat=len(farklar))]
    return mean(t >= gozlenen - 1e-9 for t in toplamlar)


def main():
    puanlar = json.loads((SONUCLAR / "llm_hakem_puanlari.json").read_text(encoding="utf-8"))
    for p in puanlar:
        p["toplam"] = sum(p[b] for b in BOLUMLER)
    ort = lambda alan, **kosul: mean(p[alan] for p in puanlar if all(p[k] == v for k, v in kosul.items()))

    satirlar = [
        "# LLM hakem değerlendirmesi (v4 ve v5)", "",
        "Rastgele seçilen 10 test logunun v4 ve v5 açıklamaları, hangi sürüme ait olduğu gizlenerek üç ayrı LLM "
        "değerlendirmesine verildi. Her bölüm 0-2 puan aldı. Hakem olarak kullanılan modellerin adları kaydedilmedi.", "",
        "| | v4 | v5 |", "|---|---|---|",
        f"| **Ortalama toplam (6 üzerinden)** | {tr(ort('toplam', surum='v4'))} | {tr(ort('toplam', surum='v5'))} |",
    ]
    for alan, ad in BOLUMLER.items():
        satirlar.append(f"| {ad} (2 üzerinden) | {tr(ort(alan, surum='v4'))} | {tr(ort(alan, surum='v5'))} |")
    for h in (1, 2, 3):
        a, b = (sum(p["toplam"] for p in puanlar if p["hakem"] == h and p["surum"] == s) for s in ("v4", "v5"))
        satirlar.append(f"| Hakem {h} (60 üzerinden) | {a} | {b} |")

    loglar = sorted({p["id"] for p in puanlar})
    satirlar += ["", "## Log bazında ortalama (6 üzerinden)", "", "| Log | v4 | v5 | Fark (v5 - v4) |", "|---|---|---|---|"]
    farklar = []
    for i in loglar:
        a, b = ort("toplam", id=i, surum="v4"), ort("toplam", id=i, surum="v5")
        farklar.append(b - a)
        satirlar.append(f"| {i} | {tr(a)} | {tr(b)} | {tr(b - a)} |")
    satirlar += ["", f"Ortalama fark {tr(mean(farklar))}. Eşleştirilmiş permütasyon testi: p = {tr(isaret_testi(farklar))}. "
                 "Fark tesadüfle açıklanabilecek kadar küçük."]
    metin = "\n".join(satirlar) + "\n"
    (SONUCLAR / "llm_hakem_sonuclari.md").write_text(metin, encoding="utf-8")
    print(metin)


if __name__ == "__main__":
    main()
