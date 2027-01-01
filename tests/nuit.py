#!/usr/bin/env python3
"""Tests 1.15.87 : nuit (case Nuit de Reglages, defaut du createur --night / night du config.json, nuit imposee a tous par le createur ou le DJ), vrai presence_server.py, vraie page, Chromium.

Verifie :
1.  page sans choix : jour (ciel 87ceeb, lumiere ambiante 1,2) ; case Nuit cochee : ciel 0b1430, ambiante 1,2 x 0,15, image plus sombre ; choix garde apres rechargement, puis decoche ;
2.  --night (page de la coquille) : nuit des l'arrivee, case cochee ; le visiteur peut la decocher ; page autonome --night : nuit aussi ;
3.  page sans serveur de presence, puis page avec presence mais sans zone DJ ni projecteur : pas de bouton Voix (la ligne n'existe que la ou la fenetre DJ existe deja) ;
4.  fenetre DJ du createur : ligne " Nuit pour tous : non " ; Imposer la nuit : B (jour choisi) passe en nuit, case cochee et grisee, message ;
    un visiteur arrive ensuite est en nuit ; Rendre le jour : B revient a son choix (jour), case de nouveau libre ;
5.  scenes du DJ : " night on " puis " nuit off " ;
6.  tools/regie.py : " night on " puis " night off " (--dry-run d'abord), vu chez B.
Non teste : Windows, Edge, vraie carte graphique, rendu a l'oeil. Lancer : python tests/nuit.py (apres python build.py)
"""
import asyncio, hashlib, json, os, subprocess, sys, functools, http.server, threading, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SALON, CLE, SEL = "nocturne", "ABCD-EFGH-JKMN", "sel-nocturne"
SCENES = [{"name": "Soir", "do": ["night on"]}, {"name": "Matin", "do": ["nuit off"]}]
NIGHT_SKY, DAY_SKY = "0b1430", "87ceeb"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_nuit.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


def page(site, nom, pport, *extra, presence=True, modular=True, zones="z.json"):
    out = site / (nom + ".html")
    pres = ["--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON] if presence else []
    html(site / "sol.glb", "-o", out, *(["--modular"] if modular else []), "--zones", tmp / zones, "--no-sea", *pres, *extra)
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    if presence and modular:
        (site / (nom + ".scenes.json")).write_text(json.dumps(SCENES), encoding="utf-8")


def lum(png):
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("L")
    px = im.tobytes()
    return sum(px) / len(px)


ETAT = "(() => { const v = window.__v, a = v.scene.children.find(o => o.isAmbientLight), cb = document.getElementById('visNight'); return { sky: v.scene.background.getHexString(), amb: Math.round(a.intensity * 1000) / 1000, cb: cb ? cb.checked : null, dis: cb ? cb.disabled : null }; })()"
NUIT = "(() => { const e = %s; return e.sky === '%s' && e.amb === 0.18; })()" % (ETAT, NIGHT_SKY)
JOUR = "(() => { const e = %s; return e.sky === '%s' && e.amb === 1.2; })()" % (ETAT, DAY_SKY)
WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % WIN
CLIC = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button:last-child').click(); return true; })"
JOUER = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button').click(); return true; })"
PAUSE = 400   # le serveur ignore un second message light du meme visiteur a moins de 0,2 s


async def ouvrir(br, url):
    o = await Onglet(br).ouvrir(url, init=None, viewer=False, viewport={"width": 900, "height": 600})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && !!document.getElementById('visNight')", timeout=60000)
    return o


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    spawn = {"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 6, "yaw": 0.0}
    (tmp / "z.json").write_text(json.dumps([spawn, {"id": "p1", "type": "light", "x": 0, "y": 20, "z": 0}]), encoding="utf-8")   # un projecteur : la fenetre DJ existe
    (tmp / "z0.json").write_text(json.dumps([spawn]), encoding="utf-8")
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    page(site, "reg", pport)
    page(site, "nuitdef", pport, "--night")
    page(site, "seule", pport, "--night", modular=False)
    page(site, "sanspres", pport, presence=False, zones="z0.json")
    page(site, "simple", pport, zones="z0.json")
    rapport(json.loads((site / "nuitdef.config.json").read_text(encoding="utf-8")).get("night") is True, "--night : night true dans NOM.config.json")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    U = lambda n: f"http://127.0.0.1:{web}/{n}.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 1. choix du visiteur")
            A = await ouvrir(br, U("reg"))
            rapport(await A.ev(JOUR), "sans choix : jour (ciel 87ceeb, ambiante 1,2), case decochee", await A.ev(ETAT))
            await A.pg.wait_for_timeout(800)
            clair = lum(await A.pg.screenshot())
            await A.ev("(() => { const c = document.getElementById('visNight'); c.checked = true; c.dispatchEvent(new Event('change')); })()")
            await A.pg.wait_for_function(NUIT, timeout=5000)
            await A.pg.wait_for_timeout(800)
            sombre = lum(await A.pg.screenshot())
            rapport(sombre < clair - 30, "case Nuit cochee : ciel 0b1430, ambiante 0,18, image plus sombre (%.1f contre %.1f)" % (sombre, clair), (sombre, clair))
            await A.pg.reload()
            await A.pg.wait_for_function("document.getElementById('msg') === null && window.__v && !!document.getElementById('visNight')", timeout=60000)
            rapport(await A.ev(NUIT) and (await A.ev(ETAT))["cb"] is True, "rechargee : nuit gardee, case cochee", await A.ev(ETAT))
            await A.ev("(() => { const c = document.getElementById('visNight'); c.checked = false; c.dispatchEvent(new Event('change')); })()")
            await A.pg.wait_for_function(JOUR, timeout=5000)
            rapport(True, "decochee : jour")
            print("--- 2. defaut du createur")
            N = await ouvrir(br, U("nuitdef"))
            rapport(await N.ev(NUIT) and (await N.ev(ETAT))["cb"] is True, "--night (coquille) : nuit des l'arrivee, case cochee", await N.ev(ETAT))
            await N.ev("(() => { const c = document.getElementById('visNight'); c.checked = false; c.dispatchEvent(new Event('change')); })()")
            await N.pg.wait_for_function(JOUR, timeout=5000)
            rapport(True, "le visiteur peut decocher : jour")
            await N.ctx.close()
            S = await ouvrir(br, U("seule"))
            rapport(await S.ev(NUIT), "--night (page autonome) : nuit des l'arrivee", await S.ev(ETAT))
            await S.ctx.close()
            print("--- 3. sans presence")
            Z = await ouvrir(br, U("sanspres"))
            await Z.pg.wait_for_timeout(1500)
            rapport(await Z.ev("(() => { const b = document.getElementById('voiceBtn'); return !b || b.hidden; })()"), "sans serveur de presence ni zone : pas de bouton Voix")
            rapport(not Z.errs, "aucune erreur de page", Z.errs)
            await Z.ctx.close()
            D = await ouvrir(br, U("simple"))
            await D.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await D.pg.wait_for_timeout(1500)
            rapport(await D.ev("(() => { const b = document.getElementById('voiceBtn'); return !b || b.hidden; })()"), "presence sans zone DJ ni projecteur : pas de bouton Voix en plus (la regie suffit)")
            print("--- 4. nuit imposee par le createur")
            B = await ouvrir(br, U("reg"))
            for o in (A, B):
                await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(1300)
            await A.ev("document.getElementById('djBtn').click()")
            await A.pg.wait_for_function("(%s).includes('Jour et nuit')" % TXT, timeout=8000)
            txt = await A.ev(TXT)
            rapport("Jour et nuit : au choix de chacun" in txt, "ligne Jour et nuit : au choix de chacun", txt)
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev(CLIC % WIN + "(/Jour et nuit/)"), "clic Mettre la nuit")
            await B.pg.wait_for_function(NUIT + " && document.getElementById('visNight').checked && document.getElementById('visNight').disabled", timeout=8000)
            rapport(True, "B (jour choisi) passe en nuit, case cochee et grisee")
            await B.pg.wait_for_function("[...document.querySelectorAll('#toasts > *, .toast')].some(t => /Nuit impos/.test(t.textContent)) || /Nuit impos/.test(document.body.innerText)", timeout=5000)
            rapport(True, "B voit le message Nuit imposee")
            await A.pg.wait_for_function("(%s).includes('Jour et nuit : nuit pour tous')" % TXT, timeout=5000)
            C = await ouvrir(br, U("reg"))
            await C.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await C.pg.wait_for_function(NUIT, timeout=8000)
            rapport(True, "un visiteur arrive ensuite : nuit")
            await C.ctx.close()
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev("document.querySelector('[data-act=\"day:libre\"]').click() || true"), "clic Libre")
            await B.pg.wait_for_function(JOUR + " && !document.getElementById('visNight').checked && !document.getElementById('visNight').disabled", timeout=8000)
            rapport(True, "B revient a son choix (jour), case libre")
            print("--- 5. scenes")
            await A.pg.wait_for_function("(%s).includes('Soir')" % TXT, timeout=8000)
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev(JOUER % WIN + "(/^Soir/)"), "clic scene Soir (night on)")
            await B.pg.wait_for_function(NUIT, timeout=8000)
            await A.pg.wait_for_function("!(%s).includes('ligne')" % TXT, timeout=8000)
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev(JOUER % WIN + "(/^Matin/)"), "clic scene Matin (nuit off)")
            await B.pg.wait_for_function(JOUR, timeout=8000)
            rapport(True, "scenes vues chez B")
            print("--- 6. regie")
            Sv = ["--server", f"ws://127.0.0.1:{pport}", "--room", SALON]
            env = dict(os.environ, PYTHONIOENCODING="utf-8", WEB3D_KEY=CLE)
            outil = str(ROOT / "tools" / "regie.py")
            r = subprocess.run([sys.executable, outil, *Sv, "--dry-run", "--cmd", "night on"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
            rapport(r.returncode == 0, "regie --dry-run : night on accepte", r.stdout + r.stderr)
            r = subprocess.run([sys.executable, outil, *Sv, "--cmd", "night on"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
            await B.pg.wait_for_function(NUIT, timeout=8000)
            await D.pg.wait_for_function(NUIT, timeout=8000)
            rapport(r.returncode == 0, "regie : night on, vu chez B et dans la page sans zone DJ", r.stdout + r.stderr)
            r = subprocess.run([sys.executable, outil, *Sv, "--cmd", "night off"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
            await B.pg.wait_for_function(JOUR, timeout=8000)
            rapport(r.returncode == 0, "regie : night off, vu chez B", r.stdout + r.stderr)
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
