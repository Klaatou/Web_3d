#!/usr/bin/env python3
"""Tests 1.15.70 : groupes de projecteurs (cle group des zones light), vrai presence_server.py, vraie page, deux onglets Chromium.

Verifie :
1.  serveur : {t:'light', zones:[...], op} eteint puis rallume tout un groupe d'un seul message ; un spectateur recoit un message
    light par projecteur (une page plus ancienne comprend donc aussi un groupe) ; l'accueil d'un nouveau visiteur liste les projecteurs eteints ;
2.  serveur : doublons et elements qui ne sont pas du texte ignores ; get avec une liste ignore ; sans cle (ni DJ) : lighterr key, rien ne change ;
    un groupe qui depasserait 64 projecteurs eteints est refuse en entier (lighterr full) ;
3.  page, fenetre DJ : une ligne par groupe (nom, allumes / total, un bouton pour tout le groupe), les projecteurs du groupe caches tant que
    le groupe est replie ; le projecteur sans groupe garde sa ligne ;
4.  page : " Tout eteindre " eteint les trois projecteurs chez A et chez B ; le bouton devient " Tout allumer " ; deplier montre les trois
    projecteurs, en rallumer un donne 1 / 3 ; replier les cache ; aucune erreur de page.
Non teste : Windows, Edge. Lancer : python tests/projecteurs_groupe.py (apres python build.py)
"""
import asyncio, hashlib, json, os, sys, time, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import websockets

SALON, CLE, MAUVAISE, SEL = "grp", "ABCD-EFGH-JKMN", "AAAA-AAAA-AAAA", "sel-grp"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_grp.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


async def client(port, nom, uid, spectateur=True):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": nom, "uid": uid * 24, "spectator": spectateur}))
    while True:
        m = json.loads(await asyncio.wait_for(ws.recv(), 5))
        if m.get("t") == "welcome":
            return ws, m


async def lire(ws, duree):
    out, fin = [], time.monotonic() + duree
    while time.monotonic() < fin:
        try:
            out.append(json.loads(await asyncio.wait_for(ws.recv(), max(0.05, fin - time.monotonic()))))
        except asyncio.TimeoutError:
            break
    return out


async def envoyer(ws, m):
    await ws.send(json.dumps(m))
    await asyncio.sleep(0.3)   # cadence du serveur : un light toutes les 0,2 s par visiteur


async def serveur_seul(port):
    print("--- serveur")
    A, _ = await client(port, "Regie", "a")
    B, _ = await client(port, "Public", "b")
    G = ["g1", "g2", "g3"]
    await envoyer(A, {"t": "light", "zones": G, "op": "off", "key": CLE})
    vus = [m for m in await lire(B, 1.0) if m.get("t") == "light"]
    rapport(sorted(m.get("zone") for m in vus) == G and all(m.get("off") is True for m in vus), "groupe eteint d'un seul message : un message light par projecteur chez le spectateur", vus)
    C, w = await client(port, "Arrivant", "c")
    rapport(sorted(e.get("zone") for e in w.get("light", [])) == G, "accueil d'un nouveau visiteur : les trois projecteurs eteints", w.get("light"))
    await C.close()
    await envoyer(A, {"t": "light", "zones": ["g1", "g1", 7, None, "g2", "g3"], "op": "on", "key": CLE})
    vus = [m for m in await lire(B, 1.0) if m.get("t") == "light"]
    rapport(sorted(m.get("zone") for m in vus) == G and all(m.get("off") is False for m in vus), "doublons et elements non texte ignores : trois projecteurs rallumes", vus)
    await lire(A, 0.5)   # vider ce que A a recu lui-meme
    await envoyer(A, {"t": "light", "zones": G, "op": "get"})
    rapport(not [m for m in await lire(A, 0.6) if m.get("t") in ("light", "lighterr")], "get avec une liste : ignore")
    await envoyer(B, {"t": "light", "zones": G, "op": "off"})
    r = await lire(B, 0.8)
    rapport(any(m.get("t") == "lighterr" and m.get("why") == "key" for m in r) and not [m for m in r if m.get("t") == "light"], "sans cle ni DJ : lighterr key, rien ne change", r)
    await envoyer(A, {"t": "light", "zones": ["p%d" % i for i in range(60)], "op": "off", "key": CLE})
    await lire(B, 1.0); await lire(A, 0.5)
    await envoyer(A, {"t": "light", "zones": ["q%d" % i for i in range(10)], "op": "off", "key": CLE})
    r = await lire(A, 0.8)
    rapport(any(m.get("t") == "lighterr" and m.get("why") == "full" for m in r) and not [m for m in r if m.get("t") == "light"], "60 eteints + 10 : refuse en entier (full)", [m for m in r if m.get("t") != "pos"][:3])
    await envoyer(A, {"t": "light", "zones": ["p%d" % i for i in range(60)], "op": "on", "key": CLE})
    await lire(B, 1.0)
    await A.close(); await B.close()


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % WIN
BTN = "(re => { const w = %s; return [...w.querySelectorAll('button')].filter(b => re.test(b.textContent)).length; })"
CLIC = "(re => { const w = %s; const b = [...w.querySelectorAll('button')].find(b => re.test(b.textContent)); if (!b) return false; b.click(); return true; })"
LIGNE = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button:last-child').click(); return true; })"


async def main():
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    try:
        await serveur_seul(pport)
    except Exception as e:
        rapport(False, "serveur : exception", repr(e))
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    zones = [{"id": "face", "label": "face", "light": True, "x": 0, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "scene"},
             {"id": "solo", "label": "solo", "light": True, "x": 9, "y": 20, "z": 0, "aim": [0, 15, 5]},
             {"id": "jardin", "label": "jardin", "light": True, "x": 5, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "scene"},
             {"id": "cour", "label": "cour", "light": True, "x": -5, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "scene"},
             {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = site / "p.html"
    html(site / "sol.glb", "-o", out, "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    url = f"http://127.0.0.1:{web}/p.html"
    G = ("face", "jardin", "cour")
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            O = []
            for n in range(2):
                o = await Onglet(br).ouvrir(url, init=None, viewer=False)
                await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
                await o.ev("window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })")
                await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
                O.append(o)
            A, B = O
            await A.pg.set_viewport_size({"width": 1000, "height": 900})
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(1300)
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(900)
            print("--- fenetre DJ : groupe replie")
            txt = await A.ev(TXT)
            rapport("Groupe scene : 3 / 3 allum" in txt and "solo" in txt and "face" not in txt and "jardin" not in txt, "une ligne pour le groupe (3 / 3 allumes), le projecteur sans groupe garde sa ligne, les autres sont caches", txt)
            rapport(await A.ev(BTN % WIN + "(/Tout .teindre/)") == 1, "bouton Tout eteindre")
            print("--- Tout eteindre")
            rapport(await A.ev(CLIC % WIN + "(/Tout .teindre/)"), "clic Tout eteindre")
            for o in (A, B):
                await o.pg.wait_for_function("%s.every(z => !!window.__v.lightState(z))" % json.dumps(list(G)), timeout=8000)
            rapport(not await B.ev("!!window.__v.lightState('solo')"), "les trois projecteurs du groupe eteints chez A et B, le projecteur seul reste allume")
            await A.pg.wait_for_timeout(1300)
            txt = await A.ev(TXT)
            rapport("Groupe scene : 0 / 3 allum" in txt and await A.ev(BTN % WIN + "(/Tout allumer/)") == 1, "la ligne dit 0 / 3, le bouton devient Tout allumer", txt)
            print("--- deplier, rallumer un projecteur, replier")
            rapport(await A.ev(CLIC % WIN + "(/^\\u25b8$/)"), "deplier le groupe")
            await A.pg.wait_for_timeout(500)
            txt = await A.ev(TXT)
            rapport(all(n in txt for n in G), "deplie : les trois projecteurs apparaissent", txt)
            rapport(await A.ev(LIGNE % WIN + "(/^jardin/)"), "rallumer jardin")
            await B.pg.wait_for_function("!window.__v.lightState('jardin')", timeout=8000)
            await A.pg.wait_for_timeout(1300)
            txt = await A.ev(TXT)
            rapport("Groupe scene : 1 / 3 allum" in txt and await A.ev(BTN % WIN + "(/Tout .teindre/)") == 1, "1 / 3 : le bouton propose de tout eteindre", txt)
            rapport(await A.ev(CLIC % WIN + "(/^\\u25be$/)"), "replier le groupe")
            await A.pg.wait_for_timeout(500)
            txt = await A.ev(TXT)
            rapport("jardin" not in txt and "cour" not in txt, "replie : les projecteurs du groupe sont caches", txt)
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
