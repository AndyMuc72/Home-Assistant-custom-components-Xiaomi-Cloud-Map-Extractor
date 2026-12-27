# JONR P20 Pro: experimentelles GoTo

Diese Vorabversion nutzt eine **echte Zonenreinigung**, keine reine Navigation. In HACS die Vorabversion auswählen, Home Assistant neu starten und das Dashboard neu laden. Keine zusätzliche YAML erforderlich. Ein konfiguriertes `goto_script` hat weiterhin Vorrang.

Stecknadel auswählen, freien Zielpunkt antippen und Start drücken. Die Integration fordert eine 60 × 60 cm große Saugzone mit leiser Stufe an. Sie versucht bei ungefähr 30 cm Abstand, fehlender Position oder nach fünf Minuten zu stoppen und Modus und Saugleistung wiederherzustellen. Die Karte wird während der Fahrt in einem Zielintervall von zwei Sekunden abgefragt. Xiaomi kann Daten verzögert liefern.

Nur unter Aufsicht testen. Nicht gleichzeitig über andere Apps steuern. Bei Ausfall von Home Assistant, Netzwerk oder Cloud sind Stopp und Wiederherstellung nicht garantiert. Der Roboter kann saugen oder selbstständig zurückfahren. Bei Bedarf direkt am Gerät stoppen. Noch nicht am realen Gerät geprüft.
