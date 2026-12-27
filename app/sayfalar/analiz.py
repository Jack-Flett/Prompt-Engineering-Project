"""Log Analizi sayfası: log girişi, maskeleme, arıza kaydı ve özet."""
import json
import urllib.error

import streamlit as st

from yardimci import CIDDIYET, GIZLENEN, KATEGORI, SURUM, ornek_loglar
from src.analiz import MODEL, analiz_et
from src.sema import silme_oneriyor

EN_UZUN = 10_000  # karakter; daha uzun loglar modelin 8192 token'lık penceresine sığmayabilir

st.title("Sunucu Log Analizi")
st.write("Logu yapıştırın. Uygulama sorunu başlatan arızayı bulur, çözüm önerir ve durumu sade bir dille özetler.")

ornekler = ornek_loglar()


def ornek_yukle():
    if st.session_state.ornek:
        st.session_state.log = ornekler[st.session_state.ornek]


st.selectbox("Hazır örnek", list(ornekler), index=None, placeholder="İsterseniz bir örnek seçin",
             key="ornek", on_change=ornek_yukle)
log = st.text_area("Log", key="log", height=240, placeholder="2026-12-28 14:02:45 ERROR [db-pool] Timeout ...")
st.caption(f"{len(log):,} / {EN_UZUN:,} karakter".replace(",", "."))

if st.button("Analiz et", type="primary", icon=":material/search:"):
    st.session_state.pop("cikti", None)
    if not log.strip():
        st.warning("Önce bir log yapıştırın veya hazır örneklerden birini seçin.")
    elif len(log) > EN_UZUN:
        st.warning("Log çok uzun. Yalnızca sorunun yaşandığı zamana ait satırları yapıştırın.")
    else:
        try:
            with st.spinner("Log inceleniyor. Bu işlem genellikle 15-30 saniye sürer."):
                st.session_state.cikti = {**analiz_et(log), "log": log}
        except urllib.error.HTTPError as hata:
            st.error(f"Model çalıştırılamadı (hata {hata.code}). Terminalde `ollama pull {MODEL}` komutunu çalıştırın.")
        except TimeoutError:
            st.error("Model zamanında cevap vermedi. Daha kısa bir logla yeniden deneyin.")
        except urllib.error.URLError:
            st.error("Ollama'ya bağlanılamadı. Terminalde `ollama serve` komutunu çalıştırıp yeniden deneyin.")

cikti = st.session_state.get("cikti")
if cikti:
    if cikti["log"] != log:
        st.info("Aşağıdaki sonuç önceki loga ait. Yeni log için yeniden analiz edin.")
    sonuc = cikti["sonuc"]
    if cikti["sorunlar"]:
        st.error("Model geçerli bir cevap üretemedi. Yeniden deneyin.")
        with st.expander("Ayrıntı"):
            st.write(cikti["sorunlar"])
        st.stop()

    st.divider()
    sol, sag = st.columns([3, 2], gap="large")

    with sol:
        st.subheader("Arıza kaydı")
        etiket, renk, simge = CIDDIYET[sonuc["ciddiyet"]]
        a, b, c = st.columns(3)
        a.caption("Kategori")
        a.markdown(f"**{KATEGORI[sonuc['kategori']]}**")
        b.caption("Ciddiyet")
        b.badge(etiket, icon=simge, color=renk)
        c.caption("Bileşen")
        if sonuc["bilesen"]:
            c.code(sonuc["bilesen"], language=None)
        else:
            c.markdown("Belirlenemedi" if sonuc["kategori"] != "sorun_yok" else "Yok")

        st.markdown("**Kanıt**")
        st.code(sonuc["kanit"], language=None, wrap_lines=True)
        st.markdown("**Olası neden**")
        st.write(sonuc["olasi_neden"])
        st.markdown("**Önerilen adımlar**")
        st.markdown("\n".join(f"{i}. {adim}" for i, adim in enumerate(sonuc["cozum"], 1)))
        if silme_oneriyor(sonuc):
            st.error("Bu öneri veri silmeyi içeriyor. Yedek almadan ve bir uzmana danışmadan uygulamayın.",
                     icon=":material/delete_forever:")

    with sag:
        st.subheader("Sade özet")
        st.info(sonuc["ozet"])
        st.warning("Bu sonuç yapay zeka tarafından üretildi ve hatalı olabilir. Bir işlem yapmadan önce "
                   "yetkili bir kişiye kontrol ettirin.", icon=":material/person_check:")
        st.download_button(
            "Kaydı indir (JSON)", json.dumps(sonuc, ensure_ascii=False, indent=2),
            file_name="ariza_kaydi.json", mime="application/json", icon=":material/download:",
        )
        st.caption(f"{SURUM[cikti['surum']]} · {len(cikti['cagrilar'])} model çağrısı · "
                   + f"{cikti['sure_sn']:.0f} saniye")

    if cikti["gizlenen"]:
        ozet = ", ".join(f"{sayi} {GIZLENEN[tur]}" for tur, sayi in cikti["gizlenen"].items())
        baslik = f"Modele gönderilen log (gizlenen: {ozet})"
    else:
        baslik = "Modele gönderilen log (gizlenecek bilgi bulunmadı)"
    with st.expander(baslik, expanded=bool(cikti["gizlenen"])):
        st.code(cikti["maskeli_log"], language=None, wrap_lines=True)
