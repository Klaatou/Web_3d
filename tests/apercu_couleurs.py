#!/usr/bin/env python3
"""1.16.104 : vue d'ensemble : la couleur d'une pièce est la moyenne de la partie de l'image qu'elle montre, pas de toute l'image (grandes zones noires inutilisées).
Prérequis : pip install pillow. Sans navigateur. Lancer : python tests/apercu_couleurs.py (après python build.py)"""
import importlib.util, io, json, os, shutil, struct, subprocess, sys, tempfile
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from glbfab import B
OUTIL = os.path.join(ICI, "..", "dist", "glb2tiles.py")
RATES = []


def rapport(ok, texte, detail=""):
    print(("[OK]    " if ok else "[ECHEC] ") + texte + ("" if ok else "  -> %s" % (detail,)))
    if not ok:
        RATES.append(texte)


def image(gauche, droite, mode="RGB"):
    im = Image.new(mode, (128, 128), gauche)
    im.paste(droite, (64, 0, 128, 128))
    f = io.BytesIO()
    im.save(f, "PNG")
    return f.getvalue()


CARRE = [(0, 0, 0), (8, 0, 0), (0, 8, 0), (8, 8, 0)]
b = B()
images = [image((0, 0, 0), (220, 220, 220)), image((200, 0, 0), (0, 0, 200)), image((90, 160, 40), (90, 160, 40)), image((0, 0, 0, 0), (0, 200, 0, 255), "RGBA")]
b.j["images"], b.j["textures"], b.j["materials"] = [], [], []
for k, d in enumerate(images):
    b.j["images"].append({"mimeType": "image/png", "bufferView": b.vue(d)})
    b.j["textures"].append({"source": k})


def matiere(tex, facteur=None, tr=None):
    t = {"index": tex}
    if tr:
        t["extensions"] = {"KHR_texture_transform": tr}
    b.j["materials"].append({"pbrMetallicRoughness": {"baseColorTexture": t, **({"baseColorFactor": facteur} if facteur else {})}})
    return len(b.j["materials"]) - 1


def piece(x, mat, u0, u1, verts=CARRE, sans_uv=False):
    m = b.mesh(verts, [0, 1, 2, 2, 1, 3], mat)
    if not sans_uv:
        uv = [(u0, 0.02), (u1, 0.02), (u0, 0.98), (u1, 0.98)]
        b.j["meshes"][m]["primitives"][0]["attributes"]["TEXCOORD_0"] = b.acc(b.vue(b"".join(struct.pack("<2f", *q) for q in uv), 34962), 5126, 4, "VEC2")
    b.noeud("p%d" % x, m, t=(x, 0, 0))
    return m


noir_blanc, rouge_bleu, uni, troue = matiere(0), matiere(1), matiere(2), matiere(3)
moitie, decale = matiere(0, [0.5, 0.5, 0.5, 1]), matiere(0, None, {"offset": [0.5, 0]})
CAS = [("moitié claire d'une image à moitié noire", noir_blanc, 0.55, 0.95, (220, 220, 220)),
       ("moitié noire de la même image", noir_blanc, 0.05, 0.45, (0, 0, 0)),
       ("image répétée loin de 0 (UV de 3,55 à 3,95)", noir_blanc, 3.55, 3.95, (220, 220, 220)),
       ("UV négatives", noir_blanc, -0.45, -0.05, (220, 220, 220)),
       ("bord droit exact de l'image (UV = 1)", noir_blanc, 1.0, 1.0, (220, 220, 220)),
       ("teinte du matériau comprise", moitie, 0.55, 0.95, (162, 162, 162)),
       ("décalage KHR_texture_transform compris", decale, 0.05, 0.45, (220, 220, 220)),
       ("même forme, autre matière : bleu", rouge_bleu, 0.55, 0.95, (0, 0, 200)),
       ("même forme et même matière, autre partie : rouge", rouge_bleu, 0.05, 0.45, (200, 0, 0)),
       ("image entière : moyenne des deux moitiés", rouge_bleu, 0.0, 1.0, (147, 0, 147)),
       ("image unie", uni, 0.1, 0.2, (90, 160, 40)),
       ("partie toute transparente : moyenne de l'image gardée", troue, 0.05, 0.45, (0, 200, 0))]
for k, (_, mat, u0, u1, _) in enumerate(CAS):
    piece(k * 20, mat, u0, u1)
piece(len(CAS) * 20, noir_blanc, 0, 0, sans_uv=True)
CAS.append(("sans UV : moyenne de l'image", None, 0, 0, (163, 163, 163)))
# mêmes tampons de sommets et d'indices, deux matières : la clé d'une primitive ne dit pas sa matière
m0 = b.j["meshes"][0]["primitives"][0]
b.j["meshes"].append({"primitives": [dict(m0, material=rouge_bleu)]})
b.noeud("partage", len(b.j["meshes"]) - 1, t=(len(CAS) * 20, 0, 0))
CAS.append(("mêmes sommets partagés, autre matière", None, 0, 0, (0, 0, 200)))

dos = tempfile.mkdtemp(prefix="apercu_couleurs_")
try:
    src = os.path.join(dos, "R.glb")
    b.ecrire(src)
    env = dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8")
    lus = []
    for tour in range(2):
        r = subprocess.run([sys.executable, OUTIL, src, "--output", dos, "--force", "--nopause", "--ov-images", "0"], stdin=subprocess.DEVNULL, capture_output=True, env=env)
        rapport(r.returncode == 0, "glb2tiles se termine sans erreur (%d)" % (tour + 1), r.stdout[-600:] + r.stderr[-600:])
        lus.append(open(os.path.join(dos, "R.overview.glb"), "rb").read())
    rapport(lus[0] == lus[1], "deux conversions donnent le même fichier")
    d = lus[0]
    n = struct.unpack("<I", d[12:16])[0]
    g, binaire = json.loads(d[20:20 + n]), d[28 + n:]

    def tableau(i, fmt, nb):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        o, pas = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, binaire, o + k * pas) for k in range(nb if nb else a["count"])]
    vues = {}
    formes = next((x for x in g["nodes"] if x.get("name") == "web3d-formes"), None)
    rapport(formes is None, "chaque pièce est écrite à sa place (aucune forme rangée à part)")
    for x in g["nodes"]:
        for p in g["meshes"][x["mesh"]]["primitives"] if "mesh" in x else []:
            for pos, c in zip(tableau(p["attributes"]["POSITION"], "<3f", 0), tableau(p["attributes"]["COLOR_0"], "<4B", 0)):
                vues.setdefault(int(pos[0] + 1) // 20, set()).add(c[:3])

    def srgb(v):
        v /= 255
        return 255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)
    for k, (nom, _, _, _, voulu) in enumerate(CAS):
        c = [tuple(round(srgb(v)) for v in q) for q in vues.get(k, ())]
        rapport(len(c) == 1 and all(abs(a - w) <= 6 for a, w in zip(c[0], voulu)), nom, (c, voulu))
finally:
    shutil.rmtree(dos, ignore_errors=True)
print("\n%s" % ("Tout est bon." if not RATES else "%d échec(s)" % len(RATES)))
sys.exit(1 if RATES else 0)
