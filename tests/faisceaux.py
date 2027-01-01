#!/usr/bin/env python3
"""Tests 1.17.30 : faisceaux visibles des projecteurs. Vraie page, Chromium, mesures sur l'image.

Verifie (region de nuit, un projecteur vertical devant le visiteur) :
1.  le faisceau se voit dans l'air, plus clair au milieu qu'au bord, de la couleur du projecteur ; rien a cote ;
2.  il suit la force ; projecteur eteint : plus de faisceau ; il suit un reglage du direct et le balayage ; en plein jour, presque rien ;
3.  curseur de Reglages : 0 : aucun ; retenu apres F5 ; rendu leger : aucun ; cle beams de la region ;
4.  camera dans le faisceau : pas d'image blanche ; il ne recoit pas les clics ; aucune lumiere en plus, aucune erreur ;
5.  cout d'une image, avec et sans (affiche, sans limite).
Non teste : Windows, Edge, vraie carte graphique. Lancer : python tests/faisceaux.py (apres python build.py)
"""
import asyncio, functools, http.server, io, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from PIL import Image, ImageStat

ZONES = [{"id": "haut", "label": "", "light": True, "x": 0, "y": 23, "z": -6, "aim": [0, 15, -6], "color": "#ff2020", "intensity": 8, "angle": 12, "range": 30},
         {"id": "loin", "label": "", "light": True, "x": 9, "y": 23, "z": -6, "sweep": [[9, 15, -6], [15, 15, -6]], "speed": 6, "color": "#20ff40", "intensity": 8, "angle": 8, "range": 30}]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "site"; s.mkdir(); sol_glb(s / "sol.glb"); (tmp / "z.json").write_text(json.dumps(ZONES), encoding="utf-8")
    def page(nom, **cles):
        html(s / "sol.glb", "-o", s / nom, "--zones", tmp / "z.json", "--no-sea"); t = (s / nom).read_text(encoding="utf-8"); a, b = "const viewer = createViewer(", '"version":'; assert a in t and b in t
        t = t.replace('"night":false', '"night":true').replace('"night": false', '"night": true'); (s / nom).write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1).replace(b, "".join('"%s":%s,' % (k, json.dumps(v)) for k, v in dict({"Creator": True}, **cles).items()) + b, 1), encoding="utf-8")
    page("p.html"); page("zero.html", beams=0)
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); web = f"http://127.0.0.1:{sv.server_address[1]}/"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def pret(o, cam=(0, 19, 6), vise=(0, 19, -6)):
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model", timeout=60000); await o.pg.add_style_tag(content="body > *:not(#view) { visibility: hidden !important; }")
            await o.ev("window.__v.setCfg({ night: true }), window.__v.setLightBodies(false)"); await regarde(o, cam, vise)
        async def regarde(o, cam, vise):
            await o.ev("([c, t]) => { const v = window.__v; v.controls.maxPolarAngle = Math.PI; v.controls.target.set(...t); v.camera.position.set(...c); v.camera.lookAt(...t); v.controls.update(); v.setCfg({}); }", [cam, vise]); await o.pg.wait_for_timeout(900)
        async def ouvre(nom): o = Onglet(br); await o.ouvrir(web + nom, init=None, viewer=False); await pret(o); return o
        async def vois(o, *pts):
            """couleur de l'image aux endroits donnes de la region"""
            await o.pg.wait_for_timeout(600); P = await o.ev("L => L.map(q => { const v = window.__v, c = v.camera; c.updateMatrixWorld(true); const p = c.position.clone().set(...q).project(c), r = document.querySelector('canvas').getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; })", [list(q) for q in pts])
            im = Image.open(io.BytesIO(await o.pg.screenshot())).convert("RGB"); return [im.getpixel((min(im.width - 1, max(0, round(x))), min(im.height - 1, max(0, round(y))))) for x, y in P]
        A, B, D = (0, 19.5, -6), (0.55, 19.5, -6), (4, 19.5, -6)      # milieu, bord, a cote
        try:
            print("--- 1. dans l'air"); o = await ouvre("p.html"); m, b, d = await vois(o, A, B, D); base = d[0]
            rapport(m[0] - base > 40 and m[0] - base > 2.5 * (m[1] - d[1]), "le faisceau se voit, de la couleur du projecteur", (m, d)); rapport(m[0] > b[0] > d[0], "vif au milieu, doux au bord, rien a cote", (m, b, d))
            if os.environ.get("CAPTURE"): await o.pg.screenshot(path=os.environ["CAPTURE"] + "_air.png")
            print("--- 2. force, direct, jour"); await o.ev("window.__v.lightSetCmd(['haut'], { i: 1 }, '')"); f1 = (await vois(o, A))[0][0] - base; await o.ev("window.__v.lightSetCmd(['haut'], { i: 20 }, '')"); f20 = (await vois(o, A))[0][0] - base
            rapport(5 < f1 < m[0] - base < f20, "force 100 %, 800 %, 2000 % : de plus en plus vif", (f1, m[0] - base, f20)); await o.ev("window.__v.lightSetCmd(['haut'], { c: '#3060ff' }, '')"); c = (await vois(o, A))[0]; rapport(c[2] - d[2] > c[0] - d[0] + 30, "couleur changee en direct : le faisceau aussi", c)
            await o.ev("window.__v.lightCmd(['haut'], 'off', '')"); c = (await vois(o, A))[0]; rapport(abs(c[0] - base) < 4, "projecteur eteint : plus de faisceau", c); await o.ev("window.__v.lightCmd(['haut'], 'on', ''), window.__v.lightSetCmd(['haut'], null, '')")
            G = "(() => { let r = null; window.__v.scene.traverse(x => { if (x.name === 'faisceau' && x.visible && Math.abs(x.material.uniforms.uP.value.x - 9) < 0.01) r = x.quaternion.toArray(); }); return r; })()"; q1 = await o.ev(G); await o.pg.wait_for_timeout(500); q2 = await o.ev(G); rapport(q1 and q2 and q1 != q2, "il suit le balayage", (q1, q2))
            await o.ev("window.__v.setCfg({ night: false })"); m2, d2 = await vois(o, A, D); rapport(abs(m2[0] - d2[0]) < (m[0] - base) * 0.35, "en plein jour : presque rien", (m2, d2)); await o.ev("window.__v.setCfg({ night: true })")
            print("--- 3. reglages"); CUR = "(n => { const e = document.getElementById('visBeams'); e.value = n; e.dispatchEvent(new Event('input')); })"; COCHE = "(v => { const e = document.getElementById('lightOn'); if (e.checked !== v) e.click(); })"; NB = "window.__v.beamInfo().length"
            await o.ev(CUR, 0); await o.pg.wait_for_timeout(400); rapport(await o.ev(NB) == 0, "curseur a 0 : aucun"); await o.ev(CUR, 50); await o.pg.wait_for_timeout(400); k = (await o.ev("window.__v.beamInfo()"))[0]["k"]; await o.pg.reload(); await pret(o); k2 = [x for x in await o.ev("window.__v.beamInfo()")]; rapport(len(k2) == 2 and abs(k2[0]["k"] - k) < 0.01, "curseur a 50 : retenu apres F5", (k, k2))
            await o.ev(CUR, 100); await o.ev(COCHE, True); await o.ev("document.getElementById('qualSpots').click()"); await o.pg.wait_for_timeout(600); rapport(await o.ev(NB) == 0, "rendu leger, lumieres rallumees : pas de faisceau"); await o.ev(COCHE, False); await o.pg.wait_for_timeout(700); rapport(await o.ev(NB) == 2, "rendu leger quitte : ils reviennent")
            z = await ouvre("zero.html"); rapport(await z.ev(NB) == 0 and await z.ev("document.getElementById('visBeams').value") == "0", "cle beams a 0 : la region n'en a pas"); await z.pg.context.close()
            print("--- 4. dedans, clics"); await regarde(o, (0, 18, -5.9), (0, 18, -20)); im = Image.open(io.BytesIO(await o.pg.screenshot())).convert("L"); mx = ImageStat.Stat(im).mean[0]; rapport(mx < 130, "camera dans le faisceau : l'image reste lisible", mx)
            n = await o.ev("(() => { let l = 0; window.__v.scene.traverse(x => { if (x.isSpotLight) l++; }); return l; })()"); r = await o.ev("(() => { let m = null; window.__v.scene.traverse(x => { if (x.name === 'faisceau') m = x; }); const L = []; m.raycast({}, L); return L.length; })()"); rapport(n == 2 and r == 0, "deux projecteurs, deux lumieres ; un faisceau ne recoit pas les clics", (n, r)); rapport(not o.errs, "aucune erreur de page", o.errs)
            print("--- 4 bis. halo (1.17.32)"); H = lambda y: (0, 23 - 0.05, -6 + y); await regarde(o, (0, 16.5, -5.5), (0, 23, -6.0)); v = await vois(o, H(0), H(0.9)); await o.pg.screenshot(path=os.environ["CAPTURE"] + "_halo.png") if os.environ.get("CAPTURE") else None; await o.ev("window.__v.lightCmd(['haut'], 'off', '')"); w = await vois(o, H(0), H(0.9)); await o.ev("window.__v.lightCmd(['haut'], 'on', '')")
            rapport(v[0][0] > 220 and v[1][0] > w[1][0] + 40 and v[1][0] > v[1][2] + 30, "projecteur qui vise la camera : halo de sa couleur, autour de la source", (v, w)); S = []
            for x in (0.1, 0.9, 2.6): await regarde(o, (x, 16.5, -5.5), (0, 23, -6.0)); a = (await vois(o, H(-0.7)))[0][0]; await o.ev("window.__v.scene.traverse(x => { if (x.name === 'halo') x.layers.set(7); })"); S.append(a - (await vois(o, H(-0.7)))[0][0]); await o.ev("window.__v.scene.traverse(x => { if (x.name === 'halo') x.layers.set(0); })")
            rapport(S[0] > S[1] + 15 and S[1] > 5 and abs(S[2]) < 3, "il faiblit peu a peu quand on sort du faisceau", S)
            print("--- 5. cout"); await regarde(o, (0, 19, 6), (0, 19, -6)); M = "(() => { const v = window.__v, R = v.renderer, g = R.getContext(), b = new Uint8Array(4), T = []; for (let i = 0; i < 14; i++) { const t = performance.now(); R.render(v.scene, v.camera); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, b); T.push(performance.now() - t); } return T.sort((a, b) => a - b)[5]; })()"; a = await o.ev(M); await o.ev("window.__v.setCfg({ beams: 0 })"); await o.pg.wait_for_timeout(300); print("        une image, sans carte graphique : %.1f ms avec deux faisceaux, %.1f sans" % (a, await o.ev(M)))
        finally:
            await br.close(); sv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
