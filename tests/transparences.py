#!/usr/bin/env python3
"""1.16.1 : transparences. Un materiau BLEND est classe d'apres son image : plein (opaque), decoupe (trous francs), mixte (parties vitrees), verre (inchange) ; les transparences restantes
sont dessinees de la plus loin a la plus proche. Etat des materiaux, puis couleur des pixels a l'ecran, dans la vraie page.
Prerequis : pip install playwright pillow ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/transparences.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, base64, io, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_transp_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def png(dessin, fond=(0, 0, 0, 0), flou=0):
    im = Image.new("RGBA", (256, 256), fond)
    dessin(ImageDraw.Draw(im))
    if flou:
        im = im.filter(ImageFilter.GaussianBlur(flou))
    b = io.BytesIO(); im.save(b, "PNG")
    return b.getvalue()


def feuilles(d):
    for i in range(8):
        for k in range(8):
            d.rectangle((i * 32 + 4, k * 32 + 4, i * 32 + 27, k * 32 + 27), fill=(0, 200, 0, 255))


IMG = {"plein": png(lambda d: None, (200, 160, 120, 255)), "feuilles": png(feuilles),
       "porte": png(lambda d: d.rectangle((60, 20, 200, 120), fill=(200, 200, 255, 140)), (60, 40, 20, 255)),
       "ombre": png(lambda d: d.rectangle((60, 60, 196, 196), fill=(0, 0, 0, 255)), flou=22), "voile": png(lambda d: None, (255, 255, 255, 120))}
# nom : (image, couleur, extras) ; tous BLEND sauf le fond
MATS = {"fond": (None, [1, 1, 1, 1], None), "mur": ("plein", [1, 1, 1, 1], None), "sans-image": (None, [1, 0, 1, 1], None), "arbre": ("feuilles", [1, 1, 1, 1], None), "porte": ("porte", [1, 1, 1, 1], None),
        "ombre": ("ombre", [1, 1, 1, 1], None), "voile": ("voile", [1, 1, 1, 1], None), "vitre": (None, [0, 0, 1, 0.5], None), "vitre-rouge": (None, [1, 0, 0, 0.5], None), "teinte": ("plein", [1, 1, 1, 0.5], None)}
# (materiau, x0, y0, x1, y1, z) : la camera est en z = 30 ; dans chaque colonne, le plus proche est ecrit en premier (le pire ordre pour une page qui ne trie pas)
QUADS = [("fond", -30, -5, 30, 15, -10),
         ("mur", -20, 0, -16, 4, 0), ("voile", -20, 0, -16, 4, -4),
         ("arbre", -14, 0, -10, 4, 0), ("arbre", -14, 0, -10, 4, -4),
         ("vitre", -8, 0, -4, 4, 0), ("arbre", -8, 0, -4, 4, -4),
         ("vitre", -2, 0, 2, 4, 0), ("vitre-rouge", -2, 0, 2, 4, -4),
         ("porte", 4, 0, 8, 4, 0), ("vitre-rouge", 4, 0, 8, 4, -4),
         ("ombre", 10, 0, 14, 4, 0), ("teinte", 16, 0, 20, 4, 0), ("sans-image", 22, 0, 26, 4, 0)]


def ecrire_glb(path):
    blob, vues, acc, meshes, nodes = b"", [], [], [], []

    def vue(b):
        nonlocal blob
        blob += bytes(-len(blob) % 4); vues.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b)}); blob += b
        return len(vues) - 1
    noms, imgs = list(MATS), list(IMG)
    for n, (m, x0, y0, x1, y1, z) in enumerate(QUADS):
        a = len(acc)
        acc += [{"bufferView": vue(struct.pack("<12f", x0, y0, z, x1, y0, z, x1, y1, z, x0, y1, z)), "componentType": 5126, "count": 4, "type": "VEC3", "min": [x0, y0, z], "max": [x1, y1, z]},
                {"bufferView": vue(struct.pack("<8f", 0, 1, 1, 1, 1, 0, 0, 0)), "componentType": 5126, "count": 4, "type": "VEC2"},
                {"bufferView": vue(struct.pack("<6H", 0, 1, 2, 0, 2, 3)), "componentType": 5123, "count": 6, "type": "SCALAR"}]
        meshes.append({"primitives": [{"attributes": {"POSITION": a, "TEXCOORD_0": a + 1}, "indices": a + 2, "material": noms.index(m)}]})
        nodes.append({"mesh": n, "name": f"Prim {n}"})
    images = [{"bufferView": vue(b), "mimeType": "image/png"} for b in IMG.values()]
    mats = []
    for nom, (im, c, ex) in MATS.items():
        # « pbrmat » : un nom sans mot de feuillage (leaf, tree...), que la page traite a part
        m = {"name": "pbrmat-" + nom, "pbrMetallicRoughness": {"baseColorFactor": c, "metallicFactor": 0}, "doubleSided": True}
        if im:
            m["pbrMetallicRoughness"]["baseColorTexture"] = {"index": imgs.index(im)}
        if nom != "fond":
            m["alphaMode"] = "BLEND"
        mats.append(m)
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "materials": mats, "accessors": acc, "bufferViews": vues,
         "images": images, "textures": [{"source": i} for i in range(len(imgs))]}
    blob += bytes(-len(blob) % 4); g["buffers"] = [{"byteLength": len(blob)}]
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


ETAT = """() => { const r = {}; window.__viewer.model.traverse(o => { if (o.isMesh) { const m = o.material; r[m.name.slice(7)] = [m.transparent, m.depthWrite, Math.round(m.alphaTest * 100) / 100]; } }); return r; }"""
IMAGE = """() => { const v = window.__viewer, c = v.camera; v.renderer.setAnimationLoop(null); v.model.updateMatrixWorld(true); const L = (x, y, z) => v.model.localToWorld(c.position.clone().set(x, y, z));
  const oeil = L(0, 2, 30); c.position.copy(oeil); c.near = 0.1; c.fov = 40; c.updateProjectionMatrix(); c.lookAt(L(0, 2, 0));
  c.updateMatrixWorld(true); v.renderer.render(v.scene, c);
  const V = c.position.constructor, P = [[-16.8, 2, 0], [-12.25, 1.75, 0], [-6.25, 1.75, -4], [0, 2, 0], [6, 3, 0], [4.4, 0.4, 0]].map(([x, y, z]) => { const w = v.model.localToWorld(new V(x, y, z)).project(c); return [w.x, w.y]; });
  return [v.renderer.domElement.toDataURL('image/png'), P]; }"""


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    ecrire_glb(tmp / "R.glb")
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "R.glb"), "-o", str(site / "R.html"), "--shared-shell", "--no-sea", "--target", "0,0,0", *vend], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"[ECHEC] fabrication de la page\n{r.stdout}{r.stderr}")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1)
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            pg = await br.new_page(viewport={"width": 1200, "height": 500}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/index.html?region=R")
            await pg.wait_for_function("window.__viewer && window.__viewer.model", timeout=60000)
            e = await pg.evaluate(ETAT)
            print("--- 1. classement des materiaux : [transparent, profondeur ecrite, seuil]")
            rapport(e["mur"] == [False, True, 0] and e["sans-image"] == [False, True, 0], "image sans trou, ou couleur pleine sans image : opaque", e)
            rapport(e["arbre"] == [False, True, 0.4], "vrais trous aux bords francs : decoupe", e)
            rapport(e["porte"] == [True, True, 0.05], "porte a carreaux : transparente, profondeur ecrite", e)
            rapport(all(e[k] == [True, False, 0] for k in ("ombre", "voile", "vitre", "vitre-rouge", "teinte")), "ombre floue, voile, vitres, mur teinte a 50 % : inchanges", e)
            print("--- 2. a l'ecran")
            url, pts = await pg.evaluate(IMAGE)
            im = Image.open(io.BytesIO(base64.b64decode(url.split(",")[1]))).convert("RGB")
            if os.environ.get("TRANSP_IMAGE"):
                im.save(os.environ["TRANSP_IMAGE"])
            c = [im.getpixel((round((x + 1) / 2 * im.width), round((1 - y) / 2 * im.height))) for x, y in pts]
            seul = lambda q: max(q) - min(q)
            rapport(c[0][0] > c[0][2] + 40, "un mur plein cache le voile place derriere lui", c[0])
            rapport(c[1][1] > c[1][0] + 60 and c[1][1] > c[1][2] + 60, "une feuille est verte et pleine", c[1])
            rapport(c[2][2] > c[1][2] + 60, "un feuillage derriere une vitre bleue est vu a travers elle (teinte de bleu)", (c[1], c[2]))
            rapport(c[3][2] > c[3][0] + 20, "deux vitres : la bleue, plus proche, est dessinee en dernier", c[3])
            rapport(seul(c[4]) < 70 and c[4][0] < c[4][2] + 45, "carreau de la porte : la vitre rouge de derriere ne passe pas devant", c[4])
            rapport(c[5][0] < 110, "bois de la porte : opaque", c[5])
            await pg.evaluate("window.__viewer.setCfg({ solidMaterials: 'vitre-rouge' })"); s1 = (await pg.evaluate(ETAT))["vitre-rouge"]
            await pg.evaluate("window.__viewer.setCfg({ solidMaterials: 'arbre' })"); s2 = await pg.evaluate(ETAT)
            await pg.evaluate("window.__viewer.setCfg({ solidMaterials: '' })"); s3 = await pg.evaluate(ETAT)
            rapport(s1 == [False, True, 0.5] and s2["vitre-rouge"] == [True, False, 0] and s2["arbre"][2] == 0.5 and s3 == e, "--solid-materials passe devant, et se defait", (s1, s2["vitre-rouge"], s2["arbre"], s3))
            rapport(not errs, "aucune erreur JavaScript", errs)
            await br.close()
    finally:
        proc.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
