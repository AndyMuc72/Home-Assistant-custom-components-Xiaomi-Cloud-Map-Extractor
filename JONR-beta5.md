# JONR Beta 5

Direktes Update von Beta 3 möglich. HACS aktualisieren und Home Assistant
neu starten. Optional im bestehenden vacuum-Eintrag auf Höhe von host:

```yaml
    room_labels:
      enabled: true
      show_id: true
      show_name: true
      font_size: 9
      color: "#102535"
      background_color: "#F7FBFF"
      highlight_color: "#FFDB58"
      highlight_current_room: true
```

Schriftgröße 6 bis 32, Standard 9 statt 12. Farben als "#RRGGBB".
Bei fehlender Position und bestätigtem Status docked zeigt ein Kreis
mit mittigem Punkt neben dem Blitz den angedockten Roboter symbolisch.
Keine erfundene Position während der Fahrt. charger und vacuum_position
müssen aktiviert sein. Offline getestet.
