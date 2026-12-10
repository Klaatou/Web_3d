#!/usr/bin/env python3
"""Diaporama d'une zone « image » (imageFolder + tracks) : meme image pour tous les visiteurs au meme instant, quelle que soit leur position (Chromium sans tete).

Six images unies (rouge, vert, bleu, jaune, cyan, magenta) dans un dossier ; zone { image: "", imageFolder: "diapo", tracks: [...], every: 10, fade: 2 }. Date.now est piloté par la page
de test : image n = floor(T / 10 s) modulo 6. On verifie : la couleur au centre du tableau a chaque image (et le retour au debut), le fondu a mi-parcours (mélange des deux couleurs),
que deux visiteurs places differemment voient la meme couleur, que l'ordre melange (shuffle) est le meme chez les deux, que seules deux images sont demandees au chargement (chargement
paresseux), et le titre tire du nom du fichier.

Prerequis : pip install playwright pillow ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/image_diaporama.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, io, json, os, pathlib, shutil, socket, struct, subprocess, sys, tempfile, time, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_diapo_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0
COULEURS = [(255, 0, 0), (0, 200, 0), (0, 0, 255), (255, 255, 0), (0, 255, 255), (255, 0, 255)]
NOMS = ["1-rouge.png", "2-vert.png", "3-bleu.png", "4-jaune.png", "5-cyan.png", "6-magenta.png"]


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
HORLOGE = "window.__T = 603000; const n0 = Date.now.bind(Date); Date.now = () => window.__T === null ? n0() : window.__T;"


def proche(a, b, tol=40):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


async def centre(pg):
    from PIL import Image
    xy = await pg.evaluate(PROJ, [0, 3, -4.98])
    img = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
    return img.getpixel((int(round(xy[0])), int(round(xy[1]))))


async def attendre(pg, voulu, delai=15.0):
    """interroge le pixel central jusqu'a la couleur voulue ; renvoie (atteint, dernier pixel)"""
    fin = time.time() + delai; px = None
    while time.time() < fin:
        px = await centre(pg)
        if proche(px, voulu):
            return True, px
        await pg.wait_for_timeout(400)
    return False, px


async def ouvrir(br, port, camera):
    pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 650}); pg.errs = []; pg.demandes = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.on("request", lambda q: pg.demandes.append(q.url))
    await pg.add_init_script(HORLOGE)
    await pg.goto(f"http://127.0.0.1:{port}/page.html")
    await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await pg.evaluate("(c) => { const v = window.__v; v.camera.position.set(c[0], c[1], c[2]); v.controls.target.set(0, 3, -5); v.controls.update(); }", camera)
    await pg.evaluate("['helpHead', 'stateHead', 'spawnHead'].forEach(i => { const e = document.getElementById(i); if (e && e.parentElement) e.parentElement.style.visibility = 'hidden'; })")
    return pg


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; (site / "diapo").mkdir(parents=True)
    mur_glb(tmp / "salle.glb")
    for n, c in zip(NOMS, COULEURS):
        (site / "diapo" / n).write_bytes(png_rgba(8, 8, lambda x, c=c: (*c, 255)))
    # --image-list : diaporama.json du dossier (ordre naturel : 2 avant 10)
    (site / "diapo" / "10-gris.png").write_bytes(png_rgba(8, 8, lambda x: (128, 128, 128, 255)))
    r0 = subprocess.run([sys.executable, str(DIST / "glb2html.py"), "--image-list", str(site / "diapo")], capture_output=True, text=True)
    lst = json.loads((site / "diapo" / "diaporama.json").read_text(encoding="utf-8")).get("tracks") if (site / "diapo" / "diaporama.json").exists() else None
    rapport(r0.returncode == 0 and lst == NOMS + ["10-gris.png"], "--image-list : diaporama.json du dossier, ordre naturel (10 apres 6)", (r0.returncode, lst, r0.stderr[-200:]))
    (site / "diapo" / "10-gris.png").unlink(); (site / "diapo" / "diaporama.json").unlink()
    zone = {"image": "", "imageFolder": "diapo", "tracks": NOMS, "x": 0, "y": 3, "z": -4.98, "w": 2, "h": 2, "every": 10, "fade": 2}
    (tmp / "zones.json").write_text(json.dumps([dict(zone, id="diapo")]), encoding="utf-8")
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
            A = await ouvrir(br, port, (0, 3, 4.5))
            B = await ouvrir(br, port, (1.5, 3.4, 3.2))   # un autre visiteur, ailleurs
            # chargement paresseux : au plus la courante et la suivante (horloge figee a 60 x 10 s + 3 s : image 1 courante, image 2 suivante)
            await A.wait_for_timeout(2500)
            png = {u.rsplit("/", 1)[-1] for u in A.demandes if "/diapo/" in u and u.endswith(".png")}
            rapport(png == {"1-rouge.png", "2-vert.png"}, "chargement paresseux : seules l'image courante et la suivante sont demandees", (sorted(png), [u.rsplit("/", 2)[-2:] for u in A.demandes if u.endswith(".png")]))
            def T(slot, phase): return int((slot * 10 + phase) * 1000)
            suite = []
            for slot in (60, 61, 62, 63, 64, 65, 66):   # 66 : retour a la premiere image (60 modulo 6 = 0)
                for pg in (A, B):
                    await pg.evaluate("(t) => { window.__T = t; }", T(slot, 3))
                voulu = COULEURS[slot % 6]
                okA, pa = await attendre(A, voulu); okB, pb = await attendre(B, voulu)
                rapport(okA and okB, f"image {slot % 6 + 1} pour les deux visiteurs, places differemment", (voulu, pa, pb))
                suite.append(pa)
            # titre tire du nom de fichier (apres le premier tiret)
            d = await A.evaluate("window.__v.imageDiag ? window.__v.imageDiag().map(x => [x.id, x.cap, x.loaded]) : null")
            rapport(d is not None and any(x[1] == "rouge" for x in d), "titre de l'image courante = texte apres le tiret du nom de fichier", d)
            # fondu : image 1 -> image 2 a mi-parcours (phase 9 s sur 10, fondu de 2 s : 50 %)
            for pg in (A, B):
                await pg.evaluate("(t) => { window.__T = t; }", T(60, 3))
            await attendre(A, COULEURS[0]); await attendre(B, COULEURS[0])
            for pg in (A, B):
                await pg.evaluate("(t) => { window.__T = t; }", T(60, 9))
            await A.wait_for_timeout(1500); await B.wait_for_timeout(1500)
            ma, mb = await centre(A), await centre(B)
            attendu = tuple((a + b) // 2 for a, b in zip(COULEURS[0], COULEURS[1]))
            rapport(proche(ma, attendu, 45) and proche(mb, attendu, 45), "fondu a mi-parcours : melange de l'image courante et de la suivante", (attendu, ma, mb))
            await A.close(); await B.close()
            # ordre melange : meme chez deux visiteurs, et c'est une permutation
            (tmp / "zones.json").write_text(json.dumps([dict(zone, id="diapo", shuffle=True)]), encoding="utf-8")
            r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "salle.glb"), "-o", str(out), "--zones", str(tmp / "zones.json"), "--no-sea", *vend], capture_output=True, text=True)
            if r.returncode:
                sys.exit(f"[ECHEC] generation (shuffle)\n{r.stdout}{r.stderr}")
            out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
            A = await ouvrir(br, port, (0, 3, 4.5)); B = await ouvrir(br, port, (-1.5, 2.5, 3.0))
            seqA, seqB = [], []
            for slot in range(60, 66):
                for pg in (A, B):
                    await pg.evaluate("(t) => { window.__T = t; }", T(slot, 3))
                await A.wait_for_timeout(1800); await B.wait_for_timeout(1800)
                seqA.append(await centre(A)); seqB.append(await centre(B))
            rapport(all(proche(a, b, 25) for a, b in zip(seqA, seqB)), "ordre melange identique chez les deux visiteurs", (seqA, seqB))
            rapport(all(any(proche(s, c, 40) for s in seqA) for c in COULEURS), "ordre melange : les six images passent, chacune une fois par tour", seqA)
            rapport(not A.errs and not B.errs, "aucune erreur JavaScript", (A.errs, B.errs))
            await br.close()
    finally:
        proc.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    asyncio.run(main())
