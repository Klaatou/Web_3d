#!/usr/bin/env python3
"""Tests 1.15.245 : cle oarMaxLights de NOM.config.json (a la main, comme Creator) : nombre de lumieres de l'OAR allumees en meme temps (1 a 20, defaut 10 depuis 1.15.268 ; avant : 1 a 8, defaut 4).

Verifie (fichier de 6 lumieres) : sans la cle, les 6 ; oarMaxLights 6 : 6 lumieres allumees ensemble (les 6 lumieres du fichier) ; 2 : 2 ; 0, texte ou absente : comme sans la cle ; 25 lumieres : 10 sans la cle, 99 : les 25 (1.15.294 : plus de plafond a 20) ;
1.15.268 : curseur de Reglages (visOarMax) : 10 au depart, 3 puis 15 appliques au relachement, retenus apres rechargement ;
la cle survit a glb2html.py --update ; aucune erreur de page. Lancer : python tests/lumieres_max.py (apres python build.py)
"""
import asyncio, json, os, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import types
L = types.ModuleType("lum"); L.__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumieres_page.py"); _s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumieres_page.py"), encoding="utf-8").read()
exec(compile(_s[:_s.index("async def main")], "lumieres_page.py", "exec"), L.__dict__)   # les aides de lumieres_page.py, sans lancer ses tests

DIX = {"version": 1, "generator": "test", "frame": "gltf", "lights": [{"name": f"D{k}", "position": [100 + k, 3, 50], "color": [1, 1, 1], "intensity": 1, "radius": 10} for k in range(25)]}


def page(site, nom, pport, cle=None, contenu=None):
    L.page(site, nom, pport, contenu=contenu, maxi=None)
    if cle is not None:
        p = site / (nom + ".config.json")
        c = json.loads(p.read_text(encoding="utf-8")); c["oarMaxLights"] = cle
        p.write_text(json.dumps(c), encoding="utf-8")


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); L.sol_decale(site / "sol.glb")
    (tmp / "z.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]), encoding="utf-8")
    ps, pport = lancer_presence("--lang", "fr", "--max-per-ip", "50")
    cas = [("def", None, None), ("six", 6, None), ("deux", 2, None), ("zero", 0, None), ("texte", "abc", None), ("max", 99, DIX), ("dix", None, DIX)]
    for nom, cle, ct in cas:
        page(site, nom, pport, cle, ct)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(L.Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    U = lambda n: f"http://127.0.0.1:{srv.server_address[1]}/{n}.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for (nom, cle, ct), att in zip(cas, (6, 6, 2, 6, 6, 25, 10)):
                A = await L.ouvrir(br, U(nom))
                await asyncio.sleep(1.0)
                n = await A.ev("window.__v.oarLightInfo().length")
                on = await A.ev("window.__v.oarLightInfo().filter(l => l.intensity > 0).length")
                rapport(n == att, f"oarMaxLights {cle!r} : {att} lumieres", (n, on))
                if nom == "six":
                    rapport(on == 6, "6 lumieres allumees en meme temps", on)
                rapport(not A.errs, f"{nom} : aucune erreur de page", A.errs)
                await A.pg.close()
            r = html("--update", "-o", site / "six.html", "--modular", ok=False)
            A = await L.ouvrir(br, U("dix")); await asyncio.sleep(1.0); K = "(n => { const r = document.getElementById('visOarMax'); r.value = n; r.dispatchEvent(new Event('input')); const a = window.__v.oarLightInfo().length; r.dispatchEvent(new Event('change')); return a; })"
            await A.ev("document.getElementById('optsBtn').click()"); v = await A.ev("(() => { const r = document.getElementById('visOarMax'); return [r.value, r.closest('label').hidden, r.closest('label').textContent]; })()"); rapport(v[0] == "10" and v[1] is False and v[2].endswith("10"), "curseur visible, a 10", v)
            r1 = [await A.ev(K + "(3)"), await A.ev("window.__v.oarLightInfo().length"), await A.ev(K + "(15)")]; await asyncio.sleep(0.8); r1.append(await A.ev("window.__v.oarLightInfo().filter(l => l.intensity > 0).length")); rapport(r1 == [10, 3, 3, 15], "3 puis 15, au relachement seulement", r1)
            await A.pg.reload(); await A.pg.wait_for_function("window.__v && window.__v.oarLightInfo().length > 0", timeout=60000, polling=500); n = await A.ev("window.__v.oarLightInfo().length"); rapport(n == 15, "nombre retenu apres rechargement", n)
            # 1.15.294 : maximum donne par la carte graphique ; portee multipliee (cle oarRange, curseur), retenue ; les lampes au-dela de 20 vraiment allumees
            cap = await A.ev("window.__v.oarLightCap"); rapport(20 <= cap <= 200 and await A.ev("Number(document.getElementById('visOarMax').max)") == cap, "curseur jusqu'au maximum de la carte graphique", cap)
            await A.ev("document.getElementById('optsBtn').click()"); await A.ev(K + "(25)"); await asyncio.sleep(0.8)
            rapport(await A.ev("window.__v.oarLightInfo().filter(l => l.intensity > 0).length") == 25, "25 lumieres allumees ensemble")
            R = "(() => { const i = window.__v.oarLightInfo(); return [Math.min(...i.map(l => l.distance)), Math.max(...i.map(l => l.distance))]; })()"
            d0 = await A.ev(R); await A.ev("(() => { const r = document.getElementById('visOarRange'); r.value = 3; r.dispatchEvent(new Event('input')); r.dispatchEvent(new Event('change')); })()"); await asyncio.sleep(0.8)
            d1 = await A.ev(R); rapport(d0 == [10, 10] and d1 == [30, 30], "portee x 3 : 10 m devient 30 m", (d0, d1))
            await A.pg.reload(); await A.pg.wait_for_function("window.__v && window.__v.oarLightInfo().length > 0", timeout=60000, polling=500); await asyncio.sleep(0.8)
            rapport(await A.ev(R) == [30, 30], "portee retenue apres rechargement", await A.ev(R)); rapport(not A.errs, "aucune erreur de page", A.errs)
            q = site / "deux.config.json"; j = json.loads(q.read_text(encoding="utf-8")); j["oarRange"] = 2; q.write_text(json.dumps(j), encoding="utf-8")
            A = await L.ouvrir(br, U("deux")); await asyncio.sleep(1.0); v = await A.ev("window.__v.oarLightInfo().map(l => l.distance)"); w = await A.ev("window.__v.cfg.oarRange")
            rapport(w == 2 and len(v) == 2, "cle oarRange de NOM.config.json lue", (w, v))
            c = json.loads((site / "six.config.json").read_text(encoding="utf-8"))
            rapport(c.get("oarMaxLights") == 6, "la cle survit a glb2html.py --update", (r.returncode, r.stdout[-200:], r.stderr[-200:], c.get("oarMaxLights")))
        finally:
            await br.close(); srv.shutdown(); ps.kill()
    return bad


if __name__ == "__main__":
    asyncio.run(main()); sys.exit(1 if resultat() else 0)
