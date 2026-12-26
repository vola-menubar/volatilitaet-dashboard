# Volatilität Dashboard

**English** · [Deutsch](#deutsch)

A small macOS menu bar app that shows the volatility indices **VIX**, **VVIX** and **VDAX-New**, with a traffic-light rating (🟢 🟡 🟠 🔴).

```
🟡VIX 17.4  🟠VVIX 110.0  🟢VDAX 15.9
```

## Features

- Values right in the menu bar, no Dock icon
- Change versus the previous day (absolute and in %)
- Traffic-light levels per index
- Updates every 5 minutes, or on demand ("Refresh now")
- Backup data source if the main source fails
- German or English, depending on your Mac's language
- Optional: browser dashboard (Streamlit, German only)

## Requirements

- macOS (tested on macOS 26)
- Python 3

## Installation

```bash
git clone <repository-url>
cd "Volatilität Dashboard"
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Usage

- **Menu bar app:** double-click `Menüleiste starten.command`, or run `.venv/bin/python menuleiste.py`
- **Desktop app:** run `./desktop_app_erstellen.sh` once. It creates `Volatilität.app` on your desktop (or use `./desktop_app_erstellen.sh /Applications`). The app no longer needs the project folder and can be moved.
- **Browser dashboard:** double-click `Dashboard starten.command`, or run `.venv/bin/streamlit run app.py`

To quit, click the values in the menu bar and choose "Quit".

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

## Funktionen

- Werte direkt in der Menüleiste, kein Symbol im Dock
- Veränderung zum Vortag (absolut und in %)
- Ampel-Stufen pro Index
- Aktualisierung alle 5 Minuten oder auf Klick („Jetzt aktualisieren“)
- Ersatzquelle, falls die Hauptquelle ausfällt
- Deutsch oder Englisch, je nach Sprache des Macs
- Optional: Dashboard im Browser (Streamlit)

## Voraussetzungen

- macOS (getestet mit macOS 26)
- Python 3

## Installation

```bash
git clone <repository-url>
cd "Volatilität Dashboard"
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Benutzung

- **Menüleisten-App:** Doppelklick auf `Menüleiste starten.command` oder `.venv/bin/python menuleiste.py`
- **Schreibtisch-App:** einmal `./desktop_app_erstellen.sh` ausführen. Das legt `Volatilität.app` auf dem Schreibtisch an (oder `./desktop_app_erstellen.sh /Applications` für den Ordner Programme). Die App braucht den Projektordner danach nicht mehr und lässt sich verschieben.
- **Dashboard im Browser:** Doppelklick auf `Dashboard starten.command` oder `.venv/bin/streamlit run app.py`

Beenden: in der Menüleiste auf die Werte klicken → „Beenden“.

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
