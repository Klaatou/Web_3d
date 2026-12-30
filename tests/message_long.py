#!/usr/bin/env python3
"""Tests 1.16.100 : messages de 500 caracteres et bulles entieres.

 1. bulle : texte court comme avant ; texte de 150, 300, 500 caracteres entier, plus large en petites lettres, jamais plus haut que 1,5 m ; adresse plus longue qu'une ligne ;
 2. deux pages : 480 caracteres dans le chat et en prive, recus entiers ; champs limites a 500 ; historique ; serveur regle a 200 : la page s'arrete a 200 ;
 3. Orbia sur un serveur d'avant, qui coupe a 200 sans le dire : elle envoie la suite.
Non teste : Windows, Edge, telephone.   Lancer : python tests/message_long.py (apres python build.py)"""
import asyncio, functools, http.server, importlib.util, json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler

LONG = " ".join("mot%d" % i for i in range(200))[:479] + "."
LUE = "(() => { let b; window.__v.scene.traverse(x => { if (x.userData.isBubble) b = x; }); return b ? [b.userData.lignes.join(' '), b.userData.lignes.length, b.userData.w, b.userData.h] : null; })()"


async def main():
    from playwright.async_api import async_playwright
    sys.path.insert(0, str(DIST)); os.environ["WEB3D_LANG"] = "fr"; spec = importlib.util.spec_from_file_location("orbia_mod", DIST / "orbia.py"); O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
    s = tmp / "long"; s.mkdir(); A.region(s / "reg.glb"); k = "const viewer = createViewer("; ports = [lancer_presence("--max-per-ip", "50"), lancer_presence("--max-per-ip", "50", "--max-chat", "200")]
    for n, (_, port) in zip(("reg", "court"), ports):
        if n != "reg": A.region(s / (n + ".glb"))
        html(s / (n + ".glb"), "--shared-shell", s / "index.html", "-o", s / (n + ".html"), "--presence-url", f"ws://127.0.0.1:{port}", "--room", n, "--no-sea")
    f = s / "index.html"; t = f.read_text(encoding="utf-8"); f.write_text(t.replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url + "reg", False); w = await Page().ouvrir(br, url + "reg", False); await v.pg.wait_for_timeout(1500); r = []
            print("--- 1. bulle")
            for x in ("Bonjour", LONG[:150].strip(), LONG[:300].strip(), LONG):
                await w.ev("window.__v.sendChat(%s)" % json.dumps(x)); await v.pg.wait_for_timeout(1100); b = await v.ev(LUE); r.append((b[0] == x, b[1], b[2], round(b[3], 2)))
            rapport(all(x[0] for x in r) and r[0][1:3] == (1, 2.56) and r[3][2] == 3.2 and all(x[2] <= 3.2 and x[3] < 1.5 for x in r), "toujours entiere, un peu plus large si le texte est long", r)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"])
            await w.ev("window.__v.sendChat('https://exemple.org/' + 'a'.repeat(400))"); await v.pg.wait_for_timeout(900); b = await v.ev(LUE); rapport(b[0].replace(" ", "") == "https://exemple.org/" + "a" * 400, "adresse plus longue qu'une ligne : entiere", b)
            print("--- 2. chat et prive"); t = await v.ev("document.getElementById('chat').textContent"); rapport(LONG in t, "480 caracteres recus entiers dans le chat", t[-300:])
            i = await w.ev("window.__v.getPresence().peers[0].id"); await w.ev("window.__v.sendDM(%d, %s)" % (i, json.dumps(LONG))); await v.pg.wait_for_timeout(700); rapport(await v.ev("document.body.textContent.split(%s).length" % json.dumps(LONG)) == 3, "et en prive")
            await v.ev("(() => { const c = document.getElementById('chatInput'); c.hidden = false; c.focus(); })()"); rapport(await v.ev("[document.getElementById('chatInput').maxLength, document.querySelector('.mpIn').maxLength]") == [500, 500], "champs : 500")
            await w.pg.close(); w = await Page().ouvrir(br, url + "reg", False); await w.pg.wait_for_timeout(1200); rapport(LONG in await w.ev("document.getElementById('chat').textContent"), "historique : entier pour un nouveau venu")
            c = await Page().ouvrir(br, url + "court", False); await c.pg.wait_for_timeout(1200); await c.ev("(() => { const c = document.getElementById('chatInput'); c.hidden = false; c.focus(); })()"); r = await c.ev("[window.__v.chatMax, document.getElementById('chatInput').maxLength]"); rapport(r == [200, 200], "serveur regle a 200 : la page s'arrete a 200", (r, await c.ev("window.__v.getPresence().state")))
            faux = [x for x in v.o.errs + w.o.errs + c.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
        finally:
            await br.close(); [x.kill() for x, _ in ports]; sv.shutdown()
    print("--- 3. Orbia, serveur d'avant"); x = O.Visite(None, {}, {}); x.moi, x.gens, envois = 9, {1: {"id": 1, "k": "k", "nom": "Ada"}}, []; x.dire(x.gens[1], LONG, False)

    class Ws:
        def envoyer(self, m): envois.append(m["text"][:200]); x.recevoir({"t": "chat", "id": 9, "text": m["text"][:200]})
    for i in range(6): x.parler(Ws(), 100.0 + 10 * i)
    rapport("".join(envois).replace(" ", "") == LONG.replace(" ", "") and len(envois) == 3 and x.long == 200, "elle envoie la suite, et s'en souvient", (len(envois), envois))
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
