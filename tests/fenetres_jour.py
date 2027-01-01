#!/usr/bin/env python3
"""Tests 1.17.34 : jour et nuit pour tous dans une region qui s'ouvre de nuit ; fenetre touchee devant les autres ; radio lente annoncee.

 1. region de nuit : bouton « Mettre le jour » : tous voient le jour, case Nuit decochee et grisee chez eux ; un visiteur arrive : jour ; « Mettre la nuit », « Libre » ; commandes de scene day on, night on, night off ;
 2. fenetres : la derniere ouverte devant ; toucher une autre (titre ou contenu) la met devant, panneau libre, chat et Reglages compris ; rien ne monte en cliquant la barre du bas ;
 3. flux choisi qui tarde : un message le dit.
 Non teste : Windows, Edge. Lancer : python tests/fenetres_jour.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
ZONES = [{"id": "p1", "label": "Projo", "light": True, "x": 0, "y": 19, "z": -5}, {"id": "poste", "label": "Poste", "x": 0, "y": 15, "z": -3, "radius": 30, "radio": [["Un", "lent1.mp3"], ["Deux", "lent2.mp3"]]}]
SCENES = [{"name": "Midi", "do": ["day on"]}, {"name": "Minuit", "do": ["night on"]}, {"name": "Rien", "do": ["night off"]}, {"name": "Faux", "do": ["day start"]}]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if "lent" in self.path: time.sleep(7); self.send_error(404); return
        super().do_GET()


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "fj"; s.mkdir(); sol_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea"); x = s / "index.html"; t = x.read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert t.count(a) == 1; x.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    ps, port = lancer_presence("--lang", "fr", "--max-per-ip", "50"); c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); c.update(night=True, presenceUrl=f"ws://127.0.0.1:{port}", room="fj", chat=True)
    for nom, k in (("chef", {"Creator": True}), ("vis", {})): (s / (nom + ".config.json")).write_text(json.dumps(dict(c, **k))); (s / (nom + ".zones.json")).write_text(json.dumps(ZONES)); (s / (nom + ".scenes.json")).write_text(json.dumps(SCENES)); (s / (nom + ".glb")).write_bytes((s / "reg.glb").read_bytes())
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom):
            o = Onglet(br); await o.ouvrir(base + nom, init=None, viewer=False); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=60000); await o.ev("window.__v.walkStart({ pos: [0, 15, 3], yaw: 0 })"); await o.pg.keyboard.press("Shift"); await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=20000); await o.pg.wait_for_timeout(1500); return o
        async def vu(o): return await o.ev("(() => { const e = document.getElementById('visNight'), h = window.__v.scene.background.getHex(); return [h === 0x0b1430 ? 'nuit' : 'jour', e.checked, e.disabled]; })()")
        async def clic(o, m): await o.ev("m => document.querySelector('[data-act=\"day:' + m + '\"]').click()", m); await o.pg.wait_for_timeout(2200)
        async def scene(o, n): await o.ev("n => [...document.querySelectorAll('.vcRow')].find(r => r.textContent.startsWith(n)).querySelector('button').click()", n); await o.pg.wait_for_timeout(3000)
        try:
            print("--- 1. jour et nuit"); A, B = await ouvre("chef"), await ouvre("vis"); await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(1500); rapport(await vu(B) == ["nuit", True, False], "region de nuit, case cochee et libre", await vu(B))
            await clic(A, "jour"); a, b = await vu(A), await vu(B); rapport(a == b == ["jour", False, True], "Mettre le jour : tous au jour, case decochee et grisee", (a, b)); D = await ouvre("vis"); rapport(await vu(D) == ["jour", False, True], "un visiteur arrive : jour", await vu(D))
            await clic(A, "nuit"); b = await vu(B); rapport(b == ["nuit", True, True], "Mettre la nuit", b); E = await ouvre("vis"); rapport(await vu(E) == ["nuit", True, True], "un visiteur arrive : nuit", await vu(E))
            await clic(A, "libre"); b = await vu(B); rapport(b == ["nuit", True, False], "Libre : le choix de chacun", b); await B.ev("document.getElementById('visNight').click()"); rapport(await vu(B) == ["jour", False, False], "B choisit le jour", await vu(B))
            await scene(A, "Minuit"); b = await vu(B); await scene(A, "Midi"); d = await vu(E); await scene(A, "Rien"); f = await vu(B), await vu(E); rapport((b, d) == (["nuit", True, True], ["jour", False, True]) and f == (["jour", False, False], ["nuit", True, False]), "scenes : night on, day on, night off", (b, d, f)); rapport(await A.ev("[...document.querySelectorAll('.vcRow')].find(r => r.textContent.startsWith('Faux') || r.textContent.includes('Faux')).querySelector('button').disabled"), "day start : refuse")
            print("--- 2. fenetres"); await A.pg.set_viewport_size({"width": 1300, "height": 800}); await A.ev("document.querySelector('[data-act=\"prj:set\"]').click()"); await A.pg.wait_for_timeout(600)
            await A.ev("""(() => { const L = [...document.querySelectorAll('.vcWin,#regWin')].filter(w => !w.hidden); L.forEach((w, i) => { w.style.left = 500 + 250 * i + 'px'; w.style.top = 150 + 60 * i + 'px'; w.style.right = 'auto'; w.id = w.id || 'f' + i; });
              const s = document.getElementById('stateInfo'); s.hidden = false; s.classList.add('winFree'); s.style.left = '420px'; s.style.width = '400px'; s.style.top = '200px'; document.body.append(s); })()"""); await A.pg.wait_for_timeout(400)
            Q = "([x, y]) => { const e = document.elementFromPoint(x, y); const w = e && e.closest('.vcWin,#regWin,#stateInfo,#qual,#aff,#optsPanel,#chat,#dock'); return w ? w.id : ''; }"; dessus = lambda x, y: A.ev(Q, [x, y]); W = await A.ev("[...document.querySelectorAll('.vcWin,#regWin')].filter(w => !w.hidden).map(w => w.id)"); rapport(len(W) == 2, "deux fenetres (DJ et reglages d'un projecteur)", W)
            rapport(await dessus(790, 260) == "stateInfo", "la derniere arrivee est devant", await dessus(790, 260)); await A.pg.mouse.click(540, 162); await A.pg.wait_for_timeout(200); u = await dessus(790, 260); await A.pg.mouse.click(1000, 222); await A.pg.wait_for_timeout(200); v = await dessus(790, 260); rapport({u, v} == set(W), "barre de titre touchee : cette fenetre passe devant", (u, v))
            await A.pg.mouse.click(440, 212); await A.pg.wait_for_timeout(200); rapport(await dessus(790, 260) == "stateInfo", "un panneau libre aussi", await dessus(790, 260))
            await A.ev("(() => { const e = document.querySelector('.vcWin:not([hidden])'); e.style.left = '1000px'; e.style.top = '20px'; document.getElementById('optsBtn').click(); })()"); await A.pg.wait_for_timeout(300); await A.pg.mouse.click(1020, 32); await A.pg.wait_for_timeout(200); u = await dessus(1200, 420)
            r = await A.ev("(() => { const b = document.getElementById('optsHead').getBoundingClientRect(); return [b.left + 6, b.top + 10]; })()"); await A.ev("([x, y]) => { const e = document.getElementById('optsHead'); e.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, clientX: x, clientY: y, pointerId: 9 })); e.dispatchEvent(new PointerEvent('pointerup', { bubbles: true, pointerId: 9 })); }", r); await A.pg.wait_for_timeout(200); v = await dessus(1200, 420); rapport(u in W and v == "optsPanel", "Reglages et fenetre DJ : celle que l'on touche", (u, v))
            z = await A.ev("document.getElementById('dock').style.zIndex"); await A.ev("document.getElementById('menuBtn').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))"); rapport(await A.ev("document.getElementById('dock').style.zIndex") == z, "barre du bas : rien ne change")
            m = await A.ev("(() => { for (let i = 0; i < 40; i++) { const L = document.querySelectorAll('.vcWin:not([hidden]),#stateInfo,#optsPanel'); L[i % L.length].dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); } return Math.max(...[...document.querySelectorAll('.vcWin,#regWin,#stateInfo,#optsPanel')].map(e => +e.style.zIndex || 0)); })()"); rapport(m == 39, "quarante touches : toujours sous les menus (39 au plus)", m)
            await A.ev("""() => { const P = (s, x, y) => { const e = document.querySelector(s); Object.assign(e.style, { position: 'fixed', left: x + 'px', top: y + 'px', right: 'auto', margin: '0' }); }; P('#optsPanel', 300, 100); P('#qual', 420, 130); P('#aff', 480, 150); }"""); await A.pg.wait_for_timeout(300); L = []
            for q in ("#optsPanel", "#qual", "#aff", "#optsPanel", "#aff", "#qual"):
                L.append(await A.ev("""s => { const e = document.querySelector(s), b = e.firstElementChild; b.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true })); b.dispatchEvent(new PointerEvent('pointerup', { bubbles: true })); const r = b.getBoundingClientRect(), d = document.elementFromPoint(r.left + 12, r.top + 8); return !!d && e.contains(d); }""", q))
            rapport(all(L), "Reglages, Qualite, Affichage : chacun passe devant les deux autres (1.17.35)", L)
            print("--- 3. radio lente"); await B.ev("(() => { const e = [...document.querySelectorAll('select')].find(e => e.options.length === 2 && /Deux$/.test(e.options[1].text)); e.value = 1; e.dispatchEvent(new Event('change')); })()"); await B.pg.wait_for_timeout(3600); m = await B.ev("document.getElementById('toast').textContent"); rapport("se connecte" in m, "flux qui tarde : un message", m); rapport(not (A.errs or [q for q in B.errs if "404" not in q]), "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close(); sv.shutdown(); ps.terminate()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
