# Brewtools Cloud for Home Assistant

Native Home-Assistant-Custom-Integration von DEPHI Brewery für die Brewtools Cloud API v1. Version 0.5.0 bietet automatische Geräteerkennung, lesende Entitäten und optionalen Schreibzugriff für FCS Fermentation, FCS Brewing und BTOS.

## Installation

1. Kopiere den Ordner `custom_components/brewtools_cloud` in das Verzeichnis `custom_components` deiner Home-Assistant-Konfiguration. Der Pfad zur Manifestdatei lautet danach `<config>/custom_components/brewtools_cloud/manifest.json`.
2. Starte Home Assistant neu. Zielversion ist Home Assistant Core 2026.12.
3. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen** und wähle **Brewtools Cloud**.
4. Gib deinen Brewtools-Cloud-API-Schlüssel ein. Ein Read-only-Schlüssel genügt. Die Oberfläche unterstützt Deutsch und Englisch.

Die Integration entdeckt kompatible Systeme des Kontos im Hintergrund. Öffne das jeweilige Gerät in Home Assistant für seine Entitäten. Die Nummern von Relais und CAN-Ports entsprechen den Geräteanschlüssen. Bei BTOS werden die dokumentierten Nullwerte für defekte oder fehlende Kessel-, Pumpen- und Rücklauffühler als unbekannt angezeigt.

Die Optionen steuern die Abfrageintervalle. Standard sind 30 Sekunden für online gemeldete FCS-Systeme, 5 Sekunden für BTOS auf dem manuellen oder Rezeptbildschirm sowie 60 Sekunden für ruhende oder offline gemeldete Systeme und die Gerätesuche. Ein BTOS-Wechsel aus dem Ruhezustand wird beim nächsten Detailabruf erkannt. Das gemeinsame API-Limit kann Abfragen verzögern.

Siehe [STATUS.md](STATUS.md) für den Implementierungs- und Teststand.

## Update auf 0.5.0

Ersetze den Ordner `custom_components/brewtools_cloud` durch den aus dem neuen Paket und starte Home Assistant neu. Der bestehende Konfigurationseintrag und die IDs der lesenden Entitäten werden weiterverwendet.

## Steuerung freischalten

1. Verwende einen Brewtools-Schlüssel mit **Read and control**. Bei einem vorhandenen Read-only-Schlüssel kannst du ihn über **Neu konfigurieren** in Home Assistant ersetzen.
2. Wähle unter den Integrationsoptionen **Schreibzugriff pro Gerät** und das gewünschte System.
3. Trage die für dieses Gerät geltenden Unter- und Obergrenzen für Solltemperatur ein, bei Fermentern zusätzlich für Solldruck. Aktiviere den Schreibzugriff und speichere.
4. Aktiviere die Cloud-Fernsteuerung am Gerät. Anschließend stehen die vom Gerät gemeldeten Einstellungen als steuerbare Entitäten bereit.

Jeder Bedienvorgang liest den Gerätezustand vor dem Senden und nach der Statusabfrage. Die Oberfläche zeigt den zurückgelesenen Zustand. Nach einer unklaren Zustellung wartet die Integration vor weiteren Befehlen an dasselbe Gerät bis zum Ablauf des Bestätigungsfensters.

## Sudnotizen und Sudarchiv

Das DEPHI-Dashboard nutzt sechs Integrationsaktionen. Administratoren können aktive und archivierte Notizen lesen, das Archiv seitenweise öffnen und Suddetails abrufen. Den Brewtools-Messverlauf kannst du beim aktiven Sud und in archivierten Suddetails öffnen. Zum Speichern von Notizen sind Brewtools-Schreibrechte und die Dashboard-Option `allow_controls: true` erforderlich.

## Gäranalyse

Unter **Sudverwaltung → Gäranalyse** kannst du beim aktiven Fermentationssud die Dichteänderung über 24 und 48 Stunden, die Messwertstabilität sowie Soll-Ist-Abweichungen ansehen. Für geschätzten Alkoholgehalt und scheinbaren Vergärungsgrad gibst du die gemessene Stammwürze optional in °Plato an. Statistiken bleiben bei zu wenigen oder zu alten Messwerten leer.

Wähle für eine KI-Zusammenfassung ausdrücklich einen in Home Assistant eingerichteten Conversation-Agenten ohne Gerätesteuerung. Die Zusammenfassung wird ausschließlich auf Abruf aus berechneten Kennzahlen erstellt. Der ausgewählte Agent kann je nach Konfiguration lokal oder extern laufen. Die Analyse ändert keine Geräteeinstellungen.

Die Veröffentlichungsschritte stehen in [RELEASE.md](RELEASE.md).

## English

Brewtools Cloud connects Home Assistant to the Brewtools Cloud v1 API. Version 0.5.0 discovers FCS Fermentation, FCS Brewing and BTOS systems, exposes read-only telemetry, and supports optional device controls.

Copy `custom_components/brewtools_cloud` into the `custom_components` directory of your Home Assistant configuration, then restart Home Assistant. The target release is Home Assistant Core 2026.12. Under **Settings → Devices & services → Add integration**, select **Brewtools Cloud** and enter a Brewtools Cloud API token. A read-only token is sufficient. The UI supports German and English.

To use controls, replace any read-only token through **Reconfigure**. In the integration options, select **Device write access**, enter the actual operating limits and enable writes for that device. Enable cloud remote control at the device as well.

Polling defaults are 30 seconds for online FCS systems, 5 seconds for BTOS on manual or recipe screens and 60 seconds for idle or offline devices and discovery. Adjust polling under the integration options. See [STATUS.md](STATUS.md) for implementation and verification details.

## Tests

```sh
python -m unittest discover -s tests -p "test_co*.py" -v
python -m pip install pytest-homeassistant-custom-component
python -m pytest -q tests/test_home_assistant.py
```

