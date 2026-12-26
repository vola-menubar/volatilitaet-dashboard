# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Überblick

Volatilität Dashboard für **VIX**, **VVIX** und **VDAX-New**. Drei Oberflächen:
- **Menüleisten-App** (`menuleiste.py`, Bibliothek `rumps`): Werte in der macOS-Menüleiste, kein Dock-Symbol.
- **Streamlit-App** (`app.py`): Browser-Dashboard.
- `Volatilitaet-Dashboard-2.html`: ältere, statische Link-Sammlung ohne Datenabruf.

Git-Repository (Branch `main`, Platzhalter-Name/-E-Mail nur lokal im Repo gesetzt), keine Unit-Tests.

## Befehle

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt   # Umgebung aufbauen
.venv/bin/streamlit run app.py        # App starten (oder Doppelklick auf "Dashboard starten.command")
.venv/bin/python menuleiste.py        # Menüleisten-App (oder "Menüleiste starten.command", startet per nohup im Hintergrund)
.venv/bin/python test_quellen.py      # alle Datenquellen einzeln testen
.venv/bin/python icon_erstellen.py    # Logo zeichnen -> icon/Volatilitaet.png + .icns (Pillow, iconutil)
./desktop_app_erstellen.sh [Ordner]   # baut Volatilität.app (Standard ~/Desktop, z. B. /Applications)
```

Headless-Test der App: `streamlit.testing.v1.AppTest.from_file("app.py").run()`.

## Architektur

- `datenquellen.py`: `QUELLEN` ordnet jedem Index eine priorisierte Liste `(Name, Funktion, Parameter)` zu; `hole_wert()` probiert sie der Reihe nach (Fallback). Jede Quellfunktion gibt `(wert, vortag, zeit)` zurück.
- `ampel.py`: gemeinsame Ampel-Stufen für beide Apps. Pro Index in `INDIZES` als Liste `(Obergrenze, Bezeichnung)` (Anzahl Stufen je Index frei, Grenzwerte vom Benutzer festgelegt).
- `app.py`: Kacheln in einem `@st.fragment(run_every=60)`, Abruf über `@st.cache_data(ttl=60)`.
- `menuleiste.py`: Abruf läuft in einem Thread (`abrufen`), Anzeige-Updates nur im Haupt-Thread über einen 1-s-`rumps.Timer` (`anzeigen`). Achtung: `rumps.Timer` feuert sofort beim `start()`; `rumps.App(name, title=…)` – erstes Argument ist der Name, nicht der Titel.
- `Volatilität.app` ist ein minimales App-Bundle (Info.plist mit `LSUIElement`), unabhängig vom Projektordner und verschiebbar: Code (`menuleiste.py`, `datenquellen.py`, `ampel.py`, `texte.py`) und Icon liegen in `Contents/Resources`, Python-Umgebung (nur yfinance, requests, rumps) in `~/Library/Application Support/Volatilitaet/venv`. Sein zsh-Startskript ermittelt beim Start den eigenen Ort (`${0:A:h:h}`), schreibt daraus `~/Library/Application Support/Volatilitaet/menuleiste.plist` (mit `PYTHONDONTWRITEBYTECODE=1`) und startet Python **nicht direkt**, sondern übergibt diese plist per `launchctl bootstrap gui/$UID` an launchd (Label `local.volatilitaet.menuleiste`, `KeepAlive` false, nicht im Autostart). Gründe (auf macOS 26 getestet):
  - Direkt aus dem Bundle gestartet, bekommt das `NSStatusItem` die Höhe 0 und ist unsichtbar (Ad-hoc-Signatur hilft nicht). Über Terminal oder launchd gestartet, ist es sichtbar.
  - launchd darf nicht auf `~/Desktop` zugreifen (Ausstiegscode 78 bei `WorkingDirectory` bzw. Logpfad dort, 1 bei `zsh -c cd …`). Deshalb Python mit absoluten Pfaden und Log nach `~/Library/Logs/Volatilitaet.log`.
  - Code in der App auf `~/Desktop` lesen darf launchd (getestet). Start vom Schreibtisch und aus `/Applications` getestet.
  - Nach Änderung am Code oder Icon `desktop_app_erstellen.sh` neu ausführen.
- `setup.py` (py2app, Versuch): baut `dist/Volatilitaet.app` mit eingebautem Python; dort ist das Menüleisten-Symbol auch ohne launchd sichtbar. App-/Programmname ohne „ä“ (sonst scheitert `codesign`), Anzeige per `CFBundleDisplayName`. Python 3.15: `_math_integer` und `cmath` müssen in `includes`.
- `Menüleiste starten.command` startet per `nohup` aus dem Terminal (sichtbar, weil das Terminal als verantwortliche App gilt) und loggt nach `menuleiste.log`.
- Läuft schon eine Instanz, zeigen beide Startwege eine macOS-Mitteilung per `osascript`. Die kommt nur an, wenn Mitteilungen für den Skript-Editor erlaubt sind.
- Doppelstart-Schutz: `nur_einmal_starten()` in `menuleiste.py` sperrt `~/Library/Application Support/Volatilitaet/menuleiste.lock` per `fcntl.flock` (zweite Kopie zeigt Mitteilung und beendet sich). Das App-Startskript prüft zusätzlich per `launchctl print`, ob der Auftrag läuft, weil `bootout` die laufende App beenden würde.
- `log_kuerzen()` in `menuleiste.py`: beim Start wird die Datei, in die stderr schreibt (per `F_GETPATH`), auf die letzten 200 KB gekürzt, wenn sie größer als 1 MB ist. Nur bei regulärer Datei mit `O_APPEND` (launchd und `>>` öffnen so).
- `texte.py`: alle Texte der Menüleisten-App auf Deutsch/Englisch (`t("schluessel", **werte)`). Sprache aus `NSLocale.preferredLanguages()` (de → Deutsch, sonst Englisch), zum Testen erzwingen mit `VOLA_SPRACHE=en`. Ampel-Bezeichnungen bleiben in `ampel.py` deutsch (auch für `app.py`) und werden per `stufe_uebersetzen()` übersetzt. `app.py` ist nur deutsch.
- `test_quellen.py` ist ein eigenständiges Diagnose-Skript (dupliziert bewusst die Quellfunktionen, testet auch nicht funktionierende Quellen).
- `.streamlit/config.toml`: `headless = true` (verhindert E-Mail-Abfrage beim Start; der Browser wird von der `.command`-Datei geöffnet).

## Datenquellen (Stand 12/2026 getestet)

- VIX/VVIX: Yahoo via `yfinance` (`Ticker.info`, nicht das veraltete `fast_info`), Fallback Yahoo-Chart-API direkt.
- VDAX-New: nur onvista-API (`api.onvista.de/api/v1/indices/ISIN:DE000A0DMX99/snapshot`). Yahoo hat keinen VDAX.
- Blockiert/unbrauchbar: CBOE-CDN, Google Finance, Stooq, finanzen.net, ariva.

## Hinweise

- Der Benutzer ist Programmier-Anfänger: Änderungen Schritt für Schritt auf Deutsch erklären.
