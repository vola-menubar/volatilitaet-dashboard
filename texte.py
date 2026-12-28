"""Alle Texte der Menüleisten-App auf Deutsch und Englisch.

Die Sprache richtet sich nach der Sprache des Macs (Systemeinstellungen ->
Allgemein -> Sprache & Region). Deutsch -> deutsche Texte, sonst Englisch.
Zum Testen lässt sich die Sprache erzwingen: VOLA_SPRACHE=en python menuleiste.py
"""

import os

from Foundation import NSLocale

TEXTE = {
    "de": {
        "laden": "{name}: wird geladen …",
        "aktualisieren": "Jetzt aktualisieren",
        "hinweis": "Kurse ca. 15 Min. verzögert · keine Anlageberatung",
        "beenden": "Beenden",
        "nicht_verfuegbar": "{name}: nicht verfügbar",
        "alle_ausgefallen": "   Alle Quellen ausgefallen",
        "fehlerhaft": "{name}: fehlerhafte Daten",
        "quelle": "   Quelle: {quelle}",
        "stand": "   Stand {stand} · {quelle}",
        "datumsformat": "%d.%m. %H:%M",
        "alt_minuten": "⏳ {n} Min. alt",
        "alt_stunden": "⏳ {n} Std. alt",
        "alt_tage": "⏳ {n} Tage alt",
        "mitteilung_titel": "Volatilität",
        "laeuft_bereits": "Läuft bereits – schau oben rechts in der Menüleiste.",
    },
    "en": {
        "laden": "{name}: loading …",
        "aktualisieren": "Refresh now",
        "hinweis": "Prices delayed approx. 15 min · not investment advice",
        "beenden": "Quit",
        "nicht_verfuegbar": "{name}: not available",
        "alle_ausgefallen": "   All sources failed",
        "fehlerhaft": "{name}: invalid data",
        "quelle": "   Source: {quelle}",
        "stand": "   As of {stand} · {quelle}",
        "datumsformat": "%d %b %H:%M",
        "alt_minuten": "⏳ {n} min old",
        "alt_stunden": "⏳ {n} h old",
        "alt_tage": "⏳ {n} days old",
        "mitteilung_titel": "Volatility",
        "laeuft_bereits": "Already running – look at the top right of the menu bar.",
    },
}

# Ampel-Bezeichnungen aus ampel.py (dort deutsch, weil auch app.py sie nutzt)
STUFEN_EN = {
    "Ruhig": "Calm",
    "Normal": "Normal",
    "Angst": "Fear",
    "Niedrig": "Low",
    "Erhöht": "Elevated",
    "Extrem": "Extreme",
    "Unbekannt": "Unknown",
}


def erkenne_sprache():
    """Gibt "de" oder "en" zurück."""
    erzwungen = os.environ.get("VOLA_SPRACHE")
    if erzwungen in TEXTE:
        return erzwungen
    try:
        bevorzugt = NSLocale.preferredLanguages()[0]  # z. B. "de-DE" oder "en-US"
    except Exception:
        return "en"
    return "de" if bevorzugt.startswith("de") else "en"


SPRACHE = erkenne_sprache()


def t(schluessel, **werte):
    """Holt einen Text in der aktuellen Sprache, z. B. t("laden", name="VIX")."""
    return TEXTE[SPRACHE][schluessel].format(**werte)


def stufe_uebersetzen(stufe):
    """Übersetzt z. B. "🟢 Ruhig" -> "🟢 Calm" (nur bei Englisch)."""
    if SPRACHE == "de":
        return stufe
    punkt, _, wort = stufe.partition(" ")
    return f"{punkt} {STUFEN_EN.get(wort, wort)}"
