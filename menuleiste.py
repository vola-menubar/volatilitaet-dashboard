"""Volatilität Dashboard als Mac-Menüleisten-App.

Starten im Terminal:
    .venv/bin/python menuleiste.py
"""

import fcntl
import logging
import os
import stat
import subprocess
import sys
import threading
from datetime import datetime, timezone

import rumps
from AppKit import NSApplication, NSApplicationActivationPolicyAccessory

from ampel import INDIZES, ampel
from datenquellen import hole_wert
from texte import stufe_uebersetzen, t

AKTUALISIEREN_ALLE = 120  # Sekunden
ALT_AB_MINUTEN = 20  # ältere Kurse werden mit ⏳ gekennzeichnet
KURZNAMEN = {"VIX": "VIX", "VVIX": "VVIX", "VDAX-New": "VDAX"}


# Sperrdatei für den Doppelstart-Schutz (in ~/Library: dort darf jede App schreiben)
SPERR_ORDNER = os.path.expanduser("~/Library/Application Support/Volatilitaet")


# Logdatei begrenzen: ab dieser Größe werden beim Start alte Zeilen gelöscht.
LOG_MAX = 1_000_000      # 1 MB
LOG_BEHALTEN = 200_000   # so viel vom Ende (neueste Zeilen) bleibt stehen


def log_kuerzen():
    """Kürzt die Logdatei beim Start, wenn sie zu groß ist.

    Das Startskript leitet die Ausgabe (stderr) in die Logdatei um. Deshalb
    kürzen wir genau die Datei, in die stderr gerade schreibt – egal ob
    ~/Library/Logs/Volatilitaet.log oder menuleiste.log.
    """
    try:
        fd = sys.stderr.fileno()
        info = os.fstat(fd)
        # Nur echte Dateien kürzen (nicht das Terminal-Fenster), und nur,
        # wenn angehängt wird (O_APPEND) – sonst entstünden Lücken in der Datei.
        if not stat.S_ISREG(info.st_mode) or not fcntl.fcntl(fd, fcntl.F_GETFL) & os.O_APPEND:
            return
        if info.st_size <= LOG_MAX:
            return
        # stderr ist nur zum Schreiben offen -> Pfad holen und zum Lesen öffnen
        pfad = fcntl.fcntl(fd, fcntl.F_GETPATH, bytes(1024)).rstrip(b"\0")
        with open(pfad, "rb") as datei:
            datei.seek(info.st_size - LOG_BEHALTEN)
            ende = datei.read()
        ende = ende[ende.find(b"\n") + 1:]  # angeschnittene erste Zeile weglassen
        os.ftruncate(fd, 0)
        os.write(fd, b"--- Log gekuerzt, aeltere Eintraege geloescht ---\n" + ende)
    except Exception as fehler:
        print(f"Log kürzen fehlgeschlagen: {fehler!r}", file=sys.stderr)


LOG_DATEI = os.path.expanduser("~/Library/Logs/Volatilitaet.log")


def log_umleiten():
    """Leitet in der fertigen App (py2app) alle Ausgaben in die Logdatei um.

    Beim Start über ein Skript erledigt das Skript die Umleitung. Die py2app-App
    startet ohne Skript, deshalb übernimmt das hier Python selbst.
    """
    if getattr(sys, "frozen", None) != "macosx_app":  # nur in der py2app-App
        return
    os.makedirs(os.path.dirname(LOG_DATEI), exist_ok=True)
    # O_APPEND: immer ans Ende schreiben (so erwartet es auch log_kuerzen)
    fd = os.open(LOG_DATEI, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    sys.stdout.flush()
    sys.stderr.flush()
    os.dup2(fd, 1)  # 1 = Standardausgabe (stdout)
    os.dup2(fd, 2)  # 2 = Fehlerausgabe (stderr)
    os.close(fd)


def nur_einmal_starten():
    """Beendet das Programm, falls schon eine andere Kopie läuft.

    Die erste Kopie sperrt eine Datei ("flock"). Eine zweite bekommt die Sperre
    nicht und beendet sich. Endet die erste Kopie (auch bei Absturz), gibt macOS
    die Sperre automatisch frei.
    """
    os.makedirs(SPERR_ORDNER, exist_ok=True)
    datei = open(os.path.join(SPERR_ORDNER, "menuleiste.lock"), "w")
    try:
        fcntl.flock(datei, fcntl.LOCK_EX | fcntl.LOCK_NB)  # NB = nicht warten
    except BlockingIOError:
        logging.info("Läuft bereits, zweite Kopie beendet sich")
        subprocess.run(["osascript", "-e",
            f'display notification "{t("laeuft_bereits")}" with title "{t("mitteilung_titel")}"'])
        sys.exit(0)
    return datei  # Datei muss offen bleiben, solange die App läuft


def alter_text(zeit, jetzt=None):
    """Gibt z. B. "⏳ 3 Std. alt" zurück, oder "" bei einem frischen Kurs."""
    jetzt = jetzt or datetime.now(timezone.utc)
    minuten = int((jetzt - zeit).total_seconds() // 60)
    if minuten <= ALT_AB_MINUTEN:
        return ""
    if minuten < 60:
        return t("alt_minuten", n=minuten)
    if minuten < 48 * 60:
        return t("alt_stunden", n=minuten // 60)
    return t("alt_tage", n=minuten // (24 * 60))


def nichts_tun(_):
    """Klick auf eine Info-Zeile: nichts passiert (sonst wäre die Zeile grau)."""


class VolatilitaetApp(rumps.App):
    def __init__(self):
        super().__init__("Volatilität", title="Vola …", quit_button=t("beenden"))

        # Pro Index zwei Menüzeilen: Wert und Stand/Quelle
        self.zeilen = {}
        for name in INDIZES:
            wert_zeile = rumps.MenuItem(t("laden", name=name), callback=nichts_tun)
            info_zeile = rumps.MenuItem("", callback=nichts_tun)
            self.zeilen[name] = (wert_zeile, info_zeile)
            self.menu.add(wert_zeile)
            self.menu.add(info_zeile)
            self.menu.add(rumps.separator)
        self.menu.add(rumps.MenuItem(t("aktualisieren"), callback=self.aktualisieren))
        # Hinweis ganz unten. Ohne callback erscheint die Zeile grau (nur zur Info).
        self.menu.add(rumps.separator)
        self.menu.add(rumps.MenuItem(t("hinweis")))

        # Neue Daten werden hier abgelegt, sobald der Hintergrund-Abruf fertig ist.
        self.neue_daten = None
        # Sperre ("Lock"): verhindert, dass zwei Abrufe gleichzeitig laufen.
        # Sie ist belegt vom Start des Abrufs, bis anzeigen() die Daten übernommen hat.
        self.abruf_sperre = threading.Lock()

        # Timer 1: holt sofort und danach alle 2 Minuten neue Werte.
        # (Ein rumps.Timer löst direkt beim Start das erste Mal aus.)
        rumps.Timer(self.aktualisieren, AKTUALISIEREN_ALLE).start()
        # Timer 2: schaut jede Sekunde, ob neue Daten da sind, und zeigt sie an.
        rumps.Timer(self.anzeigen, 1).start()

    def aktualisieren(self, _=None):
        # Sperre belegen. Klappt das nicht, läuft schon ein Abruf -> nichts tun.
        if not self.abruf_sperre.acquire(blocking=False):
            logging.info("Abruf läuft schon, kein zweiter gestartet")
            return
        # Der Abruf dauert ein paar Sekunden. Damit das Menü in der Zeit
        # nicht einfriert, läuft er in einem eigenen "Thread" (Hintergrund-Aufgabe).
        threading.Thread(target=self.abrufen, daemon=True).start()

    def abrufen(self):
        try:
            self.neue_daten = {name: hole_wert(name) for name in INDIZES}
        except Exception:
            # Unerwarteter Fehler: Sperre freigeben, sonst gäbe es nie wieder einen Abruf.
            logging.exception("Abruf fehlgeschlagen")
            self.abruf_sperre.release()

    def anzeigen(self, _):
        # Die Anzeige darf nur der Haupt-Thread ändern – deshalb passiert das hier.
        if self.neue_daten is None:
            return
        daten_alle, self.neue_daten = self.neue_daten, None
        # Daten übernommen -> Sperre freigeben, der nächste Abruf darf starten.
        self.abruf_sperre.release()

        titel_teile = []
        for name, daten in daten_alle.items():
            wert_zeile, info_zeile = self.zeilen[name]
            kurz = KURZNAMEN.get(name, name)
            if daten is None:
                titel_teile.append(f"⚪️{kurz} –")
                wert_zeile.title = t("nicht_verfuegbar", name=name)
                info_zeile.title = t("alle_ausgefallen")
                continue

            # Jeder Index einzeln abgesichert: Ein Fehler hier blockiert
            # nicht mehr die anderen Indizes und den Titel in der Menüleiste.
            try:
                stufe = stufe_uebersetzen(ampel(daten["wert"], INDIZES[name]["stufen"]))
                punkt = stufe.split()[0]  # nur das farbige Symbol, z. B. "🟡"
                aenderung = daten["wert"] - daten["vortag"]
                prozent = aenderung / daten["vortag"] * 100
                stand = daten["zeit"].astimezone().strftime(t("datumsformat"))
                alter = alter_text(daten["zeit"])
            except Exception as fehler:
                print(f"Anzeigefehler bei {name}: {fehler!r}")
                titel_teile.append(f"⚪️{kurz} –")
                wert_zeile.title = t("fehlerhaft", name=name)
                info_zeile.title = t("quelle", quelle=daten.get("quelle", "?"))
                continue

            titel_teile.append(f"{punkt}{kurz} {daten['wert']:.1f}{'⏳' if alter else ''}")
            wert_zeile.title = (
                f"{name}: {daten['wert']:.2f}  ({aenderung:+.2f} / {prozent:+.2f} %)  {stufe}"
            )
            info_zeile.title = t("stand", stand=stand, quelle=daten["quelle"])
            if alter:
                info_zeile.title += f" · {alter}"

        self.title = "  ".join(titel_teile)


if __name__ == "__main__":
    log_umleiten()
    log_kuerzen()
    # Log-Meldungen mit Datum und Uhrzeit ausgeben (landen in der Logdatei).
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    sperre = nur_einmal_starten()
    # Kein Symbol im Dock anzeigen – die App lebt nur in der Menüleiste.
    NSApplication.sharedApplication().setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    VolatilitaetApp().run()
