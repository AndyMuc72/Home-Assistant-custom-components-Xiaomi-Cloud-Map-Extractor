# JONR Beta 3

Beta 2 aktualisieren und Home Assistant neu starten. Bestehende Kamera und
vacuum-Konfiguration bleiben erhalten. JONR-Karte.yaml als manuelle
Dashboard-Karte verwenden. Ein separater Minuten-Sensor ist nicht nötig.

Neue Attribute: current_room_id, current_room_name, current_room_duration
(Sekunden ab erster Beobachtung während der Reinigung), clean_time_minutes,
status_de, station_status_de und cleaning_progress.
Aufenthaltszeit beginnt nach Pause, Neustart oder unbekanntem Raum neu.
Die lokale Entität aktualisiert sich alle 30 Sekunden, die Karte separat.

Optional unter dem vorhandenen vacuum-Plattformeintrag auf Höhe von host:

```yaml
    room_names:
      3: Beispielname
    target_area_m2: 80
```

Werte ersetzen. Das Dashboard zeigt die Nummer; für kurze Namen room_label
durch current_room_name ersetzen. Fortschritt ist eine Schätzung relativ
zur festen Zielfläche, kein Auftragswert. Bei wechselnden Teilflächen
target_area_m2 weglassen. Ohne Ziel oder außerhalb der Reinigung steht dort
ein Strich. Noch nicht auf echter Home-Assistant-Installation getestet.
