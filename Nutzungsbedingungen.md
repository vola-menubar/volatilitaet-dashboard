# Nutzungsbedingungen der Datenquellen (Roadmap / Audit 18)

Stand: 26.12.2026, Web-Recherche. **Keine Rechtsberatung.** Preise wurden nicht auf den aktuellen Preisseiten geprüft.

## 1. Yahoo Finance (VIX, VVIX)

- Es gibt keine offizielle, öffentliche Yahoo-Finance-API. `yfinance` ruft inoffizielle Adressen ab.
- `yfinance` schreibt in seiner README: nur für den **persönlichen Gebrauch**, nicht mit Yahoo verbunden. Die MIT-Lizenz von `yfinance` gilt nur für den Code, **nicht für die Daten**.
- Yahoos Bedingungen verbieten laut Zusammenfassungen den automatischen Abruf außerhalb offizieller Yahoo-APIs und eine kommerzielle Nutzung ohne Erlaubnis. Den Originaltext habe ich nicht gelesen.
- Folge: Yahoo kann den Zugang jederzeit sperren oder ändern.

## 2. onvista (VDAX-New)

- `api.onvista.de` ist undokumentiert und für die eigene Webseite und App gedacht.
- Die Nutzungsbedingungen (onvista.de/nutzungsbedingungen) gelten für die kostenlosen Inhalte. In den AGB steht eine Pflicht, onvista **nicht übermäßig zu belasten**. Eine Klausel, die automatischen Abruf ausdrücklich erlaubt, habe ich nicht gefunden.
- Folge: Auch das ist eine Grauzone und kann jederzeit wegfallen.

## 2a. CNBC (geprüft 28.12.2026, wird nicht verwendet)

- `quote.cnbc.com` liefert VIX und VVIX ohne Schlüssel, ist aber eine undokumentierte Schnittstelle.
- CNBC gehört zu Versant. Deren Bedingungen erlauben nur die **persönliche und nicht-kommerzielle** Nutzung; Inhalte dürfen nur innerhalb der Versant-Dienste genutzt werden, außer es ist schriftlich anders vereinbart.
- Der Marktdaten-Hinweis (Refinitiv) verbietet Anzeige und Verbreitung der Daten ohne Erlaubnis. Ob VIX/VVIX darunter fallen, steht dort nicht.
- Die `robots.txt` von www.cnbc.com sperrt u. a. `FinanceApp`, `TradingBot` und `investment-dashboard`. Für `quote.cnbc.com` war sie nicht abrufbar (403).
- Ein ausdrückliches Verbot automatischer Abrufe wurde nicht gefunden. Verlinkte Zusatzseiten (z. B. von Refinitiv) wurden nicht gelesen.
- Folge: nicht in die App einbauen.
- Quellen: [Versant](https://www.versantmedia.com/terms), [CNBC Marktdaten](https://www.cnbc.com/market-data-terms-of-service/), [CNBC robots.txt](https://www.cnbc.com/robots.txt)

## 3. Rechteinhaber der Indizes

- **VIX/VVIX gehören der Cboe.** Die Cboe-Daten sind geschützt, eine Weitergabe an andere ist ohne Lizenz verboten. Ungefähre Gebühren (geschätzt, ungeprüft): verzögert ca. 4,85 $ pro Nutzer und Monat, plus ca. 1.500 $ pro Monat für die Weitergabe an Dritte.
- **VDAX-New gehört der Deutschen Börse / STOXX** (Symbol V1X, ISIN DE000A0DMX99, eingetragene Marke). Jeder Zugriff muss lizenziert sein, entweder direkt oder über einen Datenanbieter. Alte Preisliste (2022): Volatilitätsindizes ca. 279 € pro Monat.
- Direktlizenzen lohnen sich erst bei einem kommerziellen Produkt.

## 4. Offizielle Datenanbieter (mit API-Schlüssel)

| Anbieter | VIX | VVIX | VDAX-New | Preis (ungeprüft) |
|---|---|---|---|---|
| Twelve Data | ja | unklar | unklar | kostenlos (800 Abrufe/Tag, nur USA), ab ca. 29 $/Monat |
| EODHD | wahrscheinlich | unklar | unklar | ab ca. 19,99 $/Monat |
| Massive (früher Polygon) | ja | unklar | unklar | unklar |

Keiner der Anbieter hat **nachweislich alle drei Indizes**. Am schwierigsten ist der VDAX-New. Vor einer Entscheidung müsste man bei jedem Anbieter nach den Symbolen suchen (VVIX bzw. V1X, V1XI, DE000A0DMX99).
Auch bei diesen Anbietern gilt meist: Der Schlüssel ist nur für den eigenen Gebrauch, nicht zum Weitergeben.

## 5. Wichtiger Unterschied

Deine App hat keinen eigenen Server. Jeder Nutzer ruft die Daten **selbst** ab, die App verteilt keine Daten weiter. Das ist günstiger als ein Dienst, der Daten sammelt und verteilt. Die Bedingungen von Yahoo und onvista gelten aber trotzdem für jeden einzelnen Nutzer.

## 6. Empfehlung

**Weg C (Mischform), schrittweise:**

1. **Jetzt:** Bei kostenloser Open-Source-Veröffentlichung die bisherigen Quellen behalten (Weg A), aber offen damit umgehen:
   - In README und App-Hinweis schreiben: inoffizielle Quellen, nicht mit Yahoo, onvista, Cboe oder Deutsche Börse verbunden, nur für den privaten Gebrauch, ohne Gewähr. Index-Namen sind Marken ihrer Inhaber.
   - Sparsam abrufen (schon erledigt: alle 5 Minuten).
   - Kein Geld mit der App verdienen, keine Daten über einen eigenen Server verteilen.
2. **Später, optional:** Eine offizielle Quelle einbauen, für die jeder Nutzer **seinen eigenen API-Schlüssel** einträgt. Vorher prüfen, ob ein Anbieter VVIX und VDAX-New wirklich hat.
3. **Falls die App jemals Geld kostet:** Rechtliche Beratung einholen und Lizenzen bei Cboe und Deutsche Börse anfragen.

## Quellen

- [yfinance README](https://github.com/ranaroussi/yfinance)
- [Massive vs yfinance](https://massive.com/compare/massive-vs-yfinance) (Mitbewerber, mit Vorsicht lesen)
- [onvista Nutzungsbedingungen](https://www.onvista.de/nutzungsbedingungen), [onvista AGB](https://www.onvista.de/agb)
- [Cboe DataShop Gebühren](https://datashop.cboe.com/sip-fees), [Cboe Index-Daten](https://www.cboe.com/us/indices/accessing-index-data), [Cboe Main Channel](https://datashop.cboe.com/main-channel-tick-data)
- [Deutsche Börse Market Data Policy](https://www.mds.deutsche-boerse.com/resource/blob/5322802/8a82ea41893249520d1b5fb4878c8dad/data/Market%20Data%20Policy%20Guidelines%20and%20FAQ_V3_0.pdf), [Preisliste 2022](https://mds.deutsche-boerse.com/resource/blob/2794956/037d97107ef21d7fec037e50859320b0/data/MDDA_Price_List_11_1.pdf), [Marken](https://live.deutsche-boerse.com/en/trademark)
- [STOXX: VDAX-New (V1X)](https://stoxx.com/index/V1X), [STOXX Index-Lizenzen](https://www.stoxx.com/index-licensing)
- [Twelve Data Preise](https://twelvedata.com/pricing), [Twelve Data VIX](https://twelvedata.com/markets/804304/index/cboe/vix), [EODHD](https://eodhd.com), [Massive Indizes](https://massive.com/business-indices)
