# JONR P20 Pro 1.1.0

Enthält die kompakte Bedienleiste, Raum- und Zonenwahl sowie die Wartungs- und Fehleranzeige aus der bisherigen Vorabreihe.

- Schloss: Verschieben freigeben oder sperren. Standard ist gesperrt. Zum Verschieben zuerst hineinzoomen.
- Handy: Mit zwei Fingern zoomen und bei geöffnetem Schloss verschieben.
- PC: Mausrad zum Zoomen, rechte Maustaste zum Verschieben. Fadenkreuz setzt die Ansicht zurück.
- GoTo: Ziel über das Pin-Symbol markieren. Für das Fahren ist ein eigenes kompatibles HA-Skript erforderlich. Ohne Skript bleibt Start gesperrt. Kein automatischer Wechsel zu einer Reinigung.

Nach der Installation Home Assistant neu starten und das Dashboard neu laden. Bei manueller Ressourcenverwaltung das vorhandene Modul auf `/xcme-jonr.js?v=1.1.0` ändern.

```yaml
type: custom:jonr-compact-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
# goto_script: script.jonr_ziel_anfahren
```

Das optionale Skript erhält x und y als absolute JONR-Rasterkoordinaten, map_id und vacuum_entity. Es muss das Ziel selbst prüfen und einen passenden Fahrbefehl ausführen. Der Treiber bietet keinen bestätigten nativen GoTo-Befehl. Die Gesten wurden im Browser mit simulierten Zuständen getestet.
