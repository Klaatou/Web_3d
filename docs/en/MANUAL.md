# Web_3d manual (1.17.0)

> **Summary.** This manual follows the project from end to end, theme by theme: getting started, with the vocabulary (chapter 1), the tools (2), converting an OAR (3), measuring and cutting up a big region (4), the viewer and the zones (5), building the page (6), the page from the visitor's side (7), tiled regions (8), the world map (9), the presence server (10), the JSON file reference (11), troubleshooting (12) and, as an appendix, what each version brought (13). For **every option** of the tools, with its effect and the default values of its parameters, in French and English: `docs/REFERENCE_OPTIONS.md` (generated from the tools by `gen_reference.py`). To **do a task step by step**: `PROCEDURES.md`. Language of the page and tools: § 7.49, § 7.51 and § 7.50.

## 1. Getting started

Web_3d turns an OpenSim region (a `.oar` backup) into a **3D web page** you walk around in with a browser: you can see the other visitors, chat, and cross portals to other places. Visitors install nothing.

### 1.1 A few words of vocabulary

| Word | What it is |
| --- | --- |
| **Region** | a piece of OpenSim world (terrain, buildings, objects). In the file names of this manual, `NOM` is the name of your region: `NOM.oar`, `NOM.glb`, `NOM.zones.json`… |
| **OAR** (`NOM.oar`) | the backup of an OpenSim region. |
| **GLB** (`NOM.glb`) | a 3D model file that browsers can display. `oar2glb.py` makes it from the OAR. |
| **Tiles** | a very heavy region is cut into pieces (the tiles), which the page loads as you walk. |
| **Viewer** (`glb-viewer.html`) | a page you open yourself, with your `.glb`: it is used to look at the model, to adjust how it is displayed (sea, rotation, camera…), to place the zones and to prepare the world map (chapter 5). |
| **Zone** | a place in the model to which something is attached: an **arrival point** (where the visitor appears), a **portal** (leading to another place or another region), a sign, a web link, a Home Assistant command, a picture on a wall, a private zone. Zones are saved in `NOM.zones.json`. |
| **Page** | the `.html` file visitors open. It comes in two forms (below). |
| **Standalone page** | a single `.html` file that contains everything, the model included. Simple to send, but everything has to be redone after each change. |
| **Page with a shell** | the **shell** is the generic page `index.html`: a common player that can display any region of the folder. Each region keeps its data in files next to it (`NOM.glb`, `NOM.config.json`, `NOM.zones.json`); you open it with `index.html?region=NOM`. This is the form to prefer when there are several regions. |
| **Presence** | an optional server that shows the other visitors and carries the chat. |
| **World map** | a page (`carte.html`) that presents the regions of a site and leads to each one. |

### 1.2 Three paths

| Path | For whom | Where |
| --- | --- | --- |
| **Ready-to-use package** (`galerie-photos.zip`, `region-simple.zip`, `salle-concert.zip`) | trying it without building anything | the GitHub repository's releases page; `GUIDE.md` § 1.1 |
| **From the OAR to the page** | having your own region in a page | chapters 3 (convert), 5 (viewer and zones), 6 (page) |
| **The tools one by one** | heavy regions, a multi-region site, map, presence | chapters 2 and 4 to 10 |

`GUIDE.md` tells the path in order, task by task; `PROCEDURES.md` gives step-by-step procedures; this manual is the full description, theme by theme.

### 1.3 Where to look

To find a document or a procedure, see `INDEX.md`.

| I want to… | Chapter |
| --- | --- |
| know what each file in `dist` is for | 2 |
| convert an OAR to `.glb` | 3 |
| measure or cut up a huge region | 4 |
| adjust the model and place arrivals, portals, signs, links, images | 5 |
| build or update the page | 6 |
| know what the visitor can do (keys, flight, chat…) | 7 |
| load a tiled region in the page | 8 |
| link several regions with a map | 9 |
| see other visitors, moderate, keep a log | 10 |
| know the fields of the JSON files | `REFERENCE_JSON.md` (former chapter 11) |
| understand a failure | 12 |
| know what each version brought | 13 |

## 2. The tools and their files

The ready-to-use files are already in the repository's `dist/` folder: there is no need to build them to use them. `python build.py` is only needed if you change `src/` or `tools/`; it assembles everything into `dist/` (`dist/` is never edited by hand).

| File in `dist` | Role | Chapter |
| --- | --- | --- |
| `oar2glb.py` | converts an OAR to `.glb` and rebuilds the full terrain | 3 |
| `extraire_batiments.py` | outputs from an OAR and its `.glb` one recentred `.glb` per object group | 3 |
| `iar2oar.py` | turns an IAR (OpenSim inventory) into a minimal OAR | 3 |
| `oars2site.py` | turns a folder of OARs into a web site, one region after the other (separate document: CONVERT_OARS.md) | separate document |
| `diag_carte.py` | diagnoses why the map shows no nicknames (queries the presence server with and without the key) | 9 |
| `web3d_gui.py` | opens the tools in a window: tool list, basic-use examples, option help, run button, Windows shortcuts | 3.9 |
| `glb-stats.py` | measures a `.glb`; must stay next to `glb2tiles.py` | 4 |
| `glb2tiles.py` | cuts a huge `.glb` into tiles and makes `NOM.overview.glb` (the overview) | 4 |
| `glb-viewer.html` | the viewer: you open a `.glb` in it to adjust it and place the zones | 5 |
| `glb2html.py` | builds the page (standalone or with a shell) and keeps sites up to date: `--update`, `--register`, `--map-page`, `--scan-sites`, `--audio-list` (playlist of an audio zone, § 5.20) | 6 |
| `index.html` | the shell: the generic page that displays the regions of a folder (see the vocabulary, § 1.1) | 6 |
| `carte.html` | the world map | 9 |
| `presence_server.py` | the presence and chat server (needs the Python module `websockets`) | 10 |
| `favicon.ico` | the pages' default icon | 6 |

For **every** option of each tool, with its effect and the default values of its parameters: `docs/REFERENCE_OPTIONS.md`.

## 3. Convert an OAR to GLB (`tools/oar2glb.py`)

`oar2glb.py` turns an OpenSim region backup (`.oar`) into a single `.glb` file ready for the viewer and for `glb2html.py`. It runs convoar¹, repairs its output and assembles everything. The output is written next to the OAR: `NOM.oar` gives `NOM.glb`.

¹ **Prerequisites**: **oar2glb.py** relies on the external converter **convoar.exe**
  Already supplied in this repository, in `dist/convoar/` (copy of https://github.com/Misterblue/convoar/tree/master/dist, Apache-2.0, see `THIRD-PARTY.md`)
  Copy without the `*.pdb` files and `NLog.xml`; tried by Klaatou on Windows (conversion of a small region, 10/11/2026) and on Linux with Mono (§ 3.11).
  Without convoar.exe, oar2glb.py cannot perform the OAR → GLB conversion.

**PBR materials.** convoar dates from May 2022 (.NET Framework 4.8, OpenSim libraries of that time) and does not read the OpenSim 0.9.3 PBR materials: a PBR face keeps, at best, its ordinary texture or colour. Since 1.9.12, `oar2glb.py` reads them itself from the OAR and applies them to the GLB, once convoar has run (§ 3.10; `--no-pbr` to skip).

### 3.1 The commands (PowerShell, a single line)

First go to the script's folder: `cd "P:\_OpenSim\SL&OS\Web_3d"`.

| Need                                                                       | Command                                                                                   |
| -------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Normal conversion                                                          | `python oar2glb.py "J:\...\NOM.oar"`                                                        |
| Conversion that keeps the intermediate folders (needed for `--diag`)       | `python oar2glb.py "J:\...\NOM.oar" --keep`                                                 |
| Find the animals in the viewer (a 15 m red mast on each)                   | `python oar2glb.py "J:\...\NOM.oar" --keep --markers`                                       |
| Keep invisible prims                                                       | `python oar2glb.py "J:\...\NOM.oar" --keep-invisible`                                       |
| Check what the script sees, without changing anything                      | `python oar2glb.py "J:\...\NOM.oar" --diag`                                                 |
| Same, naming the GLB or the `.gltf` to compare                             | `python oar2glb.py "J:\...\NOM.oar" --diag --glb "J:\...\NOM-GLTF\fichier.gltf"`              |
| Do not wait for "Enter" at the end                                         | add `--nopause`                                                                           |
| Without the OpenSim 0.9.3 PBR materials                                    | add `--no-pbr`                                                                   |
| Smaller PBR textures (lighter GLB, less graphics memory)                   | add `--pbr-size 256`                                                             |
| Lighten the ordinary textures (lighter GLB, textures less useful to whoever saves them) | add `--tex-size 1024` (pixels) and/or `--tex-quality 60` (JPEG compression); see § 3.12 |
| Try texture values without doing the conversion again | `python oar2glb.py --tex-only "J:\...\NOM.glb" --tex-size 1024` (writes `NOM-tex1024.glb` beside it; the original is never modified) |
| Write a rights notice in the GLB (proof of origin, does not prevent copying) | add `--copyright "© NOM 2026"` (taken over by `glb2tiles.py` in every tile; see `THREAT_MODEL.md` § 8) |
| Add the complete terrain to an existing GLB, without running convoar again | `python oar2glb.py "J:\...\NOM.oar" --terrain-only "J:\...\NOM.glb"` (writes `NOM-terrain.glb`) |
| Read only the OAR's lights again, without convoar (1.15.90)                | `python oar2glb.py "J:\...\NOM.oar" --lights-only` (rewrites `NOM.lights.json` next to the OAR; the GLB is not touched; § 3.4) |
| Read only the OAR's doors again, without convoar (1.15.272) | `python oar2glb.py "J:\...\NOM.oar" --doors-only` (rewrites `NOM.doors.json` next to the OAR; the GLB is not touched; § 3.4) |

Before converting again, delete the old intermediate folder: `Remove-Item -Recurse -Force "J:\...\NOM-GLTF*"`.

### 3.2 The options

| Option                    | Effect                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--keep`                  | keeps the `NOM-GLTF` folder (images, buffers, `.gltf`); required to run `--diag` afterwards                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| `--keep-invisible`        | keeps fully transparent prims (removed by default)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `--markers`               | adds a 15 m red mast on each rigged animal placed; the node name gives the animal and its size; remove them by running again without the option                                                                                                                                                                                                                                                                                                                                                                                   |
| `--diag`                  | changes nothing and does not run convoar: lists each part of the OAR (see below)                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `--glb CHEMIN`            | with `--diag`: GLB or `.gltf` to compare; by default the `.gltf` of the `NOM-GLTF` folder, otherwise the neighbouring `NOM.glb`                                                                                                                                                                                                                                                                                                                                                                                                       |
| `--max N`                 | maximum height (m) of an object; above it, it is removed; default 10000 (1.16.15; before: 600). Beside the region, an object is kept up to 1,100 m from the edge                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `--convoar CHEMIN`        | path of `convoar.exe` (default: the `CONVOAR` variable, otherwise `convoar` from the PATH, otherwise `convoar/convoar.exe` or `convoar.exe` next to `oar2glb.py`); if it is not found, the message gives the download address                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `--reencode`              | **to be avoided**: re-encodes the textures before convoar; on Jungle_Isle it made about 150 textures out of 353 go missing (grey textures). Only use it if convoar shows many "unhandled number of components" errors or crashes in `OpenJPEG.DotNetDecode64` (return code 3221225477). Textures that Pillow cannot read are replaced by a 4x4 grey (list in `NOM-reenc-illisibles.txt`, next to the OAR) so as not to leave them to convoar's decoder; sculpt maps stay intact; at most 8 cores and batches of 512 to limit memory |
| `--nopause`               | do not wait for "Enter" at the end (the pause is also skipped when there is no console, with `--terrain-only` and `--tex-only`, and with `--help` or `-h` since 1.10.3)                                                                                                                                                                                                                                                                                                                                                                                                                |
| `--terrain auto\|yes\|no` | complete terrain from the height map (see below); `auto` by default                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| `--terrain-patch N`       | side of a terrain patch in metres, from 2 to 255; default 64                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `--terrain-only GLB`      | does not run convoar: adds the complete terrain to this GLB and writes `NOM-terrain.glb` next to it (the original is never modified)                                                                                                                                                                                                                                                                                                                                                                                                |
| `--output FICHIER`        | with `--terrain-only` or `--tex-only`: output file instead of `NOM-terrain.glb` or the name chosen by `--tex-only` (never the original); with `--lights-only`: the lights file to write                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `--no-pbr`                | do not apply the OpenSim 0.9.3 PBR materials (convoar ignores them: the prims then keep an ordinary material); see § 3.10 |
| `--pbr-size N`            | maximum side, in pixels, of the PBR textures added to the GLB (default 512; 0 = original size); needs Pillow (`pip install pillow`); see § 3.10 |
| `--tex-size N`            | reduces the GLB's ordinary textures: any texture whose longest side exceeds N pixels is scaled down to N (0 = nothing, otherwise 16 to 8192; examples 1024, 512, 256); JPEG, or PNG if it is transparent; does not touch the PBR textures; needs Pillow (`pip install pillow`); see § 3.12 |
| `--tex-quality Q`         | compresses the ordinary textures as JPEG of quality Q (1 to 95), without changing their pixels; alone, recompresses the opaque textures; with `--tex-size`, also sets the quality of the reduced textures (85 if absent); needs Pillow; see § 3.12 |
| `--tex-only GLB`          | does not run convoar: applies `--tex-size` and/or `--tex-quality` to this GLB and writes `NOM-tex1024.glb`, `NOM-q60.glb` or `NOM-tex1024-q60.glb` beside it (the original is never modified; no OAR needed) |
| `--copyright TEXT`        | rights notice written in the GLB (glTF `asset.copyright` field, invisible to the visitor); it follows the file if it is copied and serves as proof of origin, without preventing anything; `glb2tiles.py` takes it over in every tile (`THREAT_MODEL.md` § 8) |
| `--doors-only` | does not run convoar: only reads the OAR's doors again and rewrites `NOM.doors.json` (or the `--output` file); the GLB is not touched (1.15.272, § 3.4) |
| `--teleports-only` | does not run convoar: only reads the teleport panels of the OAR again and rewrites `NOM.teleports.json` (or the `--output` file); the GLB is not touched (1.16.25, § 5.29) |
| `--vehicles-only` | does not run convoar: only reads the vehicles of the OAR again and rewrites `NOM.vehicles.json` (or the `--output` file); the GLB is not touched (1.16.30, § 5.30) |
| `--slides-only` | does not run convoar: only reads the objects that change picture again and rewrites `NOM.slides.json` and the `NOM.slides` folder (or next to the `--output` file); the GLB is not touched (1.16.36, § 5.31) |
| `--effects-only` | does not run convoar: only reads the fires, smokes and fountains on click again and rewrites `NOM.effects.json` and the `NOM.effects` folder (or next to the `--output` file); the GLB is not touched (1.16.41, § 5.32) |
| `--sounds-only` | does not run convoar: only reads the ambient sounds again and rewrites `NOM.sounds.json` and the `NOM.sounds` folder (or next to the `--output` file); the GLB is not touched (1.17.40, § 3.4) |
| `--no-doors` | do not write `NOM.doors.json` (1.15.272) |

### 3.3 Complete terrain for regions larger than 256 m (v29)

convoar produces only **one** "Terrain" node whose extent is capped (for example 257 x 267 m on a 1,024 m region: one sixteenth of the region has no ground). The complete height map is in the OAR (`terrains/*.r32`, one sample per metre). `oar2glb.py` uses it to build the ground:

- **Patches.** Squares of P x P metres (`--terrain-patch`, 64 by default), each a mesh of (P+1)² vertices. Edges are shared between neighbours (same heights, same normals, same colours: no crack, continuous lighting). The last patch of a row is smaller when n-1 is not a multiple of P. Each patch is a root object named `Terrain i,j` (i: column towards the east, j: row towards the north). World frame: X = x, height = h, Z = -y. A single "terrain" material (white, metal 0, roughness 1, single-sided), 16-bit indices, **no texture coordinates**: the look comes from the vertex colour (`COLOR_0`).
- **Normals** by central differences over the whole map (a single difference at the edges of the map).
- **Vertex colour** from the altitude `a` above the water level and the slope:

| Situation                   | Colour (red, green, blue)                                                             |
| --------------------------- | ------------------------------------------------------------------------------------- |
| `a` ≤ 0 (under water)       | wet sand (166, 150, 104)                                                              |
| 0 < `a` ≤ 1 m               | dry sand (214, 196, 142)                                                              |
| 1 to 4 m                    | gradual transition from dry sand to grass                                             |
| `a` ≥ 4 m                   | grass, light gradient from (98, 146, 66) at `a` = 4 m to (132, 140, 78) at `a` = 80 m |
| slope from 32 to 38 degrees | gradual transition towards grey rock (122, 120, 116); beyond 38 degrees: rock         |

- **Water level.** `WaterHeight` read from `settings/*.xml` in the OAR, otherwise 20 m (OpenSim's default). The log says which value is used and where it comes from.
- **When to replace.** `--terrain auto` (default): if convoar's "Terrain" node exists and covers less than 95 % of the map (boxes compared in the world frame), it is removed from the scene and the patches are added. Otherwise (256 m region, terrain already complete, no "Terrain" node) the GLB is **not modified**: it is identical to the one from `--terrain no`. `--terrain yes` always adds the patches (and removes convoar's "Terrain" if it exists); `--terrain no` does nothing. A GLB that already contains patches does not get any more. The filter of objects outside the region never removes the patches.
- **Never two overlapping terrains** (1.11.11 and 1.11.12). When the GLB contains `Terrain i,j` patches, `oar2glb.py` removes the mesh of any convoar "Terrain" node that still has it above them (safeguard `terrain_doublon`, one `[terrain]` line in the log); `glb2tiles.py` does not tile a root node named exactly `Terrain` that has a mesh and no `extras.terrain`, as soon as at least one root carries `extras.terrain`: it is in neither the tiles nor the overview (without patches, nothing changes). A GLB, tiles or an overview made with the old code are to be redone (re-tile). Tests: `tests/terrain.py` and `tests/glb2tiles.py`.
- **`--terrain-only GLB`** (without running convoar again, for a GLB of several GB): the GLB is **not loaded in full**. The JSON header is rewritten, the binary chunk is copied in pieces of 8 MB, the new buffers are added at the end. Output `NOM-terrain.glb` next to the original (or `--output`); the original is never overwritten, and nothing is written if convoar's terrain is already complete. The data of the old "Terrain" stay in the file, unused (a few MB). No "Enter" pause at the end.
- **Log.** Line `[terrain] map N x N samples (1 m); water level E m (origin); K patch(es) of P m; V vertices; B MB added; duration`. An OAR without a height map gives `this OAR has no height map ... nothing is modified` (return code 0, no error).
- **Not in this batch**: OpenSim terrain textures (the four textures blended according to altitude), level of detail of the terrain for the overview.

Test: `python tests/terrain.py` (synthetic OAR and GLB).

### 3.4 What the script fixes

- **Rigged animals (animesh).** The geometry convoar writes for these meshes is unusable (giant hippos, tiny or flying elephants, shapes shared between animals). The script rebuilds it from the OAR's `.llmesh` file: positions, normals, UVs, triangles, then `bind_shape_matrix`; the prim's scale is ignored. The pieces of one animal stay together. The animal is centred on the position of the object's root and its feet are placed under the root box (at the altitude of the root if it is itself rigged). The textures come from convoar (face n of the mesh = material n). No rule depends on an animal's name. An animal whose computed size falls outside 0.1 to 12 m stays as convoar produced it (the log says so).
- **Invisible prims.** Removed: prims whose faces all have alpha 0 or carry a standard invisible texture, nodes whose materials are all transparent, and the root box of an animesh (simple prim, root of an object whose other pieces are all rigged meshes). The children of a removed root stay.
- **Textures.** The script compares the images announced by the `.gltf` with the files present; if some are missing, it runs convoar again (at most 2 more attempts), keeping the images already written.
- **Positions of regions larger than 256 m** and objects outside the region: processing unchanged. The terrain of these regions is completed by the patches (see "Complete terrain").
- **Empty meshes (1.15.116).** convoar writes a mesh of the OAR that has no geometry without `primitives`; glTF requires at least one primitive, the page stops ("Cannot read properties of undefined") and Blender refuses the file. The script removes these meshes (the nodes that used them stay, with their children) and the `children` lists that became empty. **Convert again** an OAR whose GLB is refused this way.
- **Object parts at an absurd position (1.15.117).** A part (link) of an object can come from the OAR billions of metres away (9.8e31 m seen): the region's bounding box then stretches to infinity, and the page shows nothing (view, ground, tile cutting). The script applies to each child node the rule for objects outside the region (region size + 10 m horizontally, `--max` in height): the part leaves with its children, the rest of the object stays, and a `[hors région]` line of the log names it. Terrain patches are never removed.
- **Sculpted prims (1.15.15, redone in 1.15.77).** convoar writes their texture coordinates upside down (trees, palm leaves, grass, flowers). The script turns them the right way up in the frame of each prim's texture: the face's repeats, offset and rotation are read from the OAR, so that a texture rotated by 90° is flipped on the right axis. A mesh shared with a non-sculpted prim, or by sculpts whose texture is transformed differently, is left as is (a `[sculpts]` line says so). The GLB carries the marker `asset.extras.sculptUV`, which `glb2tiles.py` copies into `NOM.tiles.json`, the tiles and the overview (1.15.78). **Like the viewer (1.15.236, 1.15.237).** When the sculpt map can be read in the OAR (JPEG 2000, with Pillow), the script does not keep convoar's shape: it rebuilds it with the rules of the Second Life viewer's code (grid size from the map's proportions, image read from bottom to top, sphere, torus and cylinder seams, *invert* and *mirror* flags, texture coordinates, triangle winding), then applies the face's texture transform, offset taken in the right direction. convoar has neither the same grid for a non-square map (512 × 8: 6 × 257 vertices instead of 5 × 257; palm tufts cut into slices) nor the same lines (a one-row shift: palm crowns cut). Normals are recomputed (sum of the faces, seams averaged), close to the viewer's without being identical. The rebuilt shape must fit in the same box as convoar's or, since 1.16.3, go through the same points except for a few vertices (convoar sometimes reads damaged pixels of the map and covers a fence with spikes); otherwise convoar's is kept. Missing or unreadable map: convoar's shape, v coordinate flipped as before. A `[sculpts]` line says so. A GLB that only carries the old marker `sculptV` (conversions from 1.15.15 to 1.15.76) must be converted again from the OAR: `CONVERT_OARS.md` § 9. **Tuft plants (1.15.193, 1.15.198).** On a tuft sculpt (a grid with some rows collapsed to a point: flowers, tall grass), a single-subject texture with transparent margins (`wild flowers pink`, `field multi-color flowers`) appears cut at the card edge, the missing piece reappearing on the other side: the first row of each plant lands at an arbitrary phase of the texture. The script moves it onto the nearest integer, only when the texture is not rotated, each plant covers a whole number of periods, and the texture has transparent margins (measured with Pillow); grass, bark, textures without margins, a missing Pillow: nothing changes. `repeat 0` meshes are examined too (1.15.198), but their visible effect is not demonstrated. To turn it off: `--no-plant-snap` (with `oars2site.py`: `--oar2glb-arg=--no-plant-snap`); to update an already converted region while keeping its `config.json`: `oars2site.py --force --html-arg=--update`.
- **Lights (1.15.81).** The prims that give light (point light, projector) do not go into the GLB: the script writes them to `NOM.lights.json`, next to the GLB, only if the OAR has some (format: `REFERENCE_JSON.md` § 11.13). The page turns them on (1.15.85, § 5.26). Since 1.15.88, each light also says which faces of its prim are fullbright or glow (`faces` key): those are the ones that glow in the page. Since 1.15.100, the file also lists the fullbright objects **without a light** (`bright` key; a face that only has glow does not count, since OpenSim lights it like the rest): the page draws them unlit, and the file is written even for an OAR with no light that has some. **`--lights-only`** (1.15.90) reads only the lights again, in a few seconds and without convoar, and rewrites `NOM.lights.json` next to the OAR (or into the `--output` file); the GLB is not touched. Since 1.15.271, a lamp that a script drives by the sun is marked `night` in this file, and written even if it was off when the OAR was made (§ 5.26). This is how `regions_a_refaire.py --lumieres` updates a whole tree (`CONVERT_OARS.md` § 9).
- **Frame animations (1.15.221 to 1.15.228).** In OpenSim, a script (`llSetTextureAnim`) shows one cell at a time of a sheet (torch flames, campfires, candles); convoar writes the whole sheet, a grid of small flames. By default, the script gives the animated faces **one single cell**, cut at its original size from the OAR's sheet (the fullest one), and puts their UVs back to 0..1: a fixed image, readable by any GLB reader. With **`--anim-play`** (1.15.223), it keeps the sheet and describes the animation in the material (`extras.texAnim`): the page plays it like OpenSim ("Animated textures (flames, water…)" box, § 7.45), and another GLB reader sees the whole sheet. `--no-anim-frame` leaves convoar's sheet. With `oars2site.py`: `--oar2glb-arg=--anim-play`. A conversion of the OAR is needed (`CONVERT_OARS.md` § 11).
- **Ambient sounds (1.15.231).** The objects' looping sounds, the scripted sound boxes and the ambient players, on a timer or chaining their sounds with pauses (1.17.40), become ambient music zones (`X.sounds.json` and `X.sounds/` folder next to the GLB); `oars2site.py` adds them to `NOM.zones.json` without touching the existing zones and copies the files into `NOM/sons/` (`CONVERT_OARS.md` § 3, and § 5.20 for the zone keys). Regions already converted: `oars2site.py ... --sounds-only`. `--no-sounds` turns it off.
- **Continuous rotations (1.15.238).** A part that spins non-stop in OpenSim (`llTargetOmega`: wheel, wind turbine, sign, fan) keeps its angular velocity in the OAR (`AngularVelocity`), already computed by the script: this is the value the viewer receives. The script puts it on the part's node (`extras.spin`, in rad/s, axis in the frame of the parent node) and the page spins the object like the viewer: around its origin, its linked parts with it; a linked part spins on itself. Left out: physical parts and parts that were moving when the region was saved (their velocity is only a snapshot), and speeds too low for the viewer. The scripts' step-by-step rotations (`llSetRot`, `llLookAt`…) are not converted. In the page, an object only spins when it is in view and less than 150 m away, never when the visitor asked for fewer animations; it does not enter the merging of elements, and the walk bumps into it in the position it had when loaded. A `[rotations]` line of the log gives the counts. To turn it off: `--no-spin` (with `oars2site.py`: `--oar2glb-arg=--no-spin`). A region already converted must be converted again to get it.
- **Particles (1.15.240).** The prims' particle systems (smoke, flames, water jets, rain, bubbles) are read in the OAR and decoded the way the Second Life viewer does it; the script writes them to `NOM.particles.json`, next to the GLB, with their textures as PNG in the `NOM.particles/` folder (format: `REFERENCE_JSON.md` § 11.14). A texture missing from the OAR or unreadable leaves the default texture. `oars2site.py` copies them into the region's folder. **The page displays them since 1.15.243**: camera-facing quads, unlit, one batch per texture and blend mode (additive for "emissive" particles), with the file's patterns, accelerations, colour and size interpolation and lifetimes. Limits: no wind, ribbons, beams or glow; alpha varies linearly; at most 2000 particles in all and 400 per source; a source only emits within 140 m (thinned beyond 60 m) and in the camera's view, or within 30 m (1.15.244: a nearby source out of view no longer looks off when you turn around); bursts of at most 256 particles; the default texture is a soft disc generated by the page. **`--particles-only`** reads them again without convoar, in a few seconds, and rewrites the file and the folder next to the OAR (can be combined with `--lights-only`); **`--no-particles`** does not write them. A "particles" line of the log gives the counts.
- **Phantom parts (1.15.241).** A part whose OAR flags contain `Phantom` does not collide in OpenSim: it can be walked through. The script puts `extras.phantom` on the node of each part of the object (`true` for a phantom part, `false` for the other parts of the same object); the page leaves them out of the collision grid and of the merging of elements: they can be walked through and are always seen. A solid part linked to a phantom root stays solid. Only the part's own flags count (not those of its inventory). The OAR must be converted again.
- **Physics "none" (1.16.34).** A linked part set this way in the OAR (`PhysicsShapeType` at 1; never the root) does not collide in OpenSim: it is written like a phantom part. This is often the case of the water, the trees and the details of a large scenery.
- **Flexible prims (1.15.259, 1.15.261).** A flexible prim of OpenSim ("flexi": hair, leaves, flowers, flags) never collides in OpenSim: it can be walked through in the page, even without the `Phantom` flag. The script writes its settings in `extras.flexi` of its node, inside the GLB (no file beside it): `s` softness (0 to 3), `t` tension, `d` friction, `g` gravity, `w` wind, `f` own force; these are the viewer's default values when the OAR does not give them. The page (1.15.261) bends these prims with the viewer's calculation: they hang, or rise if gravity is negative, and those with wind sway. OpenSim gives the region's wind; the page makes one up, gentle and changing. A prim without wind takes its curve once, then costs nothing more. Only within 60 m of the visitor, 250 moving prims at most (the nearest). Exporting an object writes the straight prim. "Flexible prims" box in Settings, "OpenSim scripts and objects" section.
- **Floating texts (1.15.263).** The text a script put above an object (`llSetText`) is saved in the OAR with its color. The script writes it in `extras.texts` of the node, inside the GLB; the page shows it like the viewer: above the prim, of fixed size on screen, full up to 8 m, gone at 12 m, hidden by the scenery; 60 at most, the nearest. Texts carried by an invisible prim are kept (on another part of the object, or in the header of the GLB and `X.tiles.json` when the whole object is invisible). A fully transparent text is left out. It is the text of the moment the OAR was made: it no longer changes. "Floating texts" box in Settings, "OpenSim scripts and objects" section.
- **Programmed movements (1.15.269, 1.15.270).** An object that a script makes travel or sway with `llSetKeyframedMotion` (oil pump, drone, shuttle, ride) keeps its path in the OAR. The script writes it in `extras.kfm` of the node, inside the GLB (`REFERENCE_JSON.md` § 11.16), and the page replays it like OpenSim: straight line and rotation from one step to the next, in a loop or back and forth. The path is set on the clock: all visitors see the object at about the same place. It is played within 300 m and in view. An object that sways on the spot is solid, and the solid follows the movement; an object that travels more than 50 cm can be walked through, unless **Make solid** (§ 7.72). Taken or driven, the object first goes back to its starting place, then resumes its movement where it is put down. Left still: an object stopped in the OAR, a one-way trip, a loop that does not come back to its start. Limit: in a tiled region, a travelling object disappears when its starting tile is unloaded. A "movements" line of the log gives the counts. "Programmed movements" box in Settings. The OAR must be converted.
- **Doors and drawers (1.15.272, 1.15.273).** The script **plays dry** the opening scripts of the OAR and writes the resulting movement (hinged, sliding, double door, drawer) to `NOM.doors.json`, next to the GLB (format: `REFERENCE_JSON.md` § 11.15); no script model is assumed. The page opens these doors on a click, on contact, on approach or through an invisible zone, and closes them by itself if the script says so (§ 5.28). **`--doors-only`** redoes this file without convoar or GLB; `oars2site.py --doors-only` does it for a whole site (`CONVERT_OARS.md` § 11); `--no-doors` does without. Left still: doors that open by a change of size, shape or transparency, and scripts with an access list or a menu. A "doors" line of the log gives the counts and names the objects whose script was too long to play; progress is shown every 5 seconds.
- **Seats (1.16.10).** The seats set by `llSitTarget` are written on the nodes (`extras.sits`), those of the invisible pose balls on another part of the same object. The page seats the avatar there (§ 7.70).
- **Continuous texture animations (1.15.241).** A texture scroll, rotation or zoom (`llSetTextureAnim` with `SMOOTH`, `ROTATE` or `SCALE`: falling petals, water, clouds, a slow sway) is played with `--anim-play`, like the frame animations: the script copies the material of each animated face and writes `extras.texAnim` into it (flags, sizes, start, length, rate of the OAR's `TextureAnimation`), and the page replays the viewer's formula (`llviewertextureanim.cpp`). The "Animated textures" box (§ 7.45) controls them. The GLB's UVs keep the face's texture transform: the animation's offset is added to it (the viewer replaces it; no difference for a face with no offset of its own, the log gives the count). Texture rotations follow the direction derived from the viewer's code, not compared with a screenshot. The OAR must be converted again.
- **Characters not allowed in XML (1.15.94).** OpenSim sometimes writes control characters into an object, as `&#x1;` or as a raw byte, often in a script text or a description. The XML reader of Python then refused the whole object, reported as "unreadable": its lights were missing, and the fixes of the conversion (sculpts, PBR) were not applied to it. These characters are now removed before reading; the log gives the number of objects cleaned. The GLB itself is made by convoar, which reads the OAR with the code of OpenSim.

### 3.5 Reading the log (`oar2glb.log`, next to the script)

| Line                                                                      | Meaning                                                                                             |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `[rigged] 'Name' rebuilt from the OAR: N face(s), M vertices...`          | a piece of an animal was rebuilt; the "convoar" figures next to it show what convoar had written    |
| `[rigged] 'Name': 5 piece(s)... feet at 27.11 m (bottom of the root box)` | animal placed; size L x W x H and altitude of the feet                                              |
| `[rigged] ... GLB node not found`                                         | the piece was not found in the GLB; run `--diag`                                                    |
| `[rigged] ... obtained size ... implausible`                              | safeguard: the animal is left as convoar produced it                                                |
| `[invisible] node N 'Name' removed: ...`                                  | prim removed, with the reason                                                                       |
| `[fix] N rigged mesh(es) rescaled, M invisible prim(s) removed`           | summary                                                                                             |
| `[check] 'Name' feet at ...: inside the box of N object(s)`               | objects whose bounding box contains the centre of the animal (a clue if an animal is inside a rock) |
| `[GLB] N texture(s) missing out of M`                                     | missing images, replaced by grey                                                                    |
| `[terrain] ...`                                                           | decision (coverage of convoar's terrain) then summary of the patches added                          |
| `[sculpts] N sculpted mesh(es): v coordinate flipped in the frame of their texture ...` | sculpted prims turned the right way up (§ 3.4)                                        |
| `[sculpts] mesh N left as is: ...`                                        | sculpted mesh not touched, with the reason                                                          |
| `[lights] N light(s), M of them projector(s), written to NOM.lights.json ...` | the OAR's lights written next to the GLB (§ 3.4)                                                |
| `[lights] N lamp(s) driven by the sun ...` | lamps the page only lights at night (1.15.271, § 5.26) |
| `[movements] N object(s) with a programmed movement ...` | movements written in the GLB (1.15.269, § 3.4); the rest of the line counts those left still |
| `[doors] N door(s), written to NOM.doors.json ...` | doors and drawers (1.15.272, § 3.4); the rest counts the scripts with no simple movement and the unreadable scripts |
| `[doors] N door(s) with a noise ...` | noise of the doors (1.16.6, § 5.28); the rest counts the sounds read in the OAR and the doors whose sound is missing from it |
| `[doors] N door(s) out of M also written in the GLB` | 1.16.8, § 5.28; the others have no node with their name at their place, the page looks for them with `NOM.doors.json` |
| `[seats] N seat(s) written in the GLB ...` | seats (1.16.10, § 3.4); the rest counts those of invisible parts and those left out (object entirely invisible) |
| [doors] N object(s) with a script that runs too long... | scripts stopped at the computing limit; the other doors are done (1.15.273) |
| `[OAR] N object(s): characters not allowed in XML (such as &#x1;) removed before reading` | objects read after these characters were removed (1.15.94, § 3.4)                 |
| `[OK] ...glb (taille, meshes, textures)`                                  | normal end                                                                                          |

### 3.6 Diagnostic: `--diag`

Run it after a conversion made with `--keep`. The log is `oar2glb.diag.log`. Each part of the OAR gives one line: name, UUID, root or child, rigged yes/no, prim scale, `bind_shape_matrix` scale, transparent yes/no, animesh root box yes/no, and the GLB node found with the method (prim UUID, mesh UUID, name + position). Animals and invisible prims also show the summary of the `TextureEntry`, the full matrix, the position domain and the GLB material. A "node not found" line on an animal or a transparent prim means that the fix will not apply to it.

Since 1.15.75, `--diag` ends with the list of the prims that give light: a title (number of lights, how many are projectors), then one line per light (name, UUID, OpenSim X, Y, Z position, color `#rrggbb`, intensity, radius, falloff; an invisible prim is flagged, as it is removed from the GLB) and, for a projector, one more line (angle, focus, ambiance, texture, prim -Z axis; the real beam direction is still to be checked on a real OAR). This list needs neither `--keep` nor a GLB; it changes nothing.

### 3.7 Extract objects from a region: `extraire_batiments.py`

`tools/extraire_batiments.py` (built into `dist/`) outputs from an OpenSim region, starting from the OAR and the GLB made by `oar2glb.py`, **one GLB per object group**, recentred. Its name comes from the buildings of a big OAR of houses it was written for, but **it is an object extraction**: a group can be a building, a piece of furniture, a tree, a vehicle; "building" reads "object" in its messages and files. It changes neither the OAR nor the GLB: it only writes the output folder (`batiments` by default) and its cache.

| To | Command |
| --- | --- |
| See the groups of the OAR | `python extraire_batiments.py OAR GLB --list [--filter REGEX] [--min-parts N] [--box REGEX]` |
| See, for each delivery box, the neighbouring group | `python extraire_batiments.py OAR GLB --list --box RAKis --neighbor` |
| Extract groups by number | `python extraire_batiments.py OAR GLB --group 12 --group 15,18,100-150 -o DOSSIER` |
| Extract by name | `python extraire_batiments.py OAR GLB --name "Jewel Box House"` |
| Add a 5 m test floor around | `python extraire_batiments.py OAR GLB --group 12 --ground 5` |
| One file for several groups | `python extraire_batiments.py OAR GLB --group 12 --group 15 --merge "Maison et garage"` |
| Say how many groups would be extracted | `python extraire_batiments.py OAR GLB --all --min-parts 5 --box RAKis --exclude Rail --dry-run` |

- **Group number**: its rank in the OAR; it does not change while the OAR is the same. Each chosen group gives `NNNN_nom.glb` and `NNNN_nom.json`; with `--merge`, all the chosen groups give a single file named after the argument.
- **Recentring**: the middle of the object in x and z is at 0 and the ground at y = 0 (height of the OAR terrain under that middle, otherwise the lowest point). The `.json` next to it keeps the original OpenSim coordinates (x, y of the middle, ground altitude), the size and the groups.
- **Test floor** (`--ground MARGIN`): a flat slab of plain colour, 0.3 m thick, whose top is at -2 cm, sticking out of the object by `MARGIN` metres; you can walk on it. The node is named "sol d'essai" (`extras.essai`), so it can be removed afterwards.
- **Delivery boxes**: a 1.2 m cube whose name matches `--box`. `--all` skips them; `--neighbor` looks for the neighbouring group of each box, first by the building name (the box's name without its suffix, within `--name-radius` metres), otherwise by position alone (`--radius` metres, groups of at least `--neighbor-parts` parts); the three default distances (80, 25 and 5) are estimates to be calibrated; display only.
- **`--all`** refuses to take single-part groups (rails, signs...) without `--min-parts N` or `--yes`.
- **Cache**: the first time, reading the OAR and measuring the GLB are slow; the result is kept in the `extraire_batiments.cache` folder, created **in the folder where the command is run** (never next to the script, so nothing is written in `dist/`), and read again while the OAR, the GLB, `glb2tiles.py` and `oar2glb.py` have not changed (path, size, date). You can move this folder along with your command. `--no-cache` ignores it, `--clear-cache` deletes it. The cache files are pickles: do not take them from another source.
- **The two other tools**: `glb2tiles.py` and `oar2glb.py` are looked up in the folder given by `--tools`, otherwise by the `WEB3D_TOOLS` variable, otherwise next to the script.
- **Options and language**: all the options are in `docs/REFERENCE_OPTIONS.md`; `--lang` and `WEB3D_LANG`: § 7.50; the old French names are still accepted: `REFERENCE_JSON.md` § 11.11.
- **Tried**: automatic tests on an OAR and a GLB made by `tests/extraire_batiments.py`; by Klaatou, on a real region, on Windows (08/11/2026).

### 3.8 Extract objects from an IAR (inventory): `iar2oar.py`

`tools/iar2oar.py` (built into `dist/`) turns an OpenSim inventory archive (IAR) into a **minimal OAR**, which the rest handles as a region (`oar2glb.py`, then `extraire_batiments.py`). It never changes the IAR and imports nothing from `oar2glb.py` or `glb2tiles.py`.

| To | Command |
| --- | --- |
| See what the IAR contains (writes nothing) | `python iar2oar.py MON.iar --list [--filter REGEX] [--no-nested]` |
| Make the OAR | `python iar2oar.py MON.iar -o inventaire.oar [--filter REGEX] [--no-nested] [--margin 4]` |
| Then make the GLB | `python oar2glb.py inventaire.oar` |
| Then list and extract | `python extraire_batiments.py inventaire.oar inventaire.glb --list` |

- Each inventory object (`object.xml` asset) becomes one or more groups of the OAR; the group carries the name of the inventory item (the root of the object is renamed), so that `--name` and `--filter` work.
- A "coalesced" object (`CoalescedObject`) is split into its groups, which keep their relative layout.
- Objects held in the contents of another one (boxes, `TaskInventory`) are added too, up to 3 levels, once each; their name is "parent / name"; `--no-nested` ignores them.
- The original positions overlap: each group (or coalesced object) gets a cell on a grid, separated from its neighbours by `--margin` metres (4 by default), without terrain (the ground of an extract is then its lowest point). The region size grows in steps of 256 m if needed. **Estimate**: the extent of a group for its cell is computed from the positions and scales of the parts, without rotations.
- The null byte that ends the XML files of the IAR is removed; only the assets useful for 3D are copied (meshes, textures, materials).
- **Not supported**: attachments and clothing (no avatar). **Tried**: automatic tests on an IAR made by `tests/iar2oar.py`; by Klaatou, on a real IAR of 34 items (OAR produced, GLB made with convoar, opened in Blender, 06/11/2026), then with the version that entered the repository (08/11/2026). The convoar texture errors on an IAR can come from the IAR itself (missing or empty assets): the faces concerned are grey.
- Options, language, old names: as in § 3.7.

### 3.9 Graphical launcher: `web3d_gui.py`

`tools/web3d_gui.py` (built into `dist/`) opens the tools in a window, without typing a command: you choose the tool in a list, fill in the options, and it runs the tool and shows its output. It reads the options from the tool itself (nothing can be missing, no tool is modified). It needs `tkinter` (shipped with Python on Windows; on Linux, the `python3-tk` package).

| To | Command |
| --- | --- |
| Open the window | `python web3d_gui.py` |
| Open it on one tool | `python web3d_gui.py --tool oar2glb` |
| See what the shortcuts would be, writing nothing | `python web3d_gui.py --shortcuts --dry-run` |
| Create the shortcuts | `python web3d_gui.py --shortcuts` |
| Remove them | `python web3d_gui.py --remove-shortcuts` |

- **The tools**: `glb2html`, `glb2tiles`, `oar2glb`, `extraire_batiments`, `iar2oar`, `diag_carte`, `glb-stats`, `oars2site`, `renommer_region`, `ou_est`, `verif_radios`, `config_regions` (`--tool NAME`). Under the tool choice, a "Function:" line says in one sentence what the chosen tool does (1.10.4). The presence server is not in it: it keeps running, it is not a one-off command.
- **The window**: at the top, the tool list and a search box, then the "Examples" list; in the middle, one line per option (check box, list of choices, number, path with the File... and Folder... buttons, "option alone" for an optional value, a multi-line box for a repeatable option such as `--group` or `--exclude`, yes/no for the `--x` and `--no-x` pairs); at the bottom, the help of the option under the pointer, the resulting command, the Run (Ctrl+Enter), Stop, Copy the command and Clear all buttons, then the tool's output.
- **The examples**: the "Examples" list offers 2 to 6 basic uses of the tool shown (for `extraire_batiments`: list the groups, extract one by its number or by its name, merge several, simulate extracting everything). Choosing an example **clears the fields, then fills them**: the equivalent command updates and the help says to replace the example names (`Atoll.glb`, `ADRESSE`, `MA_CLE`...) with your own. Nothing runs by itself; you can edit the fields before clicking Run. The list is inactive while a tool runs and goes back to its prompt when you change tool. The examples are written in the `EXEMPLES` table of `web3d_gui.py` (titles in `src/i18n`, keys `py.gui.ex.*`); an example that does not match the options of the installed tool (an older version) shows a message instead of filling the fields.
- **Fields to fix**: an unreadable number or a choice outside the list is marked with a "!" (never by colour alone), and Run refuses and says which one.
- **Default values**: shown at the right of the line. When the option's help describes the default without a figure (`--spectate`: on as soon as a `--presence-url` is given; `-o`: "<name> - Offline.html" next to the `.glb`), the line says "default: see the help".
- **Shortcuts** (Windows): `--shortcuts` creates eight `.lnk` files on the desktop: "Web_3d - launcher" and one per tool (seven tools since 1.10.3). They start `pythonw.exe` (no black console window) and carry the project icon (`favicon.ico`, next to the script). Running `--shortcuts` again replaces the existing shortcuts; `--shortcuts-folder FOLDER` picks another folder; `--dry-run` says what would be done. If Python is moved or reinstalled, run `--shortcuts` again.

![The eight shortcuts on the Windows desktop](../images/raccourcis.png)

- **The window icon** (1.10.3): on Windows the window takes the project icon (`favicon.ico`, next to the script, the one the shortcuts use). Elsewhere Tk does not read ICO: Pillow reads it and sets the icon, and without Pillow the default icon stays. A missing icon never stops the launcher.

- **Language and version**: `--lang` and `WEB3D_LANG` (§ 7.50), `--version`.
- **Tried**: automatic tests on Linux with a virtual display (`tests/gui.py`: the options of every tool, one by one, accepted by the tool's real parser; every example of every tool accepted by that parser and reloaded identically by the window); by Klaatou on Windows: the window, the tool list and the shortcuts with the project icon (08/11/2026), the examples list (10/11/2026). **Python 3.10 to 3.14**: the tools open (`--help`) under these versions (`tests/python_recent.py`, tried in the sandbox); `glb2html.py` did not open under Python 3.14 before 1.10.4 (`BooleanOptionalAction` refuses `metavar` there); tried by Klaatou under 3.14 and 3.12 (12/11/2026). Tried by Klaatou on Windows (screenshot of 13/11/2026): the window icon (title bar), `glb-stats` in the list, the "Function" line and the eight shortcuts. **Not tried**: macOS, Linux with a real display, the file pickers.

### 3.10 OpenSim 0.9.3 PBR materials (1.9.12 to 1.9.14)

convoar (May 2022) does not read PBR materials. `oar2glb.py` reads them itself from the OAR and, once convoar has run, gives each face concerned its real glTF material: base colour, metallic and roughness, normal, occlusion, emissive, factors, alpha mode, double sided, and the object's own overrides. It is automatic when the OAR contains PBR; `--no-pbr` prevents it.

**What is read from the OAR** (from OpenSim's code, then checked on a real OAR):

| Where | What it is |
| ----- | ---------- |
| extra parameter `0x80` (`<ExtraParams>`) of the prim | one PBR material (UUID) per face |
| `assets/UUID_prmat.dat` | the material: a binary LLSD header around a glTF 2.0 text (colour, metallic/roughness, normal, occlusion, emissive) |
| `<MatOvrd>` | per-face overrides: `bc` base colour, `mf` metallic, `rf` roughness, `ec` emissive, `am` alpha mode, `ac` alpha cutoff, `ds` double sided, `tex` replacement textures, `ti` texture transforms (written as `KHR_texture_transform`) |
| material `968cbad0-4dad-d64e-71b5-72bf13ad051a` | OpenSim's default material, never written in an OAR: taken as a blank material (white, metallic 1, roughness 1, like glTF and the Second Life viewer), to which the overrides apply |

**Rules**

- glTF primitive *j* gets the material of face *j* (convoar writes one primitive per face that has geometry, in face order).
- A whole sphere has only **one** face in OpenSim. The small cap that convoar makes a second primitive gets the material of face 0 (otherwise it showed a disc of another texture). Hollow or cut spheres, and the other shapes, do not get this rule.
- A mesh shared by prims with different materials is copied.
- In a `tex` override, a null UUID means "no override" and `ffffffff-ffff-ffff-ffff-ffffffffffff` means "remove the texture" (from the Second Life viewer's code).

**Textures.** The PBR textures (JPEG 2000 in the OAR) are read in a **second pass over the OAR**, decoded with **Pillow** (`pip install pillow`), reduced to `--pbr-size` pixels a side (512 by default; 0 keeps the original size), then stored in the GLB as JPEG (PNG if transparent). Without Pillow, the materials are applied without their textures, with a message. A region that shows about a thousand PBR materials gives a heavy GLB: `--pbr-size 256` lightens it, and also the graphics memory.

**In the log**: `[PBR] N prim(s) with a PBR material, M material(s), K texture(s), B bytes added`, then, if needed, warnings: PBR prims without a node in the GLB, materials cited but missing from the OAR, textures missing or unreadable.

**Tried**: the 1.45 GB OAR of the BloodMoon Pack grid's sandbox (794 objects, 7,240 textures; thanks to its owner, Vlad: see the README credits), converted on Windows with `--pbr-size 256` in about 2 min 12 s (11/11/2026): 359 PBR prims, 291 materials, 1,007 textures, a 73.7 MB GLB; seen in Blender, in `glb-viewer.html` and in the page: normals, metal and reflections visible, spheres grey where OpenSim shows them grey. Klaatou saw the memory rise to 61 GB during the conversion, without it falling back afterwards: the origin is not established (no per-process reading). **Not tried**: tiles mode with this GLB; hollow or cut spheres; shapes other than spheres, cubes and cylinders; an OAR of this size on Linux; a side-by-side comparison with an OpenSim viewer (only screenshots looked at by eye).

### 3.11 On Linux: convoar with Mono (1.9.11)

On Linux, `oar2glb.py` runs `convoar.exe` with `mono` (absolute path, `LC_ALL=C` for numbers as `0.5`, and `LD_LIBRARY_PATH` starting with the folder of `convoar.exe` for the supplied openjpeg library). The `dist/convoar/` folder is the Windows one and is used as it is. A program without `.exe` (a script, `convoar` from the PATH) is run as before.

Packages to install (Debian 13, Ubuntu), as `root`:

```bash
apt-get install mono-runtime libgdiplus libmono-system-drawing4.0-cil libmono-system-servicemodel4.0a-cil libmono-system-runtime-serialization4.0-cil
```

Without `mono`, `oar2glb.py` stops with this message and this list. Then: `python3 oar2glb.py ~/NOM.oar --nopause`. For the PBR textures: `pip install pillow`.

**Why not the .NET 8 port of convoar.** Tried (`net8-pbr` forks, 11/11/2026), it starts on Linux but stops at the first `System.Drawing.Bitmap` (`PlatformNotSupportedException`: .NET 8 only accepts `System.Drawing.Common` on Windows). Mono, with the original `convoar.exe`, works.

**Tried**: Debian 13 (Mono 6.12) with a small 4-object OAR: the GLB geometry is identical, byte for byte, to a conversion on Windows (only `libgdiplus`'s JPEG encoder changes the textures slightly); Ubuntu 24 (Mono 6.8) with extracts of the BloodMoon Pack sandbox, PBR included. **Your feedback is welcome** (other distributions, large regions, macOS) to validate this route completely. Known point: on a 20-object extract, convoar under Mono did not write its `.buf` file (`BAssetStorage.cs:138`, `WriteAsync` without `await` in the original code); not fixed.

### 3.12 Lightening the textures and reading their sizes (1.10.20 to 1.10.23)

Why: the page downloads the GLB, so its textures. Reducing them makes the GLB lighter and the saved textures less useful (without preventing their copy: everything the page displays can be downloaded, see `THREAT_MODEL.md` § 5); the geometry is not touched and the region looks softer up close. Two independent settings, which can be combined:

- **`--tex-size N`** changes the number of pixels: N is 0 (nothing) or from 16 to 8192 (for example 1024, 512, 256); a texture whose longest side exceeds N is scaled down to N, as JPEG, or as PNG if it is transparent.
- **`--tex-quality Q`** compresses as JPEG of quality Q (from 1, heavily degraded, to 95, close to the original) without changing the pixels; alone, it recompresses the opaque textures (the original is kept if the result is not lighter); with `--tex-size`, it also sets the quality of the reduced textures (85 if absent). A transparent texture is never recompressed: only `--tex-size` lightens it.
- The images of PBR materials are not concerned (`--pbr-size`, § 3.10).
- **Size table**: at the end of each conversion, `oar2glb.py` prints the number and weight of the ordinary textures by longest-side range (up to 256, 257 to 512, 513 to 1024, 1025 to 2048, beyond), before any reduction. `glb-stats.py NOM.glb` gives the same table for a GLB that already exists, with the PBR images apart. It is used to choose N: look at where the weight is.
- **`--tex-only GLB`** applies `--tex-size` and/or `--tex-quality` to a GLB that already exists, without doing the conversion again: it writes `NOM-tex1024.glb`, `NOM-q60.glb` or `NOM-tex1024-q60.glb` beside it (or the file of `--output`); the original is never modified, the GLB is not loaded whole, and nothing is written if nothing changes. It prints the weight before and after and the time it took.

**Tried**: with a fake convoar and hand-made GLBs (`tests/tex_size.py`, `tests/tex_tableau.py`, `tests/tex_seul.py`); the result of `--tex-only` is identical, byte for byte, to that of the same options given to the conversion. **Not tried**: a real OAR with the real convoar, Windows, time and memory on a GLB of several hundred MB, how the reduced textures look in the page.

### 3.13 The OAR's water level places the sea of the pages (1.10.26)

Why: before, a page's sea had no link with the region (a constant, in a frame that the viewer shifts depending on the model). It now comes from the OAR.

- `oar2glb.py` reads the `WaterHeight` of the OAR's `settings/` files (20 m, OpenSim's water, if there is none) and writes it into the GLB (`asset.extras.waterHeight` and `waterSource`, `oar` or `default`). It prints it: `[water] region water level: N m (read in ...)`; without `WaterHeight`, it warns. `glb2tiles.py` carries it into the tiles index (`waterHeight`, `REFERENCE_JSON.md` § 11.7).
- `glb2html.py` makes it the config key `seaM`: the sea, in metres of the region's frame, like the Settings slider (§ 9.19). The viewer places the sea at `seaM` plus the model's shift: this is what avoids a sea that is too high or too low.
- Priorities: `--water-from OAR` (reads the level of an OAR), then `--sea-m M`, then the water level of the GLB (or of the tiles index), unless `--sea-y` is given: `--sea-y` keeps its old meaning (the page's frame) and there is no `seaM`.
- Fixing an already converted region, without converting it again: `python glb2html.py --update -o "region.html" --shared-shell --water-from "NOM.oar"` writes `seaM`, which wins over the old `seaY`; `--update --sea-m 9` writes it by hand (9 = the slider value that looks right); `--update --sea-y 12` removes `seaM`. An OAR without `WaterHeight` is refused.
- The Settings slider starts from `seaM`; the visitor's choice (kept in his browser) replaces it; "Original values" goes back to it. Pages without `seaM`, that is all the old ones, do not change.

**Tried** (Chromium under Linux, `tests/mer_auto.py`): level written with and without `WaterHeight`, sea at `seaM` plus shift, slider, `--update` in all its forms, tiles mode. **Not tried**: a real shop region, Windows and Edge; when the OAR has no `WaterHeight`, the sea stays at 20 m (no estimate from the terrain); `glb-viewer.html` does not use the automatic level yet, its "sea" row stays `seaY`.

## 4. Measuring and cutting up a big region

For a huge region: measure with `glb-stats.py` (through `--analyse` of `glb2tiles.py`), cut with `glb2tiles.py`, compress the tiles. To load the result in the page: chapter 8.

### 4.1 Split a huge GLB into tiles (`tools/glb2tiles.py`, v28; `--exclude` and pause in v29; invalid images and overview in v31)

`glb2tiles.py` splits a GLB that is too heavy into **standalone tiles**: each one is a valid GLB (can be opened alone in `glb-viewer.html`), with its own nodes, meshes, materials and images, at the original coordinates (no recentring). This tool **writes the tiles, their list and (v31) a light overview of the whole region**; it is the shell that loads them around the avatar (v30, see § 8). Standard Python only. The input GLB is never loaded in full: the JSON header is read, then the indices, positions and images in pieces.

`glb-stats.py` must stay **next to** `glb2tiles.py` (shared measuring functions); `python build.py` puts both in `dist/`.

#### 4.1.1 The commands (PowerShell, a single line)

| To                                                         | Command                                                                                                                                            |
| ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| See the version                                            | `python glb2tiles.py --version`                                                                                                                    |
| Measure and get a recommendation, without writing anything | `python glb2tiles.py "P:\...\Region.glb" --analyse`                                                                                                |
| Split (recommendation "split")                             | `python glb2tiles.py "P:\...\Region.glb"`                                                                                                          |
| Split even if the recommendation is "no split"             | `python glb2tiles.py "P:\...\Region.glb" --force`                                                                                                  |
| Write somewhere other than next to the GLB                 | `python glb2tiles.py "P:\...\Region.glb" --output "P:\...\tuiles"`                                                                                 |
| Split without the overview                                 | `python glb2tiles.py "P:\...\Region.glb" --no-overview`                                                                                            |
| Redo **only** the overview (tiles untouched)               | `python glb2tiles.py "P:\...\Region.glb" --overview-only` with **the same split options** (`--output`, `--budget`, `--exclude`…) as the first time |
| Leave out a supplier's "delivery boxes"                    | `python glb2tiles.py "P:\...\Region.glb" --analyse --exclude "Freebies 20"` then the same command without `--analyse`                              |

Start with `--analyse`: it gives the measurements of `glb-stats.py`, the 10 heaviest meshes (compacted bytes, extent in metres), the 10 instances furthest from the median centre (outliers), the number of tiles expected with the chosen parameters, the expected duplication factor, the number of root objects kept whole or spread, and a recommendation sentence: "no split needed" or "split: budget N MB, T tiles, duplication F". A light GLB answers "no split needed" and nothing is written (even without `--analyse`, except with `--force`).

#### 4.1.2 The parameters

| Option                                 | Default         | Meaning                                                                                                                                                                                     |
| -------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--budget`                             | 32              | MB per tile (standalone weight: distinct compacted primitives + distinct images)                                                                                                            |
| `--budget-triangles`                   | 1500000         | triangles per tile (the weight in MB is not enough: a block can have 5 M triangles for 70 MB)                                                                                               |
| `--min`                                | 16              | minimum side of a cell, in m: no further subdivision below it                                                                                                                               |
| `--whole-weight`                       | 16              | MB: a root object lighter than this can stay whole                                                                                                                                          |
| `--whole-extent`                       | 256             | m: …and smaller than this (both conditions together; the extent alone does not decide)                                                                                                      |
| `--threshold`, `--threshold-triangles` | 150 (350 with `--compress`), 20000000    | under these two values: "no split needed"                                                                                                                                                   |
| `--outlier`                            | 1000            | m: an instance further than this from the median centre, or larger, is reported                                                                                                             |
| `--block`                              | 256             | side of the blocks of the `glb-stats` part of `--analyse`                                                                                                                                   |
| `--output`                             | next to the GLB | output folder                                                                                                                                                                               |
| `--force`                              |                 | split even under the thresholds                                                                                                                                                             |
| `--exclude REGEX`                      |                 | removes from the split the root objects whose name matches (case-insensitive, repeatable; see below)                                                                                        |
| `--exclude-max-triangles`              | 24              | at most this many triangles in the root object, all meshes included, to be excluded                                                                                                         |
| `--exclude-max-meshes`                 | 1               | at most this many meshes in the root object to be excluded                                                                                                                                  |
| `--no-refs`                            |                 | do not write `extras.ref` / `extras.box` in the nodes of the tiles (v31 format: zones linked to an object impossible in tiles mode)                                                         |
| `--no-overview`                        |                 | do not write `NOM.overview.glb`                                                                                                                                                               |
| `--overview-only`                      |                 | write only `NOM.overview.glb` and its mention in `NOM.tiles.json`; the recomputed split must find exactly the tiles of `NOM.tiles.json` (otherwise: "does not match" error, use the same options) |
| `--ov-budget`, `--ov-budget-triangles` | 25, 1500000     | MB and triangles of the whole overview                                                                                                                                                      |
| `--ov-threshold`                       | 3               | m: objects whose largest dimension is smaller are omitted (the budget can raise this threshold)                                                                                             |
| `--ov-threshold-max`                   | 24              | m: if the budget forces omitting objects larger than this, the resolution goes down                                                                                                         |
| `--ov-resolution`                      | 10              | cells on the largest dimension of a primitive for vertex clustering (larger = finer and heavier)                                                                                            |
| `--ov-terrain-step`                    | 4               | m: grid step of the terrain in the overview                                                                                                                                                 |
| `--nopause`                            |                 | do not wait for Enter at the end (the pause is also skipped when there is no console: script, scheduled task; and with `--help` or `-h` since 1.10.3)                                                                               |
| `--copyright TEXT`                     |               | rights notice written in every tile and in the overview (glTF `asset.copyright` field); by default the one of the source GLB if it has one (`oar2glb.py --copyright`); with neither, nothing is written |

#### 4.1.3 Excluding objects (`--exclude`, v29)

Some catalogues place next to each building a "delivery box" (textured cube of 12 triangles, a single mesh) whose name ends with the supplier's, for example "City Stores - Box - RAKis Freebies 2019". `--exclude "Freebies"` removes them, **provided that** the root object also has at most `--exclude-max-triangles` triangles (all meshes included) **and** at most `--exclude-max-meshes` meshes. Without these safeguards the supplier's name would also remove real buildings ("Jewel Box House V17 with Stairs - RAKis Freebies 2": 143 meshes, kept). The decision **never depends on the extent**: the bounding box of a small mesh that shares a vertex buffer with others is inflated, up to several tens of metres for a cube of 12 triangles.

- Several `--exclude` add up. An invalid expression gives a clear message (`Invalid regular expression for --exclude`) and nothing is read.
- The nodes removed are the root object and all its descendants; no other object changes. Excluded objects enter neither the tiles nor the weight, triangle and budget calculations (the "no split" recommendation also removes their bytes from the size of the GLB). The original GLB is not modified; the `glb-stats` part of `--analyse` describes the original file.
- `--analyse` and the final report give: the number of excluded objects, the triangles removed, the bytes saved (geometry and images that no kept object uses; **0** when all excluded objects share their primitives or their images with kept objects, for example a common cube: the report then says so, and counts the shared bytes not saved), the number of objects with a matching name but kept by the safeguards, and the 20 most frequent names with their count. `NOM.tiles.json` gets an `excluded` key (patterns, safeguards, `count`, `triangles`, `bytesSaved`, `bytesShared`, `names`) only when `--exclude` is used.

#### 4.1.4 Object references (v32): link a zone to an object in tiles mode

Each node copied into a tile gets in its `extras`: **`ref`**, its stable reference in the original model, and **`box`**, the box (world, 6 numbers in m) of **the whole object**, even when it is spread over several tiles (each piece carries the same box). `NOM.tiles.json` carries `"nodeRefs": 1`.

- **Reference rule** (the one of `nom#index` in single-GLB mode, computed on the whole GLB): the **name** of the node (failing that, the name of its mesh) if it is unique in the whole model; otherwise **`nom#index`**, index = rank of the node among the nodes with this name, in traversal order (pre-order, children in file order). Objects removed by `--exclude` count in the ranks (a reference does not change when something else is excluded). A node without a name has no reference; a reference longer than 200 characters is not written.
- These references are those of the **GLB names**, not those the viewer would see when opening the same whole GLB (the three.js loader renames duplicates): a linked zone written in tiles mode is used in tiles mode.
- **Measured cost** (synthetic GLB of 40,000 nodes): +0.5 s out of 8 s, +3 MB out of 230 MB of tiles.
- Tiles written **before v32** do not have these extras: linked zones are still ignored there. `glb2tiles.py --analyse` (and `--overview-only`) report it when `NOM.tiles.json` already exists without `nodeRefs`; `glb2html.py --tiles` too, if there are linked zones. You must **split again** (without `--overview-only`).

#### 4.1.5 Empty or invalid images (v31)

An embedded image **of 0 bytes**, of **another format** than PNG, JPEG or WebP, or **truncated** makes the loading of the tile fail in the browser ("THREE.GLTFLoader: Couldn't load texture"): measured in Chromium, `createImageBitmap` also fails on a cut PNG, JPEG or WebP, not only on an empty image. On the "Free House Gallery 4X4" region, 778 images out of 19,799 were in this case (all with a `bufferView` of `byteLength` 0).

- When writing, each image of this kind is replaced by **a grey PNG of 4 x 4 pixels** (grey 128, the one of the textures replaced by `oar2glb.py`), **written only once per tile** and shared by all the references of this tile (name `image-remplacee`). Materials, textures and texture coordinates do not change.
- Check without decoding: PNG = chained chunks up to `IEND`; JPEG = end marker `FFD9` last (give or take padding zeros and spaces); WebP = RIFF size contained in the file. Only the header, the end and the chunk headers are read (never the whole image). A file that Chromium would decode despite an unusual ending would be replaced wrongly: the reported number lets you notice it.
- `--analyse` and the final report give "Empty or invalid images replaced…: N distinct, M occurrence(s)" (an occurrence = an image written in a tile). `NOM.tiles.json` gets `"replacedImages": {"distinct": N, "occurrences": M, "grey": 128}` and each tile its own number.

#### 4.1.6 Overview (`NOM.overview.glb`, v31)

Purpose: in the global view, see the **whole** region; in walk mode, see **into the distance** beyond the loaded tiles. The detailed tiles remain the only source of collisions and ground.

- **Written with the tiles** (or alone with `--overview-only`), next to `NOM.tiles.json`, and referenced in `NOM.tiles.json` (`overview` key: `file`, `bytes`, `triangles`, `terrainTriangles`, `objects`, `candidates`, `omitted`, `effectiveMinExtent`, `effectiveTerrainStep`, `resolution`, `seconds`, `foliage`, `shapes`, `colors`, `params`).
- **One node per tile file**, named like the tile (`NOM.tiles/T_3_2_5.glb`, and `extras.tile`): the page hides the cell as soon as the detailed tile is **displayed** and shows it again when the tile is unloaded or has failed. The objects of a cell are exactly those of the tile: no double display, no hole during loading.
- **Colours, and one image for the foliage (1.16.4).** The colours are **vertex colours**: each material becomes a plain colour, the **average colour of its texture** if Pillow is installed (average in linear space, weighted by the opacity), otherwise its **base colour**. The vertex colours of the terrain are kept. A ground made of a single piece (60 m and more, image not repeated) takes the colour of the image under each vertex. Without normals: the page displays the overview with flat shading.
- **Foliage (1.16.4, with Pillow).** A `BLEND` or `MASK` material whose image has real holes with sharp edges keeps its image, reduced to 112 pixels and stored with the others in a single sheet (256 images at most), cut out at the 0.35 threshold: two materials in all, so two draw calls per tile. A repeated image is cut at each repetition. A `BLEND` material whose image is solid counts as opaque. Glass, blurred shadows, veils and skinned objects are left out.
- **Separate pieces (1.16.22).** The discs of a flower bed or the tufts of a tree are never merged together: the image would be stretched from one to the other. A flat piece becomes a square; when there are too many, some are kept, spread everywhere and enlarged (3 times at most).
- **Repeated shapes (1.16.23).** Objects with the same shape and the same materials are recognised, even when copied in the GLB and even at different sizes (ratio of 2 at most between the stretchings of the three axes). The shape is written only once, in a `web3d-formes` node (one child `f0`, `f1`… per shape), and each copy takes 38 bytes (`extras.poses`, in base64: shape, tile, place, scale, orientation). The page copies the shapes into each tile when loading: as many draw calls as before. An older page does not show these objects in the overview: update the page together with the tool. `shapes` key of the report: number of shapes (`count`) and of copies (`instances`).
- **Fineness according to the room (1.16.4, 1.16.23).** With the default settings, the overview is first tried finer (objects of 1 m and 30 cells, then 1.5 m and 20, then 2.5 m and 14) and kept if the whole region fits in 16 MB (before compression) and 1,500,000 triangles; otherwise the default settings (3 m, 10 cells) apply. When room is short, the foliage first gets 30% of the budget, then what the other objects leave, and is simplified further (down to 4 cells) to keep as many trees as possible. An `--ov-threshold` or `--ov-resolution` given by hand is respected as is.
- **Each UNIQUE primitive is simplified only once**, then copied with the matrix of each of its instances (never simplified per instance). Method: vertex clustering on a grid of side (largest dimension of the primitive) / `--ov-resolution`; one vertex per cell (average), degenerate and duplicate triangles removed. Standard Python only; Pillow is optional (average colours).
- **Terrain simplified separately.** The pieces marked `extras.terrain` (patches from `oar2glb.py`) are resampled on a **common regular grid** of step `--ov-terrain-step`: height and colour interpolated in the original triangles, a cell belongs to a single piece (so to a single tile). A grid point on a shared edge gets the same height on both sides: **no gap between the patches** (tested). The terrain takes at most half of the budgets; otherwise its step grows (× 1.5) until it fits (stated in the log).
- **Omitted objects.** Those whose largest dimension is under `--ov-threshold` (3 m by default: at 600 m, the distance at which the overview makes most of the image, 3 m cover about 8 pixels on a screen 1,080 pixels high with the 38-degree field of view; at 210 m, the limit of the loading radius, 22 pixels). This choice comes from a calculation of size on screen, **not from a measurement on your region**: `--analyse` prints the number of instances and triangles above 1, 2, 3, 4, 8, 16, 32 and 64 m to decide on your data. If the budget is reached, the **largest objects are kept first** and the effective threshold rises (`effectiveMinExtent`); beyond `--ov-threshold-max` the resolution goes down and the calculation is redone.
- **Budgets**: 25 MB and 1,500,000 triangles for the whole region (`--ov-budget`, `--ov-budget-triangles`). The report gives the weight, the triangles (terrain included), the objects kept out of the candidates, the objects omitted (too small / by the budget / skinned), the translucent primitives omitted, the colours (texture averages, unreadable, Pillow missing) and the time.
- **The GLB is never loaded in full** (same reading in pieces of at most 4 MB as for the tiles), with a progress line ("[overview: primitives] …"); the terrain pieces are read one by one.
- **Duration.** Throughput measured on synthetic GLBs of increasing size (0.5; 2; 8; 24 million unique triangles): about 1.8 million unique triangles per second, linear (0.3; 1.2; 4.5; 13 s), i.e. 14 to 680 MB of GLB for 25 to 164 MB of memory; 20,000 small meshes (4 million triangles, 40,000 instances): 15 s, 377 MB; 1,024 m terrain in 256 patches of 4,225 vertices: 3.6 s, 57 MB. The estimate for the 1.3 GB region is given in `CHANGELOG.md` (v31).

- **Images of the region (1.17.3).** The 1,024 images that matter most (surface covered and contrast) are in the overview, in 64 pixels: windows, roofs, walls. The other pieces keep their average color. `--ov-images N` sets their number; 0: plain colors. A graphics card that accepts fewer shows those it can. An older page still reads these overviews and shows the plain colors.
- **Rebuilding the overview of the regions already online (1.17.2).** `glb2tiles.py --overview-site SITE` rebuilds it from the published tiles, even compressed: neither the OAR nor the original GLB. Only `NOM.overview.glb` and its record in `NOM.tiles.json` change; the old one stays if a tile is missing or cannot be read, or if the disk lacks space. `--only`, `--dry-run`; `--force` also rebuilds those of the same version. About two minutes for a region of 124 tiles. Step by step: `SIMPLE_PROCEDURES.md` § 5.

#### 4.1.7 How the split is decided

- Adaptive quadtree on the X,Z plane (Y is the height), only on non-empty cells. A cell is subdivided as long as its standalone weight exceeds `--budget` **or** its triangles exceed `--budget-triangles`, and its side exceeds `--min`.
- A **root object** (first-level node of the scene) stays **whole**, in the cell of the centre of its box, if its standalone weight ≤ `--whole-weight` **and** its extent ≤ `--whole-extent`. Otherwise it is **spread instance by instance**: each instance goes into the cell of its own centre, and the parent nodes are copied (without mesh) with their original transforms.
- An object carrying a **skin** is never spread: its whole root object goes into the tile of the centre of its box, with the skin, the joint nodes (even if they are outside the object) and the `inverseBindMatrices`.
- Meshes shared between tiles are **duplicated** in each tile that uses them (standalone tiles). The actual duplication is written in the report.
- The vertices of each primitive are **compacted**: only indexed vertices are kept and renumbered, with the smallest index type (16 bits if possible). Triangles are identical.
- A **single** mesh heavier than the budget (terrain, sea) cannot be spread at this stage: its cell stays as it is, over budget, with a warning (name, extent, MB).
- A compressed GLB (Draco, meshopt) is refused with a clear message. `sparse` accessors: refused with a message.

#### 4.1.8 Files produced

`NOM.tiles/T_<niveau>_<i>_<j>.glb` (level and position of the cell in the quadtree), `NOM.tiles.json` (UTF-8 without BOM) and `NOM.overview.glb` (v31), next to the GLB `NOM.glb`:

```
{
 "version": 1,                      format version
 "generator": "glb2tiles v28 (21/10/2026)",
 "source": "NOM.glb",
 "extent": {"min": [x,y,z], "max": [x,y,z]},     overall extent of the content
 "params": {"budgetMB": 32, "budgetTriangles": 1500000, "minCell": 16, "wholeWeightMB": 16, "wholeExtent": 256,
            "thresholdMB": 350, "thresholdTriangles": 20000000, "outlier": 1000},
 "warnings": ["..."],               tiles over budget, outliers, extensions not copied
 "roots": {"whole": 1700, "split": 125},         root objects kept whole / spread
 "duplication": 1.8,                sum of geometry bytes of the tiles / unique geometry of the GLB
 "nodeRefs": 1,                     extras.ref / extras.box in the nodes of the tiles (v32; 0 with --no-refs)
 "replacedImages": {"distinct": 778, "occurrences": 1200, "grey": 128},    empty or invalid images replaced (v31)
 "waterHeight": 20.0,              OAR water level, region frame (1.10.26; absent from older indexes)
 "overview": {"file": "NOM.overview.glb", "bytes": 23000000, "triangles": 1400000, "terrainTriangles": 131072,
              "objects": 21000, "candidates": 30000, "omitted": {"small": 9000, "skinned": 12, "translucentPrimitives": 800, "budget": 0},
              "effectiveMinExtent": 3, "effectiveTerrainStep": 4, "resolution": 10, "seconds": 95.0, "foliage": {"images": 82, "resolution": 10}, "shapes": {"count": 540, "instances": 6200}, "colors": {...}, "params": {...}},   (v31)
 "tiles": [{"file": "NOM.tiles/T_3_2_5.glb", "level": 3, "i": 2, "j": 5,
            "min": [x,y,z], "max": [x,y,z],   box of the actual content of the tile (an object overflowing its cell stays covered)
            "instances": 812, "triangles": 410233,
            "bytes": 21345678, "geometryBytes": 9001234, "imageBytes": 12000000, "replacedImages": 2}]
}
```

Running again rewrites the `T_*_*_*.glb` of the `NOM.tiles/` folder; **then** (v31), the `T_*_*_*.glb` of a previous run that are no longer in the new index are **deleted** and the report gives their number (the other files of the folder are not touched). `--overview-only` touches no tile.

#### 4.1.9 Reading the log (`glb2tiles.log`, next to the script)

First line: `[glb2tiles] v31 (22/10/2026)`. Progress is written every 5 % or 10 s. The final report gives: number of tiles, median / 90 % / maximum of weight and triangles, actual duplication, number of whole and spread roots, warnings, total time. `python glb2tiles.py --version` shows the version without log or pause.

In `--analyse`, the "Reading" line gives the bytes read. Positions are only read for primitives that use only part of a shared vertex buffer (the accessor's box would be too large); the other boxes come from the header.

### 4.2 Compressing the tiles and the regions: `glb2tiles.py --compress` and `--compress-site`

`--compress` compresses every `.glb` written (tiles and overview) with `gltfpack` (`-cc -kn -ke -km -vpf -vtf`, never `-tc`): files about half the size, same node names, same `extras`, same materials. `gltfpack` is looked for in the `PATH`, otherwise started by `npx` (Node required); if it is missing, nothing is modified. A file that is already compressed is skipped (never recompressed). `NOM.tiles.json` is not modified. The page reads these files with no setting (built-in `meshopt` decoder). `oars2site.py` compresses by default (1.15.281); for tiles already split: `glb2tiles.py --compress-site` (`CONVERT_OARS.md` § 11). The faces of an object of which only a part glows stay separate, if `NOM.lights.json` is next to the tiles.

**Regions in a single GLB (1.15.285).** `--compress-site` also handles the regions without tiles (`NOM.glb`, without `NOM.tiles.json`), and `oars2site.py` compresses them by default. All their faces stay separate: the page centres these regions according to their pieces, and joined faces would shift the scenery relative to the zones. Before the original is replaced, the compressed file is compared with it: same objects, names, places and faces. At the slightest difference, or if the GLB contains animations, the original stays and the region is reported. The zones, the moved or deleted objects and the changes kept by the server still point to the right objects.

**Good to know.** A compressed file cannot be turned back into the exact original: the original comes from the OAR, or from a copy made before. Vertices move by 2 mm at most (measured on one region). The images do not change: a region made mostly of textures loses little weight. `glb2tiles.py` does not split a compressed GLB. The copyright written by `--copyright` is kept since 1.15.285; tiles compressed before have lost it. Measured by Klaatou on 23/12/2026: 126 regions in tiles, from 26.5 to 11.1 GB in 16 minutes.

## 5. Placing the zones (the viewer)

The viewer (`glb-viewer.html`) is the page you open with your `.glb`. It is used to **look at** the model, to **adjust** how it is displayed (sea, rotation, camera, region card…), to **place the zones** (arrival points, portals, signs, links, images, private zones: see the vocabulary, § 1.1), to **capture the thumbnail** of the world map and to **export** the standalone page, the zones (`NOM.zones.json`) and `regions.json`. Fields of `NOM.zones.json`: `REFERENCE_JSON.md` § 11.4. For the published page to see the changes: § 6.16.

**List of the types of zones.** There are ten. On the screen, a zone can be a sign, a ring on the ground, an image, a video, a model, or an object of the region.

- **Arrival point** (`arrival`): where one appears, § 5.4.
- **Portal** (`portal`): passage to another region, or another place.
- **Web link** (`link`): opens a page, also in a floating window, § 5.7.1.
- **Image** (`image`): picture on a wall, or slideshow of a folder, § 5.11 and § 5.24.
- **Video screen** (`video`): a video or a list, § 5.21.
- **Radio** (`radio`): stream of a web radio, § 5.19.
- **Music** (`music`): sound files of the site, playlist, § 5.20.
- **Model** (`model`): small `.glb` file placed apart, § 5.23.
- **Spotlight** (`light`): light aimed at a point, § 5.25.
- **Home Assistant command** (`ha`): acts in the creator's home.

**Zone format (1.12.35).** In `NOM.zones.json`, a zone is described by what is shown (`image`, `video`, `mesh`, `model`, otherwise a ring or a sign) and what happens (`link`, `portal`, `ha`, `radio`, `music`, or `arrival` for an arrival point): the full list and the possible combinations are in `REFERENCE_JSON.md` § 11.4. The old format (`type`, `target`) is still read; `glb2html.py --convert-zones FILE` rewrites it. **Name by language and title of a link (1.13.5)**: `labels` (`{"fr": "...", "en": "..."}`) gives the name of the zone in the language of the page; `linkTitle` is the title shown in the bubble of a link in place of the address, and `glb2html.py --link-titles FILE` fills it for YouTube links (§ 11.4 of `REFERENCE_JSON.md`). **In the viewer's editor (1.13.11)**, the form of every zone has, under "Displayed name", the fields "Displayed name in French" and "Displayed name in English" (`labels`, 60 characters at most; emptying both removes the key), and the zones that open a link (link zone, picture with a link, video screen with a link action) have "Link title" (`linkTitle`, 120 characters at most).

### 5.1 The rule that explains 90 % of failures

Each zone has two names:

| Field              | What it is for                              | Who reads it                            |
| ------------------ | ------------------------------------------- | --------------------------------------- |
| **Identifier**     | the technical name of the zone              | portals, the world map, `#spawn=` links |
| **Displayed name** | the text seen by the visitor ("E: Emperor") | the screen only                         |

**A portal always designates an arrival by its Identifier, never by its Displayed name.**
The identifier is automatically lowercased, and any character other than an unaccented letter, a digit, `-` or `_` becomes a hyphen (`Salle du Trône` becomes `salle-du-tr-ne`). Write it directly in lowercase, without accents or spaces, to avoid surprises.

Correct example:

- Arrival: Identifier `empereur`, Displayed name `Salle de l'Empereur`
- Portal: Arrival point `empereur`

### 5.2 Place a zone

In the viewer, section **Zones: signs, portals, links, commands**:

1. **Type to place**: choose the type (arrival, portal, web link, Home Assistant command, or **image** on a wall, § 5.11).
2. Place it, either way:
   - click **Place a zone with a click on the scene**, then click in the scene;
   - or, in walk mode, stand at the right spot and press **P** (a circle under your feet, or a sign 2 m in front of you, facing you).
3. The zone appears in the list: open its form to set it up.
4. **See this zone** reframes the view on it; **Delete** erases it.
5. **Place here (last clicked point)** copies x, y, z of the last single click on the model into the zone's position: click on the model (the coordinates are shown in "picked"), open the form, then click this button.

### 5.3 Click and double-click (global view of the viewer)

| Gesture                       | Effect                                                                                                                                                                                                                                 |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **single click** on the model | shows, in the "picked" block and the status bar, the **name of the element** and the **coordinates of the touched point** (x, y, z, 2 decimals). Nothing moves: neither the target nor the landing circle.                             |
| **double-click** on the model | chooses the **target** of the view and the **landing point** (as in the exported page). In tiles mode (§ 8), the double-click also works on the **overview**: the target is placed on the distant point and the tiles load there. |

Two circles not to be confused:

- the **small circle** (black and white, lying on the ground) is the **landing marker**: it shows where the avatar will appear when you press F. It follows the target, so it only changes on a double-click;
- the **large circle** (translucent cylinder with its name) is a **zone**: its radius is the one in the zone's form. **It only exists in the viewer** (see § 7.13).

### 5.4 Arrival point

This is the place where a visitor appears.

| Field              | Setting                                                          |
| ------------------ | ---------------------------------------------------------------- |
| Identifier         | the name the portals will use (`empereur`, `temple`, `default`…) |
| Displayed name     | free                                                             |
| Position X / Y / Z | Y is the height                                                  |
| Heading (degrees)  | the direction the visitor faces when arriving                    |

Place it in walk mode with **P**, looking in the desired direction: position and heading are taken in one go.

The arrival whose identifier is **`default`** is special: it is where a visitor arrives when nothing else is specified (portal without an arrival point, requested arrival not found, coming from the map without a setting). Put one in each region.

**`default` arrival and opening without a link (v33)**: if the region has a `default` arrival, the page opens **framed on it** (the camera target becomes its position) and **F starts at its point, with its heading** (as long as the target has not been moved, for example by a double-click). A target given explicitly on the command line (`--target`) keeps priority for the framing: see the exact rule in § 7.21.

### 5.5 Portal to another spot in the same region

| Field                      | Setting                                            |
| -------------------------- | -------------------------------------------------- |
| Destination page           | **empty** (the name of the page itself also works) |
| Arrival point in that page | the **Identifier** of the target arrival           |
| Trigger                    | see § 5.8                                            |

Effect: fade to black, then the visitor is placed on the arrival, facing like it. The page is not reloaded: he stays connected to presence and chat.

If the arrival does not exist, a message "Arrival point … not found in this region" is shown.

### 5.6 Portal to another region

| Field                      | Setting                                                                                                                                                                                                                  |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Destination page           | the other page: `autre-region.html` if it is in the same folder, otherwise its full address `https://…/autre-region.html`. With a common shell (`REFERENCE_JSON.md` § 11.12): `index.html?region=AutreRegion` (the `#spawn=` is added after it) |
| Arrival point in that page | the **Identifier** of an arrival **of the other page** (empty = `default`)                                                                                                                                               |

Effect: fade, loading of the other page, the visitor arrives there directly in walk mode, with his nickname.

To check:

- the other page must exist at this address and have walk mode enabled;
- the target arrival must exist **in the other page**, not in this one;
- only `http` and `https` addresses and local files are accepted.

### 5.7 Signs

#### 5.7.1 Web link

| Field       | Setting     |
| ----------- | ----------- |
| Web address | `https://…` |

Walk up to it and press **E** (or click): the page opens in a new tab.

**Floating window (1.12.3 to 1.12.6).** With the box **"Open in a floating window of the page"** in the zone sheet (key `frame: true`, `url` links and image boards with `link`; 1.12.34 for boards), the address is shown in a movable, resizable window of the page, without leaving it: a YouTube video, a web page. Same triggers as the other links (click, E, walking into it, both). **The keyboard stays with the page** (1.12.24): a player that takes the focus when it loads hands it back to the page, so that E and walking keep responding; a click in the player gives it back to the player.

- **YouTube**: the `watch?v=`, `youtu.be/`, `shorts/`, `live/` and `embed/` forms become a `youtube-nocookie.com/embed/ID` player (start `t=` or `start=` in seconds). A list (`&list=`) plays the video within its list; `playlist?list=` opens the list player. YouTube only documents `PL…` lists: an `RD…` mix may be refused.
- **No frame**, the link opens as before: a `hop://` address, an `http` address from an `https` page (mixed content blocked by the browser), an address of the same origin as the page.
- **Walking into it (`enter`)**: the window opens with a "Load (contacts HOST)" button; no site is contacted before the visitor clicks.
- **The window** opens on the left, centred in height; its title is the zone name; the **↗** button opens the address in a new tab **and closes** the window (for sites that refuse to be framed); the cross closes it and stops playback; one window at a time.
- **Known limit**: Edge **without hardware acceleration** (software WebGL rendering) can leave a ghost rectangle of the sky colour, the size of the player, when the window is moved away from the centre. It is a drawing defect of the browser, not of the page; not fixed. The ↗ button is the way round it.
- **Tried**: `tests/zone_frame.py` (address given to the frame, YouTube and lists, `http` and `hop`, `enter` without loading, moving, cross, ↗). **Not tried**: the real display of the player (no access to YouTube here), Windows and Edge, touch, autoplay.

A `hop://` address (OpenSim hypergrid, Second Life) is accepted **here and in a picture's link (§ 5.11)**, not in a portal or a command. It opens in the same tab: the browser asks for confirmation, then starts the program registered for `hop://` on the visitor's computer (his viewer). **Without a registered program nothing happens**: see `PROCEDURES.md` § 13. The zone's sign then carries the subtitle "Virtual world". **Since 1.10.16**, the "Trigger" of a web link zone can be "walking into it" or "both" (`trigger` key: `"enter"` or `"both"`, § 5.8): the address opens as soon as you enter the circle, and the zone gets a marker (cone, § 7.17). This is meant for a `hop://` (same tab, browser confirmation); a web address opens in a new tab that the browser may block for lack of a click (not tried).

Accepted formats for the address (also for the destination page of a portal):

| Format                | Example                         | Note                                                                      |
| --------------------- | ------------------------------- | ------------------------------------------------------------------------- |
| web address           | `https://monsite.fr/ile.html`   | works everywhere                                                          |
| relative `.html` file | `autre-ile.html`                | relative to the page that contains the zone                               |
| local file            | `file:///P:/web/autre-ile.html` | **without quotes**; only works if the page itself is opened from the disk |

Spaces are written `%20` (`file:///P:/mes%20pages/ile.html`). Any other form (`javascript:`, `ftp:`…) is refused.

#### 5.7.2 Home Assistant command

| Field                          | Setting                                          |
| ------------------------------ | ------------------------------------------------ |
| Home Assistant webhook address | the webhook address of your automation           |
| Ask for confirmation           | checked: the visitor must confirm before sending |

Effect: a POST request is sent to the webhook with two values, `zone` (the displayed name) and `visitor` (the nickname). The same command cannot be sent again within 3 s. The page does not receive Home Assistant's answer: "Command sent" means sent, not executed.

### 5.8 Trigger, shape and size

**Trigger** (portals; web links since 1.10.16):

| Choice          | Effect                                                            |
| --------------- | ----------------------------------------------------------------- |
| walking into it | the portal fires as soon as you enter the circle                  |
| on click        | you have to click on it (v35: the E key no longer triggers zones) |
| both            | one or the other                                                  |

A "walking into it" portal or link on which you arrive does not trigger immediately: you have to leave it and enter it again. Two portals that send to each other therefore do not play ping-pong.

**Shape**:

| Choice               | Size setting                                                 |
| -------------------- | ------------------------------------------------------------ |
| circle on the ground | Radius (m)                                                   |
| sign                 | Width, Height, and Approach range for the "click" prompt (m) |

### 5.9 Link a zone to an element of the model

To make an object of the scene act as the trigger itself (a door, a box…):

1. In the zone's form, click **Link to an element**.
2. Click on the object in the scene.
3. The form shows the linked element. The size field becomes "Trigger distance… (m, from the element)".

The visitor then triggers the zone by clicking on the object, or with E when close enough to it. **Unlink** puts the zone back at its own position.

**Only one piece is linked**: the one you clicked on. If several objects of the model have the same name (frequent in an OAR), the zone stores `nom#index` (the rank of the object among those with this name) instead of the name alone: the other objects with the same name are not affected.

**Limit: 10 m.** An element with a dimension over 10 m is refused with the message "Element too big (L × W × H m): probably merged with a building in the OAR…". Cause: an object belonging to an OpenSim **linkset** is merged with it in the GLB; it no longer exists on its own, and it cannot be linked. Two remedies:

- **unlink it in OpenSim** (Unlink) before exporting the OAR, then generate the GLB again;
- or keep the building as it is and place a **circle zone** on it (Shape: circle on the ground), with the **Place here** button to position it.

### 5.10 Private zones

**Private (absent from the public export)** checked: the zone stays in your "private" exports, but disappears from the "public" exports. The choice is made in **Export profile**:

- **private: all the zones** (called "perso" before v43)
- **public: without the private zones**

A private arrival also disappears from the public export: a public portal that targets it will land on `default`.

### 5.11 Picture on a wall (`image`)

An `image` zone lays a picture flat against a wall of the model.

- **Placing**: in the viewer, type "Picture (on a wall)", then click a wall. The zone turns to the face hit and sits 2 cm in front of it. Floor and ceiling are refused ("Click on a wall (a vertical surface) to place a picture."). An image zone is never linked to an object (`mesh` stays empty) and always triggers on click.
- **Size**: `w` is the width in metres (1.2 by default; from 0.1 to 100) and `h` the height (from 0 to 100). **`h` = 0 (the default): the height follows the image's aspect ratio.**
- **Link (optional `link` key)**: clicking the picture, or pressing E in front of it, opens this link in a new tab, like a link (with `"frame": true`, 1.12.34: in the floating window, § 5.7.1, for example a board that opens a YouTube video; `trigger` `"enter"` or `"both"` opens the link when walking in front of the board, within its `radius`, like a link); tooltip and hand cursor on hover. It is an `http(s)` address or a path **relative to the address of the open page** (not to the region folder): `galerie.html` for a file next to `index.html`, `pages/galerie.html` in a subfolder; `../` leaves the page's folder. Without `link`, the picture does not react (no prompt, no action). Only `http(s)` and `hop://` pass: `javascript:` and any other scheme are refused ("Invalid link"). A `hop://` link opens in the same tab (§ 5.7.1). A picture whose image is missing is neither clickable nor a "near zone". By hand: add `"link": "galerie.html"` to the zone in `NOM.zones.json`. In the editor: field "Link (page opened on click or E, optional)". Pages and viewers older than 1.1.1 ignore `link`, and **a `glb-viewer.html` older than 1.1.1 that saves zones loses the `link` keys**: keep the viewer and the page at the same version.
- **A picture that also does something else (1.12.36)**: `image` combines with `portal`, `ha`, `radio` or `music`: the picture is the portal, the command, the radio or the music, with their own keys (`spawn`, `confirm`, `tracks`…), and `radius` and `trigger` work as for a ring (a picture-portal with `"trigger": "enter"` fires when you walk past it). For a radio or music, the picture is the cover in the Sound window unless `poster` is given. No ground marker: the picture is the zone. Still refused (a message says so): a video screen with an action, an object of the model with radio or music.
- **Readable from both sides (1.5.4)**: the picture and its caption are made of two back-to-back planes: the image and the text read the right way round from the front and from behind, never mirrored. There is no one-sided or two-sided option. The same goes for zone signs. Against a wall, the back is hidden.
- **The packages' `zhop` panel (1.6.0)**: `region-simple` and `galerie-photos` contain an image zone with the id `zhop` (added by Klaatou, commit `b3b35b6`): image `medias/hop.jpg` ("Lien vers OpenSim") and an incomplete `hop://` link, to be customised. How to: `readme.html` § 8 (simple region), `galerie.html` § 4 (gallery).
- **Placing, in global view or while walking**: click placement works in both. While walking (mouse captured) it places the zone where the centre of the screen aims; the **P key** also places a picture 2.2 m in front of you, 1.6 m above your feet, facing you. In both cases, adjust the position afterwards in the zone's fields.
- **Finding image zones (exported page)**: in "Settings", the **"Image zone numbers (to find them)"** box (unticked at every opening, never remembered) shows a big number, flat, in front of each image zone (in the image's plane, not turned towards you), even if its image is still missing: the position is what matters. The number is the one in the targeted file name (`12`, `12.jpg` and `12-Cezanne.jpg` give 12; `paintings/painting-1.jpg` gives 1), otherwise the zone's display name, then its `id`. The numbers are hidden by the scenery and are not clickable. The box only exists if the region has at least one image zone.
- **Image**: the zone's `image` key: a file name, or an `http(s):` or `data:` address.
- **Where the page looks**: with the shell (`index.html?region=dossier/NOM`), in the **region's folder** (next to the `.glb`), not next to the page; for a page stored in the region's folder or a stand-alone page, next to the page. In both cases, the **`medias` subfolder** first, then the folder itself: images already in place keep working. The name of this subfolder is the optional key `mediaDir` of `NOM.config.json` (`"medias"` by default, `""` for no subfolder, or another name; the generator always looks in `medias`).
- **Full name or bare number**: `12-Cezanne.jpg` is a full name. With `12` alone, the page tries `12.jpg`, `12.jpeg`, `12.png`, `12.webp`, `12.gif`, `12.avif` in that order and keeps the first file found (optional key `imageExts`, for example `"png,jpg"`). Missing extensions show up as 404 responses in the browser console: that is expected.
- **Caption** (small text under the image): the first non-empty line of `12.txt` (UTF-8, at most 200 characters; re-read at every page load: editing the file is enough, no need to run the generator again); otherwise the text between the first `-` of the file name and the extension (`1-Soleil_couchant.jpg` gives "Sunset glow", `_` becomes a space); otherwise no caption. A missing image has no caption either.
- **Completing names**: a name like `12-Titre.jpg` cannot be guessed by the page (a hosted site cannot list a folder). If you write `12` while only `12-Titre.jpg` exists, the editor (after "Choose the region folder", § 5.12) and the `glb2html.py` generator (at generation, with `--update` and with `--zones-only`, also for the zones of a modular page) **write the real name** and say so. If `12.jpg` (or `12` with another extension) exists, the name `12` stays as it is. Extensions looked for: jpg, jpeg, png, webp, gif, avif, bmp; `12` does not take `120-…`; if several files match, the first in alphabetical order is taken and reported. After adding or renaming an image, run only the zones again (`PROCEDURES.md` § 5).
- **Hosted mode only**: opened from disk (`file://`), the page cannot load the image (the browser refuses it as a WebGL texture) and shows nothing; a `data:` address works everywhere but makes the page heavier. Measured in Chromium.
- **Missing image**: nothing in the exported page. In the editor: a panel "image not found: …" and, under the field, a line "Looked up at: …".
- **Always up to date**: before each image, each caption file and each whole `.glb` of a modular page, the page sends a `HEAD` request without cache, builds a fingerprint (`ETag` or `Last-Modified`, plus the size) and reads the file at the address `file?v=fingerprint`: from the browser cache if the fingerprint is known (no re-download of an unchanged file), from the network otherwise. A replaced file, newer **or older** (an old folder put back with its old dates), is therefore picked up on reload (F5). Without a possible fingerprint (neither `ETag` nor `Last-Modified`, or `HEAD` refused), the page reloads the whole file at every opening; if `fetch` is impossible (another site without CORS, `file://`), it falls back to direct loading. Tiles, `index.html`, `lib/` and `favicon.ico` keep the browser's normal cache.
- **Animated GIFs (1.6.15)**: a GIF of at least two frames animates in the page. Browsers do not expose the current frame of an animated GIF (seen in Chromium: drawing it on a canvas always gives the first frame, even for a GIF displayed and animating on screen): the page therefore decodes the GIF itself and draws the current frame into the texture, following the durations written in the file. It changes frame only while the plane is in the camera's view, at least 8 pixels wide on screen and among the 8 largest animated planes (about 15 changes per second at most); out of sight or too small, the page does not redraw for it. A single-frame GIF stays still, and so does a GIF whose decoded frames would exceed 64 MB (a warning is written to the console). If the system asks for less animation (`prefers-reduced-motion`), the GIF stays on its first frame. "Copy diagnostics" (§ 7.53) adds an "Animated GIFs" line: how many GIFs are decoded, how many frame changes have happened, and whether the system asks for less motion. Only images read by the page itself animate (relative files, `data:` addresses, folder chosen in the editor): an image from another site, loaded without CORS, stays still. Tried: the decoder, compared pixel for pixel with PIL (`tests/gif_decode.py`); the animation in Chromium on Linux, with a 1-pixel test GIF (`tests/gif_anim.py`). By Klaatou: the animation shows on Windows and in Firefox (08/11/2026). Not tried: Safari, a large GIF in the browser; animated PNG and animated WebP are not handled.
- **Diagnostics**: "Copy diagnostics" (§ 7.53) gives one line per image zone: the zone, its target, the file actually read (`medias` folder or region folder), and the caption with its source (file name or text file), or "hidden".
- **Transparent PNG (1.13.41)**: the transparent part of a PNG, a WebP or a still GIF shows the wall or the sky behind it. The hidden colour of alpha-0 pixels (red, white or black depending on the drawing software) was mixed with that of the neighbouring pixels by the graphics card's filtering and drew a coloured fringe at the edge of the cut-out: the page replaces it with that of the neighbouring opaque pixel (6 pixels at most; alpha is not changed; an image without alpha-0 pixels is read as it is). Animated GIFs are not concerned. A soft shadow (semi-transparent pixels) keeps the normal blend.
- **Slideshow (1.13.42)**: a picture can cycle through the images of a folder, for every visitor at the same time (§ 5.24).
- **Tests**: `tests/image_zone.py`, `image_legende.py`, `image_numero.py`, `image_medias.py`, `image_noms_gen.py`, `image_cache.py`, `image_cache_vieux.py`, `image_diag.py`, `image_dossier.py`, `lien_image.py` (picture link), `zones_numeros.py`, `pose_promenade.py`, `image_png_alpha.py` (transparent PNG), `image_diaporama.py` (slideshow).
- **Not tried**: image zone in a tiled region, wall with a slanted face, Windows and Edge in detail (the P key while walking was only tried in Chromium).

### 5.12 Editor: region folder and image preview

Under the "Image" field of an `image` zone, the button **"Choose the region folder (image preview)"** (viewer, `glb-viewer.html`) makes the viewer read the images in the region's folder, the one of the `.glb` (subfolders accepted, `..` refused), instead of looking for them next to the viewer page. The folder is read-only; it is remembered per region, together with the one used to save zones (§ 5.15): it is the same permission. Edge and Chrome only.

- With no folder chosen, or if the image is not there, it is looked for next to `glb-viewer.html` and a line "Looked up at: …" says so.
- After the folder is chosen, all image names without an extension are completed at once ("N image name(s) completed from the folder"). Opening a zone whose name has no extension completes it if the folder is already authorised; otherwise the line under the field tells you to choose the folder.
- The label of an image zone stays whole even when the wall has reliefs in front of it.
- **Not tried**: the real folder picker on Windows and Edge (tried with a replacement folder).

### 5.13 Rotation of the region

When the OAR arrives rotated (or the island flipped north-south on the map), the **Region** section of the viewer offers **Rotation of the region**: 0, 90, 180 or 270° around the vertical axis. The model turns, and by the same angle, around the centre of the region: the zones (position and heading), the arrival points, the target and the landing circle, the sea hole. Linked zones follow their element. The status bar announces "Region rotated by N°: M zone(s) moved. Capture the thumbnail again."

The rotation is remembered like the other settings, and carried into the command (`--rotate 180`), into `.reglages.json` and into `<page>.config.json`. The generated page applies the rotation on loading; the zones of the file are already in the rotated frame: do not rotate twice.

**After a rotation**, the map thumbnail no longer matches the model:

1. **World map** section: **Capture the thumbnail (top view)**;
2. **Add / update this region in the map**;
3. **Export regions.json** (then generate again or republish the pages that embed it).

### 5.14 Place zones in a tiled region (viewer, v32)

The viewer (`glb-viewer.html`) opens a region split into tiles and shows it **in the frame of the original model** (no recentring): the coordinates of zones, arrivals, camera and sea hole that it produces are directly those `glb2html.py --tiles` expects. It shows the overview everywhere and loads the detailed tiles **around the target** (with the same loader and the same limits as the page: radius 150 m, 200 MB, 8 million triangles).

**Step by step** (recent Edge or Chrome):

1. Open `glb-viewer.html` (double-click on the file, or in a browser).
2. Click **"Open a tiled region (folder)"** and choose the **folder that contains `NOM.tiles.json`** (the one where `glb2tiles.py` wrote `NOM.tiles.json`, `NOM.overview.glb` and the `NOM.tiles` folder). Or **drag this folder** into the window. The browser may ask to confirm sending the files: nothing is sent anywhere, it reads them in place, one by one, when a tile is needed. If there are several regions in the folder, a "Region in the folder" list appears.
3. The text under the buttons says what is open (tiles, overview, object references). The whole region appears; the tiles around the target (the small black and white circle on the ground) load.
4. **Move the target**: double-click on the terrain (even on the overview: the tiles of that spot load). Wheel to zoom, drag to rotate, right click + drag to pan.
5. In the **"Zones"** section, choose the type, click **"Place a zone with a click on the scene"**, then click on the ground or an object **once the tile is displayed**. If you click outside a loaded tile (on the overview), the viewer tells you so as text ("No detailed tile loaded at this spot…"), loads the tile, and you click again a few seconds later. Everything else is as in single-GLB mode: radius and height, portals (§ 5.5, 6), arrivals (§ 5.4), signs, Home Assistant (§ 5.7, 8), P key in walk mode.
6. **Link a zone to an object** (§ 5.9): in the zone's form, **"Link to an element"**, then click on the object. The zone takes the position of the object. A linked zone is only visible when the object's tile is loaded (the text of the form says so: "tile not loaded"; **"See this zone"** loads it). If the viewer answers that the element has no reference, the tiles date from before v32: split again (§ 4.1).
7. **"Coordinates (m)"** section: the targeted point (single click on the model) and the target, as text (x, y, z, one decimal), with **"Copy the targeted point"** and **"Copy the target"**.
8. **Export the zones**: "Export zones (.json)" writes **`NOM.zones.json`** (NOM = name of the region) into your downloads folder. To **complete** a region already done: open the region, "Import zones (.json)" with the existing `NOM.zones.json`, add the new zones, export again.
9. **Generate the page again**: fill in "Path of glb2html.py" and click **"Generate the PowerShell command line"**: the viewer writes the full command (`--tiles`, `--zones`, `-o`, common shell, sea level, presence, chat…). Run it from the folder of `glb2html.py`, correcting the path of `NOM.zones.json` if it is not next to it. If the page already exists and the `index.html` shell has changed version, delete it first (an existing different shell is never overwritten: the warning says so).

Another way to open: by address, if the viewer is served over http (for example `python -m http.server` run in a folder that contains `glb-viewer.html` and, below it, the region): `http://localhost:8000/glb-viewer.html?tiles=region/NOM.tiles.json`. The path is relative to the page, without `..`, without `:`, `?` or `#`.

**What differs from single-GLB mode**: no standalone HTML export and no `.zip` (there is no single GLB; the buttons are disabled); no rotation of the region (original frame; with `glb2html.py --tiles --rotate`, the zones must already be in the rotated frame); the sea hole is relative to the **centre of the region** (as in the page); the sea is at 20 m by default (`--sea-y` to change it, the command writes it); the wireframe of walk-through elements only shows the tiles already loaded; the text of a linked zone's form ("tile not loaded") is only updated at the next change of the list (edit or add a zone, click a zone in the scene), not when the tile arrives; the zone itself appears at once in the scene.

Test: `python tests/v32.py` (synthetic region of 16 tiles: free, portal, arrival and linked zones placed in the viewer, export, then generated page).

### 5.15 Save the zones directly in the region folder (viewer)

In tiles mode, "Zones" section of the viewer: **"Save the zones in the region folder"** button.

1. **Edge or Chrome** (File System Access API): the button asks **only once** for the region folder (the one containing `NOM.tiles.json`, read-write access). It is remembered for the session (and in IndexedDB when the browser allows it, so as not to ask again; the browser may ask again to confirm access).
2. `NOM.zones.json` is written there (NOM = name of `NOM.tiles.json` without extension), **after keeping the old one as `NOM.zones.bak.json`** (a single copy, overwritten at each save).
3. The viewer shows as text the folder, the file, the date dd/mm/yyyy and the time. (The browser does not give the full path, only the folder name.) If the chosen folder does not contain `NOM.tiles.json`, nothing is written.
4. **Without the API (Firefox, Safari), or if access is refused**: the file is downloaded and the viewer says "save this file in the region folder, under the name NOM.zones.json, replacing the old one". Folder choice cancelled: nothing is written.

**The shell reads `NOM.zones.json` again at each opening**: after this save, **F5 is enough** in the browser, **without generating the page again** — unless you change the options of the page (`--zone-marker`, `--target`, `--presence-url`…), which are in `NOM.config.json`.

### 5.16 Remembered settings

The viewer remembers **everything** (zones included, but also hole, waves, camera, rotation, map, region card…) **per `.glb` file** in the browser (key: name + size of the file). It saves by itself, about every 1.5 s after a change. When the same `.glb` is reloaded, everything is restored, and the status bar shows "Settings restored from the browser's memory (N zone(s))".

Consequences:

- a zone added or deleted is found as it was when reloading; to **delete a zone**, open its form and click **Delete** (wait 2 s before closing the tab);
- the memory belongs to the browser and to the address of the viewer page: another browser or another computer sees nothing. To carry the settings: **Save to a file** (`.reglages.json`) then **Load from a file**, or `glb2html.py --settings`;
- **Forget this file's settings** (Remembered settings section) erases the memory of this `.glb`: the current values stay on screen, but are no longer protected, and they will be remembered again at the next change. To start from scratch: click this button, then reload the viewer page and open the `.glb` again.

### 5.17 Viewer language

The viewer (`glb-viewer.html`) has the same "**Language / Langue**" list as the exported pages (Auto, then each available language), the same fallback (English, then French, then the key) and the same `#lang=` parameter. All its texts are translated (settings, buttons, messages, help), including the "Keyboard" section (Auto / AZERTY / QWERTY) and the commands it builds; the zone names you type never are. The pages the viewer exports (standalone HTML, modular `.zip`) contain the same shell as `glb2html.py`: their language is set on the exported page, not in the viewer.

### 5.18 Tried and not tried (1.1.0)

- **Tried**: automatic tests in Chromium (image zone, names, caption, `medias`, revalidation, diagnostics, materials, pointer, WebGL absent, mark, console). By Klaatou: the images of a real region are displayed; choosing the region folder and the image preview work (30/10/2026); with `--solid-materials`, the low walls of a real model are no longer see-through; Edge started with the SwiftShader option opens the regions.
- **Not tried**: Windows and Edge in detail (real folder picker); image zones in a tiled region; wall with a slanted face; the pointer label in tiles mode.
- **Seen once, not reproduced**: a missing image title (cause not confirmed: if it comes back, the "Image" line of "Copy diagnostics" gives the target, the file read and the caption's source); placing an image by click on a low wall that put the image behind the visible face (the zones are then set by hand: `x` or `z` a few hundredths of a metre from the face).

### 5.19 Radio in the region (`radio`, 1.10.32 to 1.10.35)

A zone of type `cast` plays a **radio stream** (Icecast or SHOUTcast, the same as an OpenSim parcel "music URL") to the visitors who come within range while walking.

- **Place it**: in the viewer, type "Radio (Icecast / SHOUTcast stream within range)", then click on the ground (or P key while walking).
  - Fields: "Stream address" (the first address of `radio`, `https://…`), **"Try the stream (5 s)"** button (the viewer plays the stream for five seconds and says "Stream: playing" or "Stream unreadable (cause)"), "Range" (`radius`, 0.5 to **200 m**; 20 by default; the other kinds stay limited to 50), the marker (cone) and the position.
  - A radio zone is never linked to an object, has no click nor "E" prompt, and does not fire: it plays by itself.
  - **Cone**: in the old format, **by default** (1.10.35), like a portal, so that one sees a radio is there; in the unified format, **no cone** without `"cone": true` (since 1.12.41). A radio with no cone, no model and no picture has nothing left to click: the line of the State window and its ▲ arrow remain.
- **In the page**: while walking only (nothing in global view), the stream of the nearest radio zone **within range** (in x and z; from 4 m below the zone to 8 m above) plays, with a volume that fades with distance: `(1 - distance / range)` x the **radio / music volume** of the Sound window (50 by default, § 7.66).
  - One radio at a time.
  - Out of range or in global view, the stream is **stopped** (no longer downloaded).
  - The browser only allows sound after a first action by the visitor: until then, the "Radio" line says "click or press a key to hear it", and the stream starts at the first action.
- **Several streams in one zone** (1.11.13; `streams` from 1.11.26 to 1.12.34, `radio` since 1.12.35): the **`radio`** key is an array of `["label", "url"]` pairs, the **name first** (`""` without a name; 500 streams at most, 60 characters for a name, 600 for an address): `"radio": [["Oldies Radio", "https://…/stream"], ["Jazz Radio", "https://…/jazz.mp3"]]`.
  - Moving, adding or removing a stream is moving, adding or removing a pair.
  - An empty address removes its pair.
  - The old keys **`streams`**, **`urls`**, **`labels`** and **`target`** (old format) are still read; only `radio` is written (viewer, `--update`, `--zones`).
  - With several streams, the State block (I key) shows a **list** above the "Radio" line: choosing a stream plays it, even if it had failed (it is then tried again); an error is remembered **stream by stream**. The chosen stream is **remembered for the zone** (1.13.3): it is found again on leaving and coming back into the zone, after a reload of the page and at the next visit (a browser key specific to the region, § 7.66); if the remembered address no longer exists in the zone, the first stream is used, and a radio with a single stream remembers nothing. **Numbers** (1.13.57): each choice of the list starts with its number ("01- ", "02- ", at least two digits, three from 100 streams), and the title of the Sound window gives the stream being listened to and the number of streams: "Sound · Radio (2/4)"; with a single stream, no counter.
  - `radio` is entered by hand in `NOM.zones.json` (the viewer's "Stream address" field sets the first address and keeps its name and the other streams).
  - **Mind the syntax**: a forgotten comma between the name and the address makes the whole file invalid.
  - Each address must be in `--radios` to get its title (§ 10.25).
- **Stream name and tooltip** (1.11.26): the list and the "Stream" line show the stream's name; without a name, the address. The tooltip of the Radio line has two lines when the zone has a `label` and several streams: "Radio zone: zone label", then "Stream: name of the active stream (n/N)". With `"label": ""` on the zone, the tooltip starts with the active stream (handy for stream names alone, without a zone name).
- **Distance and out of range** (1.11.17 and 1.11.18): the "Radio" line gives the distance to the zone and its range, then (1.13.63, corrected in 1.13.64) the **distance falloff**: `(37 m / 50 m 26%)`, 100% on the source and 0% at the range limit. This percentage ignores your Sound slider and the stream gain: the **tooltip** of that part (3 lines) gives the level actually sent and its breakdown, for example "Level sent: 13% = distance 26% x Sound slider 50% x stream 100%". The "Music" line does the same (without stream gain).
  - Going past the range, the line **stays** (up to 2 times the range) with "out of range" and the distance **blinking** (by opacity, never by colour; with the system's "reduced motion": bold and underlined); the stream is stopped, so no longer downloaded; it restarts on coming back within range.
  - Beyond 2 times the range, the line disappears.
  - All of this is computed in the page: nothing is sent to the server.
- **The track title** (1.10.34): the page shows it after the zone's name when the presence server gives it (§ 10.25, `--radios` option).
  - Without a server, without the option, for an address not in its list or for a radio that does not write its titles in the stream: the zone's name only.
  - Since 1.11.1, the page asks the server for the title only if the stream is really being listened to (radio box ticked, sounds on, volume above 0, stream without error or mixed content): with the radio unticked, the server reads nothing for that visitor.
- **The radio does not play?** The "Radio" line of the State block (I key) and the diagnostic give the cause as the browser gives it (`MEDIA_ERR_SRC_NOT_SUPPORTED`…).
  - Three cases met:
    - **(1)** an `https` page (GitHub Pages) cannot play an `http` stream: the browser refuses mixed content; the page says so; an `https` stream is needed
    - **(2)** some radios **refuse** playback from a third-party site (HTTP 403 answer depending on the `Referer` header; the browser only shows "stream refused or unreadable", without detail): that is their usage rule, to be respected; take a stream whose owner accepts playback on a site (an OpenSim grid DJ, an Icecast of your own, a free web radio)
    - **(3)** a SHOUTcast v1 server answers `ICY 200 OK`, which browsers sometimes refuse (not tried here).
  - A failed zone is tried again when coming back after leaving its range.
- **Rights**: broadcasting protected music publicly requires permissions; for a demo, a royalty-free stream or one whose owner agreed.
- **Cover and link** (1.12.26): three optional keys of the radio, `poster`, `posterLink` and `posterFrame` (1.13.46) (`link` up to 1.12.34).
  - `poster`: an **image**, as a file name relative to the region folder, or as an `https://…` address, with its extension (`"poster": "pochette.jpg"`). The Sound window shows it as a cover (96 px at most, 128 on touch) when this radio is the one speaking. Image not found: nothing is shown. The **▾** button at the top right of the cover (1.13.50) **folds** it: the window shrinks and keeps the stream name and its titles, and the **▸** button moves to the far left of the stream choice (to the start of the playback checkbox line when there is a single stream); it unfolds the cover. The choice is remembered from one session to the next.
  - `link`: the address of a page (`https://…` or `hop://…`). A click on the cover, or Enter when it has focus, opens it in a new tab. Without `link`, the cover is not clickable.
  - `posterFrame` (1.13.46): `true` opens the link page in a **floating window** of the page (draggable, with a ↗ button to switch to a new tab) instead of a new tab. Ignored without `posterLink`. A site that refuses to be shown in a frame stays empty there: the ↗ button then opens it in a tab; an `http` address from an `https` page, or one on the same address as the page, always opens in a new tab. Not tried here with a real site: only pages served locally.
  - Viewer: "Cover" and "Cover link" fields of the zone, and the "Open in a floating window of the page" box. By hand in `NOM.zones.json`: `"poster": "pochette.jpg", "link": "https://exemple.org/album"`. The keys are only written when filled in; `poster`, `link` and `posterFrame` only apply to `cast` and `audio` zones.
  - **A cover and a link per stream** (1.13.46): a stream can carry a 3rd element `{ "poster": "...", "link": "...", "frame": true }`: `["Jazz Radio", "https://stream", {"poster": "jazz.webp", "link": "https://page", "frame": true}]`. The cover, link and window shown are those of the **stream being listened to** and change when you change stream. What the stream lacks comes from the zone: a stream without `poster` keeps the zone's cover (`poster`, else the board image), a stream without `link` keeps `posterLink` with `posterFrame`. `frame` only counts with the same stream's `link`. The window carries the stream's name. **Volume per stream** (1.13.49): `{ "gain": 0.5 }` sets the stream's volume, from 0.01 to less than 1, on top of the page volume; without `gain` the stream keeps its volume. It can only lower the volume (the audio element does not go above 1): set the loudest streams by ear to bring them down to the level of the quietest. A `gain` of 1 or more, zero or not a number is dropped. **Description per stream** (1.13.56): `{ "desc": "Jazz\nSwing" }` adds a short text to the right of the cover in the Sound window, that of the **stream being listened to**. `\n` (backslash n, the JSON way) makes a line break; at most 8 lines and 600 characters, plain text (no tag is interpreted), the same for every language. The cover's fold button folds the description too; a stream without a cover shows its description alone. **Stream address** (1.13.59): the last line to the right of the cover is the address of the stream being played (underlined, cut with "...", full address in the tooltip); a click opens it in the floating window (↗: new tab), or in a new tab when the frame is refused (`http` from an `https` page, address of the same origin as the page); it goes with the cover or the description, never alone. The cover keeps its link (`link`). Only the radio has a 3rd element; music keeps one cover per zone. The viewer does not show these per-stream fields: write them by hand in `NOM.zones.json` (changing the first stream's address in the viewer keeps its 3rd element).
- **Tried**: automatic tests (`tests/zone_cast.py`, `tests/radio_titre.py`: WAV stream served locally, Chromium on Linux); by Klaatou on Windows and Edge: a public Icecast stream in a local page and in the demo (GitHub Pages), a radio's 403 refusal, a radio without a title in its stream.
  - By a tester on a phone (18/11/2026; model and browser not recorded): the region with the several-stream radio, stream changes included: everything works.
  - **Not tried**: SHOUTcast v1, Firefox, Safari, a tiled region.

### 5.20 Music: a playlist of sound files in the region (`music`, 1.11.4)

A zone of type `audio` plays the **sound files of a folder** (mp3, ogg, wav...) in a loop to the visitors who come within range in walk mode. Unlike the radio (§ 5.19), the sounds are **files of the region**, published with it: no stream server, nothing to ask a third party, but the rights to the tracks remain yours to check.

- **The folder**: a sub-folder of the region, for example `audio`, holding the sound files **and** a `playlist.json` file.
  - Put it next to the `.glb`, or in the `medias` sub-folder (`mediaDir` key): the page looks for it like images (§ 5.11), `medias/audio` first, then `audio`.
  - Formats: mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm (whatever the browser can play, so it depends on the browser; tried by Klaatou: `.aac`).
- **Place it**: in the viewer, type "Music (sound files of a folder, played in a loop within range)", then click on the ground (or P key while walking).
  - Fields: "Tracks folder (sub-folder of the region)" (`music`, for example `audio`), the **"Update the list (playlist.json)"** and **"Try the first track (5 s)"** buttons, "Range" (`radius`, 0.5 to **200 m**, 20 by default), the marker (cone) and the position.
  - An audio zone is never linked to an object, has no click or "E" prompt and plays by itself.
  - Cone: like the radio (old format: by default; unified format: `"cone": true`, since 1.12.41).
- **Distance, track buttons** (1.11.16, 1.11.17, 1.11.18): the "Music" line gives, like the radio, the distance and the range, and stays out of range (up to 2 times the range) with the blinking distance (§ 5.19). With several tracks, two buttons **⏮** and **⏭** go to the previous or next track (the list loops) around the **n/N** counter.
- **Playing order**: alphabetical, case ignored, **numbers compared as numbers** (`2-b.mp3` before `10-c.mp3`). To force an order, number the files (`01-intro.mp3`, `02-...`). The list is played in order, then starts again. The viewer and the command give the same order.
- **Ambient sounds** (1.15.234): `"ambient": true` makes a music zone an ambient sound. It no longer cuts anything: the 3 nearest ambient zones in range play together, mixed under the radio, the music and the video, each with its list, its random order, its silences and its day or night; volume = (1 − distance / range) × ambient volume. Settings: **"Ambient sounds"** box (ticked by default, remembered per region) and **"Ambient volume"** (50 % by default, for the whole site); the "♪ Ambience" line of the State block says what plays (distance, silence). The conversion of OARs sets `ambient` on every sound zone it creates; in the viewer: "Ambient sound" box. Tried: `tests/zone_ambiance.py`.
- **Mute an ambient sound** (1.16.44): a click on its disc (`dot` marker) mutes it, another brings it back (since 1.16.101, this disc is only visible if the **Sounds** box of the Display panel is ticked), for all visitors and for newcomers. Disc hidden inside the object: click the label, shown by the same box. The day zone and the night zone of the same object go together.
- **Random, silences, day and night** (1.15.229): three optional keys, made for ambient sounds (birds, crickets, animal calls) rather than for music.
  - `"shuffle": true`: each track is drawn at random (never the same twice in a row, the first one too); ⏭ draws at random, ⏮ goes back in the order of the list.
  - `"gap": 40`: after each track, a silence of 0 to 40 seconds, drawn at random (0 to 3600; the "Music" line says "silence before the next sound"); with `gap`, a single track no longer loops without a pause.
  - `"when": "day"` or `"night"`: the zone plays by day only, or at night only (**Night** box of Settings, or a night imposed by the DJ, § 5.27). Two zones at the same place, one `day` and the other `night`, take turns: only one plays at a time, the one of the moment, and the switch happens as soon as the Night box changes.
  - None of the three has any effect on a shared list (`sync`, `live`), which follows the server clock. In the viewer: "Random order", "Silence between two tracks" and "Plays" (always, by day only, at night only). Tried: `tests/zone_audio_hasard.py`.
- **`playlist.json`**: a hosted site cannot list a folder, so the page reads this file, `{"tracks": ["01-intro.mp3", "02-suite.mp3"]}` (a plain array of names is also accepted), read again each time the zone is entered: editing it is enough, no need to rebuild the page.
  - **Redo it after each sound file added, removed or renamed**, in one of these two ways (same result):
    - **(1)** the command `python glb2html.py --audio-list "CHEMIN\NOM\audio"` (with `--dry-run`: shows without writing; a folder without sounds gives an empty list and says so)
    - **(2)** the viewer button "Update the list (playlist.json)" (Edge or Chrome; the first time it asks for the region folder, the one of the `.glb`, then remembers it like the saving of zones, § 5.15; it writes `playlist.json` in the folder it finds, `medias/audio` first).
- **Without `playlist.json`**: the zone may carry an optional **`tracks`** array instead (file names relative to the region, or `http(s)://` addresses, 500 at most); that list is then played in the written order.
  - The folder remains the simplest way.
  - **A remote sound**: an `https://` address is accepted as is.
  - A page served over `https` (GitHub Pages) **refuses an `http` sound** (mixed content, as for the radio, § 5.19), so it must be `https`.
  - The page plays this sound with a plain audio player: the remote site must accept being played from another site (some servers refuse); **not tried**.
  - **`tracks` is entered by hand** in `NOM.zones.json` (for example `"tracks": ["https://ADRESSE/son.mp3"]`): the viewer only has a field for the folder, and its export keeps what you wrote.
- **In the page**: while walking only (nothing in global view), the **nearest audio zone within range** (same limits as the radio: in x and z, from 4 m below the zone to 8 m above) plays, with a volume that falls with distance: `(1 - distance / range)` x the **radio / music volume** of the Sound window (50 by default, § 7.66).
  - One audio zone at a time.
  - Out of range, playback **stops**, and resumes **at the track that was left** on return.
  - The browser only allows sound after a first action of the visitor: until then the "Music" line says "a click or a key to hear it".
- **Radio or music, not both**: in Settings, the **"Zone radio"**, **"Zone music"** and **"Zone videos"** boxes exclude each other (ticking one unticks the others). With all ticked (starting setting) and several sources in range at the same time, **the one nearest in metres speaks**, the radio on a tie, then the music (one sound at a time, § 5.22; before 1.12.21 the stronger one won, between radio and music only).
- **Does not play?** The "♪ Music: NAME" line of the State block (I key) says why: "playlist not found: ... (HTTP 404)" (the folder or `playlist.json` is not where the page looks: both places tried are written), "unreadable list" (the JSON is neither an array of names nor an object with `tracks`), "empty playlist" (no sound listed), "unreadable files" (no track plays: unsupported format, missing file).
  - **An unreadable track is skipped**; if all are, the zone is tried again on return to its range.
  - A renamed folder, or a sound added without redoing the list: the sound is simply not played.
- **Publishing**: copy the folder (sounds and `playlist.json`) with the rest of the region; the zones (`NOM.zones.json`) only say `"folder": "audio"`. Step by step, from the list to publishing: `SIMPLE_PROCEDURES.md` § 15 and § 16.
- **Cover and link** (1.12.26): two optional keys of the music, `poster` and `posterLink` (`link` up to 1.12.34); `posterFrame` (1.13.46) as for the radio (§ 5.19).
  - `poster`: an **image**, as a file name relative to the region folder, or as an `https://…` address, with its extension (`"poster": "pochette.jpg"`). The Sound window shows it as a cover (96 px at most, 128 on touch) when this music is the one speaking. Image not found: nothing is shown.
  - `link`: the address of a page (`https://…` or `hop://…`). A click on the cover, or Enter when it has focus, opens it in a new tab. Without `link`, the cover is not clickable.
  - Viewer: "Cover" and "Cover link" fields of the zone. By hand in `NOM.zones.json`: `"poster": "pochette.jpg", "link": "https://exemple.org/album"`. The keys are only written when filled in; `poster` and `link` only apply to `cast` and `audio` zones.
- **Durations in `playlist.json`** (1.14.12): `--audio-list` also writes, next to `tracks`, a **`durations`** array (seconds, in the same order as the tracks; `null` for a file whose length could not be read, with a warning naming them). They are read from the file (wav, flac, ogg, opus, mp3, m4a; no external tool). They are only used by the shared lists below. `--no-durations` leaves them out, and `--dry-run` shows them without writing. **Redo the list** after an addition, as before. The list shown by the command gives the length as `m:ss`.
- **Shared playlist and a DJ's live** (1.14.12 to 1.14.15): by default each visitor plays the list on his own, at his own pace. Two keys of the `audio` zone make it **shared**, played at the same place for everyone through the presence server's clock (§ 10.28): this needs a reachable presence server and durations in `playlist.json` (otherwise the zone plays as before, each on his own, with a message on the "Music" line).
  - **`sync`** (waiting list): `true` or `"first"`: the list starts at the **first visitor** who comes within range, then loops **without him**, whether visitors are there or not; a visitor who arrives later is at the same place as the others, within 1.5 s (the page re-aligns every second beyond 1.2 s of gap). `"dj"`: the list only starts when **the DJ starts it** ("Start the waiting list" below); silence and a "waiting for the DJ" line before. The ⏮ ⏭ buttons are hidden for a shared list.
  - **`live`** (the DJ's list): the name of a second folder (for example `"dj"`, with its sounds and its `playlist.json`, durations included, redone with `--audio-list` on **both** folders). It makes the zone shared (`sync` then defaults to `true`). **`"live": "https://MON-SITE/live/dj.mp3"`**: no folder, a remote file at a **fixed address** (see below). **`"live": true`**: neither folder nor fixed address, the DJ gives the address when starting.
  - **The live goes in front of the waiting list**: while it plays, it mutes, **in its zone**, the waiting list, the radio, the video screens and the other music zones (a visitor outside the zone hears no change; a visitor who unticked "Zone music" himself does not hear the live either). It plays **once**, at the clock position, then the waiting list resumes **where the clock puts it, as if nothing had interrupted it**. The "Music" line says "♪ LIVE: zone, track".
  - **Also heard by who was listening to the radio** (1.17.36): ticking the radio or the videos unticks the music, and that visitor did not hear the live. Now the Music box is ticked for the time of the live, then everything comes back. Two choices of the visitor are respected: unticking Music himself (no more live), or ticking the radio during the live (for that live only). And **who starts a music, a live or a screen with sound hears it**.
  - **Who the DJ is** (1.15.39): **one visitor per room, appointed**. The **creator** (whoever holds the **room key**, the same as for speaker mode and moderation, `visits-key ROOM`, § 10.3) appoints himself (**Me DJ**) or another visitor (**Designate DJ**), in the DJ window described below. The appointed DJ starts, pauses, stops, switches spotlights off, cuts radios and mutes the public's microphones **without a key**; **End DJ** (by the creator or by the DJ) removes him, and there is no DJ any more when he leaves the room or becomes a spectator. The creator also starts without being DJ, with his key. The key is never logged by the server, and 5 refused keys per minute and per address block the following attempts. None of this needs voice: it also works on a page served over http.
- **Starting the live from the page** (1.14.15): in the **DJ** window (or in the **DJ** section of the **Voice** window), the **"Music and video (DJ)"** block (present as soon as a music zone has `live` or `sync: "dj"`, or a video screen has `sync: "dj"`, even without a microphone) gives, for each zone, its state (stopped, running, paused) and:
  - the **room key** field (the same as speaker mode's, remembered in the browser);
  - the **"Remote file"** field (optional, see below);
  - **Start**: starts the live for all visitors (it first works out the folder's total length from `playlist.json`; **without durations, a message warns that visitors will not hear it**: a page only plays a live if every duration of its list is known, and the server stops it after 12 h at most anyway);
  - **Pause / Resume**: pauses the live for everyone (the position is frozen, the radio, screens and other music zones of the zone stay muted, the line says "♪ PAUSED"); on resume playback restarts from the frozen position, and the **end of the live is shifted** by the pause length; a paused live does not expire;
  - **Stop**: stops the live; the waiting list resumes at its clock position;
  - for a `sync: "dj"` zone: a single button (1.17.35), **Start the waiting list** or **Stop the waiting list** depending on the state; for a `sync: "dj"` video screen (§ 5.21): **Start the video** or **Stop the video**.
  - Errors, shown as a message: key refused (5 tries per minute and per IP), too many tries, too many lists in the room (64 at most), no live running (pause of a missing live), address refused, length unknown.
- **The DJ window** (1.15.39 to 1.15.43): the **DJ** button of the bar opens the **DJ** window. It only shows for the **appointed DJ** and for the **creator** (whoever's browser has kept the room key, typed once in the field of the Voice window (in speaker mode or, without voice, as long as no key is remembered), in the Visits window or in the Moderation window, § 10.3). From top to bottom:
  - the line **"DJ: me"**, **"DJ: NAME"** or **"No DJ"**;
  - for the **creator only**: the key field, **Me DJ** (if not already), **End DJ** (if there is a DJ) and, for each visible visitor, **Designate DJ**; the appointed DJ has no key and only sees **End DJ**;
  - for the DJ: the **"Mute the audience mics"** checkbox, like the speaker (same effect, § 10.28); the mute only holds if there is a speaker or a DJ in the room;
  - **"Spotlights (DJ)"**: one line per `light` zone (on / off) and the **Turn off** or **Turn on** button (§ 5.25); **"Radios (DJ)"**: one line per `cast` zone (plays / cut) and the **Cut the radio** or **Play the radio again** button (§ 5.19). The order applies to every visitor, without stream or live; **64 spotlights off and 64 radios cut at most** per room; when the last visitor leaves, the room forgets its switched-off spotlights and cut radios (everything is back on);
  - **"Music and video (DJ)"**: the block described above, or "No music zone live or waiting for the DJ in this region".
  - **Spotlight groups** (1.15.70): the spotlights of the same `group` (§ 5.25) take **one line**: "Group NAME: n / m on", the **Turn all off** button (as long as a spotlight of the group is on) or **Turn all on**, and a triangle that unfolds the group's spotlights (folded at the start). Spotlights with no group keep their own line.
  - **Setting a spotlight live** (1.17.23): the **Set** button, on the line of a spotlight or of a group, opens a separate window: color (eight shades, palette or `#rrggbb` code), strength (5 to 2000 %) and sweep (**Start**, **Stop**, speed from 0.1 to 50 m/s). Every visitor sees the change at once, including those who arrive later. Details in § 5.25.
  - **"Scenes"** (1.15.72): one **▶ Play** button per scene of the file `NOM.scenes.json` (see below); during a scene, its line says "NAME: line i / n" and its button becomes **■ Stop**.
  - **"OpenSim lights"** (1.15.85): if the region has a `NOM.lights.json` with lights or fullbright objects, a line "OpenSim lights (N): on / off" (1.15.101: N counts the lights and the pieces of fullbright objects found in the model) and a button that turns them off or on again **all at once**, for all visitors (§ 5.26);
  - **"Day and night"** (1.15.87, redone in 1.17.34): one button sets the opposite of what you see, **Set day** or **Set night**, for all visitors; **Free** gives each one his own setting back (§ 5.27). Day can also be imposed in a region that opens at night. The line only exists if the DJ window already exists for the region (spotlights, OAR lights, radios or DJ music).
  The collapsible **DJ** section of the Voice window repeats the same blocks (also reserved for the DJ and the creator).
- **Live from a remote file** (1.14.15): for an "on demand" track the DJ renews without touching the region, he puts a sound file on his hosting (for example `https://MON-SITE/live/dj.mp3`) and **rename or replace** it whenever he wants another track. In the zone, `"live": true`. When starting, he writes the address in "Remote file"; his page **reads the file's length** (to set the end of the live) and sends it with the address, which the server passes to everyone (`http://` or `https://` address only, 600 characters at most, refused otherwise, **never truncated**). Visitors play it at the **clock position**: one live, at the same place. The server adds a **version** (the start time) which the page appends to the address (`?v=…`): renaming or replacing the file then **starting again** gives a fresh file, without the browser cache; resuming after a pause does not change the version. The file must be **on web hosting** that visitors can reach (no server at the DJ's is needed); an `https` page refuses an `http` address; and the host must allow the file to be read from another page (reading the **length** may need more than plain playback, depending on the host: otherwise "Cannot read the remote file's length" and the live does not start). **Not tried**: a real remote host, mp3.
- **Fixed address in the zone** (1.14.17): to "play a track here and there, then go back to the waiting list", the simplest is `"live": "https://MON-SITE/live/dj.mp3"` in the zone (`http://` or `https://`, 600 characters at most; the Voice window's "Remote file" field shows it as a hint). To change track, the DJ **replaces the file under the same name**, then clicks **Start** without retyping anything: his page re-reads the **length of the file as it is at that moment** and gives it to the server, the live plays **once** to the end of the file, then the waiting list resumes at its clock position. The "Remote file" field can still be used to play another file, that one time.
- **In the viewer** (1.14.17): a Music zone's card has three fields besides the folder: **"Shared list"** (no / yes from the first visitor / yes when the DJ starts it: `sync`), **"DJ live: folder, or https address of a file"** (`live`) and the box **"Live: the DJ gives the file address when starting"** (`live: true`). A folder name containing `:` or an address that is not `http(s)://` is dropped.
- **Control desk: chain tracks without clicking** (1.14.18): `tools/regie.py` plays the tracks of a **local folder** one after the other, as the live of a `"live": true` zone. For each track (alphabetical order, numbers counted as numbers): it **copies** the file into the site's folder (`--publish`) under a name that **alternates** (`dj-a.mp3`, `dj-b.mp3`, `dj-a.mp3`...: a file is never replaced while it is playing), tells the presence server, with the **room key**, to start the live with the address (`--url-base`) and the **length read from the file**, then waits for the end of the track minus `--overlap` seconds (1 by default: the next one starts a little before the end, which limits the gap and cuts the very end of the previous one). Once the last track is over, the live stops by itself and the waiting list resumes; **Ctrl+C** stops the live. It follows the DJ: if he **pauses** the live in the Voice window, it waits and shifts the rest as the server does on resume; if he clicks **Stop** (or starts something else), it stops. **If the DJ already has a live running** in the zone (his folder list), the desk **sets it aside** (1.14.19): it is frozen in pause at its position while the desk plays its tracks, then, at the end (or on Ctrl+C), it **comes back in pause**, where it was, and the DJ only has to click **Resume** (like after a pause to speak into the mic); if he clicks **Stop** during the desk, everything is cleared. `--remplacer` keeps the old behaviour: the desk takes the live's place, stops it at the end, and the waiting list resumes. Example: `python regie.py --server ws://127.0.0.1:8765 --room SALON --zone scene --dir "C:\Musique\live" --publish "C:\Sites\region\live" --url-base https://MON-SITE/region/live`; `--key CLE` (otherwise the `WEB3D_KEY` variable, otherwise the key is asked for without being shown; it is never written), `--loop` (start again), `--from N` (start at track N), `--dry-run` (shows the list, lengths and addresses, copies nothing, does not connect), `--remplacer` (see above). You need `pip install websockets` and `glb2html.py` next to it (or in `../dist`) to read the lengths (wav, flac, ogg, opus, mp3, m4a). The DJ's voice (speaker mode) is done separately in the Voice window: the desk does not touch it. **This is not a continuous stream**: a small gap remains between two tracks (the time for browsers to load the next one), no crossfade, no voice mixed into the track; for a continuous stream, see the radio (§ 5.19, Icecast with Liquidsoap). Tried: `tests/regie.py` (real presence server, three tracks, alternating names, lengths, wrong key, `--from`, errors, Ctrl+C, following the DJ's pause, the DJ's live set aside then put back in pause, `--remplacer`). **Not tried**: a real remote host (copying into a site folder is enough, no SFTP), Windows, mp3 in a browser.
- **Control desk: commands without tracks** (1.15.45): `tools/regie.py` also sends the orders of the DJ window, with the room key, **without a track folder or `--zone`**: `--cmd "..."` (repeatable), `--scenario FICHIER` (one command per line, `#` for a comment) or `--interactif` (commands typed at the keyboard; `help`, `quit`). Zone names are those of the site's zones. Commands: `light ZONE on|off` (spotlight on / off), `radio ZONE on|off` (radio without stream: `on` puts it back, `off` cuts it), `perm ZONE start|stop` (waiting list of a music zone, or shared video screen), `live ZONE pause|resume|stop` (running live of a music zone), `mute on|off` (`on` mutes the audience mics, `off` gives them back; there must be a speaker or a DJ in the room) and `wait SECONDES` (pause in a scenario). A scenario **stops at the first error** and names the line; with `--interactif`, the error is shown and you carry on. Examples: `python regie.py --server ws://127.0.0.1:8765 --room SALON --cmd "light projo1 off" --cmd "perm ecran start"`; `python regie.py --server ws://127.0.0.1:8765 --room SALON --scenario spectacle.txt`. Tried: `tests/regie_commandes.py`.
- **Control desk: spotlights by group or by list** (1.15.71): `light @GROUPE on|off` (the group of the `group` key, § 5.25) or `light Z1,Z2 on|off` (a list with no space); 64 spotlights at most per order. For a group, `--zones NOM.zones.json` (file or `http(s)://` address) says where to read the groups. An unknown group, `@GROUPE` without `--zones`, a group for a radio or `--zones` outside the commands mode are refused before any connection; `--dry-run` shows the spotlights of each group. Example: `python regie.py --server ws://127.0.0.1:8765 --room SALON --zones region.zones.json --cmd "light @plateau off"`. A presence server 1.15.70 or later is needed. Tried: `tests/regie_commandes.py` (part 7).
- **Control desk and scenes: color, strength, sweep** (1.17.26): `light CIBLE color red strength 200 sweep on speed 3` (one setting or several; `CIBLE`, the target, is a zone, `Z1,Z2` or `@GROUPE`) and `light CIBLE reset`, which gives back the creator's settings. `sweep` takes `on`, `off` or `reset` (the creator's movement alone). Allowed values: `DJ_TUTORIAL.md` § 7.2. In the control desk, `sweep` and `speed` need `--zones`. Presence server 1.17.23 or later; 1.17.26 for `sweep reset`, which an older server ignores. Tried: `tests/scenes_reglages.py`.
- **Control desk: the OAR's lights and night** (1.15.85, 1.15.87): `light @os on|off` turns all the OAR's lights (`NOM.lights.json`) on or off; `night on|off` (or `nuit`) imposes night on everyone (`on`) or gives the day back to each one's choice (`off`). Neither needs `--zones`; the group name `os` is reserved. Both commands also work in scenes. Example: `python regie.py --server ws://127.0.0.1:8765 --room SALON --cmd "night on" --cmd "light @os on"`. Tried: `tests/lumieres_page.py`, `tests/nuit.py`.
- **Control desk in a window** (1.17.10): `python regie_gui.py` (in `tools/`) does the same with buttons: lights and sounds with their state, tracks of a folder (pause, next, loop), scenarios. The region is chosen by its folder; the room key is never saved, the folders and the web address are (`.web3d_regie.json`, in the home folder). Instructions: `DJ_TUTORIAL.md` § 7.3.
- **DJ scenes** (1.15.72): `NOM.scenes.json`, next to `NOM.zones.json` (page with a shared shell), is a list `[{"name": "...", "do": ["light @plateau off", ...]}]`: 32 scenes of 200 commands at most, name of 40 characters. The commands are those of the control desk (`light`, `radio`, `perm`, `live`, `mute`, `wait`, with `@GROUPE` and `Z1,Z2`); a `#` starts a comment. The DJ window (DJ or creator) has a **"Scenes"** section: one **▶ Play** button per scene; while it plays, its line says "NAME: line i / n", its button becomes **■ Stop** and the others are disabled. The commands leave the page 0.35 s apart; closing the page stops the scene; a command that cannot be sent (no connection, `mute` without voice) stops it and says so. A badly written scene (command not understood, zone missing or of another type, unknown group, nothing to play) is marked "(error)" and disabled, the button's tooltip gives the faulty line. The file is read **when the DJ window is opened** only (read again at each opening, except during a scene): a visitor never asks for it; a stand-alone page has no scenes. The presence server does not change (groups need 1.15.70). Tried: `tests/scenes_dj.py` (modular page, two tabs, real server). **Not tried**: Windows, Edge. Step by step: `DJ_TUTORIAL.md`, "Quick start".
- **Demonstration mode** (1.17.35; replaces `djSolo` of 1.17.33): with `"djDemo": true` in `NOM.config.json` and the `--dj-demo SALON` option of the presence server, **any visitor can become the DJ, one at a time, and everyone sees his effects**: lights, day and night, screens, music, radios, scenes. First come, first served: opening the DJ window takes the place, closing it gives it back. After 2 minutes without a command, another one can take it; after 5 minutes, the hall goes back to the creator's settings. The visitor has **no moderation, no microphones, no key, no right over the objects**, and cannot give the address of a live. A real DJ goes first. The option is on the server side so that a visitor cannot grant it to himself elsewhere; several rooms: `--dj-demo concert,scene`. Without this option, or without a presence server, each one tries for himself only. The **creator** of a page without a server also has all these commands, for himself. Tried: `tests/dj_demo.py`, `tests/dj_seul.py`.
- **Ducking while the speaker talks** (1.14.15): when a **speaker** (speaker mode, § 10.28) talks, zone music drops to **30%** of its volume, then comes back when he stops; this covers the DJ's voice if he took the floor. **Not tried** with a real voice (the ducking function is; its WebRTC trigger is not).
- **Limits**: one live at a time per zone; mp3, Windows and Edge not tried for synchronized playback.
- **Tried**: `tests/audio_durees.py`, `tests/presence_sync.py`, `tests/presence_sync_dj.py`, `tests/audio_sync_page.py`, `tests/audio_dj_page.py` (shared lists and the DJ's live, two Chromium tabs with the real presence server, wav sounds); `tests/zone_audio.py` (`--audio-list` command, page in Chromium with one-second WAV tracks: order, loop, volume, resume, skipped track, missing / empty / unreadable lists, exclusion with the radio; viewer with a simulated folder, same order as the command).
  - **Not tried**: playing real mp3 files (the test Chromium has no mp3 decoder), the real folder picker on Windows and Edge, Firefox and Safari, a tiled region, a folder of several hundred tracks.

### 5.21 Video screen on a wall (`video`, 1.12.7 to 1.12.14)

A zone of type `video` is a **screen laid on a wall**, like an "image" picture (§ 5.11), whose picture is a **video** (mp4, webm, m4v, ogv). **Since 1.13.7**, a screen that is **seen** (in the camera's field of view, closer than `zoneInfoDist`, 150 m by default) loads the start of its file and shows its **first image**, paused, with the proportions of the video, instead of a dark box; a screen behind the visitor or out of view downloads nothing. Before 1.13.7, nothing was downloaded until within range.

- **Placing**: in the viewer, type "Video (screen on a wall)", then click on the wall.
  - Fields: "File or address of the video" (`video`), width (`w`, 2.4 m by default), height (`h`, **0 = from the video's aspect ratio**), "Range" (`radius`, 20 m by default, 0.5 to **200 m**), "Screen sound" (`sound`), "Video folder" (`videoFolder`, see below).
  - No `mesh` and no cone. Since 1.12.42 a screen can carry an **action** (link, portal or command, see "Screen action" below); without an action, there is nothing to click except the screen itself.
  - **In the viewer the screen is a panel carrying the file name: the video does not play there** (and the viewer opened as a local file, without a server, does not load the video: it needs a page served over `http`).
- **Shared screen** (`sync`, 1.15.44): by default, each visitor sees the screen at his own pace. With **`sync`**, everyone sees **the same video at the same place**, thanks to the presence server's time (the same clock as a music zone's waiting list, § 5.20): `true` or `"first"`: the screen starts at the **first visitor** who comes within range and **loops** for everyone; `"dj"`: the screen stays waiting (stopped) until the **DJ** clicks **Start the video** in the DJ window (§ 5.20), and **Stop the video** stops it and goes back to the first picture (1.17.32): a black first picture gives a screen that is off. In the viewer: the **"Shared screen (same picture for everyone)"** field (no / yes, from the first visitor / yes, when the DJ starts it).
  - **Durations needed**: every track of the list must have its duration in `playlist.json` (redo `--video-list`, which writes it for mp4, m4v and webm, or the viewer's "Update the list (playlist.json)" button, which measures the files). For **a single video**, the page reads the duration from the file. Without durations, or without a presence server, a `true` / `"first"` screen plays as before, each visitor on his own; a `"dj"` screen stays stopped.
  - **On a shared screen**, a click does not pause and the track bar does not change track: the position comes from the clock. The page resyncs every second when the gap exceeds 1.2 s. Sound follows the usual rule (`sound`, only one screen speaks, § 5.22).
  - **Limits**: 64 running lists at most per room (waiting lists, lives and screens together). Tried: `tests/zone_video_dj.py`.
- **The file** is looked up like an image's: a name without extension (`clip`) gives `medias/clip.mp4`, `.webm`, `.m4v`, `.ogv`, then the region folder; with an extension, as is in `medias` then in the folder (a name without extension does not try `.mkv`; with its extension, `.mkv` clips played online in Firefox, tried by Klaatou on 22/11/2026, other browsers not tried); an `https://` address or a `/…` path as is (another site must allow CORS, otherwise WebGL refuses the texture; not tried).
  - `javascript:`, `data:` and `blob:` are refused.
  - Missing file: the screen disappears and the console says so.
- **Playback**: within range **and** in the camera's field of view, the video plays in a loop, **muted**; one second after turning away or leaving the range, or if the tab is hidden, it pauses.
  - **At most 8 screens play at once** (the closest).
  - **Preview** (1.13.7): only the start of the file (`preload="metadata"`), 4 loads at a time at most; playback loads the rest. When moving away, the screen stays on the current image.
  - If the system asks for reduced motion (`prefers-reduced-motion`), only the first frame is shown.
  - **Distance is measured from the visitor** (eye height) while walking, from the camera outside walk mode; the field of view is always measured from the camera.
  - A screen is not a "near zone": no "click or E" prompt.
- **Click = pause / play**: a click on a playing screen stops it, another restarts it. The stop lasts while the visitor stays within range (leaving and coming back restarts it by itself; turning away does not cancel it). The click triggers no zone action and sends nothing to presence. The tooltip on hover says so.
- **Click out of range** (1.13.7): a click on a screen that is seen but out of range **starts** it, **without sound** (sound stays reserved to the range), as long as it stays in view; a second click stops it; once out of view (one second of grace), it stops and only starts again with a new click. On entering the range, it plays as usual.
- **Sound**: `sound: true` (field "Screen sound").
  - **Only one screen speaks**: among the playing screens with sound, the one closest to the visitor; the others play, muted.
  - Volume = `(1 - distance / range)` x the **radio / music volume** of the Sound window (§ 7.66), at least 5 % of that level.
  - The sound follows the Sound setting ("Sounds" box) and only starts after a first click or key press in the page.
  - **If the browser refuses the sound anyway** (`NotAllowedError` error), the screen plays muted and the sound is retried 5 seconds later; a track change no longer cuts the sound (1.12.14).
  - **Since 1.12.21**, a screen with sound no longer mixes with the radio or the music of the zones: only one source speaks (§ 5.22).
  - The real refusal by Edge is not tried here.
- **A list of videos** (`videoFolder` or `tracks`, with `"video": ""`): like music (§ 5.20).
  - `tracks` is the list written in the zone (names relative to the region or `http(s)://` addresses, 500 at most, entered by hand); without it, the list is the file `<folder>/playlist.json` (`{"tracks": [...]}` or an array of names), looked up in `medias/<folder>/` then `<folder>/`.
  - With a file in `video`, it wins (one single file).
  - The tracks follow one another in order and start again at the first after the last; **a list of one single track loops**.
  - Each track has its own aspect ratio (the screen adapts if `h` is 0).
  - An unreadable track is skipped; if none can be read, or if the list is empty, the screen disappears.
- **Making `playlist.json`**: `python glb2html.py --video-list "CHEMIN\NOM\videos"` (mp4, webm, m4v, ogv; alphabetical order, numbers compared as numbers; `--dry-run` shows without writing; a folder without videos gives an empty list and says so), or the **"Update the list (playlist.json)"** button of the sheet (Edge or Chrome; same mechanism as for audio, § 5.20).
  - To be redone after each addition, removal or renaming.
- **Track bar** (1.12.13): under a screen that has **several tracks**, a black bar as wide as the screen shows "2/4 name" and three drawn icons: previous, pause / play (the icon follows the state), next.
  - It is **retractable**: visible when the mouse is over the screen or the bar, when the walk crosshair (captured pointer) is on the screen, and 3 seconds after each click or track change.
  - A click on the text of the bar does nothing.
  - A screen with one file or one single track has no bar (unless it carries a link, see below): a click on the screen stays pause / play.
- **Screen action** (1.12.42): the video **shows what the action opens**. One action per screen: `link`, `portal` or `ha` (`radio` and `music` are refused on a screen, as on an object of the model).
  - **Placing**: in the screen's form, the **"Screen action"** menu (none, link, portal, command) shows the fields of the chosen action (address, target arrival, confirmation, floating window) and, for a portal or a command, **"Trigger distance (m)"** (`actionRadius`).
  - **Link** (`link`): the **title** becomes a clickable segment of the bar under the screen, underlined and followed by a drawn arrow (never colour alone). Title = the zone's `label`, otherwise the video name. The bar also exists for a single video (the title, without the three icons); with a list, the "2/4" counter stays in front of the title and the three icons do not change. `frame: true` opens the page in the floating window (§ 5.7.1). A click on the image is still pause / play.
  - **Portal and command** (`portal`, `ha`): the action starts **when walking up to the screen**, within `actionRadius` (2 m by default, 0.5 to 50), in the same height band as pictures. The E key stays inactive on a screen. `radius` keeps its meaning: the playing range. With `confirm`, the command asks for confirmation.
  - A missing video file hides the screen but does not remove the action. `trigger` and `cone` are ignored and reported, and so is `actionRadius` with a link; a screen never has a cone.
- **Radio and music in the overview** (1.12.11): outside walk mode (overview, before walking), the radio and the music of zones play when the **camera** is within range (3D distance, height counts), like video screens and images; the "Radio" / "Music" line gives the camera's distance.
  - In orbit the camera is often high and far: a 20 m zone is then rarely within range.
  - Outside walk mode there is no prompt and no entering a zone.
- **Not playing?** The **Video** line of the Diagnostic ("Copy the diagnostic", key I) gives, per screen, the zone, the target, the file read and the state: "not loaded yet", "ready, paused", "playing", "stopped by a click", "failed (file not found or unreadable)", with "track N/total: name" for a list and "sound N %" or "sound requested but muted" (Sound setting off, no click yet, or a closer screen is speaking).
- **Putting it online**: copy the videos (and `playlist.json`) with the rest of the region; the zones only say the name, or `"folder": "videos"`. Step by step: `SIMPLE_PROCEDURES.md` § 17.
- **Tried**: `tests/zone_video.py` (JavaScript = Python cleaning, since 1.13.7 first image out of range (paused, proportions, drawn on screen, nothing requested for a screen out of view) and click out of range (start without sound, second click, stop out of view), muted looping playback, pause when turning away and moving away, cap of 8, texture really drawn, reduced motion, sound before start, only one screen speaks) and `tests/zone_video_liste.py` (lists, order, skipped track, bar, icons, 3 s delay).
  - **Not tried**: the network volume of the preview on a large real file, Edge without hardware acceleration, the real refusal of playback with sound under Edge, large files, a server without CORS, touch, a test with two real screens.
  - **Since 1.12.42**: `tests/zone_video_liste.py` (link title of a single video and of a list, click on the title), `tests/zones_unifiees.py` (screen with a portal: teleports within `actionRadius`, not at the playing range) and `tests/editeur_video_action.py` (viewer form). Since 1.12.43, `zone_video.py` and `zone_video_liste.py` look for ffmpeg in the PATH, then in `tests/ffmpeg.chemin.txt` (`DEVELOPMENT.md`).

### 5.22 One sound source at a time, mute button and N key (1.12.21)

Before 1.12.21, the radio, the music and the sound of a video screen could speak at the same time. All three now go through **one arbitration** in the page, and a floating window that loads a page (YouTube for example) leaves them silent.

- **Who speaks**: among the radio, the music and the playing screens with sound (in range and, for a screen, in the camera's field of view), the source **nearest in metres** to the visitor; on a tie, the radio, then the music, then the video. Outside walk mode, the camera replaces the visitor (§ 5.21). When you turn your back on the screen, it no longer speaks and the radio resumes.
  - **A visitor gesture** wins over distance: choosing a radio stream, going to the next or previous music track, or **clicking a screen** (play or the tracks of its bar) makes that source the priority as long as its zone stays in range. If its box was unticked, it is ticked. **This priority is cleared when a screen with sound comes into view** (you approach it, you turn towards it): it then goes ahead, as at the start (1.12.25).
  - The sources that do not speak are **stopped**, but their line stays displayed with "(another source is speaking)", and so do the radio stream choice and the ⏮ ⏭ buttons of the music: using them gives the floor back.
  - **A silent source does not count** (1.17.33): a radio cut by the DJ, or a `"sync": "dj"` list he has not started, leaves the floor to the others. Choosing a stream of a radio that is cut says why it is silent; in a trial for oneself only (`djDemo` without a server), the radio comes back.
  - **Radio faster to start** (1.17.35): on a heavy page, the browser put the frames before the stream, and the sound came very late. During the connection, the page slows the picture down for a short moment.
  - **Video screens keep playing, muted**; only the sound is arbitrated (§ 5.21).
- **Boxes** (Settings and the State and Sound windows): "Zone radio", "Zone music" and the new "**Zone videos**" (ticked at the start). **Ticking one unticks the other two**, everywhere; with all three ticked (start), the rule above applies; with a single one ticked, only that one speaks. The "Sounds" box of Settings and the volume of the Sound window apply to all three.
- **Sound window**: a **"♪ Video: NAME (distance / range)"** line appears when a screen with sound plays and speaks, with its box; the window title then says "Video".
- **Mute button and N key**: a crossed speaker button (left of the volume, Sound window; black background while muted) and the **N** key mute or restore the radio, the music and the screen sounds at once. The boxes and the volume do not change; the mute lasts until the next press or a page reload. A message at the bottom of the page confirms it.
- **Floating window** (`frame` option of a link, § 5.7.1): while it holds a **YouTube** page, the radio, the music and the screen sounds are silent (their line says "sound muted: N key or floating window"), because the sound of a YouTube video in the window cannot be muted by the page; they come back when it closes, or as soon as the visitor makes a **gesture on a source** (ticking its box, choosing a stream, skipping a track, clicking a screen): the page cannot stop the YouTube player, which keeps playing at the same time (up to the visitor to pause it). **Any other page does not change the sound of the page** (1.12.22). **Exception (1.13.59)**: the window opened by the **stream address** of the Sound window (see § 5.19) plays that stream: the page radio is silent while it is open, and a gesture on a source (choosing a stream, for instance) closes it, otherwise the stream would play twice.
  - Not tried: pausing a YouTube video of the window from the page (the player API is not used).
- **Tried**: `tests/arbitrage_son.py` (nearest, gesture priority, exclusive boxes, Video line, mute by key and by button, floating window); the screen gain is simulated there (its range is tested by `zone_video.py`). **Not tried**: two real screens with sound and a real radio together, a real YouTube, touch.

### 5.23 3D model placed on its own (`model`, 1.12.39 and 1.12.40)

A `model` zone places a **separate `.glb` file** (a radio set, a statue, a piece of furniture) in the region, with its own position, rotation and size, without touching the region's model.

- **Placing**: in the viewer, type "3D model (separate .glb file)", then click where you want it.
  - Fields: "Model file (.glb)" (`model`), "Size (1 = as is)" (`scale`, 0.01 to 100), "Tilt forward / back (degrees)" (`pitch`) and "Tilt sideways (degrees)" (`roll`) in degrees in the viewer and in radians in the file, like `yaw`, and "Solid (cannot be walked through)" (`solid`).
  - `x`, `y`, `z` (or `pos`) are the **origin of the `.glb`**.
  - The "Model file" field also exists in the link, portal, command, radio and music forms: the model carries the action there.
- **The file** is looked for like a picture: relative to the region folder, or a full address. Not found or unreadable: nothing is placed and the console writes a warning (no error). Page opened from the disk (`file://`): the browser refuses to read it, as for track lists.
  - **In the viewer (1.13.12)**, the model is read from the **region folder** that you pick with the "Choose the region folder (model preview)" button of the form (Edge or Chrome, as for pictures): the file in the folder comes before one that would be next to `glb-viewer.html`, a subfolder is accepted, and the choice is remembered. With no folder chosen, the viewer looks for the model next to `glb-viewer.html` (viewer served over http). Model not found: the zone is placed anyway and exported correctly, only the model does not show in the viewer.
- **Decoration or action carrier**:
  - `model` alone is a **decoration**: no radius, no marker, no name (`radius`, `showName` and `cone` are reported as ignored).
  - With `link`, `portal`, `ha`, `radio` or `music`, it **carries the action**: clickable like a picture, cone if `cone` is true, trigger by walking (`trigger`). Example: a radio set placed on a radio zone.
  - **Since 1.12.40**, the model of a radio or of music is clickable: it opens or closes the Sound window, only within range, like the cone. `link`, `portal` and `ha` triggered by walking (`enter`) stay without a click.
- **Solid**: with `solid: true`, the model's triangles are added to the walking collision grid (floor and walls) and its objects to the teleport (double click) and click-occlusion rays. Without `solid`, the model can be walked through. The landing marker and the viewer's zone placement ignore the model.
- **Loading on demand**: a model loads when the visitor (the camera outside walk mode) is within `modelLazy` meters of its zone.

| Option | Config | Effect |
| --- | --- | --- |
| `--model-lazy M` | `modelLazy` | loading distance, 0 to 500 m, **150 by default**. `0`: all models are loaded at start, with no cap. Otherwise **at most 16 models** at the same time (the farthest is released) and 2 loads at a time. In the viewer, everything loads; the "Loading distance of zone models" slider, in the "Walk (avatar height)" section, only sets the `modelLazy` value of the exported script and zip (1.13.29). `glb2html.py --update --model-lazy 60` applies it to an already published page (§ 9.3) |

- **Measurement** (sandbox, software Chromium, local server: an **estimate** for a real network): 30 models of 20 KB, 0.8 MB and 9 MB, 8 of them close. On demand: 6 loaded in 1.8 s, 42 MB of JavaScript memory. With `--model-lazy 0`: 30 loaded in 20 s, 110 to 130 MB. The page is ready in 0.4 s in both cases.
- **Tried**: `tests/zone_model.py` (loading, size, cap of 16, `pitch`, `roll`, `pos` position, model 1 km away not loaded, missing file, click on a model with a link, click on the model of a radio and of music, `solid` stopping the visitor and the model without `solid` not stopping them, `--model-lazy 0`, viewer).
  - **Not tried**: a `.glb` of several MB on a real network, `solid` on a real building, Edge, touch (click on a model).
- Key reference: `REFERENCE_JSON.md` § 11.4.

### 5.24 Slideshow on a picture (`image` with `imageFolder`, 1.13.42)

An `image` picture can **cycle through the images of a folder**, at the same pace and in the same order for every visitor. It is an ordinary picture (§ 5.11: `w`, `h`, `link`, `radius`...) whose image is replaced by a folder.

- **Writing the zone** (in `zones.json`, file format; the viewer has no fields for this yet, but it keeps these keys when it saves):

```json
{ "id": "diapo", "image": "", "imageFolder": "1", "x": 0, "y": 3, "z": -4.98, "w": 3, "every": 8, "fade": 1, "shuffle": false }
```

  `"image": ""` is required (without the `image` key the zone has nothing to show and is ignored). `imageFolder` is a subfolder of the region, looked for in `medias/` and then next to the `.glb`, like the music and video folders (§ 5.20, § 5.21).
- **List of images**: the `tracks` key (file names, 500 at most) if it is written, otherwise the file `DOSSIER/diaporama.json` (`{ "tracks": [ "1-a.jpg", "2-b.png" ] }` or a plain array of names). A hosted site cannot list a folder: the list is a file. To make it: `python glb2html.py --image-list "CHEMIN\DOSSIER"` (with `--dry-run`: shows without writing) puts the images of the folder (jpg, jpeg, png, webp, gif, avif; not subfolders) in alphabetical order, numbers compared as numbers (`2-a` before `10-b`). Run it again when an image is added or removed.
- **Settings**: `every` = duration of one image in seconds (8 by default; 1 to 3600); `fade` = duration of the cross-fade at the end of an image, in seconds (1 by default; 0 to 30, never more than `every`; 0 = hard cut); `shuffle` set to `true` = shuffled order (`false` by default: the order of the list). These keys are written in the zone only if they differ from these values.
- **Same image for everyone**: the page works out the image shown from the UTC clock of the visitor's computer: number = integer part of (time ÷ `every`), modulo the number of images. No server, no position, no exchange: two visitors, wherever they are in the region, see the same image at the same instant, and a visitor who arrives midway lands on the current image. **Limit**: the difference between two clocks shows up as it is (a clock set 3 s fast shows the next image 3 s early); with automatic time setting, the difference is about a second. `shuffle` gives everyone the same order: it depends only on the `id` of the zone and on the number of images (changing either changes the order).
- **Loading**: only the current image and the next one are loaded (the others are freed from memory); a picture outside the camera's field does nothing and catches up with the time as soon as it is looked at. The current image shows as soon as it is read; until then the picture stays invisible. A missing image is skipped (the picture keeps the previous one).
- **Shapes**: each image keeps its aspect (with `h` = 0 the height follows the current image, the width `w` stays fixed). Transparent PNGs are handled as in § 5.11; during the fade, the next image appears over the current one (with a transparent PNG, one shows through the other). With the system's "reduced motion" setting, there is no fade.
- **Caption**: the text after the first `-` of the file name of the current image (`1-Soleil_couchant.jpg` gives "Soleil couchant"). No `NOM.txt` text file in a slideshow.
- **Limits**: GIFs are shown still there (first frame); no link of its own for each image (the picture's `link` is for the whole slideshow); no preview from the folder chosen in the editor (the list is read from the site); the `diaporama.json` list does not update itself.
- **Diagnostics**: "Copy the diagnostic" (§ 7.53) gives the zone, the current file and the caption.
- **Tried**: `tests/image_diaporama.py` (six plain images, driven clock: the image of each of the six slots and the return to the first for two visitors standing differently; fade at mid-way; shuffled order the same for both; only two images requested at start; caption; `--image-list`), `zones_unifiees.py` and `zone_video_liste.py` (same keys in Python and in JavaScript).
- **Not tried**: a real network, Edge, truly shifted clocks, several slideshows at once far away, images of several MB.

### 5.25 Spotlight: a light aimed at a point (`light`, 1.15.8 to 1.15.13)

A `light` zone places a **spotlight** in the region: a cone of light that starts at the zone position (`x`, `y`, `z`, or `pos`) and lights what it aims at.

- **What it does**: a spotlight alone, with no action (a `light` zone with a link, portal, command, radio or music is refused). No radius, no displayed name, no portal cone.
- **Settings** (zone keys, `REFERENCE_JSON.md` § 11.4):
  - `color`: colour of the light, `#rrggbb` (white by default);
  - `intensity`: from 0.05 to 20, **1** by default; 1 is weak, 3 is sharp;
  - `range`: range in meters **from the spotlight**, from 1 to 200, 20 by default. Beyond it nothing is lit: if the aim point is further than the range, it stays dark. It is not a distance to the visitor;
  - `angle`: half-angle of the beam in degrees, from 5 to 89, 35 by default;
  - `aim`: fixed aim point `[x, y, z]`; without it the spotlight aims 1 m below itself.
- **Base lighting: `--ambient`** (key `ambient`, from 0 to 1, **1** by default = as before). Below 1 the whole region gets darker, which makes the spotlights stand out: without it a spotlight hardly shows in full daylight. Example: `"ambient": 0.3` in `NOM.config.json`, or `--ambient 0.3`.
- **Eight spotlights** are on at a time (1.17.27; four before): the eight nearest to the visitor (to the camera outside walk mode). The `maxSpots` key of `NOM.config.json` ("Zones" mode, **Lights…**, § 7.77) sets the starting number of the region (`"maxSpots": 12`, 16 at most); the visitor changes it in **Settings**, **Spotlights together**. Light rendering brings it back to 4. A small graphics card may accept fewer. A region with fewer spotlights creates no more of them. A region with more spotlights on than the chosen number says so to the DJ, in the DJ window. The others are off and come on again when you get closer. The set of lights is fixed: changing the number of lights would make the browser recompile every material, which freezes the image.
- **Visible beams** (1.17.30): the beam of each spotlight shows in the air, as with smoke. It has its color, follows its **strength** and its sweep, and stops a little after the aimed point (at the range, with no aimed point). It stands out at night or with a low `--ambient`; in daylight, almost nothing of it remains. The **Spotlight beams** slider in **Settings** sets the effect, from 0 (none) to 200 %; the `beams` key of `NOM.config.json` gives the starting value of the region (from 0 to 2, 1 by default): "Zones" mode, **Lights…** (§ 7.77). A single spotlight: its `beam` key, from 0 to 2, **Visible beam** in its **Settings**. Light rendering turns them off. Since 1.17.31, the beam starts from the face of the spotlight, which shines in its color when it is on, and a wall stops it. Tried: `tests/faisceaux.py`.
- **Walls** (1.17.31): a wall, a floor or a roof stops the light of the spotlight and its beam, as for the lamps of the OAR (§ 5.26); furniture, foliage or a window lets them through. Same box in **Settings**, **"Walls that stop the light of lamps and spotlights"**. A spotlight placed **inside** a wall or behind it therefore no longer lights the room: move it forward. Tried: `tests/faisceaux_murs.py`.
- **Halo** (1.17.32): a spotlight that aims at the camera dazzles it with a halo of its color. It follows its strength and the beam setting, fades when you leave the beam, and a wall stops it.
- **Sweep** (`sweep`, `speed`, `loop`): the source stays fixed and the **aim point moves**:
  - `sweep`: 2 to 64 `[x, y, z]` points (invalid points and those beyond 64 are ignored; fewer than 2 valid points: no sweep). With a sweep, `aim` is no longer used;
  - `speed`: speed of the aim point in meters per second, from 0.05 to 50, 2 by default;
  - `loop`: `"pingpong"` (default): back and forth; `"cycle"`: from the last point back to the first;
  - **same sweep for everyone**: the position is computed with the presence server's clock when the page is connected to it (two visitors then see the same aim point at the same moment), otherwise with the `Date.now()` clock of the visitor's computer (give or take their clocks);
  - **cost**: the aim point is updated at most 30 times a second, and only for lit spotlights and for visible bodies within `zoneInfoDist` meters. A far or switched-off sweep does not force continuous drawing.
- **Spotlight body**: a small dark grey cylinder (light outline) at the origin of the light, its front face turned towards the aim point; it follows the aim point during a sweep. Its size follows the intensity: the area of the front face is proportional to the intensity (radius 0.08 m × square root of the intensity, at least 0.04 m). It does not take the colour of the light. The **"Spotlight bodies"** box in **Settings** (ticked by default, remembered by the browser) shows or hides it; it exists only if the region has spotlights (checked when Settings is opened). The T key does not concern it. In the zone editor it is always shown.
- **Light rendering**: spotlights make every frame heavier, so they are **off by default in light rendering**. The **"Lights"** box of the Quality box ("Spotlights" before 1.15.101; ticked outside light rendering, unticked in light rendering) turns them on or off in both cases, with the OAR's lights (§ 5.26); it exists only if the region has spotlights, OAR lights or fullbright objects. Ticking or unticking "Light rendering" puts the box back to the value of the chosen mode. The choice is remembered by the browser (§ 7.45).
- **Group** (`group`, 1.15.70): spotlights that carry the same `group` key (lowercase letters, digits, `-` and `_`, 40 characters at most) form a group, which the DJ turns on or off **with a single click** (DJ window, § 5.20) and which the control desk and the DJ scenes name `@GROUPE`. A group order aims at 64 spotlights at most; a group that would exceed 64 spotlights turned off in the room is refused as a whole. A presence server 1.15.70 or later is needed: an older server ignores the group order without saying anything. In the viewer: "Group" field of the spotlight's sheet. Tried: `tests/projecteurs_groupe.py`, `tests/zone_light.py`.
- **Live settings** (1.17.23), by the creator or the designated DJ, with the **Set** button of the DJ window (§ 5.20):
  - the color and strength given replace those of the zone; the rest (place, range, angle) does not change;
  - **sweep**: a spotlight that has a path (`sweep`) follows it; a spotlight with no path circles around the aimed point (radius: a third of the distance, from 0.5 to 6 m). Once stopped, it stays where it is. Changing the speed does not make it jump;
  - a dot on the button (**Set ●**) marks a changed spotlight; **Creator's settings** gives it back the values of the zone;
  - nothing is written in the files, and everything is forgotten when the last visitor leaves or when the presence server restarts;
  - a presence server 1.17.23 or later is needed. With an older server, or without a server, only the creator sees his changes; a message says so in the first case;
  - tried: `tests/projecteurs_direct.py`.
- **Placing in the viewer**: zone type **"Spotlight (light aimed at a point)"**, then:
  - **P** key while walking: the spotlight is placed 4 m above you and aims at the ground 3 m in front of you;
  - or click in the scene (after the zone add button): 4 m above the point touched, which becomes the aim point;
  - the card sets the colour, the intensity (3 to start with), the range, the half-angle and the aim point; "Aim at the last point touched" aims at the last point clicked;
  - **sweep**: a "Sweep" text box (one `[x, y, z]` point per line, with or without brackets), "Add the last point touched" (if the spotlight has no sweep yet, its current aim point becomes the first point), "Clear the sweep", the speed and the end of the path; the fixed aim point fields disappear while there is a sweep;
  - no heading field: a spotlight is steered by its aim point.
- **What the editor shows**: a **yellow wireframe cone as long as the range** (beyond the cone nothing is lit), a line and a diamond at the aim point and, with a sweep, the path (yellow line, closed for a loop, diamond at each point). The editor does not move: the cone aims at the first point.
- **Limits**: simple physical lights (no cast shadows); the scripts of an OAR are not carried over; its lights are read separately, from `NOM.lights.json` (§ 5.26).
- **Tried**: `tests/zone_light.py` (Python / JavaScript mirror of the keys and limits, four spotlights at most and the nearest ones, ambient, light rendering and the Lights box, body (size, orientation, Settings box), sweep (given instants back and forth and in a loop, movement in the page), viewer placement and card).
  - **Not tried**: Edge, Windows, a real graphics card, the frame-rate cost on a small laptop, really shifted clocks.
### 5.26 The OAR's lights in the page (`NOM.lights.json`, 1.15.85 to 1.15.294)

The prims that give light in OpenSim (point light, projector) are listed by `oar2glb.py` in `NOM.lights.json` (§ 3.4, format: `REFERENCE_JSON.md` § 11.13). The page with a shared shell reads this file next to the GLB and turns these lights on; nothing is to be placed in the viewer.

- **How many (1.15.245, 1.15.268)**: **ten** by default (four before 1.15.268); the `oarMaxLights` key of `NOM.config.json`, written by hand (like `Creator`), sets it: `"oarMaxLights": 6` lights six lights at the same time. Since 1.15.294 the maximum is no longer 20: it depends on the visitor's graphics card (20 at least, 200 at most). The visitor changes it with the **"On together"** slider in Settings, OpenSim scripts and objects section, remembered by his browser; **"Default values"** goes back to the region's number. Each light makes drawing heavier: light rendering turns them all off, and a browser without hardware acceleration suffers more. Test: `tests/lumieres_max.py`.
- **Which ones**: the **ten nearest** (or the number chosen) to the visitor (to the camera outside walk mode), worked out again four times a second; they come on top of the spotlights of the `light` zones (eight by default). The set of lights is fixed, for the same reason as in § 5.25.
- **How**: OpenSim's colour, range (`radius`) and falloff (`falloff`); the intensity is OpenSim's, scaled so that a lamp 3 m above the ground (a street lamp) lights the ground like the spotlights (estimate, to be judged by eye). An OpenSim projector becomes a point light.
- **Range (1.15.294)**: the **"Range"** slider in Settings, from × 1 to × 5, multiplies the distance lit around each lamp; starting value: the `oarRange` key of `NOM.config.json`, to write by hand (`"oarRange": 2`). It does not light lamps farther away: "On together" does that. Halos that overlap add up: then lower "OpenSim lights".
- **Strength** (1.15.99): the **"OpenSim lights"** slider in Settings, from 0 to 300 % in steps of 10 (100 %: the OAR's intensity), multiplies the intensity of these lights for the visitor; 0 % turns them off. It touches neither the glow of objects nor the spotlights. The choice is remembered by the browser with the region's other settings, and **"Default values"** puts it back to the starting strength. The line only appears if the region has OAR lights.
- **Starting strength** (1.15.104): the creator chooses it with `--oar-light K` (`oarLight` key of `NOM.config.json`, from 0 to 3, **0.2** by default since 1.16.42; 1 = the OAR's intensity; a `1` written by an older version counts as 0.2, since it was the old default; "OpenSim lights: starting strength" line of the viewer, "Walk (avatar height)" section; kept by `--update`). The slider then starts at K × 100 %: `--oar-light 0.5` gives 50 %, `--oar-light 2` gives 200 %. The choice a visitor made in Settings, remembered by his browser, still comes first.
- **The object glows** (1.15.88): the prim that carries a light that is on glows, like the fullbright or glow an OpenSim script turns on with it. A white face without a texture takes the colour of the light; a textured or coloured face keeps its texture or colour (1.15.267: a black street lamp stays black); a transparent face (glass globe) takes the colour of the light, and a luminous object of 60 cm at most (bulb) glows 2.5 times brighter than its texture (1.15.268: a display choice, brighter than OpenSim). These are the faces given by the `faces` key of the file; an older file, without this key, makes only the face turned downward glow (underside of a lamp head), or the whole object if it has a single face. The prim is found by its name and its position, within 1 cm.
- **Flames** (1.15.235): a light whose object plays a frame-by-frame texture animation (campfire, candle, hearth), on the same prim or a linked prim 1.5 m away at most, gets the `flicker` key; the page makes it **flicker** (intensity between about 0.8 and 1.2 times, a little redder when it drops), and the object with it, only when the visitor is within twice its range. For a region already converted: `oar2glb.py --lights-only` (a few seconds, the GLB is not touched).
- **What gives no light**: a prim that is only fullbright, with no light in the OAR, lights nothing, neither in OpenSim nor in the page. It still **glows** (1.15.100): its fullbright faces (`bright` key of the file) are drawn unlit, with their colour and texture, by day as by night (the globe of a street lamp stays bright at night). It is found like the object of a light (name and position); 4096 objects at most. Windows that are fullbright in the OAR glow too: that is how OpenSim renders them. A light turned off by a switch when the OAR was made is missing; a lamp driven by the sun is recognised (next point).
- **Night lamps** (1.15.271): a lamp that an OpenSim script turns on and off by the sun (`llGetSunDirection` or the sun's time, with `PRIM_POINT_LIGHT`) carries the `night` key. The page turns it on **when it is night** (Night box, or night imposed, § 5.27) and off by day, with the colours written in its script; the light points of the overview follow. The other lights do not change. For a region already converted: `oar2glb.py --lights-only` (the GLB is not touched). Test: `tests/lampes_nuit.py`.
- **Lamps on a click** (1.16.16): if the script of the OAR turns the lamp on and off when it is touched, a click (within 15 m) does the same in the page, for all visitors, with a short message. The state goes back to that of the OAR when the room empties. **Switch in another object** (1.16.40): if its script gives the order over a channel (`llRegionSay`, `llSay`...), a click on the switch turns on or off all the lamps that listen to it, wherever they are in the region; the groups of the script are respected, its menu (long press) is left out. The part of a lamp made transparent when it is off is missing if it was off in the save: the light comes on, not that shape. Not carried over: lamp or fire whose click only opens a menu. Regions already converted: `oars2site.py --lights-only`.
- **Tiled region** (1.15.105): the lights are there, and the objects glow there too (object that carries a light, fullbright objects): an object is found as soon as its tile is loaded and forgotten when it is unloaded; the "Lights" box and `@os` also apply to the tiles loaded later. The overview (distant tiles, "Global view: overview only" setting, § 7.46) does not contain the objects smaller than 3 m: in their place, a **glowing dot** of fixed size on screen marks each light (in its colour) and each fullbright object (in white) as long as its detailed tile is not loaded (1.15.107); it follows the "Lights" box and `@os`. Against a clear daytime sky these dots look white.
- **Switch**: the **"Lights"** box of the Quality panel ("Spotlights" before 1.15.101) turns them on or off with the spotlights (§ 5.25); unticked, it also gives the fullbright objects back their original material, lit by the scene (1.15.101). It also appears for a region that only has fullbright objects. With a presence server, the creator and the DJ turn it all off or on again for everyone, fullbright objects included, with one button ("OpenSim lights", DJ window, § 5.20), through the control desk or a scene (`light @os on|off`).
- **Editing**: the file can be changed by hand (colour, intensity, range, removing a light); a new conversion or `oar2glb.py --lights-only` overwrites it.
- **Adjusting a lamp from the page** (1.16.88): while walking, long click on the lamp, then **Adjust the light**. The window gives **Turn on / Turn off**, the colour (eight named shades, a palette or a code such as `#ff9a3c`), the strength (5 to 300 %, 100 % being the maximum of OpenSim) and the range (0.5 to 60 m); everything shows at once, and **Original settings** goes back to the OAR. If the object holds several lamps, the arrows go from one to the next; a diamond shows for 4 seconds the one being adjusted. For an invisible or out-of-reach lamp: Display panel, "Lamps" kind, then long click on its marker. **Who**: any visitor, except with `--no-edit-objects`, where only the creator and the DJ can. **Sharing**: the others see it, newcomers too, with a `presence_server.py` 1.16.88; what a visitor or the DJ sets goes away when the region empties, what the creator sets is kept (Keep box, § 7.74). A lamp with a click script or a fire turns on by its own switch: that state is neither kept nor exported. Lamps of the OAR only. **To keep it for good**: **Export the lights** button (§ 7.73). **Tried**: `tests/lampe_reglage.py`.
- **Making an object give light** (1.16.89): while walking, long click on an object that gives no light (from the OAR or imported, except the terrain), then **Make it give light**. A warm white lamp, 100 %, 8 m, appears at its centre, and the same window opens, with one more setting: the **height** above the bottom of the object. **Stop giving light** removes it. The lamp follows the object when it is moved or driven, and goes out with it if it is deleted. The object lights what is around it; its own faces do not glow. Same rights, same sharing and same keeping as adjusting a lamp, with a `presence_server.py` 1.16.89; these lamps count among those turned on together. Object, tile and region exports: `extras.lumiere` in the GLB (nothing in `NOM.lights.json`). **Tried**: `tests/objet_eclaire.py`.
- **Walls** (1.15.278, 1.15.279): walls, floors and roofs stop these lights; a fireplace no longer lights the grass behind the house. Windows, foliage, furniture and small objects let them through, and so do the object that contains the lamp (lampshade, lantern), car doors, and an object driven or in hand (1.16.55). A wall with a transparent texture lets light through. **"Walls that stop the light of lamps and spotlights"** box in Settings, checked by default, unchecked in light rendering. The spotlights of `light` zones (§ 5.25) still go through walls. Test: `tests/lumieres_murs.py`.
- **Standalone page** (a single `.html`): the lights are in it since 1.15.275 (§ 6.18).
- **Tried**: `tests/lumieres_page.py` (four nearest, centring and rotation of the model, colour, intensity, falloff, glowing faces, shared switch, DJ window, scenes, control desk, starting strength `--oar-light`); `tests/lumieres_tuiles.py` (region of two tiles, 90° rotation, glow and fullbright, Lights box, tile unloaded then loaded again, overview dots with the Lights box and `@os`). **Not tried**: Edge, Windows, a real graphics card, a real tiled region from the shop.

### 5.27 Night (1.15.87)

- **For the visitor**: the **"Night (region seen at night)"** box in Settings. The base lighting drops to 15 % of its value (`ambient`, § 5.25), the sky and the fog turn night blue; the spotlights and the OAR's lights stand out. The choice is kept by the browser, region by region.
- **For the creator**: `--night` (`night` key of `NOM.config.json`, "Night by default" line of the viewer) opens the region at night; each visitor can still untick the box.
- **Night or day imposed on everyone** (with a presence server): the creator or the DJ clicks **Set night** or **Set day** (DJ window, § 5.20), or sends `night on` or `day on` (1.17.34) through the control desk or a scene. For each visitor, the Night box shows what he sees, greyed out, with a message; **Free** (`night off` or `day off`) gives each one his own setting back. As for spotlights turned off, the room forgets this order when the last visitor leaves. A page older than 1.17.34 ignores the imposed day. Tried: `tests/fenetres_jour.py`.
- **Tried**: `tests/nuit.py` (box, browser memory, `--night`, night imposed and given back, page without a presence server, standalone page). **Not tried**: Edge, Windows.

### 5.28 Doors and drawers of the OAR (`NOM.doors.json`, 1.15.272 to 1.15.275)

The doors and drawers that a script opens in OpenSim also open in the page, in walk mode. Nothing has to be placed in the viewer: `oar2glb.py` writes `NOM.doors.json` (§ 3.4), the page reads it next to the GLB.

- **Simple click** on a door: it opens or closes. **Long click** (half a second): the usual bubble of the object (Pick up, Delete…, § 7.70). The double-click and the **U** and **J** keys do not change.
- **Without a click**: depending on the original script, the door also opens when you touch it, when you come near or when you cross an invisible zone, and closes by itself after the planned delay.
- **Solid**: closed or open, a door stops the avatar where you see it, even if its name contains "door" or "porte" (names that walking usually lets through, `--walk-ignore`). While it moves, you walk through it. A door with no recognised opening script can still be walked through as before.
- **For everyone**: an open door is seen by the other visitors of the room and by newcomers, even with `--no-edit-objects`. A `presence_server.py` 1.15.272 or newer is needed; with an older one, or without a server, each visitor only sees his own openings.
- **Noise** (1.16.6): a door whose script plays a sound opens and closes with that sound, at the volume of the script, up to 20 m and fainter from afar; the other visitors hear it too. When the script names a sound missing from the OAR (frequent with free objects), the page plays an ordinary door noise (1.16.7: real recordings). Since 1.16.20 it never borrows the sound of another object. A door with a silent script stays silent. The volume is that of the **ambient sounds** (Settings); when they are unticked, the doors are silent. The sounds are in `NOM.doors.json`: for a region converted before 1.16.6, redo the doors alone (`CONVERT_OARS.md` § 11).
- **Settings**: **"Doors that open"** box of the "OpenSim scripts and objects" section (§ 7.45). Unchecked, the doors close, no longer open and can be walked through as before.
- **Exports** (§ 7.73): the door is written closed.
- **In the GLB** (1.16.8): the conversion also writes the doors, their trigger and their sounds in the GLB, and the splitting into tiles keeps them. A door moved then exported therefore opens at its new place, and the GLB is self-sufficient. For a region converted before, `NOM.doors.json` is still read, and **Export region** or **Export tile** puts its doors in the GLB. When a door is in both places, that of the GLB wins. Exception (1.16.20): a `NOM.doors.json` redone by `--doors-only` with 1.16.20 or a more recent version corrects the noise of the doors of the GLB, and their movement if they have not been moved.
- **Tiled region** and **standalone page** (1.15.275, § 6.18): the doors work there too.
- **Left still**: doors that open by a change of size, shape or transparency, scripts with an access list or a menu. The creator can make a door without a script openable (1.16.5, § 7.72).
- **Tested**: `tests/portes_oar.py` (script interpreter, click, long click, contact, approach, closing by itself, two visitors and a newcomer, tiles); by Klaatou on 22/12/2026: doors of houses and fridges. **Not tested**: touch screen.

### 5.29 Teleport panels of the OAR (`NOM.teleports.json`, 1.16.25)

The teleporters that stay in the region work in the page, while walking. Nothing has to be placed in the viewer: `oar2glb.py` reads the scripts and writes `NOM.teleports.json` (`REFERENCE_JSON.md` § 11.18).

- **Single click** on the panel, 15 m away at most: the avatar is taken there. A panel with several buttons has one destination per button.
- **Arrivals window** (**L** key, § 7.24): under your arrivals, the group **Panels of the region** gives one line per destination, even those of the tiles not loaded yet.
- **Name**: the floating text of the panel, otherwise the word that the script puts in place of "Sit", otherwise the name of the object. A button that only has a number takes the name of its panel: "Alpha Centauri no. 7" (1.16.26). A name drawn in an image is not read. Without a useful name: "Panel" and the position. To choose a name, write the `n` key in the file, or place an arrival at the same spot: it replaces the line.
- **Passages** that one enters instead of clicking (games): clickable, not in the list.
- **Left out**: to another region or another grid (the log gives their number), and the panels with a menu. Since 1.16.26, also the destinations at 0, 0, 0 or in the void (no ground or floor below within 12 m: 1.16.27), and the distant seats that are not teleporters (badly set chair, leftover of an old setting on a panel with a menu). In the page, an arrival with nothing below within 40 m shows a message and does not take the avatar there; since 1.16.28, its line disappears from the list when entering the walk (tiled region: when its tile is loaded).
- **Regions already converted**: `oars2site.py ... --teleports-only`, without converting again.

### 5.30 Vehicles of the OAR (`NOM.vehicles.json`, 1.16.30)

An object that carries a vehicle script is driven with **J** as in OpenSim. Nothing has to be placed in the viewer: `oar2glb.py` runs the script dry and writes `NOM.vehicles.json` (`REFERENCE_JSON.md` § 11.19).

- **Getting on**: **J**, or **Drive** in the bubble (§ 7.70). The vehicle leaves towards the front given by the script; a message gives the gear and the speed.
- **Gears**: **Shift + right arrow** (higher) and **Shift + left arrow** (lower), or **Shift + D** and **Shift + A**. With a finger: the two buttons of the pad that usually step aside. Start in the first gear of at least 8 m/s.
- **Blocked** (1.16.35): against a wall, at the edge of the region or at the shore for a boat, the gear goes back to 1, with the message. Rubbing along a wall while moving does not change the gear.
- **Driver's seat**: the seat of the vehicle, from the driving animation stored in the OAR (1.16.31). Without a readable animation: the place written in the script.
- **Engine sounds**: those of the script, at the volume of the ambient sounds. The other visitors hear them too, up to 60 m, fainter with distance and from the right side; at most the 4 nearest vehicles (1.16.31). A visitor who arrives hears a vehicle already driven only from its next movement.
- **Boat**: it stays on the water and the shore stops it. **J** afloat: the avatar stays on board.
- **Submarine** (1.16.33): any object whose name contains "submarine" or "sous-marin", with or without a script. In the water, **Page Down** (or **C**) dives, **Page Up** (or **Space**) comes up and stops at the surface: 2.5 m/s, twice as fast with **Shift**. It keeps its depth, settles on the bottom and stays there. It also dives in a page without flying.
- **Lake placed as an object** (1.16.34): a part named "water", "lake", "pond", "river", "sea", "ocean", "eau", "lac", "étang", "rivière" or "mer", transparent, flat and at least 3 m on each side counts as water. The avatar sinks in it, boats float on it, submarines dive in it. The other parts of the same object (the bank) stay solid. **Make solid** on the object lets you walk on it again.
- **Flying machine**: **Page Up** takes off at once. With `--no-fly`, it rolls.
- **Script not understood**: the vehicle is driven at the speeds of the page, **Shift** included.
- **Export then import** (1.16.32): a vehicle exported alone (**Export**, § 7.73) takes along its speeds, its seat, its front and its sounds. Imported into another region, it drives the same, for all visitors. **Export region** and **Export tile** do not write them, except the speed, the front, the place and the kind of a vehicle imported or set by the creator (1.16.49); a GLB exported before 1.16.32 does not have them.
- **Smoke and headlights** (1.16.52): the particles and the lamps of an object follow it when it is driven, moved or animated, and go out when it is deleted. The object exported alone takes its particles along; a moved object also finds them again in an exported tile or region. **Limits**: a source carried by an invisible part is given to the object of 12 m at most whose box it touches (20 cm margin); in an exported region, the smoke of a deleted object stays in `NOM.particles.json`; an object exported alone does not take its lamps along.
- **Object without a vehicle script**, even shaped like a car: seat at the centre and front guessed; **Y** corrects it.
- **Make drivable** (1.16.49, creator): button of the bubble, on a whole object. Kind: car, motorcycle, boat, flying craft, helicopter or submarine. **Turn the front by 90°**, then by 10° or 1° (1.16.56); an arrow shows it. Clicking the kind again redoes the front (1.16.58). **Slower** and **Faster**: top speed, from which come four gears and the reverse gear. **With noise** or **No noise**: an engine specific to each kind, at the volume of the ambient sounds; it rises with the speed, gear by gear for a car or a motorcycle (1.16.53). An OAR vehicle takes that of a motorcycle or a helicopter if its name says so (`moto`, `bike`, `scooter`, `chopper`; `heli`, `copter`). **Try** takes the wheel.
  - **Driver's place**: at the wheel, long click on the avatar, adjust, then **Keep this place for everyone**.
  - **Noise** (1.16.51): a vehicle of the OAR whose script has no engine noise also takes that of the page, except bicycles, sailing boats and other things without an engine, known by their name. At the wheel, the pad of the avatar has **Engine: with noise** or **no noise** (creator, for everyone).
  - **Vehicle of the OAR**: the same menu (**Set the vehicle**) corrects its front, its speed, its kind or its place; its noises and the proportion of its gears remain. **Original settings** cancels it.
  - **Sharing and export**: for everyone and for newcomers, with a `presence_server.py` 1.16.49; written in the GLB (`extras.pilote`) by **Export region** and **Export tile**, and in the object exported alone. A new conversion of the OAR makes the GLB again: the setting is no longer in it, except what the server keeps. **No longer drivable** removes the setting.
  - **Tried**: `tests/pilotable.py`.
- **Left out**: horns, alarms, smoke, menus, passengers, gestures of the driver.
- **Regions already converted**: `oars2site.py ... --vehicles-only`, without converting again.
- **Tried**: `tests/vehicules.py`, and 60 real scripts on the bench. **Not tried**: the touch screen.

### 5.31 Objects that change picture (`NOM.slides.json`, 1.16.36)

An object whose script changes its picture (screen, painting, blind, rug, vacant / occupied sign) also changes it in the page. Nothing has to be placed in the viewer: `oar2glb.py` runs the script dry, notes the pictures and their order, and writes `NOM.slides.json` and the `NOM.slides` folder (`REFERENCE_JSON.md` § 11.20).

- **By itself**: the picture changes at the pace of the script, from the clock; all visitors see the same one at the same time. No fade, as in OpenSim.
- **Single click**, 15 m away at most: next picture, seen by all visitors and by those who arrive. After the last one, the picture of the OAR comes back. An object that opened a menu of pictures also goes to the next one; a "previous" button works if it is a part of the object.
- **For everyone**: even when the script kept the click for the owner.
- **Pictures**: 1,024 pixels on a side at most, loaded within 60 m of the object.
- **Rugs photographed on a white background** (1.16.37): for an object lying flat, thin and at least 1 m on each side, the white that starts from the edge of the picture becomes transparent: the floor shows around the rug. OpenSim shows this white. Screens, paintings, signs and sheets keep their background, like an almost white rug.
- **Settings**: the **Changing pictures** box gives each object the picture of the OAR back. Light rendering unticks it.
- **Left out**: vendors, texture organizers, games, maps with clickable areas, floors with a menu (grass squares). A script that is not understood is counted and named in the log: the object keeps its picture; a painting (image zone) can be placed instead.
- **Regions already converted**: `oars2site.py ... --slides-only`, without converting again. In a tile compressed before 1.16.36, a face joined with other faces of the same look keeps its picture.
- **Tried**: `tests/images_script.py`, and 60 real scripts. **Not tried**: a real region.

### 5.32 Fires, smokes and fountains on click (`NOM.effects.json`, 1.16.41)

An object whose script turns particles on and off with a click (candle, torch, fireplace, fog, sprinkler, rain) also does so in the page. Nothing has to be placed in the viewer: `oar2glb.py` runs the script dry and writes `NOM.effects.json` and the `NOM.effects` folder (`REFERENCE_JSON.md` § 11.21).

- **Single click**, 15 m away at most: flames, sound and light turn on or off together, for all visitors and for those who arrive.
- **Menu** ("Fire On", "Fire Off"): a single click replaces it. The settings of the menu (radius, intensity) are left out.
- **Off when saved**: the fire is off on arrival, a click lights it.
- **Short effect** (cloud of butterflies, halo of a teleporter): it stops by itself, after the time given by the script.
- **Sound**: the looping sound of the script, among the ambient sounds. A sound already placed as a zone by the conversion follows the fire.
- **Settings**: with the **Particles** box unticked, an effect that only has particles no longer reacts.
- **Left out**: vehicles, scripts that are not understood, a sound played once on click.
- **Drawn flame** (1.16.42): a flame animated on a plane, 1.5 m at most from the fire and in the same object, disappears with it, even when the OpenSim script leaves it.
- **Part too small** (1.16.42): if only the core of the flame (less than 8 cm) carries the script, the nearest visible part can be clicked too: the foot of a candlestick lights or puts out all its candles.
- **Sound placed on the fire** (1.16.44): an ambient sound at the same place, or on another part of the same object 3 m away at most, stops and comes back with the fire, even when the OpenSim script leaves it.
- **Fire with no script on click** (1.16.45): a torch or a campfire that always burns in OpenSim also goes out and comes back with a click, 15 m away at most: drawn flame, particles, light and sound. A long click opens the menu. A fire is known by the name of the object or of its parts, by its particles, or by an animated flame near a warm light; the drawn flame needs a region converted with `--anim-play`.
- **All fires** (1.16.44; for any visitor since 1.16.57): button of the Display panel (§ 7.45), for all the fires of the region. When everything is out, a click lights a single fire.
- **Regions already converted**: `oars2site.py ... --effects-only`, without converting again.
- **Tried**: `tests/effets.py`, and 432 families of real scripts. **Not tried**: a real region.

## 6. Building the page (`glb2html.py`)

`glb2html.py` builds the page from the `.glb`. Two forms (see the vocabulary, § 1.1): the **standalone** page, a single `.html` that contains everything; the page **with a shell** (`--shared-shell`), where a common `index.html` displays all the regions of the folder. All the options: `docs/REFERENCE_OPTIONS.md`.

### 6.1 Single shell for several regions (`--shared-shell`, v26)

A single shell (`index.html` by default) serves all the regions of the same folder, with a single `lib/`. Each region only adds three files. The region opens at **`index.html?region=NOM`**, where NOM is the name of the files without extension (`?region=NOM.html` is accepted: the extension is removed).

```
dossier/
  index.html            the shell, identical for all regions
  lib/three-0.160.0/    shared
  region.glb   region.config.json   region.zones.json
  Jungle.glb Jungle.config.json Jungle.zones.json
```

| Need                  | Command (PowerShell, a single line)                                                                                                                             |
| --------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Generate a region     | `python glb2html.py "region.glb" --settings --shared-shell --register regions.json -o "region.html"`                                                                |
| Another shell name    | `--shared-shell monde.html` (address `monde.html?region=region`)                                                                                                  |
| Change a setting      | `python glb2html.py --settings "region.glb" --config-only --shared-shell --wave 2 -o "region.html"`                                                                 |
| Change only the zones | `python glb2html.py -o "region.html" --zones-only --zones zones.json`                                                                                             |
| Update a region (v34) | `python glb2html.py --update -o "region.html" --shared-shell --sea-y 12`: applies **only** the options given, keeps the rest of the config and the zones (§ 6.15) |
| Fix the sea of an already converted region (1.10.26) | `python glb2html.py --update -o "region.html" --shared-shell --water-from "NOM.oar"`: reads the OAR's water level and writes it as `seaM`; without the OAR, `--sea-m 9` (metres of the region's frame, like the slider); `--sea-y` removes `seaM` (§ 3.13) |

Rules:

- **Zones and config files (1.13.13).** Before overwriting an existing `NOM.zones.json` or `NOM.config.json` whose content changes, the script keeps the old one as `NOM.zones.json.bak` or `NOM.config.json.bak` (only the most recent; it replaces the previous `.bak`). When `--zones` designates **the region's own `NOM.zones.json`** (`--zones-only`, `--config-only`, generation), the file is read for checking (refused zones, ignored keys) and **never rewritten**: a rewrite in public profile would have removed the `private` zones. `--update` and `--tiles` already did so.
- `-o` designates the **region**: its name without extension gives NOM. `region.html` is not written; written are `region.glb`, `region.config.json`, `region.zones.json`, plus `index.html` and `lib/three-0.160.0/` **if they are missing**. An existing shell is never overwritten (the other regions share it): if it differs from the one of the current version, the script warns; delete it to renew it.
- `--register` writes the address `index.html?region=NOM` into `regions.json` (unless `--region-url` or a card in `.reglages.json`). Portals and the map add `#spawn=…` after the query string: `index.html?region=NOM#spawn=default&name=…`. "● you are here" recognises the region by its room, then by the full address (query string included).
- **Without a `region` parameter**, the shell behaves as before: it deduces its files from the page's name (`index.html` loads `index.config.json`, `index.glb`, `index.zones.json`). Pages already published and their shells therefore keep working, without changing anything. Without a parameter or a matching file, the page shows "Error: … not found (HTTP 404)" with the name of the file looked for.
- **Security.** NOM must be a single file name. Refused, with an error message in the page and **no network request**: an empty name, a name containing `/` `\` `:` `?` `#` or `..` (even encoded in the address), or starting with a dot. Without this, `?region=https://autre-site/x` would load config, zones and model from a foreign site (trapped portals, Home Assistant webhooks sent elsewhere). The script refuses in the same way an `-o` whose name would be refused.
- Viewer: "Export the modular structure (.zip)" gives the same structure (`index.html`, `NOM.glb`, `NOM.config.json`, `NOM.zones.json`, `lib/`); the "Shared shell" box of the summary for the script adds `--shared-shell` instead of `--modular`. The `.zip` overwrites `index.html` when unpacked: for a folder that already has several regions, copy only the NOM files if the shell has not changed.
- Like any modular mode, the page needs http/https (no opening from the disk).

### 6.2 One shell for a whole site

Recommended layout: at the root of the site, a single `index.html` shell, the `lib` folder, `regions.json` and `default.json`; one folder per region. Address of a region: `index.html?region=dossier/NOM`. To update a region **and** the root shell, give the shell path to `--shared-shell`:

`python glb2html.py --update -o "P:\site\dossier\NOM.html" --shared-shell "P:\site\index.html"`

With `--shared-shell` and no path, the shell and a `lib` folder are written **in the region folder**, where they are of no use with this layout. Another way after `python build.py`: copy `dist\index.html` over `index.html` (the `const LIB` line stays `./lib`). `--update` compares the shell with the one it contains itself: run the `glb2html.py` of `dist`, built last (an older copy elsewhere writes its older shell). A shell edited by hand is renewed, the old one kept under a dated name (`index.avant-AAAAMMJJ-HHMMSS.html`).

### 6.3 One line for the `lib` folder

The shell (the `index.html` file shared by all the regions of a folder) starts with a `const LIB = './lib';` line: it is **the only line to edit** to put the `lib` folder elsewhere (for example `'../lib'`, or an `https://…/lib` address). The three.js import map and the path of the Draco decoders are built from that line by a small script run before any module. Accepted values: the same as `--lib-url` (§ 6.5); a refused value is ignored.

### 6.4 `--update` keeps the line

Priority of the `lib` folder: the `--lib-url` option if given; the `const LIB` line of an existing shell if it is not `./lib`; the `libUrl` key of `NOM.config.json`; otherwise `./lib`. When the shell's line wins, `--update` says so in its report and aligns `libUrl`. A shell saved with Windows line endings (CRLF) is recognised as identical. A new region created in a folder whose shell was edited by hand keeps the same `lib` folder, without any warning.

### 6.5 lib folder: `--lib-url`

`--lib-url CHEMIN`: relative path (for example `../lib`) or full `http(s)` address where three.js and its modules are found. It is written into the `const LIB = './lib';` line at the start of the shell (§ 6.3) when the shell is written, and kept in the config (`libUrl`) so that `--update` finds it again. Relative path: `lib/three-X/` is created there if it is missing; full address: nothing is copied. An existing shell is never overwritten: to change the folder of a shell already in place, edit the `const LIB` line by hand (§ 6.3) or use `--update --lib-url CHEMIN` (dated copy of the old one). Refused values: `?`, `#`, `\`, quotes, other schemes (`javascript:`), paths starting with `/`.

### 6.6 Regions in subfolders

`?region=` accepts `dossier/nom` or `a/b/nom`: segments made of letters, digits, dot (not at the start), hyphen, underscore, space and parentheses; never `..`, `:`, `\`, `?`, `#`, nor a path starting with `/`. The config, the GLB or the tiles, the zones (and `zones.json` of that folder) and the overview are resolved from the **region's folder** (the paths of the config are relative to this folder). Build: `glb2html.py NOM.glb --shared-shell P:\site\index.html -o P:\site\sous\dossier\Ile.html` (the path of the shell designates the parent folder; the region must be below it; shell, `lib/` and `default.json` are written in this parent folder; combines with `--lib-url`). The address becomes `index.html?region=sous/dossier/Ile`.

### 6.7 Default region (`default.json`)

When the address of the shell has no `region` parameter, it tries in this order: (a) `NOM.config.json` of the page's name (previous behaviour); (b) **`default.json`** of the folder, of the form `{"region": "NOM"}`; (c) the **first entry of `regions.json`** whose address is relative and whose `?region=NOM` parameter is valid; (d) otherwise a one-sentence message saying what to do. The name goes through the same security checks as `?region=`. `glb2html.py --shared-shell` writes `default.json` the **first time** it builds a region in a folder where it does not exist; **`--default`** makes the region being built the default region even if `default.json` exists. `--update` never overwrites it, except with `--default`.

### 6.8 `dist\index.html`

`python build.py` now puts the ready-made shell in `dist\index.html` (`lib` folder: `./lib`), byte for byte the same as the one `glb2html.py` writes. It can be copied into a folder of regions instead of running `--update`; if the `lib` folder is elsewhere, the `const LIB` line has to be carried over. `--update` is still needed to update a region's configuration.

### 6.9 Page icon (`favicon.ico`)

The pages (shell `index.html`, standalone page, `carte.html`, `glb-viewer.html`) carry by default an embedded icon: the "Web 3D" globe alone, without its ring, the same image as the sample `favicon.ico` (since 1.15.293). **To change it, put a `favicon.ico` file next to the page**: if it exists, the page adopts it, without rebuilding any page. `python build.py` writes a sample `favicon.ico` in `dist\` (four sizes: 16, 32, 48 and 64 px); copy it with `index.html`, then replace it with yours (an ICO file with several sizes renders best). **A `favicon.ico` already placed next to the page is still preferred to the embedded icon**: after replacing `index.html`, also copy the new `favicon.ico` (the logo, since 1.6.14) if you have not placed your own, otherwise the tab keeps the old icon. Browsers also keep tab icons in their cache: after a change, open the address of the `favicon.ico` file directly and reload it (Ctrl+F5), then reload the page (general browser behaviour, not tried here). Without that file, the page keeps the embedded icon, and the web server sees an unanswered `favicon.ico` request. For a shared-shell site (§ 6.2), a single `favicon.ico` next to `index.html` is enough; a standalone page kept in another folder needs its own next to it. Safari was not tried.

### 6.10 "About this region"

A text file next to `NOM.config.json` describes the region: `NOM.about.fr.txt`, `NOM.about.en.txt`, or `NOM.about.txt` for all languages. The page looks first for the file of its language, then `NOM.about.txt`; with no file, there is no panel, no key and no checkbox. The first line is the title, the rest is the text (plain text, never HTML, 20,000 characters at most). The file name must be the region's name, the same as `NOM.config.json`: a region `houses` needs `houses.about.fr.txt`.

The panel opens when entering the region. The "Don't show again" button and the "Show the about panel on entry" checkbox of the Settings window decide whether it opens on later visits; this choice is kept **per region**, in the browser (if storage is unavailable, the panel opens at every entry). To reopen it: the `?` key (recognised by the printed character, so on AZERTY as on QWERTY; no effect in an input field) or the "About this region" button of the help. Esc closes it. It does not darken the page: it stays visible and usable behind the frame (since 1.4.12). It does not exist in a standalone page (without a shell). Since 1.4.9: the `http://` and `https://` addresses of the text are links (underlined, opened in a new tab; the punctuation that follows them stays text); the "Visitors' help" button opens `aide.html` when that file is next to the shell (the packages have one); the same "Visitors' help" link is in the Help window (H key), even without an "About" file; the help button is called "About this region (? key)".

### 6.11 Displayed title: the `title` key

`NOM.config.json` accepts an optional `title` key (60 characters at most): it is the title of the browser tab. Without it, the title is the room (`room`), as before. `--title` of `glb2html.py` writes it (it was ignored in shell mode) and `--update` keeps it if it is not given again. The files and the room stay in lowercase (a hosted site tells capitals apart): the readable name goes in `title`. `--scan-sites` uses it to name a **new** card of the map.

### 6.12 `--light` option

`glb2html.py --light`: the page opens in light rendering until the visitor chooses otherwise; `--no-light` returns to normal rendering (default). The option is carried over by `--update`. In the viewer, the "Exported page opens in light rendering (--light)" box does the same for exported pages; three lines of the rendering section (resolution, frames per second, overview only) set the viewer itself.

`glb2html.py --merge-static`: the page merges, at load, the opaque objects that share a material (fewer draw calls, same image); `--no-merge-static` (default) does nothing. The option is carried over by `--update`. See the "Quality" box in § 7.45.

### 6.13 Transparency, and solid materials: `--solid-materials`

**Automatic since 1.16.1.** OpenSim marks as "transparent" everything whose image has a transparency layer, even a plain wall. When loading, the page looks at the image of each `BLEND` material and sorts it:

| What the image shows | What the page does |
| --- | --- |
| No hole (wall, furniture), or no image and a plain colour | opaque |
| Real holes with sharp edges (foliage, grid, fringe) | cut out, opaque elsewhere: hides what is behind |
| Solid parts with glazed parts (door with panes) | stays transparent, but hides the transparent things placed behind |
| Glass, veil, smoke, blurred shadow, halo, water, animated image | unchanged |

The transparent things that remain are drawn from the farthest to the nearest. Nothing to set or to convert again: the page is enough (single GLB, tiles, imported GLBs, model zones). Exports keep the original material. **Limit**: two panes that cross each other, or a large transparent object that surrounds others, can still be drawn in the wrong order. Test: `tests/transparences.py`.

**By hand**, for what the image does not say:

A glTF material in `BLEND` mode does not write to the depth buffer (`depthWrite = false` in the three.js loader): a wall made of such a material lets you see through it the transparent objects placed behind it (seen on a real model). The `--solid-materials TEXTES` option (config key `solidMaterials`, empty by default: nothing changes) makes solid the materials whose name contains one of the texts (comma-separated, case ignored; `=name`: exact name): not transparent, depth written, and texels that are half transparent or more are removed (`alphaTest` at 0.5; without this threshold, the texels of zero alpha, black underneath, would form a black plate). The setting applies to the exported page, the editor and the tiles; `--update` keeps the key. In the viewer, the **"Materials drawn solid"** field of the settings (rendering section, under the foliage threshold) sets it live, saves it with the settings and exports it as `--solid-materials`. Foliage keeps its own treatment. To find a material's name: click the wall (§ 7.61, "material: …" line). Test: `tests/solid_materiaux.py`.

### 6.14 Update a region already published

The shell (`index.html`), `core.js` and `NOM.config.json` change; **the tiles and `NOM.tiles.json` do not change** (no new split). Delete the region's `index.html` shell (an existing and different shell is never overwritten), generate the page again **without `--zones`** (the existing `NOM.zones.json` is kept), restart `presence_server.py` (§ 7.29).

### 6.15 `glb2html.py --update`: update a region without typing anything again

| Option     | Effect                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--update` | reads the existing `NOM.config.json`, **applies only the options explicitly given** (a value equal to the default value, but given, is applied), keeps everything else (unknown keys included) and `NOM.zones.json` (rewritten only with `--zones`), writes the current version, **renews the shell** if it differs from the one of this version (old copy kept as `index.avant-AAAAMMJJ-HHMMSS.html`) and writes `lib/` if it is missing. Without `NOM.config.json`, fails and suggests the command without `--update`. Excludes `--settings` |

Form: `python glb2html.py --update -o "NOM.html" [--shared-shell [COQUILLE.html]] [--tiles "NOM.tiles.json" | "NOM.glb"] [options]`. Without `--shared-shell`, the page `NOM.html` must exist. The shell is **shared by the other regions of the folder**: they keep their behaviour (old configurations are still understood; no config key is new in v34). The report lists the keys changed. The profile (`--profile`) only filters the zones when the list is written: add `--zones` to rewrite it.

### 6.16 Publish the changes

Zones are set up in the viewer, but a page already published only sees them after publication:

| Your page is…                      | What to do after changing the zones                                                                         |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **standalone** (a single .html)    | **Export standalone HTML**, then replace the old page                                                       |
| **modular** (shell + .glb + .json) | **Export zones (.json)**, rename to `<nom de la page>.zones.json`, replace the old one, then F5 in the page |

Zones can also be saved and reloaded with **Export zones (.json)** / **Import zones (.json)**, for example to copy them from one region to another.

**After a version change** of glb2html (such as v21 → v22), existing pages keep the old behaviour: they must be generated again. In modular mode, it is the `.html` shell that changes: generate it again, simply replacing the `.json` files is not enough.

### 6.17 Tried and not tried (1.4)

- **Tried**: automatic tests in Chromium for each point above (`tuile_ici`, `apropos`, `compress`, `titre`). By Klaatou: the tile name and the three lines, the about panel and the `?` key, the title "Houses" in the tab, the renaming of the Houses region, the manual compression of its 106 tiles (1,434 MB before, about 650 MB after).
- **Not tried**: `--compress` on a real region, `gltfpack` under Windows (`npx.cmd`), Edge for the detail, the `?` key on a real AZERTY keyboard for the automatic tests (simulated).

### 6.18 Standalone page of an OpenSim region: doors, lights, particles (1.15.275)

A **standalone** page (a single `.html`) contains the doors, the lights and the particles of the OAR, with the images of the particles. Before 1.15.275, only the page with a shared shell had them.

- **With `glb2html.py`**: nothing to add to the command. The script takes `NOM.doors.json`, `NOM.lights.json`, `NOM.particles.json` and the `NOM.particles/` folder if they are **next to the GLB and carry the same name**; that is where `oar2glb.py` and `oars2site.py` write them. It prints `[OAR] in the page: ...` with the counts. A damaged file is reported and ignored.
- **With the viewer**: open the region **folder** ("Open glTF folder" button, or drag the folder into the window), not the `.glb` alone: a browser cannot fetch the neighbours of a chosen file. The status line gives the counts. "Export standalone HTML" and the `.zip` of the modular structure then contain them. The viewer keeps them for the export but does not play them itself.
- **Weight**: 0.2 to 2 MB more on three measured regions (Gravity, The Oil Fields, Winx).
- **Already in the GLB**, so present with nothing to do: programmed movements, spinning objects, flexible prims, floating texts, animated textures.
- **Not in the page**: the ambient sounds (separate files) and the DJ's scenes.
- `--modular` and `--shared-shell` do not copy these files: `oars2site.py` puts them in the site, or a copy by hand into the region's folder.
- **Tested**: `tests/page_autonome_oar.py` (page opened from the disk, viewer, `.zip`). **Not tested**: Edge, Windows.

### 6.19 Standalone page or site page: what differs (1.16.85)

Since 1.16.85, the **standalone** page also contains the **offered avatars** (woman, man, fox), the **ten dances** and the **dance orb**. Before, it only had the simple shapes and the personal avatar: a browser forbids a page opened from the disk to read the neighbouring files.

- **With `glb2html.py`**: nothing to add to the command. `--no-avatars` makes a lighter page, without them.
- **With the viewer**: checkbox "Offered avatars, dances and orb in the standalone HTML", ticked by default.
- **Weight**: 2.7 MB more per page. With `--no-walk`, they are not included: they would be useless.
- **Orb without a presence server**: the visitor is alone, he can place it and choose the dance ("Dance orb" button of the Menu). With a presence server, it stays reserved for the creator and the DJ.
- **Files used**: those delivered with Web_3d. An avatar that you added to the `avatars` folder of your site is not put in the standalone page.
- **A standalone page made before** does not change: it must be made again.

| | Standalone page, opened from the disk | Page with a shell, served by a site |
| --- | --- | --- |
| Opening | double click, no site and no network | `http` or `https` address |
| Files | a single `.html` | `index.html`, `lib`, `avatars` and the files of each region |
| Region in tiles | no: a single GLB | yes |
| Changing a setting or a zone | make the page again | edit the JSON file, then reload |
| Offered avatars, dances, orb | in the page (except `--no-avatars`) | `avatars` folder next to `index.html` |
| Personal avatar (GLB, VRM) | yes | yes |
| Doors, lights, particles, vehicles, panels and effects of the OAR | in the page (§ 6.18) | files next to the GLB |
| Images of the image zones | no, except a `data:` address (§ 5.11) | yes |
| `model` zones, music lists, ambient sounds | no | yes |
| Scenes of the DJ | no | yes |
| Other visitors, chat | with `--presence-url`, if the server accepts the origin `null` | with a presence server |

A standalone page placed on a site keeps what it contains and can also read the images, the sounds and the models placed next to it.

- **Tested**: `tests/avatars_autonome.py` (page opened from the disk, viewer, lighter page, presence server). **Not tested**: Edge, Windows, phone.

## 7. The page, from the visitor's side

This chapter describes what the visitor sees and can do in the page: keys, walking, flight, views, mouse, touch screen, chat, help, windows, settings, language, information and diagnostic. The zones themselves are placed in the viewer (chapter 5).

### 7.1 The keys

| Key                                    | Effect                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **F** (v36)                            | **enters and leaves walk mode**, from the global view as from walk mode (like **P**); flight is toggled with **Home** (in v35, F toggled flight). **When leaving (v31)**, the small landing circle and the target of the global view are placed **on the ground, under the last place where the avatar was**; the camera comes back at the **same distance and in the same direction** from this target as before entering walk mode (it no longer returns to the exact spot you had left from). In tiles mode, the tiles around the avatar therefore stay loaded. |
| **P** (v35)                            | **enter or leave walk mode** (the "Walk (P)" button stays in the global view; there is no "Leave the walk" button any more). In the **viewer**, P places a zone in walk mode: leave with **F**, **Shift+P** or the button                                                                                                                                                                                                                                                                                                                                          |
| **E** (v36)                            | **triggers the nearby zone** (trigger "on click" or "both", as before v35; a "walking into it" portal or link fires when entering its radius, § 5.8). The name of the nearby zone is shown at the bottom: "click or E: …". **E does nothing else** (it no longer jumps nor goes up)                                                                                                                                                                                                                                                                                          |
| **Page Up** (v35)                      | **short press on the ground = jump** (like Space); **held more than 0.4 s on the ground = take off**; in flight, held = go up                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| **Space** (v36)                        | on the ground: jump; **in flight, held: go up**                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **T** (v36)                            | shows or hides the **portal markers** (small cones, § 7.17); the choice is remembered; a zone's `cone` key forces or removes its cone                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **N** (1.12.21)                      | **mutes or restores** the radio, the music and the video screen sounds at once (§ 5.22); the boxes and the volume do not change                                                  |
| **Home** (v33)                         | take off or land (toggle; v36: F no longer toggles flight). In flight: **Page Up** or **Space** held goes up, **C** / **Page Down** goes down, no gravity, walls stay solid, never below the ground. Can be removed with `--no-fly` (§ 7.7)                                                                                                                                                                                                                                                                                                                       |
| **M** (v35)                            | **in walk mode: toggles first person / third person**; outside walk mode: opens the world map (as before). **Ctrl+M opens the world map everywhere**. **v36: the key is recognised by the printed letter "m"**, not by its position: on an AZERTY keyboard it is the real M key (before, it was the "," key)                                                                                                                                                                                                                                                       |
| **End**, **Alt + click** (v35)         | put the camera back **behind the avatar** (third person). **Alt + click on the scenery** centres the view on it (1.16.81); on the avatar or in the void, it puts the camera back behind the avatar. **Alt + drag** orbits the camera (in third person the mouse already orbits; in first person, Alt + drag looks around like the mouse; in free camera, it turns around the clicked point, and **Alt + click** on the scenery does not bring it back)                                                                                                                                                                                                                                                                                                                                                                     |
| **wheel** (v35)                        | in walk mode, the page does not scroll. **Third person**: sets the camera distance (1 to 30 m, 4 m by default, remembered); **free camera**: moves the camera forwards / backwards along the line of sight; first person: nothing (§ 7.9)                                                                                                                                                                                                                                                                                                                         |
| **double press** on W, S, ↑ or ↓ (v35) | **running** as long as the key stays down (two presses less than 300 ms apart); **Shift** still runs. No permanent running (Ctrl+R reloads the page)                                                                                                                                                                                                                                                                                                                                                                                                               |
| **V** (v33)                            | change view: first person → third person → free camera → first person. The current view is written as text in the status block ("View: …", v34)                                                                                                                                                                                                                                                                                                                                                                                                                    |
| **R** (v33)                            | **back to the arrival point**: in walk mode, teleports to the `default` arrival (failing that, to the starting target) while waiting for the tile; in the global view, reframes the target and the camera on this point. The "Back to the arrival point (R)" button does the same                                                                                                                                                                                                                                                                                  |
| **Backspace** (1.15.295)               | **go back to the place before the last jump**, one jump at a time, also in another region or another site (§ 7.75) |
| **Enter** (v33)                        | open the chat input; **Enter sends and keeps the input open**, **Esc** closes it. The arrows stay in the text while the input is open; after Esc they move the avatar again (§ 7.25)                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **B** (1.11.1)                         | folds / unfolds the **chat block** (nothing is left on screen when it is folded); a message, or another visitor arriving or leaving, unfolds it; **Enter** unfolds it too (§ 7.25)                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| **Page Up** / **Page Down** (v34)      | in flight, go up / down (in addition to **Space** held / **C**, v36); the page does not scroll. **Going down to the ground lands the avatar**: flight stops by itself. "Fly / Land" button in the bottom bar for those who have no Home key (§ 7.8)                                                                                                                                                                                                                                                                                                               |
| **Esc** (v34)                          | releases the mouse in walk mode. The mouse then stays **free** until **G** or the "Capture the mouse" button (§ 7.10); **a click never captures it** (after v52)                                                                                                                                                                                                                                                                                                                                                                                      |
| **G** (v34) | **toggles the mouse capture** (after v52): captures it if it is free, releases it if it is captured. The "Capture the mouse" button only captures (a captured pointer cannot click anything); **a click never captures it** |
| **O** (v37)                            | opens / closes the **Settings** window (toggle, like **H** and **I**); **R** is already taken by the return to the arrival point                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **I** (v34)                            | the **Information / Status** window (v36: formerly the "status block": view, mode, mouse, keyboard, position, tiles): hidden → expanded; collapsed → expanded; expanded → hidden. **H** does the same for the help alone (§ 7.38, § 7.40)                                                                                                                                                                                                                                                                                                                          |
| **K** (v46)                            | shows or hides the **movement pad** (the **on-screen arrows**; like the "Arrows (K)" button and the Settings checkbox; remembered by the browser; same place on AZERTY and QWERTY, § 7.34)                                                                                                                                                                                                                                                                                                                                                                                               |
| **L** (v40)                            | the **Arrivals** window: list of the region's teleport points; clicking a name teleports there (in walk mode) or enters walk mode there (in global view). Same cycle as **H** and **I**; absent if the region has no arrival point                                                                                                                                                                                                                                                                                                                                 |

Portals only work in walk mode.

### 7.2 Firestorm keys / keys of this page

Left column: the defaults of the official viewer according to the Second Life wiki (Quick Start Guide, "Keyboard Shortcuts"), which Firestorm takes over as far as I know; they were not compared here with an installation of Firestorm.

| Command                   | Firestorm                                             | This page                                                                                                                                                 |
| ------------------------- | ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Walk forwards / backwards | W or ↑ / S or ↓                                       | W or ↑ / S or ↓ (ZQSD on AZERTY; v36: the help shows the real letters)                                                                                    |
| Step sideways             | A / D (or Shift + arrows)                             | A / D (Q / D on AZERTY)                                                                                                                                   |
| Turn                      | ← / →                                                 | ← / → (in third person: turns the camera)                                                                                                                 |
| Run                       | double press on W / S / ↑ / ↓; Ctrl+R toggles running | **Shift**, or **double press** (less than 300 ms) on W, S, ↑ or ↓, as long as the key is held. **No permanent running** (Ctrl+R reloads the browser page) |
| Jump                      | E or Page Up (short press)                            | **Page Up** (short press) or **Space** (v36: E no longer jumps)                                                                                           |
| Fly / land                | Home                                                  | **Home** or the "Fly / Land" button (v36: F no longer toggles flight)                                                                                     |
| Take off                  | E or Page Up held                                     | **Page Up** held **more than 0.4 s** on the ground: flight + climb                                                                                        |
| Go up in flight           | E or Page Up                                          | **Page Up** or **Space** held                                                                                                                             |
| Go down in flight         | C or Page Down                                        | **C** or **Page Down** held; **automatic landing** on the ground                                                                                          |
| First-person view         | M                                                     | **M** toggles first person / third person; **V** cycles through the three views (including the free camera)                                               |
| Orbit the camera          | Alt + drag                                            | **Alt + drag** (in third person, the mouse already orbits around the avatar without turning it)                                                           |
| Camera behind the avatar  | Esc                                                   | **End**, or **Alt + click** on the avatar (Esc is reserved for the browser: it releases the mouse)                                                                       |
| Camera zoom               | wheel                                                 | **wheel** (3rd person: camera distance; free camera: forwards / backwards)                                                                                |
| World map                 | Ctrl+M                                                | **Ctrl+M** everywhere; **M** alone also opens it outside walk mode                                                                                        |
| Chat                      | Enter                                                 | **Enter**                                                                                                                                                 |
| Fold the chat             | (does not exist)                                      | **B** (1.11.1, § 7.25)                                                                                                                                    |
| Enter / leave walk mode   | (does not exist)                                      | **P** or **F** (v36)                                                                                                                                      |
| Touch an object, a zone   | click                                                 | **click** or **E** (v36); a "walking into it" portal or link fires when entering its radius                                                                       |
| Teleport                  | (map, double-click depending on the setting)          | **double-click**                                                                                                                                          |
| On-screen arrows          | (does not exist)                                      | **K** or the "Arrows (K)" button hides or shows them (v46, § 7.34)                                                                                          |

Kept as they are: ZQSD / WASD / arrows, Space, Enter, G, R, V, H, I, Shift.

### 7.3 Keys: F and P, E, flight

- **F** and **P** enter and leave walk mode (from the global view as from walk mode). In the **viewer**, P places a zone in walk mode; leave with **F**, **Shift+P** or the button.
- **F no longer toggles flight.** Fly / land: **Home**, the "Fly / Land" button, or **Page Up** held more than 0.4 s on the ground. Go up in flight: **Page Up** or **Space** held. Go down: **Page Down** or **C** (automatic landing on the ground). Jump on the ground: **Space**, or **Page Up** with a short press.
- **E** is again the action key of the zones (trigger "on click" or "both"): the prompt says "click or E: …". E does nothing else (it no longer jumps, no longer goes up).

### 7.4 Keyboard layout: AZERTY or QWERTY

Walking keeps the **physical** keys (those that are Z, Q, S, D on an AZERTY keyboard are W, A, S, D on a QWERTY one): nothing changes to play. The **help** and the **Information / Status** window show the **real** letters of your layout ("Z Q S D" or "W A S D", never both at once). The layout is detected with `navigator.keyboard.getLayoutMap()` when the browser has it (Chrome, Edge; only over https or on localhost), otherwise with the browser language (fr, fr-FR and fr-BE: AZERTY; the rest: QWERTY). Visitor setting **"Keyboard layout: Auto / AZERTY / QWERTY"** (Settings, remembered); same setting in the viewer. **M** (first person / third person in walk mode, world map otherwise; Ctrl+M: map everywhere) is recognised by the **printed letter "m"**, not by the position of the key: on an AZERTY keyboard it is the real M key (before v36, it was the "," key).

### 7.5 Flight and jump

- On the ground, **Page Up**: a short press **jumps** (like Space); **held more than 0.4 s**, the avatar **takes off** and climbs as long as the key is held. When released, it stays in flight, motionless in height.
- **Home** toggles flight (v36: F no longer does); the "Fly / Land" button stays. Going down to the ground (C or Page Down) lands the avatar: flight stops by itself (v34). With `--no-fly`, none of this makes you fly: Page Up only jumps.

### 7.6 Third person

- The **mouse orbits the camera** around the avatar (yaw and pitch of the camera itself) **without turning it**; when standing still, the avatar keeps its heading: you can turn around it and see its front.
- When a walking key is pressed, **the avatar turns towards its direction of movement** (smoothed rotation, a few tenths of a second); walking forwards goes **in the direction of the camera**. The camera goes through neither ground nor wall, as before.
- **Presence transmits the heading of the avatar**, not that of the camera: turning the camera by 180° without walking changes nothing for the other visitors. First person and free camera are unchanged. **M** (or V) changes view; when switching to first person the gaze keeps the direction of the camera.

### 7.7 Flight, three views, "Go to"

- **Flight** (`--fly`, default; `--no-fly` removes it from the page and the help): **Home** takes off or lands. In flight, **Page Up** (or **Space** held, v36) goes up and **C** goes down (same speed as walking, **Shift** speeds up), no gravity, walls block as on the ground, the avatar never goes below the ground of the loaded tiles. Towards a tile not yet ready, the avatar goes on (1.16.20; before, it stopped at the edge, as on foot); it can only go down there once the tile is loaded. On landing, gravity brings it back to the ground (or onto a roof). Presence transmits the height normally. In flight, E triggers the nearby zone as on the ground (v36).
- **Views** (**V**): first person (the previous view); **third person** (the camera turns around the avatar, at 4 m, comes closer if a wall is behind it, never goes below the ground, the mouse sets the height); **free camera** (the avatar stays in place, the movement keys and the arrows move and turn the camera, **Page Up** and **C** raise and lower it, it does not go through the ground). In free camera, **V** again gives control back to the avatar (v36: **F** leaves walk mode, like **P**). The avatar is drawn with the same model as the other visitors, with the visitor's name and colour. The view is written as text in the help panel (v34: "View: third person" and "Mode: on foot" in the status block, § 7.38).
- **"Go to x, y, z"** (help panel): metres, **frame of the original model in tiles mode, frame of the page (recentred model) in single-GLB mode** (the panel says so). Formats: `68.2, 39, -823.3`; `68.2 39 -823.3`; `68,2 ; 39,0 ; -823,3` (decimal comma with semicolons). In walk mode: teleport, waiting for the tile; in the global view: the target moves.

### 7.8 Flight

**Page Up** goes up, **Page Down** goes down (in addition to **Space** held and **C**, v36), without scrolling the page. **Home** keeps the toggle. When you go down to the ground, **the avatar lands by itself** (flight stops, gravity resumes); it never goes below the ground. The **"Fly / Land"** button in the bottom bar (visible in walk mode, absent with `--no-fly`) toggles flight; its state (`aria-pressed`) and the "Mode: …" line say it as text.

### 7.9 Free camera and wheel

- **Third person**: the **wheel** sets the camera distance (from **1 to 30 m**, **4 m by default**, remembered in the browser, key `glb2html_tpsDist`), with the pull-back in front of a wall and the ground protection already in place. **End** puts the camera back behind the avatar at the default distance.
- **Free camera**: the wheel **moves the camera forwards or backwards along the line of sight**, by a step proportional to the camera-avatar distance (15 %, at least 0.5 m and at most 20 m per notch), never below the ground. The **speed of the keys** is `max(walking speed, 0.5 x camera-avatar distance)` m/s, capped at **60 m/s**; **Shift multiplies it by 3**. **Alt + drag** turns the camera around the clicked point, which comes to the centre of the view (1.16.81), and **Alt + wheel** gets closer to it or away from it (1.16.54); in the void, it turns around the avatar, the gaze on it. **End** puts it back behind the avatar, at 4 m.
- **First person**: the wheel does nothing. In all cases the page does not scroll in walk mode (over the view; the help and the status keep their scrolling).

### 7.10 Free mouse after Esc

In walk mode, when the pointer is released (Esc, or loss of focus), the page remembers **"free mouse"**, writes "Mouse: free (G or the “Capture the mouse” button to grab it again)" in the status block and **no longer asks for the lock again**: a single click, a double-click (teleport to the spot under the cursor) and a click on a zone work where the cursor is; dragging with the button held still turns the view. **Capture**: **G** key (it toggles: if the mouse is already captured, it releases it) or **"Capture the mouse"** button (bottom bar; it only captures, a captured pointer cannot click it). The state is reset each time walk mode is entered, but **a click never captures the mouse** (after v52; before, the first click captured it): capturing is always on purpose, with **G** or the button. Without capture, dragging with the button held turns the view.

### 7.11 "Recenter the view" button

In the bottom bar, outside walk mode only: the **"Recenter the view"** button restores the region's opening framing (same center, same angle, same distance as at the end of loading). **R** stays the return to the arrival point: in global view, it centers the view on the arrival point while keeping the angle and distance.

### 7.12 Running indicator, compass, resizable windows, O key

- The **Mode** line of the Information / Status window shows **"on foot · running"** or **"flying · running"** as long as running is active (**Shift** key held, or fast double press in progress), then goes back to "on foot" or "flying".
- **Compass**: at the top of the page, in the centre, the heading as text, cardinal point then degrees ("NE 45°"). It is the heading of the **avatar** in walk mode, of the **camera** in the global view. OpenSim convention: north is the **-Z** direction of the model (z = -y of OpenSim); the rotation of the region (`rotate`) is taken into account. Letters: French N, NE, E, SE, S, SO, O, NO; English N, NE, E, SE, S, SW, W, NW. **"Compass"** box in the visitor Settings (checked by default, remembered). Options of `glb2html.py`: `--compass` / `--no-compass` (config `compass`, enabled by default) and `--north DEGRES` (config `northDeg`, default 0) for a GLB that does not come from OpenSim: the offset is **added** to the heading displayed (180: facing -Z, the compass shows S). `--update` applies them.
- **Status line**: the box at the bottom of the screen gives the pace, the view and the position of the avatar, or the point looked at in the global view. **"Status line at the bottom of the screen"** box in Settings, next to Compass and On-screen arrows (1.15.286; checked by default, remembered).
- **Pulsing parentheses** (1.13.68): small "( ( • ) )" parentheses beat under the name of an avatar **whose voice you hear** (the proximity or private voice actually reaching you), under yours in third-person view when you speak, and **above the zone whose source you hear** (radio stream or music track that is playing, non-zero volume; the source that wins the arbitration). They are outlined in black: readable without relying on colour. `--no-pulse` removes them for the whole region ("Parentheses" box of the editor); there is no visitor-side box. **Limit**: video screens have none.
- **Help and Information windows**: a **right edge to drag** (resize cursor, double line on the edge) sets the width of each, from **260 px** to **70 %** of the browser window; the width is **remembered** in the browser. The text reflows and the **height follows the content** (the help's scroll bar only appears if the browser window is too low: at 260 px wide the help needs about 730 px of height). The two windows stay stacked at the bottom left: when the help loses height, it moves down to stay stuck to the information window. The 440 px / 45 % of v34 are the default values.
- **O** key: opens / closes the **Settings** window (R is already taken).

### 7.13 What the visitor sees: links behave as on the web

In the **viewer** (editing), each unlinked zone keeps its **translucent cylinder**, always visible, to find and position it (signs too); a zone linked to an element is outlined there. None of this is exported.

In the **exported page** (standalone or modular), there is **no cylinder** for web link, Home Assistant command and portal zones:

| Zone                     | What is added to the scene                                                                         | On hover                                                                                                              |
| ------------------------ | -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| **linked to an element** | **nothing**                                                                                        | the cursor becomes a **hand**, the element gets a light **outline**, a **tooltip** shows the name and the destination |
| **unlinked**             | a **discreet marker on the ground** (small flat disc of 0.4 m, semi-transparent, with a thin ring) | same thing: hand, tooltip, the marker brightens                                                                       |

The tooltip gives the **name** then the **destination**: the web address for a link, "Region: address (#arrival)" for a portal ("this region" if the destination is empty), "Command: name" for a Home Assistant command (the webhook address is **never** shown), the **stream name** for a radio (1.13.2: the one playing if it is the radio being listened to, otherwise the remembered stream (1.13.3) or the first one; without a name, the address of the stream). The **name** is the one of the language of the page when the zone has `labels` (1.13.5); for a link, the 2nd line is the **title** of the page (`linkTitle`) when it is written, otherwise `youtube.com` for a YouTube link. A **click** follows the link. A portal set to "walking into it" has no hover (it triggers by itself).

No permanent text sign: the name only appears on hover, or when you are within range ("click: …" at the bottom of the screen).

**Always show the name** (zone form, **unchecked by default**): keeps a name permanently visible, above the element or the marker; for an unlinked zone of "sign" shape, the whole sign is displayed.

*Change since v23*: unlinked zones of "sign" shape are no longer drawn in the exported page, unless **Always show the name** is checked.

### 7.14 Zone markers in the exported page

| Option          | Value                                 | Effect                                                                                                                                                                 |
| --------------- | ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--zone-marker` | `dot` (default; `discret` before v43) | previous behaviour: flat semi-transparent 0.4 m disc and thin ring                                                                                                     |
|                 | `range` (`portee` before v43)         | **thin sharp ring at the real radius of the zone**, without a cylinder; a one-pixel line is added to the flat ring so that it is still drawn from afar                 |
|                 | `none` (`aucun` before v43)           | no marker; the zone stays clickable and triggers as before                                                                                                             |
| `--show-spawns` | (none)                                | also draws the **arrivals**: small 0.3 m disc and thin ring on the ground. Without this option, arrivals are **never** drawn in the exported page (only in the editor) |

They concern portals and free zones (web link, command). Setting in the viewer: "Zones" section ("Marker of portals and free zones" menu, "Draw the arrivals" box); it appears in the summary of the command line. Config: `zoneMarker`, `showSpawns`.

### 7.15 Hover and click area of the markers

| Option                        | Radius of the hover / click area (invisible disc on the ground)                                                                                      |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--zone-marker range`         | **the radius of the visible ring** (real radius of the zone; at least 2 m for a sign): the tooltip appears when hovering over the ring or its inside |
| `--zone-marker dot` (default) | the radius of the zone limited between **0.6 m** (as before) and **1 m**                                                                             |
| `--zone-marker none`          | 0.6 m, as before                                                                                                                                     |

### 7.16 Zone tooltip and click: `--zone-info-dist`

| Option               | Config         | Effect                                                                                                                                                                                                                                                                                                                                                                                                                            |
| -------------------- | -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `--zone-info-dist M` | `zoneInfoDist` | distance, **in walk mode**, up to which the tooltip, the click and the **displayed name** ("Always show the name") of the zones work. **150 m by default since v37** (40 m in v35 and v36), from **5 to 500** (out of range: brought back to the limit). Adjustable in the viewer ("Walk" section), carried into the command line. A name further away than this distance is hidden in walk mode and reappears in the global view |

`glb2html.py --update --zone-info-dist 60` is enough to apply it to a region already published (§ 9.3).

### 7.17 Portal markers (cones): `--zone-cone`, T key

Above each zone that has one (see "Who has a cone" below), the page draws a small **cone pointing downwards** (about 0.35 m wide, 0.5 m high, tip 2 m above the centre of the zone; light neutral tint, dark outline: it can be read without depending on colour). It is added to `--zone-marker` (it does not replace it). Visible up to `--zone-info-dist` (150 m by default since v37); hovering over the cone shows the same tooltip as the zone, with the **distance** to the visitor (§ 7.18). Since v37 its **apparent size is constant** (§ 7.18). **T** shows or hides all the cones (choice remembered). `--no-zone-cone` hides them at the start (config `zoneCone`); arrivals only have a cone with `--show-spawns`. **Who has a cone (1.12.41)**: in the **unified format**, only a zone that carries `"cone": true` has one; absent or `false`, no cone. In the **old format** (zones with `type`), the optional `cone` key (1.10.16) is `true` (a cone even for an "on click" zone) or `false` (never a cone, even for a portal); when absent, the old behaviour applies: a cone for portals, radios, music and "walking into it" or "both" zones. A video screen never has a cone. It changes nothing for arrivals (`--show-spawns`) or pictures, and T still hides all the cones. In the viewer editor: the "Marker (cone) above the zone" list (follows the trigger, always, never); the zones file only writes the key when the cone is on. Reference: `REFERENCE_JSON.md`.

### 7.18 Portal marker (cone): constant size, distance

The cone keeps the **same apparent size**: its scale follows the distance to the camera (distance / 12, between 1 and 12), its tip stays at the same point and its shape does not change. It stays visible up to `zoneInfoDist`, **150 m by default** (range 5 to 500). Its tooltip adds the **distance to the visitor**, rounded to the metre and updated when you move: "Portal → château · 120 m" (in the global view: distance to the camera).

### 7.19 Occupied arrival

When the avatar is placed on a point (opening, `#spawn=`, `#pos=`, default arrival, **R**, internal portal or portal to another region, "Go to"), if another visitor in walk mode is less than **1 m** away (2 m in height), the **newcomer** is shifted to the nearest free point: rings of 1.2, 2.4 then 3.6 m, ground less than 1 m apart in height, no wall between the two points, no visitor closer than 1 m. **(Rule replaced in v37: see § 7.20; the rings are now around the occupant.)** If presence is not connected yet, the check is done again when the list of visitors arrives, only if the avatar has not moved more than 0.3 m (someone who is walking is never moved). Without a free place within 3.6 m, the avatar is placed at the requested spot. Visitors in the global view are invisible: ignored.

### 7.20 Occupied arrival, improved

The free point chosen is the one closest to the **occupant** (and not to the requested point): rings of **1.5, 2.0 then 3.0 m** around them (16 candidates per ring), same ground, wall and distance-to-other-visitors conditions as in v36; within the ring, the candidate closest to the requested point. The newcomer is then **turned towards the occupant** (the closest one if there are several). A line is written in the browser console: "occupied arrival: moved X m (ring R m)".

**Since 1.15.93**, the chosen candidate is the one closest to the point **1.5 m in front of the occupant** (along his view), no longer to the requested point: that point is almost always on the occupant, so every spot of a ring was at the same distance, the first one (east) won and you often arrived behind him. Region arrival, "Go to" and Join (§ 7.71): **face to face**. A link or portal that imposes an orientation keeps it: arrival in front of the occupant, turned as the link says.

### 7.21 Default arrival and back to the arrival point

Exact rule, **without a link** (neither `#spawn=` nor `#pos=`):

| Situation                                                           | Starting framing (camera target)                                                       | F key (without having moved the target) |
| ------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | --------------------------------------- |
| the region has a `default` arrival, no `--target`                   | **the position of this arrival**                                                       | **its point and its heading**           |
| the region has a `default` arrival, `--target` given                | the given target                                                                       | the target (as before)                  |
| no `default` arrival                                                | the target (the one from the configuration, or the centre of the extent in tiles mode) | the target (as before)                  |
| configuration written before v33 (without the `targetExplicit` key) | the target (as before)                                                                 | the target (as before)                  |

With a link (`#spawn=`, `#pos=`), the framing and walk mode happen at the requested arrival. In tiles mode, this point is the loading reference at the start.

The viewer writes `targetExplicit` as true when the target of its camera is not the default target (same test as the `--target` command line). A `default` arrival placed in the viewer therefore changes nothing for a page whose camera you framed by hand.

**Back to the arrival point**: "Back to the arrival point (R)" button or **R** key. In walk mode: teleport to the `default` arrival (failing that: to the starting target), with "Loading the ground…" if the tile is not ready, like an internal portal. In the global view: the target and the camera move to this point (same camera offset).

### 7.22 Copy my position, "Go to"

"**Copy my position**" (help panel) copies, depending on the list next to it (remembered): **URL** = the address of the page with `#pos=x,y,z,cap`; **xyz** = `68.2, 39.0, -823.3` (metres, decimal point, one decimal); **[x, y, z]** (1.12.38) = `[68.2, 39.0, -823.3]`, to paste as is into the `pos` key of a zone (`REFERENCE_JSON.md` § 11.4). The "**Go to**" field accepts both, as well as the earlier formats; with a full address containing `#pos=x,y,z,cap`, it also takes the heading. Since 1.14.4, pasting a `#pos=…` address in the address bar of a page that is already open (same page, only the fragment changes) also moves the avatar, without reloading the page; an invalid value is ignored.

### 7.23 Copy to the clipboard

All the "copy" buttons (personal link, link to my position, targeted point, target, command) use `navigator.clipboard.writeText` in a **secure context** (https, localhost), and otherwise, **over http on a public address**, a fallback: temporary off-screen field, selection, `document.execCommand('copy')`, removal. The page shows **"Copied"** for a few seconds. If everything fails, the link field stays **displayed and selected**, with "Copy failed: the text is selected, press Ctrl+C".

### 7.24 "Arrivals" window (L key)

Below the **Information / Status** window, the **Arrivals** window lists the region's arrival points (`default` first, then by name; the label replaces the identifier when there is one). On hover, a tooltip recalls its role: list of available teleport points (TP).

- **In walk mode**, clicking a name teleports to that arrival point.
- **In global view**, clicking a name enters walk mode at that arrival point.
- Under the arrivals, the group **Panels of the region** (1.16.25) lists the destinations of the teleporters of the OAR (§ 5.29).
- **L** cycles the window like **H** and **I**: hidden → expanded; collapsed → expanded; expanded → hidden. The "▾ Arrivals" title collapses or expands it. The states are remembered in the browser (keys `glb2html_spawn` and `glb2html_spawnFold`).
- A region without an arrival point has no such window; **L** says so with a message, and the help does not mention **L**.

### 7.25 Chat

- **Persistent input**: **Enter** opens the input, **Enter sends and keeps it open** (field emptied), **Esc** closes it and gives the keys back to walk mode. While it is open, letters **and arrows** stay in the text (the arrows move the cursor); after Esc the arrows move the avatar again. (Up to 1.1.8, the arrows moved the avatar while typing.) The state is written in the help. Nothing changes for those who do not use the chat.
- **Foldable block** (1.11.1): the **B** key folds / unfolds the chat block (no delay and no Settings checkbox). Folded, nothing is left on screen. A received message, or another visitor arriving or leaving, unfolds it, and it stays unfolded until it is folded with **B**; **Enter** unfolds it and opens the input. Replaying the history at connection does not unfold it. The choice is remembered in the browser (key `web3d.chat.fold`). **Input left open without focus** (1.12.20): after a message sent with **Enter** (the input stays open), a click on the scene takes the focus away from the field without closing it; **Enter** then gives it the focus back, **Esc** closes it, **B** closes it and folds the block (before, these three keys did nothing). Touch screen: "✕ Close" closes the input and folds the block. **Offline** (presence not connected), **Enter** does not open the input and writes "Chat unavailable: offline" in the chat (repaired in 1.15.109: before, a page error and nothing shown). **Tried by Klaatou** (15/11/2026): the B key and the unfolding when a visitor arrives; his system and browser are not noted. **Not tried**: a real touch screen.
- **Save the chat**: button under the chat. Downloads a UTF-8 text file (with byte order mark, readable in Notepad, Windows line endings): one line `jj/mm/aaaa hh:mm:ss | Nom | texte` per message received or sent **since your arrival**. Everything happens in the browser: **nothing is stored on the server side for you**. Note: the presence server keeps in memory the last messages of a room (`--history`, 200 by default since v37) and replays them when a visitor arrives; they are displayed but **are not in the file** (they come before the arrival).
- **Times (1.14.23)**: "Times" button under the chat. It shows or hides the time in front of each message (`hh:mm`, or `jj/mm hh:mm` if the message is not from today); the choice is remembered on the device. Hovering a message gives a bubble with the full date. The time is the presence server's, including for the history replayed on arrival; otherwise the time the page received it. Copied text is not modified.
- **Length of the messages (1.16.100)**: 500 characters at most, in the chat and in private (200 before); the presence server can set less (`--max-chat`), and the page follows its limit. The bubble above the avatar shows the whole message; a long text is written smaller in it, in a slightly wider bubble.
- **Clickable addresses (1.17.24)**: an `http(s)://` address written in the chat or in private becomes a link, in the history too. That of a region of the same site opens in the same tab, like a portal, with your nickname (**Ctrl + click**: new tab); the others open in a new tab.
- **Enlarging handle (1.14.23)**: the small ◤ square at the top left of the chat block. Dragging left and up widens the block and lengthens the log; the size is remembered on the device, a double-click restores the original size. Not shown on touch screens.
- **Private messages** (1.12.30; click on the avatar: 1.12.31): in a room whose server accepts them (no `--no-dm`), a visitor **who is walking** writes to another: **click his name** in the chat, **click his avatar or name** in the scene (a question "Send a private message to X?" guards against an accidental click), the **Message** button of the "Visitors" window (§ 7.71, 1.15.92), or type **`/mp pseudo message`** in the input (without a message, `/mp pseudo` just opens the window; `@` completion helps). Each correspondent has **his own floating window** (draggable, **–** minimizes, **✕** closes). An incoming DM opens its window **minimized and blinking** (inverted header, no colour), without taking focus or interrupting the walk; click **–** to expand it. **Closing a window does not delete its text**: everything stays in the page, **with no limit while the page is displayed**, and comes back when the window is reopened (click the name, new DM); at most 8 windows are open at once (the oldest are minimized). **Save** (in the window) downloads that conversation as a UTF-8 text file, like the chat. **Ignore** (in the window, or `/ignore pseudo`) hides that person's **DMs, chat messages and bubbles**; the list is kept **in this browser** (local storage `web3d.ignore`), survives a reload and a name change, but not a change of browser or identifier; **Stop ignoring** someone (1.15.108): **click his avatar or name** in the scene (question "You are ignoring X. Stop ignoring him?", asked even when the server refuses private messages, and even if he is the only other visitor), the **Restore** button of the "Visitors" window (§ 7.71), **Ignored (n)** of a private message window (which lists the people and restores them), or `/unignore pseudo` (`/unignore all` or `/unignore tous` for everyone). The `/mp`, `/ignore` and `/unignore` commands are recalled in the Chat group of the help (H); their answer (confirmation, unknown name, usage) is written **in the chat**, as a system line, and in the message at the top of the screen (1.15.109; before, only that message, far from the chat: a tester thought `/unignore` did nothing). This top message stays 6 s (4 s before 1.15.109). Limits: the history replayed on arrival is not filtered; a visitor without a persistent identifier is ignored only for the length of his connection; the server neither keeps nor logs the DM text (only the sender → recipient pair appears in the console).
- **Mentioned nickname**: when your nickname appears in a received message **as a whole word**, ignoring case, with or without `@` in front (`@alice`, `ALICE,`, `l'alice` yes; `Alicex`, `Alicia` no), the message is shown **in bold and preceded by "@"**, the **author's bubble blinks** 6 times (visible 150 ms, hidden 150 ms) and a **short beep** is played (Web Audio, moderate volume, no file; only after a first interaction with the page, a browser rule). Three boxes in "Settings": bold, blinking (checked by default), sound (unchecked by default), remembered in the browser. No change on the server side. Everything is redundant with the text: nothing depends on colour.
- **`@` completion**: when the text ends with `@` followed by letters, a list of **at most 5 nicknames** (online visitors whose nickname starts with these letters) is shown above the input; **up and down arrows** to choose (the choice is marked by `▶`, in bold and inverted), **Tab or Enter** insert `@Pseudo ` (Enter does not send while the list is open), **Esc** closes the list without closing the input. Empty list: nothing is shown.

### 7.26 Chat counter

The number in brackets in the tab title ("(3) Region") and on the "Chat" button counts the messages from other visitors received while the chat is closed or the tab hidden (the history replayed on arrival is not counted); it goes back to zero **when the chat is opened**, even without reading the messages (intended behaviour).

### 7.27 Mentioned nickname: continuous blinking

When a message mentions my nickname, the alert blinks on **my page only**: half a second visible, half a second hidden, on the **author's name label** (which stays even when his bubble has disappeared), his **bubble** if it still exists, and the **message line** in the chat. **Without a time limit**: the blinking goes on until my first action (key, click, movement of the avatar, sending a message), then everything stays visible. Several mentions before my action all blink. The text is not just a colour: the element disappears and reappears. (Replaces the 6 blinks of 300 ms of v33.)

### 7.28 Nickname, personal link, launch page

- **`#name=PSEUDO`** in the address sets the nickname (remembered in the browser); portals and the map already add it.
- Settings → **"Copy my personal link (keep it SECRET!)"**: gets a reserved nickname back on another device or browser; opening this link there is enough. The button copies the address of the page with `#name=PSEUDO&key=CLE`, where CLE is the **identity key of the browser** (32 hexadecimal characters, `glb2html_uid`, the one the server associates with the reserved name). **This link is a secret: whoever opens it takes the identity** (the reserved name). When opening, a key in the right format becomes the browser's; if this browser already has a **different** one, a message on screen asks for confirmation before replacing it. The key is then **removed from the visible address**. A key in the wrong format is ignored (and removed). No change to the server.
- **Map page** (`--map-page`): **"My nickname"** field at the top, remembered in the browser; the links to the regions get `#spawn=…&name=PSEUDO`.

### 7.29 Avatar colour (client and server)

Settings → "Choose my avatar's color": the value is remembered in the browser and **sent in the `hello` message** (integer from 0 to 0xFFFFFF). `presence_server.py` accepts it if it is **an integer between 0 and 0xFFFFFF**; otherwise (out of range, float, text, boolean, null, list) it **rejects it silently** and picks a random colour, as before, then broadcasts it as the current colour. An old client (without colour) works; an old server simply ignores the field. Since v34, the change is **sent at once** (§ 7.30). **The displayed name stays the main marker** (label above the avatar); nothing is based on colour alone. The avatar's **shape** (pin, humanoid, robot, soft animal; male or female) is chosen next to the colour: § 7.69.

**To do on the server side: restart `presence_server.py` with the new version** (the chosen colour is only taken into account by v33 of the server). Typical command (a single line, to adapt to your options):

```
python .\presence_server.py --host 0.0.0.0 --port 8765 --log presence.log --log-days 30 --log-ip raw
```

(Since v37 the recommended launch example is `python .\presence_server.py --log presence.log --log-ip raw --log-days 0`; see § 10.21 for `--log-days 0`, the chat history and personal data.)

### 7.30 Live colour

Changing the colour in the Settings while connected sends `{"t":"color","color":N}` (at most every 300 ms, the last value is always sent). `presence_server.py` accepts an **integer from 0 to 0xFFFFFF** (otherwise silently ignored), ignores two changes less than 0.2 s apart, updates the visitor and broadcasts `{"t":"color","id":…,"color":N}` to the others; a visitor arriving afterwards gets the updated colour. The visitor's own avatar (third-person view) takes it too. Compatible: an old server ignores the message, an old client does not send it. **Restart `presence_server.py`** to benefit from it.

### 7.31 Sounds

Visitor settings: **Sounds** section: general **"All sounds"** box (checked) with a **volume** from 0 to 100 (50), then, under **Alerts**, four checked boxes: "Chat: my nickname is mentioned", "Chat and private messages: new message" (one note; for a chat message, when the page is not focused; for a private message, when its window is minimised or the page is in the background; for a private voice request, always; hidden tab or another window in front; never for your own messages nor for the history reloaded on connection; at most one beep every 2 s; if the message mentions you and the "mentions" beep is checked, only that one sounds), "A visitor arrives" (two rising notes), "A visitor leaves" (two falling notes). The sounds are synthesised (Web Audio), without files; the arrival and departure sounds only concern visitors **in walk mode** in your room (never spectators, never you, never those already present when you arrive), at most one arrival sound and one departure sound every 2 s. `tests/chat_bip.py` (real presence server, fake audio context) checks the message beep. The browser only allows sound after a first action on your part on the page. The old beep settings (key `sound`) are ignored.

### 7.32 Status line

An always visible line gives, without opening the Information window: the **mode** in bold ("Walking" or "Overview"), then while walking the gait (on foot, flying, running), the view (first person, third person, free camera) and the `x y z` position; in the overview, the target. It sits at the bottom centre; on a screen narrower than 1361 px, and on a touch screen, it moves to the top, under the compass (and under the name box). No information in it is carried by a colour.

### 7.33 On-screen arrows

A pad of 3 x 3 buttons, above the status line, is clicked with the mouse or touched with a finger. **Press and hold = key held**: the movement lasts as long as the button is pressed.

While walking (the arrows reuse the keyboard keys: walking does not change):

| Row    | Left                            | Middle                                                       | Right                                    |
| ------ | ------------------------------- | ------------------------------------------------------------ | ---------------------------------------- |
| top    | turn left (←)                   | forward (Z or W, ↑)                                          | turn right (→)                           |
| middle | step left (Q or A)              | **Run**: one click turns it on, another turns it off (Shift) | step right (D)                           |
| bottom | up, while flying only (Page Up) | back (S, ↓)                                                  | down, while flying only (Page Down or C) |

In the overview:

| Row    | Left               | Middle                                  | Right               |
| ------ | ------------------ | --------------------------------------- | ------------------- |
| top    | turn the view left | move the view forward                   | turn the view right |
| middle | move the view left | **recenter the view** (opening framing) | move the view right |
| bottom | zoom out (−)       | move the view back                      | zoom in (+)         |

Moving and zooming do different things: **move** slides the camera and the target together, at constant height and distance (the landscape scrolls, tiles load around the new point); **zoom in / out** keeps the target and only changes the camera distance, like the wheel.

The middle of the pad replaces the "Recenter the view" button: that button only comes back in the bar when the arrows are hidden. While walking, a captured mouse (with **G** or the button) cannot click the arrows: **Esc** or **G** frees it, **G** or the "Capture the mouse" button takes it back.

The zone prompt and the light rendering offer move up above the pad.
**Movable pad** (1.11.24): a **handle** above the pad moves it when dragged (mouse and finger); a **double-click** on the handle puts it back in place. The position is kept by the browser (key `glb2html_padPos`), clamped back if the window gets smaller, and included in the layout file (§ 7.44): save, load, everything as on first launch. **Not tried**: touch on a real device.
### 7.34 Hiding or showing the arrows

Three ways, which do the same thing and are remembered by the browser: the **K** key (same place on AZERTY and QWERTY), the "Arrows (K)" button of the bar ("Arrows (K): hidden" when they are; on a touch screen, the "Arrows" button of the column), and the "On-screen arrows (K)" checkbox in Settings. The arrows are shown by default.

### 7.35 Touch screen (phone, tablet)

The page switches to touch mode when the browser reports a touch screen as the main pointer ("Touch controls" setting: Auto; Yes forces touch mode, No refuses it, for example on a computer with a touch screen). In touch mode:

- the button bar is replaced by a **column of buttons** at the bottom right: "Walk" ("Exit" while walking), "Jump", "Fly" ("Land" while flying), "View", "Chat" (with the number of unread messages), "Arrows", "Menu"; the active button has a thick border;
- the **menu** offers: Help, Information, Arrivals, World map, Back to arrival (while walking), Recenter the view (when the arrows are hidden), **Deleted (n)** and **Modified (n)** (while walking, when there are any; the second for the creator only: § 7.72 and § 7.74) and **Full screen** when the browser allows it (not on iPhone, where Safari only grants it to videos);
- the Help, Information and Arrivals windows are **folded on opening** (without changing the remembered setting) and have a **✕** button to close them;
- the arrows are large (56 px), at the bottom left;
- while walking, **dragging a finger** on the scene looks around: you pull the scenery (finger to the right, gaze to the left); a tooltip explains it on the first walk. In the overview, the gestures are the same as before (one finger: turn; two fingers: move and zoom);
- "Chat" opens a real input field (the phone keyboard opens) with "Send" and "✕ Close"; arrows and column hide while typing;
- landscape orientation is supported: the column switches to two or three columns;
- "Capture the mouse" does not exist (nothing to capture with a finger).

On a small phone screen, the page remains busy: windows and chat can be closed to clear the view.

### 7.36 Tooltips

Every button of the bar and every arrow has a tooltip: its role and its key (the letter follows the keyboard layout). On a touch screen, **a long press** (half a second) shows the tooltip; on a single-action button, the long press does not trigger the action.

### 7.37 Not tested (v46)

A real phone, a real tablet, iPhone and iPad, Edge, Windows, real full screen.

**Tried since (03/12/2026)**: an **iPad** (Safari), by a tester, in the concert region: touch mode, button column, walk mode, **flying**, all movements, chat (the tablet's keyboard), the world map, going through a portal to PalmIsland. She visited everything. **Still not tried**: a phone, Edge, Windows, full screen (absent on iPad), the arrow pad moved by its handle (the tester did not mention it).

### 7.38 Selectable help panel and status block

- The **help text** (**H** key) can be selected with the mouse and copied with **Ctrl+C**, without a "copy" button; **Ctrl+C is no longer intercepted** by walk mode (the **C** key alone still goes down in flight). The help receives the mouse: hovering over zone markers no longer works **under** the help, it works everywhere else. Its size is limited (width of at most 440 px and 45 % of the window, height of 42 % of the window with scrolling).
- New **status block**, separate from the help, below it, with selectable text too: `View: …` (first person, third person, free camera, or global in orbit), `Mode: on foot` / `Mode: flying`, `Mouse: …` (§ 7.10), `Position avatar: x … y … z … · yaw … rad` (the `yaw`, in radians with 2 decimals, is the orientation: the same value as the `yaw` of "Copy my position" and of the zones; in the global view the "Position target" line has no `yaw`), then the lines of the tiles and of the overview. The help only keeps the keys and the settings.
- **H** hides the help alone (the status stays). **I** hides or shows the status block (choice remembered in the browser, key `glb2html_state`).
- The label "View: third person · on the ground" is replaced by two lines: "View: third person" and "Mode: on foot".

### 7.39 Help in groups, collapsible panels

- The help is written in **short groups**, one line per group, without sentences: **Movement**, **Flight**, **View**, **Mouse**, **Chat**, **Zones**, **Page** (in the global view: **Global view**, **Walk**, **Zones**, **Page**). The mention "Ctrl+C copies" and the explanation of the selection are gone; the text stays selectable.
- (1.11.1) In each line, the text before the first ":" (keys, gestures) is in **bold**; group titles are in bold capitals. The **Chat** group gains the line "B: fold / unfold the chat block" (§ 7.25); "arrows: walk" replaces the old wording for movement. **Tried by Klaatou** (15/11/2026).
- The help and the status block each have a **title bar** ("▾ Help", "▾ Status"): a click **collapses** it ("▸ Help", only the bar stays) or expands it. The title says the state as text (arrow and `aria-expanded`), never by colour. The collapsed or expanded state is **remembered in the browser** (keys `glb2html_helpFold` and `glb2html_stateFold`). **H** and **I** still hide the help and the status completely.
- The "Leave the walk (F)" button is removed (the **P** key is enough). In the global view, the button is called "Walk (P)".

### 7.40 Help and information: three steps

The "Status" window is called **Information / Status**. **H** (help) and **I** (information) cycle the window: **hidden → shown expanded**; **collapsed → expanded**; **expanded → hidden**. A click on the title bar collapses / expands; the state (hidden, collapsed, expanded) is remembered in the browser.

**Closing cross** (1.15.297): the Help, Information and Arrivals windows have a **✕** button at the top right, on a computer too; before, it was visible only on a touch screen. The key (**H**, **I**, **L**) opens the window again. The About, World map and Visit log boxes have the same cross at the top, in addition to their "Close" button. Tested: `tests/v46.py`, `tests/v35.py`, `tests/apropos.py`.

### 7.41 "Full manual" link and diagnostics tooltip

The help window (**H**) ends with a **"Full manual (online)"** link to this manual on GitHub, in French if the page is in French, in English otherwise (an Internet connection is needed). The viewer has the same link under the "Copy diagnostics" button. That button now has a tooltip explaining what it copies and what it never copies.

### 7.42 Window tooltips

On hovering the title, each window gives its role and its key: **Help** (H), **Information / Status** (I), **Arrivals** (L), then how to collapse it, move it and put it back in its stack. The **Settings** button has its tooltip too (O).

### 7.43 Movable windows

The **Help**, **Information / Status** and **Arrivals** windows move by **dragging their title**. There are two stacks:

- **the left stack**, at the bottom of the screen: the original place of the three windows;
- **the right stack**, below the **Settings** button: when Settings opens, it moves down by as much; when it closes, it moves back up.

A window dropped on a stack docks to it, at the height where it is dropped. Dropped elsewhere, it stays **free**, exactly where it was put, above the view. A **double-click on the title** sends it back to the last stack it was docked to (the left one if it never knew another). If the browser window shrinks, a free window is brought back on screen; its remembered position does not change.

A **click** on the title still collapses or expands the window, but **250 ms after the click** when made with the mouse: a double-click therefore does not collapse it. The right edge keeps its v37 role (drag to change the width); the width of the Arrivals window can be set too. The **bottom right corner** (1.16.26) sets the width and the height of the four windows Help, Information, Arrivals and Sound, remembered by the browser; a window with a shorter content keeps its height. In the left stack, anchored at the bottom, the window grows upwards.

### 7.44 Remembered layout and layout file

The layout (stack or position of each window, order in the stacks) is remembered by the browser (key `glb2html_layout`), together with the open / collapsed states and the widths. It depends on the browser and on the page address.

In **Settings**, **Window layout** section:

- **"Save the layout"** downloads a `disposition.json` file (Downloads folder, or the location the browser asks for);
- **"Load a layout"** opens the file picker and applies the chosen `.json` at once, without reloading the page. A file that is not a layout is refused and nothing changes;
- **"Everything as on first launch"** (1.15.286; "Original layout" before) puts the windows (Help, State, Arrivals and Sound, § 7.66) back in the left stack, the arrow pad, Settings, Quality and Display back in place, clears the widths and the sizes, and **opens again what was closed or folded**: help, information, Quality and Display boxes, compass, arrows, status line, about. The other settings do not change.

A web page cannot write on its own into a file chosen in advance: saving therefore goes through a download.

### 7.45 Light rendering

Without a graphics card (software rendering, for example "Microsoft Basic Render Driver" in Edge), or on a very large region, every frame is expensive and the page responds slowly. **Light rendering** makes the image lighter: fewer pixels computed, fewer frames per second and, in global view, the overview only.

**Effect suggestions (1.12.28)**: when the page suggests light rendering or the reflections, it no longer asks the question outright: a **blinking icon** (✦, black and white, steady if the system asks for less motion) appears at the top right, next to "Settings". Clicking the icon shows the question(s) (Yes / No), which behave as before. Settings > **"Effect suggestions: blinking icon / message"** (remembered on the device): "message" shows the questions right away, without an icon.

**"Quality" box and merging of objects (1.14.22)**: at the top right, under "Settings", a box groups the three settings that lighten or weigh down the image, applied live: **High resolution**, **Light rendering** and **Merge objects** (hover a line for an explanation bubble). One line gives the result in figures: draw calls, triangles, frames per second. **Merging** joins, at load, the opaque objects that share a material, in 16 m cells: the image does not change, but the number of draw calls drops (demo regions: from 3,493 to 991 for the concert hall, from 1,469 to 689 for PalmIsland, no effect on ShowRoom3D). Transparent or invisible objects, zones, the names ignored by walk mode and tiled regions are left alone; unticking the box restores the original state. **Light rendering** includes the merge. The box is open on the first visit, then folded; the **×** (in the open box) removes it, and Settings > **"Show the Quality box"** brings it back (remembered on the device, region by region). The merge is also in Settings. If the page measures slow (over 50 ms per frame), the light rendering offer is made even with a graphics card.

**Detailed scenery (1.16.21)**, in the same box, for a tiled region: **Normal** (200 MB and 8 million triangles of tiles, as before), **Far** (double) or **Very far** (triple). Farther needs more graphics memory. Default: Far on a computer with at least 8 GB of memory, Normal elsewhere and in light rendering. The choice is remembered by the browser. A region whose creator lowered `tileMaxMB` or `tileMaxTriangles` keeps its limits.

**Details on the box (1.14.24 to 1.14.30)**: unchecking "Light rendering" (box or Settings) puts the resolution, the frame cap, the overview-only mode and the anti-aliasing back to normal, but **leaves merging as it is** (checking it always turns it on, as the tooltip says). The box's tooltips open on hover or keyboard focus, never for the focus left by a mouse click. In the measurement line, the frames per second (or "still image") go on their own line. **Settings no longer runs off the screen**: the button, the box and the panel form a column limited to the window height, and the panel scrolls inside it.

**Lights (1.15.9, 1.15.101)**: the spotlights of `light` zones (§ 5.25), the OAR's lights and the glow of fullbright objects (§ 5.26) are off in light rendering. If the region has some, the Quality box gets a **"Lights"** box ("Spotlights" before 1.15.101) that turns them on or off in both modes (unticked in light rendering, ticked otherwise). A region that has none sees the same box as before.

**"Display" box (1.16.39)**: below the Quality box, folded at first.

- **Marks through the walls**: one box per kind (portals and teleporters, doors, lamps, vehicles, seats), **all unticked at first**. A box is there only if the region has that kind of object. Ticked, it puts on the picture the sign, the name and the distance of the **30 nearest marks**, all kinds together; a label that would cover a nearer one shrinks to its sign. In a region in tiles, the seats are known only in the loaded parts; the other kinds are seen from afar. The choice is kept by the browser, for all the regions.
- **Cones of the zones (T)**: nothing changes; the zones whose `cone` key is true show theirs on arrival.
- **Sounds** and **Clickable zones** (1.16.44): two more kinds of markers. Sounds: ambient, music and radio; a muted sound says so. Their marker on the ground follows the same box: unticked, as at the start, it is hidden and can no longer be clicked (1.16.101). A click on the marker of an ambient sound mutes it or brings it back for everyone. Clickable zones: links, commands, images with a link, video screens, and since 1.16.45 fires, smokes, fountains and objects that change picture; a click on the marker of a fire puts it out or lights it again.
- **All** and **Distance** (1.16.47): the first box ticks or unticks all kinds of markers; the slider shows only those within this distance (from 5 to 300 m, last notch: no limit). The 30 nearest remain the maximum. Choices kept by the browser.
- **Long click on a marker** (1.16.47): a small menu with **Go closer**: the avatar stands in front of it, facing it, at the clearest place from which it can be seen. From the global view, the walk starts there. For a sound, the creator also has **Delete** (§ 7.72). The long click also works on the disc or the cone of a sound.
- **Put out all fires** or **Light all fires** (1.16.44): any visitor can do it (1.16.57; before, the creator only), and the effect is for everyone.
- **Metallic reflections** (1.16.42): current strength and number of metallic materials loaded; the box turns them on or off. It is the same setting as the slider of Settings.
- **Display**: the boxes of the section of the same name in Settings (§ 7.48), always in agreement with them.
- **Clean screen**: everything disappears except the region (cones and marks included), the keyboard and the mouse still work. **Esc** brings the buttons back, like a **long press** with a finger, or the Enter key when it opens the chat; otherwise they come back by themselves after 30 s (adjustable: 10 s, 30 s, 60 s, 300 s, never).
- The cross hides the box; Settings > Display > **"Display" panel** brings it back.

**Quality and Display windows (1.16.39)**: both move by dragging their title, grow or shrink by the bottom right corner, and go back to their place with a double-click on the title. Place and size are kept by the browser and by the layout file (§ 7.44). **Not tried**: Windows, Edge, a real touch screen.
**OpenSim scripts and objects (1.15.239, section of Settings since 1.15.286)**: one box per animation taken from the OAR: **"Animated textures"** (frame-by-frame texture animations, `--anim-play`), **"Spinning objects"** (§ 3.4, 1.15.238), **"Flickering flames"** (§ 5.26), **"Particles"** (§ 3.4, 1.15.243), **"Flexible prims"** (§ 3.4, 1.15.261), **"Programmed movements"** (§ 3.4, 1.15.269), **"Doors that open"** (§ 5.28, 1.15.272) and **"Floating texts"** (§ 3.4, 1.15.263). Also there: **"Walls that stop the light of lamps and spotlights"**, the strength and the number of the region's lights, and the spotlight bodies (§ 5.25, § 5.26). A box only appears when the region has something to use it on (in tiles, as they arrive), and the section is hidden when there is none. All are checked by default; **light rendering unchecks them** (except "Floating texts" and "Doors that open") and unchecking it checks them again. Unchecking a box puts the texture back on its rest frame, the object in its position from the file or the flame at its base intensity, and the page no longer redraws for it. The choice is remembered by the browser for the whole site, with the light rendering settings. The "Animated textures" box also controls the continuous texture scrolls, rotations and zooms (§ 3.4, 1.15.241).

In **Settings**, the **"Light rendering"** box sits below **"High resolution"**. Checking it applies the recommended values; unchecking it restores the page's normal values. The choice is remembered by this browser, for this region.

### 7.46 Fine settings

The **"Fine settings…"** button, next to the box, opens a small window to the left of Settings; it hides when Settings closes. Each setting applies at once, whether the box is checked or not:

| Setting                     | Normal                              | Recommended | Effect                                                          |
| --------------------------- | ----------------------------------- | ----------- | --------------------------------------------------------------- |
| Render resolution           | 100%                                | 50%         | fewer pixels computed; the browser enlarges the image, blurrier |
| Frames per second (at most) | no limit                            | 15          | leaves the browser time between two frames (windows, keyboard)  |
| Global view: overview only  | no                                  | yes         | outside walk mode, no detailed tile is loaded                   |
| Detailed tile radius        | the page's (`--tile-radius`, 150 m) | 80 m        | fewer tiles around the avatar                                   |
| Antialiasing                | yes                                 | no          | smoothed edges; applied on the next page load                   |

The two tile settings only appear on a region split into tiles. **"Recommended values"** restores the five values of the "Recommended" column. **"Default values"**, at the bottom of Settings, also returns light rendering to the page's values, the metal reflections to 0 % and the reflections offer (§ 7.65). The recommended values are an estimate: they have not been measured on Edge in software rendering.

With the overview only, detailed tiles load when entering walk mode and go away when leaving it. Zones linked to an object of a tile are therefore only visible in walk mode.

### 7.47 Automatic offer

When the page sees rendering without a graphics card ("Basic Render Driver", "SwiftShader", "llvmpipe"), a message at the bottom of the screen, above the buttons, offers to turn on light rendering: **Yes** applies the recommended values, **No** keeps normal rendering. The question is asked only once; you change your mind in Settings.

### 7.48 Settings window: sections, tips, place and size (1.15.280, 1.15.286)

The settings are arranged in **framed sections**:

- **Quality and files**: high resolution, light rendering and its fine settings, merging, metal reflections, effect suggestions, compressed export;
- **Display**: compass, on-screen arrows, status line, Quality and Display boxes, night, image zone numbers, about;
- **OpenSim scripts and objects**: animations taken from the OAR, walls and lights of the region (§ 7.45);
- **Sea**: shown, animated, waves, height;
- **Sounds**: all sounds and their volume, sources (radio, music, videos), ambience, alerts;
- **Avatar**: colour, shape, personal link;
- **Chat**: number of messages kept, nickname mentioned;
- **Controls and language**: keyboard, touch controls, language;
- **Window layout**: save, load, everything as on first launch (§ 7.44).

A line only appears if the region has a use for it, and an empty section is hidden. **"Default values"** is at the bottom of the window.

- **"?" tips**: at the end of every line, an explanation opens on hover, on click or with a finger. Clicking the "?" does not change the box.
- **Place**: the window moves by its title.
- **Size**: drag the bottom right corner. Two columns if the window is wide enough, otherwise one, with scrollbars if needed: a small window lets you see the effect of the settings in the region.
- The place and the size are kept by the browser (`glb2html_optsPos`, `glb2html_optsSize`) and by the layout file. **Double-click on the title**: original place and size.
- **Tested**: `tests/reglages_fenetre.py` and `tests/reglages_zones.py`, in the five languages, with a phone size. **Not tested**: a real touch screen.

### 7.49 Page language

The whole interface (help, settings, information, prompts, loading and error messages, chat, map, "world map" page, viewer) exists in **French** and in **English** (complete) and in **Italian**, **German** and **Spanish** (translated by Claude, not reviewed by native speakers; the Python tools have none of these three, see § 7.50). Visitor setting **"Language / Langue"**: **Auto** (the first language of `navigator.languages` that is available, otherwise English), then each available language. Changing the language reloads the page. The **`#lang=en`** parameter (or `#lang=fr`, `#lang=it`, `#lang=de`, `#lang=es`, `#lang=auto`) in the address takes priority and is remembered; it combines with `#spawn=`, `#pos=`, `#name=`. The texts **you** type (zone names, signs, nicknames) are never translated.

### 7.50 Language of the Python tools: `--lang`, `WEB3D_LANG`

`glb2html.py`, `glb2tiles.py`, `oar2glb.py`, `extraire_batiments.py`, `iar2oar.py`, `diag_carte.py`, `oars2site.py`, `renommer_region.py`, `ou_est.py`, `verif_radios.py`, `config_regions.py`, `web3d_gui.py` and `presence_server.py` (and `glb-stats.py`, used by `glb2tiles.py`) show their messages, warnings, errors and help (`--help`) in French or in English. **Choice of language**: `--lang fr`, `--lang en` or `--lang auto` (default); otherwise the `WEB3D_LANG` environment variable; otherwise the system language; otherwise English. `--lang` takes precedence over `WEB3D_LANG`. The options themselves (`--budget`, `--exclude`…) and the moderation commands of the server (`list`, `kick`, `ban`, `bans`, `unban`, `help`, and their French equivalents) do not depend on the language. Output files (JSON, tool logs) keep their keys; the logs are written in the chosen language. **The tools exist in French, English, Italian, German and Spanish**: `--lang it`, `--lang de`, `--lang es`, or a system in one of these languages (since 1.14.3 the 1052 `py.*` keys are translated; Italian, German and Spanish are translations by Claude, not reviewed by native speakers; a missing key falls back to English, then to French).

**Standalone files**: `build.py` embeds the texts of `src/i18n/*.json` (`py.*` keys) in each tool of `dist\` (only the texts of that tool and the common texts, since 1.4.10): a tool copied alone to another machine keeps all its languages (a build choice). From the sources (`tools\`, `src\`), the tools read `i18n_py.py` and `i18n\` next to them or in `src\`. Adding a language: § 7.51, no code to change. A new option of a tool must have its `py.*` key in **both** files (`python tests/i18n.py` checks it); `python build.py` regenerates `docs/REFERENCE_OPTIONS.md` (as does `python gen_reference.py`, by hand; French then English in each "Effect" cell), `python tests/doc_options.py` checks that no option is missing from it and that no description is empty.

### 7.51 Add a language (without touching the code)

1. Copy `src/i18n/en.json` to `src/i18n/<code>.json` (the code is that of `navigator.language`: `de`, `es`, `pt`…).
2. Translate the **values** (never the keys). `_name` = the name of the language in that language ("Deutsch"). `{0}`, `{1}`… are markers to keep as they are (they can move); keys ending in `.one` / `.other` (plural) can also have `.zero`, `.two`, `.few`, `.many` if your language needs them. A missing key is replaced by English, then French, then the key itself: a partial translation works (as it was for the `py.*` keys of Italian, German and Spanish before 1.14.3).
3. Keys starting with `page.`, `core.`, `viewer.`, `map.` and `common.` are those of the pages and the viewer; those starting with `py.` are those of the Python tools (`--lang`, § 7.50).
4. Build with `python build.py` (the language folder is chosen with `--i18n DOSSIER`): the "Language / Langue" list offers the new language, the pages and the tools of `dist\` embed it. No code to change. `python tests/i18n.py` checks the language files: French and English have **exactly the same keys**; another language may be incomplete but has **no key unknown to French**, no empty value, a `_name` and **the same markers** as French for the keys it translates; no unused key in the code.

### 7.52 Link parameters after `#`

The separator is **`&`**; **`#` is also accepted**: `#name=Klaatou&lang=en` and `#name=Klaatou#lang=en` are equivalent (`name`, `lang`, `spawn`, `pos`, `key`). A single function (`hashParams`) reads the link in the page, the shell and the map page.

### 7.53 "Copy diagnostics" button

At the bottom of the **Information / Status** window (**I** key), the **"Copy diagnostics"** button copies to the clipboard a text to paste as is into a help conversation: it replaces readings from the F12 console. The button stays visible when the window is collapsed; it does not keep the focus (Space and Enter stay with walking and the chat). The same button is at the top of the viewer panel (`glb-viewer.html`). The **Status** window also shows the line **"Version: page X · configuration Y"**: X is the version of the page (that of `index.html` for a shared-shell site, of `glb2html.py` for a standalone page), Y the `version` key of `NOM.config.json`, written when the region was prepared: it does not change when `index.html` is replaced. (The Help window used to show this second version under the name "glb2html", which was misleading.)

The text contains: the code version (and the region configuration version if it differs), the date, the time since opening, the page address, the language, the keyboard, the browser, the window size, the graphics card as seen by WebGL, the rendering of the last frame (triangles, draw calls, geometries, textures), the JavaScript memory (Chrome and Edge only), the tiles (ready, loading, failed) and their timings (first and last ready, median and maximum per tile), the lines shown in the Information / Status window, the presence status, then **the last 10 errors and warnings** of the page (uncaught errors, rejected promises, `console.error`, `console.warn`, files that fail to load).

**Nothing private**: the host of the page and of any server is replaced by `ADRESSE`, and so are IP addresses; the `#` part of the address (nickname, key) is never copied.

Since 1.10.9, a click copies the text **and shows it in a "Diagnostic" window** in the middle of the screen: selectable read-only text, the copy message at the top, a cross or Esc to close it; another click reopens it and updates the text. Since 1.10.10 its width follows the content (820 px at most, 90 % of the screen), so does the height of the text area (80 % of the screen at most), it can be resized in both directions (bottom-right corner) and long lines wrap. If the browser refuses to copy (page over `http://` other than `localhost`), the message says so and the text is selected in the window: **Ctrl+C**. The window hides the middle of the screen: close it before looking at the page image. The text also contains the "Metal reflections" line (§ 7.65). A page built with `--no-walk` has no Information / Status window, hence no button.

### 7.54 Diagnostics (v42)

"Copy diagnostics" adds two lines: the current light rendering settings, and the number of frames rendered per second over the last 5 seconds, with what forces continuous rendering (animated sea, other visitors, walk mode, tiles loading; "nothing" when the page only redraws on demand).

### 7.55 Diagnostics (v45)

"Copy diagnostics" adds the "Presence connection" line: whether the connection opened (yes or no), last closing code and last reason. Addresses stay replaced by `ADRESSE`.

### 7.56 Diagnostics (v46)

"Copy diagnostics" adds the "Touch controls" line: touch mode yes or no, setting, touch screen detected, number of touch points.

### 7.57 The page says why presence was cut

When the connection to the presence server closes, the presence line (Information / Status window, viewer panel) no longer always says "server unreachable": it gives what the browser knows.

- **the connection never opened**: "connection never established (check address, port or firewall)";
- **the connection had opened, then the server or the network cut it**: "connection opened then closed (code N)", followed by the reason sent by the server when it gives one;
- **the browser refused to create the connection** (https page with a `ws://` address, or forbidden port): "refused by the browser".

Limit: the browser never gives the cause of a connection that does not open (code 1006, no reason). The page therefore cannot tell an unknown name, a closed port, a firewall or a browser block apart; only a server that cuts an already open connection supplies a code and a reason.

### 7.58 Presence connection attempts

When the page cannot reach the presence server, it retries at increasing intervals (1.5 s, 3 s, 4.5 s, up to 15 s). It now **stops**: after **5 attempts** if the connection never opened (wrong address, server off, firewall), after **12** if it had opened and was then lost (server restart). The name box then says "attempts stopped: reload the page to try again". Switching to walking again makes one more attempt. The numbers are the `PRES_TRIES_NEVER` and `PRES_TRIES_LOST` constants in `core.js`.

### 7.59 Browsers

Tried in Chromium (`tests/v45_lib.py`). **Firefox: Klaatou tried the display of regions and maps (12/11/2026); a third party (NightshadeCeres) also reported that the region is displayed (Firefox 159.0.1, macOS Ventura 13.7.8, `region-simple` package); the rest has not been tried in Firefox. Not tried: Safari.** The `tests/essai_importmap.html` file (open it in the browser; the result is written in plain words) checks that a browser accepts an import map built by a script; if the test fails in a browser, the shell does not start in it.

### 7.60 When WebGL is unavailable

When the browser refuses to create the WebGL context (hardware acceleration off: recent Edge and Chrome no longer fall back to software rendering), the region page and the viewer show a message with the ways out, instead of staying on "Loading…":

- open the page in Firefox;
- or start Edge with the `--enable-unsafe-swiftshader` option, preferably in a profile kept for these pages: `Start-Process msedge -ArgumentList "--enable-unsafe-swiftshader","--user-data-dir=C:\EdgeWebGL",ADRESSE` (tried on 30/10/2026: the regions open);
- or turn hardware acceleration back on.

To check: `edge://gpu` (or `chrome://gpu`), WebGL line. Test (Chromium without WebGL): `tests/webgl_absent.py`. Not tried here: Windows, graphics card.

### 7.61 Pointer: the building's name

The label of the `names` key (`--names`) and the viewer's "Targeted" panel show in bold the name of the **root object**, that is the highest named ancestor: the building's name. The sub-element is shown small ("part: …"). Before, the sub-element was in bold. Technical wrappers (model, tiles, overview) are ignored. The three.js loader replaces spaces in names with `_` and numbers duplicates; the label shows the file's original name. The names used by zones (`mesh` field) do not change. The hole guide ("Show the hole guide (not exported)") is unchecked by default; a value already saved in a settings file keeps priority. Test: `tests/pointeur_objet.py`. **Not tried**: the label in tiles mode.

### 7.62 "Made with Web_3d" icon (1.6.13)

At the very bottom right of the page (in global view as well as while walking) and of the map (`carte.html`, § 9), a small square icon (32 px, no taller than the page's buttons) carries the Web_3d logo. On hover or keyboard focus, a bubble says "Made with Web_3d: see the project on GitHub"; a click opens `https://github.com/Klaatou/Web_3d` in a new tab (`noopener`). The chat sits just above it; on a touch screen, the column of buttons moves up too and the icon hides when the chat input takes the bottom of the screen. The image is the file `src/credit.png` (a 64 px square PNG), built into the page and the map by `python build.py` (token `__CREDIT_ICON__`): **to change the logo, replace this file and rebuild**. The same PNG is the default tab icon of the pages (§ 6.9). **Removing the icon (1.10.13).** `glb2html.py --no-credit` (default `--credit`) writes `"credit": false` in the region configuration: the page does not add the icon (the key only exists in that case). For a region already published: `python glb2html.py --update -o NOM.html --shared-shell index.html --no-credit` (`--update` without option keeps the choice, `--update --credit` removes it), or `"credit": false` added by hand in `NOM.config.json`. For the map: `--map-page FILE --no-credit` (standalone map); for the hosted `carte.html`, `"credit": false` at the root of `regions.json`, which must then be the object `{"credit": false, "regions": [ ... ]}` (`REFERENCE_JSON.md` § 11.6). Only the corner icon is removed: the text link "Made with Web_3d" in the footer of the map stays. How long the icon stays visible before it is removed, when the configuration loads, is not measured. It is not in `glb-viewer.html` (the editor). Tried: Chromium on Linux (`tests/credit.py`: link, shape, place, bubble in French and English, chat above, walking, simulated touch screen, map, no icon with `credit: false`, `--update` and `--map-page`). Not tried: Windows and Edge, Firefox, Safari, a real touch screen.

### 7.63 "Walk (P)" button that blinks (1.8.5)

In global view, if the visitor does nothing for **8 seconds** (no mouse, wheel, keyboard or touch), the "Walk (P)" button blinks to show that one can enter the region on foot: background and text alternate between black on white and white on black, one cycle of 1.2 s (fewer than 3 flashes per second), without relying on colour. Any action stops the blinking; 8 seconds of inactivity start it again. Once the visitor has entered walk mode, the button no longer blinks until the page is reloaded. If the system asks for reduced motion (`prefers-reduced-motion`), it does not blink: its border becomes thick. The 8-second delay is an estimate, the `IDLE` constant of `src/template.html`; nothing can be set in the page. On a touch screen the button bar is hidden: no effect. The label stays "Walk (P)". Test: `tests/bouton_promenade.py`. **Not tried**: Edge, Windows, a real touch screen.

### 7.64 Discord link in the help window (1.8.5)

The help window (**H**) ends with the link "Discord (questions, help, news)" to the project's Discord server (new tab), after the link "Full manual (online)" and, if it exists, the link "Visitors' help". It is in every generated page; its text is the `page.help.discord` key, in French and in English. Test: `tests/bouton_promenade.py`.

### 7.65 Metal reflections (1.10.7 to 1.10.11)

A metallic material (`metalness` above 0.05: OpenSim's PBR metals, but also any material without `metallicFactor`, which glTF treats as metallic; and the **shiny** materials of old OARs: on PalmIsland, 27 materials carry a `metallicFactor` of 0.25, 0.5 or 0.75 written in the GLB, the page counts them even if the region has no PBR material) does not receive ambient light: it only reflects its environment, which the scene did not have. Metals therefore looked darker in the page than in Blender (measured, Chromium: a grey metallic sphere of roughness 0.7, seen from above, gives 52 out of 255, the same sphere non-metallic 249). The page creates a small environment (sky, bright horizon, warm ground, one bright point, filtered only once) and gives it only to metallic materials; the rest of the scene does not change. The package GLBs (`region.glb`, `galerie.glb`) declare `metallicFactor` 0: they are not affected.

- **The slider**: "Metal reflections: N %" in Settings, from 0 to 200 % in steps of 5. 0 %: no reflection, no environment created. The choice is remembered with the other settings (`metal` key of `glb2html_opts_SALON`).
- **Default: 0 %**, everywhere. When the region contains metallic materials and the reflections are at 0 %, a blinking icon announces it; clicking it shows the bar: "This region contains N shiny or metallic materials. Turn on the reflections at 60 %?", with Yes and No (when rendering without a graphics card, it adds that this may slow things down). Yes sets the slider to 60 %. The offer is made **only once for the whole site** (since 1.15.232; before, once per region): Yes, No or a change of the slider count as an answer, remembered in the browser (`glb2html_metal_asked`), and the chosen value (Yes or slider, `glb2html_metal`) applies to every region of the site. On a tiled region, the page looks every 2 s for 2 minutes, as the tiles arrive little by little.
- **"Default values"** (bottom of Settings) puts the reflections back to 0 %, clears the remembered answer, and the page offers the reflections again at once if the region has metals.
- **The diagnostic** (§ 7.53) adds "Metal reflections: N % ; metallic materials loaded: A of B, of which C with reflections". In tile mode, only the materials already loaded are counted. The sea is not counted (1.10.14): before, it was wrongly counted as a metal (`metalness` 0.1), and the page offered the reflections on any region that has a sea.
- **The cost**: under SwiftShader (software rendering, measured in the sandbox at 1440 x 900), a metallic surface with reflections costs about 3 times more per frame (9 then 25 ms on a ground, 27 then 85 ms on three spheres). **The cost on a real graphics card is not measured.** To measure it: untick "Light rendering" (it caps at 15 frames per second), walk while looking at metals, then compare the "Frames rendered per second" line of the diagnostic at 0 % and at 60 %. The offered **60 %** is an **estimate**, to be adjusted on real PBR OARs.
- **Tried**: automatic tests (`tests/reflets_metal.py`, Chromium on Linux); by Klaatou, the lighting effect in front of the spheres of the full sandbox. **Not tried**: the comparison with Blender or an OpenSim viewer, Windows, Edge, Firefox, Safari.

- **Which ones?** (1.15.84) `glb-stats.py NOM.glb --metal` lists them: for each material, its value and likely origin (OpenSim shininess Low, Medium or High, which convoar converts to 0.25, 0.5 and 0.75; another value: PBR material or GLB from another source), its image, and the objects that use it (prim name, OpenSim X, Y, Z position, to go and see them while walking with the status line). On a tiled region, run it on the source GLB (`NOM.glb` next to the OAR) or on `NOM.overview.glb`.

### 7.66 Radio zone: the "Radio" line and the sound settings (1.10.32 to 1.10.35)

- **The "♪ Radio: NAME" line** of the State block (I key) appears while a radio zone (§ 5.19) is within range while walking: "NAME — Artist – Title" when the stream plays and the server gives the title; "(connecting…)", "(click or press a key to hear it)", "(sound off in Settings)", or "stream refused or unreadable (CAUSE)" with the browser's code. The diagnostic (§ 7.53) includes it. A refused or unreadable stream is also reported once by a message at the bottom of the screen.
- **Checkbox and tooltip of the line** (1.11.13, 1.11.19, 1.11.20): each "Radio" and "Music" line of the State block has a **checkbox** that does the same as the Settings checkbox (cut or resume that source; ticking one unticks the other, and both boxes follow). On **hover**, a **tooltip** gives the zone, the current stream or track (n/N), the title when known, the distance, the range, the state (in range, or out of range: sound stopped) and the commands. The tooltip is the browser's own: it appears after about a second, does not follow the mouse and does not exist on touch.
- **Settings**: the **"Sounds"** box ("All sounds" since 1.15.286) and its **volume** now exist without a presence server (before, only with one); the mention, message, arrival and departure boxes stay tied to the server. New **"Zone radio"** box (checked; remembered in this browser, `radio` key of `glb2html_visitor`): unchecked, no radio plays and the line says "sound off". The Sounds volume no longer sets the radio (slider of the Sound window, § 7.66 below).
- **Zone music** (1.11.4): the **"♪ Music: NAME — track"** line of the State block (I key) gives, like the Radio line, the state of an audio zone (§ 5.20) in range: current track, "(loading...)", "(a click or a key to hear it)", "(sound muted in Settings)", or the cause (list not found, empty, unreadable, unreadable files). New **"Zone music"** box in Settings (ticked; remembered like the radio, key `music` of `glb2html_visitor`); it **excludes "Zone radio"**: ticking one unticks the other. The Sounds volume no longer sets the music (slider of the Sound window).
- **Sound window** (1.11.24, 1.11.25): a small **Sound** window repeats the Radio and Music lines of the State block (text, distance, previous / next with n/N, box to cut the source, stream list) so the sound can be followed once the State window is closed. The State block lines do not change. **Open**: the **▲ arrow** of the Radio or Music line opens Sound **and closes the State window**; a **click on the cone** of a radio or audio zone within range shows or hides it (out of range: nothing; that click is not reported to the presence server). **Close**: the ✕ cross. Sound can be moved, snaps to the stacks, is resized by its right edge, its size follows its content, and it is part of the **window layout** (§ 7.44): saved, loaded and reset with the others. The **title** gives the type of the active zone, the nearest one (or the one whose box is ticked; only one is active at a time): "Sound · Radio" or "Sound · Audio playlist". **Volume** (1.11.28, 1.11.29): a loudspeaker icon (black drawing, 0, 1 or 2 waves depending on the level) in the header, left of the cross, shows a **slider** from 1 to 100 (50 by default) that sets **the radio and music of the zones**, independently of the Sounds volume of Settings (which now only sets the beeps; with no saved value, the slider takes the Sounds value). Escape hides it. To mute: the box of the Radio or Music line. Value kept by the browser (`srcVolume`), not in the layout. `tests/fenetre_son.py` (Chromium on Linux); **not tried**: Windows, Edge, touch.
- **Video, mute and N key** (1.12.21): the Sound window has a **"♪ Video: NAME"** line (with its "Zone videos" box) when a screen with sound speaks, and a **mute button** (crossed speaker, left of the volume) that mutes or restores radio, music and videos; the **N** key does the same. Ticking a source unticks the other two, and the help (H) carries a line "N: mute / unmute the zone sound" (§ 5.22).
- **What the page keeps in the browser** (survey 1.12.33, beyond the settings already cited): position and width of the Sound window (`glb2html_sound`, `glb2html_soundFold`, `glb2html_soundW`), pad position (`glb2html_padPos`), portal markers (`glb2html_cones`), language (`glb2html_lang`), name (`glb2html_name`), copy format of the position (`glb2html_copyfmt`), hidden "About the region" panel (`web3d.about.hide.` followed by the region name), light rendering (`glb2html_light`, for the whole site since 1.15.233; before, `glb2html_light_` followed by the room), room key (`glb2html_visits_` followed by the room, the same for Visits, Voice, DJ and Moderation, 1.14.32) and the stream chosen on each multi-stream radio (`glb2html_radio_` followed by the room, 1.13.3). None of this leaves the browser; "Original values" and the layout (§ 7.44) clear only part of it.

### 7.67 Voice between visitors: "Voice" window (1.13.15)

When the presence server has voice (default; `--no-voice` turns it off, § 10.28), a **Voice** button appears in the bar while walking. It opens a floating window (movable, collapsible):

- **Enable mic + listening**: the browser asks for microphone permission (refused: a message, nothing starts); **Listen only**: no microphone. **Stop voice** closes everything.
- **Talking**: hold the **X** key (or the "Talk" button), or tick **Open microphone**. Otherwise your microphone is closed: nobody hears you. **The X key and the "Talk" button untick "Open microphone continuously"** (1.13.27): you speak while the key is held, then the microphone closes; the X key also works when a tick box or the volume slider has the focus. The "Talk" button stays black while the microphone is open, tick box included (1.13.26). Every button, tick box and field of the window has an **explanatory tooltip** (mouse hover; no tooltip on touch). The black dot on the browser tab is the browser's recording indicator while the microphone is open: not a defect. The "Moderation" window (§ 7.68) opens below the "Voice" window.
- **The "Voice" button in the bar** (1.14.29): black while voice is listening; **red, preceded by a dot**, when the microphone is open (X key, "Talk" button or "Open microphone" box); the dot keeps the information from relying on colour alone. It stays black when the microphone is open but muted (speaker with the audience's microphones off, live DJ in range), since it then transmits nothing. **Explanations in tooltips** (1.14.26): the private voice one is the tooltip of the "Private voice" heading, the speaker mode one is the tooltip of the "Give the floor" button (which names the visitor and recalls the room key); they are no longer permanent lines of text.
- **Proximity voice**: you hear visitors **30 m away or less**, louder when they are close, silent at 30 m, and placed left or right according to their direction (spatial sound). Each pair of nearby visitors has its own link: with three or more close to each other, everybody hears everybody; but A 20 m from B and B 20 m from C do not necessarily hear each other (A and C are 40 m apart). A link closes beyond 36 m. **At most 8 links** per visitor (the nearest). The "Nearby visitors" list in the window shows the visitors **actually within 30 m**: the link state when there is a voice link; when there is none, "voice inactive" if your voice is on (theirs is not), "voice unknown (your voice is off)" if yours is off (the page then ignores the others' announcements, 1.14.32). "Nobody in range (30 m)" only appears when nobody is within 30 m. The list only shows proximity; to talk to a single visitor, see "Private voice" below.
- **Private voice** (1.13.65): a voice conversation between two, **at any distance**. In the Voice window, "Private voice" section, the "Private voice" button next to a visitor sends him an invitation (voice and microphone are turned on for you if needed). He gets a Yes / No question (30 s) and can also answer from the Voice window. If he accepts, **only that visitor hears you and you hear only him**: your voice links with the others are closed (he no longer hears you, you no longer hear him) and his link offers are ignored; his voice is played directly, without position effect, even beyond 36 m. The microphone is still governed by the X key, "Open microphone continuously" and the mute of a live DJ. End: "End" button (either side), partner leaving, voice turned off, or a speaker taking the floor (private voice is refused while a speaker is on). A refusal, a visitor already in private voice or no answer within 30 s cancels the invitation. Afterwards, proximity voice resumes by itself. The other visitors are not told: they just see the two visitors without a voice link. An ignored visitor can neither invite nor be invited. Nothing changes on the server: signalling goes through the `rtc` messages already relayed, and the sound still does not go through the server.
- **Voice may not get through**: the direct link fails on some networks (company firewall, mobile network, two strict routers, or a STUN server that is missing or unreachable). The window then shows it for that visitor: connected, connecting..., or **failed (network)**; that visitor does not hear you and you do not hear him (both directions), with no other message. The page retries after 60 s. It is **not guaranteed**: only the cases tried (same machine, three-browser test) are verified. An evolution is possible: a relay server (TURN), not planned for now (§ 10.28).
- **Speaker mode**: for a talk (the whole room hears one visitor, whatever the distance). It needs the **room key**, the same as the visits journal (`visits-key ROOM` in the server console, § 10.28): type it in the window field (kept in this browser, **per room**, in the same place as the visits journal key, `glb2html_visits_` followed by the room: typed once in one of the windows (Visits, Voice, DJ, Moderation), the others reuse it, 1.14.32; the field is masked by CSS and is not a password field, so that the password manager does not attach to it; in a browser that cannot mask it, it stays a password field, 1.13.27), then **Become speaker**, or **Give the floor** next to another visitor. The list does not offer a visitor in range whose voice is inactive when yours is on (1.14.31); when yours is off, his voice is unknown from here: he stays listed, marked "voice unknown (your voice is off)" (1.14.32). **End speaker** (with the key) stops it; the speaker also stops by leaving the room or turning voice off. Up to **20 listeners** (an estimate: the speaker sends the voice to each one, his computer and connection are the limit); beyond that, use a radio (Icecast). An ignored visitor (Ignore, § 7.25) is neither heard nor linked.
- **Mute the audience microphones** (1.13.19): for a talk where the audience must not talk over the speaker, the speaker ticks **Mute the audience microphones** in his "Voice" window (the room key is asked, as for the rest of speaker mode). While it is ticked, **every visitor's microphone is closed** (the X key and "Open microphone" do nothing, the window shows "Microphone muted by the speaker."), only the speaker's voice is heard, the speaker does not hear the audience, and people who arrive are muted from the start. **For questions**, the speaker clicks **Give the floor**: the chosen visitor becomes the speaker (the whole room hears him) and the others stay muted; to take it back, the previous speaker clicks **Become speaker** with the key. The mute ends when the speaker stops, leaves the room or becomes a spectator: everybody is then free. **Limit**: voice goes from browser to browser, without a server: each visitor's page applies the mute. A modified page can keep its microphone open, but up-to-date pages then play only the speaker's voice. This is not a security guarantee: it is enough among friends or for an ordinary talk.
- **Microphone muted during a live DJ** (1.13.21): if the region's creator has declared a "live" stream (`--live`, § 10.29) and a DJ is connected to it, **the microphone of every visitor within range of that stream's radio zone is closed**, whether he listens to the radio or not, the speaker included: the X key and "Open microphone continuously" have no effect and the window shows "Microphone muted: live DJ.". Visitors out of range keep their voice. The microphone is restored when leaving the zone or when the DJ stops (the server reads the status every 10 s by default). Base radios, which broadcast continuously, mute nothing. **Imposed stream** (1.13.67): if the live stream is in the radio zone's stream list, the **stream list is locked on it** (greyed out, "DJ live" tooltip) for every visitor in the zone until the live ends; his previous choice then comes back. A visitor whose Radio box is unticked does not hear the DJ any more than before: only the stream choice is imposed. Nothing to add in `zones.json` or `--live`: the live stream must already be in the zone (identical address) and in the `--live` file. **Limit**: as with the audience mute, each visitor's page applies it.
- **Your IP address**: talking to someone uses a **direct browser-to-browser link**; every visitor linked to you therefore sees your IP address (like any server you connect to), and the STUN server given by `--ice` (§ 10.28) sees the address of each visitor who queries it. Listen only: you are linked the same way.
- No voice is recorded or goes through the presence server (it only relays the connection messages).

**Not tried**: Windows, Edge, real network with a STUN server, touch screen, more than three visitors. Tried: `tests/voix_page.py` (two to four Chromium with a simulated microphone on one machine).

### 7.68 "Moderation" window: kick and ban from the page (1.13.24)

Region creators no longer need the server host to kick or ban: the page does it with the **room key** (the one for the visits log, § 10.3; the same as for speaker mode).

- **The "Moderation" button** appears in the bar when the page is connected to the presence server **and** the address carries `#mod` (for example `https://…/index.html#mod`) or a room key is already remembered by the browser (`glb2html_visits_` followed by the room: the same key as the visits journal, speaker mode and the DJ, typed in any of those windows, 1.14.32). Ordinary visitors do not see it.
- **The window** (movable, collapsible) asks for the room key, which is sent again **on every action** (never logged on the server side). It lists the other visitors in the room, spectators included, each with **Kick** and **Ban**, above two fields: the ban length in minutes (60 by default, 0 = permanent, 525,600 at most, that is one year: a longer length is brought back to one year) and an optional reason (80 characters). Further down, the list of this room's bans, with **Unban**. The list is asked again when the window opens, after each action, at the "Refresh" button and when a visitor arrives in or leaves the room (a local check every 5 s, with no message at all while nothing changes, 1.14.32). A creator watching in the global view (spectator) can moderate.
- **A creator's ban only applies to his room**: the banned visitor can enter the server's other rooms. The host's console bans (`bannir`) stay valid for the whole server. A creator only sees and lifts the bans placed from the page for his room; the host sees them all with `bans`, followed by "[room X]".
- **Log**: "ban" and "kick" lines as in the console, followed by "(from the page, by …)"; "moderation" lines for a refused key. The same 5 refused keys per minute and per address as for the visits log.
- **Tried**: `tests/presence_mod.py` (real server, protocol) and `tests/mod_page.py` (real page, Chromium). **Not tried**: Windows, Edge, touch.

### 7.69 Avatar shape: pin, humanoid, robot, soft animal (1.14.34 to 1.14.36)

Settings → "My avatar's shape": a **male / female** list, then a **row of four clickable thumbnails** (pin, humanoid, robot, soft animal), drawn in the chosen variant and colour (§ 7.29). The chosen type is marked by a **thick frame and a star** before its name, not by colour alone. The choice is remembered in the browser; default: the male pin, that is, the avatar as it was before.

- **Shapes**: all drawn by the page, with no file to provide. The female pin has a cap and two pigtails; the humanoid has a small nose (direction marker) and, female, long hair down the back; the robot has a visor and, female, a bow; the soft animal has ears and a small round tail, and, female, a bow and pink cheeks. The chosen colour tints the body or the clothes; skin, hair and the robot's parts keep their own colour. The **name, the chat bubble and the diamond** stay at the same height for every shape: spotting someone still does not depend on colour.
- **Walking**: arms and legs of humanoids and robots swing according to the speed actually covered (other visitors too, whose position the page smooths); the animal makes small bounces; the pin does not move. At rest, everything goes back to neutral.
- **Thumbnails**: drawn by a separate renderer released at once (no extra WebGL context stays open), and redrawn when the variant or the colour changes. If the browser cannot draw them, the four names stay clickable.
- **Protocol**: the shape is an **integer from 0 to 7** (type × 2 + variant: 0 and 1 pin, 2 and 3 humanoid, 4 and 5 robot, 6 and 7 soft animal), **sent in `hello` (field `av`, only when it is not 0)** and, while connected, by `{"t":"av","av":N}` (at most every 300 ms on the page side, the last value is always sent). `presence_server.py` accepts an integer from 0 to 7; any other value (out of range, float, text, boolean, null, list, object) is **silently ignored** (pin). It ignores two changes less than 0.2 s apart, broadcasts nothing for a spectator, updates the visitor and broadcasts `{"t":"av","id":…,"av":N}` to the others; `welcome` and `join` carry `av` only when it is not 0, so a visitor arriving afterwards sees the up-to-date shape. Compatible: an old client sends nothing (pin); an old server or an old client simply ignores the field, and the visitor shows as a pin. **Restart `presence_server.py`** (version 1.14.34 or later) so that the other visitors see the choice.
- **Size** (1.16.74): Settings, "Size", from 0.20 to 5 m, for every shape and every GLB avatar; remembered for each one. On the network: an **integer from 20 to 500 (centimetres)**, field `cm` of `hello` and message `{"t":"avcm","cm":N}`, same rate as the shape; 175 is never sent; an invalid value is ignored. In `avatars.json`: `size` (metres, optional) gives the intended size, `sex` (`f`, `m`, or `x` for "other") the category.
- **Menu of the bar** (1.16.84): the bottom bar shows only Menu, Walk, Fly, Voice and DJ; all the other buttons named in this manual are in **Menu**, by groups (Move around, Objects, Tools). The keyboard shortcuts do not change. **Tried**: `tests/menu_barre.py`.
- **Walk through walls** (1.16.82): button, while walking, for oneself only: walls and objects no longer stop, without any change on the screen (1.16.83); floors, storeys, steps and ramps still carry. A label recalls the mode; a click on it ends it. Switched off when leaving the walk. **Dance orb**: a second click on its button deletes it for everybody; it is kept only if the creator ticks Keep. **Tried**: `tests/passe_muraille.py`.
- **Names** (1.16.81): Settings, "Hide names outside first-person view" (3rd person and free camera). **Camera** (1.16.81): Alt + click centres the view on a point of the scenery, from any view; Alt + drag turns around it, Alt + wheel gets closer; walking gives the previous view back. **Sitting** (1.16.81): the avatar sits in the middle of the seat, or against the back rest; the pad still adjusts the rest. **Tried**: `tests/vue_assise.py`.
- **Walk** (1.16.79): Settings, "Walk", except on "female": the walk of the file, or a relaxed walk for any avatar with a human skeleton. Shared with a `presence_server.py` 1.16.79.
- **Dance orb** (1.16.77): "Dance orb" button of the DJ window (1.16.81), while walking, for the creator. A click on the orb makes the visitor dance; a step or another click stops it. Long click, **Choose the dance**: ten dances, the same for all the dancers of the orb. **Make people dance**, in the bubble of a **radio or sound object** (6 m at most, with a radio, music or sound zone at its place; 1.17.39), does the same. **Stop making people dance** cancels it. **Dancing without an orb** (1.17.39), for all visitors: in third person, standing, **long click on your own avatar**, then a dance; a step stops it. It needs the `avatars` folder next to the page (a standalone page already has everything inside, § 6.19), and a `presence_server.py` 1.16.77 for sharing. **DJ** (1.16.79): the appointed DJ also has the button and the choice of the dance, even with `--no-edit-objects`; the DJ's orb is not kept when the region empties, unless Keep is ticked. Exports: `extras.danse`. **Tried**: `tests/danse.py`.
- **Tried**: `tests/avatars_serveur.py` (real server: field, invalid values, rate, spectator, compatibility) and `tests/avatars_page.py` (real page, headless Chromium: the 8 shapes, heights, colour, nose, Settings, thumbnails, walking, old server). **Not tried**: rendering on a computer without graphics acceleration (the tests use Chromium's software rendering).

### 7.70 Take / drive an object (1.15.16 to 1.15.189)

In walk mode, two ways to choose the object of the region:

- **Click on the object** (1.15.112): a bubble gives its name, the size of the whole object (in m) and buttons: **Pick up (U)** and **Drive (J)** when the edge of the object is within 6 m; **Go closer (N m)** beyond that (the avatar lands on the ground, 1.5 m in front of the edge of the object, facing it; the arrival of **R** does not change); **Put down (U)** for the taken object; **Get off (J)** for the driven object; **Make ghost** / **Make solid**, **Delete** / **Restore**, **Element** and **Export** (§ 7.72 and § 7.73). The terrain is never offered ("Terrain: cannot be moved"); an object carried by another visitor is "already held". Through the bubble, there is no size limit. On a door of the OAR, a simple click opens or closes it: the bubble needs a **long click** (1.15.272, § 5.28). The bubble also exists for a page built without `--names`; it closes when the avatar moves more than 1 m away.
- **Sit** (1.16.10, for all visitors): the button is in the bubble when you click a seat, a bench, a bed, a low wall, within 15 m. The avatar sits with its back to the backrest; without a backrest, facing where it came from. If the region was converted with 1.16.10, the seats set in OpenSim (`llSitTarget`) are used: a sofa can have several, the free seat nearest to the click is taken. Since 1.16.48, every object has the button, except the terrain: without a real seat (wall, rug, roof), it comes last in the bubble, and the avatar sits at the clicked point, its back to the wall; the pad (long click on the avatar) sets the rest.
- **Teleporting seat** (1.16.16): a panel or a seat whose sitting place is more than 12 m away takes you there with a simple click, if there is a ground on arrival; the mouse becomes a hand on it.
  - **Seated**: the mouse turns the head. So do the left and right arrows in subjective view; in third person, they turn the avatar on its seat (1.16.46). Moving forward, backward or sideways, or **Space**: standing, at the previous place. Flying, driving or teleporting also makes you stand.
  - **Moving seat** (swing, moved object): the avatar follows it.
  - **Adjusting your place** (1.16.46): in third person or free view, a **long click on your avatar** (or on the diamond above its head) opens the pad: turn, forward, back, sides, up, down, lie down or sit, precise (1 cm, 1°), back to the original place, done. The seat or the cabin does not get in the way of the click, the rest of the scenery does. With the pad open, in third person, the movement keys move the avatar instead of making it stand. Same thing at the wheel (**J**): with the pad only, the keys drive. Offset of 3 m at most.
  - **Leaning** (1.16.51): in the same pad, forward, backward, left and right, by 15°, or 1° with the precise button; a quarter turn with **Pivot**. The body turns around the hips. The others see it with a `presence_server.py` 1.16.51.
  - **Setting remembered** by the browser, for this seat or vehicle in this region: you find it again when you sit back. The other visitors see you at the adjusted place; lying down, `presence_server.py` 1.16.46 is needed (with an older one, they see you seated). An animal avatar does not lie down.
  - **For everyone**: the others see you seated, and a taken seat cannot be taken twice. `presence_server.py` 1.16.10 or newer is needed; with an older one, they see you standing at the same place.
  - **Limits**: two poses, seated and lying on the back; the poses and animations of the OAR (dance, bed, couples) are not carried over.
- **U and J keys**: on the object aimed at in the centre of the screen, within 6 m; with the keyboard, an object more than 100 m wide is refused ("too large").

Then:

- **U** (1.15.181): take the object and **move it freely**; **U** again puts it down where it is. The object no longer follows the avatar (the attachment stays only for driving with **J**): the **arrows** or **W / A / S / D** move it alone, in the direction the camera looks, at 1 m/s (**Shift**: 3 m/s); **Page Up** / **Page Down** (or **Space** / **C**) raise and lower it. There is no collision and no ground: the object can sink into the scenery, and the avatar stays where it is. **Ctrl**: 1 cm per press and 1 degree. The object stays where it was put down, for this visit only when there is no presence server: nothing is saved (to keep it, § 7.73); with a presence server, the displacement is seen by the other visitors and kept by the server (1.15.246, § 7.74).
- **Move pad** (1.15.181 to 1.15.206): it opens on the right when you take an object or import a GLB, titled "Place: name". Buttons: turn around the vertical (15°, or 1° in **Precise**), arrows, **Up**, **Down**, pitch forward or backward (15° or 1°), roll left or right (15° or 1°), **Flip** (half-turn around the camera's right axis), **Rotate** (quarter turn), **Bigger** and **Smaller** (size of the object, 10% per press, 1% in **Precise**; 1.15.206), **Precise** (1 cm, 1° and 1%), **Free camera** (the previous view comes back when it closes), **Back to origin** (1.15.211: position, orientation and size from before the first take of the visit, or the import place for an imported GLB; the object stays in hand) and **Put down**. Rotations are made around the centre of the object, in the camera's frame; a held press repeats. The window moves by dragging its title (1.15.208); a double click on the title puts it back in its place, and so does "Everything as on first launch". Resizing keeps the foot of the object at the same height and its centre at the same horizontal spot: the object grows upward. The size goes from 1% to 100 times the original; it is kept in the export (object, tile or region).
- **Wheel**: it adjusts the camera, never the object (since 1.15.182). In free camera, **Alt** + drag turns the camera around the clicked point, or around the object if you click in the void.
- **J**: drive the object. The avatar sits in the object, visible to him and to the others at the same place (1.16.30; before, the driver did not see himself). An OpenSim vehicle has its own speeds and gears (§ 5.30). The object moves with **W / S** or **up / down**, turns with **A / D** or **left / right**. **J** takes (1.16.59) the object selected by the bubble, otherwise the one at the centre of the screen, otherwise the nearest vehicle, within 6 m.
- **Y** (at the wheel only): turns the heading of the driven object by 90 degrees to the left per press, progressively (0.35 s); four presses make a full turn. A taken object is turned with the pad, not with **Y**.
- **Flight** (object driven with **J**; carried with **U**, **Page Up** / **Page Down** raise and lower the object without pitch): held **Page Up** climbs, held **Page Down** descends and lands. The object pitches in the direction of travel: nose down on descent, nose up on climb, up to 30 degrees, vertical speed 5 m/s (x2 with **Shift**). On landing, the nose goes back straight.
- **Third person** (1.15.114): at the time when the taken object followed the avatar, it kept its place relative to the camera, not relative to the avatar's body. Since 1.15.181 a taken object no longer follows the avatar; only driving (**J**) still attaches it to the avatar.
- **Tiled region** (1.15.113): the bubble, **U** and **J** work; the taken object is no longer unloaded with its tile, and an object that the cutting spread over several tiles moves as a whole. The cutting must have references (`glb2tiles` v32 or later, without `--no-refs`); otherwise a message asks to cut the region again.
- **Help**: **H** lists a **U** line (which gives the pad, **Ctrl** and **Alt** + drag), a **J** line (the **J** line gives **Y**), a line for the click on an object and a line about **Element** and **Shift** + click (1.15.291), in the five languages of the page.
- **Tried**: `tests/prendre_objet.py` (take, free movement, pad, **Precise** and **Ctrl**, rotations, free camera, imported GLB), `tests/conduire_objet.py` (drive), `tests/menu_objet.py` (click bubble, ghost, exports), `tests/tuiles_objet.py` (tiled region: take, pad, delete and restore, ghost, imported GLB, exports), flight with **J**, **Y** in 90-degree steps. **Not tried**: the touch screen. Sharing displacements between visitors is tried by `tests/objets_partages.py` (§ 7.74).

### 7.71 Visitors: locate and join (1.15.92 to 1.15.95, 1.15.108)

**Open**: click (or tap) the number of visitors, "N visitors online", at the top left, when presence is connected; a second click closes the "Visitors in the region" window. No key: every letter is already taken. The window moves by its title bar and is minimized with **–**.

- **List**: the visitors of the region **who are walking** (spectators have no position), nearest first. For each: a square in his avatar colour, his name ("(ignored)" if you ignore him), an **arrow** relative to your view (8 directions: ↑ ahead, → right, ↓ behind, etc.), the horizontal **distance** and, from 3 m of difference, "(12 m higher)" or "(12 m lower)". While walking, the distance starts from your avatar; in overview, from the **view centre** (1.15.95; before, from the camera, and the figure followed the zoom). The list is read again every second, **only while the window is open**.
- **Locate**: a **column** in the visitor's colour rises above him, with a chevron pointing at him (black outline) and a "name · distance" label. It is seen from afar and **through walls**, walking as in overview; its size follows the distance (readable at 1 km, 1.15.95). One marker at a time; the button stays pressed; a second click removes it. The marker is removed when you arrive near the visitor (under 4 m after having been over 6 m away, or after Join), when he leaves the region (message "X has left the region.") or on disconnection.
- **Join**: while walking, teleport next to the visitor, **in front of him and facing him** (free spot at 1.5, 2 or 3 m, § 7.20); if he flies, arrival on the ground below him; in a tiled region, the page waits for his tile to load. In overview, the camera centres on him, without entering the walk. The joined visitor has nothing to accept.
- **Message**: opens the private message window (§ 7.25), only if the server accepts private messages (no `--no-dm`) and you do not ignore this visitor.
- **Restore** (1.15.108): on the row of an ignored visitor, in place of Message. One click: you no longer ignore him (his chat messages, bubbles and private messages are shown again), message "X is no longer ignored", Message comes back. Useful when he is the only other visitor: with no correspondent, no private message window is open, so there is no "Ignored" panel.
- Only the visitors of the **same region** (same room): joining someone in another region is not planned. The presence server did not change: the page already knows the positions.
- **Tried**: `tests/rejoindre.py` and `tests/rejoindre_tuiles.py` (tiled region, visitor on an unloaded tile, overview), `tests/designorer.py` (Restore, click on an ignored visitor, with and without private messages); by Klaatou (10/12/2026): the list, Join and the face-to-face arrival. **Not tried**: touch screen.

### 7.72 Changing the region from the page: creator, delete, ghost, element, import a GLB (1.15.119 to 1.15.289)

**Who the creator is.** The page recognises the creator in two ways: the browser remembers the **room key** (the same as for the visits journal, speaker mode and moderation, § 7.67 and § 7.68), or the `NOM.config.json` file contains `"Creator": true` (1.15.131, § 11.3 of `REFERENCE_JSON.md`). With `Creator`, a **blinking red dot** appears at the top left of the page (its tooltip reminds you to remove the key in production) and the page behaves as if the room key were remembered: the DJ, Visits and Moderation windows open without a key. **On the server side** (1.15.242), a message from a page whose `config.json` declares `Creator` is accepted **as if it had the room key** (DJ, spotlights, night imposed on everyone, moderation, visit log); the `--no-trust-creator` option of `presence_server.py` makes the key mandatory again. **Without a presence server**, the creator still gets the **Night** row and the spotlights in the DJ window: "Impose night", switching on and off apply locally, with no key; **Import GLB**, **Export tile** and **Export region** do not depend on the server. The creator also gets: the **Import GLB** button, the **Export tile** button (tiled regions) and the **Export region** button (single-GLB region), § 7.73.

**What any visitor does.** Since 1.15.246, what is done to an object (move, rotate, resize, delete, restore, import a GLB and, since 1.15.255, make ghost) is **seen by the other visitors and by newcomers**, through the presence server, room by room (§ 7.74). Since 1.15.255, what the **creator** does is kept by the server; what a visitor does is forgotten when the room empties (**Keep** box, § 7.74). The region file itself does not change: to keep a change in the region, the creator exports (§ 7.73). All these actions go through the bubble of the click on the object (§ 7.70).

- **Delete** (1.15.128, **Restore**: 1.15.172; "Delete (visit)" up to 1.15.257): the object disappears (image and collision). Its place stays clickable: the bubble then offers **Restore**. An imported GLB is deleted as a whole. The terrain cannot be deleted. A click on the same spot reaches what is left behind the deleted object (1.15.195); the bubble of a deleted object has no **Export**. The **Deleted (n)** button of the bar (walking, when something is deleted) lists the deleted objects, nearest first, with **Go closer** (1.15.196: the avatar lands on the ground, 1.5 m in front of the edge of the object, facing it, like **Go closer** of the bubble; the list stays open; the message "Cannot go closer to this object (tile not loaded?)" appears if the object is not loaded), **Restore** per row and **Restore all**. With a presence server (1.15.246), a deleted object stays deleted on reload until it is restored, and the list also holds the objects deleted before arrival, even in a tile not loaded yet: the row then has no distance, and **Restore** works (1.15.250). On a touch screen, the button is in the **Menu** and the list opens in the middle of the screen (1.15.249). "Copy diagnostic" (§ 7.53) gives a "Deleted objects" line: number in the list, editing allowed or not, walking or not (1.15.253).
- **Deleting a sound** (1.16.47, creator): long click on the disc, the cone or the marker (Display panel, **Sounds**) of an ambient sound, a music or a radio, then **Delete**. It falls silent for everyone and for newcomers; the day sound and the night sound of the same object go together. It stays in **Deleted (n)**, from where it is restored. A board or a model that plays a sound is not deleted this way.
- **Make ghost** / **Make solid** (1.15.184): a ghost object can be walked through (the collision grid ignores it) but keeps its look: doors, curtains, gratings. The button reads **Make solid** when the object is already a ghost. In tiles, all loaded copies of the same object follow. A ghost is kept in the export (§ 7.73). Since 1.15.255, it is seen by the other visitors and by newcomers (§ 7.74).
- **Make solid by force** (1.15.262): the button says what the object really does. **Make solid** appears on any object that can be walked through, even one never made a ghost: `Phantom` part of the OAR, flexible prim, material with a foliage name (`leaf`, `tree`, `plant`…), name excluded by `--walk-ignore`. After the click, the whole object stops the avatar. An object with one part walk-through and another not has both buttons. For a single part (the trunk of a tree, not its leaves), turn **Element** on first. The choice made on a whole object replaces those made earlier on its elements.
- **Make openable** (1.16.5, creator only): a door without a script, walked through until then, becomes a door that opens on a click and stops the avatar when closed. Once the button is pressed, choose **Hinges on the left**, **Hinges on the right** or **Sliding**: the door moves at once, to show the result. Left and right are those of the screen; a hinged door opens away from you.
  - **Adjust the door** (the same button, once the door is made): **Reverse** (the other way), **Stays open** or **Closes after** 3, 5, 10 or 30 s, **With noise** or **Silent** (1.16.6), **Open / close** (trial), **No longer openable** (it is an ordinary part again). These settings, like those of a vehicle, are in a separate window (1.16.59): it is moved by its title, keeps its place, and **×** closes it.
  - **To the degree** (1.16.54, hinged door): **Closed position** (− reopens, + closes further, by 10° or 1°, around the hinge), **Opening** (from 10 to 180°, by 10° or 1°) and **Hinge** (arrows: 2 cm to the left, to the right, away from you or towards you). The result shows at once.
  - **Car door** (1.16.54): enable **Element**, click the car door, **Make openable**, then the side of the hinge. It opens outwards, by 60°. Drawn open, it is closed along the axis of the car and opens up to the drawn place. **No longer openable** puts it back as in the file, during the same visit. Are taken for cars: the vehicles, and the objects 2.5 to 9 m long and 2.8 m high at most. A `presence_server.py` 1.16.54 is needed to share the moved hinge.
  - **Exports** (1.16.55): the object exported alone, the region and the modified tiles keep their doors, written closed. An imported object keeps its own; they can no longer be adjusted in the page.
  - **Blender** (1.16.56): in the page, untick “Compress GLBs” before exporting; in Blender, tick **Include > Data > Custom Properties** when exporting. The doors and the vehicle come back. Do not join a car door to the body, nor apply its transformations.
  - **Car on a turning stand** (1.16.56): **Element**, click the stand, **Delete**; it stops turning. Untick **Element**, click the car, **Export**.
  - **Door in a house**: first turn on **Element** and click the door leaf. For the handle or the pane to follow, add it to the group (**Add a part**) before pressing **Make openable**.
  - **Double door**: adjust one leaf, then the other, then **Link to the previous door**: they open together.
  - **For everyone**: the other visitors and the newcomers have the door (§ 7.74), the export writes it in the file (§ 7.73). `presence_server.py` 1.16.5 or newer is needed to share it.
  - **Limits**: a leaf 6 m wide and 1.2 m thick at most; a door made in one piece with its wall cannot open; nor can an imported GLB.
- **Element** (1.15.129, redone in 1.15.288): toggle button (**Element (on)** when active). A click then aims at a single part of the object (a door, a window pane, a roof), not the whole object. Pick up, Drive, Delete, Restore, Make ghost, Make solid and Export act on that part alone. Before 1.15.288, the whole object stayed chosen in a tiled region, and everywhere for a part with a single material. No region has to be converted again.
  - The bubble says what will be taken, even without `--names`: "Element: Door", "Element: main part of “House”", or "Element: Crate (whole object)" when the object has only one part.
  - The **main part** (the root prim of OpenSim, under which the others are stored) can be taken alone too. Exception: a flexible main part is still taken with the whole object.
  - A yellow and black outline surrounds what is chosen (1.15.289), visible through walls. The bubble opens a little to the side, so that the parts nearby can be clicked.
- **Several parts at once** (1.15.289): a linked OpenSim object is a flat list. A fireplace, for example, is made of logs, stones and a mantelpiece, and nothing in the file says that these parts belong together. With **Element** on, you therefore build the group yourself:
  - **Shift + click** on a part adds it to the group, or removes it if it is already there. Shift + click turns **Element** on if it was off. It opens neither doors nor zones.
  - **Add a part**: toggle button of the bubble. While it is on, a plain click does the same as Shift + click: useful with a finger, or without a keyboard.
  - **Expand**: adds at once the parts of the same object that touch those already chosen, within 3 cm. Parts over 3 m (walls, floors, roofs) are left aside, unless a part that large is already chosen. The button can be used several times in a row, until the whole group is there. It is the easiest way for small pieces that are hard to aim at: click a large piece nearby, then Expand.
  - The bubble says "Element: 6 parts", with the size of the whole. If it has closed, a plain click on a chosen part opens it again with the whole group; a click elsewhere starts a new selection.
  - Pick up (or **U** on a part of the group), move, turn, enlarge, back to the start, Delete, Restore, Make ghost, Make solid and Export apply to the whole group, which stays assembled. A group cannot be driven (**J**).
  - With a presence server, each part keeps its own reference. During the move, the other visitors see the parts move one after the other; everything is in place once the group is put down. The server has not changed.
- **Import GLB** (1.15.139 to 1.15.186; since 1.15.280 for any visitor in walk mode, unless `"noImport": true` or `"noEdit": true` in `NOM.config.json` keeps it for the creator): a GLB file of at most 50 MB (after compression if the **Compress GLBs** box is ticked, see below) is placed **in front of the avatar** (message "GLB imported, in front of you") and the move pad opens (§ 7.70) so you can put it where you want, even sunk into the scenery. The imported object is **a single object**: it can be taken, turned, deleted, made ghost like the others, and it is **solid** by default. In tiles it goes into the group of moved objects: it stays when its tile is unloaded (1.15.184) and it is written in the export of the tile where you stood to import it; an import received from another visitor with no remembered tile is written in the tile that contains its position (1.15.254).
- **Limit**: in a tiled region without object references (`glb2tiles` before v32, or `--no-refs`), the objects of the tiles cannot be moved (a message asks to cut the region again); importing a GLB stays possible.
- **Tried**: `tests/menu_objet.py`, `tests/tuiles_objet.py` and `tests/prendre_objet.py` (bubble, ghost, delete / restore, import, solid placement, in a single GLB as in tiles); `tests/element_partie.py` and `tests/element_groupe.py` (one part, the main part, a group: single GLB, merged elements, tiles, second visitor, exports opened again). Element and the group tried by Klaatou on 23/12/2026 (This_n_That, and a single stained-glass window moved in a house of Free House Gallery II). Tried by hand by Klaatou on 15/12/2026: Green Valley (tiles) and a single-GLB region. **Not tried**: the touch screen.

### 7.73 Exporting: object, tile, region (1.15.119 to 1.15.289)

**Compressed or not (1.15.283, 1.15.284).** The **"Compress GLBs"** box in Settings ("Export as compressed GLB" before 1.16.43), checked by default and remembered for the whole site, applies to the three exports: object, tile (alone or as a `.zip`) and region, whatever the original file is. Checked: lighter file, to import back into a Web_3d page or to put back in place of the tile or the region. Unchecked: ordinary file, for Blender and other programs. Compression works on the shape of the objects, not on transparent images: a small object made mostly of images, such as a bush, does not lose weight. A very large region can take a minute. Measured on the concert hall: 9.1 MB ordinary, 5.3 MB compressed.

**On import (1.16.43).** The same box applies to **Import GLB**. Ticked: the file is compressed before it is placed and sent to the other visitors; its PNG images without transparency become JPEG when that is lighter, with the same dimensions; normal maps and reflection maps keep their format. The import message gives the weight before and after. Unticked: the file goes as it is. A file already compressed is not touched. The 50 MB limit is counted on the file sent, so after compression. A GLB made mostly of images loses little weight: if it is refused, reduce the size of its images.

**The principle since 1.15.188.** The creator's exports **correct the original file** instead of rebuilding it. Names, hierarchy, `extras` and untouched textures stay identical, byte for byte for the images; only these change: deleted nodes are removed, moved objects get their new position, rotation and scale **in their own node**, imported objects are added under a wrapping node, and the ghost state is written (see below). Without compression, the file therefore keeps the size of the original, give or take the imported object (measured on 15/12/2026: a 21 MB tile gives 21.4 MB, an 11.5 MB region gives 12 MB with one imported object; before, the flat rebuild gave 36 MB and 31.7 MB, and several minutes of computing).

- **Export** (click bubble, 1.15.119): **the object alone**, file `OBJET.glb`. With **Element** (§ 7.72), only the chosen part or group, in a single GLB, which keeps the name of the object. The object keeps the rotation and scale it has in the world (1.15.185), is centred, and its bottom is at y = 0. Colour textures are written as PNG, the transparency modes (`BLEND` / `MASK`) are kept, fully invisible meshes are skipped, normals have a length of 1. The button is offered to everyone, except on a page whose `NOM.config.json` has `"noExport": true`: then only the creator sees it. This key is written by `--no-export` of `glb2html.py` and of `oars2site.py` (1.15.200; `--allow-export` removes it; `oars2site.py` uses `--no-export` by default for a new region, not for an `--update`) or with `tools/config_regions.py`; **it is not a protection**: the `.glb` files of the tiles stay public. No button when the object is more than 6 m away (**Go closer** first). Since 1.15.283 the file is compressed (meshopt, opaque textures as JPEG): it can be imported back into an up-to-date Web_3d page; untick **Compress GLBs** in Settings for Blender and other programs, which do not all read this format.
- **Export tile** (1.15.132, creator, tiled region): the **tile where the avatar stands**, file `T_x_y-modifie.glb` (for example `T_1_0_0-modifie.glb`). The button shows "Export in progress..." and is disabled during the export (1.15.188), like **Export region**. A status line, at the end of the button bar (in French whatever the language of the page), says "Tuile T_x_y - modifiee, non enregistree" (modified, not saved; with the number of deleted and moved objects), "enregistree" (saved) after the export, or "rien a enregistrer" (nothing to save), then "Ailleurs non enregistrees" (elsewhere not saved) with the other modified tiles. An object that the cutting spread over several tiles is found in several files: export each modified tile (the status line lists them under "Ailleurs non enregistrees"). The end-of-export message gives the counts: deleted, moved, imported, ghosts (1.15.256).
- **Export modified tiles (n)** (1.15.256, creator, tiled region): the button appears as soon as at least **two tiles** are modified. It downloads a single file, `tuiles-modifiees.zip`, with one `T_x_y-modifie.glb` per tile that has deleted, moved, imported or ghost objects; the message gives the number of tiles and the total counts. Take the files out of the zip and replace each tile like a tile exported alone (below). **Not tried** by hand in a tiled region.
- **Deleted sounds** (1.16.47): they are in `NOM.zones.json`, not in the GLB. If sounds were deleted or restored, **Export region** and **Export tile** give a `.zip` with the GLB and the updated `NOM.zones.json`, and `tuiles-modifiees.zip` holds it too. The **Export the zones (n)** button gives this file alone. To be copied into the folder of the region. The file of the site is read again in full: private zones and other keys are kept. A deleted sound stays in it, with `"removed": true`: the page ignores it, and a new conversion (`oars2site.py`) does not put it back. To put it back later: remove this key, or untick "Sound deleted" in the viewer.
- **Adjusted lamps** (1.16.88, § 5.26): they are in `NOM.lights.json`, not in the GLB. The **Export the lights (n)** button gives this file up to date, to be copied into the folder of the region; the tile and region exports also put it in their `.zip`. Only the adjusted lamps change in it. A new conversion of the OAR overwrites it: keep a copy.
- **PBR objects** (1.17.4): the images of metal, roughness, relief and shadows, and the repetition of the images, are kept in the file; a metal exported before 1.17.4 comes back black on import: export it again. Such an object is heavier. On import, it gets the **Metal reflections** of the page (§ 7.65); if they are at 0, the page offers to turn them on.
- **Export region** (1.15.130, redone in 1.15.189, creator, **single-GLB** region): the whole corrected file, `SALON-modifie.glb`. The button **appears only after a first change** by the creator (move, delete, restore, ghost, import) and stays hidden in a tiled region. The creator must be recognised when the page opens (room key remembered, or `Creator`): the page then keeps the original GLB in memory; otherwise the message "Full export: original file not kept, reload the page" is shown.
- **During an export** (1.16.35): the banner "Export in progress… Do not leave the region before it ends." stays until the download. Closing the tab, taking a portal or changing region through the map makes the browser ask for confirmation. At the end, a message gives the name of the file of the object.
- **Ghost** (1.15.189): a ghost object is written with `extras.ghost = true` (by the tile export and by the region export); the extra is removed when the object is solid again. When opening, the page reads this extra back: the reloaded file keeps its walk-through objects, with nothing for the visitors to do. Likewise, an object made solid by force is written with `extras.solid = true` (1.15.262).
- **Door made openable** (1.16.5): written closed, with `extras.door` on the leaf (`g`: number of the door in the file; `v`: `[kind, side, direction, angle, closing, link, noise]`, kind 0 hinged or 1 sliding, closing in seconds, 0: stays open, noise 0 or 1, absent: 1) and on the parts that follow it (`g` alone). The page reads this extra back when opening, as a single GLB and in tiles.
- **Main part changed alone** (1.15.288): in the exported file, its shape is moved to a node of its own, stored under the original node (name followed by `__own`, `extras.ownPart = true`). The other parts stay where they were, and the picture does not change.
- **Replacing the file.** Copy the exported file into the site folder and give it back its original name: `T_x_y.glb` in the `NOM.tiles` folder for a tile (the `NOM.tiles.json` index is not touched); `NOM.glb` for a modular page; for a standalone page (a single `.html`), build the page again with `glb2html.py` from the exported file, given back its original name in the region's folder: the doors, lights and particles are found by that name (§ 6.18). Keep the original beside it until the result is checked in the page.
- **Known limits**: after **Delete**, meshes left without a node stay in the file: it does not shrink. In a single-GLB region, an object's reference is its name, with its rank when several nodes share the same name; very repeated names therefore make locating less reliable. The original of a single-GLB region is kept in memory for the creator only.
- **Tried**: `tests/menu_objet.py` (export of the object alone, region export: deleted, moved, ghost, imported, button, glTF validator with no error), `tests/tuiles_objet.py` (tile export: references, names, hierarchy and images identical, glTF validator with no error, ghost), and by Klaatou on 15/12/2026 (Green Valley: a 21.4 MB tile; `2Worlds_City.glb`: 12 MB for 11.5 MB). **Not tried**: opening the exported file in Blender for a single-GLB region after several changes.

### 7.74 Objects shared between visitors, "Keep" box and the `--no-edit-objects` option (1.15.246 to 1.15.255)

**What is shared.** Everything the Place menu (the move pad, § 7.70) does to an object is seen live: **move, rotation, tilt, roll, size, reset to origin**. So are **Delete** and **Restore**, **Make ghost** and **Make solid** (1.15.255; before, personal), and **Import GLB**: the GLB is sent to the presence server (50 MB at most per file, option `--import-max-mb`), which gives it to the other visitors, present or arriving later. For the other visitors, a dropped or imported object is **solid**: their collision grid is rebuilt as soon as it is dropped (1.15.251) or received (1.15.253, also in a tiled region when no tile is loaded under the avatar). A newcomer gets the imported GLBs even if the region model is not ready yet: the page asks again every 1.5 s until it succeeds (1.15.252).

**What is kept: the creator and the "Keep" box (1.15.255).** A change (moved, deleted, ghost, imported) made by the **creator** (§ 7.72) is kept straight away. A change made by a **visitor** is seen live, but **forgotten when the room empties** (last visitor gone) and never written to disk. The **Modified (n)** button (creator only, while walking; on a touch screen, in the **Menu**) opens the list of modified objects: for each, its name, what changed (deleted, ghost, moved, imported) and a **Keep** box. Ticked, the object is kept, also after a server restart; unticked, it is forgotten when the room empties, and the file of an imported GLB is then deleted. **Room key typed after arriving** (1.15.265): the server is told at once, without reloading the page; what this page has changed since it arrived is kept too. Before 1.15.265, the page had to be reloaded and the change made again. **Keep all** and **Keep none** (1.15.266) tick or untick the whole list at once. The window moves by its title and is resized by its bottom right corner (mouse); its place and size are remembered by the browser; double-click on the title: original place and size.

**Finding a changed object (1.17.25)**: in the **Modified** list, the **See** button puts the avatar in front of the object, facing it; an arrow and a frame show it for 20 seconds, even through the walls. For a deleted object, it is its place. **Backspace** brings back to where one was.

**What the server keeps.** Per room: the last place and size of each moved object (3000 at most), the list of deleted objects, that of ghost objects, that of objects made solid by force (1.15.262), the doors made openable (1.16.5) and the imported GLBs (500 at most and 2 GB at most, options `--import-max-count` and `--import-room-mb`). Only the kept objects are written in the folder of the `--objects-dir` option (default `presence_objets`, next to the script; `--objects-dir ""`: memory only, lost at shutdown) and read again at start: one `SALON_hash.json` file per room (room name cleaned, 40 characters at most, then 8 characters of hash) and one `SALON_hash.identifiant.NOM.glb` file per imported GLB, `NOM` being the cleaned original name, 40 characters at most (1.15.251; older files, `SALON_hash.identifiant.glb`, are still read). A newcomer gets this state with the `welcome` message (`objs`, `objdel`, `objimp`, `objghost`, `objsolid`, `objdoor`, `objkeep`); the page applies what it finds, and retries for 3 minutes for an object of a tile not yet loaded. The region file is never changed: to keep a change for good, the creator exports it (§ 7.73) and replaces the file on the server; **Keep** is mostly for trials.

**Resetting a room.** Stop the presence server (it keeps the state in memory and would write the file again), delete in the `--objects-dir` folder the room's `SALON_hash.json` file and its imported GLBs (`SALON_hash.*.glb`), start the server again. To do after replacing the region file with an export: otherwise the server keeps sending its changes on top of those of the file, and an imported GLB shows twice.

**Server update.** Batches 1.15.246, 1.15.251, 1.15.255, 1.15.262 and 1.15.265 change `presence_server.py`: after `python build.py`, start the server again from the `presence_server.py` of `dist\` (`PROCEDURES.md` § 6, step 8).

**`--no-edit-objects` / `--allow-edit-objects`** (`glb2html.py`, default: allowed, like `--no-export`). The option writes `"noEdit": true` in `NOM.config.json`: a visitor can no longer **take, move, delete, restore or import** (the bubble loses Take and Delete, the "Deleted" button disappears, a message "This page's author does not allow objects to be modified" is shown). The creator (§ 7.72) keeps everything. The **server also refuses** these messages from a visitor in a closed room. `--update` only touches the key when one of the two options is given.

**Driving has its own flag**: `--no-drive-objects` / `--allow-drive-objects` writes `"noDrive": true`; without it, **Drive stays allowed even with `noEdit`** (the driven object is seen by the others, the server accepts its positions), and conversely. The creator keeps everything.

**Room declaration.** Since 1.15.246, the page says in its `hello` whether it is a creator's (`Creator`, § 7.72) and whether the room is closed to changes. A `cr: true` (DJ, lights, night, moderation, visits journal without key) is accepted **only in a room where a page declared itself creator**; the declaration is kept with the room's objects. This protects against accidents: the server cannot read `NOM.config.json`, so a cheating client can declare itself creator. Against that, the room key (`--no-trust-creator`, § 7.72) remains the only real barrier.

**Limits.** Server messages may be up to 64 KB since 1.15.246 (4 KB before) to carry the GLB pieces. An object of a tile not yet loaded is picked up later; a newcomer without the latest page version does not see these changes. **Restart the presence server once** for 1.15.246.

**Tried**: `tests/objets_partages.py` (real server, several Chromium pages: place, rotation, size, delete, import, closed room, cheating client, room declaration, server restart). **Not tried**: tiles, very large imports, Windows, Edge.

**When a DJ is active** (1.16.89), visitors no longer change anything until the DJ ends or leaves: no importing, taking, moving, turning, resizing, deleting, restoring, making ghost or solid, adjusting a lamp or making an object give light. A message says so, and the buttons go away. An object that a visitor was holding goes back to where it was before being taken. What was already done stays. The creator keeps everything, the DJ keeps the DJ's rights. Still allowed to all: doors, switches, seats, dancing, driving. Nothing to set; the server refuses these messages too (`presence_server.py` 1.16.89).

### 7.75 Go back and places visited (1.15.295)

- **Go back**: the **Backspace** key, or the **"Go back"** button, returns to the place before the last jump (double-click, "Go to", R, arrival, portal, "Join", map); each press goes back one jump, also to another region or another site.
- **Places**: the **"Places"** button opens the list of the places left, the most recent first: a click goes back there. **☆** keeps a place and gives it a name, **×** deletes it, "Keep here" keeps the place where you are. The last place is also noted when you close the page.
- **Where it is saved**: in the browser, separately for each site (about 20,000 places; then the oldest without a star go away).
- **One history for all sites**: in the Places window, "New file…" creates `lieux_web3d.json` on the PC; on each other site, "Existing file…" and this same file. The page then keeps it up to date. It needs Edge, Chrome or a browser of the same kind, and a page in `https` (or local). If the browser asks for permission again, the button shows "Places (!)": open it, then "Allow".
- **Elsewhere** (Firefox, phone): "Save a copy" and "Load a copy".
- Going through a portal or the page's map tells the next page, in the address (`#from=`), the place left; it removes it from the address bar at once. The other site needs a page in 1.15.295 or later.
- Test: `tests/lieux.py`.

### 7.76 Personal backup: "Versions" window (1.16.90, 1.16.94)

While walking, **Menu**, **Objects**, **Versions**. The window lists what **you** changed during the visit: objects moved, deleted, ghost or solid, lamps, imported GLBs; for a creator, also doors, vehicles and dances. An F5 does not forget it; closing the tab does.

- **Save to my disk**: a zip file, with the name of the region and today's date, with your imported GLBs in full. Neither the changes nor the imports of others are in it; driving an object is not a change.
- **Restore a file**: each object goes back to its place. An object not found in the region is listed and stays in the file. A file from another region asks for a confirmation. With `--no-edit-objects`, nothing is touched.
- **In an online region** (1.16.94, `presence_server.py` 1.16.94): restoring opens a **version**, under your nickname. It starts from the region as its creator keeps it, without the passing trials of others, plus your file. The visitors present get a message; in the same window, everyone shows **The region** or a version, and changes at will. A label at the top of the screen recalls the version shown; a click on it goes back to the region.
- **What happens in a version**: those who show it can change it together, and only they see it; the same object can be moved differently in the region. Doors, switches and driven objects are still seen by all, in real time, except a GLB imported in a version, which only exists there. Everyone sees and talks to everyone; someone may therefore seem to sit on nothing. The creator who shows a version can export it (§ 7.73).
- **End of a version**: **Close my version** button, or one minute after its author leaves (a cut or an F5 does not close it). Everyone goes back to the region; the server keeps nothing of it. One version per visitor, ten per region. While a DJ is active, everyone is in the region, and the versions open again afterwards.
- **Place in the region** (1.17.13, `presence_server.py` 1.17.13): when the file holds imported GLBs, the page asks **Place in the region** or **Make it my version**. Once placed, everyone sees them without choosing anything, and several files placed by several visitors show together. They leave one minute after the visitor who placed them (an F5 or a cut does not remove them), or at once with **Remove my placed objects**; when all are gone, the region is the original one again. Those the creator keeps (**Keep** box) stay; the creator's own are kept by default, like all of the creator's changes. The same file placed by two visitors makes no duplicate, and stays as long as one of them is there.
- **What is not placed**: what the file changes in the objects of the region (moved, deleted, lamps), and, for a visitor, doors, vehicles and dances. The page says so; a version shows it. A version shows the region as its creator keeps it, so without the objects placed by visitors.
- **Two batches in the same spot**: the page names the imported objects that take the same place; **Take the whole batch again** lets you shift yours. Nothing is blocked. An import made by hand stays until the region is empty, as before. Tried: `tests/poser_lot.py`.
- **Taking one's objects to another region** (1.17.12): restore the zip there, accept the warning, then **Bring everything in front of me**. All your imported objects arrive together, with the same places between each other, in hand as one; U puts them down. Then each can be taken alone with Take, or all together with **Take the whole batch again**: the batch is back in hand where it is, without coming in front of you. The objects of the old region that do not exist here are listed and left. A new save belongs to the new region, with its own places. Tried: `tests/imports_ici.py`.
- **Contents**: `sauvegarde.json` (places, deleted objects, settings) and an `imports` folder. A zip made again by another tool is read too.
- **Tried**: `tests/sauvegarde_perso.py`, `tests/versions.py`.

### 7.77 Creating, moving and setting the zones in the page: "Zones" mode (1.17.11, 1.17.12, 1.17.18 to 1.17.21)

For the creator (`"Creator": true` or room key), while walking: **Menu**, **Objects**, **Zones**. Each zone carries a label with its name, up to 60 m, 40 at most (the nearest).

- **Choosing a zone**: click its label, or what it shows (picture, screen, model). The pad opens.
- **Moving**: the arrows of the pad (10 cm) or of the keyboard, Page Up and Page Down; Shift goes faster; **Precise** or Ctrl: 1 cm and 1°. A picture, a screen or a sign slides along its wall, even a slanted one.
- **Turning**: pictures, screens, signs, models and arrival points (an arrow shows the direction of view).
- **Spotlight**: **Move the aimed point** chooses what the arrows move, the lit point or the spotlight. Its sweep: see below.
- **Day and night sounds** at the same place: they move together.
- **Undo the changes of this zone** puts back its place and its settings; **U** or **Put down** releases it.
- **A zone linked to an element of the model** (`mesh`) follows this element: it is not moved here.
- **During the mode**, portals, links, doors and sounds do not react to clicks; a double-click still teleports.

**Adding a zone** (1.17.12): the list of the pad, with no zone chosen. Nine kinds: portal, link, picture, video screen, 3D model, music or sound, radio, spotlight, arrival point. The zone appears 3 m in front of the avatar, already chosen.

- A picture or a screen goes flat on the wall aimed at in the center of the screen, less than 10 m away.
- A spotlight is placed 4 m above what it lights.
- The first arrival point of a region is called `default`: it is the entrance.
- **From the DJ window** (1.17.25): **+ Spotlight**, **+ Music**, **+ Radio**, **+ Video screen** place a zone that the DJ controls; **Close** brings back to the DJ window.

**Settings** opens a form: name, file or address, size, radius, trigger, and what is specific to the kind (color, intensity, range, angle and group of a spotlight, for example). The result shows at once.

- A video, a model or a folder of sounds must already be in the folder of the region; an image from the PC is placed directly (see below). An image or a model that is not found is reported in the form.
- What is not in the form is set in the file and is never lost: fade of a slideshow, radio with several streams, private zone, cover.
- **Music and video screen** (1.17.25): **Shared list** (`sync`) and, for a music, **DJ live** (`live`), § 5.20.
- **To be saved** (1.17.25): above the button, the pad names what has changed, zone by zone.

**Placing an image from the PC** (1.17.18): drag it from a folder onto the page, at the wanted spot of the wall; the "Zones" mode opens by itself. Or, with no zone chosen, **Place images…**: it goes on the wall aimed at in the center of the screen.

- The image shows at once, for you alone. **Save** copies it to the `medias` folder of the region, then writes the zones file.
- **Several images at once** make a slideshow on a single picture, in the order of the names (2 before 10). They go to `medias/diaporama_1` (or the next free number). The form sets the duration of an image and the random order.
- **Name already taken** by another image: the new one is called `photo_2.jpg`, nothing is overwritten. The same image is not copied twice. The signs forbidden in a file name become `_`.
- **Very large image** (more than 2048 pixels on a side, or 4 MB): the page offers to reduce it, to JPEG, or to WebP if it has transparent parts. A GIF is never reduced.
- **Changing the image of a picture**: its form, **Choose a file…**.
- Formats: jpg, png, webp, gif, avif. The text after the first `-` of the name becomes the caption, as for the other pictures.
- Without access to the folder, a `NOM.medias.zip` is downloaded with the zones file: unzip it in the folder of the region.

**Sweep of a spotlight** (1.17.19): the light follows a path, the spotlight stays in place.

- Choose the spotlight, look at the floor or a wall (a cross marks the center of the screen), then **Add a point to the sweep**. The point lit before becomes the start of the path. Look elsewhere, start again: 64 points at most.
- The path is drawn with a number for each point. A click on a number chooses it: the arrows move it, **Delete point** removes it, and an added point goes right after it. **Move point**, released: the arrows move the spotlight again.
- The form sets the speed and the end of the path, back and forth or in a loop. If only one point is left, the spotlight is fixed again.

**DJ scenes** (1.17.19): with no zone chosen, **DJ scenes…** (page with a shared shell).

- The boxes turn each spotlight, and the lights of the OAR, on or off **for you alone**, as long as the window is open.
- Give a name, then **Save as a scene**: the state of the boxes becomes a scene of `NOM.scenes.json`. The same name replaces the scene, if it has only lights.
- **With color, strength and sweep** (1.17.26): the scene also keeps the settings of the moment, made with **Set** in the DJ window; they are shown here, and the box is ticked by itself if there are some. A spotlight that is on and was never set is given back the creator's settings.
- **See** shows the lights of a scene; it can also be renamed, moved up, deleted. A spotlight missing from the region is named.
- **Save**, in the pad, writes the file; the previous one stays as `NOM.scenes.bak.json`. Music and waits are written by hand (§ 5.20) and are never touched. A folder whose scenes differ from those of the page is refused.
- A scene is played in the **DJ** window. Eight spotlights light at a time (§ 5.25), the nearest to the visitor.

**Lights** (1.17.31): with no zone chosen, **Lights…** (page with a shared shell). You alone see the settings until you save, which writes them in `NOM.config.json`.

- **The region opens at night** (`night`) and **Base lighting** (`ambient`): the darker the region, the more the spotlights and their beams stand out.
- **Spotlight beams** (`beams`) and **Spotlights on together** (`maxSpots`), § 5.25.
- These are starting values: a visitor who has set his own keeps it.

**Sea** (1.17.20): with no zone chosen, **Sea…** (page with a shared shell). You alone see the settings until you save; a cross marks the aimed point.

- **Show the sea**, its color, its level in meters. **Set the water at the aimed level**: look at a quay or a beach, the water goes there.
- **Animated waves**: their height, and the **calm areas** where they fade out (radius where the water is flat, and width of the fade around it, 1.17.36). It is the former "hole" of the viewer: the water stays there. The first one always exists; **Add a calm area here** makes one at the aimed point, 9 at most (1.17.21).
- **Add a hole here**: a circle where the water is not drawn, over its whole height, for a cellar or a dock. Aim at the bottom. 16 at most per region (1.17.21); two holes that touch make a single one, for a long cellar. Nothing floats there: a boat needs water.
- **Holes and calm areas** are chosen by their number. The radius can be set, the arrows of the window move by 50 cm (Ctrl: 10 cm), **Put here** sends to the aimed point, **Remove** takes away.
- **What a calm area is for**: keeping the water flat around the island (otherwise the waves go through the piers, the cellars and the houses at water level), in a lagoon, in a harbour. It is a circle: it does not follow the coasts. The original one suits an island in the middle of a 256 m region; a large region or an off-centre island needs it moved, or more of them. The window shows the really flat radius; in the file, `radius` (or `hole`) is the radius where the waves have half their height, and `fade` half the width of the fade. The sea has a point only every 10 m or so: the window takes it into account.
- **Save** writes only the changed values in `NOM.config.json`; the previous file stays as `NOM.config.bak.json`.
- A visitor who sets the sea himself in Settings keeps his choice, until the creator changes it again.
- Without the page: `--sea-hole X Z R` and `--calm-zone X Z R F` of `glb2html.py`, which can be repeated, or `"seaHole": [{ "x": 12, "z": -40, "radius": 8 }]` and `"calmZones": [{ "x": 80, "z": 20, "radius": 30, "fade": 10 }]` in the file, in the frame of the zones.

**Copy** puts the copy next to it; that of a picture stays on the same wall, and the aimed point of a spotlight follows. **Delete** removes the zone; **Bring back** restores the last deleted one, until you save.

**Save** writes `NOM.zones.json` in the folder of the region, chosen once and remembered by the browser. A region without zones: the file is created, and the folder is recognized by its `NOM.config.json`.

- The previous file is kept as `NOM.zones.bak.json`, a single copy, replaced at each save.
- Only what changed is written: the private zones, which the page does not see, and the other keys stay. A zone that was set and was in the old format (`type`, `target`) moves to the current format. After a deletion, the zones without `id` get the one the page gave them. A folder without this file, or a file that does not have the same zones, is refused and nothing is written.
- It takes Edge or Chrome, and a page opened in `https` or on `localhost`. Elsewhere, the file is downloaded: copy it into the folder of the region.
- **The chosen folder must be the one the site shows.** With a host, save in the copy on the PC, then send it.
- Before saving, you alone see the changes, and an F5 erases them. The region stays open to visitors meanwhile.
- After it, visitors see them when they reload the page. When the site already shows the new file, a chat line tells those who are there; otherwise, the page reminds you to send the file to the host.

Not yet in the page: copying a video, a sound or a model into the region. Copy them by hand into its folder. Tried: `tests/zones_deplacer.py`, `tests/zones_creer.py`, `tests/zones_images.py`, `tests/zones_balayage.py`, `tests/zones_mer.py`.

### 7.78 Private region: a password at the entrance (1.17.16)

With a `password` key in `NOM.config.json`, the page asks for the password before loading anything else: neither model, nor zones, nor name of the region. The browser remembers it. The presence server has no part in it: it serves the chat and the avatars, as elsewhere.

- **Setting or changing it**: creator (`"Creator": true` or room key), while walking, **Menu**, **Objects**, **Private region**. The page writes in the folder of the region, like the "Zones" mode (§ 7.77): Edge or Chrome, on the PC that has this folder. The password is scrambled there; the previous file stays as `NOM.config.bak.json`.
- **By hand**: `"password": "sesame"`. Whoever opens the file can then read it.
- **After a change**, the old word no longer works, even in a browser that remembered it. A guest still there is sent back to the entrance within a minute. A region that was open sends nobody back: those inside stay until their F5.
- **Open to all** empties the key.
- **The map**: `glb2html.py --scan-sites` does not put a private region on it, and removes it; its place (x, y) is printed. Making the page again with `glb2html.py` keeps the password.
- **What it protects**: the entrance, against the curious. The files are not encrypted: whoever knows their address can download them. A standalone page has no password.

Tried: `tests/region_privee.py`.

## 8. Load a tiled region in the page (`glb2html.py --tiles`, v30)

A region of several hundred MB or several GB does not fit in a browser: after `glb2tiles.py` (§ 4.1), the **shell** loads only the tiles close to the avatar and unloads the distant ones, and (v31) shows in the distance the **light overview** `NOM.overview.glb` when it exists. Without the `tiles` field in `NOM.config.json`, the page behaves exactly as before (a single `NOM.glb`).

### 8.1 The commands (PowerShell, a single line)

| To                         | Command                                                                                                                    |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Split                      | `python glb2tiles.py "P:\regions\4X4.glb" --exclude "Freebies"` (writes `4X4.tiles.json` and `4X4.tiles\` next to the GLB) |
| Put the region in the site | `python glb2html.py --shared-shell -o "P:\site\4X4.html" --tiles "P:\regions\4X4.tiles.json"`                              |
| Open                       | `http://…/index.html?region=4X4` (the common shell, as in `REFERENCE_JSON.md` § 11.12)                                                            |
| Try another radius         | `index.html?region=4X4&radius=300`                                                                                         |
| Change a setting           | run the same command again with the option: nothing heavy is copied again                                                  |

`-o` designates the region (its name without extension). No `.glb` as input. `--tiles` alone (without `--shared-shell`) gives a shell of its own, `4X4.html`. Written: `4X4.config.json` (`tiles` field), `4X4.zones.json` (if missing or if a source of zones is given), the shell and `lib/` if they are missing. **`4X4.tiles.json` and the tiles folder are only copied if they are not already next to the page**: putting `-o` in the tiles folder avoids any copy ("already beside the page: nothing is copied"); otherwise the script copies what is missing or has another size, file by file, and says how many. There is no `4X4.glb`. Like any modular mode, the page needs http/https.

### 8.2 The parameters (in `NOM.config.json`, with their options)

| Key / option                                | Default   | Meaning                                                                                                                                                          |
| ------------------------------------------- | --------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tileRadius` / `--tile-radius`              | 150       | m: load the tiles whose **box** (min / max of `NOM.tiles.json`) is closer than this radius to the avatar, on the X,Z plane (distance 0 = the avatar is in the box) |
| `tileMargin` / `--tile-margin`              | 60        | m: unload beyond radius + margin (hysteresis: no back-and-forth at the limit)                                                                                    |
| `tileMaxMB` / `--tile-max-mb`               | 200       | MB of tiles loaded at the same time (weight of the `.glb` files)                                                                                                 |
| `tileMaxTriangles` / `--tile-max-triangles` | 8 000 000 | triangles of tiles loaded at the same time                                                                                                                       |
| `tileConcurrency` / `--tile-concurrency`    | 4         | simultaneous downloads                                                                                                                                           |

`?radius=NNN` in the address replaces `tileRadius` for this opening (10 to 5 000). These keys only exist in the config for a tiled region.

### 8.3 What the page does

- **Start.** The tiles around the starting point load first, the closest first: the arrival of the link (`#spawn=…`, otherwise the `default` arrival) if the page is opened by a portal, otherwise the camera target. "Loading…" stays displayed until the tiles containing this point are ready (or have failed); the others come afterwards. A partial ground is normal as long as everything is not there: a tile only contains its terrain patches and its objects.
- **During the visit.** The reference point is the avatar in walk mode, or the target (the landing circle) in the global view. Every 250 ms: unloading of the tiles beyond radius + margin, loading of those within the radius. If `tileMaxMB` or `tileMaxTriangles` would be exceeded, the **most distant loaded tiles** (at least 30 m more distant than the one to load, unless that one contains the avatar) go first, and only if the room gained is enough (1.15.304: before, tiles left and came back in a loop, and distant foliage flickered); a tile containing the avatar is loaded even if it alone exceeds the budget (warning in the console).
- **Memory.** An unloaded tile frees its geometries, materials, textures and decoded images. The budget counts the **weight of the files**: decoded textures weigh much more in graphics memory than their compressed file; if the page is heavy, lower `tileMaxMB` or `tileRadius`. The collision grid of each tile costs about 36 bytes per ground and wall triangle, plus the index: at 8 million triangles, count several hundred MB.
- **Walk mode and collisions.** A collision grid is built per tile, in slices so as not to freeze the image, and deleted with the tile. Ground and walls only come from ready tiles. The avatar **never moves towards a point whose tile is not ready**: it stays where it is, the text "Loading the ground…" is shown, and it moves again as soon as the tile is ready (never a fall). **F** waits for the tile under the avatar before starting walk mode (F again: cancel); an internal portal or a double-click towards a zone not loaded waits in the same way. The terrain patches have shared edges: the ground continues from one tile to the next without a step.
- **Failed tile** (missing file, HTTP 404, unreadable GLB): message at the top of the page and in the information line, warning in the console, new attempt after 3 s, 6 s, 12 s… up to 30 s. The other tiles are not delayed. An avatar does not cross the box of a failed tile (same rule as "not ready").
- **Information line** (text only), in the help panel at the bottom left (can be hidden with H), otherwise in a small frame: "Tiles: 7 loaded / 106 · 74 MB · 2.10 M triangles", with "· 2 in progress" and "· 1 failed (will retry)" when there are some, then (v31) "· Overview (counted apart): 23.1 MB · 1.40 M triangles": the overview is counted apart, outside the 200 MB / 8 M triangles of the budget.
- **Overview (v31).** If `NOM.tiles.json` mentions `overview`, the page loads it **first** (before any tile), with the same path security rules as the tiles. It shows the whole region in light geometry, without images. Each cell (one node per tile file) is **hidden as soon as the matching detailed tile is displayed** and shown again when the tile is unloaded or has failed: never both, never a hole during loading. It is used **neither for collisions, nor for the ground, nor for "Loading the ground…"** (walk mode always waits for the tile), and does not count in the `tileMaxMB` / `tileMaxTriangles` budget. A **double-click** on it in the global view places the target on the distant point; the real ground takes over when its tile is ready. If it cannot be found or read: warning in the console, "Overview unavailable" in the information line, the region works as in v30.
- **Global view.** With the overview, the camera frames **the whole region** (maximum distance, fog and far plane follow the extent). Without it (old `NOM.tiles.json` or `--no-overview`), as in v30: only the tiles loaded around the target, and the camera frames the loading radius.
- **Leaving walk mode (v31).** F to leave places the target of the global view on the ground under the avatar and keeps the camera offset from before entering walk mode; the loader follows this target, so the tiles around the avatar are not unloaded.

### 8.4 Frame, rotation, sea, zones

- **Frame.** That of the original model: **no recentring** (the tiles keep their coordinates). The coordinates of the zones, arrivals, camera target and sea hole are therefore in this frame, not in the viewer's (which recentres the whole model, something that cannot be done with tiles). `--rotate` (0, 90, 180, 270) turns the root of the tiles around the vertical axis through the origin; as in § 9.1, the stored values are in the already rotated frame, and so is the default target written by `--tiles`.
- **Default target and sea.** Without `--target`, the camera target is the centre of the extent of the tiles, at a height of 20 m; without `--sea-y`, the sea is at the water level written in the tiles index (`waterHeight`, § 3.13), otherwise at 20 m (OpenSim's water). The sea is centred on the centre of the extent; the hole (`--hole`, `--hole-x`, `--hole-z`) is relative to this centre. To remove the sea: `--no-sea`.
- **Free zones** (cylinders with coordinates, arrivals, portals, signs): as before. **Zones linked to an object** (`mesh` field, v32): if the tiles carry the object references (`glb2tiles.py` v32, § 4.1), the zone **appears when the tile containing the object is loaded** and disappears when it is unloaded: clickable, E key closer than `radius` m from the object, as in single-GLB mode. An object spread over several tiles: the zone follows the **box of the whole object** (stored in the tiles), as soon as **one** piece is loaded. Tiles from before v32: zone **ignored**, with "zone “id” ignored: linked to the element “…” … (tiles written without object references: split again with glb2tiles v32)" in the console, and a warning from `glb2html.py` when generating. Presence, chat, world map, portals: unchanged. The viewer now opens a tiled region (§ 5.14).
- **Displayed position (v32).** The help panel (H key, bottom left) gives as text the **position of the target** in the global view, or of the **avatar** in walk mode: "Position target (global view): x 123.5 · y 15.0 · z -77.7 m", in metres, one decimal, in the frame of the original model: that of the zones. Handy to note a spot.

### 8.5 Limits of this version

- The overview is coarse: small objects (under `--ov-threshold`), glass and skinned objects are not in it, the colours are flat, the terrain has a 4 m step; at the edge of a loaded tile, the ground height can differ by a few decimetres between the tile (1 m) and the overview (4 m).
- Meshes shared between tiles are duplicated in each tile that uses them (standalone tiles): more MB downloaded.
- A single mesh heavier than the `glb2tiles.py` budget stays in a single tile (no split by triangles).
- A tile very heavy in triangles stays costly to process: the construction of its collision grid is sliced, not removed.
- No OpenSim terrain textures yet (vertex colours from `oar2glb.py`).

### 8.6 Starting at an arrival (`#spawn=`, `#pos=`) in a tiled region

**What used to happen (measured, 22/10/2026).** With a `#spawn=chateau` link, the loader took the arrival as its reference for **only 4 seconds**, then went back to the default camera target. If the arrival's tile was not ready at that moment (heavy tile, slow processor or network), it was **unloaded and its download abandoned**, the tiles around the target loaded instead, and the page waited 120 seconds before going on, **behind a black screen without any text**. Reproduced on a synthetic region of 16 tiles, two of them with more than a million triangles (23 MB, `tests/glbfab.py`), processor slowed down 10 times (Chromium developer tools): black screen **121.6 s**, avatar in walk mode at **125.7 s**; with v33: walk mode at **7.1 s**. Without slowdown: 2.6 s before, 1.6 s after. The measured cause is the 4 s window (the arrival's tile, unloaded, was requested again later); the construction of the collision grid was not the cause on this synthetic region (142 ms of computation for 1 million triangles without slowdown, 2 s at x10).

**What v33 does.**

- The requested arrival point (`#spawn=ID`, or `#pos=x,y,z,yaw`, or the `default` arrival when opening without a link) is the **loader's reference until walk mode starts** (or until the target of the global view is moved), never the camera target.
- The tile or tiles containing this point start **before the overview and before any other tile**; **no other tile starts** until those are ready (or have failed).
- Their collision grid goes first in the queue, with a **time budget per frame of 40 ms** (6 ms for the other tiles). During walk mode, the grid of the tile containing the avatar **always** goes before the others.
- **Never a black screen without text**: from the start, "Loading the ground… 0/1 tile ready · 3 s" (tiles ready out of tiles expected, elapsed time), on a black background with framed white text. **After 15 s**, the black screen is removed: you see the scene (overview included) with the text, and walk mode starts as soon as the tile is ready. After 60 s, the text adds "long wait (heavy tile or slow network)"; the 120 s delay no longer exists. **Since 1.8.6**, for a tiled region opened by a link with an arrival (`#spawn=` or `#pos=`), this black background is no longer put up at all: the global view, then the overview as soon as it is ready, stay visible under the text, as when coming from the global view; walk mode starts as soon as the tile is ready, with a clean change of view. A single-GLB region keeps the black fade while it loads, which is short. The loading time does not change. Test: `tests/demarrage_lien.py`.
- If loading fails, the error message is no longer hidden behind the black screen.

**`#pos=x,y,z[,yaw]`** (numbers only, decimal point, values limited to ±100 000; anything else is ignored): anonymous arrival at this point, with the same loading rules. The frame is that of the original model in tiles mode, that of the page (recentred model) in single-GLB mode. The help panel offers **"Copy the link to my position"**: address of the page (with `?region=`) followed by `#pos=x,y,z,yaw` (2 decimals), readable when opening; without a clipboard, the link is written in a field of the panel.

**`#look=x,y,z`** (1.16.14), to add after `#pos=`: once the avatar is placed, the page puts it where this point can be seen, facing it, and shows the point for 20 seconds with an arrow visible through the walls. Same frame as `#pos=`. The links of `scripts_oar.py` use it.

**One line per tile in the console** (the browser's F12 key) when it becomes ready or fails, to paste into the diagnostic chat:

```
[tile] NOM.tiles/T_3_0_1.glb ready: 14.0 MB · 1002668 triangles · wait before download 0 ms · download 278 ms · GLB parsing 28 ms · wait in the grid queue 53 ms · grid construction 142 ms of work (1004 ms elapsed) · total 1310 ms
[tile] NOM.tiles/T_3_2_4.glb: failed after 2100 ms (HTTP 404)
```

"Grid construction" = computation time actually used; "elapsed" = clock time between entering the queue and the end (includes rendering the frames). `viewer.tilesState().log` (browser console: `__viewer.tilesState().log`) gives the same values as numbers.

### 8.7 `glb2html.py --tiles --zones` with the file already in place

If `--zones FICHIER` designates **the destination `NOM.zones.json`** (same path once resolved, absolute or relative), nothing is copied, nothing is rewritten, nothing fails: the script says "zones already in place". The file is therefore not filtered by the `public` profile nor reformatted. Without `--zones`, an existing `NOM.zones.json` is kept anyway.

### 8.8 The tiles line

In a region split into tiles, the Information / State window (key I) gives, each on its own line: the loaded tiles (`Tiles: N loaded / total · MB · triangles`, with "in progress" and "failed"), the tile(s) under the avatar while walking (`Tile(s) under the avatar: T_3_0_5.glb`; two names when the boxes overlap; nothing outside walking) and the overview. The weight shown is that of the files **actually received**; the `tileMaxMB` budget keeps counting the `bytes` of `NOM.tiles.json` (weight before compression), so a compressed region loads as many tiles as before. The viewer shows the same mention. `tilesState()` gives `here` (tiles under the avatar), `got` (weight received) and `bytes` (budget).

### 8.9 Renamed tiled region

`NOM.overview.glb` keeps in each node the path of its tile as it was when the region was split (`NOM.tiles/T_3_0_0.glb`). Up to v51, renaming the folders and the index paths by hand left the overview **visible under the detailed tiles**: overlapping surfaces, moire and dark patches on the terrain and the rocks (Klaatou's case, Houses region, 25/10/2026). Since v52, the page finds the cell by the **tile's file name** when the full path does not match (unique in a region; otherwise the cell stays visible, never a hole). To rename a tiled region: rename `NOM.tiles`, `NOM.overview.glb`, `NOM.tiles.json`, `NOM.config.json` and `NOM.zones.json`, fix in the index the tiles' `file` paths and `overview.file`, fix the `tiles` field of the config, then copy the v52 `index.html` shell. There is no need to regenerate the overview.

## 9. World map

The world map (`carte.html`) presents the regions of one site from `regions.json`, which is prepared in the viewer or with `glb2html.py --scan-sites`. Format of `regions.json`: `REFERENCE_JSON.md` § 11.6. The `galerie-photos.zip` and `region-simple.zip` packages have their own map, with a single region: `site/carte.html`, `site/regions.json` (the card) and `site/vignette.jpg` (320 x 320 pixels); their renaming script keeps the card up to date. It is a presentation page which the creator can complete with other cards.

### 9.1 World map

In the **World map** section, the **Arrival point of the visitors (identifier)** field tells where someone coming from the map arrives. The viewer shows under this field:

- ✔ if this arrival exists in the region;
- ⚠ otherwise (the visitor then appears at the usual starting point of the F key).

### 9.2 Create the world map

1. **Each region is registered in the same `regions.json`**, next to the pages (a single folder of pages, a common shell). For each region already generated, a `--update --register` command, **a single PowerShell line** (name, position on the OpenSim grid, optional thumbnail of at most 140 KB next to the page):
   
   `python glb2html.py --update -o "NOM.html" --shared-shell --register regions.json --region-name "Display name" --region-xy 1000,1001 --thumb vignette.png`
   
   The card gets the address `index.html?region=NOM`, the room and the presence server of the region's config. Giving the command again updates the card (identified by the room), without duplicates.

2. **Generate the web page of the map**: `python glb2html.py --update -o "NOM.html" --shared-shell --map-page carte.html` (it reads the regions of `regions.json` registered in the config of region `NOM`). For it to contain all the regions, run it **after** the registrations, or give `--map regions.json --map-page carte.html`.

3. **Open it through the web server**, not from the disk: the folder containing `carte.html`, `index.html`, `lib/` and the regions is served over http(s) (`python -m http.server` for a test, or any web server), then open `http://ADRESSE/carte.html`. Each link of the map opens the region at its arrival point, with the nickname typed at the top of the page.

4. **The region pages** show the map with the **M** key (**Ctrl+M** in walk mode): `--map-url http://ADRESSE/regions.json` (several addresses separated by commas, merged) makes them read `regions.json` again at each opening, without generating the pages again.

**Since v47**: the map page can also be a universal `carte.html`, with no region inside, that re-reads `regions.json` at every opening (§ 9.7).

### 9.3 `--update` and the world map

`glb2html.py --update` now also accepts `--register FICHIER`, `--region-name`, `--region-xy`, `--region-url`, `--region-spawn`, `--thumb`, `--map`, `--map-url` and `--map-page FICHIER.html`: it applies what is given and keeps everything else (config and zones, as before). The room and the presence of the card come from the existing config when you do not give them again.

**With `--update`, the relative paths of `--register`, `--map`, `--map-page` and `--thumb` are relative to the page's folder (that of `-o`)**, and not to the tools folder or to the launch folder; the final message repeats it with the folder. An absolute path is respected. `--region-name`, `--region-url`, `--region-xy`, `--region-spawn` and `--thumb` without `--register` are ignored with a warning.

**Without `--update`**, the old behaviour is kept (a relative path of `--register` is looked for in the launch folder, otherwise in the tools folder, where it is created); when the file is not next to the `-o` page, a line says where `regions.json` is written and suggests `--update` or a full path.

### 9.4 The map tile

Under the name, one line of text (never colour alone): "3 visitors · 1 walker" on one line (v52; in French "3 visiteurs" then "1 promeneur" on two lines). Since 1.15.301, an empty region shows nothing. Visitors count the walkers **and** the spectators (pages open in the overview); walkers are only shown when there are some. The line only appears if the card has a room (`room`) and a presence server (`presence`, or the page's own). The word "visit →" is gone: a **tooltip** on hover says what the click does ("Click to enter the region (arrival: default)"). The region you are in keeps "● you are here". A finger has no hover, so no tooltip. Same display on the map page and in the map opened with M.

### 9.5 Optional address

The address under each tile is **hidden by default**. It is shown if `showUrl` is `true` in the header of `regions.json` (`REFERENCE_JSON.md` § 11.6), or if the visitor ticks the "Show addresses" checkbox at the top of the map page (next to the nickname). The visitor's choice is kept by his browser and wins over the file. An invalid address keeps its "(invalid address)" message. The address is shown under the card, **outside the link**: it can be selected with the mouse and copied (after v52; inside a link, a click-drag does not select the text), and the hover zoom stays on the card. The grid is only redrawn when the data changed, and never while text in the grid is selected (the counts wait for the selection to end).

### 9.6 `regions.json` with a header

Two forms, the plain list and the object `{"showUrl": ..., "regions": [...]}` (`REFERENCE_JSON.md` § 11.6). `--register` reads and rewrites the file keeping the header and the shape. An older `glb2html.py` wipes a file that is not a list: do not use it on a file with a header.

### 9.7 Two ways to make the map

- **Standalone mode**: `--map-page` writes a page with the list of regions inside. It opens from disk and is regenerated when the list changes (except with `--map-url`, which makes it re-read `regions.json`). The header's `showUrl` is taken over.
- **Hosted mode**: `python build.py` writes `dist\carte.html`, one page identical for every site, **with no region inside**. It reads the `regions.json` next to it at every opening, like `index.html` reads the `NOM.config.json` files. Copy it once next to `index.html`: `Copy-Item "P:\site\web_3d\dist\carte.html" "P:\site\carte.html"`. Nothing to regenerate when `regions.json` changes. It needs a web server: opened from disk, it says so; without `regions.json`, it says "Cannot read regions.json".

The two modes live side by side.

### 9.8 Not tested (v47)

A real phone (no tooltip with a finger), Edge, Windows, the PowerShell lines themselves.

### 9.9 The command

`cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --scan-sites "P:\_OpenSim\SL&OS\Web_3d\Sites" --dry-run`

`--dry-run` shows what would change without writing anything; the same line without `--dry-run` writes `Sites\regions.json`. The folder given is the one of the shared shell (`index.html` at the root); without `index.html`, a warning says so.

### 9.10 What the scan does

- One card per `NOM.config.json` file found in the folder and its subfolders (the `lib` and `_bak` folders and those starting with a dot are skipped, as is a file without a `room` field).
- Card address: `index.html?region=dossier/NOM`; room and presence server: those of the config (`room`, `presenceUrl`).
- An existing card is recognised by its room, otherwise by its address. Its name, place (`x`, `y`), arrival (`spawn`) and `id` are kept: only the address, room, server and thumbnail are updated. The name of a new card is the file name: change it once in `regions.json`, it is kept afterwards.
- A new region gets the first free cell of the `y = 0` row (never a place already taken: two cards at the same place make the map fall back to a plain list).
- The creators' cards (full address in `http` or `https`) are never touched. The header (`showUrl`) and the shape of the file (object or list) are kept. Without `regions.json`, the file is created with the header.
- Nothing is deleted: a local card whose region is no longer in the folder is reported as an "orphan" and kept.
- **Two configs with the same room (1.13.31)**: if two `NOM.config.json` files have the same `room` (a config copied from another region without changing the room, an old folder kept), the scan reports it on the error output (`[WARNING] room … shared by …`) and leaves those regions alone: their card is neither added, changed nor removed, even with `--prune-missing`. Give each its own room (`room` key of `NOM.config.json`): the scan then resumes normally. `--register` is not touched: it updates by room.

### 9.11 Thumbnails

An image `NOM.jpg` (or `.jpeg`, `.png`, `.webp`) next to `NOM.config.json` becomes the card's thumbnail, through a relative path (`houses/NOM.jpg`): `regions.json` stays light, and the path works from `carte.html` as from the map opened with M, both at the root. Without an image, the thumbnail already recorded is kept.

Recommended: a **square image of 320 x 320 pixels**, medium-quality JPEG (a few tens of KB, estimate). The tile shows it as a square about 155 pixels wide (`aspect-ratio: 1`); 320 pixels stay sharp on high-density screens. An image that is not square is cropped in the centre (`object-fit: cover`).

### 9.12 Not tested (v49)

Windows, Klaatou's paths, the PowerShell lines themselves.

### 9.13 Importing and exporting `regions.json`

"World map" section of the viewer:

- **Import regions.json** accepts the plain list as well as the object with a header (`{"showUrl": ..., "regions": [...]}`, `REFERENCE_JSON.md` § 11.6). Before v50, the object shape was refused ("array expected"): it is the one `--scan-sites` writes when it creates the file.
- **Export regions.json** gives back the imported shape: an object with the same header, or a list. The header is remembered by the browser, like the list of regions. Without an import, the export is a plain list.
- Every card keeps all its fields, including `presence` (presence server of an external region), which used to be lost on import.
- A file without regions is refused with the message "map file expected: list of regions, or object {"regions": [...]}".

### 9.14 Adding or updating this region

The **Add / update this region in the map** button updates the card of the same room in place, like `--register`: its position in the list no longer changes, an empty field (a thumbnail not captured, for instance) does not erase the old one, and the fields the viewer does not show (`presence`...) stay. The name, address, place and arrival come from the viewer's fields.

### 9.15 Not tested (v50)

Edge, Windows.

### 9.16 `carte.html`: count, total, two lines

Above the grid: "12 regions · Total: 3 visitors · 2 walkers". Each room is counted once; with an old server that does not answer `visitors`, only the walkers are counted (no invented visitors). In the cards and in the total, a number is never counted twice: "2 visitors, 1 walking" when there are spectators and walkers, "1 walker" when every visitor is walking, "1 visitor" when nobody is walking, "no visitors" otherwise. With a presence server started with `--map-names-key SECRET` (at least 8 characters; off by default), the card adds lines of nicknames, but **only for a map opened with that key**: `carte.html#pseudos=SECRET` (the same behind a region's address for the map opened with M; several parameters are separated by `&` or by `#`, as in `#name=Zoe#pseudos=SECRET`). Walkers first, the most recent first, five at most then "and 2 others"; then "global view:" with the visitors who are not walking (their nickname is the one their page sends; a walker who goes back to the global view keeps his). Without the key, or with a wrong key, the server's answer contains no nickname: only the numbers. The `#` part of the address stays in the browser and is not sent to the web server; the key itself is sent to the presence server, **in clear on a `ws://` address**: use `wss://` if it must stay secret. The server compares the key in constant time and stops listening after 5 wrong keys per minute and per address. Keep the address with the key to yourself: giving it away gives access to the nicknames. The old `--map-names` option (1.3.1) no longer exists: it gives no nickname and the server says so at start-up. A nickname is personal data: turn the option on only if your visitors are informed. `tests/carte_pseudos.py` (real servers, Chromium) checks the key, the order, the limit of five, both languages, the 5 attempts per minute and a booby-trapped nickname.

**The names key in the page (1.10.5 and 1.10.6).** Under the grid, before the footer, a **collapsed** "Names key" block (a click or Enter on the title opens it) holds a hidden field ("Show the key" box), a note and a status line. The key typed is **remembered in this browser, in clear** (`glb2html_map_key`); empty field: key forgotten. Priority: `#pseudos=` from the address (not remembered), otherwise the remembered key; the region map (M key) also takes the remembered key when the address gives none. The block stays collapsed at every opening, but the key is used all the same. The status line says for instance "key remembered in this browser (14 characters); accepted by the server": the key is never shown, only its length; the page knows whether it is accepted because the server adds the nicknames (`names`) to its answer only with the right key. Verdicts: waiting for the server, accepted, not accepted (wrong, too many tries, or a server without a key), accepted by only some of the servers. **A key refused by a server is no longer sent to it** until it is edited or the page is reloaded (before, the map sent it again at every poll, every 10 s, and used up the 5 tries per minute the server grants each address). The block disappears without a presence server. Check: `tests/carte_pseudos.py` (section 7b). **Not tried**: Windows, Edge, Firefox, Safari.

### 9.17 Arrival alert (sound and marker)

A checkbox at the top of `carte.html`, "Arrival alert (sound and marker)", remembered in this browser (key `glb2html_map_alert`). It only appears if at least one region has a presence server (otherwise there is nothing to watch, as in the online demo). When ticked:

- A **rise in the visitor count** of a room on the map between two polls is an arrival: two rising notes (660 then 880 Hz, like a walker arriving in the page), at most one beep every 2 s, and the **region's card is marked**: dashed outline that blinks, yellow background and the text "● arrival hh:mm" (never colour alone; no blinking if the system asks for reduced motion). The marker stays until the card is hovered; unticking the box clears it. The status line says "last arrival: region, hh:mm".
- A server's **first poll** never sounds (it is the baseline). An arrival and a departure within the same poll interval cancel out: no beep.
- The browser forbids any sound before a click or a key press on the page: after a reload, the ticked box shows "sound starts at the first click on the page". Ticking the box is already a click.
- **Delays**: at the top of the `carte.html` script (in the repository, `MAP_PAGE_TEMPLATE` of `src/gen_tpl.py`), `const POLL_MS = 10000;` (normal poll) and `const POLL_ALERT_MS = 5000;` (box ticked), in milliseconds. The delay is re-read at each round and as soon as the box changes. Each poll opens one short connection per presence server: raising these values lightens the server (load not measured).

The alert only concerns `carte.html` (and the standalone `--map-page`); the map opened with M keeps the page's sounds (§ 7.31).

### 9.18 Thumbnail enlarged on hover

Hovering a card that has a thumbnail, **with a mouse only** (not with a finger), shows the thumbnail large, 400 px at most, moved to stay inside the window. It is the same code in `carte.html` and in the map opened with M. The recommended thumbnails are 320 x 320 px (§ 9.11): the image is enlarged, not improved. A card without a thumbnail has nothing to enlarge.

### 9.19 "Show the sea" checkbox

In Settings, before "Animated sea", only if the page has a sea (not made with `--no-sea`). Unticked: the sea disappears from the scene, "Animated sea" and "Wave height" are greyed out. The choice is kept with the other settings (key `glb2html_opts_SALON`); "Default values" restores the page's own. Useful for a region without water made without `--no-sea` (the sea is on by default). The sea height is only used to place the water plane: hiding the sea changes no collision. A page made with `--no-sea` ignores an old remembered choice.

**Sea height (1.9.15).** A line "Sea height: N m" (slider from -50 to 250 m) follows "Wave height", with the checkbox. It is in metres in the region's own frame (OpenSim's water is at 20 m), applies live, is kept with the other settings (`seaM`, same key) and is greyed out when the sea is hidden; "Default values" restores the page's own. Why: the viewer recentres the loaded model (the mean of the mesh origins goes to y = 15) and both `--sea-y` and `seaY` are in that shifted frame; on a region where many objects are very high, the sea could end up above the terrain and hide the lower part of walls (seen on the BloodMoon Pack sandbox, 11/11/2026: terrain around -2.8 m, sea at 10 m). The slider shows the page's value converted into the region's frame. `--sea-y` and `seaY` keep their meaning. In tiles mode there is no recentring (shift 0): checked in Chromium (`tests/mer_auto.py`, 1.10.26). Since 1.10.26, the page's starting value is `seaM` when the config has one (§ 3.13).

**Blue stripes on the ground, seen from afar (1.15.298).** Fixed: the sea is now drawn at its real height. Before, it was pulled towards the camera for display, and from afar it covered a ground placed 1 to 3 m higher. So there is no height to search for any more: set the real one, that of the OAR (20 m by default in OpenSim, § 3.13). In global view, façades and roads no longer show stripes either: the nearest plane drawn by the camera follows the distance (2 m at most); in walk mode it stays at 10 cm. Measured on the Houses region and in `tests/mer_hauteur.py`.

### 9.20 Not tested (v52)

The real sound (the test replaces `AudioContext`), Edge, Windows, a real phone, a tab kept in the background for a long time (the browser may slow its timers: not measured), the server load at 5 s. The renaming of § 8.9 was confirmed by Klaatou on his Houses region (25/10/2026).

### 9.21 `--scan-sites --prune-missing`

`--prune-missing` removes from `regions.json` the local cards whose region is not found in the sites folder (external cards are kept). `--dry-run` shows the list without writing anything. Without this option, nothing is deleted: these cards are only reported.

### 9.22 Diagnosing the map nicknames: `diag_carte.py`

`tools/diag_carte.py` (built into `dist/`) says why the map shows no nicknames (§ 9.16). It queries the presence server the way the map does, **with the key and then without it**, and says what is missing. It changes nothing and needs the Python module `websockets` (`pip install websockets`).

| To | Command |
| --- | --- |
| Query the server | `python diag_carte.py ws://ADRESSE:8765 CLE` |
| Public server that only accepts some sites | `python diag_carte.py wss://ADRESSE CLE https://VOTRE-SITE` |

- **The arguments**: the address of the presence server (`ws://` or `wss://`, the same as in the regions' configuration), the nicknames key (the server's `--map-names-key`) and, if the server only accepts some sites (`--origins`, `--creators`), the address of **your site**, without a path.
- **Exit codes**: 0 server fine; 1 server unreachable; 2 old server (it gives the nicknames without a key); 3 no nickname with the key; 4 origin refused. An origin refusal is recognised by the HTTP 403 response or the 4003 close, never from the text of the error message (an unreachable server whose port number contains `403` is therefore no longer taken for a refusal).
- **Language and version**: `--lang` and `WEB3D_LANG` (§ 7.50), `--version`.
- **Tried**: automatic tests with a fake presence server (six cases, `tests/diag_carte.py`); by Klaatou, against a real presence server (08/11/2026).

### 9.23 Search, categories and occupied regions (`carte.html`, 1.15.276)

At the top of `carte.html` and of the standalone `--map-page` map (not in the map opened with M), a bar stays visible when scrolling down. On a narrow screen (700 px at most) or a very low one, it scrolls with the page.

- **Occupied regions**: after the total, "in 3 regions:" then one button per region, the busiest first, with its number of visitors. A click goes to the thumbnail and frames it for 2.5 seconds. Beyond five, "and 4 others" unfolds the rest. **Occupied** shows only these regions. The tooltip of the button (1.15.302) gives the time of the last arrival, whether the watch is ticked or not; "already occupied" if someone was there before the map was opened.
- **Search**: name, creator, categories and description, ignoring accents and capitals; all the words must be present.
- **Categories** and **A-Z** (1.15.301): these two buttons unfold the rows of categories and letters, folded at first to leave room for the regions; the browser remembers the choice. When the row is folded, the button gives the chosen category.
- **Categories**, unfolded: one button per category, with the number of regions; a second click cancels it. A region with two categories appears in both. "Shop (closed boxes)" (1.15.303, `Shop box` in the spreadsheet) means unopened OpenSim vendor boxes: their objects are inside and cannot be exported out of OpenSim; the tooltip of the button and the bubble of the region say so.
- **Letters**: a click sorts the regions alphabetically and goes to the letter; `#` groups the other signs.
- **All** clears the search and the filters, and returns to the order of `regions.json`.
- **Bubble**: under the enlarged thumbnail (§ 9.18), the name, the creator, the categories and the description, in French on a page in French, in English otherwise. With a finger, the **i** button of the thumbnail opens it.

The search and the letters only appear from 12 regions up, or if there are categories. While `regions.json` is being read, the page says "Loading…".

**The categories and the descriptions** come from `categories.json`, next to `regions.json` (format: `REFERENCE_JSON.md` § 11.17). It is optional: without it, the map has no categories. `categories_carte.py` (repository root) writes it from an Excel table: `python .\categories_carte.py "TABLEAU.xlsx" "P:\site" --dry-run` shows the result, the same line without `--dry-run` writes the file. Run it again after each change to the table, or when the folder of a region is renamed.

| Table column | Contents |
| --- | --- |
| `NOM` | name of the OAR or of the region's folder |
| `Creator` | creator, optional |
| `Labels_EN` | categories in English, separated by a vertical bar; a category unknown to the page keeps this name |
| `Note_source_FR`, `Note_source_EN` | descriptions |
| `Confidence`, `Ok ?` | one is enough: the description is only written if one of them contains `Sure`, `Ok`, `Oui`, `Yes` or `x` |

The tool never changes the table. It lists the rows without a region, the regions without a row and the descriptions it does not write because they contain a working note ("à vérifier", "doublon"...). **`categories.json` is public**, like `regions.json`: read the names and the descriptions again before copying it to a server.

Not tested: Windows, Edge, a real phone. Test: `tests/carte_categories.py`.

## 10. Presence server

The presence server (`presence_server.py`) shows the other visitors and carries the chat. This chapter covers starting it, moderation, the visit log and welcoming creators; setting up the public server is described in `PROCEDURES.md` § 11. Server files: `REFERENCE_JSON.md` § 11.10.

### 10.1 Presence server (v47)

The reply to a `rooms` request adds `visitors` (walkers and spectators, per room) to `rooms` (walkers) and `spectators` (total). With an older server, the map only shows the walkers: restart the `presence_server.py` from `dist\` after `python build.py`.

### 10.2 What it is for

The creator of a region (for example an artist showing his gallery) sees how many people visited it, when and for how long, even when he was not there. Visits are recorded by the presence server in a separate file; the creator reads them from his region's page, with a key. He only gets a summary, never the file.

### 10.3 Host side: the presence server

1. Run the server with `--visits visits.jsonl` (a relative path means the script's folder, like `--log`). `--visits-days N` sets how long visits are kept (365 days by default; `0` = keep everything). `--visits-names` also records the nickname (off by default): the walkers' and, since 1.10.13, that of visitors who stayed in global view, as their page sends it. The latter is **not reserved** (any browser can send one); if the visitor starts walking, his reserved nickname replaces it. A visit is only written when it ends (disconnection): visits already written never get a nickname. The loop of `lance_presence.sh` keeps its command line in memory: after adding the option, restart the `tmux` session (procedures § 11); a simple `Ctrl+C` of the server is not enough (the console says "nicknames: no" or "nicknames: yes" at start-up):
   `python ".\presence_server.py" --log presence.log --log-ip raw --log-days 0 --history-file chat.jsonl --history-days 0 --visits visits.jsonl`
2. In the server console, type `visits-key ROOM`. The room is the `room` value of the page's config (by default, the page name). The key is shown **only once**, for example `K7QF-29MD-XR4P`; only its fingerprint is kept, in `presence_visits_keys.json` (`--visits-keys` option). Running the command again gives a new key: the old one stops working. `visits-key ROOM off` removes the key; `visits-key` alone lists the rooms that have a key. `cle-visites` is accepted instead of `visits-key`. **Finding the key again** (1.14.32): the server only keeps its fingerprint and cannot give it back; the `--visits-keys-note` option (empty by default: nothing is written) also writes, at each `visits-key`, the date, the room and the key **in clear** into the file you give it (created readable by its owner only on Linux; removal with `off` is noted there). Choose its name and place yourself, keep it on the server machine, out of the repository and out of shared backups: whoever reads it can moderate, give the floor and launch the DJ in that room. **Case matters** in the room name, as everywhere in the server (`Houses` and `houses` are two rooms): if the typed name only exists with a different case, the console says so. The `rooms` command (alias `salons`) lists the known rooms, with their exact case: connected visitors (walkers among them), number of visits and date of the last one, key or not. A room never visited and without a key is not shown: its name is the `room` value of `NOM.config.json`, the page name by default.
3. Send the creator his page address followed by `#visits`, and the key: `https://ADRESSE/index.html?region=galerie#visits`.

### 10.4 Creator side: the "Visit log" window

He opens this link, from any device, with nothing to install. The region opens with the "Visit log" window. Without `#visits`, the "Visit log…" button of the Information window (I), next to "Copy diagnostics", opens the same window; it only exists on a page that has a presence server. He types the key (upper or lower case, dashes or spaces: it does not matter), then "Show" or Enter:

- "Per day" table: Date, Visits, Distinct visitors, Total duration, Median duration, With walk;
- "Visits of the last 30 days" table: Arrival, Duration, Walk (yes or no), and Nickname if the server has `--visits-names` (1000 visits at most);
- "Download (CSV)" button: both tables for a spreadsheet, durations in seconds, separator `;` in French and `,` in English.

The accepted key is kept by the browser, **per room**: the Voice window (speaker mode, DJ) and the Moderation window reuse it, and the other way round (1.14.32). Next time, the summary is shown at once. "Forget the key" erases it (do it on a shared computer). Esc or "Close (Esc)" closes the window; the region stays usable behind it.

Possible messages: key refused; too many attempts (5 refused keys per minute and per IP address, then a minute's wait); server started without `--visits`; server too old (before v48); server not answering; page without a presence server.

### 10.5 What is counted

- **A visit** is a connection to the presence server: an open page (spectator, when `spectate` is on, which is the default with a presence address) or a walk. Time spent walking is recorded separately ("With walk" column).
- **Reconnections**: a page reload, a network drop or a switch between walking and overview less than 2 minutes after the end counts as the same visit (same browser, same room).
- **Distinct visitors**: counted by the browser fingerprint. The same visitor on two devices counts twice; a browser that clears its data counts as a new visitor.
- **Not counted**: pages without a presence server, visitors whose connection fails (firewall, https page with a `ws://` address), pages built with `--no-spectate` as long as nobody walks. Reading the log itself counts as a visit (the page is open). The number of pages served is read in the web server's log (Apache).
- Days follow the clock of the server machine.
- A visit is written when it ends. Clean server stop (Ctrl+C): visits in progress are written. Sudden stop of the server or the machine: they are lost.

### 10.6 Personal data

The visit file **never contains an IP address**. The browser fingerprint is pseudonymous data, the nickname (with `--visits-names`) personal data (the log is not public, but it is data to protect): inform visitors and keep a reasonable duration (`--visits-days`). The `presence.log` log does not change. On a `ws://` address, the key travels in clear: for access from outside, page and presence over https and `wss://` (procedures § 11).

### 10.7 Files

Format of the visit file and of `presence_visits_keys.json`: `REFERENCE_JSON.md` § 11.10. Samples: `docs/samples/visits.sample.jsonl` and `docs/samples/presence_visits_keys.sample.json` (sample key `ABCD-EFGH-JKMN`, never to be used).

### 10.8 Not tested (v48)

Windows (Ctrl+C in the Windows console), Edge, a real phone, Tailscale Funnel, the PowerShell lines themselves.

### 10.9 What it is for

The host of a presence server welcomes the regions of other creators, hosted wherever they like. Without care, any page that knows the server address can connect to it and take someone else's room, and adding an origin (`--origins`) means restarting the server. With `--creators`, the server only accepts declared pages, each in its own rooms. Without `--creators`, nothing changes.

### 10.10 The creators file

Start: add `--creators presence_creators.json` to the server line (path relative to the script's folder). The file is written by hand, from `docs/samples/presence_creators.sample.json` (fields in `REFERENCE_JSON.md` § 11.10). It is re-read without restarting the server: a change applies to the next connections (checked at most every 2 s); connections already open stay (to cut one: `ejecter`).

- **Origin**: the beginning of the page address, without a path: `https://alice.example`, with the port if it is not the usual one (`http://localhost:8000`). A page opened from the disk and the viewer have the origin `null`.
- **Prefix**: creator `alice` only opens `alice.NAME` rooms (case of the prefix ignored); the `room` value of his config must therefore start with `alice.`. Only one entry may have `"prefix": ""`: the host, who keeps every room that belongs to no creator (his current rooms keep their names).
- **Limits**: `maxWalkers` (walkers at most over all his rooms; beyond it, "room full", also when switching to walking), `maxRooms` (rooms open at the same time). The general limits (`--max-per-room`, `--max-total`, `--max-per-ip`) still apply.
- **`"off": true`** suspends the creator.
- Missing file: every connection is refused. Unreadable file (for example while it is being written): the previous list is kept. Invalid entry: reported in the console and ignored.

### 10.11 What the visitor sees

The page shows "presence refused:" followed by the reason, and does not retry (reload the page once fixed): page not declared on this server, creator suspended, room that does not belong to the creator, too many open rooms. The viewer shows the same reason. The server closes the connection with code 4003, which "Copy diagnostics" shows.

### 10.12 Console and log

- `creators` (alias `createurs`) re-reads the file and lists each creator: prefix, active or suspended, open rooms, walkers, origins.
- Each refusal is logged as "refusal" in `presence.log` with its reason; an accepted connection is recognised by the prefix of its room.
- Visit log keys remain per room: `visits-key alice.galerie`.
- `version` shows the version of `presence_server.py` followed by its mark (fingerprint, § 13.2): the same as the one listed by `python build.py` for this file, useful to check a server is up to date after an `scp`.

### 10.13 Welcoming a creator

Procedures § 6, item 7. Note to give to the creator: `docs/en/CREATORS.md` (in French: `docs/fr/CREATEURS.md`).

### 10.14 Limits

- The origin is announced by the browser: it stops another web page from taking a room, not a program written on purpose that would announce a false origin. Against it remain `--max-per-ip`, `ejecter` and `bannir`.
- An https page can only reach a `wss://` server (procedures § 11).
- The world map counters (room request) follow the same origin rule.

### 10.15 Not tested (v51)

Windows, Edge, `wss://` behind Funnel, a creator's page on another domain.

### 10.16 Empty connections

A connection opened on the presence server port then closed without sending anything (browser preconnection, port test, robot) filled the console with a long "opening handshake failed" trace with versions 14 to 16 of `websockets`. Since v51, it gives a short "empty" line in the console and in `presence.log`, with the caller's address (masked according to `--log-ip`) and the number of empty connections, at most one line per minute and per address. It is harmless; other `websockets` errors are still shown in full.

`tests/v51_vides.py`: with the installed version, then with an old version given by the `WS_OLD` variable (tried here with 13.1, 14.2 and 15.0.1). Not tested: Windows, Edge.

### 10.17 Presence address "same name as the page"

A presence address can be written with a star instead of the name: `ws://*:8765`. The page replaces the star with the name it was opened with: opened through `http://localhost:8096`, it targets `ws://localhost:8765`; opened through the network address or the public name of the machine, it targets that same address. A page opened from the disk, and the viewer, target `127.0.0.1`. The rule "presence at the same place as the page" (procedures § 11) is thus kept automatically.

Why: each config or card carried a single address (network address, public IP address or public name), right for only one of the access paths. A page opened through the public name that targets a local network address is cut by Edge before the request is sent: the map stays without counters and the server logs an "empty" connection at each query (every 10 s for `carte.html`, every 8 s for the Map window). This blocking is deduced from Klaatou's observations; it is not reproduced here and was not tried under Edge.

The star works everywhere: `--presence-url`, `presenceUrl` of `NOM.config.json`, `presence` field of `regions.json`, presence field of the viewer. The server recalls this form at start-up. Limit: for a visitor coming from the Internet, the presence server port must be reachable under the same name as the page (box port forwarding, or Funnel, procedures § 11).

`tests/v51_etoile.py` (Chromium): page opened through `127.0.0.1` then `localhost`, Map window, `carte.html`, visit log, viewer opened from the disk, `ws://0.0.0.0` still corrected, error message with the resolved address. Not tested: Windows, Edge.

### 10.18 Presence server: ordinary HTTP requests

With `websockets` 14 to 16, an ordinary HTTP request on the server port (a browser opening its address, a robot, a test) wrote a full trace ("opening handshake failed", `InvalidUpgrade`, "invalid Connection header: keep-alive"), although the client does get "426 Upgrade Required". The log now writes an `http request` line instead: address, path, host, agent and reason, at most one per minute and per address. It says who came. Any control character (terminal escape, bell) is replaced with a space, in this line and in the whole log. An unreadable request (Windows Remote Desktop probe, encrypted connection on this port, arbitrary bytes) also gives a single "unreadable request" line with the recognised kind and the start of the request, at most one per minute, per address and per kind. Other errors are still shown in full. **Restart the presence server** from `dist\`. Recent versions of `websockets` (17.3 tried) do not write this trace: nothing to filter.

### 10.19 Names: the `oublier` command

A name is reserved by the first browser that takes it (`presence_identities.json` file); another browser that asks for it gets the name followed by `#XXXX`, always the same from one visit to the next (1.17.7). His page then opens a **window that stays until he answers**: the visitor takes another nickname, or keeps the suffix; in that case it does not come back for this nickname, unless he asks for it again himself at the top left. "Visitor" (and its translations) is reserved by nobody: whoever chose nothing is called "Visiteur#XXXX", with no window. To **release** a name without stopping the server or touching the file, type in the server console: `oublier <pseudo>` (case, accents and spaces do not matter: "Zoé Test" and "zoetest" are the same name). The owner loses the reservation; the first browser that asks for the name afterwards gets it. If the owner is connected, the console says so: his displayed name does not change before his next connection. The operation is written to the log ("name released", with the `#XXXX` code of the former owner). An owner who changes browser gets his name back with "Copy my personal link" (Settings) from the old browser. To **see** the reserved names before releasing one: `pseudos [filtre]` (the filter keeps the names that contain that piece of text) shows the name, the `#XXXX` code of its owner, its last visit, the date when it will be released if it stays unused (`--name-ttl-days`), and "(connected)" if its owner is online. Since 1.10.28 the registry is **bounded**: `--max-names N` (10,000 by default) reserved names at most; beyond that, a newcomer keeps his name followed by `#XXXX`, not reserved (a browser that already has a reserved name can still change it). A browser changes its name only once every 2 s: a faster message is ignored (before, a script could register names without end, each one rewriting `presence_identities.json`). Tests: `tests/presence_noms.py`, `tests/pseudo_pris.py`.

### 10.20 IPv6 addresses: limit and bans per `/64` prefix

A subscriber usually has several IPv6 addresses, which change: counting or banning the exact address could be dodged by changing the end of the address. **`--max-per-ip` and `bannir` now count IPv6 by `/64` prefix** (the first 64 bits, the subscriber's network); IPv4 is unchanged, and an IPv4 written as IPv6 (`::ffff:1.2.3.4`) counts as the IPv4. The console and the log still show the full address (according to `--log-ip`). A ban made before this change stays valid for the exact address it targeted; a new one covers the whole prefix. A network that shares one `/64` between several people counts as a single visitor: raise `--max-per-ip` if needed.

### 10.21 Chat history

- `presence_server.py --history N`: last messages replayed to newcomers, **200 by default** (20 before), 0 = none.
- `--history-file FICHIER` (disabled by default): each message is appended to the file, one JSON line per message: `{"n":number,"t":Unix seconds,"d":"dd/mm/yyyy hh:mm:ss","room":room,"name":nickname,"text":text}`. **Never the IP address.** The file is read back at startup: the history survives restarts (up to 20,000 messages per room in memory).
- `--history-days N` (default 30; **0 = keep everything**): at startup, older messages are neither read back nor kept (the file is rewritten without them).
- **Protocol**: the client sends `{t:'history', before:N, n:50}` (N = number of the oldest message displayed); the server answers `{t:'history', msgs:[…], more:true|false}` for its room (at most 100 messages, one request every 0.2 s). Each message (welcome, broadcast, history page) also carries `n` and `t`/`ts`; old clients ignore them. An old server does not answer: the "Older messages" button hides itself after 4 s.
- **Page**: the open chat panel **scrolls**. Visitor setting **"History messages kept in the chat"** (200 by default, from 20 to 2000, remembered). **"Older messages"** button (in batches of 50, inserted at the top; hidden if `more` is false or if the server does not answer). **Tab title**: "(3) RegionName" = unread messages when the page is hidden or the chat collapsed, reset to zero when the chat is opened (intended behaviour: opening the chat counts as reading all the messages, even without scrolling through them). **"N messages mention you"** with a "Go to the first" button (these messages keep the blinking of § 7.27 until my first action).
- **Personal data.** The messages (nickname, text, time) are personal data: inform your visitors, limit the duration with `--history-days`, protect the file. Likewise **`--log-days 0` keeps the logs without limit** (the nightly rotation continues but no file is deleted any more): only use it if you take responsibility for it.
- Command to launch the server (a single line; **restart the server** to benefit from the history): `python .\presence_server.py --log presence.log --log-ip raw --log-days 0`; add `--history-file chat.jsonl` to keep the history between two restarts.

### 10.22 IP addresses in the log: `--log-ip raw`

The existing `--log-ip` option accepts `hash` (default: 8-character fingerprint), `raw` (**address in clear**) or `none`. With `raw`, the address appears **from the connection**, in the console and in the log (`--log`): `connection | room=… | Name [id 3, key a1b2c3, ip ADRESSE]`. Checked by `tests/v33.py` (default: fingerprint; `raw`: address in clear, in the console and in the file).

**Reminder: an IP address is personal data.** Tell your visitors that the log records them (and for what purpose), limit the retention period with `--log-days` (30 days by default; the log rotates every night), and never publish the log.

### 10.23 Presence test

`tests/v45.py`: absent server, server that closes with a code and a reason, constructor refused by the browser, English, viewer.

### 10.24 Presence server: console and "http request" lines

- The sequences the terminal sends into the console (replies from `tmux`, arrows, wheel, text colour) are removed from the line before it runs: before, they made the first commands after `tmux attach` answer "unknown command". `version` command (§ 10.12). Test: `tests/console.py`.
- Behind a relay (`--proxy-header`, for example Tailscale Funnel), the "http request" lines now give the visitor's address and not the relay's. The "empty connection" and "unreadable request" lines keep the relay's address (`127.0.0.1`: **never ban it**). Visible with `websockets` 14 to 16 (17 no longer writes this trace). Test: `tests/http_proxy.py`.
- Since 1.10.28, with `--proxy-header`, the address kept (log, per-address limit, bans) is the **last** one of the header: the only one written by the trusted relay. nginx, Caddy and Cloudflare append the client's address to the end of a header the client may have sent itself; Tailscale overwrites it. Before, the first address was taken, and a client could choose it. Test: `tests/presence_noms.py`.

### 10.25 Radio titles: `--radios` (1.10.34 and 1.10.35)

The server can give the pages the **track title** of the radio zones (§ 5.19).

- **`--radios FILE`**: JSON list of the allowed stream addresses (example `docs/samples/presence_radios.sample.json`), reread when the file changes; missing or unreadable: no title. The server **never queries any other address** than those of the file: a page cannot make it read anything. **`--radios-every N`**: seconds between two readings of a listened stream (30 by default, 5 at least). Without `--radios`: "no radio titles" at start-up. **Check (1.13.51)**: `python tools\verif_radios.py presence_radios.json NOM.zones.json` lists the streams of a `NOM.zones.json` missing from the file and gives the lines to add; `--ajouter` writes them at the end (`.bak` copy); several zone files are accepted. It also lists, under `[EN TROP]` (1.13.53), the addresses of the file that no given zone uses (information: they may serve another region; nothing is removed). The address must be identical to the character, and `http://` or `https://`.
- **How**: the page sends `{"t": "radio", "url": …}` when entering a radio zone (empty `url` on leaving; one request per second at most; since 1.11.1 the page sends the request only if the stream is really being listened to, withdraws it otherwise, and spaces its requests at least 1.5 s apart); the server answers `{"t": "radio", "url": …, "title": …}` at once, then at every change; address not in the list: answer without `title`. The title is read **in the stream** (`Icy-MetaData: 1` header; the server skips `icy-metaint` bytes, reads the `StreamTitle='…';` block, then closes: ~16 KB per reading, 1 MB of `icy-metaint` at most): Icecast and SHOUTcast, no status address needed. One reading per stream every N seconds **while a visitor listens to it** (all rooms together), none otherwise.
- **Several streams** (1.11.13): every address of a zone's `radio` array (the second value of each pair) must be in the file; an address that is missing plays without a title ("not in --radios").
- **Log**: "radio" lines: "title asked for URL" or "address not in --radios, no title: URL" at each request; "title “…”" at each change; "no title: CAUSE": the stream sends no ICY metadata (with the `icy-metaint` value), stream cut before the block, block without `StreamTitle`, **empty title in the stream**, or the error with its message. An empty title is the case of a radio that does not put its titles in the stream (its website takes them elsewhere): Icecast sends the current title on connection, then only when it changes; such a radio will never give a title here. To know it in a few seconds from the server: `curl -s -H "Icy-MetaData: 1" --max-time 20 URL | strings | grep --line-buffered -o "StreamTitle='[^']*'"` (first line: the current title, if it is sent).
- **Tried**: `tests/radio_titre.py` (local fake Icecast server, real presence server); by Klaatou on the VM: a public Icecast stream that sends `icy-metaint` but an empty title. **Not tried**: a SHOUTcast v1 server (`ICY 200 OK` answer: `urllib` refuses it, the title stays empty, the stream still plays).

### 10.26 Silent walker: `--idle-walk` (1.10.37)

A walker's page left **in the background** (another tab, minimised window) no longer sends its position: the browser freezes the animation loop, which sends at least one position per second while the tab is visible, even without moving. The connection stays. Before 1.10.37, that visitor stayed counted and shown to the others, motionless and unresponsive, until disconnection.

- **`--idle-walk MIN`**: minutes without a position after which a walker goes **silent** (3 by default, estimate; `0` = never). Silent: the other pages see the walker leave, a newcomer does not receive him, he no longer counts (world map, `rooms` request, map nicknames) and his walking time in the visits log is suspended. He is **not disconnected**: he keeps his slot in `--max-per-room` and in a creator's maximum, and his radio keeps playing. At the next position (back on the tab), he reappears and is counted again. A motionless visitor whose tab is visible is never silent.
- **Log**: "walk" lines: "silent (no position for N min): removed from display and counts" then "back (position received)". Console: `liste` shows the role "silent". At start-up: "walker silent after N min without a position" or "silent walkers: never".
- **The author's choice**: `--idle-walk 0` on his VM (a radio listener in the background stays counted as present); see `PROCEDURES.md` § 11.
- **Tried**: `tests/promeneur_muet.py` (real server, positions cut). **Not tried**: a real background tab; Windows.

### 10.27 Private messages: `--no-dm` and the `dm` message (1.12.29 to 1.12.31)

The presence server passes **private messages** (DMs) from one walker to another in the same room. What the visitor sees (windows, Ignore, Save, the `/mp`, `/ignore` and `/unignore` commands) is described in § 7.25.

- **`--no-dm`**: refuses DMs. The `welcome` message then carries `dm: false` (true otherwise, absent on an older server); the page hides the feature.
- **Protocol**: the client sends `{t:'dm', to:id, text}` (`to` = the visitor's number). The recipient receives `{t:'dm', id, name, k, text, ts}`; the sender receives the same message with `self:true` (the recipient's id, name and key), which serves as its echo. A failure answers `{t:'dmerr', to, why}`, with `why` = `off` (`--no-dm`), `rate` (too fast), `gone` (visitor gone, spectator, or in another room) or `self` (to oneself).
- **Who**: **walkers only** (a spectator can neither send nor receive); same rate as the chat (`--chat-gap`, `--chat-burst`).
- **Key `k`**: a short fingerprint (12 characters) of the visitor's internal identifier, stable between two connections of the same browser, not reversible. Since 1.12.30 it is published with a visitor's public data (`welcome`, `join`): this is what lets "Ignore" hide a person even if he changes nickname. A visitor without a persistent identifier gets a key that changes at each connection.
- **Personal data**: the text of a DM is not broadcast, not kept in the history, not written to the log or the console (only the "sender -> recipient" event appears there).
- **Tried**: `tests/presence_mp.py` (real server) and `tests/presence_mp_page.py` (page, Chromium). **Not tried**: Windows, Edge, touch screen.

### 10.28 Voice: `--no-voice`, `--ice`, `rtc` and `speaker` messages (1.13.14 and 1.13.15)

Voice is **browser-to-browser WebRTC**: the audio does not go through the presence server, which only relays the connection messages. What the visitor sees is in § 7.67.

- **`--no-voice`**: turns voice off (`welcome` carries `voice: false`, the page hides the button). On by default.
- **`--ice stun:HOST:PORT`** (repeatable, 4 at most; `stuns:` accepted): STUN server addresses given to the browsers (`welcome.ice`) so that voice crosses the Internet between visitors behind a router, for example `--ice stun:stun.l.google.com:19302` (Google's public STUN, not tried here). Without `--ice`, voice only works between visitors on the same local network. **Voice may not get through** between some visitors (firewall, mobile network, strict routers): only a TURN (relay) server would fix that; it is **not handled for now** and may be the subject of a later evolution: it would need a separate server (coturn) on a machine with open UDP ports, which Tailscale Funnel (TCP 443, 8443, 10000) does not allow (a VPS does).
- **Protocol**: `{t:'rtc', to:id, d}` is relayed to visitor `to` of the same room, who receives `{t:'rtc', id, d}` (nothing for the sender); `d`: 3000 characters at most; 200 messages per 10 s per visitor; errors `{t:'rtcerr', to, why}` (`off`, `rate`, `gone`, `self`); walkers only; content never kept or logged.
- **Shared playlist** (1.14.13, 1.14.15): `{t:'sync', zone, list:'perm'|'live', op:'get'|'start'|'stop'|'pause'|'resume'|'restore', key?, len?, url?, over?, c?}`. `get` (no key): the permanent list is created on the first call (its `t0` is the server's time), the reply `{t:'sync', zone, list, t0, now, c?}` goes to the caller alone (`off:true` if the live list does not exist); `start`, `stop`, `pause`, `resume` need the **room key** and are broadcast to the whole room, spectators included. `len`: the live's length in seconds (without `len`, it stops after 12 h; mandatory with `url`); `url`: remote file (`http(s)://`, 600 characters at most, refused otherwise, live only); `v` (version) and `pause` (frozen position, in seconds) are added to the reply when they exist; `resume` shifts `t0` and the end by the pause length. `over:true` (with a live `start`, 1.14.19): an **insertion** that sets the running live aside (frozen in pause, kept in the entry); `restore` puts it back, **in pause**, at its position (or stops the list if nothing was underneath); if the insertion expires without `restore`, the live underneath comes back too. Errors `{t:'syncerr', zone, why}`: `key`, `rate`, `full` (64 lists per room), `url`, `len`, `none` (pause or resume of a missing live, `restore` without an insertion); at least 0.2 s between two messages from a visitor; key limit of 5 refusals per minute and per IP like the other keys. `welcome` carries `now` (server time) and `sync` (running lists). Lists are kept in memory (a restart clears them); the console notes the start and stop, never the key.
- **Speaker**: `{t:'speaker', key, to?}` (the room key; `to` gives the floor to someone else), `{t:'speaker', key, off:true}` or `{t:'speaker', off:true}` (by the speaker, no key). The room receives `{t:'speaker', id}` (0: nobody); `welcome` carries `speaker`. `speakererr` errors: `off`, `key`, `rate`, `gone`, `nospeaker`. The key is the visits journal one (`visits-key ROOM`), **no `--visits` option needed**; 5 refusals per minute per IP, shared with the visits journal; the key is never logged. The speaker drops on leaving or becoming a spectator; not when idle.
- **Audience mute** (1.13.19): `{t:'speaker', key, mute:true|false}` mutes or releases the audience microphones (a speaker or a DJ is required, otherwise `speakererr` `nospeaker`); the room receives `{t:'speaker', id, mute:true}` (no `mute`: microphones free) and `welcome` carries `mute`. The state is kept when the floor goes to another visitor and falls with the speaker. The server only stores and announces the state: the pages apply the mute (§ 7.67).
- **Console** (1.13.21): `orateurs` lists the rooms (speaker, audience microphones muted or free, number of visitors muted by a DJ); `orateur <n°|nom>` gives the floor to that visitor in his room (a spectator is refused); `orateur off <salon>` removes the speaker; `muet <salon> on|off` mutes or releases the audience microphones (a speaker or a DJ is required). The room name is the one `orateurs` shows (the case may differ if only one room has that name). English aliases: `speakers`, `speaker`, `mute`. These commands do not need the room key: access to the console is enough; the log records them as "orateur" lines.
- **IP addresses**: visitors linked to talk see each other's IP address, and the STUN server sees everyone's. Tell the visitors (§ 7.67); the page shows no warning.
- **Tried**: `tests/presence_voice.py` (server) and `tests/voix_page.py` (page, Chromium). **Not tried**: Windows, Edge, real STUN, touch screen.

### 10.29 Microphones muted during a live DJ: `--live`, `--live-every`, `live` message (1.13.21)

The server can mute the microphones of the visitors within range of the radio zone of a **live DJ** (§ 7.67). Without `--live` it never does: "no DJ mute" at startup ("pas de muet de DJ").

- **`--live FILE`**: JSON list of the "live" streams, each written as in the zone's `radio` array (§ 5.19), for example `["https://radio.example.org:8000/live"]`. An element can also be an object `{"url": …, "status": …}` when the status address is not `status-json.xsl` at the root of the stream's server. The file is read again when it changes; missing: "live streams file missing" and no mute; unreadable: the previous list is kept. The server **never queries any address** other than those in the file. **`--live-every N`**: seconds between two status readings (10 by default, 5 at least). Base radios are not listed: they mute nothing.
- **What Icecast needs**: a "live" mount point (for example `/live`) where the DJ connects, falling back (`fallback-mount`) to the base mount point: the stream is **live when a mount point with the same path has a connected source** in `status-json.xsl`, Icecast's public status. A `hidden` mount point does not appear there; AzuraCast and other radio managers are not read.
- **How**: the page sends `{t:'live', urls:[…]}`: the streams of the radio zone the visitor is in, within range, whether he listens or not (empty list when leaving; one request per second at most, the page spaces its own by at least 1.5 s; spectators are ignored; only the file's streams count). The server reads the status **while a visitor is in the zone of a live stream**, never otherwise, and sends `{t:'live', on:true|false}` to every visitor whose state changes (with `on:true` the message also carries `urls`, the live streams of his zone, 1.13.67; it is sent again if those streams change); someone arriving during the live receives it at once. Status unreadable once: the state is kept; twice in a row: the microphones are restored.
- **Log**: "direct" lines: "DJ en direct : micros coupés dans la zone", "fin du direct : micros rendus", "statut d'Icecast illisible (CAUSE)" (in the server's language).
- **Tried**: `tests/presence_live.py` (real presence server, fake Icecast, console) and `tests/live_page.py` (real page, Chromium with a simulated microphone). **Not tried**: a real Icecast (the shape of `status-json.xsl` comes from its documentation), Windows, Edge, AzuraCast.

### 10.30 Moderation from the page: `mod` message, `--no-mod`, per-room bans (1.13.24)

Creators kick and ban from the page (§ 7.68), without going through the host's console.

- **Setup**: no option to add to the server's launch line (moderation is on, `--no-mod` turns it off). In the console, `visits-key SALON` gives the room key (shown only once, it replaces the old one). The creator opens his page with `#mod` at the end of the address (`&mod` if the address already has a `#`), clicks "Moderation" and pastes the key, which his browser remembers.
- **Message**: `{t:'mod', key, act, …}` with the room key (the one for the visits log and speaker mode; § 10.3). `act` is `list` (answer `{t:'mod', ok, peers, bans}`: the other visitors in the room and the room's bans), `kick` or `ban` with `to` (the visitor's number; `ban` accepts `minutes`, 0 = permanent, 60 by default, 525,600 at most (one year), and `reason`), `unban` with `at` (the identifier of a line of `bans`). After an action, the answer is the updated list. Errors `{t:'moderr', why}`: `off`, `key`, `rate`, `gone`, `self`.
- **Limits**: the caller's room only, never another; spectators allowed; one request every 0.3 s at most; 5 refused keys per minute and per address (the same limit as the visits log and speaker mode); reason of 80 characters.
- **`--no-mod`**: refuses these messages (`moderr` `off`); the host's console stays available.
- **Per-room bans**: a ban placed from the page carries `room` in the `--bans` file and only applies to that room (visitor key and address). A ban without `room`, like all the old ones and those from the console, applies to the whole server: the existing file stays valid as it is. The `bans` console writes "[room X]" after the room bans; `debannir N` lifts those too.
- **Log**: "ban" and "kick" lines followed by "(from the page, by …)", "moderation" lines (key refused, too many attempts); the key is never written.
- **Tried**: `tests/presence_mod.py` and `tests/mod_page.py`. **Not tried**: Windows, Edge.

### 10.31 Object presence: `obj`, `objtake` / `objdrop` (1.15.30 to 1.15.32)

A moved object is seen by the other walkers, one holder at a time:

- **Position**: the page sends the position of its carried or driven object in `obj`, like `pos` for the avatar. The other pages move the object.
- **Take**: `{t:'objtake', ...}`. The server keeps one holder per object. If another walker already holds it, the server answers `{t:'objtakeerr', err:'already taken'}`: the page shows "already taken" and does not take the object.
- **Drop**: `{t:'objdrop', ...}` frees the hold. The other walkers see the object at the dropped position.
- **Objects placed by a save** (1.17.13): `impup` with `z: true`; `pose` (`own`: references I hold on to, `e`: places and settings, like `verset`), answer `posed`; `poseoff`: I remove mine; `impoff` (`refs`): these objects have left the region. The welcome carries `pose: true`, and `z: true` on the placed imports.
- **Kept state** (1.15.246 to 1.15.255): `objdel` (delete / restore), `objghost` (fields `ghost` and `solid`: ghost, solid by force or as in the file), `objdoor` (1.16.5: door made openable, creator only), `objveh` (1.16.49: object made drivable, creator only), `objdance` (1.16.77: object that makes people dance, creator only), `objlight` (1.16.88: adjusted lamp, 1.16.89: object made to give light; any visitor if objects can be changed, otherwise creator and DJ), `objkeep` (Keep box, creator only), `creator` (1.15.265: room key typed or removed after arriving); for imported GLBs, `impup` (upload in pieces), `impget` and `impdata` (request and reception by another page). The server sends them to the other pages and gives the state to newcomers in `welcome` (§ 7.74).
- **Doors** (1.15.272): `{t:'door', k, open, c}`: `k` names the door, `open` says whether it is open, `c` is the number of seconds before it closes (absent: it stays open). Allowed to any walker, even with `--no-edit-objects`; the open doors are given to newcomers in `welcome` and forgotten when the room empties (§ 5.28).
- **Old server** (before 1.15.30): it ignores `obj`. The object then moves locally only, the others do not see it. Update the server (PROCEDURES.md § 6, step 8).
- **Tried**: presence lots 1.15.30 to 1.15.32: movement visible by another walker, "already taken" message. **Not tried**: a saved displacement.

### 10.32 AI assistant of the home page: `assistant_server.py` (1.16.60 to 1.17.28)

A separate, optional program, not linked to the presence server. Step by step installation: `SIMPLE_PROCEDURES.md` § 28; settings: `REFERENCE_JSON.md` § 11.23; options: `REFERENCE_OPTIONS.md`.

- **What it does**: the page sends a question; it searches the useful paragraphs in the documentation, gives them to an AI with the visitor sheet, and returns the answer with at most three links to the documentation. One request to the AI per question, one more to translate a question that is neither in French nor in English. It answers in the language of the question.
- **Documentation**: read on GitHub at startup then once a day, with a copy on the disk; `--docs` reads a `docs` folder already there. A badly served question is often corrected by one line of the index: its "I want to…" sentences guide the search.
- **The AIs** are tried in the order of the file. Off, busy, without an answer or at the end of its quota, an AI hands over to the next; after a failure, it is not called again for 30 s.
- **Scripted objects**: with the page of `scripts_oar.py` (`scripts` key), it says in which regions the cars, the waterfalls or the doors are, with a link that opens the region in front of the object.
- **The world map** (1.16.87): it knows the regions of the site, their creators, their categories and their descriptions, and the number of visitors right now. You can ask "Which regions did Ada make?", "Do you have castles?", "A region with a marina?", "Where should I go to meet people?". Six cited regions at most have their link.
  - **Nothing to set**: it reads `regions.json` and `categories.json` (§ 9.23) on the first site of `origins` that has them, then every ten minutes; when the map has changed, it writes it in its window with the new numbers (1.17.39). The `map` key gives another address or a folder of the disk.
  - **The counts and the lists** are made by the program, not by the AI. A creator written in several ways is brought together when another name is in brackets in the table: `Ada Nord (Studio Nord)` brings together `Ada Nord`, `Ada-Nord` and `Studio Nord`. In the table, a typing mistake makes two creators.
  - **Questions understood** (1.16.91), in French and in English: a name misspelt by the visitor (`Ada Nort` for `Ada Nord`) or a single word of the name ("regions by Nord"); "regions online", which means present on the map, whereas "who is online?" asks for the visitors; what follows from the previous question ("they", "his castles", "who made it?"). It only remembers the last question.
  - **Visitors**: asked from the presence server at the time of the question, as `carte.html` does, and kept for 15 seconds; numbers only, never a nickname. Silent server: it says that the number is unknown.
  - **What is missing** in the table (creator, description) is said to be "not given".
- **General questions** (1.16.92): asked "what is the hypergrid?", if the documentation does not answer, the AI answers with what it knows, and the program adds that this does not come from the site and is to be checked. For Web_3d, the regions, the people, the keys, the commands and the addresses, its instructions forbid it: it says that it does not know.
- **Categories** (1.16.101): "SF" is understood, and the AI must match the visitor's words with the categories of the map.
- **Limits**: 300 characters per question, 10 questions per visitor and 300 in all per day, 4 at a time. A question left without an answer does not count.
- **Log** (`log` key): questions and answers, without IP address. It shows what is missing in the documentation.
- **Restart** (1.16.67): every 3 seconds it looks at its program, `assistant.json` and the documents of `--docs`. When their content changes, it restarts in the same window, without losing the answers in progress nor resetting the limits of the day. **r** then **Enter** asks for it by hand. If the new settings or the new program are bad, it says so and goes on with the old ones. The scripts page is read again without a restart.
- **Exchanges with the page**: `POST /ask` receives `question`, `lang` (`fr` or `en`) and, optional, `previous` (the question before); it returns `answer`, `sources` (`title`, `url`) and `service`. Refusals: 400 malformed request, 403 site not allowed, 413 too long, 429 limit of the day, 503 too many questions at a time or no AI. `GET /health` says whether it runs and its version.
- **Follow-up questions** (1.17.28): the home-page assistant remembers its latest answers, like Orbia. After "a region about Star Trek?", the question "give me the link" is about the region it has just named, and the link is shown under the answer; the address comes from the map, never from the AI. It keeps ten exchanges at most, for fifteen minutes, in memory only: nothing is written with the visitor's address, and a restart erases them. The page does not change.
- **On a Linux server**: service model `deploy/web3d-assistant.service` (**not tried**).
- **Tried**: `tests/assistant_server.py`, with fake AIs; by Klaatou on 28/12/2026: a local AI, Groq, OpenRouter, French, English, Italian, German, Cloudflare tunnel. The map (1.16.87): with a real `presence_server.py` and fake AIs. **Not tried**: the restart on Windows; the map read through Cloudflare.

### 10.33 Orbia, the AI guide in the regions: `orbia.py` (1.16.96 to 1.17.24)

Orbia is an AI that enters a region like a visitor, as a ball floating at head height in a golden ring (a blue ball on Klaatou's site), and answers questions in the chat. Step by step installation: `SIMPLE_PROCEDURES.md` § 34.

**What it does** (`orbia.py`, 1.16.98)

- **It comes** 15 to 25 seconds after a walking visitor arrives, comes down a few metres away from him, introduces itself in one sentence, in French and in English, then keeps quiet. A newcomer is greeted in turn, at most one sentence per region every three minutes, and once per day and per person. This sentence is not kept in the chat history. It can be in several regions at the same time.
- **Calling it**: write its name anywhere in a chat sentence ("Orbia, who created this region?"; "Orbi" works too), or write to it in private, without its name: it then answers in private. It places itself in front of the one who calls it, three metres away (1.17.8; before: slightly to his right). "Orbia, come here" makes it come.
- **At head height** (1.16.99): it goes up or down with the height of the avatar it addresses, standing or sitting.
- **A ball of one's own** (1.17.5): a file `avatars/orbia.glb`, next to `index.html`, gives the look of the ball, brought to 40 cm; the ring stays golden. On Klaatou's site it is blue: Orbia is no longer golden there. It turns slowly on itself. Without this file, or if it cannot be read: the original golden sphere.
- **It pulses** (1.16.99) from the question to the end of its answer: the sphere swells and lights up once per second. Everybody sees it, even for a private question, whose text stays private. If the visitor asks his system for fewer animations, it only lights up.
- **Making it quiet**: "Orbia, leave me alone". If there is nobody else, it leaves, and comes back when somebody else arrives or at the next visit. Otherwise it stays; saying its name is enough to call it back. The usual phrases are recognised without AI; the others ("I would like to be alone for a while"), in any language, are by the AI (1.16.100).
- **Answers**: in one message of 500 characters at most, two if the answer is long; the rest is in the documentation (1.16.100; before: three messages of 200). If the server is set shorter (`--max-chat`), it cuts accordingly.
- **The link of a region** (1.17.24): "give me the link", "how do I get there?": it answers with the address, to click in the chat. It knows which region is meant, even if it has just named it itself. The address comes from the map of the site (`regions.json`); the AI does not write it, so it cannot invent it. The log keeps it (`links`).
- **Its memory** (1.17.8) is the log of the assistant: no other file.
  - **The conversation**: the last ten exchanges at most with the same visitor, questions and answers, for fifteen minutes.
  - **The memories**: his older exchanges, with no date limit. The AI receives the last three, then those about the same subject, as long as there is room. This room is set for each AI (`memory`, `REFERENCE_JSON.md` § 11.23).
  - **Recognising somebody**: by the identifier of his browser (`k`); in the lines from before 1.17.8, which do not have it, by his nickname. Whoever chose no nickname ("Visiteur#XXXX") has a conversation, but no memories.
  - **In private**: these exchanges are kept too, and only come out in private.
  - **"Orbia, forget me"** (1.17.14): it no longer comes to this visitor nor greets him, at his next visits either, and no longer uses his earlier exchanges. He calls it by its name: it comes back, as before. If he is alone, it stays connected without showing itself, to be able to hear him. These visitors are in `orbia_away.json`, next to `assistant.json`.
  - **The log stays whole**: "forget me" erases nothing in it, it adds a line (`forget`). Orbia tells the visitor so.
  - **Without a log** (empty `log`): it remembers until the assistant stops.
- **What is not addressed to it** is none of its business: neither kept, nor sent to an AI.
- **Where its answers come from**: from `assistant_server.py` (§ 10.32), with the same documentation, the same map, the same AIs and the same limits. `orbia.py` has neither AI keys nor directives. The assistant also receives the region, its creator, its description, the number of walking visitors, who is talking and whether he is alone, the date and the version of the program (1.17.8) and, since 1.16.102, what its `config.json` allows visitors: placing an object (`noImport`, `noEdit`), moving the objects (`noEdit`), driving (`noDrive`), flying (`fly`). Assistant stopped: it does not come; if it stops during a visit, Orbia says so.
- **Other subjects** (1.17.17): it answers any general question (languages, history, science, daily life) with what its AI has learned, and the program adds "General answer, to be checked". About Web_3d, the regions and the people, it never answers from memory. The assistant of the home page stays with Web_3d and OpenSim.
- **Log**: the one of the assistant, with the nickname (`who`) and the region (`region`) added. Since 1.17.8, also the identifier of the browser (`k`) and the text of the private messages, marked `private`: protect this file, and tell the visitors.
- **Refusing Orbia in a region**: `"noGuide": true` in its `config.json` (`tools/config_regions.py`, `--no-guide`). It reads it before coming, and reads it again after ten minutes at least. Chat off (`"chat": false`) or unreadable file: it does not come.
- **Where it goes**: the regions of `guide.regions`, in `assistant.json` (`REFERENCE_JSON.md` § 11.23), which must be on the map of the site with their room. This setting is read again when it changes. When `orbia.py` or `assistant_server.py` changes, it finishes its answer, then restarts by itself in the same window and comes back (1.16.101); a damaged file is refused, and the old version goes on. **r** then **Enter** in its window restarts it on request; when it starts, it writes which file is running, and its version (1.17.8).
- **Only one `orbia.py`** per server: a second one takes the place of the first, which tries again ten minutes later.

**What the presence server knows about it** (1.16.96)

- **The key**: `presence_server.py --guide-key SECRET` (at least 8 characters). Only a program that presents it enters as a guide. Without this option, nobody can. `--guide-name` changes the name (Orbia by default).
- **Its name is protected**: a visitor who asks for it, even followed by "(AI)", gets a `Visiteur#...` name. The page writes "(AI)" after the name of the guide, everywhere.
- **It does not count**: neither in the number of visitors of the page, nor on the world map, nor in the visit log, nor in `--max-per-ip` and `--max-per-room`.
- **When it is there**: one guide per room, and only if there is somebody; when the region empties, the server makes it leave. It arrives without a message or a sound.
- **What it can do**: move, speak in the chat, write in private. The server ignores everything else: objects, doors, DJ, versions. It does not appear in the voice lists.
- **Where to find it**: "Visitors" window (click on the number of visitors), to join it or write to it.
- **An older page** shows it as an ordinary visitor.
- **Tried**: `tests/guide_ia.py`; `tests/orbia.py`, with the real presence server, the real assistant and a fake AI. **Not tried**: a real region, a real AI, Windows.

## 11. JSON file reference (v43)

The reference of the JSON files, field by field, is a separate document: `REFERENCE_JSON.md`. It covers `NOM.config.json`, `NOM.zones.json`, `default.json`, `regions.json`, `NOM.tiles.json`, `NOM.reglages.json`, `disposition.json`, the presence server files and the JSON files of a modular region. The samples, complete and valid, are in `docs/samples/`. **The numbering 11.1 to 11.12 is kept**: a "§ 11.x" reference written in this manual or elsewhere points to the section with the same number of `REFERENCE_JSON.md`.

## 12. Troubleshooting

| Symptom                                       | Likely cause                                                                                                       | Remedy                                                                                                                                        |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------- |
| Nothing happens when entering a portal        | not in walk mode                                                                                                   | press P (or F in the global view)                                                                                                             |
|                                               | trigger set to "on click"                                                                                          | click on the portal (v35: E no longer triggers it), or switch to "walking into it"                                                            |
|                                               | you were already in the circle when arriving                                                                       | leave the circle, then enter again                                                                                                            |
| "Arrival point … not found"                   | the portal contains the **Displayed name** instead of the **Identifier**                                           | copy the exact Identifier of the arrival (§ 5.1)                                                                                                |
| Arrival at the wrong place in another region  | the target arrival does not exist in the **other** page, or it is private and the page is public                   | create it in the other page, or uncheck Private                                                                                               |
| Black screen after an internal portal         | page generated before v22                                                                                          | generate the page again                                                                                                                       |
| "Portal without a valid destination"          | address badly written, or protocol not accepted                                                                    | `https://…` or a `.html` file name                                                                                                            |
| The zone works in the viewer, not in the page | page not republished                                                                                               | see § 6.16                                                                                                                                      |
| HA command "sent" but nothing moves           | wrong webhook, or automation disabled                                                                              | test the webhook directly from Home Assistant                                                                                                 |
| A deleted zone comes back after reloading     | the viewer restores the settings remembered for this file, or the old `.reglages.json` / `zones.json` was reloaded | delete it (**Delete**), wait 2 s (automatic saving), or **Forget this file's settings** (§ 5.16); also check `zones.json` / `<page>.zones.json` |
| The link takes a 30 m object                  | (before v23) the object is merged with a building in the OAR; the limit was 30 m                                   | v23: 10 m limit and explicit message; unlink the object in OpenSim (Unlink) or place a circle zone (§ 5.9)                                      |
| The landing circle "jumps"                    | (before v23) each single click moved the target                                                                    | v23: only the **double-click** moves it; the single click shows name and coordinates                                                          |
| The island is flipped north-south on the map  | the OAR was exported in the other orientation                                                                      | **Rotation of the region**: 180° (§ 9.1), then capture the thumbnail again, update the region in the map and export `regions.json` again       |

### 12.1 Converting an OAR

| Symptom                                   | Likely cause                                                            | Remedy                                                                       |
| ----------------------------------------- | ----------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Many grey textures                        | `--reencode`, or images not written by convoar                          | run again without `--reencode`; read `[GLB] N texture(s) missing`            |
| An animal invisible or in the wrong place | node not found, or hidden animal                                        | `--keep --markers`, then `--diag`; send `oar2glb.log` and `oar2glb.diag.log` |
| An animal with the wrong texture          | the order of the mesh faces does not follow that of convoar's materials | report the animal with its log                                               |
| Transparent prims you wanted to keep      | removed by default                                                      | `--keep-invisible`                                                           |
| "convoar not found"                       | different path                                                          | `--convoar "P:\...\convoar.exe"`                                             |

`python oar2glb.py --version` shows the version (`oar2glb v29 (22/10/2026)`) without running anything; the first line of the log (`oar2glb.log`, `oar2glb.diag.log`) repeats it: `[oar2glb] v29 (22/10/2026)`. Attaching this log to any report therefore gives the version used. The file is built in `dist/` by `python build.py`.

Test of the script: `python tests/oar2glb.py` (synthetic OAR and fake convoar, without network).

### 12.2 Cutting into tiles

| Symptom                                                             | Likely cause                                                                             | What to do                                                                                                   |
| ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| "compressed GLB"                                                    | the GLB uses Draco or meshopt                                                            | decompress the GLB first (outside this batch)                                                                |
| "glb-stats.py not found"                                            | the script is alone in its folder                                                        | copy `glb-stats.py` next to it                                                                               |
| "Tile … over budget"                                                | a single mesh (terrain, sea) exceeds the budget, or the minimum cell is reached          | normal at this stage: see the roadmap (split by triangles)                                                   |
| Many tiles for a small GLB                                          | `--budget` too small or strong duplication                                               | run `--analyse` again with other values                                                                      |
| "THREE.GLTFLoader: Couldn't load texture" on a tile made before v31 | 0-byte or truncated image in the GLB                                                     | split again with v31 (images replaced by grey)                                                               |
| "The recomputed split … does not match NOM.tiles.json"                | `--overview-only` run with other split options                                           | use exactly the options of the original split                                                                |
| "Pillow missing" in the report                                      | the overview uses the base colour of the materials (often white for a textured material) | `pip install pillow` then `--overview-only`                                                                  |
| Overview too heavy or objects missing                               | budget reached, `effectiveMinExtent` raised                                              | larger `--ov-budget` / `--ov-budget-triangles`, or higher `--ov-threshold`; read the "objects omitted" lines |
| Instance at 3,000 m reported                                        | a giant prim or a stray object                                                           | the tool keeps it; fix it in the model if it is a mistake                                                    |

Test: `python tests/glb2tiles.py` (synthetic GLBs, without browser or network); `python tests/v31.py` (invalid images, overview, leaving walk mode).

### 12.3 Tiled region in the page

| Symptom                                   | Likely cause                                                                                                                                    | What to do                                                                                                                        |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| "Loading error: … NOM.tiles.json: HTTP 404" | `NOM.tiles.json` is not next to the page, or the `tiles` field of the config is wrong                                                             | run `glb2html.py --tiles` again; check the folder                                                                                 |
| "tile address refused"                    | the `tiles` field contains `..`, `:`, `?`, `#` or starts with `/`                                                                               | a simple relative path (`NOM.tiles.json`)                                                                                           |
| Partial ground, holes                     | tiles outside the radius, or failed                                                                                                             | raise `tileRadius` (or `?radius=`), see the information line and the console                                                      |
| "Loading the ground…" that stays          | a failed tile in front of the avatar                                                                                                            | fix the file; the page retries by itself                                                                                          |
| Nothing or a hole in the distance         | no overview (region split before v31, or `--no-overview`)                                                                                       | `glb2tiles.py … --overview-only` with the original options, then run `glb2html.py --tiles` again (copies the file with the tiles) |
| "Overview unavailable"                    | `NOM.overview.glb` missing next to the page, or unreadable                                                                                        | copy it next to `NOM.tiles.json`; run `glb2html.py --tiles` again                                                                   |
| Heavy, slowed-down page                   | too many textures loaded                                                                                                                        | lower `tileMaxMB`, `tileMaxTriangles` or `tileRadius`                                                                             |
| Linked zones do not appear                | the object's tile is not loaded (they only exist while the tile is loaded), or the tiles date from before v32 (ignored, warning in the console) | get closer / `?radius=`; otherwise split again with `glb2tiles.py` v32 (§ 4.1), or use free zones with coordinates                 |
| The zones are shifted                     | they come from the viewer (recentred frame)                                                                                                     | write them in the frame of the original model                                                                                     |
| The zones placed by hand have shifted after a new conversion | the region is a single GLB: the page centres it on the average of its pieces, and their number has changed (or the region is now in tiles, which keep the original frame) | convert again with `oars2site.py --html-arg=--update`, which moves them (1.15.300); otherwise place the zones again, or correct `x`, `y`, `z` by the same gap for all of them; the sound zones written by the conversion follow by themselves |

Test: `python tests/tuiles.py` (synthetic region of 16 tiles, headless Chromium) and `python tests/v31.py` (overview in the shell, leaving walk mode).

## 13. Appendix: what each version brought

The detail, version by version, is in `HISTORY.md` (narrative) and `CHANGELOG.md` (full list, with the tests). The list below (a bold title per version or group of batches) only says where each addition is found today in this manual.

**Additions 1.17.2 to 1.17.28 (30/12/2026 to 01/01/2027)**

- Live spotlights for the DJ, palette to click, eight at a time, `maxSpots` key (1.17.23, 1.17.26, 1.17.27, § 5.20, § 5.25)
- Color, strength and sweep in the scenes and the control desk (1.17.26, § 5.20, § 7.77); control desk in a window (1.17.10, § 5.20)
- Placing from the DJ window; **See** a changed object (1.17.25, § 7.77, § 7.74)
- "Zones" mode in the page: create, move, set, images from the PC, sweeps, scenes, sea and holes in the water (1.17.11, 1.17.12, 1.17.18 to 1.17.21, § 7.77)
- Private region, password at the entrance (1.17.16, § 7.78)
- Orbia: memory, "forget me", all subjects, link of a region, its own ball (1.17.5 to 1.17.9, 1.17.14, 1.17.15, 1.17.17, 1.17.24, § 10.33)
- Assistant of the home page: follow-up questions and link of a region (1.17.28, § 10.32)
- Clickable addresses in the chat (1.17.24, § 7.25); nickname already taken: a window (1.17.7, § 10.19)
- Placing a backup in the region, **Bring everything in front of me** (1.17.12, 1.17.13, § 7.76)
- Overview rebuilt without converting again, with images (1.17.2, 1.17.3, § 4.1.6); PBR objects exported with their material (1.17.4, § 7.73)

**Additions 1.16.68 to 1.16.103 (28/12/2026 to 30/12/2026)**

- Orbia, the AI guide in the regions: `orbia.py` (1.16.96 to 1.16.102, § 10.33)
- Messages of 500 characters, whole bubbles (1.16.100, § 7.25)
- Marker on the ground of the sounds hidden while the **Sounds** box is unticked (1.16.101, § 5.20, § 7.45)
- Personal backup, **Versions** window, on one's disk then shared (1.16.90, 1.16.94, § 7.76)
- Adjusting a lamp, making an object give light (1.16.88, 1.16.89, § 5.26); an active DJ blocks the changes of the visitors (1.16.89, § 7.74)
- AI assistant: world map, misspelt names, general questions (1.16.87, 1.16.91, 1.16.92, § 10.32)
- Offered avatars, dances and orb in the standalone page (1.16.85, § 6.19)
- Personal avatar, offered avatars, height, gaits, dance, walk through walls, **Menu** button (1.16.69 to 1.16.84, § 7.69)
- Alt + click: the camera turns around a point (1.16.81, § 7.9)

**Additions 1.16.60 to 1.16.67 (28/12/2026)**

- AI assistant of the home page, restart in the same window (§ 10.32)

**Additions 1.16.30 to 1.16.59 (26/12/2026 to 28/12/2026)**

- Vehicles of the OAR, submarines, engine sounds, objects made drivable (1.16.30 to 1.16.35, 1.16.49 to 1.16.53, 1.16.56, 1.16.58, § 5.30)
- Fires, smokes and fountains lit and put out by a click, "all the fires" button (1.16.41, 1.16.42, 1.16.44, 1.16.45, 1.16.57, § 5.32)
- Objects whose picture is changed by a script (1.16.36, 1.16.37, § 5.31)
- **Display** panel: markers through the walls, clean screen, Go closer (1.16.39, 1.16.44, 1.16.47, § 7.45)
- Lamp switches, OpenSim lights at 20% by default (1.16.40, 1.16.42, § 5.26)
- Sitting on every object, adjusting one's place, lying down (1.16.46, 1.16.48, § 7.70)
- Car doors, doors adjusted to the degree, kept in the exports (1.16.54 to 1.16.56, § 7.72)
- Compression of the imported GLBs, limit counted after compression (1.16.43, § 7.73)

**Additions 1.15.302 to 1.16.29 (24/12/2026 to 26/12/2026)**

- Sitting, seats of the OARs (1.16.10, § 7.70)
- **Make openable**, sound and hinge of the doors, doors written in the GLB (1.16.5 to 1.16.8, 1.16.20, § 5.28, § 7.72)
- Lamps on a click (1.16.16, § 5.26); teleport panels of the OARs (1.16.25 to 1.16.28, § 5.29)
- Overview of the regions in tiles: trees, ground, flowers (1.16.4, 1.16.22, 1.16.23, § 4.1.6); **Detailed scenery** (1.16.21, § 7.45)
- Objects high up and around the region kept, `--missing-objects` (1.16.15, § 3.2)
- Transparencies: walls, foliage, windows (1.16.1, § 6.13)
- World map: last arrival, "Shop (closed boxes)" (1.15.302, 1.15.303, § 9.23)

**Additions 1.15.293 to 1.15.301 (23/12/2026 and 24/12/2026)**

- World map: smaller header, categories and letters folded, nothing written on an empty region (1.15.301, § 9.4, § 9.23)
- New conversion: `oars2site.py` moves the zones placed by hand (1.15.300, § 12)
- No more blue stripes on the ground seen from afar; clean façades and roads in global view (1.15.298, "Sea height" in Settings)
- Closing cross on all the reading windows, on a computer too (1.15.297, § 7.40)
- Tab icon of the pages: the globe alone, embedded (1.15.293, § 6.9)
- The OAR's lights: up to 200 together depending on the graphics card, **Range** slider, `oarRange` key (1.15.294, § 5.26)
- **Go back** (Backspace) and **Places** window, one history for several sites (1.15.295, § 7.75)

**Additions 1.15.288 to 1.15.292 (23/12/2026)**

- **Element** takes a single part, in tiles too, main part included; the bubble says what will be taken (1.15.288, § 7.72)
- Several parts at once: Shift + click, **Add a part**, **Expand**, outline (1.15.289, § 7.72)
- Export of a part or a group, main part changed alone (1.15.288, 1.15.289, § 7.73)
- Help of the page (**H**) about **Element**; German, Spanish and Italian reviewed, no text of the page left in English (1.15.291, § 7.70)
- `oar2glb.py`: no more doubled terrain when the messages are not in French (1.15.292)

**Additions 1.15.277 to 1.15.286 (23/12/2026)**

- Descriptions of the map not validated yet are named by `categories_carte.py` (1.15.277, § 9.23)
- Walls, floors and roofs stop the OAR's lights (1.15.278, 1.15.279, § 5.26)
- Importing a GLB allowed to everyone by default, `noImport` key; an exported object keeps wind, rotation, texture frames and texts (1.15.280, § 7.72, § 7.73)
- Tiles compressed by default when converting, `--compress-site` (1.15.281, 1.15.282, § 4.2)
- Exports compressed or not, according to a box in Settings: object, tile, region (1.15.283, 1.15.284, § 7.73)
- Compression of the regions in a single GLB, copyright kept (1.15.285, § 4.2)
- Settings window in sections, "?" tips, adjustable size, status line box, "Everything as on first launch" (1.15.286, § 7.48, § 7.44)

**Additions 1.15.259 to 1.15.276 (22/12/2026)**

- Room key typed after arriving: the server is told, the changes are kept (1.15.265, § 10.31)
- **Modified** list: Keep all, Keep none, window that can be moved and resized (1.15.266, § 7.74)
- A luminous face keeps its texture; globes and bulbs lit; ten OpenSim lights by default, slider in Settings (1.15.267, 1.15.268, § 5.26)
- Programmed movements of OARs, the solid follows the movement (1.15.269, 1.15.270, § 3.4)
- Night lamps of OARs (1.15.271, § 5.26)
- Doors and drawers of OARs (1.15.272, § 5.28); `oars2site.py --doors-only` (1.15.273, `CONVERT_OARS.md` § 11)
- Standalone page with the doors, lights and particles of the OAR (1.15.275, § 6.18)
- World map: search, categories, occupied regions, descriptions, `categories_carte.py` (1.15.276, § 9.23)

**Additions 1.15.191 to 1.15.256 (15/12/2026 to 18/12/2026)**

- `oar2glb.py`: sculpt plants snapped to their texture, `--no-plant-snap` (1.15.193, 1.15.198, § 3.4)
- Deleted objects: the click goes through them, "Deleted (n)" list with Go closer (1.15.195, 1.15.196, § 7.72)
- `oars2site.py --tiles-arg` (1.15.197, `CONVERT_OARS.md` § 4); `--no-export` / `--allow-export` (1.15.200, § 7.73)
- `renommer_region.py` (1.15.201, 1.15.212, 1.15.219, `CONVERT_OARS.md` § 10)
- "Place" window: Bigger / Smaller, movable window, "Back to origin" (1.15.206, 1.15.208, 1.15.211, § 7.70)
- Creator recognised by the room key (1.15.209, 1.15.210, § 7.72); `Creator` is worth the room key, `--no-trust-creator` (1.15.242, § 7.72)
- Graphical launcher: five more tools, `ou_est`, `verif_radios` and `config_regions` in French and English (1.15.213 to 1.15.217, § 3.9)
- `oar2glb.py`: frame animations, one fixed frame or `--anim-play` (1.15.221 to 1.15.228, § 3.4); ambient sounds (1.15.231, § 3.4); sculpts rebuilt like the viewer (1.15.236, 1.15.237, § 3.4); spinning objects, particles, phantom parts, continuous textures, flexible prims, floating texts (1.15.238, 1.15.240, 1.15.241, 1.15.259, 1.15.261, 1.15.263, § 3.4); updating regions already converted (`CONVERT_OARS.md` § 11)
- Music zones: `shuffle`, `gap`, `when`, `ambient` ambient sounds (1.15.229, 1.15.234, § 5.20)
- Real region names in the world map, `noms_regions.py` (1.15.230, `CONVERT_OARS.md` § 3)
- Radio / music / video choice per region, reflections and light rendering for the whole site (1.15.232, 1.15.233, § 7.65, § 7.66)
- Flickering flame lights, `oarMaxLights` (1.15.235, 1.15.245, § 5.26)
- Settings: OpenSim animations and "Particles" box; particles in the page (1.15.239, 1.15.243, 1.15.244, § 7.45, § 3.4)
- Objects shared between visitors, `--no-edit-objects`, `--no-drive-objects`, import limits (1.15.246, 1.15.247, § 7.74)
- Deleted objects in the touch menu and kept on reload (1.15.249, 1.15.250, § 7.72); collisions of objects dropped or imported for the others, original name of imports, newcomers (1.15.251 to 1.15.253, § 7.74); **Keep** box, **Modified (n)** button, shared ghosts (1.15.255, § 7.74); **Export modified tiles (n)** (1.15.254, 1.15.256, § 7.73)

**Additions 1.15.116 to 1.15.190 (11/12/2026 to 15/12/2026)**

- `oar2glb.py`: convoar's empty meshes and object parts at an absurd position are removed (§ 3.4)
- Export (click bubble): the object alone, orientation, scale and centre kept, PNG textures, normals of length 1 (§ 7.73)
- Precise movement of a taken object: **Ctrl**, steps of 1 cm and 1 degree; **Element** to aim at a part of the object (§ 7.70, § 7.72)
- Delete / Restore, Make ghost / Make solid, even an object that is walk-through from the start (1.15.262, § 7.72)
- Make a door without a script openable: hinged or sliding, double doors, shared and exported (1.16.5, § 7.72)
- Creator: `"Creator": true` in `NOM.config.json` (red dot) or room key remembered; `"noExport": true` (§ 7.72, § 7.73)
- Import GLB: a single, solid object that you place with the move pad (§ 7.72)
- Move pad: arrows, up / down, size, turn, pitch, roll, Flip, Rotate, Precise, Free camera; the wheel no longer turns the object, **Alt** + drag turns around it (§ 7.70)
- Export tile and Export region: the corrected original file (deleted nodes removed, moved, imported, ghosts), at the size of the original; "Export in progress..." during the export (§ 7.73)
- Ghost or solid state kept in the exports (`extras.ghost`, `extras.solid`) and read back when opening (§ 7.73)
- The **Export region** button appears only after a change by the creator (§ 7.73)

**Additions 1.15.111 to 1.15.115 (11/12/2026)**

- Click on an object: name, size, Pick up, Drive, Go closer, Put down, Get off (§ 7.70)
- Take, drop and drive an object in a tiled region (§ 7.70)
- Carried object stable in third person (§ 7.70)

**Additions 1.15.108 to 1.15.110 (10/12/2026)**

- Stop ignoring a visitor: click on him, Restore button of the "Visitors" window (§ 7.25, § 7.71)
- `/mp`, `/ignore`, `/unignore` commands in the help (H); their answer is also written in the chat; top message shown 6 s (§ 7.25)
- Chat opened while offline: "Chat unavailable: offline" line repaired (§ 7.25)

**Additions 1.15.104 to 1.15.107 (10/12/2026)**

- Starting strength of the OAR's lights: `--oar-light`, `oarLight` key (§ 5.26)
- Tiled region: the objects glow too (glow of the lights, fullbright objects) (§ 5.26)
- Overview of the tiles: a glowing dot for each OAR light and each fullbright object (§ 5.26)

**Additions 1.15.85 to 1.15.101 (10/12/2026)**

- The OAR's lights in the page (`NOM.lights.json`): the four nearest, glow of the prim, shared switch `@os` (§ 5.26)
- "OpenSim lights" slider in Settings (§ 5.26)
- Fullbright objects without a light drawn unlit, `bright` key (§ 5.26)
- "Lights" box of the Quality box, formerly "Spotlights" (§ 5.25, § 7.45)
- Night: Settings box, `--night`, night imposed by the creator or the DJ (§ 5.27)
- `oar2glb.py --lights-only` (§ 3.4)

**Additions 1.15.92 to 1.15.95 (10/12/2026)**

- "Visitors" window (click the number of visitors): list with direction and distance, Locate (column seen from afar and through walls), Join, Message (§ 7.71)
- Arrival on an occupied spot: in front of the occupant, face to face (§ 7.20)

**Additions 1.15.16 to 1.15.32 (07/12/2026)**

- Take / drive an object: **U** to carry, **J** to drive, wheel, arrows, **Y** in 90-degree steps (§ 7.70)
- Object flight: **Page Up** / **Page Down**, pitch in the direction of travel, up to 30 degrees, 5 m/s (§ 7.70)
- Help **H**: **U**, **J**, **Y** lines, French and English (§ 7.70)
- Avatar without server: colour and shape choice in Settings as soon as walk mode is on, even without `presenceUrl` (§ 7.29)
- Object presence: `obj`, `objtake` / `objdrop`, one holder, "already taken" (§ 10.31)

**New in v33 (22/10/2026)**

- Starting at an arrival (`#spawn=`, `#pos=`) in a tiled region (§ 8.6)
- Default arrival and back to the arrival point (§ 7.21)
- Zone markers in the exported page (§ 7.14)
- Flight, three views, "Go to" (§ 7.7)
- Chat (§ 7.25)
- Avatar colour (client and server) (§ 7.29)
- IP addresses in the log: `--log-ip raw` (§ 10.22)
- Save the zones directly in the region folder (viewer) (§ 5.15)
- `glb2html.py --tiles --zones` with the file already in place (§ 8.7)
- Update a region already published (§ 6.14)

**New in v34 (22/10/2026)**

- Selectable help panel and status block (§ 7.38)
- Hover and click area of the markers (§ 7.15)
- Flight (§ 7.8)
- Free mouse after Esc (§ 7.10)
- Live colour (§ 7.30)
- `glb2html.py --update`: update a region without typing anything again (§ 6.15)
- Nickname, personal link, launch page (§ 7.28)

**New in v35 (22/10/2026)**

- Help in groups, collapsible panels (§ 7.39)
- Firestorm keys / keys of this page (§ 7.2)
- Flight and jump (§ 7.5)
- Third person (§ 7.6)
- Zone tooltip and click: `--zone-info-dist` (§ 7.16)
- Copy to the clipboard (§ 7.23)
- `--update` and the world map (§ 9.3)
- Create the world map (§ 9.2)
- Free camera and wheel (§ 7.9)

**New in v36 (23/10/2026)**

- Keys: F and P, E, flight (§ 7.3)
- Keyboard layout: AZERTY or QWERTY (§ 7.4)
- Help and information: three steps (§ 7.40)
- Portal markers (cones): `--zone-cone`, T key (§ 7.17)
- Occupied arrival (§ 7.19)
- Sounds (§ 7.31)
- Copy my position, "Go to" (§ 7.22)
- Page language (§ 7.49)
- Add a language (without touching the code) (§ 7.51)
- Viewer language (§ 5.17)
- Language of the Python tools: `--lang`, `WEB3D_LANG` (§ 7.50)

**New in v37 (23/10/2026)**

- Running indicator, compass, resizable windows, O key (§ 7.12)
- Portal marker (cone): constant size, distance (§ 7.18)
- Occupied arrival, improved (§ 7.20)
- Mentioned nickname: continuous blinking (§ 7.27)
- Link parameters after `#` (§ 7.52)
- Chat history (§ 10.21)
- Default region (`default.json`) (§ 6.7)
- lib folder: `--lib-url` (§ 6.5)
- Regions in subfolders (§ 6.6)

**New in v39 (23/10/2026)**

- "Copy diagnostics" button (§ 7.53)

**New in v40 (24/10/2026)**

- "Arrivals" window (L key) (§ 7.24)
- "Recenter the view" button (§ 7.11)
- "Full manual" link and diagnostics tooltip (§ 7.41)

**New in v41 (24/10/2026)**

- Window tooltips (§ 7.42)
- Movable windows (§ 7.43)
- Remembered layout and layout file (§ 7.44)

**New in v42 (24/10/2026)**

- Light rendering (§ 7.45)
- Fine settings (§ 7.46)
- Automatic offer (§ 7.47)
- `--light` option (§ 6.12)
- Settings window: sections, tips, place and size (§ 7.48)
- Diagnostics (§ 7.54)

**New in v45 (24/10/2026)**

- The page says why presence was cut (§ 7.57)
- Diagnostics (§ 7.55)
- Presence test (§ 10.23)
- One line for the `lib` folder (§ 6.3)
- `--update` keeps the line (§ 6.4)
- `dist\index.html` (§ 6.8)
- Browsers (§ 7.59)

**New in v46 (25/10/2026)**

- Status line (§ 7.32)
- On-screen arrows (§ 7.33)
- Hiding or showing the arrows (§ 7.34)
- Touch screen (phone, tablet) (§ 7.35)
- Tooltips (§ 7.36)
- Chat counter (§ 7.26)
- Diagnostics (§ 7.56)
- One shell for a whole site (§ 6.2)
- Not tested (§ 7.37)

**New in v47 (25/10/2026)**

- The map tile (§ 9.4)
- Optional address (§ 9.5)
- `regions.json` with a header (§ 9.6)
- Two ways to make the map (§ 9.7)
- Presence server (§ 10.1)
- Not tested (§ 9.8)

**New in v48 (25/10/2026): visit log**

- What it is for (§ 10.2)
- Host side: the presence server (§ 10.3)
- Creator side: the "Visit log" window (§ 10.4)
- What is counted (§ 10.5)
- Personal data (§ 10.6)
- Files (§ 10.7)
- Not tested (§ 10.8)

**New in v49 (25/10/2026): updating `regions.json` from the sites folder**

- The command (§ 9.9)
- What the scan does (§ 9.10)
- Thumbnails (§ 9.11)
- Not tested (§ 9.12)

**What is new in v50 (25/10/2026): the world map in the viewer**

- Importing and exporting `regions.json` (§ 9.13)
- Adding or updating this region (§ 9.14)
- Not tested (§ 9.15)

**What's new in v51 (25/10/2026): creators on the presence server**

- What it is for (§ 10.9)
- The creators file (§ 10.10)
- What the visitor sees (§ 10.11)
- Console and log (§ 10.12)
- Welcoming a creator (§ 10.13)
- Limits (§ 10.14)
- Not tested (§ 10.15)
- Empty connections (§ 10.16)
- Presence address "same name as the page" (§ 10.17)

**What's new in v52 (25/10/2026)**

- `carte.html`: count, total, two lines (§ 9.16)
- Arrival alert (sound and marker) (§ 9.17)
- Thumbnail enlarged on hover (§ 9.18)
- "Show the sea" checkbox (§ 9.19)
- Presence server: ordinary HTTP requests (§ 10.18)
- Renamed tiled region (§ 8.9)
- Not tested (§ 9.20)

**Additions in 1.0.0 (after v52)**

- Page icon (`favicon.ico`) (§ 6.9)
- Names: the `oublier` command (§ 10.19)
- IPv6 addresses: limit and bans per `/64` prefix (§ 10.20)
- Presence connection attempts (§ 7.58)
- Version numbering (§ 13.1)

**Additions in 1.1.0 (after 1.0.0)**

- `image` zone: a picture on a wall (§ 5.11)
- Editor: region folder and image preview (§ 5.12)
- Solid materials: `--solid-materials` (§ 6.13)
- Pointer: the building's name (§ 7.61)
- When WebGL is unavailable (§ 7.60)
- Versions: one number per file, mark, `version` command (§ 13.2)
- Presence server: console and "http request" lines (§ 10.24)
- Documents added or revised since 1.0.0 (§ 13.3)
- Tried and not tried (§ 5.18)

**Additions of 1.4 (batches 1.4.2 to 1.4.7)**

- The tiles line (§ 8.8)
- "About this region" (§ 6.10)
- Compressing the tiles and the regions: `glb2tiles.py --compress`, `--compress-site` (§ 4.2)
- Displayed title: the `title` key (§ 6.11)
- `--scan-sites --prune-missing` (§ 9.21)
- Tried and not tried (§ 6.17)

**Additions of 1.4 (batches 1.4.8 to 1.4.13)**

- "About the region": clickable links and "Visitors' help" button (§ 6.10)
- manual redone by theme in 13 chapters (§ 1.3)
- each Python tool embeds only its own texts (§ 7.50)
- package maps: `carte.html`, `regions.json`, `vignette.jpg` (`GUIDE.md`)

**Additions of 1.5 (1.5.0 to 1.5.4)**

- Version shown by the packages: that of the release (§ 13.2)
- `url` and `image` zones: `hop://` links (chapter 5)
- pictures and captions readable from both sides (§ 5.11)

**Additions of 1.6.0**

- The packages' `zhop` "Lien vers OpenSim" panel (§ 5.11)

**Additions of 1.7.0 (batches 1.6.1 to 1.6.19)**

- `extraire_batiments.py` (§ 3.7) and `iar2oar.py` (§ 3.8)
- JSON file reference as a separate document (`REFERENCE_JSON.md`) and `INDEX.md`
- updating a package that is already published (`SIMPLE_PROCEDURES.md` § 10)
- "Made with Web_3d" icon (§ 7.62)
- logo as tab icon (§ 6.9)
- animated GIFs (§ 5.11)
- "Animated GIFs" and "Version: page …" lines of the diagnostics (§ 7.53)

**Additions of 1.8.0 (batches 1.7.1 to 1.7.22)**

- `diag_carte.py`: diagnosing the map nicknames (§ 9.22)
- real-life tries of `extraire_batiments.py` and `iar2oar.py` (§ 3.7, § 3.8)
- animated GIFs checked on Windows and in Firefox (§ 5.11)
- README SVG diagrams (`DEVELOPMENT.md` § 6)
- graphical launcher `web3d_gui.py` with Windows shortcuts (§ 3.9)
- link to the Discord server

**Additions of 1.9.0 (batches 1.8.1 to 1.8.18)**

- "Walk (P)" button that blinks (§ 7.63)
- Discord link in the help window (§ 7.64)
- no more black background when opening a tiled region by a link (§ 8.6)
- convoar supplied in `dist/convoar/` (§ 3)
- `build.py` regenerates `docs/REFERENCE_OPTIONS.md`
- `deploy/` folder
- basic-use examples list in the graphical launcher (§ 3.9)

**Additions of 1.10.0 (batches 1.9.1 to 1.9.23)**

- OpenSim 0.9.3 PBR materials applied by `oar2glb.py`: `--no-pbr`, `--pbr-size` (§ 3.10)
- conversion on Linux with Mono (§ 3.11)
- "Sea height" slider in Settings (§ 9.19)
- the graphical launcher opens `oar2glb` without a console
- `tests/tout.py` (the whole suite in one command, `DEVELOPMENT.md`)
- `CHANGELOG.fr.md` and `CHANGELOG.md` (English)

**Additions of 1.11.0, part 1 (batches 1.10.1 to 1.10.17)**

- Python 3.14: `glb2html.py` opens again, Python 3.10 to 3.14 (§ 3.9)
- launcher: window icon, `glb-stats`, "Function" line (§ 3.9)
- no more "Enter" pause after `--help` (§ 3)
- tool output redirected to a Windows file (cp1252): the character that cannot be written becomes `?`
- map: collapsed "Names key" block (§ 9.16)
- metal reflections (§ 7.65)
- diagnostic in a window (§ 7.53)
- visit log: nicknames of visitors who stayed in global view (§ 10.3)
- `--no-credit` option (§ 7.62)
- the sea is no longer counted as a metal (§ 7.65)
- web link zones triggered by walking into them and a `cone` key per zone (§ 5.7.1, § 5.8, § 7.17)
- Sandbox_BMoG demo (PBR, hop zone to BloodMoon)

**Additions of 1.11.0, part 2 (batches 1.10.18 to 1.10.29)**

- Reduction of the ordinary textures `--tex-size` and `--tex-quality`, table of their sizes, `--tex-only` (§ 3.12)
- the OAR's water level and the automatic sea `seaM`, `--sea-m`, `--water-from` (§ 3.13, § 9.19)
- new tool `oars2site.py` (document CONVERT_OARS.md), which copies `carte.html` into the site
- presence server: bounded nickname registry `--max-names` (§ 10.19) and last address of the relay header (§ 10.24)
- tests `presence_noms.py`, `editeur_cone.py`, `tex_size.py`, `tex_tableau.py`, `tex_seul.py`, `oars2site.py`, `mer_auto.py`

**Additions of 1.11.0, part 3 (batches 1.10.30 to 1.10.38)**

- Launcher: File and Folder buttons for `OAR` and `GLB`, no Folder button for a single file (§ 3.9)
- **radio zones** `cast`: Icecast / SHOUTcast stream within range while walking, volume by distance, cone by default (§ 5.19), "Radio" line of the State block and Sounds / Zone radio boxes without presence (§ 7.66), track title read in the stream by the server (`--radios`, § 10.25)
- server: no more `KeyError` on two simultaneous disconnections (§ 10.25)
- silent walker with no position for `--idle-walk` minutes, neither counted nor shown (§ 10.26)

**Additions of 1.11.1 and 1.11.2 (batches 1.11.1 to 1.11.3)**

- **foldable chat block**, **B** key (§ 7.25, § 7.1, § 7.2)
- help: keys and titles in bold (§ 7.39)
- the page asks for the radio title only when it is listened to (§ 5.19, § 10.25)
- **new project icon** ("Web 3D" globe: `favicon.ico` and the "Made with Web_3d" icon)

**Additions of 1.11.4 (batches 1.11.4 and 1.11.5)**

- **audio zones** `audio`: the sound files of a folder play in a loop within range while walking, alphabetical order (§ 5.20)
- `playlist.json` made by `glb2html.py --audio-list` or by the viewer button (§ 5.20, § 6)
- "Zone music" box exclusive with "Zone radio" and "Music" line of the State block (§ 7.66)
- tutorials `SIMPLE_PROCEDURES.md` § 14 (radio) and § 15 (playlist)

**Additions of 1.11.6 to 1.11.12 (batches 1.11.6 to 1.11.12)**

- "shiny or metallic" reflections message (§ 7.65)
- tab icon without the yellow ring (§ 6.9)
- tutorials `SIMPLE_PROCEDURES.md` § 14 to § 16 (radio, playlist, updating the zones of a region already online)
- audio zones: formats, https, `tracks` (§ 5.20)
- world map: the grid follows the page width (§ 9)
- **never two overlapping terrains**: `oar2glb.py` 1.11.11 and `glb2tiles.py` 1.11.12 (§ 3.3)

**Additions of 1.11.13 to 1.11.23 (batches 1.11.13 to 1.11.23)**

- **radio with several streams** (keys `urls` and `labels`, became `streams` in 1.11.26), list of streams and error remembered stream by stream (§ 5.19)
- box to cut the radio or the music on the State block line (§ 7.66)
- **⏮** and **⏭** buttons and n/N counter for the playlist (§ 5.20)
- line that gives the distance to the source, stays displayed out of range up to 2 times the range, blinking distance (§ 5.19, § 5.20)
- tooltip on the Radio and Music lines (§ 7.66)

**Additions of 1.11.24 to 1.11.29 (batches 1.11.24 to 1.11.29)**

- **movable arrow pad** (§ 7.33)
- **Sound window** (radio and music, ▲ arrow, click on the cone, title with the zone type, in the layout) (§ 7.66)
- **`streams`**: radio streams as `[label, url]` pairs (§ 5.19, `REFERENCE_JSON.md`)

**Additions of 1.11.30 to 1.11.35 (batches 1.11.30 to 1.11.35)**

- volume slider of the Sound window in the colour of the other sliders (§ 7.66)
- `CREATORS.md`: radio streams and the `--radios` list
- overview up to date (Sound window, `streams`, volume)
- documents and delivery mechanics (`REPRISE.md` § 8)

**Additions of 1.12.3 to 1.12.15 (batches 1.12.3 to 1.12.15)**

- **link zones in a floating window** (`frame`, YouTube and lists, opened on the left, ↗ that closes) (§ 5.7.1)
- **`video` zones**: screen on a wall, range from the visitor, sound, click pause / play, video lists and `--video-list`, retractable track bar (§ 5.21)
- **radio and music in the overview**, range from the camera (§ 5.21)
- documents of batches 1.12.3 to 1.12.14 (`REFERENCE_JSON`, manual, `SIMPLE_PROCEDURES.md` § 17, histories)

**Additions of 1.12.16 to 1.12.35 (batches 1.12.16 to 1.12.35)**

- chat input left open without focus: **B**, **Enter** and **Esc** act again (1.12.20, § 7.25)
- **one sound source at a time** (radio, music, video-screen sound, YouTube floating window), Video line and **mute button** of the Sound window, **N** key (1.12.21 to 1.12.25, § 5.22, § 7.66); the source nearest in metres speaks (1.12.25); the YouTube window no longer keeps the keyboard (1.12.24)
- **cover (`poster`) and link (`link`)** of radio and music zones, shown in the Sound window (1.12.26, § 5.19, § 5.20, `REFERENCE_JSON.md`)
- `oar2glb.py`: convoar names ending with a lone backslash repaired, damaged OAR reported without a trace (1.12.27, CONVERT_OARS.md)
- **effect suggestions**: blinking icon instead of the bubble, choice in Settings (1.12.28, § 7.45)
- **private messages** between walkers: server (`dm` message, `--no-dm`, 1.12.29, § 10.27), page (floating windows, Ignore, Save, `/mp`, `/ignore`, 1.12.30, § 7.25), click on the avatar with a confirmation (1.12.31)
- **image board that opens its link in the floating window** (`frame: true` and `trigger` on an `image` zone with `link`, 1.12.34, § 5.7.1, § 5.11)
- **unified zone format**: what is shown (`image`, `video`, `mesh`) and what happens (`link`, `portal`, `ha`, `radio`, `music`, `arrival`), messages for ignored keys and refused zones, `glb2html.py --convert-zones`, a picture hung high can be reached (1.12.35, § 5, `REFERENCE_JSON.md` § 11.4)
- **picture with portal, command, radio or music**: `image` combines with `portal`, `ha`, `radio`, `music`; the picture is the default cover (1.12.36, § 5.11, `REFERENCE_JSON.md` § 11.4)
- documents: JSON examples, more readable lists, README, overview, index, guide, procedures; histories put back in order (1.12.16 to 1.12.19 and 1.12.32)

**Additions from 1.12.38 to 1.12.43 (batches 1.12.38 to 1.12.43)**

- **`pos` key**: `[x, y, z]` for a zone's position, and the "[x, y, z]" format of "Copy my position" (1.12.38, `REFERENCE_JSON.md` § 11.4)
- **`model` zone**: a `.glb` file placed on its own, with `scale`, `pitch`, `roll`, `solid`, loading on demand `--model-lazy` (1.12.39, § 5.23)
- **click on the model of a radio or of music** (1.12.40, § 5.23)
- **cone `false` by default in the unified format** (1.12.41, § 7.17)
- **actions on video screens**: link (title in the bar), portal and command on approach, `actionRadius` key (1.12.42, § 5.21)
- **video tests**: ffmpeg found in the PATH or in `tests/ffmpeg.chemin.txt` (1.12.43, `DEVELOPMENT.md`)
- documents of batches 1.12.39 to 1.12.43 (`REFERENCE_JSON.md`, manual, procedures, histories, samples)

**Additions from 1.13.2 to 1.13.4 (batches 1.13.2 to 1.13.4)**

- **bubble of a radio**: the stream name (the one playing, otherwise the remembered stream or the first one; without a name, the address) instead of the address and "... +N" (1.13.2, § 7.13)
- **stream chosen is remembered per zone**: found again on coming back into the zone, after a reload and at the next visit, browser key `glb2html_radio_` (1.13.3, § 5.19, § 7.66)
- documents of batches 1.13.2 and 1.13.3 (manual § 5.19, § 7.13 and § 7.66, histories)

**Additions of 1.13.5 (batches 1.13.5 and 1.13.6)**

- **zone name by language**: key `labels` `{fr, en}` (or the same object in `label`), the page takes the name of its language, otherwise `label`, otherwise the id (1.13.5, § 7.13, `REFERENCE_JSON.md` § 11.4)
- **title of a link in the bubble**: key `linkTitle`, filled at generation by `glb2html.py --link-titles` (the visitor's browser never contacts YouTube); without a title, `youtube.com` for a YouTube link (1.13.5, § 7.13)
- documents of batch 1.13.5 (`REFERENCE_JSON.md` § 11.4, manual § 5 (zone format), § 7.13, histories)

**Additions of 1.13.7 (batches 1.13.7 and 1.13.8)**

- **first image of video screens**: a screen that is seen (closer than 150 m) shows its first image, paused, with the right proportions, instead of a dark box (1.13.7, § 5.21)
- **click out of range**: starts a video screen, without sound; a second click stops it (1.13.7, § 5.21)
- documents of batch 1.13.7 (manual § 5.21, `REFERENCE_JSON.md` § 11.4, histories)

**Additions of 1.13.11 (batch 1.13.11)**

- **viewer editor**: fields "Displayed name in French" and "Displayed name in English" (`labels`) and "Link title" (`linkTitle`) in the form of a zone (1.13.11, § 5)

**Additions of 1.13.23 and 1.13.24 (batches 1.13.23 and 1.13.24)**

- **help (H)**: "Voice" group (Voice button, X key, muted microphone) when voice is available (1.13.23, § 7.67)
- **moderation from the page**: "Moderation" window (kick, ban, unban with the room key, button shown with `#mod` or a remembered key, § 7.68); server: `mod` message, `--no-mod`, per-room bans (`room`), § 10.30 (1.13.24)

**Additions of 1.13.14 to 1.13.16 (batches 1.13.14 to 1.13.16)**

- **voice between visitors** (browser-to-browser WebRTC): server (`--no-voice`, `--ice`, `rtc` and `speaker` messages, 1.13.14, § 10.28), page ("Voice" button and window, spatial sound at 30 m, X key, speaker mode by the room key, 1.13.15, § 7.67); audience mute in speaker mode (1.13.19, § 7.67 and § 10.28); microphones muted during a live DJ (1.13.21, § 7.67 and § 10.29) and console commands `orateurs`, `orateur`, `muet` (§ 10.28); fix 1.13.18: in every pair of visitors, both hear each other; the IP address is seen by linked visitors (§ 7.67)

**Additions of 1.13.13 (batch 1.13.13)**

- **glb2html.py**: `NOM.zones.json` and `NOM.config.json` overwritten → the old one stays as `.bak`; `--zones` designating the region's own zones file: read for checking, never rewritten (§ 6.1)

**Additions of 1.13.12 (batch 1.13.12)**

- **viewer**: the model of a `model` zone is read from the region folder picked with the button of the form, like pictures; no need to copy the `.glb` next to `glb-viewer.html` any more (1.13.12, § 5.23)

Everything below is in **1.1.0** (released on 31/10/2026). The detail, batch by batch, is in `CHANGELOG.md`.

### 13.1 Version numbering

From **1.0.0** on (v52 became 1.0.0), versions follow the `X.Y.Z` scheme (major.minor.patch). A release that adds a feature gives `1.1.0`, `1.2.0`...; a release of fixes only gives `1.0.1`; a change that breaks existing things (renaming without an alias, incompatible file format) gives `2.0.0`. The `VERSION` file is written `1.1.0 (31/10/2026)` and the Git tag `v1.1.0`. A release is **decided by the author**. Between two releases, `VERSION` takes a patch number with every delivered batch (`1.0.1`, `1.0.2`...): it is the batch counter, described under "Unreleased" in `CHANGELOG.md`; at the release, the minor number goes up if features were added (1.0.4 became 1.1.0). Every built file also carries **its own number** (§ 13.2). The `v14` to `v52` tags stay in the history; `tests/vNN.py` and `patch_vNNx.py` keep their names.

### 13.2 Versions: one number per file, mark, `version` command

- **`VERSION`** is the **batch counter**: one patch number per delivered patch (`1.0.1` to `1.0.4`), then `1.1.0` at the release (§ 13.1).
- **Every built file** that carries a number (`glb2html.py`, `index.html`, `carte.html`, `glb-viewer.html`, `presence_server.py`, `oar2glb.py`, `glb2tiles.py`) shows **its own number**, which changes only when the content of THAT file changes. `build.py` builds everything with a neutral number, compares each file's fingerprint with the one in `VERSIONS.json` (repository file: last fingerprint and number of the last batch that modified the file) and gives the batch number only to modified files. `python build.py` prints each file's number and marks those that changed in the batch; it updates `VERSIONS.json` (never by hand; to commit with the batch; not modified with `--out`).
- **Where to see it**: the generator's `[OK]` line, the page's help panel, the viewer title, "Copy diagnostics". The number shown is that of the file that built the page: exported page = `glb2html.py`, shell = `index.html`, viewer = `glb-viewer.html`.
- **At 1.1.0**, no built file has changed since 1.0.4: `glb2html.py` and `glb-viewer.html` show `1.0.4`, `index.html` `1.0.3`, `carte.html`, `presence_server.py`, `oar2glb.py` and `glb2tiles.py` `1.0.1`. The release number (`1.1.0`) is that of the `VERSION` file and of the Git tag.
- **Mark**: at the end of every build, `build.py` lists, for each file of `dist\`, the first 8 characters of its SHA-256. `presence_server.py`, `oar2glb.py` and `glb2tiles.py` show it ("VERSION, fingerprint XXXXXXXX") with `--version`, on the start-up line and as the first line of the log; the server also gives it with the `version` console command (§ 10.12). It changes if and only if the file changes (`tests/marque.py`); it can only be compared between builds on the same system (CRLF line ends on Windows). It replaces the `REVISION` file of 30/10/2026, now deleted.

### 13.3 Documents added or revised since 1.0.0

- `docs/en/CREATORS.md` and `docs/fr/CREATEURS.md`: note to give to a creator hosted on a presence server (§ 10.13).
- `PROCEDURES.md`: § 9.1, item 8 (black VM console screen); § 5.5 (add or replace an image); § 5.9 (WebGL, images); `web3d-presence.service` written with `UTILISATEUR`.
- `docs/samples/`: the `painting-1` zone (type `image`) in `region.zones.sample.json`.
- `README.md` and `README.fr.md`: reworked (introduction, glossary, features, two kinds of page, packages, SVG diagrams in `docs/images/`); `DEVELOPMENT.md` § 6 (README images); `diag_carte.py`: § 9.22, `PROCEDURES.md` § 7, `SIMPLE_PROCEDURES.md` § 4.
