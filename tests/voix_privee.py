#!/usr/bin/env python3
"""Test 1.13.65 : voix privee entre deux visiteurs (vrai presence_server.py, vraie page, trois Chromium avec micro simule).
Verifie : l'invitation arrive chez l'invite (question Oui / Non) ; un refus annule chez les deux ; une acceptation ferme les liens de voix avec le tiers (il n'entend plus personne) ;
le lien prive reste ouvert au-dela de 36 m et n'est pas spatial ; un tiers qui invite un visiteur deja en voix privee est refuse ; la fin rend la voix de proximite aux trois ; aucune erreur de page.
Lancer : python tests/voix_privee.py (apres python build.py)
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
            ctx = [await br.new_context(viewport={"width": 1000, "height": 700}, permissions=["microphone"]) for _ in range(3)]
            a = await Onglet(br).ouvrir(url, init=STUB + nom("Ana"), ctx=ctx[0])
            b = await Onglet(br).ouvrir(url, init=STUB + nom("Ben"), ctx=ctx[1])
            c = await Onglet(br).ouvrir(url, init=STUB + nom("Clea"), ctx=ctx[2])
            for o in (a, b, c):
                await o.attendre(V + "walking && " + V + "getPresence().state === 'online' && " + V + "voiceOK", 40)
            await a.attendre(V + "getPresence().peers.length === 2", 20)
            ident = lambda o, n: o.ev(V + "getPresence().peers.find(p => p.name === '%s').id" % n)
            ida_b, ida_c, idb_a = await ident(a, "Ben"), await ident(a, "Clea"), await ident(b, "Ana")
            idc_a = await ident(c, "Ana")
            for o in (a, b, c):
                await o.ev(V + "voiceStart(true)")
            await a.attendre(V + "voiceInfo().peers.filter(p => p.state === 'link').length === 2", 40)
            rapport(True, "depart : trois visiteurs a portee, voix de proximite : Ana a deux liens")
            pvs = lambda o: o.ev(V + "voiceInfo().pv && window.__viewer.voiceInfo().pv.st")

            print("--- refus")
            r = await a.ev(V + "voicePrivate(%d)" % ida_c)
            rapport(r.get("ok") is True, "Ana invite Clea", r)
            await c.attendre("!!document.getElementById('pvAsk')", 10)
            rapport(await pvs(a) == "out" and await pvs(c) == "in", "Ana : invitation envoyee, Clea : invitee, avec une question Oui / Non", [await pvs(a), await pvs(c)])
            await c.ev("document.querySelectorAll('#pvAsk button')[1].click()")
            await a.attendre(V + "voiceInfo().pv === null", 10)
            rapport(await pvs(a) is None and await pvs(c) is None, "refus : plus d'invitation chez les deux")
            rapport(await a.ev(V + "voiceInfo().peers.filter(p => p.state === 'link').length") == 2, "refus : la voix de proximite n'a pas bouge")

            print("--- acceptation : seul le partenaire reste relie")
            r = await a.ev(V + "voicePrivate(%d)" % ida_b)
            await b.attendre("!!document.getElementById('pvAsk')", 10)
            await b.ev("document.querySelectorAll('#pvAsk button')[0].click()")
            await a.attendre(V + "voiceInfo().pv && window.__viewer.voiceInfo().pv.st === 'on'", 15)
            await b.attendre(V + "voiceInfo().pv && window.__viewer.voiceInfo().pv.st === 'on'", 15)
            rapport(await pvs(a) == "on" and await pvs(b) == "on", "Ana et Ben : voix privee en cours", [await pvs(a), await pvs(b)])
            await a.attendre(V + "voiceInfo().peers.length === 1", 15)
            await c.attendre(V + "voiceInfo().peers.length === 0", 15)
            ia = await a.ev(V + "voiceInfo().peers.map(p => p.id)")
            rapport(ia == [ida_b], "Ana n'a plus de lien qu'avec Ben", ia)
            rapport(await c.ev(V + "voiceInfo().peers.length") == 0, "Clea n'a plus aucun lien (elle n'entend plus Ana ni Ben)")
            await a.attendre(V + "voiceInfo().peers.length === 1 && window.__viewer.voiceInfo().peers[0].state === 'link'", 30)
            st = await a.ev(V + "voiceStats()")
            rapport(len(st) == 1 and st[0]["spatial"] is False, "le lien prive n'est pas spatial (voix directe)", st)

            print("--- un tiers invite un visiteur deja en voix privee")
            r = await c.ev(V + "voicePrivate(%d)" % idc_a)
            await c.attendre(V + "voiceInfo().pv === null", 10)
            rapport(await pvs(c) is None and await pvs(a) == "on", "Clea refusee (Ana est occupee), la voix privee d'Ana continue", [await pvs(c), await pvs(a)])

            print("--- loin : le lien prive reste")
            await b.ev("window.__viewer.teleportTo([80, 15, 0], 0)")
            await a.pg.wait_for_timeout(3000)
            rapport(await a.ev(V + "voiceInfo().peers.length") == 1 and await a.ev(V + "voiceInfo().peers[0].state") == "link", "a 80 m : le lien avec Ben reste ouvert", await a.ev(V + "voiceInfo().peers"))
            await b.ev("window.__viewer.teleportTo([10, 15, 0], 0)")

            print("--- fin : la proximite revient pour les trois")
            await a.ev(V + "voicePrivateEnd()")
            await b.attendre(V + "voiceInfo().pv === null", 10)
            rapport(await pvs(a) is None and await pvs(b) is None, "fin : plus de voix privee chez les deux")
            await a.attendre(V + "voiceInfo().peers.filter(p => p.state === 'link').length === 2", 45)
            await c.attendre(V + "voiceInfo().peers.filter(p => p.state === 'link').length === 2", 45)
            rapport(True, "Ana, Ben et Clea sont de nouveau relies deux a deux")
            rapport(not (a.errs + b.errs + c.errs), "aucune erreur de page", (a.errs + b.errs + c.errs)[:5])
        finally:
            await br.close()
    ps.terminate(); srv.terminate()


asyncio.run(main())
sys.exit(1 if resultat() else 0)
