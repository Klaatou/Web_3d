#!/usr/bin/env python3
"""Test 1.13.70 : les petites parentheses (et les etiquettes de l'editeur) se voient devant un mur transparent.
Cause du defaut : renderer.sortObjects = false ignore renderOrder ; un mur en materiau transparent dessine apres le sprite le recouvrait.
Scene : un mur clair de 20 x 12 m, un tableau radio (zone image + radio) pose dessus, la source entendue (setHeard). On compare deux images
de la meme page, source entendue puis non entendue : devant un mur transparent comme devant un mur opaque, des pixels doivent differer
autour du tableau (les parentheses). Sur l'ancien code, le mur transparent ne laissait aucune difference.
Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/pulse_mur.py
"""
import asyncio, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_pm_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"), flush=True)
    echecs += not ok


def png(w, h, rgb):
    brut = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(brut)) + ch(b"IEND", b"")


def mur_glb(path, transparent):
    """sol de 40 x 40 m et un mur clair de 20 x 12 m en z = -5 ; materiau transparent (BLEND, opacite 0,99) ou opaque"""
    v = [(-20, 0, -20), (20, 0, -20), (20, 0, 20), (-20, 0, 20), (-10, 0, -5), (10, 0, -5), (10, 12, -5), (-10, 12, -5)]
    pos = b"".join(struct.pack("<3f", *p) for p in v)
    blob = pos + struct.pack("<12H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7)
    mat = {"pbrMetallicRoughness": {"baseColorFactor": [0.75, 0.75, 0.72, 0.99 if transparent else 1], "metallicFactor": 0, "roughnessFactor": 1},
           "emissiveFactor": [0.55, 0.55, 0.53], "doubleSided": True}
    if transparent:
        mat["alphaMode"] = "BLEND"
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 24}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-20, 0, -20], "max": [20, 12, 20]},
                       {"bufferView": 1, "componentType": 5123, "count": 12, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
         "materials": [mat], "nodes": [{"mesh": 0, "name": "salle"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob))
                     + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def serveur(dossier):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), 0.2).close(); return proc, port
        except OSError:
            time.sleep(0.1)
    sys.exit("[ECHEC] serveur de test")


def fabrique(nom, transparent):
    site = tmp / nom; site.mkdir()
    mur_glb(tmp / (nom + ".glb"), transparent)
    (site / "t.png").write_bytes(png(64, 48, (60, 20, 40)))
    zones = [dict(id="r", image="t.png", radio=["http://127.0.0.1:9/flux"], w=2, h=1.5, x=0, y=17.2, z=-4.98, radius=30)]
    (tmp / (nom + ".json")).write_text(json.dumps(zones), encoding="utf-8")
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / (nom + ".glb")), "-o", str(site / "page.html"), "--zones", str(tmp / (nom + ".json")), "--no-sea", *vend],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    h = site / "page.html"
    h.write_text(h.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    return site


def diff_pixels(a, b, boite):
    from PIL import Image, ImageChops
    d = ImageChops.difference(Image.open(a).convert("RGB").crop(boite), Image.open(b).convert("RGB").crop(boite)).convert("L")
    return sum(1 for p in d.getdata() if p > 25)


async def main():
    from playwright.async_api import async_playwright
    sites = {"opaque": fabrique("opaque", False), "transparent": fabrique("transparent", True)}
    procs = []
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"], **kw)
            for nom, site in sites.items():
                proc, port = serveur(site); procs.append(proc)
                pg = await br.new_page(locale="fr-FR", viewport={"width": 1100, "height": 600}); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(f"http://127.0.0.1:{port}/page.html")
                await pg.wait_for_function("document.getElementById('msg') === null", timeout=90000)
                await pg.evaluate("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
                await pg.evaluate("window.__v.walkStart({ pos: [0, 15, 3], yaw: 0 })"); await pg.wait_for_timeout(1500)
                await pg.evaluate("window.__v.setHeard(null)"); await pg.wait_for_timeout(1200)
                sans = tmp / f"{nom}_sans.png"; await pg.screenshot(path=str(sans))
                await pg.evaluate("window.__v.setHeard('r')"); await pg.wait_for_timeout(1200)
                info = await pg.evaluate("window.__v.pulseInfo()")
                n = 0
                for k in range(4):   # quatre images de l'animation : au moins une doit montrer la source entendue
                    av = tmp / f"{nom}_avec{k}.png"; await pg.screenshot(path=str(av))
                    n = max(n, diff_pixels(sans, av, (480, 140, 620, 240))); await pg.wait_for_timeout(260)
                rapport(info["zones"] == ["r"], f"mur {nom} : la source de la zone est entendue", info)
                rapport(n >= 12, f"mur {nom} : les parentheses se voient devant le mur ({n} pixels changes, 12 au moins attendus)", n)
                rapport(not errs, f"mur {nom} : aucune erreur de page", errs[:3])
                await pg.close()
            await br.close()
    finally:
        for pr in procs:
            pr.terminate()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
