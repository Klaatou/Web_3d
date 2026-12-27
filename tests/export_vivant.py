#!/usr/bin/env python3
"""Test 1.15.280 : un objet exporte (Exporter) puis importe (Importer GLB) garde ce qui le fait vivre.

Chaque objet passe deux fois : export compresse (1.15.283, defaut) puis export ordinaire (case de Reglages decochee). Region : un buisson de deux prims souples (extras.flexi, une de six matieres) sur un pot ordinaire, une enseigne qui tourne (extras.spin) avec un enfant decale et un texte flottant, une flamme
a vignettes (material.extras.texAnim). Chaque objet est exporte par la page puis reimporte dans la meme page : fichier (extras, noeud qui tourne) et comportement (plie et bouge au vent,
tourne autour du meme axe, vignettes qui defilent, texte affiche, partie souple traversable, pot solide) ; un objet ordinaire n'a rien de plus. Non teste : Windows, Edge.
Prerequis : python build.py ; pip install playwright pillow. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/export_vivant.py
"""
import asyncio, io, json, math, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
from PIL import Image

COINS = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
FACES = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
R2 = math.sqrt(0.5)
FL = {"flexi": {"s": 3, "t": 1.0, "d": 2.0, "g": 0.3, "w": 2.0, "f": [0, 0, 0]}, "phantom": True}
ANIM = {"sx": 2, "sy": 2, "seq": [0, 1, 2, 3], "rate": 10, "rest": 0}


def glb(path):
    blob, views, accs = b"", [], []

    def view(data):
        nonlocal blob
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)}); blob += data + bytes(-len(data) % 4); return len(views) - 1

    def prim(h, faces, mat):
        p, uv, ix, no = [], [], [], []
        for f in faces:
            k = len(p); p += [tuple(COINS[i][q] * h[q] for q in range(3)) for i in f]; uv += [(0, 0), (1, 0), (1, 1), (0, 1)]; no += [tuple(sum(COINS[i][q] for i in f) / 4 for q in range(3))] * 4; ix += [k, k + 1, k + 2, k, k + 2, k + 3]
        P = lambda L: b"".join(struct.pack("<%df" % len(q), *q) for q in L)
        accs.append({"bufferView": view(P(p)), "componentType": 5126, "count": len(p), "type": "VEC3", "min": [min(q[i] for q in p) for i in range(3)], "max": [max(q[i] for q in p) for i in range(3)]})
        accs.append({"bufferView": view(P(uv)), "componentType": 5126, "count": len(uv), "type": "VEC2"})
        accs.append({"bufferView": view(struct.pack("<%dH" % len(ix), *ix)), "componentType": 5123, "count": len(ix), "type": "SCALAR"})
        accs.append({"bufferView": view(P(no)), "componentType": 5126, "count": len(no), "type": "VEC3"}); n = len(accs)   # normales : entrelacees dans un fichier compresse (1.15.283)
        return {"attributes": {"POSITION": n - 4, "TEXCOORD_0": n - 3, "NORMAL": n - 1}, "indices": n - 2, "material": mat}
    im = Image.new("RGB", (64, 64)); [im.paste(c, (32 * (i % 2), 32 * (i // 2), 32 * (i % 2) + 32, 32 * (i // 2) + 32)) for i, c in enumerate(((255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)))]
    b = io.BytesIO(); im.save(b, "PNG"); iv = view(b.getvalue())
    S = (0.2, 0.02, 0.5)
    meshes = [{"primitives": [prim(h, FACES, m)]} for h, m in (((40, 0.1, 40), 0), ((0.3, 0.2, 0.3), 0), (S, 0), ((0.5, 0.5, 0.05), 0), ((0.1, 0.1, 0.1), 0), ((0.4, 0.4, 0.02), 1))] + [{"primitives": [prim(S, [f], 0) for f in FACES]}]
    N = [{"mesh": 0, "name": "Sol"},
         {"mesh": 1, "name": "Buisson", "translation": [-5, 0.3, 0], "extras": {"phantom": False}, "children": [2, 3]},
         {"mesh": 2, "name": "FeuilleA", "translation": [0, 0.7, 0], "rotation": [-R2, 0, 0, R2], "extras": FL}, {"mesh": 6, "name": "FeuilleB", "translation": [0.2, 0.7, 0.1], "extras": FL},
         {"mesh": 3, "name": "Enseigne", "translation": [0, 1.5, 0], "extras": {"phantom": False, "spin": [0, 1.5, 0], "texts": [{"t": "Bonjour", "c": [255, 255, 255, 255], "h": 0.6, "r": 0.5}]}, "children": [5]},
         {"mesh": 4, "name": "Boule", "translation": [1, 0, 0], "extras": {"phantom": False}},
         {"mesh": 5, "name": "Flamme", "translation": [5, 1, 0], "extras": {"phantom": False}}]
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs, "meshes": meshes, "nodes": N, "images": [{"bufferView": iv, "mimeType": "image/png"}], "textures": [{"source": 0}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.5, 0.3, 1]}, "doubleSided": True}, {"pbrMetallicRoughness": {"baseColorFactor": [0.1, 0, 0.2, 1], "baseColorTexture": {"index": 0}}, "doubleSided": True, "extras": {"texAnim": ANIM}}], "scenes": [{"nodes": [0, 1, 4, 6]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera), r = document.querySelector('canvas').getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
CENTRE = "(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })"
# exporte l'objet clique, puis reimporte le fichier ; rend le JSON du fichier et le nom du groupe importe
TOUR = """(async () => { const r = await window.__v.pickExport(); if (!r || !r.data) return null; const u = new Uint8Array(r.data), n = new DataView(r.data).getUint32(12, true), j = JSON.parse(new TextDecoder().decode(u.subarray(20, 20 + n)));
  const i = await window.__v.importGLBFromFile(new File([r.data], r.name)); return { j, i }; })()"""
VIE = """(nom => { const v = window.__v, g = v.scene.getObjectByName(nom), dans = o => { for (let p = o; p; p = p.parent) if (p === g) return true; return false; }; g.updateWorldMatrix(true, true);
  const som = [], tours = [], cartes = []; g.traverse(o => { if (o.isMesh) { const p = o.geometry.attributes.position, q = v.camera.position.clone(); let m = [0, 0, 0]; for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); m[0] += q.x / p.count; m[1] += q.y / p.count; m[2] += q.z / p.count; }
      som.push([...m, p.count, o.userData.phantom === true]); if (o.material.userData.texAnim) cartes.push([o.material.map.offset.x, o.material.map.offset.y]); } });
  return { som, cartes }; })"""


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); glb(site / "r.glb"); html(site / "r.glb", "-o", site / "r.html", "--modular", "--no-sea", "--no-merge-static")
    t = (site / "r.html").read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert a in t; (site / "r.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    http, port = serveur(site)
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        try:
            for nom, comp in [(n, c) for c in (True, False) for n in ("Buisson", "Enseigne", "Flamme")]:
                print("--- " + nom + (", compresse" if comp else ", ordinaire"))
                pg = await (await br.new_context(locale="fr-FR", viewport={"width": 1000, "height": 700})).new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(f"http://127.0.0.1:{port}/r.html"); await pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
                rapport(await pg.evaluate("document.getElementById('optExportComp').checked && !document.getElementById('optExportComp').closest('label').hidden"), "case de Reglages : cochee par defaut")
                if not comp:
                    await pg.evaluate("document.getElementById('optExportComp').click()")
                c = await pg.evaluate(CENTRE + f"('{nom}')"); sol = (await pg.evaluate(CENTRE + "('Sol')"))[1] + 0.1
                await pg.evaluate(f"window.__v.walkStart({{ pos: [{c[0]}, {sol}, {c[2] + 4}], yaw: 0 }})"); await pg.wait_for_function("window.__v.walking", timeout=15000); await pg.wait_for_timeout(700)
                await pg.evaluate("document.getElementById('padBtn').getAttribute('aria-pressed') === 'true' && document.getElementById('padBtn').click()"); await pg.wait_for_timeout(300)   # les fleches a l'ecran couvriraient le pot
                x, y = await pg.evaluate(ECRAN + f"([{c[0]}, {c[1]}, {c[2] + (0.3 if nom == 'Buisson' else 0)}])"); await pg.mouse.move(x, y); await pg.mouse.down(); await pg.wait_for_timeout(700); await pg.mouse.up(); await pg.wait_for_timeout(500)   # clic long : depuis la 1.16.45, un clic court eteint la flamme
                r = await pg.evaluate(TOUR)
                rapport(bool(r) and r["i"].get("ok") is True, "exporte puis importe", (r and r["i"], (x, y), await pg.evaluate("document.getElementById('nameTag').textContent")))
                if not r or not r["i"].get("ok"):
                    continue
                rapport(("EXT_meshopt_compression" in r["j"].get("extensionsRequired", [])) == comp and len(r["j"]["buffers"]) == (2 if comp else 1), "fichier compresse ou non, selon la case", r["j"].get("extensionsRequired"))
                g, J = r["i"]["name"], r["j"]; await pg.wait_for_timeout(2500)
                serie = []
                for _ in range(8):
                    serie.append(await pg.evaluate(VIE + f"({json.dumps(g)})")); await pg.wait_for_timeout(330)
                bouge = lambda k: max(math.dist(serie[0]["som"][k][:3], s["som"][k][:3]) for s in serie)
                if nom == "Buisson":
                    fl = [n for n in J["nodes"] if "flexi" in (n.get("extras") or {})]
                    rapport(len(fl) == 7 and all(n["extras"] == FL for n in fl), "fichier : reglages souples et « traversable » sur les parties souples", [n.get("extras") for n in J["nodes"]])
                    s0 = serie[0]["som"]; ph = [k for k, s in enumerate(s0) if s[4]]; so = [k for k, s in enumerate(s0) if not s[4]]
                    rapport(len(ph) == 7 and len(so) == 1, "importe : feuilles traversables, pot solide", s0)
                    rapport(max(bouge(k) for k in ph) > 0.004 and bouge(so[0]) < 1e-6, "importe : les feuilles bougent au vent, pas le pot", [round(bouge(k), 4) for k in range(len(s0))])
                    rapport(any(s0[k][3] > 24 for k in ph), "importe : prims redecoupees (elles plient)")
                if nom == "Enseigne":
                    sp = [n for n in J["nodes"] if "spin" in (n.get("extras") or {})]
                    rapport(len(sp) == 1 and math.dist(sp[0]["extras"]["spin"], [0, 1.5, 0]) < 1e-6 and len(sp[0]["children"]) == 2, "fichier : un noeud qui tourne, ses deux parties dessous", J["nodes"])
                    d = [[math.dist(s["som"][0][:3], s["som"][1][:3]) for s in serie], [s["som"][1][1] - s["som"][0][1] for s in serie]]
                    rapport(max(bouge(0), bouge(1)) > 0.5 and min(bouge(0), bouge(1)) < 1e-3 and max(d[0]) - min(d[0]) < 1e-3 and abs(d[0][0] - 1) < 1e-3 and max(map(abs, d[1])) < 1e-3, "importe : la boule tourne autour de l'enseigne, a 1 m, a plat", d)
                    rapport([n["extras"]["texts"][0]["t"] for n in J["nodes"] if "texts" in (n.get("extras") or {})] == ["Bonjour"], "fichier : le texte flottant, une seule fois")
                    rapport(await pg.evaluate("(g => { let n = 0; window.__v.scene.traverse(o => { if (o.userData.floatText) n++; }); return n; })()") >= 2, "importe : texte flottant affiche (l'original et la copie)")
                if nom == "Flamme":
                    rapport([m.get("extras") for m in J["materials"]] == [{"texAnim": ANIM}], "fichier : vignettes de la matiere", J["materials"])
                    m = J["materials"][0]; rapport(math.dist(m["pbrMetallicRoughness"]["baseColorFactor"], [0.1, 0, 0.2, 1]) < 1e-3 and "baseColorTexture" in m["pbrMetallicRoughness"] and m.get("doubleSided") is True, "fichier : teinte sur la texture et deux faces (1.16.33)", m)
                    rapport(len({tuple(s["cartes"][0]) for s in serie}) >= 2, "importe : les vignettes defilent", [s["cartes"] for s in serie])
                    rapport(all("extras" not in n for n in J["nodes"]), "partie ordinaire : rien de plus dans le fichier", J["nodes"])
                rapport(not errs, "aucune erreur JavaScript", errs)
                await pg.close()
        finally:
            await br.close()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
