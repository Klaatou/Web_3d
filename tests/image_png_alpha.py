#!/usr/bin/env python3
"""Zone « image » avec un PNG a transparence : l'alpha est respecte a l'ecran (Chromium sans tete).

Un tableau 4 x 1 m devant le ciel de la page (le glb de la salle sert seulement a avoir une region), en quatre bandes de 1 m : transparente (pixels ROUGES d'alpha 0), opaque de la couleur
exacte du ciel, bleue opaque, noire a 50 % d'opacite. Les deux premieres bandes doivent donc paraitre uniformes : un liseré rouge a leur frontiere trahirait un filtrage sans alpha
premultiplie. La bande bleue est bleue, la bande noire assombrit le ciel de moitie environ.

Prerequis : pip install playwright pillow ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/image_png_alpha.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, io, json, os, pathlib, shutil, socket, struct, subprocess, sys, tempfile, time, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_pngalpha_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def png_rgba(w, h, colonne):
    """PNG RGBA 8 bits ; colonne(x) -> (r, v, b, a)"""
    brut = b"".join(b"\x00" + b"".join(bytes(colonne(x)) for x in range(w)) for _ in range(h))
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(brut)) + ch(b"IEND", b"")


def mur_glb(path):
    """sol de 40 x 40 m et un mur de 20 x 6 m en z = -5 (normale vers +z)"""
    v = [(-20, 0, -20), (20, 0, -20), (20, 0, 20), (-20, 0, 20), (-10, 0, -5), (10, 0, -5), (10, 6, -5), (-10, 6, -5)]
    pos = b"".join(struct.pack("<3f", *p) for p in v)
    idx = struct.pack("<12H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7)
    blob = pos + idx
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-20, 0, -20], "max": [20, 6, 20]},
                       {"bufferView": 1, "componentType": 5123, "count": 12, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.1, 0.6, 0.1, 1], "metallicFactor": 0, "roughnessFactor": 1}, "doubleSided": True}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
         "nodes": [{"mesh": 0, "name": "salle"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    blob += bytes(-len(blob) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def serveur(dossier):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); return proc, port
        except OSError:
            time.sleep(0.1)
    sys.exit("[ECHEC] serveur http")


PROJ = """([x, y, z]) => { const v = window.__v; v.camera.updateMatrixWorld(true);
    const p = v.camera.position.clone().set(x, y, z).project(v.camera), r = v.renderer.domElement.getBoundingClientRect();
    return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; }"""


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


async def main():
    from playwright.async_api import async_playwright
    from PIL import Image
    site = tmp / "site"; site.mkdir()
    mur_glb(tmp / "salle.glb")
    # seize colonnes de 4 pixels de haut : 0-3 transparent (rouge, alpha 0), 4-7 couleur du ciel opaque, 8-11 bleu opaque, 12-15 noir a 50 %
    (site / "voile.png").write_bytes(png_rgba(16, 4, lambda x: (255, 0, 0, 0) if x < 4 else ((135, 206, 235, 255) if x < 8 else ((0, 0, 255, 255) if x < 12 else (0, 0, 0, 128)))))
    (tmp / "zones.json").write_text(json.dumps([{"id": "voile", "type": "image", "target": "voile.png", "x": 0, "y": 3, "z": -4.98, "yaw": 0, "w": 4, "h": 0}]), encoding="utf-8")
    out = site / "page.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "salle.glb"), "-o", str(out), "--zones", str(tmp / "zones.json"), "--no-sea", *vend], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    proc, port = serveur(site)
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            pg = await br.new_page(locale="fr-FR", viewport={"width": 1000, "height": 700}); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/page.html")
            await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
            await pg.wait_for_function("(() => { let ok = false; window.__v.scene.traverse(o => { if (o.isMesh && o.material.map && o.material.map.image && o.material.map.image.width === 16) ok = true; }); return ok; })()", timeout=20000)
            await pg.evaluate("(() => { const v = window.__v; v.camera.position.set(0, 3, 4.5); v.controls.target.set(0, 3, -5); v.controls.update(); })()")
            await pg.evaluate("['helpHead', 'stateHead', 'spawnHead'].forEach(i => { const e = document.getElementById(i); if (e && e.parentElement) e.parentElement.style.visibility = 'hidden'; })")
            await pg.wait_for_timeout(1200)
            pts = {}
            for nom, x in (("transparent", -1.5), ("cielop", -0.5), ("bleu", 0.5), ("noir50", 1.5), ("mur", -6)):   # « mur » : un point du ciel, a gauche du tableau
                pts[nom] = await pg.evaluate(PROJ, [x, 3, -4.98 if nom != "mur" else -5])
            img = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
            px = {k: img.getpixel((int(round(v[0])), int(round(v[1])))) for k, v in pts.items()}
            print("pixels :", px)
            # frontiere transparent -> bleu (x = -0,5 m) : aucun pixel ne doit etre rouge (le rouge des pixels d'alpha 0 ne doit pas deteindre)
            a, b = await pg.evaluate(PROJ, [-1.25, 3, -4.98]), await pg.evaluate(PROJ, [-0.75, 3, -4.98])
            y0 = int(round(a[1])); ligne = [img.getpixel((x, y0)) for x in range(int(a[0]), int(b[0]) + 1)]
            mur, tr, bl, no = px["mur"], px["transparent"], px["bleu"], px["noir50"]
            ciel = px["mur"]
            lisere = max(sum(abs(p[k] - ciel[k]) for k in range(3)) for p in ligne)
            rapport(sum(abs(a - b) for a, b in zip(tr, mur)) < 45, "PNG : la partie transparente montre le fond (pas de rouge, pas de fond opaque)", (tr, mur))
            rapport(bl[2] > 150 and bl[0] < 80, "PNG : la partie opaque est bleue", bl)
            rapport(0.25 * lum(mur) < lum(no) < 0.75 * lum(mur), "PNG : la partie a 50 % d'opacite assombrit le fond de moitie environ", (no, mur))
            print("ecart maximal au ciel sur la frontiere (somme R+V+B) :", lisere)
            rapport(lisere < 12, "frontiere transparent / opaque : pas de liseré (le rouge des pixels d'alpha 0 ne deteint pas)", (lisere, ligne))
            rapport(not errs, "aucune erreur JavaScript", errs)
            await br.close()
    finally:
        proc.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
