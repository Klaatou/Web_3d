#!/usr/bin/env python3
"""Tests 1.17.36 : un live s'entend chez tous ceux qui sont dans sa zone ; qui lance une musique l'entend ; fenetre DJ : le nom de la zone une fois.

 1. B a coche la radio (la musique s'est decochee seule) : le live de A passe quand meme, la case Musique se coche ; fin du live : la radio revient, la case se decoche ;
 2. B coche la radio pendant le live : il garde la radio, pour ce live seulement ; B decoche Musique lui-meme : plus aucun live ;
 3. A ecoute la radio et lance l'attente : il l'entend ; fenetre : nom une fois, puis Live et Attente.
 Non teste : Windows, Edge, vraies radios. Lancer : python tests/live_entendu.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, subprocess, sys, threading, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
ZONES = [{"id": "poste", "label": "Poste", "x": 0, "y": 15, "z": 0, "radius": 30, "radio": [["Un", "a.wav"]]}, {"id": "fond", "label": "Musique de la salle", "music": "audio", "live": "direct", "x": 0, "y": 15, "z": -6, "radius": 30, "sync": "dj"}]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def son(p, s=120):
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes((b"\x00\x10" * 8 + b"\x00\xf0" * 8) * (s * 500))


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "le"; s.mkdir(); sol_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea"); x = s / "index.html"; t = x.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const MUSIC = (() => {", "const MUSIC = window.__m = (() => {"), ("const RADIO = (() => {", "const RADIO = window.__r = (() => {")): assert t.count(a) == 1, a; t = t.replace(a, b)
    x.write_text(t, encoding="utf-8")
    for d in ("audio", "direct"): (s / d).mkdir(); son(s / d / "m.wav"); (s / d / "playlist.json").write_text(json.dumps({"tracks": ["m.wav"], "durations": [120]}))
    son(s / "a.wav"); port = port_libre(); ps = subprocess.Popen([sys.executable, str(DIST / "presence_server.py"), "--host", "127.0.0.1", "--port", str(port), "--identities", "", "--objects-dir", str(tmp / "po"), "--lang", "fr", "--max-per-ip", "50", "--dj-demo", "scene"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp); vider(ps); attendre_port(port, ps, "presence_server")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); c.update(presenceUrl=f"ws://127.0.0.1:{port}", room="scene", djDemo=True); (s / "reg.config.json").write_text(json.dumps(c)); (s / "reg.zones.json").write_text(json.dumps(ZONES))
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"], **kw)
        async def ouvre(nom):
            o = Onglet(br); await o.ouvrir(base + "#pos=0,15,3,0&name=" + nom, init=None, viewer=False); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model && window.__v.walking", timeout=60000); await o.pg.keyboard.press("Shift"); await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=20000); await o.pg.wait_for_timeout(1500); return o
        ETAT = "[window.__r.playing(), window.__m.playing(), window.__m.liveOn(), document.getElementById('visMusic').checked, document.getElementById('visRadio').checked]"
        async def attend(o, v, d=12):   # [radio, musique, live, case Musique, case Radio]
            for _ in range(d * 4):
                e = await o.ev(ETAT)
                if e == v: return True, e
                await o.pg.wait_for_timeout(250)
            return False, e
        coche = lambda o, i: o.ev("i => document.getElementById(i).click()", i)
        async def dj(a): await A.ev("a => document.querySelector('.vcWin:not([hidden]) [data-act=\"' + a + '\"]').click()", a); await A.pg.wait_for_timeout(1200)
        try:
            print("--- 1. live chez qui ecoute la radio"); A, B = await ouvre("Alice"), await ouvre("Bruno")
            for o in (A, B): await coche(o, "visMusic"); await coche(o, "visMusic"); await coche(o, "visRadio"); ok, e = (await attend(o, [True, False, False, False, True])) if await o.ev("document.getElementById('visRadio').checked") else (False, None); rapport(ok, "radio cochee : elle joue, musique decochee seule", e)
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(1500); T = await A.ev("document.querySelector('.vcWin:not([hidden])').innerText"); rapport(T.count("Musique de la salle") == 1 and "Live : arrêté" in T and "Attente : arrêtée" in T, "fenetre DJ : le nom une fois, puis Live et Attente", T[-400:])
            await dj("live:start"); ok, e = await attend(B, [False, True, True, True, True]); rapport(ok, "B, a la radio : le live passe, la case Musique se coche", e); ok, e = await attend(A, [False, True, True, True, True]); rapport(ok, "A, a la radio aussi : il entend ce qu'il lance", e)
            await dj("live:stop"); ok, e = await attend(B, [True, False, False, False, True]); rapport(ok, "fin du live : la radio revient, la case se decoche", e)
            print("--- 2. choix du visiteur"); await dj("live:start"); await attend(B, [False, True, True, True, True]); await coche(B, "visRadio"); await coche(B, "visRadio"); ok, e = await attend(B, [True, False, True, False, True]); rapport(ok, "B coche la radio pendant le live : il garde la radio", e)
            await dj("live:stop"); await B.pg.wait_for_timeout(1000); await dj("live:start"); ok, e = await attend(B, [False, True, True, True, True]); rapport(ok, "le live suivant s'entend de nouveau", e)
            await coche(B, "visMusic"); ok, e = await attend(B, [True, False, True, False, True]); rapport(ok, "B decoche Musique : plus de live", e); await dj("live:stop"); await B.pg.wait_for_timeout(1000); await dj("live:start"); await B.pg.wait_for_timeout(2500); e = await B.ev(ETAT); rapport(e[:2] == [True, False] and not e[3], "son choix tient pour le live suivant", e)
            await B.pg.reload(); await B.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model && window.__v.walking", timeout=60000); await B.pg.keyboard.press("Shift"); await B.pg.wait_for_timeout(5000); e = await B.ev(ETAT); rapport(not e[1] and not e[3], "et apres F5", e)
            print("--- 3. qui lance l'attente l'entend"); await dj("live:stop"); await coche(A, "visMusic"); await coche(A, "visRadio"); await coche(A, "visRadio"); ok, e = await attend(A, [True, False, False, False, True]); await dj("perm:fond"); ok2, f = await attend(A, [False, True, False, True, True]); rapport(ok2, "A, a la radio : il entend l'attente qu'il lance", (e, f))
            rapport(not (A.errs or B.errs), "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close(); sv.shutdown(); ps.terminate()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
