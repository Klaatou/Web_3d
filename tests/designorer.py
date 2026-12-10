#!/usr/bin/env python3
"""Test 1.15.108 : retablir (ne plus ignorer) un visiteur ignore sans fenetre de message prive ouverte, vrai presence_server.py, vraie page, Chromium.

Avant : un visiteur ignore ne se retablissait que par /unignore (absent de l'aide H) ou par le panneau « Ignores » d'une fenetre de message prive, qui ne s'ouvre pas
quand le seul autre visiteur est l'ignore : un clic sur lui ne donnait qu'un message, et rien sans messages prives ; la fenetre « Visiteurs » le marquait « (ignore) » sans moyen de le retablir.
1. l'aide (H) donne /mp, /ignore et /unignore ;
2. clic sur le visiteur ignore : question « Tu ignores X. Ne plus l'ignorer ? » ; Non : toujours ignore ; Oui : retabli (liste du navigateur videe, message) ;
3. fenetre « Visiteurs » : ligne de l'ignore avec un bouton Retablir (Message cache) ; un clic le retablit, le bouton disparait, Message revient ;
4. serveur sans messages prives (--no-dm) : le clic sur un ignore pose quand meme la question et le retablit ; un clic sur un visiteur non ignore ne fait toujours rien ;
5. (1.15.109) reponses de /ignore et /unignore aussi dans le chat (ligne systeme), /unignore sans pseudo : mode d'emploi, message en haut visible 6 s ;
6. (1.15.109) chat ouvert hors ligne : ligne « Chat indisponible : hors ligne » (avant : erreur de page, viewer.onChat n'a pas de lecteur) ;
7. aucune erreur de page.
Non teste ici : Windows, Edge, ecran tactile. Lancer : python tests/designorer.py (apres python build.py)
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


async def client(url, nom, room):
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


TOAST = "document.getElementById('toast').textContent"
SYS = "[...document.querySelectorAll('#chatLog .sys')].map(e => e.textContent)"
ASK = "(() => { const b = document.getElementById('mpAsk'); return b ? b.textContent : null; })()"
IGN = "(() => { try { return JSON.parse(localStorage.getItem('web3d.ignore') || '[]').map(e => e[1]); } catch (e) { return null; } })()"
CLIC = "(n) => { const p = window.__viewer.getPresence().peers.find(x => x.name === n); window.__pc({ id: p.id, name: p.name, k: p.k }); }"
LIGNE = "(n) => { const r = [...document.querySelectorAll('#whoWin .whoRow')].find(x => x.querySelector('span').textContent.startsWith(n)); if (!r) return null; const b = r.querySelectorAll('button'); return { nom: r.querySelector('span').textContent, msg: !b[2].hidden, un: b[3] ? !b[3].hidden : null, unTxt: b[3] ? b[3].textContent : '' }; }"
RETABLIR = "(n) => { const r = [...document.querySelectorAll('#whoWin .whoRow')].find(x => x.querySelector('span').textContent.startsWith(n)); r.querySelectorAll('button')[3].click(); }"


async def commande(o, ligne):
    await o.ev("document.activeElement && document.activeElement.blur()")
    await o.pg.keyboard.press("Enter")
    await o.attendre("!document.getElementById('chatInput').hidden", 10)
    await o.pg.keyboard.type(ligne); await o.pg.keyboard.press("Enter"); await o.pg.wait_for_timeout(300)
    await o.pg.keyboard.press("Escape"); await o.pg.wait_for_timeout(100)


async def ignorer(o, nom):
    await commande(o, "/ignore " + nom)


def site_pour(nom, u, room):
    site = tmp / nom; site.mkdir()
    sol_glb(site / "sol.glb", demi=60.0)
    z = tmp / (nom + ".z.json")
    z.write_text(json.dumps([{"id": "default", "type": "spawn", "x": 0, "y": 5, "z": 0, "yaw": 0.0}]), encoding="utf-8")
    html(site / "sol.glb", "-o", site / "Ign.html", "--shared-shell", "--zones", z, "--no-sea", "--target", "0,0,0", "--presence-url", u, "--room", room, "--title", "Ile Test", "--chat")
    f = site / "index.html"; t = f.read_text(encoding="utf-8")
    a = "viewer.onPeerClick = p => {"
    if t.count(a) != 1:
        sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
    f.write_text(t.replace(a, "viewer.onPeerClick = window.__pc = p => {", 1), encoding="utf-8")   # __pc : le rappel du clic sur un visiteur (comme tests/mp_question.py)
    return site


async def main():
    from playwright.async_api import async_playwright
    ph, porth = lancer_presence()
    pn, portn = lancer_presence("--no-dm")
    u, un = f"ws://127.0.0.1:{porth}", f"ws://127.0.0.1:{portn}"
    srv, port = serveur(site_pour("a", u, "ign").parent)
    site_pour("b", un, "ignn")
    site_pour("c", "ws://127.0.0.1:9", "ignh")   # rien n'ecoute : presence hors ligne
    DANA = "try { localStorage.setItem('glb2html_name', 'Dana'); } catch (e) {}"
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        taches = []
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{port}/a/index.html?region=Ign#spawn=default", init=STUB + DANA)
            await o.attendre("window.__viewer.walking && window.__viewer.getPresence().state === 'online'", 40)
            await o.pg.wait_for_timeout(600)
            b = (await o.gw())["pos"]
            tom, _ = await client(u, "Tom", "ign"); taches.append(asyncio.create_task(vider_ws(tom)))
            await tom.send(json.dumps({"t": "pos", "p": [b[0] + 10, b[1], b[2]], "yaw": 0}))
            await o.attendre("window.__viewer.getPresence().peers.some(p => p.name === 'Tom')", 10)

            print("--- aide (H)")
            aide = await o.ev("document.getElementById('helpBody').textContent")
            rapport(all(c in aide for c in ("/mp", "/ignore", "/unignore")), "l'aide donne /mp, /ignore et /unignore", aide[-300:])

            print("--- reponses des commandes dans le chat (1.15.109)")
            await commande(o, "/ignore Tom")
            s = await o.ev(SYS)
            rapport(any(x.startswith("Tom est ignoré") for x in s), "/ignore Tom : confirmation dans le chat", s[-3:])
            await commande(o, "/unignore")
            rapport((await o.ev(SYS))[-1] == "Usage : /unignore pseudo (ou tous)", "/unignore sans pseudo : mode d'emploi dans le chat", (await o.ev(SYS))[-1:])
            await commande(o, "/unignore Tom")
            rapport((await o.ev(SYS))[-1] == "Tom n'est plus ignoré" and await o.ev(IGN) == [], "/unignore Tom : confirmation dans le chat", (await o.ev(SYS))[-1:])
            rapport(await o.ev(TOAST) == "Tom n'est plus ignoré" and not await o.ev("document.getElementById('toast').hidden"), "et toujours le message en haut")
            await o.pg.wait_for_timeout(5000)
            rapport(not await o.ev("document.getElementById('toast').hidden"), "message en haut encore visible apres 5 s")
            await o.pg.wait_for_timeout(1500)
            rapport(await o.ev("document.getElementById('toast').hidden"), "message en haut cache apres 6 s")
            await commande(o, "/unignore Zoe")
            rapport((await o.ev(SYS))[-1] == "Aucun visiteur nommé « Zoe » en ligne", "/unignore d'un inconnu : reponse dans le chat", (await o.ev(SYS))[-1:])

            print("--- clic sur le visiteur ignore (le seul autre visiteur)")
            await ignorer(o, "Tom")
            rapport(await o.ev(IGN) == ["Tom"], "/ignore Tom : Tom ignore", await o.ev(IGN))
            rapport(not await o.ev("[...document.querySelectorAll('.mpWin:not(.vcWin)')].some(w => !w.hidden)"), "aucune fenetre de message prive ouverte")
            await o.ev(CLIC, "Tom"); await o.pg.wait_for_timeout(200)
            q = await o.ev(ASK)
            rapport(q is not None and "Tom" in q and "ignore" in q and "message priv" not in q, "clic sur Tom : question pour ne plus l'ignorer", q)
            await o.ev("document.querySelectorAll('#mpAsk button')[1].click()"); await o.pg.wait_for_timeout(150)
            rapport(await o.ev(ASK) is None and await o.ev(IGN) == ["Tom"], "Non : question fermee, Tom toujours ignore", await o.ev(IGN))
            await o.ev(CLIC, "Tom"); await o.pg.wait_for_timeout(200)
            await o.ev("document.querySelectorAll('#mpAsk button')[0].click()"); await o.pg.wait_for_timeout(200)
            rapport(await o.ev(IGN) == [], "Oui : Tom n'est plus ignore", await o.ev(IGN))
            rapport(await o.ev(TOAST) == "Tom n'est plus ignoré", "message : Tom n'est plus ignore", await o.ev(TOAST))
            await o.ev(CLIC, "Tom"); await o.pg.wait_for_timeout(200)
            q = await o.ev(ASK)
            rapport(q is not None and "message priv" in q, "Tom retabli : le clic propose de nouveau un message prive", q)
            await o.ev("document.querySelectorAll('#mpAsk button')[1].click()")

            print("--- fenetre Visiteurs")
            await ignorer(o, "Tom")
            await o.ev("document.getElementById('presenceStatus').click()"); await o.pg.wait_for_timeout(1300)
            L = await o.ev(LIGNE, "Tom")
            rapport(L is not None and "(ignoré)" in L["nom"] and L["un"] is True and not L["msg"] and L["unTxt"] == "Rétablir", "ligne de Tom : (ignore), bouton Retablir, pas de Message", L)
            await o.ev(RETABLIR, "Tom"); await o.pg.wait_for_timeout(300)
            L = await o.ev(LIGNE, "Tom")
            rapport(await o.ev(IGN) == [] and L is not None and "(ignoré)" not in L["nom"] and L["un"] is False and L["msg"], "Retablir : Tom n'est plus ignore, Message revient, Retablir disparait", (await o.ev(IGN), L))
            rapport(await o.ev(TOAST) == "Tom n'est plus ignoré", "message : Tom n'est plus ignore (fenetre Visiteurs)", await o.ev(TOAST))
            rapport(not o.errs, "aucune erreur de page", o.errs)
            await o.ctx.close()

            print("--- serveur sans messages prives (--no-dm)")
            n = await Onglet(br).ouvrir(f"http://127.0.0.1:{port}/b/index.html?region=Ign#spawn=default", init=STUB + DANA)
            await n.attendre("window.__viewer.walking && window.__viewer.getPresence().state === 'online'", 40)
            await n.pg.wait_for_timeout(600)
            rapport(not await n.ev("window.__viewer.dmOK"), "serveur sans messages prives")
            b = (await n.gw())["pos"]
            tim, _ = await client(un, "Tim", "ignn"); lea, _ = await client(un, "Lea", "ignn")
            taches += [asyncio.create_task(vider_ws(tim)), asyncio.create_task(vider_ws(lea))]
            await tim.send(json.dumps({"t": "pos", "p": [b[0] + 10, b[1], b[2]], "yaw": 0}))
            await lea.send(json.dumps({"t": "pos", "p": [b[0] - 10, b[1], b[2]], "yaw": 0}))
            await n.attendre("window.__viewer.getPresence().peers.filter(p => p.name === 'Tim' || p.name === 'Lea').length === 2", 10)
            await ignorer(n, "Tim")
            rapport(await n.ev(IGN) == ["Tim"], "/ignore Tim sans messages prives : Tim ignore", await n.ev(IGN))
            await n.ev(CLIC, "Lea"); await n.pg.wait_for_timeout(200)
            rapport(await n.ev(ASK) is None, "clic sur Lea (non ignoree) : rien, comme avant (pas de messages prives)", await n.ev(ASK))
            await n.ev(CLIC, "Tim"); await n.pg.wait_for_timeout(200)
            q = await n.ev(ASK)
            rapport(q is not None and "Tim" in q and "ignore" in q, "clic sur Tim (ignore) : question pour ne plus l'ignorer", q)
            if q is not None:
                await n.ev("document.querySelectorAll('#mpAsk button')[0].click()"); await n.pg.wait_for_timeout(200)
            rapport(await n.ev(IGN) == [], "Oui : Tim n'est plus ignore", await n.ev(IGN))
            rapport(not n.errs, "aucune erreur de page (sans messages prives)", n.errs)
            await n.ctx.close()

            print("--- chat ouvert hors ligne (1.15.109)")
            h = await Onglet(br).ouvrir(f"http://127.0.0.1:{port}/c/index.html?region=Ign#spawn=default", init=STUB + DANA)
            await h.attendre("window.__viewer.walking", 40)
            await h.pg.wait_for_timeout(500)
            rapport(await h.ev("window.__viewer.getPresence().state") != "online", "presence hors ligne", await h.ev("window.__viewer.getPresence().state"))
            await h.ev("document.activeElement && document.activeElement.blur()")
            await h.pg.keyboard.press("Enter"); await h.pg.wait_for_timeout(300)
            rapport("Chat indisponible : hors ligne" in await h.ev(SYS), "Entree hors ligne : ligne « Chat indisponible : hors ligne »", await h.ev(SYS))
            rapport(not h.errs, "aucune erreur de page (hors ligne)", h.errs)
        finally:
            for x in taches:
                x.cancel()
            await br.close()
            for pr in (ph, pn, srv):
                pr.terminate()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"{h37.bad} échec(s)"))
sys.exit(1 if h37.bad else 0)
