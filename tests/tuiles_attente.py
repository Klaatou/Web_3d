#!/usr/bin/env python3
"""Tests 1.16.18 : region en tuiles, budget plein : la tuile devant l'avatar arrete doit quand meme se charger (constat de Klaatou sur la plate-forme d'Island of Peace : « Chargement du sol »
sans fin, impossible d'avancer). Trois tuiles fabriquees a la main, cote a cote ; budget d'une seule, depassable de moitie (1.16.20). L'avatar marche de la premiere a la derniere ; sans marcher, rien ne se chasse en boucle.
Lancer : python tests/tuiles_attente.py (apres python build.py)"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def glb(path, x0):
    p = [(x, y, z) for x in (x0, x0 + 24) for y in (-1, 0) for z in (-10, 10)]; f = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
    b = b"".join(struct.pack("<3f", *q) for q in p) + struct.pack("<36H", *f)
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "Sol%d" % x0, "mesh": 0, "extras": {"ref": "Sol%d" % x0}}], "buffers": [{"byteLength": len(b)}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [x0, -1, -10], "max": [x0 + 24, 0, 10]}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}]}
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b); return path.stat().st_size


src, site = tmp / "src", tmp / "site"; (src / "reg.tiles").mkdir(parents=True); site.mkdir(); T = []
for i, x0 in enumerate((0, 24, 48)):
    n = glb(src / "reg.tiles" / ("T%d.glb" % i), x0); T.append({"file": "reg.tiles/T%d.glb" % i, "level": 1, "i": i, "j": 0, "min": [x0, -1, -10], "max": [x0 + 24, 0, 10], "bytes": n, "triangles": 700, "instances": 1})
(src / "reg.tiles.json").write_text(json.dumps({"version": 1, "generator": "test", "source": "reg.glb", "nodeRefs": 1, "extent": {"min": [0, -1, -10], "max": [72, 0, 10]}, "tiles": T}), encoding="utf-8")
r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), "--tiles", str(src / "reg.tiles.json"), "--shared-shell", str(site / "index.html"), "-o", str(site / "reg" / "reg.html"), "--no-sea", *map(str, vend)], stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
rapport(r.returncode == 0, "region fabriquee", (r.stdout + r.stderr).decode("utf-8", "replace")[-500:])
f = site / "reg" / "reg.config.json"; c = json.loads(f.read_text(encoding="utf-8")); c.update(tileMaxTriangles=1000); f.write_text(json.dumps(c), encoding="utf-8")
c = (site / "index.html").read_text(encoding="utf-8"); k = "const viewer = createViewer("; assert k in c; (site / "index.html").write_text(c.replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
http, port = serveur(site)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); pg = br.new_page(viewport={"width": 600, "height": 400}); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
    pg.goto(f"http://127.0.0.1:{port}/index.html?region=reg/reg#pos=16,0,0,-1.5708"); pg.wait_for_function("window.__v && window.__v.walking", timeout=60000); pg.wait_for_timeout(2500)
    S = "(() => { const s = window.__v.tilesState(); return [s.ready.length, s.log.length]; })()"; a = pg.evaluate(S); pg.wait_for_timeout(2500); b = pg.evaluate(S); rapport(a == [2, 2] and b == a, "arrete au milieu : la tuile voisine est chargee d'avance malgre le budget (1.16.20), rien ne se recharge en boucle", (a, b))
    pg.keyboard.down("ArrowUp"); ok = True
    try: pg.wait_for_function("window.__v.getWalk().pos[0] > 60", timeout=40000)
    except Exception: ok = False
    pg.keyboard.up("ArrowUp"); w = pg.evaluate("window.__v.getWalk().pos"); s = pg.evaluate(S); rapport(ok and abs(w[1]) < 0.1 and s[1] <= 8, "il marche jusqu'a la troisieme tuile, sur le sol", (w, s))
    # 1.16.20 : en vol, une tuile qui tarde n'arrete pas l'avatar ; a pied, si
    for vol in (False, True):
        q = br.new_page(viewport={"width": 600, "height": 400}); q.on("pageerror", lambda e: err.append(str(e))); q.route("**/T1.glb*", lambda x: x.abort())
        q.goto(f"http://127.0.0.1:{port}/index.html?region=reg/reg#pos=16,0,0,-1.5708"); q.wait_for_function("window.__v && window.__v.walking", timeout=60000); q.wait_for_timeout(800)
        if vol: q.evaluate("window.__v.toggleFly()"); q.wait_for_timeout(300)
        q.keyboard.down("ArrowUp"); q.wait_for_timeout(9000); q.keyboard.up("ArrowUp"); x = q.evaluate("window.__v.getWalk().pos[0]"); rapport(x > 30 if vol else 22 < x < 25, "tuile qui n'arrive pas, " + ("en vol : il continue" if vol else "a pied : il l'attend"), x); q.close()
    rapport(not err, "aucune erreur de page", err); br.close()
http.kill()
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
