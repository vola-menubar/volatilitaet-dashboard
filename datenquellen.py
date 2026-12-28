"""Holt die aktuellen Werte von VIX, VVIX und VDAX-New.

Für jeden Index gibt es eine Liste von Quellen. Sie werden der Reihe nach
probiert, bis eine funktioniert (Ersatzquelle = "Fallback").
"""

import importlib.util
import logging
import math
from datetime import datetime, timezone

import requests

# Logger für diese Datei: Meldungen landen im Log der App.
log = logging.getLogger(__name__)

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605.1.15"}


# Jede Funktion gibt zurück: (aktueller Wert, Vortageswert, Zeitpunkt des Kurses)

def hole_yfinance(ticker):
    # Erst hier laden: In der Menüleisten-App ist yfinance nicht enthalten (spart ca. 140 MB).
    import yfinance as yf
    info = yf.Ticker(ticker).info
    zeit = datetime.fromtimestamp(info["regularMarketTime"], tz=timezone.utc)
    return info["regularMarketPrice"], info["regularMarketPreviousClose"], zeit


def hole_yahoo_direkt(ticker):
    # range=1d ausdrücklich: Zeitraum "1 Tag", damit der Vortageswert stimmt.
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=1d"
    antwort = requests.get(url, headers=HEADERS, timeout=10)
    antwort.raise_for_status()
    meta = antwort.json()["chart"]["result"][0]["meta"]
    zeit = datetime.fromtimestamp(meta["regularMarketTime"], tz=timezone.utc)
    # previousClose = Schlusskurs vom Vortag; chartPreviousClose nur als Ersatz.
    vortag = meta.get("previousClose") or meta["chartPreviousClose"]
    return meta["regularMarketPrice"], vortag, zeit


def hole_onvista(isin):
    url = f"https://api.onvista.de/api/v1/indices/ISIN:{isin}/snapshot"
    antwort = requests.get(url, headers=HEADERS, timeout=10)
    antwort.raise_for_status()
    kurs = antwort.json()["quote"]
    zeit = datetime.fromisoformat(kurs["datetimeLast"])
    # Fehlt die Zeitzone, wäre die Uhrzeit um 1–2 Stunden falsch -> als UTC lesen.
    if zeit.tzinfo is None:
        zeit = zeit.replace(tzinfo=timezone.utc)
    return kurs["last"], kurs["previousLast"], zeit


# Reihenfolge = Priorität: die erste Quelle wird zuerst probiert.
QUELLEN = {
    "VIX": [
        ("Yahoo (direkt)", hole_yahoo_direkt, "^VIX"),
    ],
    "VVIX": [
        ("Yahoo (direkt)", hole_yahoo_direkt, "^VVIX"),
    ],
    "VDAX-New": [
        ("onvista", hole_onvista, "DE000A0DMX99"),
    ],
}

# yfinance nur als Ersatzquelle nutzen, wenn es installiert ist (z. B. im Browser-Dashboard).
if importlib.util.find_spec("yfinance"):
    QUELLEN["VIX"].append(("Yahoo (yfinance)", hole_yfinance, "^VIX"))
    QUELLEN["VVIX"].append(("Yahoo (yfinance)", hole_yfinance, "^VVIX"))


def pruefe_zahl(zahl):
    """Löst einen Fehler aus, wenn zahl keine brauchbare positive Zahl ist."""
    if not isinstance(zahl, (int, float)) or not math.isfinite(zahl) or zahl <= 0:
        raise ValueError(f"Ungültiger Wert: {zahl!r}")


def hole_wert(index):
    """Probiert alle Quellen eines Index. Gibt ein Dictionary zurück oder None."""
    for name, funktion, parameter in QUELLEN[index]:
        try:
            wert, vortag, zeit = funktion(parameter)
            # Kaputte Werte (None, NaN, 0) -> Fehler -> nächste Quelle probieren.
            pruefe_zahl(wert)
            pruefe_zahl(vortag)
            if not isinstance(zeit, datetime):
                raise ValueError(f"Ungültige Zeit: {zeit!r}")
            return {"wert": wert, "vortag": vortag, "zeit": zeit, "quelle": name}
        except Exception as fehler:
            # Fehler ins Log schreiben, dann nächste Quelle probieren.
            log.warning("%s: Quelle %s fehlgeschlagen: %r", index, name, fehler)
            continue
    log.error("%s: keine Quelle hat funktioniert", index)
    return None
