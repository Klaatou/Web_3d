#!/usr/bin/env python3
"""Adresse #pos= collee dans la barre d'adresse d'une page deja ouverte (lot 1.14.4, Chromium sans tete).

Page exportee (glb2html) servie en http, promenade lancee (F) : changer seulement le fragment de l'adresse (#pos=x,y,z[,yaw]), comme un collage dans la barre d'adresse,
ne recharge pas la page mais deplace l'avatar a ce point (position et yaw) ; en vue globale la cible se deplace ; un #pos= invalide est ignore sans erreur ; un fragment sans #pos= ne bouge rien.

Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/yaw_etat.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, re, shutil, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_poshash_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def sol_glb(path):
    v = [(-20, 0, -20), (20, 0, -20), (20, 0, 20), (-20, 0, 20)]
    pos = b"".join(struct.pack("<3f", *p) for p in v)
    idx = struct.pack("<6H", 0, 2, 1, 0, 3, 2)
    blob = pos + idx
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(idx)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-20, 0, -20], "max": [20, 0, 20]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}], "scenes": [{"nodes": [0]}], "scene": 0}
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


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(tmp / "sol.glb")
    out = site / "page.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--no-sea", *vend], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    proc, port = serveur(site)
    base = f"http://127.0.0.1:{port}/page.html"
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            pg = await br.new_page(locale="fr-FR")
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(base)
            await pg.wait_for_function("window.__v && window.__v.model", timeout=60000)
            await pg.wait_for_timeout(800)
            await pg.evaluate("window.__marque = 42")
            info = lambda: pg.evaluate("document.getElementById('posInfo').textContent")
            coll = lambda h: pg.goto(base + h)   # meme document, autre fragment : ce que fait un collage dans la barre d'adresse
            # vue globale : la cible se deplace
            await coll("#pos=7,0,-9"); await pg.wait_for_timeout(700)
            t = await info()
            rapport(await pg.evaluate("window.__marque") == 42, "la page n'est pas rechargee", "rechargee")
            rapport(bool(re.search(r"x 7\.0 .* z -9\.0", t)), "vue globale : la cible va au point de #pos=", t)
            # promenade : l'avatar est pose au point, avec le yaw
            await pg.keyboard.press("f"); await pg.wait_for_function("window.__v.walking", timeout=10000)
            await coll("#pos=5,0,6,1.5"); await pg.wait_for_timeout(900)
            t = await info()
            m = re.fullmatch(r"Position avatar : x (-?\d+\.\d) · y (-?\d+\.\d) · z (-?\d+\.\d) m · yaw (-?\d+\.\d\d) rad", t)
            rapport(bool(m) and m[1] == "5.0" and m[3] == "6.0" and m[4] == "1.50", "promenade : position et yaw de #pos=5,0,6,1.5", t)
            avant = await info()
            for h, nom in (("#pos=abc", "valeur non numerique"), ("#pos=1,2", "deux nombres"), ("#pos=1e9,0,0", "valeur hors bornes"), ("#autre=1", "fragment sans #pos=")):
                await coll(h); await pg.wait_for_timeout(500)
                rapport(await info() == avant, f"{nom} : rien ne bouge", await info())
            rapport(await pg.evaluate("window.__marque") == 42, "toujours pas rechargee", "rechargee")
            rapport(not [e for e in errs], "aucune erreur JavaScript", errs)
            await br.close()
    finally:
        proc.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
