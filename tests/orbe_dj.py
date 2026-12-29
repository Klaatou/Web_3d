#!/usr/bin/env python3
"""Tests 1.16.79 : orbe de danse posee par le DJ, dans une region ou les objets ne sont pas modifiables (--no-edit-objects).

Le bouton arrive avec la designation et part avec elle ; le DJ pose, deplace et efface son orbe, en choisit la danse ; ni « Ne plus faire danser », ni un objet ordinaire ; un autre visiteur n'a aucun de ces droits,
serveur compris ; l'orbe du DJ n'est pas gardee d'office.
Non teste : Windows, Edge, telephone.   Lancer : python tests/orbe_dj.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, shutil, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler
from danse import INF, OU

CACHE = "document.getElementById('orbeBtn').hidden"
DJ = "(() => { const b = document.getElementById('djBtn'); if (b.hidden) return false; if (!document.querySelector('[data-act=orbe]')) b.click(); return !!document.querySelector('[data-act=orbe]'); })()"      # 1.16.81 : dans la fenetre DJ
MORCEAU = {"t": "impup", "name": "x", "i": 0, "n": 1}


async def main(mode):
    import base64, websockets; print('---', mode)
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def attend(v, js, t=12000):
            try:
                await v.pg.wait_for_function(js, timeout=t); return True
            except Exception:
                return False
        dort = lambda n: v.pg.wait_for_timeout(n)
        try:
            s = tmp / ("odj" + mode); s.mkdir(); A.region(s / "reg.glb"); shutil.copytree(DIST / "avatars", s / "avatars"); src = [s / "reg.glb"]
            if mode == "tuiles":      # 1.16.82 : la reference d'un import y commence par import:
                r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
            html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "odj", "--no-sea", "--no-edit-objects")
            f = s / "index.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
            sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
            v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); await v.devant("Banc", 9); await w.devant("Banc", 6); await dort(1300)
            rapport([await x.ev(CACHE) for x in (v, w)] == [False, True] and not await w.ev("window.__v.editAllowed"), "avant : bouton du createur seulement, objets non modifiables")
            me = await w.ev("window.__v.getPresence().id"); 
            async with websockets.connect(f"ws://127.0.0.1:{port}") as z:      # le createur le designe (page a Creator, ou cle du salon)
                await z.send(json.dumps({"t": "hello", "room": "odj", "name": "Cre", "uid": "c" * 20, "creator": True, "noEdit": True})); await z.recv(); await z.send(json.dumps({"t": "dj", "key": "", "cr": True, "to": me})); await asyncio.sleep(0.5)
            ok = await attend(w, DJ) and await attend(w, CACHE); rapport(ok, "DJ designe : le bouton arrive dans la fenetre DJ, pas dans la barre")
            await w.ev("document.querySelector('[data-act=orbe]').click()"); await w.ev("document.getElementById('djBtn').click()"); ok = await attend(w, "window.__v.danceInfo().objs.length === 1") and await attend(v, "window.__v.danceInfo().objs.length === 1 && !!window.__v.scene.getObjectByName('boule')"); i = await v.ev(INF); rapport(ok and i["objs"][0][1] == "salsa", "le DJ pose l'orbe, le createur la voit", i); ref = i["objs"][0][0] if i["objs"] else ""
            P = "window.__v.scene.getObjectByName('boule').getWorldPosition(window.__v.camera.position.clone()).toArray()"; q0 = await v.ev(P); await w.pg.keyboard.down("ArrowUp"); await dort(900); await w.pg.keyboard.up("ArrowUp"); await dort(300); await w.pg.keyboard.press("u"); await dort(1500); q1, q2 = await v.ev(P), await w.ev(P)
            rapport(sum(abs(x - y) for x, y in zip(q0, q1)) > 0.15 and sum(abs(x - y) for x, y in zip(q1, q2)) < 0.1, "il la deplace, le createur la voit bouger", (q0, q1, q2))
            async def bulle(x, dist=2.2):   # 1.16.80 : machine chargee, ou quelqu'un devant l'orbe : on recommence d'un autre cote jusqu'a ce que la bulle s'ouvre
                B = "[...document.querySelectorAll('#nameTag:not([hidden]) button[data-act]')].map(b => b.dataset.act)"
                for k in range(6):
                    q = await x.ev(P); an = 1.4 + k * 1.05; await x.ev("([q, d, a]) => { window.__v.teleportTo([q[0] + d * Math.sin(a), q[1], q[2] + d * Math.cos(a)], a); window.__v.setView('fps'); }", [q, dist, an]); await dort(900); c = await x.ev(OU, "boule"); m = x.pg.mouse; await m.move(c[0], c[1]); await m.down(); await dort(1500); await m.up()
                    if await attend(x, B + ".length > 0", 2500):
                        return await x.ev(B)
                return []
            u = await Page().ouvrir(br, url, False); await attend(u, "!!window.__v.scene.getObjectByName('boule')", 30000); await dort(1500); b2 = await bulle(u); rapport(b2 and not {"dan", "take", "delete"} & set(b2), "un visiteur ne la regle, ne la prend ni ne l'efface", b2); await u.pg.close()
            b = await bulle(w); rapport({"dan", "take", "delete"} <= set(b), "clic long du DJ : choisir la danse, prendre, effacer", b)
            await w.ev("document.querySelector('[data-act=dan]').click()"); ok = await attend(w, "!!document.querySelector('[data-act=\"dan:pop\"]')"); off = await w.ev("!!document.querySelector('[data-act=\"dan:off\"]')"); await w.ev("document.querySelector('[data-act=\"dan:pop\"]').click()"); ok2 = await attend(v, "window.__v.danceInfo().objs[0][1] === 'pop'"); rapport(ok and not off and ok2, "le DJ change la danse pour tous, sans pouvoir la retirer", (ok, off, ok2)); await w.ev("document.querySelector('[data-act=regclose]').click()")
            await w.devant("Chaise", 3); b = await w.bulle("Chaise", dy=0.2); rapport("dan" not in b["acts"] and "take" not in b["acts"], "objet ordinaire : ni danse ni prise", b)
            # serveur : un visiteur ordinaire n'obtient rien
            async with websockets.connect(f"ws://127.0.0.1:{port}") as z:
                await z.send(json.dumps({"t": "hello", "room": "odj", "name": "Zed", "uid": "z" * 20})); await z.recv(); d = b"glTF" + b"\0" * 60
                for m in ({"t": "objdance", "ref": ref, "v": {"d": "inde"}}, {"t": "objdel", "ref": ref, "del": True}, dict(MORCEAU, ref="import_z", size=64, d=base64.b64encode(d).decode())):
                    await z.send(json.dumps(m)); await asyncio.sleep(0.2)
            i = await v.ev(INF); rapport(i["objs"] == [[ref, "pop"]] and await v.ev("window.__v.scene.getObjectByName('boule').visible"), "serveur : rien pour un visiteur ordinaire", i)
            k = await v.ev("window.__v.modsList().filter(m => /^(import:)?import_/.test(m.ref)).map(m => [m.ref, m.keep])"); rapport(k == [[ref, False]], "l'orbe du DJ n'est pas gardee d'office ; le createur peut cocher Garder", k)
            b = await bulle(w); await w.ev("document.querySelector('#nameTag [data-act=delete]').click()"); ok = await attend(v, "(() => { let o = window.__v.scene.getObjectByName('boule'); while (o) { if (!o.visible) return true; o = o.parent; } return false; })()"); rapport(ok, "le DJ efface son orbe, pour tous", b)
            await w.ev("window.__v.voiceDJOff()"); ok = await attend(w, CACHE + " && document.getElementById('djBtn').hidden"); rapport(ok, "fin du DJ : le bouton part")
            faux = [x for x in v.o.errs + w.o.errs if "404" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
        finally:
            await br.close(); pres.kill()


if __name__ == "__main__":
    for mode in os.environ.get("MODES", "un tuiles").split():
        asyncio.run(main(mode))
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)
