#!/usr/bin/env python3
"""Tests 1.15.243 : mode Creator SANS serveur de presence : nuit, projecteurs, bouton Importer GLB.
Page « Creator »: true, aucun --presence-url, un projecteur :
1.  le bouton DJ/Regie existe (createur) ; la fenetre a la ligne Nuit et la ligne du projecteur ;
2.  « Imposer la nuit » : le ciel passe en nuit (0b1430), « Rendre le jour » : jour ; sans aucune clef ;
3.  le projecteur s'eteint puis se rallume (lightState) ;
4.  en promenade, le bouton Importer GLB est visible ;
5.  meme page sans Creator : pas de bouton DJ, lightCmd refuse, ciel inchange.
Non teste : Windows, Edge, import reel d'un fichier. Lancer : python tests/creator_sans_serveur.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
CLIC = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button:last-child').click(); return true; })" % WIN
NUIT = "window.__v.scene.background.getHexString() === '0b1430'"
JOUR = "window.__v.scene.background.getHexString() === '87ceeb'"


def page(site, nom, creator):
    out = site / (nom + ".html")
    html(site / "sol.glb", "-o", out, "--modular", "--zones", tmp / "z.json", "--no-sea")
    c = site / (nom + ".config.json"); d = json.loads(c.read_text(encoding="utf-8"))
    assert not d.get("presenceUrl"), d
    if creator:
        d["Creator"] = True
    c.write_text(json.dumps(d), encoding="utf-8")
    t = out.read_text(encoding="utf-8"); a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")


async def ouvrir(br, url):
    o = await Onglet(br).ouvrir(url, init="try { localStorage.clear(); } catch (e) {}", viewer=False, viewport={"width": 900, "height": 600})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    await o.pg.wait_for_timeout(2500)
    return o


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    (tmp / "z.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 6, "yaw": 0.0}, {"id": "p1", "type": "light", "x": 0, "y": 20, "z": 0}]), encoding="utf-8")
    page(site, "c", True); page(site, "n", False)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- createur sans serveur de presence")
            A = await ouvrir(br, f"http://127.0.0.1:{web}/c.html")
            rapport(await A.ev("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()"), "bouton Voix/Regie affiche")
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(1500)
            txt = await A.ev("(() => { const w = %s; return w ? w.innerText : ''; })()" % WIN)
            rapport("Jour et nuit" in txt, "la fenetre a la ligne Jour et nuit", txt)
            rapport(await A.ev(JOUR), "depart : jour")
            rapport(await A.ev(CLIC + "(/Jour et nuit/)"), "clic Mettre la nuit")
            await A.pg.wait_for_function(NUIT, timeout=5000)
            rapport(True, "ciel de nuit, sans clef ni serveur")
            await A.pg.wait_for_timeout(1300)
            rapport(await A.ev("document.querySelector('[data-act=\"day:libre\"]').click() || true"), "clic Libre")
            await A.pg.wait_for_function(JOUR, timeout=5000)
            rapport(True, "retour au jour")
            await A.pg.wait_for_timeout(500)
            rapport(await A.ev("window.__v.lightCmd('p1', 'off', '')") is True and await A.ev("!!window.__v.lightState('p1')"), "projecteur eteint")
            rapport(await A.ev("window.__v.lightCmd('p1', 'on', '')") is True and await A.ev("!window.__v.lightState('p1')"), "projecteur rallume")
            await A.pg.evaluate("document.getElementById('walkBtn').click()")
            await A.pg.wait_for_timeout(1500)
            rapport(await A.ev("(() => { const b = document.getElementById('importGLBBtn'); return !!b && !b.hidden; })()"), "en promenade : bouton Importer GLB visible")
            rapport(not A.errs, "aucune erreur de page", A.errs)
            print("--- meme page sans Creator")
            N = await ouvrir(br, f"http://127.0.0.1:{web}/n.html")
            rapport(await N.ev("(() => { const b = document.getElementById('djBtn'); return !b || b.hidden; })()"), "pas de bouton DJ")
            rapport(await N.ev("window.__v.lightCmd('@jour', 'off', '')") is False and await N.ev(JOUR), "lightCmd refuse, ciel inchange")
        finally:
            await br.close()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
