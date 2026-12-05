#!/usr/bin/env python3
"""Tests 1.14.23 : heure des messages du chat (bulle au survol, bouton « Heures ») et poignee d'agrandissement. Vrai presence_server.py, vraie page.

1. chaque ligne porte l'heure du serveur (data-h) et la date complete en bulle ; le texte de la ligne ne change pas ;
2. le bouton « Heures » affiche l'heure devant les lignes (::before), est memorise, et la page rechargee le retrouve ;
3. la poignee agrandit le bloc (largeur et hauteur du journal), la taille est memorisee ; double-clic : taille d'origine (le test attend la fin du calque #fade avant de saisir la poignee : lot 1.15.2).
Non teste ici : ecran tactile (poignee cachee), Windows. Lancer : python tests/chat_heures.py (apres python build.py)
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


async def client(url, nom, room="hr"):
    import websockets.asyncio.client
    ws = await websockets.asyncio.client.connect(url)
    await ws.send(json.dumps({"t": "hello", "room": room, "name": nom, "uid": (nom * 8)[:24].encode().hex()[:24], "spectator": False}))
    json.loads(await asyncio.wait_for(ws.recv(), 5))
    return ws


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(site / "sol.glb")
    (tmp / "z.json").write_text(json.dumps([{"id": "default", "type": "spawn", "x": 0, "y": 15, "z": 0, "yaw": 0.0}]), encoding="utf-8")
    ph, porth = lancer_presence("--chat-burst", "100000", "--chat-gap", "0")
    uh = f"ws://127.0.0.1:{porth}"
    html(site / "sol.glb", "-o", site / "Hr.html", "--shared-shell", "--zones", tmp / "z.json", "--no-sea", "--target", "0,0,0", "--presence-url", uh, "--room", "hr", "--title", "Ile Test", "--chat", *vend)
    seed = await client(uh, "Seed")
    srv, port = serveur(site)
    base_url = f"http://127.0.0.1:{port}/index.html?region=Hr#spawn=default"
    DANA = "try { localStorage.setItem('glb2html_name', 'Dana'); } catch (e) {}"
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        try:
            o = await Onglet(br).ouvrir(base_url, init=STUB + DANA)
            await o.attendre("window.__viewer && window.__viewer.walking && window.__viewer.getPresence().state === 'online'", 40)
            await seed.send(json.dumps({"t": "chat", "text": "bonjour Dana"})); await asyncio.sleep(0.5)
            await o.attendre("document.querySelectorAll('#chatLog div[data-h]').length > 0", 10)
            L = "document.querySelector('#chatLog div:not(.sys)')"
            r = await o.ev(f"(() => {{ const e = {L}; return {{ h: e.dataset.h, titre: e.title, texte: e.textContent, avant: getComputedStyle(e, '::before').content }}; }})()")
            rapport(bool(__import__("re").fullmatch(r"\d\d:\d\d", r["h"])) and bool(__import__("re").fullmatch(r"\d\d/\d\d/\d{4} \d\d:\d\d:\d\d", r["titre"])) and r["texte"].endswith("Seed : bonjour Dana"),
                    "chaque ligne : heure du serveur (HH:MM), date complete en bulle, texte inchange", r)
            rapport(r["avant"] in ("none", "normal", '""'), "par defaut l'heure n'est pas affichee", r["avant"])
            await o.ev("document.getElementById('chatTs').click()")
            a = await o.ev(f"[getComputedStyle({L}, '::before').content, document.getElementById('chatTs').getAttribute('aria-pressed'), localStorage.getItem('web3d.chat.ts')]")
            rapport(a[0].strip('"') .strip() == r["h"] and a[1] == "true" and a[2] == "1", "bouton Heures : l'heure s'affiche devant la ligne, memorise", a)
            await o.pg.reload(); await o.attendre("window.__viewer && window.__viewer.walking && window.__viewer.getPresence().state === 'online'", 40)
            b = await o.ev("[document.getElementById('chatLog').classList.contains('ts'), document.getElementById('chatTs').getAttribute('aria-pressed')]")
            rapport(b == [True, "true"], "apres rechargement le bouton Heures est reste enfonce", b)
            # poignee
            await o.attendre("!document.getElementById('chat').hidden", 10)
            await o.attendre("!document.getElementById('fade').classList.contains('on')", 15)   # le calque noir #fade (plein ecran) attrape la souris tant qu'il est pose
            await o.ev("document.getElementById('chatLog').classList.add('open'); document.getElementById('chatInput').hidden = false")
            g0 = await o.ev("(() => { const r = document.getElementById('chat').getBoundingClientRect(), g = document.getElementById('chatGrip').getBoundingClientRect(); return { w: r.width, gx: g.x + g.width / 2, gy: g.y + g.height / 2, h: document.getElementById('chatLog').getBoundingClientRect().height }; })()")
            await o.pg.mouse.move(g0["gx"], g0["gy"]); await o.pg.mouse.down(); await o.pg.mouse.move(g0["gx"] - 120, g0["gy"] - 60, steps=5); await o.pg.mouse.up()
            g1 = await o.ev("[document.getElementById('chat').getBoundingClientRect().width, document.getElementById('chatLog').getBoundingClientRect().height, localStorage.getItem('web3d.chat.size')]")
            rapport(g1[0] > g0["w"] + 100 and g1[2] is not None, "poignee : le bloc s'elargit vers la gauche, taille memorisee", [g0, g1])
            await o.pg.reload(); await o.attendre("window.__viewer && window.__viewer.walking && window.__viewer.getPresence().state === 'online'", 40)
            await o.attendre("!document.getElementById('chat').hidden", 10)
            w2 = await o.ev("document.getElementById('chat').getBoundingClientRect().width")
            rapport(abs(w2 - g1[0]) < 2, "la taille est retrouvee apres rechargement", [w2, g1[0]])
            await o.ev("document.getElementById('chatGrip').dispatchEvent(new MouseEvent('dblclick', { bubbles: true }))")
            w3 = await o.ev("[document.getElementById('chat').getBoundingClientRect().width, localStorage.getItem('web3d.chat.size')]")
            rapport(abs(w3[0] - g0["w"]) < 2 and w3[1] is None, "double-clic : taille d'origine", [w3, g0["w"]])
            rapport(not o.errs, "aucune erreur JavaScript", o.errs[:2])
        finally:
            srv.terminate()
            await br.close()
    await seed.close(); ph.terminate()
    print("\nRESULTAT : " + ("tout est passe" if not h37.bad else f"{h37.bad} echec(s)"))
    sys.exit(1 if h37.bad else 0)

asyncio.run(main())
