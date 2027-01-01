# DJ tutorial

*Written on 08/12/2026 for version 1.15.47, completed on 09/12/2026 (1.15.73: quick start, spotlight groups, scenes) and on 01/01/2027 (1.17.22: spotlights, sweeps and scenes set in the page; 1.17.23: spotlights set live; 1.17.26: color, strength and sweep in the scenes and the control desk). French version: `../fr/TUTO_DJ.md`.*

This document serves two people (the section "What the DJ mode can do" below is for everyone):

- **the DJ**: the person who runs a region live (music, videos, lights, radios, microphones). He only needs parts 1 to 3;
- **the creator**: the only one who edits the region's JSON files, builds the playlists with the scripts and puts the content online. Parts 4 to 8 are his **memo**. They are only useful to the DJ if the DJ is also the creator.

A "playlist" is not a zone type: it is a **music zone** (or a **video screen**) whose list is shared by all visitors.

---

## Quick start: a first show in 10 minutes

A small show ready to copy: one **music**, **three spotlights** and **three buttons** (Intro, Show, End) that do the sequences for you. You copy, change a few words, click.

**Before you start**: your region is online with its shared shell (`index.html?region=NOM`), and the presence server is running **version 1.15.70 or later** (an older server ignores spotlight groups without saying anything).

**1. The sounds.** Put two or three mp3 files in a folder `audio`, next to the `.glb`. Then a single command, which writes the list the page will read (`CHEMIN\NOM` is your region's folder):

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --audio-list "CHEMIN\NOM\audio"
```

**2. The music and the lights.** Open `NOM.zones.json` (next to the `.glb`) and add these four zones to the list, separated by commas. If the file does not exist yet, copy the block as it is:

```json
[
 { "id": "scene", "label": "Scène", "x": 0, "y": 15, "z": 0, "radius": 20,
   "music": "audio", "sync": "dj" },
 { "id": "projo-g", "label": "Projecteur gauche", "x": -4, "y": 14, "z": -8, "light": true,
   "intensity": 3, "aim": [-4, 9, -11], "group": "plateau" },
 { "id": "projo-d", "label": "Projecteur droit", "x": 4, "y": 14, "z": -8, "light": true,
   "intensity": 3, "aim": [4, 9, -11], "group": "plateau" },
 { "id": "projo-face", "label": "Projecteur de face", "x": 0, "y": 14, "z": 8, "light": true,
   "intensity": 3, "aim": [0, 9, -8] }
]
```

- `scene` is the music: it only starts when **you** decide (`"sync": "dj"`), and it is heard within 20 m of this point.
- `projo-g` and `projo-d` make up **a group** (`"group": "plateau"`): a single order turns them on or off together. `projo-face` is alone.
- Change `x`, `y`, `z` so the stage is in your region: in the viewer, click where you want it (the coordinates of the touched point are shown); for a spotlight, add 4 to `y`.
- **Simpler, once the page is online**: move the zones and set the spotlights in the page, with arrows (5.5).

**3. The buttons.** Next to `NOM.zones.json`, create a file `NOM.scenes.json`:

```json
[
 { "name": "1 Intro",
   "do": ["light @plateau off", "light projo-face off"] },
 { "name": "2 Spectacle",
   "do": ["light projo-face on", "wait 2", "light @plateau on", "perm scene start"] },
 { "name": "3 Fin",
   "do": ["perm scene stop", "light @plateau off", "wait 3", "light projo-face off"] }
]
```

Each scene is a button; its `do` lines are played one after the other. `light @plateau off` turns off the group `plateau`, `perm scene start` starts the music, `wait 2` waits 2 seconds. The names `projo-face` and `scene` are the `id` of the zones: write them exactly the same.

A scene that only turns spotlights on and off can also be made in the page, without writing anything (5.6). Music and waits, as here, are written by hand.

**4. Put it online.** Copy to your site, next to the `.glb`: the folder `audio`, `NOM.zones.json` and `NOM.scenes.json`. Reload the page (F5).

**5. Become DJ.**

1. In the presence server console, type `visits-key SALON` (`SALON` is the `room` of your page) and copy the key shown.
2. In the page, open the **Voice** window and paste the key in its field: the **DJ** button appears in the bar.
3. Open **DJ**, then click **Me DJ**.

**6. Play.** In the DJ window, **Scenes** section, click **▶ Play**:

1. on "1 Intro": the spotlights go out, the room is dark;
2. on "2 Spectacle": the front spotlight comes on, two seconds later the other two, and the music starts;
3. on "3 Fin": the music stops, the lights go out.

Open the page in a second tab: you see what the visitors see, at the same moment. During a scene, its button becomes **■ Stop**.

**It does not work?**

- No **DJ** button: the key is not entered (step 5).
- No **Scenes** section: `NOM.scenes.json` is not online, or the page is a stand-alone page (scenes need the shared shell).
- A scene marked "(error)": hover its button, the tooltip gives the faulty line (most often a misspelled `id`).
- The spotlights of the group do not react: the server is too old, put the `presence_server.py` of `dist\` back in service.
- The music does not start: the list `audio/playlist.json` has no durations, redo step 1.

**To go further**: a video screen (5.4), a radio (5.3), a live (5.2), or the same commands typed in a console (part 7).

---

## What the DJ mode can do

The DJ mode controls the sound, the picture and the light of a region **for all visitors at the same time**. Everything goes through the presence server, which gives everyone the same clock: two visitors who arrive at different moments hear and see the same thing at the same place (within 1.2 s; the page re-aligns itself every second).

### Sound

| Feature                 | What it gives                                                                                                                                                                                                                                                                | The DJ                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| **Zone music**          | a list of sound files played in a loop within range of a zone; each visitor plays it on his own                                                                                                                                                                              | nothing to control                         |
| **Shared waiting list** | the same list, but **played at the same place for everyone**; it starts at the first visitor, or only when the DJ starts it                                                                                                                                                  | starts / stops                             |
| **DJ live**             | a track or a list (a folder, or **a remote file at a fixed address** that the creator replaces) that **goes in front of** the waiting list, the radio, the video screens and the other music of its zone; played once, then the waiting list resumes where the clock puts it | starts, pauses, resumes, stops             |
| **Automatic chaining**  | the control desk plays the files of a folder on the creator's PC one after another, without clicking, as a live                                                                                                                                                              | starts from the console                    |
| **Radios**              | the streams of the radio zones                                                                                                                                                                                                                                               | **cuts / restores** the radio for everyone |
| **Voice**               | the DJ mutes the audience microphones; when he speaks in speaker mode, the music drops to 30 %                                                                                                                                                                               | mutes / unmutes the microphones            |

### Picture

| Feature           | What it gives                                                                                                                                                | The DJ             |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ |
| **Video screen**  | a video file or a list (folder), played on a screen of the region, with or without sound; each visitor sees it on his own                                    | nothing to control |
| **Shared screen** | the same list, **same picture at the same place for everyone**, chaining its videos by itself; it starts at the first visitor, or only when the DJ starts it | starts / stops     |

### Light

| Feature        | What it gives                                                                                | The DJ         |
| -------------- | -------------------------------------------------------------------------------------------- | -------------- |
| **Spotlights** | fixed or sweeping (the sweep follows the shared clock: every visitor sees the same movement) | turns off / on, changes the color, the strength and the movement, alone or by group |

### Dance

| Feature | What it gives | The DJ |
| --- | --- | --- |
| **Dance orb** | an orb placed in the region; a click on it makes the visitor dance, and all its dancers make the same movement | places, moves, removes, chooses the dance |

### Commands: three ways to give them

- **The DJ window of the page** (parts 2 and 3), with the mouse, live.
- **The scenes** (3.7): a button of the DJ window that plays a series of commands by itself, written in advance in a file.
- **The control desk** (part 7): the same orders typed in a console or read from a **scenario** (a series of commands with waiting times), to prepare a show in advance.

### What it does not do

- **No track choice** in a shared list: it follows the clock, there is no next or previous track (the ⏮ ⏭ buttons are hidden, and a click on a shared screen does not pause it).
- **No video live**: a shared screen is started and stopped, it does not receive a file on the fly (the fixed-address live is for sound only).
- **No volume control by the DJ**: the volume is each visitor's own (page settings), and gets quieter with distance.
- **Radio, music and video never speak together** for a visitor: the source closest in metres speaks (`MANUAL.md` § 5.22). Only the live goes in front of the others in its zone. A visitor who unticked "Zone music" does not hear the live.
- **The presence server is required**: without it, a shared `"first"` waiting list or screen plays like an ordinary zone, and a `"dj"` waiting list or screen stays silent.
- Nothing is remembered after the server restarts (lights, radios and lists go back to their starting state).

The DJ's own voice (the microphone) is handled separately, in the **Voice** window (speaker mode).

---

## 1. What to know before starting (DJ)

- **The room key is the creator's business, not the DJ's.** The creator enters it (once, in the **Voice** window) and **appoints** the DJ. An appointed DJ controls everything **without a key**: do not give it to him, he does not need it.
- **The presence server is required**: the DJ's orders go through it. Without a connection, the buttons answer "No connection to the presence server".
- **Everything you do is seen by all visitors of the room**: a light turned off is off for everyone, a video that is started starts at the same place for all.
- The settings stay **in the server's memory** while it runs: if the server restarts, spotlights light up again with the creator's settings, radios come back, lists stop.

## 2. Opening the DJ window

In the page's toolbar, the **DJ** button opens the **DJ window**. It only appears for the creator (remembered key) and for the appointed DJ. The same commands are also in the **Voice** window, "DJ" section (collapsible).

At the top:

| What you see                         | For whom                                  | What it does                   |
| ------------------------------------ | ----------------------------------------- | ------------------------------ |
| "No DJ", "DJ: NAME" or "DJ: me"      | everyone                                  | who is DJ right now            |
| **Me DJ**                            | creator only                              | you become DJ yourself         |
| **Designate DJ** (next to a visitor) | creator only                              | you appoint this visitor as DJ |
| **End DJ**                           | creator, and the appointed DJ for himself | no more DJ                     |
| room key field                       | creator only                              | to fill in once                |

So the appointed DJ sees neither the key field, nor "Me DJ", nor "Designate DJ": only "End DJ" and the commands below. The window takes the height of its content.

**Nothing to control in the region?** (1.17.25) At the bottom of the window, the creator has **Add for the DJ**: **+ Spotlight**, **+ Music**, **+ Radio**, **+ Video screen**.

1. Stand in front of the spot, then click. The zone comes in front of you and its form opens: name, color, folder of sounds, address of the stream…
2. Adjust its place with the arrows.
3. **Save**, then choose the folder of the region. **Close** brings back to the DJ window.
4. The visitors see the zone by reloading the page (F5).

The music and the screen are placed so as to wait for the DJ (`"sync": "dj"`). They need a `playlist.json` with durations (6).

## 3. The DJ's commands

Each command sits **on the line of the zone it controls**, button at the end of the line. A section (spotlights, radios, waiting lists and lives, video screens) only appears if the region contains at least one zone of that kind; with no music zone that has a live or waits for the DJ, the Playlists part is reduced to a message.

### 3.1 Spotlights

One line per spotlight: "NAME: spotlight on" with **⏻ Turn off** / **💡 Turn on**. The button toggles. A sweeping spotlight (see 5.5) keeps its sweep on the shared clock: turned off then on again, it rejoins the movement of the others without starting over.

**Groups**: spotlights that have the same `group` key (5.5) are gathered on **one line**: "Group plateau: 2 / 2 on", with **⏻ Turn all off** (as long as one spotlight of the group is on) or **💡 Turn all on**, and a triangle ▸ that unfolds the group's spotlights one by one. Spotlights with no group keep their own line.

**Color, strength and movement** (1.17.23): the **Set** button, on the line of a spotlight or of a group, opens a small window. Everyone sees the result at once.

- **Color**: a click on a shade (red, blue, purple…), or on the **palette** (1.17.26): the hue from left to right, light at the top, dark at the bottom. The name of the color and its code are written below it.
- **Strength**: the slider; 100 % is the normal strength.
- **Sweep**: **▶ Start the sweep** sets the light in motion, **■ Stop the sweep** leaves it where it is, the slider sets the speed. With no path prepared by the creator (5.5), it circles around the aimed point.
- **Creator's settings**: everything goes back to what it was.

A dot (**Set ●**) marks a changed spotlight. Nothing is kept: when the region empties, the lights go back to the creator's settings. A presence server 1.17.23 or later is needed.

### 3.2 Radios

One line per radio zone: "NAME: radio playing" with **⏹ Cut the radio** / **▶ Play the radio again**. The button toggles. It cuts the radio **for all visitors**, without touching the stream itself.

### 3.3 Playlists: the waiting list and the live

Two kinds of lines, depending on the music zone:

**The waiting list** (zone with `"sync": "dj"`): under the name of the zone, a line "Waiting list: running / stopped" with a single button, **▶ Start the waiting list** or **⏹ Stop the waiting list** depending on the state (1.17.35). The waiting list is the background list: it loops, at the same place for everyone. Before your "Start", the zone is silent ("waiting for the DJ").

**The live** (zone with a `live` key): under the name of the zone, a line "Live: stopped / running / paused" with:

- **▶ Start**: starts the live for all visitors of the zone. It **goes in front of** the waiting list, the radio, the video screens and the other music **of its zone**; even for who was listening to the radio (1.17.36); outside the zone, nothing changes;
- **⏸ Pause** / **⏵ Resume**: freezes the position for everyone (you can talk) then restarts where it stopped;
- **⏹ Stop**: the live ends, the waiting list resumes **where the clock puts it**, as if nothing had interrupted it;
- a **Remote file** field (if the zone allows it): the `https://…` address of a sound file; it replaces the live folder. See 5.2 for the "fixed address" way.

The live plays **only once**, then ends by itself at the end of its list. If the durations are missing from `playlist.json`, a message warns you: the live will not be played for the visitors (a list without durations cannot be shared).

### 3.4 Video screens

For a `"sync": "dj"` video screen: under the name of the zone, a line "Video: running / stopped" with a single button, **▶ Start the video** or **⏹ Stop the video**. All visitors see the same picture at the same place in the list, and the list chains its videos by itself. A shared screen has no pause and no next track on click: the DJ decides.

### 3.5 Audience microphones

**Mute the audience mics**: a checkbox of the DJ window, visible only to the appointed DJ. The creator also finds it, as a **Mute the audience microphones** / **Unmute the audience microphones** button, in the **Voice** window, "DJ" section. A speaker or a DJ must be in the room: otherwise the mute would not hold, and the message says so. When you speak in speaker mode, the music drops to 30 %.

### 3.6 When it does not work

| Message                                | Cause                                                   |
| -------------------------------------- | ------------------------------------------------------- |
| "No connection to the presence server" | the page is not (or no longer) connected to the server  |
| "Room key refused" (creator)           | wrong key; the key is the one from the room's visit log |
| "Too many key attempts: wait a minute" | too many wrong keys in a row                            |
| "No live running for this zone"        | Pause / Resume / Stop with no live                      |

### 3.7 Scenes: one button, several commands

If the region has a file `NOM.scenes.json` (5.6), the DJ window shows a **Scenes** section: one **▶ Play** button per scene. The scene sends its commands one after the other, as if you were clicking yourself. While it plays, its line says "2 Spectacle: line 3 / 4", its button becomes **■ Stop** (the rest is not played) and the other buttons are disabled. **Closing the page stops the scene.** A command that cannot be sent (the connection is lost, for example) stops the scene and says so.

**Letting the visitors try** (1.17.35): `"djDemo": true` in `NOM.config.json`, and `--dj-demo SALON` when starting `presence_server.py`. One visitor at a time takes the DJ window, and everyone sees their effects. This is the setting of the concert hall (`salle-concert.zip` and the demo). Without a presence server, each one tries for themselves only. A scene that cuts the radio (`radio ZONE off`) must be followed, at the end of the show, by a scene that gives it back (`radio ZONE on`).

A badly written scene is marked "(error)" and disabled; the tooltip of its button gives the faulty line. The file is read again each time the DJ window is opened (not during a scene): to fix a scene, copy the file online again, then close and reopen the window.

### 3.8 Dance orb

1. In walk mode, at the place you want, click **Dance orb** in the DJ window. The orb arrives in front of you.
2. Place it with the arrows, then **U** to put it down.
3. **Choose the dance**: long click on the orb. There are ten dances; changing it changes the dance of all the dancers.
4. The visitors click the orb to dance; one step, or another click, stops them.
5. **Remove the dance orb**, at the same place of the window, deletes it for everyone.

The appointed DJ can place it even if the objects of the region cannot be changed. The orb disappears when the region empties, unless the creator ticks **Keep** in **Modified**. A presence server 1.16.79 or later is needed, and the `avatars` folder next to the page.

---

## 4. Creator's memo: the key, the roles, the server

- **The room key** is obtained **once** in the server console: `visits-key SALON` (SALON is the `room` value of the page configuration). Keep it to yourself.
- You enter it in the **Voice** window (the browser remembers it). It is never written to the server log.
- **Appointing a DJ**: DJ window, **Designate DJ** next to the visitor. To take control back: **End DJ**.
- **Too many wrong keys** blocks the address for a minute.
- The page, the zones and the presence server must talk about the **same room** (`room`).
- The DJ's settings (lights turned off, radios cut, lists started) are **per room** and **in memory**: 64 at most for turned-off spotlights, 64 for cut radios, 64 for lists (waiting lists, lives and shared video screens together).

## 5. Creator's memo: zone syntaxes

A region's zones are in `NOM.zones.json`, a list `[ ... ]`; each zone is written between braces. They are placed and exported with the viewer (`glb-viewer.html`); what follows is for reading or writing them by hand. Missing keys take their default value. More details: `REFERENCE_JSON.md`.

### 5.1 Music: a folder, everyone on his own

```json
{
 "id": "ambiance",
 "label": "Musique d'ambiance",
 "x": 50, "y": 22, "z": -45,
 "radius": 20,
 "music": "audio"
}
```

`music` is the **name of the subfolder** (next to the `.glb`) that contains the sounds **and** `playlist.json` (see 6). Without `sync`, each visitor plays the list **on his own**.

### 5.2 Shared music: waiting list and live

The waiting list starts at the **first visitor** (`"sync": true` or `"first"`), then loops even with nobody there:

```json
{ "id": "scene", "label": "Stage", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": true }
```

The waiting list only starts at the **DJ's request** (`"sync": "dj"`):

```json
{ "id": "scene", "label": "Stage", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": "dj" }
```

**Live**: the `live` key has three forms. It makes the zone shared (`sync` then defaults to `true`).

| Form                                     | What it means                                                                                                               |
| ---------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `"live": "dj"`                           | a second **folder** (`dj`) with its sounds and its `playlist.json`                                                          |
| `"live": "https://MON-SITE/live/dj.mp3"` | **a remote file at a fixed address**: to change track, you **replace it under the same name**, then the DJ clicks **Start** |
| `"live": true`                           | no folder, no address: the DJ types the file's address at each start                                                        |

Complete example: waiting list at the DJ's request, and a folder live:

```json
{ "id": "scene", "label": "Stage", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": "dj", "live": "dj" }
```

Requirements: a reachable **presence server**, and **durations** in each `playlist.json` (otherwise the zone plays as before, each visitor on his own, with a message in the "Music" line). For a remote-file live, the file must be served over `https` if the page is.

List written directly in the zone (without `playlist.json`):

```json
{ "id": "cafe", "label": "Cafe", "x": 52, "y": 22, "z": -45, "radius": 15,
  "music": "", "tracks": ["01-intro.mp3", "https://ADRESSE/son.mp3"] }
```

Names are relative to the region, or `http(s)://` addresses (500 at most). A list written this way has no durations: it cannot be shared.

Optional cover and link: `"poster": "audio/cover.jpg"`, `"posterLink": "https://ADRESSE/album"`.

### 5.3 Radio: streams

```json
{ "id": "console", "label": "Console DJ", "x": 0, "y": 15, "z": 8, "radius": 25,
  "radio": [
    ["Jazz", "https://ADRESSE/jazz"],
    ["Rock", "https://ADRESSE/rock", {"gain": 0.6}]
  ] }
```

The name first, then the stream address; an optional third element gives `poster`, `link`, `frame`, `gain` (stream volume) and `desc`. The DJ can **cut / restore** this radio for everyone (3.2). The "live DJ" plugged into a stream of a broadcast server belongs to the server (option `--live`, `MANUAL.md` § 10.29): it is not this tutorial.

### 5.4 Video screens

One file, with sound:

```json
{ "id": "ecran-clip", "label": "Bienvenue", "x": 20, "y": 24, "z": -40, "yaw": 3.14,
  "video": "clip.mp4", "sound": true, "w": 4 }
```

A list (folder with `playlist.json`):

```json
{ "id": "ecran-liste", "label": "Videos of the region", "x": 25, "y": 24, "z": -40, "yaw": 3.14,
  "radius": 30, "video": "", "videoFolder": "videos", "w": 3.2 }
```

**Shared screen** (1.15.44): add `sync`, as for music.

| Value               | Effect                                                                                      |
| ------------------- | ------------------------------------------------------------------------------------------- |
| absent              | each visitor sees his own playback                                                          |
| `true` or `"first"` | the list starts at the first visitor in range, loops, same position for everyone            |
| `"dj"`              | nothing plays before the DJ's **Start the video**; **Stop the video** stops it for everyone |

```json
{ "id": "ecran-dj", "label": "Stage screen", "x": 0, "y": 18, "z": -12, "yaw": 0,
  "radius": 30, "video": "", "videoFolder": "videos", "w": 6, "sync": "dj" }
```

Requirements: presence server, and **known durations**. For a list of several videos, they come from `playlist.json` (made with `--video-list`, see 6); for a **single** video (`"video": "clip.mp4"`), the page takes the file's own duration. Without a clock (offline), a `"first"` screen plays like an ordinary screen, a `"dj"` screen stays stopped.

### 5.5 Spotlights

**In the page** (1.17.11 to 1.17.19), without touching the file. You must be the creator, on a computer, walking:

1. **Menu**, **Zones**. In the list **Add a zone…**, choose the spotlight; or click the label of an existing spotlight.
2. The arrows move it. **Move the aimed point**: they then move the lit spot.
3. **Settings**: color, intensity, range, angle, group.
4. **To make it sweep**: look at the floor or a wall (a cross marks the center of the screen), then **Add a point to the sweep**. Look elsewhere, start again. A click on the number of a point chooses it, to move it or delete it. Speed, back and forth or loop: in **Settings**.
5. **Save**, then choose the folder of the region. With Edge or Chrome, `NOM.zones.json` is written there and the previous one kept; elsewhere, the file is downloaded. Then copy it to your site, if it is at a host.

**Eight spotlights light at a time** for each visitor (1.17.27; four before): the nearest to him. The number is changed in **Settings**, **Spotlights together** (16 at most), and for the whole region with the `maxSpots` key of `NOM.config.json`. In light rendering: four, and only if the visitor ticks **Lights** again. The DJ window says so when more spotlights are on than your page shows.

**The beams show in the air** (1.17.30), above all at night: impose the night (3.1) or open the region at night. The stronger the spotlight and the narrower its angle (8 to 12 degrees), the sharper the beam. Each visitor can set the effect: **Settings**, **Spotlight beams**.

Creator: everything is set in **Menu**, **Objects**, **Zones** (1.17.31). With no zone chosen, **Lights…**: night, base lighting, beams, number of spotlights. With a spotlight chosen, **Settings**: **Visible beam**. A wall stops the light and the beam: a spotlight goes in front of the wall or below the ceiling, not inside.

**In the file.** Fixed, aimed at a point:

```json
{ "id": "projo1", "label": "Stage spotlight",
  "x": 1.8, "y": 14, "z": -8, "light": true,
  "color": "#ffd9a0", "intensity": 3, "range": 25, "angle": 30,
  "aim": [1.8, 9, -11.65] }
```

Sweeping between two points (the source does not move):

```json
{ "id": "projo2", "x": 1.8, "y": 14, "z": -8, "light": true, "intensity": 3,
  "sweep": [[-5, 9, -11], [8, 9, -11]], "speed": 1.5, "loop": "pingpong" }
```

Spotlights are on by default. The DJ turns them off and on (3.1).

**Group**: the `group` key (lowercase letters, digits, `-` and `_`, 40 characters at most) gathers spotlights: the DJ turns them on or off with one click (3.1), and the control desk and the scenes name them `@GROUPE` (7.2). In the page: **Settings** of the spotlight; in the viewer: "Group" field of its sheet.

```json
{ "id": "projo3", "x": 5, "y": 14, "z": -8, "light": true, "group": "plateau" }
```

A group order aims at 64 spotlights at most. A presence server 1.15.70 or later is needed: an older server ignores the order without saying anything.

### 5.6 DJ scenes (`NOM.scenes.json`)

**In the page** (1.17.19), for scenes of lights. You must be the creator, walking:

1. **Menu**, **Zones**, then **DJ scenes…** (no zone must be chosen).
2. Tick the spotlights to turn on, untick the others. **You alone see the change**: you can prepare a scene while visitors are there.
3. Give a name, **Save as a scene**. Start again for each mood.
   **With color, strength and sweep** (1.17.26): with the box ticked, the scene also keeps the settings made with **Set** (3.1). It is ticked by itself if some are in progress. Set your lights in the DJ window first, then open **DJ scenes…**.
4. The list lets you look at a scene again (**See**), rename it, move it up or delete it. The order of the list is that of the DJ's buttons.
5. **Save**, in the pad: `NOM.scenes.json` is written in the folder of the region, the previous one is kept as `NOM.scenes.bak.json`.

- A spotlight set by a scene stays so after it: the next scene must say what it wants, or give back the creator's settings (`reset`, below). With the box ticked, this is done for each spotlight that is on.
- Eight spotlights light at a time (5.5): a scene that turns on twelve shows only eight.
- A scene that also has music or waits, written by hand, is never changed by this button.
- "The folder does not have the same scenes as this page": the file on your PC and the one on the site are different. Put the same one on both sides, then reload the page.

**In the file**, for music and waits. Optional file, **next to `NOM.zones.json`**, for the page with a shared shell. It is a list of scenes: a `name` (40 characters at most) and `do`, the list of its commands, one per line of text.

```json
[
 { "name": "1 Intro", "do": ["light @plateau off", "light projo-face off"] }
]
```

- The commands are those of the control desk (7.2): `light ZONE`, `light Z1,Z2` or `light @GROUPE` with `on` / `off`, `radio ZONE on|off`, `perm ZONE start|stop` (also `attente`, `video`, `lancer`, `arreter`), `live ZONE pause|resume|stop`, `mute on|off` and `wait SECONDES` (from 0 to 86,400). A `#` starts a comment.
- **Color, strength, sweep** (1.17.26): `light @plateau color red strength 200 sweep on speed 3`, with one setting or several; `light @plateau reset` gives back the creator's. The words are in 7.2.
- 32 scenes at most, 200 commands per scene.
- The zones are checked against those of the page: `light` aims at a spotlight, `radio` at a radio, `perm` at a music zone or a video screen with `"sync": "dj"`, `live` at a music zone that has a live. Otherwise the scene is marked "(error)".
- The file is only read when the DJ opens his window: a visitor never asks for it. A missing or unreadable file simply gives "no scene".

## 6. Creator's memo: building the lists with the scripts

The page cannot list a hosted folder: it reads a **`playlist.json`** file placed in the folder. The scripts write it for you. They are run from the tools' `dist` folder:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --audio-list "CHEMIN\NOM\audio"
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --video-list "CHEMIN\NOM\videos"
```

(`CHEMIN\NOM` is the region's folder.)

| Option                 | Effect                                                                                                       |
| ---------------------- | ------------------------------------------------------------------------------------------------------------ |
| `--audio-list DOSSIER` | lists the **sounds** of the folder (not of subfolders): mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm |
| `--video-list DOSSIER` | lists the **videos**: mp4, webm, m4v, ogv                                                                    |
| `--image-list DOSSIER` | lists the images of a slideshow (`diaporama.json`)                                                           |
| `--dry-run`            | shows the list without writing anything                                                                      |
| `--no-durations`       | does not write the durations                                                                                 |

What is written:

```json
{
  "tracks": ["1-attente.mp3", "2-suite.mp3", "10-fin.mp3"],
  "durations": [182.4, 240.0, 95.7]
}
```

- **Order**: alphabetical ignoring case, **numbers compared as numbers** (`2-b` before `10-c`). To force an order, number the files (`01-…`, `02-…`).
- **Durations** (seconds, same order) read from the files with no external tool: wav, flac, ogg / oga / opus, mp3, m4a, mp4 / m4v, webm. `null` for an unreadable file (raw aac, weba, ogv); if none is readable, the key is missing. A message lists the files with no duration.
- **Without durations, a list cannot be shared** (waiting list, live, video screen with several videos): all of them must be known.
- **To redo after every change**: add, remove or rename a file, then copy the folder online again. The page rereads the list each time someone enters the zone.
- **One list per folder**: `audio` (the waiting list) **and** `dj` (the live) are two folders, so two commands.
- **Variant without a command line**: in the viewer, the "Update the list (playlist.json)" button of the zone's sheet (music and video) writes the list, keeps the durations already written for the files that remain and measures those of new files with the browser (1.15.48). If the browser cannot read a file, it stays without a duration: run the command again.

## 7. Creator's memo: the control desk (`tools/regie.py`)

The control desk is a small program that talks to the presence server **in place of the page**, with the room key. Requirements: `pip install websockets`, and `glb2html.py` next to it (or in `../dist`) to read the durations. The key is asked for without being displayed (or the `WEB3D_KEY` variable); it is never written.

### 7.1 Chaining the tracks of a folder on your PC (live)

For a live made of several files: the zone is set to `"live": true`.

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --zone scene --dir "C:\Musique\live" --publish "C:\Sites\region\live" --url-base https://MON-SITE/region/live
```

It copies each track into the site folder (under a name that alternates `dj-a` / `dj-b`), starts the live, waits for the end (minus `--overlap` seconds, 1 by default) and moves on to the next. Options: `--loop` (starts over), `--from N` (starts at track N), `--remplacer` (replaces the DJ's live instead of setting it aside), `--dry-run` (shows without copying or connecting). **Ctrl+C** stops. If the DJ had started his list, it comes back **paused** at the end: he clicks **Resume**.

### 7.2 The DJ window commands (1.15.45)

The same orders as the DJ window, with no folder of tracks and no `--zone` (the zone is in each command). One command per line:

| Command                               | Effect                                                                                                      |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `light ZONE on` / `off`               | spotlight on / off (also `allumer`, `eteindre`); `ZONE` can be a list `Z1,Z2` or a group `@GROUPE` (see below)                                                             |
| `light ZONE color red` … | sets a spotlight: color, strength, sweep, speed (1.17.26, see below) |
| `light ZONE reset` | gives back the creator's settings |
| `radio ZONE on` / `off`               | radio restored / cut (also `remettre`, `couper`)                                                            |
| `perm ZONE start` / `stop`            | waiting list of a music zone or of a **shared video screen** (also `attente`, `video`, `lancer`, `arreter`) |
| `live ZONE pause` / `resume` / `stop` | running live (also `reprendre`, `arreter`)                                                                  |
| `mute on` / `off`                     | audience microphones muted / unmuted (a speaker or a DJ must be in the room)                                |
| `night on` / `off`, `day on` / `off` | night or day for everyone / the choice given back to each one (`day`: 1.17.34) |
| `wait SECONDES`                       | waits                                                                                                       |

The words allumer, eteindre, remettre, couper, lancer, arreter, reprendre, attente and video are French aliases; on, off, start, stop, pause and resume work as written.

Three ways to send them:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --cmd "light projo1 off" --cmd "perm ecran-dj start"
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --scenario spectacle.txt
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --interactif
```

A **scenario** is a text file, one command per line, `#` for a comment:

```text
# opening: lights off, stage video
light projo1 off
light projo2 off
perm ecran-dj start
wait 30
# the waiting music takes over
perm scene start
light projo1 on
light projo2 on
```

- Everything is **checked before the first command**: a wrong line gives code 2 and its number, nothing is sent. `--dry-run` does this check alone.
- A scenario **stops at the first error** (code 1, line shown). With `--interactif`, the error is shown and it carries on; `help` recalls the commands, `quit` exits.
- Commands and chaining tracks are **two separate modes**: do not mix `--cmd` with `--dir`.
- The control desk connects as a **spectator** (no avatar in the room). For `mute`, the presence server must be 1.15.45 or later.

**Several spotlights at once** (1.15.71): `light @plateau off` (the group `plateau`) or `light projo1,projo2 off` (a list, no space, 64 spotlights at most). For a group, the control desk reads the zones of the site: add `--zones` with the file `NOM.zones.json` (or its address `https://…`).

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --zones "CHEMIN\NOM.zones.json" --cmd "light @plateau off"
```

An unknown group is refused before any connection; `--dry-run` shows the spotlights of each group. A presence server 1.15.70 or later is needed. The same commands are used by the DJ scenes (5.6).

**Color, strength and sweep** (1.17.26): after `light` and the target (zone, list or group), one or several settings in a row. What is not said does not change.

| Setting | Value |
|---|---|
| `color` | `white`, `warm` (warm white), `orange`, `red`, `green`, `blue`, `purple`, `pink`, or a code such as `ff8800`; also in French: `blanc`, `chaud`, `rouge`, `vert`, `bleu`, `violet`, `rose` |
| `strength` | the strength in %, from 5 to 2000; 100 is the normal strength |
| `sweep` | `on` starts the sweep, `off` stops it where it is, `reset` gives back the creator's movement without touching the color |
| `speed` | the speed of the sweep, from 0.05 to 50 m/s (with a dot) |

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADRESSE --room SALON --zones "CHEMIN\NOM.zones.json" --cmd "light @plateau color red strength 200 sweep on speed 3"
```

`sweep` and `speed` need `--zones`: the control desk reads the path there, so that the light does not jump. A presence server 1.17.23 or later is needed; 1.17.26 for `sweep reset`.

### 7.3 The control desk in a window (1.17.10)

The same orders, with buttons:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie_gui.py
```

1. **Choose the folder of the region** (the one that holds `NOM.config.json`): the server, the room and the zones are read in its files.
2. **Enter the room key**, then **Connect**. The key is never saved; it must be entered each time.
3. **Lights and sounds**: one line per zone, with its state. What the DJ does in the page shows here too. **Set…** (1.17.26), on a spotlight or a group: color, strength, sweep, as in the page.
4. **Tracks**: choose the music zone (`live` key), the folder of the tracks and the web address of the region, then **Start**. A double-click goes to a track of the list; **Pause**, **Next**, **Stop**, **Loop**. The tracks are copied into the `regie` subfolder of the region: this folder must be the one the site shows, not a working copy.
5. **Scenario**: a scene of `NOM.scenes.json`, a file of commands (7.2), or lines typed in the window. **Check** controls it without sending anything.

- Closing the window stops the tracks; the DJ's live set aside comes back paused.
- **Cut** for the microphones needs a speaker or a DJ in the room.
- No jingles and no microphone in this window: the DJ's voice goes through the page.

## 8. Pre-show checklist (creator)

1. The presence server is running; the page connects to it (the Voice window or the page state shows it).
2. The zones are in `NOM.zones.json` **online** and the page rereads them (F5 or Ctrl+F5).
3. Every folder of sounds and videos is online **with its `playlist.json` up to date** (lists redone after the last change, durations present).
4. A remote live file is served over `https` if the page is, and its name is the one in the zone.
5. The DJ is appointed (DJ window, **Designate DJ**), and the room key **has not been given** to the DJ.
6. Try with two browsers: start / stop each zone, and turn a spotlight off then on, seen from both sides.
7. Nothing plays? The "Music" line of the State block (I key) says why: list not found, durations missing, first click needed. See `MANUAL.md` § 5.20, "Does not play?".

---

*References: `MANUAL.md` § 5.20 (music, shared playlist, live, control desk), § 5.21 (video screens), § 7.67 (voice, speaker), § 10.28 (presence server); `REFERENCE_JSON.md` (every zone key); `SIMPLE_PROCEDURES.md` § 15 (doing a live in three steps).*
