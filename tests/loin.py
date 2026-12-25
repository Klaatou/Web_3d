#!/usr/bin/env python3
"""Tests 1.16.15 : objets gardes loin de la region (extras.far d'oar2glb.py : 1 a cote, 2 en altitude). Pas de convoar.

Meme region sans et avec une plate-forme a 1000 m et un decor a cote : meme centre (les zones posees ne bougent pas), vue cadree sur la region, en un seul GLB et en tuiles ; arrivee au sol sous la
plate-forme, meme demandee trop bas ; arrivee sur la plate-forme ; oars2site.py : centre pareil, journal d'une region a reprendre.
Lancer : python tests/loin.py (apres python build.py)"""
import json, struct, sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
sys.path.insert(0, str(ROOT / "tools"))
import oars2site as O
from pathlib import Path


def glb(path, noeuds):
    p = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; f = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
    b = b"".join(struct.pack("<3f", *q) for q in p) + struct.pack("<36H", *f)
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(noeuds)))}], "nodes": [dict({"name": n, "mesh": 0, "translation": t, "scale": e}, **({"extras": {"far": k}} if k else {})) for n, t, e, k in noeuds], "buffers": [{"byteLength": len(b)}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-.5] * 3, "max": [.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}]}
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)


base = [("Sol", [128, 20, -128], [256, 1, 256], 0), ("Tour", [60, 35, -60], [10, 30, 10], 0), ("Mur", [128, 22, -100], [10, 3, 1], 0)]
plus = base + [("Ciel", [128, 1000, -128], [60, 1, 60], 2), ("Colline", [300, 25, -128], [40, 10, 40], 1)]
site = tmp / "site"; site.mkdir(); env = dict(os.environ, PYTHONIOENCODING="utf-8")
for n, l in (("Sans", base), ("Avec", plus)): glb(tmp / (n + ".glb"), l)
a, b = O.mesurer_glb(tmp / "Sans.glb"), O.mesurer_glb(tmp / "Avec.glb"); rapport(a[0] == b[0], "oars2site : meme centre avec et sans les objets loin", (a[0], b[0]))
j = tmp / "x.log"
def jour(t): j.write_text(t, encoding="utf-8"); return O.objets_a_reprendre(j)
H, X, F = "[hors région] node 12 'Primitive [2, 3, 4]' à [10.0, 1500.0, -20.0] retiré\n", "[outside region] node 3 'x' at [10.0, 3.5e+17, -20.0] removed\n", O.FIN_OK + "\n"
rapport((jour(H + X), jour(H + F), jour(F + H + H.replace("12", "13")), jour(X), O.objets_a_reprendre(tmp / "absent")) == (1, 0, 2, 0, 0), "journal : region a reprendre, deja reprise, position cassee", (jour(H + X), jour(H + F)))
for n in ("Sans", "Avec"):
    for m in ("g", "t"):
        nom = n + m; (site / nom).mkdir(); src = tmp / (nom + ".glb"); src.write_bytes((tmp / (n + ".glb")).read_bytes()); e = ["--tiles", str(tmp / m / n / (nom + ".tiles.json"))] if m == "t" else [str(src)]
        if m == "t":
            r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(src), "--output", str(tmp / m / n), "--force", "--min", "64", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True, env=env); d = json.loads((tmp / m / n / (nom + ".tiles.json")).read_text(encoding="utf-8"))
            rapport(r.returncode == 0 and (d.get("top") == 50 if n == "Avec" else "top" not in d), nom + " : dessus de la region ecrit seulement s'il y a des objets en altitude", (d.get("top"), r.stdout[-300:]))
        r = subprocess.run([sys.executable, str(DIST / "glb2html.py")] + e + ["--shared-shell", str(site / "index.html"), "-o", str(site / nom / (nom + ".html"))] + vend, stdin=subprocess.DEVNULL, capture_output=True, env=env); rapport(r.returncode == 0, nom + " : region ecrite", (r.stdout + r.stderr).decode("utf-8", "replace")[-400:])
c = (site / "index.html").read_text(encoding="utf-8"); k = "const viewer = createViewer("; assert k in c; (site / "index.html").write_text(c.replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
http, port = serveur(site)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); V = {}; err = []
    for nom in ("Sansg", "Avecg", "Sanst", "Avect"):
        pg = br.new_page(viewport={"width": 700, "height": 500}); pg.on("pageerror", lambda e: err.append(str(e))); pg.goto(f"http://127.0.0.1:{port}/index.html?region={nom}/{nom}")
        pg.wait_for_function("window.__v && window.__v.model && document.getElementById('msg') === null", timeout=60000); pg.wait_for_function("window.__v.scene.getObjectByName('Mur')", timeout=30000)
        v = pg.evaluate("(() => { const v = window.__v; v.scene.updateMatrixWorld(true); const q = v.scene.getObjectByName('Mur').matrixWorld.elements; return { mur: [q[12], q[13], q[14]], cam: v.camera.position.toArray(), cible: v.controls.target.toArray() }; })()"); V[nom] = v
        if nom.startswith("Avec"):
            if os.environ.get("CAPTURE"): pg.screenshot(path=os.environ["CAPTURE"] + nom + ".png")
            x, y, z = v["mur"][0], v["mur"][1], v["mur"][2] - 20; g = []
            for h in (y + 1, y - 12, y + 980):
                pg.evaluate("p => window.__v.teleportTo(p, 0)", [x, h, z]); pg.wait_for_function("window.__v.walking", timeout=20000); pg.wait_for_timeout(500); g.append(round(pg.evaluate("window.__v.getWalk().pos")[1] - y, 1))
            rapport(g == [-1.5, -1.5, 978.5], nom + " : arrivee au sol sous la plate-forme, meme demandee sous le sol ; arrivee sur la plate-forme", g)
        pg.close()
    rapport(max(abs(q - r) for q, r in zip(V["Sansg"]["mur"], V["Avecg"]["mur"])) < 0.01 and V["Avecg"]["cam"][1] < 200, "un seul GLB : meme centre, la vue ne se cadre pas sur 1000 m de haut", V); rapport(max(abs(q - r) for q, r in zip(V["Sanst"]["mur"], V["Avect"]["mur"])) < 0.01 and V["Avect"]["cam"][1] < 500, "tuiles : la vue ne se cadre pas sur 1000 m de haut", V)
    rapport(not err, "aucune erreur de page", err); br.close()
http.kill()
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
