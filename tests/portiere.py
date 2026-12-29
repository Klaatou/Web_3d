#!/usr/bin/env python3
"""Tests 1.16.54 : portiere de voiture dessinee ouverte, reglages fins d'une porte, Alt + glisser autour du point clique (1.16.81 : centre).

 Une voiture de biais, deux portieres dessinees ouvertes : l'une tournee par son noeud, l'autre par ses sommets (sa boite est de travers, sa charniere n'est pas au bord). Un clic la referme dans l'axe et
 l'ouvre jusqu'a la place dessinee ; ouverture, place fermee et charniere au bouton ; l'autre visiteur, un arrivant, l'export et le retrait ; un seul GLB, puis tuiles. Une portiere dessinee fermee s'ouvre vers l'exterieur.
Non teste : Windows, Edge, une vraie voiture d'OpenSim. Lancer : python tests/portiere.py (apres python build.py)"""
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


def region(path, socle=False):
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
    tete.append(noeud("Voiture", (100, 10, -100), maille(boite(7, 0.2, 7)) if socle else None, YAW, e))
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(buf)}], "bufferViews": vues, "accessors": acc, "materials": [{"doubleSided": True, "pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.2, 0.2, 1]}}], "meshes": mesh, "nodes": nodes, "scenes": [{"nodes": tete}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(buf)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(buf), b"BIN\0") + buf)


def attendu(nom, ouverte):
    """coins dans la region : portiere fermee (dans l'axe), ou ouverte de `ouverte` degres"""
    l = 1.0 if nom == "PorteFermee" else 1.2; g = GOND[nom]; r = []
    for p in boite(l, 1.0, 0.06, -l / 2, SENS[nom] * ouverte): q = tour((p[0] + g[0], p[1] + g[1], p[2] + g[2]), YAW); r.append((q[0] + 100, q[1] + 10, q[2] - 100))
    return r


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
                for nom, cote, bt in (("PorteNoeud", 1, "door:r"), ("PorteSommets", -1, "door:l")):
                    await v.voir(nom, cote); d0 = await v.coins(nom); assert ecart(d0, attendu(nom, OUV)) < 0.01, d0
                    await v.clic(nom); os.environ.get("CAPTURE") and await v.pg.screenshot(path=os.environ["CAPTURE"]); b = await v.ev("document.querySelector('#nameTag [data-act=fine]').textContent"); b = b if "(on)" in b else await v.bouton("fine"); b = await v.clic(nom); b = await v.bouton("door") if "door:r" not in b["acts"] else b
                    b = await v.bouton(bt); n = await v.ev("window.__v.doorInfo().length - 1"); ok = await v.attendre(True, n); o = await v.coins(nom); rapport(ok and ecart(o, d0) < 0.03 and f"Ouverture : {OUV}°" in b["txt"], T(f"{nom} : ouverte jusqu'a la place dessinee, {OUV} degres"), (b["txt"], ecart(o, d0)))
                    b = await v.bouton("door:try"); ok = await v.attendre(False, n); f = await v.coins(nom); rapport(ok and ecart(f, attendu(nom, 0)) < 0.03, T(f"{nom} : fermee dans l'axe de la voiture, a sa charniere"), ecart(f, attendu(nom, 0)))
                    await v.pg.wait_for_timeout(900); x = await w.coins(nom); rapport(ecart(x, f) < 0.003, T(f"{nom} : meme place chez l'autre, a 3 mm pres"), ecart(x, f))
                    await v.bouton("door:f:10"); b = await v.bouton("door:f:-1"); await v.pg.wait_for_timeout(300); g = await v.coins(nom); rapport(ecart(g, attendu(nom, -9)) < 0.03, T(f"{nom} : place fermee + 10 puis - 1 degre, autour de la charniere"), ecart(g, attendu(nom, -9)))
                    await v.bouton("door:f:-10"); await v.bouton("door:f:1"); g = await v.coins(nom); rapport(ecart(g, f) < 0.003, T(f"{nom} : revenue"), ecart(g, f))
                    await v.bouton("door:o:-10"); await v.bouton("door:o:-10"); b = await v.bouton("door:o:1"); g = await v.coins(nom); rapport(f"Ouverture : {OUV - 19}°" in b["txt"] and ecart(g, attendu(nom, OUV - 19)) < 0.03, T(f"{nom} : ouverture au degre, montree aussitot"), (b["txt"], ecart(g, attendu(nom, OUV - 19))))
                    b = await v.bouton("door:t:2"); g2 = await v.coins(nom); q = math.dist(centre(g), centre(g2)); await v.bouton("door:t:-2"); g3 = await v.coins(nom); rapport(0.005 < q < 0.03 and ecart(g, g3) < 0.003, T(f"{nom} : charniere decalee de 2 cm, puis remise"), (q, ecart(g, g3)))
                    await v.bouton("door:u:2"); await v.bouton("door:try"); await v.attendre(False, n); g = await v.coins(nom); rapport(ecart(g, f) < 0.003, T(f"{nom} : la charniere ne change pas la place fermee"), ecart(g, f)); await v.pg.wait_for_timeout(900)
                    r = await brut(port, "port" + mode); wel = next(m for m in r if m.get("t") == "welcome"); L = [e["v"] for e in wel["objdoor"].values()]; rapport(any(len(q) == 9 and q[3] == OUV - 19 for q in L), T(f"{nom} : reglage garde par le serveur"), L); await v.ev("document.getElementById('nameTag').hidden = true")
                u = await P2().ouvrir(br, url, False); await u.pg.wait_for_timeout(1500); x = [ecart(await u.coins(n), attendu(n, 0)) for n in ("PorteNoeud", "PorteSommets")]; rapport(max(x) < 0.03, T("un arrivant les trouve fermees"), x); await u.pg.close()
                # portiere dessinee fermee : vers l'exterieur
                await v.voir("PorteFermee", 1); b = await v.clic("PorteFermee"); b = await v.bouton("door") if "door:r" not in b["acts"] else b; b = await v.bouton("door:r"); n = await v.ev("window.__v.doorInfo().length - 1"); await v.attendre(True, n); g = await v.coins("PorteFermee"); rapport("Ouverture : 60°" in b["txt"] and ecart(g, attendu("PorteFermee", 60)) < 0.05, T("dessinee fermee : 60 degres, vers l'exterieur"), (b["txt"], ecart(g, attendu("PorteFermee", 60))))
                # autre cote : repart de la place dessinee ; retrait
                await v.voir("PorteNoeud", 1); b = await v.clic("PorteNoeud"); b = await v.bouton("door") if "door:r" not in b["acts"] else b
                await v.bouton("door:l"); await v.pg.wait_for_timeout(1500); b = await v.bouton("door:r"); await v.pg.wait_for_timeout(1500); g = await v.coins("PorteNoeud"); rapport(ecart(g, attendu("PorteNoeud", OUV)) < 0.03, T("mauvais cote puis bon cote : meme resultat"), ecart(g, attendu("PorteNoeud", OUV)))
                # export
                import shutil, zipfile, io
                s2 = tmp / ("portb_" + mode)
                if mode == "un":
                    s2.mkdir(); (s2 / "reg.glb").write_bytes(await v.export("pickExportFull()")); src2 = [s2 / "reg.glb"]
                else:
                    Z = zipfile.ZipFile(io.BytesIO(bytes(await v.ev("(async () => { const r = await window.__v.exportModifiedTiles(); return Array.from(new Uint8Array(await r.blob.arrayBuffer())); })()")))); shutil.copytree(s, s2); (s2 / "index.html").unlink()
                    for n in Z.namelist():
                        if n.endswith(".glb"): next(s2.glob("**/" + n.replace("-modifie", ""))).write_bytes(Z.read(n))
                    src2 = ["--tiles", s2 / "reg.tiles.json"]
                u = await P2().ouvrir(br, pose(s2, src2, "portb" + mode), False); await u.pg.wait_for_timeout(1500); x = [ecart(await u.coins(n), attendu(n, 0)) for n in ("PorteNoeud", "PorteSommets")]; y = await u.ev("window.__v.doorInfo().length"); rapport(max(x) < 0.03 and y == 3, T("export : ecrites fermees, encore ouvrables"), (x, y)); await u.pg.close()
                # 1.16.59 : reglages dans une fenetre a part : titre qui la deplace, place gardee, elle reste quand l'avatar s'eloigne, × la ferme
                RG = "(() => { const e = document.getElementById('regWin'); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left, r.top, document.getElementById('nameTag').hidden]; })()"; m = v.pg.mouse; r0 = await v.ev(RG); await m.move(r0[0] + 30, r0[1] + 14); await m.down(); await m.move(r0[0] - 170, r0[1] + 94, steps=5); await m.up(); r1 = await v.ev(RG)
                if mode == "un" and os.environ.get("CAPTURE2"): await v.pg.screenshot(path=os.environ["CAPTURE2"])
                rapport(abs(r1[0] - r0[0] + 200) < 2 and abs(r1[1] - r0[1] - 80) < 2, T("reglages : fenetre deplacee par son titre"), (r0, r1)); P0 = await v.ev("window.__v.getWalk().pos")
                await v.ev("(() => { const w = window.__v.getWalk(); window.__v.teleportTo([w.pos[0], w.pos[1], w.pos[2] + 2], w.yaw || 0); })()"); await v.pg.wait_for_timeout(600); x = await v.ev(RG); a0 = await v.ev("window.__v.doorInfo().map(d => JSON.stringify(d))"); b = await v.bouton("door:o:-1"); a1 = await v.ev("window.__v.doorInfo().map(d => JSON.stringify(d))"); y = await v.ev(RG); await v.bouton("door:o:1")
                rapport(x and y and x[2] and y[2] and a0 != a1, T("avatar eloigne, bulle fermee : la fenetre regle encore la porte"), (x, y, a0 == a1)); await v.ev("(p => window.__v.teleportTo(p, 0))(%s)" % json.dumps(P0)); await v.pg.wait_for_timeout(400)
                await v.bouton("regclose"); x = await v.ev(RG); await v.voir("PorteNoeud", 1); await v.clic("PorteNoeud"); await v.bouton("door"); y = await v.ev(RG); rapport(x is None and y and abs(y[0] - r1[0]) < 2 and abs(y[1] - r1[1]) < 2, T("fermee par ×, rouverte a la meme place"), (x, y, r1))
                b = await v.bouton("door:off"); await v.pg.wait_for_timeout(900); g = await v.coins("PorteNoeud"); x = await w.coins("PorteNoeud"); rapport(ecart(g, attendu("PorteNoeud", OUV)) < 0.01 and ecart(x, g) < 0.003, T("Ne plus ouvrir : la place dessinee, chez l'autre aussi"), (ecart(g, attendu("PorteNoeud", OUV)), ecart(x, g)))
                if mode == "un":
                    print("--- Alt + glisser"); await v.ev("document.getElementById('nameTag').hidden = true"); await v.ev("window.__v.setView('free')"); await v.pg.wait_for_timeout(400); m = v.pg.mouse; c = centre(await v.coins("PorteFermee")); A0 = await v.ev("window.__v.getWalk().pos")
                    q = await v.cible("", c); k0 = await v.ev("window.__v.camPos"); await v.pg.keyboard.down("Alt"); await m.move(*q); await m.down()
                    for i in range(1, 13): await m.move(q[0] + 25 * i, q[1] + 6 * i); await v.pg.wait_for_timeout(20)
                    await m.up(); await v.pg.wait_for_timeout(300); k1 = await v.ev("window.__v.camPos"); q1 = await v.cible("", c); W = [c[i] + v.s[i] for i in range(3)]
                    rapport(math.dist(k0, k1) > 1.5 and abs(math.dist(k0, W) - math.dist(k1, W)) < 0.12 and math.dist(q1, (550, 375)) < 14, "1.16.81 : la camera tourne autour du point clique, venu au centre de la vue", (math.dist(k0, k1), math.dist(k0, W), math.dist(k1, W), q, q1))
                    for _ in range(3): await m.wheel(0, -100); await v.pg.wait_for_timeout(60)
                    k2 = await v.ev("window.__v.camPos"); rapport(math.dist(k2, W) < 0.75 * math.dist(k1, W), "Alt + molette : s'en approche", (math.dist(k1, W), math.dist(k2, W)))
                    await m.click(*await v.cible("", c)); await v.pg.wait_for_timeout(200); k3 = await v.ev("window.__v.camPos"); await v.pg.keyboard.up("Alt"); rapport(math.dist(k2, k3) < 0.01, "Alt + clic sur un objet, en camera libre : la camera ne repart pas derriere l'avatar", math.dist(k2, k3)); rapport(math.dist(A0, await v.ev("window.__v.getWalk().pos")) < 0.01, "l'avatar n'a pas bouge")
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
