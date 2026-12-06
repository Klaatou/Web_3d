#!/usr/bin/env python3
"""Sculpts (1.15.15) : convoar ecrit les UV des prims sculptees avec v a l'envers ; oar2glb.py les remet a l'endroit (tools/oar2glb.py, flip_sculpt_v).

Aucun vrai OAR, aucun convoar : un glTF synthetique dont les meshes partagent UN tampon de sommets (comme convoar) et un scan d'OAR synthetique.

Verifie :
 - parse_object : une prim sculptee (SculptEntry vrai, SculptType 1 a 4) est reconnue ; un mesh (5), une prim ordinaire (0) et un sculpt sans SculptEntry ne le sont pas ;
 - le mesh sculpte recoit ses propres sommets avec v -> 1 - v ; positions, normales et triangles sont inchanges (memes coordonnees, meme ordre des triangles) ;
 - le mesh d'une prim ordinaire n'est pas touche, le tampon partage d'origine non plus ;
 - un mesh partage entre une prim sculptee et une prim ordinaire est laisse tel quel (message) ;
 - sens oppose : un GLB deja corrige (asset.extras.sculptV) n'est pas retourne une seconde fois ; sans sculpt dans le scan rien ne change ;
 - un mesh qui ne se lit pas (indices hors tampon) est laisse tel quel, les autres sont traites ;
 - le fichier .bin est lu par projection en memoire et refermé (le dossier se supprime sous Windows).

Lancer : python tests/sculpt_v.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import io, json, pathlib, shutil, struct, sys, tempfile, contextlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb as T  # noqa: E402

bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


def xml_partie(sculpt_type, entry="true"):
    return ("<SceneObject><RootPart><SceneObjectPart><UUID><Guid>11111111-2222-3333-4444-555555555555</Guid></UUID><Name>x</Name>"
            "<GroupPosition><X>1</X><Y>2</Y><Z>3</Z></GroupPosition><OffsetPosition><X>0</X><Y>0</Y><Z>0</Z></OffsetPosition>"
            "<RotationOffset><X>0</X><Y>0</Y><Z>0</Z><W>1</W></RotationOffset><Scale><X>1</X><Y>1</Y><Z>1</Z></Scale>"
            "<Shape><SculptType>%s</SculptType><SculptEntry>%s</SculptEntry>"
            "<SculptTexture><UUID>aaaaaaaa-2222-3333-4444-555555555555</UUID></SculptTexture></Shape>"
            "</SceneObjectPart></RootPart></SceneObject>" % (sculpt_type, entry)).encode()


# ---- parse_object
for typ, entry, attendu, nom in ((1, "true", True, "sphere"), (2, "true", True, "tore"), (3, "true", True, "plan"), (4, "true", True, "cylindre"),
                                 (4 + 64 + 128, "true", True, "cylindre avec drapeaux invert et mirror"), (5, "true", False, "mesh"),
                                 (0, "false", False, "prim ordinaire"), (4, "false", False, "sculpt sans SculptEntry")):
    p = T.parse_object(xml_partie(typ, entry))[0]
    rapport(p["sculpt"] is attendu, "parse_object : " + nom, p["sculpt"])

# ---- glTF synthetique : un tampon partage, trois meshes
tmp = pathlib.Path(tempfile.mkdtemp(prefix="sculpt_v_"))


def quad(x0, v0):
    """4 sommets (position, normale, uv) d'un carre vertical ; v differents pour voir le retournement"""
    pos = [(x0, 0, 0), (x0 + 1, 0, 0), (x0 + 1, 1, 0), (x0, 1, 0)]
    nor = [(0, 0, 1)] * 4
    uv = [(0.0, v0), (1.0, v0), (1.0, v0 + 0.25), (0.0, v0 + 0.25)]
    return pos, nor, uv


# sommets : mesh A (sculpt) 0..3, mesh B (ordinaire) 4..7, mesh C (partage sculpt / ordinaire) 8..11
P, N, UV = [], [], []
for x0, v0 in ((0, 0.0), (10, 0.5), (20, 0.25)):
    a, b, c = quad(x0, v0)
    P += a; N += b; UV += c
ABC = {"A": [0, 1, 2, 0, 2, 3], "B": [4, 5, 6, 4, 6, 7], "C": [8, 9, 10, 8, 10, 11]}
blob = b"".join(struct.pack("<3f", *p) for p in P) + b"".join(struct.pack("<3f", *n) for n in N) + b"".join(struct.pack("<2f", *u) for u in UV)
off_i = len(blob)
for k in "ABC":
    blob += struct.pack("<6H", *ABC[k])


def gltf(extras=None, indices_cassees=False):
    nv = len(P)
    bvs = [{"buffer": 0, "byteOffset": 0, "byteLength": nv * 12}, {"buffer": 0, "byteOffset": nv * 12, "byteLength": nv * 12},
           {"buffer": 0, "byteOffset": nv * 24, "byteLength": nv * 8}]
    accs = [{"bufferView": 0, "componentType": 5126, "count": nv, "type": "VEC3", "min": [0, 0, 0], "max": [21, 1, 0]},
            {"bufferView": 1, "componentType": 5126, "count": nv, "type": "VEC3"},
            {"bufferView": 2, "componentType": 5126, "count": nv, "type": "VEC2"}]
    meshes = []
    for i, k in enumerate("ABC"):
        bvs.append({"buffer": 0, "byteOffset": off_i + i * 12, "byteLength": 12})
        cnt = 6
        accs.append({"bufferView": len(bvs) - 1, "componentType": 5123, "count": cnt, "type": "SCALAR"})
        meshes.append({"primitives": [{"mode": 4, "indices": len(accs) - 1, "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "material": 0}]})
    if indices_cassees:      # le mesh A pointe au dela du tampon
        accs[3]["count"] = 6
        bvs[3]["byteOffset"] = 10 ** 6
    g = {"asset": {"version": "2.0", "extras": dict(extras or {})}, "buffers": [{"byteLength": len(blob), "uri": "pool.bin"}],
         "bufferViews": bvs, "accessors": accs, "meshes": meshes, "materials": [{}],
         "nodes": [{"name": "arbre", "mesh": 0, "translation": [5.0, 3.0, -4.0]},       # OpenSim (5, 4, 3) : glTF (x, z, -y)
                   {"name": "caisse", "mesh": 1, "translation": [50.0, 3.0, -40.0]},
                   {"name": "melange_s", "mesh": 2, "translation": [80.0, 3.0, -4.0]},
                   {"name": "melange_o", "mesh": 2, "translation": [90.0, 3.0, -4.0]}],
         "scenes": [{"nodes": [0, 1, 2, 3]}], "scene": 0}
    return g


def partie(nom, x, y, z, sculpt):
    import uuid
    u = str(uuid.uuid4())
    return {"uuid": u, "mesh": None, "name": nom, "wpos": [x, y, z], "gpos": [x, y, z], "sculpt": sculpt, "off": None, "rot": None}


def scan_de(*parties):
    return {"groups": [{"file": "objects/x.xml", "parts": [p]} for p in parties], "skins": {}}


(tmp / "pool.bin").write_bytes(blob)
sortie = io.StringIO()


def lancer(g, scan):
    sortie.seek(0); sortie.truncate()
    with contextlib.redirect_stdout(sortie):
        return T.flip_sculpt_v(g, tmp, scan)


def sommets(g, mi):
    """(position, normale, uv) de chaque triangle d'un mesh, lus dans le tampon d'origine ou dans le tampon ajoute en fin de glTF"""
    pr = g["meshes"][mi]["primitives"][0]
    tb = T._Tampons(g, tmp)
    try:
        idx = [v[0] for v in tb.lire(pr["indices"], "<H") ] if g["accessors"][pr["indices"]]["componentType"] == 5123 else [v[0] for v in tb.lire(pr["indices"], "<I")]
        at = pr["attributes"]
        return [(tb.lire(at["POSITION"], "<3f", [i])[0], tb.lire(at["NORMAL"], "<3f", [i])[0], tb.lire(at["TEXCOORD_0"], "<2f", [i])[0]) for i in idx]
    finally:
        tb.fermer()


g0 = gltf()
avant = [sommets(g0, i) for i in range(3)]
vsc = sc = partie("arbre", 5, 4, 3, True)
box = partie("caisse", 50, 40, 3, False)
ms, mo = partie("melange_s", 80, 4, 3, True), partie("melange_o", 90, 4, 3, False)

# ---- cas principal : A sculpte, B ordinaire, C partage
g = gltf()
n = lancer(g, scan_de(sc, box, ms, mo))
rapport(n == 1, "un seul mesh retourne (A) ; le mesh partage C est refuse", n)
rapport("partagé" in sortie.getvalue() or "partage" in sortie.getvalue(), "message du mesh partage", sortie.getvalue().strip()[:160])
rapport(g["asset"]["extras"].get("sculptV") == 1, "marqueur asset.extras.sculptV", g["asset"]["extras"])
apres = [sommets(g, i) for i in range(3)]
ok = len(apres[0]) == len(avant[0]) and all(a[0] == b[0] and a[1] == b[1] and abs(a[2][0] - b[2][0]) < 1e-6 and abs(a[2][1] - (1.0 - b[2][1])) < 1e-6
                                            for a, b in zip(apres[0], avant[0]))
rapport(ok, "A : memes positions, memes normales, memes triangles, v -> 1 - v", [ (a[2], b[2]) for a, b in zip(apres[0], avant[0])][:2])
rapport(apres[1] == avant[1], "B (prim ordinaire) : inchange")
rapport(apres[2] == avant[2], "C (partage) : inchange")
pr0 = g["meshes"][0]["primitives"][0]
rapport(pr0["attributes"]["TEXCOORD_0"] > 2 and pr0["attributes"]["POSITION"] > 2 and g["accessors"][pr0["attributes"]["POSITION"]].get("min") is not None,
        "A utilise de nouveaux accesseurs (le tampon partage n'est pas modifie), POSITION avec min/max")
rapport(g["meshes"][1]["primitives"][0]["attributes"]["TEXCOORD_0"] == 2, "B garde l'accesseur partage")
rapport((tmp / "pool.bin").read_bytes() == blob, "le fichier .bin d'origine est inchange")

# ---- sens oppose : deuxieme passage sur le meme glTF
n2 = lancer(g, scan_de(sc, box, ms, mo))
rapport(n2 == 0 and [sommets(g, i) for i in range(3)] == apres, "deuxieme passage : rien ne bouge (pas de double retournement)", n2)
# GLB deja corrige annonce par son marqueur, meme sur un glTF neuf
n3 = lancer(gltf({"sculptV": 3}), scan_de(sc))
rapport(n3 == 0, "marqueur sculptV present : rien n'est fait", n3)
# sans sculpt dans le scan
g4 = gltf()
n4 = lancer(g4, scan_de(partie("arbre", 5, 4, 3, False), box))
rapport(n4 == 0 and [sommets(g4, i) for i in range(3)] == avant and "sculptV" not in g4["asset"]["extras"], "aucun sculpt dans l'OAR : rien ne change", n4)

# ---- mesh illisible : laisse tel quel, le reste est traite
g5 = gltf(indices_cassees=True)
g5["nodes"].append({"name": "arbre2", "mesh": 1, "translation": [60.0, 3.0, -40.0]})
g5["scenes"][0]["nodes"].append(4)
n5 = lancer(g5, scan_de(sc, partie("arbre2", 60, 40, 3, True)))
rapport(n5 == 1 and g5["meshes"][0]["primitives"][0]["attributes"]["TEXCOORD_0"] == 2 and g5["meshes"][1]["primitives"][0]["attributes"]["TEXCOORD_0"] > 2,
        "mesh illisible laisse tel quel, l'autre est retourne", (n5, sortie.getvalue().strip()[:200]))

# ---- le .bin est referme : le dossier se supprime (Windows)
try:
    shutil.rmtree(tmp)
    rapport(True, "le dossier temporaire se supprime (tampons refermes)")
except OSError as e:
    rapport(False, "le dossier temporaire se supprime (tampons refermes)", e)

print("\n%s" % ("TOUS LES CONTROLES PASSENT" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
