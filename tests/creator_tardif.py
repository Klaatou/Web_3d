#!/usr/bin/env python3
"""Tests 1.15.265 : cle du salon saisie apres l'arrivee (vraie page, vrai presence_server.py, Chromium sans tete ; region de tests/solide_force.py).

 1. visiteur sans cle : Rendre solide n'est pas ecrit dans le fichier du salon ;
 2. la cle est saisie ensuite : l'objet deja modifie est garde, sans recharger ; un objet modifie apres la cle aussi ; tout revient apres rechargement et salon vide ;
 3. la cle est effacee : la modification suivante n'est plus gardee, les precedentes le restent ;
 4. un autre visiteur sans cle : sa modification n'est pas gardee ; aucune erreur de page.
Non teste : Windows, Edge, importation d'un GLB. Prerequis : pip install playwright websockets ; python build.py avant. Lancer : python tests/creator_tardif.py
"""
import asyncio, functools, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
# region et page d'essai de solide_force.py, sans lancer ses essais
exec((ROOT / "tests" / "solide_force.py").read_text(encoding="utf-8").split("async def main():")[0].split("import h37\n", 1)[1])

CLE = "localStorage.setItem('glb2html_visits_HS', 'cle')"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_tardif"; site.mkdir(); glb(site / "reg.glb"); objdir = tmp / "objs_tardif"; proc, port = lancer_presence("--objects-dir", str(objdir), "--max-per-ip", "50")
    html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "HS")
    t = (site / "reg.html").read_text(encoding="utf-8"); m = "const viewer = createViewer("; assert m in t
    (site / "reg.html").write_text(t.replace(m, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/reg.html"

    async def ecrit():
        await asyncio.sleep(2.8); return [(j["cr"], j["solid"]) for j in (json.loads(f.read_text(encoding="utf-8")) for f in objdir.glob("*.json"))]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            B = await Page().ouvrir(br, url, createur=False)
            A = await Page().ouvrir(br, url, createur=False)
            await A.clic("Fant"); await A.bouton(SO); f = await ecrit()
            rapport(not any(s for c, s in f), "sans cle : Rendre solide n'est pas ecrit", f)
            await A.ev(CLE); f = await ecrit()
            rapport(f == [(True, ["Fant"])], "cle saisie apres : l'objet deja modifie est garde, sans recharger", f)
            await A.clic("Feuille"); await A.bouton(SO); f = await ecrit()
            rapport(f == [(True, ["Fant", "Feuille"])], "objet modifie apres la cle : garde", f)
            l = {o["name"]: o.get("keep") for o in await A.ev("window.__v.modsList()")}
            rapport(l == {"Fant": True, "Feuille": True}, "panneau Modifies : Garder coche pour les deux", l)
            await B.clic("Mur1"); await B.bouton(FA); await B.pg.wait_for_timeout(500)
            await A.ev("localStorage.removeItem('glb2html_visits_HS')"); await A.pg.wait_for_timeout(1200)
            await A.clic("Mixte"); await A.bouton(SO); f = await ecrit()
            rapport(f == [(True, ["Fant", "Feuille"])], "cle effacee : la modification suivante n'est pas gardee, les precedentes le restent", f)
            err = A.o.errs + B.o.errs if hasattr(A.o, "errs") else []
            await A.pg.close(); await B.pg.close(); await asyncio.sleep(1.5)
            C = await Page().ouvrir(br, url, createur=False); h = {n: await C.haut(n) for n in ("Fant", "Feuille", "Mur1", "Annexe")}
            rapport(h == {"Fant": 3, "Feuille": 3, "Mur1": 3, "Annexe": 0}, "salon vide puis nouvel arrivant : seuls les objets du createur sont restes", h)
            rapport(not err, "aucune erreur de page", err)
        finally:
            await br.close(); proc.kill(); srv.shutdown()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
if __name__ == "__main__":
    asyncio.run(main()); sys.exit(1 if h37.bad else 0)
