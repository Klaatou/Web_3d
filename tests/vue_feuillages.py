#!/usr/bin/env python3
"""1.16.4 : vue d'ensemble (glb2tiles.py) : feuillages en image découpée, sol d'un seul tenant coloré sommet par sommet, finesse selon la place, part réservée aux feuillages.
Prérequis : pip install pillow. Lancer : python tests/vue_feuillages.py
"""
import os; os.environ["WEB3D_LANG"] = "fr"
import array, io, json, pathlib, shutil, struct, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2tiles_feuilles_"))
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {str(detail)[:400]}"))
    echecs += not ok


def png(dessin, fond=(0, 0, 0, 0), flou=0):
    im = Image.new("RGBA", (128, 128), fond); dessin(ImageDraw.Draw(im))
    if flou:
        im = im.filter(ImageFilter.GaussianBlur(flou))
    b = io.BytesIO(); im.save(b, "PNG")
    return b.getvalue()


IMG = {"feuilles": png(lambda d: [d.rectangle((i * 32 + 4, k * 32 + 4, i * 32 + 27, k * 32 + 27), fill=(0, 200, 0, 255)) for i in range(4) for k in range(4)]),
       "ombre": png(lambda d: d.rectangle((30, 30, 98, 98), fill=(0, 0, 0, 255)), flou=12), "plein": png(lambda d: None, (200, 100, 50, 255)),
       "sol": png(lambda d: d.rectangle((0, 0, 63, 127), fill=(0, 0, 255, 255)), (255, 0, 0, 255))}
MATS = [("arbre", "feuilles", [1, 1, 1, 1], "BLEND"), ("ombre", "ombre", [1, 1, 1, 1], "BLEND"), ("mur", "plein", [1, 1, 1, 1], "BLEND"), ("vitre", None, [0, 0, 1, 0.4], "BLEND"),
        ("sol", "sol", [1, 1, 1, 1], "OPAQUE"), ("maison", None, [0.5, 0.5, 0.5, 1], "OPAQUE")]


def grille(n, sx, sy, uv=1.0, plat=False):
    """nappe de n x n cases : verticale (x, y), ou au sol (x, z)"""
    P, U, I = [], [], []
    for j in range(n + 1):
        for i in range(n + 1):
            a, b = i / n, j / n
            P += (a * sx, 0.0, -b * sy) if plat else (a * sx, b * sy, 0.0); U += (a * uv, (1 - b) * uv)
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            I += (k, k + 1, k + n + 2, k, k + n + 2, k + n + 1)
    return P, U, I


def ecrire(path, meshes, noeuds):
    blob, vues, acc, ms = b"", [], [], []

    def vue(b):
        nonlocal blob
        blob += bytes(-len(blob) % 4); vues.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b)}); blob += b
        return len(vues) - 1
    noms, imgs = [m[0] for m in MATS], list(IMG)
    for (P, U, I), mat in meshes:
        a = len(acc)
        acc += [{"bufferView": vue(array.array("f", P).tobytes()), "componentType": 5126, "count": len(P) // 3, "type": "VEC3", "min": [min(P[k::3]) for k in range(3)], "max": [max(P[k::3]) for k in range(3)]},
                {"bufferView": vue(array.array("f", U).tobytes()), "componentType": 5126, "count": len(U) // 2, "type": "VEC2"},
                {"bufferView": vue(array.array("H", I).tobytes()), "componentType": 5123, "count": len(I), "type": "SCALAR"}]
        ms.append({"primitives": [{"attributes": {"POSITION": a, "TEXCOORD_0": a + 1}, "indices": a + 2, "material": noms.index(mat)}]})
    images = [{"bufferView": vue(b), "mimeType": "image/png"} for b in IMG.values()]
    mats = []
    for nom, im, c, am in MATS:
        m = {"name": nom, "alphaMode": am, "pbrMetallicRoughness": {"baseColorFactor": c, "metallicFactor": 0}}
        if im:
            m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": imgs.index(im)}
        mats.append(m)
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(noeuds)))}], "nodes": [{"name": f"{noms_}", "mesh": k, "translation": t} for noms_, k, t in noeuds], "meshes": ms,
         "materials": mats, "accessors": acc, "bufferViews": vues, "images": images, "textures": [{"source": i} for i in range(len(imgs))]}
    blob += bytes(-len(blob) % 4); g["buffers"] = [{"byteLength": len(blob)}]
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def vue(nom, meshes, noeuds, *opt):
    """découpe et rend (rapport de la vue d'ensemble, JSON du GLB, lecteur d'accesseur)"""
    d = tmp / nom; d.mkdir(); ecrire(d / "R.glb", meshes, noeuds)
    r = subprocess.run([sys.executable, str(ROOT / "dist" / "glb2tiles.py"), str(d / "R.glb"), "--force", "--nopause", *opt], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"[ECHEC] glb2tiles {nom}\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
    b = (d / "R.overview.glb").read_bytes(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]

    def lire(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; f = {5120: "b", 5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        t = struct.calcsize(f) * nc; pas = v.get("byteStride", t); o = v["byteOffset"]
        return [struct.unpack_from(f"<{nc}{f}", B, o + k * pas) for k in range(a["count"])]
    return json.loads((d / "R.tiles.json").read_text(encoding="utf-8"))["overview"], j, lire


def prims(j, nom):
    return [p for m in j.get("meshes", []) for p in m["primitives"] if j["materials"][p["material"]]["name"] == nom]


try:
    print("--- 1. ce qui entre dans la vue d'ensemble")
    M = [(grille(1, 8, 10), "arbre"), (grille(1, 6, 6), "ombre"), (grille(1, 6, 6), "mur"), (grille(1, 6, 6), "vitre"), (grille(32, 256, 256, 1.0, True), "sol"), (grille(1, 8, 10, 3.0), "arbre")]
    ov, j, lire = vue("tri", M, [("Arbre", 0, [10, 0, -10]), ("Ombre", 1, [30, 0, -10]), ("Mur", 2, [50, 0, -10]), ("Vitre", 3, [70, 0, -10]), ("Sol", 4, [0, -1, 0])])
    f, autres = prims(j, "vue-feuillages"), prims(j, "vue-ensemble")
    tri = sum(j["accessors"][p["indices"]]["count"] // 3 for p in f)
    rapport(len(f) == 1 and tri == 2 and j["materials"][f[0]["material"]]["alphaMode"] == "MASK" and len(j["images"]) == 1 and ov["foliage"]["images"] == 1, "le feuillage est là, avec son image découpée", (tri, j["materials"], ov))
    rapport(ov["omitted"]["translucentPrimitives"] == 2, "vitre et ombre floue : toujours omises", ov["omitted"])
    pos = [q for p in autres for q in lire(p["attributes"]["POSITION"])]; col = [q for p in autres for q in lire(p["attributes"]["COLOR_0"])]
    rapport(any(49 < q[0] < 57 and q[1] > 1 for q in pos), "mur marqué transparent mais plein : présent", len(pos))
    bleu = [c for q, c in zip(pos, col) if q[1] < -0.5 and q[0] < 100]; rouge = [c for q, c in zip(pos, col) if q[1] < -0.5 and q[0] > 150]
    rapport(bleu and rouge and all(c[2] > 200 > c[0] for c in bleu) and all(c[0] > 200 > c[2] for c in rouge), "sol d'un seul tenant : la couleur suit l'image (bleu à l'ouest, rouge à l'est)", (bleu[:2], rouge[:2]))
    n = lire(f[0]["attributes"]["NORMAL"])
    rapport(all(q == (0, 127, 0) for q in n), "feuillage éclairé par le haut", n[:3])

    print("--- 2. image répétée")
    ov, j, lire = vue("rep", M, [("Arbre", 5, [10, 0, -10]), ("Sol", 4, [0, -1, 0])])
    f = prims(j, "vue-feuillages"); uv = [q for p in f for q in lire(p["attributes"]["TEXCOORD_0"])]; tri = sum(j["accessors"][p["indices"]]["count"] // 3 for p in f)
    aire = 0.0
    P, I = lire(f[0]["attributes"]["POSITION"]), [q[0] for q in lire(f[0]["indices"])]
    for a, b, c in zip(*[iter(I)] * 3):
        a, b, c = P[a], P[b], P[c]; aire += abs((b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])) / 2
    m = 8 / 128 * 65535
    rapport(tri > 2 and abs(aire - 80) < 0.1, "image répétée 3 x 3 : les triangles sont coupés à chaque répétition, même surface", (tri, aire))
    rapport(all(m - 2 <= v <= 65535 - m + 2 for q in uv for v in q), "coordonnées toujours dans la vignette", (min(uv), max(uv)))

    print("--- 3. place comptée")
    maisons = [(f"Maison {i}", 1, [20 * (i % 12), 0, -20 * (i // 12)]) for i in range(60)]
    arbres = [(f"Arbre {i}", 0, [7 * (i % 36), 0, -7 * (i // 36)]) for i in range(900)]
    F = [(grille(20, 9, 12), "arbre"), (grille(8, 8, 8), "maison")]
    ov, j, lire = vue("foret", F, maisons + arbres, "--ov-budget", "1.5")
    v = lambda nom: sum(j["accessors"][p["indices"]]["count"] // 3 for p in prims(j, nom))
    g = json.loads((tmp / "foret" / "R.tiles.json").read_text(encoding="utf-8"))["overview"]
    rapport(ov["bytes"] <= 1.5 * 1048576 and v("vue-ensemble") >= 60 * 100, "forêt : toutes les maisons gardées malgré 900 arbres plus grands qu'elles", (ov, v("vue-ensemble")))
    rapport(v("vue-feuillages") > 0 and ov["foliage"]["resolution"] < ov["resolution"], "forêt : feuillages moins fins que le reste, pour en garder plus", ov["foliage"])
    petit = [("Banc", 0, [5, 0, -5])] + maisons
    ov, j, _ = vue("fin", [(grille(2, 2, 2), "maison"), F[1]], petit)
    rapport(ov["omitted"]["small"] == 0 and ov["resolution"] > 10, "petite région : plus fine, les objets de 2 m sont gardés", ov)
    ov, j, _ = vue("regle", [(grille(2, 2, 2), "maison"), F[1]], petit, "--ov-threshold", "4")
    rapport(ov["omitted"]["small"] == 1 and ov["resolution"] == 10, "réglage donné à la main : respecté", ov)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
sys.exit(1 if echecs else 0)
