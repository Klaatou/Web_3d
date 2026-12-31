#!/usr/bin/env python3
"""Tests 1.16.96 : le guide IA (Orbia) dans une region : sa cle, sa sphere, ses comptes. Le programme qui le fait parler vient au lot suivant : ici, une fausse Orbia.

 1. serveur : refus (sans --guide-key, mauvaise cle, region vide), entree, nom impose ; compte nulle part (rooms, visitors, limite par adresse, limite par salon, journal des visites) ; ne peut que bouger et parler ;
    son nom refuse aux visiteurs, suffixe compris ; un seul par salon ; region videe : il s'en va et les modifications passageres sont oubliees ;
 2. page : sphere doree a hauteur de tete, nom suivi de « (IA) », nombre de visiteurs inchange, ni message ni son d'arrivee, chat, liste des visiteurs, message prive, absent des listes de la voix et du DJ.
Non teste : Windows, Edge, telephone.   Lancer : python tests/guide_ia.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler
from glbfab import B, cube, CUBE_IDX

CLE = "cle-de-test-orbia"
dort = lambda v, n: v.pg.wait_for_timeout(n)


async def b_glb(p):
    b = B(); b.j["materials"] = [{"name": "peau", "pbrMetallicRoughness": {"metallicFactor": 1, "roughnessFactor": 0.2, "baseColorFactor": [0.1, 0.3, 1, 1]}}]; b.noeud("boule", b.mesh(cube(3, 4, 5, 2, 2, 2), CUBE_IDX, mat=0), t=(1, 0, 0)); p.parent.mkdir(exist_ok=True); b.ecrire(str(p))


async def main():
    import websockets
    from playwright.async_api import async_playwright
    async def ouvre(port, n, room="tg", **k):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps(dict({"t": "hello", "room": room, "name": n, "uid": n[0].lower() * 20}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.4):
        r = []
        try:
            while True:
                r.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return r
    async def comptes(port):
        ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps({"t": "rooms"})); r = json.loads(await ws.recv()); await ws.close(); return r["rooms"], r["visitors"]
    dit = lambda ws, **m: ws.send(json.dumps(m)); obj = dict(t="obj", ref="banc", p=[1, 2, 3], q=[0, 0, 0, 1])
    print("--- 1. serveur"); pres, port = lancer_presence("--max-per-ip", "50"); a, _ = await ouvre(port, "Ada"); g, w = await ouvre(port, "x", guide=CLE); rapport(w == {"t": "guideerr", "why": "off"}, "serveur sans --guide-key : refus", w)
    b, w = await ouvre(port, "Orbia"); rapport(w["name"] == "Orbia", "et le nom reste libre", w["name"]); await a.close(); await b.close(); pres.kill(); pres.wait()
    vis = tmp / "visites.jsonl"; pres, port = lancer_presence("--max-per-ip", "3", "--max-per-room", "2", "--guide-key", CLE, "--visits", str(vis))
    g, w = await ouvre(port, "x", guide=CLE); rapport(w["t"] == "guideerr" and w["why"] == "empty", "region vide : il ne vient pas", w)
    a, wa = await ouvre(port, "Ada"); g, w = await ouvre(port, "x", guide="fausse-cle"); rapport(w["t"] == "guideerr" and w["why"] == "key", "mauvaise cle", w); g, w = await ouvre(port, "Pirate", guide=CLE, creator=True, noEdit=True); j = [m for m in await lire(a) if m["t"] == "join"]
    rapport(w["t"] == "welcome" and w["name"] == "Orbia" and len(w["peers"]) == 1 and len(j) == 1 and j[0]["guide"] == 1 and j[0]["name"] == "Orbia", "il entre ; nom impose, signale comme guide", (w.get("name"), j)); rapport(await comptes(port) == ({"tg": 1}, {"tg": 1}), "compte nulle part", await comptes(port))
    b, wb = await ouvre(port, "Bob"); c, wc = await ouvre(port, "Cid"); rapport(wb["t"] == "welcome" and [p.get("guide") for p in wb["peers"]] == [None, 1] and wc["t"] == "full", "il ne prend la place de personne ; un arrivant le voit", (wb.get("peers"), wc)); await c.close()
    c, wc = await ouvre(port, "Orbia", room="r2"); d, wd = "", ""; await dit(c, t="name", name="Orbia (IA)"); await asyncio.sleep(0.3); n = [m.get("name") for m in await lire(c) if m["t"] in ("you", "name")]; rapport(wc["name"].startswith("Visiteur#") and all(x.startswith("Visiteur#") for x in n), "son nom est refuse aux visiteurs, meme avec (IA)", (wc["name"], n)); await c.close()
    await lire(a); await lire(b)
    for m in (obj, dict(t="objdel", ref="banc", **{"del": True}), dict(t="objtake", ref="banc"), dict(t="door", k="p", open=True), dict(t="name", name="Dieu"), dict(t="creator", creator=True), dict(t="dj", key="", cr=True, to=1), dict(t="role", walker=False), dict(t="veropen"), dict(t="impget", ref="x")):
        await dit(g, **m); await asyncio.sleep(0.05)
    r = await lire(a); rapport(r == [], "aucun pouvoir : objets, portes, nom, DJ, versions", r)
    await dit(g, t="pos", p=[1, 2, 3], yaw=0.5); await dit(g, t="chat", text="Bonjour"); await dit(g, t="dm", to=wa["id"], text="en prive"); r = [(m["t"], m.get("text")) for m in await lire(a)]; rapport(r == [("pos", None), ("chat", "Bonjour"), ("dm", "en prive")], "il bouge et il parle", r)
    await dit(b, **obj); await asyncio.sleep(0.2); g2, w = await ouvre(port, "x", guide=CLE); await asyncio.sleep(0.3); r = await lire(g); rapport(w["t"] == "welcome" and g.close_code is not None, "un seul par salon : le nouveau remplace l'ancien", w["t"])
    await a.close(); await b.close(); await asyncio.sleep(0.6); await lire(g2); rapport(g2.close_code is not None and await comptes(port) == ({}, {}), "plus personne : il s'en va", g2.close_code)
    a, wa = await ouvre(port, "Ada"); rapport(wa["objs"] == {} and wa["peers"] == [], "et les modifications passageres sont oubliees", wa["objs"]); await a.close(); await asyncio.sleep(0.3)
    v = [json.loads(x) for x in vis.read_text(encoding="utf-8").splitlines()]; rapport(len(v) == 4, "journal des visites : les visiteurs seulement", v); pres.kill(); pres.wait()
    r = subprocess.run([sys.executable, str(DIST / "presence_server.py"), "--guide-key", "court"], capture_output=True, stdin=subprocess.DEVNULL, timeout=20); rapport(r.returncode == 2, "cle trop courte : refus de demarrer", r.stderr[-200:])

    print("--- 2. page"); pres, port = lancer_presence("--max-per-ip", "50", "--guide-key", CLE); s = tmp / "guide"; s.mkdir(); A.region(s / "reg.glb"); k = "const viewer = createViewer("
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "gp", "--no-sea"); f = s / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, url, False); w = await Page().ouvrir(br, url, False); await dort(v, 1500); q = await v.ev("window.__v.getWalk().pos"); yaw = await v.ev("window.__v.getWalk().yaw"); n0 = await v.ev("document.querySelector('.whoLink').textContent")
            g, wg = await ouvre(port, "x", room="gp", guide=CLE); import math
            await dit(g, t="pos", p=[q[0] - math.sin(yaw) * 2.4 + math.cos(yaw) * 1.4, q[1], q[2] - math.cos(yaw) * 2.4 - math.sin(yaw) * 1.4], yaw=yaw + math.pi); await dort(v, 1200); n1 = await v.ev("document.querySelector('.whoLink').textContent"); t = await v.ev("document.body.innerText")
            i = await v.ev("window.__v.getPresence().peers.filter(p => p.guide).map(p => [p.name, p.visible])"); rapport(n0 == n1 and "2" in n1 and i == [["Orbia", True]] and "Orbia" not in t, "nombre de visiteurs inchange, arrivee sans bruit", (n0, n1, i))
            r = await v.ev("""(() => { const o = []; window.__v.scene.traverse(x => { if (x.geometry && x.geometry.type === 'TorusGeometry' && x.geometry.parameters.radius === 0.31) o.push(x); }); const y = o[0].getWorldPosition(window.__v.camera.position.clone()).y; return [o.length, Math.round((y - window.__v.camera.position.y) * 100) / 100, o[0].material.color.getHexString()]; })()"""); rapport(r[0] == 1 and abs(r[1]) < 0.35 and r[2] == "ffc93c", "sphere doree et son anneau, a hauteur des yeux", r)
            # 1.17.5 : avatars/orbia.glb sur le site : la boule du site remplace la sphere doree, chez celui qui la recoit
            await b_glb(s / "avatars" / "orbia.glb"); y = await Page().ouvrir(br, url, False); await y.pg.wait_for_function("window.__v.getPresence().peers.some(p => p.guide)", timeout=20000); await dort(y, 1500)
            BOULE = """(() => { let g = null, n = 0; window.__v.scene.traverse(x => { if (x.isMesh && x.material.userData && x.material.userData.guide) { g = x; n++; } }); if (!g) return null; let s = g; while (s.parent && !s.parent.children.some(c => c.geometry && c.geometry.type === 'TorusGeometry')) s = s.parent;
              const p = g.geometry.attributes.position, V = s.position.clone(), lo = [9e9, 9e9, 9e9], hi = [-9e9, -9e9, -9e9]; s.updateWorldMatrix(true, true); const R = s.rotation.clone(); s.rotation.set(0, 0, 0); s.updateWorldMatrix(true, true); for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i).applyMatrix4(g.matrixWorld).toArray().forEach((q, k) => { lo[k] = Math.min(lo[k], q); hi[k] = Math.max(hi[k], q); }); } s.rotation.copy(R);
              return { n, t: hi.map((h, k) => Math.round((h - lo[k]) * 100) / 100), y: s.position.y, r: [R.x, R.y], env: !!g.material.envMap, e: g.material.emissiveIntensity, dorees: s.parent.children.filter(c => c.geometry && c.geometry.type === 'SphereGeometry').length }; })()"""
            o = await y.ev(BOULE); rapport(o and o["n"] == 1 and max(o["t"]) == 0.4 and abs(o["y"] - 1.5) < 1e-6 and o["dorees"] == 0 and o["env"], "avatars/orbia.glb : la boule du site remplace la sphere, ramenee a 40 cm, avec ses reflets meme si le reglage est a 0", o)
            await y.ev("(() => { const P = performance.now.bind(performance); window.__dec = 0; performance.now = () => P() + window.__dec; })()"); S = []
            for k in range(14):
                await y.ev("window.__dec += 4000"); await dort(y, 260); x = await y.ev(BOULE); S.append(x["r"] if x else [0, 0])
            sens = lambda c: {(S[i + 1][c] > S[i][c]) for i in range(13) if S[i + 1][c] != S[i][c]}
            rapport(sens(0) == sens(1) == {True, False}, "elle tourne sur deux axes, dans un sens puis dans l'autre", S); z = [e for e in y.o.errs if "404" not in e and "WebSocket" not in e]; rapport(not z, "aucune erreur avec la boule", z[:3]); await y.pg.close(); await dort(v, 500)
            if os.environ.get("CAPTURE"):
                await v.pg.screenshot(path=os.environ["CAPTURE"])
            await dit(g, t="chat", text="Je suis Orbia."); await dort(v, 700); t = await v.ev("document.getElementById('chat').textContent"); rapport("Orbia (IA)" in t and "Je suis Orbia." in t, "chat : nom suivi de (IA)", t[-200:])
            await v.ev("document.querySelector('.whoLink').click()"); await dort(v, 600); t = await v.ev("document.body.textContent.includes('Orbia (IA)')"); l = await v.ev("window.__v.peerList().map(p => p.name).sort()"); rapport(t and "Orbia (IA)" in l and len(l) == 2, "liste des visiteurs : montree, pour la rejoindre ou lui ecrire", l)
            await lire(g); me = await v.ev("window.__v.getPresence().id"); await dit(g, t="dm", to=me, text="Bonjour en prive"); await dort(v, 600); t = await v.ev("document.body.textContent.includes('Bonjour en prive')"); await v.ev("document.querySelectorAll('.whoLink')[0].click()"); l = await v.ev("document.body.innerText"); rapport(t and "Orbia (IA)" in l, "message prive, lui aussi au nom d'Orbia (IA)", l[-300:])
            for mode in ("walk",):
                await v.pg.keyboard.down("ArrowUp"); await dort(v, 500); await v.pg.keyboard.up("ArrowUp"); await dit(g, t="pos", p=[q[0], q[1] + 3, q[2] - 5], yaw=0); await dort(v, 900)
            z = await v.ev("window.__v.getPresence().peers.find(p => p.guide).pos"); rapport(abs(z[1] - q[1] - 3) < 0.2, "elle vole", z)
            await v.pg.close(); await w.pg.close(); await asyncio.sleep(1.5); await lire(g); rapport(g.close_code is not None, "region videe : elle s'en va", g.close_code)
            faux = [x for x in v.o.errs + w.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
        finally:
            await br.close(); pres.kill(); sv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
