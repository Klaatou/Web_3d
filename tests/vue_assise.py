#!/usr/bin/env python3
"""Tests 1.16.81 : assise au milieu du siege, vue centree sur le point clique (Alt), pseudos caches.

 1. chaise a dossier, banc, tabouret : le bassin est au milieu du siege ou contre le dossier, d'ou que vienne le clic ; siege profond : une cuisse derriere le bord ; place deja reglee : inchangee ;
 2. 3e personne, Alt + clic : la vue quitte l'avatar et se centre sur le point ; Alt + glisser tourne autour, Alt + molette s'en approche ; une touche de marche rend la vue d'avant ; assis, sans se lever ;
    Alt + clic dans le vide : derriere l'avatar ; vue subjective : pareil ;
 3. case « Pseudos caches » : 3e personne et camera libre, le mien et celui de l'autre ; pas en vue subjective ; choix retenu.
Non teste : Windows, Edge, telephone.   Lancer : python tests/vue_assise.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler, W

VUE = "window.__v.getWalk().view"
NOMS = "(() => { const v = window.__v, r = []; for (const g of v.scene.children) if (g.userData.bodyG) { const l = g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse); r.push(g.visible && l.visible); } return r; })()"
ECRAN = "p => { const v = window.__v, c = v.camera, V = c.position.constructor; c.updateMatrixWorld(true); const q = new V(...p).project(c); return [(q.x + 1) / 2, (1 - q.y) / 2]; }"


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "vas"; s.mkdir(); A.region(s / "reg.glb"); pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "vas")
    f = s / "index.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, False); m = v.pg.mouse; dort = v.pg.wait_for_timeout
            async def debout():
                await v.ev("window.__v.setView('fps')"); await v.pg.keyboard.press("Space"); await dort(300)
            print("--- 1. assise"); L = []
            for dz in (0.22, 0.05):
                c = await v.devant("Chaise", 3); b, w = await A.assieds(v, "Chaise", dy=0.35, dz=dz); L.append(round(w["p"][2] - c[2], 3)); await debout()      # dossier a 24 cm derriere le centre, bord a 25 cm devant
            rapport(max(L) - min(L) < 0.05 and -0.12 < L[0] < 0, "chaise : contre le dossier, d'ou que vienne le clic", L)
            c = await v.devant("Banc", 3); b, w = await A.assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25); rapport(abs(w["p"][2] - c[2]) < 0.04, "banc : au milieu", w["p"][2] - c[2]); await debout()
            c = await v.devant("Tablee", 3); b, w = await A.assieds(v, "Tablee", dy=0.2, dz=0.8); rapport(abs(w["p"][2] - c[2] - 0.6) < 0.04, "banc d'une table, place du script au bord : ramenee au milieu", w["p"][2] - c[2]); await debout()
            c = await v.devant("Tabouret", 3); b, w = await A.assieds(v, "Tabouret", dy=0, dz=0.2); rapport(abs(w["p"][2] - c[2]) < 0.04, "tabouret : au milieu", w["p"][2] - c[2]); await debout()
            c = await v.devant("Chaise", 3); b, w = await A.assieds(v, "Chaise", dy=0.35, dz=0.05); q = await v.ev("Object.keys(localStorage).filter(k => k.startsWith('glb2html_assis_'))")
            await v.ev("window.__v.setView('tps')"); await v.ev("window.__v.adjusting = true"); await v.pg.keyboard.press("ArrowUp"); await v.pg.keyboard.press("ArrowUp"); await dort(700); await v.ev("window.__v.adjusting = false"); w1 = await v.ev(W); await debout()
            c = await v.devant("Chaise", 3); b, w2 = await A.assieds(v, "Chaise", dy=0.35, dz=0.05); rapport(math.dist(w1["p"], w["p"]) > 0.02 and math.dist(w1["p"], w2["p"]) < 0.02, "place reglee : retrouvee telle quelle", (w["p"], w1["p"], w2["p"])); await debout()
            await v.ev("Object.keys(localStorage).filter(k => k.startsWith('glb2html_assis_')).forEach(k => { const o = JSON.parse(localStorage.getItem(k)), r = {}; for (const x in o) r['s' + x.slice(1)] = o[x]; localStorage.setItem(k, JSON.stringify(r)); })")
            print("--- 2. vue"); await v.devant("Banc", 6); await v.ev("window.__v.setView('tps')"); await dort(400); P0 = (await v.ev(W))["p"]
            async def alt(x, y, glisse=0):
                await v.pg.keyboard.down("Alt"); await m.move(x, y); await m.down()
                for i in range(glisse): await m.move(x + 20 * (i + 1), y); await dort(25)
                await m.up(); await dort(900); await v.pg.keyboard.up("Alt")
            F = "window.__v.camFocus"; b = await v.ev("document.querySelector('canvas').getBoundingClientRect().toJSON()"); X, Y = b["x"] + b["width"] * 0.72, b["y"] + b["height"] * 0.7
            await alt(X, Y); f0, vue = await v.ev(F), await v.ev(VUE); e = await v.ev(ECRAN, f0) if f0 else None; k0 = await v.ev("window.__v.camPos"); rapport(vue == "free" and f0 and max(abs(e[0] - 0.5), abs(e[1] - 0.5)) < 0.02, "3e personne, Alt + clic : la vue se centre sur le point", (vue, f0, e))
            await alt(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, 12); f1, k1 = await v.ev(F), await v.ev("window.__v.camPos"); rapport(f1 and math.dist(f0, f1) < 0.3 and math.dist(k0, k1) > 0.8 and abs(math.dist(k0, f0) - math.dist(k1, f1)) < 0.3, "Alt + glisser : elle tourne autour", (f0, f1, k0, k1))
            await v.pg.keyboard.down("Alt"); [await m.wheel(0, -100) for _ in range(4)]; await dort(300); await v.pg.keyboard.up("Alt"); k2 = await v.ev("window.__v.camPos"); rapport(math.dist(k2, f1) < 0.65 * math.dist(k1, f1), "Alt + molette : elle s'en approche", (math.dist(k1, f1), math.dist(k2, f1)))
            rapport(math.dist(P0, (await v.ev(W))["p"]) < 0.01, "l'avatar n'a pas bouge"); await v.pg.keyboard.down("ArrowUp"); await dort(500); await v.pg.keyboard.up("ArrowUp"); w = await v.ev(W); rapport(await v.ev(VUE) == "tps" and math.dist(P0, w["p"]) > 0.3, "une touche de marche : la vue revient a l'avatar, qui marche", (await v.ev(VUE), w))
            await alt(X, Y); await alt(b["x"] + b["width"] / 2, b["y"] + 4); rapport(await v.ev(VUE) == "tps" and await v.ev(F) is None, "Alt + clic dans le ciel : derriere l'avatar", (await v.ev(VUE), await v.ev(F)))
            await v.ev("window.__v.setView('fps')"); await v.pg.keyboard.down("Alt"); await m.move(X, Y); [await m.wheel(0, -100) for _ in range(3)]; await dort(700); await v.pg.keyboard.up("Alt"); rapport(await v.ev(VUE) == "free" and await v.ev(F), "vue subjective, Alt + molette : vers le point sous le pointeur", await v.ev(VUE)); await v.pg.keyboard.press("ArrowUp"); await dort(200); rapport(await v.ev(VUE) == "fps", "retour en vue subjective")
            await v.devant("Banc", 3); await A.assieds(v, "Banc", dx=0.7, dy=0.2, dz=0.25); await v.ev("window.__v.setView('tps')"); await dort(300); await alt(X, Y); x = await v.ev(VUE); await v.pg.keyboard.press("ArrowUp"); await dort(400); rapport(x == "free" and await v.ev(VUE) == "tps" and (await v.ev(W))["sit"], "assis : la premiere touche ramene la vue sans le lever", (x, await v.ev(VUE), await v.ev(W))); await v.pg.keyboard.press("ArrowUp"); await dort(400); rapport(not (await v.ev(W))["sit"], "la seconde le leve")
            print("--- 3. pseudos"); w = await Page().ouvrir(br, url, False); await w.devant("Banc", 4); await v.devant("Banc", 6); await v.ev("window.__v.setView('tps')"); await dort(1500); n0 = await v.ev(NOMS); await v.ev("document.getElementById('visNoNames').click()"); await dort(600); n1 = await v.ev(NOMS)
            rapport(n0 == [True, True] and n1 == [False, False], "3e personne : montres, puis caches, le mien compris", (n0, n1)); await v.ev("window.__v.setView('free')"); await dort(500); n2 = await v.ev(NOMS); await v.ev("window.__v.setView('fps')"); await dort(500); n3 = await v.ev(NOMS); rapport(n2 == [False, False] and True in n3, "camera libre : caches ; vue subjective : montres", (n2, n3))
            rapport(await v.ev("JSON.parse(localStorage.getItem('glb2html_visitor')).noNames") is True, "choix retenu"); rapport(not v.o.errs and not w.o.errs, "aucune erreur de page", (v.o.errs, w.o.errs))
        finally:
            await br.close(); pres.kill(); sv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
