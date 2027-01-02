# Finding each version


> **Manual numbering.** The "manual § N" references of this file date from before the manual was rebuilt (03/11/2026) and follow the old plan; the correspondence table is in `CLOUD_RAPPORT.md` (and chapter 13 of the manual summarises what each version brought).
The first versions were all made on 18/10/2026. This history was **reconstructed afterwards** from the source backups made during the day; it is accurate about what exists, but incomplete.

## What you need to know

- Each line below is a state of the sources (`src/` folder) at the end of a series of changes. The date is in dd/mm/yyyy format. The time (Paris time) is only given for the reconstructed entries; from v19 on, a line is added at each delivery (see "Livraison d'une version" in `CLAUDE.md`).
- **Before 12:05, nothing was kept**: the work had started around 09:28 (first request), with the basic export, the sea hole and high resolution.
- Version numbers are only displayed in the pages from v5 on (around 16:13). The tags **v14 to v18** are set; v19 (commit `5632bd5`) and the following ones are to be set with the command given at each delivery. v14 was checked byte for byte against the v14 files supplied to the project; v15 to v17 are the states recorded at the start of each following version; v18 is the last state.
- The message of each entry was written afterwards, from the differences between states and the order of the requests.
- The built files (`dist/`) are not in the repository. Only the last state contains `build.py`: to rebuild an old version, get its `src/` and build them with the `build.py` of the last state.
- The author of the entries is `Klaatou` for convenience; the next entries will take the identity configured on your machine.

## History

| Date | Time | Tag | Content |
|---|---|---|---|
| 18/10/2026 | 12:05 |  | First-person walk (F key): first draft of the core |
| 18/10/2026 | 12:44 |  | Grid collisions and walk-through elements |
| 18/10/2026 | 13:23 |  | Element name on click; real-time visitors |
| 18/10/2026 | 13:50 |  | Viewer: first state kept |
| 18/10/2026 | 14:28 |  | Chat: bubbles and adjustable duration; first states of the script and of the page template |
| 18/10/2026 | 14:54 |  | Server: chat rate limits, history, proxy |
| 18/10/2026 | 14:55 |  | Zones: portals, web link and Home Assistant signs, arrival points |
| 18/10/2026 | 15:42 |  | Viewer: zone editor and public/perso profiles |
| 18/10/2026 | 16:32 |  | Global view: visitors in walk mode visible (spectator) |
| 18/10/2026 | 16:39 |  | Landing marker on the ground and choice of the arrival point |
| 18/10/2026 | 16:55 |  | Export: zones, profiles and PowerShell command line |
| 18/10/2026 | 17:17 |  | Reliable double-click teleport despite lag |
| 18/10/2026 | 17:55 |  | Visitors' diamond hidden behind walls; names remembered |
| 18/10/2026 | 18:02 |  | Settings panel for visitors |
| 18/10/2026 | 19:25 | v14 | v14: reloadable zones, kick and ban |
| 18/10/2026 | 20:14 | v15 | v15: world map (M key) |
| 18/10/2026 | 20:52 | v16 | v16: settings remembered per file; map oriented X east / Y north |
| 18/10/2026 | 21:04 | v17 | v17: --register, map page, thumbnail that can be saved, compact placement |
| 18/10/2026 | 21:20 |  | v18: --settings, registration without .glb, multi-source maps |
| 18/10/2026 |  | v19 | v19: modular mode (`--modular`, `--config-only`, "Modular mode" box in the viewer), commit `5632bd5` |
| 18/10/2026 |  | v20 | v20: universal modular mode (identical shell for all regions, zones read again from `<page>.zones.json` or `zones.json`, `.zip` export from the viewer, zones linked to an element of the model) |
| 19/10/2026 |  | v21 | v21: "Link to an element" fix (exclusive mode, box in world coordinates, named mesh hit, refused beyond 30 m, wireframe outline) |
| 19/10/2026 |  | v22 | v22: portal to an arrival point of the same region, user manual |
| 19/10/2026 |  | v23 | v23: single click with no effect on the target, link to the clicked piece (name#index, 10 m limit), rotation of the region, user manual |
| 19/10/2026 |  | v24 | v24: links behave as on the web (no more cylinders in the exported page, ground marker, tooltip on hover, "Always show the name" option), user manual |
| 20/10/2026 |  | v25 | v25: oar2glb.py, rigged meshes rebuilt from the OAR's .llmesh, invisible prims and animesh boxes removed, --diag, --reperes, --keep-invisible, convoar run again if images are missing, user manual |
| 21/10/2026 |  | v26 | v26: single shell in modular mode (`--shared-shell`, `index.html?region=NOM`, name refused without a network request), `.zip` export from the viewer as `index.html`, `oar2glb.py --version` built in `dist/`, "huge regions" notes |
| 21/10/2026 |  | v27 | v27: stacked avatar markers (name, chat bubble, diamond): the bubble is no longer covered, `tests/v27.py` |
| 21/10/2026 |  | v28 | v28: `tools/glb2tiles.py` (splits a huge GLB into standalone tiles, `--analyse`), `glb-stats.py` as shared functions, `tests/glb2tiles.py` |
| 22/10/2026 |  | v29 | v29: oar2glb.py complete terrain for regions larger than 256 m (patches from the height map, `--terrain`, `--terrain-patch`, `--terrain-seul`), glb2tiles.py `--exclure` and pause without a console, `tests/terrain.py` |
| 22/10/2026 |  | v30 | v30: the shell loads a tiled region (`tiles` in `X.config.json`, radius, hysteresis, MB / triangle budget, collision grid per tile, ground locked until the tile is ready, `?rayon=`), `glb2html.py --tiles`, `glb2tiles.py` explains the "bytes saved" at 0, `tests/tuiles.py` |
| 22/10/2026 |  | v31 | v31: `glb2tiles.py` replaces empty, invalid or truncated images with a grey PNG (one per tile) and writes a light overview `X.overview.glb` (`--vue-ensemble-seule`, `--ov-*`); the shell loads it before the tiles, hides each cell when its tile is displayed, frames the whole region; leaving walk mode: target under the avatar, same camera offset; old tiles deleted; `tests/v31.py`, `tests/glbfab.py` |
| 22/10/2026 |  | v32 | v32: the viewer opens a tiled region (folder chosen or dropped, `?tuiles=`, original frame, overview, zones placed on the loaded tiles, `X.zones.json` export and `--tiles` command), coordinates of the aimed point and of the target with copy, position shown in the help panel of the shell, zones linked to an object in tiles mode (`extras.ref` / `extras.box` written by `glb2tiles.py`, `--sans-references`), `tests/v32.py` |
| 22/10/2026 |  | v33 | v33: start at an arrival fixed (loader reference = arrival, the arrival's tiles first, "Loading the ground…" text and no more silent black screen, log per tile), `default` arrival and return (R), `#pos=` and "Go to", flight and three views, persistent / saved chat, mentioned nickname, completion, avatar colour, `--zone-marker`, `--show-spawns`, `--fly`, zones saved in the region folder, `tests/v33.py` |
| 22/10/2026 |  | v34 | v34: selectable help and separate status block (view, mode, mouse, position), hover area of the markers at the ring's radius, flight (Page Up / Page Down, automatic landing, button), free mouse after Esc (G, button), live colour, `glb2html.py --maj`, personal link `#name=…&key=…`, nickname of the map page, `tests/v34.py` |
| 22/10/2026 |  | v35 | v35: help in groups and collapsible panels, Firestorm-style controls (F / P / E / Page Up / running / M / Ctrl+M / End / Alt), flight by long press, third person (orbiting camera, avatar turning towards its walking direction), zone tooltips at 40 m (`--zone-info-dist`), copy without a secure context, wheel and orbit of the free camera, `--maj` with the world map |
| 23/10/2026 |  | v36 | v36 (batch A): F and P enter and leave walk mode, E is again the zone key, flight with Home / Page Up held / Space, AZERTY / QWERTY layout (real letters in the help, M by the printed letter), help and information in three steps, occupied arrival (the newcomer is shifted), cone-shaped portal markers (`--zone-cone`, T), arrival / departure / mention sounds with volume, "Copy my position" (URL / xyz) and "Go to" with `#pos=`, `tests/v36.py`; batches B to D: interface of the page, the viewer and the Python tools in French and English (`src/i18n/*.json`, "Language / Langue" setting, `--lang`, `WEB3D_LANG`), bilingual `REFERENCE_OPTIONS.md`, `README.en.md`, `tests/i18n.py`, `v36_lang.py`, `v36_viewer_lang.py`, `tools_lang.py`, `doc_options.py` |
| 23/10/2026 |  | v37 | v37: running indicator, compass (`--compass`, `--north`), constant-size cone with distance (`--zone-info-dist` 150 m, up to 500), occupied arrival around the occupant and facing him, mentioned nickname blinking until the first action, hash separated by & or #, resizable Help / Information windows, O key (Settings); chat history (`--history` 200, `--history-file`, `--history-days`, `history` message, "Older messages" button, unread, mentions); default region (`default.json`, `--default`), `--lib-url`, subfolders (`?region=a/b/nom`); tools' `--help` with name and version |
| 23/10/2026 |  | v38 | v38: manual, procedures and history translated into English (`docs/en/`), French documents in `docs/fr/` (`MODE_EMPLOI.md` becomes `MANUEL.md`), `README.md` in English and `README.fr.md`, `verif_trad.py` |
| 23/10/2026 |  | v39 | v39: "Copy diagnostics" button (page and viewer: version, graphics card, rendering, tiles, status, presence, last errors; addresses masked), `tests/v39.py` |
| 24/10/2026 |  | v40 | v40: Arrivals window (L key, teleport), "Recenter the view" button, "Full manual" link, diagnostics tooltip, `tests/v40.py` |
| 24/10/2026 |  | v41 | v41: tooltips of the H, I, L windows and Settings, windows dragged by their title (left and right stacks, free), layout remembered and `disposition.json` file, `tests/v41.py` |
| 24/10/2026 |  | v42 | v42: light rendering (box and "Fine settings…": resolution, frames per second, overview only, tile radius, antialiasing; `--light`), narrower Settings, `tests/v42.py` |
| 24/10/2026 |  | v43 | v43: manual § 27 "JSON file reference", samples in `docs/samples/`, `tests/samples.py`, English names (options, values, keys, addresses; old names accepted), `gen_reference.py` without pause |
| 24/10/2026 |  | v44 | v44: last names in English (`gen_reference.py`, `verif_trad.py`, `[update]` messages, example names in the help, viewer "Marker of portals and free zones" menu), automatic check of old names in `tests/samples.py`, history completed (v38 to v44) |
| 24/10/2026 |  | v45 | v45: the page says why the presence connection closed (`tests/v45.py`, manual § 28), "Presence connection" diagnostics line; procedures § 11 completed (Tailscale Funnel tried, way D Linux VM + Funnel + Apache, case of another service already published); the shell's `lib` folder is set by a single line (`const LIB`), `--update` keeps it, `dist/index.html` built by `build.py`, test page `tests/essai_importmap.html` (`tests/v45_lib.py`) |
| 25/10/2026 |  | v46 | v46: on-screen controls (manual § 29): always visible status line, 3 x 3 arrows while walking (forward, back, turn, step, Run, up and down while flying) and in the overview (move, turn, zoom, recenter), K key and "Arrows (K)" button; touch mode (column of buttons, menu, full screen, folded windows with ✕, drag a finger to look around, touch chat, landscape orientation, tooltip on long press); tooltips on all buttons; one shell for a whole site (§ 29.8); `tests/v46.py` |
| 25/10/2026 |  | v47 | v47: world map (manual § 30): tile "N visitors · N walking" and tooltip on hover, optional address (`showUrl`, "Show addresses" checkbox), `regions.json` with a header kept by `--register`, `visitors` in the presence server reply, universal `dist/carte.html`; `tests/v47.py` |
| 25/10/2026 |  | v48 | v48: visit log (manual § 31): the presence server records each visit in a separate file (`--visits`, no IP; `--visits-days`, `--visits-names`), `visits-key ROOM` command; the creator opens his page with `#visits` and the key: summary per day, visits of the last 30 days, CSV; `tests/v48.py` |
| 25/10/2026 |  | v49 | v49: `glb2html.py --scan-sites` updates `regions.json` from the sites folder (cards, `NOM.jpg` thumbnails, nothing deleted), manual § 32; `tests/v49.py` |
| 25/10/2026 |  | v50 | v50: viewer, world map: import and export of `regions.json` with a header, card fields kept, in-place "Add" (manual § 33); `tests/v50.py`; README, procedures § 4 and § 7, `CLAUDE.md` updated |
| 25/10/2026 |  | v51 | v51: creators on the presence server (manual § 34): `--creators` (`presence_creators.json` re-read on change: origins, room prefix, limits, suspension), refusal shown by the page and the viewer, `creators` command; `tests/v51.py` |
| 25/10/2026 |  | v51 | v51 (continued, first delivered as v52): presence server, a connection closed without a request gives an "empty" line with the address instead of a trace (manual § 34.9); `tests/v51_vides.py` |
| 25/10/2026 |  | v51 | v51 (continued): presence address `ws://*:PORT` (the star takes the page's name) for the page, the Map window, `carte.html`, the visit log and the viewer (manual § 34.10); `tests/v51_etoile.py` |
| 25/10/2026 |  | v52 | v52: `carte.html` (region count, total, arrival alert with sound and marker, thumbnail enlarged to 400 px, visitors and walkers on two lines in French), "walker", "Show the sea" checkbox (manual § 35.1 to 35.4); `tests/v52.py` |
| 25/10/2026 |  | v52 | v52 (continued): presence server, an ordinary HTTP request gives an "http request" line instead of a trace (manual § 35.5); `tests/v52_http.py` |
| 25/10/2026 |  | v52 | v52 (continued): renamed tiled region, the overview stays linked to the tiles by file name (manual § 35.6); `tests/v52_renom.py` |
| 25/10/2026 |  | after v52 | Documents: overview on one page (`docs/fr/VUE_ENSEMBLE.md`, `docs/en/OVERVIEW.md`); "Credits" section of the READMEs |
| 26/10/2026 |  | after v52 | README: prerequisite of the external converter `convoar.exe` for `oar2glb.py`; `.gitattributes` (LF line endings in the repository) |
| 27/10/2026 |  | after v52 | Corrective batch after an audit: presence server log without control characters, `.gitignore` (`*.zones.json`, `*.jsonl`), `null` origin without quotes reported, READMEs, manual § 20.8, § 34 and § 35.5, repaired tests, code hygiene; `tests/correctifs_v52.py` |
| 27/10/2026 |  | after v52 | `oar2glb.py`: no more personal default path for `convoar.exe` (`CONVOAR` variable, PATH, next to the tool), help message with the download address; `tests/correctifs_v52.py` |
| 27/10/2026 |  | after v52 | README: demonstration GIF (`docs/images/PalmIsland_demo.gif`, PalmIsland region) |
| 28/10/2026 |  | after v52 | Online demo: `Web_3d_demo` repository published with GitHub Pages (PalmIsland and Hobbit regions, relative portals, no presence); README: link to the demo, clickable GIF |
| 28/10/2026 |  | after v52 | Demo: bilingual README of the `Web_3d_demo` repository, share preview (`ajout_og.py` and `preview.jpg`, outside the repository), description, topics and social preview image of the GitHub repositories |
| 28/10/2026 |  | after v52 | `carte.html`: alert checkbox hidden without a presence server; presence server: unreadable requests (RDP, TLS probes) in one line; `tests/v52.py`, `tests/v52_http.py` |
| 28/10/2026 |  | after v52 | Mouse: a click in the view no longer captures it, only **G** or the "Capture the mouse" button; help texts, manual, `tests/v34.py` |
| 28/10/2026 |  | after v52 | Mouse: the **G** key becomes a toggle (capture / release); the button only captures; help texts, manual, `tests/v34.py` |
| 29/10/2026 |  | after v52 | "3D" icon of the pages, replaceable by a `favicon.ico` next to the page (`src/favicon.ico`, `build.py`, manual § 36.1); `tests/icone.py` |
| 29/10/2026 |  | after v52 | `carte.html`: the displayed address moves out of the card's link (selectable and copyable), zoom kept; `tests/v52.py`, `tests/v47.py` |
| 29/10/2026 |  | after v52 | Presence server: IPv6 by `/64` prefix (limit and bans), `oublier <pseudo>` command; page: presence connection attempts stop; `tests/ipv6.py`, `tests/oublier.py`, `tests/essais_presence.py`; manual § 36.2 to 36.4 |
| 29/10/2026 |  | after v52 | Presence server: `pseudos [filtre]` console command (list of the reserved names); `tests/oublier.py` |
| 29/10/2026 |  | 1.0.0 | `1.0.0` numbering (v52 = 1.0.0, `X.Y.Z` scheme, manual § 36.5); `PROCEDURES` revised (Debian 13 VM: service and `tmux` console, texts of `lance_presence.sh` and of the unit); overview, manual, `CLAUDE.md`; `docs/samples/README.fr.md` and `README.md`; `tests/samples.py` |
| 29/10/2026 |  | after 1.0.0 | `web3d-presence.service`: `NOM_USER` becomes `UTILISATEUR` (as `PROCEDURES` § 11) |
| 29/10/2026 |  | after 1.0.0 | Note for creators welcomed on a presence server: `docs/fr/CREATEURS.md` and `docs/en/CREATORS.md` (manual § 34.5) |
| 30/10/2026 |  | after 1.0.0 | `PROCEDURES` § 11: black VM console screen, two sightings and what to do |
| 30/10/2026 |  | after 1.0.0 | `presence_server.py`: the "http request" lines show the address of the `--proxy-header` header; test `tests/http_proxy.py` |
| 30/10/2026 |  | after 1.0.0 | Moderation console: terminal sequences removed, `version` command, `REVISION` file; test `tests/console.py` |
| 30/10/2026 |  | after 1.0.0 | `image` zone: picture laid flat on a wall, placed by click in the editor; images looked for in the region's folder; editor label never cut off; `tests/image_zone.py` |
| 30/10/2026 |  | after 1.0.0 | Mark (fingerprint) of every built file, listed by `build.py` and shown by the tools; end of the `REVISION` file; `tests/marque.py` |
| 30/10/2026 |  | after 1.0.0 | Clear message when WebGL is unavailable (region page and viewer); `tests/webgl_absent.py` |
| 30/10/2026 |  | after 1.0.0 | Editor: "Choose the region folder (image preview)" button (read-only, handle shared with the saving of zones); `tests/image_dossier.py` |
| 30/10/2026 |  | after 1.0.0 | Pointer: name of the root object (`--names` label, "Targeted" panel); hole guide unchecked by default; `tests/pointeur_objet.py` |
| 30/10/2026 |  | after 1.0.0 | `--solid-materials` option (`solidMaterials` key, "Materials drawn solid" field): end of the see-through `BLEND` walls; `tests/solid_materiaux.py` |
| 30/10/2026 |  | after 1.0.0 | `image` zone: flexible name (`1` gives `1.jpg` or `1-Titre.png`), caption under the image, names completed after the folder is chosen; `tests/image_legende.py` |
| 31/10/2026 |  | after 1.0.0 | Generator: image names without an extension completed from the page's folder; "bare number" mode (`imageExts`, `12.txt` file); `tests/image_noms_gen.py`, `tests/image_numero.py` |
| 31/10/2026 |  | after 1.0.0 | Batch 1.0.1: `VERSION` takes a patch number with every patch; `medias` subfolder (`mediaDir`); "Copy diagnostics" lists the image zones; `tests/image_medias.py`, `tests/image_diag.py` |
| 31/10/2026 |  | after 1.0.0 | Batch 1.0.2: images, captions and the whole `.glb` of the modular page always revalidated (no stale cache); `tests/image_cache.py` |
| 31/10/2026 |  | after 1.0.0 | Batch 1.0.3: same when the replaced file is older (`HEAD` request, `ETag` or `Last-Modified` fingerprint); `tests/image_cache_vieux.py` |
| 31/10/2026 |  | after 1.0.0 | Batch 1.0.4: one version number per built file (`VERSIONS.json` written by `build.py`) |
| 31/10/2026 |  | 1.1.0 | Release 1.1.0: `VERSION` 1.1.0; manual (§ 37 and §§ 3, 27.3, 27.4, 34.4, 36.5), `PROCEDURES` (§§ 4, 5, 9, 11), histories, README, samples, overview, `CLAUDE.md`, `CHANGELOG.md`, French and English |
| 31/10/2026 |  | after 1.1.0 | Batch 1.1.1: optional `link` key of an `image` zone (click or E opens the page); no more "click or E" prompt on an image zone without a link; `tests/lien_image.py` |
| 31/10/2026 |  | after 1.1.0 | Batch 1.1.2: documents for the image zone link (manual, zones sample, samples README) |
| 31/10/2026 |  | after 1.1.0 | Batch 1.1.3: "Image zone numbers (to find them)" box in Settings; the zone placement click also works while walking; `tests/zones_numeros.py`, `tests/pose_promenade.py` |
| 31/10/2026 |  | after 1.1.0 | Batch 1.1.4: image zone numbers flat, in the image's plane |
| 31/10/2026 |  | after 1.1.0 | Batch 1.1.5: histories, `PROCEDURES` and overview; `image_zone` and `image_dossier` tests: file names without a hyphen (the caption was read instead of the image) |
| 01/11/2026 |  | after 1.1.0 | Batch 1.1.6: `dist/` tracked by git (`.gitignore`), `tests/dist_a_jour.py` test, `README` and `PROCEDURES` § 6: where to find `presence_server.py` |
| 01/11/2026 |  | after 1.1.0 | Batch 1.1.7: `build.py` writes LF everywhere (no more CRLF warnings from git) |
| 01/11/2026 |  | after 1.1.0 | Batch 1.1.8: ready-to-use packages: sources in `paquets/`, `fabriquer_paquets.py`, `tests/paquets.py`, `README` section, `PROCEDURES` § 12, overview |
| 01/11/2026 |  | 1.2.0 | Release 1.2.0: `VERSION` 1.2.0; `CHANGELOG.md` (batches 1.1.1 to 1.1.8 gathered), histories; `galerie-photos.zip` and `region-simple.zip` attached to the GitHub release |
| 01/11/2026 |  | after 1.2.0 | Batch 1.2.1: chat: the arrows stay in the text while typing; packages: `README.txt` and help; `README`: packages under the demo; `tests/chat_fleches.py` |
| 01/11/2026 |  | after 1.2.0 | Batch 1.2.2: packages: `readme.html` (reordered sections, world map, help panel to review); movement pad (K key) in the help; clearer `tests/chat_fleches.py` |
| 01/11/2026 |  | after 1.2.0 | Batch 1.2.3: `tests/chat_fleches.py` waits for the real presence state and prints the full state on failure |
| 02/11/2026 |  | after 1.2.0 | Batch 1.2.4: packages: launchers and renaming for Linux and macOS (`.sh`, `.command`); `fabriquer_paquets.py` marks the launchers executable; `tests/paquets.py` tries them for real |
| 02/11/2026 |  | 1.3.0 | Release 1.3.0: `VERSION` 1.3.0; `CHANGELOG.md`; gathers batches 1.2.1 to 1.2.4 (Linux and macOS launchers for the packages); no built file changes |
| 02/11/2026 |  | after 1.3.0 | Batch 1.3.1: world map: `--map-names` option (walkers' nicknames); a number is no longer counted twice; `tests/carte_pseudos.py` |
| 02/11/2026 |  | after 1.3.0 | Batch 1.3.2: launchers: guard against the repository's source folder ("Download ZIP"); `paquets/README.txt`; test in `tests/paquets.py` |
| 02/11/2026 |  | after 1.3.0 | Batch 1.3.3: world map: nicknames protected by a key (`--map-names-key`, `#pseudos=`); visitors in the global view; `tests/carte_pseudos.py` rewritten |
| 02/11/2026 |  | after 1.3.0 | Batch 1.3.4: standalone map: several `#` in the address (`#name=...#pseudos=...`); step 5b in `tests/carte_pseudos.py` |
| 02/11/2026 |  | after 1.3.0 | Batch 1.3.5: chat: a beep for every message when the page is not focused (`soundMsg` setting); `tests/chat_bip.py` |
| 02/11/2026 |  | 1.4.0 | Release 1.4.0: `VERSION` 1.4.0; `CHANGELOG.md`; gathers the batches since 1.3.0 (nicknames on the map protected by a key, chat beep, launcher guard) |
| 02/11/2026 |  | after 1.4.0 | Batch 1.4.1: `CLAUDE.md` removed (out of date since v37); `tests/samples.py` and the manual no longer cite it |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.2 : the name of the tile under the avatar in the state panel (`tilesState().here`); `tests/tuile_ici.py` |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.3 : tiles line: one element per line (page and viewer) |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.4 : weight shown = weight received (`got`); viewer: the tiles line as soon as the handler is plugged in |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.5 : "About this region" panel (`NOM.about.<langue>.txt`, `?` key); `tests/apropos.py` |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.6 : `glb2tiles.py --compress` (`gltfpack`); `tests/compress.py` |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.7 : `title` key and `--title` active in shell mode; `--scan-sites --prune-missing`; `tests/titre.py` |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.8 : documents: manual § 38, `PROCEDURES_SIMPLES.md`, creators note |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.9 : about: clickable links, "Visitors' help" button, `?` key in the help button; documents: `GUIDE.md`, `DEVELOPPEMENT.md`, host procedures |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.10: each Python tool embeds only its own texts (`build.py`); "Loading…" in a clearly visible frame; `tests/textes_outils.py` |
| 03/11/2026 |  | after 1.4.0 | Batch 1.4.11: manual rebuilt by theme in 13 chapters (cloud session); "Visitors' help" link in the Help window; `tests/samples.py` and the code comments follow the new plan |
| 04/11/2026 |  | after 1.4.0 | Batch 1.4.12: the "About" panel no longer dims the page |
| 04/11/2026 |  | after 1.4.0 | Batch 1.4.13: each package has its map (`carte.html`, `regions.json`, `vignette.jpg` 320 x 320); the renaming script keeps the card up to date |
| 04/11/2026 |  | 1.5.0 | Release 1.5.0: `VERSION` 1.5.0; `CHANGELOG.md`; gathers the batches since 1.4.0 (compressed tiles, "About this region", package maps, new documentation) |
| 04/11/2026 |  | 1.5.1 | Release 1.5.1: `VERSION` 1.5.1; `CHANGELOG.md`; the version shown by the packages is the release version (`fabriquer_paquets.py`) |
| 04/11/2026 |  | after 1.5.1 | Batch 1.5.2: chat: a text selection in the log is no longer erased |
| 05/11/2026 |  | after 1.5.1 | Batch 1.5.3: url and image zones accept `hop://` links |
| 05/11/2026 |  | after 1.5.1 | Batch 1.5.4: signs, pictures and captions readable from both sides; "Virtual world" subtitle |
| 05/11/2026 |  | 1.6.0 | Release 1.6.0: `VERSION` 1.6.0; `CHANGELOG.md`; the `yaw` in "Position avatar", an example "Lien vers OpenSim" panel in both packages, documents up to date (manual, procedures § 13) |
| 05/11/2026 |  | after 1.6.0 | Batch 1.6.1: neutral names in the examples and tests of the public repository |
| 06/11/2026 |  | after 1.6.0 | Batch 1.6.2: procedure to extract objects from an IAR (documents) |
| 06/11/2026 |  | after 1.6.0 | Batch 1.6.3: `extraire_batiments.py` enters the repository (French and English messages, `--lang`, `--tools`, cache in the current folder, options in English) |
| 06/11/2026 |  | after 1.6.0 | Batch 1.6.4: `iar2oar.py` enters the repository (French and English messages, `--lang`, options in English) |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.5: documents for both scripts (procedures § 6, manual § 3.7 and § 3.8, README, old names § 11.11) |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.6: feedback from a macOS tester (launcher, Firefox 159.0.1): the "not tried" texts of the packages and documents are corrected |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.7: `INDEX.md` (which document to read for what); chapter 11 of the manual becomes `REFERENCE_JSON.md` (11.x numbering kept) |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.8: `README.txt` of the packages: the `carte.html` map is published with the site, you only need to adapt the thumbnail |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.10: "Made with Web_3d" mention (link to the repository) at the bottom of `carte.html` and in the `aide.html` of the packages; procedure to update a package that is already published (procedures § 10) |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.12: warning "do not unzip over a package already in place" (README, `README.txt` of the packages, procedures, release notes) |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.13: "Made with Web_3d" icon (square, bottom right, bubble and link to the repository) on the page and the map |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.14: the logo becomes the default page icon and the sample `favicon.ico` |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.15: animated GIFs animate on image zones (GIF decoder in the page) |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.16: "Copy diagnostics" gives an "Animated GIFs" line |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.17: the Status window shows the page version (`index.html`) and the configuration version |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.18: documents: "Made with Web_3d" icon (§ 7.62), GIF in the GUIDE and the packages, `favicon.ico` in the package update, manual appendix completed up to 1.6.17, dead reference in `CREATORS.md` |
| 07/11/2026 |  | after 1.6.0 | Batch 1.6.19: the old `--map-names` option has a description (fr and en); `REFERENCE_OPTIONS.md` regenerated |
| 07/11/2026 |  | 1.7.0 | Release 1.7.0: `VERSION` 1.7.0; `CHANGELOG.md`; gathers batches 1.6.1 to 1.6.19 (extraction scripts in the repository, icon and logo, animated GIFs, reorganised documentation, page version in the status) |
| 07/11/2026 |  | after 1.7.0 | Batch 1.7.1: the 1.7.0 release notes in `CHANGELOG.md` aligned with the published description |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.2: `tests/marque.py`: `--version` asked in French; five files with a mark (`extraire_batiments.py` and `iar2oar.py` added) |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.3: `tests/image_zone.py`: the `file://` message that Chromium writes itself is ignored |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.4: new `tests/readme_liens.py`: images and relative links of the READMEs and the documents |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.5: README fr and en: introduction first, glossary, version labels removed |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.6: README fr and en: features, two kinds of page, package contents, update |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.7: `diag_carte.py` enters `tools` and `dist` (fr and en messages, `--lang`, `--version`, test, README) |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.8: README fr and en: tool chain diagram and tree of a site |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.9: README fr and en: "How it works" diagram as SVG |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.10: README fr and en: site tree as a file explorer, diagram corrected |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.11: `REPRISE.md`: state on 08/11/2026 |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.12: documents up to date: `diag_carte.py` (manual § 9.22, procedures), README diagrams (`DEVELOPMENT.md` § 6), real-life tries of the extraction scripts, GIFs checked on Windows and in Firefox, overview on 08/11/2026 |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.13: tests `v37` and `v32`: wait for the condition, not for a duration |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.14: graphical launcher `web3d_gui.py` for `glb2html.py` |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.15: name of the macOS tester in the documents, with his consent |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.16: `tools_lang`: the "unknown system language" check is skipped on Windows |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.17: `web3d_gui.py`: all the tools, repeatable option, default described in the help, `--tool` |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.18: `web3d_gui.py`: Windows shortcuts (`--shortcuts`) |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.19: shortcuts with the project icon; `textes_outils` no longer blocks in a console |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.20: link to the Discord server in the READMEs |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.21: documents: graphical launcher (manual § 3.9, procedures § 11, README, overview), shortcuts picture, new Discord link |
| 08/11/2026 |  | after 1.7.0 | Batch 1.7.22: `web3d_gui.py`: File and Folder buttons on the output fields and `--convoar` |
| 08/11/2026 |  | 1.8.0 | Release 1.8.0: `VERSION` 1.8.0; `CHANGELOG.md`; gathers batches 1.7.1 to 1.7.22 (graphical launcher `web3d_gui.py` and Windows shortcuts, `diag_carte.py`, README and documents rewritten, Discord link) |
| 08/11/2026 |  | after 1.8.0 | Batch 1.8.1: `tests/gui.py`: a single Tk window (no more Tcl message under Windows) |
| 08/11/2026 |  | after 1.8.0 | Batch 1.8.2: graphical launcher: label "Equivalent command (for information)" |
| 08/11/2026 |  | after 1.8.0 | Batch 1.8.3: `REPRISE.md` lightened (appendix `REPRISE_ARCHIVE.md`) |
| 08/11/2026 |  | after 1.8.0 | Batch 1.8.4: `REPRISE.md`: rule 25 is already up to date |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.5: "Walk (P)" button that blinks in global view; Discord link in the help window (manual § 7.63, § 7.64) |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.6: `#spawn=` link on a tiled region: no black background while loading (manual § 8.6) |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.7: root cleanup: `deploy/`, the mega-region study in `docs/fr/` |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.8: `REFERENCE_OPTIONS.md` in `docs/` |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.9: `build.py` regenerates `docs/REFERENCE_OPTIONS.md`; test `build_reference.py` |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.10: `build.py` and its test read the processes' output as UTF-8 under Windows |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.11: convoar supplied in `dist/convoar/`; convoar's address fixed (`dist`, not `bin`); test `convoar_dist.py` |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.12: three tests read the processes' output as UTF-8 under Windows |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.13: `correctifs_v52` no longer hangs under Windows; `console.py` shows its output on failure |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.14: `console.py` reads the server's output during the test (4 KB pipe under Windows) |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.15: `compress.py` shows gltfpack's error on failure |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.16: documents: manual § 7.63 and § 7.64, `dist/convoar/`, `deploy/`, tests under Windows (`DEVELOPMENT.md`), history |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.17: graphical launcher: basic-use examples list for every tool (`EXEMPLES`, `lire_exemple`), `gui.py` test |
| 10/11/2026 |  | after 1.8.0 | Batch 1.8.18: documents: manual § 3.9, simple procedures § 11, history |
| 10/11/2026 |  | 1.9.0 | Release 1.9.0: `VERSION` 1.9.0; `CHANGELOG.md`; gathers batches 1.8.1 to 1.8.18 (blinking Walk button, Discord link in Help, no more black screen on a tiled region, convoar supplied, launcher examples list) |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.1: `CHANGELOG.fr.md` created (the French history); `CHANGELOG.md` becomes the English version; the French documents' references updated |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.2: `CHANGELOG.md` translated into English (header, 1.9.0 section); "decided by Klaatou" removed from the 1.9.0 release entry |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.3: `CHANGELOG.md`: 1.8.0 section translated into English; "decided by Klaatou" removed from the 1.8.0 release entry |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.4: documents: convoar's PBR limitation (manual § 3, READMEs) |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.5: `CHANGELOG.md`: 1.7.0 section translated into English; "decided by Klaatou" removed from the 1.7.0 release entry |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.6: `CHANGELOG.md`: 1.6.0 section translated into English; "decided by Klaatou" removed from the 1.6.0 release entry |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.7: `CHANGELOG.md`: 1.5.1 and 1.5.0 sections translated into English; "decided by Klaatou" removed from the two release entries |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.8: `CHANGELOG.md`: 1.4.0 and 1.3.0 sections translated into English; "decided by Klaatou" removed from the two release entries |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.9: `CHANGELOG.md`: 1.2.0 and 1.1.0 sections translated into English; "decided by Klaatou" removed from the two release entries |
| 10/11/2026 |  | after 1.9.0 | Batch 1.9.10: `CHANGELOG.md`: 1.0.0 section translated into English; end of the translation (the entries before 1.0.0 stay in French) |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.11: `oar2glb.py` runs `convoar.exe` with Mono on Linux (`commande_convoar`), `tests/mono_linux.py` |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.12: `oar2glb.py` applies the OpenSim 0.9.3 PBR materials to the GLB (`pbr_appliquer`, `--no-pbr`, `--pbr-size`), `tests/pbr_oar.py` |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.13: PBR: a whole sphere has one face (`pbr_nb_faces`) |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.14: PBR: OpenSim's default material (`PBR_DEFAUT`), null UUID ignored |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.15: viewer: "Sea height" slider in Settings (`cfg.seaM`, `seaShift`), `tests/mer_hauteur.py` |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.16: documents: manual § 3.10, § 3.11 and § 9.19, guide, README, simple procedures, index, history |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.17: the graphical launcher opens `oar2glb` without a console (`Tee`, `lire_parser`), PBR example |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.18: PBR picture of the README (`docs/images/pbr.jpg`) and credit of the sandbox's grid; two stand-alone scripts kept out of the repository |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.19: credit "Thanks to its owner, Vlad" (README, manual), `tests/tout.py` (the whole suite in one command) |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.20: `tests/tout.py` runs each test in the same environment as a direct run |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.21: Windows: `oar2glb.py` accepts a `.py` convoar and no longer prints a trace at its pause; tests `marque`, `v48`, `mono_linux` |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.22: tests: `oar2glb` re-encodes in a child interpreter (Windows); `tout.py` shows the last traceback |
| 11/11/2026 |  | after 1.9.0 | Batch 1.9.23: tests: `tout.py` restores the UTF-8 environment (correction of batch 1.9.20); the tests' presence servers no longer block on a full pipe (`tests/vider_tube.py`) |
| 12/11/2026 |  | 1.10.0 | Release 1.10.0: `VERSION` 1.10.0; `CHANGELOG.md`; gathers batches 1.9.1 to 1.9.23 (OpenSim 0.9.3 PBR materials, conversion on Linux with Mono, "Sea height" slider, graphical launcher fixed, `tests/tout.py`) |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.1: documents: Firefox tried by Klaatou with the regions and the maps (overview, manual) |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.2: tools: `errors="replace"` on the output streams of `glb2html`, `oar2glb`, `diag_carte` and the presence server (output redirected in cp1252); `tests/sortie_cp1252.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.3: launcher: window icon, `glb-stats` in the list; `glb2tiles` and `oar2glb`: no more pause after `--help`; `tests/aide_sans_pause.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.4: Python 3.14: `glb2html` opens again (`metavar` removed from `--sea` and `--anim`); the launcher shows the function of the tool; `tests/python_recent.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.5: map: remembered "Names key" field and key status line (a refused key is no longer sent again); `tests/carte_pseudos.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.6: map: the names key becomes discreet (folded block at the bottom of the page); `tests/carte_pseudos.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.7: viewer: metal reflections (environment for metals only, 60 % with a graphics card, 0 % with software rendering) and "Metal reflections" slider; `tests/reflets_metal.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.8: diagnostic: "Metal reflections" line (setting, metallic materials loaded, with reflections); `tests/reflets_metal.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.9: diagnostic shown in a window as well as copied (page and viewer); correction of a conclusion of batch 1.10.8; `tests/v39.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.10: diagnostic window the size of its text and resizable; the page offers the reflections when it sees PBR metals (default of the reflections: 0 %); `tests/reflets_metal.py`, `tests/v39.py` |
| 12/11/2026 |  | after 1.10.0 | Batch 1.10.11: "Original values" also brings back the reflections offer; `tests/reflets_metal.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.12: documents: manual § 3.9, § 7.46, § 7.53, § 7.65 (new), § 9.16 and § 13, procedures and index for batches 1.10.3 to 1.10.11 |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.13: visit log: nicknames of visitors who stayed in global view (`--visits-names`); `glb2html.py --no-credit` (`credit: false`, map included); `tests/v48.py`, `tests/credit.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.14: reflections: the sea is no longer counted as a metallic material (`metalInfo`); `tests/reflets_metal.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.15: documents for batches 1.10.13 and 1.10.14: manual § 3.9, § 7.62, § 7.65, § 10.3 and § 13, `REFERENCE_JSON.md`, `CREATORS.md`, procedures, index; image of the eight shortcuts |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.16: web link zones triggered by walking into them (`trigger` `enter` / `both`), `cone` key per zone, editor lists; `REFERENCE_JSON.md`; `tests/zones_url_cone.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.17: documents for batch 1.10.16: manual § 5.7.1, § 5.8, § 7.17, E and T keys, procedures § 13, overview, README; Sandbox_BMoG demo (PBR, hop zone to BloodMoon) |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.18: tests v35 and v36: wait for the state instead of a 300 ms pause |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.19: the "Trigger" and "Marker (cone)" menus of the zone editor tested; `tests/editeur_cone.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.20: `oar2glb.py --tex-size` (reduce the ordinary textures); `tests/tex_size.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.21: independent `--tex-size` and `--tex-quality`, help rewritten; `tests/tex_size.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.22: texture size table (`oar2glb.py`, `glb-stats.py`); `tests/tex_tableau.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.23: `oar2glb.py --tex-only` (lighten the textures of an existing GLB); `tests/tex_seul.py` |
| 13/11/2026 |  | after 1.10.0 | Batch 1.10.24: new tool `oars2site.py` (a folder of OARs becomes a web site), CONVERT_OARS.md; `tests/oars2site.py` |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.25: `oars2site.py` copies `carte.html` and leaves no half-made folder; `tests/oars2site.py` |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.26: automatic sea: the OAR's water level in the GLB, key `seaM`, `--sea-m`, `--water-from`; `tests/mer_auto.py` |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.27: documents for batches 1.10.18 to 1.10.26: manual § 3.1, § 3.2, § 3.12 and § 3.13 (new), § 9.19, § 13, `REFERENCE_JSON.md`, procedures § 12 and § 13, index, overview |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.28: presence server: bounded nickname registry (`--max-names`), at most one nickname change every 2 s, last address of the relay header (`--proxy-header`); `tests/presence_noms.py` |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.29: documents for batch 1.10.28: manual § 10.19, § 10.24 and § 13, `PROCEDURES.md` (Funnel), histories |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.30: launcher: File and Folder buttons for the `OAR` and `GLB` parameters |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.31: launcher: no Folder button for a single file; `websockets` 16 tests |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.32: radio zones (`cast`): Icecast / SHOUTcast stream played while walking within range, volume by distance, "Zone radio" box; `tests/zone_cast.py` |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.33: radio zone: the cause of an unreadable stream in the "Radio" line, retry on coming back into the zone |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.34: track title read in the stream by the presence server (`--radios`, `--radios-every`); `tests/radio_titre.py` |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.35: server: `KeyError` on two simultaneous disconnections; radio title log; cone by default on a radio zone |
| 14/11/2026 |  | after 1.10.0 | Batch 1.10.36: documents for batches 1.10.30 to 1.10.35: manual § 5.19, § 7.66, § 10.25 and § 13 (new), `REFERENCE_JSON.md`, procedures § 11, simple procedures § 14, samples, index, overview, README; texts "stream refused or unreadable" and "empty title in the stream" |
| 15/11/2026 |  | after 1.10.0 | Batch 1.10.37: server: silent walker (no position for `--idle-walk` minutes) neither counted nor shown, back at the first position; `tests/promeneur_muet.py` |
| 15/11/2026 |  | after 1.10.0 | Batch 1.10.38: documents for batch 1.10.37: manual § 10.26 (new) and § 13, procedures § 11 (`--idle-walk 0` on the VM), histories |
| 15/11/2026 |  | 1.11.0 | Release 1.11.0: `VERSION` 1.11.0; `CHANGELOG.fr.md` and `CHANGELOG.md`; gathers batches 1.10.1 to 1.10.38 (radio zones with titles, metallic reflections, lighter textures, automatic sea, `oars2site.py`, launcher, map, presence server: bounded nicknames, silent walker) |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.1: foldable chat block (B key), help: keys and titles in bold, radio title requested only when listened to; `tests/chat_replie.py` |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.2: new project icon ("Web 3D" globe): `src/favicon.ico` and `src/credit.png` |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.3: documents for batches 1.11.1 and 1.11.2: manual § 5.19, § 7.1, § 7.2, § 7.25, § 7.39, § 10.25 and § 13, README, histories |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.4: local audio zones (`audio` type): sound files of a folder played in a loop within range, alphabetical order, `playlist.json` (`glb2html.py --audio-list`, viewer button), exclusive "Zone radio" / "Zone music" boxes; `tests/zone_audio.py` |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.5: documents of 1.11.4: manual § 5.20, § 7.66, appendix; `REFERENCE_JSON.md` (`folder`, `tracks`); tutorials `SIMPLE_PROCEDURES.md` § 14 (radio) and § 15 (playlist); index, overview, README |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.6: corrected tutorials (playlist made only once) and new `SIMPLE_PROCEDURES.md` § 16: update the zones of a region already online (import, export, replace `NOM.zones.json`, publish) |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.7: reflections message: "shiny or metallic materials" (instead of "metallic (PBR)") |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.8: tab icon without the yellow ring (`favicon.ico` only) |
| 15/11/2026 |  | after 1.11.0 | Batch 1.11.9: documents: audio zones (formats depend on the browser, remote sound over `https`, `tracks` entered by hand) |
| 16/11/2026 |  | after 1.11.0 | Batches 1.11.13 to 1.11.16: multi-stream radio (`urls`, `labels`), checkbox on the State window line, ⏮ ⏭ buttons and track counter |
| 17/11/2026 |  | after 1.11.0 | Batches 1.11.17 to 1.11.19: distance to the source, line kept out of range with the blinking distance, tooltips on the Radio and Music lines |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.20: review fixes (`--zones` lost `urls` and `labels`, error per stream, stream list, editor, Settings checkbox); `tests/radio_flux.py` |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.21: documents of batches 1.11.13 to 1.11.20 |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.22: version numbers of batches 1.11.13 to 1.11.16 fixed (code comments and changelogs) |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.23: `REPRISE.md` trimmed from 601 to 150 lines; the old one is in `REPRISE_ARCHIVE.md` |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.24: movable arrow pad; Sound window (radio and music of the zones) in the window layout, opened by the ▲ arrow or a click on the cone; `tests/fenetre_son.py` |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.25: the title of the Sound window gives the type of the active zone (Radio, Audio playlist) |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.26: radio streams in one `streams` array (name, address pairs), old keys `urls`, `labels`, `target` converted; tooltip of the Radio line |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.27: documents for batches 1.11.24 to 1.11.26: manual § 5.19, § 7.66, pad, § 7.44, § 10.25, appendix, simple procedures |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.28: radio and music volume in the Sound window (slider under a loudspeaker icon) |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.29: radio / music volume independent of the Sounds volume (50 by default), icon as a black drawing, tooltip rewritten; manual § 5.19, § 5.20, § 7.66 |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.30: initials removed from the batch 1.11.27 entry (rule 25) |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.31: delivery mechanics moved from `REGLES.md` to `REPRISE.md` section 8; `cd` on the first command of a series only |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.32: `verif_trad`: inline code of `streams` identical in French and English (manual, `REFERENCE_JSON`) |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.33: overview up to date (Sound window, `streams`, volume); `MODE_EMPLOI` = the manual (fix of the 1.11.27 changelog) |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.34: Sound window: the volume slider takes the colour of the other sliders |
| 17/11/2026 |  | after 1.11.0 | Batch 1.11.35: `CREATORS.md`: radio streams and the `--radios` list, demo server state |
| 17/11/2026 |  | 1.12.0 | Release 1.12.0: `VERSION` 1.12.0; `CHANGELOG.fr.md` and `CHANGELOG.md`; gathers batches 1.11.1 to 1.11.35 (audio zones, radio with several streams, Sound window, radio / music volume, movable pad, foldable chat); manual title, overview |
| 17/11/2026 |  | after 1.12.0 | Batch 1.12.1: `REPRISE.md` up to date (release 1.12.0) |
| 17/11/2026 |  | after 1.12.0 | Batch 1.12.2: manual appendix (§ 13) completed, double terrain in § 3.3, CHANGELOG and histories fixed (batch 1.11.30 restored), `REPRISE.md` up to date |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.3: link zones in a **floating window** (`frame` key: page or YouTube video in a movable window of the page; `tests/zone_frame.py`) |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.4: floating window: YouTube lists (`&list=`, `playlist?list=`); frame hidden while dragging (removed in 1.12.5) |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.5: floating window: hiding while dragging removed; known limit: Edge without hardware acceleration may leave a ghost rectangle |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.6: floating window: opened on the left and centred in height; the ↗ button closes the window |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.7: **`video` zones**, step 1: screen on a wall (`target`, `w`, `h`, `radius`), muted looping playback within range, 8 screens at most; `tests/zone_video.py` |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.8: video screens: range measured from the visitor, not the camera |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.9: video screens: sound (`sound: true`), only one screen speaks, the closest; volume by distance |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.10: video screens: a click on the screen = pause / play |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.11: radio and music of zones also in the overview (range from the camera) |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.12: video screens: lists of videos (`folder`, `tracks`, `playlist.json`), previous / next, `glb2html.py --video-list`, viewer field and button; `tests/zone_video_liste.py` |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.13: video screens: retractable track bar with icons under the screen; sound set before start |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.14: video screens: the sound no longer falls back to muted at a track change (only a real `NotAllowedError` cuts the sound) |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.15: documents of batches 1.12.3 to 1.12.14: `REFERENCE_JSON` (`video` zone, `sound`, `frame`, `folder`, `tracks`), manual § 5.7.1 and § 5.21, `SIMPLE_PROCEDURES.md` § 17, overview, appendix, histories |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.16: JSON examples of the multimedia zones in `REFERENCE_JSON.md`; `region.zones.sample.json` brought up to date (14 zones, `streams`, `audio`, `video`, `frame`); `tests/samples.py` |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.17: more readable lists: zones of the sample as a list in `docs/samples/README`, manual appendix (§ 13) as lists per version instead of a table |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.18: manual § 5.19 to 5.21: dense bullets split into sub-lists; several-stream radio tried on a phone |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.19: README (FR and EN): radio, music, video and floating-window link zones added to the feature list and to the Zones section |
| 18/11/2026 |  | after 1.12.0 | Batch 1.12.20: fix: the B key (and Enter, Esc) did nothing when the chat input had been left open without focus (message sent, then a click on the scene) |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.21: one sound source at a time (radio, music, video screen sound, floating window), Video line and mute button in the Sound window, N key |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.22: fixes of 1.12.21: a screen with sound goes ahead of the radio and the music; the line and the stream choice stay displayed; visible mute button; only a YouTube window silences the sound, the radio included |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.23: fix: the YouTube player of the window starts by itself and handles its playlist as before (`enablejsapi` removed); mute button distinct from the volume |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.24: fix: the YouTube player of the floating window no longer keeps the keyboard (E and walking respond) |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.25: the source nearest in metres speaks; approaching a screen with sound clears the priority left to the radio after a gesture (box, stream) |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.26: cover (`poster`) and link (`link`) of radio and music zones, shown in the Sound window |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.27: `oar2glb.py`: convoar names ending with a lone backslash repaired (the `.gltf` was invalid), damaged OAR (truncated or corrupt archive) reported by a clear message, no trace |
| 19/11/2026 |  | after 1.12.0 | Batch 1.12.28: effect suggestions (light rendering, reflections): blinking icon instead of the bubble, "Effect suggestions" choice in Settings |
| 20/11/2026 |  | after 1.12.0 | Batch 1.12.29: private messages, server: `dm` message (`self` echo, `dmerr` errors), `k` key, `--no-dm` option, walkers only, text never kept or logged |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.30: private messages, page: one floating window per correspondent, Ignore, Save, `/mp`, `/ignore`, `/unignore`; `k` key in the server's public data |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.31: private messages: click on the avatar or its name with a confirmation question; click on a name in a line replayed from the history, found by its name |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.32: documents: histories put back in batch order, manual annex (§ 13) and § 10.27 (private messages, server side), README, overview, index, guide, procedures and CONVERT_OARS.md up to date for batches 1.12.16 to 1.12.31, two outdated statements corrected (manual § 5.20 and § 7.25) |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.33: documents: full check of the documents against the code (zones, options, cross-references, configuration keys, labels, keys, server defaults); corrected: layout file (Sound window, `glb2html_sound*` and `glb2html_padPos` keys, `REFERENCE_JSON.md` § 11.9) and list of the keys kept in the browser (manual § 7.66) |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.34: an `image` zone with `link` accepts `frame: true`: the board opens its link (for example a YouTube video) in the floating window instead of a new tab, and keeps its `trigger` (`"enter"`: walking in front); boxes in the editor, `lien_image.py` and `zone_frame.py` adapted |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.35: unified zone format (no more `type` or `target`: what is shown and what happens, `arrival`, `posterLink`), written everywhere (viewer, `glb2html.py`), old format still read, messages for ignored keys and combinations not possible yet, `glb2html.py --convert-zones`; a picture hung high can be reached (height counted from its edges); samples, packages and documents in the new format; new test `zones_unifiees.py` |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.36: end of the unified zones: a picture (`image`) combines with `portal`, `ha`, `radio` or `music` (fires on approach with `radius` and `trigger`), the picture is the default cover; `--convert-zones` documented for creators; `zones_unifiees.py` extended |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.38: `pos` key `[x, y, z]` for a zone position (like `target` in `config.json`), "[x, y, z]" format in "Copy my position", messages for a duplicated or invalid `pos`; tests `zones_unifiees.py` and `v36.py` extended |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.39: `model` zone: a separate `.glb` file (`model`, `scale`, `pitch`, `roll`, `solid`), alone (decoration) or carrying an action, loading on demand (`--model-lazy`, `modelLazy`, 150 m by default, 16 models at most), "3D model" type in the viewer; `zone_model.py` |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.40: the model of a radio or of music is clickable (it opened nothing); `zone_model.py` extended |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.41: cone `false` by default in the unified format (`"cone": true` turns it on), the old format keeps its behavior; `zones_unifiees.py` extended, zones sample: `cone: true` on the portals and the radio |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.42: actions on `video` screens: `link` (clickable title in the bar under the screen), `portal` and `ha` (on approach, `actionRadius` key); `radio` and `music` stay refused; "Screen action" menu in the viewer; `zones_unifiees.py`, `zone_video_liste.py` extended, `editeur_video_action.py` new |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.43: the video tests find ffmpeg (PATH, otherwise `tests/ffmpeg.chemin.txt`), `ffmpeg_chemin.py` helper |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.44: documents of batches 1.12.39 to 1.12.43: `REFERENCE_JSON.md` § 11.4 (keys `model`, `scale`, `pitch`, `roll`, `solid`, `actionRadius`, `modelLazy`, cone), manual § 5.21, § 5.23 (new), § 7.17 and appendix, `PROCEDURES.md`, `SIMPLE_PROCEDURES.md` § 17 and § 18, `DEVELOPMENT.md`, index; zones sample with 17 zones (`screen-link`, `screen-portal`) and samples README; `samples.py` |
| 21/11/2026 |  | after 1.12.0 | Batch 1.12.45: `verif_trad` at 0 errors: `/mp`, `/ignore`, `/unignore` commands of the English manual written like the French one, `NOM.zones.json` in `SIMPLE_PROCEDURES.md`; documents only |
| 21/11/2026 |  | 1.13.0 | Release 1.13.0: `VERSION` 1.13.0; `CHANGELOG.fr.md` and `CHANGELOG.md`; gathers batches 1.12.1 to 1.12.45 (link zones in a floating window, video screens, one sound at a time, private messages, unified zones, `model` zone); manual title, overview |
| 22/11/2026 |  | after 1.13.0 | Batch 1.13.2: the bubble of a radio gives the stream name (the one playing, otherwise the first) instead of the address: `core.js` (`castTipSub`, `castTipIdx` hook), `template.html` (`RADIO.idxOf`), `bulle_radio` test |
| 22/11/2026 |  | after 1.13.0 | Batch 1.13.3: the stream chosen on a radio is remembered per zone (coming back into the zone, reload, next visit): `template.html` (`pickIdx`, `pickSave`), `glb2html_radio_` key, `radio_memoire` test |
| 22/11/2026 |  | after 1.13.0 | Batch 1.13.4: documents of batches 1.13.2 and 1.13.3 (manual § 5.19, § 7.13, § 7.66 and appendix § 13, histories) |
| 22/11/2026 |  | after 1.13.0 | Batch 1.13.5: zone name by language (`labels`) and video title in the bubble of a YouTube link (`linkTitle`, option `--link-titles`); batch 1.13.6: their documents (`REFERENCE_JSON.md` § 11.4, manual, appendix § 13, histories) |
| 23/11/2026 |  | after 1.13.0 | Batch 1.13.7: first image of the video screens in view (paused, with the right proportions) and click out of range to start them, without sound; batch 1.13.8: their documents (manual § 5.21, `REFERENCE_JSON.md` § 11.4, appendix § 13, histories) |
| 24/11/2026 |  | after 1.13.0 | Batch 1.13.9: README: separately placed 3D models, picture combinable with portal, radio, music or command, mini player; documents only |
| 24/11/2026 |  | after 1.13.0 | Batch 1.13.10: README: the demo has five regions; manual § 5.21: mkv tried in Firefox; documents only |
| 24/11/2026 |  | after 1.13.0 | Batch 1.13.11: viewer editor: "displayed name" per language (`labels`) and "link title" (`linkTitle`) fields |
| 24/11/2026 |  | after 1.13.0 | Batch 1.13.13: `glb2html.py`: old `NOM.zones.json` / `NOM.config.json` kept as `.bak`; the region's zones file given as source is never rewritten; variant of procedure § 18 rewritten |
| 24/11/2026 |  | after 1.13.0 | Batch 1.13.12: viewer: the model of a `model` zone is read from the picked region folder (like pictures); `glb2html.py` procedure to place a model |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.14: presence server: voice, part one (`rtc` message, speaker mode by the room key, `--no-voice`, `--ice`) |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.15: page: "Voice" button and window, WebRTC links, spatial sound, X key, speaker mode, "Give the floor" |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.16: documents: voice (manual § 7.67 and § 10.28, procedure 6.11, README; the IP is seen by linked visitors); documents only |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.17: documents: `visits-key ROOM` identical in both languages; documents only |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.18: voice: in every pair of visitors, the last to arrive is now heard by the first (his voice was not sent) |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.19: voice: audience mute in speaker mode (server: `mute`; page: checkbox, microphone closed, only the speaker's voice) |
| 27/11/2026 |  | after 1.13.0 | Batch 1.13.20: documents: audience mute, explanation of batch 1.13.18; documents only |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.21: voice: microphones muted during a live DJ within range of the radio zone (server: `--live`, `--live-every`, `live` message; page: microphone closed); console: `orateurs`, `orateur`, `muet` |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.22: documents: microphones muted during a live DJ and the speaker and mute console commands (manual § 7.67, § 10.28 and § 10.29, procedures 5 and 11, README); documents only |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.23: help (H): "Voice" group (Voice button, X key, muted microphone); test in `tests/voix_page.py` |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.24: moderation from the page: "Moderation" window (kick, ban, unban with the room key), server: `mod` message, `--no-mod`, per-room bans; tests `tests/presence_mod.py` and `tests/mod_page.py`; manual § 7.68 and § 10.30, procedures 5, creators |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.25: documents: setup of moderation from the page (manual § 10.30), `room` field of `presence_bans.json` (reference and example), README, simple procedures; documents only |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.26: Voice window: "Talk" button black with "Open microphone continuously", explanatory tooltips, speaker designation explained in the window |
| 28/11/2026 |  | after 1.13.0 | Batch 1.13.27: Voice window: the X key unticks the continuous microphone, key field created once and masked by CSS, Voice and Moderation windows no longer overlap |
| 30/11/2026 |  | after 1.13.0 | Batch 1.13.28: GitHub Actions continuous integration (`.github/workflows/ci.yml`: blocking fast job, non-blocking browser job) |
| 30/11/2026 |  | after 1.13.0 | Batch 1.13.29: viewer: `modelLazy` (`--model-lazy`) forgotten since 1.12.39, the exported script crashed on `MODEL_LAZY` |
| 30/11/2026 |  | after 1.13.0 | Batch 1.13.30: tests only: three outdated tests fixed (`samples`, `v36_lang`, `v37`) |
| 30/11/2026 |  | after 1.13.0 | Batch 1.13.31: `--scan-sites`: two configs with the same room are reported and left alone (text `py.glb2html.scan.dup`) |
| 30/11/2026 |  | after 1.13.0 | Batch 1.13.32: CI: `v33` reads `waiting` in the same call as the walk, browser job timeout raised to 600 s |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.33: `tests/i18n.py`: a language other than French and English may be incomplete |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.34: interface in Italian (`src/i18n/it.json`, 1164 keys, translation not proofread) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.35: documents of the Italian batch (manual § 7.49 to 7.51, README, overview); documents only |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.36: interface in German (`src/i18n/de.json`, 1164 keys, translation not proofread) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.37: interface in Spanish (`src/i18n/es.json`, 1164 keys, translation not proofread) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.38: documents: manual § 7.67 (X key, tooltips), § 9.10 (shared rooms), § 5.23 (viewer slider), `DEVELOPMENT.md` § 7 (CI), histories; documents only |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.39: manual cross-references: the "Voice" section becomes § 7.67 and "Moderation" § 7.68 (two sections were numbered 7.60), three dead references fixed, duplicate title in the study, new test `tests/renvois.py`; documents and a test |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.40: tests only: `v41` waits for the help window to fold for up to 3 s instead of a fixed 350 ms wait (failed on the CI runner, run #10) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.41: transparent PNG: the hidden colour of alpha-0 pixels is replaced by that of the neighbouring opaque pixels (no more coloured fringe around a cut-out); test `image_png_alpha` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.42: slideshow of an `image` zone (`imageFolder`, `tracks`, `every`, `fade`, `shuffle`) driven by the UTC clock: same image for every visitor; `--image-list`; `image_diaporama` test; `chat_replie` waits for the chat instead of a fixed pause |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.43: documents only: `MANUAL.md` § 5.24 (slideshow) and § 5.11 (transparent PNG), `REFERENCE_JSON.md` (`imageFolder`, `every`, `fade`, `shuffle`), `INDEX.md` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.44: CI: `concurrency` block in `ci.yml` (a new push cancels the running run of the same branch); `DEVELOPMENT.md` § 7 |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.45: tests only: the bubble in `bulle_radio`, `radio_memoire` and `zone_labels` waits to show up (5 s at most) instead of two hovers 150 ms apart (`bulle_radio` failed on the CI runner, run #18) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.46: a cover and a link per radio stream (3rd element of the stream `{ poster, link, frame }`), zone key `posterFrame`: the cover link opens in the floating window; test `radio_pochette` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.47: link address shown in the cover tooltip; run 20 tests made reliable (`bulle()` checks the zone, external "Permissions policy" message ignored) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.48: the Voice group of the help is rebuilt when voice becomes available (`voix_page` failure in run 21) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.49: a volume per radio stream (`gain` in the stream's 3rd element); test `radio_gain` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.50: button that folds the cover of the Sound window (remembered between sessions); test `radio_pochette` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.51: `tools/verif_radios.py` (checks the `--radios` file against radio zones, lines to add, `--ajouter`); fold button to the right of the cover; "Radio level" diagnostic line; test `verif_radios` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.52: the cover fold button moves to the left of the stream choice once folded; test `radio_pochette` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.53: `verif_radios.py` lists the `--radios` addresses no zone uses (`[EN TROP]`); test `verif_radios` |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.54: inline codes identical in FR and EN in the manual and `REFERENCE_JSON` (`verif_trad.py` at 0 errors) |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.55: CI: the browser job becomes blocking (`continue-on-error` removed from `ci.yml`); `DEVELOPMENT.md` § 7 |
| 01/12/2026 |  | after 1.13.0 | Batch 1.13.56: description of a radio stream (`desc`, 3rd element of the stream) to the right of the cover in the Sound window; `radio_desc` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.57: number of the stream being listened to in the Sound window title ("Radio (2/4)") and "01- " numbers in the stream lists; `radio_compte` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.58: the private message question keeps "Oui" and "Non" on the same line (`#mpAsk` width, grouped buttons); `mp_question` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.59: the tooltip of the Radio line is also on the stream lists; address of the stream being played (last line to the right of the cover) opens in the floating window, the page radio is silent meanwhile; `radio_flux_lien` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.60: a moderation click right after the automatic refresh is no longer lost (requests 0.4 s apart, refresh skips its turn); `mod_rate` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.61: `arbitrage_son` waits for the focus given back to the page instead of a fixed 1.5 s delay (tests only) |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.62: the "Nearby visitors" list of the Voice window shows the visitors actually within 30 m ("voice inactive" without a link) instead of saying "Nobody in range" next to an avatar; test `voix_proches` |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.63: the Radio and Music lines give the volume sent after the distance and range (`7 m / 20 m 80%`), with a tooltip on that part; test `zone_distance` extended |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.64: the percentage of the Radio and Music lines is the distance falloff (100% on the source); the level sent and its breakdown move to a 3-line tooltip; test `zone_distance` adapted |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.65: private voice between two visitors, at any distance (invitation, acceptance, end); the other voice links are closed meanwhile; test `voix_privee` (three browsers) |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.66: test `zone_apercu` adapted to the new text of the Radio and Music lines (red in job 36 since 1.13.63); nothing else changes (tests only) |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.67: a live DJ imposes his stream on the radio zone (stream list locked, the visitor's choice restored at the end); the server's `live` message carries the live streams (`urls`); tests `live_page` and `presence_live` |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.68: small pulsing parentheses above a speaking avatar and above a zone whose source is heard; `--pulse` / `--no-pulse` option; `pulse` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.69: five page strings (cover fold / unfold, stream in a window, radio level) translated into Italian, German and Spanish |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.70: the pulsing parentheses (and the editor labels) show in front of a transparent wall: second render pass; `pulse_mur` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.71: the pair of CHANGELOG files goes from 497 errors to 0 in `verif_trad`; three checker rules (release notes, `vNN` entries, `docs/en/`) |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.72: `verif_trad`: the README no longer gives an error (`CONVERT_OARS.md` added to the equivalences) |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.73: image and video panels up to 100 m wide and high (10 m and 6 m before); `zone_grand_panneau` test |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.74: three red tests back to green (`zone_video`: 100 m limits; `samples`: `pulse` key; `compress`: the index's `seconds` duration ignored) |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.75: package no. 3 `salle-concert` (concert hall, DJ console, 54 radios); `tests/paquets.py` for three packages |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.76: concert hall: section 11 of `readme.html` (picture names, model, radio streams and covers), visitors paragraph in `aide.html`; documents only |
| 02/12/2026 |  | after 1.13.0 | Batch 1.13.77: concert hall: "Country Radio" removed (asks for a login), 53 radios; documents only |
| 02/12/2026 |  | 1.14.0 | Release 1.14.0: `VERSION` 1.14.0; `CHANGELOG.fr.md` and `CHANGELOG.md`; gathers the batches 1.13.1 to 1.13.77 (voice between visitors, moderation from the page, a cover, link, description and volume per radio stream, slideshow, Italian, German and Spanish, the `salle-concert` package); manual title, overview |
| 02/12/2026 |  | after 1.14.0 | Batch 1.14.1: README: six regions in the demo, the concert hall, voice, slideshow, per-stream radio; documents only |
| 02/12/2026 |  | after 1.14.0 | Batch 1.14.2: `DEVELOPMENT.md` § 7, "Reading a run" line corrected (automatic cancellation by `concurrency`); documents only |
| 02/12/2026 |  | after 1.14.0 | Batch 1.14.3: the 1052 `py.*` tool messages translated into Italian, German, Spanish (`it.json`, `de.json`, `es.json`); translations not reviewed |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.4: a `#pos=` address pasted in the address bar of an open page moves the avatar (`hashchange` listener); test `pos_hash.py` |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.5: Radio / Music / Video volume slider tooltip (`page.sound.vol`) rewritten, translations en, it, de, es |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.6: threat model (`MODELE_DE_MENACE.md`, `THREAT_MODEL.md`); documents and `verif_trad.py` table |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.7: displayed content copyable by nature (threat model § 5, manual § 3.12); documents only |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.8: `--copyright` option (`oar2glb.py`, `glb2tiles.py`): rights notice in the `asset.copyright` field of the GLBs; test `copyright_glb.py` |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.9: brakes on copying the content documented (threat model § 8, untested nginx and Caddy examples); documents only |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.10: `--copyright` in the manual (option tables of `oar2glb.py` and `glb2tiles.py`, commands); documents only |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.11: threat model § 7, reporting channel (GitHub private reporting, Discord); documents only |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.12: track durations in `playlist.json` (`--audio-list`, `--no-durations`), read by the page; manual to come |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.13: presence server, shared playlist (`sync` message, start time per room and zone, room key); the page does not use it yet |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.14: the page plays the shared playlist (audio zones `sync` and `live`, position on the server clock, the live mutes the other sources of its zone, `audio_sync_page` test); the DJ cannot start it from the page yet |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.15: the DJ starts the live from the Voice window (Start / Pause / Stop), remote file `live: true`, music ducking while the speaker talks (`pause` / `resume` and `url` of the `sync` message, `presence_sync_dj` and `audio_dj_page` tests) |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.16: documents for the shared playlist and the DJ's live (manual § 5.20 and § 10.28, `REFERENCE_JSON`, "a live in three steps" procedure, index); no code change |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.17: DJ live with a remote file's fixed address (`live: "https://…"`), "Shared list" and "DJ live" fields in the viewer, `live_url_page` test |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.18: DJ control desk `tools/regie.py` (chains the tracks of a local folder as a zone's live, alternating dj-a / dj-b copy, `regie` test) |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.19: the control desk sets the DJ's live aside (`over`) and puts it back in pause (`restore`), `--remplacer` option |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.20: origin of the concert hall's theatre (package README, `THIRD-PARTY.md`), iPad trial in manual § 7.37 |
| 03/12/2026 |  | after 1.14.0 | Batch 1.14.21: 45 keys (shared playlist, DJ live, `py.*`) translated into it, de, es |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.22: merging of opaque elements (`--merge-static`, `mergeStatic` key) and the visitor's "Quality" box (high resolution, light rendering, merging), `fusion` test |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.23: time of chat messages ("Times" button, tooltip on hover) and resize handle of the chat block, `chat_heures` test |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.24: unchecking "Light rendering" no longer unchecks merging |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.25: the "Quality" box tooltips no longer stay open after a click |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.26: Voice window: the private voice and speaker mode explanations become tooltips |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.27: "Quality" box: the frames per second go on their own line |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.28: Voice window: "Give the floor" disabled for a visitor without voice |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.29: Voice button red, preceded by a dot, when the microphone is open |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.30: Settings no longer runs off the screen with the "Quality" box (`v42` test back to green) |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.31: Voice window: the floor list only offers the visitors who can be given it |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.32: room key kept per room (`glb2html_visits_`), "voice unknown", Moderation without constant refreshing, `--visits-keys-note` option |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.33: documents of batch 1.14.32 (manual § 7.67, § 7.68, § 10.3 and § 10.4) |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.34: avatar type choice (pin, humanoid, robot, soft animal; male or female), `av` field of the presence server, `avatars_serveur` and `avatars_page` tests |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.35: thumbnail of the chosen avatar, animal without a "mouth" |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.36: row of four thumbnails, chosen type marked by a thick frame and a star |
| 04/12/2026 |  | after 1.14.0 | Batch 1.14.37: documents of batches 1.14.34 to 1.14.36 (manual § 7.69, `PROCEDURES.md`, README) |
| 05/12/2026 |  | after 1.14.0 | Batch 1.14.38: late documents: histories, manual § 7.45 and § 7.67 (batches 1.14.24 to 1.14.30) |
| 05/12/2026 |  | 1.15.0 | Release 1.15.0: `VERSION` 1.15.0; `CHANGELOG.fr.md` and `CHANGELOG.md`; gathers the batches 1.14.1 to 1.14.38 (avatar shapes, shared playlist and DJ live, "Quality" box and merging of elements, chat times, refined voice, `--copyright`, threat model); manual title, overview |
| 05/12/2026 |  | 1.15.1 | Batch 1.15.1: `voix_proches` test back to green ("voice unknown" text of batch 1.14.32), tests only |
| 05/12/2026 |  | 1.15.2 | Batch 1.15.2: `chat_heures` (waits for the `#fade` layer) and `fusion` (list of drawn objects on failure) tests, tests only |
| 05/12/2026 |  | 1.15.3 | Batch 1.15.3: `fusion` test, record of every draw call in the same render as the counter (diagnostic), tests only |
| 05/12/2026 |  | 1.15.4 | Batch 1.15.4: `v33` test, completion server started with `--idle-walk 0` (clients that only send `hello` went silent after 3 minutes), tests only |
| 05/12/2026 |  | 1.15.5 | Batch 1.15.5: `fusion` test, each recorded draw call carries zone marker, screen position and camera (diagnostic), tests only |
| 05/12/2026 |  | 1.15.6 | Batch 1.15.6: `fusion` test, two page frames before counting draw calls (the landing circle only appears on the frame after `walkStop`), tests only |
| 05/12/2026 |  | 1.15.7 | Batch 1.15.7: `chat_heures` (`#fade` wait, file left out of the 1.15.2 commit), `mod_page` and `mod_rate` (wait for the Moderation button) tests, tests only |
| 05/12/2026 |  | 1.15.8 | Batch 1.15.8: `light` zone (spotlight: colour, intensity, range, angle, aim point; at most four, the nearest to the visitor; switched off by Light rendering) and `ambient` setting (`--ambient`), `zone_light` test |
| 06/12/2026 |  | 1.15.9 | Batch 1.15.9: "Spotlights" checkbox of the Quality box (only with `light` zones, off by default in light rendering), `zone_light` test |
| 06/12/2026 |  | 1.15.10 | Batch 1.15.10: placing and setting spotlights in the viewer (zone type, P key, click, card, range cone), `zone_light` test |
| 06/12/2026 |  | 1.15.11 | Batch 1.15.11: visible spotlight body (cylinder, size by intensity, T toggle with the portal markers), `zone_light` test |
| 06/12/2026 |  | 1.15.12 | Batch 1.15.12: dark grey spotlight bodies, "Spotlight bodies" checkbox in Settings (the T key no longer concerns them), `zone_light` test |
| 06/12/2026 |  | 1.15.13 | Batch 1.15.13: spotlight sweep (`sweep`, `speed`, `loop`: the aim point travels through `[x, y, z]` points, the source stays fixed; shared clock), `zone_light` test |
| 06/12/2026 |  | 1.15.14 | Batch 1.15.14: spotlight documents (manual § 5.25, JSON reference, index, examples); `tests/samples.py` fixed (had been failing since 1.15.8) |
| 06/12/2026 |            | 1.15.15 | Lot 1.15.15 : sculpted prims drawn upside down. |
| 06/12/2026 |            | 1.15.16 | Lot 1.15.16 : `U` key, pick up and move an object of the region. |
| 06/12/2026 |            | 1.15.17 | Lot 1.15.17 : rotating the carried object with the mouse wheel. |
| 06/12/2026 |            | 1.15.18 | Lot 1.15.18 : the picked-up object no longer jumps, wheel reversed. |
| 06/12/2026 |            | 1.15.19 | Lot 1.15.19 : driving an object with `J`. |
| 06/12/2026 |            | 1.15.20 | Lot 1.15.20 : driving, heading and camera fixed. |
| 06/12/2026 |            | 1.15.21 | Lot 1.15.21 : driving, mouse-free camera and tolerant aiming. |
| 06/12/2026 |            | 1.15.22 | Lot 1.15.22 : driving reworked with the object's real size, `Y` and front view. |
| 06/12/2026 |            | 1.15.23 | Lot 1.15.23 : objects whose parts share their vertices. |
| 06/12/2026 |            | 1.15.24 | Lot 1.15.24 : merging no longer copies shared vertex arrays. |
| 07/12/2026 |            | 1.15.25 | Lot 1.15.25 : Object flight with `U` : carried object pitches in travel direction, nose down on descent, nose up on climb, lands nose straight. |
| 07/12/2026 |            | 1.15.26 | Lot 1.15.26 : Object flight with `J` : same pitch at the wheel, held `PageUp` to take off and climb, `PageDown` to descend and land. |
| 07/12/2026 |            | 1.15.27 | Lot 1.15.27 : Help `H` : `U`, `J`, `Y` lines for object flight, `fr` / `en` texts. |
| 07/12/2026 |            | 1.15.28 | Lot 1.15.28 : Flight tests `U` / `J`, `Y` in 90° steps. |
| 07/12/2026 |            | 1.15.29 | Lot 1.15.29 : Avatar without server : colour and shape choice in Settings as soon as `C.walk` is true, even without `C.presenceUrl` ; test fixes. |
| 07/12/2026 |            | 1.15.30 | Lot 1.15.30 : Object presence, server : `obj` relay like `pos`, 0.04 s throttle, `obj_t` separate from `pos`. |
| 07/12/2026 |            | 1.15.31 | Lot 1.15.31 : Object presence, page : send carried object (90 ms, if moved), receive and place distant node. |
| 07/12/2026 |            | 1.15.32 | Lot 1.15.32 : Object lock : `objtake` / `objdrop`, « already held », release on idle / disconnect. |
| 07/12/2026 |            | 1.15.33 | Lot 1.15.33 : Projector sweep sync : same aim point for all visitors, shared clock. |
| 07/12/2026 |            | 1.15.34 | Lot 1.15.34 : Projector presence : `light` relay, on/off shared per projector. |
| 07/12/2026 |            | 1.15.35 | Lot 1.15.35 : Voice DJ in http : DJ section works without voice, wrong-key bubble. |
| 07/12/2026 |            | 1.15.36 | Lot 1.15.36 : Radio DJ without stream : cut / restore radio per `cast` zone. |
| 07/12/2026 |            | 1.15.37 | Lot 1.15.37 : DJ mute public mics + per-projector toggle. |
| 07/12/2026 |            | 1.15.38 | Lot 1.15.38 : DJ mute without speaker, without key if designated DJ. |
| 07/12/2026 |            | 1.15.39 | Lot 1.15.39 : DJ designation like speaker + DJ window, DJ visible only if DJ or creator. |
| 08/12/2026 |            | 1.15.40 | Lot 1.15.40 : review of lots 1.15.25 to 1.15.39o. |
| 08/12/2026 |            | 1.15.41 | Lot 1.15.41 : `--no-fly` forbids all flight except for the creator; texts of lots 1.15.25 to 1.15.39o. |
| 08/12/2026 |            | 1.15.42 | Lot 1.15.42 : DJ window: duplicate lines, height follows the content, radio as one button. |
| 08/12/2026 |            | 1.15.43 | Lot 1.15.43 : DJ window: buttons at the end of the line, the key stays with the creator. |
| 08/12/2026 |            | 1.15.44 | Lot 1.15.44 : shared video screens, started and stopped by the DJ. |
| 08/12/2026 |            | 1.15.45 | Lot 1.15.45 : control desk: the DJ window commands (spotlights, radios, shared lists, live, microphones). |
| 08/12/2026 |            | 1.15.46 | Lot 1.15.46 : DJ tutorial. |
| 08/12/2026 |            | 1.15.47 | Lot 1.15.47 : DJ tutorial in English. |
| 08/12/2026 |            | 1.15.48 | Lot 1.15.48 : DJ tutorial texts checked against the code. |
| 08/12/2026 |            | 1.15.49 | Lot 1.15.49 : the viewer warns when a duration could not be measured; texts of the list options. |
| 08/12/2026 |            | 1.15.50 | Lot 1.15.50 : DJ, shared screens and control desk documents checked against the code (manual, JSON reference, procedures, histories). |
| 08/12/2026 |            | 1.15.51 | Lot 1.15.51 : rule 30: "he", never "they", for a person in the English texts |
| 08/12/2026 |            | 1.15.52 | Lot 1.15.52 : Voice window without voice: a field to enter the room key |
| 08/12/2026 |            | 1.15.53 | Lot 1.15.53 : rule 30: "he", never "they", for a person (package pages) |
| 08/12/2026 |            | 1.15.54 | Lot 1.15.54 : DJ text translations (it, de, es) and fixes |
| 08/12/2026 |            | 1.15.55 | Lot 1.15.55 : DJ tutorial: the English code is the French code again |
| 08/12/2026 |            | 1.15.56 | Lot 1.15.56 : proofreading: `docs/fr/INDEX.md` and the English CHANGELOG entries of the DJ lots |
| 08/12/2026 |            | 1.15.57 | Lot 1.15.57 : proofreading: `README.fr.md` and `README.md` against the code |
| 08/12/2026 |            | 1.15.58 | Lot 1.15.58 : proofreading: manual § 5.25 and § 7.70 against the code |
| 08/12/2026 |            | 1.15.59 | Lot 1.15.59 : proofreading: `readme.html` of the packages against the code |
| 08/12/2026 |            | 1.15.60 | Lot 1.15.60 : proofreading: high resolution is "at least" four times heavier |
| 08/12/2026 |            | 1.15.61 | Lot 1.15.61 : proofreading: length of a ban from the page |
| 08/12/2026 |            | 1.15.62 | Lot 1.15.62 : proofreading: the "empty zone" message also names `light` |
| 08/12/2026 |            | 1.15.63 | Lot 1.15.63 : proofreading: audience mute needs a speaker or a DJ |
| 08/12/2026 |            | 1.15.64 | Lot 1.15.64 : proofreading: `REFERENCE_JSON.md`, a spotlight has no radius, no name and no cone |
| 08/12/2026 |            | 1.15.65 | Lot 1.15.65 : the foliage transparency threshold is limited to 0..0.5 |
| 08/12/2026 |            | 1.15.66 | Lot 1.15.66 : proofreading: `regions.json` limits, test count, three zips, overview, stale line numbers |
| 08/12/2026 |            | 1.15.67 | Lot 1.15.67 : proofreading: wrong cross-references to the procedures |
| 08/12/2026 |            | 1.15.68 | Lot 1.15.68 : proofreading: the history is completed with lots 1.15.51 to 1.15.67 |
| 09/12/2026 |            | 1.15.69 | Lot 1.15.69 : rule 30: last "their" for a person |
| 09/12/2026 |            | 1.15.70 | Lot 1.15.70 : spotlight groups (`group` key), turned on and off at once by the DJ |
| 09/12/2026 |            | 1.15.71 | Lot 1.15.71 : control desk: spotlights by group (`light @GROUPE`) or by list (`light Z1,Z2`), `--zones` option |
| 09/12/2026 |            | 1.15.72 | Lot 1.15.72 : DJ scenes: one button plays a sequence of commands (`NOM.scenes.json`) |
| 09/12/2026 |            | 1.15.73 | Lot 1.15.73 : documents: quick start of the DJ tutorial, groups, scenes, control desk, reference, scenes sample |
| 09/12/2026 |            | 1.15.74 | Lot 1.15.74 : README and overview: DJ, groups, scenes |
| 09/12/2026 |            | 1.15.75 | Lot 1.15.75 : `oar2glb.py --diag` lists the OAR's lights and projectors |
| 09/12/2026 |            | 1.15.76 | Lot 1.15.76 : `regions_a_refaire.py --lumieres`: regions whose OAR has lights |
| 09/12/2026 |            | 1.15.77 | Lot 1.15.77 : sculpts flipped in the frame of their texture (palm leaves with a rotated texture), marker `sculptUV` |
| 09/12/2026 |            | 1.15.78 | Lot 1.15.78 : `glb2tiles.py` copies the sculpt marker; `regions_a_refaire.py` reads it in `NOM.tiles.json`, the overview or the GLB |
| 09/12/2026 |            | 1.15.79 | Lot 1.15.79 : `regions_a_refaire.py` with the OAR folder only: report without GLB or site |
| 09/12/2026 |            | 1.15.80 | Lot 1.15.80 : `regions_a_refaire.py`: commands with the tools folder (`--outils`) |
| 09/12/2026 |            | 1.15.81 | Lot 1.15.81 : `oar2glb.py` writes `X.lights.json`; `oars2site.py` carries it into the site |
| 09/12/2026 |            | 1.15.82 | Lot 1.15.82 : convoar safeguards (`oar2glb.py --check-convoar`, `oars2site.py` stops); `regions_a_refaire.py --lancer` |
| 09/12/2026 |            | 1.15.83 | Lot 1.15.83 : documents: sculpts, lights, `NOM.lights.json`, `regions_a_refaire.py` |
| 09/12/2026 |            | 1.15.84 | Lot 1.15.84 : `glb-stats.py --metal`: materials counted for metallic reflections |
| 09/12/2026 |            | 1.15.85 | Lot 1.15.85 : OAR lights in the page (`NOM.lights.json`), `@os` switch for the creator and the DJ |
| 10/12/2026 |            | 1.15.86 | Lot 1.15.86 : OAR lights: OpenSim decay (`falloff`) |
| 10/12/2026 |            | 1.15.87 | Lot 1.15.87 : night: Night box, `--night`, night imposed by the creator or the DJ |
| 10/12/2026 |            | 1.15.88 | Lot 1.15.88 : OAR lights: the luminous face glows while the light is on |
| 10/12/2026 |            | 1.15.89 | Lot 1.15.89 : tests: Chromium in software rendering (`--use-angle=swiftshader`), lost WebGL context reported |
| 10/12/2026 |            | 1.15.90 | Lot 1.15.90 : `oar2glb.py --lights-only`; `regions_a_refaire.py --lumieres` |
| 10/12/2026 |            | 1.15.91 | Lot 1.15.91 : `regions_a_refaire.py`: damaged OAR marked ILLISIBLE instead of stopping the tool |
| 10/12/2026 |            | 1.15.92 | Lot 1.15.92 : "Visitors" window: locate and join another visitor |
| 10/12/2026 |            | 1.15.93 | Lot 1.15.93 : arrival on an occupied spot: in front of the occupant, face to face |
| 10/12/2026 |            | 1.15.94 | Lot 1.15.94 : OAR objects with characters not allowed in XML read again instead of skipped |
| 10/12/2026 |            | 1.15.95 | Lot 1.15.95 : "Visitors" window in overview: distance from the view centre, column visible from afar |
| 10/12/2026 |            | 1.15.96 | Lot 1.15.96 : documents: "Visitors" window (manual § 7.71), face-to-face arrival (§ 7.20), history 1.15.84 to 1.15.96 |
| 10/12/2026 |            | 1.15.97 | Lot 1.15.97 : `v34` and `zone_light` tests made reliable |
| 10/12/2026 |            | 1.15.98 | Lot 1.15.98 : documents: the OAR's lights in the page (manual § 5.26), night (§ 5.27), `--lights-only`, `regions_a_refaire.py --lumieres`, characters not allowed in XML |
| 10/12/2026 |            | 1.15.99 | Lot 1.15.99 : "OpenSim lights" slider in Settings (strength of the OAR's lights) |
| 10/12/2026 |            | 1.15.100 | Lot 1.15.100 : fullbright objects without a light drawn unlit (`bright` key of `NOM.lights.json`) |
| 10/12/2026 |            | 1.15.101 | Lot 1.15.101 : "Lights" box (formerly "Spotlights"); it and `@os` also turn off the fullbright objects |
| 10/12/2026 |            | 1.15.102 | Lot 1.15.102 : readable option help (`REFERENCE_OPTIONS.md`, graphical launcher) |
| 10/12/2026 |            | 1.15.103 | Lot 1.15.103 : documents: strength of the OAR's lights, fullbright objects (manual § 5.26), Lights box (§ 5.25, § 7.45), `bright` key |
| 10/12/2026 |            | 1.15.104 | Lot 1.15.104 : `oarLight` key of `NOM.config.json` (`--oar-light`): starting strength of the OAR's lights |
| 10/12/2026 |            | 1.15.105 | Lot 1.15.105 : tiled region: glow of the objects that carry an OAR light, and fullbright objects |
| 10/12/2026 |            | 1.15.106 | Lot 1.15.106 : documents: starting strength `--oar-light` and the OAR's lights in tiles (manual § 5.26, `REFERENCE_JSON.md` § 11.3 and § 11.13) |
| 10/12/2026 |            | 1.15.107 | Lot 1.15.107 : overview of the tiles: a glowing dot for each OAR light and each fullbright object |
| 10/12/2026 |            | 1.15.108 | Lot 1.15.108 : stop ignoring a visitor (click on him, Restore button of the "Visitors" window), chat commands in the help (H) |
| 10/12/2026 |            | 1.15.109 | Lot 1.15.109 : answers of `/ignore`, `/unignore` and `/mp` also in the chat, top message shown 6 s, "Chat unavailable: offline" line repaired |
| 10/12/2026 |            | 1.15.110 | Lot 1.15.110 : documents of batches 1.15.108 and 1.15.109 (manual § 7.25, § 7.71 and appendix, `INDEX.md`, overview) |
| 10/12/2026 |            | 1.15.111 | Lot 1.15.111 : `modulaire` test red, a comment in `core.js` contained the name of the test region |
| 10/12/2026 |            | 1.15.112 | Lot 1.15.112 : menu of the click on an object (Pick up, Drive, Go closer, Put down, Get off, size of the object) |
| 11/12/2026 |            | 1.15.113 | Lot 1.15.113 : tiled region: take, drop and drive an object (U, J and click menu), spread objects included |
| 11/12/2026 |            | 1.15.114 | Lot 1.15.114 : carried object (U) stable in third person |
| 11/12/2026 |            | 1.15.115 | Lot 1.15.115 : documents of batches 1.15.111 to 1.15.114 (manual § 7.70 and appendix, procedures § 10, `INDEX.md`, overview) |
| 11/12/2026 |            | 1.15.116 | Batch 1.15.116: `oar2glb.py` removes convoar's empty meshes (GLB refused by the page and by Blender) |
| 11/12/2026 |            | 1.15.117 | Batch 1.15.117: `oar2glb.py` removes an object part at an absurd position (region invisible in the page) |
| 11/12/2026 |            | 1.15.118 | Batch 1.15.118: tests `prendre_objet` and `conduire_objet`, pitch measured with the key still held |
| 12/12/2026 |            | 1.15.119 | Batches 1.15.119 to 1.15.125: Export button of the click bubble (object alone): no `GLTFExporter.js`, orientation, PNG textures, `alphaMode`, invisible meshes skipped, shared vertices, box recentred |
| 13/12/2026 |            | 1.15.126 | Batches 1.15.126 to 1.15.129: precise movement of a taken object (1 cm steps, **Ctrl**), visit-only delete, **Element** mode |
| 13/12/2026 |            | 1.15.130 | Batches 1.15.130 to 1.15.138: Export region with the changes, `Creator` in `NOM.config.json` (red dot), modified-tile indicator and Export tile, export without duplicates or lost textures (multi-material, `emissiveMap`) |
| 14/12/2026 |            | 1.15.139 | Batches 1.15.139 to 1.15.163: Import GLB (a single object, pivot, orientation), Flip / Pitch; several attempts were undone (1.15.157) |
| 14/12/2026 |            | 1.15.164 | Batches 1.15.164 to 1.15.178: attempts at a pad and a menu (several failed, undone by 1.15.166 and 1.15.171), Delete then Restore menu (1.15.172 and 1.15.173) |
| 15/12/2026 |            | 1.15.179 | Batches 1.15.179 and 1.15.180: `carryName` restored (no more "carryName is not defined"), Ctrl+C copies the help again |
| 15/12/2026 |            | 1.15.181 | Batch 1.15.181: **U** = free movement with a pad, **Ctrl**: 1 cm and 1°, pad opened at import |
| 15/12/2026 |            | 1.15.182 | Batch 1.15.182: pitch on the pad; the wheel stays with the camera; free camera: **Alt** + drag around the object |
| 15/12/2026 |            | 1.15.183 | Batch 1.15.183: roll on the pad (15° or 1°), the third axis |
| 15/12/2026 |            | 1.15.184 | Batch 1.15.184: Make ghost / Make solid; in tiles, an imported GLB is no longer lost with its tile |
| 15/12/2026 |            | 1.15.185 | Batch 1.15.185: Export (object alone) keeps orientation and scale, centred, normals of length 1 |
| 15/12/2026 |            | 1.15.186 | Batch 1.15.186: in tiles, an imported GLB is solid where it is put |
| 15/12/2026 |            | 1.15.187 | Batch 1.15.187: Export tile works again (circular clone of `importedRoot`); Export all hidden in tiles |
| 15/12/2026 |            | 1.15.188 | Batch 1.15.188: Export tile corrects the original GLB (21.4 MB instead of 36 MB, hierarchy and images kept) |
| 15/12/2026 |            | 1.15.189 | Batch 1.15.189: Export region corrects the original GLB (12 MB instead of 31.7 MB), ghost state kept in the export, "Export region" button shown after a change, "Export in progress..." |
| 15/12/2026 |            | 1.15.190 | Batch 1.15.190: documents of batches 1.15.116 to 1.15.189 (manual § 3.4, § 7.70, § 7.72, § 7.73 and appendix, procedures § 10 and § 14, `INDEX.md`, overview, `REFERENCE_JSON.md`) |
| 15/12/2026 |            | 1.15.191 | Batch 1.15.191 : documents, example file names identical in FR and EN |
| 15/12/2026 |            | 1.15.192 | Batch 1.15.192 : tiles: a replaced tile file is no longer served from the browser's old copy |
| 15/12/2026 |            | 1.15.193 | Batch 1.15.193 : oar2glb: sculpt plants snapped onto their texture |
| 16/12/2026 |            | 1.15.194 | Batch 1.15.194 : a reconverted tile of the same size is copied into the site |
| 16/12/2026 |            | 1.15.195 | Batch 1.15.195 : deleted objects: the click goes through, no Export, "Deleted (n)" list |
| 16/12/2026 |            | 1.15.196 | Batch 1.15.196 : "Deleted (n)" list: Go closer per row |
| 16/12/2026 |            | 1.15.197 | Batch 1.15.197 : oars2site: `--tiles-arg` option (for example `--exclude` to leave out delivery boxes) |
| 16/12/2026 |            | 1.15.198 | Batch 1.15.198 : oar2glb: plants of "repeat 0" sculpts are snapped too |
| 16/12/2026 |            | 1.15.199 | Batch 1.15.199 : documents: sculpt plants, Go closer from the deleted list, 1.15.198 entry corrected |
| 16/12/2026 |            | 1.15.200 | Batch 1.15.200 : `--no-export` / `--allow-export`: Export button hidden from visitors |
| 16/12/2026 |            | 1.15.201 | Batch 1.15.201 : `tools/renommer_region.py`: rename a region or a group of regions of a Sites tree |
| 16/12/2026 |            | 1.15.202 | Batch 1.15.202 : hard-coded French texts moved to the language files; CHANGELOG pair put right |
| 16/12/2026 |            | 1.15.203 | Batch 1.15.203 : histories up to date: batches 1.15.191 to 1.15.202 |
| 16/12/2026 |            | 1.15.204 | Batch 1.15.204 : dead code: conditions guarded by `typeof` on names that do not exist |
| 16/12/2026 |            | 1.15.205 | Batch 1.15.205 : `carryMoveBy` removed |
| 16/12/2026 |            | 1.15.206 | Batch 1.15.206 : move pad: Enlarge / Shrink buttons, title "Place" |
| 16/12/2026 |            | 1.15.207 | Batch 1.15.207 : fix: the page buttons no longer followed entering walk mode (since 1.15.195) |
| 16/12/2026 |            | 1.15.208 | Batch 1.15.208 : the "Place" window can be moved |
| 16/12/2026 |            | 1.15.209 | Batch 1.15.209 : fix: creator recognised by the room key, 100 m limit lifted |
| 16/12/2026 |            | 1.15.210 | Batch 1.15.210 : fix: the tooltip of the red "Creator" dot is shown |
| 16/12/2026 |            | 1.15.211 | Batch 1.15.211 : "Place" window: "Reset to origin" button |
| 16/12/2026 |            | 1.15.212 | Batch 1.15.212 : `renommer_region.py` in French and English |
| 16/12/2026 |            | 1.15.213 | Batch 1.15.213 : fix: the graphical launcher treats `--no-export` and `--allow-export` as tick boxes |
| 16/12/2026 |            | 1.15.214 | Batch 1.15.214 : fix: graphical launcher, one row per option even when two options set the same variable |
| 16/12/2026 |            | 1.15.215 | Batch 1.15.215 : `ou_est`, `verif_radios` and `config_regions` in French and English |
| 16/12/2026 |            | 1.15.216 | Batch 1.15.216 : test fix: tool output read as UTF-8 on Windows |
| 16/12/2026 |            | 1.15.217 | Batch 1.15.217 : the graphical launcher offers five more tools |
| 16/12/2026 |            | 1.15.218 | Batch 1.15.218 : `PROCEDURES_SIMPLES` § 3 rewritten for the repository tool; histories and `REPRISE.md` up to date |
| 16/12/2026 |            | 1.15.219 | Batch 1.15.219 : `renommer_region` also renames the `site` folder of an example package (flat site); `tests/renommer_plat.py` |
| 16/12/2026 |            | 1.15.220 | Batch 1.15.220 : fix: the example packages' rename scripts also rename the "About" text (NAME.about.*.txt) |
| 17/12/2026 |            | 1.15.221 | Batch 1.15.221 : flames and other frame animations: one single frame at the texture's native size |
| 17/12/2026 |            | 1.15.222 | Batch 1.15.222 : fix: the "prim UUID" shortcut of `oar2glb` no longer depends on the language |
| 17/12/2026 |            | 1.15.223 | Batch 1.15.223 : flames played by the page: `--anim-play` keeps the sheet and the page animates it like OpenSim |
| 17/12/2026 |            | 1.15.224 | Batch 1.15.224 : flames: animated prims found by position, one animation per shared material |
| 17/12/2026 |            | 1.15.225 | Batch 1.15.225 : fix for 1.15.224: the region no longer displayed |
| 17/12/2026 |            | 1.15.226 | Batch 1.15.226 : diagnostics: the log shows the neighbouring nodes of an animated prim without a node |
| 17/12/2026 |            | 1.15.227 | Batch 1.15.227 : fix: the torches' "Fire Prim" are found (trailing space of the name) |
| 17/12/2026 |            | 1.15.228 | Batch 1.15.228 : fix: flames with a vertical texture offset (fire pit, candle) |
| 17/12/2026 |            | 1.15.229 | Batch 1.15.229 : music zones in random order, with silences, by day or by night (`shuffle`, `gap`, `when`) |
| 17/12/2026 |            | 1.15.230 | Batch 1.15.230 : real region names in the world map; `noms_regions.py` tool |
| 17/12/2026 |            | 1.15.231 | Batch 1.15.231 : ambient sounds of OARs converted into music zones |
| 17/12/2026 |            | 1.15.232 | Batch 1.15.232 : radio / music / video choice per region, metallic reflections for the whole site |
| 17/12/2026 |            | 1.15.233 | Batch 1.15.233 : light rendering: answer and settings for the whole site |
| 17/12/2026 |            | 1.15.234 | Batch 1.15.234 : ambient sounds: up to 3 at once, under the music without cutting it |
| 17/12/2026 |            | 1.15.235 | Batch 1.15.235 : flickering flame lights |
| 17/12/2026 |            | 1.15.236 | Batch 1.15.236 : sculpts: texture placed like the viewer |
| 17/12/2026 |            | 1.15.237 | Batch 1.15.237 : sculpts rebuilt like the viewer (shape and texture) |
| 17/12/2026 |            | 1.15.238 | Batch 1.15.238 : spinning objects (`AngularVelocity`, `extras.spin` key) |
| 17/12/2026 |            | 1.15.239 | Batch 1.15.239 : "OpenSim animations" boxes in Settings |
| 17/12/2026 |            | 1.15.240 | Batch 1.15.240 : OAR particles: conversion (`NOM.particles.json`) |
| 17/12/2026 |            | 1.15.241 | Batch 1.15.241 : phantom parts and continuous texture animations from OARs |
| 17/12/2026 |            | 1.15.242 | Batch 1.15.242 : `Creator` is worth the room key, with or without a presence server |
| 17/12/2026 |            | 1.15.243 | Batch 1.15.243 : OAR particles displayed in the page |
| 18/12/2026 |            | 1.15.244 | Batch 1.15.244 : particles: nearby sources out of view, bursts up to 256 |
| 18/12/2026 |            | 1.15.245 | Batch 1.15.245 : OAR lights: adjustable number (`oarMaxLights`) |
| 18/12/2026 |            | 1.15.246 | Batch 1.15.246 : objects shared between visitors, `--no-edit-objects` |
| 18/12/2026 |            | 1.15.247 | Batch 1.15.247 : driving has its own flag (`noDrive`), higher import limits |
| 18/12/2026 |            | 1.15.248 | Batch 1.15.248 : documents: histories, `CONVERTIR_OARS` § 3 and § 11, manual § 3.4, § 7.70 and appendix up to date |
| 18/12/2026 |            | 1.15.249 | Batch 1.15.249 : "Deleted (n)" button in the phone menu |
| 18/12/2026 |            | 1.15.250 | Batch 1.15.250 : the "Deleted" list sees objects deleted before arrival |
| 18/12/2026 |            | 1.15.251 | Batch 1.15.251 : collisions of objects dropped or imported for other visitors, original name of imports |
| 18/12/2026 |            | 1.15.252 | Batch 1.15.252 : a newcomer gets the imported GLBs |
| 18/12/2026 |            | 1.15.253 | Batch 1.15.253 : received imports solid in tiles mode, "Deleted objects" line of the diagnostic |
| 18/12/2026 |            | 1.15.254 | Batch 1.15.254 : tile export: imports received with no remembered tile placed by position |
| 18/12/2026 |            | 1.15.255 | Batch 1.15.255 : "Keep" box and "Modified (n)" button, shared ghosts |
| 18/12/2026 |            | 1.15.256 | Batch 1.15.256 : "Export modified tiles" (one zip), counts in the tile export message |
| 18/12/2026 |            | 1.15.257 | Batch 1.15.257 : documents: manual § 7.35, § 7.72 to § 7.74, § 10.31 and appendix, procedures § 10 and § 14, histories |
| 18/12/2026 |            | 1.15.258 | Batch 1.15.258 : "Delete" button (without "(visit)"), help of `--objects-dir` up to date |
| 22/12/2026 |            | 1.15.259 | Batch 1.15.259 : flexible prims: walk-through, settings in the GLB (`extras.flexi`) |
| 22/12/2026 |            | 1.15.260 | Batch 1.15.260 : Restore no longer freezes the page in a large region |
| 22/12/2026 |            | 1.15.261 | Batch 1.15.261 : flexible prims bent by the page (hair, leaves, flags), box in Settings |
| 22/12/2026 |            | 1.15.262 | Batch 1.15.262 : Make solid, even an object that is walk-through from the start; choice shared, kept and written in the exports (`extras.solid`); region export: right object deleted or moved |
| 22/12/2026 |            | 1.15.263 | Batch 1.15.263 : floating texts of OARs (`llSetText`, key `extras.texts`), box in Settings |
| 22/12/2026 |            | 1.15.264 | Batch 1.15.264 : faster OAR conversion (search of the nodes) |
| 22/12/2026 |            | 1.15.265 | Batch 1.15.265 : room key typed after arriving: the server is told, changes kept |
| 22/12/2026 |            | 1.15.266 | Batch 1.15.266 : "Modified" list: Keep all / Keep none, movable and resizable |
| 22/12/2026 |            | 1.15.267 | Batch 1.15.267 : a luminous face keeps its texture (black street lamps turned white) |
| 22/12/2026 |            | 1.15.268 | Batch 1.15.268 : globes and bulbs lit; ten OpenSim lights by default, slider in Settings (1 to 20) |
| 22/12/2026 |            | 1.15.269 | Batch 1.15.269 : programmed movements of OARs (`llSetKeyframedMotion`, `extras.kfm` key): pumps, drones, shuttles |
| 22/12/2026 |            | 1.15.270 | Batch 1.15.270 : objects with a programmed movement: the solid follows the movement |
| 22/12/2026 |            | 1.15.271 | Batch 1.15.271 : night lamps of OARs (`night` key of `NOM.lights.json`); head of the pumps solid from the side |
| 22/12/2026 |            | 1.15.272 | Batch 1.15.272 : doors and drawers of OARs that open (`NOM.doors.json`), seen by all visitors |
| 22/12/2026 |            | 1.15.273 | Batch 1.15.273 : `oars2site.py --doors-only`, one line per region; door scripts played faster |
| 22/12/2026 |            | 1.15.274 | Batch 1.15.274 : documents of batches 1.15.264 to 1.15.273 |
| 22/12/2026 |            | 1.15.275 | Batch 1.15.275 : standalone page with the doors, lights and particles of OARs |
| 22/12/2026 |            | 1.15.276 | Batch 1.15.276 : world map: search, categories, occupied regions, descriptions; `categories_carte.py` tool |
| 23/12/2026 |            | 1.15.277 | Batch 1.15.277 : map: descriptions not validated yet are named; modular test |
| 23/12/2026 |            | 1.15.278 | Batch 1.15.278 : walls stop the lights of the OAR |
| 23/12/2026 |            | 1.15.279 | Batch 1.15.279 : walls and lights: real cases from the This_n_That region |
| 23/12/2026 |            | 1.15.280 | Batch 1.15.280 : importing a GLB allowed to everyone by default; movable Settings window; an exported object stays alive |
| 23/12/2026 |            | 1.15.281 | Batch 1.15.281 : tiles compressed by default at conversion |
| 23/12/2026 |            | 1.15.282 | Batch 1.15.282 : compression: Node crashing while closing on Windows |
| 23/12/2026 |            | 1.15.283 | Batch 1.15.283 : objects exported as compressed GLB; flexible prims of compressed regions |
| 23/12/2026 |            | 1.15.284 | Batch 1.15.284 : the "Export as compressed GLB" box also applies to tiles and to the region |
| 23/12/2026 |            | 1.15.285 | Batch 1.15.285 : compression of regions in a single GLB |
| 23/12/2026 |            | 1.15.286 | Batch 1.15.286 : Settings window in sections, with tips and adjustable size |
| 23/12/2026 |            | 1.15.287 | Batch 1.15.287 : documents of batches 1.15.277 to 1.15.286 |
| 23/12/2026 |            | 1.15.288 | Batch 1.15.288 : "Element" button: a single part, in tiles too, main part included |
| 23/12/2026 |            | 1.15.289 | Batch 1.15.289 : "Element": several parts at once (Shift + click, Add a part, Expand) |
| 23/12/2026 |            | 1.15.290 | Batch 1.15.290 : documents of batches 1.15.288 and 1.15.289 |
| 23/12/2026 |            | 1.15.291 | Batch 1.15.291 : help of the page about "Element"; German, Spanish and Italian reviewed and completed |
| 23/12/2026 |            | 1.15.292 | Batch 1.15.292 : terrain doubled by `oar2glb.py` when not in French; automatic check for this kind of error |
| 23/12/2026 |            | 1.15.293 | Batch 1.15.293 : tab icon of the pages: the globe alone, embedded |
| 24/12/2026 |            | 1.15.294 | Batch 1.15.294 : OpenSim lights: no more limit of 20 together (up to 200), "Range" slider |
| 24/12/2026 |            | 1.15.295 | Batch 1.15.295 : "Go back" (Backspace) and places visited, in a file on the PC shared by several sites |
| 24/12/2026 |            | 1.15.296 | Batch 1.15.296 : documents: README, overview, index and keys up to date with batches 1.15.191 to 1.15.295 |
| 24/12/2026 |            | 1.15.297 | Batch 1.15.297 : closing cross on the Help, Information, Arrivals, About, Map and Visit log windows |
| 24/12/2026 |            | 1.15.298 | Batch 1.15.298 : no more blue stripes on the ground seen from afar, sea at its real height |
| 24/12/2026 |            | 1.15.299 | Batch 1.15.299 : documents: updating the demo, zones shifted after a new conversion |
| 24/12/2026 |            | 1.15.300 | Batch 1.15.300 : `oars2site.py --html-arg=--update` moves the zones placed by hand to match the new model |
| 24/12/2026 |            | 1.15.301 | Batch 1.15.301 : world map: smaller header, categories and letters folded, nothing written on an empty region |
| 24/12/2026 |            | 1.15.302 | Batch 1.15.302 : world map: time of the last arrival in the tooltip of the occupied regions |
| 24/12/2026 |            | 1.15.303 | Batch 1.15.303 : world map: the "Shop (closed boxes)" category is explained |
| 24/12/2026 |            | 1.15.304 | Batch 1.15.304 : tiled regions: no more tiles unloaded and reloaded in a loop (flickering distant foliage) |
| 24/12/2026 |            | 1.16.0 | Release 1.16.0: gathers batches 1.15.1 to 1.15.304 (life of OpenSim regions, shared objects, Back and Places, shows, compression, map) |
| 24/12/2026 |            | 1.16.1 | Batch 1.16.1 : transparency: solid walls and foliage marked transparent are drawn properly, panes sorted from the farthest to the nearest |
| 24/12/2026 |            | 1.16.2 | Batch 1.16.2 : automatic split: a single-GLB region stays so, higher thresholds |
| 24/12/2026 |            | 1.16.3 | Batch 1.16.3 : no more spikes on fences and other sculpts with a damaged map |
| 24/12/2026 |            | 1.16.4 | Batch 1.16.4 : overview of tiled regions: trees, coloured ground, more objects |
| 24/12/2026 |            | 1.16.5 | Batch 1.16.5 : Make openable: a door without a script opens on a click and stops the avatar |
| 24/12/2026 |            | 1.16.6 | Batch 1.16.6 : noise of the doors: sounds of the scripts of the OAR, ordinary noise when the sound is missing |
| 24/12/2026 |            | 1.16.7 | Batch 1.16.7 : ordinary door noise: real recordings |
| 24/12/2026 |            | 1.16.8 | Batch 1.16.8 : doors of the OARs written in the GLB |
| 25/12/2026 |            | 1.16.9 | Batch 1.16.9 : ordinary door noise chosen by ear |
| 25/12/2026 |            | 1.16.10 | Batch 1.16.10 : sitting, seats of the OARs |
| 25/12/2026 |            | 1.16.11 | Batch 1.16.11 : list of what the conversion leaves out |
| 25/12/2026 |            | 1.16.12 | Batch 1.16.12 : list of what is left out: menus and objects that react to a click |
| 25/12/2026 |            | 1.16.13 | Batch 1.16.13 : list of all the scripts and of what the page carries over; regions refused by the compression |
| 25/12/2026 |            | 1.16.14 | Batch 1.16.14 : seats at the right height; links that show an object; shared parts |
| 25/12/2026 |            | 1.16.15 | Batch 1.16.15 : objects at altitude and around the region kept; `--missing-objects`; list of scripts without parameters |
| 25/12/2026 |            | 1.16.16 | Batch 1.16.16 : lamps and teleporting seats on a click; `--lights-only` |
| 25/12/2026 |            | 1.16.17 | Batch 1.16.17 : teleporters to the platforms at altitude |
| 25/12/2026 |            | 1.16.18 | Batch 1.16.18 : the tile in front of the avatar loads even if the budget is full |
| 25/12/2026 |            | 1.16.19 | Batch 1.16.19 : `tools/portes_ouvertes.py`, list of the doors saved open |
| 25/12/2026 |            | 1.16.20 | Batch 1.16.20 : noise and hinge of the doors, tiles loaded ahead, door opened by contact ; `tools/portes_ouvertes.py` removed |
| 25/12/2026 |            | 1.16.21 | Batch 1.16.21 : "Detailed scenery" setting, detailed foreground in the global view |
| 25/12/2026 |            | 1.16.22 | Batch 1.16.22 : overview: flowers and foliage no longer stretched |
| 25/12/2026 |            | 1.16.23 | Batch 1.16.23 : overview: each shape written only once, colours of the foliage from afar |
| 25/12/2026 |            | 1.16.24 | Batch 1.16.24 : overview: the animated water is no longer in scales |
| 25/12/2026 |            | 1.16.25 | Batch 1.16.25 : teleport panels of the OARs in the Arrivals window, script teleporters |
| 25/12/2026 |            | 1.16.26 | Batch 1.16.26 : arrivals: names of the numbered buttons, destinations into the void left out, windows adjustable in height |
| 25/12/2026 |            | 1.16.27 | Batch 1.16.27 : teleporters: floor required under the arrival, old seats and chairs left out, tilted panels |
| 25/12/2026 |            | 1.16.28 | Batch 1.16.28 : arrivals of the panels checked by the page, with the real scenery |
| 26/12/2026 |            | 1.16.29 | Batch 1.16.29 : teleport panels kept by the conversion, images with invalid coordinates |
| 26/12/2026 |            | 1.16.30 | Batch 1.16.30 : vehicles of the OAR (speeds, seat, engine), driver sitting and visible |
| 26/12/2026 |            | 1.16.31 | Batch 1.16.31 : driver on the seat of the vehicle, engines heard by everyone |
| 26/12/2026 |            | 1.16.32 | Batch 1.16.32 : an exported vehicle keeps its settings and its sounds |
| 26/12/2026 |            | 1.16.33 | Batch 1.16.33 : submarines, tint of the objects kept on export |
| 26/12/2026 |            | 1.16.34 | Batch 1.16.34 : lakes placed as objects counted as water |
| 26/12/2026 |            | 1.16.35 | Batch 1.16.35 : blocked vehicle back to gear 1, visible wait during an export |
| 26/12/2026 |            | 1.16.36 | Batch 1.16.36 : objects whose picture is changed by a script (screens, rugs, paintings) |
| 26/12/2026 |            | 1.16.37 | Batch 1.16.37 : white background of the rug photos made transparent |
| 26/12/2026 |            | 1.16.38 | Batch 1.16.38 : white background also removed around the runner rugs |
| 26/12/2026 |            | 1.16.39 | Batch 1.16.39 : "Display" box (marks through the walls, display boxes, clean screen); Quality and Display can be moved and resized |
| 26/12/2026 |            | 1.16.40 | Batch 1.16.40 : lamps driven by a switch in another object; "Automatic return" label of the clean screen |
| 27/12/2026 |            | 1.16.41 | Batch 1.16.41 : fires, smokes and fountains turned on and off by a click (flames, sound, light) |
| 27/12/2026 |            | 1.16.42 | Batch 1.16.42 : drawn flames put out with the fire, click on the foot of candlesticks, OpenSim lights at 20 % by default, metallic reflections in Display |
| 27/12/2026 |            | 1.16.43 | Batch 1.16.43 : imported GLBs compressed according to the box in Settings, 50 MB limit counted after compression |
| 27/12/2026 |            | 1.16.44 | Batch 1.16.44 : sound linked to the fire, ambient sounds muted by a click, Sounds and Clickable zones markers, "all fires" button |
| 27/12/2026 |            | 1.16.45 | Batch 1.16.45 : every fire goes out with a click, even without a script; clickable zones: fires, fountains, images |
| 27/12/2026 |            | 1.16.46 | Batch 1.16.46 : long click on your avatar, seated or at the wheel: turn, move, raise, lie down; setting remembered |
| 27/12/2026 |            | 1.16.47 | Batch 1.16.47 : long click on a marker: Go closer; All box and distance; sounds deleted by the creator and exported; wave height |
| 27/12/2026 |            | 1.16.48 | Batch 1.16.48 : sitting on every object |
| 27/12/2026 |            | 1.16.49 | Batch 1.16.49 : objects made drivable by the creator, engine noises; presence server to be replaced |
| 27/12/2026 |            | 1.16.50 | Batch 1.16.50 : audible engine noises |
| 27/12/2026 |            | 1.16.51 | Batch 1.16.51 : noise for silent vehicles, leaning avatar; presence server to be replaced |
| 27/12/2026 |            | 1.16.52 | Batch 1.16.52 : particles and lamps follow their object |
| 27/12/2026 |            | 1.16.53 | Batch 1.16.53 : real engine recordings, motorcycle and helicopter kinds; presence server to be replaced |
| 27/12/2026 |            | 1.16.54 | Batch 1.16.54 : car doors, doors to the degree, orbit around the clicked point; presence server to be replaced |
| 27/12/2026 |            | 1.16.55 | Batch 1.16.55 : the adjusted doors survive all the exports and the import |
| 27/12/2026 |            | 1.16.56 | Batch 1.16.56 : erased part absent from the exports, front of the vehicle to the degree, back from Blender |
| 27/12/2026 |            | 1.16.57 | Batch 1.16.57 : “all the fires” button for any visitor |
| 27/12/2026 |            | 1.16.58 | Batch 1.16.58 : front of a vehicle from the symmetry of the object |
| 28/12/2026 |            | 1.16.59 | Batch 1.16.59 : import drivable in tiles, J on the selected object, settings window |
| 28/12/2026 |            | 1.16.60 | Batch 1.16.60 : AI assistant of the home page, the program |
| 28/12/2026 |            | 1.16.61 | Batch 1.16.61 : AI assistant: complete answers, regions of the site only |
| 28/12/2026 |            | 1.16.62 | Batch 1.16.62 : AI assistant: documents in the language of the question |
| 28/12/2026 |            | 1.16.63 | Batch 1.16.63 : AI assistant: addresses of the demo and of the download |
| 28/12/2026 |            | 1.16.64 | Batch 1.16.64 : AI assistant: four more documents |
| 28/12/2026 |            | 1.16.65 | Batch 1.16.65 : AI assistant: free OpenRouter, reasons of the failures |
| 28/12/2026 |            | 1.16.66 | Batch 1.16.66 : eight more simple procedures, index |
| 28/12/2026 |            | 1.16.67 | Batch 1.16.67 : AI assistant: restart in the same window, instructions |
| 28/12/2026 |            | 1.16.68 | Batch 1.16.68 : AI assistant: JSON examples and commands read, zone written by hand |
| 28/12/2026 |            | 1.16.69 | Batch 1.16.69 : personal avatar, a GLB kept by the visitor, seen by him only |
| 28/12/2026 |            | 1.16.70 | Batch 1.16.70 : personal avatar: direction of the avatar, flying pose |
| 28/12/2026 |            | 1.16.71 | Batch 1.16.71 : personal avatar seen by the other visitors (presence server to be replaced) |
| 28/12/2026 |            | 1.16.72 | Batch 1.16.72 : a woman and a man in the choice of avatars (avatars folder) |
| 28/12/2026 |            | 1.16.73 | Batch 1.16.73 : feminine and catwalk gaits, avatars sorted masculine / feminine |
| 28/12/2026 |            | 1.16.74 | Batch 1.16.74 : captured walk for the woman, free size of the avatars, "other" avatars (fox) |
| 28/12/2026 |            | 1.16.75 | Batch 1.16.75 : the female choice gives a captured walk, run and idle to any avatar with a human skeleton |
| 29/12/2026 |            | 1.16.76 | Batch 1.16.76 : new feminine walk, symmetrical and with a longer step |
| 29/12/2026 |            | 1.16.77 | Batch 1.16.77 : dance orb and objects that make people dance, ten dances; slower feminine walk |
| 29/12/2026 |            | 1.16.78 | Batch 1.16.78 : feminine walk, arms away from the body |
| 29/12/2026 |            | 1.16.79 | Batch 1.16.79 : optional relaxed walk for the man; dance orb placed by the DJ |
| 29/12/2026 |            | 1.16.80 | Batch 1.16.80 : arms kept clear of the body, from the build and the clothes of each avatar |
| 29/12/2026 |            | 1.16.81 | Batch 1.16.81 : sitting in the middle of the seat; Alt + click centres the view on a point; optional hidden names; orb in the DJ window |
| 29/12/2026 |            | 1.16.82 | Batch 1.16.82 : walk through walls mode; dance orb as a toggle, no longer kept by default |
| 29/12/2026 |            | 1.16.83 | Batch 1.16.83 : walk through walls without any change of the picture, label of the mode |
| 29/12/2026 |            | 1.16.84 | Batch 1.16.84 : buttons sorted in a menu |
| 29/12/2026 |            | 1.16.85 | Batch 1.16.85 : offered avatars, dances and orb in the standalone page |
| 29/12/2026 |            | 1.16.86 | Batch 1.16.86 : documents: region in a single file, avatars, dance, walk through walls, Menu |
| 29/12/2026 |            | 1.16.87 | Batch 1.16.87 : AI assistant: world map, creators, descriptions, visitors right now |
| 29/12/2026 |            | 1.16.88 | Batch 1.16.88 : adjusting a lamp from the page (on or off, colour, strength, range), shared, exported |
| 29/12/2026 |            | 1.16.89 | Batch 1.16.89 : making an object give light; an active DJ blocks changes by visitors |
| 30/12/2026 |            | 1.16.90 | Batch 1.16.90 : personal backup, saving one's changes to one's disk, restoring them in a page without a server |
| 30/12/2026 |            | 1.16.91 | Batch 1.16.91 : AI assistant: misspelt names, regions online, follow-up questions |
| 30/12/2026 |            | 1.16.92 | Batch 1.16.92 : AI assistant: general questions, answer flagged |
| 30/12/2026 |            | 1.16.93 | Batch 1.16.93 : AI assistant: visitor sheet: Web_3d, OpenSim, hypergrid |
| 30/12/2026 |            | 1.16.94 | Batch 1.16.94 : personal backup, shared versions: restoring in an online region, everyone chooses what to show |
| 30/12/2026 |            | 1.16.95 | Batch 1.16.95 : `GLB_RESOURCES.md`, sites of 3D resources; AI assistant: "general answer" note corrected |
| 30/12/2026 |            | 1.16.96 | Batch 1.16.96 : Orbia, the AI guide, first part: the sphere, its key, its counts |
| 30/12/2026 |            | 1.16.97 | Batch 1.16.97 : AI assistant: a short document is read in full |
| 30/12/2026 |            | 1.16.98 | Batch 1.16.98: Orbia speaks: `orbia.py` |
| 30/12/2026 |            | 1.16.99 | Batch 1.16.99: Orbia: at head height, and it pulses |
| 30/12/2026 |            | 1.16.100 | Batch 1.16.100: messages of 500 characters, whole bubbles; Orbia understands when it is dismissed |
| 30/12/2026 |            | 1.16.101 | Batch 1.16.101: discs of the sounds hidden, Orbia restarts by itself |
| 30/12/2026 |            | 1.16.102 | Batch 1.16.102: Orbia: placing an object, and what each region allows |
| 30/12/2026 |            | 1.16.103 | Batch 1.16.103: documents: appendix of the manual, chat, `REPRISE.md` |
| 30/12/2026 |            | 1.16.104 | Batch 1.16.104: overview of the tiles: right colours |
| 30/12/2026 |            | 1.17.0 | Release 1.17.0: gathers batches 1.16.1 to 1.16.104 (avatars, dancing, vehicles, lamps and fires on click, Versions, AI guide) |
| 30/12/2026 |            | 1.17.1 | Batch 1.17.1: README: lamps, fires, vehicles, Versions |
| 30/12/2026 |            | 1.17.2 | Batch 1.17.2: rebuild the overview of the tiled regions without converting them again |
| 30/12/2026 |            | 1.17.3 | Batch 1.17.3: real images in the overview of the tiled regions |
| 30/12/2026 |            | 1.17.4 | Batch 1.17.4: PBR objects, material kept on export, reflections on import |
| 30/12/2026 |            | 1.17.5 | Batch 1.17.5: Orbia, a ball of the site's own, turning on itself |
| 30/12/2026 |            | 1.17.6 | Batch 1.17.6: Orbia, higher, and answers about the zones |
| 31/12/2026 |            | 1.17.7 | Batch 1.17.7: nickname already taken: a window to choose another one |
| 31/12/2026 |            | 1.17.8 | Batch 1.17.8: Orbia remembers, faces the visitor, r key |
| 31/12/2026 |            | 1.17.9 | Batch 1.17.9: Orbia gives her version; fingerprint test repaired |
| 31/12/2026 |            | 1.17.10 | Batch 1.17.10: DJ control desk in a window, `tools/regie_gui.py` |
| 31/12/2026 |            | 1.17.11 | Batch 1.17.11: moving the zones in the page and saving them |
| 31/12/2026 |            | 1.17.12 | Batch 1.17.12: adding, setting, copying and deleting the zones in the page; "Bring everything in front of me" |
| 31/12/2026 |            | 1.17.13 | Batch 1.17.13: placing a save in the region, seen by all; several small imports all arrive |
| 31/12/2026 |            | 1.17.14 | Batch 1.17.14: "Orbia, forget me": it no longer comes near; the log stays whole |
| 31/12/2026 |            | 1.17.15 | Batch 1.17.15: Orbia answers in the language and the alphabet of the question, and can say which regions it knows |
| 31/12/2026 |            | 1.17.16 | Batch 1.17.16: private region: a password at the entrance, changed from the page |
| 31/12/2026 |            | 1.17.17 | Batch 1.17.17: Orbia also answers outside Web_3d, and always knows what the map holds |
| 31/12/2026 |            | 1.17.18 | Batch 1.17.18: placing images from the PC in the region, copied to `medias` |
| 01/01/2027 |            | 1.17.19 | Batch 1.17.19: sweep of the spotlights and DJ scenes set in the page |
| 01/01/2027 |            | 1.17.20 | Batch 1.17.20: the sea set in the page, and a real hole in the water |
| 01/01/2027 |            | 1.17.21 | Batch 1.17.21: several holes in the water, several calm areas |
| 01/01/2027 |            | 1.17.22 | Batch 1.17.22: DJ tutorial up to date (spotlights, sweeps and scenes in the page) |
| 01/01/2027 |            | 1.17.23 | Batch 1.17.23: spotlights set live by the DJ: color, strength, sweep |
| 01/01/2027 |            | 1.17.24 | Batch 1.17.24: Orbia gives the link of a region, clickable addresses in the chat, world map everywhere |
| 01/01/2027 |            | 1.17.25 | Batch 1.17.25: placing from the DJ window what the DJ controls, "See" a changed object |
| 01/01/2027 |            | 1.17.26 | Batch 1.17.26: color, strength and sweep in the DJ scenes and in the control desk |
| 01/01/2027 |            | 1.17.27 | Batch 1.17.27: eight spotlights at a time, slider and light rendering |
| 01/01/2027 |            | 1.17.28 | Batch 1.17.28: the home-page assistant follows the conversation and gives the link, like Orbia |
| 01/01/2027 |            | 1.17.29 | Batch 1.17.29: documents up to date (batches 1.17.2 to 1.17.28) |
| 01/01/2027 |            | 1.17.30 | Batch 1.17.30: visible beams of the spotlights |
| 01/01/2027 |            | 1.17.31 | Batch 1.17.31: walls stop spotlights and beams, lit face, "Lights…" window |
| 01/01/2027 |            | 1.17.32 | Batch 1.17.32: halo of a spotlight that aims at the camera, DJ screen off when stopped |
| 01/01/2027 |            | 1.17.33 | Batch 1.17.33: show in the concert hall, DJ trial for oneself only (`djSolo`), a cut radio no longer silences the music |
| 01/01/2027 |            | 1.17.34 | Batch 1.17.34: day imposed on everyone, touched window in front of the others, slow radio announced |
| 01/01/2027 |            | 1.17.35 | Batch 1.17.35: DJ demonstration mode, radio that starts without waiting for the picture, one button per music and per screen, three tracks in the concert hall |
| 01/01/2027 |            | 1.17.36 | Batch 1.17.36: the live is heard by everyone in the zone, clearer DJ window, radius of the calm areas where the water is flat |
| 02/01/2027 |            | 1.17.37 | Batch 1.17.37: "he" in the English texts, sea test, GitHub actions |
| 02/01/2027 |            | 1.17.38 | Batch 1.17.38: music answer of the assistant, GitHub test suite in four parts |
| 02/01/2027 |            | 1.17.39 | Batch 1.17.39: pose balls, dancing without an orb, map of the assistant displayed, link to the 3D resources |
| 02/01/2027 |            | 1.17.40 | Batch 1.17.40: sounds of the players without a timer, `--sounds-only` |
| 02/01/2027 |            | 1.17.41 | Batch 1.17.41: bubble of the objects in front of the windows, tests brought up to date |

## Useful commands

- See the history: `git log --oneline --decorate`
- See what changed in a version: `git show v16 --stat`
- Get the sources of a version: `git switch --detach v14` (then `git switch main` to go back)
- Compare two versions: `git diff v16 v17 --stat`
