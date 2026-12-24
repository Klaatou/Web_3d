#!/usr/bin/env python3
"""Sculpts (1.15.237) : forme refaite comme la visionneuse Second Life (tools/oar2glb.py : sculpt_resolution, sculpt_refaire, sculpt_cartes, flip_sculpt_v).

Regles reprises du code de la visionneuse (indra/llmath/llvolume.cpp, indra/llimagej2coj) : grille de sculpt_calc_mesh_resolution (1024 sommets au plus,
proportions de la carte), image lue de bas en haut, coutures (sphere, tore, plan, cylindre), drapeaux invert et mirror, coordonnees de texture
(colonne / T, rangee / S), triangles (bas-gauche, haut-droite, haut-gauche) puis (bas-gauche, bas-droite, haut-droite).

Verifie :
 - aller-retour sculpt_uv / sculpt_brut ;
 - sculpt_resolution : 64 x 64 -> 32 x 32 ; 512 x 8 -> 4 x 256 ; 8 x 512 -> 256 x 4 ; 32 x 32 -> 16 x 16 ;
 - sculpt_refaire : carte plane (degrades) -> 33 x 33 sommets, positions = (pixel / 255 - 0,5) x taille, rangee s lue a la ligne 63 - 2s (de bas en haut),
   normales vers +z, coordonnees de texture ; mirror : colonnes lues a l'envers, x retourne, texture inversee ; cylindre : derniere colonne = premiere, normales egales a la couture ;
   tore : derniere rangee = premiere ; sphere : rangees du bout pincees au milieu de la carte ;
 - sculpt_meme_forme (1.16.3) : forme de convoar herissee de pointes (sommets aberrants, boite plus grande) : remplacee par la forme refaite ;
 - flip_sculpt_v : carte 512 x 8 (touffes de palmes) : forme de convoar (6 x 257) remplacee par celle de la visionneuse (5 x 257), message ;
   taille de convoar differente (boite qui ne correspond pas) : forme de convoar gardee, message ; sans carte : forme de convoar gardee (sens oppose).
Lancer : python tests/sculpt_visionneuse.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import contextlib, io, math, pathlib, random, shutil, struct, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb as T  # noqa: E402
from PIL import Image  # noqa: E402

bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


random.seed(7)
pire = 0.0
for _ in range(500):
    t = (random.choice([1, 2, 8, 0.5, -1]), random.choice([1, 4, 16, -2]), random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(0, 7))
    te = T.sculpt_te(t)
    u, v = random.random(), random.random()
    b = T.sculpt_brut(te, *T.sculpt_uv(te, u, v))
    pire = max(pire, abs(b[0] - u), abs(b[1] - v))
rapport(pire < 1e-9, "aller-retour sculpt_uv / sculpt_brut", pire)

res = [T.sculpt_resolution(*wh) for wh in ((64, 64), (512, 8), (8, 512), (32, 32))]
rapport(res == [(32, 32), (4, 256), (256, 4), (16, 16)], "sculpt_resolution comme la visionneuse", res)

NEUTRE = T.sculpt_te(T.UVT_NEUTRE)


def plane():
    """64 x 64 : rouge = colonne, vert = 255 - ligne (de haut en bas : le haut de l'image est y grand), bleu = 128"""
    im = Image.new("RGB", (64, 64))
    px = im.load()
    for y in range(64):
        for x in range(64):
            px[x, y] = (x * 4, 255 - y * 4, 128)
    return im


P = plane()
pos, nor, uv, idx = T.sculpt_refaire(P, 3, (2.0, 2.0, 1.0), NEUTRE)
rapport(len(pos) == 33 * 33 and len(idx) == 32 * 32 * 6, "plan 64 x 64 : 33 x 33 sommets, 32 x 32 x 2 triangles", (len(pos), len(idx)))
ok = all(abs(pos[s * 33 + 5][0] - (10 * 4 / 255.0 - 0.5) * 2) < 1e-6 and abs(pos[s * 33 + 5][1] - ((255 - (63 - min(2 * s, 63)) * 4) / 255.0 - 0.5) * 2) < 1e-6
         for s in range(33))
rapport(ok, "rangee s lue a la ligne 63 - 2s de l'image (de bas en haut), colonne t a la colonne 2t, taille appliquee")
rapport(all(n[2] > 0.99 for n in nor), "normales vers +z (triangles dans le sens de la visionneuse)", nor[:2])
rapport(abs(uv[0][0]) < 1e-9 and abs(uv[0][1] - 1.0) < 1e-9 and abs(uv[33 * 33 - 1][0] - 1.0) < 1e-9 and abs(uv[33 * 33 - 1][1]) < 1e-9,
        "coordonnees de texture : colonne / 32, rangee / 32 (glTF : V = 1 - v)", (uv[0], uv[-1]))
pm, nm, uvm, _ = T.sculpt_refaire(P, 3 | 128, (2.0, 2.0, 1.0), NEUTRE)
rapport(abs(pm[5][0] + pos[27][0]) < 1e-6 and abs(uvm[5][0] - (1 - 5 / 32.0)) < 1e-9 and all(n[2] > 0.99 for n in nm),
        "mirror : colonnes lues a l'envers et x retourne (meme surface, normales vers +z), colonnes de texture inversees", (pm[5], uvm[5], nm[0]))
pc, nc, _, _ = T.sculpt_refaire(P, 4, (2.0, 2.0, 1.0), NEUTRE)
rapport(all(pc[s * 33 + 32] == pc[s * 33] for s in range(33)) and all(nc[s * 33 + 32] == nc[s * 33] for s in range(33)), "cylindre : derniere colonne = premiere, normales egales a la couture")
pt_, _, _, _ = T.sculpt_refaire(P, 2, (2.0, 2.0, 1.0), NEUTRE)
rapport(all(pt_[32 * 33 + t] == pt_[t] for t in range(33)), "tore : derniere rangee = premiere")
ps, _, _, _ = T.sculpt_refaire(P, 1, (2.0, 2.0, 1.0), NEUTRE)
rapport(len({ps[t] for t in range(33)}) == 1 and len({ps[32 * 33 + t] for t in range(33)}) == 1, "sphere : rangees du bout pincees en un point")

# ---- flip_sculpt_v : carte 512 x 8 (touffe de palmes), glTF de convoar synthetique (6 x 257, meme boite)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="sculpt_visionneuse_"))
TE = (2.0, 16.0, 0.5, 0.5, math.pi / 2)
CARTE = "a60f56de-a52e-420d-b871-bb40be29495e"
ECH = (3.0, 2.6, 3.2)


def touffe():
    im = Image.new("RGB", (512, 8))
    px = im.load()
    rangs = [(128, 255), (128, 128), (128, 128), (128, 0), (128, 0), (128, 128), (128, 128), (128, 255)]
    for y in range(8):
        for x in range(512):
            px[x, y] = (rangs[y][0], rangs[y][1], (x // 2) % 256 if x < 510 else 255)
    return im


IM = touffe()


def gltf_convoar(ech=ECH, pointes=False):
    nr, nc = 6, 257
    te = T.sculpt_te(TE)
    pxl = IM.load()
    P_, UV = [], []
    for r in range(nr):
        y = min(int(r * 8 / 5.0), 7)
        for c in range(nc):
            x = min(2 * c, 511)
            q = pxl[x, y] if not pointes or c % 40 != 7 else (253, 253, 253)     # 1.16.3 : pixels abimes que la visionneuse ne lit pas
            P_.append(tuple((q[k] / 255.0 - 0.5) * ech[k] for k in range(3)))
            UV.append(T.sculpt_uv(te, c / 256.0, r / 5.0))
    I = []
    for r in range(nr - 1):
        for c in range(nc - 1):
            k = r * nc + c
            I += [k, k + 1, k + nc + 1, k, k + nc + 1, k + nc]
    blob = b"".join(struct.pack("<3f", *p) for p in P_) + b"".join(struct.pack("<2f", *u) for u in UV)
    oi = len(blob)
    blob += b"".join(struct.pack("<H", i) for i in I)
    (tmp / "pool.bin").write_bytes(blob)
    n = len(P_)
    return {"asset": {"version": "2.0", "extras": {}}, "buffers": [{"byteLength": len(blob), "uri": "pool.bin"}],
            "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": n * 12}, {"buffer": 0, "byteOffset": n * 12, "byteLength": n * 8},
                            {"buffer": 0, "byteOffset": oi, "byteLength": len(I) * 2}],
            "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3"},
                          {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC2"},
                          {"bufferView": 2, "componentType": 5123, "count": len(I), "type": "SCALAR"}],
            "meshes": [{"primitives": [{"mode": 4, "indices": 2, "attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "material": 0}]}],
            "materials": [{}], "nodes": [{"name": "palm bush1", "mesh": 0, "translation": [5.0, 3.0, -4.0]}], "scenes": [{"nodes": [0]}], "scene": 0}


def scan(carte=True, ech=ECH):
    p = {"uuid": "u1", "mesh": None, "name": "palm bush1", "wpos": [5, 4, 3], "gpos": [5, 4, 3], "sculpt": True, "off": None, "rot": None,
         "uvt": TE, "smap": CARTE, "stype": 3, "scale": list(ech)}
    sc = {"groups": [{"file": "objects/x.xml", "parts": [p]}], "skins": {}, "oar": None}
    if carte:
        sc["_cartes"] = {CARTE: IM}
    return sc


def lancer(g, sc):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        n = T.flip_sculpt_v(g, tmp, sc, False)
    return n, out.getvalue()


def nb_sommets(g):
    return g["accessors"][g["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]["count"]


try:
    g = gltf_convoar()
    n, msg = lancer(g, scan())
    pr = g["meshes"][0]["primitives"][0]
    rapport(n == 1 and nb_sommets(g) == 5 * 257 and "NORMAL" in pr["attributes"] and "refait" in msg,
            "touffe 512 x 8 : forme de convoar (6 x 257) remplacee par celle de la visionneuse (5 x 257), normales, message", (n, nb_sommets(g), msg))
    IM = touffe().point(lambda v: 40 + v // 2)       # 1.16.3 : une carte qui ne remplit pas la prim : les pointes agrandissent la boite de convoar
    g = gltf_convoar(pointes=True)
    n, msg = lancer(g, scan())
    rapport(n == 1 and nb_sommets(g) == 5 * 257 and "boîte" not in msg, "1.16.3 : convoar herisse de pointes : forme refaite prise quand meme", (nb_sommets(g), msg))
    g = gltf_convoar(ech=(1.5, 1.3, 1.6))
    n, msg = lancer(g, scan())
    rapport(n == 1 and nb_sommets(g) == 6 * 257 and "boîte" in msg, "1.16.3 : convoar deux fois plus petit : autre objet, sa forme est gardee", (nb_sommets(g), msg))
    IM = touffe()
    g = gltf_convoar(ech=(3.0, 2.6, 6.4))
    n, msg = lancer(g, scan())
    rapport(n == 1 and nb_sommets(g) == 6 * 257 and "boîte" in msg, "taille differente de celle de convoar : forme de convoar gardee, message", (nb_sommets(g), msg))
    g = gltf_convoar()
    n, msg = lancer(g, scan(carte=False))
    rapport(n == 1 and nb_sommets(g) == 6 * 257 and "refait" not in msg, "sans carte : forme de convoar gardee (comme avant)", (nb_sommets(g), msg))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print("\n%s" % ("TOUS LES CONTROLES PASSENT" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
