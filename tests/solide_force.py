#!/usr/bin/env python3
"""Tests 1.15.262 : Rendre solide, meme un objet traversable d'origine (vraies pages, vrai presence_server.py, Chromium sans tete).

Region : un sol et des boites de 3 m de haut : Fant (extras.phantom), Feuille (matiere « leaf »), Mixte (boite solide et boite fantome dessous), Mur1 et Mur2
(ordinaires, meme matiere). « Haut » : on lache l'avatar au-dessus : 3 m = solide, 0 m = traversable.
 1. bulle : Rendre solide sur Fant et Feuille, Rendre fantome sur Mur1, les deux sur Mixte ; Rendre solide marche sur Fant, Feuille, Mixte ; Rendre fantome
    ensuite les rend traversables ; Rendre fantome puis Rendre solide sur Fant (le cas signale) : solide ;
 2. partage : un autre visiteur voit le meme etat, un arrivant aussi, et apres un redemarrage du serveur ; liste « Modifies » : solide ;
 3. export de la region : l'objet efface est le bon (maillage partage par plusieurs objets) ; extras.solid ecrit, relu par une page neuve sans serveur : solide, bouton Rendre fantome, rien dans « Modifies » ;
 4. fusion des elements cochee : Mur1 rendu fantome se traverse, Mur2 non ;
 5. region en tuiles : Rendre solide sur Fant ; la tuile exportee porte extras.solid ; aucune erreur de page.
Non teste : Windows, Edge, vrai OAR. Prerequis : pip install playwright websockets ; python build.py avant. Lancer : python tests/solide_force.py
"""
import asyncio, functools, http.server, inspect, json, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

X = {"Fant": -12, "Feuille": -6, "Mixte": 0, "Mur1": 6, "Mur2": 12}
ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera), r = document.querySelector('canvas').getBoundingClientRect();
  return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""
BULLE = "(() => { const t = document.getElementById('nameTag'); return t.hidden ? null : [...t.querySelectorAll('button[data-act]')].map(b => b.textContent).filter(s => /fantôme|solide/.test(s)); })()"


def glb(path):
    v = [(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]; F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    ix = [i for f in F for i in (f[0], f[1], f[2], f[0], f[2], f[3])]; blob, views, accs, meshes = b"", [], [], []
    ib = struct.pack("<36H", *ix)
    for h, m in (((40, 0.05, 40), 0), ((0.75, 1.5, 0.75), 0), ((0.75, 1.5, 0.75), 1)):
        pb = b"".join(struct.pack("<3f", *(c * k for c, k in zip(q, h))) for q in v)
        for d, ct, n, ty, ex in ((pb, 5126, 8, "VEC3", {"min": [-c for c in h], "max": list(h)}), (ib, 5123, 36, "SCALAR", {})):
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(d)}); blob += d + bytes(-len(d) % 4)
            accs.append({"bufferView": len(views) - 1, "componentType": ct, "count": n, "type": ty, **ex})
        meshes.append({"primitives": [{"attributes": {"POSITION": len(accs) - 2}, "indices": len(accs) - 1, "material": m}]})
    N = lambda nom, m, **k: {"mesh": m, "name": nom, "translation": [X[nom], 1.5, 0], **k}
    nodes = [{"mesh": 0, "name": "Sol", "translation": [0, -0.05, 0]}, N("Fant", 1, extras={"phantom": True}), N("Feuille", 2), N("Mixte", 1, children=[6], extras={"phantom": False}), N("Mur1", 1), N("Mur2", 1),
             {"mesh": 1, "name": "Annexe", "translation": [0, 0, -2], "extras": {"phantom": True}}]
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs, "meshes": meshes, "nodes": nodes,
         "materials": [{"name": "pierre"}, {"name": "leaf_01"}], "scenes": [{"nodes": [0, 1, 2, 3, 4, 5]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def noeuds(raw):
    raw = bytes(raw); return {n.get("name"): n.get("extras", {}) for n in json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])["nodes"]}


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Page:
    async def ouvrir(self, br, url, createur=True):
        self.o = await Onglet(br).ouvrir(url, init="window.__CREATOR__ = true" if createur else None, viewer=False, viewport={"width": 1100, "height": 750}); self.pg = self.o.pg; self.ev = self.o.ev
        await self.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
        self.sol = None
        await self.ev("window.__v.walking || window.__v.toggleWalk()"); await self.pg.wait_for_function("window.__v.walking", timeout=20000)
        await self.pg.wait_for_function("(() => { const s = window.__v.scene.getObjectByName('Sol') || window.__v.scene.getObjectByName('Mur1'); return !!s; })()", timeout=20000)
        await self.pg.wait_for_timeout(900)
        return self

    async def p(self, nom):
        return await self.ev("(n => { const o = window.__v.scene.getObjectByName(n); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; return [e[12], e[13], e[14]]; })('%s')" % nom)

    async def haut(self, nom):
        """hauteur ou l'avatar se pose, lache au-dessus de l'objet : 3 (solide) ou 0"""
        c = await self.p(nom); await self.ev(f"window.__v.teleportTo([{c[0]}, {c[1] + 3}, {c[2]}], 0)"); await self.pg.wait_for_timeout(500)
        return round((await self.ev("window.__v.getWalk().pos"))[1] - (c[1] - 1.5), 1)

    async def clic(self, nom):
        c = await self.p(nom); await self.ev(f"window.__v.teleportTo([{c[0]}, {c[1] - 1.5}, {c[2] + 4.5}], 0)"); await self.pg.wait_for_timeout(500)
        x, y = await self.ev(ECRAN + f"({json.dumps(c)})"); await self.pg.mouse.move(x, y); await self.pg.mouse.click(x, y); await self.pg.wait_for_timeout(500)
        return await self.ev(BULLE)

    async def bouton(self, texte):
        ok = await self.ev("(t => { const b = [...document.querySelectorAll('#nameTag button[data-act]')].find(b => b.textContent === t); if (!b) return false; b.click(); return true; })('%s')" % texte)
        if not ok: rapport(False, "bouton absent : " + texte, await self.ev(BULLE))
        await self.pg.wait_for_timeout(400); return await self.ev(BULLE)


FA, SO = "Rendre fantôme", "Rendre solide"


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_solide"; site.mkdir(); glb(site / "reg.glb"); objdir = tmp / "objs"
    proc, port = lancer_presence("--objects-dir", str(objdir), "--max-per-ip", "50")

    def page(out, *a):
        html(*a, "-o", site / out, "--modular", "--no-sea"); t = (site / out).read_text(encoding="utf-8"); m = "const viewer = createViewer("
        assert m in t; (site / out).write_text(t.replace(m, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    page("reg.html", site / "reg.glb", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "libre")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"; pages = []

    async def neuve(url, **k):
        q = await Page().ouvrir(br, base + url, **k); pages.append(q); return q
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            A = await neuve("reg.html"); B = await neuve("reg.html", createur=False)
            print("--- 1. boutons et collision")
            h = {n: await A.haut(n) for n in X}
            rapport(h == {"Fant": 0, "Feuille": 0, "Mixte": 3, "Mur1": 3, "Mur2": 3}, "au depart : Fant et Feuille se traversent", h)
            b = {n: await A.clic(n) for n in ("Fant", "Feuille", "Mur1", "Mixte")}
            rapport(b == {"Fant": [SO], "Feuille": [SO], "Mur1": [FA], "Mixte": [FA, SO]}, "la bulle dit ce que l'objet fait vraiment", b)
            await A.clic("Fant"); r = await A.bouton(SO)
            rapport(r == [FA] and await A.haut("Fant") == 3, "Fant : Rendre solide : on tient dessus", r)
            await A.clic("Fant"); r = await A.bouton(FA); rapport(r == [SO] and await A.haut("Fant") == 0, "puis Rendre fantome : on le traverse", r)
            await A.clic("Fant"); r = await A.bouton(SO); rapport(r == [FA] and await A.haut("Fant") == 3, "puis Rendre solide (le cas signale) : solide", r)
            await A.clic("Feuille"); await A.bouton(SO); rapport(await A.haut("Feuille") == 3, "Feuille (matiere de feuillage) : solide")
            await A.clic("Mixte"); r = await A.bouton(SO); rapport(r == [FA] and await A.haut("Annexe") == 3, "Mixte : Rendre solide : sa partie fantome aussi", r)
            await A.clic("Mur2"); await A.bouton(FA); a = await A.haut("Mur2"); await A.clic("Mur2"); r = await A.bouton(SO)
            rapport(a == 0 and r == [FA] and await A.haut("Mur2") == 3, "Mur2 : fantome puis solide, comme avant", (a, r))
            print("--- 2. partage")
            await A.pg.wait_for_timeout(500)
            V = ("Fant", "Feuille", "Annexe", "Mur2")
            h = [await B.haut(n) for n in V]; rapport(h == [3, 3, 3, 3], "l'autre visiteur : memes objets solides", h)
            C = await neuve("reg.html", createur=False); await C.pg.wait_for_timeout(1500); h = [await C.haut(n) for n in V]; rapport(h == [3, 3, 3, 3], "un arrivant aussi", h)
            l = {o["name"]: o["kinds"] for o in await A.ev("window.__v.modsList()")}; rapport(l == {"Fant": ["solid"], "Feuille": ["solid"], "Mixte": ["solid"]}, "liste Modifies : solide", l)
            await A.pg.wait_for_timeout(2500); j = [json.loads(f.read_text(encoding="utf-8")) for f in objdir.glob("*.json")]
            rapport(len(j) == 1 and j[0].get("solid") == ["Fant", "Feuille", "Mixte"] and j[0]["ghost"] == [], "fichier du serveur : cle solid", j)
            print("--- 3. export de la region")
            await A.clic("Mur1"); await A.bouton("Effacer")
            raw = await A.ev("(async () => { const r = await window.__v.pickExportFull(); return r && r.data ? Array.from(new Uint8Array(r.data)) : null; })()")
            if raw:
                n = noeuds(raw); rapport("Mur1" not in n and "Mur2" in n, "Mur1 efface : c'est lui qui manque dans le fichier, pas Mur2 (meme maillage)", sorted(n))
                rapport([k for k in n if n[k].get("solid")] == ["Fant", "Feuille", "Mixte"] and n["Fant"].get("phantom") is True and not any("ghost" in e for e in n.values()), "extras.solid ecrit, le reste intact", n)
                (site / "exp.glb").write_bytes(bytes(raw)); page("exp.html", site / "exp.glb"); D = await neuve("exp.html")
                h = [await D.haut(k) for k in V]; r = await D.clic("Fant"); m = await D.ev("window.__v.modsList().length")
                rapport(h == [3, 3, 3, 3] and r == [FA] and m == 0, "page neuve : solide, bouton Rendre fantome, rien dans Modifies", (h, r, m))
                await D.bouton(FA); rapport(await D.haut("Fant") == 0, "on peut encore le rendre fantome")
            else:
                rapport(False, "aucun export")
            for q in pages[:]: await q.pg.close() if q in (A, B, C) else None
            proc.kill(); proc.wait(); await asyncio.sleep(0.5)
            p2 = lancer_presence("--objects-dir", str(objdir)); page("reg2.html", site / "reg.glb", "--presence-url", f"ws://127.0.0.1:{p2[1]}", "--room", "libre")
            try:
                E2 = await neuve("reg2.html", createur=False); await E2.pg.wait_for_timeout(1500); h = [await E2.haut(n) for n in V]; rapport(h == [3, 3, 3, 3], "serveur redemarre : toujours solides", h)
            finally:
                p2[0].kill()
            print("--- 4. fusion")
            page("fus.html", site / "reg.glb", "--merge-static"); G = await neuve("fus.html"); a = await G.haut("Mur1"); await G.clic("Mur1"); await G.bouton(FA); h = (a, await G.haut("Mur1"), await G.haut("Mur2"))
            rapport(h == (3, 0, 3), "fusion : Mur1 rendu fantome se traverse, Mur2 non", h)
            print("--- 5. tuiles")
            (site / "t").mkdir(); (site / "t" / "reg.glb").write_bytes((site / "reg.glb").read_bytes()); run(ROOT / "tools" / "glb2tiles.py", site / "t" / "reg.glb", "--force", "--nopause")
            run(DIST / "glb2html.py", "-o", site / "tu.html", "--modular", "--no-sea", "--tiles", site / "t" / "reg.tiles.json", *vend)
            t = (site / "tu.html").read_text(encoding="utf-8"); (site / "tu.html").write_text(t.replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
            T = await neuve("tu.html"); await T.ev("window.__v.teleportTo([-12, 0.2, 4.5], 0)"); await T.pg.wait_for_function("!!window.__v.scene.getObjectByName('Fant')", timeout=20000); await T.pg.wait_for_timeout(1500)
            a = await T.haut("Fant"); r = await T.clic("Fant"); await T.bouton(SO); await T.pg.wait_for_timeout(800); h = await T.haut("Fant"); m = await T.ev("window.__v.modifiedTileFiles().length")
            rapport(a == 0 and r == [SO] and h == 3 and m >= 1, "tuiles : Rendre solide sur Fant, tuile comptee comme modifiee", (a, r, h, m))
            raw = await T.ev("(async () => { const r = await window.__v.pickExportTile(); return r && r.data ? Array.from(new Uint8Array(r.data)) : (r && r.error) || null; })()")
            rapport(isinstance(raw, list) and noeuds(raw).get("Fant", {}).get("solid") is True, "tuile exportee : extras.solid", raw if not isinstance(raw, list) else noeuds(raw))
            e = [x for q in pages for x in q.o.errs]; rapport(not e, "aucune erreur de page", e)
        finally:
            await br.close(); proc.kill()
    srv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
