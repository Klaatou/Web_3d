#!/usr/bin/env python3
"""Tests 1.15.245 : cle oarMaxLights de NOM.config.json (a la main, comme Creator) : nombre de lumieres de l'OAR allumees en meme temps (1 a 8, defaut 4).

Verifie : sans la cle, 4 lumieres ; oarMaxLights 6 : 6 lumieres allumees ensemble (les 6 lumieres du fichier) ; 2 : 2 ; 0, texte ou absente : 4 ; 99 : borne a 8 (fichier de 10 lumieres) ;
la cle survit a glb2html.py --update ; aucune erreur de page. Lancer : python tests/lumieres_max.py (apres python build.py)
"""
import asyncio, json, os, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import types
L = types.ModuleType("lum"); L.__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumieres_page.py"); _s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lumieres_page.py"), encoding="utf-8").read()
exec(compile(_s[:_s.index("async def main")], "lumieres_page.py", "exec"), L.__dict__)   # les aides de lumieres_page.py, sans lancer ses tests

DIX = {"version": 1, "generator": "test", "frame": "gltf", "lights": [{"name": f"D{k}", "position": [100 + k, 3, 50], "color": [1, 1, 1], "intensity": 1, "radius": 10} for k in range(10)]}


def page(site, nom, pport, cle=None, contenu=None):
    L.page(site, nom, pport, contenu=contenu)
    if cle is not None:
        p = site / (nom + ".config.json")
        c = json.loads(p.read_text(encoding="utf-8")); c["oarMaxLights"] = cle
        p.write_text(json.dumps(c), encoding="utf-8")


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); L.sol_decale(site / "sol.glb")
    (tmp / "z.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]), encoding="utf-8")
    ps, pport = lancer_presence("--lang", "fr", "--max-per-ip", "50")
    cas = [("def", None, None), ("six", 6, None), ("deux", 2, None), ("zero", 0, None), ("texte", "abc", None), ("max", 99, DIX)]
    for nom, cle, ct in cas:
        page(site, nom, pport, cle, ct)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(L.Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    U = lambda n: f"http://127.0.0.1:{srv.server_address[1]}/{n}.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for (nom, cle, ct), att in zip(cas, (4, 6, 2, 4, 4, 8)):
                A = await L.ouvrir(br, U(nom))
                await asyncio.sleep(1.0)
                n = await A.ev("window.__v.oarLightInfo().length")
                on = await A.ev("window.__v.oarLightInfo().filter(l => l.intensity > 0).length")
                rapport(n == att, f"oarMaxLights {cle!r} : {att} lumieres", (n, on))
                if nom == "six":
                    rapport(on == 6, "6 lumieres allumees en meme temps", on)
                rapport(not A.errs, f"{nom} : aucune erreur de page", A.errs)
            r = html("--update", "-o", site / "six.html", "--modular", ok=False)
            c = json.loads((site / "six.config.json").read_text(encoding="utf-8"))
            rapport(c.get("oarMaxLights") == 6, "la cle survit a glb2html.py --update", (r.returncode, r.stdout[-200:], r.stderr[-200:], c.get("oarMaxLights")))
        finally:
            await br.close(); srv.shutdown(); ps.kill()
    return bad


if __name__ == "__main__":
    asyncio.run(main()); sys.exit(1 if resultat() else 0)
