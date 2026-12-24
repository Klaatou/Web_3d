# Version history

Dates are in dd/mm/yyyy format.

French version: [`CHANGELOG.fr.md`](CHANGELOG.fr.md). The entries before 1.0.0 (v52 down to v1) are kept in French, as they were written; the complete history in French is in the file linked above.

## Unreleased

### 24/12/2026: 1.15.304 - tiled regions: flickering distant foliage
- Seen by Klaatou: when walking, in the distance, foliage flickers on bare trunks. **Cause**: when the memory reserved for tiles is full, the page unloaded distant tiles to load a nearer one, even if the room gained was not enough, then loaded them again, in a loop. The overview, shown in between, does not have the transparent foliage.
- The page now counts the room before unloading, and two tiles at about the same distance no longer push each other out.
- Test: `tests/tuiles.py` (case added: full budget, avatar standing still). `tests/v51_etoile.py`, the only failure of the full suite, was waiting for a text removed in batch 1.15.301: it now opens a region before reading the map.

### 24/12/2026: 1.15.303 - world map: category of the closed boxes
- Request from Klaatou: "Shop (vendors)" becomes "Shop (closed boxes)". The tooltip of the button and the bubble of the region explain that these are unopened OpenSim boxes, whose objects cannot be exported out of OpenSim. The spreadsheet and `categories.json` do not change.
- Test: `tests/carte_categories.py`.

### 24/12/2026: 1.15.302 - world map: time of the last arrival
- Request from Klaatou: the tooltip of each occupied region button gives the time of the last arrival, even without the watch. A region already occupied when the map opens says so: the arrival time is not known.
- Test: `tests/carte_categories.py`.

### 24/12/2026: 1.15.301 - world map: more room for the regions
- Request from Klaatou: "no visitors" is no longer written on each thumbnail; a region shows a line only when someone is there (`carte.html` and the map opened with M).
- Smaller header in `carte.html`: title, name and boxes on one line; total, search and buttons on the next. The rows of categories and letters are folded behind **Categories** and **A-Z**; the browser remembers the choice.
- Tests: `carte_categories`, `carte_pseudos`, `v47`, `v52`.

### 24/12/2026: 1.15.300 - new conversion: the zones placed by hand stay in place
- **Seen** (demo, Hobbit and Sandbox_BMoG regions): after a new conversion, portals, arrivals and panels had shifted, from a few metres to more than 200 m. **Cause**: the page centres a single-GLB region on the average of its pieces; their number changes as `oar2glb.py` improves, and a tiled region is not centred.
- `oars2site.py`, with `--html-arg=--update`: compares the old and the new model, then moves by the same gap the zones placed by hand, the starting view and the sea. A line of the log gives the gap; old files kept as `.bak`. Models too different: nothing is moved, warning.
- **Fixed**: a tiled region that became a single GLB again (`--html-arg=--update`) kept the `tiles` key in its config; the page still looked for the tiles and did not open.
- Test: `tests/recalage_zones.py`. `tests/v31.py`: the optional files of doors and particles, when absent, no longer count as errors.

### 24/12/2026: 1.15.299 - documents: updating the demo
- `SIMPLE_PROCEDURES.md` § 7: the command also updates the version, and the text explains how to replace a region of the demo.
- Manual, troubleshooting table: why the zones placed by hand shift after a new conversion, and what to do.
- No file of `dist\` changes.

### 24/12/2026: 1.15.298 - no more blue stripes on the ground
- Seen by Klaatou: from afar, the Houses region has blue stripes. **Cause**: the sea was pulled towards the camera for display, and went in front of a ground that is 1.5 m higher. It is now drawn at its real height: no need to lower it to hide the stripes.
- In global view, façades and roads no longer show stripes from afar either.

### 24/12/2026: 1.15.297 - a cross to close each window
- Request from Klaatou: the **Help**, **Information** and **Arrivals** windows have a **✕** cross at the top right, on a computer too. The H, I and L keys open them again.
- Same cross at the top of the **About**, **World map** and **Visit log** boxes, which only had a "Close" button at the very bottom.

### 24/12/2026: 1.15.296 - documents: front page of the repository and overview up to date
- The front page of the repository and the overview (still at 1.15.190) present the life of the OARs (lights, flames, particles, movements, doors, sounds), "Go back" and "Places", the shared objects, the compression and the map by categories.
- **Backspace** key in the key tables; index: lights and places visited. Two "left to do" lines already done are removed.
- No file of `dist\` changes.

### 24/12/2026: 1.15.295 - go back and places visited
- Request of Klaatou: go back to a place already visited before a jump. **Backspace**, or the **"Go back"** button, goes back jump by jump: double-click, "Go to", R, arrival, portal, "Join", map of the page; also to another region or another site (the place left goes through the address, `#from=`, cleaned at once).
- **"Places"** button: list of all the places left, search, star and name, delete, return with a click. About 20,000 places per site in the browser.
- **File on the PC** (`lieux_web3d.json`): chosen once on each site, it keeps one history for all (Edge, Chrome; page in `https`). A copy to save and load everywhere else.
- Presence server unchanged. Test: `tests/lieux.py`; choosing the file in the Windows dialog could not be tried.
- Manual § 7.75.

### 24/12/2026: 1.15.294 - OpenSim lights: more of them, and from farther away
- Request of Klaatou: see the lamps come on from farther away. The page lit 20 at most at the same time, the nearest. **"On together"** now goes up to what the graphics card accepts: 20 at least, 200 at most. The default is still 10. Same maximum for the `oarMaxLights` key.
- **"Range"** (new slider in Settings, × 1 to × 5, and `oarRange` key of `NOM.config.json`) multiplies the distance lit around each lamp.
- The walls stop all the lamps that are on, no longer only the first twenty.
- The lights are now computed in a loop in the graphics card (three.js copied it once per lamp), and a lamp out of range or facing away is skipped at once. Measured without a graphics card: same time per frame as before with 10 and 20 lamps; 100 lamps, 105 ms; 200 lamps, 172 ms.
- Tests: `tests/lumieres_max.py`, `tests/lumieres_murs.py`. Not tried: Windows, Edge, real graphics card.

### 23/12/2026: 1.15.293 - tab icon of the pages: the globe alone
- The embedded icon of `index.html`, `carte.html`, the standalone pages and the viewer is now the globe alone, without the ring, the same image as `favicon.ico`. Before, without a `favicon.ico` next to the page, the tab showed the globe with its ring, smaller.
- The "Made with Web_3d" icon (bottom right) keeps its ring. A `favicon.ico` next to the page is still preferred.
- `build.py` takes the 48 px image of `src/favicon.ico`. Test: `tests/icone.py`.

### 23/12/2026: 1.15.292 - `oar2glb.py`: terrain doubled when the messages are not in French
- **Terrain**: the tool compared a translated word ("nothing") with the French word. In English, German, Spanish and Italian, a complete convoar terrain was made again for nothing, and `--terrain-only` added the terrain a second time to a GLB that already had it. The compared word is no longer translated. Nothing changes in French.
- **Launcher** (`web3d_gui.py`): the note "default: see the help" was missing in German, Spanish and Italian.
- All the Python tools and the page were read again for this kind of error: no other case.
- Tests: `tests/terrain.py` compares the GLBs made in English, Italian and German with the French ones; `tests/gui.py` compares the five languages; `tests/textes_outils.py` refuses a translated text compared with a word written in the code.

### 23/12/2026: 1.15.291 - help about "Element"; German, Spanish and Italian reviewed and completed
- Help of the page (**H**): one line about "Element", Shift + click, "Add a part" and "Expand", in the five languages.
- **47 missing texts** in German, Spanish and Italian were shown in English: 40 in the page (modified and deleted objects, ambient sounds, move pad, state and export of the tiles, red dot of the creator) and 7 in the viewer. They are translated.
- **Review** of all the texts of the page and of the map in these three languages, except the diagnostic; 82 corrected: German and Spanish switched between the familiar and the polite form; "YouTube window" instead of floating window; "tile" instead of the word of the language; tips of Light rendering and of the pad behind the French ones; overview named in two ways; "Undersea" that meant the vessel.
- The messages of the Python tools still have lines in English in these three languages (192 texts).
- Tests: `tests/i18n.py` now refuses a missing text of the page, of the map or of the viewer in these three languages. Review not done by native speakers.
- Fixed: the key `page.pick.part.one` (1.15.288) made `tests/i18n.py` fail, which took it for a plural; it is now `page.pick.part.sel`.
- Manual § 7.70, § 7.72 and appendix, histories.

### 23/12/2026: 1.15.290 - documents of batches 1.15.288 and 1.15.289
- Manual (French and English): "Element", main part, several parts at once (§ 7.72), export of a part or a group (§ 7.73), appendix.
- `PROCEDURES.md` § 10, index and histories. No change in the code.

### 23/12/2026: 1.15.289 - "Element": several parts at once
- Requested by Klaatou: a fireplace is made of several parts (logs, stones), and "Element" only took one. A linked OpenSim object is a flat list: nothing in the file says that these parts belong together.
- **Shift + click** adds a part to the group, or removes it; the **"Add a part"** button does the same with a plain click or a finger, until it is turned off.
- **"Expand"** takes the parts of the same object that touch those already chosen (within 3 cm, from their boxes), except those over 3 m (`GROW_MAX` in `src/core.js`).
- Yellow and black outline around each chosen part; the bubble says "Element: 6 parts" with the size of the whole, and opens at a distance so as not to hide the parts nearby. A plain click on a chosen part gives the group back, elsewhere it starts again.
- Take, move, turn, enlarge, back to the start, Delete, Restore, ghost, solid and Export (a single GLB) apply to the whole group. A group cannot be driven.
- Presence: each part keeps its own reference, the server does not change. It accepts 25 positions per second and per visitor: during a move the others see the parts arrive one after the other, then all in place once dropped. On their side, collisions are rebuilt only once for a group.
- Fixed along the way: U could aim at a deleted part.
- Tests: `tests/element_groupe.py` (new: single GLB, merging, tiles, second visitor, late visitor, exports opened again). Not tested: Windows, Edge, touch screen, This_n_That. Manuals to be updated.

### 23/12/2026: 1.15.288 - "Element" button: a single part, everywhere
- **Tiled regions** (reported by Klaatou): "Element" was shown but always gave the whole object (`carryNodeFine` stopped on `TL.on`). It now takes the part that was clicked, found by its `extras.ref` reference; no region to convert again.
- **All regions**: a part with a single material also gave the whole object. On the theatre of the concert hall, 164 parts out of 726.
- **Main part alone** (requested by Klaatou): the other parts are stored under its node, so acting on it took everything along. Its shape is moved on demand to a node of its own (`userData.ownPart`, reference of the node followed by `::own`), in the page as in the exported file. A flexible or skinned main part is still taken with the whole object.
- Ghost, solid, Delete, Restore, Export, Take and Drive act on that single part. In tiles, taking a part takes the object out of its tile without moving it: nothing is lost when the tile is loaded again. Presence, tile export and region export follow; the presence server does not change.
- **The bubble says what will be taken** when "Element" is on: "Element: Door", "main part of “X”" or "(whole object)", even without `"names": true`; five languages.
- **Bubble above the chat**, which was covering its buttons.
- **Fixed along the way**: with merging of elements on, a deleted object stayed visible.
- Tests: `tests/element_partie.py` (new: single GLB, merging, tiles, second visitor, late visitor, exported files opened again); also tried with compressed tiles and with the compressed concert hall. Not tested: Windows, Edge, This_n_That, Free House Gallery II. Manuals to be updated.

### 23/12/2026: 1.15.287 - documents of batches 1.15.277 to 1.15.286
- Manual (French and English): compression of tiles and regions (§ 4.2), walls that stop the lights (§ 5.26), windows put back as on first launch (§ 7.44), OpenSim scripts and objects (§ 7.45), Settings window (§ 7.48, rewritten), exports compressed or not (§ 7.73), status line, personal link, sound alerts, appendix.
- `CONVERTIR_OARS.md` § 11, `PROCEDURES_SIMPLES.md` § 5, `REFERENCE_JSON.md` (layout file), index and histories; visitors' help of the three packages.
- `region-simple` package: the notice says to delete the line `"Creator": true` before putting the region online.
- Corrected along the way: the names `ANCIEN` and `NOUVEAU` put back in the commands of the English version of `PROCEDURES_SIMPLES.md`. No change to the code.

### 23/12/2026: 1.15.286 - Settings window in sections, with tips and adjustable size
- **Framed sections** (asked by Klaatou), in this order: Quality and files, Display, OpenSim scripts and objects, Sea, Sounds, Avatar, Chat, Controls and language, Window layout. Two columns if the window is wide enough, otherwise one. A section with nothing to show is hidden.
- **"?" tip** at the end of every line (hover, click or finger), in the five languages; the details in brackets of the labels move there.
- **Adjustable size** by dragging the bottom right corner, with scrollbars; size and place remembered by the browser (`glb2html_optsSize`). Double-click on the title: original place and size.
- **New box "Status line at the bottom of the screen"**, next to Compass and On-screen arrows; the choice is remembered.
- **"Everything as on first launch"** replaces "Original layout": places and sizes as before, and closed or folded windows are opened again (help, information, Quality, compass, arrows, status line, about).
- Sound alerts: "Chat: my nickname is mentioned", "Chat and private messages: new message"; the tip says when the beep sounds. What triggers them does not change.
- "Copy my personal link (keep it SECRET!)"; the tip says what it is for, the warning sentence under the button is removed.
- Tests: `tests/reglages_zones.py` (new); `v34`, `v36`, `v41`, `v42` and `v52` adapted to the new labels. Not tested: Windows, Edge, real touch screen. Manuals to be updated.

### 23/12/2026: 1.15.285 - compression of regions in a single GLB
- `glb2tiles.py --compress-site SITE` also handles the regions in a single file (`NOM.glb`, without `NOM.tiles.json`); before, only the regions in tiles. `oars2site.py` compresses these regions by default, like the tiles (`--no-compress` to do without); the working GLB stays ordinary.
- **Faces stay separate**, unlike in tiles: the page centres a region in a single GLB on the average of the origins of its pieces. With the settings used for tiles, the concert hall moved by 50 cm relative to the zones, and zones linked to a piece lost their target.
- **Compared with the original before replacing it** (`comparer_unique`): same nodes, names, extras, places and faces. A face without area, which gltfpack removes, is put back. At any other difference, or if the GLB has animations, the original stays and the region is reported.
- Measured here on the concert hall: 9.1 MB -> 5.3 MB, centre within 0.02 mm, same 4,058 references of objects and pieces.
- **Copyright**: gltfpack erased the one of the GLB (`--copyright`), tiles included; it is put back. Tiles already compressed are not repaired.
- Tests: `tests/compress_unique.py` (new), `tests/oars2site.py`. Not tested: Windows, Edge.

### 23/12/2026: 1.15.284 - the "Export as compressed GLB" box also applies to tiles and to the region
- **Export tile, Export modified tiles, Export region** (asked by Klaatou): the file is compressed or ordinary according to the box in Settings, whatever the original file is. **Before**: the box only applied to objects; a tile or a region came out compressed only if it already was.
- Compressed: positions to the millimetre, 8-bit normals, 15-bit UVs, like gltfpack; data gathered by kind (`glbRepack` in `src/core.js`). Nodes, names, extras, materials, images and number of faces do not change: object references and the centre of the region stay the same. Unticked: positions, normals and UVs as ordinary numbers, no extension (Blender).
- Measured here on the concert hall (region in a single GLB): 9.1 MB ordinary, 5.3 MB compressed, vertices within 0.5 mm. A 349 MB test model: 64 MB in 67 s. A file already compressed, then exported unticked, does not get back the precision of the original.
- **The box stayed hidden** when the room key was typed during the visit of a region without export (`noExport`). Fixed: it appears without F5. Its name now says what it covers (object, tile, region).
- Tests: `tests/export_region.py` (new); `tests/tuiles_objet.py` accepts a tile exported compressed. Not tested: Windows, Edge, Blender.

### 23/12/2026: 1.15.283 - objects exported as compressed GLB; flexible prims of compressed regions
- **Export** (asked by Klaatou): the GLB is compressed (`EXT_meshopt_compression`). **Export as compressed GLB** box in Settings, ticked by default, remembered by the browser for the whole site; to untick for Blender and other programs, which do not all read this format. The encoder (meshoptimizer, 24 KB) is in the page: nothing to add in `lib/`.
- Compressed export: textures without transparency are written as JPEG (quality 92) instead of PNG, if lighter. Measured on eight objects of This_n_That: 1.6 to 5 times lighter.
- Exporting a tile or a region: an imported object is compressed there if the original file already is.
- **Import GLB** reads compressed files (meshopt; Draco if the page has this decoder). **Cause**: the import did not have the decoders of the page. The meshopt decoder is now in all standalone pages.
- **Compressed region: flexible prims did not bend** (`a.getComponent is not a function`). **Cause**: interleaved normals in a compressed file. Fixed in the page; the files are good.
- `glb2tiles.py`: three regions had an **overview the browser could not read** (`invalid JSON` at compression). **Cause**: `NaN` vertices in the model, written as they were. They are now left out; `--compress-site` also repairs the overviews already written.
- Exporting a big object failed (`Maximum call stack size exceeded`). Fixed.
- Test: `tests/export_vivant.py` runs each object compressed, then ordinary.

### 23/12/2026: 1.15.282 - compression: Node crashing while closing on Windows
- **Finding** (Klaatou): on Windows, a small tile was not compressed (`Assertion failed: !(handle->flags & UV_HANDLE_CLOSING)`). **Cause**: Node crashes while closing, after gltfpack has written its file; this file was thrown away.
- `glb2tiles.py`: after this crash, the file is checked (complete, compressed GLB) and kept; if incomplete, three attempts, then the original stays. A real gltfpack error is still an error.
- Test: `tests/compress_site.py` imitates this crash.

### 23/12/2026: 1.15.281 - tiles compressed by default at conversion
- **Finding** (Klaatou): Free House Gallery I went from 678 to 1757 MB after the reconversion. **Causes**: `oars2site.py` did not compress the tiles, `--tiles-arg=--compress` was needed; the tiles of an earlier conversion, absent from the new split, stayed in the folder.
- `oars2site.py`: tiles compressed by default (gltfpack, or Node through `npx`); `--no-compress` to do without. With neither: warning at the start, tiles not compressed. A failed compression no longer makes the region fail.
- `glb2tiles.py --compress-site SITE`: compresses the regions already converted, without converting them again, and removes their old tiles; `--dry-run`, `--only`.
- `glb2html.py --tiles` removes the old tiles from the region folder (only names `T_*.glb`).
- Compression: the faces of an object of which only a part glows (`NOM.lights.json`) stay separate, otherwise the wrong face glowed; an image present several times in a tile is kept there only once.
- Measured on This_n_That: 86 -> 40 MB, 3 s. New test: `tests/compress_site.py`; `tests/compress.py` took two missing optional files for errors. Not tried: Windows.

### 23/12/2026: 1.15.280 - importing a GLB allowed to everyone by default; movable Settings window; an exported object stays alive
- **Import GLB** (request by Klaatou): the button is offered to any visitor in walk mode. `"noImport": true` in `NOM.config.json` keeps it for the creator; so does `noEdit`. Before, the room key or `Creator` was needed.
- `presence_server.py`: accepts the import of a visitor and shows it to the others, unless `noImport` or `noEdit`. **To be updated on the server**: with an older server, only the visitor sees his import. Like his other changes, it is forgotten when the room empties, unless the creator ticks “Keep”.
- `tools/config_regions.py`: `noImport` setting (`--no-import`, `--allow-import`).
- **Settings**: title bar with a cross; the window moves by its title, double-click: back under its button. Place kept by the browser and by the layout file; the fine settings of light rendering follow it.
- **Exporting then importing an object**: it keeps what makes it alive. **Finding** (Klaatou): a bush that moved in the wind came back still. **Cause**: the export only wrote the shape and the materials, and the import read nothing else. Kept: flexible prims, spinning objects, sprite sheets (flames), floating texts, parts you can walk through. A file exported before this version must be exported again. Not kept: particles, lights, sounds, doors and programmed movements.
- Tests: `tests/reglages_fenetre.py` and `tests/export_vivant.py` (new), `tests/boutons_promenade.py`, `tests/objets_partages.py`.

### 23/12/2026: 1.15.279 - walls and lights: real cases from the This_n_That region
- **Finding** (Klaatou): with the box ticked, the halos remained in front of the white houses, a bright line remained at the foot of a wooden house, and a sofa received jagged shadows.
- **Causes**: (1) the walls of these houses are fullbright in the OAR and were left out as if they were part of a lamp; (2) an obstacle less than 20 cm from the lamp was ignored (wall fireplaces 7 to 10 cm from the wall); (3) the fixed error margin was larger than the 12 cm gap between a floor and the terrain; (4) furniture counted as walls.
- `src/core.js`: a fullbright wall stops the light; an obstacle counts from 2 cm; the margin depends on the slope of the surface; only walls, floors and roofs count (at least 4 m, or flat).
- `src/core.js`: the texture of the walls is laid out four per row; with 17 to 20 lamps on together, it exceeded the size allowed in software rendering.
- Test: `tests/lumieres_murs.py` includes these cases (it fails on 1.15.278).

### 23/12/2026: 1.15.278 - walls stop the lights of the OAR
- **Finding** (Klaatou): the fire of a fireplace and a lamp lit the grass outside, through the walls. **Cause**: the page computed no shadow; a light lit everything within its range.
- `src/core.js`: for each light that is on, the distance of the first large obstacle is measured once in all directions; beyond it, the light no longer reaches. Done again only when something changes within its range (door, moved object, loaded tile).
- Stop the light: opaque parts of at least 1.5 m by 0.4 m. Let it through: window panes, foliage, small objects, and the object under 4 m that contains the lamp (lampshade, lantern, fireplace).
- “Walls that stop the light of lamps” box in Settings (five languages), ticked by default, unticked in light rendering.
- A light out of reach of a point of the image is no longer computed for that point. Measured (software rendering, ten lamps): this gain roughly makes up for the cost of the walls.
- The spotlights placed in zones (`light`) do not change. New test: `tests/lumieres_murs.py`.

### 23/12/2026: 1.15.277 - map: descriptions not validated yet are named; modular test
- `categories_carte.py`: the regions whose description is not validated yet are named, no longer only counted. `categories.json` does not change.
- `tests/modulaire.py` had been failing since 1.15.273 (“no region name written in the shell”). **Cause**: false alarm, the test region is called “boite” and a comment in `src/core.js` contains this word. The test now looks for this name between quotes, in an address or followed by an extension. The page does not change.

### 22/12/2026: 1.15.276 - world map: search, categories, occupied regions, descriptions
- **Finding** (Klaatou): `carte.html` showed “No region in the map.” for a few seconds. **Cause**: this message was shown before `regions.json` arrived. The page now says “Loading…”.
- Total: number of occupied regions and their names (“2 walkers in 1 region: Atoll”). A click on the name goes to the thumbnail and frames it. **Occupied** button.
- Search (name, creator, categories, description), category buttons with their count, letters; **All** returns to the order of `regions.json`. The bar stays visible when scrolling down, except on a narrow screen.
- Bubble on hover: creator, categories and description under the enlarged thumbnail; **i** button with a finger, and opening with the keyboard.
- New tool `categories_carte.py` (repository root): writes `categories.json`, next to `regions.json`, from an Excel table. Without this file, the map stays without categories. The map opened with M does not change.
- Five languages. New test: `tests/carte_categories.py`. Documents: manual § 9.23 (new), `REFERENCE_JSON.md` § 11.17 (new), index and histories.

### 22/12/2026: 1.15.275 - standalone page: doors, lights and particles of OARs
- **Finding**: in a standalone page (a single `.html`), the doors of an OAR did not open, its lights stayed off and its particles were missing. **Cause**: the page only read `NOM.doors.json`, `NOM.lights.json` and `NOM.particles.json` next to `index.html` (shared shell).
- `glb2html.py`: these three files and the images of `NOM.particles` are put into the page when they are next to the GLB (where `oar2glb.py` writes them). Message `[OAR] in the page: ...`. A damaged file is reported and ignored. Nothing to add to the command; the page still opens from the disk, without any request for them.
- Viewer: open the region **folder** (“Open glTF folder”, or drag it into the window), not the `.glb` alone, which a browser cannot complete. “Export standalone HTML” and the modular structure (`.zip`) then contain them. The viewer keeps them for the export but does not play them itself.
- The `index.html` shell behaves as before. Not concerned: `--modular` and `--shared-shell` pages made directly by `glb2html.py`, which still do not copy these files (`oars2site.py` does), and sounds. New test: `tests/page_autonome_oar.py`.
- Documents: manual § 6.18 (new), § 5.26, § 5.28 and § 7.73, `REFERENCE_JSON.md`, procedures, index and histories.

### 22/12/2026: 1.15.274 - documents of batches 1.15.264 to 1.15.273
- Manual: doors and drawers (§ 5.28, new), programmed movements, doors and their log lines (§ 3.1 to § 3.5), night lamps (§ 5.26), Settings boxes (§ 7.45), long click (§ 7.70), `door` message (§ 10.31), appendix up to date.
- `REFERENCE_JSON.md`: `NOM.doors.json` (§ 11.15), `extras.kfm` (§ 11.16), `night`, `nightColor` and `dayColor` keys. `CONVERT_OARS.md`: `--doors-only`, table of batches. Index and histories up to date.
- Corrected along the way: two passages still said that the page reads neither the lights nor the particles of OARs. No code change.

### 22/12/2026: 1.15.273 - doors: one line per region, and much faster
- `oars2site.py --doors-only`: redoes the doors of all the regions already in the site, without touching the GLBs or the configs. One line per region (`[12/266] Name: 14 door(s) (3 s)`), a summary, one log per region (`NOM.doors.log`). A region whose file is newer than the OAR is skipped, unless `--force`.
- **Fix** (Klaatou): `oar2glb.py` seemed stuck on some OARs. **Cause**: the scripts whose timer runs without changing anything were replayed hundreds of times, without displaying anything. Such a timer now sleeps until something changes (trial of 50 doors: from 112 s to less than one second; same doors found on Gravity, The Oil Fields and Winx). The computing limit per object, planned but never applied, now is; the object that was stopped is named. Progress is displayed every 5 seconds. Test: `tests/portes_oar.py`.

### 22/12/2026: 1.15.272 - doors and drawers of the OARs that open
- `oar2glb.py`: the door scripts are played during the conversion and the resulting movement (hinged, sliding, double door, drawer) is written in `NOM.doors.json`, `[portes]` message. No script model is assumed. Opening on click, on contact, on approach or through an invisible zone, automatic closing: what the script provides for. `--doors-only` redoes this file alone (a few seconds, without convoar or GLB), `--no-doors` does without it. `oars2site.py` copies the file with the region.
- Page: **single click** on a door to open or close it; **long click** (half a second) for the usual bubble (Pick up, Delete...); double-click and U and J keys unchanged. Closed or open, the door is solid where it is seen, even if its name contains "door" or "porte"; while it moves, it can be walked through. A door without an opening script can still be walked through as before. Exports: door closed. Tiles included.
- Open doors are seen by all the visitors of the room, even with `--no-edit-objects`. **`presence_server.py` must be replaced on the server**; with the old one, each visitor only sees his own openings.
- Settings, "OpenSim animations" group: **"Doors that open"** box (five languages).
- Left still, and counted in the message: doors that open by a change of size, shape or transparency, scripts with an access list or a menu. Checked on Gravity (31 doors), The Oil Fields and Winx (1 each). New test `tests/portes_oar.py`.

### 22/12/2026: 1.15.271 - night lamps of the OARs; pump head that could be walked through fixed
- `oar2glb.py`: a lamp driven by a script according to the sun (`llGetSunDirection` or the sun hour, with `PRIM_POINT_LIGHT`) is marked `night` in `NOM.lights.json`, with its lit and unlit colors (`nightColor`, `dayColor`) read in the script. A lamp that is off in the OAR (saved by day) is written too. The script may act on another part of the object. Message: "lamp(s) driven by the sun".
- Page: these lamps light up when it is night (Night box, or imposed night) and go off by day; dots of the overview included. The other lights do not change.
- **The GLB is not concerned**: `oar2glb.py NOM.oar --lights-only` is enough. Checked on Winx: 138 lamps. New test `tests/lampes_nuit.py`.
- **Fix** (Klaatou, The Oil Fields): the head of the pumps could still be walked through from the side, although one could stand on it. **Cause**: 1.15.270 ignored the faces seen from behind, but convoar writes some of them reversed (about 30 % of the contacts on a pump). All the faces count now.

### 22/12/2026: 1.15.270 - objects with a programmed movement: solidity follows the movement
- **Observation** (Klaatou, The Oil Fields): the moving part of the pumps can be walked through although the button says "Make phantom" (so it is solid). **Cause**: the collision kept the pose saved in the OAR; the rod at the bottom, which swings by more than one metre, was almost never there.
- Each object with a programmed movement has its own collision grid, rebuilt at the displayed pose when someone is next to it. A 10 cm rod stops the avatar, who goes round it like a post. An object that passes over the avatar does not trap him. **Make solid** also works on an object that travels (drone, shuttle): it is solid where it is. Page only: nothing to convert again. Test: `tests/mouvements_oar.py`.

### 22/12/2026: 1.15.269 - programmed movements of the OARs
- `oar2glb.py`: the programmed movement of an object (`KeyframeMotion` of the OAR, set by `llSetKeyframedMotion`) is written in `extras.kfm` of its node, `[mouvements]` message. Both OpenSim encodings are read: the .NET block, and "KFM" version 1 of recent OpenSim versions. Rules of `KeyframeMotion.cs`: straight-line move and interpolated rotation from one step to the next, loop or back and forth. Left still: object stopped in the OAR, one-way trip, loop that does not come back to its start.
- Page: the movement is replayed within 300 m and in view, set by the clock, so at about the same place for all visitors. An object that travels more than 50 cm can be walked through; an object that rocks in place stays solid. Taken in hand or driven, the object first goes back to its start, then resumes its movement where it is put down. Exports: start pose, movement kept. Tiles included.
- Settings, "OpenSim animations" group: **"Programmed movements"** box (five languages), unticked by light rendering.
- Effect: only on regions converted again. Checked on The Oil Fields (23 pumps) and Gravity (6 drones), converted here. Limit: in tiles, the object disappears with its start tile when that tile is unloaded. New test `tests/mouvements_oar.py`.

### 22/12/2026 : 1.15.268 - globes and bulbs lit, ten OpenSim lights
- Lights box ticked: the transparent faces of an object that gives light (globes) take the color of its light and small luminous objects (bulbs, 60 cm at most) glow brighter. The post keeps its texture.
- **Ten** OpenSim lights on together by default (four before), and a slider in Settings, from 1 to 20; `oarMaxLights` also goes up to 20. Page only: nothing to convert again.

### 22/12/2026 : 1.15.267 - black street lamps turned white by the Lights box
- **Finding** ("Classic Street Light - Duel Globes", HOME SAILS): in the OAR the whole lamp is fullbright; the page replaced its black texture with the plain color of the light, hence white.
- A luminous face keeps its texture and color, as in OpenSim; a white face still takes the color of the light. **Page only: nothing to convert again.** Test: `tests/lampadaire_noir.py`.

### 22/12/2026 : 1.15.266 - list of modified objects: keep all, move, resize
- **Keep all** and **Keep none** buttons in the "Modified (n)" list.
- The list moves by its title and is resized by its corner; place and size remembered by the browser; double-click on the title: back to the original. Ticking a box no longer scrolls the list back to the top. Test: `tests/panneau_modifies.py`.

### 22/12/2026 : 1.15.265 - room key typed after arriving: changes kept
- **Finding** (HOME SAILS): the page only declared itself creator when connecting. With the key typed later, "Modified (n)" showed up, but the server kept and wrote nothing until a reload.
- The page tells the server as soon as the key is typed or removed (`creator` message); what it has already changed since arriving is kept. **Needs the new `presence_server.py`**; an older server ignores the message. Test: `tests/creator_tardif.py`.

### 22/12/2026 : 1.15.264 - faster OAR conversion
- **Finding** (HOME SAILS, 12,578 parts): finding the node of each part (`match_nodes`) takes 40 s and one conversion does it about ten times; batches 1.15.259 and 1.15.263 had added three.
- `oar2glb.py`: nodes of the same name are sorted into 2.1 m cells and a part is only compared to its neighbors. Same result (compared with the former search on HOME SAILS and on random regions, `tests/match_rapide.py`).

### 22/12/2026 : 1.15.263 - floating texts of OARs
- `oar2glb.py`: the floating text of a part (`Text` and `Color` of the OAR, set by `llSetText`) is written in `extras.texts` of its node, `[textes]` message. Invisible prim (removed from the GLB): the text goes to another part of the same object, with its offset; wholly invisible object: `asset.extras.texts`, copied by `glb2tiles.py` into `X.tiles.json` (`texts`). No node added: the place of the zones does not move. Transparent text (alpha 0): left out.
- Page: texts shown with the viewer's rules (`llviewerobject.cpp`, `llhudtext.cpp`): 0.6 times the height of the prim above its center, fixed size on screen, full up to 8 m, gone at 12 m, hidden by the scenery; 60 at most. The text follows a moved or resized object, disappears with a deleted one. Tiles included.
- Settings, "OpenSim animations" group: **"Floating texts"** box (five languages), which light rendering leaves ticked.
- Effect: only on regions converted again. New test `tests/textes_flottants.py`.

### 22/12/2026 : 1.15.262 - Make solid, even an object that is walk-through from the start
- **Finding** (Klaatou): some objects can be walked through when they should not, and Make ghost then Make solid changes nothing. **Cause**: the collision grid also leaves out the `Phantom` parts of the OAR, flexible prims, materials with a foliage name and the names of `--walk-ignore`; Make solid only cancelled the choice made in the page.
- The button follows what the object really does (`forceCollide`): **Make solid** on any walk-through object, **Make ghost** on a solid one, both when only one part is walk-through. Solid by force (`userData.solid`) comes before all other reasons; the nearest choice decides (a solid element in a ghost object).
- Shared with visitors and newcomers (`objghost` with `solid`, `objsolid` in `welcome`), kept by the server like ghosts (Keep box, "Modified" list: "solid"), written in the imported object, tile and region exports (`extras.solid`), read back when opening. **Presence server to be replaced.**
- **Region export fixed**: when several objects use the same mesh, a deletion or a move was written on the last of them instead of the right one (trial: Mur1 deleted, Mur2 missing from the file). Regions exported before as a single GLB are to be checked; the tile export was not affected.
- Fixed along the way: with "Merge elements", a merged object made ghost stayed solid (it now leaves the merge); a choice already written in the file no longer counts as a change ("Modified", modified tiles). Messages: no more "(this visit)".
- New test `tests/solide_force.py`.

### 22/12/2026 : 1.15.261 - flexible prims bent by the page
- The page bends the flexible prims of OARs (`extras.flexi`, written by `oar2glb.py` since 1.15.259) with the viewer's calculation (`llflexibleobject.cpp`: gravity, wind, own force, tension, friction, limited angle). `convoar` draws them in one piece: the page cuts them into 8 slices, within 60 m of the visitor.
- Wind made up by the page (gentle, changing), for prims whose wind is not zero; 250 at most, the nearest, in view. The others take their rest curve once, then cost nothing more (unless they are moved).
- Settings, "OpenSim animations" group: **"Flexible prims"** box (five languages), unticked by light rendering; `prefers-reduced-motion`: rest curve, no wind. Exporting an object: the straight prim of the file. Tiles included.
- Documents (FR and EN): manual § 3.4, Settings and appendix, `CONVERTIR_OARS`, histories 1.15.259 to 1.15.261. New test `tests/souples_page.py`.

### 22/12/2026 : 1.15.260 - Restore no longer freezes the page in a large region
- **Finding** (HOME SAILS, a single GLB): Delete is immediate, but Restore (bubble or "Deleted" list) freezes the page until "Page not responding"; a smaller region works.
- **Cause**: outside tiles, an object's reference is its name and its rank among objects of the same name (`meshRefOf`), which needs a walk through the whole region. Restore computed it for every object of the region: n × n walks (about 80,000 objects in HOME SAILS). Same defect in Make ghost / Make solid (`ghostNodes`), on arrival with deleted or ghost objects received from the server (`applyDeletedTo`, `applyGhostTo`) and when reading the file's ghosts again (`ghostFromFile`).
- **Fix** (`src/core.js`): `refTable()` computes in a single walk the same reference for each object (same walk order, hence same rank); these five loops read it (`objRefT`). Same result, one walk instead of n. Tiles mode unchanged (the reference is already direct there).
- New test `tests/objref_table.py`.

### 22/12/2026 : 1.15.259 - flexible prims: walk-through, parameters written in the GLB
- **Finding** (diagnostic `diag_souples.py` on 266 OARs): 68,286 flexible parts (`PathCurve` 128), 29,454 of them with wind (133 OARs). `convoar` draws them as straight rigid boxes, and the page made them solid.
- **Checked in the code**: OpenSim never puts a `PathCurve` 128 part in the physics (`SceneObjectPart.cs`, `Extrusion.Flexible`); the viewer bends it as soon as `PathCurve` is 128 and takes the default values when `FlexiEntry` is false (`llvovolume.cpp`, `llprimitive.cpp`: sections 2, tension 1, friction 2, gravity 0.3, wind 0).
- `oar2glb.py`: a flexible part is phantom (`phantom_partie`): the page walks through it. New `souple_partie` (parameters clamped like the viewer, own force in glTF frame) and `souples_ecrire`: `extras.flexi = {s, t, d, g, w, f}` on the node of each flexible part, number in `asset.extras.flexi`, `[souples]` message. The page does not bend them yet (next batch).
- Effect: only on regions converted again with this `oar2glb.py`.
- New test `tests/souples_oar.py`.

### 18/12/2026 : 1.15.258 - "Delete" button, help of `--objects-dir` up to date
- Click bubble: "Delete (visit)" becomes **"Delete"** (`page.pick.delete`, five languages): since 1.15.246 a deletion is no longer limited to the visit (kept for the creator, shared with the other visitors).
- Help of `--objects-dir` (`py.presence.help.objects_dir`, five languages): the server only writes the objects kept by the creator; visitors' changes stay in memory and are forgotten when the room empties (1.15.255). `REFERENCE_OPTIONS.md` rebuilt by the build.
- Manual § 7.70 and § 7.72, procedures § 10 and § 14 (FR and EN): new label; histories: line 1.15.258. No logic touched.

### 18/12/2026 : 1.15.257 - documents up to date for shared objects (1.15.249 to 1.15.256)
- Manual (FR and EN): § 7.35, "Deleted (n)" and "Modified (n)" entries of the touch menu; § 7.72, deleted list kept on reload and completed on arrival, "Deleted objects" line of the diagnostic, shared ghost, import placed by position at export; § 7.73, counts in the export message and "Export modified tiles (n)" button; § 7.74 rewritten: shared ghosts, collisions for the others, newcomers, "Keep" box and "Modified (n)" button, server files (`SALON_hash.json`, `SALON_hash.identifiant.NOM.glb`), resetting a room, server restart; § 10.31, messages `objdel`, `objghost`, `objkeep`, `impup`, `impget`, `impdata`; appendix § 13 up to 1.15.256.
- Procedures (FR and EN): § 10, two lines ("for this visit only" was wrong since 1.15.246); § 14, introduction, export of all modified tiles, new step 8 (reset the room).
- Histories (FR and EN): lines 1.15.249 to 1.15.257.
- English CHANGELOG, entry 1.15.251: file names written as in French (`SALON_hash.identifiant.NOM.glb`), `verif_trad` error.
- `REFERENCE_OPTIONS.md` regenerated: identical, nothing to change. Still inaccurate, in the interface (`src/i18n`, outside this batch): the "Delete (visit)" label and the help of `--objects-dir` (the server no longer keeps everything visitors do). No code touched.

### 18/12/2026 : 1.15.256 - "Export modified tiles" (one zip), counts in the tile export message
- New **"Export modified tiles (n)"** button (creator, tiled region, shown once 2 tiles are modified): a single `tuiles-modifiees.zip` file with one `T_x_y_z-modifie.glb` per tile that has deleted, moved, imported or ghost objects. An import received with no remembered tile goes into the tile that contains its position.
- The "Export tile" message now shows the counts (deleted, moved, imported, ghosts) instead of leaving them in the console.

### 18/12/2026 : 1.15.255 - "Keep": the creator chooses which object changes the server keeps
- The server no longer keeps everything: a change (moved, deleted, ghost, imported) **made by the creator is kept**; a visitor's change is seen live but **forgotten when the region empties** and never written to disk. The server file only holds kept objects.
- New **"Modified (n)"** button (creator only, also in the phone menu): list of modified objects with a **Keep** checkbox per object. Ticking keeps the object (also after a server restart), unticking makes it forgotten when the region empties.
- **Shared ghosts**: "Make ghost / Make solid" is now seen by all visitors and sent to arriving visitors (before: this visit only).
- Messages added to the presence server: `objghost`, `objkeep`. The presence server must be restarted. Test: `tests/objets_partages.py`.

### 18/12/2026 : 1.15.254 - Tile export: received imports without a remembered tile are exported
- A GLB imported by another visitor and received with no loaded tile under the avatar had no remembered tile (1.15.253): the tile export wrote it nowhere. It now goes into the tile that contains its position.

### 18/12/2026 : 1.15.253 - Remote imports solid in tile mode, "Deleted objects" diagnostic
- Tiled region: a GLB imported by another visitor and received before the avatar stood on a loaded tile was placed outside the moved-objects grid: visible but **without collision**. It now always joins the moved-objects group and its grid is rebuilt.
- After an import is received, the object's collision grid is rebuilt at once, then at 1.5 s and 5 s (what "Delete" then "Restore" did by hand).
- "Copy diagnostic" shows the number of deleted objects in the list, whether editing is allowed and whether you are walking (to understand a missing "Deleted" entry in the touch menu).

### 18/12/2026 : 1.15.252 - A visitor arriving later now receives imported GLBs
- When arriving in a room where a GLB was imported, the page asks the server for it at once; if the region model is not ready yet the import fails and the page asked again immediately, **less than 0.3 s later**: the server ignores requests that close and the page waited forever. The object did not appear at all (so neither seen nor solid) for anyone arriving after the import; only those present at the time saw it. The new request now waits 1.5 s and repeats until it succeeds.

### 18/12/2026 : 1.15.251 - Collisions of moved or imported objects for other visitors, original name of imports
- When a visitor dropped an object (moved or imported), **other** visitors saw it at its new place but their collision grid stayed at the old one: they walked through it (only the one who dropped it felt it). The grid is now rebuilt for them as soon as the object is dropped (`objdrop`).
- Server: the file of an imported GLB keeps the original name: `SALON_hash.identifiant.NOM.glb` (instead of `SALON_hash.identifiant.glb`). Old files are still read as they are.

### 18/12/2026 : 1.15.250 - The "Deleted" list sees objects deleted before arrival
- An object deleted by another visitor (or before a reload) stayed hidden but was **missing from the "Deleted" list**: on arrival its tile is not loaded yet, the node was never kept, so there was no button, no menu entry and no way to restore it. `deletedList` now looks the node up when the list is shown; if it is not loaded, the object is still listed (without distance) and can be restored.

### 18/12/2026 : 1.15.249 - "Deleted (n)" button in the phone menu
- On touch screens the button bar is hidden, so the "Deleted (n)" button (list of deleted objects, "Go closer", "Restore") could not be reached. It is now in the touch menu, shown only when objects are deleted, while walking and when editing is allowed. The panel opens in the centre of the screen.
- Reminder: since 1.15.246 the presence server keeps deleted objects and sends them to arriving visitors; a deleted object therefore stays deleted after a reload until it is restored.

### 18/12/2026: 1.15.248 - documents up to date: histories, `CONVERTIR_OARS`, manual
- Histories (`docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`): lines 1.15.221 to 1.15.248.
- `CONVERTIR_OARS` (FR and EN): § 3, particles (`NOM.particles.json`, `NOM.particles/`); new § 11, updating regions already converted after batches 1.15.221 to 1.15.247 (what changes, the `--force --html-arg=--update --oar2glb-arg=--anim-play` line, what is kept).
- Manual (FR and EN): § 3.4, frame animations (`--anim-play`, `--no-anim-frame`) and ambient sounds; § 7.70, "Back to origin" button, movable "Place" window, displacement shared by the presence server (the sentence "nothing is saved" and the "Not tried" line predated 1.15.246); appendix § 13, additions 1.15.191 to 1.15.247.
- Old `verif_trad` errors fixed (inline code written identically in both languages): CHANGELOG (`0.6 - v`, `1.4 - v`, `CONVERTIR_OARS`, `glb2html_src_SALON`), `CONVERTIR_OARS` § 10 (`?region=NOM`, `NOM.about.*.txt`), history 1.15.218 (`PROCEDURES_SIMPLES`). No code touched.

### 18/12/2026: 1.15.247 - Driving has its own flag (`noDrive`), higher import limits
- `noEdit` does not forbid driving: driving has its own flag (`--no-drive-objects` / `--allow-drive-objects`, `noDrive` key).
- Import limits: 50 MB per file (`--import-max-mb`), 500 files and 2 GB per room (`--import-max-count`, `--import-room-mb`); never deleted by themselves.
- Restart the presence server with the new version. Test: `tests/objets_partages.py`.

### 18/12/2026: 1.15.246 - Objects shared between visitors, `--no-edit-objects`
- What a visitor does with an object is seen by the others and **kept by the presence server**, per room: move, rotation, tilt, roll, **size** (new: it was not sent), reset to origin, **Delete / Restore** and **Import GLB** (the GLB goes through the server, in pieces). A newcomer finds the objects in place; the state is written in `--objects-dir` (default `presence_objets`) and read again at start. New `--import-max-mb` option (8 by default).
- New `--no-edit-objects` / `--allow-edit-objects` option of `glb2html.py` (`noEdit` key, like `--no-export`): visitors can no longer take, drive, move, delete or import; the creator keeps everything; the server also refuses these messages.
- Room declaration: the page says in its `hello` whether it is a creator's and whether the room is closed; `cr: true` is now accepted only in a room where a page declared itself creator.
- The server accepts 64 KB messages (4 KB before). **Restart the presence server once.**
- Test: `tests/objets_partages.py`.

### 18/12/2026: 1.15.245 - OAR lights: adjustable number (`oarMaxLights`)
- Finding: the page only lit 4 OpenSim lights at a time (fixed limit): with five candles, one stayed without its halo, always the farthest.
- New `oarMaxLights` key in `NOM.config.json`, written by hand (like `Creator`): 1 to 8, 4 by default (missing, 0 or unreadable: 4). `glb2html.py --update` keeps it.
- Test: `tests/lumieres_max.py`.

### 18/12/2026: 1.15.244 - Particles: nearby sources out of view, bursts up to 256
- A particle source outside the camera's view but within 30 m keeps emitting (before: it stopped and looked off, for about 0.6 s, when you turned back to it: five candles could never be seen lit at the same time).
- Bursts of at most 256 particles per emission (before: 64, which thinned out water sprays of 244 particles per burst).
- Test: `tests/particules_page.py` (sources out of view closer and farther than 30 m, a burst of 244).

### 17/12/2026: 1.15.243 - OAR particles displayed in the page
- The page reads `NOM.particles.json` (written by `oar2glb.py`, copied by `oars2site.py`) and draws the particles: camera-facing quads, unlit, one batch per texture and blend mode (additive if "emissive" or `blend[1] = 0`), textures from `NOM.particles/`. Patterns drop, explode, angle, cone, acceleration, bounce, `followSrc`, `targetLinear`, `targetPos`, linear colour and size interpolation, source lifetime (`srcMaxAge`), bursts as in `llviewerpartsource.cpp`.
- Caps: 2000 particles in all, 400 per source; a source only emits within 140 m (thinned beyond 60 m) and in the camera's view. No wind, ribbons, beams or glow; linear alpha (an estimate); default texture: a generated soft disc.
- Settings > OpenSim animations: **"Particles (smoke, fire, sparks…)"** box, checked by default, unchecked by light rendering; unchecked, everything disappears and nothing is emitted.
- Tests: `tests/particules_page.py` (patterns, interpolation, caps, out of view, box, invalid files, real rendering). It exposed two defects fixed before delivery: a shader compile error and an unbounded loop in the "explode" draw.

### 17/12/2026: 1.15.242 - `Creator` is worth the room key, with or without a presence server
- Finding: with `"Creator": true`, the DJ, Visits and Moderation windows opened but the server refused ("room key refused"), because it checks the key hash (`vkey_check`) and did not know `Creator`; without a presence server the "Night" row did not exist and `lightCmd` refused.
- `presence_server.py`: a message carrying `cr: true` is accepted without a key (sync, light, radiocut, speaker, dj, mod, visits: the 7 check points); new `--no-trust-creator` option to make the key mandatory again.
- Page: key messages carry `cr: true` when `Creator` is in `config.json` (`crF`, `core.js`); no more local "no key" refusal for a creator (`vkCrea`); the Visits window accepts an empty key. `lightCmd` first applies the order for the creator, with no server; the Night row is always listed for him (`lightZones`).
- Unchanged (checked): Import GLB, Export tile and Export region do not depend on the presence server; Export region stays hidden until something is modified (1.15.189).
- Tests: `tests/creator_serveur.py` (real server, real page), `tests/creator_sans_serveur.py`.

### 17/12/2026: 1.15.241 - phantom parts, continuous texture animations from OARs and the key with Creator
- Finding (A Great Start region, object "Cherry 2Trees Arch with particles 02 prims"): an opaque, fixed pink cloud blocked walking. Both of its parts are phantom (`Phantom`, `Scripted Phantom`) and have no particle system (empty `ParticleSystem`): the petals are a scrolling texture (`TextureAnimation`: flags 19, `ON | LOOP | SMOOTH`, rate −0.4) and the branches a slow sway (flags 27, back and forth). The conversion recognised this mode (`texanim_partie`, `scroll`) but the page only played frame animations, and neither `oar2glb` nor the page read the `Phantom` flag.
- `oar2glb`: `phantom_partie` (`phantom` key of `parse_object`, the part's own flags only); `fantomes_ecrire` writes `extras.phantom` (`true` on each phantom part, `false` on the other parts of the same object: the nearest node decides) and the `asset.extras.phantom` mark. `texanim_partie` keeps the full parameters of a scroll; `anim_continue` (with `--anim-play`, without `--no-anim`) copies the material of each animated face (mesh copied, other prims' materials untouched) and writes a continuous `extras.texAnim` into it (`cont`, flags, sizes, start, length, rate), `asset.extras.texCont` mark, after `anim_frames`, which keeps the frame sheets. Log: `[animations]` and `[phantoms]` lines (5 languages).
- Page (`src/core.js`): `isPhantomNode`; the collision grid (`collisionGridSteps`) skips phantom parts (whole GLB and tiles) and the merging of elements (`mergeBuild`) does not take them. `texContCalc` replays `LLViewerTextureAnim::animateTextures` (`llviewertextureanim.cpp`) and `texContSet` applies it to the texture (offset, scale, rotation, `RepeatWrapping`); played under the "Animated textures" box (unticked: texture at rest), only for a displayed object, in view and within 150 m.
- Limits: the face's own offset is added to the animation's instead of being replaced; the direction of texture rotations is derived from the viewer's code, not compared with a screenshot; the OAR must be converted again (`--anim-play` for textures).
- Room key with `Creator` (`src/template.html`): `Creator: true` replaced `localStorage.getItem` so that the room key (`glb2html_visits_SALON`) read "1"; the DJ, Visits and Moderation windows sent "1" to the server ("room key refused") and `vkSet` really stored it (field filled with a dot, impossible to empty). The override is removed; creator tests read `C.Creator` (`vkCrea`, `flyCreator`, Export); a "1" already stored is erased by `vkGet`. The DJ, Visits and Moderation windows and the red dot stay present without a key; **the server still checks the room key** ("Force night", visits, moderation: a key entered once per region).
- Test: `tests/creator_cle.py` (new: native `getItem`, empty key, "1" erased, real key kept, DJ button and red dot without a key). `tests/fantomes_texanim_oar.py` (new: reading, writing, page, formula compared with a Python port of the viewer on 1,440 cases; phantom slab walked through, solid under a phantom root and keyless ones solid). Documents: manual § 3.4 and § 7.45 (FR and EN).

### 17/12/2026: 1.15.240 - OAR particles: conversion (NOM.particles.json)
- Diagnosis of Klaatou's 262 OARs (`diag_particules.py`, outside the repository): 4,579 systems in 167 OARs, none unreadable (4,537 in the old 86-byte format); patterns cone 2,148, explode 2,021, angle 369, drop 32; 3,072 without a texture, 1,460 with a texture of the OAR, 47 with a missing texture; up to 25,000 living particles per source (fountains, rain).
- `oar2glb`: `particules_decoder` decodes the `<ParticleSystem>` block like the Second Life viewer (`indra/llmessage/llpartdata.cpp`: `unpackBlock`, `unpack`, `unpackSystem`, `unpackLegacy`; `lldatapacker.cpp`: `unpackFixed`): old and new format, glow, blending, crc 0 = null, unknown block = unreadable; `parse_object` keeps `ps`. `particules_json`: one entry per source (world position and rotation in glTF, pattern, bursts, speeds, angles, ages, system rotation and acceleration in glTF, colours from 0 to 1, sizes, named flags, glow, blending, target when it is another object); objects outside the region ignored. `particules_ecrire`: `X.particles.json` and the `X.particles/` folder (the OAR's textures as PNG, `PS_TEX_MAX` = 256 px, transparency kept; missing or unreadable: `null`), old ones removed. Options `--particles-only` (without convoar, can be combined with `--lights-only`) and `--no-particles`. Messages `py.oar2glb.ps_*`, `erreur_particles_only_seul`, `erreur_ps_lights_output`, help texts (five languages).
- `oars2site`: `NOM.particles.json` and `NOM.particles/` follow the region into the site (also with `--reuse-glb`) and are removed if the region no longer has any.
- The page does not show them yet (next batch).
- Documents: `REFERENCE_JSON` § 11.14 (new) and table of files, manual § 3.4 (FR and EN); `REFERENCE_OPTIONS.md` rebuilt by the build.
- Tests: `tests/particules_oar.py` (new), `tests/oars2site.py` (particles in the site, removed on reconversion). Also run: `oar2glb`, `rotation_oar`, `lumieres_oar`, `sons_oar`, `sculpt_visionneuse`, `anim_frames`, `pbr_oar`, `regions_a_refaire`, `i18n`, `textes_outils`, `python_recent`, `doc_options`. Not tested here: convoar (fake convoar of the tests), real OARs, Windows.

### 17/12/2026: 1.15.239 - "OpenSim animations" boxes in Settings
- Klaatou's request: being able to turn off each of the animations taken from the OARs, which weigh on rendering.
- Page (`src/template.html`): "OpenSim animations" group in Settings, below "Light rendering": boxes "Animated textures (flames, water…)" (`optOarTex`), "Spinning objects" (`optOarSpin`), "Flickering flames" (`optOarFlicker`); a box is only shown when the region has a use for it (`oarFxSync`, each time Settings opens), the group is hidden otherwise. State in `LIGHT` (keys `animTex`, `spin`, `flicker`: `true` in normal, `false` in the light preset): remembered for the whole site in `glb2html_light`, unchecked by light rendering, checked again when unchecking it. Tooltip of light rendering in the Quality box (FR, EN): "OpenSim animations stopped".
- `src/core.js`: settings `oarAnimTex`, `oarSpin`, `oarFlicker` (absent = active): `texAnimTick`, `spinTick` and `oarFlickerTick` do nothing when they are `false`; when turning them off, `texAnimReset` (rest frame), `spinReset` (pose from the file, kept by `spinBind`) and `oarFlickReset` (base intensity, tint and glow). `oarFxCount` (number of animated textures, spinning objects, flames).
- Messages `page.opt.oarfx`, `page.opt.oarfx.tex`, `page.opt.oarfx.spin`, `page.opt.oarfx.flicker` (five languages).
- Documents: manual § 7.45 (FR and EN).
- Test: `tests/animations_oar_cases.py` (new). Also run: `rotation_oar`, `anim_texture_page`, `lumieres_flammes`, `lumieres_page`, `zone_light`, `v42`, `fusion`, `reflets_metal`, `i18n`, `smoke`. Not tested here: Windows, Edge, real graphics card, region in tiles.

### 17/12/2026: 1.15.238 - spinning objects (llTargetOmega)
- Diagnosis of Klaatou's 262 OARs (`diag_rotation.py`, outside the repository): 3,226 parts with `AngularVelocity`; where the script can be read, the value is the same (within 2 %); the 21 disagreements came from reading the scripts (speed written `TWO_PI`, variables), not from the XML. `AngularVelocity` is the computed value OpenSim sends to the viewer (axis already turned by `llGetRot`); the "script only" parts (XML at zero) do not spin when loaded.
- `oar2glb`: `rotation_partie` (read by `parse_object`, `spin` key): the part's angular velocity; left out if the part is physical (`Physics` flag) or moving (`Velocity` above `SPIN_VMAX` = 0.01 m/s), ignored below `SPIN_MIN` = 0.00316 rad/s (the viewer's threshold). `rotations_ecrire`: `extras.spin` = [x, y, z] (rad/s) on the part's node, axis brought from OpenSim's frame (region for a root, root for a linked part) to the glTF world frame then to the frame of the parent node; marker `asset.extras.spin` (number of nodes). Option `--no-spin`. Message `py.oar2glb.rot_ecrites` (five languages), help `py.oar2glb.help.no_spin` (FR, EN).
- Page (`src/core.js`): `spinBind` (model and tiles), `spinTick`: q ← dQ · q like the viewer (`indra/newview/llviewerobject.cpp`, `applyAngularVelocity`: `setRotation(getRotation() * dQ)`), angle = speed × page clock (two copies of a node in two tiles stay in phase); only in view and less than `SPIN_DIST` = 150 m away; nothing under `prefers-reduced-motion`. Spinning objects do not enter the merging (`mergeBuild`); the collision grid keeps the pose it read. `spinInfo` (tests). Step-by-step rotations (`llSetRot`, `llSetLocalRot`, `llRotLookAt`, `llLookAt`: 3,056 parts) are not converted.
- Documents: manual § 3.4 (FR and EN).
- Test: `tests/rotation_oar.py` (new). Also run: `oar2glb`, `anim_frames`, `sculpt_visionneuse`, `sculpt_v`, `lumieres_oar`, `lumieres_flammes`, `lumieres_page`, `lumieres_tuiles`, `sons_oar`, `pbr_oar`, `oars2site`, `fusion`, `anim_texture_page`, `prendre_objet`, `glb2tiles`, `hors_region_enfants`, `mesh_vide`, `marque`, `regions_a_refaire`, `i18n`, `textes_outils`, `python_recent`, `smoke`. `extras.spin` checked in a `glb2tiles` tile. Not tested here: convoar (does not run in the sandbox), real OAR, page in tiles, Windows, Edge, real graphics card.

### 17/12/2026: 1.15.237 - sculpts rebuilt like the viewer (shape and texture)
- Reported by Klaatou: after 1.15.236, the palms of Garden Center were still cut into slices. Measured: their map is 512 × 8; the viewer makes 5 × 257 vertices from it, convoar 6 × 257 with other lines: each frond covered 0.8 of the image instead of one. The shape itself differs: texture coordinates alone cannot make up for it.
- `oar2glb`: `sculpt_resolution` and `sculpt_refaire` follow the Second Life viewer's code (`indra/llmath/llvolume.cpp`: `sculpt_calc_mesh_resolution`, `sculptGenerateMapVertices`, `LLVolumeFace::createSide`; `indra/llimagej2coj`: image decoded from bottom to top): grid, seams (sphere, torus, plane, cylinder), invert / mirror, texture coordinates, triangle winding; normals recomputed (sum of the faces, seams averaged). `flip_sculpt_v` replaces convoar's shape when the map can be read (any size up to 1024 pixels) and the rebuilt shape fits in the same box (within 2 %); otherwise message `py.oar2glb.sculpt_forme_0` and convoar's shape. `sculpt_rangees` (1.15.236) removed: the rebuild replaces it. `parse_object` keeps `stype` (full type); `sflags` removed. Messages `sculpt_refaits_0` and `sculpt_forme_0` (five languages, `sculpt_rangees_0` removed).
- Documents: manual § 3.4 (FR and EN).
- Tests: `tests/sculpt_visionneuse.py` (new) replaces `tests/sculpt_rangees.py`. Also run: `sculpt_v`, `plantes_phase`, `oar2glb`, `anim_frames`, `regions_a_refaire`, `lumieres_oar`, `sons_oar`, `pbr_oar`, `tex_*`, `terrain`, `oars2site`, `marque`, `hors_region_enfants`, `mesh_vide`, `i18n`, `textes_outils`, `python_recent`, `convoar_dist`. Klaatou's GLBs reprocessed here (Garden Center: 314 sculpts rebuilt out of 320; Anawigi's Garden: 72) and rendered in Chromium: Garden Center palms whole, Anawigi's unchanged (correct). Not tested here: convoar (does not run in the sandbox), Windows.

### 17/12/2026: 1.15.236 - sculpts: texture placed like the viewer (palm crowns)
- Reported by Klaatou: palm crowns of Anawigi's Garden cut into vertical slices. Measured on the OAR: sculpted crown (64 × 64 map, plane type), texture repeated 8 times and rotated by 270°; the centre of each frond fell at a quarter of the image instead of the middle.
- Cause: the viewer reads the sculpt map from bottom to top, convoar from top to bottom; the `1 - v` flip (1.15.15, 1.15.77) made up for the direction to within one row (convoar's row `r` = the viewer's row `31 - r` on a map with doubled lines, not `32 - r`); × 8 repeats = a quarter of the image. Second defect of the same family: the centre of the flip took the V offset in the wrong direction (convoar writes `V = 1 - v` after the transform, as in 1.15.228); 23 sculpts out of 495 (Anawigi's Garden) and 30 out of 796 (Garden Center) shifted by more than 5 % of the image.
- `oar2glb`: `sculpt_te`, `sculpt_brut`, `sculpt_uv` (sculpt coordinates recovered, then the transform redone); `sculpt_rangees` (the viewer's row that reads the same pixels, otherwise the half row); `sculpt_cartes` (64 × 64 maps read in the OAR, JPEG 2000 by Pillow, once); `parse_object` keeps `smap` and `sflags`; the scan keeps the OAR path. Missing, unreadable or other-size map, or invert / mirror flags: `1 - v` as before. Message `py.oar2glb.sculpt_rangees_0` (five languages). The tuft-plant fix (1.15.193) still comes after.
- Documents: manual § 3.4 (sculpted prims), FR and EN.
- Tests: `tests/sculpt_rangees.py` (new); `tests/sculpt_v.py` (V offset 0.2: `0.6 - v` instead of `1.4 - v`). Also run: `oar2glb`, `plantes_phase`, `anim_frames`, `regions_a_refaire`, `lumieres_oar`, `sons_oar`, `pbr_oar`, `tex_*`, `terrain`, `oars2site`, `marque`, `i18n`, `python_recent`. Rendered here in Chromium, the 10 crowns of Anawigi's Garden before / after (coordinates recomputed on Klaatou's GLB): whole fronds. Not tested here: convoar (does not run in the sandbox), Windows, Garden Center reconverted.

### 17/12/2026: 1.15.235 - flickering flame lights
- `oar2glb` (`lumieres_json`): optional `flicker` key on a light whose linked object has a part animated frame by frame ("frames" texture animation) `FLAMME_DIST` = 1.5 m away at most (the same part or a neighbour); a scrolling animation, a part more than 1.5 m away or another linked object do not count. Format 1 unchanged. "[lights] N flame(s)" message at conversion and with `--lights-only` (`py.oar2glb.lum_flammes`, five languages).
- Page (`src/core.js`): `oarFlickerTick` (called every frame, computed 20 times a second at most): PointLight intensity × `oarFlick` (three sines, about 0.78 to 1.22, phase-shifted per light; to be judged by eye), hue a little redder when it drops, object glow (`emissiveIntensity`) modulated the same way; only for a lit flame whose visitor is within twice its range, otherwise back to the base; Lights box, `@os` and strength unchanged. `oarLightInfo` gives `flicker` and `base`.
- Documents: `REFERENCE_JSON` (`flicker` key), manual § 5.26 (FR and EN).
- Test: `tests/lumieres_flammes.py` (fails on 1.15.234); also run: `lumieres_oar`, `lumieres_page`, `lumieres_tuiles`, `zone_light`, `i18n`, `smoke`. Not tested here: Windows, Edge, real graphics card, real OAR (Green Valley: to be checked with `--lights-only`).

### 17/12/2026: 1.15.234 - ambient sounds: up to 3 at once, under the music without cutting it
- `ambient` zone key (`music` zone): `src/core.js` (`ZONE_KEYS`, `zoneIn`, `zoneOut`, `cleanZone`; `zoneTick`: the `AMB_MAX` = 3 nearest ambient zones in range, apart from the choice of the music, `onAmbient` callback), mirror `src/gen_tpl.py`.
- Page (`src/template.html`): `AMB` player (one channel per zone: list, random order, silences, distance gain × ambient volume), mixed under the radio, the music and the video; Settings: "Ambient sounds" box (per region) and "Ambient volume" (for the whole site); "♪ Ambience" line of the State block. Viewer: "Ambient sound" box.
- `oar2glb`: every sound zone created from an OAR is an ambient zone. Documents: `REFERENCE_JSON`, manual § 5.20, `CONVERTIR_OARS` (FR and EN).
- Test: `tests/zone_ambiance.py`; `tests/sons_oar.py`.

### 17/12/2026: 1.15.233 - light rendering: answer and settings for the whole site
- Page (`src/template.html`, `LIGHT`): the answer to the light rendering suggestion and its settings are remembered for the whole site (key `glb2html_light`); before, per region, and the suggestion came back for every region on a computer without a graphics card. The tile radius and the merging are only remembered when they differ from the default of the region where they are set. The old per-region settings are ignored (the suggestion comes back one last time).
- Test: `tests/v42.py`.

### 17/12/2026: 1.15.232 - radio / music / video choice per region, metallic reflections for the whole site, sound folders without duplicates
- Page (`src/template.html`): the "Zone radio", "Zone music" and "Zone videos" boxes are remembered per region (key `glb2html_src_SALON`); before, they were for the whole site, and a radio ticked in one region muted the music of all the others. The old choices (key `glb2html_visitor`) are ignored: every region starts again with the three boxes ticked.
- Metallic reflections: the answer to the suggestion and the chosen value (slider, "Yes") apply to the whole site (`glb2html_metal_asked`, `glb2html_metal`); the question no longer comes back for every region. "Original values" clears both.
- `oar2glb` (`sons_zones`): the name of a sound folder no longer depends on the order of the inventory: the same sounds give a single folder (Green Valley: three identical folders).
- Tests: `tests/sons_oar.py`, `tests/radio_titre.py`, `tests/reflets_metal.py`.

### 17/12/2026: 1.15.231 - ambient sounds of OARs converted into music zones
- `oar2glb`: `sons_sources` finds, per part, the stored looped sounds (`SoundID`, `SoundFlags`), Grey's boxes ("Environmental Effects" script: day zone, night zone, box removed from the GLB), the `llLoopSound` scripts at start and the players on a timer (random if the script draws lots, silence estimated from `llSetTimerEvent`); scripts on touch, sensor, movement or poses are counted, not converted. `sons_zones` / `sons_ecrire`: `X.sounds.json` (zones in the unified format, id `son-X-Y-Z`, range capped at 30 m) and `X.sounds/sons/<folder>/` (one folder per identical list of sounds, `playlist.json`). `--no-sounds` option.
- `oars2site` (`sons_site`): zones added to `NOM.zones.json` (missing ids only, `.bak` copy), files in `NOM/sons/`.
- Page and `glb2html`: `oar` zone key (position in the raw GLB frame): `zonesOarPlace` (`src/core.js`) puts the zone on the object with the model matrix (single GLB or tiles), at each loading and each `setZones`; a moved zone loses `oar`. Mirror `clean_zones` / `zone_in` / `zone_out`. Documents: `REFERENCE_JSON`, `CONVERTIR_OARS` (FR and EN).
- Test: `tests/sons_oar.py`. Not tried: a tiled region with `oar` zones, a real convoar.

### 17/12/2026: 1.15.230 - real region names in the world map (spaces, apostrophes)
- `oars2site` (`nom_affiche`): the OAR's name (without extension, `_` read as spaces, 60 characters at most) is given to `glb2html` with `--title` for a new region; `--scan-sites` takes it into `regions.json` (`Anawigi's Garden` instead of `Anawigi_s_Garden`). The folder and the address keep `nom_region`. No `--title` with `--html-arg=--update` (the config's title is kept), nor when `--html-arg` gives one, nor when the name is the folder's.
- New tool `noms_regions.py` (repository root): fixes a `regions.json` already made (entries that still carry the folder name; a chosen name, an external entry or one without an OAR stay intact; `--dry-run`; dated copy; line endings kept). Document: `CONVERTIR_OARS` § 3 (FR and EN).
- Tests: `tests/oars2site.py` (title, update, `noms_regions.py`); `tests/zone_audio_hasard.py`: the test server no longer prints a trace for sounds dropped by the page (`ConnectionAbortedError` under Windows, no effect on the result).

### 17/12/2026: 1.15.229 - music zones in random order, with silences, by day or by night (ambient sounds)
- Three optional keys of a `music` zone: `shuffle` (track drawn at random, never the same twice in a row, first track too), `gap` (silence of 0 to `gap` seconds drawn at random between two tracks, 0 to 3600) and `when` (`"day"` or `"night"`: the zone plays by day only or at night only, from the visitor's Night box or the imposed night). Made to replace the scripted sound boxes of OARs (Green Valley: birds by day, owl, wolf, crickets at night). No effect on a shared list (`sync`, `live`).
- `src/core.js`: `ZONE_KEYS`, `zoneIn`, `zoneOut`, `cleanZone` (mirror in `src/gen_tpl.py`: `ZONE_KEYS`, `zone_in`, `zone_out`, `clean_zones`); `zoneTick` skips an audio zone whose `when` does not match `nightOn()` (two zones at the same place: only one plays). `src/template.html`, `MUSIC` player: random draw (`rndIdx`), silence (`gapT`, line "silence before the next sound", key `page.music.gap`), a single track no longer loops when `gap` is set. `src/viewer_tpl.html`: "Random order", "Silence between two tracks" and "Plays" fields. Documents: `REFERENCE_JSON` and manual § 5.20 (FR and EN).
- Test: `tests/zone_audio_hasard.py` (Python and JavaScript identical, day and night, random, silence).

### 17/12/2026: 1.15.228 - fix: flames with a vertical texture offset (fire pit, candle): UVs outside the frame, stretched streaks
- `oar2glb` (`uv_te_inverse`): convoar writes V = 1 - v (glTF frame) AFTER OpenSim's texture transform; in that frame the vertical offset (`offsetV`) and the rotation change sign, and the inversion applied to animated faces (1.15.221) did not account for it. Flames whose `offsetV` is not zero (the "Fire PIt": 0.125; the candle: 0.125) came out with shifted UVs (V from -1.576 to -0.576 instead of 0 to 1): texture stretched into streaks (clamped edge). The campfire validated earlier only had zero offsets, which hid the defect. Found with `diag_uv_anim.py` on the tiles of a real region: the law predicts the observed V centre exactly (candle: -0.194).
- Test: `tests/anim_frames.py` (convoar model fixed; real candle: the V centre falls back to 0.5).

### 17/12/2026: 1.15.227 - fix: the torches' "Fire Prim" are found (convoar keeps the trailing space of the name)
- `oar2glb` (`match_nodes`, `nom_cle`): convoar names the node of the prim "Fire Prim" `'Fire Prim '`, with a trailing space, and the name match compared the exact name: the 5 plain flames of the Green Valley torches stayed without a node, their whole 16-frame sheet next to the animated flame. Names are now compared without leading/trailing spaces, with repeated spaces collapsed and case-insensitively. This applies to every use of `match_nodes` (PBR materials, invisible prims, animations), not only flames.
- Fallback (`match_secours`): no more size test (convoar writes in the accessors the min / max of the shared vertex buffer: every node had the same size, 12.55 x 14.77 x 14.82 for Green Valley). It looks, within 0.6 m, for a free node whose name starts with the prim's (or the reverse).
- The diagnostic log of 1.15.226 no longer shows sizes.
- Test: `tests/anim_frames.py` (trailing space, case, longer name, unrelated name, node too far).

### 17/12/2026: 1.15.226 - diagnostics: the conversion log shows the neighbouring nodes of an animated prim without a node
- `oar2glb`: for each animated prim still without a node after the 1.15.224 fallback (three at most), the log adds its size and the four nearest nodes of the GLB: index, name, distance, size, and the part that already took it or "libre" (free). The GLB produced does not change: this is to understand why the torches' "Fire Prim" of Green Valley are not found.

### 17/12/2026: 1.15.225 - fix for 1.15.224: the region no longer displayed ("Converting circular structure to JSON")
- Page (`src/core.js`, `texAnimAdd`): 1.15.224 stored the animation entry in `material.userData`, but it references the meshes (which reference the material): a circular structure, and tile loading copies materials through JSON, hence the error and the missing region. The entry now lives in a `WeakMap` (`TA.byMat`), outside the material.
- Test: `tests/anim_texture_page.py` checks that `JSON.stringify(material.userData)` and `material.clone()` work (it fails with 1.15.224).

### 17/12/2026: 1.15.224 - flames: animated prims found by position and size, and a material shared by several meshes is no longer frozen when the first one is out of view
- `oar2glb` (`match_secours`): an animated prim that `match_nodes` cannot find by its name (convoar sometimes names nodes differently, for example the "Fire Prim w LITE Smoke" flame of each torch) is now looked up by position (under 0.6 m) and size (sorted dimensions, within 20 %) among the mesh nodes still free: without it, its 16-frame sheet stayed whole next to the animated flame. The log says how many prims are found this way and lists (name and position) those still without a node.
- Page (`src/core.js`, `texAnimAdd` / `texAnimTick`): a material is shared by all the meshes of the same sheet (both flames of a torch, five torches); the animation had one entry per material, tied to the FIRST registered mesh: out of view or farther than 150 m, it froze every other flame. One entry per material, with all its meshes (bounding sphere taken at registration, so also in merge mode): the animation runs if any of them is seen.
- Tests: `tests/anim_frames.py` (node with an unknown name found; different size or node too far: no false match), `tests/anim_texture_page.py` (shared material, first mesh out of view: fails with the old code; Chromium launch retried up to three times).

### 17/12/2026: 1.15.223 - flames played by the page: `--anim-play` keeps the sheet and the page animates it like OpenSim
- `oar2glb --anim-play` (off by default; 1.15.221's single still frame stays the default, readable by any GLB viewer, Blender included): the animated faces keep the WHOLE sheet of the OAR (cells of 256 pixels at most, so 1024 x 1024 for a 4 x 4 sheet), and their material carries `extras.texAnim` = grid (`sx`, `sy`), `seq` (the cells in playing order, starting at the animation's start and wrapping), `rate` (cells per second), `loop` / `pingpong` / `reverse` (OpenSim's LOOP, PING_PONG and REVERSE flags) and `rest` (the fullest cell, shown when nothing plays). The faces' UVs go back to 0..1 as in 1.15.221. A single cell or a rate of 0 stays a still frame. `asset.extras.animPlay` marks the GLB. Other readers of the GLB see the whole sheet (as before 1.15.221), which is why this is an option: `oars2site.py ... --oar2glb-arg=--anim-play`.
- Page (`src/core.js`, `fixMaterials`, `texAnimAdd` / `texAnimTick`): each such material gets its own copy of the texture (same image) and the page moves `repeat` / `offset` by one cell at a time (column = n mod sx, row = n div sx, row 0 at the top, half a pixel inset so the neighbouring cell does not bleed), at 25 images per second at most. Rendering stays on demand: the image is only redrawn when a cell changes AND the prim is in the field of view, within 150 m. The cell at rest is shown with `prefers-reduced-motion`. Two flames do not start in phase. Tiles: the material's `extras` go through `glb2tiles` unchanged.
- Test: `tests/anim_frames.py` (play mode: whole sheet, `extras.texAnim`, flags, rest cell, still frame for a rate of 0 or one cell) and `tests/anim_texture_page.py` (new, headless Chromium: repeat / offset on the grid, cells follow one another, rate 0 stays at rest, no loop stops on the last cell, the cell shown has the right colour: columns and rows are not swapped). Not tried: a real region in a real browser, tiled regions, Windows.

### 17/12/2026: 1.15.222 - fix: the "prim UUID" match shortcut of `oar2glb` no longer depends on the language
- `match_nodes` (`tools/oar2glb.py`) compared the match method to the French text "UUID du prim" while the method is the translated text: with `--lang en` (or an English system) the shortcut "a node named after the prim's UUID, only candidate" never fired and the node was only accepted if it was within 2 m of the OAR's position. A flag replaces the comparison (the only comparison of this kind in the tool).
- Test: `tests/match_langue.py` (node far from the OAR position, fr and en; fails on 1.15.221 in English).

### 17/12/2026: 1.15.221 - flames and other frame animations: one single frame at the texture's native size
- Symptom: in a converted region, the flame planes (torches, campfires: thin boxes) show all the cells of their sprite sheet at once, a grid of tiny flames, and the stretched strips of the campfire. In OpenSim a script (`llSetTextureAnim`) shows one cell at a time; a GLB has no animation, and convoar shrinks every texture to 256 pixels (`--textureMaxSize`), so a 1024 x 1024 sheet of 4 x 4 cells gives cells of 64 pixels.
- `oar2glb` now reads the `<TextureAnimation>` of each prim in the OAR (frame mode: ANIM_ON, without SMOOTH, ROTATE or SCALE), cuts ONE cell out of the ORIGINAL sheet of the OAR at its native size (256 pixels in the Green_Valley case, 512 at most), and gives the animated faces that texture, in a copy of their material (emission included; the other faces and the shared materials do not change). The cell kept is the fullest one when the sheet is transparent (a full flame), else the one closest to the average of the cells. The face's texture transformation (repeat, offset, rotation), which the viewer ignores while the animation plays, is cancelled in the UVs, which go back to 0..1 (checked against the UVs convoar wrote for the campfire: the transformation computed from the OAR gives exactly the same ranges).
- Scrolling, rotating and zooming animations (water, butterflies, falls, light) are not touched: the whole texture is already the right still image, except when their texture is a sheet that a frame animation of the region plays: they get the same cell. A face whose texture is missing from the OAR keeps what convoar made. The face number of the animation is respected (255 = all).
- `--no-anim-frame` turns it off. Already converted regions have to be converted again (`oars2site.py --force --html-arg=--update` keeps the `config.json`).
- Test: `tests/anim_frames.py` (reading of the animation, inverse of the transformation, cell chosen, material and texture swap, UVs, one face only, scrolling on a sheet, shared mesh, missing texture, second run). Tried on the Green_Valley torch and campfire GLBs recomposed (convoar itself could not be run here): the four flame boxes of the campfire get their cell, the UVs go back to 0..1.

### 16/12/2026: 1.15.220 - fix: the example packages' rename scripts also rename the "About" text
- Symptom: after renaming with a package's script (galerie-photos, salle-concert), the "About the region" text disappeared: the page looks for it under the region's name (NAME.about.LANGUAGE.txt, next to NAME.config.json) and the script left it under the old name.
- The six scripts concerned (one `.sh` and one `.ps1` per package; the `.bat` and `.command` only launch them) now rename these texts too, and refuse, changing nothing, if one of the new names already exists. The region-simple package has no "About" text: nothing changes for it.
- Test: `tests/paquets.py` (the texts follow, come back to the original name, conflict refused changing nothing), with each package's `.sh` script. The `.ps1` scripts (Windows) are not tried here: to check once under Windows.
- Published packages (zips) only change when they are rebuilt with `fabriquer_paquets.py`.

### 16/12/2026: 1.15.219 - `renommer_region` also renames the `site` folder of an example package
- An example package keeps its region "flat": `index.html`, `default.json` and the `NAME.*` files in the same `site` folder, with no separate folder. The tool refused that root ("this is the root of the tree"). It now recognises it when it holds `index.html` and a `default.json` giving the region's name, with NAME.config.json, NAME.glb or NAME.tiles.json next to it.
- The folder keeps its name; the `NAME.*` files are renamed, `default.json` and the `regions.json` card follow (address ?region=NAME, without folder). Same rule as for the Sites tree: the room (`room`, `id`) only changes on request (`--rename-room`).
- Compared with the packages' rename script (`renommer-region`), with the room: same result, apart from three intended differences. The tool also renames the "About" texts NAME.about.*.txt (the package script leaves them under the old name, and the page no longer finds them), lowercases the card's `id` like `glb2html`, and may change the layout of a JSON it rewrites.
- Test: `tests/renommer_plat.py` (new: `region-simple` and `salle-concert` packages, preview, renaming, round trip, name taken, comparison with the package script, command line).
- Documentation: OAR conversion guide § 10 and simple procedures § 3 (fr/en).

### 16/12/2026: 1.15.218 - documents: simple procedures § 3 rewritten, histories, hand-over file
- The simple procedures, § 3 (fr/en), described an old script "outside the repository" (with `--dry-run` and `--remplacer`): they now describe `tools\renommer_region.py` (window, preview, `--apply`, `--rename-room`, `.bak`) and recalls that the example packages have their own script without Python. § 11: twelve tools in the window.
- Histories (fr/en): batches 1.15.204 to 1.15.218.
- Hand-over file: state on 16/12/2026 up to batch 1.15.218, next steps and lessons.

### 16/12/2026: 1.15.217 - the graphical launcher offers five more tools
- `web3d_gui` (the launcher) now offers `oars2site`, `renommer_region`, `ou_est`, `verif_radios` and `config_regions`, with their options read from the tool itself, a "Function" line and examples (3, 3, 2, 2 and 3). `renommer_region` and `config_regions` open their own window when launched without arguments.
- Not added: `glb-images-check`, `glb-terrain-alt` and `regions_a_refaire` (diagnostics without options) and `regie` (runs continuously).
- Fix: the description of `renommer_region` contained a colon, which broke the launcher's "Function" line; reworded (fr/en).
- Documentation: list of the launcher's tools and of the bilingual tools in the manual (fr/en).
- Test: `tests/gui.py` (every option and every example of the 12 tools, window included).

### 16/12/2026: 1.15.216 - test fix: tool output read as UTF-8 on Windows
- Symptom: `tests/petits_outils.py` (1.15.215) stopped on Windows with a decoding error (byte 0xe9): redirected output of a Python tool is cp1252 there, not UTF-8. `tests/verif_radios.py` had the same risk, since the `verif_radios` messages now have accents.
- Both tests ask the tools they launch for UTF-8 output. No tool is changed.

### 16/12/2026: 1.15.215 - `ou_est`, `verif_radios` and `config_regions` in French and English
- These three tools in `tools\` only existed in French. Their messages, their help (`--help`) and the `config_regions` window now follow the language: option `--lang fr|en|auto`, variable `WEB3D_LANG`, otherwise the system language, like the other tools.
- Each has its own standalone copy in `dist\` (`ou_est.py`, `verif_radios.py`, `config_regions.py`), built by `build.py` with the texts embedded; the sources in `tools\` remain the files to edit.
- The options of `config_regions` and `ou_est` now have a help text (useful to the graphical launcher, which shows them).
- Tests: `tests/petits_outils.py` (new: help, position given by `ou_est`, `verif_radios` report, `config_regions` preview and write, window, in French and English), `tests/textes_outils.py` and `tests/python_recent.py` cover the three tools; `tests/verif_radios.py` forces French.

### 16/12/2026: 1.15.214 - fix: graphical launcher, one row per option even when two options set the same variable
- Symptom: after 1.15.213, `tests/gui.py` showed 3 failures (86 rows for 87 options, empty filter, return to `glb2html`). `--no-export` and `--allow-export` set the same variable: the window showed only one of them.
- `tools/web3d_gui.py`: each option keeps its own key, even when another option sets the same variable.
- Test: `tests/gui.py` (window part) is back to 0 failures.

### 16/12/2026: 1.15.213 - fix: the graphical launcher treats `--no-export` and `--allow-export` as tick boxes
- Symptom: in `web3d_gui`, for `glb2html`, the options `--no-export` and `--allow-export` (1.15.200) were read as text fields expecting a value: the command line built was refused by the tool. `tests/gui.py` had been failing since 1.15.200 ("the 87 options, one by one").
- Cause: these two options are declared as `store_const` (they set the same variable to true or false), whereas the launcher only recognised `store_true` and `store_false` as tick boxes.
- `tools/web3d_gui.py`: any option without a value of type `store_const` (of which `store_true` and `store_false` are special cases) becomes a tick box.
- Test: `tests/gui.py` (already written: it is back to 0 failures).

### 16/12/2026: 1.15.212 - `renommer_region.py` in French and in English
- The window, the previews, the refusals, the report, the command-line messages and the help of `tools\renommer_region.py` go through the language system of the tools (keys `py.renommer.*`, fr and en): `--lang fr` or `--lang en`, otherwise `WEB3D_LANG`, otherwise the system language.
- `python build.py` also writes `dist\renommer_region.py`, a standalone copy (texts built in, like `glb-stats.py`).
- Documents: the OAR conversion guide, § 10 (FR and EN).
- Tests: `tests/renommer_region.py` (French messages fixed by `WEB3D_LANG=fr`; new English tests: preview, refusal, write, `--lang` winning over `WEB3D_LANG`, help, no raw `py.` key); `tests/textes_outils.py` also checks this tool (no text of another tool, every quoted key exists in fr and en, `--help` without raw key).
- `REPRISE.md` updated (state 1.15.211, decisions, lessons, "server freeze" idea kept in reserve).

### 16/12/2026: 1.15.211 - "Place" window: "Back to origin" button
- New button in the "Place" window (before "Drop"): it puts the object in your hand back to its position, orientation (rotation, tilt, roll) and size from before its first take of the visit, whatever moves, drops and re-takes were done since. The object stays in your hand and the window stays open; a message confirms.
- The original state is noted at the first take of the object in the visit; for an imported object, it is the place where it was put at import. Nothing is saved: when the page is closed, everything goes back as before anyway (except export).
- New keys `page.move.reset`, `page.move.reset.tip` and `page.carry.reset` (fr, en).
- Test: `tests/prendre_objet.py` (without and with element merging: move, rotation, size, tilt and roll undone; buttons still active afterwards; after several drops and re-takes the reset goes to the origin, not to the state of the last take).

### 16/12/2026: 1.15.210 - fix: the bubble of the red "Creator" dot is finally shown
- Cause: the red dot sits inside the `#dock` block, which does not receive the mouse (`pointer-events: none`); the dot was therefore never hovered and its bubble (`title`) could not appear.
- The dot now receives the mouse (and the keyboard: Tab) and shows a page bubble that explains the setting: creator mode on (`Creator: true` in `config.json`), what it unlocks (GLB import, export of the changes, taking objects over 100 m, imports placed in the air) and that it must be removed in production. The dot stops blinking while hovered.
- The text of `page.creatorDot.tip` (fr, en) is rewritten; the old `title` of the dot is removed (the page bubble replaces it).
- Test: `tests/boutons_promenade.py` (bubble hidden without hover, visible and explanatory on hover); `tests/tuiles_objet.py` follows the new text.

### 16/12/2026: 1.15.209 - fix: creator recognised by the room key
- The "creator" test of the take-object feature (100 m limit lifted, import placed in the air) only looked at `Creator` of `config.json` and a misspelt flag (`__CREATOR` instead of `__CREATOR__`): a creator recognised only by the room key (Visits window) saw the import and export but was still blocked by "Object too big", and their imports were placed on the terrain.
- Same family: the 100 m limit was never lifted for a creator anyway, even with `Creator: true` (the flag was set to 1e9, so still true, while the threshold is a constant); it is now set to false.
- `src/core.js`: this test now uses the common test already present (`isCreator162`: `Creator` of the config, page flag, room key), like every other place; the lowercase `creator` option, which was documented nowhere, goes away.
- Test: `tests/prendre_objet.py` (creator by room key takes the 120 m wall; it fails on 1.15.208).

### 16/12/2026: 1.15.208 - the "Place" window can be moved
- The "Place: name" window (pad of U / Take / GLB import) moves by dragging its title, with the mouse or a finger; double-click on the title: back to the original place.
- The window stays on screen; its position is kept by the browser (key `glb2html_movePos`) and by the layout file; "Original layout" also puts it back.
- Dragging the title does not touch the object or the camera.
- New help sentence `page.move.grip` (fr, en).
- Test: `tests/prendre_objet.py` (move, screen edges, buttons after the move, position kept after reload, double-click).

### 16/12/2026: 1.15.207 - fix: the page buttons no longer followed the start of the walk (since 1.15.195)
- Symptom: no "Import GLB" button (creator) while walking, "Capture the mouse", "Fly / Land" and "Export" never shown, "Recenter the view" never hidden, the "Walk (P)" button always shown.
- Cause: the "Deleted (n)" list (1.15.195) wraps the walk handler (`const ow = viewer.onWalk; viewer.onWalk = …`), but `onWalk` had no reader in `core.js`: `ow` was `undefined` and the main handler of the page (buttons, help, fly, import, export) was replaced, so never called again. Only one other handler is wrapped this way (`onVoice`) and it has its reader.
- `src/core.js`: `onWalk` now has a reader (`get onWalk()`).
- New test `tests/boutons_promenade.py` (region with and without `Creator: true`): while walking, Recenter hidden, Capture the mouse shown, Import GLB shown for the creator only; back in the global view: walk buttons hidden; "Recenter the view" brings the camera back to the opening framing. It fails on 1.15.206 and passes with this batch.

### 16/12/2026: 1.15.206 - move pad: Bigger / Smaller, title "Place"
- `src/core.js`: `moveScale(k)` and `viewer.moveSize(sg)`: the size of the object in hand (U, Take, import) is multiplied by 1.1 (by 1.01 in **Precise**); the foot of the object and its horizontal centre do not move, it grows upward; limits of 0.01 to 100 for the node scale; Smaller exactly undoes Bigger.
- `src/template.html`: two buttons **Bigger** and **Smaller** in the pad; pad title "Place: name" (instead of "Move: name", the pad does more than move); tooltip completed. Keys `page.move.bigger`, `page.move.smaller`; `page.move.title` and `page.move.tip` changed (fr and en).
- The size is written in the export like the position and the rotation (object alone, tile, region): checked on the tile export.
- Manual § 7.70 (FR and EN) and appendix; `tests/tuiles_objet.py`: size × 1.1, foot and centre unchanged, exact return, × 1.01 in precise mode, maximum, size written in the tile export.

### 16/12/2026: 1.15.205 - `carryMoveBy` removed
- `src/core.js`: the `carryMoveBy` function (move the carried object by dx, dy, dz) and its `window.carryMoveBy` exposure: no caller in the code, the arrow pad that called it having been removed in 1.15.170. Behaviour unchanged.

### 16/12/2026: 1.15.204 - dead code: conditions guarded by `typeof` on names that do not exist
- Found by `eslint --no-undef` on `core.js` and on the scripts of `template.html` and `viewer_tpl.html` (the names injected at build time and those of `core.js` are declared as globals: no real alert left).
- `src/template.html` (4 places: `hop:` links of the zones and of the paste, tag of the click) and `src/viewer_tpl.html` (click without a reference): the term `!((typeof n !== 'undefined' && …) || (typeof PICK !== 'undefined' && …))` copied from `core.js` in 1.15.149 tested `n` and `PICK`, which do not exist in these scripts: always true, removed. Behaviour unchanged.
- `src/core.js`: same term in two places (tiles zones without a reference, `carryTake`): the `n` branch (never defined there) is removed, the `PICK` branch (defined in `createViewer`) is kept. `isCreator168()`: the tests on `C`, `isCreator` and `isCreatorDev` (never defined) are removed. Last line of the file: the exposure of `restoreDeleted`, `carryMoveBy`, `carryTake`, `carryDrop` on `window`, placed outside `createViewer` where these names do not exist, so never run and with no reader: removed (`restoreDeleted` stays exposed by the `viewer` object).
- Behaviour unchanged; `menu_objet`, `prendre_objet`, `tuiles_objet` and the rest of the browser family identical before / after.

### 16/12/2026: 1.15.203 - histories up to date
- `HISTORIQUE.md` and `HISTORY.md`: one line per batch from 1.15.191 to 1.15.203 (they stopped at 1.15.190).

### 16/12/2026: 1.15.202 - hard-coded French texts moved to the language files; CHANGELOG pair put right
- `src/template.html`: the tile status line (`refreshTileStatus`, `#tileStatus`), the "Import..." label of the button during an import and the tooltip of the creator's red dot (`#creatorDot`) now go through `tr()` / `data-i18n-title`; the "Elsewhere not saved" list of the tile export uses the same key for each tile. New keys `page.tileStatus.modified`, `.saved`, `.clean`, `.item`, `page.import.busy`, `page.creatorDot.tip` (fr and en; the other languages fall back to English).
- `src/i18n/fr.json`: `page.pick.fine` becomes "Élément" (accents); `page.exportTile.others`: "Ailleurs non enregistrées :".
- `CHANGELOG.fr.md`: 20 headings (27, 28 and 29/10/2026, 18/11/2026, "Lot 2", "Lot 3") were indented by two spaces, so they were taken for text; restored as headings. `CHANGELOG.md`: inline code that reproduces an on-screen text or an example stays the French one (`?v=empreinte`, `Chargement...`, `Exporter tout (modifie)`, `[export] mat <nom> ... <LxH>`). `verif_trad` on the pair: 0 errors (5 before).
- `tests/tuiles_objet.py`: check of the status line of the modified tile (accents included) and of the new keys.

### 16/12/2026: 1.15.201 - `tools/renommer_region.py`: rename a region or a group of regions of a Sites tree
- New tool with a window (Tk) and a command line: pick the folder, give the new name, the preview lists everything, then it renames the folder, the `NOM.*` files (tiles and `.bak` included) and follows the `region=` addresses in `regions.json`, `default.json`, the portals of the other regions and the maps.
- The room (`room`, `id`) is not renamed by default (its creator key depends on it): tick the box or `--rename-room`. Each modified JSON keeps a `.bak` and its layout; if it fails halfway, everything is put back as it was.
- French text only, like `tools/config_regions.py`. `CONVERT_OARS.md` section 10 (FR and EN).
- New test `tests/renommer_region.py` (round trip identical to the byte, tiles, spaces, group, failure halfway, command line, window under Xvfb, a real region reopened in Chromium under its new name).

### 16/12/2026: 1.15.200 - --no-export / --allow-export: Export button hidden from visitors
- `glb2html.py`: `--no-export` writes `noExport: true` into the configuration (key present only in that case); `--allow-export` removes it; without an option nothing changes (the last of the two options wins). With `--update`, the existing configuration is kept as it is unless one of the two options is given. `noExport` only hides the **Export** button of an object from visitors (the creator keeps it): **it is not a protection**, the `.glb` files of the tiles stay public.
- `oars2site.py`: `--no-export` is the **default for a new region** (passed on to `glb2html.py`); `--allow-export` is the opposite; with `--html-arg=--update` (or `--html-arg=--no-export` / `--allow-export`) the default is not added and the existing configuration is kept. Regions already converted keep their configuration: `tools/config_regions.py` sets `noExport` for several regions at once.
- Help texts FR and EN; `docs/REFERENCE_OPTIONS.md` regenerated; `CONVERT_OARS.md`, `REFERENCE_JSON.md` and `MANUAL.md` § 7.73 (FR and EN).
- New test `tests/sans_export.py` (key written or absent, `--update`, bubble of a visitor and of the creator in Chromium); `tests/oars2site.py`: default for a new region, `--allow-export`, `--update` with and without the option.

### 16/12/2026: 1.15.199 - documents: sculpt plants, Go closer from the deleted list, 1.15.198 entry corrected
- Manual § 3.4 (FR and EN): snapping of sculpt plants onto their texture (1.15.193, 1.15.198) and the `--no-plant-snap` option.
- Manual § 7.72 (FR and EN): the **Go closer** button on each row of the "Deleted (n)" list (1.15.196).
- `CHANGELOG.md` and `CHANGELOG.fr.md`, 1.15.198 entry: the effect on the fireplace fires and nativity scenes was not demonstrated, text corrected; `CHANGELOG.fr.md`, 1.15.193 entry: a typo ("s'chaque").

### 16/12/2026: 1.15.198 - oar2glb: plants of "repeat 0" sculpts are snapped too
- A sculpt face with a zero texture repeat (`repeat 0`) has a singular transform: `flip_sculpt_v` left the mesh as is, so the plant snapping (1.15.193) did not apply either. These meshes are still not flipped (v unchanged), but the snapping rule is applied to their UVs; if it changes nothing, the mesh stays untouched and the message is shown as before.
- **Correction (1.15.199): the effect of this batch is not demonstrated.** The original entry said that the fireplace fires of Free House Gallery II and Dragonfyre and the nativity scenes of Santa_s_Village were `repeat 0` meshes: that is not demonstrated. Measured on 16/12/2026 after this batch: the same meshes are still "left as is" in the logs (Dragonfyre, Santa_s_Village, Swamp, Uptown), and a diagnostic run on Swamp gave a degenerate transform (zero v repeat, 90° rotation) with no plant grid. The batch is harmless (test passed) but probably has no visible effect.
- `tests/plantes_phase.py`: `repeat 0` case (snapped without flip, `sculptUV` mark, unchanged with `--no-plant-snap`).

### 16/12/2026: 1.15.197 - oars2site: `--tiles-arg` option
- `oars2site.py` now passes arguments to `glb2tiles.py` (`--tiles-arg`, repeatable, like `--oar2glb-arg` and `--html-arg`). Use case: dropping the "delivery boxes" of a batch-converted region, `--tiles-arg=--exclude --tiles-arg="Freebies 20"` (until now only a manual run of `glb2tiles.py` could do it).
- `tests/oars2site.py`: an option refused by `glb2tiles` makes the region fail with the `glb2tiles` message.

### 16/12/2026: 1.15.196 - "Deleted (n)" list: Go closer per row
- Each row of the deleted objects list has a **Go closer** button: the avatar lands in front of the object (like Go closer in the bubble), the list stays open for **Restore** afterwards.

### 16/12/2026: 1.15.195 - deleted objects: the click goes through, no Export, "Deleted (n)" list
- Picking and click-to-teleport only tested the visibility of the mesh itself: the children of a deleted object (a group) still caught the click, and what was left behind became unreachable (the Restore bubble kept coming back). A mesh with a hidden ancestor is now ignored (`visibleUp`, `src/core.js`).
- The bubble of a deleted object no longer offers **Export** (Restore only).
- New **Deleted (n)** button in the bar (walking only, and only when something is deleted): list from nearest to farthest, **Restore** per row, **Restore all**. The list is forgotten on reload (visit only), as before.
- New test `tests/efface_derriere.py` (Chromium): click behind a deleted object, single object and group, Restore.

### 16/12/2026: 1.15.194 - a reconverted tile of the same size is copied into the site
- `place_tiles` (`src/gen_tpl.py`) kept every tile already present with the same size ("not checked nor copied"): a reconversion that only changes values (the plant UVs snapped by 1.15.193, for instance) left the old tiles in the site, and `oars2site --force` looked successful while changing nothing. A tile is now copied when its size differs OR when the source is newer than the site copy (within 2 s); an unchanged tile is still neither read nor copied.
- New test `tests/tuiles_place.py`: missing tile, unchanged, same size but newer, different size, second pass.

### 15/12/2026: 1.15.193 - oar2glb: sculpt plants snapped onto their texture
- Tuft sculpts (a grid with some rows collapsed to a point: flowers, tall grass) cover each plant with a whole number of texture periods, but the plant's first row lands at an arbitrary phase: a single-subject texture with transparent margins (`wild flowers pink`, `field multi-color flowers`) is cut at the card edge and the missing piece reappears on the other side. `flip_sculpt_v` (`tools/oar2glb.py`) now moves the first row of each plant onto the nearest integer (the phase drift from one plant to the next is included). Only when the texture is not rotated, each plant covers a whole number of periods, and the texture has transparent margins (share of opaque pixels on the edge line < 3% once snapped, >= 10% at the current phase, measured with Pillow); grass, bark, textures without margins and a missing Pillow: nothing changes. `--no-plant-snap` turns it off. To update an already converted region while keeping its `config.json`: `oars2site.py --force --html-arg=--update`.
- New test `tests/plantes_phase.py`: a 24-plant field with drifting phase, plants of exactly one period, texture without margins, rotated texture, a single plant (snapped too).

### 15/12/2026: 1.15.192 - tiles: a replaced tile file is no longer served from the browser's old copy
- `urlSource().buf()` (`src/core.js`) read the tiles and the overview with a plain `fetch`: a tile file replaced on the server (same name, older or newer date) could still come from the browser cache after a reload, so a corrected tile looked unchanged. It now goes through `freshFetch`, like the zone images: a HEAD request without cache gives the fingerprint (ETag or Last-Modified, and size), then the file is read at `?v=empreinte`, from the cache if it is there (no new download while the file is unchanged). `freshFetch` takes an optional abort signal, passed on by the tile loading. When the HEAD request is impossible (another site without CORS), plain `fetch` as before.
- New test `tests/tuiles_cache.py`: a tile replaced under the same name with an old date, then with the current date, then left alone; the page must show the new content, and must not download an unchanged tile again.

- `verif_trad.py` on the manual and on the procedures failed after 1.15.190 ("inline code translated"): the example file names of § 7.73 and § 14 were translated (object name, room name). They are now `OBJET.glb` and `SALON-modifie.glb` in both languages, like `NOM` elsewhere.
- No code change. The 4 errors of the CHANGELOG pair were already there before 1.15.190.

### 15/12/2026: 1.15.190 - documents of batches 1.15.116 to 1.15.189
- The documents were late since 1.15.115. Written from the code and the tests of 15/12/2026, in French and in English.
- `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`: § 3.4 (empty meshes, parts at an absurd position), § 7.70 rewritten (free movement with U, move pad, wheel and Alt + drag, flight only when driving), new § 7.72 (creator, Delete / Restore, ghost, Element, Import GLB) and § 7.73 (Export object, tile and region: the corrected original file, ghost kept, replacing the file), appendix 13.
- `docs/fr/PROCEDURES.md`, `docs/en/PROCEDURES.md`: § 10 (keys) and new § 14 (change a region from the page, then replace the GLB).
- `docs/fr/INDEX.md`, `docs/en/INDEX.md`, `docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`: rows and sections for 1.15.116 to 1.15.190.
- `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`: keys `Creator` and `noExport` of `NOM.config.json`, undocumented until now.
- No code change. Noted while writing: the tile status line is in French whatever the language of the page (`src/template.html`, `refreshTileStatus`); to translate in a later batch.

### 15/12/2026: 1.15.189 - Export all edits the original GLB; ghost state kept in exports; button shown only after an edit
- Report from Klaatou (single-GLB region `2Worlds_City.glb`): Export all gave 31.7 MB for an 11.5 MB original (flat rebuild, every texture re-encoded); the ghost state (collision only) was not written in any export; the button said "Export all (modified)" even when nothing was modified.
- `src/core.js`: `pickExportFull` now edits the original GLB bytes (`monoPatchedGLB`, kept in `MONO.orig` for the creator): deleted nodes removed, moved nodes get their new transform in their original node, imported objects added under a wrapper node with `extras.ref`; names, hierarchy and untouched textures stay as they were. Shared helpers `glbAddImported` and `glbFinish` with the tile export.
- Ghost state: written as `extras.ghost = true` (cleared when solid again) by both the tile export and the full export, and read back at load (`ghostFromFile`) so a reloaded file keeps its ghost objects.
- `src/template.html`, `src/i18n/*.json`: Export all shows "Export in progress..." and is disabled during the export, like Export tile; the button is now called "Export region" and appears only once the creator has changed something (`viewer.edited`: move, delete, restore, ghost, import).
- Known limits: single-GLB original kept in memory for the creator only; after Effacer, orphan meshes stay in the binary.
- `tests/menu_objet.py`, `tests/tuiles_objet.py`: full export (deleted, moved, ghost, imported, validator 0 errors), busy button, button hidden then visible, ghost reloaded from the file, `extras.ghost` in the tile export, tile tests for the pad, free camera and Effacer / Restaurer of an imported object.

### 15/12/2026: 1.15.188 - Export tile edits the tile's original GLB instead of rebuilding it
- Report from Klaatou (Green Valley, tiles): the exported tile (36 MB) is meant to replace the original `T_1_0_0.glb` (21 MB), but it was rebuilt flat by `writeGLB`: no hierarchy, no original names, no `extras.ref` / `box`, every texture re-encoded as PNG (about 250 encodings, several minutes in software rendering). Measured on his two files: all meshes were at the same place, only the structure and the size differed.
- `src/core.js`: `pickExportTile` now reads the tile file again (`TL.src.buf`) and edits it (`tilePatchedGLB`): nodes whose `extras.ref` was deleted are removed from the scene (and from the node array); moved objects get their current transformation written into their original node (also objects split over several tiles: each tile has its own copy of the node); imported objects are added under a wrapper node carrying their `ref`, `box` and transformation, the only part that goes through `writeGLB` (new `glbSplit`, `glbJoin`, `glbMerge`). Hierarchy, names, extras and the original images stay byte for byte; empty arrays are dropped.
- Known limit: meshes left without a node after Effacer stay in the binary, the file does not shrink.
- `tests/tuiles_objet.py`: export with an imported GLB, with moved objects (crate, car), after Effacer; original refs, names, hierarchy and images identical, wrapper with `ref`, consistent indices, and gltf-validator when `GLTF_VALIDATOR` points to a folder with `validate.js` (0 errors).

### 15/12/2026: 1.15.187 - Export tile works again when the tile holds an imported GLB; Export all hidden in tiles
- Report from Klaatou (Green Valley, tiles): Export tile always says "Export tile failed", modified or not; the Export all button is shown although it cannot work in tiles.
- Cause (console of Klaatou): `TypeError: Converting circular structure to JSON` in `pickExportTile`, at `tile.grp.clone(true)`. `importGLBFromFile` (`src/core.js`, 1.15.160) sets `userData.importedRoot = grp` on every node of the imported group, **including the group itself**: `grp.userData.importedRoot` is `grp`. `Object3D.copy` copies `userData` through `JSON.stringify`, which fails on that loop. Any clone of a tree that contains an imported object failed (export of a tile, of an object, of the whole region).
- `src/core.js`: `importedRoot` is now a non-enumerable property (`Object.defineProperty`), invisible to `JSON.stringify`; reading it is unchanged. Clones do not keep it, which an export does not need.
- `src/template.html`: the Export all button is hidden in tiles (`pickExportFull` already refused with `tiles`).
- `tests/tuiles_objet.py`: Export tile with an imported GLB in the tile (fails before, passes after).

### 15/12/2026: 1.15.186 - in tiles, an imported GLB is solid where it is put down; Make ghost / solid acts on it
- Report from Klaatou (1.15.185, egg exported again then imported into another region, in tiles): the imported object stays walk-through, and Make ghost then Make solid changes nothing.
- Cause (`src/core.js`, `importGLBFromFile`, line from 1.15.143): after the import, `W.grid` was replaced by a **frozen** collision grid of the whole scene (`buildCollisionGrid(model)`; in tiles, `model` is the tiles root). Tiles, moved objects and ghosts only go through the tile grid: after an import nothing restored it. The imported object, moved with the pad then put down, was only solid where it had been imported, and making an object ghost or solid no longer changed collision. The 1.15.184 test did not move the imported object before putting it down: it missed this.
- `src/core.js`: in tiles, the import rebuilds the moved objects grid (`mgridBuild`) and keeps the tile grid. Same class: Flip, Pivot, Tilt, Roll and Straighten from the bubble (1.15.150 to 1.15.163, callable through `pickAct`) rebuilt the same frozen grid; they go through `regridRef` (1.15.184).
- `tests/tuiles_objet.py`: imported GLB moved 25 m with the pad then put down: it stops the avatar at its new place, no longer at the import place; Make ghost then Make solid on it (failing on 1.15.185).

### 15/12/2026: 1.15.185 - Export (single object): world orientation and scale kept, object centred; unit-length normals
- Report from Klaatou, on `City-Egg.glb` exported with the Export button from another region: the imported egg behaves badly (size, placement, collision). Measured in the file: a single node, `translation [-227.6, -22.08, 240.74]`, no rotation, scale 1, and all 6,654 normals of length 0.5 (`ACCESSOR_VECTOR3_NON_UNIT` errors from the glTF validator).
- Cause (`src/core.js`): `pickExport` gives the clone the object's world position, rotation and scale, then `writeGLB` cancels its root's frame (`premultiply(rootInv)`, 1.15.133 deduplication) before removing the centre: the object lost its world rotation and scale (an upright object came out lying down) and came out shifted by minus the centre instead of centred. Normals were copied as is.
- `src/core.js`: `pickExport` passes `writeGLB` a neutral group holding the clone: rotation and scale kept, object centred, bottom at y = 0 (behaviour intended in 1.15.119). `writeGLB` writes unit-length normals (object, tile and full export). Export all and Export tile do not change otherwise (their root is already neutral).
- `tests/menu_objet.py`: export of a crate turned (0.5 rad) and stretched (2, 1, 1): rotation and scale kept, centred, bottom at y = 0, unit-length normals (failing on 1.15.184).
- **Export the egg again** from its original region: the current file has already lost its orientation.

### 15/12/2026: 1.15.184 - Make ghost / Make solid button; in tiles, an imported GLB is no longer lost with its tile; Delete and Restore keep the tile grid
- Request from Klaatou: a "Make ghost" button in the bubble (walk-through doors, same look); imported objects seemed walk-through and must be solid by default; all of this also in tiles.
- Imported objects: since 1.15.181, importing opens the pad and putting down rebuilds the collision grid; measured here on 1.15.183, the imported object put down is already solid, in a single GLB as in tiles (Klaatou's finding dates from before 1.15.181). Flaw found while checking tiles (`src/core.js`, `importGLBFromFile`): the GLB was added to the tile where the avatar stands; when that tile unloads then reloads, the imported object disappears (measured on 1.15.183: 0 imported mesh after a 600 m round trip).
- `src/core.js`: a GLB imported in tiles goes into the moved objects group (`TL.moved`, never unloaded, `mgrid` grid): it stays after its tile unloads. Make ghost (`ghostToggle`, `GHOST` set, this visit only like Delete): the object is ignored by the collision grid (`userData.ghost`), without changing its look (Klaatou's request), all loaded copies of the same reference, ghosts re-applied when a tile loads (`applyGhostTo`). `regridRef` rebuilds the affected grids: single GLB, the whole grid; tiles, the tiles holding the object and the moved objects. Same class: Delete and Restore (1.15.128, 1.15.166) rebuilt in tiles a non-tiled grid of the whole scene instead of the tile grid; they go through `regridRef`.
- `src/template.html`: Make ghost / Make solid button in the bubble (near, carried, far); Delete and Restore messages translated (hard-coded French since 1.15.172), cannot-delete message translated.
- Texts (fr, en, it, de, es): `page.pick.ghost`, `page.pick.solid`, `page.carry.ghost`, `page.carry.solid`, `page.carry.delete`, `page.carry.restore`, `page.carry.deletefail`.
- Tests: `tests/menu_objet.py` (ghost: walk-through, same look, Make solid button; solid again); `tests/tuiles_objet.py` (ghost then solid in tiles; imported GLB put down that stops the avatar and stays after its tile unloads, failing on 1.15.183); `tests/prendre_objet.py` (imported GLB put down is solid).
- Limit: like Delete, the ghost lasts for this visit only and is not shared with other visitors.

### 15/12/2026: 1.15.183 - pad: roll (15° or 1° in precise mode), the third rotation axis
- Request from Klaatou: a rotation axis was missing. The pad had yaw (turn, Pivot) and pitch (Tilt, Flip); roll was missing.
- `src/core.js`: `moveFlip(angle, fwd)` turns around the camera's forward axis when `fwd` is true (roll), around the right axis otherwise (pitch), centre in place; `moveRoll`: 15 degrees or 1 in precise mode.
- `src/template.html`: ↶ (roll left) and ↷ (roll right) buttons on the Pivot line; labels 15° or 1° depending on Precise.
- Texts (fr, en, it, de, es): `page.move.tiltf` and `page.move.tiltb` name the pitch; new `page.move.rolll`, `page.move.rollr`.
- `tests/prendre_objet.py`: roll in precise mode (1 degree, no pitch) and normal mode (15 degrees, centre in place).

### 15/12/2026: 1.15.182 - pad: tilt (15° or 1° in precise mode); the mouse wheel stays with the camera; free camera: Alt + drag around the object
- Request from Klaatou (after 1.15.181): in free camera one cannot orbit the object, the mouse wheel turning the object; rotation on the other axis is missing, Flip having no precise mode.
- `src/core.js`: the mouse wheel no longer turns the held object (1.15.17 branch removed): it sets the camera as without an object. Alt + drag in free camera orbits the centre of the object in free move (`CARRY.cyOff`, height of the centre above the pivot, noted on taking and on each new base), around the avatar otherwise. `moveTilt`: tilt around the camera's right axis, 15 degrees or 1 in precise mode, centre in place (same computation as Flip). `camPos`: camera position (tests).
- `src/template.html`: ⤵ (tilt forward) and ⤴ (tilt backward) buttons with Flip, Pivot on its own line; labels 15° or 1° depending on Precise.
- Texts (fr, en, it, de, es): `page.carry.take`, `page.help.take`, `page.move.tip` (no more wheel to turn; Alt + drag); new `page.move.tiltf`, `page.move.tiltb`.
- `tests/prendre_objet.py`: rotation with the buttons (the wheel no longer turns the object), tilt in precise mode (1°) and normal mode (15°), Ctrl + wheel with no effect on the object, Alt + drag around the object in free camera.

### 15/12/2026: 1.15.181 - U = free move with a pad (the object no longer follows the avatar), Ctrl: 1 cm and 1°, pad opened on import
- Request from Klaatou: replace attaching the object to the avatar with a move pad (attaching stays only for driving with J), precise rotation to the degree with Ctrl, free camera while moving, pad opened on each GLB import; the imported egg stayed blocked by the scenery although placement must be free, even sunk into the scenery.
- Cause of the blocking (`src/core.js`, `carryTick`): the taken object was placed relative to the avatar (`W.pos`); it could only go where the avatar walks, and the precise mode of 1.15.126 kept that offset.
- `src/core.js`: U, Pick up and the end of an import open the **free move** (`CARRY.free`, centre `fx` / `fz`, pivot height `fy`): arrows / WASD and Page Up / Page Down (or Space / C) move the object alone, along the camera's gaze, 1 m/s (Shift: 3 m/s), without collision or ground (it can sink); the avatar stays put. **Ctrl** or **Precise**: 1 cm per press (`MOVE_DIR`, `moveStep`); mouse wheel: 15 degrees per notch, **1 degree** with Ctrl or Precise, around the centre. Flip: half turn around the camera's right axis, centre in place (`moveFlip`, then `carryRebase`). Free camera: the keys move the camera, the object stays. J on an object in free move: new base at its current place (`carryRebase`), then driving as before. Flying with an object carried with U and its pitch are gone (driving with J keeps them). New `viewer` entries: `moving`, `movePrecise`, `moveStep`, `moveTurn`, `moveFlip`, `movePivot`, `moveBy` (world coordinates).
- `src/template.html`: `#movePad` pad on the right, apart from the bubble (the bubble closes when it opens; its buttons keep their clicks, no listener on the document): turn ±15° (±1° in precise mode), arrows, Up, Down, Flip, Pivot, Precise, Free camera (back to the previous view on closing), Put down; held press repeats. Bubble: Flip, Pivot and Precise removed (they are in the pad).
- Texts (fr, en, it, de, es): `page.carry.take`, `page.help.take` (and `.nofly`) describe the pad; new `page.move.title`, `page.move.up`, `page.move.down`, `page.move.precis`, `page.move.cam`, `page.move.tip`.
- Tests: `tests/prendre_objet.py` (free move, object sunk below the ground, pad, Precise and Ctrl to the cm and the degree, Flip, Pivot, free camera, Put down, imported GLB opened in the pad and sunk; flying with U and the attached third person removed); `tests/menu_objet.py` and `tests/tuiles_objet.py`: current bubble (Delete, Element, Export) and moves with `moveBy`.
- Other visitors see the move live, as before (`obj` presence message); the server does not keep the position: a visitor arriving later sees the object at its original place; an imported GLB is only seen by whoever imports it. Documents (manual § 7.70): next batch.

### 15/12/2026: 1.15.180 - Ctrl+C copies the help text again
- Finding (full suite on 1.15.179, here): `v34` test red, "Ctrl+C is not intercepted (copy possible)"; green on 1.15.118.
- Cause: 1.15.126 (precise move with Ctrl) removed `e.ctrlKey` from the guard of the movement key listener (`src/core.js`); C (go down) being a movement key, Ctrl+C got `preventDefault` and copying no longer worked.
- `src/core.js`: the guard lets Ctrl+C through only; Ctrl + arrows and Ctrl + WASD keep the precise move (in precise mode, up and down are Page Up / Page Down, C is not used).

### 15/12/2026: 1.15.179 - `carryName` restored: no more "carryName is not defined" (Taken, Dropped, Delete, J, Flip)
- Finding (`menu_objet` tests run on `main` 1.15.178): `ReferenceError: carryName is not defined` as soon as an object is taken; `eslint` (`no-undef`) finds 6 calls without a definition: `deleteNode` (Delete), `carryDisplayName`, J mount, Flip, getting off (`driveStop`), and the page's `carrying` getter.
- Cause: the only definition, `const carryName = n => (n.userData && n.userData.name) || n.name || '?';` (1.15.16), disappeared in commit 1.15.172 (`f87544b`), along with the rewrite of the `carryNodeOf` line just above. 1.15.173 removed another line, a local `const carryName = …` from 1.15.151 (a string, not a function), believing it shadowed a function that no longer existed. Consequences reported by Klaatou since then: no Taken / Dropped message, Delete hides the object then crashes before returning the state (no Restore button), J crashes when mounting.
- `src/core.js`: line restored as is, just after `carryNodeOf`. The other names reported by `eslint` (`C`, `isCreator`, `isCreatorDev`, `n`, `restoreDeleted`…) are all guarded by `typeof`: dead code, no crash, left as is in this batch.
- `src/core.js`: three comments from 1.15.119, 1.15.125 and 1.15.134 wrote the name of the test region without its accent; `modulaire` test red ("no region name written in the shell", same cause as in 1.15.111); accent restored.
- Not done in this batch: `tests/menu_objet.py` still expects the old bubble (without Delete, Element, Flip, Pivot, Export); to update in the next batch.

### 14/12/2026: 1.15.178 - attempted restore/placement fix (FAILED)
- The patch attempted to retain the selected root on deletion and correct Creator placement coordinates.
- Klaatou reported unchanged behaviour: restore remains unreliable and the imported object still cannot be placed low.
- Both issues remain open. Continue from the actual applied diff and the runtime path.

### 14/12/2026: 1.15.177 - attempt to repick deleted objects (FAILED)
- The patch stored deleted nodes and attempted to ray-pick them at their former positions.
- Reported result: behaviour remains intermittent; the U/J menu sometimes remains and Restore does not appear reliably.
- Do not consider restore fixed.

### 14/12/2026: 1.15.176 - take/drop messages restored; other fixes unconfirmed
- Klaatou confirmed that take and drop messages returned after applying the patch.
- The proposed deletion/restore and imported-object placement changes did not resolve the reported problems. Do not describe them as working.
- Verify the local source and build from this lot before committing.

### 14/12/2026: 1.15.174 - REVERT click _hideOutside, menu visible again
- Revert of 173 click addition: remove both document.addEventListener('click', _hideOutside, ...) in template.html, back to pointerdown only as in 172.
- Cause: the click listener from the previous show() stayed pending when the bubble hid by timeout. On next click, canvas click reopened via doPick, then the old document click hid it again at once. Menu flashed then no menu.
- Keep 173 for carryName shadowing and Effacé / Restauré.
- git add fixed: src/template.html VERSION dist/ VERSIONS.json, dist/ is committed with this lot. Stop after this lot.


### 14/12/2026: 1.15.173 - Fix Pris shadowing carryName + menu click-outside + Effacé / Restauré
- src/core.js: remove line 4586 const carryName = (PICK && PICK.node && PICK.node.name) ? ... : '' shadowing the carryName function. carryName(node) at line 4606 threw TypeError, onCarry('take') never called, no Pris message, bubble stayed open after Take.
- src/template.html onCarry 2074: Efface to Effacé, Restaure to Restauré. Real line before 173 said Efface / Restaure, infinitive, not Effacé / Restauré.
- src/template.html _hideOutside 2364: also listen to click, to close after reopen by doPick.
- Miss of this lot: added click kills next menu, see 174. dist/ not committed in this lot, git add too narrow.


### 14/12/2026: 1.15.172 - FIX menu on real lines: permanent menu + messages + Delete -> Restore
- Real code found in dumps: U/J menu is not a separate #pickMenu, it is #nameTag .pickActs (template.html). show() at 2329-2364, onCarry at 2074, bt.onclick at 2346.
- Fix 1 - onCarry 2074: it did not know delete / restore, so toast('') = no message. Added delete: 'Efface : ' + name, restore: 'Restaure : ' + name.
- Fix 2 - bt.onclick 2346: Delete showed Restore only if pickAct('delete') returned a state. If it returned null, bubble closed. Now Delete forces state deleted, so Restore button always appears.
- Fix 3 - show 2363: auto-hide only when no buttons (if (!acts)). With buttons, it stayed open until a click elsewhere that never came since 139-163. Now auto-hide after 7s even with buttons, plus pointerdown outside tag closes the bubble.
- Test expected: click object -> Take -> Pris message, Drop -> Pose message, Delete -> Restore button, click elsewhere -> bubble closes. No pad, no cross, no polling.


### 14/12/2026: 1.15.171 - REVERT: remove all pads 164-170, back to original U/J menu
- Report from Klaatou: arrow pad transparent, clicks go through to U/J menu underneath, menu impossible to close, still no take/pose messages, Delete still same.
- Cause: pad 170 z-index under pick menu, clicks through, stopPropagation in capture blocked the document pointerdown that auto-hides the menu. Pads 164-170 broke auto-hide, onCarry messages, Delete -> Restore.
- Fix: remove all pads / toasts / polling / close buttons 164-170, remove carryMoveBy 164-170, back to original U/J menu auto-hide + onCarry messages. No more pad.
- Limit: 139-163 also touched menu, so revert 164-170 alone is not enough. Menu permanence + missing messages still need fix on real menu code (see 1.15.172).


### 14/12/2026: 1.15.170 - Pad separate + close X + restore z-index (FAILED)
- Pad arrows separate from U/J menu, with close X, z-index restored.
- Report from Klaatou: pad transparent, clicks go through to U/J menu underneath, menu impossible to close, still no take/pose messages, Delete still same.
- Cause: pad z-index under pick menu, clicks through, stopPropagation in capture blocked the document pointerdown that auto-hides the menu.
- This lot is part of the 164-170 pad series that broke auto-hide, onCarry messages, Delete -> Restore. Reverted in 1.15.171.


### 14/12/2026: 1.15.169 - REPAIR: arrow pad INSIDE the pick menu, not a separate div
- Report from Klaatou: arrow pad appears on click but has no effect, disappears as soon as one of its buttons is clicked, pick menu U/J stays always visible, Delete always same behaviour.
- Cause: pads 164/165/167/168 were separate fixed divs outside the pick menu. A click on a pad button fired the global pointerdown that clears the selection before the pad's click stopPropagation, so the selection was cleared, the menu hid, the pad hid. The pad and the menu fought each other.
- Fix: remove ALL separate pads 164/165/167/168 + toasts + polling, insert the arrow pad INSIDE the pick menu itself (after Retourner), with stopPropagation on pointerdown + mousedown + click. It shares the pick menu show/hide, so a click on an arrow moves the object and the menu stays visible. J stays Conduire, not Descendre.
- Limit: Delete -> Restore still depends on the real pick menu code. If Delete does not switch to Restore after this, paste the real menu dump, fix on real code, no more guessing.

### 14/12/2026: 1.15.168 - arrow pad bottom-left, synced on real CARRY, J = Conduire, Creator bypass robust
- Report from Klaatou (screenshot): egg 17 x 16 x 8.6 m, menu says Prendre (U) / Conduire (J), pad centred over the menu, clicks go through, pad says Poser but object not taken.
- Fix: pad moved bottom-left, click stopPropagation, pad synced on menu text Prendre -> Poser (not on KeyU alone), J renamed Conduire, isCreator168() tests window.__CREATOR, C.creator, cfg.Creator, isCreator() function, isCreator boolean, isCreatorDev().
- Result: pad still disappeared on click (pointerdown before click), fixed by 1.15.169.

### 14/12/2026: 1.15.167 - SECOURS: floating Restore + floating pad + Creator passes through everything
- Fix: deleteNode saves window.__lastDeletedRef, floating orange Restore button polls it, pad toggles on KeyU, carryTake limit = 1e9 for Creator, carryPlace direct set for Creator.
- Result: pad lied (showed Poser while menu still said Prendre), pad overlapped menu, clicks went through. Replaced by 1.15.168 / 1.15.169.

### 14/12/2026: 1.15.166 - REPAIR: remove pad/polling 164/165, back to working menu U/J/Delete/Restore
- Fix: remove __CARRY_STATE165, remove pad divs, restoreDeleted back to group + mesh, deleteNode without importedTop.
- Result: menu still stayed visible, Delete still did not switch to Restore. Root cause was separate pad divs, fixed by 1.15.169.

### 14/12/2026: 1.15.165 - pad + message via polling __CARRY_STATE165, fusion hidden in tiles
- Fix: carryTake/carryDrop set window.__CARRY_STATE165, pad polls it every 200 ms, fusion hidden in tiles.
- Bug in patch itself: 1-line functions, insertion before function instead of inside, fixed in test, then still failed because polling does not know real CARRY. Replaced by 1.15.166 REPAIR.

### 14/12/2026: 1.15.164 - arrow pad via window.onCarry
- Fix attempt: pad via window.onCarry, messages via onCarry('take'/'drop').
- Bug: template.html onCarry is a local callback passed to core.js, not window.onCarry, and template only handles delete / taken / tooBig, not take / drop. So no pad, no message. Replaced by 1.15.165.

### 14/12/2026: 1.15.163 - fusion checkbox clickable again in tiles (wrong)
- Report: fusion became checkable in tiles, user asked if it has effect in tiles.
- Fix attempt: made it checkable, but it has no effect in tiles. Reverted in 1.15.165/1.15.166: hidden in tiles.

### 14/12/2026: 1.15.162 - delete/restore for imported whole object, fusion hidden, Creator sink
- Fix attempt: deleteNode uses importedTop, restoreDeleted rallies group + meshes, carryPlace Creator bypass ground.
- Bug: importedTop changed the ref, so Restore could no longer find normal objects. Reverted in 1.15.166.

### 14/12/2026: 1.15.161 - tilt / roll / straighten for imported objects
- Added Basculer / Rouler / Redresser controls for imported objects.

### 14/12/2026: 1.15.160 - imported object as single object, click on blanket/shadow selects whole
- Fix: click on sub-element selects importedTop.

### 14/12/2026: 1.15.159 - import GLB: real pivot + rotation on other axis
- Fix: pivot at real centre, rotation on other axis.

### 14/12/2026: 1.15.158 - import GLB: arrow pad for U-held object (first attempt)
- First arrow pad attempt, separate div, did not survive.

### 14/12/2026: 1.15.157 - REVERT to 1.15.153, speed/quality restored
- Report: after 1.15.154-1.15.156, loading very slow, image degraded/crenellated with light rendering on.
- Fix: revert to 1.15.153, light rendering off, loading 2 s, good image. Do not change config.json for retina/antialias.

### 14/12/2026: 1.15.156 / 1.15.155 / 1.15.154 - import fixes that broke loading / click / FINE / carryName
- Attempts that broke loading/click, reverted by 1.15.157.

### 14/12/2026: 1.15.153 - import GLB: carryNodeFine / FINE / carryName fixes
- Fix: carryNodeFine, FINE, carryName errors.

### 14/12/2026: 1.15.152 - 1.15.150 - import GLB: take/drop messages, arrow pad drafts
- Drafts for take/drop messages and arrow pad, did not hold.

### 14/12/2026: 1.15.149 - 1.15.145 - import GLB: blanket/shadow, orientation, Retourner
- Fixes: imported object treated as single object, egg orientation, Retourner worked once.

### 14/12/2026: 1.15.144 - 1.15.140 - import GLB: first fixes
- First import GLB fixes, J kept, object placed in region, included in tile + mono-GLB export.

### 14/12/2026: 1.15.139 - import GLB from visit page
- Request: import GLB from visit page, place in region, included in tile + mono-GLB export, J kept.

### 14/12/2026: 1.15.138 - texture export: emissiveMap fix, validated in Blender
- Fix: emissiveMap, textures returned, validated in Blender.

### 14/12/2026: 1.15.137 - skipped
- Skipped.

### 14/12/2026: 1.15.136 - texture export: multi-material fix
- Fix: multi-material export.

### 14/12/2026: 1.15.135 - texture export: debug
- Debug export.

### 14/12/2026: 1.15.134 - texture export: multi-material
- Fix: multi-material.

### 14/12/2026: 1.15.133 - export GLB: dedup writeGLB
- Fix: dedup writeGLB.

### 14/12/2026: 1.15.132 - tiles: indicator + tile export
- Fix: tile indicator when on modified tile, walk around modified tiles.

### 14/12/2026: 1.15.131 - Creator=True + red spot + bubble
- Fix: NOM.config.json Creator=True unlocks creator-only features, blinking red spot top-left, hover bubble warning to remove in production.

### 14/12/2026: 1.15.130 - export full GLB, U moves + visit deletions
- Fix: complete GLB export with U moves + visit deletions, creator only.

### 14/12/2026: 1.15.129 - 1.15.126 - changelog + reprise
- Changelog 1.15.126-1.15.138, REPRISE.md update.



### 13/12/2026: 1.15.138 - tile / object export: emissiveMap, white textures fixed
- Report from Klaatou: tile export looked OK in the page, but in Blender rocks / trees / wood came out white, even though the textures were in the file. F12 showed almost every textured mat as `col 0,0,0,1 map true emi ffffff emiI 1`, untextured mats as `emi 000000`.
- Cause, in `src/core.js`, `writeGLB`: in glTF, when a material has an `emissiveTexture`, `emissiveFactor` defaults to `[1,1,1]`. The source GLBs from OpenSim have `emissiveMap` = same image as `map`. The export copied `emissive` = white but forgot `emissiveMap`. In the exported GLB: white emissive, no texture to modulate it -> white wash, even though `baseColorTexture` was there.
- Fix, in `src/core.js`: `items` now also carry `emissiveMap` + `emissive * emissiveIntensity` (baked). `imgBytes` also converts `emissiveMap` images (same image object as `map` -> same texture index, no duplicate bytes). `matMap` key includes the emissive texture index, `mDef` writes `emissiveTexture` when present. Safety: if `emissiveMap` exists but no index, `emissiveFactor` is forced to `[0,0,0]` instead of white. F12 log adds `emiMap true/false`.
- Verified by Klaatou: reopened the exported tile in Blender, textures back (rocks, wood). F12 now shows `emi ffffff emiI 1 emiMap true` on textured mats.
- Vocabulary: geo = geometry (positions, normals, UVs, indices), mat = material (baseColor, metal / roughness, emissive, alpha), image = texture image (PNG bytes).

### 13/12/2026: 1.15.137 - NOT RELEASED, skipped
- Planned: global busy guard + immediate toast on tile export, to block a 2nd click.
- Skipped: in 1.15.136 the button already switches to `Export en cours...` and stays disabled, so the extra guard was not needed. Number kept empty to avoid a gap.

### 13/12/2026: 1.15.136 - tile export: emissive + COLOR_0, readable logs, anti double-click
- Fix, in `src/core.js`, `writeGLB`: `emissiveFactor` exported (was lost), vertex colours `COLOR_0` exported when the geometry has a `color` attribute (was lost). `matMap` key + `geoMap` key include emissive and `COLOR_0`, so two meshes that differ only by emissive or vertex colour no longer share one material / geometry.
- Logs, in F12: readable format, `col r,g,b,a` instead of `Array(4)`, plus `emi` (hex), `emiI`, `metal`, `rough`, `COLOR_0 true/false`. Only logged when useful (with texture + `COLOR_0` or non-black emissive, or no-map).
- Anti double-click, in `src/template.html` + `src/core.js`: tile export button disabled + text `Export en cours...` during export, re-enabled in `finally`. `pickExportTile` has a `_exportTileBusy` guard.
- Verified by Klaatou: tile export OK with all textures, button does switch to `Export en cours...`.

### 13/12/2026: 1.15.135 - tile / object export: debug logs
- Fix, in `src/core.js`, `writeGLB`: F12 log per material group, `[export] mat <nom> color <col> map true/false img <LxH> groups <n> matIdx <i>`, plus `no-map` variant. If a texture is present, `col` is forced to white `[1,1,1,opacity]` so a black `baseColor` does not darken the texture.
- Goal: see, for each mesh, if it has a texture, its size, and if it is split by groups, to diagnose the missing-texture bug (see 1.15.134 / 1.15.136 / 1.15.138).

### 13/12/2026: 1.15.134 - writeGLB multi-material by groups
- Report: a mesh with several materials (ex: a box with 6 faces, a lioness) came out all black or with only one texture.
- Cause, in `src/core.js`, `writeGLB`: one mesh = one material, the first one only. The other groups / materials were dropped.
- Fix: split by `geometry.groups` (`{start, count, materialIndex}` on indices). One `items` entry per group, with its own material (`map`, `col`, `metal`, `rough`, `transparent`, `opacity`, `alphaTest`). Same TRS for all groups of the same mesh. No groups -> one group for the whole mesh.
- Vocabulary: geo = geometry, mat = material, image = texture image. A group = a slice of the index buffer that uses one material.

### 13/12/2026: 1.15.133 - writeGLB dedup, TRS per node, shared geo / mat / image - 69 Mo -> 9.5 Mo
- Report from Klaatou: original `Nebadon_Large_Structures.glb` 4.90 Mo, first full export 68.76 Mo, Blender white / not responding. `C:` had only 0.15 GB free.
- Cause, in `src/core.js`, `writeGLB`: world matrix baked into every vertex, one geometry + one material + one image copy per mesh, even when identical.
- Fix: no more baked world matrix, each node exports its TRS (translation / rotation / scale). Dedup by content: geo shared when positions + indices + UVs + normals identical, mat shared when `col` + `metal` + `rough` + `transparent` + `opacity` + `alphaTest` + texture index identical, image shared when same image object (one PNG conversion). 24721 materials -> 78 in the test case.
- Verified by Klaatou: export 9.53 Mo, about double the original, acceptable, opens in Blender.
- Vocabulary: geo = geometry, mat = material, image = texture image (PNG bytes). Dedup = one copy in the file, many meshes point to it.

### 13/12/2026: 1.15.132 - tiles: modified unsaved tile indicator + export single tile
- Request from Klaatou: when standing on a modified, unsaved tile, show it, so no modification is missed by walking to neighbouring tiles. Warn if modifications touch other tiles and would not be saved.
- Fix: tile status indicator (modified / unsaved) in the page, refreshed while walking. `Export tile` exports only the current tile (with its U moves / deletions), not the whole region. Warning if the current edits touch other tiles.

### 13/12/2026: 1.15.131 - Creator=True in NOM.config.json unlocks creator without salon key
- Request from Klaatou: creator features without the salon key, for local work.
- Fix: if `NOM.config.json` has `Creator: true`, creator features are unlocked without the salon key. Blinking red dot top-left + hover bubble warning to remove it in production. `NOM.config.json` is never committed, it belongs only in a site folder, not in the Web_3D repo.
- Safety: production must not leave `Creator=True` enabled.

### 13/12/2026: 1.15.130 - full GLB export, creator-only + fix // onWalk
- Request from Klaatou: creator-only full GLB export with U moves and deletions.
- Fix, in `src/core.js`: `pickExportFull` exports the whole region (with U moves / deletions applied) as one GLB. Creator only, recognised by the salon key kept by the browser, not by the presence server. Also fixed a `//` comment in the middle of an `onWalk` line (was breaking the line).

### 13/12/2026: 1.15.129 - generic Element mode
- Request from Klaatou: generic everywhere, not only `Club_House.glb`. Also for U move, not only delete.
- Fix: Element mode selects one element inside a too-large object (ex: a door inside a house), anywhere, for U move and for delete. No more hard-coded object list.

### 13/12/2026: 1.15.128 - temporary visit-only delete
- Request from Klaatou: optional permanence first, then only temporary visit-only delete, like U moves. No `NOM.config.json`, no download, no GLB edit for now.
- Fix: delete hides the object for the visit only. It comes back on reload / departure. No permanent change.

### 13/12/2026: 1.15.127 + 1.15.126 - precise carried-object move, Ctrl + arrows / letters, 1 cm step
- Request from Klaatou: U-grabbed object moved point-by-point. Shift is run, so use Ctrl instead. 1 cm step, not 5 cm.
- Fix: precise mode for the carried object, `Ctrl` + arrows / letters, 1 cm step. `Precis` button in the page. Works on the selected sub-element too (see 1.15.129).

### 13/12/2026: 1.15.133 - Deduplicated GLB export, Blender no longer hangs
- Report from Klaatou: original GLB 4.9 MB, exported after one building deleted 68.7 MB, Blender white, not responding. `Dump-GLB-Stats.py`: original 4818 nodes, 397 meshes, 78 materials, 23 images; exported 24721 nodes, 24721 meshes, 24721 materials, 342 images, bin 44.5 MB.
- Cause, in `src/core.js`, `writeGLB`: it baked the world matrix into every vertex (`pos.applyMatrix4(m)`), so twice the same window in 2 places became 2 different geometries, impossible to share. And it created 1 material + 1 mesh + 1 node per mesh, without deduplication.
- What geo / mat / image means: **geo, the shape** (vertices, triangles, example a window shape, a wall, a roof; 397 shapes for 4818 objects, the same window is used for 100 buildings, it must be written once); **mat, the paint** (color, metallic, roughness, transparent or not, and which texture it uses; 78 paints for 4818 objects); **image, the texture** (the image file itself; 23 images for 78 paints, the same brick image is used for several paints).
- Fix: we no longer bake the position into the shape. The shape stays at its origin, and the node says `translation / rotation / scale`: "put this window there". We share: same shape = written once, same paint = written once, same image = written once (image deduplicated by image object, not by texture object).
- Result: Nebadon 24721 meshes / 24721 materials / 342 images -> ~397 meshes / ~78 materials / ~23 images. 68.7 MB -> 9.53 MB with one building less. Still bigger than the 4.9 MB original because textures are re-encoded as PNG and there is no Draco / meshopt compression, but Blender opens it. Full disk (0.15 GB free) also seen during the test: `gltfpack -vpf` in `ENOSPC`, Blender without room for its temp files.

### 13/12/2026: 1.15.132 - Tiles: modified unsaved tile indicator + export tile alone
- Request from Klaatou: in tiles, know when standing on a modified unsaved tile, and walk to neighbouring tiles to check them, with a warning if the edits touch other tiles and would not be saved.
- Fix: `tileMods()` / `tileStatus()` in `src/core.js` (deleted = nodes `visible = false` in their tile with `ref` in `DELETED`, moved = `TL.movedRefs` + `movedTiles`), `#tileStatus` banner in `#bar` refreshed every 800 ms: "Tile tile_0_0 - modified, not saved (2 deleted, 1 moved)" in orange, "saved" in green after export, "nothing to save" otherwise, plus "Elsewhere not saved: tile_0_1 (1 deleted)".
- `Export tile` button: creator only, tiles only, visible when walking. It clones the tile where you stand as-is, already in world coords (`grp = gltf.scene`, added as-is under `TL.root`), prunes the `DELETED`, adds back the prims from `TL.moved` that have this tile in `movedTiles`, `writeGLB(clone, 0,0,0)`, file `tile_0_0-modifie.glb` to replace. It keeps a `SAVED_TILE_MODS` snapshot to say if the tile is still modified after.
- Fix in the patch: `//` in the middle of the `onWalk` line + `await` in a non-`async` function would have re-commented the `};` and stuck the page on `Chargement...` as in 1.15.130. Changed to `/* ... */` + sync call.

### 13/12/2026: 1.15.131 - Creator=True in NOM.config.json unlocks creator without salon key
- Request from Klaatou: `Creator=True` in `NOM.config.json` must unlock creator without a presence server, with a blinking red dot top-left and a hover bubble warning to remove it in production.
- Fix: `pickExportFull` checks `cfg.Creator` or `window.__CREATOR__` or the kept salon key; `template.html`: `#creatorDot` blinking red div + bubble "Creator mode - remove Creator=True in production", `Exporter tout (modifie)` button visible creator only.
- Do not commit `NOM.config.json`: it is a site config, local, not a file of the `Web_3D` repo. The 1.15.131 patch had created one at the root by mistake, removed from tracking by `git rm --cached NOM.config.json` + added to `.gitignore`, removal commit. The real site config is the one in the site folder, not this one.

### 13/12/2026: 1.15.130 - Full GLB export with edits, creator only
- Request from Klaatou: full GLB export with U moves and deletions, creator only, single GLB only, tiles blocked.
- Fix: `pickExportFull()` in `src/core.js`: clone reset to position 0 / identity quaternion to get back to origin coords, otherwise `cfg.rotate` would be baked twice. U moves are already in local positions. `DELETED` are pruned from the clone in parallel with the original, otherwise `writeGLB` would re-export the children of a deleted group. `Exporter tout (modifie)` button in `#bar`, creator only.
- `onWalk` fix: a `//` in the middle of the `onWalk` line commented the `};` and stuck the page on `Chargement...`. Changed to `/* ... */`.

### 13/12/2026: 1.15.129 - Generic sub-element selection, everywhere
- Request from Klaatou: generic sub-element selection everywhere it is possible, not only `Club_House`, and for U move, not only for deletion.
- Fix: `objRef` / `carryNodeOf` / `PICK` use the touched sub-element, not only the parent building. U move and deletion act on the selected sub-element, with its `wrapper` and prims.

### 13/12/2026: 1.15.128 - Temporary deletion only
- Request from Klaatou: first optional permanence, then only temporary like U moves. The object comes back when the visitor leaves / reloads. No `NOM.config.json`, no GLB change for the permanent one for now.
- Fix: delete key / button in the click menu, `DELETED` in memory, node `visible = false`, comes back on reload. Permanent deletion inside the original GLB is postponed, creator only.

### 13/12/2026: 1.15.127 - Precise move: 1 cm step, Ctrl instead of Shift
- Request from Klaatou: point-by-point move with U, not 5 cm, 1 cm. Shift is run, so use Ctrl instead.
- Fix: `CARRY` / `carryMove`: 1 cm step, Ctrl key for precise move, Shift stays run. Step applied on the 3 axes, with clone recentring.

### 13/12/2026: 1.15.126 - Precise point-by-point move with U
- Request from Klaatou: precise point-by-point move with U, to place an object to the centimetre, not on the fly.
- Fix: precise `CARRY` mode, step move, with U to take / drop, and the step shown. First version, fixed in 1.15.127 for the 1 cm step and Ctrl.

### 12/12/2026: 1.15.125 - object export: shared vertices (convoar), centred box
- Report from Klaatou: after 1.15.124, the exported GLB still had its rotation axis at an outside corner in Blender, while `Dump-BBox.py` already showed a `GLOBAL` box centred in X / Z.
- Cause, in `src/core.js`: `writeGLB` copied the whole vertex buffer, and `pickExport` computed the box with `Box3.setFromObject`; for a mesh whose vertex buffer is shared with the whole region (convoar), the box was 69 m and the centre fell outside the object. Same cause as the collision box / `nodeBox`, already fixed, but not at export.
- Fix: `writeGLB` copies only the vertices used by the index (`used` / `order`, remapped), `pickExport` computes the box on used vertices only (`usedBox`, same exclusions as `writeGLB`: invisible and 100 % transparent + opacity 0).
- Verified by Klaatou with `Dump-BBox.py` on `Lounge-&-Umbrellas (2).glb`: `GLOBAL min [-4.09, 0, -4.09]`, `max [4.09, 4.49, 4.09]`, `centre [0, 2.24, 0]`, `size [8.18, 4.49, 8.18]`, origin at ground centre. Remaining Blender point, outside the file: the middle button orbits the camera, not the object (`A` then `Numpad .` / `View` > `Frame Selected` to reframe the view); the small brick `Good_Year_Blimp_20_98` left in the scene, selected by `A`, shifted the centre; deleted, rotation OK.

### 12/12/2026: 1.15.124 - object export: skip 100 % invisible meshes
- Report: after 1.15.123, the black shell turned invisible in Blender was still in the file.
- Fix, in `src/core.js`, `writeGLB`: skips meshes whose materials are all `transparent` + `opacity 0`, array included; semi-transparent (glass, 0.5) stay.
- Effect: shells are no longer in the exported GLB at all, not just invisible.

### 12/12/2026: 1.15.123 - object export: alphaMode BLEND / MASK
- Fix, in `src/core.js`: `transparent` / `opacity` / `alphaTest` kept per mesh; GLTF material `alphaMode` `BLEND` if transparent or opacity < 1, `MASK` + `alphaCutoff` if `alphaTest` > 0.
- Verified by Klaatou: the black shell turned invisible in Blender, but still in the file.

### 12/12/2026: 1.15.122 - object export: baseColor textures as PNG
- Fix: textures (`map` → `baseColorTexture`, converted to PNG via `canvas`, deduplicated by texture object, unreadable texture skipped without breaking the export, `writeGLB` made `async`).
- Verified by Klaatou: parasol + wicker table OK, the 2 loungers black.

### 12/12/2026: 1.15.121 - object export: orientation fixed (object turned 90 degrees)
- Report from Klaatou: the 1.15.120 export produced a GLB, but not turned the right way. Example of the mini plane at the airport: in the page feet down, spike up, wings left-right; in Blender feet to the right, wings up-down.
- Cause, in `src/core.js`: `writeGLB` did `invRoot * matrixWorld`, so it cancelled the clone's world rotation and the recentring. The export came out in the object's local coordinates, not in its world orientation.
- Fix: `writeGLB` bakes the full world matrix of each mesh, then subtracts only the box centre in X / Z and the box bottom in Y (option B, unchanged); `pickExport` no longer moves `clone.position`, it passes the offset to `writeGLB`. The same mini plane arrives in Blender feet down, spike up.
- Unchanged limit: geometry + colour + metal / roughness, no textures yet.

### 12/12/2026: 1.15.120 - object export without GLTFExporter.js (no more .js files to copy)
- Report from Klaatou: no wish to copy .js files here and there, the HTML files know how to find the three.js libs.
- Cause: 1.15.119 did an `import('three/addons/exporters/GLTFExporter.js')`, and the importmap asked for the file, but it had been removed from `bin/`, so `build.py` no longer copied it to `dist/lib` (404). The HTML files find the libs because `build.py` copied them once from `bin/` to `dist/lib`, not by magic.
- Fix: no more `GLTFExporter.js` at all. `src/core.js`, `writeGLB`: minimal built-in GLB writer, with the already loaded three.js (positions, normals, UVs, indices, colour + metal / roughness); `src/gen_tpl.py`: `GLTFExporter.js` removed from `CORE_FILES`. No file to copy, no more dynamic import.
- Generated GLB valid (`glTF` v2 header, readable JSON), tested in sandbox. Limit: no textures yet, a multi-material mesh comes out with the first material.

### 12/12/2026: 1.15.119 - object export: Export button in the click menu
- Request from Klaatou: Export button in the click menu on an object, next to the U and J buttons, so you have to be near the object; downloads the GLB of that object alone, reusable elsewhere.
- Rules: if `noExport` is true in `NOM.config.json`, no button except for the creator (identified by the key kept by the page); file name = cleaned object name + `.glb`, fallback `objet.glb`; recentring option B: box centred, centre at 0,0,0, bottom at y=0, world orientation + scale kept; i18n texts in fr, en, it, de, es; toast + `[export]` line in the F12 console.
- First version with `GLTFExporter.js` as a dynamic import: button present, but 404 `Failed to fetch .../lib/three-0.160.0/GLTFExporter.js` (importmap OK, file missing from `dist/lib`). Replaced by 1.15.120.

### 11/12/2026: 1.15.118 - `prendre_objet` and `conduire_objet` tests: pitch measured with the key still held
- CI #213 (commit 1.15.116, which only touches `oar2glb.py`): 192 tests out of 193, `prendre_objet` red on a single check: "[vol avec fusion] en descente le nez est en bas (tangage < -15 degres)", measured -10.1.
- Cause, in the test: position and pitch read **after** releasing Page Up / Page Down; as soon as the key is released, the target pitch goes back to 0 (`src/core.js`, `pitchT`, time constant 1/8 s): one slow frame in software rendering between the release and the measurement is enough (from -30 to -10 degrees in about 0.14 s). The climb had the same flaw, and so did `conduire_objet`. In `prendre_objet`, 1 s of descent after 1 s of climb could also land the crate before the measurement.
- `tests/prendre_objet.py` (flight with U) and `tests/conduire_objet.py` (flight at the wheel): measurement with the key still held, then release; 0.6 s descent in `prendre_objet` (like `conduire_objet` since 1.15.40). Thresholds and page code unchanged.

### 11/12/2026: 1.15.117 - `oar2glb.py`: an object part at an absurd position is removed (region invisible in the page)
- Report from Klaatou: Green Valley (GLB made with 1.15.116) shows in Blender, but the page shows nothing, as a single GLB as well as in tiles.
- Cause, found in the attached GLB (valid for the Khronos validator, loaded by three.js here): 8 child nodes (link parts: "Primitive", "outside rocks small") have an absurd position coming from the OAR (9.8e31 m, -9.1e19 m, 4.6e19 m in height); the bounding box of the region goes up to 9.8e31 m, and everything the page sets from this box (view, ground, tile cutting) goes to infinity. `drop_far` only checked the root nodes of the scene (log: "0 object(s) outside region removed").
- `tools/oar2glb.py`, `drop_far`: same rule (region size + 10 m horizontally, `--max` in height) for each child node, in world position (`Tree.world`); the part goes with its own children, the rest of the object stays; one `[outside region]` line per removed part; terrain patches are never removed; a `children` list left empty is removed when writing (`drop_empty_children`, 1.15.116).
- New test `tests/hors_region_enfants.py` (fails on 1.15.116). The attached GLB, run through the new `drop_far`: bounding box of the region brought back to a few hundred metres (not tried here: the page with its textures). **Convert again** Green Valley.

### 11/12/2026: 1.15.116 - `oar2glb.py`: convoar's empty meshes are removed (GLB unreadable by the page and by Blender)
- Report from Klaatou: the Epic Citadel OAR (same failure with the copy from The Oar Shop and the one from Outworldz, through `oars2site.py` or `oar2glb.py`) gave a GLB that the page refused ("Erreur de chargement : Cannot read properties of undefined (reading 'length')") and that Blender could not read ("couldn't parse the gltf"), although the log ended with `[OK]`.
- Cause, found in the attached GLB: mesh 609 has no `primitives` field (its `uniqueHash` is the SHA-256 hash of nothing): convoar writes it that way for an OAR mesh without geometry (19 "personnage fille nonne" / "nun" nodes). glTF requires at least one primitive per mesh; the three.js loader reads `primitives.length` and stops, Blender refuses the whole file. `oar2glb.py` did not check this case.
- `tools/oar2glb.py`: `drop_empty_meshes` removes meshes without a primitive, removes `mesh`, `skin` and `weights` from the nodes that used them (their children stay, no node is removed) and renumbers the other meshes; called after reading convoar's glTF and just before writing the GLB; same class: `drop_empty_children` removes, before writing, the `children` lists left empty when the removal of invisible prims takes away the last child of a node (`EMPTY_ENTITY` error of the validator, nodes 25 and 1107 of the attached GLB); log line `[empty mesh] N empty convoar mesh(es) removed` with the object names; new text `py.oar2glb.mesh_vide` in fr, en, it, de, es.
- New test `tests/mesh_vide.py` (fails on 1.15.115). The attached GLB, repaired by these two functions, is valid for the Khronos glTF validator (0 errors; before: 3) and loads in three.js here (not tried: Blender). **Convert again** the OARs whose GLB is refused this way.

### 11/12/2026: 1.15.115 - documents: click on an object, objects in tiles, carried object in third person
- The documents did not yet describe batches 1.15.111 to 1.15.114; the manual still said "refused in a tiled region".
- `MANUEL.md` / `MANUAL.md` § 7.70: bubble of the click on an object (name, size, Pick up and Drive within 6 m, Go closer, Put down, Get off, terrain never offered, "already held", no size limit through the bubble, 100 m with the keyboard), third person, tiled region (cutting with references), help (H), `menu_objet` and `tuiles_objet` tests; appendix "Additions 1.15.111 to 1.15.115".
- `PROCEDURES.md` § 10 (FR and EN): "click on an object" line added; two errors fixed: the wheel turns the carried object 15 degrees per notch (it does not move it closer) and **Y** only turns the driven object (`src/core.js`: `CARRY.ang` on the wheel, `carryYaw`).
- `INDEX.md`, `VUE_ENSEMBLE.md` / `OVERVIEW.md` (state line and "Walking around" line), history 1.15.111 to 1.15.115.

### 11/12/2026: 1.15.114 - carried object (U) stable in third person
- Report from Klaatou: in third person, the carried object flipped from right to left with the avatar's movements, so precise placement was impossible. Cause: the object was placed in the frame of the avatar's heading (`W.yaw`), but in third person the avatar turns towards its walking direction (walking follows the camera, `W.tyaw`): each arrow key changed the heading, hence where the object was.
- Fix: in third person, when not driving, the reference heading of the carried object is the camera's (`W.tyaw`); the object keeps its place relative to the camera, and the arrows and camera rotation move it predictably. First person, free view and driving: unchanged (avatar heading, `W.yaw`).
- `src/core.js`: `carryYaw()` added, used by `carryTake`, `carryTick`, `carryPlace` and `driveToggle`. `tests/prendre_objet.py`: new `troisieme` check (move back, side step, camera rotation: the object − avatar offset stays the same in the camera's frame).
- Not tested: Windows, Edge, touch screen.

### 11/12/2026: 1.15.113 - tile mode: pick up, put down and drive an object (U, J and the click menu), split objects included
- Request from Klaatou: U, J and the click menu (1.15.112) also work in a tiled region. A picked-up object leaves its tile for a "moved objects" group (`TL.moved`) that is never unloaded: it stays where it is put for the visit, even when its tile is unloaded and loaded again (the reloaded tile's copy is removed on arrival).
- Object split by glb2tiles (over `--whole-weight` or `--whole-extent`): each tile holds a copy of the object's node (same `extras.ref`, same original transform) with only its own pieces. On pick-up, the copies from loaded tiles are gathered into the picked object; those from tiles loaded later join it on arrival, already at their place in the moved object. While a tile is not loaded, the object is incomplete.
- Collisions: the original tile's grid is rebuilt on pick-up (no ghost wall), a grid of the moved objects is rebuilt on each pick-up and put-down; the composite tile grid reads it everywhere. Materials and textures of a moved object are kept when its original tile is freed; lights and fullbright objects are kept too.
- Presence: object reference = glb2tiles `extras.ref` (same rule as a single GLB); an object moved by another visitor also leaves its tile (grids not rebuilt, as with a single GLB).
- Tiles without references (before v32, `--no-refs`): the menu says so (also without `--names`), U and J take nothing; the "not available in tile mode" message is gone (`page.carry.tiles` replaced by `page.carry.norefs`, 5 languages).
- Driving, a tile ahead not ready yet: stop and "Loading the ground…" (before: stop without a message).
- Limit: the overview (one geometry per tile) still shows an object of 3 m or more at its original place while its detailed tile is unloaded.
- `src/core.js`: `TL.moved`, `TL.movedRefs`, `TL.mgrid`, `tilesAdopt`, `tileAbsorbMoved`, `movedAttach`, `mgridBuild`, `tileRegrid`, `refsKeep`, `refsAddTree`, `objRef`; `TG` reads `TL.mgrid`; `disposeTile` keeps the moved objects' materials and textures; `carryTake`, `carryDrop`, `carryState`, `objSend`, `objApply`, `driveStep`, `refreshCollision`, `closeTiles`, `loadTiles`, `tileStart`. `src/template.html`: `norefs` messages. New test `tests/tuiles_objet.py`; "not tested" notes of `prendre_objet`, `conduire_objet`, `menu_objet` updated.
- Not tested: Windows, Edge, presence in tiles (another visitor), overview, light of a moved object. Documents behind: manual (U, J, click menu, tile mode).

### 10/12/2026: 1.15.112 - click menu on an object: Pick up, Drive, Go closer, object size
- In walk mode, a click on an object opens a bubble with its name, the size of the whole object (length × width × height) and buttons: **Pick up (U)** and **Drive (J)** within 6 m, **Go closer (N m)** beyond (the avatar lands on the ground 1.5 m from the edge of the object, facing it, and the bubble then offers Pick up and Drive), **Put down (U)** and **Drive (J)** on the carried object, **Get off (J)** on the driven object. The buttons act on the clicked object (same unit as U: the node placed under the model wrapper), without aiming at the centre of the screen.
- The menu exists even without `--names` (the bubble then shows only the name, the size and the buttons; nothing for the ground); with `--names`, the part and material are still shown.
- No size limit on click (the size is shown first); the terrain (oar2glb `Terrain i,j`, `extras.terrain`, old `Terrain` node) is never offered; tile mode and an object held by another visitor: message, no button. U on the keyboard keeps the 100 m limit (tolerant aiming).
- The bubble with buttons stays open until a click elsewhere or 1 m of walking; the buttons do not take the focus (U, J and the arrows stay active). Go closer does not change the arrival (R). Help (H), Objects group: click line.
- `src/core.js`: `carryTake(node, limit)` taken out of `carryToggle`, `driveToggle` unchanged, `PICK`, `nodeBox` (box of the whole object, merged or not), `isTerrainObj`, `carryState`, `carryNear`, `pickAct` (API `viewer.pickAct`), `pickTick`; `pickNdc` adds `info.carry` in walk mode. `src/template.html`: `#nameTag` bubble also without `--names`, `.pickActs` buttons. Texts fr, en, it, de, es: `page.pick.size/take/drive/drop/leave/near/terrain`, `page.help.pick`. New test `tests/menu_objet.py`.
- Not tested: Windows, Edge, touch screen, tile mode, object held by another visitor.

### 10/12/2026: 1.15.111 - `modulaire` test red: a `core.js` comment contained the name of the test region
- CI #206: `tests/modulaire.py` failed on "no region name written in the shell". The comment added in 1.15.107 to `src/core.js` ("la plus petite boite qui le contient") contains `boite`, the name of the test region, and it is copied into the shell. The word becomes "boîte". No change in behaviour.

### 10/12/2026: 1.15.110 - documents: stop ignoring a visitor, chat commands, chat while offline
- The documents did not yet speak of batches 1.15.108 and 1.15.109.
- `MANUEL.md` / `MANUAL.md` § 7.25: "Stop ignoring" (click on the avatar or name, even without private messages and alone with the ignored visitor; Restore button; "Ignored" panel; `/unignore pseudo`, `/unignore all` or `/unignore tous`), commands recalled in the help (H), answer written in the chat, top message shown 6 s; Enter while offline: "Chat unavailable: offline" (repaired); § 7.71: title, "Restore" bullet, `tests/designorer.py`; appendix "Additions 1.15.108 to 1.15.110".
- `INDEX.md` (stop ignoring), `VUE_ENSEMBLE.md` / `OVERVIEW.md` (private messages line), histories 1.15.108 to 1.15.110.

### 10/12/2026: 1.15.109 - chat commands: answer also written in the chat, top message shown 6 s, "offline" line repaired
- Reported by Klaatou: `/unignore` ran with no visible reaction for a tester. Reproduced in Chromium: the confirmation existed, but only in the message at the top centre of the screen (`toast`, 4 s), far from the chat where the visitor is looking; the same for every answer of `/ignore`, `/unignore` and `/mp` (confirmations, unknown name, usage, private messages unavailable).
- `src/template.html`: in `sendLine`, every answer goes through `say` (top message **and** system line of the chat); `mpIgnore` and `mpUnignore` take this function (by default the top message only: click on a visitor, Restore button, "Ignored" panel unchanged); `/unignore` without a name gives its usage (before: "No visitor named “” online"); top message shown 6 s instead of 4 (whole page).
- Same class: `viewer.onChat` has no getter (`src/core.js`, `set onChat` only), so `viewer.onChat({ system: true, … })` in `openChat` (chat opened while offline) threw an error instead of writing "Chat unavailable: offline"; the callback is now named `chatAdd` and called directly.
- Text: `page.mp.usage.unignore` (five languages; it, de, es by me, not reviewed). `tests/designorer.py`: sections 5 and 6. Not tried: Windows, Edge, touch screen.

### 10/12/2026: 1.15.108 - stop ignoring a visitor: click on him, Restore button of the "Visitors" window, chat commands in the help (H)
- Reported by Klaatou: an ignored visitor could only be restored with `/unignore`, missing from the help (H), or from the "Ignored" panel of a private message window, which does not open when the only other visitor is the ignored one. Diagnosis (`src/template.html`): `viewer.onPeerClick` only gave an ignored visitor the message "You are ignoring X: restore with /unignore X", and nothing at all without private messages (the `dmOK` test came first); the "Visitors" window (1.15.92) marked the row "(ignored)" and hid Message, with no way to restore him.
- `src/template.html`: `mpUnignore(k)` (single way to stop ignoring: "Ignored" panel, `/unignore`, click, "Visitors" window); click on an ignored visitor: question "You are ignoring X. Stop ignoring him?" (Yes / No, same `#mpAsk` box), also asked without private messages (ignoring also hides chat and bubbles); "Visitors" window: **Restore** button on the row of an ignored visitor (`WHO_DM.unign`), Message comes back afterwards; Chat group of the help (H): line `/mp`, `/ignore`, `/unignore` (or all).
- Texts: `page.help.chat.cmds`, `page.mp.ask.unignore`, `page.who.restore.tip` (fr, en, it, de, es; it, de, es by me, not reviewed).
- New test `tests/designorer.py` (real `presence_server.py`, with and without `--no-dm`). Not tried: Windows, Edge, touch screen. Documents (manual § 7.71 and private messages) behind.

### 10/12/2026: 1.15.107 - overview of the tiles: a glowing dot for each OAR light and each fullbright object
- Request from Klaatou. Diagnosis: `glb2tiles.py` only keeps in the overview the objects of at least 3 m (`--ov-threshold`, `tools/glb2tiles.py`) and puts a single material per tile in it (vertex colours): the lamp and the fullbright object are not there, nothing glowed there (1.15.105).
- `src/core.js`: `oarOvBuild` (a single `Points` object, fixed size on screen, round gradient, additive blending, no fog; one dot per light of `NOM.lights.json` in its colour and per `bright` object in white; position passed through the model's transformation like the `PointLight`s; tile of a dot: the smallest box that contains it), rebuilt when the file is read, when the overview is ready and on a change of region; `oarOvSync` (index of the dots whose overview cell is shown, called by `ovSync` when a tile is loaded and unloaded); Lights box and `@os` (`lightTick`, `oarStateApply`); `oarOverviewInfo()` for the tests. Nothing for a single GLB or without an overview; no new conversion (the light file is enough, `regions_a_refaire.py --lumieres --lancer` for a region without one).
- `tests/lumieres_tuiles.py`: section 5 (3 dots in their place, rotation 0 and 90°, hidden with the tile loaded, shown with the tile unloaded, Lights box, `@os` through the control desk with a real `presence_server.py`). Seen on screen here (software Chromium): against a clear sky the dots look white. Not tried: Windows, Edge, a real region from the shop.
- `MANUEL.md` / `MANUAL.md` § 5.26 and appendix, `HISTORIQUE.md` / `HISTORY.md`. After the patch: `python build.py`.

### 10/12/2026: 1.15.106 - documents: starting strength of the OAR's lights (`--oar-light`), the OAR's lights in tiles
- The documents did not yet describe batches 1.15.104 and 1.15.105 and said that objects did not glow in tiles.
- `MANUEL.md` / `MANUAL.md` § 5.26: title (up to 1.15.105), "Default values" goes back to the starting strength, new "Starting strength" bullet (`--oar-light`, `oarLight` key, viewer line, examples), "not in tiles" removed twice, new "Tiled region" bullet (objects found when their tile loads, overview without glow), tests `lumieres_page` and `lumieres_tuiles`; appendix (additions 1.15.104 and 1.15.105).
- `REFERENCE_JSON.md` § 11.3: `oarLight` key; § 11.13: glow in tiles too.
- `INDEX.md`, `HISTORIQUE.md` / `HISTORY.md` (1.15.104 to this batch).
- The patch takes the next version in `VERSION`. Checked: `verif_trad.py` on the six pairs and the CHANGELOGs, `renvois`, `readme_liens`.

### 10/12/2026: 1.15.105 - tiled region: glow of the objects that carry an OAR light, and fullbright objects
- Request from Klaatou: the same lights in tiled regions. Diagnosis (tried here on the same region, as a single GLB and as tiles, with and without `--rotate 90`): the OAR's `PointLight`s were already in the right place in tiles; only the glow of objects (1.15.88) and the fullbright objects without a light (1.15.100) were missing: `oarGlowBind` returned straight away in tiles (`TL.on`).
- `src/core.js`: `oarBindIn(scope, t)` (search by name and position within 1 cm, as before, in the model or in a tile's group); `oarTileBind` at each loaded tile, `oarTileDrop` when it is unloaded (its entries removed); `oarStateApply` applies the state of the Lights box and of `@os` straight away (also to the single model, as the glow of fullbright objects already did).
- Limit: the overview (distant tiles, global view with "overview only") no longer has named objects: nothing glows there; an object glows as soon as its tile is loaded.
- `tests/lumieres_tuiles.py` (new): two-tile region, lights in place, glow and fullbright in the loaded tile, Lights box, tile unloaded (entries removed) then loaded again (glow back), 90° rotation, page without errors. Not tried: Windows, Edge, a real region from the shop.
- **Still to update**: manual § 5.26 ("not in tiles" removed), `REFERENCE_JSON.md` § 11.13, history; after the patch: `python build.py`.

### 10/12/2026: 1.15.104 - `oarLight` key of `NOM.config.json` (`--oar-light`): starting strength of the OAR's lights
- Request from Klaatou: the creator sets the strength of the OAR's lights that the "OpenSim lights" slider in Settings (1.15.99) shows at the start.
- `src/gen_tpl.py`: `OAR_LIGHT` (1 by default), option `--oar-light K` (from 0 to 3, clamped), `oarLight` key of `NOM.config.json`, read back and kept by `--update` (same path as `ambient`).
- `src/template.html`: the slider starts from the key (`oarLight` × 100 %) instead of 100 %; "Default values" goes back to it; the visitor's choice, remembered per room, still wins. `src/core.js` is not touched (it already read `cfg.oarLight`, clamped from 0 to 3).
- `src/viewer_tpl.html`: line "OpenSim lights: starting strength (0 to 3)" (Walk section, under the base lighting), `--oar-light` command line, `OAR_LIGHT` constant of the exported `glb2html.py`, key kept in the exported config.
- `src/i18n/*.json`: `py.glb2html.oar_light_help` and `viewer.row.oarlight` in fr, en, it, de, es.
- `docs/samples/region.config.sample.json`: `oarLight` key (`samples` test).
- `tests/lumieres_page.py`: section 4 ter (key written and clamped, slider at 50 %, half intensity from the start, Default values, option in the help and in the viewer). Not tried: Windows, Edge, tiled region.
- **Still to update**: manual § 5.26 and § 6, `REFERENCE_JSON.md` § 11.3 (`oarLight` key), history; after the patch: `python build.py` (which also rebuilds `docs/REFERENCE_OPTIONS.md`).

### 10/12/2026: 1.15.103 - documents: strength of the OAR's lights, fullbright objects without a light, "Lights" box
- The documents did not yet describe batches 1.15.99 to 1.15.101 (code and CHANGELOG only) and quoted the "Spotlights" box of the Quality box, now "Lights".
- `MANUEL.md` / `MANUAL.md`: § 3.4 (`bright` key, file written without a light), § 5.20 ("OpenSim lights (N)" line: lights and fullbright objects), § 5.25 (Lights box), § 5.26 (title, "OpenSim lights" slider, fullbright objects that glow, Lights box and `@os`), § 7.45 (Lights box), appendix (additions 1.15.85 to 1.15.101).
- `REFERENCE_JSON.md` § 11.13: file also written for fullbright objects, `bright` key (example and table), `lights` may be empty.
- `CONVERTIR_OARS.md` / `CONVERT_OARS.md` § 9: minimum version of the light files 1.15.100; `tools/regions_a_refaire.py`: help text (1.15.100 instead of 1.15.94).
- `INDEX.md`, `HISTORIQUE.md` / `HISTORY.md` (1.15.99 to this batch); `CHANGELOG.md`: `glb2html_opts_SALON` in the 1.15.99 entry (the only `verif_trad` error on the CHANGELOG pair).
- The patch takes the next version in `VERSION`. Checked: `verif_trad.py` on the six pairs (0 errors), `renvois`, `readme_liens`, `regions_a_refaire`.

### 10/12/2026: 1.15.102 - readable option help: `REFERENCE_OPTIONS.md` and the graphical launcher (`%(default)s` replaced, yes / no option suffix removed)
- `docs/REFERENCE_OPTIONS.md` showed the raw help texts: `(default: %(default)s)` on 32 yes / no options (suffix added by `argparse.BooleanOptionalAction` depending on the Python version, absent from 3.11.18, 3.12 and 3.13 tried here, hence a file that differed with the Python version and `doc_options` failing from one machine to another) and `%(default)g` / `%(default)d` not replaced in 22 help texts.
- `gen_reference.py` and `tools/web3d_gui.py` (same defect in the launcher's help area): `aide_lisible` removes that suffix and then replaces the `%(...)` as `--help` does (argparse's formatter); in the reference, the Default column of a yes / no option gives the active form (for example `--walk`, `--no-night`).
- `tests/doc_options.py`: no raw `%(`, no suffix, `--walk` by default. `docs/REFERENCE_OPTIONS.md` is rebuilt by `python build.py`, identical whatever the Python version (tried here with 3.11 and 3.13, and with the suffix simulated; not tried: Windows).
- **Still to update**: nothing else; after the patch: `python build.py` (which rebuilds `docs/REFERENCE_OPTIONS.md`, to be committed).

### 10/12/2026: 1.15.101 - "Lights" checkbox (formerly "Spotlights") and `@os` switch: they also turn off fullbright objects
- Request from Klaatou: fullbright is mostly tied to lights; turning everything off must turn it off too; the Spotlights checkbox of the Quality box becomes "Lights".
- `src/core.js`: `oarBrightTick`: fullbright objects without light (1.15.100) turned off (original material, lit by the scene) when the checkbox is unchecked (`cfg.spots` false) or when `@os` is off, turned on otherwise; called with the lights (250 ms at most) and right when bound; `lightTick` also runs for a region that only has fullbright objects; `oarBrightCount()`.
- `src/template.html`: the Lights checkbox also appears for a region that only has fullbright objects; the "OpenSim lights (N)" line of the DJ window counts lights + fullbright objects and also appears without lights; a `light @os` scene is accepted in that case.
- `src/i18n/*.json`: `page.q.spots` (Lumières, Lights, Luci, Lichter, Luces) and its tooltip, in five languages. In light rendering the checkbox is unchecked by default: checking it brings back the lights and the fullbright.
- `tests/lumieres_page.py`: Lights checkbox and `@os` on the fullbright object (A and B), DJ line at 7, checkbox present on the region without lights. Not tried: Windows, Edge, rendering by eye.
- **Still to update**: manual (Spotlights checkbox now Lights, § 5.26 and § 5.20), `REFERENCE_JSON.md` § 11.13, histories; after the patch: `python build.py`.

### 10/12/2026: 1.15.100 - glow of fullbright objects without light (`bright` key of `NOM.lights.json`)
- Reported by Klaatou: the globe of the airport street lamps (fullbright in the OAR, no light) gets dark at night; `NOM.lights.json` listed only the prims that carry a light (`tools/oar2glb.py`, `lumieres_json`: `if not li: continue`).
- `tools/oar2glb.py`: `te_faces_lumineuses(..., fullbright_seul=True)` (fullbright faces only: a glow alone is still lit by the scene in OpenSim); `lumieres_json` writes the optional `bright` key (name, uuid, position in the GLB frame, faces) for visible prims without light that have fullbright faces; the file is also written for an OAR without lights that has such objects (`lights` empty); format 1 unchanged, file identical to before without fullbright objects; message `py.oar2glb.lum_eclat` (five languages) on conversion and with `--lights-only`.
- `src/core.js`: the page reads `bright` (4096 at most); the object is found as for the glow of lights (name + position within 1 cm, n-th face = n-th primitive); its faces are drawn without lighting: base colour as `emissive`, texture as `emissiveMap`, diffuse colour at 0 (same look by day and by night; neither `@os` nor the Spotlights checkbox touch them); not with tiles (like the glow of lights); `oarBrightInfo()` for the tests.
- `tools/regions_a_refaire.py`: `analyser_oar` also counts fullbright objects without light; `--lumieres` reports them and has them read again; **minimum version of the light files: 1.15.100** (the whole shop goes back to "A RESCANNER").
- Tests: `lumieres_oar` (`bright` key, glow alone, `--lights-only` without lights), `lumieres_page` (glowing object, invalid entries ignored, not affected by `@os`, file without lights), `regions_a_refaire` (minimum version). Not tried: Windows, Edge, real OAR (airport), rendering by eye, tiled region.
- **Still to update**: manual § 3.4 and § 5.26, `REFERENCE_JSON.md` § 11.13 (`bright` key), `CONVERT_OARS.md` § 9 (minimum version), histories; after the patch: `python build.py`, then `regions_a_refaire.py --lumieres --lancer` with the new `oar2glb.py` copied.

### 10/12/2026: 1.15.99 - "OpenSim lights" slider in Settings (strength of the OAR's lights)
- Request from Klaatou: adjust the strength of the OAR's lights (`NOM.lights.json`), first with a slider in Settings.
- `src/template.html`: line "OpenSim lights: N %" under the metal reflections, from 0 to 300 % in steps of 10, 100 % by default, tooltip; remembered per room with the other settings (`glb2html_opts_SALON`), back to 100 % with "Original values"; shown only when the region has OAR lights (visibility checked again each time Settings opens, as the file arrives after the page). The O key now also updates the "Spotlight bodies" checkbox (only the button did).
- `src/core.js`: `cfg.oarLight` (factor 0 to 3, 1 by default) multiplies the intensity of the OAR's PointLights; it is part of their signature, so it applies at the next pass (250 ms at most). The glow of the objects and the spotlights (`light` zones) do not change.
- `src/i18n/*.json`: `page.opt.oarlight` and `page.opt.oarlight.tip` in fr, en, it, de, es.
- `tests/lumieres_page.py`: section 4 bis (100 % by default, 50 % halves, 0 % turns off without touching the glow, kept after reload, back to 100 %); line hidden on a region without lights.
- Not tried: Windows, Edge, tiled region, rendering by eye.
- **Still to update**: manual § 5.26 (slider), `config.json` key (next batch), histories; after the patch: `python build.py`.

### 10/12/2026: 1.15.98 - documents: the OAR's lights in the page, night, `--lights-only`, `regions_a_refaire.py --lumieres`, characters not allowed in XML
- The documents still said that the page did not read `NOM.lights.json` (lots 1.15.85 to 1.15.94 had changed only the code and the CHANGELOGs).
- `MANUEL.md` / `MANUAL.md`: § 3.1 and 3.2 (`--lights-only`, `--output`), § 3.4 (the page turns the lights on, `faces` key, `--lights-only`, characters not allowed in XML), § 3.5 (log line of 1.15.94), § 5.20 (lines "OpenSim lights" and "Night for everyone" of the DJ window; control desk `light @os`, `night on|off`), § 5.25 (limits), new § 5.26 (the OAR's lights in the page: four nearest, intensity, glow, switch, editing by hand) and § 5.27 (night: visitor box, `--night`, night imposed by the creator or the DJ).
- `REFERENCE_JSON.md`: table of files (`NOM.lights.json` read by the page), key `night` of `NOM.config.json`, scene commands `light @os` and `night`, § 11.13 (read by the page, `--lights-only`, editing by hand, key `faces`).
- `CONVERTIR_OARS.md` / `CONVERT_OARS.md` § 9: `--lumieres` (subfolders, optional site, minimum version 1.15.94, `--lights-only` command, `--lancer`, two OARs with the same name, ILLISIBLE, fewer lights in the file than in the report).
- `INDEX.md` (two entries), `HISTORIQUE.md` / `HISTORY.md` (1.15.97 and this lot); `tools/regions_a_refaire.py`: help text and comment (minimum version `VERSION_MIN_LUM`, 1.15.94, instead of 1.15.90).
- The patch takes the next version from `VERSION`. Checked: `verif_trad.py` on the five pairs (0 error, as before), `renvois`, `readme_liens`, `doc_options`, `regions_a_refaire`.

### 10/12/2026: 1.15.97 - two fragile tests made reliable: `v34` (triple-click in the help), `zone_light` (sweep)
- Observed (full run of `tests/tout.py` on main 1.15.93): `v34` and `zone_light` failed; the page itself is right in both cases.
- `tests/v34.py`: the triple-click was made in the middle of the first block of the help. The help is limited in height and scrolls; since 1.15.92 that block is taller (503 to 537 px with the test window), and its middle fell below the visible part (y = 315 for a bottom at 313): the click went to the canvas (`elementFromPoint`). The click is now made 10 px below the top of the block. The old test fails on main 1.15.92 and later and passes on 1.15.91, tried.
- `tests/zone_light.py`: the moving target point of the sweep was read twice, 900 ms apart, and had to move by more than one unit; a turn at the end of the path between the two readings can bring it back almost to the same place (8.04 then 8.23). Three readings now (0, 450, 900 ms) and more than one unit between two of them: in 900 ms there is at most one turn, the half period being 2.5 s.
- The patch takes the next version from `VERSION` (another lot can be committed before it).
- Tests: `v34`, `zone_light`. Not tried: Windows.

### 10/12/2026: 1.15.96 - documents: "Visitors" window, face-to-face arrival, history 1.15.84 to 1.15.96
- `docs/fr/MANUEL.md` and `docs/en/MANUAL.md`: new § 7.71 ("Visitors" window: opening from the number of visitors, list, Locate, Join, Message, overview distance from the view centre, tiled regions, what is tried); § 7.20 (since 1.15.93: spot nearest the point 1.5 m in front of the occupant, face to face; an oriented link keeps its orientation); § 7.25 (Message button of the "Visitors" window); annex § 13 (additions 1.15.92 to 1.15.95).
- `docs/fr/INDEX.md` and `docs/en/INDEX.md`: "locate another visitor, join him" row. `docs/fr/VUE_ENSEMBLE.md` and `docs/en/OVERVIEW.md`: "Visitors" item. `README.fr.md` and `README.md`: "Presence and chat" features.
- `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md`: rows 1.15.84 to 1.15.96 (they stopped at 1.15.83).
- No code; the page texts are already translated into fr, en, it, de, es (1.15.92).

### 10/12/2026: 1.15.95 - "Visitors" window in overview: distance from the view center, marker column visible from afar
- Remarks after trying Join in a tiled region: locating visitors on a large region in overview.
- `src/core.js`: in overview, `peerList` and the marker label (`markTick`) measure distance and height difference from the view center (`controls.target`) instead of the camera, which sits at framing distance (on a tiled region, a visitor almost at the center showed "984 m (243 m lower)", a figure that followed the zoom); the arrow is still relative to the camera's view. Walking is unchanged.
- `src/core.js`: the marker column widens twice as fast with distance (width × distance / 12 instead of / 25: 2 pixels at 1 km before) and also grows taller beyond 100 m (a fixed 60 m before: at 1 km it stayed entirely hidden behind the label).
- Tests: `tests/rejoindre.py` (31 checks, + overview distance from the view center); `tests/rejoindre_tuiles.py` (new, 10 checks: 16-tile region, visitor 500 m away on an unloaded tile, Join waits for the tile then arrives on the ground, in front of him, facing him; Locate and distance in overview). Both distance checks fail on 1.15.94. Checked on a screenshot: the column rises above the label at about 1 km. Not tested here: Windows, Edge.

### 10/12/2026: 1.15.94 - OAR objects with characters not allowed in XML (`&#x1;`) are read again instead of skipped
- Observed (OARs of the shop, `regions_a_refaire.py --lumieres --lancer`): 416 objects skipped with "unreadable (reference to invalid character number)", more than 130 in `4-freedom` alone. OpenSim writes control characters (often in a script text or a description) as `&#x1;` and reads them back without checking; the XML reader of Python refuses the whole file. Their lights were missing from `NOM.lights.json`, and the corrections made to them during the conversion (sculpts, PBR) were not applied.
- `tools/oar2glb.py`: `xml_caracteres_valides` removes, before reading, the characters not allowed in XML 1.0 (controls other than tab, LF, CR; surrogates; FFFE, FFFF), as a reference or as a raw byte; the other references are kept. Used by `parse_object`; `oar_scan` gives one line with the number of objects cleaned (`py.oar2glb.car_xml_retires`, five languages; it, de, es written by me).
- `tools/regions_a_refaire.py`: same cleaning in `analyser_oar` (lights counted); `VERSION_MIN_LUM` = 1.15.94: the lights files written before are marked "A RESCANNER".
- `tools/iar2oar.py`: same cleaning when reading the objects and the inventory items of the IAR (`sans_car_invalides`; the tool imports nothing from `oar2glb.py`).
- Not changed: the GLB itself is made by convoar, which reads the OAR with the code of OpenSim; whether those objects were missing from the GLB too is not checked here.
- Tests: `tests/lumieres_oar.py` (object with `&#x1;`, object with a raw byte 0x02: read, lights found, one message; the old code skips them, tried; characters kept and removed; `regions_a_refaire` counts the light); `tests/regions_a_refaire.py` (minimum version 1.15.94). Run again: `iar2oar`, `oar2glb`, `i18n`, `dist_a_jour`. Not tried: Windows, the OARs of the shop.

### 10/12/2026: 1.15.93 - arrival on an occupied spot: in front of the occupant (Join, region arrival, links)
- Report (1.15.92): after Join, he was looking at the back of the joined visitor; question: is the arrival in a region also face to face?
- Cause: `dodgeSpot` (`src/core.js`), used by every arrival on an occupied spot (`walkStart`: arrival in the region; `teleportTo`: links, portals, Go to, Join), picks in the ring of free spots around the occupant the one nearest the requested point; that point is less than a meter from the occupant (often on him), so every spot of a ring is at about the same distance and the first one (east of the occupant) won, whatever his facing.
- Fix: `dodgeSpot` takes the free spot nearest the point 1.5 m **in front of** the occupant (his `tyaw`), with the same checks (ground, walls, other visitors). Join and region arrival: the newcomer faces him (`dodgeNow`, unchanged), face to face. Link or portal with an imposed orientation: arrival in front of the occupant, but the link's orientation is kept (tried letting it give way to face to face: `tests/zone_video_dj.py` fails, the second visitor no longer sees the screens; dropped).
- Test: `tests/rejoindre.py` (30 checks): arrival in front of Tom, in front of him again after he turned around, region arrival in front of Ugo standing at the arrival point, oriented link to Ugo's spot; these checks fail on 1.15.92. Teleporting tests: only `conduire_objet`, `prendre_objet` and `v37` ("after a key: everything stays visible") fail here, as on 1.15.92.

### 10/12/2026: 1.15.92 - "Visitors" window: locate and join another visitor
- Request: join another visitor without asking for his position, with a visitor list and a marker on the chosen one.
- `src/template.html`: the number of visitors (`#presenceStatus`, class `whoLink`) becomes clickable when presence is online; it opens and closes the "Visitors in the region" window (`#whoWin`, movable, can be minimized). One row per walking visitor (spectators have no position), nearest first: square in his avatar color, name ("(ignored)" if ignored), direction arrow relative to the view (8 directions), horizontal distance, height difference from 3 m; buttons **Locate** (pressed while the marker is on this visitor; clicking again removes it; one marker at a time), **Join**, **Message** (private message, only if the server accepts DMs and the visitor is not ignored; `WHO_DM` links the window to the chat block). The list is read again every second **and only while the window is open**; rows are kept from one pass to the next and reordered only when the order changes (a click is never lost); buttons lose focus after a click (movement keys go back to the scene). Help: "click the number of visitors" line in both lists (walk and overview). No key: every letter is already taken.
- `src/core.js`: `peerList()` (visible visitors: distance and direction from the avatar while walking, from the camera in overview), `markPeer(id | null)`, `joinPeer(id)`, `marked`, `onMarkEnd`. **Marker**: 60 m vertical column in the visitor's color, downward chevron above his diamond (black outline), "name · distance" label; layer 1 (`overTop`) without depth test: seen through walls; roughly constant on-screen size beyond 9 m; follows the visitor's color if he changes it; hidden while the visitor is not walking. It is removed on arrival near the visitor (under 4 m after having been over 6 m away, or after Join), when the visitor leaves (`removePeer`; message "X has left the region.") or on disconnection (`clearPeers`). **Join** goes through `goTo`: while walking, the existing teleport (`teleportTo`, waits for the tile, free spot 1.5, 2 or 3 m around the visitor and arrival facing him through `dodgeSpot`); flying visitor: arrival on the ground below him; in overview: the camera centers on him without entering the walk.
- `src/i18n/*.json`: 15 texts (`page.who.*`, `page.help.who`) in fr, en, it, de, es (it, de, es written by me, not reviewed by a native speaker).
- `presence_server.py` unchanged (the page already knows the visitors' positions). Joining a visitor in another region is not planned.
- Test: `tests/rejoindre.py` (new, 24 checks: list, order, arrows and distances, single marker, Join on the ground and in flight, overview, Message, departure of the marked visitor, reading only while the window is open). Not tested here: Windows, Edge, touch screen.

### 10/12/2026: 1.15.91 - `regions_a_refaire.py`: a damaged OAR (invalid gzip stream) is marked ILLISIBLE instead of stopping the tool
- Observed (OARs of the shop, `--lumieres --lancer`): stop on `zlib.error: Error -3 while decompressing data: invalid stored block lengths`, while reading the OAR after `4-freedom.oar`. Invalid compressed data raises neither `TarError` nor `OSError` but `zlib.error`, which the three reading loops did not catch.
- `tools/regions_a_refaire.py`: `ERR_ARCHIVE` (`tarfile.TarError`, `OSError`, `EOFError`, `zlib.error`) in the three loops (with a site, OARs alone, `--lumieres`): the OAR is marked ILLISIBLE with the error message, the list goes on.
- Test `tests/regions_a_refaire.py`: OAR built with an invalid gzip stream (`zlib.error`): ILLISIBLE with `--lumieres`, no stop without an option; the old code stops (tried). Not tried: Windows.

### 10/12/2026: 1.15.90 - `oar2glb.py --lights-only` (reads only the lights again, without convoar); `regions_a_refaire.py --lumieres` reads a whole tree again
- Request: get the luminous faces (1.15.88) of regions already converted without converting everything again, and for a whole tree of OARs.
- `tools/oar2glb.py`: option `--lights-only`: reads the OAR again (`oar_scan`, a few seconds, without convoar; the GLB is not touched) and rewrites `NOM.lights.json` next to the OAR, or into the `--output` file (folders created); same content as the full conversion (positions read in the OAR); no light: the old file is removed; refused with `--tex-only`, `--terrain-only` or `--diag`. Message `py.oar2glb.lum_ecrites`: "the page does not use them yet" removed (it has used them since 1.15.85). Texts `py.oar2glb.help.lights_only`, `py.oar2glb.lum_aucune`, `py.oar2glb.erreur_lights_only_seul`, help of `--output` (five languages; it, de, es written by me).
- `tools/regions_a_refaire.py --lumieres`: OARs of the folder AND of its subfolders (`oars_arbo`, `X-GLTF` folders skipped), site optional; for each OAR that has lights, `X.lights.json` is "up to date" if it was written by oar2glb 1.15.90 or more recent (`generator` field, `lumieres_a_jour`), otherwise "A RESCANNER"; looked for next to the OAR without a site, in `site\NOM\NOM.lights.json` with a site (region missing from the site: nothing to do); ends with one PowerShell line (one `oar2glb.py --lights-only --output` command per OAR, separated by `;`); `--lancer` runs it itself, summary and code 1 on failure. `outils_prets`: minimum version as a parameter, convoar not required for the lights. Report of the OARs alone: "lumieres (voir --lumieres)".
- Try on the airport region: `--lights-only` in a few seconds, file identical to the one of the conversion of 09/12/2026 apart from the `faces` key.
- Tests: `tests/lumieres_oar.py` (`--lights-only`: same file as the conversion, convoar missing, GLB intact, `--output`, OAR without light, refused with `--diag`); `tests/regions_a_refaire.py` (oar2glb too old, subfolder, file from before 1.15.90 to rescan, up to date, command line, `--lancer`, site). Run again: `oar2glb`, `oars2site`, `doc_options`, `i18n`, `dist_a_jour`. Not tried: Windows, PowerShell (the command line).

### 10/12/2026: 1.15.89 - tests: Chromium really in software rendering (`--use-angle=swiftshader`), lost WebGL context reported by `fusion`
- Observed on Windows: `fusion` failed at every run, on `main` too (1.15.87): the page without merging drew nothing (5 calls counted, none drawn, empty image). Cause: lost WebGL context; three.js then leaves `render()` before any drawing and before resetting the counter (`WebGLRenderer.js:1146` and `1207`). The old option `--use-gl=swiftshader` is ignored by recent Chromium on Windows: rendering goes to the real graphics card (busy with a local LLM). Proof: the same test, run with `--use-gl=angle --use-angle=swiftshader` (option of the recent tests, `lumieres_page`, `nuit`), passes there.
- The 62 tests that launched Chromium with `--use-gl=swiftshader` switch to `--use-gl=angle`, `--use-angle=swiftshader` (no other change). `tests/fusion.py` first checks that the WebGL context of both pages is active (`isContextLost`) and says so plainly otherwise. No code of the page nor `dist\` changes.
- Tried here: full suite (187 tests) with the new options; detection checked both ways (`WEBGL_lose_context`: false then true). Not tried: Windows for the 61 other tests.

### 10/12/2026: 1.15.88 - OAR lights: the luminous face of the object carrying the light glows while it is on
- Observed (airport region, at night): the ground is lit, but the luminous block under the sign does not change between on and off; then: on a block, only one face should glow. In OpenSim, that is fullbright or glow, set face by face, often switched by a script with the light.
- `tools/oar2glb.py`: `te_faces_lumineuses` reads in the TextureEntry the faces (0 to 8) marked fullbright (bit `0x20` of the material byte) or glow (non-zero byte); `X.lights.json` gets the key `faces` (list, empty if none; missing if the TextureEntry cannot be read); format still `version` 1. Airport region: sign `[5, 6, 7, 8]` (face 5 = underside of a block), cylindrical ceiling lights all faces, "roof lamp" none.
- `src/core.js`: `oarGlowBind` finds the source object of each light: convoar does not keep the UUID in the GLB (0 node out of 1329 in `airport.glb`), hence the original node name (`userData.name`) AND the position in the raw GLB frame, within 1 cm (`OAR_GLOW_TOL`); on the airport region, the 8 lights found within 1 mm at most, the next node at least 4.7 cm away. Faces that glow: those of `faces` (face n = n-th primitive of the node in the GLB: checked on the sign, primitive 0 top, 5 underside); file without `faces` (earlier conversions): the only face turned downwards (normals averaged through the indices: convoar makes the primitives share one vertex buffer), or the whole object if it has a single face; never the child prims of a linkset. Material cloned (a shared material would make other objects glow); faces excluded from merging (`mergeBuild`), merge redone if the file arrives after it. `oarGlowTick` (in `oarTick`): emissive = colour of the light, intensity = `intensity`, while it is on; original state given back by `@os` off or the "Spotlights" box. Tiled region: nothing. API `oarGlowCount`, `oarGlowInfo` (tests).
- Try on the airport region (Chromium SwiftShader): old `airport.lights.json`: one face per object (8), the underside of the sign; with `faces`: 17 faces, underside of the sign only, nothing on "roof lamp"; still separate after "Merge elements"; underside of the sign white when on, grey when off.
- Tests: `tests/lumieres_page.py` (source objects with the same name and position: one face, two faces with `faces` [0, 7] (7 ignored), two faces without `faces` (the underside); counterweights keeping the recentring; the floor with the same material at the start does not glow; switching off by `spots` and by `@os` with two visitors); `tests/lumieres_oar.py` (TextureEntry of the real sign, glow on a single face, incomplete or unreadable TextureEntry, then no `faces` key). Run again: `fusion`, `nuit`, `zone_light`. Not tried: Windows, Edge, real graphics card, full conversion by convoar (only the reading of the OAR changes).

### 10/12/2026: 1.15.87 - night: Night box, night by default (`--night`), night imposed on everyone by the creator or the DJ
- Request: see a region at night (the spotlights and the OAR lights stand out), and be able to impose it on everyone for a while.
- `src/core.js`: `ambientApply` multiplies the base lighting by `NIGHT_K` (0.15) and turns the sky, the fog and the hemisphere light to `NIGHT_SKY` (`0b1430`) when `cfg.night` is true or `@jour` is off (`LIGHT.off`); `setCfg` (`night`, `skyColor`), `lightMsg`, `lightWelcome` and `lightReset` call it.
- Imposed night: reserved identifier `@jour` in the `light` message (off = night for everyone, on = day given back to each visitor's choice), same authorisation as the spotlights (room key or DJ); `presence_server.py` unchanged, an arriving visitor gets the state in the welcome.
- `src/template.html`: "Night" box in Settings (`visNight`), choice kept per region (`glb2html_night_` + room); without a choice: the creator's default (`C.night`); imposed night: box checked and greyed out, a message at each change. DJ and Voice windows: line "Night for everyone: no / imposed" with "Impose night" / "Give back the day" (`lightZones` adds `@jour` only where the DJ window already exists: spotlights, OAR lights, DJ or radio zones; elsewhere, no extra Voice button and `--no-voice` respected: the control desk `night on|off` works everywhere). Scenes: `night on|off` (or `nuit`).
- Generator: `--night` / `--no-night` (`NIGHT`, `build_cfg`, `MAJ_KEYS`, reading of `config.json`); viewer: "Night by default" row, `liveConfig`, command line and export of `glb2html.py` (`NIGHT`). `tools/regie.py`: `night on|off` (sends `light @jour off|on`), help line.
- Texts `page.opt.night`, `page.opt.night.imposed`, `page.night.on`, `page.night.off`, `page.vc.night`, `page.vc.night.impose`, `page.vc.night.free`, `page.vc.night.st.on`, `page.vc.night.st.off`, `py.glb2html.night`, `viewer.row.night` (five languages; it, de, es written by me).
- `night` added to the model `docs/samples/region.config.sample.json` and to the `config.json` of the three packages (`samples`: exactly the keys written by `glb2html.py`). Full suite (187 tests) run on the first version of the batch: `voix_cle_http` and `voix_page` red (Voice button shown everywhere), hence the restriction above; `conduire_objet` red once, green when run again alone.
- Test `tests/nuit.py` (new: day without a choice, Night box (sky, ambient 0.18, darker image 115 against 203), choice kept on reload, `--night` in shell and standalone page, page without presence and page with presence without a DJ zone: no Voice button, the control desk still imposes night there, night imposed on a visitor who chose day (box greyed out, message), arrival of a third, day given back, scenes, control desk). Not tried: Windows, Edge, real graphics card.

### 10/12/2026: 1.15.86 - OAR lights: OpenSim decay (`falloff`)
- Observed on Windows (street lamp): the top of the pole, a few centimetres from the lamp, gets lit, not the ground. Cause: fixed decay 2 (1/d²) of 1.15.85, whereas OpenSim decreases more gently over the whole radius.
- `src/core.js` (`oarLightsSet`, `oarTick`): decay of each `PointLight` = `falloff` of the file (clamped to 0..2; missing: 2); intensity = `intensity` x `LIGHT_K` x 3^(`falloff` - 2) (`OAR_REF` = 3 m, height of a street lamp): same illumination as before at 3 m, less overexposure near the lamp, wider pool for a low `falloff` (**estimate**, to be judged by eye). `oarLightInfo` also gives `decay`.
- Measurement in Chromium SwiftShader (top view, lamp at 3 m, `ambient` 1, luminance of the ground under the lamp then at 4 steps of 60 pixels): `falloff` 2: 205, 179, 161, 141, 129; `falloff` 0.75: 205, 186, 177, 161, 147; `falloff` 0: 206, 191, 190, 178, 165; off: 130, 110, 114, 115, 115. Without the intensity correction, `falloff` 0.75 saturated (252 to 208).
- Test `tests/lumieres_page.py`: `falloff` missing (decay 2, unchanged intensity) and `falloff` 0.75 (decay and intensity). `zone_light` run again. Not tried: Windows, Edge, real graphics card.

### 09/12/2026: 1.15.85 - OAR lights in the page (`NOM.lights.json`), one `@os` switch for the creator and the DJ
- Request: the page reads the lights written by `oar2glb.py` (1.15.81) without a new conversion, and the creator can turn them all on and off at once ("OS group").
- Shell (`gen_tpl.py`): looks for `NOM.lights.json` next to `NOM.glb` (`cfg.lightsUrl`); missing: nothing changes. Standalone page of `glb2html.py` and viewer: no OAR lights in this batch.
- `src/core.js`: `oarLightsSet` reads format `version` 1 (1024 entries at most; without `position` or with a zero `intensity`: ignored; `color` and `intensity` clamped to 0..1, `radius` to 0.1..20); 4 separate `PointLight` (fixed number, created when the file is read: a single recompilation of the materials), reassigned every 250 ms to the lights nearest the visitor, together with the spotlights (`oarTick` called by `lightTick`); position = point of the file (raw GLB frame) passed through the model's matrix (`rotate` rotation, page recentring, tiles root); intensity = `intensity` x `LIGHT_K` (60, like the spotlights; **estimate**, to be judged by eye), range = `radius`, decay 2; an OpenSim projector (`projector`) is treated as a point light. `cfg.spots === false` ("Spotlights" box, light rendering) turns them off too. API: `oarLights`, `oarLightCount`, `oarLightInfo` (state of the `PointLight`, for the tests).
- Switch: reserved identifier `@os` in `LIGHT.off`, same `light` message as the spotlights (room key or DJ); `presence_server.py` unchanged (it keeps the names without checking them): nothing to redeploy on the VM. An arriving visitor gets the state in the welcome.
- `src/template.html`: DJ and Voice windows: one line "OpenSim lights (N): on / off" with a button (`lightZones` adds a dummy zone `@os` after the spotlights); the "Spotlights" box also appears for a region that only has OAR lights; DJ scenes: `light @os on|off` (group name `os` reserved; without OAR lights: scene in error "group"). Texts `page.vc.light.os`, `page.vc.light.os.on`, `page.vc.light.os.off`, and `page.q.spots.tip` (five languages; it, de, es written by me).
- `tools/regie.py`: `light @os on|off` without `--zones` (`cibles`); help line.
- Test `tests/lumieres_page.py` (new: ignored entries, 4 nearest, recentring of a GLB with an offset node, `rotate` 90, colour, intensity and range, visitor moving, floor brighter seen from above (171 against 134 in Chromium SwiftShader, `ambient` 1), region without the file, `spots`, DJ window with two visitors, arrival of a third, scenes, control desk). A region without `NOM.lights.json` gives a 404 in the browser console (optional file, like `NOM.about.txt`): added to the expected 404s of `tests/compress.py` and `tests/v31.py`. Full suite (186 tests): all green, `v37` (blinking) green once run again alone. Family run again: `zone_light`, `projecteurs_groupe`, `scenes_dj`, `regie_commandes`, `samples`, `zones_unifiees`, `zone_model`, `i18n`, `modulaire`, `lumieres_oar`. Not tried: Windows, Edge, real graphics card, tiled region, real OAR.
- Test made reliable after the first run on Windows (10/12/2026): the test read the lights right after placing the visitor, before their reassignment (every 250 ms): they were still chosen from the previous camera; it now waits until each expected light has its `PointLight`. The server ignores a second `light` message from the same visitor within 0.2 s: 0.4 s pause before each command of the creator.

### 09/12/2026: 1.15.84 - `glb-stats.py --metal`: which materials the page counts for metallic reflections
- Request: the page offers reflections for N materials without saying which. Measured on PalmIsland converted again: 27 materials out of 210, with factor 0.25 (17), 0.5 (6) and 0.75 (4); it is OpenSim's **shininess** (Low, Medium, High) that convoar converts into a metallic factor (shininess / 256, `GltfClassesBespoke.cs`).
- `tools/glb-stats.py`: option `--metal` (only this list is given); `section_metal`: materials with a metallic factor above 0.05 (the page's `METAL_MIN` threshold; missing factor = 1, glTF rule), sorted by decreasing value; for each: value, likely origin (OpenSim shininess Low / Medium / High, or other value: PBR or GLB from another source), image of the base texture, number of objects, then up to 8 objects (node name, OpenSim X, Y, Z position) and "and N more". Reads only the GLB's JSON header. Texts `py.stats.help.metal`, `py.stats.metal_*` (five languages).
- `docs/*/MANUAL.md` § 7.65: "Which ones?". `docs/REFERENCE_OPTIONS.md` changes at build (new option).
- Test `tests/glb_stats_metal.py` (new: threshold, missing factor, origins, image, position of a child, limit of 8, sorting, GLB without metal, French and English; fails on the previous code). Tried on PalmIsland: objects "Bar Neon", "Bubble Lamps" around (147, 125, 24). Not tried: Windows, a tiled GLB.

### 09/12/2026: 1.15.83 - documents: sculpts, lights, `NOM.lights.json`, `regions_a_refaire.py`
- `docs/*/MANUAL.md` § 3.4: sculpted prims (fix in the frame of the texture, marker `sculptUV`, copied by `glb2tiles.py`) and lights (`NOM.lights.json`); § 3.5: `[sculpts]` and `[lights]` log lines; § 3.6: the lights list of `--diag`.
- `docs/*/REFERENCE_JSON.md`: `NOM.lights.json` in the files table; § 11.7: keys `sculptUV` and `sculptV` of `X.tiles.json`; new § 11.13: format of `NOM.lights.json` (example, key table, origin in the OAR). No sample file in `docs/samples/`: it will come with the page lot that reads this file.
- `docs/*/CONVERT_OARS.md`: convoar beside `oar2glb.py` (§ 1) and `oars2site.py` stopping without convoar (1.15.82); "all regions fail straight away" (§ 6); `NOM.lights.json` in the site (§ 3); new § 9: `regions_a_refaire.py` (OAR folder only, with the site, `--outils`, `--avant`, `--lumieres`, `--lancer`, safeguards).
- `docs/*/HISTORY.md`: lots 1.15.75 to 1.15.83.
- Checks: `verif_trad.py` on the four pairs (no error), `tests/readme_liens.py`.

### 09/12/2026: 1.15.82 - convoar safeguards; `regions_a_refaire.py --lancer`
- Reported: `oars2site.py` run with a tools folder without `convoar\` failed on each OAR one after another (161 failures announced); the very long command given by `regions_a_refaire.py` also lost its closing quote when copied and pasted.
- `tools/oar2glb.py`: option `--check-convoar`: shows the `convoar.exe` that would be used (`--convoar`, `CONVOAR` variable, PATH, `convoar` folder next to the script) and exits with 0 if it exists, 1 otherwise; nothing is converted and no log is written (a conversion running in the same folder keeps its own). Texts `py.oar2glb.help.check_convoar`, `py.oar2glb.convoar_trouve_0` (five languages).
- `tools/oars2site.py`: except with `--reuse-glb`, asks `oar2glb.py` (1.15.82 or newer, with the `--oar2glb-arg`) for `--check-convoar` before the first OAR; convoar not found: stop, no region converted, no site created (`py.oars2site.erreur_convoar`, five languages).
- `tools/regions_a_refaire.py`: `outils_prets`: no command if the script is missing, if `oar2glb.py` of the tools folder is older than 1.15.82 (it would flip sculpts wrongly and write no lights) or if it cannot find convoar. New option `--lancer`: after the report, runs `oars2site.py` itself (with the site) or `oar2glb.py` OAR by OAR (without a site), with a summary; no more line to copy. Backslashes in the script's documentation doubled (`invalid escape sequence` warning of Python 3.12 and later).
- Tests: `tests/regions_a_refaire.py` (fake tools: version too old, convoar missing, `--lancer` with and without a site, failure counted); `tests/oars2site.py` (stop before the first OAR, `--check-convoar` without a log); fail on the previous code. Not tried: Windows.

### 09/12/2026: 1.15.81 - `oar2glb.py` writes the OAR's lights to `X.lights.json`; `oars2site.py` carries it into the site
- Goal: convert the OARs only once; the page will read this file in later lots, without a new conversion (frozen format, `version` 1).
- `tools/oar2glb.py`: `lumieres_json`; after the GLB is written, `X.lights.json` next to it (same name as the OAR), only if the OAR has lights; an old `X.lights.json` is removed at the start of each conversion. Content: `version`, `generator`, `frame` (`gltf`: the GLB frame, OpenSim X, Z, -Y, in metres), `lights`: for each prim giving light, `name`, `uuid`, `position`, `color` (0 to 1), `intensity`, `radius`, `falloff`, `cutoff`, `invisible`, and for a projector `projector`: `fov` (radians), `focus`, `ambiance`, `texture` (UUID), `direction` (prim -Z axis; real beam direction to be checked on a real OAR). Objects outside the region ignored (same rule as `drop_far`, on the root). `axe_projecteur` is also used by `--diag`. Message `py.oar2glb.lum_ecrites` (five languages).
- `tools/oars2site.py`: the file follows the GLB into the work folder (also with `--reuse-glb`), then is copied as `site\NOM\NOM.lights.json` (single GLB or tiles); a region converted again without lights loses the old file.
- Tests: `tests/lumieres_oar.py` (content, frame, projector, invisible prim, outside the region, full conversion with a fake convoar, removal on a new conversion); `tests/oars2site.py` (file in the site, not next to the OAR, single GLB and tiles, removed when the OAR has no more lights); fail on the previous code. Tried on the PalmIsland OAR (convoar under Mono): 12 lights written. Not tried: Windows. Documents behind: `docs/*/CONVERTIR_OARS.md` and the manual do not mention `X.lights.json` yet.

### 09/12/2026: 1.15.80 - `regions_a_refaire.py`: commands with the tools folder (`--outils`)
- Report on OARs only: it ends with a PowerShell line that runs `oar2glb.py` on each OAR to convert again (`foreach ($o in @(...)) { python "...\oar2glb.py" $o --nopause }`); each GLB is written next to its OAR.
- New option `--outils DOSSIER`: folder of `oar2glb.py` (with `convoar\` next to it) and of `oars2site.py`, given as a full path in the commands; by default `dist\` of the repository when the tool runs from `tools\`, otherwise the tool's own folder (so it can be copied next to the tools). Script missing from the folder: the command is not given and the report says so. No installation path is written in the code.
- With the site folder, the `oars2site.py` command also uses this folder (full paths) instead of `.\oars2site.py` to run from the tools folder.
- Paths in double quotes, `` ` `` and `$` neutralised for PowerShell.
- Test `tests/regions_a_refaire.py` (default command with `dist\`, `--outils` without then with `oar2glb.py`, folder containing `$`, `oars2site.py` command with a site; fails on the previous code). Not tried: Windows, PowerShell (the line was not run here).

### 09/12/2026: 1.15.79 - `regions_a_refaire.py` with the OAR folder only: report without GLB or site
- Run with a single argument (the OAR folder), the tool looks at no GLB and no site: one line per OAR with the number of sculpts, of which those with a rotated texture (face 0 rotation that is not a multiple of 180°: those 1.15.15 flipped on the wrong axis; an unreadable `TextureEntry` counts as rotated), the number of lights, of which projectors; state "A RECONVERTIR" (sculpts), "lumieres a reprendre plus tard" (lights only), "rien" or "ILLISIBLE"; summary, list of regions to convert again, no command. The tool does not know whether a region was already converted again: each OAR concerned stays listed.
- `analyser_oar` replaces `compter_lumieres` (one pass over the archive, same sculpt criterion as `a_des_sculpts`, rotation read by `oar2glb.te_uv_face0`); with the site folder, nothing changes.
- Correction of the 1.15.77 entry: PalmIsland has 44 sculpts with a texture rotated by 90° or 270°, not 45 (39 at 90°, 5 at 270°; counted again on its OAR).
- Test `tests/regions_a_refaire.py` (report on OARs only: sculpts rotated by 90° and 270° counted, not those at 0° or 180°, lights only, empty OAR, unreadable OAR, summary without command; fails on the previous code). Tried on the PalmIsland OAR: 147 sculpts, 44 with a rotated texture, 12 lights. Not tried: Windows, a folder of many OARs.

### 09/12/2026: 1.15.78 - the sculpt marker follows the tiled region; `regions_a_refaire.py` reads it everywhere
- Known defect since 1.15.15: `glb2tiles.py` did not copy `asset.extras` from the source GLB; the overview of a tiled region therefore never had the sculpt marker, and `regions_a_refaire.py` listed it as "A REFAIRE" even after a new conversion. A region without tiles (`NOM.glb` in the site) was only judged by its date.
- `tools/glb2tiles.py`: `MARQUES_SOURCE` (`sculptV`, `sculptUV`); the markers present in `asset.extras` of the source GLB are copied into `X.tiles.json` (top level, like `waterHeight`), into `asset.extras` of each tile and of the overview. The other `asset` extras are not copied. `X.tiles.json` is not compressed by `--compress`: the marker is safe there (gltfpack may rewrite `asset`, not checked).
- `tools/regions_a_refaire.py`: `region_corrigee`; the first file present decides: `NOM.tiles.json`, then `NOM.overview.glb`, then `NOM.glb`; none readable: the date of `NOM.config.json`, as before.
- Tests: `tests/glb2tiles.py` (marker copied everywhere, nothing without marker, water level still taken); `tests/regions_a_refaire.py` (`X.tiles.json` with and without marker, region without tiles with `sculptUV` and with `sculptV` alone); fail on the previous code. Tried on PalmIsland converted again (1.15.77) then tiled: `PalmIsland.tiles.json` carries `sculptUV`, the region is "ok (corrige, marque)". Not tried: Windows, `--compress`.

### 09/12/2026: 1.15.77 - sculpts: flip in the frame of the texture (palm leaves with a rotated texture upright again)
- Reported on PalmIsland after 1.15.15: palms upright except one clump in the west of the island. Measured here on its OAR (convoar 2.0.6 under Mono, renders before / after): the groups "palm 116" and "Primitive" have leaves whose texture is rotated by 90°; convoar gave them upright, 1.15.15 flipped them.
- Cause: convoar applies the face's texture transformation (repeats, offset, rotation: `PrimToMesh.cs`, `TransformTexCoords` of libopenmetaverse) to the UVs; its error is on `v` **before** that transformation. Flipping `v` afterwards is only right for a texture that is not rotated (and up to an offset); with a 90° or 270° rotation, `u` must be flipped. PalmIsland: 44 sculpts rotated by 90° or 270°, 1 by 180°, out of 147 (44, not 45: counted again in 1.15.79).
- `tools/oar2glb.py`: `te_uv_face0` reads the repeats, offsets and rotation of face 0 from the `TextureEntry` (libopenmetaverse formats); `parse_object` keeps them (`uvt`) for sculpts; `sculpt_uv_matrice` gives UV' = M F M⁻¹ (UV − c) + c; `flip_sculpt_v` applies it per mesh; a mesh shared by sculpts with different transformations, or with an unreadable `TextureEntry`, is left as is (message `py.oar2glb.sculpt_v_mixte_0`, five languages); message `py.oar2glb.sculpt_v_0_mesh_es` made precise.
- **New marker `asset.extras.sculptUV`** (instead of `sculptV`); a GLB carrying either is never processed again. `tools/regions_a_refaire.py` only counts a region as fixed if its overview carries `sculptUV`: **the regions converted between 1.15.15 and 1.15.76 must be converted again** (those with sculpts). Known defect, not fixed: `glb2tiles.py` does not copy `asset.extras` into the overview of a tiled region, which therefore stays "A REFAIRE" after a new conversion.
- Tests: `tests/sculpt_v.py` (reading the `TextureEntry`, matrix, 90° and 270° rotation, offset, shared mesh with different transformations, unreadable `TextureEntry`, marker; fails on the previous code); `tests/regions_a_refaire.py` (markers `sculptV` alone and `sculptUV`). Render of PalmIsland converted again: the two western groups upright, "palm group" still upright. Not tried: Windows, other OARs.

### 09/12/2026: 1.15.76 - `regions_a_refaire.py --lumieres`: the regions whose OAR has lights
- `tools/regions_a_refaire.py`: new option `--lumieres`; for each OAR of the folder: "A RESCANNER (N lumiere(s), dont M projecteur(s))", "ok (aucune lumiere)" or "ILLISIBLE", with "pas encore dans le site" when the region is not there; summary and list of the regions. No `oars2site` command is given: the conversion of lights does not exist yet, a new conversion would change nothing.
- Lights read by `lumiere_partie` of `tools/oar2glb.py` (lot 1.15.75), no second implementation; an unreadable XML shape is skipped. Without `--lumieres`, the sculpt classification does not change.
- Test `tests/regions_a_refaire.py` (new: both modes; fails on the previous code). Not tried: Windows, a real folder of OARs.

### 09/12/2026: 1.15.75 - `oar2glb.py --diag` lists the lights and projectors of the OAR
- First step towards the lights of OARs: listing only, nothing is converted yet (neither in the GLB nor in the zones).
- Formats read in OpenSim's code (`SceneObjectSerializer.cs`, `PrimitiveBaseShape.cs`): light in the prim's XML (`<LightEntry>`, `LightColorR/G/B`, `LightIntensity`, `LightRadius`, `LightFalloff`, `LightCutoff`), otherwise in extra parameter 0x20 of `<ExtraParams>`; projector only in extra parameter 0x40 (texture UUID, FOV in radians, focus, ambiance). `<LightEntry>false</LightEntry>` wins over a 0x20 left in the block; a projector without its light switched on is not counted.
- `tools/oar2glb.py`: `extra_param`, `lumiere_partie`, `light` key of each part (`parse_object`), `diag_lumieres` called after `diag`. Output: a title (number of prims giving light, how many are projectors), one line per light (name, UUID, world position in OpenSim X, Y, Z, color `#rrggbb`, intensity, radius, falloff, invisible prim flagged as it is removed from the GLB by default), and for a projector one more line (angle, focus, ambiance, texture, prim -Z axis in the region's frame; the real beam direction is still to be checked on a real OAR); an OAR without lights: one line saying so.
- Texts `py.oar2glb.lum_*` (5 keys) and help of `--diag` in five languages (it, de, es by me, not reviewed). `docs/REFERENCE_OPTIONS.md` changes at build (help of `--diag`).
- Test `tests/lumieres_oar.py` (new: XML, 0x20, 0x40, refused cases, then `--diag` on a hand-made OAR, in French and English; fails on the previous code). Not tried: Windows, a real OAR with lights.

### 09/12/2026: 1.15.74 - README and overview: DJ, groups, scenes
- `README.fr.md` and `README.md`: the "DJ and control desk" line is rewritten for a reader who knows nothing (the DJ, spotlight groups, scenes, pointer to the "Quick start" of the DJ tutorial).
- `VUE_ENSEMBLE.md` and `OVERVIEW.md`: state line set back to version 1.15.74.
- No code changes. Not tried: Windows, Edge.

### 09/12/2026: 1.15.73 - documents of lots 1.15.70 to 1.15.72: quick start of the DJ tutorial, groups, scenes, control desk
- `TUTO_DJ.md` and `DJ_TUTORIAL.md`: new **"Quick start"** section (a first show to copy: one music, three spotlights with two in a group, three scenes, ten minutes); § 3.1 (groups), new § 3.7 (scenes), § 5.5 (`group` key), new § 5.6 (`NOM.scenes.json`), § 7.2 (`light @GROUPE`, `light Z1,Z2`, `--zones`).
- `MANUEL.md` and `MANUAL.md`: § 5.25 (`group` key), § 5.20 (groups in the DJ window, "Scenes" section, control desk by group, DJ scenes). `REFERENCE_JSON.md`: `group` key (§ 11.4), `NOM.scenes.json` row (§ 11.1), new § 11.12.5. `INDEX.md`, `PROCEDURES_SIMPLES.md` and `SIMPLE_PROCEDURES.md` (§ 19), histories (lines 1.15.70 to 1.15.73).
- Sample `docs/samples/region.scenes.sample.json`; the two spotlights of `region.zones.sample.json` have the group `stage`; `tests/samples.py`: 15 samples, and every command of the scenes sample is understood by the control desk.
- No code changes. Texts compared with the code: `src/gen_tpl.py` (`lgrp`, `scenesUrl`), `src/template.html` (`scLoad`, `scLine`, `scPlay`), `tools/regie.py` (`lire_groupes`, `analyser`), `src/presence_server.py` (`light` message with `zones`). The quick start example went through `clean_zones` and the control desk parser.
- Not tried: Windows, Edge.

### 09/12/2026: 1.15.72 - DJ scenes: one button plays a sequence of commands (`NOM.scenes.json`)
- New optional file `NOM.scenes.json`, beside `NOM.zones.json` (modular mode): `[{"name": "Ouverture", "do": ["light @plateau off", "radio console couper", "wait 3", "light face on"]}]`, 32 scenes of 200 lines at most, name of 40 characters. The commands are those of the control desk (`tools/regie.py`): `light ZONE|Z1,Z2|@GROUPE on|off`, `radio ZONE on|off`, `attente ZONE lancer|arreter` and `video ZONE lancer|arreter` (also `perm ... start|stop`), `live ZONE pause|resume|stop`, `mute on|off`, `wait SECONDES`, same synonyms, `#` for a comment.
- DJ window (DJ or creator only): "Scenes" section, one "▶ Play" button per scene; during a scene, its line says "Ouverture: line 3 / 4", its button becomes "■ Stop" (the rest is not played) and the others are disabled; a message tells the end, the stop, or the line where an order could not leave. The commands leave the page 0.35 s apart (the server drops an order of the same kind arriving less than 0.2 s after the previous one): closing the page stops the scene.
- A badly written scene (command not understood, zone missing or of another type, unknown group, no command) is shown "(error)", disabled, the faulty line in the tooltip. The zones are checked against those of the page (spotlight for `light`, radio for `radio`, music zone or screen with `sync: "dj"` for `attente` / `video`, music zone with `live` for `live`).
- The file is only read when the DJ window opens (read again at each opening, except during a scene): a visitor never requests it. The shell gives its address to the page (`scenesUrl`, `src/gen_tpl.py`); a standalone page has no scenes. The presence server does not change.
- Texts `page.dj.sc.*` (17 keys) in five languages (it, de, es written by me, not reviewed).
- Test `tests/scenes_dj.py` (new: modular page, two tabs, real server; fails on the previous code). Full suite run here: see the delivery message.
- Not tried: Windows, Edge. Documents (manual, DJ tutorial, `REFERENCE_JSON`): at validation.

### 09/12/2026: 1.15.71 - control desk: spotlights by group (`light @GROUPE`) or by list (`light Z1,Z2`)
- `tools/regie.py` (command mode): `light @scene off` turns on or off with one order the spotlights of group `scene` (`group` key, 1.15.70), read in the site's zones file given by the new `--zones` option (file or `http(s)://` address, group name brought back as in the zones: lowercase letters, digits, `-` and `_`); `light face,jardin off` does the same for a list (no space, duplicates removed). 64 spotlights at most per order; the order succeeds when the room has seen every spotlight change.
- Refused before any connection (code 2): unknown group (the known groups are listed), `@GROUPE` without `--zones`, group or list for a radio, `--zones` outside command mode. `--dry-run` shows the spotlights of each group or list.
- With no answer to a list, the message mentions a presence server older than 1.15.70 (it ignores the list); `full` error explained (more than 64 spotlights off in the room).
- Test `tests/regie_commandes.py`: part 7 (7 checks, red with the old control desk, green after). No file of `dist\` changes (the control desk is in `tools\`).
- Not tried: Windows. Documents (DJ tutorial, manual): at validation.

### 09/12/2026: 1.15.70 - spotlight groups (`group` key), turned on and off at once by the DJ
- `light` zones: new `group` key (internal `lgrp`): lowercase letters, digits, `-` and `_`, 40 characters at most (like an identifier), written only when filled; a value that is not text is ignored. Mirror `zone_in` / `zone_out` / `clean_zones` (`src/gen_tpl.py`) and `zoneIn` / `zoneOut` / `cleanZone` (`src/core.js`); on a zone that is not a spotlight, `ignored` message.
- Viewer: "Group" field in a spotlight's form.
- Presence server: `{t:'light', zones:[...], op:'on'|'off', key?}` turns on or off up to 64 spotlights with one message (one message per spotlight would not work: the server keeps only one `light` every 0.2 s per visitor); duplicates and items that are not text ignored; `get` ignored with a list; a group that would go over 64 spotlights off is refused as a whole (`lighterr` `full`). The server sends back one `light` message per spotlight: an older page therefore follows a group too. **An older server ignores the list silently: `presence_server.py` must be redeployed on the VM.**
- DJ and Voice windows: one line per group ("Group scene: 2 / 4 on"), one button for the whole group ("Turn all off" while a spotlight of the group is on, otherwise "Turn all on") and a triangle that unfolds the group's spotlights (folded by default); spotlights without a group keep their line.
- Texts: `page.vc.light.grp`, `page.vc.light.grp.on`, `page.vc.light.grp.off`, `page.vc.light.grp.tip`, `viewer.zf.light.group`, in five languages (it, de, es written by me, not reviewed by a native speaker).
- Tests: `tests/projecteurs_groupe.py` (new, server and page: 8 failures on the previous code, green after); `tests/zone_light.py` (mirror of `group`, viewer's Group field). Run here and green: `zone_light`, `dj_fenetre`, `regie_commandes`, `voix_cle_http`, `v42`, `i18n`, `smoke`, `presence_voice`, `presence_sync`, `live_page`, `zone_video_dj`; `audio_dj_page`: one failure in three runs (instability already noted, unrelated to spotlights).
- Not tried: Windows, Edge. Documents (manual, `REFERENCE_JSON` § 11.4, DJ tutorial): at validation.

### 09/12/2026: 1.15.69 - rule 30: last "their" for a person
- `CHANGELOG.fr.md` (English line of the presence server entry, `--creators` option): "the origins of their pages" becomes "the origins of his pages" (one creator), as in `CHANGELOG.md`.
- Every "they / them / their / themselves" of the tree (outside `dist\`, libraries and archives) was read in context: none refers to a single person any more; the remaining ones mean things or several people (visitors, creators).

### 08/12/2026: 1.15.68 - proofreading: the history is completed with lots 1.15.51 to 1.15.67
- `HISTORY.md` (and `HISTORIQUE.md`): the table stopped at 1.15.50; one line per lot from 1.15.51 to 1.15.68 is added, taken from the titles of the CHANGELOG (dates and versions of all the other lines were compared with the CHANGELOG: no difference).

### 08/12/2026: 1.15.67 - proofreading: wrong cross-references to the procedures
- `MANUAL.md` § 10 (four places): "procedures § 9.1" pointed to a section that does not exist; the rule "presence at the same place as the page" and the `wss://` advice are in `PROCEDURES.md` § 11. "Procedures § 5.6, item 7" (creator note) is `PROCEDURES.md` § 6, item 7.
- `PROCEDURES.md` § 11: "restart the server after `python build.py` (section 6, step 6)" is step 8 (step 6 is the visits log).
- `SIMPLE_PROCEDURES.md` § 14: the stream test button says "Stream: playing (5 s)" (`viewer.zf.cast.playing`), not just "Stream: playing". All other references from the documents to the manual and to the procedures were checked against the headings (only the old numbering quoted in `HISTORY.md` remains, on purpose).

### 08/12/2026: 1.15.66 - proofreading: `regions.json` limits, test count, three zips, overview, stale line numbers
- `REFERENCE_JSON.md` § 11.6 (French and English): the map entry limits applied by `clean_map` (`src/gen_tpl.py:843-871`) are now written: `id` and `spawn` 40 characters of lowercase letters, digits, `-` and `_`; `url` 600 characters, `http(s)://` or relative, any other scheme dropped; `x`, `y` between -1,000,000 and 1,000,000; `presence` must start with `ws://` or `wss://` (300 characters), otherwise emptied silently; `room` 64 characters, other characters removed.
- `DEVELOPMENT.md`: the suite has more than 170 files (`tests/tout.py --liste` gives 179), not 70; the release has three zips (one per folder of `paquets/`, `fabriquer_paquets.py:45`), not two.
- `OVERVIEW.md`: state line brought to 1.15.66 (it said 1.15.32); the "remove the icon" item is no longer listed under "to do" (the `credit` key and `--no-credit` exist, manual § 7.62).
- `THREAT_MODEL.md` and `ETUDE_MEGAREGION.md`: line numbers brought to the current code (`frameSrc`, `sandbox`, `esc()`, chat text nodes, `max_size`, `safeRel`, `lib_url`). `CREATORS.md` was checked against the code: no change.

### 08/12/2026: 1.15.65 - the foliage transparency threshold is limited to 0..0.5
- `foliageCutout` was documented from 0 to 0.5 (`REFERENCE_JSON.md`, help of `--foliage-cutout`, viewer slider) but the generator accepted 0 to 1: `--foliage-cutout 0.8` was written as is. It is now limited to 0..0.5 in the two places where the value enters (`clamp` of the command line, `src/gen_tpl.py:2720`, and `build_cfg`, which also covers `--update` and the saved settings, `:1654`). Default (0.12) and viewer unchanged.
- Added: `tests/foliage_borne.py` (seven values through `build_cfg`, and the command-line limit). Run `python build.py` (the generator is in `dist/glb2html.py`).
- Not changed: a `NOM.config.json` edited by hand is read by the page as written, as for every numeric key.

### 08/12/2026: 1.15.64 - proofreading: `REFERENCE_JSON.md`, a spotlight has no radius, no name and no cone
- `REFERENCE_JSON.md` § 11.4, `radius`, `showName` and `cone` rows (French and English): the "applies to" column named `model` alone as the exception (decor, no radius, no marker, no name) but not `light`, which the code treats the same way (`deco = v in ("model", "light")`, `src/gen_tpl.py:266`; the keys are reported as ignored). `light` is added to the three cells; `showName` also lacked `model` alone.

### 08/12/2026: 1.15.63 - proofreading: audience mute needs a speaker or a DJ
- Since 1.15.38 (checked in 1.15.40) the audience mute is accepted when the room has a speaker **or a DJ** (`src/presence_server.py:1194`, console `muet`, and `:2285`, message `speaker` with `mute`); only a room with neither is refused (`nospeaker`). The texts still said a speaker was required: help of the server console (`muet <salon> on|off`) and message "no speaker" (five languages; the French text keeps "pas d'orateur", which `tests/presence_live.py` looks for), `MANUAL.md` (message `speaker` with `mute`, and console commands), `PROCEDURES.md` § 6 step 5. Corrected; the DJ tutorial already said "a speaker or a DJ". Italian, German and Spanish: same change, not proofread by a native speaker.
- The console help is embedded in `dist/presence_server.py`: run `python build.py`.

### 08/12/2026: 1.15.62 - proofreading: the "empty zone" message also names `light`
- Message "zone not shown: nothing to show or do (it needs link, portal, ha, radio, music, image, video, model or arrival)" (`core.zmsg.empty` of the page and `py.glb2html.zmsg.empty` of the generator, five languages): a spotlight is a zone that needs nothing else, and the code exempts it from this message like image, video and model (`src/core.js:2848`, `src/gen_tpl.py:261`), but the list did not name it. `light` is added to the list. Italian, German and Spanish: the same word added, not proofread by a native speaker.
- The messages are embedded in `dist/index.html`, `dist/carte.html` and `dist/glb2html.py`: run `python build.py`.

### 08/12/2026: 1.15.61 - proofreading: length of a ban from the page
- `MANUAL.md` (moderation, window and message): a ban asked from the page (message `mod`) is limited to 525,600 minutes, one year (`src/presence_server.py:1381`: `min(minutes, 525600)`); a longer length is brought back to one year. The manual only said "60 by default, 0 = permanent".
- Noticed, not changed: the console command `ban` (`src/presence_server.py:1480`) applies no such limit.

### 08/12/2026: 1.15.60 - proofreading: high resolution is "at least" four times heavier
- Tooltip of the "High resolution" box (`page.q.retina.tip`, five languages) and `REFERENCE_JSON.md` (`retina`), French and English: "about four times heavier" becomes "at least four times heavier". The page draws at a pixel ratio of at least 2 and at most 3 (`src/core.js:432`: `min(max(devicePixelRatio, 2), 3)`): four times the pixels on a 2x screen, up to nine on a 3x screen. The help of `--retina` already said "x2 rendering at least" and is unchanged.
- The page texts are embedded in `dist/index.html` and `dist/carte.html`: run `python build.py`. Italian, German and Spanish: the same wording change, not proofread by a native speaker.

### 08/12/2026: 1.15.59 - proofreading: `readme.html` of the packages against the code
- `paquets/region-simple/site/readme.html`, `paquets/salle-concert/site/readme.html` (section 2, from an OAR), French and English: "You need Windows, Python 3.9" was wrong twice. `oar2glb.py` also runs on Linux with Mono (tried on Debian 13, small regions; macOS not tried: `GUIDE.md` § 1.2, `tools/oar2glb.py:827`), and it needs Python 3.8 (measured with `vermin`: 3.8; 3.9 is the minimum of `glb2html.py`, not of the conversion). Same wording as `GUIDE.md` § 1.2.
- Checked and left as is: the `README.txt` of the three packages and the launchers say Python 3.7 (measured: 3.7).

### 08/12/2026: 1.15.58 - proofreading: manual § 5.25 and § 7.70 against the code
- `MANUAL.md` § 5.25 (spotlights): "same sweep for everyone" said the sweep used the `Date.now()` clock of the visitor's computer, with no server. Since 1.15.38 it uses the presence server's clock when the page is connected to it (`lightNowMs`, `src/core.js`), and `Date.now()` otherwise.
- `MANUAL.md` § 7.70 (take / drive an object), four errors: the wheel **turns** a carried object, 15 degrees per notch (it does not move it closer or farther); **Y** works **only at the wheel** (heading 90 degrees to the left per press), not on a carried object; the object is the one aimed at in the centre of the screen, within 6 m, and it is refused in a tiled region (not "near an object"); **H** shows a **U** line and a **J** line, the **Y** key being in the **J** line.
- `README.fr.md`, `README.md`: the row of the keys U, J and Y, added in 1.15.57, said that **Y** turns the object: corrected the same way.

### 08/12/2026: 1.15.57 - proofreading: `README.fr.md` and `README.md` against the code
- `README.fr.md`, `README.md`: spotlights (manual § 5.25), the DJ window and the control desk `tools/regie.py`, the keys U, J and Y (manual § 7.70) and the effect of `--no-fly` on the take-off key were missing; the tests line said `v51.py` for the last version file (it is `v52.py`) and did not give `python tests/tout.py`. All other options, console commands, keys, manual paragraphs, figures (53 radios, 6 pictures, 6 demo regions) and Python versions were checked against the code and are right.
- `docs/fr/GUIDE.md`, `docs/en/GUIDE.md`: the title of § 1.2 said "Windows only" while the text under it describes Linux with Mono: it now says "Windows; Linux with Mono".

### 08/12/2026: 1.15.56 - proofreading: `docs/fr/INDEX.md` and the English CHANGELOG entries of the DJ lots
- `docs/fr/INDEX.md`: the sentence on the names of the English documents did not list the DJ tutorial: it does now, as the English index lists the French one (the pair goes from 1 error to none).
- `CHANGELOG.md`: the English entries of the DJ lots carried French interface labels and a code `sig` that the French entries did not have, and a `welcome` without code marks; `wait SECONDES` and `NOM.config.json` were translated into the English words. They are back in line with the French entries (the pair goes from 4 errors to none).

### 08/12/2026: 1.15.55 - DJ tutorial: the English code is the French code again
- `docs/en/DJ_TUTORIAL.md`: the code blocks and inline codes had been translated (placeholders `ADRESSE`, `SALON`, `NOM`, `CHEMIN`, zone ids `projo1`, `ecran-dj`, track names, `MON-SITE`): they are back to the French ones, as in the manual and the JSON reference, so that a command copied from either language works the same. Labels and comments stay in English; the French aliases of the commands are explained without code marks.
- `verif_trad.py`: `DJ_TUTORIAL.md` and `TUTO_DJ.md` are now known as the two versions of one document (`EQUIV`), and the `../en/` and `../fr/` folders are treated as one. The pair goes from 19 errors to none.

### 08/12/2026: 1.15.54 - DJ text translations (it, de, es) and fixes
- `src/i18n/it.json`, `de.json`, `es.json`: the **56 missing keys** are translated (spotlights `page.vc.light.*` and `viewer.zf.light.*`, DJ radios `page.vc.radio.*`, `page.radio.cut`, held and driven objects `page.carry.taken` and `page.help.*`, Spotlights button `page.q.spots*`, `ambient` lighting, three `sculpt_v` messages of `oar2glb`). They fell back to English.
- Fixes: de `page.dj.off` ("Ihre" becomes "Deine", informal everywhere); it `page.dj.end.tip` and `page.dj.mute.box.tip` ("relatore" becomes "oratore", as the buttons); es `page.dj.end.tip` (the button is "Terminar como orador"); de: "Warteliste" and "Warteschlange" become "Warteschleife" (hold music, not a queue) in `page.vc.live.perm*` and `page.dj.pl.none`.
- All 5 languages: `page.vc.live.err.nokey` pointed to the "speaker mode field" (not found without voice): it now points to the "Room key" field. `page.dj.me.tip` said "you are DJ by default", which is wrong (the creator starts things with his key without being DJ, `djStart`): it now says "Designate yourself as DJ (room key)".
- Manual FR and EN § 5.20: the key field is also in the Voice window without voice (1.15.52) and in the Visits window.
- Not read by a native speaker: the 168 new it / de / es texts are my own. `dist/` to be rebuilt.

### 08/12/2026: 1.15.53 - rule 30: "he", never "they", for a person (package pages)
- `paquets/region-simple/site/readme.html`, `paquets/salle-concert/site/readme.html` and `paquets/galerie-photos/site/galerie.html`: "when they start walking" becomes "when he starts walking" (the visitor) and "what to send them" becomes "what to send him" (whoever keeps a shared map), 6 passages in all.
- `CHANGELOG.fr.md`: the English quotation in the private messages entry reads "his name ... to write to him" (as in `CHANGELOG.md`).
- Left alone: "they / them" that mean things (files, zones, materials, radios, keys) or several people ("what your visitors see when they click").
- `dist/` to be rebuilt (the version number changes).

### 08/12/2026: 1.15.52 - Voice window without voice: a field to enter the room key
- `src/template.html` (`vDraw`): when voice is not available (page over http, or not walking), the Voice window offered no place to enter the key: `djSection` (1.15.40) only shows the field when a key is already remembered, so the creator could not make the DJ button appear from this window (only the Visits and Moderation windows remembered it).
- The "Room key" field is now shown in the Voice window as long as no key is remembered, when there is a live, a spotlight or a radio and the user is not the appointed DJ; the key entered makes the DJ button appear. With voice, nothing changes (the speaker mode field already existed).
- The key is remembered without the server checking it, as in Moderation and speaker mode: the server refuses a wrong key at the first command.
- Tests: `tests/voix_cle_http.py` (field present without a key, DJ button after entering it, field absent once the key is remembered, nothing without a DJ zone). Not tried here: Windows, Edge. `dist/` to be rebuilt.

### 08/12/2026: 1.15.51 - rule 30: "he", never "they", for a person in the English texts
- The "they / them / their / themselves" that mean one person (DJ, creator, visitor, speaker, host, owner, walker) become "he / him / his / himself", verb agreed ("he clicks", "he puts"), in `CHANGELOG.md`, `README.md` and `docs/en/` (manual, DJ tutorial, procedures, JSON reference, history, guide, overview, creators, threat model).
- `src/i18n/en.json`: `page.vc.pv.tip`, `page.vc.pv.btn.tip`, `page.vc.sp.give.tip`, `viewer.zf.audio.sync.none`, `py.presence.commandes_tape_les_ici_puis_entree`, the owner line, `py.presence.spk.spectator`, `page.mp.ignore.tip` and two others. `dist/` to be rebuilt.
- Left alone: "they / them / their" that mean things (zones, files, durations, keys) or several people ("the other visitors ... they see").

### 08/12/2026: 1.15.50 - DJ, shared screens and control desk documents checked against the code
- `docs/en/MANUAL.md` § 5.20: "Who the DJ is" now describes the appointed DJ (one per room, appointed by the creator, no key needed to start, switch off or mute); a live without durations is no longer described as "ends after 12 h" but as "visitors will not hear it"; new entry "The DJ window" (DJ button of the bar, Me DJ, Designate DJ, End DJ, audience mute, Spotlights, Radios, limits of 64); new entry "Control desk: commands without tracks" (`--cmd`, `--scenario`, `--interactif`, commands `light`, `radio`, `perm`, `live`, `mute`, `wait`); "Start the video" and "Stop the video" buttons.
- `docs/en/MANUAL.md` § 5.21: shared screen (`sync` `true` / `"first"` / `"dj"`), durations needed, no pause or track change on click, resync at 1.2 s.
- `docs/en/REFERENCE_JSON.md`: `sync` also applies to `video`.
- `docs/en/SIMPLE_PROCEDURES.md`: § 15 (DJ window, creator's key, designated DJ, control desk without tracks) and § 17 (shared screen).
- `docs/en/HISTORY.md`: the lines of lots 1.15.15 to 1.15.24 and 1.15.40 to 1.15.50, which were missing.
- Same in French (`docs/fr/`). No code changed.

### 08/12/2026: 1.15.49 - the viewer warns when a duration could not be measured; texts of the list options
- `src/viewer_tpl.html`: after "Update the list (playlist.json)", the status names the files whose duration the browser could not measure (key `viewer.zf.audio.dur.miss`, five languages): without durations, a list cannot be shared.
- `src/i18n/*.json`: `py.glb2html.audio.dur.miss` and `py.glb2html.nodur.help` only named wav, flac, ogg, opus, mp3 and m4a for the durations (mp4, m4v and webm are read since 1.15.44) and only spoke of `--audio-list`; `py.glb2html.audio.help` forgot oga, weba and webm. `docs/REFERENCE_OPTIONS.md` follows.
- Tests: `audio_durees_page` (+ the viewer warning).

### 08/12/2026: 1.15.48 - DJ tutorial texts checked against the code
- `src/viewer_tpl.html`: the "Update the list (playlist.json)" button of a zone's sheet never wrote durations: for a video list it erased those written by `--video-list`, so a shared screen was left without a clock; it now keeps the durations already written (music and video) and measures those of new files with the browser (`mediaDuration`, null if the browser cannot read the file).
- `src/template.html`, `src/i18n/*.json`: the DJ window wrote the French "attente arrêté" and "vidéo arrêté" (keys `page.vc.live.st.off.perm` and `.vid`, agreement in French, Spanish and Italian); `page.vc.live.err.nodurs` (five languages) said the live would have "no announced end", whereas the page does not play a live whose list has no durations.
- `docs/fr/TUTO_DJ.md`, `docs/en/DJ_TUTORIAL.md`: re-alignment at 1.2 s (not 1.5 s); "DJ: me"; absent sections and the Playlists message; a live without durations is not played; audience mics (checkbox of the DJ window for the appointed DJ, button in Voice for the creator); "Enter the room key" row removed (impossible case from the DJ window); the limits of 64 made precise; the viewer button described as it is.
- `src/gen_tpl.py`: docstring of `audio_list` (video durations are written since 1.15.44).
- Tests: `audio_durees_page` (+ viewer: video list, duration measured for a new file).

### 08/12/2026: 1.15.47 - DJ tutorial in English
- `docs/en/DJ_TUTORIAL.md` (new): English translation of `docs/fr/TUTO_DJ.md`, with the English interface labels (Turn off, Cut the radio, Start the waiting list, Start the video, Designate DJ...).
- `docs/fr/TUTO_DJ.md`: points to the English version; `docs/en/INDEX.md`: "run a region as a DJ" line and the `TUTO_DJ.md` correspondence.
- No code change.

### 08/12/2026: 1.15.46 - DJ tutorial
- `docs/fr/TUTO_DJ.md` (new, French): complete tutorial. For the DJ: the DJ window, spotlights, radios, waiting list and live, shared video screens, audience microphones, error messages. Creator's memo (the only one who edits the JSON files and the site content): the room key reserved to the creator and DJ appointment; every zone syntax with examples (music, `sync` `true` / `"first"` / `"dj"`, `live` folder / fixed address / `true`, radio, shared video screens, fixed and sweeping spotlights); building the lists with `--audio-list` and `--video-list` (order, durations, `--dry-run`, `--no-durations`); the control desk (chaining tracks, commands, scenario); pre-show checklist.
- `docs/fr/INDEX.md`: "run a region as a DJ" line.
- The "What the DJ mode can do" section opens the tutorial: sound, picture and light possibilities, and what the DJ mode does not do.
- No code change. English version: on request.

### 08/12/2026: 1.15.45 - control desk: the DJ window commands (spotlights, radios, shared lists, live, microphones)
- `tools/regie.py`: new commands mode, no folder of tracks: `--cmd "..."` (repeatable), `--scenario FILE` (one command per line, `#` comment), `--interactif` (keyboard; `help`, `quit`). Commands: `light ZONE on|off`, `radio ZONE on|off` (on: restored, off: cut), `perm ZONE start|stop` (waiting list of a music zone or shared video screen; aliases `attente`, `video`), `live ZONE pause|resume|stop`, `mute on|off` (audience microphones), `wait SECONDES`, with French aliases (allumer, eteindre, couper, remettre, lancer, arreter, reprendre, rendre). Same orders as the DJ window, with the room key.
- Everything is checked before the first command (code 2 and line number if a line is wrong); a scenario stops at the first error (code 1, line shown); in interactive mode the error is shown and it carries on. `--dry-run`: parse without connecting. Chaining tracks (`--dir`, `--publish`, `--url-base`, `--zone`) stays a separate, unchanged mode.
- `src/presence_server.py`: a spectator (the control desk is one) may send `speaker` with the key and `mute` (audience microphones cut or restored), nothing else; before, the server ignored every spectator message except sync, light, radiocut and mod. The server must be restarted.
- Tests: `regie_commandes` (new: parsing and aliases, `--cmd` seen by a spectator, scenario, wrong key never printed, mute without then with a DJ, interactive).

### 08/12/2026: 1.15.44 - shared video screens, started and stopped by the DJ
- `src/core.js`: a video screen accepts `sync` (`true` / `"first"`: the list starts at the first visitor; `"dj"`: it starts when the DJ asks), like a music zone. Track and position come from the presence server clock (the zone's `perm` list, no server change): every visitor sees the same picture at the same place; re-aligned every second (drift > 1.2 s); track changes follow the clock. A shared screen cannot be paused or skipped by clicking; without a clock (offline) a `"first"` screen plays as before, a `"dj"` screen waits.
- `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`: identical JavaScript and Python zone cleaning (`sync` on a video screen), editor export, "Shared screen" list in the viewer editor.
- `src/gen_tpl.py`: `--video-list` also writes the durations (`durations`): `.mp4` / `.m4v` (moov box) and `.webm` / `.mkv` (EBML) readers, no external tool; without durations a list of several videos cannot be shared (a single video: the page takes the file's own duration).
- `src/template.html`: DJ window and the DJ section of Voice: a `"dj"` video screen has "Start the video" / "Stop the video" buttons (creator's key, or an appointed DJ without a key).
- `src/i18n/*.json`: `page.vc.live.vperm`, `.start`, `.stop`, `viewer.zf.video.sync` (fr, en, de, es, it).
- Tests: `zone_video_dj` (new: real presence server, two tabs: nothing before the start, Start / Stop, same position in both, track changes on the clock, `first` screen, ordinary screen not locked; webm and mp4 durations).

### 08/12/2026: 1.15.43 - DJ window: buttons at the end of the line, the key stays with the creator
- `src/template.html`: spotlights and radios (Voice and DJ): the status text and the button are on the same line, the button at the end of the line (right-aligned, like "Designate DJ").
- `src/template.html`: DJ window: the room key, "Me DJ" and "Designate DJ" only show for the creator (remembered key); an appointed DJ does not see them (no key, none needed); "End DJ" stays visible for the DJ and for the creator.
- `src/i18n/*.json`: key `page.dj.valid` removed (unused since lot 1.15.42, which made `i18n` fail).
- Tests: `dj_fenetre` (+ buttons at the end of the line, appointed DJ without key, the creator ends someone else's DJ).

### 08/12/2026: 1.15.42 - DJ window: duplicate lines, height follows the content, radio as one button
- `src/template.html`: DJ window: the "DJ validated" line (same condition as "DJ: me", `djMe`) is removed; "Me DJ" only shows when you are not DJ, "End DJ" only when there is a DJ.
- `src/template.html`: the DJ window takes the height of its content (capped at 92% of the screen, then a scrollbar) instead of a fixed 380 px; Voice and Moderation keep their height, because Moderation is placed under Voice assuming 380 px.
- `src/template.html`: radios (`radioCutBlock`, in Voice and in DJ): a single "Cut the radio" / "Put the radio back" button that toggles like the spotlights one.
- Tests: `dj_fenetre` (new: DJ window with the real server, two tabs: buttons, size, radio toggle, waiting list started and stopped from the DJ window, End DJ).

### 08/12/2026: 1.15.41 - --no-fly forbids all flight except for the creator; texts of lots 1.15.25 to 1.15.39o
- `src/core.js`: with `--no-fly` (`"fly": false` in the configuration), nobody flies: neither the avatar alone, nor with a carried object (U), nor driving (J), by holding Page Up or by Home; one check, `canFly()`, in the five places that take off (1.15.40 let the driven object fly, and taking off at the wheel with Page Up ignored the option); landing is always possible. The creator flies anyway: the page gives `viewer.flyCheck` (room key remembered, as for the DJ button and Moderation; flight only happens in the page, the server has nothing to check). `viewer.canFly` read-only.
- `src/template.html`: fly button, Fly help group, U / J help lines and pick-up / mount messages follow `canFly` (without flight, texts without Page Up / Page Down).
- Texts: new keys `page.help.take.nofly`, `page.help.drive.nofly`, `page.carry.take.nofly`, `page.drive.mount.nofly`; it / de / es: `page.carry.take`, `page.drive.mount` and `page.drive.flip` still described Y as swapping front and back and did not mention flight; straight apostrophe in the 1.15.36 strings.
- `CHANGELOG.fr.md`: entries 1.15.30 to 1.15.39 rewritten with their accents; 1.15.38 and 1.15.39 say what did not work (fixed in 1.15.40); same correction in `CHANGELOG.md`.
- Tests: `conduire_objet` (+ flight forbidden: on foot, driving, help, message, then creator).

### 08/12/2026: 1.15.40 - review of lots 1.15.25 to 1.15.39o
- Page (`src/template.html`): the Voice button turns black / red again and the music ducks again when the speaker talks: the DJ window chained `viewer.onVoice` without a getter, which erased the original handler (`onVoice` getter added in `src/core.js`).
- Designated DJ without a key (`src/core.js`, `src/template.html`): spotlights, radios, playlists and audience mics work without a key for the designated DJ (`lightCmd`, `radioCutCmd`, `voiceMute` sends no key, `djStart` and the buttons no longer ask the DJ for a key); DJ conditions use `voiceInfo().djMe` (instead of `djId === me`); the DJ section of Voice (button included) only for the DJ or a creator, the typed key shows it at once; nonexistent zone type `pl` removed.
- `presence_server.py`: audience mute without a speaker holds with a DJ (the end of the speaker no longer lifts it when there is a DJ, the end of the DJ lifts it when there is no speaker); with neither speaker nor DJ, answer `nospeaker` (the mute would have been lost silently); same rule for the console `mute` command; `radiocut` rate separate from the radio title (`radiocut_t`, `radio_t` was listed twice in `__slots__`); a visitor who becomes a spectator drops his objects (`objdrop`), as on disconnection.
- `src/core.js`: Y while driving: the footprint (front, back, sides) turns the right way (it turned as for -90 deg; visible on an object whose centre is off the middle); the driven object also flies with `--no-fly` (Home key included); objects held by others forgotten when the server disconnects; a checkbox, radio button or slider set with the mouse gives the focus back (walking keys no longer stay blocked), with the keyboard it keeps it.
- Texts: accents of the new French strings (spotlights, radios, DJ); unused keys `page.dj.err.key`, `.rate`, `.gone` removed (5 languages); `page.vc.err.nospeaker` mentions the DJ; `page.dj.pl.none` no longer names the `pl` type.
- Tests: `v34`, `v35`, `presence_sync`, `presence_voice` (+ mute by the designated DJ without a speaker), `audio_dj_page`, `live_url_page` (DJ section opened by the key), `conduire_objet` (0.6 s descent: the crate landed before the pitch was measured).
- `docs/REFERENCE_OPTIONS.md` regenerated (the repository kept a raw `(default: %(default)s)` on yes / no options).

### 07/12/2026: 1.15.33 - projector sweep sync
- `presence_server.py` / page (`src/core.js`, `src/template.html`) : sweep (`sweep`, `speed`, `loop`) on a shared clock, same aim point for all visitors.
- Projectors in a `light` zone sweep together, no drift between visitors.

### 07/12/2026: 1.15.34 - projector presence, server + page
- `presence_server.py` : `light` relay (on/off per projector) ; page sends `light` on toggle, receives and applies it.
- Projector on/off is shared : one visitor switches it, all see it.

### 07/12/2026: 1.15.35 - Voice DJ in http, wrong-key bubble
- Page : DJ section in Voice works in http (no voice) ; wrong DJ key shows a bubble instead of failing silently.
- The DJ controls projectors / radios without voice.

### 07/12/2026: 1.15.36 - radio DJ without stream
- Page : DJ can cut / restore the radio (`radiocut`) without a stream ; server relays `radiocut` per `cast` zone.
- Radio cut / restore works in Voice and in the DJ window.

### 07/12/2026: 1.15.37 - DJ mute public mics + projector toggle
- Page: the DJ can mute / unmute the audience mics ("Mute the audience mics") and toggle each spotlight on / off.
- Mute checkbox in Voice DJ section and in DJ window, per-projector toggle.

### 07/12/2026: 1.15.38 - DJ mute without speaker
- `presence_server.py` : the designated DJ can mute / unmute public mics without being speaker and without a key (`DJS[room] == pid`).
- *Did not work*: the server erased the mute as soon as it was set when there was no speaker; fixed in 1.15.40.

### 07/12/2026: 1.15.39 - DJ designation + DJ window (a-o)
- `presence_server.py` : `DJS[room]` like `SPEAKERS` ; `{t:'dj', key, to?:id}` designates the DJ (self without `to`, creator by default), `{t:'dj', off:true}` ends DJ ; `welcome` sends `dj` ; the server accepts playlists / projectors / radio / mute from the DJ without a key (the page still asked for the key: fixed in 1.15.40) ; DJ cleared on leave / spectator.
- Page: separate foldable DJ window (opening DJ closes Voice and vice versa); DJ section of Voice kept; DJ button and DJ part of Voice only for the DJ or a creator (memorised key, like Moderation); the signature of the DJ window includes `lightState` and `radioCutState`, so that spotlights and radios are redrawn there; `V.mute` also holds when the DJ has muted (speaker or DJ).
- DJ window: "Me DJ" / "End DJ", "Mute the audience mics" checkbox (only for the DJ), "Designate DJ" per visitor, spotlights on / off, radios cut / restored, playlists without stream.

### 07/12/2026: 1.15.32 - object lock: objtake / objdrop, already held
- `presence_server.py` : `OBJ_HOLD` per room `{ref: pid}` ; `objtake` : if free, records the holder and broadcasts, else `objtakeerr` ; `objdrop` : only the holder releases ; `obj` ignored if held by another ; idle / disconnect releases, empty room clears.
- Page (`src/core.js`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`) : sends `objtake` on take, `objdrop` on drop ; local refusal if already held ; if another takes or `objtakeerr`, forced drop + `page.carry.taken` message : « Object already held by another visitor ».

### 07/12/2026: 1.15.31 - object presence, page: send / receive obj
- `src/core.js` : `objSend` every 90 ms if the carried object moved (> 0.004) or after 1 s ; sends `{t:'obj', ref, p, q}` ; `objApply` : finds the node by `ref`, undoes the merge if needed, places in world / local via the parent, ignores its own object.
- `obj` reception after `pos`, send in `presenceTick`.

### 07/12/2026: 1.15.30 - object presence, server: obj relay
- `presence_server.py` : `{t:'obj', ref, p, q}` relay like `pos`, 0.04 s throttle, own `obj_t` separate from `pos` ; validation `ref` <= 300, `p` 3 numbers, `q` 4 numbers ; broadcast except sender.
- VM : `presence_server 1.15.32 (07/12/2026)`, fingerprint `3597d898` (after 1.15.32).

### 07/12/2026: 1.15.29 - avatar without server, test fixes
- `src/template.html` : avatar color and shape choice in Settings as soon as `C.walk` is true, even without `C.presenceUrl` ; the personal link stays server-gated.
- Tests : after landing we wait for the nose to come back straight (smooth return) ; the mount message cites `Y` to turn and `V` for the view.

### 07/12/2026: 1.15.28 - U/J flight tests, Y 90°
- `tests/prendre_objet.py` : flying with `U` : `PageUp` lifts the carried object (nose up), `PageDown` lowers it (nose down), down to the ground it lands, nose straight.
- `tests/conduire_objet.py` : flying with `J` : held `PageUp` takes off and climbs (nose up), `PageDown` descends and lands, nose straight ; `Y` : heading + 90° per press, smoothly, without turning the truck ; two presses = 180°.

### 07/12/2026: flying objects (U, J), pitch in travel direction, Y in 90° steps, H help

- **1.15.25**: flying objects with U and J: Page Up / Page Down to go up / down, Space to go up in flight, C to go down, pitch (nose up when climbing, nose down when descending).
- **1.15.26**: pitch in travel direction (no longer 90° off); Y while driving in progressive 90° steps (0.35 s), object still, only the heading turns; 2 presses = 180°, 4 presses = full turn.
- **1.15.27**: H help, Objects group (U, J); texts `page.carry.take`, `page.drive.mount`, `page.drive.flip` updated (flight, Y 90°).
 (after 1.15.0)

### 06/12/2026: merging no longer copies shared vertex arrays (batch 1.15.24)

- **Fixed**: with "merge elements" (`mergeStatic`), the Arcadia Asylum page stayed blank then failed to load (Klaatou, 06/12/2026). Cause: for each part, merging copied the part's whole vertex array; convoar puts up to 4,275 parts on one array (measured by Klaatou on `arcadiaasylumstuff.glb`), which was therefore copied thousands of times. Batch 1.15.23 made this more frequent: with correct boxes, the parts of one array fall into many more merged groups.
- **Changed**: an indexed part copies only the vertices it uses (renumbered); each shared attribute is read once for the whole merge. Clicking a merged element still finds the original part (the table counts triangles, unchanged).
- **Test**: `tests/conduire_objet.py`: in the merged page, the block holding the shared-vertex truck contains only its used vertices (the old code puts three times as many); `tests/fusion.py` passes.

### 06/12/2026: objects whose parts share their vertices (batch 1.15.23)

- **Fixed**: in GLBs produced by convoar, all the parts of a linked object may share a single vertex array, each part using only some of it. Three.js then gave every part the box of the whole array, and the driving measurement read the whole array. For Klaatou (06/12/2026), a truck of about 16 m measured 65 × 54 m: rear camera stuck at 30 m, front view 30 m ahead and high up, getting off 25 m away, start blocked by anything within 25 m to the side. The collision grid was not affected (it reads triangles through their indices).
- **Changed**: on loading (single GLB and tiles), the box and sphere of parts that share their vertices are recomputed from their indexed vertices only. This also fixes picking up with U (centre, "too large" object), the size shown on click, the merge size threshold and frustum culling, which kept off-screen parts drawn. The driving measurement reads vertices through the indices.
- **Added**: in the front view while driving, the wheel moves the camera back (towards you) or forward along the object.
- **Good to know**: merging (`mergeStatic`) still copies each part's whole array (extra memory and merge time, no display error): to be handled separately.
- **Test**: `tests/conduire_objet.py`: truck whose cab and bed share an array that also holds unused vertices up to 48 m away: correct boxes, avatar at the real centre, camera at 7 m, front view at the nose and wheel, getting off at 1.8 m; with and without `mergeStatic`.

### 06/12/2026: driving reworked with the object's real size, Y and front view (batch 1.15.22)

- **Common cause fixed**: driving treated every object as a square of its largest dimension (a 15 m truck = a 7.5 m "radius" in every direction). Hence, for Klaatou on 06/12/2026: camera too far, getting off 8 m away and on the wrong side, start blocked in a street (collision rays started ±5 m to the sides, inside the façades). On getting on, the real size is now measured on the object's visible parts: length ahead and behind, width left and right, height.
- **Changed**: "front" is the object's long axis, in the direction closest to the gaze (for an almost square object: the axis closest to the gaze). Aiming at a truck from the side no longer makes it drive sideways.
- **Added**: **Y** while driving swaps front and back (the object does not turn). Printed letter "y", QWERTZ included.
- **Added**: **V** (or M) while driving toggles the rear view and a front view: camera at the object's nose, at 3/4 of its height (at least eye height); the mouse looks around without steering, End recentres the gaze.
- **Changed**: collision with 3 to 9 rays spread over the real width, reaching the length ahead (behind when reversing); rear camera 3.5 m behind the back of the object; getting off on the left at half-width + 0.8 m (then right, back, front if blocked). End while driving puts the camera back at that distance. The wheel sets the distance without saving it.
- **Good to know**: the long axis is read from the axes of the object's node in the GLB; an invisible prim with an opaque material still counts in the size. No help line for J and Y yet.
- **Test**: `tests/conduire_objet.py`: 8 × 2 m truck aimed at from the side (front = length), camera at 7.5 m, Y, front view (position, mouse without steering, End), street lined with bollards 1.7 m from its sides (immediate start), getting off on the left at 1.8 m; with and without `mergeStatic`.

### 06/12/2026: driving, mouse-free camera and tolerant aiming (batch 1.15.21)

- **Fixed**: while driving, the camera was forced back behind the object, so the mouse did nothing. It now keeps its offset from the heading: behind at the start, the mouse (or the End key) changes it, and it is kept when the object turns.
- **Fixed**: driving camera 20° above the avatar (1.15.20 put it below), at least 3 m away.
- **Added**: tolerant aiming for J and U: if the screen centre falls on nothing, or on an object that is too large (ground, wall behind), a small cone around the centre is searched. Clearly off target: still "Nothing to pick up".
- **Test**: `tests/conduire_objet.py`: mouse orbit while driving and offset kept while turning, aim 0.2 rad off that still picks the crate, aim 0.6 rad off that picks nothing.

### 06/12/2026: driving, heading and camera fixed (batch 1.15.20)

- **Fixed**: while driving, "front" is now the one of the object's four horizontal axes closest to your gaze (to the camera if you were in third person), and the avatar turns onto it. It used to be the gaze itself: aiming at the object at an angle made it drive off crooked (Klaatou's report of 06/12/2026).
- **Fixed**: the driving camera is low and close (2 m + 1.6 times the half-size, at least 3 m, at most 30 m) with the End key's tilt; it used to inherit the gaze tilt and a distance that was too large, hence far above. When getting off in first person the gaze gets its previous tilt back.
- **Good to know**: the axes are those of the object's node in the GLB: an object whose root is rotated in an unusual way may have an unexpected front; the mouse wheel sets the camera distance while driving. Getting off: to be checked again, the chosen side depends on the heading.
- **Test**: `tests/conduire_objet.py`: aiming at an angle (heading 0 rad, camera behind), 3 m distance and 0.12 tilt, straight path.

### 06/12/2026: driving an object with J (batch 1.15.19)

- **Added**: key **J**: get on the object you aim at (6 m at most, like U) or on the one you already carry; J (or U) to get off. While driving the avatar is hidden and the camera goes third person, behind the object. Arrows (or W A S D): accelerate, brake then reverse, steer (steering scales with speed); Shift: twice as fast. Provisional speeds: 9 m/s forward, 3 m/s backward, to be tuned by use.
- **Behaviour**: "front" = where the avatar was looking when getting on. The object follows the ground height without tilting. It does not go through walls: it slides along them, and a step higher than 0.6 m or the edge of the region stops it. Getting off puts the avatar beside it and the object becomes solid at its new place (merge redone). Jump, flight and first-person or free views are inactive while driving; the wheel no longer turns the object; leaving walk mode gets you off.
- **Good to know**: local and temporary like U: other visitors see the avatar glide but not the object move (object presence will be a separate batch, with the server). Not available in tile mode. No on-screen help for J yet.
- **Added**: `tests/conduire_objet.py` (synthetic region, with and without `mergeStatic`): getting on, view, forward and backward speeds, stopping, steering, camera behind, wall, getting off beside it, solidity at the new place, J with a carried object, U while driving, leaving walk mode.

### 06/12/2026: the picked-up object no longer jumps, wheel reversed (batch 1.15.18)

- **Fixed**: on pick-up (U), the object jumped right in front of the avatar at 2.5 m (more for a large object), wherever it really was: it looked moved farther away. It now keeps its place relative to the avatar (distance and direction measured at pick-up, in the frame of its gaze): it does not move at pick-up, and follows the avatar, turning around it. The ground is probed the same way at pick-up and on every frame: no vertical jump either.
- **Changed**: wheel direction reversed (Klaatou's request of 06/12/2026): wheel towards you = the object turns left, wheel forward = right.
- **Test**: `tests/prendre_objet.py` checks that the crate does not move at pick-up, that it keeps its relative place while following the avatar, that the centre of the post stays in place during rotation, and the new wheel direction; with and without `mergeStatic`.
- **Good to know**: when the avatar turns, the object turns around it but keeps its own orientation (only the wheel changes that). Not tried: Windows, Edge, tile mode, a large object on a real region.

### 06/12/2026: rotating the carried object with the mouse wheel (batch 1.15.17)

- **Added**: while an object is in hand (**U** key), the mouse wheel turns it around the vertical axis, 15° per notch (scrolling accumulates: one step per 100 px, so a touchpad does not run away with it; wheel towards you = turn right). The wheel zoom is suspended while the object is in hand. The object pivots around its centre (the offset between its origin and its centre turns with it) and stays in front of the avatar; the orientation stays after the drop (the collision grid is rebuilt then, with the object turned; no dedicated test of the collision of a turned object). No keyboard key: L (next arrival) and K (arrow pad) are already taken, Klaatou's choice of 06/12/2026. The "Picked up" message says so, in the five languages.
- **Added**: `tests/prendre_objet.py`: a post whose origin is 1 m from its centre; wheel notches both ways, 45° then back to 0, centre staying 2.5 m in front of the avatar, small scroll that does not turn, accumulation at 120 px, orientation kept after the drop, wheel with no effect when nothing is carried, resuming from the current orientation; with and without `mergeStatic`.
- **Good to know**: without a wheel (touch screen), no rotation for now. Not tried: real trackpad, Windows, Edge, tile mode.

### 06/12/2026: U key, pick up and move an object of the region (batch 1.15.16)

- **Added**: in walk mode, **U** picks up the object aimed at in the middle of the screen (6 m from the avatar at most). The object is the OpenSim linkset, that is the node placed directly under the root of the GLB (a building included). It follows the avatar, 2.5 m in front of it (more for a large object), standing on the ground; **U** drops it. An object larger than 100 m is refused (message); leaving walk mode drops the object. `page.carry.*` messages in the five languages (it, de, es not proofread).
- **Behaviour**: local and temporary (nothing is saved, reloading puts the object back, other visitors see nothing); the collision grid is rebuilt on pick-up (without the object) and on drop (with it at its new place); element merging (`mergeStatic`) is undone while carrying, then redone; single-GLB mode only (in tile mode, U answers "not available"); no rotation in this batch.
- **Added**: `tests/prendre_objet.py` (synthetic region, exported page with and without `mergeStatic`: pick-up, carrying at 2.5 m, foot at ground level, drop, collision at the new place and no longer at the old one, object too far, object too large, leaving walk mode, no JavaScript error).
- **Good to know**: the grid rebuild time on a large region is not measured (estimate: one to two rebuilds per pick-up and per drop). Not tried: tile mode, Windows, Edge, a real OAR region.

### 06/12/2026: sculpted prims drawn upside down (batch 1.15.15)

- **Fixed**: convoar writes the `v` texture coordinate of sculpted prims (sculpt types 1 to 4: sphere, torus, plane, cylinder) upside down, so trees, palms, grass and flowers built as sculpts came out with their crown or leaves upside down in the GLB (measured: rendered in plain three.js, without the page's code, the GLB is already upside down; ordinary prims and meshes are correct). `oar2glb.py` now flips `v` (`1 - v`) of these prims after the conversion (`flip_sculpt_v`): each sculpted mesh gets its own vertices (convoar's vertex buffer is shared by all the meshes and is not modified), ordinary prims and meshes are untouched, a mesh shared with a non-sculpted prim is left as is (message), and the GLB gets `asset.extras.sculptV` (number of meshes flipped) so that a processed GLB is never flipped twice. The `.bin` files are read through memory mapping, never loaded whole.
- **Measured here** (real conversion with convoar under Mono, then the GLB rendered in plain three.js): a dead tree built on a sculpted cylinder (16 sculpted meshes flipped in that region), and the palms of a beach region (sculpted planes, 103 sculpted meshes flipped): before, upside down; after, upright. The GLB grows by the duplicated vertices of the sculpted meshes (+3.5 MB on a 12.9 MB palm region, measured); the old shared vertices stay in the file.
- **Added**: `tests/sculpt_v.py` (synthetic glTF and OAR, no convoar: recognition of sculpts, `v` flipped and nothing else changed, ordinary prim untouched, shared mesh refused, no second flip, unreadable mesh left as is).
- **To know**: GLBs already converted must be converted again (the fix is made at conversion), and the sites or tiles made from them too. Sculpt types 1 and 2 are flipped like the others, but none was seen rendered. Not tried: Windows, and the page itself on a region converted again.

### 06/12/2026: spotlight documents (batch 1.15.14)

- **Done**: `MANUAL.md` § 5.25 (spotlight: keys, `--ambient`, four at most, sweep, body, light rendering, viewer placement and card, editor, limits, tests) and § 7.45 ("Spotlights" box); `REFERENCE_JSON.md` § 11.3 (`ambient`) and § 11.4 (`light`, `color`, `intensity`, `range`, `angle`, `aim`, `sweep`, `speed`, `loop`, examples); `INDEX.md`; `docs/samples/` examples (two spotlights in `region.zones.sample.json`, `ambient` in `region.config.sample.json`) and their `README`. French and English.
- **Fixed**: `tests/samples.py` had been failing since 1.15.8 (two checks: the configuration example lacked `ambient`, the zones example did not have a zone of each kind, `light` included); it passes, with 19 zones in the example (18 in the public profile). It had not been run with batches 1.15.8 to 1.15.13.
- **Still to do**: German, Spanish and Italian translations of the viewer card (the keys fall back to English); `--zone-cone` help: only to revisit if the markers change; `SIMPLE_PROCEDURES.md` (no step-by-step procedure for spotlights).

### 06/12/2026: spotlight sweep (batch 1.15.13)

- **Request** (Klaatou): a spotlight whose source stays fixed and whose aim point moves, coordinates as `[x,y,z]`.
- **Done** (zone file, `src/gen_tpl.py` and `src/core.js`, mirrored): three keys for a `light` zone: **`sweep`** (2 to 64 points `[x, y, z]`; beyond 64 or invalid points: ignored; fewer than 2 valid points: no sweep), **`speed`** (m/s, 0.05 to 50, default 2) and **`loop`** (`"pingpong"`, back and forth, the default; or `"cycle"`: back from the last point to the first). Default values are never written. With a sweep, `aim` is no longer used (it is still read if the sweep is removed).
- **Done** (`src/core.js`): the aim point is computed from the `Date.now()` clock: all visitors see the same sweep at the same moment (give or take their clocks). Updated at most 30 times a second, and only for lit spotlights (the four nearest) and visible bodies within `zoneInfoDist`: a region whose sweeps are far or off does not force continuous drawing. The spotlight body follows the aim point. `viewer.lightAim(id, t)` API for tests.
- **Done** (`src/viewer_tpl.html`): spotlight card: "Sweep" text box (one `[x, y, z]` point per line), "Add the last point touched" button (if the spotlight has no sweep yet, its current aim point becomes the first point), "Clear the sweep", speed, end of path. The editor does not move: it shows the path (yellow line, closed for a loop, diamond at each point) and the beam towards the first point.
- **Tried here** (Chromium, software rendering): `tests/zone_light.py` (Python / JavaScript mirror of the sweep: limits, 64 points, invalid points; aim point computed at given instants, back and forth and loop; aim point and body moving in the page; viewer card). **Not tried here**: Edge, Windows, the effect on a small laptop (frame-rate cost).
- **Still to do**: documents (`REFERENCE_JSON.md`, manual, German, Spanish and Italian translations of the card, `--zone-cone` help with the documents).

### 06/12/2026: spotlight bodies, simplified, with a checkbox in Settings (batch 1.15.12)

- **Request** (Klaatou): the spotlight body does not have to take the colour of the light (a grey or black cylinder is enough), and the toggle must not be the T key of the portal cones: a checkbox in Settings.
- **Done** (`src/core.js`): the body is a **dark grey** cylinder with a light outline (visible on dark and light backgrounds); its size still follows the intensity (radius 0.08 m × square root of the intensity, at least 0.04 m). The T key no longer concerns it: it only drives the portal cones, as before.
- **Done** (`src/template.html`): **"Spotlight bodies"** checkbox in Settings, remembered like the visitor's other choices (ticked by default). It only appears if the region has `light` zones (checked when Settings is opened). In the editor the body is always shown.
- **Texts**: the T key messages, the key help and the viewer row go back to their text from before batch 1.15.11, in the five languages; new `page.opt.spotbody` line in the five languages.
- **Tried here** (Chromium, software rendering): `tests/zone_light.py` (grey colour, checkbox present only with spotlights, unticking hides the bodies, choice kept after a reload, T has no effect on them). **Not tried here**: Edge, Windows, how it looks on your screen.

### 06/12/2026: visible spotlight body (batch 1.15.11)

- **Request** (Klaatou): see where a spotlight is, with a toggle like the one for zone cones.
- **Done** (`src/core.js`): each spotlight has a **body**: a small cylinder at the origin of the light, its front face (the wider one) turned towards the aim point, in the light colour, with a dark outline (readable without relying on colour). Its size follows the intensity: the area of the front face is proportional to the intensity (radius 0.08 m × square root of the intensity, at least 0.04 m: 0.08 m at intensity 1, 0.14 m at 3, 0.36 m at 20).
- **Toggle**: the body follows the portal markers: the **T** key shows or hides them together (choice remembered, default `--zone-cone` / `--no-zone-cone`); in the zone editor it is always shown. No extra setting. Texts updated in the five languages (T key message, key help, viewer row); the long `--zone-cone` help and the documentation will follow with the documents.
- **Tried here** (Chromium, software rendering): `tests/zone_light.py` (one body per spotlight, radius by intensity, colour, orientation towards the aim point, T hides and shows again, always shown in the editor). **Not tried here**: Edge, Windows, how it looks on your screen; the body keeps a real size (no growing with distance, unlike the portal cones).

### 06/12/2026: placing and setting spotlights in the viewer (batch 1.15.10)

- **Done** (`src/viewer_tpl.html`): the **"Spotlight"** type joins the list of zones to place. **P** key while walking: the spotlight is placed 4 m above you and aims at the ground 3 m in front of you. Click in the scene (zone add button): 4 m above the point touched, which becomes the aim point. Starting value: intensity 3 (the other settings keep their defaults, so nothing extra is written to the file).
- **Done**: spotlight card in the zone list: colour, intensity, range, half-angle, aim point (x, y, z) and an "Aim at the last point touched" button; limits are reported back on input (as in the file). No heading field (meaningless for a spotlight).
- **Done** (`src/core.js`): in the editor the beam is visible: a yellow wireframe cone **as long as the range**, a yellow line and diamond at the aim point. An aim point further than the range shows at once: the diamond sticks out of the cone, so nothing is lit there (the "why aim at what the range does not reach" question).
- **Tried here** (Chromium, software rendering): `tests/zone_light.py` (type in the list, placing with P, placing by click, card fields, limits reported back, export identical to the zone file). **Not tried here**: Edge, Windows, how the cone looks on your screen.
- **Still to do**: spotlight movement (next batch); documents (`REFERENCE_JSON.md`, manual, translations).

### 06/12/2026: "Spotlights" checkbox of the Quality box (batch 1.15.9)

- **Finding** (Klaatou): the spotlights of the `light` zone did not show; cause: "Light rendering" was on, and it switched them off (batch 1.15.8). Edge is deliberately left in software rendering, so the page often ends up in light rendering.
- **Done** (`src/template.html`): a new `spots` setting in the light-rendering state (`LIGHT.st`), remembered per region in the browser with the others. Default: on outside light rendering, **off in light rendering** (as before); the **"Spotlights"** checkbox of the Quality box turns them on or off in both cases. Ticking or unticking "Light rendering" (or the preset button) puts the checkbox back to the default of the chosen mode. The checkbox exists only if the region has at least one `light` zone (`viewer.lightCount()`, `src/core.js`): a region without spotlights sees the same box as before.
- **Tried here** (Chromium, software rendering): `tests/zone_light.py` (checkbox present only with spotlights, unticked and spotlights at 0 in light rendering, ticked: on, unticked: off, value kept after a reload, light-rendering toggle). **Not tried here**: Edge without graphics acceleration, Windows, frame-rate cost on a small laptop.
- **Still to update**: documents (`REFERENCE_JSON.md`, manual, translations); placing spotlights in the viewer; spotlight movement.

### 05/12/2026: `light` zone (spotlight) and `ambient` setting (batch 1.15.8)

- **Request from Klaatou**: place spotlights in a region (step 1: fixed spotlights; moving spotlights and drivable vehicles come next).
- **`light` zone** (file format: `"light": true`, position `x`, `y`, `z` or `pos`): `color` (`#rrggbb`, default `#ffffff`), `intensity` (0.05 to 20, default 1), `range` (metres, 1 to 200, default 20), `angle` (cone half-angle in **degrees**, 5 to 89, default 35), `aim` (target point `[x, y, z]`, default: straight down). A default value is never written. A spotlight carries no action (message "cannot be combined") and has no `radius`, `cone` or `showName`. Python (`zone_in`, `zone_out`, `clean_zones`) and JavaScript (`zoneIn`, `zoneOut`, `cleanZone`) mirrors; internal keys `lcol`, `lint`, `lrng`, `lang`, `laim`.
- **Rendering** (`src/core.js`, `lightsBuild`, `lightTick`): a **fixed** set of spotlights (`THREE.SpotLight`), as many as there are `light` zones with **at most 4**; three.js recompiles every material when the number of lights changes, so that number never changes after the zones are loaded. Every 250 ms the spotlights are reassigned to the zones nearest to the visitor; the others stay at intensity 0. Switched off by **Light rendering** (internal key `spots`). Physical intensity: `intensity` x 60 candelas, inverse-square falloff.
- **`ambient`** (0 to 1, default 1: region unchanged): multiplies the base lighting (ambient, two suns, hemisphere). Option `--ambient`, `ambient` key of `NOM.config.json`, viewer row (carried to the seven places), `AMBIENT` constant of the exported script. A darker region makes the spotlights stand out.
- **Viewer**: the `light` type is read, reread and rewritten without loss (type name in the zone list); **placing and editing a spotlight in the viewer is batch 1.15.9** (not yet).
- **Tried here** (Chromium, software rendering): `tests/zone_light.py` (Python / JavaScript mirror, defaults, round trip, pixels with and without a spotlight, `ambient`, fixed number of spotlights, assignment to the nearest). **Not tried here**: Edge without graphics acceleration, Windows, a real graphics card, frame-rate cost on a small laptop.
- **Still to update**: documents (`REFERENCE_JSON.md`, manual, translations): batch 1.15.10; spotlight movement: next batch.

### 05/12/2026: `chat_heures` and `mod_page` / `mod_rate`: waits (batch 1.15.7)

- **Finding** (CI job 102): `chat_heures` (grip without effect, nothing stored) and `mod_page` ("with #mod: the button appears") red; the other 168 tests green.
- **`chat_heures`**: the `#fade` layer wait of batch 1.15.2 was not in `main`: `tests/chat_heures.py` had not been added to the commit (only the documentation was); it is added with this batch. The black `#fade` layer (`src/template.html:175-176`) takes the mouse while active: recorded here, `elementFromPoint` on the grip returns `fade` at failure.
- **`mod_page`, `mod_rate`**: `modBtn` is computed once 1.5 s after start then every 5 s (`src/template.html:2886-2890`); the tests allowed only 2.2 s after "online". Five "the button appears" checks now wait up to 12 s; the "no button" checks keep their delay. So the button may appear up to 5 s after connecting: page behaviour unchanged.
- **Tried here**: `chat_heures` 1 failure in 6 before, 14 passes out of 14 after; `mod_page` passes; the `mod_page` failure was not reproduced, the diagnosis comes from the code.
- **Files**: `tests/mod_page.py`, `tests/mod_rate.py`, `VERSION`, documents. No page code and no `dist\` change.

### 05/12/2026: `fusion`: cause found, the landing circle (batch 1.15.6)

- **Finding** (CI jobs 99 and 101, my machine, Klaatou's): "undo the merge live" counts 39 draw calls instead of 43. The batch 1.15.5 record, taken on a real failure at Klaatou's, names the 4 missing calls: `Mesh [MeshBasicMaterial] geo=RingGeometry par=Group`, with no zone, projected to the image centre.
- **Cause** (`src/core.js`): these are the two rings of the global view's landing circle (`landing`, 3807-3813), each drawn in two passes (transparent double-sided material), so 4 calls. `landing.visible` is only updated by `landingTick`, called on every page frame (3834-3836 and 3893): it equals `!walking`. The test ends its walk with `walkStop()` then measures at once, with a manual render; if no page frame runs in between (slow machine, loaded software rendering), the circle is still hidden. The page behaviour is right: the circle appears on the next frame. It was a race in the test, not a defect of the undo.
- **Proof** (here, two identical runs): after a walk, `walkStop()` and the render in the same JavaScript block give 16 calls; two frames later, 20 (merged page), exactly 4 more.
- **Fix** (test only): the test waits for two page frames after undoing the merge and placing the camera, before counting.
- **Tried here**: the experiment above, `fusion` six times in a row without failure, `verif_trad` at 0 errors; patch run twice (the second refuses without changing anything), Python 3.11. No page code and no `dist\` change. Not tried: Windows, Edge.
- **Class of defect**: `fusion` is the only test that counts draw calls; other measures right after a view change were not read.
- **Files**: `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG.

### 05/12/2026: `fusion` diagnostic, third step (batch 1.15.5)

- **Finding** (CI, job 101, commit of batch 1.15.3): `fusion` still fails (43 calls at the start, 39 right after undoing the merge), but the batch 1.15.3 record is useful: the missing objects are exactly 4 unnamed `Mesh [MeshBasicMaterial]`, and none is added. They are objects created by the page, not elements of the merged model. A failure reproduced here with a first version of this record shows they are **not** zone markers (`marker` and zone empty): all 4 project exactly to the image centre, at depth 1 (`ndc` 0; 0; 1), with `frustumCulled` on. This remains to be confirmed; this batch adds the geometry type and the parent to name them.
- **Change** (test only): every recorded draw call now carries the marker kind (`userData.marker`), the parent zone id, the on-screen position (normalized coordinates), the `frustumCulled` flag, the geometry type and the parent; the test also prints the camera's field of view, aspect, window and canvas, at the start and after. The next failure will name the 4 objects. This batch fixes nothing.
- **Tried here**: `fusion` passes (two runs), the list has as many items as calls; `verif_trad` at 0 errors; patch run twice (the second refuses without changing anything), Python 3.11. No page code and no `dist\` change. Not tried: Windows, Edge.
- **Files**: `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG.

### 05/12/2026: `v33`: the five completion visitors must not go silent (batch 1.15.4)

- **Finding** (CI, job 100, commit of batch 1.15.1): `v33` fails at "@Bo: list of 3 nicknames (Bob, Bobby, Boris)": the list only has Bob, and `getPresence().peers` gives only `['Bob']`. This test had passed in jobs 98 and 99; nothing in that batch touches it.
- **Cause** (`src/presence_server.py`, `idle_walker`, `--idle-walk` setting, 3 minutes by default): a walker with no position for 3 minutes goes silent and the server broadcasts `leave`; `walk0` starts at connection. The test connects Bobby, Boris, Carl, Cora and Dan with a bare `hello` (no position) then spends 3 minutes on other checks before the completion: on a slow machine the five are removed from Alice's list, leaving only Bob, a real page that sends its position. Reproduced here identically with `--idle-walk 0.1` (same message, `['Bob']`); the whole test takes 3 min 46 s here.
- **Fix** (test only): the server of this section is started with `--idle-walk 0`. No other check in `v33` depends on going silent (it has its own tests, `promeneur_muet`). Here `v33` passes in full (4 min 19 s).
- **Tried here**: full `v33` with the fix, and the failure reproduced without it; `verif_trad` at 0 errors; patch run twice (the second refuses without changing anything), Python 3.11. No page code and no `dist\` change. Not tried: Windows, Edge.
- **Still to do**: other tests connect clients that only send `hello` (about thirty files); only those lasting more than 3 minutes are exposed; I did not read them one by one.
- **Files**: `tests/v33.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG.

### 05/12/2026: `fusion` diagnostic, continued (batch 1.15.3)

- **Finding**: run at Klaatou's after batch 1.15.2, `fusion` fails ("we get 43 calls back": 39) and both difference lists are empty: the same objects are drawn before and after undoing the merge. The `onBeforeRender` record only saw 41 of the 43 calls, and two measures taken at two different renders are not enough.
- **Change** (test only): the test records every real draw call by wrapping the engine's `renderBufferDirect` during a render (object name, material type, group), **in the same render as the call counter**. On failure it prints the calls and the list at the start and after, then the calls from the start that are missing or added. No cause is known yet: this batch fixes nothing.
- **Tried here**: `fusion` (passes), the list has as many items as calls, and a trial where an object is hidden by hand does print its name; `dist_a_jour`, `verif_trad` at 0 errors; patch run twice (the second refuses without changing anything), Python 3.11. No page code and no `dist\` change. Not tried: Windows, Edge.
- **Files**: `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG.

### 05/12/2026: `chat_heures` (`#fade` layer) and `fusion` diagnostic (batch 1.15.2)

- **Finding** (CI, job 99, 170 tests): two more red tests than job 98, `chat_heures` and `fusion`, with no code change between the two jobs.
- **`chat_heures`**: the black `#fade` layer (`src/template.html`, full screen, `pointer-events: auto` while it has the `on` class) covers the page for a moment at load. The test grabbed the chat handle with the mouse right after a reload: the click landed on `#fade` and the size was neither changed nor kept. Reproduced here 2 times out of 4, with `document.elementFromPoint` answering `fade`. The test now waits until `#fade` no longer has the `on` class before grabbing the handle; the page does not change.
- **`fusion`**: "undo the merge live" counted 39 draw calls instead of 43, once in two jobs; the test passes here 11 times out of 11, even with six runs in parallel. **Cause not found, no fix.** The test now records the list of objects actually drawn (name and vertex count, through `onBeforeRender`) at the start and after undoing the merge (the list has 41 objects for 43 calls: two calls escape `onBeforeRender`, not identified) and, on failure, prints those that are missing or added: the next failure will say which.
- **Tried here**: `chat_heures` (8 passes out of 8; the old test failed 2 times out of 4), `fusion`, `zone_cast`, `dist_a_jour`, `verif_trad` at 0 errors; patch run twice (the second refuses without changing anything), Python 3.11. No page code and no `dist\` change. Not tried: Windows, Edge.
- **Still to do**: the other tests that click the mouse at coordinates right after a load may have the same defect; I did not read them one by one.
- **Files**: `tests/chat_heures.py`, `tests/fusion.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG.

### 05/12/2026: `voix_proches` back to green (batch 1.15.1)

- **Finding** (CI, jobs 98 and 99, 170 tests): `voix_proches` red; the log says `Ben — voice unknown (your voice is off)` while the test expected "voix inactive".
- **Cause**: my batch 1.14.32 made the Voice window say "voice unknown" when Klaatou's voice is off (`src/template.html`, Voice window: `page.vc.st.idle` only if his voice is open, `page.vc.st.unknown` otherwise); I had not re-run this test. The page code is right, the test was out of date.
- **Fix** (test only): the window must say "voice unknown" when the local visitor's voice is off; a new check verifies "voice inactive" when it is open and the other visitor has no voice link (text `page.vc.st.idle`, which no test checked any more).
- **Tried here**: `voix_proches` and `voix_page` green, `verif_trad` at 0 errors; patch run twice (the second refuses without changing anything), Python 3.11. No page code and no `dist\` change. Not tried: Windows, Edge, real voice.
- **Files**: `tests/voix_proches.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG.

## 1.15.0 (05/12/2026)

### 05/12/2026: release 1.15.0: avatar shapes, shared playlist and live DJ, "Quality" box, chat times, refined voice

- **Release**: 1.15.0 (05/12/2026), decided by Klaatou, gathers the batches 1.14.1 to 1.14.38 (described below, under this same heading). The minor number goes up: features were added since 1.14.0. This batch only changes `VERSION` and the documents (manual title, overview, histories, this log); `dist\` and `VERSIONS.json` are unchanged.
- **Numbers per built file**: `diag_carte.py`, `extraire_batiments.py`, `iar2oar.py`, `oars2site.py`, `web3d_gui.py` 1.14.3; `glb2tiles.py`, `oar2glb.py` 1.14.8; `presence_server.py` 1.14.34; `carte.html`, `glb-viewer.html`, `glb2html.py`, `index.html` 1.14.36. **`presence_server.py` changes** (1.13.67 to 1.14.34): hosts must replace it to get the shared playlist, the per-room keys and the avatar shape seen by the others.
- **Tried by Klaatou**: the avatar shape choice through batches 1.14.34 to 1.14.36 (his remarks changed the drawing and the layout), the page copied to the demo and the presence server updated on his virtual machine (04/12/2026). **Not tried here** (Linux sandbox, Chromium software rendering): Windows, Edge, Firefox, Safari, a real touch screen, voice with real microphones, rendering without a graphics card, the gain of merging elements on a real graphics card.
- **Known documentation debt**: nothing blocking; the help (H) has no line for the new voice and box features (none of its lines is wrong); `REPRISE.md` is behind `main`. The Italian, German and Spanish translations are Claude's, not reviewed by native speakers.
- **GitHub release notes** (to attach: `galerie-photos.zip`, `region-simple.zip` and `salle-concert.zip`, rebuilt by `python fabriquer_paquets.py` after `VERSION` goes to 1.15.0), English then French:

  > **Web_3d 1.15.0: choose your avatar's shape, shared playlist with a live DJ, a "Quality" box and chat times**
  >
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead. **Presence server hosts**: replace `presence_server.py` (now 1.14.34) to get the shared playlist, one room key per room and the avatar shapes seen by the others.
  >
  > ### What's new
  >
  > **1. Avatar shapes**
  >
  > - In Settings, each visitor picks a **male or female** variant and one of four shapes shown as thumbnails: the pin (default, as before), a humanoid, a robot and a soft animal. The chosen one is marked by a thick frame and a star, so colour is never the only clue. The shapes are drawn by the page itself (no file), take the chosen colour, and arms and legs swing as the visitor walks.
  > - The other visitors see your shape if the presence server is up to date; with an old server they see a pin.
  >
  > **2. Shared playlist and live DJ**
  >
  > - An audio zone can play a **shared playlist** (`sync`): everyone in the room hears the same track at the same moment. The DJ can start a **live** (`live`) from the Voice window, with a pause, a fade of the playlist and a remote file at a fixed address. `regie.py` chains the tracks of a local folder as a live, and `--audio-list` writes the track durations.
  >
  > **3. "Quality" box**
  >
  > - A box under "Settings" groups **High resolution**, **Light rendering** and **Merging of elements** (`--merge-static`, off by default): the page merges at load the opaque elements that share a material, which cuts the draw calls without changing the picture. A line shows the draw calls, the triangles and the frames per second. Settings no longer runs off the screen.
  >
  > **4. Chat**
  >
  > - Each message has its **time** (tooltip, and a "Times" button that shows it before the line), and a handle at the top left of the chat block widens it.
  >
  > **5. Voice**
  >
  > - The Voice button turns **red**, preceded by a dot, when your microphone is open. The room key is kept **per room** and shared by the Visits, Voice, DJ and Moderation windows; a nearby visitor shows "voice unknown" when your own voice is off; the floor list only offers visitors who can be given it; the Moderation window no longer refreshes all the time. `--visits-keys-note` writes the room keys to a file on the server host (with the risk that implies).
  >
  > **6. Addresses and volume**
  >
  > - Pasting an address with `#pos=` in the address bar moves your avatar. The volume tooltip of radios, music and videos is rewritten.
  >
  > **7. Protecting a region's content**
  >
  > - `--copyright TEXT` writes a rights notice into the GLB (invisible to the visitor; it follows the file if copied). A new threat model document says what Web_3d does and does not protect.
  >
  > **8. Languages**
  >
  > - The new texts of the page, the viewer and the Python tools exist in English, French, Italian, German and Spanish (Italian, German and Spanish are Claude's translations, not reviewed by native speakers: corrections welcome).

  > **Web_3d 1.15.0 : choisir la forme de son avatar, playlist commune avec DJ en direct, cartouche « Qualité » et heures du chat**
  >
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier. **Hébergeurs du serveur de présence** : remplacer `presence_server.py` (maintenant 1.14.34) pour avoir la playlist commune, une clé par salon et les formes d'avatar vues par les autres.
  >
  > ### Nouveautés
  >
  > **1. Formes d'avatar**
  >
  > - Dans Réglages, chaque visiteur choisit une variante **masculine ou féminine** et l'une de quatre formes présentées en vignettes : la quille (par défaut, comme avant), un humanoïde, un robot et un animal doux. La forme choisie est repérée par un cadre épais et une étoile : la couleur n'est jamais le seul repère. Les formes sont dessinées par la page elle-même (aucun fichier), prennent la couleur choisie, et les bras et les jambes se balancent quand le visiteur marche.
  > - Les autres visiteurs voient votre forme si le serveur de présence est à jour ; avec un ancien serveur, ils voient une quille.
  >
  > **2. Playlist commune et DJ en direct**
  >
  > - Une zone audio peut jouer une **playlist commune** (`sync`) : tout le salon entend la même piste au même moment. Le DJ peut lancer un **direct** (`live`) depuis la fenêtre Voix, avec une pause, une atténuation de la playlist et un fichier distant à adresse fixe. `regie.py` enchaîne les morceaux d'un dossier local comme direct, et `--audio-list` écrit les durées des pistes.
  >
  > **3. Cartouche « Qualité »**
  >
  > - Un cartouche sous « Réglages » regroupe **Haute résolution**, **Rendu léger** et **Fusion des éléments** (`--merge-static`, désactivée par défaut) : la page fusionne au chargement les éléments opaques qui partagent une matière, ce qui réduit les appels de dessin sans changer l'image. Une ligne donne les appels de dessin, les triangles et les images par seconde. Réglages ne dépasse plus de l'écran.
  >
  > **4. Chat**
  >
  > - Chaque message a son **heure** (bulle, et un bouton « Heures » qui l'affiche devant la ligne), et une poignée en haut à gauche du bloc de chat l'agrandit.
  >
  > **5. Voix**
  >
  > - Le bouton Voix devient **rouge**, précédé d'un point, quand votre micro est ouvert. La clé du salon est retenue **par salon** et partagée par les fenêtres Visites, Voix, DJ et Modération ; un visiteur proche est « voix inconnue » quand votre voix est coupée ; la liste de la parole ne propose que les visiteurs possibles ; la fenêtre Modération ne se rafraîchit plus en permanence. `--visits-keys-note` écrit les clés des salons dans un fichier chez l'hébergeur du serveur (avec le risque que cela suppose).
  >
  > **6. Adresses et volume**
  >
  > - Coller dans la barre d'adresse une adresse avec `#pos=` déplace votre avatar. La bulle du volume des radios, de la musique et des vidéos est réécrite.
  >
  > **7. Protéger le contenu d'une région**
  >
  > - `--copyright TEXTE` écrit une mention de droits dans le GLB (invisible pour le visiteur ; elle suit le fichier s'il est copié). Un nouveau modèle de menace dit ce que Web_3d protège et ne protège pas.
  >
  > **8. Langues**
  >
  > - Les nouveaux textes de la page, du viewer et des outils Python existent en anglais, français, italien, allemand et espagnol (l'italien, l'allemand et l'espagnol sont des traductions de Claude, non relues par des locuteurs natifs : corrections bienvenues).

### 05/12/2026: late documents (batch 1.14.38)

- **Request from Klaatou**: finish the documents before the 1.15.0 release.
- **Done** (documents only): `HISTORIQUE.md` and `HISTORY.md`: one line per batch, from 1.14.22 to 1.14.38; manual EN and FR: § 7.45 (details on the "Quality" box from batches 1.14.24 to 1.14.30: "Light rendering" and merging, tooltips, measurement line, Settings within the screen height) and § 7.67 (Voice button red preceded by a dot, private voice and speaker mode explanations as tooltips). Klaatou's initials, written by mistake in the entries of batches 1.14.22 and 1.14.23, are replaced by his name.
- **Not touched**: the help (H) does not change, none of its lines became wrong (the Voice button is described there without a colour).

### 04/12/2026: documents of batches 1.14.34 to 1.14.36 (batch 1.14.37)

- **Request from Klaatou**: update the documents for the avatar shape choice, then prepare a published release.
- **Done** (documents only): manual EN and FR: new § 7.69 (avatar shape: row of four thumbnails, male or female variant, thick frame and star marker, animated walking, `av` field from 0 to 7 in `hello`, `welcome`, `join` and the `{"t":"av"}` message, compatibility, what was tried and not tried) and a pointer from § 7.29; `PROCEDURES.md` EN and FR (troubleshooting line: others see me as a pin); `README.md` and `README.fr.md` (avatar colour and shape).
- **Late**: `HISTORIQUE.md` and `HISTORY.md` stop before batch 1.14.22; the manual (§ 7.45 and the rest of the Voice window) and the help (H) do not yet describe batches 1.14.24 to 1.14.30.

### 04/12/2026: row of four thumbnails to choose the shape (batch 1.14.36)

- **Request from Klaatou**: see all the possible choices at once instead of a single thumbnail, with a mark on the chosen one.
- **Done**: in Settings, the variant (male or female) is chosen in the list, then the type in a row of four clickable thumbnails (pin, humanoid, robot, soft animal) in the chosen variant and color. The chosen type is marked by a thick frame and a star before its name, so it does not depend on color. The row is redrawn when the variant or the color changes; if the browser cannot draw the thumbnails (no WebGL), the four names stay clickable. The four thumbnails are drawn with a single separate renderer, released at once. The type list and the single thumbnail of batch 1.14.35 go away.
- **Tests**: `tests/avatars_page.py`: four different thumbnails, mark (frame and star), row redrawn with the variant and the color, click on a thumbnail.

### 04/12/2026: thumbnail of the chosen avatar, soft animal without a "mouth" (batch 1.14.35)

- **Request from Klaatou**: see a thumbnail of the chosen model; the soft animal has a light belly that looks like its mouth.
- **Done**: in Settings, under the two shape lists, a thumbnail of the chosen avatar, seen from three quarters in the chosen color (or the one picked by the server); it is redrawn at each change of shape or color, and stays hidden if the browser cannot draw it (no WebGL). It is drawn by a separate renderer released at once: no extra WebGL context stays open. The soft animal no longer has a light patch under the muzzle; a small round tail in the chosen color replaces it (seen from behind).
- **Tests**: `tests/avatars_page.py`: thumbnail present, not empty, different for each shape and color; no light patch on the animal.

### 04/12/2026: avatar type choice (batch 1.14.34)

- **Request from Klaatou**: offer a few avatars prettier than the pin, male or female, with a small nose for the humanoids.
- **Done**: four types drawn by the page itself (no file): pin (default, the earlier shapes; female: cap and pigtails), humanoid (small nose, long hair down the back for the female), robot (visor, bow for the female) and soft animal (ears, light belly). Chosen in Settings next to the color (type, then male or female), remembered in the browser. The chosen color tints the body or the clothes; the diamond above the head and the name do not move, so spotting someone still does not depend on color. Arms and legs of humanoids and robots swing while the visitor walks (speed actually covered, other visitors included); the animal makes small bounces.
- **Presence server**: field `av` (integer 0 to 7: type x 2 + variant) in `hello`, message `{t:'av'}` to change during a connection (at most one every 0.2 s, invalid value ignored), relayed like the color; the field appears in `welcome` and `join` only when it is not 0. An older client or server simply ignores the field: the visitor shows as a pin.
- **Tests**: `tests/avatars_page.py` (the 8 shapes, heights of name, bubble and diamond unchanged, color, live change between two pages, older server) and `tests/avatars_serveur.py` (field validation, rate limit, compatibility).
- **Later**: manual, help (H) and protocol table.

### 04/12/2026: documents of batch 1.14.32 (batch 1.14.33)

- **Request from Klaatou**: update the documents of batch 1.14.32, with no example file name for the keys (the name is the host's choice).
- **Done** (documents only): manual FR and EN: § 7.67 (key kept per room and shared with Visits, DJ and Moderation, "voice unknown (your voice is off)", "Give the floor" list with the 1.14.31 case), § 7.68 (key reused, list asked again only when the window opens, after an action, at the "Refresh" button and when a visitor arrives or leaves), § 10.3 (`--visits-keys-note` option: finding the key again, with its risk), § 10.4 (shared key) and the "What the page keeps in the browser" line; `PROCEDURES.md` item 6; `CREATORS.md`; threat model (keys file in clear).
- **Late**: `HISTORIQUE.md` and `HISTORY.md` stop before batch 1.14.22; the manual (§ 7.45 and the rest of the Voice window) and the help (H) do not yet describe batches 1.14.24 to 1.14.30.

### 04/12/2026: room key kept per room, "voice unknown", Moderation without constant refresh, keys written on request (batch 1.14.32)

- **Request from Klaatou**: the key typed in the Visits window was not reused by Voice, DJ and Moderation; the Voice window said "voice inactive" about a nearby visitor while one's own voice was off (screenshot of 04/12/2026); the Moderation window asked for the list every 5 s; finding again the key created by `visits-key ROOM`, which the server cannot give back (it only keeps its fingerprint).
- **Done** (`src/template.html`, `src/presence_server.py`, `src/i18n/*.json`): (1) the room key is kept **per room** in the same place as the visits journal key (`glb2html_visits_ROOM`) for Visits, Voice, DJ and Moderation; the old single slot (`web3d.vkey`) is no longer read and is erased at the next entry (the key has to be typed once more); the Moderation button therefore also appears once a key has been accepted by Visits; (2) with one's own voice off, a nearby visitor is "voice unknown (your voice is off)" in the nearby list and in "Give the floor" (the page ignores the others' announcements while its own voice is off); with the voice on, the 1.14.31 behaviour is unchanged; key `page.vc.st.unknown` in five languages; (3) the Moderation window asks for the list when it opens, after each action, at the "Refresh" button and when the room's visitors change (the check every 5 s is local: no message while nothing changes); (4) presence server option `--visits-keys-note FILE` (empty by default: nothing is written): each `visits-key ROOM` also writes the date, the room and the key **in clear** into this file (created as 0600 on Linux), removal (`off`) notes "key removed" there; messages `py.presence.vkey.note`, `py.presence.vkey.note.err`, `py.presence.vkey.note.off` and `py.presence.help.visits_keys_note` in five languages. The VM's presence server has to be replaced for (4).
- **Risk of (4)**: the file gives moderation, the floor and the DJ of the room to whoever reads it; keep it on the server machine, out of the repository and out of shared backups.
- Tests: `tests/mod_page.py` and `tests/mod_rate.py` (new slot, old one ignored, another room's key ignored, no list request in 12 s without change, list asked again when a visitor arrives), `tests/voix_page.py` (voice unknown), `tests/console.py` (keys file).

### 04/12/2026: Voice window, the speaker list only offers possible visitors (batch 1.14.31)

- **Request from Klaatou**: the 1.14.28 block was only visible in the button's bubble; better to list only the visitors who can be given the floor.
- **Done**: the "Speaker mode" list no longer shows a visitor in range whose voice is inactive (no voice link while yours is on); a distant visitor stays listed, as his voice cannot be known from here. The disabled button and its bubble (`page.vc.sp.give.off`, five languages) are gone. The "Private voice" list does not change: the invitation turns voice on for whoever accepts.
- Test: `tests/voix_page.py` (the 1.14.28 check is adapted: the visitor without voice now has a single line, the private voice one).

### 04/12/2026: Settings no longer overflows the screen with the Quality panel (batch 1.14.30)

- **Finding**: CI run no. 85 was red on `v42` ("Settings fits in the screen height"), a failure present since batch 1.14.22.
- **Cause**: the Settings panel's maximum height was `calc(100vh - 60px)`, computed as if it directly followed the button; the Quality panel is inserted between the two (`insertBefore(q, optsPanel)`). With a 700 px window the panel started at 186 px and ended at 826 px: the bottom of Settings left the screen and was unreachable (fixed window). Visible on short screens; the test was right, the code was wrong.
- **Done**: `#opts` becomes a column capped at the screen height (button, Quality panel, Settings panel); the Settings panel takes the remaining room and scrolls inside; the button, the Quality panel and the window stack keep their size; the button stays right-aligned. No test changed: `v42` already checks this.
- No i18n key.

### 04/12/2026: Voice button turns red while the microphone is open (batch 1.14.29)

- **Request from Klaatou**: the "Voice" button should also show that the microphone is open (X key or "Microphone always open"), by turning red instead of only black.
- **Done**: while voice only listens, the button stays black; with the microphone open (X key, Talk button or the always-open box) it turns **red, preceded by a dot** (the dot keeps the information from relying on colour alone). The button stays black when the microphone is open but muted (speaker with the audience's microphones cut, a DJ live in range), since nothing is transmitted then.
- Test: `tests/voix_page.py` (check added: class, colour and dot). No i18n key.

### 04/12/2026: Voice window, "Give the floor" disabled for a visitor without voice (batch 1.14.28)

- **Finding from Klaatou**: the floor could be given to a visitor whose voice was not turned on.
- **Cause**: the list offered every visitor of the region (`others`), and the presence server accepts any visitor of the room: it does not know who has voice on, that information only exists in the voice links between browsers.
- **Done**: when your voice is on, the "Give the floor" button is disabled for a visitor in range whom the window shows as "voice inactive" (no voice link); its bubble (`page.vc.sp.give.off`, five languages) says so. A distant visitor is still offered: his voice cannot be known from here. The "Private voice" button is still offered for everyone: the invitation turns voice on for whoever accepts.
- Test: `tests/voix_page.py` (check added). One i18n key in the five languages, translations by Claude not reviewed by native speakers.

### 04/12/2026: "Quality" panel, frames per second move to their own line (batch 1.14.27)

- **Request from Klaatou**: the panel's measurement line ("701 draw calls · 213 k triangles · 9.8 frames/s") is too wide.
- **Done**: the last part (frames per second, or "still image") goes on its own line, in the five languages, without changing the texts (the break is made at the last "·").
- Test: `tests/fusion.py` (check added). No i18n key.

### 04/12/2026: Voice window, two explanations become bubbles (batch 1.14.26)

- **Request from Klaatou**: the private voice explanation should be the title's bubble, and the speaker mode one a bubble, rather than a permanent line of text.
- **Done**: the "Private voice" title's bubble carries the explanation (`page.vc.pv.tip`); the "To choose the speaker..." line is gone: the "Give the floor" button already had its bubble (`page.vc.sp.give.tip`, which names the visitor and recalls the room key). The `page.vc.sp.tip` key is now unused and is removed from the five languages. The "Private voice unavailable while a speaker is on" message stays displayed.
- Test: `tests/voix_page.py` (check added).

### 04/12/2026: the "Quality" panel bubbles no longer stay open after a click (batch 1.14.25)

- **Finding from Klaatou**: a panel box's bubble stays displayed after a click, even while the mouse hovers another box; two bubbles overlap.
- **Cause**: the CSS rule also opened the bubble on `:focus-within`, and the clicked box keeps the focus until it goes elsewhere.
- **Done**: the bubble opens on hover (`:hover`) or when the box has keyboard focus (`:focus-visible`), never for the focus left by a mouse click. Two separate rules: a browser too old for `:has()` only loses the keyboard bubble, not the hover one.
- Test: `tests/fusion.py` (check added: no bubble after a click, hover, Shift+Tab). No i18n key.

### 04/12/2026: unticking "Light rendering" no longer unticks merging (batch 1.14.24)

- **Finding from Klaatou** (concert region, Comet): unticking "Light rendering" also unticked "Merge elements".
- **Cause**: the box applied the whole "normal" preset, including `merge: !!C.mergeStatic`, which is `false` when the region was not generated with `--merge-static` (the "Quality" panel and the Settings box, `template.html`).
- **Done**: unticking "Light rendering" (panel or Settings) puts the resolution, the frame-rate cap, the overview-only mode and anti-aliasing back to normal, but leaves merging as it is; ticking it still turns merging on, as the bubble says. The Settings "Reset" keeps its full effect.
- **Not touched** (for Klaatou to decide): the 15 frames-per-second cap of light rendering (`fpsMax`), the bubble that stays open after a click (`:focus-within`), "High resolution" and "Light rendering" being tickable together.
- Test: `tests/fusion.py` (check added, which fails on the old code). No i18n key.

### 04/12/2026: chat message times and enlarging handle (batch 1.14.23)

- **Request from Klaatou**: get on the region page the timestamps that the saved file already holds, and be able to widen the chat block.
- **Done**: the server already sent each message's time (`ts` live, `t` in the history) and the page ignored it. Each line now carries its time: a hover bubble (full date) and a **"Times"** button under the chat that shows it in front of the line (`hh:mm`, or `jj/mm hh:mm` when not today; remembered on the device). Display is done in CSS, so copied text does not change. Without a server time, the time of reception is used.
- **Handle** ◤ at the top left of the block: dragging left and up widens the block and lengthens the log; size remembered on the device, double-click = original size; not shown on touch screens.
- No change to the presence server. Test: `tests/chat_heures.py` (8 checks). 3 i18n keys in the five languages; fr/en manuals § 7.25.

### 04/12/2026: merging of opaque objects and visitor "Quality" box (batch 1.14.22)

- **Request from Klaatou**: a visitor with a 14-year-old laptop finds the concert region slow. Reduce draw calls without changing the look or the object names.
- **Done**: `--merge-static` option / `mergeStatic` key (off by default). At load, opaque meshes sharing a material are merged in 16 m cells (frustum culling stays effective). Transparent or invisible items, zones, walk-ignored names and tiles mode are left alone. Originals stay in memory: the merge can be undone live. Click, collisions and the name table are unchanged. GLB and `oar2glb` unchanged.
- **"Quality" box** (visitor page): three settings (High resolution, Light rendering, Merge objects), hover explanations, live readout (draw calls, triangles, frames per second). Light rendering includes the merge. The first-launch "light rendering" question now also fires on measured slowness (50 ms per frame threshold).
- **Measures** (SwiftShader, 3 views): concert 3493/2017/1947 → 991/454/584 calls; PalmIsland 1469/1240/1104 → 689/622/543; hobbit 786/726/366 → 651/595/314. Gain on a real GPU not measured.
- **Touch-ups after Klaatou's trial**: the merge is also in Settings (synced with the box); a **×** in the corner of the open box removes it, and Settings > "Show the Quality box" restores it and closes Settings (choice kept by the browser, region by region). fr/en manuals: § 7.45 and the `--merge-static` option.
- Test: `tests/fusion.py` (36 checks). 16 i18n keys in the five languages; the docs stay in French and English.

### 03/12/2026: it / de / es translations of batches 1.14.12 to 1.14.19 (batch 1.14.21)

- **Request from Klaatou**: check that all the translations are up to date. The check found 45 keys present in French and English but missing from `it.json`, `de.json` and `es.json` (the shared playlist and DJ live batches): Italian, German and Spanish fell back to English.
- **Done**: the 45 keys are translated into the three languages: `page.vc.live.*` (27, the "Live playlist (DJ)" block of the Voice window), `page.music.*` (4), `viewer.zf.audio.*` (6, the `sync` and `live` fields of the viewer editor) and `py.*` (8: six presence server messages, `py.glb2html.audio.dur.miss` and `py.glb2html.nodur.help`). The `{0}` and `{1}` markers are kept. No code change.
- **Tried**: `build.py` (five files of `dist\` change), then `tests/dist_a_jour`, `i18n`, `v36_lang`, `v36_viewer_lang`, `presence_sync_dj`, `audio_durees`, `audio_dj_page`, `live_url_page`, `samples` and `renvois` green; comparison of the five languages: 2300 keys each, none missing; `verif_trad` at 0 errors on the two CHANGELOG files and the two histories.
- **Limits**: translations by Claude, not reviewed by native speakers. The messages of `tools/regie.py` are hard-coded in French, outside the language files: they are translated into no language. The on-screen display in the three languages is not tried: the texts are checked in `dist\`, not in a browser.
- **Documents**: `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.21`. After the patch: `python build.py` (`dist\index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` and `presence_server.py` change).

### 03/12/2026: origin of the concert hall's theatre, iPad trial (batch 1.14.20)

- **Request from Klaatou**: note where the salle-concert package's theatre comes from (object "TLG - ForrestTheater - RAKis Freebies 2019" in the OAR "Free House Gallery I") and the first touch trial on a real device.
- **Done**: an "Origin of the elements and licences" section in `paquets/salle-concert/README.txt` (FR and EN: the MIT licence does not cover the models or pictures, credit "RAKi's Freebies", author not identified with certainty, original licence unknown, removal on request by GitHub issue or Discord); the same note in `THIRD-PARTY.md`; manual § 7.37 (FR and EN): a trial on an iPad (Safari) by a tester, with what is still untried.
- **Tried**: re-reading of the texts; `paquets` and `renvois` tests (documents only, no code changed).
- **Limits**: the theatre's author is not identified and its licence is unknown (message sent to Outworldz on 03/12/2026, no answer so far); the origin of the pictures in `medias/` and of the DJ console is not noted; the iPad trial comes from Klaatou's account, without a capture or a log.

### 03/12/2026: the control desk sets the DJ's live aside and puts it back in pause (batch 1.14.19)

- **Request from Klaatou**: a single live zone on a folder; the control desk playing tracks behaves like a pause of the DJ's list, which then comes back "like after a pause to speak into the mic".
- **Done**: the presence server accepts `over:true` when starting a live (the running live is frozen in pause and kept in the entry, `under`) and the `restore` operation (puts the live underneath back in pause at its position, or stops if there was nothing); an insertion's expiry also brings the live underneath back. `tools/regie.py` starts its tracks as an insertion, sends `restore` at the end and on Ctrl+C; `--remplacer` keeps the old behaviour (stop at the end). Two console texts added (FR/EN). Manual (§ 5.20, § 10.28) and simple procedures (FR/EN) updated.
- **Tried**: `tests/presence_sync_dj.py` (27 checks including 11 for the insertion: set aside, `restore`, expiry, double insertion, errors), `tests/regie.py` (scenario 7: the DJ's live comes back in pause at its position; with `--remplacer` it is stopped), full regression suite (v37: known flicker, green on the second run).
- **Limits**: the return in pause was not tried end to end in a real browser with the desk; Windows, mp3, remote host not tried; if the DJ clicks Stop during the desk, everything is cleared (the live underneath too); no "Next" button (the DJ resumes at the exact position).

### 03/12/2026: DJ control desk, chaining the tracks of a local folder (batch 1.14.18)

- **Klaatou's request**: a small application that chains the tracks of a local folder as the live of a zone, alternating two files, without the DJ clicking for each track; tests are done with a simple file copy into the site folder.
- **Done**: `tools/regie.py` (command-line script, outside `dist/`): reads the folder's tracks (alphabetical order, numbers counted as numbers) and their lengths (through `glb2html.py`, no external tool); for each one, copies it into the site folder as `dj-a` or `dj-b` alternately (one single replacement, never while it plays), sends the presence server the `sync` start order with the room key, the address and the length, waits for the end of the track minus `--overlap` (1 s by default) and moves on; the next one is copied while the current one plays. Options: `--key` (or `WEB3D_KEY`, otherwise asked for without display, never written), `--loop`, `--from N`, `--dry-run`. Ctrl+C sends the live stop. It follows the DJ: pause (it waits), resume (it shifts the rest as the server does), stop or another start (it stops). After the last track, the live stops by itself and the waiting list resumes. The server did not change. Documents: manual § 5.20, `SIMPLE_PROCEDURES.md` § 15 (FR and EN).
- **Tried**: `tests/regie.py` (19 checks, real presence server: natural order, `--dry-run`, three tracks with `dj-a` / `dj-b` / `dj-a` alternation, lengths, gaps, files copied with no `.tmp` left, stop at the end of the list, wrong key, key never written, `--from`, empty folder, unreadable length, overlap out of range, Ctrl+C, DJ pause and resume, DJ stop); `live_url_page`, `renvois`, `i18n`, `dist_a_jour` green; `verif_trad` 0 errors.
- **Limits**: a small gap remains between two tracks (loading of the next one in each browser), no crossfade, the DJ's voice stays separate (speaker mode); local copy only (no SFTP); Ctrl+C not tried on Windows; `regie.py` is not in `dist/` yet (run it from `tools/`, with `dist/glb2html.py` found next to it or in `../dist`).

### 03/12/2026: DJ live with a remote file's fixed address, viewer fields (batch 1.14.17)

- **Klaatou's request**: fix a zone on the address of a remote file that the DJ replaces under the same name, to play a track now and then and go back to the waiting list; and enter `sync` and `live` in the viewer.
- **Done**: the `live` key of a music zone accepts the `http(s)://` address of a file (600 characters at most), read and written back identically by `core.js` and `gen_tpl.py` (`sync` becomes `first` if missing); a folder name containing `:` is now dropped (an ftp address no longer becomes a "folder"). In the Voice window, **Start** with nothing typed plays the zone's file: the DJ's page re-reads the file's length as it is at that moment and gives it to the server; the "Remote file" field shows the zone's address and can still be used for another file; the page does not look for a live folder for an address. Viewer: a Music zone's card has the "Shared list" field (no / from the first visitor / when the DJ starts it), "DJ live: folder, or https address of a file" and the box "Live: the DJ gives the file address when starting". Documents: manual § 5.20, `REFERENCE_JSON.md`, `SIMPLE_PROCEDURES.md` § 15 (FR and EN).
- **Tried**: `tests/live_url_page.py` (address kept by `gen_tpl.py` then `core.js`, ftp address and name with `:` dropped, `live: true` unchanged, Start with nothing typed in two Chromium tabs: length read, same clock position, LIVE line, pause, end of the file and return of the waiting list, no page errors, editor fields present in `glb-viewer.html`); `audio_dj_page`, `presence_sync*`, `audio_sync_page`, `zone_audio`, `zones_unifiees`, `gui`, `v36_viewer_lang` and the other tests green; `verif_trad` 0 errors.
- **Limits**: the viewer's editor was only checked by the presence of its fields in the page (no click in Edge); the remote file must be on a host that lets the page read its length; mp3, Windows, Edge not tried; `live` example of the salle-concert package not done.

### 03/12/2026: documents for the shared playlist and the DJ's live (batch 1.14.16)

- **Klaatou's request**: document the shared playlist, the DJ's live, pause, the remote file and ducking; fifth of five batches (documents only, no code change).
- **Done**: manual § 5.20 (durations in `playlist.json`, shared lists `sync` and `live`, the Voice window's "Live playlist (DJ)" block, pause and resume, live from a remote file and the `?v=` version, ducking, limits, tests); manual § 10.28 (`sync` message, `start` / `stop` / `pause` / `resume` operations, `syncerr` errors); `REFERENCE_JSON.md` (`sync` and `live` keys); `SIMPLE_PROCEDURES.md` § 15 ("Doing a live in three steps"); `INDEX.md` (one line); FR and EN versions.
- **Tried**: `verif_trad` (0 errors) on the five document pairs, `renvois`.
- **Still to do**: `sync` and `live` fields in the viewer's editor (code); a `live` example in the salle-concert package; mention of both in `CREATORS.md` if useful.

### 03/12/2026: the DJ starts the live from the page, pause, ducking, remote file (batch 1.14.15)

- **Klaatou's request**: the DJ must be able to start the live playlist from the page, pause it to talk, and the music must go down while he speaks in speaker mode; a second "on demand" source: the address of an mp3 on the web that the DJ feeds by renaming one of his files; fourth of five batches.
- **Done**: server: `pause` and `resume` operations of the `sync` message (room key; the position is frozen and broadcast in `pause`, on resume `t0` is shifted by the pause length, a paused live does not expire); `start` accepts `url` (http or https, 600 characters at most, refused and never truncated) with a mandatory `len`, and `v` (file version, added to the address to get past the browser cache); `syncerr` errors `url`, `len`, `none`. Page: `live: true` (zone with no live folder, the DJ gives a file address); the **Voice** window has a "Live playlist (DJ)" block (same key field as speaker mode) with, per zone, the state, a "Remote file" field, Start / Pause (Resume) / Stop; the remote file's length is read at start by the DJ's page; for a `sync: "dj"` zone, Start / Stop the waiting list. While paused, playback stops for everyone and the line says "♪ PAUSED"; radio, screens and other music zones stay muted. Ducking: while the speaker talks, zone music drops to 30% (DJ's voice in speaker mode, all zones).
- **Tried**: `tests/presence_sync_dj.py` (pause, resume, no expiry while paused, url, len, wrong key) and `tests/audio_dj_page.py` (two Chromium tabs: Voice window block, starting a remote file through the interface, same clock position, pause, frozen position, resume, ducking x0.3, stop and return of the waiting list); `presence_sync`, `audio_sync_page`, `zone_audio`, `zones_unifiees`, `presence_*`, `i18n`, `gui`, `v35`, `v36_viewer_lang`, `v37`, `samples`, `dist_a_jour` green.
- **Limits**: ducking on real voice (WebRTC) is not tried in a browser (only the `duck` function is); the remote file must be on a host that allows playback from the page (plain playback needs no CORS, reading the length may need it depending on the host); mp3 not tried in a browser; Windows and Edge not tried; the viewer's editor does not have `sync` and `live` yet.
- **Still to update**: manual (§ 5.20), `REFERENCE_JSON.md`, procedures ("a live in three steps"), salle-concert example, viewer editor; after the patch: `python build.py` (`dist/` and `VERSIONS.json` are rebuilt, to be committed).

### 03/12/2026: the page plays the shared playlist (batch 1.14.14)

- **Klaatou's request**: a permanent waiting playlist that runs for everyone at the same place, and a "live" playlist started by the DJ that mutes all other sources of its zone; the DJ is the region's creator (music hosted with the page); third of five batches. The DJ cannot start it from the page yet (next batch): the server's `sync` message is used for testing.
- **Done**: two keys for a `music` zone: **`sync`** (`true`: the waiting list starts at the first visitor who comes within range and then loops, without him; `"dj"`: it starts on the DJ's request; silence until then) and **`live`** (name of the DJ's list folder, with its `playlist.json`; makes the zone shared, `sync` becomes `true` if missing), read and written back identically by `core.js` and `gen_tpl.py`. The page keeps the gap between its clock and the server's (estimated at welcome, refined by the shortest reply to `get`) and works out the track and playback position from `t0` and the durations in `playlist.json`: a visitor who arrives later is at the same place as the others, within about 1.5 s (re-aligned every second beyond 1.2 s of gap). A running live goes in front of the waiting list; it plays once, then the waiting list resumes where the clock puts it, as if nothing had interrupted it. Within its zone's range the live mutes the radio, video screens and other music zones; outside its zone nothing changes; if the visitor unticked "Zone music", the live does not override. ⏮ ⏭ buttons are hidden for a shared list; "♪ LIVE: ..." line; "waiting for the DJ" before a `"dj"` start. With no reachable presence server (or no durations in `playlist.json`, with a message), the zone plays as before, each visitor on his own.
- **Tried**: `tests/audio_sync_page.py` (17 checks, two Chromium tabs, real `presence_server.py`: same `t0`, arrival 4 s later, nearer radio, live through the room key, radio muted inside the zone and not outside it, end of the live, waiting list back on time, stop through the key; it found a defect fixed before delivery: the radio did not resume at the end of the live); `zone_audio`, `zones_unifiees`, `zone_video_liste`, `image_diaporama`, `radio_*`, `zone_labels`, `v35`, `v36_viewer_lang`, `v37`, `gui`, `samples`, `presence_*`, `i18n` green. One isolated `zone_audio` failure (under load) did not come back in two new runs.
- **Limits**: the viewer's editor does not offer `sync` and `live` yet (they are kept when saving); without durations in `playlist.json` the zone is not shared (run `--audio-list` again on both folders); the live is set by folder, a remote file's duration will come with the DJ batch; mp3 not tried in a browser (the test Chromium lacks that decoder, tests use wav); Windows and Edge not tried.
- **Still to update**: manual (§ 5.20), `REFERENCE_JSON.md` (`sync`, `live`), procedures, example in the salle-concert package, viewer editor; after the patch: `python build.py` (`dist/` and `VERSIONS.json` are rebuilt, to be committed).

### 03/12/2026: presence server, shared playlist (batch 1.14.13)

- **Klaatou's request**: a playlist shared by all visitors, starting at the first visitor (permanent waiting list) or on the DJ's request ("live" list); second of five batches. The page does not use it yet: nothing changes for visitors.
- **Done**: `presence_server.py` keeps, per room, zone and list, the start time `t0` (server time). Message `{t:'sync', zone, list:'perm'|'live', op:'get'|'start'|'stop', key?, len?, c?}`. `get`: the permanent list is created on the first call and then keeps running without visitors (until the server stops); the reply `{t:'sync', zone, list, t0, now, c}` goes to the caller only (`off:true` if the live list does not exist); `c` is returned unchanged so the page can measure its clock offset. `start` and `stop` need the room key (the one of the visits journal and of speaker mode, same 5 refused tries per minute and per address): the whole room, spectators included, receives `{t:'sync', ...}` (`off:true` on stop); `start` on a running list restarts it. `len`: announced total length of a live (seconds); after that the server forgets it (12 h if `len` is missing). The `welcome` message carries `now` and `sync` (lists in progress). Errors `{t:'syncerr', zone, why}`: `key`, `rate`, `full` (at most 64 lists per room). Rate: one request every 0.2 s per visitor. The key is never logged; the console records starts and stops.
- **Tried**: `tests/presence_sync.py` (20 checks, real `presence_server.py`); `presence_voice`, `presence_live`, `presence_mod`, `presence_mp`, `presence_noms`, `ipv6`, `i18n`, `renvois` green. The state is in memory: restarting the server restarts the permanent list from zero.
- **Limits**: lives have no end on the server side except `len`; the time sent to everyone at `start` does not compensate for transport (a few tens of ms, the page can refine with `get` and `c`). Not tried on Windows.
- **Still to update**: manual (protocol, room key), `REFERENCE_JSON.md`, procedures, after the page and DJ button batches. After the patch: `python build.py` (`dist/` and `VERSIONS.json` are rebuilt, to be committed).

### 03/12/2026: track durations in `playlist.json` (batch 1.14.12)

- **Klaatou's request**: prepare a playlist shared by all visitors, started by the first visitor or by the DJ; the duration of every track has to be known first (first of five batches; nothing changes for visitors yet).
- **Done**: `glb2html.py --audio-list` also writes `durations` (seconds, same order as `tracks`) in `playlist.json`, read from the file headers with no external tool: wav, flac, ogg, opus, mp3 (every frame is counted when the Xing header is missing), m4a. `null` for an unreadable file or another format (raw aac, webm), with a warning that names it; the key is missing when no duration is read (list identical to the old one); new `--no-durations` option; `--video-list` and `--image-list` unchanged. The page (`audioTracks`, `core.js`) reads `durations` and returns `dur` for every track (`null` when missing or invalid); the viewer's "Update the list" button keeps the durations of the files that remain. Messages in French and in English.
- **Tried**: `tests/audio_durees.py` (WAV, and with ffmpeg flac, ogg, opus, constant bit rate, variable, no Xing header, with ID3, mono 22 kHz mp3, and m4a, all compared with ffprobe; unreadable files; `--no-durations`, `--dry-run`); `tests/audio_durees_page.py` (Chromium: valid and invalid durations, removed names, old format, list written in the zone; viewer); `zone_audio` and `i18n` green. The page test fails on the old `core.js`.
- **Limits**: an mp3's duration is that of its frames (same as ffprobe, about 0.04 s more than the duration given to the encoder); not compared with what a browser reports. A file replaced under the same name keeps its old duration if the list is redone by the viewer button: run `--audio-list` again.
- **Still to update**: manual § 5.20 (durations, `--no-durations`), `REFERENCE_JSON.md`, procedures. After the patch: `python build.py` (`docs/REFERENCE_OPTIONS.md` is rebuilt, to be committed).

### 03/12/2026: threat model, reporting channel specified (batch 1.14.11)

- **Finding**: § 7 said "write to the maintainer by private message" without saying where; GitHub has no private message between users and the repository had no reporting channel.
- **Done**: Klaatou turned on GitHub private vulnerability reporting (Security, Report a vulnerability); `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 7 names it, points to the Discord server for questions with no security stake and forbids exploitable details in a public ticket or channel.
- **Documents**: the two documents, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.11`. No code changes.

### 03/12/2026: `--copyright` described in the manual (batch 1.14.10)

- **Finding**: the `--copyright` option (batch 1.14.8) was only described in `REFERENCE_OPTIONS.md`, the threat model and the histories; the manual did not mention it (option tables of `oar2glb.py` § 3.2 and of `glb2tiles.py` § 4.1.2, commands § 3.1).
- **Done**: one `--copyright TEXT` row in each of the two tables and one command row in § 3.1, in French and in English; pointer to `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 8.
- **Documents**: `MANUEL.md` / `MANUAL.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.10`. No code changes: `python build.py` must not modify any file.

### 03/12/2026: brakes on copying the content, documented (batch 1.14.9)

- **Klaatou's request**: document the other brakes (watermark, refusing direct download), to find out whether anyone is interested and to help configure nginx or another server.
- **Done**: `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 8: a table of what is done, possible and not done (watermark, refusal by the web server, source file name in the tiles index); two configuration examples, nginx (`valid_referers`) and Caddy (`not header Referer`), **untested** and flagged as such.
- **Documents**: the two documents, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.9`. No code changes.

### 03/12/2026: rights notice in the GLBs, `--copyright` (batch 1.14.8)

- **Klaatou's request**: make copying a region harder, or at least traceable; the rights notice in the file is the first idea kept.
- **Done**: `oar2glb.py --copyright TEXT` writes the glTF `asset.copyright` field in the GLB; `glb2tiles.py` takes over the one of the source GLB in every tile and in the overview, or takes `--copyright TEXT` (which wins). Without a notice, no field is written. The notice is invisible to the visitor, follows the file if it is copied and serves as proof of origin; it prevents nothing. Help messages in French, English, Italian, German, Spanish; new test `tests/copyright_glb.py`.
- **Not tested end to end**: `oar2glb.py --copyright` on a real OAR (it needs convoar); the field is written in the same `asset` dictionary that `pack_glb` saves.
- **Documents**: `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 5, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.8`. After the patch: `python build.py` (`oar2glb.py`, `glb2tiles.py`, `oars2site.py`, `web3d_gui.py` change number; `docs/REFERENCE_OPTIONS.md` is rebuilt, to be committed).

### 03/12/2026: displayed content, copyable by nature (batch 1.14.7)

- **Klaatou's request**: a GLB (and the rest) is easy to download, and can be reimported into OpenSim to copy a creator's region; he asks to say so at least, and to look for brakes.
- **Done**: `MODELE_DE_MENACE.md` / `THREAT_MODEL.md` § 5: everything the page displays can be downloaded by nature, the project only offers brakes (reduced textures, tiles mode whose index lists every tile, the creator's decision and licence); `MANUEL.md` / `MANUAL.md` § 3.12: a pointer to this paragraph next to `--tex-size`.
- **Documents**: the four documents, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.7`. No code changes.

### 03/12/2026: threat model (batch 1.14.6)

- **Klaatou's request**: the short document noted "on request only" in the audit of 30/11/2026, on condition that it does not become a manual for attacking the code.
- **Done**: `docs/fr/MODELE_DE_MENACE.md` and `docs/en/THREAT_MODEL.md` (one page: what is protected, who is trusted, the safeguards in place with their `file:line`, the accepted risks, the rules not to break, how to report a problem). It describes the defence and its limits, no way to get around it. Each safeguard quoted was reread in the code.
- **Documents**: the two documents, `INDEX.md` (FR and EN), `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.6`, and `verif_trad.py` (its table of document names gets `THREAT_MODEL.md` = `MODELE_DE_MENACE.md`). No application code changes.

### 03/12/2026: Radio / Music / Video volume slider tooltip, translations (batch 1.14.5)

- **Klaatou's request**: the `page.sound.vol` text said the same thing twice (the slider does not change the beeps, and the Sounds volume of Settings does not change these sources); he rewrote it in `fr.json` (three lines, the beeps have their own volume) and asks for the translations.
- **Done**: `page.sound.vol` rewritten the same way in `en.json`, `it.json`, `de.json` and `es.json` (the `{0}` marker is kept; `fr.json` is not touched by this batch).
- **Documents**: `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.5`. After the patch: `python build.py` (`dist\index.html`, `glb2html.py` and `glb-viewer.html` change).

### 03/12/2026: #pos= address pasted in the address bar (batch 1.14.4)

- **Klaatou's request**: "Copy my position" (URL), then Ctrl+F5: pasting the address in the address bar did not change the view; "make it work in the address bar".
- **Cause**: `#pos=` was only read when the page opened (`src/template.html:373`) and there was no `hashchange` listener: when only the fragment changes, the browser does not reload the page.
- **Done**: a `hashchange` listener (`src/template.html`, next to the "Go to" field) rereads `#pos=x,y,z[,yaw]` with the same parser as "Go to" (`parsePosLink`) and calls `viewer.goTo`: teleport while walking, the target moves in the global view. An invalid value or a fragment without `#pos=` changes nothing. New test `tests/pos_hash.py` (fails on the old code, passes on the new one).
- **Documents**: `MANUEL.md` / `MANUAL.md` § 7.22, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.4`. After the patch: `python build.py` (`dist\index.html`, `glb2html.py` and `glb-viewer.html` change).

### 02/12/2026: Python tools: messages in Italian, German, Spanish (batch 1.14.3)

- **Klaatou's request**: translate the `py.*` messages of the tools ("you are being very careful..."), after the translation of the page and the viewer.
- **Done**: the **1052 `py.*` keys** of `fr.json` (help, options, errors, warnings, diagnostics, launcher, presence server) are added to `src/i18n/it.json`, `de.json` and `es.json` (each goes from 1201 to 2253 keys, like `fr.json` and `en.json`). No code changes: the fallback (English, then French, then the key) stays in place, `--lang it|de|es` or the system language is enough. The `{0}`, `{1}` markers, the option names, the server console commands and the line breaks are those of the French; so are the leading and trailing spaces.
- **Translations by Claude, not reviewed by native speakers** (like those of the page). The web pages do not grow: `build.py` embeds in each tool only its own keys (for example `py.glb2html.*` for glb2html) and `py.common.*`.
- **Documents**: `MANUEL.md` and `MANUAL.md` § 7, `README.fr.md`, `README.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.3`. After the patch: `python build.py` (the tools in `dist\` change number: they embed the language files).

### 02/12/2026: documents: CI "Reading a run" corrected (batch 1.14.2)

- **Klaatou's request**: "ok for the documents" after the list of what remained.
- **Done**: `docs/fr/DEVELOPPEMENT.md` and `docs/en/DEVELOPMENT.md` § 7, "Reading a run" line: it said the previous run is not cancelled automatically; this has been false since the `concurrency` block of batch 1.13.44 (`.github/workflows/ci.yml:16-18`, `cancel-in-progress: true`).
- **Documents**: `DEVELOPPEMENT.md`, `DEVELOPMENT.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.2`. No code changes.

### 02/12/2026: README: six regions in the demo, the concert hall, voice, slideshow, per-stream radio (batch 1.14.1)

- **Klaatou's request**: edit the READMEs (many new functions) and announce the new region in the demo.
- **Done**: `README.fr.md` and `README.md`: "six regions" in the demo, the **concert hall** as "latest addition" (link `index.html?region=concert/concert`), the picture slideshow, the radio with several streams and a cover, link, description and volume per stream, voice between visitors and moderation from the page, in the "Place zones" and "Be several" bullets. The demo repository's README is done separately (a script given to Klaatou, to run in `Web_3d_demo`).
- **Documents**: `README.fr.md`, `README.md`, `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.14.1`. No code changes.

## 1.14.0 (02/12/2026)

### 02/12/2026: release 1.14.0: voice between visitors, moderation from the page, per-stream radio, slideshow, three languages and the `salle-concert` package

- **Release**: 1.14.0 (02/12/2026), decided by Klaatou, gathers the batches 1.13.1 to 1.13.77 (described below, under this same heading). The minor number goes up: features were added since 1.13.0. This batch only changes `VERSION` and the documents (manual title, overview, histories, this log); `dist\` and `VERSIONS.json` are unchanged.
- **Numbers per built file**: `diag_carte.py`, `extraire_batiments.py`, `glb2tiles.py`, `iar2oar.py`, `oar2glb.py`, `oars2site.py`, `web3d_gui.py` 1.13.37; `glb-viewer.html`, `glb2html.py`, `index.html` 1.13.73; `carte.html` 1.13.69; `presence_server.py` 1.13.67. **`presence_server.py` changes** (1.12.30 to 1.13.67): hosts must replace it to get voice, moderation from the page and the live DJ mute.
- **Tried by Klaatou**: the `salle-concert` package (opening, radios) and the online demo with the `concert` region (02/12/2026). **Not tried here** (Linux sandbox, no network for the streams): Windows, Edge, Firefox, Safari, a real touch screen, the sound of the radio streams, voice with real microphones.
- **Known documentation debt**: nothing blocking; the French / English document pairs give 0 errors in `verif_trad` (02/12/2026). The "Still to update" lines of the batches below are notes of the moment: most are caught up by the following document batches (check of 02/12/2026 in the manual). `REPRISE.md` is behind (at Klaatou's request).
- **GitHub release notes** (to attach: `galerie-photos.zip`, `region-simple.zip` and `salle-concert.zip`, rebuilt by `python fabriquer_paquets.py` after `VERSION` goes to 1.14.0), English then French:

  > **Web_3d 1.14.0: voice between visitors, per-stream radio covers, slideshows, three new languages and a concert hall package**
  >
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead. **Presence server hosts**: replace `presence_server.py` (now 1.13.67) to get voice, moderation from the page and the live DJ mute.
  >
  > ### What's new
  >
  > **1. Voice between visitors**
  >
  > - A **Voice** button and window: hold the **X** key to talk (or tick "Open microphone"), and hear the visitors near you, with sound that follows their position. Voice is on by default; `--no-voice` turns it off on the presence server.
  > - **Speaker mode**: one visitor addresses everybody, can give the floor, and can mute the audience's microphones.
  > - **Private voice**: a voice conversation between two visitors, at any distance, after an invitation the other one accepts.
  > - **Live DJ**: when the creator declares a live stream (`--live`), the microphones of the visitors near that radio zone are muted while the DJ is live, and the zone's stream list locks onto the DJ's stream.
  > - Small pulsing parentheses show who is speaking, and which radio or music zone you hear (`--pulse`, on by default).
  >
  > **2. Moderation from the page**
  >
  > - A "Moderation" window (with the room key) lets the creators of a region eject or ban a visitor and lift a ban, without access to the server console. A ban set from the page only applies to that room.
  >
  > **3. Radio**
  >
  > - Each stream of a radio zone can have its own **cover**, **link**, **description** and **volume** (`poster`, `link`, `frame`, `desc`, `gain`); the cover can be folded away; the chosen stream is remembered; the streams are numbered; the tooltip gives the stream's name and the level actually sent.
  > - `python tools\verif_radios.py` checks that the `--radios` file of the presence server lists the streams of your zones (without it, no track title).
  >
  > **4. Pictures and screens**
  >
  > - An image zone can be a **slideshow** (`imageFolder`, `tracks`, `every`, `fade`, `shuffle`). Transparent PNG pictures no longer show a coloured fringe. Picture and video panels can be up to 100 m wide and high.
  > - Video screens show their first image, and a click starts one that is out of range (without sound).
  >
  > **5. Languages**
  >
  > - The page, the viewer and the map are now also in **Italian, German and Spanish**. The messages of the Python tools stay in English for these three languages.
  >
  > **6. Tools and editor**
  >
  > - The viewer's zone editor has a displayed name per language and a link title; the model of a `model` zone is read from the region's folder; `glb2html.py` keeps a `.bak` of the zones and the configuration and never rewrites a region's zones file by itself; `--scan-sites` warns when two configs share a room; a script exported with `--model-lazy` no longer crashes.
  >
  > **7. A third ready-made package**
  >
  > - `salle-concert.zip`: a 3D concert hall with a stage, a DJ console that plays 53 radios, and six large pictures. Replace the pictures in `site/medias/` and edit the radios in `concert.zones.json`; the readme explains how.
  >
  > **8. Behind the scenes**
  >
  > - Automatic tests run on GitHub at every push. Documents brought up to date, in English and French.

  > **Web_3d 1.14.0 : voix entre visiteurs, pochettes par flux de radio, diaporamas, trois nouvelles langues et un paquet salle de concert**
  >
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier. **Hébergeurs du serveur de présence** : remplacer `presence_server.py` (maintenant 1.13.67) pour avoir la voix, la modération depuis la page et le muet de DJ en direct.
  >
  > ### Nouveautés
  >
  > **1. Voix entre visiteurs**
  >
  > - Un bouton et une fenêtre **Voix** : tenir la touche **X** pour parler (ou cocher « Micro ouvert »), et entendre les visiteurs proches, avec un son qui suit leur position. La voix est active par défaut ; `--no-voice` la coupe sur le serveur de présence.
  > - **Mode orateur** : un visiteur s'adresse à tous, peut donner la parole et couper les micros du public.
  > - **Voix privée** : une conversation vocale entre deux visiteurs, à n'importe quelle distance, après une invitation que l'autre accepte.
  > - **DJ en direct** : quand le créateur déclare un flux en direct (`--live`), les micros des visiteurs proches de cette zone radio sont coupés pendant le direct, et la liste des flux de la zone se verrouille sur le flux du DJ.
  > - De petites parenthèses qui palpitent montrent qui parle, et quelle zone radio ou musique on entend (`--pulse`, actif par défaut).
  >
  > **2. Modération depuis la page**
  >
  > - Une fenêtre « Modération » (avec la clé du salon) permet aux créateurs d'une région d'éjecter ou de bannir un visiteur et de lever un bannissement, sans accès à la console du serveur. Un bannissement posé depuis la page ne vaut que pour ce salon.
  >
  > **3. Radio**
  >
  > - Chaque flux d'une zone radio peut avoir sa **pochette**, son **lien**, sa **description** et son **volume** (`poster`, `link`, `frame`, `desc`, `gain`) ; la pochette se replie ; le flux choisi est retenu ; les flux sont numérotés ; l'info-bulle donne le nom du flux et le niveau réellement envoyé.
  > - `python verif_radios.py` contrôle le fichier `--radios` du serveur de présence.
  >
  > **4. Images et écrans**
  >
  > - Une zone image peut être un **diaporama** (`imageFolder`, `tracks`, `every`, `fade`, `shuffle`). Les images PNG transparentes n'ont plus de liseré coloré. Les panneaux d'image et de vidéo peuvent faire jusqu'à 100 m de large et de haut.
  > - Les écrans vidéo montrent leur première image, et un clic lance un écran hors de portée (sans son).
  >
  > **5. Langues**
  >
  > - La page, le viewer et la carte existent aussi en **italien, allemand et espagnol**. Les messages des outils Python restent en anglais pour ces trois langues.
  >
  > **6. Outils et éditeur**
  >
  > - L'éditeur de zones du viewer a un nom affiché par langue et un titre de lien ; le modèle d'une zone `model` se lit dans le dossier de la région ; `glb2html.py` garde une sauvegarde `.bak` des zones et de la configuration et ne réécrit jamais de lui-même le fichier de zones d'une région ; `--scan-sites` signale deux configs de même salon ; un script exporté avec `--model-lazy` ne plante plus.
  >
  > **7. Un troisième paquet prêt à l'emploi**
  >
  > - `salle-concert.zip` : une salle de concert en 3D avec une scène, une console DJ qui joue 53 radios et six grands tableaux. On remplace les images de `site/medias/` et on modifie les radios dans `concert.zones.json` ; le readme explique comment.
  >
  > **8. Dans les coulisses**
  >
  > - Des tests automatiques tournent sur GitHub à chaque envoi. Documents mis à jour, en français et en anglais.

### 02/12/2026: concert hall: "Country Radio" removed, 53 radios (batch 1.13.77)

- **Klaatou's finding**: the "Country Radio" stream asks for a login: a page cannot play it. He removed it from the demo (`aacf418`) and from the package (`a670e25`: `concert.zones.json` and the cover `radios/country-radio.jpg`).
- **Done**: `README.fr.md` and `README.md` say 53 radios. The batch 1.13.75 entries keep "54": that was the count at the time.
- **Left alone**: `deploy/presence_radios.json` keeps this stream's address (to be removed from the VM's list if the server should no longer follow this stream; nothing mandatory).
- **Documents**: `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `README`, `VERSION` `1.13.77`. No code changes.

### 02/12/2026: concert hall: documentation for customizing it (batch 1.13.76)

- **Klaatou's request**: provide, in `aide.html` or `readme.html`, an explanation of what can be customized in the concert hall: the image names, the model, the streams. He also gave the next release: **1.14.0**.
- **Done**: `paquets/salle-concert/site/readme.html` (French and English): new **section 11**, "Customizing the concert hall", in three parts: **11.1** the six pictures (a table of `fond`, `r1`, `r2`, `r3`, `l1`, `l2` with the file to replace, the place and the width; the picture's name is the `image` key without extension, six extensions accepted, lowercase; the `fond` picture carries `"h": 10` and stretches a picture of different proportions; adding or removing a picture), **11.2** the DJ console (the model is looked up next to `concert.glb`, `scale`, `yaw`, `pitch`, `roll`, `solid`, `x`, `y`, `z`; the `s1` zone also carries the radios: removing it removes them), **11.3** the radios (one line per stream, `["nom", "adresse", {poster, link, frame, desc, gain}]`, covers in `site/radios/`, adding, removing, reordering, syntax and checking with `python -m json.tool`, default range 20 m and the `radius` key, stream not playing). The file list (section 1) points to these parts and mentions `site/radios/`. `aide.html`: a short paragraph for visitors (the console's radio, the numbered list, the cover, the N key), in French and English. `README.txt` (French and English): pointer to section 11.
- **Checked in the code**: the image name without extension and the six extensions, `medias/` then `site/` (`src/core.js`, image zone loading); `h` imposed when given (`src/core.js:3004`); a radio's default range 20 m, from 0.5 to 200 m (`src/core.js:2504`); keys of a stream's 3rd element and their limits (manual § 5.19, `REFERENCE_JSON.md`).
- **Finding**: the `radios/` folder is now in the repository (53 pictures for 54 streams); **`radios/hotmix-classic-rock.png`**, cited by the "Hotmix Classic Rock" stream, is missing: its cover will not show until the file is added.
- **Documents**: `CHANGELOG`, `HISTORIQUE` / `HISTORY`, `VERSION` `1.13.76`. No code changes (`dist\` and `VERSIONS.json` identical).
- **Not tried**: reading the new sections in Edge, on Windows.

### 02/12/2026: package no. 3 `salle-concert`: concert hall, DJ console and radios (batch 1.13.75)

- **Klaatou's request**: a third ready-to-use package, the concert hall he set up with the viewer (the region's GLB, DJ console, images, JSON), with the radio streams of his demonstration region in the DJ console; screenshot added to the documents ("yes").
- **Done**: folder `paquets/salle-concert/` (short name `concert`, chosen by Klaatou): `site/concert.glb` (8.7 MB), `site/console_dj.glb` (0.9 MB, a model placed by the `s1` zone), `concert.config.json` (room `concert`), `concert.zones.json` (six images `fond`, `l1`, `l2`, `r1`, `r2`, `r3`, plus the `s1` zone: a solid model with **54 radio streams**, with their cover, link and description), `medias/` (the six images), `concert.about.fr.txt` and `concert.about.en.txt`, `vignette.jpg` (320 x 320, cropped from a screenshot), `regions.json`, `default.json`, `aide.html`, `readme.html` (adapted from the `region-simple` package: the paragraphs about the example house and the `hop` panel are replaced by those about the pictures and the console), `README.txt` FR/EN, launchers and renaming scripts (Windows, Linux, macOS). The zip is 9.96 MB (41 files).
- **Radio covers**: the zones cite `radios/NOM.jpg` (and `.png`, `.webp`): the page reads them at the address relative to `site/` (`viewer.imageUrl`, without going through `medias/`). The `radios/` folder is not in this batch: Klaatou copies it into `paquets/salle-concert/site/radios/`. Without it, the radio plays and the covers are missing.
- **`tests/paquets.py`** goes from two to three packages (`COURT`: the short name of each package); the checks specific to the first two (the `hop` panel, the help panel) do not apply to the concert hall, which has its own: six images, a solid model whose file is in `site\`, with its radios; the arrival while walking at the target point. The Windows and Linux launchers of the first two packages now cite the three zips.
- **Documents**: `README.fr.md` and `README.md` (three packages, screenshot `docs/images/salle_concert.jpg`), `GUIDE`, `VUE_ENSEMBLE` / `OVERVIEW`, `PROCEDURES` § 12, `PROCEDURES_SIMPLES` / `SIMPLE_PROCEDURES`, `MANUEL` / `MANUAL`, `paquets/README.txt`.
- **Tried here**: `tests/paquets.py`: everything passes (the three packages, opening in Chromium, `sh` launchers, renaming); the hall opens without error, the DJ console sits on the stage and the radio appears in the status window ("01- Country Radio", 10 m / 20 m). Not tried: the sound of the streams (no network in the sandbox), the display of the covers (folder absent), Edge, Windows. **To be completed by Klaatou**: the origin and licence of the region's model, the console and the images, which are not stated in the package.
- **Files**: `paquets/salle-concert/` (new), `tests/paquets.py`, `paquets/README.txt`, `paquets/galerie-photos/lancer-galerie.ps1` and `.sh`, `paquets/region-simple/lancer-region.ps1` and `.sh`, `docs/images/salle_concert.jpg`, `VERSION`, the documents cited, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG files.

### 02/12/2026: three red tests back to green: `zone_video`, `samples`, `compress` (batch 1.13.74)

- **Finding** (logs of the full suite, 156 tests: 153 green, 3 red): `zone_video`, `samples` and `compress`.
- **`zone_video`**: this was my batch 1.13.73 (panels up to 100 m), which I had not run against this test: it still expected the 10 m by 6 m limit. The test now expects 100 m by 100 m and tries a value of 500 m x 150 m to check the ceiling.
- **`samples`**: the `pulse` key (batch 1.13.68) is written by `glb2html.py` but was missing from `docs/samples/region.config.sample.json`. Added, in its place (after `compass`), with the default value `true`.
- **`compress`**: `X.tiles.json` contains `seconds`, the duration of the overview rounded to 0.1 s (`tools/glb2tiles.py`, overview entry). Two runs on the same file give two different durations as soon as they cross a tenth of a second: the test compared the index byte for byte and failed at random (already noted as "unstable" in `REPRISE.md`). It now ignores that single field, a measurement and not a content; the rest of the index must stay identical. Cause read in the code, not observed in the failure: here the test passed with gltfpack (installed through npm).
- **Tried here**: `zone_video`, `samples` and `compress` green; `zone_grand_panneau`, `dist_a_jour` green. No code of the tools changes, nor `dist\`. Not tried: the full suite after this batch.
- **Files**: `tests/zone_video.py`, `tests/compress.py`, `docs/samples/region.config.sample.json`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG files.

### 02/12/2026: image and video panels up to 100 m wide and high (batch 1.13.73)

- **Klaatou's request**: while placing images in the theatre, the panel width stopped at 10 m; a large background panel is needed, 20 m maybe, and the limit should go up to 50, even 100.
- **Cause read**: a limit set at the start with no technical reason, in two places that must stay identical: `cleanZone` (`src/core.js`, page and viewer) and `clean_zones` (`src/gen_tpl.py`, `glb2html.py`) brought `w` down to 10 m at most and `h` to 6 m at most. With `h` = 0 the height follows the image and was not limited.
- **Done**: for an `image` zone, a `video` zone or a portal's picture, `w` goes from 0.1 to 100 m and `h` from 0 to 100 m; the other zones (text signs, etc.) keep 0.5 to 10 m and 0.3 to 6 m. Manual (image zone) and JSON reference updated in both languages.
- **Tried here**: new `zone_grand_panneau` test (on the old code: 6 failures; with the fix: all pass, on the Python side and on the page side); `zones_unifiees`, `zone_apercu`, `i18n` and `dist_a_jour` green; `verif_trad`: 0 errors on the modified pairs (Python 3.11 for the patch). Not tried: how a 50 m panel looks in a real region, Edge, Windows.
- **Files**: `src/core.js`, `src/gen_tpl.py`, `tests/zone_grand_panneau.py`, `VERSION`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG files; `dist\` rebuilt by `python build.py`.

### 02/12/2026: `verif_trad`: the README no longer gives an error (batch 1.13.72)

- **Klaatou's request**: why keep an error? Read everything and fix without losing anything.
- **Cause read**: the last README error (`docs/fr/CONVERTIR_OARS.md` missing) was not a content difference: the `EQUIV` table of `verif_trad.py` did not know `CONVERT_OARS.md`, the only English document without a declared equivalent. The other README warnings are legitimate translation choices (links to the images of the other language, "walking" for "promenade", "Tiled regions").
- **Done**: `CONVERT_OARS.md` added to `EQUIV`. **No-loss check**: the 153 bullets removed from `CHANGELOG.fr.md` in batch 1.13.71 all have their equivalent in `CHANGELOG.md` (identical, or the same bullet without the phrase "decided by Klaatou").
- **Tried here**: `verif_trad`: 0 errors on the thirteen pairs (README, CHANGELOG, histories, manual, procedures, simple procedures, overview, JSON reference, index, guide, development guide, creators' guide, convert the OARs). Not tried: nothing else than the checker changes; `dist\` does not change.
- **Files**: `verif_trad.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG files.

### 02/12/2026: the pair of CHANGELOG files goes from 497 errors to 0 in `verif_trad` (batch 1.13.71)

- **Klaatou's request**: fix the 497 `verif_trad` errors on `CHANGELOG.fr.md` and `CHANGELOG.md`.
- **Cause read**: (1) 156 bullets written in English appeared twice in `CHANGELOG.fr.md` (old bilingual entries, from before the two files were split); (2) in `CHANGELOG.md`, inline codes that must be identical in both languages had been translated or left out (file names, options, markers such as `NOM.about.<langue>.txt`); (3) the GitHub release notes keep their French half in `CHANGELOG.fr.md`, which the English file does not repeat; (4) the `vNN` entries from before 1.0.0 are left in French in `CHANGELOG.md`, which skewed the glossary.
- **Done**: the 156 duplicate bullets removed from `CHANGELOG.fr.md` (their text stays in `CHANGELOG.md`); in `CHANGELOG.md`, the codes made identical to the original: 35 entries by a script (an English code replaced by the matching French code) and 23 fixed one by one (backticks added or removed, a code added); one bullet of the 1.1.0 entry of `CHANGELOG.fr.md` completed with the names of the two archives. `verif_trad.py`: the French half of the release notes (after the `> ---` line) is no longer compared, the `vNN` entries leave the glossary, and `docs/en/` counts as `docs/fr/` (the README goes from 3 to 1 error).
- **Tried here**: `verif_trad`: 0 errors on the CHANGELOG files, the histories, the manual, the procedures, the simple procedures, the overview, the JSON reference, the index, the development guide and the creators' guide; README: 1 error (instead of 3, outside this batch). Patch: dry run, application, second run refused (Python 3.11). Not tried: a person re-reading the meaning of the corrected entries; `dist\` does not change.
- **Files**: `verif_trad.py`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: the small parentheses show in front of a transparent wall (batch 1.13.70)

- **Klaatou's report**: in front of a room's wall nothing showed; only the zone images showed white traces. His first explanation (outline too thin) was wrong.
- **Cause**: `renderer.sortObjects = false` (`core.js`) makes three.js ignore every `renderOrder`; transparent objects are drawn in scene order, and a wall with a transparent (BLEND) material drawn after the sprite covered it. Measured here under Chrome: light transparent wall, 0 pixels of difference between source heard and not heard; the same page with `sortObjects` set to `true`, crisp parentheses; light opaque wall, already visible (the opaque picture showed them).
- **Done**: the parenthesis sprites move to three.js layer 1 and are drawn in a second pass (`overlayRender`), after everything else, without clearing the image or the depth: an avatar's parentheses keep the depth test (the depth is not cleared; not tried here with an avatar behind a wall). Same defect, same fix for the zone editor's labels and selection boxes (they relied on `renderOrder = 999`). Not touched: `renderer.sortObjects` (global setting, effect not measured on large regions) and the editor's arrival-point cone (`depthTest: false` too; not verified: it may serve as a selection target).
- **Tried here**: new `pulse_mur` test (opaque light wall: 129 pixels changed; transparent light wall: 0 pixels on the previous code, 128 with the fix); `pulse`, `editeur_cone`, `editeur_labels`, `zone_labels`, `zone_cast`, `zone_apercu`, `zone_audio`, `zone_distance`, `zones_unifiees`, `editeur_video_action`, `smoke`, `i18n`, `renvois` and `dist_a_jour` green (Python 3.11 for the patch). Not tried: Edge, Windows, the zone editor on screen behind a transparent wall, an avatar behind a wall.
- **Files**: `src/core.js`, `tests/pulse_mur.py`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG files; `dist\` rebuilt by `python build.py`.

### 02/12/2026: five page strings translated into Italian, German and Spanish (batch 1.13.69)

- **Klaatou's request**: five page keys added in batches 1.13.46 to 1.13.59 existed only in French and English; Italian, German and Spanish fell back to English for those five texts.
- **Done**: `page.sound.poster.fold`, `page.sound.poster.unfold`, `page.sound.stream.open`, `page.diag.radio` and `page.diag.radio.v` are translated in `it.json`, `de.json` and `es.json`, at the same place as in `fr.json` (same `{0}` to `{5}` markers). Translation by Claude, **not reviewed by native speakers**: the next release announcement will ask for a check. No code change; the `py.*` messages of the tools stay in English for these languages.
- **Tried here**: `i18n`, `v36_lang`, `v36_viewer_lang`, `smoke`, `renvois` and `dist_a_jour` green (Python 3.11 for the patch); `verif_trad`: 0 errors on the histories, 497 on the pair of CHANGELOG files (unchanged). Not tried: review by native speakers, Edge, Windows.
- **Files**: `src/i18n/it.json`, `src/i18n/de.json`, `src/i18n/es.json`, `VERSION`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, both CHANGELOG files; `dist\` rebuilt by `python build.py`.

### 02/12/2026: small pulsing parentheses above whoever speaks (batch 1.13.68)

- **Klaatou's request**: as in OpenSim, small pulsing parentheses above a speaking avatar, and above a stream or sound zone to show the source being heard, with a flag to turn them off.
- **Done**: an animated "( ( • ) )" in three beats, outlined in black. Above a visitor whose voice is actually heard (voice link open and sound coming through), above one's own avatar in third person view when speaking, and above the radio or music zone whose source is playing and heard (non-zero volume). Generator option `--pulse` / `--no-pulse` (default: on), carried into the editor (box and script), the configuration JSON (`pulse`) and the options reference. No visitor-side box. No parentheses on video screens.
- **Tried here**: new `pulse` test (two Chromium with a simulated microphone: parentheses on Ana's side above Ben, above herself in third person view, removed when the voice stops; zone heard then no longer heard; `--no-pulse`: nothing); `voix_page`, `voix_privee`, `voix_proches`, `zone_*`, `live_page`, `presence_*`, `arbitrage_son`, `editeur_*`, `v37`, `i18n`, `dist_a_jour`, `renvois`, `doc_options` green. Not tried: Edge, Windows, a real audio stream (the heard source is tested through `setHeard`, not through a real stream).
- **Files**: `src/core.js`, `src/template.html`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `src/i18n/*.json`, `tests/pulse.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/PROCEDURES.md`, `docs/en/PROCEDURES.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: a live DJ imposes his stream on the radio zone (batch 1.13.67)

- **Klaatou's request**: a DJ process that locks a stream for everyone, modelled on the microphone mute during a live DJ.
- **Done**: the server's `live` message also carries `urls`, the live streams of the visitor's zone (sent again if those streams change). If one of them is in the radio zone's stream list, the stream list (State and Sound windows) locks on it: greyed out, "DJ live" tooltip, forced choice refused, message at the start and end of the live. At the end, the visitor's own choice comes back (the imposed stream is not saved as his choice). An unticked Radio box is respected: only the stream choice is imposed. Nothing to change in `zones.json` or `--live`.
- **Tried here**: `live_page` extended (free list, locked on the live stream, forced choice refused, tooltip, back in the zone during the live, choice restored at the end); `presence_live` adapted (the message carries `urls`); `radio_*`, `zone_*`, `fenetre_son`, `arbitrage_son`, `i18n` green. Not tried: Edge, Windows, real Icecast.
- **Files**: `src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n/*.json`, `tests/live_page.py`, `tests/presence_live.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: zone_apercu adapted to the text of the Radio and Music lines (batch 1.13.66, tests only)

- **Finding**: job 36 is red on `zone_apercu` (6 checks): the test looked for `(20 m / 40 m)` with the closing bracket right after the range, while since 1.13.63 the line shows `(20 m / 40 m 50%)`.
- **Cause**: in 1.13.63 I adapted `zone_distance` but not `zone_apercu`, which reads the same text, and I only ran the sound-related tests without listing every test that reads that text.
- **Done**: the test looks for `(20 m / 40 m` without the closing bracket (6 checks). No other test reads that format (search over all tests). No product file changes.
- **Tried here**: all `zone_*`, `radio_*`, `fenetre_son`, `arbitrage_son`, `bulle_radio` tests green.
- **Files**: `tests/zone_apercu.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: private voice between two visitors (batch 1.13.65)

- **Klaatou's request**: a private voice dialogue with one visitor (before, every visitor within 30 m hears the microphone).
- **Done**: Voice window, "Private voice" section: "Private voice" button next to a visitor, invitation with a Yes / No question on his side (30 s), answer also possible from the window. Once accepted: only the partner hears your microphone and you hear only him, at any distance (direct voice, no position); the other voice links are closed and his offers ignored. End by button, partner leaving, voice turned off or a speaker; refused while a speaker is on; refusal, busy and 30 s timeout handled. Signalling uses the existing `rtc` messages (`k: 'pv'`): **the server does not change**.
- **Tried here**: new test `tests/voix_privee.py` (three Chromium with a fake mic, real presence server: refusal, acceptance, third party without link, third party refused because busy, link kept at 80 m, non-spatial, proximity back for the three), three runs out of three; `voix_page`, `voix_proches`, `i18n`, `dist_a_jour`, `renvois`, `samples` green. Not tried: Edge, Windows, real microphone, speaker mode combined with private voice.
- **Limits**: the other visitors are not told (they see the two without a voice link); a live DJ's mute still cuts the microphone.
- **Files**: `src/core.js`, `src/template.html`, `src/i18n/*.json`, `tests/voix_privee.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: the radio percentage is the distance falloff (batch 1.13.64)

- **Klaatou's finding**: right next to the source the Radio line showed 37%, while he expected 100% around the source dropping to 0%.
- **Cause**: 1.13.63 showed the final level (`lvl()`) = distance x Sound slider x stream gain, so never 100% (the slider defaults to 50%, a stream can have a gain below 1).
- **Done**: the percentage is the distance falloff alone (100% on the source, 0% at the range limit). The level sent and its breakdown move to the tooltip, on 3 lines (keys `page.tip.dist.span.vol` for radio and `page.tip.dist.span.mus` for music, 5 languages). Nothing about "muted": the part in brackets has no reason to talk about muted sound.
- **Files**: `src/template.html`, `src/i18n/*.json`, `tests/zone_distance.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: volume sent shown after the distance, with a tooltip (batch 1.13.63)

- **Klaatou's request**: an indication of the sound level next to the distance to the radio, `(7 m / 20 m 80%)`, with an explanatory tooltip on the part in brackets.
- **Done**: the "Radio" and "Music" lines (State and Sound windows) add the **volume actually sent to the browser** after the range: Sound slider x distance falloff x stream setting; 0% when muted or out of range. The part in brackets has a tooltip (keys `page.tip.dist.span` and `page.tip.dist.span.vol`, 5 languages). The "Video" line keeps `(distance / range)` with a tooltip without volume (screens have no distance-based volume).
- **Tried here**: `zone_distance` extended (volume present, tooltip, volume drops with distance), `bulle_radio`, `fenetre_son`, `radio_gain`, `radio_flux_lien`, `arbitrage_son`, `i18n`, `dist_a_jour`, `renvois` green. Not tried: Edge, Windows, real stream.
- **Files**: `src/template.html`, `src/i18n/*.json`, `tests/zone_distance.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: the Voice window lists the visitors actually in range (batch 1.13.62)

- **Klaatou's finding**: next to another avatar, the "Nearby visitors" area of the Voice window never changes and says "Nobody in range (30 m)".
- **Cause**: the list only showed voice links (`peers`), which exist only when both visitors have voice on. Without active voice there is no link, hence "Nobody in range" even at 2 m.
- **Done**: `voiceInfo()` also returns `near` (visible visitors within 30 m, without a voice link); the window shows them as "voice inactive"; "Nobody in range" remains only when there really is nobody. The position is also sent with voice off (every 0.4 s while walking) so the list is current. `peers` and the link logic do not change. New test `tests/voix_proches.py`; `voix_page` unchanged and green.
- **Tried here**: two Chromium with a fake mic, real presence server. Not tried: Edge, Windows, real microphone. A private talk with a single visitor does not exist (voice stays proximity-based): separate design.
- **Files**: `src/core.js`, `src/template.html`, `src/i18n/*.json`, `tests/voix_proches.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: `arbitrage_son` waits for the focus instead of a fixed delay (batch 1.13.61)

- **Klaatou's finding** (test output on his machine): "la page reprend le focus clavier (E et la marche continuent de marcher)" failed, `IFRAME`.
- **Cause**: the page takes the keyboard focus back on the iframe's `load` event, then 4 more times up to 3 s later (`src/template.html`, `frameOpen`, `back`). The test gives the focus to the iframe and only looks 1.5 s later: on a real network the YouTube player loads in more than 1.5 s, so no retake has happened yet. In the sandbox (no network) the iframe fails at once, hence always-green runs. Reproduced on the old code (`main`) by delaying the YouTube requests by 2.5 s: same failure.
- **Done**: test only. `tests/arbitrage_son.py` waits for the condition (focus given back to the page, 10 s at most) instead of a fixed 1.5 s. **The page code does not change**: giving the focus back at every focus of the iframe would prevent typing into a page opened in a floating window (form, login).
- **Tried here**: with YouTube requests delayed by 2.5 s the old test fails and the new one passes; without delay the test passes. Not tried: Edge, Windows, real YouTube player.
- **Files**: `tests/arbitrage_son.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`.

### 02/12/2026: a moderation click right after the automatic refresh is no longer lost (batch 1.13.60)

- **Finding**: CI job 29 red, `tests/mod_page.py`: "Débannir : le ban disparait" failed, then Bob could not come back (the ban was still there).
- **Cause**: the server drops any moderation request that arrives less than 0.3 s after the previous one from the same visitor (`presence_server.py`, error `rate`); the Moderation window refreshes itself every 5 s (`src/template.html`, `setInterval`): a Kick, Ban or Unban click falling in the next 0.3 s was lost, with only a "rate" toast. About 6 % of the clicks (0.3 s out of 5 s). Reproduced here: a refresh 100 ms before the click gives exactly the CI failure.
- **Done**: moderation requests leave at least 0.4 s apart (queue in `mAct`); the automatic refresh skips its turn when a request is queued or has just left (less than 1.5 s); a "list" request no longer resets the pending action (the "done" toast was no longer shown). The server does not change (nothing to redeploy).
- **Tried here**: `tests/mod_rate.py` (new: the Refresh button is clicked 100 ms before Kick, Ban and Unban; fails on the old code, passes 3 times out of 3 with the fix); `tests/mod_page.py` unchanged, passes. Not tried: Edge, Windows.
- **Files**: `src/template.html`, `tests/mod_rate.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`; `dist\` rebuilt.

### 02/12/2026: tooltip on the stream lists, stream address in the Sound window (batch 1.13.59)

- **Klaatou's request**: (1) the "Stream / Title / Distance / Box / List" tooltip only showed when hovering the "Radio: ..." line, not the stream choice list; (2) as the last line of the description, next to the cover, the address of the stream being played, clickable, opened in a floating window.
- **Cause of (1)**: `radioTip` put the tooltip on the line alone (`lrd.title`, `lrdS.title`); the lists `rsSel` and `rsSelS` are separate elements outside the line. **Done**: `show()` puts the same text on every stream list (State and Sound windows), updated with the line.
- **Done for (2)**: `#soundPosterLink`, an underlined link (colour carries nothing), cut with "...", full address and stream name in the tooltip; last line of the right column (`#soundPosterTxt`, which holds the description). It follows the stream being played without reloading the cover, goes with the cover or the description (never alone) and folds with them. A click opens the floating window (one per stream); if the frame is refused (`http` from `https`, `hop:`, same origin as the page): new tab; Ctrl, Shift, Alt or middle click are left to the browser. **The cover does not change**: its link stays the stream's 3rd element (`link`).
- **Sound**: the iframe opened on a stream address is marked (`data-stream`); while it is open, the page radio and music are silent (`srcFrameOn`), as with a YouTube window; a gesture on a source (choosing a stream, ticking a box) closes that window (the page cannot stop it, the stream would play twice). The line reads "sound muted: N key or floating window" (instead of "YouTube window").
- **Tried here**: `tests/radio_flux_lien.py` (new, fails on the old code); `radio_desc`, `radio_compte`, `radio_flux`, `radio_pochette`, `zone_pochette`, `fenetre_son`, `zone_frame`, `arbitrage_son` (expected text adapted), `bulle_radio`, `i18n`, `v36_lang`. Not tried: Edge, Windows, **real playback of an Icecast stream in the floating window** (the test serves a WAV file from another origin).
- **Files**: `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json` (key `page.sound.stream.open`, text of `page.radio.muted` and `page.music.muted`), `tests/radio_flux_lien.py`, `tests/arbitrage_son.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`; `dist\` rebuilt.

### 02/12/2026: the private message question keeps "Oui" and "Non" on the same line (batch 1.13.58)

- **Finding by Klaatou** (screenshot): in "Écrire un message privé à Klaatou ?", "Non" wrapped under "Oui".
- **Cause**: `#mpAsk` shared the 340 px maximum width with `#lightAsk` and `#metalAsk` (`src/template.html`, rule `#lightAsk,#metalAsk,#mpAsk`); the sentence, which contains the nickname, and the two buttons exceeded the available room (312 px), so the browser broke between the buttons (measured in Chromium; the break falls elsewhere with another font).
- **Done**: maximum width of `#mpAsk` raised to 520 px (90 % of the window at most); the two buttons are in an unbreakable group (`.mpBtns`): they stay together even when the sentence wraps (long nickname, phone). `#lightAsk` and `#metalAsk` do not change.
- **Tried here**: `tests/mp_question.py` (new: short nickname, 20-character nickname, 360 px window; Oui and Non at the same height and inside the box, a single line for a short nickname, Oui and Non work); it fails on the old CSS. Not tried: Edge, Windows, the Consolas font.
- **Files**: `src/template.html`, `tests/mp_question.py`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`; `dist\` rebuilt (`glb2html.py`, `index.html`, `glb-viewer.html`).

### 02/12/2026: stream number in the Sound window title and in the stream list (batch 1.13.57)

- **Request from Klaatou**: the count of radios next to the word "Radio" in the Sound window title, with the stream being listened to, and the number "01-" to "xx-" in the stream list.
- **Done**: title "Sound · Radio (2/4)" (stream listened to / number of streams of the zone) when the zone has several streams; a single stream: "Sound · Radio" without a counter; it follows the choice of stream (Sound or State list) and the change of zone. Each choice of both lists (State and Sound windows) starts with its number, "01- ", "02- "… (at least two digits, three from 100 streams). `src/template.html`: `RADIO.sel()`, `RADIO.onSel()` (callback called at each update of the lists), title of `soundP`. No new string: the language files do not change.
- **Tried here**: `tests/radio_compte.py` (new: 4, 12, 105 streams, a single stream, outside any zone, choice through both lists, coming back into the zone); `fenetre_son` and `radio_flux` adapted to the numbers. Not tried: Edge, Windows.
- **Files**: `src/template.html`, `tests/radio_compte.py`, `tests/fenetre_son.py`, `tests/radio_flux.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`; `dist\` rebuilt (`glb2html.py`, `index.html`, `glb-viewer.html`).

### 01/12/2026: description of a radio stream in the Sound window (batch 1.13.56)

- **Request from Klaatou**: next to the cover, a short description paragraph of the stream, on several lines if needed.
- **Done**: new `desc` key in the stream's 3rd element: `["Jazz", "https://ADRESSE/jazz", {"poster": "jazz.webp", "desc": "Jazz all day.\nNew releases on Monday."}]`. `\n` (JSON spelling) makes a line break; at most 8 lines and 600 characters; plain text, no tag interpreted; the same text for every language. Cleaning in `src/core.js` (`zoneIn`) and mirrored in `src/gen_tpl.py` (`clean_zones`): `\r\n` becomes `\n`, other control characters are removed, anything that is not text or is empty is dropped. Display in `src/template.html`: `#soundPosterDesc` to the right of the cover, it follows the stream being listened to, folds with the cover (fold button); a stream without a cover shows its description alone.
- **Tried here**: `tests/radio_desc.py` (new: Python and JavaScript cleaning identical, description following the stream, lines kept, tag not interpreted, fold, stream without a cover). Not tried: Edge, Windows.
- **Files**: `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `tests/radio_desc.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`; `dist\` rebuilt (`glb2html.py`, `index.html`, `glb-viewer.html`).

### 01/12/2026: the CI browser job becomes blocking (batch 1.13.55)

- **Request from Klaatou**: make the `navigateur` job blocking, then read the logs case by case if it fails. Green runs seen: no. 22 (144 of 144), no. 23 and no. 25 (146 of 146); no. 24 was cancelled by the next push.
- **Done** (`.github/workflows/ci.yml`): the `continue-on-error: true` line is removed from the `navigateur` job; header comment updated. A failure of this job now turns the whole run red (the push is not prevented: no branch protection rule is configured, to be checked on GitHub).
- **Files**: `.github/workflows/ci.yml`, `docs/en/DEVELOPMENT.md` § 7, `docs/en/HISTORY.md`. No file of `dist\` changes.

### 01/12/2026: identical inline codes in FR and EN documents (batch 1.13.54)

- **Finding**: `verif_trad.py` reported 3 errors on the manual (FR/EN) and 1 on `REFERENCE_JSON` (FR/EN), present since batch 1.13.46: it had not been run during the batches.
- **Done**: the inline codes are made identical in both languages (the manual's `["Jazz Radio", "https://stream", …]` example, the command `python tools\verif_radios.py presence_radios.json NOM.zones.json`, the Rock example of `REFERENCE_JSON` with the same `["Pop", "https://ADRESSE/pop"]` entry). No code or test touched.
- **Files**: `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`.

### 01/12/2026: `verif_radios.py` lists unused addresses (batch 1.13.53)

- **Request from Klaatou**: also see the streams of the `--radios` file that are not in the `NOM.zones.json`.
- **Done**: after the check, `tools/verif_radios.py` lists under `[EN TROP]` the addresses of the file that no given zone uses (in file order, without duplicates). This is information: they may serve another region, nothing is removed, the exit code ignores them.
- **Files**: `tools/verif_radios.py`, `tests/verif_radios.py`, manual § 7 (FR and EN).

### 01/12/2026: cover fold button to the left of the stream choice (batch 1.13.52)

- **Request from Klaatou**: once the cover is folded, the unfold triangle must be at the far left of the stream choice.
- **Done**: folded, the ▸ button sits right before the stream list, on the same line and at the same level (the list stays whole: its maximum width allows for the button); without a list (a single stream, or music), it stays at the start of the playback checkbox line. Unfolded, it is still to the right of the cover, at the top.
- **Files**: `src/template.html`, `tests/radio_pochette.py`, manual § 5.19 (FR and EN).

### 01/12/2026: check of the `--radios` file (batch 1.13.51)

- **Request from Klaatou**: a script that checks that the presence server's `--radios` file holds the streams of a `NOM.zones.json`, and gives the lines to add.
- **Done**: `tools/verif_radios.py`: `python tools\verif_radios.py presence_radios.json NOM.zones.json [AUTRE.zones.json ...]` lists the addresses missing from the file (in zone order, without duplicates) and the lines to paste; `--ajouter` writes them at the end (`.bak` copy, file created if missing). It understands the three forms of the `radio` key (one address, a list of addresses, a list of `[nom, adresse, {...}]`) and the `{ "zones": [...] }` shape. An address that is not `http://` or `https://` is reported: the server ignores it. Exit codes: 0 complete, 1 addresses missing, 2 unreadable file.
- **Fix to the batch 1.13.50 entry**: languages without the fold button's text fall back to English, then French (`src/i18n.js`), not to French alone.
- **Fold button (touch-up of batch 1.13.50)**: unfolded, it is at the top right of the cover (`#soundPosterRow`); folded, it moves to the start of the playback checkbox line, at the same level, with no empty line above.
- **Diagnostic**: a "Radio level" line gives the level sent to the browser and its factors (Sound slider × distance × stream, sounds on, muted). Origin: a volume found lower at each reload, due to the distance to the radio (volume = (1 − distance / range) × slider: at 18 m from a 20 m zone, 10 %); the page never lowers the slider (checked: same value and level over 4 reloads).
- **Files**: `tools/verif_radios.py` (new), `tests/verif_radios.py` (new, no browser), `src/template.html`, `src/i18n/fr.json` and `en.json` (`page.diag.radio`), `tests/radio_pochette.py`, manual § 5.19 and § 7 (FR and EN).

### 01/12/2026: fold the cover of the Sound window (batch 1.13.50)

- **Request from Klaatou**: be able to fold the cover to shrink the Sound window while keeping the stream name and its titles.
- **Done**: a ▾ / ▸ button above the cover folds or unfolds it (text and `aria-expanded`, never colour alone). It only appears once a cover is loaded. The state is remembered from one session to the next (`posterFold` setting of `glb2html_visitor`) and stays folded when you change stream or zone. The texts of the other four languages fall back to English (then French) until translated.
- **Files**: `src/template.html`, `src/i18n/fr.json` and `en.json` (`page.sound.poster.fold`, `page.sound.poster.unfold`), `tests/radio_pochette.py`, manual § 5.19 (FR and EN).

### 01/12/2026: a volume per radio stream (batch 1.13.49)

- **Request from Klaatou**: the streams of one radio do not have the same volume; he wants them evened out.
- **Done**: a stream's 3rd element accepts `"gain"` (0.01 to less than 1, rounded to 3 decimals): the stream's volume, applied on top of the page volume. It can only lower the volume: the audio element does not go above 1, so the loudest stream is the reference. A gain of 1 or more, zero or not a number is dropped. Automatic normalisation would need Web Audio, hence each stream server's CORS header (otherwise the sound goes silent): ruled out.
- **Files**: `src/core.js` (`cleanZone`) and its mirror `src/gen_tpl.py` (`clean_zones`), `src/template.html` (`sg()`, radio volume), `tests/radio_gain.py` (new: Python and JavaScript mirror, real level of the audio element), manual § 5.19 and `REFERENCE_JSON.md` (FR and EN).

### 01/12/2026: the Voice group of the help follows voice availability (batch 1.13.48)

- **Finding**: CI run 21 failed on `voix_page` ("the help (H) has a Voice group when voice is available"), the only failure out of 144 tests.
- **Cause**: the help was built when walking started, before the presence server announced voice; the Voice group only appeared if voice was already available at that moment, and the help was not rebuilt afterwards. A real defect of the page (a slow connection left the help without its Voice group), not only a test problem. Voice is the only asynchronous condition of the help.
- **Done**: `src/template.html`: every second, if voice becomes available or stops being so, the help is rebuilt. `tests/voix_page.py` waits up to 8 s for the group instead of reading it once.

### 01/12/2026: reliable tests for run 20, link address shown on the cover (batch 1.13.47)

- **Request from Klaatou**: cover links reportedly did not open on the selected stream (often the first link opened); and CI run 20 failed on `lien_image` and `zone_labels`.
- **Diagnosis**: the link follows the stream in every attempt (Sound window list, streams sharing one audio address, 6 streams, new tab): `posterTick` rereads stream, cover and link together. No cause found in the page; hypothesis to check: the target site remembers the last radio opened. The cover tooltip now shows the address that will be opened.
- **Tests**: `lien_image` and tests with the same filter ignore the external "Permissions policy violation" message from the YouTube iframe; the `bulle()` helper of `bulle_radio`, `radio_memoire` and `zone_labels` now accepts only the tooltip of the hovered zone (`dataset.zone`), not the first tooltip shown.
- **Files**: `src/template.html`, `tests/radio_pochette.py`, `tests/bulle_radio.py`, `tests/radio_memoire.py`, `tests/zone_labels.py`, `tests/lien_image.py`, `tests/double_face.py`, `tests/image_zone.py`, `tests/zone_model.py`.

### 01/12/2026: a cover and a link per radio stream, link in a floating window (batch 1.13.46)

- **Request from Klaatou**: the Sound window cover was the zone's, the same for every stream of a radio; he wants a cover (or logo) per stream, and the cover link to open in the floating window.
- **Done**: a radio stream accepts an optional 3rd element `{ "poster": "...", "link": "...", "frame": true }` (`["Jazz Radio", "https://flux", {"poster": "jazz.webp", "link": "https://page", "frame": true}]`). The Sound window shows the cover of the **stream being listened to** (it changes with the stream), a click opens its link, in the floating window if `frame` (window title = stream name), otherwise in a new tab. What the stream lacks comes from the zone (`poster`, else the board image; `posterLink`). New zone key **`posterFrame`** (radio and music, internal `pframe`): the zone's cover link opens in the floating window; without a link it is ignored (like `frame` of a stream without `link`). Existing files do not change.
- **Files**: `src/core.js` (`cleanZone`: 3rd element of streams and `pframe`; `zoneIn`, `zoneOut`, zone keys) and its mirror `src/gen_tpl.py` (`clean_zones`, `zone_in`, `zone_out`); `src/template.html` (`posterTick` reads the stream being listened to, `pstGo` opens the floating window through `zoneFrame`, which is `frameOpen` made reachable from the Sound window; one window per link); `src/viewer_tpl.html` ("Open in a floating window of the page" box for radio and music; changing the first stream's address now keeps its 3rd element: the old code lost it).
- **Limits**: the viewer has no per-stream cover fields (write them by hand in `NOM.zones.json`); music keeps one cover per zone; a page that refuses to be shown in a frame stays empty in the window (the ↗ button opens it in a tab), and an address on the same origin as the page, or `http` from an `https` page, always opens in a tab (existing `frame` rule). **Not tried here**: a real site (jazzradio.fr) in the window; Edge, Windows.
- **Tried here**: new test `tests/radio_pochette.py` (Chromium, links served locally on another origin): the cover follows the stream (four streams), a stream's link opens in the floating window or in a tab, one frame at a time and one per link, a stream without a cover keeps the zone's, the zone's `posterFrame`, Python and JavaScript mirrors identical on the same cases, `zone_out` then `zone_in` round trip, viewer editor keeping the 3rd element; family tests rerun (`zone_pochette`, `zones_unifiees`, `zone_cast`, `radio_flux`, `radio_memoire`, `bulle_radio`, `zone_labels`, `fenetre_son`, `editeur_labels`, `editeur_cone`, `samples`, `i18n`, `renvois`, `dist_a_jour`).
- **Documents**: `MANUAL.md` § 5.19 and § 5.20, `REFERENCE_JSON.md` (`radio` and `posterFrame` keys, example), `region.zones.sample.json` example (2nd stream of `dance-floor`) and `docs/samples/README`.
- **Still to do**: read the browser job of the next run.

### 01/12/2026: `bulle_radio`: the bubble waits to show up (batch 1.13.45)

- **Found** by Klaatou on the Actions tab: the browser job of run #18 (`1eda19a`) passed 142 tests out of 143; the failure is `bulle_radio`, first check (global view, zone `salle`): no bubble (`None`); the five next ones pass (`tests_logs\bulle_radio.log`). Klaatou sees the "Flux: …" bubble open normally in his real page: the defect is in the test, not in the page.
- **Probable cause, not reproduced**: the test reads the cone's place (`getCones`), then hovers twice 150 ms apart. The render loop resizes the cone on every frame (`coneScaleTick`, `src/core.js:2442`; called at `src/core.js:3455`, in the render): on a slow runner (software rendering) the first frame has not run when the test reads the place, the cone changes size and height afterwards, and the hover lands beside it. The hover relies on `zoneFromClick` (`src/core.js:3256`), which only keeps what the ray hits.
- **Done** (tests only): the `bulle` helper of `tests/bulle_radio.py`, `tests/radio_memoire.py` (the hand-written hover further down goes through it too) and `tests/zone_labels.py` reads the cone's place again and hovers again until the bubble shows, 5 s at most. They keep their meaning: a bubble that never comes still gives `None` and the test fails.
- **Tried here**: the three tests pass. `bulle_radio` run six times in parallel under CPU load: no failure, so the runner's failure was not reproduced. Simulated fault (the first `getCones` returns a place shifted by 300 px): the old test fails like on the runner (`None`), the new one passes; with a bubble that never comes the new one fails after 5 s.
- **Still to do**: read the browser job of the next run.

### 01/12/2026: CI: a push cancels the running run (batch 1.13.44)

- **Found**: Klaatou stops the running runs by hand when he chains batches (45 min per run of the browser job).
- **Done** (`.github/workflows/ci.yml`): `concurrency` block (group `ci-${{ github.ref }}`, `cancel-in-progress: true`): a new push to the same branch, or a run started by hand on it, cancels the running run. The runs of a pull request form a separate group. The browser job stays non-blocking (`continue-on-error: true`): it becomes blocking once it has been green on several runs in a row (Klaatou's decision).
- **Not tried here**: a GitHub Actions execution (the file is checked as YAML only); the next push will show the cancellation.
- **Good to know**: a cancelled run has no result and no complete logs; read the next one.

### 01/12/2026: documents for the slideshow and the transparent PNG (batch 1.13.43)

- **Done** (documents only): `MANUAL.md` § 5.24 (writing the zone, `diaporama.json` list and `--image-list`, settings, same image for everyone and its clock limit, loading, shapes, limits, tried and not tried) and § 5.11 (transparent PNG of 1.13.41, pointer to the slideshow, new tests); `REFERENCE_JSON.md`: keys `imageFolder`, `every`, `fade`, `shuffle`, `tracks` also for `image`; `INDEX.md`: one line.
- **Checked here**: a slideshow zone changed in the viewer's editor (width changed) keeps `imageFolder`, `tracks`, `every`, `fade` and `shuffle` when saved.

### 01/12/2026: slideshow of an `image` zone (batch 1.13.42)

- **Asked** by Klaatou: cycle through the images of a folder (`./medias/1`) on a picture frame, with the same display, in the same sequence, for every visitor, wherever he stands.
- **Zones file format**: `{ "image": "", "imageFolder": "1", "every": 8, "fade": 1, "shuffle": false }`; `tracks` (list of names) optional, otherwise `DOSSIER/diaporama.json` (same lookup as `audio` and `video` zones: `medias/DOSSIER/` then `DOSSIER/`). Defaults: 8 s per image, 1 s fade, list order; `every` 1 to 3600, `fade` 0 to 30 (capped at `every`). Internal (old) format: `folder`, `tracks`, `every`, `fade`, `shuffle` on an `image` zone.
- **Synchronisation** (`src/core.js`, `imagePlane`, `slideTick`): the image shown comes from the visitor's UTC clock: number = integer part of (time / `every`) modulo the number of images; the fade takes the last `fade` seconds. No server, no position: two visitors see the same image at the same instant, give or take the difference between their clocks (a clock a few seconds off shifts by as much). `shuffle`: shuffled order set by the zone id and the number of images, so the same for everyone.
- **Loading**: only the current and the next image are loaded, the others are released; a frame outside the camera's field does no work. Caption: text after the first hyphen of the file name (no `NOM.txt` file in a slideshow). GIFs are shown still there (first frame). The edge of transparent PNGs is handled as in 1.13.41. With `prefers-reduced-motion`, no fade.
- **`--image-list FOLDER`** (`glb2html.py`): writes `FOLDER/diaporama.json` with the images of the folder (jpg, jpeg, png, webp, gif, avif), natural order.
- **Mirrors**: `zone_in` / `zone_out` / `clean_zones` (Python) and `zoneIn` / `zoneOut` / `cleanZone` (JavaScript); `zones_unifiees` and `zone_video_liste` check that both sides agree (the latter expected an image to have neither `folder` nor `tracks`, which is no longer true).
- **Tried here**: new test `tests/image_diaporama.py` (six plain images, `Date.now` driven): colour at the centre for the six images and the return to the first, for two visitors standing differently; fade at mid-way; shuffled order the same for both; only two images requested at start; caption; `--image-list`. The other way round, an index that depends on the visitor's position makes the test fail.
- **Also**: `chat_replie` (failed in run #13 on the runner: "chat déplié par défaut") read the state after a fixed 1.2 s pause while the page refreshes the block every second; it now waits for the chat for up to 5 s. Same family as `v41` (1.13.40).
- **Not yet**: slideshow fields in the viewer's zone editor; manual pages (after Klaatou's approval).

### 01/12/2026: transparent PNG: no more coloured fringe at the edge (batch 1.13.41)

- **Found**: an image with a transparent background (`image` zone) showed a fringe at the border between its transparent and opaque parts. Cause: the hidden colour of alpha-0 pixels (red, white, black depending on the drawing software) was mixed with that of the neighbouring pixels by the graphics card's linear filtering.
- **Done** (`src/core.js`, loading of the images of an `image` zone): if the image has alpha-0 pixels, their colour is replaced by that of the neighbouring opaque pixel (6 passes, i.e. up to 6 pixels); alpha is not changed. An image without alpha-0 pixels loads as before. Animated GIFs are not concerned.
- **Tried here**: new test `tests/image_png_alpha.py` (16 x 4 pixel PNG: transparent band with red pixels, band of the sky colour, blue band, 50 % black band): difference from the sky on the border 95 before, 0 after; the `image_*`, `lien_image`, `gif_anim` and `gif_decode` tests pass.
- **Limit**: a semi-transparent PNG (soft shadow) keeps the normal blend; only the colour of fully transparent pixels is fixed. A 6-pixel margin is enough for usual magnifications; beyond that a halo remains possible on a very enlarged image.

### 01/12/2026: `v41`: wait for the help window to fold instead of a fixed wait (batch 1.13.40)

- **Found** by Klaatou on the Actions tab: the browser job of run #10 (`c24b0e4`) has 139 tests passed out of 140; the failure is `v41`: "un clic à la souris replie (après 250 ms), un clic au clavier déplie aussitôt (False, False)" (`tests_logs\v41.log`), while run #8 was green.
- **Probable cause, not reproduced**: the page folds the title 250 ms after a mouse click (`src/template.html`, click on the title: the delay keeps a double-click from folding). The test read the state after a fixed 350 ms wait; on a slow runner (software rendering) the timer can run later. Same family as `v33` (batch 1.13.32). `v41` passes here (7 times out of 7, 4 of them under heavy load): the cause is not proven.
- **Done** (`tests/v41.py` only): the test waits for the fold for up to 3 s instead of 350 ms; it still checks that the fold is not immediate (state read right after the click) and that a keyboard click unfolds at once.
- **Tried here**: `tests/v41.py` passes; the other way round, with a synchronous fold (no timer) the test fails like the old one, with a fold that never happens it fails, and with the fold delayed to 1.5 s the old test fails and the new one passes. Known limit, unchanged: a 0 ms timer is told apart neither by the old nor by the new test.
- **Still to update**: read the browser job of the next run; make it blocking only when it is green on a stable basis.

### 01/12/2026: manual cross-references: duplicate section numbers and dead references (batch 1.13.39)

- **Request** (Klaatou): fix the cross-reference errors reported in batch 1.13.38.
- **Cause**: batch 1.13.15 (voice) numbered its section "7.60" while "7.60 When WebGL is unavailable" already existed; every "§ 7.60" reference to the voice therefore pointed at two titles. Three more references pointed at a title that does not exist (`PROCEDURES_SIMPLES.md` § 5.5 and `PROCEDURES.md` § 5.5, which have no § 5.5; `ETUDE_MEGAREGION.md`: "manual § 27.6", a number of the manual's old plan) and the study had two "## 7".
- **Done** (documents only; `dist\` does not change): "Voice between visitors" becomes **§ 7.67** and "Moderation" **§ 7.68** (file order kept); every reference in `MANUEL.md`, `MANUAL.md`, `PROCEDURES.md`, `CREATORS.md`, both READMEs and both histories follows (WebGL stays at § 7.60); `PROCEDURES_SIMPLES.md` § 5 and `PROCEDURES.md` § 5 instead of § 5.5; `ETUDE_MEGAREGION.md`: `REFERENCE_JSON.md` § 11.6, and the second "7" becomes "9".
- **Whole class of defect**: new test `tests/renvois.py` (no dependency, runs in the fast CI job): rejects a duplicate numbered title and a "FILE.md § N" or "manual § N" reference to a missing title, in the READMEs and `docs/` (histories excluded: they follow the old plan).
- **Not touched**: the older entries of this journal and of `REPRISE.md` keep the number of their time ("§ 7.60" there means the voice, "§ 7.67" the moderation); `REPRISE.md` is updated at the next resumption.
- **Tried here**: the test fails on `main` (8 findings) and passes after the patch; `verif_trad` on the modified pairs; `tests/readme_liens.py`.

### 01/12/2026: outstanding documents: Voice window, shared rooms in the scan, `modelLazy` slider, CI, histories (batch 1.13.38)

- **Request** (Klaatou): catch up the outstanding documents before a next release.
- **Done** (documents only, no behaviour; `dist\` does not change): manual § 7.60 (the X key and the Talk button untick the continuous microphone, black button, tooltips, black dot on the tab, key field masked by CSS, Moderation window below Voice: batches 1.13.26 and 1.13.27); manual § 9.10 and `SIMPLE_PROCEDURES.md` § 4 (warning about rooms shared by two configs in the scan: batch 1.13.31); manual § 5.23 and `REFERENCE_JSON.md` (the viewer slider sets `modelLazy` of the exported script and zip: batch 1.13.29); `DEVELOPMENT.md` § 7 new (continuous integration: batches 1.13.28 and 1.13.32); `HISTORIQUE.md` and `HISTORY.md`: batches 1.13.26 to 1.13.38; everything in French and in English.
- **Read in the code before writing**: `src/viewer_tpl.html` (the `modelLazy` slider in the Walk section, value exported in the script and the zip, no on-demand loading in the viewer), `src/i18n/fr.json` (`py.glb2html.scan.dup`), `.github/workflows/ci.yml` (two jobs, timeouts, no `concurrency` group).
- **Noticed, not touched**: the manual has two sections numbered 7.60 ("When WebGL is unavailable" and "Voice between visitors"); the "§ 7.60" references to the voice are therefore ambiguous. To be renumbered in a separate batch (every reference must be fixed).
- **Still to update**: `REPRISE.md` (at the next resumption); update of the presence server on the VM (1.13.24, see `REPRISE.md` § 2.2).

### 01/12/2026: the interface in Spanish (batch 1.13.37)

- **Request** (Klaatou): same as for Italian and German, in Spanish.
- **Done**: new file `src/i18n/es.json` (**1164 keys** of the page, the viewer and the map, `_name`: "Español"), with no code change; `dist\` is rebuilt: the language shows up in the "Langue / Language" setting and Auto picks it for an `es-*` locale. Informal address ("tú"), like the manual. The Python tool messages (`py.*`) are not translated: they stay in English for Spanish (planned fallback).
- **Translation not reviewed by a Spanish speaker**: done by Claude; consistent vocabulary (cartel, portal, objetivo, caminar, sala, tesela, región...), markers `{0}`, `{1}` identical to French for every key, options (`--compass`...), file names and `<page>` kept. Any correction is made directly in `es.json`.
- **Tests**: no change (the "unavailable language" cases use Japanese and Portuguese).
- **Documents**: manual § 7.49 to § 7.51 (French and English), both READMEs, `VUE_ENSEMBLE.md` and `OVERVIEW.md` now mention Spanish.
- **Tried here**: `tests/i18n.py`, `v36_lang`, `v36_viewer_lang`, `doc_options`, `dist_a_jour`; `dist\` built; page, viewer and windows opened with `#lang=es` in Chrome. Not tested on Windows or Edge.

### 01/12/2026: the interface in German (batch 1.13.36)

- **Request** (Klaatou): same as for Italian (batch 1.13.34), in German.
- **Done**: new file `src/i18n/de.json` (**1164 keys** of the page, the viewer and the map, `_name`: "Deutsch"), with no code change; `dist\` is rebuilt: the language shows up in the "Langue / Language" setting and Auto picks it for a `de-*` locale. Informal address ("du"), like the manual. The Python tool messages (`py.*`) are not translated: they stay in English for German (planned fallback).
- **Translation not reviewed by a German speaker**: done by Claude; consistent vocabulary (Schild, Portal, Ziel, Gehen, Raum, Kachel, Region...), markers `{0}`, `{1}` identical to French for every key, options (`--compass`...), file names and `<page>` kept. Any correction is made directly in `de.json`.
- **Tests**: `tests/v36_lang.py` used German and Spanish as unavailable languages (Auto cases); it now uses Japanese and Portuguese, which will not exist.
- **Documents**: manual § 7.49 to § 7.51 (French and English), both READMEs, `VUE_ENSEMBLE.md` and `OVERVIEW.md` now mention German (text of batch 1.13.35).
- **Tried here**: `tests/i18n.py`, `v36_lang`, `v36_viewer_lang`, `doc_options`, `dist_a_jour`; `dist\` built; page, viewer and windows opened with `#lang=de` in Chrome (layout check, German being longer). Not tested on Windows or Edge.
- **To do**: Spanish (next batch).

### 01/12/2026: documents of batch 1.13.34 (batch 1.13.35)

- **Done** (documents and one comment, no behaviour): manual § 7.49 (Italian exists, translation not reviewed; `#lang=it`), § 7.50 (the Python tools stay in French and English: for Italian they print English) and § 7.51 (a language may be partial; what `tests/i18n.py` checks for French and English, and for the other languages), in French and English; `README.fr.md` and `README.md` (introduction sentence and "Language" section); `VUE_ENSEMBLE.md` and `OVERVIEW.md`; the comment in `src/i18n.js` pointed to "§ 21.9" of the manual, which does not exist: it is § 7.51 (so `dist\` changes at the next `build.py`).
- **Not touched**: `HISTORIQUE.md` and `HISTORY.md` (stopped before these batches, see their header); the CHANGELOG is the reference.

### 01/12/2026: the interface in Italian (batch 1.13.34)

- **Request** (Klaatou): a user of an OpenSim grid wants to move his regions to web 3D and had started a very partial Italian translation; Italian is added right away, then Spanish and German in separate batches. Since contact with that user is occasional, the translation is redone from scratch.
- **Done**: new file `src/i18n/it.json` (**1164 keys** of the page, the viewer and the map, `_name`: "Italiano"), with no code change (see manual § 7.51); `dist\` is rebuilt: the language shows up in the "Langue / Language" setting and Auto picks it for an `it-*` locale. The Python tool messages (`py.*`) are not translated yet: they stay in English for Italian (planned fallback).
- **Translation not reviewed by an Italian speaker**: done by Claude, consistent vocabulary (cartello, portale, bersaglio, cammino, stanza, regione...), markers `{0}`, `{1}` identical to French for every key. To be reviewed by the Italian user; any correction is made directly in `it.json`.
- **Tests**: `tests/v36_lang.py` and `tests/v36_viewer_lang.py` expected a fixed language list (Auto, English, Français); they now read the files of `src/i18n/`, so one more language no longer breaks them.
- **Tried here**: `tests/i18n.py`, `v36`, `v36_lang`, `v36_viewer_lang`, `tools_lang`; `dist\` built; page opened with `#lang=it` in Chrome (visual layout check). Not tested on Windows or Edge.
- **To update later**: the manual § 7.49 to § 7.51 ("same keys" in `tests/i18n.py`) and the language list in the README and the procedures (documents of the next batch); Spanish and German.

### 01/12/2026: `tests/i18n.py`: a language other than French and English may be incomplete (batch 1.13.33)

- **Request** (Klaatou): a user has started a partial Italian translation, and adding Italian, Spanish and German has been decided. Until now the test required every language to have exactly the same keys as French; a partial `it.json` would have failed the `rapide` CI job (blocking), and every batch adding keys would have forced all languages to be updated at the same time.
- **Done** (`tests/i18n.py` only, no page or tool code): French and English stay complete and identical. Any other language must have `_name`, no empty value, **no key unknown to French** (except the plural forms `.zero`, `.two`, `.few`, `.many` of a `.one` / `.other` pair) and **the same markers** `{0}`, `{1}`... as French for every key it translates; missing keys are not an error (English, then French, replace them at run time: `src/i18n.js`, `src/i18n_py.py`). The test prints an `[INFO]` line with the translated share.
- **Tried here**: with no other language (unchanged); with a valid partial `it.json` (passes); with an unknown key, a wrong marker, an empty value, a missing `_name` (each fails); `dist\` built with this file. Not tested on Windows.
- **To update later**: the manual § 7.51 (French and English) still says `tests/i18n.py` checks the "same keys"; to be corrected with the documents of the Italian batch.

### 30/11/2026: CI: `v33` independent of the machine's slowness, browser job timeout raised to 600 s (batch 1.13.32)

- **Found by** the second run of the browser job (CI no. 4, 30/11/2026): 138 of 140 tests passed; `v33` stopped at 300 s after one failure (section 5 ter, "flying towards a tile that is not ready": the avatar does stop at the edge, x 419.20 for a limit of 420.0, but `waiting` is false); `chat_replie` ("chat unfolded by default") failed.
- **Reproduced here** (Chrome, CPU saturated by six loops on two cores): `v33` gives exactly the same values (419.2; 420.0; false) and takes 391 s; without load it passes.
- **Cause** (`src/core.js`, `tilesStatus`): a walk step blocked by a missing tile sets `TL.waitT` (`markWait`) and `waiting` stays true for only 600 ms (`now - TL.waitT < 600`, real time). The test read `tilesState()` in a second call after the walk: on a slow machine the round trip exceeded 600 ms. The page behaves correctly.
- **Done**: `tests/v33.py` reads `waiting` in the same call as the walk. `.github/workflows/ci.yml`: `--delai 600` instead of 300 (`v33` exceeds 300 s on a loaded machine). No `dist\` file.
- **Not solved**: `chat_replie` does not reproduce here (6 passes out of 6, load included) and had passed on the first CI run; cause unknown, to watch on the next run. The other tests reading `waiting` (`tuiles`, `v31`) do so with a pending tile (`TL.pending`), without the 600 ms window.
- **To update later**: read the next run of the browser job.

### 30/11/2026: `--scan-sites`: two configs with the same room no longer overwrite each other's card (batch 1.13.31)

- **Found by** Klaatou while adding a region to his map: `--scan-sites --prune-missing` wanted to remove the new region's card, and two other cards showed an address "update" on every scan, twice.
- **Cause** (`src/gen_tpl.py`, `scan_sites`): a card is recognised first by its `room`. Two `NOM.config.json` files with the same `room` (a config copied from another region without changing the room, an old folder kept) attached to the same card and each rewrote its `url` (and `thumb`) in turn; the card of the copied region was never seen, so `--prune-missing` removed it.
- **Done**: the scan reports on the error output the configs that share a `room` and leaves them alone: their card is neither added, changed nor removed (even with `--prune-missing`). As soon as each region has its own room, the scan works normally again. Text `py.glb2html.scan.dup` (French and English). `register_region` (`--register`) is not touched: it updates by room by design.
- **Tried here**: `tests/v49.py`, new section 4 (two shared rooms, card untouched, nothing removed, second pass without change, opposite direction). Not tested on Windows.
- **To update later**: the manual and procedures (`--scan-sites`) do not mention this warning yet; `python build.py` changes `dist\glb2html.py` and `dist\glb-viewer.html` (which embeds `glb2html.py`).

### 30/11/2026: three outdated tests put right: `samples`, `v36_lang`, `v37` (batch 1.13.30)

- **Found by** continuous integration (first run of the browser job, 30/11/2026); no page or tool code changes, no `dist\` file.
- **`tests/samples.py`**: the `presence_bans.sample.json` example has held 3 bans since 1.13.25 (entry with `room`); the test expected 2. Changed to 3.
- **`tests/v36_lang.py`**: the page is in French, but the help group title is displayed in capitals (`.grp b.gt{text-transform:uppercase}`, `template.html:211`) and `innerText` returns it that way ("DÉPLACEMENT"); the test looked for "Déplacement". The comparison now ignores case.
- **`tests/v37.py`**: at 260 px wide the help needs 1036 px of height and has 878 (`max-height` of `#walkHint`, `overflow:auto`, measured in Chromium on Linux): it scrolls, as the CSS intends. The test required no scrollbar; it now accepts scrolling when the maximum height is reached. Probable cause of the gap: the Linux monospace font is wider than Consolas (not tested on Windows here). The "Voice" group (118 px) is not the only cause: without it the content would still be 918 px.
- **Still to update**: read the next continuous integration run; make the browser job blocking once it is green.

### 30/11/2026: viewer: `modelLazy` (--model-lazy) forgotten since 1.12.39, exported script crashed (batch 1.13.29)

- **Found by** continuous integration (first run of the browser job, 30/11/2026): `tests/v23.py` and `tests/modulaire.py` (config keys of the viewer .zip differ from the script's, gap `modelLazy`), `tests/v33.py` (the script exported by the viewer crashes: `NameError: name 'MODEL_LAZY' is not defined`).
- **Cause** (`src/viewer_tpl.html`): batch 1.12.39 added `modelLazy` to `glb2html.py` (`build_cfg`, `--model-lazy`, `MODEL_LAZY` constant) without mirroring it in the viewer: no default value, no .zip config, no constant in the exported script, no command line, no Reset button, no remembered settings, no editor row. The exported script called `build_cfg(model_lazy=MODEL_LAZY)` with a constant that was never written.
- **Done**: `modelLazy` (150 by default, 0 to 500) added to each of these places, with the "Loading distance of zone models" row in the editor (French and English). In the viewer itself the value has no on-screen effect (`core.js` loads every model while the zone editor is open); it is used by exported files.
- **Still to update**: `python build.py` changes `dist\glb-viewer.html`; `REFERENCE_JSON.md` and the manual § 5.21 do not yet say the viewer sets `modelLazy`; the three outdated tests found by the same run (`samples`, `v36_lang`, `v37`) are to be handled in a separate batch.

### 30/11/2026: GitHub Actions continuous integration (batch 1.13.28)

- **Request** (Klaatou): after the repository security review, add continuous integration: the tests existed but only protected `main` when run by hand.
- **Done**: new file `.github/workflows/ci.yml`, run on every push to `main`, every pull request and on demand. **Fast** job (blocking): `python build.py`, `tests/dist_a_jour.py` (fails if `dist\` is out of date), then the tests that do not use `playwright`. **Browser** job (non-blocking, `continue-on-error`, until its first real run has been read): headless Chromium, ffmpeg, `tests/tout.py --sauf "^gui$"`, the `tests_logs\` logs kept as a run attachment. Python 3.11.
- **Measured here**: on Linux, 41 of the 47 tests without a browser pass; the other 6 fail because the sandbox cannot download three.js (jsDelivr refused). Browser tests: not measured here. **The workflow itself could not be tried here** (GitHub Actions does not run there): only the YAML syntax is checked.
- **Still to update**: read the first run on GitHub (Actions tab); make the browser job blocking once it is green; contributor documents (`docs/en/DEVELOPPEMENT.md`) not touched.

### 28/11/2026: Voice window: the X key unticks the open microphone, key field without a password type, Voice and Moderation windows offset (batch 1.13.27)

- **Request** (Klaatou): (1) the X key must untick "Open microphone"; (2) the Voice and Moderation windows open at the same place and overlap: put Moderation below Voice; (3) with the Voice window left open, the icon of his password manager blinks on the key field, every second.
- **Cause of (3)** (`src/template.html`, `vDraw` and `mDraw`): the whole window was rebuilt every second (Voice) or every 5 s (Moderation), so a new `type="password"` field was created each time, and the password manager spotted it again.
- **Done**: (1) X, and the Talk button, untick the checkbox: you talk while the key is held, then the microphone closes; the X key also works when the checkbox or the volume slider has the focus (before: ignored, because the window held back every key and the text-typing test took these controls for text); (2) Moderation opens below Voice, its height adapts to the screen; (3) the key field is created once and stays the same element; it is a text field masked by CSS (`-webkit-text-security`) when the browser handles it, otherwise it stays a password field; the window is no longer rebuilt when nothing changed (same state signature).
- **Tried here**: `tests/voix_page.py` (new section: X unticks and you talk while it is held, X with the slider focused, Talk button, masked text field never recreated, windows without overlap); voice, DJ, moderation suites and `smoke`.
- **Not tried**: Windows, Edge (Klaatou's password manager), Firefox (the CSS masking may be missing there: the key would then stay a password field), touch.
- **Still to update**: manual § 7.60 (X key, tooltips, choosing the speaker), histories.

### 28/11/2026: Voice window: Talk button kept dark with the open microphone, tooltips, choosing the speaker (batch 1.13.26)

- **Request** (Klaatou): (1) with "Open microphone", the "Talk (X key)" button must stay dark like when X is held; (2) tooltips on the buttons, especially for speaker mode, with the way to choose the visitor who gets the speaker role.
- **Cause of (1)** (`src/template.html`, `vDraw`): the guard that protects typing the room key skipped the redraw as soon as any `INPUT` had the focus; the checkbox ticked by the click is one, so neither the immediate redraw nor the one-second ones happened (with the X key the checkbox has no focus: it worked). Same defect for the "Mute the audience microphones" checkbox (the "Audience microphones are muted" state did not show right away).
- **Done**: the guard now only covers text fields and the volume slider, not checkboxes; a tooltip (`title`) on every button, checkbox and field of the Voice window, in French and English; the one of "Give the floor" names the visitor; the text above the list says how to choose the speaker ("Give the floor" next to the visitor's name in the list, room key required).
- **Tried here**: `tests/voix_page.py` (new section: button dark right away and durably, back to normal when unticked, mute checkbox, non-empty tooltips, tooltip naming the visitor); the test fails on the previous code.
- **Not tried**: Windows, Edge, touch (no `title` tooltip on touch screens).
- **Black dot on the tab**: not a defect, it is the browser's recording indicator while the microphone stream is open (`vStop` releases it); unchanged.
- **Still to update**: manual § 7.60 (tooltips, choosing the speaker), histories.

### 28/11/2026: documents: moderation from the page, voice help (batch 1.13.25)

- **Request** (Klaatou): write down the link to give a creator and the launch parameter of the presence server.
- **Done**: manual § 10.30 (setup: no option to add, `visits-key SALON`, address followed by `#mod` or `&mod`), `REFERENCE_JSON.md` (`room` field of `presence_bans.json`), example `presence_bans.sample.json`, README, `SIMPLE_PROCEDURES.md`.
- **Not done**: `DEVELOPPEMENT.md` (nothing to change there).

### 28/11/2026: moderation from the page: kick and ban by creators, per-room bans (batch 1.13.24)

- **Request** (Klaatou): moderation (kick, ban) only existed in the presence server's console, out of reach of region creators; the host cannot always be available.
- **Done**: "Moderation" window in the page (button shown with `#mod` in the address or a remembered room key): list of the room's visitors, Kick, Ban (minutes, reason), list of the room's bans, Unban, with the room key (the one for the visits log). Server: `mod` message (`list`, `kick`, `ban`, `unban`), `moderr` answer, `--no-mod` option, the same key-attempt limits as the visits log. A ban placed from the page carries `room` and only applies to that room; console bans and old files stay valid for the whole server; the `bans` console writes "[room X]".
- **Tried**: `tests/presence_mod.py` (24 checks), `tests/mod_page.py` (12), regressions `tests/presence_voice.py`, `tests/presence_live.py`, `tests/voix_page.py`, `tests/live_page.py`, `tests/v48.py`, `tests/v51.py`, `tests/ipv6.py`, `tests/oublier.py`, `tests/console.py`. **Not tried**: Windows, Edge.
- **Documents**: manual § 7.67 and § 10.30, procedure 5, `CREATORS.md`, history.

### 28/11/2026: help (H): voice, X key and Voice button (batch 1.13.23)

- **Request** (Klaatou): the viewer's help window said nothing about voice.
- **Done**: in walking mode (walk), a "Voice" group appears in the help (H) when voice is available: Voice button, X key held to talk, microphone cut by the speaker or by a live DJ. Absent with `--no-voice`. Keys `page.help.g.voice` and `page.help.voice.*` (fr, en). Test added to `tests/voix_page.py`.

### 28/11/2026: documents: microphones muted during a live DJ and speaker / mute console commands (batch 1.13.22)

- **Request** (Klaatou): "go for the docs" after batch 1.13.21.
- **Done**: manual (§ 7.60: microphone muted during a live DJ; § 10.28: console commands `orateurs`, `orateur`, `muet`, in place of "no console command"; new § 10.29: `--live`, `--live-every`, the `live` message, what Icecast needs; annex), procedures 5 (commands) and 11 (voice and DJ), README, histories (batches 1.13.21 and 1.13.22), in French and English; no code change. `docs/REFERENCE_OPTIONS.md` is rebuilt by `python build.py` (the `--live` and `--live-every` options have been in it since 1.13.21).
- **Not done**: `SIMPLE_PROCEDURES.md`, `CREATORS.md`, `REFERENCE_JSON.md` (the `--live` file is not a region configuration file), `DEVELOPMENT.md`.

### 28/11/2026: voice: mute during a live DJ (radio zone) and speaker / mute console commands (batch 1.13.21)

- **Request** (Klaatou): batch 2 of the mute: while a DJ is live on an Icecast stream, the microphones of those within range of its radio zone are muted (the others keep their voice); base radios, which run continuously, mute nothing. And the presence server console manages the rooms' speakers and mute.
- **Done** (`src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n`, `tests/presence_live.py`, `tests/live_page.py`): (1) server: option `--live FILE` (JSON list of "live" streams: the stream address as in the radio zone, or an object `{"url", "status"}`; the default status address is `status-json.xsl` at the stream's origin) and `--live-every N` (10 s by default, 5 at least); the page sends `{t:'live', urls:[...]}` (the streams of the radio zone the visitor is in, within range, whether he listens or not; empty list when leaving), the server reads `status-json.xsl` while a visitor is in a zone with a live stream: the stream is live when a mount point of the same path has a connected source (the live mount, falling back to the base mount, only shows up while a DJ is connected); each visitor concerned receives `{t:'live', on:true|false}` when his state changes; unreadable status once: state kept, twice in a row: microphones restored; (2) page: `voiceInfo().dj`, microphone closed while `dj` is true (the speaker too), key X and "Open microphone" without effect, message "Microphone muted: live DJ."; (3) console: `orateurs` (per room: speaker, audience microphones, number of visitors muted by a DJ), `orateur <n°|nom>` (gives the floor in his room), `orateur off <salon>`, `muet <salon> on|off` (a speaker is needed); the help lists them.
- **Tried here**: `tests/presence_live.py` (33 checks, real server and fake Icecast: streams, DJ arriving and leaving, leaving the zone, rate, unreadable status, console) and `tests/live_page.py` (real page, Chromium with a simulated microphone).
- **Not tried**: a real Icecast (only the shape of `status-json.xsl` is taken from its documentation), Windows, Edge, more than two visitors; a `hidden` mount does not appear in the status; AzuraCast and other radio managers are not read.
- **Still to update**: documents (manual, procedures, README, histories) in the next batch. **Public server**: `presence_server.py` 1.13.21 to deploy, with `--live` for the DJ mute; without it the page stays as before.

### 27/11/2026: documents: audience mute and explanation of batch 1.13.18 (batch 1.13.20)

- **Request** (Klaatou): explain the batch 1.13.18 defect more clearly ("offer" and "smaller identifier" were not meaningful) and document the audience mute.
- **Done** (documents only, no code): batch 1.13.18 entry rewritten in plain words; `MANUEL.md` and `MANUAL.md`: § 7.60 ("Mute the audience microphones" bullet: checkbox, closed microphone, questions through "Give the floor", limit), § 10.28 (`mute`, `nospeaker`, `welcome.mute`) and the additions annex; procedure 6.11; README; histories (batches 1.13.17 to 1.13.20).
- **Not tried**: voice on a real network, Windows, Edge.

### 27/11/2026: voice: audience mute in speaker mode (batch 1.13.19)

- **Request** (Klaatou): the speaker can mute the audience microphones (checkbox in the "Voice" window, with the room key); questions reuse "Give the floor"; when the speaker ends, everybody is unmuted; the state is also given to people who arrive.
- **Done** (`src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n`): (1) server: message `{t:'speaker', key, mute:true|false}` (room key, a speaker is required: otherwise `speakererr` `nospeaker`); the state is broadcast in `{t:'speaker', id, mute:true}` (no `mute` = microphones free) and given to newcomers by `welcome` (`mute`); it falls when the speaker stops, leaves or becomes a spectator, and stays when the floor goes to another visitor; (2) page: microphone closed for everybody but the speaker, key X and "Open microphone" have no effect (message "Microphone muted by the speaker."), checkbox "Mute the audience microphones" in the speaker's "Voice" window; (3) reception: while the mute is on, only the speaker's voice is played (a modified page that still sends is not heard by up-to-date pages) and there are no proximity links between audience members; the speaker does not hear the audience.
- **Limit**: voice goes from browser to browser, without a server: the mute is applied by each visitor's page; a modified page can ignore it on its own side. This is not a security guarantee.
- **Not tried**: Windows, Edge, a real network, more than three visitors.
- **Still to update**: nothing (documents done in batch 1.13.20). **Public server**: `presence_server.py` 1.13.19 to deploy (the mute does not exist without it).

### 27/11/2026: voice: the voice of the one who answers the offer is sent (batch 1.13.18)

- **Finding** (while trying the next batch): when two nearby visitors talk, their browsers connect directly; in each pair, the one who arrived first in the room (the server gives each visitor a number on arrival) starts the connection. **In each pair, the visitor who arrived later did not send his voice to the one who arrived earlier**: the first to arrive did not hear the second, while the second heard the first, and the link showed "connected" on both sides. Nothing to do with speaker mode or "Give the floor": it affected every pair of visitors, the speaker included (a speaker who arrived after a listener was not heard by him). The batch 1.13.15 tests only measured audio in one direction.
- **Cause**: `src/core.js`, `vOpen` prepared an audio line carrying the microphone on both sides; on the side of the visitor who arrived later, the connection created another one (without microphone) from the other's proposal, and the one that carried the microphone stayed unused.
- **Done** (`src/core.js`): only the offerer creates its audio line; the answerer, after receiving the offer, sets its audio lines to send and receive and attaches its microphone before answering.
- **Tests**: `tests/voix_page.py`: new check of the audio in the other direction (fails without the fix: 0 bytes received).
- **Not tried**: Windows, Edge, a real network, more than three visitors.
- **Still to update**: no document describes this mechanism.

### 27/11/2026: documents: `visits-key ROOM` identical in both languages (batch 1.13.17)

- **Finding**: `verif_trad.py` gave 1 error on the manual and 1 on the procedures since batch 1.13.16: the inline code `visits-key SALON` (FR) was not identical to `visits-key ROOM` (EN); the check had not been run before that batch was delivered.
- **Done** (documents only): `MANUEL.md` (§ 7.60, § 10.28) and `PROCEDURES.md` (procedure 6.11) write `visits-key ROOM`, like § 10.3; `verif_trad`: 0 errors on the manual and the procedures.

### 27/11/2026: documents: voice (batch 1.13.16)

- **Request** (Klaatou): adapt the manuals and other documents to voice; in the manual, state that connecting to someone to talk exposes one's IP address (the page itself shows no warning); state clearly that voice may not get through on some networks and that a relay server (TURN) may be a later evolution.
- **Done** (documents only, no code): `MANUEL.md` and `MANUAL.md`: § 7.60 ("Voice" window, 30 m range, spatial sound, X key, speaker mode, IP address) and § 10.28 (`--no-voice`, `--ice`, `rtc` and `speaker` messages, TURN not handled, no console command) and additions annex; `PROCEDURES.md` (FR) and `PROCEDURES.md` (EN): procedure 6.11; FR and EN README; FR and EN histories (batches 1.13.14 to 1.13.16).
- **Not tried**: voice on a real network with STUN.

### 27/11/2026: page: voice between visitors, "Voice" window, speaker mode (batch 1.13.15)

- **Request** (Klaatou): follow-up of lot 1.13.14: the page side (microphone, connections, spatial sound, key field, "Give the floor").
- **Done** (`src/core.js`, `src/template.html`): (1) WebRTC engine in the page: one audio link per nearby visitor (opened at 30 m or less, closed beyond 36 m, 8 links at most), the lowest id makes the offer, signalling through `rtc`; (2) spatial sound (PannerNode, linear volume from 1 m to 30 m); (3) speaker mode: the speaker's voice is sent to everyone, no distance (20 listeners at most, an estimate), announced by `speaker`; (4) a failed link is not retried before 60 s; (5) "Voice" button (shown when the server has voice) and window: start mic + listening or listen only, stop, talk by holding the X key or open mic, volume, nearby visitors with state, speaker: room key field (kept in the browser, `web3d.vkey`), "Become speaker", "End speaker", "Give the floor"; (6) API `voiceOK/voiceOn/voiceStart/voiceStop/voiceTalk/voiceVolume/voiceInfo/voiceStats/voiceSpeaker/voiceSpeakerOff` and `onVoice/onVoiceErr`; (7) no IP address message (Klaatou's request).
- **Fixed during testing**: a "hi" sent before the other visitor turned voice on was lost and the two never connected; a received "hi" now always gets an answer.
- **Tests**: new `tests/voix_page.py` (27 checks, two then three Chromium with a simulated microphone: links, received audio, X key, distance, speaker at 100 m, stop, listen only, refused microphone, `--no-voice`).
- **No console command** to remove a speaker (removed with the key in the page, by leaving or by turning voice off).
- **Not tried**: Windows, Edge, real network and real STUN server, touch screen, more than 3 visitors.
- **Still to update**: manual, procedures, histories.

### 27/11/2026: presence server: voice, part one (signalling and speaker mode by the room key) (batch 1.13.14)

- **Request** (Klaatou): add voice dialogue between visitors, without another server for the audio (WebRTC from browser to browser: the presence server only does the signalling); a "speaker mode" to unblock a session (conference) before going through Icecast, to be given **without** the server console.
- **Done** (`src/presence_server.py`): (1) message `{t:'rtc', to, d}` relayed to a visitor of the same room, who receives `{t:'rtc', id, d}` (nothing for the sender); `rtcerr` errors (`off`, `rate`, `gone`, `self`); `d` of 3000 characters at most (the server only accepts 4096 bytes per message), 200 messages per 10 s and per visitor; never broadcast, kept or logged; (2) options `--no-voice` and `--ice stun:ADRESSE:PORT` (repeatable, 4 at most, `stun:` or `stuns:` only, none by default: nothing goes to a third party without it); the `welcome` message carries `voice`, `ice` and `speaker`; (3) speaker mode: `{t:'speaker', key, to?}` with the room key (the one of the visits journal, created by the `visits-key` command) makes visitor `to` the speaker, or oneself without `to`; `{t:'speaker', key, off:true}` ends it, and `{t:'speaker', off:true}` without a key by the speaker himself; the room (spectators included) receives `{t:'speaker', id}` (0: nobody); `speakererr` errors (`off`, `key`, `rate`, `gone`); the floor is lost when the speaker leaves or becomes a spectator; "speaker" event in the log, never the key; does not need `--visits`, only a room key; (4) the key check of `visits_answer` becomes `vkey_check`, shared: the same 5 refusals per minute and per address for the visits journal and for speaker mode. Eight texts in `fr.json` and `en.json`.
- **Tests**: new `tests/presence_voice.py` (relay, errors, too big, rate, `--no-voice`, `--ice`, speaker mode, key attempt limit, console without content or key).
- **Not done yet**: the page (microphone, connections between visitors, spatial sound, key field, "Give the floor" menu): next batch. **Not tried**: Windows, a real browser, a real STUN server.
- **Still to update**: manual (options `--no-voice` and `--ice`, `rtc` and `speaker` messages), procedures, histories, `REFERENCE_OPTIONS.md` (rebuilt by `python build.py`).

### 24/11/2026: glb2html.py: `.bak` backup of zones and config, the region's own zones file never rewritten by itself (batch 1.13.13)

- **Request** (Klaatou): the "place a model with `glb2html.py`" procedure had `NOM.zones.json` copied to a temporary folder; why not edit it in place and give it to the script, and why does the script not keep a copy?
- **Finding** (tried): `--zones-only --zones NOM.zones.json` (the region's own file) reads it then **rewrites it as a public profile**: `private` zones (home-automation command…) vanish from it, with no backup. `NOM.config.json` is also overwritten without backup by `--config-only`, `--update` and generation. `--update` and `--tiles` already knew not to rewrite a file given as both source and destination.
- **Done** (`src/gen_tpl.py`): (1) `zones_same_file`: when `--zones` designates the region's `NOM.zones.json` (`--zones-only`, including a standalone page with `--zones-live`, `--config-only`, generation from a `.glb`), the file is read for checking (the report points out refused zones and ignored keys) and is not rewritten; (2) `ecrire_avec_bak`: before overwriting `NOM.zones.json` or `NOM.config.json` whose content changes, the old one is kept as `NOM.zones.json.bak` / `NOM.config.json.bak` (only the most recent) and the script says so; identical content: no `.bak`. One text in `fr.json` and `en.json`.
- **Tests**: new `tests/zones_bak.py` (8 checks: first write without `.bak`; the region's own file given as source never rewritten with `--zones-only`, `--config-only` and on regeneration, private zone kept; another source: `.bak` then public version; same content: no `.bak`; config `.bak` with `--config-only` and `--update`).
- **Test adapted**: `tests/modulaire.py` now expects `boite.config.json.bak` beside the region's files (the test's `--config-only` command changes the config, so the old one is kept).
- **Documents**: `SIMPLE_PROCEDURES.md` § 18 (variant rewritten: `NOM.zones.json` is edited in place after a copy, the `glb2html.py` check is optional and harmless, `-o` only names the region), manual § 6.1 and annex, histories.
- **Not tried**: Windows; `--tiles` with a freshly modified zones file (path already protected before this batch).

### 24/11/2026: viewer: the model of a `model` zone is read from the region folder (batch 1.13.12)

- **Request** (Klaatou): a picture zone is read from the region folder picked in the viewer (for example `medias`); a `.glb` model was not: it had to be copied next to `glb-viewer.html` and the viewer served over http.
- **Cause**: `src/core.js`, `mdlLoad`: the model was loaded by a plain web request (`freshFetch(imageUrl(...))`) and did not go through the folder reader (`imageResolver`) that the viewer gives to pictures.
- **Done**: in the viewer, `mdlLoad` first asks the picked region folder for the file (same reader as pictures, subfolder accepted) and keeps the usual web request when no folder is picked or the folder does not have the file. The published page has no folder reader: nothing changes for it. The "Choose the region folder (model preview)" button appears in the form of every zone that carries a model (`model` zone, link, portal, command, radio, music with a `model`); the folder is remembered as for pictures. Two texts in `fr.json` and `en.json`.
- **Tests**: new `tests/modele_dossier.py` (no folder: only the model next to the page is read, a missing file shows nothing; wrong folder refused; right folder: the file in the folder comes before the one next to the page, subfolder read, a model missing from the folder keeps the usual address; reload: folder remembered). 5 checks fail without the batch.
- **Documents**: manual § 5.23 and annex, `PROCEDURES_SIMPLES.md` § 18 (viewer step corrected, **new variant without the viewer with `glb2html.py`**), histories.
- **Not tried**: Edge, Windows; the real folder picker (replaced here by an OPFS folder, as for pictures); a `.glb` of several MB.
- Files: `src/core.js`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/modele_dossier.py` (new), `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/PROCEDURES_SIMPLES.md`, `docs/en/SIMPLE_PROCEDURES.md`, FR and EN histories, `VERSION`, both CHANGELOGs; `dist\` and `VERSIONS.json` come from `python build.py`.

### 24/11/2026: viewer editor: name per language and link title (batch 1.13.11)

- **Request** (Klaatou): the viewer's editor only showed the raw `label`: no field for `labels` (name per language) nor for `linkTitle` (link title, 1.13.5).
- **Cause**: `src/viewer_tpl.html`, `renderZoneList`: the form had a single "Displayed name" field (`label`); `labs` and `ltitle` were kept as they are when the zones are read back (`getZones` / `setZones`) but had no field to type them.
- **Done**: two fields under "Displayed name" for every zone, "Displayed name in French" and "Displayed name in English" (`labels`, 60 characters); typing one language reads the current zone again, so it does not lose the other; emptying both removes the key. A "Link title" field (`linkTitle`, 120 characters) for a link zone, a picture with a link and a video screen with a link action; absent for the other zones. Three texts in `fr.json` and `en.json`.
- **Tests**: new `tests/editeur_labels.py` (fields present or absent depending on the zone, typing both languages, titles, reverse direction: emptying one language, both, the title; generated page and `NOM.zones.json`: `labels` and `linkTitle` written only when filled).
- **Not tried**: Edge, Windows; touch.
- **Documents**: manual § 5 and annex, `REFERENCE_JSON.md` § 11.4 (`labels` and `linkTitle` rows), histories.
- Files: `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/editeur_labels.py` (new), `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, FR and EN histories, `VERSION`, both CHANGELOGs; `dist\` and `VERSIONS.json` come from `python build.py`.

### 24/11/2026: README: five regions; manual: mkv tried in Firefox (batch 1.13.10)

- **Request** (Klaatou): fix the demo line of the READMEs ("two regions" while the demo has five) and note in the manual § 5.21 that `.mkv` clips were tried in Firefox.
- **Done**: `README.fr.md` and `README.md` line 9: "five regions linked by portals"; `docs/fr/MANUEL.md` and `docs/en/MANUAL.md` § 5.21 ("The file" bullet): a name without extension does not try `.mkv`, with its extension `.mkv` clips played online in Firefox (tried by Klaatou on 22/11/2026), other browsers not tried.
- **Checked**: `tests/readme_liens.py`; `verif_trad.py` on the manual pair: 0 errors; on the README pair: the same 3 errors as before the batch (document names), unchanged.
- Files: `README.fr.md`, `README.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, FR and EN histories, `VERSION`, both CHANGELOGs; `dist\` is unchanged.

### 24/11/2026: README: 3D models, combinable picture, mini player (batch 1.13.9)

- **Request** (Klaatou): announce the new zones in the README (the `.glb` models placed separately, which he also puts in the demo regions).
- **Done**: `README.fr.md` and `README.md` (feature list and "Zones" section): 3D models placed separately (§ 5.23), a picture can also be a portal, a radio, a music player or a command (§ 5.11), the floating window is called the "mini player".
- **Checked**: `tests/readme_liens.py`; `verif_trad.py` on the histories: 0 errors; on the README pair: the same 3 errors as before the batch (document names `docs/fr/…` and `docs/fr/…`), unchanged.
- **Not done**: the demo line of the README ("two regions linked by portals") is out of date, the demo has five; outside this batch.
- Files: `README.fr.md`, `README.md`, FR and EN histories, `VERSION`, both CHANGELOGs.

### 23/11/2026: documents of batch 1.13.7 (batch 1.13.8)

- **Request** (Klaatou): update the documents for batch 1.13.7 (first image of the video screens, click out of range).
- **Done**: `docs/fr/MANUEL.md` and `docs/en/MANUAL.md` section 5.21 (opening paragraph, preview, click out of range, tests, not tried) and the appendix (section 13, block "1.13.7"); `docs/fr/REFERENCE_JSON.md` and `docs/en/REFERENCE_JSON.md` section 11.4 (row `radius`); `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md`: one row.
- **Checked**: `verif_trad` on the three pairs: 0 errors; `readme_liens` passes.
- Files: `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `VERSION`, both CHANGELOGs; `dist\` is unchanged.

### 23/11/2026: video screens show their first image, and a click starts them out of range (batch 1.13.7)

- **Request** (Klaatou): on arriving in a region, video screens were black boxes, not even with the right proportions; they should show their first image (started but paused), and a click should start a screen even out of range.
- **Cause**: `src/core.js`, `videoPlane`: the screen was created dark (`color: 0x111111`) in 16:9, and the video was only created at the first play request, i.e. within `radius` and in view.
- **Done**: a screen in view and closer than `zoneInfoDist` (150 m by default) loads the start of its file (`preload="metadata"`, 4 loads at a time at most) without playing: its first image and its proportions replace the dark box; a screen behind the visitor or out of view loads nothing. The current image of a paused video is now sent to the graphics card (a `VideoTexture` only follows played frames: without this the preview stayed dark). Out of range, a click on a screen starts it, without sound, as long as it stays in view; a second click stops it; once out of view it stops and does not start again without a new click. Within range, nothing changes.
- **Tests**: `tests/zone_video.py` updated: the checks "nothing requested out of range" encoded the replaced behavior; they become: first image loaded, paused, right proportions, drawn on screen (pixels), `preload` metadata, no play, nothing requested for screens out of view; new checks for the click out of range (start, second click stops, does not restart by itself, stops when turning away, no sound for a sound screen).
- **Checked** (sandbox, Chromium): `zone_video`, `zone_video_liste`, `editeur_video_action`, `arbitrage_son`, `lien_image`, `zones_unifiees`, `zone_labels`, `v24`, `v34`, `v40`, `build_reference`, `samples`, `dist_a_jour`, `i18n`, `doc_options` and `readme_liens` pass.
- **Not tried**: Edge, Windows; the network volume of a large real file with `preload="metadata"` (only a small test file here).
- **Remaining to update**: the manual (section on video screens), at the validation of the batch.
- Files: `src/core.js`, `tests/zone_video.py`, `VERSION`, both CHANGELOGs; `dist\` and `VERSIONS.json` come from `python build.py`.

### 22/11/2026: documents of batch 1.13.5 (batch 1.13.6)

- **Request** (Klaatou): fix the documents concerned by batch 1.13.5 (zone names by language, title of a YouTube link).
- **Done**: `docs/fr/REFERENCE_JSON.md` and `docs/en/REFERENCE_JSON.md` section 11.4: new rows `labels` (in the "where it is" table) and `linkTitle` (in the settings table), `labels` in the keys used by an arrival point, new paragraph "Title of a YouTube link" (option `--link-titles`); `docs/fr/MANUEL.md` and `docs/en/MANUAL.md`: zone format paragraph (section 5), what the bubble shows (section 7.13) and the appendix (section 13, block "1.13.5"); `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md`: one row.
- **Checked**: `verif_trad` on the four pairs (reference, manual, histories): 0 errors; `readme_liens`, `i18n`, `dist_a_jour` pass.
- **Not done**: `REPRISE.md` (only delivered when Klaatou asks, rule 23); the options reference (`docs/REFERENCE_OPTIONS.md`) already comes from `python build.py`.
- Files: `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `VERSION`, both CHANGELOGs; `dist\` is unchanged.

### 22/11/2026: zone names by language and the bubble of a YouTube link (batch 1.13.5)

- **Request** (Klaatou): the name of a zone must follow the language of the page, and the bubble over a YouTube link must show the title of the video, not the address.
- **Done**: new optional key `labels` in the zones file, `{"fr": "...", "en": "..."}` (60 characters at most, other languages ignored): the page shows the name of its own language everywhere a zone name is shown (bubble, spawn list and buttons, prompts, toasts, Sound and State windows), then `label`, then the id. A zone without `labels` behaves as before; the same `{"fr", "en"}` object written in `label` itself is read as `labels` (never shown as "[object Object]"). Internally the key is `labs` (`labels` is already the list of stream names of the old radio format, which is still read as before). New optional key `linkTitle` on a link zone (or an image or video screen that opens a link): the title of the page of the link, shown on the second line of the bubble in place of the address. Without it, a YouTube link shows `youtube.com` (not the whole address); any other link still shows its address.
- **Where the title comes from**: not from the visitors' browsers (a hover would contact YouTube for each visitor). New option `glb2html.py --link-titles FILE` (a zones file, or a settings file with `zones`): asks the oEmbed service of YouTube once per YouTube link that has no `linkTitle`, writes it into the file (original kept in `FILE.bak`), then stops; a link whose title is not found is left as it is and reported; a `linkTitle` already written is never touched. The title is then in the generated page like any other key.
- **Mirrors**: `zoneIn`, `zoneOut`, `cleanZone`, `cleanLabs` (`core.js`) and `zone_in`, `zone_out`, `clean_zones`, `clean_labs` (`gen_tpl.py`) written together; `docs/REFERENCE_OPTIONS.md` rebuilt (new option).
- **Tests**: new `tests/zone_labels.py` (35 checks: names in `fr-FR` and `en-GB`, fallback to `label` then id, bubble with title / without title / other link, JS and Python give the same zones and the same output, round trip, old radio `labels` list not taken for a name, `--link-titles` on a list and on a settings file with a simulated oEmbed service, title already written, link not YouTube, title not found, service unreachable, second run).
- **Checked** (sandbox, Chromium): `zone_labels`, `zones_unifiees`, `zone_cast`, `radio_flux`, `radio_titre`, `bulle_radio`, `radio_memoire`, `zone_model`, `zone_frame`, `lien_image`, `zone_video`, `zones_url_cone`, `zone_audio`, `zone_apercu`, `zone_pochette`, `zone_distance`, `zones_numeros`, `image_zone`, `editeur_cone`, `editeur_video_action`, `arbitrage_son`, `v24`, `v34`, `v40`, `build_reference`, `samples`, `i18n`, `doc_options`, `readme_liens` and `dist_a_jour` pass.
- **Not tried**: the real oEmbed service of YouTube (no network in the sandbox: simulated by `WEB3D_OEMBED`, a variable that only exists for the tests); Edge, Windows.
- **Not done**: the editor of the viewer still shows and edits the raw `label` (the `labels` and `linkTitle` keys are kept and written back unchanged).
- **Remaining to update**: `docs/REFERENCE_JSON` section 11.4 (keys `labels` and `linkTitle`), the manual (zone names, bubble, option `--link-titles`) and the histories, at the validation of the batch.
- Files: `src/core.js`, `src/template.html`, `src/gen_tpl.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zone_labels.py` (new), `docs/REFERENCE_OPTIONS.md`, `VERSION`, both CHANGELOGs; `dist\` and `VERSIONS.json` come from `python build.py`.

### 22/11/2026: documents of batches 1.13.2 and 1.13.3 (batch 1.13.4)

- **Request** (Klaatou): fix the documents concerned by the radio batches 1.13.2 (bubble) and 1.13.3 (stream remembered).
- **Done**: `docs/fr/MANUEL.md` and `docs/en/MANUAL.md`: section 5.19 (the stream chosen is remembered for the zone; the sentence "leaving the zone goes back to the first stream" is removed), section 7.13 (what the bubble of a radio shows), section 7.66 (the `glb2html_radio_` key in the list of what the page keeps in the browser) and the appendix (section 13, block "1.13.2 to 1.13.4"); `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md`: one row per batch (1.13.2, 1.13.3, 1.13.4).
- **Checked**: `verif_trad` on the manual and on the histories: 0 errors; the old wording ("premier flux", "first stream", "+N") searched in the documents and READMEs: only the sentence above was concerned.
- **Not done**: `REPRISE.md` (section 5, rule "leaving the zone brings back the first stream"), only delivered when Klaatou asks for it (rule 23).
- Files: `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `VERSION`, both CHANGELOGs; `dist\` is unchanged.

### 22/11/2026: the stream chosen on a radio is remembered (batch 1.13.3)

- **Request** (Klaatou): the radio being listened to should be remembered, to be found again on coming back to the region.
- **Cause**: `RADIO.set` (`template.html`) put the chosen stream back to the first one at every entry into the zone (`selIdx = 0`), and the choice was kept nowhere. This was the rule noted in `REPRISE.md` ("leaving the zone brings back the first stream"); this batch replaces it.
- **Done**: choosing a stream in a radio zone with several streams is remembered **per zone**, as zone id -> stream address, in the browser (key `glb2html_radio_` + region, next to the other per-region keys). It is found again when coming back into the zone, after a reload of the page and at the next visit. If the remembered address no longer exists in the zone, the first stream is used; a damaged stored value is ignored; a radio with a single stream stores nothing; 200 zones at most. The bubble of a radio (batch 1.13.2) shows the remembered stream even when that radio is not the one playing. New in `template.html`: `pickIdx`, `pickSave`, `picks`; `RADIO.idxOf` uses them.
- **Tests**: new `tests/radio_memoire.py` (12 checks: first visit, choice kept, leaving and coming back, single stream, reload, bubble, vanished address, four kinds of damaged value; 5 of them fail without the batch); `tests/radio_flux.py` (the check "leaving the zone brings back the first stream" now expects the chosen stream) and `tests/bulle_radio.py` (global view: the remembered stream) follow the new rule.
- **Checked** (sandbox, Chromium): `radio_memoire`, `radio_flux`, `radio_titre`, `bulle_radio`, `zone_cast`, `arbitrage_son`, `zone_model`, `v24`, `v34`, `i18n` and `dist_a_jour` pass.
- **Not tried**: Edge, Windows; the choice made from the Sound window list (same `RADIO.setIdx` as the State window list, tested through the latter).
- **Remaining to update**: manual section on the radio (the sentence "leaving the zone brings back the first stream", FR `docs/fr/MANUEL.md` line 750 and its English counterpart), at the validation of the batch.
- Files: `src/template.html`, `tests/radio_memoire.py` (new), `tests/radio_flux.py`, `tests/bulle_radio.py`, `VERSION`, both CHANGELOGs; `dist\` and `VERSIONS.json` come from `python build.py`.

### 22/11/2026: the bubble of a radio shows the stream name (batch 1.13.2)

- **Request** (Klaatou): the bubble that appears over a radio showed the stream address; it should show the stream label, and best of all the label of the stream chosen and playing.
- **Cause**: `zoneTipText` (`core.js`) built the second line from `streams[0][1]`, the address of the first stream, followed by " ... +N" when there were several; the stream chosen in the Sound window (`selIdx`, inside `RADIO`) was out of its reach.
- **Done**: the second line is now the name of the chosen stream when this radio is the one being listened to, otherwise the name of its first stream (the one that would start); a stream without a name keeps its address; the " ... +N" is gone. New function `castTipSub` and hook `viewer.castTipIdx` in `core.js`, set by `template.html` to the new `RADIO.idxOf`; the cache key of the bubble now includes its second line (a change of stream shows at the next mouse move).
- **Numbering**: 1.13.2; 1.13.1 stays reserved for the README batch, not applied yet.
- **Checked** (sandbox, Chromium): new test `tests/bulle_radio.py` (fails on 1.13.0, passes now); `zone_cast`, `radio_flux`, `radio_titre`, `arbitrage_son`, `zone_model`, `v24`, `v34`, `i18n` and `dist_a_jour` pass.
- **Not tried**: Edge, Windows, touch screens (no hover there).
- **Remaining to update**: manual and procedures, if they describe the bubble of a radio zone (to check at the validation of the batch).
- Files: `src/core.js`, `src/template.html`, `tests/bulle_radio.py` (new), `VERSION`, both CHANGELOGs; `dist\` and `VERSIONS.json` come from `python build.py`.

## 1.13.0 (21/11/2026)

### 21/11/2026: release 1.13.0: video screens, private messages, one sound at a time, unified zones and placed models

- **Release**: 1.13.0 (21/11/2026), decided by Klaatou, gathers batches 1.12.1 to 1.12.45 (described below, under this same heading). The minor number goes up: features were added since 1.12.0. This batch only changes `VERSION` and the documents (manual title, overview, histories, this log); `dist\` and `VERSIONS.json` are unchanged.
- **Per-file numbers**: `index.html`, `glb-viewer.html`, `glb2html.py` 1.12.42; `carte.html` 1.12.39; `oar2glb.py` 1.12.27; `presence_server.py` 1.12.30; unchanged: `glb2tiles.py` 1.11.12, `oars2site.py` 1.10.25, `web3d_gui.py` 1.10.31, `diag_carte.py` 1.10.2, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4. **`presence_server.py` changes** (1.10.37 to 1.12.30): hosts must replace it for private messages.
- **Tried by Klaatou**: private messages (21/11/2026, "it works"); the click on the model of a radio (1.12.40, "perfect"); the video tests pass on his machine (21/11/2026). **Not tried here** (Linux sandbox): Windows, Edge, Firefox, Safari, a real touch screen; on his screen: the cone off on his own zones, a large `.glb` in `modelLazy` on a real network, `solid` on a real building, a video screen with `link` or `portal` / `ha`.
- **Known documentation debt**: none; the French / English pairs of documents give 0 error in `verif_trad` (21/11/2026).
- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, rebuilt by `python fabriquer_paquets.py` after `VERSION` is set to 1.13.0), English then French:

  > **Web_3d 1.13.0: mini player, video screens, one sound at a time, private messages**
  >
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead. **Presence server hosts**: replace `presence_server.py` (now 1.12.30) to get private messages.
  >
  > ### What's new
  >
  > **1. Mini player (floating window)**
  >
  > - A link zone, or an image zone that has a link, can now open its page, or a YouTube video or playlist, in a small floating window on top of the page. You can move it, resize it and close it; you never leave the region.
  > - It is not a video screen: the mini player floats over the page, while a video screen (next item) is part of the 3D scene, on a wall.
  >
  > **2. Video screens (inside the 3D scene)**
  >
  > - New zone type `video`: a screen on a wall of the region. The video starts when you walk up to it, a click pauses it, and only the nearest screen talks.
  > - A screen can play a list of videos (previous / next buttons), and can also be a link, a portal or a Home Assistant command.
  >
  > **3. One sound at a time**
  >
  > - The radio, the music, the video screens and the YouTube mini player no longer play over each other: you hear the nearest source. New mute button and **N** key (for No sound).
  >
  > **4. Private messages**
  >
  > - Click a visitor's avatar, or his name in the chat, to write to him, or type `/dm name message` (`/mp` and `/pm` work too). Each conversation has its own window: you can move it, shrink it or close it without losing the text, and a new message makes it blink. Buttons Ignore and Save the chat. Hosts can turn private messages off.
  >
  > **5. Zones**
  >
  > - An image zone can now also be a portal, a radio, a music player or a Home Assistant command: the picture itself is the door, the radio, and so on.
  > - New zone type `model`: place your own 3D model (a `.glb` file) in the region. On its own it is just decoration; give it a link, a portal, a command, a radio or a music and it becomes clickable.
  > - Radio and music zones also work in the overview of the region (outside walk mode).
  > - A radio or music zone can show an illustration (an image) in the Sound window, with an optional link that opens a web page in a new tab.
  > - Creators who have their own zone files in the old format can convert them using this script: `python glb2html.py --convert-zones FILE`; the original is preserved as a `.bak` file.
  >
  > **6. Other changes**
  >
  > - Effect proposals: when a region has shiny materials, the page used to pop up a message offering to turn on Reflections (and Light rendering). It now shows a blinking ✦ icon next to Settings; click it to see the question. Settings > "Effect proposals" brings the message back.
  > - The **B** key, which hides the chat panel, works again after a chat message is sent.
  > - The OAR conversion process (`oar2glb`, used by `oars2site`) no longer halts when `convoar` writes an object name ending in a backslash, and it now clearly indicates when an OAR file is corrupted.
  > - Documents and examples brought up to date, in English and French.

  > **Web_3d 1.13.0 : mini lecteur, écrans vidéo, un seul son à la fois, messages privés**
  >
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier. **Hébergeurs du serveur de présence** : remplacer `presence_server.py` (maintenant 1.12.30) pour avoir les messages privés.
  >
  > ### Nouveautés
  >
  > **1. Mini lecteur (fenêtre flottante)**
  >
  > - Une zone lien, ou une zone image qui a un lien, peut maintenant ouvrir sa page, ou une vidéo ou une liste YouTube, dans une petite fenêtre flottante par-dessus la page. On peut la déplacer, la redimensionner et la fermer ; on ne quitte jamais la région.
  > - Ce n'est pas un écran vidéo : le mini lecteur flotte au-dessus de la page, alors qu'un écran vidéo (point suivant) fait partie de la scène 3D, sur un mur.
  >
  > **2. Écrans vidéo (dans la scène 3D)**
  >
  > - Nouveau type de zone `video` : un écran sur un mur de la région. La vidéo démarre quand on s'en approche, un clic la met en pause, et seul l'écran le plus proche parle.
  > - Un écran peut jouer une liste de vidéos (boutons précédent / suivant), et servir aussi de lien, de portail ou de commande Home Assistant.
  >
  > **3. Un seul son à la fois**
  >
  > - La radio, la musique, les écrans vidéo et le mini lecteur YouTube ne se superposent pas : on entend la source la plus proche. Nouveau bouton muet et touche **N** (comme No sound).
  >
  > **4. Messages privés**
  >
  > - Un clic sur l'avatar d'un visiteur, ou sur son nom dans le chat, pour lui écrire, ou taper `/mp pseudo message`. Chaque conversation a sa fenêtre : on peut la déplacer, la réduire ou la fermer sans perdre le texte, et un nouveau message la fait clignoter. Boutons Ignorer et Enregistrer le dialogue. Les hébergeurs peuvent couper les messages privés (ils passent aussi par le serveur de présence).
  >
  > **5. Zones**
  >
  > - Une zone image peut maintenant être aussi un portail, une radio, une musique ou une commande Home Assistant : l'image elle-même est la porte, la radio, etc.
  > - Nouveau type de zone `model` : on pose son propre modèle 3D (un fichier `.glb`) dans la région. Seul, c'est un décor ; avec un lien, un portail, une commande, une radio ou une musique, il devient cliquable.
  > - Les zones radio et musique marchent aussi en vue d'ensemble de la région (hors Promenade).
  > - Une zone radio ou musique peut afficher une illustration (une image) dans la fenêtre Son, avec un lien facultatif qui ouvre une page web dans un nouvel onglet.
  > - Les Créateurs qui ont leurs propres fichiers de zones selon l'ancien format peuvent les convertir avec ce script : `python glb2html.py --convert-zones FICHIER` ; l'original est gardé en `.bak`.
  >
  > **6. Autres changements**
  >
  > - Propositions d'effets : quand une région a des matériaux brillants, la page affichait un message pour proposer d'activer les Reflets (et le Rendu léger). Elle affiche maintenant une icône ✦ qui clignote à côté de Réglages ; un clic affiche la question. Dans Réglages la case « Propositions d'effets » remet le message.
  > - La touche **B** qui masque le pavé du chat marche de nouveau après l'envoi d'un message du chat.
  > - La conversion des OAR (`oar2glb`, utilisé par `oars2site`) ne s'arrête plus quand `convoar` écrit un nom d'objet qui finit par une barre oblique inverse, et dit clairement quand un fichier OAR est abîmé.
  > - Documents et exemples remis à jour, en français et en anglais.

### 21/11/2026: verif_trad at zero errors (batch 1.12.45)

- **Request** (Klaatou): fix the 6 `verif_trad` errors left by batches 1.12.30 to 1.12.44.
- **Done**: `docs/en/MANUAL.md` line 1240: the `/mp`, `/ignore` and `/unignore` commands are written as in the French manual (`pseudo`, `tous`), inline code being identical in both languages (the command accepts `all` and `tous`); `docs/en/SIMPLE_PROCEDURES.md` § 18: `NOM.zones.json` (not `NAME.zones.json`).
- **Checked**: `verif_trad` on the manual and on the simple procedures: 0 errors.
- **Not done**: nothing.
- Files: `docs/en/MANUAL.md`, `docs/en/SIMPLE_PROCEDURES.md`, FR and EN histories, `VERSION`, both CHANGELOGs.

### 21/11/2026: documents of batches 1.12.39 to 1.12.43 (batch 1.12.44)

- **Request** (Klaatou): bring the documents up to date, JSON examples included.
- **Done**:
  - `REFERENCE_JSON.md` (FR, EN) § 11.4: `model`, `scale`, `pitch`, `roll`, `solid`, `actionRadius`, `modelLazy`; cone default (false in the unified format); combinations (video screen with `link`, `portal`, `ha`; `model` alone or carrying an action); three JSON examples;
  - sample `region.zones.sample.json`: 17 zones (`screen-link`, `screen-portal` added; the READMEs said 14 while the file had 15); samples README, FR and EN;
  - manual: § 5.21 (screen action), § 5.23 (new, model placed on its own, `--model-lazy`), § 5.19, § 5.20 and § 7.17 (cone), appendix;
  - `PROCEDURES.md`, `SIMPLE_PROCEDURES.md` (variant of § 17, new § 18), `DEVELOPMENT.md` (ffmpeg of the video tests), index, histories FR and EN.
- **Checked**: `samples.py` (17 zones, 16 public, video screens with an action), `doc_options`, `build_reference`, `readme_liens`, `i18n`; the three JSON examples added to `REFERENCE_JSON.md` are valid and identical to those of the sample file.
- **Not done**: `docs/REFERENCE_OPTIONS.md` is rebuilt by `python build.py` on Klaatou's side; `CREATORS.md` does not talk about zones: unchanged.
- Files: `docs/` (documents above), `docs/samples/`, `tests/samples.py`, `VERSION`, both CHANGELOGs.

### 21/11/2026: the video tests find ffmpeg by themselves (batch 1.12.43)

- **Request** (Klaatou): `zone_video.py` and `zone_video_liste.py` stop on "ffmpeg absent" when `ffmpeg.exe` is not in the PATH; the tests have to find it.
- **Done**: new helper `tests/ffmpeg_chemin.py`: ffmpeg is looked for in the PATH, otherwise in the file `tests/ffmpeg.chemin.txt` (one line: the full path of `ffmpeg.exe`, a personal file ignored by git); both tests use it, the missing message says where to put it; `tests/tout.py` does not take the helper for a test.
- **Checked**: the helper in the three cases (PATH, file, nothing); `zone_video_liste.py` run with a PATH without ffmpeg and the path in the file; `tout.py --liste` does not count the helper.
- **Not done**: a mention in `docs/en/DEVELOPMENT.md` (done in batch 1.12.44).
- Files: `tests/ffmpeg_chemin.py` (new), `tests/zone_video.py`, `tests/zone_video_liste.py`, `tests/tout.py`, `.gitignore`.

### 21/11/2026: actions on `video` screens: link, portal, command (batch 1.12.42)

- **Request** (Klaatou): a `video` screen can carry a link, a portal or a Home Assistant command; the video shows what the action opens.
- **Done**:
  - `video` accepts one action among `link`, `portal`, `ha`; `video` with `radio` or `music` stays refused (`combo` message), like `mesh` with `radio` or `music`.
  - **`link`**: the title becomes a clickable segment of the bar under the screen (underlined, with a drawn arrow, never colour); title = the zone `label`, otherwise the video name; the bar also exists for a single video (title only, without the three icons); with a list, the "2/4" counter stays in front of the title and the three icons do not change; `frame: true` opens the floating window; a click on the screen stays pause / play.
  - **`portal` and `ha`**: the action fires **when you walk up to the screen** (the E key stays inactive on a screen); new key **`actionRadius`** (metres, 2 by default, 0.5 to 50); `radius` keeps its meaning (playback range). Same height band as the boards (`boardReach`). A missing video file hides the screen but does not remove the action.
  - `trigger` and `cone` (with `video`) and `actionRadius` (with `link`) are reported as ignored; a screen never has a cone (`coneAuto` / `cone_auto` leave out `video`).
  - internal keys `act` (`url`, `portal`, `ha`), `atarget`, `aradius`; `cleanZone` / `clean_zones`, `zoneIn` / `zone_in` and `zoneOut` / `zone_out` stay exact mirrors.
  - viewer: "Screen action" menu (none, link, portal, command) with its fields and the trigger distance.
- **Checked**: `tests/zones_unifiees.py` (Python and JavaScript cases, round trip of the old format, a screen with a portal teleports within `actionRadius` and not at the playback range); `tests/zone_video_liste.py` (title link of a single video and of a list, click on the title, rest of the bar and click on the screen unchanged); new `tests/editeur_video_action.py` (viewer form, reverse direction, generated page and zones file). All three fail without the fix. `i18n`, `dist_a_jour`, `samples`, `zone_video`, `zone_model`, `zones_url_cone`, `zone_cast`, `zone_audio`, `editeur_cone`, `fenetre_son`, `arbitrage_son`, `image_zone`, `pose_promenade`, `v32`, `v36_viewer_lang`, `zone_frame`, `smoke` pass. Not tested here: Edge, Windows, touch.
- **Not done**: documents (`REFERENCE_JSON.md`, manual, procedures, histories) at Klaatou's validation.
- Files: `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, `tests/zone_video_liste.py`, `tests/editeur_video_action.py`.

### 21/11/2026: cone defaults to `false` in the unified format (batch 1.12.41)

- **Request** (Klaatou): no more mixture; the cone is no longer switched on by default for some kinds only; it has to be asked for.
- **Done**:
  - unified format: without the `cone` key there is **no cone** for every kind (radio, music, portal, or any zone with an `enter` or `both` trigger); `"cone": true` switches it on. `zoneIn` / `zone_in` always give a boolean; `zoneOut` / `zone_out` write the key only when it is true.
  - old format (a `type` key): read as it is, with the previous behaviour (cone by default for portal, radio, music and any trigger other than `click`). **An old zone opened then saved by the viewer** keeps its look: `zoneOut` writes `"cone": true` where the old default switched the cone on (`coneAuto` in JS, `cone_auto` in Python, exact mirrors of `coneFor`).
  - viewer: a zone you place has `cone: false`; the "automatic / always / never" choice stays (for zones of the old format).
  - sample `region.zones.sample.json`: `"cone": true` added to the three portals and the radio, which keep their cone.
  - the cone stays the click target of a radio or music zone with no visual: without it (new default), the Sound window opens with ▲ in the State window or through a clickable model or board.
- **Checked**: `tests/zones_unifiees.py` (default in Python and JavaScript, old format written explicitly, round trip compared with the former cone made explicit); `tests/zone_model.py` (zones placed from the viewer: cone false, nothing written). Each new check fails without the fix. `samples`, `zones_url_cone`, `zone_cast`, `zone_audio`, `editeur_cone`, `fenetre_son`, `arbitrage_son`, `image_zone`, `pose_promenade`, `v32`, `v36_viewer_lang`, `zone_video` pass.
- **Not done**: documents (`REFERENCE_JSON.md`, manual, procedures) await Klaatou's approval.
- Files: `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `docs/samples/region.zones.sample.json`, `tests/zones_unifiees.py`, `tests/zone_model.py`.

### 21/11/2026: the model of a radio or music zone is clickable (batch 1.12.40)

- **Request** (Klaatou): clicking the model of a radio (`radio.glb`) did nothing; only the cone opened or closed the Sound window.
- **Cause**: in 1.12.39, `mdlReady` (`src/core.js`) left `cast` and `audio` out of a model's click targets, copying the rule of a radio zone without a model (`clickable`, whose only target is the cone).
- **Done**: the meshes of the model of a radio (`radio`) or music (`music`) zone are click targets; the click calls the same handler as the cone (opens or closes the Sound window, in range only). The `enter` trigger still has no click for `link`, `portal` and `ha`. A radio or music zone without a model is unchanged (the cone stays its only target).
- **Checked**: `tests/zone_model.py`: two cases added (click on the model of a radio zone, then of a music zone); both fail without the fix and pass with it; `zones_unifiees`, `zone_cast`, `zone_audio`, `image_zone` pass.
- Files: `src/core.js`, `tests/zone_model.py`.

### 21/11/2026: `model` zone, a separate .glb file (batch 1.12.39)

- **Request** (Klaatou): place a small `.glb` (a radio set where a radio zone is, for example) with independent position, rotation and size, with an optional collision, and a loading that can be switched off.
- **Done**:
  - key `model`: a fourth "what you see" (with `image`, `video`, `mesh`); the file is looked up like an image (relative to the region folder, or a full address);
  - settings: `x`, `y`, `z` (or `pos`) = origin of the `.glb`; `yaw` (existing), `pitch` and `roll` (radians, like `yaw`; shown in degrees in the viewer); `scale` (0.01 to 100, 1 by default); `solid: true` (the model cannot be walked through);
  - `model` alone is a decoration (no radius, marker or name: `radius`, `showName`, `cone` are reported); with `link`, `portal`, `ha`, `radio` or `music` it carries the action (clickable like a board, cone, trigger when walking in, a radio set standing on a radio zone);
  - `solid`: the model triangles are added to the walking collision grid (ground and walls) and its meshes to the teleport (double click) and click occlusion rays; the landing marker and zone placement in the viewer ignore it;
  - on-demand loading: a model loads when the visitor (or the camera outside walking) is within `modelLazy` meters of its zone (150 by default, option `--model-lazy M`, config key `modelLazy`); **`0` = all loaded at start, no cap** (switches on-demand loading off); otherwise at most 16 models at a time (the farthest is released), 2 loads at a time; in the viewer everything loads;
  - measured in the sandbox (software Chromium, local server, **estimate** for a real network): 30 models of 20 KB, 0.8 MB and 9 MB, 8 of them near: on demand 6 loaded in 1.8 s and 42 MB of JavaScript memory, `--model-lazy 0` 30 loaded in 20 s and 110 to 130 MB; the page is ready in 0.4 s in both cases;
  - a missing or unreadable file leaves nothing in the page and writes a warning in the console (no error); page opened from disk (`file://`): the browser refuses the read, as for track lists;
  - viewer: "3D model" type in the list, fields file, size, tilt forward / back, tilt sideways, solid; the "model file" field also exists on the link, portal, command, radio and music sheets; the zone is written in the file format (`model`, `scale`, `pitch`, `roll`, `solid`);
  - exact mirrors: `zoneIn` / `zoneOut` / `cleanZone` (`src/core.js`) and `zone_in` / `zone_out` / `clean_zones` (`src/gen_tpl.py`); internal keys `mdl`, `mscale`, `pitch`, `roll`, `solid`; internal type `model` for a model without an action.
- **Checked**: new test `tests/zone_model.py` (loading, size, heading, pitch, roll, `pos` position, model at 1 km not loaded, missing file, click on a model with a link, solid stops the visitor and the model without `solid` does not, `--model-lazy 0`, cap of 16 out of 20 near models, viewer); removing the `solid` walls on purpose makes the test fail; `zones_unifiees.py` extended (six cases, Python and JavaScript identical); `samples.py` (sample `statue` zone and `modelLazy` key); `i18n`, `dist_a_jour`, `build_reference`, `smoke`, `paquets`, `image_zone`, `zone_frame`, `zone_video`, `zone_video_liste`, `zone_cast`, `zone_audio`, `zone_pochette`, `zone_apercu`, `zone_distance`, `zones_url_cone`, `zones_numeros`, `lien_image`, `image_noms_gen`, `editeur_cone`, `tuiles`, `tuile_ici`, `pose_promenade`, `portail_interne`, `yaw_etat`, `v32`, `v34`, `v35`, `v36`.
- **Not done**: documents (`REFERENCE_JSON.md`, manual, procedures, histories) when Klaatou validates; `docs/REFERENCE_OPTIONS.md` is regenerated by `python build.py` on Klaatou's machine (option `--model-lazy`).
- Files: `src/core.js`, `src/gen_tpl.py`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zone_model.py`, `tests/zones_unifiees.py`, `tests/samples.py`, `docs/samples/region.config.sample.json`, `docs/samples/region.zones.sample.json`.

### 21/11/2026: `pos` key for a zone position (batch 1.12.38)

- **Request** (Klaatou): paste into `zones.json` a coordinate copied from the H window as is, with the syntax of `config.json` (`"target": [0, 13, 7]`).
- **Done**:
  - key `pos`: `[x, y, z]`, another way to write `x`, `y`, `z`; with both, `pos` wins and a message says so; a list that is not three numbers is ignored and reported (`zoneIn` in `src/core.js` and `zone_in` in `src/gen_tpl.py`, exact mirrors, messages `posboth` and `posbad`);
  - read only: the viewer and `glb2html.py` still write `x`, `y`, `z`, existing files stay valid;
  - "Copy my position": new `[x, y, z]` (JSON) format, next to `URL` and `xyz` (unchanged).
- **Checked**: `zones_unifiees.py` (pos alone, pos with x, y, z, invalid pos, arrival with pos; JavaScript and Python identical), `v36.py` (copied format, remembered).
- **Documents**: `REFERENCE_JSON.md` § 11.4, manual (copied position), procedures, FR and EN histories.
- Files: `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, `tests/v36.py`, documents above.

### 21/11/2026: end of the unified zones (batch 1.12.36)

- **Request** (Klaatou): finish the unified zones; keep the small script that adapts old zone JSON files, for the few creators who made their own.
- **Done**:
  - a picture (`image`) combines with `portal`, `ha`, `radio` or `music`: it becomes the portal, the command, the radio or the music; no ground marker; `radius` and `trigger` work as for a ring (portal on approach); internal key `pic` (exact mirrors `zoneIn`/`zoneOut` and `zone_in`/`zone_out`, lossless round trip);
  - without `poster`, the picture is the cover in the Sound window;
  - viewer: a « board picture » field in the portal, command, radio and music sheets;
  - still refused, with a message: a video screen with an action, an object of the model with radio or music;
  - the adaptation script `python glb2html.py --convert-zones FILE` (delivered in 1.12.35, original kept as `.bak`) is the one to give to creators with their own zones; it is described in `REFERENCE_JSON.md` § 11.4 and manual § 5.
- **Checked**: `zones_unifiees.py` (new picture + portal / command / radio / music cases, Python and JavaScript identical, picture-portal fires when walking into the circle), `image_zone.py`, `zone_frame.py`, `lien_image.py`, `image_noms_gen.py`, `paquets.py`, `samples.py`.
- **Not done**: placing a separate `.glb` file (`model`).
- **Documents**: `REFERENCE_JSON.md` § 11.4, manual § 5.11 and annex, FR and EN histories.
- Files: `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, documents above.

### 21/11/2026: unified zone format (batch 1.12.35)

- **Request** (Klaatou): simplify the zones ("not a gas factory"); compatibility with the old format is only required for the zones of the published packages.
- **Done**:
  - a zone is described by what is shown (`image`, `video`, `mesh`, otherwise a ring or a sign with `shape`) and what happens (`link`, `portal`, `ha`, `radio`, `music`); `arrival` for an arrival point; no more `type` or `target`; each key has a single meaning (the cover link of a radio or music becomes `posterLink`, the videos folder `videoFolder`);
  - reading: `zoneIn` (`src/core.js`, in `setZones`: page, shell, reloaded zones, viewer) and `zone_in` (`src/gen_tpl.py`, in `clean_zones`), exact mirrors; the old format is still read as is (it is the internal format: keeping it costs nothing);
  - writing in the new format everywhere: `glb2html.py` (`NOM.zones.json`, reloaded zones), viewer (zones export, saving in the region folder, modular export, `.reglages.json` file); default settings are not written;
  - messages: unknown key, key that does not apply to this zone, two things to show, two actions, combination not possible yet (picture with an action other than a link, video screen with an action, object of the model with radio or music), empty zone; shown by `glb2html.py`, by the viewer on import, in the console for the page;
  - `glb2html.py --convert-zones FILE`: rewrites a list of zones or a `.reglages.json`, the original in `FILE.bak`;
  - picture hung high: it can be reached when the feet are between 4 m below its bottom edge and 0.5 m above its top edge (before: 3.5 m around its centre, a high picture could not be reached);
  - samples (`docs/samples`), zones of the packages (galerie-photos, region-simple) and their notes in the new format.
- **Checked**: new test `zones_unifiees.py` (Python and JavaScript identical zone by zone and message by message, round trip of each old-format type, `glb2html.py` reads, reports and writes the new format, `--convert-zones` on a list and on a settings file, high picture reachable and counter-test: fails with the old height rule); full test run.
- **Not done** (next batch): the new combinations (picture that plays music, picture-portal…) and the cover taken from the picture's image; placing a separate `.glb` file (`model`).
- **Documents**: `REFERENCE_JSON.md` § 11.4 rewritten (tables by part, combinations, old format and correspondence), JSON examples converted; manual (note in § 5, § 5.11, § 5.19 to § 5.21, § 10.25, annex); index, overview, procedures, creators, `docs/samples/README`; FR and EN.
- Files: `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/zones_unifiees.py`, `docs/samples/*.json`, `paquets/*/site/*.zones.json`, package notes, documents above, `dist\`.

### 21/11/2026: an image board opens its link in the floating window (batch 1.12.34)

- **Request** (Klaatou): an image that opens the YouTube mini player (the `poster` key of a `url` zone is ignored: it only serves radio and music zones).
- **Done**: an `image` zone with `link` accepts `"frame": true`; a click or E opens the link in the floating window, with the same rules as a `url` zone (YouTube, playlists, fallback to a new tab for `hop://`, mixed content and same origin). The key is only written when true, for `url` and `image` (`cleanZone` and `clean_zones`). A board with `link` also keeps its `trigger` (`"enter"`, `"both"`: the link opens when walking in front of the board, within its `radius`, at the height where the "click or E" prompt appears); before, it was forced to `"click"`. New box "Open in a floating window of the page" and trigger choice in the sheet of a board in the editor. Without `frame` or `trigger`, nothing changes.
- **Checked**: `lien_image.py` (board with `frame`: E opens the YouTube player, no tab; `"enter"` board: the window opens when walking in front, fails without the height fix) and `zone_frame.py` (key kept for `url` and `image`, Python and JavaScript identical); `dist\` rebuilt.
- **Documents**: manual § 5.7.1 and § 5.11 (board link), `REFERENCE_JSON.md` (`frame`), annex, FR and EN histories.
- Files: `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `tests/lien_image.py`, `tests/zone_frame.py`, `dist\`, documents above.

### 21/11/2026: full check of the documents against the code (batch 1.12.33)

- **Request** (Klaatou): check everything and update everything, in French and in English.
- **Checked against the code**: zones table (`cleanZone`, `clean_zones`), command-line options of all the tools (old names included), section cross-references, cited files, configuration keys (`build_cfg` and `REFERENCE_JSON.md` § 11.3), cited interface labels (`fr.json`, `en.json`), keys, presence server defaults, `localStorage` keys, paths cited in `DEVELOPMENT.md`, `GUIDE.md` and `PROCEDURES.md`.
- **Corrected**: `REFERENCE_JSON.md` § 11.9 named neither the Sound window (`S`) nor the keys `glb2html_sound`, `glb2html_soundFold`, `glb2html_soundW`, `glb2html_padPos` that the layout file stores; manual § 7.66: new bullet listing what the page keeps in the browser (so far missing from the documents).
- **Left as is**: the configuration keys `landingMarker`, `metalEnv`, `roomDefault` and `imageBase` are set by no generator option (page setting or internal value); they do not belong in `REFERENCE_JSON.md`.
- Files: `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 21/11/2026: documents brought up to date for batches 1.12.16 to 1.12.31, histories put back in order (batch 1.12.32)

- **Request** (Klaatou): check all the documents and catch up on what was missing, keeping chronological order where it matters.
- **Finding**: (a) `HISTORIQUE.md` and `HISTORY.md`: the lines of batches 1.12.15 to 1.12.26 were in reverse order (each line had been inserted at the same place) and batches 1.12.27 to 1.12.31 were missing; (b) manual annex (§ 13): sound arbitration (batch 1.12.21) was filed under "1.11.24 to 1.11.29" and nothing described the batches after 1.12.15; (c) manual § 10: no section on private messages on the server side (`--no-dm`, `dm` message, `k` key); (d) README, overview, index, guide and procedures said nothing about the Sound window, sound arbitration (N key), video screens (overview, index) or private messages, and the overview showed "version 1.12.0"; (e) `CONVERTIR_OARS.md`: the messages of batch 1.12.27 were described nowhere; (f) two statements that had become false: manual § 5.20 ("the stronger one wins" between radio and music, replaced by the source nearest in metres in batch 1.12.25) and § 7.25 (`--history` "20 by default": 200 since v37); `SIMPLE_PROCEDURES.md` § 15 (two boxes that exclude each other: three since batch 1.12.21) and § 14 (cover and link of batch 1.12.26 missing).
- **Done** (documents only, no code): FR and EN histories put back in batch order with the lines 1.12.27 to 1.12.32; manual annex (§ 13): the sound arbitration bullet put back in its place, new block "1.12.16 to 1.12.32"; manual § 7.25 (click on the avatar, line replayed from the history) and new § 10.27 (`--no-dm`, `dm` / `dmerr` protocol, `k` key, personal data); README FR and EN (N key, Sound window, sound arbitration, private messages, server); overview (state on 21/11/2026, video screens, link in a floating window, one sound source, private messages, Klaatou's tries); index (four entries); guide § 5; procedures § 6 (item 10); `SIMPLE_PROCEDURES.md` § 14 and § 15; `CONVERTIR_OARS.md` (messages of batch 1.12.27); manual § 5.20 and § 7.25 (two statements corrected). Every modified document is modified in both languages.
- **Checked**: `verif_trad.py` on each modified pair (same number of errors as before the batch); section numbers cited re-read in the manual; patch anchors unique; nothing in `dist\` changes.
- **Not done, agreed with Klaatou**: `REPRISE.md` (delivered separately, rule 23).
- Files: `docs/fr/HISTORIQUE.md`, `docs/en/HISTORY.md`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `README.fr.md`, `README.md`, `docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`, `docs/fr/INDEX.md`, `docs/en/INDEX.md`, `docs/fr/GUIDE.md`, `docs/en/GUIDE.md`, `docs/fr/PROCEDURES.md`, `docs/en/PROCEDURES.md`, `docs/fr/PROCEDURES_SIMPLES.md`, `docs/en/SIMPLE_PROCEDURES.md`, `docs/fr/CONVERTIR_OARS.md`, `docs/en/CONVERT_OARS.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 21/11/2026: private messages, click on the avatar or its name (batch 1.12.31)

- **Request** (Klaatou): clicking a name in the chat did not work in his try; a click on the avatar or its name would be useful, with a confirmation against accidental clicks.
- **Finding**: clicking a chat name works in the test with a real mouse (Chromium); a likely cause in his try: for a message **replayed from the history**, the visitor's id is no longer today's and the click ended with "is no longer here". **Fixed**: the visitor is then found by name. If the defect remains after this batch, describe what is displayed (message, window, nothing).
- **Done**: single click on the avatar, its name or its bubble in the scene (`core.js`, `peerFromClick`, `viewer.onPeerClick`): the page asks "Send a private message to X?" (Yes / No, disappears by itself after 10 s) and opens the window only after "Yes". A double click is still the teleport (the single click only acts after 350 ms without a second click); a visitor hidden behind a solid element is not reached; without DMs on the server the click does nothing; an ignored visitor opens nothing. `getPresence().peers[].screen` gives the on-screen position (tests). Clicking a chat name stays direct, without confirmation.
- **Tests**: `tests/presence_mp_page.py` extended (avatar click: question, No, Yes).
- Files: `src/core.js`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/presence_mp_page.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 21/11/2026: private messages between walkers, page side (batch 1.12.30)

- **Request** (Klaatou): follow-up to batch 1.12.29: one floating window per conversation, "Ignore", local save; closing a window does not delete its text; the in-page archive has no limit while the page is displayed.
- **Finding**: the `k` key was only published with DMs; without it in the public data (`welcome`, `join`), "Ignore" could hide neither the public chat nor the bubbles. **Server** (`presence_server.py`): `Peer.public()` now carries `k` (truncated, non-reversible hash).
- **Done, page** (`core.js`, `template.html`): `core.js` handles `dm` and `dmerr` (`viewer.sendDM`, `onDM`, `onDMErr`, `setIgnored`, `dmOK`), knows each visitor's key, and shows neither chat line nor bubble of an ignored visitor. Page: one floating window per correspondent (draggable, minimized or closed without losing the text, at most 8 open), incoming DM = minimized blinking window (inverted header, no colour) without taking focus, click on a chat name, `/mp pseudo message`, `/ignore pseudo`, `/unignore pseudo|tous`, Save / Ignore / Ignored (n) buttons per window, ignore list kept in the browser (`web3d.ignore`). Everything is hidden (names not clickable, `/mp` refused) if the server does not offer DMs (`--no-dm`, older server).
- **Limits**: the history replayed on arrival is not filtered by "Ignore" (its old messages have no reliable key); a visitor without a persistent identifier is ignored only for the length of his connection.
- **Tests**: `tests/presence_mp_page.py` (minimized blinking reception without focus, reply and echo, closing without loss, click on a name, `/mp`, save with BOM, ignoring chat, bubble and DMs, persistence after reload, `/unignore`, `--no-dm` server). `tests/presence_mp.py` unchanged.
- **Not tried here**: Windows, Edge, touch.
- Files: `src/presence_server.py`, `src/core.js`, `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/presence_mp_page.py`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 20/11/2026: private messages between walkers, server side (batch 1.12.29)

- **Request** (Klaatou): private messages between visitors, one floating window per conversation, an "Ignore" feature, local save of the logs. This first batch is the presence server and its protocol; the page comes next.
- **Done** (`presence_server.py`): new `dm` message `{t:'dm', to:id, text}`. The recipient gets `{t:'dm', id, name, k, text, ts}`; the sender gets the same message with `self:true` and the recipient's id, name and key. `k` is a short stable key of the visitor (hash of the internal identifier), published only with private messages, so that the page can ignore someone even if he changes nickname (without a persistent `uid` it changes at each connection). A failure answers `{t:'dmerr', to, why}` with `why` = `off`, `rate`, `gone` (unknown, spectator, another room) or `self`. Rate limit of its own, same values as the chat (`--chat-gap`, `--chat-burst`). Walkers only: a spectator cannot send. Never broadcast, never kept in the history, never written to the console (only the event, sender -> recipient). New option `--no-dm`; the `welcome` message carries `dm` (true unless `--no-dm`), absent on an older server, so the page will hide the feature there.
- **Decisions** (Klaatou, 20/11/2026), for the next batches (page): closing a conversation window does not erase its text (it is shown again when the window is reopened); the archive of a conversation kept while the page is open has no size limit; one "Ignore" mechanism (by key, remembered in the browser: private messages, public messages and bubbles of that person); local save by a button, same text format as the chat save.
- **Tests**: `tests/presence_mp.py` (delivery and echo, bystanders, errors, invalid values, spectator, key stability, history, rate limit, `--no-dm`, console without the text). On 1.12.28 it fails at the first check.
- **Not tried here**: Windows, Edge, touch.
- Files: `src/presence_server.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/presence_mp.py`, `docs/REFERENCE_OPTIONS.md` (regenerated by the build), `CHANGELOG.md`, `CHANGELOG.fr.md`, `VERSION`.

### 19/11/2026: effect suggestions: blinking icon instead of the bubble (batch 1.12.28)

- **Request** (Klaatou): no more message forced on the screen ("This region contains 27 shiny materials… Turn on the reflections at 60 %?"); a blinking icon to offer it instead, with a selector.
- **Done** (`template.html`): the light rendering offer and the reflections offer go through `fxPropose`: by default an `#fxHint` icon (✦, the black and white blink of the "Walk" button, steady with reduced motion, tooltip) appears left of "Settings"; clicking it shows the Yes / No question(s), unchanged. Touching the reflections slider drops the pending offer. Settings > "Effect suggestions": blinking icon (default) or message right away; remembered in `glb2html_visitor` (`fxAsk`).
- **Tests**: `tests/reflets_metal.py` (section 9: icon, click, remembered "No", slider, selector, reload; sections 8 onward in message mode), `tests/v42.py` (goes through the icon). `v36_lang` and `v37` already failed before this batch in the sandbox.
- **Not tried here**: Windows, Edge, touch.
- Files: `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`, `tests/reflets_metal.py`, `tests/v42.py`, `CHANGELOG.md`, `CHANGELOG.fr.md`, `VERSION`.

### 19/11/2026: oars2site: convoar names with a trailing backslash and damaged OAR (batch 1.12.27)

- **Finding** (Klaatou): out of 195 regions, 5 failures. Three (`breakout-zone-oscc13-2013`, `knowledge-transfer-center`, `quest-for-illumination`): `invalid .gltf: Invalid control character`, because convoar writes `"name": "banc\",` ("banc" is French for bench; trailing backslash not doubled); one (`adult-dragonfyre-2023-update`): damaged archive, `zlib.error` traceback; one (`winterland`): convoar does not write a `.buf` (not handled here).
- **Done** (`tools/oar2glb.py`): `load_gltf` repairs, only when the normal read fails, text values ending in an odd number of backslashes (one added) and says so in the log; the pattern that doubles lone backslashes now consumes pairs (a name like `C:\\x` was no longer read correctly). `oar_scan` turns `zlib.error`, `EOFError` and `tarfile.ReadError` into an "the OAR is damaged" message (download or export again), no traceback.
- **Test**: `tests/gltf_barre_finale.py` (broken names, CRLF, valid file unchanged, truly invalid JSON, damaged, empty, truncated OAR).
- **Left**: `winterland` (`.buf` never written by convoar, exit code 0); to be decided.
- Files: `tools/oar2glb.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/gltf_barre_finale.py`, `CHANGELOG.fr.md`, `CHANGELOG.md`, `VERSION`.

### 19/11/2026: samples: cover and link on the radio zone (fix of batch 1.12.26, no version change)

- **Finding** (Klaatou): `poster` and `link` were only on the sample `audio` zone, not on the radio zone.
- **Done**: `dance-floor` (`cast`) carries `poster` and `link` in `docs/samples/region.zones.sample.json` and in the `REFERENCE_JSON.md` example (FR and EN); the two sample `README` files say so. `tests/samples.py` passes (the cleaning keeps the keys).

### 19/11/2026: manual: cover and link of radio and music zones (documentation of batch 1.12.26, no version change)

- **Request** (Klaatou): the help docs to try a cover on a `cast` zone.
- **Done**: § 5.19 (`cast`) and § 5.20 (`audio`) of the manual, in French and English: `poster` and `link` keys, viewer fields, hand-written example in `NOM.zones.json`. Files: `docs/fr/MANUEL.md`, `docs/en/MANUAL.md`.

### 19/11/2026: cover and link of radio and music zones (batch 1.12.26)

- **Request** (Klaatou): a cover in the Sound window for the radio and music that are playing, with an optional link.
- **Done**: `cast` and `audio` zones accept `poster` (image: name relative to the region or `http(s)` address, extension included) and `link` (`http(s)` or `hop://` address, 600 characters at most); the keys are only written when filled in. The Sound window shows the cover (96 px at most, 128 on touch) of the source that is speaking, above the lines; with `link`, a click or Enter opens the page in a new tab (`hop://` in the tab); without a link the cover is not clickable; image not found or zone without a cover: nothing. Viewer: "Cover" and "Cover link" fields for radio and music.
- **Mirror**: `cleanZone` (`core.js`) and `clean_zones` (`gen_tpl.py`) write the same keys; `poster` and `link` are ignored for the other kinds.
- **Not tried here**: Windows, Edge, real touch. No 3D panel (later).
- Files: `src/core.js`, `src/gen_tpl.py`, `src/template.html`, `src/viewer_tpl.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `docs/fr/REFERENCE_JSON.md`, `docs/en/REFERENCE_JSON.md`, `docs/samples/region.zones.sample.json`, `tests/zone_pochette.py`, history, `VERSION` `1.12.26`. Still to update: manual (§ 5.19 and 5.20).

### 19/11/2026: the nearest source in metres speaks (batch 1.12.25)

- **Finding** (Klaatou): (1) after his tests of the YouTube window, the screen no longer takes over from the radio when he approaches it; after F5, it does; (2) nose on the radio, the screen 14 m away is the one speaking.
- **Causes** (`template.html`): (1) ticking a source, choosing a stream or skipping a track makes it the priority (1.12.22), and the priority lasts while its zone is in range: the wide radio kept it; (2) 1.12.22 always gave the floor to the playing screen (gain + 1), without looking at the distance.
- **Done**: the source nearest **in metres** speaks (the gain compared different ranges); when a screen with sound comes into view (new talker in `onVideoTalk`), the stuck priority is cleared; a gesture then sets it again.
- Files: `src/template.html`, `tests/arbitrage_son.py`, manual (§ 5.22), history, `VERSION` `1.12.25`.

### 19/11/2026: the floating window no longer keeps the keyboard (batch 1.12.24)

- **Finding** (Klaatou, `tests/zone_frame.py`): "other https zone: a single window" fails on his machine, never here (YouTube is unreachable here); the diagnostic line added to the test gives `IFRAME` for the focused element.
- **Cause** (`template.html`, `frameOpen`): the real YouTube player takes the keyboard focus when it loads; keys (E, and walking) then go to the iframe instead of the page.
- **Done**: when the iframe has finished loading, then 0.3, 0.8, 1.5 and 3 s later, the page takes the focus back if the iframe holds it; a click in the player gives it back to the player afterwards.
- **Limit**: focus taken more than 3 s after loading is not taken back; to be tried on a real player by Klaatou (`zone_frame.py` and walking with the window open).
- Files: `src/template.html`, `tests/arbitrage_son.py`, manual (§ 5.7.1), history, `VERSION` `1.12.24`.

### 19/11/2026: YouTube player and mute button icon (batch 1.12.23)

- **Finding** (Klaatou, trying 1.12.22): the two speaker icons (mute and volume) are identical when the sound is not muted; the YouTube player of the window no longer starts by itself and no longer handles its playlist.
- **Cause** (`template.html`, `ytEmbed`): 1.12.22 had added `enablejsapi=1` to the player address line with a `//` comment in the middle of the line: the rest (`list`, the playlist, and `autoplay`) had become a comment.
- **Done**: line restored, `enablejsapi` removed and the pause request with it (the page cannot stop the player: a gesture on a source takes over for the radio, the music and the screens, and the YouTube video keeps playing); the mute button always draws a cross on the speaker and turns to a black background while muted.
- Files: `src/template.html`, `tests/arbitrage_son.py`, manual (§ 5.22), history, `VERSION` `1.12.23`.

### 19/11/2026: sound arbitration fixes (batch 1.12.22)

- **Finding** (Klaatou, trying 1.12.21): the screen with sound does not take over from the radio; after a click on the screen, the radio line and stream choice disappear; no crossed speaker button; the YouTube window does not silence the radio; a page other than YouTube has no reason to cut the sound.
- **Causes** (`template.html`): (1) the "strongest gain" rule compares different ranges: a wide-range radio won even 5 m from a screen; (2) the arbitration gave `null` to the source that does not speak, so its line and stream choice disappeared (the manual said they stayed); (3) the button had the `sndV` class, hence the same position as the volume button, under it; (4) the iframe is in the page only after `load()`: `srcRefresh()` did not see it, only the video (re-read continuously) went quiet; (5) any iframe cut the sound.
- **Done**: a playing screen with sound goes ahead of the radio and the music (a visitor gesture still wins); the source that does not speak keeps its line ("another source is speaking"), its stream choice and ⏮ ⏭; mute button at `right:70px`; `srcRefresh()` also after the window is added to the document; only a YouTube page silences the sources, and a gesture on a source (box, stream, track, screen) brings it back, with a pause request to the player (`enablejsapi`, not tried); "sound muted: N key or YouTube window" texts.
- Files: `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/arbitrage_son.py`, manual (§ 5.22), history, `VERSION` `1.12.22`.

### 19/11/2026: one sound source at a time, mute button, N key (batch 1.12.21)

- **Request** (Klaatou): music, radio, video sound and YouTube must no longer overlap; a mute button for videos too, in the Sound window.
- **Done** (`template.html`, `core.js`): one arbitration for the radio, the music and the video screen sound (the nearest speaks; a visitor gesture wins: chosen stream, next or previous track, click on a screen); `core.js` reports the nearest screen with sound (`onVideoTalk`) and the visitor's click (`onVideoAct`) to the page; "Zone videos" box (Settings and Sound window), exclusive with the other two; "Video" line in the Sound window; mute button (crossed speaker) and N key; a floating window that loads a page silences the three sources (the sound of an iframe cannot be controlled).
- **Limits**: pausing a YouTube video of the window is not tried; two real screens with a real radio together are not tried.
- **Check**: new `tests/arbitrage_son.py`; `fenetre_son`, `zone_video`, `radio_flux`, `zone_cast`, `touche_b`, `chat_replie` and `i18n` pass again.
- Files: `src/template.html`, `src/core.js`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/arbitrage_son.py`, manual (§ 5.22, § 7.66, N key), history, `VERSION` `1.12.21`.

### 18/11/2026: B key without effect after a sent message (batch 1.12.20)

- **Finding** (Klaatou): at times the B key does nothing, the chat block does not move, while the chat works; no other visitor; `--idle-walk` at 0; the time the page has been open is not the cause.
- **Cause** (`template.html`, the chat key handler): after sending with Enter, the input stays open; a click on the scene takes the focus away from the field (`core.js`, `blur`) without closing the input (`inp.hidden` stays false). Enter, Esc and B required `inp.hidden` or the focus in the field: none of them could act any more. Reproduced in a test browser: message sent, click on the scene, B without effect.
- **Fix**: input open without focus: **Enter** gives it the focus back, **Esc** closes it, **B** closes it and folds the block. Nothing changes when the field has the focus or the input is closed.
- **Check**: new `tests/touche_b.py` (send, click on the scene, B, Enter, Esc; B after choosing a radio stream, after walking).
- `VERSION`: `1.12.20`.

### 18/11/2026: README brought up to date (multimedia zones)

- **`README.fr.md` and `README.md`**: the feature list adds video screens and floating-window links; the Zones section only mentioned pictures, it now lists radio, music, video and floating window, with the manual references (§ 5.7.1, 5.19 to 5.21).
- No code touched: `dist\` does not change. `VERSION`: `1.12.19`.

### 18/11/2026: manual § 5.19 to 5.21: dense bullets split into sub-lists; radio tried on a phone

- **Requested by Klaatou**: the very dense bullets of the radio, music and video zones in the manual are split into sub-lists.
- **`MANUEL.md` and `MANUAL.md`** (§ 5.19, 5.20, 5.21): each bullet of more than 420 characters keeps its first sentence (the bold title) and moves its following sentences to sub-bullets; the "three cases" of the radio that does not play and the two ways of redoing `playlist.json` (**(1)**, **(2)**) become second-level sub-bullets. The text is not changed, only split.
- **Tried** (§ 5.19): a tester tried, on a phone, the region with the several-stream radio, stream changes included: everything works (model and browser not recorded).
- No code touched: `dist\` does not change. `VERSION`: `1.12.18`.
### 18/11/2026: more readable lists in the documents

- **Requested by Klaatou**: the cell of the examples `README` that lists the zones was unreadable (and a comma had been missing before "radio" since batch 1.12.16).
- **`docs/samples/README.fr.md` and `README.md`**: the `region.zones.sample.json` cell is short; a section "The zones of the sample" gives the list, one line per kind, with the `id`s.
- **Manual appendix** (§ 13, `MANUEL.md` and `MANUAL.md`): the "Version / What it brought" table (cells of 10 to 18 items separated by semicolons) becomes, per version, a bold title followed by a list. Same content, same pointers; the introductory sentence says "the list" instead of "the table".
- **Not touched**: the long cells that describe one single option (`--reencode`, `--update`, F key): they are explanations, not enumerations.
- No code touched: `dist\` does not change. `VERSION`: `1.12.17`.
### 18/11/2026: multimedia zone examples (JSON) and sample file brought up to date

- **Requested by Klaatou**: JSON block examples with all the parameters of the multimedia zones.
- **`REFERENCE_JSON.md`** (FR and EN, § 11.4): eight complete examples (video screen with one file and sound, with a list read from a folder, with `tracks`; music with a folder, with `tracks`; radio with several `streams`; picture with `link`; link with `frame`), each under a title (JSON has no comments: the title and the `id` say what it shows). The sample table goes to fourteen zones.
- **`docs/samples/region.zones.sample.json`**: 14 zones. **Updated**: the `dance-floor` radio uses `streams` (it still had the old `target` key); **added**: `ambiance` (`audio`), `screen-clip` and `screen-list` (`video`), `video-page` (`url` with `frame`). The file is written by `clean_zones`, so it is identical to what the page writes. `tests/samples.py`: 13 public zones instead of 9.
- **Finding**: on `main`, three checks of `tests/samples.py` were already failing (zones "already clean", "one zone of each kind", `perso` profile) because the sample had stayed at the 1.10.35 state; they pass with this batch.
- No code touched: `dist\` does not change. `VERSION`: `1.12.16`.
### 18/11/2026: documents of batches 1.12.3 to 1.12.14 (link zones in a floating window, video screens)

- **Requested by Klaatou**: bring the documents that have been behind since batch 1.12.3 up to date in one go.
- **`REFERENCE_JSON.md`** (FR and EN, § 11.4): eight kinds of zones; type `"video"`; `radius`, `w`, `h`, `target` for the video screen; `folder` and `tracks` valid for `video`; new keys `sound` and `frame`; `cone` has no effect on a video screen.
- **Manual** (`MANUEL.md`, `MANUAL.md`): § 5.7.1 (floating window, `frame` key, YouTube and lists, cases without a frame, **known limit: Edge without hardware acceleration may leave a ghost rectangle**); new § 5.21 (`video` zone: file, playback, click, sound, lists, `--video-list`, track bar, radio and music in the overview, diagnostic, tried and not tried); appendix (§ 13): line for batches 1.12.3 to 1.12.15.
- **`PROCEDURES_SIMPLES.md`** (FR and EN): new § 17 "Put a video screen in a region"; § 16 step 3: pointer to § 17. `VUE_ENSEMBLE.md` and `OVERVIEW.md`: video on a screen is no longer an idea.
- **Histories** (`HISTORIQUE.md`, `HISTORY.md`): one line per batch, 1.12.3 to 1.12.15.
- No code touched: `dist\` does not change. `VERSION`: `1.12.15`.
- **Still to update**: `REPRISE.md` (when Klaatou asks, rule 23).

### 18/11/2026: video screens: sound no longer falls back to muted at a track change

- **Reported by Klaatou**: on a playlist screen, the sound came about 2 s after the picture at each track change (the Diagnostic said "sound requested but muted").
- **Cause**: a fallback guessed from the element's "paused" state muted the sound for 5 s whenever a track changed, because loading a new track briefly puts the element in the paused state.
- **Fix**: that fallback is removed. The sound is muted only when the browser really refuses playback with sound (`NotAllowedError`): the screen then plays muted and the sound is retried 5 s later.
- Tests: end of track and previous / next icons keep the sound; simulated browser refusal. A real Edge refusal is not tested here.

### 18/11/2026: video screens: retractable track bar (icons); sound set before playback starts

- **Request from Klaatou**: icons to move through the videos of a list, on a retractable status line under the screen; and the sound started a little late.
- **Track bar**: under a screen with a **list of several tracks**, a black bar as wide as the screen shows "2/4 name" and three drawn icons (no characters, so no font dependency): previous, pause / play (the icon follows the state), next. It is **retracted**: visible while the mouse hovers the screen or the bar, while the walking crosshair (captured pointer) is on the screen, and 3 seconds after every click or track change. A click on the bar's text does nothing. A single-file or one-track screen has no bar: a click on the screen stays pause / play.
- **The clickable edges of 1.12.12 are removed**: a click on the screen, edges included, is always pause / play. The tooltip of a list mentions the bar.
- **Sound**: it was applied at the next playback decision (up to ~150 ms after the muted start); it is now computed for every screen at each decision and applied right before the first `play()` of each track. Cause established by measurement: without this, the three starts of the test were muted.
- Tests: `tests/zone_video_liste.py` (bar: hover, retracting, icons, text, 3 s delay, no bar on a single file) and `tests/zone_video.py` (sound before start).

### 18/11/2026: video zones, step 3: video playlists, previous / next

- **Request from Klaatou**: a list of videos for one screen, like the sound files of an audio zone, with previous / next.
- **`folder` and `tracks` keys** on a `video` zone **without `target`**: `tracks` is the list written in the zone; without it the list is the file `<folder>/playlist.json` (array of names or `{ "tracks": [...] }`), looked up in `medias/<folder>/` then `<folder>/`, as for audio. With a `target`, it wins (single file). A name may be an `http(s)` address or a `/…` path.
- **Playback**: tracks follow one another in order and wrap to the first after the last; a one-track list loops. Each track has its own aspect ratio (the screen adapts when `h` is 0). An unreadable track is skipped; if none can be read, or the list is empty, the screen disappears (message in the console).
- **Previous / next**: a click on the **right edge** (20% of the width) of the screen goes to the next track, on the **left edge** to the previous one; elsewhere, pause / play as in 1.12.10. Without a list (or with one track) the whole screen stays pause / play. The tooltip explains it; the Diagnostic gives "track N/total: name".
- **Tool**: `glb2html.py --video-list FOLDER` writes `DOSSIER/playlist.json` (mp4, webm, m4v, ogv; alphabetical, numbers compared as numbers), with `--dry-run`. **Viewer editor**: "Video folder" field and "Update the list (playlist.json)" button (choose the region folder, as for audio).
- Tests: `tests/zone_video_liste.py` (new).
- Limits: no shuffle; lists do not play in the viewer editor (the editor panel does not play video); local viewer files untested; Edge without hardware acceleration and big files untested.

### 18/11/2026: zone radio and music in overview (range measured from the camera)

- **Request from Klaatou**: media must be available all the time, like images and video screens, not only while walking.
- **Outside walking mode** (overview, before the walk), zone radio and music play when the **camera** is within range: 3D distance (height counts) from the camera to the zone, or to its element if linked; no more −4 / +8 m height window. The "Radio" / "Music" line shows the camera distance, as when walking. While walking nothing changes: the visitor counts.
- Outside walking mode only radio and music are tracked: no "click or E" prompt, no zone entry, no editor (zones do not play in the viewer editor).
- Sound still needs a first click or key press in the page, and the Sound setting (zone Radio / Music boxes, volume) applies as before.
- Caveat: in orbit the camera is often high and far; a 20 m zone is then rarely in range.
- Test added: `tests/zone_apercu.py`. `tests/zone_cast.py`: returning to the global view no longer requires the line to be hidden (the camera may stay within 2x the range: it then says "out of range").

### 18/11/2026: video zones: click on the screen = pause / play

- **Request from Klaatou**: stop or restart a video by clicking it, like a player.
- A click on a playing screen stops it; another click restarts it. The hover tooltip now says "click: pause / play" (it used to show the target).
- A click-stop lasts while the visitor stays within range: leaving the range and coming back makes the screen play again by itself. Turning away does not cancel it.
- The click triggers no zone action and sends nothing to presence. It does nothing on a screen out of range, not yet loaded or failed; a hidden screen (missing file) no longer catches clicks.
- Diagnostic: a "stopped by a click" state is added to the existing ones.

### 18/11/2026: video zones, step 2: sound (`sound` key)

- **`sound: true` key** on a `video` zone: the screen has sound. Without the key it stays muted as in 1.12.7.
- **Only one screen speaks**: among playing screens with sound, the one nearest the visitor; the others keep playing, muted. Volume = (1 − distance / range) × the radio / music volume of the Sound window (at least 5% of that level), like audio zones.
- Sound follows the Sound setting ("Sounds" ticked) and only starts after a first click or key press, as browsers require. If the browser still refuses the sound, the screen falls back to muted and retries 5 seconds later.
- **Editor**: "Screen sound" field (muted / with sound). **Diagnostic**: the Video line shows "sound N%" or "sound requested but muted".
- Limits: zone radio and music keep playing alongside a screen with sound; no file list yet (step 3).

### 18/11/2026: video zones: range follows the visitor, not the camera

- **Defect reported by Klaatou**: in free view the video did not stop when the visitor moved away (the camera stayed near the screen).
- **Fix**: while walking, the distance to the screen is measured from the visitor (eye height), like audio zones; the field-of-view test (screen in frame or not) still uses the camera. Outside walking mode the camera is still the reference.
- Test added: free view, camera in front of the screen, visitor far away → pause; visitor back in range → play.

### 18/11/2026: video zones, step 1 (`video` type)

- **Request from Klaatou**: video screens as in OpenSim, working like the "image" boards for the target. Agreed steps: 1) a screen with one file, played when within range; 2) sound by distance (`sound: true`); 3) a list of files (`folder`, `playlist.json`, like audio zones). Klaatou's choices: muted by default, every screen within range plays, sound only from the nearest (step 2).
- **`video` zone**: a board placed on a wall (like `image`) whose texture is a video file. Keys: `target` (file name or address), `w`, `h` (0 = from the video's aspect ratio), `radius` (20 m by default, 0.5 to 200), `x y z yaw`, `label`. No `mesh`, `cone`, `link` or useful `trigger`: nothing to click.
- **File name**: as for an image. Bare name (`clip`): `medias/clip.mp4`, `.webm`, `.m4v`, `.ogv`, then the region folder; with an extension: as is in `medias/` then in the folder; an `https:` address or `/…` path as is (another site must allow CORS, otherwise WebGL refuses the texture). `javascript:`, `data:`, `blob:` refused.
- **Playback**: nothing is requested from the server before being within range (`radius`) and in the camera's field of view. The video then plays, looped, **without sound**, and pauses one second after turning away or leaving the range, or when the tab is hidden. At most 8 videos play at once (the nearest). Reduced motion requested from the system (`prefers-reduced-motion`): first frame only.
- **Editor**: type "Video (screen on a wall)", fields file, width, height, range; in the editor the screen is a board showing the file name and the video does not play. `Copier le diagnostic` gives one line per screen (file read, state).
- **Code**: `core.js` (`videoPlane`, `videoTick`, `cleanZone`), `gen_tpl.py` (`clean_zones`, same result), `viewer_tpl.html`, `i18n`. Video screens are not near zones (no "click or E" prompt).
- **Test**: `tests/zone_video.py` (23 checks, test videos made with ffmpeg, page served over http): JavaScript = Python cleaning, nothing requested out of range, bare name, muted looped playback, pause on turning away and on leaving, resume, far screen loaded only on approach, missing file, `javascript:`, H.264 mp4, cap of 8, texture really drawn, reduced motion. Five defects introduced on purpose (never pausing, immediate loading, no cap, texture not applied, no field-of-view test) make it fail.
- **Changes in `dist\`** after `python build.py`: `glb2html.py`, `index.html`, `glb-viewer.html`, `carte.html` (it embeds the language dictionary). `VERSION`: `1.12.7`.
- **Limits of step 1**: no sound; no `.txt` caption (the title is read from the file name, after the first dash, like images); the file is downloaded whole (`preload`) once within range; in `glb-viewer.html` (local files without a server) the video does not load: the page must be served over http. Not tried: Edge without hardware acceleration (software rendering), large videos, a server without CORS.

### 18/11/2026: floating window: opened on the left, vertically centred; ↗ closes the window

- **Request from Klaatou**: at the bottom right the window showed Edge's ghost rectangle (without hardware acceleration) right above it as soon as it opened; at the centre left there is no ghost as long as nothing is moved.
- **Why it works**: the ghost is the mirror image of the player's area about the screen's horizontal midline. A vertically centred window contains that mirror image, which is therefore hidden under it. Once moved up or down the ghost comes back (known limit, see 1.12.5).
- **Changed** (`src/template.html`): `#frameWin` is placed with `left:16px` and `top:calc((100vh - hauteur) / 2)` instead of `right:16px;bottom:72px`. Dragging (which sets `left`/`top`) is untouched.
- **↗ button** (request from Klaatou): opens the address in a new tab **and closes** the mini window (`src/template.html`).
- **Test**: `tests/zone_frame.py` goes to 28 checks (opening position: on the left, and the player's mirror image contained in the window; ↗ closes the window). The move check now drags the window to the right (it starts at `left:16px` and stops at 0 going left).
- **Changes in `dist\`** after `python build.py`: `glb2html.py`, `index.html`, `glb-viewer.html`. `VERSION`: `1.12.6`.

### 18/11/2026: floating window: hiding while dragging removed

- **Finding from Klaatou** (Edge, hardware acceleration turned off on purpose to keep the GPU for AI; `edge://gpu`: WebGL, rasterization and compositing in software): the ghost rectangle, sky-coloured, the size of the player and mirrored about the screen's horizontal midline, appears as soon as the window opens and stays fixed on screen while the scene moves; it covers no page panel; it disappears when the canvases are hidden. Hiding during the drag (1.12.4) changes nothing: the ghost comes back on release. A `will-change: transform` on the window or on the canvases does not remove it either.
- **Cause**: a drawing defect of Edge's software compositor (WebGL canvas layer under a frame from another site), not of the page code. Not reproduced in the sandbox (Chrome, software rendering). Known limit: Edge without hardware acceleration may leave a ghost rectangle next to the floating player.
- **Removed** (`src/template.html`): hiding the frame while dragging and the `grab` counter that only served it. Back to `#frameWin.drag iframe{pointer-events:none}` and to the immediate removal of `drag` of 1.12.3; the YouTube lists of 1.12.4 are kept.
- **Test**: `tests/zone_frame.py` goes to 26 checks (the two hiding checks are removed; moving by the header is still checked).
- **Changes in `dist\`** after `python build.py`: `glb2html.py`, `index.html`, `glb-viewer.html`. `VERSION`: `1.12.5`.

### 18/11/2026: floating window: YouTube lists, no more ghost rectangle when moving

- **Finding from Klaatou** (screenshot): moving the floating window of a YouTube link zone leaves an empty sky-coloured rectangle, the size of the player, displayed lower down after release; and a list link (`&list=`) only played the video.
- **Ghost rectangle**: not reproduced in the sandbox (Chrome on Linux, software rendering, a real video in a frame from another site: the window moves cleanly). Cause not established; hypothesis: a region badly refreshed by the browser when a player from another site moves over the 3D background. **Fix** (`src/template.html`): while the header is dragged, the frame is hidden (`visibility:hidden`, playback continues); it is shown again two frames after release. To be confirmed on screen at Klaatou's. **Defect found in this first fix** (`zone_frame.py` failed at Klaatou's, software rendering, slow frames): the deferred removal of `drag` from an earlier release (two `requestAnimationFrame`) also applied to a grab made in the meantime, so the player became visible again during the drag. Reproduced by slowing `requestAnimationFrame` (250 ms). Fixed with a grab counter (`grab`): the removal applies only if no new grab happened.
- **Lists** (`ytEmbed`, `src/template.html`): `watch?v=ID&list=L` (also `youtu.be/ID?list=L`, `embed/ID?list=L`) plays the video within its list (`embed/ID?list=L`); `playlist?list=L` opens the list player (`embed/videoseries?list=L`). A list id is kept only if it is 10 to 80 characters among letters, digits, `_` and `-`; otherwise the video alone (or, for `playlist?list=` without a valid list, the address as is). **`RD…` mix**: YouTube only documents `PL…` lists for embedding; a mix may be refused (the ↗ button remains the fallback).
- **Test**: `tests/zone_frame.py` goes to 28 checks (mix list, list alone, invalid list, playlist without list, hiding while dragging and return after release, re-grab before the previous release has finished with slowed frames). Three defects introduced on purpose (hiding removed, lists removed, deferred removal unprotected) make it fail. Zones family rerun without regression.
- **Changes in `dist\`** after `python build.py`: `glb2html.py`, `index.html`, `glb-viewer.html`. `VERSION`: `1.12.4`.
- **Not tried**: the real display of the player and of the list (sandbox without access to YouTube), the `RD…` mix, the effect of hiding on the ghost rectangle (Edge, software rendering), touch.
- **Still to update**: manual (§ 5.7), `REFERENCE_JSON.md` (`frame` key), procedures, histories.

### 18/11/2026: link zones in a floating window (`frame` key)

- **Request from Klaatou**: show a YouTube video or a page in the region, like OpenSim screens, without leaving the page.
- **`frame` key** (`url` zones only, written only when true; `cleanZone` in `src/core.js` and `clean_zones` in `src/gen_tpl.py` identical): the link opens in a movable, resizable window of the page (`frameOpen`, `src/template.html`) instead of a new tab. Same triggers as the other link zones: `click`, the E key, `enter`, `both`.
- **YouTube**: the `watch?v=`, `youtu.be/`, `shorts/`, `live/` and `embed/` forms become a `youtube-nocookie.com/embed/ID` player (start from `t=` or `start=` in seconds; autoplay requested on click or E).
- **No frame** (the link opens as before): `hop://`, `http` from an https page (mixed content blocked by the browser), an address of the same origin as the page (the `sandbox` would not protect it). An `http` address is framed from a page that is not https.
- **Walking into it (`enter`)**: the window opens with a "Load (contacts HOST)" button; no site is contacted before the visitor clicks.
- **Window**: title = zone name; the ↗ button opens the original address in a new tab (sites that refuse to be framed); the cross closes it and stops playback; one window at a time; `sandbox` and `referrerpolicy` set on the frame; not part of the window layout file.
- **Viewer**: "Open in a floating window of the page" box in the link zone form. Texts in French and English: `page.frame.newtab`, `page.frame.close`, `page.frame.load`, `viewer.zf.frame`.
- **Test**: `tests/zone_frame.py` (new, 22 checks: address given to the frame, YouTube, http and hop, https page by request interception, enter without loading, move, cross, Python and JavaScript mirror of the validation). Two defects introduced on purpose (mixed-content and same-origin guard removed; immediate loading on `enter`) make it fail. Zones family rerun without regression: `zones_url_cone`, `zone_cast`, `zone_audio`, `zone_distance`, `zones_numeros`, `image_zone`, `editeur_cone`, `radio_flux`, `i18n`, `modulaire`, `smoke`, `dist_a_jour`. `samples` (3 failures) and `lien_image` (4 failures) fail identically on `main` in the sandbox.
- **Changes in `dist\`** after `python build.py`: `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`. `VERSION`: `1.12.3`.
- **Not tried** (sandbox without access to YouTube or other sites): the real display of the player and of pages, Edge and Windows, touch, autoplay, videos whose embedding is forbidden or that ask for a sign-in, a YouTube player from a page opened as a file (try from an https address).
- **Still to update**: manual (§ 5.7, editor), `REFERENCE_JSON.md` (`frame` key), procedures, histories.

### 17/11/2026: manual appendix completed, double terrain in § 3.3, CHANGELOG and histories fixed

- **Finding**: batch 1.12.1 had replaced the batch 1.11.30 entry (both CHANGELOG files) and its history row (`HISTORIQUE.md`, `HISTORY.md`) with its own texts; its CHANGELOG entry was filed under 1.12.0 instead of "Unreleased", and its history row sat at the place of 1.11.30.
- **Fixed**: batch 1.11.30 entry and rows restored (text of commit `45a459f`); batch 1.12.1 entry and rows under "Unreleased" and after the 1.12.0 release.
- **Manual appendix (§ 13)**: three rows added, in French and in English (batches 1.11.6 to 1.11.12, 1.11.13 to 1.11.23, 1.11.30 to 1.11.35), with references to the sections that describe each addition.
- **Manual § 3.3**: new bullet "Never two overlapping terrains" (`oar2glb` 1.11.11, `glb2tiles` 1.11.12), in French and in English.
- **`REPRISE.md`**: state at batch 1.12.2; `presence_server.py` on the VM read by Klaatou (1.10.37, fingerprint `0168d70b`); demo up to date; rule 27 present in `REGLES.md`; documentation debt updated.
- No code changed. `VERSION`: `1.12.2`.

### 17/11/2026: `REPRISE.md` up to date (release 1.12.0)

- `REPRISE.md`: state at batch 1.12.1, last release 1.12.0, per-file numbers, batches 1.11.24 to 1.11.35, documentation debt.
- No code changed. `VERSION`: `1.12.1`.

## 1.12.0 (17/11/2026)

### 17/11/2026: release 1.12.0: audio zones, radio with several streams, Sound window and volume

- **Release**: 1.12.0 (17/11/2026), decided by Klaatou, gathers batches 1.11.1 to 1.11.35 (described below, under this same heading). The minor number goes up: features were added since 1.11.0. This batch only changes `VERSION` and the documents (manual title, overview, histories, this log); `dist\` and `VERSIONS.json` are unchanged.
- **Per-file numbers**: `index.html`, `glb-viewer.html`, `glb2html.py` 1.11.34; `carte.html` 1.11.29; `glb2tiles.py` 1.11.12; `oar2glb.py` 1.11.11; unchanged: `presence_server.py` 1.10.37, `oars2site.py` 1.10.25, `web3d_gui.py` 1.10.31, `diag_carte.py` 1.10.2, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4. Nothing to redo on the VM: `presence_server.py` does not change.
- **Tried by Klaatou** (17/11/2026): the Sound window and the volume sliders, the demo update. **Not tried here** (Linux sandbox): Windows, Edge, Firefox, Safari, a real touch screen, a real mp3 stream in the page, measuring the music volume (same formula as the radio, only the radio is measured).
- **Known documentation debt**: the manual annex (§ 13) has no row for batches 1.11.13 to 1.11.23; the "double terrain" (`oar2glb` 1.11.11, `glb2tiles` 1.11.12) was not re-read in manual § 3.
- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, rebuilt by `python fabriquer_paquets.py` after `VERSION` is set to 1.12.0), English then French:

  > **Web_3d 1.12.0: audio zones, radio with several streams, Sound window and volume**
  >
  > **Do not unzip over an existing package**: copy `index.html`, `carte.html` (and `favicon.ico`) into your folder instead.
  >
  > ### What's new
  >
  > **1. Audio zones** (manual § 5.20)
  > - New zone type `audio`: the sound files of a folder play in a loop within range while walking; `playlist.json`, ⏮ / ⏭ buttons and a track counter; remote sounds through `tracks`.
  >
  > **2. Radio zones** (manual § 5.19)
  > - A radio zone can offer several streams (`streams`, `[["name", "address"], ...]`), chosen from a list in the State block; the old keys `urls`, `labels` and `target` are still read.
  > - The Radio and Music lines show the distance and stay displayed (blinking distance) up to twice the range; tooltip with the zone and the stream name.
  > - A box on the line cuts the radio or the music.
  >
  > **3. Sound window and volume** (manual § 7.66)
  > - A small **Sound** window follows the radio and the music (▲ arrow on the State lines, click on the zone cone); it is part of the window layout.
  > - Its own **volume** for the radio and the music (50 % by default), independent of the Settings "Sounds" volume (beeps).
  > - The arrow pad can be moved (§ 7.33).
  >
  > **4. Other changes**
  > - The chat block folds with the **B** key and unfolds by itself on a message, an arrival or a departure; the help shows keys and titles in bold.
  > - New project icon; `oar2glb.py` never leaves two overlapping terrains in the GLB; `glb2tiles.py` no longer tiles the convoar "Terrain" when the "Terrain i,j" patches are there; the world map grid follows the page width.
  > - Documents: manual, overview, procedures, `CREATORS.md` (radio streams and the `--radios` list).
  >
  > **Presence server hosts**: nothing to do, `presence_server.py` is unchanged (1.10.37).

  > **Web_3d 1.12.0 : zones audio, radio à plusieurs flux, fenêtre Son et volume**
  >
  > **Ne pas dézipper par-dessus un paquet existant** : copier `index.html`, `carte.html` (et `favicon.ico`) dans votre dossier.
  >
  > ### Nouveautés
  >
  > **1. Zones audio** (manuel § 5.20)
  > - Nouveau type de zone `audio` : les fichiers son d'un dossier jouent en boucle à portée en promenade ; `playlist.json`, boutons ⏮ / ⏭ et compteur de pistes ; sons distants par `tracks`.
  >
  > **2. Zones radio** (manuel § 5.19)
  > - Une zone radio peut proposer plusieurs flux (`streams`, `[["nom", "adresse"], ...]`), au choix dans une liste du bloc État ; les anciennes clés `urls`, `labels` et `target` sont toujours lues.
  > - Les lignes Radio et Musique donnent la distance et restent affichées (distance qui clignote) jusqu'à 2 fois la portée ; bulle avec le nom de la zone et du flux.
  > - Une case sur la ligne coupe la radio ou la musique.
  >
  > **3. Fenêtre Son et volume** (manuel § 7.66)
  > - Une petite fenêtre **Son** suit la radio et la musique (flèche ▲ sur les lignes de l'État, clic sur le cône de la zone) ; elle fait partie de la disposition des fenêtres.
  > - Un **volume** propre à la radio et à la musique (50 % au départ), indépendant du volume des « Sons » de Réglages (les bips).
  > - Le pavé de flèches est déplaçable (§ 7.33).
  >
  > **4. Autres changements**
  > - Le bloc de chat se replie avec la touche **B** et se déplie seul à un message, une arrivée ou un départ ; l'aide met les touches et les titres en gras.
  > - Nouvelle icône du projet ; `oar2glb.py` ne laisse jamais deux terrains superposés dans le GLB ; `glb2tiles.py` ne tuile plus le « Terrain » de convoar quand les patches « Terrain i,j » sont là ; la grille de la carte des mondes suit la largeur de la page.
  > - Documents : manuel, vue d'ensemble, procédures, `CREATEURS.md` (flux radio et liste `--radios`).
  >
  > **Hébergeurs d'un serveur de présence** : rien à faire, `presence_server.py` ne change pas (1.10.37).

### 17/11/2026: `CREATORS.md`: radio streams and the `--radios` list

- `CREATEURS.md` and `CREATORS.md`: § 2 (the creator gives the host the addresses of his `streams` to get the track title), § 7 (what the server does with `--radios`: only the listed addresses, one connection every 30 s while a visitor listens, only the title is noted); the demo server state moves to 17/11/2026 (`--visits-names` and `--radios` active, from the launch line given by Klaatou).
- **Not done**: the silent walker (`--idle-walk`, absent from the demo launch line, so without effect there) and the bounded nickname registry (`--max-names`) are not in the note.
- No code changed. `VERSION`: `1.11.35`.

### 17/11/2026: Sound window: the volume slider takes the colour of the other sliders

- **Finding by Klaatou**: the volume slider of the Sound window was black while the other sliders of the page are blue. **Cause**: `#soundVolRow input` forced `accent-color:#000` (`src/template.html`); the Settings and light sliders have none and keep the browser colour.
- **Done**: `accent-color` removed from the slider; `tests/fenetre_son.py` checks that its accent colour is the one of the Settings slider.
- **Not tried**: the real look on Windows, Edge and touch (the test compares styles, not the picture). The checkboxes of the Radio and Music lines stay black (`accent-color:#000`); nobody asked to change them: to be decided.
- `VERSION`: `1.11.34`.

### 17/11/2026: overview up to date (Sound window, `streams`, volume); `MODE_EMPLOI` = the manual

- `VUE_ENSEMBLE.md` and `OVERVIEW.md`: the Radio line mentions multiple streams (`streams`) and the Sound window with its own radio and music volume.
- **Fix**: the batch 1.11.27 entry said `MODE_EMPLOI` was not in the repository; it is the old name of the manual, now `docs/fr/MANUEL.md` since v38, and the manual was up to date. Same fix in `REPRISE.md`.
- No code changed. `VERSION`: `1.11.33`.

### 17/11/2026: `verif_trad`: the inline code of `streams` is the same in French and English

- `verif_trad.py` gave 3 errors on the pairs changed by batches 1.11.27 and 1.11.29 (the inline code `["nom", "adresse"]` translated into English): `["label", "url"]` in `MANUEL.md` / `MANUAL.md` and `REFERENCE_JSON.md` (fr and en). Appendix line of the manual: batches 1.11.24 to 1.11.29. The check had not been run before these batches were delivered.
- No code changed. `VERSION`: `1.11.32`.

### 17/11/2026: delivery mechanics moved from `REGLES.md` to `REPRISE.md` (section 8)

- `REPRISE.md`: new section 8 (setting and particulars, delivering a change, before any delivery, what each delivery gives, visible texts and documents); the old section 8 becomes section 9. The content comes from rules 10, 11, 13 to 16, 18, 19, 21, 23 and the sandbox note of `REGLES.md` (a Project file, rewritten by Klaatou: those rules are now only a pointer, numbers kept; rule 25 stays there, because it names names that cannot be written in the repository).
- **New convention** (Klaatou's decision): in a series of PowerShell commands, only the first starts with the `cd`; section 0 and section 8.4 of `REPRISE.md`.
- No code changed. `VERSION`: `1.11.31`.

### 17/11/2026: initials removed from the batch 1.11.27 entry (rule 25)

- The batch 1.11.27 entry named the reviewer by initials; replaced by "Klaatou". No other text of the repository contains them. If batch 1.11.27 was committed before this fix, the initials stay in the git history.
- No code changed. `VERSION`: `1.11.30`.

### 17/11/2026: independent radio / music volume, speaker icon as a black drawing

- **Fix to batch 1.11.28**: the slider of the Sound window is no longer multiplied by the Sounds volume of Settings (its maximum was Settings' one). It alone sets the radio and music, from 1 to 100, **50 by default**; the Sounds volume now only sets the beeps. With no saved value (first start after the update), the slider takes the Sounds volume, so nothing changes to the ear.
- **Icon**: a black drawing (SVG) with 0, 1 or 2 waves replaces the emoji, too pale.
- **Tooltip** rewritten: it says what the slider sets, that the beeps and the Sounds volume are separate, and how to mute.
- Documents: manual § 5.19, § 5.20, § 7.66 (and the Sound window text).
- Files: `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/fenetre_son.py`, `tests/zone_cast.py`, `docs/*/MANUAL.md`, `VERSION` `1.11.29`. **Not tried**: Windows, Edge, touch, how it looks on screen.

### 17/11/2026: own volume for the radio and music, in the Sound window

- **New**: a loudspeaker icon in the header of the Sound window, left of the cross, shows and hides a volume **slider** (1 to 100, 100 by default) that only sets the **radio and music of the zones**. The real volume is the Sounds volume of Settings x this slider: chat and arrival beeps do not change. The value is kept by the browser (`srcVolume` in `glb2html_visitor`), not in the layout file. The icon drawing changes with the level (never the color). Escape hides the slider. To mute, use the line's box (the slider minimum is 1).
- Files: `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/fenetre_son.py`, `VERSION` `1.11.28`. **Not tried**: Windows, Edge, touch, how the emoji look. Still to update: manual § 7.66.

### 17/11/2026: documents for batches 1.11.24 to 1.11.26

- **Manual**: § 5.19 (`streams`, stream name, tooltip, mind the comma), § 7.66 (Sound window), movable pad (§ 7.33), § 7.44 (original layout), § 10.25 (`streams` and `--radios`), appendix § 13.3; `SIMPLE_PROCEDURES.md` § 14; histories fr and en.
- No code changed. `VERSION`: `1.11.27`. **Not checked**: Klaatou's review; `MODE_EMPLOI`, named by batch 1.11.24, is the old name of the manual (now `docs/fr/MANUEL.md` since v38): the manual is up to date.

### 17/11/2026: radio streams in one array: `streams` = `[["nom", "adresse"], ...]`

- **New**: a radio zone (`cast`) lists its streams in one array of pairs, the name first (`""` without a name): `"streams": [["Label 1", "url1"], ["Label 2", "url2"]]`. Moving, adding or removing a stream is moving, adding or removing one pair. Only `streams` is written (editor of the viewer, `--update`, `--zones`).
- **Compatibility**: the old keys `urls`, `labels` and `target` are still read and converted to `streams` (zones files and pages already made keep working). A missing label is kept empty; the page falls back to the zone name, then the zone id.
- **Tooltip of the Radio line**: without a zone `label` and with several streams, it starts with the stream line ("Flux : ..."), no longer with the zone id.
- Files: `src/core.js` (`cleanZone`, tooltip of the zone), `src/gen_tpl.py` (`clean_zones`, same result), `src/template.html` (radio module), `src/viewer_tpl.html` (editor), `docs/*/REFERENCE_JSON.md`, `tests/radio_flux.py`, `tests/fenetre_son.py`, `VERSION` `1.11.26`. Still to update: manual (section 5.19), procedures, history.

### 17/11/2026: Sound window title shows the type of the active zone

- The title of the Sound window shows the type of the zone whose line is displayed (the nearest one, or the one whose box is ticked: only one is active at a time): "Sound · Radio" or "Sound · Audio playlist" ("Son · PL Audio" in French).
- Files: `src/template.html`, `src/i18n/fr.json`, `src/i18n/en.json`, `tests/fenetre_son.py`, `VERSION` `1.11.25`.

### 17/11/2026: movable arrow pad, Sound window (zone radio and music) in the window layout

- **Arrow pad**: a grip above the pad; dragging the grip moves it (mouse and finger), double-click puts it back; the position is kept by the browser (`glb2html_padPos`) and is part of the layout file (save / load / reset).
- **Sound window** (new, fourth window after H, I, L): repeats the Radio and Music lines of the Status window (text, distance, previous / next with n/N, "mute" box, stream choice). The arrow on those lines opens it **and closes the Status window**; the cross closes it. It is movable, resizable by its right edge, dockable on the piles, saved in the layout file; its size follows its content. The Status window lines are unchanged.
- **Cone click**: a click on the cone of a zone radio or audio zone in range shows or closes the Sound window (a click on a zone out of range does nothing; the click is no longer reported to the presence server as a zone activation).
- Files: `src/template.html`, `src/core.js`, `tests/v41.py`, `src/i18n/fr.json`, `src/i18n/en.json`, `VERSION` `1.11.24`. Still to update: manual (windows, pad), `MODE_EMPLOI`.

### 17/11/2026: `REPRISE.md` trimmed (601 lines, 166 KB, down to 150 lines, 36 KB)

- **Finding**: `REPRISE.md` duplicated the changelog (log of batches 1.7.12 to 1.11.12: about 49 KB), stacked eleven "Decisions of the period" blocks and eleven "Pitfalls of the period" blocks, and kept three "Documents behind" paragraphs for different states (1.11.9, 1.11.1, 1.10.31). Every conversation reads it first.
- **Done**: new `REPRISE.md` sorted by topic (start of a conversation, project, state, architecture, commands, settled decisions, to do, documents behind, pitfalls); a single "Documents behind" block; state at 17/11/2026 (1.11.23, per-file numbers); lessons of batch 1.11.20 added (reviewing a local LLM's batch, checking version numbers with `git log`, `git checkout -- .` wipes uncommitted patches). The old file is kept **as it was** in `REPRISE_ARCHIVE.md` (annex "REPRISE.md of 15/11/2026"). History rows for batches 1.11.22 (missed) and 1.11.23.
- No code changed. `VERSION`: `1.11.23`. **Not checked**: that nothing essential is missing (Klaatou's review wanted).

### 17/11/2026: version numbers of batches 1.11.13 to 1.11.16 fixed

- **Finding**: Qwen's batches carried wrong numbers: `urls` and `labels` (batch 1.11.13) were called 1.11.12 in the code comments, and the entry for the ⏮ ⏭ buttons with counter announced `VERSION` 1.11.15 while the batch is 1.11.16 (`git log`).
- **Fix**: `1.11.12` comments → `1.11.13` (`src/core.js`, `src/template.html`); entry of the buttons with counter: 1.11.16; 1.11.20 entry: "batches 1.11.13 to 1.11.16". Entries 1.11.12 and earlier are not touched. `VERSION`: `1.11.22`.

### 17/11/2026: documents of batches 1.11.13 to 1.11.20: multi-stream radio, distance, out of range, tooltips

- **Documents**: `docs/fr/MANUEL.md` and `docs/en/MANUAL.md`: § 5.19 (several streams `urls` and `labels`, distance and out of range), § 5.20 (distance, ⏮ ⏭ buttons and counter), § 7.66 (checkbox and tooltip of the lines), § 10.25 (each `urls` stream in `--radios`); `REFERENCE_JSON.md` (French and English: a radio's `target`, new `urls` and `labels` rows); `PROCEDURES_SIMPLES.md` and `SIMPLE_PROCEDURES.md` § 14 (pointer); `HISTORIQUE.md` and `HISTORY.md` (batches 1.11.10 to 1.11.21).
- No code changed. `VERSION`: `1.11.21`. **Changes in `dist\`** after `python build.py`: only `docs\REFERENCE_OPTIONS.md` (its generation date).

### 17/11/2026: multi-stream radio and Radio / Music lines: fixes from the review of lots 1.11.13 to 1.11.16

- **Finding** (review and measurements in Chromium): (1) `glb2html.py --zones` dropped `urls` and `labels` of a radio zone (`clean_zones` in `gen_tpl.py` had not been adapted: the zone came out with `"target": ""`, so silent, with no message); (2) after a stream error, choosing another stream in the list did not play it (the error flag was per zone, the line showed the new stream's name with the old one's cause); (3) the stream list was rebuilt on every `selSync()` call (24 DOM mutations for 6 steps of one metre: an open list could close while walking); (4) in the viewer editor, with several streams, editing the address had no effect (`urls` takes precedence over `target`); (5) unchecking the Radio or Music checkbox of the State window stopped the sound but the matching Settings checkbox stayed checked (only the other source was unchecked).
- **Fixes**: (1) `clean_zones` keeps `urls`, `labels` and `target` (= first address) like `cleanZone` in `core.js` (same limits: 500 addresses, 600 and 60 characters, control characters removed, an empty address removes its label); (2) the error is remembered per zone **and** per stream (`bk()`), forgotten when leaving the zone and when that stream is chosen in the list (it is then tried again); (3) the list is rebuilt only when the zone changes (`selFor`); (4) the editor also rewrites the first address of `urls`; (5) the State window checkbox also updates the Settings checkbox of the same source. Tidying: working comments left in the code removed, comments deleted by mistake restored (1.11.1, 1.10.34, role of `bad`), `1.11.x` replaced by `1.11.13`, unused language key `page.opt.radio.stream` removed (`tests/i18n.py` passes again), indentation of `page.opt.sounds`.
- **Test**: new `tests/radio_flux.py` (18 checks: `--zones` with `urls` and `labels`, same result in Python and JavaScript on dirty values, stream list and labels, broken stream then another stream, broken stream tried again, list not rebuilt at each step, back to the first stream when leaving the zone, State window checkbox, ⏮ ⏭ buttons and n/N counter with wrap-around, shape of the editor fix). **Not tried**: the viewer editor on screen (the fix is read in the code), Windows and Edge.

### 17/11/2026: radio and music zones: tooltip on the State window lines

- **Request**: a tooltip when hovering the Radio and Music lines, explaining what they contain (zone name, title, distances, commands).
- **Feature** (`src/template.html`, `RADIO`, `MUSIC` blocks and the State window): `title` attribute (the browser's native tooltip) on each line, rewritten whenever the line changes and every metre; the checkbox and the ⏮ ⏭ buttons keep their own tooltip. Radio: zone, current stream (n/N when there are several), track title when known, distance, range and state (in range, or out of range: the sound is stopped), commands (checkbox; stream list when there are several). Music: zone, current track (n/N), distance, range and state, commands (checkbox; ⏮ ⏭ when there are several tracks). Eleven `page.tip.*` language keys (French and English).
- **Limits**: the native tooltip appears after about a second, does not follow the mouse and does not exist on touch screens; a custom bubble would be possible, not done.
- **Test**: `tests/zone_distance.py` (3 checks added: radio tooltip in range, out of range, music tooltip).

### 17/11/2026: radio and music zones: the line stays displayed out of range, the distance blinks

- **Request**: when walking past the range the line vanished from the State window; it must stay, with the distance, and show that the range is exceeded by blinking the distance.
- **Cause**: `zoneTick` (`core.js`) only kept zones within range (`d <= z.radius`); outside, `onCast(null)` hid the line.
- **Fix**: `zoneTick` also keeps the nearest radio zone and audio zone **out of range, up to twice the range** (estimate, to be calibrated); `onCast` and `onAudio` get a 4th argument (out of range); `RADIO` and `MUSIC` then stop the stream (nothing is downloaded) and show "♪ Radio: NAME — out of range (63 m / 50 m)"; a zone in range takes precedence over one out of range; when back in range, a failed stream is tried again; beyond twice the range the line disappears as before. The distance is a `<span>` (`srcFar`): it blinks through opacity (no colour: colour blindness); with the system's "reduced motion" setting (`prefers-reduced-motion`) it does not blink: bold and underlined. Two language keys (`page.radio.far`, `page.music.far`, French and English).
- **Test**: `tests/zone_distance.py` (line kept out of range with the blinking, removed beyond twice the range, stream stopped, resumed on return); `tests/zone_cast.py` adapted (the line now stays up to twice the range).

### 17/11/2026: radio and music zones: the status line shows the distance to the source

- **Request**: after the radio name and the title, show the distance to the source, to explain the lower volume and warn before the cut-off when walking away.
- **Finding**: `zoneTick` (`core.js`) already computed the distance every frame (volume `1 - d / range`) but only called the page back when the zone or the gain (within 0.01) changed; the "Radio" and "Music" lines are rewritten only on a state change. No message goes to the presence server: everything is local.
- **Fix**: `onCast` and `onAudio` receive the distance as 3rd argument and are called again when the whole metres change (`castM`, `audM`); `RADIO.set` and `MUSIC.set` keep it and rewrite the line only while playing or connecting; `distTxt` appends "(37 m / 50 m)" (rounded distance, range of the zone). Not shown on error, muted sound or waiting for a click. No language key added (same unit in French and English). The volume curve is unchanged (5 % floor up to the range limit, then cut-off).
- **Test**: `tests/zone_distance.py`.

### 16/11/2026: Audio playback: ⏮/⏭ buttons and track counter for the playlist

- **Requested by Klaatou**: add buttons to skip to the next and previous track in an audio zone, and display the current track number (e.g., "1/14") between them.
- **Function** (`src/template.html`, `MUSIC` block and State window): added `next()` and `prev()` (looping at ends) and `trackIndex()` functions to the `MUSIC` object. Added ⏮ and ⏭ buttons and the counter in the State window, next to the "♪ Music: …" line, visible only if the playlist has more than one track.
- **Change in `dist\`** after `python build.py`: `index.html`, `glb-viewer.html` and `glb2html.py`. `VERSION`: `1.11.16`.

### 16/11/2026: Audio playback: ⏭ (next) and ⏮ (previous) buttons for audio zones playlist

- **Requested by Klaatou**: add a button to skip to the next track in an audio zone playlist (type `audio`), and a button to go back to the previous track.
- **Function** (`src/template.html`, `MUSIC` block and State window): added `next()` and `prev()` functions to the `MUSIC` object. Added buttons in the State window, next to the "♪ Music: …" line, visible only if the current zone's playlist has more than one track (`MUSIC.count() > 1`). The index loops: at the end of the playlist, `next()` goes back to the first track, and `prev()` on the first track goes to the last one.
- **Change in `dist\`** after `python build.py`: `index.html`, `glb-viewer.html` and `glb2html.py`. `VERSION`: `1.11.15`.

### 16/11/2026: state window: checkbox to cut the radio or the music sound, next to the line

- **Klaatou's request**: a checkbox right next to the "Radio: [name]" line (or the track title for an audio zone) of the state window, with the same action as the matching Réglages checkbox: cut the sound, bring it back on re-check; the checkbox state must follow the logic of `RADIO.refresh0()`.
- **Function** (`src/template.html`, state block, `C.walk`): each "♪ Radio: ..." / "♪ Music: ..." line carries a checkbox (`stateRadioCk` / `stateMusicCk`) in front of its text, which moves into a `<span>` (the checkbox is no longer overwritten by the line). The change repeats exactly the Réglages checkbox action: `VIS.radio` / `VIS.music` updated, the other source unticked everywhere (Réglages checkboxes `visRadio`/`visMusic` **and** the other state checkbox), `visSave()`, `audioArbitre()`, `RADIO.refresh()`, `MUSIC.refresh()`. The checkbox state is re-synchronised on every pass of `RADIO.show()` / `MUSIC.show()` — that is, on every decision of `RADIO.refresh0()` / `MUSIC.refresh()`, including the "off" pass (`lvl() <= 0`): ticked when `VIS.radio` / `VIS.music`, disabled when sounds are off (like the Réglages sub-checkboxes). The line text and "Copy the diagnostic" are unchanged (the checkbox contributes no text to `textContent`).
- **Also in this lot**: the previous change, support for the `urls` array and `labels` for radio zones (several streams per zone, stream titles, stream selection in the state window).
- **Changes in `dist\`** after `python build.py`: `index.html`, `glb-viewer.html` and `glb2html.py` (they embed the template). `VERSION`: `1.11.13`. **Not tried**: a real browser (the code follows exactly the existing `RADIO`/`MUSIC` paths).

### 15/11/2026: glb2tiles: the convoar "Terrain" is not tiled when the "Terrain i,j" patches are there

- **Report** (ship region of a third party's site, ground still striped cream/navy with the sea off, although the duplicate had been removed from the tile): the overview `region.overview.glb` (read directly: 177 triangles of 26 m at y = 1.0000, colour (3,16,29), over x 12 to 252, z -12 to -252 of the ship's cell) lies at the same level as the 4 m sand cells of the patches. With the overview file removed, the ground is clean.
- **Cause**: the convoar `Terrain` node (16 384 vertices, textured material) has no `extras.terrain`, so `vue_ensemble` treats it as an object: simplified into large triangles, coloured with the texture average (a very dark blue), laid over the patches. Measured on the original tile: the old code gives 200 dark triangles in the overview, the new one 0. Also, tiling a GLB that had both terrains put both in the tiles.
- **Fix** (`tools/glb2tiles.py`, `construire_racines`): if at least one root carries `extras.terrain` and a root named exactly `Terrain` still has a mesh and no `extras.terrain`, that root is not tiled (same rule as `terrain_doublon` of `oar2glb.py`): neither in the tiles nor in the overview. Without patches nothing changes. The plan report gives one line: number, triangles, MB saved. Unrelated to `--exclude` (separate counter).
- **Test**: `tests/glb2tiles.py`, 2 checks (with patches: `Terrain` in no tile, the patch is there; without patches: `Terrain` kept). The first fails with the old code. The `dist` journal check of the same file now reads the tool's output as UTF-8 (the tool writes UTF-8 on purpose; it was read with the Windows code page and could not pass there). **Not covered**: tiles and overviews already made are not repaired: tile again from the repaired complete `region.glb`.
- **Changes in `dist\`** after `python build.py`: `glb2tiles.py`. `VERSION`: `1.11.12`.

### 15/11/2026: oar2glb: never two overlapping terrains in the GLB

- **Report** (GLB of a region on a third party's site): the page's ground was striped, cream and green fighting for the screen. The GLB held convoar's `Terrain` node **with its mesh** and the 16 `Terrain i,j` patches of `oar2glb.py`, at the same level.
- **Guard**: `terrain_doublon` (`oar2glb.py`), called after `terrain_pipeline`: if `Terrain i,j` patches are in the GLB, the mesh of any convoar `Terrain` node that still has it is removed (same rule as `remove_node`), with the message "[terrain] N convoar "Terrain" node(s) still had their mesh on top of the patches (striped ground): mesh removed". Without patches, or without a `Terrain` node: nothing changes. **Not covered**: `--terrain-only` (a GLB already made is repaired with the separate tool `glb_terrain_fix.py`, outside the repository).
- **Cause not established**: the current code already removes that mesh when it adds the patches; we do not know which step put both terrains together in this GLB.
- **Checked**: on the real GLB, `terrain_doublon` gives the same nodes and the same scene as `glb_terrain_fix.py`. **Test**: `tests/terrain.py`, six checks added (duplicate removed and patch kept, message, second pass without effect, convoar terrain alone untouched, patches alone untouched, node with children).
- **Changes in `dist\`** after `python build.py`: `oar2glb.py`. `VERSION`: `1.11.11`. **Not tried**: a full conversion with the real convoar.

### 15/11/2026: world map: the grid follows the page width

- **Klaatou's report**: `carte.html` shows the thumbnails in rows of 5, however wide the page is; when the page is made narrower the number of columns adapts.
- **Cause**: `main{max-width:1000px}` (`src/gen_tpl.py`, style of the map page) capped the usable area at 960 px; 5 thumbnails of 170 px with their 12 px gaps take 898, a sixth would need 1090. Measured in Chromium before the fix (14 regions): 4 columns at 800 px, 5 at 1300 px, 5 at 1900 px.
- **Fix**: `main{max-width:none}`: in automatic layout (regions without distinct positions) the grid shows as many columns as fit. The title and the footer keep the room they take. The position layout (distinct `x`, `y`) still follows the coordinates and does not change.
- **Test**: `tests/carte_largeur.py` (new, 3 checks: 800 px, 1900 px, growth). Fails before the fix (5 columns at 1900 px), passes after.
- **Changes in `dist\`** after `python build.py`: `carte.html`, `glb-viewer.html` and `glb2html.py` (they embed the map template, including the standalone `--map-page`). `VERSION`: `1.11.10`. **Not tried**: Edge and Windows.

### 15/11/2026: documents: audio zones, formats, remote sound and `tracks`

- **Klaatou's request**: correct the audio zones documentation.
- **Manual** (`MANUEL.md` and `MANUAL.md`, § 5.20): "mp3 and m4a/aac play everywhere" (never checked) replaced by "depends on the browser" (tried by Klaatou: `.aac`); new: a remote sound over `https://` is accepted, a page served over `https` refuses an `http` sound (mixed content), the remote site must accept being played from another site (not tried), `tracks` is entered by hand in `NOM.zones.json` (no field in the viewer). **`REFERENCE_JSON.md`** (`tracks` key) and histories (FR and EN).
- **No code changes**. `VERSION`: `1.11.9`.

### 15/11/2026: tab icon without the yellow ring

- **Klaatou's request**: the icon is fine at the bottom right of the pages, but nothing can be seen in the browser tabs; remove the yellow ring to get a bigger sphere.
- **Replaced**: `src/favicon.ico` only (ICO 16, 32, 48 and 64 px, transparent background): the sphere alone, cropped, fills the whole square (the useful image only filled 43 of 64 pixels); a yellow arc remains in front of the sphere. `src/credit.png` (the "Made with Web_3d" icon at the bottom right) does not change.
- **To do after `python build.py`**: `dist\favicon.ico` changes; **copy this file next to each published `index.html`** (the page uses it for the tab; without it, it takes the embedded PNG icon, with the ring). The desktop shortcuts (`web3d_gui.py --shortcuts`) use it too, but Explorer keeps the old image in its cache (see `ie4uinit.exe -show`). `VERSION`: `1.11.8`.
- **Not tried**: the look in a real Edge or Chrome tab on Windows (seen only as enlarged images, light and dark backgrounds).

### 15/11/2026: reflections message: "shiny or metallic"

- **Klaatou's request**: the bar said "metallic (PBR) materials" for PalmIsland, an old OAR without PBR. Found in the GLB: 27 of 210 materials carry a `metallicFactor` of 0.25, 0.5 or 0.75 (the shiny materials of old OARs); the page's count is exact, the word "PBR" was misleading.
- **Text** (`src/i18n`, FR and EN): `This region contains N shiny or metallic material(s). Turn on the reflections at 60 %?`. **Test**: `tests/reflets_metal.py` (two expected texts). **Manual** § 7.65 (FR and EN): the message and the PalmIsland case. The detection does not change.

### 15/11/2026: tutorials corrected, and "update the zones of a region already online"

- **Klaatou's remark**: after the `--audio-list` command, the tutorial still made him click "Update the list" in the viewer (both do the same thing: my tutorial asked for both); publishing was too short; a beginner needs the export and the update of an existing region in detail.
- **`SIMPLE_PROCEDURES.md` and `PROCEDURES_SIMPLES.md`**: § 14 (radio) and § 15 (playlist) rewritten: the playlist is made **once** (command, or button as a variant), the existing zones are imported before adding one, publishing points to the new **§ 16 "Update the zones of a region already online"**: which case is yours (shared shell, tiles, standalone page), import of the current zones (otherwise they vanish from the export), edit, export (`zones.json`), keep a copy then rename to `NOM.zones.json` and replace, try at home, publish only what changed, check online, go back.
- **Manual** (§ 5.20) and **indexes**: pointers to § 15 and § 16; histories (FR and EN). **No code changes**. `VERSION`: `1.11.6`.

### 15/11/2026: documents for batch 1.11.4 (audio zones) and step-by-step tutorials

- **Klaatou's request**: the documents of the audio zones, with complete tutorials "I want to put a radio" and "I want to put a playlist".
- **Manual** (`MANUEL.md` and `MANUAL.md`): new § 5.20 (`audio` zone: folder, order, `playlist.json` by command or viewer button, `tracks`, range and volume, radio or music, "does not play?", publishing, tried / not tried); § 7.66: "Music" line and "Zone music" box; `--audio-list` in the tools table; "Additions of 1.11.4" row of the appendix.
- **Tutorials** (`PROCEDURES_SIMPLES.md` and `SIMPLE_PROCEDURES.md`): § 14 "Put a radio in a region" rewritten step by step (choose the stream, place, try, save, publish, try again, title); new § 15 "Put a playlist of my own sounds in a region".
- **`REFERENCE_JSON.md`** (FR and EN): seven kinds of zones, `type`, `radius`, `cone`, new keys `folder` and `tracks`, example `ambiance`. **Index, overview, README, histories** (FR and EN).
- **No code changes** (`dist\` and `VERSIONS.json` identical). `VERSION`: `1.11.5`. **Not done**: a button of the launcher for `--audio-list` (not in batch 1.11.4 either). **Still to update**: nothing known.

### 15/11/2026: local audio zones (new `audio` zone type)

- **Klaatou's request**: play sound files (mp3 or other formats) from a folder as a playlist when walking near a zone.
- **New zone type `audio`**: a sub-folder of sound files (`"folder": "audio"`) is the playlist; files are played in alphabetical order (numbers compared as numbers: `2` before `10`, case ignored), in a loop, while the visitor walks inside the range (1 to 200 m). Volume = (1 - distance / radius) x Sounds volume; only the nearest audio zone plays. The zone is never linked to an element and has no "click or E" prompt. Formats: mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm.
- **Playlist**: a static host cannot list a folder, so the page reads `playlist.json` (`{"tracks": [...]}`, a plain array is accepted) in the folder, searched like images (region folder, `medias` sub-folder first). A zone may carry an optional `tracks` array instead (names or http(s) addresses). An unreadable track is skipped; a missing, empty or unreadable list is said in the new "Music" line.
- **Producing `playlist.json`**: `python glb2html.py --audio-list "CHEMIN\NOM\audio"` (also with `--dry-run`), or the viewer button "Update the list" of the zone (Chrome/Edge, region folder connected); both give the same order.
- **Radio and music exclusive**: two checkboxes in Settings, "Zone radio" and "Zone music"; ticking one unticks the other. Both ticked (default): the stronger of the two zones wins, the radio on a tie.
- **Test**: `tests/zone_audio.py` (command, page in Chromium with WAV tracks, viewer with a simulated folder). Not tried by Klaatou yet; MP3 playback not tried in the sandbox (no MP3 decoder there). **Documents**: in one later batch.

### 15/11/2026: documents for batches 1.11.1 and 1.11.2

- **Klaatou's request**: bring the documents that were behind for 1.11.1 up to date (and the 1.11.2 icon).
- **Manual** (`MANUEL.md` and `MANUAL.md`): **B** key in the key tables (§ 7.1 and § 7.2); foldable chat block (§ 7.25); help: keys and titles in bold, "B" line of the Chat group (§ 7.39); radio title requested only when listened to, requests spaced at least 1.5 s apart (§ 5.19 and § 10.25); "Additions of 1.11.1 and 1.11.2" row of the appendix (§ 13).
- **README** (`README.md` and `README.fr.md`): "B" row of the key table. **Histories** (`HISTORIQUE.md` and `HISTORY.md`): three rows (batches 1.11.1 to 1.11.3).
- **Tried by Klaatou** (15/11/2026): the B key, the unfolding when a visitor arrives, the bold help; his system and browser are not noted. **Not tried**: a real touch screen ("Close" folding the block).
- **No code changes** (`dist\` and `VERSIONS.json` identical). `VERSION`: `1.11.3`. **Still to update**: nothing known.

### 15/11/2026: new project icon ("Web 3D" globe)

- **Klaatou's request**: replace the project icon with the "Web 3D" globe (everywhere it is used).
- **Replaced**: `src/favicon.ico` (a real ICO file, 16, 32, 48 and 64 px, transparent background) and `src/credit.png` (64 px, the "Made with Web_3d" icon and the icon embedded in the pages: the same image). The supplied file was a PNG named `.ico`: converted to ICO.
- **Change in `dist\` after `python build.py`**: `favicon.ico`, `index.html`, `glb2html.py`, `glb-viewer.html`, `carte.html` (the PNG icon is embedded in the pages). `VERSION`: `1.11.2`.
- **Note**: at 16 px (browser tab) the "Web 3D" text is not readable, only the globe and the ring show; pages already built keep the old embedded icon until they are rebuilt (`glb2html.py --update`); a `favicon.ico` placed next to a page is still preferred to the embedded icon.

### 15/11/2026: foldable chat block (B key), bold help, radio title requested only when listened to

- **Klaatou's request**: be able to fold the chat, have it unfold by itself when someone writes, arrives or leaves, and have the help show keys and titles in bold; then, seen in the presence server console: with the radio unchecked in Settings, the server kept reading the stream title every 30 s for nobody.
- **Chat block**: the **B** key folds / unfolds the chat block ("Bloc de chat"), with no delay and no Settings checkbox. Folded, nothing is left on screen; a message, or another visitor arriving or leaving, unfolds it and it stays unfolded until folded again with B. **Enter** unfolds it and opens the input. Replaying the history on connection does not unfold it. The state is kept (`web3d.chat.fold`). On touch, "Close" closes the input and folds the block. Fixed on the way: when opening the input the block was made visible after taking focus, so focus was lost while folded.
- **Help**: in each line, the text before the first ":" (keys, gestures) is bold; group titles are bold capitals. New line "B: fold / unfold the chat block"; "arrow keys: walk" replaces the old movement wording.
- **Radio**: the page only asks the server for the stream title when it is really listened to (radio checkbox on, sounds on, volume above 0, stream with no error or mixed content); otherwise it withdraws its request and the server stops reading the stream when nobody listens. Since the server ignores a "radio" message received less than 1 s after the previous one (withdrawal included), the page spaces its requests by at least 1.5 s and sends the last wanted value when due. `presence_server.py` is not changed.
- **Change in `dist\`**: `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html` 1.11.1. `VERSION`: `1.11.1`.
- **Tests**: `tests/chat_replie.py` (new, 16 checks: fold, unfold on message, arrival, departure, Enter, history, bold help); `tests/radio_titre.py` extended (radio unchecked: no request; checked: request; unchecked again: request withdrawn). Pass: `radio_titre`, `chat_replie`, `i18n`, `dist_a_jour`, `smoke`, `chat_fleches`, `apropos`, `v36`, `v37_chat`, `v46`. `v33` (too long here) fails two checks (cursor of the "none" zone, label blinking) **also on 1.11.0**; its "@Bo" check could not be compared (timeout). **Not tested here**: Windows, Edge, real touch.

## 1.11.0 (15/11/2026)

### 15/11/2026: release 1.11.0: radio zones, metallic reflections, lighter textures, automatic sea, `oars2site.py`

- **Release**: 1.11.0 (15/11/2026), decided by Klaatou, gathers batches 1.10.1 to 1.10.38 (described below, under this same heading). The minor number goes up: features were added since 1.10.0. This batch only changes `VERSION` and the documents (manual title, § 13 lines, overview, histories, this log); `dist\` and `VERSIONS.json` are unchanged.
- **Per-file numbers**: `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` 1.10.36; `presence_server.py` 1.10.37; `oar2glb.py`, `glb2tiles.py` 1.10.26; `oars2site.py` 1.10.25; `web3d_gui.py` 1.10.31; `diag_carte.py` 1.10.2; unchanged: `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4. To do on the VM: `presence_server.py` 1.10.37 (`scp`, restart; `--idle-walk 0` in `lance_presence.sh`, Klaatou's decision).
- **Tried by Klaatou** (Windows, Edge, demo): the radio zones and their titles, the reflections, the automatic sea, the launcher, `--tex-only`, the full suite on 12/11 (93 tests out of 95, `websockets` 16.0). **Not tried**: a real background tab for the silent walker; `oars2site.py` with the real convoar; macOS; Safari.
- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, rebuilt by `python fabriquer_paquets.py` after `VERSION` is set to 1.11.0 so that they contain the 1.10.36 pages), English then French:

  > **Web_3d 1.11.0: radio zones, metallic reflections, lighter textures, automatic sea, `oars2site.py`**
  >
  > ### What's new
  >
  > **1. Radio zones** (manual § 5.19)
  > - A new zone type `cast` plays an Icecast / SHOUTcast stream while walking within range, louder when closer; one radio at a time, stopped out of range and in the global view.
  > - The track title is shown when the presence server reads it in the stream (`--radios FILE`, manual § 10.25).
  > - The "Radio" line of the State block says why a stream does not play (mixed content, refused or unreadable stream).
  >
  > **2. Web page**
  > - Metallic reflections: new "Metallic reflections" slider in Settings (0 % by default; the page offers 60 % when the region has metals; § 7.65); diagnostic shown in a resizable window (§ 7.53).
  > - Automatic sea: `oar2glb.py` reads the region's water height from the OAR and the page starts at it (`seaM`; `--sea-m`, `--water-from` to fix a region already converted; § 3.13).
  > - `url` zones open on entering (`trigger` `enter` / `both`, `hop://` in the same tab); `cone` key per zone (§ 5.7.1).
  > - `--no-credit` removes the "Made with Web_3d" icon; the world map remembers the nicknames key (§ 9.16).
  >
  > **3. Conversion tools**
  > - Lighter textures: `oar2glb.py --tex-size`, `--tex-quality`, `--tex-only GLB` (on a GLB already made), table of texture sizes, `glb-stats.py` (§ 3.12).
  > - New `oars2site.py`: a folder of OARs becomes a complete site, one region after another, with the world map (`CONVERT_OARS.md`).
  > - Python 3.14: `glb2html.py` opens again. Tools no longer stop on a redirected output on Windows.
  >
  > **4. Graphical launcher** (§ 3.9)
  > - Project icon, `glb-stats.py` in the list, "Function" line, File / Folder buttons for `OAR` and `GLB` parameters, no "press Enter" after `--help`.
  >
  > **5. Presence server** (§ 10)
  > - Bounded nickname registry (`--max-names`), last address of the relay header, no more `KeyError` on simultaneous disconnections, visits log with the nicknames of visitors in the global view (`--visits-names`).
  > - Silent walker: a walker whose page is in the background is no longer counted nor shown after `--idle-walk` minutes (3 by default, `0` = never; § 10.26).
  > - Security review of the pages and the server (no page flaw found).
  >
  > **6. Documentation**
  > - Manual § 3.12, § 3.13, § 5.19, § 7.65, § 10.25, § 10.26; `CONVERT_OARS.md`; simple procedures § 12 to § 14; `REFERENCE_JSON.md` (`cast` zones, `seaM`, `credit`).
  >
  > ### Updating
  >
  > - If you already have one of the packages, copy only `index.html` and `carte.html` into your folder.
  > - Do not unzip the new zip over it: that would overwrite your configuration, zones and images.
  > - Presence server hosts: replace `presence_server.py` and restart it; the new options are optional.

  > ---
  >
  > **Web_3d 1.11.0 : zones radio, reflets métalliques, textures allégées, mer automatique, `oars2site.py`**
  >
  > ### Nouveautés
  >
  > **1. Zones radio** (manuel § 5.19)
  > - Un nouveau type de zone `cast` joue un flux Icecast / SHOUTcast en promenade à portée, plus fort quand on s'approche ; une radio à la fois, arrêtée hors de portée et en vue globale.
  > - Le titre du morceau s'affiche quand le serveur de présence le lit dans le flux (`--radios FICHIER`, manuel § 10.25).
  > - La ligne « Radio » du bloc État dit pourquoi un flux ne joue pas (contenu mixte, flux refusé ou illisible).
  >
  > **2. Page web**
  > - Reflets métalliques : nouveau curseur « Reflets métalliques » dans Réglages (0 % par défaut ; la page propose 60 % quand la région a des métaux ; § 7.65) ; diagnostic affiché dans une fenêtre redimensionnable (§ 7.53).
  > - Mer automatique : `oar2glb.py` lit le niveau d'eau de la région dans l'OAR et la page démarre à ce niveau (`seaM` ; `--sea-m`, `--water-from` pour corriger une région déjà convertie ; § 3.13).
  > - Les zones `url` s'ouvrent en entrant (`trigger` `enter` / `both`, `hop://` dans le même onglet) ; clé `cone` par zone (§ 5.7.1).
  > - `--no-credit` retire l'icône « Réalisé avec Web_3d » ; la carte des mondes mémorise la clé des pseudos (§ 9.16).
  >
  > **3. Outils de conversion**
  > - Textures allégées : `oar2glb.py --tex-size`, `--tex-quality`, `--tex-only GLB` (sur un GLB déjà fait), tableau des tailles de textures, `glb-stats.py` (§ 3.12).
  > - Nouvel outil `oars2site.py` : un dossier d'OAR devient un site complet, une région après l'autre, avec la carte des mondes (`CONVERTIR_OARS.md`).
  > - Python 3.14 : `glb2html.py` s'ouvre de nouveau. Les outils ne s'arrêtent plus sur une sortie redirigée sous Windows.
  >
  > **4. Lanceur graphique** (§ 3.9)
  > - Icône du projet, `glb-stats.py` dans la liste, ligne « Fonction », boutons Fichier / Dossier pour les paramètres `OAR` et `GLB`, plus de « Entrée » après `--help`.
  >
  > **5. Serveur de présence** (§ 10)
  > - Registre des pseudos borné (`--max-names`), dernière adresse de l'en-tête du relais, plus de `KeyError` à des déconnexions simultanées, journal des visites avec les pseudos des visiteurs en vue globale (`--visits-names`).
  > - Promeneur muet : un promeneur dont la page est en arrière-plan n'est plus compté ni montré après `--idle-walk` minutes (3 par défaut, `0` = jamais ; § 10.26).
  > - Audit de sécurité des pages et du serveur (aucune faille trouvée dans les pages).
  >
  > **6. Documentation**
  > - Manuel § 3.12, § 3.13, § 5.19, § 7.65, § 10.25, § 10.26 ; `CONVERTIR_OARS.md` ; procédures simples § 12 à § 14 ; `REFERENCE_JSON.md` (zones `cast`, `seaM`, `credit`).
  >
  > ### Mise à jour
  >
  > - Si vous avez déjà un des paquets, copiez seulement `index.html` et `carte.html` dans votre dossier.
  > - Ne dézippez pas le nouveau zip par-dessus : cela écraserait votre configuration, vos zones et vos images.
  > - Hébergeurs d'un serveur de présence : remplacez `presence_server.py` et relancez-le ; les nouvelles options sont facultatives.


### 15/11/2026: documents for batch 1.10.37: silent walker (batch 1.10.38)

- **Done**: manual (French and English): new § 10.26 (`--idle-walk`, what a silent walker is, what he keeps, log lines, "silent" role of `liste`, the author's choice), additions line of § 13 (batches 1.10.30 to 1.10.38); `PROCEDURES.md` § 11 (French and English): `--idle-walk 0` in the server options and in `lance_presence.sh` (Klaatou's decision: a radio listener in the background stays counted as present); histories (batches 1.10.37 and 1.10.38). No code changes (`dist\` and `VERSIONS.json` identical). `deploy\lance_presence.sh` is not touched by this batch: Klaatou changed it himself.
- **Checks**: `verif_trad.py` on the three pairs touched (manual, procedures, histories); `dist_a_jour`.
- **Still to update** (rule 16): nothing known; `REPRISE.md` (rule 23).

### 15/11/2026: server: silent walker (no position for `--idle-walk` minutes) neither counted nor shown (batch 1.10.37)

- **Observation** (Klaatou, 14/11/2026): a visitor stayed "present" walking on the demo without moving or answering. His page, open on another machine, was in the background: the browser freezes the animation loop, from which the page sends its positions (`src/core.js`, at most one per second), but the connection stays; the server had no timeout on the last received position (`peer.last` only served the 40 ms rate).
- **Done** (`src/presence_server.py`): option **`--idle-walk MIN`** (minutes, default **3**, estimate; `0` = never). A loop (`idle_loop`, step of 20 s at most) makes a walker **silent** when no position arrived within that delay (counted from the last position or the start of the walk): the others receive `leave`, the walker leaves `walkers()` (list sent to newcomers, counts of the `rooms` request and of the map, map nicknames), the walking time of the visits log is suspended, log line "silent (no position for N min)". At the next position: `join` with the position, counted again, log line "back (position received)". The walker **keeps the slot** (`--max-per-room`, creator maximum: `walkers(room, True)`) while connected. A silent walker switching to the global view or disconnecting causes no second `leave`. Console: `liste` shows "silent" as the role. Startup line "walker silent after N min without a position" or "never".
- **Texts** (`src/i18n`, fr and en): `py.presence.help.idle_walk`, `py.presence.idle_since`, `py.presence.idle_back`, `py.presence.idle_on`, `py.presence.idle_off`, `py.presence.role.idle`. No page change.
- **Checks**: new `tests/promeneur_muet.py` (`--idle-walk 0.05`: `leave` received, absent from a newcomer's `welcome`, `rooms` counts only the active one, slot kept with `--max-per-room 2`, `join` with the position on return, a single `leave` on disconnect, log lines, `--idle-walk 0` never silent); on the 1.10.36 code (`SANS_IDLE=1`): 3 checks fail. Also pass: `i18n`, `dist_a_jour`, `smoke`, `presence_noms`, `radio_titre`, `v51_vides`, `v52_http`, `http_proxy`, `correctifs_v52`, `python_recent`, `samples`. Per-file numbers after the build: only `presence_server.py` takes 1.10.37; `docs/REFERENCE_OPTIONS.md` regenerated (`--idle-walk`).
- **To do on the VM**: `scp` of `dist\presence_server.py`, restart (`systemctl restart web3d-presence`); the 3 min default applies without changing `lance_presence.sh`.
- **Not tried**: a real background tab (the test cuts the positions); Windows; the full suite.
- **Still to update** (rule 16): manual § 10 (`--idle-walk`, "silent" / "back" lines, "silent" role of `liste`), `PROCEDURES.md` § 11; histories; `REPRISE.md` (rule 23).

### 14/11/2026: documents for batches 1.10.30 to 1.10.35 (radio zones, titles, launcher); texts "stream refused or unreadable" and "empty title in the stream" (batch 1.10.36)

- **Manual** (`MANUEL.md`, `MANUAL.md`): new § 5.19 (`cast` zone: place, play, title, why a radio does not play: mixed content, 403 by `Referer`, SHOUTcast v1; rights; tried / not tried), § 7.66 ("Radio" line of the State block, Sounds and Zone radio boxes without presence), § 10.25 (`--radios`, `--radios-every`, `radio` protocol, reading in the stream, log lines, `curl` line to know whether a radio sends its titles); appendix § 13: row for batches 1.10.30 to 1.10.36.
- **`REFERENCE_JSON.md`**: six kinds of zones, `type` `cast`, `radius` up to 200 for a radio, `target` = stream address, default cone of radios, `dance-floor` sample, `presence_radios.json` file (table 11.1 and § 11.10). **`PROCEDURES.md`** § 11: `--radios presence_radios.json` in the options and in `lance_presence.sh`. **`PROCEDURES_SIMPLES.md`** / `SIMPLE_PROCEDURES.md`: new § 14 "Put a radio in a region". **`HISTORIQUE.md`** / `HISTORY.md`: batches 1.10.30 to 1.10.36. **`VUE_ENSEMBLE.md`** / `OVERVIEW.md`, **`README.fr.md`** / `README.md`, **`INDEX.md`** (fr and en): the radio in the feature list and the index. **`docs/samples/README`**: zones row; `dance-floor` sample → `https://ADRESSE/flux` (rule 18: no real address any more).
- **Code** (texts only): the "Radio" line says "stream **refused or** unreadable" (the browser does not tell a 403 from an unknown format); server log: "no title: empty title in the stream (the radio does not write its titles in it)" instead of an empty cause (`py.presence.radio.empty`).
- **Checked**: `verif_trad.py` on the nine pairs touched (0 errors; `README.fr.md` / `README.md` keeps its 3 errors already present on `main`, `docs/fr/…` links without counterpart); tests `i18n`, `samples`, `zone_cast`, `radio_titre`, `dist_a_jour`, `smoke`, `readme_liens`, `lien_image`, `build_reference`. Per-file numbers after the build: `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` and `presence_server.py` take 1.10.36.
- **Klaatou's finding** (14/11/2026): with a radio that writes its titles in the stream and its address in `presence_radios.json`, the line does give "♪ Radio: NAME — Artist – Title" in the demo (Edge, Windows).
- **Not tried**: the full suite. **Remaining**: the demo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` change), `presence_server.py` on the VM (log texts only); `REPRISE.md` (rule 23).

### 14/11/2026: server: `KeyError` on two simultaneous disconnections; radio title log; cone by default on a radio zone (batch 1.10.35)

- **`KeyError: 'SALON'`** (Klaatou's finding when stopping the server with Ctrl+C, "connection handler failed" trace): `handler`, `finally` block: between `ROOMS[room].pop(peer.id)` and `if not ROOMS[room]`, the `await broadcast(...)` lets another visitor's `finally` run, which empties and **deletes** the room; on return, `ROOMS[room]` no longer exists. Present since empty rooms are deleted; no consequence for visitors (it only happens on simultaneous disconnections). Fix: `ROOMS.get(room)` and `ROOMS.pop(room, None)`.
- **Title log** (`presence_server.py`): "radio" lines: "title asked for URL" or "address not in --radios, no title: URL" at each request of a page; "title “…”" at each change, or "no title: CAUSE" (stream without ICY metadata with the `icy-metaint` value, stream cut before the block, block without `StreamTitle`, or the exception with its message). `radio_title_sync` returns `(titre, cause)`.
- **Cone by default** on a radio zone (`core.js` `cleanZone` and `coneFor`, `gen_tpl.py`): a radio without a marker was seen by nobody (Klaatou's finding); `cone: false` removes it; the viewer offers the choice (auto / always / never) on the zone's card.
- **Check**: `tests/radio_titre.py`: log lines (request, two titles, not listed) and six simultaneous disconnections (on the 1.10.34 code: `KeyError: 'r2'` three times; with the fix: nothing); `tests/zone_cast.py`: cone of both radio zones, no cone for the click url zone; also pass `i18n`, `zones_url_cone`, `samples`, `dist_a_jour`. Per-file numbers after the build: `index.html`, `glb-viewer.html`, `glb2html.py` and `presence_server.py` take 1.10.35 (`carte.html` does not change).
- **To do on the VM**: `scp` of `dist\presence_server.py`, restart (`systemctl restart web3d-presence`); then, entering the demo's zone, read the "radio" lines of the console.
- **Not tried**: a real stream from the server; Windows, Edge; the full suite.
- **Still to update** (rule 16): as batches 1.10.32 and 1.10.34 (manual § 5: default cone of a radio zone; § 10: "radio" log lines); the demo; `REPRISE.md` (rule 23).

### 14/11/2026: radio zones: the track title, read in the stream by the presence server (batch 1.10.34)

- **Done, server** (`src/presence_server.py`): option **`--radios FILE`** (JSON list of the allowed stream addresses; reread when the file changes; missing or unreadable: no title) and `--radios-every N` (seconds between two readings, 30 by default, 5 at least). The server **never queries any other address** than those of the file (a page cannot make it read anything). The title is read **in the stream** (`radio_title_sync`: `Icy-MetaData: 1` header, `icy-metaint` bytes skipped, `StreamTitle='…';` block, then close: ~16 KB per reading, 1 MB of `icy-metaint` at most): Icecast and SHOUTcast, no status address needed. One reading per stream every N s **while a visitor listens to it** (all rooms together), stop otherwise. Messages: the page sends `{t:"radio", url}` (empty url on leaving; one request per second at most), the server answers `{t:"radio", url, title}` at once then at every change; address not in the list: answer without `title`. Start-up line "radio titles for N address(es)" or "no radio titles". Example `docs/samples/presence_radios.sample.json` (samples README, French and English).
- **Done, page** (`src/core.js`: `radioAsk(url)`, `onRadio`, `radio` message, asked again on reconnection; `src/template.html`: `RADIO.title`): the line becomes "♪ Radio: NAME — Artist – Title" while the stream plays; without a server, without `--radios`, address not in the list or stream without metadata: NAME only.
- **Texts** (`src/i18n`, fr and en): `py.presence.help.radios`, `py.presence.help.radios_every`, `py.presence.radios_on`, `py.presence.radios_off`, `py.presence.radios.missing`, `py.presence.radios.bad`.
- **Check**: new `tests/radio_titre.py` (local fake Icecast server that interleaves the metadata only with `Icy-MetaData: 1`, real presence server with `--radios` and `--radios-every 5`, page with two radio zones): no reading before entering, name then title in the line, reading with the header, title change followed, readings stop outside the zone, address not in the list: stream played without title, no JavaScript error; `tests/samples.py`: 14 samples. Also pass: `zone_cast`, `i18n`, `samples`, `dist_a_jour`, `v36`, `correctifs_v52`, `v51_vides`, `v52_http`, `http_proxy`, `python_recent`, `aide_sans_pause`. Per-file numbers after the build: `index.html`, `glb-viewer.html`, `glb2html.py` and **`presence_server.py`** take 1.10.34 (`carte.html` does not change); `docs/REFERENCE_OPTIONS.md` is remade by `build.py` (two more options: to commit with the batch).
- **To do on the VM**: `scp` of `dist\presence_server.py`, a `presence_radios.json` next to it with the demo's stream addresses, `--radios presence_radios.json` in `lance_presence.sh`, restart of the `tmux` session.
- **Not tried**: a real Icecast or SHOUTcast stream from the server (not reachable from here); a SHOUTcast v1 server (`ICY 200 OK` answer: `urllib` refuses it, the title stays empty, the stream still plays); Windows, Edge; the full suite.
- **Still to update** (rule 16): manual (§ 10: `--radios`, `--radios-every`, the `radio` protocol; § 5 and § 7 with batch 1.10.32), `PROCEDURES.md` § 11 (`lance_presence.sh` line), `REFERENCE_JSON.md` (`presence_radios.json`), histories; the demo (`index.html`, `glb-viewer.html`, `glb2html.py` change); `REPRISE.md` (rule 23).

### 14/11/2026: radio zone: the cause of an unreadable stream in the "Radio" line, retry on coming back into the zone (batch 1.10.33)

- **Finding** (Klaatou): the same radio zone plays on a page served locally and says "stream unreadable" on the demo (GitHub Pages), while the stream opens in a tab. The page dropped the cause of the `<audio>` `error` event; a failed zone stayed blocked until the page was reloaded.
- **Done** (`src/template.html`, `RADIO`): the line "♪ Radio: NAME: stream unreadable (CAUSE)" and the message give the code (`MEDIA_ERR_ABORTED`, `MEDIA_ERR_NETWORK`, `MEDIA_ERR_DECODE`, `MEDIA_ERR_SRC_NOT_SUPPORTED`) and the browser's message; the diagnostic includes the line. `https` page with an `http:` stream: the page says so (`page.radio.mixed`) instead of letting the browser refuse silently. A zone's cause is forgotten when leaving its range: the stream is tried again on return. Viewer: "Try the stream" also gives the code and the message.
- **Check**: `tests/zone_cast.py`: the line contains `MEDIA_ERR_`, leaving the failed zone, return: a new request to the server (request count); `i18n`, `dist_a_jour`. Per-file numbers after the build: `index.html`, `carte.html`, `glb-viewer.html` and `glb2html.py` take 1.10.33, the others keep theirs.
- **Not tried**: the demo case itself (not reachable from here: the line will tell the cause); mixed content (no `https` page in the sandbox); Windows, Edge.
- **Still to update** (rule 16): as batch 1.10.32; the demo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` change); `REPRISE.md` (rule 23).

### 14/11/2026: radio zones: an Icecast / SHOUTcast stream plays while walking within range (batch 1.10.32)

- **Done**: new zone type **`cast`** (`src/core.js`, `src/gen_tpl.py`, `ZONE_TYPES`): `target` = stream address (`https://` preferably: an `https` page refuses an `http` stream), `radius` = range (0.5 to **200 m**; the other types stay at 50), ring on the ground; no click, no "E" prompt, no link to an element, no cone. While walking, `zoneTick` keeps the nearest radio zone within range (in x and z; from 4 m below the zone to 8 m above) and its gain `1 - distance / range` (0.05 at least), and calls `onCast(zone, gain)` at every change; `null` out of range, in global view and when the zones are reloaded.
- **Page** (`src/template.html`, `RADIO`): a single `<audio>` (`preload="none"`), created when first needed; volume = gain x the **Sounds** volume of Settings; out of range or in global view the stream is **stopped** (`src` removed: no longer downloaded); as the browser only allows sound after an action by the visitor, the line says "click or press a key to hear it" and the stream starts at the first action. New **"♪ Radio: NAME"** line in the state block (connecting…, sound off in Settings, stream unreadable; the diagnostic includes it); an unreadable stream (format, network, 404) is reported once (line and message) and the zone is not tried again until the page is reloaded. Settings: the **"Sounds"** box and the volume now exist **without a presence server** (the mention, message, arrival and departure boxes stay tied to the server); new **"Zone radio"** box (checked, remembered: `radio` in `glb2html_visitor`).
- **Viewer** (`src/viewer_tpl.html`): "Radio" type in the list, "Stream address" field, **"Try the stream (5 s)"** button (`castTry`), "Range" field; the radio **does not play** while walking in the viewer (decision: the test only). Example: `dance-floor` zone in `docs/samples/region.zones.sample.json` (SomaFM stream, Creative Commons).
- **Texts** (`src/i18n`, fr and en): `core.kind.cast`, `page.opt.sound.radio`, `page.radio.*`, `viewer.kind.cast`, `viewer.zone.t.cast`, `viewer.zf.cast*`, `viewer.zf.r.cast`.
- **Check**: new `tests/zone_cast.py` (WAV stream served locally: the sandbox Chromium has no MP3 decoder): ranges, type kept, Settings boxes without presence, nothing in global view nor out of range, "click or press a key" line before the first action, start after a key, volume 0.45 at the centre and nearly nil at the edge, stop on leaving, second zone, box unchecked / rechecked, volume at 100, unreadable stream, back to global view, no JavaScript error; `tests/samples.py`: 9 sample zones. Also pass: `i18n`, `samples`, `dist_a_jour`, `smoke`, `zones_url_cone`, `zones_numeros`, `v36` (sounds), `chat_bip`, `image_zone`, `v34`, `version_page`, `marque`. Per-file numbers after the build: `index.html`, `carte.html`, `glb-viewer.html` and `glb2html.py` take 1.10.32, the others keep theirs.
- **Tried by Klaatou** (14/11/2026, outside the page): an Icecast stream (SomaFM, `audio/mpeg`, HTTP 206) played in Edge on Windows by an `<audio>` tag; the server's `/7.html` status gives the track title.
- **Not tried**: Windows, Edge, Firefox, Safari; a real Icecast or SHOUTcast stream in the page (not reachable from the sandbox); a SHOUTcast v1 server (`ICY 200 OK` answer, which browsers sometimes refuse); the track title (next batch: through the presence server); the full suite.
- **Still to update** (rule 16): manual (§ 5: the radio zone; § 7: the "Radio" line of the state block and the Sounds / Zone radio boxes of Settings without presence; appendix § 13), `REFERENCE_JSON.md` (type `cast`, range 200), `docs/samples/README.md` and `README.fr.md` (line of `region.zones.sample.json`), procedures, histories, in French and in English; the demo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` change); `REPRISE.md` (rule 23).

### 14/11/2026: launcher without a Folder button for a single file; `websockets` 16 tests (batch 1.10.31)

- **Launcher** (`tools/web3d_gui.py`): `--water-from` (metavar `OAR`), `--terrain-only` and `--tex-only` (metavar `GLB`) always name **one** file: `fichier_seul` removes their Folder button (outputs, `convoar` and the other path fields keep File and Folder). `tests/gui.py`: one more check; opposite direction (`fichier_seul` always false): one failure.
- **`websockets` 16 tests** (Klaatou's finding, `websockets` 16.0, suite run): `v51_vides` and `v52_http` failed ("nothing to filter"), `http_proxy` skipped its checks. **Cause**: these three tests took `websockets` 16 for a version that no longer writes the trace of empty connections and HTTP requests; measured: **16.0 still writes it** (like 14 and 15), **17.4 no longer does**. The server is unchanged (it filters that trace, `aucune trace` already passed); the tests now take 14 to 16 as the old versions (`correctifs_v52`: message). Same failure on the `main` before 1.10.28 with 16.0: unrelated to batch 1.10.28. **Consequence**: `http_proxy` (last address of the header, batch 1.10.28) had never run with 16.0; it now runs and passes.
- **Documents**: manual sections 10.16, 10.18 and 10.24 (French and English): "14 to 16" instead of "14 and 15".
- **Check**: with `websockets` 16.0 then 17.4: `v51_vides`, `v52_http`, `http_proxy` pass; with 16.0: `correctifs_v52` passes; `gui`, `dist_a_jour`.
- **Not tried**: the window part of `tests/gui.py` (no tkinter in the sandbox); Windows; `websockets` 14 or 15 (`WS_OLD`); `presence_server.py` does not change (no `scp` to the VM).

### 14/11/2026: launcher: Browse buttons for the `OAR` and `GLB` parameters (batch 1.10.30)

- **Cause**: `web3d_gui.py` (`champs_depuis` for the field kind, and the row creation for the buttons) recognised a file only by a word of the metavar (`FILE`, `FOLDER`, `DIR`), `.html` / `.json` or two name lists. `--water-from` (metavar `OAR`), `--terrain-only` and `--tex-only` (metavar `GLB`) were not among them: text field without buttons. Two places decided separately, with the same criterion copied.
- **Done**: `metavar_chemin` (exact metavars `OAR`, `GLB`, `IAR` besides the words) and `a_boutons_fichier`, used in both places. `--lib-url` (metavar `PATH`, also accepts a web address) stays a text field.
- **Check**: `tests/gui.py`: three fields added to the expected fields and three checks (buttons on the three fields, `--lib-url`, `--title` and `--exclude` without buttons, no flag or number with buttons); opposite direction (`MV_CHEMIN` emptied): two failures; `dist_a_jour`.
- **Not tried**: the window part of `tests/gui.py` (no tkinter in the sandbox) and Windows.
- **Remains to update** (rule 16): nothing (manual section 3.9 describes the buttons in general); `REPRISE.md` (rule 23).

### 14/11/2026: documents for batch 1.10.28 (batch 1.10.29)

- **Done**: manual (French and English): section 10.19 (nickname registry bounded by `--max-names`, at most one nickname change every 2 s), section 10.24 (last address of the relay header with `--proxy-header`), additions row of section 13 (batches 1.10.18 to 1.10.29); `PROCEDURES.md` (Funnel, French and English: last address of the header); histories (batches 1.10.28 and 1.10.29). No code changes (`dist\` and `VERSIONS.json` identical).
- **Check**: `verif_trad.py` without error on the three touched pairs (manual, procedures, histories); `dist_a_jour`.
- **Remains to update** (rule 16): `REPRISE.md` (rule 23).

### 14/11/2026: presence server: bounded nickname registry, last address of the proxy header (batch 1.10.28)

- **`presence_server.py`** (`src/presence_server.py`, `Registry`, `Peer`, `remote_ip`, `empty_conn_ip`): (a) a script could register nicknames without end (any 16-character `uid` is "persistent", the `name` message had no minimum delay, and every new nickname rewrote `presence_identities.json`): new option **`--max-names N`** (default 10000; beyond, a newcomer keeps a suffixed, non-reserved name) and at most one nickname change every 2 s per connection; (b) with **`--proxy-header`**, the address kept is now the **last** one of the header (the only one written by the trusted relay: nginx, Caddy and Cloudflare append the client address to a header the client may have sent itself; `tailscale serve` overwrites it, so the demo VM was not affected). Before, a client could appear under any address in the log and bypass the per-address limit and the address bans.
- Tests: `tests/http_proxy.py` (last address), new `tests/presence_noms.py` (3 checks: nickname change rate, registry cap with `--max-names 3`, last address of the header on a WebSocket connection; all 3 fail on the original `main`, run with `SANS_MAXNAMES=1` since `--max-names` does not exist there).
- Texts: `py.presence.help.max_names` (fr, en). Remains to update: manual (section 10, `--max-names`, proxy header), `PROCEDURES.md` section 11 (nothing changes for the VM).

### 14/11/2026: documents for batches 1.10.18 to 1.10.26 (batch 1.10.27)

- **Done**: manual (French and English): command lines of § 3.1 and options of § 3.2 (`--tex-size`, `--tex-quality`, `--tex-only`, `--nopause` and `--output` completed), new § 3.12 (lightening the textures and reading their sizes) and new § 3.13 (the OAR's water level places the sea of the pages), § 9.19 (sea in tiles mode checked, slider start), `--update --water-from` line of the commands table, tiles index example (`waterHeight`) and default sea in tiles mode, appendix § 13 (line for batches 1.10.18 to 1.10.27); `REFERENCE_JSON.md` (`seaM`, `waterHeight`); `PROCEDURES.md` (useful keys); simple procedures § 12 (fix the sea of an already published region) and § 13 (lighten the textures); index (two lines); `CONVERTIR_OARS.md` and `CONVERT_OARS.md` (the sea); histories (batches 1.10.18 to 1.10.27).
- **Checks**: `verif_trad.py` without error on the seven pairs touched (manual, `REFERENCE_JSON.md`, `PROCEDURES.md`, simple procedures, index, `oars2site.py` manual, histories); a first version of the history had an error (a document name as inline code in French only), fixed. `apropos_liens` and `readme_liens` pass; `doc_options` fails as on `main` (same check: `REFERENCE_OPTIONS.md` is regenerated differently by the sandbox's Python 3.12; Klaatou's build redoes it). No code changes: `dist\` is not touched. The file names, values and results written in the documents come from the tests (fake convoar, hand-made GLBs, Chromium).
- **Not tried**: the PowerShell loop of § 12 of the procedures (marked "not tried" in the text); the "not tried" points of the documented batches (a real OAR, Windows, a real shop region).
- **Still to update** (rule 16): nothing known for batches 1.10.18 to 1.10.26; `REPRISE.md` (rule 23).

### 14/11/2026: automatic sea: the OAR's water level becomes the sea height of the pages (batch 1.10.26)

- **Finding** (Klaatou, about a region of an OAR shop whose sea cut through the buildings): a page's sea had no link with the region. `oar2glb.py` read the OAR's `WaterHeight` (20 by default) but only used it to colour the terrain; pages received a constant (`seaY` -50 for a single GLB, 20 in tiles mode), in the frame recentred by the viewer, whose shift depends on each region. The Settings "Sea height" slider is in the region's frame but belongs to each visitor; the config only had `seaY`, in the other frame: two frames for the same sea.
- **Done**: `oar2glb.py` writes into the GLB's `asset.extras` `waterHeight` (read from the OAR's `settings/*.xml`, otherwise 20) and `waterSource` (`oar` or `default`), prints "[water] region water level: N m (read in ...)" and, without `WaterHeight`, a warning. `glb2tiles.py` carries `waterHeight` into the tiles index. `glb2html.py`: new config key `seaM` (metres, region frame, -50 to 250, like the slider); without an explicit `--sea-y` or `--sea-m`, it is the water level of the GLB (or of the tiles index, where the old fixed 20 is now only a fallback); new options `--sea-m M` and `--water-from OAR` (reads an OAR's `WaterHeight`: to fix an already converted region with `--update`, without converting again); `--update` keeps `seaM`; `--update --sea-y` removes it (the sea goes back to the page's frame); the help of `--sea-y` says it is in the page's frame. The page (`template.html`): the Settings slider starts from `seaM` when the config has one; the visitor's choice replaces it; "Original values" goes back to it. Pages without `seaM` (all the old ones) do not change. Two texts for `oar2glb.py`, seven for `glb2html.py`, in French and English.
- **Not touched**: `glb-viewer.html` (its "sea" row stays `seaY`, the page's frame), `--sea-y` and `seaY` keep their meaning.
- **Checks**: new `tests/mer_auto.py` (34 checks, Chromium: water level written by `oar2glb.py` with and without `WaterHeight`, kept by `--tex-only`; carried by the tiles index; automatic `seaM`, absent with `--sea-y`, replaced by `--sea-m`; sea at `seaM` + the model's shift; starting slider, visitor's choice, "Original values"; old page unchanged; `--update --water-from`, `--sea-m`, `--sea-y`, and `seaM` kept by another `--update`; OAR without `WaterHeight` and a file that is not an OAR refused; tiles mode without shift; help in French and English). Opposite direction: eight defects introduced on purpose (the page ignores `seaM`, automatic sea disabled, explicit `--sea-y` without effect on the automatic one, `--update --sea-y` not removing `seaM`, tiles index without water level, `oar2glb.py` not writing it, tiles without water level, `--water-from` outside `--update`): the test fails each time; code restored. Also pass, after `build.py`: `mer_hauteur`, `modulaire`, `v32`, `v34`, `v35`, `samples`, `oar2glb`, `glb2tiles`, `pbr_oar`, `tex_size`, `tex_tableau`, `tex_seul`, `oars2site`, `tools_lang`, `textes_outils`, `i18n`, `marque`, `python_recent`, `gui`, `dist_a_jour`, `smoke`.
- **Not tried**: the shop's region itself (its config was not readable from here: the diagnosis comes from the code and from the `seaY: 20` it contains); a real OAR; Windows and Edge; `glb-viewer.html` does not use the automatic level yet; when the OAR has no `WaterHeight`, the sea stays at 20 with a warning (no estimate from the terrain); GLBs already made have no water level: `--update --water-from` fixes them.
- **Still to update** (rule 16): the manual (§ "Sea height (1.9.15)": `seaM`, `--sea-m`, `--water-from`, automatic sea; § `oar2glb.py`: the "[water]" line), `REFERENCE_JSON.md` (`seaM`), the tiles format (`waterHeight`), histories and procedures; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 14/11/2026: `oars2site.py` copies `carte.html` and leaves no half-made folder (batch 1.10.25)

- **Finding** (Klaatou, comparing the produced site to his diagram): the produced site had no `carte.html` (the world map page), although `regions.json` was kept up to date; and, while looking, a `glb2html.py` failure left an empty region folder in the site.
- **Done**: at the start, `oars2site.py` copies `carte.html` (the one in the tools folder, `dist\`) to the root of the site if it is not there; a map already there is never overwritten; if the tools folder has no `carte.html`, a warning is shown and the conversion goes on; `--dry-run` announces the copy without writing anything. A new region whose `glb2html.py` fails no longer leaves a folder in the site. Removing the other mode (an old single GLB or old tiles) now happens after `glb2html.py` succeeds instead of before: a region already there whose conversion fails stays as it was (before, its GLB was deleted beforehand). Three more texts in French and English; the French and English manual completed.
- **Checks**: `tests/oars2site.py` extended (46 checks, 7 more: map copied, never overwritten, copied again if deleted, announced by `--dry-run`, tools without `carte.html`, failure on a new region with no folder left, failure on a region already there losing nothing). Opposite direction: map never copied, always overwritten, folder not cleaned after a failure, GLB deleted before success, removal of the other mode removed: one check fails each time; code restored. A first version of the failure check distinguished nothing (the refused option fails before any folder is created): it now causes the failure with a missing `three.js` (`--vendor` pointing to an empty folder) for a new region. Also pass: `tools_lang`, `textes_outils`, `i18n`, `marque`, `python_recent`, `gui`, `dist_a_jour`, `smoke`; `verif_trad.py` without error on the manual.
- **Not tried**: as for batch 1.10.24 (a real OAR with the real convoar; Windows; macOS; a large region through the tiles path; time and memory on real OARs; graphical launcher).
- **Still to update** (rule 16): the manual (§ 3.1, § 3.2, § 3.10: `--tex-size`, `--tex-quality`, `--tex-only`, `glb-stats.py`), histories and procedures for batches 1.10.19 to 1.10.25; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 13/11/2026: new tool `oars2site.py`: a folder of OARs becomes a web site (batch 1.10.24)

- **Need** (Klaatou): an OAR shop would like to show its regions in the browser; for each OAR, `oar2glb.py`, `glb2tiles.py`, `glb2html.py` and the world map must be chained. The script, first written outside the repository, enters the repository with its manual.
- **Done**: new `tools/oars2site.py`, built into `dist\` with its own version number and mark like the other tools, messages and help in French and English in `src/i18n` (`--lang`). For each `.oar` or `.tgz` of a folder, one region after the other: `oar2glb.py`, `glb2tiles.py` (which decides by itself about tiles; `--split never` or `always` to force), `glb2html.py --shared-shell`, then `--scan-sites`. A region that is already done is skipped; a failure is noted without blocking the others; exit code 1 if a region failed; logs, work files and `conversion_report.json` outside the site. Options: `--only`, `--thumbs`, `--force`, `--reuse-glb`, `--keep-work`, `--work`, `--timeout-min`, `--vendor`, `--tools`, `--oar2glb-arg`, `--html-arg`, `--dry-run`; `--tex-size`, `--tex-quality` and `--pbr-size` are passed to `oar2glb.py`, whose version is checked (1.10.20 and 1.10.21); an old GLB or old tiles are removed from the site when the mode changes. The tools it runs speak the script's language. New documents `docs/fr/CONVERTIR_OARS.md` and `docs/en/CONVERT_OARS.md` (manual, with the warning: the published GLB can be downloaded); lines added in `README.md`, `README.fr.md`, `VUE_ENSEMBLE.md`, `OVERVIEW.md`, § 2 of the manual (French and English) and both indexes; `build.py`, `gen_reference.py` (`REFERENCE_OPTIONS.md`) and four tests (`marque`, `python_recent`, `textes_outils`, `tools_lang`) know the new tool.
- **Defect found by the test**: in `dist\`, the translation block is inlined as is and `_I18N` no longer exists; the script's language is therefore read by `langue_courante()`, valid from the sources and from `dist\`.
- **Checks**: new `tests/oars2site.py` (39 checks, on `dist\`, with a fake convoar: list without writing anything; four OARs including a name with a space, one that fails and one whose GLB already exists beside it; complete site; regions already done skipped; tiles then back to a single GLB without old files; thumbnails; `--tex-size` and `--tex-quality`; `--keep-work`; `--reuse-glb`; version check of `oar2glb.py`; time limit exceeded; languages; errors; `--version`; help). Opposite direction: six defects introduced on purpose (cleanup of old files, language not passed on, done regions not skipped, work folder kept, version check, exit code): the test fails each time; code restored. `verif_trad.py`: manual, indexes and overview without error; the README pair already had path errors specific to each language, the new line adds one of the same kind. Also pass: `tools_lang`, `textes_outils`, `i18n`, `marque`, `python_recent`, `gui`, `dist_a_jour`, `readme_liens`, `apropos_liens`, `smoke`, `tex_size`, `tex_tableau`, `tex_seul`, `oar2glb`, `pbr_oar`, `sortie_cp1252`, `aide_sans_pause`, `terrain`, `glb2tiles`.
- **Not tried**: a real OAR with the real convoar; Windows; macOS; a large region through the tiles path; time and memory on real OARs (a single measurement, by Klaatou under Windows: a 1.45 GB OAR in about 2 min 12 s with `--pbr-size 256`, memory rose to 61 GB, cause not established); the graphical launcher does not know the tool yet.
- **Still to update** (rule 16): the manual (§ 3.1, § 3.2, § 3.10: `--tex-size`, `--tex-quality`, `--tex-only`, `glb-stats.py`), histories and procedures for batches 1.10.19 to 1.10.24; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 13/11/2026: `oar2glb.py --tex-only GLB`: lighten the textures of an existing GLB (batch 1.10.23)

- **Need** (Klaatou): to try several values of `--tex-size` and `--tex-quality` without redoing the OAR conversion (long on a large region), on an already built GLB.
- **Done**: option `--tex-only GLB` (like `--terrain-only`, but without an OAR: the parser no longer requires it, a clear message asks for it outside `--tex-only`): applies `--tex-size` and/or `--tex-quality` to the GLB's ordinary textures and writes a new GLB, `NOM-tex512.glb`, `NOM-q60.glb` or `NOM-tex512-q60.glb` beside the original, or the file given by `--output`; the original is never modified (an output identical to the original is refused). Each image is read then processed by the same function as during a conversion: same bytes as with the option given directly to the conversion (tested). The images of PBR materials (`pbr-…`) and those that are not in the file are not touched. The JSON and the geometry are kept; the binary data is copied in 8 MB pieces without loading the whole GLB; the modified images go through a buffer (in memory up to 256 MB, then on disk); offsets stay aligned on 4 bytes; the `EXT_meshopt_compression` zones of buffer 0 are copied and re-pointed. No file is written if nothing changes. Prints the original size table (batch 1.10.22), then "N of M changed: A MB -> B MB; GLB: X MB -> Y MB (duration)". No final pause (like `--terrain-only`). Help and example in French and English.
- **Effect to know**: the OAR became an optional argument for the parser; the graphical launcher therefore no longer marks it as required (a clear message is shown if it is forgotten).
- **Checks**: new `tests/tex_seul.py` (48 checks: size, quality, both; same image bytes as the direct conversion; JSON unchanged apart from offsets and MIME types; geometry copied identically; original intact; valid GLB; `--output` and refusal; hand-made GLB with a PBR image, an image outside the file, two images on one view, a 61-byte view and meshopt zones; nothing to change; reading in 777-byte pieces; invalid or truncated files; Pillow missing; help). Opposite direction: geometry shifted (failure), PBR images not excluded (2 checks fail), MIME type not updated (4), alignment removed (failure), meshopt zones ignored (1); code restored. Also pass, after `build.py`: `tex_tableau`, `tex_size`, `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`, `textes_outils`, `python_recent`, `gui`.
- **Not tried**: a real OAR with the real convoar; Windows; time and memory on a real GLB of several hundred MB or GB with thousands of images (not measured; the tool prints the duration); the graphical launcher on screen; GLBs really compressed with Draco or meshopt (only hand-made GLBs were used).
- **Still to update** (rule 16): the manual (§ 3.1, § 3.2, § 3.10; `--tex-only`), histories, procedures; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 13/11/2026: texture size table, in `oar2glb.py` and `glb-stats.py` (batch 1.10.22)

- **Need** (Klaatou): to choose the value of `--tex-size` without trial and error and without knowing the original size of the textures; no tool gave their size in pixels (`glb-stats.py` only gave their weight).
- **Done**: at the end of each conversion, `oar2glb.py` prints the number and weight of the ordinary textures by longest-side range (up to 256 px, 257 to 512, 513 to 1024, 1025 to 2048, over 2048; unread sizes apart), with the largest side and the total weight. These are the original sizes, before any reduction by `--tex-size` or `--tex-quality`; the reduction report ("N of M reduced") follows. `glb-stats.py` gives the same table for an existing GLB, with the images of PBR materials (`pbr-…`) apart (`--tex-size` does not touch them). Sizes are read from the image headers (PNG, JPEG, GIF, BMP), without decoding them and without Pillow; this reading code is duplicated in both tools (keep it identical; a test compares their results). `glb-stats.py` therefore now reads the start of each image: its description (file header, help in French and English) no longer says "only the JSON header".
- **Checks**: new `tests/tex_tableau.py` (27 checks: PNG, JPEG including progressive and with large segments before the size, GIF, BMP; unknown or truncated bytes; range limits; a hand-made GLB with ordinary images, an image outside the GLB and an image of a PBR material; full conversion with a fake convoar, with and without `--tex-size`, and without Pillow; `glb-stats.py` help). Opposite direction: the `oar2glb.py` table emptied (4 checks fail), lower limit shifted (1), JPEG segment reading broken (failure), PBR images not separated (3); code restored. `tests/tex_size.py`: one check adapted (the table now prints a "textures" line at every conversion). Also pass, after `build.py`: `tex_size`, `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`, `textes_outils`, `python_recent`, `glb2tiles`, `terrain`, `gui`.
- **Not tried**: a real OAR with the real convoar; Windows; how long reading the image headers takes on a GLB of several GB with thousands of images (not measured); images of a GLB that are not in the file (address or `data:`): their size is shown as "not read".
- **Still to update** (rule 16): the manual (§ 3.1, § 3.2, § 3.10; `glb-stats.py`), histories, procedures; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 13/11/2026: `oar2glb.py`: independent `--tex-size` and `--tex-quality`, help rewritten (batch 1.10.21)

- **Finding** (Klaatou): the help of `--tex-size` gave neither the possible values of N nor the consequence on quality; and `--tex-quality` only acted on textures reduced by `--tex-size`, without saying so: alone, it did nothing. Yet compressing without changing the dimensions is a separate setting.
- **Done**: the two options are independent. `--tex-size N` changes the number of pixels (0 = nothing, otherwise 16 to 8192). `--tex-quality Q` (1 to 95) compresses as JPEG without changing the dimensions. Alone, `--tex-quality` recompresses every opaque texture; a texture whose compressed version is not lighter keeps its original bytes. With both: textures that are too large are reduced then compressed at the requested quality, the other opaque textures are recompressed. A transparent texture stays PNG: reduced if it is too large, never recompressed. With `--tex-size` alone, the quality is 85, as in batch 1.10.20.
- **Behaviour change from 1.10.20**: `--tex-quality` alone had no effect, it now recompresses; with both options, opaque textures smaller than N are now recompressed (before, only reduced textures were).
- **Help**: rewritten in French and English (values of N with examples, range of the quality, effect on weight and look, transparent textures, PBR textures); the report has one message per case (size alone, quality alone, both); the Pillow error message names both options.
- **Checks**: `tests/tex_size.py` adapted and extended (51 checks: size alone, quality alone, both; the original kept when recompression does not lighten; transparent texture never recompressed; packing and full conversion; refused values; Pillow missing; the help gives 0, 16 to 8192 and 1 to 95). Opposite direction: quality alone made a no-op (10 checks fail), the keep-the-original guard removed (1), recompression of transparent textures allowed (5); code restored. Also pass: `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`.
- **Not tried**: a real OAR with the real convoar; Windows; the weight saved by quality alone on real textures (not measured); the look in the page; time and memory with thousands of textures.
- **Still to update** (rule 16): the manual (§ 3.1, § 3.2, § 3.10, appendix § 13), histories, procedures; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 13/11/2026: `oar2glb.py --tex-size`: reduce the GLB's ordinary textures (batch 1.10.20)

- **Need** (an OAR shop that wants to show its regions in the browser): the page downloads the GLB, so anyone who opens the page can save it with its textures; no tool could reduce ordinary textures (`--pbr-size` only touches PBR textures). This does not protect the geometry; it makes the GLB lighter (not measured) and the textures less useful to whoever downloads it.
- **Done**: two options in `oar2glb.py`. `--tex-size N` (default 0: nothing changes): an ordinary texture whose longest side exceeds N pixels is reduced when the GLB is packed, keeping its proportions; JPEG, or PNG if it has transparency (foliage, grilles: they stay cut out); a texture that is already small enough or unreadable keeps its original bytes. `--tex-quality Q` (1 to 95, default 85): JPEG quality. N must be 0 or between 16 and 8192; Pillow is needed (clear message before any conversion if it is missing). The report says how many textures were reduced and the weight before and after. PBR textures are not concerned (`--pbr-size`).
- **Checks**: new `tests/tex_size.py` (30 checks: reduction of a large opaque texture and of a large texture with transparency, palette with transparency, fully opaque RGBA, small texture and unreadable bytes unchanged, packing with and without reduction, full conversion with a minimal OAR and a fake convoar, refused values, Pillow missing). Opposite direction: transparency lost on purpose, then the reduction removed on purpose: 6 checks fail each time, code restored. Also pass: `oar2glb`, `pbr_oar`, `i18n`, `tools_lang`, `aide_sans_pause`, `sortie_cp1252`.
- **Not tried**: a real OAR with the real convoar; Windows; time and memory with thousands of textures (not measured); how the reduced textures look in the page; how the two options appear in the graphical launcher (it reads `oar2glb.py`'s parser).
- **Still to update** (rule 16): the manual (`oar2glb.py` options), procedures, histories; `REFERENCE_OPTIONS.md` is regenerated by `build.py` (to commit with the batch); `REPRISE.md` (rule 23).

### 13/11/2026: test of the viewer's zone editor, Trigger and Cone menus (batch 1.10.19)

- **Finding**: the viewer's zone editor (`glb-viewer.html`) has offered, for a `url` zone, a "Trigger" menu (`trigger`) and a "Marker (cone)" menu (`cone`) since batch 1.10.16; no test ran them ("not tried" in the 1.10.16 entry).
- **Done** (test only: no code changes, `dist\` and `VERSIONS.json` identical): new `tests/editeur_cone.py` (headless Chromium). A zone opened by clicking its title, as with the mouse: "on click" + cone "always" gives `trigger` `click` and `cone` `true`; "when walking into it" + "never" gives `enter` and `cone` `false`; "depending on the trigger" removes the `cone` key; "both" is saved. The viewer shows no cone at all (editor mode, intended since v36: `coneFor` returns false while the editor is active): checked. End to end: the zones the editor outputs, given to `glb2html.py`, give a page with the cone of the "on click + always" and "when walking into it + depending on the trigger" zones, and without the cone of "when walking into it + never" and "on click + depending on the trigger". No JavaScript error.
- **Checks**: the test passes on `main`; opposite direction: the Cone menu broken on purpose in a copy of `dist\glb-viewer.html` (it no longer writes `cone`): 3 checks fail, copy restored. `smoke` and `dist_a_jour` pass. Klaatou also saw the `url` zone with a cone and `hop://` work on his side (demo and local), and `zones_url_cone.py` pass on Windows, in Edge and in Comet.
- **Not tried**: Windows, Edge, Firefox, Safari for `editeur_cone.py` itself (Chromium on Linux only); an https `url` zone triggered by walking into it (the browser may block opening a tab without a click).
- **Still to update**: nothing for this batch; `REPRISE.md` (rule 23): the "`therejs` topic" line of § 6.2 is wrong (fixed on GitHub), to remove at the next handover.

### 13/11/2026: tests `v35` and `v36`: wait for the state instead of a 300 ms pause (batch 1.10.18)

- **Finding**: `tests/v35.py` failed intermittently on "a second click expands them" (about one run in three or four in the sandbox, including on the original `main`; seen once during batch 1.10.16). The page was not at fault.
- **Cause**: with the mouse, the title of a collapsible panel acts only 250 ms after the click, so that a double-click does not collapse it (`template.html:1167`); the test waited a fixed 300 ms and then read the state. On the software-rendered Chromium the page can act later: the test read too early. Measured on the isolated section: when the failure happens, the two clicks are 360 ms apart, the browser counts 1 for each (no double-click, no `dblclick`), and a read 1.5 s later shows both panels expanded. Same defect as batch 1.7.13 (fixed pause instead of waiting for the condition).
- **Done** (tests only: no code changes, `dist\` and `VERSIONS.json` identical): an `attendre` function in `tests/v35.py` and `tests/v36.py` waits for the wanted state (8 s at most; if the condition does not come, the check that follows fails as before) in place of the six 300 ms pauses: three in `v35.py`, three in `v36.py` (same class of defect).
- **Checks**: isolated section of `v35` (up to "a second click expands them") rerun 8 times: 8 passes; before the fix, about 3 failures in 4 runs. Full `v35`: 2 passes, everything passes; full `v36`: 2 passes, everything passes. Opposite direction: with the page's collapse deliberately broken (temporary trial, restored to the state of `main`), `v35` fails on the collapse (three checks), so the test still detects a real defect. `dist_a_jour` passes, build with `--vendor`: `dist\` and `VERSIONS.json` unchanged.
- **Not tried**: Windows, Edge. The same pattern (fixed pause) may exist in other tests; only those carrying the comment "v41: with the mouse, the title collapses 250 ms after the click" were fixed (search in `tests/`).

### 13/11/2026: documents for batch 1.10.16; Sandbox_BMoG demo announced (batch 1.10.17)

- **Asked by Klaatou** (batch 1.10.16 works on his side): bring the documents up to date, with the presentation of the Sandbox_BMoG demo.
- **Done** (documents only: no code changes, `dist\` and `VERSIONS.json` identical, no built file changes number):
  - `MANUEL.md` and `MANUAL.md`: § 5.7.1 (a web link zone also fires when you walk onto it; for a `hop://`: same tab, browser confirmation; a web address opens in a new tab that the browser may block for lack of a click, **not tried**), § 5.8 (trigger: portals and web links), E and T keys and the gestures table, § 7.17 (`cone` key per zone, editor list), the additions-after-1.10.0 table;
  - `PROCEDURES.md` § 13 (set "Trigger" to "both" or "walking into it"); `VUE_ENSEMBLE.md` and `OVERVIEW.md`, `README.fr.md` and `README.md`: the Sandbox_BMoG demo (a region of the BloodMoon Pack OpenSim grid, thanks to Vlad; OpenSim 0.9.3 PBR materials and their new lighting; `hop://` jump circle to the same region in the grid); `HISTORIQUE.md` and `HISTORY.md`: batches 1.10.16 and 1.10.17.
- **Checks**: `verif_trad.py` on the four modified pairs (manual, procedures, history, overview): 0 errors, and the same number of warnings as `main` before the batch; passing: `readme_liens`, `apropos_liens`, `lien_image`, `i18n`, `marque`, `dist_a_jour`; build with `--vendor`: `dist\` and `VERSIONS.json` unchanged; `docs/REFERENCE_OPTIONS.md`, rewritten by the sandbox build, restored to the state of `main`. `git grep` for forbidden names (rule 25): none.
- **Not tried**: how the new paragraphs render on GitHub; `doc_options` (it fails in the sandbox with or without this batch).
- **Still to update**: the demo (`index.html`, `glb-viewer.html`, `glb2html.py` from batch 1.10.16 to copy into the demo repository, Sandbox_BMoG's `zones.json` as `url` / `both`); `REPRISE.md` (rule 23).

### 13/11/2026: "link" zones triggered by walking onto them; marker (cone) adjustable zone by zone, `cone` key (batch 1.10.16)

- **Asked by Klaatou**: a ring zone that opens a `hop://` to the OpenSim region (the sandbox demo), triggered **also by walking onto it**, with the marker cone above it, **adjustable zone by zone in the JSON** (not only with the T key).
- **Finding**: his zone (type `portal` with a `link` key) did nothing: `link` is read only for the `image` type (`core.js:1960`), and a portal does not read `hop:` (`okUrl`). With the `url` type and the `hop://` in `target`, click and E worked, but walking onto it did not: `trigger` was forced to `click` for every type other than `portal` (`core.js:1959`, `gen_tpl.py:205`), entering a zone counted only for `portal` (`core.js:1286`, `1335`, `2446`), and the cone existed only for a portal or a trigger other than `click` (`core.js:1987`).
- **Done**:
  - a `url` zone accepts `trigger`: `click` (as before), `enter` or `both`; the address then opens when you walk into the zone (a `hop://` in the same tab: the browser asks for confirmation); `ha` stays always on click;
  - optional **`cone`** key (`true` or `false`): `true` puts a cone even on an "on click" zone, `false` never puts one (even on a portal), absent: as before (cone for a portal or an `enter` / `both` trigger); the T key still hides all cones; the key is written only when it is `true` or `false`; no effect on an arrival (`--show-spawns`) or a picture;
  - viewer editor: a "Trigger" list for `url` zones, and a "Marker (cone) above the zone" list (follows the trigger / always / never); French and English texts;
  - `docs/fr/REFERENCE_JSON.md` and `docs/en/REFERENCE_JSON.md`: `trigger`, new `cone` row, `zoneCone`.
- **For Klaatou's zone**: `"type": "url"`, `"target": "hop://…"`, `"trigger": "both"` (or `"enter"`), `"shape": "ring"`, and `"cone": true` for the cone whatever the trigger; remove `link`.
- **Checks**: new `tests/zones_url_cone.py` (8 checks: trigger kept, `ha` on click, `cone` key, list of cones, walking into a `both` `url` zone opens the `hop://` in the same tab, E on an on-click `url` zone, walking through it does not open it); on the original `main` 4 checks fail, with the fix everything passes. Also passing: `smoke`, `i18n`, `samples`, `dist_a_jour`, `marque`, `version_page`, `portail_interne`, `image_zone`, `v36`; `verif_trad` on `REFERENCE_JSON`: 0 errors. `v35`: one failure ("a second click expands them") on one run, absent on the rerun, and present on the original `main`: unstable, unrelated to this batch. Full suite not run. Per-file numbers: `glb2html.py`, `index.html` and `glb-viewer.html` take 1.10.16; `carte.html`, `presence_server.py` and the others keep theirs (nothing to send to the VM).
- **Not tried**: Windows, Edge; the viewer editor (the two lists); a real OpenSim viewer registered for `hop://`.
- **Still to update** (rule 16): the manual (`url` zones: trigger, cone; § 5 and the T key), `HISTORIQUE.md` / `HISTORY.md`; the demo (`index.html`, `glb-viewer.html`, `glb2html.py` change); `REPRISE.md` (rule 23).

### 13/11/2026: documents brought up to date for batches 1.10.13 and 1.10.14; image of the eight shortcuts (batch 1.10.15)

- **Requested by Klaatou**: bring the documents up to date (rule 16); his screenshot of the Windows desktop shows the eight shortcuts, the launcher window with its icon and the "Function" line.
- **Done** (documents only: no code changes, `dist\` and `VERSIONS.json` identical, no built file changes its number):
  - `MANUEL.md` and `MANUAL.md`: § 3.9 (the image caption, and "Tried by Klaatou on Windows" for the window icon, `glb-stats`, the "Function" line and the eight shortcuts); § 7.62 (removing the icon: `--no-credit`, `--update`, `--map-page`, the `regions.json` header, the footer link of the map that stays); § 7.65 (the sea is no longer counted); § 10.3 (nicknames of visitors who stayed in global view, not reserved; a visit is only written when it ends; the loop of `lance_presence.sh` keeps its command line: restart the `tmux` session); § 13;
  - `REFERENCE_JSON.md`: `credit` key of the configuration and of the `regions.json` header; `CREATORS.md`; `PROCEDURES.md` (§ 11: `--visits-names` in both start lines and in "The author's choice"; the map key does not enter the repository); `SIMPLE_PROCEDURES.md` and `PROCEDURES_SIMPLES.md` (caption); `INDEX.md`; `HISTORY.md` and `HISTORIQUE.md` (batches 1.10.13 to 1.10.15);
  - **image** `docs/images/raccourcis.png`: replaced by Klaatou's screenshot, cropped to the eight desktop icons (delivered separately, outside the patch).
- **Check**: `verif_trad.py` on the seven modified pairs (manual, procedures, simple procedures, index, history, creators, JSON reference): 0 errors, as before the batch; build with `--vendor`: `dist\` and `VERSIONS.json` unchanged; `readme_liens`, `apropos_liens`, `lien_image`, `i18n`, `samples`, `dist_a_jour`, `marque` pass; `doc_options` not run (it fails in the sandbox with or without the document batches); `docs/REFERENCE_OPTIONS.md`, rewritten by the sandbox build, put back to the state of `main`.
- **Not tested**: how the new paragraphs render on GitHub; the taskbar (the window icon is only seen in the title bar).
- **Still to update**: the demo (batches 1.10.13 and 1.10.14 change `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py`); `REPRISE.md` (delivered at the resumption, rule 23).

### 13/11/2026: reflections: the sea is no longer counted as a metallic material (batch 1.10.14)

- **Reported by Klaatou** (screenshot and diagnostic of the `ShowRoom3D` demo, page 1.10.11): the page offers the reflections ("This region contains 1 metallic (PBR) material") although the region has no PBR (it predates the PBR extraction). The diagnostic says "Metal reflections: 0 % ; metallic materials loaded: 1 of 16, of which 0 with reflections".
- **Cause** (`src/core.js`, `metalInfo`): the count walks the whole scene, **sea included**. When the sea is a standard material it has `metalness: 0.1` (`core.js:444`), above the `METAL_MIN` threshold of 0.05: it counted as a metal, and the page offered reflections on any region with a sea. The tests of batches 1.10.7 to 1.10.11 were all made with `--no-sea`: they could not see it. Read in the package's `galerie.glb`: 15 materials, none with a `metallicFactor` above 0.05; with the sea, 16: consistent with "1 of 16" (the `ShowRoom3D` GLB itself was not read). The `pbrmat-…` name of a material (seen in the tooltip) is not written by any of our tools (code search): it does not prove the material is PBR.
- **Done**: `metalInfo` ignores the sea material (`m !== seaMat`): no false offer and no false diagnostic line; the region's materials are counted as before. The diagnostic total no longer counts the sea (here "0 of 15").
- **Check**: `tests/reflets_metal.py`: two pages with a sea (animated and not animated) and no metal at all: no offer, no metallic material counted, and the scene does contain a standard material with `metalness` above 0.05 (the sea). On the 1.10.13 code both checks fail, with the fix everything passes. `smoke`, `i18n`, `dist_a_jour`, `marque`, `version_page`, `image_diag`, `v39`, `v42`, `mer_hauteur` also pass. File numbers: `index.html`, `glb-viewer.html` and `glb2html.py` take 1.10.14; `carte.html` and `presence_server.py` keep 1.10.13 (nothing to send to the VM).
- **Not tested**: Windows, Edge; the `ShowRoom3D` region itself.
- **Still to update** (rule 16): manual § 7.65 (the count excludes the sea), in French and English; the demo (`index.html`, `glb-viewer.html` and `glb2html.py` change).

### 13/11/2026: visit log: nicknames of global-view visitors; `--no-credit` option (batch 1.10.13)

- **Requested by Klaatou**: (1) the visit log should show nicknames, including those of visitors who never went into walking mode (the log is not public); (2) a parameter to remove the "Made with Web_3d" icon at the bottom right.
- **Finding** (1): `--visits-names` already existed but only recorded walkers (`presence_server.py` sets `vname` when a visitor starts walking): a visitor who stayed in global view never had a nickname. The `lance_presence.sh` sent by Klaatou did not have the option at the start of the conversation. The log only writes a visit when it ends (disconnection): only visits that end after the restart have a nickname.
- **Done**:
  - **server** (`src/presence_server.py`): with `--visits-names`, the nickname the page of a global-view visitor sends in its `hello` is recorded (`clean_name`). It is **not reserved**: any browser can send one. If the visitor starts walking, the reserved nickname replaces it. Without the option nothing is recorded. Help text of `--visits-names` updated;
  - **`glb2html.py --no-credit`** (default `--credit`): the region configuration gets `"credit": false` and the page does not add the icon (`src/template.html`). The key exists **only** in that case: the sample configuration and `tests/samples.py` do not change. `--update --no-credit` writes it, `--update` without option keeps it, `--update --credit` removes it (`merge_maj_cfg`);
  - **map**: `--map-page FILE --no-credit` writes `credit: false` in the page configuration; the hosted map (`carte.html`) reads `"credit": false` at the root of `regions.json`, like `showUrl`;
  - the text link "Made with Web_3d" in the footer of the map stays (only the corner icon is removed); the chat and the button column keep their place (bottom right);
  - texts (`src/i18n`): `py.glb2html.help.credit` and `py.presence.help.visits_names`, in French and English.
- **Check**: `tests/v48.py`: a named spectator is recorded with `--visits-names` (fails on the 1.10.12 code) and is not recorded without the option; `tests/credit.py`: 10 checks added (page and map without icon, no JavaScript error, footer link of the map kept, `--update` in the four cases, `--map-page` with and without the option), 6 fail on the 1.10.12 code, all pass with the fix. `i18n`, `samples`, `smoke`, `dist_a_jour`, `marque`, `version_page`, `textes_outils`, `gui`, `v47`, `carte_pseudos`, `v52`, `python_recent` also pass. File numbers after the build: `index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` and `presence_server.py` take 1.10.13, the others keep theirs.
- **To do on the VM**: send `presence_server.py` from `dist\` with `scp`, then `systemctl restart web3d-presence` (without it, the VM server only writes the walkers' nicknames).
- **Not tested**: Windows, Edge, Firefox, Safari; how long the icon stays visible before it is removed when the configuration loads (not measured).
- **Still to update** (rule 16): manual (§ 10.3: visitors' nicknames; `--no-credit` and the `credit` key), `REFERENCE_JSON.md` (`credit` key of the configuration and of the `regions.json` header) and `CREATEURS.md`, in French and English; the demo (`index.html`, `carte.html`, `glb-viewer.html` and `glb2html.py` change).

### 13/11/2026: documents brought up to date for batches 1.10.3 to 1.10.11 (batch 1.10.12)

- **Requested by Klaatou**: bring the late documents up to date (rule 16), at the resumption of 13/11/2026.
- **Done** (documents only: no code changes, `dist\` and `VERSIONS.json` identical, so no built file changes its number):
  - `MANUEL.md` and `MANUAL.md`: § 3.9 (seven tools with `glb-stats`, the "Function" line, the window icon, eight shortcuts, the image caption, Python 3.10 to 3.14 and the 3.14 defect fixed in 1.10.4); no more "Enter" pause after `--help` (tables of `oar2glb.py` and `glb2tiles.py`); § 7.46 ("Original values"); § 7.53 (the diagnostic in a window); **new § 7.65** (metal reflections: slider, 0 % by default, the offer at 60 %, "Original values", the diagnostic line, cost, estimates); § 9.16 (the collapsed "Names key" block, a refused key no longer sent); § 13 ("Additions after 1.10.0" row);
  - `PROCEDURES_SIMPLES.md` and `SIMPLE_PROCEDURES.md` (§ 11: seven tools, image caption; names key), `PROCEDURES.md` (names key), `INDEX.md` (two lines), `HISTORIQUE.md` and `HISTORY.md` (one line);
  - in the English manual the slider and the button carry the name of the English interface ("Metal reflections", "Default values"); `HISTORY.md` still says "Original values" in the old batch 1.10.11 line, left as it is.
- **Check**: `verif_trad.py` on the five modified pairs (manual, procedures, simple procedures, index, history): 0 errors; the first try had two errors (`glb2html_opts_SALON` and `glb2html_metal_asked_SALON` written `ROOM` in English), fixed; build with `--vendor`: `dist\` and `VERSIONS.json` unchanged; `readme_liens`, `apropos_liens`, `lien_image`, `i18n`, `samples`, `dist_a_jour`, `marque` pass. `doc_options` fails (1 failure) with or without this batch: same result on the original `main` in the sandbox (Python 3.12 writes the `--x`/`--no-x` options differently); `docs/REFERENCE_OPTIONS.md`, rewritten by the sandbox build, was put back to the state of `main`. Facts quoted were re-read in `src/` (slider 0 to 200 in steps of 5, polled every 2 s for 60 tries, window 820 px and 90 % of the screen at most, text area height 80 % at most, browser keys) and in `tools/web3d_gui.py` (`for nom, fichier in OUTILS`, seven tools).
- **Not tested**: Windows (window icon, eight shortcuts: read in the code, not run); how the new paragraphs render on GitHub.
- **Still to update**: the image `docs/images/raccourcis.png` still shows seven shortcuts (the caption says so): a new screenshot is needed from Klaatou on Windows; the demo (`index.html`, `carte.html`, `glb-viewer.html`, `glb2html.py` have changed since 1.10.0).

### 12/11/2026: "Original values" also brings back the reflections offer (batch 1.10.11)

- **Reported by Klaatou**: after putting the reflections back to 0 % with the slider, the bar that spots the PBR metals does not come back, and he has no way to call it again.
- **Cause** (`src/template.html`): touching the slider counts as an answer and is remembered for the region (`glb2html_metal_asked_<region>`, batch 1.10.10), and nothing cleared it.
- **Done**: "Original values" (Settings) also clears this answer, puts the reflections back to 0 % and the page offers the reflections again at once if the region contains metals. No other manipulation in the browser.
- **Check**: `tests/reflets_metal.py` (section 8): after a slider setting, a reload without the bar, then "Original values": reflections at 0 %, answer cleared and the bar is back. On the 1.10.10 code this check fails, with the fix all pass. `mer_hauteur`, `v36`, `v36_lang`, `v42`, `v45_lib`, `v46`, `v52`, `smoke`, `samples`, `i18n`, `tuiles`, `dist_a_jour`, `marque`, `version_page`, `credit` and `icone` also pass.
- **Not tried**: real Windows, Edge, Firefox, Safari (Chromium under Linux only).
- **Still to update** (rule 16): manual (Settings: "Original values" also brings back the reflections offer), in French and English; the demo (`index.html`, `glb-viewer.html` and `glb2html.py` change).

### 12/11/2026: diagnostic window adjusted; the page offers the reflections when it sees PBR metals (batch 1.10.10)

- **Reported and requested by Klaatou** (screenshot): the diagnostic window is not the size of what it shows (cut lines, horizontal bar) and can only be resized vertically; and `index.html` must spot the PBR materials and offer to turn on a certain percentage of reflections.
- **Done**:
  - **diagnostic window** (`src/core.js`, `diagShow`): width follows the content (820 px at most, 90 % of the screen), resizable in **both directions** (`resize: both`, bottom-right corner), long lines **wrapped** (`white-space: pre-wrap`: no more horizontal bar), height of the size of the text up to 80 % of the screen;
  - **reflections offer** (`src/template.html`): when the region contains metallic materials (`metalInfo`) and the reflections are at 0 %, a `#metalAsk` bar, in the style of the light-rendering offer, says "This region contains N metallic (PBR) materials. Turn on the reflections at 60 %?" with Yes and No (without a graphics card it adds "this may slow things down"). **Once per region**: Yes, No or a slider setting is remembered (`glb2html_metal_asked_<region>`); Yes sets the slider to 60 % and remembers it with the other settings. As the tiles arrive little by little, the page looks every 2 s for 2 minutes. Texts `page.metal.*` in French and English;
  - **change of behaviour**: the default of the reflections is now **0 % everywhere** (batch 1.10.7: 60 % with a graphics card, 0 % otherwise); the offer is what turns them on, with the visitor's consent. The 60 % remains an estimate.
- **Check**: `tests/reflets_metal.py`, new section 8 (10 checks: the bar and its text with 2 metals, Yes, reload, No, slider, region without metal, English, tile mode); `tests/v39.py`: size and resizing of the window. On the 1.10.9 code both fail, with the fix all pass. `v36`, `v36_lang`, `v40`, `v42`, `v45`, `v46`, `v47`, `v52`, `image_diag`, `gif_anim`, `version_page`, `i18n`, `smoke`, `samples`, `tuiles`, `mer_hauteur`, `paquets`, `dist_a_jour`, `marque`, `credit` and `icone` also pass.
- **Not tried**: real Windows, Edge, Firefox, Safari; the look of the bar on a touch screen or with the pad shown (positions set from those of the light rendering, without seeing them); two bars together (light rendering and reflections).
- **Still to update** (rule 16): manual (Settings: "Metal reflections" and the offer; the diagnostic in a window), in French and English; the demo (`index.html`, `carte.html`, `glb-viewer.html` and `glb2html.py` change).

### 12/11/2026: diagnostic: shown in a window as well as copied, and correction of a conclusion of batch 1.10.8 (batch 1.10.9)

- **Requested by Klaatou**: the diagnostic should be shown in a window in addition to being placed in the clipboard.
- **Done** (`src/core.js`, `diagShow`; `src/template.html`, `src/viewer_tpl.html`): a click on "Copy diagnostics" (Information / State window of the page, panel of `glb-viewer.html`) always copies the text, and also shows it in a centred window: title "Diagnostic", copy message (the same as the toast: "Diagnostic copied" or "Copy impossible…"), cross and Esc to close it, readable and selectable text (`#diagOut`, read-only), height limited to the screen. A new click reopens it and updates the text. If the copy is refused, the text is selected as before. The old hidden field under the button (page) and in the panel (viewer) is gone. Texts `core.diag.win.title` and `core.diag.win.close`.
- **Correction of batch 1.10.8**: I had concluded from Klaatou's measurement (15 frames per second at 0 % and at 60 %) that there was "no measurable cost" with software rendering. That was wrong: his diagnostic shows an **NVIDIA GeForce RTX 3090** (hardware rendering, so the default is 60 %), and the "Light rendering" capped at **15 frames per second** ("max frames/s: 15"): the measurement was capped, it said nothing about the cost. To measure the cost of the reflections: untick "Light rendering", walk while looking at metals, then compare the "Frames rendered per second" line at 0 % and at 60 %. The batch 1.10.8 entry is corrected accordingly.
- **Check**: `tests/v39.py`: the window (visible, text, same message as the copy, fits the screen, cross, new click, Esc, title and cross in English, viewer); the "copy succeeded, nothing displayed" check is replaced. On the 1.10.8 code the window check fails, with the fix all pass. `tests/gif_anim.py` closes the window before reading the page image (it hides the centre of the screen). `v36`, `v36_lang`, `v39`, `v40`, `v42`, `v45`, `v46`, `v47`, `v52`, `image_diag`, `version_page`, `reflets_metal`, `i18n`, `smoke`, `samples`, `tuiles`, `paquets`, `dist_a_jour`, `marque`, `credit` and `icone` also pass.
- **Not tried**: real Windows, Edge, Firefox, Safari (Chromium under Linux only); the look on small screens (only the "fits the screen" check is done, with a 1000 x 700 window).
- **Still to update** (rule 16): manual (the diagnostic is shown in a window), in French and English; the demo (`index.html`, `carte.html`, `glb-viewer.html` and `glb2html.py` change). `REPRISE.md` says Klaatou's Edge uses software rendering: to correct (his diagnostic shows an RTX 3090 in Chrome).

### 12/11/2026: diagnostic: "Metal reflections" line (batch 1.10.8)

- **Requested by Klaatou**: after trying the slider (lighting effect clearly visible in front of the spheres of the complete sandbox), a line in the diagnostic to know whether a region contains metals and whether the slider acts. **Klaatou's measurement** (RTX 3090, in front of the sandbox spheres): 15 frames per second with 0 % as with 60 %, but the "Light rendering" capped at 15 frames per second: the measurement says nothing about the cost (conclusion corrected in batch 1.10.9).
- **Done** (`src/core.js`, `diagText` and `metalInfo`): the diagnostic copied by "Copy the diagnostic" contains "Metal reflections: N %; metallic materials loaded: A of B, of which C with reflections". A, B and C count the unique standard materials of the scene (in tile mode, only those already loaded); "metallic" means `metalness` above 0.05, as for the reflections. Texts `core.diag.metal` and `core.diag.metal.v` in French and English.
- **Check**: `tests/reflets_metal.py`, new section 7 (3 checks: 2 metallic materials out of 3 at 0 %, then 2 with reflections at 60 %, then English); on the 1.10.7 code all 3 fail. `image_diag`, `v39`, `v40`, `v42`, `v45`, `v46`, `gif_anim`, `version_page`, `i18n`, `smoke`, `samples`, `tuiles`, `dist_a_jour` and `marque` also pass.
- **Not tried**: Windows, Edge (Chromium only); the line on a tiled region whose tiles are still loading.
- **Still to update** (rule 16): manual (the diagnostic line), in French and English; the demo (`index.html`, `carte.html`, `glb-viewer.html` and `glb2html.py` change).

### 12/11/2026: viewer: metal reflections and "Metal reflections" slider in Settings (batch 1.10.7)

- **Reported and accepted by Klaatou**: PBR metals are darker in the page than in Blender; he accepted the proposal of an environment given only to the metallic materials, adjustable in Settings.
- **Cause** (`src/core.js`, the "AmbientLight", "DirectionalLight" and "HemisphereLight" lines; no `scene.environment`): a fully metallic material (`metalness` 1) does not receive ambient light, it only reflects its environment, and the scene had none. Measured (Chromium, three 0.160.0, same lights as the page): a grey metallic sphere of roughness 0.7 gives 52 out of 255, the same non-metallic one 114 (seen from the front); seen from above, 52 against 249.
- **Done**:
  - **environment**: a small backdrop (sky, light horizon, warm ground, one bright spot) filtered once (`PMREMGenerator`), created on first use and **given only to materials with `metalness` above 0.05** (`metalApply`, called by `fixMaterials` for the single GLB and for each tile, and by `setCfg`); the rest of the scene does not change;
  - **setting** `cfg.metalEnv` (in %, 0 = no reflection and no environment created) and a "Metal reflections: N %" slider in Settings (0 to 200 %), remembered with the other settings (`metal` in `glb2html_opts_*`); "Original values" puts it back to the page value;
  - **default value according to the renderer** (`metalEnvDefault`, using the software-rendering detection that already offers the light rendering): **60 % with a graphics card, 0 % with software rendering** (Basic Render, SwiftShader, llvmpipe). Reason, measured under SwiftShader at 1440 x 900: a metallic surface with reflections costs about 3 times more per frame (9 then 25 ms on a ground, 27 then 85 ms on three spheres). The 60 % is an **estimate**, to be adjusted by looking at real PBR OARs;
  - the real GLBs of the packages (`region.glb`, `galerie.glb`) declare `metallicFactor` 0: only PBR metals and materials without `metallicFactor` (1 by default in glTF, like the ground without material of several tests) are concerned.
- **Check**: new `tests/reflets_metal.py` (brightness measured on a screenshot, materials, default value for six renderer names, slider and its memory, model replacement, tile mode, English); on the original `main` it fails at the first check. `tests/tuiles.py`: the memory check after a full unload takes the shared environment into account, a resource created once (test accessor `metalEnvReady`). A first try with 60 % everywhere made `v46` fail (slower frames under SwiftShader, the avatar moved 0.37 m instead of more than 0.5 m): this led to the default by renderer. Pass: `reflets_metal`, `v46`, `tuiles`, `mer_hauteur`, `solid_materiaux`, `double_face`, `terrain`, `image_diag`, `i18n`, `smoke`, `samples`, `credit`, `icone`, `v36`, `v36_lang`, `v35`, `v34`, `v42`, `v45_lib`, `v47`, `v52`, `paquets`, `dist_a_jour`, `marque`, `version_page`, `modulaire`.
- **Not tried**: Windows, Edge, a real graphics card (the 60 % path is only measured as a still image, not in frames per second), the real renderer names of Windows (only their form is tested), the comparison with Blender or an OpenSim viewer. Unexplained observation: a test sphere with zero-area triangles at the poles raises "Cannot read properties of null (reading 'dot')" in the ray casting, even with the 1.10.5 code; effect on real regions unknown.
- **Still to update** (rule 16): manual (Settings: "Metal reflections" line, default value by renderer) and procedures, in French and English; the demo (`index.html`, `glb-viewer.html` and `glb2html.py` change).

### 12/11/2026: map: the names key becomes discreet, at the bottom of the page and folded (batch 1.10.6)

- **Requested by Klaatou**: the information about the names key must be more discreet: at the end of the page or on request, through a discreet button.
- **Done** (`src/gen_tpl.py`, `carte.html`): the "Names key" row (field, "Show the key", note, status line) is no longer under the arrivals watch. It is in a `<details>` block placed **under the grid, before the footer**, **folded by default**: only the title "Names key" shows, small and dimmed; a click (or Enter on the title) opens the block. It stays folded each time the page is opened, even with a remembered key or one read from the address (the key keeps working without opening it). Nothing else changes: remembering, priority of `#pseudos=`, status line, refused key not sent again, map of the region (key M). The block still disappears without a presence server. Text `map.key.title` in French and English.
- **Check**: `tests/carte_pseudos.py`, section 7b adapted (15 checks): block folded by default, under the grid and before the footer, only the title visible, field not displayed while the block is closed, folded again after a reload, then the 1.10.5 checks on the open block. On the 1.10.5 structure the two new structure checks fail, with the fix all pass. `i18n`, `credit`, `icone`, `samples`, `smoke`, `v36_lang`, `v47`, `v51_etoile`, `v52`, `dist_a_jour`, `marque` and `paquets` also pass.
- **Not tried**: real Windows, Edge, Firefox, Safari (Chromium only); the look of the folded title (measured only by its presence and visibility, not by eye). `index.html` and `carte.html` change: to copy into the demo.
- **Still to update** (rule 16): manual (the map: the folded "Names key" block) and procedures, in French and English.

### 12/11/2026: map: remembered "Names key" field and key status line (batch 1.10.5)

- **Requested by Klaatou**: a status line for the names key and a "names key" field remembered in the browser, so that `#pseudos=` no longer has to be handled by hand.
- **Done** (`carte.html`: `src/gen_tpl.py`; map of the region, key M: `src/template.html`):
  - **field** "Names key" under the arrivals watch: hidden, with a "Show the key" box; the value is remembered in the browser (`glb2html_map_key`, in clear) when it is edited; empty field: key forgotten; the row disappears without a presence server, like the watch;
  - **priority**: `#pseudos=` of the address, otherwise the remembered key; a key read from the address is not remembered; the map of the region (key M) takes the remembered key when the address gives none;
  - **status line**: "key remembered in this browser (14 characters); accepted by the server". The page knows whether the key is accepted because the server adds `names` to its answer only with the right key (`presence_server.py`, `map_key_ok`). Verdicts: waiting, accepted, not accepted (wrong, too many tries, or a server without a key), accepted by only some of the servers. The key is never shown, only its length;
  - **change of behaviour**: a key refused by a server is no longer sent to it (until it is edited or the page is reloaded). Before, the map sent it again at every poll (every 10 s); with a remembered key that had become wrong, this would have written a line in the server log at every poll and used up the 5 tries per minute the server grants to each address. The server is not modified.
- **Check**: `tests/carte_pseudos.py`, new section 7b (14 checks): row and field, "Show the key", typed key accepted by only some of the servers, remembered, sent again at every poll, taken back after a reload, map of the region, field emptied, wrong key sent only once despite several polls, `#pseudos=` takes priority without overwriting the remembered key, English. On the original `main` the section fails (no field), with the fix all pass. `i18n`, `credit`, `icone`, `samples`, `smoke`, `v34`, `v35`, `v36`, `v36_lang`, `v46`, `v47`, `v51_etoile`, `v52`, `paquets`, `dist_a_jour`, `marque`, `version_page` and `titre` also pass.
- **Not tried**: real Windows, Edge, Firefox, Safari (Chromium only). `presence_server.py` is not modified: nothing to send to the VM. For the demo, `index.html` and `carte.html` change.
- **Still to update** (rule 16): manual (the map: key field and status line) and procedures (names key), in French and English.

### 12/11/2026: Python 3.14: `glb2html.py` opens again; the launcher shows the function of the tool (batch 1.10.4)

- **Reported by Klaatou**: "at times", the launcher writes "ERREUR : impossible de lire les options de glb2html.py (TypeError : BooleanOptionalAction.__init__() got …" (ERROR: cannot read the options of glb2html.py). **Requested**: the launcher shows the main function of the chosen tool.
- **Cause** (reproduced with Python 3.14.6): `--sea` and `--anim` passed `metavar` to `argparse.BooleanOptionalAction` (`src/gen_tpl.py`). Python 3.12 declares it deprecated, 3.14 refuses it: `TypeError: BooleanOptionalAction.__init__() got an unexpected keyword argument 'metavar'`. The defect was not in the launcher: `python glb2html.py` stopped the same way under 3.14. That Klaatou's launcher sometimes runs under 3.14 is a deduction from the error message; the Python version he uses was not read. The help does not change without `metavar` (measured: same usage line `[--sea | --no-sea]`). The other six tools already opened under 3.14.
- **Done**: both `metavar` removed; new "Function: …" line under the tool choice of the launcher (`fonction_principale` takes the description of the tool without its beginning "name, version, fingerprint:"; wraps to the window width; text `py.gui.function` in French and English).
- **Check**: new `tests/python_recent.py`: (1) reading the code, no `BooleanOptionalAction` receives `metavar`, `type` or `choices`; (2) `--help` of the six tools with "deprecated" warnings treated as errors; (3) `WEB3D_PYTHONS`: other interpreters. On the original `main` 3 checks fail (code reading, warning under 3.12, `TypeError` under 3.14), with the fix all pass, including real Python 3.10, 3.11, 3.13 and 3.14. `tests/gui.py`: 4 checks of the "Function" line. Under Python 3.14 pass: page built by `glb2html.py`, `gui` (83), `diag_carte`, `oar2glb`, `glb2tiles`, `textes_outils`, `i18n`, `console`, `tools_lang`, `correctifs_v52`, `sortie_cp1252`, `aide_sans_pause`. Under 3.12 pass `gui`, `smoke`, `v52`, `v45_lib`, `marque`, `dist_a_jour`, `samples`, `build_reference`.
- **Not tried**: real Windows; the browser under Python 3.14 (Playwright not installed for that version: `smoke` and `v52` ran only under 3.12); the presence server under 3.14 only through `console` and `diag_carte`.
- **Still to update** (rule 16): manual § 3.9 (the "Function" line) and the mention of the Python versions tried (3.10 to 3.14), in French and English.

### 12/11/2026: launcher: window icon, `glb-stats` in the list, no more "Enter" pause after `--help` (batch 1.10.3)

- **Requested by Klaatou**: (1) give the project icon to the window of the graphical launcher; (2) put `glb-stats.py` in the launcher's list of tools; (3) `glb2tiles.py` and `oar2glb.py` no longer wait for Enter after `--help`, provided nothing else changes.
- **Done**:
  - **icon**: `appliquer_icone` (`web3d_gui.py`). Under Windows `iconbitmap` sets `favicon.ico` (the file of the shortcuts); elsewhere Tk cannot read ICO, Pillow reads it and `iconphoto` sets it (without Pillow the default icon stays). Never an error: a missing icon does not stop the launcher;
  - **`glb-stats`**: one line in `OUTILS`, two examples (`py.gui.ex.glb_stats.1` and `.2`, in French and English), the text of `py.gui.desc`; `--shortcuts` therefore creates one more shortcut (eight in all: the window and seven tools);
  - **pause**: `glb2tiles.py` and `oar2glb.py` no longer ask for Enter when the command line contains `--help` or `-h`. The rest is unchanged: a normal run still waits for Enter in a console, `--nopause`, `--version` and `--terrain-only` as before; `extraire_batiments.py` and `iar2oar.py` had no pause.
- **Check**: new `tests/aide_sans_pause.py` (8 checks, fake terminal `pty`): on the original `main` 4 checks fail (`--help` and `-h` of both tools wait for Enter), with the fix all pass; opposite direction: without `--help` the tool still waits for Enter. `tests/gui.py`: 4 icon checks (found, applied, missing, window without icon support) and `glb-stats` (options read, one by one, examples); passed under `xvfb-run` with Pillow. `textes_outils`, `i18n`, `tools_lang`, `oar2glb`, `glb2tiles`, `correctifs_v52`, `console`, `dist_a_jour`, `marque`, `samples` and `build_reference` also pass.
- **Not tried**: real Windows (`iconbitmap`, taskbar icon, the new shortcut), macOS. The pause check under Windows (`pty` does not exist there): the test says so and skips it.
- **Still to update** (rule 16): manual § 3.9 and `PROCEDURES_SIMPLES` § 5 ("six tools"; the "seven shortcuts" images become eight), in French and English.

### 12/11/2026: tools: a character outside the code page no longer stops the tool when its output is redirected (batch 1.10.2)

- **Known issue** (1.10.0 notes): `glb2html.py` stopped on `→` when its output goes into a pipe or a Windows cp1252 file (`> journal.txt`).
- **Cause**: `sys.stdout` is encoded with the code page of the console or the file, in strict mode; `print` of a character it does not know raises `UnicodeEncodeError`. `sys.stderr` is not concerned (Python writes it with `backslashreplace`). Same defect in `oar2glb.py` (the `Tee` writes to `sys.__stdout__`), `diag_carte.py` and the presence server (a nickname or a path outside cp1252 in a log line).
- **Done**: `errors="replace"` on the output streams, as `extraire_batiments.py` and `iar2oar.py` already did: in the `__main__` block of `glb2html.py` (`src/gen_tpl.py`) and of `diag_carte.py`, on `sys.__stdout__` and `sys.__stderr__` before the `Tee` of `oar2glb.py`, and on `sys.stdout` of `presence_server.py`. A character that cannot be written becomes `?`; with a UTF-8 stream nothing changes. `glb2tiles.py` and `glb-stats.py` already write in UTF-8: unchanged. The graphical launcher is not concerned.
- **Check**: new `tests/sortie_cp1252.py` (12 checks: the four tools, output in cp1252 then in UTF-8). On the original `main` 8 checks fail (the four tools crash on `UnicodeEncodeError`), with the fix all pass; in UTF-8 the arrow is kept in both cases.
- **Not tried**: real Windows (cp1252 is simulated with `PYTHONIOENCODING=cp1252` under Linux). Presence server on the VM: only the console output changes, copying the file is optional.

### 12/11/2026: documents: Firefox was tried by Klaatou with the regions and the maps (batch 1.10.1)

- **Reported by Klaatou**: Firefox has been tried with the regions and the maps; the documents still said "not tried" or reported only a third party's result.
- **Done**: `VUE_ENSEMBLE.md` and `OVERVIEW.md`: new line "Tried by Klaatou in Firefox" (display of regions and maps, 12/11/2026, on his PC, version not noted) and the "Not tried" line now says Firefox on Linux instead of Windows and Linux (the PC of Klaatou runs Windows: assumed from the rest of the project, to be corrected if wrong); `MANUEL.md` and `MANUAL.md`: the Firefox sentence about the modular library names his result before the third party's. The lines about the GIF animation (already "tried in Firefox") and the "Made with Web_3d" icon (not tried in Firefox) are unchanged.
- **Check**: `verif_trad.py` on the three pairs (manual, overview, history): same result as before; `dist_a_jour.py` and `readme_liens.py` pass.
- **Not tried**: nothing new (documents only); the Firefox version and the system of that try are not noted.

## 1.10.0 (12/11/2026)

### 12/11/2026: release 1.10.0: PBR materials, Linux with Mono, sea height

- **Release**: 1.10.0 (12/11/2026), decided by Klaatou, gathers batches 1.9.1 to 1.9.23 (described below, in this same section). The minor number goes up: functions were added since 1.9.0.
- **New since 1.9.0**:
  - **(1)** OpenSim 0.9.3 PBR materials: `oar2glb.py` reads them in the OAR and applies them to the GLB (manual § 3.10; `--no-pbr`, `--pbr-size N`; Pillow needed for the textures).
  - **(2)** Conversion on Linux: `oar2glb.py` runs convoar with Mono (manual § 3.11).
  - **(3)** "Sea height" slider in the Settings of the page (manual § 9.19).
  - **(4)** The graphical launcher opens `oar2glb` again from its shortcuts (it did not open without a console); PBR example in its list.
  - **(5)** `tests/tout.py`: the whole test suite in one command (`DEVELOPPEMENT.md`); `CHANGELOG.fr.md` created and `CHANGELOG.md` becomes the English version; PBR picture and credit in the README; documents up to date.
- **Version numbers per built file**: `index.html`, `glb2html.py`, `glb-viewer.html`, `carte.html` 1.9.15 ; `oar2glb.py` 1.9.21 ; `web3d_gui.py` 1.9.17 ; unchanged: `glb2tiles.py` 1.4.10, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4, `diag_carte.py` 1.7.7, `presence_server.py` 1.6.19 (no `scp` to the VM).
- **Tried by Klaatou on Windows**: the conversion of a real 1.45 GB sandbox OAR with PBR (`--pbr-size 256`), the result in Blender and in the viewer, the sea slider, the launcher, the whole test suite (93 tests out of 95; `v51_vides` and `v52_http` fail with websockets 16.0, which only adds noise to the presence server's log). **Tried**: Linux with Mono, on Debian 13 (Klaatou) and Ubuntu 24 (sandbox), small regions. **Not tried**: Edge, macOS, a large region on Linux, the sea slider in tiles mode.
- **Known points** (to correct later, probably in 1.10.1): `glb2html.py` stops on `→` when its output goes to a Windows pipe or file in cp1252; without `--pbr-size` a region with many PBR materials gives a heavy GLB; under Mono, convoar did not write its `.buf` on a 20-object extract.
- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py` after `VERSION` is set to 1.10.0), English then French:

  > **Web_3d 1.10.0: PBR materials, Linux, sea height**
  >
  > ### What's new
  >
  > **1. OpenSim 0.9.3 PBR materials**
  > - OARs that contain PBR materials are converted with their real materials: colour, metallic and roughness, relief (normal), occlusion, emissive, and each object's own settings.
  > - It is automatic. `--no-pbr` to skip it; `--pbr-size 256` for smaller textures (lighter GLB).
  > - Pillow is needed for the textures: `pip install pillow`.
  > - Tried on the BloodMoon Pack grid's sandbox (1.45 GB). Thanks to its owner, Vlad.
  >
  > **2. Conversion on Linux**
  > - `oar2glb.py` runs convoar with Mono. The packages to install are in the manual, § 3.11.
  > - Tried on Debian 13 and Ubuntu 24. **Your feedback is welcome** (other distributions, large regions) to validate it completely.
  >
  > **3. Web page: sea height**
  > - New "Sea height" slider in Settings.
  > - It fixes the case where the sea hid the lower part of buildings on some large regions.
  > - Existing pages do not change.
  >
  > **4. Graphical launcher**
  > - `oar2glb` opens again from the launcher and its shortcuts (it did not open without a console).
  > - New PBR example in the list.
  >
  > **5. Documentation**
  > - Manual: § 3.10 (PBR), § 3.11 (Linux), § 9.19 (sea).
  > - README with a PBR picture.
  > - Changelog in French (`CHANGELOG.fr.md`) and in English (`CHANGELOG.md`).
  >
  > ### Updating
  >
  > - If you already have one of the packages, copy only `index.html` and `carte.html` into your folder.
  > - Do not unzip the new zip over it: that would overwrite your configuration, zones and images.
  >
  > ---
  >
  > **Web_3d 1.10.0 : matériaux PBR, Linux, hauteur de la mer**
  >
  > ### Nouveautés
  >
  > **1. Matériaux PBR d'OpenSim 0.9.3**
  > - Les OAR qui contiennent des matériaux PBR sont convertis avec leurs vrais matériaux : couleur, métal et rugosité, relief (normale), occlusion, émissif, et les réglages propres à chaque objet.
  > - C'est automatique. `--no-pbr` pour s'en passer ; `--pbr-size 256` pour des textures plus petites (GLB plus léger).
  > - Pillow est nécessaire pour les textures : `pip install pillow`.
  > - Essayé sur la sandbox de la grille BloodMoon Pack (1,45 Go). Merci à son propriétaire, Vlad.
  >
  > **2. Conversion sous Linux**
  > - `oar2glb.py` lance convoar avec Mono. Les paquets à installer sont dans le manuel, § 3.11.
  > - Essayé sur Debian 13 et Ubuntu 24. **Vos retours sont les bienvenus** (autres distributions, grandes régions) pour le valider complètement.
  >
  > **3. Page web : hauteur de la mer**
  > - Nouveau curseur « Hauteur de la mer » dans Réglages.
  > - Il règle le cas où la mer cachait le bas des bâtiments sur certaines grandes régions.
  > - Les pages existantes ne changent pas.
  >
  > **4. Lanceur graphique**
  > - `oar2glb` s'ouvre de nouveau depuis le lanceur et ses raccourcis (il ne s'ouvrait pas sans console).
  > - Nouvel exemple PBR dans la liste.
  >
  > **5. Documentation**
  > - Manuel : § 3.10 (PBR), § 3.11 (Linux), § 9.19 (mer).
  > - README avec une image PBR.
  > - Journal des modifications en français (`CHANGELOG.fr.md`) et en anglais (`CHANGELOG.md`).
  >
  > ### Mise à jour
  >
  > - Si vous avez déjà un des paquets, copiez seulement `index.html` et `carte.html` dans votre dossier.
  > - Ne dézippez pas le nouveau zip par-dessus : cela écraserait votre configuration, vos zones et vos images.

### 11/11/2026: tests: UTF-8 environment restored in `tout.py` (correction of batch 1.9.20); the presence servers of the tests no longer block on a full pipe (batch 1.9.23)

- **Reported by Klaatou**: second full run on Windows (24 min 31 s): 79 OK and 16 to look at, against 83 OK and 12 in the first run.
- **Correction of batch 1.9.20 (my mistake)**: I had taken `PYTHONIOENCODING=utf-8` and `PYTHONUTF8=1` out of `tout.py` on an unverified hypothesis, that the failures of the first run came from them. They did not: those failures were the `.py` convoar, the pause, `marque`, `v48` and the re-encoding (batches 1.9.21 and 1.9.22). Without the two variables, nine tests that passed in the first run failed: `glb2tiles`, `image_medias`, `image_noms_gen`, `lien_image`, `oublier`, `portail_interne`, `v31`, `v32` and `v35`. Their logs show the cause: a child program writes its output in one encoding and the test reads it with another (accented letters turned into garbage), and `glb2html.py` stops on `'charmap' codec can't encode character '\u2192'` when its output goes into a pipe. These tests do not follow the rule of `DEVELOPPEMENT.md` (a test that reads the output of a child program must start it with `PYTHONIOENCODING=utf-8`). `tout.py` sets the two variables again and starts each test with `python -u` (no wrapper any more); `DEVELOPPEMENT.md` explains it and gives the line for one test on Windows: `$env:PYTHONUTF8="1"; python .\tests\NOM.py`.
- **Tool problem seen on the way, not corrected here**: `glb2html.py` stops on `→` when its output goes to a Windows pipe or file in cp1252 (`python glb2html.py ... > journal.txt`); the graphical launcher is not concerned. To decide later: make the tools write with `errors="replace"`, as `extraire_batiments.py` already does.
- **Presence tests** (`v33`, `v34`, `v36`, `v37`, `v37_chat`: "timed out during opening handshake", or a page that never gets "online"; the same in both runs): they start `presence_server.py` with `stdout=PIPE` and never read the pipe. A Windows pipe keeps 4 KB; the server writes about 490 bytes at start and about 240 bytes per visit (measured here), so after some fifteen visits it blocks on its next `print` and stops answering; a Linux pipe keeps 64 KB. **Cause not proved on Windows**: it fits the code, the numbers and the symptoms (the tests pass here, also with websockets 16.0), and the re-run decides.
- **Done**: new helper `tests/vider_tube.py` (`vider(proc)`: a thread reads the pipe continuously; `proc.stdout.read()` and `proc.communicate()` return what was read, so the tests that read the server's output at the end still work), used by `h37.py` (hence `v37` and `v37_chat`), `v33.py`, `v34.py` and `v36.py`; `tout.py` skips it like `h37` and `glbfab`. Described in `DEVELOPPEMENT.md` and `DEVELOPMENT.md`.
- **Check**: the helper on a program that writes 300 KB: without it the program blocks on the full pipe (even on Linux), with it the program ends and `communicate()` returns the 300 KB, and `read()` after a `kill` returns the beginning. `v36`, `v34`, `v37_chat`, `v37` and `v33` (158 checks, 12 minutes here) pass here with the helper; `oar2glb`, `pbr_oar`, `i18n` pass with the new `tout.py`.
- **Not tested**: Windows, which decides: the re-run of the 14 failed tests there. Still open after it, if it fixes the above: `v51_vides` and `v52_http` (websockets 16.0).

### 11/11/2026: tests: `oar2glb` can run on Windows (re-encoding in a child interpreter); `tout.py` shows the last traceback (batch 1.9.22)

- **Reported by Klaatou**: re-run of the five failed tests on Windows: `marque`, `terrain`, `textes_outils` and `v48` pass (`v48` with one `[IGNORE]`); `oar2glb` still fails after 52 s, its summary stopping at "2 textures to re-encode on 8 cores".
- **Diagnosis** (reproduced on Linux by forcing the `spawn` start method, which is the one Windows and macOS use): `tests/oar2glb.py` calls `T.reencode_oar(...)` in its own process, and `reencode_oar` starts 8 worker processes. With `spawn`, each worker re-imports the main module, here the test file, which has no `if __name__ == "__main__"` guard: the whole test runs again in every worker, which fails with `RuntimeError ... bootstrapping phase` and then `BrokenProcessPool`. `oar2glb.py --reencode` itself is not concerned (the tool has its guard). `tout.py` hid the traceback: the output of a child process is buffered when it goes to a pipe, so the traceback (standard error) came before the end of the standard output in the log, and the summary only showed the last lines.
- **Done**: `tests/oar2glb.py` runs `reencode_oar` in an interpreter started with `-c` (its main module has no file to re-import), checks its return code and still checks the re-encoded files. `tests/tout.py` starts each test with `python -u` (unbuffered for that one process only, no environment variable) so that the log is in order, and its summary now shows the lines `[ECHEC]` then the last `Traceback` block (24 lines at most).
- **Check**: `tests/oar2glb.py` passes on Linux, also when the main process is forced to `spawn` (before: `RuntimeError` and `BrokenProcessPool`); `reencode_oar` run from `-c` with `spawn` forced writes its OAR; `tout.py` tried on fake tests (an output followed by an exception, a test that uses a `spawn` pool with its guard) and on three real tests. No other test uses a process pool.
- **Not tested**: Windows, which decides: the re-run of `oar2glb` there.

### 11/11/2026: Windows: `oar2glb.py` accepts a `.py` convoar and no longer prints a trace at its pause; tests `marque`, `v48`, `mono_linux` (batch 1.9.21)

- **Reported by Klaatou**: the first full run of the suite on Windows with `tests/tout.py` (21 min 49 s, 95 tests): 83 OK, 12 to look at. Causes found, one by one:
  - `oar2glb` and `terrain`: the tests give oar2glb a fake convoar written in Python. On Windows, `run_convoar` always built the launcher `convoar_inv.exe`, which needs a real `.exe` (`pe_platform` read a 271-byte `.py` as a PE file). The code was the same in 1.9.10 (`exe = ensure_launcher(convoar) if os.name == "nt"`): these two tests could never pass on Windows.
  - `textes_outils`: `oar2glb.py --help` ended with the "Press Enter" pause. On Windows `isatty()` is true for NUL (the empty input of a test), so `input()` raised `EOFError` and printed a trace; `glb2tiles.py` already caught it.
  - `marque`: the test read every line after "marques" of the output of `build.py` as "name hash"; the line "[OK] docs/REFERENCE_OPTIONS.md: refait" broke it. It also failed in the sandbox (listed in `DEVELOPPEMENT.md`).
  - `v48`: the test stops the presence server with `SIGINT`, which a child process does not receive on Windows.
  - `v51_vides` and `v52_http`: reproduced here with websockets 16.0 (the version of the Windows run); both pass with 17.4. With 16.0 the presence server does not filter the "empty connection" and "http request" log lines. Not corrected in this batch, and not caused by the batches since 1.9.0.
  - `v33`, `v34`, `v36`, `v37`, `v37_chat`: websocket handshake timeouts, or the page never reaches "online". Not reproduced here (they pass here, also with websockets 16.0): to be investigated with the Windows logs.
- **Done**: `commande_convoar(convoar, windows=None)` (`tools/oar2glb.py`): on Windows a `.exe` goes through the launcher as before, a `.py` script is run with `sys.executable`, any other program as it is (the parameter lets the tests try this branch anywhere). The pause of `oar2glb.py` catches `EOFError`, like `glb2tiles.py`. Tests: `marque` only reads the "name  hash" lines; `v48` skips the clean-stop part on Windows with an `[IGNORE]` line; `mono_linux` gets two checks of the Windows branch.
- **Check**: on Linux (sandbox): `mono_linux`, `oar2glb`, `terrain`, `textes_outils`, `marque` (it failed here before), `v48`, `gui`, `i18n`, `pbr_oar` and `dist_a_jour` pass.
- **Not tested**: Windows, which decides: the re-run of `oar2glb`, `terrain`, `textes_outils`, `marque` and `v48` there. The `.exe` branch on Windows is unchanged.
- **Still open**: the presence tests above; websockets 16.0.

### 11/11/2026: `tests/tout.py`: each test is started in the same environment as `python .\tests\NOM.py` (batch 1.9.20)

- **Reported by Klaatou**: during the first full run on Windows, four tests failed within a few seconds: `marque`, `oar2glb`, `terrain` and `textes_outils` (the first three pass here in the sandbox; `marque` already fails in the sandbox and the cloud, as listed in `DEVELOPPEMENT.md`).
- **Cause suspected (to be confirmed by the re-run)**: `tout.py` forced `PYTHONIOENCODING=utf-8` and `PYTHONUTF8=1` in the environment of every test. These variables are inherited by the programs that the tests start themselves (`subprocess.run(..., text=True)`), which the tests read with Windows' default encoding: their text could be decoded differently from a normal `python .\tests\NOM.py` run. The variable is a design mistake in any case: the run must look like the one described in `DEVELOPPEMENT.md`.
- **Done**: `tests/tout.py` no longer sets any variable. Each test is run through a small wrapper (`python -c ... runpy.run_path`) that only switches the output of that one process to UTF-8, so that the log is readable; `sys.argv`, `__file__`, `__main__` and the import of the neighbouring modules (`h37`, `glbfab`) are the same as in a direct run.
- **Check**: tried on 4 fake tests (success, failure, too slow, a test that imports a neighbouring module; no environment variable seen by the test, accents kept in the log) and on 8 real tests (`i18n`, `mer_hauteur`, `oar2glb`, `pbr_oar`, `terrain`, `textes_outils`, `gui`, `v52`: all OK here); syntax checked for Python 3.8.
- **Not tested**: Windows (the point of the correction): the re-run of the four failed tests there decides whether this was the cause.

### 11/11/2026: README and manual: credit worded "Thanks to its owner, Vlad"; `tests/tout.py` (batch 1.9.19)

- **Requested by Klaatou**: the sandbox's owner agreed to be named (his pseudonym, Vlad). The credit now says "sandbox" (even in French) and "Thanks to its owner, Vlad" instead of "with the owner's agreement": README (caption and Credits), manual sections 3.10, 3.11 and 9.19. Rule 25: an explicit exception, like NightshadeCeres; `REGLES.md` is updated by Klaatou (rule 25: "plus Vlad (agreement of dd/mm/yyyy)").
- **Done**: new `tests/tout.py` runs every test of `tests\` one by one and reports the failures: `ECHEC` (return code not 0, or an `[ECHEC]` line with return code 0), `DELAI` (timeout), `SUSPECT` (an error trace printed by a test that says it passed); the `[IGNORE]` parts are counted. Full outputs in `tests_logs\NOM.log`, summary in `tests_logs\resume.txt` (the folder hides itself from git). Options `--liste`, `--seulement`, `--sauf`, `--reprendre`, `--arreter`, `--delai`. Described in `DEVELOPPEMENT.md` and `DEVELOPMENT.md`. The two stand-alone scripts (outside the repository) now print their whole description with `--help`.
- **Check**: `tout.py` tried on 7 fake tests (success, failure, failure hidden behind return code 0, too slow, crash, ignored part, suspicious trace: all detected, return code 1) and on 5 real tests (all OK); `readme_liens.py`, `dist_a_jour.py` pass; `verif_trad.py` gives the same result as before on the manual.
- **Not tested**: Windows; the full duration of the suite.

### 11/11/2026: README: PBR picture and credit to the sandbox's grid; two stray files out of the repository (batch 1.9.18)

- **Requested by Klaatou**: use the PBR picture, with the agreement of the sandbox's owner, crediting his grid with a link and saying that the test data come from that sandbox.
- **Done**: `docs/images/pbr.jpg` (1600 x 900, 215 KB, cropped from a screenshot of the page; it had been committed at the repository root by `git add -A` in batch 1.9.17 and is moved with `git mv`); picture and caption in both READMEs after the paragraph on `oar2glb.py`; credit in the "Credits" section of both READMEs and a mention in manual section 3.10 ("Tried"). The link `https://bloodmoonpack.com/grid/` is a deliberate public link to a third party, like the Outworldz and NightshadeCeres links already in the README; no name of a person is written (rule 25).
- **Also**: `inspecter_objets.py` had been committed at the repository root by the same `git add -A`; it is removed from git (`git rm --cached`, the local copy stays) and `inspecter_objets.py` and `analyser_oar_pbr.py` are added to `.gitignore`. They stay stand-alone scripts (French-only messages, outside the i18n rules), kept out of the repository until they become proper tools: decision pending.
- **Check**: `tests/readme_liens.py`, `tests/apropos_liens.py`, `tests/dist_a_jour.py` pass; `verif_trad.py` gives the same result as before on the README and the manual.
- **Not tested**: how the picture looks on GitHub.

### 11/11/2026: `oar2glb.py` and `web3d_gui.py`: the launcher could not open oar2glb without a console; PBR example (batch 1.9.17)

- **Reported by Klaatou**: the graphical launcher does not open the oar2glb part, neither from the tool list nor from its desktop shortcut.
- **Diagnosis**: the shortcuts run `pythonw.exe`, which has no console: `sys.__stdout__` and `sys.__stderr__` are `None`. At start, `oar2glb.py` doubles the real console into its log (`Tee(sys.__stdout__, lf)`), so its first printed line raised `AttributeError: 'NoneType' object has no attribute 'write'`, before `parse_args`; `lire_parser` (`web3d_gui.py`) only caught `SystemExit`, so the error left the window silent. Reproduced by setting both streams to `None`: only `oar2glb.py` fails among the six tools, and already in 1.9.10 (not caused by the PBR batches).
- **Done**: `Tee` (`tools/oar2glb.py`) ignores a missing stream. `lire_parser` (`tools/web3d_gui.py`) now catches any error of the tool before its `parse_args`, returns no parser and keeps the reason in `lire_parser.erreur`; the status line shows it after the existing "cannot read the options" message. New example for oar2glb in the launcher: `Atoll.oar --pbr-size 256` (`py.gui.ex.oar2glb.5`, French and English).
- **Check**: `tests/gui.py` (run with `xvfb-run` and Tk in the sandbox, window part included): three new checks (the six tools read without a console, a tool that fails before its `parse_args`, the reason cleared after a good read) pass, and the first one fails on the previous `dist\`; `tests/i18n.py`, `oar2glb.py`, `pbr_oar.py`, `mono_linux.py`, `dist_a_jour.py` pass.
- **Not tested**: Windows and a real `pythonw.exe` (the missing console is simulated); running a conversion from the launcher.

### 11/11/2026: documents: PBR, Linux with Mono, sea height (batch 1.9.16)

- **Requested by Klaatou**: bring the documents up to date after batches 1.9.11 to 1.9.15 (list "still to update" of the 1.9.12 entry).
- **Done**: manual (`MANUEL.md`, `MANUAL.md`): footnote and PBR paragraph of section 3, two rows in the command table and two in the option table of sections 3.1 and 3.2, new sections 3.10 (PBR) and 3.11 (Linux with Mono), paragraph "Sea height" in section 9.19; guide (Linux line); `README.md` and `README.fr.md` (PBR, Linux, `oar2glb.py` row); simple procedures (Linux and PBR paragraph); index (three rows); history (batches 1.9.11 to 1.9.16). French and English edited together.
- **Check**: `tests/readme_liens.py`, `tests/apropos_liens.py`, `tests/dist_a_jour.py`: pass (no code changed).
- **Not done**: the PBR picture in the README (waiting for the sandbox owner's agreement; the cropped file `pbr.jpg` is ready); `REPRISE.md` (delivered at the next resume, rule 23); the two stand-alone scripts `analyser_oar_pbr.py` and `inspecter_objets.py` stay outside the repository for now.

### 11/11/2026: viewer and page: sea height slider in Settings (batch 1.9.15)

- **Reported by Klaatou**: on a whole sandbox region, the page cut the lower part of every wall and sphere board (the visitor, rising, flew through the sea plane); unchecking "Show the sea" showed everything.
- **Diagnosis**: `setModel` (`src/core.js`) recentres the model so that the mean of the mesh origins is at y = 15, and `seaY` is in that shifted frame. On this GLB the mean is 38.8 m (many mesh origins sit far above the ground), so the model went down by about 24 m: terrain at about -2.8 m, sea at the page's `seaY` of 10 m, about 13 m above the ground. The "simple region" page had `seaY: 10`, set for a small region.
- **Done**: `src/core.js`: `cfg.seaM` (sea height in metres in the region's own frame, the one the OpenSim water uses: 20 m by default) and `seaShift()` (vertical shift applied to the loaded model; 0 in tiles mode, which does not recentre); `seaYNow()` is used wherever the sea is placed (creation, `setCfg`, `setModel`, tiles). `src/template.html`: Settings gets a "Sea height" slider (-50 to 250 m, step 0.5) with the other sea rows, applied live, kept on the device like the other choices (`seaM` in the same key), grayed when the sea is hidden, reset by "Original values". New texts `page.opt.seaY` and `page.opt.seaY.m` (French, English). `cfg.seaY` and `--sea-y` keep their meaning (shifted frame): existing pages do not change.
- **Check**: new `tests/mer_hauteur.py` (start value, slider moves the sea, kept after reload, original values, grayed, English, `--no-sea` page, no page error): passes, and fails on the previous `dist\` (no `seaShift`); `tests/v52.py`, `v42.py`, `v37.py`, `i18n.py` and `dist_a_jour.py` pass.
- **Not tested**: tiles mode with the slider (shift 0 from reading the code, not run); a real graphics card, Edge, Windows.
- **Still to update**: manual (Settings, sea height, the recentring), simple procedures, `HISTORY.md`, `HISTORIQUE.md`, and the list of the 1.9.12 entry.

### 11/11/2026: `oar2glb.py`: PBR: OpenSim's default material (batch 1.9.14)

- **Reported by Klaatou**: on the whole sandbox region, many spheres stay beige (convoar's default texture).
- **Diagnosis**: `inspecter_objets.py` (stand-alone, outside the repository) shows that most beige objects are not PBR at all (3,241 "Primitive" parts without `0x80` or `<MatOvrd>`: prototypes, sculpts, flexi prims), but that "Many PBRs" (97 parts, all with `0x80` and `<MatOvrd>`) were left beige in `region.glb` (15 nodes). OpenSim's default PBR material, `968cbad0-4dad-d64e-71b5-72bf13ad051a` (`OpenSim.Framework.Constants.DefaultMaterial`), is never written in an OAR; prims that cite it carry only their overrides. `pbr_appliquer` found no material for it, so those faces kept convoar's material and lost their overrides (`tex`, `bc`, `mf`, `rf`...). It is very probably the one material reported as missing in the full run (several boards cite it in the analysis report).
- **Done** (`tools/oar2glb.py`): `PBR_DEFAUT` and `PBR_VIERGE`: the default material is a blank glTF material (white, metallic 1, roughness 1: the glTF defaults, which are also the Second Life viewer `LLGLTFMaterial` defaults, `llgltfmaterial.cpp` line 67) and the overrides apply to it. A null material UUID (no PBR on that face) is no longer counted as a missing material.
- **Source checked** (Second Life viewer, `llgltfmaterial.cpp`): in a `tex` override a null UUID means "no override" and `ffffffff-ffff-ffff-ffff-ffffffffffff` means "remove the texture", as `pbr_slots` already did; this settles the 1.9.12 doubt in the code, not in a viewer.
- **Check**: `tests/pbr_oar.py` (default material with overrides, without overrides, null UUID left as convoar made it): passes.
- **Not tested**: a real conversion with these objects (my extracts do not contain them; the 20-object extract still hits convoar's unwritten `.buf` under Mono in the sandbox); Windows; that OpenSim viewers show the default material as blank white/metal 1/rough 1 (taken from the Second Life viewer defaults).
- **Still open**: the cut-looking spheres of the top rows (not explained yet); documents as listed in the 1.9.12 entry.

### 11/11/2026: `oar2glb.py`: PBR: a whole sphere has one face (batch 1.9.13)

- **Reported by Klaatou**: in the page, seen from behind the sphere boards, each sphere shows a disc with another texture.
- **Diagnosis**: convoar (libomv) gives a whole sphere two glTF primitives (the sphere, 576 triangles, and a small cap, 48 triangles). The cap received the material that the OAR gives to face 1, whereas OpenSim counts ONE face for a whole sphere (`SceneObjectPart.GetNumberOfSides`: `SPHERE`, `ret = 1`, plus faces only for a cut, skew, twist or hollow).
- **Done** (`tools/oar2glb.py`): the new `pbr_nb_faces` returns 1 for a whole sphere (half-circle profile, path 32 or 48, no cut, hollow, skew or twist, not a sculpt) and `None` for any other shape; `pbr_appliquer` gives a primitive beyond the OpenSim faces the material of face 0.
- **Check**: `tests/pbr_oar.py` (whole, hollow, cut and twisted sphere, box/cylinder, and the two primitives sharing the face 0 material): passes. On the 3-object extract of the sandbox OAR (convoar under Mono, in the sandbox): 98 to 75 materials, 336 to 245 textures, GLB 22.1 to 16.9 MB; Chromium render from behind: the discs are gone.
- **Not tested**: Windows; hollow or cut spheres (left as before: their extra faces can still show discs); other shapes for which libomv makes more faces than OpenSim (to be seen in the page); the look in a real OpenSim viewer.
- **Still to update**: the documents listed in the 1.9.12 entry.

### 11/11/2026: `oar2glb.py`: OpenSim 0.9.3 PBR materials are applied to the GLB (batch 1.9.12)

- **Requested by Klaatou**: convoar ignores PBR (it rebuilds an ordinary material from the old textures: metallic 0). A real OpenSim 0.9.3 region with PBR (a 1.45 GB sandbox OAR) was analysed first with the new stand-alone helper `analyser_oar_pbr.py` (outside the repository).
- **Formats read** (OpenSim `master` source, then checked on that OAR): ExtraParams type `0x80` of each prim (face, material UUID); `assets/UUID_prmat.dat` (LLSD binary header around a glTF 2.0 text); `<MatOvrd>` (per-face overrides in LLSD notation: `bc`, `mf`, `rf`, `ec`, `am`, `ac`, `ds`, `tex`, `ti`).
- **Done** (`tools/oar2glb.py`): `oar_scan` reads the prims' PBR data and the `*_prmat.dat` assets; after `repair`, the new `pbr_appliquer` gives glTF primitive *j* the material of face *j* (convoar writes one primitive per face that has geometry, in face order): base colour, metallic/roughness, normal, occlusion (shares the metallic/roughness image, as in OpenSim), emissive, factors, alpha mode, double sided, and the overrides (`KHR_texture_transform` for `ti`). A mesh shared by prims with different materials is copied. The textures (JPEG 2000 in the OAR) are read in a second pass over the OAR, decoded with Pillow, reduced to 512 px and stored as JPEG (PNG when transparent). New options `--no-pbr` and `--pbr-size N` (0 = original size). Without Pillow: materials without textures, with a message.
- **Check**: new `tests/pbr_oar.py` (formats, overrides, copied meshes, images in the final GLB, no-Pillow case): passes. On the 3-object extract of the sandbox OAR (74 PBR prims, 98 materials, 336 textures, 22 MB GLB), converted with the supplied `convoar.exe` under Mono in the sandbox: rendered in Chromium with three.js (normal maps, metal and gloss visible on the spheres); `glb2tiles.py --force` on that GLB keeps `KHR_texture_transform`.
- **Not tested**: Windows (PBR step); a whole sandbox region (size and time of the second pass over a 1.45 GB OAR: estimation only); the meaning of a null texture UUID in a `tex` override (taken as "no override"; `ffffffff-ffff-ffff-ffff-ffffffffffff` as "remove the texture"); prims whose faces have no geometry (the primitive/face correspondence assumes none is skipped); alpha-blended PBR sorting in the viewer; viewer-side look of the metallic surfaces (they need light and reflections).
- **Known, separate**: on the 20-object extract convoar (Mono, sandbox) leaves its `.buf` unwritten: its asset writer does not wait for the end of the writes (`BAssetStorage.cs:138`, `stream.WriteAsync(...)` without `await`); not fixed here.
- **Still to update**: manual (section 3: PBR, `--no-pbr`, `--pbr-size`, Pillow), simple procedures, README, `HISTORY.md` and `HISTORIQUE.md`.

### 11/11/2026: `oar2glb.py`: on Linux, convoar.exe is run with Mono (batch 1.9.11)

- **Requested by Klaatou**: offer the conversion on Linux. A .NET 8 port of convoar (his forks, branch `net8-pbr`) was tried first: on a Debian 13 VM it stops at the first `System.Drawing.Bitmap` (`PlatformNotSupportedException`, `Terrain.cs:91`), so it is not pursued.
- **Reported by Klaatou**: the `convoar.exe` supplied in `dist/convoar`, run by hand with Mono on the same VM (`LC_ALL=C mono convoar.exe --outputdir ... region.oar`), wrote a `.gltf`, a `.buf` and three images (content not checked).
- **Done**: `run_convoar` (`tools/oar2glb.py`) now goes through the new `commande_convoar`. Windows is unchanged (launcher `convoar_inv.exe`). Elsewhere, a `convoar.exe` is run with `mono`: path made absolute, `LC_ALL=C` (numbers as `0.5`), `LD_LIBRARY_PATH` starting with the folder of `convoar.exe` so that the supplied openjpeg library is found. A program without `.exe` (a script, or `convoar` found in the PATH) is run as before. Without `mono`: stop with a message that gives the Debian/Ubuntu packages (`py.oar2glb.erreur_mono_introuvable_0`, French and English).
- **Check**: new `tests/mono_linux.py` with a fake `mono` (command, `LC_ALL`, `LD_LIBRARY_PATH`, working folder, relative path, `mono` missing, program without `.exe`): passes; the same test on the previous `oar2glb.py` fails (it tries to run the `.exe` directly); `tests/oar2glb.py` and `tests/i18n.py` pass.
- **Not tested**: a whole conversion through `oar2glb.py` on Linux (only the manual run above); PBR (unchanged: convoar reads no PBR material, and the OAR used for the test was made by hand, not exported by OpenSim); macOS (the `dllmap` of `OpenMetaverse.dll.config` expects a `.dylib` that is not supplied); Windows.
- **Still to update**: manual (section 3: Linux with Mono), simple procedures, README (Linux prerequisites), `HISTORY.md` and `HISTORIQUE.md`.

### 10/11/2026: `CHANGELOG.md`: 1.0.0 section translated into English; end of the translation (batch 1.9.10)

- **Requested by Klaatou**: stop the translation at the 1.0.0 section.
- **Done**: the 1.0.0 section (entries of 25/10/2026 to 29/10/2026) is now in English: the headings are translated; these entries already carried an English twin of each French bullet, so the French bullets are removed here (they stay in `CHANGELOG.fr.md`) and the English ones are kept as they are. The note under the title no longer says "translation in progress": it now says that the entries before 1.0.0 (v52 down to v1) stay in French, as they were written. They are not translated (decision of Klaatou).
- **Check**: in each batch, the number of kept English bullets equals the number of removed French bullets (18 batches, all balanced); technical identifiers are those of the existing English text (not retyped); no script or test reads the history; no file of `dist/` changes.
- **Still to update**: `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md` (the translation plan of § 6.1 is finished: to be removed at the next handover).

### 10/11/2026: `CHANGELOG.md`: 1.2.0 and 1.1.0 sections translated into English (batch 1.9.9)

- **Requested by Klaatou**: continue the translation of the history, with the 1.2.0 and 1.1.0 sections.
- **Done**: the two sections (release entries and batches of 29/10/2026 to 01/11/2026, 1.0.1 to 1.1.8 and the entries before them) are now in English: the headings are translated; these entries already carried an English twin of each French bullet, so the French bullets are removed here (they stay in `CHANGELOG.fr.md`) and the English ones are kept as they are; the six "Test" lines that were only a file name and had no twin are kept, in the English form; in the two release entries, only the English GitHub release notes are kept and "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the note under the title now says that the sections from 1.0.0 down are still in French.
- **Check**: for each batch, the kept English bullets are the ones the language check (stop words, then reading) classifies as English; the one doubtful line (1.1.1) is the French twin of an English bullet and is removed; technical identifiers are those of the existing English text (not retyped); no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.0.0 down (1.0.0, then the v52 to v14 sections, to be decided with Klaatou); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: `CHANGELOG.md`: 1.4.0 and 1.3.0 sections translated into English (batch 1.9.8)

- **Requested by Klaatou**: continue the translation of the history, with the 1.4.0 and 1.3.0 sections.
- **Done**: the two sections (release entries and batches 1.2.1 to 1.3.5) are now in English: the headings are translated; these entries already carried an English twin of each French bullet, so the French bullets are removed here (they stay in `CHANGELOG.fr.md`) and the English ones are kept as they are; in the two release entries, only the English GitHub release notes are kept and "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the note under the title now says that the sections from 1.2.0 down are still in French.
- **Check**: for each batch, the number of kept English bullets equals the number of removed French bullets; technical identifiers are those of the existing English text (not retyped); no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.2.0 down (1.2.0, 1.1.0, 1.0.0, then the v52 to v14 sections, to be decided with Klaatou); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: `CHANGELOG.md`: 1.5.1 and 1.5.0 sections translated into English (batch 1.9.7)

- **Requested by Klaatou**: continue the translation of the history, with the 1.5.1 and 1.5.0 sections.
- **Done**: the two sections (release entries and batches 1.4.1 to 1.4.13) are now in English: the headings are translated; these entries already carried an English twin of each French bullet, so the French bullets are removed here (they stay in `CHANGELOG.fr.md`) and the English ones are kept as they are; in the two release entries, only the English GitHub release notes are kept and "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the note under the title now says that the sections from 1.4.0 down are still in French.
- **Check**: for each batch, the number of kept English bullets equals the number of removed French bullets; technical identifiers are those of the existing English text (not retyped); no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.4.0 down (1.4.0, 1.3.0, 1.2.0, 1.1.0, 1.0.0, then the v52 to v14 sections, to be decided with Klaatou); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: `CHANGELOG.md`: 1.6.0 section translated into English (batch 1.9.6)

- **Requested by Klaatou**: continue the translation of the history, with the 1.6.0 section.
- **Done**: the whole 1.6.0 section (release entry and batches 1.5.2 to 1.5.4) translated; in the release entry, "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the English notes of the GitHub release and the English "Fixed" bullets, already in English, are kept as they are; the note under the title now says that the sections from 1.5.1 down are still in French. Messages printed by the tools and labels of the interface that are quoted stay in their language, followed by a translation in parentheses.
- **Check**: each translation re-read against the French text; technical identifiers (options, files, tests, `file:line`) identical in both languages; no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.5.1 down (1.5.1, 1.5.0, 1.4.0, and so on); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: `CHANGELOG.md`: 1.7.0 section translated into English (batch 1.9.5)

- **Requested by Klaatou**: continue the translation of the history, with the 1.7.0 section.
- **Done**: the whole 1.7.0 section (release entry and batches 1.6.1 to 1.6.19, with the entries of 05/11/2026 to 07/11/2026) translated; in the release entry, only the English GitHub release notes are kept (the French ones stay in `CHANGELOG.fr.md`) and "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the note under the title now says that the sections from 1.6.0 down are still in French. Messages printed by the tools and labels of the interface that are quoted stay in their language, followed by a translation in parentheses.
- **Check**: each translation re-read against the French text; technical identifiers (options, files, tests, `file:line`) compared between the two languages; no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.6.0 down (1.6.0, 1.5.1 and 1.5.0, 1.4.0, and so on); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: documents: convoar does not recover PBR materials (batch 1.9.4)

- **Requested by Klaatou**: say in the documents that, given convoar's age, no PBR material is recovered for the moment, and say whether going further can be considered.
- **Done, in French and in English**: manual § 3: new note "Limitation: PBR materials" (convoar dates from May 2022; according to a reading of its code it does not read PBR materials; not measured; lead: read them from the OAR in `oar2glb.py`; nothing decided); one sentence in `README.md` and `README.fr.md`. No code changes (`dist\` identical).
- **Basis** (reading of code, no measurement): `convoar/convoar.csproj:11` (.NET Framework 4.8), last commit of convoar on 26/05/2022, no handling of PBR or glTF materials in its code; in OpenSim, the face's material reference is in the `ExtraParams` parameter `0x80` (`PrimitiveBaseShape.cs:1094`, `:1367-1383`), the material assets are written as `*_prmat.dat` (`ArchiveConstants.cs:129`), the per-face overrides as `<MatOvrd>` (`SceneObjectSerializer.cs:622`, `:1886`); `oar_scan` reads none of these (`oar2glb.py:418`, `:459`).
- **Not tested**: any real OAR with PBR (none available); the real output of convoar on PBR.
- **Check**: `python verif_trad.py` on the manual pair; no new error on the README pair.
- **Still to update**: `REPRISE.md` (note the subject at the next handover); translation of the sections from 1.7.0 down; `REGLES.md` (rules 15 and 16).

### 10/11/2026: `CHANGELOG.md`: 1.8.0 section translated into English (batch 1.9.3)

- **Requested by Klaatou**: continue the translation of the history, with the 1.8.0 section.
- **Done**: the whole 1.8.0 section (release entry and batches 1.7.1 to 1.7.22, with the entries of 07/11/2026 and 08/11/2026) translated; in the release entry, only the English GitHub release notes are kept (the French ones stay in `CHANGELOG.fr.md`) and "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the note under the title now says that the sections from 1.7.0 down are still in French. Messages printed by the tools and labels of the interface that are quoted stay in their language, followed by a translation in parentheses.
- **Check**: each translation re-read against the French text; technical identifiers (options, files, tests, `file:line`) identical in both languages; no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.7.0 down (1.7.0, 1.6.0, 1.5.1 and 1.5.0, 1.4.0, and so on); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: `CHANGELOG.md` translated into English: header and 1.9.0 section (batch 1.9.2)

- **Reported by Klaatou**: after batch 1.9.1, `CHANGELOG.md` still had a French title, French headings and a French 1.9.0 section, which makes no sense for an English-speaking reader.
- **Done**: title, introduction and "Unreleased" heading in English; the whole 1.9.0 section (release entry and batches 1.8.1 to 1.8.18) translated; in the release entry, only the English GitHub release notes are kept (the French ones stay in `CHANGELOG.fr.md`) and the phrase "decided by Klaatou" is removed (here and in `CHANGELOG.fr.md`); the batch 1.9.1 entry below is reworded in the same style. A note under the title says that the sections from 1.8.0 down are still in French; the next batches translate them, newest first (1.8.0, 1.7.0, 1.6.0, 1.5.1 and 1.5.0, 1.4.0 and so on), and the note is removed when the last one is done.
- **Check**: each translation re-read against the French text; technical identifiers (options, files, tests, `file:line`) identical in both languages; no script or test reads the history; no file of `dist/` changes.
- **Still to update**: translation of the sections from 1.8.0 down; `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

### 10/11/2026: `CHANGELOG.fr.md` created, `CHANGELOG.md` becomes the English version (batch 1.9.1)

- **Requested by Klaatou**: the version history must be readable in French and in English; decided: two files, like `README.md` and `README.fr.md`.
- **Done**: `CHANGELOG.fr.md` (copy of the history as it was, with a link to the English version). `CHANGELOG.md` becomes the English version: translated piece by piece, the 1.9.0 section first (batch 1.9.2), then 1.8.0, 1.7.0 and the following ones; until then the sections not yet translated stay in French. New entries are written in both files, with the same title and the same technical identifiers. The French documents that point to the history (manual, overview, index, `README.fr.md`, JSON reference) now point to `CHANGELOG.fr.md`; `HISTORIQUE.md` keeps `CHANGELOG.md` (names of the time). `verif_trad.py` treats `CHANGELOG.md` (quoted by an English document) and `CHANGELOG.fr.md` (quoted by its French counterpart) as the same name.
- **Checked**: no script or test reads the history; no file of `dist/` changes.
- **Still to update**: the translation of `CHANGELOG.md` (next batches); `REGLES.md` (rules 15 and 16: one entry in each of the two files); `REPRISE.md`.

## 1.9.0 (10/11/2026)

### 10/11/2026: release 1.9.0: blinking Walk button, Discord link in Help, no more black screen on tiled regions, convoar supplied, launcher examples list

- **Release**: 1.9.0 (10/11/2026) gathers batches 1.8.1 to 1.8.18 (described below, in this same section). New since 1.8.0: **(1)** in the global view, the "Walk (P)" button blinks after 8 s without action (black and white, never colour alone; it stops at the slightest action, and for good after a first walk); **(2)** link to the Discord server in the Help window; **(3)** opening a tiled region with a `#spawn=` or `#pos=` link: no more black screen, the global view stays visible while the ground loads; **(4)** convoar supplied in `dist\convoar\` (Windows only; copy of the `dist` folder of its repository, without the `*.pdb` files and `NLog.xml`, licences included), found by `oar2glb.py` by itself; convoar's address corrected in the READMEs, the manuals and the tool; **(5)** `web3d_gui.py`: a list of basic-use examples for every tool (it fills the fields); **(6)** `python build.py` regenerates `docs/REFERENCE_OPTIONS.md`; root of the repository tidied (`deploy\` folder); tests fixed under Windows. Documents up to date (manual § 3.9, § 7.63, § 7.64, simple procedures § 11, `DEVELOPMENT.md`). **Version numbers per built file**: `index.html`, `glb2html.py`, `glb-viewer.html` 1.8.6; `carte.html` 1.8.5; `oar2glb.py` 1.8.11; `web3d_gui.py` 1.8.17; unchanged: `glb2tiles.py` 1.4.10, `extraire_batiments.py` 1.6.3, `iar2oar.py` 1.6.4, `diag_carte.py` 1.7.7, `presence_server.py` 1.6.19 (no `scp` to the VM). **Tried by Klaatou under Windows**: the launcher and its examples list, a small conversion with the slimmed-down convoar. **Not tried**: Edge, Safari, the launcher on macOS and on Linux with a real display, the "Houses" region loading without a black screen.
- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py` after `VERSION` is set to 1.9.0):

  > The two packages contain the new `index.html` and `carte.html` (and the `region-simple` readme has the corrected convoar address). If you already have one, copy only `index.html` and `carte.html` into your folder: do not unzip over it, that would overwrite your config, zones and images. See docs/en/SIMPLE_PROCEDURES.md section 10.
  >
  > **Release** 1.9.0. New:
  > - in the global view, the "Walk (P)" button blinks after a few seconds without action (it stops at the first action, and for good after a first walk);
  > - the Help window links to the Discord server;
  > - opening a tiled region with a `#spawn=` or `#pos=` link no longer shows a black screen: the global view stays visible while the ground loads;
  > - convoar is now supplied in `dist/convoar/` (Windows only; copy of the `dist` folder of its repository, without debug symbols, licences included) and `oar2glb.py` finds it by itself; its address is corrected in the READMEs and manuals;
  > - `web3d_gui.py` (graphical launcher): a list of basic-use examples for every tool; choosing one fills the fields;
  > - `python build.py` regenerates `docs/REFERENCE_OPTIONS.md`; the repository root is tidied (`deploy/` folder); tests fixed under Windows;
  > - documentation: manual sections 3.9, 7.63 and 7.64, simple procedures section 11, `DEVELOPMENT.md`.
  >
  > Tested on Windows by Klaatou: the graphical launcher and its examples list, a small conversion with the supplied convoar. The page changes were tested in Chromium under Linux. Not tried: Edge, Safari, the graphical launcher on macOS and on Linux with a real display.

### 10/11/2026: documents: the launcher's examples list (batch 1.8.18)

- **Requested by Klaatou**: bring the documents up to date (rule 16) after batch 1.8.17.
- **Done, in French and in English**: manual § 3.9 (the "Examples" list: what it offers, that it clears and then fills the fields, that it launches nothing, its behaviour during a launch and when the tool is changed, the `EXEMPLES` table, the message shown for an example that does not match the installed tool; "Tried" and "Not tried" lines: the examples list has not been tried under Windows), the tool's row in the § 3 table and the "Additions of 1.8.x" row; `SIMPLE_PROCEDURES.md` § 11 (one sentence); `HISTORIQUE.md` and `HISTORY.md`: batches 1.8.17 and 1.8.18. No code changes (`dist\` identical, and `VERSIONS.json` too).
- **Check**: `python verif_trad.py` on the three modified pairs: 0 errors, same warnings as before.
- **Still to update**: `REPRISE.md` (to be redone at the end of the conversation).

### 10/11/2026: examples list of basic uses in the graphical launcher (batch 1.8.17)

- **Requested by Klaatou**: review the graphical launcher; for each tool, examples of basic uses.
- **Finding**: the tools already have an "Examples" block in their help (`py.*.epilog`), but the launcher only read the options: those examples were visible only with `--help`, and written for the console.
- **Done** (`web3d_gui.py`): an "Examples" list under the tool choice. Choosing an example clears the fields and then fills them; the equivalent command is updated; the help says to replace the example names (files, address, key) with your own; nothing launches by itself. The list is inactive during a launch and goes back to its prompt when the tool is changed. `EXEMPLES` table: 5 examples for `glb2html`, 4 for `glb2tiles`, 4 for `oar2glb`, 6 for `extraire_batiments`, 4 for `iar2oar`, 2 for `diag_carte`; titles in `src/i18n` (`py.gui.ex.*`, French and English), arguments written as in a console (example names `Atoll.glb`, `ADRESSE`, `MA_CLE`). Function `lire_exemple` (the inverse of `construire`, no window); an example that does not match the options of the installed tool shows a message instead of crashing.
- **Test** (`tests/gui.py`): every example of every tool is accepted by the tool's real parser and has a title in French and in English; `lire_exemple` then `construire` give back the same parse as the example; with a window: choosing each example of the six tools gives the equivalent command, clears what was typed before and leaves no field marked "!". No tool is modified (only `dist\web3d_gui.py` changes).
- **Still to update** (rule 16, to be done when Klaatou validates): manual § 3.9 and procedures § 11 (the examples list), `HISTORIQUE.md`, `HISTORY.md`; `REPRISE.md`.

### 10/11/2026: documents up to date for 1.8.x (batch 1.8.16)

- **Requested by Klaatou**: bring the documents up to date (rule 16) after batches 1.8.1 to 1.8.15.
- **Done, in French and in English**: manual: new § 7.63 (the blinking "Walk (P)" button) and § 7.64 (Discord link in the Help window), a sentence on the end of the black background on tiles in § 8.6, "Additions of 1.8.x" row of the table of novelties; `PROCEDURES.md`: convoar supplied (§ 1.1) and the "Black page with `#spawn=…`" row of the troubleshooting table; `SIMPLE_PROCEDURES.md`: no more `--convoar` option in the example; `DEVELOPMENT.md`: `build.py` regenerates the options reference, `dist/convoar/` (not built, `-text`, `convoar_inv.*` ignored), tests added, rules for tests under Windows (`PYTHONIOENCODING`, closed input, output read during the test); `OVERVIEW.md`: `deploy/` and `dist/convoar/`; `HISTORY.md`: batches 1.8.1 to 1.8.16. No code changes (`dist\` identical).
- **Check**: `python verif_trad.py` on the five modified pairs (0 errors required).
- **Still to update**: `REPRISE.md` (to be redone at the end of the conversation).

### 10/11/2026: `tests/compress.py` shows gltfpack's error on failure (batch 1.8.15)

- **Reported by Klaatou** (Windows): five checks of `tests/compress.py` fail; the compression of the first tile (`T_1_0_0.glb`) gives a gltfpack error whose message, cut at 400 characters by the test, ends with "sync.c, line 76"; the other tiles are compressed. The other four failures follow from it (file not compressed, not skipped on the rerun).
- **Cause not established**: the test passes here (Linux, gltfpack through `npx`); nothing in `glb2tiles.py` has changed since 1.4.10, and the only change to this test, in the previous batches (1.8.12), is `PYTHONIOENCODING=utf-8` for the `glb2tiles.py` program itself. Unverified hypothesis: the first tile's error comes from the first launch of gltfpack (installation through `npx`); only a second attempt or the full message will tell. **Done**: on failure, the test prints the "erreur, original laissé intact" ("error, original left untouched") lines in full. No blind fix.

### 10/11/2026: `tests/console.py` reads the server's output during the test (batch 1.8.14)

- **Reported by Klaatou** (Windows): "aide" (help) recognised 2 times out of 6 and 3 version lines out of 9; the end of the output (shown by batch 1.8.13) showed the help and then a single version line.
- **Cause**: the test only opened the server's output at the end (`communicate()`). A Windows pipe holds only 4 KB, the help takes about 2: after two helps, the server blocks in its `print` and processes nothing more. Under Linux the pipe holds 64 KB, hence no failure here. **Reproduced here** by reducing the pipe to 4 KB: 2 helps out of 6 and 3 version lines out of 9, as on Klaatou's machine; with the output read continuously: 6 out of 6 and 9 out of 9. The server has no defect (a real terminal reads its output).
- **Done**: a reading thread in `session()` (like `tests/v48.py` and `tests/v51.py`, which already do it). **Tested in both directions**: with the pipe reduced to 4 KB, the test failed before and passes after. `tests/ipv6.py` and `tests/oublier.py` write the output to a file: not concerned. **Not tested**: Windows itself.

### 10/11/2026: `correctifs_v52` no longer hangs under Windows; `console.py` shows its output on failure (batch 1.8.13)

- **Reported by Klaatou** (Windows): `tests/correctifs_v52.py` freezes until he presses Enter; `tests/console.py` fails ("aide" recognised 2 times out of 6, and 2 version lines instead of 9).
- **Cause of the hang**: the test launches `oar2glb.py --help` without `--nopause` and without closing the input; in a console, `oar2glb.py` waits for Enter at the end of the program, even after `--help` (`oar2glb.py:1835`, `sys.stdin.isatty()`). Without a console (sandbox) nothing blocks. Done: `stdin=subprocess.DEVNULL` for this call; the other tests that launch a tool with `--help` already close the input. The tool's behaviour does not change ("useless pause after `--help`" remains an undecided idea).
- **`console.py`, cause not established**: the test passes here (Linux) and the console reading (`console_loop`, `for line in sys.stdin`) contains nothing specific to Windows; the most plausible hypothesis is that the server does not process all the lines before the test stops it, but nothing proves it. **Done**: on failure, the test now prints the end of the server's output and the number of version lines obtained, to settle it at the next try under Windows. No blind fix.

### 10/11/2026: three tests read the processes' output as UTF-8 under Windows (batch 1.8.12)

- **Reported by Klaatou** (Windows): `tests/correctifs_v52.py` fails ("avertissement : null sans guillemets, ignore", unreadable accents: "r�ateurs").
- **Cause**: same defect as batch 1.8.10. The presence server writes into a pipe in cp1252 under Windows, and the test decodes its output as UTF-8 (`decode("utf-8")`) before looking for accented text. Reproduced here with `PYTHONIOENCODING=cp1252`, **before** the convoar batch too: it has nothing to do with it.
- **Class of the defect** (rule 7): all the tests that explicitly decode as UTF-8 the output of a child process and look for accented text in it, without forcing `PYTHONIOENCODING`: `tests/correctifs_v52.py`, `tests/console.py` and `tests/compress.py` (the others already do it, or read in text mode with the local encoding, hence consistently).
- **Done**: these three tests launch their child processes with `PYTHONIOENCODING=utf-8`. No tool code changes. **Tested in both directions**: with the output in cp1252, the three failed before and pass after; with the output in UTF-8, they pass. **Not tested**: Windows itself.

### 10/11/2026: convoar supplied in the repository, `dist\convoar\`; convoar's address corrected (batch 1.8.11)

- **Requested by Klaatou**: have convoar with Web_3d, like three.js, rather than downloading it by hand; decision: copy the folder into the repository (no automatic download).
- **Verified** (clone of `Misterblue/convoar`): `convoar.exe` is in the **`dist`** folder, not in `bin` (only 25 DLLs): the address `.../tree/master/bin` was wrong in `oar2glb.py` (`CONVOAR_URL`), the two READMEs, the two manuals, the `region-simple` package's `readme.html` and the `correctifs_v52` test; it becomes `.../tree/master/dist` everywhere. `dist`: 148 files, 19.6 MB; copy without `*.pdb` (15 files, debug symbols) and `NLog.xml` (NLog's documentation, not a configuration): 132 files, about 11 MB, 3.7 MB compressed. Last commit of convoar: `be7abbedc0d7d295a76800b2fe2e1fc9a58a7934` (26/05/2022, version 2.0.6), Apache 2.0 licence.
- **Done**: `dist\convoar\` (supplied as a zip, unpacked into `dist\`; `LICENSE`, `THIRDPARTYLICENSES\`, `ORIGINE.txt`, `SHA256SUMS.txt` with the hash of each file); `oar2glb.py` looks for convoar in this order: `--convoar`, the `CONVOAR` variable, `convoar` in the PATH, `convoar\convoar.exe` next to it, `convoar.exe` next to it (old location, still accepted), and names `convoar\convoar.exe` if it finds none (`default_convoar()`); help and error texts, READMEs, manuals, `GUIDE.md` § 1.2, the package's `readme.html`: convoar is supplied, the address is the source's; `.gitattributes`: `dist/convoar/** -text` (git does not touch line endings: otherwise the hashes no longer match); `.gitignore`: `dist/convoar/convoar_inv.*` (launcher that `oar2glb.py` builds at the first conversion); `tests/dist_a_jour.py` ignores `dist/convoar/` (supplied copy, not built); `THIRD-PARTY.md`.
- **Licences**: convoar is under Apache 2.0; its components under three-clause BSD licences (OpenSimulator, libopenmetaverse, Radegast, LookingGlass, Intel) or Apache 2.0 (InWorldz.PrimExporter): the texts supplied by convoar are copied into `dist\convoar\THIRDPARTYLICENSES\`. **Not verified**: the licences of the components that convoar ships without any licence (NLog, Mono.Addins, Nini, log4net, SmartThreadPool, nunit, openjpeg, zlib.net, `System.*`). No `NOTICE` in convoar. No LGPL library in `dist`.
- **Test**: new `tests/convoar_dist.py` (SHA-256 manifest, content, search order of `default_convoar()`, git attributes); `tests/correctifs_v52.py` adapted (isolated copy of `oar2glb.py`). **Not tested**: convoar itself (no Windows or .NET in the sandbox): **to be tried by Klaatou with a small conversion before committing**; removing `*.pdb` and `NLog.xml` changes nothing at run time in .NET, but this has not been tried. The 3.7 MB compressed enter the public history for ever.

### 10/11/2026: `build.py` and `tests/build_reference.py`: processes' output read as UTF-8 under Windows (batch 1.8.10)

- **Reported by Klaatou** (Windows): two checks of `tests/build_reference.py` fail ("relance sans changement" (rerun without change), "date seule différente" (only the date differs)); the console shows "� jour (inchang�)".
- **Cause** (reproduced here with `PYTHONIOENCODING=cp1252`): under Windows, a Python process whose output goes into a pipe writes in the system code page (cp1252), while the test read this output as UTF-8: "à jour (inchangé)" became unreadable and was not recognised. `build.py` read the output of `gen_reference.py` (`[manque]` lines) in the same way. The written file, for its part, was correct (UTF-8).
- **Done**: `build.py` and the test launch their child processes with `PYTHONIOENCODING=utf-8`. **Tested in both directions**: with the output in cp1252 and then in UTF-8, the whole test passes (it failed in cp1252 before). **Not tested**: Windows itself (to be run again on Klaatou's machine).

### 10/11/2026: `build.py` regenerates `docs/REFERENCE_OPTIONS.md` (batch 1.8.9)

- **Requested by Klaatou**: have `gen_reference.py` launched automatically by the build, instead of a manual step that must not be forgotten.
- **Done** (`build.py`): at the end of the build, when the output is the real `dist\`, the options reference is regenerated from the freshly built `dist\` ("[OK] docs/REFERENCE_OPTIONS.md : refait" (regenerated)) and rewritten only if its content changes apart from the "Générée le jj/mm/aaaa" (generated on) line (otherwise "à jour (inchangé)" (up to date, unchanged): no modification every day). Written in bytes, LF everywhere. With `--out` other than `dist\`: nothing is written, like `VERSIONS.json` (so `tests/dist_a_jour.py` changes nothing). An option without a description is reported (`[manque]`, "missing") without stopping the build; a failure of the generation (for example `websockets` missing to read `presence_server.py`) gives a warning, not an error. About 1.5 s more (measured). `python gen_reference.py` remains usable by hand. `git add -A` takes the file with the batch.
- **Test**: new `tests/build_reference.py` (copy of the repository in a temporary folder: missing file recreated, rerun without change, date-only difference not rewritten, different content rewritten, `--out` without writing). **Sandbox warning**: Python 3.12 produces a slightly different text from Klaatou's; the verification builds rewrite the file, which is never delivered from the sandbox. Manuals `MANUEL.md` § 7.50 and `MANUAL.md`: one sentence corrected.

### 10/11/2026: `REFERENCE_OPTIONS.md` moved into `docs\` (batch 1.8.8)

- **Requested by Klaatou**: put `REFERENCE_OPTIONS.md` (a generated, bilingual file) with the documents.
- **Done**: the file goes to `docs\REFERENCE_OPTIONS.md` (`git mv`). `gen_reference.py` now writes it there by default (docstring, help of `--output` and default output); `tests/doc_options.py` and `tests/samples.py` look for it there; the mentions in the two READMEs, the manuals, guides, indexes, overviews, procedures and the `region-simple` package's `readme.html` give the new path (`docs/REFERENCE_OPTIONS.md`). The content of the file does not change. The old mentions in the history (`CHANGELOG.md`, `HISTORIQUE.md`, `HISTORY.md`) are left as they are.
- **Still to update**: `REPRISE.md` and `REPRISE_ARCHIVE.md` still cite the file at the root (to be corrected at the next handover, rule 23). The `region-simple.zip` and `galerie-photos.zip` packages only contain the new path after the next build (`fabriquer_paquets.py`).

### 10/11/2026: tidying the repository root (batch 1.8.7)

- **Requested by Klaatou**: clean up the repository. Result: nothing to delete (every file is cited by the code, the tests or the documents).
- **Done**: `lance_presence.sh` and `web3d-presence.service` moved into `deploy\` (templates for the VM: no test cites them, the documents only give their names); `ETUDE_MEGAREGION.md` moved into `docs\fr\`; mentions corrected in `docs/fr/VUE_ENSEMBLE.md` and `docs/en/OVERVIEW.md`. No code changes (`dist\` identical).
- **Left at the root**: `README.md`, `README.fr.md`, `LICENSE`, `THIRD-PARTY.md`, `CHANGELOG.md`, `VERSION`, `VERSIONS.json`, `build.py` (cited everywhere), `REPRISE.md` and `REPRISE_ARCHIVE.md` (rule 1 of `REGLES.md`), `REFERENCE_OPTIONS.md` (generated file, read at the root by `tests/doc_options.py`). `gen_reference.py`, `verif_trad.py` and `fabriquer_paquets.py` do not move: each computes its root from its own location, four tests refer to them and about forty lines of documents give their commands; a `dev\` folder remains possible, in a separate batch.
- **Still to update**: `REPRISE.md` still cites `ETUDE_MEGAREGION.md` at the root (to be corrected at the next handover, rule 23).

### 10/11/2026: arriving through a link (`#spawn=`) on a tiled region: no more black screen, the global view stays visible (batch 1.8.6)

- **Reported by Klaatou**: with a `#spawn=default` link, the window stays black with "Chargement du sol… N s" (Loading the ground… N s) during the whole loading of a large region (Houses); from the global view, the region is visible.
- **Cause** (reproduced in Chromium, region of 16 tiles, tiles retained): `template.html` put the black `#fade` background on as soon as the page opened when the link asks for an arrival; it was only removed after `viewer.loadBuffer`, which waits for the arrival tile (15 s at most, `core.js`). Measurement: overview ready at 4.7 s, black screen (94 % of dark pixels) until the tile arrives.
- **Done** (`src/template.html`): tiled region: no more black background at startup through a link; the global view, then the overview as soon as it is ready, stay visible under the "Chargement du sol… n/m tuiles prêtes · N s" (Loading the ground… n/m tiles ready · N s) frame, as from the global view. The walk still starts as soon as the tile is ready; the switch to the avatar is clean, as with the P key. Single-GLB region: black fade unchanged. The loading time does not change, only the display changes. **Decision of v33 modified** ("never a black screen without text": the text stays, the black disappears for tiles).
- **Tests**: new `tests/demarrage_lien.py` (tiles: no black, text, walk when the tiles arrive; single GLB: black kept); `tests/v33.py`: five lines adapted (black is no longer expected for tiles). **Not tested**: Edge, Windows, the real Houses region.

### 10/11/2026: the "Walk (P)" button blinks in the global view, Discord link in Help (batch 1.8.5)

- **Requested by Klaatou**: show visibly, in the global view, that P has to be pressed to switch to walking; Discord link in the Help window (decision expected from § 6.1 of `REPRISE.md`: yes).
- **Done** (`src/template.html`): in the global view, after 8 s without action (mouse, wheel, keyboard, touch), the Walk button blinks (class `pulse`, background and text alternating black/white, 1.2 s per cycle: no dependence on colour, fewer than 3 flashes per second). The slightest action stops it; 8 s of inactivity start it again; once in walk mode, it no longer blinks until the page is reloaded; the model's loading time does not count. If the system asks for reduced motion: no blinking, thick border. The 8 s delay is an estimate (constant `IDLE`). The label stays "Promenade (P)" (Walk (P)). A "Discord (questions, aide, nouveautés)" (questions, help, news) link added under "Aide des visiteurs" (visitors' help) in the Help window (`page.help.discord`, French and English), same address as the READMEs.
- **Test**: `tests/bouton_promenade.py` (delay, black/white alternation, stop on action, restart, stop after the walk, reduced motion, Discord link in French and in English). **Not tested**: Edge, Windows, a real touch screen (the bar is hidden there).
- **Note**: the two commits of 10/11/2026 ("Where to start?" sections in `README.md` and "Getting Started" in `README.fr.md`, made by Klaatou on GitHub) touch no code.

### 08/11/2026: `REPRISE.md`: rule 25 is already up to date (batch 1.8.4)

- **Error corrected**: `REPRISE.md` (batch 1.8.3) said that Klaatou had to update rule 25 of `REGLES.md`; the Project's `REGLES.md` already contains "plus NightshadeCeres (accord du 08/11/2026)" (plus NightshadeCeres, agreement of 08/11/2026). § 5 now says so, and the matching bullet of § 6.1 is removed. Documents only; no file of `dist/` changes.

### 08/11/2026: `REPRISE.md` up to date and lighter, appendix in `REPRISE_ARCHIVE.md` (batch 1.8.3)

- **Requested by Klaatou**: move to a new conversation with an up-to-date `REPRISE.md` (rules 22 and 23); lighten the file (116 KB).
- **Done**: `REPRISE.md` (69 KB): header rewritten (state after 1.8.0, numbers per file, list of batches 1.7.12 to 1.8.3), § 2.1 and § 6 rewritten, decisions and pitfalls of 08/11/2026 added (convoar kept, graphical launcher, Discord, exception to rule 25, release 1.8.0; sandbox commands and pitfalls); § 1, 2.2, 2.3, 3, 4, 5 and 7 kept as they were (four small updates: sections 2.2 and 3). Everything that left the file (old header, old § 2.1, old § 6.1 to 6.2) is taken up **word for word** in the appendix of `REPRISE_ARCHIVE.md` (192 KB): no line is lost, except one bullet of § 2.2 modified in place (presence VM version).
- **Check**: no mention of colour blindness and no personal names in the file (the only proper name added is the macOS tester's, with his agreement).

### 08/11/2026: `web3d_gui.py`: clearer command label (batch 1.8.2)

- **Reported by Klaatou**: "Commande (à taper dans le dossier de l'outil)" (Command (to type in the tool's folder)) suggests that the command has to be typed; some users will not see the Run button.
- **Done**: the label becomes "Commande équivalente (à titre d'information : le bouton Lancer l'exécute pour vous)" (English: "Equivalent command (for information: the Run button runs it for you):"). Text only (`py.gui.command`), in French and in English; no code changes.
- **Not tested**: the look of the window under Windows (the line is longer than before).

### 08/11/2026: `tests/gui.py`: no more Tcl message "application has been destroyed" (batch 1.8.1)

- **Reported by Klaatou** (Windows): when running `tests/gui.py`, Tcl writes "can't invoke "event" command: application has been destroyed" (`ttk::ThemeChanged` procedure); the test nevertheless ends with "tout est passé" (all passed).
- **Probable cause** (not reproduced here: Tk 8.6.14 under Linux writes nothing): the test opened a first Tk window to check that a display exists, destroyed it at once, then opened the launcher's window; a theme task left pending for the first one then ran, its window already destroyed.
- **Done**: there is no first window any more: the test creates the launcher's window directly. Without a display (Tcl error mentioning "display"), it skips the window part as before; any other error of the window is raised again, not mistaken for the absence of a display. No file of `dist/` changes.
- **Test**: without a display: `[IGNORE]` and code 0; with a display: the 55 checks; a deliberate fault (unknown option given to a widget) makes the test fail instead of being ignored. **Not tested**: under Windows (disappearance of the message).

## 1.8.0 (08/11/2026)

### 08/11/2026: release 1.8.0: graphical launcher and Windows shortcuts, `diag_carte.py`, READMEs and documents rewritten

- **Release**: 1.8.0 (08/11/2026) gathers batches 1.7.1 to 1.7.22 (described below, in this same section). New since 1.7.0: **(1)** `web3d_gui.py`, a graphical launcher for the six tools (`glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`): tool list, one line per option read from the tool itself, help for each option, command line, launch and output, repeatable options, `--tool`, File and Folder buttons; **(2)** `--shortcuts` creates Windows shortcuts on the desktop (one for the window, one per tool) with the project icon; `--dry-run`, `--remove-shortcuts`, `--shortcuts-folder`; **(3)** `diag_carte.py` enters `tools` and `dist`: it tells you why the map shows no nicknames; **(4)** READMEs rewritten (introduction, glossary, SVG diagrams, features) with a link to the Discord server; **(5)** documents: manual § 3.9 and § 9.22, simple procedures § 11, `DEVELOPMENT.md` § 6, `INDEX.md`, histories, shortcuts image; **(6)** tests: `gui.py`, `diag_carte.py` and `readme_liens.py` are new; `v32`, `v37`, `textes_outils` and `tools_lang` fixed (waiting for a condition, closed input, Windows language); **(7)** the macOS tester's name (NightshadeCeres, with his agreement) in the documents. **Unchanged since 1.7.0**: the page, the viewer, `glb2html.py`, `glb2tiles.py`, `oar2glb.py`, `extraire_batiments.py`, `iar2oar.py`, the presence server (1.6.19) and the two packages (their zips only write "Web_3d 1.8.0" in `VERSION.txt`).
- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py` after `VERSION` is set to 1.8.0):

  > The two packages are unchanged since 1.7.0 (only the version written in their `VERSION.txt` changes): if you already have one, there is nothing to update. If you do update, do not unzip over your folder: it would overwrite your config, zones and images. See docs/en/SIMPLE_PROCEDURES.md section 10.
  >
  > **Release** 1.8.0. New:
  > - `web3d_gui.py`: a graphical launcher for the tools (`glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`): choose the tool in a list, fill in the options (the help of each option shows under the pointer), see the resulting command, run it and read its output; `--tool NAME` opens it on one tool;
  > - `python web3d_gui.py --shortcuts` creates Windows shortcuts on the desktop (one for the window, one per tool) with the Web_3d icon; `--dry-run` shows what would be done, `--remove-shortcuts` removes them;
  > - `diag_carte.py`: tells you why the world map shows no nicknames (it queries the presence server with and without the key);
  > - the READMEs are rewritten (introduction, glossary, diagrams, features) and link to the Discord server;
  > - documentation: manual sections 3.9 (graphical launcher) and 9.22 (map nicknames), simple procedures section 11, `INDEX.md`;
  > - the page, the viewer, the other tools, the presence server and the packages are unchanged since 1.7.0.
  >
  > Tested on Windows by Klaatou: the graphical launcher, the tool list, the file and folder pickers and the shortcuts. Reported earlier by NightshadeCeres: the macOS launcher and the region display work on macOS Ventura 13.7.8 with Firefox 159.0.1. Not tried: the graphical launcher on macOS and Linux, Safari.

### 08/11/2026: `web3d_gui.py`: File and Folder buttons on the output fields (batch 1.7.22)

- **Finding** (while answering Klaatou, who found that the pickers worked well): the **output** fields did not have the File… and Folder… buttons: `-o` of `glb2html.py`, `--output` of `glb2tiles.py` and `oar2glb.py`, `-o` of `extraire_batiments.py`, and `--convoar` of `oar2glb.py`. **Cause**: the launcher recognises a path by its type, its metavar or its name (`DEST_CHEMIN`), and the internal name of these options (`output`, `sortie`, `convoar`) was not in it.
- **Done**: `output`, `sortie` and `convoar` added to `DEST_CHEMIN`. The buttons offer both a file and a folder, because several of these fields accept either (`-o` of `glb2html.py`: ".html file, or folder") or a folder (`glb2tiles.py`, `extraire_batiments.py`).
- **Test**: `tests/gui.py`: eleven file or folder fields (inputs, outputs, `convoar`) must have the buttons; a deliberate fault (removing `sortie`) is detected.

### 08/11/2026: documents of the graphical launcher, shortcuts image, new Discord link (batch 1.7.21)

- **Requested by Klaatou**: document the graphical launcher; add its shortcuts image; put the Discord link where it is useful; new Discord invitation without expiry (the old one is replaced).
- **Done**: manual § 3.9 (launcher `web3d_gui.py`: tools, window, fields to correct, default values, shortcuts, trials), row in the § 2 table, § 7.50, "Additions of 1.7" row of the appendix, in French and in English; `PROCEDURES_SIMPLES.md` § 11 (French and English); `INDEX.md`: two lines (window and shortcuts, asking a question); `README.md` and `README.fr.md`: `web3d_gui.py` row of the table of built files and the new Discord link; `VUE_ENSEMBLE.md` and `OVERVIEW.md`: version 1.7.21, `web3d_gui.py`, trials, Discord link; `HISTORIQUE.md` and `HISTORY.md`: rows for batches 1.7.13 to 1.7.21; new image `docs/images/raccourcis.png` (Klaatou's capture: the seven shortcuts on the Windows desktop).
- **Not done**: the Discord link in the page's Help window (a code change, to be decided); `REPRISE.md` (delivered at the handover).

### 08/11/2026: link to the Discord server in the READMEs (batch 1.7.20)

- **Requested by Klaatou**: a link to his Discord server in the repository.
- **Done**: a line under the demo link, at the top of `README.md` and `README.fr.md` ("Questions, aide, nouvelles : rejoindre le serveur Discord" (Questions, help, news: join the Discord server) in the French one). The link is a public Discord invitation; it could not be opened here: if the invitation expires, the link stops working (Discord allows creating an invitation that never expires).

### 08/11/2026: shortcuts with the project icon, and `textes_outils` no longer hangs in a console (batch 1.7.19)

- **Requested by Klaatou**: the shortcuts created by `--shortcuts` (1.7.18) show Python's icon; they must have the project icon.
- **Done**: `$s.IconLocation` points to `favicon.ico` (next to `web3d_gui.py` in `dist/`, copied by `build.py`, otherwise in `src/`): it is exactly the 64 x 64 image of the "Made with Web_3d" icon (`src/credit.png`), in an `.ico` file of four sizes (16, 32, 48, 64). Without this file, the shortcuts keep Python's icon and the script says so. `--dry-run` states the icon chosen. For shortcuts already created: running `--shortcuts` again replaces them.
- **Test**: `tests/gui.py`: the icon is set before `Save` when it exists, and only in that case; `--dry-run` names it. **Not tested**: the display of the icon under Windows (Explorer's icon cache).
- **Reported by Klaatou**: `tests/textes_outils.py` stopped under Windows with `TimeoutExpired` (60 s) on `glb2tiles.py --help`, twice in a row. **Cause**: at the end of `glb2tiles.py` (and of `oar2glb.py`), the tool waits for Enter ("Entrée pour fermer", Enter to close) when the standard input is a console and `--nopause` is not given, **even after `--help`** (`glb2tiles.py` line 2249: the `SystemExit` of `--help` is caught, then the pause). The test launched the tool without closing its input: it inherited Klaatou's console. In the sandbox the input is not a console, hence green tests. **Reproduced** here with a pseudo-terminal as input: `glb2tiles.py --help` and `oar2glb.py --help` do not finish; with `--nopause` or a closed input, they finish in 0.1 s; `extraire_batiments.py`, `iar2oar.py`, `diag_carte.py`, `glb2html.py` and `web3d_gui.py` do not have this defect.
- **Done**: `tests/textes_outils.py` launches the tools with the input closed (`stdin=subprocess.DEVNULL`); the other tests that launch these two tools already close the input (`tools_lang.py`, `v37.py`) or pass `--nopause`. The tools are not modified (the pause is intended for windows opened by double-click).

### 08/11/2026: `web3d_gui.py`: Windows shortcuts (batch 1.7.18)

- **Requested by Klaatou**: shortcuts to launch the interface, from the desktop or elsewhere.
- **Done**: `python web3d_gui.py --shortcuts` creates seven shortcuts (`.lnk`): "Web_3d - lanceur" (the window) and one per tool (`--tool NOM`). They launch `pythonw.exe`, hence without a black console window; the program is the one that ran the script (if Python is moved or reinstalled, run `--shortcuts` again). `--dry-run` shows the plan without writing or deleting anything; `--remove-shortcuts` deletes those only; `--shortcuts-folder FOLDER` chooses another folder; without a folder, the desktop is asked from PowerShell (a OneDrive redirection is followed). The creation goes through a PowerShell script written in UTF-8 with BOM (accents in paths) and launched with `-ExecutionPolicy Bypass` for this single call only. Texts in French and English (`py.gui.*`).
- **Test**: `tests/gui.py`: plan of the shortcuts (one for the window, one per tool), PowerShell script (doubled apostrophe, quoted arguments), `--dry-run` (nothing written), clear refusal outside Windows, removal (only the shortcuts of `web3d_gui.py` go). Two deliberately introduced faults (apostrophe not doubled; deletion of any `.lnk`) are detected.
- **Not tested**: the real creation of the `.lnk` files (Windows only), the detection of the desktop, the behaviour when a group policy forbids PowerShell. **Not done**: Linux and macOS.

### 08/11/2026: `web3d_gui.py`: all the tools (batch 1.7.17)

- **Requested by Klaatou**: extend the graphical launcher to the other tools; reported by Klaatou: `--spectate` and `-o` showed no default value.
- **Done**: a "Tool" list at the top of the window: `glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte` (the options of each are read from the tool, no tool is modified); `--tool NOM` opens the window on one tool (useful for a shortcut). Repeatable option (`--exclude`, `--group`): a multi-line field, one line = one repetition of the option. File… and Folder… buttons also for the `oar`, `glb` and `iar` arguments. Changing tool is refused while a tool is running.
- **Default described in the help**: when an option has no numeric default but its help text talks about it, the line shows "défaut : voir l'aide" (default: see the help) (instead of nothing) and the help panel says "voir le texte ci-dessus" (see the text above). Cases: `--spectate` (active as soon as a `--presence-url` is given) and `-o` ("<name> - Offline.html" next to the `.glb`, and not the launch folder).
- **Test**: `tests/gui.py`: for each of the 6 tools, each option, alone, gives a line accepted by the tool's real parser; repeatable option; tool change; default described in the help. A deliberately introduced fault (only the first line repeated) is detected.
- **Limits**: reading the options of `oar2glb.py` writes its journal `oar2glb.log` next to the tool (behaviour of this tool, already true for `gen_reference.py`); `presence_server.py` is not in the list (a server that stays running). **Not tested**: under Windows.

### 08/11/2026: `tools_lang`: "unknown system language" check ignored under Windows (batch 1.7.16)

- **Reported by Klaatou**: under Windows in French, `tests/tools_lang.py` fails on "langue du système inconnue : anglais" (unknown system language: English) (1 failure); the other tests pass.
- **Cause**: `i18n_py.py` (`i18n_system_lang`) falls back on Windows' interface language when `LANG` gives no known language; on a Windows in French, the help therefore comes out in French. This fallback has existed since v36, and `dist/glb2html.py` did not change in batch 1.7.14. Not reproduced here: Linux does not have this fallback.
- **Done**: the test ignores this single check (`[IGNORE]` line) when it runs under Windows and Windows' interface language is French or English; elsewhere it is unchanged. No file of `dist/` changes.
- **Not tested**: under Windows; the Windows branch was tried here with a fake `ctypes`.

### 08/11/2026: macOS tester's name in the documents (batch 1.7.15)

- **Requested by Klaatou**: put the macOS tester's name in the documentation. **Agreement**: NightshadeCeres gave it in the demo's discussion thread ("of course"), seen by Klaatou on 08/11/2026.
- **Done**: the name appears in `README.md` and `README.fr.md` (with a link to his profile), in the manual (Firefox, French and English), in the overview (French and English) and in the 07/11/2026 entry of this file. The 1.7.0 notes remain anonymous: they are aligned with the description already published.
- **Exception to rule 25** (no personal name in the public repository): only for this person, with his explicit agreement.

### 08/11/2026: graphical launcher `web3d_gui.py` for `glb2html.py` (batch 1.7.14)

- **Requested by Klaatou**: a graphical interface for the tools, first for `glb2html.py`, with the help of the options; no 3D preview.
- **Done**: new tool `tools/web3d_gui.py` (built into `dist\\`, `tkinter` only, no other dependency). One line per option of `glb2html.py` (70), read from the tool itself with the technique of `gen_reference.py`: `glb2html.py` is not modified. The option's help shows on hover and on entering the field; search filter; checkboxes; yes/no for the `--x` / `--no-x` options; lists for the choices; File… and Folder… buttons; "option alone" checkbox for options with an optional value; decimal comma accepted; negative value written `--option=-5`; unreadable field marked with a "!" (never by colour alone) and launch refused with the message; command line displayed and copyable; Run button (Ctrl+Enter) that executes the tool and shows its output; Stop button. Texts in French and English (`py.gui.*`). `build.py`, `gen_reference.py` and the tests `marque`, `textes_outils` and `tools_lang` know the new tool.
- **Test**: new `tests/gui.py`. Without a window: the 70 options, one by one, give a line that the real parser of `glb2html.py` accepts; construction of the line; checking of the fields. With a display (`xvfb-run`): window, command, filter, help, real launch of the tool. Two deliberately introduced faults (yes/no inverted, decimal comma kept) are detected.
- **Not tested**: under Windows (window, file pickers, clipboard, absence of a console window) and under macOS; the file pickers are not opened by the test.
- **Not done**: manual, procedures and READMEs (rule 16, at validation); the other tools (one line in `OUTILS` for each); 3D preview.

### 08/11/2026: tests `v37` and `v32`: wait for the condition, not for a duration (batch 1.7.13)

- **Requested by Klaatou**: review the unstable tests.
- **Cause**: `v37` read the compass 250 or 300 ms after a heading change, while the page updates it every 100 ms (`compassTick`, `setInterval`); `v32` waited 500 ms then read the viewer's tiles line, filled by `afterLoadTiles`, which runs after the end of `loadTiles`. On a slow processor (single-core sandbox), the reading came before the update: `v37` failed on "NE 45°" and `v32` on two checks, **even when launched alone**.
- **Done**: the fixed pauses become waits for the condition (10 s at most for the compass, helper `attendre_js` in `tests/v37.py`; `wait_for_function` in `tests/v32.py`); all the compass readings of `v37` that followed a fixed pause are fixed (global view heading, N 0°, the five headings, unchecked box, rotation, English). The check that follows still says whether the condition is true: a real defect still fails. No file of `dist\\` changes.
- **Measured** (sandbox, Chromium, one core): before, `v37` and `v32` failed alone; after, they pass. `v35`, `v36` and `v41` pass alone and with the processor saturated by two loops: their instability was not reproduced, they are not modified. `image_dossier` fails alone on `main`: Chromium stops (`int3` trace in `chrome-headless-shell`) when opening the second page of the same context, also when the first is not closed before; cause not elucidated, test not modified.

### 08/11/2026: documents up to date (batch 1.7.12)

- **Requested by Klaatou**: "il faut qu'on soit à jour" (we have to be up to date) (rule 16, documents behind).
- **Done**: `diag_carte.py`: new manual § 9.22 (French and English), row of the § 2 table, `--lang` in § 7.50, step 4 of `PROCEDURES.md` § 7 and paragraph of `PROCEDURES_SIMPLES.md` § 4; README images: new § 6 of `DEVELOPPEMENT.md` / `DEVELOPMENT.md` (hand-drawn SVGs, `tests/readme_liens.py`); `INDEX.md`: two lines added; the "not tested" mentions of `extraire_batiments.py` (§ 3.7) and `iar2oar.py` (§ 3.8) become "tried by Klaatou" (reported by Klaatou on 08/11/2026); animated GIFs: checked by Klaatou under Windows and Firefox (§ 5.11); `VUE_ENSEMBLE.md` and `OVERVIEW.md` brought back to the state of 08/11/2026 (version, extraction and diagnostic tools, trials, what is left to do); manual appendix (§ 13: "Additions of 1.7" row and § 13.3); `HISTORIQUE.md` and `HISTORY.md`: rows for batches 1.7.2 to 1.7.12.
- **Not done**: `REPRISE.md` (delivered only at the handover, rule 23); no file of `dist\` or `VERSIONS.json` changes.

### 08/11/2026: `REPRISE.md` updated for the handover to a new conversation

- **Requested by Klaatou**: handover after 9 batches in the same conversation (rule 22).
- **Done**: state on 08/11/2026 (`VERSION` 1.7.11, number of each built file including `diag_carte.py` 1.7.7); new paragraph on batches 1.7.2 to 1.7.11 with the decision on the French names and the sandbox notes; § 6.1 "To do and to remember" updated (tests fixed, GIF checked under Windows and Firefox, convoar subject to resume, documents behind); the three references to `CLOUD_RAPPORT.md` say where to find it in the git history. Updated by passages (the file is 111 KB), not in full. No file of `dist\\` changes.

### 08/11/2026: READMEs (fr and en): SVG diagrams corrected, site tree as a file explorer

- **Requested by Klaatou**: a site tree closer to what you see in the file explorer, with `aide.html` and the `about` files; take into account a reviewer's remarks on the diagram.
- **Done**: `docs/images/site.en.svg` and `site.fr.svg` replace the text tree (explorer window: chevrons, folder and file icons by type, "Nom" (Name) and "Rôle" (Role) columns, "une région" (one region) brace; `aide.html` at the root, `NOM.about.fr.txt` and `NOM.about.en.txt` in the region's folder, according to the manual). "How it works" diagram corrected: direct input of a `.glb` without OAR, `NOM.tiles.json` added to the tiles (it is the file that `glb2html.py --tiles` reads), "GLB or tiles" labels on the arrows to the viewer and to `glb2html.py`, steps `3a` and `3b` separated by "OR" with the settings files repeated, viewer "exports the page (except in tiles)", "The model" frame in solid line (dotted now only means optional). No file of `dist\\` changes.

### 08/11/2026: READMEs (fr and en): the "How it works" diagram becomes an SVG image

- **Requested by Klaatou**: a diagram more readable than the text drawing, and exact about the viewer, which also exports the page.
- **Done**: `docs/images/fonctionnement.en.svg` and `fonctionnement.fr.svg` (hand-drawn, editable SVG text; white background so readable in dark mode; nothing carried by colour alone: thick outline for a tool, dotted lines for optional, numbered steps, legend). The diagram shows the model (GLB, optional tiles), the two ways of doing step 3 (interactive viewer that exports the page; `glb2html.py` on the command line, indispensable for a tiled region), the page and the optional presence server. The paragraph under the diagram is corrected: the viewer does not only prepare, it exports the page; for a tiled region it only places the zones. The tree of a site stays in text. The test `tests/readme_liens.py` checks that the two images exist. Rendering checked in Chromium only, not on GitHub. No file of `dist\` changes.

### 08/11/2026: READMEs (fr and en): diagram of the tool chain and tree of a site

- **Requested by Klaatou**: show the organisation of the tools and that of a site (shell at the root, one folder per region).
- **Done**: "How it works" section (OAR, `oar2glb.py`, GLB, `glb2tiles.py` for huge regions, viewer for the settings and zones, `glb2html.py`, page; the presence server is a separate program to which the page connects); tree of a site in the section "A site: a shell, one folder per region" (`index.html`, `carte.html`, `regions.json`, `default.json`, `lib/`, one folder per region with `NOM.glb` or the tile files, `NOM.config.json`, `NOM.zones.json`, `medias/`), in plain text, without colour, with legends in French and English. Layout re-read in the manual § 6.2, § 6.7 and in the section on image zones (`medias` folder next to the `.glb`). No file of `dist\` changes.

### 08/11/2026: `diag_carte.py` enters the repository (tools, dist, messages fr/en, `--lang`, `--version`)

- **Requested by Klaatou**: integrate the map diagnostic tool, which was lying at the root of the repository without being cited anywhere.
- **Done**: `diag_carte.py` moves from the root to `tools/` (same mechanism as `extraire_batiments.py`: `MARK` line, version, French and English texts in `src/i18n`, `--lang`, `--version`, translated help), built into `dist/` by `build.py`; same diagnostics and same exit codes as before (0 good server, 1 unreachable, 2 old server, 3 no nickname with the key, 4 origin refused); the origin example uses `https://VOTRE-SITE` instead of a real address; added to `build.py`, `gen_reference.py` (`REFERENCE_OPTIONS.md` regenerated), `tests/marque.py`, `tests/textes_outils.py`, `tests/tools_lang.py` and to the file table of the two READMEs; new test `tests/diag_carte.py` (fake presence server: good case, old server, no key, nobody online, unreachable, origin refused, help and version in French and English). English README: the French names `carte.html`, `lancer-*` and `renommer-*` are translated at their first mention.
- **Defect fixed along the way**: the old script decided "origin refused" from the digits of the error message (`403` or `4003`); an unreachable server whose port number contains `403` (for example 54003) was therefore taken for an origin refusal. The refusal is now recognised by the HTTP 403 response or the 4003 closure, never by the text; the test tries a port ending in `403`.
- **To complete at validation (rule 16)**: manual and procedures (French and English) do not yet mention `diag_carte.py`.

### 08/11/2026: READMEs (fr and en): features, two kinds of page, package contents, update

- **Requested by Klaatou**: present to the newcomer what web_3d does, the difference between a standalone page and a page with a shell, what a package contains and what needs a server.
- **Done**: sentence about the GLB corrected (it is the web_3d page that displays it, in an ordinary browser); new sections "What you can do", "Two kinds of page" (the standalone page is shared as a single file, with its limits: image zones from disk, no standalone export in tiles), "Ready-to-use packages"; only the presence server needs something other than basic web hosting; contents of a package (`site/` is published, `presence/` never on web hosting, `.bat` launchers for Windows, `.sh` for Linux, `.command` for macOS); trying at home and publishing presented as two separate things; update: `aide.html` copied only if it has not been adapted; viewer on a tiled region: zones only, no longer the command line written; false sentence corrected ("the files of `dist/` are not versioned"); last tag `v49` removed. No file of `dist\` changes.

### 08/11/2026: READMEs (fr and en): introduction at the top, glossary, version tags removed

- **Requested by Klaatou**: a README lighter at the entrance, in both languages, without touching the rest.
- **Done**: the paragraph saying what web_3d is moves right after the demo link, followed by three glossary lines (OAR, GLB, tiles); the `vNN` tags in the text (table of files, map, windows, commands, light rendering, visit journal, hosting) are removed, they stay in the CHANGELOG and the history; the list of tests `v23.py` to `v51.py` is kept (they are file names). No file of `dist\` changes.

### 08/11/2026: new test `tests/readme_liens.py`: local links and images of the documents

- **Cause**: the README's demo GIF (`docs/images/PalmIsland_demo.gif`) had been deleted from the repository on 07/11/2026 (commit `74fe691`, swept away by a `git add -A`) without anything reporting it; the README no longer displayed the image.
- **Fix**: the test checks that every image and every relative link of `README.md`, `README.fr.md` and `docs/**/*.md` points to an existing file; it ignores http(s) links, anchors and code blocks. Tried in both directions: GIF present, the test passes; GIF removed, it fails on both READMEs. No file of `dist\` changes.

### 08/11/2026: `tests/image_zone.py`: Chromium's `file://` message ignored

- **Cause**: opened from disk, the page requests the images by `fetch`, which the browser refuses; the page handles the refusal (`.catch`, no JavaScript error: `pageerror` stays empty), but Chromium itself writes "URL scheme 'file' is not supported" in the console. The test's filter only knew "Failed to load resource" and "blocked by CORS".
- **Fix**: this browser message is added to the filter; a real error of the page (`pageerror`) still makes the test fail. No file of `dist\` changes.

### 08/11/2026: `tests/marque.py`: five marked files, `--version` in French

- **Cause 1**: `--version` follows the system language ("fingerprint" in English) while the test looks for "empreinte"; the test now passes `--lang fr`.
- **Cause 2**: `extraire_batiments.py` and `iar2oar.py` have carried a `MARK` line since batches 1.6.3 and 1.6.4, but the test still treated them as files without a mark; the list of marked files (a constant `MARQUES`) now has five.
- No file of `dist\` changes. The test had not been fixed before this batch (failures already present on `main`).

### 07/11/2026: 1.7.0 release notes aligned with the published description

- **Requested by Klaatou**: `CHANGELOG.md` takes up the description he published on GitHub for 1.7.0 (lists, English then French, "do not unzip over it" warning, the trap of the order of extensions, precaution for `aide.html`). **Done**: the "GitHub release notes" block of 1.7.0 is replaced by this text, as a quotation. **One single difference, reported**: the bullet "`carte.html` is published with the site" / "inclus dans la publication du site" suggested a novelty of 1.7.0, whereas the map has been in the packages since v1.5.0 (`regions.json` and `vignette.jpg` are in the packages of tag `v1.5.0`); what is new is that the packages' `README.txt` files say so. The bullet is reworded in this way here (and in the "Release" bullet of the same entry); the release description on GitHub can be corrected in the same way, in one line per language. `VERSION` goes from `1.7.0` to `1.7.1` (batch counter; not a release).

## 1.7.0 (07/11/2026)

### 07/11/2026: 1.7.0 release: scripts in the repository, icon and logo, animated GIFs, reorganized documentation

- **Release**: 1.7.0 (07/11/2026) gathers batches 1.6.1 to 1.6.19 (described below, in this same section). New since 1.6.0: **(1)** `extraire_batiments.py` and `iar2oar.py` join the repository (French and English messages, `--lang`, English option names with the old French names still accepted, cache in the current folder); **(2)** documentation: `INDEX.md`, the JSON reference as a separate document (`REFERENCE_JSON.md`), procedure to update a package that is already published, "do not unzip over it" warnings; **(3)** "Made with Web_3d" icon at the bottom right of the page and of the map, and the logo as the default tab icon (sample `favicon.ico` replaced); **(4)** animated GIFs on image zones (decoder in the page); **(5)** Status window: "Version: page … · configuration …", and "Copy diagnostics": "Animated GIFs" line; **(6)** packages: image targets without extension (any image), the packages' `README.txt` files say that `carte.html` is published with the site (it has been there since 1.5.0); **(7)** `REFERENCE_OPTIONS.md` regenerated, `--map-names` described. Report from a tester: macOS launcher and region display on macOS Ventura 13.7.8 with Firefox 159.0.1. **Updating a package that is already published**: copy `index.html` and `carte.html` (and `favicon.ico` if you do not have your own), never unzip over it (`SIMPLE_PROCEDURES.md` § 10). `VERSION` goes from `1.6.19` to `1.7.0`; no built file changes at the release (each keeps the number of its last batch).
- **GitHub release notes** (attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`), as Klaatou published them on 07/11/2026 (English; the French ones stay in CHANGELOG.fr.md), except the bullet on `carte.html`, reworded here because the map has been in the packages since 1.5.0:

  > Already have one of these packages? Do not unzip over your folder: it would overwrite your config, zones and images. See docs/en/SIMPLE_PROCEDURES.md section 10.
  >
  > **Release** 1.7.0. New:
  > - animated GIFs on image zones (the page decodes the GIF itself, animates only the planes you can see, and keeps the first frame when the system asks for less motion);
  > - the Status window shows "Version: page … · configuration …" and "Copy diagnostics" gives an "Animated GIFs" line;
  > - the packages' image zones now use targets without extension, so any image type (jpg, jpeg, png, webp, gif, avif <- note that this is the order in which the image is searched for; if the target exists as both a .jpg and a .gif, the .jpg version will be displayed!) can be dropped in `medias/` under the same number;
  > - the packages' `README.txt` files now explain that `carte.html` is published with the site (it has been in the packages since 1.5.0): only the thumbnail and the name need adapting;
  > - `extraire_batiments.py` (one GLB per object group of an OAR) and `iar2oar.py` (OpenSim inventory archive to a minimal OAR) join the repository, with French and English messages, `--lang`, English option names (the old French names are still accepted);
  > - documentation: `INDEX.md`, the JSON reference as a separate document, the procedure to update a package that is already published, `REFERENCE_OPTIONS.md` regenerated;
  > - a small "Made with Web_3d" icon (the Web_3d logo) at the bottom right of the page and of the map, with a bubble linking to the repository; the logo is also the default tab icon (sample `favicon.ico` replaced).
  >
  > **Upgrading a package**: copy `index.html` and `carte.html` and `aide.html` (be careful if you have customized your aide.html file!) from the new zip (and `favicon.ico` if you have not placed your own); do not unzip over your folder.
  >
  > Reported by a tester: the macOS launcher and the region display work on macOS Ventura 13.7.8 with Firefox 159.0.1. Not tried: Safari, Firefox on Windows, GIF animation outside Chromium.

### 07/11/2026: `--map-names` described; `REFERENCE_OPTIONS.md` regenerated

- **Found** (`tests/doc_options.py`, 2 failures present since before 06/11/2026): (1) "`presence_server` `--map-names`: description missing (fr)"; (2) "`REFERENCE_OPTIONS.md` is up to date" fails. **Cause (read in the code)**: `--map-names` is an old option (1.3.1), kept to warn that it no longer has any effect (the map's nicknames are protected by `--map-names-key`), declared with `help=argparse.SUPPRESS`: hidden from the help, hence without a description; it was the only hidden option of the tools. **Done**: it gets a description in French and in English (key `py.presence.help.map_names`: "old option (1.3.1), no effect (a warning says so): use --map-names-key SECRET"), so it appears in the help and in `REFERENCE_OPTIONS.md`; `src/presence_server.py` changes (the built file gets the number of this batch). **`REFERENCE_OPTIONS.md` regenerated** by `python gen_reference.py` after the build: it had drifted since 30/10/2026 (the mention "(default: %(default)s)" was left in the description of the options `--walk`, `--names`, `--chat`, `--panel`, `--show-spawns`, `--compass`, `--fly`, `--sea`, `--anim`, `--retina`, `--light`, `--zone-cone`; `--map-names-key` was missing). `VERSION` goes from `1.6.18` to `1.6.19`.

### 07/11/2026: documents: icon, GIF, manual appendix, `favicon.ico`, dead reference

- **Requested by Klaatou**: bring the documentation up to date (check done on 07/11/2026: 7 gaps found in `main` 1.6.17). **Done**: (1) manual **§ 7.62** (fr and en): the "Made with Web_3d" icon (place, bubble, link, touch, image `src/credit.png` to replace and then `python build.py`, no setting to remove it, tried and not tried); (2) **animated GIFs**: one sentence in `GUIDE.md` § 2 (fr and en), a paragraph in the `README.txt` of `galerie-photos` (step 4) and a point in `galerie.html` § 1 (fr and en): put the GIF in `medias/` and **change the zone's target** (`"30.jpg"` becomes `"30.gif"`), which was the trap found; (3) **`favicon.ico` when updating a package** (found by Klaatou: Edge's tab kept the old icon): `PROCEDURES_SIMPLES` § 10, the `README.txt` of both packages and manual § 6.9 say that a `favicon.ico` already placed next to the page is still preferred to the embedded icon (so it must be copied back if you do not have your own), and that browsers keep tab icons in cache (general behavior, not tried); (4) **manual appendix** (chapter 13): three lines added (1.4.8 to 1.4.13, 1.5.0 to 1.5.4, 1.6.0 to 1.6.17); (5) `VUE_ENSEMBLE` / `OVERVIEW`: "not tried" completed (GIF on Firefox, Safari and Windows; icon on Windows, Firefox, Safari and a real touch screen); (6) dead reference "manual § 38" in `CREATEURS.md` and `CREATORS.md` replaced by § 6.10. (7) **`tests/paquets.py` red on `main` since commit `74fe691`**: this commit removed the extensions from the image zone targets of both packages (`"1.jpg"` becomes `"1"`, `"aide.jpg"` becomes `"aide"`, `"hop.jpg"` becomes `"hop"`, in `galerie.zones.json` and `region.zones.json`); 6 failures (image `zhop`, file of each zone in `medias`, help zone, for each package). A target without extension makes the page look for `jpg`, `jpeg`, `png`, `webp`, `gif` and then `avif`, so a GIF placed under the same number works without touching the JSON (provided the `.jpg` is removed). **The test follows the page** (a target without extension is resolved like the page does, a target with an extension designates that file: both forms pass); the texts about the GIF cover both cases. **Not done**: `REPRISE.md` (behind `main`, to be delivered at the handover: rule 23); `REFERENCE_OPTIONS.md` and the description of `--map-names` (`doc_options`: 2 failures already present, a small separate batch). No code and no file of `dist\\` changed. `VERSION` goes from `1.6.17` to `1.6.18`.

### 07/11/2026: the Status window shows the page version (`index.html`)

- **Requested by Klaatou**: show the version of `index.html` in the information. **Finding (read in `src/template.html`)**: the **Help** window showed "glb2html {version}" at the end of a line, but this number was the `version` key of `NOM.config.json` (`C.version`), frozen when the region was prepared: it stayed "1.1.1" after `index.html` was replaced, hence the confusion. **Done**: (1) the **Status** window (key I) has a line **"Version: page X · configuration Y"**: X is the number of the page (`__CORE_VERSION__`: that of `index.html` for a shell site, of `glb2html.py` for a standalone page), Y the `version` key of the configuration; it goes into "Copy diagnostics" (which already had the substance of it in its "Version" line); (2) the **Help** window no longer shows a version (key `page.feat`: the term "glb2html {5}" is removed, fr and en); (3) `tests/version_page.py` (new): the two lines, in French and in English, with the version read from `VERSIONS.json`; (4) manual § 7.53, simple procedures § 10 and the `README.txt` of both packages (the sentence about "the number displayed" corrected). `dist\\`: `glb2html.py`, `index.html` and `glb-viewer.html` change. `VERSION` goes from `1.6.16` to `1.6.17`.

### 07/11/2026: "Copy diagnostics": "Animated GIFs" line

- **Found by Klaatou** (his gallery, `index.html` of build 1.6.15 copied): the GIF is displayed but does not animate, and the help window still says "glb2html 1.1.1 (31/10/2026)". **Read in the code**: this number is the `version` key of `NOM.config.json` (`C.version`, `src/template.html`), written when the package was prepared: it says nothing about the version of the page (the diagnostics give both: version of the page, then "configuration version"). Possible causes of the missing animation, in order: an old `index.html` still being served (cache); **the Windows "animation effects" setting turned off, which the browser passes on as `prefers-reduced-motion: reduce` and which, as intended, leaves the GIF on its first frame**; a plane too small on screen (under 8 px). **Done**: a line **"Animated GIFs"** in "Copy diagnostics", when the page has image zones: number of GIFs decoded (`animInfo().planes`), number of frame changes (`ticks`) and "reduced motion requested by the system: yes/no" (keys `core.diag.anim`, fr and en). `imageDiag()` is not modified (`tests/image_diag.py` compares its objects). `tests/gif_anim.py`: two more checks (the test page switches to `fr-FR`). Manual § 5.11 (fr and en). `dist\\`: `glb2html.py`, `index.html` and `glb-viewer.html` change. `VERSION` goes from `1.6.15` to `1.6.16`.

### 07/11/2026: animated GIFs on image zones

- **Requested by Klaatou**: be able to put animated GIFs on image zones. **Finding (read in `src/core.js`, `imagePlane`)**: GIFs were already accepted (`gif` is in `imageExts`) but displayed frozen: the texture comes from a `THREE.TextureLoader`, which sends the image to the graphics card only once, hence the first frame only. **Tests before writing the code** (Chromium on Linux): returning the texture from the `img` tag is useless: `drawImage` of an animated GIF **always gives the first frame**, even when the image is attached to the page and animated on screen (screenshots: it alternates; canvas: it does not change); a GIF made with PIL behaves like the one made by hand. **Done**: (1) **the page decodes the GIF itself**: `gifLzw` (LZW), `decodeGif` (global and local palettes, transparency, disposal modes 0 to 3, interlacing, frame durations; 100 ms if the duration is zero or 10 ms); it keeps the composed frames (64 MB decoded at most, otherwise a still image and a console warning, key `core.image.gifbig`); `gifAnime(u)` reads in full only files that start with `GIF8`, and only `blob:` and `data:` addresses (images read by the page itself, including those of `freshFetch`); (2) a GIF of at least two frames becomes a `CanvasTexture` (without mipmaps) and its plane is entered in `animPlanes`; a one-frame GIF and any other format follow the ordinary path; a plane whose zone was rebuilt is removed; (3) `animTick`, called by the render loop, changes the frame according to the clock **at most 15 times per second**, for the planes visible in the camera's field, **at least 8 pixels wide** on screen, **the 8 largest** at a time, and then requests a render; out of view or too small: no work (a distance criterion was tried first and then dropped: the default camera is 82 m from the center of a 40 m region); **if the system asks for less animation** (`prefers-reduced-motion`), nothing moves; (4) `animInfo()` (planes, ticks) for the tests; (5) `tests/gif_anim.py` (new, test GIF of 1 pixel written by hand) and `tests/gif_decode.py` (new, decoder against PIL); (6) manual § 5.11 (fr and en). **Limits**: an image from another site loaded without CORS stays still (the fetch fails); animated PNG and animated WebP not handled; Firefox, Safari and Windows not tried; the decoder is compared pixel for pixel with PIL by `tests/gif_decode.py` (6 GIFs: noise, interlaced 256-color gradient, large 200 x 150 image, transparency with disposals 1, 2 and 3; test skipped if Node or Pillow is missing) but the tests in the browser only use a 1-pixel GIF; a visible GIF redraws the scene up to 15 times per second (power consumption). `dist\\`: `glb2html.py`, `index.html`, `glb-viewer.html` change (`carte.html` has no image zone). `VERSION` goes from `1.6.14` to `1.6.15`.

### 07/11/2026: the logo becomes the default icon of the pages and the sample `favicon.ico`

- **Requested by Klaatou**: make the logo the favicon. **Done**: (1) **`src/favicon.ico`** (copied by `build.py` into `dist\\`, and into the packages by `fabriquer_paquets.py`) is replaced by an ICO made from the logo, in four sizes 16, 32, 48 and 64 px (14.5 KB; the old one, 8 KB, had a white "3D" on blue); (2) **the default embedded icon** of the four pages (shell and standalone page: `src/template.html`; map: `src/gen_tpl.py`; editor: `src/viewer_tpl.html`) is no longer a "3D" SVG but the same PNG as the corner icon (`src/credit.png`, token `__CREDIT_ICON__`), so **a single image** to replace to change the logo of the pages and of the icon; (3) `tests/icone.py` now expects an embedded PNG (and no token left over); (4) manual § 6.9 (fr and en). The patch checks the SHA-256 fingerprint of the old `favicon.ico` before replacing it and keeps a copy in `_bak\\`. `dist\\`: `glb2html.py`, `index.html`, `carte.html` and `glb-viewer.html` change, plus `favicon.ico`. The zips only change at the next release; a site that has already placed its `favicon.ico` next to its pages keeps its own. `VERSION` goes from `1.6.13` to `1.6.14`.

### 07/11/2026: "Made with Web_3d" icon on the page and on the map

- **Requested by Klaatou**: an icon that leads to the repository, at the very bottom right, under the chat, square and no taller than the buttons, with a bubble and the link to the repository; visible in the global view as well as when walking, and on the map; with no way to turn it off for now. **Done**: `#credit` (32 px, the height of the page's buttons: 33 px) in `src/template.html` (hence the `index.html` shell and the standalone page) and in the map template (`src/gen_tpl.py`); link to `https://github.com/Klaatou/Web_3d` in a new tab (`noopener`); bubble on hover and on keyboard focus (key `common.credit.tip`, French and English); **the chat moves up by 38 px** (`bottom: 50px`) to pass above it; **on a touch screen** the button column `#tcol` moves up by 38 px and the icon hides when the chat input takes the bottom; the footer text of the map (batch 1.6.10) stays. **The image is Klaatou's logo** (transparent cube, "3D" and walker; square 64 px PNG taken from his file, transparent corners): `src/credit.png`, written by the patch, injected at build time into the page and the map (`build.py`, token `__CREDIT_ICON__`); **to change it, replace this file and run `python build.py` again**. **Not in** `glb-viewer.html` (the editor). `tests/credit.py` (new): link, image loaded, no `__CREDIT_ICON__` token left in `dist\`, shape, place, bubble (fr and en), chat above, walking, touch, map. `PROCEDURES_SIMPLES` / `SIMPLE_PROCEDURES` § 10: `aide.html` to be copied back only if it has not been modified. **To remind Klaatou of in a while, if he does not bring it up**: an option to turn the icon off (configuration key `credit`, like the page's other settings). `dist\`: `glb2html.py`, `index.html`, `carte.html` and `glb-viewer.html` change; `VERSION` goes from `1.6.12` to `1.6.13`.

### 07/11/2026: warning when downloading the packages: do not unzip over a package already in place

- **Requested by Klaatou**: warn, at download time, not to unzip a zip when you already have the package. **Finding**: the update procedure (§ 10) already said to unzip separately, but nothing was visible **before** the download, and the zip contains the configuration, the zones and the 30 sample images (or the model), which would overwrite the creator's own. **Done**: a bold paragraph in `README.md` and `README.fr.md` (above "In both: unzip"); a parenthesis at the head of "To start" in the `README.txt` of `galerie-photos` and `region-simple`; a sentence at the head of `PROCEDURES_SIMPLES` / `SIMPLE_PROCEDURES` § 10; and in `PROCEDURES.md` § 12 (publishing a release): the warning to place at the head of the notes of the GitHub release page. **Not done**: the release page itself (to be filled in at the next release, by Klaatou); the packages' HTML pages. The zips only change at the next release. `VERSION` goes from `1.6.11` to `1.6.12`.

### 07/11/2026: `tests/paquets.py`: more complete diagnostics of the gallery click

- **Found by Klaatou** (his machine, after batch 1.6.10): the failure "galerie-photos: a click on the counter's help panel opens aide.html" comes back, with `{'ouvert': [], 'clic': [625, 288], 'fenetre': [1200, 700, 1], 'about_ouvert': False, 'en_promenade': False}`. **Measured here**: the click lands at the **same point** (625, 288), in the same window, and does open `aide.html`: the geometry is therefore not at fault, and neither is batch 1.6.10 (texts, map footer). **Cause unknown**: the click reaches the page but does not trigger the zone on Klaatou's machine. **Added**: on failure, the test also writes the number of zones known to the page, the zone found under the clicked point (`zonePickAt`) and the loading state of the zones' images. Reading: `zones: 0` = the zones were not loaded; `zone_sous_clic: null` with zones = the panel is not under the point; zone found but click without effect = something hides the panel or the click is refused. `VERSION` goes from `1.6.10` to `1.6.11`.

### 07/11/2026: mention of Web_3d in `carte.html` and in `aide.html`; updating a package that is already published

- **Requested by Klaatou**: an "ad" for the repository, and the procedure to update a package ("copy only the html files"). **Done**: (1) **`carte.html`**: the footer now carries, after the existing text, the link "Made with Web_3d" ("Réalisé avec Web_3d") to `https://github.com/Klaatou/Web_3d` (key `map.credit`, French and English; the existing text goes into a `<span id="footText">`); **the same page is also used for the maps made by `glb2html.py --map`**, which therefore receive the mention; (2) **`aide.html`** of both packages: a paragraph in French and in English "Made with Web_3d (free software, MIT license)", under the comment where the creator writes his introduction, so removable by him; (3) **update procedure**: `docs/fr/PROCEDURES_SIMPLES.md` and `docs/en/SIMPLE_PROCEDURES.md` § 10, and a block in the `README.txt` of both packages (French and English): copy only `index.html` and `carte.html`, do not overwrite the config, the zones, the model, `medias\`, `regions.json`, `vignette.jpg` or an adapted `aide.html`; `lib\` only if the `three-…` folder changes; the `version` key of the config gives the number displayed; a package from before 1.5.0 has no `regions.json` or `vignette.jpg`, which the map needs. **Tried** (Chromium on Linux): the current `index.html` opens without error a package whose config, zones and `default.json` are those of 1.2.3; the map without `regions.json` shows "Impossible de lire regions.json" ("Cannot read regions.json"). **Not tried**: Windows, the other browsers, an update from other versions. `tests/paquets.py` checks the mention in the map and in `aide.html`; `INDEX.md` and `HISTORIQUE`/`HISTORY` updated. **Build**: `dist/carte.html` and `VERSIONS.json` change (the other files of `dist\` keep their number). The zips only change at the next release. `VERSION` goes from `1.6.9` to `1.6.10`.

### 07/11/2026: `tests/paquets.py`: waiting for the arrival point of `region-simple`, and what is needed to understand the gallery click failure

- **Found by Klaatou** (his machine): `tests/paquets.py` gives 2 failures. **(1) `region-simple`: "the walking arrival point is outside the sample house", `[22.5, 16.7, 18.5]`**: failure **already present on `main`** (same result on a clone of `main` before this batch). **Cause (read in the code)**: the test required `|x| < 0,01` and `|z| < 0,01` (arrival at (0, 0)), but the package has no arrival zone: walking starts at the config's target point (`target` = `[22.5, 15.0, 18.5]` in `region.config.json`, the house having been moved), and the eyes are at 1.7 m: `[22.5, 16.7, 18.5]` is therefore the right result, outside the house. **Fixed**: the test reads `target` in the config of the built package and compares. **(2) `galerie-photos`: "a click on the counter's help panel opens aide.html", `[]`**: **not reproduced here** (passes at every try on Linux and Chromium); no `window.open` was triggered by the click. **No fix**: cause unknown (rendering, window or timing of Klaatou's machine; Windows and graphics card not tested here). **Added**: on failure, the test writes the position of the click, the window size, the state of the "About" panel and the walking mode, so that a single run is enough to understand. `VERSION` goes from `1.6.8` to `1.6.9`.

### 07/11/2026: packages' `README.txt`: the map is published with the site

- **Requested by Klaatou** (a creator hosted on his server found `carte.html` at the address of his Netlify site): say in the packages that `/carte.html` is available once the site is published and that only the thumbnail needs adapting. **Finding**: the mention existed for the local address (`README.txt`) and in § 8 of `galerie.html` / § 10 of `readme.html`, not for the published site. **Done**: a sentence added under the `site/` line of the "Folders" section of the `README.txt` of `galerie-photos` and `region-simple` (French and English): address `https://VOTRE-SITE/carte.html`, thumbnail `site/vignette.jpg` and name in `site/regions.json`. The packages' HTML pages have not changed. **Not modified**: the page's help (`aide.html`, key H) does not mention the map, and the M key only appears if the config has a map (`map` or `mapUrl`): Klaatou's decision, do not touch it. The zips only change at the next release. `VERSION` goes from `1.6.7` to `1.6.8`.

### 07/11/2026: documentation index and JSON reference separated from the manual

- **Requested by Klaatou**: the documentation is scattered; make an index and move chapter 11 of the manual into a separate document, like `REFERENCE_OPTIONS.md`. **Done**: `docs/fr/INDEX.md` and `docs/en/INDEX.md` (by intent, then by reference, then project status); `docs/fr/REFERENCE_JSON.md` and `docs/en/REFERENCE_JSON.md` (chapter 11 of the manual, identical text, headings raised by one level; **the numbering 11.1 to 11.12 is kept**, so the references "§ 11.x" remain valid); chapter 11 of the manual is now only a pointer; in the manual, the 10 references "§ 11.x" and the line of § 1.3 name the file; references updated in `README.md`, `README.fr.md`, `PROCEDURES.md` (fr and en), `docs/samples/README*.md` (including the old reference "§ 27") and `VUE_ENSEMBLE` / `OVERVIEW` § 4. `verif_trad.py` knows the English names of all the documents. **Two damaged sentences of the original chapter 11 are fixed** in `REFERENCE_JSON.md` (§ 11.1, the name of the sample region, which gave `nomregionregion.config.json` in French and `region.config.sampleregion.json` in English: now "Atoll", as in `docs/samples/`). `tests/samples.py` also checks both `REFERENCE_JSON.md` files (the table 11.11 of old names stays excluded). **Not modified**: the packages' pages (`paquets/`, "manual § 11.6") and `CLOUD_RAPPORT.md` (history): their reference remains correct thanks to chapter 11 of the manual, which points to the new file; the zips only change at the next release. **To update at the next handover**: `REPRISE.md` (the decision "JSON files (v43): every added or changed field is carried over into manual § 11" becomes: into `REFERENCE_JSON.md` and into `docs/samples/`). `VERSION` goes from `1.6.6` to `1.6.7`.

### 07/11/2026: report from a tester on macOS ("not tried" texts corrected)

- **Report received** (discussion thread of the demo): a tester (NightshadeCeres, named since 08/11/2026 with his agreement) tried the packages on **macOS Ventura 13.7.8 with Firefox 159.0.1**: the zips open, the `.command` launcher works after "right click, Open" (macOS warning, then Open), the region is displayed (the little world of `region-simple`). He had first tried dragging `index.html` into the browser, which does not work; he found the README. Only the display is reported. **Fixed**: the sentence "the macOS launchers have not yet been tried on a Mac" in `paquets/region-simple/README.txt`, `paquets/region-simple/site/readme.html`, `paquets/galerie-photos/README.txt` and `paquets/galerie-photos/site/galerie.html` (French and English; for the gallery: same launcher, **extrapolated, not tried separately**); "Not tried: Firefox and Safari" in `docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`, `docs/fr/MANUEL.md` and `docs/en/MANUAL.md` (Safari and Firefox on Windows and Linux remain not tried); a sentence in `README.md` and `README.fr.md`; `HISTORIQUE` and `HISTORY`. The tester is not named (agreement to be asked for first). **The zips on the releases page only change at the next release** (Klaatou's decision). OAR to GLB conversion on macOS remains not planned (`GUIDE` § 1.2). No code and no file of `dist\` modified. `VERSION` goes from `1.6.5` to `1.6.6`.

### 07/11/2026: documents of `extraire_batiments.py` and `iar2oar.py`

- **Requested by Klaatou**: update the documents after the two scripts entered the repository (batches 1.6.3 and 1.6.4). **Done**: `docs/fr/PROCEDURES_SIMPLES.md` and `docs/en/SIMPLE_PROCEDURES.md` § 6 rewritten (scripts in `web_3d\dist`, run from the working folder, English option names, `--tools`, cache in the current folder, no more "outside the repository" mention); manual: lines of the table in § 2, new § 3.7 (`extraire_batiments.py`) and § 3.8 (`iar2oar.py`), § 7.50 (tools concerned by `--lang`), table of old names in § 11.11 (French names of the two tools); French and English README: two lines in the tools table; `HISTORIQUE` and `HISTORY`: lines for batches 1.6.1 to 1.6.5. **The name "bâtiment" (building) is explained** (procedures § 6, manual § 3.7): it comes from the buildings of a big OAR of houses, but the tool extracts any group of objects. No code and no file of `dist\` modified. `VERSION` goes from `1.6.4` to `1.6.5`.

### 06/11/2026: `iar2oar.py` enters the repository (`tools\`, `dist\`)

- **Requested by Klaatou**: bring into the repository the script that turns an IAR into a minimal OAR (second batch after `extraire_batiments.py`), without changing what it does. **Done**: `tools/iar2oar.py` (behavior unchanged); messages and help in `src/i18n` (keys `py.iar2oar.*`, French and English); options **`--lang`** and `--version`; **options switched to English** (`--list`, `--filter`, `--no-nested`, `--margin`, `--output`) with the old French names still accepted (`--liste`, `--filtre`, `--sans-imbriques`, `--marge`, `--sortie`, also in the form `--marge=4`); they are added to `ANCIENS` of `tests/samples.py`. The script imports nothing from `oar2glb.py` or `glb2tiles.py`. **Build**: the file is in `FICHIERS_VERSION` (own version in `VERSIONS.json`). **Tests**: `tests/iar2oar.py` (new), `tests/tools_lang.py` and `tests/textes_outils.py` (the script is added to the lists). `gen_reference.py` and `REFERENCE_OPTIONS.md` know the new tool. `VERSION` goes from `1.6.3` to `1.6.4`. **Documents**: `PROCEDURES_SIMPLES` § 6 (commands in English, remove "outside the repository"), manual (table of old names § 27.11, section of the tool), README, `HISTORIQUE`/`HISTORY` remain to be updated when Klaatou validates (rule 16).

### 06/11/2026: `extraire_batiments.py` enters the repository (`tools\`, `dist\`)

- **Requested by Klaatou**: bring into the repository the script that extracts object groups from an OAR (until then outside the repository), without changing what it does. **Done**: `tools/extraire_batiments.py` (behavior and options unchanged); all its messages and its help go through `src/i18n` (keys `py.extraire.*`, French and English); option **`--lang`**; option **`--tools FOLDER`** (and variable `WEB3D_TOOLS`) to say where `glb2tiles.py` and `oar2glb.py` are (default: next to the script; the old search in `web_3d\dist` and `dist` is removed), like `--convoar` for `oar2glb.py`; `--version`; the help works even without the two neighboring tools. **Cache**: the `extraire_batiments.cache` folder is created in the **current folder** (where the command is run), no longer next to the script (`dist\` is tracked by git); it moves with the command; the old cache is not read again, the first run rebuilds it; `.gitignore` ignores `extraire_batiments.cache/`. **Build**: the file is in `FICHIERS_VERSION` (own version in `VERSIONS.json`). **Tests**: `tests/extraire_batiments.py` (new), `tests/tools_lang.py` and `tests/textes_outils.py` (the script is added to the lists). `gen_reference.py` and `REFERENCE_OPTIONS.md` know the new tool. The script's French option names (`--filtre`, `--groupe`, `--boite`...) are kept as they are; `VERSION` goes from `1.6.2` to `1.6.3`. **Documents**: `PROCEDURES_SIMPLES` § 6 and the manual remain to be updated when Klaatou validates (rule 16), with the explanation of the name "bâtiment" (the name comes from the buildings of a big OAR, the tool extracts any group of objects).

### 06/11/2026: `iar2oar.py` (outside the repository) and procedure to extract objects from an IAR

- **Requested by Klaatou**: handle IARs (OpenSim inventory archives) and extract objects from them as GLBs, like the buildings of an OAR. **Added outside the repository**: `iar2oar.py` (next to `oar2glb.py`, importing nothing from them) turns an IAR into a minimal OAR: one grid cell per object (or per combined object), combined objects split into groups, the contents of boxes (`TaskInventory`) added on 3 levels, final null byte of the XML files removed, only meshes, textures and materials copied. Tried on an IAR of 34 items (25 with an object asset, 275 object assets in total, 1,182 groups, 10,562 parts): the resulting OAR is read without error by `oar_scan` of `oar2glb.py`, then converted to GLB with convoar and opened in Blender by Klaatou. Not supported: attachments and clothing; no terrain. The convoar texture errors in this test come from the IAR (3-byte textures, missing material maps). **Documents**: `docs/fr/PROCEDURES_SIMPLES.md` and `docs/en/SIMPLE_PROCEDURES.md` § 6 (IAR subsection), `REPRISE.md`. `VERSION` goes from `1.6.1` to `1.6.2`.

### 05/11/2026: no more personal region names or nicknames in the examples and tests

- **Found by Klaatou**: an old sample region name and a personal nickname appeared in documents, tests and examples of the public repository. They are replaced by neutral names (`Atoll`, `klaat`): `docs/samples/README.md` and `README.fr.md`, `src/i18n` (example of the `-o` option, hence `REFERENCE_OPTIONS.md` and `dist\`), `tests/modulaire.py`, `tests/v37_region.py`, `tests/samples.py`, `tests/v51.py`, `CHANGELOG.md`. `VERSION` goes from `1.6.0` to `1.6.1`.
## 1.6.0 (05/11/2026)

### 05/11/2026: 1.6.0 release: `yaw` in the status, "Link to OpenSim" panel in the packages, documents up to date

- **Release**: 1.6.0 (05/11/2026) gathers the batches noted "Unreleased" since 1.5.1 (described below: 1.5.2, 1.5.3, 1.5.4) and adds: **(1)** the "Avatar position" line of Information / Status ends with the `yaw`, in radians, 2 decimals (`template.html`, `fr.json`, `en.json`: `page.state.pos.avatar`), the same value as the `yaw` of "Copy my position" and of the zones; in the global view, the "Target position" line has no `yaw`; **(2)** both packages have the image zone `zhop` added by Klaatou (commit `b3b35b6`); the batch replaces the copy of `aide.jpg` with a real image `medias/hop.jpg` "Lien vers OpenSim" ("Link to OpenSim", 1200 x 600) and adds a notice (README, `readme.html` § 8, `galerie.html` § 4): note the position on foot ("Copy my position", `xyz` format), `y` = ground + height of the board's center, `yaw` read in Information / Status, name of the image, `hop://` address; **(3)** the documents that were behind: manual (§ 5.7.1, § 5.11, § 7.38, table of zones), `PROCEDURES` § 13 (registering the `hop://` protocol on Windows), `HISTORIQUE` / `HISTORY`. `VERSION` goes from `1.5.4` to `1.6.0` (the minor number goes up: features were added). New test: `tests/yaw_etat.py`; `tests/paquets.py` checks the `zhop` zone, its image and the notices, and closes the "About the region" panel (files `galerie.about.fr.txt` and `galerie.about.en.txt` of the gallery package, opened on entry) before clicking the counter's help: without this the click landed on this panel.
- **GitHub release notes** (attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): **Release** 1.6.0. New: the "Position avatar" line of Information / Status now ends with the `yaw` (radians, 2 decimals), the value to copy into a zone; both packages ship an example "Lien vers OpenSim" panel (`hop://` link) with step-by-step instructions to change its image, position and address; zones accept `hop://` links, and signs, pictures and captions read correctly from both sides (1.5.2 to 1.5.4). Documents updated, including how a visitor registers the `hop://` protocol on Windows.

### 05/11/2026: panels, picture boards and captions readable from both sides; label of `hop://` links

- **Found by Klaatou**: the inscription of a panel is backwards when seen from behind; picture boards (image zones) and their captions are also placed right in the middle of a place; the panel of a `hop://` link carried the subtitle "Web link". **Cause**: a panel, a picture board and a caption were a single `DoubleSide` plane (`core.js`), whose texture is seen mirrored from the other side; the subtitle came from `core.kind.url`. **Fix**: each is made of two back-to-back planes, each visible from its own side only (`FrontSide`), the second turned by 180 degrees (`backOf`), same image, same material. The back plane follows the front plane: click and hover (panel, board with a link), missing image, caption replaced by a text file, selection in the editor. No one-sided or two-sided option (the mirror is never wanted; against a wall the back is hidden). A `url` zone whose target is `hop:` shows the subtitle "Monde virtuel" ("Virtual world", `core.kind.hop`, French and English). `VERSION`: `1.5.4`. Changed in `dist\`: `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html` (the interface texts are in all four).
- **Tests**: `tests/image_cache.py` and `tests/image_cache_vieux.py` ignore the back planes (mark `userData.back`) when they look for the displayed image; `tests/double_face.py` (new: two back-to-back planes for panels, board and caption; click in front and behind; `hop://` subtitle; on 1.5.3, 5 checks fail). **Not tested here**: the text being the right way round to the eye (only the structure, the normals and the clicks are measured), Windows, Edge.
- **Fixed**: panels, picture boards and their captions are readable from both sides: each is now two back-to-back planes, each visible from its own side only (`FrontSide`), so text and image are never mirrored from behind; the back plane follows the front one (click, hover, missing image, caption file, editor selection). No one-sided option (a mirror is never wanted). A url zone whose target is `hop:` shows the subtitle "Virtual world" instead of "Web link". New test `tests/double_face.py` (fails on 1.5.3). Not tested here: reading the text by eye, Windows, Edge.

### 05/11/2026: url and image zones: `hop://` links allowed

- **Found by Klaatou**: a link zone whose target is `hop://grid.virtual-worlds.zone:8002` did not open (the viewer, which only previews, just showed "[preview] Link … triggered"). **Cause**: `okUrl` (`template.html`) only accepted `http:` and `https:`; the page answered "Lien invalide" ("Invalid link"). **Fix**: `okLink`, for **url** and **image** zones (key `link`) only, also accepts `hop:`; a `hop:` link opens by direct navigation (`window.open(..., '_self')`), without an empty tab, the browser offering to open the OpenSim or SL viewer. Unchanged: portals, Home Assistant commands and the map stay on `http`/`https`; `ftp:`, `javascript:` and the rest stay refused. `VERSION`: `1.5.3`. Changed in `dist\`: `glb2html.py`, `index.html`, `glb-viewer.html`.
- **Tests**: `tests/lien_image.py` extended (board and url zone with a `hop://` link: opened, without "Lien invalide"; `ftp://` zone refused; portal to `hop://` refused; on 1.5.2, 3 checks fail). **Not tested here**: the real opening by an OpenSim or SL viewer, Windows, Edge.
- **Fixed**: `hop://` links are now accepted in url and image zones (they were refused as "Lien invalide"; only http and https were allowed). They open by direct navigation so the browser offers to launch the viewer. Portals, Home Assistant commands and the map still accept http and https only. Test `tests/lien_image.py` extended (fails on 1.5.2). Not tested here: opening in a real viewer, Windows, Edge.

### 04/11/2026: chat: a text selection in the log is no longer erased

- **Found by Klaatou**: impossible to copy a chat message, the selection was lost. **Cause**: the page rebuilt the whole log every second (`setInterval(render, 1000)`, `template.html`), which erases a text selection. **Fix**: the log is touched only if the displayed list changes, and one more message is appended at the end without rebuilding everything; in the viewer, one more message is appended to the log without rewriting it. Nothing changes on the network side: `render()` does not talk to the presence server. `VERSION`: `1.5.2`. Changed in `dist\`: `glb2html.py`, `index.html`, `glb-viewer.html`.
- **Tests**: `tests/chat_selection.py` (new: triple click on a message, the selection holds for 3.5 s and when a message arrives; more than 6 messages: correct rebuild; on 1.5.1, 2 checks fail). **Not tested here**: Windows, Edge.
- **Fixed**: a text selection in the chat log is no longer erased. The page rebuilt the whole log every second (`setInterval(render, 1000)`), which cleared any selection; the log is now touched only when the displayed list changes, and a new message is appended without rebuilding. In the viewer, a new message is appended to the log without rewriting it. Nothing changes on the network side. New test `tests/chat_selection.py` (fails on 1.5.1). Not tested here: Windows, Edge.
## 1.5.1 (04/11/2026)

### 04/11/2026: 1.5.1 release: the version shown by the packages follows the release

- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): the bullet below (the French one stays in CHANGELOG.fr.md).
- **Release** 1.5.1 fixes a detail of 1.5.0: the Help window of the two packages showed an old version (1.1.0 or 1.1.1), the one written in the config when the package was prepared. `fabriquer_paquets.py` now writes the release version into the `version` key of each package's config at every build: nothing left to update by hand. Test: `tests/paquets.py` (134 checks). `VERSION` goes from `1.5.0` to `1.5.1`. No file of `dist\` changes; the manual (§ 11.3) says so.

## 1.5.0 (04/11/2026)

### 04/11/2026: 1.5.0 release: compressed tiles, "About this region", package maps, new documentation

- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): the two bullets below (the French ones stay in CHANGELOG.fr.md).
- **Release** 1.5.0 gathers the batches noted "Unreleased" since 1.4.0 (described below). `VERSION` goes from `1.4.13` to `1.5.0` (the minor number goes up: features were added).
- **What is new in 1.5.0**: tiled regions: the name of the tile under the avatar is shown in the state window (one element per line), with the weight actually received; `glb2tiles.py --compress` compresses the tiles with `gltfpack` (about half the size); page: "About this region" panel (file `NOM.about.<langue>.txt`, clickable links, `?` key, checkbox in Settings), "Visitors' help" link in the Help window, "Loading…" message in a clearly visible frame, adjustable tab title (`title` key, `--title`); world map: `--scan-sites --prune-missing` removes the cards that cannot be found; each package (`galerie-photos.zip`, `region-simple.zip`) has its own map with its thumbnail; each Python tool now embeds only its own texts; documentation rebuilt: manual by theme in 13 chapters, "Creating and managing a region" guide, the host's procedures, development. OAR to GLB conversion remains Windows-only.

### 04/11/2026: version 1.4.13: a map in every package

- **New** (Klaatou's request: a creator's presentation page): `galerie-photos.zip` and `region-simple.zip` now contain their own map, even with a single region: `site/carte.html` (copied from `dist\` at build time by `fabriquer_paquets.py`), `site/regions.json` (the region's card: displayed name, place, relative address, thumbnail, presence off) and `site/vignette.jpg` (320 x 320 JPEG, 8 KB and 3 KB, cropped from Klaatou's captures). The thumbnail's name does not depend on the region's name: renaming does not touch it.
- **Renaming**: `renommer-galerie` and `renommer-region` (`.sh` and `.ps1`, hence `.bat` and `.command`) also update the card in `regions.json` (`id`, `room`, `region=` of the address); back to the original name included.
- **Documents**: `README.txt` of both packages (map address, thumbnail), "Appearing on a world map" sections and the renaming table of `readme.html` and `galerie.html` (FR and EN), guide § 1.1, manual ch. 9. **Fixed**: four "manual § 27.6" references left on the old plan in the package documents (now § 11.6).
- **Test**: `tests/paquets.py` (132 checks): files, card, thumbnail (320 x 320 JPEG, under 60 KB), documents, `carte.html` in Chromium (one tile, address to the region, thumbnail loaded), renaming of the card and back. On 1.4.12 it fails 15 times. **Not tested here**: the `.ps1` and `.bat` scripts (no PowerShell), the macOS launchers.

### 04/11/2026: version 1.4.12: the "About" panel no longer greys out the page

- **Fixed** (Klaatou's request: the very dark background looked like an error): the "About this region" panel no longer darkens the page; its 80% black background is removed and the page stays visible and usable behind the frame, like the "Loading…" message. Only the frame receives the mouse (`pointer-events`), `aria-modal` becomes `false` (the panel is no longer blocking), and a click beside it no longer closes it: it closes with Esc, the "Close" button, "Don't show again" or the `?` key. Test: `tests/apropos_liens.py` extended (transparent background, page reachable behind, frame clickable); on 1.4.11 it fails.

### 03/11/2026: version 1.4.11: manual by theme; visitors' help in the Help window

- **Rebuilt manual** (cloud session, branch `claude/manuel`, reviewed and completed): `docs/fr/MANUEL.md` and `docs/en/MANUAL.md` now follow the project from end to end in **13 chapters** (getting started, the tools, converting an OAR, measuring and splitting, placing the zones, making the page, the page on the visitor's side, tiled regions, the world map, the presence server, the JSON files reference, troubleshooting, the annex "what each version brought") instead of a pile of "What's new in vNN". No fact removed: 228 titles relocated, the only deletions are the "Tests of vNN" lists; old-plan to new-plan correspondence table in `CLOUD_RAPPORT.md`. References updated in `GUIDE`, `PROCEDURES`, `CREATEURS` / `CREATORS`, `README`, `docs/samples/README*`, `REPRISE.md`; `HISTORIQUE` / `HISTORY` keep their period references, with a note.
- **New** (Klaatou's request): the "Visitors' help" link (`aide.html` next to the shell) is also in the Help window (H key), **even without an "About" file**; the existence of `aide.html` is tested once (`AIDE` in `template.html`) for the Help window and the "About" panel.
- **Fixed**: `tests/samples.py` looked for the old § 27.11 (now § 11.11); two code comments quoted the old manual plan (`gen_tpl.py`, `oar2glb.py`); § 2.1 of the manual said every tool embeds all the texts (false since 1.4.10).
- **Test**: `tests/apropos_liens.py` extended (three sites: about and help, about only, help only); on 1.4.10 it fails 3 times.

### 03/11/2026: version 1.4.10: tool-specific texts; visible "Loading…"

- **Cleanup** (Klaatou's request): `build.py` copied into **every** Python tool the table of **all** the texts of the Python tools; each tool now embeds only its own (`py.<outil>.*`), the common texts (`py.common.*`) and `_name`. Effects: smaller files (`glb2html.py` 670 KB -> 580 KB), and a tool no longer changes number when a text is added to another. The families were already separate (no tool uses another's texts; `glb2tiles.py` loads `glb-stats.py`, which keeps its own texts). Test `tests/textes_outils.py` (new: no foreign text, every cited text present in French and English, `--help` in both languages, `glb2tiles.py --analyse`; it fails on 1.4.9).
- **Fixed** (Klaatou's report): "Loading…" was a bare text, hard to read over the overview of a big region; it is now in a white frame with a black border, centred, in bold (`#msg`, `template.html`). Same frame for the loading error messages.

### 03/11/2026: version 1.4.9: about (links, visitors' help); documents reorganized

- **New** (Klaatou's requests): in the "About this region" panel, the `http(s)://` addresses of the text become links (underlined, new tab, `rel="noopener noreferrer"`, trailing punctuation left to the text; text set as nodes, never interpreted HTML); "Visitors' help" button when `aide.html` is next to the shell (`HEAD` check, over http(s) only); the help button is called "About this region (? key)" (`page.about.btnkey`, `page.about.helpbtn`). Test `tests/apropos_liens.py` (new; it fails on 1.4.8).
- **Documents**: **new** `docs/fr/GUIDE.md` and `docs/en/GUIDE.md` (creating and managing a region, for everyone: packages, OAR to GLB on Windows only, tiles, viewer, standalone page or with a shell, useful options, publishing, presence, role of the tools) and `docs/fr/DEVELOPPEMENT.md` / `docs/en/DEVELOPMENT.md` (deliveries, build, tests, publishing a version); `PROCEDURES_SIMPLES.md` / `SIMPLE_PROCEDURES.md` become the host's procedures (bringing a published region up to date, title, renaming, map, compression, extracting buildings, demo, server on the VM, hosting a creator, with no conversion done by the host); pointers in `PROCEDURES.md`, the `README` files and manual § 38.2.

### 03/11/2026: version 1.4.8: documents (manual, simple procedures, note to creators)

- **Documents** (French and English, `verif_trad.py` with no error): manual § 38 (tiles line, "About this region", `--compress`, `title` key, `--prune-missing`, tried and not tried) and the `title` row of the § 27.3 table; **new** `docs/fr/PROCEDURES_SIMPLES.md` and `docs/en/SIMPLE_PROCEDURES.md` (everyday tasks, one command per block, including hosting a creator on the presence server: message to send and steps to take); creators note (`title`, `about` file); `PROCEDURES.md` (pointer to the short version); `HISTORIQUE` / `HISTORY` (batches 1.4.2 to 1.4.8). No code and no `dist\` modified.

### 03/11/2026: version 1.4.7: displayed title distinct from the room; `--prune-missing`

- **New** (Klaatou's request: "Houses" in the tab, `houses` in the files): optional **`title`** key in `NOM.config.json` (60 characters at most). The tab title becomes `title`, otherwise `room` as before (`gen_tpl.py`, shell: `document.title = C.title || C.room`). `--title` of `glb2html.py`, until now **ignored** in shell and tiles modes (with a warning), writes it to the config; `--update` keeps it when not given again. Without `--title`, no key is added: existing configs do not change. The presence room (`room`) and the file names do not change.
- **New**: `--scan-sites` gives a **new** card the config's `title` as its name (otherwise the file name); existing cards keep their name.
- **New**: `--prune-missing` (with `--scan-sites`) removes from `regions.json` the **local** cards whose region is not found in the folder; external cards are kept; `--dry-run` shows the list without writing. Without this option nothing is deleted, as before. The only new flag of the batch.
- **Removed**: the "`--title` is ignored" warning (text `py.glb2html.avertissement_title_est_ignore_en_mode`, no longer needed).
- **Test**: `tests/titre.py` (new); documents behind: manual § 27 (`title` key), manual (`--prune-missing`), `PROCEDURES`, `HISTORIQUE`/`HISTORY`.

### 03/11/2026: version 1.4.6: `glb2tiles.py --compress`

- **New** (Klaatou's request: the "Houses" region goes from 1,434 MB to about 650 MB, which allows publishing it on GitHub Pages; limit of about 1 GB per site, to be re-checked): the `--compress` option of `glb2tiles.py` compresses, **after** the tiles and the overview are written (also with `--overview-only`), every `.glb` with `gltfpack` and the options `-cc -kn -ke -km -vpf -vtf` (never `-tc`: KTX2 is not read by the viewer; without `-vtf`, `gltfpack` reports texture-coordinate errors). Klaatou's measurements (03/11/2026): 33.2 MB tile → 15.9 MB; overview 23 MB → 4.43 MB.
- **Safeguards**: `gltfpack` is looked up in the `PATH`, otherwise run through `npx -y gltfpack` (Node required); when absent the tool stops **before writing anything** with a clear message and a non-zero code. An already compressed file (`COMPRESSIONS`) is **skipped with a message**, never recompressed; running the tool again on an already compressed folder therefore leaves the tiles unchanged. Written to a temporary file then replaced atomically; an error on one file does not stop the others, leaves the original untouched and gives exit code 3. `gltfpack` warnings are counted and shown.
- **Unchanged**: `X.tiles.json` is not modified (its `bytes` stay those from before compression: the loading budget stays cautious, and the displayed weight follows the received files since 1.4.4); no field added. Named nodes, `extras` and materials are kept (`-kn -ke -km`).
- **Test**: `tests/compress.py` (new: gltfpack absent; `EXT_meshopt_compression` extension, names, extras, materials, triangles, identical index, re-run with no effect, file in error, the page loading the compressed region with the "Tile(s) under the avatar" line). Without `gltfpack` available, the compression part is skipped with a message.

### 03/11/2026: version 1.4.5: "About this region" panel

- **New** (Klaatou's idea): an introduction text for the region, shown on entry. Files next to `NOM.config.json`: `NOM.about.fr.txt`, `NOM.about.en.txt` (one per language; the page tries the current language) then `NOM.about.txt` (fallback). A static site cannot list a folder, so the page tries these addresses with `fetch` (a 404 is silent; an HTML answer from a server that returns its home page instead of a 404 is ignored). **No file: no panel, no button, no checkbox.** First line = title, the rest = paragraphs; plain text only (`textContent`, `white-space: pre-wrap`: a tag written in the text stays visible as is, addresses are not clickable); beyond 20,000 characters the text is cut with "…" (estimate, to be tuned).
- **Panel**: `role="dialog"`, `aria-modal`, opened on entry once loading is over (region with or without tiles); closed by **Esc**, by "Close (Esc)" or by the backdrop; "Don't show again" closes it and remembers the choice **per region** (`localStorage`, key `web3d.about.hide.NOM`, everything in `try/catch`: without storage the page works and the panel shows at every entry). "Show the about panel on entry" checkbox in Settings (checked by default; unchecking it equals "Don't show again").
- **`?` key**: recognised by the printed character (`e.key === '?'`: Shift + comma on AZERTY, Shift + slash on QWERTY), toggles the panel; not with Ctrl, Meta or Alt, not repeated, not in an input field (`INPUT`, `TEXTAREA`, `SELECT`: the chat can type "?"). **F1 rejected** (Edge intercepts it). The key is listed in the help (`page.help.about`), which also gets an "About this region" button (only when an about exists). `H` stays the key help.
- **How**: the shell's `mk()` (`gen_tpl.py`, hence `glb2html.py`) adds `name` and `about` to `BOOT`; `template.html`: `ABOUT` object, `#aboutOverlay` panel, `page.about.*` and `page.help.about` texts in `fr.json` and `en.json`. A standalone page (no shell) has no about.
- **Test**: `tests/apropos.py` (new: no file, fr and en files, fallback, `?` AZERTY and QWERTY, input field, "Don't show again" and reload, Settings checkbox, literal tag, tiles, no `localStorage`, no JavaScript error). Counter-test: it fails on 1.4.4.

### 03/11/2026: version 1.4.4: displayed weight = received weight; viewer: the tiles line from the start

- **Fixed** (a): the weight on the "Tiles: …" line (page and viewer) summed the index `bytes`; after `gltfpack` compression the index keeps the old sizes, so the display showed almost twice the weight actually received. `tilesStatus()` (`core.js`) adds a `got` field (sum of `t.got`, the downloaded size, or of `t.bytes` until the tile has arrived); the display (`template.html`, `viewer_tpl.html`) uses it. **The loading budget stays on the index `bytes`** (Klaatou's decision); `bytes` is neither removed nor renamed; `got` is part of the `tilesInfo()` key.
- **Fixed** (b): in the viewer the tiles line stayed empty until the next change, because the `onTiles` handler is attached after `loadTiles`; the `onTiles` setter (`core.js`) now replays the state when attached.
- **Test**: `tests/tuile_ici.py` (index inflated by 2 MB per tile: `bytes` follows the index, `got` and the displayed line follow the served files; viewer: line present as soon as the handler is attached). Counter-test: without the fix these checks fail.

### 03/11/2026: version 1.4.3: tiles line: one element per line

- **Fixed** (Klaatou's report: the Information / State window was hard to read): since 1.4.2 the tiles line joined everything with "·": "Tiles: … · Tile(s) under the avatar: … · Overview (counted apart): …". Each element now has its own line: loaded tiles (with "in progress" and "failed"), tile(s) under the avatar, overview. Same fix in the viewer (`#tilesLoad`): the tile under the avatar on its own line.
- **How**: `#tilesInfo` is a single `div` whose text is built in `template.html`; elements are separated by a newline, displayed through `white-space: pre-line` (CSS of `#tilesInfo` and `#tilesLoad`). The text copied by the diagnostics keeps the newlines.
- **Test**: `tests/tuile_ici.py` checks the real display (`innerText`: three lines in the page, two in the viewer); counter-test: it fails on 1.4.2.

### 03/11/2026: version 1.4.2: the name of the tile under the avatar in the status panel

- **New** (Klaatou's request): in a region split into tiles, the "Tiles: N loaded / …" line of the Information / state panel (and the viewer's line) now adds "Tile(s) under the avatar: T_3_0_5.glb": the file(s) whose box contains the walking avatar's position (0.5 m tolerance; two names when boxes overlap). No more F12 to know where one is. Outside walking (global view) the mention disappears. `tilesState().here` returns the same list (diagnostics).
- **How**: `tilesStatus()` (`core.js`) computes `here` with `inTile`; the `tilesInfo()` key includes it, otherwise the line would not redraw when crossing a border with nothing loading. Texts: `page.tiles.here` (fr and en); `template.html` and `viewer_tpl.html` (both pages show the same mention).
- **Test**: `tests/tuile_ici.py` (new: synthetic region, 300 m walk in steps, teleport, leaving the walk; compared with an independent computation of the boxes).

### 02/11/2026: version 1.4.1: `CLAUDE.md` removed

- **Removed** (Klaatou's request, after reading it): `CLAUDE.md` served the Claude Code sessions up to v37 (23/10/2026); it said so at its very top. The current state is in `REPRISE.md`, the detail in `CHANGELOG.md` and the histories, the usage in the manual. It also held decisions reversed since (for example the chat arrows going through `viewer.holdKey`, changed in 1.2.1). It stays in the git history. `tests/samples.py` no longer checks it; the manual ("Standalone files", FR and EN) no longer cites it. The file itself is removed with `git rm CLAUDE.md` (or by deleting it before `git add -A`).
## 1.4.0 (02/11/2026)

### 02/11/2026: 1.4.0 release: map nicknames, chat beep, launchers' guard

- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): the two bullets below (the French ones stay in CHANGELOG.fr.md).
- **Release** 1.4.0 gathers the batches noted "Unreleased" since 1.3.0 (described below). `VERSION` goes from `1.3.5` to `1.4.0` (the minor number goes up: features were added). Built files that change compared to 1.3.0: `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `presence_server.py`, `oar2glb.py` and `glb2tiles.py`; the packages (`paquets/`) change too.
- **What is new in 1.4.0**: world map: nicknames of walkers and of visitors in the global view, protected by a key (`--map-names-key` of the presence server, `carte.html#pseudos=KEY`), numbers without double counting ("1 walker", "2 visitors, 1 walking"), several `#` accepted in the map's address; chat: a beep for every message when the page is not focused (setting among the sounds); packages: launcher guard against the repository's source folder ("Download ZIP"), `paquets/README.txt`.

### 02/11/2026: version 1.3.5: chat: a beep for every message when the page is not focused

- **New** (Klaatou's request): a beep for every message from another visitor when the page is not focused (hidden tab or another window in front: `document.hidden` or `!document.hasFocus()`). One note (988 Hz), at most one beep every 2 s; never for one's own messages nor for the history reloaded on connection; if the message mentions the nickname and the "mentions" beep is checked, only that one sounds. Setting "Beep for every message when the page is not focused" among the sounds (`soundMsg`, checked by default, follows the general "Sounds" setting and the volume). The sound remains subject to the browser rule: a first action on the page is needed. `src/template.html` (the `SND` sound system, settings, message reception), `page.opt.sound.msg` FR and EN, manual § 21.6 FR and EN. **Built**: `glb2html.py`, `index.html`, `glb-viewer.html`, `oar2glb.py` and `glb2tiles.py` change.
- **Test**: `tests/chat_bip.py` (new: real presence server, Chromium, fake audio context counting the notes); counter-test: on the previous code the test fails (no beep without focus).

### 02/11/2026: version 1.3.4: standalone map: several # in the address

- **Fix** (Klaatou's finding: address `carte.html?region=X#name=Klaatou#pseudos=SECRET`). The standalone map read the `#` part as a single parameter (`name=Klaatou#pseudos=SECRET`) and did not see `pseudos=`, hence not the nicknames key; the region pages already accepted `#` as a separator (`hashParams`, `src/i18n.js`). `src/gen_tpl.py` now does the same. The manual says so (FR and EN). Test: `tests/carte_pseudos.py`, step 5b. **Built**: `carte.html` changes.

### 02/11/2026: version 1.3.3: world map: nicknames are protected by a key

- **Changed** (1.3.1 gave the nicknames to any page that queries the presence server; Klaatou's request: only to whoever has the key). The `--map-names` option is replaced by `--map-names-key SECRET` (at least 8 characters): the `rooms` answer only contains `names` (walkers, most recent first) and `viewers` (visitors in the global view) if the request presents the right key. The maps read it in the `#` part of their address: `carte.html#pseudos=SECRET`, and likewise behind a region's address for the map opened with M. Without a key or with a wrong key: only the numbers, exactly the same answer. The server compares the key in constant time and stops listening after 5 wrong keys per minute and per address (like the visits log). On a `ws://` address the key travels in clear: `wss://` for a real secret (said in the manual). The old `--map-names` option is kept but does nothing: it gives no nickname and the server writes so at start-up.
- **New**: visitors **in the global view** have their nickname on the map ("global view: ..." line), and a walker who goes back to the global view no longer disappears (the server erased the nickname: `peer.name = ""`, the v33 anonymous-spectators rule). The display nickname is only kept if `--map-names-key` is active, in memory, with no registry or file, and is only given with the key.
- **Tests**: `tests/carte_pseudos.py` rewritten (no key, wrong key, right key, global view, walker back in the global view, 5 attempts per minute, key too short, old option, map in French and English, map opened with M, booby-trapped nicknames). **Built**: `presence_server.py`, `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `oar2glb.py` and `glb2tiles.py` change (embedded translations). FR and EN manual.

### 02/11/2026: version 1.3.2: launchers: guard against the repository's source folder

- **Fix** (Klaatou's finding: a user downloaded `web_3d.main.zip`, the repository's "Download ZIP", and ran the launcher in `paquets/`). That folder only holds the sources, without `site/index.html` or `site/lib/` (which `fabriquer_paquets.py` adds when building the zips): the launcher served an incomplete folder and the page was not found (404). The four launchers (`lancer-region.ps1`, `lancer-galerie.ps1`, `lancer-region.sh`, `lancer-galerie.sh`) now refuse that folder and print "Ce dossier est le CODE SOURCE du depot Web_3d..." with the address of the ready-to-use package (exit code 1 on Windows, 3 on Linux and macOS). `paquets/README.txt` (new, FR and EN) says the same; both repository READMEs warn not to use "Download ZIP".
- **Tests**: `tests/paquets.py` runs the launcher from the source folder (message, exit code, no server), checks the Windows launcher's text and `paquets/README.txt`. **Not tried under PowerShell**: the Windows guard's text is checked, not executed.

### 02/11/2026: version 1.3.1: world map: walkers' nicknames (option) and numbers without double counting

- **New**: `--map-names` option of the presence server (off by default). The `rooms` answer then adds `names`, the walkers' nicknames of each room, most recent first (20 at most). The maps (`carte.html` and the map opened with M) show a line of nicknames under the count: five at most, then "and 2 others". Without the option nothing changes: no nickname in the answer. A nickname is personal data and the server answers any page that asks: the manual says so (world map). Nicknames go through `textContent` (test with a booby-trapped nickname).
- **Changed** (Klaatou's request): a number is no longer counted twice. "1 walker" when every visitor is walking (before: "1 visitor" then "1 walker"), "2 visitors, 1 walking" when there are also spectators, "1 visitor" when nobody is walking; one line, in the cards and in the total. The language key `map.sep` goes away (no longer needed); new keys `map.mixed`, `map.and`, `map.other` and their `page.map.*` equivalents.
- **Tests**: `tests/carte_pseudos.py` (new: real presence servers with and without the option, Chromium, French, English, map opened with M, booby-trapped nickname); `tests/v47.py` and `tests/v52.py`: expected texts updated.
- **Built**: `presence_server.py`, `glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `oar2glb.py` and `glb2tiles.py` change (the translation texts are embedded in them). FR and EN manual.

## 1.3.0 (02/11/2026)

### 02/11/2026: 1.3.0 release: Linux and macOS launchers for the packages

- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): the two bullets below (the French ones stay in CHANGELOG.fr.md).
- **Release**: 1.3.0 (02/11/2026) gathers batches 1.2.1 to 1.2.4 described below; 1.2.3 had already been published on GitHub (tags 1.2.0 to 1.2.2 never existed). `VERSION` goes from `1.2.4` to `1.3.0` (the minor number goes up: features were added). No built file changes compared to 1.2.3: only the packages, tests and documents change.
- **What is new in 1.3.0**: launchers and renaming for Linux and macOS in both packages (`.sh`, `.command`), next to the Windows scripts; the zips mark these files executable; documentation for the three systems. **Not tried on macOS.**

### 02/11/2026: version 1.2.4: Linux and macOS launchers for the packages

- **Packages**: `lancer-galerie.sh` and `lancer-region.sh` (local server on the first free port from 8000 to 8020, `localhost` address, browser opened by Python; `python3` 3.7 or later is needed), `renommer-galerie.sh` and `renommer-region.sh` (the same five changes as the Windows scripts) and their `.command` files for a double-click on macOS. They are ASCII with LF line endings, marked executable (0755) in the zips by `fabriquer_paquets.py`; `.gitattributes` forces LF for `*.sh` and `*.command`. `README.txt`, `galerie.html` and `readme.html` cover the three systems. **Not tried on macOS** (the documents say so); the Windows scripts do not change.
- **Tests**: `tests/paquets.py` checks the files, the permissions in the zip, the syntax (`sh -n`), a real launch (port, MIME types, nothing outside `site/`, next port when the first is taken, stop with Ctrl+C) and the renaming (refusal, full renaming, conflict, back to the original name). Counter-test: without the executable permission, eight checks fail.
- **Documents**: `README` and overview, FR and EN.

### 01/11/2026: version 1.2.3: more rigorous chat test

- **Test** `tests/chat_fleches.py`: it waits for the real presence state (`en ligne`) instead of a help text that exists from the start, gives the page 1.5 s before pressing Enter, and prints the full state (presence, window focus, field, active element, caret) when a check fails. Klaatou's finding: the test failed on his machine while the page worked (diagnostic: Enter opens the field with focus, the left arrow moves the caret, Esc closes it). No change to the page.

### 01/11/2026: version 1.2.2: package documentation (readme.html), movement pad

- **Packages**: `lisezmoi.html` becomes `readme.html` (same name as `README.txt`); its first section is now "What is where" and the settings, starting view, zones and renaming move to the end of the page (sections 6 to 9); new section "Appearing on a world map" (what to send to a shared map: name, complete address, thumbnail, place on the grid, presence), also in `galerie.html` (section 8); the example house's help panel is flagged "to review with your GLB", with how to delete or move it (viewer or `region.zones.json`) and why the coordinates are the page's; links to the repository (convoar, `dist` folder, procedures); `README.txt`: same flag for the panel; `aide.html`: the K key is described as the movement pad.
- **Page help** (H key): `page.help.k` says "movement pad (on-screen arrows)", in French and English; manual (key table); `tests/v46.py`.
- **Test** `tests/chat_fleches.py`: it checks that `websockets` is installed and that the presence server answers, and says so clearly otherwise (failure seen on Klaatou's machine: without a presence server, the Enter key does not open the chat).
- **Repository**: `paquets-sources.zip` (a delivery archive, committed by mistake at the root) is removed by this patch; `.gitignore` now ignores it.

### 01/11/2026: version 1.2.1: chat, help and README.txt of the packages, README

- **Fix** (chat): while typing in the chat, the arrows moved the avatar instead of the cursor in the text (a v33 decision: you could walk while writing), which made it impossible to correct a message (Klaatou's finding). They now stay in the text while the input is open; Esc closes it and gives the arrows back to walk mode. `template.html` (the chat's key handler), help (`page.help.chat.arrows`), FR/EN manual (§ 18.5, § 22.6 and the key table). Tests: `tests/chat_fleches.py` (new, with a real presence server) and `tests/v33.py` (two checks inverted).
- **Packages**: `LISEZMOI.txt` becomes `README.txt` (international name), gives the addresses of the help (`aide.html`) and of the documentation, and says where to find the help in the 3D world (the “?” panel); `aide.html`: the K key is described exactly (shows or hides the arrow buttons), the chat follows the new help.
- **Documents**: the FR/EN `README` presents the two packages right under the demo; `PROCEDURES` § 12, step 4: creating the GitHub release step by step.
## 1.2.0 (01/11/2026)

### 01/11/2026: 1.2.0 release: clickable image zones, numbers, `dist/` and ready-to-use packages

- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): the three bullets below (the French ones stay in CHANGELOG.fr.md).
- **Release**: 1.2.0 (01/11/2026) gathers batches 1.1.1 to 1.1.8 described below. `VERSION` goes from `1.1.8` to `1.2.0` (the minor number goes up: features were added). No built file changes compared to 1.1.8.
- **What is new in 1.2.0**: optional `link` key on an `image` zone (a click or E opens a page); image zone numbers (a Settings box, drawn flat); the zone placement click also works while walking (viewer); `dist/` is tracked by git (`tests/dist_a_jour.py` test); `build.py` writes LF everywhere; ready-to-use packages `galerie-photos.zip` and `region-simple.zip` (sources in `paquets/`, `fabriquer_paquets.py` script).
- **Documents**: manual (`link` row of § 27.3, § 37.1), `PROCEDURES` (§§ 6 and 12), README, zones sample and samples README, overview, histories, FR and EN.

### 01/11/2026: version 1.1.8: ready-to-use packages in the repository

- **Change**: the sources of two packages are in `paquets/`: `galerie-photos` (a 30-photo gallery: zones, generic images, sign, help panel, `galerie.html` page) and `region-simple` (a region from a GLB named `region.glb`: sample GLB, template config, `lisezmoi.html` documentation, help zone on the example house). Each has a visitors' help (`aide.html`, opened by a “?” panel), its creator documentation (`galerie.html`, `lisezmoi.html`), a renaming script (`renommer-*.bat`), a Windows launcher (`lancer-*.bat`, PowerShell mini-server on `localhost`, ports 8000 to 8020) and a `presence/` folder.
- **`fabriquer_paquets.py`** (root) assembles the zips into `paquets-zip/`: sources + `index.html`, `favicon.ico` and `presence_server.py` from `dist/`, `lib/three-X/` written by `glb2html.write_modular_lib`, `VERSION.txt`, the presence server's version in the notices, `.bat` and `.ps1` as CRLF, zip dates = the version's date: two builds give identical zips.
- **Test** `tests/paquets.py` (new): build, structure, JSON, zones and region consistent with their files, presence off, no `file://` or real host name in the texts, launchers in ASCII and CRLF, faithful copy of `presence_server.py`, opening in Chromium (click on the gallery's help panel, walking in the region).
- **Documents**: "Ready-to-use packages" section of the FR/EN `README`, `PROCEDURES` § 12, overview, histories (batches 1.1.6 to 1.1.8). `.gitignore`: `!paquets/**` exception and `paquets-zip/`; `.gitattributes`: `.bat` and `.ps1` as CRLF.

### 01/11/2026: version 1.1.7: `build.py` writes LF everywhere

- **Fix**: `build.py` wrote the `.py` files of `dist/` and `glb-viewer.html` with `write_text`, i.e. as CRLF on Windows, while `.gitattributes` forces LF in git: every `git add` printed "CRLF will be replaced by LF" for six `dist/` files. All built files (and `VERSIONS.json`, the fingerprint file) are now written as bytes, LF everywhere. `dist/` bytes do not change on Linux; on Windows, no more warnings.

### 01/11/2026: version 1.1.6: `dist/` in the repository

- **Change**: the `dist/` folder (built files: viewer, generator, presence server, tools) is now tracked by git (removed from `.gitignore`): a creator who downloads the repository has everything, with no `python build.py`. Klaatou's decision: the presence server was hard for a novice to find (the source `src/presence_server.py` does run, but the docs pointed to `dist\`, which did not exist without building).
- **Test**: `tests/dist_a_jour.py` (new) builds into a temporary folder and compares byte for byte with `dist/`: fails if `dist/` is stale compared to `src/`. Run it before every commit; after each batch, `python build.py` then `git add -A dist`.
- **Documents**: FR/EN `README` (the ready-to-use files are in `dist/`), `PROCEDURES` § 6 step 1 FR/EN (where to find `presence_server.py`).

### 31/10/2026: version 1.1.5: histories, procedures, overview, image tests

- **Documents**: `HISTORIQUE`/`HISTORY` (batches 1.1.1 to 1.1.5), `PROCEDURES` (steps 5 and 6: link, numbers), `VUE_ENSEMBLE`/`OVERVIEW` (image zones: link and numbers), FR and EN, `verif_trad.py` OK.
- **Tests**: `image_zone.py` and `image_dossier.py`: the test images were called `reg-only.png`, `dossier-only.png`, `dossier-only2.png`; since the caption comes from the file name, the text after the hyphen ("only") creates a caption strip (1024 px wide, `core.js` `W2`) that the test read instead of the image. Names without a hyphen: `image_dossier` passes entirely, `image_zone` keeps only the known `file://` console error (refused `HEAD` request, no visible effect).

### 31/10/2026: version 1.1.4: image zone numbers laid flat

- **Fix**: image zone numbers are now flat planes in the image's plane (same direction as the image), no longer camera-facing labels: seen at an angle those sank into the image and the wall and the tens digits (19, 20, 21) were cut off (Klaatou's finding). `core.js`: `makeNumber`. `zones_numeros.py` test: checks the orientation.

### 31/10/2026: version 1.1.3: image zone numbers, placing by click while walking

- **Change**: new **"Image zone numbers (to find them)"** box in the exported page's Settings (unticked at every opening, never remembered; absent if the region has no image zone): a big number in front of each image zone, even if its image is missing, to find positions 1, 2, 3... without the viewer. Number = the one in the targeted file name, otherwise the display name, otherwise the `id`. Hidden by the scenery (`depthTest`), not clickable (`core.js`: `zoneNumText`, `makeNumber`, `setZoneNumbers`; `template.html`).
- **Fix** (viewer): the zone placement click was ignored while walking although the button stayed on "Placement ACTIVE". It now places while walking too (ray through the screen centre when the mouse is captured). `viewer_tpl.html`.
- **Tests**: `tests/zones_numeros.py`, `tests/pose_promenade.py` (new). **Not tried**: Edge, Windows, real mouse capture (simulated), graphics card.

### 31/10/2026: version 1.1.2: documents on a picture's link

- **Documents**: FR/EN manual (field table: `link` row; § 37.1: the link, its address rules, placing in global view or while walking, the `lien_image.py` test); `docs/samples/region.zones.sample.json` (the `painting-1` zone carries a `link`); samples README FR/EN. `HISTORIQUE`/`HISTORY`: still to do.
- **Finding documented, not fixed**: the placement click is ignored while walking (`viewer_tpl.html`, `viewer.walking`) while the button stays on "Placement ACTIVE"; only the P key places. Fixing the button or allowing click placement while walking: Klaatou's decision pending.

### 31/10/2026: version 1.1.1: link of a picture (`image` zone)

- **Change**: an `image` zone accepts an optional `link` key (an `http(s)` address or a page relative to the page, for example `galerie.html`). Clicking the picture, or pressing E in front of it, opens the link in a new tab, like a `url` zone; tooltip and hand cursor on hover. Editor: field "Link (page opened on click or E, optional)". `link` is only written to the zones when filled in (`core.js` `cleanZone`, `gen_tpl.py` `clean_zones`): existing zone files do not change. An older page ignores `link` (the picture shows with no action). **Warning**: an older editor (`glb-viewer.html`) that saves zones loses the `link` keys: keep the viewer and the page at the same version.
- **Fix**: a picture without a link is no longer a "near zone": no more "click or E: Image 8" prompt in front of it (E had no action, `zoneTick` in `core.js`). A picture whose image is missing is not clickable.
- **Security**: only `http(s)` addresses pass (`okUrl`); `javascript:` is refused ("Invalid link" message).
- **Test**: `tests/lien_image.py` (new). **Not tried**: Edge, Windows, graphics card, tiles mode.

## 1.1.0 (31/10/2026)

### 31/10/2026: 1.1.0 release: bilingual documents up to date

- **GitHub release notes** (to attach: `galerie-photos.zip` and `region-simple.zip`, built by `python fabriquer_paquets.py`): the three bullets below (the French ones stay in CHANGELOG.fr.md).
- **Release**: 1.1.0 (31/10/2026) gathers batches 1.0.1 to 1.0.4 and those of 30/10/2026 described below. `VERSION` goes from `1.0.4` to `1.1.0` (the minor number goes up: features were added). No built file changes: `VERSIONS.json` stays as it is (`glb2html.py` and `glb-viewer.html` 1.0.4, `index.html` 1.0.3, `carte.html`, `presence_server.py`, `oar2glb.py`, `glb2tiles.py` 1.0.1).
- **What is new in 1.1.0**: `image` zone (a picture on a wall, placed by click; `medias` subfolder; flexible name, "bare number" mode and `imageExts`; caption in the file name or in `12.txt`; images, captions and `.glb` always revalidated); editor: region folder and image preview; `--solid-materials` (`solidMaterials` key); pointer: building name (root object); clear message when WebGL is unavailable; one version number per file (`VERSIONS.json`) and a mark for every file; presence server: console (terminal sequences, `version` command) and "http request" lines behind a relay; note for creators.
- **Documents**: manual § 37 (new) and §§ 3, 27.3, 27.4, 34.4, 36.5; `PROCEDURES` §§ 4, 5, 9, 11 (the `version` command is compared with `build.py`'s list, no longer with the `REVISION` file); histories; README; `docs/samples/README`; overview; `CLAUDE.md`; `REPRISE.md`; all in French and English. `REFERENCE_OPTIONS.md` did not change (the `--solid-materials` line is already there).

### 31/10/2026: version 1.0.4: one version number per file

- **Change**: every built file that carries a version number (`glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `presence_server.py`, `oar2glb.py`, `glb2tiles.py`) shows **its own** number, which changes only when the content of THAT file changes. `VERSION` stays the batch counter. Before, `build.py` wrote the batch number in all these files, even when their code had not moved.
- **Mechanism**: `build.py` builds everything with a neutral number, computes each file's fingerprint and compares it with the one in `VERSIONS.json` (new repository file: last fingerprint and number of the batch that modified the file). Only a file whose fingerprint changed takes the current batch number; then everything is built again with the real numbers. `python build.py` prints each file's number and marks those modified in the batch; it updates `VERSIONS.json` (to commit with the batch, except with `--out`). Option `--empreintes FILE`: writes the neutral fingerprints and stops (used to rebuild the history).
- **Numbers rebuilt from the history** (each batch 1.0.0 to 1.0.3 built with a neutral number): `glb2html.py` 1.0.3, `glb-viewer.html` 1.0.3, `index.html` 1.0.3, `carte.html` 1.0.1, `presence_server.py` 1.0.1, `oar2glb.py` 1.0.1, `glb2tiles.py` 1.0.1. In this batch, `glb2html.py` and `glb-viewer.html` move to 1.0.4 (the build code changed); `index.html` is byte for byte the 1.0.3 one.
- **Detail**: the number shown by a page (\"Copy diagnostics\") is that of its file: exported page = `glb2html.py`, modular shell = `index.html`, viewer = `glb-viewer.html`. `core.js` carries the `__CORE_VERSION__` marker for this (replaced when the page or shell is generated); `gen_tpl.py` gets the `SHELL_VERSION` and `MAP_VERSION` constants.
- **Test**: `glb2tiles`, `oar2glb`, `v34`, `v36_viewer_lang`, `v37`, `v39` and `image_diag` read the right file's number in `VERSIONS.json` instead of the `VERSION` file.

### 31/10/2026: version 1.0.3: images, captions and `.glb` up to date also when the replaced file is older

- **Fix**: 1.0.2 revalidated with `cache: 'no-cache'`, which only detects a **newer** file: a server (`http.server`, measured) answers "not modified" for a file older than the browser's copy, e.g. a previous folder put back with its old dates. Now, before each image, caption or `.glb`, the page sends a `HEAD` request without cache, builds a fingerprint (`ETag` or `Last-Modified`, plus size) and reads the file at the address `file?v=fingerprint`: from the cache if the fingerprint is known (no re-download of an unchanged file), from the network otherwise. A replaced file, older or newer, gets another fingerprint hence another address. Without a possible fingerprint (no `ETag` nor `Last-Modified`, `HEAD` refused): `cache: 'reload'`, always right but a full download at every opening. A missing file (404) is detected by the `HEAD`, without downloading.
- **Unchanged**: tiles, `index.html`, `lib/` and `favicon.ico` keep the browser's normal cache.
- **Test**: `tests/image_cache_vieux.py` (older file, unchanged file not downloaded again, server without `Last-Modified`); `tests/image_zone.py` also waits for the image-less zone to be hidden before reading it.

### 31/10/2026: version 1.0.2: images, captions and `.glb` always revalidated (no more stale cache)

- **Fix**: an image replaced under the same name (a copy keeps the file's old date) stayed displayed until the browser cache was cleared, even after Ctrl+F5: an `img` tag has no cache setting. The page now requests each image with `fetch` and `cache: 'no-cache'` (the browser revalidates with the server: unchanged file = "not modified" answer, no new download), then loads it from a `blob:` address. Same setting for the caption text files and for the whole `.glb` of the modular page. An HTTP error is still a failure (next candidate); if `fetch` is impossible (another site without CORS, `file://`), the previous direct load is the fallback; `data:` and `blob:` addresses unchanged.
- **Unchanged**: tiles (tiled regions), `index.html`, `lib/` and `favicon.ico` keep the browser's normal cache.
- **Test**: `tests/image_cache.py`; `tests/image_medias.py` and `tests/image_numero.py` now read the file read from the image diagnostics (`imageDiag`), the image address having become `blob:`; `tests/image_diag.py` reads the number from `VERSION` instead of hard-coding it; `tests/image_zone.py` waits for all images before reading them.

### 31/10/2026: version 1.0.1 (batch number) and image diagnostics

- **Change**: from this batch on, `VERSION` gets a patch number with every delivered patch (`1.0.1`, `1.0.2`...), to see at a glance whether the generator, the page and the viewer are up to date: the version shows in the generator's `[OK]` line, in the page help, in the viewer title and in "Copy diagnostics"; `config.json` receives it (`--update` reports the change). Klaatou's decision of 31/10/2026 (it replaces rule 15 "never on my initiative" for these patch numbers). Publication (tag, `1.1.0` since features were added) remains his call.
- **Addition**: "Copy diagnostics" lists one line per image zone: zone, target, file actually read (`medias` folder or region folder) and caption with its source (file name or text file), or hidden.
- **Test**: `tests/image_diag.py`.

### 31/10/2026: `medias` subfolder of the region

- **Addition**: images of `image` zones and their text files (`12.txt`) go in a **`medias`** subfolder of the region (next to the `.glb`). The page, the editor and the generator look in `medias/` first, then in the region folder: images already in place keep working. The name in the zone stays the file name (`12`, `12-Titre.jpg`), without `medias/`. Optional config key `mediaDir` (`"mediaDir": ""`: no subfolder; another name, e.g. `"medias2"`, for the page and the editor; the generator always looks for `medias`). Search order for a bare number: every extension in `medias/`, then every extension in the region folder.
- **Test**: `tests/image_medias.py`.

### 31/10/2026: "number only" mode: the page finds the image and its title itself

- **Addition**: an `image` zone whose name has no extension (`12`) no longer needs completing: the page tries `12.jpg`, `12.jpeg`, `12.png`, `12.webp`, `12.gif`, `12.avif` in that order and keeps the first file found (optional config key `imageExts`, e.g. `"imageExts": "png,jpg"`; absent: the order above). Missing extensions show up as 404 responses in the browser console: that is expected. Works over `http` only, like every image.
- **Addition**: caption in a neighbouring text file: the first non-empty line of `12.txt` (UTF-8, at most 200 characters) becomes the caption under the image; without `12.txt` the caption comes from the file name after the first dash (`12-Titre.jpg`). The text file is read at every page load: editing `12.txt` is enough, no need to run the generator again. In the editor both are read from the chosen region folder.
- **Change**: when `12.jpg` (or another extension) exists, the editor and the generator **leave** the name `12` (and say so); they only complete names like `12-Titre.jpg`, which the page cannot guess.
- **Test**: `tests/image_numero.py`.

### 30/10/2026: the generator completes image names without extension

- **Addition**: `glb2html.py` itself completes the name of an `image` zone written without an extension (`12`) from the files of the page's folder (the one of `-o`, next to the `.glb`): `12-Cezanne - Apples and Oranges.jpg`. Same rule as in the editor (jpg, jpeg, png, webp, gif, avif, bmp; `12.ext` or `12-…`; `12` does not take `120-…`; first in alphabetical order, reported). Applies at generation, with `--update`, `--zones-only` and for modular zones; a hosted page cannot list a folder, so the generator writes the real name. It prints each completed name, duplicates and names with no file (left as is). A name with an extension, a path or an address is never changed. After **adding** an image to the folder, run the generator again.
- **Test**: `tests/image_noms_gen.py`.

### 30/10/2026: flexible image: names without extension are completed after choosing the folder

- **Fix**: with `patch_image`, a name typed without an extension (`12`) stayed as is when the region folder was not yet authorised in the editor session (cause read: `regionDirQuiet`, `viewer_tpl.html`, only returns an already-authorised folder), and nothing retried afterwards. Now: (1) after "Choose the region folder", every image name without an extension is completed at once; (2) opening a zone whose name has no extension completes it when the folder is already authorised; (3) until it is completed, the line under the "Image" field says so plainly.

### 30/10/2026: flexible image field and caption (`1` → `1.jpg` or `1-Titre.png`)

- **Addition**: in the editor's `image` zone you can just type `1`. With the region folder chosen, the editor looks for `1.jpg`, `1.png`, `1.webp`... (jpg, jpeg, png, webp, gif, avif, bmp, case-insensitive) or `1-Nom.jpg` (`1` does not take `10-…`), and **writes the real file name** into the zone: the exported page has no list to read. Several files match: the first in alphabetical order is taken and the editor says so. No file, or no folder chosen: the editor says so and leaves the text as is. A name with an extension, a path or an address is never changed.
- **Addition**: small caption under the image, in the editor and in the exported page: the text between the first `-` of the file name and the extension (`1-Soleil_couchant.jpg`: "Soleil couchant", `_` becomes a space). No dash: no caption. Image not found in the exported page: the caption disappears with it.
- **Test**: `tests/image_legende.py`.

### 30/10/2026: materials made opaque (`--solid-materials`): end of seeing through BLEND walls

- **Addition**: option `--solid-materials TEXTES` (config key `solidMaterials`, empty by default: nothing changes). Materials whose name contains one of the texts (comma-separated, case-insensitive; `=name`: exact name) are drawn solid: `transparent = false`, `depthWrite = true`, `alphaTest = 0.5` (texels at least half transparent are cut out, the rest is solid; without this threshold the zero-alpha texels, black underneath, made a black plate). Applies to the exported page, the editor and the tiles; live-changeable through `setCfg` (a material removed from the list goes back to its original state). Foliage keeps its own treatment. `--update` keeps the key. In the editor, the "Materials drawn solid" field of the settings (render section, under the foliage threshold) sets it live; it is saved with the settings and exported as `--solid-materials`.
- **Fix**: a wall whose glTF material is `BLEND` let you see the counter, the plinth and the lighting through it (reproduced on `Mesh_Store.glb`, material `pbrmat-229153941891471516`). Cause read in the code: `GLTFLoader.js:3514-3517` (three 0.160.0) sets `depthWrite = false` on every `BLEND` material and `core.js` only reset it to `true` for foliage: the wall does not fill the depth buffer and the transparent objects behind it are drawn over it. Not the alpha (the `OPAQUE` copy), not back faces (`doubleSided: true` changes nothing in the render).
- **Test**: `tests/solid_materiaux.py`.

### 30/10/2026: the pointer gives the name of the root object; hole guide unchecked by default

- **Addition**: the pointer tag (exported page, `--names`) and the editor's "Visé" panel now show the **root object** name in bold (the topmost named ancestor, i.e. the building name as `extraire_batiments.py --list` gives it), and the sub-element in small ("part: prim0-mesh"). Before: the sub-element in bold and only the nearest parent. Technical wrappers (model, tiles) are ignored. Names used by zones (`mesh` field) are unchanged. Key `page.pick.parent` replaced by `page.pick.part`. Test: `tests/pointeur_objet.py`.
- **Change**: the viewer's "Show the hole guide (not exported)" box is unchecked by default (`guide: false`). A value already saved in a settings file still wins.

### 30/10/2026: "image" zone, preview from the region folder (editor)

- **Addition**: in the editor (`glb-viewer.html`), the button "Choose the region folder (image preview)", under the "Image" field of an `image` zone, reads the images from the region folder, next to the `.glb` (subfolders accepted, `..` refused), instead of looking them up next to the page. The folder is read-only and remembered per region together with the zone-saving one (Edge and Chrome only); without it, or if the image is not there, nothing changes. Exported pages are unchanged. Test: `tests/image_dossier.py` (OPFS stand-in folder; the real folder dialog is not tried).

### 30/10/2026: "image" zone, editor label

- **Fix**: in the editor, the label of an `image` zone is no longer cut off when the wall has relief in front of it (depth test off for this label). Test: `tests/image_zone.py`.

### 30/10/2026: "image" zone, region folder

- **Fix**: in a page that loads a region through the shell (`index.html?region=folder/NAME`), the pictures of `image` zones are looked up in the region folder, next to the `.glb`, not next to the page; a page inside the region folder or a standalone file is unchanged. The editor shows, under the "Image" field, the exact address the image is looked up at. Test: `tests/image_zone.py` (region in a subfolder, shell at the root).

### 30/10/2026: mark (fingerprint) of every built file

- **Added**: `build.py` computes a mark for every file in `dist\`, the first 8 characters of its SHA-256, and lists them at the end of the build. `presence_server.py`, `oar2glb.py` and `glb2tiles.py` show it (`--version`, the console "version" command, first line of the log, start-up line): it changes if and only if the file changes. The `REVISION` file and its rule are gone. Test: `tests/marque.py`.

### 30/10/2026: clear message when WebGL is unavailable

- **Fix**: when the browser refuses to create the WebGL context (hardware acceleration off: recent Chromium browsers no longer fall back to software rendering), the region page and the viewer show a message with the ways out (another browser, the `--enable-unsafe-swiftshader` option, acceleration back on) instead of staying on "Loading…" or doing nothing (`core.js`, `webglMissing`). Test: `tests/webgl_absent.py`.

### 30/10/2026: "image" zone

- **Added**: `image` zone type, a picture laid flat against a wall. Placed by clicking a wall in the editor (turned to the face hit, 2 cm in front; floor and ceiling refused), width and height adjustable (height 0 = from the image), file relative to the page or http(s) or `data:` address. Missing image: nothing in the exported page, a panel in the editor. Opened from disk, the page cannot load the image (the browser refuses it): nothing is shown. Test: `tests/image_zone.py`. Documents not updated yet (see `REPRISE.md`).

### 30/10/2026: moderation console, version and revision

- **Fix**: the sequences the terminal sends into the server console (replies to tmux, arrow keys, mouse wheel, text colour) are removed from the line before it runs; before, they made the first commands answer "unknown command" (`presence_server.py`, `clean_console_line`).
- **Added**: `version` console command, and first line of `aide`: the version followed by the **revision**, taken from the new `REVISION` file at the root (date dd/mm/yyyy and letter, `30/10/2026a`) and replaced by `build.py` in the `dist\` file. The revision changes with every patch that modifies the shipped code; `VERSION` and the tag still change only at a release. It is also shown on the start-up line and with `--version`. Test: `tests/console.py`.

### 30/10/2026: address of the "http request" lines behind a relay

- **Fix**: behind a relay (`--proxy-header`, for example Tailscale Funnel), the "http request" lines showed the relay's address (`127.0.0.1`) instead of the visitor's, and the "since the last line for this address" count mixed all visitors. They now show the first address of the header, like WebSocket connections (`presence_server.py`, `empty_conn_ip`). The "empty connection" and "unreadable request" lines have no header read: they keep the relay's address. Only visible with `websockets` 14 and 15. Test: `tests/http_proxy.py`. `VERSION` does not change.

### 30/10/2026: VM, black screen

- **Documents**: `PROCEDURES` § 11, item 8: the black VM console screen was seen twice, what was ruled out (screen blanking, text console), what brought it back (Ctrl+Alt+Del from VMware) and the two commands to run before doing it. Cause still not established. No code change, no version number change.

### 29/10/2026: note for creators

- **Documents**: new note `docs/en/CREATORS.md` (and `docs/fr/CREATEURS.md`) to give to a creator welcomed on a presence server: origin to give, room prefix and `room`, `--presence-url`, refusals shown by the page, visit log, what the server records (code defaults, then the choice of Klaatou's demo server), what the creator does not control, what was tried. Linked from manual § 34.5. No code change, no version number change.

### 29/10/2026: alignment of the service file

- **Documents**: `web3d-presence.service` (repository root): `NOM_USER` becomes `UTILISATEUR`, as in `PROCEDURES` § 11 and `REPRISE.md`. No code change, no version number change.
## 1.0.0 (29/10/2026)

### 29/10/2026: 1.0.0 numbering, documents revised

- **Numbering**: v52 becomes **1.0.0** (the `v14` to `v52` tags stay). `X.Y.Z` scheme (major.minor.patch): a release that adds a feature gives `1.1.0`, `1.2.0`...; a release of fixes only gives `1.0.1`; a change that breaks existing things (renaming without an alias, incompatible file format) gives `2.0.0`. `VERSION` is written `1.0.0 (29/10/2026)`, the tag `v1.0.0`. `VERSION` and the tag only change when Klaatou decides on a release; the intermediate batches stay "Unreleased" entries. The names of `patch_vNNx.py` and `tests/vNN.py` do not change. Manual § 36.5.
- **Documents**: `PROCEDURES` (FR and EN) revised: header, tag command, version example, G / V / M / R keys, bans (exact IPv4, IPv6 by `/64`), new paragraph "Debian 13 VM: permanent service with a moderation console" (tried on 29/10/2026: `reboot`, `tmux kill-server`); overview, manual titles, `CLAUDE.md` updated; new `docs/samples/README.fr.md` and `docs/samples/README.md` (presentation of the 13 example files, checked by `tests/samples.py`).
- **Documents**: `PROCEDURES` § 11 (FR and EN): texts of `lance_presence.sh` and of the `web3d-presence.service` unit of the Debian 13 VM (user and folder replaced by `UTILISATEUR`), `tmux` added to the `apt` packages.

### 29/10/2026: `pseudos` command

- **Presence server**: the `pseudos [filtre]` console command (aliases `names`, `noms`) lists the reserved names: name as written, owner's `#XXXX` code, last seen, automatic release date, "(connected)" if the owner is online; the filter keeps the names containing a piece of text. Completes `oublier <pseudo>`. `tests/oublier.py` extended. Manual § 36.2. **Restart the presence server.** Requested by Klaatou.

### 29/10/2026: IPv6 by `/64`, `oublier` command, connection attempts stop

- **Presence server, IPv6**: `--max-per-ip` and bans (`bannir`) now count IPv6 by `/64` prefix (`ip_group`): a subscriber who changes the end of his address no longer dodges them. IPv4 unchanged; an IPv4 written as IPv6 counts as the IPv4; an old ban keeps its exact address. The console and the log keep the full address. `tests/ipv6.py` (new). Manual § 36.3. **Restart the presence server.**
- **Presence server, `oublier <pseudo>` command**: releases a reserved name without stopping the server or touching `presence_identities.json` (written to the log; says if the owner is connected). `tests/oublier.py` (new). Manual § 36.2.
- **Page, connection attempts**: after **5 attempts** without ever connecting (12 if the connection had opened and was lost), the page stops instead of retrying forever (`core.js`, `PRES_TRIES_NEVER` and `PRES_TRIES_LOST` constants); the name box says "attempts stopped: reload the page to try again". `tests/essais_presence.py` (new, one minute). Manual § 36.4. Requested by Klaatou.

### 29/10/2026: `carte.html`, selectable addresses

- **`carte.html`**: the address shown by the "Show addresses" checkbox was **inside the link** of the card: inside a link, a click-drag does not select text (it was not the zoom: a test without the zoom behaved the same). It is now shown **under the card, outside the link**: selectable and copyable; the hover zoom stays on the card. Each card is wrapped in a cell (`.cell`). **Redrawing the grid also cleared the selection** (at every presence-server poll): the grid is only redrawn when the data changed (`lastSig` signature), and never while text in the grid is selected (`drawLater`). The zoom no longer disappears at every poll. `tests/v52.py` (section 10), `tests/v47.py` adapted. Requested by Klaatou.

### 29/10/2026: "3D" icon of the pages, replaceable by a `favicon.ico` file

- **All pages** (shell `index.html`, standalone page, `carte.html`, `glb-viewer.html`): a "3D" icon (white text on dark blue) is embedded by default (a small SVG in the `<link rel="icon">` tag); **if a `favicon.ico` file sits next to the page, it adopts it**: to change a site's icon, just replace that file, without rebuilding any page. `python build.py` writes a sample `favicon.ico` in `dist\` (16, 32, 48 and 64 px, from `src/favicon.ico`); copy it with `index.html`. Without that file the page keeps the embedded icon but the web server sees an unanswered `favicon.ico` request (as before). Safari was not tried. `tests/icone.py` (new). Manual § 36.1. **For the online demo**: copy `index.html`, `carte.html` and `favicon.ico` from `dist\`, rerun `ajout_og.py` (see `REPRISE.md`, point 11).

### 28/10/2026: the G key becomes a toggle

- **Page and viewer (`core.js`)**: while walking, **G** captures the mouse if it is free and **releases** it if it is captured (`toggleMouse`). The "Capture the mouse" button only captures: a captured pointer cannot click, so its label does not change. Status and help texts, manual (keys, § 19.4, arrows pad), `CLAUDE.md` and `tests/v34.py` adapted. Requested by Klaatou.

### 28/10/2026: the mouse is captured only on request

- **Page and viewer (`core.js`)**: a click in the view, while walking, no longer captures the mouse (the first click used to). Capturing is on purpose: the **G** key or the "Capture the mouse" button. Without capture, a click, a double-click (teleport) and a click on a zone work where the cursor is, and dragging with the button held turns the view (as after Esc). Help, status and viewer bar texts, manual (keys, § 19.4, § 29), `CLAUDE.md` and `tests/v34.py` adapted. Requested by Klaatou.

### 28/10/2026: presence server, unreadable requests

- **Presence server**: a request that is not HTTP (Windows Remote Desktop probe `mstshash`, start of a TLS connection, arbitrary bytes) wrote a full trace (`InvalidMessage`, "did not receive a valid HTTP request"). An "unreadable request" line replaces it: recognised kind and start of the request, at most one per minute, per address and per kind. Seen on Klaatou's server (probes from the Internet). `tests/v51_vides.py` and `tests/v52_http.py` adapted. Manual § 35.5. **Restart the presence server.**

### 28/10/2026: `carte.html` without a presence server

- **`carte.html`**: the "Arrival alert (sound and marker)" checkbox only appears if at least one region has a presence server (the online demo has none). `tests/v52.py` (section 9); manual § 35.2.

### 28/10/2026: online demo

- **Demo**: separate repository `Klaatou/Web_3d_demo` published with GitHub Pages (`https://klaatou.github.io/Web_3d_demo/`): PalmIsland and Hobbit regions linked by portals with relative targets, world map, no presence server. **README FR and EN**: "Try the online demo" link, clickable GIF.

### 27/10/2026: link to the GIF's source

- **README FR and EN**: in the GIF caption, "Outworldz" links to the site's OAR page.

### 27/10/2026: demonstration GIF in the READMEs

- **README FR and EN**: GIF of the PalmIsland region (`docs/images/PalmIsland_demo.gif`) under the title, with alternative text and caption (source: Outworldz site).

### 27/10/2026: oar2glb, convoar not found

- **`oar2glb.py`**: the default path of `convoar.exe` is no longer written in the code (it was a personal path): the `CONVOAR` variable, otherwise `convoar` from the PATH, otherwise `convoar.exe` next to `oar2glb.py`. When it is not found, the message says what it is for, gives the download address and the `--convoar CHEMIN` option. Help, manual and README updated; `tests/correctifs_v52.py`.

### 27/10/2026: history (table) and README

- **Documents**: in `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md`, the v49 to v52 rows were under the "Useful commands" heading, outside the table (which stopped at v48): they are back in the table, with the "after v52" rows. README FR and EN: `--convoar CHEMIN` in the convoar prerequisite note.

### 27/10/2026: history up to date

- **Documents**: `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md`: "after v52" rows (overview, credits, convoar prerequisite, line endings, corrective batch).

### 27/10/2026: corrective batch after the audit

- **Presence server**: no control character left in the log (terminal escape, bell); since the v52 "http request" line an HTTP request could put them there through its path. Creators: an origin `null` written without quotes is reported and ignored.
- **`.gitignore`**: adds `*.zones.json` (the real zone files, with possible Home Assistant addresses; `zones*.json` did not cover them) and `*.jsonl` (chat history, visit log), except `docs/samples/*.jsonl`.
- **Documents**: README FR and EN (Python 3.9 or later, files never to commit, convoar note on three lines); manual § 20.8 (non-existent option removed), § 34 (`null` in quotes), § 35.5 (log without control characters).
- **Tests**: `tests/portail_interne.py` and `tests/v24.py` dismiss the light rendering offer, the on-screen controls and the Information window, which covered their target (v41, v42, v46); `tests/v33.py` checks the grid rebuild at normal speed and expects the v40 help text; new `tests/correctifs_v52.py`. Code: duplicate imports and unused variables removed (`gen_tpl.py`, `oar2glb.py`, `glb-stats.py`).

### 25/10/2026: credits in the READMEs

- **README**: "Credits" section (French and English).

### 25/10/2026: one-page overview

- **Documents**: `docs/fr/VUE_ENSEMBLE.md` and `docs/en/OVERVIEW.md`: what works, what has been tried or not, what is left to do (test from the VM, note for creators, mouse, public demo, numbering, release), where to read what. No code change, no version number change.
## v52 (25/10/2026)
### 25/10/2026 : région en tuiles renommée, vue d'ensemble reliée aux tuiles
- **Page et viewer (`core.js`, `loadOverview`)** : le fichier `X.overview.glb` porte dans chaque nœud le chemin de sa tuile tel qu'il était au découpage (`extras.tile`, « X.tiles/T_3_0_0.glb »). Après un renommage des dossiers et des chemins de l'index (le binaire restant intact), plus aucune cellule n'était reliée à sa tuile : la vue d'ensemble restait visible sous les tuiles détaillées et les surfaces se recouvraient (moirures, plaques sombres, surtout sur le terrain et les rochers). La cellule est maintenant retrouvée par le nom du fichier de la tuile quand le chemin complet ne correspond pas (nom unique dans une région ; sinon la cellule reste visible, jamais de trou). On peut renommer une région à la main sans régénérer la vue d'ensemble. `tests/v52_renom.py`.
- **Page and viewer (`core.js`, `loadOverview`)**: the `X.overview.glb` file carries in each node the path of its tile as it was when the region was split (`extras.tile`, "X.tiles/T_3_0_0.glb"). After renaming the folders and the index paths (the binary being untouched), no cell was linked to its tile any more: the overview stayed visible under the detailed tiles and the surfaces overlapped (moire, dark patches, mostly on terrain and rocks). The cell is now found by the tile's file name when the full path does not match (unique in a region; otherwise the cell stays visible, never a hole). A region can be renamed by hand without regenerating the overview. `tests/v52_renom.py`.

### 25/10/2026 : serveur de présence, requêtes HTTP ordinaires sur le port
- **Serveur de présence** : avec `websockets` 14 et 15, une requête HTTP ordinaire sur le port du serveur (navigateur qui ouvre son adresse, robot, test) écrivait une trace complète (« opening handshake failed », `InvalidUpgrade`, « invalid Connection header: keep-alive ») alors que le client reçoit bien « 426 Upgrade Required ». Une ligne `requête http` la remplace : adresse, chemin, hôte, agent et raison, au plus une par minute et par adresse. Les requêtes mal formées et les autres erreurs restent affichées en entier. `tests/v52_http.py` (variables `WS_OLD`, `WS_OLD2`). **Relancer le serveur de présence.**
- **Presence server**: with `websockets` 14 and 15, an ordinary HTTP request on the server port (a browser opening its address, a robot, a test) wrote a full trace ("opening handshake failed", `InvalidUpgrade`, "invalid Connection header: keep-alive") although the client does get "426 Upgrade Required". An `http request` line replaces it: address, path, host, agent and reason, at most one per minute and per address. Malformed requests and other errors are still shown in full. `tests/v52_http.py` (variables `WS_OLD`, `WS_OLD2`). **Restart the presence server.**

### 25/10/2026 : repère visuel des arrivées, agrandissement des vignettes à 400 px
- **`carte.html`** : quand la surveillance est cochée, la tuile de la région où quelqu'un vient d'arriver est marquée : contour en pointillés qui clignote, fond jaune et le texte « ● arrivée hh:mm » (jamais la couleur seule ; sans clignotement si le système demande de réduire les animations). Le repère reste jusqu'au survol de la tuile ; décocher la case l'efface. La case devient « Surveillance des arrivées (son et repère) ». Agrandissement des vignettes porté de 320 à 400 px au plus (`carte.html` et carte ouverte par M). **Décompte des régions** (« 12 régions · Total : … ») au-dessus de la grille. **Français : visiteurs et promeneurs sur deux lignes** dans les tuiles (cle `map.sep` / `page.map.sep`, « \n » en français, « · » en anglais ; `white-space: pre-line`), le total reste sur une ligne.
- **`carte.html`**: when the alert is checked, the tile of the region where someone just arrived is marked: dashed outline that blinks, yellow background and the text "● arrival hh:mm" (never colour alone; no blinking if the system asks for reduced motion). The marker stays until the tile is hovered; unchecking the box clears it. The checkbox becomes "Arrival alert (sound and marker)". Thumbnail enlargement raised from 320 to 400 px at most (`carte.html` and the map opened with M). **Region count** ("12 regions · Total: …") above the grid. **French: visitors and walkers on two lines** in the tiles (key `map.sep` / `page.map.sep`, line break in French, " · " in English; `white-space: pre-line`), the total stays on one line.

### 25/10/2026 : carte.html (total, surveillance sonore, agrandissement), « promeneur », case « Afficher la mer »
- **`carte.html` et carte autonome `--map-page`** : ligne « Total : N visiteurs · N promeneurs » au-dessus de la grille (chaque salon compté une fois ; avec un ancien serveur sans `visitors`, promeneurs seulement) ; case « Surveillance sonore » (mémorisée, clé `glb2html_map_alert`) : une hausse du nombre de visiteurs d'un salon de la carte entre deux relevés joue les deux notes montantes de l'arrivée d'un promeneur et note « dernière arrivée : région, hh:mm » ; le premier relevé d'un serveur ne sonne jamais ; le son démarre au premier clic dans la page (règle du navigateur, dite en texte). Délais d'interrogation en tête du script de la page : `POLL_MS` (10 000 ms) et `POLL_ALERT_MS` (5 000 ms, surveillance cochée). Agrandissement de la vignette au survol (souris seulement, 320 px au plus), aussi dans la carte ouverte par M.
- **Texte** : « 1 promeneur », « N promeneurs » à la place de « en promenade » (français) ; « walker » / « walkers » à la place de « walking » (anglais) ; `tests/v47.py` adapté.
- **Réglages de la page** : case « Afficher la mer » avant « Mer animée » (seulement si la page a une mer) ; mer masquée : « Mer animée » et « Vagues » grisés ; choix retenu avec les autres réglages (`glb2html_opts_SALON`), « Valeurs d'origine » la remet. Une page faite avec `--no-sea` ignore un ancien choix retenu.
- **`carte.html` and `--map-page`**: a line "Total: N visitors · N walkers" above the grid (each room counted once; with an old server without `visitors`, walkers only); "Sound alert" checkbox (remembered, key `glb2html_map_alert`): a rise in a map room's visitor count between two polls plays the two rising notes of a walker arrival and notes "last arrival: region, hh:mm"; a server's first poll never sounds; sound starts at the first click on the page (browser rule, stated in text). Polling delays at the top of the page script: `POLL_MS` (10,000 ms) and `POLL_ALERT_MS` (5,000 ms, alert checked). Thumbnail enlarged on hover (mouse only, 320 px at most), also in the map opened with M.
- **Text**: "1 promeneur" / "N promeneurs" instead of "en promenade" (French); "walker" / "walkers" instead of "walking" (English); `tests/v47.py` adapted.
- **Page settings**: "Show the sea" checkbox before "Animated sea" (only if the page has a sea); sea hidden: "Animated sea" and "Waves" greyed out; choice kept with the other settings (`glb2html_opts_ROOM`), "Default values" restores it. A page made with `--no-sea` ignores an old remembered choice.

## v51 (25/10/2026)
### 25/10/2026 : adresse de présence « même nom que la page »
- **Page, fenêtre Carte, `carte.html`, journal des visites, viewer** : une adresse de présence peut s'écrire `ws://*:PORT` ; l'étoile est remplacée par le nom avec lequel la page a été ouverte (`presUrl` dans `core.js`, `template.html` et la page de carte de `gen_tpl.py` ; disque et viewer : `127.0.0.1` ; `ws://0.0.0.0` toujours corrigé). Corrige les connexions vides et les compteurs absents quand `carte.html` ouverte par un nom public visait une adresse du réseau local. Message d'erreur de présence avec l'adresse résolue. Aide de `--presence-url` et message de démarrage du serveur (`py.presence.star_hint`), `REFERENCE_OPTIONS.md`. Manuel § 34.10 (FR, EN), procédures § 6 point 4, historique, `tests/v51_etoile.py`.
- **Page, Map window, `carte.html`, visit log, viewer**: a presence address can be written `ws://*:PORT`; the star is replaced with the name the page was opened with (`presUrl` in `core.js`, `template.html` and the map page of `gen_tpl.py`; disk and viewer: `127.0.0.1`; `ws://0.0.0.0` still corrected). Fixes the empty connections and missing counters when `carte.html` opened through a public name targeted a local network address. Presence error message with the resolved address. `--presence-url` help and server start-up message (`py.presence.star_hint`), `REFERENCE_OPTIONS.md`. Manual § 34.10 (FR, EN), procedures § 6 item 4, history, `tests/v51_etoile.py`.

### 25/10/2026 : connexions vides du serveur de présence
- **Serveur de présence** : avec `websockets` 14 et 15, chaque connexion TCP fermée sans requête (préconnexion d'un navigateur, test de port, robot) écrivait une trace complète « opening handshake failed » (EOFError) dans la console. Un filtre sur le journal `websockets.server` la remplace par une ligne « vide » (console et `presence.log`) avec l'adresse de l'appelant, masquée selon `--log-ip`, au plus une par minute et par adresse ; les autres erreurs restent affichées. Livré d'abord en v52, rattaché à la v51 le 25/10/2026 (étiquette `v52` supprimée). Manuel § 34.9 (FR, EN), historique, README, `tests/v51_vides.py` (variable `WS_OLD` pour une ancienne version de `websockets`).
- **Presence server**: with `websockets` 14 and 15, each TCP connection closed without a request (browser preconnection, port test, robot) wrote a full "opening handshake failed" trace (EOFError) to the console. A filter on the `websockets.server` log replaces it with an "empty" line (console and `presence.log`) with the caller's address, masked according to `--log-ip`, at most one per minute and per address; other errors are still shown. First delivered as v52, attached to v51 on 25/10/2026 (`v52` tag removed). Manual § 34.9 (FR, EN), history, README, `tests/v51_vides.py` (`WS_OLD` variable for an old `websockets` version).

### 25/10/2026 : documents des créateurs
- **Manuel** (FR et EN) : § 34 (créateurs sur le serveur de présence : fichier, origine, préfixe, limites, ce que voit le visiteur, console, limites de la méthode), § 27.1 et § 27.10 (`presence_creators.json` champ par champ), titre et résumé (v51). **Procédures** § 6, point 7 : accueillir un créateur. **Historique** et **README** (FR et EN) : v51, commande `creators`, `presence_creators.json` à ne jamais committer.
- **Manual** (FR and EN): § 34 (creators on the presence server: file, origin, prefix, limits, what the visitor sees, console, limits of the method), § 27.1 and § 27.10 (`presence_creators.json` field by field), title and summary (v51). **Procedures** § 6, item 7: welcoming a creator. **History** and **README** (FR and EN): v51, `creators` command, `presence_creators.json` never to be committed.

### 25/10/2026 : créateurs sur le serveur de présence
- **Serveur de présence** : option `--creators FICHIER` (`presence_creators.json`, relu à chaud, sans relancer le serveur). Chaque créateur déclare les origines de ses pages, un préfixe de salon (`alice.` ; l'hôte n'en a pas et garde tous les autres salons), `maxWalkers`, `maxRooms`, `off`. Une page d'une origine non déclarée, d'un créateur suspendu, un salon hors du préfixe ou un salon de trop sont refusés (message `refused`, code 4003, ligne « refus » au journal) ; promeneurs au plus par créateur à l'arrivée et au passage en promenade. Commande de console `creators`. Sans `--creators`, rien ne change. Correction : un refus (bannissement, salon complet) ne laisse plus de salon vide. **Page et viewer** : le refus est affiché avec sa raison, sans nouvelle tentative. `.gitignore` : `presence_creators.json`. Exemple `docs/samples/presence_creators.sample.json`, `tests/v51.py`, `tests/samples.py`.
- **Presence server**: `--creators FILE` option (`presence_creators.json`, re-read on change, no server restart). Each creator declares the origins of his pages, a room prefix (`alice.`; the host has none and keeps all other rooms), `maxWalkers`, `maxRooms`, `off`. A page from an undeclared origin, from a suspended creator, a room outside the prefix or one room too many are refused (`refused` message, code 4003, "refusal" log line); walkers at most per creator on arrival and when switching to walking. Console command `creators`. Without `--creators`, nothing changes. Fix: a refusal (ban, full room) no longer leaves an empty room. **Page and viewer**: the refusal is shown with its reason, without retrying. `.gitignore`: `presence_creators.json`. Sample `docs/samples/presence_creators.sample.json`, `tests/v51.py`, `tests/samples.py`.

## v50 (25/10/2026)
### 25/10/2026 : textes et documents à jour
- **README** (FR et EN, même plan) : à jour jusqu'à la v50 (fichiers `index.html` et `carte.html`, organisation d'un site, `--scan-sites`, carte des mondes, résumé de la page, tableau des touches complet avec K, L, O, serveur de présence, tests) au lieu des nouveautés v33 à v37. **Manuel** (FR et EN) : titre et résumé (v50), touche K au § 2. **Procédures** (FR et EN) : § 4 (patch, copie de `index.html` et `carte.html` dans `Sites\`, `--update` avec la coquille de la racine, serveur relancé à chaque version), § 7 (carte par `--scan-sites` et `carte.html`), § 8. **Serveur de présence** : le message de démarrage cite `rooms` et `visits-key`. **`CLAUDE.md`** : renvoie à `REPRISE.md` et aux règles de travail, feuille de route et liste des tests périmées retirées (`git show v49:CLAUDE.md`). **`.gitignore`** : `presence_visits_keys.json` exclu.
- **README** (FR and EN, same outline): up to date to v50 (`index.html` and `carte.html` files, site layout, `--scan-sites`, world map, page summary, full key table with K, L, O, presence server, tests) instead of the v33 to v37 news. **Manual** (FR and EN): title and summary (v50), K key in § 2. **Procedures** (FR and EN): § 4 (patch, copy of `index.html` and `carte.html` into `Sites\`, `--update` with the root shell, server restarted at each version), § 7 (map through `--scan-sites` and `carte.html`), § 8. **Presence server**: the start-up message lists `rooms` and `visits-key`. **`CLAUDE.md`**: points to `REPRISE.md` and the working rules, outdated roadmap and test list removed (`git show v49:CLAUDE.md`). **`.gitignore`**: `presence_visits_keys.json` excluded.

### 25/10/2026 : carte des mondes du viewer (import, export, ajout)
- **Viewer, section Carte des mondes** : « Importer regions.json » accepte la forme objet avec en-tête (v47, celle que crée `--scan-sites`) au lieu de répondre « tableau attendu » ; « Exporter regions.json » rend la forme importée avec son en-tête (retenu par le navigateur) ; chaque fiche garde tous ses champs (`presence` était perdu) ; « Ajouter / mettre à jour cette région » met à jour sur place la fiche du même salon sans effacer un champ par un vide, comme `--register`. `tests/v50.py`, manuel § 27.6 et § 33.
- **Viewer, World map section**: "Import regions.json" accepts the object shape with a header (v47, the one `--scan-sites` creates) instead of answering "array expected"; "Export regions.json" gives back the imported shape with its header (remembered by the browser); every card keeps all its fields (`presence` was lost); "Add / update this region" updates the card of the same room in place without erasing a field with an empty one, like `--register`. `tests/v50.py`, manual § 27.6 and § 33.

## v49 (25/10/2026)
### 25/10/2026 : documents de la v49
- **Manuel § 32** (FR et EN) : `--scan-sites`, vignettes (320 x 320 conseillé), `REPRISE.md` (créateurs sur le serveur de Klaatou : conception notée, à faire).
- **Manual § 32** (FR and EN): `--scan-sites`, thumbnails (320 x 320 recommended), `REPRISE.md` (creators on Klaatou's server: design noted, to do).

### 25/10/2026 : mise à jour de regions.json depuis le dossier des sites
- **`glb2html.py --scan-sites DOSSIER`** (et `--dry-run`) : une fiche par `NOM.config.json` (adresse `index.html?region=dossier/NOM`, salon, serveur), vignette `NOM.jpg`, `.png` ou `.webp` à côté ; fiche reconnue par son salon puis son adresse ; nom, place, arrivée, en-tête et fiches externes gardés ; nouvelle région sur une case libre ; rien n'est supprimé (orphelines signalées). `tests/v49.py`, `REFERENCE_OPTIONS.md`.
- **`glb2html.py --scan-sites FOLDER`** (and `--dry-run`): one card per `NOM.config.json` (address `index.html?region=folder/NAME`, room, server), thumbnail `NAME.jpg`, `.png` or `.webp` next to it; card recognised by its room then its address; name, place, arrival, header and external cards kept; new region on a free cell; nothing is deleted (orphans reported). `tests/v49.py`, `REFERENCE_OPTIONS.md`.

## v48 (25/10/2026)
### 25/10/2026 : bouton « Journal des visites… »
- **Page** : bouton « Journal des visites… » dans la fenêtre Informations (I), à côté de « Copier le diagnostic », seulement si la page a un serveur de présence ; il ouvre la même fenêtre que `#visits` (fermée puis rouverte, le résumé reste). `tests/v48.py`, manuel § 31.3.
- **Page**: "Visit log…" button in the Information window (I), next to "Copy diagnostics", only when the page has a presence server; it opens the same window as `#visits` (closed then reopened, the summary stays). `tests/v48.py`, manual § 31.3.

### 25/10/2026 : commande rooms
- **Console du serveur de présence** : `rooms` (alias `salons`) liste les salons connus avec leur casse exacte : connectés (dont promeneurs), visites (reconnexions fusionnées) et date de la dernière, clé ou non. `tests/v48.py`, manuel § 31.2, procédures § 6.
- **Presence server console**: `rooms` (alias `salons`) lists the known rooms with their exact case: connected (walkers among them), visits (reconnections merged) and date of the last one, key or not. `tests/v48.py`, manual § 31.2, procedures § 6.

### 25/10/2026 : visits-key et la casse du salon
- **`visits-key ROOM`** : la casse du nom du salon compte partout dans le serveur ; si le nom tapé n'existe qu'avec une autre casse (salons connectés et fichier des visites), la console le signale (la clé est quand même créée). `tests/v48.py`, manuel § 31.2.
- **`visits-key ROOM`**: case matters in the room name throughout the server; if the typed name only exists with a different case (connected rooms and visit file), the console says so (the key is still created). `tests/v48.py`, manual § 31.2.

### 25/10/2026 : documents de la v48
- **Manuel § 31** (FR et EN) : journal des visites, côté hôte et côté créateur, ce qui est compté, données personnelles ; § 27.1 et § 27.10 (fichier des visites, `presence_visits_keys.json`) ; procédures § 6 ; exemples `docs/samples/visits.sample.jsonl` et `docs/samples/presence_visits_keys.sample.json` (lus par `tests/samples.py`) ; `REFERENCE_OPTIONS.md` régénéré ; historique (la ligne v47 était sous « Commandes utiles » : remise dans le tableau) ; `REPRISE.md`.
- **Manual § 31** (FR and EN): visit log, host side and creator side, what is counted, personal data; § 27.1 and § 27.10 (visit file, `presence_visits_keys.json`); procedures § 6; samples `docs/samples/visits.sample.jsonl` and `docs/samples/presence_visits_keys.sample.json` (read by `tests/samples.py`); `REFERENCE_OPTIONS.md` regenerated; history (the v47 line was under "Useful commands": moved back into the table); `REPRISE.md`.

### 25/10/2026 : journal des visites (code)
- **Serveur de présence** : `--visits FICHIER` note chaque visite à sa fin, une ligne JSON (`room`, `start`, `dur`, `walk`, `v` empreinte du navigateur ; `name` seulement avec `--visits-names`), jamais d'adresse IP ; `--visits-days N` (365, 0 = tout garder) purge au démarrage et toutes les 6 h ; arrêt propre : les visites en cours sont écrites. Commande de console `visits-key ROOM` (clé affichée une seule fois, seule son empreinte gardée dans `--visits-keys`, par défaut `presence_visits_keys.json`), `visits-key ROOM off`, `visits-key` seul. Message `visits` (avant `hello`) : résumé par jour et visites des 30 derniers jours, reconnexions de moins de 2 min fusionnées, 5 clés refusées par minute et par IP au plus. `presence.log` inchangé.
- **Page** : l'adresse suivie de `#visits` ouvre la fenêtre « Journal des visites » (clé, Afficher, Oublier la clé, Télécharger (CSV), Fermer (Échap)) ; clé acceptée retenue par le navigateur ; messages clé refusée, trop d'essais, serveur sans `--visits`, serveur trop ancien, serveur absent, page sans présence. Textes dans `src/i18n`. `tests/v48.py`.
- **Presence server**: `--visits FILE` records each visit when it ends, one JSON line (`room`, `start`, `dur`, `walk`, `v` browser fingerprint; `name` only with `--visits-names`), never an IP address; `--visits-days N` (365, 0 = keep everything) purges at startup and every 6 h; clean stop: visits in progress are written. Console command `visits-key ROOM` (key shown only once, only its fingerprint kept in `--visits-keys`, `presence_visits_keys.json` by default), `visits-key ROOM off`, `visits-key` alone. `visits` message (before `hello`): summary per day and visits of the last 30 days, reconnections within 2 min merged, at most 5 refused keys per minute and per IP. `presence.log` unchanged.
- **Page**: the address followed by `#visits` opens the "Visit log" window (key, Show, Forget the key, Download (CSV), Close (Esc)); accepted key kept by the browser; messages key refused, too many attempts, server without `--visits`, server too old, missing server, page without presence. Texts in `src/i18n`. `tests/v48.py`.

## v47 (25/10/2026)
### 25/10/2026 : documents de la v47
- **Manuel § 30** (FR et EN) : tuile de la carte, adresse facultative, `regions.json` avec en-tête (§ 27.6), deux façons de faire la carte, serveur de présence ; procédures § 4 ; exemple `docs/samples/regions.sample.json` en forme objet ; `REPRISE.md`.
- **Manual § 30** (FR and EN): map tile, optional address, `regions.json` with a header (§ 27.6), two ways to make the map, presence server; procedures § 4; sample `docs/samples/regions.sample.json` in object form; `REPRISE.md`.

### 25/10/2026 : carte des mondes (visiteurs, adresse facultative, carte.html universelle)
- **Tuile** (page carte et carte ouverte par M) : « N visiteurs · N en promenade » ou « aucun visiteur » à la place de « visiter → », bulle au survol. **Adresse** masquée par défaut : `showUrl` dans l'en-tête de `regions.json` et case « Afficher les adresses » (choix du visiteur mémorisé, prioritaire). **`regions.json`** en liste ou en objet `{"showUrl", "regions"}` ; `--register` garde l'en-tête et la forme (il effaçait un fichier qui n'était pas une liste). **Serveur** : `rooms` reçoit `visitors` par salon. **`build.py`** écrit `dist/carte.html`, la page de carte universelle (lit `regions.json` à côté d'elle ; messages distincts si le fichier manque ou si elle est ouverte depuis le disque). `tests/v47.py` ; `tests/v36_lang.py`, `tests/modulaire.py`, `tests/samples.py` adaptés.
- **Map tile** (map page and map opened with M): "N visitors · N walking" or "no visitors" instead of "visit →", tooltip on hover. **Address** hidden by default: `showUrl` in the `regions.json` header and an "Show addresses" checkbox (visitor's choice kept, takes priority). **`regions.json`** as a list or an object `{"showUrl", "regions"}`; `--register` keeps the header and the shape (it used to wipe a file that was not a list). **Server**: `rooms` gets `visitors` per room. **`build.py`** writes `dist/carte.html`, the universal map page (reads the `regions.json` next to it; distinct messages when the file is missing or when it is opened from disk). `tests/v47.py`; `tests/v36_lang.py`, `tests/modulaire.py`, `tests/samples.py` adapted.

## v46 (25/10/2026)
### 25/10/2026 : documents de la v46
- **Manuel § 29** (FR et EN) : ligne d'état, flèches (promenade et vue globale, déplacer et rapprocher), K, écran tactile, bulles, compteur du chat (remise à zéro à l'ouverture, comportement voulu), diagnostic, une coquille pour tout un site (`--update -o … --shared-shell CHEMIN_DE_LA_COQUILLE`). Tableau des touches (§ 20.2), procédures §§ 4 et 10, historique.
- **Manual § 29** (FR and EN): status line, arrows (walking and overview, move and zoom), K, touch screen, tooltips, chat counter (reset when opened, intended behaviour), diagnostics, one shell for a whole site (`--update -o … --shared-shell SHELL_PATH`). Key table (§ 20.2), procedures §§ 4 and 10, history.

### 25/10/2026 : pas de côté sur le pavé de promenade
- **Flèches de promenade** : pas de côté à gauche et à droite (Q et D en AZERTY, A et D en QWERTY) au milieu du pavé ; tourner passe aux coins du haut, monter et descendre (en vol) aux coins du bas, comme le pavé de la vue globale. `tests/v46.py` complété.
- **Walking arrows**: step left and right (Q and D on AZERTY, A and D on QWERTY) in the middle of the pad; turning moves to the top corners, up and down (while flying) to the bottom corners, like the overview pad. `tests/v46.py` extended.

### 25/10/2026 : commandes à l'écran (code)
- **Ligne d'état** toujours visible (en bas au centre ; en haut sous la boussole sur un écran étroit ou tactile) : mode en toutes lettres (Promenade, Vue globale), allure, vue, position ou cible.
- **Flèches à l'écran** (pavé 3 x 3) : en promenade avancer, reculer, tourner, Courir (un clic l'allume, un clic l'éteint), et en vol monter, descendre ; en vue globale déplacer, tourner, rapprocher, éloigner, et Recentrer au centre (le bouton « Recentrer la vue » ne revient que si les flèches sont cachées). Appui maintenu = touche tenue. Escamotables : touche K, bouton « Flèches (K) », case de Réglages (retenu par le navigateur).
- **Mode tactile** (écran tactile détecté, ou réglage « Commandes tactiles » Auto / Oui / Non) : colonne de boutons (Promenade ou Sortir, Sauter, Voler, Vue, Chat, Flèches, Menu), menu (Aide, Informations, Arrivées, Carte, Retour à l'arrivée, Recentrer, Plein écran si le navigateur le permet), fenêtres réduites à l'ouverture avec un ✕, glisser du doigt pour regarder en promenade, vrai champ de chat avec Envoyer et Fermer, bulle par appui long ; écran tourné à l'horizontale pris en charge. « Capturer la souris » caché.
- **Bulles** sur tous les boutons de la barre et les flèches ; aide : K ; diagnostic : ligne « Commandes tactiles ».
- **Correction** : la hauteur de l'aide se règle sur la hauteur mesurée du reste de la colonne de gauche (le titre sortait de l'écran quand la barre passait sur plus de rangées).
- `src/core.js` : `lookBy` (souris et doigt), `padKey`, `padJump`, `runLatch`, `globalMove`, `globalTurn`, `globalZoom`. `tests/v46.py` ; `tests/v34.py` et `tests/v40.py` adaptés.
- **Status line** always visible (bottom centre; top, under the compass, on a narrow or touch screen): mode spelled out (Walking, Overview), gait, view, position or target.
- **On-screen arrows** (3 x 3 pad): while walking forward, back, turn, Run (one click on, one click off), and while flying up, down; in the overview move, turn, zoom in, zoom out, and Recenter in the middle (the "Recenter the view" button only comes back when the arrows are hidden). Press and hold = key held. Can be hidden: K key, "Arrows (K)" button, Settings checkbox (remembered by the browser).
- **Touch mode** (touch screen detected, or "Touch controls" setting Auto / Yes / No): column of buttons (Walk or Exit, Jump, Fly, View, Chat, Arrows, Menu), menu (Help, Information, Arrivals, Map, Back to arrival, Recenter, Full screen when the browser allows it), windows folded on opening with a ✕, drag a finger to look around while walking, real chat field with Send and Close, tooltip on long press; landscape orientation supported. "Capture the mouse" hidden.
- **Tooltips** on all bar buttons and arrows; help: K; diagnostics: "Touch controls" line.
- **Fix**: the help height follows the measured height of the rest of the left column (its title went off screen when the bar wrapped onto more rows).
- `src/core.js`: `lookBy` (mouse and finger), `padKey`, `padJump`, `runLatch`, `globalMove`, `globalTurn`, `globalZoom`. `tests/v46.py`; `tests/v34.py` and `tests/v40.py` adapted.

## v45 (24/10/2026)
### 24/10/2026 : la page dit pourquoi la connexion de présence s'est fermée
- **Présence** : la ligne de présence (page et viewer) donne la cause au lieu de toujours « serveur injoignable » : connexion jamais établie, ouverte puis fermée (code et raison du serveur), ou refusée par le navigateur (`SecurityError`). Le navigateur ne donne jamais la cause d'une connexion qui ne s'ouvre pas (code 1006) : la page ne distingue donc pas un nom introuvable, un port fermé ou un blocage.
- **Diagnostic** : nouvelle ligne « Connexion de présence » (s'est ouverte, dernier code, dernière raison). `getPresence()` expose `opened`, `closeCode`, `closeReason`. `tests/v45.py`, manuel § 28.
- **Presence**: the presence line (page and viewer) gives the cause instead of always "server unreachable": connection never established, opened then closed (server code and reason), or refused by the browser (`SecurityError`). The browser never gives the cause of a connection that does not open (code 1006): the page cannot tell an unknown name, a closed port or a block apart.
- **Diagnostics**: new "Presence connection" line (was opened, last code, last reason). `getPresence()` exposes `opened`, `closeCode`, `closeReason`. `tests/v45.py`, manual § 28.

### 24/10/2026 : procédures § 11 complétées
- **Procédures § 11** (français et anglais) : Tailscale Funnel essayé le 24/10/2026 (WebSocket en 101, vraie IP avec `--proxy-header X-Forwarded-For`, visiteur extérieur connecté) ; règle « la présence au même endroit que la page » (blocage sur les appareils où Tailscale est actif quand la page vient d'une autre adresse) ; avertissement : `tailscale funnel` prend la racine du port et remplace ce que `tailscale serve` y publiait ; nouvelle voie D « VM Linux + Tailscale Funnel + Apache » (Apache sur `127.0.0.1` avec `mod_remoteip`, présence en service système, funnel `/` et `/presence`, essayée sauf Tailscale et le démarrage par systemd) ; cas « un autre service est déjà publié » (port 8443, commandes non essayées).
- **Procedures § 11** (French and English): Tailscale Funnel tried on 24/10/2026 (WebSocket 101, real IP with `--proxy-header X-Forwarded-For`, outside visitor connected); rule "the presence in the same place as the page" (blocked on devices where Tailscale is active when the page comes from another address); warning: `tailscale funnel` takes the root of the port and replaces what `tailscale serve` was publishing there; new way D "Linux VM + Tailscale Funnel + Apache" (Apache on `127.0.0.1` with `mod_remoteip`, presence as a system service, funnel `/` and `/presence`, tried except Tailscale and the start by systemd); case "another service is already published" (port 8443, commands not tried).
- **Documents** : `REPRISE.md` remis à jour (demandes du 24/10/2026 au § 6) ; lignes v45 de l'historique (français et anglais).
- **Documents**: `REPRISE.md` updated (requests of 24/10/2026 in § 6); v45 lines of the history (French and English).

### 24/10/2026 : le dossier `lib` de la coquille se règle par une seule ligne
- **Coquille** : elle commence par `const LIB = './lib';`, seule ligne à modifier pour mettre `lib` ailleurs ; la table d'import de three.js et le chemin Draco sont construits à partir de cette ligne par un script classique, avant tout module (`SHELL_IMPORTMAP_NEW` dans `src/gen_tpl.py`). La page autonome ne change pas.
- **`--update`** garde la ligne modifiée à la main : ordre `--lib-url` donné, ligne `const LIB` de la coquille si elle n'est pas `./lib`, `libUrl` de la config, `./lib` (`lib_from_shell`, `effective_lib_url`) ; `libUrl` est aligné, message `[update]` ; une nouvelle région créée dans un tel dossier garde le même `lib` ; les fins de ligne CRLF sont reconnues identiques (`same_shell`).
- **`build.py`** écrit `dist/index.html` : la coquille prête, identique octet pour octet à celle de `glb2html.py`, à copier à la place de `--update`.
- **Documents et tests** : manuel § 28 (et § 22.8, § 27), procédures § 4, `REFERENCE_OPTIONS.md` régénéré, `tests/v45_lib.py`, `tests/essai_importmap.html` (Firefox et Safari : non essayés ici), `tests/v37_region.py` suivi.
- **Shell**: it starts with `const LIB = './lib';`, the only line to edit to put `lib` elsewhere; the three.js import map and the Draco path are built from that line by a classic script, before any module (`SHELL_IMPORTMAP_NEW` in `src/gen_tpl.py`). The standalone page does not change.
- **`--update`** keeps the line edited by hand: order `--lib-url` given, `const LIB` line of the shell if it is not `./lib`, `libUrl` of the config, `./lib` (`lib_from_shell`, `effective_lib_url`); `libUrl` is aligned, `[update]` message; a new region created in such a folder keeps the same `lib`; CRLF line endings are recognised as identical (`same_shell`).
- **`build.py`** writes `dist/index.html`: the ready-made shell, byte for byte the same as `glb2html.py`'s, to copy instead of `--update`.
- **Documents and tests**: manual § 28 (and § 22.8, § 27), procedures § 4, `REFERENCE_OPTIONS.md` regenerated, `tests/v45_lib.py`, `tests/essai_importmap.html` (Firefox and Safari: not tried here), `tests/v37_region.py` followed.

## v44 (24/10/2026)
### 24/10/2026 : derniers noms en anglais, historique complété
- **Noms en anglais (suite de la v43)** : `gen_reference.py` `--tools`, `--output`, `--check` (anciens `--outils`, `--sortie`, `--verifier` acceptés) ; `verif_trad.py` `--glossary` (ancien `--glossaire` accepté) ; messages de `--update` en français commencent par `[update]` (et non plus `[maj]`) ; noms d'exemple des textes d'aide alignés sur l'aide (`FILE`, `FOLDER`, `SHELL.html`, `NAME`) ; menu du viewer « Point (dot) » et « Portée (range) » en français, « Dot » en anglais ; `CLAUDE.md`, `README.fr.md` et les procédures citaient encore `discret` / `portee` : corrigés. Manuel § 27.11 complété.
- **Contrôle** : `tests/samples.py` cherche les anciens noms dans les textes d'aide et les messages (`src/i18n`), `REFERENCE_OPTIONS.md`, les README, `CLAUDE.md`, le manuel et les procédures ; un ancien nom n'y est permis que présenté comme ancien.
- **Historique** : `docs/fr/HISTORIQUE.md` et `docs/en/HISTORY.md` complétés de la v38 à la v44.
- **English names (continuation of v43)**: `gen_reference.py` `--tools`, `--output`, `--check` (old `--outils`, `--sortie`, `--verifier` accepted); `verif_trad.py` `--glossary` (old `--glossaire` accepted); French `--update` messages start with `[update]` (no longer `[maj]`); example names in the help texts aligned with the help (`FILE`, `FOLDER`, `SHELL.html`, `NAME`); viewer menu "Point (dot)" and "Portée (range)" in French, "Dot" in English; `CLAUDE.md`, `README.fr.md` and the procedures still cited `discret` / `portee`: fixed. Manual § 27.11 completed.
- **Check**: `tests/samples.py` looks for the old names in the help texts and messages (`src/i18n`), `REFERENCE_OPTIONS.md`, the READMEs, `CLAUDE.md`, the manual and the procedures; an old name is only allowed there when presented as old.
- **History**: `docs/fr/HISTORIQUE.md` and `docs/en/HISTORY.md` completed from v38 to v44.

## v43 (24/10/2026)
### 24/10/2026 : référence des fichiers JSON, fichiers d'exemple, noms en anglais
- **Fichiers JSON** : manuel § 27 « Référence des fichiers JSON » (français et anglais) : chaque fichier (`NOM.config.json`, `NOM.zones.json`, `default.json`, `regions.json`, `NOM.tiles.json`, `NOM.reglages.json`, `disposition.json`, `presence_identities.json`, `presence_bans.json`, historique du chat), chaque champ avec son type, sa valeur par défaut, son rôle et l'option qui le règle ; le § 16 y renvoie. Dossier `docs/samples/` : un exemple complet et valide de chaque fichier (zones : deux arrivées, portail dans la région, portail vers une autre région, lien, commande privée, zone liée à un objet, nom affiché). `tests/samples.py` vérifie que chaque exemple est accepté par le vrai code (outils, page, viewer, serveur de présence).
- **Noms en anglais** : options `--update` (`--maj`), `--tile-max-mb`, `--tile-max-triangles`, options de `glb2tiles.py` (`--threshold`, `--exclude`, `--no-overview`, `--overview-only`, `--output`...), de `oar2glb.py` (`--markers`, `--terrain-only`, `--terrain yes|no`) et de `glb-stats.py` (`--block`, `--output`) ; valeurs `zoneMarker` `dot`, `range`, `none` et profil `private` ; clés `tileMaxMB`, `tileMaxTriangles`, `budgetMB`, `wholeWeightMB`, `thresholdMB` ; adresses `?radius=` et `?tiles=` ; noms d'exemple de l'aide (`FILE`, `PATH`, `NAME`...). Les anciens noms restent acceptés (tableau au § 27.11). La valeur traduite « none » de `--zone-marker` en anglais n'était pas comprise par la page (repère discret affiché) : corrigé.
- **gen_reference.py** : `oar2glb.py` ne demande plus « Entrée pour fermer » (`--nopause`).
- **JSON files**: manual § 27 "JSON file reference" (French and English): each file (`NOM.config.json`, `NOM.zones.json`, `default.json`, `regions.json`, `NOM.tiles.json`, `NOM.reglages.json`, `disposition.json`, `presence_identities.json`, `presence_bans.json`, chat history), each field with its type, default value, role and the option that sets it; § 16 points to it. `docs/samples/` folder: a complete and valid sample of each file (zones: two arrivals, portal within the region, portal to another region, link, private command, zone linked to an object, name shown). `tests/samples.py` checks that each sample is accepted by the real code (tools, page, viewer, presence server).
- **English names**: options `--update` (`--maj`), `--tile-max-mb`, `--tile-max-triangles`, options of `glb2tiles.py` (`--threshold`, `--exclude`, `--no-overview`, `--overview-only`, `--output`...), of `oar2glb.py` (`--markers`, `--terrain-only`, `--terrain yes|no`) and of `glb-stats.py` (`--block`, `--output`); `zoneMarker` values `dot`, `range`, `none` and `private` profile; keys `tileMaxMB`, `tileMaxTriangles`, `budgetMB`, `wholeWeightMB`, `thresholdMB`; addresses `?radius=` and `?tiles=`; example names in the help (`FILE`, `PATH`, `NAME`...). The old names are still accepted (table in § 27.11). The translated value "none" of `--zone-marker` in English was not understood by the page (discreet marker shown): fixed.
- **gen_reference.py**: `oar2glb.py` no longer asks "Press Enter to close" (`--nopause`).

## v42 (24/10/2026)
### 24/10/2026 : rendu léger, fenêtre Réglages plus étroite
- **Rendu léger** : case « Rendu léger » dans Réglages (sous « Haute résolution ») et sous-fenêtre « Réglages fins… » à gauche de Réglages, réglages appliqués en direct et retenus par le navigateur : résolution du rendu (50 % préconisé), images par seconde au plus (15), vue d'ensemble seule en vue globale (aucune tuile détaillée hors promenade), rayon des tuiles détaillées (80 m), anticrénelage (non, au prochain chargement) ; bouton « Valeurs préconisées » ; « Valeurs d'origine » remet aussi le rendu léger. Rendu sans carte graphique détecté (Basic Render Driver, SwiftShader, llvmpipe) : la page propose le rendu léger une fois. Option `--light` / `--no-light` de `glb2html.py` (reprise par `--maj`), case et réglages dans le viewer. Diagnostic : réglages du rendu léger, images rendues par seconde sur 5 s et causes du rendu continu. Réglages : 420 px de large au plus, défilement au-delà de la hauteur de l'écran, note de couleur de l'avatar sur deux lignes, section « Disposition des fenêtres » mise en forme, note sur Échap tout en bas. Manuel § 26, `tests/v42.py`.
- **Light rendering**: "Light rendering" box in Settings (below "High resolution") and "Fine settings…" sub-window to the left of Settings, settings applied live and remembered by the browser: render resolution (50% recommended), frames per second at most (15), overview only in global view (no detailed tile outside walk mode), detailed tile radius (80 m), antialiasing (no, on next load); "Recommended values" button; "Default values" also resets light rendering. Rendering without a graphics card detected (Basic Render Driver, SwiftShader, llvmpipe): the page offers light rendering once. `--light` / `--no-light` option of `glb2html.py` (carried over by `--maj`), box and settings in the viewer. Diagnostics: light rendering settings, frames rendered per second over 5 s and causes of continuous rendering. Settings: at most 420 px wide, scrolls beyond the screen height, avatar color note on two lines, "Window layout" section laid out, Esc note at the very bottom. Manual § 26, `tests/v42.py`.

## v41 (24/10/2026)
### 24/10/2026 : bulles des fenêtres, fenêtres déplaçables, fichier de disposition
- **Fenêtres** : bulle sur les titres H, I, L et sur Réglages (rôle, touche, déplacement). Aide, Informations / État et Arrivées se glissent par le titre : pile de gauche (origine), pile de droite sous Réglages (poussée quand Réglages s'ouvre), ou libres ; double-clic sur le titre : retour à la dernière pile ; clic de souris sur le titre retardé de 250 ms (un double-clic ne replie pas) ; fenêtre libre gardée dans l'écran. Disposition retenue par le navigateur ; Réglages : enregistrer dans `disposition.json`, charger, disposition d'origine. Manuel § 25, `tests/v41.py` ; `tests/v35.py` et `tests/v36.py` attendent 300 ms après un clic de souris sur un titre.
- **Procédures** : § 11 « Rendre le serveur de présence public sans montrer son adresse IP » (Tailscale Funnel, Caddy, Cloudflare Tunnel ; `--host 127.0.0.1`, `--origins`, `--proxy-header`, contrôle en 4G), rédigé dans une session cloud, repris dans `docs/fr/PROCEDURES.md` et traduit dans `docs/en/PROCEDURES.md`. Non testé.
- **Windows**: tooltip on the H, I, L titles and on Settings (role, key, moving). Help, Information / Status and Arrivals are dragged by their title: left stack (original), right stack below Settings (pushed when Settings opens), or free; double-click on the title: back to the last stack; mouse click on the title delayed by 250 ms (a double-click does not collapse); free window kept on screen. Layout remembered by the browser; Settings: save to `disposition.json`, load, original layout. Manual § 25, `tests/v41.py`; `tests/v35.py` and `tests/v36.py` wait 300 ms after a mouse click on a title.
- **Procedures**: § 11 "Making the presence server public without showing your IP address" (Tailscale Funnel, Caddy, Cloudflare Tunnel; `--host 127.0.0.1`, `--origins`, `--proxy-header`, 4G check), written in a cloud session, brought into `docs/fr/PROCEDURES.md` and translated into `docs/en/PROCEDURES.md`. Not tested.

## v40 (24/10/2026)
### 24/10/2026 : fenêtre Arrivées, Recentrer la vue, lien Manuel, bulle du diagnostic
- **Arrivées** : fenêtre « Arrivées » (touche **L**, même cycle que H et I, bulle « Liste des points de téléportation disponibles (TP) ») sous la fenêtre Informations / État ; un clic sur un nom téléporte (promenade) ou entre en promenade (vue globale) ; absente sans arrivée. **Recentrer la vue** : bouton hors promenade, rend le cadrage d'ouverture. **Manuel** : lien « Manuel complet (en ligne) » vers GitHub dans l'aide de la page et dans le viewer, selon la langue. **Diagnostic** : bulle sur le bouton (page et viewer). Aide : L, bouton Recentrer, « R : centrer sur l'arrivée » en vue globale. Manuel § 24 et tableau des touches, `tests/v40.py`.
- **Arrivals**: "Arrivals" window (**L** key, same cycle as H and I, tooltip "List of available teleport points (TP)") below the Information / Status window; clicking a name teleports (walk mode) or enters walk mode (global view); absent without arrival points. **Recenter the view**: button outside walk mode, restores the opening framing. **Manual**: "Full manual (online)" link to GitHub in the page help and in the viewer, by language. **Diagnostics**: tooltip on the button (page and viewer). Help: L, Recenter button, "R: center on the arrival point" in global view. Manual § 24 and key table, `tests/v40.py`.

## v39 (23/10/2026)
### 23/10/2026 : bouton « Copier le diagnostic »
- **Diagnostic** : bouton « Copier le diagnostic » en bas de la fenêtre Informations / État de la page et en haut du panneau du viewer ; il copie la version, la date, la page (hôte masqué), la langue, le clavier, le navigateur, la fenêtre, la carte graphique, le rendu, la mémoire, les tuiles et leurs durées, les lignes d'état, la présence et les 10 dernières erreurs et avertissements (adresses remplacées par `ADRESSE`, partie `#` de l'adresse jamais copiée) ; copie refusée : texte affiché sélectionné. Code commun dans `src/core.js` (`DIAG`, `diagText`), textes `core.diag.*` en français et en anglais, manuel § 23, `tests/v39.py`.
- **Diagnostics**: "Copy diagnostics" button at the bottom of the page's Information / Status window and at the top of the viewer panel; it copies the version, date, page (host masked), language, keyboard, browser, window, graphics card, rendering, memory, tiles and their timings, status lines, presence and the last 10 errors and warnings (addresses replaced by `ADRESSE`, `#` part of the address never copied); copy refused: text shown selected. Shared code in `src/core.js` (`DIAG`, `diagText`), `core.diag.*` texts in French and English, manual § 23, `tests/v39.py`.

## v38 (23/10/2026)
### 23/10/2026 : traductions
- **Traductions** : `verif_trad.py` compare un document français et sa traduction (titres, tableaux, listes, code, liens, glossaire de l'interface) ; code de sortie 1 en cas d'erreur. `docs/en/PROCEDURES.md` et `docs/en/HISTORY.md` : traductions de `PROCEDURES.md` et `HISTORIQUE.md`, contrôlées par ce script.
- **Translations**: `verif_trad.py` compares a French document with its translation (headings, tables, lists, code, links, UI glossary); exit code 1 on error. `docs/en/PROCEDURES.md` and `docs/en/HISTORY.md`: translations of `PROCEDURES.md` and `HISTORIQUE.md`, checked by this script.
- **Manuel** : `docs/en/MANUAL.md`, traduction de `MODE_EMPLOI.md` (1 066 lignes), contrôlée par `verif_trad.py` ; détection du français dans le code affinée (mots propres au français, espace avant le deux-points, virgule décimale).
- **Manual**: `docs/en/MANUAL.md`, translation of `MODE_EMPLOI.md` (1,066 lines), checked by `verif_trad.py`; finer detection of French in code (French-only words, space before the colon, decimal comma).
- **Documents** : `MODE_EMPLOI.md` devient `docs/fr/MANUEL.md`, `PROCEDURES.md` et `HISTORIQUE.md` passent dans `docs/fr/` ; `README.md` est désormais en anglais (page d'accueil GitHub), `README.fr.md` en français, avec une ligne `English | Français` ; renvois mis à jour (documents, commentaires du code, `CLAUDE.md`) ; `verif_trad.py` tient `MANUAL.md` pour équivalent de `MANUEL.md`.
- **Documents**: `MODE_EMPLOI.md` becomes `docs/fr/MANUEL.md`, `PROCEDURES.md` and `HISTORIQUE.md` move to `docs/fr/`; `README.md` is now in English (GitHub home page), `README.fr.md` in French, with an `English | Français` line; references updated (documents, code comments, `CLAUDE.md`); `verif_trad.py` treats `MANUAL.md` as equivalent to `MANUEL.md`.

## v37 (23/10/2026)
### Lot 1 : corrections et ajouts de la page
- **Course** : la ligne « Mode » affiche « à pied · course » / « en vol · course » tant que la course est active.
- **Cône de portail** : taille apparente constante (échelle = distance / 12 entre 1 et 12, pointe immobile), visible jusqu'à `zoneInfoDist` (**150 m par défaut**, plage 5 à 500), infobulle avec la distance (« Portail → château · 120 m »).
- **Arrivée occupée** : le point libre le plus proche de l'occupant (anneaux 1,5 / 2,0 / 3,0 m autour de lui, 16 candidats), l'arrivant est tourné vers l'occupant, ligne console « arrivée occupée : décalé de X m (anneau R m) ».
- **Pseudo cité** : étiquette du nom de l'auteur, bulle et ligne du chat clignotent (0,5 s / 0,5 s) **sans limite de durée**, jusqu'à ma première action (touche, clic, mouvement, envoi). Remplace les 6 x 300 ms de la v33.
- **Hash** : `&` ou `#` séparent les paramètres (`hashParams`, une fonction pour la page, la coquille et la page carte).
- **Boussole** : cap en haut au centre (« NE 45° »), nord d'OpenSim = -Z, `rotate` pris en compte, case dans les Réglages visiteur ; `--compass` / `--no-compass`, `--north DEGRES` (config `compass`, `northDeg`).
- **`--help`** des quatre outils : première ligne « NOM vNN (jj/mm/aaaa) : fonction ».
- **Fenêtres Aide et Informations** : largeur réglable (bord droit, 260 px à 70 %), mémorisée, hauteur qui suit le contenu, empilées et collées.
- **Touche O** : ouvre / ferme la fenêtre Réglages (demande de Klaatou en cours de session ; R est déjà pris).
### Lot 2 : historique du chat
- Serveur : `--history` 200 par défaut, `--history-file`, `--history-days` (30 ; 0 = tout), message `history` (`before`, `n`, réponse `msgs`, `more`), numéros `n` et heures `t` sur les messages (anciens clients inchangés).
- Page : panneau défilable, réglage « Messages d'historique affichés » (200, 20 à 2000), bouton « Messages plus anciens », non lus dans le titre de l'onglet, « N messages vous citent ».
### Lot 3 : région par défaut, dossier lib, sous-dossiers
- Sans `?region=` : `X.config.json` de la page, puis `default.json`, puis `regions.json` (première adresse relative valide), sinon un message. `glb2html.py` écrit `default.json` la première fois ; `--default` ; `--maj` ne l'écrase pas sans `--default`.
- `--lib-url CHEMIN` (relatif ou `http(s)`), inscrit dans la table d'import de la coquille et retenu dans la config (`libUrl`) pour `--maj`.
- `?region=a/b/nom` (sous-dossiers) ; `--shared-shell DOSSIER/index.html` accepte un chemin ; les chemins de la config sont relatifs au dossier de la région.
- Tests : `tests/v37.py`, `tests/v37_chat.py`, `tests/v37_region.py`, `tests/h37.py` ; attentes adaptées dans `v33.py`, `v35.py`, `v36.py` (voir `CLAUDE.md`).

## v36 (23/10/2026)
### Lot A : touches, fenêtres, arrivées, repères, sons, copie de position
- **Touches (décisions de Klaatou).** **F** et **P** entrent en promenade et en sortent (en vue globale comme en promenade) ; dans le viewer, P pose une zone en promenade, **F**, **Maj+P** ou le bouton sortent. **F ne fait plus basculer le vol** : voler / atterrir = **Début** ou le bouton « Voler / Atterrir », ou **Page Haut** maintenu plus de 0,4 s au sol. Monter en vol : **Page Haut** ou **Espace** maintenu ; descendre : **Page Bas** ou **C** (atterrissage automatique au sol) ; sauter au sol : **Espace** ou **Page Haut** en appui bref. **E redevient la touche d'action des zones** (déclenchement « clic » ou « both »), invite « clic ou E : … » ; E ne saute plus, ne monte plus et ne fait rien d'autre.
- **Disposition du clavier (AZERTY / QWERTY).** La marche garde les codes physiques ; l'aide et la fenêtre Informations / État affichent les **lettres réelles** (Z Q S D ou W A S D, jamais les deux). Détection : `navigator.keyboard.getLayoutMap()` si présent (Chrome, Edge), sinon la langue du navigateur (fr, fr-FR, fr-BE : AZERTY ; le reste : QWERTY). Réglage visiteur « Disposition du clavier : Auto / AZERTY / QWERTY », mémorisé ; même règle dans le viewer. **M** est reconnue par la lettre imprimée (`e.key` = « m »), plus par le code physique : sur AZERTY c'était la touche « , ».
- **Aide et informations en trois temps.** La fenêtre « État » s'appelle **Informations / État**. **H** (aide) et **I** (informations) : masquée → déployée ; réduite → déployée ; déployée → masquée. Réduit / déployé et masqué sont mémorisés.
- **Arrivée occupée.** À chaque pose de l'avatar (ouverture, `#spawn=`, `#pos=`, arrivée par défaut, R, portail interne ou vers une autre région, « Aller à »), si un visiteur en promenade est à moins de 1 m (2 m en vertical), le nouvel arrivant passe au point libre le plus proche (anneaux de 1,2 / 2,4 / 3,6 m, sol à moins de 1 m d'écart, aucun mur, aucun visiteur à moins de 1 m). Présence pas encore connectée : contrôle refait à la réception de la liste (`welcome`), seulement si l'avatar n'a pas bougé de plus de 0,3 m. Sans place libre : pose à l'endroit demandé.
- **Repères de portail (cônes).** Petit cône pointé vers le bas (0,35 x 0,5 m, sommet à 2 m au-dessus du centre de la zone, teinte claire neutre, contour sombre) au-dessus de chaque portail et de chaque zone « enter » ou « both » ; arrivées seulement avec `--show-spawns`. Visible jusqu'à `zoneInfoDist` ; l'infobulle de la zone s'affiche au survol. **T** affiche / masque tous les cônes (mémorisé). `--zone-cone` / `--no-zone-cone` (défaut : affiché), config `zoneCone`, `MAJ_KEYS`, viewer (case + ligne de commande).
- **Sons.** Réglages visiteur : « Sons » (général) avec volume 0 à 100 (50), puis « Bip quand un message cite mon pseudo » (ne dit plus « sonore »), « Son à l'arrivée d'un visiteur » (deux notes montantes 660 puis 880 Hz) et « Son au départ d'un visiteur » (880 puis 660 Hz), toutes cochées par défaut. Web Audio sans fichier ; seulement pour les visiteurs en promenade du salon (jamais les spectateurs, jamais moi, jamais la liste initiale), au plus un son d'arrivée et un de départ toutes les 2 s ; le contexte audio démarre à la première action de l'utilisateur. Les anciens réglages du bip (`sound`) sont ignorés.
- **Copier ma position.** Bouton renommé « Copier ma position » avec une liste mémorisée **URL / xyz** (xyz = « 68.2, 39.0, -823.3 », point décimal, une décimale). Le champ « Aller à » accepte aussi une adresse complète contenant `#pos=x,y,z,yaw` (position et orientation).
- Tests : nouveau `tests/v36.py` ; attentes adaptées là où une règle de la v36 l'impose (voir `CLAUDE.md`, décisions de la v36).

### Lot B : langue de la page (français et anglais)
- **Un fichier de textes par langue** : `src/i18n/fr.json` et `src/i18n/en.json` (clés stables, texte pur, `{0}` `{1}` pour les valeurs, `.one` / `.other` pour les pluriels, `_name` = nom de la langue). `build.py` les intègre (`src/i18n.js` pour l'exécution) dans la coquille, la page autonome, la page « carte » et le viewer ; `build.py --i18n DOSSIER` choisit un autre dossier de langues. **Ajouter une langue = ajouter un fichier** (MODE_EMPLOI § 21.9). Texte absent : anglais, puis français, puis la clé.
- **Réglage « Langue / Language »** dans les Réglages visiteur : Auto (première langue de `navigator.languages` disponible, sinon l'anglais) puis chaque langue présente ; changer recharge la page. `#lang=en` (ou `fr`, `auto`) dans l'adresse est prioritaire et mémorisé. Tout texte visible est traduit : aide et groupes de touches, réglages, informations / état, invites de zones, chargement et erreurs (coquille comprise), chat, présence, carte des mondes, page `carte.html`. Les textes saisis par le propriétaire (noms de zones, panneaux) ne le sont pas.
- Tests : les autres tests fixent la locale française des contextes de navigateur (`new_context(locale="fr-FR", ...)`) ; nouveaux `tests/i18n.py` (mêmes clés, mêmes marqueurs, clés citées existantes et utilisées, aucun accent français en anglais) et `tests/v36_lang.py` (Auto, aucune lettre accentuée française dans l'interface en anglais, réglage, `#lang=`, repli, langue ajoutée par un fichier).

### Lot C : langue du viewer (`glb-viewer.html`)
- Même mécanisme que la page (lot B) : tous les textes du viewer (réglages, boutons, messages, aide, section « Clavier », commandes fabriquées) viennent de `src/i18n/*.json` (clés `viewer.*`), liste « **Langue / Language** » (Auto par défaut), `#lang=`, repli anglais, français, clé. Les noms de zones saisis ne sont jamais traduits. Le viewer ne reçoit pas les clés `py.*` (outils Python) ; les pages n'ont pas les clés `viewer.*`.
- Nouveau `tests/v36_viewer_lang.py` (Auto, aucune lettre accentuée française dans le viewer en anglais, réglage, `#lang=`, repli).

### Lot D : langue des outils Python, documentation
- **`--lang fr|en|auto`** (défaut `auto`) sur `glb2html.py`, `glb2tiles.py`, `oar2glb.py`, `presence_server.py` : messages, avertissements, erreurs et `--help`. Sans `--lang` : variable d'environnement `WEB3D_LANG`, puis langue du système, puis anglais. Les textes (clés `py.*`) sont intégrés dans chaque outil de `dist\` à la fabrication (fichiers autonomes) ; depuis `tools\` et `src\`, `i18n_py.py` et `i18n\` sont lus à côté ou dans `src\`. Options et commandes de modération du serveur (`liste`, `ejecter`, `bannir`, `bans`, `debannir`, `aide`) inchangées.
- Aide ajoutée aux options qui n'en avaient pas : `--host`, `--port`, `--max-total` (serveur), `--convoar` (oar2glb), `--sea`, `--anim`, l'argument `oar`.
- **`REFERENCE_OPTIONS.md` bilingue** : `gen_reference.py` lit chaque outil en français puis en anglais, écrit les deux textes dans chaque case « Effet » séparés par `<br>`, et échoue si une description manque dans une langue ; le mécanisme des descriptions de secours (« * ») est supprimé.
- **README.md** présente le projet (OpenSim, OAR, glTF, three.js, page promenable) et renvoie vers le nouveau **README.en.md**. `MODE_EMPLOI.md` : résumé en tête, § 21.10 (langue du viewer), § 21.11 (langue des outils). `PROCEDURES.md` : section 10 (touches et langue), serveur de présence à relancer pour la v36.
- Tests : nouveaux `tests/tools_lang.py` (aide anglaise sans lettre accentuée française pour chaque outil, `WEB3D_LANG`, priorité de `--lang`, langue du système, messages d'erreur) et `tests/doc_options.py` (toutes les options dans la référence, description non vide dans les deux langues, fichier à jour). Les autres tests fixent `WEB3D_LANG=fr`, et ceux qui copient un outil des sources copient aussi `i18n_py.py` et `i18n\` (`tests/glb2tiles.py`, `tests/terrain.py`).

## v35 (22/10/2026)
- **Aide en groupes courts** (Déplacement, Vol, Vue, Souris, Chat, Zones, Page), sans phrases ; plus de « Ctrl+C copie » ni d'explication de la sélection (le texte reste sélectionnable). **L'aide et le bloc d'état ont une barre de titre cliquable** qui les replie / déplie (état mémorisé : `glb2html_helpFold`, `glb2html_stateFold`) ; H et I masquent toujours tout. Bouton « Quitter la promenade (F) » supprimé ; en vue globale « Promenade (P) ».
- **Commandes à la Firestorm.** **F** ou **Début** : bascule le vol (en vue globale, F entre encore en promenade) ; **P** entre et sort de la promenade ; **E** / **Page Haut** : appui bref au sol = saut, maintenu plus de 0,4 s au sol = décollage (puis montée), maintenu en vol = monter ; **C** / **Page Bas** : descendre (atterrissage automatique) ; **course** : Maj ou double appui (moins de 300 ms) sur W, S, ↑, ↓ ; **M** : bascule vue subjective / troisième personne en promenade (carte des mondes hors promenade), **Ctrl+M** : carte des mondes partout ; **Fin** et **Alt + clic** : caméra derrière l'avatar ; Alt + glisser : orbiter. **E ne déclenche plus les zones** (clic, ou entrée dans le rayon d'un portail « en marchant dedans »). Tableau « Touches Firestorm / touches de cette page » : `MODE_EMPLOI.md` § 20.2.
- **Troisième personne** : la souris fait orbiter la caméra (lacet et tangage propres) sans tourner l'avatar ; l'avatar se tourne, de façon lissée, vers sa direction de déplacement quand une touche de marche est pressée ; la marche avant suit la caméra ; à l'arrêt on voit le devant de l'avatar. La présence transmet l'orientation de l'avatar, pas celle de la caméra.
- **Infobulle, clic et noms des zones en promenade** : 40 m au lieu de 14 m, réglable (`--zone-info-dist M`, config `zoneInfoDist`, de 5 à 200 ; champ dans le viewer ; `MAJ_KEYS`). Un nom affiché (showName) plus loin que la distance est masqué en promenade.
- **Copie dans le presse-papiers en http** : `navigator.clipboard.writeText` en contexte sécurisé, sinon textarea hors écran + `document.execCommand('copy')` ; « Copié » affiché ; si tout échoue, champ sélectionné et « Copie impossible : le texte est sélectionné, fais Ctrl+C ». Concerne les liens (personnel, position), les coordonnées et la commande du viewer.
- **`glb2html.py --maj` et la carte des mondes** : accepte `--register`, `--region-name`, `--region-xy`, `--region-url`, `--region-spawn`, `--thumb`, `--map`, `--map-url`, `--map-page`. Avec `--maj`, les chemins relatifs de `--register`, `--map`, `--map-page` et `--thumb` sont relatifs au dossier de la page (`-o`), et le message de fin le dit. Sans `--maj`, comportement conservé, avec une ligne qui dit où `regions.json` est écrit quand ce n'est pas à côté de la page. Le salon et la présence de la fiche viennent de la config existante.
- **Caméra libre et molette** : molette en promenade (page sans défilement) ; troisième personne : distance de la caméra 1 à 30 m (4 m, mémorisée) ; caméra libre : la molette avance / recule la caméra (pas de 15 % de la distance, 0,5 à 20 m, jamais sous le sol), vitesse des touches `max(marche, 0,5 x distance)` plafonnée à 60 m/s (Maj x3), Alt + glisser orbite autour de l'avatar à distance constante ; Fin remet la caméra derrière l'avatar à la distance par défaut.
- Viewer : F bascule le vol / entre en promenade ; P entre en promenade (en promenade P y pose toujours une zone ; **Maj+P** quitte) ; libellés « au clic » (plus « au clic ou touche E »).
- Tests : nouveau `tests/v35.py` ; attentes adaptées là où une règle de la v35 l'impose (voir `CLAUDE.md`, décisions de la v35) ; `MODE_EMPLOI.md` § 2 et nouveau § 20 (dont « Créer la carte des mondes »).

## v34 (22/10/2026)
- **Panneau d'aide sélectionnable.** Il reçoit de nouveau la souris (en v33 il la laissait passer au canvas) : son texte se sélectionne et se copie avec Ctrl+C (Ctrl+C n'est plus intercepté par la promenade ; C seule descend toujours). Le survol des marqueurs marche partout **sauf sous le panneau** ; son encombrement est borné (440 px / 45 % de la largeur, 42 % de la hauteur avec défilement).
- **Bloc d'état** distinct de l'aide (texte sélectionnable) : `Vue : …`, `Mode : à pied` / `Mode : en vol`, `Souris : …`, position, lignes des tuiles et de la vue d'ensemble. L'aide ne garde que les touches et réglages. **H** masque l'aide seule, **I** masque / affiche l'état. L'étiquette « Vue : … · au sol » disparaît.
- **Marqueurs** : avec `--zone-marker portee`, la zone de survol et de clic prend le rayon de l'anneau visible (l'infobulle apparaît sur l'anneau et dedans) ; avec `discret`, entre 0,6 m (comme avant) et 1 m.
- **Vol** : Page Haut / Page Bas (en plus de E / C), sans défilement de la page ; descendre jusqu'au sol pose l'avatar (le vol s'arrête, jamais sous le sol) ; bouton « Voler / Atterrir » dans la barre du bas.
- **Souris libre après Échap** : à la libération du pointeur (événement `pointerlockchange`, hors sortie de promenade), un clic, un double-clic ou un clic sur une zone ne redemandent plus le verrouillage ; le glisser-déposer tourne la vue ; touche **G** et bouton « Capturer la souris » recapturent ; état affiché dans le bloc d'état, remis à zéro à l'entrée en promenade.
- **Couleur en direct** : message `{t:'color', color:N}` (envoi limité à 300 ms côté page, dernière valeur toujours envoyée) ; `presence_server.py` valide (entier de 0 à 0xFFFFFF, sinon ignoré), ignore deux changements à moins de 0,2 s, diffuse aux autres ; l'avatar du visiteur prend la couleur. Compatible anciens clients et serveurs. **Relancer `presence_server.py`.**
- **`glb2html.py --maj`** : met à jour une région déjà générée en n'appliquant que les options explicitement données (une valeur égale au défaut mais donnée est appliquée), garde le reste de `X.config.json` et `X.zones.json`, écrit la version courante, renouvelle la coquille si elle diffère (copie datée `index.avant-AAAAMMJJ-HHMMSS.html`, dit en clair que la coquille est partagée), écrit `lib/` s'il manque ; échoue sans `X.config.json` en proposant la commande sans `--maj`.
- **Pseudo et lien personnel** : `#name=PSEUDO` documenté ; Réglages → « Copier mon lien personnel » (`#name=PSEUDO&key=CLE`, CLE = clé d'identité du navigateur, lien secret) ; à l'ouverture une clé au bon format devient celle du navigateur (confirmation à l'écran si le navigateur en a une différente) puis disparaît de l'adresse visible ; aucune modification du serveur. Page carte (`--map-page`) : champ « Mon pseudo » mémorisé, liens avec `#name=`.
- Tests : nouveau `tests/v34.py` ; `tests/v33.py` et `tests/v24.py` : attentes adaptées là où une règle de la v34 l'impose (aide qui ne contient plus « Vue : … », atterrissage automatique en descendant, aide masquée pour survoler les marqueurs ; voir `CLAUDE.md`, décisions de la v34). Docs : `MODE_EMPLOI.md` § 2, § 16 et nouveau § 19, `README.md`, `CLAUDE.md`.

## v33 (22/10/2026)
- **Démarrage avec une arrivée (`#spawn=`), région en tuiles : cause mesurée et corrigée.** Sur une région synthétique de 16 tuiles dont deux de plus d'un million de triangles (23 Mo, `tests/glbfab.py region_lourde`), avec le processeur ralenti 10 fois : écran noir de **121,6 s** (promenade à 125,7 s). Cause : le chargeur ne prenait l'arrivée pour référence que 4 s, puis revenait à la cible de caméra ; la tuile de l'arrivée, hors du rayon de la cible, était **déchargée et son téléchargement abandonné** (`TL.forcedUntil`), puis `loadTiles` attendait 120 s. Ce n'était pas la grille de collision (142 ms de calcul pour 1 million de triangles à vitesse normale, 2 s à x10). v33 : promenade à **7,1 s** (x10), 1,6 s à vitesse normale (2,6 s avant).
  - L'arrivée demandée est la **référence du chargeur** (`TL.anchor`) jusqu'au début de la promenade ; ses tuiles démarrent **avant la vue d'ensemble** et **aucune autre tuile ne démarre** avant qu'elles soient prêtes. Leur grille passe en premier (budget 40 ms par image contre 6) ; en promenade, la grille de la tuile de l'avatar passe toujours avant les autres.
  - **Jamais d'écran noir sans texte** : « Chargement du sol… n/m tuiles prêtes · N s », texte blanc sur fond noir encadré. Après 15 s l'écran noir est retiré (vue d'ensemble visible) et la promenade démarre dès que la tuile est prête (`TL.pending`) ; le délai de 120 s a disparu (après 60 s : « attente longue »). Une erreur de chargement n'est plus cachée par le fondu.
  - **Une ligne de console par tuile** prête ou en échec (`[tuile] … prête : 23.0 Mo · 1002668 triangles · téléchargement … · analyse du GLB … · attente en file de grille … · construction de la grille …`) et `tilesState().log`.
- **Arrivée par défaut.** Sans lien, si une arrivée `default` existe, la page s'ouvre cadrée dessus et F démarre à son point avec son orientation ; `--target` explicite garde la priorité pour le cadrage (nouvelle clé de config `targetExplicit` ; une config sans cette clé garde l'ancien comportement). **Retour à l'arrivée** : bouton et touche **R** (téléportation avec attente de la tuile en promenade, recadrage en vue globale).
- **Marqueurs** : `--zone-marker discret|portee|aucun` (défaut = comportement d'avant) et `--show-spawns` (arrivées jamais dessinées sans cette option) ; réglage dans l'export du viewer et dans le récapitulatif de la ligne de commande.
- **Promenade** : **vol** (touche Début ; E monte, C descend ; murs solides ; jamais sous le sol ; `--fly` / `--no-fly`), **trois vues** (V : subjective, troisième personne, caméra libre ; la vue est écrite dans l'aide), champ **« Aller à x, y, z »** (virgule ou point décimal), **« Copier le lien de ma position »** (`#pos=x,y,z,yaw`, lu à l'ouverture comme une arrivée anonyme).
- **Chat** : saisie persistante (Entrée envoie et garde la saisie ouverte, Échap la ferme, les flèches déplacent l'avatar), **enregistrement** dans un fichier texte UTF-8 côté navigateur, **pseudo cité** (gras et « @ », bulle qui clignote 6 fois, bip Web Audio ; trois cases mémorisées), **complétion `@`** (5 pseudos au plus).
- **Couleur de l'avatar** : sélecteur mémorisé, envoyé dans `hello` ; `presence_server.py` accepte un entier de 0 à 0xFFFFFF et rejette sans bruit tout le reste. **Relancer `presence_server.py`.** `--log-ip raw` vérifié par un test (IP en clair dans la console et le journal) et documenté avec le rappel RGPD.
- **Zones enregistrées dans le dossier de la région** (viewer, Edge et Chrome, File System Access) : `X.zones.json` écrit directement, ancien gardé sous `X.zones.bak.json`, chemin et heure affichés ; sans l'API ou si refusé : téléchargement et phrase « enregistre ce fichier dans le dossier de la région… ». **F5 suffit** ensuite. `glb2html.py --tiles --zones` avec le fichier déjà en place : « zones déjà en place ».
- **Correctif (v32) découvert par les tests** : le script `glb2html.py` exporté par le viewer (bouton « Exporter le script Python ») plantait (`NameError: ZONES_LIVE`) : la constante manquait dans le bloc des défauts. Corrigé et testé (le script exporté génère une page).
- Le panneau d'aide laisse passer les clics (il s'agrandit : champ « Aller à », lien) ; `tests/tuiles.py` : le texte attendu **commence par** « Chargement du sol… » (le décompte et le temps sont ajoutés).
- Tests : nouveau `tests/v33.py` (159 contrôles ; navigateur : Chromium sans tête, vrai `presence_server.py`, région de tuiles lourdes) ; toutes les suites précédentes passent.
- Docs : `MODE_EMPLOI.md` § 2 et nouveau § 18, `README.md`, `CLAUDE.md` (décisions v33).

## v32 (22/10/2026)
- **Le viewer ouvre une région en tuiles.** Bouton « Ouvrir une région en tuiles (dossier) » (dossier qui contient `X.tiles.json`, choix ou glisser-déposer ; fichiers lus sur place, un par un, à la demande : jamais 1,3 Go en mémoire), ou `glb-viewer.html?tuiles=chemin/X.tiles.json` quand le viewer est servi en http (chemin relatif à la page, mêmes règles de sécurité que la coquille). Il utilise le chargeur de la coquille (`loadTiles` de `core.js`, source de fichiers abstraite : adresses http ou dossier choisi), donc mêmes rayon, marge, budgets et vue d'ensemble. **Repère du modèle d'origine, aucun recentrage** : zones, arrivées, cible et trou de la mer produits sont ceux de `glb2html.py --tiles`. Cible initiale = centre de l'étendue (même règle que `--tiles`). Toutes les fonctions d'édition de zones fonctionnent (créer, déplacer, rayon et hauteur, portails, arrivées, panneaux, Home Assistant, P en promenade). Le placement par clic se fait sur les tuiles détaillées chargées ; un clic hors tuile chargée dit en texte « Pas de tuile détaillée chargée à cet endroit… » et charge la tuile. Export `X.zones.json` (nom de la région), import d'un `X.zones.json` existant pour le compléter, récapitulatif de commande `glb2html.py --shared-shell -o X.html --tiles X.tiles.json --zones X.zones.json …` (hauteur de mer par défaut 20 m comme `--tiles`, cible écrite seulement si elle diffère). Export HTML autonome et `.zip` désactivés (pas de GLB unique), rotation non proposée, trou de la mer relatif au centre de la région. Ouvrir ensuite un `.glb` ferme le mode tuiles (tuiles et vue d'ensemble libérées, caméra, brouillard et distance maximale d'origine : `closeTiles`). Testé : dossier choisi, glisser-déposer (entrées de dossier simulées, sous-dossier), `?tuiles=`, refus de `..`.
- **Coordonnées.** Nouvelle section « Coordonnées (m) » du viewer : point visé (clic simple) et cible en texte (x, y, z, une décimale), boutons « Copier le point visé » et « Copier la cible ». La coquille affiche dans le panneau d'aide la position de la cible en vue globale ou de l'avatar en promenade (« Position cible (vue globale) : x 123.5 · y 15.0 · z -77.7 m »).
- **Zones liées à un objet en mode tuiles.** `glb2tiles.py` écrit dans les `extras` de chaque nœud copié `ref` (référence stable dans le GLB entier : le nom s'il est unique, sinon `nom#index`, rang dans l'ordre de parcours) et `box` (boîte monde de l'objet ENTIER, identique dans chaque morceau d'un objet réparti sur plusieurs tuiles) ; `X.tiles.json` porte `nodeRefs: 1`. Coût mesuré (GLB synthétique de 40 000 nœuds) : +0,5 s sur 8 s, +3 Mo sur 230 Mo. La coquille et le viewer indexent les nœuds des tuiles chargées par `ref` et résolvent les zones liées : la zone **apparaît quand la tuile de l'objet est chargée** (boîte de l'objet entier, même si un seul morceau est chargé) et disparaît au déchargement (absente de la scène, de la détection de proximité et des portails ; reconstruction des seules zones quand la résolution change). Le viewer lie une zone à l'objet cliqué (référence lue dans `extras.ref` en remontant les parents). Les références sont celles des noms du GLB, pas celles du chargeur de three.js (qui renomme les doublons) : une zone liée écrite en mode tuiles s'utilise en mode tuiles. **Anciennes tuiles** (sans `nodeRefs`) : zones liées ignorées avec « …redécouper avec glb2tiles v32 » en console ; `glb2html.py --tiles` avertit quand des zones sont liées ; `glb2tiles.py --analyse` et `--vue-ensemble-seule` signalent des tuiles existantes sans références. `--sans-references` écrit l'ancien format.
- **Coquille changée** (`core.js`, `template.html`) : une coquille `index.html` existante est différente et n'est jamais écrasée ; la supprimer avant de régénérer.
- Tests : nouveau `tests/v32.py` (53 contrôles : références d'objets dans les tuiles, objet réparti sur 4 tuiles, nom partagé, ancien format ; viewer en mode tuiles : dossier, glisser-déposer, `?tuiles=`, zone libre, portail, arrivée, zones liées à « Statue » et « Banc#1 », clic hors tuile, coordonnées et copie, export, commande, réimport, retour à un GLB ; coquille avec `glb2html.py --tiles --zones` : positions à 0,05 m, zone liée absente puis présente au chargement de la tuile, objet réparti, déchargement, arrivée par lien, positions affichées ; anciennes tuiles), `tests/glbfab.py` étendu (option `village`, terrain à face avant vers le haut pour le lancer de rayon). **`tests/tuiles.py` : la génération de ses tuiles reçoit `--sans-references`** (ses attentes ne changent pas : en format v31 les zones liées restent ignorées) ; toutes les autres suites passent sans modification.
- Docs : `MODE_EMPLOI.md` § 17, 17 bis et nouveau § 17 ter (pas à pas), `README.md`, `CLAUDE.md`.

## v31 (22/10/2026)
- **Images vides ou invalides (`glb2tiles.py`).** Sur la région « Free House Gallery 4X4 », 778 images sur 19 799 avaient un `bufferView` de 0 octet et faisaient échouer leur tuile (« THREE.GLTFLoader: Couldn't load texture »). Toute image embarquée de 0 octet, d'un autre format que PNG/JPEG/WebP ou **tronquée** (mesuré dans Chromium : un PNG, un JPEG ou un WebP coupé échoue comme une image vide, d'où la vérification de la fin du fichier) est remplacée à l'écriture par un PNG gris de 4 x 4 pixels (gris 128, celui de `oar2glb.py`), écrit une seule fois par tuile et partagé par toutes les références de la tuile. Matériaux, textures et coordonnées de texture inchangés. Vérification par en-tête, fin de fichier et en-têtes de blocs (l'image n'est pas lue en entier). `--analyse` et le rapport donnent le nombre d'images remplacées (distinctes et occurrences) ; `X.tiles.json` reçoit `replacedImages` (et un nombre par tuile).
- **Sortie de promenade (F).** `walkStop()` ne remet plus la caméra exactement où elle était : la cible de la vue globale (cercle d'atterrissage) est posée **au sol sous la dernière position de l'avatar** ; la caméra garde **le même décalage** (distance et direction) qu'avant l'entrée en promenade. En mode tuiles le chargeur suit cette cible : les tuiles autour de l'avatar restent chargées (avec l'ancien comportement elles partaient, testé). Valable aussi pour un GLB unique.
- **Vue d'ensemble légère `X.overview.glb`.** Produite par `glb2tiles.py` avec le découpage (`--sans-vue-ensemble` pour s'en passer) ou seule (`--vue-ensemble-seule`, mêmes options de découpage ; le découpage recalculé doit retrouver exactement les tuiles de `X.tiles.json`, sinon erreur claire). Un nœud par fichier de tuile (nom et `extras.tile` = clé de la tuile), un seul matériau, **aucune image**, couleurs de sommets : couleur moyenne de la texture de chaque matériau avec Pillow (facultatif), sinon couleur de base ; couleurs de sommets du terrain conservées. Chaque primitive **unique** est simplifiée une seule fois (regroupement de sommets sur une grille proportionnelle à sa boîte, Python standard) puis recopiée avec la matrice de chaque instance (testé : 25 simplifications pour 64 instances). Le terrain (pièces `extras.terrain`) est rééchantillonné à part sur un réseau régulier commun de 4 m : aucune fente entre patches (testé sur les arêtes ouvertes), hauteurs à moins de 5 cm. Omis : objets de plus grande dimension sous `--ov-seuil` (3 m), primitives translucides (BLEND), objets à squelette. Budgets `--ov-budget` 25 Mo et `--ov-budget-tri` 1 500 000 : le terrain prend au plus la moitié (son pas grossit sinon), puis les plus grands objets d'abord ; le seuil effectif monte, et la résolution baisse si le budget oblige à omettre des objets de plus de `--ov-seuil-max` (24 m). Rapport : poids, triangles, objets gardés et omis (par cause), couleurs, temps. `--analyse` imprime en plus la répartition des instances par étendue (1 à 64 m) pour choisir le seuil. Lecture du GLB par morceaux de 4 Mo au plus (testé), progression affichée.
- **Valeur par défaut du seuil (3 m).** Calcul de taille à l'écran, pas mesure sur la région : avec un champ de 38 degrés sur 1 080 pixels de haut, 3 m couvrent environ 22 pixels à 210 m (limite du rayon de chargement) et environ 8 pixels à 600 m. Le budget relève le seuil si besoin ; sur la vraie région, le tableau de `--analyse` donne les effectifs réels.
- **Coquille.** Si `X.tiles.json` mentionne `overview` (chemin relatif de même règle de sécurité que les tuiles), la vue d'ensemble est chargée **avant** les tuiles. Cellule masquée dès que la tuile détaillée est affichée (même bloc synchrone que l'ajout du groupe : jamais les deux, jamais aucun), réaffichée au déchargement ou en échec. Elle n'est utilisée ni pour les collisions, ni pour le sol, ni pour « Chargement du sol… », et n'entre pas dans `tileMaxMo` / `tileMaxTri` ; la ligne d'information (texte) la compte à part (« Vue d'ensemble (à part) : … Mo · … triangles »). La vue globale se cadre sur toute la région (distance maximale, brouillard et plan lointain suivent l'étendue) ; double-clic dessus : la cible se place au point lointain et les tuiles s'y chargent. Panne de la vue d'ensemble (404, fichier illisible) : avertissement, « Vue d'ensemble indisponible », comportement de la v30. Ancien `X.tiles.json` : comportement de la v30, cadrage sur le rayon. Le chargeur retire `/`, `.` et les espaces des noms de nœuds : la correspondance se fait par `extras.tile` (`userData.tile`).
- **`glb2html.py --tiles`** place aussi `X.overview.glb` à côté de la page (même règle que les tuiles : rien n'est copié si tout est déjà là) ; une entrée `overview` dangereuse (`..`, `:`…) est refusée avant toute écriture.
- **Tuiles d'une précédente exécution.** `glb2tiles.py` écrit les nouvelles tuiles, puis supprime les `T_*_*_*.glb` du dossier qui ne figurent plus dans le nouvel index (avant : tous supprimés d'abord) et en donne le nombre. Les autres fichiers ne sont pas touchés.
- **Durées mesurées** (GLB synthétiques de maillage régulier, Python 3.13 sans numpy) : 0,5 / 2 / 8 / 24 millions de triangles uniques en 0,3 / 1,2 / 4,5 / 13 s (environ 1,8 M triangles uniques par seconde, linéaire), mémoire 25 / 31 / 68 / 164 Mo ; 20 000 petits meshes et 40 000 instances : 15 s, 377 Mo ; terrain de 1 024 m (256 patches de 4 225 sommets) : 3,6 s, 57 Mo. Pillow (couleur moyenne d'une texture) : 2 ms (JPEG 512²), 5 ms (JPEG 1 024²), 19 ms (JPEG 2 048²), 21 ms (PNG 1 024²), 106 ms (PNG 2 048²).
- **Estimation pour « Free House Gallery 4X4 » (1,27 Go), à vérifier : aucune mesure sur le vrai fichier.** Vue d'ensemble seule, hors lecture et écriture des tuiles : terrain ≈ 4 s ; objets de 25 à 70 millions de triangles uniques (889 Mo de géométrie à 12 à 35 octets par triangle) : de 15 s (débit des maillages réguliers) à 4,5 min (débit des petits meshes : 0,26 M triangles par seconde) ; couleurs moyennes : 10 905 images distinctes à 2 à 20 ms, soit 20 s à 4 min. Total : de l'ordre de **1 à 9 minutes, probablement 3 à 5**, mémoire sous 1 Go. L'analyse et l'écriture des tuiles (déjà dans la v30) s'y ajoutent ; la vérification des 19 799 images ne lit que des en-têtes.
- Tests : nouveau `tests/v31.py` (65 contrôles : images invalides dont un témoin Chromium, vue d'ensemble, budgets, terrain sans fente, une simplification par primitive unique, tuiles obsolètes, sortie de promenade avec et sans tuiles, vue d'ensemble dans la coquille, panne, ancien index), `tests/glbfab.py` (GLB synthétiques), `tests/tuiles.py` ajusté (la géométrie de la vue d'ensemble fait partie de la base mémoire). Les autres tests passent sans modification.
- Docs : `MODE_EMPLOI.md` § 2, 17 et 17 bis, `README.md`, `CLAUDE.md`.

## v30 (22/10/2026)
- **La coquille charge une région découpée en tuiles par `glb2tiles.py`.** Champ `tiles` dans `X.config.json` (chemin relatif de `X.tiles.json`) ; sans lui, rien ne change (aucune clé de tuiles n'est écrite, les tests v23, v24, v27, portail_interne, modulaire et smoke passent sans modification). La page charge les tuiles dont la boîte est à moins de `tileRadius` m de l'avatar (en vue globale : de la cible), les plus proches d'abord, `tileConcurrency` téléchargements à la fois ; elle décharge au-delà de `tileRadius + tileMargin` (hystérésis), puis, si `tileMaxMo` ou `tileMaxTri` sont dépassés, les plus lointaines d'abord. Distance mesurée à la boîte réelle de la tuile (`min` / `max` de `X.tiles.json`), en plan X,Z. `?rayon=NNN` dans l'adresse remplace `tileRadius` (essais).
- Chargement par le chargeur existant (GLTFLoader, Draco, Meshopt) à partir d'un `ArrayBuffer`, analyse asynchrone, ajout à la scène seulement quand la tuile est prête, un groupe nommé `tile:<fichier>` par tuile. Déchargement complet : `disposeObject` (géométries, matériaux, textures) plus fermeture des images décodées ; `renderer.info.memory` revient au niveau de base (testé). Échec (404, GLB corrompu) : message dans la page, ligne d'information, nouvelle tentative plus tard (3 s, puis 6, 12… jusqu'à 30 s), sans bloquer les autres tuiles.
- **Promenade et collisions par tuile.** `buildCollisionGrid` devient un générateur (`collisionGridSteps`) : la promenade ordinaire l'exécute d'une traite (résultat identique) ; en mode tuiles, une grille par tuile est construite par tranches de 6 ms au plus par image, dès le chargement de la tuile, et supprimée au déchargement. Sol et murs viennent des seules tuiles prêtes (grille composite). L'avatar n'avance jamais vers un point dont une tuile n'est pas prête : déplacement bloqué, indicateur texte « Chargement du sol… », reprise dès que la tuile est prête ; ni chute ni saut. La touche F attend la tuile sous l'avatar (F de nouveau : annuler) ; une téléportation (portail interne) vers une zone non chargée attend de même. Les sols des patches de terrain, qui ont des bords communs, se prolongent d'une tuile à l'autre sans saut (testé sur 8 frontières).
- **Repère** : celui du modèle d'origine, sans recentrage (les tuiles gardent leurs coordonnées) ; `rotate` est appliqué à la racine des tuiles. La mer est centrée sur le centre de l'étendue des tuiles. La caméra se cadre sur le rayon de chargement. **Zones** : les zones libres fonctionnent comme avant ; les zones liées à un élément du modèle (champ `mesh`, référence `nom#index` calculée sur tout le modèle) sont ignorées avec un avertissement en console. Présence, chat, carte des mondes, portails : inchangés.
- **Ligne d'information** (texte seul, dans le panneau d'aide s'il existe) : tuiles chargées / total, Mo, triangles, tuiles en cours et en échec. En mode tuiles, la vue globale ne montre que les tuiles chargées (la vue d'ensemble légère viendra dans un autre lot).
- **`glb2html.py --tiles X.tiles.json`** (sans .glb ; `-o` désigne la région ; avec `--shared-shell` ou seul, implique `--modular`) : écrit `X.config.json` (champ `tiles` et `tileRadius` 150, `tileMargin` 60, `tileMaxMo` 200, `tileMaxTri` 8 000 000, `tileConcurrency` 4, réglables par `--tile-radius`, `--tile-margin`, `--tile-max-mo`, `--tile-max-tri`, `--tile-concurrency`), `X.zones.json`, la coquille et `lib/` comme d'habitude. `X.tiles.json` et ses tuiles ne sont copiés que s'ils ne sont pas déjà à côté de la page (sinon : « rien n'est copié » ; copie fichier par fichier de ce qui manque ou de taille différente) ; le message dit ce qui est fait. Cible de caméra par défaut : centre de l'étendue (hauteur 20 m) ; hauteur de la mer par défaut : 20 m. Chemins de tuiles refusés s'ils contiennent `..`, `:`, `?`, `#`, `\`, un segment vide ou commencent par `/` (règle identique dans la coquille, qui refuse aussi un champ `tiles` de ce genre sans aucune requête).
- La coquille change (chargement des tuiles) : une coquille existante différente n'est pas écrasée (avertissement habituel) ; la supprimer pour la renouveler.
- **`glb2tiles.py` : « octets gagnés » de `--exclure`.** Le calcul (géométrie et images qu'aucun objet conservé n'utilise) était correct : il vaut 0 quand tous les objets exclus partagent leurs primitives ou leurs images avec des objets conservés (cas d'un cube commun). Le rapport et `--analyse` le disent maintenant : ligne « octets des exclus qu'un objet conservé utilise aussi (non gagnés) » et phrase d'explication quand le gain est 0 ; clé `bytesShared` dans `excluded` de `X.tiles.json`. Test ajouté.
- Tests : nouveau `tests/tuiles.py` (région synthétique de 64 patches et 24 maisons découpée en 16 tuiles ; Chromium sans tête, réponses des tuiles retenues ou remplacées avec `page.route`) ; `tests/glb2tiles.py` étendu.
- Docs : `MODE_EMPLOI.md` § 17 bis, `README.md`, `CLAUDE.md` (décisions v30, limites, feuille de route).

## v29 (22/10/2026)
- **`tools/oar2glb.py` : terrain complet des régions de plus de 256 m.** convoar ne produit qu'un nœud « Terrain » plafonné (257 x 267 m sur une région de 1 024 m). La carte de hauteurs de l'OAR (`terrains/*.r32`) sert maintenant à construire des patches de `--terrain-patch` m (défaut 64), un mesh de (P+1)² sommets chacun, nommés « Terrain i,j », objets racine de la scène. Bords partagés identiques (hauteurs, normales, couleurs), dernier patch plus petit si n-1 n'est pas multiple de P, normales par différences centrées sur toute la carte, un seul matériau « terrain » simple face, indices 16 bits, pas de coordonnées de texture, couleur par sommet (`COLOR_0`) : sable humide sous l'eau, sable sec puis herbe en dégradé léger selon l'altitude, roche grise au-delà d'environ 35 degrés (palette dans `MODE_EMPLOI.md` § 15). Niveau d'eau : `WaterHeight` de `settings/*.xml`, sinon 20 m ; journalisé.
- `--terrain auto|oui|non` (défaut `auto`) : en `auto`, le nœud « Terrain » de convoar est remplacé seulement s'il couvre moins de 95 % de la carte ; région de 256 m ou terrain complet : GLB identique octet pour octet à celui de `--terrain non`. Le filtre des objets hors région épargne les patches.
- `--terrain-seul GLB OAR` (sans convoar, GLB de plusieurs Go) : le GLB n'est pas chargé en entier (JSON réécrit, chunk binaire recopié par morceaux de 8 Mo, nouveaux tampons ajoutés à la fin) ; sortie `X-terrain.glb` ou `--sortie`, l'original n'est jamais écrasé, aucune pause. OAR sans carte de hauteurs : message clair, code 0, rien d'écrit.
- Journal `[terrain]` : carte, niveau d'eau et son origine, patches, sommets, octets ajoutés, durée.
- **`tools/glb2tiles.py` : pause finale.** `input("Entrée pour fermer...")` ne lève plus `EOFError` sans console (script, tâche planifiée) : la pause est ignorée si stdin n'est pas interactif ; `--nopause` existait déjà. Même garde dans `oar2glb.py`.
- **`tools/glb2tiles.py --exclure REGEX`** (insensible à la casse, répétable) avec `--exclure-max-tri` (24) et `--exclure-max-meshes` (1) : retire du découpage les objets racine (et leurs descendants) dont le nom correspond ET qui respectent les deux garde-fous (par exemple les « boîtes de livraison » de 12 triangles d'un catalogue) ; jamais de décision sur l'étendue (boîte gonflée par les tampons partagés). Les exclus n'entrent pas dans les tuiles ni dans les calculs de poids, triangles et budget. `--analyse` et le rapport final : nombre d'exclus, triangles retirés, octets gagnés, objets conservés par les garde-fous, 20 noms les plus fréquents ; clé `excluded` dans `X.tiles.json` (seulement avec l'option). Expression invalide : message clair.
- Tests : nouveau `tests/terrain.py` ; `tests/glb2tiles.py` étendu (`--exclure`, pause sans console).
- Docs : `MODE_EMPLOI.md` § 15 et § 17, `README.md`, `CLAUDE.md` (décisions v29, feuille de route).

## v28 (21/10/2026)
- **Nouvel outil `tools/glb2tiles.py`** (fabriqué dans `dist/glb2tiles.py`) : découpe un GLB énorme en tuiles autonomes `X.tiles/T_<niveau>_<i>_<j>.glb` + `X.tiles.json`. Ni le viewer ni la coquille ne sont modifiés : le chargement des tuiles viendra dans un autre lot.
- **Lecture par morceaux** : le GLB n'est jamais chargé en entier (en-tête JSON, puis indices, positions et images par seek/read). Avancement dans le journal toutes les 5 % ou 10 s. GLB compressé (Draco, meshopt) et accessors `sparse` : refus avec message.
- **Découpage** : quadtree adaptatif sur X,Z, cellules non vides seulement, budget en Mo **et** en triangles (`--budget`, `--budget-tri`, `--min`). Objet racine gardé entier si poids autonome ≤ `--entier-poids` ET étendue ≤ `--entier-etendue`, sinon réparti instance par instance (parents recopiés avec leurs transformations). Objet avec skin : jamais réparti (joints hors de l'objet, `inverseBindMatrices` recopiés). Mesh unique plus lourd que le budget : avertissement. Meshes partagés dupliqués dans chaque tuile.
- **Compactage** : seuls les sommets indexés sont gardés (positions, normales, tangentes, UV, couleurs, joints, poids, cibles), renumérotés, indices en 16 bits si possible, min/max des positions recalculés, `byteStride` et `normalized` gérés (éléments de 3 octets complétés à 4).
- **`--analyse`** (lecture seule) : mesures de `glb-stats`, 10 meshes les plus lourds, 10 instances les plus éloignées, nombre de tuiles et duplication prévus, racines entières/réparties, recommandation en une phrase (« pas de découpage nécessaire » sous `--seuil` Mo et `--seuil-tri` triangles). Les positions ne sont lues que pour les primitives qui n'utilisent qu'une partie d'un tampon partagé (boîte exacte) ; le résumé le chiffre.
- `tools/glb-stats.py` : le calcul est découpé en fonctions communes `modele(g)` et `rapport(...)`, réutilisées par `glb2tiles.py` ; sortie inchangée (vérifié octet pour octet). `build.py` copie `glb-stats.py` dans `dist/` à côté de `glb2tiles.py`.
- `--version` (`glb2tiles vNN (jj/mm/aaaa)`, sans journal ni pause), version en première ligne de `glb2tiles.log`.
- Tests : nouveau `tests/glb2tiles.py` (GLB synthétiques : léger, accessor partagé, racine de 80 m, racine de 600 m à 1 000 enfants, mesh hors budget, mesh réutilisé, skin, instance à 3 km, Draco refusé, lecture par morceaux, version).
- Docs : `MODE_EMPLOI.md` § 17, `README.md`, `CLAUDE.md` (décisions v28, feuille de route).

## v27 (21/10/2026)
- **Repère des avatars visiteurs : la bulle de chat n'est plus recouverte.** Les repères sont empilés de bas en haut : nom, bulle (si elle existe), losange, avec une marge entre chacun, calculée sur les tailles réelles des sprites (`scale.y`). Le nom et la bulle suivent le même facteur d'éloignement k (la bulle grossit avec la distance comme le nom, donc le nom ne la recouvre plus de loin) ; le bas du losange est toujours au-dessus du haut de la bulle, de 1 à 4 lignes, de près comme de loin. Sans bulle, le losange est exactement à sa hauteur d'avant ; à l'apparition ou à la disparition d'une bulle il glisse (environ 0,2 s) au lieu de sauter. Ni couleur ni forme modifiées, protocole de présence inchangé.
- `getPresence()` expose en plus, par visiteur, `stack` (hauteurs bas / haut du nom, de la bulle et du losange, distance à la caméra), pour les tests.
- Tests : nouveau `tests/v27.py` (faux WebSocket injecté, sans serveur ni réseau) : nom < bulle < losange pour 1 et 4 lignes, à 8 m et à 120 m ; sans bulle, hauteur inchangée ; retour à la hauteur d'origine quand la bulle expire.

## v26 (21/10/2026)
- **Coquille unique en mode modulaire.** Une seule coquille (par défaut `index.html`) et un seul `lib/three-0.160.0/` servent plusieurs régions d'un même dossier ; chaque région n'ajoute que `NOM.glb`, `NOM.config.json` et `NOM.zones.json`. Adresse : `index.html?region=NOM` (`NOM.html` accepté : l'extension est retirée).
- La coquille reste identique, octet pour octet, pour toutes les régions (elle lit `?region=` à l'exécution). **Sans paramètre `region`, comportement inchangé** (fichiers déduits du nom de la page) : les pages déjà publiées et leurs coquilles continuent de marcher. Sans paramètre ni fichier correspondant : « Erreur : … introuvable (HTTP …) ».
- **Sécurité.** NOM doit être un seul nom de fichier : un nom vide, contenant `/` `\` `:` `?` `#` ou `..`, des caractères de contrôle, ou commençant par un point est refusé avec un message dans la page et **aucune requête réseau** (sinon `?region=https://autre-site/x` ferait charger config, zones et modèle depuis un site étranger). Contrôle fait avant toute requête ; le script `glb2html.py` applique la même règle à `-o`.
- `glb2html.py --shared-shell [COQUILLE.html]` (implique `--modular`) : `-o` désigne la région ; n'écrit que `X.glb`, `X.config.json`, `X.zones.json`, plus la coquille et `lib/` **s'ils sont absents** (une coquille existante et différente est conservée, avec avertissement). `--register` écrit l'adresse `COQUILLE.html?region=NOM` dans `regions.json` ; `--config-only` et `--zones-only` marchent avec cette structure. Vérifiés : `#spawn=` ajouté après la query string (carte, portails), « vous êtes ici » (reconnu par le salon puis par l'adresse complète), portail vers la même région (aucune navigation) ou vers une autre région de la même coquille.
- Viewer : « Exporter la structure modulaire (.zip) » donne `index.html`, `NOM.glb`, `NOM.config.json`, `NOM.zones.json`, `lib/` (la région s'ouvre à `index.html?region=NOM`) ; le récapitulatif pour le script a une case « Coquille commune » (`--shared-shell` à la place de `--modular`). **Changement** : le `.zip` ne contient plus `NOM.html` mais `index.html`.
- `tools/oar2glb.py` : `--version` (affiche `oar2glb vNN (jj/mm/aaaa)` sans journal ni pause), version en première ligne du journal (`[oar2glb] …`), fabriqué dans `dist/oar2glb.py` par `build.py` (marqueur `__VERSION__`, comme `presence_server.py`).
- `tools/oar2glb.py --reencode` : les textures que Pillow ne sait pas lire sont remplacées par un gris neutre 4x4 au lieu d'être laissées à convoar (constat : convoar plante dans `OpenJPEG.DotNetDecode64` après environ 30 minutes sur une région 4x4 de 17 173 textures dont 762 illisibles) ; liste écrite dans `X-reenc-illisibles.txt` ; 8 cœurs au plus et lots de 512 pour borner la mémoire ; test ajouté dans `tests/oar2glb.py`.
- Tests : `tests/modulaire.py` étendu (deux régions avec la même coquille, région simple inchangée, absence de fichier, paramètres refusés `../x`, `https://…`, `a/b`, vide, point initial, encodés en pourcentage, sans aucune requête réseau ; carte, `#spawn=`, portails) ; `tests/oar2glb.py` (version source et `dist/`, première ligne du journal).
- Docs : `MODE_EMPLOI.md` § 16 (coquille unique), § 6 et § 15 ; `README.md` ; `CLAUDE.md` (décisions v26 ; feuille de route : régions énormes, notes seulement, rien d'implémenté).

## v25 (20/10/2026)
`tools/oar2glb.py` : correction des animaux riggés (animesh) et des prims invisibles, validée sur un vrai OAR (Jungle_Isle : 771 parties, 34 meshes riggés). Cette version regroupe les itérations de mise au point du 20/10/2026.
- **Meshes riggés reconstruits depuis l'OAR.** Pour tout mesh riggé, le `.llmesh` de l'OAR (`assets/*_mesh.llmesh`) est décodé (positions, normales, UV, triangles, domaine de position, bloc skin zlib + LLSD binaire) et `bind_shape_matrix` est appliquée ; l'échelle du prim est ignorée. Raison : la géométrie que convoar écrit pour ces meshes est inutilisable (étendues de sommets identiques pour des animaux différents, échelle cuite inconnue de l'OAR). Aucune règle propre à un animal. Matériaux et textures repris du nœud GLB (face i = primitive i), sens des UV détecté. Si le `.llmesh` est illisible, le mesh reste tel que convoar l'a produit.
- **Placement.** Les morceaux d'un même animal (un cheval = 6 meshes de même nom, chacun avec sa `bind_shape_matrix`) sont déplacés ensemble : centrés à l'horizontale sur la racine, rotation = racine x rotation du premier morceau, pieds sous la boîte racine (z moins la moitié de son échelle) ou à l'altitude de la racine si elle est elle-même riggée. Le terrain de l'OAR n'est pas utilisé. Garde-fou : une taille hors de 0,1 à 12 m laisse le mesh tel quel.
- **Prims invisibles retirés** (`--keep-invisible` pour les garder) : toutes les faces à alpha 0, ou texture invisible standard (`8dcd4a48-…`, `3a367d1c-…` ; `e97cf410-…` est le dégradé alpha, visible), nœuds dont tous les matériaux sont à alpha 0, et boîte racine d'animesh (prim simple, racine d'un objet dont toutes les autres parties sont des meshes riggés). Les enfants d'une racine retirée restent.
- **Correspondance nœud GLB ↔ partie de l'OAR** : UUID du prim, sinon UUID du mesh, sinon nom + position (2 m), ordre de l'OAR à distance égale. convoar ne conserve aucun UUID : sur Jungle_Isle tout passe par nom + position.
- **`--diag`** : ne modifie rien, ne lance pas convoar ; une ligne par partie de l'OAR (nom, UUID, riggé, échelle du prim, `bind_shape_matrix`, domaine de position, transparent, boîte racine d'animesh, nœud GLB trouvé et méthode, matériau GLB). Lit le `.gltf` de `<oar>-GLTF` (conservé par `--keep`), sinon le `.glb` voisin, ou `--glb`. Journal dans `oar2glb.diag.log` (la conversion écrit `oar2glb.log`).
- **`--reperes`** : un mât rouge de 15 m à chaque animal riggé posé, pour les retrouver dans le viewer.
- **Textures** : constat sur Jungle_Isle : `--reencode` faisait manquer environ 150 images sur 353 (textures grises) ; sans lui, aucune absente. Le script compare les images annoncées par le `.gltf` aux fichiers présents, relance convoar (2 essais de plus au maximum) en gardant les images déjà écrites, et résume les absentes en une ligne.
- Journal : « N mesh(es) riggé(s) remis à l'échelle, M prim(s) invisible(s) retiré(s) » et une ligne `[contrôle]` par animal (objets dont la boîte englobante contient son centre).
- Tests : `tests/oar2glb.py` (OAR synthétique, faux convoar, deux variantes de GLB : UUID dans les extras ou noms seuls ; cheval en 2 morceaux, mesh non normalisé, racine tournée, taille implausible, image manquante).
- `MODE_EMPLOI.md` : section 15 complète (commandes de `oar2glb.py`).

## v24 (19/10/2026)
- Page exportée (autonome et modulaire) : plus aucun cylindre pour les zones lien web, commande HA et portail. Zone liée à un élément : aucun objet ajouté ; au survol, curseur main, léger contour de l'élément et infobulle (nom + destination : adresse web, « Région : … », « Commande : … » ; jamais le webhook). Zone non liée : marqueur discret au sol (disque plat de 0,4 m + anneau fin, semi-transparent) avec le même survol ; la surface de visée est plus large que le marqueur et masquée par le relief. Clic = suivre le lien. Plus de panneau de texte permanent : le nom ne s'affiche qu'au survol ou à portée (« E : … »).
- Nouvelle option par zone « Toujours afficher le nom » (champ `showName`, décochée par défaut ; viewer, `clean_zones`, `.zones.json`, `.reglages.json`) : nom permanent au-dessus de l'élément ou du marqueur ; panneau complet pour une zone non liée de forme « panneau ».
- Viewer (édition) : cylindres conservés et toujours visibles pour toutes les zones non liées, panneaux compris (portée), contour pour les zones liées. Pas d'infobulle en édition.
- Changement de comportement : les zones non liées de forme « panneau » ne sont plus dessinées dans la page exportée sauf avec « Toujours afficher le nom ».
- La page exportée expose `window.__viewer` (comme le viewer) pour les tests.
- Tests : nouveau `tests/v24.py` (aucun mesh de cylindre, zone liée sans objet ajouté, marqueurs, infobulle avec destination exacte, webhook non affiché, marqueur masqué par le relief, clic, nom permanent, cylindres du viewer, case à cocher), en modulaire et en autonome.
- `MODE_EMPLOI.md` : nouvelle section 2 bis.

## v23 (19/10/2026)
- Viewer, clic : un clic simple sur le modèle n'a plus d'effet sur la cible caméra ni sur le cercle d'atterrissage, dans aucun mode. Il affiche le nom de l'élément ET les coordonnées du point touché (x, y, z, 2 décimales) dans « picked » et la barre d'état. Seul le double-clic choisit la cible / l'atterrissage, comme la page exportée.
- Viewer, zone : bouton « Placer ici (dernier point cliqué) » (copie x, y, z du dernier clic simple).
- Liaison à un élément : on lie le morceau réellement cliqué. Si son nom est partagé par plusieurs objets (OAR : prims répétés), la zone stocke `nom#index` (rang de l'objet parmi ceux de ce nom, ordre de parcours three.js). Nom unique : le nom seul, comme avant (zones existantes inchangées). Règle commune : `resolveMeshRef` (core.js) et `resolve_mesh_ref` (glb2html.py). glb2html.py n'ouvre pas le GLB : il ne fait que transporter la référence.
- `LINK_MAX` passe de 30 à 10 m. Refus : « Élément trop grand (L × l × h m) : probablement fusionné avec un bâtiment dans l'OAR. Délie-le dans OpenSim ou utilise une zone cercle. »
- Viewer : au chargement d'un GLB dont les réglages sont restaurés depuis le navigateur, la barre d'état dit « Réglages restaurés depuis la mémoire du navigateur (N zone(s)) ».
- Correctif : « Oublier les réglages de ce fichier » était annulé en 1,5 s par l'enregistrement automatique ; la mémoire reste maintenant vide jusqu'à la prochaine modification.
- Rotation de la région (0, 90, 180, 270°, axe vertical) : réglage `rotate` (liste dans le viewer, `--rotate` dans glb2html.py, `rotate` dans la config, `.reglages.json` et la commande générée ; relu par `--settings`). Appliquée à la racine du modèle au chargement, avant recentrage, boîte englobante, sol de promenade, trou et vignette. Changer la valeur dans le viewer fait tourner du même angle, autour du centre de la région : zones (position + orientation), arrivées, caméra, cible (donc atterrissage), dernier point cliqué, et le trou de la mer (non demandé, mais il resterait hors de l'île sinon). Zones liées : elles suivent leur élément. Les zones d'un fichier donné à `--rotate` sont déjà dans le repère tourné.
- `MODE_EMPLOI.md` mis à jour pour la v23 : clic et double-clic, « Placer ici », formats de lien web, limite de 10 m et linksets OpenSim, rotation et vignette, dépannage, nouvelle section 14 « Réglages mémorisés ».
- Tests : nouveau `tests/v23.py` (clic simple sans effet, double-clic, « Placer ici », deux meshes de même nom à 100 m, mesh de 30 m refusé, rotation 180 avec zone sur le mesh nord, mémorisation, page générée `--rotate 180` aux mêmes positions que le viewer, « Oublier »). Pour obtenir de vrais doublons de nom, le modèle de test instancie un mesh à deux primitives : three.js rend uniques les noms de nœuds (`_instance_N`), mais les enfants des clones gardent leur nom.

## v22 (19/10/2026)
- Portail interne : un portail dont la « Page de destination » est vide, ou désigne la page elle-même, pose le visiteur sur le point d'arrivée indiqué de la même région (fondu, sans rechargement : présence et chat conservés). Avant, la page restait sur un écran noir. Arrivée absente : message « Point d'arrivée … introuvable dans cette région ».
- Noyau : `teleportTo(pos, yaw)` (hors promenade : `walkStart`). Les portails « en marchant dedans » sous les pieds à l'arrivée ne se déclenchent pas tout de suite (pas de ping-pong).
- Viewer : libellé « Page de destination (adresse ou fichier .html ; vide = cette région) » ; l'aperçu applique le portail interne en promenade.
- `MODE_EMPLOI.md` : zones, arrivées, portails (même région et autre région), panneaux, liaison, zones privées, publication, dépannage.
- Tests : nouveau `tests/portail_interne.py` ; `tests/modulaire.py` attend le chargement réel des pages exportées au lieu d'un délai fixe (échouait sur une machine lente).

## v21 (19/10/2026)
- Correctif viewer, « Lier à un élément » sur un gros modèle (Atoll) : le contour affiché était un énorme cube noir ou un petit cube sous la région, et le cercle d'atterrissage pouvait se déplacer.
- Mode liaison exclusif : le noyau ignore clics, double-clics et survol pendant la liaison (le double-clic déclenchait l'atterrissage) ; il reste verrouillé 600 ms après une liaison réussie. Le mode se quitte en cliquant sur le bouton, en posant une zone ou en plaçant le trou.
- On lie le mesh nommé touché (éléments traversables ignorés), non un parent. Boîte englobante calculée en coordonnées monde après mise à jour des matrices depuis la racine (`boxOfMeshes`). Boîte vide ou non finie : élément refusé.
- Un élément de plus de 30 m est refusé avec un message ; le refus laisse le mode actif.
- Le viewer affiche le nom choisi, sa taille en mètres et un contour fil de fer. La sélection d'une zone liée contourne l'élément lui-même (la boîte du groupe de repère, non rendue, produisait le cube parasite).
- Test : modèle à racine décalée et mise à l'échelle ×2 avec voile traversable et sol géant (`tests/modulaire.py`, `test_liaison`).

## v20 (18/10/2026)
- Mode modulaire universel : la coquille `<page>.html` est la même, octet pour octet, pour toutes les régions (~85 Ko). Elle déduit ses fichiers de son propre nom (`X.html` charge `X.config.json`, `X.glb` et `X.zones.json` du même dossier) : aucun nom écrit en dur, elle se copie sous un autre nom avec ses trois fichiers frères renommés. Titre de l'onglet = champ `room` de la config, fond = `skyColor`. `lib/three-0.160.0/` contient toujours Draco et Meshopt (la coquille ne dépend plus du contenu du `.glb`).
- Zones relues à chaque rechargement : `X.zones.json`, sinon `zones.json` du même dossier, sinon aucune zone, sans erreur. Corrige la v19, où modifier `zones.json` dans le dossier du site n'avait aucun effet (les zones étaient figées dans la config). Le mode modulaire écrit les zones dans `X.zones.json`, jamais dans `config.json` (`zones: []`).
- `--config-only` ne touche pas `X.zones.json`, sauf si `--zones` est donné. `--zones-only` marche sur une page modulaire (`-o X.html --zones z.json`). Régénérer avec `--modular` sans source de zones n'écrase pas un `X.zones.json` existant.
- Viewer : bouton « Exporter la structure modulaire (.zip) » à côté de « Exporter HTML autonome » (inchangé) : `X.html`, `X.glb`, `X.config.json`, `X.zones.json`, `lib/three-0.160.0/` (`draco/` compris). Le `X.html` du zip est identique octet pour octet à celui de `glb2html.py --modular` : `build.py` prend le texte de la coquille dans `gen_tpl.py` (`build_shell`), sans le recopier.
- Zones liées à un élément du modèle (champ `mesh`, nom exact) : l'élément devient cliquable (curseur main, contour au survol), touche E à moins de `radius` mètres de l'élément, portail déclenché en s'approchant. Un élément traversable (`walkIgnore`) ne bloque pas le clic (valable pour toutes les zones). Si l'élément est introuvable dans le modèle, la zone reste à sa position.
- Viewer : boutons « Lier à un élément » (le clic ignore les éléments traversables : il lie la boîte, pas le voile transparent devant) et « Délier » dans chaque zone. `mesh` est validé dans `clean_zones`.
- `--title` et `--zones-live` sont ignorés (avec avertissement) en mode modulaire.
- Tests : nouveau `tests/modulaire.py` (coquille identique, copie renommée, rechargement des zones, secours `zones.json`, `--config-only` / `--zones-only`, zones liées, voile traversable, touche E, portail à l'approche, deux exports du viewer, zip) ; `tests/smoke.py` inchangé.

## v19 (18/10/2026)
- Mode modulaire : `--modular` écrit une coquille légère `<page>.html` (~80 Ko), `<page>.glb` (octets bruts, non encodés), `<page>.config.json` (le même `cfg` que la page autonome, zones et carte comprises) et `lib/three-0.160.0/` partagé par toutes les pages du dossier (modules à plat, décodeurs Draco/Meshopt ajoutés au besoin). La page se charge par `fetch` : elle exige http(s) (message explicatif si ouverte depuis le disque). Le mode autonome reste le défaut.
- `--config-only -o page.html` : réécrit seulement `<page>.config.json` (et `regions.json` / la page carte avec `--register` / `--map-page`), sans toucher au `.glb` ni à la coquille. Le salon (`room`) existant est conservé si `--room` n'est pas donné. Les visiteurs rechargent la page pour voir le changement.
- `build_html` est scindé : `build_cfg` fabrique le dictionnaire de réglages (commun aux deux modes) ; `build_html` accepte `modular=True`.
- Viewer : case « Mode modulaire » (ajoute `--modular` à la commande, courte ou non). L'export de page depuis le viewer reste autonome.
- `tests/smoke.py` : teste le mode modulaire sous `python -m http.server` (chargement des 3 GLB, cfg identique au mode autonome, modification de `config.json` puis rechargement, `--config-only`, config absente, ouverture depuis le disque).

## v18 (18/10/2026)
- `--settings [FICHIER]` : le script relit tous les réglages enregistrés par le viewer (trou, vagues, caméra, zones, fiche de région, vignette). La ligne de commande l'emporte sur le fichier.
- Viewer : case « Commande courte » (utilise `--settings`).
- `--register` sans `.glb` : ajoute ou met à jour une région dans `regions.json` sans rien régénérer (région d'un collègue, par exemple).
- Chaque région peut porter son propre serveur de présence (`presence`) ; la carte interroge chaque serveur.
- `--map-url` accepte plusieurs adresses séparées par des virgules (cartes de plusieurs propriétaires, fusionnées).
- `--thumb` accepte une adresse http(s) (vignette en lien).
- `--map-page` n'écrase plus la page carte par une page vide.

## v17 (18/10/2026)
- Carte : `--register`, `--region-name`, `--region-url`, `--region-xy`, `--region-spawn`, `--thumb`.
- Page web « carte des mondes » : `--map-page` (liens réels vers chaque région, compteurs de visiteurs).
- Viewer : bouton « Enregistrer la vignette (.jpg) », champ « page carte », ligne de commande avec `--register`.
- Placement compact de la carte : les grands vides entre régions sont compressés.

## v16 (18/10/2026)
- Mémorisation des réglages par fichier, carte des mondes (touche M), zones/portails, présence, chat, modération.

## v1 à v15
- Développement initial (viewer, export HTML autonome, promenade, présence). Les décisions sont dans CLAUDE.md.
