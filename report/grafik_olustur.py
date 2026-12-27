"""Rapordaki grafikleri results/ klasöründeki sonuçlardan üretir: python report/grafik_olustur.py"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

KOK = Path(__file__).resolve().parent.parent
SEKILLER = KOK / "report" / "sekiller"
SURUMLER = ["v1", "v2", "v3", "v4", "v5"]
ALANLAR = {"kategori_dogru": "Kategori", "ciddiyet_dogru": "Ciddiyet", "bilesen_dogru": "Bileşen"}
RENK, METIN, GRI = "#DD8452", "#333333", "#8C8C8C"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": METIN,
                     "axes.edgecolor": "#CCCCCC", "xtick.color": METIN, "ytick.color": GRI})


def oku(ad):
    return json.loads((KOK / "results" / ad).read_text(encoding="utf-8"))


def test_puanlari():
    cevaplar = oku("test_sonuclari.json")
    sekil, eksenler = plt.subplots(1, 3, figsize=(10, 3.4), sharey=True)
    for eksen, (alan, ad) in zip(eksenler, ALANLAR.items()):
        for i, surum in enumerate(SURUMLER):
            c = [x[alan] for x in cevaplar if x["surum"] == surum]
            oran = 100 * sum(c) / len(c)
            eksen.bar(i, oran, width=0.62, color=RENK)
            eksen.text(i, oran + 2, f"%{oran:.0f}", ha="center", fontsize=10)
        eksen.set_title(ad, fontsize=11, fontweight="bold", loc="left")
        eksen.set_xticks(range(5), SURUMLER)
        eksen.set_ylim(0, 105)
        eksen.set_yticks([0, 50, 100], ["%0", "%50", "%100"])
        eksen.grid(axis="y", color="#EEEEEE")
        eksen.set_axisbelow(True)
        eksen.tick_params(length=0)
        for kenar in ("top", "right", "left"):
            eksen.spines[kenar].set_visible(False)
    sekil.tight_layout(w_pad=2.5)
    sekil.savefig(SEKILLER / "test_puanlari.png", dpi=170)


def optimizasyon():
    turlar = [oku("gelistirme_tur1.json"), oku("gelistirme_sonuclari.json")]
    sekil, eksen = plt.subplots(figsize=(7.2, 2.7))
    for y, surum in enumerate(["v5", "v4", "v3", "v2"]):
        once, sonra = (sum(x[a] for x in t if x["surum"] == surum for a in ALANLAR) for t in turlar)
        eksen.plot([once, sonra], [y, y], color="#DDDDDD", lw=3, zorder=1)
        eksen.scatter(once, y, s=75, color="white", edgecolor=GRI, lw=2, zorder=2, label="1. tur" if y == 0 else None)
        eksen.scatter(sonra, y, s=75, color=RENK, zorder=2, label="2. tur" if y == 0 else None)
        eksen.text(once - 0.22, y, once, ha="right", va="center")
        eksen.text(sonra + 0.22, y, sonra, ha="left", va="center", fontweight="bold")
    eksen.set_yticks(range(4), ["v5", "v4", "v3", "v2"])
    eksen.tick_params(axis="y", colors=METIN, length=0)
    eksen.set_xlim(22, 30.6)
    eksen.set_ylim(-0.6, 3.6)
    eksen.set_xticks(range(22, 31, 2))
    eksen.set_xlabel("Doğru cevap (30 üzerinden)")
    eksen.grid(axis="x", color="#EEEEEE")
    eksen.set_axisbelow(True)
    for kenar in ("top", "right", "left"):
        eksen.spines[kenar].set_visible(False)
    eksen.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, frameon=False)
    sekil.tight_layout()
    sekil.savefig(SEKILLER / "optimizasyon.png", dpi=170)


if __name__ == "__main__":
    test_puanlari()
    optimizasyon()
