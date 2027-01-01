#!/usr/bin/env python3
"""Tests 1.17.27 : nombre de projecteurs allumes ensemble (cle maxSpots, curseur de Reglages, rendu leger, fenetre DJ). Vraie page, Chromium.

Verifie (region de 12 projecteurs) :
1.  sans cle : 8, les plus proches ; maxSpots 12 : 12 ; 2 : 2 ; 99 : 12 (tous) ; 0 ou un texte : 8 ; region de 3 projecteurs : 3, sans curseur en trop ;
2.  curseur " Projecteurs ensemble " : applique au relachement, retenu apres F5 ; un choix egal a celui de la region n'est pas retenu ;
3.  rendu leger : 4, lumieres eteintes ; case Lumieres recochee : 4 allumes ; rendu leger decoche : le nombre de la region ; un rendu leger choisi avant la 1.17.27 : 4 ;
4.  fenetre DJ : elle dit que 12 sont allumes et 8 montres, et ne dit rien quand tous sont montres.
Non teste : Windows, Edge, vraie carte graphique. Lancer : python tests/projecteurs_nombre.py (apres python build.py)
"""
import asyncio, functools, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

N = "(() => { const L = []; window.__v.scene.traverse(o => { if (o.isSpotLight) L.push(o); }); return [L.length, L.filter(l => l.intensity > 0).map(l => l.position.x).sort((a, b) => a - b)]; })()"
CUR = "(n => { const e = document.getElementById('visSpotMax'); e.value = n; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); })"
COCHE = "(([i, v]) => { const e = document.getElementById(i); if (e.checked !== v) e.click(); })"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "site"; s.mkdir(); sol_glb(s / "sol.glb")
    def zones(n): return [{"id": "p%d" % i, "label": "P%d" % i, "light": True, "x": 2 * i, "y": 19, "z": 0} for i in range(n)]
    (tmp / "z.json").write_text(json.dumps(zones(12)), encoding="utf-8"); (tmp / "z3.json").write_text(json.dumps(zones(3)), encoding="utf-8")
    def page(nom, z="z.json", cle=None):
        html(s / "sol.glb", "-o", s / nom, "--zones", tmp / z, "--no-sea"); t = (s / nom).read_text(encoding="utf-8"); a, b = "const viewer = createViewer(", '"version":'; assert a in t and b in t
        t = t.replace(a, "const viewer = window.__v = createViewer(", 1).replace(b, '"Creator":true,' + ('"maxSpots":%s,' % json.dumps(cle) if cle is not None else "") + b, 1); (s / nom).write_text(t, encoding="utf-8")
    page("rien.html"); page("trois.html", "z3.json"); [page("k%d.html" % i, cle=k) for i, k in enumerate((12, 2, 99, 0, "x"))]
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); web = f"http://127.0.0.1:{sv.server_address[1]}/"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def pret(o):
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=60000); await o.ev("window.__v.walkStart({ pos: [0, 15, 4], yaw: 0 })"); await o.pg.wait_for_timeout(900)
        async def ouvre(nom): o = Onglet(br); await o.ouvrir(web + nom, init=None, viewer=False); await pret(o); return o
        async def nombre(o, n, quoi, allumes=None):
            a = n if allumes is None else allumes
            try: await o.pg.wait_for_function("([n, a]) => { const r = %s; return r[0] === n && r[1].length === a; }" % N, arg=[n, a], timeout=6000); rapport(True, quoi)
            except Exception: rapport(False, quoi, await o.ev(N))
        try:
            print("--- 1. cle"); o = await ouvre("rien.html"); await nombre(o, 8, "sans cle : huit"); x = (await o.ev(N))[1]; rapport(x == [0, 2, 4, 6, 8, 10, 12, 14], "les plus proches", x)
            for i, n in enumerate((12, 2, 12, 8, 8)): q = await ouvre("k%d.html" % i); await nombre(q, n, "maxSpots %r : %d" % ((12, 2, 99, 0, "x")[i], n)); await q.pg.context.close()
            q = await ouvre("trois.html"); await nombre(q, 3, "trois projecteurs dans la region : trois"); await q.pg.context.close()
            print("--- 2. curseur"); await o.ev("document.getElementById('optsBtn').click()"); await o.pg.wait_for_function("(e => !!e && e.offsetParent !== null)(document.getElementById('visSpotMax'))", timeout=5000); rapport(await o.ev("document.getElementById('visSpotMax').value") == "8", "le curseur montre huit")
            if os.environ.get("CAPTURE"): await o.ev("document.getElementById('visSpotMax').scrollIntoView({ block: 'center' })"); await o.pg.wait_for_timeout(300); await o.pg.screenshot(path=os.environ["CAPTURE"] + "_reglages.png")
            await o.ev(CUR, 11); await nombre(o, 11, "curseur a onze"); await o.pg.reload(); await pret(o); await nombre(o, 11, "retenu apres F5"); await o.ev(CUR, 8); await nombre(o, 8, "retour a huit"); rapport("spotN" not in json.loads(await o.ev("localStorage.getItem('glb2html_light')")), "huit, comme la region : non retenu, la region garde la main")
            print("--- 3. rendu leger"); await o.ev(CUR, 12); await nombre(o, 12, "curseur a douze"); await o.ev(COCHE, ["lightOn", True]); await nombre(o, 4, "rendu leger : quatre, eteints", 0); rapport(await o.ev("document.getElementById('visSpotMax').value") == "4", "le curseur suit")
            await o.ev(COCHE, ["qualSpots", True]); await nombre(o, 4, "Lumieres recochees : quatre allumes"); await o.pg.reload(); await pret(o); await nombre(o, 4, "apres F5 : toujours quatre"); await o.ev(COCHE, ["lightOn", False]); await nombre(o, 8, "rendu leger decoche : huit")
            await o.ev("localStorage.setItem('glb2html_light', JSON.stringify({ asked: true, on: true, spots: true }))"); await o.pg.reload(); await pret(o); await nombre(o, 4, "rendu leger choisi avant ce lot : quatre"); await o.ev(COCHE, ["lightOn", False]); await nombre(o, 8, "et huit en le quittant")
            print("--- 4. fenetre DJ"); await o.ev("document.getElementById('djBtn').click()"); await o.pg.wait_for_timeout(700); W = "[...document.querySelectorAll('.vcWin')].filter(x => !x.hidden).map(x => x.innerText).join(' ')"
            rapport("12 projecteurs allumés : votre page montre les 8" in await o.ev(W), "douze allumes, huit montres : dit", await o.ev(W))
            if os.environ.get("CAPTURE"): await o.pg.screenshot(path=os.environ["CAPTURE"] + "_dj.png")
            await o.ev("window.__v.lightCmd(['p8', 'p9', 'p10', 'p11'], 'off', '')"); await o.pg.wait_for_function("!(%s).includes('votre page montre')" % W, timeout=6000); rapport(True, "quatre eteints : plus de message")
            await o.ev("window.__v.lightCmd(['p0', 'p1'], 'off', '')"); await nombre(o, 8, "deux proches eteints : six allumes", 6); rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close(); sv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
