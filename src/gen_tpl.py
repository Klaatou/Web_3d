#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
glb2html - Génère une page HTML 100 % hors ligne à partir d'un .glb
(three.js + loaders + GLB intégrés dans le fichier, aucun accès réseau à l'ouverture).

Usage :
  python glb2html.py ile.glb
  python glb2html.py ile.glb -o ile.html --hole 90 --wave 1.2 --sea-y -30 --zoom 1.3
  python glb2html.py dossier_glb/ --no-sea
  python glb2html.py ile.glb --vendor C:\\chemin\\node_modules\\three   (aucun téléchargement)

Au premier lancement, les fichiers three.js nécessaires sont téléchargés une fois
dans ~/.cache/glb2html/three@VERSION, ensuite tout est local.
Draco et Meshopt gérés automatiquement (décodeurs Draco seulement si le GLB en a besoin).
"""
from __future__ import annotations

VERSION = "__VERSION__"
SHELL_VERSION = "__SHELL_VERSION__"   # numéro de version de la coquille (index.html) : écrit par build.py, ne change que si la coquille change
MAP_VERSION = "__MAP_VERSION__"       # numéro de version de la page de carte (carte.html) : idem

import argparse
import base64
import html
import json
import math
import os
import pathlib
import re
import shutil
import struct
import tarfile
import time
import sys
import urllib.parse
import urllib.request

# <<I18N_PY>>
def _i18n_boot():   # depuis les sources : charge src/i18n_py.py ; fabriqué par build.py (dist\) : ce bloc est remplacé par le texte de i18n_py.py avec les langues intégrées
    import importlib.util, pathlib
    here = pathlib.Path(__file__).resolve().parent
    for p in (here / "i18n_py.py", here.parent / "src" / "i18n_py.py"):
        if p.is_file():
            spec = importlib.util.spec_from_file_location("i18n_py", p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
    raise SystemExit("i18n_py.py not found / introuvable")


_I18N = _i18n_boot()
_tr, i18n_add_common = _I18N._tr, _I18N.i18n_add_common
# <</I18N_PY>>

# <<DEFAULTS>>
ROTATE = 0
HOLE_RADIUS = 180.0
HOLE_FADE = 60.0
HOLE_X = 0.0
HOLE_Z = 0.0
WAVE_AMP = 0.5
SEA_Y = -50.0
ZOOM_RATIO = 1.0
CAM_DIR = (0.0, 0.25, 1.0)
TARGET = (0.0, 15.0, 0.0)
SEA_ENABLED = True
ANIM_ENABLED = False
RETINA_ENABLED = False
LIGHT_ENABLED = False
MERGE_STATIC_ENABLED = False
FOLIAGE_CUTOUT = 0.12
SEA_COLOR = 0x3A9AD9
SKY_COLOR = 0x87CEEB
SEA_SEGMENTS = 400
WALK_ENABLED = True
EYE_HEIGHT = 1.7
WALK_SPEED = 3.5
WALK_IGNORE = "door, porte"
SOLID_MATERIALS = ""
NAMES_ENABLED = False
PRESENCE_URL = ""
ROOM = ""
CHAT_ENABLED = True
CHAT_FADE = 0.0
PROFILE = "public"
ZONES_JSON = "[]"
SPECTATE = None
PANEL = True
ZONES_LIVE = ""
MAP_JSON = "[]"
MAP_URL = ""
ZONE_MARKER = "dot"
SHOW_SPAWNS = False
ZONE_CONE = True
FLY_ENABLED = True
ZONE_INFO_DIST = 150.0
MODEL_LAZY = 150.0   # 1.12.39 : distance (m) a laquelle un modele .glb de zone se charge ; 0 = tous charges au depart
OAR_LIGHT = 0.2   # 1.16.42 : 20 % (1.0 avant) ; 1.15.104 : force des lumieres de l'OAR (NOM.lights.json), de 0 a 3 ; valeur de depart du curseur Lumieres OpenSim de Reglages (le visiteur peut la changer)
AMBIENT = 1.0   # 1.15.8 : niveau de l'eclairage de base de la region (0 a 1) ; 1 = comme avant ; moins : la region est plus sombre et les projecteurs (zones light) ressortent
COMPASS = True
NIGHT = False   # 1.15.87 : region vue de nuit par defaut (le visiteur peut changer : case Nuit de Reglages)
PULSE = True   # 1.13.68 : petites parentheses « ( ( • ) ) » qui palpitent au-dessus d'un avatar qui parle et d'une zone dont on entend la source
NORTH_DEG = 0.0
TARGET_EXPLICIT = False
# <</DEFAULTS>>

SEA_SIZE = 4000
TILE_RADIUS = 150.0         # m : charger les tuiles dont la boîte est à moins de ce rayon de l'avatar (plan X,Z)
TILE_MARGIN = 60.0          # m : décharger au-delà de rayon + marge (hystérésis)
TILE_MAX_MO = 200.0         # Mo de tuiles chargées en même temps
TILE_MAX_TRI = 8000000      # triangles de tuiles chargées en même temps
TILE_CONCURRENCY = 4        # téléchargements simultanés

THREE_VERSION = "0.160.0"
CDN = f"https://cdn.jsdelivr.net/npm/three@{THREE_VERSION}/"
CACHE_DIR = pathlib.Path.home() / ".cache" / "glb2html" / f"three@{THREE_VERSION}"

CORE_FILES = {
    "three": "build/three.module.js",
    "three/addons/controls/OrbitControls.js": "examples/jsm/controls/OrbitControls.js",
    "three/addons/loaders/GLTFLoader.js": "examples/jsm/loaders/GLTFLoader.js",
    "three/addons/utils/BufferGeometryUtils.js": "examples/jsm/utils/BufferGeometryUtils.js",
}
DRACO_FILES = {"three/addons/loaders/DRACOLoader.js": "examples/jsm/loaders/DRACOLoader.js"}
DRACO_LIBS = {
    "draco_wasm_wrapper.js": "examples/jsm/libs/draco/gltf/draco_wasm_wrapper.js",
    "draco_decoder.wasm": "examples/jsm/libs/draco/gltf/draco_decoder.wasm",
}
MESHOPT_FILES = {"three/addons/libs/meshopt_decoder.module.js": "examples/jsm/libs/meshopt_decoder.module.js"}


ZONE_TYPES = ("url", "ha", "portal", "spawn", "image", "cast", "audio", "video", "model", "light")   # cast (1.10.32) : radio, flux Icecast / SHOUTcast joue en promenade a portee
IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".bmp")
MEDIA_DIR = "medias"   # sous-dossier des medias de la region (cle mediaDir de la config cote page ; ici toujours « medias »)
IMG_DIR = [None]   # dossier ou se cherchent les images des zones « image » (celui de la page), pose par main() ; None : aucune recherche
_IMG_SEEN = set()


def resolve_image_name(t):
    """« 12 » (sans extension, sans chemin ni adresse) -> « 12-Titre.jpg » ou « 12.png » d'apres les fichiers du dossier de la page (premier par ordre alphabetique) ;
    sinon le texte tel quel. Une page hebergee ne peut pas lister un dossier : c'est donc le generateur qui ecrit le vrai nom."""
    s = str(t or "").strip()
    if not s or IMG_DIR[0] is None or re.search(r"[\\/:]", s) or re.search(r"\.[A-Za-z0-9]{2,5}$", s):
        return t
    low = s.lower()
    hits = []
    for d in (IMG_DIR[0] / MEDIA_DIR, IMG_DIR[0]):   # le sous-dossier des medias d'abord, puis le dossier de la page
        try:
            names = [p.name for p in d.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS]
        except OSError:
            continue
        hits = sorted((n for n in names if pathlib.Path(n).stem.lower() == low or pathlib.Path(n).stem.lower().startswith(low + "-")), key=lambda n: (n.lower(), n))
        if hits:
            break
    plain = [n for n in hits if pathlib.Path(n).stem.lower() == low]
    if plain:   # « 12.png » existe : la page le trouve toute seule (extensions essayees dans l'ordre), le nom reste « 12 »
        if s not in _IMG_SEEN:
            _IMG_SEEN.add(s)
            print(_tr("py.glb2html.image_nombre", s, plain[0]))
        return t
    if s not in _IMG_SEEN:
        _IMG_SEEN.add(s)
        if not hits:
            print(_tr("py.glb2html.image_sans_fichier", s, IMG_DIR[0]))
        elif len(hits) > 1:
            print(_tr("py.glb2html.image_plusieurs", s, hits[0], len(hits)))
        else:
            print(_tr("py.glb2html.image_completee", s, hits[0]))
    return hits[0] if hits else t
ZONE_MARKERS = ("dot", "range", "none")
# v43 : anciennes valeurs (avant v43), toujours acceptées et converties
ZONE_MARKER_OLD = {"discret": "dot", "portee": "range", "aucun": "none"}
# v43 : profil « perso » renommé « private » (ancienne valeur acceptée et convertie)
PROFILE_OLD = {"perso": "private"}
# v43 : anciens noms d'options (avant la v43), toujours acceptés : remplacés avant la lecture de la ligne de commande
OLD_OPTIONS = {"--maj": "--update", "--tile-max-mo": "--tile-max-mb", "--tile-max-tri": "--tile-max-triangles"}


def old_options(argv):
    """Remplace les anciens noms d'options par les nouveaux (« --nom=valeur » compris)."""
    out = []
    for x in argv:
        k, eq, v = str(x).partition("=")
        out.append(OLD_OPTIONS.get(k, k) + eq + v if k.startswith("--") else x)
    return out


def _slug(s):
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9_-]+", "-", str(s or "").lower()))[:40]


VIDEO_EXTS = (".mp4", ".webm", ".m4v", ".ogv")   # 1.12.12 : fichiers video gardes par --video-list
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")   # 1.13.42 : fichiers image gardes par --image-list
AUDIO_EXTS = (".mp3", ".ogg", ".oga", ".opus", ".wav", ".m4a", ".aac", ".flac", ".weba", ".webm")   # 1.11.4 : fichiers son gardes par --audio-list


def audio_name(s):
    """Nom d'une piste d'une zone audio (comme audioName de core.js) : fichier relatif sans « .. », chemin /... ou adresse http(s) ; '' sinon."""
    if not isinstance(s, str):
        return ""
    s = re.sub(r"[\x00-\x1f]", "", s).replace("\\", "/").strip()[:300]
    if not s or ".." in s.split("/"):
        return ""
    return "" if re.match(r"^[a-z][a-z0-9+.\-]*:", s, re.I) and not re.match(r"^https?:", s, re.I) else s


# 1.12.35 : format unifie des zones (fichiers JSON) : plus de type ni de target. Ce qu'on voit (image, video, mesh ; sinon anneau, ou panneau avec shape board)
# + ce qui se passe (link, portal, ha, radio, music) ; arrival : point d'arrivee. zone_in : zone du fichier -> zone interne (celle de clean_zones, ex-format a type)
# et messages [code, id, a, b] ; zone_out : zone interne -> zone du fichier (cles utiles seulement). Miroir exact de zoneIn / zoneOut (core.js).
# L'ancien format (cle type ou target) reste lu tel quel : c'est le format interne.
ZONE_KEYS = ("id", "label", "x", "y", "z", "yaw", "radius", "trigger", "showName", "private", "cone", "shape", "w", "h", "image", "video", "videoFolder", "tracks", "sound", "mesh",
             "link", "frame", "portal", "spawn", "ha", "confirm", "radio", "music", "poster", "posterLink", "posterFrame", "arrival", "pos", "model", "scale", "pitch", "roll", "solid", "actionRadius", "labels", "linkTitle", "imageFolder", "every", "fade", "shuffle", "gap", "when", "oar", "ambient", "removed", "sync", "live", "light", "color", "intensity", "range", "angle", "aim", "sweep", "speed", "loop", "group")
ZONE_VIS = ("image", "video", "mesh", "model", "light")
ZONE_ACT = ("link", "portal", "ha", "radio", "music")


def zone_legacy(z):
    return isinstance(z, dict) and ("type" in z or "target" in z)


def zone_in(z):
    zid = "" if z.get("id") is None else str(z.get("id"))
    msgs = []
    on = lambda k: z.get(k) is not None and z.get(k) is not False
    setk = lambda k: on(k) and z.get(k) != ""
    sstr = lambda v: v if isinstance(v, str) else ""
    for k in z:
        if k not in ZONE_KEYS:
            msgs.append(["unknown", zid, k])
    px, py, pz = z.get("x"), z.get("y"), z.get("z")
    pp = z.get("pos")
    if pp is not None:   # 1.12.38 : pos [x, y, z] = x, y, z (meme ecriture que target de config.json) ; pos l'emporte
        if isinstance(pp, list) and len(pp) == 3 and all(isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(n) for n in pp):
            if "x" in z or "y" in z or "z" in z:
                msgs.append(["posboth", zid])
            px, py, pz = pp
        else:
            msgs.append(["posbad", zid])
    o = {"id": z.get("id"), "label": z.get("label"), "x": px, "y": py, "z": pz, "yaw": z.get("yaw"), "private": z.get("private")}
    if z.get("oar") is not None:   # 1.15.231 : position dans le repere du GLB brut (zone posee par la conversion d'un OAR), comme core.js
        o["oar"] = z.get("oar")
    if z.get("labels") is not None:   # 1.13.5 : labels { fr, en } = nom de la zone selon la langue de la page (cle interne labs, comme core.js)
        o["labs"] = z.get("labels")
    if on("arrival"):
        for k in ZONE_KEYS:
            if k not in ("id", "label", "labels", "x", "y", "z", "pos", "yaw", "private", "arrival") and setk(k):
                msgs.append(["ignored", zid, k])
        o["type"] = "spawn"
        return o, msgs
    vis = [k for k in ZONE_VIS if on(k)]
    act = [k for k in ZONE_ACT if on(k)]
    if len(vis) > 1:
        msgs.append(["visuals", zid, vis[0], ", ".join(vis[1:])])
    if len(act) > 1:
        msgs.append(["actions", zid, act[0], ", ".join(act[1:])])
    v = vis[0] if vis else ""
    a = act[0] if act else ""
    if v in ("video", "mesh") and a in ("radio", "music"):   # 1.12.36 : un tableau va avec toutes les actions
        msgs.append(["combo", zid, v, a])
        return None, msgs
    if v == "light" and a:   # 1.15.8 : un projecteur ne porte aucune action
        msgs.append(["combo", zid, v, a])
        return None, msgs
    if not a and v not in ("image", "video", "model", "light"):
        msgs.append(["empty", zid])
        return None, msgs
    sound = a in ("radio", "music")
    wh = v in ("image", "video") or (not v and z.get("shape") == "board")
    deco = v in ("model", "light") and not a   # 1.12.39 : model seul = decor (ni rayon, ni repere, ni nom) ; 1.15.8 : un projecteur (light) aussi
    sl = v == "image" and (not a or a == "link")   # 1.13.42 : diaporama (imageFolder, tracks, every, fade, shuffle)
    ok = {"imageFolder": sl, "every": sl, "fade": sl, "shuffle": sl or a == "music", "gap": a == "music", "when": a == "music", "ambient": a == "music", "removed": sound, "radius": not deco, "showName": not deco, "cone": v not in ("image", "video") and not deco, "trigger": a in ("link", "portal") and v != "video", "shape": not v, "w": wh, "h": wh,
          "scale": v == "model", "pitch": v == "model", "roll": v == "model", "solid": v == "model",
          "color": v == "light", "intensity": v == "light", "range": v == "light", "angle": v == "light", "aim": v == "light", "sweep": v == "light", "speed": v == "light", "loop": v == "light", "group": v == "light",
          "videoFolder": v == "video", "sound": v == "video", "tracks": v == "video" or a == "music" or sl, "frame": a == "link", "spawn": a == "portal", "confirm": a == "ha",
          "poster": sound, "posterLink": sound, "posterFrame": sound, "sync": a == "music" or v == "video", "live": a == "music", "actionRadius": v == "video" and a in ("portal", "ha"), "linkTitle": a == "link"}
    for k, good in ok.items():
        if not good and setk(k):
            msgs.append(["ignored", zid, k])
    if v == "image" and (not a or a == "link"):
        t = "image"
        o["target"] = sstr(z.get("image"))
        o["folder"] = z.get("imageFolder")
        o["every"] = z.get("every")
        o["fade"] = z.get("fade")
        o["shuffle"] = z.get("shuffle")
        if a == "link":
            o["link"] = sstr(z.get("link"))
            o["frame"] = z.get("frame")
    elif v == "video":
        t = "video"
        o["target"] = sstr(z.get("video"))
        o["folder"] = z.get("videoFolder")
        o["sound"] = z.get("sound")
        o["sync"] = z.get("sync")   # 1.15.44 : ecran synchronise (sync true / "first" / "dj")
        if a:   # 1.12.42 : un ecran video avec un lien (titre de la barre), un portail ou une commande (a l'approche)
            o["act"] = "url" if a == "link" else a
            o["atarget"] = sstr(z.get(a))
            if a == "link":
                o["frame"] = z.get("frame")
            elif a == "portal":
                o["spawn"] = z.get("spawn")
            else:
                o["confirm"] = z.get("confirm")
            if a != "link":
                o["aradius"] = z.get("actionRadius")
    elif deco:
        t = "model" if v == "model" else "light"
    elif a == "link":
        t = "url"
        o["target"] = sstr(z.get("link"))
        o["frame"] = z.get("frame")
    elif a == "portal":
        t = "portal"
        o["target"] = sstr(z.get("portal"))
        o["spawn"] = z.get("spawn")
    elif a == "ha":
        t = "ha"
        o["target"] = sstr(z.get("ha"))
        o["confirm"] = z.get("confirm")
    elif a == "radio":
        t = "cast"
        o["streams"] = z["radio"] if isinstance(z.get("radio"), list) else [z.get("radio")]
    else:
        t = "audio"
        o["folder"] = sstr(z.get("music"))
    if ok["tracks"]:
        o["tracks"] = z.get("tracks")
    if a == "music":   # 1.14.14 : playlist commune (sync) et dossier du live du DJ (live) ; 1.15.229 : shuffle, gap, when, comme core.js
        o["sync"] = z.get("sync")
        o["live"] = z.get("live")
        o["shuffle"] = z.get("shuffle")
        o["gap"] = z.get("gap")
        o["when"] = z.get("when")
        o["ambient"] = z.get("ambient")   # 1.15.234
    if sound:
        o["poster"] = z.get("poster")
        o["link"] = z.get("posterLink")
        o["pframe"] = z.get("posterFrame")
        o["removed"] = z.get("removed")   # 1.16.47
    if v == "mesh":
        o["mesh"] = z.get("mesh")
    if a == "link" and sstr(z.get("linkTitle")):   # 1.13.5 : titre de la page du lien, montre dans la bulle a la place de l'adresse
        o["ltitle"] = z.get("linkTitle")
    if v == "model":   # 1.12.39 : fichier .glb pose a part (decor ou porteur d'une action)
        o["mdl"] = sstr(z.get("model"))
        o["mscale"] = z.get("scale")
        o["pitch"] = z.get("pitch")
        o["roll"] = z.get("roll")
        o["solid"] = z.get("solid")
    if v == "light":   # 1.15.8 : projecteur : couleur, intensite, portee (m), demi-angle du cone (degres), point vise
        o["lcol"] = z.get("color")
        o["lint"] = z.get("intensity")
        o["lrng"] = z.get("range")
        o["lang"] = z.get("angle")
        o["laim"] = z.get("aim")
        o["lswp"] = z.get("sweep")   # 1.15.13 : balayage : points [x, y, z] que le point vise parcourt, vitesse (m/s), fin du trajet (aller-retour ou boucle)
        o["lspd"] = z.get("speed")
        o["lloop"] = z.get("loop")
        o["lbm"] = z.get("beam")     # 1.17.31 : faisceau visible : 0 (aucun) a 2
        o["lgrp"] = z.get("group")   # 1.15.70 : groupe de projecteurs (allumes / eteints ensemble par le DJ)
    if v == "image" and t != "image":   # 1.12.36 : tableau-portail, tableau-commande, tableau qui joue une radio ou une musique : l'image est dans pic
        o["pic"] = sstr(z.get("image"))
    for k in ("radius", "trigger", "showName", "cone", "shape", "w", "h"):
        if ok[k]:
            o[k] = z.get(k)
    if ok["cone"]:
        o["cone"] = z.get("cone") is True   # 1.12.41 : format unifie : sans la cle cone, pas de cone (faux par defaut pour tout)
    o["type"] = t
    return {k: val for k, val in o.items() if val is not None}, msgs


def report_zones(zones):
    """1.12.35 : affiche une fois, a la lecture, les messages du format unifie (cles ignorees, zones refusees) et le nombre de zones a l'ancien format."""
    if not isinstance(zones, list):
        return
    msgs = []
    clean_zones(zones, "private", msgs)
    for m in msgs:
        print(_tr("py.glb2html.zmsg." + m[0], *m[1:]))
    old = sum(1 for z in zones if zone_legacy(z))
    if old:
        print(_tr("py.glb2html.zmsg.legacy", old))


def convert_zones_file(path):
    """1.12.35 : --convert-zones : reecrit une liste de zones, ou un fichier de reglages (cle zones), au format unifie ; l'original reste dans FICHIER.bak."""
    p = pathlib.Path(path)
    raw = p.read_text(encoding="utf-8-sig")
    data = json.loads(raw)
    lst = data if isinstance(data, list) else (data.get("zones") if isinstance(data, dict) else None)
    if not isinstance(lst, list):
        sys.exit(_tr("py.glb2html.zmsg.badfile", p))
    old = [z for z in lst if zone_legacy(z)]
    if not old:
        print(_tr("py.glb2html.zmsg.nothing", p))
        return
    new = [zone_out(clean_zones([z], "private")[0]) if zone_legacy(z) and clean_zones([z], "private") else z for z in lst]
    if isinstance(data, list):
        data = new
    else:
        data["zones"] = new
    bak = p.with_name(p.name + ".bak")
    bak.write_text(raw, encoding="utf-8")
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(_tr("py.glb2html.zmsg.converted", p, len(old), bak))


def clean_labs(v):
    """1.13.5 : { fr: '...', en: '...' } (60 caracteres au plus) ; les autres langues sont ignorees ; None s'il n'y a rien. Miroir de cleanLabs (core.js)."""
    if not isinstance(v, dict):
        return None
    r = {}
    for k in ("fr", "en"):
        x = v.get(k)
        x = re.sub(r"[\x00-\x1f]", "", x).strip()[:60] if isinstance(x, str) else ""
        if x:
            r[k] = x
    return r or None


YT_RX = re.compile(r"^https?://(?:www\.|m\.|music\.)?(?:youtube\.com|youtube-nocookie\.com|youtu\.be)/", re.I)
OEMBED_URL = "https://www.youtube.com/oembed"


def fetch_link_title(url):
    """1.13.5 : titre d'une video YouTube (oEmbed), '' si le lien n'est pas YouTube ou si la requete echoue. Appele a la generation seulement : le navigateur d'un visiteur ne contacte jamais YouTube au survol. WEB3D_OEMBED remplace l'adresse du service (tests)."""
    if not YT_RX.match(str(url or "")):
        return ""
    try:
        q = (os.environ.get("WEB3D_OEMBED") or OEMBED_URL) + "?" + urllib.parse.urlencode({"url": url, "format": "json"})
        with urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": "glb2html"}), timeout=10) as r:
            t = json.loads(r.read().decode("utf-8")).get("title")
    except Exception:
        return ""
    return re.sub(r"[\x00-\x1f]", "", t).strip()[:120] if isinstance(t, str) else ""


def link_titles_file(path):
    """1.13.5 : --link-titles : ajoute linkTitle (titre de la video) aux zones au lien YouTube d'une liste de zones, ou d'un fichier de reglages (cle zones), au format unifie ; un linkTitle deja ecrit n'est pas touche ; l'original reste dans FICHIER.bak."""
    p = pathlib.Path(path)
    raw = p.read_text(encoding="utf-8-sig")
    data = json.loads(raw)
    lst = data if isinstance(data, list) else (data.get("zones") if isinstance(data, dict) else None)
    if not isinstance(lst, list):
        sys.exit(_tr("py.glb2html.zmsg.badfile", p))
    n = 0
    for z in lst:
        if not isinstance(z, dict) or zone_legacy(z) or z.get("linkTitle") or not isinstance(z.get("link"), str):
            continue
        t = fetch_link_title(z["link"])
        if t:
            z["linkTitle"] = t
            n += 1
            print(_tr("py.glb2html.ltmsg.titre", z.get("id", ""), t))
        elif YT_RX.match(z["link"]):
            print(_tr("py.glb2html.ltmsg.echec", z.get("id", ""), z["link"]))
    if not n:
        print(_tr("py.glb2html.ltmsg.rien", p))
        return
    bak = p.with_name(p.name + ".bak")
    bak.write_text(raw, encoding="utf-8")
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(_tr("py.glb2html.ltmsg.ecrit", p, n, bak))


def cone_auto(o):
    """Cone d'une zone de l'ancien format sans la cle cone (comportement d'avant, voir coneFor) : zone_out l'ecrit tel quel. Miroir de coneAuto (core.js)."""
    return o.get("type") in ("portal", "cast", "audio") or (o.get("trigger") != "click" and o.get("type") != "image" and o.get("type") != "video")


def zone_out(o):
    t = o.get("type")
    r = {"id": o.get("id")}
    if o.get("label"):
        r["label"] = o["label"]
    if o.get("labs"):
        r["labels"] = o["labs"]
    r["x"], r["y"], r["z"] = o.get("x"), o.get("y"), o.get("z")
    if o.get("oar"):   # 1.15.231 : comme core.js (la page la retire d'une zone deplacee)
        r["oar"] = o["oar"]
    if o.get("yaw"):
        r["yaw"] = o["yaw"]
    if t == "spawn":
        r["arrival"] = True
        if o.get("private"):
            r["private"] = True
        return r
    rng = t in ("cast", "audio", "video")
    if t not in ("model", "light") and o.get("radius") != (20 if rng else 2):
        r["radius"] = o.get("radius")
    if (t in ("url", "portal") or (t == "image" and o.get("link"))) and o.get("trigger") and o.get("trigger") != "click":
        r["trigger"] = o["trigger"]
    w0, h0, wh = 2.4, 1.2, False
    if t == "image":
        r["image"] = o.get("target")
        if o.get("folder"):
            r["imageFolder"] = o["folder"]
        if o.get("tracks"):
            r["tracks"] = o["tracks"]
        if o.get("every") is not None and o.get("every") != 8:
            r["every"] = o["every"]
        if o.get("fade") is not None and o.get("fade") != 1:
            r["fade"] = o["fade"]
        if o.get("shuffle"):
            r["shuffle"] = True
        w0, h0, wh = 1.2, 0, True
    elif t == "video":
        r["video"] = o.get("target")
        if o.get("folder"):
            r["videoFolder"] = o["folder"]
        if o.get("tracks"):
            r["tracks"] = o["tracks"]
        if o.get("sound"):
            r["sound"] = True
        if o.get("sync"):
            r["sync"] = "dj" if o["sync"] == "dj" else True   # 1.15.44
        h0, wh = 0, True
    elif o.get("pic"):   # 1.12.36
        r["image"] = o["pic"]
        w0, h0, wh = 1.2, 0, True
    elif t == "light":   # 1.15.8 : projecteur (cles ecrites seulement si elles different des valeurs par defaut)
        r["light"] = True
        if o.get("lcol") and o["lcol"] != "#ffffff":
            r["color"] = o["lcol"]
        if o.get("lint") is not None and o["lint"] != 1:
            r["intensity"] = o["lint"]
        if o.get("lrng") is not None and o["lrng"] != 20:
            r["range"] = o["lrng"]
        if o.get("lang") is not None and o["lang"] != 35:
            r["angle"] = o["lang"]
        if o.get("laim"):
            r["aim"] = o["laim"]
        if o.get("lswp"):   # 1.15.13 : balayage ; vitesse 2 m/s et aller-retour = valeurs par defaut, jamais ecrites
            r["sweep"] = o["lswp"]
            if o.get("lspd") is not None and o["lspd"] != 2:
                r["speed"] = o["lspd"]
            if o.get("lloop") == "cycle":
                r["loop"] = "cycle"
        if o.get("lgrp"):   # 1.15.70 : groupe de projecteurs
            r["group"] = o["lgrp"]
        if o.get("lbm") is not None and o["lbm"] != 1:
            r["beam"] = o["lbm"]
    elif t == "model" or o.get("mdl"):   # 1.12.39
        r["model"] = o.get("mdl") or ""
        if o.get("mscale") is not None and o.get("mscale") != 1:
            r["scale"] = o["mscale"]
        if o.get("pitch"):
            r["pitch"] = o["pitch"]
        if o.get("roll"):
            r["roll"] = o["roll"]
        if o.get("solid"):
            r["solid"] = True
    elif o.get("mesh"):
        r["mesh"] = o["mesh"]
    elif o.get("shape") == "board":
        r["shape"] = "board"
        wh = True
    if wh:
        if o.get("w") != w0:
            r["w"] = o.get("w")
        if o.get("h") != h0:
            r["h"] = o.get("h")
    if t == "video" and o.get("act"):   # 1.12.42
        if o["act"] == "url":
            r["link"] = o.get("atarget")
            if o.get("frame"):
                r["frame"] = True
        elif o["act"] == "portal":
            r["portal"] = o.get("atarget")
            if o.get("spawn"):
                r["spawn"] = o["spawn"]
        else:
            r["ha"] = o.get("atarget")
            if o.get("confirm"):
                r["confirm"] = True
        if o["act"] != "url" and o.get("aradius") is not None and o.get("aradius") != 2:
            r["actionRadius"] = o["aradius"]
    if t == "url" or (t == "image" and o.get("link")):
        r["link"] = o.get("target") if t == "url" else o.get("link")
        if o.get("frame"):
            r["frame"] = True
    elif t == "portal":
        r["portal"] = o.get("target")
        if o.get("spawn"):
            r["spawn"] = o["spawn"]
    elif t == "ha":
        r["ha"] = o.get("target")
        if o.get("confirm"):
            r["confirm"] = True
    elif t == "cast":
        r["radio"] = o.get("streams") or []
    elif t == "audio":
        r["music"] = o.get("folder") or ""
        if o.get("tracks"):
            r["tracks"] = o["tracks"]
        if o.get("sync"):
            r["sync"] = "dj" if o["sync"] == "dj" else True   # 1.14.14 : playlist commune
        if o.get("live"):
            r["live"] = o["live"]
        if o.get("shuffle"):   # 1.15.229 : comme core.js
            r["shuffle"] = True
        if o.get("gap"):
            r["gap"] = o["gap"]
        if o.get("when"):
            r["when"] = o["when"]
        if o.get("ambient"):   # 1.15.234
            r["ambient"] = True
    if t in ("url", "video", "image") and o.get("ltitle") and (t != "image" or o.get("link")):
        r["linkTitle"] = o["ltitle"]
    if t in ("cast", "audio"):
        if o.get("removed"):   # 1.16.47 : son efface par le createur, comme core.js
            r["removed"] = True
        if o.get("poster"):
            r["poster"] = o["poster"]
        if o.get("link"):
            r["posterLink"] = o["link"]
        if o.get("pframe"):
            r["posterFrame"] = True   # 1.13.46 : le lien de la pochette s'ouvre dans la fenetre flottante
    if t not in ("model", "light") and (o.get("cone") is True or (not isinstance(o.get("cone"), bool) and cone_auto(o))):
        r["cone"] = True   # 1.12.41 : ecrit seulement quand il est vrai (faux = defaut)
    if o.get("showName") and t not in ("model", "light"):
        r["showName"] = True
    if o.get("private"):
        r["private"] = True
    return r


def clean_zones(zones, profile, msgs=None):
    """Valide les zones ; le profil 'public' retire toutes les zones privées (leurs adresses ne sont jamais écrites dans la page)."""
    def num(v, d, lo, hi):
        try:
            v = float(v)
        except (TypeError, ValueError):
            return d
        return d if not math.isfinite(v) else min(hi, max(lo, v))
    out = []
    for i, z in enumerate(zones if isinstance(zones, list) else []):
        if not isinstance(z, dict):
            continue
        if z.get("private") and profile not in ("private", "perso"):
            continue
        if not zone_legacy(z):   # 1.12.35 : format unifie, converti en zone interne ; les messages (cles ignorees, zone refusee) vont dans msgs
            z, m = zone_in(z)
            if msgs is not None:
                msgs.extend(m)
            if z is None:
                continue
        t = z.get("type") if z.get("type") in ZONE_TYPES else "portal"
        img = t == "image"   # image : tableau plaque sur un mur ; h = 0 : hauteur d'apres le rapport de l'image
        vid = t == "video"   # 1.12.7 : video : ecran sur un mur, joue a portee (portee 20 m par defaut, jusqu'a 200) ; comme core.js
        pic = str(resolve_image_name(re.sub(r"[\x00-\x1f]", "", str(z.get("pic") or "")).strip()))[:600] if t in ("portal", "ha", "cast", "audio") else ""   # 1.12.36 : image d'un tableau qui porte une autre action qu'un lien
        mdl = re.sub(r"[\x00-\x1f]", "", str(z.get("mdl") or "")).strip()[:600] if t in ("model", "portal", "ha", "url", "cast", "audio") and not pic else ""   # 1.12.39 : fichier .glb d'une zone model, ou d'un portail, d'une commande, d'un lien, d'une radio, d'une musique
        board = img or vid or bool(pic)
        pimg = img or bool(pic)
        rng = t in ("cast", "audio") or vid
        act = z.get("act") if vid and z.get("act") in ("url", "portal", "ha") else ""   # 1.12.42 : action d'un ecran video (act, atarget, aradius), comme core.js
        d = {
            "id": _slug(z.get("id")) or f"z{i + 1}", "type": t, "label": "" if isinstance(z.get("label"), (dict, list)) else str(z.get("label") or "")[:60],   # 1.13.5 : label { fr, en } = labels (jamais un objet affiche tel quel)
            "x": num(z.get("x"), 0, -1e5, 1e5), "y": num(z.get("y"), 0, -1e5, 1e5), "z": num(z.get("z"), 0, -1e5, 1e5),
            "yaw": num(z.get("yaw"), 0, -7, 7), "shape": "board" if z.get("shape") == "board" else "ring",
            "trigger": (z.get("trigger") if z.get("trigger") in ("click", "enter", "both") else "click") if t in ("portal", "url", "image") else "click",
            "radius": num(z.get("radius"), 20 if rng else 2, 0.5, 200 if rng else 50), "w": num(z.get("w"), 1.2 if pimg else 2.4, 0.1 if board else 0.5, 100 if board else 10), "h": num(z.get("h"), 0, 0, 100) if board else num(z.get("h"), 1.2, 0.3, 6),
            "target": "" if t == "cast" else str(resolve_image_name(z.get("target")) if img else (z.get("target") or ""))[:600], "spawn": _slug(z.get("spawn")),
            "confirm": bool(z.get("confirm")), "private": bool(z.get("private")), "showName": bool(z.get("showName")),
            "mesh": "" if t in ("spawn", "image", "cast", "audio", "video") else re.sub(r"[\x00-\x1f]", "", str(z.get("mesh") or ""))[:200],
        }
        if pic:
            d["pic"] = pic
            d["mesh"] = ""
            d["shape"] = "ring"
        if mdl or t == "model":   # 1.12.39 : mdl, mscale (0,01 a 100), pitch et roll (radians, comme yaw), solid : ecrits seulement s'ils servent, comme core.js
            d["mdl"] = mdl
            d["mesh"] = ""
            d["shape"] = "ring"
            ms = num(z.get("mscale"), 1, 0.01, 100)
            if ms != 1:
                d["mscale"] = ms
            pt2 = num(z.get("pitch"), 0, -7, 7)
            if pt2:
                d["pitch"] = pt2
            rl = num(z.get("roll"), 0, -7, 7)
            if rl:
                d["roll"] = rl
            if z.get("solid") is True:
                d["solid"] = True
        if t == "light":   # 1.15.8 : projecteur : lcol (#rrggbb, defaut #ffffff), lint (0,05 a 20, defaut 1), lrng (1 a 200 m, defaut 20), lang (5 a 89 degres, defaut 35), laim ([x, y, z]) ; ecrits seulement s'ils servent, comme core.js
            d["mesh"] = ""
            d["shape"] = "ring"
            lc = z.get("lcol").strip().lower() if isinstance(z.get("lcol"), str) else ""
            if re.fullmatch(r"#[0-9a-f]{6}", lc) and lc != "#ffffff":
                d["lcol"] = lc
            li = num(z.get("lint"), 1, 0.05, 20)
            if li != 1:
                d["lint"] = li
            lr = num(z.get("lrng"), 20, 1, 200)
            if lr != 20:
                d["lrng"] = lr
            la = num(z.get("lang"), 35, 5, 89)
            if la != 35:
                d["lang"] = la
            am = z.get("laim")
            if isinstance(am, list) and len(am) == 3 and all(isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(n) for n in am):
                d["laim"] = [num(n, 0, -1e5, 1e5) for n in am]
            sw = z.get("lswp")   # 1.15.13 : balayage : 2 a 64 points [x, y, z] valides (les autres sont ignores, au-dela de 64 aussi) ; sans 2 points valides, ni balayage, ni vitesse, ni fin de trajet
            if isinstance(sw, list):
                sp = [[num(n, 0, -1e5, 1e5) for n in p] for p in sw if isinstance(p, list) and len(p) == 3 and all(isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(n) for n in p)][:64]
                if len(sp) >= 2:
                    d["lswp"] = sp
                    ls = num(z.get("lspd"), 2, 0.05, 50)
                    if ls != 2:
                        d["lspd"] = ls
                    if z.get("lloop") == "cycle":
                        d["lloop"] = "cycle"
            gp = _slug(z.get("lgrp")) if isinstance(z.get("lgrp"), str) else ""   # 1.15.70 : groupe : minuscules, chiffres, - et _, 40 caracteres ; ecrit seulement s'il est rempli, comme core.js
            if gp:
                d["lgrp"] = gp
            lb = num(z.get("lbm"), 1, 0, 2)   # 1.17.31 : faisceau visible, comme core.js
            if lb != 1:
                d["lbm"] = lb
        if (t == "url" or img or act == "url") and z.get("frame") is True:   # 1.12.3 : fenetre flottante (lien ouvert dans la page ; 1.12.34 : aussi pour le lien d'un tableau image) ; ecrit seulement s'il est vrai, comme core.js
            d["frame"] = True
        if img:   # lien facultatif d'un tableau (page ouverte au clic ou a E) : ecrit seulement s'il est rempli, comme core.js
            lk = re.sub(r"[\x00-\x1f]", "", str(z.get("link") or "")).strip()[:600]
            if lk:
                d["link"] = lk
        lb = clean_labs(z.get("labs") if z.get("labs") is not None else (None if isinstance(z.get("labels"), list) else (z.get("labels") if z.get("labels") is not None else z.get("label"))))   # 1.13.5 : nom par langue (fr, en) ; ecrit seulement s'il est rempli, comme core.js
        if lb:
            d["labs"] = lb
        if t == "url" or (img and d.get("link")) or act == "url":   # 1.13.5 : titre de la page du lien (120 car. au plus), comme core.js
            lt = re.sub(r"[\x00-\x1f]", "", str(z.get("ltitle") or "")).strip()[:120]
            if lt:
                d["ltitle"] = lt
        if t in ("audio", "cast"):   # 1.12.26 : pochette (image) et lien facultatifs d'une zone radio / musique, montres dans la fenetre Son ; ecrits seulement s'ils sont remplis, comme core.js
            if z.get("removed") is True:   # 1.16.47 : son efface par le createur, comme core.js
                d["removed"] = True
            pt = re.sub(r"[\x00-\x1f]", "", str(z.get("poster") or "")).strip()[:600]
            if pt:
                d["poster"] = pt
            lk2 = re.sub(r"[\x00-\x1f]", "", str(z.get("link") or "")).strip()[:600]
            if lk2:
                d["link"] = lk2
            if z.get("pframe") is True and d.get("link"):   # 1.13.46 : le lien de la pochette s'ouvre dans la fenetre flottante ; ecrit seulement s'il est vrai et s'il y a un lien, comme core.js
                d["pframe"] = True
        if t == "cast":   # 1.11.26 : streams = [[label, url], ...] (le label d'abord, "" sans label ; 1.13.46 : [label, url, { poster, link, frame }] pour une pochette et un lien propres au flux) ; ancienne forme (urls + labels, ou target seul) lue et convertie ; seule streams est ecrite ; comme core.js (cleanZone)
            if isinstance(z.get("streams"), list):
                raw = [([s[0], s[1], s[2] if len(s) > 2 else None] if len(s) > 1 else ["", s[0] if s else ""]) if isinstance(s, list) else ["", s] for s in z["streams"]]
            else:
                us = z["urls"] if isinstance(z.get("urls"), list) else ([z["target"]] if z.get("target") else [])
                lb = z["labels"] if isinstance(z.get("labels"), list) else []
                raw = [[lb[k] if k < len(lb) else "", u] for k, u in enumerate(us)]
            ss = []
            for item in raw:
                lab, v, e3 = item[0], item[1], (item[2] if len(item) > 2 else None)
                if len(ss) >= 500:
                    break
                u = re.sub(r"[\x00-\x1f]", "", str(v or "")).strip()[:600]
                if not u:   # une adresse vide retire aussi son label
                    continue
                st = [re.sub(r"[\x00-\x1f]", "", str(lab or "")).strip()[:60], u]
                if isinstance(e3, dict):   # 1.13.46 : 3e element facultatif { poster, link, frame } : pochette et lien propres au flux (frame : le lien s'ouvre dans la fenetre flottante) ; ecrit seulement s'il est rempli, comme core.js
                    xp = re.sub(r"[\x00-\x1f]", "", str(e3.get("poster") or "")).strip()[:600]
                    xl = re.sub(r"[\x00-\x1f]", "", str(e3.get("link") or "")).strip()[:600]
                    xg = e3.get("gain")
                    xg = int(xg * 1000 + 0.5) / 1000 if isinstance(xg, (int, float)) and not isinstance(xg, bool) and 0.01 <= xg < 1 else 0   # 1.13.49 : gain facultatif (0,01 a moins de 1), comme core.js ; 1 et plus : ignore
                    xd = e3.get("desc")   # 1.13.56 : description du flux (texte), facultative, comme core.js : \n gardes (\r\n devient \n), autres controles retires, 8 lignes et 600 caracteres au plus ; ce qui n'est pas du texte ou qui est vide est ecarte
                    xd = re.sub(r"[\x00-\x09\x0b-\x1f]", "", re.sub(r"\r\n?", "\n", xd)) if isinstance(xd, str) else ""
                    xd = "\n".join(xd.split("\n")[:8])[:600].strip()
                    if xp or xl or xg or xd:
                        x = {}
                        if xp:
                            x["poster"] = xp
                        if xl:
                            x["link"] = xl
                            if e3.get("frame") is True:
                                x["frame"] = True
                        if xg:
                            x["gain"] = xg
                        if xd:
                            x["desc"] = xd
                        st.append(x)
                ss.append(st)
            if ss:
                d["streams"] = ss
        oa = z.get("oar")   # 1.15.231 : oar [x, y, z] (repere du GLB brut), trois nombres, comme core.js
        if isinstance(oa, list) and len(oa) == 3 and all(isinstance(n, (int, float)) and not isinstance(n, bool) and math.isfinite(n) for n in oa):
            d["oar"] = [num(n, 0, -1e5, 1e5) for n in oa]
        if t in ("audio", "video", "image"):   # 1.13.42 : image : diaporama ; 1.11.4 : dossier des pistes et liste facultative (video : 1.12.12) ; ecrits seulement s'ils sont remplis, comme core.js
            fd = re.sub(r"[\x00-\x1f]", "", str(z.get("folder") or "")).replace("\\", "/").strip("/").strip()[:200]
            if fd and ".." not in fd.split("/"):
                d["folder"] = fd
            if isinstance(z.get("tracks"), list):
                tk = [x for x in (audio_name(s) for s in z["tracks"]) if x][:500]
                if tk:
                    d["tracks"] = tk
        if t == "audio":   # 1.14.14 : playlist commune : sync "first" (la liste d'attente demarre au premier visiteur) ou "dj" (a la demande du DJ) ; live : dossier de la liste du DJ (qui rend la zone commune) ; ecrits seulement s'ils sont remplis, comme core.js
            ls = z.get("live").strip() if isinstance(z.get("live"), str) else ""
            lu = ls if ls and len(ls) <= 600 and re.fullmatch(r"https?://[^\s\x00-\x1f]+", ls, re.I) else ""   # 1.14.17 : live : adresse http(s) d'un fichier distant, fixe dans la zone
            lf = "" if z.get("live") is True or lu else re.sub(r"[\x00-\x1f]", "", str(z.get("live") or "")).replace("\\", "/").strip("/").strip()[:200]
            lv = lf if lf and ":" not in lf and ".." not in lf.split("/") else ""
            lt = z.get("live") is True   # 1.14.15 : live: true : pas de dossier, le DJ donne l'adresse d'un fichier au lancement
            if lu:
                d["live"] = lu
            elif lv:
                d["live"] = lv
            elif lt:
                d["live"] = True
            if z.get("sync") == "dj":
                d["sync"] = "dj"
            elif z.get("sync") is True or z.get("sync") == "first" or lu or lv or lt:
                d["sync"] = "first"
            if z.get("shuffle") is True:   # 1.15.229 : au hasard, silence entre deux pistes (0 a 3600 s), jour ou nuit ; ecrits seulement s'ils servent, comme core.js
                d["shuffle"] = True
            gp = num(z.get("gap"), 0, 0, 3600)
            if gp > 0:
                d["gap"] = gp
            if z.get("when") in ("day", "night"):
                d["when"] = z["when"]
            if z.get("ambient") is True:   # 1.15.234 : son d'ambiance, comme core.js
                d["ambient"] = True
        if t == "image" and (d.get("folder") or d.get("tracks")):   # 1.13.42 : diaporama : duree d'une image (s), fondu (s), ordre melange ; ecrits seulement s'ils different des valeurs par defaut, comme core.js
            ev, fd2 = num(z.get("every"), 8, 1, 3600), num(z.get("fade"), 1, 0, 30)
            if ev != 8:
                d["every"] = ev
            if fd2 != 1:
                d["fade"] = fd2
            if z.get("shuffle") is True:
                d["shuffle"] = True
        if t == "video" and (z.get("sync") == "dj" or z.get("sync") is True or z.get("sync") == "first"):   # 1.15.44 : ecran video commun, comme core.js
            d["sync"] = "dj" if z.get("sync") == "dj" else "first"
        if t == "video" and z.get("sound") is True:   # 1.12.9 : ecran video avec son (muet par defaut) ; ecrit seulement s'il est vrai, comme core.js
            d["sound"] = True
        if act:   # 1.12.42 : ecrits seulement s'il y a une action ; portail et commande : declenchement a l'approche
            d["act"] = act
            d["atarget"] = str(z.get("atarget") or "")[:600]
            if act != "url":
                d["trigger"] = "enter"
                d["aradius"] = num(z.get("aradius"), 2, 0.5, 50)
        if isinstance(z.get("cone"), bool) and t not in ("spawn", "image", "video"):   # repere facultatif : ecrit seulement s'il est vrai ou faux, comme core.js
            d["cone"] = z["cone"]
        out.append(d)
    return out


def clean_rotate(v):
    """Rotation de la région : 0, 90, 180 ou 270 degrés (autre valeur : arrondie au quart de tour le plus proche), comme core.js."""
    try:
        return (round(float(v) / 90) * 90) % 360
    except (TypeError, ValueError, OverflowError):
        return 0


def resolve_mesh_ref(names, ref):
    """Indices (dans `names`, noms des objets du modèle dans l'ordre de parcours de three.js : pré-ordre, enfants dans l'ordre du fichier)
    désignés par le champ `mesh` d'une zone. Même règle que resolveMeshRef de core.js : le nom exact d'abord (zones anciennes, nom unique),
    sinon « base#index » = index-ième objet nommé « base ». Liste vide si introuvable."""
    if not ref:
        return []
    exact = [i for i, n in enumerate(names) if n == ref]
    if exact:
        return exact
    m = re.fullmatch(r"(.*)#(\d+)", ref, re.S)
    if not m:
        return []
    same = [i for i, n in enumerate(names) if n == m.group(1)]
    k = int(m.group(2))
    return [same[k]] if k < len(same) else []


def fix_presence_url(u):
    u = str(u or "").strip()
    if not u:
        return u
    if not re.match(r"^wss?://", u, re.I):
        print(_tr("py.glb2html.avertissement_presence_url_doit_commencer_pa", u), file=sys.stderr)
        return u
    fixed = re.sub(r"^(wss?://)(0\.0\.0\.0)(?=[:/]|$)", r"\g<1>127.0.0.1", u, flags=re.I)
    if fixed != u:
        print(_tr("py.glb2html.avertissement_0_0_0_0_est", fixed), file=sys.stderr)
    return fixed


def map_regions(data):
    """Contenu d'un fichier de carte (v47) : liste simple, ou objet {"showUrl": ..., "regions": [...]} ; toujours la liste des régions."""
    if isinstance(data, dict):
        data = data.get("regions")
    return data if isinstance(data, list) else []


def clean_map(entries):
    """Valide les régions de la carte des mondes (adresses http/https ou relatives uniquement, vignettes d'image uniquement)."""
    def ival(v, lo=-1000000, hi=1000000):
        try:
            return max(lo, min(hi, int(float(v))))
        except (TypeError, ValueError):
            return 0
    def okurl(u):
        u = str(u or "").strip()[:600]
        return u if u and (re.match(r"^https?://", u, re.I) or not re.match(r"^[a-z][a-z0-9+.\-]*:", u, re.I)) else ""
    out, seen = [], set()
    for i, r in enumerate(map_regions(entries)):
        if not isinstance(r, dict):
            continue
        name = str(r.get("name") or "").strip()[:60]
        url = okurl(r.get("url"))
        if not name or not url:
            continue
        thumb = str(r.get("thumb") or "")
        if re.match(r"^data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$", thumb):
            thumb = thumb if len(thumb) <= 200000 else ""
        else:
            thumb = okurl(thumb) if thumb and not thumb.startswith("data:") else ""
        rid = _slug(r.get("id") or name) or f"r{i + 1}"
        while rid in seen:
            rid += "-2"
        seen.add(rid)
        out.append({"id": rid, "name": name, "url": url, "x": ival(r.get("x")), "y": ival(r.get("y")),
                    "spawn": _slug(r.get("spawn")), "presence": (str(r.get("presence"))[:300] if re.match(r"^wss?://", str(r.get("presence") or ""), re.I) else ""), "room": re.sub(r"[^\w .\-]", "", str(r.get("room") or "")).strip()[:64], "thumb": thumb})
    return out


def find_beside(path):
    """Chemin absolu : tel quel. Relatif : d'abord le dossier de lancement, puis le dossier de ce script."""
    path = pathlib.Path(path).expanduser()
    if path.is_absolute():
        return path if path.is_file() else None
    for base in (pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent):
        if (base / path).is_file():
            return base / path
    return None


MAP_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<link rel="icon" id="siteIcon" type="image/png" href="__TAB_ICON__"/>
<script>(function () { var i = new Image(); i.onload = function () { var l = document.getElementById("siteIcon"); l.type = "image/x-icon"; l.href = "favicon.ico"; }; i.src = "favicon.ico"; })();</script>
<title>__TITLE__</title>
<style>
[hidden]{display:none!important}
body{margin:0;background:#fff;color:#000;font:14px/1.5 ui-monospace,Consolas,monospace}
main{max-width:none;margin:0 auto;padding:10px 20px 20px}
h1{font-size:20px;margin:0}
#top{display:flex;flex-wrap:wrap;gap:4px 22px;align-items:center;margin-bottom:4px}   /* 1.15.301 : titre, pseudo et cases sur une ligne */
#grid{display:grid;gap:12px;justify-content:start;margin:10px 0 16px}
.tile{box-sizing:border-box;display:flex;flex-direction:column;gap:4px;width:170px;padding:6px;border:2px solid #000;border-radius:8px;background:#fff;color:#000;text-decoration:none}
a.tile:hover{background:#eee}
.tile img,.tile .ph{width:100%;aspect-ratio:1;object-fit:cover;background:#ccc;border:1px solid #000;display:block}
.tile b{word-break:break-word}
.cell{display:flex;flex-direction:column;gap:4px;width:170px}
.cell small{font-size:11px;word-break:break-all;opacity:.8}
footer{font-size:11px;opacity:.7}
footer a{color:inherit}
footer{padding-right:44px}   /* 1.6.13 : le texte du pied de page ne passe pas sous l'icône */
#credit{position:fixed;right:12px;bottom:12px;z-index:12;width:32px;height:32px;box-sizing:border-box;display:block;border-radius:7px;box-shadow:0 0 0 1px #fff,0 0 0 2px #000;background:#001d55;line-height:0}   /* 1.6.13 : icône « Réalisé avec Web_3d » (carrée, pas plus haute que les boutons) ; le chat passe au-dessus ; image : src/credit.png */
#credit img{display:block;width:100%;height:100%;border-radius:7px}
#credit:focus-visible{outline:3px solid #000;outline-offset:3px}
#creditTip{display:none;position:absolute;right:0;bottom:calc(100% + 8px);width:max-content;max-width:min(300px,calc(100vw - 24px));box-sizing:border-box;padding:5px 9px;background:#000;color:#fff;border:1px solid #fff;border-radius:6px;font:12px/1.4 ui-monospace,Consolas,monospace;pointer-events:none}
#credit:hover #creditTip,#credit:focus-visible #creditTip{display:block}
#who input{font:inherit;width:200px;border:2px solid #000;border-radius:6px;padding:2px 6px}
#who label.chk input{width:auto}
.tile span{font-size:12px;white-space:pre-line}
#tools small{margin-left:8px}
#keyrow{margin:16px 0 8px;font-size:12px}
#keyrow summary{cursor:pointer;opacity:.7;width:max-content}
#keyrow .keybody{margin-top:6px}
#keyrow input[type=password],#keyrow input[type=text]{font:inherit;width:200px;border:2px solid #000;border-radius:6px;padding:4px 6px}
#keyrow label.chk{display:inline-block;margin-left:12px}
#keyrow label.chk input{width:auto}
#keyrow small{margin-left:8px}
#keyState{display:block;margin:2px 0 0 0!important}
#total{font-weight:bold}
.tile.arr{outline:5px dashed #000;outline-offset:2px;background:#ffe9a8;animation:arrblink .9s steps(1,end) infinite}
@keyframes arrblink{0%{outline-width:5px}50%{outline-width:0}}
.tile .arrb{font-weight:bold}
@media (prefers-reduced-motion:reduce){.tile.arr{animation:none}}
#zoom{position:fixed;z-index:60;pointer-events:none;box-sizing:border-box;padding:4px;border:2px solid #000;border-radius:6px;background:#fff;box-shadow:0 4px 16px #0007}
#zoom img{display:block;max-width:min(400px,80vw);max-height:min(400px,80vh)}
#zoom[hidden]{display:none}
#zoom.info{max-width:min(412px,94vw)}   /* 1.15.276 : description sous la vignette agrandie */
#zoom.info img{margin:0 auto;max-height:min(400px,55vh)}
#zoom div p{margin:4px 2px 0;overflow-wrap:anywhere}
#zoom div p:first-child{font-weight:bold}
#line{display:flex;flex-wrap:wrap;gap:4px 18px;align-items:center}
#totrow{display:flex;flex-wrap:wrap;gap:4px 8px;align-items:center}
#bar{position:sticky;top:0;z-index:10;background:#fff;padding:4px 0 6px;border-bottom:2px solid #000}
#bar .row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:6px}
#bar button{font:inherit;font-size:13px;border:2px solid #000;border-radius:6px;background:#fff;color:#000;padding:3px 8px;cursor:pointer;white-space:nowrap}
#bar button:hover{background:#ddd}
#bar button[aria-pressed="true"]{background:#000;color:#fff}
#bar button:focus-visible,.ib:focus-visible{outline:3px solid #000;outline-offset:2px}
#bar input{font:inherit;width:260px;max-width:60vw;border:2px solid #000;border-radius:6px;padding:3px 6px}
#line .row{margin-top:0}
#letters button{min-width:32px;padding:3px 6px}
.cell{position:relative}
.tile.ici{outline:5px solid #000;outline-offset:2px;background:#ffe9a8}
.ib{display:none;position:absolute;top:10px;right:10px;width:36px;height:36px;border:2px solid #000;border-radius:50%;background:#fff;color:#000;font:bold 18px/1 ui-monospace,Consolas,monospace;padding:0}
@media (hover:none){.ib{display:block}}
@media (max-width:700px){#bar{position:static}#bar #cats,#bar #letters{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px}#bar #cats button,#bar #letters button{flex:none}}
@media (max-height:480px){#bar{position:static}}
</style>
</head>
<body><script>
__I18N__
</script><main>
<div id="top"><h1 __TITLE_ATTR__>__TITLE__</h1>
<div id="who"><label data-i18n-title="map.pseudo.note" title="mémorisé dans ce navigateur ; transmis aux régions que tu visites"><span data-i18n="map.pseudo">Mon pseudo : </span><input id="pseudo" maxlength="24" placeholder="Visiteur" data-i18n-ph="map.visitor" autocomplete="nickname"></label></div>
<div id="tools"><label class="chk"><input type="checkbox" id="alert"> <span data-i18n="map.alert">Surveillance des arrivées (son et repère)</span></label> <small id="alertState"></small></div>
<label class="chk"><input type="checkbox" id="showurl"> <span data-i18n="map.showurl">Afficher les adresses</span></label></div>
<div id="bar"><div id="line"><div id="totrow"><div id="total"></div><span id="occin"></span><span id="occl" class="row" style="margin:0"></span></div>
<div id="find" class="row" hidden><label><span data-i18n="map.search">Chercher : </span><input id="q" type="search" maxlength="60" autocomplete="off" spellcheck="false" placeholder="nom, créateur, description" data-i18n-ph="map.search.ph"></label><span id="modes" class="row" style="margin:0"></span><span id="shown" aria-live="polite"></span></div></div>
<div id="cats" class="row" hidden></div>
<div id="letters" class="row" hidden></div></div>
<div id="grid"></div>
<details id="keyrow"><summary data-i18n="map.key.title">Clé des pseudos</summary><div class="keybody"><label><span data-i18n="map.key">Clé des pseudos : </span><input id="mapkey" type="password" maxlength="200" autocomplete="off" spellcheck="false"></label> <label class="chk"><input type="checkbox" id="keyshow"> <span data-i18n="map.key.show">Afficher la clé</span></label> <small data-i18n="map.key.note">mémorisée dans ce navigateur ; champ vide : oubliée</small><small id="keyState"></small></div></details>
<footer id="foot"><span id="footText">glb2html __MAP_VERSION__</span> · <a data-i18n="map.credit" href="https://github.com/Klaatou/Web_3d" target="_blank" rel="noopener">Réalisé avec Web_3d</a></footer>
</main>
<a id="credit" href="https://github.com/Klaatou/Web_3d" target="_blank" rel="noopener" data-i18n-aria="common.credit.tip"><img src="__CREDIT_ICON__" alt="" width="32" height="32"><span id="creditTip" role="tooltip" data-i18n="common.credit.tip">Réalisé avec Web_3d : voir le projet sur GitHub</span></a>
<script type="application/json" id="cfg">__CONFIG__</script>
<script>
(() => {
  // v52 : delais d'interrogation des serveurs de presence (ms) : a modifier ici si la charge du serveur est trop forte
  const POLL_MS = 10000;        // normal
  const POLL_ALERT_MS = 5000;   // quand « Surveillance sonore » est cochee
  const C = JSON.parse(document.getElementById('cfg').textContent);
  let MAP = C.map || [];
  const creditOff = () => { const c = document.getElementById('credit'); if (c) c.remove(); };   // 1.10.13 : « credit »: false (config de la page, ou en-tête de regions.json) : pas d'icône
  if (C.credit === false) creditOff();
  applyI18n(); document.getElementById('footText').textContent = tr('map.footer', '__MAP_VERSION__');
  if (document.querySelector('h1[data-i18n]')) document.title = tr('map.title');
  const grid = document.getElementById('grid'), counts = {}, vis = {}, nms = {}, answered = {}, hasVis = {};
  // #pseudos=CLE : la cle du serveur (--map-names-key) pour voir les pseudos ; 1.10.5 : sans elle dans l'adresse, la cle du champ « Cle des pseudos », memorisee dans ce navigateur
  let MAPKEY = new URLSearchParams(location.hash.replace(/^#/, '').replace(/#/g, '&')).get('pseudos') || '', keySrc = MAPKEY ? 'hash' : '';
  try { if (!MAPKEY) { MAPKEY = (localStorage.getItem('glb2html_map_key') || '').slice(0, 200); if (MAPKEY) keySrc = 'stored'; } } catch (e) {}
  const keyAns = {};   // 1.10.5 : par serveur, la cle envoyee a-t-elle ete acceptee ? (le serveur ajoute « names » a sa reponse avec la bonne cle seulement) ; une cle refusee n'est plus renvoyee a ce serveur
  const keyIn = document.getElementById('mapkey'), keyState = document.getElementById('keyState');
  const showKey = () => {
    if (!MAPKEY) { keyState.textContent = ''; return; }
    const v = Object.values(keyAns), ok = v.filter(x => x === true).length, no = v.filter(x => x === false).length;
    keyState.textContent = tr('map.key.line', tr('map.key.read', tr('map.key.src.' + keySrc), trn('map.key.chars', MAPKEY.length)), !ok && !no ? tr('map.key.wait') : ok && !no ? tr('map.key.ok') : no && !ok ? tr('map.key.no') : tr('map.key.mixed'));
  };
  keyIn.value = MAPKEY;
  keyIn.addEventListener('change', () => {
    MAPKEY = keyIn.value.trim().slice(0, 200); keySrc = MAPKEY ? 'typed' : '';
    for (const s of Object.keys(keyAns)) delete keyAns[s];
    for (const s of Object.keys(nms)) delete nms[s];
    try { if (MAPKEY) localStorage.setItem('glb2html_map_key', MAPKEY); else localStorage.removeItem('glb2html_map_key'); } catch (e) {}
    showKey(); draw(); fetchCounts();
  });
  document.getElementById('keyshow').addEventListener('change', e => { keyIn.type = e.target.checked ? 'text' : 'password'; });
   let loadErr = '';
  // v34 : pseudo mémorisé (même clé que les régions) ; les liens des cartes reçoivent #name=PSEUDO
  const pin = document.getElementById('pseudo');
  const pseudo = () => pin.value.replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 24);
  try { pin.value = localStorage.getItem('glb2html_name') || ''; } catch (e) {}
  pin.addEventListener('input', () => { try { localStorage.setItem('glb2html_name', pseudo()); } catch (e) {} draw(); });
  const srvOf = r => (r.presence || C.presenceUrl || '');
  // v47 : adresses des cartes masquées par défaut ; showUrl de l'en-tête de regions.json, puis la case (choix mémorisé dans ce navigateur) l'emporte
  const urlOn = () => { let v = null; try { v = localStorage.getItem('glb2html_map_showurl'); } catch (e) {} return v === null ? !!C.showUrl : v === '1'; };
  const su = document.getElementById('showurl'); su.checked = urlOn();
  su.addEventListener('change', () => { try { localStorage.setItem('glb2html_map_showurl', su.checked ? '1' : '0'); } catch (e) {} draw(); });
  const regionsOf = v => Array.isArray(v) ? v : (v && Array.isArray(v.regions) ? v.regions : null);
  let loading = !!C.mapUrl && /^https?:$/.test(location.protocol);   // 1.15.276 : tant que regions.json n'est pas arrivé, la page dit « Chargement… », pas « Aucune région »
  const emptyText = () => loading ? tr('map.loading') : loadErr || (C.mapUrl && !/^https?:$/.test(location.protocol) ? tr('map.needserver') : tr('map.empty'));
  const okUrl = u => { try { const x = new URL(u, location.href); return (x.protocol === 'http:' || x.protocol === 'https:' || (location.protocol === 'file:' && x.protocol === 'file:')) ? x : null; } catch (e) { return null; } };
  const safeThumb = t => typeof t === 'string' && (/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+\/=]+$/.test(t) || (!/^[a-z][a-z0-9+.-]*:/i.test(t) || /^https?:/i.test(t)));
  const remap = vals => { const u = [...new Set(vals)].sort((a, b) => a - b), m = new Map(); let pos = 0; u.forEach((v, i) => { if (i) pos += Math.min(v - u[i - 1], 2); m.set(v, pos); }); return m; };
  // v52 : agrandissement de la vignette au survol (souris seulement ; une tuile sans vignette n'en a pas)
  const zoom = document.createElement('div'), zim = document.createElement('img'); let zpt = { x: 0, y: 0 };
  zoom.id = 'zoom'; zoom.hidden = true; zim.alt = ''; zoom.append(zim); document.body.append(zoom);
  const hideZoom = () => { zoom.hidden = true; };
  const placeZoom = () => { const w = zoom.offsetWidth, h = zoom.offsetHeight; let x = zpt.x + 16, y = zpt.y + 16; if (x + w > innerWidth - 4) x = zpt.x - w - 16; if (y + h > innerHeight - 4) y = innerHeight - h - 4; zoom.style.left = Math.max(4, x) + 'px'; zoom.style.top = Math.max(4, y) + 'px'; };
  // 1.15.276 : categories.json (facultatif, à côté de regions.json, écrit par categories_carte.py) : créateur, catégories et description de chaque dossier de région
  const INFO = [], CATKO = 'to check', ZT = document.createElement('div'); let infoN = 0, pinned = null; zoom.append(ZT);
  const folder = url => { let m = /[?&]region=([^&#]+)/.exec(url), s = m ? m[1] : url.split(/[?#]/)[0].replace(/\.html?$/i, ''); try { s = decodeURIComponent(s); } catch (e) {} s = s.replace(/^\.?\//, '').split('/'); return (m ? s[0] : s[s.length - 1] || '').toLowerCase(); };
  const infoOf = r => { const m = r.src === undefined ? null : INFO[r.src]; return (m && m.get(folder(r.url))) || null; };
  const readInfo = j => {
    const m = new Map(), s = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : '');
    if (j && j.regions && typeof j.regions === 'object') for (const [k, e] of Object.entries(j.regions)) { if (!e || typeof e !== 'object') continue; const d = e.desc && typeof e.desc === 'object' ? e.desc : {}; m.set(k.toLowerCase(), { by: s(e.by, 80), cat: (Array.isArray(e.cat) ? e.cat : []).map(c => s(c, 40)).filter(Boolean).slice(0, 8), fr: s(d.fr, 800), en: s(d.en, 800) }); }
    return m;
  };
  const catName = c => { const k = 'map.cat.' + c.toLowerCase().replace(/[^a-z0-9]+/g, '_'), v = tr(k); return v === k ? c : v; };   // une catégorie sans traduction garde le nom du tableau
  const catTip = c => { const k = 'map.cat.' + c.toLowerCase().replace(/[^a-z0-9]+/g, '_') + '.tip', v = tr(k); return v === k ? '' : v; };   // 1.15.303 : explication d'une catégorie, dans la bulle de son bouton
  const descOf = i => (LANG === 'fr' ? i.fr || i.en : i.en || i.fr);
  const hideAll = () => { pinned = null; hideZoom(); };
  const showZoom = r => {
    const src = r.thumb && safeThumb(r.thumb) ? r.thumb : '', i = infoOf(r);
    if (!src && !i) return;
    zim.hidden = !src; if (src && zim.getAttribute('src') !== src) zim.src = src;
    ZT.textContent = ''; zoom.classList.toggle('info', !!i);
    if (i) for (const x of [r.name, i.by ? tr('map.by', i.by) : '', i.cat.map(catName).join(', '), ...i.cat.map(catTip), descOf(i)]) if (x) { const p = document.createElement('p'); p.textContent = x; ZT.append(p); }
    zoom.hidden = false; placeZoom();
  };
  zim.onload = () => { if (!zoom.hidden) placeZoom(); };
  const zoomOn = (t, r) => {
    t._r = r;
    t.addEventListener('focus', () => { if (!t.matches(':focus-visible')) return; const b = t.getBoundingClientRect(); zpt = { x: b.right - 16, y: b.top }; showZoom(r); });   // au clavier : la bulle s'ouvre à côté de la vignette
    t.addEventListener('blur', hideZoom);
    t.addEventListener('pointerenter', e => { if (e.pointerType !== 'mouse') return; pinned = null; zpt = { x: e.clientX, y: e.clientY }; showZoom(r); });
    t.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || zoom.hidden) return; zpt = { x: e.clientX, y: e.clientY }; placeZoom(); });
    t.addEventListener('pointerleave', hideZoom);
  };
  const reZoom = () => { const el = document.elementFromPoint(zpt.x, zpt.y), t = el && el.closest ? el.closest('.tile') : null; if (pinned) showZoom(pinned); else if (t && t._r) showZoom(t._r); };
  // écran tactile, sans survol : le bouton « i » de la vignette ouvre la bulle, un appui ailleurs (ou un défilement) la ferme
  let closed = null;
  document.addEventListener('pointerdown', () => { closed = pinned; if (pinned) hideAll(); }, true);
  addEventListener('scroll', () => { if (pinned) hideAll(); }, { passive: true });
  addEventListener('keydown', e => { if (e.key === 'Escape') hideAll(); });
  const infoBtn = r => { const b = document.createElement('button'); b.type = 'button'; b.className = 'ib'; b.textContent = 'i'; b.setAttribute('aria-label', tr('map.info', r.name)); b.addEventListener('click', () => { if (closed === r) { closed = null; return; } const q = b.getBoundingClientRect(); zpt = { x: q.left, y: q.bottom - 8 }; pinned = r; showZoom(r); }); return b; };
  // v52 : total des visiteurs, surveillance sonore des arrivees
  const al = document.getElementById('alert'), alState = document.getElementById('alertState'), tot = document.getElementById('total');
  const AC = window.AudioContext || window.webkitAudioContext, watched = {}, arrMark = {}, arrT = {}; let actx = null, acted = false, lastBeep = -1e9, lastArr = null;
  try { al.checked = localStorage.getItem('glb2html_map_alert') === '1'; } catch (e) {}
  const ensure = () => { if (!acted || !AC) return null; try { if (!actx) actx = new AC(); if (actx.state === 'suspended' && actx.resume) actx.resume(); } catch (e) { return null; } return actx; };
  const beep = () => {   // les deux notes montantes de l'arrivee d'un promeneur dans la page, au plus un bip toutes les 2 s
    const now = performance.now(); if (now - lastBeep < 2000) return; const c = ensure(); if (!c) return;
    try { let t = c.currentTime; for (const [f, d] of [[660, 0.08], [880, 0.08]]) { const o = c.createOscillator(), g = c.createGain(); o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.2, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + d); o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + d + 0.02); t += d; } lastBeep = now; } catch (e) {}
  };
  const hm = d => String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0');
  const showAlert = () => {
    let s = '';
    if (al.checked) { s = !AC ? tr('map.alert.nosound') : (!acted ? tr('map.alert.wait') : tr('map.alert.on', POLL_ALERT_MS / 1000)); if (lastArr) s += ' · ' + tr('map.alert.last', lastArr.name, lastArr.t); }
    alState.textContent = s;
  };
  for (const ev of ['pointerdown', 'keydown', 'touchstart']) addEventListener(ev, () => { if (!acted) { acted = true; if (al.checked) ensure(); showAlert(); } }, true);
  al.addEventListener('change', () => { try { localStorage.setItem('glb2html_map_alert', al.checked ? '1' : '0'); } catch (e) {} if (!al.checked) for (const k of Object.keys(arrMark)) delete arrMark[k]; showAlert(); if (al.checked) fetchCounts(); else draw(); tick(); });
  const vcount = (srv, room) => { const k = srv + '|' + room, w = counts[k] || 0; return hasVis[srv] ? Math.max(vis[k] || 0, w) : w; };
  const beforeOf = srv => { if (!watched[srv]) return null; const b = {}; for (const r of MAP) if (r && r.room && srvOf(r) === srv) b[r.room] = vcount(srv, r.room); return b; };
  const arrivals = (srv, before) => {   // une hausse du nombre de visiteurs d'un salon de la carte entre deux releves = une arrivee ; le premier releve d'un serveur sert de base
    watched[srv] = true;
    for (const r of MAP) {   // 1.15.302 : heure de la derniere arrivee dans chaque region occupee, surveillance cochee ou non ; deja occupee au premier releve : l'heure d'arrivee n'est pas connue
      if (!r || !r.room || srvOf(r) !== srv) continue;
      const k = srv + '|' + r.room, n = vcount(srv, r.room), b0 = before ? before[r.room] : undefined;
      if (!n) delete arrT[k]; else if (b0 !== undefined && n > b0) arrT[k] = tr('map.arr.at', hm(new Date())); else if (!arrT[k]) arrT[k] = tr('map.arr.before', hm(new Date()));
    }
    if (!before) return;
    const done = new Set();
    for (const r of MAP) { if (!r || !r.room || srvOf(r) !== srv || done.has(r.room)) continue; done.add(r.room); const b0 = before[r.room]; if (b0 !== undefined && vcount(srv, r.room) > b0) { lastArr = { name: r.name, t: hm(new Date()) }; if (al.checked) { beep(); arrMark[srv + '|' + r.room] = lastArr.t; } } }
    showAlert();
  };
  const countText = (v, w) => v < 0 ? trn('map.walking', w) : !v ? tr('map.novisitor') : !w ? trn('map.visitors', v) : v === w ? trn('map.walking', w) : trn('map.mixed', v, w);   // un seul nombre : celui qui marche n'est pas compte deux fois
  const namesText = (k, w, v) => { const nm = nms[k]; if (!nm) return ''; const lst = (a, rest) => { const shown = a.slice(0, 5), extra = Math.max(rest - shown.length, 0); return shown.join(', ') + (extra ? tr('map.and') + trn('map.other', extra) : ''); }; const out = []; if (nm.w.length) out.push(lst(nm.w, w)); if (nm.v.length) out.push(tr('map.viewers', lst(nm.v, Math.max(v - w, 0)))); return out.join('\n'); };   // pseudos (serveur lance avec --map-names-key, carte ouverte avec #pseudos=CLE) : les promeneurs, le plus recent d'abord, puis les visiteurs en vue globale
  // 1.15.276 : recherche, catégories, régions occupées, lettres
  const $ = id => document.getElementById(id), bar = $('bar'), FIND_MIN = 12, OCC_MAX = 5;
  let open = '';   // 1.15.301 : rangees de categories (c) et de lettres (l) repliees au depart ; choix garde par le navigateur
  try { open = (localStorage.getItem('glb2html_map_open') || '').replace(/[^cl]/g, ''); } catch (e) {}
  let fCat = '', fOcc = false, fQ = '', az = false, occAll = false, ici = null, iciT = 0;
  const plain = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const letterOf = r => { const c = plain(r.name).charAt(0); return c >= 'a' && c <= 'z' ? c.toUpperCase() : '#'; };
  const visOf = r => { const s = srvOf(r); return r.room && answered[s] ? vcount(s, r.room) : 0; };
  const match = r => {
    if (fOcc && !visOf(r)) return false;
    const i = infoOf(r);
    if (fCat && !(i && i.cat.some(c => c.toLowerCase() === fCat))) return false;
    if (!fQ) return true;
    const h = plain([r.name].concat(i ? [i.by, i.fr, i.en, i.cat.join(' '), i.cat.map(catName).join(' ')] : []).join(' '));
    return plain(fQ).split(/\s+/).every(w => h.includes(w));
  };
  const buttons = (box, L) => {   // une rangée de boutons, refaite seulement si elle change ; le bouton actif au clavier le reste
    const s = JSON.stringify(L); if (box._s === s) return; box._s = s;
    const a = document.activeElement, k = a && box.contains(a) ? a.dataset.k : null; box.textContent = '';
    for (const x of L) { const b = document.createElement('button'); b.type = 'button'; b.dataset.k = x.k; b.textContent = x.t; if (x.tip) b.title = x.tip; if (x.on !== undefined) b.setAttribute('aria-pressed', String(x.on)); if (x.ex !== undefined) b.setAttribute('aria-expanded', String(x.ex)); box.append(b); if (x.k === k) b.focus({ preventScroll: true }); }
  };
  const onBtn = (box, f) => box.addEventListener('click', e => { const b = e.target.closest('button'); if (b) f(b.dataset.k); });
  const redraw = () => { const s = window.getSelection(); if (s && !s.isCollapsed && grid.contains(s.anchorNode)) s.removeAllRanges(); draw(); };
  const under = el => { el.style.scrollMarginTop = (getComputedStyle(bar).position === 'sticky' ? bar.offsetHeight : 0) + 12 + 'px'; el.scrollIntoView({ block: 'start' }); };   // juste sous la barre collante
  const refilter = () => { redraw(); if (bar.getBoundingClientRect().top <= 0 && getComputedStyle(bar).position === 'sticky') under(grid); };
  const clearFind = () => { fCat = ''; fOcc = false; fQ = ''; $('q').value = ''; };
  const keyOf = r => r.url + '|' + (r.room || '');
  const cellOf = r => [...grid.querySelectorAll('.cell')].find(c => c._k === keyOf(r));
  const goTo = r => {   // amène à la vignette et l'encadre 2,5 s
    if (!match(r)) clearFind();
    ici = keyOf(r); redraw(); const c = cellOf(r); if (!c) return;
    for (const x of grid.querySelectorAll('.ici')) x.classList.remove('ici');
    const t = c.firstChild; t.classList.add('ici'); under(c); if (t.href) t.focus({ preventScroll: true });
    clearTimeout(iciT); iciT = setTimeout(() => { ici = null; for (const x of grid.querySelectorAll('.ici')) x.classList.remove('ici'); }, 2500);
  };
  $('q').addEventListener('input', e => { fQ = e.target.value.trim(); refilter(); });
  onBtn($('modes'), k => { if (k === 'c' || k === 'l') { open = open.includes(k) ? open.replace(k, '') : open + k; try { localStorage.setItem('glb2html_map_open', open); } catch (e) {} redraw(); return; } if (k === 'all') { clearFind(); az = false; } else fOcc = !fOcc; refilter(); });
  onBtn($('cats'), k => { fCat = fCat === k ? '' : k; refilter(); });
  onBtn($('letters'), k => { az = true; redraw(); const c = [...grid.querySelectorAll('.cell')].find(x => x._l === k); if (c) under(c); });
  onBtn($('occl'), k => { if (k === '+') { occAll = true; lastSig = ''; redraw(); return; } const r = MAP.find(x => x && x.name && keyOf(x) === k); if (r) goTo(r); });
  const drawBar = (list, shown, totGot) => {
    const seen = new Set(), occ = list.filter(r => { const k = srvOf(r) + '|' + (r.room || ''); if (!visOf(r) || seen.has(k)) return false; seen.add(k); return true; }).sort((a, b) => visOf(b) - visOf(a));
    $('occin').textContent = occ.length ? trn('map.in', occ.length) : '';
    if (occ.length <= OCC_MAX) occAll = false;
    const head = occAll ? occ : occ.slice(0, OCC_MAX);
    buttons($('occl'), head.map(r => ({ k: keyOf(r), t: occ.length > 1 ? r.name + ' (' + visOf(r) + ')' : r.name, tip: arrT[srvOf(r) + '|' + r.room] })).concat(occ.length > head.length ? [{ k: '+', t: (tr('map.and') + trn('map.other', occ.length - head.length)).trim() }] : []));
    const n = new Map(); for (const r of list) { const i = infoOf(r); if (i) for (const c of new Set(i.cat.map(c => c.toLowerCase()))) { const e = n.get(c) || { n: 0, t: catName(i.cat.find(x => x.toLowerCase() === c)) }; e.n++; n.set(c, e); } }
    const big = list.length >= FIND_MIN || n.size > 0;
    $('find').hidden = !big; $('letters').hidden = !big || !open.includes('l'); $('cats').hidden = !n.size || !open.includes('c'); bar.style.borderBottomWidth = big ? '' : '0';
    if (!big) return;
    buttons($('modes'), [{ k: 'all', t: tr('map.all', list.length), on: !fCat && !fOcc && !fQ && !az }].concat(totGot ? [{ k: 'occ', t: tr('map.occ', seen.size), on: fOcc }] : [])
      .concat(n.size ? [{ k: 'c', t: (open.includes('c') ? '\u25be ' : '\u25b8 ') + (fCat && n.has(fCat) ? tr('map.cats.on', n.get(fCat).t) : tr('map.cats')), on: !!fCat, ex: open.includes('c') }] : [])
      .concat([{ k: 'l', t: (open.includes('l') ? '\u25be ' : '\u25b8 ') + 'A-Z', on: az, ex: open.includes('l') }]));
    buttons($('cats'), [...n].sort((a, b) => (a[0] === CATKO) - (b[0] === CATKO) || a[1].t.localeCompare(b[1].t, LANG)).map(([k, e]) => ({ k, t: e.t + ' ' + e.n, on: fCat === k, tip: catTip(k) })));
    buttons($('letters'), [...new Set(shown.map(letterOf))].sort().map(c => ({ k: c, t: c })));
    const s = fCat || fOcc || fQ ? trn('map.shown', shown.length) : ''; if ($('shown').textContent !== s) $('shown').textContent = s;
  };
  let drawLater = false, lastSig = '';   // apres la v52 : on ne redessine que si les donnees ont change, et jamais tant qu'un texte de la grille est selectionne (sinon chaque releve efface la selection)
  const draw = () => {
    const sel = window.getSelection ? window.getSelection() : null;
    if (sel && !sel.isCollapsed && grid.contains(sel.anchorNode)) { drawLater = true; return; }
    const sig = JSON.stringify([MAP.map(r => r && [r.name, r.url, r.x, r.y, r.spawn, r.room, r.presence, r.thumb ? r.thumb.length : 0]), counts, vis, nms, answered, hasVis, urlOn(), pseudo(), arrMark, arrT, al.checked, C.showUrl, emptyText(), infoN, fCat, fOcc, fQ, az, open]);
    if (sig === lastSig && grid.firstChild) return;   // rien n'a change depuis le dernier dessin : le DOM n'est pas touche (selection et zoom restent)
    lastSig = sig;
    const zoomWas = !zoom.hidden; hideZoom();
    let totV = 0, totW = 0, totOld = false, totGot = false; const totSeen = new Set();
    grid.textContent = '';
    const list = MAP.filter(r => r && r.name);
    const mx = remap(list.map(r => r.x | 0)), my = remap(list.map(r => r.y | 0));
    const cols = list.length ? Math.max(...mx.values()) + 1 : 0, rows = list.length ? Math.max(...my.values()) + 1 : 0;
    const narrow = !!(fCat || fOcc || fQ), shown = narrow ? list.filter(match) : list.slice();   // 1.15.276
    if (az) shown.sort((a, b) => (letterOf(b) === '#') - (letterOf(a) === '#') || a.name.localeCompare(b.name, LANG, { numeric: true, sensitivity: 'base' }));
    const placed = !narrow && !az && list.length > 0 && new Set(list.map(r => (r.x | 0) + ',' + (r.y | 0))).size === list.length && cols <= 14 && rows <= 14;
    grid.style.gridTemplateColumns = placed ? 'repeat(' + cols + ', 170px)' : 'repeat(auto-fill, 170px)';
    for (const r of list) {   // le total porte sur toutes les régions, pas seulement sur celles que la recherche montre
      const srv = srvOf(r), k = srv + '|' + (r.room || '');
      if (!answered[srv] || !r.room || totSeen.has(k)) continue;
      const w = counts[k] || 0, v = hasVis[srv] ? Math.max(vis[k] || 0, w) : -1;
      totSeen.add(k); totGot = true; totW += w; if (v < 0) totOld = true; else totV += v;
    }
    for (const r of shown) {
      const u = okUrl(r.url); if (u) u.hash = 'spawn=' + encodeURIComponent(r.spawn || 'default') + (pseudo() ? '&name=' + encodeURIComponent(pseudo()) : '');
      const cell = document.createElement('div'); cell.className = 'cell'; const t = document.createElement(u ? 'a' : 'div'); t.className = 'tile'; const inf = infoOf(r); cell._k = keyOf(r); cell._l = letterOf(r); if (ici === cell._k) t.classList.add('ici');
      if (!inf || !u) t.title = u ? tr('map.tip', r.spawn || 'default') : tr('map.badurl');   // avec une description, pas de seconde bulle du navigateur par-dessus
      if (u) { t.href = u.href; t.rel = 'noopener'; }
      if (placed) { cell.style.gridColumn = String(mx.get(r.x | 0) + 1); cell.style.gridRow = String(rows - my.get(r.y | 0)); }
      if (r.thumb && safeThumb(r.thumb)) { const im = document.createElement('img'); im.src = r.thumb; im.alt = ''; im.referrerPolicy = 'no-referrer'; t.append(im); } else { const ph = document.createElement('div'); ph.className = 'ph'; t.append(ph); }
      if (t.querySelector('img') || inf) zoomOn(t, r);
      const b = document.createElement('b'); b.textContent = r.name; t.append(b);
      const srv = srvOf(r), k = srv + '|' + (r.room || '');
      if (answered[srv] && r.room) {   // v47 : visiteurs (promeneurs et spectateurs) et promeneurs, en texte ; un ancien serveur ne donne que les promeneurs
        const w = counts[k] || 0, v = hasVis[srv] ? Math.max(vis[k] || 0, w) : -1;
        if (v > 0 || w > 0) {   // 1.15.301 : personne : rien d'ecrit sur la vignette
          const s = document.createElement('span');
          const nt = namesText(k, w, v); s.textContent = countText(v, w) + (nt ? '\n' + nt : '');
          t.append(s);
        }
      }
      if (al.checked && arrMark[k]) {   // v52 : repere de la region ou quelqu'un vient d'arriver (bordure clignotante ET texte), jusqu'au survol de la tuile
        t.classList.add('arr'); const a = document.createElement('span'); a.className = 'arrb'; a.textContent = tr('map.arrived', arrMark[k]); t.append(a);
        t.addEventListener('pointerenter', () => { delete arrMark[k]; t.classList.remove('arr'); a.remove(); }, { once: true });
      }
      if (!u || urlOn()) { const l = document.createElement('small'); l.textContent = u ? u.href : tr('map.badurl'); cell.append(l); }   // apres la v52 : l'adresse est HORS du lien de la vignette (dans un lien, un clic-glisse ne selectionne pas le texte)
      cell.prepend(t); if (inf) cell.append(infoBtn(r)); grid.append(cell);
    }
    if (!list.length) grid.textContent = emptyText(); else if (!shown.length) grid.textContent = tr('map.none');
    drawBar(list, shown, totGot);
    tot.textContent = list.length ? trn('map.regions', list.length) + (totGot ? ' · ' + tr('map.total', countText(totOld ? -1 : totV, totW)) : '') : '';   // decompte des regions, puis le total
    document.getElementById('tools').hidden = document.getElementById('keyrow').hidden = !MAP.some(r => r && srvOf(r));   // sans serveur de presence, la surveillance n'a rien a surveiller : la case disparait
    if (zoomWas || pinned) reZoom();
  };
  document.addEventListener('selectionchange', () => { if (drawLater) { const s = window.getSelection(); if (!s || s.isCollapsed) { drawLater = false; draw(); } } });   // la selection est finie : on redessine
  // v51 : « * » à la place du nom = le même nom que la page (même règle que presUrl de core.js)
  const presUrl = u => String(u || '').trim().replace(/^(wss?:\/\/)(\*|0\.0\.0\.0)(?=[:/]|$)/i, (m, p, h) => p + (h === '*' ? (location.hostname || '127.0.0.1') : '127.0.0.1'));
  const queryServer = srv => {
    try {
      const ws = new WebSocket(presUrl(srv)), to = setTimeout(() => { try { ws.close(); } catch (e) {} }, 4000), keyNow = keyAns[srv] === false ? '' : MAPKEY;   // une cle refusee par ce serveur n'y est plus envoyee
      ws.onopen = () => ws.send(JSON.stringify(keyNow ? { t: 'rooms', key: keyNow } : { t: 'rooms' }));
      ws.onmessage = ev => {
        try { const m = JSON.parse(ev.data); if (m.t === 'rooms') { const before = beforeOf(srv); for (const o of [counts, vis, nms]) for (const k of Object.keys(o)) if (k.startsWith(srv + '|')) delete o[k]; for (const [room, n] of Object.entries(m.rooms || {})) counts[srv + '|' + room] = n; hasVis[srv] = !!(m.visitors && typeof m.visitors === 'object'); if (hasVis[srv]) for (const [room, n] of Object.entries(m.visitors)) vis[srv + '|' + room] = n; const ob = x => (x && typeof x === 'object' ? x : {}), cl = a => (Array.isArray(a) ? a.filter(x => typeof x === 'string' && x).slice(0, 20) : []); for (const room of new Set([...Object.keys(ob(m.names)), ...Object.keys(ob(m.viewers))])) nms[srv + '|' + room] = { w: cl(ob(m.names)[room]), v: cl(ob(m.viewers)[room]) }; answered[srv] = true; if (keyNow && keyNow === MAPKEY) { keyAns[srv] = !!m.names && typeof m.names === 'object' && !Array.isArray(m.names); showKey(); } arrivals(srv, before); draw(); } } catch (e) {}
        try { ws.close(); } catch (e) {}
      };
      ws.onclose = () => clearTimeout(to); ws.onerror = () => {};
    } catch (e) {}
  };
  const fetchCounts = () => { for (const srv of new Set(MAP.map(srvOf).filter(Boolean))) queryServer(srv); };
  draw(); fetchCounts(); showAlert(); showKey();
  let tmr = 0;
  const tick = () => { clearTimeout(tmr); tmr = setTimeout(() => { fetchCounts(); tick(); }, al.checked ? POLL_ALERT_MS : POLL_MS); };   // v52 : delai relu a chaque tour et des que la case change
  tick();
  if (C.mapUrl && /^https?:$/.test(location.protocol)) {
    const urls = String(C.mapUrl).split(',').map(s => s.trim()).filter(Boolean);
    Promise.allSettled(urls.map(u => fetch(new URL(u, location.href).href, { cache: 'no-store' }).then(r => r.ok ? r.json() : Promise.reject(new Error('http ' + r.status))))).then(res => {
      loading = false;
      const merged = [], seen = new Set(); let hdr = null, hdrC = null, got = false;
      for (const [src, x] of res.entries()) { const arr = x.status === 'fulfilled' ? regionsOf(x.value) : null; if (!arr) continue; got = true; if (hdr === null && typeof x.value.showUrl === 'boolean') hdr = x.value.showUrl; if (hdrC === null && typeof x.value.credit === 'boolean') hdrC = x.value.credit;
       for (const r of arr) {
        if (!r || typeof r.name !== 'string' || typeof r.url !== 'string') continue;
        const e = { name: r.name.slice(0, 60), url: r.url.slice(0, 600), x: Number(r.x) | 0, y: Number(r.y) | 0, spawn: String(r.spawn || '').slice(0, 40), room: String(r.room || '').slice(0, 64), presence: /^wss?:\/\//i.test(String(r.presence || '')) ? String(r.presence).slice(0, 300) : '', thumb: safeThumb(r.thumb) ? String(r.thumb).slice(0, 200000) : '', src };
        const k = e.url + '|' + e.room; if (!seen.has(k)) { seen.add(k); merged.push(e); }
       }
      }
      if (hdr !== null) C.showUrl = hdr;
      if (hdrC === false) { C.credit = false; creditOff(); }
      su.checked = urlOn();
      if (merged.length) { MAP = merged; loadErr = ''; } else if (!got) loadErr = tr('map.nofile', urls.join(', '));
      draw(); if (merged.length) fetchCounts();
    });
    urls.forEach((u, i) => fetch(new URL('categories.json', new URL(u, location.href)).href, { cache: 'no-store' }).then(r => r.ok ? r.json() : null).then(j => { if (j) { INFO[i] = readInfo(j); infoN++; draw(); } }).catch(() => {}));   // absent ou illisible : la carte reste sans catégories
  }
})();
</script>
</body>
</html>
"""


def data_path(arg):
    """Fichier de données (carte) : chemin relatif -> dossier de lancement s'il y existe, sinon dossier du script (créé là si absent)."""
    p = pathlib.Path(arg).expanduser()
    if p.is_absolute():
        return p
    here = pathlib.Path.cwd() / p
    return here if here.is_file() else pathlib.Path(__file__).resolve().parent / p


def page_path(arg, base):
    """--update : chemin relatif d'un fichier de carte -> relatif au dossier de la page (-o), jamais au dossier de lancement ni à celui des outils."""
    p = pathlib.Path(arg).expanduser()
    return p if p.is_absolute() else pathlib.Path(base) / p


def where_note(reg, out):
    """Hors --update : une ligne qui dit où le fichier de carte est écrit quand ce n'est pas à côté de la page (-o)."""
    if out and pathlib.Path(reg).resolve().parent != pathlib.Path(out).resolve().parent:
        print(_tr("py.glb2html.carte_0_n_est_pas_a", reg, out))


def thumb_data_url(arg):
    if re.match(r"^https?://", str(arg), re.I):
        return str(arg)[:600]
    p = find_beside(arg)
    if p is None:
        print(_tr("py.glb2html.avertissement_vignette_introuvable_0", arg), file=sys.stderr)
        return ""
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}.get(p.suffix.lower())
    b = p.read_bytes()
    if not mime or len(b) > 140000:
        print(_tr("py.glb2html.avertissement_vignette_ignoree_jpg_png_webp", p), file=sys.stderr)
        return ""
    return f"data:{mime};base64," + base64.b64encode(b).decode("ascii")


def register_region(path, entry):
    """Ajoute ou met à jour (par salon) une région dans le fichier de carte ; les champs non fournis gardent leur valeur."""
    raw = []
    if path.is_file():
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(_tr("py.glb2html.erreur_0_illisible_1", path, e))
    head = {k: v for k, v in raw.items() if k != "regions"} if isinstance(raw, dict) else None   # v47 : l'en-tête (showUrl...) est gardé
    data = [r for r in map_regions(raw) if isinstance(r, dict)]
    i = next((k for k, r in enumerate(data) if (r.get("room") and r.get("room") == entry["room"]) or r.get("id") == entry["id"]), None)
    if i is None:
        data.append({"id": entry["id"], "name": entry["name"], "url": entry["url"], "x": 0, "y": 0, "spawn": "", "room": entry["room"], "thumb": ""})
        i = len(data) - 1
    for k, v in entry.items():
        if v is not None and v != "":
            data[i][k] = v
    out = dict(head, regions=data) if head is not None else data
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def map_page_html(cfg, title):
    return (MAP_PAGE_TEMPLATE.replace("__TITLE_ATTR__", "" if title else 'data-i18n="map.title"').replace("__TITLE__", html.escape(title or "Carte des mondes")).replace("__MAP_VERSION__", MAP_VERSION)
            .replace("__CONFIG__", json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/")))


def build_map_shell():
    """v47 : la page de carte universelle (dist/carte.html) : même texte, octet pour octet, pour tous les sites ; aucune région dedans, elle lit
    regions.json (à côté d'elle) à chaque ouverture. Titre traduit par la page elle-même ; demande un serveur web (http)."""
    return map_page_html({"map": [], "mapUrl": "regions.json", "presenceUrl": "", "showUrl": False}, None)


SCAN_SKIP = {"lib", "_bak", "node_modules"}
SCAN_IMG = (".jpg", ".jpeg", ".png", ".webp")


def _dur_wav(f):
    """1.14.12 : duree d'un WAV (octets par seconde du bloc fmt, taille du bloc data ; flux sans taille : jusqu'a la fin du fichier)."""
    h = f.read(12)
    if len(h) < 12 or h[:4] != b"RIFF" or h[8:12] != b"WAVE":
        return None
    total = os.fstat(f.fileno()).st_size
    brate = 0
    while True:
        c = f.read(8)
        if len(c) < 8:
            return None
        n = int.from_bytes(c[4:8], "little")
        if c[:4] == b"fmt ":
            d = f.read(min(n, 16))
            if len(d) < 16:
                return None
            brate = int.from_bytes(d[8:12], "little")
            f.seek(n - len(d) + (n & 1), 1)
        elif c[:4] == b"data":
            if not brate:
                return None
            if n == 0 or n == 0xFFFFFFFF or f.tell() + n > total:
                n = total - f.tell()
            return n / brate
        else:
            f.seek(n + (n & 1), 1)


def _dur_flac(f):
    """1.14.12 : duree d'un FLAC (bloc STREAMINFO : frequence sur 20 bits, nombre total d'echantillons sur 36 bits)."""
    h = f.read(26)
    if len(h) < 26 or h[:4] != b"fLaC" or (h[4] & 0x7F) != 0:
        return None
    v = int.from_bytes(h[18:26], "big")
    rate, n = v >> 44, v & ((1 << 36) - 1)
    return n / rate if rate and n else None


def _dur_ogg(f):
    """1.14.12 : duree d'un Ogg Vorbis ou Opus (frequence de l'en-tete, position de la derniere page ; Opus : moins le retard de depart)."""
    total = os.fstat(f.fileno()).st_size
    h = f.read(512)
    if len(h) < 40 or h[:4] != b"OggS":
        return None
    pk = h[27 + h[26]:][:32]
    if pk[:8] == b"OpusHead":
        rate, skip = 48000, int.from_bytes(pk[10:12], "little")
    elif pk[:7] == b"\x01vorbis":
        rate, skip = int.from_bytes(pk[12:16], "little"), 0
    else:
        return None
    f.seek(max(0, total - 131072))
    t = f.read()
    i = t.rfind(b"OggS")
    if i < 0 or i + 14 > len(t) or not rate:
        return None
    g = int.from_bytes(t[i + 6:i + 14], "little", signed=True)
    return (g - skip) / rate if g > 0 else None


_MP3_RATES = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}   # clef : bits de version (3 = MPEG-1, 2 = MPEG-2, 0 = MPEG-2.5)
_MP3_KBPS = {(1, 1): (32, 64, 96, 128, 160, 192, 224, 256, 288, 320, 352, 384, 416, 448), (1, 2): (32, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384),
             (1, 3): (32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320), (2, 1): (32, 48, 56, 64, 80, 96, 112, 128, 144, 160, 176, 192, 224, 256),
             (2, 2): (8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}


def _mp3_head(d, p):
    """1.14.12 : en-tete MP3 a l'octet p : (octets de la trame, echantillons, frequence, 1 = MPEG-1 sinon 2, couche, mono) ou None."""
    if p + 4 > len(d) or d[p] != 0xFF or (d[p + 1] & 0xE0) != 0xE0:
        return None
    ver, lay = (d[p + 1] >> 3) & 3, 4 - ((d[p + 1] >> 1) & 3)
    bi, si, pad = d[p + 2] >> 4, (d[p + 2] >> 2) & 3, (d[p + 2] >> 1) & 1
    if ver == 1 or lay == 4 or bi in (0, 15) or si == 3:
        return None
    mpeg = 1 if ver == 3 else 2
    kbps = _MP3_KBPS[(mpeg, lay if mpeg == 1 or lay == 1 else 2)][bi - 1]
    sr = _MP3_RATES[ver][si]
    if lay == 1:
        return (12 * kbps * 1000 // sr + pad) * 4, 384, sr, mpeg, lay, (d[p + 3] >> 6) == 3
    spf = 1152 if (lay == 2 or mpeg == 1) else 576
    return (144 if spf == 1152 else 72) * kbps * 1000 // sr + pad, spf, sr, mpeg, lay, (d[p + 3] >> 6) == 3


def _dur_mp3(f):
    """1.14.12 : duree d'un MP3 : nombre de trames de l'en-tete Xing / Info / VBRI s'il existe, sinon toutes les trames sont comptees (exact, VBR compris)."""
    d = f.read()
    p = 0
    if d[:3] == b"ID3" and len(d) >= 10:
        p = 10 + ((d[6] & 0x7F) << 21 | (d[7] & 0x7F) << 14 | (d[8] & 0x7F) << 7 | (d[9] & 0x7F)) + (10 if d[5] & 0x10 else 0)
    skip = 0
    while p < len(d) and skip < 65536 and not _mp3_head(d, p):
        p += 1
        skip += 1
    h = _mp3_head(d, p)
    if not h:
        return None
    flen, spf, sr, mpeg, lay, mono = h
    if lay == 3:
        x = p + 4 + (32 if (mpeg == 1 and not mono) else 9 if (mpeg == 2 and mono) else 17)   # decalage de l'etiquette Xing / Info selon la version et le nombre de voies
        if d[x:x + 4] in (b"Xing", b"Info") and d[x + 7] & 1:
            return int.from_bytes(d[x + 8:x + 12], "big") * spf / sr
        if d[p + 36:p + 40] == b"VBRI":
            return int.from_bytes(d[p + 14 + 36:p + 18 + 36], "big") * spf / sr
    n = 0
    while True:
        h = _mp3_head(d, p)
        if not h or p + h[0] > len(d):
            break
        n += h[1] / h[2]
        p += h[0]
    return n or None


def _dur_mp4(f):
    """1.14.12 : duree d'un M4A / MP4 (boite moov, puis mvhd : echelle de temps et duree)."""
    total = os.fstat(f.fileno()).st_size

    def boites(a, b):
        p = a
        while p + 8 <= b:
            f.seek(p)
            h = f.read(8)
            if len(h) < 8:
                return
            n, hs = int.from_bytes(h[:4], "big"), 8
            if n == 1:
                n, hs = int.from_bytes(f.read(8), "big"), 16
            elif n == 0:
                n = b - p
            if n < hs:
                return
            yield h[4:8], p + hs, min(p + n, b)
            p += n
    for t, a, b in boites(0, total):
        if t != b"moov":
            continue
        for t2, a2, b2 in boites(a, b):
            if t2 == b"mvhd":
                f.seek(a2)
                d = f.read(32)
                if len(d) < 32:
                    return None
                ts, du = (int.from_bytes(d[20:24], "big"), int.from_bytes(d[24:32], "big")) if d[0] == 1 else (int.from_bytes(d[12:16], "big"), int.from_bytes(d[16:20], "big"))
                return du / ts if ts else None
    return None


def _dur_webm(f):
    """1.15.44 : duree d'un WebM / Matroska (Segment > Info : TimecodeScale et Duration), lue sans outil externe."""
    total = os.fstat(f.fileno()).st_size

    def vint(garde):
        b = f.read(1)
        if not b:
            return None, 0
        n, m = 1, 0x80
        while n <= 8 and not b[0] & m:
            n, m = n + 1, m >> 1
        if n > 8:
            return None, 0
        v = (b[0] & (m - 1)) if not garde else b[0]
        r = f.read(n - 1)
        if len(r) < n - 1:
            return None, 0
        for c in r:
            v = (v << 8) | c
        return v, n

    def elements(a, b):
        p = a
        while p < b:
            f.seek(p)
            i, ni = vint(True)
            t, nt = vint(False)
            if i is None or t is None:
                return
            deb = p + ni + nt
            fin = b if t == (1 << (7 * nt)) - 1 else min(deb + t, b)
            yield i, deb, fin
            p = fin
    ech, du = 1000000, None
    for i, a, b in elements(0, total):
        if i != 0x18538067:   # Segment
            continue
        for i2, a2, b2 in elements(a, b):
            if i2 != 0x1549A966:   # Info
                continue
            for i3, a3, b3 in elements(a2, b2):
                f.seek(a3)
                d = f.read(b3 - a3)
                if i3 == 0x2AD7B1:
                    ech = int.from_bytes(d, "big")
                elif i3 == 0x4489 and len(d) in (4, 8):
                    du = struct.unpack(">f" if len(d) == 4 else ">d", d)[0]
            return du * ech / 1e9 if du else None
    return None


def audio_duration(path):
    """1.14.12 : duree en secondes (3 decimales) d'un fichier son ou video (1.15.44), lue dans ses en-tetes sans aucun outil externe : wav, flac, ogg / oga / opus, mp3, m4a, mp4 / m4v, webm.
    None pour un autre format (aac brut, weba, ogv) ou un fichier illisible : la liste garde alors null a cette place."""
    lecteur = {".wav": _dur_wav, ".flac": _dur_flac, ".ogg": _dur_ogg, ".oga": _dur_ogg, ".opus": _dur_ogg, ".mp3": _dur_mp3, ".m4a": _dur_mp4,
               ".mp4": _dur_mp4, ".m4v": _dur_mp4, ".webm": _dur_webm, ".mkv": _dur_webm}.get(pathlib.Path(path).suffix.lower())
    if not lecteur:
        return None
    try:
        with open(path, "rb") as f:
            d = lecteur(f)
    except (OSError, ValueError, IndexError, KeyError):
        return None
    return round(d, 3) if d and 0 < d < 86400 else None


def audio_list(folder, dry, exts=None, video=False, none=None, nom="playlist.json", durees=False):
    """1.11.4 --audio-list : ecrit FOLDER/playlist.json, les fichiers son du dossier (pas des sous-dossiers) par ordre alphabetique sans tenir compte
    des majuscules, les nombres compares comme des nombres (2-x avant 10-x). Un site heberge ne peut pas lister un dossier : la page lit ce fichier.
    Ne touche ni a la page ni aux zones. Avec --dry-run : affiche sans ecrire.
    durees (1.14.12 ; videos aussi depuis la 1.15.44) : ecrit aussi "durations", les durees en secondes dans le meme ordre (null si illisible ; la cle manque si aucune ne l'est)."""
    folder = pathlib.Path(folder).expanduser()
    if not folder.is_dir():
        sys.exit(_tr("py.glb2html.audio.nofolder", folder))
    cle = lambda n: [int(t) if i % 2 else t.lower() for i, t in enumerate(re.split(r"([0-9]+)", n))]   # comme natKey du viewer
    exts = exts or AUDIO_EXTS
    names = sorted((p.name for p in folder.iterdir() if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in exts), key=cle)
    durs = [audio_duration(folder / n) for n in names] if durees else None
    for i, n in enumerate(names, 1):
        d = durs[i - 1] if durs else None
        print(f"  {i:3d}. {n}" + (f"  ({int(d // 60)}:{int(d % 60):02d})" if d else ""))
    if not names:
        print(_tr(none or ("py.glb2html.video.none" if video else "py.glb2html.audio.none"), folder, " ".join(exts)), file=sys.stderr)
    manque = [n for n, d in zip(names, durs or []) if not d]
    if manque:
        print(_tr("py.glb2html.audio.dur.miss", len(manque), ", ".join(manque[:5]) + (" ..." if len(manque) > 5 else "")), file=sys.stderr)
    dest = folder / nom
    liste = {"tracks": names}
    if durs and any(durs):
        liste["durations"] = durs
    texte = json.dumps(liste, ensure_ascii=False, indent=2) + "\n"
    if dry:
        print(_tr("py.glb2html.audio.dry", len(names), dest))
        return
    dest.write_bytes(texte.encode("utf-8"))
    print(_tr("py.glb2html.audio.done", len(names), dest))


def scan_sites(root, dry, prune=False):
    """v49 : parcourt le dossier des sites (coquille commune à la racine) et met à jour root/regions.json : une fiche par NOM.config.json
    (adresse index.html?region=dossier/NOM, salon, serveur de présence, vignette NOM.jpg/.png/.webp à côté). Reconnaît une fiche par son salon,
    sinon par son adresse ; garde le nom, la place, l'arrivée et l'en-tête ; ne touche pas aux fiches externes ; ne supprime rien (sauf avec prune : les fiches locales
    introuvables sont retirées). Le nom d'une NOUVELLE fiche est le « title » de la config s'il existe, sinon le nom du fichier."""
    root = pathlib.Path(root).expanduser()
    if not root.is_dir():
        sys.exit(_tr("py.glb2html.scan.nofolder", root))
    if not (root / "index.html").is_file():
        print(_tr("py.glb2html.scan.noshell", root), file=sys.stderr)
    reg = root / "regions.json"
    raw = {"showUrl": False, "regions": []}
    if reg.is_file():
        try:
            raw = json.loads(reg.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(_tr("py.glb2html.erreur_0_illisible_1", reg, e))
    head = {k: v for k, v in raw.items() if k != "regions"} if isinstance(raw, dict) else None
    data = [r for r in map_regions(raw) if isinstance(r, dict)]
    local = lambda u: bool(u) and not re.match(r"^[a-z][a-z0-9+.\-]*:", str(u), re.I)
    found = []
    for cf in sorted(root.rglob("*.config.json")):
        rel = cf.relative_to(root)
        if any(p in SCAN_SKIP or p.startswith(".") for p in rel.parts[:-1]):
            continue
        try:
            c = json.loads(cf.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(_tr("py.glb2html.scan.badcfg", cf, e), file=sys.stderr)
            continue
        if not isinstance(c, dict) or "room" not in c:
            continue
        stem = cf.name[:-len(".config.json")]
        name = "/".join(rel.parts[:-1] + (stem,))
        if str(c.get("password") or "").strip():      # 1.17.16 : region privee : pas sur la carte
            url = "index.html?region=" + name
            la = [r for r in data if r.get("url") == url or (c.get("room") and r.get("room") == str(c["room"]).strip()[:64] and local(r.get("url")))]
            data = [r for r in data if not any(r is x for x in la)]
            print(_tr("py.glb2html.scan.private", name) + "".join(_tr("py.glb2html.scan.private.off", r.get("name"), r.get("x"), r.get("y")) for r in la))
            continue
        img = next((cf.with_name(stem + e) for e in SCAN_IMG if cf.with_name(stem + e).is_file()), None)
        found.append({"name": str(c.get("title") or "").strip()[:60] or stem, "url": "index.html?region=" + name, "room": str(c.get("room") or "").strip()[:64],
                      "presence": str(c.get("presenceUrl") or ""), "thumb": urllib.parse.quote(img.relative_to(root).as_posix()) if img else ""})
    # 1.13.31 : deux configs de meme salon se rattacheraient a la meme fiche et s'ecraseraient l'adresse a tour de role : signalees et laissees de cote
    by_room = {}
    for f in found:
        if f["room"]:
            by_room.setdefault(f["room"], []).append(f)
    dup = {k: v for k, v in by_room.items() if len(v) > 1}
    for k, v in dup.items():
        print(_tr("py.glb2html.scan.dup", k, ", ".join(x["url"][len("index.html?region="):] for x in v)), file=sys.stderr)
    used = {(int(r.get("x") or 0), int(r.get("y") or 0)) for r in data}
    ids = {str(r.get("id") or "") for r in data}
    added = updated = same = 0
    seen = set()
    for f in found:
        if f["room"] in dup:   # fiche ni ajoutee, ni modifiee, ni retiree (marquee vue : --prune-missing ne la retire pas)
            seen.update(k for k, r in enumerate(data) if r.get("room") == f["room"] or r.get("url") == f["url"])
            continue
        i = next((k for k, r in enumerate(data) if f["room"] and r.get("room") == f["room"]), None)
        if i is None:
            i = next((k for k, r in enumerate(data) if r.get("url") == f["url"]), None)
        if i is None:
            x = 0
            while (x, 0) in used:
                x += 1
            used.add((x, 0))
            rid = _slug(f["room"] or f["name"]) or "region"
            while rid in ids:
                rid += "-2"
            ids.add(rid)
            data.append({"id": rid, "name": f["name"], "url": f["url"], "x": x, "y": 0, "spawn": "", "room": f["room"], "thumb": f["thumb"], "presence": f["presence"]})
            seen.add(len(data) - 1)
            added += 1
            print(_tr("py.glb2html.scan.add", f["name"], f["url"], x, 0))
            continue
        seen.add(i)
        r, ch = data[i], []
        for k in ("url", "room", "presence", "thumb"):
            if f[k] and r.get(k) != f[k]:
                r[k] = f[k]
                ch.append(k)
        if ch:
            updated += 1
            print(_tr("py.glb2html.scan.upd", r.get("name"), ", ".join(ch)))
        else:
            same += 1
    ext = sum(1 for r in data if not local(r.get("url")))
    orph = [r for k, r in enumerate(data) if k not in seen and local(r.get("url"))]
    for r in orph:
        print(_tr("py.glb2html.scan.pruned" if prune else "py.glb2html.scan.orphan", r.get("name"), r.get("url")))
    if prune and orph:
        data = [r for r in data if not any(r is o for o in orph)]
    print(_tr("py.glb2html.scan.summary", added, updated, same, ext, 0 if prune else len(orph), reg))
    if prune:
        print(_tr("py.glb2html.scan.prunedtotal", len(orph)))
    if dry:
        print(_tr("py.glb2html.scan.dry"))
        return
    out = dict(head, regions=data) if head is not None else data
    reg.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


def write_map_page(path, entries, presence_url, map_url, title, credit=True):
    cfg = {"map": clean_map(entries), "mapUrl": str(map_url or "")[:1200], "presenceUrl": fix_presence_url(presence_url), "showUrl": bool(entries.get("showUrl")) if isinstance(entries, dict) else False}
    if not credit or (isinstance(entries, dict) and entries.get("credit") is False):     # 1.10.13 : sans l'icône « Réalisé avec Web_3d »
        cfg["credit"] = False
    page = map_page_html(cfg, title)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")
    print(_tr("py.glb2html.carte_page_carte_0_region_s", len(cfg['map']), path))


def clean_sea_hole(v, calme=False):
    """Trous de la mer (1.17.20 ; plusieurs : 1.17.21) : liste de {"x", "z", "radius"} (repère des zones), rayon de 0,5 à 600 m, 16 au plus ; un seul objet et [x, z, rayon] sont acceptés.
    calme : zones calmes en plus de la première (--hole) : avec "fade" (0 à 200 m, 10 par défaut), 8 au plus. None si rien n'est lisible."""
    L = [v] if isinstance(v, dict) or (isinstance(v, (list, tuple)) and v and all(isinstance(n, (int, float)) for n in v)) else v
    out = []
    for h in L if isinstance(L, (list, tuple)) else []:
        h = [h.get("x"), h.get("z"), h.get("radius"), h.get("fade", 10)] if isinstance(h, dict) else list(h) if isinstance(h, (list, tuple)) else []
        try:
            x, z, r = (float(n) for n in h[:3])
            f = float(h[3]) if len(h) > 3 else 10.0
        except (TypeError, ValueError):
            continue
        if not all(math.isfinite(n) for n in (x, z, r, f)) or r <= 0:
            continue
        o = {"x": round(x, 3), "z": round(z, 3), "radius": round(clamp(r, 0.5, 600), 3)}
        if calme:
            o["fade"] = round(clamp(f, 0, 200), 3)
        out.append(o)
    return out[:8 if calme else 16] or None


def clean_calm_zones(v):
    return clean_sea_hole(v, True)


def settings_defaults(S):
    """Valeurs par défaut tirées d'un fichier de réglages enregistré par le viewer (« Enregistrer dans un fichier »)."""
    c = S.get("cfg") if isinstance(S.get("cfg"), dict) else {}
    cam = S.get("camera") if isinstance(S.get("camera"), dict) else {}
    d = {}
    def put(dest, v, conv):
        if v is None:
            return
        try:
            d[dest] = conv(v)
        except (TypeError, ValueError, IndexError):
            pass
    vec = lambda v: tuple(float(x) for x in list(v)[:3]) if len(v) >= 3 else (_ for _ in ()).throw(ValueError())
    for k, dest, conv in (("rotate", "rotate", int), ("hole", "hole", float), ("holeFade", "hole_fade", float), ("holeX", "hole_x", float), ("holeZ", "hole_z", float),
                          ("wave", "wave", float), ("seaY", "sea_y", float), ("seaM", "sea_m", float), ("seaHole", "sea_hole", clean_sea_hole), ("calmZones", "calm_zones", clean_calm_zones), ("seaSegments", "sea_segments", int), ("seaColor", "sea_color", int),
                          ("skyColor", "sky_color", int), ("foliageCutout", "foliage_cutout", float), ("anim", "anim_enabled", bool),
                          ("sea", "sea_enabled", bool), ("retina", "retina", bool), ("light", "light", bool), ("mergeStatic", "merge_static", bool), ("walk", "walk", bool), ("eyeHeight", "eye_height", float),
                          ("walkSpeed", "walk_speed", float), ("walkIgnore", "walk_ignore", str), ("solidMaterials", "solid_materials", str), ("names", "names", bool), ("chat", "chat", bool),
                          ("chatFade", "chat_fade", float), ("presenceUrl", "presence_url", str), ("room", "room", str), ("spectate", "spectate", bool),
                          ("panel", "panel", bool), ("mapUrl", "map_url", str), ("zoneMarker", "zone_marker", str), ("showSpawns", "show_spawns", bool), ("zoneCone", "zone_cone", bool), ("fly", "fly", bool), ("zoneInfoDist", "zone_info_dist", float), ("modelLazy", "model_lazy", float), ("ambient", "ambient", float), ("oarLight", "oar_light", float), ("compass", "compass", bool), ("night", "night", bool), ("pulse", "pulse", bool), ("northDeg", "north", float), ("libUrl", "lib_url", str)):
        put(dest, c.get(k), conv)
    put("target_explicit", S.get("targetExplicit"), bool)
    put("zoom", cam.get("zoom"), float)
    put("cam_dir", cam.get("camDir"), vec)
    put("target", cam.get("target"), vec)
    if S.get("profile") in ("public", "private", "perso"):
        d["profile"] = PROFILE_OLD.get(S["profile"], S["profile"])
    return d


def vendor_bytes(rel: str, vendor_dir: pathlib.Path | None) -> bytes:
    if vendor_dir:
        p = vendor_dir / rel
        if not p.is_file():
            sys.exit(_tr("py.glb2html.erreur_0_introuvable_vendor_doit_pointer", p))
        return p.read_bytes()
    p = CACHE_DIR / rel
    if not p.is_file():
        p.parent.mkdir(parents=True, exist_ok=True)
        print(_tr("py.glb2html.cache_telechargement_0", CDN + rel))
        try:
            with urllib.request.urlopen(CDN + rel, timeout=60) as r:
                data = r.read()
        except Exception as e:
            sys.exit(_tr("py.glb2html.erreur_telechargement_impossible_0_utilise_v", e))
        p.write_bytes(data)
    return p.read_bytes()


def fix_imports(src: bytes) -> str:
    # les imports relatifs ne se résolvent pas depuis une URL data: (ni depuis lib/ à plat) -> spécificateurs nus de l'importmap
    return src.decode("utf-8").replace("'../utils/BufferGeometryUtils.js'", "'three/addons/utils/BufferGeometryUtils.js'")


def js_data_url(src: bytes) -> str:
    return "data:text/javascript;base64," + base64.b64encode(fix_imports(src).encode("utf-8")).decode("ascii")


def bin_data_url(src: bytes, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(src).decode("ascii")


def inspect_glb(data: bytes, name: str) -> set:
    if len(data) < 20 or data[:4] != b"glTF":
        raise ValueError(_tr("py.glb2html.0_pas_un_glb_magic_absent", name))
    version, total = struct.unpack_from("<II", data, 4)
    if version != 2:
        raise ValueError(_tr("py.glb2html.0_gltf_version_1_non_supportee", name, version))
    if total != len(data):
        raise ValueError(_tr("py.glb2html.0_taille_annoncee_1_taille_fichier", name, total, len(data)))
    clen, ctype = struct.unpack_from("<II", data, 12)
    if ctype != 0x4E4F534A:
        raise ValueError(_tr("py.glb2html.0_premier_chunk_non_json", name))
    gltf = json.loads(data[20:20 + clen].decode("utf-8"))
    used = set(gltf.get("extensionsUsed", [])) | set(gltf.get("extensionsRequired", []))
    ext_refs = [x.get("uri") for x in gltf.get("buffers", []) + gltf.get("images", [])
                if x.get("uri") and not x["uri"].startswith("data:")]
    if ext_refs:
        raise ValueError(_tr("py.glb2html.0_reference_des_fichiers_externes_1", name, ext_refs[:3]))
    if "KHR_texture_basisu" in used:
        raise ValueError(_tr("py.glb2html.0_textures_ktx2_basis_non_gerees", name))
    return used


HTML_TEMPLATE = r"""__HTML_TEMPLATE__"""

DRACO_JS = r"""__DRACO_JS__"""

MESHOPT_JS = r"""__MESHOPT_JS__"""

# 1.16.85 : avatars proposes, danses et orbe (src/avatars, integres par build.py) : JSON { fichier: adresse data: }, une seule ligne, relue aussi par le viewer
AVATARS_DATA = r'''__AVATARS_PACK__'''


def build_cfg(name: str, *, title="", rotate=ROTATE, hole=HOLE_RADIUS, hole_fade=HOLE_FADE, hole_x=HOLE_X, hole_z=HOLE_Z, wave=WAVE_AMP,
               sea_y=SEA_Y, sea_m=None, sea_hole=None, calm_zones=None, zoom=ZOOM_RATIO, cam_dir=CAM_DIR, target=TARGET, sea_enabled=SEA_ENABLED,
               anim_enabled=ANIM_ENABLED, retina=RETINA_ENABLED, light=LIGHT_ENABLED, merge_static=MERGE_STATIC_ENABLED, foliage_cutout=FOLIAGE_CUTOUT,
               sea_color=SEA_COLOR, sky_color=SKY_COLOR, sea_segments=SEA_SEGMENTS, walk=WALK_ENABLED, eye_height=EYE_HEIGHT, walk_speed=WALK_SPEED, walk_ignore=WALK_IGNORE, solid_materials=SOLID_MATERIALS, names=NAMES_ENABLED, presence_url=PRESENCE_URL, room=ROOM, chat=CHAT_ENABLED, chat_fade=CHAT_FADE, zones=None, profile=PROFILE, spectate=SPECTATE, panel=PANEL, zones_live=ZONES_LIVE, map_entries=None, map_url=MAP_URL, modular=False, zone_marker=ZONE_MARKER, show_spawns=SHOW_SPAWNS, zone_cone=ZONE_CONE, fly=FLY_ENABLED, zone_info_dist=ZONE_INFO_DIST, model_lazy=MODEL_LAZY, ambient=AMBIENT, oar_light=OAR_LIGHT, compass=COMPASS, night=NIGHT, pulse=PULSE, north=NORTH_DEG, lib_url="", make_default=False, target_explicit=TARGET_EXPLICIT, tiles=None, tile_radius=TILE_RADIUS, tile_margin=TILE_MARGIN, tile_max_mo=TILE_MAX_MO, tile_max_tri=TILE_MAX_TRI, tile_concurrency=TILE_CONCURRENCY, credit=True, no_export=False, no_edit=False, no_drive=False) -> dict:
    """Le dictionnaire de réglages `cfg` : identique dans la page autonome et dans <page>.config.json (mode modulaire),
    sauf que le mode modulaire garde les zones hors de la config (fichier <page>.zones.json, relu à chaque ouverture)."""
    presence_url = fix_presence_url(presence_url)
    cfg = {
        "rotate": clean_rotate(rotate), "hole": float(hole), "holeFade": float(hole_fade), "holeX": float(hole_x), "holeZ": float(hole_z), "wave": float(wave), "seaY": float(sea_y),
        **({"seaM": round(clamp(float(sea_m), -50, 250), 3)} if sea_m is not None else {}),      # 1.10.26 : mer en repère de la région (absente : seaY, repère de la page)
        "zoom": float(zoom), "camDir": list(map(float, cam_dir)), "target": list(map(float, target)),
        "sea": bool(sea_enabled), "anim": bool(anim_enabled), "retina": bool(retina), "light": bool(light), "mergeStatic": bool(merge_static),
        "foliageCutout": max(0.0, min(0.5, float(foliage_cutout))), "seaSize": SEA_SIZE, "seaSegments": int(sea_segments),
        "seaColor": int(sea_color), "skyColor": int(sky_color),
        "walk": bool(walk), "eyeHeight": float(eye_height), "walkSpeed": float(walk_speed), "walkIgnore": str(walk_ignore), "solidMaterials": str(solid_materials),
        "names": bool(names), "chat": bool(chat), "profile": PROFILE_OLD.get(profile, profile), "version": VERSION, "panel": bool(panel), "zonesLive": str(zones_live or ""),
        "map": clean_map(json.loads(MAP_JSON) if map_entries is None else map_entries), "mapUrl": str(map_url or "")[:1200], "spectate": bool(presence_url) if spectate is None else bool(spectate),
        "zones": clean_zones(json.loads(ZONES_JSON) if zones is None else zones, profile), "chatFade": float(chat_fade), "presenceUrl": str(presence_url), "room": str(room) or pathlib.Path(name).stem,
        "zoneMarker": ZONE_MARKER_OLD.get(zone_marker, zone_marker) if ZONE_MARKER_OLD.get(zone_marker, zone_marker) in ZONE_MARKERS else "dot", "showSpawns": bool(show_spawns), "zoneCone": bool(zone_cone), "fly": bool(fly), "targetExplicit": bool(target_explicit),
        "zoneInfoDist": max(5.0, min(500.0, float(zone_info_dist))), "modelLazy": max(0.0, min(500.0, float(model_lazy))), "ambient": max(0.0, min(1.0, float(ambient))), "oarLight": max(0.0, min(3.0, float(oar_light))), "compass": bool(compass), "night": bool(night), "pulse": bool(pulse), "northDeg": float(north) % 360.0, "libUrl": str(lib_url or ""),
    }
    trou = clean_sea_hole(sea_hole)      # 1.17.20 : clé présente seulement s'il y a un trou
    if trou:
        cfg["seaHole"] = trou
    calmes = clean_calm_zones(calm_zones)      # 1.17.21
    if calmes:
        cfg["calmZones"] = calmes
    if modular:
        cfg["zones"], cfg["zonesLive"] = [], ""
        if title:   # 1.4.7 : titre affiche dans l'onglet (facultatif) ; sans lui, le titre est le salon (room)
            cfg["title"] = str(title).strip()[:60]
    if not credit:   # 1.10.13 : sans l'icône « Réalisé avec Web_3d » ; clé présente seulement dans ce cas (sans elle, la config est celle d'avant)
        cfg["credit"] = False
    if no_export:    # 1.15.200 : --no-export : le bouton Exporter d'un objet est caché aux visiteurs (le créateur le garde) ; clé présente seulement dans ce cas
        cfg["noExport"] = True
    if no_edit:      # 1.15.246 : --no-edit-objects : seul le créateur déplace, redimensionne, efface et importe des objets ; clé présente seulement dans ce cas
        cfg["noEdit"] = True
    if no_drive:     # 1.15.246 : --no-drive-objects : seul le créateur conduit un objet ; clé présente seulement dans ce cas
        cfg["noDrive"] = True
    if tiles:
        # mode tuiles : clés présentes seulement dans ce cas (sans « tiles », la config est celle d'avant)
        cfg.update({"tiles": str(tiles), "tileRadius": float(tile_radius), "tileMargin": float(tile_margin), "tileMaxMB": float(tile_max_mo),
                    "tileMaxTriangles": int(tile_max_tri), "tileConcurrency": int(tile_concurrency)})
    return cfg


SHELL_BOOT_OLD = "const C = JSON.parse(document.getElementById('cfg').textContent);"
SHELL_MSG_OLD = '<div id="msg" data-i18n="page.loading">Chargement…</div>\n'
# script classique : depuis le disque, les modules sont bloqués par le navigateur et le module de la page ne s'exécute jamais
SHELL_MSG_NEW = SHELL_MSG_OLD + """<script>
if (location.protocol === 'file:') document.getElementById('msg').textContent = tr('page.shell.file', decodeURIComponent(location.pathname.split('/').pop()) + location.search);
</script>
"""
# la coquille ne contient aucun nom : X.html charge X.config.json, X.glb, X.zones.json (puis zones.json) du même dossier
SHELL_BOOT_NEW = r"""// fichiers frères : par défaut déduits du nom de la page (copier X.html en Y.html et ses frères en Y.* suffit) ;
// avec ?region=NOM, de NOM : une seule coquille peut servir plusieurs régions du même dossier
const BOOT = await (async () => {
  const fail = raison => { document.getElementById('msg').textContent = tr('page.shell.error', raison); throw new Error(raison); };
  // même règle que valid_region_name (gen_tpl.py), à garder identique : un nom simple = un seul nom de fichier ; dossier/nom ou a/b/nom = segments de lettres, chiffres,
  // point (pas au début), tiret, souligné, espace et parenthèses ; jamais « .. », « : », « \ », « ? », « # », ni chemin commençant par « / »
  const okRegion = nom => {
    if (!nom || nom.length > 200) return false;
    if (!nom.includes('/')) return !/[\/\\:?#\x00-\x1f]/.test(nom) && !nom.includes('..') && !nom.startsWith('.');
    return nom.split('/').every(s => /^[\p{L}\p{N}_()\- ][\p{L}\p{N}_()\- .]*$/u.test(s) && s.trim() !== '' && !s.includes('..'));
  };
  const clean = s => String(s || '').replace(/\.html?$/i, '');
  // fichiers de la région NOM (ou a/b/NOM) : tous relatifs au dossier de la région (dir) ; les zones se cherchent aussi dans zones.json de ce dossier
  const mk = nom => {
    const i = nom.lastIndexOf('/'), dir = i < 0 ? '' : nom.slice(0, i).split('/').map(encodeURIComponent).join('/') + '/', e = dir + encodeURIComponent(nom.slice(i + 1));
    return { dir, name: nom, config: e + '.config.json', glb: e + '.glb', zones: [e + '.zones.json', dir + 'zones.json'], about: e + '.about', scenes: e + '.scenes.json', lights: e + '.lights.json', doors: e + '.doors.json', teleports: e + '.teleports.json', vehicles: e + '.vehicles.json', slides: e + '.slides.json', effects: e + '.effects.json', particles: e + '.particles.json' };   // 1.4.5 : about = base de NOM.about.<langue>.txt et NOM.about.txt
  };
  const q = new URLSearchParams(location.search);
  if (q.has('region')) {
    // NOM ne peut être ni une adresse ni un chemin vers un dossier parent (aucune requête avant ce contrôle)
    const nom = clean(q.get('region'));
    if (!okRegion(nom)) fail(tr('page.shell.badregion', nom));
    return mk(nom);
  }
  // sans ?region= : (a) X.config.json du nom de la page ; (b) default.json {"region": "NOM"} ; (c) la première entrée de regions.json d'adresse relative ; (d) message
  let f = location.pathname.split('/').pop() || '';
  try { f = decodeURIComponent(f); } catch (x) {}
  const own = mk(clean(f) || 'index');
  const probe = async b => { try { const r = await fetch(b.config, { cache: 'no-store' }); if (r.ok) { b.res = r; return b; } } catch (x) {} return null; };
  const relRegion = u => {
    u = String(u || '');
    if (/^[a-z][a-z0-9+.\-]*:/i.test(u) || /^[\/\\]/.test(u)) return null;
    try { const nom = clean(new URL(u, 'http://x/').searchParams.get('region')); return okRegion(nom) ? nom : null; } catch (x) { return null; }
  };
  const a = await probe(own); if (a) return a;
  try {
    const r = await fetch('default.json', { cache: 'no-store' });
    if (r.ok) { const d = await r.json(); const nom = clean(d && d.region); if (okRegion(nom)) { const b = await probe(mk(nom)); if (b) return b; } }
  } catch (x) {}
  try {
    const r = await fetch('regions.json', { cache: 'no-store' });
    if (r.ok) {
      const d = await r.json(), liste = Array.isArray(d) ? d : (d && Array.isArray(d.regions) ? d.regions : []);
      for (const e of liste) { const nom = relRegion(e && e.url); if (nom) { const b = await probe(mk(nom)); if (b) return b; } }
    }
  } catch (x) {}
  document.getElementById('msg').textContent = tr('page.shell.noregion', own.config);
  throw new Error('region');
})();
// 1.17.16 : region privee : « password » de X.config.json, ecrit en clair ou brouille (« sha256:sel:empreinte »). Rien d'autre n'est charge avant le bon mot de passe, retenu par ce navigateur. Cela ecarte les curieux ; ce n'est
// pas un coffre : qui connait l'adresse d'un fichier de la region peut toujours le telecharger
const PRIVE = (() => {
  const hex = s => {   // SHA-256 : crypto.subtle n'existe pas en http
    const b = [...new TextEncoder().encode(s)], n = b.length * 8, K = [], H = [], R = (x, k) => (x >>> k) | (x << (32 - k)), f = x => ((x - Math.floor(x)) * 4294967296) | 0;
    for (let p = 2; K.length < 64; p++) { let ok = true; for (let d = 2; d * d <= p; d++) if (p % d === 0) { ok = false; break; } if (ok) { if (H.length < 8) H.push(f(Math.sqrt(p))); K.push(f(Math.cbrt(p))); } }
    b.push(128); while (b.length % 64 !== 56) b.push(0); for (const x of [Math.floor(n / 4294967296), n]) b.push((x >>> 24) & 255, (x >>> 16) & 255, (x >>> 8) & 255, x & 255);
    for (let i = 0; i < b.length; i += 64) {
      const w = []; for (let t = 0; t < 64; t++) { if (t < 16) w[t] = (b[i + t * 4] << 24) | (b[i + t * 4 + 1] << 16) | (b[i + t * 4 + 2] << 8) | b[i + t * 4 + 3]; else { const x = w[t - 15], y = w[t - 2]; w[t] = (w[t - 16] + (R(x, 7) ^ R(x, 18) ^ (x >>> 3)) + w[t - 7] + (R(y, 17) ^ R(y, 19) ^ (y >>> 10))) | 0; } }
      let [a, c, d, e, g, h, j, k] = H;
      for (let t = 0; t < 64; t++) { const u = (k + (R(g, 6) ^ R(g, 11) ^ R(g, 25)) + ((g & h) ^ (~g & j)) + K[t] + w[t]) | 0, v = ((R(a, 2) ^ R(a, 13) ^ R(a, 22)) + ((a & c) ^ (a & d) ^ (c & d))) | 0; k = j; j = h; h = g; g = (e + u) | 0; e = d; d = c; c = a; a = (u + v) | 0; }
      [a, c, d, e, g, h, j, k].forEach((x, q) => { H[q] = (H[q] + x) | 0; });
    }
    return H.map(x => (x >>> 0).toString(16).padStart(8, '0')).join('');
  };
  const net = m => String(m === undefined || m === null ? '' : m).normalize('NFC').trim(), cle = 'web3d_priv_' + new URL(BOOT.config, location.href).pathname;
  return {
    cle, net,
    brouille(mot) { const s = [...crypto.getRandomValues(new Uint8Array(6))].map(x => x.toString(16).padStart(2, '0')).join(''); return 'sha256:' + s + ':' + hex(s + ':' + net(mot)); },
    bon(attendu, mot) { const a = net(attendu), p = /^sha256:([0-9a-f]+):([0-9a-f]{64})$/i.exec(a); if (!net(mot)) return false; return p ? hex(p[1] + ':' + net(mot)) === p[2].toLowerCase() : a === net(mot); },
    lu() { try { return localStorage.getItem(cle) || ''; } catch (e) { return ''; } },
    retient(mot) { try { if (mot) localStorage.setItem(cle, net(mot)); else localStorage.removeItem(cle); } catch (e) {} }
  };
})();
const C = await (async () => {
  const fail = (nom, raison) => { document.getElementById('msg').textContent = tr('page.shell.notfound', nom, raison); throw new Error(nom + ' : ' + raison); };
  let r = BOOT.res;
  if (!r) {
    try { r = await fetch(BOOT.config, { cache: 'no-store' }); } catch (e) { fail(BOOT.config, tr('page.shell.network')); }
    if (!r.ok) fail(BOOT.config, 'HTTP ' + r.status);
  }
  const cfg = await r.json();
  if (PRIVE.net(cfg.password) && !PRIVE.bon(cfg.password, PRIVE.lu())) await new Promise(entre => {
    const msg = document.getElementById('msg'), f = document.createElement('form'), l = document.createElement('label'), i = document.createElement('input'), b = document.createElement('button'), d = document.createElement('div');
    f.id = 'privForm'; l.textContent = tr('page.priv.ask'); i.type = 'password'; i.autocomplete = 'current-password'; i.id = 'privMot'; l.htmlFor = i.id; b.type = 'submit'; b.textContent = tr('page.priv.enter'); d.setAttribute('role', 'alert'); d.textContent = PRIVE.lu() ? tr('page.priv.changed') : '';
    f.append(l, i, b, d); msg.textContent = ''; msg.append(f); i.focus();
    f.onsubmit = e => { e.preventDefault(); if (!PRIVE.bon(cfg.password, i.value)) { d.textContent = tr('page.priv.bad'); i.select(); return; } PRIVE.retient(i.value); msg.textContent = tr('page.loading'); entre(); };
  });
  cfg.imageBase = BOOT.dir || '';   // les images des zones « image » se cherchent dans le dossier de la région (à côté du .glb)
  if (cfg.tiles && BOOT.dir) cfg.tiles = BOOT.dir + cfg.tiles;   // région dans un sous-dossier : les chemins de la config sont relatifs à ce dossier
  // zones relues à chaque ouverture : X.zones.json, sinon zones.json du même dossier, sinon aucune
  cfg.zones = [];
  for (const nom of BOOT.zones) {
    try {
      const rz = await fetch(nom, { cache: 'no-store' }); if (!rz.ok) continue;
      const liste = await rz.json(); if (!Array.isArray(liste)) continue;
      cfg.zones = liste.filter(z => z && (cfg.profile === 'private' || cfg.profile === 'perso' || !z.private)); cfg.zonesFile = nom; break;
    } catch (e) {}
  }
  if (!cfg.zonesFile) cfg.zonesNew = BOOT.zones[0];   // 1.17.12 : region sans zones : le fichier que le mode « Zones » creera
  cfg.scenesUrl = BOOT.scenes || '';   // 1.15.72 : scenes du DJ (X.scenes.json), lues par la fenetre DJ seulement quand elle s'ouvre (pas de requete pour les visiteurs)
  cfg.particlesUrl = BOOT.particles || '';   // 1.15.243 : particules de l'OAR (X.particles.json, ecrit par oar2glb.py)
  cfg.doorsUrl = BOOT.doors || '';   // 1.15.272 : portes de l'OAR (X.doors.json, ecrit par oar2glb.py)
  cfg.teleportsUrl = BOOT.teleports || '';   // 1.16.25 : panneaux de teleportation de l'OAR (X.teleports.json, ecrit par oar2glb.py)
  cfg.vehiclesUrl = BOOT.vehicles || '';   // 1.16.30 : vehicules de l'OAR (X.vehicles.json, ecrit par oar2glb.py)
  cfg.slidesUrl = BOOT.slides || '';   // 1.16.36 : objets de l'OAR qui changent d'image (X.slides.json et X.slides/, ecrits par oar2glb.py)
  cfg.effectsUrl = BOOT.effects || '';   // 1.16.41 : feux, fumees, fontaines au clic (X.effects.json et X.effects/, ecrits par oar2glb.py)
  cfg.lightsUrl = BOOT.lights || '';   // 1.15.85 : lumieres de l'OAR (X.lights.json, ecrit par oar2glb.py), lues par la page apres sa creation
  return cfg;
})();
document.title = C.title || C.room || document.title;
{ const sky = '#' + (Number(C.skyColor) >>> 0).toString(16).padStart(6, '0'); document.documentElement.style.background = sky; document.body.style.background = sky; }"""
SHELL_CFG_TAG = '<script type="application/json" id="cfg">__CONFIG__</script>\n'
SHELL_OAR_TAG = '<script type="application/json" id="oar">__OAR__</script>\n'      # 1.15.275 : portes, lumieres et particules de l'OAR : page autonome seulement
SHELL_AVF_TAG = '<script type="application/json" id="avf">__AVATARS__</script>\n'      # 1.16.85 : avatars, danses et orbe : page autonome seulement
SHELL_GLB_TAG = '<script type="application/octet-stream" id="glb">__GLB_B64__</script>\n'
SHELL_LOAD_OLD = "await viewer.loadBuffer(await b64ToBuffer(document.getElementById('glb').textContent.trim()));"
SHELL_LOAD_NEW = """if (C.tiles) {
    // région en tuiles (X.tiles.json, voir docs/fr/MANUEL.md chapitre 8) : pas de X.glb ; ?radius=NNN remplace tileRadius (essais).
    // Arrivée demandée (lien #spawn= ou #pos=) : cadrage et chargement d'abord sur ce point. Sans lien, arrivée « default » si la région en a une
    // (sauf --target explicite) ; sinon la cible de la configuration. La page continue après 15 s même si la tuile n'est pas prête.
    const rayon = Number(new URLSearchParams(location.search).get('radius') || new URLSearchParams(location.search).get('rayon'));   // v43 : ?radius= ; l'ancien ?radius= reste lu
    const A = startPoint(), D = A ? null : defaultArrival(), at = A || (D && !keepTarget ? D : null);
    await viewer.loadTiles(C.tiles, { anchor: at ? at.pos : undefined, target: at ? at.pos : undefined, radius: rayon > 0 ? rayon : undefined });
  } else {
    const rGlb = await viewer.freshFetch(BOOT.glb);   // empreinte (HEAD), puis cache seulement si le .glb n'a pas change : un .glb remplace, plus vieux ou plus recent, s'affiche sans vider le cache
    if (!rGlb.ok) throw new Error(BOOT.glb + ' : HTTP ' + rGlb.status);
    await viewer.loadBuffer(await rGlb.arrayBuffer());
  }"""
SHELL_TITLE_OLD = "<title>__TITLE__</title>"
LIB_REL = "lib/three-" + THREE_VERSION
DRACO_PATH_OLD = "draco.setDecoderPath('');"
# v45 : la table d'import de la coquille est construite par un script classique (avant tout module) a partir d'UNE ligne, const LIB, modifiable a la main
SHELL_IMPORTMAP_OLD = '<script type="importmap">\n__IMPORTMAP__\n</script>'
SHELL_IMPORTMAP_NEW = """<script>
// LIB : dossier de lib (seule ligne a modifier) / folder of lib (the only line to edit)
const LIB = '__LIB__';
(function () {
  const F = __FILES__;
  const im = {};
  for (const k in F) im[k] = LIB + '/three-__THREE__/' + F[k];
  const s = document.createElement('script'); s.type = 'importmap'; s.textContent = JSON.stringify({ imports: im });
  document.head.appendChild(s);
})();
</script>"""
LIB_LINE_RE = re.compile(r"^const LIB = '([^'\r\n]*)';\r?$", re.M)
SHELL_SKY = "87ceeb"   # fond provisoire, remplacé par skyColor dès que la config est lue
# la coquille connaît tous les modules (Draco et Meshopt compris) : elle ne dépend d'aucun .glb
SHELL_MODULES = {**CORE_FILES, **DRACO_FILES, **MESHOPT_FILES}


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(_tr("py.glb2html.gabarit_modulaire_cible_introuvable_ou_multi", old[:50]))
    return text.replace(old, new)


def lib_name(rel):
    return rel.rsplit("/", 1)[-1]


def write_atomic(path: pathlib.Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


def ecrire_avec_bak(path: pathlib.Path, data: bytes):
    """1.13.13 : ecrit un fichier de zones ; s'il existe deja et que le contenu change, l'ancien reste dans FICHIER.bak (la derniere version seulement)."""
    if path.is_file():
        try:
            old = path.read_bytes()
        except OSError:
            old = None
        if old is not None and old != data:
            bak = path.with_name(path.name + ".bak")
            write_atomic(bak, old)
            print(_tr("py.glb2html.zones_ancien_garde_0", bak))
    write_atomic(path, data)


def zones_same_file(zones_opt, dest: pathlib.Path):
    """1.13.13 : vrai si --zones designe le fichier de zones de destination lui-meme (alors il est lu pour verification, jamais reecrit : une reecriture en profil public en retirerait les zones privees)."""
    if not zones_opt or not dest.is_file():
        return False
    zf = find_beside(zones_opt)
    return zf is not None and zf.resolve() == dest.resolve()


def write_modular_lib(out_dir: pathlib.Path, vendor_dir, lib_url=None):
    """Écrit lib/three-X/ à côté des pages (partagé par toutes les pages du dossier) : modules à plat, imports réécrits,
    Draco et Meshopt toujours présents (la coquille ne sait pas ce que contient le .glb). v37 : lib_url déplace le dossier (rien n'est écrit pour une adresse complète)."""
    lib = lib_dir_of(out_dir, lib_url)
    if lib is None:
        return
    for rel in SHELL_MODULES.values():
        write_atomic(lib / lib_name(rel), fix_imports(vendor_bytes(rel, vendor_dir)).encode("utf-8"))
    for rel in DRACO_LIBS.values():
        write_atomic(lib / "draco" / lib_name(rel), vendor_bytes(rel, vendor_dir))


def shell_lib_files():
    """Contenu attendu de lib/three-X/ pour le viewer : ({spécificateur: nom de fichier}, [fichiers de draco/])."""
    return {spec: lib_name(rel) for spec, rel in SHELL_MODULES.items()}, [lib_name(rel) for rel in DRACO_LIBS.values()]


def modular_names(out_path: pathlib.Path):
    """Fichiers frères de la page modulaire : (glb, config, zones)."""
    return out_path.with_suffix(".glb"), out_path.with_suffix(".config.json"), out_path.with_suffix(".zones.json")


DEFAULT_SHELL = "index.html"


def valid_region_name(name) -> bool:
    """Même règle que la coquille (?region=NOM), à garder identique au JS (okRegion dans SHELL_BOOT_NEW). Un nom simple : un seul nom de fichier, sans / \\ : ? # ni ..,
    sans point au début. v37, chemin descendant dossier/nom ou a/b/nom : chaque segment fait de lettres, chiffres, point (pas au début), tiret, souligné, espace et
    parenthèses ; jamais « .. », « : », « \\ », « ? », « # », ni chemin commençant par « / »."""
    name = re.sub(r"\.html?$", "", str(name or ""), flags=re.I)
    if "/" not in name:
        return bool(name) and not re.search(r"[/\\:?#\x00-\x1f]", name) and ".." not in name and not name.startswith(".")
    return len(name) <= 200 and all(re.fullmatch(r"[\w()\- ][\w()\- .]*", seg) is not None and seg.strip() != "" and ".." not in seg for seg in name.split("/"))


def shell_page_address(shell_name: str, region: str) -> str:
    """Adresse d'une région servie par une coquille commune : COQUILLE.html?region=NOM (le #spawn= s'ajoute après)."""
    return f"{shell_name}?region={urllib.parse.quote(region, safe='/')}"


class ShellRef(str):
    """Nom de la coquille commune (le texte), avec son dossier si --shared-shell a reçu un chemin (v37 : région dans un sous-dossier de la coquille)."""
    dir = None


def shell_file(shell, out_path: pathlib.Path) -> pathlib.Path:
    """Fichier de la coquille : dans le dossier donné par l'option, sinon à côté de la région."""
    return (shell.dir if getattr(shell, "dir", None) else out_path.parent) / str(shell)


def shell_dir_of(shell, out_path: pathlib.Path) -> pathlib.Path:
    return shell.dir if (shell is not None and getattr(shell, "dir", None)) else out_path.parent


def region_of(shell, out_path: pathlib.Path):
    """Nom de la région vu de la coquille : chemin de la page sans extension, relatif au dossier de la coquille (a/b/X) ; None si la page est ailleurs."""
    base = shell_dir_of(shell, out_path)
    try:
        return out_path.resolve().with_suffix("").relative_to(base.resolve()).as_posix()
    except ValueError:
        return None


def clean_lib_url(v):
    """--lib-url : chemin relatif (../lib) ou adresse http(s) complète ; rend (texte normalisé, est_distant) ou lève ValueError."""
    v = str(v or "").strip()
    if not v:
        return "", False
    if re.search(r"[\\?#\x00-\x1f\"'<>`]", v):
        raise ValueError(v)
    if re.match(r"https?://", v, re.I):
        return v.rstrip("/"), True
    if re.match(r"[a-zA-Z][a-zA-Z0-9+.\-]*:", v) or v.startswith(("/", "//")):
        raise ValueError(v)
    v = v.rstrip("/")
    return v, False


def lib_prefix(lib_url) -> str:
    """Début des adresses de la table d'import : ./lib par défaut (octet pour octet comme avant), ../lib, ./sous/lib, ou l'adresse complète."""
    v, remote = clean_lib_url(lib_url)
    v = urllib.parse.quote(v, safe="/:%@+=,()-._~")
    if not v:
        return "./lib"
    if remote or v.startswith("./") or v.startswith("../") or v in (".", ".."):
        return v
    return "./" + v


def lib_dir_of(shell_dir: pathlib.Path, lib_url):
    """Dossier lib/three-X/ à écrire (None si lib_url est une adresse complète : rien n'est copié)."""
    v, remote = clean_lib_url(lib_url)
    if remote:
        return None
    return shell_dir / (v or "lib") / ("three-" + THREE_VERSION)


def lib_from_shell(shell_path: pathlib.Path):
    """v45 : valeur de la ligne `const LIB = '...';` d'une coquille existante (texte tel qu'ecrit), ou None si le fichier est absent, sans cette ligne
    (coquille d'avant la v45) ou si la valeur est refusee par clean_lib_url."""
    try:
        m = LIB_LINE_RE.search(pathlib.Path(shell_path).read_bytes().decode("utf-8"))
    except (OSError, UnicodeDecodeError):
        return None
    if not m:
        return None
    try:
        clean_lib_url(m.group(1))
    except ValueError:
        return None
    return m.group(1)


def effective_lib_url(shell_path: pathlib.Path, lib_url, explicit):
    """v45 : dossier lib a utiliser. Ordre : --lib-url donne (explicit) ; la ligne const LIB d'une coquille existante si elle n'est pas le defaut ./lib ;
    lib_url (la config pour --update) ; sinon vide (= ./lib). Ainsi une coquille modifiee a la main garde son dossier."""
    if explicit:
        return lib_url
    cur = lib_from_shell(shell_path)
    if cur is not None and lib_prefix(cur) != "./lib":
        return cur
    return lib_url


def same_shell(existing: bytes, new: bytes) -> bool:
    """Meme coquille, a la fin de ligne pres (un editeur Windows peut enregistrer en CRLF)."""
    return existing.replace(b"\r\n", b"\n") == new


def lib_missing(out_dir: pathlib.Path, lib_url=None):
    """Fichiers de lib/three-X/ absents (la coquille commune et les pages déjà publiées les partagent)."""
    mods, draco = shell_lib_files()
    lib = lib_dir_of(out_dir, lib_url)
    if lib is None:
        return []
    return [str(lib / n) for n in list(mods.values()) + ["draco/" + n for n in draco] if not (lib / n).is_file()]


def build_shell(lib_url=None) -> str:
    """La coquille universelle du mode modulaire : même texte, octet pour octet, pour toutes les régions (le viewer en met
    une copie dans son .zip). Elle charge <nom de la page>.config.json / .glb / .zones.json du même dossier et lib/three-X/.
    Aucun nom, aucun titre, aucune couleur propre à une région n'y est écrit."""
    files = {spec: lib_name(rel) for spec, rel in SHELL_MODULES.items()}
    decoders = [replace_once(DRACO_JS.replace("__DRACO_LIBS__", "{}"), DRACO_PATH_OLD, "draco.setDecoderPath(LIB + '/three-" + THREE_VERSION + "/draco/');"), MESHOPT_JS]
    tpl = HTML_TEMPLATE
    tpl = replace_once(tpl, SHELL_IMPORTMAP_OLD, SHELL_IMPORTMAP_NEW.replace("__LIB__", lib_prefix(lib_url)).replace("__FILES__", json.dumps(files, indent=1)).replace("__THREE__", THREE_VERSION))
    tpl = replace_once(tpl, SHELL_TITLE_OLD, "<title>Chargement…</title>")
    tpl = replace_once(tpl, SHELL_MSG_OLD, SHELL_MSG_NEW)
    tpl = replace_once(tpl, SHELL_CFG_TAG, "")
    tpl = replace_once(tpl, SHELL_OAR_TAG, "")
    tpl = replace_once(tpl, SHELL_AVF_TAG, "")
    tpl = replace_once(tpl, SHELL_GLB_TAG, "")
    tpl = replace_once(tpl, SHELL_BOOT_OLD, SHELL_BOOT_NEW)
    tpl = replace_once(tpl, SHELL_LOAD_OLD, SHELL_LOAD_NEW)
    out = tpl.replace("__SKY_HEX__", SHELL_SKY).replace("__DECODERS__", "\n".join(decoders)).replace("__CORE_VERSION__", SHELL_VERSION)
    left = re.findall(r"__(?:TITLE|SKY_HEX|IMPORTMAP|CONFIG|OAR|AVATARS|DECODERS|GLB_B64|CORE|CORE_VERSION)__", out)
    if left:
        raise RuntimeError(_tr("py.glb2html.coquille_modulaire_marqueur_s_non_remplace", sorted(set(left))))
    return out


def oar_pack(glb_path: pathlib.Path) -> dict:
    """1.15.275 : portes, lumieres et particules de l'OAR (NOM.doors.json, NOM.lights.json, NOM.particles.json et les images de NOM.particles, ecrits par oar2glb.py
    a cote du GLB), pour la page autonome. Fichier absent : rien ; fichier illisible : signale et ignore."""
    pack = {}
    for key, liste in (("doors", "doors"), ("lights", "lights"), ("teleports", "teleports"), ("vehicles", "vehicles"), ("slides", "slides"), ("effects", "effects"), ("particles", "sources")):
        f = glb_path.with_name(glb_path.stem + "." + key + ".json")
        if not f.is_file():
            continue
        try:
            j = json.loads(f.read_text(encoding="utf-8-sig"))
            if not isinstance(j, dict) or not isinstance(j.get(liste), list):
                raise ValueError(liste)
        except (OSError, ValueError) as e:
            print(_tr("py.glb2html.erreur_0_illisible_1", f, e), file=sys.stderr)
            continue
        pack[key] = j
    tex = {}
    for s in pack.get("particles", {}).get("sources", []):
        n = s.get("texture") if isinstance(s, dict) else None
        if not isinstance(n, str) or n in tex or not re.fullmatch(r"[\w-]+\.png", n):      # images ecrites par oar2glb.py : UUID.png, jamais un chemin
            continue
        try:
            tex[n] = bin_data_url(glb_path.with_name(glb_path.stem + ".particles").joinpath(n).read_bytes(), "image/png")
        except OSError:
            pass                      # image absente : la page prend sa texture par defaut
    for x in [x for e in pack.get("slides", {}).get("slides", []) if isinstance(e, dict) for x in e.get("on") or [] if isinstance(x, dict)]:      # 1.16.36 : images de NOM.slides/
        for n in x.get("img") or []:
            if isinstance(n, str) and n not in tex and re.fullmatch(r"[\w-]+\.(?:png|jpg|webp)", n):
                try:
                    tex[n] = bin_data_url(glb_path.with_name(glb_path.stem + ".slides").joinpath(n).read_bytes(), "image/" + {"g": "png", "p": "webp"}[n[-1]] if not n.endswith(".jpg") else "image/jpeg")
                except OSError:
                    pass
    for e in [e for e in pack.get("effects", {}).get("effects", []) if isinstance(e, dict)]:      # 1.16.41 : textures et sons de NOM.effects/
        s, b = e.get("particles"), e.get("sound")
        for n in (s.get("texture") if isinstance(s, dict) else None, b.get("file") if isinstance(b, dict) else None):
            if isinstance(n, str) and n not in tex and re.fullmatch(r"[\w-]+\.(?:png|ogg|wav)", n):
                try:
                    tex[n] = bin_data_url(glb_path.with_name(glb_path.stem + ".effects").joinpath(n).read_bytes(), {"png": "image/png", "ogg": "audio/ogg", "wav": "audio/wav"}[n[-3:]])
                except OSError:
                    pass
    if tex:
        pack["textures"] = tex
    return pack


def oar_json(pack) -> str:
    """texte du script « oar » de la page autonome : aucun « < » ni « __ » (un nom d'objet de l'OAR ne peut ni fermer la balise ni passer pour une marque du gabarit)"""
    return json.dumps(pack or {}, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("__", "\\u005f\\u005f")


def build_html(glb: bytes, name: str, vendor_dir=None, oar=None, avatars=True, **kw) -> str:
    """Page autonome : GLB en base64, three.js et décodeurs en data:, s'ouvre depuis le disque. (La page modulaire est build_shell.)
    Les réglages kw sont ceux de build_cfg + title ; oar : portes, lumières et particules de l'OAR (oar_pack) ; avatars : avatars proposés, danses et orbe dans la page (inutiles sans promenade)."""
    title = kw.pop("title", None)
    cfg = build_cfg(name, **kw)
    hole, wave, sea_y, zoom, sky_color = cfg["hole"], cfg["wave"], cfg["seaY"], cfg["zoom"], cfg["skyColor"]
    used = inspect_glb(glb, name)
    need_draco = "KHR_draco_mesh_compression" in used
    need_meshopt = True   # 1.15.283 : toujours, pour importer un objet exporté compressé (25 Ko)

    modules = dict(CORE_FILES)
    if need_draco:
        modules.update(DRACO_FILES)
    if need_meshopt:
        modules.update(MESHOPT_FILES)
    importmap = {"imports": {spec: js_data_url(vendor_bytes(rel, vendor_dir)) for spec, rel in modules.items()}}

    decoders = []
    if need_draco:
        libs = {
            "draco_wasm_wrapper.js": bin_data_url(vendor_bytes(DRACO_LIBS["draco_wasm_wrapper.js"], vendor_dir), "text/javascript"),
            "draco_decoder.wasm": bin_data_url(vendor_bytes(DRACO_LIBS["draco_decoder.wasm"], vendor_dir), "application/wasm"),
        }
        decoders.append(DRACO_JS.replace("__DRACO_LIBS__", json.dumps(libs)))
    if need_meshopt:
        decoders.append(MESHOPT_JS)

    title = title or f"{pathlib.Path(name).stem} - trou {hole:g} amp {wave:g} y {sea_y:g} zoom {zoom:.2f}"
    out = (HTML_TEMPLATE
           .replace("__TITLE__", html.escape(title))
           .replace("__SKY_HEX__", f"{int(sky_color):06x}")
           .replace("__IMPORTMAP__", json.dumps(importmap, indent=1))
           .replace("__CONFIG__", json.dumps(cfg).replace("</", "<\\/"))
           .replace("__DECODERS__", "\n".join(decoders))
           .replace("__CORE_VERSION__", VERSION)
           .replace("__OAR__", oar_json(oar))
           .replace("__AVATARS__", AVATARS_DATA if avatars and cfg.get("walk") else "{}"))
    # GLB injecté en dernier : rien n'est rescanné dans les Mo de base64
    return out.replace("__GLB_B64__", base64.b64encode(glb).decode("ascii"))


def live_zones_name(out_path, zones_live):
    return out_path.stem + ".zones.json" if zones_live == "auto" else str(zones_live or "")


def write_live_zones(out_path, kw):
    """Écrit à côté de la page le fichier de zones rechargeable (filtré selon le profil : le profil public n'y met jamais de zone privée)."""
    name = live_zones_name(out_path, kw.get("zones_live"))
    if not name:
        return
    zones = kw.get("zones")
    zones = clean_zones(json.loads(ZONES_JSON) if zones is None else zones, kw.get("profile", PROFILE))
    target = out_path.with_name(name)
    target.parent.mkdir(parents=True, exist_ok=True)
    ecrire_avec_bak(target, json.dumps([zone_out(z) for z in zones], ensure_ascii=False, indent=1).encode("utf-8"))   # 1.12.35 : ecrit au format unifie ; 1.13.13 : ancien fichier garde en .bak
    print(_tr("py.glb2html.zones_0_zone_s_profil_1", len(zones), kw.get('profile', PROFILE), target))


def zones_given(kw):
    """Vrai si une source de zones a été donnée (--zones, --settings ou ZONES_JSON du script exporté par le viewer)."""
    return kw.get("zones") is not None or bool(json.loads(ZONES_JSON))


def write_modular_zones(zones_path: pathlib.Path, kw):
    """Écrit <page>.zones.json (zones nettoyées, filtrées selon le profil), relu par la page à chaque ouverture."""
    profile = kw.get("profile", PROFILE)
    zones = clean_zones(json.loads(ZONES_JSON) if kw.get("zones") is None else kw["zones"], profile)
    ecrire_avec_bak(zones_path, json.dumps([zone_out(z) for z in zones], ensure_ascii=False, indent=1).encode("utf-8"))   # 1.12.35 : ecrit au format unifie ; 1.13.13 : ancien fichier garde en .bak
    print(_tr("py.glb2html.zones_0_zone_s_profil_1", len(zones), profile, zones_path))


def write_default_json(shell_dir: pathlib.Path, region: str, force=False):
    """v37 : default.json {"region": NOM} à côté de la coquille = région ouverte quand l'adresse n'a pas de ?region=. Écrit la première fois, ou avec --default."""
    path = shell_dir / "default.json"
    if path.is_file() and not force:
        return
    write_atomic(path, (json.dumps({"region": region}, ensure_ascii=False) + "\n").encode("utf-8"))
    print(_tr("py.glb2html.default_json_ecrit", path, region))


def write_shell_page(out_path: pathlib.Path, shell, page: str):
    """Écrit la coquille : X.html (modulaire simple) ou COQUILLE.html à côté de la région, jamais écrasée si elle existe et diffère."""
    if shell:
        shell_path = shell_file(shell, out_path)
        if not shell_path.is_file():
            write_atomic(shell_path, page.encode("utf-8"))
            print(_tr("py.glb2html.coquille_0_ecrite", shell_path))
        elif same_shell(shell_path.read_bytes(), page.encode("utf-8")):
            print(_tr("py.glb2html.coquille_0_deja_presente_et_identique", shell_path))
        else:
            print(_tr("py.glb2html.avertissement_0_existe_et_differe_de", shell_path), file=sys.stderr)
    else:
        write_atomic(out_path, page.encode("utf-8"))


def generate(glb_path: pathlib.Path, out_path: pathlib.Path, vendor_dir, modular=False, shell=None, avatars=True, **kw):
    """shell : nom de la coquille commune (COQUILLE.html). Alors out_path désigne la région (NOM = son nom sans extension) :
    seuls NOM.glb, NOM.config.json et NOM.zones.json sont écrits, plus la coquille et lib/ s'ils sont absents."""
    data = glb_path.read_bytes()
    make_default = kw.pop("make_default", False)
    rname = out_path.stem
    if shell:
        modular = True
        rname = region_of(shell, out_path)
        if rname is None or not valid_region_name(rname):
            print(_tr("py.glb2html.erreur_nom_de_region_0_refuse", rname or out_path.stem), file=sys.stderr)
            return False
    if modular:
        if kw.get("zones_live"):
            print(_tr("py.glb2html.avertissement_zones_live_est_ignore_en"), file=sys.stderr)
        kw = dict(kw, zones_live="")
        kw = dict(kw, lib_url=effective_lib_url(shell_file(shell, out_path) if shell else out_path, kw.get("lib_url") or "", bool(kw.get("lib_url"))))
    elif kw.get("zones_live"):
        kw = dict(kw, zones_live=live_zones_name(out_path, kw["zones_live"]))
    try:
        inspect_glb(data, glb_path.name)   # valide le GLB (ValueError sinon)
        pack = {} if modular else oar_pack(glb_path)      # 1.15.275
        page = build_shell(kw.get("lib_url")) if modular else build_html(data, glb_path.name, vendor_dir, oar=pack, avatars=avatars, **kw)
    except ValueError as e:
        print(_tr("py.glb2html.erreur_0", e), file=sys.stderr)
        return False
    out_path.parent.mkdir(parents=True, exist_ok=True)
    zones_keep = kw.pop("zones_keep", False)   # 1.13.13 : --zones designe deja X.zones.json de destination : lu pour verification, jamais reecrit
    if modular:
        glb_out, cfg_out, zones_out = modular_names(out_path)
        if not shell or lib_missing(shell_dir_of(shell, out_path), kw.get("lib_url")):
            write_modular_lib(shell_dir_of(shell, out_path), vendor_dir, kw.get("lib_url"))
        write_atomic(glb_out, data)
        write_config(cfg_out, glb_path.name, kw)
        # sans source de zones, un X.zones.json existant (peut-être modifié à la main) n'est pas écrasé
        if (zones_given(kw) and not zones_keep) or not zones_out.is_file():
            write_modular_zones(zones_out, kw)
    write_shell_page(out_path, shell, page)
    if shell:
        write_default_json(shell_dir_of(shell, out_path), rname, make_default)
    if not modular:
        write_live_zones(out_path, dict(kw, zones_live=kw.get("zones_live") or ""))
    if shell:
        print(_tr("py.glb2html.ok_0_1_2_3_coquille", glb_path.name, glb_out.name, cfg_out.name, zones_out.name, shell, shell_page_address(shell, rname), VERSION))
    elif modular:
        print(_tr("py.glb2html.ok_0_1_modulaire_coquille_2", glb_path.name, out_path, len(page) / 1024, glb_out.name, len(data) / 2**20, cfg_out.name, zones_out.name, lib_prefix(kw.get("lib_url")).lstrip("./") + "/three-" + THREE_VERSION, VERSION))
    else:
        if pack:
            print(_tr("py.glb2html.oar_embarque", len(pack.get("doors", {}).get("doors", [])), len(pack.get("lights", {}).get("lights", [])), len(pack.get("particles", {}).get("sources", [])), len(oar_json(pack)) / 1024))
        print(_tr("py.glb2html.ok_0_1_2_2f_mo", glb_path.name, out_path, len(data) / 2**20, len(page) / 2**20, VERSION))
    return True


def safe_rel_path(p) -> bool:
    """Même règle que la coquille (safeRel) pour un chemin de tuile : relatif, sans .., sans : ? # \\, sans segment vide."""
    p = str(p or "")
    return bool(p) and len(p) < 400 and not re.match(r"[/\\]", p) and not re.search(r"[\\:?#\x00-\x1f]", p) and not any(x in ("", "..") for x in p.split("/"))


def glb_json_header(path):
    """JSON d'un .glb (premier bloc seulement : le fichier n'est pas lu en entier), ou None"""
    try:
        with open(path, "rb") as f:
            tete = f.read(20)
            if len(tete) < 20 or tete[:4] != b"glTF":
                return None
            ln = struct.unpack("<I", tete[12:16])[0]
            return json.loads(f.read(ln).decode("utf-8"))
    except (OSError, ValueError):
        return None


def water_from_glb(path):
    """1.10.26 : niveau d'eau (m, repère de la région) inscrit par oar2glb.py dans asset.extras du GLB, ou None"""
    g = glb_json_header(path)
    extras = ((g or {}).get("asset") or {}).get("extras") if isinstance(g, dict) else None
    v = extras.get("waterHeight") if isinstance(extras, dict) else None
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None


def water_from_oar(path):
    """--water-from : WaterHeight lu dans les fichiers settings/*.xml d'un OAR (archive tar compressée) ; arrête avec un message clair sinon"""
    try:
        with tarfile.open(path, "r:*") as t:
            for m in t:
                if m.isfile() and m.name.startswith("settings/") and m.name.endswith(".xml"):
                    mw = re.search(r"<WaterHeight>\s*([-+0-9.eE]+)\s*</WaterHeight>", t.extractfile(m).read().decode("utf-8", "replace"))
                    if mw:
                        try:
                            v = float(mw.group(1))
                        except ValueError:
                            continue
                        if math.isfinite(v):
                            print(_tr("py.glb2html.eau_lue_dans_0", v, m.name))
                            return v
    except (OSError, tarfile.TarError) as e:
        sys.exit(_tr("py.glb2html.erreur_water_from_illisible", path, e))
    sys.exit(_tr("py.glb2html.erreur_water_from_aucun_waterheight", path))


def read_tiles_index(path: pathlib.Path):
    """Lit X.tiles.json (écrit par glb2tiles.py) ; arrête avec un message clair si le fichier n'est pas utilisable."""
    try:
        doc = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        sys.exit(_tr("py.glb2html.erreur_0_illisible_1", path, e))
    tiles = doc.get("tiles") if isinstance(doc, dict) else None
    if not isinstance(tiles, list) or not tiles:
        sys.exit(_tr("py.glb2html.erreur_0_liste_tiles_absente_ou", path))
    for t in tiles:
        ok = isinstance(t, dict) and safe_rel_path(t.get("file")) and str(t["file"]).lower().endswith(".glb")
        for k in ("min", "max"):
            ok = ok and isinstance(t.get(k), list) and len(t[k]) == 3 and all(isinstance(v, (int, float)) and math.isfinite(v) for v in t[k])
        if not ok:
            sys.exit(_tr("py.glb2html.erreur_0_entree_de_tuile_invalide", path, str(t)[:120]))
    ov = doc.get("overview")
    if ov is not None and not (isinstance(ov, dict) and safe_rel_path(ov.get("file")) and str(ov["file"]).lower().endswith(".glb")):
        sys.exit(_tr("py.glb2html.erreur_0_overview_invalide_1_file", path, str(ov)[:120]))
    return doc


def tiles_default_target(doc, rotate=0):
    """Cible de caméra par défaut en mode tuiles : centre de l'étendue en X,Z (repère déjà tourné), hauteur 20 m bornée à l'étendue."""
    lo = [min(t["min"][k] for t in doc["tiles"]) for k in range(3)]
    hi = [max(t["max"][k] for t in doc["tiles"]) for k in range(3)]
    cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    a = math.radians(clean_rotate(rotate))
    return (round(cx * math.cos(a) + cz * math.sin(a), 2), round(min(max(20.0, lo[1]), hi[1]), 2), round(-cx * math.sin(a) + cz * math.cos(a), 2))


def place_tiles(tiles_path: pathlib.Path, doc, page_dir: pathlib.Path):
    """Met X.tiles.json, ses tuiles et sa vue d'ensemble à côté de la page. Rien n'est copié si elles y sont déjà (une région fait plus d'un Go) ;
    sinon copie, fichier par fichier, ce qui manque ou a une autre taille. Rend le chemin relatif de X.tiles.json depuis la page."""
    src, dst = tiles_path.resolve().parent, page_dir.resolve()
    files = [t["file"] for t in doc["tiles"]]
    ov = doc.get("overview")
    ov_file = ov["file"] if isinstance(ov, dict) else None
    absent = [f for f in files if not (src / f).is_file()]
    if absent:
        print(_tr("py.glb2html.avertissement_0_tuile_s_listee_s", len(absent), tiles_path.name, absent[0]), file=sys.stderr)
    if ov_file and not (src / ov_file).is_file():
        print(_tr("py.glb2html.avertissement_vue_d_ensemble_0_introuvable", ov_file, tiles_path.name), file=sys.stderr)
    ov_txt = _tr("py.glb2html.vue_d_ensemble_0_placee_avec", ov_file) if ov_file else ""
    if src == dst:
        print(_tr("py.glb2html.tuiles_0_tuile_s_et_1", len(files), tiles_path.name, ov_txt))
        return tiles_path.name
    copied = same = size = 0
    for f in files + ([ov_file] if ov_file else []):
        a, b = src / f, dst / f
        if not a.is_file():
            continue
        if b.is_file() and b.stat().st_size == a.stat().st_size and a.stat().st_mtime <= b.stat().st_mtime + 2:   # 1.15.194 : meme taille ne suffit plus, la source doit aussi ne pas etre plus recente
            same += 1 if f != ov_file else 0
            continue
        b.parent.mkdir(parents=True, exist_ok=True)
        tmp = b.with_name(b.name + ".tmp")
        shutil.copyfile(a, tmp)
        tmp.replace(b)
        if f != ov_file:
            copied += 1
        size += a.stat().st_size
    write_atomic(dst / tiles_path.name, tiles_path.read_bytes())
    utiles, vieux = {(dst / f).resolve() for f in files}, 0      # 1.15.281 : tuiles d'une conversion precedente que l'index ne cite plus (noms ecrits par glb2tiles.py seulement)
    for d in {(dst / f).parent for f in files} - {dst}:
        for f in d.glob("T_*_*_*.glb"):
            if f.resolve() not in utiles:
                try:
                    f.unlink()
                    vieux += 1
                except OSError as e:
                    print(f"{f.name} : {e}", file=sys.stderr)
    if vieux:
        print(_tr("py.glb2html.tuiles_retirees", vieux))
    print(_tr("py.glb2html.tuiles_0_copie_dans_1_tuiles", tiles_path.name, dst, copied, size / 2**20, same, ov_txt))
    return tiles_path.name


def generate_tiles(tiles_path: pathlib.Path, doc, out_path: pathlib.Path, vendor_dir, shell=None, **kw):
    """Région en tuiles : comme generate() en mode modulaire, mais sans .glb : écrit X.config.json (champ « tiles »), X.zones.json,
    la coquille et lib/ ; X.tiles.json et ses tuiles ne sont copiés que s'ils ne sont pas déjà à côté de la page."""
    make_default = kw.pop("make_default", False)
    rname = out_path.stem
    if shell:
        rname = region_of(shell, out_path)
        if rname is None or not valid_region_name(rname):
            print(_tr("py.glb2html.erreur_nom_de_region_0_refuse", rname or out_path.stem), file=sys.stderr)
            return False
    if kw.get("zones_live"):
        print(_tr("py.glb2html.avertissement_zones_live_est_ignore_en"), file=sys.stderr)
    kw = dict(kw, zones_live="")
    page = build_shell(kw.get("lib_url"))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    kw["tiles"] = place_tiles(tiles_path, doc, out_path.parent)
    zones_keep = kw.pop("zones_keep", False)   # --zones désigne déjà X.zones.json de destination : jamais réécrit
    _, cfg_out, zones_out = modular_names(out_path)
    if not shell or lib_missing(shell_dir_of(shell, out_path), kw.get("lib_url")):
        write_modular_lib(shell_dir_of(shell, out_path), vendor_dir, kw.get("lib_url"))
    write_config(cfg_out, out_path.stem, kw)
    if (zones_given(kw) and not zones_keep) or not zones_out.is_file():
        write_modular_zones(zones_out, kw)
    write_shell_page(out_path, shell, page)
    if shell:
        write_default_json(shell_dir_of(shell, out_path), rname, make_default)
    n = len(doc["tiles"])
    if any(z.get("mesh") for z in clean_zones(json.loads(ZONES_JSON) if kw.get("zones") is None else kw["zones"], kw.get("profile", PROFILE))):
        if doc.get("nodeRefs"):
            print(_tr("py.glb2html.tuiles_des_zones_sont_liees_a"))
        else:
            print(_tr("py.glb2html.avertissement_des_zones_sont_liees_a", tiles_path.name), file=sys.stderr)
    adr = shell_page_address(shell, rname) if shell else out_path.name
    print(_tr("py.glb2html.ok_0_tuile_s_1_2", n, cfg_out.name, zones_out.name) + (_tr("py.glb2html.coquille_commune_0_adresse_1", shell, adr) if shell else _tr("py.glb2html.shell_name", out_path.name)) + f" [glb2html {VERSION}]")
    return True


def write_config(cfg_path: pathlib.Path, name: str, kw):
    """Écrit <page>.config.json = le dictionnaire cfg de la page modulaire (carte comprise, zones exclues), JSON sans BOM."""
    cfg = build_cfg(name, **kw, modular=True)
    try:      # 1.17.16 : une region privee le reste quand sa page est refaite
        avant = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        mot, trou = avant.get("password"), clean_sea_hole(avant.get("seaHole"))
        if mot and "password" not in cfg:
            cfg["password"] = mot
        if trou and kw.get("sea_hole") is None:      # 1.17.20 : son trou de mer aussi
            cfg["seaHole"] = trou
        calmes = clean_calm_zones(avant.get("calmZones"))
        if calmes and kw.get("calm_zones") is None:
            cfg["calmZones"] = calmes
    except (OSError, ValueError, AttributeError):
        pass
    ecrire_avec_bak(cfg_path, json.dumps(cfg, ensure_ascii=False, indent=1).encode("utf-8"))   # 1.13.13 : ancien fichier garde en .bak s'il change
    return cfg


# --update : option de la ligne de commande (dest argparse) -> clés de la config qu'elle remplace. Les autres clés de la config existante sont gardées telles quelles.
MAJ_KEYS = {
    "rotate": ("rotate",), "hole": ("hole",), "hole_fade": ("holeFade",), "hole_x": ("holeX",), "hole_z": ("holeZ",), "wave": ("wave",), "sea_y": ("seaY",), "sea_m": ("seaM",), "sea_hole": ("seaHole",), "calm_zone": ("calmZones",), "water_from": ("seaM",),
    "zoom": ("zoom",), "cam_dir": ("camDir",), "target": ("target", "targetExplicit"), "foliage_cutout": ("foliageCutout",), "sea_color": ("seaColor",),
    "sky_color": ("skyColor",), "sea_segments": ("seaSegments",), "walk": ("walk",), "eye_height": ("eyeHeight",), "walk_speed": ("walkSpeed",),
    "walk_ignore": ("walkIgnore",), "solid_materials": ("solidMaterials",), "names": ("names",), "presence_url": ("presenceUrl",), "chat": ("chat",), "chat_fade": ("chatFade",), "profile": ("profile",),
    "spectate": ("spectate",), "panel": ("panel",), "map_url": ("mapUrl",), "room": ("room",), "title": ("title",), "sea_enabled": ("sea",), "anim_enabled": ("anim",), "retina": ("retina",), "light": ("light",), "merge_static": ("mergeStatic",),
    "zone_marker": ("zoneMarker",), "show_spawns": ("showSpawns",), "zone_cone": ("zoneCone",), "fly": ("fly",), "zone_info_dist": ("zoneInfoDist",), "model_lazy": ("modelLazy",), "ambient": ("ambient",), "oar_light": ("oarLight",), "compass": ("compass",), "night": ("night",), "pulse": ("pulse",), "north": ("northDeg",), "lib_url": ("libUrl",), "tile_radius": ("tileRadius",), "tile_margin": ("tileMargin",),
    "tile_max_mo": ("tileMaxMB",), "tile_max_tri": ("tileMaxTriangles",), "tile_concurrency": ("tileConcurrency",), "tiles": ("tiles",),
    "map": ("map",), "register": ("map",), "credit": ("credit",), "no_export": ("noExport",), "no_edit": ("noEdit",), "no_drive": ("noDrive",),
}


def explicit_dests(ap):
    """Options réellement données sur la ligne de commande (et non remplies par leur valeur par défaut) : on relit la ligne avec des défauts « absents"."""
    saved = [(act, act.default) for act in ap._actions]
    saved_def = dict(ap._defaults)
    try:
        for act in ap._actions:
            act.default = argparse.SUPPRESS
        ap._defaults.clear()
        return set(vars(ap.parse_args()))
    finally:
        for act, d in saved:
            act.default = d
        ap._defaults.update(saved_def)


def merge_maj_cfg(old: dict, new: dict, explicit) -> tuple:
    """Config existante + seulement les clés des options explicites ; la version est toujours celle du script. Rend (config, [(clé, ancienne, nouvelle)])."""
    out = dict(old)
    changes = []
    keys = []
    v = re.match(r"(\d+)\.(\d+)\.(\d+)", str(old.get("version") or ""))
    if old.get("oarLight") == 1 and (not v or tuple(map(int, v.groups())) < (1, 16, 42)):      # 1.16.42 : 1 n'etait que l'ancien defaut, ecrit dans chaque config
        changes.append(("oarLight", old["oarLight"], OAR_LIGHT))
        out["oarLight"] = OAR_LIGHT
    for d in explicit:
        keys += list(MAJ_KEYS.get(d, ()))
    if "presenceUrl" in keys and "spectate" not in keys:
        keys.append("spectate")   # sans --spectate explicite, la vue globale suit l'adresse de présence (comme à la génération)
    for k in keys:
        if k in new and old.get(k) != new[k]:
            changes.append((k, old.get(k), new[k]))
            out[k] = new[k]
    if "seaY" in keys and "seaM" not in keys and "seaM" in out:      # 1.10.26 : --sea-y explicite : la mer revient au repère de la page, seaM disparaît
        changes.append(("seaM", out["seaM"], None))
        out.pop("seaM")
    for k in ("seaHole", "calmZones"):     # 1.17.20 : --sea-hole 0 0 0 : plus de trou ; 1.17.21 : --calm-zone 0 0 0 0 : plus que la premiere zone calme
        if k in keys and k not in new and k in old:
            changes.append((k, old[k], None))
            out.pop(k)
    if "credit" in keys and "credit" not in new and "credit" in old:     # 1.10.13 : --credit explicite : la clé disparaît (le défaut est « avec l'icône »)
        changes.append(("credit", old["credit"], True))
        out.pop("credit", None)
    if "noExport" in keys and "noExport" not in new and "noExport" in old:     # 1.15.200 : --allow-export explicite : la clé disparaît (le défaut de glb2html est « Exporter offert »)
        changes.append(("noExport", old["noExport"], None))
        out.pop("noExport", None)
    if "noEdit" in keys and "noEdit" not in new and "noEdit" in old:     # 1.15.246 : --allow-edit-objects explicite : la clé disparaît
        changes.append(("noEdit", old["noEdit"], None))
        out.pop("noEdit", None)
    if "noDrive" in keys and "noDrive" not in new and "noDrive" in old:     # 1.15.246 : --allow-drive-objects explicite : la clé disparaît
        changes.append(("noDrive", old["noDrive"], None))
        out.pop("noDrive", None)
    if old.get("version") != VERSION:
        changes.append(("version", old.get("version"), VERSION))
    out["version"] = VERSION
    out.pop("zones", None)
    out["zones"] = []
    return out, changes


def renew_shell(shell_path: pathlib.Path, page: str):
    """--update : écrit la coquille de cette version si elle est absente ou différente (l'ancienne est gardée sous un nom daté). Rend un texte pour le compte rendu."""
    new = page.encode("utf-8")
    if not shell_path.is_file():
        write_atomic(shell_path, new)
        return _tr("py.glb2html.coquille_0_absente_ecrite", shell_path.name)
    if same_shell(shell_path.read_bytes(), new):
        return _tr("py.glb2html.coquille_0_deja_a_jour_identique", shell_path.name, VERSION)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    bak = shell_path.with_name(f"{shell_path.stem}.avant-{stamp}{shell_path.suffix}")
    shutil.copyfile(shell_path, bak)
    write_atomic(shell_path, new)
    return (_tr("py.glb2html.coquille_0_plus_ancienne_que_1", shell_path.name, VERSION, bak.name))


def run_maj(a, kw, explicit, S_reg):
    """glb2html.py --update : met à jour une région déjà générée en mode modulaire. N'applique que les options données, garde le reste de X.config.json
    et X.zones.json (réécrit seulement avec --zones), écrit la version courante et renouvelle la coquille si elle est plus ancienne."""
    if not a.output:
        sys.exit(_tr("py.glb2html.erreur_maj_demande_o_region_html"))
    out = pathlib.Path(a.output)
    if out.is_dir() or str(a.output).endswith(("/", "\\")):
        sys.exit(_tr("py.glb2html.erreur_avec_maj_o_designe_la"))
    if not out.suffix:
        out = out.with_suffix(".html")
    glb_out, cfg_out, zones_out = modular_names(out)
    if not cfg_out.is_file():
        cmd = "glb2html.py " + ("--tiles X.tiles.json" if a.tiles else "X.glb") + f" -o {out.name}" + (f" --shared-shell {a.shared_shell}" if a.shared_shell else "") + " [options]"
        sys.exit(_tr("py.glb2html.erreur_maj_0_introuvable_la_region", cfg_out, cmd))
    try:
        old = json.loads(cfg_out.read_text(encoding="utf-8-sig"))
        if not isinstance(old, dict):
            raise ValueError(_tr("py.glb2html.ce_n_est_pas_un_objet"))
    except (OSError, ValueError) as e:
        sys.exit(_tr("py.glb2html.erreur_0_illisible_1", cfg_out, e))
    shell_path = shell_file(a.shared_shell, out) if a.shared_shell else out
    rname = out.stem
    if not a.shared_shell and not out.is_file():
        sys.exit(_tr("py.glb2html.erreur_maj_0_introuvable_si_la", out, DEFAULT_SHELL))
    if a.shared_shell:
        rname = region_of(a.shared_shell, out)
        if rname is None or not valid_region_name(rname):
            sys.exit(_tr("py.glb2html.erreur_nom_de_region_0_refuse_2", rname or out.stem))
    kw.pop("make_default", None)
    if a.input and a.tiles:
        sys.exit(_tr("py.glb2html.erreur_tiles_remplace_le_glb_ne"))
    explicit = set(explicit) - {"input", "output", "maj", "vendor", "shared_shell", "modular", "config_only", "zones_only", "zones_live", "zones", "map_page", "thumb", "default",
                                  "region_name", "region_url", "region_xy", "region_spawn"}
    kw.update(tile_radius=clamp(a.tile_radius, 10, 5000), tile_margin=clamp(a.tile_margin, 0, 5000), tile_max_mo=clamp(a.tile_max_mo, 1, 100000),
              tile_max_tri=int(clamp(a.tile_max_tri, 1000, 10**9)), tile_concurrency=int(clamp(a.tile_concurrency, 1, 16)))
    if "room" not in explicit:
        kw["room"] = str(old.get("room") or "")
    if "lib_url" not in explicit:
        kw["lib_url"] = str(old.get("libUrl") or "")   # v37 : le choix du dossier lib est retenu dans la config
    cfg_lib = kw["lib_url"]
    kw["lib_url"] = effective_lib_url(shell_path, cfg_lib, "lib_url" in explicit)   # v45 : la ligne const LIB de la coquille existante (modifiee a la main) l'emporte sur la config
    if kw["lib_url"] != cfg_lib:
        explicit.add("lib_url")
        print(_tr("py.glb2html.maj_lib_repris", kw["lib_url"]))
    tdoc = None
    if a.tiles:
        tp = find_beside(a.tiles)
        if tp is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable_cherche_dans_1", a.tiles, pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent))
        tdoc = read_tiles_index(tp)
        kw["tiles"] = place_tiles(tp, tdoc, out.parent)
        explicit.add("tiles")
    if a.register:
        a2 = argparse.Namespace(**vars(a))
        a2.presence_url = a.presence_url or old.get("presenceUrl") or ""
        if a2.thumb and not re.match(r"^https?://", str(a2.thumb), re.I) and page_path(a2.thumb, out.parent).is_file():
            a2.thumb = str(page_path(a2.thumb, out.parent))
        entry = region_entry(a2, S_reg, kw["room"] or out.stem, out.stem, page_name_of(a, out))
        reg = page_path(a.register, out.parent)
        kw["map_entries"] = register_region(reg, entry)
        print(_tr("py.glb2html.carte_0_ajoutee_ou_mise_a", entry['name'], reg, len(map_regions(kw['map_entries']))))
        explicit.add("register")
    elif a.map:
        explicit.add("map")
    elif a.region_name or a.region_url or a.region_xy or a.region_spawn or a.thumb:
        print(_tr("py.glb2html.avertissement_region_name_region_url_region"), file=sys.stderr)
    if not a.register and not a.map and "map" not in explicit:
        kw["map_entries"] = old.get("map") if isinstance(old.get("map"), list) else []
    new = build_cfg(out.stem, **kw, modular=True)
    cfg, changes = merge_maj_cfg(old, new, explicit)
    if a.input:
        inp = pathlib.Path(a.input)
        if not inp.is_file():
            sys.exit(_tr("py.glb2html.0_introuvable", inp))
        try:
            inspect_glb(inp.read_bytes(), inp.name)
        except ValueError as e:
            sys.exit(_tr("py.glb2html.erreur_0", e))
        write_atomic(glb_out, inp.read_bytes())
        print(_tr("py.glb2html.maj_0_remplace_par_1", glb_out.name, inp.name))
    elif not a.tiles and not old.get("tiles") and not glb_out.is_file():
        print(_tr("py.glb2html.avertissement_0_introuvable_a_cote_de", glb_out.name), file=sys.stderr)
    ecrire_avec_bak(cfg_out, json.dumps(cfg, ensure_ascii=False, indent=1).encode("utf-8"))
    print(_tr("py.glb2html.maj_0_mis_a_jour_glb2html", cfg_out.name, VERSION) + (_tr("py.glb2html.0_cle_s_changee_s", len(changes)) if changes else _tr("py.glb2html.aucune_cle_changee")) + _tr("py.glb2html.0_gardee_s_telle_s_quelle", len(old) - len([c for c in changes if c[0] in old])))
    for k, o, n in changes:
        print(f"  {k} : {json.dumps(o, ensure_ascii=False)[:80]} -> {json.dumps(n, ensure_ascii=False)[:80]}")
    if "profile" in explicit:
        print(_tr("py.glb2html.maj_le_profil_ne_filtre_les"))
    if a.zones:
        zf = find_beside(a.zones)
        if zf is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable", a.zones))
        try:
            kw["zones"] = json.loads(zf.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            sys.exit(_tr("py.glb2html.erreur_0_illisible_1", zf, e))
        report_zones(kw["zones"])
        if zones_out.is_file() and zf.resolve() == zones_out.resolve():
            print(_tr("py.glb2html.zones_zones_deja_en_place_0", zones_out))
        else:
            write_modular_zones(zones_out, kw)
    else:
        print(_tr("py.glb2html.maj_0_conserve_tel_quel", zones_out.name) + ("" if zones_out.is_file() else _tr("py.glb2html.absent_paren")))
    lib_url = kw.get("lib_url") or ""
    libtxt = lib_prefix(lib_url).lstrip("./") + "/three-" + THREE_VERSION
    print("[update] " + renew_shell(shell_path, build_shell(lib_url)))
    sdir = shell_dir_of(a.shared_shell, out) if a.shared_shell else out.parent
    if lib_missing(sdir, lib_url):
        write_modular_lib(sdir, a.vendor, lib_url)
        print(_tr("py.glb2html.maj_0_absent_ou_incomplet_ecrit", libtxt))
    else:
        print(_tr("py.glb2html.maj_0_present_conserve", libtxt))
    if a.shared_shell and a.default:   # --update n'écrase jamais default.json sans --default
        write_default_json(sdir, rname, True)
    if a.map_page:
        entries = cfg.get("map") or []
        if clean_map(entries):
            mp = pathlib.Path(a.map_page)
            write_map_page(mp if mp.is_absolute() else out.parent / mp, entries, cfg.get("presenceUrl", ""), cfg.get("mapUrl", ""), a.title or _tr("py.glb2html.carte_des_mondes"), credit=a.credit)
        else:
            print(_tr("py.glb2html.avertissement_map_page_ignore_aucune_region"), file=sys.stderr)
    if a.register or a.map_page or a.thumb or a.map:
        print(_tr("py.glb2html.carte_avec_maj_les_chemins_relatifs", out.parent.resolve()))
    adr = shell_page_address(a.shared_shell, rname) if a.shared_shell else out.name
    print(_tr("py.glb2html.ok_region_mise_a_jour_adresse", adr, VERSION))
    sys.exit(0)


def vec3(s: str):
    v = tuple(float(x) for x in s.split(","))
    if len(v) != 3:
        raise argparse.ArgumentTypeError(_tr("py.glb2html.format_attendu_x_y_z"))
    return v


def hexcolor(s: str) -> int:
    return int(s.lstrip("#"), 16)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def region_entry(a, S_reg, room, stem, page_name):
    """Fiche de région pour --register avec page (options --region-* > fichier de réglages > défauts)."""
    use_reg = bool(S_reg.get("name") and S_reg.get("url"))
    entry = {"id": _slug(room) or "region", "name": a.region_name or (S_reg.get("name") if use_reg else "") or stem,
             "url": a.region_url or (S_reg.get("url") if use_reg else "") or page_name, "room": room,
             "spawn": a.region_spawn or ((S_reg.get("spawn") if use_reg and S_reg.get("spawn") != "default" else None)) or None,
             "thumb": thumb_data_url(a.thumb) if a.thumb else (S_reg.get("thumb") if use_reg and str(S_reg.get("thumb") or "").startswith("data:image/") else ""),
             "presence": fix_presence_url(a.presence_url) if a.presence_url else None}
    if not a.region_xy and use_reg:
        try:
            entry["x"], entry["y"] = int(S_reg.get("x", 0)), int(S_reg.get("y", 0))
        except (TypeError, ValueError):
            pass
    if a.region_xy:
        try:
            x, y = (int(float(v)) for v in a.region_xy.split(","))
            entry["x"], entry["y"] = x, y
        except ValueError:
            sys.exit(_tr("py.glb2html.erreur_region_xy_attend_deux_nombres"))
    return entry


def page_name_of(a, out):
    """Adresse relative de la région pour la carte : la page elle-même, ou COQUILLE.html?region=NOM avec une coquille commune."""
    return shell_page_address(a.shared_shell, region_of(a.shared_shell, out) or out.stem) if a.shared_shell else out.name


def main():
    ap = argparse.ArgumentParser(description=_tr("py.glb2html.desc", VERSION), epilog=_tr("py.glb2html.epilog"), formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version=f"glb2html {VERSION}", help=_tr("py.common.version"))
    ap.add_argument("input", nargs="?", help=_tr("py.glb2html.fichier_glb_ou_dossier_de_glb"))
    ap.add_argument("--zones-live", nargs="?", const="auto", default=(ZONES_LIVE or None), metavar="NAME", help=_tr("py.glb2html.la_page_recharge_ses_zones_a"))
    ap.add_argument("--zones-only", action="store_true", help=_tr("py.glb2html.reecrit_seulement_les_zones_sans_regenerer"))
    ap.add_argument("-o", "--output", help=_tr("py.glb2html.sortie_fichier_html_ou_dossier_cree"))
    ap.add_argument("--rotate", type=int, choices=(0, 90, 180, 270), default=ROTATE, help=_tr("py.glb2html.rotation_de_la_region_autour_de"))
    ap.add_argument("--hole", type=float, default=HOLE_RADIUS, help=_tr("py.glb2html.rayon_du_trou_30_600_zone"))
    ap.add_argument("--hole-fade", type=float, default=HOLE_FADE, help=_tr("py.glb2html.demi_largeur_du_fondu_du_trou"))
    ap.add_argument("--hole-x", type=float, default=HOLE_X, help=_tr("py.glb2html.position_x_du_centre_du_trou"))
    ap.add_argument("--hole-z", type=float, default=HOLE_Z, help=_tr("py.glb2html.position_z_du_centre_du_trou"))
    ap.add_argument("--wave", type=float, default=WAVE_AMP, help=_tr("py.glb2html.amplitude_vagues_0_10"))
    ap.add_argument("--sea-y", type=float, default=SEA_Y, help=_tr("py.glb2html.hauteur_mer_150_60"))
    ap.add_argument("--sea-m", type=float, default=None, metavar="M", help=_tr("py.glb2html.help.sea_m"))
    ap.add_argument("--sea-hole", type=float, nargs=3, action="append", default=None, metavar=("X", "Z", "R"), help=_tr("py.glb2html.help.sea_hole"))
    ap.add_argument("--calm-zone", type=float, nargs=4, action="append", default=None, metavar=("X", "Z", "R", "F"), help=_tr("py.glb2html.help.calm_zone"))
    ap.add_argument("--water-from", metavar="OAR", help=_tr("py.glb2html.help.water_from"))
    ap.add_argument("--zoom", type=float, default=ZOOM_RATIO, help=_tr("py.glb2html.ratio_de_cadrage_1_cadrage_auto"))
    ap.add_argument("--cam-dir", type=vec3, default=CAM_DIR, help=_tr("py.glb2html.direction_camera_x_y_z"))
    ap.add_argument("--target", type=vec3, default=TARGET, help=_tr("py.glb2html.cible_camera_x_y_z"))
    ap.add_argument("--foliage-cutout", type=float, default=FOLIAGE_CUTOUT, help=_tr("py.glb2html.seuil_alpha_feuillage_0_0_5"))
    ap.add_argument("--sea-color", type=hexcolor, default=SEA_COLOR, help=_tr("py.glb2html.couleur_mer_ex_3a9ad9"))
    ap.add_argument("--sky-color", type=hexcolor, default=SKY_COLOR, help=_tr("py.glb2html.couleur_ciel_ex_87ceeb"))
    ap.add_argument("--sea-segments", type=int, default=SEA_SEGMENTS, help=_tr("py.glb2html.finesse_du_maillage_de_la_mer"))
    ap.add_argument("--walk", action=argparse.BooleanOptionalAction, default=WALK_ENABLED, help=_tr("py.glb2html.inclure_le_mode_promenade_touche_f"))
    ap.add_argument("--eye-height", type=float, default=EYE_HEIGHT, help=_tr("py.glb2html.hauteur_des_yeux_en_m_promenade"))
    ap.add_argument("--walk-speed", type=float, default=WALK_SPEED, help=_tr("py.glb2html.vitesse_de_marche_en_m_s"))
    ap.add_argument("--walk-ignore", default=WALK_IGNORE, help=_tr("py.glb2html.noms_a_ignorer_en_collision_separes"))
    ap.add_argument("--solid-materials", default=SOLID_MATERIALS, help=_tr("py.glb2html.materiaux_rendus_opaques"))
    ap.add_argument("--names", action=argparse.BooleanOptionalAction, default=NAMES_ENABLED, help=_tr("py.glb2html.afficher_le_nom_de_l_element"))
    ap.add_argument("--presence-url", default=PRESENCE_URL, help=_tr("py.glb2html.serveur_de_presence_ws_ou_wss"))
    ap.add_argument("--chat", action=argparse.BooleanOptionalAction, default=CHAT_ENABLED, help=_tr("py.glb2html.chat_entre_visiteurs_necessite_presence_url"))
    ap.add_argument("--chat-fade", type=float, default=CHAT_FADE, help=_tr("py.glb2html.secondes_avant_disparition_des_messages_et"))
    ap.add_argument("--zones", type=pathlib.Path, help=_tr("py.glb2html.fichier_json_de_zones_exporte_par"))
    ap.add_argument("--profile", type=lambda v: PROFILE_OLD.get(v, v), choices=("public", "private"), default=PROFILE, help=_tr("py.glb2html.public_retire_les_zones_privees_ex"))
    ap.add_argument("--spectate", action=argparse.BooleanOptionalAction, default=SPECTATE, help=_tr("py.glb2html.voir_les_visiteurs_en_promenade_depuis"))
    ap.add_argument("--panel", action=argparse.BooleanOptionalAction, default=PANEL, help=_tr("py.glb2html.panneau_de_reglages_pour_les_visiteurs"))
    ap.add_argument("--map", type=pathlib.Path, help=_tr("py.glb2html.fichier_regions_json_carte_des_mondes"))
    ap.add_argument("--map-url", default=MAP_URL, help=_tr("py.glb2html.adresse_s_de_regions_json_partage"))
    ap.add_argument("--register", help=_tr("py.glb2html.fichier_regions_json_a_mettre_a"))
    ap.add_argument("--scan-sites", metavar="FOLDER", help=_tr("py.glb2html.scan.help"))
    ap.add_argument("--video-list", metavar="FOLDER", help=_tr("py.glb2html.video.help"))   # 1.12.12 : playlist.json d'un dossier de videos (ecrans video)
    ap.add_argument("--image-list", metavar="FOLDER", help=_tr("py.glb2html.image.help"))   # 1.13.42 : playlist.json d'un dossier d'images (diaporama d'une zone image)
    ap.add_argument("--audio-list", metavar="FOLDER", help=_tr("py.glb2html.audio.help"))   # 1.11.4 : playlist.json d'un dossier de sons (zones audio)
    ap.add_argument("--no-durations", action="store_true", help=_tr("py.glb2html.nodur.help"))   # 1.14.12 : --audio-list n'ecrit pas les durees
    ap.add_argument("--dry-run", action="store_true", help=_tr("py.glb2html.scan.dryhelp"))
    ap.add_argument("--prune-missing", action="store_true", help=_tr("py.glb2html.scan.prunehelp"))
    ap.add_argument("--region-name", help=_tr("py.glb2html.nom_affiche_dans_la_carte_defaut"))
    ap.add_argument("--region-url", help=_tr("py.glb2html.adresse_de_la_page_de_cette"))
    ap.add_argument("--region-xy", metavar="X,Y", help=_tr("py.glb2html.position_sur_la_grille_comme_opensim"))
    ap.add_argument("--region-spawn", help=_tr("py.glb2html.identifiant_du_point_d_arrivee_des"))
    ap.add_argument("--thumb", help=_tr("py.glb2html.vignette_de_la_region_fichier_jpg"))
    ap.add_argument("--map-page", metavar="FILE.html", help=_tr("py.glb2html.genere_aussi_une_page_web_carte"))
    ap.add_argument("--convert-zones", metavar="FILE", help=_tr("py.glb2html.convert_zones"))
    ap.add_argument("--settings", nargs="?", const="auto", default=None, metavar="FILE", help=_tr("py.glb2html.reprend_tous_les_reglages_enregistres_par"))
    ap.add_argument("--modular", action="store_true", help=_tr("py.glb2html.mode_modulaire_ecrit_une_coquille_page"))
    ap.add_argument("--shared-shell", nargs="?", const=DEFAULT_SHELL, default=None, metavar="SHELL.html", help=_tr("py.glb2html.mode_modulaire_a_coquille_commune_une", DEFAULT_SHELL))
    ap.add_argument("--tiles", type=pathlib.Path, metavar="X.tiles.json", help=_tr("py.glb2html.region_decoupee_en_tuiles_par_glb2tiles"))
    ap.add_argument("--tile-radius", type=float, default=TILE_RADIUS, help=_tr("py.glb2html.m_charger_les_tuiles_dont_la"))
    ap.add_argument("--tile-margin", type=float, default=TILE_MARGIN, help=_tr("py.glb2html.m_decharger_les_tuiles_au_dela"))
    ap.add_argument("--tile-max-mb", metavar="TILE_MAX_MB", dest="tile_max_mo", type=float, default=TILE_MAX_MO, help=_tr("py.glb2html.mo_de_tuiles_chargees_en_meme"))
    ap.add_argument("--tile-max-triangles", metavar="TILE_MAX_TRIANGLES", dest="tile_max_tri", type=int, default=TILE_MAX_TRI, help=_tr("py.glb2html.triangles_de_tuiles_chargees_en_meme"))
    ap.add_argument("--tile-concurrency", type=int, default=TILE_CONCURRENCY, help=_tr("py.glb2html.telechargements_simultanes_defaut_default_d"))
    ap.add_argument("--config-only", action="store_true", help=_tr("py.glb2html.reecrit_seulement_page_config_json_d"))
    ap.add_argument("--zone-marker", type=lambda v: ZONE_MARKER_OLD.get(v, v), choices=ZONE_MARKERS, default=ZONE_MARKER, help=_tr("py.glb2html.marqueur_des_portails_et_zones_libres"))
    ap.add_argument("--zone-cone", action=argparse.BooleanOptionalAction, default=ZONE_CONE, help=_tr("py.glb2html.petit_cone_pointe_vers_le_bas"))
    ap.add_argument("--show-spawns", action=argparse.BooleanOptionalAction, default=SHOW_SPAWNS, help=_tr("py.glb2html.dessine_aussi_les_arrivees_dans_la"))
    ap.add_argument("--zone-info-dist", type=float, default=ZONE_INFO_DIST, metavar="M", help=_tr("py.glb2html.distance_5_a_200_m_defaut"))
    ap.add_argument("--model-lazy", type=float, default=MODEL_LAZY, metavar="M", help=_tr("py.glb2html.model_lazy_help"))
    ap.add_argument("--ambient", type=float, default=AMBIENT, metavar="K", help=_tr("py.glb2html.ambient_help"))
    ap.add_argument("--oar-light", type=float, default=OAR_LIGHT, metavar="K", help=_tr("py.glb2html.oar_light_help"))   # 1.15.104
    ap.add_argument("--lib-url", default="", metavar="PATH", help=_tr("py.glb2html.lib_url"))
    ap.add_argument("--default", action="store_true", help=_tr("py.glb2html.default_region"))
    ap.add_argument("--compass", action=argparse.BooleanOptionalAction, default=COMPASS, help=_tr("py.glb2html.compass"))
    ap.add_argument("--night", action=argparse.BooleanOptionalAction, default=NIGHT, help=_tr("py.glb2html.night"))   # 1.15.87
    ap.add_argument("--pulse", action=argparse.BooleanOptionalAction, default=PULSE, help=_tr("py.glb2html.pulse"))
    ap.add_argument("--north", type=float, default=NORTH_DEG, metavar="DEGREES", help=_tr("py.glb2html.north"))
    ap.add_argument("--fly", action=argparse.BooleanOptionalAction, default=FLY_ENABLED, help=_tr("py.glb2html.vol_en_promenade_touche_f_ou"))
    ap.add_argument("--update", dest="maj", action="store_true", help=_tr("py.glb2html.met_a_jour_une_region_deja"))
    ap.add_argument("--room", default=ROOM, help=_tr("py.glb2html.salon_de_presence_defaut_nom_du"))
    ap.add_argument("--sea", dest="sea_enabled", action=argparse.BooleanOptionalAction, default=SEA_ENABLED, help=_tr("py.glb2html.help.sea"))
    ap.add_argument("--anim", dest="anim_enabled", action=argparse.BooleanOptionalAction, default=ANIM_ENABLED, help=_tr("py.glb2html.help.anim"))
    ap.add_argument("--retina", action=argparse.BooleanOptionalAction, default=RETINA_ENABLED, help=_tr("py.glb2html.haute_resolution_rendu_x2_minimum_supersampl"))
    ap.add_argument("--light", action=argparse.BooleanOptionalAction, default=LIGHT_ENABLED, help=_tr("py.glb2html.help.light"))
    ap.add_argument("--merge-static", action=argparse.BooleanOptionalAction, default=MERGE_STATIC_ENABLED, help=_tr("py.glb2html.help.merge_static"))
    ap.add_argument("--credit", action=argparse.BooleanOptionalAction, default=True, help=_tr("py.glb2html.help.credit"))
    ap.add_argument("--avatars", action=argparse.BooleanOptionalAction, default=True, help=_tr("py.glb2html.help.avatars"))   # 1.16.85
    ap.add_argument("--no-export", dest="no_export", action="store_const", const=True, default=False, help=_tr("py.glb2html.help.no_export"))   # 1.15.200
    ap.add_argument("--allow-export", dest="no_export", action="store_const", const=False, default=False, help=_tr("py.glb2html.help.allow_export"))
    ap.add_argument("--no-edit-objects", dest="no_edit", action="store_const", const=True, default=False, help=_tr("py.glb2html.help.no_edit_objects"))   # 1.15.246
    ap.add_argument("--allow-edit-objects", dest="no_edit", action="store_const", const=False, default=False, help=_tr("py.glb2html.help.allow_edit_objects"))
    ap.add_argument("--no-drive-objects", dest="no_drive", action="store_const", const=True, default=False, help=_tr("py.glb2html.help.no_drive_objects"))   # 1.15.246
    ap.add_argument("--allow-drive-objects", dest="no_drive", action="store_const", const=False, default=False, help=_tr("py.glb2html.help.allow_drive_objects"))
    ap.add_argument("--title", help=_tr("py.glb2html.titre_de_la_page"))
    ap.add_argument("--link-titles", metavar="FILE", help=_tr("py.glb2html.link_titles"))
    ap.add_argument("--vendor", type=pathlib.Path, help=_tr("py.glb2html.racine_d_un_paquet_npm_three"))
    a = ap.parse_args()
    if a.convert_zones:   # 1.12.35 : conversion seule, rien d'autre n'est fait
        f = find_beside(a.convert_zones)
        if f is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable", a.convert_zones))
        convert_zones_file(f)
        return
    if a.link_titles:   # 1.13.5 : titres des videos YouTube seuls, rien d'autre n'est fait
        f = find_beside(a.link_titles)
        if f is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable", a.link_titles))
        link_titles_file(f)
        return
    S = {}
    if a.maj and a.settings:
        sys.exit(_tr("py.glb2html.erreur_maj_et_settings_s_excluent"))
    if a.settings:
        if str(a.settings).lower().endswith((".glb", ".gltf")) and not a.input:
            a.input, a.settings = a.settings, "auto"
        if a.settings == "auto":
            if not a.input:
                sys.exit(_tr("py.glb2html.erreur_settings_sans_nom_demande_le"))
            wanted = pathlib.Path(a.input).stem + ".reglages.json"
        else:
            wanted = a.settings
        sp = find_beside(wanted)
        if sp is None:
            sys.exit(_tr("py.glb2html.erreur_fichier_de_reglages_0_introuvable", wanted, pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent))
        try:
            S = json.loads(sp.read_text(encoding="utf-8"))
            if not isinstance(S, dict) or not isinstance(S.get("cfg"), dict):
                raise ValueError(_tr("py.glb2html.ce_n_est_pas_un_fichier"))
        except (OSError, ValueError) as e:
            sys.exit(_tr("py.glb2html.erreur_0_illisible_1", sp, e))
        defaults = settings_defaults(S)
        ap.set_defaults(**defaults)
        keep_input = a.input
        a = ap.parse_args()
        if str(a.settings).lower().endswith((".glb", ".gltf")) and not a.input:
            a.input, a.settings = a.settings, "auto"
        if not a.input:
            a.input = keep_input
        print(_tr("py.glb2html.reglages_0_parametre_s_repris_de", len(defaults), sp))
    if a.shared_shell:
        raw = str(a.shared_shell)
        sp = pathlib.PurePath(raw.replace("\\", "/"))
        if not sp.name.lower().endswith((".html", ".htm")):
            sys.exit(_tr("py.glb2html.erreur_shared_shell_attend_un_nom", raw))
        a.shared_shell = ShellRef(sp.name)
        if "/" in raw.replace("\\", "/"):
            a.shared_shell.dir = pathlib.Path(raw).parent   # v37 : --shared-shell DOSSIER/index.html, régions en sous-dossiers
        a.modular = True
    try:
        clean_lib_url(a.lib_url)
    except ValueError:
        sys.exit(_tr("py.glb2html.erreur_lib_url_refuse", a.lib_url))
    if a.default and not a.shared_shell:
        print(_tr("py.glb2html.avertissement_default_ignore_sans_shared_shell"), file=sys.stderr)
    S_reg = S.get("thisReg") if isinstance(S.get("thisReg"), dict) else {}
    S_cmd = S.get("cmd") if isinstance(S.get("cmd"), dict) else {}
    if S and not a.output and S_cmd.get("dest"):
        a.output = S_cmd["dest"]
    if S and not a.map_page and S_cmd.get("mapPage"):
        a.map_page = S_cmd["mapPage"]

    map_arg = None
    if a.map and a.maj and a.output and not pathlib.Path(a.map).is_absolute() and page_path(a.map, pathlib.Path(a.output).parent).is_file():
        a.map = str(page_path(a.map, pathlib.Path(a.output).parent))   # --update : chemin relatif = relatif au dossier de la page
    if a.map:
        mf = find_beside(a.map)
        if mf is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable_cherche_dans_1", a.map, pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent))
        try:
            map_arg = json.loads(mf.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(_tr("py.glb2html.erreur_0_illisible_1", mf, e))
        print(_tr("py.glb2html.carte_0_region_s_lue_s", len(clean_map(map_arg)), mf))
    zones_arg = S.get("zones") if (S and not a.zones and isinstance(S.get("zones"), list)) else None
    if a.zones:
        zf = find_beside(a.zones)
        if zf is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable_cherche_dans_1", a.zones, pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent))
        try:
            zones_arg = json.loads(zf.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            sys.exit(_tr("py.glb2html.erreur_0_illisible_1", zf, e))
        print(_tr("py.glb2html.zones_0_zone_s_lue_s", len(zones_arg) if isinstance(zones_arg, list) else 0, zf))
    if zones_arg is not None:
        report_zones(zones_arg)

    sea_m_val = None        # 1.10.26 : mer en repère de la région (seaM, comme le curseur de Réglages) ; --water-from et --sea-m priment, puis le niveau d'eau du GLB (sauf --sea-y)
    if a.water_from:
        sea_m_val = water_from_oar(a.water_from)
    elif a.sea_m is not None:
        sea_m_val = clamp(a.sea_m, -50, 250)
    elif a.sea_y == SEA_Y and not a.maj and a.input and str(a.input).lower().endswith(".glb"):
        eau = water_from_glb(a.input)
        if eau is not None:
            sea_m_val = clamp(eau, -50, 250)
            print(_tr("py.glb2html.mer_auto_lue_dans_le_glb", eau))
    kw = dict(rotate=a.rotate, hole=clamp(a.hole, 30, 600), hole_fade=max(0.0, a.hole_fade), hole_x=a.hole_x, hole_z=a.hole_z, wave=clamp(a.wave, 0, 10),
              sea_y=clamp(a.sea_y, -150, 60), sea_m=sea_m_val, sea_hole=a.sea_hole, calm_zones=a.calm_zone, zoom=clamp(a.zoom, 0.05, 100), cam_dir=a.cam_dir, target=a.target,
              foliage_cutout=clamp(a.foliage_cutout, 0, 0.5), sea_color=a.sea_color, sky_color=a.sky_color, sea_segments=int(clamp(a.sea_segments, 8, 1000)), walk=a.walk, walk_ignore=a.walk_ignore, solid_materials=a.solid_materials, zones_live=a.zones_live or "", map_entries=map_arg, map_url=a.map_url, names=a.names, presence_url=a.presence_url, room=a.room, chat=a.chat, chat_fade=clamp(a.chat_fade, 0, 3600), zones=zones_arg, profile=a.profile, spectate=a.spectate, panel=a.panel, eye_height=clamp(a.eye_height, 0.3, 5), walk_speed=clamp(a.walk_speed, 0.5, 30),
              sea_enabled=a.sea_enabled, anim_enabled=a.anim_enabled, retina=a.retina, light=a.light, merge_static=a.merge_static, credit=a.credit, no_export=a.no_export, no_edit=a.no_edit, no_drive=a.no_drive, title=a.title,
              zone_marker=a.zone_marker, show_spawns=a.show_spawns, zone_cone=a.zone_cone, fly=a.fly, zone_info_dist=clamp(a.zone_info_dist, 5, 500), model_lazy=clamp(a.model_lazy, 0, 500), ambient=clamp(a.ambient, 0, 1), oar_light=clamp(a.oar_light, 0, 3), compass=a.compass, night=a.night, pulse=a.pulse, north=a.north, lib_url=clean_lib_url(a.lib_url)[0], make_default=a.default,
              target_explicit=bool(tuple(a.target) != tuple(TARGET) or TARGET_EXPLICIT or getattr(a, "target_explicit", False)))

    if a.maj:
        run_maj(a, kw, explicit_dests(ap), S_reg)
    if a.zones_live and not a.input and str(a.zones_live).lower().endswith((".glb", ".gltf")):
        a.input, a.zones_live = a.zones_live, "auto"
        kw["zones_live"] = "auto"
    if a.output:   # les images des zones « image » se cherchent a cote de la page, comme imageBase au chargement
        _o = pathlib.Path(a.output)
        IMG_DIR[0] = (_o if _o.is_dir() else _o.parent).resolve()
    if a.zones_only:
        if not a.output:
            sys.exit(_tr("py.glb2html.erreur_zones_only_demande_o_page"))
        out = pathlib.Path(a.output)
        if a.zones_live:   # page autonome qui recharge ses zones
            _ln = live_zones_name(out, a.zones_live)
            if _ln and zones_same_file(a.zones, out.with_name(_ln)):
                print(_tr("py.glb2html.zones_zones_deja_en_place_0_2", out.with_name(_ln)))
                sys.exit(0)
            write_live_zones(out, dict(kw, zones_live=a.zones_live))
            sys.exit(0)
        if not out.suffix:
            out = out.with_suffix(".html")
        if not (modular_names(out)[1].is_file() or a.modular):
            sys.exit(_tr("py.glb2html.erreur_zones_only_demande_zones_live", modular_names(out)[1].name))
        if zones_arg is None:
            sys.exit(_tr("py.glb2html.erreur_zones_only_demande_zones_fichier"))
        if zones_same_file(a.zones, modular_names(out)[2]):   # 1.13.13 : lu pour verification, jamais reecrit par lui-meme
            print(_tr("py.glb2html.zones_zones_deja_en_place_0_2", modular_names(out)[2]))
            sys.exit(0)
        write_modular_zones(modular_names(out)[2], kw)
        sys.exit(0)
    if a.config_only and not a.tiles:
        if not a.output:
            sys.exit(_tr("py.glb2html.erreur_config_only_demande_o_page"))
        out = pathlib.Path(a.output)
        if not out.suffix:
            out = out.with_suffix(".html")
        glb_out, cfg_out, zones_out = modular_names(out)
        if a.shared_shell:
            if not glb_out.is_file() or not shell_file(a.shared_shell, out).is_file():
                sys.exit(_tr("py.glb2html.erreur_0_ou_1_introuvable_genere", a.shared_shell, glb_out.name))
        elif not out.is_file() or not glb_out.is_file():
            sys.exit(_tr("py.glb2html.erreur_0_ou_1_introuvable_genere_2", out, glb_out.name))
        name = pathlib.Path(a.input).name if a.input else glb_out.name
        if not a.room and cfg_out.is_file():
            try:
                kw["room"] = str(json.loads(cfg_out.read_text(encoding="utf-8")).get("room") or "")
            except (OSError, ValueError):
                pass
        if a.register:
            entry = region_entry(a, S_reg, kw["room"] or pathlib.Path(name).stem, pathlib.Path(name).stem, page_name_of(a, out))
            reg = data_path(a.register)
            kw["map_entries"] = register_region(reg, entry)
            print(_tr("py.glb2html.carte_0_ajoutee_ou_mise_a", entry['name'], reg, len(map_regions(kw['map_entries']))))
            where_note(reg, a.output)
        write_config(cfg_out, name, kw)
        print(_tr("py.glb2html.ok_reglages_0_coquille_et_glb", cfg_out, VERSION))
        if a.zones and zones_same_file(a.zones, zones_out):   # 1.13.13
            print(_tr("py.glb2html.zones_zones_deja_en_place_0_2", zones_out))
        elif a.zones:   # les zones ne sont touchées que si --zones est donné
            write_modular_zones(zones_out, kw)
        else:
            print(_tr("py.glb2html.zones_0_non_modifie_donne_zones", zones_out.name))
        if a.map_page and kw.get("map_entries") is not None and clean_map(kw["map_entries"]):
            mp = pathlib.Path(a.map_page)
            write_map_page(mp if mp.is_absolute() else out.parent / mp, kw["map_entries"], kw.get("presence_url", ""), kw.get("map_url", ""), a.title or _tr("py.glb2html.carte_des_mondes"), credit=a.credit)
        sys.exit(0)
    if a.tiles:
        if a.input:
            sys.exit(_tr("py.glb2html.erreur_tiles_remplace_le_glb_ne"))
        if not a.output:
            sys.exit(_tr("py.glb2html.erreur_tiles_demande_o_region_html"))
        out = pathlib.Path(a.output)
        if out.is_dir() or str(a.output).endswith(("/", "\\")):
            sys.exit(_tr("py.glb2html.erreur_avec_tiles_o_designe_la"))
        if not out.suffix:
            out = out.with_suffix(".html")
        tp = find_beside(a.tiles)
        if tp is None:
            sys.exit(_tr("py.glb2html.erreur_0_introuvable_cherche_dans_1", a.tiles, pathlib.Path.cwd(), pathlib.Path(__file__).resolve().parent))
        tdoc = read_tiles_index(tp)
        if a.target == TARGET:
            kw["target"] = tiles_default_target(tdoc, a.rotate)
            print(_tr("py.glb2html.tuiles_cible_de_camera_par_defaut", kw['target']))
        if a.sea_y == SEA_Y:
            kw["sea_y"] = 20.0
            print(_tr("py.glb2html.tuiles_hauteur_de_la_mer_par"))
        if kw.get("sea_m") is None and a.sea_y == SEA_Y and not a.maj and isinstance(tdoc.get("waterHeight"), (int, float)) and math.isfinite(tdoc["waterHeight"]):
            kw["sea_m"] = clamp(tdoc["waterHeight"], -50, 250)      # 1.10.26 : niveau d'eau de l'OAR inscrit par glb2tiles.py ; en tuiles le repère est celui de la région (aucun recentrage)
            print(_tr("py.glb2html.mer_auto_lue_dans_l_index_des_tuiles", tdoc["waterHeight"]))
        kw.update(tile_radius=clamp(a.tile_radius, 10, 5000), tile_margin=clamp(a.tile_margin, 0, 5000), tile_max_mo=clamp(a.tile_max_mo, 1, 100000),
                  tile_max_tri=int(clamp(a.tile_max_tri, 1000, 10**9)), tile_concurrency=int(clamp(a.tile_concurrency, 1, 16)))
        if a.shared_shell and not valid_region_name(region_of(a.shared_shell, out) or ""):
            sys.exit(_tr("py.glb2html.erreur_nom_de_region_0_refuse_3", region_of(a.shared_shell, out) or out.stem))
        if a.register:
            entry = region_entry(a, S_reg, a.room or out.stem, out.stem, page_name_of(a, out))
            reg = data_path(a.register)
            kw["map_entries"] = register_region(reg, entry)
            print(_tr("py.glb2html.carte_0_ajoutee_ou_mise_a", entry['name'], reg, len(map_regions(kw['map_entries']))))
            where_note(reg, a.output)
        if a.zones and zf is not None:
            zdest = modular_names(out)[2]
            if zdest.is_file() and zf.resolve() == zdest.resolve():
                kw["zones_keep"] = True
                print(_tr("py.glb2html.zones_zones_deja_en_place_0_2", zdest))
        ok = generate_tiles(tp, tdoc, out, a.vendor, shell=a.shared_shell, **kw)
        if ok and a.map_page:
            entries = kw["map_entries"] if kw.get("map_entries") is not None else json.loads(MAP_JSON)
            if clean_map(entries):
                mp = pathlib.Path(a.map_page)
                write_map_page(mp if mp.is_absolute() else out.parent / mp, entries, kw.get("presence_url", ""), kw.get("map_url", ""), a.title or _tr("py.glb2html.carte_des_mondes"), credit=a.credit)
            else:
                print(_tr("py.glb2html.avertissement_map_page_ignore_aucune_region_2"), file=sys.stderr)
        sys.exit(0 if ok else 1)
    if a.video_list and not a.input:   # 1.12.12 : liste de lecture d'un dossier de videos (ecrans video)
        audio_list(a.video_list, a.dry_run, VIDEO_EXTS, True, durees=not a.no_durations)
        sys.exit(0)
    if a.image_list and not a.input:   # 1.13.42 : liste d'un dossier d'images (diaporama)
        audio_list(a.image_list, a.dry_run, IMAGE_EXTS, False, "py.glb2html.image.none", "diaporama.json")
        sys.exit(0)
    if a.audio_list and not a.input:   # 1.11.4 : liste de lecture d'un dossier de sons (zones audio)
        audio_list(a.audio_list, a.dry_run, durees=not a.no_durations)
        sys.exit(0)
    if a.prune_missing and not a.scan_sites:
        ap.error(_tr("py.glb2html.scan.prunenoscan"))
    if a.scan_sites and not a.input:   # v49 : mise à jour de regions.json depuis le dossier des sites
        scan_sites(a.scan_sites, a.dry_run, a.prune_missing)
        sys.exit(0)
    if a.register and not a.input:
        if not (a.region_name and a.region_url and a.room):
            sys.exit(_tr("py.glb2html.erreur_enregistrer_une_region_sans_glb"))
        entry = {"id": _slug(a.room) or "region", "name": a.region_name, "url": a.region_url, "room": a.room,
                 "spawn": a.region_spawn or None, "thumb": thumb_data_url(a.thumb) if a.thumb else "",
                 "presence": fix_presence_url(a.presence_url) if a.presence_url else None}
        if a.region_xy:
            try:
                x, y = (int(float(v)) for v in a.region_xy.split(","))
                entry["x"], entry["y"] = x, y
            except ValueError:
                sys.exit(_tr("py.glb2html.erreur_region_xy_attend_deux_nombres"))
        reg = data_path(a.register)
        data = register_region(reg, entry)
        print(_tr("py.glb2html.carte_0_ajoutee_ou_mise_a", entry['name'], reg, len(map_regions(data))))
        if a.map_page:
            write_map_page(pathlib.Path(a.map_page), data, a.presence_url, a.map_url, a.title or _tr("py.glb2html.carte_des_mondes"), credit=a.credit)
        sys.exit(0)
    if a.map_page and not a.input:
        entries = map_arg if map_arg is not None else json.loads(MAP_JSON)
        if not clean_map(entries):
            sys.exit(_tr("py.glb2html.erreur_aucune_region_a_afficher_donne"))
        write_map_page(pathlib.Path(a.map_page), entries, a.presence_url, a.map_url, a.title or _tr("py.glb2html.carte_des_mondes"), credit=a.credit)
        sys.exit(0)
    if not a.input:
        ap.error(_tr("py.glb2html.le_fichier_glb_ou_le_dossier"))
    inp = pathlib.Path(a.input)
    if inp.is_dir() and (a.register or a.map_page):
        print(_tr("py.glb2html.avertissement_register_et_map_page_ne"), file=sys.stderr)
    if inp.is_dir():
        files = sorted(p for p in inp.iterdir() if p.suffix.lower() == ".glb")
        if not files:
            sys.exit(_tr("py.glb2html.aucun_glb_dans_0", inp))
        outdir = pathlib.Path(a.output) if a.output else None
        ok = sum(generate(f, (outdir or f.parent) / (f.stem + (".html" if a.shared_shell else " - Offline.html")), a.vendor, modular=a.modular, shell=a.shared_shell, avatars=a.avatars, **kw) for f in files)
        print(_tr("py.glb2html.0_1_fichiers_generes", ok, len(files)))
        sys.exit(0 if ok == len(files) else 1)
    if not inp.is_file():
        sys.exit(_tr("py.glb2html.0_introuvable", inp))
    if inp.suffix.lower() == ".gltf":
        sys.exit(_tr("py.glb2html.entree_gltf_repacker_d_abord_en"))
    if a.output:
        out = pathlib.Path(a.output)
        if out.is_dir() or str(a.output).endswith(("/", "\\")):
            out = out / (inp.stem + (".html" if a.shared_shell else " - Offline.html"))
        elif not out.suffix:
            out = out.with_suffix(".html")
    else:
        out = inp.with_name(inp.stem + (".html" if a.shared_shell else " - Offline.html"))
    if a.shared_shell and not valid_region_name(region_of(a.shared_shell, out) or ""):
        sys.exit(_tr("py.glb2html.erreur_nom_de_region_0_refuse_3", region_of(a.shared_shell, out) or out.stem))
    if a.register:
        entry = region_entry(a, S_reg, a.room or inp.stem, inp.stem, page_name_of(a, out))
        reg = data_path(a.register)
        kw["map_entries"] = register_region(reg, entry)
        print(_tr("py.glb2html.carte_0_ajoutee_ou_mise_a", entry['name'], reg, len(map_regions(kw['map_entries']))))
        where_note(reg, a.output)
    if (a.modular or a.shared_shell) and zones_same_file(a.zones, modular_names(out)[2]):   # 1.13.13
        kw["zones_keep"] = True
        print(_tr("py.glb2html.zones_zones_deja_en_place_0_2", modular_names(out)[2]))
    ok = generate(inp, out, a.vendor, modular=a.modular, shell=a.shared_shell, avatars=a.avatars, **kw)
    if ok and a.map_page:
        entries = kw["map_entries"] if kw.get("map_entries") is not None else json.loads(MAP_JSON)
        if not clean_map(entries):
            print(_tr("py.glb2html.avertissement_map_page_ignore_aucune_region_2"), file=sys.stderr)
        else:
            mp = pathlib.Path(a.map_page)
            write_map_page(mp if mp.is_absolute() else out.parent / mp, entries, kw.get("presence_url", ""), kw.get("map_url", ""), a.title or _tr("py.glb2html.carte_des_mondes"), credit=a.credit)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):      # sortie dans un tube ou un fichier (Windows, cp1252) : un caractere hors de la page de code est remplace, il n'arrete pas l'outil
        try:
            _s.reconfigure(errors="replace")
        except Exception:
            pass
    sys.argv = old_options(sys.argv)
    main()
