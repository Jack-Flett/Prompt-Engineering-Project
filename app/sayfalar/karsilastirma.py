"""Prompt Karşılaştırma sayfası: beş prompt sürümünün puanları, metinleri ve cevapları."""
import altair as alt
import pandas as pd
import streamlit as st

from yardimci import CIDDIYET, KATEGORI, PROMPT_DOSYALARI, SURUM, loglar, prompt_metni, sonuclar

RENK = "#DD8452"
KUMELER = {"test": "Test logları", "gelistirme": "Geliştirme logları"}
ANA = {"kategori_dogru": "Kategori", "ciddiyet_dogru": "Ciddiyet", "bilesen_dogru": "Bileşen"}

st.title("Prompt Karşılaştırma")
st.write("Her sürüm bir öncekine tek bir teknik ekler. Hepsi aynı model ve aynı loglarla denendi. "
         "Uygulamada **v4** kullanılıyor: v5 ile benzer sonuç veriyor ama daha hızlı.")

veriler = {k: sonuclar(k) for k in KUMELER}
mevcut = [k for k in KUMELER if veriler[k]]
if not mevcut:
    st.info("Henüz sonuç yok. Önce `python tests/degerlendir.py test` komutunu çalıştırın.")
    st.stop()

kume = st.segmented_control("Log kümesi", mevcut, default=mevcut[0], format_func=KUMELER.get) or mevcut[0]
df = pd.DataFrame(veriler[kume])
sayi = df["id"].nunique()
surumler = [s for s in SURUM if s in set(df["surum"])]
if kume == "test":
    st.caption(f"{sayi} log. Promptlar iyileştirilirken bu loglar kullanılmadı.")
else:
    st.caption(f"{sayi} log. Promptlar bu loglara bakılarak iyileştirildi, bu yüzden puanlar olduğundan yüksek görünebilir.")
if len(surumler) < len(SURUM):
    st.warning("Bu kümede henüz bütün sürümlerin sonucu yok.")

# ------------------------------------------------------------------ puanlar
st.subheader("Doğru cevap oranı")
for sutun, (alan, ad) in zip(st.columns(3, gap="large"), ANA.items()):
    ozet = df.groupby("surum")[alan].agg(["sum", "count"]).loc[surumler].reset_index()
    ozet["Oran"] = ozet["sum"] / ozet["count"]
    ozet["Sürüm"] = ozet["surum"].map(SURUM)
    ozet["Doğru"] = ozet["sum"].astype(int).astype(str) + " / " + ozet["count"].astype(str)
    ozet["Yuzde"] = "%" + (ozet["Oran"] * 100).round().astype(int).astype(str)
    taban = alt.Chart(ozet).encode(
        x=alt.X("surum:N", title=None, sort=surumler, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Oran:Q", title=None, scale=alt.Scale(domain=[0, 1]),
                axis=alt.Axis(values=[0, 0.5, 1], labelExpr="'%' + datum.value * 100")),
        tooltip=["Sürüm", "Doğru"],
    )
    cubuk = taban.mark_bar(color=RENK, size=30, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
    yazi = taban.mark_text(dy=-9, fontSize=13, color="gray").encode(text="Yuzde:N")
    sutun.markdown(f"**{ad}**")
    sutun.altair_chart((cubuk + yazi).properties(height=240), width="stretch")

satirlar = []
for s in surumler:
    p = df[df["surum"] == s]
    say = lambda alan: f"{int(p[alan].sum())} / {len(p)}"
    satirlar.append({
        "Sürüm": SURUM[s], "Geçerli JSON": say("json_gecerli"), "Şemaya uygun": say("sema_uygun"),
        **{ad: say(alan) for alan, ad in ANA.items()},
        "Ort. süre (sn)": f"{p['sure_sn'].mean():.1f}".replace(".", ","),
    })
st.dataframe(pd.DataFrame(satirlar), hide_index=True, width="stretch")
st.caption(f"{sayi} logda tek bir logun etkisi yaklaşık {100 / sayi:.0f} puandır. Küçük farklar tesadüf olabilir.")

# ------------------------------------------------------------------ promptlar
st.subheader("Promptlar")
secili = st.selectbox("Sürüm", list(SURUM), format_func=SURUM.get, index=1)
if secili == "v4":
    st.caption("v3 ile aynı prompt. Tek fark, cevabın aşağıdaki şemaya uymasının zorunlu tutulması.")
elif secili == "v5":
    st.caption("İlk prompt arızayı sınıflandırır, ikincisi bu sonucu kullanarak neden, çözüm ve özeti yazar.")
for dosya in PROMPT_DOSYALARI[secili]:
    with st.expander(dosya):
        st.code(prompt_metni(dosya), language="json" if dosya.endswith(".json") else "markdown", wrap_lines=True)

# ------------------------------------------------------------------ aynı log, farklı cevaplar
st.subheader("Aynı loga verilen cevaplar")
kayitlar = loglar(kume)
kimlik = st.selectbox("Log", list(kayitlar), format_func=lambda i: f"{i} · {KATEGORI[kayitlar[i]['beklenen']['kategori']]}")
kayit = kayitlar[kimlik]
st.code("\n".join(kayit["log"]), language=None, wrap_lines=True)
b = kayit["beklenen"]
st.markdown(f"**Doğru cevap:** {KATEGORI[b['kategori']]}, {CIDDIYET[b['ciddiyet']][0].lower()} ciddiyet, "
            f"bileşen: {('`' + b['bilesen'] + '`') if b['bilesen'] else 'yok'}")

cevaplar = df[df["id"] == kimlik].set_index("surum")
satirlar = []
for s in surumler:
    if s not in cevaplar.index:
        continue
    c, r = cevaplar.loc[s], cevaplar.loc[s, "sonuc"]
    isaret = lambda alan, deger: f"{'✓' if c[alan] else '✗'} {deger}"
    satirlar.append({
        "Sürüm": SURUM[s],
        "Kategori": isaret("kategori_dogru", KATEGORI.get(r.get("kategori"), r.get("kategori"))),
        "Ciddiyet": isaret("ciddiyet_dogru", CIDDIYET.get(r.get("ciddiyet"), (r.get("ciddiyet"),))[0]),
        "Bileşen": isaret("bilesen_dogru", r.get("bilesen") or "yok"),
        "Özet": str(r.get("ozet", "")),
    })
st.table(pd.DataFrame(satirlar).set_index("Sürüm"))
