#!/usr/bin/env python3
"""Animations de texture par vignettes dans la page (1.15.223, Chromium sans tete) : un GLB dont le materiau porte extras.texAnim (ecrit par oar2glb --anim-play)
voit sa texture decalee d'une vignette a la fois (repeat / offset), comme OpenSim : vignette de repos au depart, puis la suite, sur la grille sx x sy.

Prerequis : python build.py avant ; pip install playwright. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/anim_texture_page.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, shutil, socket, struct, subprocess, sys, tempfile, time, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_texanim_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def planche_png(sx=4, sy=4, cel=8):
    w, h = sx * cel, sy * cel
    lignes = []
    for y in range(h):
        row = b""
        for x in range(w):
            k = y // cel * sx + x // cel
            row += bytes((k * 16 % 256, 255 - k * 16 % 256, 128))
        lignes.append(b"\x00" + row)
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(b"".join(lignes))) + ch(b"IEND", b"")


def glb_flamme(path, texanim, deux=False):
    """un plan vertical de 2 x 2 m (normale +z) a la planche 4 x 4"""
    v = [(-1, 0, 0), (1, 0, 0), (1, 2, 0), (-1, 2, 0)]
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    pos = b"".join(struct.pack("<3f", *p) for p in v)
    tex = b"".join(struct.pack("<2f", *p) for p in uv)
    idx = struct.pack("<6H", 0, 1, 2, 0, 2, 3) + b"\0\0\0\0"
    img = planche_png()
    img += bytes(-len(img) % 4)
    blob = pos + tex + idx + img
    mat = {"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "alphaMode": "BLEND", "extras": {"texAnim": texanim} if texanim else {}}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(tex)},
                         {"buffer": 0, "byteOffset": len(pos) + len(tex), "byteLength": 12}, {"buffer": 0, "byteOffset": len(pos) + len(tex) + 16, "byteLength": len(img)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-1, 0, 0], "max": [1, 2, 0]},
                       {"bufferView": 1, "componentType": 5126, "count": 4, "type": "VEC2"},
                       {"bufferView": 2, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "images": [{"bufferView": 3, "mimeType": "image/png"}], "samplers": [{"magFilter": 9729, "minFilter": 9729, "wrapS": 33071, "wrapT": 33071}],
         "textures": [{"sampler": 0, "source": 0}], "materials": [mat],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "TEXCOORD_0": 1}, "indices": 2, "material": 0}]}],
         "nodes": [{"mesh": 0, "name": "flamme"}], "scenes": [{"nodes": [0]}], "scene": 0}
    if deux:      # 1.15.224 : un second maillage, MEME materiau, place en premier et loin sur le cote (hors champ quand on regarde la flamme)
        g["nodes"] = [{"mesh": 0, "name": "loin", "translation": [60, 0, 0]}, {"mesh": 0, "name": "flamme"}]
        g["scenes"] = [{"nodes": [0, 1]}]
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


LIRE = """() => { const out = []; window.__v.scene.traverse(o => { if (o.isMesh && o.material && o.material.userData && o.material.userData.texAnim) { const t = o.material.map;
    out.push({ rx: t.repeat.x, ry: t.repeat.y, ox: t.offset.x, oy: t.offset.y }); } }); return out; }"""
# 1.15.225 : les tuiles recopient les materiaux en JSON (userData compris) : rien de circulaire dedans
JSON_OK = """() => { let n = 0; window.__v.scene.traverse(o => { if (o.isMesh && o.material && o.material.userData && o.material.userData.texAnim) { JSON.stringify(o.material.userData); o.material.clone(); n++; } }); return n; }"""


async def essai(p, nom, texanim, attendu_mouvement, pastel=None, deux=False):
    site = tmp / nom; site.mkdir()
    glb_flamme(site / "f.glb", texanim, deux)
    out = site / "page.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(site / "f.glb"), "-o", str(out), "--no-sea", *vend], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    proc, port = serveur(site)
    try:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        for essai_n in range(3):          # le lancement de Chromium echoue parfois sans raison (machine chargee) : trois essais
            try:
                br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
                break
            except Exception:
                if essai_n == 2:
                    raise
                await asyncio.sleep(1.5)
        pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/page.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        await pg.wait_for_timeout(300)
        try:
            rapport(await pg.evaluate(JSON_OK) > 0, "%s : userData du materiau sans structure circulaire (JSON.stringify, clone)" % nom)
        except Exception as ex:
            rapport(False, "%s : userData du materiau sans structure circulaire" % nom, str(ex)[:200])
        vus = []
        if deux:
            await pg.evaluate("() => window.__v.frame([0, 0, 1], [-30, 15, 0], 0.06)")
            await pg.wait_for_timeout(700)
        for _ in range(24):
            e = await pg.evaluate(LIRE)
            vus.append(e[0] if e else None)
            await pg.wait_for_timeout(110)
        if pastel is not None:
            try:
                import io
                from PIL import Image
                await pg.evaluate("([c, t]) => window.__v.frame(c, t, 0.3)", [[0, 16, 4], [0, 16, 0]])
                await pg.wait_for_timeout(700)
                xy = await pg.evaluate("""() => { const v = window.__v; let c = null; v.scene.traverse(o => { if (o.isMesh && o.material.userData.texAnim) c = new o.position.constructor().setFromMatrixPosition(o.matrixWorld); });
                    c.y += 1; v.camera.updateMatrixWorld(true); const p = c.project(v.camera), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; }""")
                im = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
                pastel.append(im.getpixel((int(xy[0]), int(xy[1]))))
            except ImportError:
                pass
        await br.close()
        return vus, errs
    finally:
        proc.kill()


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        ta = {"sx": 4, "sy": 4, "seq": list(range(16)), "rate": 12.0, "loop": True, "pingpong": False, "reverse": False, "rest": 5}
        vus, errs = await essai(p, "joue", ta, True)
        ok = all(v for v in vus)
        rapport(ok, "le materiau a une texture copiee avec repeat / offset", vus[:1])
        if ok:
            ex, ey = 0.5 / 32, 0.5 / 32
            rapport(all(abs(v["rx"] - (0.25 - 2 * ex)) < 1e-6 and abs(v["ry"] - (0.25 - 2 * ey)) < 1e-6 for v in vus), "repetition = une vignette (1/4), moins un demi-pixel de chaque cote", vus[0])
            cases = {(round((v["ox"] - ex) * 4), round((v["oy"] - ey) * 4)) for v in vus}
            rapport(all(0 <= c < 4 and 0 <= r < 4 for c, r in cases), "decalage sur la grille 4 x 4", sorted(cases))
            rapport(len(cases) >= 5, "la vignette change au fil du temps (>= 5 vignettes vues en 2,6 s a 12 par seconde)", sorted(cases))
        rapport(not errs, "aucune erreur JavaScript", errs)
        ta1 = dict(ta, rate=0.0)
        vus, errs = await essai(p, "fixe", ta1, False)
        cases = {(round(v["ox"] * 4), round(v["oy"] * 4)) for v in vus if v}
        rapport(cases == {(1, 1)}, "cadence 0 : reste sur la vignette de repos (5 = colonne 1, rangee 1)", sorted(cases))
        ta2 = dict(ta, seq=[0, 1, 2], rate=30.0, loop=False, rest=0)
        vus, errs = await essai(p, "unefois", ta2, False)
        cases = [(round(v["ox"] * 4), round(v["oy"] * 4)) for v in vus if v]
        rapport(cases[-1] == (2, 0) and (2, 0) in cases, "sans boucle : s'arrete sur la derniere vignette (2)", cases[-3:])
        # la vignette affichee est bien la bonne (couleur de la case : r = 16 k mod 256, v = 255 - r ; case 1 = colonne 1 rangee 0, case 4 = colonne 0 rangee 1)
        for k, att in ((1, 16 / 239), (4, 64 / 191)):
            px = []
            await essai(p, "pix%d" % k, dict(ta, rate=0.0, rest=k, seq=[k, 0]), False, px)
            if px:
                r, v = px[0][0], px[0][1]
                rapport(v > 0 and abs(r / v - att) < 0.06, "vignette de repos %d : la case affichee a la bonne couleur (r/v = %.3f attendu, mesure %.3f)" % (k, att, r / v if v else -1), px[0])
        # deux maillages au meme materiau, le premier hors champ : l'animation tourne tout de meme (avant 1.15.224, il la figeait)
        vus, errs = await essai(p, "partage", ta, True, None, True)
        cases = {(round(v["ox"] * 4), round(v["oy"] * 4)) for v in vus if v}
        rapport(len(cases) >= 4 and not errs, "materiau partage, premier maillage hors champ : la vignette change quand meme", (sorted(cases), errs))
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
