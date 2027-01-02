# Documentation index

This page says **which document to read for what**. The French documents carry the same content under other names: `VUE_ENSEMBLE.md`, `MANUEL.md`, `PROCEDURES_SIMPLES.md`, `CREATEURS.md`, `DEVELOPPEMENT.md`, `CONVERTIR_OARS.md`, `HISTORIQUE.md` and `TUTO_DJ.md`; `GUIDE.md`, `PROCEDURES.md`, `REFERENCE_JSON.md` and `INDEX.md` keep the same name. The "§" numbers are those of the headings of the document quoted.

## 1. Where to start

1. `README.md` (at the root): what the project is and the quick start.
2. `OVERVIEW.md`: what works, what has been tried or not, what remains to be done.
3. `GUIDE.md`: the getting-started guide, from the region to the published page.

## 2. By task

| I want to… | Where to read |
| --- | --- |
| get a region in 3D with nothing to install | `GUIDE.md` § 1.1; `PROCEDURES.md` § 12 |
| put my OpenSim region online, from start to finish: add it, put it on a web site | `GUIDE.md` § 1.2, § 3 and § 4 |
| convert my OAR to GLB | `GUIDE.md` § 1.2; `MANUAL.md` § 3; `PROCEDURES.md` § 1 |
| handle a heavy region (tiles) | `GUIDE.md` § 1.3; `MANUAL.md` § 4 and § 8; `PROCEDURES.md` § 2 |
| compress the regions already converted, in tiles or in a single GLB | `MANUAL.md` § 4.2; `SIMPLE_PROCEDURES.md` § 5 |
| extract objects (buildings, furniture...) from a region | `MANUAL.md` § 3.7; `SIMPLE_PROCEDURES.md` § 6 |
| extract objects from an inventory (IAR) | `MANUAL.md` § 3.8; `SIMPLE_PROCEDURES.md` § 6 |
| turn a folder of OARs into a web site, one region after the other | `CONVERT_OARS.md` |
| fix the sea of an already published region | `SIMPLE_PROCEDURES.md` § 12; `MANUAL.md` § 3.13 |
| lighten the textures of a region | `SIMPLE_PROCEDURES.md` § 13; `MANUAL.md` § 3.12 |
| rebuild the overview, the view from afar, of the tiled regions without converting them again (`--overview-site`) | `SIMPLE_PROCEDURES.md` § 5; `MANUAL.md` § 4.1.6 |
| know the list of the types of zones, the kinds of zones one can place to make or create my region | `MANUAL.md` § 5 |
| place zones (arrivals, portals, signs, pictures) | `GUIDE.md` § 2; `MANUAL.md` § 5; `PROCEDURES.md` § 5 |
| put, place or add a radio, a web radio in a region (`radio` key, track title) | `SIMPLE_PROCEDURES.md` § 14 (step by step); `MANUAL.md` § 5.19 and § 10.25 |
| put, place or add my own music (mp3...) in a region (`music` key, playlist) | `SIMPLE_PROCEDURES.md` § 15; `MANUAL.md` § 5.20 |
| do a DJ live (shared waiting list, live started from the page, pause) | `SIMPLE_PROCEDURES.md` § 15 ("a live in three steps"); `MANUAL.md` § 5.20 |
| drive the lights, the sounds and the tracks from a window of the PC (control desk) | `DJ_TUTORIAL.md` § 7.3 |
| run a region as a DJ (quick start, commands, scenes, zone syntaxes, lists built with the scripts, control desk): tutorial for the DJ and creator's memo | `DJ_TUTORIAL.md` |
| change live the color, the strength or the movement of a spotlight, for everyone | `DJ_TUTORIAL.md` § 3.1; `MANUAL.md` § 5.25 |
| prepare a light show: group the spotlights, keep color, strength and sweep in a DJ scene | `SIMPLE_PROCEDURES.md` § 19; `DJ_TUTORIAL.md` § 5.6 |
| create from the DJ window a spotlight, a list of tracks, a radio or a video screen | `DJ_TUTORIAL.md` § 3; `MANUAL.md` § 7.77 |
| light more than eight spotlights at a time, or fewer if the page is slow (`maxSpots` key, "Spotlights together") | `MANUAL.md` § 5.25; `REFERENCE_JSON.md` § 11.3 |
| see the beams of the spotlights in the air, as with smoke, set them or turn them off (`beams` key) | `MANUAL.md` § 5.25; `DJ_TUTORIAL.md` § 5.5 |
| set the night, the lighting and the beams of the region in the page ("Lights…") | `MANUAL.md` § 7.77 |
| let the visitors try the DJ window, one at a time, in front of everyone (`djDemo` key, `--dj-demo` option) | `MANUAL.md` § 5.20; `DJ_TUTORIAL.md` § 3.7 |
| a spotlight no longer lights behind a wall, or not at all | `MANUAL.md` § 5.25 |
| put, place or add a video screen, a video on a wall (`video` key, video list) | `SIMPLE_PROCEDURES.md` § 17; `MANUAL.md` § 5.21 |
| cycle through the images of a folder on a picture, for everyone at the same time (`imageFolder`, `every`, `fade`, `shuffle` keys) | `MANUAL.md` § 5.24 |
| place a small `.glb` model on its own (`model` key, solid, `--model-lazy`) | `SIMPLE_PROCEDURES.md` § 18; `MANUAL.md` § 5.23 |
| place a spotlight (`light` zone, `--ambient`, aim point sweep) | `MANUAL.md` § 5.25; `REFERENCE_JSON.md` § 11.4 |
| turn the OAR's lights on in the page (in tiles too), set their strength, light more of them at once, widen their range, choose their starting strength (`--oar-light`), make fullbright objects glow, read them again without convoar (`--lights-only`) | `MANUAL.md` § 5.26 and § 3.4; `REFERENCE_JSON.md` § 11.3 and § 11.13; `CONVERT_OARS.md` § 9 |
| see a region at night, impose night on everyone (`--night`, `night on`) | `MANUAL.md` § 5.27; `REFERENCE_JSON.md` § 11.3 |
| open the doors and drawers of an OAR (click, long click, `--doors-only`) | `MANUAL.md` § 5.28 and § 3.4; `CONVERT_OARS.md` § 11; `REFERENCE_JSON.md` § 11.15 |
| make the pumps, drones and shuttles of an OAR move (programmed movements) | `MANUAL.md` § 3.4; `REFERENCE_JSON.md` § 11.16 |
| put a region in a single `.html`, to open with a double click or to send (standalone page); what it contains or not | `GUIDE.md`, first part; `SIMPLE_PROCEDURES.md` § 33; `MANUAL.md` § 6.18 and § 6.19 |
| open a link in a floating window, YouTube included (`frame` key) | `MANUAL.md` § 5.7.1 |
| understand which sound source speaks, mute the sound (Sound window, N key) | `MANUAL.md` § 5.22 and § 7.66 |
| write or edit a zone by hand in `NOM.zones.json` (JSON block of a radio, music, link, portal, picture, video), without the viewer | `SIMPLE_PROCEDURES.md` § 29; `REFERENCE_JSON.md` § 11.4 |
| update the zones of a region already online (export, replace `NOM.zones.json`, publish) | `SIMPLE_PROCEDURES.md` § 16; `MANUAL.md` § 5.15 |
| build or update the page | `GUIDE.md` § 3; `MANUAL.md` § 6; `PROCEDURES.md` § 3, § 4 and § 8; `SIMPLE_PROCEDURES.md` § 1 |
| set the tab title, rename a tiled region | `SIMPLE_PROCEDURES.md` § 2 and § 3 |
| publish, update the online demo | `GUIDE.md` § 4; `SIMPLE_PROCEDURES.md` § 7 |
| know what the visitor can do (keys, flight, chat) | `MANUAL.md` § 7; `PROCEDURES.md` § 10 |
| take / drive an object (click on the object, U, J, move pad, Y, flight, tiles) | `MANUAL.md` § 7.70; `PROCEDURES.md` § 10 |
| choose one or several parts of an object (Element, Shift + click, Expand) | `MANUAL.md` § 7.72; `PROCEDURES.md` § 10 |
| add, create, move, set, copy or delete a portal, a picture, a screen, a sound, a light or an arrival point in one's region, from the page; drop an image from one's PC there; make a spotlight move (sweep); set the sea, remove the water from a cellar | `SIMPLE_PROCEDURES.md` § 36; `MANUAL.md` § 7.77 |
| make a region private, with a password at the entrance, and change it | `SIMPLE_PROCEDURES.md` § 37; `MANUAL.md` § 7.78 |
| place, put, add or import an object, a piece of furniture, a GLB in a region (any visitor, unless forbidden) | `SIMPLE_PROCEDURES.md` § 35; `MANUAL.md` § 7.72 |
| delete, make ghost, restore an object | `MANUAL.md` § 7.72; `PROCEDURES.md` § 14 |
| find a changed, moved or deleted object again, go and see it (**Modified** list, **See** button) | `MANUAL.md` § 7.74 |
| export an object, a tile or the corrected region, and replace the GLB | `MANUAL.md` § 7.73; `PROCEDURES.md` § 14 |
| be recognised as creator (`Creator`, room key), remove the Export button (`noExport`) | `MANUAL.md` § 7.72; `REFERENCE_JSON.md` § 11.3 |
| see a moved object, already taken | `MANUAL.md` § 10.31 |
| drive a car, a motorcycle, a boat, a plane, a submarine; change gear | `SIMPLE_PROCEDURES.md` § 20; `MANUAL.md` § 5.30 |
| make an object drivable, set a vehicle and the driver's place (creator) | `SIMPLE_PROCEDURES.md` § 20; `MANUAL.md` § 5.30; `REFERENCE_JSON.md` § 11.22 |
| make a door without a script openable, a car door; set its hinge (creator) | `SIMPLE_PROCEDURES.md` § 21; `MANUAL.md` § 7.72 |
| sit, lie down, set the place of my avatar | `SIMPLE_PROCEDURES.md` § 22; `MANUAL.md` § 7.70 |
| change my avatar, bring my own avatar (GLB, VRM), set its size or its walk | `SIMPLE_PROCEDURES.md` § 30; `MANUAL.md` § 7.69 |
| find, get or download GLB objects, 3D models to make my region: sites, licences | `GLB_RESOURCES.md` § 2 |
| find, download or make a free avatar: sites, licences | `GLB_RESOURCES.md` § 3 |
| make my own objects | `GLB_RESOURCES.md` § 4 |
| find, download OARs, ready-made OpenSim regions | `GLB_RESOURCES.md` § 5 |
| dance, place a dance orb, choose the dance | `SIMPLE_PROCEDURES.md` § 31; `DJ_TUTORIAL.md` § 3.8; `MANUAL.md` § 7.69 |
| go through a wall (Walk through walls) | `SIMPLE_PROCEDURES.md` § 32; `MANUAL.md` § 7.69 |
| find a button (Menu) | `PROCEDURES.md` § 10; `MANUAL.md` § 7.69 |
| put out or light a fire, a candle, a lamp, all the fires; mute an ambient sound | `SIMPLE_PROCEDURES.md` § 23; `MANUAL.md` § 5.32 and § 7.45 |
| delete or remove a sound from my region for good, export the sounds (creator) | `SIMPLE_PROCEDURES.md` § 23; `MANUAL.md` § 7.72 and § 7.73 |
| locate the doors, vehicles, seats, sounds through the walls (Display); hide the buttons for a picture (Clean screen) | `SIMPLE_PROCEDURES.md` § 24; `MANUAL.md` § 7.45 |
| take a teleporter of the OAR (Panels of the region, L key) | `SIMPLE_PROCEDURES.md` § 24; `MANUAL.md` § 5.29 and § 7.24 |
| see the scenery farther in a region in tiles (Detailed scenery) | `MANUAL.md` § 7.45 |
| rework an object in Blender and put it back; an imported GLB refused because too heavy (50 MB, Compress GLBs) | `SIMPLE_PROCEDURES.md` § 25; `MANUAL.md` § 7.72 and § 7.73 |
| add doors, lights, teleporters, vehicles, pictures, fires, sounds to the regions already converted (`--doors-only`, `--lights-only`, `--teleports-only`, `--vehicles-only`, `--slides-only`, `--effects-only`, `--sounds-only`) | `SIMPLE_PROCEDURES.md` § 26; `CONVERT_OARS.md` § 11 |
| get back the objects high up or around a region already converted (`--missing-objects`) | `SIMPLE_PROCEDURES.md` § 26; `CONVERT_OARS.md` § 11 |
| list the scripts of my OARs, working or not (`scripts_oar.py`) | `SIMPLE_PROCEDURES.md` § 27; `CONVERT_OARS.md` § 12 |
| link several regions with a world map | `MANUAL.md` § 9; `PROCEDURES.md` § 7; `SIMPLE_PROCEDURES.md` § 4 |
| sort the regions of the map by categories, with their description (`categories_carte.py`) | `MANUAL.md` § 9.23; `REFERENCE_JSON.md` § 11.17 |
| understand why the map shows no nicknames | `MANUAL.md` § 9.22; `PROCEDURES.md` § 7; `SIMPLE_PROCEDURES.md` § 4 |
| open the tools in a window, create shortcuts on the desktop | `MANUAL.md` § 3.9; `SIMPLE_PROCEDURES.md` § 11 |
| convert an OAR that contains PBR (OpenSim 0.9.3) | `MANUAL.md` § 3.10 |
| convert an OAR on Linux (Mono) | `MANUAL.md` § 3.11 |
| set the metal reflections (PBR) in the page | `MANUAL.md` § 7.65 |
| remove the "Made with Web_3d" icon | `MANUAL.md` § 7.62 |
| type the names key of the map | `MANUAL.md` § 9.16 |
| set the sea height in the page | `MANUAL.md` § 9.19 |
| install the AI assistant on my home page, set its AIs and its keys, restart it (`assistant_server.py`) | `SIMPLE_PROCEDURES.md` § 28; `MANUAL.md` § 10.32; `REFERENCE_JSON.md` § 11.23 |
| have an AI come to my region, Orbia, to answer in the chat; refuse it (`orbia.py`, `noGuide`) | `SIMPLE_PROCEDURES.md` § 34; `MANUAL.md` § 10.33; `REFERENCE_JSON.md` § 11.23 |
| let the AI assistant know my regions, their creators and their visitors (`map` key) | `MANUAL.md` § 10.32; `REFERENCE_JSON.md` § 11.23 |
| ask a question, get help | the Discord server: https://discord.gg/BDG9r5gXwr |
| see other visitors, chat, moderate | `GUIDE.md` § 5; `MANUAL.md` § 10; `PROCEDURES.md` § 6 |
| write privately to a visitor, ignore someone or stop ignoring him; refuse private messages (`--no-dm`) | `MANUAL.md` § 7.25 and § 10.27 |
| locate another visitor, join him ("Visitors" window) | `MANUAL.md` § 7.71 |
| go back to the place before a jump, find a visited place again, keep the same history on several sites | `MANUAL.md` § 7.75 |
| save to one's disk what one changed in a region, restore it, take one's imported objects to another region | `MANUAL.md` § 7.76 |
| install the presence server on a VM | `SIMPLE_PROCEDURES.md` § 8; `PROCEDURES.md` § 11 |
| make the presence server public without showing my IP address | `PROCEDURES.md` § 11 |
| welcome a creator on my server | `SIMPLE_PROCEDURES.md` § 9; `MANUAL.md` § 10.10 |
| use somebody else's presence server | `CREATORS.md` |
| open a `hop://` link | `PROCEDURES.md` § 13 |
| build the ready-to-use packages (zips) | `PROCEDURES.md` § 12 |
| update a package that is already published | `SIMPLE_PROCEDURES.md` § 10 |
| understand a failure | `PROCEDURES.md` § 9; `MANUAL.md` § 12 |

## 3. References

| I am looking for… | Where |
| --- | --- |
| all the options of every tool, in English and in French | `docs/REFERENCE_OPTIONS.md`; the tool's `--help` |
| the meaning of each field of a JSON file | `REFERENCE_JSON.md` |
| a complete example of each JSON file | folder `docs/samples/` |
| the French option names from before v43 | `REFERENCE_JSON.md` § 11.11 |

## 4. The state of the project and the work on the code

| I want to know… | Where |
| --- | --- |
| what has been tried, and what has not | `OVERVIEW.md` § 2 |
| what changed, and when | `CHANGELOG.md` (at the root); `HISTORY.md`; `MANUAL.md` § 13 |
| how to apply a delivery, build, test, publish a version | `DEVELOPMENT.md` § 1 to § 5 |
| how to edit the README diagrams | `DEVELOPMENT.md` § 6 |
| what the project protects, from what, and the security rules not to break | `THREAT_MODEL.md` |
| the technical state to resume the work | `REPRISE.md` (at the root) |
