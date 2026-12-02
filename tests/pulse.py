#!/usr/bin/env python3
"""Test 1.13.68 : petites parentheses qui palpitent. Vrai presence_server.py, vraie page, deux Chromium avec micro simule (bip periodique).
Verifie : un avatar qui parle (voix entendue) porte les parentheses chez l'autre ; son propre avatar (vue 3e personne) aussi quand on parle ; une zone dont on entend la source
(setHeard) les porte, et elles disparaissent quand la source ne se fait plus entendre ; --no-pulse : aucune parenthese, aucun sprite ; aucune erreur de page.
Lancer : python tests/pulse.py (apres python build.py)
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

V = "window.__viewer."
INFO = V + "pulseInfo()"


def nom(n):
    return "try { localStorage.setItem('glb2html_name', '%s'); } catch (e) {}" % n


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(site / "sol.glb", demi=150.0)
    zones = [{"id": "default", "type": "spawn", "x": 0, "y": 15, "z": 0, "yaw": 0.0},
             {"id": "rad", "type": "radio", "x": 3, "y": 15, "z": 3, "radius": 20, "label": "Radio", "target": "http://127.0.0.1:9/flux"}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    ps, port_v = lancer_presence()
    base = ["--shared-shell", "--zones", tmp / "z.json", "--no-sea", "--target", "0,0,0", "--presence-url", f"ws://127.0.0.1:{port_v}", "--title", "Ile"]
    html(site / "sol.glb", "-o", site / "Pul.html", *base, "--room", "pul")
    html(site / "sol.glb", "-o", site / "Non.html", *base, "--room", "non", "--no-pulse")
    srv, port = serveur(site)
    url = lambda n: f"http://127.0.0.1:{port}/index.html?region={n}#spawn=default"
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", "--autoplay-policy=no-user-gesture-required"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        try:
            ctx = [await br.new_context(viewport={"width": 1000, "height": 700}, permissions=["microphone"]) for _ in range(3)]
            a = await Onglet(br).ouvrir(url("Pul"), init=STUB + nom("Ana"), ctx=ctx[0])
            b = await Onglet(br).ouvrir(url("Pul"), init=STUB + nom("Ben"), ctx=ctx[1])
            for o in (a, b):
                await o.attendre(V + "walking && " + V + "getPresence().state === 'online' && " + V + "voiceOK", 40)
            await a.attendre(V + "getPresence().peers.length === 1", 20)
            i = await a.ev(INFO)
            rapport(i["on"] is True and i["equipped"] is True and not i["peers"] and not i["self"] and not i["zones"], "depart : option active, avatars equipes, aucune parenthese tant que personne ne parle", i)

            print("--- avatar qui parle")
            await a.ev(V + "setView('tps')")
            for o in (a, b):
                await o.ev(V + "voiceStart(true)")
                await o.ev(V + "voiceTalk(true)")
            try:
                await a.attendre(V + "voiceInfo().peers.filter(p => p.state === 'link').length === 1", 40)
            except Exception:
                print("DIAG", json.dumps(await a.ev(V + "voiceInfo()")), json.dumps(await b.ev(V + "voiceInfo()")), a.errs, b.errs)
                raise
            vu_peer = vu_self = False
            for _ in range(240):
                i = await a.ev(INFO)
                vu_peer = vu_peer or bool(i["peers"])
                vu_self = vu_self or i["self"]
                if vu_peer and vu_self:
                    break
                await asyncio.sleep(0.25)
            rapport(vu_peer, "chez Ana : les parentheses apparaissent au-dessus de Ben quand sa voix est entendue")
            rapport(vu_self, "chez Ana (vue 3e personne) : les parentheses apparaissent au-dessus de son propre avatar quand elle parle")
            await a.ev(V + "voiceStop && " + V + "voiceStop()")
            await a.attendre("!" + INFO + ".self && " + INFO + ".peers.length === 0", 20)
            rapport(True, "voix coupee : les parentheses disparaissent")

            print("--- zone dont on entend la source")
            await a.ev(V + "setHeard('rad')")
            await a.attendre(INFO + ".zones.length === 1", 10)
            i = await a.ev(INFO)
            rapport(i["zones"] == ["rad"] and i["heard"] == "rad", "zone radio entendue : parentheses au-dessus de la zone", i)
            await a.ev(V + "setHeard(null)")
            await a.attendre(INFO + ".zones.length === 0", 10)
            rapport(True, "source qui ne se fait plus entendre : parentheses retirees")

            print("--- --no-pulse")
            c = await Onglet(br).ouvrir(url("Non"), init=STUB + nom("Cle"), ctx=ctx[2])
            await c.attendre(V + "walking", 40)
            await c.ev(V + "setView('tps')")
            await c.ev(V + "setHeard('rad')")
            await asyncio.sleep(1.0)
            i = await c.ev(INFO)
            rapport(i["on"] is False and not i["self"] and not i["zones"] and not i["peers"], "--no-pulse : option coupee, aucune parenthese", i)
            rapport(not (a.errs + b.errs + c.errs), "aucune erreur de page", (a.errs + b.errs + c.errs)[:5])
        finally:
            await br.close()
    ps.terminate(); srv.terminate()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
