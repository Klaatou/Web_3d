# JSON file reference (v43)

This document describes **every JSON file of the project, field by field**, the way `opensim.sample.ini` and `robust.sample.ini` do for OpenSim. It used to be chapter 11 of the manual (`MANUAL.md`); **the numbering 11.1 to 11.12 is kept**, so that the "§ 11.x" references written elsewhere stay valid. The references "§ N" where N is not 11 point to `MANUAL.md`.

A JSON file does not accept comments. The explanations are therefore here, and the samples are separate, in the `docs/samples/` folder: they are **real, complete and valid files**. To use one, copy the sample, rename it and change the values. The `tests/samples.py` test checks that each sample is accepted by the real code that reads that file: the page, the viewer, the tools and the presence server. The samples therefore stay correct when the code changes.

## 11.1 The files and their samples

| Real file                                        | Sample in `docs/samples/`          | Written by                                  | Read by                                             |
| ------------------------------------------------ | ---------------------------------- | ------------------------------------------- | --------------------------------------------------- |
| `NOM.config.json`                                | `region.config.sample.json`        | `glb2html.py`                               | the page                                            |
| `NOM.zones.json`                                 | `region.zones.sample.json`         | the viewer, `glb2html.py --zones`, by hand  | the page, the viewer, `glb2html.py --zones`         |
| `default.json`                                   | `default.sample.json`              | `glb2html.py --default`                     | the shell                                           |
| `regions.json`                                   | `regions.sample.json`              | `glb2html.py --register`, the viewer        | the page (`mapUrl`), the shell, `glb2html.py --map` |
| `NOM.tiles.json`                                 | `region.tiles.sample.json`         | `glb2tiles.py`                              | the page, the viewer, `glb2html.py --tiles`         |
| `NOM.reglages.json`                              | `region.reglages.sample.json`      | the viewer ("Save to a file")               | the viewer, `glb2html.py --settings`                |
| `disposition.json`                               | `disposition.sample.json`          | the page (Settings, "Save")                 | the page (Settings, "Load")                         |
| `presence_identities.json`                       | `presence_identities.sample.json`  | `presence_server.py`                        | `presence_server.py`                                |
| `presence_bans.json`                             | `presence_bans.sample.json`        | `presence_server.py` (`bannir` command)     | `presence_server.py`                                |
| `--history-file` file (for example `chat.jsonl`) | `chat_history.sample.jsonl`        | `presence_server.py`                        | `presence_server.py`                                |
| `--visits` file (for example `visits.jsonl`)     | `visits.sample.jsonl`              | `presence_server.py`                        | `presence_server.py`                                |
| `presence_visits_keys.json`                      | `presence_visits_keys.sample.json` | `presence_server.py` (`visits-key` command) | `presence_server.py`                                |
| `presence_creators.json`                         | `presence_creators.sample.json`    | by hand (§ 10.10)                              | `presence_server.py` (`--creators`)                 |
| `presence_radios.json`                           | `presence_radios.sample.json`      | by hand (§ 10.25)                              | `presence_server.py` (`--radios`)                   |
| `NOM.scenes.json`                                | `region.scenes.sample.json`        | the page ("Zones" mode), by hand (§ 11.12.5) | the page (DJ window)                                |
| `NOM.lights.json`                                | no sample                          | `oar2glb.py`, copied by `oars2site.py` (§ 11.13) | the page with a shared shell (1.15.85)         |
| `NOM.particles.json`                             | no sample                          | `oar2glb.py`, copied by `oars2site.py` (§ 11.14) | the page (1.15.243)                            |
| `NOM.doors.json` | no sample | `oar2glb.py`, copied by `oars2site.py` (§ 11.15) | the page (1.15.272) |
| `NOM.teleports.json` | no sample | `oar2glb.py`, copied by `oars2site.py` (§ 11.18) | the page (1.16.25) |
| `NOM.vehicles.json` | no sample | `oar2glb.py`, copied by `oars2site.py` (§ 11.19) | the page (1.16.30) |
| `NOM.slides.json` | no sample | `oar2glb.py`, copied by `oars2site.py` (§ 11.20) | the page (1.16.36) |
| `NOM.effects.json` | no sample | `oar2glb.py`, copied by `oars2site.py` (§ 11.21) | the page (1.16.41) |
| `assistant.json` | `assistant.sample.json` | by hand (§ 11.23) | `assistant_server.py` (1.16.60) |
| `categories.json` | no sample | `categories_carte.py` (§ 11.17) | `carte.html` (1.15.276) |

Two other files have **exactly the format** of `NOM.zones.json`:

- `zones.json`, the zones shared by the regions of a folder, read when a region has no `NOM.zones.json` of its own (§ 11.12);
- `NOM.zones.bak.json`, the backup copy the viewer leaves when it saves the zones in the region's folder.

In the samples, the region is called `Region`. For a region "Atoll", rename `region.config.sample.json` to `Atoll.config.json` and replace `Region` with `Atoll` in the values that contain it (`room`, `tiles`, the addresses). The addresses in the samples are written `ADRESSE`: put your own there.

## 11.2 How to read the tables

- **Text**: a value in quotes, for example `"door, porte"`.
- **Number**: without quotes, with a dot for decimals, for example `18.5`.
- **Yes / no**: `true` (yes) or `false` (no), without quotes.
- **List**: values in square brackets, for example `[392, 68, -373]` for an x, y, z position.
- **Object**: fields in curly braces, like a card within the card.
- **Color**: a whole number, which is the usual color code written in base 10. The sea blue `#3A9AD9` is written `3840729`. To convert in PowerShell, typing `0x3A9AD9` gives `3840729`, and `'{0:X6}' -f 3840729` gives back `3A9AD9`. The `--sea-color` and `--sky-color` options accept the code `3a9ad9` directly.
- **Option**: the `glb2html.py` option that writes this field. A dash "—" means that no option sets it.

Positions are in meters, in the page's frame: x towards the east, y upwards, z towards the south (north is the -z direction). Angles (`yaw`) are in radians: 1.57 is a quarter turn, 3.14 a half turn.

## 11.3 `NOM.config.json`: the page settings

`glb2html.py` writes it; the page reads it again at each opening, so **F5 is enough** after a change. The preferred way to change it is `glb2html.py --update -o NOM.html --shared-shell` followed by the wanted options: only the fields of the given options change, the rest is kept, including a field added by hand. It can also be edited by hand; a syntax error (forgotten comma, missing quote) then prevents the page from opening.

**Sea and sky**

| Field            | Type         | Default   | What it does                                                                                       | Option                 |
| ---------------- | ------------ | --------- | -------------------------------------------------------------------------------------------------- | ---------------------- |
| `sea`            | yes / no     | `true`    | shows the sea                                                                                      | `--sea`, `--no-sea`    |
| `seaY`           | number       | `-50`     | height of the sea in meters (from -150 to 60)                                                      | `--sea-y`              |
| `seaM`           | number       | (absent)  | height of the sea in metres of the region's frame, like the Settings slider (from -50 to 250); written by `glb2html.py` from the water level of the GLB or of the OAR (1.10.26); wins over `seaY` | `--sea-m`, `--water-from` |
| `seaColor`       | color        | `3840729` | color of the sea (`#3A9AD9`)                                                                       | `--sea-color`          |
| `skyColor`       | color        | `8900331` | color of the sky and of the fog (`#87CEEB`)                                                        | `--sky-color`          |
| `anim`           | yes / no     | `false`   | animated waves; otherwise the sea is still                                                         | `--anim`, `--no-anim`  |
| `wave`           | number       | `0.5`     | height of the waves (from 0 to 10)                                                                 | `--wave`               |
| `seaSegments`    | whole number | `400`     | fineness of the sea surface (from 8 to 1000); only matters with animated waves                     | `--sea-segments`       |
| `seaSize`        | number       | `4000`    | width of the sea in meters                                                                         | —                      |
| `hole`           | number       | `180`     | radius in meters of the **calm area** around the island, where the waves fade out (from 30 to 600) | `--hole`               |
| `holeFade`       | number       | `60`      | half the width of the fade: flat water up to `hole` - `holeFade`, full waves after `hole` + `holeFade`                                        | `--hole-fade`          |
| `holeX`, `holeZ` | number       | `0`       | center of the calm area                                                                            | `--hole-x`, `--hole-z` |
| `seaHole`        | list         | (absent)  | holes in the water (1.17.20; several: 1.17.21), 16 at most: `x`, `z` (frame of the zones) and `radius` (from 0.5 to 600 m); the water is not drawn there and nothing floats; a single object is also read | `--sea-hole` |
| `calmZones`      | list         | (absent)  | 1.17.21: calm areas besides the first one, 8 at most: `x`, `z`, `radius`, and `fade` (from 0 to 200 m, 10 by default) | `--calm-zone` |

**Region and starting camera**

| Field            | Type              | Default        | What it does                                                                                                 | Option                      |
| ---------------- | ----------------- | -------------- | ------------------------------------------------------------------------------------------------------------ | --------------------------- |
| `rotate`         | whole number      | `0`            | rotation of the region: 0, 90, 180 or 270 degrees                                                            | `--rotate`                  |
| `target`         | list of 3 numbers | `[0, 15, 0]`   | point the camera looks at on opening                                                                         | `--target`                  |
| `targetExplicit` | yes / no          | `false`        | `true` when `--target` was given: the page keeps this framing instead of starting from the `default` arrival | `--target`                  |
| `camDir`         | list of 3 numbers | `[0, 0.25, 1]` | direction the camera looks from                                                                              | `--cam-dir`                 |
| `zoom`           | number            | `1`            | camera distance (1 = automatic framing, 2 = twice as far)                                                    | `--zoom`                    |
| `compass`        | yes / no          | `true`         | compass at the top of the page                                                                               | `--compass`, `--no-compass` |
| `pulse`          | yes / no          | `true`         | pulsing parentheses (speaking avatar, zone heard)                                                            | `--pulse`, `--no-pulse` |
| `northDeg`       | number            | `0`            | compass offset in degrees, for a model that does not come from OpenSim                                       | `--north`                   |

**Display**

| Field           | Type     | Default             | What it does                                                                                                                                | Option                    |
| --------------- | -------- | ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------- |
| `retina`        | yes / no | `false`             | high resolution (sharper, at least four times heavier)                                                                                         | `--retina`, `--no-retina` |
| `light`         | yes / no | `false`             | the page opens in light rendering as long as the visitor has chosen nothing (§ 7.45)                                                          | `--light`, `--no-light`   |
| `mergeStatic`   | yes / no | `false`             | the page merges, at load, the opaque objects that share a material (fewer draw calls, same look; the visitor can toggle it in the "Quality" box) | `--merge-static`, `--no-merge-static` |
| `credit` | yes / no | (absent: yes) | `false` removes the "Made with Web_3d" icon (§ 7.62); the key is only written in that case | `--credit`, `--no-credit` |
| `foliageCutout` | number   | `0.12`              | transparency threshold of foliage (from 0 to 0.5): higher, the leaf edges are cut more                                                      | `--foliage-cutout`        |
| `solidMaterials` | text     | `""`                | materials drawn solid (§ 6.13): names or pieces of names separated by commas, `=name` for an exact name; empty = nothing changes            | `--solid-materials`       |
| `names`         | yes / no | `false`             | shows the name of the building (root object) and of the element aimed at (§ 7.61)                                                                                                       | `--names`, `--no-names`   |
| `panel`         | yes / no | `true`              | Settings button for visitors                                                                                                                | `--panel`, `--no-panel`   |
| `libUrl`        | text     | `""`                | folder or address of `lib` (three.js) when it is not next to the page; `--update` aligns it with the `const LIB` line of the shell (§ 6.4) | `--lib-url`               |
| `version`       | text     | version of the tool | version of `glb2html.py` that wrote the file; `--update` replaces it; `fabriquer_paquets.py` writes the release version into the packages                                  | —                         |

**Walk mode**

| Field        | Type     | Default         | What it does                                                                                                                           | Option                |
| ------------ | -------- | --------------- | -------------------------------------------------------------------------------------------------------------------------------------- | --------------------- |
| `walk`       | yes / no | `true`          | walk mode (F key)                                                                                                                      | `--walk`, `--no-walk` |
| `fly`        | yes / no | `true`          | flight in walk mode                                                                                                                    | `--fly`, `--no-fly`   |
| `eyeHeight`  | number   | `1.7`           | eye height in meters                                                                                                                   | `--eye-height`        |
| `walkSpeed`  | number   | `3.5`           | walking speed in meters per second (running: 2.2 times more)                                                                           | `--walk-speed`        |
| `walkIgnore` | text     | `"door, porte"` | objects you walk through, separated by commas: `door` = any name starting with this word, `=mesh_346_5` = this exact name, `""` = none | `--walk-ignore`       |

**Visitors and chat**

| Field         | Type     | Default                           | What it does                                                                                       | Option                        |
| ------------- | -------- | --------------------------------- | -------------------------------------------------------------------------------------------------- | ----------------------------- |
| `presenceUrl` | text     | `""`                              | address of the presence server (`ws://...` or `wss://...`); empty = alone, without avatars or chat | `--presence-url`              |
| `room`        | text     | name of the page                  | presence room: visitors of the same room see each other                                            | `--room`                      |
| `title`       | text     | absent (the title is the room)    | title of the browser tab (60 characters at most), optional, shell only                             | `--title`                     |
| `spectate`    | yes / no | `true` if `presenceUrl` is filled | see the walkers from the global view                                                               | `--spectate`, `--no-spectate` |
| `chat`        | yes / no | `true`                            | chat between visitors (a presence server is needed)                                                | `--chat`, `--no-chat`         |
| `chatFade`    | number   | `0`                               | seconds before messages and bubbles disappear; 0 = they stay                                       | `--chat-fade`                 |

**Zones**

| Field          | Type     | Default    | What it does                                                                                                     | Option                              |
| -------------- | -------- | ---------- | ---------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| `profile`      | text     | `"public"` | `"public"`: private zones are not shown; `"private"`: all zones are                                              | `--profile`                         |
| `zones`        | list     | `[]`       | always empty in this file: the zones are in `NOM.zones.json`                                                     | —                                   |
| `zonesLive`    | text     | `""`       | always empty in this file (used by standalone pages, `--zones-live`)                                             | `--zones-live`                      |
| `imageExts`    | text     | `"jpg,jpeg,png,webp,gif,avif"` | extensions tried, in order, for an image name without an extension (§ 5.11); optional key, absent from the file the generator writes | —                                   |
| `mediaDir`     | text     | `"medias"` | subfolder of the images and text files of `image` zones (§ 5.11); `""` = none; optional key, absent from the file the generator writes | —                                   |
| `zoneMarker`   | text     | `"dot"`    | marker of portals and free zones: `"dot"` small disc, `"range"` ring at the zone's real radius, `"none"` nothing | `--zone-marker`                     |
| `zoneCone`     | yes / no | `true`     | cones (markers above the zones that ask for one with the `cone` key) are shown at start; the T key hides or shows them                                                                                    | `--zone-cone`, `--no-zone-cone`     |
| `showSpawns`   | yes / no | `false`    | also draws the arrivals                                                                                          | `--show-spawns`, `--no-show-spawns` |
| `zoneInfoDist` | number   | `150`      | distance in meters (from 5 to 500) up to which zones react to hovering and clicking in walk mode                 | `--zone-info-dist`                  |
| `modelLazy`    | number   | `150`      | distance in meters (from 0 to 500) at which the `.glb` file of a `model` zone is loaded; `0`: all loaded at start, with no cap; also set by the viewer slider, Walk section (§ 5.23) | `--model-lazy`                      |
| `ambient`      | number   | `1`        | base lighting level of the region, from 0 to 1: `1` = as before; lower, the region is darker and the spotlights (`light` zones) stand out (§ 5.25) | `--ambient`                         |
| `oarMaxLights` | integer  | `10`       | 1.15.245: number of the OAR's lights on at the same time (1 at least; maximum given by the graphics card, from 20 to 200, since 1.15.294; before 1.15.268: 1 to 8, default 4), key to write by hand (`MANUAL.md` § 5.26) | (none) |
| `maxSpots` | integer | `8` | 1.17.27: number of spotlights (`light` zones) on at the same time, from 1 to 16 (4 before); "Zones" mode, **Lights…** (`MANUAL.md` § 5.25, § 7.77) | (none) |
| `beams` | number | `1` | 1.17.30: visible beams of the spotlights, from 0 (none) to 2; "Zones" mode, **Lights…** (`MANUAL.md` § 5.25, § 7.77) | (none) |
| `djDemo` | yes / no | `false` | 1.17.35: demonstration mode: one visitor at a time is the DJ, everyone sees their effects (`--dj-demo` option of the presence server); without it, each one for themselves only; key to write by hand (`MANUAL.md` § 5.20) | (none) |
| `oarRange`     | number   | `1`        | 1.15.294: range of the OAR's lights multiplied (1 to 5), key to write by hand (`MANUAL.md` § 5.26) | (none) |
| `oarLight`     | number   | `0.2`      | 1.16.42: 0.2 by default, and a `1` written by an older version counts as 0.2; 1.15.104: starting strength of the OAR's lights (`NOM.lights.json`, § 11.13), from 0 to 3: `1` = the OAR's intensity; the "OpenSim lights" slider in Settings starts at this value × 100 %; the visitor's choice still comes first (`MANUAL.md` § 5.26) | `--oar-light`                       |
| `night`        | yes / no | `false`    | 1.15.87: the region opens at night (base lighting at 15 %, night-blue sky); the visitor can untick the Night box in Settings (`MANUAL.md` § 5.27) | `--night`, `--no-night`             |
| `Creator`      | yes / no | `false`    | 1.15.131: `true` unlocks the creator's tools (Export tile, Export region) without a remembered room key; a red dot blinks at the top left: **remove in production** (`MANUAL.md` § 7.72) | by hand                             |
| `noExport`     | yes / no | `false`    | 1.15.119: `true` removes the **Export** button (object alone) from the click bubble for visitors; the creator keeps it (`MANUAL.md` § 7.73); written by `--no-export` of `glb2html.py` (1.15.200; `--allow-export` removes the key) and by default by `oars2site.py` for a new region | `--no-export`, by hand, `tools/config_regions.py` |
| `noEdit`       | yes / no | `false`    | 1.15.246: `true` forbids visitors to take, move, delete, restore and import objects; the creator keeps everything, the presence server also refuses these messages (`MANUAL.md` § 7.74); written by `--no-edit-objects` | `--no-edit-objects` / `--allow-edit-objects` |
| `noImport`     | yes / no | `false`    | 1.15.280: `true` keeps **Import GLB** for the creator; without this key, any visitor in walk mode can import a GLB (`noEdit` forbids it too); the presence server also refuses | by hand, `tools/config_regions.py` |
| `noGuide`      | yes / no | `false`    | 1.16.98: `true`: Orbia, the AI guide, does not come to this region (`MANUAL.md` § 10.33); read by `orbia.py`, no effect on the page | by hand, `tools/config_regions.py` |
| `noDrive`      | yes / no | `false`    | 1.15.247: `true` forbids visitors to **drive** an object (independent of `noEdit`); the creator keeps everything, the presence server also refuses (`MANUAL.md` § 7.74); written by `--no-drive-objects` | `--no-drive-objects` / `--allow-drive-objects` |
| `password`     | text      | absent     | 1.17.16: private region: password asked at the entrance, in clear or scrambled (`sha256:...`, written by the page); empty or absent: open region (`MANUAL.md` § 7.78) | **Private region** window of the page, by hand |

**World map**

| Field    | Type | Default | What it does                                                                  | Option                |
| -------- | ---- | ------- | ----------------------------------------------------------------------------- | --------------------- |
| `map`    | list | `[]`    | map embedded in the page: same cards as `regions.json` (§ 11.6)               | `--map`, `--register` |
| `mapUrl` | text | `""`    | address(es) of `regions.json` read again at each opening, separated by commas; empty: the page takes the `regions.json` placed next to the shell, if there is one (1.17.24) | `--map-url`           |

**Tiled region**: these six fields only exist for a region split by `glb2tiles.py`. For a region made of a single `.glb` file, **remove** them from the sample, otherwise the page looks for tiles.

| Field              | Type         | Default   | What it does                                                     | Option                 |
| ------------------ | ------------ | --------- | ---------------------------------------------------------------- | ---------------------- |
| `tiles`            | text         | —         | name of the tile index, for example `"Region.tiles.json"`        | `--tiles`              |
| `tileRadius`       | number       | `150`     | radius in meters around the avatar within which tiles are loaded | `--tile-radius`        |
| `tileMargin`       | number       | `60`      | margin in meters beyond that radius before a tile is removed     | `--tile-margin`        |
| `tileMaxMB`        | number       | `200`     | megabytes of tiles loaded at the same time, at most              | `--tile-max-mb`        |
| `tileMaxTriangles` | whole number | `8000000` | triangles of tiles loaded at the same time, at most              | `--tile-max-triangles` |
| `tileConcurrency`  | whole number | `4`       | tile downloads at the same time                                  | `--tile-concurrency`   |

The light rendering settings chosen by a visitor (resolution, frames per second, overview only, antialiasing) are kept **by his browser**, not in this file: the page ignores `pixelScale`, `fpsMax`, `ovOnly` or `antialias` written here.

## 11.4 `NOM.zones.json`: the zones

A **list** of zones, read again at each opening of the page. Since **1.12.35**, a zone is described in three parts: **where it is**, **what is shown**, **what happens**. Each key has a single meaning, whatever the zone. A missing field takes its default value; a value outside the limits is brought back within them.

An unknown key, or one that does not apply to this zone, is ignored and reported:

- by `glb2html.py`, when the page is made;
- by the viewer, when the zones are imported;
- in the browser console, for the page.

**Where it is** (all zones)

| Field         | Type     | Default       | What it does                                                                                                                       |
| ------------- | -------- | ------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `id`          | text     | `z1`, `z2`... | short, unique name: lowercase letters, digits, `-` and `_`, 40 characters at most. The `default` arrival is the entry of the region |
| `label`       | text     | `""`          | name shown (tooltip, sign), 60 characters at most                                                                                  |
| `labels`      | object   | (absent)      | name shown **per language**: `{"fr": "Vidéo YouTube", "en": "YouTube video"}` (60 characters at most each, other languages ignored); the page takes the name of its language, otherwise `label`, otherwise the `id` (1.13.5); writing this object in `label` is also read; the viewer's editor has one field per language (1.13.11) |
| `x`, `y`, `z` | number   | `0`           | position in meters; for a picture or a screen, the centre of the image; for a model, the origin of the `.glb` file                |
| `oar`         | list      | (absent)      | `[x, y, z]` position in the raw GLB frame (the one of `NOM.lights.json`), written by the conversion of an OAR (sound zones, 1.15.231): the page puts the zone on the original object, whatever the recentring and the rotation of the region, and computes `x`, `y`, `z` again; a zone moved in the viewer loses `oar` and keeps its new place |
| `pos`         | list      | (absent)      | another way to write `x`, `y`, `z`: `[120, 25.5, -80]`, like `target` in `config.json`; paste it from "Copy my position" (`[x, y, z]` format, H window). With `x`, `y`, `z` as well, `pos` wins and a message says so; a list that is not three numbers is ignored and reported |
| `yaw`         | number   | `0`           | orientation in radians: direction of the gaze on arrival, or front of the sign, picture, screen or model                          |
| `private`     | yes / no | `false`       | private zone: left out of public pages (`public` profile)                                                                          |

**What is shown**: only one of these keys. None: a ring on the ground (or a sign with `shape`).

| Field   | Type | What it does                                                                                                                        |
| ------- | ---- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `image` | text | **picture** on a wall: file name or address of the image, or `""` with `imageFolder` or `tracks` for a **slideshow** (§ 5.11, § 5.24)                                                                    |
| `video` | text | **video screen** on a wall: file name or address of the video, or `""` with `videoFolder` or `tracks` (§ 5.21)                     |
| `mesh`  | text | zone **linked to an object** of the model: its name, or `name#number` when several objects have that name; the object becomes clickable (§ 5.9) |
| `model` | text | **3D model** placed on its own: name of a `.glb` file (relative to the region folder) or full address; alone, it is a decoration; with an action, it carries it (§ 5.23) |
| `light` | yes / no | **spotlight**: `true`; a light aimed at a point, with no action (§ 5.25) |
| `shape` | text | without the five keys above: `"ring"` (ring on the ground, default) or `"board"` (sign on a post)                                  |

**What happens**: only one of these keys.

| Field     | Type     | What it does                                                                                                                             |
| --------- | -------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `link`    | text     | **link**: page opened on click or E (`http(s)` or `hop://` address, or path relative to the open page, for example `galerie.html`) (§ 5.7.1) |
| `portal`  | text     | **portal**: address of the arrival region, or `""` for a point of the same region (§ 5.5, § 5.6)                                          |
| `ha`      | text     | **command**: address called, for example a Home Assistant webhook (§ 5.7.2)                                                               |
| `radio`   | list     | **radio**: the streams, one `["label", "url"]` pair per stream, the name first (`""` without a name), plus an optional 3rd element `{ "poster", "link", "frame", "desc" }`: cover, link and description of that stream; a lone address is also accepted (§ 5.19) |
| `music`   | text     | **music**: subfolder of the sound files, relative to the region folder (for example `"audio"`), or `""` with `tracks` (§ 5.20)          |
| `arrival` | yes / no | **arrival point** (`true`): nothing to show or do, only `id`, `label`, `labels`, `x`, `y`, `z`, `yaw` and `private` are used (§ 5.4)              |

**Settings**: each one only applies to some zones.

| Field         | Type     | Default                  | Applies to                  | What it does                                                                                                                                            |
| ------------- | -------- | ------------------------ | --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `radius`      | number   | `2` (sound, video: `20`) | all but `arrival`, `model` alone and `light` | radius of the zone in meters (0.5 to 50); radio, music and video screen: listening or playing range (up to 200; out of range, a video screen that is seen shows its first image and starts on a click, without sound, 1.13.7); the action of a video screen has its own radius, `actionRadius` |
| `trigger`     | text     | `"click"`                | `link`, `portal`            | `"click"` (click or E), `"enter"` (walking into it, or in front of the picture) or `"both"` (both); no effect on a video screen (see `actionRadius`) |
| `showName`    | yes / no | `false`                  | all but `arrival`, `model` alone and `light` | writes the `label` above the zone while walking                                                                                                         |
| `cone`        | yes / no | `false`                  | without `image`, `video`, `model` alone or `light` | marker (cone) above the zone: `true` turns it on; absent or `false`: no cone (since 1.12.41; the old format keeps its behavior, see below). The T key hides them |
| `w`, `h`      | number   | see the text             | `image`, `video`, sign      | width and height in meters (see below the table)                                                                                                        |
| `frame`       | yes / no | `false`                  | `link`                      | `true`: the page opens in a floating window of the page instead of a new tab; YouTube becomes a player there (§ 5.7.1)                                  |
| `linkTitle`   | text     | (absent)                 | `link`                      | title of the page of the link (for example of a YouTube video), shown in the bubble in place of the address (1.13.5); filled by `glb2html.py --link-titles` or typed in the viewer's editor (1.13.11); 120 characters at most |
| `spawn`       | text     | `""`                     | `portal`                    | `id` of the arrival aimed at (empty = `default`)                                                                                                        |
| `confirm`     | yes / no | `false`                  | `ha`                        | asks for a confirmation before calling the address                                                                                                      |
| `imageFolder` | text     | `""`                     | `image` (slideshow)         | subfolder of the images, read from `diaporama.json` or from `tracks`; cycles its images on the picture, with `"image": ""` (§ 5.24, 1.13.42)         |
| `every`       | number   | `8`                      | `image` (slideshow)         | duration of one image in seconds (1 to 3600) (§ 5.24)                                                                                                   |
| `fade`        | number   | `1`                      | `image` (slideshow)         | duration of the fade at the end of an image in seconds (0 to 30, at most `every`) (§ 5.24)                                                              |
| `shuffle`     | yes / no | `false`                  | `image` (slideshow), `music` | `true`: shuffled order; slideshow: the same for every visitor (§ 5.24); music (1.15.229): a track drawn at random each time, never the same twice in a row, no effect on a shared list (§ 5.20) |
| `ambient`     | yes / no | `false`                  | `music`                     | `true`: ambient sound (1.15.234): mixes with the other sounds instead of cutting them; the 3 nearest ambient zones in range play together, under the radio, the music and the video, with their own volume ("Ambient sounds" box and volume of Settings); set by the conversion of OARs on the sounds it creates (§ 5.20) |
| `gap`         | number   | `0`                      | `music`                     | silence between two tracks: from 0 to `gap` seconds, drawn at random (0 to 3600; 0 = none); no effect on a shared list (§ 5.20, 1.15.229) |
| `when`        | text     | (absent)                 | `music`                     | `"day"`: plays by day only, `"night"`: at night only (the visitor's Night box or an imposed night); absent: always; two zones at the same place, one for the day and one for the night, take turns (§ 5.20, 1.15.229) |
| `videoFolder` | text     | `""`                     | `video`                     | subfolder of the videos, read from `playlist.json` (§ 5.21)                                                                                             |
| `tracks`      | list     | (absent)                 | `music`, `video`, `image`           | file names (relative to the region) or `http(s)://` addresses, 500 at most, played in the written order instead of `playlist.json` (§ 5.20)            |
| `sync`        | yes / no or text | (absent)         | `music`, `video`             | **shared list**: `true` or `"first"`: the list starts at the first visitor and loops for everyone; `"dj"`: it starts when the DJ starts it; needs a presence server and `durations` in `playlist.json` (§ 5.20). On a `video` screen (1.15.44): **shared screen**, same video at the same place for everyone, same values; a single video does not need a `playlist.json` (the page reads its duration) (§ 5.21) |
| `live`        | text or `true` | (absent)           | `music`                      | **the DJ's live list**: name of the folder of the DJ's list (with its `playlist.json`), or the `http(s)://` address of a remote file (600 characters at most), or `true` for an address given at start; makes the zone shared (`sync` defaults to `true`); started with the room key, it mutes the other sources of its zone (§ 5.20) |
| `sound`       | yes / no | `false`                  | `video`                     | `true` gives sound to the screen (only the nearest screen with sound speaks) (§ 5.21)                                                                   |
| `poster`      | text     | (absent)                 | `radio`, `music`            | image shown as a cover (96 px at most) in the Sound window while the zone plays; file relative to the region or `http(s)://` address, with its extension |
| `posterLink`  | text     | (absent)                 | `radio`, `music`            | page opened by a click on the cover                                                                                                                     |
| `posterFrame` | yes / no | `false`                  | `radio`, `music`            | `true`: the `posterLink` page opens in a floating window of the page instead of a new tab (like `frame` of a link; ignored without `posterLink`) (§ 5.19) |
| `removed` | yes / no | `false` | `radio`, `music` | `true`: sound deleted by the creator in the page (1.16.47); the zone stays in the file, but the page ignores it and a new conversion does not put it back; removing the key brings the sound back (`MANUAL.md` § 7.73) |
| `actionRadius` | number  | `2`                      | `video` with `portal` or `ha` | distance at which the action starts, in meters (0.5 to 50); `radius` stays the playing range (§ 5.21) |
| `scale`       | number   | `1`                      | `model`                     | size of the model (0.01 to 100) (§ 5.23)                                                                                                                |
| `pitch`, `roll` | number | `0`                      | `model`                     | forward / backward and sideways tilt, in radians like `yaw` (-7 to 7) (§ 5.23)                                                                          |
| `solid`       | yes / no | `false`                  | `model`                     | `true`: the model cannot be walked through in walk mode (§ 5.23)                                                                                        |
| `color`       | text     | `"#ffffff"`              | `light`                     | colour of the light, `#rrggbb`; any other form is ignored (§ 5.25)                                           |
| `intensity`   | number   | `1`                      | `light`                     | intensity of the light, from 0.05 to 20: 1 is weak, 3 is sharp (§ 5.25)                                      |
| `range`       | number   | `20`                     | `light`                     | range in meters **from the spotlight**, from 1 to 200: beyond it nothing is lit, even if the aim point is further (§ 5.25) |
| `angle`       | number   | `35`                     | `light`                     | half-angle of the beam in degrees, from 5 to 89 (§ 5.25)                                                     |
| `aim`         | list     | 1 m below the source     | `light`                     | fixed aim point `[x, y, z]`; no effect when `sweep` is written (§ 5.25)                                      |
| `sweep`       | list of lists | (absent)            | `light`                     | sweep: 2 to 64 `[x, y, z]` points the aim point travels through, the source staying fixed; replaces `aim` (§ 5.25) |
| `speed`       | number   | `2`                      | `light` with `sweep`        | speed of the aim point in meters per second, from 0.05 to 50 (§ 5.25)                                        |
| `loop`        | text     | `"pingpong"`             | `light` with `sweep`        | end of the path: `"pingpong"` (back and forth) or `"cycle"` (from the last point back to the first) (§ 5.25) |
| `group`       | text     | (absent)                 | `light`                     | spotlight group: lowercase letters, digits, `-` and `_`, 40 characters; the DJ turns the group on or off with one click; the control desk and the scenes name it `@GROUPE` (§ 5.25) |
| `beam`        | number   | `1`                      | `light`                     | 1.17.31: visible beam of this spotlight, from 0 (none) to 2; multiplied by the `beams` key of the region (§ 5.25) |

Width and height (`w`, `h`):

- picture: 1.2 m wide by default; height `0` (default) = from the image;
- video screen: 2.4 m wide by default; height `0` (default) = from the video;
- sign (`shape: "board"`): 2.4 m by 1.2 m by default.

Limits: picture, video screen and the picture of a portal zone: width from 0.1 to 100 m, height from 0 to 100 m; sign and other zones: width from 0.5 to 10 m, height from 0.3 to 6 m.

A picture with `link` and `trigger` `"enter"` or `"both"` opens its link when walking in front of it, within its radius. The height counts from its edges: it can be reached when the feet are between 4 m below its bottom edge and 0.5 m above its top edge.

**Possible combinations**:

- ring or sign, with a link, a portal, a command, a radio or music;
- object of the model (`mesh`), with a link, a portal or a command;
- placed model (`model`), alone (decoration) or with a link, a portal, a command, a radio or music (§ 5.23);
- spotlight (`light`), alone: a spotlight carries no link, portal, command, radio or music (a `light` zone that carries one is refused) (§ 5.25);
- picture (`image`), alone or with a link (`link`), a portal (`portal`), a command (`ha`), a radio (`radio`) or music (`music`). With a radio or music, the picture is the cover unless `poster` is given; with a portal or a command, `radius` and `trigger` apply to the picture as they do to a ring;
- video screen (`video`), alone or with a link (`link`), a portal (`portal`) or a command (`ha`): the video shows what the action opens (§ 5.21):
  - `link`: the title becomes a link in the bar under the screen (title = `label`, otherwise the video name; `frame` for the floating window); a click on the image is still pause / play;
  - `portal` and `ha`: the action starts when walking up to it, within `actionRadius`;
  - `trigger` and `cone` are ignored and reported;
- arrival point (`arrival`), alone.

The other combinations (a video screen or an object of the model (`mesh`) with a radio or music) are not possible yet: the zone is not shown and a message says so. A zone with nothing to show or do is not shown either. Two things to show, or two actions: the first one in the list above is kept, the others are reported.

**Title of a YouTube link (1.13.5).** The bubble of a YouTube link shows `linkTitle` (the title of the video); without it, it shows `youtube.com`. The title is not asked by the visitors' browsers: it is put in the file once, with

```
python glb2html.py --link-titles NOM.zones.json
```

The command asks the oEmbed service of YouTube (a network access is needed) for each YouTube link without `linkTitle`, writes it into the file (list of zones, or settings file with `zones`), keeps the original in `NOM.zones.json.bak`, reports a link whose title is not found (private video, network) and touches neither a `linkTitle` already written nor any other link. Run it again when a link is added, then regenerate the page.

**Old format (up to 1.12.34)**. Zones with `type` and `target` are still read, and keep their former behavior for the cone: with no `cone` key, a cone for a portal, a radio, music or a trigger other than `click`. `glb2html.py` says how many it read; the viewer and `glb2html.py` rewrite them in the new format as soon as they save the zones. To rewrite a hand-written file at once (list of zones or `.reglages.json` file):

```
python glb2html.py --convert-zones NOM.zones.json
```

The original is kept beside it (`NOM.zones.json.bak`). Correspondence:

- `"type": "spawn"`: `"arrival": true`;
- `"type": "portal"`: `target` becomes `portal`;
- `"type": "url"`: `target` becomes `link`;
- `"type": "ha"`: `target` becomes `ha`;
- `"type": "image"`: `target` becomes `image`;
- `"type": "video"`: `target` becomes `video`, `folder` becomes `videoFolder`;
- `"type": "cast"`: `streams` becomes `radio`, `link` becomes `posterLink`;
- `"type": "audio"`: `folder` becomes `music`, `link` becomes `posterLink`.

The sample contains seventeen zones, one for each case:

| `id`              | Kind    | What it shows                                                                                 |
| ----------------- | ------- | --------------------------------------------------------------------------------------------- |
| `default`         | arrival | entry point of the region                                                                     |
| `gallery`         | arrival | second arrival, targeted by a portal                                                          |
| `to-gallery`      | portal  | to another point of the same region (empty `portal`, `spawn` = `gallery`), by walking into it |
| `to-other-region` | portal  | to another region, sign, click or walk                                                        |
| `website`         | link    | opens a web page, sign                                                                        |
| `light-on`        | command | call to an address (for example a Home Assistant webhook), private, with confirmation         |
| `door-info`       | link    | linked to the model's `Door#2` object                                                         |
| `back-home`       | portal  | name shown above the zone (`showName`)                                                        |
| `painting-1`      | image   | picture on a wall: file `paintings/painting-1.jpg`, height from the image                     |
| `dance-floor`     | radio   | two streams (`radio`) played within 25 m while walking (§ 5.19)                             |
| `ambiance`        | music   | sound files of the `audio` folder (with `audio/playlist.json`), played within 20 m while walking (§ 5.20) |
| `screen-clip`     | video   | screen on a wall: one file (`clip.mp4`), with sound (§ 5.21)                                  |
| `screen-list`     | video   | screen on a wall: a list, the `videos` folder (with `videos/playlist.json`) (§ 5.21)          |
| `video-page`      | link    | YouTube address opened in a floating window of the page (`frame`, § 5.7.1)                    |
| `screen-link`     | video   | screen with a link: the title is a link in the bar under the screen, opened in a floating window (`frame`) (§ 5.21) |
| `screen-portal`   | video   | screen with a portal to the `gallery` arrival, started within 3 m (`actionRadius`) (§ 5.21)                           |
| `statue`          | model   | `statue.glb` file placed on its own, size 1.5, solid (§ 5.23)                                                        |

**One example per multimedia kind.** A JSON file does not accept comments: each example has its title just above it, and its `id` says what it shows. These are complete zones, written the way the page writes them: only the keys useful to the zone appear, and default settings are left out. A zone is added to the list of the `NOM.zones.json` file, inside the brackets of the `[ ... ]` list.

**Video screen, one single file, with sound**

```json
{
 "id": "screen-clip",
 "label": "Welcome video",
 "x": 20,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "video": "clip.mp4",
 "sound": true,
 "w": 4
}
```

**Video screen, a list read from the folder (`playlist.json`)**

```json
{
 "id": "screen-list",
 "label": "Videos of the region",
 "x": 25,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "radius": 30,
 "video": "",
 "videoFolder": "videos",
 "w": 3.2
}
```

**Video screen, a list written in the zone (`tracks`)**

```json
{
 "id": "screen-tracks",
 "label": "Trailers",
 "x": 25,
 "y": 24,
 "z": -38,
 "yaw": 3.14,
 "radius": 30,
 "video": "",
 "tracks": [
  "01-trailer.mp4",
  "https://ADRESSE/clip2.mp4"
 ],
 "sound": true,
 "w": 3.2,
 "h": 1.8
}
```

**Video screen with a link: the title opens the page (`link`)**

```json
{
 "id": "screen-link",
 "label": "Making of",
 "x": 30,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "video": "making-of.mp4",
 "w": 3.2,
 "link": "https://ADRESSE/making-of",
 "frame": true
}
```

**Video screen with a portal: it starts when walking up to it (`portal`, `actionRadius`)**

```json
{
 "id": "screen-portal",
 "label": "Gallery preview",
 "x": 35,
 "y": 24,
 "z": -40,
 "yaw": 3.14,
 "video": "gallery.mp4",
 "w": 3.2,
 "portal": "",
 "spawn": "gallery",
 "actionRadius": 3
}
```

**Music: the sound files of a folder**

```json
{
 "id": "ambiance",
 "label": "Ambient music",
 "x": 50,
 "y": 22,
 "z": -45,
 "music": "audio",
 "poster": "audio/cover.jpg",
 "posterLink": "https://ADRESSE/album",
 "cone": true
}
```

**Music: a list written in the zone (`tracks`)**

```json
{
 "id": "ambiance-2",
 "label": "Cafe music",
 "x": 52,
 "y": 22,
 "z": -45,
 "radius": 15,
 "music": "",
 "tracks": [
  "01-intro.mp3",
  "https://ADRESSE/son.mp3"
 ]
}
```

**Radio: several streams (`radio`, the name first)**

```json
{
 "id": "dance-floor",
 "label": "Dance floor radio",
 "x": 60,
 "y": 22,
 "z": -30,
 "radius": 25,
 "radio": [
  [
   "Main stream",
   "https://ADRESSE/flux"
  ],
  [
   "",
   "https://ADRESSE/flux2"
  ]
 ],
 "poster": "radio-cover.jpg",
 "posterLink": "https://ADRESSE/radio"
}
```

**Radio: a cover and a link per stream (3rd element of the stream)**

Keys of the 3rd element: `poster`, `link`, `frame`, `gain` (volume of the stream) and `desc` (description of the stream: at most 8 lines and 600 characters, `\n` for a line break, plain text, the same for every language).

```json
{
 "id": "dance-floor",
 "x": 60,
 "y": 22,
 "z": -30,
 "radius": 25,
 "radio": [
  ["Jazz", "https://ADRESSE/jazz", {"poster": "jazz.webp", "link": "https://ADRESSE/jazz-page", "frame": true, "desc": "Jazz\nSwing"}],
  ["Rock", "https://ADRESSE/rock", {"poster": "rock.webp", "link": "https://ADRESSE/rock-page", "gain": 0.6}],
  ["Pop", "https://ADRESSE/pop"]
 ],
 "poster": "radio-cover.jpg",
 "posterLink": "https://ADRESSE/radio",
 "posterFrame": true
}
```

**Picture with a link (`link`)**

```json
{
 "id": "painting-1",
 "label": "Painting 1",
 "x": 118.5,
 "y": 27.2,
 "z": -85.98,
 "image": "paintings/painting-1.jpg",
 "w": 1.5,
 "link": "gallery.html"
}
```

**Link in a floating window (`frame`)**

```json
{
 "id": "video-page",
 "label": "Presentation video",
 "x": 8,
 "y": 22,
 "z": -24,
 "shape": "board",
 "link": "https://www.youtube.com/watch?v=VIDEO_ID",
 "frame": true
}
```

**Picture that opens a YouTube video in the floating window, on click, E or walking in front of it**

```json
{
 "id": "video-board",
 "label": "YouTube video",
 "x": 10.8,
 "y": 11.6,
 "z": -28.9,
 "radius": 3,
 "trigger": "both",
 "image": "youtube.png",
 "link": "https://www.youtube.com/watch?v=VIDEO_ID",
 "frame": true,
 "showName": true
}
```

**3D model placed on its own (`model`)**

```json
{
 "id": "statue",
 "label": "Statue",
 "x": 12,
 "y": 22,
 "z": -30,
 "yaw": 1.57,
 "model": "statue.glb",
 "scale": 1.5,
 "solid": true
}
```

In a tiled region, a linked zone finds its object thanks to the `extras.ref` tag that `glb2tiles.py` writes in the objects of the tiles. This tag is in the tiles' `.glb` files, **not** in `NOM.zones.json`.

**Spotlight (`light`)**

```json
{
 "id": "projo1",
 "label": "Stage spotlight",
 "x": 1.8,
 "y": 14,
 "z": -8,
 "light": true,
 "color": "#ffd9a0",
 "intensity": 3,
 "range": 25,
 "angle": 30,
 "aim": [1.8, 9, -11.65]
}
```

The same spotlight, with an aim point that goes back and forth between two points (the source does not move):

```json
{
 "id": "projo2",
 "x": 1.8,
 "y": 14,
 "z": -8,
 "light": true,
 "intensity": 3,
 "sweep": [[-5, 9, -11], [8, 9, -11]],
 "speed": 1.5,
 "loop": "pingpong"
}
```

## 11.5 `default.json`: the default region

| Field    | Type | Default | What it does                                            | Option      |
| -------- | ---- | ------- | ------------------------------------------------------- | ----------- |
| `region` | text | —       | region opened when the address has no `?region=` (§ 11.12) | `--default` |

## 11.6 `regions.json`: the world map

A **list** of regions (plain form), or, since v47, an **object** with a header: `{"showUrl": false, "regions": [ ... ]}`. Both forms are read everywhere (`carte.html` map, standalone map, map opened with M, shell). A card without `name` or without `url` is ignored.

| Header field | Type    | Default | What it does                                                                                                                                                 | Option |
| ------------ | ------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------ |
| `showUrl`    | boolean | `false` | shows the address under each tile of the map page; the checkbox on the map page, once ticked or unticked by the visitor, wins (choice kept by his browser) | —      |
| `credit`     | boolean | (absent: yes) | `false` removes the "Made with Web_3d" icon from the hosted `carte.html` (§ 7.62); standalone map: `--map-page` with `--no-credit` | —      |
| `regions`    | list    | —       | the region cards (next table)                                                                                                                                | —      |

`--register` and `--scan-sites` keep the header and the shape of the file (list or object). So does the viewer since v50: "Import regions.json" accepts both shapes, "Export regions.json" gives back the imported shape with its header, and every card keeps all its fields (§ 9.13).

| Field      | Type         | Default             | What it does                                                                           | Option           |
| ---------- | ------------ | ------------------- | -------------------------------------------------------------------------------------- | ---------------- |
| `id`       | text         | taken from the name | short identifier, unique in the map (lowercase letters, digits, `-` and `_`, 40 characters at most)                                                    | —                |
| `name`     | text         | —                   | name shown, 60 characters at most                                                      | `--region-name`  |
| `url`      | text         | —                   | address of the page: complete (`https://...`) or relative (`index.html?region=Region`), 600 characters at most; `http://` also works, no other scheme (`javascript:`, `data:`...) | `--region-url`   |
| `x`, `y`   | whole number | `0`                 | place on the grid, as in OpenSim (x towards the east, y towards the north); between -1,000,000 and 1,000,000             | `--region-xy`    |
| `spawn`    | text         | `""`                | arrival used when coming from the map (empty = `default`); same form as a zone `id`, 40 characters at most                              | `--region-spawn` |
| `presence` | text         | `""`                | presence server of this region, if it is not the page's (to count the visitors); must start with `ws://` or `wss://` (300 characters at most), otherwise it is ignored        | —                |
| `room`     | text         | `""`                | presence room of this region; letters, digits, `_`, `.`, `-` and spaces, 64 characters at most (other characters are removed)                                                           | `--room`         |
| `thumb`    | text         | `""`                | thumbnail: embedded image (`data:image/...`) or address of an image                    | `--thumb`        |

## 11.7 `NOM.tiles.json`: the tile index

`glb2tiles.py` writes it; it is **not edited by hand**. The page only reads a few fields: `tiles` (for each tile `file`, `min`, `max`, `bytes`, `triangles`), `nodeRefs` and `overview.file`. The others are for the report.

| Field            | Type          | What it contains                                                                                                                                                                                                                                                                          |
| ---------------- | ------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `version`        | whole number  | format version (1)                                                                                                                                                                                                                                                                        |
| `generator`      | text          | tool and version that wrote the file                                                                                                                                                                                                                                                      |
| `source`         | text          | name of the split `.glb`                                                                                                                                                                                                                                                                  |
| `extent`         | object        | box of the whole region: `min` and `max`, each x, y, z                                                                                                                                                                                                                                    |
| `params`         | object        | splitting settings: `budgetMB`, `budgetTriangles`, `minCell`, `wholeWeightMB`, `wholeExtent`, `thresholdMB`, `thresholdTriangles`, `outlier` (options `--budget`, `--budget-triangles`, `--min`, `--whole-weight`, `--whole-extent`, `--threshold`, `--threshold-triangles`, `--outlier`) |
| `warnings`       | list of texts | warnings of the splitting                                                                                                                                                                                                                                                                 |
| `roots`          | object        | objects kept whole (`whole`) and spread (`split`)                                                                                                                                                                                                                                         |
| `duplication`    | number        | geometry of all tiles divided by that of the model (1 = nothing duplicated)                                                                                                                                                                                                               |
| `nodeRefs`       | number        | 1 if the objects carry `extras.ref` (linked zones possible), 0 with `--no-refs`                                                                                                                                                                                                           |
| `replacedImages` | object        | unreadable images replaced by grey: `distinct`, `occurrences`, `grey`                                                                                                                                                                                                                     |
| `waterHeight`    | number          | the OAR's water level in metres (region frame), written by `oar2glb.py` into the GLB and carried here; absent from older indexes; `glb2html.py` makes it `seaM` (1.10.26) |
| `top`            | number          | height (m) of the top of the region without its objects at altitude (`extras.far` = 2, above 600 m); the page frames the overall view on it; absent if there are none (1.16.15) |
| `sculptUV`, `sculptV` | integer    | marker of the sculpted prims turned the right way up, copied from `asset.extras` of the source GLB (1.15.78): number of meshes flipped; `sculptUV` = fix of 1.15.77, `sculptV` = old fix (1.15.15, to redo); absent if the GLB carries none. `glb2tiles.py` also puts it into `asset.extras` of each tile and of the overview; `tools/regions_a_refaire.py` reads it |
| `tiles`          | list          | one card per tile (below)                                                                                                                                                                                                                                                                 |
| `excluded`       | object        | only with `--exclude`: patterns, limits, number of removed objects, triangles and bytes saved, most frequent names                                                                                                                                                                        |
| `overview`       | object        | only with the overview: `file` (the `.glb`), weight, triangles, objects kept and omitted, duration, `params` (`budgetMB`, `budgetTriangles`, `minExtent`, `maxExtent`, `resolution`, `terrainStep`)                                                                                       |

Each card of `tiles`:

| Field                         | Type              | What it contains                                 |
| ----------------------------- | ----------------- | ------------------------------------------------ |
| `file`                        | text              | path of the tile's `.glb`, relative to the index |
| `level`, `i`, `j`             | whole number      | level and place of the tile in the grid          |
| `min`, `max`                  | list of 3 numbers | box of the tile                                  |
| `instances`                   | whole number      | number of objects in the tile                    |
| `triangles`                   | whole number      | triangles of the tile                            |
| `bytes`                       | whole number      | weight of the file                               |
| `geometryBytes`, `imageBytes` | whole number      | of which geometry, of which images               |
| `replacedImages`              | whole number      | images replaced by grey in this tile             |

## 11.8 `NOM.reglages.json`: the viewer's working state

Written by the viewer's "Save to a file" button, read by "Load a file" and by `glb2html.py --settings`. Unlike `NOM.config.json`, it is **nested** (§ 11.12).

| Field            | Type         | What it contains                                                                                                              |
| ---------------- | ------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| `v`              | whole number | format version: always `1`                                                                                                    |
| `file`           | text         | name of the `.glb` open in the viewer                                                                                         |
| `saved`          | text         | date and time of the save                                                                                                     |
| `cfg`            | object       | the settings: same names and same meaning as in `NOM.config.json` (§ 11.3), plus five settings specific to the viewer (below) |
| `zones`          | list         | all the zones, private ones included (format of § 11.4)                                                                       |
| `camera`         | object       | `camDir`, `target`, `zoom`: the framing chosen in the viewer                                                                  |
| `profile`        | text         | `"public"` or `"private"` ("Export profile" menu)                                                                             |
| `thisReg`        | object       | card of this region for the map: `name`, `url`, `x`, `y`, `spawn`, `thumb` (§ 11.6)                                           |
| `cmd`            | object       | fields of the command summary: `script`, `glb`, `dest`, `mapPage`                                                             |
| `targetExplicit` | yes / no     | the camera target was moved by hand                                                                                           |

The five `cfg` settings specific to the viewer: `pixelScale`, `fpsMax` and `ovOnly` (light rendering, tried in the viewer), `guide` (guide of the calm area shown in the viewer) and `ignoreViz` (objects walked through shown as wireframe). `--settings` does not take them.

## 11.9 `disposition.json`: where the windows are

Written by Settings, "Save" ("Window layout" section), read by "Load" (§ 7.44).

| Field    | Type         | What it contains                                                                                                                                                                                                                                                                                      |
| -------- | ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `app`    | text         | always `"web3d-layout"`: another file is refused                                                                                                                                                                                                                                                      |
| `v`      | whole number | format version: `1`                                                                                                                                                                                                                                                                                   |
| `layout` | object       | `wins`: for each window (`H` help, `I` information / status, `L` arrivals, `S` sound), `pile` (`"L"` left stack, `"R"` right stack, `"F"` free), `home` (`"L"` or `"R"`, the stack the window returns to on double-click), and for a free window `x`, `y` in pixels; `order`: order of the windows in each stack |
| `ls`     | object       | state of the windows: `glb2html_help`, `glb2html_state`, `glb2html_spawn`, `glb2html_sound` (`"1"` shown, `"0"` hidden), `glb2html_helpFold`, `glb2html_stateFold`, `glb2html_spawnFold`, `glb2html_soundFold` (`"1"` collapsed), `glb2html_helpW`, `glb2html_stateW`, `glb2html_spawnW`, `glb2html_soundW` (width in pixels), `glb2html_padPos` (position of the movable pad), `glb2html_optsPos` and `glb2html_optsSize` (place and size of Settings, 1.15.286)                                    |

## 11.10 Presence server files

The server writes them itself; edit them by hand only with the server stopped. "Hashed" values are fingerprints: the original key or IP address cannot be recovered, which protects the visitors. The fingerprints in the samples are made up and match nobody.

**`presence_identities.json`** (`--identities` option): the reserved nicknames (the `oublier <pseudo>` console command releases one without touching the file, § 10.19).

| Field   | Type   | What it contains                                                                                                                                                                                               |
| ------- | ------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `salt`  | text   | secret "salt" drawn at random on the first start, mixed into the keys before hashing them. Changing it frees all the nicknames                                                                                 |
| `names` | object | for each simplified nickname (lowercase, without accents or spaces), the fingerprint of the browser key that owns it                                                                                           |
| `users` | object | for each fingerprint: `name` (nickname as written), `key` (simplified nickname), `first` and `last` (first and last visit, in seconds since 1970). A nickname unused for `--name-ttl-days` days (365) is freed |

**`presence_bans.json`** (`--bans` option): a list of bans.

| Field    | Type   | What it contains                                                                                                 |
| -------- | ------ | ---------------------------------------------------------------------------------------------------------------- |
| `key`    | text   | fingerprint of the banned browser's key (empty for a visitor without a key)                                      |
| `ip`     | text   | fingerprint of his IP address                                                                                  |
| `until`  | number | end of the ban in seconds since 1970; `0` = permanent. A finished ban is removed from the file at the next check |
| `name`   | text   | nickname at the time of the ban                                                                                  |
| `reason` | text   | reason given                                                                                                     |
| `added`  | number | date of the ban in seconds since 1970                                                                            |
| `room`   | text   | optional (1.13.24): the room the ban applies to; set by a creator from the page. Absent: the ban applies to the whole server (console, old files) |

**Chat history** (`--history-file` option): this is not a single-block JSON file, but **one message per line**, each line being a small JSON. Never an IP address.

| Field  | Type         | What it contains                                                      |
| ------ | ------------ | --------------------------------------------------------------------- |
| `n`    | whole number | number of the message                                                 |
| `t`    | whole number | time in seconds since 1970 (this is what counts for `--history-days`) |
| `d`    | text         | the same time in readable form (dd/mm/yyyy hh:mm:ss)                  |
| `room` | text         | room                                                                  |
| `name` | text         | nickname                                                              |
| `text` | text         | message                                                               |

Messages older than `--history-days` days (30 by default) are removed at startup; with `--history-days 0`, nothing is removed.

**Visit log** (`--visits` option, v48): like the history, **one visit per line**, each line being a small JSON. Never an IP address.

| Field   | Type         | What it contains                                                                                                                                  |
| ------- | ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `room`  | text         | room                                                                                                                                              |
| `start` | whole number | arrival in seconds since 1970 (this is what counts for `--visits-days`)                                                                           |
| `dur`   | whole number | duration of the connection in seconds                                                                                                             |
| `walk`  | whole number | seconds spent walking                                                                                                                             |
| `v`     | text         | browser fingerprint (10 characters), different from the key in the `presence.log` log: used to count distinct visitors and to merge reconnections |
| `name`  | text         | walker's nickname, only with `--visits-names`                                                                                                     |

Visits older than `--visits-days` days (365 by default) are removed at startup and then every 6 hours, together with unreadable lines; with `--visits-days 0`, nothing is removed.

**`presence_visits_keys.json`** (`--visits-keys` option, v48): the visit log keys, written by the `visits-key` command.

| Field   | Type   | What it contains                                                                                                                                                                                                      |
| ------- | ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `rooms` | object | for each room: `salt` (random salt), `hash` (SHA-256 fingerprint of the salt followed by the key in upper case, without dashes or spaces), `added` (creation, in seconds since 1970). The key itself is never written |

**`presence_radios.json`** (`--radios` option, 1.10.34): a **list** of radio stream addresses (`https://…`), written by hand and reread without restarting the server (§ 10.25). The server reads the track title of these streams only; any other address asked by a page stays without a title.

**`presence_creators.json`** (`--creators` option, v51): the hosted creators, written by hand and re-read without restarting the server (§ 10.10). An object `{"creators": [...]}`; for each creator:

| Field        | Type          | What it contains                                                                                                                                   |
| ------------ | ------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`         | text          | unique identifier: letters, digits, `-` and `_`, 32 at most                                                                                        |
| `prefix`     | text          | prefix of his rooms, without a dot; absent = `id`; `""` = the host, who keeps every room that belongs to no creator (a single entry)             |
| `origins`    | list of texts | origins of his pages (`https://alice.example`, `null` for a page opened from the disk and for the viewer, written in quotes; without quotes it is ignored with a warning); an origin belongs to one creator only |
| `maxWalkers` | integer       | walkers at most over all his rooms; `0` or absent = only the general limits                                                                      |
| `maxRooms`   | integer       | rooms open at the same time at most; `0` or absent = no limit of his own                                                                         |
| `off`        | boolean       | `true`: suspended, his new connections are refused                                                                                               |
| `note`       | text          | free note of the host, ignored by the server                                                                                                       |

## 11.11 English names since v43

So that all names are in the same language, v43 put the last French names into English: tool options, values in the JSON files and address parameters. **The old names are still accepted**: commands, files and links already written keep working. An old name is replaced by the new one when read; when a tool rewrites a file, it writes the new one. `--update` keeps a field you do not change as it is: an old `tileMaxMo` therefore stays in `NOM.config.json`, and the page still reads it.

| Where                                  | Old name                                                           | New name                                                       |
| -------------------------------------- | ------------------------------------------------------------------ | -------------------------------------------------------------- |
| `glb2html.py`                          | `--maj`                                                            | `--update`                                                     |
| `glb2html.py`                          | `--tile-max-mo`, `--tile-max-tri`                                  | `--tile-max-mb`, `--tile-max-triangles`                        |
| `glb2html.py`                          | `--zone-marker discret`, `portee`, `aucun`                         | `--zone-marker dot`, `range`, `none`                           |
| `glb2html.py`                          | `--profile perso`                                                  | `--profile private`                                            |
| `glb2tiles.py`                         | `--budget-tri`, `--ov-budget-tri`                                  | `--budget-triangles`, `--ov-budget-triangles`                  |
| `glb2tiles.py`                         | `--entier-poids`, `--entier-etendue`                               | `--whole-weight`, `--whole-extent`                             |
| `glb2tiles.py`                         | `--seuil`, `--seuil-tri`, `--aberrant`                             | `--threshold`, `--threshold-triangles`, `--outlier`            |
| `glb2tiles.py`                         | `--exclure`, `--exclure-max-tri`, `--exclure-max-meshes`           | `--exclude`, `--exclude-max-triangles`, `--exclude-max-meshes` |
| `glb2tiles.py`                         | `--sans-references`, `--sans-vue-ensemble`, `--vue-ensemble-seule` | `--no-refs`, `--no-overview`, `--overview-only`                |
| `glb2tiles.py`                         | `--ov-seuil`, `--ov-seuil-max`, `--ov-terrain-pas`                 | `--ov-threshold`, `--ov-threshold-max`, `--ov-terrain-step`    |
| `glb2tiles.py`                         | `--bloc`, `--forcer`, `--sortie`                                   | `--block`, `--force`, `--output`                               |
| `oar2glb.py`                           | `--reperes`, `--terrain-seul`, `--sortie`                          | `--markers`, `--terrain-only`, `--output`                      |
| `oar2glb.py`                           | `--terrain oui`, `--terrain non`                                   | `--terrain yes`, `--terrain no`                                |
| `glb-stats.py`                         | `--bloc`, `--sortie`                                               | `--block`, `--output`                                          |
| `extraire_batiments.py` (1.6.3)        | `--filtre`, `--min-parties`, `--boite`                             | `--filter`, `--min-parts`, `--box`                             |
| `extraire_batiments.py` (1.6.3)        | `--voisin`, `--rayon`, `--rayon-nom`, `--parties-voisin`           | `--neighbor`, `--radius`, `--name-radius`, `--neighbor-parts`  |
| `extraire_batiments.py` (1.6.3)        | `--groupe`, `--nom`, `--tous`, `--exclure`, `--limite`             | `--group`, `--name`, `--all`, `--exclude`, `--limit`           |
| `extraire_batiments.py` (1.6.3)        | `--simuler`, `--oui`, `--fusionner`, `--sol`                       | `--dry-run`, `--yes`, `--merge`, `--ground`                    |
| `extraire_batiments.py` (1.6.3)        | `--sortie`, `--sans-cache`, `--vider-cache`                        | `--output`, `--no-cache`, `--clear-cache`                      |
| `iar2oar.py` (1.6.4)                   | `--liste`, `--filtre`, `--sans-imbriques`, `--marge`, `--sortie`   | `--list`, `--filter`, `--no-nested`, `--margin`, `--output`    |
| `gen_reference.py` (v44)               | `--outils`, `--sortie`, `--verifier`                               | `--tools`, `--output`, `--check`                               |
| `verif_trad.py` (v44)                  | `--glossaire`                                                      | `--glossary`                                                   |
| `NOM.config.json`                      | `tileMaxMo`, `tileMaxTri`                                          | `tileMaxMB`, `tileMaxTriangles`                                |
| `NOM.config.json`, `NOM.reglages.json` | `zoneMarker`: `discret`, `portee`, `aucun`                         | `dot`, `range`, `none`                                         |
| `NOM.config.json`, `NOM.reglages.json` | `profile`: `perso`                                                 | `private`                                                      |
| `NOM.tiles.json`                       | `budgetMo`, `wholeWeightMo`, `thresholdMo`                         | `budgetMB`, `wholeWeightMB`, `thresholdMB`                     |
| address of the page                    | `?rayon=`                                                          | `?radius=`                                                     |
| address of the viewer                  | `?tuiles=`                                                         | `?tiles=`                                                      |

The two development tools (`gen_reference.py`, `verif_trad.py`) followed in v44, and the `--update` messages start with `[update]`. Unchanged: `--analyse` (also British English) and the values that are object names, such as `door, porte`. In the tools' help, the example names of the values are also in English (`FILE`, `PATH`, `NAME`, `DEGREES`, `SHELL.html`). The history (`CHANGELOG.md`, `HISTORY.md`) keeps the names of the time.

## 11.12 JSON files of a modular region

For a `Region.html` page produced by `--modular` (or by "Export the modular structure (.zip)" in the viewer), the folder contains:

These files are those of a region with its own shell (`--modular`). For several regions in the same folder with **a single** shell, see "Single shell for several regions" below.

| File                 | Role                                                                                      | Read again at each F5 |
| -------------------- | ----------------------------------------------------------------------------------------- | --------------------- |
| `Region.html`        | shell identical for all regions, it deduces its files from its own name                   | no                    |
| `Region.glb`         | the model                                                                                 | no                    |
| `Region.config.json` | settings for **rendering the page** (see below)                                           | yes                   |
| `Region.zones.json`  | zones, portals, arrivals                                                                  | yes                   |
| `zones.json`         | fallback zones, shared by the pages of the folder that have no `.zones.json` of their own | yes                   |
| `lib/three-0.160.0/` | three.js, Draco, Meshopt, shared by all the pages of the folder                           | no                    |

### 11.12.1 Which zone file is read

In this order, stopping at the first one that gives a valid JSON list:

1. `Region.zones.json`
2. `zones.json` of the same folder, **only if** the first one is missing, inaccessible (HTTP error) or is not a list
3. otherwise: no zone

There is **no merging**: as soon as `Region.zones.json` is read, `zones.json` is ignored. A `zones.json` placed next to a region that already has its `.zones.json` therefore has no effect.

Zones marked **private** are removed when reading, in either file, unless `profile` is `private` in `Region.config.json`.

### 11.12.2 Region.config.json: the page rendering, not the viewer

It is the dictionary of settings that the page reads at startup (the same as the one embedded in a standalone page). It is **flat**. The complete list of its fields, with their type, default value, role and the option that sets them, is in **§ 11.3**; a complete sample is in `docs/samples/region.config.sample.json`.

`zones` is **always empty** there (`[]`) and `zonesLive` always empty: in modular mode, the zones are only in `Region.zones.json`.

The viewer never reads this file: it works with its own settings file (below).

### 11.12.3 `.reglages.json` and `.config.json` do not have the same structure

`<nom>.reglages.json` is the working state of the viewer ("Save to a file"). It is **nested**:

```
{ v, file, saved,
  cfg:     { rotate, hole, holeFade, ..., mapUrl, guide, ignoreViz },
  camera:  { camDir, target, zoom },
  zones:   [ ...all the zones, private ones included ],
  profile, thisReg: { card of this region for the map },
  cmd:     { script, glb, dest, mapPage } }
```

|            | `<nom>.reglages.json` (viewer)           | `<page>.config.json` (page)              |
| ---------- | ---------------------------------------- | ---------------------------------------- |
| Structure  | nested (`cfg`, `camera`, ...)            | flat                                     |
| Camera     | `camera` sub-object                      | at the root (`camDir`, `target`, `zoom`) |
| Zones      | all, private ones included               | always empty                             |
| Map        | only the card of this region (`thisReg`) | complete resolved map (`map`)            |
| Its own    | `guide`, `ignoreViz`, `cmd`, `thisReg`   | `seaSize`, `version`                     |
| Written by | the viewer                               | `glb2html.py`                            |
| Read by    | the viewer, `glb2html.py --settings`     | the exported page                        |

The conversion only goes one way:

```
<nom>.reglages.json  ->  glb2html.py --settings  ->  <page>.config.json + <page>.zones.json
```

A `.config.json` cannot be given to `--settings` (the script looks for the `cfg` key and refuses the file), nor reloaded in the viewer ("settings file not recognized"). To keep your settings, you must therefore keep the `.reglages.json`: the `.config.json` is only a derived product of it.

### 11.12.4 Which file to edit, and what overwrites it

| I want to change...                 | I edit / I run                                                  | What can overwrite it afterwards                                           |
| ----------------------------------- | --------------------------------------------------------------- | -------------------------------------------------------------------------- |
| a rendering setting (waves, sky...) | `--config-only` (see below), or `Region.config.json` by hand    | any new `--modular` or `--config-only` rewrites `Region.config.json`       |
| a zone                              | `Region.zones.json` by hand, or **Export zones (.json)** (§ 6.16) | `--modular` with `--zones` or `--settings`; `--config-only` with `--zones` |
| the working state of the viewer     | **Save to a file**                                              | nothing (it is the source)                                                 |

Without `--zones` or `--settings`, a `Region.zones.json` already present (edited by hand, for example) is not overwritten. As soon as a source of zones is given, it is rewritten.

Change a setting without touching the `.glb`, the shell or the zones:

```
python glb2html.py --settings "Region-final.glb" --config-only --wave 2 -o "Region.html"
```

The command-line options take precedence over the `.reglages.json`. Visitors see the change at their next reload.

### 11.12.5 `NOM.scenes.json`: the DJ scenes (1.15.72)

Optional file, next to `NOM.zones.json`; it serves the DJ window of the page with a shared shell (`MANUAL.md` § 5.20, `DJ_TUTORIAL.md` § 3.7 and 5.6). A list of scenes:

```json
[
 { "name": "1 Intro", "do": ["light @plateau off", "light projo-face off"] },
 { "name": "2 Spectacle", "do": ["light projo-face on", "wait 2", "light @plateau on", "perm scene start"] }
]
```

| Key    | Type         | Rule                                                                     |
| ------ | ------------ | ------------------------------------------------------------------------ |
| `name` | text         | 40 characters at most; with no name, the scene is called "Scene N"        |
| `do`   | list of text | 200 commands at most, one per line of text; `#` starts a comment          |

- 32 scenes at most; the following ones are ignored.
- Commands: `light ZONE|Z1,Z2|@GROUPE on|off`, `radio ZONE on|off`, `perm ZONE start|stop` (also `attente`, `video`, `lancer`, `arreter`), `live ZONE pause|resume|stop`, `mute on|off`, `wait SECONDES` (from 0 to 86,400); `light @os on|off` (the OAR's lights, 1.15.85), `night on|off` (or `nuit`: night imposed on everyone, or the choice given back to each one, 1.15.87), `day on|off` (or `jour`: day imposed on everyone, or the choice given back, 1.17.34).
- Settings of a spotlight (1.17.26): `light CIBLE color NOM|RRGGBB strength 5..2000 sweep on|off|reset speed 0.05..50`, one or several in a row, or `light CIBLE reset`; details: `DJ_TUTORIAL.md` § 7.2.
- A missing or unreadable file, or one that is not a list, gives "no scene", with no message.

## 11.13 `NOM.lights.json`: the OAR's lights (1.15.81)

`oar2glb.py` writes it next to the GLB (same name as the OAR), **only if the OAR has prims that give light or fullbright objects** (1.15.100); it removes the old one at the start of each conversion. `oars2site.py` copies it into the region's folder in the site (`NOM/NOM.lights.json`), for a single GLB as for tiles, and removes it if the region converted again has none. `oar2glb.py --lights-only` (1.15.90) rewrites it without doing the conversion again. **The page with a shared shell reads it** (1.15.85, `MANUAL.md` § 5.26): the lights nearest the visitor are turned on (ten by default, `oarMaxLights` key), and the prim that carries each one glows; the objects of `bright` are drawn unlit. In tiles too (1.15.105): an object glows as soon as its tile is loaded. It can be edited by hand (colour, intensity, range, removing an entry); a new conversion or `--lights-only` overwrites it. Frozen format: `version` 1, new keys are added without changing the old ones.

```json
{
 "version": 1,
 "generator": "oar2glb 1.15.100 (10/12/2026)",
 "frame": "gltf",
 "lights": [
  { "name": "Lanterne", "uuid": "…", "position": [144.068, 23.664, -124.368], "color": [1.0, 0.8, 0.5],
    "intensity": 1.0, "radius": 8.0, "falloff": 2.0, "cutoff": 0.0, "invisible": false, "faces": [5] },
  { "name": "Projo", "uuid": "…", "position": [100.0, 25.0, -98.0], "color": [1.0, 1.0, 1.0],
    "intensity": 1.0, "radius": 20.0, "falloff": 0.5, "cutoff": 0.0, "invisible": false,
    "projector": { "fov": 1.0, "focus": 3.0, "ambiance": 0.25, "texture": "…", "direction": [0.0, 0.0, -1.0] } }
 ],
 "bright": [
  { "name": "Globe", "uuid": "…", "position": [120.5, 26.1, -110.2], "faces": [0] }
 ]
}
```

| Key         | Type                  | What it contains                                                                                                                 |
| ----------- | --------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `version`   | integer               | format version (1)                                                                                                               |
| `generator` | text                  | tool and version that wrote the file                                                                                             |
| `frame`     | text                  | `gltf`: the GLB frame (OpenSim X, Z, -Y, in metres; Y is the height)                                                             |
| `lights`    | list                  | one entry per prim that gives light; objects outside the region (same rule as for the GLB) are not in it; empty list (`[]`) when the file only has objects of `bright` |
| `name`      | text                  | name of the prim in the OAR                                                                                                      |
| `uuid`      | text                  | UUID of the prim                                                                                                                 |
| `position`  | list of 3 numbers     | position of the prim, GLB frame                                                                                                  |
| `color`     | list of 3 numbers     | red, green, blue from 0 to 1                                                                                                     |
| `intensity` | number                | OpenSim intensity (from 0 to 1); up to 3 for a lamp adjusted in the page (1.16.88) |
| `radius`    | number                | range in metres                                                                                                                  |
| `falloff`   | number                | OpenSim falloff (from 0 to 2)                                                                                                    |
| `cutoff`    | number                | OpenSim value, kept as is                                                                                                        |
| `invisible` | yes / no              | the prim is invisible (it is removed from the GLB, unless `--keep-invisible`); the light exists all the same                    |
| `projector` | object                | only for a projector: `fov` (angle in radians), `focus`, `ambiance`, `texture` (UUID of the projected image), `direction` (prim -Z axis, GLB frame; the real beam direction is still to be checked on a real OAR) |
| `faces`     | list of numbers       | 1.15.88: faces of the prim (0 to 8) that are fullbright or glow in the OAR, those that glow in the page when the light is on; `[]`: none (nothing glows); missing (older file, or unreadable faces): the page makes the face turned downward glow |
| `flicker`   | yes                   | 1.15.235, optional: light of a flame (a part of the same linked object, 1.5 m away at most, plays a frame-by-frame texture animation); the page makes it flicker (`MANUAL.md` § 5.26); missing: steady light |
| `night` | yes | 1.15.271, optional: lamp that a script drives by the sun; the page turns it on at night and off by day (`MANUAL.md` § 5.26); absent: permanent light |
| `nightColor`, `dayColor` | lists of 3 numbers | 1.15.271, optional, with `night`: colour the script gives to the lamp when on and when off (red, green, blue from 0 to 1) |
| `click` | yes / no | 1.16.16, optional: lamp that a click turns on and off; `true`: on in the OAR, `false`: off. Intensity, range and colour are those of the lamp when on |
| `tap` | list of `{"n", "p"}` | 1.16.16, with `click`: name and place (frame of the GLB) of the parts to click; since 1.16.40, also those of a switch in another object |
| `off` | yes | 1.16.88, optional: lamp turned off from the page (`MANUAL.md` § 5.26); absent: on. The page reads a range up to 60 m |
| `bright`    | list                  | 1.15.100, optional: one entry per visible fullbright prim that carries no light: `name`, `uuid`, `position` (as for a light) and `faces` (fullbright faces only; glow alone does not count); the page draws these faces unlit, by day as by night (`MANUAL.md` § 5.26); missing: no such object |

Read from the OAR (OpenSim's code): the light in the prim's XML (`LightEntry` and its values), otherwise in extra parameter 0x20; the projector only in extra parameter 0x40. A projector whose light is not switched on gives no light: it is not written.

## 11.14 `NOM.particles.json`: the OAR's particles (1.15.240)

`oar2glb.py` writes it next to the GLB (same name as the OAR), with the `NOM.particles/` folder of textures, **only if the OAR has particle systems**; otherwise it removes the old ones. `oars2site.py` copies them into the region's folder in the site and removes them if the converted region no longer has any. `oar2glb.py --particles-only` rewrites them without converting again; `--no-particles` does not write them. **The page reads it** since 1.15.243 (`MANUAL.md` § 3.4); a standalone page contains it, with its images (1.15.275, `MANUAL.md` § 6.18). Fixed format: `version` 1.

The `<ParticleSystem>` block of each prim is decoded the way the Second Life viewer does it (`indra/llmessage/llpartdata.cpp`): these are the values OpenSim sends to the viewer, not those of the script.

```json
{
 "version": 1,
 "generator": "oar2glb 1.15.240 (17/12/2026)",
 "frame": "gltf",
 "sources": [
  { "name": "Feu de camp", "uuid": "…", "position": [120.5, 22.1, -80.3], "rotation": [0.0, 0.0, 0.0, 1.0],
    "pattern": "explode", "burstRate": 0.0781, "burstCount": 2, "burstRadius": 0.0, "speed": [0.2, 0.0117], "angle": [0.0, 0.0],
    "newAngle": false, "objectRelative": false, "srcMaxAge": 0.0, "startAge": 0.0, "omega": [0.0, 0.0, 0.0], "accel": [0.0, 0.2, 0.0],
    "maxAge": 6.8984, "startColor": [0.2, 0.0, 0.0, 0.0], "endColor": [1.0, 1.0, 1.0, 0.0], "startScale": [0.0, 0.0], "endScale": [2.1875, 2.1875],
    "flags": ["interpColor", "interpScale", "wind", "emissive"], "texture": "8a3e…-….png" }
 ]
}
```

| Key              | Type                 | What it holds                                                                                                                                  |
| ---------------- | -------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `version`        | integer              | format version (1)                                                                                                                             |
| `generator`      | text                 | tool and version that wrote the file                                                                                                           |
| `frame`          | text                 | `gltf`: the GLB's frame (X, Z, -Y of OpenSim, in metres; Y is the height)                                                                      |
| `sources`        | list                 | one entry per prim that emits particles; objects outside the region (same rule as for the GLB) and unreadable systems are not in it          |
| `name`, `uuid`   | text                 | the prim's name and UUID                                                                                                                       |
| `position`       | list of 3 numbers    | the prim's position, GLB frame                                                                                                                 |
| `rotation`       | list of 4 numbers    | the prim's rotation in the world (root × local for a linked part), quaternion x, y, z, w of the GLB frame; OpenSim's local Z axis (direction of the `angle` and `cone` patterns) becomes the local Y axis |
| `pattern`        | text                 | `drop` (no speed), `explode` (in all directions), `angle` (in a plane), `cone`, `cone_empty`, `none`                                          |
| `burstRate`      | number               | seconds between two bursts (0.01 at least)                                                                                                     |
| `burstCount`     | integer              | particles per burst                                                                                                                            |
| `burstRadius`    | number               | starting distance from the source, in metres                                                                                                   |
| `speed`          | list of 2 numbers    | starting speed, minimum and maximum (m/s)                                                                                                      |
| `angle`          | list of 2 numbers    | inner and outer angles of the `angle` and `cone` patterns (radians)                                                                           |
| `newAngle`       | yes / no             | angles in the viewer's "new" sense; no: the old computation (one more rotation by the outer angle)                                           |
| `objectRelative` | yes / no             | speed and acceleration in the prim's frame (source flag)                                                                                       |
| `srcMaxAge`      | number               | the source's lifetime in seconds; 0: endless                                                                                                  |
| `startAge`       | number               | the source's age at the start (seconds)                                                                                                        |
| `omega`          | list of 3 numbers    | rotation of the system (rad/s), GLB frame                                                                                                      |
| `accel`          | list of 3 numbers    | acceleration of the particles (m/s²), GLB frame                                                                                               |
| `maxAge`         | number               | lifetime of a particle (seconds)                                                                                                               |
| `startColor`, `endColor` | lists of 4 numbers | red, green, blue, opacity from 0 to 1, at the start and at the end of life                                                             |
| `startScale`, `endScale` | lists of 2 numbers | width and height in metres, at the start and at the end                                                                                |
| `flags`          | list of texts        | `interpColor`, `interpScale`, `bounce`, `wind`, `followSrc`, `followVelocity`, `targetPos`, `targetLinear`, `emissive`, `beam`, `ribbon`       |
| `glow`           | list of 2 numbers    | optional: glow at the start and at the end (0 to 1)                                                                                            |
| `blend`          | list of 2 numbers    | optional: source and destination blending (viewer codes; without the key: normal alpha)                                                       |
| `texture`        | text or `null`       | PNG file in `NOM.particles/` (256 pixels on a side at most, transparency kept); `null`: no texture, or texture missing from the OAR or unreadable (the page will take its default texture, like the viewer) |
| `target`         | list of 3 numbers    | optional: position of the target object when it is another object of the OAR; without the key: the target is the source itself (target missing or equal to the prim, as in the viewer) |

## 11.15 `NOM.doors.json`: the OAR's doors and drawers (1.15.272)

`oar2glb.py` writes it next to the GLB (same name as the OAR), **only if a script of the OAR opens something**; otherwise it removes the old one. `oars2site.py` copies it into the region's folder in the site and removes it if the region converted again has none. `oar2glb.py --doors-only` and `oars2site.py --doors-only` rewrite it without redoing the conversion; `--no-doors` does not write it. The page reads it next to the GLB (`MANUAL.md` § 5.28); a standalone page contains it (1.15.275). Frozen format: `version` 1.

```json
{"version": 1, "generator": "oar2glb 1.15.273 (22/12/2026)", "frame": "gltf", "doors": [
{"d":0.5,"moves":[{"parts":[{"n":"Porte","p":[10,30,-20]}],"c":[10,30,-20],"k":[[0,0,0,0,0,0,0,1],[0.5,0,0,0,0,-0.707107,0,0.707107]]}],"touch":[{"n":"Porte","p":[10,30,-20]}],"close":3}
]}
```

| Key | Type | What it contains |
| --- | --- | --- |
| `version` | integer | format version (1) |
| `generator` | text | tool and version that wrote the file |
| `frame` | text | `gltf`: the GLB frame (X, Z, -Y of OpenSim, in metres; Y is the height) |
| `doors` | list | one entry per door or drawer; objects outside the region are not in it |
| `d` | number | duration of the opening, in seconds |
| `moves` | list | one movement per leaf: `parts` (the parts moved, each with its name `n` and its position `p`), `c` (the pivot) and `k` (the steps) |
| `k` | list of lists | steps of 8 numbers: time in seconds, displacement x, y, z in metres, rotation x, y, z, w (quaternion) around the pivot; world axes, from the closed door |
| `touch` | list | optional: parts to click (`n`, `p`) |
| `bump` | yes | optional: opens on contact |
| `near` | list | optional: opens on approach; each point has its position `p` and its radius `r` in metres |
| `zones` | list | optional: invisible boxes that open it when crossed: centre `p`, rotation `q`, half-sizes `h` |
| `close` | number | optional: seconds before it closes by itself; absent: the door stays open |
| `snd` | object | optional (1.16.6): noise when opening (`open`) and when closing (`close`), each `[id, volume]`; `id`: a key of `sounds`, or an empty text for an ordinary door noise, played by the page |
| `sounds` | object | optional (1.16.6), at the root: the sounds named, 8-character key and content of the OGG or WAV file in base64; 300 KB at most per sound, 1.5 MB for the region |

A part is found in the GLB by its name and its position, within 1 cm.

**The same doors in the GLB** (1.16.8): `extras.oarDoor` on the nodes, and `asset.extras.doorSounds` (same sounds as `sounds`) in the header of the GLB or of the tile. Keys of `extras.oarDoor`: `k` (name of the door for the room), `d` (duration), `m` (movement of the node in its own frame: pivot `c`, steps `s` of 8 numbers like `k` above), `t` (1: part to click); the first node that moves also has `close`, `snd`, `bump`, `near` and `zones`, in its frame.

**The seats in the GLB** (1.16.10): `extras.sits` on the nodes, 32 seats at most: `p` (place, in metres) and `f` (direction of the gaze), in the frame of the node, without its scale.

## 11.16 `extras.kfm` in the GLB: programmed movements (1.15.269)

This is not a file: `oar2glb.py` writes it in the object's node, inside the GLB, and `glb2tiles.py` keeps it in the tiles. The page replays the movement (`MANUAL.md` § 3.4); another GLB reader ignores it.

```json
{ "name": "Pompe", "extras": { "kfm": { "d": 4.0, "k": [[0, 0, 0, 0, 0, 0, 0, 1], [2, 0, 0.5, 0, 0, 0, 0, 1], [4, 0, 0, 0, 0, 0, 0, 1]] } } }
```

| Key | Type | What it contains |
| --- | --- | --- |
| `d` | number | duration of a cycle, in seconds |
| `k` | list of lists | steps of 8 numbers: time in seconds, displacement x, y, z, rotation x, y, z, w (quaternion), in the node's frame, from its pose in the file |
| `c` | list of 3 numbers | optional: centre of rotation, when it is not the node's origin |

## 11.17 `categories.json`: categories and descriptions of the map (1.15.276)

Optional, next to `regions.json`. `categories_carte.py` writes it from an Excel table (`MANUAL.md` § 9.23); `carte.html` reads it. Missing or unreadable: the map works without categories.

```json
{ "version": 1, "regions": { "atoll": { "cat": ["Island", "Nature"], "by": "Klaatou", "desc": { "fr": "Un lagon.", "en": "A lagoon." } } } }
```

| Key | Type | What it contains |
| --- | --- | --- |
| `version` | number | 1 |
| `regions` | object | one entry per region; the key is its folder (`Region` in `index.html?region=Region/Region`), in lower case |
| `cat` | list of texts | categories, in English; the page translates those it knows; `To Check` becomes "To sort" |
| `by` | text | optional: creator, 80 characters at most |
| `desc` | object | optional: `fr` and `en`, 800 characters at most each, shown as text |

## 11.18 `NOM.teleports.json`: the teleport panels of the OAR (1.16.25)

`oar2glb.py` writes it next to the GLB, **only if a teleporter of the OAR stays in the region**; otherwise it removes the old one. `oars2site.py` copies it into the folder of the region in the site. `--teleports-only` (both tools) redoes this file alone. It can be edited by hand; a new conversion overwrites it.

```json
{"version": 1, "generator": "oar2glb 1.16.25 (25/12/2026)", "frame": "gltf", "teleports": [
{"n":"Unicorn temple","at":[120,24,-88],"to":[181,22,-127],"f":[1,0,0]},
{"n":"Central Plaza","at":[83,23,-114],"to":[150,23,-100],"f":[0.7071,0,-0.7071],"tap":[{"n":"Central Plaza","p":[83,23,-114]}]}
]}
```

| Key | Type | What it contains |
| --- | --- | --- |
| `version` | integer | version of the format (1) |
| `frame` | text | `gltf`: the frame of the GLB (X, Z, -Y of OpenSim, in metres; Y is the height) |
| `teleports` | list | one entry per panel, or per button |
| `n` | text | optional: name shown in the Arrivals window; absent: "Panel" and the position |
| `no` | integer | optional (1.16.26): number of the button, added to the name ("Alpha Centauri no. 7", or "Panel no. 7" without `n`) |
| `at` | list of 3 numbers | place of the panel |
| `to` | list of 3 numbers | arrival |
| `f` | list of 3 numbers | optional: direction of the gaze on arrival |
| `tap` | list | optional: parts to click (`n`, `p`); absent: seat teleporter, which the page recognises in the GLB |
| `in` | yes | optional: passage that one enters instead of clicking; not in the list |
| `not` | list | optional (1.16.27), next to `teleports`: distant seats of the GLB (`n`, `p`) that are not teleporters; the page does not lead there |

## 11.19 `NOM.vehicles.json`: the vehicles of the OAR (1.16.30)

`oar2glb.py` writes it next to the GLB, **only if the OAR has an object with a vehicle script**; otherwise it removes the old one. `oars2site.py` copies it into the folder of the region in the site. `--vehicles-only` (both tools) redoes this file alone. It can be edited by hand; a new conversion overwrites it.

```json
{"version": 1, "generator": "oar2glb 1.16.30 (26/12/2026)", "frame": "gltf", "vehicles": [
{"n":"Red bike","p":[120,24,-88],"t":"car","f":[1,0,0],"v":[2,15,30,60],"r":15,"a":0.9,"s":[120.2,24.7,-88],"seat":[119.55,24.15,-88],"d":[1,0,0],"snd":{"start":["1f2e3d4c",1],"loops":[[0,"5a6b7c8d",1],[15,"9e8f7a6b",1]]}}
], "sounds": {"1f2e3d4c": "T2dnUw..."}}
```

| Key | Type | What it holds |
| --- | --- | --- |
| `version` | integer | version of the format (1) |
| `frame` | text | `gltf`: the frame of the GLB (X, Z, -Y of OpenSim, in metres; Y is the height) |
| `vehicles` | list | one entry per vehicle |
| `n`, `p` | text, list of 3 numbers | part that designates the vehicle: its name and its place |
| `t` | text | `car`, `boat` or `fly` |
| `f` | list of 3 numbers | optional: front of the vehicle |
| `v` | list of numbers | optional: speed of each gear, in m/s; absent: speeds of the page |
| `r` | number | optional: reverse, in m/s |
| `a` | number | optional: response time of the engine, in seconds |
| `s`, `d` | lists of 3 numbers | optional: driver's place written in the script, and direction of his gaze |
| `seat` | list of 3 numbers | optional (1.16.31): top of the seat, once the shift of the body by the driving animation is counted; comes before `s` |
| `snd` | object | optional: `start` (sound and volume) and `loops` (from which speed, sound, volume) |
| `sounds` | object | optional, beside `vehicles`: the sounds, in base64 (4 MB at most per region) |

**In an exported GLB** (1.16.32): the same entry, without `n`, `p` or `sounds`, is in `scenes[0].extras.vehicle`, with `version` at 1; places and directions in the frame of the file. The sounds are in `asset.extras.vehicleSounds`. On import, the page keeps at most 6 million characters of imported sounds.

## 11.20 `NOM.slides.json` and `NOM.slides/`: the objects that change picture (1.16.36)

`oar2glb.py` writes them next to the GLB, **only if the OAR has such an object**; otherwise it removes the old ones. `oars2site.py` copies them into the folder of the region in the site. `--slides-only` (both tools) redoes them alone. The file can be edited by hand; a new conversion rewrites it. The places are in the frame of the GLB.

```json
{"version": 1, "generator": "oar2glb 1.16.36 (26/12/2026)", "frame": "gltf", "slides": [
{"tap": [{"n": "Tapis", "p": [100.0, 22.0, -90.0]}], "on": [{"n": "Tapis", "p": [100.0, 22.0, -90.0], "img": ["", "0a1b2c3d-0000-4000-8000-000000000001.jpg"]}]},
{"every": 10.0, "on": [{"n": "Ecran", "p": [120.0, 25.0, -90.0], "f": [1], "nf": 6, "img": ["", "0a1b2c3d-0000-4000-8000-000000000002.jpg", "0a1b2c3d-0000-4000-8000-000000000003.png"]}]}
]}
```

| Key | Type | Role |
| --- | ---- | ---- |
| `every` | number | seconds per picture: the object runs by itself; absent: on click |
| `random` | boolean | optional: shuffled order, the same for everyone |
| `tap` | list | parts to click (`n`: name, `p`: place): next picture |
| `back` | list | optional: parts to click: previous picture |
| `on` | list | the parts that change, together |
| `on[].n`, `on[].p` | text, `[x, y, z]` | name and place of the part |
| `on[].f` | list | optional: numbers of the faces; absent: all |
| `on[].nf`, `on[].g` | number, list | optional: number of faces of the part, and mark of a face in a compressed tile |
| `on[].img` | list | files of `NOM.slides/`, in order; `""`: the picture of the GLB; as many pictures for each part of `on` |

## 11.21 `NOM.effects.json` and `NOM.effects/`: the fires, smokes and fountains on click (1.16.41)

`oar2glb.py` writes them next to the GLB, **only if the OAR has such an object**; otherwise it removes the old ones. `oars2site.py` copies them into the folder of the region in the site. `--effects-only` (both tools) redoes them alone. One entry per part; the places are in the frame of the GLB.

```json
{"version": 1, "generator": "oar2glb 1.16.41 (27/12/2026)", "frame": "gltf", "effects": [
{"n": "torch", "p": [74.0, 23.0, -233.0], "on": true, "particles": true, "sound": {"file": "0a1b2c3d-0000-4000-8000-000000000001.ogg", "gain": 1.0, "radius": 20.0}, "tap": [{"n": "torch", "p": [74.0, 23.0, -233.0]}]}
]}
```

| Key | Type | Role |
| --- | ---- | ---- |
| `n`, `p` | text, `[x, y, z]` | name and place of the part that burns, smokes or sounds |
| `on` | boolean | on in the OAR |
| `for` | number | optional: short effect, time in seconds |
| `tap` | list | parts to click (`n`: name, `p`: place) |
| `particles` | boolean or object | optional; `true`: source already in `NOM.particles.json`; object: a source in the same format, given by the script |
| `sound` | object | optional: `file` (file of `NOM.effects/`), `gain`, `radius` in metres |
| `light` | object | optional: lamp controlled by a menu, in the format of `NOM.lights.json` |
| `hide` | list | optional (1.16.42): drawn flames, hidden when the fire is off (`n`, `p`) |

## 11.22 `extras.pilote` in the GLB: an object made drivable (1.16.49)

This is not a file: the page writes it in the object's node, when the region, a tile or the object alone is exported, if the creator made it drivable or set a vehicle of the OAR (`MANUAL.md` § 5.30). It reads it again on opening. A malformed entry is ignored. Blender keeps it if **Custom Properties** is ticked on export.

```json
{ "name": "Voiture", "extras": { "pilote": { "t": "car", "f": [1, 0, 0], "m": 40, "b": 1, "s": [0.4, 0.6, -0.3], "d": [1, 0, 0], "i": null } } }
```

| Key | Type | What it contains |
| --- | --- | --- |
| `t` | text | kind: `car`, `moto`, `boat`, `fly`, `heli` or `sub` (`moto` and `heli` since 1.16.53) |
| `f` | list of 3 numbers | front of the vehicle, in the object's frame |
| `m` | number | top speed, in m/s, from 1 to 400; the gears come from it |
| `b` | 0 or 1 | engine noise |
| `s` | list of 3 numbers, or `null` | driver's place, in the object's frame; `null`: original place |
| `d` | list of 3 numbers, or `null` | direction of the driver's gaze; only with `s` |
| `i` | list of 2 numbers, or `null` | tilt of the driver, in radians (1.16.51); only with `s` |

## 11.23 `assistant.json`: the AI assistant of the home page (1.16.60)

Written by hand, next to `assistant_server.py` or given by `--config`. It holds keys: never publish it. Sample: `assistant.sample.json`. Installation: `SIMPLE_PROCEDURES.md` § 28.

| Key | Type | Default | What it contains |
| --- | --- | --- | --- |
| `origins` | list of texts | empty | addresses of the sites allowed to ask questions; required |
| `services` | list of objects | empty | the AIs, in the order in which to try them (next table) |
| `scripts` | text | empty | page written by `scripts_oar.py`, relative to this file |
| `map` | text | empty | world map (1.16.87): `https://...` address or folder that contains `regions.json` and `categories.json`; empty: the first site of `origins` that has them |
| `perVisitorPerDay` | number | `10` | questions per visitor and per day |
| `perDay` | number | `300` | questions per day, all visitors together |
| `maxWaiting` | number | `4` | questions handled at the same time; beyond, "busy" |
| `log` | text | empty | log of the questions, relative to this file; empty: no log |
| `guide` | object | empty | 1.16.98: Orbia, the AI guide (table below); absent: no question from Orbia is accepted |

**`guide`**, read by `orbia.py` and by the assistant (`MANUAL.md` § 10.33):

| Key | Type | Default | What it holds |
| --- | --- | --- | --- |
| `key` | text | empty | the key given to `presence_server.py --guide-key`, at least 8 characters |
| `regions` | list of texts | empty | names of the regions where Orbia goes, as on the map; `"*"`: all |
| `presence` | text | empty | address `wss://...` of the presence server; only needed with `"*"` when the map shows several servers: the key is sent to that one only |

**An AI of `services`**:

| Key | Type | Default | What it contains |
| --- | --- | --- | --- |
| `name` | text | `?` | name written in the console |
| `url` | text | (required) | address of the AI, up to `/v1`; it must speak like OpenAI (`/chat/completions`) |
| `key` | text | (absent) | key of the service. Empty, or absent for Groq and OpenRouter: the AI is skipped. Absent for a local AI: it is called without a key |
| `model` | text | `local` | name of the model |
| `perDay` | number | `0` | requests per day to this AI; `0`: no limit |
| `memory` | number | `1500` | 1.17.8: characters of conversation and memories that Orbia gives to this AI, on top of the 14,000 or so of each question (60,000 at most; `0`: none). Count one token for 3.5 characters, within the context of the AI and, online, its rate per minute |
| `timeout` | number | `60` | wait for the answer, in seconds |
| `parallel` | number | `1` | requests at the same time to this AI |
| `extra` | object | empty | fields added to the request, specific to the service: `max_tokens` (700 without it), `reasoning`, `reasoning_effort`, `chat_template_kwargs` |
