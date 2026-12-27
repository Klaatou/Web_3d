#!/usr/bin/env python3
"""Tests 1.16.46 : place de l'avatar assis ou au volant, reglee par le visiteur.

 Siege : clic long sur son avatar en 3e personne : le pave ; tourner, monter, avancer, allonger, precis, remettre ; fleches gauche et droite en 3e personne ; touches quand le pave est ouvert ; le reste du decor cache
 l'avatar, pas son siege ; vu par l'autre visiteur et par un arrivant, allonge compris ; reglage retrouve en se rasseyant et apres F5, pas sur un autre siege ; ancien serveur : assis. Vehicule : clic long a travers la
 cabine, le reglage suit le vehicule et revient au prochain depart.
Non teste : Windows, Edge, doigt. Lancer : python tests/assis_reglage.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler

dort = lambda v, n: v.pg.wait_for_timeout(n)
I = "window.__v.adjustInfo()"
AUTRE = "window.__v.peerPoses().map(q => [q.sit, q.lie, q.p, q.yaw])"
PAVE = "(() => { const m = document.getElementById('movePad'); return m.hidden ? null : [m.querySelector('.mpT').textContent, [...m.querySelectorAll('button')].filter(b => b.offsetWidth).length]; })()"
ang = lambda a, b: math.atan2(math.sin(a - b), math.cos(a - b))
OU = "(() => { const v = window.__v, i = v.adjustInfo(), c = v.camera; c.updateMatrixWorld(true); const p = c.position.clone().set(i.p[0], i.p[1] + 1.05, i.p[2]).project(c), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; })()"


async def long(v, ou=None):
    x, y = ou or await v.ev(OU); m = v.pg.mouse; await m.move(x, y); await m.down(); await dort(v, 800); await m.up(); await dort(v, 500); return await v.ev(PAVE)


async def bouton(v, act, n=1):
    for _ in range(n):
        r = await v.ev(f"(() => {{ const r = document.querySelector('#movePad [data-act={act}]').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }})()"); await v.pg.mouse.click(*r); await dort(v, 60)
    await dort(v, 200); return await v.ev(I)


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "assis"; s.mkdir(); A.region(s / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "assis")
    f = s / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, False); w = await Page().ouvrir(br, url, False); await w.devant("Banc", 6)
            async def assis(k=v): await k.devant("Chaise", 3); return await A.assieds(k, "Chaise", dy=0.35, dz=0.25)
            print("--- siege"); await assis(); i0 = await v.ev(I); rapport(i0 and i0["v"] == [0, 0, 0] and i0["a"] == 0, "au depart : aucun reglage", i0)
            x = await long(v, (550, 600)); rapport(x is None, "vue subjective : pas de pave", x)
            await v.ev("window.__v.setView('tps')"); await dort(v, 600); x = await long(v); rapport(x and x[0] == "Votre avatar sur son siège" and x[1] == 17, "3e personne, clic long sur l'avatar : le pave", x)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "1.png")
            i = await bouton(v, "turnl", 2); rapport(abs(ang(i["yaw"], i0["yaw"]) - math.radians(30)) < 0.01 and math.dist(i["p"], i0["p"]) < 0.01, "tourner : 30 degres, sans bouger", i)
            i = await bouton(v, "up", 5); rapport(abs(i["p"][1] - i0["p"][1] - 0.15) < 0.01, "monter : 15 cm", i); await bouton(v, "precis"); i = await bouton(v, "down", 5); rapport(abs(i["p"][1] - i0["p"][1] - 0.10) < 0.01, "precis : 1 cm par clic", i); await bouton(v, "precis")
            i1 = await bouton(v, "fwd", 4); rapport(abs(math.dist(i1["p"], i["p"]) - 0.12) < 0.01 and abs(i1["p"][1] - i["p"][1]) < 0.001, "avancer : 12 cm a plat", i1)
            await bouton(v, "precis"); await bouton(v, "tiltf", 7); i4 = await bouton(v, "rolll", 3); await bouton(v, "precis"); await dort(v, 500); y = await w.ev("window.__v.peerPoses().map(q => q.inc)"); rapport(abs(math.degrees(i4["i"][0]) + 7) < 0.01 and abs(math.degrees(i4["i"][1]) - 3) < 0.01 and y[0] and math.dist(y[0], i4["i"]) < 0.02, "1.16.51 : incline de 7 et 3 degres, au degre, pour l'autre aussi", (i4, y))
            if os.environ.get("CAPTURE"): await bouton(v, "tiltf", 2); await v.pg.screenshot(path=os.environ["CAPTURE"] + "4.png"); await bouton(v, "tiltb", 2)
            await dort(v, 600); y = (await w.ev(AUTRE))[0]; rapport(y[0] and not y[1] and math.dist(y[2], i1["p"]) < 0.02 and abs(ang(y[3], i1["yaw"])) < 0.02, "l'autre visiteur : meme place, meme sens", (y, i1))
            await v.pg.keyboard.down("ArrowLeft"); await dort(v, 500); await v.pg.keyboard.up("ArrowLeft"); await dort(v, 200); i2 = await v.ev(I); rapport(abs(ang(i2["yaw"], i1["yaw"])) > 0.3 and await v.ev("window.__v.seated"), "fleche gauche : l'avatar tourne sur son siege", i2)
            await v.pg.keyboard.press("PageUp"); await dort(v, 200); i3 = await v.ev(I); rapport(abs(i3["p"][1] - i2["p"][1] - 0.03) < 0.005 and await v.ev("window.__v.seated"), "pave ouvert : Page Haut monte l'avatar, il reste assis", i3)
            i = await bouton(v, "lie"); await dort(v, 700); y = (await w.ev(AUTRE))[0]; t = await v.ev("document.querySelector('#movePad [data-act=lie]').textContent"); rapport(i["l"] and y[0] and y[1] and t == "S'asseoir", "allonge, pour l'autre aussi", (i, y, t))
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "2.png"); await w.devant("Chaise", 3); await dort(w, 500); await w.pg.screenshot(path=os.environ["CAPTURE"] + "3.png"); await w.devant("Banc", 6)
            u = await Page().ouvrir(br, url, False); await dort(u, 800); y = [q for q in await u.ev(AUTRE) if q[0]]; k = await u.ev("window.__v.peerPoses().filter(q => q.sit)[0].inc"); rapport(k and abs(k[0] + 0.12) < 0.02, "un arrivant le voit incline", k); rapport(len(y) == 1 and y[0][1], "un arrivant le voit allonge", y); rapport(not u.o.errs, "aucune erreur chez l'arrivant", u.o.errs); await u.pg.close()
            await bouton(v, "done"); await dort(v, 300); rapport(await v.ev(PAVE) is None and await v.ev("window.__v.seated"), "Termine : le pave se ferme, l'avatar reste"); fin = await v.ev(I)
            await v.pg.keyboard.press("ArrowUp"); await dort(v, 400); z = await v.ev(A.W); rapport(not z["sit"], "pave ferme : avancer, debout", z); await dort(v, 400); y = (await w.ev(AUTRE))[0]; rapport(not y[0] and not y[1], "l'autre le voit debout", y)
            await v.ev("window.__v.setView('fps')"); await assis(); i = await v.ev(I); rapport(math.dist(i["p"], fin["p"]) < 0.02 and i["l"] and abs(ang(i["yaw"], fin["yaw"])) < 0.02, "rassis : reglage retrouve", (i, fin))
            await v.pg.keyboard.press("Space"); await dort(v, 300); c = await v.devant("Banc", 3); await A.assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25); i = await v.ev(I); rapport(i and i["v"] == [0, 0, 0] and not i["l"], "un autre siege : pas le reglage", i)
            await v.pg.reload(); await v.pg.wait_for_function("window.__v && document.getElementById('msg') === null && window.__v.model"); await v.ev("window.__v.walking || window.__v.toggleWalk()"); await dort(v, 1200); await v.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }")
            await assis(); i = await v.ev(I); rapport(i and i["l"] and math.dist(i["p"], fin["p"]) < 0.02, "apres F5 : reglage retrouve", i)
            await v.ev("window.__v.setView('tps')"); await dort(v, 500); await v.ev("window.__v.adjusting = true"); await dort(v, 400); i = await bouton(v, "reset"); rapport(i["v"] == [0, 0, 0] and not i["l"] and math.dist(i["p"], i0["p"]) < 0.02, "Remettre a l'origine", i); await bouton(v, "done"); await v.pg.keyboard.press("ArrowUp"); await dort(v, 400)

            print("--- vehicule"); await v.ev("window.__v.setView('fps')"); await v.devant("Banc", 4); await v.bulle("Banc", dy=0.2); await v.bouton("drive"); await dort(v, 700); i0 = await v.ev(I); rapport(i0 is not None and await v.ev("!!window.__v.driving"), "au volant", i0)
            if await v.ev("window.__v.getWalk().view") == "fps": await v.ev("window.__v.setView('tps')")
            await dort(v, 600); x = await long(v); rapport(x and x[0] == "Votre avatar sur son siège", "clic long sur le conducteur : le pave", x)
            i = await bouton(v, "down", 6); i = await bouton(v, "turnr", 6); rapport(abs(i["p"][1] - i0["p"][1] + 0.18) < 0.02 and abs(ang(i["yaw"], i0["yaw"]) + math.pi / 2) < 0.02, "conducteur plus bas de 18 cm, tourne d'un quart de tour", (i0, i)); await dort(v, 500); y = [q for q in await w.ev(AUTRE) if q[0]]; rapport(len(y) == 1 and abs(y[0][2][1] - i["p"][1]) < 0.03, "l'autre visiteur aussi", (y, i))
            await bouton(v, "done"); p0 = (await v.ev(I))["p"]; await v.pg.keyboard.down("ArrowUp"); await dort(v, 900); await v.pg.keyboard.up("ArrowUp"); await dort(v, 900); j = await v.ev(I); rapport(j and math.dist(j["p"], p0) > 0.3 and abs(j["v"][1] - i["v"][1]) < 0.001, "en roulant : le reglage suit", (p0, j))
            rapport(not v.o.errs and not w.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs))
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
