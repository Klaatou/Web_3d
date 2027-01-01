#!/usr/bin/env python3
"""Tests 1.15.44 : ecrans video communs (sync) lances et arretes par le DJ (vrai presence_server.py, vraie page, deux onglets Chromium).

Verifie :
1.  glb2html.py --video-list ecrit les durees (webm) ; le lecteur mp4 donne la bonne duree ;
2.  nettoyage de zone : sync "dj" et sync true (-> "first") gardes sur un ecran video, rien sur un ecran ordinaire ;
3.  ecran "dj" : rien ne joue avant le lancement (les deux onglets) ; la fenetre DJ a Lancer la video / Arreter la video ;
4.  apres Lancer : les deux onglets jouent la meme position (ecart < 2 s, meme piste) ; le clic ne met pas en pause (ecran verrouille) ;
5.  Arreter la video : les deux onglets s'arretent ;
6.  ecran "first" (sync true) : joue des le premier visiteur, meme position chez A et B ;
7.  aucune erreur de page.
Prerequis : playwright, ffmpeg (PATH ou tests/ffmpeg.chemin.txt), python build.py avant. Lancer : python tests/zone_video_dj.py
"""
import asyncio, hashlib, json, os, sys, subprocess, http.server, functools, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import ffmpeg_chemin
FFMPEG = ffmpeg_chemin.trouver()

SALON, CLE, SEL = "vdj", "ABCD-EFGH-JKMN", "sel-vdj"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def clip(path, secondes, codec="libvpx"):
    r = subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=15", "-t", str(secondes), "-c:v", codec, "-pix_fmt", "yuv420p", str(path)], capture_output=True, text=True)
    if r.returncode:
        sys.exit("[ECHEC] ffmpeg : " + r.stderr[-300:])


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_sync.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
BTN = "(re => { const w = %s; return [...w.querySelectorAll('button')].filter(b => re.test(b.textContent)).length; })"
CLIC = "(re => { const w = %s; const b = [...w.querySelectorAll('button')].find(b => re.test(b.textContent)); if (!b) return false; b.click(); return true; })"
# etat de l'ecran : lecture, piste, position dans la liste (secondes depuis le debut de la liste), verrou
ETAT = """(id) => { let r = null; window.__v.scene.traverse(n => { const s = n.userData && n.userData.vid; if (s && n.parent && n.parent.userData.zoneId === id) {
    const d = s.tracks ? s.tracks.map(t => t.dur || 0) : [], ti = s.ti || 0, v = s.v;
    r = { ready: s.ready, play: !!(v && !v.paused), ti, t: v ? v.currentTime : -1, glob: d.slice(0, ti).reduce((a, b) => a + b, 0) + (v ? v.currentTime : 0), tot: d.reduce((a, b) => a + b, 0), hold: !!(s.hold && s.hold()) }; } }); return r; }"""


async def etat(o, i):
    return await o.ev("(%s)(%s)" % (ETAT, json.dumps(i)))


async def attendre(o, i, cond, ms=15000):
    for _ in range(ms // 150):
        e = await etat(o, i)
        if e and cond(e):
            return e
        await o.pg.wait_for_timeout(150)
    return await etat(o, i)


def ecart(a, b):
    d = abs(a["glob"] - b["glob"]); tot = a["tot"] or 1
    return min(d, tot - d)


async def main():
    from playwright.async_api import async_playwright
    if not FFMPEG:
        sys.exit("[ECHEC] ffmpeg introuvable")
    site = tmp / "site"; cl = site / "medias" / "clips"; cl.mkdir(parents=True); sol_glb(site / "sol.glb")
    clip(cl / "1-a.webm", 4); clip(cl / "2-b.webm", 6)
    r = run(DIST / "glb2html.py", "--video-list", cl)
    pl = json.loads((cl / "playlist.json").read_text(encoding="utf-8"))
    d = pl.get("durations") or []
    rapport(pl.get("tracks") == ["1-a.webm", "2-b.webm"] and len(d) == 2 and abs(d[0] - 4) < 0.5 and abs(d[1] - 6) < 0.5, "--video-list ecrit les durees (webm)", pl)
    clip(site / "t.mp4", 5, "libx264")
    sys.path.insert(0, str(DIST))
    import importlib.util
    sp = importlib.util.spec_from_file_location("g2h", str(DIST / "glb2html.py")); g2h = importlib.util.module_from_spec(sp); sp.loader.exec_module(g2h)
    dm = g2h.audio_duration(site / "t.mp4")
    rapport(dm is not None and abs(dm - 5) < 0.5, "duree d'un mp4", dm)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    V = lambda i, x, **k: dict({"id": i, "type": "video", "label": "Ecran " + i, "x": x, "y": 16.6, "z": -4, "radius": 20, "w": 3, "h": 0, "yaw": 0, "folder": "clips"}, **k)
    zones = [V("ecdj", -2, sync="dj"), V("ecfirst", 1, sync=True), V("ecnorm", 4),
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
            for o in O:   # meme point de vue pour les deux onglets (l'orientation d'un onglet qui n'a pas le focus peut deriver)
                await o.ev("window.__v.teleportTo([0, 15, 6], 0)")
            await A.pg.wait_for_timeout(500)
            zs = {z["id"]: z for z in await A.ev("window.__v.getZones()")}
            rapport(zs["ecdj"].get("sync") == "dj" and zs["ecfirst"].get("sync") == "first" and "sync" not in zs["ecnorm"], "nettoyage : dj, first (sync true), rien sur un ecran ordinaire", {k: v.get("sync") for k, v in zs.items()})
            await A.pg.set_viewport_size({"width": 1000, "height": 900})
            print("--- ecran DJ : rien avant le lancement")
            await A.pg.wait_for_timeout(2500)
            ea, eb = await etat(A, "ecdj"), await etat(B, "ecdj")
            rapport(ea and eb and not ea["play"] and not eb["play"], "ecdj : aucun onglet ne joue avant le lancement", (ea, eb))
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(1300)
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(700)
            rapport(await A.ev(BTN % WIN + "(/Lancer la vid/)") == 1 and await A.ev(BTN % WIN + "(/Arr.ter la vid/)") == 1, "fenetre DJ : Lancer la video / Arreter la video")
            print("--- Lancer la video")
            rapport(await A.ev(CLIC % WIN + "(/Lancer la vid/)"), "clic Lancer la video")
            await A.pg.wait_for_function("!!window.__v.syncState('ecdj', 'perm')", timeout=8000)
            await B.pg.wait_for_function("!!window.__v.syncState('ecdj', 'perm')", timeout=8000)
            ea = await attendre(A, "ecdj", lambda e: e["play"]); eb = await attendre(B, "ecdj", lambda e: e["play"])
            rapport(ea["play"] and eb["play"], "les deux onglets jouent", (ea, eb))
            await A.pg.wait_for_timeout(1500)
            ea, eb = await etat(A, "ecdj"), await etat(B, "ecdj")
            rapport(ecart(ea, eb) < 2, "meme position chez A et B (ecart < 2 s)", (ea, eb))
            rapport(ea["hold"] and eb["hold"], "ecran verrouille (ni pause ni piste au clic)", (ea, eb))
            print("--- passage d'une piste a l'autre (10 s de liste : 4 + 6)")
            vus = set()
            for _ in range(70):
                e = await etat(B, "ecdj")
                if e: vus.add(e["ti"])
                if len(vus) == 2: break
                await B.pg.wait_for_timeout(200)
            rapport(vus == {0, 1}, "B enchaine les deux pistes seul, sur l'horloge", vus)
            ea, eb = await etat(A, "ecdj"), await etat(B, "ecdj")
            rapport(ecart(ea, eb) < 2, "toujours ensemble apres le changement de piste", (ea, eb))
            print("--- Arreter la video")
            await A.pg.wait_for_timeout(1300)
            rapport(await A.ev(CLIC % WIN + "(/Arr.ter la vid/)"), "clic Arreter la video")
            await A.pg.wait_for_function("!window.__v.syncState('ecdj', 'perm')", timeout=8000)
            await B.pg.wait_for_function("!window.__v.syncState('ecdj', 'perm')", timeout=8000)
            ea = await attendre(A, "ecdj", lambda e: not e["play"], 6000); eb = await attendre(B, "ecdj", lambda e: not e["play"], 6000)
            rapport(not ea["play"] and not eb["play"], "les deux onglets s'arretent", (ea, eb))
            await A.pg.wait_for_timeout(1500); ea, eb = await etat(A, "ecdj"), await etat(B, "ecdj"); rapport(ea["t"] < 0.1 and eb["t"] < 0.1, "ecran arrete : revenu a sa premiere image (1.17.32)", (ea, eb))
            print("--- ecran first (sync true) : joue sans DJ")
            ea = await attendre(A, "ecfirst", lambda e: e["play"]); eb = await attendre(B, "ecfirst", lambda e: e["play"])
            rapport(ea["play"] and eb["play"], "ecfirst joue chez A et B sans DJ", (ea, eb))
            await A.pg.wait_for_timeout(1500)
            ea, eb = await etat(A, "ecfirst"), await etat(B, "ecfirst")
            rapport(ecart(ea, eb) < 2, "ecfirst : meme position (ecart < 2 s)", (ea, eb))
            en = await etat(A, "ecnorm")
            rapport(en and not en["hold"], "ecran ordinaire : jamais verrouille", en)
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
