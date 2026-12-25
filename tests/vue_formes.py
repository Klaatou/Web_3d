#!/usr/bin/env python3
"""1.16.23 : vue d'ensemble : une forme qui se répète (même recopiée dans le fichier, même à une autre taille) est écrite une seule fois, et la page en pose toutes les copies au bon endroit.
Prérequis : pip install pillow playwright. Lancer : python tests/vue_formes.py (après python build.py)"""
import array, io, json, math, os, shutil, struct, subprocess, sys
os.environ["WEB3D_LANG"] = "fr"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from PIL import Image, ImageDraw


def tour(n, h, l=1.0, p=1.0):
    """vase de n x n cases, dentelé et sans symétrie, de hauteur h, élargi de l et p"""
    P, I = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            a, r = i / n * 2 * math.pi, 2 + math.sin(j / n * 5) + 0.4 * math.cos(3 * i / n * 2 * math.pi)
            P += (r * math.cos(a) * l + (0.8 * l if i < n / 4 else 0), j / n * h, r * math.sin(a) * p)
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i; I += (k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2)
    U = [v for j in range(n + 1) for i in range(n + 1) for v in (i / n * 0.98, j / n * 0.98)]
    return P, U, I


b = io.BytesIO(); im = Image.new("RGBA", (128, 128), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for i in range(4):
    for k in range(4): d.rectangle((i * 32 + 4, k * 32 + 4, i * 32 + 27, k * 32 + 27), fill=(0, 200, 0, 255))
im.save(b, "PNG"); PNG = b.getvalue()


def ecrire(path, meshes, noeuds):
    blob, vues, acc, ms = bytearray(), [], [], []

    def vue(x):
        blob.extend(bytes(-len(blob) % 4)); vues.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(x)}); blob.extend(x); return len(vues) - 1
    for (P, U, I), mat in meshes:
        a = len(acc)
        acc.extend([{"bufferView": vue(array.array("f", P).tobytes()), "componentType": 5126, "count": len(P) // 3, "type": "VEC3", "min": [min(P[k::3]) for k in range(3)], "max": [max(P[k::3]) for k in range(3)]},
                    {"bufferView": vue(array.array("f", U).tobytes()), "componentType": 5126, "count": len(U) // 2, "type": "VEC2"}, {"bufferView": vue(array.array("H", I).tobytes()), "componentType": 5123, "count": len(I), "type": "SCALAR"}])
        ms.append({"primitives": [{"attributes": {"POSITION": a, "TEXCOORD_0": a + 1}, "indices": a + 2, "material": mat}]})
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(noeuds)))}], "meshes": ms, "accessors": acc, "images": [{"bufferView": vue(PNG), "mimeType": "image/png"}], "bufferViews": vues, "textures": [{"source": 0}],
         "materials": [{"name": "pierre", "pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}, {"name": "brique", "pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.2, 0.1, 1]}}, {"name": "feuilles", "alphaMode": "BLEND", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}],
         "nodes": [dict(n, name=f"Objet {i}", extras={"ref": f"Objet {i}"}) for i, n in enumerate(noeuds)], "buffers": [{"byteLength": len(blob)}]}
    blob.extend(bytes(-len(blob) % 4)); g["buffers"][0]["byteLength"] = len(blob); j = json.dumps(g).encode(); j += b" " * (-len(j) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def quat(x, y, z, a): n = math.sqrt(x * x + y * y + z * z); s = math.sin(a / 2) / n; return [x * s, y * s, z * s, math.cos(a / 2)]


def tuiler(nom, meshes, noeuds, *plus):
    d = tmp / nom; d.mkdir(); ecrire(d / "reg.glb", meshes, noeuds)
    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(d / "reg.glb"), "--output", str(d), "--force", "--nopause", *plus], stdin=subprocess.DEVNULL, capture_output=True)
    if r.returncode: print((r.stdout + r.stderr).decode("utf-8", "replace")[-1500:])
    o = (d / "reg.overview.glb").read_bytes(); n = struct.unpack_from("<I", o, 12)[0]
    return json.loads((d / "reg.tiles.json").read_text(encoding="utf-8"))["overview"], json.loads(o[20:20 + n]), d


V = tour(16, 9)
MESHES = [(V, 0), (V, 0), (tour(16, 18, 2, 2), 0), (tour(16, 9, 1.5, 1.2), 0), (V, 1), (V, 2), (tour(16, 9, 6, 1), 0)]
#         modèle, copie, deux fois plus grand, un peu étiré, autre couleur, feuillage, trop déformé
NOEUDS = []
for i in range(40):
    m = i % 7; n = {"mesh": m, "translation": [30 * (i % 8), 2 + i % 3, -30 * (i // 8)]}
    if i % 2: n["rotation"] = quat(1 + i % 3, 2, i % 5, i)
    if i % 5 == 0: n["scale"] = [1.3, 1.3, 1.3]
    NOEUDS.append(n)
ov, j, d1 = tuiler("un", MESHES, NOEUDS, "--budget", "0.1", "--min", "16")
F = next((n for n in j["nodes"] if n["name"] == "web3d-formes"), None)
rapport(bool(F) and len(F["children"]) == ov["shapes"]["count"] == 4, "quatre formes : le modèle (avec sa copie, le grand et l'étiré), l'autre couleur, le feuillage, le déformé", ov.get("shapes"))
rapport(ov["shapes"]["instances"] == 40 and ov["objects"] == 40, "les 40 objets sont posés", ov)
rapport(F and max(F["scale"]) <= 1e-6, "invisibles pour une page plus ancienne", F and F["scale"])
uni, ju, d2 = tuiler("deux", [(tour(12, 9), 0), (V, 1)], [{"mesh": 0, "translation": [0, 0, 0]}, {"mesh": 1, "translation": [40, 0, 0]}])
rapport(uni["shapes"] == {"count": 0, "instances": 0} and not any(n["name"] == "web3d-formes" for n in ju["nodes"]), "rien ne se répète : fichier écrit comme avant", uni["shapes"])

if shutil.which("gltfpack") or shutil.which("npx"):
    ovc, jc, d3 = tuiler("trois", MESHES, NOEUDS, "--budget", "0.1", "--min", "16", "--compress")
    Fc = next((n for n in jc["nodes"] if n.get("name") == "web3d-formes"), {})
    rapport("EXT_meshopt_compression" in jc.get("extensionsUsed", []) and Fc.get("extras", {}).get("poses") == F["extras"]["poses"] and len(Fc.get("children", [])) == 4, "compressée : formes et poses intactes", list(Fc))
else:
    d3 = None; print("[NON FAIT] gltfpack absent : vue d'ensemble compressée")

from playwright.sync_api import sync_playwright
LIRE = """() => { const v = window.__v, r = {}, s = v.scene.getObjectByName('overview');
  s.updateMatrixWorld(true); const p = s.position.clone();
  s.traverse(o => { if (!o.isMesh) return; const a = o.geometry.attributes.position, i = o.geometry.index, q = []; let t = o; while (t.parent !== s) t = t.parent;
    for (let k = 0; k < a.count; k++) { p.fromBufferAttribute(a, k).applyMatrix4(o.matrixWorld); q.push(p.x, p.y, p.z); }
    let ok = true; for (let k = 0; k < i.count; k++) if (i.getX(k) >= a.count) ok = false;
    (r[t.name] = r[t.name] || []).push({ q, n: i.count / 3, ok, feuille: !!o.material.map, norm: !!o.geometry.attributes.normal }); }); return r; }"""
def rot(q, v):
    x, y, z, w = q; a = [2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])]
    return [v[0] + w * a[0] + y * a[2] - z * a[1], v[1] + w * a[1] + z * a[0] - x * a[2], v[2] + w * a[2] + x * a[1] - y * a[0]]
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
    for titre, d in (("page", d1), ("page, fichier compressé", d3)):
        if not d: continue
        site = d / "site"; site.mkdir()
        r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), "--tiles", str(d / "reg.tiles.json"), "--shared-shell", str(site / "index.html"), "-o", str(site / "reg" / "reg.html"), "--no-sea", *map(str, vend)], stdin=subprocess.DEVNULL, capture_output=True)
        rapport(r.returncode == 0, titre + " : région fabriquée", (r.stdout + r.stderr).decode("utf-8", "replace")[-400:])
        c = (site / "index.html").read_text(encoding="utf-8"); k = "const viewer = createViewer("; assert k in c; (site / "index.html").write_text(c.replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
        http, port = serveur(site); err = []
        q = br.new_page(viewport={"width": 700, "height": 450}); q.on("pageerror", lambda e: err.append(str(e))); bloque = [True]
        q.route("**/*.tiles/*.glb*", lambda x: x.abort() if bloque[0] else x.continue_())
        q.goto(f"http://127.0.0.1:{port}/index.html?region=reg/reg"); q.wait_for_function("window.__v && window.__v.tilesState && window.__v.tilesState().overview.state === 'ready'", timeout=60000)
        o = q.evaluate("window.__v.tilesState().overview"); R = q.evaluate(LIRE)
        rapport(o["tri"] == ov["triangles"] and all(m["ok"] for t in R.values() for m in t), titre + " : autant de triangles qu'annoncé", (o["tri"], ov["triangles"]))
        rapport(sum(len(t) for t in R.values()) <= 2 * len(R) and any(m["feuille"] and m["norm"] for t in R.values() for m in t), titre + " : deux maillages au plus par tuile", {k: len(t) for k, t in R.items()})
        pts = [t["q"][k:k + 3] for l in R.values() for t in l for k in range(0, len(t["q"]), 3)]; mauvais = []
        for i, n in enumerate(NOEUDS):           # chaque objet : les extrêmes de sa forme, posés à la main, se retrouvent dans la page
            P = MESHES[n["mesh"]][0][0]; e = n.get("scale", [1, 1, 1])[0]; W = []
            for k in range(0, len(P), 3):
                v = [x * e for x in P[k:k + 3]]; v = rot(n["rotation"], v) if "rotation" in n else v; W.append([v[a] + n["translation"][a] for a in range(3)])
            lo, hi = [min(w[a] for w in W) for a in range(3)], [max(w[a] for w in W) for a in range(3)]
            S = [w for w in pts if all(lo[a] - 0.3 <= w[a] <= hi[a] + 0.3 for a in range(3))]
            if len(S) < 30 or max(max(abs(min(w[a] for w in S) - lo[a]), abs(max(w[a] for w in S) - hi[a])) for a in range(3)) > 0.18 * max(hi[a] - lo[a] for a in range(3)): mauvais.append((i, n["mesh"], len(S)))
        total = sum(1 for w in pts if any(math.dist(w, n["translation"]) < 60 for n in NOEUDS))
        rapport(not mauvais and total == len(pts), titre + " : les 40 objets à leur place, à leur taille et tournés comme il faut", mauvais)
        rapport(not err, titre + " : aucune erreur", err); q.close(); http.kill()
    br.close()
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
