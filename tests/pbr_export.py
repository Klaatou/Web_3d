#!/usr/bin/env python3
"""1.17.4 : un objet PBR exporte de la page garde ses images de metal, de rugosite, de relief et d'ombres, et la repetition de ses images ; importe, ou pose par une zone, il recoit les reflets metalliques.
Avant : seules l'image de couleur et l'image lumineuse etaient ecrites, l'objet devenait metallique partout, et noir faute de reflets (Chromium sans tete).
Prerequis : pip install pillow playwright. Lancer : python tests/pbr_export.py (apres python build.py)"""
import asyncio, io, json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
from PIL import Image
from glbfab import B, cube, CUBE_IDX


def png(c, c2):
    im = Image.new("RGB", (64, 64), c); im.paste(c2, (32, 0, 64, 64)); f = io.BytesIO(); im.save(f, "PNG"); return f.getvalue()


# couleur ; ombres (R), rugosite (V), metal (B) : metal a gauche seulement ; relief
IMAGES = [png((200, 60, 60), (60, 60, 200)), png((250, 80, 255), (120, 230, 0)), png((128, 128, 255), (160, 100, 240))]
PLACE = {"offset": [0.25, 0.5], "rotation": 0.3, "scale": [3, 2]}


def scene(p, seul=False):
    b = B(); J = b.j; J["images"], J["textures"] = [], []
    for k, d in enumerate(IMAGES):
        J["images"].append({"mimeType": "image/png", "bufferView": b.vue(d)}); J["textures"].append({"source": k})
    t = lambda i, **x: dict({"index": i, "extensions": {"KHR_texture_transform": PLACE}}, **x)
    J["extensionsUsed"] = ["KHR_texture_transform"]
    J["materials"] = [{"name": "tole", "pbrMetallicRoughness": {"baseColorTexture": t(0), "metallicRoughnessTexture": t(1), "metallicFactor": 1, "roughnessFactor": 0.8},
                       "normalTexture": t(2, scale=0.5), "occlusionTexture": t(1, strength=0.75)}, {"name": "sol", "pbrMetallicRoughness": {"baseColorFactor": [0.4, 0.5, 0.4, 1], "metallicFactor": 0}}]
    if not seul: b.noeud("Sol", b.mesh(cube(0, -0.5, 0, 40, 1, 40), CUBE_IDX, mat=1))
    b.noeud("Boule", b.mesh(cube(0, 0, 0, 1.6, 1.6, 1.6), CUBE_IDX, mat=0, uv=True), t=(0, 1.3, 0))
    b.ecrire(str(p))


MAT = """(nom => { const v = window.__v; let g = null, m = null; v.scene.traverse(o => { if (o.name === nom) g = o; }); if (!g) return null; g.traverse(o => { if (o.isMesh) m = o.material; });
  const t = x => x && [x.offset.x, x.offset.y, x.rotation, x.repeat.x, x.repeat.y, x.image.width]; return { met: m.metalness, rug: m.roughness, env: !!m.envMap, k: m.envMapIntensity, map: t(m.map), mr: t(m.metalnessMap), rr: t(m.roughnessMap), nm: t(m.normalMap), ns: Math.abs(m.normalScale.x), ao: t(m.aoMap), as: m.aoMapIntensity }; })"""
ECRAN = "(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(...p).project(v.camera), r = document.querySelector('canvas').getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"
TOUR = """(async () => { const r = await window.__v.pickExport(); if (!r || !r.data) return null; const u = new Uint8Array(r.data), n = new DataView(r.data).getUint32(12, true), j = JSON.parse(new TextDecoder().decode(u.subarray(20, 20 + n)));
  const i = await window.__v.importGLBFromFile(new File([r.data], r.name)); return { j, nom: i.name, ok: i.ok }; })()"""
pareil = lambda a, b: a and b and len(a) == len(b) and all(abs(x - y) < 1e-3 for x, y in zip(a, b))


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); scene(site / "r.glb"); scene(site / "objet.glb", True)
    (site / "z.json").write_text(json.dumps([{"id": "pose", "model": "objet.glb", "x": 6, "y": 0, "z": 0}]), encoding="utf-8")
    html(site / "r.glb", "-o", site / "r.html", "--modular", "--no-sea", "--no-merge-static", "--zones", site / "z.json")
    c = json.loads((site / "r.config.json").read_text(encoding="utf-8")); c["metalEnv"] = 60; (site / "r.config.json").write_text(json.dumps(c), encoding="utf-8")
    t = (site / "r.html").read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert a in t; (site / "r.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    http, port = serveur(site)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for comp in (True, False):
                n = "compresse" if comp else "ordinaire"
                pg = await (await br.new_context(locale="fr-FR", viewport={"width": 1000, "height": 700})).new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(f"http://127.0.0.1:{port}/r.html"); await pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=60000)
                if not comp: await pg.evaluate("document.getElementById('optExportComp').click()")
                c = await pg.evaluate("(() => { const o = window.__v.scene.getObjectByName('Boule'); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })()")
                await pg.evaluate(f"window.__v.walkStart({{ pos: [{c[0]}, {c[1] - 1.2}, {c[2] + 4}], yaw: 0 }})"); await pg.wait_for_function("window.__v.walking", timeout=15000); await pg.wait_for_timeout(700)
                await pg.evaluate("document.getElementById('padBtn').getAttribute('aria-pressed') === 'true' && document.getElementById('padBtn').click()"); await pg.wait_for_timeout(300)
                av = await pg.evaluate(MAT + "('Boule')"); x, y = await pg.evaluate(ECRAN + f"({json.dumps(c)})"); await pg.mouse.move(x, y); await pg.mouse.down(); await pg.wait_for_timeout(700); await pg.mouse.up(); await pg.wait_for_timeout(500)
                r = await pg.evaluate(TOUR); rapport(bool(r) and r["ok"] is True, n + " : exporte puis importe", r and r["ok"])
                if not r: continue
                m = r["j"]["materials"][0]; q = m["pbrMetallicRoughness"]; im = r["j"]["images"]; tx = r["j"]["textures"]
                rapport(all(k in q for k in ("baseColorTexture", "metallicRoughnessTexture")) and "normalTexture" in m and "occlusionTexture" in m and len(im) == 3, n + " : couleur, metal et rugosite, relief, ombres : trois images, celle qui sert deux fois ecrite une fois", m)
                rapport(all(im[tx[k["index"]]["source"]]["mimeType"] == "image/png" for k in (q["metallicRoughnessTexture"], m["normalTexture"])), n + " : mesures en PNG, jamais en JPEG", im)
                rapport("KHR_texture_transform" in r["j"]["extensionsUsed"] and "KHR_texture_transform" not in r["j"].get("extensionsRequired", []), n + " : repetition des images ecrite", r["j"].get("extensionsUsed"))
                ap = await pg.evaluate(MAT + f"({json.dumps(r['nom'])})")
                rapport(all(pareil(av[k], ap[k]) for k in ("map", "mr", "rr", "nm", "ao")) and pareil([av[k] for k in ("met", "rug", "ns", "as")], [ap[k] for k in ("met", "rug", "ns", "as")]) and ap["ns"] == 0.5 and ap["as"] == 0.75, n + " : la copie a la meme matiere que l'original", (av, ap))
                rapport(av["env"] and ap["env"] and abs(ap["k"] - 0.6) < 1e-6, n + " : la copie recoit les reflets metalliques", (av["env"], ap["env"], ap["k"]))
                z = await pg.evaluate("(() => { let k = 0, e = 0; window.__v.scene.traverse(o => { if (o.isMesh && o.material.name === 'tole') { k++; if (o.material.envMap) e++; } }); return [k, e]; })()")
                rapport(z == [2, 2], n + " : le modele pose par une zone aussi", z)
                rapport(not errs, n + " : aucune erreur", errs[:3]); await pg.close()
        finally:
            await br.close(); http.kill()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
