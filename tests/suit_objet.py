#!/usr/bin/env python3
"""Tests 1.16.52 : particules et lampes de l'OAR qui suivent leur objet.

 Fumee d'une partie invisible (reconnue par la boite de l'objet) et phare d'une partie visible (par son nom) : objet conduit, chez l'autre visiteur et un arrivant aussi ; direction du jet tournee avec lui ; une fumee
 voisine ne bouge pas ; objet efface : plus de fumee ni de phare, restaure : elles reviennent. Exports : objet seul puis import, region ou tuile puis fichier ouvert ailleurs. Un seul GLB, puis tuiles.
Non teste : Windows, Edge, objets a mouvement programme. Lancer : python tests/suit_objet.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, shutil, subprocess, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler

dort = lambda v, n: v.pg.wait_for_timeout(n)
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
S = "Object.fromEntries(window.__v.psSources().map(q => [q.name, q]))"
LAMPE = "(window.__v.marksList(['lamp'], 30).find(m => m.n === 'Banc_forme') || {}).p"
BANC = "(() => { const o = window.__v.scene.getObjectByName('Banc'), p = o.getWorldPosition(window.__v.camera.position.clone()), q = o.getWorldQuaternion(window.__v.camera.quaternion.clone()); return { p: p.toArray(), fx: window.__v.camera.position.clone().set(1.1, 0.1, 0).applyQuaternion(q).add(p).toArray() }; })()"
POSE = "(t => { const v = window.__v; v.carryToggle(); })"


def src(nom, pos, **k):
    return dict({"name": nom, "uuid": "x", "position": pos, "rotation": [0, 0, 0, 1], "pattern": "angle", "burstRate": 0.05, "burstCount": 2, "burstRadius": 0, "speed": [1, 1], "angle": [0, 0], "newAngle": True, "objectRelative": False, "srcMaxAge": 0, "startAge": 0,
                 "omega": [0, 0, 0], "accel": [0, 0, 0], "maxAge": 0.5, "startColor": [1, 1, 1, 1], "endColor": [1, 1, 1, 0], "startScale": [0.2, 0.2], "endScale": [0.2, 0.2], "flags": [], "texture": None}, **k)


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("

    def pose(s, src_, salon):
        html(*src_, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon); f = s / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
        sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"

    async def va(v, z=3):
        await v.ev("(z => { const p = window.__v.camera.position.clone(); window.__v.scene.getObjectByName('Banc').getWorldPosition(p); window.__v.teleportTo([p.x, p.y, p.z + z], 0); })(%s)" % z); await dort(v, 500); v.base = {"Banc": (await v.etat("Banc"))["p"]}

    async def juste(v):   # la fumee est a 1,1 m a droite du centre du banc, dans son repere
        s, b, l = await v.ev(S), await v.ev(BANC), await v.ev(LAMPE); E = await v.ev("window.__v.psSources().filter(q => q.name === 'Echappement')"); return any(math.dist(q["w"], b["fx"]) < 0.05 and q["suit"] for q in E) and l is not None and math.dist(l, b["p"]) < 0.05, (s, b, l)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("--- page :", mode); s = tmp / ("su_" + mode); s.mkdir(); A.region(s / "reg.glb"); g = [s / "reg.glb"]; (s / "reg.particles").mkdir(); (s / "reg.particles" / "f.png").write_bytes(PNG)
                (s / "reg.particles.json").write_text(json.dumps({"version": 1, "frame": "gltf", "sources": [src("Echappement", [104.1, 10.35, -100], texture="f.png"), src("Voisine", [103, 10.3, -98.6])]}), encoding="utf-8")
                (s / "reg.lights.json").write_text(json.dumps({"version": 1, "frame": "gltf", "lights": [{"name": "Banc_forme", "position": [103, 10.25, -100], "color": [1, 1, 1], "intensity": 1, "radius": 6, "falloff": 1}]}), encoding="utf-8")
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); g = ["--tiles", s / "reg.tiles.json"]
                url = pose(s, g, "su" + mode); v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await w.devant("Oblique", 6); await v.devant("Banc", 3); await dort(v, 900); s0 = await v.ev(S); l0 = await v.ev(LAMPE); rapport(set(s0) == {"Echappement", "Voisine"} and not s0["Echappement"]["suit"] and l0, T("au depart : a leur place, pas encore rattachees"), (s0, l0))
                await v.bulle("Banc", dy=0.2); await v.bouton("drive"); await dort(v, 600); await v.pg.keyboard.down("ArrowUp"); await dort(v, 900); await v.pg.keyboard.down("ArrowLeft"); await dort(v, 700); await v.pg.keyboard.up("ArrowLeft"); await v.pg.keyboard.up("ArrowUp"); await dort(v, 3000)
                ok, x = await juste(v); b = x[1]; d = math.dist(b["p"], [q for q in v.base["Banc"]]); rapport(ok and d > 1.5, T("conduit : la fumee et le phare suivent, tournes avec lui"), (d, x)); rapport(math.dist(x[0]["Voisine"]["w"], s0["Voisine"]["w"]) < 0.01 and not x[0]["Voisine"]["suit"], T("la fumee voisine reste en place"), x[0])
                await v.ev("window.__v.driving && window.__v.driveToggle()"); await dort(v, 900); ok, x = await juste(v); rapport(ok, T("pose : toujours a sa place sur lui"), x); ok, x = await juste(w); rapport(ok, T("chez l'autre visiteur aussi"), x); u = await Page().ouvrir(br, url, False); await dort(u, 1500); ok, x = await juste(u); rapport(ok, T("chez un arrivant aussi"), x); await u.pg.close()
                await v.devant("Oblique", 9)

                # exports
                await va(v); await v.bulle("Banc", dy=0.2); d = await v.export("pickExport()"); import struct; n = struct.unpack("<I", d[12:16])[0]; J = json.loads(d[20:20 + n]); e = J["scenes"][0]["extras"]; rapport(len(e.get("particles", [])) == 1 and e["particleTextures"]["f.png"].startswith("data:image/png"), T("objet exporte seul : sa fumee et l'image dans le fichier"), str(e)[:400])
                await v.ev("document.getElementById('nameTag').hidden = true"); await v.ev("(async a => { await window.__v.importGLBFromFile(new File([new Uint8Array(a)], 'essai.glb')); })(%s)" % json.dumps(list(d))); await dort(v, 1200); await v.ev("window.__v.moving && window.__v.carryToggle()"); await dort(v, 900)
                x = await v.ev("window.__v.psSources().filter(q => q.name === 'Echappement')"); o = await v.ev("(() => { let o = null; window.__v.scene.traverse(q => { if (q.userData.importRef) o = q; }); return o.getWorldPosition(window.__v.camera.position.clone()).toArray(); })()"); rapport(len(x) == 2 and all(q["n"] > 0 for q in x) and math.dist(x[1]["w"], o) < 2, T("importe : il fume aussi"), (x, o))
                if mode == "un": F = {"reg.glb": await v.export("pickExportFull()")}
                else:
                    z = bytes(await v.ev("(async () => { const r = await window.__v.exportModifiedTiles(); return Array.from(new Uint8Array(await r.blob.arrayBuffer())); })()")); Z = zipfile.ZipFile(io.BytesIO(z)); F = {n.replace("-modifie", ""): Z.read(n) for n in Z.namelist()}
                s2 = tmp / ("su2_" + mode); shutil.copytree(s, s2); (s2 / "index.html").unlink()
                for n, d in F.items(): (s2 / n if mode == "un" else next(s2.glob("**/" + n))).write_bytes(d)
                u = await Page().ouvrir(br, pose(s2, [s2 / "reg.glb"] if mode == "un" else ["--tiles", s2 / "reg.tiles.json"], "sub" + mode), True); await dort(u, 2500); ok, x = await juste(u); y = await u.ev("window.__v.psSources().length"); rapport(ok and y == 3, T("fichier exporte ouvert ailleurs : fumee et phare a la nouvelle place, objet importe compris"), (x, y)); rapport(not u.o.errs, T("aucune erreur"), u.o.errs); await u.pg.close()

                # effacer
                await va(v, 4); b = await v.bulle("Banc", dy=0.2)
                if b["txt"].startswith("import"): await v.bouton("delete"); await dort(v, 600); await v.ev("document.getElementById('nameTag').hidden = true"); await va(v, 4); await v.bulle("Banc", dy=0.2)   # la copie importee est a 36 cm : elle cachait le banc
                await v.bouton("delete"); await dort(v, 1500); x = await v.ev("window.__v.psSources()[0].n"); l = await v.ev(LAMPE); y = await w.ev("window.__v.psSources()[0].n"); rapport(x == 0 and y == 0 and l is None, T("efface : plus de fumee ni de phare, pour tous"), (x, y, l)); await v.ev("window.__v.restoreAllDeleted()"); await dort(v, 1200); x = await v.ev("window.__v.psSources()[0].n"); rapport(x > 0, T("restaure : elle revient"), x)
                rapport(not v.o.errs and not w.o.errs, T("aucune erreur de page"), (v.o.errs, w.o.errs)); await v.pg.close(); await w.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
