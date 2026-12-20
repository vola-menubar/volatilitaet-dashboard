#!/bin/zsh
# Per Doppelklick starten: zeigt VIX, VVIX und VDAX-New in der Menüleiste.
# Die App läuft im Hintergrund weiter – dieses Fenster kann geschlossen werden.
# Beenden: in der Menüleiste auf die Werte klicken → "Beenden".
cd "$(dirname "$0")"
# Läuft die App schon, merkt menuleiste.py das selbst, zeigt eine Mitteilung und beendet sich.
nohup .venv/bin/python menuleiste.py >> menuleiste.log 2>&1 &
echo "Menüleisten-App gestartet. Du kannst dieses Fenster jetzt schließen."
echo "(Lief sie schon, erscheint stattdessen die Mitteilung „Läuft bereits“.)"
