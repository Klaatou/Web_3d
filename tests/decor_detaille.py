#!/usr/bin/env python3
"""Tests 1.16.21 : region en tuiles : reglage « Decor detaille » du cartouche Qualite, et detail charge devant la camera en vue globale (constat de Klaatou sur Island of Peace : premier plan en vue
d'ensemble, fond detaille). Douze tuiles fabriquees a la main en ligne, de 40 m et 2 000 000 triangles annonces chacune : la limite ordinaire (8 millions) en laisse quatre.
Lancer : python tests/decor_detaille.py (apres python build.py)"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def glb(path, x0):
    p = [(x0, 0, -10), (x0, 0, 10), (x0 + 40, 0, 10), (x0 + 40, 0, -10)]; b = b"".join(struct.pack("<3f", *q) for q in p) + struct.pack("<6H", 0, 1, 2, 0, 2, 3)
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": "Sol%d" % x0, "mesh": 0, "extras": {"ref": "Sol%d" % x0}}], "buffers": [{"byteLength": len(b)}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [x0, 0, -10], "max": [x0 + 40, 0, 10]}, {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}]}
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b); return path.stat().st_size


src, site = tmp / "src", tmp / "site"; (src / "reg.tiles").mkdir(parents=True); site.mkdir(); T = []
for i in range(12):
    n = glb(src / "reg.tiles" / ("T%02d.glb" % i), 40 * i); T.append({"file": "reg.tiles/T%02d.glb" % i, "level": 1, "i": i, "j": 0, "min": [40 * i, 0, -10], "max": [40 * i + 40, 0, 10], "bytes": n, "triangles": 2000000, "instances": 1})
(src / "reg.tiles.json").write_text(json.dumps({"version": 1, "generator": "test", "source": "reg.glb", "nodeRefs": 1, "extent": {"min": [0, 0, -10], "max": [480, 0, 10]}, "tiles": T}), encoding="utf-8")
r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), "--tiles", str(src / "reg.tiles.json"), "--shared-shell", str(site / "index.html"), "-o", str(site / "reg" / "reg.html"), "--no-sea", *map(str, vend)], stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
rapport(r.returncode == 0, "region fabriquee", (r.stdout + r.stderr).decode("utf-8", "replace")[-500:])
c = (site / "index.html").read_text(encoding="utf-8"); k = "const viewer = createViewer("; assert k in c; (site / "index.html").write_text(c.replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
http, port = serveur(site)
from playwright.sync_api import sync_playwright
PRET = "window.__v.tilesState().ready.map(f => Number(f.match(/T(\\d+)/)[1])).sort((a, b) => a - b)"
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); err = []

    def page(ctx, mem, frag=""):
        q = ctx.new_page(); q.on("pageerror", lambda e: err.append(str(e))); q.add_init_script("Object.defineProperty(navigator, 'deviceMemory', { get: () => %s });" % mem)
        q.goto(f"http://127.0.0.1:{port}/index.html?region=reg/reg" + frag); q.wait_for_function("window.__v && window.__v.tilesState().ready.length > 0", timeout=60000); q.wait_for_timeout(2500); return q
    val = "document.getElementById('qualDetail').value"
    ctx = br.new_context(viewport={"width": 900, "height": 600}); q = page(ctx, 8, "#pos=220,0,0,0"); a = q.evaluate(PRET)
    rapport(q.evaluate(val) == "2" and len(a) >= 7, "ordinateur : « Loin » par defaut, deux fois plus de tuiles detaillees", (q.evaluate(val), a))
    q.select_option("#qualDetail", "1"); q.wait_for_timeout(1500); b = q.evaluate(PRET); rapport(len(b) == 4 and 5 in b, "« Normal » : les plus lointaines partent, celle de l'avatar reste", b)
    q.wait_for_timeout(1500); rapport(q.evaluate(PRET) == b, "rien ne se recharge en boucle", q.evaluate(PRET))
    q.reload(); q.wait_for_function("window.__v && window.__v.tilesState().ready.length > 0", timeout=60000); q.wait_for_timeout(1500); rapport(q.evaluate(val) == "1", "choix retenu au rechargement", q.evaluate(val))
    q.select_option("#qualDetail", "3"); q.wait_for_timeout(2500); d = q.evaluate(PRET); rapport(len(d) > len(a), "« Tres loin » : encore davantage", (a, d)); ctx.close()
    ctx = br.new_context(viewport={"width": 900, "height": 600}); q = page(ctx, 4); rapport(q.evaluate(val) == "1", "moins de 8 Go de memoire : « Normal » par defaut", q.evaluate(val)); q.close(); ctx.close()
    ctx = br.new_context(viewport={"width": 900, "height": 600}, has_touch=True, is_mobile=True); q = page(ctx, 8); rapport(q.evaluate(val) == "1", "telephone : « Normal » par defaut", q.evaluate(val)); q.close(); ctx.close()
    # vue globale : camera basse a x = 60, cible a x = 300
    ctx = br.new_context(viewport={"width": 900, "height": 600}); q = page(ctx, 4)
    if q.evaluate("window.__v.walking"): q.evaluate("window.__v.toggleWalk()")
    pose = "(([x, y, t]) => { const v = window.__v; v.controls.target.set(t, 0, 0); v.camera.position.set(x, y, 0); v.controls.update(); })"
    q.evaluate(pose + "([60, 3, 300])"); q.wait_for_timeout(3500); a = q.evaluate(PRET); rapport(1 in a and 7 in a, "vue globale : le premier plan est detaille, la cible aussi", a)
    n0 = q.evaluate("window.__v.tilesState().log.length"); q.wait_for_timeout(2500); rapport(q.evaluate("window.__v.tilesState().log.length") == n0, "camera immobile : rien ne se recharge", n0)
    q.evaluate(pose + "([60, 120, 300])"); q.wait_for_timeout(3500); b = q.evaluate(PRET); rapport(7 in b and 1 not in b, "camera haute : la cible d'abord", b)
    rapport(not err, "aucune erreur de page", err); br.close()
http.kill()
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
