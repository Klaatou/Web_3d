#!/usr/bin/env python3
"""Tests 1.15.72 : scenes du DJ (X.scenes.json, mode modulaire), vrai presence_server.py, vraie page, deux onglets Chromium.

Verifie :
1.  un visiteur qui n'ouvre pas la fenetre DJ ne demande jamais X.scenes.json ; le createur la lit en ouvrant la fenetre DJ ;
2.  section " Scenes " : un bouton par scene ; une scene mal ecrite (zone absente, groupe inconnu, sans commande) est montree desactivee,
    avec la ligne en faute dans la bulle ;
3.  " Ouverture " (light @GROUPE off, radio couper, wait, light ZONE on) : pendant le wait la ligne dit " ligne 3 / 4 " et le bouton " Arreter " ;
    a la fin, chez B : le projecteur de face allume, les deux autres du groupe eteints, la radio coupee ;
4.  " Entracte " (attente lancer, light @GROUPE on, radio remettre, attente arreter, synonymes) : vu chez B ;
5.  " Longue " (light, wait 30, light) arretee pendant le wait : la derniere ligne n'est pas jouee ; aucune erreur de page.
Non teste : Windows, Edge. Lancer : python tests/scenes_dj.py (apres python build.py)
"""
import asyncio, hashlib, json, math, os, struct, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SALON, CLE, SEL = "scenes", "ABCD-EFGH-JKMN", "sel-scenes"


def wav(path, s, hz=440):
    n = 8000 * s
    data = bytes(int(128 + 100 * math.sin(2 * math.pi * hz * i / 8000)) for i in range(n))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_scenes.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % WIN
ROW = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return null; const b = r.querySelector('button'); return { t: r.textContent, tip: r.querySelector('span').title, b: b.textContent, dis: b.disabled, btip: b.title }; })"
CLIC = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button').click(); return true; })"
SCENES = [
    {"name": "Ouverture", "do": ["light @plateau off", "radio console couper", "wait 2", "light face on   # rallume la face"]},
    {"name": "Entracte", "do": ["attente scene lancer", "light @plateau allumer", "radio console remettre", "attente scene arreter"]},
    {"name": "Cassee", "do": ["light face on", "light fantome off"]},
    {"name": "Sans groupe", "do": ["light @salle off"]},
    {"name": "Vide", "do": ["# rien"]},
    {"name": "Longue", "do": ["light solo off", "wait 30", "light solo on"]},
]


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    for i in range(2):
        wav(site / "attente" / f"{i + 1}-p.wav", 3, 300 + 100 * i)
    run(DIST / "glb2html.py", "--audio-list", site / "attente")
    wav(site / "flux.wav", 20, 500)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    zones = [{"id": "scene", "label": "Scene", "x": 0, "y": 15, "z": 0, "radius": 12, "music": "attente", "sync": "dj"},
             {"id": "face", "label": "face", "light": True, "x": 0, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "plateau"},
             {"id": "jardin", "label": "jardin", "light": True, "x": 5, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "plateau"},
             {"id": "cour", "label": "cour", "light": True, "x": -5, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "plateau"},
             {"id": "solo", "label": "solo", "light": True, "x": 9, "y": 20, "z": 0, "aim": [0, 15, 5]},
             {"id": "console", "label": "Console DJ", "radio": [["Un", f"http://127.0.0.1:{web}/flux.wav"]], "x": 0, "y": 15, "z": 8, "radius": 20},
             {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = site / "p.html"
    html(site / "sol.glb", "-o", out, "--modular", "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    (site / "p.scenes.json").write_text(json.dumps(SCENES), encoding="utf-8")
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    url = f"http://127.0.0.1:{web}/p.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"], **kw)
        try:
            O, req = [], [[], []]
            for n in range(2):
                o = Onglet(br)
                o.ctx = await br.new_context(locale=LOC, viewport={"width": 1000, "height": 900})
                o.ctx.on("request", lambda r, n=n: req[n].append(r.url))
                await o.ouvrir(url, init=None, ctx=o.ctx, viewer=False)
                await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
                await o.ev("window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })")
                await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
                O.append(o)
            A, B = O
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(1300)
            rapport(not any("scenes.json" in u for u in req[0] + req[1]), "avant la fenetre DJ : personne ne demande p.scenes.json")
            await A.ev("document.getElementById('djBtn').click()")
            await A.pg.wait_for_function("(%s).includes('Sc\\u00e8nes')" % TXT, timeout=8000)
            rapport(any("p.scenes.json" in u for u in req[0]) and not any("scenes.json" in u for u in req[1]), "le createur lit p.scenes.json en ouvrant la fenetre DJ, le visiteur B jamais")
            print("--- scenes mal ecrites")
            c = await A.ev(ROW % WIN + "(/^Cassee/)")
            rapport(c and c["dis"] and "erreur" in c["t"] and "Ligne 2" in c["tip"] and "fantome" in c["tip"], "zone absente : desactivee, ligne 2 et zone citees", c)
            g = await A.ev(ROW % WIN + "(/^Sans groupe/)")
            rapport(g and g["dis"] and "salle" in g["tip"], "groupe inconnu : desactivee, groupe cite", g)
            v = await A.ev(ROW % WIN + "(/^Vide/)")
            rapport(v and v["dis"] and "aucune commande" in v["tip"], "sans commande : desactivee", v)
            o = await A.ev(ROW % WIN + "(/^Ouverture/)")
            rapport(o and not o["dis"] and "Jouer" in o["b"] and "4 commandes" in o["btip"], "Ouverture : bouton Jouer, 4 commandes", o)
            print("--- Ouverture")
            rapport(await A.ev(CLIC % WIN + "(/^Ouverture/)"), "clic Ouverture")
            await A.pg.wait_for_function("(%s).includes('Ouverture : ligne 3 / 4')" % TXT, timeout=8000)
            o = await A.ev(ROW % WIN + "(/^Ouverture/)")
            rapport(o and "Arr" in o["b"], "pendant le wait : ligne 3 / 4, bouton Arreter", o)
            e = await A.ev(ROW % WIN + "(/^Entracte/)")
            rapport(e and e["dis"], "pendant une scene, les autres boutons sont desactives", e)
            await B.pg.wait_for_function("!window.__v.lightState('face') && !!window.__v.lightState('jardin') && !!window.__v.lightState('cour') && !!window.__v.radioCutState('console')", timeout=10000)
            rapport(not await B.ev("!!window.__v.lightState('solo')"), "chez B : face rallume, jardin et cour eteints, radio coupee, solo intact")
            await A.pg.wait_for_function("!(%s).includes('ligne')" % TXT, timeout=8000)
            print("--- Entracte (synonymes)")
            await B.ev("window.__pm = false; setInterval(() => { if (window.__v.syncState('scene', 'perm')) window.__pm = true; }, 40)")
            rapport(await A.ev(CLIC % WIN + "(/^Entracte/)"), "clic Entracte")
            await B.pg.wait_for_function("!window.__v.lightState('jardin') && !window.__v.lightState('cour') && !window.__v.radioCutState('console')", timeout=10000)
            await A.pg.wait_for_function("!(%s).includes('ligne')" % TXT, timeout=8000)
            rapport(await B.ev("window.__pm") and not await B.ev("!!window.__v.syncState('scene', 'perm')"), "chez B : groupe rallume, radio remise, attente lancee puis arretee")
            print("--- Longue, arretee pendant le wait")
            rapport(await A.ev(CLIC % WIN + "(/^Longue/)"), "clic Longue")
            await B.pg.wait_for_function("!!window.__v.lightState('solo')", timeout=8000)
            await A.pg.wait_for_function("(%s).includes('Longue : ligne 2 / 3')" % TXT, timeout=8000)
            rapport(await A.ev(CLIC % WIN + "(/^Longue/)"), "clic Arreter")
            await A.pg.wait_for_function("!(%s).includes('ligne')" % TXT, timeout=8000)
            await A.pg.wait_for_timeout(1500)
            rapport(await B.ev("!!window.__v.lightState('solo')"), "la derniere ligne n'est pas jouee : solo reste eteint")
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
