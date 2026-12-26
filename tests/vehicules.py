#!/usr/bin/env python3
"""Tests 1.16.30 : vehicules de l'OAR (NOM.vehicles.json) et place de l'avatar au volant.

 1. oar2glb.vehicules_json : le script est joue (l'avatar s'assoit, avance, passe les rapports, recule) : rapports, marche arriere, avant, place, bruits ; script illisible ; copies ; sons ecrits ;
 1 bis. 1.16.31 : place corrigee par l'animation de conduite (bassin) ;
 1 ter. 1.16.32 : portiere ouverte, export puis import ;
 1 quater. 1.16.33 : sous-marin : plonge, se pose, avance, remonte ;
 1 quinquies. 1.16.35 : bloque contre un mur ou par la rive : rapport 1 ; frottement : rapport garde ;
 2. page : le vehicule part dans le sens du script, Maj + fleches passe les rapports sans braquer, vitesse du rapport, marche arriere ; Page Haut decolle ; bateau : sur l'eau, arrete par la rive ;
    avatar assis et visible, meme place pour l'autre visiteur ; objet sans script : place assise du GLB, sinon le plancher, touches d'avant ; bruit du moteur ;
 3. region en tuiles, avec la fusion, page autonome.
Non teste : Windows, Edge, le son lui-meme, conversion complete. Lancer : python tests/vehicules.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, struct, subprocess, sys, tarfile, threading, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb

# scripts ecrits pour ce test, sur le modele de ceux des regions : boite a rapports (Maj + fleches, ou Page Haut), moteur a trois bruits, une seule vitesse, deplacement au demarrage
BOITE = """list P = [2, 15, 30, 60]; integer g = 1; integer run; float vit;
vector place = <0.5, 0.2, 1.0>;
default {
  state_entry() { llSetVehicleType(%s); llSetVehicleFloatParam(VEHICLE_LINEAR_MOTOR_TIMESCALE, 0.9); llSetVehicleRotationParam(VEHICLE_REFERENCE_FRAME, <0,0,0,0>); llSitTarget(place, ZERO_ROTATION); }
  changed(integer c) { if (c & CHANGED_LINK) { key a = llAvatarOnSitTarget(); if (a != NULL_KEY) { llTriggerSound("demarre", 1.0); llLoopSound("ralenti", 0.8); llRequestPermissions(a, PERMISSION_TAKE_CONTROLS | PERMISSION_TRIGGER_ANIMATION); } } }
  run_time_permissions(integer p) { if (p & PERMISSION_TAKE_CONTROLS) { llTakeControls(CONTROL_FWD | CONTROL_BACK | %s, TRUE, FALSE); run = 1; } }
  control(key k, integer tenu, integer front) {
    if (tenu & front & %s && g < 3) { g = g + 1; llWhisper(0, (string)g); }
    if (tenu & front & %s && g > 0) g = g - 1;
    if (tenu & CONTROL_FWD) { llSetVehicleVectorParam(VEHICLE_LINEAR_MOTOR_DIRECTION, <%s * llList2Float(P, g), 0, 0>); vit = llVecMag(llGetVel()); if (vit > 40) llLoopSound("vite", 1.0); else if (vit > 10) llLoopSound("roule", 1.0); }
    if (tenu & CONTROL_BACK) llSetVehicleVectorParam(VEHICLE_LINEAR_MOTOR_DIRECTION, <-5, 0, 0>);
  }
}"""
G, D, H, B = "CONTROL_LEFT", "CONTROL_RIGHT", "CONTROL_UP", "CONTROL_DOWN"
S = {"moto": BOITE % ("VEHICLE_TYPE_CAR", G + " | " + D, D, G, "1"), "avion": BOITE % ("VEHICLE_TYPE_AIRPLANE", G + " | " + D, D, G, "1"), "auto": BOITE % ("VEHICLE_TYPE_CAR", H + " | " + B, H, B, "-1"),
     "bus": "default { state_entry() { llSetPos(<1, 2, 3>); llSetVehicleType(VEHICLE_TYPE_BOAT); llSitTarget(<1, 0, 1>, <0, 0, 0.7071068, 0.7071068>); } changed(integer c) { llRequestPermissions(llAvatarOnSitTarget(), PERMISSION_TAKE_CONTROLS); }"
            " run_time_permissions(integer p) { llTakeControls(CONTROL_FWD, TRUE, FALSE); } control(key k, integer l, integer e) { if (l & CONTROL_FWD) llSetVehicleVectorParam(VEHICLE_LINEAR_MOTOR_DIRECTION, <8, 0, 0>); } }",
     "faux": "default { state_entry() { llSetVehicleType(VEHICLE_TYPE_BOAT); touch_start( {", "rien": "default { state_entry() { llSetText(\"x\", <1,1,1>, 1); } }", "comm": "// llSetVehicleType(VEHICLE_TYPE_CAR);\ndefault { state_entry() { } }"}
NOMS = {"demarre": "aaaaaaaa", "ralenti": "bbbbbbbb", "roule": "cccccccc", "vite": "dddddddd"}
IDS = {n: a + "-0000-4000-8000-000000000000" for n, a in NOMS.items()}


def test_script():
    print("--- 1. scripts")
    inv = [(n, u, 1) for n, u in IDS.items()]

    def part(k, *scr, nom="Moto", off=(0, 0, 0), sons=True, **x):
        return dict({"uuid": "u%d" % k, "name": nom, "desc": "", "gpos": [100, 100, 22], "off": list(off), "wpos": [100 + off[0], 100 + off[1], 22 + off[2]], "rot": None, "scale": [1, 1, 1], "inv": [("s", q, 10) for q in scr] + (inv if sons else []), "invisible": False, "sit": None}, **x)

    def joue(*objets, taille=1000):
        return oar2glb.vehicules_json({"scripts": S, "notes": {}, "sons": {u: ("assets/%s_sound.ogg" % u, taille) for u in IDS.values()}, "groups": [{"parts": o if isinstance(o, list) else [o]} for o in objets]}, (256.0, 256.0), 1e4)
    j, b = joue([part(0, "moto"), part(1, off=(1, 0, 0), nom="roue")]); e = j["vehicles"][0]
    rapport(e["v"] == [2.0, 15.0, 30.0, 60.0] and e["r"] == 5.0 and e["a"] == 0.9 and e["t"] == "car", "rapports (Maj + fleches), du plus petit au plus grand ; marche arriere ; temps de reponse", e)
    rapport(e["f"] == [1.0, 0.0, 0.0] and e["s"] == [100.5, 23.0, -100.2] and e["d"] == [1.0, 0.0, 0.0] and e["p"] == [100.0, 22.0, -100.0], "avant, place du conducteur et regard", e)
    rapport(e["snd"] == {"start": [IDS["demarre"], 1.0], "loops": [[0.0, IDS["ralenti"], 0.8], [15.0, IDS["roule"], 1.0], [45.0, IDS["vite"], 1.0]]}, "bruits : demarrage, ralenti, puis selon la vitesse", e.get("snd"))
    r = math.sqrt(0.5); j, _ = joue(part(0, "auto", rot=[0, 0, r, r])); e = j["vehicles"][0]
    rapport(e["v"] == [2.0, 15.0, 30.0, 60.0] and e["f"] == [0.0, 0.0, 1.0] and e["s"] == [99.8, 23.0, -100.5], "rapports par Page Haut ; moteur vers l'arriere de la prim, objet tourne : l'avant suit", e)
    j, _ = joue(part(0, "avion"), part(1, "bus")); a, c = j["vehicles"]
    rapport(a["t"] == "fly" and c["t"] == "boat" and c["v"] == [8.0] and "r" not in c and c["s"] == [101.0, 23.0, -100.0] and c["d"] == [0.0, 0.0, -1.0], "avion ; bateau a une vitesse, qui se deplace au demarrage : sa place reste celle de l'OAR", (a["t"], c))
    j, b = joue(part(0, "faux")); rapport(j["vehicles"][0]["t"] == "boat" and "v" not in j["vehicles"][0] and b["illisibles"] == 1 and not b["lus"], "script illisible : son genre, et les vitesses de la page", (j, b))
    j, b = joue(part(0, "rien"), part(1, "comm")); rapport(j is None and b["vehicules"] == 0, "pas de vehicule : aucun fichier", (j, b))
    j, _ = joue(part(0, "moto", sons=False)); rapport("snd" not in j["vehicles"][0], "sons absents de l'OAR : muet, jamais le son d'un autre objet", j)
    j, _ = joue(part(0, "moto"), taille=oar2glb.VEH_SON_MAX + 1); rapport("snd" not in j["vehicles"][0], "son trop lourd : laisse", j)
    j, _ = joue([part(0, "moto", invisible=True, nom="base"), part(1, nom="capot", off=(1, 0, 0))]); rapport(j["vehicles"][0]["n"] == "capot" and j["vehicles"][0]["p"][0] == 101.0, "racine invisible : designe par une partie visible", j)
    oar = tmp / "v.oar"; sons = {u: ("assets/%s_sound.ogg" % u, 4) for u in IDS.values()}
    with tarfile.open(oar, "w:gz") as t:
        for u, (m, _) in sons.items():
            ti = tarfile.TarInfo(m); ti.size = 4; t.addfile(ti, io.BytesIO(u[:4].encode()))
    f = tmp / "v.vehicles.json"; scan = {"scripts": S, "notes": {}, "sons": sons, "groups": [{"parts": [part(0, "moto")]}, {"parts": [part(1, "avion")]}]}
    oar2glb.vehicules_ecrire(scan, (256.0, 256.0), 1e4, f, oar); j = json.loads(f.read_text(encoding="utf-8"))
    rapport(len(j["sounds"]) == 4 and base64.b64decode(j["sounds"]["aaaaaaaa"]) == b"aaaa" and j["vehicles"][1]["snd"]["loops"][0][1] == "bbbbbbbb", "fichier : chaque son une fois, en base64", j)
    oar2glb.vehicules_ecrire(dict(scan, groups=[]), (256.0, 256.0), 1e4, f, oar); rapport(not f.exists(), "plus de vehicule : l'ancien fichier est retire")


def anim(cles, duree=2.0, boucle=(1, 0.0, 2.0), autre=b""):
    """animation au format de Second Life : cles du bassin [(instant, x, y, z)]"""
    u = lambda v, a, b: int(round((v - a) / (b - a) * 65535)); joint = lambda nom, c: nom + b"\0" + struct.pack("<ii", 3, 1) + struct.pack("<4H", 0, 1, 2, 3) + struct.pack("<i", len(c)) + b"".join(struct.pack("<4H", u(t, 0, duree), *(u(v, -5, 5) for v in q)) for t, *q in c)
    return struct.pack("<HHif", 1, 0, 3, duree) + b"\0" + struct.pack("<ffiffII", boucle[1], boucle[2], boucle[0], 0.3, 0.3, 0, 2) + joint(b"mTorso", [(0, 1, 1, 1)]) + joint(b"mPelvis", cles) + struct.pack("<i", 0)


def test_pose():
    print("--- 1 bis. place et animation"); pr = lambda a, b: a and all(abs(x - y) < 1e-3 for x, y in zip(a, b)); B = oar2glb.pose_bassin
    rapport(pr(B(anim([(0, -0.92, 0, -0.83), (2, -0.92, 0, -0.83)])), (-0.92, 0, -0.83)), "bassin lu dans l'animation")
    rapport(pr(B(anim([(0, 0, 1, 0), (1, 0, 0, -0.5), (2, 0, 0, -0.37)], boucle=(1, 2.0, 2.0))), (0, 0, -0.37)), "mouvement d'entree puis pose tenue : la pose, pas le mouvement")
    rapport(B(b"BVH") is None and B(b"") is None and B(anim([])) is None and B(anim([(0, 5, 5, 5)])) is None, "fichier illisible, sans bassin ou absurde : ignore")
    A = "99999999-0000-4000-8000-000000000000"
    t = (BOITE % ("VEHICLE_TYPE_CAR", G + " | " + D, D, G, "1")).replace("TRUE, FALSE); run = 1;", 'TRUE, FALSE); run = 1; llStopAnimation("sit"); llStartAnimation("drive");')
    r = math.sqrt(0.5); p = lambda **k: dict({"uuid": "u", "name": "Auto", "desc": "", "gpos": [100, 100, 22], "off": [0, 0, 0], "wpos": [100, 100, 22], "rot": None, "scale": [1, 1, 1], "inv": [("s", "s", 10), ("drive", A, 20)], "invisible": False, "sit": None}, **k)
    joue = lambda q, poses, t=t: oar2glb.vehicules_json({"scripts": {"s": t}, "notes": {}, "sons": {}, "poses": poses, "groups": [{"parts": [q]}]}, (256.0, 256.0), 1e4)[0]["vehicles"][0]
    e = joue(p(), {A: (-0.92, 0.0, -0.83)}); rapport(pr(e["seat"], [99.58, 22.37, -100.2]) and e["s"] == [100.5, 23.0, -100.2], "le corps recule et descend ; la place du script reste ecrite", e)
    e = joue(p(rot=[0, 0, r, r]), {A: (-0.92, 0.0, -0.83)}); rapport(pr(e["seat"], [99.8, 22.37, -99.58]), "objet tourne : le recul suit", e)
    rapport("seat" not in joue(p(), {}) and "seat" in joue(p(inv=[("s", "s", 10)]), {}, t.replace('"drive"', '"motorcycle_sit"')), "animation inconnue : place du script ; motorcycle_sit de la visionneuse : connue")


def region(path):
    c = [(x, y, z) for z in (-0.5, 0.5) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
    blob = struct.pack("<24f", *[v for p in c for v in p]) + struct.pack("<36H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5)
    nodes, tete = [], []

    def n(nom, pos, taille=None, haut=True, enfants=(), extras=None, mat=0):
        x = {"name": nom, "translation": list(pos)}; ch = list(enfants)
        if taille:
            nodes.append({"name": nom + "_forme", "mesh": mat, "scale": list(taille)}); ch.append(len(nodes) - 1)
        if ch:
            x["children"] = ch
        if extras:
            x["extras"] = extras
        nodes.append(x)
        if haut:
            tete.append(len(nodes) - 1)
        return len(nodes) - 1
    n("Sol", (60, 9.5, -100), (160, 1, 160), mat=1); n("Fond", (200, 3.5, -100), (120, 1, 160), mat=1)      # terre a 10 m jusqu'a x = 140 ; eau a 8 m, fond a 4 m
    n("Auto", (100, 10.6, -100), (4, 1.2, 1.8)); n("Jet", (100, 10.5, -120), (3, 1, 1)); n("Fusee", (40, 10.5, -140), (3, 1, 1)); n("Camion", (52, 10.5, -136), (3, 1, 1)); n("Frotteur", (30, 10.5, -167.5), (3, 1, 1)); n("MurLong", (60, 11.5, -170), (80, 3, 0.2)); n("Vedette", (165, 8.2, -135), (3, 0.8, 1.2)); n("Ponton2", (165, 7.7, -131.9), (4, 1, 3), mat=1); n("Mur", (75, 11.5, -140), (0.2, 3, 12)); n("Barque", (160, 8.2, -100), (3, 0.8, 1.2)); n("SubmarineX", (170, 7.8, -110), (4, 1.2, 1.4)); n("SubmarineVol", (134, 10.7, -140), (4, 1.2, 1.4)); n("SousMarinB", (130, 10.7, -130), (4, 1.2, 1.4)); n("water", (110, 14, -160), (40, 0.05, 30), mat=2); n("SubmarineLac", (110, 13.9, -160), (4, 1.2, 1.4)); n("QuaiLac", (110, 13.7, -156.9), (4, 1, 3), mat=1); n("Quai", (170, 7.7, -106.9), (4, 1, 3), mat=1); n("Bosse", (180, 4.3, -110), (4, 0.6, 6), mat=1); n("Kart", (70, 10.3, -112), (4, 0.6, 1.8)); n("Tableau", (68.6, 10.8, -112), (0.6, 0.4, 1.8)); n("Ponton", (160, 7.7, -96.9), (4, 1, 3), mat=1)
    n("Cabine", (60, 10, -100), enfants=(n("Plancher", (0, 0.3, 0), (4, 0.1, 2), haut=False), n("Toit", (0, 1.8, 0), (4, 0.1, 2), haut=False), n("Cote", (0, 0.8, 0.95), (4, 1, 0.1), haut=False)))
    n("Berline", (80, 10, -60), enfants=(n("Caisse", (0, 0.4, 0), (4, 0.6, 1.6), haut=False), n("Portiere", (0.2, 0.7, -0.85), (1.2, 1, 0.1), haut=False)))      # designee par sa portiere, comme une voiture a racine invisible
    n("Banquette", (60, 10.25, -80), (4, 0.5, 1), extras={"sits": [{"p": [-1, 0.6, 0], "f": [1, 0, 0]}, {"p": [1, 0.6, 0], "f": [1, 0, 0]}]})
    n("Door", (30, 11, -100), (1, 2, 0.1))      # attendue par Page.ouvrir (portes_createur.py)
    g = {"asset": {"version": "2.0", "extras": {"waterHeight": 8.0}}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.7, 0.4, 0.3, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.6, 0.5, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.2, 0.5, 0.7, 0.6]}, "alphaMode": "BLEND"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": i}]} for i in (0, 1, 2)], "nodes": nodes, "scenes": [{"nodes": tete}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def vehicules(path):
    w = io.BytesIO()
    with wave.open(w, "wb") as x:
        x.setnchannels(1); x.setsampwidth(2); x.setframerate(8000); x.writeframes(b"".join(struct.pack("<h", int(3000 * math.sin(i / 5))) for i in range(4000)))
    b = base64.b64encode(w.getvalue()).decode()
    path.write_text(json.dumps({"version": 1, "generator": "test", "frame": "gltf", "sounds": {"aaaaaaaa": b, "bbbbbbbb": b, "cccccccc": b}, "vehicles": [
        {"n": "Auto", "p": [100, 10.6, -100], "t": "car", "f": [-1, 0, 0], "v": [2, 12, 24, 100], "r": 5, "a": 0.3, "s": [99.2, 11.6, -99.6], "d": [-1, 0, 0], "snd": {"start": ["aaaaaaaa", 1], "loops": [[0, "bbbbbbbb", 0.8], [15, "cccccccc", 1]]}},
        {"n": "Camion", "p": [52, 10.5, -136], "t": "car", "f": [1, 0, 0], "v": [2, 12, 30, 60], "a": 0.5}, {"n": "Frotteur", "p": [30, 10.5, -167.5], "t": "car", "f": [0.966, 0, -0.259], "v": [2, 12, 24], "a": 0.3},
        {"n": "Vedette", "p": [165, 8.2, -135], "t": "boat", "f": [-1, 0, 0], "v": [2, 12, 24], "a": 0.3}, {"n": "Fusee", "p": [40, 10.5, -140], "t": "car", "f": [1, 0, 0], "v": [100], "a": 0.3}, {"n": "Kart", "p": [70, 10.3, -112], "t": "car", "f": [-1, 0, 0], "v": [10], "s": [68.6, 11.4, -112], "seat": [69.8, 10.45, -112], "d": [-1, 0, 0]}, {"n": "Portiere", "p": [80.2, 10.7, -60.85], "t": "car", "f": [-1, 0, 0], "v": [10, 20], "r": 4, "a": 0.4, "s": [79.4, 11.2, -60.4], "seat": [79.9, 10.8, -60.4], "d": [-1, 0, 0], "snd": {"start": ["aaaaaaaa", 1], "loops": [[0, "bbbbbbbb", 0.8]]}}, {"n": "SubmarineVol", "p": [134, 10.7, -140], "t": "car", "f": [1, 0, 0], "v": [10]}, {"n": "SousMarinB", "p": [130, 10.7, -130], "t": "car", "f": [1, 0, 0], "v": [10]}, {"n": "Jet", "p": [100, 10.5, -120], "t": "fly", "f": [1, 0, 0], "v": [10], "a": 0.3},
        {"n": "Barque", "p": [160, 8.2, -100], "t": "boat", "f": [-1, 0, 0], "v": [10], "r": 6, "a": 0.3, "s": [160.5, 9.0, -100]}, {"n": "Auto", "p": [0, 0, 0], "f": "x", "v": [1e9]}, None]}), encoding="utf-8")


DOORS = {"version": 1, "generator": "oar2glb 1.16.31 (x)", "doors": [{"d": 0.3, "touch": [{"n": "Portiere", "p": [80.2, 10.7, -60.85]}], "moves": [{"parts": [{"n": "Portiere", "p": [80.2, 10.7, -60.85]}], "c": [79.6, 10.7, -60.85], "k": [[0, 0, 0, 0, 0, 1, 0, 0], [0.3, 0, 0, 0, 0, 1, 0, 1.2]]}]}]}
# exporte l'objet clique, puis reimporte le fichier
TOUR = """(async () => { const v = window.__v, r = await v.pickExport(); if (!r || !r.data) return null; const u = new Uint8Array(r.data), n = new DataView(r.data).getUint32(12, true), j = JSON.parse(new TextDecoder().decode(u.subarray(20, 20 + n)));
  const i = await v.importGLBFromFile(new File([r.data], r.name)); return { x: j.scenes[0].extras, sons: Object.keys((j.asset.extras || {}).vehicleSounds || {}), i }; })()"""
INF = "(() => { const v = window.__v, i = v.driveInfo, o = v.scene.getObjectByName(%r), p = o.getWorldPosition(o.position.clone()); return { i, o: [p.x, p.y, p.z], yaw: v.getWalk().yaw, pos: v.getWalk().pos, t: document.getElementById('toast').textContent, mot: window.__mot }; })()"
AVATAR = "(() => { let r = null; window.__v.scene.traverse(o => { if (o.userData && o.userData.bodyG && o.visible && o.parent === window.__v.scene) r = [o.position.x, o.position.y, o.position.z, !!o.userData.sit]; }); return r; })()"


async def monte(v, nom, dy=0.2, dist=2.5):
    c = v.base0 = await v.devant(nom, dist); await v.ev(f"window.__v.teleportTo([{c[0]}, {c[1] + 1.5}, {c[2] + dist}], 0)"); await v.pg.wait_for_timeout(500)      # par-dessus : le ponton est au-dessus du fond
    b = await v.bulle(nom, dy=dy); await v.bouton("drive"); await v.pg.wait_for_timeout(300); return b, await v.ev(INF % nom)


async def tient(v, ms, *touches):
    for t in touches: await v.pg.keyboard.down(t)
    await v.pg.wait_for_timeout(ms)


async def lache(v, *touches):
    for t in touches: await v.pg.keyboard.up(t)


async def sousmarin(v, T):
    """1.16.33 : reconnu a son nom, sans script ; eau a 8 m, fond a 4 m, bosse a 4,6 m, terre a 10 m"""
    N = "SubmarineX"; I = INF % N; _, a = await monte(v, N, dy=0.4); y0 = a["o"][1]; ec = y0 - 0.6      # ec : bas du sous-marin
    fond = ec - 3.2      # 7,2 -> 4
    rapport(a["i"] and a["i"]["sub"] and a["i"]["afloat"] and not a["i"]["fly"] and "Page Bas pour plonger" in a["t"] and "voler" not in a["t"], T("sous-marin : reconnu a son nom, message"), a)
    await tient(v, 900, "PageUp"); x = await v.ev(I); await lache(v, "PageUp"); rapport(abs(x["o"][1] - y0) < 0.03 and not x["i"]["fly"], T("Page Haut en surface : il ne decolle pas"), x)
    await tient(v, 700, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(2000); x = await v.ev(I); await v.pg.wait_for_timeout(700); y = await v.ev(I)
    rapport(-3.1 < x["o"][1] - y0 < -0.5 and abs(x["o"][1] - y["o"][1]) < 0.02 and not x["i"]["fly"], T("Page Bas : il plonge, puis garde sa profondeur"), (y0, x, y))
    await tient(v, 2600, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(900); x = await v.ev(I); rapport(abs(x["o"][1] - 0.6 - fond) < 0.05 and x["i"]["afloat"], T("il se pose sur le fond et y reste"), (fond, x))
    await v.ev("window.__v.toggleFly && window.__v.toggleFly()"); await v.pg.wait_for_timeout(200); d0 = await v.ev(I); await tient(v, 900, "ArrowUp"); await lache(v, "ArrowUp"); await v.pg.wait_for_timeout(1500); x = await v.ev(I)
    rapport(math.hypot(x["o"][0] - d0["o"][0], x["o"][2] - d0["o"][2]) > 1.5 and x["o"][1] < y0 - 1 and not x["i"]["fly"], T("il avance sous l'eau"), (d0, x))
    await tient(v, 3000, "PageUp"); await lache(v, "PageUp"); await v.pg.wait_for_timeout(500); x = await v.ev(I); rapport(abs(x["o"][1] - y0) < 0.03 and not x["i"]["fly"], T("Page Haut : il remonte et s'arrete a la surface"), (y0, x))
    await tient(v, 900, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(400); x = await v.ev(I); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(700); y = await v.ev(I); rapport(abs(x["o"][1] - y["o"][1]) < 0.03 and x["o"][1] < y0 - 0.5, T("J : il reste a sa profondeur"), (x, y))
    # sur la berge (terre a 10 m), avec un script : il roule jusqu'a l'eau, flotte a demi enfonce, plonge ; puis vole et rentre dans l'eau
    N = "SousMarinB"; I = INF % N; _, a = await monte(v, N, dy=0.4); surf = v.base0[1] + 8 - 10.7
    await tient(v, 2600, "ArrowUp"); await lache(v, "ArrowUp"); await v.pg.wait_for_timeout(1500); x = await v.ev(I); rapport(a["i"]["sub"] and not a["i"]["afloat"] and x["i"]["afloat"] and x["o"][0] - v.base0[0] > 12 and abs(x["o"][1] - surf) < 0.1, T("de la berge a l'eau : a demi enfonce"), (a, x, surf))
    await tient(v, 900, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(500); y = await v.ev(I); rapport(y["o"][1] < surf - 0.5 and y["i"]["afloat"], T("et il plonge"), (surf, y))
    await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(600)
    N = "SubmarineVol"; I = INF % N; _, a = await monte(v, N, dy=0.4); await tient(v, 1500, "PageUp"); await lache(v, "PageUp"); x = await v.ev(I); await tient(v, 1500, "ArrowUp"); await lache(v, "ArrowUp"); await v.pg.wait_for_timeout(1500); await tient(v, 4500, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(500); y = await v.ev(I)
    rapport(x["i"]["fly"] and y["i"]["afloat"] and not y["i"]["fly"] and y["o"][1] < surf - 0.3, T("du vol a l'eau : il plonge"), (a, x, y, surf)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(600)
    # lac pose en objet, a 14 m, au-dessus d'une terre a 10 m, loin au-dessus de la mer
    N = "SubmarineLac"; I = INF % N; _, a = await monte(v, N, dy=0.4); y0 = a["o"][1]; rapport(a["i"]["sub"] and a["i"]["afloat"], T("lac pose en objet : a flot"), a)
    await tient(v, 900, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(1500); x = await v.ev(I); await tient(v, 3500, "PageDown"); await lache(v, "PageDown"); await v.pg.wait_for_timeout(1500); y = await v.ev(I)
    rapport(x["o"][1] < y0 - 0.8 and abs(y0 - y["o"][1] - 3.3) < 0.05, T("lac : il plonge jusqu'au fond"), (y0, x, y)); await tient(v, 3500, "PageUp"); await lache(v, "PageUp"); await v.pg.wait_for_timeout(800); x = await v.ev(I); rapport(abs(x["o"][1] - y0) < 0.03, T("lac : il remonte a sa surface"), (y0, x)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    c = await v.devant("QuaiLac", 2.5); await v.ev(f"window.__v.teleportTo([{c[0]}, {c[1] + 2}, {c[2] + 5}], 0)"); await v.pg.wait_for_timeout(2500); z = await v.ev("window.__v.getWalk().pos"); rapport(abs(z[1] - (c[1] - 3.7)) < 0.1, T("lac : l'avatar y coule, comme dans la mer"), (z, c))


async def portiere(v, T):
    """1.16.32 : voiture designee par sa portiere ; portiere ouverte ; export puis import"""
    bon = lambda a, c, sens=1: a["i"] and a["i"]["gears"] == [10, 20] and abs(math.sin(a["yaw"]) - 1) < 0.02 and abs(a["i"]["sit"]["p"][0] - c[0] + 0.1) < 0.03 and abs(a["i"]["sit"]["p"][2] - c[2] + 0.4) < 0.03
    O = "(() => { let r = 0; window.__v.scene.traverse(o => { if (o.userData && o.userData.name === 'Portiere') r = o.rotation.y; }); return r; })()"
    _, a = await monte(v, "Berline", dy=0.4); rapport(bon(a, a["o"]), T("designee par sa portiere : siege et avant"), a); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    await v.devant("Portiere", 2.5, math.pi); await v.bulle("Portiere", dy=0.1, long=False); await v.pg.wait_for_timeout(900); ang = await v.ev(O)
    _, a = await monte(v, "Berline", dy=0.4); rapport(abs(ang) > 1 and bon(a, a["o"]), T("portiere ouverte : l'avant et le siege ne tournent pas avec elle"), (ang, a)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    c = await v.devant("Berline", 2.5); await v.ev(f"window.__v.teleportTo([{c[0]}, {c[1] + 1.5}, {c[2] + 2.5}], 0)"); await v.pg.wait_for_timeout(400); await v.bulle("Berline", dy=0.4); t = await v.ev(TOUR); x = (t or {}).get("x") or {}; e = x.get("vehicle") or {}
    rapport(e.get("v") == [10, 20] and e.get("r") == 4 and e.get("f") == [-1, 0, 0] and "seat" in e and sorted(t["sons"]) == ["aaaaaaaa", "bbbbbbbb"], T("export : vitesses, siege, avant et bruits dans le fichier"), t)
    nom = t["i"]["name"]; await v.pg.wait_for_timeout(400); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(400); a = await v.ev(INF % nom); m = await v.ev("window.__v.driveInfo && window.__v.driveInfo.sit")
    k = await v.ev("(n => { const g = window.__v.scene.getObjectByName(n), V = g.userData.vehicle; g.updateWorldMatrix(true, true); const p = g.position.clone().set(...V.z).applyMatrix4(g.matrixWorld); return [p.x, p.y, p.z]; })", nom) if t["i"].get("ok") else None
    rapport(a["i"] and a["i"]["gears"] == [10, 20] and abs(math.sin(a["yaw"]) - 1) < 0.02 and k and math.hypot(m["p"][0] - k[0], m["p"][2] - k[2]) < 0.02 and abs(m["p"][1] + 0.5 - k[1]) < 0.27, T("importe : il se conduit comme l'original"), (a, k))
    await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    await v.ev("(async () => { const v = window.__v, h = v.scene; const J = JSON.stringify({ asset: { version: '2.0', extras: { vehicleSounds: { x: 5 } } }, scene: 0, scenes: [{ nodes: [0], extras: { vehicle: { version: 1, v: 'x', s: 4, f: [1], snd: { loops: 7 } } } }], nodes: [{ name: 'n', mesh: 0, extras: { vehicle: { s: 3 } } }], meshes: [{ primitives: [{ attributes: { POSITION: 0 } }] }], accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [0, 0, 0], max: [1, 1, 1] }], bufferViews: [{ buffer: 0, byteOffset: 0, byteLength: 36 }], buffers: [{ byteLength: 36 }] }); const t = new TextEncoder().encode(J + ' '.repeat((4 - J.length % 4) % 4)), b = new ArrayBuffer(28 + t.length + 36), d = new DataView(b); d.setUint32(0, 0x46546C67, true); d.setUint32(4, 2, true); d.setUint32(8, b.byteLength, true); d.setUint32(12, t.length, true); d.setUint32(16, 0x4E4F534A, true); new Uint8Array(b).set(t, 20); d.setUint32(20 + t.length, 36, true); d.setUint32(24 + t.length, 0x004E4942, true); new Float32Array([0, 0, 0, 1, 0, 0, 0, 1, 1]).forEach((x, i) => d.setFloat32(28 + t.length + i * 4, x, true)); window.__faux = await v.importGLBFromFile(new File([b], 'faux.glb')); })()")
    z = await v.ev("(() => { const g = window.__v.scene.getObjectByName((window.__faux || {}).name || '-'), V = g && g.userData.vehicle; let n = 0; if (g) g.traverse(o => { if (o.userData.vehicle) n++; }); return { ok: (window.__faux || {}).ok, V, n }; })()"); rapport(z["ok"] and z["n"] == 1 and z["V"]["v"] == [] and z["V"]["s"] is None and z["V"]["loops"] == [], T("fichier aux reglages faux : ignores, sans erreur"), z)
    await v.pg.keyboard.press("u"); await v.pg.wait_for_timeout(500)


async def bloque(v, T):
    """1.16.35 : gaz tenus jusqu'a l'obstacle ; le rapport revient a 1, un frottement ne le change pas"""
    async def essai(nom, g, ms, dy=0.2):
        I = INF % nom; _, a = await monte(v, nom, dy=dy); await v.ev(f"window.__v.driveGear({g} - window.__v.driveInfo.g)"); await v.pg.keyboard.down("ArrowUp"); k = await v.ev(I)
        for _ in range(ms // 250):      # la vitesse de la machine varie : on attend le retour au rapport 1, au plus ms
            await v.pg.wait_for_timeout(250); x = await v.ev(I)
            if x["i"]["g"] == 0: break
        return a["o"], k, x
    c, k, x = await essai("Camion", 3, 9000); rapport(k["i"]["g"] == 3 and x["i"]["g"] == 0 and x["o"][0] - c[0] > 15 and "Rapport 1 sur 4" in x["t"], T("bloque par un mur, gaz tenus : retour au rapport 1, message"), (c, k, x))
    await lache(v, "ArrowUp"); await v.pg.wait_for_timeout(600); await tient(v, 900, "ArrowDown"); await lache(v, "ArrowDown"); y = await v.ev(INF % "Camion"); rapport(y["o"][0] < x["o"][0] - 0.3 and y["i"]["g"] == 0, T("il recule et repart en premier"), (x, y))
    await v.ev("window.__v.driveGear(1)"); x = await v.ev(INF % "Camion"); rapport(x["i"]["g"] == 1, T("les rapports se passent de nouveau"), x); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    c, k, x = await essai("Frotteur", 1, 3500); await lache(v, "ArrowUp"); rapport(x["i"]["g"] == 1 and x["o"][0] - c[0] > 6 and x["i"]["v"] < 8, T("il frotte un mur en roulant : rapport garde"), (c, k, x)); await v.pg.wait_for_timeout(600); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    c, k, x = await essai("Vedette", 2, 9000, dy=0.35); await lache(v, "ArrowUp"); rapport(k["i"]["g"] == 2 and x["i"]["g"] == 0 and x["i"]["afloat"] and x["o"][0] < c[0] - 15, T("bateau arrete par la rive : rapport 1"), (c, k, x)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)


async def scenario(v, T, w=None):
    await v.ev("(() => { window.__mot = []; const f = window.__v; f.onMotor = x => { window.__mot.push(x ? x.id : null); if (x && x.start) window.__mot.push('start:' + x.start.id); }; })()")
    b, a = await monte(v, "Auto"); c = v.base0
    rapport("drive" in b["acts"] and a["i"] and a["i"]["gears"] == [2, 12, 24, 100] and a["i"]["g"] == 1 and "2 sur 4" in a["t"] and "43 km/h" in a["t"], T("au volant : rapports du script, depart sur un petit rapport, message"), a)
    rapport(abs(math.sin(a["yaw"]) - 1) < 0.02 and math.dist(a["o"], c) < 0.03, T("l'avant est celui du script, l'objet n'a pas bouge"), a)
    s = a["i"]["sit"]["p"]; av = await v.ev(AVATAR)
    rapport(av and av[3] and math.dist(av[:3], s) < 0.05 and abs(s[0] - a["o"][0] + 0.8) < 0.03 and abs(s[2] - a["o"][2] - 0.4) < 0.03 and abs(s[1] + 0.5 - a["o"][1] - 0.6) < 0.03, T("le conducteur se voit assis, a la place du script"), (av, s, a["o"]))
    if os.environ.get("CAPTURE") and w:
        await v.ev("['dock', 'chat', 'opts', 'toast'].forEach(i => { const e = document.getElementById(i); if (e) e.style.display = 'none'; })"); await v.pg.screenshot(path=os.environ["CAPTURE"])
    if w:      # 1.16.31 : le moteur est entendu par l'autre, plus fort de pres, et suit la vitesse
        await w.ev("(() => { window.__mot = []; window.__v.onMotor = x => window.__mot.push(x); })()"); await w.pg.wait_for_timeout(700)
    if w:
        await v.pg.wait_for_timeout(500); q = await w.ev("window.__v.peerPoses()"); rapport(len(q) == 1 and q[0]["sit"] and math.dist(q[0]["p"], s) < 0.1, T("l'autre visiteur le voit assis a la meme place"), (q, s))
    await tient(v, 700, "ArrowUp"); x = await v.ev(INF % "Auto")
    rapport(x["o"][0] < c[0] - 1 and abs(x["o"][2] - c[2]) < 0.1 and 9 < x["i"]["v"] <= 12.01, T("il part vers son avant, a la vitesse du rapport"), x)
    if w:
        m = await w.ev("window.__mot.map(x => x && [x.ch, x.id, x.gain, x.pan])"); rapport(any(q[1] == "bbbbbbbb" and q[0] and 0 < q[2] < 0.8 for q in m), T("l'autre visiteur entend le moteur, plus faible de loin"), m[-6:])
    y0 = x["yaw"]; await v.pg.keyboard.down("Shift"); await v.pg.keyboard.press("ArrowRight"); await v.pg.keyboard.up("Shift"); await v.pg.wait_for_timeout(500); x = await v.ev(INF % "Auto")
    rapport(x["i"]["g"] == 2 and x["i"]["v"] > 14 and abs(x["yaw"] - y0) < 0.01 and "3 sur 4" in x["t"], T("Maj + fleche droite : rapport superieur, sans braquer"), x)
    if w:
        await v.pg.wait_for_timeout(400); m = await w.ev("window.__mot.map(x => x && x.id)"); rapport("cccccccc" in m, T("il l'entend accelerer"), m[-8:])
    await v.pg.keyboard.down("Shift"); await v.pg.keyboard.press("ArrowLeft"); await v.pg.keyboard.press("ArrowLeft"); await v.pg.keyboard.press("ArrowLeft"); await v.pg.keyboard.up("Shift"); x = await v.ev(INF % "Auto"); rapport(x["i"]["g"] == 0, T("Maj + fleche gauche : jusqu'au premier"), x)
    await lache(v, "ArrowUp"); await v.pg.wait_for_function("Math.abs(window.__v.driveInfo.v) < 0.1", timeout=15000); await v.ev("window.__v.driveGear(1)"); x = await v.ev(INF % "Auto"); s = x["i"]["sit"]["p"]
    rapport(abs(x["i"]["v"]) < 0.3 and math.hypot(s[0] - x["o"][0], s[2] - x["o"][2]) < 1.0, T("relache : il s'arrete, l'avatar est reste a sa place"), x)
    await tient(v, 700, "ArrowUp", "ArrowLeft"); await lache(v, "ArrowUp", "ArrowLeft"); z = await v.ev(INF % "Auto"); rapport(abs(z["yaw"] - x["yaw"]) > 0.2, T("les fleches braquent"), (x["yaw"], z["yaw"]))
    await v.pg.wait_for_timeout(900); await v.pg.keyboard.down("ArrowDown")
    try: await v.pg.wait_for_function("window.__v.driveInfo.v < -4.5", timeout=15000)      # selon la vitesse de la machine
    except Exception: pass
    x = await v.ev(INF % "Auto"); await lache(v, "ArrowDown"); rapport(-5.01 <= x["i"]["v"] < -4.5, T("marche arriere du script"), x)
    m = x["mot"]; rapport("start:aaaaaaaa" in m and m[0] == "bbbbbbbb" and "cccccccc" in m, T("bruits : demarrage, ralenti, puis en roulant"), m[:12])
    await v.pg.wait_for_timeout(800); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500); x = await v.ev(INF % "Auto"); av = await v.ev("window.__v.seated"); rapport(x["i"] is None and x["mot"][-1] is None and not av and abs(x["pos"][1] - c[1] + 0.6) < 0.1, T("J : descendu, debout au sol, moteur coupe"), x)
    if w:
        await w.pg.wait_for_timeout(600); m = await w.ev("window.__mot[window.__mot.length - 1]"); rapport(m["id"] == "", T("l'autre n'entend plus rien"), m)
    b, a = await monte(v, "Kart", dy=0.25); c = v.base0; s = a["i"]["sit"]["p"]; rapport(abs(s[0] - c[0] + 0.2) < 0.03 and abs(s[1] + 0.5 - c[1] - 0.3) < 0.03, T("1.16.31 : assis sur le siege, pas sur le tableau de bord"), (a, c)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(400)
    await portiere(v, T)
    await bloque(v, T)
    await sousmarin(v, T)
    # 100 m/s : un mur de 20 cm a 34 m n'est pas saute entre deux images
    _, a = await monte(v, "Fusee"); c = v.base0; await tient(v, 2500, "ArrowUp"); x = await v.ev(INF % "Fusee"); await lache(v, "ArrowUp"); rapport(30 < x["o"][0] - c[0] < 34, T("360 km/h : arrete par un mur mince"), (x, c)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(500)
    _, a = await monte(v, "Jet"); c = v.base0; await v.pg.keyboard.down("PageUp"); await v.pg.wait_for_timeout(250); x = await v.ev(INF % "Jet"); await v.pg.keyboard.up("PageUp")
    rapport(a["i"]["t"] == "fly" and not a["i"]["fly"] and x["i"]["fly"] and x["o"][1] > c[1] + 0.02 and abs(math.sin(a["yaw"]) + 1) < 0.02, T("engin volant : Page Haut decolle tout de suite"), (a, x))
    rapport("36 km/h" in a["t"] and "Maj" not in a["t"], T("une seule vitesse : le message ne parle pas de rapports"), a["t"]); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(400)
    b, a = await monte(v, "Barque", dy=0.35); c = v.base0; await tient(v, 700, "PageDown"); await lache(v, "PageDown"); x = await v.ev(INF % "Barque"); rapport(not a["i"]["sub"] and abs(x["o"][1] - c[1]) < 0.03, T("un bateau ordinaire ne plonge pas"), x)
    rapport(a["i"] and a["i"]["afloat"] and abs(a["o"][1] - c[1]) < 0.03, T("bateau : a flot, il ne descend pas au fond"), (a, c, b["acts"]))
    await tient(v, 1300, "ArrowUp"); x = await v.ev(INF % "Barque"); rapport(x["o"][0] < c[0] - 5 and abs(x["o"][1] - c[1]) < 0.03, T("il avance sur l'eau"), (x, c))
    await v.pg.wait_for_timeout(3500); await lache(v, "ArrowUp"); x = await v.ev(INF % "Barque"); bord = 140 + c[0] - 160; rapport(bord - 0.1 < x["o"][0] < bord + 3.5 and abs(x["o"][1] - c[1]) < 0.03, T("la rive l'arrete"), (x, bord))
    await tient(v, 1200, "ArrowDown"); y = await v.ev(INF % "Barque"); await lache(v, "ArrowDown"); rapport(y["o"][0] > x["o"][0] + 2, T("et il repart en arriere"), (x["o"], y["o"]))
    await v.pg.wait_for_timeout(900); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900); x = await v.ev(INF % "Barque"); rapport(abs(x["pos"][1] - x["o"][1] - 0.4) < 0.15 and abs(x["pos"][0] - x["o"][0]) < 1.6, T("J a flot : debout sur le bateau"), x)
    b, a = await monte(v, "Cabine", dy=0.4); c = v.base0; s = a["i"]["sit"]["p"]
    rapport(a["i"]["gears"] == [] and "Page Haut" in a["t"] and abs(s[1] + 0.5 - c[1] - 0.35) < 0.03, T("objet sans script : les touches d'avant, assis sur le plancher et pas sur le toit"), (a, c))
    await tient(v, 900, "Shift", "ArrowUp"); x = await v.ev(INF % "Cabine"); await tient(v, 300, "ArrowRight"); y = await v.ev(INF % "Cabine"); await lache(v, "ArrowRight", "ArrowUp", "Shift"); rapport(x["i"]["v"] > 2 and abs(y["yaw"] - x["yaw"]) > 0.05, T("Maj l'accelere et les fleches le braquent encore"), (x, y))
    await v.pg.wait_for_timeout(1500); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(400)
    b, a = await monte(v, "Banquette", dy=0.1); c = v.base0; s = a["i"]["sit"]["p"]; f = -math.sin(a["yaw"]); rapport(abs(abs(s[0] - c[0]) - 1) < 0.03 and abs(s[1] + 0.5 - c[1] - 0.25) < 0.03, T("objet sans script : une place assise de l'OAR"), (a, c, f)); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(300)


async def main():
    from playwright.async_api import async_playwright
    test_script(); test_pose(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for d in (os.environ.get("MODES") or "un,fusion,tuiles").split(","):
                print("--- page :", d); s = tmp / ("veh_" + d); s.mkdir(); region(s / "reg.glb"); vehicules(s / "reg.vehicles.json"); (s / "reg.doors.json").write_text(json.dumps(DOORS)); src = [s / "reg.glb"]
                if d == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-500:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "veh" + d, *(["--merge-static"] if d == "fusion" else []))
                t = (s / "index.html").read_text(encoding="utf-8"); (s / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start()
                url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"; w = await Page().ouvrir(br, url, False) if d == "un" else None
                v = await Page().ouvrir(br, url, False); await scenario(v, lambda x: f"[{d}] " + x, w); rapport(not v.o.errs, f"[{d}] aucune erreur de page", v.o.errs); await v.pg.close()
                if w: await w.pg.close()
            print("--- page autonome"); s = tmp / "veh_seule"; s.mkdir(); region(s / "reg.glb"); vehicules(s / "reg.vehicles.json"); html(s / "reg.glb", "-o", s / "reg.html"); t = (s / "reg.html").read_text(encoding="utf-8"); rapport('"vehicles"' in t and '"Barque"' in t, "les vehicules y sont")
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
