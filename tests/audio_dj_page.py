#!/usr/bin/env python3
"""Tests 1.14.15 : playlist live du DJ, cote page (vrai presence_server.py, vraie page, deux onglets Chromium).

Zone audio `scene` (dossier attente, 3 pistes de 3 s, live: true = pas de dossier, le DJ donne l'adresse d'un fichier) ; fichier distant `dj.wav` de 40 s.
Verifie :
1.  zone : live: true conserve, sync "first" deduit ; la fenetre Voix (bouton Voix) montre le bloc « Playlist live » avec Lancer / Pause / Arreter ;
2.  sans cle ni DJ : pas de section DJ dans Voix (1.15.39o) ; la cle saisie la fait apparaitre (1.15.40) ; avec la cle et l'adresse du fichier : le live joue chez A et B (position d'horloge, meme fichier), la ligne dit EN DIRECT ;
3.  Pause (bouton) : la lecture s'arrete chez A et B, la ligne dit EN PAUSE, la position est gelee ; Reprendre : la lecture repart a la position gelee ;
4.  atténuation : MUSIC.duck(true) ramene le volume a 30 %, duck(false) le remet ;
5.  Arreter (bouton) : le live s'arrete, la liste d'attente reprend a sa position d'horloge ;
6.  adresse refusee (ftp) : message, rien ne part ; aucune erreur de page.
Non teste : la voix reelle (WebRTC) qui declenche l'attenuation, Windows, Edge, mp3. Lancer : python tests/audio_dj_page.py (apres python build.py)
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
LIVE = [40]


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


async def clic(o, texte):
    return await o.ev("(t => { const b = [...document.querySelectorAll('button')].find(x => x.textContent.includes(t) && x.offsetParent); if (!b) return false; b.click(); return true; })(%s)" % json.dumps(texte))


async def main():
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
    zones = [{"id": "scene", "label": "Scene", "x": 0, "y": 15, "z": 0, "radius": 12, "music": "attente", "live": True},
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
            rapport(zs["scene"].get("live") is True and zs["scene"].get("sync") == "first", "zone : live: true conserve, sync first deduit", zs["scene"])
            print("--- fenetre Voix, bloc Playlist live")
            try:
                await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)      # le bouton n'apparait qu'une fois la voix annoncee par le serveur (rafraichi chaque seconde)
            except Exception:
                pass
            rapport(await A.ev("(() => { const b = document.getElementById('voiceBtn'); if (!b || b.hidden) return false; b.click(); return true; })()"), "le bouton Voix est la et s'ouvre")
            await A.pg.wait_for_timeout(500)
            # 1.15.39o : la section DJ de Voix n'apparait qu'au DJ ou a un createur (cle du salon memorisee) ; 1.15.40 : la cle saisie la fait apparaitre aussitot
            txt = await A.ev("document.body.innerText")
            rapport("DJ \u25b8" not in txt and "Playlist live" not in txt, "sans cle ni DJ : pas de section DJ dans Voix", txt[-500:])
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[eé]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(300)
            rapport(await clic(A, "DJ \u25b8"), "la cle saisie fait apparaitre la section DJ (bouton DJ \u25b8)")
            await A.pg.wait_for_timeout(500)
            txt = await A.ev("document.body.innerText")
            rapport("Musique et vidéo (DJ)" in txt and "▶ Lancer" in txt and "⏸ Pause" not in txt, "bloc Musique et video : Lancer seul tant que le live est arrete (1.17.35)", txt[-500:])
            await A.ev("window.__v.getZones() && 0")
            champs = await A.ev("[...document.querySelectorAll('input[type=text]')].map(i => i.placeholder)")
            rapport(any("Fichier distant" in c for c in champs) and any("clé" in c.lower() or "cle" in c.lower() for c in champs), "champs : fichier distant et cle", champs)
            await A.ev("(() => { const f = [...document.querySelectorAll('input[type=text]')]; const k = f.find(i => /cl[eé]/i.test(i.placeholder)); const u = f.find(i => i.placeholder.includes('Fichier distant')); const set = (e, v) => { e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }; set(k, %s); set(u, %s); })()" % (json.dumps(CLE), json.dumps("ftp://x/a.wav")))
            await clic(A, "Lancer"); await A.pg.wait_for_timeout(800)
            rapport(not (await A.ev(POS))["lv"], "adresse ftp : refusee, rien ne part")
            await A.ev("(() => { const u = [...document.querySelectorAll('input[type=text]')].find(i => i.placeholder.includes('Fichier distant')); u.value = %s; })()" % json.dumps(f"http://127.0.0.1:{web}/dj.wav"))
            for o in O:
                await o.ev("window.__v.teleportTo([0, 15, 4], 0)")
            await clic(A, "Lancer")
            await A.pg.wait_for_function("window.__m.liveOn() && window.__m.playing()", timeout=20000)
            await B.pg.wait_for_function("window.__m.liveOn() && window.__m.playing()", timeout=20000)
            await A.pg.wait_for_timeout(1500)
            a1, b1 = await A.ev(POS), await B.ev(POS)
            ref = a1["now"] - a1["lv"]["t0"]
            rapport(a1["lv"]["url"].endswith("/dj.wav") and abs(a1["time"] - ref) < 2.0 and abs(b1["time"] - ref) < 2.5, "live distant : joue a la position d'horloge chez A et B", (a1, b1))
            rapport("EN DIRECT" in a1["info"], "ligne EN DIRECT", a1["info"])
            print("--- pause / reprise")
            await clic(A, "Pause"); await A.pg.wait_for_timeout(1500); await B.pg.wait_for_timeout(300)
            a2, b2 = await A.ev(POS), await B.ev(POS)
            rapport(a2["lv"].get("pause") is not None and b2["lv"].get("pause") is not None and not a2["playing"] and not b2["playing"] and "PAUSE" in a2["info"], "pause : lecture arretee chez A et B, ligne EN PAUSE", (a2, b2))
            await A.pg.wait_for_timeout(1500)
            a3 = await A.ev(POS)
            rapport(abs(a3["time"] - a2["time"]) < 0.3 and a3["lv"]["pause"] == a2["lv"]["pause"], "position gelee pendant la pause", (a2["time"], a3["time"]))
            await clic(A, "Reprendre")
            await A.pg.wait_for_function("window.__m.playing()", timeout=10000)
            await B.pg.wait_for_function("window.__m.playing()", timeout=10000)
            await A.pg.wait_for_timeout(1500)
            a4, b4 = await A.ev(POS), await B.ev(POS)
            rapport(a4["lv"].get("pause") is None and abs(a4["time"] - a2["time"] - 1.5) < 2.0 and abs(b4["time"] - a4["time"]) < 2.2, "reprise : repart a la position gelee, A et B ensemble", (a2["time"], a4["time"], b4["time"]))
            print("--- attenuation")
            v0 = (await A.ev(POS))["vol"]
            await A.ev("window.__m.duck(true)"); v1 = (await A.ev(POS))["vol"]
            await A.ev("window.__m.duck(false)"); v2 = (await A.ev(POS))["vol"]
            rapport(v0 is None or (abs(v1 - 0.3 * v0) < 0.02 and abs(v2 - v0) < 0.01), "duck : volume x0,3 puis rendu", (v0, v1, v2))
            print("--- arret")
            await clic(A, "Arrêter")
            await A.pg.wait_for_timeout(2500)
            a5, b5 = await A.ev(POS), await B.ev(POS)
            rapport(not a5["liveOn"] and not b5["liveOn"] and a5["playing"] and b5["playing"], "Arreter : le live s'arrete, l'attente reprend chez A et B", (a5, b5))
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
