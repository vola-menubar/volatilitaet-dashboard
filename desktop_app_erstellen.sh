#!/bin/zsh
# Baut "Volatilität.app". Ein Doppelklick darauf startet die Menüleisten-App.
#
# Starten im Terminal:
#   ./desktop_app_erstellen.sh                 -> App auf dem Schreibtisch
#   ./desktop_app_erstellen.sh /Applications   -> App im Ordner "Programme"
# Neu ausführen, wenn du den Code oder das Icon änderst.
#
# Die fertige App braucht den Projektordner nicht mehr und darf verschoben werden:
#   - Code und Icon werden in die App kopiert.
#   - Python und die Bibliotheken liegen in ~/Library/Application Support/Volatilitaet/venv
#   - Die App sucht beim Start selbst, wo sie liegt (keine festen Pfade).
#
# Aufbau einer Mac-App (ist eigentlich nur ein Ordner):
#   Volatilität.app/Contents/Info.plist            -> Beschreibung der App
#   Volatilität.app/Contents/MacOS/Volatilitaet    -> wird beim Doppelklick ausgeführt
#   Volatilität.app/Contents/Resources/*.icns      -> das Icon
#   Volatilität.app/Contents/Resources/*.py        -> der Code

set -e   # bei einem Fehler sofort abbrechen

PROJEKT="$(cd "$(dirname "$0")" && pwd)"
ZIEL="${1:-$HOME/Desktop}"
APP="$ZIEL/Volatilität.app"
DATEN="$HOME/Library/Application Support/Volatilitaet"

# 1. Eigene Python-Umgebung für die App (nur die Bibliotheken der Menüleisten-App,
#    in den Versionen aus requirements.txt)
mkdir -p "$DATEN"
if [[ ! -x "$DATEN/venv/bin/python" ]]; then
  echo "Lege Python-Umgebung an ..."
  python3 -m venv "$DATEN/venv"
fi
"$DATEN/venv/bin/pip" install -q --disable-pip-version-check \
  $(grep -oE '^(yfinance|requests|rumps)==[^ ]+' "$PROJEKT/requirements.txt")

# 2. App-Ordner anlegen, Icon und Code hineinkopieren
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$PROJEKT/icon/Volatilitaet.icns" "$APP/Contents/Resources/"
cp "$PROJEKT"/{menuleiste,datenquellen,ampel,texte}.py "$APP/Contents/Resources/"

cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key>            <string>Volatilität</string>
  <key>CFBundleIdentifier</key>      <string>local.volatilitaet.menuleiste</string>
  <key>CFBundleExecutable</key>      <string>Volatilitaet</string>
  <key>CFBundleIconFile</key>        <string>Volatilitaet</string>
  <key>CFBundlePackageType</key>     <string>APPL</string>
  <key>CFBundleShortVersionString</key> <string>1.0</string>
  <!-- LSUIElement: kein Symbol im Dock, nur in der Menüleiste -->
  <key>LSUIElement</key>             <true/>
</dict>
</plist>
EOF

# 3. Das Startskript der App. 'EOF' in Anführungszeichen: nichts wird jetzt ersetzt,
#    der Text landet genau so in der Datei. Die Pfade ermittelt das Skript erst beim Start.
cat > "$APP/Contents/MacOS/Volatilitaet" <<'EOF'
#!/bin/zsh
LABEL="gui/$(id -u)/local.volatilitaet.menuleiste"
DATEN="$HOME/Library/Application Support/Volatilitaet"
CODE="${0:A:h:h}/Resources"   # zsh: :A = voller Pfad dieses Skripts, :h = Ordner darüber
PYTHON="$DATEN/venv/bin/python"

melden() { osascript -e "display notification \"$1\" with title \"Volatilität\""; }

# Läuft der Auftrag schon? Dann nicht neu übergeben ("bootout" würde die laufende App beenden).
# Eine aus dem Terminal gestartete Kopie erkennt menuleiste.py selbst (Sperrdatei).
if launchctl print "$LABEL" 2>/dev/null | grep -q $'^\tstate = running'; then
  melden "Läuft bereits – schau oben rechts in der Menüleiste."
  exit 0
fi
if [[ ! -x "$PYTHON" ]]; then
  melden "Python-Umgebung fehlt. Bitte desktop_app_erstellen.sh neu ausführen."
  exit 1
fi

# Sonderzeichen für die XML-Datei umwandeln (falls ein Ordnername & < > enthält)
xml() { local s="${1//&/&amp;}"; s="${s//</&lt;}"; print -r -- "${s//>/&gt;}"; }

# Start-Auftrag für macOS ("launchd") mit den aktuellen Pfaden schreiben.
# Warum so umständlich? macOS 26 blendet Menüleisten-Symbole aus (Höhe 0), wenn
# Python direkt aus einer selbstgebauten App gestartet wird. Startet macOS den
# Prozess selbst, ist das Symbol sichtbar.
AUFTRAG="$DATEN/menuleiste.plist"
cat > "$AUFTRAG" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>              <string>local.volatilitaet.menuleiste</string>
  <!-- Python mit vollem Pfad starten. Kein WorkingDirectory: launchd darf nicht auf den Schreibtisch zugreifen. -->
  <key>ProgramArguments</key>
  <array>
    <string>$(xml "$PYTHON")</string>
    <string>$(xml "$CODE/menuleiste.py")</string>
  </array>
  <!-- Keine __pycache__-Ordner in die App schreiben -->
  <key>EnvironmentVariables</key>
  <dict><key>PYTHONDONTWRITEBYTECODE</key> <string>1</string></dict>
  <!-- Fehlermeldungen (auch in der App "Konsole" sichtbar) -->
  <key>StandardOutPath</key>    <string>$(xml "$HOME/Library/Logs/Volatilitaet.log")</string>
  <key>StandardErrorPath</key>  <string>$(xml "$HOME/Library/Logs/Volatilitaet.log")</string>
  <key>RunAtLoad</key>          <true/>
  <key>KeepAlive</key>          <false/>
  <key>ProcessType</key>        <string>Interactive</string>
</dict>
</plist>
PLIST

# Alten (beendeten) Auftrag entfernen und neu an macOS übergeben -> startet die App
launchctl bootout "$LABEL" 2>/dev/null
launchctl bootstrap "gui/$(id -u)" "$AUFTRAG"
EOF
chmod +x "$APP/Contents/MacOS/Volatilitaet"

touch "$APP"   # Finder soll das neue Icon sofort anzeigen
echo "Fertig: $APP"
