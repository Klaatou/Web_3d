#!/usr/bin/env python3
"""Tests 1.14.17 : live avec l'adresse d'un fichier distant fixe dans la zone (`"live": "https://.../dj.wav"`).

Verifie :
1.  zones : l'adresse est conservee par gen_tpl.py puis par core.js (page), sync "first" deduit ; une adresse ftp, un nom avec ":" sont ecartes ; zone `live: true` inchangee ;
2.  le champ « Fichier distant » de la fenetre Voix montre l'adresse de la zone (en indication) ; Lancer sans rien taper : le fichier de la zone joue chez A et B
    a la position d'horloge (duree lue par la page du DJ), la ligne dit EN DIRECT ; la page ne cherche pas de dossier live de ce nom (aucune erreur) ;
3.  pause / reprise ; fin du live a la fin du fichier (duree courte) : la liste d'attente reprend ; aucune erreur de page.
Lancer : python tests/live_url_page.py (apres python build.py)
"""
import asyncio, hashlib, json, math, os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import functools, http.server, threading

SALON = "dj"
CLE = "ABCD-EFGH-JKMN"
SEL = "sel-sync"
PERM = [3, 3, 3]
LIVE = [8]


def wav(path, secondes, hz=440):
    n = 8000 * secondes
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


async def recv_t(ws, t, delai=2.0):
    fin = time.monotonic() + delai
    while True:
        reste = fin - time.monotonic()
        if reste <= 0:
            return None
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), reste))
        except asyncio.TimeoutError:
            return None
        if m.get("t") == t:
            return m


async def dj_unused(port, *msgs):
    import websockets.asyncio.client
    ws = await websockets.asyncio.client.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": "DJ", "uid": "d" * 24, "spectator": True}))
    await recv_t(ws, "welcome")
    for m in msgs:
        await asyncio.sleep(0.25)
        await ws.send(json.dumps(m))
    await asyncio.sleep(0.4)
    await ws.close()



POS = """(() => {
  const v = window.__v, m = window.__m;
  const lv = v.syncState('scene', 'live'), now = v.syncNow();
  const a = document.querySelector('audio'), au = [...document.querySelectorAll('audio')];
  const info = (() => { const e = document.getElementById('musicInfo'); return e && !e.hidden ? e.textContent : ''; })();
  return { lv, now, liveOn: m.liveOn(), playing: m.playing(), time: m.time(), vol: m.level(), info, synced: m.synced() };
})()"""


def editeur():
    v = (DIST / "glb-viewer.html").read_text(encoding="utf-8")
    rapport("viewer.zf.audio.sync" in v and "viewer.zf.audio.live" in v and "viewer.zf.audio.livefree" in v, "viewer : les champs liste commune, live et live libre sont dans l'editeur")


async def clic(o, texte):
    return await o.ev("(t => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes(t) && x.offsetParent); if (!b) return false; b.click(); return true; })(%s)" % json.dumps(texte))


async def main():
    editeur()
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(site / "sol.glb")
    for i, d in enumerate(PERM):
        wav(site / "attente" / f"{i + 1}-p.wav", d, 300 + 100 * i)
    run(DIST / "glb2html.py", "--audio-list", site / "attente")
    wav(site / "dj.wav", LIVE[0], 500)
    srv0 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv0.serve_forever, daemon=True).start()
    web = srv0.server_address[1]
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    zones = [{"id": "scene", "label": "Scene", "x": 0, "y": 15, "z": 0, "radius": 12, "music": "attente", "live": f"http://127.0.0.1:{web}/dj.wav"},
             {"id": "ftp", "label": "Ftp", "x": 40, "y": 15, "z": 0, "radius": 5, "music": "attente", "live": "ftp://x/y.wav"},
             {"id": "coln", "label": "Coln", "x": -40, "y": 15, "z": 0, "radius": 5, "music": "attente", "live": "a:b"},
             {"id": "libre", "label": "Libre", "x": 0, "y": 15, "z": 60, "radius": 5, "music": "attente", "live": True},
             {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = site / "p.html"
    html(site / "sol.glb", "-o", out, "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    t = out.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const MUSIC = (() => {", "const MUSIC = window.__m = (() => {")):
        assert a in t, a
        t = t.replace(a, b, 1)
    out.write_text(t, encoding="utf-8")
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
                await o.pg.keyboard.press("ControlLeft")
                O.append(o)
            A, B = O
            await A.pg.wait_for_function("window.__m.playing()", timeout=20000)
            zs = {z["id"]: z for z in await A.ev("window.__v.getZones()")}
            u = f"http://127.0.0.1:{web}/dj.wav"
            rapport(zs["scene"].get("live") == u and zs["scene"].get("sync") == "first", "zone : l'adresse du fichier est conservee (gen_tpl puis core), sync first", zs["scene"])
            rapport(not zs["ftp"].get("live") and not zs["coln"].get("live"), "adresse ftp et nom avec : ecartes", (zs["ftp"], zs["coln"]))
            rapport(zs["libre"].get("live") is True, "live: true inchange", zs["libre"])
            print("--- Lancer sans rien taper")
            try:
                await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            except Exception:
                pass
            await A.ev("(() => { const b = document.getElementById('voiceBtn'); if (b && !b.hidden) b.click(); })()")
            await A.pg.wait_for_timeout(500)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[eé]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))      # 1.15.39o : la section DJ n'apparait qu'avec la cle du salon memorisee (ou au DJ)
            await A.pg.wait_for_timeout(300)
            await clic(A, "DJ \u25b8"); await A.pg.wait_for_timeout(500)
            champs = await A.ev("[...document.querySelectorAll('input[type=text]')].map(i => i.placeholder)")
            rapport(u in champs, "le champ Fichier distant montre l'adresse de la zone", champs)
            for o in O:
                await o.ev("window.__v.teleportTo([0, 15, 4], 0)")
            await clic(A, "Lancer")
            await A.pg.wait_for_function("window.__m.liveOn() && window.__m.playing()", timeout=20000)
            await B.pg.wait_for_function("window.__m.liveOn() && window.__m.playing()", timeout=20000)
            a1, b1 = await A.ev(POS), await B.ev(POS)
            ref = a1["now"] - a1["lv"]["t0"]
            await A.pg.wait_for_timeout(1500)
            a1 = await A.ev(POS)
            rapport(a1["lv"]["url"] == u and abs(a1["lv"]["len"] - LIVE[0]) < 0.3 and abs(a1["time"] - ref) < 2.0 and abs(b1["time"] - ref) < 2.5, "le fichier de la zone joue chez A et B a la position d'horloge, duree lue", (a1, b1))
            rapport("EN DIRECT" in a1["info"], "ligne EN DIRECT", a1["info"])
            print("--- pause, fin du fichier")
            await clic(A, "Pause"); await A.pg.wait_for_timeout(1200)
            a2 = await A.ev(POS)
            rapport(a2["lv"].get("pause") is not None and not a2["playing"], "pause : lecture arretee", a2)
            await clic(A, "Reprendre")
            await A.pg.wait_for_function("!window.__m.liveOn()", timeout=20000)
            await A.pg.wait_for_timeout(2500)
            a3, b3 = await A.ev(POS), await B.ev(POS)
            rapport(not a3["liveOn"] and a3["playing"] and b3["playing"] and not a3["lv"], "fin du fichier : l'attente reprend chez A et B", (a3, b3))
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
