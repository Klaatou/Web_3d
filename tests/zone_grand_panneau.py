#!/usr/bin/env python3
"""Test 1.13.73 : un panneau (zone image, video, tableau de portail) peut faire jusqu'a 100 m de large et 100 m de haut (avant : 10 m et 6 m) ;
les autres zones (panneau de texte, etc.) gardent leurs bornes. Verifie les DEUX nettoyeurs : cleanZone (core.js, page et viewer) et clean_zones (glb2html.py).
Prerequis : pip install playwright && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import asyncio, importlib.util, os, pathlib, shutil, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


CAS = [dict(id="img", type="image", target="fond.jpg", w=50, h=0, x=0, y=15, z=-20),
       dict(id="imgh", type="image", target="fond.jpg", w=500, h=40, x=0, y=15, z=-20),
       dict(id="vid", type="video", target="v.mp4", w=80, h=45, x=0, y=15, z=-20),
       dict(id="txt", type="url", target="https://exemple.org", w=50, h=50, x=0, y=15, z=-20)]


async def main():
    from playwright.async_api import async_playwright
    spec = importlib.util.spec_from_file_location("g2h", DIST / "glb2html.py"); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    py = {z["id"]: z for z in g.clean_zones(CAS, "private", [])}
    rapport(py["img"]["w"] == 50 and py["img"]["h"] == 0, "Python : image 50 m, hauteur d'apres l'image", py["img"])
    rapport(py["imgh"]["w"] == 100 and py["imgh"]["h"] == 40, "Python : 500 m ramene a 100 m, hauteur 40 m gardee", py["imgh"])
    rapport(py["vid"]["w"] == 80 and py["vid"]["h"] == 45, "Python : video 80 m x 45 m", py["vid"])
    rapport(py["txt"]["w"] == 10 and py["txt"]["h"] == 6, "Python : une zone qui n'est pas un panneau garde 10 m x 6 m", py["txt"])
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_gp_"))
    shutil.copy(DIST / "glb-viewer.html", tmp / "glb-viewer.html")
    if (DIST / "lib").exists():
        shutil.copytree(DIST / "lib", tmp / "lib")
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"], **kw)
        pg = await br.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto((tmp / "glb-viewer.html").as_uri())
        await pg.wait_for_function("window.__viewer", timeout=60000)
        js = await pg.evaluate("(zs) => Object.fromEntries(window.__viewer.setZones(zs, { editor: true }).map(z => [z.id, [z.w, z.h]]))", CAS)
        rapport(js["img"] == [50, 0], "page : image 50 m, hauteur d'apres l'image", js["img"])
        rapport(js["imgh"] == [100, 40], "page : 500 m ramene a 100 m, hauteur 40 m gardee", js["imgh"])
        rapport(js["vid"] == [80, 45], "page : video 80 m x 45 m", js["vid"])
        rapport(js["txt"] == [10, 6], "page : une zone qui n'est pas un panneau garde 10 m x 6 m", js["txt"])
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
