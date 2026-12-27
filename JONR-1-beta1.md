# JONR 1.0 Beta 1

Vorabversion auf Basis von 1.0.1. In HACS die Vorabversion auswählen, Home Assistant neu starten und das Dashboard neu laden. Bei manueller Ressourcenverwaltung das vorhandene Modul auf `/xcme-jonr.js?v=1.0.0-beta.1` ändern.

Im Dashboard als manuelle Karte einfügen:

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

Raumnummern antippen oder „Zone“ wählen und zwei gegenüberliegende Ecken markieren. Mit einem weiteren Klick beginnt ein neues Rechteck. „Zone“ erneut drücken für Räume. Zoom ist zentriert, ohne Verschieben. Die Fahrspur ist dezenter.

Modus und Durchgänge gelten ab Start. Saugleistung und Wasser werden sofort geändert. Pause, Fortsetzen, Stopp und Rückkehr hängen vom Roboterstatus ab.

Experimentell: Zonen und Durchgänge wurden nicht am realen Gerät geprüft. Erste Zone unter Aufsicht testen. Bei fehlender Kartengeometrie bleibt die Zonenwahl deaktiviert.
