#!/usr/bin/env python3
"""Test 1.13.62 : la fenetre Voix liste les visiteurs a portee, meme sans lien de voix (vrai presence_server.py, vraie page, deux Chromium avec micro simule).
Avant : « Visiteurs proches » ne montrait que les liens de voix : a cote d'un avatar dont la voix n'etait pas active, la fenetre disait « Personne a portee (30 m) ».
Verifie : a portee, ma voix coupee : le nom du visiteur avec « voix inconnue » (lot 1.14.32 ; voiceInfo().near, fenetre) et jamais « Personne a portee » ; au-dela de 30 m : « Personne a portee » ;
ma voix ouverte, le visiteur sans lien : « voix inactive » ; les deux ont la voix : un lien (peers), plus de ligne ; je coupe ma voix : le visiteur reste a portee, sans lien ; un visiteur ignore n'est pas liste.
Lancer : python tests/voix_proches.py (apres python build.py)
"""
import re
import asyncio, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SALON, CLE, SEL = "voix", "ABCD-EFGH-JKMN", "sel-de-test"
V = "window.__viewer."
LINKS = "window.__viewer.voiceInfo().peers.filter(p => p.state === 'link').length"


def nom(n):
    return "try { localStorage.setItem('glb2html_name', '%s'); } catch (e) {}" % n


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(site / "sol.glb", demi=150.0)
    (tmp / "z.json").write_text(json.dumps([{"id": "default", "type": "spawn", "x": 0, "y": 15, "z": 0, "yaw": 0.0}]), encoding="utf-8")
    ps, port_v = lancer_presence()
    html(site / "sol.glb", "-o", site / "Voix.html", "--shared-shell", "--zones", tmp / "z.json", "--no-sea", "--target", "0,0,0", "--presence-url", f"ws://127.0.0.1:{port_v}", "--room", SALON, "--title", "Ile Test")
    srv, port = serveur(site)
    url = f"http://127.0.0.1:{port}/index.html?region=Voix#spawn=default"
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        try:
            ctxa = await br.new_context(viewport={"width": 1000, "height": 700}, permissions=["microphone"])
            ctxb = await br.new_context(viewport={"width": 1000, "height": 700}, permissions=["microphone"])
            a = await Onglet(br).ouvrir(url, init=STUB + nom("Ana"), ctx=ctxa)
            b = await Onglet(br).ouvrir(url, init=STUB + nom("Ben"), ctx=ctxb)
            for o in (a, b):
                await o.attendre(V + "walking && " + V + "getPresence().state === 'online' && " + V + "voiceOK", 40)
            await a.pg.wait_for_timeout(1500)
            await a.ev("document.getElementById('voiceBtn').click()")
            WIN = "(document.querySelector('.vcWin:not([hidden])') || { textContent: '' }).textContent"
            near = lambda o: o.ev(V + "voiceInfo().near.map(p => p.name)")

            print("--- a portee, voix inactive des deux cotes")
            await a.attendre(V + "voiceInfo().near.length === 1", 15)
            rapport(await near(a) == ["Ben"], "voiceInfo().near : Ben, sans lien de voix", await a.ev(V + "voiceInfo()"))
            await a.attendre("/Ben/.test(" + WIN + ")", 8)
            w = await a.ev(WIN)
            rapport("Ben" in w and re.search("voix inconnue|voice unknown", w) and not re.search("Personne|Nobody", w), "la fenetre dit « Ben — voix inconnue » (ma voix est coupee), pas « Personne a portee »", await a.ev(WIN))

            print("--- Ben active la voix, pas Ana : toujours inactive du cote d'Ana")
            await b.ev(V + "voiceStart(true)"); await a.pg.wait_for_timeout(2500)
            rapport(await a.ev(V + "voiceInfo().peers.length") == 0 and await near(a) == ["Ben"], "pas de lien tant qu'Ana n'a pas la voix : Ben reste a portee, sans lien", await a.ev(V + "voiceInfo()"))

            print("--- les deux ont la voix : un lien, plus de ligne inactive")
            await a.ev(V + "voiceStart(true)")
            await a.attendre(V + "voiceInfo().peers.length === 1", 30)
            await a.attendre("!/(voix|voice) inactive/.test(" + WIN + ")", 8)
            rapport(await near(a) == [] and not re.search("voix inactive|voice inactive", await a.ev(WIN)), "lien etabli : Ben n'est plus liste comme inactif", await a.ev(V + "voiceInfo()"))
            await a.attendre("/Ben/.test(" + WIN + ")", 8)

            print("--- ma voix ouverte, Ben sans voix : « voix inactive » (et plus « voix inconnue »)")
            await b.ev(V + "voiceStop()"); await a.attendre("/(voix|voice) inactive/.test(" + WIN + ")", 15)
            w = await a.ev(WIN)
            rapport(re.search("Ben . (voix|voice) inactive", w) and not re.search("voix inconnue|voice unknown", w), "ma voix ouverte, pas de lien : « Ben — voix inactive »", w)

            print("--- Ana coupe sa voix : Ben reste a portee, sans lien")
            await a.ev(V + "voiceStop()"); await a.attendre(V + "voiceInfo().near.length === 1", 15)
            rapport(await near(a) == ["Ben"] and await a.ev(V + "voiceInfo().peers.length") == 0, "voix coupee : Ben reste a portee, sans lien", await a.ev(V + "voiceInfo()"))

            print("--- eloigne : Personne a portee")
            await b.ev("window.__viewer.teleportTo([80, 15, 0], 0)")
            await a.attendre(V + "voiceInfo().near.length === 0", 15)
            await a.attendre("/Personne|Nobody/.test(" + WIN + ")", 8)
            w = await a.ev(WIN)
            rapport(re.search("Personne|Nobody", w) and not re.search("Ben . (voix|voice) inactive", w), "a 80 m : « Personne a portee (30 m) »", await a.ev(WIN))
            await b.ev("window.__viewer.teleportTo([20, 15, 0], 0)")
            await a.attendre(V + "voiceInfo().near.length === 1", 15)
            rapport(await near(a) == ["Ben"], "a 20 m : Ben est liste de nouveau")
            rapport(not (a.errs + b.errs), "aucune erreur de page", (a.errs + b.errs)[:5])
        finally:
            await br.close()
    ps.terminate(); srv.terminate()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
