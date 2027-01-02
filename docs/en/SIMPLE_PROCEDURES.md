# My procedures: sites and presence server

*03/11/2026. For the host (Klaatou): his published sites and his presence server. Creating a region: `GUIDE.md`. Deliveries and versions: `DEVELOPPEMENT.md` (in English: `DEVELOPMENT.md`). In the commands, `NOM` is the name of the region, `ANCIEN` and `NOUVEAU` the old and new name, `CHEMIN` a path, `UTILISATEUR` and `ADRESSE_VM` the account and address of the VM.*

## 1. Bring a published region up to a new version

To do after a new version of the tools: the page gets the new `index.html` shell (the old one is kept under a dated name) and its configuration is updated, without retyping anything; the zones do not move. Then Ctrl+F5 in the page.

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --update -o "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\houses.html" --shared-shell "P:\_OpenSim\SL&OS\Web_3d\Sites\index.html"
```

## 2. Set the title shown in the tab

The same command with `--title "Houses"`, or by hand the line `"title": "Houses",` in `NOM.config.json`. The files and the room stay in lowercase.

## 3. Rename a region split into tiles

The tool in the repository `tools\renommer_region.py` (standalone copy: `dist\renommer_region.py`; also in the tools window, § 11) renames a region's folder and everything that depends on it: the `ANCIEN.*` files become `NOUVEAU.*`, the names written inside (tiles index, configuration), `default.json`, the `?region=ANCIEN/ANCIEN` addresses of the other regions and the card in `regions.json`. Details: OAR conversion guide, § 10.

**Easiest: the window.** Launch the tool with no argument, browse to the region's folder, type the new name, click **Preview** (nothing is written), then **Rename**:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d"; python .\tools\renommer_region.py
```

**On the command line**, the preview first (nothing is written):

```powershell
python .\tools\renommer_region.py "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\ANCIEN" NOUVEAU
```

Then the renaming (`--apply`); add `--rename-room` to rename the presence room too (otherwise it keeps the old name: its key, on the presence server and in browsers, is tied to it):

```powershell
python .\tools\renommer_region.py "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\ANCIEN" NOUVEAU --apply
```

The tool refuses if the new name already exists (nothing is modified); every JSON file it modifies keeps its old version as `.bak`; to go back, rename the other way round. Finish with the map update (§ 4). For an example package: the tool also accepts its `site` folder (choose that folder itself); otherwise the package's script (`renommer-region`, `renommer-galerie`, `renommer-concert`) runs by double-click, without Python on Windows.

## 4. Update the world map

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --scan-sites "P:\_OpenSim\SL&OS\Web_3d\Sites"
```

To also remove the cards whose region no longer exists (external cards are kept), add `--prune-missing`, preferably with `--dry-run` the first time:

```powershell
python .\glb2html.py --scan-sites "P:\_OpenSim\SL&OS\Web_3d\Sites" --prune-missing --dry-run
```

If the scan prints a warning "room … shared by …", two regions have the same `room` in their `NOM.config.json` (often a copied config): their cards are left alone until each has its own room (`MANUAL.md` § 9.10).

The names key is typed in the collapsed "Names key" block at the bottom of `carte.html`: the browser keeps it (`MANUAL.md` § 9.16). If the map shows no nicknames, `diag_carte.py` queries the presence server with and without the key and says what is missing (it needs `pip install websockets`; the site address at the end is only useful if the server only accepts some sites):

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\diag_carte.py wss://ADRESSE CLE https://VOTRE-SITE
```

Exit codes: 0 server fine, 1 unreachable, 2 old server, 3 no nickname with the key, 4 origin refused (`MANUAL.md` § 9.22).

## 5. Compress the regions already converted

For a new region, `oars2site.py` does it by itself. For the regions of a site already converted, in tiles or in a single GLB (Node required; a region already compressed does not change):

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2tiles.py --compress-site "P:\_OpenSim\SL&OS\Web_3d\Sites"
```

Add `--dry-run` to look without changing anything, `--only "^NOM$"` for a single region. The uncompressed originals are not kept. Details: `CONVERT_OARS.md` § 11.

### Rebuild the overview of the tiled regions

The overview is what one sees far away and in the global view. For a region converted before 30/12/2026, rebuilding it gives it the foliage, the right colors and the images of the fronts, without converting again (`gltfpack` and Pillow required). First copy the new `index.html` to the site, then:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2tiles.py --overview-site "P:\_OpenSim\SL&OS\Web_3d\Sites"
```

`--dry-run` and `--only "^NOM$"` work as above. The command can be stopped and run again: an overview already rebuilt is skipped. Details: `MANUAL.md` § 4.1.6.

## 6. Extract objects from a region (buildings, furniture...)

The script `extraire_batiments.py` (in `web_3d\dist`) outputs one GLB per object group of the OAR, recentred, with a `.json` that keeps its original position. Its name comes from the buildings of a big OAR of houses it was written for, but **it is an object extraction**: a group can be a house, a piece of furniture, a tree, a vehicle. In its messages and files, "building" reads "object". It reads the OAR and the GLB made by `oar2glb.py`; the first reading is long, later ones come from a cache.

Run the script **from the working folder** `P:\_OpenSim\SL&OS\Web_3d`, not from `dist\`: the output folder `batiments` and the cache folder `extraire_batiments.cache` are created where the command is run. List the groups of at least 5 parts:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d"; python ".\web_3d\dist\extraire_batiments.py" "CHEMIN\NOM.oar" "CHEMIN\NOM.glb" --list --min-parts 5
```

Extract by name (or `--group 12`, `--group 15,18,100-150`); `--ground 5` adds a test floor of 5 m around:

```powershell
python ".\web_3d\dist\extraire_batiments.py" "CHEMIN\NOM.oar" "CHEMIN\NOM.glb" --name "Jewel Box House" -o "CHEMIN\batiments"
```

The other options (delivery boxes, neighbours, merging, extracting everything): `--help` or `docs/REFERENCE_OPTIONS.md`. The old French option names (`--groupe`, `--nom`, `--sol`...) are still accepted. The cache moves with the command; it is read again only if the OAR, the GLB, `glb2tiles.py` and `oar2glb.py` have not changed (path, size, date). If the script is copied alone somewhere else, `--tools FOLDER` (or the `WEB3D_TOOLS` variable) says where `glb2tiles.py` and `oar2glb.py` are.

### Extract objects from an IAR (inventory)

The script `iar2oar.py` (in `web_3d\dist`, next to `oar2glb.py`) turns an inventory archive (IAR) into a minimal OAR, which the rest handles as a region: each inventory object gets a cell on a grid (the region grows in steps of 256 m if needed), combined objects are split into groups, the contents of boxes are added. See what the IAR contains (writes nothing; `--filter REGEX` and `--no-nested` narrow the list):

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d"; python ".\web_3d\dist\iar2oar.py" "CHEMIN\NOM.iar" --list
```

Make the OAR:

```powershell
python ".\web_3d\dist\iar2oar.py" "CHEMIN\NOM.iar" -o "CHEMIN\NOM.oar"
```

Make the GLB (`oar2glb.py` writes it next to the OAR, named `NOM.glb`; `--keep-invisible` keeps the transparent prims; convoar is supplied in `dist/convoar/`, no need to name it):

```powershell
python ".\web_3d\dist\oar2glb.py" "CHEMIN\NOM.oar"
```

Then list and extract as above, with `NOM.oar` and `NOM.glb`. The old French option names (`--liste`, `--filtre`, `--sans-imbriques`, `--marge`, `--sortie`) are still accepted. The texture errors from convoar ("could not fetch texture asset", "unhandled number of components") can come from the IAR itself (missing or empty assets, seen on the first IAR tried): the faces concerned are grey. Attachments and clothing are not supported.

On Linux, the command is the same with `python3` and `mono` installed (manual, § 3.11). If the OAR contains PBR (OpenSim 0.9.3), `oar2glb.py` applies it; Pillow (`pip install pillow`) is needed for the textures, and `--pbr-size 256` lightens the GLB (manual, § 3.10).

## 7. Update the online demo

To do when `index.html`, `carte.html` or the icon change. `ajout_og.py` (outside the repository) puts back into `index.html` the sharing preview tags (image and title shown when the link is shared); the path given is to be confirmed:

```powershell
Copy-Item "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\index.html", "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\carte.html", "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\favicon.ico", "P:\_OpenSim\SL&OS\Web_3d\web_3d\VERSION" "P:\_OpenSim\SL&OS\Web_3d\Web_3d_demo"; cd "P:\_OpenSim\SL&OS\Web_3d\Web_3d_demo"; python "P:\_OpenSim\SL&OS\Web_3d\ajout_og.py"; python .\patch_demo_configs.py; git add index.html carte.html favicon.ico VERSION *.config.json; git commit -m "mise a jour"; git push
```

`patch_demo_configs.py` (outside the repository) writes the version into the config of each region.

**Replacing a region of the demo** with its new conversion: keep the name of its folder and its config (`room`, links and map depend on them), take the GLB or the tiles, `NOM.lights.json`, `NOM.doors.json`, `NOM.particles.json` and the `sons` folder. The zones placed by hand shift when the number of pieces changes (`MANUAL.md` § 12): check them before publishing. GitHub Pages limits a site to about 1 GB.

## 8. The presence server on the VM

Open the moderation console from the PC; to leave it without stopping the server: Ctrl+B then D.

```powershell
ssh -t UTILISATEUR@ADRESSE_VM "tmux attach -t presence"
```

In the console: `version` gives the version and fingerprint of the server; `liste`, `ejecter`, `bannir`, `creators`, `aide`. Creators moderate themselves from their page: type `visits-key SALON` (the key is shown only once), give them the key and their page address followed by `#mod` (or `&mod` if the address already has a `#`); no option to add to the server's launch line. Update the server **only** if the fingerprint shown by `version` differs from the one `python build.py` lists for `presence_server.py`: send the file, then, on the VM as root, `systemctl restart web3d-presence`.

```powershell
scp "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist\presence_server.py" UTILISATEUR@ADRESSE_VM:/home/UTILISATEUR/presence/
```

Full installation of the VM: `PROCEDURES.md` § 11.

## 9. Host a creator on my presence server

What I send him (message to copy):

```text
To connect your region to my presence server (positions, chat), send me:
1. the origin of your page: the start of its address, without a path (for example https://alice.example; also give the www version if it works);
2. a short identifier (for example alice).
I reply with the server address (wss://...) and your room prefix (alice.NOM).
On your side, in NOM.config.json, set presenceUrl = the address you received and room = alice.NOM, then reload the page.
If presence is refused, the page says why (creators note, § 5).
```

What I do next:

- On the VM, open my copy of `presence_creators.json` and add the creator's entry (model: `docs/samples/presence_creators.sample.json`), for example `{"id": "alice", "origins": ["https://alice.example"]}`. No restart: the file is re-read within 2 seconds at most.
- In the console (§ 8), type `creators`: it lists the creator, his origins and his state.
- Send him the `wss://` address of my server, his prefix (`alice.`) and the creators note (`CREATEURS.md`, in English `CREATORS.md`).
- Optional: `visits-key alice.NOM` gives the key of his visits log, to send with the address of his page followed by `#visits`.

If his region is not yet in a web page: send him `GUIDE.md`.

## 10. Update a package that is already published

**Do not unzip the new zip over your folder**: the zip contains the example configuration, zones and images, which would overwrite yours.

For a package (`galerie-photos.zip`, `region-simple.zip`, `salle-concert.zip`) put online from an older zip: download the new zip, unzip it somewhere else, then copy into the published `site` folder **only the HTML pages that depend on the version**: `index.html` and `carte.html`. Publish, then Ctrl+F5 in the page.

- **Do not overwrite**: `NOM.config.json`, `NOM.zones.json`, `NOM.glb`, `medias\`, `regions.json`, `vignette.jpg`, `NOM.about.*.txt`, and `aide.html` if you adapted it.
- **`aide.html`**: copy it from the new zip only if you have not changed it (it carries the new help texts); otherwise keep yours.
- **`favicon.ico`**: the new zip contains one (the logo since 1.6.14). Copy it only if you have not placed your own: a `favicon.ico` already next to the page is still preferred to the embedded icon, so the tab would keep the old icon.
- **Package from before 1.5.0**: the map (`carte.html`) reads `regions.json` and `vignette.jpg`, which it did not have; without them it says "Cannot read regions.json". Copy them too from the new zip, then adapt them.
- **`lib\` folder**: only if the `lib\three-…` folder of the new zip has a different name from yours.
- **Displayed number** (Status window, I key, "Version" line): the "page" is the version of `index.html` (it follows your copy); the "configuration" is the `version` key of `NOM.config.json`, which you can change by hand (the number is in `VERSION.txt` of the zip).
- **Presence server**: if you host it, replace `presence\presence_server.py` with the one from the new zip and restart it.

Tried (07/11/2026, Chromium on Linux): the current `index.html` opens without error a package whose config, zones and `default.json` date from 1.2.3; without `regions.json`, the map shows the message above. Not tried: Windows, other browsers, an update from a version other than 1.2.3.

## 11. Open the tools in a window, with shortcuts on the desktop

To avoid typing a command: a window offers the twelve tools, with the help of every option (`MANUAL.md` § 3.9). From the root of the repository:

```powershell
python .\dist\web3d_gui.py
```

Under the tool list, the "Examples" list offers basic uses of each tool: choosing one fills the fields; all that is left is to replace the example names with your own, then click Run.

For shortcuts on the desktop (one for the window, one per tool), first what would be created, writing nothing:

```powershell
python .\dist\web3d_gui.py --shortcuts --dry-run
```

then, if the paths suit you:

```powershell
python .\dist\web3d_gui.py --shortcuts
```

![The eight shortcuts](../images/raccourcis.png)

Running the same command again replaces the shortcuts. To remove them: `python .\dist\web3d_gui.py --remove-shortcuts`. Tried by Klaatou on Windows (08/11/2026).

## 12. Fix the sea of an already published region

Since 1.10.26, a conversion places the sea from the OAR's water level. For a region published before, or whose sea looks too high or too low, without converting it again (the command reads the water level in the OAR and writes it into the region's config; its zones do not move):

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --update -o "P:\_OpenSim\SL&OS\Web_3d\Sites\houses\houses.html" --shared-shell "P:\_OpenSim\SL&OS\Web_3d\Sites\index.html" --water-from "J:\...\houses.oar"
```

Then Ctrl+F5 in the page. Without the OAR at hand, give the height yourself with `--sea-m 9` instead of `--water-from ...`: the number is the one that the Settings "Sea height" slider shows when the sea looks right (same frame). The choice made with that slider stays specific to each visitor (in his browser): only the config fixes the page for everyone.

For a whole folder of OARs, each with a region of the same name in the site (not tried):

```powershell
Get-ChildItem "J:\...\OAR" -Filter *.oar | ForEach-Object { $n = $_.BaseName; python .\glb2html.py --update -o "P:\...\Sites\$n\$n.html" --shared-shell "P:\...\Sites\index.html" --water-from $_.FullName }
```

An OAR without `WaterHeight` is refused with a message: the loop goes on, and those regions are set with `--sea-m`. Tried (14/11/2026, Chromium under Linux, `tests/mer_auto.py`): the single command.

## 13. Lighten the textures of an already converted region

To choose the value without guessing, read the size table: `oar2glb.py` prints it at the end of each conversion, and `glb-stats.py` gives it for a GLB that already exists:

```powershell
python .\glb-stats.py "J:\...\NOM.glb"
```

Then try values without doing the conversion again: each trial writes a new file beside it, the original is never modified:

```powershell
python .\oar2glb.py --tex-only "J:\...\NOM.glb" --tex-size 1024
```

Look at the result (`NOM-tex1024.glb`), then copy the chosen file over the region's GLB in the site. `--tex-quality 60` adds a stronger JPEG compression without changing the pixels; transparent textures are only reduced by `--tex-size`. Details: manual § 3.12. Tried (13/11/2026, fake convoar and hand-made GLBs): not tried on a real GLB of several hundred MB.

## 14. Put a radio in a region

**I want visitors to hear a web radio when they pass by a spot in my region.** A "Radio" zone plays an Icecast or SHOUTcast stream (the same as an OpenSim parcel "music URL") to those who come within range in walk mode (`MANUAL.md` § 5.19).

You need: the address of a radio stream, your region already online (or ready to be), Edge or Chrome for the viewer.

1. **Choose the stream.** The address must start with `https://` (a page served over `https` refuses an `http` stream). Paste it in a tab: if the sound starts, the stream is readable. Some radios refuse to be played from another site (answer 403: the page will say "stream refused or unreadable"): take a radio whose owner accepts being played on a site, and check that you are allowed to broadcast it.
2. **Open the viewer** (`glb-viewer.html`), open the region's `.glb`, then **import its current zones** ("Import zones (.json)", the region's `NOM.zones.json` file), otherwise the export of step 5 would only hold the new zone (`SIMPLE_PROCEDURES.md` § 16, steps 1 and 2).
3. **Place the zone.** In the types menu, choose "Radio (Icecast / SHOUTcast stream within range)", then click on the ground where you want it (or, while walking, the P key). The marker (cone) shows that a radio is there.
4. **Fill in its fields**: "Stream address" (paste the address), then the **"Try the stream (5 s)"** button: it must say "Stream: playing (5 s)"; otherwise "Stream unreadable (cause)". A name (`label`) and the range in meters (20 by default, up to 200; the sound falls with distance).
5. **Export, replace the region's zones file, publish**: this is the procedure of **§ 16** (export, rename to `NOM.zones.json`, copy into the region folder, try at home, publish). Nothing else to copy for a radio: the sound comes from the stream.
6. **Try it online**: open the page (F5 or Ctrl+F5), switch to walk mode (F key), walk into the range. A first click or key is needed (browser rule). The "♪ Radio: NAME" line of the State block (I key) says what is happening. The volume is the "Sounds" box of Settings.
7. **The track title (optional).** On the presence server, a `presence_radios.json` file (JSON list of stream addresses) and the `--radios presence_radios.json` option (`MANUAL.md` § 10.25). A radio that does not write its titles in the stream: no title, the zone's name alone.

Several streams in the same zone (`radio`), distance display, tooltip: `MANUAL.md` § 5.19 and § 7.66.

Cover and link (optional, 1.12.26): the "Cover" and "Cover link" fields of the zone, shown in the Sound window when this radio speaks: `MANUAL.md` § 5.19.

A stream that does not play: `MANUAL.md` § 5.19, "The radio does not play?".

## 15. Put a playlist of my own sounds (mp3...) in a region

**I want visitors to hear my music (mp3, ogg, wav files...) when they pass by a spot.** A "Music" zone plays the files of a folder, in alphabetical order, in a loop (`MANUAL.md` § 5.20).

You need: your sound files (that you have the rights to), your region's folder (the one holding the `.glb`), Edge or Chrome for the viewer.

1. **Prepare the sounds folder.** In the region folder, create an `audio` sub-folder (or `medias\audio`, if the region has a `medias` folder) and put the files in it. **Number the names to fix the order**: `01-intro.mp3`, `02-vagues.mp3`, `03-finale.mp3`. Without numbers, the order is alphabetical; numbers count as numbers (`2` before `10`).
2. **Make the playlist** (`playlist.json`), with the command line, from the tools' `dist` folder: `python .\glb2html.py --audio-list "CHEMIN\NOM\audio"`, where `CHEMIN\NOM` is the region folder. It writes `playlist.json` in the `audio` folder: that is the list the page reads. Add `--dry-run` to see without writing. *Variant without the command line*: the "Update the list (playlist.json)" button of the zone's sheet (step 3) does exactly the same; no need to do both.
3. **Place the zone in the viewer.** Open `glb-viewer.html`, open the region's `.glb`, **import its current zones** ("Import zones (.json)", `NOM.zones.json`). Type "Music (sound files of a folder, played in a loop within range)", click on the ground (or P key while walking). In "Tracks folder", write only the sub-folder name: `audio`. Set the range (20 m by default, up to 200). Optional: "Try the first track (5 s)" checks that a sound plays (the viewer first asks for the region folder, once).
4. **Export, replace the region's zones file**: procedure of **§ 16**. The zone only holds `"folder": "audio"`, not the sounds.
5. **Put the sounds online**: copy the **whole** `audio` folder (the sounds **and** `playlist.json`) into the region folder on the host, next to `NOM.glb`, together with the same `NOM.zones.json` as in § 16. Without the `audio` folder online, the "♪ Music" line will say "playlist not found".
6. **Try it online**: open the page (F5 or Ctrl+F5), switch to walk mode (F key), enter the range: the "♪ Music: NAME — track" line of the State block (I key) gives the current track. A click or key is needed the first time. The volume falls as you move away, playback stops out of range and resumes at the track that was left.
7. **Later**: if you add, remove or rename a sound, **redo the list** (step 2) and copy the `audio` folder online again; the page reads the list each time the zone is entered, no page rebuild and no new zones file.

Radio, music and video never speak together: in Settings, the "Zone radio", "Zone music" and "Zone videos" boxes exclude each other, and the source nearest in metres speaks (`MANUAL.md` § 5.22). Optional cover and link (1.12.26): `MANUAL.md` § 5.20. Nothing plays? `MANUAL.md` § 5.20, "Does not play?".

**Doing a live in three steps (DJ).** A "Music" zone can have a waiting list that runs for everyone at the same place, and a "live" list that you start yourself: it mutes everything else in the zone (`MANUAL.md` § 5.20). You need the presence server, the **room key** (the one for speaker mode: `visits-key SALON` in the server console, keep it to yourself) and durations in the lists.

1. **Prepare.** Two folders next to the `.glb`, for example `audio` (the waiting list) and `dj` (the live); redo the list of **each**: `python .\glb2html.py --audio-list "CHEMIN\NOM\audio"` then the same line with `dj` (the list now holds the durations). In `NOM.zones.json`, the zone says `"music": "audio", "live": "dj"` (in the viewer: the "Shared list" and "DJ live" fields of the Music zone; or by hand). "On demand" variant: `"live": "https://MON-SITE/live/dj.mp3"`, a file at a fixed address: to change track you replace it under the same name, then click **Start** without retyping anything (`"live": true` if you prefer to give the address at each start). Put everything online (§ 16).
2. **Start.** Open the page. Creator: type the room key once in the **Voice** window (the browser keeps it): the **DJ** button of the bar shows up. Open the **DJ** window, **"Live playlist (DJ)"** section: optionally the remote file address, then **Start** (another visitor whom you **designated DJ** in that window starts without a key). Every visitor of the zone moves to your live, same position for all; **Pause** lets you talk (or **Resume**); when you talk in speaker mode, the music drops to 30%.
3. **Stop.** **Stop**, or the live ends by itself at the end of the list: the waiting list resumes where it is, as if nothing had happened.

**Chaining tracks without clicking (control desk).** For a live made of several files in a folder on your PC: set the zone to `"live": true`, open a console, and run `python regie.py --server ws://ADRESSE --room SALON --zone ID --dir "DOSSIER_DES_MORCEAUX" --publish "DOSSIER_DU_SITE\live" --url-base https://MON-SITE/region/live` (the room key is asked for). It copies each track into the site folder, starts the live and moves on to the next one by itself; **Ctrl+C** stops it. If the DJ had already started his list, it comes back at the end **in pause** where it was (he clicks Resume). Dry run: add `--dry-run`. Details: `MANUAL.md` § 5.20, "Control desk". **Without tracks** (1.15.45): the same control desk sends the orders of the DJ window (spotlights, radios, lists, live, microphones): `python regie.py --server ws://ADRESSE --room SALON --cmd "light projo1 off"` (or `--scenario FICHIER`, `--interactif`).

Nothing plays or "file length unreadable"? `MANUAL.md` § 5.20, "It does not play?" and "Live from a remote file".

## 16. Update the zones of a region already online

**I want to add, move or remove a zone (arrival, portal, sign, picture, radio, music) in an already published region.** A region's zones are in a single file, `NOM.zones.json` (NOM = name of the `.glb` without extension, in lower case). You **edit it in the viewer**, **export** it, **replace** the region's one, and **publish again**. The page does not have to be rebuilt (case A below).

**Which case is yours?** Look at the region folder:

- **A. Shared shell** (the case of the packages and of the demo): the region opens with `index.html?region=NOM` and its folder holds `NOM.glb`, `NOM.config.json` and `NOM.zones.json`. **This is the case described below.**
- **B. Tiled region**: a `NOM.tiles.json` and tiles instead of the `.glb`. The viewer has a button **"Save the zones in the region folder"** (Edge or Chrome) that writes `NOM.zones.json` for you and keeps the old one as `NOM.zones.bak.json` (`MANUAL.md` § 5.15): do steps 1 to 3, then this button instead of steps 4 and 5, and go on at step 6.
- **C. Standalone page** (a single `NOM.html` file, no `NOM.zones.json` next to it): the zones are inside the page. Rebuild the page with the same command as the first time, giving the exported zones: `--zones zones.json` (`MANUAL.md` § 6).

**The steps (case A)**

1. **Open the viewer**: the `glb-viewer.html` file (tools' `dist` folder) opens in Edge or Chrome by double-click. Open the region's `.glb`.
2. **Take the zones already placed**: **"Import zones (.json)"** button, then the region's **current** `NOM.zones.json`. **Do not skip this step**: the file exported at step 4 only holds what is in the viewer at that moment; without the import, the existing zones would vanish from the region.
3. **Edit**: add a zone (type, click on the ground or P key while walking), open its sheet to set it, or delete it (`MANUAL.md` § 5.2). For a picture: the files go in the region's `medias` sub-folder (`MANUAL.md` § 5.11); for music: the `audio` folder (§ 15); for a video screen: the videos (§ 17); a radio: nothing to copy.
4. **Export**: **"Export zones (.json)"** button. The browser downloads a file named `zones.json` into its downloads folder.
5. **Replace the region's file**: first **keep a copy** of the old `NOM.zones.json` (for example rename it `NOM.zones.avant.json`). Then rename the downloaded file to **`NOM.zones.json`** (exactly the old one's name) and copy it into the region folder, in place of the old one. Keep the exact name: the page only looks for that one.
6. **Try at home before publishing**: from the site folder, `python -m http.server 8000`, then open `http://localhost:8000/index.html?region=NOM`. The page reads `NOM.zones.json` again at each opening: **F5 is enough**, no page rebuild (unless you also change the page options, which are in `NOM.config.json`).
7. **Publish**: copy to the host, replacing, **only what changed**: `NOM.zones.json`, and depending on what you added the `audio` folder, the pictures of `medias`. With GitHub Pages, from the site folder: `git add -A`, `git commit -m "zones"`, `git push` (one command per line), then wait a minute or two.
8. **Check online**: open the public address, **Ctrl+F5** (the browser sometimes keeps the old file), switch to walk mode (F key) and go to the zone.

A mistake? Put the old file back (the copy of step 5) in place of `NOM.zones.json` and publish again.


## 17. Put a video screen in a region

**I want a screen on a wall to show a video (or a series of videos) when visitors come close.** A "Video" zone is a screen that plays within range, in a loop, muted or with sound (`MANUAL.md` § 5.21).

You need: your video files (H.264 mp4 is the most compatible; webm too; that you have the rights to), your region folder (the one with the `.glb`), Edge or Chrome for the viewer.

1. **Store the videos.** In the region folder, create a sub-folder `videos` (or `medias\videos` if the region has a `medias` folder) and put the files there. For **one single video**, put it in `medias` (or next to the `.glb`). **Number the names to set the order** of a list: `01-accueil.mp4`, `02-visite.mp4`.
2. **For a list: make `playlist.json`**, from the `dist` folder of the tools: `python .\glb2html.py --video-list "CHEMIN\NOM\videos"` (with `--dry-run`: shows without writing). *Variant without a command line*: the "Update the list (playlist.json)" button of the zone sheet (step 3). One single video: no list.
3. **Place the screen in the viewer.** Open `glb-viewer.html`, open the `.glb`, **import its current zones** ("Import zones (.json)", `NOM.zones.json`). Type "Video (screen on a wall)", click on the wall. **One single video**: write its name in "File or address of the video" (`clip` or `clip.mp4`). **A list**: leave that field empty and write `videos` in "Video folder". Set the width (height 0 follows the video), the range and, if you want sound, "Screen sound" ("with sound": only the closest screen speaks).
4. **Export, replace the zones file, put online**: procedure of **§ 16** (steps 4 to 8). Also copy the **whole** `videos` folder (the videos **and** `playlist.json`) into the region folder on the host.
5. **Try it**: open the page (F5 or Ctrl+F5), walk up to the screen: it loads then plays. **Click on the screen**: pause, then play. With a list, the **track bar** (previous, pause / play, next) shows under the screen when you hover over it. The sound needs a first click or key press in the page.
6. **Later**: adding, removing or renaming a video of a list: **redo `playlist.json`** (step 2) and copy the folder online again.

Nothing plays? The **Video** line of the diagnostic (State block, key I, "Copy the diagnostic") says why: file not found, not loaded yet, sound requested but muted. `MANUAL.md` § 5.21, "Not playing?".

**Variant: the screen opens a page, a portal or a command** (1.12.42). In the screen's form, the **"Screen action"** menu: "link" turns the video's title into a link in the bar under the screen (a click on the title opens the page); "portal" and "command" start when you walk up to the screen, at the "Trigger distance". The video is there to show what the action opens. `MANUAL.md` § 5.21, "Screen action".

**Variant: a shared screen that the DJ starts** (1.15.44). In the screen's form, the **"Shared screen (same picture for everyone)"** field: "yes, from the first visitor" (everyone sees the same picture at the same place, looping) or "yes, when the DJ starts it" (the screen waits for the **Start the video** button of the DJ window). You need the presence server and the **durations**: redo `playlist.json` with `--video-list` (a single video: nothing to do). On a shared screen, a click does not pause. `MANUAL.md` § 5.21, "Shared screen".

## 18. Place a 3D model on its own (a small `.glb`)

**I want to place an object (a statue, a radio set, a piece of furniture) in my region without redoing its model.** A "3D model" zone loads a `.glb` file where you want it, with its size and tilt (`MANUAL.md` § 5.23).

You need: your object's `.glb` file, your region folder (the one with the region's `.glb`), Edge or Chrome for the viewer.

1. **Put the file away.** Put it in the region folder (for example `statue.glb`).
2. **Place the model in the viewer.** Open `glb-viewer.html`, open the region's `.glb`, **import its current zones** ("Import zones (.json)", `NOM.zones.json`). Type "3D model (separate .glb file)", click where you want it, file name in "Model file (.glb)". **To see the model in the viewer**, click "Choose the region folder (model preview)" (Edge or Chrome) and pick the folder that contains the region's `.glb`: the viewer reads the model there, like pictures. Without this choice, the zone is placed anyway and exported correctly, but the model does not show in the viewer.
3. **Adjust**: "Size (1 = as is)", the two tilts (in degrees) and the orientation; tick "Solid (cannot be walked through)" if visitors must not walk through it.
4. **To make it do something** (for example a radio set placed on a radio zone), do not create a "3D model" zone: fill in the "Model file" field of the link, portal, command, radio or music form. A click on the model of a radio or of music opens the Sound window.
5. **Export, replace the zones file, put online**: procedure of **§ 16** (steps 4 to 8). Also copy the model's `.glb` file to the region folder on the host.
6. **Try it**: open the page (F5 or Ctrl+F5) and walk up: the model loads within 150 m of its zone. With many models, reduce that distance without rebuilding the page: `python .\glb2html.py --update --model-lazy 60` (see `MANUAL.md` § 9.3).

Nothing shows up? The browser console (F12) says "the model … could not be read": wrong file name, file missing online, or page opened from the disk (`file://`). `MANUAL.md` § 5.23.

### Variant: place the model without the viewer, by editing the file by hand

Same result by writing the zone by hand in `NOM.zones.json`, the zones file of the region. The page reads that file at each opening: `glb2html.py` is not needed, it only checks what you wrote.

1. **Keep a copy**: copy `NOM.zones.json` under another name in the same folder (for example `NOM.zones.avant.json`).
2. **Add the model entry** to the list of `NOM.zones.json` itself (in the region folder), with a text editor:

```json
{"id": "poste", "label": "Poste", "model": "poste.glb", "x": 3, "y": 0, "z": -4, "yaw": 0, "scale": 1.5, "solid": true}
```

   `x`, `y`, `z` are the origin of the `.glb`; `yaw` is in radians. For a radio set, add `"model": "poste.glb"` to the existing radio zone instead of creating a zone.
3. **Check (optional)**: `python .\glb2html.py -o "CHEMIN\DOSSIER\NOM.html" --zones-only --zones "CHEMIN\DOSSIER\NOM.zones.json"`. Here `-o` only says which region is meant: `NOM.html` does not need to exist and is not written, and the shared `index.html` shell is not touched. Since you give it the region's own file, the script **reads it without rewriting it**: it reports "zones already in place" and points out refused keys (for example `radius`, useless on a model alone). Nothing changes in your files, `private` zones stay.
4. **Copy the model's `.glb`** to the region folder, then try and publish as in § 16 (steps 6 to 8).

If you give `--zones-only` **another** zones file (a full list that you keep elsewhere), the script writes the region's `NOM.zones.json` as a **public version** (`private` zones removed) and keeps the old one as `NOM.zones.json.bak`. Likewise `--config-only`, `--update` and regeneration keep the old `NOM.config.json` as `NOM.config.json.bak` when they change it. Only one `.bak` is kept: the most recent.

## 19. Run a show with buttons (DJ scenes)

To change all the lights with a click (on, off, color, strength, movement), or to chain music and lights, without typing anything during the show.

1. **Place the spotlights**, if the region has none: **DJ** window, **Add for the DJ**, **+ Spotlight**. Adjust with the arrows, then **Save** (§ 36).
2. **Group them**: in the form of those that go together (**Settings…**), the same word in **Group**, for example `plateau`.
3. **Set the lights**: **DJ** window, **Set** button of a spotlight or of a group. Color (a name or the palette), strength, sweep.
4. **Make a scene of it**: **Menu**, **Zones**, **DJ scenes…**. Tick what must be lit, leave the **With color, strength and sweep** box ticked, give a name, **Save as a scene**. Do 3 and 4 again for each mood, then **Save**.
5. **For music and waits**, write the scenes by hand in `NOM.scenes.json`, next to `NOM.zones.json`: a scene has a `name` and a list `do` of commands, for example `"light @plateau off"` or `"light @plateau color red strength 200"`.
6. Copy the two files to your site, reload the page and open the **DJ** window: each scene has its **▶ Play** button.

**A scene does not light everything?** Each visitor sees eight spotlights at a time, the nearest to him. For a hall with more: **Menu**, **Objects**, **Zones**, **Lights…**, **Spotlights on together** (16 at most), then **Save**.

**The others do not see my colors?** The presence server must be 1.17.23 or later. To turn on and off, 1.15.70 is enough.

A complete example to copy: `DJ_TUTORIAL.md`, "Quick start". The same commands from a window of the PC: `DJ_TUTORIAL.md` § 7.3.

## 20. Drive a vehicle, or make an object drivable

**I want to drive a car, a motorcycle, a boat, a plane, a helicopter or a submarine.** Any visitor can do it, while walking (P or F key).

1. **Get on**: come within 6 m, click the vehicle, then **Drive (J)**, or press **J**.
2. **Drive**: arrows, or **W / A / S / D**. Change gear: **Shift + right arrow** (faster), **Shift + left arrow** (slower).
3. **Fly**: **Page Up** climbs, **Page Down** descends and lands. In a submarine, **Page Down** dives and **Page Up** comes up.
4. **Get off**: **J**.

Does it drive sideways? **Y**, at the wheel, turns its front by 90° at each press.

**I want an object without a script to be driven.** You must be the creator of the region: `"Creator": true` in `NOM.config.json`, or the room key kept by the browser.

1. Click the object, then **Make drivable**.
2. Choose the kind: **Car**, **Motorcycle**, **Boat**, **Flying craft**, **Helicopter** or **Submarine**. An arrow shows the front; correct it if needed.
3. Set the speed (**Slower**, **Faster**) and the engine noise, then **Try**.
4. **Driver's place**: at the wheel, long click on the avatar, move it, then **Keep this place for everyone**.
5. **Keep the setting in the file**: **Export region** or **Export tile** (in **Menu**, Objects group), and replace the file of the site. A new conversion of the OAR makes the GLB again: the setting is no longer in it.

**Set the vehicle** corrects a vehicle of the OAR in the same way. **No longer drivable** removes the setting. Details: `MANUAL.md` § 5.30.

## 21. Make a door openable

**I want a door without a script to open on a click** (house door, car door). You must be the creator of the region (§ 20). A scripted door of the OAR already opens: a click opens it, a long click shows its menu.

1. While walking, click the door. If it is part of a house or a car, first turn on **Element** in the bubble, then click the door leaf.
2. If the handle or the pane must follow: **Add a part**, then click it.
3. **Make openable**, then **Hinges on the left**, **Hinges on the right** or **Sliding**. The door moves at once, to show the result.
4. **Adjust the door**: **Reverse**, **Stays open** or closing after a few seconds, with or without noise, **Closed position**, **Opening** and **Hinge**.
5. **Double door**: set one leaf, then the other, then **Link to the previous door**.
6. **Keep the door in the file**: **Export region** or **Export tile** (in **Menu**, Objects group), and replace the file of the site. An object exported alone keeps its doors too.

A door made in one piece with its wall cannot open. Details: `MANUAL.md` § 7.72.

## 22. Sit, lie down, set the place of your avatar

**I want to sit on a seat, a bench or a bed.** Any visitor can do it, while walking.

1. Click the object, within 15 m, then **Sit**. Almost all objects have this button; on a wall or a carpet, it comes last.
2. **Set the place**: switch to third person, then **long click on your avatar**. A pad opens: turn, move forward, move back, **Up**, **Down**, tilt, **Precise** for small steps.
3. **Lie down**: button of the same pad.
4. **Done** closes the pad. The browser remembers the place for this seat.
5. **Stand up**: move forward, or **Space**.

The dances and poses of the OAR are not taken over; to dance: § 31. Details: `MANUAL.md` § 7.70.

## 23. Turn off a fire, a lamp or a sound

**I want to put out a fire or mute a noise.** Any visitor can do it, and it is for everyone; everything comes back when the room empties.

- **A fire, a candle, a smoke, a fountain**: click it, within 15 m; another click lights it again. The sound and the light follow.
- **A scripted lamp**: click the lamp, or its switch.
- **All the fires**: **Display** button, at the top right, then **Put out all fires**.
- **An ambient sound**: **Display**, tick **Sounds**, then click the marker of the sound.
- **All the sounds, for yourself only**: **N** key.

**I want to remove a sound for good** (creator of the region, § 20).

1. Tick **Sounds** in the Display panel, then long click on the marker or the disc of the sound, and **Delete**. A mistake is undone in **Menu**, **Deleted**, with **Restore**.
2. **Menu**, **Export the zones**: the page downloads `NOM.zones.json`.
3. Copy this file to the folder of the region, in place of the old one, and publish. The sound does not come back at the next conversion of the OAR.

Details: `MANUAL.md` § 5.32, § 7.45 and § 7.72.

## 24. Find the doors, vehicles, seats and teleporters of a region

**I want to know what there is to do in a region.** **Display** button, at the top right.

1. Tick one or several kinds: portals and teleporters, doors, lamps, vehicles, seats, sounds, clickable zones, or **All**. The 30 nearest marks are seen through the walls, with their name and distance.
2. **Distance**: keep only the nearest ones.
3. **Go there**: long click on a mark, then **Go closer**.
4. **Teleporters of the OAR**: **L** key, group **Panels of the region**; a click on a line takes you there.
5. **Take a picture**: **Clean screen** hides all the buttons; **Esc** brings them back.

Does a region in tiles look empty in the distance? **Detailed scenery**, in the **Quality** box: **Far** or **Very far** (needs more graphics memory). The windows move by their title and grow by their bottom right corner. Details: `MANUAL.md` § 7.45.

## 25. Export an object, rework it in Blender, put it back

**I want to modify an object in Blender without losing its doors or its engine.**

1. In the page, **Settings**, untick **Compress GLBs**: Blender does not read all compressed files.
2. Click the object, within 6 m, then **Export**. To leave a part aside (the base of a car): **Element**, click the part, **Delete**, then untick **Element**, click the object and **Export**.
3. In Blender, import the `.glb` and rework it. Do not join a door to the rest (Ctrl+J) nor apply its transformations (Ctrl+A): it would no longer open.
4. In the glTF export of Blender, tick **Include > Data > Custom Properties**.
5. In the page, tick **Compress GLBs** again, then **Menu**, **Import GLB**, and place the object with the pad.

**Is the file refused, too heavy?** The limit is 50 MB, counted after compression when **Compress GLBs** is ticked. If it is still refused, reduce the size of its images. Details: `MANUAL.md` § 7.72 and § 7.73.

## 26. Add the doors, vehicles, fires or lights to regions already converted

**I want my old regions to benefit from the new features, without converting everything again.** `oars2site.py` reads the OARs again and redoes a single file per region; neither the GLB nor the settings change. To be run from the `dist` folder, one command per kind:

```powershell
python .\oars2site.py "CHEMIN\OARs" "CHEMIN\Sites" --vehicles-only
```

| Option | What it redoes |
| --- | --- |
| `--doors-only` | doors and drawers, with their noises |
| `--lights-only` | lights, clickable lamps and switches |
| `--teleports-only` | teleport panels |
| `--vehicles-only` | vehicles |
| `--slides-only` | objects that change picture |
| `--effects-only` | fires, smokes and fountains on click |
| `--sounds-only` | ambient sounds: adds the missing ones |

A region already done is skipped; `--force` redoes it.

**Are objects missing high up or around the region** (converted before 1.16.15)? `--missing-objects` converts again only the regions concerned, keeping their settings and their zones. It takes longer. With `--dry-run`, it lists them without doing anything.

Details: `CONVERT_OARS.md` § 11.

## 27. List the scripts of my OARs

**I want to know which scripts my OARs contain, and what works in the page.** `scripts_oar.py` reads the OARs without changing anything, from the root of the repository:

```powershell
python .\tools\scripts_oar.py "CHEMIN\OARs" --site "CHEMIN\Sites" --sortie "CHEMIN\scripts_oar.html"
```

1. Open the page obtained (in French): each script is **Repris** (works), **En partie** (partly), **Non repris** (does not work) or **Sans objet** (nothing to see or hear), with filters by region and by effect.
2. Clicking a place opens the region in front of the object, if the site is served.
3. The next times, `python .\tools\scripts_oar.py` is enough: it only reads the new or changed OARs.

The AI assistant of the home page reads this page: make it again after adding a region. Details: `CONVERT_OARS.md` § 12.

## 28. Install the AI assistant on my home page

**I want an AI to answer the questions of my visitors.** `assistant_server.py` receives the question, searches the documentation of Web_3d and has an AI answer, with the links. It knows Web_3d and the map of your site: regions, creators, categories, descriptions, and where the people are.

You need: a computer or a VPS that is always on, Python 3.8 or later, and an AI: your own (`llama-server`, or another program that speaks like OpenAI), or a free account at Groq or OpenRouter, which gives a key.

1. **Copy two files** to the same folder: `dist/assistant_server.py`, and `docs/samples/assistant.sample.json` renamed to `assistant.json`.
2. **Fill in `assistant.json`**: in `origins`, the address of your site (`https://...`, without a final slash); in `services`, your AIs, in the order in which to try them, each with its key in `key`. Delete those you do not have. This file holds your keys: never publish it.
3. **Check the AIs**: each AI must show `[OK]`.

```powershell
python .\assistant_server.py --check
```

4. **Ask a trial question**:

```powershell
python .\assistant_server.py --question "How do I fly in a region?"
```

5. **Make it reachable in `https`**, through a relay: a Cloudflare tunnel or Tailscale Funnel to `http://localhost:8766`. Then run it with the header of the relay: `CF-Connecting-IP` for Cloudflare, `X-Forwarded-For` for Tailscale. Without it, all the visitors count as one.

```powershell
python .\assistant_server.py --proxy-header CF-Connecting-IP
```

6. **Add the question to your page**, with the address of the relay in place of `ADRESSE_ASSISTANT`:

```html
<form id="q"><input id="t" maxlength="300" size="50"><button>Ask</button></form><div id="r"></div>
<script>
const A = 'https://ADRESSE_ASSISTANT', r = document.getElementById('r');
document.getElementById('q').onsubmit = async e => {
  e.preventDefault(); r.textContent = '...';
  try {
    const x = await fetch(A + '/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: document.getElementById('t').value, lang: 'en' }) });
    const d = await x.json(); r.textContent = x.ok ? d.answer : 'No answer for now.';
    for (const s of d.sources || []) {
      const a = document.createElement('a'); a.href = s.url; a.textContent = s.title; r.append(document.createElement('br'), a);
    }
  } catch (_) { r.textContent = 'Assistant unreachable.'; }
};
</script>
```

**Later**: it restarts by itself when `assistant.json` or the program changes; **r** then **Enter**, in its window, restarts it too. It reads the documentation on GitHub again once a day.

**It does not know my regions?** When it starts, its window must say "Map: N regions". If not, write in `map`, in `assistant.json`, the folder of your site on the disk, the one that contains `regions.json` (`\\` in place of each `\`). The creators and the descriptions come from `categories.json` (`MANUAL.md` § 9.23).

**No answer?** Its window says why, AI by AI. "Tokens used up by the reasoning": put a larger `max_tokens` in `extra`. Refusal 403: the address of the site is missing in `origins`. Details: `MANUAL.md` § 10.32.

## 29. Write a zone by hand in `NOM.zones.json`

**I want to add a radio, music, a link, a portal, a picture or a video by editing the JSON file, without the viewer.** The page reads `NOM.zones.json` at each opening: nothing has to be built again (except a standalone page, § 16, case C).

1. **Keep a copy** of `NOM.zones.json`, in the folder of the region. If it does not exist, create it with `[` and `]`.
2. **Take the position**: in the page, while walking, go to the wanted place, open the help (**H** key), choose **[x, y, z]** next to **Copy my position**, then click that button.
3. **Paste one of the blocks below** between the brackets `[` and `]` of the file, with a comma between two zones and none after the last. Replace `pos` with the copied position. The `id` is unique: lower case, digits, `-` and `_`.
4. **For a picture or a video**, add about 1.6 to the second number of `pos`: it is the centre of the picture, not the ground. `yaw` turns it, in radians (1.57: a quarter turn).
5. **Save, then F5** in the page. Publish the file, and those it names.

**A radio (`radio`: the name, then the address of the stream)**

```json
{
 "id": "ma-radio",
 "label": "Radio",
 "pos": [68.2, 39.0, -823.3],
 "radius": 20,
 "radio": [["Radio", "https://ADRESSE/flux"]]
}
```

**Music (`music`: the folder of the sound files, with its `playlist.json`)**

```json
{
 "id": "ma-musique",
 "label": "Music",
 "pos": [68.2, 39.0, -823.3],
 "radius": 20,
 "music": "audio"
}
```

**A link to a site (`link`), on a board**

```json
{
 "id": "mon-site",
 "label": "Web",
 "pos": [68.2, 39.0, -823.3],
 "shape": "board",
 "link": "https://ADRESSE/"
}
```

**A portal to another region (`portal`)**

```json
{
 "id": "vers-atoll",
 "label": "Atoll",
 "pos": [68.2, 39.0, -823.3],
 "trigger": "both",
 "cone": true,
 "portal": "https://ADRESSE/index.html?region=Atoll/Atoll"
}
```

**A picture on a wall (`image`)**

```json
{
 "id": "tableau-1",
 "label": "Atoll",
 "pos": [68.2, 40.6, -823.3],
 "yaw": 0,
 "image": "medias/1.jpg",
 "w": 1.5
}
```

**A video screen (`video`)**

```json
{
 "id": "ecran-1",
 "label": "Clip",
 "pos": [68.2, 40.6, -823.3],
 "yaw": 0,
 "video": "medias/clip.mp4",
 "sound": true,
 "w": 3
}
```

No zone left in the page? A comma or a quotation mark is missing: put the copy back. All the keys: `REFERENCE_JSON.md` § 11.4. For a 3D model: § 18.

## 30. Choose your avatar, or bring your own

**I want to change my avatar.** Any visitor can do it.

1. **Settings** (**O** key), Avatar part.
2. Choose male, female or other, then click a thumbnail: woman, man, fox or simple shape.
3. **Size**: from 0.20 to 5 m. **Walk**: the avatar's own, or relaxed (on female, the female walk applies by itself).

**I want to come with my own avatar.** You need a **GLB** or **VRM** file with a skeleton, for example a Grab3D character.

1. Settings, **My avatar (GLB)…**, then **Choose a file…**.
2. The page checks it and shows it at rest, walking, running and sitting. If it walks sideways: **Fix the direction**.
3. **Use this avatar**.

- **Where the file goes**: it stays in the browser. During the visit, a lighter copy goes through the presence server so that the others see it; it is forgotten when you leave. On another site, you must choose it again.
- **Weight**: above 15 MB or 100,000 triangles, the page warns that the display may slow down.
- **Another outfit**: it is another file. The clothes are part of the avatar.

**The avatars of the others slow my page down.** Settings, Light rendering, **Personal avatars of the others**: nearby (20 m) or none.

**The woman, the man and the fox are missing on my site?** Copy the `avatars` folder of `dist` next to `index.html`. Details: `MANUAL.md` § 7.69.

## 31. Dance, place a dance orb

**I want to dance.** Click a dance orb. One step, or another click, stops. Without an orb: in third person, long click on your own avatar, then choose the dance.

**I want to place an orb.** You must be the creator of the region (§ 20) or the appointed DJ.

1. While walking, click **Dance orb**: in the **DJ** window, or in **Menu**, Objects group, if there is no DJ window.
2. Place it with the arrows, then **U** to put it down.
3. **Choose the dance**: long click on the orb. There are ten dances, the same one for all its dancers.
4. **Keep it** when everyone has left: **Menu**, **Modified**, **Keep** box (creator).
5. **Remove it**: the same button, which has become **Remove the dance orb**.

**A radio or sound object can also make people dance** (a radio set with a radio or music zone): click it, then **Make people dance** (creator).

In a standalone page without a presence server, the visitor is alone: he can place the orb himself. Details: `MANUAL.md` § 7.69.

## 32. Go through a wall

**I am stuck, or a door does not open.** Any visitor can do it, and it only applies to him.

1. While walking: **Menu**, Move around group, **Walk through walls**.
2. Move forward: the walls and the objects no longer stop you. The floors, the storeys, the steps and the ramps still carry you.
3. **Back to normal**: click the label "Through walls ✕", at the top of the screen. Leaving walk mode turns it off too.

Details: `MANUAL.md` § 7.69.

## 33. Put a region in a single file

**I want to give my region to someone, without a web site.** He receives an `.html` file, double-clicks it and walks around.

1. Open `glb-viewer.html`, from the `dist` folder, in the browser.
2. **Open glTF folder**, and choose the folder of the region: its doors, its lights and its vehicles will be in the page. With the `.glb` alone, they would not.
3. Click **Export standalone HTML**.
4. **Check**: double-click the file you get.

The same thing on the command line, from the `dist` folder:

```powershell
python .\glb2html.py "CHEMIN\NOM\NOM.glb" -o "CHEMIN\NOM.html"
```

- **Lighter**: untick "Offered avatars, dances and orb in the standalone HTML", or add `--no-avatars` to the command (2.7 MB less).
- **What is not in it**: the pictures of the image zones, the models placed separately, the music lists and the ambient sounds. Choose a region that does not depend on them.
- **Region in tiles**: not possible, a single GLB is needed.
- **After a change**: make the file again.

Table of the differences with a site page: `MANUAL.md` § 6.19.

## 34. Having Orbia, the AI guide, come to my regions

**I want an AI in my region, answering in the chat.** You need the assistant of § 28, already running, and your presence server in 1.16.98.

1. **Choose a key**: a password of at least 8 characters, without spaces or accents, used for nothing else. It stands in place of `CLE` below.
2. **On the machine of the presence server**: replace `presence_server.py`, add `--guide-key CLE` to its start command (`lance_presence.sh`, for example), then restart it.
3. **On the machine of the assistant**: copy `dist/orbia.py` and `dist/assistant_server.py` into the folder of the assistant.
4. **In `assistant.json`**, add a comma after the last line, then, with the name of the region as it is on the map:

```json
"guide": { "key": "CLE", "regions": ["Nom de la région"] }
```

5. **Check**: each line must start with `[OK]`.

```powershell
python .\orbia.py --check
```

6. **Start it**, in a second window, the one of the assistant staying open:

```powershell
python .\orbia.py
```

7. **Enter the region** and wait 15 to 25 seconds, then write in the chat: "Orbia, who created this region?".

**All the regions**: `"regions": ["*"]`. **Not in this one**: `"noGuide": true` in its `config.json`. **Stopping it**: **Ctrl + C** in its window. **Restarting it**: **r** then **Enter**.

**Giving it more memory**: it remembers the visitors. In `assistant.json`, for a local AI with a large context, add for example `"memory": 24000` (characters; 1,500 without this setting). With "Orbia, forget me", it no longer uses it for this visitor; the log stays whole.

**It does not come?** Its window says why. Details: `MANUAL.md` § 10.33.

## 35. Placing an object in a region (importing a GLB)

**I want to place an object here, put or add an object in the region I am visiting**: a piece of furniture, a chair, a car, a statue. Any walking visitor can do it, unless the creator has forbidden it.

1. **Have the object in a `.glb` file**, of 50 MB at most. Some sites give them for free: `GLB_RESOURCES.md`.
2. While walking, stand in front of the wanted spot.
3. **Menu**, at the bottom left, then **Import GLB**, and choose the file. The object arrives in front of the avatar.
4. **Place it** with the pad that opens: move forward, raise, turn, change the size.
5. **Take it again later**: click the object, then **Pick up**. **Remove it**: click, then **Delete**.

The other visitors see it at once. It disappears when the region empties, unless the creator keeps it. To find one's objects again at the next visit: **Menu**, **Versions**, save on one's disk.

**The Import GLB button is missing?** Either the region forbids it, or a DJ is active: visitors change nothing during that time. **File refused, too heavy?** § 25.

Details: `MANUAL.md` § 7.72 and § 7.74.

## 36. Adding, moving or setting a portal, a picture or a light in my region

For the creator, without going through the viewer. With Edge or Chrome, the page opened by the address of the site.

1. Open the region, walk to the place.
2. **Menu**, **Zones**: a label appears on each zone.
3. **Click the label** of the zone to move. Its name shows at the top of the pad.
4. **Move it** with the arrows; **Precise** to go by the centimeter. **Undo the changes of this zone** puts it back as before.
5. **Save**: the first time, choose the folder of the region, the one that holds `NOM.zones.json`, and accept the change.
6. **Close**. Visitors see the change when they reload the page.

**To add one**:

1. For a screen or a model, first copy the file into the folder of the region.
2. Stand in front of the place. For a picture, look at the wall.
3. **Menu**, **Zones**, then choose the kind in **Add a zone**.
4. Fill in the form: name, file or address. The result shows at once.
5. Adjust the place with the arrows, then **Save**.

**To place an image from one's PC**:

1. Stand in front of the wall, then **drag the image** from its folder to the wall, in the page. Or **Menu**, **Zones**, **Place images…**.
2. Adjust the place with the arrows.
3. **Save**: the image is copied to the `medias` folder of the region.

Several images dropped together make a slideshow.

**To make the light of a spotlight move**: choose it, look at the floor or the wall, **Add a point to the sweep**, look elsewhere, start again. Speed: in **Settings**.

**To set the sea**: **Menu**, **Zones**, **Sea…**: level, color, waves. A cellar is flooded? Aim at its floor, **Add a hole here**, set the radius; several holes for a long cellar. Then **Save**.

**To see the beams of the spotlights**: **Menu**, **Objects**, **Zones**, **Lights…**: tick **The region opens at night**, set the beams. Then **Save**.

**To change one**: choose it, then **Settings**. **Copy** makes a second one next to it, **Delete** removes it.

**The Zones button is missing?** It takes `"Creator": true` in `NOM.config.json`, or the room key. **A mistake?** The previous file is next to it, under the name `NOM.zones.bak.json`.

Details: `MANUAL.md` § 7.77.

## 37. Making a region private, with a password

**I want only the people who have the password to enter my region.** To do on the PC that has the folder of the site, with Edge or Chrome.

1. Enter the region as its creator (`"Creator": true` in `NOM.config.json`, or room key).
2. **Menu**, **Private region**.
3. Type the password, then **Save**. The first time, choose the folder of the region.
4. Give the address and the password to the guest.

**Taking the access back after the visit**: same window, a new password. The old one no longer works.

**Opening it again**: same window, **Open to all**.

**Is it still on the map?** Run `python glb2html.py --scan-sites SITES_FOLDER`.

This keeps the curious out; the files of the region are not encrypted. Details: `MANUAL.md` § 7.78.
