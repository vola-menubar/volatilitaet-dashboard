# Roadmap: Volatilität Dashboard

**Ziel:** Die Menüleisten-App später veröffentlichen, damit andere Mac-Nutzer sie installieren können.
Grundlage: `CLAUDE.md` (Projektüberblick), `Audit.md` (Code-Review vom 19.12.2026).
Aufwand: **klein** = wenige Zeilen · **mittel** = eine Sitzung · **groß** = mehrere Sitzungen oder Kosten.

## Erledigt
- [x] Code-Review mit Audit (`Audit.md`)
- [x] Kaputte Werte werden abgefangen, Ersatzquelle springt ein (Audit 1, 2, 13)
- [x] Abruf alle 5 Minuten statt jede Minute (Audit 3)
- [x] Paket-Versionen festgelegt (Audit 4)
- [x] Werte mit Google Finance verglichen: stimmen

## Als Nächstes: App stabil machen
- [x] Fehler ins Log schreiben, damit man Ausfälle versteht (Audit 5) · klein · `datenquellen.py`
- [x] Nur ein Abruf gleichzeitig, mit Lock (Audit 3, 6) · klein · `menuleiste.py`
- [x] Doppelstart-Schutz in der App selbst statt per `pgrep` (Audit 9) · klein · `menuleiste.py`
- [x] Ersatzquelle Yahoo: `previousClose` statt `chartPreviousClose` (Audit 8) · klein · `datenquellen.py`
- [x] Zeitzone bei onvista absichern (Audit 14) · klein · `datenquellen.py`

## Später: Vorbereitung zur Veröffentlichung
- [x] **Nutzungsbedingungen klären:** Yahoo und onvista sind inoffizielle Schnittstellen. Ergebnis in `Nutzungsbedingungen.md`: Quellen behalten, Hinweis im README (Audit 18) · mittel
- [ ] Optional: offizielle Datenquelle mit eigenem API-Schlüssel pro Nutzer (vorher prüfen, ob VVIX und VDAX-New verfügbar sind, siehe `Nutzungsbedingungen.md`) · mittel
- [ ] **Datenquellen neu ordnen** (Brainstorming 28.12.2026) · mittel · `datenquellen.py`
  - Anforderung: laufende Kurse, möglichst höchstens ca. 15 Min. verzögert. Reine Schlusskurse reichen nicht, daher keine Cboe-Tagesdatei
  - Plan: VIX/VVIX über Yahoo direkt, VDAX-New über onvista. `yfinance` kann entfallen (siehe „kleiner machen“)
  - Beide Quellen sind 15 Min. verzögert (gemessen 28.12.2026), mit Abruf alle 5 Min. also bis zu ca. 20 Min. alt
  - [x] Abruf alle 2 Min., Kurse damit höchstens ca. 17 Min. alt (28.12.2026)
  - [x] Kurse älter als 20 Min. mit ⏳ und Alter kennzeichnen, auch außerhalb der Handelszeit (28.12.2026)
  - [ ] VDAX-New: im Portal developer.deutsche-boerse.com nach Produkt, Preis und Bedingungen suchen
  - [x] CNBC geprüft (28.12.2026): technisch gut (VIX fast live), aber **nicht verwenden**, siehe `Nutzungsbedingungen.md`
  - [x] ~~Broker-Schnittstelle (z. B. IBKR) als Quelle~~ · Entscheidung 28.12.2026: nicht umsetzen, weil das Broker-Programm dafür immer laufen müsste
  - Nicht geeignet (Test 28.12.2026): Google Finance (kein Kurs abrufbar), verzögerte Cboe-Kurse (403), onvista für VIX/VVIX (Suche ohne Treffer)
- [x] **Hinweis „Keine Anlageberatung, Kurse verzögert“** in der App (Audit 16) · klein · `menuleiste.py`
- [x] **Mehrsprachig** (Deutsch + Englisch, je nach Mac-Sprache; sonst Englisch): alle Texte in eine eigene Datei · mittel · `menuleiste.py`, `ampel.py`
- [ ] **Echte App bauen** mit `py2app`, so dass andere kein Python installieren müssen · groß
  - [x] Versuch 26.12.2026: `setup.py` angelegt. Test-App startet per Doppelklick, Menüleisten-Symbol **sichtbar** (ohne launchd-Umweg). Größe ca. 190 MB
  - [x] Bau-Skript `app_bauen.sh` (eigene Bau-Umgebung `.venv-bau`, Ergebnis `dist/Volatilitaet.app`)
  - [x] Log: py2app-App leitet selbst nach `~/Library/Logs/Volatilitaet.log` um (`log_umleiten()`). Doppelstart-Schutz greift
  - [x] ~~Mitteilung bei erneutem Doppelklick~~ · Entscheidung: so lassen (es startet keine zweite Kopie)
  - [x] Englische Texte in der py2app-App geprüft (26.12.2026)
  - [x] Alte App und `desktop_app_erstellen.sh` entfernt, `~/Desktop/Volatilitaet.app` ist jetzt die py2app-App
  - [x] Kleiner gemacht (28.12.2026, jetzt 52 MB): `yfinance` (zieht pandas/numpy mit) nur aus der Menüleisten-App entfernen, im Browser-Dashboard behalten · klein
    - Geprüft am 28.12.2026 mit Probe-Bau: 194 MB → 52 MB, als ZIP 65 MB → 20 MB. Werte beider Yahoo-Wege waren gleich. Probe-App wurde gebaut, aber nicht gestartet
    - Nachteil: für VIX/VVIX nur noch ein Abrufweg (beide fragen aber Yahoo ab)
    - Schritt 1: `datenquellen.py`: `yfinance` nur nutzen, wenn installiert, sonst Yahoo direkt
    - Schritt 2: `setup.py`: `yfinance` aus `packages`, dafür `yfinance`, `pandas`, `numpy`, `curl_cffi`, `lxml` in `excludes`; `app_bauen.sh`: `yfinance` nicht mehr installieren
    - Schritt 3: neu bauen, App starten und testen, `CLAUDE.md` und `ROADMAP.md` anpassen
- [x] Keine festen Pfade mehr: Code in der App, Python-Umgebung in `~/Library/Application Support`, App verschiebbar, Log nach `~/Library/Logs` · mittel (inzwischen durch py2app ersetzt)
- [x] ~~Ampel-Grenzwerte in der App einstellbar machen~~ · Entscheidung 26.12.2026: nicht umsetzen, feste Werte aus `ampel.py` bleiben (App einfach halten)
- [x] Logdatei begrenzen (Audit 17) · klein
- [x] Projekt in **Git** verwalten (Versionsgeschichte, Änderungen rückgängig machen) · klein
- [x] `README.md` (was die App kann, Installation) und eine **Lizenz** wählen (z. B. MIT) · klein

## Veröffentlichen
Entscheidung 28.12.2026: zuerst **kostenlos auf GitHub, ohne Apple-Konto**. Apple-Konto und Preis später entscheiden.

- [x] README: Anleitung für den ersten Start ohne Notarisierung (Systemeinstellungen → Datenschutz & Sicherheit → App freigeben) · klein
- [x] GitHub-Konto und privates Repository angelegt, Projekt hochgeladen (28.12.2026): `vola-menubar/volatilitaet-dashboard`
- [x] **Kostenlos als Download auf GitHub veröffentlichen** · mittel · erledigt 29.12.2026:
  - [x] 1. README fertig machen: `<repository-url>` durch die echte Adresse ersetzen, Link zum Download ergänzen
  - [x] 2. ZIP erstellen: bereinigte App aus `dist` packen (ca. 20 MB), nicht die Kopie vom Schreibtisch · Ergebnis: `dist/Volatilitaet-1.0.zip` (29.12.2026)
  - [x] 3. Änderungen committen und in VS Code hochladen („Änderungen synchronisieren“)
  - [x] 4. Release `v1.0` auf GitHub anlegen und die ZIP-Datei dort hochladen (29.12.2026)
  - [x] 5. Testen: ZIP von GitHub geladen, erster Start nach Anleitung klappt auf Intel-Mac (29.12.2026)
  - [ ] Noch offen: Test auf einem Mac mit Apple-Chip
  - [x] 6. Entscheiden, ob `CLAUDE.md`, `Audit.md` und `ROADMAP.md` öffentlich sein sollen, dann Repository auf „Public“ stellen · Entscheidung: alle drei bleiben öffentlich, Repository ist „Public“ (29.12.2026)
- [ ] In ein bis zwei Trader-Foren vorstellen und Tester finden (z. B. wertpapier-forum.de, r/options; vorher Regeln zur Eigenwerbung lesen) · klein
- [ ] Optional: einfache Webseite mit Bildern und Download-Link · mittel

Später, nur bei genug Interesse:
- [ ] Apple-Entwicklerkonto (ca. 99 €/Jahr), App **signieren und notarisieren**, damit macOS sie ohne Warnung öffnet · groß
- [ ] Preis (Idee: einmalig 1 € oder 1 $) erst, wenn Datenrechte, Gewerbe/Steuern und Lizenz (MIT erlaubt kostenlose Weitergabe) geklärt sind
  - Mögliche Lösung für die Daten: jeder Nutzer verwendet seinen eigenen Broker-Zugang (Bedingungen prüfen)
- Nicht möglich: Google Play und Amazon Appstore (nur Android). Mac App Store: schwierig (Datenrechte, Sandbox)

## Ideen / vielleicht
- [ ] Mitteilung, wenn ein Index die Ampelstufe wechselt (z. B. VIX über 30)
- [ ] Kompakte Anzeige in der Menüleiste, nur Punkte und Werte (Audit 20)
- [ ] „Aktualisiere …“ anzeigen, während ein Abruf läuft (Audit 19)
- [ ] Automatisch beim Login starten (Einstellung)
- [ ] **Windows-Version** (erst nach der Mac-Veröffentlichung) · groß
  - Infobereich (System Tray) mit `pystray` statt `rumps`: nur Symbol, kein Text; Werte als Ampel-Farbe, Tooltip und Menü
  - Mac-Teile ersetzen: `NSLocale` (Sprache), `fcntl` (Doppelstart), `osascript` (Mitteilung), `launchd` (Start)
  - `datenquellen.py`, `ampel.py` und `app.py` laufen schon heute auch unter Windows
  - Als `.exe` bauen mit PyInstaller, möglichst signieren (sonst SmartScreen-Warnung)
  - Tipp: „Keine festen Pfade mehr“ gleich plattformunabhängig umsetzen
