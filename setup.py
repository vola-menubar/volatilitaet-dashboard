"""Baut die Menüleisten-App mit py2app zu einer eigenständigen Mac-App (Python ist enthalten).

Bauen (in einer Umgebung mit py2app, requests, rumps):
    python setup.py py2app
Ergebnis: dist/Volatilitaet.app (Name ohne „ä“: sonst scheitert die Signatur;
im Finder und Menü steht trotzdem „Volatilität“)
"""

from setuptools import setup

setup(
    name="Volatilitaet",
    app=["menuleiste.py"],
    options={
        "py2app": {
            "iconfile": "icon/Volatilitaet.icns",
            "packages": ["requests", "rumps", "certifi"],
            # Neu in Python 3.15, py2app findet es (noch) nicht selbst
            "includes": ["_math_integer", "cmath"],
            # Nicht benötigte Teile weglassen (macht die App kleiner)
            "excludes": ["yfinance", "pandas", "numpy", "curl_cffi", "lxml", "tkinter", "test", "setuptools", "pip", "wheel", "pydoc", "_pyrepl"],
            "plist": {
                "CFBundleDisplayName": "Volatilität",
                "CFBundleIdentifier": "local.volatilitaet.menuleiste",
                "CFBundleShortVersionString": "1.0",
                "LSUIElement": True,  # kein Symbol im Dock, nur in der Menüleiste
            },
        }
    },
)
