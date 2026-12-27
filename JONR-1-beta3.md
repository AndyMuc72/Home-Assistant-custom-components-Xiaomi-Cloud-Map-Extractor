# JONR 1.0 Beta 3

Kompakte Leiste: Bereich, Modus, Durchgänge und Start in einer Reihe. Pause/Fortsetzen, Stopp, Station, Saugleistung und Wasser in der hellblauen Symbolleiste. Die Raumliste erscheint nur auf Wunsch im Bereichsmenü.

In HACS die Vorabversion v1.0.0-beta.3 auswählen, Home Assistant neu starten und das Dashboard neu laden. Bei manueller Ressourcenverwaltung das bisherige JavaScript-Modul durch `/xcme-jonr.js?v=1.0.0-beta.3` ersetzen.

```yaml
type: custom:jonr-compact-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

Der bisherige Typ `custom:jonr-room-card` bleibt unterstützt.
