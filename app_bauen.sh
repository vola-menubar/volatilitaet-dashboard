#!/bin/zsh
# Baut die eigenständige Mac-App mit py2app (Python ist in der App enthalten).
#
# Starten im Terminal:
#   ./app_bauen.sh                 -> dist/Volatilitaet.app im Projektordner
#   ./app_bauen.sh /Applications   -> zusätzlich in den Ordner "Programme" kopieren
#
# Beim ersten Mal wird eine eigene Bau-Umgebung (.venv-bau) angelegt, das dauert etwas.

set -e   # bei einem Fehler sofort abbrechen

cd "$(dirname "$0")"
BAU=".venv-bau"

# 1. Bau-Umgebung: py2app und nur die Bibliotheken der Menüleisten-App
#    (Versionen aus requirements.txt, damit die App genau so läuft wie getestet)
if [[ ! -x "$BAU/bin/python" ]]; then
  echo "Lege Bau-Umgebung an ..."
  python3 -m venv "$BAU"
fi
"$BAU/bin/pip" install -q --disable-pip-version-check py2app==0.28.10 \
  $(grep -oE '^(requests|rumps)==[^ ]+' requirements.txt)

# 2. Alte Ergebnisse löschen und App bauen (die vielen Meldungen landen in build/bau.log)
rm -rf build dist
mkdir -p build
echo "Baue App ... (dauert etwa eine Minute)"
if ! "$BAU/bin/python" setup.py py2app > build/bau.log 2>&1; then
  tail -20 build/bau.log
  echo "Fehler beim Bauen, Details in build/bau.log"
  exit 1
fi
APP="dist/Volatilitaet.app"

# Private Angaben entfernen: py2app schreibt Ordnerpfade (mit dem Mac-Benutzernamen) in die App.
find "$APP" -type d -name __pycache__ -prune -exec rm -rf {} +
plutil -replace PythonInfoDict.PythonExecutable -string "python3" "$APP/Contents/Info.plist"
codesign --force --sign - "$APP" 2>> build/bau.log   # nach der Änderung neu signieren
if grep -rqaF "$HOME" "$APP"; then
  echo "Fehler: In der App steht noch dein Benutzerordner ($HOME)"
  exit 1
fi
codesign -v "$APP"   # Signatur prüfen (bricht bei Fehler ab)
echo "Fertig: $PWD/$APP ($(du -sh "$APP" | cut -f1))"

# 3. Optional in einen Zielordner kopieren
if [[ -n "$1" ]]; then
  rm -rf "$1/Volatilitaet.app"
  cp -R "$APP" "$1/"
  # macOS bitten, die App neu einzulesen, sonst zeigt der Finder evtl. ein leeres Icon
  touch "$1/Volatilitaet.app"
  /System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$1/Volatilitaet.app"
  echo "Kopiert nach: $1/Volatilitaet.app"
fi
