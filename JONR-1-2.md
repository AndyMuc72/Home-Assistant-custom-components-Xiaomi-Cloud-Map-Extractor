# JONR P20 Pro 1.2.0

Stabile Ausgabe mit kompakter Karte, Gesten, Stationstasten, Ruhezeiten, Geräteoptionen und gemeinsamer Stoppfunktion. Die Bildentität liefert nun vacuum_position und charger mit den Quellen map, last_known oder unavailable. Im Schlaf kann eine zuletzt bekannte Position grau erscheinen. Der Zwischenspeicher ist flüchtig und kartengebunden. Die Roboterentität meldet integration_version.

GoTo bleibt experimentell. Ohne eigenes Skript startet es eine echte Saugzone und versucht anhand der Cloud-Position zu stoppen. Bei fehlender Position wird die Karte bis zu dreimal abgerufen. Ohne gültige neue Daten startet keine Fahrt. Nur unter Aufsicht testen, bei Bedarf direkt am Gerät stoppen.

Über HACS installieren, Home Assistant neu starten und das Dashboard neu laden. Bestehende Karten bleiben gültig. Nur bei manueller Ressourcenverwaltung das JavaScript-Modul auf `/xcme-jonr.js?v=1.2.0` aktualisieren.
