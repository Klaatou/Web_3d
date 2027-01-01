#!/usr/bin/env python3
"""Tests 1.17.35 : mode demonstration (cle djDemo, option --dj-demo) : un visiteur a la fois aux commandes, tous voient ; un seul bouton par ecran et par musique.

 1. A ouvre la fenetre DJ : aux commandes ; sa scene se voit chez B ; B clique DJ : refuse, avec le nom de A ; ni moderation, ni micros, ni adresse de live, ni orateur pour A ;
 2. boutons : musique, ecran et live changent selon l'etat ; A ferme : la place est libre, B la prend ; A ne commande plus ;
 3. B part : libre ; inactif : un autre prend la place, sa fenetre se ferme ; plus rien pendant longtemps : lumieres, musique et radio comme le createur les a mises ;
 4. un vrai DJ passe devant ; serveur : commande d'un visiteur qui n'est pas aux commandes refusee, salon hors de la liste refuse, adresse de live refusee.
 Non teste : Windows, Edge. Lancer : python tests/dj_demo.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, subprocess, sys, threading, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
ZONES = [{"id": "poste", "label": "Poste", "x": 0, "y": 15, "z": -3, "radius": 30, "radio": [["Un", "a.wav"]]}, {"id": "fond", "label": "Fond", "music": "audio", "live": "direct", "x": 0, "y": 15, "z": -5, "radius": 30, "sync": "dj"},
         {"id": "p1", "label": "Projo", "light": True, "x": 0, "y": 19, "z": -5}]
SCENES = [{"name": "Rouge", "do": ["radio poste off", "light p1 color ff2020", "perm fond start"]}]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def son(p, s=30):
    with wave.open(str(p), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000); w.writeframes((b"\x00\x10" * 8 + b"\x00\xf0" * 8) * (s * 500))


async def main():
    import websockets
    from playwright.async_api import async_playwright
    s = tmp / "dd"; s.mkdir(); sol_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea"); x = s / "index.html"; t = x.read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert t.count(a) == 1; x.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    for d in ("audio", "direct"): (s / d).mkdir(); son(s / d / "m.wav"); (s / d / "playlist.json").write_text(json.dumps({"tracks": ["m.wav"], "durations": [30]}))
    son(s / "a.wav"); ps0 = (DIST / "presence_server.py").read_text(encoding="utf-8"); assert ps0.count("DEMO_LIBRE = 120 ") == ps0.count("DEMO_RAZ = 300 ") == 1
    court = tmp / "presence_court.py"; court.write_text(ps0.replace("DEMO_LIBRE = 120 ", "DEMO_LIBRE = 6 ").replace("DEMO_RAZ = 300 ", "DEMO_RAZ = 12 "), encoding="utf-8"); port = port_libre()   # delais raccourcis
    ps = subprocess.Popen([sys.executable, str(court), "--host", "127.0.0.1", "--port", str(port), "--identities", "", "--objects-dir", str(tmp / "po"), "--lang", "fr", "--max-per-ip", "50", "--dj-demo", "scene, autre"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp); vider(ps); attendre_port(port, ps, "presence_server"); u = f"ws://127.0.0.1:{port}"
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); c.update(presenceUrl=u, room="scene", chat=True, names=True)
    for nom, k in (("vis", {"djDemo": True}), ("chef", {"djDemo": True, "Creator": True}), ("hors", {"djDemo": True, "room": "ailleurs"})):
        (s / (nom + ".config.json")).write_text(json.dumps(dict(c, **k))); (s / (nom + ".zones.json")).write_text(json.dumps(ZONES)); (s / (nom + ".scenes.json")).write_text(json.dumps(SCENES)); (s / (nom + ".glb")).write_bytes((s / "reg.glb").read_bytes())
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom, pseudo):
            o = Onglet(br); await o.ouvrir(base + nom + "#pos=0,15,3,0&name=" + pseudo, init=None, viewer=False); await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model && window.__v.walking", timeout=60000); await o.pg.keyboard.press("Shift"); await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=20000); await o.pg.wait_for_timeout(1500); return o
        FEN = "[...document.querySelectorAll('.vcWin')].find(w => !w.hidden)"; fen = lambda o: o.ev("(() => { const w = %s; return w ? w.innerText : ''; })()" % FEN); toast = lambda o: o.ev("document.getElementById('toast').hidden ? '' : document.getElementById('toast').textContent")
        async def dj(o): await o.ev("document.getElementById('toast').hidden = true"); await o.ev("document.getElementById('djBtn').click()"); await o.pg.wait_for_timeout(1500)
        async def etat(o): return await o.ev("(() => { const v = window.__v; return [!!v.radioCutState('poste'), v.lightSetHas('p1'), !!v.syncState('fond', 'perm'), !!v.syncState('fond', 'live')]; })()")
        act = lambda o: o.ev("[...(%s || document.createElement('i')).querySelectorAll('[data-act]')].map(b => b.dataset.act).filter(a => /^(perm|live)/.test(a))" % FEN)
        async def clic(o, a): await o.ev("a => document.querySelector('[data-act=\"' + a + '\"]').click()", a); await o.pg.wait_for_timeout(1800)
        try:
            print("--- 1. un seul aux commandes"); A, B = await ouvre("vis", "Alice"), await ouvre("vis", "Bruno"); rapport(await B.ev("!document.getElementById('djBtn').hidden"), "bouton DJ pour tous"); await dj(A); T = await fen(A); rapport("aux commandes" in T and "Rouge" in T, "A ouvre : aux commandes", T[:160]); rapport(not any(m in T for m in ("Moi DJ", "Clé", "micros")) and await A.ev("document.getElementById('modBtn').hidden"), "ni cle, ni micros, ni moderation", T[:300])
            await dj(B); m = await toast(B); rapport(not await fen(B) and "Alice" in m, "B : refuse, avec le nom de A", m)
            await A.ev("[...document.querySelectorAll('.vcRow')].find(r => r.textContent.startsWith('Rouge')).querySelector('button').click()"); await A.pg.wait_for_timeout(3500); a, b = await etat(A), await etat(B); rapport(a == b == [True, True, True, False], "sa scene : A et B voient la meme chose", (a, b))
            await B.ev("window.__v.lightCmd('p1', 'off', ''), window.__v.radioCutCmd('poste', 'on', '')"); await B.pg.wait_for_timeout(700); rapport(await etat(A) == [True, True, True, False] and not await A.ev("window.__v.lightState('p1')"), "B n'est pas aux commandes : rien ne bouge")
            print("--- 2. boutons, fermeture"); rapport(await act(A) == ["live:start", "perm:fond"] and "Arrêter l'attente" in await fen(A), "musique en cours : un bouton, Arreter", await act(A)); await clic(A, "perm:fond"); rapport("Lancer l'attente" in await fen(A) and "Arrêter l'attente" not in await fen(A) and not (await etat(B))[2], "arretee : le meme bouton dit Lancer")
            await clic(A, "live:start"); rapport(await act(A) == ["live:pause", "live:stop", "perm:fond"] and (await etat(B))[3], "live lance : Pause et Arreter", await act(A)); await clic(A, "live:pause"); rapport("Reprendre" in await fen(A), "en pause : Reprendre"); await clic(A, "live:stop"); rapport(await act(A) == ["live:start", "perm:fond"], "arrete : Lancer", await act(A)); rapport(not await A.ev("[...%s.querySelectorAll('input')].some(i => /http/i.test(i.placeholder + i.title))" % FEN), "pas de champ d'adresse")
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(2500); await dj(B); rapport("aux commandes" in await fen(B) and (await etat(B))[1], "A ferme : B prend la place, les effets restent", await toast(B)); await dj(A); rapport(not await fen(A) and "Bruno" in await toast(A), "A attend son tour", await toast(A))
            print("--- 3. depart, inactivite"); await B.pg.wait_for_timeout(6500); await dj(A); rapport("aux commandes" in await fen(A) and not await fen(B) and "Alice" in await toast(B), "B inactif : A prend la place, la fenetre de B se ferme", await toast(B)); await A.ev("window.__v.radioCutCmd('poste', 'off', '')"); await A.pg.wait_for_timeout(600); rapport((await etat(B))[0], "A commande")
            await A.pg.wait_for_timeout(18000); a, b = await etat(A), await etat(B); rapport(a == b == [False, False, False, False] and not await fen(A), "longtemps sans rien : tout comme le createur l'a mis, place rendue", (a, b)); await dj(A); await A.pg.context.close(); await B.pg.wait_for_timeout(800); await dj(B); rapport("aux commandes" in await fen(B), "A part : la place est libre", await toast(B))
            print("--- 4. vrai DJ, serveur"); D = await ouvre("chef", "Chef"); await D.ev("window.__v.voiceDJ('')"); await B.pg.wait_for_timeout(1500); rapport(not await fen(B) and await B.ev("document.getElementById('djBtn').hidden"), "un vrai DJ : B n'a plus la fenetre"); await D.ev("window.__v.voiceDJOff('')"); H = await ouvre("hors", "Hugo"); rapport(await H.ev("window.__v.djDemo === null && window.__v.djSolo"), "salon hors de la liste : essai pour soi seul")
            async with websockets.connect(u) as w, websockets.connect(u) as v:
                async def dire(q, salon): await q.send(json.dumps({"t": "hello", "room": salon, "name": "Robot", "uid": salon[0] * 20, "spectator": False}))
                async def lire(q, d=1.0):
                    L = []
                    try:
                        while True: L.append(json.loads(await asyncio.wait_for(q.recv(), d)))
                    except asyncio.TimeoutError: return L
                await dire(w, "scene"); await dire(v, "prive"); l = await lire(w); k = await lire(v); rapport(any("djdemo" in m for m in l) and not any("djdemo" in m for m in k), "accueil : seulement dans les salons de la liste")
                await v.send(json.dumps({"t": "djdemo", "on": True})); await v.send(json.dumps({"t": "light", "zone": "p1", "op": "off", "key": ""})); k = await lire(v); rapport(not any(m["t"] == "djdemo" for m in k) and any(m["t"] == "lighterr" for m in k), "salon ordinaire : rien a prendre, commande refusee", [m["t"] for m in k])
                await w.send(json.dumps({"t": "djdemo", "on": True})); await w.send(json.dumps({"t": "sync", "zone": "fond", "list": "live", "op": "start", "key": "", "url": "https://exemple.invalid/x.mp3", "len": 10})); await w.send(json.dumps({"t": "speaker", "key": "", "mute": True})); l = await lire(w); rapport(any(m["t"] == "djdemo" and m["id"] for m in l) and any(m["t"] == "syncerr" and m["why"] == "url" for m in l) and not any(m["t"] == "speaker" and m.get("mute") for m in l), "aux commandes : adresse de live refusee, micros intouchables", [(m["t"], m.get("why")) for m in l])
            rapport(not (B.errs or D.errs or H.errs), "aucune erreur de page", (B.errs, D.errs, H.errs))
        finally:
            await br.close(); sv.shutdown(); ps.terminate()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
