# DEPHI Brewery · Lovelace-Dashboard

Die Karte erkennt vorhandene Brewtools-Cloud-Geräte anhand ihrer Registrierungsdaten. Du kannst im Kopf zwischen Fermenter und Brauanlage wechseln. Temperatur, Druck und Dichte haben getrennte Diagramme, damit die Einheiten und Skalen lesbar bleiben. Die Zeitwahl reicht von sechs Stunden bis sieben Tage.

## In Home Assistant einrichten

1. Kopiere `dephi-brewery-card.js` nach `<config>/www/dephi-brewery/dephi-brewery-card.js`. Lege den Ordner bei Bedarf an. Wenn du `www` erstmals anlegst, starte Home Assistant neu.
2. Aktiviere bei Bedarf **Erweiterter Modus** in deinem Home-Assistant-Profil. Öffne **Einstellungen → Dashboards → ⋮ → Ressourcen** und füge `/local/dephi-brewery/dephi-brewery-card.js?v=1` als **JavaScript-Modul** hinzu.
3. Lege unter **Einstellungen → Dashboards** ein eigenes Dashboard an. Öffne es, gehe auf **Bearbeiten → ⋮ → Rohkonfigurationseditor** und füge den Inhalt von `lovelace-dephi.yaml` ein.
4. Speichere und lade das Dashboard neu. Die Geräteauswahl funktioniert mit bestehenden Entitäts-IDs.

Die Karte zeigt Messwerte aus Home Assistant und den Verlauf aus dessen Recorder. Ältere Brewtools-Verläufe und Sudnotizen werden erst angezeigt, wenn dafür eine Integration vorhanden ist. Die Schaltflächen für Sollwerte und Timer öffnen den jeweiligen Home-Assistant-Entitätsdialog. Sie erscheinen bei vorhandenen Steuerungsentitäten aus Brewtools Cloud 0.2.0 und gesetztem `allow_controls: true`. Schreibfreigabe und Betriebsgrenzen kommen weiterhin aus der Brewtools-Integration.

Für die interaktive Designvorschau öffne `Vorschau.html` aus demselben Ordner wie die JavaScript-Datei. Sie verwendet simulierte Messwerte und funktioniert ohne Home Assistant.

- [Home Assistant · Benutzerdefinierte Karten](https://contributors.home-assistant.io/frontend/custom-ui/card/)
- [Home Assistant · Dashboards verwalten](https://www.home-assistant.io/dashboards/dashboards/)

