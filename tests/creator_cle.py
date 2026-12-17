#!/usr/bin/env python3
"""Tests 1.15.241 : mode Creator (cle « Creator »: true du config.json) et clef du salon.

Avant : la page remplacait localStorage.getItem pour que toute clef du salon (glb2html_visits_SALON) vale « 1 » : les fenetres DJ, Visites, Moderation envoyaient
« 1 » au serveur (clef refusee), et vkSet la memorisait vraiment. Maintenant :
1.  localStorage.getItem n'est plus remplace (fonction native) ; la clef du salon reste vide pour un createur sans clef ;
2.  un « 1 » deja memorise (par l'ancienne surcharge) est efface ; une vraie clef memorisee reste telle quelle ;
3.  le createur voit quand meme le point rouge et le bouton DJ, sans clef ; sans Creator ni clef, le bouton DJ reste cache ;
4.  aucune erreur de page.
Non teste : le serveur de presence (la clef y est verifiee : un reglage public ne peut pas la remplacer), Windows, Edge. Lancer : python tests/creator_cle.py (apres python build.py)
"""
import asyncio, functools, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


async def lire(br, url, init):
    o = await Onglet(br).ouvrir(url, init=init, viewer=False, viewport={"width": 900, "height": 700})
    await o.pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await o.pg.wait_for_timeout(2500)      # l'horloge du bouton DJ tourne chaque seconde
    r = await o.ev("""() => ({ natif: /native code/.test(localStorage.getItem.toString()), cle: localStorage.getItem('glb2html_visits_reg'),
        point: getComputedStyle(document.getElementById('creatorDot')).display, dj: (() => { const b = document.getElementById('djBtn'); return b ? !b.hidden : null; })() })""")
    r["errs"] = list(o.errs)
    await o.ctx.close()
    return r


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_creator"; site.mkdir()
    sol_glb(site / "reg.glb")
    (tmp / "zc.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 5, "z": 0, "yaw": 0.0}]), encoding="utf-8")
    html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--zones", tmp / "zc.json", "--no-sea")
    cfg = site / "reg.config.json"
    c = json.loads(cfg.read_text(encoding="utf-8"))
    cfg.with_name("sans.config.json").write_text(json.dumps(c), encoding="utf-8")
    (site / "sans.html").write_text((site / "reg.html").read_text(encoding="utf-8"), encoding="utf-8")
    (site / "sans.glb").write_bytes((site / "reg.glb").read_bytes())
    c["Creator"] = True
    cfg.write_text(json.dumps(c), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- createur sans clef")
            r = await lire(br, base + "reg.html", None)
            rapport(r["natif"], "localStorage.getItem n'est plus remplace", r)
            rapport(r["cle"] is None, "la clef du salon reste vide (plus de « 1 »)", r)
            rapport(r["point"] != "none" and r["dj"] is True, "point rouge affiche, bouton DJ present sans clef", r)
            rapport(not r["errs"], "aucune erreur de page", r["errs"])
            print("--- « 1 » memorise par l'ancienne surcharge")
            r = await lire(br, base + "reg.html", "localStorage.setItem('glb2html_visits_reg', '1')")
            rapport(r["cle"] is None and r["dj"] is True, "le « 1 » est efface, le bouton DJ reste present", r)
            print("--- vraie clef memorisee")
            r = await lire(br, base + "reg.html", "localStorage.setItem('glb2html_visits_reg', 'ma-vraie-clef')")
            rapport(r["cle"] == "ma-vraie-clef", "une vraie clef reste telle quelle", r)
            print("--- sans Creator ni clef")
            r = await lire(br, base + "sans.html", None)
            rapport(r["dj"] in (False, None) and r["point"] == "none", "ni point rouge ni bouton DJ", r)
            rapport(not r["errs"], "aucune erreur de page", r["errs"])
        finally:
            await br.close()
    srv.shutdown()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
