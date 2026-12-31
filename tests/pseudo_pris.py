#!/usr/bin/env python3
"""Tests 1.17.7 : pseudo deja pris (vrai presence_server.py, vraies pages, Chromium).

 1. serveur : le suffixe reste le meme d'une visite a l'autre (avant : « Paul#DWB6 » redemande devenait « PaulDWB6 », reserve) ; « Visiteur » n'est reserve par personne ; une reponse a chaque demande de pseudo ;
 2. page : fenetre jusqu'a la reponse, second pseudo pris lui aussi, pseudo libre, « Garder », retour sans fenetre, redemande a la main, aucune fenetre sans pseudo ; vrai nom dans le champ.
Non teste : Windows, Edge, telephone.   Lancer : python tests/pseudo_pris.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, re, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import asseoir as A
from asseoir import Page, Handler

SUF = re.compile(r"#[A-Z2-7]{4}$")
FEN = "(() => { const w = document.getElementById('nomAsk'); return w ? w.querySelector('p').textContent : null; })()"
CHAMP = "document.getElementById('presenceName').value"


async def main():
    import websockets
    from playwright.async_api import async_playwright
    async def ouvre(port, nom, u):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps({"t": "hello", "room": "gp", "name": nom, "uid": u * 20})); return ws, json.loads(await ws.recv())["name"]
    async def demande(ws, nom):
        await ws.send(json.dumps({"t": "name", "name": nom}))
        try:
            while True:
                m = json.loads(await asyncio.wait_for(ws.recv(), 1))
                if m["t"] == "you": return m["name"]
        except asyncio.TimeoutError:
            return None
    pres, port = lancer_presence("--max-per-ip", "50")
    print("--- 1. serveur"); a, n = await ouvre(port, "Paul", "a"); rapport(n == "Paul", "le premier garde son pseudo", n)
    b, n1 = await ouvre(port, "Paul", "b"); await b.close(); b, n2 = await ouvre(port, n1, "b"); rapport(bool(SUF.search(n1)) and n1 == n2, "le second revient : meme nom, meme suffixe", (n1, n2))
    r = await demande(b, "Paul"); rapport(r == n1, "redemande le meme : une reponse quand meme", r)
    c, n = await ouvre(port, "Visiteur", "c"); d, m = await ouvre(port, "Visitor", "d"); e, k = await ouvre(port, n, "c"); rapport(all(re.match(r"Visiteur#[A-Z2-7]{4}$", x) for x in (n, m, k)) and n == k, "« Visiteur » n'est a personne", (n, m, k))
    f, n = await ouvre(port, n1, "f"); rapport(n.startswith("Paul#") and n != n1, "le suffixe d'un autre ne se prend pas", (n1, n))
    for x in (b, c, d, e, f): await x.close()

    print("--- 2. page"); z, _ = await ouvre(port, "Zoe", "z"); s = tmp / "pseudo"; s.mkdir(); A.region(s / "reg.glb")
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "gp", "--no-sea")
    x = s / "index.html"; t = x.read_text(encoding="utf-8"); q = "const viewer = createViewer("; x.write_text(t.replace(q, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, False); pg = v.pg; dort = pg.wait_for_timeout; await dort(1500)
            nom = lambda: v.ev("window.__v.getName()")
            async def champ(t):
                await pg.fill("#presenceName", t); await pg.press("#presenceName", "Tab")
            f0, n0 = await v.ev(FEN), await nom(); rapport(f0 is None and n0.startswith("Visiteur#"), "aucun pseudo choisi : pas de fenetre", (f0, n0))
            await champ("Paul"); await pg.wait_for_selector("#nomAsk", timeout=8000); t, n, ch = await v.ev(FEN), await nom(), await v.ev(CHAMP)
            rapport("Paul" in t and n in t and bool(SUF.search(n)) and ch == n, "pseudo pris : la fenetre dit le nom donne, le champ aussi", (t, ch))
            if os.environ.get("CAPTURE"): await pg.screenshot(path=os.environ["CAPTURE"])
            await dort(8000); rapport(await v.ev(FEN) is not None, "elle reste (l'ancien message partait apres 6 s)")
            await pg.fill("#nomAsk input", "Zoe"); await pg.press("#nomAsk input", "Enter"); await pg.wait_for_function("(document.querySelector('#nomAsk p') || {textContent: ''}).textContent.includes('Zoe')", timeout=8000); n = await nom(); rapport(n.startswith("Zoe#"), "le second est pris aussi : elle le dit et reste", n)
            await pg.fill("#nomAsk input", "Lucie"); await pg.click("#nomAsk button >> nth=0"); await pg.wait_for_selector("#nomAsk", state="detached", timeout=8000); n = await nom(); rapport(n == "Lucie" and await v.ev(CHAMP) == "Lucie", "pseudo libre : pris, fenetre fermee", n)
            await champ("Paul"); await pg.wait_for_selector("#nomAsk", timeout=8000); n = await nom(); await pg.click("#nomAsk button >> nth=1"); rapport(await v.ev(FEN) is None and SUF.search(n), "« Garder » ferme la fenetre", n)
            await pg.reload(); await pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await v.ev("window.__v.walking || window.__v.toggleWalk()"); await pg.wait_for_function("window.__v && /#/.test(window.__v.getName())", timeout=60000); await dort(1500); r = await nom(); rapport(r == n and await v.ev(FEN) is None and await v.ev("localStorage.getItem('glb2html_name')") == "Paul", "visite suivante : meme nom, pas de fenetre", (n, r))
            await champ("Paul"); await pg.wait_for_selector("#nomAsk", timeout=9000); rapport(await v.ev(CHAMP) == n, "redemande a la main : elle revient, le champ montre le vrai nom", await v.ev(CHAMP))
            await a.close(); await dort(300)
        finally:
            await br.close()
    await z.close(); pres.kill(); pres.wait(); sv.shutdown()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
