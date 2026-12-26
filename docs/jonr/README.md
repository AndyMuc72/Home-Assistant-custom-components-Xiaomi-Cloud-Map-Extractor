# JONR P20 Pro für Home Assistant

Version **1.0** des JONR-Forks für `xtl.vacuum.xm2216`. Die Live-Karte kommt
aus der Xiaomi Cloud, die Steuerung läuft über das lokale Netzwerk.
Inoffizielles Community-Projekt auf Basis des [Xiaomi Cloud Map Extractors](https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor)
mit Beiträgen aus [jonr-vac](https://github.com/moriceh/jonr-vac) und
[Maedrawd](https://github.com/Maedrawd/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-jonrp20).

<img src="karte.png" width="360" alt="JONR Live-Karte mit nummerierten Räumen"> <img src="auswahl.png" width="360" alt="Wohnzimmer und Küche ausgewählt">

Browser-Screenshots der Karte mit künstlichem Grundriss und simulierten Daten.

## Installation über HACS

1. Home Assistant sichern. Original und Fork nutzen denselben Integrationsordner. Nicht parallel installieren.
2. In HACS unter **Benutzerdefinierte Repositories** diese URL als **Integration** eintragen:
   `https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor`
3. **Xiaomi Cloud Map Extractor** herunterladen, Version **v1.0** auswählen und Home Assistant neu starten.
4. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** Xiaomi Cloud Map Extractor auswählen. Mit Xiaomi anmelden, die Region des Kontos und den JONR auswählen. Lokale Geräte-IP und Token angeben, falls abgefragt. Für den Roboter eine feste DHCP-Zuordnung verwenden.
5. Ist das Modell mit Host und Token im Geräteeintrag gespeichert, wird die Steuerung automatisch geladen. Ein bereits vorhandener YAML-Eintrag für denselben Host hat Vorrang. Die Integration schreibt nicht in configuration.yaml.
6. Dashboard neu laden. Unter **Dashboard bearbeiten → Karte hinzufügen** nach **JONR P20 Pro** suchen, Vorschau prüfen und speichern. Die Ressource wird im normalen Speichermodus automatisch erstellt bzw. aktualisiert. Dashboard und Position bleiben deine Entscheidung.

## Wechsel von der Beta

Bestehenden Eintrag, YAML und Karte behalten. Da die Betas mit 4 beginnen, kann HACS 1.0 als ältere Version anzeigen. Über **Erneut herunterladen** gezielt v1.0 wählen. Nicht zusätzlich die alte Ressource registrieren. Die frühere Dashboard-Konfiguration bleibt gültig.

## Bedienung

Raumnummern antippen oder in der Raumliste wählen. Ein weiterer Klick entfernt einen Raum. Hover zeigt den Namen, **Namen** alle Beschriftungen. Modus auswählen: Saugen, Wischen, beides gleichzeitig oder erst Saugen, dann Wischen. Erst **Start** sendet einen echten Auftrag. Bei mehreren Räumen gilt ein gemeinsamer Modus. Die Firmware bestimmt die tatsächliche Reihenfolge. Erste Fahrt beaufsichtigen.

Die Fahrspur erscheint, wenn Xiaomi verwertbare Punkte liefert. `trace_points` steht auf der Bildentität. Der Punkt neben dem Blitz bei Status docked ist eine symbolische Darstellung. Die Bildentität zeigt keine fest eingebrannten Raumtexte.

## Optionale YAML-Dateien

- [Dashboard-Karte](karte.yaml) für den manuellen Karteneditor. Bei mehreren Geräten beide IDs kontrollieren und anpassen.
- [Steuerung und Sensoren](configuration.yaml) für manuelle Einrichtung. Nur passende Abschnitte einfügen, keine doppelten Hauptschlüssel.
- [Secrets-Vorlage](secrets.example.yaml) mit Platzhaltern. Zugangsdaten nur lokal in secrets.yaml eintragen.
- [Zusätzliche Kamera](kamera.yaml) für statische Ansichten. Kein Ersatz für die image-Entität der interaktiven Karte.
- [Ressource](ressource.yaml) nur bei manuell per YAML verwalteten Dashboard-Ressourcen.

## Fehlersuche

**Karte fehlt:** Im Speichermodus unter Einstellungen → Dashboards → Ressourcen prüfen, ob genau ein JavaScript-Modul `/xcme-jonr.js?v=1.0` existiert. Falls nötig manuell ergänzen, dann Browser neu laden.

**Keine Räume:** Unter Entwicklerwerkzeuge → Zustände die Attribute room_points der Bildentität und room_ids der lokalen Steuerung prüfen. Nach dem Start die erste Kartenaktualisierung abwarten. Bei fehlender Steuerung Modell, Host und Token prüfen und ggf. den YAML-Weg verwenden.

**Start bleibt gesperrt:** Karte und Steuerung müssen zusammenpassen. Mindestens einen Raum auswählen. Nur bei bereitem oder angedocktem Gerät starten. Bei Fehlern vor erneutem Start den tatsächlichen Gerätestatus prüfen.

Getestet mit gespeicherten Kartendaten und simulierten Geräte- und Browserzuständen. Keine Garantie für abweichende Firmware. Keine privaten Karten, Tokens oder unbereinigten Protokolle veröffentlichen.
