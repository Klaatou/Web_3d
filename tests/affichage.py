#!/usr/bin/env python3
"""Tests 1.16.39 : cartouche « Affichage », et cartouches Affichage et Qualite deplacables et redimensionnables (en page simple, avec la fusion, en tuiles).

 1. reperes : tous eteints au depart, les cones des zones comme avant ; une case par genre present dans la region ; nom et distance ; a travers les murs ; 30 au plus, les plus proches ; choix garde ;
 2. cases « Affichages » : les memes que dans Réglages, d'accord dans les deux sens ;
 3. ecran propre : tout disparait, on marche toujours ; retour par Échap, par la duree choisie, par un appui long au doigt ; croix et case de Réglages.
Non teste : Windows, Edge, vrai ecran tactile, souris capturee. Lancer : python tests/affichage.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import vehicules as V
from portes_createur import Handler
from asseoir import Page

LAMPES = {"version": 1, "frame": "gltf", "lights": [{"name": "Lampe %d" % i, "position": [60 + (i % 10) * 3, 12, -60 - (i // 10) * 3], "color": [1, 1, 1], "intensity": 1, "radius": 5, "falloff": 1, "faces": [0]} for i in range(45)]}
TELE = {"version": 1, "frame": "gltf", "teleports": [{"n": "Panneau plage", "at": [90, 11, -90], "to": [60, 11, -100], "f": [1, 0, 0], "tap": [{"n": "Panneau plage", "p": [90, 11, -90]}]}]}
ZONES = [{"id": "z1", "type": "link", "label": "Avec cone", "shape": "box", "x": 70, "y": 11, "z": -95, "w": 1, "h": 1, "d": 1, "url": "https://example.com", "cone": True},
         {"id": "z2", "type": "link", "label": "Sans cone", "shape": "box", "x": 72, "y": 11, "z": -95, "w": 1, "h": 1, "d": 1, "url": "https://example.com"}]
MARQUES = "[...document.querySelectorAll('#marks .mark')].filter(e => !e.hidden).map(e => ({ t: e.lastChild.textContent, seul: e.classList.contains('seul'), x: e.getBoundingClientRect().left }))"
CONES = "(() => { let n = 0; window.__v.scene.traverse(o => { if (o.userData.cone && o.visible) n++; }); return n; })()"
VU = "(i => { const e = document.getElementById(i); return !!e && !e.hidden && getComputedStyle(e).visibility === 'visible' && getComputedStyle(e).display !== 'none'; })"
CASES = "Object.fromEntries(['portal', 'door', 'lamp', 'vehicle', 'seat'].map(k => { const c = document.getElementById('affM_' + k); return [k, [c.checked, !c.parentNode.hidden]]; }))"


async def coche(v, i, on=True):
    await v.ev(f"(() => {{ const c = document.getElementById('{i}'); if (c.checked !== {str(on).lower()}) c.click(); }})()")


async def fenetres(v, T):
    pg, ev = v.pg, v.ev; w = pg.wait_for_timeout; R = lambda i: ev(f"(() => {{ const r = document.getElementById('{i}').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }})()")

    async def tire(x, y, dx, dy):
        await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + dx / 2, y + dy / 2, steps=3); await pg.mouse.move(x + dx, y + dy, steps=3); await pg.mouse.up(); await w(150)
    for i in ("qual", "aff"):
        if await ev(f"document.getElementById('{i}Panel').hidden"):
            await pg.click(f"#{i}Btn")
        a = await R(i + "Btn"); await tire(a[0] + 10, a[1] + 8, -420, 60); b = await R(i + "Btn"); o = await ev(f"!document.getElementById('{i}Panel').hidden")
        p = await R(i + "Panel"); rapport(o and p[1] > b[1] and b[0] < a[0] - 300 and abs(b[1] - a[1] - 60) < 3, T(i + " : deplace par son titre, reste ouvert"), (a, b, p))
        await tire(p[0] + p[2] - 6, p[1] + p[3] - 6, 60, -40); q = await R(i + "Panel"); rapport(abs(q[2] - p[2] - 60) < 3 and abs(q[3] - p[3] + 40) < 3 and abs(q[0] - p[0]) < 2, T(i + " : largeur et hauteur par le coin"), (p, q))
        g = await ev(f"[localStorage.getItem('glb2html_{i}Pos'), localStorage.getItem('glb2html_{i}Size')].map(x => !!x)"); await ev("dispatchEvent(new Event('glb2html-optspos'))"); await w(100); rapport(g == [True, True] and await R(i + "Panel") == q, T(i + " : place et taille gardees"), g)
        await pg.hover(f"#{i}Panel .qrow:not([hidden])"); await w(150); c = await ev(f"(() => {{ const l = document.querySelector('#{i}Panel .qrow:not([hidden])'), s = getComputedStyle(l, '::after'); return [s.content.length > 10, s.position, parseFloat(s.left)]; }})()"); rapport(c[0] and c[1] == "fixed" and (c[2] + 260 <= q[0] or c[2] >= q[0] + q[2]), T(i + " : bulle entiere a cote de la fenetre"), c)
        await pg.dblclick(f"#{i}Btn"); await w(200); r = await R(i + "Btn"); s = await R(i + "Panel"); rapport(abs(r[0] - a[0]) < 3 and abs(r[1] - a[1]) < 3 and abs(s[2] - p[2]) < 3, T(i + " : double-clic, retour a sa place et a sa taille"), (a, r, p, s))


async def scenario(v, T):
    pg, ev = v.pg, v.ev; w = pg.wait_for_timeout
    await ev("document.getElementById('opts').style.display = ''"); o = (await v.etat("Door"))["p"]; o = [o[0] - 30, o[1] - 11, o[2] + 100]      # la page est recentree
    va = lambda x, y, z, r=0: ev(f"window.__v.teleportTo([{x + o[0]}, {y + o[1]}, {z + o[2]}], {r})"); await va(60, 11, -90); await w(600)
    c = await ev(CASES); rapport(all(x == [False, True] for x in c.values()) and await ev("document.querySelectorAll('#marks .mark').length") == 0, T("cinq genres dans la region : cinq cases, decochees, aucun repere"), c)
    pres = 'window.__v.teleportTo([70, 11, -90], 0)'      # les zones sont dans le repere de la page
    await ev(pres); await w(400); n = await ev(CONES); rapport(n >= 1, T("la zone « cone » garde le sien, sans rien cocher"), n); await va(60, 11, -90); await w(300)
    await pg.click("#affBtn"); await w(200); rapport(await ev(VU + "('affPanel')"), T("le bouton Affichage ouvre le cartouche")); b = await ev("['affBtn', 'qualBtn'].map(i => { const r = document.getElementById(i).getBoundingClientRect(); return [r.left, r.top]; })")
    rapport(b[0][1] > b[1][1] + 15, T("sous Qualite"), b)
    await fenetres(v, T)
    # reperes
    l = await ev("['portal', 'door', 'lamp', 'vehicle', 'seat'].map(k => window.__v.marksList([k], 30).map(m => [m.n, Math.round(m.d)]))"); nom = [[x[0] for x in g] for g in l]
    rapport("Panneau plage" in nom[0] and nom[0].count("Panneau plage") == 1 and nom[1] == ["Portiere"] and len(nom[2]) == 30 and "Barque" in nom[3] and nom[3].count("Auto") == (2 if T("").startswith("[tuiles]") else 1) and nom[4] == ["Banquette"], T("noms ; 30 lampes sur 45 ; un seul repere par objet, vehicule et par banquette"), nom)
    rapport(all(g == sorted(g, key=lambda x: x[1]) for g in l), T("du plus proche au plus loin"))
    await coche(v, "affM_lamp"); await coche(v, "affM_vehicle"); await va(75, 11, -40); await w(1300); m = await ev(MARQUES)
    rapport(m and any("Lampe" in x["t"] and x["t"].endswith(" m") for x in m) and len(m) <= 30, T("reperes a l'ecran : nom et distance"), m[:4]); rapport(len({x["t"] for x in m if not x["seul"]}) >= 1, T("deux etiquettes l'une sur l'autre : la plus loin se reduit a son signe"), sum(x["seul"] for x in m))
    await va(75, 11, -40, 3.14159); await w(900); d = await ev(MARQUES); rapport(not any("Lampe" in x["t"] for x in d), T("dos tourne : plus de repere de lampe"), d[:3])
    g = json.loads(await ev("localStorage.getItem('glb2html_aff')")); rapport(sorted(g["marks"]) == ["lamp", "vehicle"], T("choix garde pour la prochaine visite"), g)
    await coche(v, "affM_lamp", False); await coche(v, "affM_vehicle", False); await w(300); rapport(await ev("document.querySelectorAll('#marks .mark').length") == 0, T("cases decochees : plus rien a l'ecran"))
    # cases de Réglages
    for i in ("visCompass", "visPad", "visState"):
        a = await ev(f"document.getElementById('{i}').checked"); await ev(f"document.getElementById('aff_{i}').click()"); x = await ev(f"[document.getElementById('{i}').checked, document.getElementById('aff_{i}').checked]")
        await ev(f"document.getElementById('{i}').click()"); await w(700); y = await ev(f"[document.getElementById('{i}').checked, document.getElementById('aff_{i}').checked]")
        rapport(x == [not a] * 2 and y == [a] * 2, T("case « %s » : d'accord dans les deux sens" % i), (a, x, y))
    await ev(pres); await w(300); await coche(v, "affCones", False); await w(100); rapport(await ev(CONES) == 0 and await ev("window.__v.cones") is False, T("cones caches")); await coche(v, "affCones"); await w(100); rapport(await ev(CONES) == n, T("cones revenus"))
    # reflets metalliques (1.16.42)
    M = "[document.getElementById('affMetal').checked, document.getElementById('affMetalV').textContent, window.__v.cfg.metalEnv]"; a = await ev(M); await ev("document.getElementById('affMetal').click()"); x = await ev(M); await ev("document.getElementById('affMetal').click()"); y = await ev(M)
    rapport(not a[0] and a[1].startswith("0 %") and x[0] and x[1].startswith("60 %") and x[2] == 60 and not y[0] and y[2] == 0, T("reflets metalliques : etat, allumer, eteindre"), (a, x, y))
    # ecran propre
    bas = "[" + ",".join(VU + f"('{i}')" for i in ("optsBtn", "affBtn", "qualBtn", "statusLine")) + "]"
    a = await ev(bas); await pg.click("#affClean"); await w(200); p = await ev(bas); rapport(any(a) and not any(p) and await ev(VU + "('toast')"), T("ecran propre : les boutons disparaissent, le mot d'aide reste"), (a, p))
    rapport(await ev(CONES) == 0, T("les cones aussi")); await w(3000); rapport(not await ev(VU + "('toast')") and await ev("getComputedStyle(document.querySelector('#view canvas')).visibility") == "visible", T("3 s apres : plus que la region"))
    await va(75, 11, -40); await w(400)
    p0 = await ev("window.__v.getWalk().pos"); await pg.keyboard.down("ArrowUp"); await w(900); await pg.keyboard.up("ArrowUp"); p1 = await ev("window.__v.getWalk().pos"); rapport(sum(abs(p0[i] - p1[i]) for i in (0, 2)) > 0.3 and not any(await ev(bas)), T("on marche toujours"), (p0, p1))
    await pg.keyboard.press("Escape"); await w(150); rapport(await ev(bas) == a and await ev("window.__v.walking") and await ev("window.__v.cones"), T("Échap : tout revient, la promenade continue"), await ev(bas))
    opts = await ev("[...document.getElementById('affDur').options].map(o => o.value)"); rapport(opts == ["10", "30", "60", "300", "0"] and await ev("document.getElementById('affDur').value") == "30", T("duree : 30 s au depart"), opts)
    await pg.select_option("#affDur", "10"); await pg.click("#affClean"); await w(8000); x = await ev("window.__v.isClean()"); await w(3000); rapport(x and not await ev("window.__v.isClean()"), T("retour tout seul apres 10 s"))
    await pg.select_option("#affDur", "0"); await pg.click("#affClean"); await w(300)
    doigt = "(t => document.querySelector('#view canvas').dispatchEvent(new PointerEvent(t, { bubbles: true, pointerId: 7, pointerType: 'touch', clientX: 300, clientY: 300 })))"
    await ev(doigt + "('pointerdown')"); await w(200); await ev(doigt + "('pointerup')"); await w(900); x = await ev("window.__v.isClean()"); await ev(doigt + "('pointerdown')"); await w(1000); y = await ev("window.__v.isClean()"); await ev(doigt + "('pointerup')")
    rapport(x and not y, T("au doigt : un appui bref ne fait rien, un appui long ramene tout"), (x, y))
    # croix
    await pg.click("#affClose"); x = await ev("[document.getElementById('aff').hidden, document.getElementById('optAff').checked]"); await ev("document.getElementById('optAff').click()"); rapport(x == [True, False] and await ev("!document.getElementById('aff').hidden"), T("croix : masque ; case de Réglages : revient"), x)


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for d in (os.environ.get("MODES") or "un,fusion,tuiles").split(","):
                print("--- page :", d); s = tmp / ("aff_" + d); s.mkdir(); V.region(s / "reg.glb"); V.vehicules(s / "reg.vehicles.json"); src = [s / "reg.glb"]
                for n, j in (("doors", V.DOORS), ("lights", LAMPES), ("teleports", TELE), ("zones", ZONES)):
                    (s / f"reg.{n}.json").write_text(json.dumps(j), encoding="utf-8")
                if d == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-500:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--zones", s / "reg.zones.json", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "aff" + d, *(["--merge-static"] if d == "fusion" else []))
                t = (s / "index.html").read_text(encoding="utf-8"); (s / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start()
                v = Page()
                await v.ouvrir(br, f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg", False)
                await scenario(v, lambda x: f"[{d}] " + x)
                if d == "un" and os.environ.get("VUE"):
                    await coche(v, "affM_lamp"); await coche(v, "affM_vehicle"); await coche(v, "affM_seat"); await v.ev("window.__v.teleportTo([window.__v.scene.getObjectByName('Door').getWorldPosition(window.__v.camera.position.clone()).x + 45, 11, window.__v.scene.getObjectByName('Door').getWorldPosition(window.__v.camera.position.clone()).z + 60], 0)"); await v.ev("document.getElementById('affPanel').hidden && document.getElementById('affBtn').click()"); await v.pg.wait_for_timeout(1500); await v.pg.screenshot(path=os.environ["VUE"])
                rapport(not v.o.errs, f"[{d}] aucune erreur de page", v.o.errs); await v.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
