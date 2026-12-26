# JONR P20 Pro – Beta 2

Vorabversion für Home Assistant 2026.12. Vorher sichern. Bestehende Kamera
beibehalten. In configuration.yaml vorhandene Listen ergänzen, nicht doppelt
anlegen. status_entity und source an die vorhandene MIoT-Entität anpassen.

```yaml
vacuum:
  - platform: xiaomi_cloud_map_extractor
    name: JONR P20 Pro
    host: !secret xiaomi_vacuum_host
    token: !secret xiaomi_vacuum_token
    status_entity: vacuum.xtl_xm2216_ba60_robot_cleaner

sensor:
  - platform: xiaomi_cloud_map_extractor
    source: vacuum.xtl_xm2216_ba60_robot_cleaner
```

Alternativ die eigene lokale vacuum-Entität als Quelle eintragen. Nach
Konfigurationsprüfung neu starten. Die Sensoren lesen Akku, Fläche (m²)
und Dauer (s). Die Karte fragt bei cleaning/returning alle 3 s, paused 10 s,
docked/idle 60 s ab. Xiaomi kann langsamer liefern. Zeichnung: charger,
vacuum_position und path aktivieren. Der Punkt zeigt die gemeldete Ausrichtung.

Aktionen unter Entwicklerwerkzeuge → Aktionen. Ziel ist die NEUE lokale
vacuum-Entität des Extractors, nicht die MIoT-Quelle. Kamera und lokale
Steuerung benötigen dieselbe Host-Adresse. Werte aus den Attributen room_ids
und zone_bounds der neuen Entität ablesen. Nach Kartenwechsel aktualisieren.

* xiaomi_cloud_map_extractor.clean_room: room_id (ein Schlüssel aus room_ids)
* xiaomi_cloud_map_extractor.clean_zone: x1, y1, x2, y2 (links oben und
  rechts unten im Geräte-Raster, keine Screenshot-Pixel; innerhalb zone_bounds)
* xiaomi_cloud_map_extractor.set_water_level: level = low, mid, high
* vacuum.set_fan_speed: fan_speed = quiet, standard, strong, turbo

Raum und Zone starten echte Fahrten und können laufende Aufgaben ersetzen.
Nur beaufsichtigt aus dem Stillstand testen. Keine grafische Zonenauswahl.
Die Tests liefen mit einer gespeicherten Karte und simulierten Befehlen,
nicht am Gerät. Rückkehr zu Beta 1: sensor-Eintrag und status_entity entfernen.

Grundlage: https://github.com/moriceh/jonr-vac und
https://github.com/Maedrawd/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-jonrp20
