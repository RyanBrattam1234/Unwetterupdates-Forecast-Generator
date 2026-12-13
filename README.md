# Unwetterupdates Forecast Generator

Automatischer Python-Kartengenerator für Deutschland. Erzeugt PNG-Karten und veröffentlicht sie über GitHub Pages.

## Einmalige Einrichtung
1. Öffne **Settings → Pages**.
2. Unter **Build and deployment → Source** die Option **GitHub Actions** auswählen.
3. Unter **Actions** den Workflow **Generate forecast maps** mit **Run workflow** starten.
4. Die Website wird unter https://ryanbrattam1234.github.io/Unwetterupdates-Forecast-Generator/ veröffentlicht.

Der Workflow aktualisiert die Karten anschließend automatisch alle drei Stunden.

## Lokal starten
Python 3.11 oder neuer installieren:
```bash
pip install -r requirements.txt
python main.py
```
Die erzeugten Karten liegen unter `docs/maps/`.

## Fachliche Grenzen
Die Forecast-Karte zeigt modellierte Niederschlags- und Windböenfelder. Der Rückblick verwendet historische Open-Meteo-Reanalyse als Proxy. Das ist **keine DWD-Stationsmessung und keine echte Forecast-Verifikation**. Dafür müssen archivierte Modellläufe mit zeitlich und räumlich passenden DWD-CDC-Stationsmessungen verglichen werden. Die Karten sind keine amtlichen Warnungen und bilden keine offiziellen DWD-Warnstufen ab.

## Datenquellen
- Open-Meteo Forecast API: https://open-meteo.com/en/docs
- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- Geografische Grenzen: https://github.com/isellsoap/deutschlandGeoJSON

Vor öffentlicher oder kommerzieller Nutzung bitte Open-Meteo-Nutzungsbedingungen, Attribution und Lizenzbedingungen prüfen.
