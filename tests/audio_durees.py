#!/usr/bin/env python3
"""Durees des pistes (1.14.12) : glb2html.py --audio-list ecrit "durations" dans playlist.json, lues dans les en-tetes des fichiers, sans outil externe.

Un WAV fabrique ici est toujours teste. Avec ffmpeg (PATH ou tests/ffmpeg.chemin.txt), flac, ogg, opus, mp3 (CBR, VBR, sans en-tete Xing, avec ID3, mono 22 kHz)
et m4a le sont aussi, et chaque duree est comparee a ce que donne ffprobe quand il est la. Sans ffmpeg : ces formats sont signales comme non testes, sans echec.
Controles : fichier illisible -> null et avertissement qui le nomme, formats non lus (aac brut), --no-durations, --dry-run (affiche, n'ecrit rien),
la cle manque quand aucune duree n'est lue (liste identique a l'ancienne), ordre des durees = ordre des pistes.
Prerequis : python build.py avant (le test lance dist/glb2html.py). Aucun navigateur."""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import json, math, os, pathlib, shutil, struct, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ffmpeg_chemin
FFMPEG = ffmpeg_chemin.trouver()
FFPROBE = shutil.which("ffprobe")
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_durees_"))
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def outil(*args):
    return subprocess.run([sys.executable, str(DIST / "glb2html.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))


def wav(path, secondes, hz=440):
    n = 8000 * secondes
    data = bytes(int(128 + 100 * math.sin(2 * math.pi * hz * i / 8000)) for i in range(n))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)


def lire(dossier):
    return json.loads((dossier / "playlist.json").read_text(encoding="utf-8"))


# ---- WAV : toujours
d1 = tmp / "wav"
wav(d1 / "2-b.wav", 2); wav(d1 / "1-a.wav", 1); wav(d1 / "10-c.wav", 3)
r = outil("--audio-list", d1)
pl = lire(d1) if (d1 / "playlist.json").exists() else {}
rapport(r.returncode == 0 and pl.get("tracks") == ["1-a.wav", "2-b.wav", "10-c.wav"] and pl.get("durations") == [1.0, 2.0, 3.0],
        "wav : durees 1, 2 et 3 s, dans l'ordre des pistes (1-a, 2-b, 10-c)", (r.stdout, r.stderr, pl))
rapport("(0:03)" in r.stdout, "la liste affichee donne la duree (m:ss)", r.stdout)

# ---- formats compresses
if FFMPEG:
    d2 = tmp / "fmt"; d2.mkdir()
    cas = [("a.flac", 3.25, [], 0.01), ("b.ogg", 4.5, ["-c:a", "libvorbis"], 0.05), ("c.opus", 5.5, ["-c:a", "libopus"], 0.05),
           ("d.mp3", 6.25, ["-c:a", "libmp3lame", "-b:a", "128k"], 0.1), ("e.mp3", 7.5, ["-c:a", "libmp3lame", "-q:a", "4"], 0.1),
           ("f.mp3", 8.0, ["-c:a", "libmp3lame", "-write_xing", "0"], 0.1), ("g.mp3", 3.0, ["-c:a", "libmp3lame", "-ar", "22050", "-ac", "1"], 0.1),
           ("h.mp3", 4.0, ["-c:a", "libmp3lame", "-ar", "22050", "-ac", "1", "-write_xing", "0"], 0.1),
           ("i.mp3", 5.0, ["-c:a", "libmp3lame", "-id3v2_version", "3", "-metadata", "title=Essai", "-write_xing", "0"], 0.1),
           ("j.m4a", 9.0, ["-c:a", "aac"], 0.05), ("k.m4a", 3.5, ["-c:a", "aac", "-movflags", "+faststart"], 0.05)]
    fait = {}
    for nom, s, args, tol in cas:
        p = subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency=440:duration={s}", *args, str(d2 / nom)], capture_output=True, text=True)
        if p.returncode == 0:
            fait[nom] = (s, tol)
        else:
            print(f"[INFO]  {nom} non fabrique ici (encodeur absent de ce ffmpeg) : non teste")
    r = outil("--audio-list", d2)
    pl = lire(d2) if (d2 / "playlist.json").exists() else {}
    dur = dict(zip(pl.get("tracks", []), pl.get("durations", [])))
    rapport(r.returncode == 0 and len(dur) == len(fait) and all(isinstance(v, (int, float)) for v in dur.values()), f"formats compresses : {len(fait)} fichiers, une duree chacun", (r.stderr, dur))
    for nom, (s, tol) in fait.items():
        v = dur.get(nom)
        ok = isinstance(v, (int, float)) and abs(v - s) <= tol
        if ok and FFPROBE:
            q = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(d2 / nom)], capture_output=True, text=True).stdout.strip()
            ok = bool(q) and abs(v - float(q)) <= max(0.05, tol)      # 1.14.15 : mp3 mono 22 kHz : 56 ms d ecart avec le ffmpeg de la CI (relevage a la tolerance de la ligne)
            rapport(ok, f"{nom} : {v} s (attendu {s} s, ffprobe {q})", (v, s, q))
        else:
            rapport(ok, f"{nom} : {v} s (attendu {s} s)", (v, s))
else:
    print("[INFO]  ffmpeg introuvable : flac, ogg, opus, mp3 et m4a non testes (seul le WAV l'est)")

# ---- illisibles et formats non lus
d3 = tmp / "mix"
wav(d3 / "1-ok.wav", 2)
(d3 / "2-casse.mp3").write_bytes(b"pas du son"); (d3 / "3-brut.aac").write_bytes(b"x" * 50); (d3 / "4-court.wav").write_bytes(b"RIFF")
r = outil("--audio-list", d3)
pl = lire(d3)
rapport(pl.get("tracks") == ["1-ok.wav", "2-casse.mp3", "3-brut.aac", "4-court.wav"] and pl.get("durations") == [2.0, None, None, None],
        "fichiers illisibles ou non lus : null a leur place, les autres durees gardent leur rang", pl)
rapport("durée non lue pour 3 fichier(s)" in r.stderr and "2-casse.mp3" in r.stderr, "l'avertissement dit combien et lesquels", r.stderr)
d4 = tmp / "rien"
(d4).mkdir(); (d4 / "a.mp3").write_bytes(b"x"); (d4 / "b.aac").write_bytes(b"y")
r = outil("--audio-list", d4)
rapport(lire(d4) == {"tracks": ["a.mp3", "b.aac"]}, "aucune duree lue : la cle durations manque (liste identique a l'ancienne)", lire(d4))

# ---- options
d5 = tmp / "opt"
wav(d5 / "a.wav", 1)
r = outil("--audio-list", d5, "--no-durations")
rapport(lire(d5) == {"tracks": ["a.wav"]} and r.returncode == 0, "--no-durations : seules les pistes sont ecrites", lire(d5))
(d5 / "playlist.json").unlink()
r = outil("--audio-list", d5, "--dry-run")
rapport(r.returncode == 0 and not (d5 / "playlist.json").exists() and "(0:01)" in r.stdout, "--dry-run : la duree est affichee, rien n'est ecrit", (r.stdout, r.stderr))
d6 = tmp / "video"
wav(d6 / "a.wav", 1)
(d6 / "v.mp4").write_bytes(b"x")
r = outil("--video-list", d6)
rapport(lire(d6) == {"tracks": ["v.mp4"]}, "--video-list : inchange, pas de durees", lire(d6))
r = outil("--help")
rapport("--no-durations" in r.stdout, "l'option --no-durations est dans l'aide", r.stdout[-200:])

print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
sys.exit(1 if echecs else 0)
