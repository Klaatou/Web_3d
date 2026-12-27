#!/usr/bin/env python3
"""Tests 1.15.235 : lumieres des flammes qui vacillent.

Verifie :
1.  oar2glb.lumieres_json : cle flicker sur une lumiere dont l'objet lie a une partie animee par vignettes a 1,5 m au plus (la meme partie, ou une voisine) ;
    pas de flicker : partie animee a 3 m, animation par defilement (scroll), lampe sans animation, animation dans un autre objet lie tout pres ;
2.  page (vraie page, Chromium) : la PointLight d'une flamme vacille (intensite qui varie autour de sa base, entre 0,7 et 1,3 fois), son objet aussi (eclat) ;
    une lumiere ordinaire garde une intensite fixe ; base = meme formule qu'avant (intensite x 60) ; case Lumieres decochee : la flamme reste a 0 ;
    visiteur loin (plus de deux fois la portee) : la flamme ne vacille plus ; aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique, rendu a l'oeil. Lancer : python tests/lumieres_flammes.py (apres python build.py)
"""
import asyncio, functools, http.server, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb


def partie(nom, pos, light=False, anim=None):
    p = {"name": nom, "uuid": "u-" + nom, "wpos": list(pos), "gpos": list(pos), "invisible": False, "texanim": anim}
    if light:
        p["light"] = {"color": [1, 0.6, 0.2], "intensity": 1, "radius": 5, "falloff": 1, "cutoff": 0, "proj": None}
    return p


VIGN = {"mode": "frames", "face": 255, "sx": 4, "sy": 4}
DEFIL = {"mode": "scroll", "face": 255}


def test_conversion():
    print("--- 1. conversion (lumieres_json)")
    scan = {"groups": [
        {"parts": [partie("feu meme partie", (10, 10, 20), True, VIGN)]},
        {"parts": [partie("lanterne", (20, 10, 20), True), partie("flamme voisine", (20, 10, 21), anim=VIGN)]},
        {"parts": [partie("lampe loin", (30, 10, 20), True), partie("flamme a 3 m", (30, 13, 20), anim=VIGN)]},
        {"parts": [partie("eau", (40, 10, 20), True, DEFIL)]},
        {"parts": [partie("lampe", (50, 10, 20), True)]},
        {"parts": [partie("lampe seule", (60, 10, 20), True)]},
        {"parts": [partie("autre objet anime", (60, 10, 20.5), anim=VIGN)]},
    ]}
    j = oar2glb.lumieres_json(scan, (256, 256), 4096)
    fl = {e["name"]: e.get("flicker", False) for e in j["lights"]}
    rapport(fl == {"feu meme partie": True, "lanterne": True, "lampe loin": False, "eau": False, "lampe": False, "lampe seule": False},
            "flicker : meme partie et voisine a 1 m oui ; a 3 m, defilement, sans animation, autre objet lie : non", fl)
    rapport(j["version"] == 1 and all(e["flicker"] is True for e in j["lights"] if "flicker" in e), "format 1 inchange, cle facultative a true seulement", j["lights"])


DEC = (0.0, 0.0, 0.0)
LUM = {"version": 1, "generator": "test", "frame": "gltf", "lights": [
    {"name": "F0", "position": [0, 3, 0], "color": [1, 0.6, 0.2], "intensity": 0.5, "radius": 6, "flicker": True},
    {"name": "L1", "position": [4, 3, 0], "color": [1, 1, 1], "intensity": 1, "radius": 6}]}


def sol(path, demi=60.0):
    """sol et deux objets sources (F0, L1 : meme nom et position que les lumieres, une face chacun)"""
    pos = struct.pack("<12f", -demi, 0, -demi, demi, 0, -demi, demi, 0, demi, -demi, 0, demi)
    nh = struct.pack("<12f", *([0, 1, 0] * 4))
    idx = struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    blob = pos + nh + idx
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 48}, {"buffer": 0, "byteOffset": 96, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-demi, 0, -demi], "max": [demi, 0, demi]},
                       {"bufferView": 1, "componentType": 5126, "count": 4, "type": "VEC3"},
                       {"bufferView": 2, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "material": 0}]}],
         "nodes": [{"mesh": 0, "name": "sol"}, {"mesh": 0, "name": "F0", "translation": [0, 3, 0], "scale": [0.01, 0.01, 0.01]},
                   {"mesh": 0, "name": "L1", "translation": [4, 3, 0], "scale": [0.01, 0.01, 0.01]},
                   {"mesh": 0, "name": "contre", "translation": [0, -3, 0], "scale": [0.01, 0.01, 0.01]},
                   {"mesh": 0, "name": "contre", "translation": [-4, -3, 0], "scale": [0.01, 0.01, 0.01]}],
         "scene": 0}
    g["scenes"] = [{"nodes": list(range(len(g["nodes"])))}]
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


ECH = """async () => { const r = []; for (let k = 0; k < 16; k++) { r.push({ l: window.__v.oarLightInfo(), g: window.__v.oarGlowInfo() }); await new Promise(f => setTimeout(f, 70)); } return r; }"""


async def test_page():
    from playwright.async_api import async_playwright
    print("--- 2. page")
    site = tmp / "site_flammes"; site.mkdir()
    sol(site / "sol.glb")
    (tmp / "zf.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 10, "yaw": 0.0}]), encoding="utf-8")
    out = site / "reg.html"
    html(site / "sol.glb", "-o", out, "--modular", "--zones", tmp / "zf.json", "--no-sea", "--oar-light", "1")      # 1.16.42 : 0.2 par defaut
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    (site / "reg.lights.json").write_text(json.dumps(LUM), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/reg.html", init=None, viewer=False, viewport={"width": 800, "height": 600})
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 2], yaw: 0 })")
            await o.pg.wait_for_function("window.__v.oarLightInfo().filter(l => l.intensity > 0).length === 2", timeout=20000)
            ech = await o.ev(ECH)
            fl = [[l for l in e["l"] if l["flicker"]] for e in ech]
            ord_ = [[l for l in e["l"] if not l["flicker"] and l["intensity"] > 0] for e in ech]
            rapport(all(len(x) == 1 for x in fl) and all(len(x) == 1 for x in ord_), "une flamme et une lumiere ordinaire allumees", ech[0]["l"])
            vi = [x[0]["intensity"] for x in fl]
            base = fl[0][0]["base"]
            rapport(abs(base - 30) < 1e-6, "base de la flamme : intensite 0,5 x 60 (formule d'avant)", base)
            rapport(max(vi) - min(vi) > 0.05 * base and all(0.7 * base <= v <= 1.3 * base for v in vi), "la flamme vacille, entre 0,7 et 1,3 fois sa base", vi)
            vo = [x[0]["intensity"] for x in ord_]
            rapport(len(set(vo)) == 1 and abs(vo[0] - 60) < 1e-6, "lumiere ordinaire fixe (60)", vo)
            gf = [[g["ei"] for g in e["g"] if g["name"] == "F0"] for e in ech]
            gl = [[g["ei"] for g in e["g"] if g["name"] == "L1"] for e in ech]
            rapport(all(len(x) == 1 for x in gf) and len({x[0] for x in gf}) > 1 and all(len(x) == 1 and abs(x[0] - 1) < 1e-6 for x in gl),
                    "l'objet de la flamme vacille aussi (eclat), celui de la lampe reste fixe", (gf, gl))
            await o.ev("window.__v.setCfg({ spots: false })")
            await o.pg.wait_for_function("window.__v.oarLightInfo().every(l => l.intensity === 0)", timeout=8000)
            await o.pg.wait_for_timeout(400)
            rapport(await o.ev("window.__v.oarLightInfo().every(l => l.intensity === 0)"), "case Lumieres decochee : la flamme reste eteinte")
            await o.ev("window.__v.setCfg({ spots: true })")
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 40], yaw: 0 })")
            await o.pg.wait_for_function("window.__v.oarLightInfo().some(l => l.flicker && l.intensity > 0)", timeout=8000)
            await o.pg.wait_for_timeout(400)
            loin = [[l["intensity"] for l in e["l"] if l["flicker"]][0] for e in await o.ev(ECH)]
            rapport(len(set(loin)) == 1 and abs(loin[0] - 30) < 1e-6, "visiteur a 38 m (portee 6) : la flamme ne vacille plus et revient a sa base (pas de rendu inutile)", loin)
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close()
    srv.shutdown()


test_conversion()
asyncio.run(test_page())
sys.exit(1 if h37.bad else 0)
