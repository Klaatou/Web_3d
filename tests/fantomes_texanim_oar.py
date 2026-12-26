#!/usr/bin/env python3
"""Tests 1.15.241 : parties fantomes (drapeau Phantom) et animations de texture continues (defilement, rotation, zoom) des OAR.

Verifie :
1.  oar2glb.phantom_partie : « Phantom » et « Scripted Phantom » lus dans les Flags propres de la partie, pas dans ceux de l'inventaire ; texanim_partie garde
    les parametres complets d'un defilement (drapeaux, tailles, debut, longueur, cadence) ;
2.  oar2glb.fantomes_ecrire : extras.phantom true sur le noeud d'une partie fantome, false sur les autres parties du meme objet, rien sur un objet sans
    fantome ; marque asset.extras.phantom ; partie sans noeud comptee ;
3.  oar2glb.anim_continue : le materiau de la face animee est COPIE (celui des autres prims reste intact) et porte extras.texAnim continu ; maillage copie ;
    une face non visee (numero de face) ou sans texture reste telle quelle ; prim deja traitee par anim_frames laissee ; rien d'ecrit sans animation ;
4.  page (vraie page, Chromium) : une partie fantome se traverse (l'avatar tombe au sol), une partie solide sous un noeud fantome reste solide, un objet sans
    clef est solide ; fusion des elements cochee : la partie fantome n'y entre pas ; la formule texContCalc donne les memes valeurs que celle de la visionneuse
    (llviewertextureanim.cpp, portee en Python ici) pour des centaines de couples (drapeaux, temps) ; la texture defile (decalage x = -0,4 t modulo 1) ;
    la case « Textures animées » decochee remet la texture au repos ; aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique, region en tuiles, vrai OAR converti par convoar, sens des rotations de texture (derive du code de la visionneuse,
pas comparee a une capture). Lancer : python tests/fantomes_texanim_oar.py (apres python build.py)
"""
import asyncio, base64, functools, http.server, json, math, os, struct, sys, threading, zlib
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb


def partie(flags=None, ta=None, inventaire=False):
    s = "<SceneObjectPart>"
    if flags is not None:
        s += "<Flags>%s</Flags>" % flags
    if ta is not None:
        s += "<TextureAnimation>%s</TextureAnimation>" % ta
    if inventaire:      # un objet de l'inventaire a ses propres Flags (numeriques ou noms), plus bas dans l'arbre
        s += "<TaskInventory><TaskInventoryItem><Flags>Phantom</Flags></TaskInventoryItem></TaskInventory>"
    return ET.fromstring(s + "</SceneObjectPart>")


def ta64(flags, face, sx, sy, debut, longueur, cadence):
    return base64.b64encode(bytes([flags, face, sx, sy]) + struct.pack("<3f", debut, longueur, cadence)).decode()


def test_lecture():
    print("--- 1. lecture")
    rapport(oar2glb.phantom_partie(partie("Phantom")) and oar2glb.phantom_partie(partie("Scripted Phantom")) and oar2glb.phantom_partie(partie("Phantom, Scripted")),
            "Phantom, Scripted Phantom, Phantom + Scripted : fantomes")
    rapport(not oar2glb.phantom_partie(partie("Scripted")) and not oar2glb.phantom_partie(partie("None")) and not oar2glb.phantom_partie(partie("0"))
            and not oar2glb.phantom_partie(partie()) and not oar2glb.phantom_partie(partie("Scripted", inventaire=True)),
            "Scripted, None, 0, sans Flags, Phantom seulement dans l'inventaire : solides")
    # 1.16.34 : physique « aucune » : partie liee traversable, jamais la racine
    P = lambda n, t: "<SceneObjectPart><Name>%s</Name><Flags>None</Flags><PhysicsShapeType>%s</PhysicsShapeType></SceneObjectPart>" % (n, t)
    x = ("<SceneObjectGroup><RootPart>%s</RootPart><OtherParts>%s</OtherParts></SceneObjectGroup>" % (P("racine", 1), P("water", 1) + P("hills", 0) + P("convexe", 2))).encode()
    r = {p["name"]: bool(p["phantom"]) for p in oar2glb.parse_object(x)}; rapport(r == {"racine": False, "water": True, "hills": False, "convexe": False}, "physique « aucune » : traversable, sauf la racine", r)
    # celles de la region « A Great Start » : balancement (27 : ON LOOP PING_PONG SMOOTH) et defilement (19 : ON LOOP SMOOTH)
    d1 = oar2glb.texanim_partie(partie(ta=ta64(27, 1, 1, 1, 1.0, 0.06, 0.01)))
    d2 = oar2glb.texanim_partie(partie(ta=ta64(19, 255, 0, 1, 0.0, 1.0, -0.4)))
    ok = d1 and d2 and d1["mode"] == d2["mode"] == "scroll" and d1["flags"] == 27 and d2["flags"] == 19 and d2["face"] == 255 and (d2["sx"], d2["sy"]) == (0, 1)
    rapport(ok and abs(d2["cadence"] + 0.4) < 1e-6 and abs(d1["longueur"] - 0.06) < 1e-6 and abs(d1["debut"] - 1.0) < 1e-6, "defilement : parametres complets gardes", (d1, d2))
    rapport(oar2glb.texanim_partie(partie(ta=ta64(18, 255, 0, 1, 0.0, 1.0, -0.4))) is None, "animation non demarree (pas de drapeau ON) : rien")


def glb_anim():
    """GLB minimal : un plan a deux faces (primitives) et un noeud ; materiaux 0 (faces 0) et 1 (face 1, sans texture) ; le noeud 1 reprend le meme maillage"""
    g = {"asset": {"version": "2.0"}, "materials": [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "name": "m0"},
                                                    {"pbrMetallicRoughness": {"baseColorFactor": [1, 0, 0, 1]}, "name": "m1"}],
         "textures": [{"source": 0}], "images": [{"uri": "x.png"}], "accessors": [], "bufferViews": [], "buffers": [],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "material": 0}, {"attributes": {"POSITION": 0}, "material": 1}]}],
         "nodes": [{"name": "Defile U0", "mesh": 0}, {"name": "Autre U1", "mesh": 0}]}
    return g


def scan_anim(uuids, **kw):
    p = {"uuid": uuids[0], "name": "Defile", "mesh": None, "wpos": [0, 0, 0], "gpos": [0, 0, 0], "rot": None, "nfaces": 2, "te64": "",
         "texanim": {"mode": "scroll", "face": 255, "flags": 19, "sx": 0, "sy": 1, "debut": 0.0, "longueur": 1.0, "cadence": -0.4}}
    p.update(kw)
    return {"groups": [{"parts": [p]}]}


def test_ecriture():
    print("--- 2. fantomes_ecrire")
    U = ["%08d-0000-0000-0000-000000000000" % k for k in range(4)]
    g = {"asset": {"version": "2.0"}, "nodes": [{"name": "Racine " + U[0], "children": [1]}, {"name": "Fille " + U[1]}, {"name": "Seul " + U[2]}]}
    def pt(u, nom, ph, pos=(0, 0, 0)):
        return {"uuid": u, "name": nom, "mesh": None, "wpos": list(pos), "gpos": [0, 0, 0], "rot": None, "phantom": ph}
    scan = {"groups": [{"parts": [pt(U[0], "Racine", True), pt(U[1], "Fille", False), pt(U[3], "Absente", True, (90, 90, 0))]}, {"parts": [pt(U[2], "Seul", False)]}]}
    res = oar2glb.fantomes_ecrire(g, scan)
    rapport(res == (1, 1), "1 fantome ecrit, 1 sans noeud", res)
    rapport(g["nodes"][0].get("extras") == {"phantom": True} and g["nodes"][1].get("extras") == {"phantom": False},
            "racine fantome : true ; partie liee solide : false (le noeud le plus proche decide)", [n.get("extras") for n in g["nodes"]])
    rapport("extras" not in g["nodes"][2], "objet sans fantome : rien sur son noeud")
    rapport(g["asset"]["extras"].get("phantom") == 1, "marque asset.extras.phantom", g["asset"].get("extras"))
    g2 = {"asset": {"version": "2.0"}, "nodes": [{"name": "x " + U[2]}]}
    rapport(oar2glb.fantomes_ecrire(g2, {"groups": [{"parts": [pt(U[2], "x", False)]}]}) == (0, 0) and "extras" not in g2["asset"], "aucun fantome : rien d'ecrit")

    print("--- 3. anim_continue")
    g = glb_anim()
    res = oar2glb.anim_continue(g, scan_anim(U))
    ta = (g["materials"][-1].get("extras") or {}).get("texAnim")
    rapport(res[0] == 1 and res[1] == 1 and len(g["materials"]) == 3, "1 partie, 1 face (celle qui a une texture), un seul materiau copie", (res, len(g["materials"])))
    rapport(ta == {"cont": 1, "flags": 19, "length": 1.0, "rate": -0.4, "sx": 0, "sy": 1, "start": 0.0}, "extras.texAnim continu = valeurs du TextureAnimation", ta)
    rapport("extras" not in g["materials"][0] and g["nodes"][0]["mesh"] == 1 and g["nodes"][1]["mesh"] == 0, "materiau d'origine intact ; seul le noeud anime change de maillage",
            (g["materials"][0], [n["mesh"] for n in g["nodes"]]))
    pr = g["meshes"][1]["primitives"]
    rapport(pr[0]["material"] == 2 and pr[1]["material"] == 1, "face 0 : materiau copie ; face 1 (sans texture) : inchangee", pr)
    rapport(g["asset"]["extras"].get("texCont") == 1, "marque asset.extras.texCont", g["asset"].get("extras"))
    g = glb_anim()
    s = scan_anim(U)
    s["groups"][0]["parts"][0]["texanim"]["face"] = 1
    rapport(oar2glb.anim_continue(g, s)[:2] == (0, 0) and len(g["materials"]) == 2, "animation sur la face 1 (sans texture) : rien a faire")
    g = glb_anim()
    s = scan_anim(U)
    s["anim_faites"] = {U[0]}
    rapport(oar2glb.anim_continue(g, s)[0] == 0 and len(g["materials"]) == 2, "prim deja traitee par anim_frames : laissee")
    g = glb_anim()
    s = scan_anim(U)
    del s["groups"][0]["parts"][0]["texanim"]
    rapport(oar2glb.anim_continue(g, s) == (0, 0, 0, 0) and "extras" not in g["asset"], "aucune animation : rien d'ecrit")
    g = glb_anim()
    g["nodes"] = [{"name": "Autre U1", "mesh": 0}]
    rapport(oar2glb.anim_continue(g, scan_anim(U))[2] == 1, "partie sans noeud comptee")


def png():
    w = h = 8
    lignes = b"".join(b"\x00" + b"".join(bytes((x * 30 % 256, y * 30 % 256, 128)) for x in range(w)) for y in range(h))
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(lignes)) + ch(b"IEND", b"")


def glb(path):
    """sol (500 m), une dalle de 6 x 6 m a 5 m de haut (mesh 1) posee en trois endroits (fantome, solide sous un noeud fantome, sans clef) et un plan texture qui defile"""
    sol = [(-250, 0, -250), (250, 0, -250), (250, 0, 250), (-250, 0, 250)]
    dalle = [(-3, 5, -3), (3, 5, -3), (3, 5, 3), (-3, 5, 3)]
    plan = [(-2, 1, 0), (2, 1, 0), (2, 3, 0), (-2, 3, 0)]
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    pos = b"".join(struct.pack("<3f", *p) for p in sol + dalle + plan)
    tex = b"".join(struct.pack("<2f", *p) for p in uv)
    idx = struct.pack("<6H", 0, 2, 1, 0, 3, 2)
    img = png()
    img += bytes(-len(img) % 4)
    blob = pos + tex + idx + img
    o_tex, o_idx, o_img = len(pos), len(pos) + len(tex), len(pos) + len(tex) + 12
    ta = {"cont": 1, "flags": 19, "sx": 0, "sy": 1, "start": 0.0, "length": 1.0, "rate": -0.4}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 48}, {"buffer": 0, "byteOffset": 96, "byteLength": 48},
                         {"buffer": 0, "byteOffset": o_tex, "byteLength": 32}, {"buffer": 0, "byteOffset": o_idx, "byteLength": 12}, {"buffer": 0, "byteOffset": o_img, "byteLength": len(img)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-250, 0, -250], "max": [250, 0, 250]},
                       {"bufferView": 1, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-3, 5, -3], "max": [3, 5, 3]},
                       {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-2, 1, 0], "max": [2, 3, 0]},
                       {"bufferView": 3, "componentType": 5126, "count": 4, "type": "VEC2"},
                       {"bufferView": 4, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "images": [{"bufferView": 5, "mimeType": "image/png"}], "samplers": [{"magFilter": 9728, "minFilter": 9728, "wrapS": 33071, "wrapT": 33071}],
         "textures": [{"sampler": 0, "source": 0}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}},
                       {"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.3, 0.3, 1]}},
                       {"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "extras": {"texAnim": ta}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 4, "material": 0}]},
                    {"primitives": [{"attributes": {"POSITION": 1}, "indices": 4, "material": 1}]},
                    {"primitives": [{"attributes": {"POSITION": 2, "TEXCOORD_0": 3}, "indices": 4, "material": 2}]}],
         "nodes": [{"mesh": 0, "name": "sol"},
                   {"mesh": 1, "name": "DalleFantome", "translation": [-20, 0, 0], "extras": {"phantom": True}},
                   {"name": "RacineFantome", "translation": [20, 0, 0], "extras": {"phantom": True}, "children": [3]},
                   {"mesh": 1, "name": "DalleSolideSousFantome", "extras": {"phantom": False}},
                   {"mesh": 1, "name": "DalleSansClef", "translation": [60, 0, 0]},
                   {"mesh": 2, "name": "Defile", "translation": [0, 0, -30]}],
         "scenes": [{"nodes": [0, 1, 2, 4, 5]}], "scene": 0}
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def ll(F, sx, sy, start, length, rate, t):
    """port Python de LLViewerTextureAnim::animateTextures (llviewertextureanim.cpp) : (os, ot, ss, st, rot)"""
    LOOP, REV, PING, SMOOTH, ROT, SCALE = 2, 4, 8, 16, 32, 64
    n = length if length else max(1.0, float(sx * sy))
    if F & PING:
        full = 2 * n if F & SMOOTH else (max(1.0, 2 * n - 2) if F & LOOP else max(1.0, 2 * n - 1))
    else:
        full = n
    fc = t * rate
    fc = math.fmod(fc, full) if F & LOOP else min(full - 1, fc)
    if not F & SMOOTH:
        fc = min(full - 1, math.floor(fc + 0.01))
    if F & PING and fc >= n:
        fc = n - (fc - n) if F & SMOOTH else (n - 1.99) - (fc - n)
    if F & REV:
        fc = n - fc if F & SMOOTH else (n - 0.99) - fc
    fc += start
    if not F & SMOOTH:
        fc = math.floor(fc + 0.5)
    os_ = ot = rot = 0.0
    ss = st = 1.0
    if F & ROT:
        rot = fc
    elif F & SCALE:
        ss = st = fc
    elif sx and sy:
        ss, st = 1.0 / sx, 1.0 / sy
        os_ = (-0.5 + 0.5 * ss) + math.fmod(fc, sx) * ss
        ot = (0.5 - 0.5 * st) - int(fc / sx) * st
    else:
        os_ = fc
    return os_, ot, ss, st, rot


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


async def test_page():
    from playwright.async_api import async_playwright
    print("--- 4. page")
    site = tmp / "site_phantom"; site.mkdir()
    glb(site / "ph.glb")
    (tmp / "zph.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 10, "yaw": 0.0}]), encoding="utf-8")
    out = site / "reg.html"
    html(site / "ph.glb", "-o", out, "--modular", "--zones", tmp / "zph.json", "--no-sea")
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/reg.html", init=None, viewer=False, viewport={"width": 800, "height": 600})
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            await o.ev("window.__v.setCfg({ mergeStatic: false })")

            off = await o.ev("window.__v.model.position.toArray()")      # la page recale le modele : repere de la page = repere du GLB + off

            async def y_sol(x, z=0):      # hauteur du sol sous un point de depart a 8 m (repere du GLB), par la hauteur des yeux
                await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [%s, %s, %s], yaw: 0 })" % (x + off[0], 8 + off[1], z + off[2]))
                await o.ev("(() => { for (let i = 0; i < 12; i++) window.__v.walkTick(0.05); })()")
                await o.pg.wait_for_timeout(300)
                return await o.ev("window.__v.camPos[1]") - off[1]
            ey = await o.ev("window.__v.cfg.eyeHeight")
            h_fant, h_solide, h_racine, h_sans = [await y_sol(x) - ey for x in (-20, 20, 60, 0)]
            rapport(abs(h_fant) < 0.3, "partie fantome : on tombe au sol (0 m)", h_fant)
            rapport(abs(h_solide - 5) < 0.3, "partie solide sous un noeud fantome : on se pose dessus (5 m)", h_solide)
            rapport(abs(h_racine - 5) < 0.3, "objet sans clef : solide (5 m)", h_racine)
            rapport(abs(h_sans) < 0.3, "sans dalle : sol (0 m)", h_sans)

            await o.ev("window.__v.setCfg({ mergeStatic: true })")
            await o.pg.wait_for_timeout(600)
            fus = await o.ev("""(() => { const n = []; window.__v.model.traverse(o => { if (o.isMesh && o.name.startsWith('merged_')) n.push(o.userData.mergedParts.length); }); return { n, st: window.__v.mergeStats() }; })()""")
            rapport(fus["st"]["skipped"]["other"] >= 1, "fusion : la partie fantome n'entre pas dans une piece fusionnee", fus)
            await o.ev("window.__v.setCfg({ mergeStatic: false })")
            await o.pg.wait_for_timeout(300)
            rapport(abs(await y_sol(-20) - ey) < 0.3, "apres defusion : toujours traversable")

            # formule : memes valeurs que le port Python de la visionneuse
            cas = []
            for F in (1 | 2 | 16, 1 | 2 | 8 | 16, 1 | 2 | 8, 1, 1 | 8, 1 | 2 | 4, 1 | 2 | 4 | 8 | 16, 1 | 2 | 16 | 32, 1 | 2 | 16 | 64, 1 | 32, 1 | 64, 1 | 16 | 4):
                for sx, sy in ((0, 1), (1, 1), (4, 2), (2, 4)):
                    for start, length, rate in ((0.0, 1.0, -0.4), (1.0, 0.06, 0.01), (0.0, 0.0, 2.0), (2.0, 5.0, 0.7), (0.0, 3.0, -1.3)):
                        for tt in (0.0, 0.37, 1.0, 2.5, 7.9, 33.3):
                            cas.append((F, sx, sy, start, length, rate, tt))
            res = await o.ev("cas => cas.map(c => window.__v.texContCalc({ flags: c[0], sx: c[1], sy: c[2], start: c[3], length: c[4], rate: c[5] }, c[6]))", cas)
            mal = []
            for c, r in zip(cas, res):
                e = ll(*c)
                if max(abs(e[0] - r["os"]), abs(e[1] - r["ot"]), abs(e[2] - r["ss"]), abs(e[3] - r["st"]), abs(e[4] - r["rot"])) > 1e-9:
                    mal.append((c, e, r))
            rapport(not mal, "texContCalc = port de la visionneuse sur %d cas (drapeaux, tailles, debut, longueur, cadence, temps)" % len(cas), mal[:2])
            # valeurs de la region « A Great Start » : defilement a -0,4 par seconde, balancement
            c1 = await o.ev("window.__v.texContCalc({ flags: 19, sx: 0, sy: 1, start: 0, length: 1, rate: -0.4 }, 1.0)")
            c2 = await o.ev("window.__v.texContCalc({ flags: 27, sx: 1, sy: 1, start: 1.0, length: 0.06, rate: 0.01 }, 3.0)")
            rapport(abs(c1["os"] + 0.4) < 1e-6 and c1["ot"] == 0 and abs(c2["os"] - 0.03) < 1e-6 and abs(c2["ot"] + 1) < 1e-6,
                    "defilement : decalage -0,4 a 1 s ; balancement : +0,03 a 3 s", (c1, c2))

            # la texture defile
            LIT = """() => { let m = null; window.__v.model.traverse(o => { if (o.name === 'Defile' && o.isMesh) m = o; });
              const t = m.material.map, now = performance.now() / 1000; return { ox: t.offset.x, oy: t.offset.y, rx: t.repeat.x, ry: t.repeat.y, wrap: t.wrapS, now }; }"""
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [%s, %s, %s], yaw: 0 })" % (off[0], 8 + off[1], off[2] - 20))
            await o.ev("(() => { for (let i = 0; i < 12; i++) window.__v.walkTick(0.05); })()")
            await o.pg.wait_for_timeout(500)
            a1 = await o.ev(LIT)
            await o.pg.wait_for_timeout(700)
            a2 = await o.ev(LIT)
            att = lambda a: math.fmod(-0.4 * a["now"], 1.0)
            ecart = lambda a: min(abs(a["ox"] - att(a)), abs(abs(a["ox"] - att(a)) - 1))
            rapport(a1["ox"] != a2["ox"] and ecart(a1) < 0.06 and ecart(a2) < 0.06, "la texture defile : decalage x = -0,4 x temps (modulo 1)", (a1, a2, att(a1), att(a2)))
            rapport(a1["ry"] == 1 and a1["rx"] == 1 and abs(a1["oy"]) < 1e-9 and a1["wrap"] == 1000, "echelle 1, pas de decalage vertical, texture repetee (RepeatWrapping)", a1)
            # case « Textures animees » decochee : retour au repos
            await o.ev("window.__v.setCfg({ oarAnimTex: false })")
            await o.pg.wait_for_timeout(300)
            r1 = await o.ev(LIT)
            await o.pg.wait_for_timeout(300)
            r2 = await o.ev(LIT)
            rapport(r1["ox"] == 0 and r2["ox"] == 0, "case Textures animees decochee : texture au repos", (r1, r2))
            await o.ev("window.__v.setCfg({ oarAnimTex: true })")
            await o.pg.wait_for_timeout(500)
            r3 = await o.ev(LIT)
            rapport(r3["ox"] != 0, "recochee : elle defile de nouveau", r3)
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close()
    srv.shutdown()


test_lecture()
test_ecriture()
asyncio.run(test_page())
sys.exit(1 if h37.bad else 0)
