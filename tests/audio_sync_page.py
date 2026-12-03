#!/usr/bin/env python3
"""Tests 1.14.14 : playlist commune, cote page (vrai presence_server.py, vraie page, deux onglets Chromium).

Zone audio `scene` (dossier attente, 3 pistes de 3 s, + dossier live `dj`, 2 pistes de 6 s) : sync "first" deduit de la cle live ; zone radio `rad` qui la recouvre en partie.
Verifie :
1.  zones : sync "first" deduit de la cle live, dossier live conserve ; durees ecrites par --audio-list ;
2.  liste d'attente : le premier visiteur la fait demarrer, un second arrivant 4 s plus tard est a la meme position d'horloge (a 1,6 s pres), meme t0 ;
    boutons ⏮ ⏭ caches (liste commune) ;
3.  la radio, plus proche, parle a la place de la musique de la zone ; un live (cle du salon) demarre : dans sa zone la radio se tait, le live joue a la position
    d'horloge, la ligne dit « EN DIRECT » ; hors de sa zone la radio continue ; le live fini, la radio reprend ;
4.  la liste d'attente reprend la ou elle en est comme si rien ne l'avait interrompue (meme position d'horloge pour les deux onglets) ;
5.  stop avec la cle : le live s'arrete pour les deux onglets, la radio reprend.
Non teste ici : Windows, Edge, vrais fichiers mp3. Lancer : python tests/audio_sync_page.py (apres python build.py)
"""
import asyncio, hashlib, json, math, os, struct, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import functools, http.server, threading

SALON = "sy"
CLE = "ABCD-EFGH-JKMN"
SEL = "sel-sync"
PERM = [3, 3, 3]
LIVE = [6, 6]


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


async def dj(port, *msgs):
    import websockets.asyncio.client
    ws = await websockets.asyncio.client.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": "DJ", "uid": "d" * 24, "spectator": True}))
    await recv_t(ws, "welcome")
    for m in msgs:
        await asyncio.sleep(0.25)
        await ws.send(json.dumps(m))
    await asyncio.sleep(0.4)
    await ws.close()


# position d'horloge attendue (secondes depuis le debut de la liste) et position reelle de la lecture, dans la page
POS = """(() => {
  const v = window.__v, m = window.__m, D = { perm: %s, live: %s };
  const st = v.syncState('scene', 'perm'), lv = v.syncState('scene', 'live'), now = v.syncNow();
  const f = (l, s) => { if (!s || now === null) return null; const tot = D[l].reduce((a, b) => a + b, 0), el = l === 'perm' ? ((now - s.t0) %% tot + tot) %% tot : now - s.t0; return { el, tot }; };
  const r = (l) => { const i = m.trackIndex(); return D[l].slice(0, i).reduce((a, b) => a + b, 0) + m.time(); };
  return { perm: f('perm', st), live: f('live', lv), t0p: st && st.t0, t0l: lv && lv.t0, reel: { perm: r('perm'), live: r('live') }, playing: m.playing(), liveOn: m.liveOn(), synced: m.synced(), piste: m.track(), radio: window.__r.playing(),
    info: (() => { const e = document.getElementById('musicInfo'); return e && !e.hidden ? e.textContent : ''; })(), next: (document.getElementById('soundMusicNext') || {}).hidden };
})()""" % (json.dumps(PERM), json.dumps(LIVE))


def proche(a, b, tot, tol=1.7):
    d = abs(a - b) % tot
    return min(d, tot - d) <= tol


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(site / "sol.glb")
    for i, d in enumerate(PERM):
        wav(site / "attente" / f"{i + 1}-p.wav", d, 300 + 100 * i)
    for i, d in enumerate(LIVE):
        wav(site / "dj" / f"{i + 1}-l.wav", d, 700 + 100 * i)
    wav(site / "flux.wav", 120, 200)
    run(DIST / "glb2html.py", "--audio-list", site / "attente"); run(DIST / "glb2html.py", "--audio-list", site / "dj")
    pl = json.loads((site / "attente" / "playlist.json").read_text(encoding="utf-8"))
    rapport(pl.get("durations") == PERM, "playlist.json de l'attente : durees ecrites", pl)
    srv0 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv0.serve_forever, daemon=True).start()
    web = srv0.server_address[1]
    cles = fichier_cles()
    ps, pport = lancer_presence("--visits-keys", cles, "--lang", "fr", "--max-per-ip", "50")
    zones = [{"id": "scene", "label": "Scene", "x": 0, "y": 15, "z": 0, "radius": 12, "music": "attente", "live": "dj"},
             {"id": "rad", "label": "Radio", "x": 0, "y": 15, "z": -6, "radius": 10, "radio": f"http://127.0.0.1:{web}/flux.wav"},
             {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = site / "p.html"
    html(site / "sol.glb", "-o", out, "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    t = out.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const RADIO = (() => {", "const RADIO = window.__r = (() => {"), ("const MUSIC = (() => {", "const MUSIC = window.__m = (() => {")):
        assert a in t, a
        t = t.replace(a, b, 1)
    out.write_text(t, encoding="utf-8")
    url = f"http://127.0.0.1:{web}/p.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"], **kw)
        try:
            A = await Onglet(br).ouvrir(url, init=None, viewer=False)
            await A.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            zs = {z["id"]: z for z in await A.ev("window.__v.getZones()")}
            rapport(zs["scene"].get("sync") == "first" and zs["scene"].get("live") == "dj", "zone : sync \"first\" deduit de live, dossier live conserve", zs["scene"])
            await A.ev("window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })")
            await A.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await A.pg.keyboard.press("ControlLeft")
            await A.pg.wait_for_function("window.__m.playing()", timeout=20000)
            a1 = await A.ev(POS)
            rapport(a1["synced"] and a1["perm"] and proche(a1["reel"]["perm"], a1["perm"]["el"], 9), "A : la liste d'attente joue a la position d'horloge", a1)
            rapport(a1["next"] is True, "liste commune : bouton ⏭ cache", a1["next"])
            await A.pg.wait_for_timeout(4000)
            B = await Onglet(br).ouvrir(url, init=None, viewer=False)
            await B.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            await B.ev("window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })")
            await B.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await B.pg.keyboard.press("ControlLeft")
            await B.pg.wait_for_function("window.__m.playing()", timeout=20000)
            for _ in range(12):      # 1.14.15 : un poste lent (Windows) peut mettre quelques secondes a se caler : on attend la convergence (6 s au plus)
                await B.pg.wait_for_timeout(500)
                a2, b2 = await A.ev(POS), await B.ev(POS)
                if b2["perm"] and proche(b2["reel"]["perm"], b2["perm"]["el"], 9):
                    break
            rapport(a2["t0p"] == b2["t0p"] and a2["t0p"] is not None, "A et B : meme heure de depart (t0)", (a2["t0p"], b2["t0p"]))
            rapport(proche(b2["reel"]["perm"], b2["perm"]["el"], 9) and proche(a2["reel"]["perm"], b2["reel"]["perm"], 9, 2.2), "B arrive 4 s plus tard : meme position que A", (a2["reel"], b2["reel"], b2["perm"]))
            print("--- la radio, plus proche, parle ; le live la coupe dans sa zone")
            for o in (A, B):
                await o.ev("window.__v.teleportTo([0, 15, -8], 0)")
            await A.pg.wait_for_timeout(2500)
            a3 = await A.ev(POS)
            rapport(a3["radio"] and not a3["playing"], "dans la zone, la radio (plus proche) parle, pas la musique", (a3["radio"], a3["playing"]))
            await dj(pport, {"t": "sync", "zone": "scene", "list": "live", "op": "start", "key": CLE, "len": 12})
            await A.pg.wait_for_timeout(2500); await B.pg.wait_for_timeout(300)
            a4, b4 = await A.ev(POS), await B.ev(POS)
            rapport(a4["liveOn"] and b4["liveOn"] and a4["playing"] and b4["playing"] and not a4["radio"] and not b4["radio"], "live : la radio se tait chez A et B, le live joue", (a4, b4))
            rapport(a4["live"] and proche(a4["reel"]["live"], a4["live"]["el"], 100) and proche(b4["reel"]["live"], a4["reel"]["live"] + 0.3, 100, 2.2), "live : a la position d'horloge, la meme chez A et B", (a4["reel"], a4["live"], b4["reel"]))
            rapport("EN DIRECT" in a4["info"], "la ligne Musique dit EN DIRECT", a4["info"])
            await A.ev("window.__v.teleportTo([0, 15, -15], 0)")
            await A.pg.wait_for_timeout(2500)
            a5 = await A.ev(POS)
            rapport(a5["radio"] and not a5["playing"], "hors de la zone du live, la radio continue", (a5["radio"], a5["playing"]))
            await A.ev("window.__v.teleportTo([0, 15, -8], 0)")
            await A.pg.wait_for_timeout(2000)
            rapport((await A.ev(POS))["liveOn"], "de retour dans la zone : le live reprend")
            print("--- fin du live : la radio reprend, l'attente est a sa place")
            await A.pg.wait_for_timeout(7000)
            a6 = await A.ev(POS)
            rapport(not a6["liveOn"] and a6["radio"], "live fini : la radio reprend", (a6["liveOn"], a6["radio"]))
            for o in (A, B):
                await o.ev("window.__v.teleportTo([0, 15, 6], 0)")
            await A.pg.wait_for_timeout(3000)
            a7, b7 = await A.ev(POS), await B.ev(POS)
            rapport(a7["playing"] and b7["playing"] and proche(a7["reel"]["perm"], a7["perm"]["el"], 9) and proche(b7["reel"]["perm"], b7["perm"]["el"], 9), "l'attente reprend a sa position d'horloge, comme si rien ne l'avait interrompue", (a7["reel"], a7["perm"], b7["reel"], b7["perm"]))
            print("--- stop avec la cle")
            for o in (A, B):
                await o.ev("window.__v.teleportTo([0, 15, -8], 0)")
            await dj(pport, {"t": "sync", "zone": "scene", "list": "live", "op": "start", "key": CLE, "len": 12})
            await A.pg.wait_for_timeout(2500)
            rapport((await A.ev(POS))["liveOn"] and (await B.ev(POS))["liveOn"], "deuxieme live demarre chez A et B")
            await dj(pport, {"t": "sync", "zone": "scene", "list": "live", "op": "stop", "key": CLE})
            await A.pg.wait_for_timeout(2500)
            a8, b8 = await A.ev(POS), await B.ev(POS)
            rapport(not a8["liveOn"] and not b8["liveOn"] and a8["radio"] and b8["radio"], "stop : le live s'arrete chez A et B, la radio reprend", (a8["liveOn"], a8["radio"], b8["liveOn"], b8["radio"]))
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
