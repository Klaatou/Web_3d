#!/usr/bin/env python3
"""Test 1.13.57 : numero du flux dans le titre de la fenetre Son et dans la liste des flux d'une radio.
Titre de la fenetre Son : « Son · Radio (2/4) » (flux ecoute / nombre de flux de la zone) quand la zone a plusieurs flux ; un seul flux : « Son · Radio » sans compteur ;
il suit le choix du flux (liste de Son ou de l'Etat) et le changement de zone. Listes des flux (fenetre Etat et fenetre Son) : chaque choix commence par son numero « 01- »
(zero a gauche, au moins 2 chiffres, autant de chiffres que le nombre de flux : 105 flux = « 001- »).
Prerequis : pip install playwright websockets && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, math, os, pathlib, struct, subprocess, sys, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_radio_compte_"))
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


def page(port):
    u = lambda n: f"http://127.0.0.1:{port}/{n}"
    # adresses distinctes : le flux retenu pour une zone est retrouve par son adresse (pickIdx)
    flux = lambda n, av="Flux": [[f"{av} {i + 1}" if i % 2 == 0 else "", u(f"flux.wav?{i}")] for i in range(n)]
    zones = [{"id": "z4", "label": "Quatre", "x": 0, "y": 15, "z": 0, "radius": 30, "radio": [["Jazz", u("flux.wav?a")], ["Rock", u("flux.wav?b")], ["Pop", u("flux.wav?c")], ["Soul", u("flux.wav?d")]]},
             {"id": "z12", "label": "Douze", "x": 100, "y": 15, "z": 0, "radius": 30, "radio": flux(12)},
             {"id": "z105", "label": "Cent cinq", "x": -100, "y": 15, "z": 0, "radius": 30, "radio": flux(105)},
             {"id": "z1", "label": "Un", "x": 0, "y": 15, "z": 100, "radius": 30, "radio": [["Seul", u("flux.wav")]]}]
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
    return out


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
        ctx = await br.new_context(locale="fr-FR", viewport={"width": 1000, "height": 700})
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/p.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        ev = pg.evaluate
        await ev("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
        titre = lambda: ev("document.getElementById('soundHead').textContent.replace(/^[\\u25B8\\u25BE]\\s*/, '').trim()")
        liste = lambda i: ev("(() => { const s = document.getElementById('" + i + "'); return { hidden: s.hidden, opts: [...s.options].map(o => o.textContent), v: s.value }; })()")

        async def aller(x, z):
            await ev(f"window.__v.teleportTo([{x}, 15, {z}], 0)"); await pg.wait_for_timeout(900)

        await ev("window.__v.walkStart({ pos: [0, 15, 250], yaw: 0 })"); await pg.wait_for_timeout(400)
        await aller(0, 10)
        await ev("document.getElementById('soundUpRadio').click()"); await pg.wait_for_timeout(500)   # ouvre la fenetre Son

        print("--- 1. zone de 4 flux : titre et listes")
        rapport(await titre() == "Son · Radio (1/4)", "titre : « Son · Radio (1/4) » au premier flux", await titre())
        s, e = await liste("soundRadioSel"), await liste("radioSel")
        att = ["01- Jazz", "02- Rock", "03- Pop", "04- Soul"]
        rapport(s["opts"] == att and e["opts"] == att and not s["hidden"], "listes des fenetres Son et Etat : numeros « 01- » devant chaque nom", (s, e))
        await ev("(() => { const s = document.getElementById('soundRadioSel'); s.value = '2'; s.dispatchEvent(new Event('change')); })()"); await pg.wait_for_timeout(400)
        rapport(await titre() == "Son · Radio (3/4)", "choisir le 3e flux dans la liste de Son : le titre dit (3/4)", await titre())
        await ev("(() => { const s = document.getElementById('radioSel'); s.value = '3'; s.dispatchEvent(new Event('change')); })()"); await pg.wait_for_timeout(400)
        rapport(await titre() == "Son · Radio (4/4)", "choisir le 4e flux dans la liste de l'Etat : le titre dit (4/4)", await titre())
        rapport((await liste("soundRadioSel"))["v"] == "3", "les deux listes restent d'accord")

        print("--- 2. 12 flux (noms vides : numero seul puis l'adresse) et 105 flux")
        await aller(100, 10)
        rapport(await titre() == "Son · Radio (1/12)", "autre zone : le titre suit (1/12)", await titre())
        s = await liste("soundRadioSel")
        rapport(s["opts"][0] == "01- Flux 1" and s["opts"][1].startswith("02- http://") and s["opts"][11].startswith("12- http://"), "12 flux : deux chiffres, nom ou adresse apres le numero", s["opts"][:2] + s["opts"][11:])
        await ev("window.__r.setIdx(11)"); await pg.wait_for_timeout(400)
        rapport(await titre() == "Son · Radio (12/12)", "dernier flux : (12/12)", await titre())
        await aller(-100, 10)
        s = await liste("soundRadioSel")
        rapport(await titre() == "Son · Radio (1/105)" and s["opts"][0] == "001- Flux 1" and s["opts"][104].startswith("105- "), "105 flux : trois chiffres (001- a 105-), titre (1/105)", (await titre(), s["opts"][0], s["opts"][104][:12]))

        print("--- 3. un seul flux, puis hors des zones")
        await aller(0, 100)
        rapport(await titre() == "Son · Radio", "un seul flux : « Son · Radio », sans compteur", await titre())
        rapport((await liste("soundRadioSel"))["hidden"], "un seul flux : pas de liste")
        await aller(0, 200)
        rapport(await titre() == "Son", "hors de toute zone : « Son » seul", await titre())
        await aller(0, 10); await pg.wait_for_timeout(300)
        rapport(await titre() == "Son · Radio (4/4)", "retour dans la zone de 4 flux : le flux retenu (4) et son compteur reviennent", await titre())
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()
    srv.shutdown()
    print("ECHECS : %d" % echecs if echecs else "TOUT PASSE")
    return echecs

if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
