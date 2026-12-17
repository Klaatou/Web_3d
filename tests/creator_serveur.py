#!/usr/bin/env python3
"""Tests 1.15.242 : « Creator »: true du config.json et clef du salon cote serveur (vrai presence_server.py, vraie page, Chromium).
Par defaut la page qui declare Creator (config.json de la region) commande comme si elle avait la clef ; --no-trust-creator rend la clef obligatoire.
1.  serveur avec --no-trust-creator : createur sans clef : nuit imposee refusee (lighterr key), B reste en jour ;
2.  serveur avec --no-trust-creator : visiteur sans Creator, sans clef : refuse aussi ;
3.  serveur par defaut : createur sans clef : nuit imposee, B passe en nuit ;
4.  serveur par defaut : visiteur sans Creator (config sans drapeau), sans clef : toujours refuse ;
5.  serveur par defaut : createur, mauvaise clef : accepte (le drapeau l'emporte) ; modRequest sans clef : liste recue.
Non teste : Windows, Edge. Lancer : python tests/creator_serveur.py (apres python build.py)"""
import asyncio, functools, hashlib, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SALON, CLE, SEL = "crea", "ABCD-EFGH-JKMN", "sel-crea"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def cles():
    p = tmp / "cles_crea.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest(), "added": 0}}}), encoding="utf-8")
    return str(p)


def page(site, nom, pport, creator):
    out = site / (nom + ".html")
    html(site / "sol.glb", "-o", out, "--modular", "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    c = site / (nom + ".config.json")
    d = json.loads(c.read_text(encoding="utf-8"))
    if creator:
        d["Creator"] = True
    c.write_text(json.dumps(d), encoding="utf-8")
    t = out.read_text(encoding="utf-8"); a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")


async def ouvrir(br, url):
    o = await Onglet(br).ouvrir(url, init="try { localStorage.clear(); } catch (e) {}", viewer=False, viewport={"width": 900, "height": 600})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
    return o


NUIT = "window.__v.scene.background.getHexString() === '0b1430'"
JOUR = "window.__v.scene.background.getHexString() === '87ceeb'"
ERR = "(() => { window.__le = []; window.__v.onLightErr = e => window.__le.push(e.why); return 1; })()"


async def essai(br, web, pport, sfx, creator_a, cle_a, attendu, msg):
    A = await ouvrir(br, f"http://127.0.0.1:{web}/{sfx}.html")
    B = await ouvrir(br, f"http://127.0.0.1:{web}/{sfx[:-2]}_n.html")
    await A.ev(ERR)
    await A.pg.wait_for_timeout(500)
    await A.ev("window.__v.lightCmd('@jour', 'off', %s)" % json.dumps(cle_a))
    await A.pg.wait_for_timeout(1800)
    nuit = await B.ev(NUIT)
    rapport(nuit is attendu, msg, (nuit, await A.ev("window.__le")))
    for o in (A, B):
        await o.ctx.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    (tmp / "z.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 6, "yaw": 0.0}, {"id": "p1", "type": "light", "x": 0, "y": 20, "z": 0}]), encoding="utf-8")
    p1, port1 = lancer_presence("--visits-keys", cles(), "--max-per-ip", "50", "--no-trust-creator")
    p2, port2 = lancer_presence("--visits-keys", cles(), "--max-per-ip", "50")
    page(site, "crea_c", port1, True); page(site, "crea_n", port1, False)
    page(site, "tc_c", port2, True); page(site, "tc_n", port2, False)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- avec --no-trust-creator")
            await essai(br, web, port1, "crea_c", True, "", False, "createur sans clef : refuse (le serveur ne croit pas un drapeau public)")
            await essai(br, web, port1, "crea_n", False, "", False, "visiteur sans Creator, sans clef : refuse")
            print("--- par defaut")
            await essai(br, web, port2, "tc_c", True, "", True, "createur sans clef : la nuit est imposee, B passe en nuit")
            await essai(br, web, port2, "tc_n", False, "", False, "visiteur sans Creator, sans clef : toujours refuse")
            print("--- createur, mauvaise clef")
            A = await ouvrir(br, f"http://127.0.0.1:{web}/tc_c.html")
            B = await ouvrir(br, f"http://127.0.0.1:{web}/tc_c.html")
            await A.ev(ERR); await A.pg.wait_for_timeout(500)
            await A.ev("window.__v.lightCmd('@jour', 'off', 'AAAA-AAAA-AAAA')")
            await A.pg.wait_for_timeout(1800)
            rapport(await B.ev(NUIT), "createur, mauvaise clef : accepte (le drapeau l'emporte)")
            await A.ev("(() => { window.__mod = null; window.__v.onMod = m => { window.__mod = m; }; return window.__v.modRequest('', 'list'); })()")
            await A.pg.wait_for_function("window.__mod && Array.isArray(window.__mod.peers)", timeout=5000)
            rapport(True, "moderation sans clef : la liste des visiteurs est recue")
            rapport(not A.errs, "aucune erreur de page", A.errs)
        finally:
            await br.close()
    p1.kill(); p2.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
