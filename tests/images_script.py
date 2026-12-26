#!/usr/bin/env python3
"""Tests 1.16.36 : objets de l'OAR dont un script change l'image (NOM.slides.json et NOM.slides/).

 1. oar2glb.images_json : minuterie, clic, tirage au sort, menu et ses pages, bouton « suivant », deux boutons (suivante, precedente), deux faces ; laisses : bougie, distributeur, sol a menu, script illisible ;
 2. OAR complet, --slides-only : fichier et images (JPEG, PNG si transparence, 1 024 pixels au plus), image absente sortie de la suite, anciens fichiers retires ;
 2 bis. 1.16.37 : tapis photographie sur fond blanc : marge transparente ; ecran, feuille, tapis clair et image sans marge : intacts ;
 3. page : image suivante au clic, precedente, partagee avec l'autre visiteur et l'arrivant ; defilement a l'horloge, le meme pour tous ; matiere d'un voisin intacte ; une seule face ; case de Reglages ;
 4. fusion, tuiles, tuiles compressees (si gltfpack est la), page autonome.
Non teste : Windows, Edge, carte graphique, conversion complete par convoar. Lancer : python tests/images_script.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, shutil, struct, subprocess, sys, tarfile, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page
from glbfab import png
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb
from PIL import Image, ImageDraw

S = {"clic": "integer i; default { touch_start(integer n) { if (llDetectedKey(0) == llGetOwner()) { i = i + 1; if (i >= llGetInventoryNumber(INVENTORY_TEXTURE)) i = 0; llSetTexture(llGetInventoryName(INVENTORY_TEXTURE, i), ALL_SIDES); } } }",
     "temps": "integer i; default { state_entry() { llSetTimerEvent(2.0); } timer() { i = (i + 1) % llGetInventoryNumber(INVENTORY_TEXTURE); llSetTexture(llGetInventoryName(INVENTORY_TEXTURE, i), 1); } }",
     "sort": "default { state_entry() { llSetTimerEvent(30.0); } timer() { llSetTexture(llGetInventoryName(INVENTORY_TEXTURE, (integer)llFrand(llGetInventoryNumber(INVENTORY_TEXTURE))), 0); } }",
     "menu": """integer c = -77; integer p; list noms(integer a) { list l; integer k; for (k = a; k < a + 2; k++) l += llGetInventoryName(INVENTORY_TEXTURE, k); return l; }
        default { state_entry() { llListen(c, "", "", ""); } touch_start(integer n) { p = 0; llDialog(llDetectedKey(0), "?", noms(0) + [">>"], c); }
        listen(integer x, string n, key k, string m) { if (m == ">>") { p += 2; llDialog(k, "?", noms(p) + ["<<"], c); } else if (m == "<<") llDialog(k, "?", noms(0) + [">>"], c); else llSetTexture(m, ALL_SIDES); } }""",
     "suivant": """integer i; default { state_entry() { llListen(5, "", "", ""); } touch_start(integer n) { llDialog(llDetectedKey(0), "?", ["Prev", "Next"], 5); }
        listen(integer x, string n, key k, string m) { integer z = llGetInventoryNumber(INVENTORY_TEXTURE); if (m == "Next") i = (i + 1) % z; else i = (i + z - 1) % z; llSetTexture(llGetInventoryName(INVENTORY_TEXTURE, i), 2); } }""",
     "projo": """integer i; default { touch_start(integer n) { string b = llGetLinkName(llDetectedLinkNumber(0)); integer z = llGetInventoryNumber(INVENTORY_TEXTURE);
        if (b == "suivante" && i < z - 1) i++; else if (b == "precedente" && i > 0) i--; else return; llSetLinkTexture(2, llGetInventoryName(INVENTORY_TEXTURE, i), 0); } }""",
     "bougie": 'default { touch_start(integer n) { llSetTexture("a", ALL_SIDES); } }',
     "vendeur": "integer i; default { touch_start(integer n) { i = (i + 1) % 3; llSetTexture(llGetInventoryName(INVENTORY_TEXTURE, i), 1); llGiveInventory(llDetectedKey(0), \"x\"); } }",
     "faux": "default { touch_start(integer n) { llSetTexture( { }", "deux": """integer i; default { state_entry() { llSetTimerEvent(10); } timer() { llSetLinkPrimitiveParamsFast(LINK_THIS, [PRIM_TEXTURE, 1, llGetInventoryName(INVENTORY_TEXTURE, i), <1,1,0>, <0,0,0>, 0.0]);
        i = (i + 1) % 3; llSetLinkPrimitiveParamsFast(LINK_THIS, [PRIM_TEXTURE, 2, llGetInventoryName(INVENTORY_TEXTURE, i), <1,1,0>, <0,0,0>, 0.0]); } }"""}
IMG = {n: "%08x-0000-4000-8000-000000000000" % (0xa0 + k) for k, n in enumerate("abcd")}


def part(k, *scr, nom="Objet", imgs="abcd", off=(0, 0, 0), scale=(1, 1, 1), repos=None, **x):
    inv = [(n, IMG[n], 0) for n in reversed(imgs)] + [(s, s, 10) for s in scr]
    return dict({"uuid": "u%d" % k, "name": nom, "desc": "", "gpos": [100, 100, 22], "off": list(off), "wpos": [100 + off[0], 100 + off[1], 22 + off[2]], "rot": None, "scale": list(scale), "inv": inv, "invisible": False,
                 "texfaces": {None: repos or IMG["a"]}, "nfaces": 6, "te64": ""}, **x)


def test_script():
    print("--- 1. scripts"); L = {v: k for k, v in IMG.items()}

    def joue(*parts):
        j, b = oar2glb.images_json({"scripts": S, "notes": {}, "groups": [{"parts": list(parts)}]}, (256.0, 256.0), 1e4)
        return [(f.get("every"), f.get("random"), ["%s:%s" % ((x.get("f") or ["*"])[0], "".join(L.get(u, "-") for u in x["img"])) for x in f["on"]], f) for f in j], b
    j, _ = joue(part(0, "clic")); rapport([x[:3] for x in j] == [(None, None, ["*:-bcd"])] and j[0][3]["tap"] == [{"n": "Objet", "p": [100.0, 22.0, -100.0]}], "au clic, reserve au proprietaire : la suite, celle de l'OAR en tete", j)
    j, _ = joue(part(0, "clic", repos=IMG["c"])); rapport(j[0][2] == ["*:-dab"], "l'image de l'OAR est au milieu : la suite tourne", j)
    j, _ = joue(part(0, "clic", repos="ffffffff-0000-4000-8000-000000000000")); rapport(j[0][2] == ["*:-bcda"], "l'image de l'OAR n'est pas dans la suite : elle s'ajoute en tete", j)
    j, _ = joue(part(0, "temps")); rapport(len(j) == 1 and j[0][0] == 2.0 and sorted(j[0][2][0][2:]) == sorted("-bcd") and j[0][2][0][:2] == "1:" and "tap" not in j[0][3] and j[0][3]["on"][0]["nf"] == 6, "minuterie : duree, ordre, une face", j)
    j, _ = joue(part(0, "sort")); rapport(j and j[0][:3] == (30.0, True, ["0:-bcd"]), "tirage au sort : toutes les images", j)
    j, _ = joue(part(0, "menu")); rapport(j and sorted(j[0][2][0][2:]) == sorted("-bcd") and j[0][0] is None, "menu a deux pages : toutes ses images", j)
    j, _ = joue(part(0, "suivant")); rapport(j and j[0][2] in (["2:-bcd"], ["2:-dcb"]), "menu suivant / precedent : la suite entiere", j)
    j, _ = joue(part(0, "deux", imgs="abc")); rapport(j and j[0][0] == 10.0 and [x[0] for x in j[0][2]] == ["1", "2"] and len(j[0][2][0]) == 5, "deux faces ensemble", j)
    j, _ = joue(part(0, "projo", nom="base"), part(1, nom="toile", off=(0, 0, 2)), part(2, nom="suivante", off=(1, 0, 0)), part(3, nom="precedente", off=(-1, 0, 0)))
    f = j and j[0][3]; rapport(f and j[0][2] == ["0:-bcd"] and [t["n"] for t in f["tap"]] == ["suivante"] and [t["n"] for t in f.get("back", [])] == ["precedente"] and f["on"][0]["n"] == "toile", "deux boutons : suivante et precedente", j)
    j, b = joue(part(0, "bougie")); rapport(not j, "bougie : rien", j)
    j, b = joue(part(0, "vendeur")); rapport(not j and not b["illisibles"], "distributeur : rien", (j, b))
    j, b = joue(part(0, "menu", scale=(15, 15, 0.5))); rapport(not j and b["sols"] == 1, "carre d'herbe a menu : laisse", (j, b)); j, b = joue(part(0, "clic", scale=(15, 15, 0.5))); rapport(len(j) == 1, "piste de danse au clic : reprise", j)
    j, b = joue(part(0, "faux", nom="Casse")); rapport(not j and b["illisibles"] == 1 and b["noms"] == ["Casse"], "script illisible : compte et nomme", (j, b))
    j, _ = joue(part(0, "clic", invisible=True)); rapport(not j, "partie invisible : rien", j)
    d = uuid_te([IMG["a"], IMG["a"], IMG["b"]]); rapport(oar2glb._te_groupes(d, 3) == [0, 0, 1], "faces de meme aspect", oar2glb._te_groupes(d, 3))


def uuid_te(faces):
    import uuid
    b = lambda u: uuid.UUID(u).bytes
    o = b(faces[0]) + b"".join(bytes([1 << k]) + b(u) for k, u in enumerate(faces) if u != faces[0]) + b"\0"
    for v in (b"\0" * 4, struct.pack("<f", 1), struct.pack("<f", 1), b"\0\0", b"\0\0", b"\0\0", b"\0", b"\0", b"\0"): o += v + b"\0"
    return base64.b64encode(o).decode()


OBJ = [("Tapis", "clic", "abcd", (100, 100, 10.6), 1), ("Ecran", "temps", "abc", (106, 100, 10.6), 2), ("Voisin", None, "", (112, 100, 10.6), 1), ("Panneau", "clic", "ab", (118, 100, 10.6), 1)]      # Panneau : boite, jamais decoupee


def oar(path, objets=OBJ):
    def xml(k, nom, scr, imgs, pos):
        v = lambda t, a, c="XYZ": "<%s>%s</%s>" % (t, "".join("<%s>%s</%s>" % (x, y, x) for x, y in zip(c, a)), t)
        it = "".join("<TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><Name>%s</Name><Type>%d</Type></TaskInventoryItem>" % x for x in [(IMG[n], n, 0) for n in imgs] + ([("5c%06x-0000-4000-8000-000000000000" % list(S).index(scr), "s", 10)] if scr else []))
        return ("<SceneObjectGroup><RootPart><SceneObjectPart><UUID><Guid>%08x-1111-4000-8000-000000000000</Guid></UUID><Name>%s</Name>%s%s%s%s<Shape><SculptType>0</SculptType><TextureEntry>%s</TextureEntry></Shape><TaskInventory>%s</TaskInventory>"
                "</SceneObjectPart></RootPart><OtherParts/></SceneObjectGroup>") % (k + 1, nom, v("GroupPosition", pos), v("OffsetPosition", (0, 0, 0)), v("RotationOffset", (0, 0, 0, 1), "XYZW"), v("Scale", (2, 2, 1.2)), uuid_te([IMG["a"]]), it)
    with tarfile.open(path, "w:gz") as t:
        def add(n, d):
            ti = tarfile.TarInfo(n); ti.size = len(d); t.addfile(ti, io.BytesIO(d))
        add("archive.xml", b"<archive><region_info><size_in_meters>256,256</size_in_meters></region_info></archive>")
        for k, (n, s, i, p, _) in enumerate(objets): add("objects/o%d.xml" % k, xml(k, n, s, i, p).encode())
        for k, (n, s) in enumerate(S.items()): add("assets/5c%06x-0000-4000-8000-000000000000_script.lsl" % k, s.encode())
        for n, im in (("a", Image.new("RGB", (64, 64), (200, 0, 0))), ("b", Image.new("RGB", (2048, 1024), (0, 200, 0))), ("c", Image.new("RGBA", (64, 64), (0, 0, 200, 90)))):      # « d » manque dans l'OAR
            b = io.BytesIO(); im.save(b, "JPEG2000"); add("assets/%s_texture.jp2" % IMG[n], b.getvalue())


def test_oar():
    print("--- 2. OAR complet"); d = tmp / "oar"; d.mkdir(); oar(d / "reg.oar"); (d / "reg.slides").mkdir(); (d / "reg.slides" / "vieux.jpg").write_bytes(b"x")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "oar2glb.py"), str(d / "reg.oar"), "--slides-only", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, WEB3D_LANG="fr", PYTHONIOENCODING="utf-8"))
    f = d / "reg.slides.json"; rapport(r.returncode == 0 and f.exists() and "3 objet(s)" in r.stdout, "--slides-only", r.stdout[-400:] + r.stderr[-400:]); j = json.loads(f.read_text(encoding="utf-8"))
    B, C = IMG["b"] + ".jpg", IMG["c"] + ".png"; t = {x["on"][0]["n"]: x for x in j["slides"]}
    rapport(t["Tapis"]["on"][0]["img"] == ["", B, C], "image absente de l'OAR sortie de la suite", t["Tapis"]); rapport(t["Ecran"]["every"] == 2.0 and sorted(t["Ecran"]["on"][0]["img"]) == ["", B, C], "minuterie", t["Ecran"])
    l = sorted(x.name for x in (d / "reg.slides").iterdir()); rapport(l == sorted([B, C]) and max(Image.open(d / "reg.slides" / B).size) == 1024, "dossier : images utiles seulement, 1 024 pixels au plus", l)
    v = d / "vide"; v.mkdir(); oar(v / "reg.oar", OBJ[2:3]); shutil.copy(f, v / "reg.slides.json"); shutil.copytree(d / "reg.slides", v / "reg.slides"); subprocess.run([sys.executable, str(ROOT / "tools" / "oar2glb.py"), str(v / "reg.oar"), "--slides-only", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True)
    rapport([x.name for x in v.iterdir()] == ["reg.oar"], "plus d'objet : les anciens fichiers sont retires", [x.name for x in v.iterdir()]); return d


def photo(marge=60, bord=False, tapis=(150, 20, 20), taille=256):
    im = Image.new("RGB", (taille, taille), (253, 253, 252)); d = ImageDraw.Draw(im); d.rectangle((marge, 4 if marge else 0, taille - 1 - marge, taille - (5 if marge else 1)), fill=tapis); d.ellipse((100, 100, 156, 156), fill=(255, 255, 255))
    if bord: d.rectangle((0, 0, taille - 1, taille - 1), outline=(150, 150, 160))
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); return b.getvalue()


def test_marge():
    print("--- 2 bis. marge blanche"); lu = lambda r: Image.open(io.BytesIO(r[0])).convert("RGBA")
    for nom, b in (("photo de tapis", photo()), ("avec un filet au bord", photo(bord=True))):
        r = oar2glb.img_marge(b); q = r and lu(r); rapport(r and [q.getpixel(p)[3] for p in ((0, 0), (20, 128), (250, 5), (128, 128), (70, 20), (180, 240))] == [0, 0, 0, 255, 255, 255], nom + " : marge transparente, motif blanc du milieu garde", q and [q.getpixel(p) for p in ((0, 0), (20, 128), (128, 128))])
    r = oar2glb.img_marge(photo(95)); q = r and lu(r); rapport(r and [q.getpixel(p)[3] for p in ((20, 128), (240, 20), (105, 20), (128, 240))] == [0, 0, 255, 255], "tapis de couloir, trois quarts de blanc : decoupe", bool(r))
    im = Image.new("RGB", (256, 256), (253, 253, 252)); e = ImageDraw.Draw(im); [e.ellipse((x, y, x + 24, y + 24), fill=(90, 90, 160)) for x in (30, 110, 200) for y in (30, 110, 200)]; b = io.BytesIO(); im.save(b, "JPEG", quality=88); rapport(oar2glb.img_marge(b.getvalue()) is None, "tapis clair a motifs : intact")
    rapport(oar2glb.img_marge(photo(0)) is None and oar2glb.img_marge(photo(tapis=(250, 250, 248))) is None, "tapis qui remplit l'image, tapis clair : intacts")
    h = math.sqrt(0.5); plat = lambda **k: oar2glb._img_tapis({"parts": [part(0, **dict({"scale": (4, 4, 0.05)}, **k))]}, 0)
    rapport(plat() and plat(rot=[0, 0, h, h]) and plat(scale=(0.05, 4, 4), rot=[0, h, 0, h]) and not plat(rot=[h, 0, 0, h]) and not plat(scale=(0.5, 0.4, 0.01)) and not plat(scale=(3, 3, 1)), "tapis : a plat, mince, 1 m au moins ; ecran debout, feuille et caisse : non")
    d = tmp / "marge"; d.mkdir(); im = Image.open(io.BytesIO(photo())); S2 = {"scripts": S, "notes": {}, "groups": [{"parts": [part(0, "clic", imgs="ab", nom="Tapis", scale=(4, 4, 0.05))]}, {"parts": [part(1, "clic", imgs="ab", nom="Ecran", scale=(4, 0.05, 4))]}]}
    with tarfile.open(d / "o.oar", "w:gz") as t:
        for n in "ab":
            b = io.BytesIO(); im.save(b, "JPEG2000"); ti = tarfile.TarInfo("assets/%s_texture.jp2" % IMG[n]); ti.size = len(b.getvalue()); t.addfile(ti, io.BytesIO(b.getvalue()))
    oar2glb.images_ecrire(S2, (256.0, 256.0), 1e4, d / "o.slides.json", d / "o.oar"); j = {x["on"][0]["n"]: x["on"][0] for x in json.loads((d / "o.slides.json").read_text(encoding="utf-8"))["slides"]}; l = sorted(x.name for x in (d / "o.slides").iterdir())
    rapport([x.rsplit(".", 1)[0] for x in j["Tapis"]["img"]] == [IMG["a"] + "-t", IMG["b"] + "-t"] and j["Ecran"]["img"] == ["", IMG["b"] + ".jpg"] and "tapis" not in j["Tapis"] and len(l) == 3, "meme image : decoupee pour le tapis (celle de l'OAR aussi), entiere pour l'ecran", (j, l))


def region(path):
    """cubes textures ; Ecran : deux morceaux (faces 0 et 1) de meme matiere"""
    F = [(0, 2, 1, 0, 3, 2), (4, 5, 6, 4, 6, 7), (0, 1, 5, 0, 5, 4), (3, 6, 2, 3, 7, 6), (0, 7, 3, 0, 4, 7), (1, 2, 6, 1, 6, 5)]
    P = [(x, y, z) for z in (-0.5, 0.5) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]; pos, uv = [], []
    for f in F:
        q = [P[i] for i in f]; a = next(k for k in range(3) if len({p[k] for p in q}) == 1); u, v = [k for k in range(3) if k != a]
        for p in q: pos += p; uv += [p[u] + 0.5, 0.5 - p[v]]
    im = png((200, 0, 0), cote=8); im += b"\0" * (-len(im) % 4); blob = struct.pack("<%df" % len(pos), *pos) + struct.pack("<%df" % len(uv), *uv) + struct.pack("<36H", *range(36)) + im
    nodes = []
    for nom, taille, p, mesh in [("Sol", (80, 1, 40), (100, 9.5, -100), 2), ("Door", (1, 2, 0.1), (80, 11, -100), 2)] + [(n, (2, 1.2, 2), (p[0], p[2], -p[1]), 1 if k == 2 else 0) for n, _, _, p, k in OBJ]:
        nodes.append({"name": nom, "translation": list(p), "scale": list(taille), "mesh": mesh})
    pr = lambda i, m: {"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "indices": i, "material": m}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 432}, {"buffer": 0, "byteOffset": 432, "byteLength": 288}, {"buffer": 0, "byteOffset": 720, "byteLength": 72}, {"buffer": 0, "byteOffset": 792, "byteLength": len(im)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 36, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3}, {"bufferView": 1, "componentType": 5126, "count": 36, "type": "VEC2"}, {"bufferView": 2, "componentType": 5123, "count": 36, "type": "SCALAR"},
                       {"bufferView": 2, "componentType": 5123, "count": 18, "type": "SCALAR"}, {"bufferView": 2, "byteOffset": 36, "componentType": 5123, "count": 18, "type": "SCALAR"}],
         "images": [{"bufferView": 3, "mimeType": "image/png"}], "textures": [{"source": 0}], "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicFactor": 0}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.6, 0.5, 1], "metallicFactor": 0}}],
         "meshes": [{"primitives": [pr(2, 0)]}, {"primitives": [pr(3, 0), pr(4, 0)]}, {"primitives": [pr(2, 1)]}], "nodes": nodes, "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def marge(s):      # le Panneau montre une image decoupee
    r = oar2glb.img_marge(photo()); f = s / "reg.slides.json"; j = json.loads(f.read_text(encoding="utf-8")); (s / "reg.slides" / ("tapis-t" + r[1])).write_bytes(r[0])
    for x in j["slides"]:
        if x["on"][0]["n"] == "Panneau": x["on"][0]["img"][1] = "tapis-t" + r[1]
    f.write_text(json.dumps(j), encoding="utf-8")


INF = "(() => { const o = {}; for (const s of window.__v.slideInfo()) o[s.key.split(':')[1]] = { i: s.i, f: s.faces.map(q => q.i), nom: s.faces.map(q => q.nom.slice(6, 8)), n: s.n }; return o; })()"
# couleur a l'ecran au centre de l'objet, et image des matieres du voisin
PIX = """(async nom => { const v = window.__v; await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); const o = v.scene.getObjectByName(nom), p = o.getWorldPosition(o.position.clone()); p.y += 0.3; v.camera.updateMatrixWorld(true); p.project(v.camera);
  v.renderer.render(v.scene, v.camera); const gl = v.renderer.getContext(), b = new Uint8Array(4), c = v.renderer.domElement; gl.readPixels(Math.round((p.x + 1) / 2 * c.width), Math.round((p.y + 1) / 2 * c.height), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); return ['r', 'v', 'b'][b[0] > b[1] && b[0] > b[2] ? 0 : b[1] > b[2] ? 1 : 2]; })(%r)"""


async def clic(v, nom):
    b = await v.bulle(nom, dy=0.3, long=False); await v.pg.wait_for_timeout(700); return b


async def scenario(v, T, w=None, u=None):
    await v.pg.wait_for_function("window.__v.slideInfo().length === 3 && window.__v.slideInfo().every(s => s.faces.length)", timeout=15000)
    c = await v.devant("Tapis", 3); await v.pg.wait_for_timeout(400); x = await v.ev(INF); rapport(x["Tapis"] == {"i": 0, "f": [0], "nom": [""], "n": 3} and len(x["Ecran"]["f"]) == 1 and await v.ev(PIX % "Tapis") == "r", T("au depart : l'image de l'OAR ; une seule face de l'ecran"), x)
    b = await clic(v, "Tapis"); x = await v.ev(INF); p = await v.ev(PIX % "Tapis"); rapport(x["Tapis"]["i"] == 1 and x["Tapis"]["nom"] == ["a1"] and p == "v" and not b["txt"], T("un clic : image suivante, sans bulle"), (x, p, b))
    q = await v.devant("Voisin", 3); await v.pg.wait_for_timeout(300); p = await v.ev(PIX % "Voisin"); rapport(p == "r", T("le voisin de meme matiere ne change pas"), p); await v.devant("Tapis", 3)
    if w:
        await w.pg.wait_for_timeout(500); await w.devant("Tapis", 3); await w.pg.wait_for_timeout(600); y = await w.ev(INF); rapport(y["Tapis"]["i"] == 1 and y["Tapis"]["f"] == [1], T("l'autre visiteur la voit"), y)
        await clic(w, "Tapis"); await v.pg.wait_for_timeout(600); x = await v.ev(INF); rapport(x["Tapis"]["f"] == [2] and x["Tapis"]["nom"] == ["a2"], T("il passe a la suivante : je la vois"), x)
        z = await u(); await z.pg.wait_for_function("window.__v.slideInfo().length === 3"); await z.devant("Tapis", 3); await z.pg.wait_for_timeout(800); y = await z.ev(INF); rapport(y["Tapis"]["f"] == [2], T("un arrivant aussi"), y)
        await v.devant("Ecran", 3); await w.devant("Ecran", 3); await v.pg.wait_for_timeout(700)
        ok = 0
        for _ in range(4):
            x, y = await asyncio.gather(v.ev(INF), w.ev(INF)); ok += x["Ecran"]["f"] == y["Ecran"]["f"]; await v.pg.wait_for_timeout(900)
        rapport(ok >= 3, T("l'ecran : la meme image chez les deux"), ok); await z.pg.close(); await v.devant("Tapis", 3); await clic(v, "Tapis")
    else:
        await clic(v, "Tapis"); await clic(v, "Tapis")
    x = await v.ev(INF); p = await v.ev(PIX % "Tapis"); rapport(x["Tapis"]["i"] == 0 and p == "r", T("fin de la suite : retour a l'image de l'OAR"), (x, p))
    await v.devant("Panneau", 3); await clic(v, "Panneau"); await v.pg.wait_for_timeout(400); m = await v.ev("(() => { let r = null; window.__v.scene.getObjectByName('Panneau').traverse(o => { if (o.isMesh) r = [o.material.map.image.width, o.material.alphaTest, o.material.transparent]; }); return r; })()")
    rapport(m == [256, 0.4, False], T("image decoupee (WebP) : le vide autour du tapis est ajoure"), m); await clic(v, "Panneau")
    await v.devant("Ecran", 3); vus = set()
    for _ in range(18):
        vus.add((await v.ev(INF))["Ecran"]["f"][0]); await v.pg.wait_for_timeout(400)
    rapport(vus >= {0, 1, 2}, T("l'ecran defile seul"), vus)
    await v.ev("window.__v.setCfg({ oarSlides: false })"); await v.pg.wait_for_timeout(300); a = await v.ev(INF); await v.pg.wait_for_timeout(2300); b = await v.ev(INF); await v.devant("Tapis", 3); await clic(v, "Tapis"); d = await v.ev(INF)
    rapport(a["Ecran"]["f"] == b["Ecran"]["f"] == [-1] and d["Tapis"]["i"] == 0, T("case decochee : images de l'OAR, plus rien ne change"), (a, b, d)); await v.ev("window.__v.setCfg({ oarSlides: true })")


async def main():
    from playwright.async_api import async_playwright
    test_script(); d = test_oar(); test_marge(); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("; outil = shutil.which("gltfpack")
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in ("un", "fusion", "tuiles") + (("compresse",) if outil else ()):
                print("--- page :", mode); s = tmp / ("img_" + mode); s.mkdir(); region(s / "reg.glb"); src = [s / "reg.glb"]; shutil.copy(d / "reg.slides.json", s); shutil.copytree(d / "reg.slides", s / "reg.slides"); marge(s)
                if mode in ("tuiles", "compresse"):
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"] + (["--compress"] if mode == "compresse" else []), stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "img" + mode, *(["--merge-static"] if mode == "fusion" else []))
                t = (s / "index.html").read_text(encoding="utf-8"); (s / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                ouvre = lambda: Page().ouvrir(br, url, False); v = await ouvre(); w = await ouvre() if mode == "un" else None; await scenario(v, lambda x: f"[{mode}] " + x, w, ouvre); rapport(not v.o.errs, f"[{mode}] aucune erreur de page", v.o.errs)
                if mode == "un":
                    x = await v.ev("(() => { const e = document.getElementById('optOarSlides'); return e && [e.checked, e.parentElement.hidden]; })()"); rapport(x == [True, False], "la case est dans Reglages", x)
                for k in (v, w):
                    if k: await k.pg.close()
            if not outil: print("[INFO]  gltfpack absent : tuiles compressees non essayees")
            print("--- page autonome"); s = tmp / "img_seule"; s.mkdir(); region(s / "reg.glb"); shutil.copy(d / "reg.slides.json", s); shutil.copytree(d / "reg.slides", s / "reg.slides"); html(s / "reg.glb", "-o", s / "reg.html", "--no-sea")
            t = (s / "reg.html").read_text(encoding="utf-8"); (s / "reg.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8"); sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start()
            shutil.rmtree(s / "reg.slides"); (s / "reg.slides.json").unlink(); v = await Page().ouvrir(br, f"http://127.0.0.1:{sv.server_address[1]}/reg.html", False, False); await v.pg.wait_for_function("window.__v.slideInfo().length === 3"); await v.devant("Tapis", 3); await clic(v, "Tapis"); x = await v.ev(INF); p = await v.ev(PIX % "Tapis"); rapport(x["Tapis"]["f"] == [1] and p == "v", "les images sont dans la page", (x, p))
        finally:
            await br.close(); pres.kill()
    print("\nR\u00c9SULTAT : " + ("tout est pass\u00e9" if not h37.bad else f"\u00c9CHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
