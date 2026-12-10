# Veröffentlichung über HACS und den Home-Assistant-Marktplatz

1. Verwende ein öffentliches GitHub-Repository namens `ha-brewtools-cloud` und setze die tatsächliche GitHub-Organisation oder den Benutzer als Eigentümer.
2. Führe `python scripts/prepare_release.py GITHUB_EIGENTÜMER GITHUB_MAINTAINER` aus. Das setzt Dokumentation, Issue-Tracker und Codeowner im Manifest.
3. Übertrage das Repository mit `custom_components/brewtools_cloud`, `hacs.json`, README und Lizenz. Aktiviere Issues. Die Release-Dateien enthalten keine Daten der laufenden Home-Assistant-Instanz.
4. Prüfe, dass **HACS** und **hassfest** in GitHub Actions erfolgreich sind. Erstelle dann den GitHub-Release `v0.5.0`.
5. Teste die Installation als benutzerdefiniertes Repository in der Kategorie **Integration**. Für den öffentlichen Standardkatalog folgt ein Pull Request im HACS-Katalog nach erfolgreicher Validierung und veröffentlichtem Release.

Das Dashboard ist ein optionales Beispiel unter `examples/`. Die Integration kann unabhängig davon installiert werden. Eine öffentliche Katalogaufnahme wird vom HACS-Team geprüft.

- [Anforderungen für Integrationen](https://hacs.dev/docs/publish/integration/)
- [Aufnahme in den Standardkatalog](https://contributors.home-assistant.io/marketplace/guides/catalog/)

