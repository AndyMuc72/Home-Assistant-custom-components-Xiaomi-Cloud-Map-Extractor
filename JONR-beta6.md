# JONR Beta 6

Vorabversion. Vor dem Update sichern. Im vorhandenen vacuum-Eintrag unter
room_labels ergänzen (nicht unter camera):

```yaml
    room_labels:
      enabled: true
      interactive: true
```

Das schaltet die eingebrannten Raumtexte ab, auch in anderen Ansichten.
Nach HACS-Update Home Assistant neu starten. Im Dashboard unter Ressourcen
einmal /xcme-jonr.js?v=6 als JavaScript-Modul hinzufügen. Dashboard neu laden.
Manuelle Karte:

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

Die Bild-Entität und die lokale YAML-Steuerung müssen denselben Roboter
und dieselbe aktive Karte verwenden. Die Raumnummern wählen Räume aus.
Namen per Hover, Tastaturfokus oder globalem Schalter. Auf kleinen Displays
steht zusätzlich die Raumliste bereit. Start sendet einen echten Auftrag.
Ein gemeinsamer Modus pro Auswahl, Reihenfolge der Ausführung geräteabhängig.
Ein Moduswechsel kann auch bei abgebrochenem Start bestehen bleiben.
Keine automatische Wiederholung bei Fehlern. Erste Fahrt beaufsichtigen.
Offline getestet, nicht am Gerät. Für Rückkehr zu Beta 5 interactive entfernen.
