#!/usr/bin/env python3
"""Tests 1.15.243 : particules des OAR dans la page (NOM.particles.json ecrit par oar2glb.py, option « Particules » des Animations OpenSim).

Verifie (page reelle, Chromium, horloge de la page figee : on avance a la main avec viewer.psStep et un hasard fixe) :
1.  motifs : drop (position de la source, vitesse nulle), explode (distance = rayon, vitesse = speed), angle (angles 0 : droit vers le haut) ; acceleration ;
2.  couleur interpolee a mi-vie ; source qui meurt a srcMaxAge ;
3.  plafonds : 2000 particules en tout, 400 par source ; source hors champ ou a plus de 140 m : aucune particule ;
4.  case Particules : presente seulement si le fichier existe ; decochee : tout disparait et plus rien n'est emis, recochee : reprend ; preset leger : decochee ;
5.  fichier invalide / region sans fichier : aucune erreur, pas de case ; texture : un lot par texture et par fusion (additive si emissive) ; nom de texture dangereux : sprite par defaut.
Non teste : rendu a l'oeil, vraie carte graphique, region en tuiles, vent, rubans, faisceaux. Lancer : python tests/particules_page.py (apres python build.py)
"""
import asyncio, json, os, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *


def src(**kw):
    d = {"name": "S", "uuid": "00000000-0000-0000-0000-000000000001", "position": [0, 4, 0], "rotation": [0, 0, 0, 1], "pattern": "drop", "burstRate": 0.1, "burstCount": 4,
         "burstRadius": 0, "speed": [0, 0], "angle": [0, 0], "newAngle": True, "objectRelative": False, "srcMaxAge": 0, "startAge": 0, "omega": [0, 0, 0], "accel": [0, 0, 0],
         "maxAge": 4, "startColor": [1, 0, 0, 1], "endColor": [0, 0, 1, 1], "startScale": [0.5, 0.5], "endScale": [0.5, 0.5], "flags": [], "texture": None}
    d.update(kw)
    return d


def fic(*s):
    return {"version": 1, "generator": "test", "frame": "gltf", "sources": list(s)}


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def page(site, nom, contenu=None, *extra):
    out = site / (nom + ".html")
    html(site / "sol.glb", "-o", out, "--modular", "--no-sea", *extra)
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    if contenu is not None:
        (site / (nom + ".particles.json")).write_text(contenu if isinstance(contenu, str) else json.dumps(contenu), encoding="utf-8")


CHARGE = """([j, cam]) => { const v = window.__v; performance.now = () => 0; v.psRnd(() => 0.5); v.oarParticles(j, '');
  v.controls.enabled = false; v.camera.position.set(cam[0], cam[1], cam[2]); v.camera.up.set(0, 1, 0); v.camera.lookAt(0, 19, 0); v.camera.updateMatrixWorld(); return v.psInfo(); }"""
PAS = "([n, dt]) => { const v = window.__v; for (let i = 0; i < n; i++) v.psStep(dt, 0); return v.psInfo(); }"


async def ouvrir(br, url):
    o = await Onglet(br).ouvrir(url, init=None, viewer=False, viewport={"width": 900, "height": 600})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=40000)
    await asyncio.sleep(1.0)
    return o


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    page(site, "p", fic(src()))
    page(site, "vide", None)
    page(site, "mauvais", "{ pas du json")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    U = lambda n: f"http://127.0.0.1:{srv.server_address[1]}/{n}.html"
    CAM = [0, 21, 12]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            A = await ouvrir(br, U("p"))
            print("--- 1. motifs")
            sc = await A.ev("window.__v.psInfo().sources")
            rapport(sc == 1, "une source lue", sc)
            await A.ev(CHARGE, [fic(src()), CAM]); i = await A.ev(PAS, [1, 0.05])
            P = await A.ev("window.__v.psParts()"); W = await A.ev("window.__v.psInfo().src[0].w")
            rapport(i["count"] == 4 and len(P) == 4 and all(max(abs(a - b) for a, b in zip(q["p"], W)) < 1e-3 and max(abs(x) for x in q["v"]) < 1e-6 for q in P),
                    "drop : 4 particules a la position de la source, vitesse nulle", (i, P[:1], W))
            rapport(any(g["visible"] for g in i["groups"]), "lot instancie visible", i)
            await A.ev(CHARGE, [fic(src(pattern="explode", burstRadius=1, speed=[2, 2])), CAM]); await A.ev("() => { let s = 7; window.__v.psRnd(() => (s = (s * 16807) % 2147483647) / 2147483647); }"); await A.ev(PAS, [1, 0.05])
            P = await A.ev("window.__v.psParts()"); W = await A.ev("window.__v.psInfo().src[0].w"); sc = await A.ev("window.__v.psInfo().src[0].w.length")
            import math
            d = [math.dist(q["p"], W) for q in P]; v = [math.hypot(*q["v"]) for q in P]
            d0 = [x - y * q["age"] for x, y, q in zip(d, v, P)]
            rapport(P and all(abs(x - 1) < 1e-3 for x in d0) and all(abs(x - 2) < 1e-3 for x in v), "explode : depart a 1 de rayon, vitesse 2 (apres deplacement du pas)", (d[:2], v[:2], d0[:2]))
            await A.ev(CHARGE, [fic(src(pattern="angle", speed=[3, 3])), CAM]); await A.ev(PAS, [1, 0.05])
            P = await A.ev("window.__v.psParts()")
            rapport(P and all(abs(q["v"][0]) < 1e-3 and abs(q["v"][2]) < 1e-3 and q["v"][1] > 0 for q in P), "angle 0 : droit vers le haut", P[:1])
            await A.ev(CHARGE, [fic(src(pattern="angle", speed=[3, 3], accel=[0, 1, 0])), CAM]); await A.ev(PAS, [1, 0.05]); v1 = (await A.ev("window.__v.psParts()"))[0]["v"][1]
            await A.ev(PAS, [4, 0.05]); v2 = (await A.ev("window.__v.psParts()"))[0]["v"][1]
            rapport(v2 > v1 + 0.1, "acceleration appliquee a la vitesse", (v1, v2))
            print("--- 2. interpolation, duree de vie de la source")
            await A.ev(CHARGE, [fic(src(flags=["interpColor"], maxAge=2, burstRate=100)), CAM]); await A.ev(PAS, [1, 0.05]); await A.ev(PAS, [20, 0.05])
            c = (await A.ev("window.__v.psParts()"))[0]
            rapport(c and abs(c["c"][0] - 0.5) < 0.06 and abs(c["c"][2] - 0.5) < 0.06, "couleur a mi-vie : rouge et bleu a 0.5", c)
            await A.ev(CHARGE, [fic(src(srcMaxAge=1, burstRate=0.2, maxAge=30)), CAM]); await A.ev(PAS, [30, 0.05]); i = await A.ev("window.__v.psInfo()")
            n1 = i["src"][0]["n"]; await A.ev(PAS, [40, 0.05]); i = await A.ev("window.__v.psInfo()")
            rapport(i["src"][0]["dead"] and i["src"][0]["n"] == n1 and n1 > 0, "srcMaxAge : la source s'arrete, plus d'emission", (n1, i["src"]))
            print("--- 3. plafonds, hors champ")
            await A.ev(CHARGE, [fic(*[src(position=[(k % 10) - 5, 4, (k // 10) - 5], burstRate=0.01, burstCount=64, maxAge=60) for k in range(60)]), CAM]); await A.ev(PAS, [400, 0.1])
            i = await A.ev("window.__v.psInfo()")
            rapport(0 < i["count"] <= 2000 and all(s["n"] <= 400 for s in i["src"]), "au plus 2000 particules, 400 par source", (i["count"], max(s["n"] for s in i["src"])))
            await A.ev(CHARGE, [fic(src()), [0, 21, 300]]); i = await A.ev(PAS, [20, 0.1])
            rapport(i["count"] == 0, "source a plus de 140 m : aucune particule", i["count"])
            await A.ev(CHARGE, [fic(src()), CAM]); i = await A.ev("() => { const v = window.__v; v.camera.lookAt(0, 19, 100); v.camera.updateMatrixWorld(); for (let k = 0; k < 20; k++) v.psStep(0.1, 0); return v.psInfo(); }")
            rapport(i["count"] > 0, "1.15.244 : source hors du champ mais a moins de 30 m : continue d'emettre (pas eteinte quand on se retourne)", i["count"])
            await A.ev(CHARGE, [fic(src()), [0, 21, 60]]); i = await A.ev("() => { const v = window.__v; v.camera.lookAt(0, 19, 160); v.camera.updateMatrixWorld(); for (let k = 0; k < 20; k++) v.psStep(0.1, 0); return v.psInfo(); }")
            rapport(i["count"] == 0, "source hors du champ a plus de 30 m : aucune particule", i["count"])
            await A.ev(CHARGE, [fic(src(burstCount=244, burstRate=7.1, maxAge=3.5)), CAM]); i = await A.ev(PAS, [1, 0.05])
            rapport(i["count"] == 244, "salve de 244 particules (Water Spray) : plus bridee a 64", i["count"])
            print("--- 4. case Particules")
            await A.ev(CHARGE, [fic(src(burstRate=0.05, maxAge=30)), CAM]); await A.ev(PAS, [10, 0.1])
            rapport(await A.ev("!!document.getElementById('optOarPart')"), "case Particules presente")
            n = (await A.ev("window.__v.psInfo()"))["count"]
            await A.ev("() => { const e = document.getElementById('optOarPart'); e.checked = false; e.dispatchEvent(new Event('change', { bubbles: true })); }")
            i = await A.ev(PAS, [10, 0.1])
            rapport(n > 0 and i["count"] == 0 and not any(g["visible"] for g in i["groups"]), "decochee : tout disparait, plus d'emission", (n, i))
            await A.ev("() => { const e = document.getElementById('optOarPart'); e.checked = true; e.dispatchEvent(new Event('change', { bubbles: true })); }")
            i = await A.ev(PAS, [10, 0.1])
            rapport(i["count"] > 0, "recochee : reprend", i["count"])
            rapport(await A.ev("window.__v.oarFxCount().part") == 1, "oarFxCount().part = 1")
            print("--- 4 bis. rendu : des pixels sont reellement dessines")
            import io
            from PIL import Image, ImageChops
            await A.ev(CHARGE, [fic(src(startColor=[1, 1, 1, 1], endColor=[1, 1, 1, 1], startScale=[3, 3], endScale=[3, 3], burstCount=8, maxAge=30)), [0, 19, 8]])
            await A.ev("() => { const v = window.__v; v.camera.lookAt(0, 19, 0); v.camera.updateMatrixWorld(); }")
            await A.ev("window.__v.setCfg({ oarParticles: false })"); await asyncio.sleep(0.6)
            im0 = Image.open(io.BytesIO(await A.pg.screenshot())).convert("L")
            await A.ev("window.__v.setCfg({ oarParticles: true })"); await A.ev(PAS, [3, 0.05]); await asyncio.sleep(0.6)
            im1 = Image.open(io.BytesIO(await A.pg.screenshot())).convert("L")
            dif = sum(ImageChops.difference(im0, im1).getdata()) / (im0.size[0] * im0.size[1])
            rapport(dif > 0.3, "la page change quand des particules existent (blanc 3 m devant la camera)", dif)
            print("--- 5. fichiers absents ou invalides, textures")
            for nom in ("vide", "mauvais"):
                B = await ouvrir(br, U(nom))
                rapport(await B.ev("window.__v.psInfo().sources") == 0 and await B.ev("!document.getElementById('optOarPart') || document.getElementById('optOarPart').parentNode.hidden") and not B.errs,
                        f"{nom} : aucune source, pas de case, aucune erreur", B.errs)
            await A.ev(CHARGE, [fic(src(texture="a.png"), src(texture="a.png", flags=["emissive"]), src(texture="../x.png"), src(texture="b.png", blend=[7, 0])), CAM]); i = await A.ev(PAS, [1, 0.05])
            keys = sorted(g["key"] for g in i["groups"])
            rapport(keys == ["../x.png|0", "a.png|0", "a.png|1", "b.png|1"], "un lot par texture et par fusion (emissive ou blend[1] = 0 : additive)", keys)
            rapport(not A.errs, "aucune erreur de page", A.errs)
        finally:
            await br.close(); srv.shutdown()
    return bad


if __name__ == "__main__":
    asyncio.run(main()); sys.exit(1 if resultat() else 0)
