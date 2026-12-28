#!/usr/bin/env python3
"""Tests 1.16.71 : avatars personnels vus par les autres visiteurs.

 1. serveur : envoi en morceaux, annonce, demande, spectateur, arrivee tardive, refus (trop lourd, pas un GLB, morceaux dans le desordre), retour a une forme simple, oubli au depart, --avatar-max-mb 0, vol (fly) relaye ;
 2. pages : l'autre voit l'avatar, sa marche, son vol, sa pose assise ; fichier allege (animations inutiles et expressions retirees) ; reglage tous / proches / aucun ; visiteur ignore ; arrivee tardive ;
    retour a la forme simple ; serveur trop ancien ou qui refuse : message au visiteur.
AVATAR_GLB=FICHIER (facultatif) : la partie 2 avec un vrai fichier. Non teste : Windows, Edge, reseau lent, avatar tres lourd.
Lancer : python tests/avatars_partages.py (apres python build.py)"""
import asyncio, base64, functools, http.server, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_createur import Handler
from asseoir import Page, region, assieds
from avatar_perso import bonhomme

CORPS = """(() => { const v = window.__v, l = []; for (const g of v.scene.children) if (g.userData.bodyG && g.userData.bodyG !== v.monCorps) { const b = g.userData.bodyG, I = b.userData.glb, r = { glb: !!I, av: g.userData.av, fly: !!g.userData.fly, sit: !!g.userData.sit, pen: b.rotation.x, vis: g.visible };
  if (I) { const o = b.getObjectByName(I.A.os.tibiaL.name), c = b.getObjectByName(I.A.os.cuisseL.name), V = b.position.constructor, d = o.getWorldPosition(new V()).sub(c.getWorldPosition(new V())); r.d = [Math.hypot(d.x, d.z), d.y]; r.w = Object.fromEntries(Object.entries(I.ac).map(([k, a]) => [k, a.getEffectiveWeight()])); r.anims = I.A.info.anims; r.size = I.A.info.size; r.haut = I.A.info.haut; }
  l.push(r); } return l; })()"""


async def serveur():
    import websockets
    print("--- 1. serveur"); pr, port = lancer_presence("--max-per-ip", "50", "--avatar-max-mb", "0.2"); url = f"ws://127.0.0.1:{port}"
    async def raw(nom, **k):
        ws = await websockets.connect(url); await ws.send(json.dumps(dict({"t": "hello", "room": "avs", "name": nom, "uid": nom * 8}, **k))); return ws, json.loads(await ws.recv())
    async def lire(ws, t=0.5):
        out = []
        try:
            while True:
                out.append(json.loads(await asyncio.wait_for(ws.recv(), t)))
        except Exception:
            return out
    async def envoie(ws, data, ordre=None, **k):
        n = -(-len(data) // 40000)
        for i in ordre or range(n):
            await ws.send(json.dumps(dict({"t": "avup", "tour": 1, "size": len(data), "i": i, "n": n, "d": base64.b64encode(data[i * 40000:(i + 1) * 40000]).decode()}, **k)))
    try:
        data = b"glTF" + os.urandom(99996); a, ma = await raw("Anna"); b, _ = await raw("Bern"); s, _ = await raw("Spec", spectator=True); await lire(a, 0.2)
        rapport(ma.get("avmax") == 0.2, "la page apprend la taille permise", ma.get("avmax"))
        await envoie(a, data); r = [m for m in await lire(b) if m["t"] == "avglb"]; ok = [m for m in await lire(a) if m["t"] == "avok"]; await lire(s, 0.2)
        rapport(len(r) == 1 and r[0]["id"] == ma["id"] and r[0]["glb"]["size"] == 100000 and r[0]["glb"]["tour"] == 1 and ok, "avatar complet : annonce aux autres, confirme a son auteur", (r, ok))
        for ws, nom in ((b, "promeneur"), (s, "spectateur")):
            await ws.send(json.dumps({"t": "avget", "id": ma["id"]})); m = [x for x in await lire(ws) if x["t"] == "avdata"]
            rapport(b"".join(base64.b64decode(x["d"]) for x in m) == data and [x["i"] for x in m] == list(range(len(m))), nom + " : le fichier demande arrive entier, dans l'ordre", len(m))
        c, mc = await raw("Carl"); rapport([q.get("glb", {}).get("size") for q in mc["peers"] if q["name"] == "Anna"] == [100000], "arrivee tardive : l'avatar est annonce", mc["peers"])
        await a.send(json.dumps({"t": "pos", "p": [1, 2, 3], "yaw": 0, "fly": True})); m = [x for x in await lire(b) if x["t"] == "pos"]; await asyncio.sleep(0.1); await a.send(json.dumps({"t": "pos", "p": [1, 2, 3], "yaw": 0, "sit": True, "fly": True})); m2 = [x for x in await lire(b) if x["t"] == "pos"]
        rapport(m and m[0].get("fly") is True and m2 and "fly" not in m2[0], "vol relaye, jamais assis et en vol", (m, m2))
        await envoie(a, data[:90000], ordre=[0, 2, 1]); rapport(not [x for x in await lire(b) if x["t"] == "avglb"], "morceaux dans le desordre : rien")
        await envoie(a, b"nope" + data[4:]); e = [x for x in await lire(a) if x["t"] == "averr"]; r = [x for x in await lire(b) if x["t"] == "avglb"]; rapport(e and e[0]["why"] == "bad" and r and "glb" not in r[0], "pas un GLB : refuse, l'ancien avatar est retire", (e, r))
        await b.send(json.dumps({"t": "avget", "id": ma["id"]})); m = [x for x in await lire(b) if x["t"] == "avdata"]; rapport(m == [{"t": "avdata", "id": ma["id"], "n": 0}], "demande d'un avatar retire : reponse vide", m)
        await envoie(a, data * 3); e = [x for x in await lire(a) if x["t"] == "averr"]; rapport(e and e[0]["why"] == "size" and e[0]["max"] == 0.2, "trop lourd : refuse", e)
        await envoie(a, data); await lire(b); await a.send(json.dumps({"t": "avoff"})); r = [x for x in await lire(b) if x["t"] == "avglb"]; rapport(len(r) == 1 and "glb" not in r[0], "retour a une forme simple : annonce", r)
        await asyncio.sleep(0.5); await envoie(a, data); await lire(b); await a.close(); await lire(b); await b.send(json.dumps({"t": "avget", "id": ma["id"]})); m = [x for x in await lire(b) if x["t"] == "avdata"]; rapport(m and m[0]["n"] == 0, "parti : avatar oublie", m)
        for ws in (b, s, c):
            await ws.close()
        d = [f for _, _, fs in os.walk(tmp) for f in fs if f.endswith(".glb")]; rapport(not d, "rien n'est ecrit sur le disque", d)
    finally:
        pr.kill()


def charge(data):
    """ajoute a un GLB de test : une animation inutile et des expressions (cibles de deformation)"""
    n = struct.unpack("<I", data[12:16])[0]; J = json.loads(data[20:20 + n]); B = data[28 + n:]; nb = J["accessors"][0]["count"]
    J["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": nb * 12}); J["accessors"].append({"bufferView": len(J["bufferViews"]) - 1, "componentType": 5126, "type": "VEC3", "count": nb, "min": [0, 0, 0], "max": [0, 0, 0]}); B += b"\0" * nb * 12
    J["meshes"][0]["primitives"][0]["targets"] = [{"POSITION": len(J["accessors"]) - 1}] * 3; J["animations"].append(dict(J["animations"][0], name="Danse")); J["buffers"][0]["byteLength"] = len(B)
    js = json.dumps(J).encode(); js += b" " * (-len(js) % 4); return struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(B)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(B), b"BIN\0") + B


async def pages(br, site, url, fichier, reel):
    print("--- 2. pages")
    async def ouvre():
        v = Page(); await v.ouvrir(br, url, False); return v
    async def attend(v, f, s=25):
        for _ in range(int(s * 5)):
            r = await v.ev(CORPS)
            if f(r):
                return r
            await v.pg.wait_for_timeout(200)
        return r
    async def choisit(v):
        await v.ev("document.getElementById('visAvFile').click()"); await v.pg.set_input_files("#avInput", str(fichier)); await v.pg.wait_for_function("!document.getElementById('avUse').disabled", timeout=30000); await v.ev("document.getElementById('avUse').click()")
    toasts = "window.__t = []; new MutationObserver(l => { for (const m of l) for (const n of m.addedNodes) window.__t.push(n.textContent); }).observe(document.body, { childList: true, subtree: true, characterData: true })"
    a, b = await ouvre(), await ouvre(); await a.ev(toasts); await a.devant("Chaise", 3); await b.devant("Chaise", 6); r = await attend(b, lambda r: len(r) == 1 and r[0]["vis"]); rapport(len(r) == 1 and not r[0]["glb"], "avant : forme simple", r)
    await choisit(a); r = await attend(b, lambda r: r and r[0]["glb"]); rapport(r and r[0]["glb"], "l'autre visiteur voit l'avatar", r); poids = fichier.stat().st_size
    if r and r[0]["glb"]:
        print("        fichier %d octets, envoye %d" % (poids, r[0]["size"])); rapport(r[0]["size"] < poids and (reel or r[0]["anims"] == ["Walking"]), "fichier allege : seules les animations employees restent", r[0])
    rapport(await a.ev("window.__t.some(t => t.includes('peuvent maintenant voir votre avatar'))"), "son auteur est prevenu")
    await a.pg.keyboard.down("ArrowDown"); vus = []
    for _ in range(14):
        await a.pg.wait_for_timeout(120); q = (await b.ev(CORPS))[0]; vus.append((q["w"].get("walk", 0), q["w"].get("run", 0)))
    await a.pg.keyboard.up("ArrowDown"); rapport(max(m for m, _ in vus) > 0.5 and max(c for _, c in vus) < 0.3, "il marche chez l'autre, sans courir", vus)
    r = await attend(b, lambda r: r[0]["w"]["idle"] > 0.95, 6); rapport(r[0]["w"]["idle"] > 0.95, "a l'arret : repos", r)
    await a.ev("window.__v.toggleFly()"); await a.pg.keyboard.down("PageUp"); await a.pg.wait_for_timeout(500); await a.pg.keyboard.up("PageUp"); r = await attend(b, lambda r: r[0]["w"]["fly"] > 0.9, 6); rapport(r[0]["fly"] and r[0]["w"]["fly"] > 0.9, "en vol chez l'autre : pose de vol", r)
    await a.ev("window.__v.toggleFly()"); await a.pg.wait_for_timeout(1500); await a.devant("Chaise", 3); await a.ev("window.__v.setView('fps')"); await assieds(a, "Chaise", dy=0.35, dz=0.25); r = await attend(b, lambda r: r[0]["sit"], 6); r = await b.ev(CORPS)
    rapport(r[0]["sit"] and r[0]["d"][0] > 2 * abs(r[0]["d"][1]), "assis chez l'autre : cuisses a plat", r)
    if os.environ.get("AVATAR_PNG"):
        await b.ev("window.__v.setView('fps')"); await b.pg.screenshot(path=os.environ["AVATAR_PNG"])
    await a.pg.keyboard.press("Space"); await a.pg.wait_for_timeout(500)
    regle = lambda v: b.ev("k => { const s = document.getElementById('lightAvatars'); s.value = k; s.dispatchEvent(new Event('change')); }", v)
    await regle("none"); r = await attend(b, lambda r: not r[0]["glb"], 5); rapport(not r[0]["glb"], "reglage « aucun » : forme simple", r)
    await regle("near"); r = await attend(b, lambda r: r[0]["glb"], 5); ok = r[0]["glb"]; p = await a.ev("window.__v.getWalk().pos"); await b.ev("window.__v.toggleFly()"); await b.ev("p => window.__v.teleportTo([p[0] + 60, p[1] + 3, p[2]], 0)", p); r = await attend(b, lambda r: not r[0]["glb"], 5); d = await b.ev("window.__v.peerList()[0].dist")
    rapport(ok and not r[0]["glb"] and d > 26, "reglage « proches » : avatar de pres, forme simple de loin (%d m)" % d, (ok, r))
    await b.ev("document.getElementById('lightPreset').click()"); rapport(await b.ev("document.getElementById('lightAvatars').value") == "none", "rendu leger preconise : aucun"); await regle("all"); await attend(b, lambda r: r[0]["glb"], 5)
    k = await b.ev("window.__v.getPresence().peers[0].k"); await b.ev("k => window.__v.setIgnored([k])", k); r = await attend(b, lambda r: not r[0]["glb"], 5); await b.ev("window.__v.setIgnored([])"); r2 = await attend(b, lambda r: r[0]["glb"], 5); rapport(not r[0]["glb"] and r2[0]["glb"], "visiteur ignore : forme simple", (r, r2))
    c = await ouvre(); r = await attend(c, lambda r: sum(x["glb"] for x in r) == 1); rapport(sum(x["glb"] for x in r) == 1, "arrivee tardive : il voit l'avatar", r); await c.pg.close()
    await a.ev("document.getElementById('visAvT2').click()"); r = await attend(b, lambda r: not r[0]["glb"] and r[0]["av"] == 4, 6); rapport(not r[0]["glb"] and r[0]["av"] == 4, "retour a une forme simple : vu par l'autre", r)
    await a.ev("document.getElementById('visAvMine').click()"); r = await attend(b, lambda r: r[0]["glb"], 8); rapport(r[0]["glb"], "puis de nouveau l'avatar", r)
    await a.pg.close(); await b.pg.wait_for_timeout(800); rapport(await b.ev(CORPS) == [], "parti : plus d'avatar"); rapport(not a.o.errs and not b.o.errs, "aucune erreur de page", (a.o.errs[:2], b.o.errs[:2])); await b.pg.close()
    return choisit, toasts


async def main():
    from playwright.async_api import async_playwright
    await serveur()
    site = tmp / "site_avp"; site.mkdir(); region(site / "reg.glb"); a = "const viewer = createViewer("; pres, port = lancer_presence("--max-per-ip", "50"); reel = os.environ.get("AVATAR_GLB")
    def refait(p):
        html(site / "reg.glb", "--shared-shell", site / "index.html", "-o", site / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{p}", "--room", "avp")
        t = (site / "index.html").read_text(encoding="utf-8"); (site / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    refait(port); srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg"
    fichier = pathlib.Path(reel) if reel else tmp / "bonhomme.glb"
    if not reel:
        fichier.write_bytes(charge(bonhomme("mixamo", marche=True)))
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            choisit, toasts = await pages(br, site, url, fichier, reel)
            for opt, mot, nom in (("0", "ne transmet pas", "serveur sans avatars (--avatar-max-mb 0)"), ("0.001", "trop lourd", "avatar trop lourd pour le serveur"), ("", "trop ancien", "serveur plus ancien")):
                pres.kill(); extra = ("--avatar-max-mb", opt) if opt else ()
                pres, port = lancer_presence("--max-per-ip", "50", *extra); refait(port); v = Page(); await v.ouvrir(br, url, False)
                if not opt:      # un serveur plus ancien n'annonce pas de taille
                    await v.pg.route("**/*", lambda r: r.continue_()); await v.pg.add_init_script("const P0 = JSON.parse; JSON.parse = (t, f) => { const o = P0(t, f); if (o && o.t === 'welcome') delete o.avmax; return o; };"); await v.pg.reload(); await v.pg.wait_for_function("window.__v", timeout=40000)
                await v.pg.wait_for_function("window.__v.getPresence().state === 'online' && window.__v.scene.getObjectByName('Chaise')", timeout=60000); await v.ev(toasts); await v.devant("Chaise", 3); await choisit(v)
                try:
                    await v.pg.wait_for_function("m => window.__t.some(t => t.includes(m))", arg=mot, timeout=8000); ok = True
                except Exception:
                    ok = False
                rapport(ok and await v.ev("!!window.__v.monAvatar"), nom + " : le visiteur est prevenu et garde son avatar pour lui", await v.ev("window.__t.slice(-6)")); await v.pg.close()
        finally:
            await br.close(); pres.kill(); srv.shutdown()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
