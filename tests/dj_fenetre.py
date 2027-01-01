#!/usr/bin/env python3
"""Tests 1.15.42 : fenetre DJ (vrai presence_server.py, vraie page, deux onglets Chromium).

Zones : musique `scene` (attente a la demande du DJ + live libre), deux projecteurs, une radio `console`.
Verifie :
1.  non DJ : " Moi DJ " present, " Fin DJ " absent (pas de DJ) ;
2.  apres " Moi DJ " : " DJ : moi " une seule fois, plus de " DJ valide ", plus de " Moi DJ ", " Fin DJ " present ;
3.  la fenetre suit son contenu : aucun ascenseur, hauteur sous 92 % de l'ecran ;
4.  radio : un seul bouton, qui bascule Couper / Remettre, vu chez B ;
5.  playlist : Lancer / Arreter l'attente depuis la fenetre DJ, vus chez B ;
6.  " Fin DJ " : plus de DJ, " Moi DJ " revient ; aucune erreur de page.
7.  1.15.43 : projecteurs et radios, bouton en fin de ligne ; un DJ designe (sans cle) ne voit ni la cle, ni Moi DJ, ni Designer DJ, et commande les projecteurs.
Non teste : Windows, Edge. Lancer : python tests/dj_fenetre.py (apres python build.py)
"""
import asyncio, hashlib, json, math, os, struct, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SALON, CLE, SEL = "dj", "ABCD-EFGH-JKMN", "sel-sync"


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
    p = tmp / "cles_sync.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % WIN
BTN = "(re => { const w = %s; return [...w.querySelectorAll('button')].filter(b => re.test(b.textContent)).length; })"
CLIC = "(re => { const w = %s; const b = [...w.querySelectorAll('button')].find(b => re.test(b.textContent)); if (!b) return false; b.click(); return true; })"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    for i in range(3):
        wav(site / "attente" / f"{i + 1}-p.wav", 3, 300 + 100 * i)
    run(DIST / "glb2html.py", "--audio-list", site / "attente")
    wav(site / "flux.wav", 20, 500)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    zones = [{"id": "scene", "label": "Scene", "x": 0, "y": 15, "z": 0, "radius": 12, "music": "attente", "sync": "dj", "live": True},
             {"id": "projo1", "label": "projo1", "light": True, "x": 0, "y": 20, "z": 0, "aim": [0, 15, 5]},
             {"id": "projo2", "label": "projo2", "light": True, "x": 5, "y": 20, "z": 0, "aim": [0, 15, 5]},
             {"id": "console", "label": "Console DJ", "radio": [["Un", f"http://127.0.0.1:{web}/flux.wav"]], "x": 0, "y": 15, "z": 8, "radius": 20},
             {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = site / "p.html"
    html(site / "sol.glb", "-o", out, "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    url = f"http://127.0.0.1:{web}/p.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"], **kw)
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
            rapport(await A.ev("(() => { const b = document.getElementById('djBtn'); return !!b && !b.hidden; })()"), "bouton DJ visible avec la cle")
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(700)
            print("--- avant d'etre DJ")
            rapport(await A.ev(BTN % WIN + "(/^Moi DJ/)") == 1 and await A.ev(BTN % WIN + "(/^Fin DJ/)") == 0, "Moi DJ present, Fin DJ absent (pas de DJ)", await A.ev(TXT))
            await A.ev(CLIC % WIN + "(/^Moi DJ/)"); await A.pg.wait_for_timeout(1500)
            print("--- apres Moi DJ")
            txt = await A.ev(TXT)
            rapport(txt.count("DJ : moi") == 1 and "valid" not in txt, "DJ : moi une seule fois, plus de DJ valide", txt[:120])
            rapport(await A.ev(BTN % WIN + "(/^Moi DJ/)") == 0 and await A.ev(BTN % WIN + "(/^Fin DJ/)") == 1, "plus de Moi DJ, Fin DJ present")
            print("--- taille de la fenetre")
            m = await A.ev("(() => { const w = %s; const b = w.querySelector('.vcBody'); return { h: w.getBoundingClientRect().height, sc: b.scrollHeight, cl: b.clientHeight }; })()" % WIN)
            rapport(m["sc"] <= m["cl"] + 1 and m["h"] < 0.92 * 900, "aucun ascenseur, hauteur sous 92 % de l'ecran", m)
            print("--- projecteurs et radios : le bouton est en fin de ligne, sur la ligne de ce qu'il commande")
            lg = await A.ev("(() => { const w = %s; return [...w.querySelectorAll('.vcRow')].filter(r => /projo|Console/.test(r.textContent)).map(r => { const q = r.getBoundingClientRect(), b = [...r.querySelectorAll('button')].pop().getBoundingClientRect(); return [Math.round(q.right - b.right), Math.round(b.right), r.querySelectorAll('button').length, r.querySelector('span') ? r.querySelector('span').textContent : '']; }); })()" % WIN)
            rapport(len(lg) == 3 and all(x[0] <= 2 and x[2] == (1 if x[3].startswith('Console') else 2) and x[3] for x in lg) and max(x[1] for x in lg) - min(x[1] for x in lg) <= 1, "2 projecteurs et 1 radio : texte et bouton sur la meme ligne, boutons alignes a droite", lg)
            print("--- radio : un seul bouton bascule")
            RB = BTN % WIN + "(/la radio/i)"
            rapport(await A.ev(RB) == 1, "un seul bouton radio", await A.ev(RB))
            rapport(await A.ev(CLIC % WIN + "(/Couper la radio/)"), "Couper la radio")
            await A.pg.wait_for_function("window.__v.radioCutState('console')", timeout=8000)
            await B.pg.wait_for_function("window.__v.radioCutState('console')", timeout=8000)
            await A.pg.wait_for_timeout(1300)
            rapport(await A.ev(RB) == 1 and await A.ev(CLIC % WIN + "(/Remettre la radio/)"), "meme bouton devenu Remettre la radio")
            await B.pg.wait_for_function("!window.__v.radioCutState('console')", timeout=8000)
            rapport(True, "radio remise chez B")
            print("--- playlist depuis la fenetre DJ")
            rapport(await A.ev(CLIC % WIN + "(/Lancer l.attente/)"), "Lancer l'attente")
            await A.pg.wait_for_function("!!window.__v.syncState('scene', 'perm')", timeout=8000)
            await B.pg.wait_for_function("!!window.__v.syncState('scene', 'perm')", timeout=8000)
            rapport(True, "attente lancee chez A et B")
            await A.pg.wait_for_timeout(1300)
            rapport(await A.ev(CLIC % WIN + "(/Arr.ter l.attente/)"), "Arreter l'attente")
            await A.pg.wait_for_function("!window.__v.syncState('scene', 'perm')", timeout=8000)
            await B.pg.wait_for_function("!window.__v.syncState('scene', 'perm')", timeout=8000)
            rapport(True, "attente arretee chez A et B")
            print("--- DJ designe par le createur : pas de cle, pas de Moi DJ ni Designer DJ")
            rapport(await A.ev(CLIC % WIN + "(/^D.signer DJ/)"), "A (createur) designe B")
            await B.pg.wait_for_function("window.__v.voiceInfo().djMe", timeout=8000)
            await B.pg.wait_for_function("(() => { const b = document.getElementById('djBtn'); return !!b && !b.hidden; })()", timeout=8000)
            await B.ev("document.getElementById('djBtn').click()"); await B.pg.wait_for_timeout(900)
            rapport(not await B.ev("!!(%s).querySelector('input.vcKey')" % WIN), "chez B : pas de champ de cle")
            rapport(await B.ev(BTN % WIN + "(/^Moi DJ/)") == 0 and await B.ev(BTN % WIN + "(/D.signer DJ/)") == 0 and await B.ev(BTN % WIN + "(/^Fin DJ/)") == 1, "chez B : ni Moi DJ ni Designer DJ, Fin DJ present", await B.ev(TXT))
            rapport(await B.ev(CLIC % WIN + "(/teindre/)"), "B eteint un projecteur sans cle")
            await A.pg.wait_for_function("!!window.__v.lightState('projo1') || !!window.__v.lightState('projo2')", timeout=8000)
            rapport(True, "projecteur eteint vu chez A")
            await A.pg.wait_for_timeout(1300)
            print("--- Fin DJ")
            rapport(await A.ev(CLIC % WIN + "(/^Fin DJ/)"), "Fin DJ")
            await A.pg.wait_for_function("window.__v.voiceInfo().djId === 0", timeout=8000)
            await A.pg.wait_for_timeout(1300)
            rapport(await A.ev(BTN % WIN + "(/^Moi DJ/)") == 1 and await A.ev(BTN % WIN + "(/^Fin DJ/)") == 0, "plus de DJ : Moi DJ revient, Fin DJ part")
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
