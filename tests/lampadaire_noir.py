#!/usr/bin/env python3
"""Tests 1.15.267 : une face lumineuse d'un objet qui eclaire garde sa texture et sa couleur (vraie page, Chromium sans tete).

Quatre panneaux lumineux, lumiere orange : Noir (texture presque noire), Damier (texture rouge et bleue), Brun (couleur, sans texture), Blanc (ni texture ni couleur).
 1. Lumieres cochee : Noir reste noir, Damier garde ses deux couleurs, Brun reste brun, Blanc prend la couleur de la lumiere ;
 2. Lumieres decochee puis recochee : matieres d'origine, puis le meme rendu ; aucune erreur de page.
Prerequis : pip install playwright ; python build.py avant. Lancer : python tests/lampadaire_noir.py
"""
import asyncio, functools, http.server, json, os, struct, sys, threading, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def png(px, w, h):
    c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + c(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(sum(px[y * w:(y + 1) * w], ())) for y in range(h)))) + c(b"IEND", b"")


def region(path):
    blob, views, accs = b"", [], []
    def add(d, **a):
        nonlocal blob
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(d)}); blob += d + bytes(-len(d) % 4)
        if a: accs.append({"bufferView": len(views) - 1, **a})
        return len(views) - 1
    add(struct.pack("<12f", -2, -2, 0, 2, -2, 0, 2, 2, 0, -2, 2, 0), componentType=5126, count=4, type="VEC3", min=[-2, -2, 0], max=[2, 2, 0]); add(struct.pack("<12f", *([0, 0, 1] * 4)), componentType=5126, count=4, type="VEC3")
    add(struct.pack("<8f", 0, 1, 1, 1, 1, 0, 0, 0), componentType=5126, count=4, type="VEC2"); add(struct.pack("<6H", 0, 1, 2, 0, 2, 3), componentType=5123, count=6, type="SCALAR")
    im = [add(png([(12, 12, 12)] * 16, 4, 4)), add(png([(200, 0, 0), (0, 0, 200)], 2, 1))]
    M = lambda n, **k: {"name": n, "doubleSided": True, "pbrMetallicRoughness": {"metallicFactor": 0, **k}}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs, "images": [{"bufferView": i, "mimeType": "image/png"} for i in im], "textures": [{"source": 0, "sampler": 0}, {"source": 1, "sampler": 0}],
         "samplers": [{"magFilter": 9728, "minFilter": 9728}], "materials": [M("noir", baseColorTexture={"index": 0}), M("damier", baseColorTexture={"index": 1}), M("brun", baseColorFactor=[0.1, 0.04, 0.01, 1]), M("blanc")],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": i}]} for i in range(4)],
         "nodes": [{"mesh": i, "name": n, "translation": [i * 6 - 9, 3, 0]} for i, n in enumerate(("Noir", "Damier", "Brun", "Blanc"))], "scenes": [{"nodes": [0, 1, 2, 3]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    lum = {"version": 1, "generator": "essai", "frame": "gltf", "lights": [{"name": n["name"], "position": n["translation"], "color": [1, 0.5, 0], "intensity": 0.5, "radius": 5, "falloff": 1, "cutoff": 0, "invisible": False, "faces": [0]} for n in g["nodes"]]}
    path.with_suffix(".lights.json").write_text(json.dumps(lum), encoding="utf-8")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


MAT = "(() => { const r = {}; window.__v.scene.traverse(o => { if (o.isMesh && ['Noir', 'Damier', 'Brun', 'Blanc'].includes(o.name)) r[o.name] = [o.material.color.getHexString(), o.material.emissive.getHexString(), o.material.emissiveMap ? (o.material.emissiveMap === o.material.map ? 'sa texture' : 'autre') : null, o.material.emissiveIntensity]; }); return r; })()"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_lampe"; site.mkdir(); region(site / "reg.glb"); html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--no-sea")
    t = (site / "reg.html").read_text(encoding="utf-8"); m = "const viewer = createViewer("; assert m in t; (site / "reg.html").write_text(t.replace(m, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/reg.html", init=None, viewer=False); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            await o.pg.wait_for_function("window.__v.oarGlowInfo && window.__v.oarGlowInfo().length === 4", timeout=20000); await o.pg.wait_for_timeout(600)
            a = await o.ev(MAT)
            rapport(a["Noir"] == ["000000", "ff8000", "sa texture", 1] and a["Damier"][2] == "sa texture", "faces texturees : dessinees avec leur texture", a)
            rapport(a["Brun"][1] == a["Brun"][0] and a["Brun"][2] is None, "Brun (sans texture) : garde sa couleur", a["Brun"])
            rapport(a["Blanc"] == ["ffffff", "ff8000", None, 0.5], "Blanc : couleur de la lumiere, comme avant", a["Blanc"])
            async def case(on): await o.ev("(on => { const c = document.getElementById('spots') || [...document.querySelectorAll('input[type=checkbox]')].find(c => /Lumi/.test((c.closest('label') || c.parentElement).textContent)); if (c.checked !== on) c.click(); })(%s)" % ("true" if on else "false")); await o.pg.wait_for_timeout(700)
            await case(False); b = await o.ev(MAT); rapport(b["Noir"] == ["ffffff", "000000", None, 1] and b["Damier"][:3] == ["ffffff", "000000", None] and b["Blanc"][:2] == ["ffffff", "000000"], "Lumieres decochee : matieres d'origine", b)
            await case(True); c = await o.ev(MAT); rapport(c == a, "recochee : meme rendu", c)
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close(); srv.shutdown()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
asyncio.run(main()); sys.exit(1 if h37.bad else 0)
