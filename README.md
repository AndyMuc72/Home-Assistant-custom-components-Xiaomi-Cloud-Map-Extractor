# JONR P20 Pro für Home Assistant

### 1.7.0-beta.2: Teppiche und Wischpads

Unter Robby: Teppich-Boost, Teppiche zuerst und Teppiche zweimal. Die Halterdiagnose meldet Fehler, keine bestätigte Montage oder Hubhöhe. [Demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.2/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.2/carpet.mp4) · [Wiki](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/wiki/Teppiche)

<img width="220" src="docs/beta172/carpet.png" alt="Teppichoptionen">

### Vorschau 1.7.0-beta.1: Kartenverwaltung

Über den Kartennamen links oben: Karten abrufen, Kartenbild herunterladen und HA-Raumprofile pro Karte sichern oder zurückspielen. **Karte laden** wechselt am Dock zur gespeicherten Xiaomi-Karte. Ungespeicherte Karten können dabei verloren gehen. Kein vollständiges Kartenbackup. [Demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.1/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.1/maps.mp4) · [Wiki](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/wiki/Kartenverwaltung)

<img width="220" src="docs/beta170/maps.png" alt="Kartenverwaltung">

**1.6.0 · Stabile Version**: Funktionsstand der 1.6.0-beta.5. Im Kalender wiederkehrende Reinigungen verwalten, kopieren und sofort starten. Der Sofortstart löst nach Bestätigung eine echte Reinigung aus. Raumprofile über die Raumnummer einblenden und per Klick auf das Profil bearbeiten. Die aktive Zone bleibt auch in Pausen sichtbar. Beim Reinigen entfällt der grüne Ring. Die Profilübertragung an Xiaomi bleibt experimentell, die Fernbedienung ausgeblendet. Nach dem Update Home Assistant neu starten und das Dashboard neu laden.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0/jonr.mp4)

<img width="220" src="docs/stable160/profile.png" alt="profile"> <img width="220" src="docs/stable160/calendar.png" alt="calendar"> <img width="220" src="docs/stable160/wischen.png" alt="wischen">

## Versionsverlauf

**1.6.0-beta.5**: Das gestrichelte Rechteck bleibt während der Zonenreinigung und in Pausen sichtbar. Beim Saugen, Wischen und kombinierten Reinigen erscheint das Robotersymbol ohne grünen Ring.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.5/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.5/zone.mp4)

<img width="220" src="docs/beta165/saugen.png" alt="saugen"> <img width="220" src="docs/beta165/pause.png" alt="pause"> <img width="220" src="docs/beta165/wischen.png" alt="wischen">

**1.6.0-beta.4**: Mit der Maus über eine Raumnummer fahren, um Name und Reinigungsprofil einzublenden. Das funktioniert auch bei ausgeschaltetem „Profile auf Karte“. Ein Klick auf das Profil öffnet den Editor für diesen Raum. Ein Klick auf die Nummer wählt den Raum zur Reinigung aus.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.4/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.4/raumprofile.mp4)

<img width="240" src="docs/beta164/hover.png" alt="hover"> <img width="240" src="docs/beta164/editor.png" alt="editor">

**1.6.0-beta.3**: Im Kartenmenü „Profile auf Karte“ einschalten. Tippe auf die Profilzeile unter der Raumnummer, um diesen Raum zu bearbeiten. Die Nummer selbst wählt den Raum zur Reinigung aus. Neben Saugstufe und Wasser zeigt das Linienmuster die Route (Schnell, Täglich oder Gründlich). ×1 oder ×2 gibt die Durchgänge an.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.3/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.3/raumprofile.mp4)

<img width="240" src="docs/beta163/compact.png" alt="compact"> <img width="240" src="docs/beta163/editor.png" alt="editor">

**1.6.0-beta.2**: Im Kalender startet das Play-Symbol nach Bestätigung eine echte Reinigung, auch bei deaktiviertem Plan. Der nächste Termin bleibt unverändert. Ruhezeit, Kartenprüfung, freie Station und mindestens 20 % Akku gelten weiterhin. Das Kopiersymbol öffnet eine deaktivierte Kopie mit derselben Raumfolge. Uhrzeit anpassen, bei Bedarf aktivieren und speichern. Flaggen stehen jetzt auch in den Auswahllisten für Sprache und Stimme.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.2/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.2/zeitplaene.mp4)

<img width="220" src="docs/beta162/liste.png" alt="liste"> <img width="220" src="docs/beta162/kopie.png" alt="kopie"> <img width="220" src="docs/beta162/voice.png" alt="voice">

**1.6.0-beta.1 · Zeitpläne**: Kalender unten → Neuer Zeitplan. Name, Uhrzeit und Wochentage festlegen. Räume in Fahrreihenfolge antippen. Gemeinsamen Modus und Durchgänge oder „Raumprofile verwenden“ wählen (experimentell: überträgt beim Start die aktuellen Profile an Xiaomi, bei fehlendem Profil die Standardwerte). Aktivieren und speichern. Zum Bearbeiten den Namen antippen. Unter **Brunnwart → Profile auf Karte** die Profilanzeige umschalten.

Home Assistant speichert bis zu 20 Pläne je Roboter und startet sie nach seiner lokalen Uhrzeit, auch bei geschlossenem Dashboard. Nur angedockt mit mindestens 20 % Akku und aktueller passender Karte. Ruhezeit, laufende Aufträge und Fehler verhindern den Start. Ausgefallene Termine werden nicht nachgeholt. „Start gesendet“ bestätigt nicht den Abschluss. Xiaomi-Zeitpläne laufen unabhängig.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.1/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.1/zeitplaene.mp4)

<img width="220" src="docs/beta160/liste.png" alt="liste"> <img width="220" src="docs/beta160/editor.png" alt="editor"> <img width="220" src="docs/beta160/karte.png" alt="karte">

**Beta 22:** Raum lange drücken oder rechts anklicken, Profil und Route speichern. Beim Start **Raumprofile verwenden** wählen und die Übertragung an Xiaomi bestätigen. Diese experimentelle Funktion kann dort gespeicherte Einstellungen der ausgewählten Räume ersetzen. Ohne Profil gilt Saugen & Wischen, Standard, Mittel, 1×, Täglich. „Reinigung starten“ nutzt gemeinsame Werte. Die Reihenfolge bleibt bei der Moppwäsche sichtbar. Bei Bewegung wird die Live-Karte häufiger abgefragt.

**1.5.3-beta.26** · Raum lange drücken oder rechts anklicken. Modus, Durchgänge, Saugstufe, Wasser und Route einstellen. Unter **Profil auch anwenden auf** weitere Räume auswählen und speichern. Die Profile liegen in Home Assistant. Namen, Farben und Symbole der Zielräume bleiben erhalten. **Profile auf Karte** zeigt die Stufen und Durchgänge. Beim Start **Raumprofile verwenden** ausdrücklich bestätigen (experimentelle Übertragung an Xiaomi).

Nur die aktuelle Nummer in der Kopfzeile pulsiert. Auf der Karte bleibt sie ausgeblendet. Der grüne Ring kennzeichnet eine gemeldete Live-Position. Die Fernbedienung ist vorerst ausgeblendet, da beim Fahren eine neue Karte entstehen kann.

[Offline demo](docs/beta26/demo.html) · [Video](docs/beta26/profile.mp4)

<img src="docs/beta26/live.png" width="270" alt="Live"> <img src="docs/beta26/editor.png" width="270" alt="Editor">

<img src="docs/beta22/moppwaesche.png" width="300" alt="Moppwäsche mit Reihenfolge"> <img src="docs/beta22/profile.png" width="300" alt="Profilstart">

**Beta 21:** Unter Räume > Letzter Auftrag lädt die Karte die letzte gesendete Raumauswahl samt Reihenfolge und Einstellungen. „Noch nicht besucht“ lässt beobachtete Räume aus, auch bei bloßer Durchfahrt. Vor dem Start prüfen. Die Auswahl allein löst keine Fahrt aus.

Raumnummer lange drücken oder rechts anklicken, Raumprofil einstellen und speichern. Unterschiedliche Profile erfordern gemeinsame Werte je Auftrag. Beim Wechsel wartet die neue Reinigung auf den Bereitschaftsstatus. „Fortsetzen“ führt eine bestätigte Pause weiter.

<img src="docs/beta21/auftrag.png" width="300" alt="Auftrag auswählen"> <img src="docs/beta21/profil.png" width="300" alt="Raumprofil">

**Beta 20:** Fernsteuerung > Diagnose zeigt Kartenabgleich, Roboter und Station. „Unbekannt“ bedeutet fehlende aktuelle Daten, nicht zwingend einen Ortungsfehler. `jonr_position_history` der Live-Karte enthält bis zu fünf unterschiedliche Positionen pro Karten-ID mit Empfangszeit. Nur Diagnose, keine Navigation. Der Speicher wird beim Neuladen geleert; der HA-Recorder kann ältere Attribute aufbewahren.

**Beta 19:** Die Kopfzeile zeigt „Laden“ oder „Geladen“. Eine laufende Statusabfrage blockiert die Fernsteuerung nicht mehr. Hängt die Rückfahrt fest, zuerst in Xiaomi Home stoppen. Nach manueller Fahrt kann weiterhin eine Teilkarte erscheinen. Vor der Reinigung die aktive Karte prüfen.

## Dashboard in 8 Sprachen

**🇩🇪 Deutsch · 🇬🇧 English · 🇫🇷 Français · 🇺🇦 Українська · 🇨🇳 简体中文 · 🇷🇺 Русский · 🇪🇸 Español · 🇵🇹 Português**

Das Sprachsymbol neben dem Zahnrad öffnet die Auswahl. Die Karte speichert deine Sprache pro Browser und Roboter. Die Roboterstimme bleibt unverändert.

[English installation and user guide](README.en.md)

**Schnellzugriff:** Tippe links neben dem Zahnrad auf das Übersetzungssymbol. Die aktive Sprache ist grün mit Häkchen markiert. Nach der Auswahl schließt sich das Menü.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/sprachen.png" width="360" alt="Sprachwahl / Language menu">

Alternativ findest du die Auswahl unter **Roboter → Sprache**. Einzelne Meldungen, Hilfetexte und Geräteinformationen bleiben auf Deutsch.

[JONR-Wiki: Bedienung, Sperrzonen und Tastenkürzel](docs/jonr/Wiki.md)

**[Simulation starten](https://andymuc72.github.io/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/)** · [Video ansehen (44 Sekunden)](https://andymuc72.github.io/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/video.html) · [20 Screenshots zum Ablauf](docs/jonr/simulation/README.md)

Probiere die Karte ohne Anmeldung und ohne Roboter aus: Tippe auf **7**, dann auf **4** und auf **Start**. Die Demo zeigt die Fahrt im Zeitraffer mit Beispieldaten. Sie sendet keine Befehle an Geräte.

<a href="https://andymuc72.github.io/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/"><img src="docs/jonr/simulation/fahrt.png" width="31%" alt="Simulation starten"></a> <a href="https://andymuc72.github.io/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/video.html"><img src="docs/jonr/simulation/waschen.png" width="31%" alt="Video ansehen"></a> <a href="docs/jonr/simulation/README.md"><img src="docs/jonr/simulation/fortschritt.png" width="31%" alt="Bildergalerie öffnen"></a>

Mit dieser Erweiterung siehst du die Live-Karte deines **JONR P20 Pro** (`xtl.vacuum.xm2216`) und kannst einzelne Räume direkt im Dashboard zur Reinigung auswählen. Die Karte kommt aus der Xiaomi Cloud, die Steuerung läuft über dein lokales Netzwerk.

[Stabile Ausgabe herunterladen](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/latest) · [Alle Veröffentlichungen und Vorabversionen](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases)

**Zum Herunterladen:** [Offline-Demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/raw/refs/heads/master/docs/jonr/demo.html) · [MP4-Video](docs/jonr/simulation/jonr.mp4)

## Schnellstart

1. **Xiaomi Home prüfen:** Der JONR P20 Pro muss online sein und seine Karte in der App anzeigen.
2. **[Über HACS installieren](#installation-über-hacs):** Dieses Repository als benutzerdefinierte Integration hinzufügen, herunterladen und Home Assistant neu starten. Nicht parallel zum Original installieren.
3. **[Mit Xiaomi verbinden](#mit-der-xiaomi-cloud-verbinden):** Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **Xiaomi Cloud Map Extractor** suchen. Mit dem Konto und der Region aus der App anmelden und den Roboter auswählen.
4. **Dashboard öffnen:** **Bearbeiten → Karte hinzufügen → Manuell** wählen und dieses Beispiel einfügen:

   ```yaml
   type: custom:jonr-room-card
   entity: vacuum.jonr_p20_pro
   image: image.jonr_p20_pro_live_map
   ```

   Falls deine Entitäten anders heißen, findest du ihre IDs unter **Entwicklerwerkzeuge → Zustände**. Passe die beiden IDs an und speichere die Karte.
5. **Erste Reinigung:** Eine Raumnummer antippen, den Reinigungsmodus wählen und **Start** drücken.

**Schon installiert?** In HACS die Integration aktualisieren, Home Assistant neu starten und das Dashboard neu laden. Die bestehende Karte kannst du behalten.

## Die Karte im Dashboard

- **Reihenfolge:** Kleine gelbe Zahlen zeigen die Auswahlreihenfolge. Türkis markiert den nächsten geplanten Raum. Die tatsächliche Fahrfolge kann abweichen. Beim Reinigen verschwinden beide Ziffern im aktuellen Raum.
- **Station:** Tippe auf den Blitz im Grundriss, um die Station zu bedienen. Ein pulsierender Ring zeigt Aktivität oder einen Stationsfehler an. Stopp kann auch eine laufende Reinigung beenden.
- **Wartung:** Tippe auf den Akku. Restwerte über 30 % erscheinen grün, von 11 bis 30 % orange und bis 10 % rot. Gerätefehler werden separat hervorgehoben.
- **Zähler zurücksetzen:** Nach dem Austausch rechts neben Filter, Hauptbürste, Seitenbürste, Mopps oder Staubbeutel auf den kreisförmigen Pfeil tippen und bestätigen. Nur vom Roboter gemeldete Zähler haben diese Schaltfläche. Der angezeigte Wert kommt vom Gerät und kann sich zeitverzögert ändern.

**[Bildergalerie: alle Menüs und Einstellungen](docs/jonr/menues/README.md)** · Tippe auf Akku, Fläche oder Dauer, um weitere Statistiken zu sehen.

<a href="docs/jonr/menues/README.md"><img src="docs/jonr/menues/station.png" width="47%" alt="Station mit vier Einstellungsreitern"> <img src="docs/jonr/menues/area.png" width="47%" alt="Statistik zur gereinigten Fläche"></a>

<img src="docs/jonr/karte.png" width="45%" alt="JONR Live-Karte mit nummerierten Räumen"> <img src="docs/jonr/auswahl.png" width="45%" alt="Raumauswahl für die Reinigung von Wohnzimmer und Küche">

*Links die Übersicht, rechts die Raumauswahl. Die Bilder verwenden einen Beispielgrundriss und simulierte Werte. Die Bedienleiste kann je nach Installation abweichen.*

- **Räume auswählen:** Tippe auf die Raumnummern. Ein zweiter Tipp entfernt den Raum wieder. Mit der Maus über einer Nummer siehst du den Namen, mit **Namen** alle Beschriftungen.
- **Reinigung starten:** Wähle Saugen, Wischen, beides gleichzeitig oder erst Saugen und dann Wischen. Der Modus gilt für alle ausgewählten Räume. Die Reihenfolge bestimmt der Roboter.
- **Fahrt verfolgen:** Die Karte zeigt Roboter und Ladestation. Die Fahrspur erscheint, wenn Xiaomi Streckendaten liefert. Akku, Fläche und Dauer stehen unter der Karte.

### Zonen und kompakte Steuerung (falls verfügbar)

Wähle **Zone** und ziehe ein Rechteck auf oder tippe zwei gegenüberliegende Ecken an. Ziehe die Fläche zum Verschieben oder die Ecken zum Ändern der Größe. Mit **1× / 2×** wechselst du die Durchgänge. Erst **Start** sendet den Reinigungsauftrag. Bitte teste die erste Zone unter Aufsicht.

Über die Symbolleiste kannst du pausieren, stoppen, zur Station zurückkehren sowie Saugleistung und Wasser direkt ändern. Unter der Leiste stehen Fehler von Roboter und Station sowie Wartungshinweise ab 15 % Restlebensdauer.

### Einstellungen über das Zahnrad

Das Zahnrad öffnet die Einstellungen mit „Station“. Erneutes Tippen auf den aktiven Tab klappt nur den Inhalt ein. Die Tab-Leiste bleibt sichtbar.

**Kopfzeile:** Der grüne Kreis steht für den aktuellen Raum, Orange für den nächsten geplanten. Die Liste rückt automatisch nach und zeigt nur ganze Nummern, die in eine Zeile passen. Mit der Maus über einer Nummer siehst du den Raumnamen. Bei extern gestarteten Fahrten kennt die Karte unter Umständen nur den aktuellen Raum. Ventilator und Tropfen zeigen die passenden Stufen. „Saugen → Wischen“ bedeutet nacheinander, „Saugen & Wischen“ gleichzeitig.

**Nach der Reinigung:** Wenn Home Assistant die Reinigung beobachtet hat und an der Station einen erhöhten Reinigungszähler erkennt, erscheint eine Meldung unter **Benachrichtigungen**. Bei erkanntem Wischbetrieb erinnert sie ans Leeren des Schmutzwassertanks. Grundlage ist der Betriebsmodus, keine Messung des Wasserverbrauchs. Dafür muss die Karte nicht geöffnet sein.

**Einstellungen > Roboter > Systemmeldungen nach Reinigung** schaltet nur diese Meldungen ein oder aus. Bei aktiver Ruhezeit wartet Home Assistant bis zur ersten erfolgreichen Statusabfrage nach ihrem Ende (Ortszeit von Home Assistant). Mehrere Abschlüsse werden zusammengefasst. Das Ausschalten verwirft wartende Meldungen.

**Robby:** Oben rechts öffnet der Robotername direkt den Tab „Roboter“. Grün bedeutet Reinigung, Hellblau angedockt, Orange Stationsbetrieb, Rot Fehler und Grau nicht erreichbar. Andere Zustände erscheinen weiß. Mit `name: Robby` kannst du den Namen in der Karten-YAML ändern.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/roboter.png" width="360" alt="Robotereinstellungen mit Schalter für Abschlussmeldungen">

**Fehlende Live-Karte:** Die graue Schatzkarte hält die Fläche frei, bis wieder aktuelle Daten vorliegen. Fernsteuerung → Diagnose zeigt die letzten zehn im offenen Fenster beobachteten Änderungen mit Uhrzeit, Status, Karten-IDs, Rahmen und Raumzahl. Die Liste bleibt lokal bis zum Neuladen. Ein anderer Rahmen allein beweist keine neue gespeicherte Karte.

**Fernsteuerung und Punktreinigung (experimentell):** Fenster an der Kopfzeile ziehen. Die Position wird pro Browser und Roboter gespeichert. Loslassen stoppt die Bewegung. Roter Stopp oder Schließen nach einer Fahrt fordert zusätzlich das Ende der Fernsteuerung an. Die Zielscheibe startet nach Bestätigung, Modusende und einer Sekunde Wartezeit eine echte Punktreinigung. Nur im Standby außerhalb der Station mit mindestens 20 % Akku und passender Live-Karte verfügbar. Ein Wechsel der Live-ID sperrt weitere Fahrbefehle. Das verhindert keine Neukartierung.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/spot.png" width="320" alt="Spot Cleanup">

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/platzhalter.png" width="320" alt="Live map placeholder">

**Kartenverwaltung:** Tippe oben links auf den Kartennamen. Grün markiert die aktive Etage. Öffne Sperrzonen, Raumgestaltung oder Reihenfolge. Kartendetails zeigen beide Karten-IDs. Stockwerke wechselst du in Xiaomi Home.

**Kartierung (experimentell):** Wähle unter Kartierung die Schnellkartierung oder Kartierung mit Reinigung. Voraussetzung: angedockt, freie Station, kein Fehler und mindestens 20 % Akku. **Die aktive Karte kann ersetzt werden.** Prüfe zuerst in Xiaomi Home Karte und Stockwerkmodus. Erst bei freier Fahrbahn bestätigen. Bei ausbleibender Bestätigung nicht erneut starten, sondern Xiaomi Home prüfen. Der rote Fernsteuerungsstopp wartet nicht auf laufende Statusabfragen. Netzwerkverzögerungen bleiben möglich.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/kartierung.png" width="320" alt="Kartierung und Schnellkartierung">

**Robby** öffnet die Robotereinstellungen direkt. Eine Überschrift oberhalb der Karte kannst du im Dashboard entfernen. Ziehe die transparente Fernsteuerung an der Kopfzeile. Nach dem Ausparken zeigt **Diagnose** Status, Station, Live-ID, Roboter-ID und Etage.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/kartenverwaltung.png" width="42%" alt="Maps"> <img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/kartendetails.png" width="42%" alt="Map IDs">

**Kartenname:** Ein eigener Name hat Vorrang vor dem Xiaomi-Namen. Um wieder den Namen aus Xiaomi Home zu sehen, leere das Namensfeld und tippe auf „Benennen“. Ohne verfügbaren Namen zeigt die Karte ihre Nummer. Die Integration liest das Xiaomi-Kartenverzeichnis bei Kartenwechsel und nach erfolgreichem Abruf etwa alle zehn Minuten.

**Stockwerke:** Tippe links oben auf den Kartennamen. Home Assistant merkt sich die seit der Installation erkannten Karten-IDs pro Roboter. Wähle eine davon zum Benennen, etwa „Brunnwart“. Der Name gilt nur in Home Assistant. Zum Wechseln der aktiven Etage verwende Xiaomi Home und warte auf die aktualisierte Live-Karte. Räume und Sperrzonen bearbeitest du nur auf der aktiven Karte.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/stockwerke.png" width="47%" alt="Stockwerke in der Simulation"> <img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/ruhezeit.png" width="47%" alt="Schalter für Abschlussmeldungen">

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/fahrt.png" width="42%" alt="Simulation: aktuelle und nächste Raumnummer"> <img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/pause.png" width="42%" alt="Simulation: pausierte Reinigung">

Ein Klick oder Tipp außerhalb schließt das Pop-up. Im Sperrzonen-Editor kannst du bei ungespeicherten Änderungen das Verwerfen abbrechen und weiterarbeiten. Der rote Hinweis unter „Sperrzonen“ erinnert daran, dass du jeweils nur eine Änderung übertragen kannst.

Zum Verschieben der Hauptkarte zuerst hineinzoomen und das Schloss öffnen. Halte die rechte Maustaste auf der Kartenfläche gedrückt und ziehe. Beim Loslassen erscheint kein Kontextmenü. Ein Rechtsklick auf eine Raumnummer öffnet weiterhin die Raumeinstellungen.

Das kleine **Zzz** am Ventilator zeigt die Stufe „Leise“ an. Beispiel aus der Simulation:

![Bedienleiste mit leiser Saugleistung](https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/menues/leise.png)

Im Sperrzonen-Editor kannst du pro Übertragung eine Wand oder Zone ändern. Solange eine Änderung offen ist, bleibt „Hinzufügen“ deaktiviert. Sende die Änderung an den Roboter oder mache sie rückgängig, bevor du ein weiteres Objekt hinzufügst. Das Speichern eines Entwurfs allein ändert nichts am Roboter.

Beim Trocknen zeigt die Kopfzeile die geschätzte Restzeit in Minuten, wenn Home Assistant den Start erkannt hat und die eingestellte Trockenzeit kennt. Nach einem Neustart während der Trocknung entfällt die Schätzung für diesen Durchgang.

Tropfen und Ventilator sind je nach Stufe leer, halb oder ganz gefüllt. Bei Turbo ist der Ventilator rötlich und hat seitliche Bögen.

Die Symbole zeigen die gewählte Stufe sofort an. Solange die Bestätigung aussteht, siehst du das beim Überfahren mit der Maus. Bei einem Fehler oder nach 40 Sekunden ohne Bestätigung erscheint wieder die zuletzt gemeldete Stufe.

Der Füllstand von Ventilator und Tropfen zeigt Saugleistung und Wassermenge. Vor dem Start einer Raum- oder Zonenreinigung kannst du niedrige Stufen prüfen und ändern oder direkt bestätigen. Der Hinweis für „Leise“ erscheint nur beim Saugen außerhalb der aktiven Ruhezeit, der für niedrige Wassermenge immer.

Neben **Einstellungen** zeigt die Karte den Versandstatus: Grau beim Senden, Grün nach erfolgreicher Übermittlung und Rot bei einem Fehler. Ob die Station tatsächlich arbeitet, erkennst du am aktiven Symbol und am pulsierenden Ring auf der Karte. Bei reduzierten Bewegungen bleibt der Ring statisch.

Das Zahnrad öffnet ein Pop-up über der Bedienleiste. Es startet immer mit **Station**, damit Entleeren, Trocknen und Waschen sofort erreichbar sind. Die vier Reiter bleiben beim Wechsel unten an derselben Stelle. Nicht gemeldete Einstellungen bleiben deaktiviert.

| Bereich | Einstellungen |
| --- | --- |
| Station | Waschintervall, automatische Trocknung, Trockenzeit und automatisches Entleeren |
| Roboter | Teppichstrategie, Wischen bis zum Rand, Reinigung fortsetzen, Nicht stören, Kindersicherung, Stimme und Lautstärke |
| Kartenanzeige | Quadratmeter oder Quadratfuß, lokal im Browser gespeichert |

Für den Sprachwechsel muss der Roboter das Sprachpaket unterstützen. Die Raumnummern bleiben bei unverändertem Grundriss an ihrem Platz. Während der Reinigung verschwindet die Nummer des aktuellen Raums. Beim Raumwechsel erscheint sie wieder.

**Station bedienen:** Bei angedocktem Roboter und freier Station unter **Zahnrad → Station** auf **Entleeren**, **Trocknen** oder **Waschen** tippen. Das Symbol wird grün, sobald die Station den Vorgang meldet. Nochmaliges Tippen auf das grüne Symbol sendet denselben Befehl wie **Stopp**. Das kann auch eine gleichzeitig laufende Reinigung beenden.

**Nicht stören:** Stelle unter dem Schalter die Zeiten **Von** und **Bis** ein, auch über Mitternacht. Mit dem Häkchen überträgst du das Zeitfenster. Der Schalter aktiviert es separat. Wenn der Roboter keinen Zeitplan liefert, bleiben die Felder gesperrt.

### Zoom und Verschieben

<img src="docs/jonr/menues/zoom.png" width="360" alt="Vergrößerte Karte mit Bedienhinweis am offenen Schloss">

1. **Zoomen:** Bewege den Mauszeiger über die Karte und drehe das Mausrad. Auf dem Handy ziehst du zwei Finger auseinander oder zusammen. Alternativ nutzt du die Lupen mit **+** und **−**. Die Karte lässt sich bis auf das Vierfache vergrößern.
2. **Verschieben:** Erst nach dem Vergrößern gibt es Platz zum Verschieben. Bei offenem Schloss hältst du die rechte Maustaste gedrückt und ziehst die Karte. Auf dem Handy bewegst du zwei Finger gemeinsam in dieselbe Richtung.
3. **Sperren:** Tippe auf das Schloss, um das Verschieben zu sperren oder wieder zu erlauben. Zoomen bleibt möglich. Am PC zeigt der Mauszeiger über dem offenen Schloss einen Hinweis.
4. **Zurück zur Übersicht:** Tippe auf das Fadenkreuz neben dem Schloss.

Im kompakten Mobil-Layout ist das Schloss anfangs offen. Wische mit einem Finger vertikal über die Karte, um das Dashboard zu scrollen. Für eine Zone tippe zwei gegenüberliegende Ecken an. Das Etikett rechts neben dem Status schaltet die Raumnamen um. Akku, Fläche und Dauer stehen mit Symbolen in einer Zeile unter dem Bild.

### Positionsdaten

**Position fehlt?** Die Bildentität zeigt `vacuum_position`, `charger` und die zugehörigen Quellen `vacuum_position_source` und `charger_source`. `map` steht für Kartendaten, `last_known` für die letzte bekannte Position und `unavailable` für fehlende Daten. Im Schlaf kann die letzte Position bis zu 15 Minuten grau erscheinen. Prüfe die geladene Integration über `integration_version` der Roboterentität.

## Installation über HACS

**Vor dem Wechsel:** Erstelle eine Sicherung. Diese Version und das Original verwenden denselben Integrationsordner. Installiere sie nicht parallel.

1. Öffne in HACS das Menü **Benutzerdefinierte Repositories**. Füge diese Adresse als **Integration** hinzu:

   ```text
   https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor
   ```

2. Suche nach **Xiaomi Cloud Map Extractor** von **AndyMuc72**. Installiere die Integration und starte Home Assistant neu. Prüfe für optionale Funktionen die [Hinweise zu den Veröffentlichungen](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases).

**Kartenverwaltung:** Neue Karten anlegen, Stockwerke wechseln und Räume bearbeiten oder benennen kannst du in Xiaomi Home. Für die Reinigung in Home Assistant warte, bis die Live-Karte den gewünschten Grundriss zeigt.

### Fernsteuerung und Sperrzonen (Beta)

Das Gamepad neben dem Zahnrad öffnet das Steuerkreuz. Nur unter Aufsicht auf freier Fläche verwenden. Der Roboter muss außerhalb der Station im Standby sein. Ein Tipp bewegt ihn kurz vorwärts oder rückwärts oder dreht ihn. Home Assistant sendet anschließend Stopp. Bei Netzproblemen kann der Roboter weiterfahren: bei Bedarf direkt am Gerät stoppen.

**Fernsteuerung (Beta):** Nur auf Sicht und mit freier Fahrbahn testen. Netzwerkprobleme können den Stopp verzögern oder verhindern. Bei Bedarf sofort am Gerät stoppen.

**Kompakte Fernsteuerung:** Zum Ausparken den Vorwärtspfeil gedrückt halten (freie Station, kein Fehler, mindestens 20 % Akku). Das Stationssymbol unten rechts startet die Rückfahrt. Unter den Tasten erscheinen nur Fehlermeldungen. Bei sichtbarer Fernsteuerung und aktiver automatischer Aktualisierung wird die Karte alle zwei Sekunden angefragt. Die Cloud kann Positionen verzögert oder gar nicht liefern.

**Kartenhinweis:** Nach manueller Fahrt wurde in Xiaomi Home eine zweite, unvollständige Karte beobachtet. Die Ursache ist offen. In diesem Fall nicht weiterfahren und vor der Reinigung in Xiaomi Home die aktive Karte prüfen.

Vergleiche unter **Fernsteuerung → Diagnose** den Roboter- und Stationsstatus vor der Fahrt und nach dem Stopp. Der Befehl allein bestätigt keine Bewegung.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/positionsstopp.png" width="360" alt="Simulation: Standby nach dem Vorwärtsimpuls">

**Pfeiltasten:** Im Standby einen Richtungspfeil gedrückt halten. Loslassen fordert Stopp an. Home Assistant beendet die Freigabe nach 0,8 Sekunden ohne Bestätigung oder nach drei Sekunden Fahrt. Für weitere Fahrten loslassen und erneut drücken. **Zur Station** startet die normale Rückfahrt.

**Diagnose:** Nach dem Ausparken oder einer manuellen Fahrt unten in der Fernsteuerung auf „Diagnose“ tippen. Das Protokoll zeigt Zeiten seit dem Auftrag, Statusmeldungen und den Stoppgrund. Eine Befehlsbestätigung ist kein Nachweis der Bewegung. Das letzte Protokoll steht auch im Attribut `drive_trace` der Roboterentität.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/diagnose.png" width="360" alt="Simuliertes Diagnoseprotokoll">

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/fahrimpuls.png" width="360" alt="Simulation nach einem Vorwärtsimpuls">

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/fernsteuerung.png" width="42%" alt="Simulation: Ausparken an der Station"> <img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/ausparken.png" width="42%" alt="Simulation: Steuerkreuz und Rückfahrt im Standby">

Die Karte zeigt erkannte virtuelle Wände und Sperrzonen rot, Wischverbote orange. Die Anzeige dient nur der Orientierung. Sperren in Xiaomi Home prüfen. Auch Räume teilen und vereinigen bleibt in Xiaomi Home.

### Sperrzonen-Editor (Beta)

Am ausgewählten Objekt: oben links um 90° im Uhrzeigersinn drehen (R), oben rechts mit X löschen, unten rechts zum Ändern der Größe ziehen. H und V richten Wände bzw. die lange Rechteckseite waagrecht oder senkrecht aus. Die JSON-Taste zeigt die geplanten Änderungspakete für Firmware neuer als 4.3.9_0632 an. Sie sendet nichts.

**Beta: Jeweils eine Wand, No-Go-Zone oder Nicht-Wisch-Zone anlegen, verschieben oder löschen und am Roboter bestätigen.** [Wandtest](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/wiki/Sperrzonen). Unter Zahnrad → Karten → Sperrzonen · Editor einen Bereich antippen oder aus der Liste auswählen. Ziehe die Fläche oder Linie zum Verschieben und die weißen Punkte zum Ändern der Größe oder Richtung. Die Maße beruhen auf einem Raster von 5 cm. „+ Hinzufügen“ legt den gewählten Typ in der Kartenmitte an.

„Entwurf speichern“ sichert die Sperren in Home Assistant pro Roboter und Karte. Öffne den Editor auf dem anderen Gerät neu. Bei geänderten Sperren wird das neue Original statt des alten Entwurfs geöffnet. „Original laden“ entfernt den gemeinsamen Entwurf auf allen Geräten und zeigt die beim Öffnen eingelesenen Sperren wieder an. Gesendete Wände in Xiaomi Home prüfen und dort bei Bedarf löschen. Das zusätzliche Bild „JONR Editor“ enthält absichtlich keine Sperren und ist nicht die Live-Karte.

**Sperrzonen-Diagnose (Beta):** Unter Entwicklerwerkzeuge → Template zeigt `{{ state_attr('image.jonr_p20_pro_live_map', 'jonr_limits') | to_json(pretty_print=True) }}` die erkannten Bereiche mit IDs und Rasterkoordinaten. Feld 4 enthält Wände und Sperrzonen, Feld 5 Wischverbote. `raw` zeigt die dekodierten Zahlenfolgen. Die Werte beschreiben die gelesene Karte, keinen Schreibbefehl.

**Bedienung:** Mit Mausrad, Plus/Minus oder zwei Fingern zoomen. Mit rechter Maustaste oder zwei Fingern die vergrößerte Karte verschieben (bei offenem Schloss). Mit 0 zur Gesamtansicht. Pfeile verschieben die Auswahl um 5 cm, Umschalt + Pfeil um 50 cm. W setzt eine Wand, N eine No-Go-Zone, M ein Wischverbot. Einfügen nutzt den gewählten Typ. Entf löscht, Strg+Z macht rückgängig, Strg+Y wiederholt und Strg+S speichert in Home Assistant. Bei aktivem Dropdown zuerst auf die Karte klicken.

### Kartenverwaltung (Beta)

Öffne **Zahnrad → Karten** und wähle einen Raum auf der aktiven Karte. Alternativ die Raumnummer lange drücken oder mit der rechten Maustaste anklicken. Name, Kategorie, Symbol und Farbe lassen sich vor dem Speichern in der Vorschau prüfen. „Zurücksetzen“ stellt die Originaldarstellung des ausgewählten Raums wieder her.

Home Assistant speichert die Darstellung pro Roboter, Karten-ID und Raumnummer. Alle Dashboards mit derselben JONR-Karte verwenden sie. Nach Änderungen des Grundrisses bitte die Zuordnung prüfen, falls Raumnummern neu vergeben wurden.

## Mit der Xiaomi Cloud verbinden

Bei Anmeldung mit Benutzername und Passwort erneuert die Integration die gespeicherte Sitzung beim Kartenabruf bereits am Tag vor dem erwarteten Ablauf. Lehnt Xiaomi eine bestehende Sitzung ab, versucht die Integration einmal, sich neu anzumelden und die Karte erneut abzurufen. Captcha oder Zwei-Faktor-Bestätigung musst du weiterhin selbst abschließen.

Bei vorübergehenden Verbindungsproblemen kann die letzte Karte im Arbeitsspeicher sichtbar bleiben. Bei „Karte veraltet“ sind neue Raum- und Zonenstarts auf der Karte gesperrt. Nach einem Neustart ist zunächst ein erfolgreicher Abruf nötig. Unter **Entwicklerwerkzeuge → Zustände** findest du an der Live-Karte die Attribute `cloud_status`, `cloud_session_expires` und `map_stale`.

Öffne **Xiaomi Home** und prüfe, ob der Roboter online ist und seine Karte angezeigt wird. Verwende dasselbe Xiaomi-Konto und dieselbe Serverregion wie in der App. Die Region richtet sich nach der Einrichtung des Roboters, nicht nach deinem Standort.

### Interaktive Karte einrichten

1. Öffne in Home Assistant **Einstellungen → Geräte & Dienste → Integration hinzufügen → Xiaomi Cloud Map Extractor**. Bei einem bereits eingerichteten Gerät nutze die erneute Anmeldung, falls Home Assistant sie anfordert.
2. Wähle **QR-Code/Anmeldelink** und bestätige die Anmeldung bei Xiaomi. Alternativ gib die E-Mail-Adresse oder Nutzer-ID deines Xiaomi-Kontos und das zugehörige Passwort ein. Falls Xiaomi ein CAPTCHA oder einen Bestätigungscode per E-Mail anfordert, schließe die Prüfung im Dialog ab.
3. Wähle den JONR P20 Pro aus der Geräteliste. Prüfe die vorgeschlagene lokale IP-Adresse und den 32-stelligen Gerätetoken. Der Token ist nicht dein Xiaomi-Passwort. Home Assistant muss den Roboter im lokalen Netzwerk erreichen können. Eine feste IP-Zuweisung im Router verhindert spätere Adresswechsel.
4. Bestätige die Einrichtung und warte auf die erste Karte. Kontrolliere unter **Entwicklerwerkzeuge → Zustände**, ob die Bild- und die Staubsaugerentität verfügbar sind.

**Kein Roboter in der Liste?** Vergleiche Konto und Region mit Xiaomi Home. **Karte da, aber keine Steuerung?** Prüfe zuerst die lokale IP, die Netzwerkverbindung und den Token. Veröffentliche weder Token noch Anmeldelinks, QR-Codes oder Zugangsdaten.

### Alternative: zusätzliche Kamera per YAML

Für die klassische Kamera nach dem [Originalprojekt](https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor#configuration) trägst du folgende Werte in `secrets.yaml` ein. Ersetze die Platzhalter lokal. Für die interaktive Karte ist diese zusätzliche Kamera **nicht erforderlich**.

```yaml
xiaomi_vacuum_host: "192.0.2.10"
xiaomi_vacuum_token: "DEIN_GERAETETOKEN"
xiaomi_cloud_username: "name@example.invalid"
xiaomi_cloud_password: "DEIN_XIAOMI_PASSWORT"
```

Ergänze in `configuration.yaml` den Kameraeintrag. Wenn `camera:` bereits existiert, füge nur den Listeneintrag darunter ein. `de` ist ein Beispiel für die deutsche Serverregion.

```yaml
camera:
  - platform: xiaomi_cloud_map_extractor
    host: !secret xiaomi_vacuum_host
    token: !secret xiaomi_vacuum_token
    username: !secret xiaomi_cloud_username
    password: !secret xiaomi_cloud_password
    country: "de"
    draw: [all]
    attributes: [calibration_points, rooms, vacuum_position, charger, path]
```

Prüfe die Konfiguration unter **Entwicklerwerkzeuge → YAML** und starte Home Assistant neu. Die Kamera ersetzt nicht die Bildentität der interaktiven Karte.

## Dashboard einrichten

Lade das Dashboard neu. Wähle **Dashboard bearbeiten → Karte hinzufügen → JONR P20 Pro** oder füge unter **Karte hinzufügen → Manuell** diesen Block ein:

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
```

Für die kompakte Bedienleiste kannst du bei unterstützten Installationen `type: custom:jonr-compact-card` einsetzen. Prüfe beide Entitäts-IDs unter **Entwicklerwerkzeuge → Zustände**.

### Optionale Konfigurationsdateien

[Steuerung und Sensoren](docs/jonr/configuration.yaml) · [Secrets-Vorlage](docs/jonr/secrets.example.yaml) · [Dashboard-Karte](docs/jonr/karte.yaml) · [Zusätzliche Kamera](docs/jonr/kamera.yaml)

Übernimm nur die benötigten Abschnitte. Einen vorhandenen YAML-Eintrag für denselben Roboter nicht doppelt anlegen. Zugangsdaten gehören ausschließlich in deine lokale `secrets.yaml`.

## Häufige Fragen

**Die Karte wird nicht gefunden.** Im normalen Speichermodus wird das JavaScript-Modul automatisch registriert. Prüfe unter **Einstellungen → Dashboards → Ressourcen**, ob es nur einen Eintrag für `/xcme-jonr.js` gibt. Bei manueller Verwaltung trage `/xcme-jonr.js` als JavaScript-Modul ein. Danach den Browser neu laden.

**Es fehlen Räume oder Start bleibt gesperrt.** Warte die erste Kartenaktualisierung ab. Prüfe die Attribute `room_points` der Bildentität und `room_ids` des Roboters. Beide müssen zur selben Karte gehören. Zum Starten muss der Roboter bereit oder angedockt sein.

## Originalprojekt und Mitwirkende

Dies ist ein inoffizieller JONR-Fork von **AndyMuc72**. Die Grundlage ist der [Xiaomi Cloud Map Extractor von Piotr Machowski](https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor). Für andere Modelle findest du die [Originalanleitung und Geräteliste](https://github.com/PiotrMachowski/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor#supported-devices) direkt dort.

Vielen Dank auch an [moriceh/jonr-vac](https://github.com/moriceh/jonr-vac) und [Maedrawd](https://github.com/Maedrawd/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-jonrp20) für ihre Beiträge zur JONR-Unterstützung.
