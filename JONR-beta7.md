# JONR Beta 7 – Dashboard-Korrektur

Behebt den Fehler „this.layout is not a function“ nach der ersten
Vorschau und bei Aktualisierungen in Home Assistant. Keine Änderung
an den Fahrbefehlen.

Nach HACS-Update Home Assistant neu starten. Bestehende Dashboard-Ressource
auf /xcme-jonr.js?v=7 ändern (JavaScript-Modul), nicht doppelt hinzufügen.
Dashboard vollständig neu laden. Unter vacuum → room_labels muss
interactive: true gesetzt sein, um statische Beschriftungen abzuschalten.
Dies ist jetzt auch der Standard beim Start vor dem Laden der YAML-Steuerung.
Für die frühere statische Darstellung explizit interactive: false setzen.
