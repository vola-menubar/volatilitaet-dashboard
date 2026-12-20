"""Volatilität Dashboard als Streamlit-App.

Starten im Terminal:
    .venv/bin/streamlit run app.py
"""

from datetime import datetime

import streamlit as st

from ampel import INDIZES, ampel
from datenquellen import hole_wert

AKTUALISIEREN_ALLE = 60  # Sekunden

st.set_page_config(page_title="Volatilität Dashboard", page_icon="📈", layout="wide")


# Ergebnisse 60 Sekunden zwischenspeichern ("Cache"),
# damit die Datenquellen nicht bei jedem Klick neu abgefragt werden.
@st.cache_data(ttl=AKTUALISIEREN_ALLE)
def lade(index):
    return hole_wert(index)


st.title("📈 Volatilität Dashboard")
st.caption("VIX · VVIX · VDAX-New – aktualisiert sich automatisch jede Minute")


# Ein "Fragment" ist ein Teil der Seite, den Streamlit
# alle 60 Sekunden von selbst neu ausführt.
@st.fragment(run_every=AKTUALISIEREN_ALLE)
def kacheln():
    spalten = st.columns(len(INDIZES))
    for spalte, (name, grenzen) in zip(spalten, INDIZES.items()):
        with spalte, st.container(border=True):
            daten = lade(name)
            if daten is None:
                st.metric(name, "–")
                st.error("Gerade nicht verfügbar")
                continue

            aenderung = daten["wert"] - daten["vortag"]
            prozent = aenderung / daten["vortag"] * 100
            # delta_color="inverse": steigende Volatilität = rot (schlecht)
            st.metric(
                label=f"{name} – {grenzen['beschreibung']}",
                value=f"{daten['wert']:.2f}",
                delta=f"{aenderung:+.2f} ({prozent:+.2f} %)",
                delta_color="inverse",
            )
            st.markdown(f"**{ampel(daten['wert'], grenzen['stufen'])}**")
            stand = daten["zeit"].astimezone().strftime("%d.%m.%Y %H:%M")
            st.caption(f"Stand: {stand} · Quelle: {daten['quelle']}")

    st.caption(f"Zuletzt geprüft: {datetime.now().strftime('%H:%M:%S')}")


kacheln()

if st.button("🔄 Jetzt aktualisieren"):
    st.cache_data.clear()
    st.rerun()

with st.expander("ℹ️ Was bedeuten die Werte?"):
    st.markdown(
        """
- **VIX** – erwartete Schwankung des S&P 500 in den nächsten 30 Tagen („Angst-Index“).
  🟢 unter 15 · 🟡 15–30 · 🔴 ab 30
- **VVIX** – wie stark der VIX selbst schwankt.
  🟢 unter 80 · 🟡 80–102 · 🟠 102–120 · 🔴 ab 120
- **VDAX-New** – das deutsche Gegenstück zum VIX, bezogen auf den DAX 40.
  🟢 unter 15 · 🟡 15–30 · 🔴 ab 30

Kurse können bis zu 15 Minuten verzögert sein. Außerhalb der Handelszeiten
wird der letzte Stand angezeigt. Nur zur Information · keine Anlageberatung.
"""
    )
