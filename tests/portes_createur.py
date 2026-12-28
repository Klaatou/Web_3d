#!/usr/bin/env python3
"""Tests 1.16.5 : portes du createur (bouton « Rendre ouvrable » de la bulle).

 1. page : une partie nommee « Door » qu'on traverse (walkIgnore) devient une porte : gonds a gauche, a droite, coulissante, Inverser, angle, fermeture ; fermee elle arrete l'avatar, ouverte elle
    laisse passer ; elle s'ouvre du cote oppose a celui qui la regle, meme de biais ; un objet trop grand est refuse ; un groupe (battant et poignee) bouge ensemble ; deux portes reliees s'ouvrent
    ensemble ; un visiteur n'a pas le bouton ;
 2. presence_server.py : un deuxieme visiteur la voit, un arrivant aussi, un salon vide la garde, « Ne plus ouvrir » est partage ; un visiteur ordinaire et un message mal forme sont refuses ;
 3. export de la region : porte ouverte ecrite fermee, extras.door ; rouvert, elle s'ouvre encore ; retiree chez l'un d'un fichier qui la contient, un arrivant ne la retrouve pas ;
 4. region en tuiles : la meme chose, avec l'export de la tuile ; avec la fusion (--merge-static).
Non teste : Windows, Edge, ecran tactile reel. Lancer : python tests/portes_createur.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def region(path):
    c = [(x, y, z) for z in (-0.5, 0.5) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
    blob = struct.pack("<24f", *[v for p in c for v in p]) + struct.pack("<36H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5)
    nodes, tete = [], []

    def noeud(nom, pos, taille=None, rot=None, enfants=(), mat=0):
        n = {"name": nom, "translation": list(pos)}
        if rot is not None:
            n["rotation"] = [0, math.sin(rot / 2), 0, math.cos(rot / 2)]
        ch = list(enfants)
        if taille:
            nodes.append({"name": nom + "_forme", "mesh": mat, "scale": list(taille)}); ch.append(len(nodes) - 1)
        if ch:
            n["children"] = ch
        nodes.append(n); return len(nodes) - 1
    tete.append(noeud("Sol", (100, 9.5, -100), (60, 1, 60), mat=1))
    for i, (x, l) in enumerate(((93, 5), (101, 7), (110.5, 8))):      # trous : 95,5 a 97,5 et 104,5 a 106,5
        tete.append(noeud("Mur%d" % i, (x, 11.5, -100), (l, 3, 0.3)))
    tete.append(noeud("Door", (96.5, 11.5, -100), (2, 3, 0.1)))
    tete.append(noeud("GaucheDoor", (105, 11.5, -100), (1, 3, 0.1)))
    tete.append(noeud("DroiteDoor", (106, 11.5, -100), (1, 3, 0.1)))
    tete.append(noeud("Oblique", (100, 11.5, -85), (1.2, 2.6, 0.1), rot=math.radians(40)))
    p = noeud("Battant", (0, 1.3, 0), (1, 2.6, 0.1)); q = noeud("Poignee", (0.35, 1.2, 0.12), (0.12, 0.12, 0.12)); m = noeud("Facade", (4.6, 1.5, 0), (8, 3, 0.3))
    tete.append(noeud("Maison", (90, 10, -110), enfants=(p, q, m)))
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.7, 0.4, 0.3, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": i}]} for i in (0, 1)], "nodes": nodes, "scenes": [{"nodes": tete}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def lire(octets):
    j = json.loads(octets[20:20 + struct.unpack("<I", octets[12:16])[0]]); return j, {n.get("name"): n for n in j["nodes"]}


async def brut(port, salon, creator=False, no_edit=False, msgs=(), attente=0.8):
    """client WebSocket brut : hello, puis des messages ; rend le welcome et les messages recus"""
    import websockets
    out = []
    async with websockets.connect(f"ws://127.0.0.1:{port}") as ws:
        await ws.send(json.dumps({"t": "hello", "room": salon, "name": "brut", "uid": "u" * 24, "spectator": False, **({"creator": True} if creator else {}), **({"noEdit": True} if no_edit else {})}))
        for m in msgs:
            await asyncio.sleep(0.15)
            await ws.send(json.dumps(m))
        end = asyncio.get_event_loop().time() + attente
        while asyncio.get_event_loop().time() < end:
            try:
                out.append(json.loads(await asyncio.wait_for(ws.recv(), 0.2)))
            except asyncio.TimeoutError:
                pass
    return out


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


# place du milieu de l'objet (centre de sa boite) et sa rotation autour de la verticale
ETAT = """(n => { const o = window.__v.scene.getObjectByName(n); if (!o) return null; o.updateWorldMatrix(true, true); const e = o.matrixWorld.elements; return { p: [e[12], e[13], e[14]], a: Math.atan2(-e[2], e[0]) * 180 / Math.PI }; })"""
BULLE = """(() => { const L = ['nameTag', 'regWin'].map(i => document.getElementById(i)).filter(t => t && !t.hidden); return { txt: L.map(t => t.textContent).join(' '), acts: L.flatMap(t => [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act)) }; })()"""      # bulle et fenetre des reglages (1.16.59)


class Page:
    async def ouvrir(self, br, url, createur=True, ligne=True):
        self.o = await Onglet(br).ouvrir(url, init="window.__CREATOR__ = true" if createur else None, viewer=False, viewport={"width": 1100, "height": 750}); self.pg, self.ev = self.o.pg, self.o.ev
        await self.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
        await self.ev("window.__v.walking || window.__v.toggleWalk()"); await self.pg.wait_for_function("window.__v.walking", timeout=30000)
        if ligne:
            await self.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=15000)
        await self.pg.wait_for_function("window.__v.scene.getObjectByName('Door')", timeout=20000); await self.pg.wait_for_timeout(600)
        return self

    async def etat(self, nom):
        return await self.ev(ETAT + "('%s')" % nom)   # page recentree : les places se comparent a self.base

    async def rel(self, nom):
        e = await self.etat(nom); e["p"] = [e["p"][k] - self.base[nom][k] for k in range(3)]; return e

    async def devant(self, nom, z=3.0, yaw=0.0):
        """z metres devant la place d'origine de l'objet (regard vers lui)"""
        if not hasattr(self, "base"):
            self.base = {}
        if nom not in self.base:
            self.base[nom] = (await self.etat(nom))["p"]
        c = self.base[nom]
        await self.ev(f"window.__v.teleportTo([{c[0] + math.sin(yaw) * z}, 10, {c[2] + math.cos(yaw) * z}], {yaw})"); await self.pg.wait_for_timeout(400); return c

    async def bulle(self, nom, dx=0.0, dy=0.3, long=True, maj=False):
        c = self.base[nom]
        x, y = await self.ev("(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })(%s)" % json.dumps([c[0] + dx, c[1] + dy, c[2]]))
        await self.pg.mouse.move(x, y); await self.pg.mouse.down(); await self.pg.wait_for_timeout(900 if long else 40); await self.pg.mouse.up(); await self.pg.wait_for_timeout(450)
        return await self.ev(BULLE)

    async def bouton(self, act):
        await self.ev("a => { const b = document.querySelector(`#regWin button[data-act='${a}'], #nameTag:not([hidden]) button[data-act='${a}']`); if (!b) throw new Error('bouton ' + a + ' absent'); b.click(); }", act); await self.pg.wait_for_timeout(150)
        return await self.ev(BULLE)

    async def porte(self, n=0):
        return (await self.ev("window.__v.doorInfo()"))[n]

    async def attendre(self, ouverte, n=0, ms=5000):
        try:
            await self.pg.wait_for_function("([n, o]) => { const d = window.__v.doorInfo()[n]; return d && d.open === o && Math.abs(d.s - (o ? d.d : 0)) < 1e-6; }", arg=[n, ouverte], timeout=ms); return True
        except Exception:
            return False

    async def nombre(self, n, ms=6000):
        try:
            await self.pg.wait_for_function("n => window.__v.doorInfo().filter(d => d.n > 0).length === n", arg=n, timeout=ms); return True
        except Exception:
            return False

    async def avance(self, nom, ms=1500):
        await self.pg.keyboard.down("ArrowUp"); await self.pg.wait_for_timeout(ms); await self.pg.keyboard.up("ArrowUp"); return (await self.ev("window.__v.getWalk().pos"))[2] - self.base[nom][2]

    async def export(self, f):
        return bytes(await self.ev(f"(async () => {{ const r = await window.__v.{f}; return r && r.data ? Array.from(new Uint8Array(r.data)) : []; }})()"))


def proche(a, b, e=3.0):
    return abs((a - b + 180) % 360 - 180) < e


async def scenario(br, url, titre, tuile=False):
    T = lambda s: f"[{titre}] {s}"
    v = await Page().ouvrir(br, url)
    await v.devant("Door", 1.5); z = await v.avance("Door")
    rapport(z < -0.5, T("au depart, « Door » se traverse (nom dans walkIgnore)"), z)
    await v.devant("Door"); b = await v.bulle("Door")
    rapport("door" in b["acts"] and "door:l" not in b["acts"], T("la bulle du createur propose Rendre ouvrable"), b)
    b = await v.bouton("door"); rapport([a for a in b["acts"] if a.startswith("door:")] == ["door:l", "door:r", "door:s"], T("les trois sortes de portes"), b)
    b = await v.bouton("door:l"); ok = await v.attendre(True); e = await v.rel("Door")
    rapport(ok and "door:off" in b["acts"] and "door:o:1" in b["acts"], T("gonds a gauche : elle s'ouvre aussitot, les reglages paraissent"), b)
    rapport(proche(abs(e["a"]), 90) and e["p"][2] < -0.8 and e["p"][0] < -0.5, T("quart de tour sur le bord gauche, en s'eloignant du createur"), e)
    await v.bouton("door:r"); await v.attendre(True); e = await v.rel("Door")
    rapport(proche(abs(e["a"]), 90) and e["p"][2] < -0.8 and e["p"][0] > 0.5, T("gonds a droite : l'autre bord"), e)
    await v.bouton("door:inv"); await v.attendre(True); e = await v.rel("Door")
    rapport(e["p"][2] > 0.8 and e["p"][0] > 0.5, T("Inverser : elle s'ouvre vers lui"), e)
    await v.bouton("door:inv"); await v.bouton("door:o:10"); b = await v.bouton("door:o:10"); await v.attendre(True); e = await v.rel("Door")
    rapport("110" in b["txt"] and proche(abs(e["a"]), 110), T("ouverture reglee : 110 degres"), (b["txt"], e))
    b = await v.bouton("door:s"); await v.attendre(True); e = await v.rel("Door")
    rapport("door:o:1" not in b["acts"] and "door:f:1" not in b["acts"] and proche(e["a"], 0) and abs(e["p"][0] - 1.9) < 0.05, T("coulissante : elle glisse de sa largeur"), (b["acts"], e))
    await v.bouton("door:l"); b = await v.bouton("door:close"); rapport("3 s" in b["txt"], T("fermeture automatique reglable"), b["txt"])
    await v.attendre(True); await v.bouton("door:try"); rapport(await v.attendre(False), T("bouton Ouvrir / fermer"))
    e = await v.rel("Door"); rapport(math.hypot(*e["p"]) < 1e-3 and proche(e["a"], 0, 0.1), T("refermee a sa place exacte apres tous ces reglages"), e)
    await v.ev("document.getElementById('nameTag').hidden = true")
    await v.devant("Door", 1.5); z = await v.avance("Door"); rapport(z > 0.2, T("fermee : elle arrete l'avatar"), z)
    await v.devant("Door"); b = await v.bulle("Door", long=False); ok = await v.attendre(True, ms=2500)
    rapport(ok and await v.ev("document.getElementById('nameTag').hidden"), T("clic simple : elle s'ouvre, sans bulle"), b)
    await v.ev("window.__v.teleportTo([%f, 10, %f], 0)" % (v.base["Door"][0] + 0.4, v.base["Door"][2] + 1.5)); z = await v.avance("Door", 1300); rapport(z < -0.5, T("ouverte : on passe"), z)
    rapport(await v.attendre(False, ms=7000), T("elle se referme seule"))
    return v


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_pc"; site.mkdir(); region(site / "reg.glb")
    pres, port = lancer_presence("--max-per-ip", "50")
    a = "const viewer = createViewer("

    def coquille(d, nom, src, *extra):
        html(*src, "--shared-shell", d / "index.html", "-o", d / (nom + ".html"), "--no-sea", *extra)
        t = (d / "index.html").read_text(encoding="utf-8")
        if a in t:
            (d / "index.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    ign = ("--walk-ignore", "door"); pr = lambda s: ("--presence-url", f"ws://127.0.0.1:{port}", "--room", s)
    coquille(site, "reg", [site / "reg.glb"], *ign, *pr("pc"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = f"http://127.0.0.1:{srv.server_address[1]}"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 1. page")
            url = web + "/index.html?region=reg"
            v = await scenario(br, url, "GLB unique")
            yaw = math.radians(40); c = await v.devant("Oblique", 3, yaw); b = await v.bulle("Oblique"); await v.bouton("door"); await v.bouton("door:l"); await v.attendre(True, 1); e = await v.etat("Oblique")
            d = ((e["p"][0] - c[0]) * -math.sin(yaw) + (e["p"][2] - c[2]) * -math.cos(yaw), (e["p"][0] - c[0]) * math.cos(yaw) - (e["p"][2] - c[2]) * math.sin(yaw))
            rapport(d[0] > 0.5 and d[1] < -0.5 and proche(abs(e["a"] - 40), 90), "porte de biais : meme mouvement, vue de face", (e, d)); await v.bouton("door:try"); await v.attendre(False, 1)
            await v.ev("document.getElementById('nameTag').hidden = true")
            await v.devant("Maison"); v.base["Battant"] = (await v.etat("Battant"))["p"]; b = await v.bulle("Battant", dy=0.4); b = await v.bouton("door")
            rapport("Élément" in b["txt"] and "door:l" not in b["acts"], "objet entier trop grand : le menu dit d'activer Element", b)
            await v.bouton("fine"); await v.bouton("add"); v.base["Poignee"] = (await v.etat("Poignee"))["p"]; b = await v.bulle("Poignee", dy=0, long=False); n0 = await v.etat("Poignee")
            b = b if "door" in b["acts"] else await v.bulle("Poignee", dy=0)
            await v.bouton("door"); await v.bouton("door:l"); await v.attendre(True, 2); e, q = await v.etat("Battant_forme"), await v.etat("Poignee_forme")
            rapport(proche(abs(e["a"]), 90) and proche(abs(q["a"]), 90) and math.dist(q["p"], n0["p"]) > 0.8, "groupe : la poignee suit le battant", (e, q)); v.base["Poignee"] = q["p"]; await v.bulle("Poignee", dy=0); await v.bouton("fine")
            await v.ev("document.getElementById('nameTag').hidden = true")
            for i, n in enumerate(("GaucheDoor", "DroiteDoor")):
                await v.devant(n); await v.bulle(n); await v.bouton("door"); b = await v.bouton("door:" + "lr"[i])
            rapport("door:link" in b["acts"], "deuxieme battant : Relier propose", b)
            b = await v.bouton("door:link"); rapport("ensemble" in b["txt"] and "door:link" not in b["acts"], "portes reliees : la bulle le dit", b)
            await v.attendre(True, 4); await v.ev("document.getElementById('nameTag').hidden = true")
            await v.devant("GaucheDoor"); await v.pg.wait_for_timeout(1200)
            avant = [d["open"] for d in (await v.ev("window.__v.doorInfo()"))[3:5]]
            await v.devant("DroiteDoor", 4); await v.pg.wait_for_timeout(300); await v.bulle("DroiteDoor", dx=0.45, long=False)
            await v.pg.wait_for_timeout(1500); apres = [d["open"] for d in (await v.ev("window.__v.doorInfo()"))[3:5]]
            rapport(apres[0] == apres[1] and apres != avant, "portes reliees : elles bougent ensemble", (avant, apres))
            await v.ev("document.getElementById('nameTag').hidden = true")
            m = await v.ev("window.__v.modsList().filter(o => o.kinds.includes('door')).length"); rapport(m == 5, "liste des modifications : 5 portes", m)
            rapport(not v.o.errs, "aucune erreur de page", v.o.errs)
            print("--- 2. visiteurs et serveur")
            w = await Page().ouvrir(br, url, False)
            rapport(await w.nombre(5), "un arrivant a les 5 portes", await w.ev("window.__v.doorInfo().length"))
            await w.devant("Door", 1.5); z = await w.avance("Door"); rapport(z > 0.2, "chez lui aussi la porte fermee arrete", z)
            await w.devant("Door"); b = await w.bulle("Door"); rapport("take" in b["acts"] and "door" not in b["acts"], "un visiteur n'a pas le bouton", b)
            await w.ev("document.getElementById('nameTag').hidden = true"); await w.bulle("Door", long=False)
            rapport(await w.attendre(True, ms=2500) and await v.attendre(True, ms=2500), "il l'ouvre au clic, le createur la voit s'ouvrir")
            await v.devant("Oblique", 3, yaw); await v.bulle("Oblique"); await v.bouton("door"); await v.bouton("door:off")
            rapport(await w.nombre(4) and await v.nombre(4), "Ne plus ouvrir : partage"); rapport(proche((await w.etat("Oblique"))["a"], 40, 0.5), "elle a repris sa place", await w.etat("Oblique"))
            ref = (await v.ev("window.__v.modsList().find(o => o.kinds.includes('door')).ref"))
            bon = {"t": "objdoor", "ref": "x/y", "v": [0, 1, 1, 90, 0, 0], "p": []}
            r = await brut(port, "pc", msgs=[bon, {**bon, "ref": ref, "v": None}]); await w.pg.wait_for_timeout(500); r = await brut(port, "pc"); wel = next(m for m in r if m.get("t") == "welcome")
            rapport(ref in wel["objdoor"] and "x/y" not in wel["objdoor"], "le serveur refuse un visiteur ordinaire", list(wel["objdoor"]))
            faux = [{**bon, "v": x} for x in ("a", [0, 1, 1, 90, 0], [0, 1, 1, 900, 0, 0], [0, 0, 1, 90, 0, 0], [0, 1, 1, 90.5, 0, 0], [True, 1, 1, 90, 0, 0], [0, 1, 1, 90, -1, 0], {"a": 1})]
            await brut(port, "pc", creator=True, msgs=faux); r = await brut(port, "pc"); wel = next(m for m in r if m.get("t") == "welcome")
            rapport("x/y" not in wel["objdoor"] and len(wel["objdoor"]) == 4, "messages mal formes refuses", list(wel["objdoor"]))
            await v.devant("Door"); await v.attendre(False, ms=7000); await v.bulle("Door", long=False); await v.attendre(True)
            raw = await v.export("pickExportFull()")
            await v.pg.close(); await w.pg.close(); await asyncio.sleep(3)
            u = await Page().ouvrir(br, url, False); rapport(await u.nombre(4), "salon vide puis nouvel arrivant : les portes sont gardees"); rapport(not u.o.errs and not w.o.errs, "aucune erreur de page", (u.o.errs, w.o.errs)); await u.pg.close()
            print("--- 3. export")
            j, n = lire(raw); x = n["Door"].get("extras", {}).get("door", {})
            rapport(x.get("v", [])[:2] == [0, -1] and "rotation" not in n["Door"] or n["Door"].get("rotation") == [0, 0, 0, 1], "porte ouverte ecrite fermee, avec extras.door", n["Door"])
            rapport(n["Poignee_forme"]["extras"]["door"] == {"g": n["Battant_forme"]["extras"]["door"]["g"]} and "door" not in n["Oblique"].get("extras", {}), "la poignee suit, la porte retiree n'est pas ecrite", (n["Poignee_forme"], n["Oblique"]))
            (site / "exp.glb").write_bytes(raw); coquille(site, "exp", [site / "exp.glb"], *ign, *pr("exp"))
            url2 = web + "/index.html?region=exp"; v = await Page().ouvrir(br, url2)
            rapport(await v.nombre(4), "fichier exporte rouvert : 4 portes", await v.ev("window.__v.doorInfo()")); rapport(not await v.ev("window.__v.modsList().length"), "rien de modifie : elles viennent du fichier")
            await v.devant("Door", 1.5); z = await v.avance("Door"); await v.devant("Door"); await v.bulle("Door", long=False)
            i = next(i for i, d in enumerate(await v.ev("window.__v.doorInfo()")) if d["key"].endswith("Door") and "Gauche" not in d["key"] and "Droite" not in d["key"])
            rapport(z > 0.2 and await v.attendre(True, i), "elle arrete l'avatar et s'ouvre au clic", z)
            await v.attendre(False, i, 9000); await v.bulle("Door")
            await v.bouton("door"); await v.bouton("door:off"); await v.nombre(3)
            u = await Page().ouvrir(br, url2, False); rapport(await u.nombre(3), "porte du fichier retiree par le createur : un arrivant ne l'a plus"); rapport(not v.o.errs and not u.o.errs, "aucune erreur de page", (v.o.errs, u.o.errs)); await v.pg.close(); await u.pg.close()
            print("--- 4. tuiles, fusion")
            tu = site / "tu"; tu.mkdir(); (tu / "tu.glb").write_bytes((site / "reg.glb").read_bytes()); run(ROOT / "tools" / "glb2tiles.py", tu / "tu.glb", "--force", "--nopause")
            coquille(tu, "tu", ["--tiles", tu / "tu.tiles.json"], *ign, *pr("tu")); url3 = web + "/tu/index.html?region=tu"
            v = await scenario(br, url3, "tuiles")
            u = await Page().ouvrir(br, url3, False); rapport(await u.nombre(1), "tuiles : un arrivant a la porte"); await u.devant("Door", 1.5); z = await u.avance("Door"); rapport(z > 0.2, "tuiles : elle l'arrete", z)
            f = next(f for f in (t["file"] for t in json.loads((tu / "tu.tiles.json").read_text(encoding="utf-8"))["tiles"]) if "Door" in lire((tu / f).read_bytes())[1])
            raw = await v.export("pickExportTile()"); rapport(len(raw) > 100, "tuiles : export de la tuile")
            j, n = lire(raw) if raw else ({}, {}); x = n.get("Door", {}).get("extras", {}).get("door", {}); rapport(x.get("v", [])[:1] == [0], "tuiles : la tuile exportee porte extras.door", (len(raw), n.get("Door")))
            rapport(not v.o.errs and not u.o.errs, "aucune erreur de page", (v.o.errs, u.o.errs)); await v.pg.close(); await u.pg.close()
            if x:
                (tu / f).write_bytes(raw); coquille(tu, "tu", ["--tiles", tu / "tu.tiles.json"], *ign, *pr("tu2")); v = await Page().ouvrir(br, url3); rapport(await v.nombre(1) and not v.o.errs, "tuiles : la tuile exportee rouverte a sa porte", v.o.errs); await v.pg.close()
            fu = site / "fu"; fu.mkdir(); coquille(fu, "fu", [site / "reg.glb"], "--merge-static", *ign, *pr("fu"))
            v = await scenario(br, web + "/fu/index.html?region=fu", "fusion"); rapport(not v.o.errs, "aucune erreur de page", v.o.errs)
        finally:
            await br.close(); pres.kill()
    srv.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
    sys.exit(1 if h37.bad else 0)
