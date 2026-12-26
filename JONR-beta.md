# JONR P20 Pro: HACS-Testversion

Bestehende camera-Konfiguration beibehalten. Optional in configuration.yaml
ergänzen (bei vorhandenem vacuum-Schlüssel nur den Listeneintrag hinzufügen):

```yaml
vacuum:
  - platform: xiaomi_cloud_map_extractor
    host: !secret xiaomi_vacuum_host
    token: !secret xiaomi_vacuum_token
```

Konfiguration prüfen und Home Assistant neu starten. Lokale Steuerung:
Start, Pause, Stopp, Rückkehr und Orten. Statuswerte als Attribute.
Nur für xtl.vacuum.xm2216. Keine zweite Cloud-Anmeldung erforderlich.
Keine separate Dashboard-Karte oder Stationssteuerung in dieser Beta.
Koordinaten nach Maedrawd angepasst. Noch nicht am Gerät getestet.
Vorher Backup erstellen. Zum Rückwechsel den neuen Listeneintrag entfernen
und die bisherige HACS-Version erneut herunterladen.

Lokaler Client: https://github.com/moriceh/jonr-vac
Koordinaten: https://github.com/Maedrawd/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-jonrp20
