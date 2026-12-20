"""Ampel-Stufen für alle Indizes – gemeinsam genutzt von app.py und menuleiste.py."""

# Ampel-Stufen: Liste von (Obergrenze, Bezeichnung).
# Die erste Stufe, deren Obergrenze größer als der Wert ist, gilt.
# float("inf") = "unendlich", also die oberste Stufe ohne Grenze.
INDIZES = {
    "VIX": {
        "beschreibung": "S&P 500 · USA",
        "stufen": [(15, "🟢 Ruhig"), (30, "🟡 Normal"), (float("inf"), "🔴 Angst")],
    },
    "VVIX": {
        "beschreibung": "Volatilität des VIX",
        "stufen": [
            (80, "🟢 Niedrig"),
            (102, "🟡 Normal"),
            (120, "🟠 Erhöht"),
            (float("inf"), "🔴 Extrem"),
        ],
    },
    "VDAX-New": {
        "beschreibung": "DAX 40 · Deutschland",
        "stufen": [(15, "🟢 Ruhig"), (30, "🟡 Normal"), (float("inf"), "🔴 Angst")],
    },
}


def ampel(wert, stufen):
    for obergrenze, bezeichnung in stufen:
        if wert < obergrenze:
            return bezeichnung
    return "⚪️ Unbekannt"  # z. B. bei NaN, das zu keiner Stufe passt
