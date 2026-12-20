# Audit: Menüleisten-App (Volatilität Dashboard)

Stand: 19.12.2026 · Geprüft: `menuleiste.py`, `ampel.py`, `datenquellen.py`, `Menüleiste starten.command`, `desktop_app_erstellen.sh`, `requirements.txt`, `~/Desktop/Volatilität.app`
Vorgehen: drei getrennte Reviews (Frontend, Backend, gelieferte Werte) von je einem Subagenten. Code wurde nur gelesen, nichts geändert.
Funde, die mehrere Reviewer gemeldet haben, sind zusammengefasst (Spalte „Gemeldet von“).

## Übersicht

| Nr. | Titel | Schweregrad | Bereich(e) |
|---|---|---|---|
| 1 | Ungültige Werte (None/NaN/0) werden nicht abgefangen → Anzeige hängt halb aktualisiert | ✅ Behoben (war Hoch) | Frontend, Backend, Werte |
| 2 | `ampel()` gibt bei NaN `None` zurück | ✅ Behoben (war Mittel) | Frontend, Werte |
| 3 | Abruf-Threads überlappen, alte Daten können neue überschreiben (Intervall auf 5 min verlängert) | Mittel → Niedrig | Frontend, Backend |
| 4 | Abhängigkeiten nicht gepinnt (Supply-Chain) | ✅ Behoben (war Mittel) | Backend |
| 5 | Fehler werden stillschweigend verschluckt, kein Gesamt-Timeout für yfinance | Niedrig | Backend, Werte |
| 6 | Race Condition bei der Übergabe von `neue_daten` | Niedrig | Frontend |
| 7 | ~~Veraltete Werte (Wochenende, hängender Abruf) nicht gekennzeichnet~~ | Akzeptiert | Frontend, Werte |
| 8 | Fallback nutzt `chartPreviousClose`, Bedeutung hängt vom Chart-Zeitraum ab | Niedrig | Werte |
| 9 | Doppelstart-Schutz per `pgrep` ungenau, mit Zeitfenster | Niedrig | Backend |
| 10 | `launchctl bootstrap`: Fehler werden nicht gemeldet | Niedrig | Backend |
| 11 | Projektpfad ohne XML-Escaping in der plist | Niedrig | Backend |
| 12 | Shell-Skripte brechen bei Fehlern nicht ab | Niedrig | Backend |
| 13 | `KURZNAMEN` muss von Hand zu `INDIZES` passen | ✅ Behoben (war Niedrig) | Frontend |
| 14 | Zeitstempel von onvista ohne Zeitzonen-Prüfung | Hinweis | Backend, Werte |
| 15 | Ampelfarbe und gerundete Zahl passen an der Grenze nicht zusammen | Hinweis | Frontend, Werte |
| 16 | Kurse sind verzögert („DLY“) | Hinweis (unsicher) | Werte |
| 17 | Logdateien wachsen unbegrenzt | Hinweis | Backend |
| 18 | Gefälschter Browser-User-Agent, inoffizielle APIs | Hinweis | Backend |
| 19 | Keine Rückmeldung bei „Jetzt aktualisieren“ | Hinweis | Frontend |
| 20 | Langer Titel kann in der Menüleiste ausgeblendet werden | Hinweis | Frontend |

---

## Details

### 1. Ungültige Werte werden nicht abgefangen → Anzeige hängt halb aktualisiert (Hoch)
- **Behoben (19.12.2026):** `pruefe_zahl()` in `datenquellen.py` lehnt None/NaN/0/Text ab, dann wird die nächste Quelle probiert. Auch `zeit` wird geprüft. In `menuleiste.py` ist jeder Index einzeln mit `try/except` abgesichert (Anzeige „fehlerhafte Daten“, Fehler wird ins Log geschrieben). Getestet mit kaputten Werten und einem echten Abruf.
- **Ort:** `datenquellen.py:20, 29, 38, 57–65`; `menuleiste.py:59–82` (v. a. 72–74)
- **Problem:** `hole_wert` wertet eine Quelle schon als Erfolg, wenn keine Exception kommt. Liefert die API `null` oder 0, werden `None` bzw. 0 übernommen, und die Ersatzquelle wird **nicht** probiert. In `anzeigen` gibt es kein `try/except`. Außerdem wird `self.neue_daten = None` schon gesetzt, bevor die Werte verarbeitet sind (Zeile 59).
- **Fehlerszenario:** `vortag = None` führt zu `TypeError` (Z. 72), `vortag = 0` zu `ZeroDivisionError` (Z. 73), `wert = NaN` zu `AttributeError` (siehe Fund 2). `rumps.Timer` fängt die Exception ab, die App läuft also weiter. Aber die Indizes nach dem fehlerhaften und der Titel in der Menüleiste (Z. 82) werden nicht aktualisiert. Die Leiste zeigt dann ohne Warnung alte Werte, und das bei jedem Abruf erneut.
- **Behebung:**
  - In `hole_wert` vor dem `return` prüfen: `wert` und `vortag` sind Zahlen, `math.isfinite(...)` gilt und sie sind `> 0`. Außerdem muss `zeit` ein `datetime` sein. Sonst `raise ValueError`, damit die nächste Quelle drankommt.
  - In `anzeigen` jeden Index einzeln in `try/except` setzen. Im Fehlerfall ⚪️ und „nicht verfügbar“ anzeigen.

### 2. `ampel()` gibt bei NaN `None` zurück (Mittel)
- **Behoben (19.12.2026):** `ampel()` gibt am Ende `"⚪️ Unbekannt"` zurück.
- **Ort:** `ampel.py:27–30`, Folgefehler `menuleiste.py:71`
- **Problem:** Nach der Schleife fehlt ein `return`. `NaN < inf` ist `False`, deshalb greift keine Stufe. Danach wirft `stufe.split()` einen `AttributeError`.
- **Behebung:** Nach der Schleife `return "⚪️ Unbekannt"` ergänzen. Optional mit `assert` prüfen, dass die Grenzen aufsteigend sortiert sind.

### 3. Abruf-Threads überlappen (Mittel)
- **Ort:** `menuleiste.py:43, 47–53`
- **Problem:** Jeder 60-s-Tick und jeder Klick startet einen neuen Thread, ohne Sperre. Ein Abruf kann länger als 60 s dauern: yfinance macht mehrere Anfragen mit je 30 s Timeout, danach kommt noch der Fallback mit 10 s, und das nacheinander für drei Indizes.
- **Fehlerszenario:** Thread A hängt, Thread B liefert frische Werte, danach überschreibt A sie mit älteren. Mehrfaches Klicken erzeugt parallele Abrufe und damit das Risiko für Rate-Limits bei Yahoo.
- **Behebung:** Ein `threading.Lock` mit `acquire(blocking=False)` verwenden. Läuft schon ein Abruf, wird kein neuer gestartet.
- **Entscheidung (19.12.2026):** Das Abrufintervall wird von 60 s auf 300 s (5 min) verlängert: `AKTUALISIEREN_ALLE = 300` in `menuleiste.py:15` (umgesetzt am 19.12.2026). Die Kurse sind ohnehin ca. 15 min verzögert, und es gibt weniger Anfragen an Yahoo. Damit überlappen die Timer-Abrufe praktisch nicht mehr, deshalb ist der Schweregrad jetzt Niedrig. Ein Klick auf „Jetzt aktualisieren“ kann aber weiterhin einen zweiten Abruf starten. Das Lock bleibt als spätere Verbesserung offen.

### 4. Abhängigkeiten nicht gepinnt (Mittel)
- **Behoben (19.12.2026):** Die direkten Abhängigkeiten sind auf die getesteten Versionen gepinnt. Deren Unterabhängigkeiten (z. B. `curl_cffi`, `pandas`) sind weiterhin nicht gepinnt, Hashes gibt es keine.
- **Ort:** `requirements.txt`
- **Problem:** Es gibt keine Versionen und keine Hashes. Ein neuer `pip install` zieht beliebige neue Versionen. yfinance nutzt eine inoffizielle API und ändert oft sein Verhalten. Ein kompromittiertes Release würde ungeprüft mit Benutzerrechten laufen.
- **Behebung:** Getestete Versionen pinnen (`yfinance==1.9.0`, `requests==2.34.2`, `rumps==0.4.0`, am einfachsten per `pip freeze`). Optional mit Hashes absichern (`pip-compile --generate-hashes`).

### 5. Fehler werden verschluckt, kein Gesamt-Timeout (Niedrig)
- **Ort:** `datenquellen.py:63–64`, `18`
- **Problem:** `except Exception: continue` schreibt nichts ins Log. Die Logs sind derzeit 0 Byte groß. Ob ein Netzfehler, ein HTTP-429 oder eine geänderte JSON-Struktur die Ursache ist, lässt sich nicht unterscheiden. yfinance hat intern 30 s pro Anfrage, aber kein Gesamtlimit.
- **Behebung:** Den Fehler mit `print(..., file=sys.stderr)` oder `logging` ausgeben, zusammen mit Quellenname und Index. Optional die Chart-API (mit Timeout) als Hauptquelle verwenden.

### 6. Race Condition bei `neue_daten` (Niedrig)
- **Ort:** `menuleiste.py:57–59`
- **Problem:** Lesen und Zurücksetzen sind zwei getrennte Schritte. Schreibt der Abruf-Thread genau dazwischen, geht ein Update verloren. Das passiert nur bei parallelen Abrufen (Fund 3).
- **Behebung:** `queue.Queue` verwenden (`put` im Thread, `get_nowait` im Timer) oder ein Lock.

### 7. Veraltete Werte nicht gekennzeichnet (Akzeptiert)
- **Entscheidung (19.12.2026):** Ist die Börse geschlossen, sind die Werte vom letzten Handelstag ausdrücklich in Ordnung. Keine Änderung nötig. Ursprünglicher Fund zur Dokumentation:
- **Ort:** `menuleiste.py:52–53, 70–80`
- **Problem:** Am Wochenende, abends oder bei einem hängenden Abruf sieht der Titel in der Menüleiste aus wie ein aktueller Wert. Nur „Stand …“ im aufgeklappten Menü verrät das Alter. Yahoo liefert `marketState` mit, das Feld wird aber nicht ausgewertet.
- **Behebung:** Ist `zeit` bzw. der letzte erfolgreiche Abruf älter als z. B. 30 Minuten, im Titel ein Zeichen anzeigen (z. B. „⏸“) oder den Punkt grau darstellen.

### 8. `chartPreviousClose` im Fallback (Niedrig)
- **Ort:** `datenquellen.py:29`
- **Problem:** `chartPreviousClose` ist der Schlusskurs vor Beginn des Chart-Zeitraums. Heute ist er nur deshalb gleich dem Vortag, weil Yahoo standardmäßig `range=1d` nimmt.
- **Behebung:** `meta.get("previousClose") or meta["chartPreviousClose"]` verwenden und `range=1d` ausdrücklich in die URL schreiben.

### 9. Doppelstart-Schutz ungenau (Niedrig)
- **Ort:** `Menüleiste starten.command:6`, `desktop_app_erstellen.sh:69`
- **Problem:**
  - Das Muster trifft auch eine `menuleiste.py` aus einem anderen Ordner.
  - Prüfen und Starten passieren nicht in einem Schritt (Zeitfenster bei schnellem Doppelklick).
  - Der Schutz hängt vom Framework-Python ab (großes „P“).
- **Behebung:** Eine Lock-Datei mit `fcntl.flock` direkt in `menuleiste.py`, unabhängig vom Startweg.

### 10. `launchctl bootstrap` ohne Fehlermeldung (Niedrig)
- **Ort:** `desktop_app_erstellen.sh:75–76`
- **Problem:** Wird die App aus dem Finder gestartet, sieht niemand die Ausgabe. Fehlen das venv oder die plist, passiert einfach nichts. Unsicher: Ein `bootstrap` direkt nach `bootout` kann vereinzelt mit „Input/output error“ scheitern.
- **Behebung:** Den Rückgabewert prüfen und im Fehlerfall eine `osascript`-Mitteilung zeigen. Vorher prüfen, ob `.venv/bin/python` und `menuleiste.py` existieren.

### 11. Pfad ohne XML-Escaping in der plist (Niedrig)
- **Ort:** `desktop_app_erstellen.sh:51–56`
- **Problem:** Ein Projektpfad mit `&` oder `<` erzeugt eine ungültige plist. Das ist kein Sicherheitsrisiko, weil der Pfad vom Benutzer selbst kommt.
- **Behebung:** Die plist mit `plutil` bzw. `PlistBuddy` erzeugen oder danach `plutil -lint` ausführen.

### 12. Skripte ohne Fehlerabbruch (Niedrig)
- **Ort:** `desktop_app_erstellen.sh:13–18`, `Menüleiste starten.command:5`
- **Problem:**
  - Das Bau-Skript hat kein `set -e`. Fehlt z. B. das Icon, meldet es trotzdem „Fertig“.
  - In der .command fehlt `|| exit` nach `cd`.
  - `nohup … &` meldet immer Erfolg.
  - `rm -rf "$APP"` löscht ohne Rückfrage eine gleichnamige App. Das ist korrekt gequotet, also unkritisch.
- **Behebung:** `set -e -u -o pipefail` setzen und `cd … || exit 1` schreiben. Nach dem Start mit `pgrep` prüfen, ob der Prozess läuft.

### 13. `KURZNAMEN` nicht mit `INDIZES` verknüpft (Niedrig)
- **Behoben (19.12.2026):** `KURZNAMEN.get(name, name)` wird verwendet.
- **Ort:** `menuleiste.py:16, 65, 76`
- **Problem:** Ein neuer Index in `ampel.py` ohne Kurznamen führt zu einem `KeyError`. Die Folgen sind wie bei Fund 1.
- **Behebung:** `KURZNAMEN.get(name, name)` verwenden oder den Kurznamen direkt in `INDIZES` speichern.

### 14. onvista-Zeitstempel ohne Zeitzonen-Prüfung (Hinweis)
- **Ort:** `datenquellen.py:37`, `menuleiste.py:74`
- **Problem:** Heute kommt `+00:00` mit, das ist korrekt. Fehlt der Offset einmal, liest `astimezone()` die Zeit als Ortszeit, und der Stand ist um 1–2 h falsch.
- **Behebung:** Bei `zeit.tzinfo is None` `zeit.replace(tzinfo=timezone.utc)` setzen.

### 15. Ampelfarbe vs. gerundete Anzeige (Hinweis)
- **Ort:** `menuleiste.py:76, 78`, `ampel.py:29`
- **Problem:** Ein VIX von 14,96 wird als „🟢VIX 15.0“ angezeigt, obwohl 15 schon 🟡 wäre. Die Grenzlogik selbst (`<`, also Grenzwert gehört zur höheren Stufe) ist stimmig. Negative Werte werden nicht geprüft.
- **Behebung:** Die Ampel mit dem gerundeten Wert berechnen oder das Verhalten bewusst akzeptieren.

### 16. Verzögerte Kurse (Hinweis, unsicher)
- **Ort:** `datenquellen.py:32–38`
- **Problem:** onvista liefert `codeQualityPrice: "DLY"`. Das bedeutet wahrscheinlich etwa 15 Minuten Verzögerung, bei Yahoo ist es ähnlich.
- **Behebung:** In der Anzeige oder Doku erwähnen.

### 17. Logdateien wachsen unbegrenzt (Hinweis)
- **Ort:** `Menüleiste starten.command:10`, `desktop_app_erstellen.sh:55–56`
- **Behebung:** `RotatingFileHandler` verwenden oder das Log beim Start kürzen. Wird wichtig, sobald Fund 5 umgesetzt ist.

### 18. Gefälschter User-Agent / inoffizielle APIs (Hinweis)
- **Ort:** `datenquellen.py:12, 24, 33`
- **Problem:** Kein Sicherheitsproblem: Alle Abrufe laufen über HTTPS mit Zertifikatsprüfung. Die Quellen können aber jederzeit blockiert werden, und der Abruf verstößt eventuell gegen die Nutzungsbedingungen.
- **Behebung:** Bewusst akzeptieren und das Abrufintervall nicht verkürzen.

### 19. Keine Rückmeldung beim Aktualisieren (Hinweis)
- **Ort:** `menuleiste.py:36, 47`
- **Behebung:** Während des Abrufs den Menütitel auf „Aktualisiere …“ setzen. Der Klick-Callback läuft im Haupt-Thread, das ist also sicher.

### 20. Langer Menüleisten-Titel (Hinweis)
- **Ort:** `menuleiste.py:82`
- **Problem:** Der Titel hat etwa 35 Zeichen mit Emojis. Bei vollen Menüleisten oder einer Notch blendet macOS solche Einträge aus. Auf diesem Rechner nicht geprüft.
- **Behebung:** Eine optionale Kompaktanzeige (nur Punkte und Werte).

---

## Gelieferte Werte: Live-Abfrage (19.12.2026, Samstag, Märkte geschlossen)

| Quelle | Wert | Vortag | Zeit (UTC) |
|---|---|---|---|
| ^VIX yfinance | 17.39 | 20.38 | 18.12. 21:15:01 |
| ^VIX Yahoo direkt | 17.39 | 20.38 | 18.12. 21:15:01 |
| ^VVIX yfinance | 87.58 | 99.89 | 18.12. 21:15:01 |
| ^VVIX Yahoo direkt | 87.58 | 99.89 | 18.12. 21:15:01 |
| VDAX-New onvista | 15.929 | 18.0473 | 18.12. 16:30:00 |

- Hauptquelle und Ersatzquelle liefern dieselben Werte.
- Die onvista-Daten stimmen in sich: Die Differenz entspricht dem Feld `performance`, die Prozentzahl −11,74 % dem Feld `performancePct`.
- Die Zeitstempel sind plausibel (Börsenschluss New York bzw. Frankfurt). Sekunden und Millisekunden werden nicht verwechselt.
- Alle Typen sind `float` bzw. `datetime` mit Zeitzone.

## Ohne Befund geprüft
- **Sicherheit:** keine Shell- oder `osascript`-Injection, weil keine externen Daten an die Shell gehen. Externe Werte landen nur als formatierte Zahlen in der UI.
- Pfade mit Leerzeichen und Umlauten sind in beiden Skripten korrekt gequotet. Die Rechte im Bundle sind in Ordnung (plist 644, Skript 755).
- **HTTPS:** überall, mit Zertifikatsprüfung. `requests` hat einen Timeout von 10 s, yfinance intern 30 s.
- **Thread-Trennung:** UI-Änderungen laufen nur im Haupt-Thread. Daemon-Threads blockieren das Beenden nicht.
- `rumps.App(name, …)` und `quit_button` sind korrekt verwendet.
- Die Ampel-Stufen sind lückenlos (enden mit `inf`). Die Grenzwerte hat der Benutzer festgelegt.

## Empfohlene Reihenfolge
1. ~~Funde **1 + 2** zusammen beheben~~ (erledigt): Werte in `hole_wert` prüfen, `try/except` pro Index, Standardwert in `ampel`. Damit ist der einzige schwere Fehler weg.
2. Fund **3**: ~~Intervall auf 5 Minuten setzen~~ (erledigt). Später das Lock gegen parallele Abrufe einbauen (behebt auch Fund 6).
3. Fund **4**: Versionen pinnen.
4. Fund **5**: Fehler loggen.
5. Den Rest nach Bedarf.
