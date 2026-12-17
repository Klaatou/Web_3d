#!/usr/bin/env python3
"""Tests 1.15.239 : cases « Animations OpenSim » de Reglages (textures animees, objets qui tournent, flammes qui vacillent).

Verifie, dans la vraie page (Chromium) : les trois cases apparaissent (la region a une texture animee, un objet qui tourne et une flamme), cochees par
defaut ; tout bouge ; decocher « Objets qui tournent » remet l'objet dans la pose du fichier et l'arrete (le reste bouge encore) ; decocher « Textures
animees » remet la vignette de repos ; decocher « Flammes qui vacillent » rend l'intensite de base ; choix retenus apres rechargement (pour tout le site,
avec le rendu leger) ; cocher « Rendu leger » decoche les trois, le decocher les recoche ; une region sans rien de tout cela ne montre pas le groupe ;
aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique, region en tuiles. Lancer : python tests/animations_oar_cases.py (apres python build.py)
"""
import asyncio, functools, http.server, json, os, struct, sys, threading, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def planche_png(sx=4, sy=4, cel=8):
    w, h = sx * cel, sy * cel
    lignes = []
    for y in range(h):
        row = b""
        for x in range(w):
            k = y // cel * sx + x // cel
            row += bytes((k * 16 % 256, 255 - k * 16 % 256, 128))
        lignes.append(b"\x00" + row)
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(b"".join(lignes))) + ch(b"IEND", b"")


TA = {"sx": 4, "sy": 4, "seq": list(range(16)), "rate": 12.0, "loop": True, "pingpong": False, "reverse": False, "rest": 5}


def glb(path, anime=True):
    """sol + plan de flamme F0 (planche 4 x 4 animee, tourne autour de Y a 1 rad/s) ; anime=False : rien d'anime"""
    sol = [(-100, 0, -100), (100, 0, -100), (100, 0, 100), (-100, 0, 100)]
    fl = [(-1, 0, 0), (1, 0, 0), (1, 2, 0), (-1, 2, 0)]
    pos = b"".join(struct.pack("<3f", *p) for p in sol + fl)
    uv = b"".join(struct.pack("<2f", *p) for p in [(0, 0)] * 4 + [(0, 1), (1, 1), (1, 0), (0, 0)])
    idx = struct.pack("<6H", 0, 2, 1, 0, 3, 2) + struct.pack("<6H", 0, 1, 2, 0, 2, 3)
    img = planche_png(); img += bytes(-len(img) % 4)
    blob = pos + uv + idx + img
    o_uv, o_idx = len(pos), len(pos) + len(uv)
    mat_f = {"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "alphaMode": "BLEND", "doubleSided": True}
    if anime:
        mat_f["extras"] = {"texAnim": TA}
    nf = {"mesh": 1, "name": "F0", "translation": [0, 3, 0]}
    if anime:
        nf["extras"] = {"spin": [0, 1.0, 0]}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 48},
                         {"buffer": 0, "byteOffset": o_uv + 32, "byteLength": 32},
                         {"buffer": 0, "byteOffset": o_idx, "byteLength": 12}, {"buffer": 0, "byteOffset": o_idx + 12, "byteLength": 12},
                         {"buffer": 0, "byteOffset": o_idx + 24, "byteLength": len(img)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-100, 0, -100], "max": [100, 0, 100]},
                       {"bufferView": 1, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-1, 0, 0], "max": [1, 2, 0]},
                       {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC2"},
                       {"bufferView": 3, "componentType": 5123, "count": 6, "type": "SCALAR"},
                       {"bufferView": 4, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "images": [{"bufferView": 5, "mimeType": "image/png"}], "samplers": [{"magFilter": 9729, "minFilter": 9729, "wrapS": 33071, "wrapT": 33071}],
         "textures": [{"sampler": 0, "source": 0}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}, mat_f],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 3, "material": 0}]},
                    {"primitives": [{"attributes": {"POSITION": 1, "TEXCOORD_0": 2}, "indices": 4, "material": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}, nf], "scenes": [{"nodes": [0, 1]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    blob += bytes(-len(blob) % 4)
    g["buffers"][0]["byteLength"] = len(blob)
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


LUM = {"version": 1, "generator": "test", "frame": "gltf", "lights": [{"name": "F0", "position": [0, 4, 0], "color": [1, 0.6, 0.2], "intensity": 0.5, "radius": 6, "flicker": True}]}


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


ETAT = """() => { const v = window.__v; let off = null; v.model.traverse(o => { if (o.isMesh && o.material && o.material.map && o.material.userData.texAnim) off = o.material.map.offset.toArray(); });
  const s = v.spinInfo(), l = v.oarLightInfo().filter(x => x.flicker);
  return { off, q: s.length ? s[0].q : null, i: l.length ? l[0].intensity : null, base: l.length ? l[0].base : null }; }"""
SERIE = "async () => { const r = []; for (let k = 0; k < 10; k++) { r.push((" + ETAT + ")()); await new Promise(f => setTimeout(f, 120)); } return r; }"
CASES = """() => { const g = id => { const e = document.getElementById(id); return e ? { on: e.checked, vis: !e.closest('label').hidden && !document.getElementById('oarFx').hidden } : null; };
  return { tex: g('optOarTex'), spin: g('optOarSpin'), flicker: g('optOarFlicker') }; }"""


def bouge(serie, k):
    return len({json.dumps(e[k]) for e in serie}) > 1


async def page(br, url):
    o = await Onglet(br).ouvrir(url, init=None, viewer=False, viewport={"width": 900, "height": 650})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    return o


async def test_page():
    from playwright.async_api import async_playwright
    print("--- page")
    site = tmp / "site_fx"; site.mkdir()
    glb(site / "reg.glb"); glb(site / "vide.glb", anime=False)
    (tmp / "zx.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 10, "yaw": 0.0}]), encoding="utf-8")
    for n in ("reg", "vide"):
        out = site / (n + ".html")
        html(site / (n + ".glb"), "-o", out, "--modular", "--zones", tmp / "zx.json", "--no-sea")
        t = out.read_text(encoding="utf-8")
        a = "const viewer = createViewer("
        assert a in t
        out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    (site / "reg.lights.json").write_text(json.dumps(LUM), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await page(br, base + "reg.html")
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 10], yaw: 0 })")
            await o.pg.wait_for_function("window.__v.oarLightInfo().some(l => l.flicker && l.intensity > 0) && window.__v.spinInfo().length === 1", timeout=20000)
            await o.ev("document.getElementById('optsBtn').click()")
            c = await o.ev(CASES)
            rapport(all(c[k] and c[k]["on"] and c[k]["vis"] for k in c), "trois cases visibles et cochees par defaut", c)
            s = await o.ev(SERIE)
            rapport(bouge(s, "off") and bouge(s, "q") and bouge(s, "i"), "tout bouge : vignette, rotation, flamme", s[:2])
            await o.ev("document.getElementById('optOarSpin').click()")
            await o.pg.wait_for_timeout(300)
            s = await o.ev(SERIE)
            rapport(not bouge(s, "q") and s[0]["q"] == [0, 0, 0, 1] and bouge(s, "off") and bouge(s, "i"),
                    "objets qui tournent decoche : pose du fichier, arrete ; texture et flamme bougent encore", (s[0], s[-1]))
            await o.ev("document.getElementById('optOarTex').click()")
            await o.pg.wait_for_timeout(300)
            s = await o.ev(SERIE)
            ex = 0.5 / 32
            rapport(not bouge(s, "off") and abs(s[0]["off"][0] - (0.25 + ex)) < 1e-6 and abs(s[0]["off"][1] - (0.25 + ex)) < 1e-6,
                    "textures animees decoche : vignette de repos (5 : colonne 1, rangee 1), fixe", s[0]["off"])
            await o.ev("document.getElementById('optOarFlicker').click()")
            await o.pg.wait_for_timeout(300)
            s = await o.ev(SERIE)
            rapport(not bouge(s, "i") and abs(s[0]["i"] - s[0]["base"]) < 1e-9, "flammes qui vacillent decoche : intensite de base, fixe", (s[0]["i"], s[0]["base"]))
            st = await o.ev("JSON.parse(localStorage.getItem('glb2html_light'))")
            rapport(st and st.get("animTex") is False and st.get("spin") is False and st.get("flicker") is False, "choix retenus avec le rendu leger (pour tout le site)", st)
            await o.pg.reload()
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 10], yaw: 0 })")
            await o.pg.wait_for_function("window.__v.oarLightInfo().some(l => l.flicker && l.intensity > 0)", timeout=20000)
            await o.pg.wait_for_timeout(500)
            s = await o.ev(SERIE)
            await o.ev("document.getElementById('optsBtn').click()")
            c = await o.ev(CASES)
            rapport(not any(c[k]["on"] for k in c) and not bouge(s, "q") and not bouge(s, "off") and not bouge(s, "i"), "apres rechargement : cases decochees, rien ne bouge", (c, s[0]))
            await o.ev("document.getElementById('lightOn').click()")   # rendu leger coche : les trois restent decochees
            await o.ev("document.getElementById('lightOn').click()")   # decoche : valeurs normales, les trois recochees
            await o.pg.wait_for_timeout(400)
            c = await o.ev(CASES)
            s = await o.ev(SERIE)
            rapport(all(c[k]["on"] for k in c) and bouge(s, "q") and bouge(s, "off") and bouge(s, "i"), "rendu leger decoche : les trois recochees, tout bouge", c)
            await o.ev("document.getElementById('lightOn').click()")
            await o.pg.wait_for_timeout(400)
            c = await o.ev(CASES)
            rapport(not any(c[k]["on"] for k in c), "rendu leger coche : les trois decochees", c)
            rapport(not o.errs, "aucune erreur de page", o.errs)
            await o.ev("document.getElementById('lightOn').click()")
            o2 = await page(br, base + "vide.html")
            await o2.pg.wait_for_timeout(800)
            await o2.ev("document.getElementById('optsBtn').click()")
            rapport(await o2.ev("document.getElementById('oarFx').hidden === true"), "region sans animation OpenSim : groupe cache")
            rapport(not o2.errs, "aucune erreur de page (region sans animation)", o2.errs)
        finally:
            await br.close()
    srv.shutdown()


asyncio.run(test_page())
sys.exit(1 if h37.bad else 0)
