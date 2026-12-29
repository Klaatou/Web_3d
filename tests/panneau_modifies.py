#!/usr/bin/env python3
"""Tests 1.15.266 : fenetre « Modifies (n) » (vraie page, vrai presence_server.py, Chromium sans tete ; region de 40 boites).

 1. 33 objets rendus solides sans cle, puis cle saisie dans un deuxieme onglet : Tout garder les ecrit tous, Ne rien garder les retire tous ;
 2. la fenetre se deplace par son titre, se redimensionne par son coin, la liste defile dedans ; cocher une case ne bouge ni la fenetre ni le defilement ;
 3. place et taille retrouvees apres fermeture et rechargement ; double-clic sur le titre : place d'origine ; fenetre recadree dans un petit ecran ; aucune erreur de page.
Non teste : Windows, Edge, ecran tactile reel. Prerequis : pip install playwright websockets ; python build.py avant. Lancer : python tests/panneau_modifies.py
"""
import asyncio, functools, http.server, json, os, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
exec((ROOT / "tests" / "solide_force.py").read_text(encoding="utf-8").split("async def main():")[0].split("import h37\n", 1)[1])
BOITE = "(() => { const r = document.getElementById('modPanel').getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); })()"


def region(path):
    glb(path); raw = path.read_bytes(); n = struct.unpack("<I", raw[12:16])[0]; g = json.loads(raw[20:20 + n]); reste = raw[20 + n:]
    g["nodes"] = [g["nodes"][0]] + [{"mesh": 1, "name": "B%02d" % i, "translation": [(i % 8) * 4 - 14, 1.5, (i // 8) * 4 - 10], "extras": {"phantom": True}} for i in range(40)]; g["scenes"] = [{"nodes": list(range(41))}]
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(reste)) + struct.pack("<I4s", len(js), b"JSON") + js + reste)


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_mods"; site.mkdir(); region(site / "reg.glb"); objdir = tmp / "objs_mods"; proc, port = lancer_presence("--objects-dir", str(objdir), "--max-per-ip", "50")
    html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "HS")
    t = (site / "reg.html").read_text(encoding="utf-8"); m = "const viewer = createViewer("; assert m in t
    (site / "reg.html").write_text(t.replace(m, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/reg.html"

    async def ecrit():
        await asyncio.sleep(3); return [(j["cr"], len(j["solid"])) for j in (json.loads(f.read_text(encoding="utf-8")) for f in objdir.glob("*.json"))]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); errs = []
        try:
            # 33 objets rendus solides par un visiteur sans cle (client brut, comme la page)
            import websockets
            ws = await websockets.connect(f"ws://127.0.0.1:{port}", origin=url.rsplit("/", 1)[0]); await ws.send(json.dumps({"t": "hello", "room": "HS", "name": "brut", "uid": "u" * 16, "spectator": False}))
            for i in range(33): await ws.send(json.dumps({"t": "objghost", "ref": "B%02d" % i, "ghost": False, "solid": True}))
            q = await Page().ouvrir(br, url, createur=False); pg, ev = q.pg, q.ev; f = await ecrit()
            rapport(not any(n for c, n in f), "33 objets d'un visiteur : rien d'ecrit", f)
            await ev("localStorage.setItem('glb2html_visits_HS', 'cle')")

            async def ouvre():
                await pg.reload(); await pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await ev("window.__v.walking || window.__v.toggleWalk()"); await pg.wait_for_timeout(2500); await pg.click("#menuBtn"); await pg.click("#modsBtn"); await pg.wait_for_timeout(400)
            await ouvre(); r = await ev("[document.getElementById('modsBtn').textContent, document.querySelectorAll('#modPanel input:not(:checked)').length]"); rapport(r == ["Modifiés (33)", 33], "la liste montre les 33, Garder decoche", r)
            b0 = await ev(BOITE); await pg.click("#modPanel [data-act=keepall]"); f = await ecrit(); n = await ev("document.querySelectorAll('#modPanel input:checked').length")
            rapport(f == [(True, 33)] and n == 33, "Tout garder : 33 cases cochees, 33 objets ecrits", (f, n))
            await pg.click("#modPanel [data-act=keepnone]"); f = await ecrit(); n = await ev("document.querySelectorAll('#modPanel input:checked').length"); rapport(f == [(True, 0)] and n == 0, "Ne rien garder : tout decoche, plus rien d'ecrit", (f, n))
            await pg.mouse.move(b0[0] + 60, b0[1] + 18); await pg.mouse.down(); await pg.mouse.move(b0[0] - 200, b0[1] - 150, steps=6); await pg.mouse.up(); b1 = await ev(BOITE)
            rapport(abs(b1[0] - b0[0] + 260) < 3 and abs(b1[1] - b0[1] + 168) < 3 and b1[2:] == b0[2:], "deplacee par son titre", (b0, b1))
            await pg.mouse.move(b1[0] + b1[2] - 4, b1[1] + b1[3] - 4); await pg.mouse.down(); await pg.mouse.move(b1[0] + b1[2] + 96, b1[1] + b1[3] - 84, steps=6); await pg.mouse.up(); await pg.wait_for_timeout(300); b2 = await ev(BOITE)
            rapport(b2[:2] == b1[:2] and abs(b2[2] - b1[2] - 100) < 4 and abs(b2[3] - b1[3] + 80) < 4, "redimensionnee par son coin", (b1, b2))
            s = await ev("(() => { const l = document.querySelector('#modPanel .ml'); l.scrollTop = 200; document.querySelectorAll('#modPanel input')[15].click(); return [l.scrollTop, l.scrollHeight > l.clientHeight, document.querySelectorAll('#modPanel input')[15].checked]; })()"); b3 = await ev(BOITE)
            rapport(s == [200, True, True] and b3 == b2, "cocher une case : ni la fenetre ni le defilement ne bougent", (s, b2, b3))
            await pg.screenshot(path=str(tmp / "mods.png"))
            await ouvre(); b4 = await ev(BOITE); rapport(b4 == b2, "place et taille retrouvees apres rechargement", (b2, b4))
            await pg.set_viewport_size({"width": 560, "height": 620}); await pg.wait_for_timeout(400); b = await ev(BOITE); rapport(b[0] >= 0 and b[0] + b[2] <= 561 and b[1] <= 581, "petite fenetre : reste dans l'ecran", b)
            await pg.set_viewport_size({"width": 1100, "height": 750}); await pg.wait_for_timeout(300); b = await ev(BOITE); await pg.mouse.dblclick(b[0] + 60, b[1] + 18); await pg.wait_for_timeout(300); b5 = await ev(BOITE); await ouvre(); b6 = await ev(BOITE)
            rapport(b5 == b0 == b6, "double-clic sur le titre : place et taille d'origine, retenues", (b0, b5, b6)); errs = q.o.errs
            rapport(not errs, "aucune erreur de page", errs)
        finally:
            await br.close(); proc.kill(); srv.shutdown()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
if __name__ == "__main__":
    asyncio.run(main()); sys.exit(1 if h37.bad else 0)
