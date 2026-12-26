# JONR Beta 9

Fahrspur in Weiß mit dunkler Kontur unter Station und Roboter, auch wenn
die UI-Karte path nicht aktiviert hat. Für JONR werden Spur und Station
jetzt immer gezeichnet, sofern Daten vorliegen. Das Bildattribut trace_points
zählt die darstellbaren Punkte der aktuellen Xiaomi-Karte. Ohne Spur wird
kein alter Verlauf in einen neuen Auftrag übernommen.

Nach HACS-Update Home Assistant neu starten. Dashboard-Ressource bleibt
/xcme-jonr.js?v=7. Offline mit gespeicherter Karte getestet.
