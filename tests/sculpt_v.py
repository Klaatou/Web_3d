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
 - le fichier .bin est lu par projection en memoire et refermé (le dossier se supprime sous Windows) ;
 - 1.15.77 : transformation de texture de la face 0 lue dans le TextureEntry (repetitions, decalage, rotation, surcharge de la face 0, autres faces ignorees) ;
   le retournement se fait dans le repere de la texture : rotation 0 -> v retourne (au decalage pres), rotation 90 degres -> u retourne (palmes de PalmIsland) ;
   mesh partage par deux sculpts de transformations differentes, ou TextureEntry illisible : laisse tel quel avec un message ; marque sculptUV.

Lancer : python tests/sculpt_v.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import base64, io, json, math, pathlib, shutil, struct, sys, tempfile, contextlib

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


def partie(nom, x, y, z, sculpt, uvt=T.UVT_NEUTRE):
    import uuid
    u = str(uuid.uuid4())
    return {"uuid": u, "mesh": None, "name": nom, "wpos": [x, y, z], "gpos": [x, y, z], "sculpt": sculpt, "off": None, "rot": None, "uvt": uvt}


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
rapport(g["asset"]["extras"].get("sculptUV") == 1 and "sculptV" not in g["asset"]["extras"], "marqueur asset.extras.sculptUV (1.15.77)", g["asset"]["extras"])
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

# ---- 1.15.77 : transformation de texture de la face
def te(ru, rv, ou, ov, rot16, rot_f0=None, rot_f1=None):
    """TextureEntry : texture, couleur, repetitions, decalages, rotation (uint16), surcharges facultatives de la rotation pour la face 0 ou la face 1"""
    d = bytes(16) + b"\x00" + bytes(4) + b"\x00" + struct.pack("<f", ru) + b"\x00" + struct.pack("<f", rv) + b"\x00"
    d += struct.pack("<h", int(ou * 32767)) + b"\x00" + struct.pack("<h", int(ov * 32767)) + b"\x00" + struct.pack("<H", rot16)
    if rot_f1 is not None:
        d += b"\x02" + struct.pack("<H", rot_f1)
    if rot_f0 is not None:
        d += b"\x01" + struct.pack("<H", rot_f0)
    d += b"\x00"
    return base64.b64encode(d).decode()


t = T.te_uv_face0(te(2, 3, 0.25, -0.5, 0))
rapport(t and abs(t[0] - 2) < 1e-6 and abs(t[1] - 3) < 1e-6 and abs(t[2] - 0.25) < 1e-4 and abs(t[3] + 0.5) < 1e-4 and t[4] == 0, "TextureEntry : repetitions et decalages lus", t)
t = T.te_uv_face0(te(1, 1, 0, 0, 0, rot_f0=8192))
rapport(t and abs(t[4] - math.pi / 2) < 1e-6, "TextureEntry : rotation surchargee pour la face 0 (90 degres)", t)
t = T.te_uv_face0(te(1, 1, 0, 0, 8192, rot_f1=0))
rapport(t and abs(t[4] - math.pi / 2) < 1e-6, "TextureEntry : surcharge d'une autre face ignoree", t)
rapport(T.te_uv_face0("!!!") is None and T.te_uv_face0(base64.b64encode(bytes(20)).decode()) is None, "TextureEntry illisible ou tronque : None")
p = T.parse_object(xml_partie(3).replace(b"<SculptType>", b"<TextureEntry>" + te(8, 1, 0, 0, 8192).encode() + b"</TextureEntry><SculptType>"))[0]
rapport(p["uvt"] and abs(p["uvt"][0] - 8) < 1e-6 and abs(p["uvt"][4] - math.pi / 2) < 1e-6, "parse_object : uvt d'un sculpt", p["uvt"])
rapport(T.parse_object(xml_partie(3))[0]["uvt"] == T.UVT_NEUTRE and T.parse_object(xml_partie(0, "false"))[0]["uvt"] is None, "parse_object : sculpt sans TextureEntry -> neutre ; prim ordinaire -> None")


def proche(a, b):
    return all(abs(x - y) < 1e-6 for x, y in zip(sum(a, []), sum(b, [])))


a, c = T.sculpt_uv_matrice((1, 1, 0, 0, 0))
rapport(proche(a, [[1, 0], [0, -1]]) and c == (0.5, 0.5), "matrice : sans rotation, v retourne", (a, c))
a, c = T.sculpt_uv_matrice((8, 1, 0.1, 0.2, math.pi / 2))
rapport(proche(a, [[-1, 0], [0, 1]]) and abs(c[0] - 0.6) < 1e-9 and abs(c[1] - 0.7) < 1e-9, "matrice : palme de PalmIsland (repeatU 8, rotation 90 degres) : u retourne", (a, c))
a, _ = T.sculpt_uv_matrice((1, 1, 0, 0, 3 * math.pi / 2))
rapport(proche(a, [[-1, 0], [0, 1]]), "matrice : rotation 270 degres : u retourne", a)
try:
    T.sculpt_uv_matrice((0, 1, 0, 0, 0))
    rapport(False, "matrice : repetition nulle refusee")
except ValueError:
    rapport(True, "matrice : repetition nulle refusee")

g6 = gltf()
n6 = lancer(g6, scan_de(partie("arbre", 5, 4, 3, True, (1, 1, 0, 0, math.pi / 2))))
ap6 = sommets(g6, 0)
rapport(n6 == 1 and all(abs(x[2][0] - (1.0 - y[2][0])) < 1e-6 and abs(x[2][1] - y[2][1]) < 1e-6 for x, y in zip(ap6, avant[0])),
        "texture tournee de 90 degres : u retourne, v inchange", [(x[2], y[2]) for x, y in zip(ap6, avant[0])][:2])
g7 = gltf()
n7 = lancer(g7, scan_de(partie("arbre", 5, 4, 3, True, (1, 1, 0, 0.2, 0))))
rapport(n7 == 1 and all(abs(x[2][1] - (0.6 - y[2][1])) < 1e-4 for x, y in zip(sommets(g7, 0), avant[0])),
        "decalage V 0,2 : v -> 0,6 - v (1.15.236 : convoar ecrit V = 1 - v apres la transformation, le decalage compte dans l'autre sens ; avant : 1,4 - v)")
g8 = gltf()
n8 = lancer(g8, scan_de(partie("melange_s", 80, 4, 3, True), partie("melange_o", 90, 4, 3, True, (1, 1, 0, 0, math.pi / 2))))
rapport(n8 == 0 and sommets(g8, 2) == avant[2] and "transformation de texture" in sortie.getvalue(), "mesh partage par deux sculpts de transformations differentes : laisse tel quel, message",
        (n8, sortie.getvalue().strip()[:200]))
g9 = gltf()
n9 = lancer(g9, scan_de(partie("arbre", 5, 4, 3, True, None)))
rapport(n9 == 0 and sommets(g9, 0) == avant[0] and "transformation de texture" in sortie.getvalue(), "TextureEntry illisible : laisse tel quel, message", (n9, sortie.getvalue().strip()[:200]))
rapport(lancer(gltf({"sculptUV": 2}), scan_de(sc)) == 0, "marqueur sculptUV present : rien n'est fait")

# ---- le .bin est referme : le dossier se supprime (Windows)
try:
    shutil.rmtree(tmp)
    rapport(True, "le dossier temporaire se supprime (tampons refermes)")
except OSError as e:
    rapport(False, "le dossier temporaire se supprime (tampons refermes)", e)

print("\n%s" % ("TOUS LES CONTROLES PASSENT" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
