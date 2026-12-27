# JONR 1.0 Beta 2

HACS: Vorabversion installieren, Home Assistant neu starten und das Dashboard neu laden. Bei manueller Ressourcenverwaltung das Modul auf `/xcme-jonr.js?v=1.0.0-beta.2` aktualisieren.

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

Räume, alle Räume oder Zone wählen. Zone mit zwei Klicks oder durch Aufziehen markieren. Die Fläche verschiebt das Rechteck, die vier Ecken ändern seine Größe. Die Karte selbst bleibt fest. Der Durchgangsknopf wechselt zwischen 1× und 2× (Geräteprofil). Erst Start sendet den Reinigungsauftrag. Saugleistung und Wasser ändern sich sofort.

Fehler von Station und Roboter erscheinen getrennt von Wartungshinweisen ab 15 % Restlebensdauer. Unbekannte Fehlercodes werden als Nummer angezeigt.

Experimentell: Zonen und Durchgänge bitte zunächst unter Aufsicht prüfen.
