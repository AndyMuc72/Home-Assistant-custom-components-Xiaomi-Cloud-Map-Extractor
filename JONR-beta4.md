# JONR P20 Pro – Beta 4

Automatische Raum-ID und Xiaomi-Name auf der Live-Karte. Das gelbe
Namensschild kennzeichnet den aktuellen Raum bei Status cleaning.
Die Schrift wird bei Platzmangel verkleinert. In engen Räumen bleibt nur
die Nummer; reicht der Platz auch dafür nicht, entfällt das Schild.

Nach HACS-Update Home Assistant neu starten. Keine Dashboard-Änderung nötig.
Optional im bestehenden vacuum-Eintrag auf gleicher Ebene wie host ergänzen:

```yaml
    room_labels:
      enabled: true
      show_id: true
      show_name: true
      font_size: 12
      highlight_current_room: true
```

room_names überschreibt Xiaomi-Namen. Für die Hervorhebung status_entity
auf die vorhandene Roboterentität setzen. Die alte room_names-Zeichnung
wird bei JONR durch room_labels ersetzt. Eigene texts bleiben erhalten.
Zum Wechsel auf Beta 3 vorher room_labels entfernen. Offline getestet.
