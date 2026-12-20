"""Zeichnet das App-Logo und erzeugt daraus die Mac-Icon-Datei.

Starten im Terminal:
    .venv/bin/python icon_erstellen.py

Ergebnis im Ordner icon/:  Volatilitaet.png (1024 px) und Volatilitaet.icns
"""

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Farben aus Volatilitaet-Dashboard-2.html
HINTERGRUND_OBEN = (32, 37, 48)
HINTERGRUND_UNTEN = (13, 15, 18)
GRUEN = (34, 211, 160)
GELB = (251, 191, 36)
ROT = (248, 113, 113)
TEXT = (232, 234, 240)

S = 2  # Supersampling: doppelt so groß zeichnen, dann verkleinern -> glatte Kanten
GROESSE = 1024 * S

# Die Kurve als Punkte (x, y) in Prozent der Fläche: ruhig links, Ausschläge rechts
KURVE = [
    (0.20, 0.62), (0.28, 0.58), (0.34, 0.61), (0.40, 0.55), (0.46, 0.59),
    (0.52, 0.48), (0.57, 0.56), (0.63, 0.36), (0.68, 0.50), (0.74, 0.30),
    (0.80, 0.42),
]


def mische(a, b, t):
    """Mischt zwei Farben: t=0 -> a, t=1 -> b."""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def verlauf_horizontal():
    """Bild mit Farbverlauf Grün -> Gelb -> Rot von links nach rechts."""
    bild = Image.new("RGB", (GROESSE, 1))
    start, ende = KURVE[0][0] * GROESSE, KURVE[-1][0] * GROESSE
    for x in range(GROESSE):
        t = min(max((x - start) / (ende - start), 0), 1)
        farbe = mische(GRUEN, GELB, t / 0.5) if t < 0.5 else mische(GELB, ROT, (t - 0.5) / 0.5)
        bild.putpixel((x, 0), farbe)
    return bild.resize((GROESSE, GROESSE))


def erstelle_logo():
    # 1) Abgerundetes Quadrat mit Farbverlauf (macOS-Maße: 824 px Fläche, 100 px Rand)
    rand, radius = 100 * S, 185 * S
    form = Image.new("L", (GROESSE, GROESSE), 0)
    ImageDraw.Draw(form).rounded_rectangle(
        (rand, rand, GROESSE - rand, GROESSE - rand), radius=radius, fill=255
    )
    hintergrund = Image.new("RGB", (1, GROESSE))
    for y in range(GROESSE):
        hintergrund.putpixel((0, y), mische(HINTERGRUND_OBEN, HINTERGRUND_UNTEN, y / GROESSE))
    hintergrund = hintergrund.resize((GROESSE, GROESSE))

    logo = Image.new("RGBA", (GROESSE, GROESSE), (0, 0, 0, 0))
    logo.paste(hintergrund, (0, 0), form)

    # Schatten unter dem Icon (wie bei Mac-Apps üblich)
    schatten = Image.new("RGBA", (GROESSE, GROESSE), (0, 0, 0, 0))
    schatten.putalpha(form.point(lambda p: p * 0.45).filter(ImageFilter.GaussianBlur(14 * S)))
    schatten = schatten.transform(schatten.size, Image.AFFINE, (1, 0, 0, 0, 1, -10 * S))
    logo = Image.alpha_composite(schatten, logo)

    zeichnen = ImageDraw.Draw(logo)

    # 2) Dezente Gitterlinien wie in einem Chart
    #    (auf eigener Ebene, damit die Transparenz überlagert statt ersetzt wird)
    gitter = Image.new("RGBA", (GROESSE, GROESSE), (0, 0, 0, 0))
    for y_prozent in (0.32, 0.44, 0.56, 0.68):
        y = y_prozent * GROESSE
        ImageDraw.Draw(gitter).line(
            (0.20 * GROESSE, y, 0.80 * GROESSE, y), fill=(255, 255, 255, 22), width=3 * S
        )
    logo = Image.alpha_composite(logo, gitter)
    zeichnen = ImageDraw.Draw(logo)

    punkte = [(x * GROESSE, y * GROESSE) for x, y in KURVE]
    farbverlauf = verlauf_horizontal()

    # 3) Fläche unter der Kurve, leicht eingefärbt
    flaeche = Image.new("L", (GROESSE, GROESSE), 0)
    ImageDraw.Draw(flaeche).polygon(
        punkte + [(punkte[-1][0], 0.72 * GROESSE), (punkte[0][0], 0.72 * GROESSE)], fill=255
    )
    ausblenden = Image.new("L", (1, GROESSE))
    for y in range(GROESSE):  # oben (bei der Kurve) kräftiger, unten durchsichtig
        t = min(max((y - 0.30 * GROESSE) / (0.42 * GROESSE), 0), 1)
        ausblenden.putpixel((0, y), round(70 * (1 - t)))
    flaeche = Image.composite(
        ausblenden.resize((GROESSE, GROESSE)), Image.new("L", (GROESSE, GROESSE), 0), flaeche
    )
    logo.paste(farbverlauf, (0, 0), flaeche)

    # 4) Leuchten (Glow) hinter der Linie, dann die Linie selbst
    linie = Image.new("L", (GROESSE, GROESSE), 0)
    ImageDraw.Draw(linie).line(punkte, fill=255, width=26 * S, joint="curve")
    x0, y0, r0 = punkte[0][0], punkte[0][1], 13 * S  # runder Linienanfang
    ImageDraw.Draw(linie).ellipse((x0 - r0, y0 - r0, x0 + r0, y0 + r0), fill=255)
    glow = linie.filter(ImageFilter.GaussianBlur(22 * S)).point(lambda p: p * 0.8)
    logo.paste(farbverlauf, (0, 0), glow)
    logo.paste(farbverlauf, (0, 0), linie)

    # Leuchtender Punkt am Ende der Kurve
    x, y = punkte[-1]
    r = 22 * S
    punkt = Image.new("L", (GROESSE, GROESSE), 0)
    ImageDraw.Draw(punkt).ellipse((x - r, y - r, x + r, y + r), fill=255)
    logo.paste(ROT, (0, 0), punkt.filter(ImageFilter.GaussianBlur(18 * S)))
    zeichnen.ellipse((x - r, y - r, x + r, y + r), fill=ROT)
    zeichnen.ellipse((x - r / 2.4, y - r / 2.4, x + r / 2.4, y + r / 2.4), fill=(255, 255, 255))

    # 5) Schriftzug "VOL" unten, mit Buchstabenabstand
    schrift = ImageFont.truetype("/System/Library/Fonts/SFNSMono.ttf", 120 * S)
    text, abstand = "VOL", 34 * S
    breiten = [zeichnen.textlength(b, font=schrift) for b in text]
    x = (GROESSE - sum(breiten) - abstand * (len(text) - 1)) / 2
    for buchstabe, breite in zip(text, breiten):
        zeichnen.text((x, 0.735 * GROESSE), buchstabe, font=schrift, fill=TEXT)
        x += breite + abstand

    return logo.resize((1024, 1024), Image.LANCZOS)


def erstelle_icns(png, ziel):
    """Erzeugt mit dem Mac-Werkzeug iconutil eine .icns-Datei in allen Größen."""
    ordner = ziel.with_suffix(".iconset")
    ordner.mkdir(exist_ok=True)
    for groesse in (16, 32, 128, 256, 512):
        png.resize((groesse, groesse), Image.LANCZOS).save(ordner / f"icon_{groesse}x{groesse}.png")
        png.resize((groesse * 2,) * 2, Image.LANCZOS).save(ordner / f"icon_{groesse}x{groesse}@2x.png")
    subprocess.run(["iconutil", "-c", "icns", str(ordner), "-o", str(ziel)], check=True)
    for datei in ordner.iterdir():  # Zwischendateien aufräumen
        datei.unlink()
    ordner.rmdir()


if __name__ == "__main__":
    ausgabe = Path(__file__).parent / "icon"
    ausgabe.mkdir(exist_ok=True)
    logo = erstelle_logo()
    logo.save(ausgabe / "Volatilitaet.png")
    erstelle_icns(logo, ausgabe / "Volatilitaet.icns")
    print("Fertig:", ausgabe / "Volatilitaet.png", "und", ausgabe / "Volatilitaet.icns")
