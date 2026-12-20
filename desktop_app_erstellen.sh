#!/bin/zsh
# Baut "Volatilität.app" auf dem Desktop. Ein Doppelklick darauf startet die Menüleisten-App.
#
# Starten im Terminal:   ./desktop_app_erstellen.sh
# (Neu ausführen, wenn du den Projektordner verschiebst oder das Icon änderst.)
#
# Aufbau einer Mac-App (ist eigentlich nur ein Ordner):
#   Volatilität.app/Contents/Info.plist            -> Beschreibung der App
#   Volatilität.app/Contents/MacOS/Volatilitaet    -> wird beim Doppelklick ausgeführt
#   Volatilität.app/Contents/Resources/*.icns      -> das Icon
#   Volatilität.app/Contents/Resources/menuleiste.plist -> Start-Auftrag für macOS

PROJEKT="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Desktop/Volatilität.app"

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
cp "$PROJEKT/icon/Volatilitaet.icns" "$APP/Contents/Resources/"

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

# Start-Auftrag für macOS ("launchd"): diese Python-Datei starten.
# Warum so umständlich? macOS 26 blendet Menüleisten-Symbole aus (Höhe 0), wenn
# Python direkt aus einer selbstgebauten App gestartet wird. Startet macOS den
# Prozess selbst, ist das Symbol sichtbar.
cat > "$APP/Contents/Resources/menuleiste.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>              <string>local.volatilitaet.menuleiste</string>
  <!-- Python direkt mit vollem Pfad starten. Kein WorkingDirectory und kein
       Protokoll im Projektordner: launchd darf nicht auf den Schreibtisch zugreifen. -->
  <key>ProgramArguments</key>
  <array>
    <string>$PROJEKT/.venv/bin/python</string>
    <string>$PROJEKT/menuleiste.py</string>
  </array>
  <!-- Fehlermeldungen (hilft bei der Fehlersuche, auch in der App "Konsole" sichtbar) -->
  <key>StandardOutPath</key>    <string>$HOME/Library/Logs/Volatilitaet.log</string>
  <key>StandardErrorPath</key>  <string>$HOME/Library/Logs/Volatilitaet.log</string>
  <key>RunAtLoad</key>          <true/>
  <key>KeepAlive</key>          <false/>
  <key>ProcessType</key>        <string>Interactive</string>
</dict>
</plist>
EOF

# Das Startskript der App. 'EOF' in Anführungszeichen: nichts wird ersetzt,
# der Text landet genau so in der Datei.
cat > "$APP/Contents/MacOS/Volatilitaet" <<'EOF'
#!/bin/zsh
LABEL="gui/$(id -u)/local.volatilitaet.menuleiste"
# Läuft der Auftrag schon? Dann nicht neu übergeben ("bootout" würde die laufende App beenden).
# Eine aus dem Terminal gestartete Kopie erkennt menuleiste.py selbst (Sperrdatei).
if launchctl print "$LABEL" 2>/dev/null | grep -q $'^\tstate = running'; then
  osascript -e 'display notification "Läuft bereits – schau oben rechts in der Menüleiste." with title "Volatilität"'
  exit 0
fi
# Alten (beendeten) Auftrag entfernen und neu an macOS übergeben -> startet die App
AUFTRAG="$(dirname "$0")/../Resources/menuleiste.plist"
launchctl bootout "$LABEL" 2>/dev/null
launchctl bootstrap "gui/$(id -u)" "$AUFTRAG"
EOF
chmod +x "$APP/Contents/MacOS/Volatilitaet"

touch "$APP"   # Finder soll das neue Icon sofort anzeigen
echo "Fertig: $APP"
