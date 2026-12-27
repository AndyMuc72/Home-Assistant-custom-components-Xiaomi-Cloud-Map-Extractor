# JONR P20 Pro für Home Assistant

Mit dieser Erweiterung siehst du die Live-Karte deines **JONR P20 Pro** (`xtl.vacuum.xm2216`) und kannst einzelne Räume direkt im Dashboard zur Reinigung auswählen. Die Karte kommt aus der Xiaomi Cloud, die Steuerung läuft über dein lokales Netzwerk.

[Stabile Version 1.0.1](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/releases/tag/v1.0.1) · [Beta 2 mit Zonenreinigung](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/releases/tag/v1.0.0-beta.2) · [Alle Versionen](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/releases)

## Die Karte im Dashboard

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/v1.0.0-beta.2/docs/jonr/karte.png" width="45%" alt="JONR Live-Karte mit nummerierten Räumen"> <img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/v1.0.0-beta.2/docs/jonr/auswahl.png" width="45%" alt="Raumauswahl für die Reinigung von Wohnzimmer und Küche">

*Links die Übersicht, rechts die Raumauswahl. Die Screenshots zeigen die Karte aus Version 1.0 mit einem Beispielgrundriss und simulierten Werten. Beta 2 hat eine neue Bedienleiste.*

- **Räume auswählen:** Tippe auf die Raumnummern. Ein zweiter Tipp entfernt den Raum wieder. Mit der Maus über einer Nummer siehst du den Namen, mit **Namen** alle Beschriftungen.
- **Reinigung starten:** Wähle Saugen, Wischen, beides gleichzeitig oder erst Saugen und dann Wischen. Der Modus gilt für alle ausgewählten Räume. Die Reihenfolge bestimmt der Roboter.
- **Fahrt verfolgen:** Die Karte zeigt Roboter und Ladestation. Die Fahrspur erscheint, wenn Xiaomi Streckendaten liefert. Akku, Fläche und Dauer stehen unter der Karte.

### Zusätzlich in Beta 2

Wähle **Zone** und ziehe ein Rechteck auf oder tippe zwei gegenüberliegende Ecken an. Ziehe die Fläche zum Verschieben oder die Ecken zum Ändern der Größe. Mit **1× / 2×** wechselst du die Durchgänge. Erst **Start** sendet den Reinigungsauftrag. Bitte teste die erste Zone unter Aufsicht.

Der Zoom bleibt zentriert. Über die Symbolleiste kannst du pausieren, stoppen, zur Station zurückkehren sowie Saugleistung und Wasser direkt ändern. Unter der Leiste stehen Fehler von Roboter und Station sowie Wartungshinweise ab 15 % Restlebensdauer.

## Installation über HACS

**Vor dem Wechsel:** Erstelle eine Sicherung. Diese Version und das Original verwenden denselben Integrationsordner. Installiere sie nicht parallel.

1. Öffne in HACS das Menü **Benutzerdefinierte Repositories**. Füge diese Adresse als **Integration** hinzu:

   ```text
   https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor
   ```

2. Suche nach **Xiaomi Cloud Map Extractor** von **AndyMuc72**. Lade **v1.0.1** herunter. Für die Zonensteuerung wähle stattdessen die Vorabversion **v1.0.0-beta.2**. Starte Home Assistant neu.
3. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen** und wähle **Xiaomi Cloud Map Extractor**. Melde dich mit deinem Xiaomi-Konto an und wähle die passende Region und den JONR. Halte die lokale IP-Adresse und den Gerätetoken bereit.
4. Lade das Dashboard neu. Wähle **Dashboard bearbeiten → Karte hinzufügen → JONR P20 Pro**. Prüfe die Vorschau und speichere die Karte.

## Dashboard per YAML

Alternativ unter **Karte hinzufügen → Manuell** einfügen. Dieser Block gehört ins Dashboard, nicht in die `configuration.yaml`.

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

Prüfe beide Entitäts-IDs unter **Entwicklerwerkzeuge → Zustände**, falls du den Roboter umbenannt hast.

### Optionale Konfigurationsdateien

[Steuerung und Sensoren](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/blob/v1.0.0-beta.2/docs/jonr/configuration.yaml) · [Secrets-Vorlage](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/blob/v1.0.0-beta.2/docs/jonr/secrets.example.yaml) · [Dashboard-Karte](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/blob/v1.0.0-beta.2/docs/jonr/karte.yaml) · [Zusätzliche Kamera](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor/blob/v1.0.0-beta.2/docs/jonr/kamera.yaml)

Übernimm nur die benötigten Abschnitte. Einen vorhandenen YAML-Eintrag für denselben Roboter nicht doppelt anlegen. Zugangsdaten gehören ausschließlich in deine lokale `secrets.yaml`.

## Häufige Fragen

**Die Karte wird nicht gefunden.** Im normalen Speichermodus wird das JavaScript-Modul automatisch registriert. Prüfe unter **Einstellungen → Dashboards → Ressourcen**, ob es nur einen Eintrag für `/xcme-jonr.js` gibt. Bei manueller Verwaltung verwende für Beta 2 `/xcme-jonr.js?v=1.0.0-beta.2`. Danach den Browser neu laden.

**Es fehlen Räume oder Start bleibt gesperrt.** Warte die erste Kartenaktualisierung ab. Prüfe die Attribute `room_points` der Bildentität und `room_ids` des Roboters. Beide müssen zur selben Karte gehören. Zum Starten muss der Roboter bereit oder angedockt sein.

## Originalprojekt und Mitwirkende

Dies ist ein inoffizieller JONR-Fork von **AndyMuc72**. Die Grundlage ist der [Xiaomi Cloud Map Extractor von Piotr Machowski](https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor). Für andere Modelle findest du die [Originalanleitung und Geräteliste](https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor#supported-devices) direkt dort.

Vielen Dank auch an [moriceh/jonr-vac](https://github.com/moriceh/jonr-vac) und [Maedrawd](https://github.com/Maedrawd/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-jonrp20) für ihre Beiträge zur JONR-Unterstützung.
