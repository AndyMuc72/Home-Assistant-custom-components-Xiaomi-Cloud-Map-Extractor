# JONR P20 Pro: Bedienung in Home Assistant

## Erste Schritte

1. Prüfe, ob Xiaomi Home die Karte anzeigt. Installiere diesen Fork über HACS als Integration, nicht parallel zum Original. Starte Home Assistant neu.
2. Füge unter **Einstellungen → Geräte & Dienste** den Xiaomi Cloud Map Extractor hinzu. Verwende Konto und Region aus Xiaomi Home und wähle den JONR aus.
3. Unter **Dashboard bearbeiten → Karte hinzufügen → Manuell** trägst du Folgendes ein. Prüfe die IDs unter **Entwicklerwerkzeuge → Zustände**.

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

[Installation, Cloud-Anmeldung und Bilder](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor#schnellstart)

## Reinigen und navigieren

Tippe Raumnummern an, wähle Modus und Durchgänge und drücke Start. Erneutes Antippen entfernt einen Raum. Kleine gelbe Zahlen zeigen die Auswahlreihenfolge, Türkis den nächsten geplanten Raum. Die tatsächliche Reihenfolge bestimmt der Roboter.

Mit dem Mausrad oder zwei Fingern zoomen. Bei offenem Schloss die vergrößerte Karte mit der rechten Maustaste oder zwei Fingern verschieben. Das Fadenkreuz zeigt wieder die ganze Karte.

Der Blitz öffnet die Station, das Zahnrad die Einstellungen. Die Akkuanzeige öffnet die Wartungswerte. Setze einen Zähler erst nach dem Austausch zurück.

## Sperrzonen bearbeiten

**Jeweils eine Wand, No-Go-Zone oder Nicht-Wisch-Zone lässt sich nach Bestätigung anlegen, ändern oder löschen.** „Entwurf speichern“ allein sendet nichts an den Roboter. Eine Reinigungszone ist dagegen ein Ziel für einen Reinigungsauftrag.

Öffne **Zahnrad → Karten → Sperrzonen**. Tippe auf eine Sperre oder wähle sie in der Liste. Die rote Linie ist eine virtuelle Wand, die rote Fläche eine No-Go-Zone und die orange Fläche ein Wischverbot.

- Oben links drehen, oben rechts mit X löschen, unten rechts die Größe ändern.
- Ziehe das Objekt zum Verschieben. Weiße Punkte verändern Ecken oder Wandenden.
- H und V richten die Wand oder die längere Rechteckseite aus. Am Kartenrand zuerst zur Mitte verschieben.
- Beispiel: Drücke W, dann V und zweimal Pfeil rechts. Die neue Wand steht senkrecht und ist 10 cm nach rechts versetzt.

## Tastatur

Klicke nach einer Dropdown-Auswahl wieder auf die Karte. Auf dem Mac funktioniert auch die Befehlstaste statt Strg. Am Handy öffnet **Legende** dieselbe Übersicht.

| Taste | Funktion |
|---|---|
| W / N / M | Wand / No-Go-Zone / Wischverbot anlegen |
| Einfg | Gewählten Typ hinzufügen |
| Pfeile | Auswahl um 5 cm verschieben |
| Umschalt + Pfeil | Um 50 cm verschieben |
| R | 90° im Uhrzeigersinn drehen |
| H / V | Waagrecht / senkrecht ausrichten |
| Entf / Rücktaste | Auswahl löschen |
| Strg+Z | Rückgängig |
| Strg+Y / Strg+Umschalt+Z | Wiederholen |
| Strg+S | Entwurf speichern |
| + / − / 0 | Vergrößern / verkleinern / Gesamtansicht |
| Esc | Editor schließen |

## Wo bleibt der Entwurf?

**Entwurf speichern** oder Strg+S speichert in Home Assistant pro Roboter und Karte. Öffne den Editor auf dem anderen Gerät neu. Bei einem Konflikt bleibt der neuere Stand erhalten. **Original laden** verwirft den gemeinsamen Entwurf nach Bestätigung auf allen Geräten. Dabei erscheinen auch lokal gelöschte Wände wieder. Die JSON-Vorschau zeigt geplante Änderungen, sendet aber nichts.

Fehlt der Editor, prüfe die installierte Vorabversion, starte Home Assistant neu und lade das Dashboard neu. Bei veralteter Karte zuerst die Xiaomi-Verbindung prüfen.
