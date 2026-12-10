#!/usr/bin/env python3
"""Test 1.13.49 : volume propre a chaque flux d'une radio (3e element { gain }).
Un flux peut avoir un 3e element { "gain": 0.5 } : volume du flux, de 0,01 a moins de 1, applique en plus du volume de la page (on ne peut que baisser : l'element audio ne depasse pas 1) ;
sans gain, ou avec un gain de 1 et plus, nul ou qui n'est pas un nombre : le flux garde son volume (cle ecartee). Hors navigateur : clean_zones (Python) et zoneIn (JavaScript) nettoient
le gain de la meme facon. Dans Chromium : le niveau reel de l'element audio suit le flux choisi (flux sans gain = 1, flux a 0,5 = la moitie, retour au premier flux = 1).
Prerequis : pip install playwright websockets && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, math, os, pathlib, runpy, struct, subprocess, sys, tempfile, threading, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_radio_gain_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def sol_glb(path):
    pos = struct.pack("<12f", -150, 0, -150, 150, 0, -150, 150, 0, 150, -150, 0, 150)
    blob = pos + struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-150, 0, -150], "max": [150, 0, 150]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob))
                     + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def wav(path, secondes=20):
    n = 8000 * secondes
    data = bytes(int(128 + 100 * math.sin(2 * math.pi * 440 * i / 8000)) for i in range(n))
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)



class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Serveur(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            super().handle_error(request, client_address)




G = runpy.run_path(str(DIST / "glb2html.py"))
print("--- 1. Python : clean_zones")
FLUX = [["A", "https://h/a"], ["B", "https://h/b", {"gain": 0.5}], ["C", "https://h/c", {"gain": 0.25, "poster": "c.png"}], ["D", "https://h/d", {"gain": 2}],
        ["E", "https://h/e", {"gain": 0}], ["F", "https://h/f", {"gain": "0.5"}], ["G", "https://h/g", {"gain": True}], ["H", "https://h/h", {"gain": 1}],
        ["I", "https://h/i", {"gain": 0.12345}], ["J", "https://h/j", {"gain": 0.01}], ["K", "https://h/k", {"gain": 0.009}]]
py = G["clean_zones"]([{"id": "g1", "x": 1, "y": 2, "z": 3, "radio": FLUX}], "private")[0]["streams"]
ATT = [["A", "https://h/a"], ["B", "https://h/b", {"gain": 0.5}], ["C", "https://h/c", {"poster": "c.png", "gain": 0.25}], ["D", "https://h/d"], ["E", "https://h/e"],
       ["F", "https://h/f"], ["G", "https://h/g"], ["H", "https://h/h"], ["I", "https://h/i", {"gain": 0.123}], ["J", "https://h/j", {"gain": 0.01}], ["K", "https://h/k"]]
rapport(py == ATT, "gain : garde de 0,01 a moins de 1 (arrondi a 3 decimales), ecarte sinon (1 et plus, 0, texte, booleen) ; garde avec les autres cles", [(a, b) for a, b in zip(py, ATT) if a != b])
pyz = G["clean_zones"]([{"id": "g1", "x": 1, "y": 2, "z": 3, "radio": FLUX}], "private")
rapport(G["clean_zones"](pyz, "private") == pyz, "clean_zones idempotent")


def page(port):
    u = lambda n: f"http://127.0.0.1:{port}/{n}"
    zones = [{"id": "g1", "label": "Zone gain", "x": 0, "y": 15, "z": 0, "radius": 30,
              "radio": [["Fort", u("flux.wav")], ["Moitie", u("flux.wav"), {"gain": 0.5}], ["Quart", u("flux.wav"), {"gain": 0.25}], ["Trop", u("flux.wav"), {"gain": 2}]]}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = tmp / "p.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--zones", str(tmp / "z.json"), "--no-sea", *vend], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    t = out.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const RADIO = (() => {", "const RADIO = window.__r = (() => {")):
        if a not in t:
            sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
        t = t.replace(a, b, 1)
    out.write_text(t, encoding="utf-8")


async def main():
    from playwright.async_api import async_playwright
    sol_glb(tmp / "sol.glb"); wav(tmp / "flux.wav")
    srv = Serveur(("127.0.0.1", 0), functools.partial(Handler, directory=str(tmp)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    page(port)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        pg = await (await br.new_context(locale="fr-FR", viewport={"width": 1000, "height": 700})).new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/p.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        ev = pg.evaluate
        await ev("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
        print("--- 2. dans Chromium : JavaScript nettoie comme Python, puis le volume suit le flux")
        js = await ev("window.__v.getZones().find(z => z.id === 'g1').streams")
        rapport(js == [["Fort", f"http://127.0.0.1:{port}/flux.wav"], ["Moitie", f"http://127.0.0.1:{port}/flux.wav", {"gain": 0.5}], ["Quart", f"http://127.0.0.1:{port}/flux.wav", {"gain": 0.25}],
                       ["Trop", f"http://127.0.0.1:{port}/flux.wav"]], "JavaScript : memes flux que Python (gain 2 ecarte)", js)
        await ev("window.__v.walkStart({ pos: [0, 15, 250], yaw: 0 })"); await pg.wait_for_timeout(400)
        await ev("window.__v.teleportTo([0, 15, 10], 0)"); await pg.wait_for_timeout(1200)

        async def niveau(i):
            await ev(f"window.__r.setIdx({i})")
            try:
                await pg.wait_for_function("window.__r.level() > 0", timeout=8000)
            except Exception:
                pass
            await pg.wait_for_timeout(300)
            return await ev("window.__r.level()")

        base = await niveau(0)
        rapport(base > 0.05, "flux sans gain : le son est audible (niveau de reference)", base)
        for i, nom, k in ((1, "gain 0,5", 0.5), (2, "gain 0,25", 0.25), (3, "gain 2 (ecarte)", 1.0), (0, "retour au premier flux", 1.0)):
            n = await niveau(i)
            rapport(abs(n / base - k) < 0.01, f"flux {i + 1} ({nom}) : le niveau vaut {k} fois celui du flux de reference", (n, base))
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()
    srv.shutdown()

asyncio.run(main())
print("\nTous les controles passent." if not echecs else f"\n{echecs} echec(s).")
sys.exit(1 if echecs else 0)
