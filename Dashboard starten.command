#!/bin/zsh
# Per Doppelklick starten: öffnet das Volatilität Dashboard im Browser.
# Zum Beenden dieses Terminal-Fenster schließen (oder ctrl+C drücken).
cd "$(dirname "$0")"
(sleep 3 && open "http://localhost:8501") &
.venv/bin/streamlit run app.py --server.port 8501
