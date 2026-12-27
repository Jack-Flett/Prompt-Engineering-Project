"""Log modele gönderilmeden önce hassas bilgileri gizler (yapay zeka kullanmaz)."""
import re

# (etiket, desen). Değer adlı "deger" grubu varsa yalnızca o kısım gizlenir.
KURALLAR = [
    ("GIZLI", re.compile(r"://[^\s:/@]+:(?P<deger>[^\s/@]+)@")),  # postgres://kullanici:parola@sunucu
    ("GIZLI", re.compile(r"\b(?:Bearer|Basic)\s+(?P<deger>[\w\-.~+/=]{8,})", re.I)),
    ("GIZLI", re.compile(r"\beyJ[\w-]+\.[\w-]+\.[\w-]+")),  # JWT
    ("GIZLI", re.compile(
        r"[\w-]*(?:password|passwd|pwd|parola|sifre|şifre|secret|token|api[_-]?key|access[_-]?key)[\w-]*"
        r"[\"']?\s*[=:]\s*[\"']?(?P<deger>[^\s\"',;&<]+)", re.I)),
    ("EPOSTA", re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")),
    ("KART", re.compile(r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b")),
    ("TELEFON", re.compile(r"(?<![\w.])(?:\+90|0)[ -]?5\d{2}[ -]?\d{3}[ -]?\d{2}[ -]?\d{2}\b")),
    ("TCKN", re.compile(r"\b[1-9]\d{10}\b")),
    ("IP", re.compile(r"\b(?!127\.0\.0\.1\b|0\.0\.0\.0\b)(?:\d{1,3}\.){3}\d{1,3}\b")),
]


def maskele(metin):
    """Gizlenmiş metni ve her türden kaç farklı değer gizlendiğini döndürür.

    Aynı değer her yerde aynı etiketi alır (<IP_1>), böylece satırlar arasındaki ilişki korunur.
    """
    bulunan = {}

    def degistir(etiket):
        def isle(eslesme):
            tam = eslesme.group(0)
            deger = eslesme.groupdict().get("deger") or tam
            degerler = bulunan.setdefault(etiket, [])
            if deger not in degerler:
                degerler.append(deger)
            yeni = f"<{etiket}_{degerler.index(deger) + 1}>"
            if deger == tam:
                return yeni
            bas = eslesme.start("deger") - eslesme.start()
            return tam[:bas] + yeni + tam[bas + len(deger):]
        return isle

    for etiket, desen in KURALLAR:
        metin = desen.sub(degistir(etiket), metin)
    return metin, {etiket: len(degerler) for etiket, degerler in bulunan.items()}
