# Creating and managing your region

*03/11/2026. For anyone who wants to put an OpenSim region in a web page: the path in order, from the simplest to the most complete. The § numbers refer to `MANUAL.md`. In the commands, `CHEMIN` is a path and `NOM` the name of the region.*

## To begin: a region in a single file

A whole region can fit in a single `.html` file. A double click on it, and you walk around: nothing to install, no site, no network. You can send it to a friend.

1. You need the region as a `.glb` (§ 1.2 to start from an OAR).
2. Open `glb-viewer.html`, from the `dist` folder of the repository, in the browser, and load the `.glb` in it. Region converted from an OAR: use **Open glTF folder** instead and choose its folder, to keep its doors, its lights and its vehicles.
3. Click **Export standalone HTML**.
4. Double-click the file you get.

The same thing on the command line:

```powershell
python glb2html.py "CHEMIN\NOM.glb" -o "CHEMIN\NOM.html"
```

The rest of this guide is for going further: a site, several regions, other visitors.

## 1. Getting your region in 3D

### 1.1 The simplest: a ready-made package

Three packages are on the releases page of the GitHub repository. Nothing to install to visit; the small local server needs Python 3.7 or later.

- `galerie-photos.zip`: a 3D photo gallery, ready to fill.
- `region-simple.zip`: an example region; you put your own `.glb` in it under the name `site\region.glb` to see it in the browser. It is also the simplest way to try a GLB you have just made (§ 1.2).
- `salle-concert.zip`: a 3D concert hall, with a show to start with one click (screen, spotlights, music), a DJ console that plays radios and five large pictures.

In each package, `lancer-…` opens the region (`.bat` on Windows, `.sh` on Linux, `.command` on macOS) and `renommer-…` changes its name. Each package also has its own map (`carte.html`, with the thumbnail `site/vignette.jpg` and the card `site/regions.json`): a presentation page for the region, which the creator completes with his other regions. The package's `README.txt` and `readme.html` detail everything.

### 1.2 From your OAR: `oar2glb.py` (Windows; Linux with Mono)

An OpenSim region backup (`.oar`) becomes a `.glb`, written next to the OAR.

- You need Python 3.8 or later and **convoar**, already supplied in `dist/convoar/` of this repository (a copy of the `dist` folder of `github.com/Misterblue/convoar`, without the debug files; `convoar.exe` alone does not work, it needs the DLLs of that folder: if you move `oar2glb.py`, take that folder with it), with .NET Framework 4.8, already present on Windows 10 and 11.
- Linux: `oar2glb.py` runs convoar with Mono (tried on Debian 13, small regions; packages to install: manual, § 3.11). macOS: not tried.

```powershell
python oar2glb.py "CHEMIN\NOM.oar" --convoar "CHEMIN\convoar\dist\convoar.exe"
```

To try it: copy the GLB to `site\region.glb` of the `region-simple` package (§ 1.1). Options and troubleshooting: § 15.

### 1.3 Heavy region: split it into tiles

Beyond about 150 MB (350 MB before compression) or 20 million triangles, the page must load the region in pieces. `--analyse` says whether to split, without writing anything:

```powershell
python glb2tiles.py "CHEMIN\NOM.glb" --analyse
```

The splitting, with the compression that makes the files about half the size (Node required):

```powershell
python glb2tiles.py "CHEMIN\NOM.glb" --compress
```

Details: § 4.1 and § 4.2.

## 2. Placing the zones: the viewer `glb-viewer.html`

The viewer opens in the browser; you open your `.glb` in it and place the zones: arrival point, portals, panels, links, images (chapter 5). It saves `NOM.zones.json`, to put next to the page. An image can be an animated GIF (manual § 5.11).

## 3. Making the page: `glb2html.py`

Two forms of page:

- **Standalone**: a single file `NOM.html` that contains everything, model included. Opens with a double click, easy to send, but everything must be redone at each change. Differences with the site page: § 6.19.
- **With a shell** (`--shared-shell`): an `index.html` shared by all the regions of the folder, plus `NOM.glb`, `NOM.config.json` and `NOM.zones.json`; address `index.html?region=NOM`. To be preferred: several regions, settings that can be changed without redoing everything, tool updates, "About", world map.

```powershell
python glb2html.py "CHEMIN\NOM.glb" --shared-shell -o "CHEMIN\site\NOM.html" --title "Ma région"
```

| Option | Role |
|---|---|
| `-o` | file of the page (its name gives the name of the region) |
| `--shared-shell` | page with a shared shell |
| `--title` | title shown in the tab (§ 6.11) |
| `--sea-y` | height of the sea |
| `--presence-url`, `--room`, `--chat` | presence server, room, chat (§ 5) |
| `--tiles` | region split into tiles (§ 8) |
| `--update` | bring a page up to a new version of the tools without retyping anything |

All the options: `docs/REFERENCE_OPTIONS.md`.

## 4. Publishing

- Copy the page folder to a web host (GitHub Pages or any web server). A page with a shell does not open with a double click (only the standalone page does); to try it at home:

```powershell
python -m http.server 8000
```

  then open `http://localhost:8000/index.html?region=NOM`.
- File names in lowercase: a host tells capitals apart. The readable name goes in `title`.
- Optional: a presentation of the region in `NOM.about.fr.txt` (§ 6.10) and a world map (`--scan-sites`, § 9.9).

## 5. The other visitors: presence

Seeing the other walkers and chatting needs a presence server: that of a host who welcomes you (note `CREATEURS.md`, in English `CREATORS.md`), or your own (`presence_server.py`, `PROCEDURES.md` § 6 and § 11). Walkers can also write to each other privately (private messages, "Ignore": manual § 7.25); the server refuses them with `--no-dm` (manual § 10.27). Moved objects are also seen by the other walkers, one holder at a time (manual § 10.31).

Everyone chooses his avatar in the Settings, or brings his own (manual § 7.69). For the offered avatars and the dances to be there, also copy the `avatars` folder of `dist` next to `index.html`.

## 6. The tools and their role

All are in the `dist` folder of the repository.

| Tool | Role |
|---|---|
| `oar2glb.py` | OAR to GLB (Windows, with convoar) |
| `glb-stats.py` | quick analysis of a GLB (weight, extent, distribution), without loading it whole |
| `glb2tiles.py` | splits a big GLB into tiles, compression with `--compress` |
| `glb-viewer.html` | see a GLB, place the zones |
| `glb2html.py` | makes the page, updates it (`--update`), updates the map (`--scan-sites`) |
| `index.html` | the shared shell of the regions |
| `carte.html` | the world map as a page on its own |
| `presence_server.py` | presence server: positions, chat, moderation |
| `assistant_server.py` | optional AI assistant of the home page: answers the visitors' questions (manual § 10.32) |
| `orbia.py` | Orbia, the AI guide in the regions, next to `assistant_server.py` (manual § 10.33) |
