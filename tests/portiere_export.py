#!/usr/bin/env python3
"""Tests 1.16.55 : les portes rendues ouvrables survivent a tous les exports.

 Une voiture, trois portieres reglees par le createur. Tuile ou seule une porte a ete reglee : elle est dans le zip ; voiture entiere deplacee puis exportee ; objet exporte seul (une portiere ouverte a cet
 instant : ecrite fermee), importe deux fois : chaque copie a ses portes, chez l'autre visiteur aussi, et un clic n'ouvre que la sienne ; region ou tuiles exportees avec les copies. Un GLB, puis tuiles.
Non teste : Windows, Edge, une vraie voiture d'OpenSim. Lancer : python tests/portiere_export.py (apres python build.py)"""
import io, shutil, zipfile
import asyncio, functools, http.server, json, math, os, struct, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from asseoir import Page, Handler
from portes_createur import brut

YAW, OUV = 25, 65      # cap de la voiture, ouverture dessinee
COIN = "(n => { const o = window.__v.scene.getObjectByName(n), m = window.__v.scene.getObjectByName('Sol'); o.updateWorldMatrix(true, true); const e = o.matrixWorld.elements; const c = window.__v.camera.position.clone().set(0, 0, 0), k = o.isMesh ? o : o.children[0], g = o.isMesh ? o.geometry : k.geometry, a = g.attributes.position, w = (o.isMesh ? o : k).matrixWorld, r = []; for (let i = 0; i < 8; i++) r.push(c.clone().fromBufferAttribute(a, i).applyMatrix4(w).toArray()); m.updateWorldMatrix(true, false); const s = m.matrixWorld.elements; return r.map(p => [p[0] - s[12] + 100, p[1] - s[13] + 9.5, p[2] - s[14] - 100]); })('%s')"


def tour(p, a):
    a = math.radians(a); return (p[0] * math.cos(a) + p[2] * math.sin(a), p[1], -p[0] * math.sin(a) + p[2] * math.cos(a))


def boite(l, h, e, dx=0.0, a=0.0):
    c = [(x, y, z) for z in (-0.5, 0.5) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]; return [tour((x * l + dx, y * h, z * e), a) for x, y, z in c]


IDX = (0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5)
GOND = {"PorteNoeud": (0.7, 0.8, 0.9), "PorteSommets": (0.7, 0.8, -0.9), "PorteFermee": (-0.6, 0.8, 0.9)}      # charniere, repere de la voiture
SENS = {"PorteNoeud": 1, "PorteSommets": -1, "PorteFermee": 1}


def region(path):
    nodes, tete, buf, acc, vues, mesh = [], [], b"", [], [], []

    def maille(pts):
        nonlocal buf
        for d, t, n, y in ((struct.pack("<24f", *[v for p in pts for v in p]), 5126, 8, "VEC3"), (struct.pack("<36H", *IDX), 5123, 36, "SCALAR")):
            vues.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(d)}); buf += d; a = {"bufferView": len(vues) - 1, "componentType": t, "count": n, "type": y}
            if y == "VEC3":
                a.update(min=[min(p[i] for p in pts) for i in range(3)], max=[max(p[i] for p in pts) for i in range(3)])
            acc.append(a)
        mesh.append({"primitives": [{"attributes": {"POSITION": len(acc) - 2}, "indices": len(acc) - 1, "material": 0}]}); return len(mesh) - 1

    def noeud(nom, pos, m=None, a=0, enfants=()):
        n = {"name": nom, "translation": list(pos), "rotation": [0, math.sin(math.radians(a) / 2), 0, math.cos(math.radians(a) / 2)]}
        if m is not None: n["mesh"] = m
        if enfants: n["children"] = list(enfants)
        nodes.append(n); return len(nodes) - 1
    tete.append(noeud("Sol", (100, 9.5, -100), maille(boite(80, 1, 80))))
    e = [noeud("Caisse", (0, 0.7, 0), maille(boite(4.6, 1.2, 1.6)))]
    e.append(noeud("PorteNoeud", GOND["PorteNoeud"], maille(boite(1.2, 1.0, 0.06, -0.6)), OUV))
    e.append(noeud("PorteSommets", (0.45, 0.8, -1.4), maille([(x + 0.7 - 0.45, y, z - 0.9 + 1.4) for x, y, z in boite(1.2, 1.0, 0.06, -0.6, -OUV)])))
    e.append(noeud("PorteFermee", GOND["PorteFermee"], maille(boite(1.0, 1.0, 0.06, -0.5))))
    tete.append(noeud("Voiture", (100, 10, -100), None, YAW, e))
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(buf)}], "bufferViews": vues, "accessors": acc, "materials": [{"doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.2, 0.2, 1]}}], "meshes": mesh, "nodes": nodes, "scenes": [{"nodes": tete}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + buf)


def attendu(nom, ouverte):
    """coins dans la region : portiere fermee (dans l'axe), ou ouverte de `ouverte` degres"""
    l = 1.0 if nom == "PorteFermee" else 1.2; g = GOND[nom]; r = []
    for p in boite(l, 1.0, 0.06, -l / 2, SENS[nom] * ouverte): q = tour((p[0] + g[0], p[1] + g[1], p[2] + g[2]), YAW); r.append((q[0] + 100, q[1] + 10, q[2] - 100))
    return r


CAISSE = [(q[0] + 100, q[1] + 10, q[2] - 100) for q in (tour((x, y + 0.7, z), YAW) for x, y, z in boite(4.6, 1.2, 1.6))]
ecart = lambda a, b: max(math.dist(p, q) for p, q in zip(a, b))
centre = lambda c: [sum(p[i] for p in c) / 8 for i in range(3)]


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("

    def pose(s, src, salon):
        html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", salon); f = s / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
        sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"

    class P2(Page):
        async def coins(self, n): return await self.ev(COIN % n)

        async def voir(self, n, cote, loin=4.2):      # en face du flanc, a 4 m, hors de la voiture
            q = tour((0.2, 0, cote * loin), YAW); y = math.radians(YAW + (0 if cote > 0 else 180)); s = await self.ev("(() => { const e = window.__v.scene.getObjectByName('Sol').matrixWorld.elements; return [e[12] - 100, e[13] - 9.5, e[14] + 100]; })()"); self.s = s
            await self.ev(f"window.__v.teleportTo([{q[0] + 100 + s[0]}, {10 + s[1]}, {q[2] - 100 + s[2]}], {y})"); await self.pg.wait_for_timeout(400); os.environ.get('DEBUG') and print(s, q, await self.ev('[window.__v.getWalk().pos, window.__v.camPos]'), await self.cible(n))

        async def cible(self, n, k=None):
            c = k or centre(await self.coins(n)); c = [c[i] + self.s[i] for i in range(3)]
            return await self.ev("(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(...p).project(v.camera), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })(%s)" % json.dumps(c))

        async def clic(self, n):
            await self.ev("document.getElementById('nameTag').hidden = true"); m = self.pg.mouse; await m.move(*await self.cible(n)); await m.down(); await self.pg.wait_for_timeout(900); await m.up(); await self.pg.wait_for_timeout(400); return await self.ev("(() => { const L = ['nameTag', 'regWin'].map(i => document.getElementById(i)).filter(t => t && !t.hidden); return { txt: L.map(t => t.textContent).join(' '), acts: L.flatMap(t => [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act)) }; })()")
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}; br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("--- page :", mode); s = tmp / ("port_" + mode); s.mkdir(); region(s / "reg.glb"); src = [s / "reg.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                url = pose(s, src, "port" + mode)
                P2.ouvrir = ouvre
                v = await P2().ouvrir(br, url); w = await P2().ouvrir(br, url, False); await w.voir("PorteNoeud", 1, 15)
                async def regle(nom, cote, bt, fin=True):
                    await v.voir(nom, cote); await v.clic(nom); b = await v.ev("document.querySelector('#nameTag [data-act=fine]').textContent"); b = b if "(on)" in b else await v.bouton("fine"); b = await v.clic(nom); b = await v.bouton("door") if "door:r" not in b["acts"] else b
                    b = await v.bouton(bt); n = await v.ev("window.__v.doorInfo().length - 1"); await v.attendre(True, n); return b
                async def rouvre(tag):      # le fichier de region ou les tuiles exportes, dans une page neuve
                    s2 = tmp / (tag + mode)
                    if mode == "un": s2.mkdir(); (s2 / "reg.glb").write_bytes(await v.export("pickExportFull()")); src2 = [s2 / "reg.glb"]
                    else:
                        r = await v.ev("(async () => { const r = await window.__v.exportModifiedTiles(); return r && r.blob ? Array.from(new Uint8Array(await r.blob.arrayBuffer())) : r; })()"); shutil.copytree(s, s2); (s2 / "index.html").unlink()
                        if isinstance(r, list):
                            Z = zipfile.ZipFile(io.BytesIO(bytes(r)))
                            for n in Z.namelist():
                                if n.endswith(".glb"): next(s2.glob("**/" + n.replace("-modifie", ""))).write_bytes(Z.read(n))
                        src2 = ["--tiles", s2 / "reg.tiles.json"]
                    return await P2().ouvrir(br, pose(s2, src2, tag + mode), True)
                D = lambda c, k: [math.dist(p, q) for p in c for q in k]      # la portiere par rapport a la caisse : ne depend pas de la place de la voiture
                async def juge(u, nom, a): x = D(await u.coins(nom), await u.coins("Caisse")); y = D(attendu(nom, a), CAISSE); return max(abs(p - q) for p, q in zip(x, y))
                await regle("PorteFermee", 1, "door:r"); u = await rouvre("ea"); n = await u.ev("window.__v.doorInfo().length"); rapport(n == 1, T("seul reglage : une portiere dessinee fermee : exportee"), n); await u.pg.close()
                await regle("PorteNoeud", 1, "door:r"); await regle("PorteSommets", -1, "door:l"); await v.ev("document.getElementById('nameTag').hidden = true")
                # voiture entiere deplacee
                await v.voir("PorteFermee", 1); await v.clic("PorteFermee"); await v.bouton("fine"); await v.clic("PorteFermee"); await v.bouton("take"); os.environ.get("CAPTURE") and await v.pg.screenshot(path=os.environ["CAPTURE"])
                for _ in range(3): await v.pg.click("#movePad [data-act=turnl]"); await v.pg.wait_for_timeout(120)
                await v.pg.click("#movePad [data-act=drop]"); await v.pg.wait_for_timeout(900)
                async def tout(u, quoi):
                    n = await u.ev("window.__v.doorInfo().length"); r = [round(await juge(u, x, 0), 3) if x else 0 for x in ("PorteNoeud", "PorteSommets", "PorteFermee")]; rapport(n == 3 and max(r) < 0.04, T(quoi + " : trois portieres, fermees, a leur place"), (n, r))
                u = await rouvre("eb"); await tout(u, "voiture deplacee, exportee"); await u.pg.close()
                # objet exporte seul, une portiere ouverte a cet instant, puis importe deux fois
                await v.ev("document.getElementById('nameTag').hidden = true")
                await v.clic("PorteFermee"); d = await v.export("pickExport()"); n = struct.unpack("<I", d[12:16])[0]; J = json.loads(d[20:20 + n]); L = [q for q in J["nodes"] if "oarDoor" in q.get("extras", {})]
                rapport(sorted(q["name"] for q in L) == ["PorteFermee", "PorteNoeud", "PorteSommets"], T("Exporter l'objet : ses trois portieres dans le fichier"), [q["name"] for q in L])
                NOEUDS = "(() => { const L = []; window.__v.scene.traverse(q => { if (q.userData.importRef) L.push(q); }); return L; })()"
                POINTS = """(async () => { const out = []; for (const g of %s) { g.updateWorldMatrix(true, true); const r = {}; g.traverse(o => { if (!o.isMesh) return; let q = o; while (q !== g && !/^(Porte|Caisse)/.test(q.name)) q = q.parent; if (q === g) return; const a = o.geometry.attributes.position, S = new Set(); for (let i = 0; i < a.count; i++) { const p = window.__v.camera.position.clone().fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld); S.add(p.toArray().map(x => x.toFixed(3)).join()); } r[q.name.replace(/_\\d+$/, '')] = [...S].map(x => x.split(',').map(Number)); }); out.push(r); } return out; })()""" % NOEUDS

                def juge2(r, nom, a):      # ecart, coins dans le desordre : distances triees a chaque coin de la caisse, triees
                    f = lambda c, k: sorted(sorted(math.dist(p, q) for q in k) for p in c); x, y = f(r[nom], r["Caisse"]), f(attendu(nom, a), CAISSE); return max(max(abs(p - q) for p, q in zip(m, n)) for m, n in zip(x, y)) if len(x) == len(y) and all(len(m) == len(n) for m, n in zip(x, y)) else (len(x), len(y), len(r["Caisse"]))
                for i in range(2):
                    q = tour((-14 + 8 * i, 0, 12), YAW); await v.ev(f"window.__v.teleportTo([{q[0] + 100 + v.s[0]}, {10 + v.s[1]}, {q[2] - 100 + v.s[2]}], 0)"); await v.pg.wait_for_timeout(300)
                    await v.ev("(async a => { await window.__v.importGLBFromFile(new File([new Uint8Array(a)], 'auto.glb')); })(%s)" % json.dumps(list(d))); await v.pg.wait_for_timeout(1500); await v.ev("window.__v.moving && window.__v.carryToggle()"); await v.pg.wait_for_timeout(900)
                R = await v.ev(POINTS); x = [[juge2(r, m, 0) for m in ("PorteNoeud", "PorteSommets", "PorteFermee")] for r in R]; I = await v.ev("window.__v.doorInfo()"); rapport(len(R) == 2 and max(sum(x, [])) < 0.04 and len(I) == 9, T("importe deux fois : portieres fermees, chacune la sienne"), (x, len(I)))
                await v.pg.wait_for_timeout(1500); R = await w.ev(POINTS); I = await w.ev("window.__v.doorInfo()"); rapport(len(R) == 2 and len(I) == 9, T("chez l'autre visiteur aussi"), (len(R), len(I)))
                # un clic ouvre la portiere importee, et elle seule
                R = await v.ev(POINTS); c = centre(R[1]["PorteFermee"]); k = centre(R[1]["Caisse"]); u0 = [c[0] - k[0], c[2] - k[2]]; f = 3.2 / math.hypot(*u0); await v.ev(f"window.__v.teleportTo([{c[0] + u0[0] * f}, {10 + v.s[1]}, {c[2] + u0[1] * f}], {math.atan2(u0[0], u0[1])})"); await v.pg.wait_for_timeout(500)
                await v.ev("document.getElementById('nameTag').hidden = true"); m = v.pg.mouse; q = await v.cible("", [c[i] - v.s[i] for i in range(3)]); os.environ.get("CAPTURE") and await v.pg.screenshot(path=os.environ["CAPTURE"]); await m.click(*q); await v.pg.wait_for_timeout(2500)
                R = await v.ev(POINTS); x = [[juge2(r, "PorteFermee", a) for a in (0, 60)] for r in R]; R = await w.ev(POINTS); y = [[juge2(r, "PorteFermee", a) for a in (0, 60)] for r in R]; rapport(x[1][1] < 0.05 and x[0][0] < 0.04, T("clic : la portiere importee s'ouvre de 60 degres, pas celle de la copie"), x); rapport(y[1][1] < 0.05 and y[0][0] < 0.04, T("chez l'autre visiteur aussi"), y)
                u = await rouvre("ec"); n = await u.ev("window.__v.doorInfo().length"); rapport(n == 9 and not u.o.errs, T("region ou tuiles exportees avec les copies : neuf portieres"), (n, u.o.errs)); await u.pg.close()
                rapport(not v.o.errs and not w.o.errs, T("aucune erreur de page"), (v.o.errs, w.o.errs)); await v.pg.close(); await w.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


async def ouvre(self, br, url, createur=True):
    self.o = await Onglet(br).ouvrir(url, init="window.__CREATOR__ = true" if createur else None, viewer=False, viewport={"width": 1100, "height": 750}); self.pg, self.ev = self.o.pg, self.o.ev
    await self.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await self.ev("window.__v.walking || window.__v.toggleWalk()"); await self.pg.wait_for_function("window.__v.walking && window.__v.getPresence().state === 'online' && window.__v.scene.getObjectByName('PorteNoeud')", timeout=30000)
    await self.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }"); await self.pg.wait_for_timeout(700); return self


if __name__ == "__main__":
    asyncio.run(main())
