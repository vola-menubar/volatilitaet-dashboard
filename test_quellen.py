"""Test-Skript: Probiert für jeden Index mehrere Datenquellen aus.

Starten im Terminal:
    .venv/bin/python test_quellen.py
"""

import requests
import yfinance as yf

# Manche Seiten antworten nur, wenn die Anfrage wie ein Browser aussieht.
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605.1.15"}


# ---------- Quelle 1: yfinance (Bibliothek für Yahoo Finance) ----------
def hole_yfinance(ticker):
    info = yf.Ticker(ticker).info
    return info["regularMarketPrice"], info["regularMarketPreviousClose"]


# ---------- Quelle 2: Yahoo direkt (ohne Bibliothek) ----------
def hole_yahoo_direkt(ticker):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    antwort = requests.get(url, headers=HEADERS, timeout=10)
    antwort.raise_for_status()  # Fehler auslösen, falls die Seite nicht "OK" sagt
    meta = antwort.json()["chart"]["result"][0]["meta"]
    return meta["regularMarketPrice"], meta["chartPreviousClose"]


# ---------- Quelle 3: onvista (über die ISIN, eine weltweite Wertpapier-Nummer) ----------
def hole_onvista(isin):
    url = f"https://api.onvista.de/api/v1/indices/ISIN:{isin}/snapshot"
    antwort = requests.get(url, headers=HEADERS, timeout=10)
    antwort.raise_for_status()
    kurs = antwort.json()["quote"]
    return kurs["last"], kurs["previousLast"]


# Welche Quellen sollen pro Index getestet werden?
# Jeder Eintrag: (Name der Quelle, Funktion, Parameter)
TESTS = {
    "VIX": [
        ("yfinance", hole_yfinance, "^VIX"),
        ("Yahoo direkt", hole_yahoo_direkt, "^VIX"),
    ],
    "VVIX": [
        ("yfinance", hole_yfinance, "^VVIX"),
        ("Yahoo direkt", hole_yahoo_direkt, "^VVIX"),
    ],
    "VDAX-New": [
        ("onvista", hole_onvista, "DE000A0DMX99"),
        ("Yahoo direkt", hole_yahoo_direkt, "^VDAX-NEW"),
    ],
}


def main():
    for index, quellen in TESTS.items():
        print(f"\n=== {index} ===")
        for name, funktion, parameter in quellen:
            try:
                aktuell, vortag = funktion(parameter)
                aenderung = (aktuell - vortag) / vortag * 100
                print(f"  ✅ {name:13} {aktuell:8.2f}  (Vortag {vortag:.2f}, {aenderung:+.2f} %)")
            except Exception as fehler:
                print(f"  ❌ {name:13} Fehler: {type(fehler).__name__}")


if __name__ == "__main__":
    main()
