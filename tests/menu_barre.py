#!/usr/bin/env python3
"""Tests 1.16.84 : menu de la barre : cinq boutons au plus dans la barre ; les autres dans le menu, par groupes, visibles dans l'ecran et cliquables ; il se referme apres un choix, un clic ailleurs, Echap ;
groupe vide masque ; vue globale ; petit ecran ; tactile : barre et menu masques.
Non teste : Windows, Edge, telephone.   Lancer : python tests/menu_barre.py (apres python build.py)"""
import asyncio, functools, http.server, os, shutil, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler

VUS = "s => [...document.querySelectorAll(s)].filter(b => b.offsetParent !== null || b.getClientRects().length).map(b => b.id || b.textContent)"
OUVERT = "!document.getElementById('barMenu').hidden"


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); s = tmp / "mb"; s.mkdir(); A.region(s / "reg.glb"); shutil.copytree(DIST / "avatars", s / "avatars"); a = "const viewer = createViewer("
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "mb", "--no-sea"); f = s / "index.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, True); pg = v.pg; dort = pg.wait_for_timeout; await v.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = ''; }"); await dort(2000)
            b = await v.ev(VUS, "#bar button"); rapport("menuBtn" in b and len(b) <= 5 and not await v.ev(OUVERT), "barre : cinq boutons au plus, menu ferme", b)
            await pg.click("#menuBtn"); await dort(200); m, g = await v.ev(VUS, "#barMenu button"), await v.ev(VUS, "#barMenu .bmT"); r = await v.ev("(() => { const r = document.getElementById('barMenu').getBoundingClientRect(); return [r.left, r.top, innerWidth - r.right, innerHeight - r.bottom]; })()")
            rapport({"murBtn", "homeBtn", "placesBtn", "importGLBBtn", "orbeBtn", "grabBtn", "padBtn", "helpBtn"} <= set(m) and g == ["Se déplacer", "Objets", "Outils"] and min(r) >= 0, "menu : tous les autres, trois groupes, entier dans l'ecran", (m, g, r))
            x = await v.ev("[...document.querySelectorAll('#barMenu button')].filter(b => b.getClientRects().length).map(b => { const r = b.getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return e === b; })"); rapport(all(x), "rien ne recouvre ses boutons", x)
            await pg.click("#murBtn"); await dort(200); rapport(await v.ev("window.__v.noWalls") and not await v.ev(OUVERT), "un choix agit et referme le menu")
            await pg.click("#menuBtn"); await pg.keyboard.press("Escape"); e1 = await v.ev(OUVERT); await pg.click("#menuBtn"); e2 = await v.ev(OUVERT); await pg.mouse.click(700, 420); await dort(100); rapport([e1, e2, await v.ev(OUVERT)] == [False, True, False], "Echap, puis un clic ailleurs : ferme", (e1, e2))
            await pg.set_viewport_size({"width": 620, "height": 420}); await pg.click("#menuBtn"); await dort(200); r = await v.ev("(() => { const r = document.getElementById('barMenu').getBoundingClientRect(); return [r.left, r.top, innerWidth - r.right, innerHeight - r.bottom]; })()"); rapport(min(r) >= 0, "petite fenetre : encore entier", r); await pg.keyboard.press("Escape"); await pg.set_viewport_size({"width": 1100, "height": 750})
            await v.ev("window.__v.toggleWalk()"); await pg.wait_for_function("!window.__v.walking && document.getElementById('walkBtn').getClientRects().length", timeout=30000); await dort(1200); await pg.click("#menuBtn"); g = await v.ev(VUS, "#barMenu .bmT"); b = await v.ev(VUS, "#bar button"); rapport("walkBtn" in b and "Objets" not in g and "Outils" in g, "vue globale : Promenade dans la barre, groupe vide masque", (b, g))
            await v.ev("document.body.classList.add('touch')"); rapport(await v.ev(VUS, "#bar button, #barMenu button") == [], "tactile : barre et menu masques"); rapport(not v.o.errs, "aucune erreur de page", v.o.errs)
        finally:
            await br.close(); pres.kill(); sv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
