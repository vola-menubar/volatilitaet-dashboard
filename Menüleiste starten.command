#!/bin/zsh
# Per Doppelklick starten: zeigt VIX, VVIX und VDAX-New in der Menüleiste.
# Die App läuft im Hintergrund weiter – dieses Fenster kann geschlossen werden.
# Beenden: in der Menüleiste auf die Werte klicken → "Beenden".
cd "$(dirname "$0")"
if pgrep -f "/Python .*menuleiste[.]py$" > /dev/null; then
  echo "Die Menüleisten-App läuft bereits – schau oben rechts in der Menüleiste."
  osascript -e 'display notification "Läuft bereits – schau oben rechts in der Menüleiste." with title "Volatilität"'
else
  nohup .venv/bin/python menuleiste.py >> menuleiste.log 2>&1 &
  echo "Menüleisten-App gestartet. Du kannst dieses Fenster jetzt schließen."
fi
