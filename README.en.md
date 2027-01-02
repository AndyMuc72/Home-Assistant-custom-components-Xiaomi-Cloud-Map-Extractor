# JONR P20 Pro for Home Assistant

### 1.7.0-beta.2: Carpets and mop pads

Tap the robot name for carpet boost, carpets first and double passes. Holder diagnostics report faults only, not confirmed pad installation or lift position. [Demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.2/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.2/carpet.mp4) · [Wiki](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/wiki/Teppiche)

<img width="220" src="docs/beta172/carpet.png" alt="Carpet settings">

### Preview 1.7.0-beta.1: Map management

Tap the map name to refresh maps, download the map image or back up and restore HA room profiles per map. Loading a saved Xiaomi map while docked may discard an unsaved map. This is not a full map backup. [Demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.1/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.7.0-beta.1/maps.mp4) · [Wiki](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/wiki/Kartenverwaltung)

<img width="220" src="docs/beta170/maps.png" alt="Map management">

**1.6.0 · Stable**: Same functionality as 1.6.0-beta.5. Manage, duplicate and run weekly schedules in the calendar. Run now starts real cleaning after confirmation. Hover over a room number and click the preset to edit. The active zone stays visible during pauses. No green ring during cleaning. Xiaomi preset transfer remains experimental and remote control stays hidden. Restart Home Assistant and reload the dashboard.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0/jonr.mp4)

<img width="220" src="docs/stable160/profile.png" alt="profile"> <img width="220" src="docs/stable160/calendar.png" alt="calendar"> <img width="220" src="docs/stable160/wischen.png" alt="wischen">

## Release history

**1.6.0-beta.5**: The dashed rectangle stays visible during zone cleaning and pauses. The robot marker is shown without a green ring when vacuuming, mopping or doing both.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.5/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.5/zone.mp4)

<img width="220" src="docs/beta165/saugen.png" alt="saugen"> <img width="220" src="docs/beta165/pause.png" alt="pause"> <img width="220" src="docs/beta165/wischen.png" alt="wischen">

**1.6.0-beta.4**: Hover over a room number to see its name and preset, even with Profiles on map turned off. Click the preset to edit that room or click the number to select it for cleaning.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.4/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.4/raumprofile.mp4)

<img width="240" src="docs/beta164/hover.png" alt="hover"> <img width="240" src="docs/beta164/editor.png" alt="editor">

**1.6.0-beta.3**: Enable Profiles on map in the map menu. Tap the compact preset below a room number to edit it. Tap the number itself to select the room for cleaning. The line pattern shows the route (fast, daily or thorough) beside suction and water levels. ×1 or ×2 indicates passes.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.3/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.3/raumprofile.mp4)

<img width="240" src="docs/beta163/compact.png" alt="compact"> <img width="240" src="docs/beta163/editor.png" alt="editor">

**1.6.0-beta.2**: In the calendar, press Play and confirm to run a real cleaning job, even for a disabled schedule. The next run stays unchanged. Quiet hours, map checks, docking and the 20% battery minimum still apply. Duplicate opens a disabled copy with the same room order. Adjust the time, enable if needed and save. Both language and voice menus now show flags.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.2/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.2/zeitplaene.mp4)

<img width="220" src="docs/beta162/liste.png" alt="liste"> <img width="220" src="docs/beta162/kopie.png" alt="kopie"> <img width="220" src="docs/beta162/voice.png" alt="voice">

**1.6.0-beta.1 · Schedules**: Open the calendar → New schedule. Set a name, time and weekdays. Select rooms in order, then choose a shared mode and passes or Use room presets (experimental: sends current presets or defaults to Xiaomi at start). Enable and save. Tap the name to edit. Toggle **Profiles on map** in the map menu.

Home Assistant stores up to 20 schedules per robot and runs them in its local time without an open dashboard. Requires a docked robot, at least 20% battery and a matching current map. Quiet hours, active jobs and faults block starts. Missed runs are skipped. Start sent does not mean cleaning finished. Xiaomi schedules are independent.

[Offline demo](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.1/demo.html) · [Video](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases/download/1.6.0-beta.1/zeitplaene.mp4)

<img width="220" src="docs/beta160/liste.png" alt="liste"> <img width="220" src="docs/beta160/editor.png" alt="editor"> <img width="220" src="docs/beta160/karte.png" alt="karte">

**Beta 22:** Long-press or right-click a room and save its preset and route. Choose **Use room presets** at start and confirm the experimental upload. This can replace Xiaomi preferences for selected rooms. Rooms without presets use vacuum and mop, standard suction, medium water, one pass and daily route. The regular start uses shared settings. Room order stays visible during mop washing. Live map polling follows movement.

**1.5.3-beta.26** · Long-press or right-click a room. Set mode, passes, suction, water and route. Choose additional rooms under **Also apply profile to** and save. Home Assistant keeps the profiles without replacing target names, colours or icons. Enable **Profiles on map** to show levels and passes. Confirm **Use room presets** at start for experimental transfer to Xiaomi.

Only the current number in the header pulses. Its map pin is hidden. A green ring indicates a reported live position. Remote control is temporarily hidden because driving may create a new map.

[Offline demo](docs/beta26/demo.html) · [Video](docs/beta26/profile.mp4)

<img src="docs/beta26/live.png" width="270" alt="Live"> <img src="docs/beta26/editor.png" width="270" alt="Editor">

<img src="docs/beta22/moppwaesche.png" width="300" alt="Order during mop washing"> <img src="docs/beta22/profile.png" width="300" alt="Preset launch">

**Beta 21:** Rooms > Last job restores the last submitted selection, order and settings without starting a run. Check Not visited yet before starting: passing through a room counts as a visit. Long-press or right-click a room number to save its preset. Mixed presets need shared settings per job. Replacement cleaning waits for readiness; resume continues a confirmed pause.

<img src="docs/beta21/auftrag.png" width="300" alt="Job selection"> <img src="docs/beta21/profil.png" width="300" alt="Room preset">

**Beta 20:** Remote control > Diagnostics compares map IDs and reports robot and dock positions separately. Unknown means missing live data, not necessarily failed localization. The live image's `jonr_position_history` holds five distinct points per map with receipt times for diagnostics only. Reload clears memory; HA Recorder may retain attributes.

**Beta 19:** The header shows Charging or Charged. Status polling no longer blocks manual driving. If return to dock stalls, stop it in Xiaomi Home first. A partial map may still appear after manual driving. Check the active map before cleaning.

## Dashboard in 8 languages

**🇩🇪 Deutsch · 🇬🇧 English · 🇫🇷 Français · 🇺🇦 Українська · 🇨🇳 简体中文 · 🇷🇺 Русский · 🇪🇸 Español · 🇵🇹 Português**

Use the translation icon next to the gear. Your choice is saved per browser and robot. This does not change the robot’s voice. Some messages and device details remain in German.

[Deutsch](README.md) · [Interactive demo](https://andymuc72.github.io/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/) · [Releases](https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/releases)

The dashboard combines a Xiaomi Cloud map with local control of the JONR P20 Pro (xtl.vacuum.xm2216).

## Installation

1. Check that the vacuum is online and the map appears in Xiaomi Home.
2. In HACS, open Custom repositories and add `https://github.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro` as an Integration. Do not install alongside the original Xiaomi Cloud Map Extractor. Select a beta that supports languages, download and restart Home Assistant.
3. Go to Settings → Devices & services → Add integration → Xiaomi Cloud Map Extractor. Use the same Xiaomi account and region as in Xiaomi Home. Select your robot.
4. Edit your dashboard, add a Manual card and enter the following YAML. Check your actual entity IDs in Developer tools → States.

```yaml
type: custom:jonr-room-card
entity: vacuum.jonr_p20_pro
image: image.jonr_p20_pro_live_map
name: Robby
```

## Switch to English

Tap the translation icon immediately to the left of the settings gear, then choose **English**. The current language is highlighted in green with a check mark. The menu closes after selection.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/sprachen.png" width="360" alt="Sprachwahl / Language menu">

Alternatively, use the robot settings:

Tap **Robby** at the top right of the map. In **Roboter → Sprache**, select **English**. Your choice is saved in this browser for this vacuum. It does not change the robot voice, room names or Home Assistant notifications. Some detailed instructions, confirmations and device messages remain in German.

<img src="docs/jonr/simulation/english.png" width="360" alt="Robot tab with English selected">

## Daily use

**Compact remote:** Hold the forward arrow to leave the dock (free dock, no faults, at least 20% battery). The bottom-right dock icon returns the robot to its base. Only errors appear below the controls.

**Map warning:** A second, incomplete map was observed in Xiaomi Home after manual driving. The cause is unknown. If this happens, stop driving and check the active map in Xiaomi Home before cleaning.

**Remote control (experimental):** Only drive within sight on a clear floor. Release the arrow to request a stop. The hold expires after three seconds or 0.8 seconds without a heartbeat. Network failures can prevent stopping. Be ready to stop on the device. While visible the remote requests map updates every two seconds when auto updates are enabled. Cloud positions may lag or be missing.

Tap room numbers in the desired order, choose a cleaning mode and press Start. The fan and water icons adjust suction and water level. Tap the dock for emptying, drying or washing.

**Missing live map:** The grey map keeps the layout stable until fresh data arrives. Remote diagnostics show the last ten changes observed while the panel was open (status, map IDs, frame and room count). These are local to the card and cleared on reload. A changed frame alone does not mean a saved floor was replaced.

**Remote and spot cleaning (experimental):** Drag the header. Each browser remembers the position per robot. Release an arrow to stop motion; red Stop or closing after driving also requests exit from remote mode. The target icon starts a real spot clean after confirmation, exit and a one-second wait. Requires standby off the dock, at least 20% battery and a matching live map in the card. A changed live ID blocks further driving. This does not prevent remapping.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/spot.png" width="320" alt="Spot Cleanup">

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/platzhalter.png" width="320" alt="Live map placeholder">

**Mapping (experimental):** Open the map name → Mapping. Choose quick mapping or mapping while cleaning. Confirm only if the dock is idle, battery is at least 20% and the floor is clear. **The current map may be replaced.** Check Xiaomi Home before and after the run. Do not retry an unconfirmed start. Remote Stop bypasses routine status polling; network delays remain possible.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/kartierung.png" width="320" alt="Mapping options">

The top-left map button opens map management. Change the active floor in Xiaomi Home. Custom labels only affect Home Assistant. For restricted areas, send one change at a time and verify it in Xiaomi Home before sending another.

Green marks the active floor. Open room appearance, restricted areas or cleaning order, or compare live and robot IDs in map details. Use the robot name for direct settings. Drag the translucent remote by its header. After undocking, open Diagnostics before pressing Stop to record status and map IDs.

<img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/kartenverwaltung.png" width="42%" alt="Maps"> <img src="https://raw.githubusercontent.com/AndyMuc72/Home-Assistant-custom-components-Xiaomi-Cloud-Map-Extractor-for-JONR-P20-Pro/master/docs/jonr/simulation/kartendetails.png" width="42%" alt="Map IDs">

Under **Robot**, turn completion notifications on or off. With Do not disturb enabled, notifications wait until quiet hours end.
