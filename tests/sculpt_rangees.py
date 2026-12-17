#!/usr/bin/env python3
"""Sculpts (1.15.236) : UV comme la visionneuse (tools/oar2glb.py : sculpt_te, sculpt_brut, sculpt_uv, sculpt_rangees, sculpt_cartes, flip_sculpt_v).

La visionneuse lit la carte d'un sculpt de bas en haut, convoar de haut en bas : sur une carte 64 x 64 aux lignes doublees, la rangee r de convoar a la
geometrie de la rangee 31 - r de la visionneuse (le retournement 1 - v d'avant donnait 32 - r : une rangee de decalage, un quart d'image pour une texture
repetee 8 fois, couronnes de palmier d'une region reelle).

Verifie :
 - aller-retour : sculpt_brut(sculpt_uv(u, v)) = (u, v) (rotations quelconques, decalages, repetitions) ;
 - sculpt_rangees : lignes doublees (2k, 2k+1) -> s = 31 - r (r = 0 : 32 ; r = 31 et 32 : 0) ; lignes doublees (2k - 1, 2k) -> s = 32 - r (comme avant) ;
   lignes toutes differentes -> demi-rangee 31,5 - r (bouts : 32 et 0) ;
 - flip_sculpt_v sur une grille 33 x 33 (texture repetee 8 fois, tournee de 270 degres, comme la couronne) : carte lue dans un OAR (JPEG 2000) ->
   les rangees du centre des palmes tombent au milieu de l'image (phase 0,5), message des rangees ; sans carte (absente de l'OAR) ou sculpt
   avec le drapeau mirror : 1 - v comme avant (phase 0,25), pas de message ;
 - sens oppose : le meme glTF traite par le code d'avant (sculpt_uv_matrice) donne la phase 0,25.
Lancer : python tests/sculpt_rangees.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import contextlib, io, json, math, pathlib, random, shutil, struct, sys, tarfile, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb as T  # noqa: E402

bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


# ---- aller-retour
random.seed(7)
pire = 0.0
for _ in range(500):
    t = (random.choice([1, 2, 8, 0.5, -1]), random.choice([1, 4, 16, -2]), random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 7))
    te = T.sculpt_te(t)
    u, v = random.random(), random.random()
    b = T.sculpt_brut(te, *T.sculpt_uv(te, u, v))
    pire = max(pire, abs(b[0] - u), abs(b[1] - v))
rapport(pire < 1e-9, "aller-retour sculpt_uv / sculpt_brut", pire)

# ---- cartes synthetiques
from PIL import Image  # noqa: E402


def carte(motif):
    """64 x 64 ; motif(y) -> numero de la ligne (deux lignes de meme numero ont les memes pixels)"""
    im = Image.new("RGB", (64, 64))
    px = im.load()
    for y in range(64):
        k = motif(y)
        for x in range(64):
            px[x, y] = ((k * 37) % 256, (k * 91 + x) % 256, (k * 13 + 2 * x) % 256)
    return im


doublee = carte(lambda y: y if y < 2 else y // 2 + 100)           # lignes 0, 1 seules, puis (2, 3), (4, 5)... comme la carte de la couronne
decalee = carte(lambda y: 0 if y == 0 else (y + 1) // 2 + 100)    # (1, 2), (3, 4)... (63 seule)
toutes = carte(lambda y: y)
rg = T.sculpt_rangees(doublee)
rapport(rg[0] == 32 and all(rg[r] == 31 - r for r in range(1, 32)) and rg[32] == 0, "lignes doublees (2k, 2k+1) : rangee 31 - r de la visionneuse", rg)
rg = T.sculpt_rangees(decalee)
rapport(all(rg[r] == 32 - r for r in range(33)), "lignes doublees (2k - 1, 2k) : 32 - r (comme le retournement d'avant)", rg)
rg = T.sculpt_rangees(toutes)
rapport(rg[0] == 32 and rg[32] == 0 and all(abs(rg[r] - (31.5 - r)) < 1e-9 for r in range(1, 32)), "lignes toutes differentes : demi-rangee 31,5 - r", rg)

# ---- glTF synthetique : grille 33 x 33 de convoar
tmp = pathlib.Path(tempfile.mkdtemp(prefix="sculpt_rangees_"))
TE = (8.0, 1.0, 0.5, -0.01, 3 * math.pi / 2)
CARTE = "0912cb20-98eb-4d4e-a5f5-a0600b7526dc"


def convoar_uv(u, v):
    te = T.sculpt_te(TE)
    return T.sculpt_uv(te, u, v)     # ce qu'ecrit convoar pour (u, v) de sculpt


def gltf():
    P, UV, I = [], [], []
    for r in range(33):
        for c in range(33):
            P.append((c * 0.1, r * 0.1, 0.0))
            UV.append(convoar_uv(c / 32.0, r / 32.0))
    for r in range(32):
        for c in range(32):
            k = r * 33 + c
            I += [k, k + 1, k + 34, k, k + 34, k + 33]
    blob = b"".join(struct.pack("<3f", *p) for p in P) + b"".join(struct.pack("<3f", 0, 0, 1) for _ in P) + b"".join(struct.pack("<2f", *u) for u in UV)
    oi = len(blob)
    blob += b"".join(struct.pack("<H", i) for i in I)
    (tmp / "pool.bin").write_bytes(blob)
    n = len(P)
    return {"asset": {"version": "2.0", "extras": {}}, "buffers": [{"byteLength": len(blob), "uri": "pool.bin"}],
            "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": n * 12}, {"buffer": 0, "byteOffset": n * 12, "byteLength": n * 12},
                            {"buffer": 0, "byteOffset": n * 24, "byteLength": n * 8}, {"buffer": 0, "byteOffset": oi, "byteLength": len(I) * 2}],
            "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3", "min": [0, 0, 0], "max": [3.2, 3.2, 0]},
                          {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
                          {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC2"},
                          {"bufferView": 3, "componentType": 5123, "count": len(I), "type": "SCALAR"}],
            "meshes": [{"primitives": [{"mode": 4, "indices": 3, "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "material": 0}]}],
            "materials": [{}], "nodes": [{"name": "couronne", "mesh": 0, "translation": [5.0, 3.0, -4.0]}], "scenes": [{"nodes": [0]}], "scene": 0}


def oar(avec_carte):
    chemin = tmp / ("essai%d.oar" % avec_carte)
    with tarfile.open(chemin, "w:gz") as t:
        if avec_carte:
            buf = io.BytesIO()
            doublee.save(buf, "JPEG2000", irreversible=False)
            d = buf.getvalue()
            ti = tarfile.TarInfo("assets/%s_texture.jp2" % CARTE)
            ti.size = len(d)
            t.addfile(ti, io.BytesIO(d))
        d = b"<x/>"
        ti = tarfile.TarInfo("archive.xml")
        ti.size = len(d)
        t.addfile(ti, io.BytesIO(d))
    return str(chemin)


def scan(chemin, sflags=0):
    p = {"uuid": "u1", "mesh": None, "name": "couronne", "wpos": [5, 4, 3], "gpos": [5, 4, 3], "sculpt": True, "off": None, "rot": None,
         "uvt": TE, "smap": CARTE, "sflags": sflags}
    return {"groups": [{"file": "objects/x.xml", "parts": [p]}], "skins": {}, "oar": chemin}


def phases(g):
    pr = g["meshes"][0]["primitives"][0]
    tb = T._Tampons(g, tmp)
    try:
        uv = tb.lire(pr["attributes"]["TEXCOORD_0"], "<2f", list(range(33 * 33)))
    finally:
        tb.fermer()
    return [round(uv[r * 33 + 16][0] % 1.0, 3) for r in (1, 5, 9)]


def lancer(g, sc):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        n = T.flip_sculpt_v(g, tmp, sc, False)
    return n, out.getvalue()


try:
    jp2 = True
    try:
        Image.new("RGB", (8, 8)).save(io.BytesIO(), "JPEG2000", irreversible=False)
    except Exception:
        jp2 = False
    if jp2:
        g = gltf()
        n, msg = lancer(g, scan(oar(True)))
        rapport(n == 1 and phases(g) == [0.5, 0.5, 0.5] and "rangées" in msg, "carte lue dans l'OAR : centre des palmes au milieu de l'image (phase 0,5), message", (phases(g), msg))
    else:
        rapport(True, "Pillow sans JPEG 2000 : essai de la carte lue dans l'OAR saute")
    g = gltf()
    sc = scan(oar(False))
    sc["_cartes"] = {CARTE: doublee}
    n, msg = lancer(g, sc)
    rapport(n == 1 and phases(g) == [0.5, 0.5, 0.5], "carte deja lue (cache du scan) : phase 0,5", phases(g))
    g = gltf()
    n, msg = lancer(g, scan(oar(False)))
    rapport(n == 1 and phases(g) == [0.25, 0.25, 0.25] and "rangées" not in msg, "carte absente de l'OAR : 1 - v comme avant (phase 0,25), pas de message", (phases(g), msg))
    g = gltf()
    sc = scan(oar(False), sflags=128)
    sc["_cartes"] = {CARTE: doublee}
    n, msg = lancer(g, sc)
    rapport(n == 1 and phases(g) == [0.25, 0.25, 0.25], "sculpt mirror : pas de rangees (phase 0,25)", phases(g))
    # sens oppose : la formule d'avant
    a, c = T.sculpt_uv_matrice(TE)
    ph = [round((a[0][0] * (U - c[0]) + a[0][1] * (V - c[1]) + c[0]) % 1.0, 3) for U, V in (convoar_uv(0.5, r / 32.0) for r in (1, 5, 9))]
    rapport(ph == [0.25, 0.25, 0.25], "code d'avant (sculpt_uv_matrice) : phase 0,25 (le defaut)", ph)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("TOUS LES CONTROLES PASSENT" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
