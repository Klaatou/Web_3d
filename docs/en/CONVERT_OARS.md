# Turn a folder of OARs into a web site (`oars2site.py`)

`oars2site.py` turns a folder of OpenSim region backups (`.oar`, `.tgz`) into a complete web site, one region after the other. It only runs the existing tools, in this order: `oar2glb.py`, `glb2tiles.py`, `glb2html.py` (shared shell mode), then the update of the world map. It changes neither the OARs nor the tools.

## 1. What you need

- Python 3 and Pillow (`pip install pillow`).
- The tools `oar2glb.py`, `glb2tiles.py` and `glb2html.py`: they are in `dist/`, beside `oars2site.py`. On Linux, see `MANUAL.md` § 3.11 (convoar with Mono).
- convoar: the `convoar/` folder of `dist/`, **beside `oar2glb.py`** (or the `--convoar` option of `oar2glb.py`, through `--oar2glb-arg`). If the tools are copied elsewhere, copy this folder too. Since 1.15.82, `oars2site.py` checks it before the first OAR (`oar2glb.py --check-convoar`): convoar not found, it stops without converting anything.
- Disk space and time: converting an OAR is heavy (§ 8).

## 2. Run it

One PowerShell line, the first folder holds the OARs, the second one will be the site:

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site"
```

To see what would be done, without writing anything:

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --dry-run
```

The OARs are processed one at a time, never in parallel. An OAR that is already converted (its `NOM.config.json` is newer than the OAR) is skipped; an OAR that fails is noted in its log, leaves no half-made folder if the region is new, and the next one goes on. The exit code is 1 if at least one OAR failed.

## 3. What is produced

In the site folder:

- `index.html`, `lib/`, `default.json` and `regions.json` at the root: the shared shell, created once then kept up to date; `regions.json` feeds the world map;
- `carte.html` at the root: the world map page, copied at the start if it does not exist (a map already there is never overwritten);
- each region's sea comes from the OAR's water level (key `seaM` of `NOM.config.json`, manual § 3.13); an OAR without `WaterHeight` keeps 20 m, with a warning in the log;
- one folder per region, `NOM/`, with `NOM.config.json`, `NOM.zones.json` and the GLB: `NOM.glb`, or `NOM.tiles.json`, `NOM.tiles/` and `NOM.overview.glb` when `glb2tiles.py` decides that tiles are needed (heavy regions); and, if the OAR has prims that give light, `NOM.lights.json` (1.15.81; the page turns them on, `MANUAL.md` § 5.26);
- and, if the OAR has ambient sounds (1.15.231), **music zones** added to `NOM.zones.json` and their files in `NOM/sons/`; they are ambient zones (`ambient`, 1.15.234: up to 3 at once, under the music without cutting it). Converted: the looped sounds stored in an object (fires, fountains, waves), the scripts that start a looped sound when they start, the ambient players on a timer without touch nor movement (random, silence estimated from the timer), and Grey's boxes (one zone for the day, one for the night; they are the only boxes removed from the GLB). Range: the object's, capped at 30 m (0 becomes 20 m). Sounds on touch, doors, vehicles and poses are not converted: the log counts them by script name. The zones keep a stable id (`son-X-Y-Z`): a new conversion only adds the missing ones and never changes a zone already there (a copy `NOM.zones.json.bak` is kept). A zone removed by hand comes back at the next conversion. `--oar2glb-arg=--no-sounds` turns it all off. A region already converted gets its sounds with `--force --html-arg=--update`;
- and, if the OAR has particle systems (1.15.240), `NOM.particles.json` and the `NOM.particles/` folder (their textures); the page displays them since 1.15.243 (`MANUAL.md` § 3.4). Like `NOM.lights.json`, they are replaced at each conversion and removed if the OAR no longer has any;
- and, if the OAR has scripted doors or drawers (1.15.272), `NOM.doors.json`: the page opens them (`MANUAL.md` § 5.28). Replaced at each conversion and removed if the OAR no longer has any;
- a region is then at the address `index.html?region=NOM/NOM`, served by any static web server.

The region name comes from the file name, reduced to letters, digits, `_` and `-`: `Plage Sud.oar` gives `Plage_Sud`. Two OARs that give the same name stop the tool before any work.

The name shown in the world map and in the tab (1.15.230) is the OAR's, without its extension and with the `_` read as spaces: `Anawigi's Garden.oar` gives the folder `Anawigi_s_Garden` and the name "Anawigi's Garden", `Green_Valley.oar` the name "Green Valley". It is written as the title (`title`) in the config of a new region; an update (`--html-arg=--update`) keeps the config's title. For a `regions.json` made before 1.15.230: `python .\noms_regions.py "DOSSIER Sites" "DOSSIER OARs"` (with `--dry-run`: shows without writing) puts back the OAR's name in every entry that still carries the folder name; a name chosen by hand stays as it is, a copy `regions.json.bak-AAAAMMJJ-HHMMSS` is kept.

## 4. The main options

| Option | Effect |
| --- | --- |
| `--only` | regular expression: only the OARs whose name matches |
| `--tex-size` | reduces the ordinary textures to N pixels on a side at most (§ 5) |
| `--tex-quality` | compresses the ordinary textures as JPEG of quality Q (§ 5) |
| `--pbr-size` | maximum side of the PBR textures (default 512) |
| `--split` | `auto` (default: a region that is already a single GLB in the site stays so, 1.16.2; otherwise `glb2tiles.py` decides: tiles above 350 MB before compression or 20 million triangles), `never` (a single GLB) or `always` (tiles) |
| `--thumbs` | folder of thumbnails `NOM.jpg`, `NOM.png` or `NOM.webp` for the world map |
| `--no-compress` | compresses neither the tiles nor the GLB of the region; by default they are compressed (1.15.281, 1.15.285; gltfpack, or Node through `npx`; § 11) |
| `--force` | redoes the regions already converted (overwrites their config and zones) |
| `--doors-only` | redoes only `NOM.doors.json` of the regions already in the site, without convoar; neither GLB nor config touched (1.15.273, § 11) |
| `--lights-only` | redoes only `NOM.lights.json` of the regions already in the site, clickable lamps included, without convoar; neither GLB nor config touched (1.16.16) |
| `--teleports-only` | only redoes `NOM.teleports.json` of the regions already in the site (teleport panels), without convoar; neither GLB nor config touched (1.16.25) |
| `--vehicles-only` | only redoes `NOM.vehicles.json` of the regions already in the site (vehicles), without convoar; neither GLB nor config touched (1.16.30) |
| `--slides-only` | only redoes `NOM.slides.json` and `NOM.slides/` of the regions already in the site (objects that change picture), without convoar; neither GLB nor config touched (1.16.36) |
| `--effects-only` | only redoes `NOM.effects.json` and `NOM.effects/` of the regions already in the site (fires, smokes, fountains on click), without convoar; neither GLB nor config touched (1.16.41) |
| `--sounds-only` | only reads the ambient sounds of the regions already in the site again and adds the missing ones to `NOM.zones.json`, without convoar; nothing is removed or replaced, the old file is kept as `.bak`; a sound taken out of the file by hand comes back (1.17.40) |
| `--missing-objects` | redoes the regions that lost objects at altitude or around the region (1.16.15, § 11) |
| `--reuse-glb` | uses a `NOM.glb` already beside the OAR instead of running `oar2glb.py` |
| `--keep-work` | keeps the work files of each region |
| `--work` | work and log folder (default: beside the site) |
| `--timeout-min` | stops one step after this many minutes |
| `--vendor` | local three.js folder, to work offline |
| `--tools` | folder of the three tools (default: beside the script, then `dist`) |
| `--oar2glb-arg`, `--tiles-arg`, `--html-arg` | extra argument passed to `oar2glb.py`, to `glb2tiles.py` (1.15.197; for example `--tiles-arg=--exclude --tiles-arg="Freebies 20"` drops the delivery boxes) or to `glb2html.py` (repeatable) |
| `--no-export`, `--allow-export` | 1.15.200: **`--no-export` is the default for a new region**: `noExport: true` in `NOM.config.json`, the **Export** button of an object is hidden from visitors (the creator keeps it; this is not a protection, the `.glb` files stay public, `MANUAL.md` § 7.73). `--allow-export` leaves the button. With `--html-arg=--update` the existing configuration is kept as it is, unless one of the two options is given |
| `--lang` | language of the messages: `fr`, `en` or `auto` |

Every option, with its default value: `docs/REFERENCE_OPTIONS.md`.

## 5. Setting the textures

`--tex-size` changes the number of pixels; `--tex-quality` sets the JPEG compression without changing the pixels; the two can be combined. The GLB gets lighter and the textures are less useful to whoever saves them; the geometry is not touched and the region looks softer up close. Transparent textures stay PNG (reduced if they are too large, never recompressed) and the images of PBR materials are not concerned.

To choose N without guessing:

1. At the end of each conversion, `oar2glb.py` prints the number and weight of the ordinary textures by longest-side range, before any reduction. It is in the region's log, `NOM_work/logs/NOM.log`. Example (test images):

```
[textures] 3 ordinary textures, 0.9 MB (largest side: 512 px), original sizes:
    up to 256 px: 1 textures, 0.0 MB
    257 to 512 px: 2 textures, 0.9 MB
```

2. For a GLB that already exists, `glb-stats.py NOM.glb` gives the same table.
3. To try values without redoing the conversion, `oar2glb.py --tex-only NOM.glb --tex-size 1024` writes `NOM-tex1024.glb` beside the original, which is never modified, and prints the weight before and after and the time it took. Then copy the chosen file over the region's GLB in the site.

## 6. Logs and report

The work files and the logs are written outside the site folder (by default `SITE_NAME_work`, beside it), so that they are never served by the web server:

- `logs/NOM.log`: everything the tools printed for the region, in the script's language;
- `logs/_scan-sites.log`: the update of `regions.json`;
- `conversion_report.json`: for each OAR, its state (`ok`, `skipped` or `failed`), its address, its mode (`glb` or `tiles`) and its duration, for a site's own scripts to use.

A region's work folder is removed at the end, including after a failure: the log is enough to understand.

Two messages in the log are not tool failures (batch 1.12.27):

- **"trailing backslash not doubled in names (convoar defect): repaired"**: convoar wrote an object name ending with a backslash without doubling it, which made the `.gltf` invalid ("Invalid control character"); `oar2glb.py` repairs it by itself, there is nothing to do;
- **"the OAR is damaged"**: the archive is incomplete or corrupt (interrupted download, disk); the conversion of that region stops with this message, without a trace. Download or export the OAR again.

Known case, not handled: on one region tried, convoar ended without writing its `.buf` file (return code 0); that region fails, the cause is not established.

All regions fail straight away with "oar2glb failed (code 1)": see the log of the first one. "convoar not found" means that the `convoar/` folder is not beside `oar2glb.py` (§ 1); since 1.15.82, `oars2site.py` stops before the first OAR in that case.

## 7. The published GLB can be downloaded

The page loads the region by downloading its GLB (or its tiles) and its JSON files over plain HTTP. Web_3d neither encrypts nor hides them: anyone who can open the page can save the GLB, with the geometry and the textures of the OAR, and an unreadable region name changes nothing, because `default.json` gives it.

For paid OARs, it is therefore up to you to decide what you accept to show:

- degrade the textures (§ 5);
- show only free OARs or a preview region;
- on the web server, outside Web_3d: require a login for the site folder, or refuse the requests that do not come from your own pages (this stops links from other sites, not a determined visitor).

## 8. Limits and what is not tried

- A single load measurement: an OAR of 1.45 GB took about 2 min 12 s with `--pbr-size 256`, under Windows, and memory rose to 61 GB (cause not established). Run the largest OARs first as a trial, one at a time.
- Tried with a fake convoar only: a folder of OARs converted into a site, an OAR skipped, a failure that does not block the others, tiles then back to a single GLB, thumbnails, `carte.html` copied, a `glb2html.py` failure without a half-made folder, texture options, languages, a time limit exceeded.
- Not tried: a real OAR with the real convoar, Windows, macOS, and a large region through the tiles path.

## 9. Converting again after a fix: `regions_a_refaire.py`

When `oar2glb.py` fixes a conversion defect (for instance sculpted prims upside down, 1.15.15 then 1.15.77), the regions already converted keep the defect until a new conversion. `tools/regions_a_refaire.py` says which ones to redo; it changes nothing. It is in the repository's `tools/` and can be copied beside `oar2glb.py` (it uses it to read the OAR).

**With the OAR folder only** (no GLB and no site is looked at, 1.15.79):

```powershell
python .\tools\regions_a_refaire.py "P:\chemin\OAR" --outils "P:\chemin\outils"
```

One line per OAR: number of sculpted prims, of which those with a rotated texture (those that 1.15.15 flipped on the wrong axis), number of lights, of which projectors; state "A RECONVERTIR" (sculpts), "lumieres a reprendre plus tard" (lights only), "rien" or "ILLISIBLE". The tool does not know whether a region was already converted again: each OAR concerned stays listed. It ends with a PowerShell line that runs `oar2glb.py` on each OAR to convert again; each GLB is written beside its OAR. With `--lancer` (1.15.82), it runs it itself, OAR by OAR, and ends with a summary.

**With the OAR folder and the site folder** (regions converted by `oars2site.py`):

```powershell
python .\tools\regions_a_refaire.py "P:\chemin\OAR" "P:\chemin\site" --outils "P:\chemin\outils"
```

For each OAR that has sculpted prims, it reads the region's `sculptUV` marker in the site: in `NOM.tiles.json`, otherwise in `NOM.overview.glb`, otherwise in `NOM.glb` (1.15.78). With the marker: "ok (corrige, marque)"; without: "A REFAIRE". None of these files readable: the date of `NOM.config.json` decides (option `--avant jj/mm/aaaa`, today by default). It ends with the command `oars2site.py ... --force --only "^(...)$"` for the regions to redo only; with `--lancer` (1.15.82), it runs it itself (the line is long: copied by hand, it may lose its closing quote, and PowerShell then waits for the rest with `>>`). **`--force` overwrites the config and the zones of these regions**: save them first if you edited them.

**The lights alone: `--lumieres`** (1.15.90). The criterion becomes the OAR's lights, and the OAR folder is read **with its subfolders** (convoar's `-GLTF` folders are skipped); the site is optional. For each OAR that has lights or fullbright objects without a light (1.15.100), it looks at `NOM.lights.json`: in `site\NOM\` with a site (a region not yet in the site: nothing to do), next to the OAR without a site. The file is "ok (lumieres a jour)" if it was written by `oar2glb.py` 1.15.100 or later (the one that writes the fullbright objects), otherwise "A RESCANNER". The tool ends with a PowerShell line that reads each OAR to rescan again with `oar2glb.py --lights-only --output`: a few seconds per OAR, **without convoar, the GLB is not touched**, nor the config and the zones; `--lancer` runs it itself.

```powershell
python .\tools\regions_a_refaire.py "P:\chemin\OAR" "P:\chemin\site" --lumieres --outils "P:\chemin\outils" --lancer
```

Two OARs with the same name in two subfolders write into the same region of the site: the last one read wins. A damaged OAR (truncated archive, invalid gzip) is reported as "ILLISIBLE" and the list goes on (1.15.91): it has to be downloaded again. The lights file can count fewer lights than the report: objects outside the region are left out of it, as they are of the GLB.

| Option             | Effect                                                                                                                              |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| `--outils DOSSIER` | folder of `oar2glb.py` (with `convoar\` beside it) and of `oars2site.py`, given in the commands; by default the repository's `dist\` when the tool runs from `tools\`; a missing script: no command, the report says so (1.15.80) |
| `--avant JJ/MM/AAAA` | with the site: limit date of the date criterion                                                                                   |
| `--lumieres`       | the lights alone: subfolders included, site optional; reads outdated lights files again with `oar2glb.py --lights-only` (1.15.90)  |
| `--lancer`         | after the report, runs the command: `oars2site.py` with the site, `oar2glb.py` OAR by OAR without a site (1.15.82)                  |

No command either (1.15.82) if `oar2glb.py` of the tools folder is older than 1.15.82, or if it cannot find convoar: the report says why.

What the report does not see: a region converted without `oars2site.py` and stored elsewhere than in the site folder.

## 10. Renaming a region or a group of regions: `renommer_region.py`

`tools\renommer_region.py` (1.15.201) renames a folder of a Sites tree and everything that depends on it. With no argument it opens a window: browse to the folder of a region (or of a group of regions), type the new name, **Preview** lists everything that will change and touches nothing, **Rename** applies.

What is renamed:
- the folder, and inside it the `NOM.*` files (`NOM.glb`, `NOM.config.json`, `NOM.zones.json`, `NOM.lights.json`, `NOM.jpg`, `NOM.tiles.json`, `NOM.overview.glb`, the `NOM.tiles` folder, their `.bak`);
- in `NOM.tiles.json`: `source`, `file` of the tiles and of the overview; in `NOM.config.json`: the `tiles` key and the map (`map`);
- across the tree: the addresses `index.html?region=ANCIEN/ANCIEN` (portals of the `NOM.zones.json` of the other regions, `regions.json`, `default.json`, maps), keeping the written form (`%20` or space);
- in `regions.json`: `url`, thumbnail (`thumb`) and, if the box is ticked, `name`; the box "update the region entry in regions.json" (`--no-regions-json` to untick it) leaves that file entirely untouched.

What does not move by default: the **room** (`room`, `id`). Its creator key is stored on the presence server under that name, and the visits under `glb2html_visits_SALON` in the browser: renaming it loses the creator status. The "Rename the room too" box does it anyway.

Each modified JSON keeps its old version as `.bak` next to it, with its layout (indentation, line ending). If a rename fails halfway (folder held open by another program), everything is put back as it was. Full addresses (`https://…`) are followed too and flagged in the preview: check that they point to your site.

On the command line: `python renommer_region.py FOLDER NEW_NAME` shows the preview; `--apply` applies; `--rename-room` renames the room too; `--keep-name` keeps `name`; `--root FOLDER` gives the tree root if it is not recognised (the parent that has `index.html` and `default.json`, `regions.json` or `lib\`).

Since 1.15.212, the window, the messages and the help exist in French and in English: `--lang fr` or `--lang en`, otherwise the `WEB3D_LANG` environment variable, otherwise the system language. `python build.py` also writes a standalone copy in `dist\renommer_region.py`.

Since 1.15.219, the tool can also rename the `site` folder of an **example package** (a "flat" region: `index.html`, `default.json` with the region's name and the `NOM.*` files in the same folder, with no separate folder for the region). Choose that folder itself: the folder keeps its name, only the `NOM.*` files are renamed, and `default.json` and `regions.json` follow (address `?region=NOM`). Same rules as for a Sites tree, so the room (`room`, `id`) only changes when asked. The packages' rename scripts (`renommer-region` and their equivalents) remain usable without the tool; unlike them, the tool also renames the "About" texts `NOM.about.*.txt`.

## 11. Updating regions already converted (batches 1.15.221 to 1.15.273)

These batches changed what `oar2glb.py` takes from the OAR. A region converted before only benefits after a new conversion:

| What changes                                                                   | Batches              | Where                                  |
| ------------------------------------------------------------------------------ | -------------------- | -------------------------------------- |
| flames and other frame animations: one fixed frame, or played by the page      | 1.15.221 to 1.15.228 | GLB                                    |
| ambient sounds as music zones                                                  | 1.15.231, 1.15.234   | `NOM.zones.json`, `NOM/sons/`          |
| flickering flame lights                                                        | 1.15.235             | `NOM.lights.json`                      |
| sculpts rebuilt like the viewer                                                | 1.15.236, 1.15.237   | GLB                                    |
| spinning objects                                                               | 1.15.238             | GLB                                    |
| particles                                                                      | 1.15.240             | `NOM.particles.json`, `NOM.particles/` |
| phantom parts, textures that scroll, rotate or zoom                            | 1.15.241             | GLB                                    |
| flexible prims: walk-through, bent by the page                                 | 1.15.259, 1.15.261   | GLB                                    |
| floating texts (`llSetText`)                                                   | 1.15.263             | GLB                                    |
| programmed movements (pumps, drones, shuttles) | 1.15.269 | GLB |
| night lamps | 1.15.271 | `NOM.lights.json` |
| doors and drawers | 1.15.272, 1.15.273 | `NOM.doors.json` |
| teleport panels | 1.16.14, 1.16.25 | GLB and `NOM.teleports.json` |
| vehicles | 1.16.30 | `NOM.vehicles.json` |
| objects that change picture | 1.16.36 | `NOM.slides.json` and `NOM.slides/` |
| fires, smokes, fountains on click | 1.16.41 | `NOM.effects.json` and `NOM.effects/` |

The line that redoes everything while keeping each region's configuration:

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --force --html-arg=--update --oar2glb-arg=--anim-play
```

- `--force` redoes the regions already converted; `--html-arg=--update` keeps `NOM.config.json` (title, settings, keys written by hand such as `Creator` or `oarMaxLights`) and `NOM.zones.json`. Without it, the configuration and the zones are overwritten (§ 4). Since 1.15.300, the zones placed by hand (arrivals, portals, panels, spotlights), the starting view and the sea are **moved to match** when the new model changes the frame of the page (different number of pieces, or change to tiles); a line of the log gives the gap, the old files stay as `.bak`.
- `--oar2glb-arg=--anim-play` makes the page play the texture animations (flames, continuous textures). Without it, one fixed frame is put and the continuous textures do not move (`MANUAL.md` § 3.4).
- The zones already in `NOM.zones.json` do not change; only the missing sound zones are added (§ 3).
- `NOM.lights.json`, `NOM.doors.json`, `NOM.particles.json` and `NOM.particles/` are rewritten at each conversion.
- A single region: `--only "^NOM$"`. Objects to leave out (delivery boxes): `--tiles-arg=--exclude --tiles-arg="NOM D'OBJET"` (§ 4).
- `regions_a_refaire.py` (§ 9) does not spot the regions converted before these batches.

**Compression alone** (1.15.281, 1.15.285): compress the regions already converted, without converting them again. The first line shows, the second one does it:

```powershell
python .\glb2tiles.py --compress-site "P:\chemin\site" --dry-run
```

```powershell
python .\glb2tiles.py --compress-site "P:\chemin\site"
```

- One line per region (size before and after), then a summary; a region already compressed does not change, the command can be stopped and started again. `--only "^NOM$"`: a single region.
- Also removes the `T_*.glb` tiles of an earlier conversion that `NOM.tiles.json` no longer lists.
- A region in a single GLB is compared with the original before replacing it; at the slightest difference, or if the GLB has animations, the original stays and the region is counted as an error (`MANUAL.md` § 4.2).
- A GLB changed by hand (export of the page put in place of the original) keeps its changes; make a copy first if the ordinary version may be needed again. It is `--force` (converting the OAR again) that would overwrite them.
- Node is needed (or `gltfpack` in the `PATH`). The uncompressed originals are not kept.

**The doors alone** (1.15.273), without redoing the GLBs:

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --doors-only
```

- One line per region (`[12/266] Nom : 14 porte(s) (3 s)`), then a summary; one log per region, `logs/NOM.doors.log`, in the work folder (§ 6).
- A region whose `NOM.doors.json` is newer than the OAR is skipped, unless `--force`. An OAR with no region in the site is counted, not converted.
- **Noise of the doors** (1.16.6): to add it to regions already converted, run this command again with `--force`.
- The lights (night lamps, clickable lamps) are redone the same way with `--lights-only`, or OAR by OAR: `oar2glb.py --lights-only` (`MANUAL.md` § 3.4). The programmed movements need the full conversion.

**Objects at altitude or around the region** (1.16.15): `oar2glb.py` removed them above 600 m high or 10 m from the edge. To recover them in the regions already converted, with the complete conversion, keeping settings and zones:

```powershell
python .\oars2site.py "P:\chemin\OAR" "P:\chemin\site" --missing-objects
```

Only the regions whose log (`logs/NOM.log`) shows such objects are redone. `--dry-run` lists them without doing anything. If the command is interrupted, run it again: the regions already redone are not redone.

## 12. All the scripts of the OARs, carried over or not: `scripts_oar.py`

This tool (1.16.13, in `tools/`) reads the OARs, without convoar and without changing anything. It lists **all** the scripts, region by region, with the place of the object and what the page does with them (its texts are in French):

```powershell
python .\tools\scripts_oar.py "P:\chemin\OAR" --site "P:\chemin\site" --sortie "P:\chemin\scripts_oar.html"
```

- Four states: **Repris** (carried over), **En partie** (partly), **Non repris** (not carried over), **Sans objet** (nothing to see or hear: settings, messages between scripts). They hold for a region converted with the version of the tool.
- Two files: a page to open in the browser (summary, filters by region, effect and state, search) and the same table as CSV. For what is not carried over, the page says what can be placed instead, with the destinations, addresses, images or animations found.
- `--site`: each place becomes a link that opens the region in front of the object, if it is in this folder. The site must be served (`python -m http.server 8000` in its folder); `--adresse`, or the box in the page, for another address.
- `--region MOT`: only the OARs whose name contains this word. The subfolders are read. `--max`: height above which the conversion removes the objects (10,000 m).
- **The next times** (1.16.15): `python .\tools\scripts_oar.py` is enough, the tool takes the folders and the address again (kept in `.scripts_oar.json`, in the home folder) and reads only the new or changed OARs. After an update of the tool, it reads them all again; `--relire` forces it.
- `--textes MOT` (reads all the OARs again): also writes, in a `.txt`, the text of the scripts whose effect contains this word (`--textes "lampes"`), the most common first.
- The scripts are read, not run (except those of the doors): a script that contains a function without using it is listed anyway. The music and the media of the **parcels** are there too.
