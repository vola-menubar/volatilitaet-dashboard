# Volatilität Dashboard

**English** · [Deutsch](#deutsch)

A small macOS menu bar app that shows the volatility indices **VIX**, **VVIX** and **VDAX-New**, with a traffic-light rating (🟢 🟡 🟠 🔴).

<img src="bilder/menuleiste.png" width="342" alt="Menu bar app with the values for VIX, VVIX and VDAX-New (German version)">

## Features

- Values right in the menu bar, no Dock icon
- Change versus the previous day (absolute and in %)
- Traffic-light levels per index
- Updates every 2 minutes, or on demand ("Refresh now")
- Prices older than 20 minutes are marked with ⏳ and their age
- Backup method for VIX and VVIX if the main request fails (only when run with Python, not in the standalone app)
- German or English, depending on your Mac's language
- Optional: browser dashboard (Streamlit, German only)

## Requirements

- macOS (tested on macOS 26)
- Python 3 (not needed for the standalone app)

## Download

**[Download the app (ZIP)](https://github.com/vola-menubar/volatilitaet-dashboard/releases/latest)**: choose the file `Volatilitaet-1.0.zip` under "Assets". Python is not needed. Then follow [First launch of the downloaded app](#first-launch-of-the-downloaded-app).

## Installation from source

```bash
git clone https://github.com/vola-menubar/volatilitaet-dashboard.git
cd volatilitaet-dashboard
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Usage

- **Menu bar app:** double-click `Menüleiste starten.command`, or run `.venv/bin/python menuleiste.py`
- **Standalone app:** run `./app_bauen.sh`. It builds `dist/Volatilitaet.app` with py2app (Python included). `./app_bauen.sh /Applications` also copies it to your Applications folder.
- **Browser dashboard:** double-click `Dashboard starten.command`, or run `.venv/bin/streamlit run app.py`

To quit, click the values in the menu bar and choose "Quit".

## First launch of the downloaded app

The standalone app is **not notarized by Apple** (that requires a paid developer account). macOS therefore blocks it the first time. You only need to allow it once:

1. Unzip the file and move `Volatilitaet.app` to your Applications folder.
2. Double-click the app. macOS shows a warning. Close it, but **do not** move the app to the Trash.
3. Open **System Settings → Privacy & Security** and scroll down to **Security**.
4. Click **Open Anyway** next to the message about the app. The button is only available for about an hour after step 2.
5. Confirm and enter your Mac password.

The values then appear at the top right of the menu bar. There is no window and no Dock icon.

Only do this if you downloaded the app from this project's page. If you would rather not, you can read the source code and build the app yourself (see "Usage"). More information: [Apple Support](https://support.apple.com/en-gb/guide/mac-help/mh40616/mac)

## Data sources

- VIX, VVIX: Yahoo Finance
- VDAX-New: onvista

These are unofficial interfaces and may change or stop working at any time.

- This project is **not affiliated** with Yahoo, onvista, Cboe or Deutsche Börse.
- The app has no server of its own: each user's Mac fetches the data directly. The app does not redistribute any data.
- The data belongs to its providers. Use it for **personal, non-commercial purposes only** and follow the terms of use of Yahoo and onvista.
- VIX® and VVIX® are trademarks of Cboe Exchange, Inc. VDAX-NEW® is a trademark of Deutsche Börse AG.

## Disclaimer

Prices are delayed (approx. 15 minutes). This app is **not investment advice**. No guarantee for correctness or availability of the data.

## License

[MIT](LICENSE)

---

<a id="deutsch"></a>

# Volatilität Dashboard (Deutsch)

Eine kleine Menüleisten-App für macOS. Sie zeigt die Volatilitätsindizes **VIX**, **VVIX** und **VDAX-New** mit einer Ampel-Bewertung (🟢 🟡 🟠 🔴).

<img src="bilder/menuleiste.png" width="342" alt="Menüleisten-App mit den Werten für VIX, VVIX und VDAX-New">

## Funktionen

- Werte direkt in der Menüleiste, kein Symbol im Dock
- Veränderung zum Vortag (absolut und in %)
- Ampel-Stufen pro Index
- Aktualisierung alle 2 Minuten oder auf Klick („Jetzt aktualisieren“)
- Kurse, die älter als 20 Minuten sind, werden mit ⏳ und ihrem Alter gekennzeichnet
- Ersatzweg für VIX und VVIX, falls der normale Abruf ausfällt (nur beim Start mit Python, nicht in der eigenständigen App)
- Deutsch oder Englisch, je nach Sprache des Macs
- Optional: Dashboard im Browser (Streamlit)

## Voraussetzungen

- macOS (getestet mit macOS 26)
- Python 3 (für die eigenständige App nicht nötig)

## Download

**[App herunterladen (ZIP)](https://github.com/vola-menubar/volatilitaet-dashboard/releases/latest)**: unter „Assets“ die Datei `Volatilitaet-1.0.zip` wählen. Python ist nicht nötig. Danach weiter mit [Erster Start der heruntergeladenen App](#erster-start-der-heruntergeladenen-app).

## Installation aus dem Quellcode

```bash
git clone https://github.com/vola-menubar/volatilitaet-dashboard.git
cd volatilitaet-dashboard
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Benutzung

- **Menüleisten-App:** Doppelklick auf `Menüleiste starten.command` oder `.venv/bin/python menuleiste.py`
- **Eigenständige App:** `./app_bauen.sh` ausführen. Das baut `dist/Volatilitaet.app` mit py2app (Python ist enthalten). `./app_bauen.sh /Applications` kopiert sie zusätzlich in den Ordner Programme.
- **Dashboard im Browser:** Doppelklick auf `Dashboard starten.command` oder `.venv/bin/streamlit run app.py`

Beenden: in der Menüleiste auf die Werte klicken → „Beenden“.

## Erster Start der heruntergeladenen App

Die eigenständige App ist **nicht von Apple notarisiert** (dafür ist ein kostenpflichtiges Entwicklerkonto nötig). macOS blockiert sie deshalb beim ersten Mal. Du musst sie nur einmal erlauben:

1. ZIP-Datei entpacken und `Volatilitaet.app` in den Ordner „Programme“ ziehen.
2. App doppelklicken. macOS zeigt eine Warnung. Schließe sie, aber lege die App **nicht** in den Papierkorb.
3. **Systemeinstellungen → Datenschutz & Sicherheit** öffnen und nach unten zu **Sicherheit** scrollen.
4. Neben dem Hinweis zur App auf **Dennoch öffnen** klicken. Die Taste ist nur etwa eine Stunde nach Schritt 2 verfügbar.
5. Bestätigen und das Mac-Passwort eingeben.

Danach erscheinen die Werte oben rechts in der Menüleiste. Es gibt kein Fenster und kein Symbol im Dock.

Mach das nur, wenn du die App von der Seite dieses Projekts geladen hast. Wenn du das nicht möchtest, kannst du den Quellcode ansehen und die App selbst bauen (siehe „Benutzung“). Mehr dazu: [Apple Support](https://support.apple.com/de-de/guide/mac-help/mh40616/mac)

## Datenquellen

- VIX, VVIX: Yahoo Finance
- VDAX-New: onvista

Das sind inoffizielle Schnittstellen. Sie können sich jederzeit ändern oder ausfallen.

- Dieses Projekt ist **nicht verbunden** mit Yahoo, onvista, Cboe oder der Deutschen Börse.
- Die App hat keinen eigenen Server: Jeder Mac ruft die Daten selbst ab. Die App gibt keine Daten weiter.
- Die Daten gehören ihren Anbietern. Nutze sie **nur privat und nicht kommerziell** und beachte die Nutzungsbedingungen von Yahoo und onvista.
- VIX® und VVIX® sind Marken der Cboe Exchange, Inc. VDAX-NEW® ist eine Marke der Deutschen Börse AG.

## Hinweis

Die Kurse sind verzögert (ca. 15 Minuten). Diese App ist **keine Anlageberatung**. Keine Gewähr für Richtigkeit oder Verfügbarkeit der Daten.

## Lizenz

[MIT](LICENSE)
