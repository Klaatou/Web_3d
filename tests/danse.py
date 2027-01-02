#!/usr/bin/env python3
"""Tests 1.16.77 : orbe de danse.

 1. serveur : objdance (createur seulement, valeurs invalides ignorees), dance (cadence, spectateur muet), etat donne aux arrivants ;
 2. page (un GLB, puis tuiles) : le createur pose l'orbe, un visiteur n'a pas le bouton ; un clic fait danser, chez lui et chez l'autre, tous au meme moment ; semelles au sol ; changer la danse de l'orbe change celle
    de tous ; clic long : bulle et choix ; un pas arrete ; quille et renard se balancent ; un arrivant voit tout ; objet ordinaire rendu dansant, puis rendu ordinaire ; serveur relance : l'orbe est gardee.
Non teste : Windows, Edge, telephone.   Lancer : python tests/danse.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, shutil, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler

INF = "window.__v.danceInfo()"
CORPS = """autre => { const v = window.__v; let g = null; for (const x of v.scene.children) if (x.userData.bodyG && (x.userData.bodyG === v.monCorps) !== autre) g = x; if (!g) return null; g.updateMatrixWorld(true); const b = g.userData.bodyG, I = b.userData.glb, V = v.scene.position.constructor; let y = Infinity;
  if (I) b.traverse(o => { if (!o.isSkinnedMesh) return; const P = o.geometry.attributes.position, p = new V(); for (let i = 0; i < P.count; i += 7) { o.getVertexPosition(i, p); p.applyMatrix4(o.matrixWorld); y = Math.min(y, p.y); } });
  const d = I ? Object.keys(I.dp).filter(k => I.dp[k] > 0.5)[0] || '' : ''; return { d, t: d ? I.ac[d].time : -1, T: d ? I.ac[d].getClip().duration : 0, bas: I ? y - g.position.y : 0, saute: !!b.userData.saute, ry: b.rotation.y, h: Date.now() }; }"""
OU = "n => { const v = window.__v, o = v.scene.getObjectByName(n), c = v.camera, V = c.position.constructor; if (!o) return null; o.updateWorldMatrix(true, true); c.updateMatrixWorld(true); const p = new V(); let m = null; o.traverse(x => { if (x.isMesh && !m) m = x; }); m.geometry.computeBoundingBox(); m.geometry.boundingBox.getCenter(p).applyMatrix4(m.matrixWorld).project(c); const r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height, p.z]; }"
dort = lambda v, n: v.pg.wait_for_timeout(n)


async def serveur(port):
    import websockets
    print("--- 1. serveur"); url = f"ws://127.0.0.1:{port}"
    async def ouvre(n, **k):
        ws = await websockets.connect(url); await ws.send(json.dumps(dict({"t": "hello", "room": "tdan", "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.5):
        r = []
        try:
            while True:
                r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return r
    a, _ = await ouvre("Alice"); b, _ = await ouvre("Bob"); await a.send(json.dumps({"t": "creator", "creator": True})); await lire(a); await lire(b)
    await b.send(json.dumps({"t": "objdance", "ref": "x:1", "v": {"d": "salsa"}})); r = [m for m in await lire(a) if m["t"] == "objdance"]; rapport(not r, "un visiteur ne rend rien dansant", r)
    for v in ({"d": "a b"}, {"d": ""}, {"d": 3}, "salsa", {"d": "x" * 25}):
        await a.send(json.dumps({"t": "objdance", "ref": "x:1", "v": v}))
    r = [m for m in await lire(b) if m["t"] == "objdance"]; rapport(not r, "danses invalides ignorees", r)
    await a.send(json.dumps({"t": "objdance", "ref": "x:1", "v": {"d": "salsa", "z": 1}})); r = [m for m in await lire(b) if m["t"] == "objdance"]; rapport(len(r) == 1 and r[0]["v"] == {"d": "salsa"}, "objet dansant diffuse", r)
    for x in (5, "", "y" * 301, ["x:1"]):
        await b.send(json.dumps({"t": "dance", "ref": x})); await asyncio.sleep(0.25)
    r = [m for m in await lire(a) if m["t"] == "dance"]; rapport(not r, "references invalides ignorees", r)
    await b.send(json.dumps({"t": "dance", "ref": "x:1"})); await b.send(json.dumps({"t": "dance", "ref": None})); r = [m["ref"] for m in await lire(a) if m["t"] == "dance"]; rapport(r == ["x:1"], "danse diffusee, cadence limitee", r)
    c, w = await ouvre("Carl"); q = [p for p in w["peers"] if p["name"] == "Bob"]; rapport(w.get("objdance") == {"x:1": {"v": {"d": "salsa"}}} and q and q[0].get("dance") == "x:1", "un arrivant recoit les deux", (w.get("objdance"), q))
    s, _ = await ouvre("Zoe", spectator=True); await lire(a); await s.send(json.dumps({"t": "dance", "ref": "x:1"})); r = [m for m in await lire(a) if m["t"] == "dance"]; rapport(not r, "un spectateur ne danse pas", r)
    for ws in (a, b, c, s):
        await ws.close()


async def main():
    from playwright.async_api import async_playwright
    d_obj = tmp / "presence_objets"; pres, port = lancer_presence("--max-per-ip", "50", "--objects-dir", str(d_obj)); await serveur(port); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def attend(v, js, arg=None, t=15000):
            try:
                await v.pg.wait_for_function(js, arg=arg, timeout=t); return True
            except Exception:
                return False
        async def clic(v, n, long=False):
            x = await v.ev(OU, n); m = v.pg.mouse; await m.move(x[0], x[1]); await m.down(); await dort(v, 1500 if long else 60); await m.up(); await dort(v, 450)
        async def avatar(v, i):
            await v.ev("i => document.getElementById(i).click()", i); await dort(v, 600)
        async def pas(v):
            await v.pg.keyboard.down("ArrowUp"); await dort(v, 500); await v.pg.keyboard.up("ArrowUp"); await dort(v, 500)
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("--- 2. page :", mode); s = tmp / ("dan_" + mode); s.mkdir(); A.region(s / "reg.glb"); src = [s / "reg.glb"]; shutil.copytree(DIST / "avatars", s / "avatars")
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "dan" + mode, "--no-sea"); f = s / "index.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await v.devant("Banc", 6); await w.devant("Banc", 7); await dort(v, 600)
                b = [await x.ev("!document.getElementById('orbeBtn').hidden") for x in (v, w)]; rapport(b == [True, False], T("bouton : createur seulement"), b)
                await v.ev("document.getElementById('orbeBtn').click()"); ok = await attend(v, "window.__v.danceInfo().objs.length === 1") and await attend(w, "window.__v.danceInfo().objs.length === 1 && !!window.__v.scene.getObjectByName('boule')")
                i, j = await v.ev(INF), await w.ev(INF); rapport(ok and i["objs"] == j["objs"] and i["objs"][0][1] == "salsa", T("orbe posee, la meme chez l'autre"), (i, j)); ref = i["objs"][0][0]; await v.pg.keyboard.press("u"); await dort(v, 600)
                # l'autre se place devant l'orbe et danse
                for x, dx, dz in ((w, 0, 2.0), (v, 2.4, 1.2)):
                    q = await v.ev("(() => { const p = window.__v.scene.getObjectByName('boule').getWorldPosition(window.__v.camera.position.clone()); return p.toArray(); })()"); await x.ev("([q, x, z]) => window.__v.teleportTo([q[0] + x, q[1], q[2] + z], Math.atan2(x, z))", [q, dx, dz]); await dort(x, 700); await x.ev("window.__v.setView('fps')"); await dort(x, 300)
                await w.pg.wait_for_function("document.getElementById('visAvR_woman')", timeout=10000); await avatar(w, "visAvR_woman"); await w.pg.wait_for_function("window.__v.monAvatar", timeout=20000); await clic(w, "boule")
                ok = await attend(w, "([f]) => (" + CORPS + ")(false)?.d === 'd:salsa'", [0]) and await attend(v, "([f]) => (" + CORPS + ")(true)?.d === 'd:salsa'", [0]); e = 9
                for _ in range(8):   # rendu logiciel tres lent : l'heure prise a l'arrivee est imprecise ; dans une meme page, tous les danseurs ont la meme heure
                    x, y = await w.ev(CORPS, False), await v.ev(CORPS, True); e = min(e, abs((x["t"] - y["t"] - (x["h"] - y["h"]) / 1000 + x["T"] / 2) % (x["T"] or 1) - x["T"] / 2)); await dort(w, 230)
                rapport(ok and e < 1, T("un clic : elle danse, chez elle et chez l'autre, au meme moment"), (x, y, e, await w.ev(INF)))
                bas = []
                for _ in range(6):
                    bas.append((await w.ev(CORPS, False))["bas"]); await dort(w, 350)
                rapport(min(bas) > -0.09 and min(abs(z) for z in bas) < 0.04 and max(bas) < 0.35, T("semelles au sol"), bas)
                if os.environ.get("CAPTURE"):
                    await dort(v, 100); await v.pg.screenshot(path=os.environ["CAPTURE"] + mode + ".png"); 
                # le createur : clic long, bulle, choix
                await clic(v, "boule", True); t = await v.ev("document.getElementById('nameTag').hidden ? '' : document.getElementById('nameTag').textContent"); m0 = (await v.ev(INF))["moi"]; await attend(v, "!!document.querySelector('[data-act=dan]')", t=3000); await v.ev("document.querySelector('[data-act=dan]').click()"); ok = await attend(v, "document.querySelectorAll('#regWin [data-act^=\"dan:\"]').length === 11")
                rapport("Choisir la danse" in t and not m0 and ok, T("clic long : la bulle, dix danses et le retrait"), (t, m0, await v.ev("(document.getElementById('regWin') || {}).textContent")))
                await v.ev("document.querySelector('[data-act=\"dan:pop\"]').click()"); ok = await attend(w, "([f]) => (" + CORPS + ")(false)?.d === 'd:pop'", [0]); rapport(ok and (await w.ev(INF))["objs"] == [[ref, "pop"]], T("la danse changee change celle de la danseuse"), await w.ev(INF)); await v.ev("document.querySelector('[data-act=regclose]').click()")
                await avatar(v, "visAvT0"); await v.ev("window.__v.setView('fps')"); await dort(v, 200); await clic(v, "boule"); ok = await attend(w, "([f]) => (" + CORPS + ")(true)?.saute === true", [0]); r1 = (await v.ev(CORPS, False))["ry"]; await dort(v, 700); r2 = (await v.ev(CORPS, False))["ry"]; rapport(ok and r1 != r2, T("la quille se balance, chez l'autre aussi"), (r1, r2))
                u = await Page().ouvrir(br, url, False); await dort(u, 1500); i = await u.ev(INF); rapport(i["objs"] == [[ref, "pop"]] and sorted(i["peers"]) == ["pop", "pop"], T("un arrivant voit l'orbe et les deux danseurs"), i); await u.pg.close()
                # 1.17.41 : machine lente : le pas de la danseuse l'amenait devant l'orbe, et le clic tombait sur elle : elle s'ecarte
                await pas(w); await w.devant("Banc", 9); await clic(v, "boule"); i, j, x = await v.ev(INF), await w.ev(INF), await v.ev(CORPS, False); ok = await attend(v, "window.__v.danceInfo().peers.join('') === ''"); rapport(not i["moi"] and not j["moi"] and ok and not x["saute"] and x["ry"] == 0, T("un pas, ou un autre clic, arrete"), (i, j, x))
                # objet ordinaire
                await w.devant("Banc", 9); await v.ev("window.__v.setView('fps')"); await v.devant("Chaise", 4); await dort(v, 500)
                b = await v.bulle("Chaise", dy=0.2); rapport("dan" not in b["acts"] and "take" in b["acts"], T("1.17.39 : objet ordinaire : pas de ligne de danse"), b); await v.pg.keyboard.press("Escape")
                await v.ev("(() => { const o = window.__v.scene.getObjectByName('Chaise'), p = o.getWorldPosition(o.position.clone()); window.__v.setZones([{ id: 'poste', x: p.x, y: p.y + 0.5, z: p.z, radius: 3, radio: 'https://radio.example/a' }]); })()"); await dort(v, 300); await v.ev("document.querySelector('[data-act=regclose]')?.click()")
                b = await v.bulle("Chaise", dy=0.2); b2 = await v.bouton("dan"); await attend(v, "!!document.querySelector('[data-act=\"dan:inde\"]')"); await v.ev("document.querySelector('[data-act=\"dan:inde\"]').click()"); await dort(v, 500); i = await w.ev(INF); rapport("dan" in b["acts"] and len(i["objs"]) == 2 and "inde" in [z[1] for z in i["objs"]], T("un objet radio fait danser"), (b, i))
                await v.ev("document.querySelector('[data-act=\"dan:off\"]').click()"); await dort(v, 500); i = await w.ev(INF); rapport(i["objs"] == [[ref, "pop"]], T("puis plus"), i)
                # 1.17.39 : danser sans orbe : clic long sur son avatar
                await v.ev("window.__v.setZones([])"); await w.devant("Cube", 9); await w.ev("window.__v.setView('tps')"); await dort(w, 900)
                q = await w.ev("""(() => { const v = window.__v, c = v.camera; c.updateMatrixWorld(true); let g = null; for (const x of v.scene.children) if (x.userData.bodyG && x.userData.bodyG === v.monCorps) g = x; const p = g.position.clone(); p.y += 1; p.project(c); return [(p.x + 1) / 2 * innerWidth, (1 - p.y) / 2 * innerHeight]; })()""")
                m = w.pg.mouse; await m.move(*q); await m.down(); await dort(w, 2500); await m.up(); ok = await attend(w, "!!document.querySelector('[data-act=\"moi:pop\"]')", t=8000); rapport(ok, T("clic long sur son avatar : les danses"), q)
                await w.ev("document.querySelector('[data-act=\"moi:pop\"]').click()"); ok = await attend(w, "([f]) => (" + CORPS + ")(false)?.d === 'd:pop'", [0]) and await attend(v, "window.__v.danceInfo().peers.includes('pop')"); u = await Page().ouvrir(br, url, False); await dort(u, 1500); i = await u.ev(INF); rapport(ok and "pop" in i["peers"], T("il danse, l'autre et un arrivant le voient"), (await w.ev(INF), i)); await u.pg.close()
                await w.ev("document.querySelector('[data-act=\"moi:salsa\"]').click()"); ok = await attend(v, "window.__v.danceInfo().peers.includes('salsa')"); await w.ev("document.querySelector('[data-act=\"moi:salsa\"]').click()"); i = await w.ev(INF); ok2 = await attend(v, "window.__v.danceInfo().peers.join('') === ''"); rapport(ok and ok2 and not i["moi"], T("il change, puis la meme danse l'arrete"), i)
                await dort(w, 400); await w.ev("document.querySelector('[data-act=\"moi:salsa\"]').click()"); await dort(w, 400); i = await w.ev(INF); await pas(w); j = await w.ev(INF); rapport(i["moi"] == "moi:salsa" and not j["moi"], T("un pas l'arrete"), (i, j)); await w.ev("document.querySelector('[data-act=regclose]').click()")
                if mode == "un":
                    k = await v.ev("window.__v.modsList().filter(m => m.kinds.includes('dance')).map(m => [m.ref, m.keep])"); rapport(k == [[ref, False]], T("1.16.82 : pas gardee d'office"), k); await v.ev("r => window.__v.modsKeep(r, true)", ref)
                    await dort(v, 6500); pres.kill(); pres.wait(); h37.port_libre = lambda: port; pres, _ = lancer_presence("--max-per-ip", "50", "--objects-dir", str(d_obj)); u = await Page().ouvrir(br, url, False); await dort(u, 1500); i = await u.ev(INF); rapport(i["objs"] == [[ref, "pop"]] and await u.ev("!!window.__v.scene.getObjectByName('boule')"), T("case Garder cochee, serveur relance : orbe gardee"), i); await u.pg.close()
                faux = [x for x in v.o.errs + w.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, T("aucune erreur de page"), faux[:3]); await v.pg.close(); await w.pg.close(); sv.shutdown()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
