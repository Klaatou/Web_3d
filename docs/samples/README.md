# File examples (`docs/samples/`)

This folder holds **one example of each JSON file** that the page, the viewer, the tools and the presence server read or write. A JSON file cannot hold comments: the meaning of each field is explained in `REFERENCE_JSON.md` (column "Reference" of the tables below). What you find here are **real files, complete and valid**.

**Using them**: copy the example, rename it, change the values. In the examples the region is called `Region`: for a region "Atoll", `region.config.sample.json` becomes `Atoll.config.json` and `Atoll` replaces `Region` in the values that contain it (`room`, `tiles`, the addresses). The addresses are written `ADRESSE`: put yours. The `tests/samples.py` test checks that each example is accepted by the real code that reads it: they therefore stay correct when the code changes.

## Files of a region and of the site

| Example | Real file | What it is for | Reference |
| --- | --- | --- | --- |
| `region.config.sample.json` | `NOM.config.json` | the settings the page reads at start-up (sea, walking, chat, presence, map, tiles); written by `glb2html.py`; flat | § 11.3 |
| `region.zones.sample.json` | `NOM.zones.json` | the zones of a region: arrivals, portals, links, command, pictures, radio, music, video screens (the list is further down) | § 11.4 |
| `region.scenes.sample.json` | `NOM.scenes.json` | the DJ scenes: buttons of the DJ window that play a sequence of commands (next to `NOM.zones.json`) | § 11.12.5 |
| `region.tiles.sample.json` | `NOM.tiles.json` | the tile index of a large region, written by `glb2tiles.py`; not to be edited by hand | § 11.7 |
| `region.reglages.sample.json` | `NOM.reglages.json` | the viewer's working state, written by the "Save to a file" button: the settings, **all** the zones (private ones included), the camera framing, the region's card for the map and the command summary; nested; read back by the viewer and by `glb2html.py --settings` | § 11.8 |
| `default.sample.json` | `default.json` | the region opened when the address has no `?region=` | § 11.5 |
| `regions.sample.json` | `regions.json` | the world map: one card per region (name, place, address, presence, thumbnail) | § 11.6 |
| `disposition.sample.json` | `disposition.json` | the place of the help, information and arrivals windows, saved by the page's Settings | § 11.9 |

## The zones of the sample

`region.zones.sample.json` contains 19 zones (`REFERENCE_JSON.md` § 11.4):

- arrivals: `default`, `gallery`
- portals: `to-gallery` (same region, by walking into it), `to-other-region` (other region, sign), `back-home` (name shown)
- web links: `website`, `door-info` (linked to the `Door#2` object)
- Home Assistant command: `light-on` (private, with confirmation)
- picture: `painting-1` (optional `link` key: page opened on click)
- radio (`radio`): `dance-floor` (streams of the `radio` list, played within range in walk mode; optional `poster` cover and `posterLink` page, shown in the Sound window; the second stream has its own cover and link in a floating window)
- music (`music`): `ambiance` (files of the `audio` folder, with a `poster` cover and a `posterLink`)
- video screens (`video`): `screen-clip` (one file, with sound), `screen-list` (a folder of videos), `screen-link` (screen with a link: the title opens a floating window), `screen-portal` (screen with a portal, started when walking up to it, `actionRadius`)
- link in a floating window: `video-page` (`link` with the `frame` key)
- 3D model: `statue` (`.glb` file placed on its own, with `scale` and `solid`)
- spotlights (`light`): `stage-spot` (colour, intensity, range, angle and fixed aim point), `sweep-spot` (the aim point travels between two points, `sweep`, `speed`)

## Files of the presence server

| Example | Real file | What it is for | Reference |
| --- | --- | --- | --- |
| `presence_identities.sample.json` | `presence_identities.json` | the reserved nicknames, kept as fingerprints | § 11.10 |
| `presence_bans.sample.json` | `presence_bans.json` | the bans set by the `bannir` command (key and address as fingerprints, optional end) | § 11.10 |
| `chat_history.sample.jsonl` | file of `--history-file` | the chat history, one line per message | § 11.10 |
| `visits.sample.jsonl` | file of `--visits` | the visit log, one line per visit, no IP address | § 11.10 |
| `presence_visits_keys.sample.json` | `presence_visits_keys.json` | the keys (as fingerprints) that give access to a room's visit log, `visits-key` command | § 11.10 |
| `presence_creators.sample.json` | `presence_creators.json` | the hosted creators (`--creators`); written by hand | § 10.10 |
| `presence_radios.sample.json` | `presence_radios.json` | the radio stream addresses whose track title the server reads for the radio zones (`--radios`); written by hand | § 10 |

## AI assistant of the home page

| Sample | Real file | What it is for | Reference |
| --- | --- | --- | --- |
| `assistant.sample.json` | `assistant.json` | the allowed sites, the AIs and their keys, the limits; written by hand, never published | § 11.23 |

## What never goes into the tools' repository

The real files (not these examples) `*.zones.json` and `zones*.json` (Home Assistant addresses), `*.reglages.json` (private zones included), `regions.json`, `presence_identities.json`, `presence_bans.json`, `presence_visits_keys.json`, `presence_creators.json`, the logs and the `*.jsonl` files (chat history, visit log). The `.gitignore` excludes the usual ones.
