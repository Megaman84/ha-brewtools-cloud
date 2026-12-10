# Entwicklungsstand 0.5.0

## Phase 1 · API

- Asynchroner Bearer-Client für alle 13 aufgeführten API-Routen. Die beiden POST-Funktionen für Befehle und Notizen sind Methoden der Transportschicht.
- Eine lokale gleitende Grenze von 120 Anfragen beziehungsweise 30 Befehlen pro Minute gilt gemeinsam für Clients dieser Home-Assistant-Instanz. HTTP 429 sperrt weitere Anfragen bis zum Ablauf von `Retry-After`. Anfragen anderer Installationen und Programme bleiben für den lokalen Zähler unsichtbar.
- HTTP-Status bleiben für die Anwendung unterscheidbar. Fehlertexte aus Cloud-Antworten werden wegen möglicher privater Inhalte verworfen. HTTP 401 stößt im laufenden Betrieb die Reauthentifizierung an.
- Die Systemdetail-Antwort aus der bereitgestellten API-Dokumentation vom 9. Dezember 2026 ist Grundlage der Feldzuordnung. Für die nicht vollständig abgedruckte Antwort von `/systems` erwartet der Client analog zu den Detailbeispielen ein `data`-Array mit numerischer `id`; `type` darf in der Liste fehlen. Für die Seitennummer von `/batches` wird der Query-Parameter `page` verwendet. Beides ist mit echten Antwortbeispielen zu bestätigen.

## Phase 2 · Home Assistant

- Manueller Config Flow mit maskierter Eingabe, Options Flow mit Reload, Reauthentifizierung, Diagnostik mit expliziter Feldfreigabe und Plattform-Unload.
- Ein Cloud-Konto pro Home-Assistant-Instanz. Das bereitgestellte Material beschreibt den Zweck von `/me`, zeigt aber kein Identitätsfeld. Reauthentifizierung validiert den neuen Schlüssel per `/me`. Die Prüfung, dass er zum selben Konto gehört, bleibt bis zum Abgleich des Schemas offen.
- Ein DataUpdateCoordinator bündelt die Erkennung über `/systems`. Detailabfragen liefern `live`, `system`, Alarme und den aktiven Sud. Stabile IDs basieren auf Systemnummer und API-Feld. Neue Systeme werden bei laufender Integration ergänzt. Entfernte oder nicht mehr zugängliche Systeme liefern keine Entitätszustände mehr als verfügbar.
- Sensoren und Binärsensoren für FCS Fermentation, FCS Brewing und BTOS. Maschinenzustände, die in der API als Index beschrieben sind, werden als Index angezeigt. Beim Fermenter zeigt der Cold-Crash-Sensor die Konfiguration des Profils an. Das API-Feld `qp_cc_enabled` besagt, dass ein Cold Crash vorgesehen ist.
- Fehlende und explizit leere Werte bleiben unbekannt. Die in der Spezifikation genannten BTOS-Fühler-Sentinelwerte werden ebenfalls als unbekannt behandelt. Echte Nullwerte wie 0 % Pumpenleistung bleiben erhalten.

## Phase 3 · Gerätesteuerung

- Pro Gerät ausdrücklich zu aktivieren. Individuelle Temperaturgrenzen sind für alle Geräte erforderlich, Druckgrenzen zusätzlich für Fermenter. Die Optionen gelten binnen der dokumentierten API-Grenzen.
- Number, Switch und Select verwenden die dokumentierten Typen. Bedienelemente erscheinen für die Einstellungen, die das Gerät unter `commands` meldet. Jeder Bedienvorgang prüft den frisch geladenen Online- und Moduszustand sowie die gemeldeten Befehle. Beim FCS-Fermenter entscheidet das Gerät über die Freigabe, weil es diese nicht als Messwert meldet.
- Pro System läuft höchstens ein Befehl gleichzeitig. Die Integration liest den Befehlsstatus alle zwei Sekunden bis zu einem festen Zeitlimit und liest anschließend den tatsächlichen Gerätezustand. Bei unklarer Übermittlung, etwa HTTP 502, gibt es keinen automatischen Wiederholungsversuch. Weitere Befehle warten auf das Ende des Bestätigungsfensters.
- Bei FCS Brewing ist die Änderung der Kochzeit per Fernsteuerung auf Rezepte mit ausdrücklich leerer Liste der Kochzugaben begrenzt. Die API beschreibt die Abhängigkeit von ausstehenden Zugaben, liefert aber kein Feld für deren Bestätigungsstatus. Die Maischepumpengeschwindigkeit ist auf die tatsächlich nutzbaren 50 % begrenzt.
- Bei BTOS gilt die am Gerät gemeldete Fernsteuerungsfreigabe. Die Integration verlängert sie nicht. Die automatische Fühlerwahl und die geräteeigenen Verriegelungen bleiben wirksam.

## Prüfung und offene Phasen

- 28 lokale simulierte Tests prüfen Routen, Fehlercodes, Anfragelimits, Systemdaten, Übersetzungen, Betriebsgrenzen, Modusabhängigkeiten und serielle Befehle mit Rücklesen. Die HA-Lebenszyklus- und Flow-Tests liegen für CI bereit. In der lokalen Umgebung standen Python 3.11 und keine lauffähige HA-Core-2026.12-Instanz zur Verfügung.
- Ein Live-Abgleich von `/me` und `/systems` sowie ein manueller Installationstest mit beiden realen Testgeräten stehen aus.
- Sudnotizen und Archivseiten mit Suddetails sind in 0.3.0 verfügbar. Die Aktionen sind auf angemeldete Home-Assistant-Administratoren beschränkt. Brewtools verlangt zum Speichern einen Schlüssel mit Schreibrechten. Aktive und archivierte Brewtools-Messverläufe lassen sich in 0.4.0 pro Durchlauf mit dem jeweiligen Aufnahmeintervall anzeigen. 0.5.0 ergänzt die Gäranalyse im Dashboard und optional eine KI-Zusammenfassung über einen explizit gewählten Home-Assistant-Agenten ohne Gerätesteuerung. Die Analyse nutzt Messzeitpunkte und verlangt Messabdeckung. Eigene Home-Assistant-Entitäten für diese Kennzahlen sind noch offen.
- Phase 5 umfasst das Lovelace-Beispieldashboard, vollständige Benutzerdokumentation und HACS-Veröffentlichung. HACS- und hassfest-Workflows sowie ein eigenes Integrationssymbol liegen bereit. GitHub-Repository, daraus abgeleitete Manifestfelder, ausgeführte CI und öffentlicher Release stehen aus.

## Home-Assistant-Referenzen

- [Config Flow](https://contributors.home-assistant.io/core/integrations/config-flow/)
- [Options Flow](https://contributors.home-assistant.io/core/integrations/options-flow/)
- [DataUpdateCoordinator](https://contributors.home-assistant.io/core/integrations/fetching-data/)
- [Dynamische Geräteerkennung](https://contributors.home-assistant.io/core/quality-scale/dynamic-devices/)

