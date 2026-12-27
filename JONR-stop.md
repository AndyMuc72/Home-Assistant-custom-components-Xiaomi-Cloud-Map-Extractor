# JONR: Gemeinsamer Stopp

Der Stoppknopf und die Aktion `vacuum.stop` der JONR-Entität beenden Roboteraufträge und fordern bei erkanntem Stationsbetrieb auch das Ende der Moppwäsche, Trocknung oder Staubabsaugung an. Dauerhafte Einstellungen bleiben unverändert. Keine automatische Weiterfahrt. Externe Skripte und Zeitpläne werden nicht deaktiviert.

Nach der Installation Home Assistant neu starten und das Dashboard neu laden. Bei manueller Verwaltung das Modul auf `/xcme-jonr.js?v=1.1.1-beta.6` aktualisieren.

Mit simulierten Zuständen getestet. Bei fehlender Verbindung direkt am Gerät stoppen.
