#!/usr/bin/env python3
"""Tests 1.16.56 : voiture d'exposition sur un socle qui tourne.

 Le socle est la partie principale de l'objet (celle qui tourne). Efface en mode Element : la voiture s'arrete, a sa place du fichier, chez l'autre visiteur aussi ; exportee seule, elle n'a plus ni socle ni
 rotation ; region ou tuiles exportees : pas davantage. Rendue pilotable, son avant suit l'axe de la voiture, meme quand le fichier l'a figee de biais, et se regle au degre. Un GLB passe par Blender
 (reglages rendus en texte Python) garde ses portes et son vehicule. Un GLB, puis tuiles.
Non teste : Windows, Edge, une vraie voiture d'OpenSim ; Blender lui-meme (essaye a part, 5.0). Lancer : python tests/socle.py (apres python build.py)"""
import io, shutil, zipfile
import asyncio, functools, http.server, json, math, os, struct, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from asseoir import Page, Handler
from portes_createur import brut

from portiere import YAW, COIN, tour, boite, region, ecart, centre


def lire(d): n = struct.unpack("<I", d[12:16])[0]; return json.loads(d[20:20 + n]), d[20 + n:]


def ecrire(J, reste): js = json.dumps(J).encode(); js += b" " * (-len(js) % 4); return struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(reste)) + struct.pack("<I4s", len(js), b"JSON") + js + reste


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
                T = lambda x: f"[{mode}] " + x; print("--- page :", mode); s = tmp / ("port_" + mode); s.mkdir(); region(s / "reg.glb", True); J, r0 = lire((s / "reg.glb").read_bytes()); N = {q["name"]: q for q in J["nodes"]}; N["PorteNoeud"]["extras"] = {"oarDoor": {"k": "q", "d": 0.9, "m": {"c": [0, 0, 0], "s": [[0, 0, 0, 0, 0, 0, 0, 1], [0.9, 0, 0, 0, 0, 0.5, 0, 0.8660254]]}, "t": 1}}; N["PorteSommets"]["extras"] = {"oarDoor": {"k": "r", "d": 0.9, "m": {"c": [0, 0, 0], "s": [[0, 0, 0, 0, 0, 0, 0, 1], [0.9, 0, 0, 0, 0, 0.5, 0, 0.8660254]]}, "t": 1}}; N["Voiture"]["extras"] = {"spin": [0, 0.15, 0]}; N["PorteFermee"]["extras"] = {"oarDoor": {"k": "p", "d": 0.9, "m": {"c": [0, 0, 0], "s": [[0, 0, 0, 0, 0, 0, 0, 1], [0.9, 0, 0, 0, 0, 0.5, 0, 0.8660254]]}, "t": 1, "snd": {"open": ["", 0.5], "close": ["", 0.5]}}}; (s / "reg.glb").write_bytes(ecrire(J, r0)); src = [s / "reg.glb"]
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
                CAP = "(() => { const o = window.__v.scene.getObjectByName('Voiture'), e = (o.updateWorldMatrix(true, false), o.matrixWorld.elements); return Math.atan2(-e[2], e[0]) * 180 / Math.PI; })()"
                w = await P2().ouvrir(br, url, False); await w.voir("Caisse", 1, 12); await v.voir("Caisse", 1, 5.5); a0 = await v.ev(CAP); await v.pg.wait_for_timeout(1500); a1 = await v.ev(CAP); rapport(abs(a1 - a0) > 2, T("la voiture tourne avec son socle"), (a0, a1))

                async def clicen(pt):       # clic long sur un point de la region
                    await v.ev("document.getElementById('nameTag').hidden = true"); m = v.pg.mouse; await m.move(*await v.cible("", pt)); await m.down(); await v.pg.wait_for_timeout(900); await m.up(); await v.pg.wait_for_timeout(400)
                    return await v.ev("(() => { const L = ['nameTag', 'regWin'].map(i => document.getElementById(i)).filter(t => t && !t.hidden); return { txt: L.map(t => t.textContent).join(' '), acts: L.flatMap(t => [...t.querySelectorAll('button[data-act]')].map(b => b.dataset.act)) }; })()")
                q = tour((0.2, 0, 2.6), YAW); SO = [q[0] + 100, 10.1, q[2] - 100]; FL = tour((1.6, 0, 0.8), YAW); FL = [FL[0] + 100, 10.7, FL[2] - 100]
                await clicen(SO); await v.bouton("fine"); b = await clicen(SO); os.environ.get("CAPTURE") and await v.pg.screenshot(path=os.environ["CAPTURE"]); b = await v.bouton("delete"); await v.pg.wait_for_timeout(1600)
                a0, b0 = await v.ev(CAP), await w.ev(CAP); await v.pg.wait_for_timeout(900); a1 = await v.ev(CAP); rapport(abs(a0 - YAW) < 0.1 and abs(a1 - a0) < 1e-6 and abs(b0 - YAW) < 0.1, T("socle efface : la voiture s'arrete a sa place du fichier, chez l'autre aussi"), (a0, a1, b0, b["txt"][:60]))
                b = await clicen(FL); b = await v.bouton("fine"); b = await clicen(FL); b = await v.bouton("pil"); b = await v.bouton("pil:car"); x = await v.ev("window.__v.pilInfo()"); AV = lambda f, y: abs((math.degrees(math.atan2(-f[2], f[0])) + y + 90) % 180 - 90)
                rapport(len(x) == 1 and AV(x[0]["f"], 0) < 1, T("rendue pilotable : l'avant dans l'axe de la voiture"), x); f0 = x[0]["f"]
                await v.bouton("pil:r:10"); await v.bouton("pil:r:-1"); x = await v.ev("window.__v.pilInfo()"); g = (math.degrees(math.atan2(-x[0]["f"][2], x[0]["f"][0]) - math.atan2(-f0[2], f0[0])) + 180) % 360 - 180; rapport(abs(g - 9) < 0.2, T("avant regle : + 10 puis - 1 degre"), g); b = await v.bouton("pil:car"); x = await v.ev("window.__v.pilInfo()"); rapport(math.dist(x[0]["f"], f0) < 0.01, T("recliquer Voiture : l'avant est refait, du meme cote"), (x[0]["f"], f0))
                # voiture arrondie, retroviseurs, vitre ouverte d'un cote, ombre carree de travers : l'axe a 1 degre pres
                C = [(2.25 * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), k * 0.95 * math.copysign(abs(math.sin(t)) ** 0.5, math.sin(t))) for t in [i * math.pi / 400 for i in range(800)] for k in (0.6, 0.8, 1)] + [(0.7 + i / 300, s * (0.95 + i / 200)) for i in range(40) for s in (1, -1)]
                O = [(0.6 - i / 500 * 0.5, 0.95 + i / 500 * 1.1) for i in range(500)] + [tour((a, 0, b), 30)[::2] for a in (-2.6, 2.6) for b in (-2.6, 2.6)]
                x = [((math.degrees(await v.ev("window.__v.pilAxe(%s)" % json.dumps([c for p in Q for q in [tour((p[0], 0, p[1]), -g)] for c in (q[0], q[2])]))) - g) + 90) % 180 - 90 for g in (0, 3, 17, 40, 73, 121) for Q in (C, C + O)]; rapport(max(map(abs, x)) < 1, T("l'axe d'une voiture arrondie, seule ou avec une vitre ouverte et une ombre"), [round(e, 2) for e in x])
                b = await clicen(FL); d = await v.export("pickExport()"); J, r0 = lire(d); L = [n.get("name", "") for n in J["nodes"]]; S = J["scenes"][0].get("extras", {}); ac = J["accessors"]
                rapport("Caisse" in L and not any("Voiture" in n for n in L) and not any("spin" in n.get("extras", {}) for n in J["nodes"]) and "PorteFermee" in L, T("objet exporte : ni socle ni rotation, sa portiere"), L)
                rapport("vehicle" in S and AV(S["vehicle"]["f"], -YAW) < 1, T("objet exporte : son avant est celui de la voiture"), S)
                if os.environ.get("GARDE"): open(os.environ["GARDE"], "wb").write(d)
                # le meme, rendu par Blender : reglages en texte Python
                for n in J["nodes"]:
                    if "oarDoor" in n.get("extras", {}): n["extras"]["oarDoor"] = repr(n["extras"]["oarDoor"])
                J["scenes"][0]["extras"]["vehicle"] = repr(S["vehicle"]); J["asset"].pop("extras", None); n0 = await v.ev("window.__v.doorInfo().length"); v0 = await v.ev("window.__v.pilInfo().length")
                q = tour((-14, 0, 12), YAW); await v.ev(f"window.__v.teleportTo([{q[0] + 100 + v.s[0]}, {10 + v.s[1]}, {q[2] - 100 + v.s[2]}], 0)"); await v.pg.wait_for_timeout(300)
                IMP = "(async a => { const r = await window.__v.importGLBFromFile(new File([new Uint8Array(a)], 'auto.glb')); return r && r.error; })(%s)"; IP = "(() => { let g = null; window.__v.scene.traverse(o => { if (o.userData.importRef) g = o; }); return g; })()"
                e = await v.ev(IMP % json.dumps(list(ecrire(J, r0)))); await v.pg.wait_for_timeout(1500); await v.ev("window.__v.moving && window.__v.carryToggle()"); n1 = await v.ev("window.__v.doorInfo().length"); x = await v.ev("(g => g.userData.vehicle ? g.userData.vehicle.t : null)(%s)" % IP); rapport(not e and n1 == n0 + 3 and x == "car", T("passe par Blender : portiere et vehicule relus"), (e, n0, n1, x))
                # 1.16.59 : J sur la voiture importee : bulle ouverte sans la regarder, puis sans bulle a cote d'elle ; trop loin : refus
                CI = "(g => { g.updateWorldMatrix(true, true); let k = null; g.traverse(o => { if (o.name === 'Caisse') k = o; }); if (!k.isMesh) k = k.children[0]; k.geometry.computeBoundingSphere(); return k.geometry.boundingSphere.center.clone().applyMatrix4(k.matrixWorld).toArray(); })(%s)" % IP; DR = "(() => { const i = window.__v.driveInfo; return i ? i.gears ? i.gears.length : 1 : 0; })()"; TO = "(() => { const t = document.getElementById('toast'); return t.hidden ? '' : t.textContent; })()"
                async def cote(k, cap): c = await v.ev(CI); await v.ev(f"window.__v.teleportTo([{c[0]}, {10 + v.s[1]}, {c[2] + k}], {cap})"); await v.pg.wait_for_timeout(600); return c
                c = await cote(4.5, 0); b = await clicen([c[i] - v.s[i] for i in range(3)]); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900); x = await v.ev(DR); rapport("drive" in b["acts"] and x == 4, T("J, bulle ouverte sur la voiture importee : au volant"), (b, x, await v.ev(TO))); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900)
                await cote(4, math.pi); await v.ev("document.getElementById('nameTag').hidden = true"); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900); x = await v.ev(DR); rapport(x == 4, T("J a cote d'elle, sans la regarder : au volant"), (x, await v.ev(TO))); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900)
                await cote(30, math.pi); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(600); x = await v.ev(DR); rapport(x == 0, T("J a 30 m : rien"), (x, await v.ev(TO)))
                # 1.16.59 : siege regle et garde, re-exportee, importee pendant que la premiere est encore choisie : conduisible, siege garde
                c = await cote(4.5, 0); b = await clicen([c[i] - v.s[i] for i in range(3)]); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900); await v.ev("(() => { const a = window.__v; for (let i = 0; i < 3; i++) a.adjustStep(1, 0, 0); a.adjustKeep(); })()"); s1 = (await v.ev("window.__v.pilInfo()"))[-1]["s"]; await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900)
                c = await cote(4.5, 0); P1 = [c[i] - v.s[i] for i in range(3)]; await clicen(P1); d2 = await v.export("pickExport()"); s2 = lire(d2)[0]["scenes"][0]["extras"]["vehicle"].get("seat"); e = await v.ev(IMP % json.dumps(list(d2))); await v.pg.wait_for_timeout(1500); await v.ev("window.__v.moving && window.__v.carryToggle()"); await v.pg.wait_for_timeout(500)
                await cote(4.5, 0); b1 = await clicen(P1); await v.bouton("delete"); await v.pg.wait_for_timeout(1500); b = await clicen(P1); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900); x = await v.ev(DR)
                rapport(not e and s1 and s2 and math.dist(s1, s2) < 0.01 and "auto_2" in b["txt"] + "auto_2" * (b["txt"] != b1["txt"]) and x == 4, T("re-exportee puis importee a cote de la premiere : au volant, siege garde"), (e, s1, s2, b["txt"], x, await v.ev(TO))); await v.pg.keyboard.press("j"); await v.pg.wait_for_timeout(900); v0 = await v.ev("window.__v.pilInfo().length")
                # figee de biais, sans reglage de vehicule
                J["scenes"][0]["extras"].pop("vehicle"); q = tour((6, 0, 14), YAW); await v.ev(f"window.__v.teleportTo([{q[0] + 100 + v.s[0]}, {10 + v.s[1]}, {q[2] - 100 + v.s[2]}], 0)"); await v.pg.wait_for_timeout(300); await v.ev(IMP % json.dumps(list(ecrire(J, r0)))); await v.pg.wait_for_timeout(1500); await v.ev("window.__v.moving && window.__v.carryToggle()"); await v.pg.wait_for_timeout(400)
                c = await v.ev("(g => { g.updateWorldMatrix(true, true); let k = null; g.traverse(o => { if (o.name === 'Caisse') k = o; }); if (!k.isMesh) k = k.children[0]; k.geometry.computeBoundingSphere(); return k.geometry.boundingSphere.center.clone().applyMatrix4(k.matrixWorld).toArray(); })(%s)" % IP); b = await clicen([c[i] - v.s[i] for i in range(3)]); b = await v.bouton("pil"); b = await v.bouton("pil:car"); x = await v.ev("window.__v.pilInfo()"); rapport(len(x) == v0 + 1 and AV(x[-1]["f"], -YAW) < 1.5, T("voiture figee de biais dans son fichier : l'avant suit quand meme son axe"), x)
                if mode == "un":
                    J2, _ = lire(await v.export("pickExportFull()")); M = {n.get("name"): n for n in J2["nodes"]}; rapport("Voiture" in M and "mesh" not in M["Voiture"], T("region exportee : le socle n'y est plus"), M.get("Voiture"))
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
