"""Sunucu Log Analiz Asistanı — Streamlit web uygulaması.

Çalıştırma (proje kök klasöründen):
    streamlit run app/app.py
"""
import streamlit as st

st.set_page_config(page_title="Sunucu Log Analiz Asistanı", page_icon=":material/troubleshoot:", layout="wide")

sayfalar = st.navigation([
    st.Page("sayfalar/analiz.py", title="Log Analizi", icon=":material/troubleshoot:", default=True),
    st.Page("sayfalar/karsilastirma.py", title="Prompt Karşılaştırma", icon=":material/leaderboard:"),
])

with st.sidebar:
    st.markdown("### Hakkında")
    st.caption(
        "Sunucu loglarını inceleyip arıza kaydı ve teknik bilgisi olmayanlar için Türkçe özet "
        "hazırlayan yapay zeka destekli uygulama."
    )
    st.caption(
        "**Model:** Qwen 3.5 (4B), Ollama ile bu bilgisayarda çalışır  \n"
        "**Gizlilik:** Log internete gönderilmez, hassas bilgiler modele verilmeden önce gizlenir"
    )

sayfalar.run()
