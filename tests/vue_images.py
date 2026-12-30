#!/usr/bin/env python3
"""1.17.3 : vraies images dans la vue d'ensemble : écrites par glb2tiles.py (planche, couches, UV gardées malgré la simplification), dessinées par la page, avec repli sur les couleurs unies.
Prérequis : pip install pillow playwright. Lancer : python tests/vue_images.py (après python build.py)"""
import array, io, json, os, shutil, struct, subprocess, sys
os.environ["WEB3D_LANG"] = "fr"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from PIL import Image
from glbfab import B


def png(f):
    im = Image.new("RGB", (128, 128)); im.putdata([f(x, y) for y in range(128) for x in range(128)]); b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


# moitié gauche rouge, moitié droite bleue ; damier vert et noir ; presque unie ; animée ; quatre bandes grises
IMAGES = [png(lambda x, y: (230, 0, 0) if x < 64 else (0, 0, 230)), png(lambda x, y: (0, 220, 0) if (x // 64 + y // 64) % 2 else (0, 0, 0)), png(lambda x, y: (150, 150, 150 + x % 2)),
          png(lambda x, y: (255, 255, 0) if x < 64 else (0, 0, 0)), png(lambda x, y: (60 * (x // 32) + 40,) * 3)]


def region(p):
    b = B(); J = b.j; J["images"], J["textures"], J["materials"] = [], [], []
    for k, d in enumerate(IMAGES):
        J["images"].append({"mimeType": "image/png", "bufferView": b.vue(d)}); J["textures"].append({"source": k})
        J["materials"].append({"doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": k}, "metallicFactor": 0}, **({"extras": {"texAnim": {"x": 2, "y": 1}}} if k == 3 else {})})
    J["materials"].append({"doubleSided": True, "pbrMetallicRoughness": {"baseColorTexture": {"index": 1}, "baseColorFactor": [1, 0.25, 1, 1], "metallicFactor": 0}})

    def panneau(nom, mat, x, u, v, n=1, sans=False):
        """mur de 16 x 16 m en n x n cases, image répétée u x v fois"""
        P = [(16 * i / n, 16 * j / n, 0) for j in range(n + 1) for i in range(n + 1)]
        I = [q for j in range(n) for i in range(n) for a in (j * (n + 1) + i,) for q in (a, a + 1, a + n + 1, a + n + 1, a + 1, a + n + 2)]
        m = b.mesh(P, I, mat)
        if not sans:
            uv = [w for j in range(n + 1) for i in range(n + 1) for w in (u * i / n, v * (1 - j / n))]
            J["meshes"][m]["primitives"][0]["attributes"]["TEXCOORD_0"] = b.acc(b.vue(struct.pack("<%df" % len(uv), *uv), 34962), 5126, len(uv) // 2, "VEC2")
        b.noeud(nom, m, t=(x, 0, 0))
    panneau("bicolore", 0, 0, 1, 1); panneau("fin", 0, 20, 1, 1, 40); panneau("repete", 1, 40, 8, 8, 40); panneau("teinte", 5, 60, 1, 1); panneau("uni", 2, 80, 1, 1); panneau("anime", 3, 100, 1, 1)
    panneau("sans uv", 0, 120, 1, 1, 1, True); panneau("bandes", 4, 140, 1, 1)
    fin = next(k for k, n in enumerate(J["nodes"]) if n["name"] == "fin")
    for k in range(6):                       # copies : posées par la page d'après une forme écrite une seule fois
        b.noeud("copie%d" % k, J["nodes"][fin]["mesh"], t=(20 * k, 0, -40))
    b.ecrire(str(p))


def glb(p):
    d = p.read_bytes(); n = struct.unpack_from("<I", d, 12)[0]; return json.loads(d[20:20 + n]), d[28 + n:]


def lire(j, b, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; c = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5121: "B", 5123: "H", 5126: "f"}[a["componentType"]]
    o = v.get("byteOffset", 0) + a.get("byteOffset", 0); x = array.array(t, b[o:o + a["count"] * c * array.array(t).itemsize]); return [tuple(x[k:k + c]) for k in range(0, len(x), c)]


def tuiles(sortie, *a):
    sortie.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(src), "--output", str(sortie), "--force", "--nopause", *a], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    assert r.returncode == 0, r.stdout[-800:] + r.stderr[-500:]
    return json.loads((sortie / "reg.tiles.json").read_text(encoding="utf-8"))["overview"]


src = tmp / "src" / "reg.glb"; src.parent.mkdir(); region(src)
ov = tuiles(tmp / "o1"); j, b = glb(tmp / "o1" / "reg.overview.glb")
mat = [m for m in j["materials"] if m["name"] == "vue-images"]
rapport(ov["images"]["count"] == 3 and len(mat) == 1 and mat[0]["extras"]["images"] == 3, "trois images gardées : ni la presque unie, ni l'animée", ov["images"])
mi = j["materials"].index(mat[0]) if mat else -1
noms = [im["name"] for im in j["images"]]
rapport(noms == ["apercu", "moyennes"] and mat[0]["emissiveFactor"] == [0, 0, 0] and mat[0]["pbrMetallicRoughness"]["baseColorTexture"]["index"] == 1, "planche éteinte, moyennes pour les pages plus anciennes", mat)
S, FO = [], []
for n in j["nodes"]:
    for pr in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else []:
        if pr.get("material") == mi:
            at = pr["attributes"]; (FO if n["name"][0] == "f" else S).extend(zip(lire(j, b, at["POSITION"]), lire(j, b, at["TEXCOORD_1"]), lire(j, b, at["TEXCOORD_0"]), lire(j, b, at["COLOR_0"])))
droit = lambda S, x0, u, v: [max(abs(w[0] - (p[0] - x0) / 16 * u), abs(w[1] - v * (1 - p[1] / 16))) for p, w, _, _ in S if x0 - 0.1 <= p[0] <= x0 + 16.1 and abs(p[2]) < 1]
un, huit = droit(FO, 0, 1, 1), droit(S, 40, 8, 8)
rapport(0 < len(un) < 1200 and max(un) < 0.01 and 0 < len(huit) < 1200 and max(huit) < 0.02, "mur de 1 681 sommets simplifié : l'image reste exactement en place, même répétée 8 fois", (len(un), max(un, default=9), len(huit), max(huit, default=9)))
c = {round(p[0] // 20): (k[0], q) for p, _, k, q in S}
rapport(c[0][0] == FO[0][2][0] and c[2][0] == c[3][0] != c[0][0] and c[3][1][:3] == (255, 64, 255) and not {4, 5, 6} & set(c), "même image : même couche ; teinte du matériau à part ; uni, animé, sans UV : pas d'image", c)
z = tuiles(tmp / "o0", "--ov-images", "0"); j0, _ = glb(tmp / "o0" / "reg.overview.glb")
rapport(z["images"]["count"] == 0 and "images" not in j0, "--ov-images 0 : couleurs unies seulement", z["images"])

# ---- la page
from playwright.sync_api import sync_playwright
site = tmp / "site"; site.mkdir()
source = "o1"
if shutil.which("gltfpack") or shutil.which("npx"):
    tuiles(tmp / "o2", "--compress"); jc, _ = glb(tmp / "o2" / "reg.overview.glb"); source = "o2"
    at = [pr["attributes"] for me in jc["meshes"] for pr in me["primitives"] if jc["materials"][pr["material"]]["name"] == "vue-images"]
    rapport(at and all({"TEXCOORD_0", "TEXCOORD_1", "COLOR_0"} <= set(a) for a in at), "compressé par gltfpack : les deux jeux de coordonnées et la teinte restent", at)
else:
    print("[NON FAIT] gltfpack absent : aperçu compressé")
html("--tiles", tmp / source / "reg.tiles.json", "--shared-shell", site / "index.html", "-o", site / "reg" / "reg.html", "--no-sea")
page = (site / "index.html").read_text(encoding="utf-8"); k = "const viewer = createViewer("; assert page.count(k) == 1 and page.count("ovImages(g);") == 1
page = page.replace(k, "const viewer = window.__v = createViewer(")
(site / "index.html").write_text(page, encoding="utf-8"); (site / "ancienne.html").write_text(page.replace("ovImages(g);", "").replace("if (a.uv1)", "if (false)"), encoding="utf-8")
http, port = serveur(site)
VUE = """([x, z]) => { const v = window.__v, c = v.camera; v.controls.enabled = false; v.controls.target.set(x, 8, z); c.position.set(x, 8, z + 30); c.lookAt(x, 8, z); v.controls.update(); c.updateMatrixWorld(true);
  const p = v.controls.target.clone(); return [[-6, 0], [6, 0], [-1, 1], [1, 1], [-1, -1], [1, -1]].map(([a, b]) => { p.set(x + a, 8 + b, z).project(c); return [Math.round((p.x + 1) / 2 * innerWidth), Math.round((1 - p.y) / 2 * innerHeight)]; }); }"""
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
    for titre, f, limite, attendu in (("page", "index.html", 0, 3), ("page d'avant les images", "ancienne.html", 0, 0), ("carte graphique à 2 couches", "index.html", 2, 1)):
        q = br.new_page(viewport={"width": 700, "height": 450}); err = []; q.on("pageerror", lambda e: err.append(str(e))); q.on("console", lambda m: err.append(m.text) if "hader" in m.text or "rogram" in m.text else None)
        if limite: q.add_init_script("const g = WebGL2RenderingContext.prototype.getParameter; WebGL2RenderingContext.prototype.getParameter = function (k) { return k === 0x88FF ? %d : g.call(this, k); };" % limite)
        q.route("**/*.tiles/*.glb*", lambda x: x.abort())
        q.goto(f"http://127.0.0.1:{port}/{f}?region=reg/reg"); q.wait_for_function("window.__v && window.__v.tilesState && window.__v.tilesState().overview.state === 'ready'", timeout=60000)
        q.add_style_tag(content="body>*:not(canvas){visibility:hidden!important}canvas{visibility:visible!important}")

        def pixels(x, z):
            P = q.evaluate(VUE, [x, z]); q.wait_for_timeout(900); im = Image.open(io.BytesIO(q.screenshot(timeout=60000))).convert("RGB"); return [im.getpixel(tuple(a)) for a in P]
        n = q.evaluate("window.__v.tilesState().overview.images"); rapport(n == attendu, f"{titre} : {attendu} image(s) en pile", n)
        A, C, D, T = pixels(8, 0), pixels(68, -40), pixels(48, 0), pixels(68, 0)
        rouge, bleu, mauve = (lambda c: c[0] > 60 and c[2] < 40), (lambda c: c[2] > 60 and c[0] < 40), (lambda c: c[0] > 40 and c[2] > 40 and c[1] < 40)
        if f == "ancienne.html":
            rapport(all(mauve(c) for c in A[:2] + C[:2]), titre + " : couleur moyenne, comme avant", (A, C))
        else:
            if not limite or attendu: L = [rouge(A[0]) and bleu(A[1]), rouge(C[0]) and bleu(C[1])]
            if limite:
                rapport(all(x or (mauve(a[0]) and mauve(a[1])) for x, a in zip(L, (A, C))) and (L[0] or max(c[1] for c in D) - min(c[1] for c in D) > 60) and not (L[0] and max(c[1] for c in T) - min(c[1] for c in T) > 60), titre + " : une vraie image, les autres en couleur moyenne", (A, C, D, T))
            else:
                rapport(all(L), titre + " : image à l'endroit, sur l'objet et sur ses copies", (A, C))
                rapport(T[2][1] < 40 < T[3][1] and T[5][1] < 40 < T[4][1], titre + " : damier à sa place, en haut et en bas", T)
        rapport(not err, titre + " : aucune erreur", err[:3]); q.close()
    br.close()
http.kill()
sys.exit(1 if resultat() else 0)
