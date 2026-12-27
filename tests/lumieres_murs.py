#!/usr/bin/env python3
"""Tests 1.15.278 et 1.15.279 : murs qui arretent les lumieres de l'OAR (case « Murs qui arretent la lumiere des lampes »).

Une maison fermee (sol, toit, quatre murs dont un perce d'une fenetre avec sa vitre), une lampe a l'interieur dans son abat-jour, de nuit. Points du decor lus dans l'image, a l'ecran :
murs en pleine lumiere (fullbright), foyer a 8 cm d'un mur, plancher a 12 cm du terrain, canape (cas de la region This_n_That, 1.15.279) ;
dehors derriere un mur : plus de lumiere ; dedans : inchange (abat-jour et bureau compris) ; dehors devant la vitre : eclaire ; mur retire puis remis : la lumiere sort, puis non ;
case decochee : comme avant ; avec et sans fusion (mergeStatic) ; rien n'est redessine quand rien ne change ; aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique. Prerequis : python build.py ; pip install playwright pillow. Lancer : python tests/lumieres_murs.py
"""
import asyncio, functools, http.server, io, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *

IDX = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
# maison de 8 m sur 6 m, haute de 3 m ; fenetre dans le mur x = 4, de z = -1,5 a 1,5 et de y = 1 a 2,2
OBJ = [("terrain", (-30, -0.4, -30, 30, -0.12, 30), 1), ("plancher", (-4, 0, -3, 4, 0.05, 3), 1), ("toit", (-4.1, 3, -3.1, 4.1, 3.1, 3.1), 1),
       ("paroi nord", (-4, 0, -3.1, 4, 3, -3), 1), ("paroi sud", (-4, 0, 3, 4, 3, 3.1), 1), ("paroi ouest", (-4.1, 0, -3.1, -4, 3, 3.1), 1),
       ("est bas", (4, 0, -3.1, 4.1, 1, 3.1), 1), ("est haut", (4, 2.2, -3.1, 4.1, 3, 3.1), 1), ("est a", (4, 1, -3.1, 4.1, 2.2, -1.5), 1), ("est b", (4, 1, 1.5, 4.1, 2.2, 3.1), 1),
       ("vitre", (4.02, 1, -1.5, 4.08, 2.2, 1.5), 0.2),
       ("canape", (-2.4, 0.05, 1.7, 0.2, 1, 2.6), 1), ("L1", (-3.94, 1.25, -0.02, -3.9, 1.29, 0.02), 1),
       ("abat-jour", (0.6, 1.2, -0.4, 1.4, 1.9, 0.4), 1), ("L0", (0.95, 1.55, -0.05, 1.05, 1.65, 0.05), 1)]
LUM = {"version": 1, "generator": "test", "frame": "gltf", "lights": [{"name": "L0", "position": [1, 1.6, 0], "color": [1, 1, 1], "intensity": 1, "radius": 12, "falloff": 0.5},
    {"name": "L1", "position": [-3.92, 1.27, 0], "color": [1, 1, 1], "intensity": 0.8, "radius": 4, "falloff": 0.25}],
    "bright": [{"name": n, "position": [round((b[0] + b[3]) / 2, 3), round((b[1] + b[4]) / 2, 3), round((b[2] + b[5]) / 2, 3)], "faces": [0]} for n, b, a in OBJ if n.startswith(("paroi", "est ", "toit", "plancher"))]}


def maison(path):
    blob, views, accs, meshes, nodes = b"", [], [], [], []
    for i, (nom, (x0, y0, z0, x1, y1, z1), alpha) in enumerate(OBJ):
        c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]
        if nom == "L0":
            c = [1, 1.6, 0]
        if nom == "L1":
            c = [-3.92, 1.27, 0]
        v = [(x - c[0], y - c[1], z - c[2]) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        pos, ind = b"".join(struct.pack("<3f", *q) for q in v), struct.pack("<36H", *IDX)
        views += [{"buffer": 0, "byteOffset": len(blob), "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(blob) + len(pos), "byteLength": len(ind)}]
        blob += pos + ind
        accs += [{"bufferView": 2 * i, "componentType": 5126, "count": 8, "type": "VEC3", "min": list(v[0]), "max": list(v[7])}, {"bufferView": 2 * i + 1, "componentType": 5123, "count": 36, "type": "SCALAR"}]
        meshes.append({"primitives": [{"attributes": {"POSITION": 2 * i}, "indices": 2 * i + 1, "material": 0 if alpha == 1 else 1}]})
        nodes.append({"mesh": i, "name": nom, "translation": c})
    mat = lambda a: {"name": "m", "doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.6, 0.6, 0.6, a], "metallicFactor": 0, "roughnessFactor": 1}}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs, "meshes": meshes, "nodes": nodes,
         "materials": [mat(1), dict(mat(0.2), alphaMode="BLEND")], "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


# points du terrain (repere du GLB) vus de dessus, tout ce qui depasse 0,3 m de haut est coupe par le plan proche de la camera : dehors au nord, au sud, a l'ouest ; devant la fenetre ; dedans
PTS = {"nord": (0, 0, -4), "sud": (0, 0, 4), "ouest": (-5.2, 0, 0), "fenetre": (10.5, 0, 0), "dedans": (-2.5, 0.05, 1), "dedans2": (2.8, 0.05, -2), "pied": (-4.27, -0.12, 0), "canape": (-1.1, 0.05, 2.8), "loin": (-14, 0, -14)}
ANGLE = {f"angle{i}": (-3.85, 0.05, -2.8 + 0.15 * i) for i in range(38)}   # dedans, a 15 cm du mur ouest (au ras du mur, des points isoles de 1 a 2 cm restent possibles)
PTS.update(ANGLE)
PHOTO = """async pts => { const v = window.__v, c = v.camera, T = c.position.constructor, L = v.oarLightInfo().find(l => Math.abs(l.distance - 12) < 0.01).pos, dx = L[0] - 1, dy = L[1] - 1.6, dz = L[2];
  const cam = c.clone(); cam.aspect = 1; cam.fov = 40; cam.near = 44.7; cam.updateProjectionMatrix(); cam.position.set(dx, dy + 45, dz + 0.01); cam.lookAt(new T(dx, dy, dz)); cam.updateMatrixWorld(true);
  const r = v.renderer, W = r.domElement.width, H = r.domElement.height, gl = r.getContext(), out = {};
  r.render(v.scene, cam);
  for (const k in pts) { const p = new T(pts[k][0] + dx, pts[k][1] + dy, pts[k][2] + dz).project(cam), b = new Uint8Array(4 * 9); gl.readPixels(Math.round((p.x + 1) / 2 * W) - 1, Math.round((p.y + 1) / 2 * H) - 1, 3, 3, gl.RGBA, gl.UNSIGNED_BYTE, b); let s = 0; for (let i = 0; i < 9; i++) s += b[4 * i]; out[k] = Math.round(s / 9); }
  return out; }"""


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); maison(site / "m.glb")
    PLUS = dict(LUM, lights=[{"name": f"p{i}", "position": [-6 + (i % 10) * 1.3, 25 + i // 10, 0], "color": [1, 1, 1], "intensity": 0.01, "radius": 0.2} for i in range(40)] + LUM["lights"])   # 1.15.294 : 40 lampes de plus : celles de la maison passent apres la vingtieme
    for nom in ("m1", "m0", "m40"):
        html(site / "m.glb", "-o", site / (nom + ".html"), "--modular", "--no-sea", "--oar-light", "1")      # 1.16.42 : 0.2 par defaut
        t = (site / (nom + ".html")).read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert a in t
        (site / (nom + ".html")).write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
        c = site / (nom + ".config.json"); j = json.loads(c.read_text(encoding="utf-8")); j["night"] = True; j["mergeStatic"] = nom == "m1"; c.write_text(json.dumps(j), encoding="utf-8")
        (site / (nom + ".lights.json")).write_text(json.dumps(PLUS if nom == "m40" else LUM), encoding="utf-8")
        if nom == "m40":
            j["oarMaxLights"] = 60; c.write_text(json.dumps(j), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for nom in ("m0", "m1", "m40"):
                print("--- " + {"m1": "avec fusion", "m0": "sans fusion", "m40": "sans fusion, 42 lampes"}[nom])
                pg = await (await br.new_context(viewport={"width": 700, "height": 700}, locale="fr-FR")).new_page()
                errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "favicon" not in m.text and "404" not in m.text else None)
                await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{nom}.html")
                await pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.oarWallInfo().on", timeout=60000)
                rapport(bool(await pg.evaluate("window.__v.mergeStats()")) == (nom == "m1"), "fusion : " + ("active" if nom == "m1" else "inactive"), await pg.evaluate("window.__v.mergeStats()"))
                await pg.wait_for_timeout(1500)
                if nom == "m40":
                    rg = await pg.evaluate("window.__v.oarLightInfo().findIndex(l => Math.abs(l.distance - 12) < 0.01)")
                    rapport(rg >= 20, "la lampe de la maison est au-dela de la vingtieme", rg)
                avec = await pg.evaluate(PHOTO, PTS); s1 = await pg.evaluate("window.__v.oarWallInfo().ms")
                await pg.wait_for_timeout(1500)
                rapport(await pg.evaluate("window.__v.oarWallInfo().ms") == s1, "rien ne change : rien n'est redessine")
                await pg.evaluate("document.getElementById('optsBtn').click()")
                vis = await pg.evaluate("(() => { const e = document.getElementById('optOarWalls'); return [e.checked, !e.closest('label').hidden && !document.getElementById('oarFx').hidden]; })()")
                rapport(vis == [True, True], "case visible et cochee", vis)
                await pg.evaluate("document.getElementById('optOarWalls').click()")
                await pg.wait_for_function("!window.__v.oarWallInfo().on", timeout=5000)
                sans = await pg.evaluate(PHOTO, PTS)
                nuit = avec["loin"]
                rapport(all(sans[k] > nuit + 15 for k in PTS if k in ("nord", "sud", "ouest", "pied", "canape", "fenetre")), "case decochee : la lampe eclaire a travers les murs, comme avant")
                rapport(all(abs(avec[k] - nuit) <= 2 for k in ("nord", "sud", "ouest", "pied")), "derriere les murs : plus de lumiere", {k: (avec[k], nuit) for k in ("nord", "sud", "ouest", "pied")})
                rapport(all(abs(avec[k] - sans[k]) <= 2 for k in ("canape",)), "derriere le canape : pas d'ombre, un meuble n'est pas un mur")
                rapport(all(abs(avec[k] - sans[k]) <= 3 for k in ANGLE), "pied du mur, dedans : pas de bande noire", {k: (avec[k], sans[k]) for k in ANGLE if abs(avec[k] - sans[k]) > 3})
                rapport(abs(avec["fenetre"] - sans["fenetre"]) <= 2, "devant la vitre : la lumiere passe", (avec["fenetre"], sans["fenetre"]))
                await pg.evaluate("document.getElementById('optOarWalls').click()")
                await pg.wait_for_function("window.__v.oarWallInfo().on", timeout=5000)
                if nom == "m0":
                    M = "dy => window.__v.model.traverse(o => { if (o.name === 'paroi_nord') { o.position.y += dy; o.updateMatrix(); o.updateMatrixWorld(true); } })"
                    await pg.evaluate(M, 20); await pg.wait_for_timeout(1500); a = (await pg.evaluate(PHOTO, PTS))["nord"]
                    await pg.evaluate(M, -20); await pg.wait_for_timeout(1500); b = (await pg.evaluate(PHOTO, PTS))["nord"]
                    rapport(abs(a - sans["nord"]) <= 2 and abs(b - nuit) <= 2, "mur retire : la lumiere sort ; remis : non", (a, b))
                    await pg.evaluate("window.__v.model.traverse(o => { if (o.name === 'paroi_nord') { o.userData.spinning = true; o.userData.porte = true; } })"); await pg.wait_for_timeout(1500)
                    c = (await pg.evaluate(PHOTO, PTS))["nord"]; await pg.evaluate("window.__v.model.traverse(o => { if (o.name === 'paroi_nord') o.userData.porte = false; })"); await pg.wait_for_timeout(1500)
                    d = (await pg.evaluate(PHOTO, PTS))["nord"]
                    rapport(abs(c - nuit) <= 2 and abs(d - sans["nord"]) <= 2, "porte qui s'ouvre : arrete la lumiere ; objet qui tourne : ignore", (c, d))
                rapport(not errs, "aucune erreur de page", errs)
                await pg.close()
        finally:
            await br.close(); srv.shutdown()

if __name__ == "__main__":
    asyncio.run(main()); sys.exit(1 if resultat() else 0)
