# Roadmap: Volatilität Dashboard

**Ziel:** Die Menüleisten-App später veröffentlichen, damit andere Mac-Nutzer sie installieren können.
Grundlage: `CLAUDE.md` (Projektüberblick), `Audit.md` (Code-Review vom 19.12.2026), Wunsch des Benutzers.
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
- [x] **Hinweis „Keine Anlageberatung, Kurse verzögert“** in der App (Audit 16) · klein · `menuleiste.py`
- [x] **Mehrsprachig** (Deutsch + Englisch, je nach Mac-Sprache; sonst Englisch): alle Texte in eine eigene Datei · mittel · `menuleiste.py`, `ampel.py`
- [ ] **Echte App bauen** mit `py2app`, so dass andere kein Python installieren müssen · groß
  - [x] Versuch 26.12.2026: `setup.py` angelegt. Test-App startet per Doppelklick, Menüleisten-Symbol **sichtbar** (ohne launchd-Umweg). Größe ca. 190 MB
  - [ ] Bau-Skript (eigene Bau-Umgebung, `python setup.py py2app`), `desktop_app_erstellen.sh` ablösen
  - [ ] Doppelstart-Mitteilung, Log (`~/Library/Logs`) und Sprache in der py2app-App prüfen
  - [ ] Optional kleiner machen (yfinance zieht pandas/numpy mit; evtl. nur Yahoo-Chart-API direkt nutzen)
- [x] Keine festen Pfade mehr: Code in der App, Python-Umgebung in `~/Library/Application Support`, App verschiebbar, Log nach `~/Library/Logs` · mittel · `desktop_app_erstellen.sh`
- [x] ~~Ampel-Grenzwerte in der App einstellbar machen~~ · Entscheidung 26.12.2026: nicht umsetzen, feste Werte aus `ampel.py` bleiben (App einfach halten)
- [x] Logdatei begrenzen (Audit 17) · klein
- [x] Projekt in **Git** verwalten (Versionsgeschichte, Änderungen rückgängig machen) · klein
- [x] `README.md` (was die App kann, Installation) und eine **Lizenz** wählen (z. B. MIT) · klein

## Veröffentlichen
- [ ] Apple-Entwicklerkonto (ca. 99 €/Jahr), App **signieren und notarisieren**. Ohne das blockiert macOS die App bei anderen Nutzern · groß
- [ ] Veröffentlichen, z. B. als Download auf GitHub · mittel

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
