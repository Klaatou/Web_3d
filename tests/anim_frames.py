#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Animations de texture par vignettes (1.15.221), hors navigateur et sans convoar : texanim_partie, uv_te_inverse, anim_choisir et anim_frames de
tools/oar2glb.py, sur un GLB et une planche JPEG 2000 fabriques ici. Pillow (avec JPEG 2000) est necessaire : sans lui, les cas de texture sont sautes.

  python .\\tests\\anim_frames.py
"""
import base64, importlib.util, io, json, math, pathlib, struct, sys, tempfile
import xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parent.parent
NB = 0


def rapport(ok, msg, detail=""):
    global NB
    print(("[OK]    " if ok else "[ECHEC] ") + msg + ("" if ok else "  " + str(detail)))
    if not ok:
        NB += 1


spec = importlib.util.spec_from_file_location("oar2glb_test", str(ROOT / "tools" / "oar2glb.py"))
M = importlib.util.module_from_spec(spec)
sys.modules["oar2glb_test"] = M
spec.loader.exec_module(M)


def ta(flags, face, sx, sy, debut, longueur, cadence):
    el = ET.Element("SceneObjectPart")
    ET.SubElement(el, "TextureAnimation").text = base64.b64encode(bytes([flags, face, sx, sy]) + struct.pack("<3f", debut, longueur, cadence)).decode()
    return M.texanim_partie(el)


# ---- lecture de <TextureAnimation>
a = ta(3, 255, 4, 4, 0, 0, 20)
rapport(a == {"mode": "frames", "face": 255, "sx": 4, "sy": 4, "frames": list(range(16)), "seq": list(range(16)), "rate": 20.0, "flags": 3}, "4x4, longueur 0 : les 16 vignettes", a)
a = ta(3, 0, 4, 4, 0, 15, 8)
rapport(a is not None and a["frames"] == list(range(15)) and a["face"] == 0, "longueur 15 : 15 vignettes, face 0", a)
a = ta(3, 255, 4, 4, 5, 3, 8)
rapport(a is not None and a["frames"] == [5, 6, 7] and a["seq"] == [5, 6, 7], "debut 5, longueur 3", a)
a = ta(3, 255, 4, 4, 14, 4, 8)
rapport(a is not None and a["seq"] == [14, 15, 0, 1] and a["frames"] == [0, 1, 14, 15], "debut 14, longueur 4 : la suite repart a 0", a)
a = ta(3, 255, 4, 4, 6, 0, 0)
rapport(a is not None and a["frames"] == [6], "cadence 0 : la vignette de depart seule", a)
rapport(ta(0, 255, 4, 4, 0, 0, 20) is None, "animation eteinte : rien")
rapport(ta(3, 255, 1, 1, 0, 0, 20) is None, "1x1 : rien")
def _defile(r, flags):      # 1.15.241 : un defilement garde aussi ses parametres complets (anim_continue)
    return bool(r) and r["mode"] == "scroll" and r["face"] == 255 and r["flags"] == flags and (r["sx"], r["sy"]) == (1, 1) and r["cadence"] == 10


rapport(_defile(ta(19, 255, 1, 1, 0, 0, 10), 19), "SMOOTH : defilement")
rapport(_defile(ta(35, 255, 1, 1, 0, 0, 10), 35), "ROTATE : defilement")
rapport(M.texanim_partie(ET.Element("SceneObjectPart")) is None, "sans animation : rien")

# ---- transformation de texture : l'inverse annule la transformation de la face
def avant(t, uv):
    ru, rv, ou, ov, rot = t
    co, si = math.cos(rot), math.sin(rot)
    x, y = uv[0] - 0.5, uv[1] - 0.5
    # repere glTF (V = 1 - v ecrit par convoar apres la transformation d'OpenSim) : decalage vertical et rotation de sens contraire (1.15.228)
    return ((co * ru * x - si * ru * y) + 0.5 + ou, (si * rv * x + co * rv * y) + 0.5 - ov)


# releve sur une region reelle (Green Valley, convoar) : bougie, repetition 0,36, decalage (-0,125, 0,125) : les UV de sortie occupaient V -0,694..0,306 avant la correction
A, c = M.uv_te_inverse((0.36, 0.36, -0.125, 0.125, 0.0))
vc = 0.5 - 0.125            # centre V que convoar ecrit pour cette face (loi relevee : 0,5 - decalage vertical)
rapport(abs((vc - c[1]) * A[1][1] + 0.5 - 0.5) < 1e-9, "bougie reelle (decalage vertical 0,125) : le centre V d'une face retombe au centre 0,5 (avant : -0,194)")
for t in [(0.5, 0.2, 0.0, 0.0, 0.0), (2.15, 2.6, -0.575, -0.8, 0.0), (0.1587, 0.1587, 0.375, 0.125, 0.0), (1.7, 0.85, 0.3, -0.2, 0.7)]:
    A, c = M.uv_te_inverse(t)
    pire = 0
    for uv in [(0, 0), (1, 0), (0, 1), (1, 1), (0.3, 0.8)]:
        w = avant(t, uv)
        r = (A[0][0] * (w[0] - c[0]) + A[0][1] * (w[1] - c[1]) + 0.5, A[1][0] * (w[0] - c[0]) + A[1][1] * (w[1] - c[1]) + 0.5)
        pire = max(pire, abs(r[0] - uv[0]), abs(r[1] - uv[1]))
    rapport(pire < 1e-5, "inverse de la transformation %s" % (t,), pire)
try:
    M.uv_te_inverse((0.0, 1.0, 0.0, 0.0, 0.0))
    rapport(False, "repetition 0 refusee")
except ValueError:
    rapport(True, "repetition 0 refusee")
rapport(M.anim_te_neutre(M.UVT_NEUTRE) and not M.anim_te_neutre((0.5, 1, 0, 0, 0)), "transformation neutre reconnue")

try:
    from PIL import Image
    Image.new("RGBA", (4, 4)).save(io.BytesIO(), "JPEG2000")
except Exception as e:
    print("Pillow (JPEG 2000) absent : cas de texture sautes (%s)" % e)
    print("\nRESULTAT : " + ("tout est passe" if not NB else "%d echec(s)" % NB))
    sys.exit(1 if NB else 0)

# ---- planche 4x4 de 32 px : chaque vignette porte un carre rouge de cote croissant, sauf la 9 (la plus grande, verte)
SX = SY = 4
CEL = 32


def planche(alpha=True):
    im = Image.new("RGBA" if alpha else "RGB", (SX * CEL, SY * CEL), (0, 0, 0, 0) if alpha else (0, 0, 0))
    for f in range(SX * SY):
        cote = 4 + f if f != 9 else 30
        col = (255, 0, 0, 255) if f != 9 else (0, 255, 0, 255)
        x0, y0 = f % SX * CEL, f // SX * CEL
        for y in range(y0 + 1, y0 + 1 + cote):
            for x in range(x0 + 1, x0 + 1 + cote):
                im.putpixel((x, y), col if alpha else col[:3])
    return im


def jp2(im):
    b = io.BytesIO()
    im.save(b, "JPEG2000")
    return b.getvalue()


im, n = M.anim_choisir(planche(), SX, SY, list(range(16)))
rapport(n == 9 and im.size == (CEL, CEL), "vignette la plus remplie (transparence) : la 9", (n, im.size))
im, n = M.anim_choisir(planche(), SX, SY, [0, 1, 2])
rapport(n == 2, "limitee aux vignettes jouees : la plus remplie des trois", n)
im, n = M.anim_choisir(planche(False), SX, SY, list(range(16)))
rapport(n in range(16), "planche opaque : une vignette (la plus proche de la moyenne)", n)

# ---- GLB : un noeud (nom = UUID de la partie) a deux faces ; un meme maillage sert a un second noeud
UP, UT, UINV = "11111111-2222-3333-4444-555555555555", "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "00000000-0000-2222-3333-100000001007"
QUAD = [(-0.5, 0.0, -0.5), (0.5, 0.0, -0.5), (0.5, 0.0, 0.5), (-0.5, 0.0, 0.5)]
UV_FACE = [(0.25, 0.4), (0.75, 0.4), (0.75, 0.6), (0.25, 0.6)]          # face avec repeat 0,5 x 0,2 : couvre (0.25..0.75, 0.4..0.6)


def fabrique(deux_noeuds=False):
    blob = bytearray()
    bv, acc = [], []

    def ajoute(data, cible, ctype, typ, count):
        while len(blob) % 4:
            blob.append(0)
        bv.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": cible})
        blob.extend(data)
        acc.append({"bufferView": len(bv) - 1, "componentType": ctype, "count": count, "type": typ})
        return len(acc) - 1
    prims = []
    for f in range(2):
        p = ajoute(b"".join(struct.pack("<3f", *v) for v in QUAD), 34962, 5126, "VEC3", 4)
        acc[p].update(min=[min(v[k] for v in QUAD) for k in range(3)], max=[max(v[k] for v in QUAD) for k in range(3)])       # exige par la spec glTF
        t = ajoute(b"".join(struct.pack("<2f", *v) for v in UV_FACE), 34962, 5126, "VEC2", 4)
        i = ajoute(struct.pack("<6H", 0, 1, 2, 0, 2, 3), 34963, 5123, "SCALAR", 6)
        prims.append({"attributes": {"POSITION": p, "TEXCOORD_0": t}, "indices": i, "material": f})
    # face 0 : texture invisible (image 1) ; face 1 : la planche (image 0), emissive sur la meme texture
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0] + ([1] if deux_noeuds else [])}],
         "nodes": [{"name": UP, "mesh": 0, "translation": [1.0, 2.0, -3.0]}] + ([{"name": "autre", "mesh": 0, "translation": [1.0, 2.0, -3.0]}] if deux_noeuds else []),
         "meshes": [{"name": "m", "primitives": prims}], "accessors": acc, "bufferViews": bv,
         "materials": [{"name": "invisible", "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}}},
                       {"name": "planche", "alphaMode": "BLEND", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "emissiveTexture": {"index": 0}}],
         "samplers": [{"wrapS": 10497, "wrapT": 10497}],
         "textures": [{"sampler": 0, "source": 0}, {"sampler": 0, "source": 1}],
         "images": [{"uri": "x.png"}, {"uri": "y.png"}],
         "buffers": [{"byteLength": len(blob), "uri": "data:application/octet-stream;base64," + base64.b64encode(bytes(blob)).decode()}]}
    # face 0 = invisible, face 1 = planche : on echange les materiaux pour que la face 1 porte la planche
    g["meshes"][0]["primitives"][0]["material"] = 0
    g["meshes"][0]["primitives"][1]["material"] = 1
    return g


def scan_de(anim, face_tex, te64="", nom_extra=None):
    part = {"uuid": UP, "name": "Primitive", "gpos": [1.0, 3.0, 2.0], "wpos": [1.0, 3.0, 2.0], "mesh": None, "texanim": anim, "texfaces": face_tex, "te64": te64, "nfaces": None}
    return {"groups": [{"file": "x.xml", "parts": [part]}]}


def uvs(g, pr):
    T = M._Tampons(g, ".")
    try:
        return T.lire(pr["attributes"]["TEXCOORD_0"], "<2f")
    finally:
        T.fermer()


tfaces = {0: UINV, 1: UT}
tex = {UT: jp2(planche())}
anim = {"mode": "frames", "face": 255, "sx": SX, "sy": SY, "frames": list(range(16)), "seq": list(range(16)), "rate": 20.0, "flags": 3}
orig = M.te_uv_face

# 1. transformation neutre : materiau et texture changent, UV intacts
g = fabrique()
nmat = len(g["materials"])
r = M.anim_frames(g, ".", scan_de(anim, tfaces), "inutile.oar", textures=tex)
pr = g["meshes"][g["nodes"][0]["mesh"]]["primitives"]
mat1 = g["materials"][pr[1]["material"]]
ti = mat1["pbrMetallicRoughness"]["baseColorTexture"]["index"]
rapport(r == 1 and len(g["materials"]) == nmat + 1, "1 prim traitee, 1 materiau ajoute", (r, len(g["materials"])))
rapport(ti not in (0, 1) and mat1["emissiveTexture"]["index"] == ti, "la face 1 porte la nouvelle texture (couleur et emission)", mat1)
rapport(g["materials"][pr[0]["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"] == 1, "la face 0 (texture invisible) est intacte")
img = g["images"][g["textures"][ti]["source"]]
png = None
try:
    bvw = g["bufferViews"][img["bufferView"]]
    png = Image.open(io.BytesIO(base64.b64decode(g["buffers"][bvw["buffer"]]["uri"].split(",", 1)[1])[bvw["byteOffset"]:bvw["byteOffset"] + bvw["byteLength"]]))
except Exception as e:
    png = e
rapport(isinstance(png, Image.Image) and png.size == (CEL, CEL) and png.convert("RGBA").getpixel((15, 15)) == (0, 255, 0, 255), "la texture est la vignette 9 (verte), a taille native", getattr(png, "size", png))
rapport(g["textures"][ti]["sampler"] != 0 and g["samplers"][g["textures"][ti]["sampler"]]["wrapS"] == 33071, "echantillonneur : bord etire (pas de repetition)")
rapport([round(x, 4) for p in uvs(g, pr[1]) for x in p] == [round(x, 4) for p in UV_FACE for x in p], "UV intacts quand la transformation est neutre")
rapport("animFrame" in g["asset"].get("extras", {}), "marque animFrame posee")
rapport(M.anim_frames(g, ".", scan_de(anim, tfaces), "inutile.oar", textures=tex) == 0 and len(g["materials"]) == nmat + 1, "deuxieme passage : rien (idempotent)")

# 2. transformation de texture non neutre : UV remis a 0..1
g = fabrique()
M.te_uv_face = lambda b64, face=0: (0.5, 0.2, 0.0, 0.0, 0.0)
try:
    r = M.anim_frames(g, ".", scan_de(anim, tfaces, te64="AAAA"), "inutile.oar", textures=tex)
finally:
    M.te_uv_face = orig
pr = g["meshes"][g["nodes"][0]["mesh"]]["primitives"]
u1 = uvs(g, pr[1])
ecart = max(abs(a - b) for p, q in zip(u1, [(0, 0), (1, 0), (1, 1), (0, 1)]) for a, b in zip(p, q))
rapport(r == 1 and ecart < 1e-5, "UV remis a 0..1 par l'inverse de la transformation de la face", (r, u1))
u0 = uvs(g, pr[0])
rapport([round(x, 4) for p in u0 for x in p] == [round(x, 4) for p in UV_FACE for x in p], "face 0 (non animee) : UV intacts")

# 3. animation sur une seule face : l'autre n'est pas touchee
g = fabrique()
a0 = dict(anim, face=0)
r = M.anim_frames(g, ".", scan_de(a0, tfaces), "inutile.oar", textures=tex)
rapport(r == 0 and len(g["materials"]) == 2, "animation de la face 0 seule : la face 1 (planche) n'est pas touchee", (r, len(g["materials"])))

# 4. defilement sur la meme planche : recoit la meme vignette ; defilement sur une autre texture : rien
g = fabrique()
sc = scan_de({"mode": "scroll", "face": 255}, tfaces)
p2 = dict(sc["groups"][0]["parts"][0])
p2.update(uuid="99999999-8888-7777-6666-555555555555", texanim=anim)
sc["groups"][0]["parts"].append(p2)
r = M.anim_frames(g, ".", sc, "inutile.oar", textures=tex)
rapport(r == 1, "defilement sur une planche rejouee par une animation : traite", r)
g = fabrique()
r = M.anim_frames(g, ".", scan_de({"mode": "scroll", "face": 255}, tfaces), "inutile.oar", textures=tex)
rapport(r == 0 and len(g["materials"]) == 2, "defilement seul (eau, papillons) : intact", r)

# 5. maillage partage par deux noeuds de la meme partie : un seul plan, pas d'erreur ; texture absente de l'OAR : intact
g = fabrique(deux_noeuds=True)
r = M.anim_frames(g, ".", scan_de(anim, tfaces), "inutile.oar", textures=tex)
rapport(r == 1, "noeud a maillage partage : traite sans erreur", r)
g = fabrique()
r = M.anim_frames(g, ".", scan_de(anim, tfaces), "inutile.oar", textures={})
rapport(r == 0 and len(g["materials"]) == 2 and "animFrame" not in (g["asset"].get("extras") or {}), "texture absente de l'OAR : GLB intact", r)

# 6. mode jouer (--anim-play) : la planche entiere et extras.texAnim ; une seule vignette ou cadence 0 : reste fixe
g = fabrique()
M.te_uv_face = lambda b64, face=0: (0.5, 0.2, 0.0, 0.0, 0.0)
try:
    r = M.anim_frames(g, ".", scan_de(dict(anim, flags=7), tfaces, te64="AAAA"), "inutile.oar", textures=tex, jouer=True)
finally:
    M.te_uv_face = orig
pr = g["meshes"][g["nodes"][0]["mesh"]]["primitives"]
mat1 = g["materials"][pr[1]["material"]]
ta_ = (mat1.get("extras") or {}).get("texAnim")
ti = mat1["pbrMetallicRoughness"]["baseColorTexture"]["index"]
img = g["images"][g["textures"][ti]["source"]]
bvw = g["bufferViews"][img["bufferView"]]
png = Image.open(io.BytesIO(base64.b64decode(g["buffers"][bvw["buffer"]]["uri"].split(",", 1)[1])[bvw["byteOffset"]:bvw["byteOffset"] + bvw["byteLength"]]))
rapport(r == 1 and png.size == (SX * CEL, SY * CEL), "jouer : la planche entiere est gardee", (r, png.size))
rapport(ta_ is not None and ta_["sx"] == 4 and ta_["sy"] == 4 and ta_["seq"] == list(range(16)) and ta_["rate"] == 20.0 and ta_["rest"] == 9, "jouer : extras.texAnim (grille, suite, cadence, vignette de repos 9)", ta_)
rapport(ta_ is not None and ta_["loop"] is True and ta_["reverse"] is True and ta_["pingpong"] is False, "jouer : drapeaux boucle / inverse / aller-retour", ta_)
rapport(g["asset"]["extras"].get("animPlay") == 1 and "extras" not in g["materials"][pr[0]["material"]], "jouer : marque animPlay, face invisible sans extras")
u1 = uvs(g, pr[1])
rapport(max(abs(a - b) for p, q in zip(u1, [(0, 0), (1, 0), (1, 1), (0, 1)]) for a, b in zip(p, q)) < 1e-5, "jouer : UV remis a 0..1")
g = fabrique()
r = M.anim_frames(g, ".", scan_de(dict(anim, rate=0.0, seq=[3], frames=[3]), tfaces), "inutile.oar", textures=tex, jouer=True)
mat1 = g["materials"][g["meshes"][g["nodes"][0]["mesh"]]["primitives"][1]["material"]]
rapport(r == 1 and "extras" not in mat1, "jouer, cadence 0 : vignette fixe, sans extras", mat1.get("extras"))

# 8. nom de noeud qui ne colle pas exactement (convoar garde l'espace finale de « Fire Prim ») : retrouve ; nom sans rapport ou noeud trop loin : pas de fausse correspondance
def avec_nom(nom, translation=None):
    g = fabrique()
    g["nodes"][0]["name"] = nom
    if translation:
        g["nodes"][0]["translation"] = translation
    return M.anim_frames(g, ".", scan_de(anim, tfaces), "inutile.oar", textures=tex)


rapport(avec_nom("Primitive ") == 1, "nom avec une espace finale : retrouve")
rapport(avec_nom("  PRIMITIVE  ") == 1, "casse et espaces : retrouve")
rapport(avec_nom("Primitive w LITE Smoke") == 1, "nom plus long qui commence par celui de la prim, a la meme place : retrouve (rattrapage)")
rapport(avec_nom("autre chose") == 0, "nom sans rapport : pas de fausse correspondance")
rapport(avec_nom("Primitive", [30.0, 2.0, -3.0]) == 0, "meme nom mais trop loin : pas de rattrapage")

# 7. option : --no-anim-frame existe et l'aide est traduite
src = (ROOT / "tools" / "oar2glb.py").read_text(encoding="utf-8")
rapport('"--no-anim-frame"' in src and "if not a.sans_anim:" in src and "jouer=a.anim_jouer" in src, "options --no-anim-frame et --anim-play branchees dans main()")

print("\nRESULTAT : " + ("tout est passe" if not NB else "%d echec(s)" % NB))
sys.exit(1 if NB else 0)
