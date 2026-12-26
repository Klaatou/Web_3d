#!/usr/bin/env python3
"""Tests 1.16.35 : attente visible pendant un export.

 Bandeau affiche des le clic et jusqu'a la fin, message final avec le nom du fichier, fichier recu ; quitter la page pendant un export fait demander confirmation, et rester rend l'image ; apres l'export, plus de question ;
 export en echec : le bandeau s'en va aussi.
Non teste : Windows, Edge, une vraie region. Lancer : python tests/export_attente.py (apres python build.py)"""
import asyncio, functools, http.server, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page
from vehicules import region
ETAT = "(() => { const b = document.getElementById('expWait'), t = document.getElementById('toast'); return { b: !b.hidden && b.getBoundingClientRect().height > 10, bt: b.textContent, t: t.hidden ? '' : t.textContent, f: document.getElementById('fade').classList.contains('on') }; })()"
LENT = "(() => { const v = window.__v, f = v.pickExport; v.pickExport = async () => { await new Promise(r => window.__fin = r); return window.__rate ? null : await f(); }; })()"


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "attente"; s.mkdir(); region(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html"); a = "const viewer = createViewer("
    t = (s / "index.html").read_text(encoding="utf-8"); (s / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, False, False); pg = v.pg; dial, recus = [], []
            async def refuse(d):
                dial.append(d.type); await d.dismiss()
            pg.on("dialog", lambda d: asyncio.ensure_future(refuse(d))); pg.on("download", lambda d: recus.append(d.suggested_filename)); await v.ev(LENT)

            async def exporte():
                c = await v.devant("Banquette", 2.5); await v.ev(f"window.__v.teleportTo([{c[0]}, {c[1] + 1.5}, {c[2] + 2.5}], 0)"); await pg.wait_for_timeout(500); await v.bulle("Banquette", dy=0.1); await v.bouton("export"); await pg.wait_for_timeout(500)
            rapport(not (await v.ev(ETAT))["b"], "au repos : pas de bandeau")
            await exporte(); e = await v.ev(ETAT); rapport(e["b"] and "Export en cours" in e["bt"] and "quitter" in e["bt"] and not recus, "des le clic : le bandeau", e)
            if os.environ.get("CAPTURE"): await pg.screenshot(path=os.environ["CAPTURE"])
            await pg.wait_for_timeout(6500); e = await v.ev(ETAT); rapport(e["b"], "export long : le bandeau reste", e)
            await v.ev("(() => { document.getElementById('fade').classList.add('on'); setTimeout(() => { location.href = '/ailleurs.html'; }, 100); })()"); await pg.wait_for_timeout(2500); e = await v.ev(ETAT)
            rapport(dial == ["beforeunload"] and "region=reg" in pg.url and e["b"] and not e["f"], "quitter pendant l'export : confirmation ; rester : l'image revient", (dial, pg.url, e))
            await v.ev("window.__fin()"); await pg.wait_for_timeout(2500); e = await v.ev(ETAT)
            rapport(not e["b"] and recus == ["Banquette.glb"] and "Banquette.glb" in e["t"], "fini : bandeau retire, message avec le nom, fichier recu", (e, recus))
            await v.ev("window.__rate = true"); await exporte(); b = await v.ev(ETAT); await v.ev("window.__fin()"); await pg.wait_for_timeout(500); e = await v.ev(ETAT)
            rapport(b["b"] and not e["b"] and "impossible" in e["t"] and len(recus) == 1, "echec : bandeau retire, message d'echec", (b, e)); rapport(not v.o.errs, "aucune erreur de page", v.o.errs)
            await v.ev("setTimeout(() => { location.href = '/index.html?region=reg&x=1'; }, 50)"); await pg.wait_for_timeout(1500); rapport(len(dial) == 1 and "x=1" in pg.url, "export fini : on part sans question", (dial, pg.url))
        finally:
            await br.close()
    print("\nR\u00c9SULTAT : " + ("tout est pass\u00e9" if not h37.bad else f"\u00c9CHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
