#!/usr/bin/env python3
"""Tests 1.17.33 : fenetre DJ sans serveur de presence, essai pour soi seul (cle djDemo), sources muettes.

 1. djDemo, sans serveur : un visiteur a la fenetre DJ, sans cle ; scene : radio coupee, musique lancee ; lumieres, couleur ; choisir un flux remet la radio ; ecran et musique arretes ;
 2. createur sans serveur : memes commandes ; visiteur sans djDemo : pas de fenetre DJ, rien ne bouge ;
 3. avec un serveur sans --dj-demo : deux visiteurs djDemo : chacun pour soi ; un vrai DJ arrive : l'essai est efface, la fenetre se ferme ; radio coupee par lui : elle ne fait plus taire la musique qu'il lance, et un message dit pourquoi.
 Non teste : Windows, Edge, vraies radios. Lancer : python tests/dj_seul.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, sys, threading, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
ZONES = [{"id": "poste", "label": "Poste", "x": 0, "y": 15, "z": -3, "radius": 30, "radio": [["Un", "a.wav"], ["Deux", "b.wav"]]}, {"id": "fond", "label": "Fond", "music": "audio", "x": 0, "y": 15, "z": -5, "radius": 30, "sync": "dj"},
         {"id": "p1", "label": "Projo", "light": True, "x": 0, "y": 19, "z": -5, "color": "#ffffff"}]
SCENES = [{"name": "Musique", "do": ["radio poste off", "light p1 color ff2020", "perm fond start"]}, {"name": "Noir", "do": ["perm fond stop", "light p1 off"]}]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def son(p, s=30):
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes((b"\x00\x10" * 8 + b"\x00\xf0" * 8) * (s * 500))


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "ds"; s.mkdir(); (s / "audio").mkdir(); sol_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea")
    x = s / "index.html"; t = x.read_text(encoding="utf-8"); a, b = "const viewer = createViewer(", "viewer.onVideoTalk = (z, g, d)"; assert t.count(a) == t.count(b) == 1
    x.write_text(t.replace(a, "const viewer = window.__v = createViewer(").replace(b, "window.__s = () => [RADIO.playing(), MUSIC.playing()];\n" + b), encoding="utf-8")
    son(s / "a.wav"); son(s / "b.wav"); son(s / "audio" / "m.wav"); (s / "audio" / "playlist.json").write_text(json.dumps({"tracks": ["m.wav"], "durations": [30]}))
    ps, port = lancer_presence("--lang", "fr", "--max-per-ip", "50"); c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); u = f"ws://127.0.0.1:{port}"
    for nom, k in (("seul", {"djDemo": True}), ("crea", {"Creator": True}), ("rien", {}), ("panne", {"djDemo": True, "presenceUrl": "ws://127.0.0.1:9", "room": "s1"}), ("vis", {"djDemo": True, "presenceUrl": u, "room": "s1"}), ("chef", {"Creator": True, "presenceUrl": u, "room": "s1"})):
        (s / (nom + ".config.json")).write_text(json.dumps(dict(c, **k))); (s / (nom + ".zones.json")).write_text(json.dumps(ZONES)); (s / (nom + ".scenes.json")).write_text(json.dumps(SCENES)); (s / (nom + ".glb")).write_bytes((s / "reg.glb").read_bytes())
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom):
            o = Onglet(br); await o.ouvrir(base + nom, init=None, viewer=False); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=60000)
            await o.ev("window.__v.walkStart({ pos: [0, 15, 3], yaw: 0 })"); await o.pg.keyboard.press("Shift")
            if nom in ("vis", "chef"): await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=20000)
            await o.pg.wait_for_timeout(2500); return o
        vu = lambda o: o.ev("!document.getElementById('djBtn').hidden"); dj = lambda o: o.ev("document.getElementById('djBtn').click()")
        L = "[...document.querySelectorAll('.vcRow')].filter(r => r.textContent.startsWith(%s) && r.querySelector('button'))"
        async def joue(o, n):
            await o.pg.wait_for_function("n => " + L % "n" + ".length > 0", arg=n, timeout=8000); await o.ev("n => " + L % "n" + "[0].querySelector('button').click()", n); await o.pg.wait_for_function("n => { const e = document.getElementById('toast'); return !e.hidden && e.textContent.includes(n); }", arg=n, timeout=15000); await o.pg.wait_for_timeout(1800)
        async def etat(o): return await o.ev("(() => { const v = window.__v; return [...window.__s(), !!v.radioCutState('poste'), !!v.lightState('p1'), v.lightSetHas('p1')]; })()")
        async def flux(o, i): await o.ev("i => { const e = [...document.querySelectorAll('select')].find(e => e.options.length === 2 && /Deux$/.test(e.options[1].text)); e.value = i; e.dispatchEvent(new Event('change')); }", i); await o.pg.wait_for_timeout(1500)
        try:
            print("--- 1. djDemo, sans serveur"); o = await ouvre("seul"); rapport(await vu(o), "un visiteur a le bouton DJ"); rapport((await etat(o))[:2] == [True, False], "au depart : la radio", await etat(o)); await dj(o); await o.pg.wait_for_timeout(800)
            T = await o.ev("[...document.querySelectorAll('.vcWin')].filter(w => !w.hidden).map(w => w.innerText).join()"); rapport("pour vous seul" in T and "Moi DJ" not in T, "fenetre : essai pour soi, pas de cle ni de Moi DJ", T[:200])
            await joue(o, "Musique"); e = await etat(o); rapport(e[:3] == [False, True, True] and e[4], "scene : radio coupee, musique, couleur", e); await joue(o, "Noir"); e = await etat(o); rapport(e[:4] == [False, False, True, True], "scene : plus de musique, projecteur eteint", e)
            await flux(o, 1); e = await etat(o); rapport(e[:3] == [True, False, False], "choisir un flux : la radio revient", e); rapport(not o.errs, "aucune erreur de page", o.errs)
            print("--- 2. createur sans serveur ; visiteur ordinaire"); o = await ouvre("crea"); await dj(o); await joue(o, "Musique"); e = await etat(o); rapport(e[:3] == [False, True, True] and e[4], "createur : la scene entiere, sans serveur", e)
            o = await ouvre("rien"); await o.ev("window.__v.radioCutCmd('poste', 'off', ''), window.__v.syncCmd('fond', 'perm', 'start', ''), window.__v.lightCmd('p1', 'off', '')"); e = await etat(o); rapport(not await vu(o) and e[2:4] == [False, False], "sans djDemo : pas de fenetre, aucune commande", e)
            o = await ouvre("panne"); await dj(o); await joue(o, "Musique"); await o.pg.wait_for_timeout(9000); e = await etat(o); rapport(e[:3] == [False, True, True] and e[4], "serveur injoignable : l'essai tient, malgre les tentatives de connexion", e)
            print("--- 3. avec un serveur"); A, B = await ouvre("vis"), await ouvre("vis"); await dj(A); await joue(A, "Musique"); a, b = await etat(A), await etat(B); rapport(a[:3] == [False, True, True] and b == [True, False, False, False, False], "A essaie : B ne voit rien", (a, b))
            C = await ouvre("chef"); await C.ev("window.__v.voiceDJ('')"); await A.pg.wait_for_timeout(2500); a = await etat(A); rapport(not await vu(A) and a[2:] == [False, False, False], "un vrai DJ : l'essai de A est efface, plus de bouton", a)
            await dj(C); await joue(C, "Musique"); await B.pg.wait_for_timeout(1500); a, b = await etat(A), await etat(B); rapport(a[:3] == b[:3] == [False, True, True], "sa scene : tous ont la musique, la radio coupee ne la fait pas taire", (a, b))
            await flux(B, 1); m = await B.ev("document.getElementById('toast').textContent"); rapport("coupée par le DJ" in m and (await etat(B))[2], "B choisit un flux : un message dit pourquoi la radio se tait", m); rapport(not (A.errs or B.errs or C.errs), "aucune erreur de page", (A.errs, B.errs, C.errs))
        finally:
            await br.close(); sv.shutdown(); ps.terminate()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
