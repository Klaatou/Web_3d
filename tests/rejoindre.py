#!/usr/bin/env python3
"""Test : fenetre « Visiteurs » de la page (repérer et rejoindre un autre visiteur), vrai presence_server.py, vraie page, Chromium.

1. le nombre de visiteurs est cliquable seulement en ligne ; un clic ouvre la fenetre, un second la ferme ;
2. la liste ne prend que les visiteurs en promenade, du plus proche au plus loin, avec la flèche de direction par rapport au regard, la distance et l'écart de hauteur ;
3. Repérer : un seul visiteur repéré, bouton enfoncé, recliquer enlève le repère ;
4. Rejoindre : arrivée à 1,5 à 3 m du visiteur, tournée vers lui ; le repère s'efface à l'arrivée ; visiteur en vol : arrivée au sol sous lui ;
5. Message : ouvre la fenêtre de message privé du visiteur ;
6. visiteur repéré qui part : repère effacé, ligne retirée, message « a quitté la région » ;
7. la liste n'est relue que tant que la fenêtre est ouverte ; aucune erreur de page.
Non testé ici : Windows, Edge, écran tactile. Lancer : python tests/rejoindre.py (après python build.py)
"""
import asyncio, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


async def client(url, nom, room="rej"):
    import websockets.asyncio.client
    ws = await websockets.asyncio.client.connect(url)
    await ws.send(json.dumps({"t": "hello", "room": room, "name": nom, "uid": (nom * 8)[:24].encode().hex()[:24], "spectator": False}))
    w = json.loads(await asyncio.wait_for(ws.recv(), 5))
    return ws, w


async def vider_ws(ws):
    try:
        while True:
            await ws.recv()
    except Exception:
        pass


LIGNES = "[...document.querySelectorAll('#whoWin .whoRow')].map(r => ({ id: r.dataset.pid, nom: r.querySelector('span').textContent, info: r.querySelector('.whoInfo').textContent, rep: r.querySelectorAll('button')[0].classList.contains('hold'), msg: !r.querySelectorAll('button')[2].hidden }))"
BOUTON = "([n, i]) => { const r = [...document.querySelectorAll('#whoWin .whoRow')].find(x => x.querySelector('span').textContent.startsWith(n)); r.querySelectorAll('button')[i].click(); }"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(site / "sol.glb", demi=80.0)
    (tmp / "z.json").write_text(json.dumps([{"id": "default", "type": "spawn", "x": 0, "y": 5, "z": 0, "yaw": 0.0}]), encoding="utf-8")
    ph, porth = lancer_presence()
    u = f"ws://127.0.0.1:{porth}"
    html(site / "sol.glb", "-o", site / "Rej.html", "--shared-shell", "--zones", tmp / "z.json", "--no-sea", "--target", "0,0,0", "--presence-url", u, "--room", "rej", "--title", "Ile Test", "--chat")
    srv, port = serveur(site)
    url = f"http://127.0.0.1:{port}/index.html?region=Rej#spawn=default"
    DANA = "try { localStorage.setItem('glb2html_name', 'Dana'); } catch (e) {}"
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        taches = []
        try:
            o = await Onglet(br).ouvrir(url, init=STUB + DANA)
            await o.attendre("window.__viewer.walking && window.__viewer.getPresence().state === 'online'", 40)
            await o.pg.wait_for_timeout(800)
            rapport(await o.ev("document.getElementById('presenceStatus').classList.contains('whoLink')"), "en ligne : nombre de visiteurs cliquable")
            await o.ev("window.__n = 0; const v = window.__viewer, f = v.peerList; v.peerList = () => { window.__n++; return f(); };")
            gw = await o.gw(); b = gw["pos"]; yaw = gw["yaw"]
            fx, fz = -math.sin(yaw), -math.cos(yaw)          # devant (getWalk().yaw)
            rx, rz = -fz, fx                                 # droite
            tom, wt = await client(u, "Tom"); seed, wsd = await client(u, "Seed"); spec = None
            taches += [asyncio.create_task(vider_ws(tom)), asyncio.create_task(vider_ws(seed))]
            import websockets.asyncio.client
            spec = await websockets.asyncio.client.connect(u)
            await spec.send(json.dumps({"t": "hello", "room": "rej", "name": "Spec", "uid": ("Spec" * 8)[:24].encode().hex()[:24], "spectator": True}))
            taches.append(asyncio.create_task(vider_ws(spec)))
            await tom.send(json.dumps({"t": "pos", "p": [b[0] + rx * 40, b[1], b[2] + rz * 40], "yaw": 0}))
            await seed.send(json.dumps({"t": "pos", "p": [b[0] + fx * 20, b[1] + 12, b[2] + fz * 20], "yaw": 0}))
            await o.pg.wait_for_timeout(900)

            print("--- ouverture et liste")
            await o.ev("document.getElementById('presenceStatus').click()")
            await o.pg.wait_for_timeout(300)
            rapport(await o.ev("!document.getElementById('whoWin').hidden"), "clic sur le nombre : fenetre Visiteurs ouverte")
            L = await o.ev(LIGNES)
            noms = [x["nom"] for x in L]
            rapport(noms == ["Seed", "Tom"], "deux visiteurs en promenade (pas le spectateur), du plus proche au plus loin", L)
            if len(L) == 2:
                rapport(L[0]["info"].startswith("↑ 20 m") and "12 m plus haut" in L[0]["info"], "Seed : devant, 20 m, 12 m plus haut", L[0]["info"])
                rapport(L[1]["info"] == "→ 40 m", "Tom : a droite, 40 m", L[1]["info"])
                rapport(all(x["msg"] for x in L), "bouton Message present (serveur avec MP)", L)

            print("--- reperer")
            tid = next((x["id"] for x in L if x["nom"] == "Tom"), None); sid = next((x["id"] for x in L if x["nom"] == "Seed"), None)
            await o.ev(BOUTON, ["Tom", 0]); await o.pg.wait_for_timeout(200)
            rapport(await o.ev("String(window.__viewer.marked)") == tid, "Reperer : Tom repere")
            rapport([x["rep"] for x in await o.ev(LIGNES)] == [False, True], "bouton de Tom enfonce, pas celui de Seed")
            await o.ev(BOUTON, ["Seed", 0]); await o.pg.wait_for_timeout(200)
            rapport(await o.ev("String(window.__viewer.marked)") == sid, "un seul repere : Seed remplace Tom")
            await o.ev(BOUTON, ["Seed", 0]); await o.pg.wait_for_timeout(200)
            rapport(await o.ev("window.__viewer.marked") is None, "recliquer enleve le repere")

            print("--- rejoindre")
            await o.ev(BOUTON, ["Tom", 0]); await o.pg.wait_for_timeout(200)
            await o.ev(BOUTON, ["Tom", 1]); await o.pg.wait_for_timeout(600)
            g2 = await o.gw(); t = [b[0] + rx * 40, b[1], b[2] + rz * 40]
            d = dist_h(g2["pos"], t)
            rapport(1.4 <= d <= 3.1, "Rejoindre : arrivee a cote de Tom (1,5 a 3 m)", round(d, 2))
            vx, vz = t[0] - g2["pos"][0], t[2] - g2["pos"][2]; n = math.hypot(vx, vz) or 1
            rapport((-math.sin(g2["yaw"]) * vx - math.cos(g2["yaw"]) * vz) / n > 0.95, "tournee vers Tom", g2["yaw"])
            rapport(await o.ev("window.__viewer.marked") is None, "repere efface a l'arrivee")
            print("--- rejoindre un visiteur en vol")
            await o.ev(BOUTON, ["Seed", 1]); await o.pg.wait_for_timeout(600)
            g3 = await o.gw(); s = [b[0] + fx * 20, b[1] + 12, b[2] + fz * 20]
            rapport(dist_h(g3["pos"], s) < 0.5 and abs(g3["pos"][1] - b[1]) < 0.5, "Seed en vol : arrivee au sol sous lui", g3["pos"])

            print("--- message")
            await o.ev(BOUTON, ["Tom", 2]); await o.pg.wait_for_timeout(300)
            rapport(await o.ev("[...document.querySelectorAll('.mpWin:not(.vcWin)')].some(w => !w.hidden && w.textContent.includes('Tom'))"), "Message : fenetre de message prive avec Tom")

            print("--- vue globale : Rejoindre recentre la camera")
            await o.ev("window.__viewer.walkStop()"); await o.pg.wait_for_timeout(300)
            rapport(not await o.ev("window.__viewer.walking"), "vue globale")
            await o.ev(BOUTON, ["Tom", 1]); await o.pg.wait_for_timeout(300)
            tg = (await o.ev("window.__viewer.getCameraState()"))["target"]
            rapport(dist_h(tg, t) < 0.5 and not await o.ev("window.__viewer.walking"), "vue globale : camera centree sur Tom, sans entrer en promenade", tg)
            await o.walk(g3["pos"], g3["yaw"]); await o.pg.wait_for_timeout(300)
            print("--- depart du visiteur repere")
            await o.ev(BOUTON, ["Tom", 0]); await o.pg.wait_for_timeout(200)
            await tom.close(); await o.pg.wait_for_timeout(1500)
            rapport(await o.ev("window.__viewer.marked") is None, "Tom parti : repere efface")
            rapport(await o.ev("document.getElementById('toast').textContent") == "Tom a quitté la région.", "message : Tom a quitte la region", await o.ev("document.getElementById('toast').textContent"))
            rapport([x["nom"] for x in await o.ev(LIGNES)] == ["Seed"], "ligne de Tom retiree")

            print("--- relecture seulement fenetre ouverte")
            n1 = await o.ev("window.__n"); await o.pg.wait_for_timeout(2200); n2 = await o.ev("window.__n")
            rapport(n2 - n1 >= 2, "ouverte : liste relue chaque seconde", (n1, n2))
            await o.ev("document.getElementById('presenceStatus').click()")
            rapport(await o.ev("document.getElementById('whoWin').hidden"), "second clic : fenetre fermee")
            n3 = await o.ev("window.__n"); await o.pg.wait_for_timeout(2500); n4 = await o.ev("window.__n")
            rapport(n4 == n3, "fermee : plus aucune relecture", (n3, n4))
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            for x in taches:
                x.cancel()
            await br.close()
            for pr in (ph, srv):
                pr.terminate()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"{h37.bad} échec(s)"))
sys.exit(1 if h37.bad else 0)
