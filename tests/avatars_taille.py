#!/usr/bin/env python3
"""Tests 1.16.74 : taille libre de l'avatar (20 a 500 cm), quelle que soit sa forme.

 1. serveur : champ « cm » de hello, message « avcm », valeurs invalides ignorees, 175 jamais envoye, cadence, spectateur muet ;
 2. page : curseur, valeur tapee, retour a la taille prevue ; retenue pour chaque avatar et apres rechargement ; hauteur, nom, losange et vue ; assis : l'assise ne bouge pas ; l'autre visiteur voit la meme, aussi s'il arrive apres.
Non teste : Windows, Edge, telephone.   Lancer : python tests/avatars_taille.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, shutil, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region, assieds

MES = """autre => { const v = window.__v; let g = null; for (const x of v.scene.children) if (x.userData.bodyG && (x.userData.bodyG === v.monCorps) !== autre) g = x; if (!g) return null; g.updateMatrixWorld(true); const V = v.scene.position.constructor, u = g.userData;
  let a = Infinity, b = -Infinity; u.bodyG.traverse(o => { if (!o.isMesh) return; const P = o.geometry.attributes.position, p = new V(); for (let i = 0; i < P.count; i += 3) { if (o.isSkinnedMesh) o.getVertexPosition(i, p); else p.fromBufferAttribute(P, i); p.applyMatrix4(o.matrixWorld); a = Math.min(a, p.y); b = Math.max(b, p.y); } });
  const l = g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse); return { cm: u.cm, bas: a - g.position.y, haut: b - g.position.y, nom: l.position.y, los: u.beacon.position.y, oeil: v.camera.position.y - g.position.y, sit: !!u.sit }; }"""


async def serveur(port):
    import websockets
    print("--- 1. serveur"); url = f"ws://127.0.0.1:{port}"
    async def ouvre(n, **k):
        ws = await websockets.connect(url); await ws.send(json.dumps(dict({"t": "hello", "room": "tcm", "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.5):
        r = []
        try:
            while True:
                r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return r
    a, w = await ouvre("Alice", cm=70); b, w = await ouvre("Bob"); q = [x for x in w["peers"] if x["name"] == "Alice"]; rapport(q and q[0].get("cm") == 70, "taille de hello dans welcome", w["peers"])
    j = [m for m in await lire(a) if m.get("t") == "join"]; rapport(j and "cm" not in json.dumps(j[0]), "taille ordinaire : rien d'envoye", j)
    for x in (19, 501, 100.0, "100", True, None, [100]):
        await a.send(json.dumps({"t": "avcm", "cm": x})); await asyncio.sleep(0.05)
    rapport(not [m for m in await lire(b) if m.get("t") == "avcm"], "valeurs invalides ignorees")
    await a.send(json.dumps({"t": "avcm", "cm": 300})); await a.send(json.dumps({"t": "avcm", "cm": 310})); m = [m["cm"] for m in await lire(b) if m.get("t") == "avcm"]; rapport(m == [300], "changement diffuse, cadence limitee", m)
    s, _ = await ouvre("Zoe", spectator=True, cm=90); await s.send(json.dumps({"t": "avcm", "cm": 80})); rapport(not [m for m in await lire(b) if m.get("t") == "avcm"], "un spectateur ne diffuse rien")
    for ws in (a, b, s):
        await ws.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_cm"; site.mkdir(); region(site / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); await serveur(port); print("--- 2. page"); a = "const viewer = createViewer("
    html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "avt"); t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    shutil.copytree(DIST / "avatars", site / "avatars"); srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def met(v, x):
            await v.ev("x => { const e = document.getElementById('visAvSizeN'); e.value = x; e.dispatchEvent(new Event('change')); }", x); await v.pg.wait_for_timeout(250)
        async def autre(v, cm):
            for _ in range(60):
                r = await v.ev(MES, True)
                if r and r["cm"] == cm:
                    return r
                await v.pg.wait_for_timeout(200)
            return r
        async def clic(v, i):
            await v.ev("i => document.getElementById(i).click()", i); await v.pg.wait_for_timeout(900)
        try:
            v, q = Page(), Page(); await v.ouvrir(br, url, False); await q.ouvrir(br, url, False); await v.devant("Chaise", 3); await q.devant("Chaise", 5); await v.pg.wait_for_function("document.getElementById('visAvR_woman')", timeout=10000); await v.ev("window.__v.setView('tps')"); await v.pg.wait_for_timeout(400)
            n = await v.ev(MES, False); rapport(n["cm"] == 175 and abs(n["nom"] - 2.1) < 1e-6 and abs(n["los"] - 2.75) < 1e-6, "sans reglage : hauteurs de toujours", n)
            for i in ("visAvT0", "visAvT1", "visAvT2", "visAvT3", "visAvR_woman"):
                await clic(v, i)
                if i == "visAvR_woman":
                    await v.pg.wait_for_function("window.__v.monAvatar", timeout=20000)
                n = await v.ev(MES, False); await met(v, "0.7"); r = await v.ev(MES, False); k = 0.4
                rapport(r["cm"] == 70 and abs(r["haut"] - n["haut"] * k) < 0.04 and abs(r["bas"]) < 0.03 and abs(r["nom"] - 1.05) < 1e-6 and abs(r["los"] - 1.7) < 1e-6, i + " : 0,70 m, pieds au sol, nom et losange qui suivent", (n, r))
            r = await autre(q, 70); rapport(r and r["cm"] == 70 and r["haut"] < 0.8, "l'autre visiteur voit la meme taille", r)
            await met(v, "3"); r = await v.ev(MES, False); rapport(abs(r["haut"] - 3) < 0.1, "3 m", r); await v.ev("window.__v.setView('fps')"); await v.pg.wait_for_timeout(300); o = await v.ev("window.__v.camera.position.y"); await met(v, "0.7"); o2 = await v.ev("window.__v.camera.position.y"); rapport(o - o2 > 2, "la vue suit la taille", (o, o2)); await v.ev("window.__v.setView('tps')")
            await met(v, "99"); h = await v.ev("window.__v.myCm"); await met(v, "abc"); rapport(h == 500 and await v.ev("window.__v.myCm") == 500, "valeur hors bornes ramenee a 5 m, texte ignore", h)
            await v.ev("() => { const e = document.getElementById('visAvSize'); e.value = '0'; e.dispatchEvent(new Event('input')); }"); a0 = await v.ev("window.__v.myCm"); await clic(v, "visAvSize0"); rapport(a0 == 20 and await v.ev("window.__v.myCm") == 175, "curseur, puis retour a la taille prevue", a0)
            await met(v, "1.5"); await clic(v, "visAvT1"); r = await v.ev("window.__v.myCm"); await clic(v, "visAvR_woman"); rapport(r == 70 and await v.ev("window.__v.myCm") == 150, "chaque avatar garde la sienne", r)
            await v.pg.reload(); await v.pg.wait_for_function("window.__v && window.__v.monAvatar", timeout=60000); await v.pg.wait_for_timeout(500); rapport(await v.ev("[window.__v.myCm, document.getElementById('visAvSizeN').value]") == [150, "1.5"], "retenue apres rechargement", await v.ev("window.__v.myCm"))
            await v.devant("Chaise", 3); r = await autre(q, 150); rapport(r and r["cm"] == 150, "et de nouveau vue par l'autre", r); z = Page(); await z.ouvrir(br, url, False); await z.devant("Chaise", 5); r = await autre(z, 150); rapport(r and r["cm"] == 150, "un arrivant la voit aussi", r); await z.pg.close()
            HAN = "(() => { const v = window.__v, b = v.monCorps, o = b.getObjectByName('Hips'), V = v.scene.position.constructor; let g = b; while (g && !g.userData.bodyG) g = g.parent; g.updateMatrixWorld(true); return [g.userData.sit, o.getWorldPosition(new V()).y - g.position.y - 0.5]; })()"
            await v.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }"); await v.ev("window.__v.setView('fps')"); await met(v, "1.75"); await v.devant("Chaise", 3); await assieds(v, "Chaise", dy=0.35, dz=0.25); await v.ev("window.__v.setView('tps')"); await v.pg.wait_for_timeout(500); h = [await v.ev(HAN)]
            for x in ("0.7", "3"):
                await met(v, x); await v.pg.wait_for_timeout(300); h.append(await v.ev(HAN))
                if os.environ.get("TAILLE_PNG"):
                    await v.pg.screenshot(path=os.environ["TAILLE_PNG"] + x + ".png")
            rapport(all(k[0] for k in h) and h[0][1] > 0 and abs(h[1][1] - h[0][1] * 0.4) < 0.01 and abs(h[2][1] - h[0][1] * 3 / 1.75) < 0.01, "assis, petit ou grand : pose sur la meme assise", h)
            await v.pg.keyboard.press("Space"); await v.pg.wait_for_timeout(400); r = await v.ev(MES, False); rapport(abs(r["bas"]) < 0.1, "debout de nouveau : pieds au sol", r)
            faux = [x for x in v.o.errs + q.o.errs if "404" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
        finally:
            await br.close(); pres.kill(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
