# Web 3d: overview on one page

*State on 30/12/2026, version 1.17.0 (last release: 1.17.0, on 30/12/2026).*

An OpenSim region (`.oar` backup) becomes a **3D web page** you can walk around in, with nothing to install. Repository: `github.com/Klaatou/Web_3d` (MIT licence). This page says where things stand; the detail is in the manual, the technical state in `REPRISE.md`.

**Questions, help, news**: [Discord server](https://discord.gg/BDG9r5gXwr).

## 1. What works today

- **Building**: `tools/oar2glb.py` (OAR to GLB), `tools/glb2tiles.py` (splits huge regions into tiles and an overview), `glb2html.py` (the page); `extraire_batiments.py` and `iar2oar.py` (take one GLB per group of objects out of an OAR or an IAR); `oars2site.py` (a folder of OARs becomes a web site); `web3d_gui.py` (opens all these tools in a window, with the help of the options and Windows shortcuts); `python build.py` puts everything in `dist\`.
- **Walking around**: walking, running, jumping, flying; first person, third person, free camera; collisions; named arrivals, zones, portals to another region; on-screen controls and touch mode; take / move / drive an object (click on the object or **U** / **J**, move pad, **Y**, flight, also in tiles).
- **Avatars** (1.16.69 to 1.16.80): woman, man, fox or simple shapes, free size, choice of walk; or a **personal avatar** (GLB or VRM), kept in the visitor's browser and seen by the others (manual § 7.69).
- **Sitting and dancing**: sit or lie down on the objects; dance orb placed by the creator or the DJ, ten dances, the same one for all its dancers (manual § 7.69 and § 7.70).
- **Walk through walls** (1.16.82): go through the walls and the objects, for yourself only. Since 1.16.84, this button and most of the others are in **Menu**.
- **A region in a single file**: the standalone page opens with a double click, with the avatars and the dances since 1.16.85 (manual § 6.19).
- **AI assistant** (1.16.60): optional, on the home page; it answers the visitors' questions from the documentation (manual § 10.32).
- **Orbia** (1.16.98): optional, an AI in the regions, with the answers of this assistant (manual § 10.33).
- **Lamps and personal backup** (1.16.88 to 1.16.94): adjust a lamp or make an object give light from the page; the **Versions** window saves on the visitor's disk what he changed, and restores it (manual § 7.76).
- **Going back** (1.15.295): Backspace goes back one jump at a time, even to another region or another site; the **Places** window keeps the places visited, in the browser or in a file on the PC shared by several sites (manual § 7.75).
- **The life of the OARs** (1.15.221 to 1.15.294): lights and night lamps, stopped by the walls; flames and animated textures; particles; objects that turn or move; ambient sounds; doors and drawers on click; floating texts; flexible prims. The scripts themselves do not run: the page reproduces their most common effects. Settings to turn off what is heavy (manual § 3.4, § 5.26 to § 5.28, § 6.18).
- **Making lighter** (1.15.281 to 1.15.285): compressed tiles, single-GLB regions and exports (manual § 4.2).
- **Changing a region from the page** (1.15.119 to 1.15.289): delete, restore, make ghost (walk-through), import a GLB, move and turn an object to the degree and the centimetre; **Export** an object, **Export tile** or **Export region** give the original file **corrected** (same size, names and hierarchy kept, ghost state written in the file) to put back in place of the old one (manual § 7.72 and § 7.73, procedures § 14). The other visitors see the changes; those of the creator, and those he ticks **Keep**, are kept by the presence server; `--no-edit-objects` forbids them to the visitors (§ 7.74).
- **Being several**: the presence server (`presence_server.py`): avatars, chat, **private messages** between walkers (`--no-dm` refuses them), visit log, hosted creators (`--creators`), console moderation; moved objects, one holder at a time ("already taken").
- **Linking the worlds**: the world map (`regions.json`), the `carte.html` page with live visitors and the arrival alert (sound and marker), search, categories and occupied regions (manual § 9.23), `--scan-sites` to build the list from the sites folder; `diag_carte.py` says why the map shows no nicknames.
- **Settings**: the Settings window (high resolution, light rendering, sea, sounds, window layout); French, English, Italian, German and Spanish.
- **Exhibition pictures**: a zone with `image` lays a picture on a wall; the files go in the region's `medias` subfolder, with no new conversion and no need to go through OpenSim; caption in the file name or in a `.txt` file; an image zone can open a page on click (`link`), and a Settings box shows the zone numbers to find the positions.
- **Radio**: a zone with `radio` plays an Icecast or SHOUTcast stream (the same as a parcel "music URL") to the visitors within range while walking, volume by distance; the presence server can read the track title in the stream (`--radios`). A zone can offer several streams (`streams`), chosen by the visitor; a small **Sound** window follows the radio and music, with their own volume.
- **Music**: a zone with `music` plays in a loop the sound files (mp3, ogg, wav...) of a folder of the region, in alphabetical order, to the visitors within range while walking; the playlist (`playlist.json`) is made by `glb2html.py --audio-list` or by a viewer button. Radio, music and the sound of video screens never speak together (see "One sound source at a time").
- **Video screens**: a zone with `video` puts a video on a wall (one file, or a list made by `--video-list` / `playlist.json`); at most 8 screens play, the nearest ones; a click = pause / play; a retractable track bar under the screen; the sound (`sound`) comes from the nearest screen only.
- **Link in a floating window**: a link (`link`) with the `frame` key (also on a picture) opens a web page or a YouTube video (lists included) in a movable window of the page.
- **One sound source at a time**: radio, music, video-screen sound and the YouTube window; the one nearest in metres speaks; mute button of the Sound window and **N** key; the Sound window also shows the cover (`poster`) and the link (`link`) of a radio or music zone.
- **Private messages**: a walker writes to another in one floating window per correspondent (click on his name, his avatar or `/mp pseudo message`); "Ignore" hides a person (DMs, chat, bubbles; he is restored by a click on him or in the "Visitors" window) and saving is local; the server neither keeps nor logs the text.
- **Visitors** (1.15.92): a click on the number of visitors opens the list of the region's walkers (direction, distance); Locate (column seen from afar and through walls), Join (teleport in front of him, face to face), Message.
- **Animations, links, about**: an animated GIF animates in the page; links and pictures also open a `hop://` link (virtual world); an "About the region" panel opens on entry (`?` key).
- **Ready-to-use packages**: `galerie-photos.zip` (a 3D gallery of 30 photos) `region-simple.zip` (a region from a GLB) and `salle-concert.zip` (a concert hall with a DJ console and radios), to download from the releases page; each opens with a double-click (Windows, macOS) or a command (Linux), with an optional presence server; sources in `paquets/`.
- **Online demo**: `https://klaatou.github.io/Web_3d_demo/` (several regions linked by portals, world map, presence), including **Sandbox_BMoG**, a region of the BloodMoon Pack OpenSim grid (thanks to Vlad, its owner) that shows OpenSim 0.9.3 PBR materials and their new lighting, with a `hop://` jump circle to the same region in the grid.

## 2. What has been tried, and what has not

- **Tried**: Chromium (automatic tests), Edge and Klaatou's phone ("a bit crowded on a small screen, but it works"), the reference region of 1,024 x 1,024 m in 106 tiles, the latest batches (icon, mouse, G key, map, presence) on the online demo, the public presence server on a Debian 13 VM (Tailscale Funnel, page on GitHub Pages, visitor from outside, restarts of the VM and of the service), the `image` zone (automatic tests; by Klaatou on a real region: the pictures are displayed, choosing the region folder works); by Klaatou, `extraire_batiments.py` on a real region, `iar2oar.py` on a real IAR (then convoar and Blender), `diag_carte.py` against a real presence server, animated GIFs on Windows and in Firefox, and `web3d_gui.py` on Windows (the window, the tool list, the shortcuts with the project icon).
- **Tried by Klaatou**: private messages between walkers (21/11/2026: "it works"); **not tried**: a click on a chat name after 1.12.31, DM windows by touch, more than 8 open windows, Save under Edge.
- **Tried by Klaatou in Firefox**: the display of regions and maps (12/11/2026; on his PC, version not noted).
- **Tried by a third party (NightshadeCeres)**: Firefox 159.0.1 on macOS Ventura 13.7.8, with the `.command` launcher of the `region-simple` package: the region is displayed (the only result reported). The `galerie-photos` package, same launcher, has not been tried separately.
- **Not tried**: Safari, Firefox on Linux; Caddy and Cloudflare Tunnel (routes B and C); route D with Apache; `wss://` outside Funnel; a domain of one's own; the real sound (the tests simulate it); a `carte.html` tab kept in the background for a long time; the `image` zone in a tiled region; the editor's real folder picker on Windows and Edge; GIF animation in Safari (tried in Chromium, on Windows and in Firefox); the "Made with Web_3d" icon on Windows, in Firefox, Safari and on a real touch screen.

## 3. What is left to do

1. **Stable name for the presence server**: the site has its domain name, not yet the server.
2. **Presentation page**: online (French and English); to complete: contact, removal procedure, legal notices.
3. **Ideas**: remaining media zones (page iframe inside the scene, apart from the floating window; done: music, radio and audio zones, video on a screen, `video` zone, and the link in a floating window, `frame` key), pictures in a tiled region, guest book (optional, can be external); extract each building of a large OAR into a separate GLB to recompose regions (done: `extraire_batiments.py`, the composition is done in Blender); mega-region (study in `docs/fr/ETUDE_MEGAREGION.md`, in French, nothing coded); animated PNG and WebP.

## 4. Where to read what

- `README.md`: presentation and getting started.
- `INDEX.md`: which document to read for what.
- The manual: all the detail (zones, options, server, what's new by version).
- `REFERENCE_JSON.md`: the meaning of each field of the JSON files.
- The procedures: step by step (publishing, server, network).
- `docs/REFERENCE_OPTIONS.md`: all the options of the tools.
- `deploy/`: the templates for the presence server's VM (`lance_presence.sh`, `web3d-presence.service`).
- `dist/convoar/`: convoar, the OAR converter of `oar2glb.py`, supplied (Windows only).
- `CHANGELOG.md` and the history: what changed and when.
- `REPRISE.md`: the technical state to resume the work.
