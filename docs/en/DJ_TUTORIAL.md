# DJ tutorial

*Written on 08/12/2026 for version 1.15.47. French version: `../fr/TUTO_DJ.md`.*

This document serves two people (the section "What the DJ mode can do" below is for everyone):

- **the DJ**: the person who runs a region live (music, videos, lights, radios, microphones). They only need parts 1 to 3;
- **the creator**: the only one who edits the region's JSON files, builds the playlists with the scripts and puts the content online. Parts 4 to 8 are their **memo**. They are only useful to the DJ if the DJ is also the creator.

A "playlist" is not a zone type: it is a **music zone** (or a **video screen**) whose list is shared by all visitors.

---

## What the DJ mode can do

The DJ mode controls the sound, the picture and the light of a region **for all visitors at the same time**. Everything goes through the presence server, which gives everyone the same clock: two visitors who arrive at different moments hear and see the same thing at the same place (within 1.2 s; the page re-aligns itself every second).

### Sound

| Feature                 | What it gives                                                                                                                                                                                                                                                                | The DJ                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ |
| **Zone music**          | a list of sound files played in a loop within range of a zone; each visitor plays it on their own                                                                                                                                                                            | nothing to control                         |
| **Shared waiting list** | the same list, but **played at the same place for everyone**; it starts at the first visitor, or only when the DJ starts it                                                                                                                                                  | starts / stops                             |
| **DJ live**             | a track or a list (a folder, or **a remote file at a fixed address** that the creator replaces) that **goes in front of** the waiting list, the radio, the video screens and the other music of its zone; played once, then the waiting list resumes where the clock puts it | starts, pauses, resumes, stops             |
| **Automatic chaining**  | the control desk plays the files of a folder on the creator's PC one after another, without clicking, as a live                                                                                                                                                              | starts from the console                    |
| **Radios**              | the streams of the radio zones                                                                                                                                                                                                                                               | **cuts / restores** the radio for everyone |
| **Voice**               | the DJ mutes the audience microphones; when they speak in speaker mode, the music drops to 30 %                                                                                                                                                                              | mutes / unmutes the microphones            |

### Picture

| Feature           | What it gives                                                                                                                                                | The DJ             |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------ |
| **Video screen**  | a video file or a list (folder), played on a screen of the region, with or without sound; each visitor sees it on their own                                  | nothing to control |
| **Shared screen** | the same list, **same picture at the same place for everyone**, chaining its videos by itself; it starts at the first visitor, or only when the DJ starts it | starts / stops     |

### Light

| Feature        | What it gives                                                                                | The DJ         |
| -------------- | -------------------------------------------------------------------------------------------- | -------------- |
| **Spotlights** | fixed or sweeping (the sweep follows the shared clock: every visitor sees the same movement) | turns off / on |

### Commands: two ways to give them

- **The DJ window of the page** (parts 2 and 3), with the mouse, live.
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

- **The room key is the creator's business, not the DJ's.** The creator enters it (once, in the **Voice** window) and **appoints** the DJ. An appointed DJ controls everything **without a key**: do not give it to them, they do not need it.
- **The presence server is required**: the DJ's orders go through it. Without a connection, the buttons answer "No connection to the presence server".
- **Everything you do is seen by all visitors of the room**: a light turned off is off for everyone, a video that is started starts at the same place for all.
- The settings stay **in the server's memory** while it runs: if the server restarts, spotlights light up again, radios come back, lists stop.

## 2. Opening the DJ window

In the page's toolbar, the **DJ** button opens the **DJ window**. It only appears for the creator (remembered key) and for the appointed DJ. The same commands are also in the **Voice** window, "DJ" section (collapsible).

At the top:

| What you see                         | For whom                                     | What it does                   |
| ------------------------------------ | -------------------------------------------- | ------------------------------ |
| "No DJ", "DJ: NAME" or "DJ: me"      | everyone                                     | who is DJ right now            |
| **Me DJ**                            | creator only                                 | you become DJ yourself         |
| **Designate DJ** (next to a visitor) | creator only                                 | you appoint this visitor as DJ |
| **End DJ**                           | creator, and the appointed DJ for themselves | no more DJ                     |
| room key field                       | creator only                                 | to fill in once                |

So the appointed DJ sees neither the key field, nor "Me DJ", nor "Designate DJ": only "End DJ" and the commands below. The window takes the height of its content.

## 3. The DJ's commands

Each command sits **on the line of the zone it controls**, button at the end of the line. A section (spotlights, radios, waiting lists and lives, video screens) only appears if the region contains at least one zone of that kind; with no music zone that has a live or waits for the DJ, the Playlists part is reduced to a message.

### 3.1 Spotlights

One line per spotlight: "NAME: spotlight on" with **⏻ Turn off** / **💡 Turn on**. The button toggles. A sweeping spotlight (see 5.5) keeps its sweep on the shared clock: turned off then on again, it rejoins the movement of the others without starting over.

### 3.2 Radios

One line per radio zone: "NAME: radio playing" with **⏹ Cut the radio** / **▶ Play the radio again**. The button toggles. It cuts the radio **for all visitors**, without touching the stream itself.

### 3.3 Playlists: the waiting list and the live

Two kinds of lines, depending on the music zone:

**The waiting list** (zone with `"sync": "dj"`): a line "NAME: waiting list running / stopped" with **▶ Start the waiting list** and **⏹ Stop the waiting list**. The waiting list is the background list: it loops, at the same place for everyone. Before your "Start", the zone is silent ("waiting for the DJ").

**The live** (zone with a `live` key): a line "NAME: live stopped / running / paused" with:

- **▶ Start**: starts the live for all visitors of the zone. It **goes in front of** the waiting list, the radio, the video screens and the other music **of its zone**; outside the zone, nothing changes;
- **⏸ Pause** / **⏵ Resume**: freezes the position for everyone (you can talk) then restarts where it stopped;
- **⏹ Stop**: the live ends, the waiting list resumes **where the clock puts it**, as if nothing had interrupted it;
- a **Remote file** field (if the zone allows it): the `https://…` address of a sound file; it replaces the live folder. See 5.2 for the "fixed address" way.

The live plays **only once**, then ends by itself at the end of its list. If the durations are missing from `playlist.json`, a message warns you: the live will not be played for the visitors (a list without durations cannot be shared).

### 3.4 Video screens

For a `"sync": "dj"` video screen: a line "NAME: video running / stopped" with **▶ Start the video** and **⏹ Stop the video**. All visitors see the same picture at the same place in the list, and the list chains its videos by itself. A shared screen has no pause and no next track on click: the DJ decides.

### 3.5 Audience microphones

**Mute the audience mics**: a checkbox of the DJ window, visible only to the appointed DJ. The creator also finds it, as a **Mute the audience microphones** / **Unmute the audience microphones** button, in the **Voice** window, "DJ" section. A speaker or a DJ must be in the room: otherwise the mute would not hold, and the message says so. When you speak in speaker mode, the music drops to 30 %.

### 3.6 When it does not work

| Message                                | Cause                                                   |
| -------------------------------------- | ------------------------------------------------------- |
| "No connection to the presence server" | the page is not (or no longer) connected to the server  |
| "Room key refused" (creator)           | wrong key; the key is the one from the room's visit log |
| "Too many key attempts: wait a minute" | too many wrong keys in a row                            |
| "No live running for this zone"        | Pause / Resume / Stop with no live                      |

---

## 4. Creator's memo: the key, the roles, the server

- **The room key** is obtained **once** in the server console: `visits-key ROOM` (ROOM is the `room` value of the page configuration). Keep it to yourself.
- You enter it in the **Voice** window (the browser remembers it). It is never written to the server log.
- **Appointing a DJ**: DJ window, **Designate DJ** next to the visitor. To take control back: **End DJ**.
- **Too many wrong keys** blocks the address for a minute.
- The page, the zones and the presence server must talk about the **same room** (`room`).
- The DJ's settings (lights turned off, radios cut, lists started) are **per room** and **in memory**: 64 at most for turned-off spotlights, 64 for cut radios, 64 for lists (waiting lists, lives and shared video screens together).

## 5. Creator's memo: zone syntaxes

A region's zones are in `NAME.zones.json`, a list `[ ... ]`; each zone is written between braces. They are placed and exported with the viewer (`glb-viewer.html`); what follows is for reading or writing them by hand. Missing keys take their default value. More details: `REFERENCE_JSON.md`.

### 5.1 Music: a folder, everyone on their own

```json
{
 "id": "ambiance",
 "label": "Ambient music",
 "x": 50, "y": 22, "z": -45,
 "radius": 20,
 "music": "audio"
}
```

`music` is the **name of the subfolder** (next to the `.glb`) that contains the sounds **and** `playlist.json` (see 6). Without `sync`, each visitor plays the list **on their own**.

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

| Form                                    | What it means                                                                                                               |
| --------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `"live": "dj"`                          | a second **folder** (`dj`) with its sounds and its `playlist.json`                                                          |
| `"live": "https://MY-SITE/live/dj.mp3"` | **a remote file at a fixed address**: to change track, you **replace it under the same name**, then the DJ clicks **Start** |
| `"live": true`                          | no folder, no address: the DJ types the file's address at each start                                                        |

Complete example: waiting list at the DJ's request, and a folder live:

```json
{ "id": "scene", "label": "Stage", "x": 0, "y": 15, "z": 0, "radius": 20,
  "music": "audio", "sync": "dj", "live": "dj" }
```

Requirements: a reachable **presence server**, and **durations** in each `playlist.json` (otherwise the zone plays as before, each visitor on their own, with a message in the "Music" line). For a remote-file live, the file must be served over `https` if the page is.

List written directly in the zone (without `playlist.json`):

```json
{ "id": "cafe", "label": "Cafe", "x": 52, "y": 22, "z": -45, "radius": 15,
  "music": "", "tracks": ["01-intro.mp3", "https://ADDRESS/song.mp3"] }
```

Names are relative to the region, or `http(s)://` addresses (500 at most). A list written this way has no durations: it cannot be shared.

Optional cover and link: `"poster": "audio/cover.jpg"`, `"posterLink": "https://ADDRESS/album"`.

### 5.3 Radio: streams

```json
{ "id": "console", "label": "DJ console", "x": 0, "y": 15, "z": 8, "radius": 25,
  "radio": [
    ["Jazz", "https://ADDRESS/jazz"],
    ["Rock", "https://ADDRESS/rock", {"gain": 0.6}]
  ] }
```

The name first, then the stream address; an optional third element gives `poster`, `link`, `frame`, `gain` (stream volume) and `desc`. The DJ can **cut / restore** this radio for everyone (3.2). The "live DJ" plugged into a stream of a broadcast server belongs to the server (option `--live`, `MANUAL.md` § 10.29): it is not this tutorial.

### 5.4 Video screens

One file, with sound:

```json
{ "id": "screen-clip", "label": "Welcome", "x": 20, "y": 24, "z": -40, "yaw": 3.14,
  "video": "clip.mp4", "sound": true, "w": 4 }
```

A list (folder with `playlist.json`):

```json
{ "id": "screen-list", "label": "Videos of the region", "x": 25, "y": 24, "z": -40, "yaw": 3.14,
  "radius": 30, "video": "", "videoFolder": "videos", "w": 3.2 }
```

**Shared screen** (1.15.44): add `sync`, as for music.

| Value               | Effect                                                                                      |
| ------------------- | ------------------------------------------------------------------------------------------- |
| absent              | each visitor sees their own playback                                                        |
| `true` or `"first"` | the list starts at the first visitor in range, loops, same position for everyone            |
| `"dj"`              | nothing plays before the DJ's **Start the video**; **Stop the video** stops it for everyone |

```json
{ "id": "screen-dj", "label": "Stage screen", "x": 0, "y": 18, "z": -12, "yaw": 0,
  "radius": 30, "video": "", "videoFolder": "videos", "w": 6, "sync": "dj" }
```

Requirements: presence server, and **known durations**. For a list of several videos, they come from `playlist.json` (made with `--video-list`, see 6); for a **single** video (`"video": "clip.mp4"`), the page takes the file's own duration. Without a clock (offline), a `"first"` screen plays like an ordinary screen, a `"dj"` screen stays stopped.

### 5.5 Spotlights

Fixed, aimed at a point:

```json
{ "id": "spot1", "label": "Stage spotlight",
  "x": 1.8, "y": 14, "z": -8, "light": true,
  "color": "#ffd9a0", "intensity": 3, "range": 25, "angle": 30,
  "aim": [1.8, 9, -11.65] }
```

Sweeping between two points (the source does not move):

```json
{ "id": "spot2", "x": 1.8, "y": 14, "z": -8, "light": true, "intensity": 3,
  "sweep": [[-5, 9, -11], [8, 9, -11]], "speed": 1.5, "loop": "pingpong" }
```

Spotlights are on by default. The DJ turns them off and on (3.1).

## 6. Creator's memo: building the lists with the scripts

The page cannot list a hosted folder: it reads a **`playlist.json`** file placed in the folder. The scripts write it for you. They are run from the tools' `dist` folder:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --audio-list "PATH\NAME\audio"
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\dist"; python .\glb2html.py --video-list "PATH\NAME\videos"
```

(`PATH\NAME` is the region's folder.)

| Option                | Effect                                                                                                       |
| --------------------- | ------------------------------------------------------------------------------------------------------------ |
| `--audio-list FOLDER` | lists the **sounds** of the folder (not of subfolders): mp3, ogg, oga, opus, wav, m4a, aac, flac, weba, webm |
| `--video-list FOLDER` | lists the **videos**: mp4, webm, m4v, ogv                                                                    |
| `--image-list FOLDER` | lists the images of a slideshow (`diaporama.json`)                                                           |
| `--dry-run`           | shows the list without writing anything                                                                      |
| `--no-durations`      | does not write the durations                                                                                 |

What is written:

```json
{
  "tracks": ["1-waiting.mp3", "2-next.mp3", "10-end.mp3"],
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
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADDRESS --room ROOM --zone scene --dir "C:\Music\live" --publish "C:\Sites\region\live" --url-base https://MY-SITE/region/live
```

It copies each track into the site folder (under a name that alternates `dj-a` / `dj-b`), starts the live, waits for the end (minus `--overlap` seconds, 1 by default) and moves on to the next. Options: `--loop` (starts over), `--from N` (starts at track N), `--remplacer` (replaces the DJ's live instead of setting it aside), `--dry-run` (shows without copying or connecting). **Ctrl+C** stops. If the DJ had started their list, it comes back **paused** at the end: they click **Resume**.

### 7.2 The DJ window commands (1.15.45)

The same orders as the DJ window, with no folder of tracks and no `--zone` (the zone is in each command). One command per line:

| Command                               | Effect                                                                                                      |
| ------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `light ZONE on` / `off`               | spotlight on / off (also `allumer`, `eteindre`)                                                             |
| `radio ZONE on` / `off`               | radio restored / cut (also `remettre`, `couper`)                                                            |
| `perm ZONE start` / `stop`            | waiting list of a music zone or of a **shared video screen** (also `attente`, `video`, `lancer`, `arreter`) |
| `live ZONE pause` / `resume` / `stop` | running live (also `reprendre`, `arreter`)                                                                  |
| `mute on` / `off`                     | audience microphones muted / unmuted (a speaker or a DJ must be in the room)                                |
| `wait SECONDS`                        | waits                                                                                                       |

The words `allumer`, `eteindre`, `remettre`, `couper`, `lancer`, `arreter`, `reprendre`, `attente`, `video` are French aliases; `on`, `off`, `start`, `stop`, `pause`, `resume` work as written.

Three ways to send them:

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADDRESS --room ROOM --cmd "light spot1 off" --cmd "perm screen-dj start"
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADDRESS --room ROOM --scenario show.txt
```

```powershell
cd "P:\_OpenSim\SL&OS\Web_3d\web_3d\tools"; python .\regie.py --server ws://ADDRESS --room ROOM --interactif
```

A **scenario** is a text file, one command per line, `#` for a comment:

```text
# opening: lights off, stage video
light spot1 off
light spot2 off
perm screen-dj start
wait 30
# the waiting music takes over
perm scene start
light spot1 on
light spot2 on
```

- Everything is **checked before the first command**: a wrong line gives code 2 and its number, nothing is sent. `--dry-run` does this check alone.
- A scenario **stops at the first error** (code 1, line shown). With `--interactif`, the error is shown and it carries on; `help` recalls the commands, `quit` exits.
- Commands and chaining tracks are **two separate modes**: do not mix `--cmd` with `--dir`.
- The control desk connects as a **spectator** (no avatar in the room). For `mute`, the presence server must be 1.15.45 or later.

## 8. Pre-show checklist (creator)

1. The presence server is running; the page connects to it (the Voice window or the page state shows it).
2. The zones are in `NAME.zones.json` **online** and the page rereads them (F5 or Ctrl+F5).
3. Every folder of sounds and videos is online **with its `playlist.json` up to date** (lists redone after the last change, durations present).
4. A remote live file is served over `https` if the page is, and its name is the one in the zone.
5. The DJ is appointed (DJ window, **Designate DJ**), and the room key **has not been given** to the DJ.
6. Try with two browsers: start / stop each zone, and turn a spotlight off then on, seen from both sides.
7. Nothing plays? The "Music" line of the State block (I key) says why: list not found, durations missing, first click needed. See `MANUAL.md` § 5.20, "Does not play?".

---

*References: `MANUAL.md` § 5.20 (music, shared playlist, live, control desk), § 5.21 (video screens), § 7.67 (voice, speaker), § 10.28 (presence server); `REFERENCE_JSON.md` (every zone key); `SIMPLE_PROCEDURES.md` § 15 (doing a live in three steps).*
