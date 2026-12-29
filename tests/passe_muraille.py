#!/usr/bin/env python3
"""Tests 1.16.82 : passe-muraille, et orbe de danse a bascule.

 1. passe-muraille : un mur arrete, puis plus ; etage et escalier portent toujours ; 1.16.83 : rien ne change a l'ecran, sauf l'etiquette du mode, qui le coupe d'un clic ;
    l'autre visiteur n'est pas concerne ; coupe en quittant la promenade ; un GLB, puis tuiles ;
 2. orbe : premier clic : posee, pas gardee d'office ; second clic : effacee chez tous, plus rien dans « Modifies » ; un arrivant n'en voit rien ; une danseuse s'arrete ; troisieme clic : reposee.
Non teste : Windows, Edge, telephone, carte graphique.   Lancer : python tests/passe_muraille.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, shutil, struct, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from asseoir import Page, Handler, W
from danse import INF

VERT, ROUGE, BLEU, GRIS = range(4)


def region(path):
    """maison : sol gris, mur rouge devant, cube bleu derriere le mur, etage vert a 3 m, escalier vert a cote"""
    c = [(x, y, z) for z in (-0.5, 0.5) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
    blob = struct.pack("<24f", *[v for p in c for v in p]) + struct.pack("<36H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5); L = []
    def b(nom, m, pos, t): L.append({"name": nom, "mesh": m, "translation": list(pos), "scale": list(t)})
    b("Sol", GRIS, (100, 9.5, -100), (60, 1, 60)); b("Door", ROUGE, (90, 11, -100), (1, 2, 0.1)); b("Mur", ROUGE, (100, 11.5, -100), (8, 3, 0.2)); b("Cube", BLEU, (100, 11, -103), (2, 2, 2)); b("Etage", VERT, (100, 13.1, -104), (8, 0.2, 7.8))
    for i in range(10): b(f"Marche{i}", VERT, (106, 10.15 + 0.3 * i, -95 - 0.4 * i), (2, 0.3, 0.4))
    col = [(0.1, 0.8, 0.1), (0.9, 0.05, 0.05), (0.05, 0.05, 0.9), (0.5, 0.5, 0.5)]
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [*k, 1], "metallicFactor": 0}} for k in col], "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": i}]} for i in range(4)],
         "nodes": L, "scenes": [{"nodes": list(range(len(L)))}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


# part de l'image ou domine chaque couleur (rouge, vert, bleu), dans un carre au centre
COUL = """() => { const v = window.__v, r = v.renderer, c = r.domElement; r.render(v.scene, v.camera); const k = document.createElement('canvas'); k.width = 120; k.height = 120; const x = k.getContext('2d'); x.drawImage(c, (c.width - 120) / 2, (c.height - 120) / 2, 120, 120, 0, 0, 120, 120);
  const d = x.getImageData(0, 0, 120, 120).data, n = [0, 0, 0]; for (let i = 0; i < d.length; i += 4) { const a = [d[i], d[i + 1], d[i + 2]], m = Math.max(...a), j = a.indexOf(m); if (m > 1.4 * Math.max(...a.filter((q, l) => l !== j))) n[j]++; } return n.map(q => Math.round(q / 144) / 100); }"""


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in os.environ.get("MODES", "un tuiles").split():
                T = lambda x: f"[{mode}] " + x; print("---", mode); s = tmp / ("mur_" + mode); s.mkdir(); region(s / "reg.glb"); src = [s / "reg.glb"]; shutil.copytree(DIST / "avatars", s / "avatars")
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "mur" + mode, "--no-sea"); f = s / "index.html"; t = f.read_text(encoding="utf-8"); assert a in t; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
                sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                v = await Page().ouvrir(br, url, True); w = await Page().ouvrir(br, url, False); dort = v.pg.wait_for_timeout
                mur = await v.ev("(() => { const o = window.__v.scene.getObjectByName('Mur'); o.updateWorldMatrix(true, false); return o.getWorldPosition(window.__v.camera.position.clone()).toArray(); })()"); sol = mur[1] - 1.5
                async def va(x, dx, dy, dz, yaw=0):
                    await x.ev("([q, y]) => window.__v.teleportTo(q, y)", [[mur[0] + dx, sol + dy, mur[2] + dz], yaw]); await x.ev("window.__v.setView('fps')"); await dort(600)
                async def avance(x, ms):
                    await x.pg.keyboard.down("ArrowUp"); await dort(ms); await x.pg.keyboard.up("ArrowUp"); await dort(250); return (await x.ev(W))["p"]
                await va(v, 0, 0, 2); q = await avance(v, 1500); n0 = await v.ev(COUL); rapport(q[2] > mur[2] and n0[0] > 0.9, T("sans : le mur arrete, et cache tout"), (q, mur, n0))
                await va(v, 0, 0, 3); await v.ev("document.getElementById('murBtn').click()"); await dort(2500); n1 = await v.ev(COUL); b = await v.ev("document.getElementById('murBtn').getAttribute('aria-pressed')"); rapport(b == "true" and n1[0] > 0.9, T("avec : le mur garde son apparence"), (n0, n1)); e = await v.ev("[!document.getElementById('murOn').hidden, document.getElementById('murOn').textContent, document.getElementById('statusRest').textContent]"); rapport(e[0] and "Passe-muraille" in e[1] and "passe-muraille" in e[2], T("etiquette et ligne d'etat"), e)
                if os.environ.get("CAPTURE"):
                    await va(v, 5, 0, 9, 0.35); await v.ev("window.__v.setView('tps')"); await dort(900); await v.pg.screenshot(path=os.environ["CAPTURE"] + mode + ".png"); await va(v, 0, 0, 3)
                q = await avance(v, 1500); rapport(q[2] < mur[2] - 0.5 and abs(q[1] - sol) < 0.05, T("il traverse, au niveau du sol"), (q, mur))
                q = await avance(w, 10); await va(w, 1, 0, 2); q = await avance(w, 1500); rapport(q[2] > mur[2] and not await w.ev("window.__v.noWalls"), T("l'autre visiteur reste arrete par le mur"), q)
                await va(v, 6, 0, 6.2); await v.pg.keyboard.down("ArrowUp"); hs = []
                for _ in range(16): await dort(120); hs.append((await v.ev(W))["p"][1] - sol)
                await v.pg.keyboard.up("ArrowUp"); rapport(max(hs) > 2.3, T("l'escalier porte toujours"), [round(h, 2) for h in hs])
                await va(v, 0, 3.3, -3); q = (await v.ev(W))["p"]; await v.ev("window.__v.getWalk()"); rapport(abs(q[1] - sol - 3.2) < 0.06, T("l'etage porte toujours"), (q, sol))
                await v.pg.mouse.move(550, 300); await v.pg.mouse.down(); await v.pg.mouse.move(550, 640, steps=6); await v.pg.mouse.up(); await dort(400); n2 = await v.ev(COUL); rapport(n2[1] > 0.9, T("l'etage reste plein, vu d'en haut"), n2)
                await va(v, 0, 0, 1, math.pi); await v.ev("window.__v.setView('tps')"); await dort(600); d1 = await v.ev("window.__v.camPos"); await v.pg.click("#murOn"); await dort(600); d2 = await v.ev("window.__v.camPos"); rapport(math.dist(d1, d2) < 0.05, T("3e personne : la camera se comporte comme sans"), (d1, d2, mur)); rapport(await v.ev("[window.__v.noWalls, document.getElementById('murOn').hidden]") == [False, True], T("un clic sur l'etiquette coupe le mode"))
                await va(v, 0, 0, 2); n3 = await v.ev(COUL); q = await avance(v, 1200); rapport(n3[0] > 0.9 and q[2] > mur[2], T("coupe : le mur arrete de nouveau"), (n3, q))
                await v.ev("document.getElementById('murBtn').click()"); await v.ev("window.__v.toggleWalk()"); await dort(400); x = await v.ev("window.__v.noWalls"); await v.ev("window.__v.toggleWalk()"); await v.pg.wait_for_function("window.__v.walking"); rapport(x is False and not await v.ev("window.__v.noWalls"), T("coupe en quittant la promenade"))
                # orbe
                await va(v, 0, 0, 8); await va(w, 2, 0, 8); B = "document.getElementById('orbeBtn')"; await dort(1200); await v.ev(B + ".click()"); await w.pg.wait_for_function("window.__v.danceInfo().objs.length === 1 && !!window.__v.scene.getObjectByName('boule')", timeout=15000); await dort(1300)
                k = await v.ev("window.__v.modsList().map(m => [m.ref.replace('import:', '').slice(0, 12), m.keep])"); x = await v.ev(B + ".textContent"); rapport(k == [["import_orbe_", False]] and "Retirer" in x, T("orbe posee, pas gardee d'office, le bouton propose de la retirer"), (k, x))
                await w.ev("window.__v.danceStop()"); r = await v.ev("window.__v.danceInfo().objs[0][0]"); await w.ev("r => window.__v.danceClic(r)", r); await dort(900); d = [await w.ev("window.__v.danceInfo().moi"), await v.ev("window.__v.danceInfo().peers")]
                await v.ev(B + ".click()"); await dort(1500); VU = "(() => { let r = false; window.__v.scene.traverse(x => { if (x.name !== 'boule') return; let o = x, n = true; while (o) { if (!o.visible) n = false; o = o.parent; } r = r || n; }); return r; })()"; g = [await x.ev(VU) for x in (v, w)]; k = await v.ev("window.__v.modsList()"); rapport(g == [False, False] and k == [], T("second clic : effacee chez tous, rien dans « Modifies »"), (g, k))
                rapport(d[0] == r and d[1] == ["salsa"] and await w.ev("window.__v.danceInfo().moi") == "", T("la danseuse s'arrete"), (d, await w.ev(INF)))
                u = await Page().ouvrir(br, url, False); await dort(1500); i = await u.ev(INF); rapport(i["objs"] == [] and not await u.ev(VU), T("un arrivant n'en voit rien"), i); await u.pg.close()
                await v.ev(B + ".click()"); await w.pg.wait_for_function(VU, timeout=15000); rapport(await v.ev("window.__v.orbes") == 1, T("troisieme clic : reposee"))
                faux = [x for x in v.o.errs + w.o.errs if "404" not in x]; rapport(not faux, T("aucune erreur de page"), faux[:3]); await v.pg.close(); await w.pg.close(); sv.shutdown()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
