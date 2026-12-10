#!/usr/bin/env python3
"""Test 1.13.56 : description propre a chaque flux d'une radio (3e element { desc }).
Un flux peut avoir un 3e element { "desc": "ligne 1\\nligne 2" } : petit texte montre a droite de la pochette dans la fenetre Son, celui du flux ecoute. Nettoyage (Python : clean_zones,
JavaScript : setZones, memes resultats) : retours a la ligne gardes (\\r\\n devient \\n), autres caracteres de controle retires, 8 lignes et 600 caracteres au plus, espaces du debut et de la fin
retires, tout ce qui n'est pas du texte ou qui est vide est ecarte (cle absente, et 3e element absent s'il n'a plus rien). Dans Chromium : la description suit le flux ecoute, garde ses
lignes, n'interprete aucune balise, se replie avec la pochette (bouton de repli), un flux sans pochette montre sa description seule.
Prerequis : pip install playwright websockets && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, math, os, pathlib, runpy, struct, subprocess, sys, tempfile, threading, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_radio_desc_"))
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


def png(path, w, h):
    ligne = b"\0" + bytes([200, 60, 60]) * w
    def bloc(t, d):
        c = t + d
        return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xffffffff)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(ligne * h)) + bloc(b"IEND", b""))


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Serveur(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            super().handle_error(request, client_address)


G = runpy.run_path(str(DIST / "glb2html.py"))
norm = lambda x: json.loads(json.dumps(x, sort_keys=True))

print("--- 1. Python : clean_zones")
CAS = [
    ["A", "https://h/a", {"desc": "Jazz\nSwing"}],                                  # garde, \n gardé
    ["B", "https://h/b", {"desc": "un\r\ndeux\rtrois"}],                            # \r\n et \r deviennent \n
    ["C", "https://h/c", {"desc": "a\x01b\tc\x7f"}],                                # controles retires (sauf \n) ; \x7f n'est pas retire (comme les autres textes)
    ["D", "https://h/d", {"desc": "\n\n  haut et bas  \n\n"}],                      # espaces et lignes vides aux extremites retires
    ["E", "https://h/e", {"desc": "\n".join(f"ligne {i}" for i in range(1, 13))}],  # 8 lignes au plus
    ["F", "https://h/f", {"desc": "x" * 700}],                                      # 600 caracteres au plus
    ["G", "https://h/g", {"desc": 5}],                                              # pas du texte
    ["H", "https://h/h", {"desc": True}],
    ["I", "https://h/i", {"desc": ["a"]}],
    ["J", "https://h/j", {"desc": "  \n \t "}],                                     # vide apres nettoyage
    ["K", "https://h/k", {"desc": "ok", "poster": "k.png", "link": "https://h/page", "frame": True, "gain": 0.5}],   # avec les autres cles
    ["L", "https://h/l", {"desc": "<b>gras</b> & <i>x</i>"}],                       # texte brut garde tel quel
    ["M", "https://h/m", {}],
]
ATT = [
    ["A", "https://h/a", {"desc": "Jazz\nSwing"}],
    ["B", "https://h/b", {"desc": "un\ndeux\ntrois"}],
    ["C", "https://h/c", {"desc": "abc\x7f"}],
    ["D", "https://h/d", {"desc": "haut et bas"}],
    ["E", "https://h/e", {"desc": "\n".join(f"ligne {i}" for i in range(1, 9))}],
    ["F", "https://h/f", {"desc": "x" * 600}],
    ["G", "https://h/g"], ["H", "https://h/h"], ["I", "https://h/i"], ["J", "https://h/j"],
    ["K", "https://h/k", {"poster": "k.png", "link": "https://h/page", "frame": True, "gain": 0.5, "desc": "ok"}],
    ["L", "https://h/l", {"desc": "<b>gras</b> & <i>x</i>"}],
    ["M", "https://h/m"],
]
nouveau = [{"id": "r1", "x": 1, "y": 2, "z": 3, "radio": CAS}]
o, _m = G["zone_in"](nouveau[0])
pyz = G["clean_zones"]([o], "private")
py = pyz[0]["streams"]
rapport(py == ATT, "desc : garde (\\n compris), \\r\\n converti, controles retires, 8 lignes, 600 caracteres, bords nettoyes, ecarte si pas du texte ou vide ; garde avec poster, link, frame et gain",
        [(a, b) for a, b in zip(py, ATT) if a != b])
rapport(G["clean_zones"](pyz, "private") == pyz, "clean_zones idempotent")
sortie = [G["zone_out"](z) for z in pyz]
rapport(sortie[0]["radio"] == ATT, "zone_out : le 3e element, desc compris, est ecrit tel quel", sortie[0]["radio"])
rep = [G["zone_in"](z)[0] for z in sortie]
rapport(G["clean_zones"]([z for z in rep if z], "private") == pyz, "aller-retour zone_out puis zone_in : memes zones")


def page(port):
    u = lambda n: f"http://127.0.0.1:{port}/{n}"
    zones = [{"id": "radio", "label": "Zone radio", "x": 0, "y": 15, "z": 0, "radius": 30,
              "radio": [["Jazz", u("flux.wav"), {"poster": "jazz.png", "desc": "Jazz 24h/24.\nAnime par la maison.\nNouveautes le lundi."}],
                        ["Rock", u("flux.wav"), {"poster": "rock.png"}],
                        ["Texte", u("flux.wav"), {"desc": "Pas de pochette ici.\n<b>pas de balise</b>"}],
                        ["Nu", u("flux.wav")]]}]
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
    png(tmp / "jazz.png", 90, 60); png(tmp / "rock.png", 100, 60)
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

        print("--- 2. JavaScript = Python")
        js = await pg.evaluate("""(cas) => { const v = window.__v; const z = v.setZones(cas, { editor: false }); return { z, out: z.map(v.zoneOut) }; }""", nouveau)
        rapport(norm(js["z"][0]["streams"]) == norm(ATT), "setZones (JavaScript) : memes flux que clean_zones", [(a, b) for a, b in zip(norm(js["z"][0]["streams"]), norm(ATT)) if a != b])
        rapport(norm(js["out"][0]["radio"]) == norm(sortie[0]["radio"]), "zoneOut (JavaScript) ecrit la meme chose que zone_out")
        await ev("window.__v.setZones(" + json.dumps(json.loads((tmp / "z.json").read_text(encoding="utf-8"))) + ", { editor: false })")

        print("--- 3. dans Chromium : la description suit le flux ecoute")
        etat = lambda: ev("(() => { const d = document.getElementById('soundPosterDesc'), b = document.getElementById('soundPoster'), r = document.getElementById('soundPosterRow'), f = document.getElementById('soundPosterFold'), q = e => { const x = e.getBoundingClientRect(); return [x.left, x.top, x.right, x.bottom]; }; return { existe: !!d, hidden: d ? d.hidden : null, txt: d ? d.textContent : null, kids: d ? d.children.length : -1, ws: d ? getComputedStyle(d).whiteSpace : '', fs: d ? parseFloat(getComputedStyle(d).fontSize) : 0, d: d ? q(d) : null, b: q(b), pstHidden: b.hidden, rowHidden: r.hidden, foldHidden: f.hidden, h: d ? d.getBoundingClientRect().height : 0 }; })()")

        async def attendre_image(n):
            try:
                await pg.wait_for_function(f"document.getElementById('soundPoster').querySelector('img').naturalWidth === {n}", timeout=8000)
            except Exception:
                pass

        await ev("window.__v.walkStart({ pos: [0, 15, 250], yaw: 0 })"); await pg.wait_for_timeout(400)
        await ev("window.__v.teleportTo([0, 15, 10], 0)"); await pg.wait_for_timeout(700)
        await attendre_image(90); await pg.wait_for_timeout(300)
        await ev("document.getElementById('soundUpRadio').click()"); await pg.wait_for_timeout(500)   # ouvre la fenetre Son (sinon aucune geometrie : tout est a 0)
        e = await etat()
        rapport(e["b"][2] - e["b"][0] > 50 and e["b"][3] - e["b"][1] > 20, "la fenetre Son est ouverte et la pochette a une taille (les mesures de position ont un sens)", e["b"])
        rapport(e["existe"] and not e["hidden"] and e["txt"] == "Jazz 24h/24.\nAnime par la maison.\nNouveautes le lundi.", "flux 1 (Jazz) : sa description est montree, retours a la ligne gardes", e)
        rapport(e["ws"] == "pre-line" and e["h"] >= 2.5 * e["fs"], "flux 1 : le texte passe sur plusieurs lignes (pre-line, hauteur de trois lignes)", e)
        rapport(not e["pstHidden"] and e["d"][2] - e["d"][0] > 40 and e["d"][0] >= e["b"][2] - 1 and abs(e["d"][1] - e["b"][1]) <= 6, "flux 1 : la description est a droite de la pochette, en haut", e)

        await ev("window.__r.setIdx(1)"); await attendre_image(100); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["hidden"] and not e["pstHidden"], "flux 2 (Rock, pochette sans description) : pas de description, la pochette reste", e)

        await ev("window.__r.setIdx(2)"); await pg.wait_for_timeout(500)
        e = await etat()
        rapport(not e["hidden"] and e["txt"] == "Pas de pochette ici.\n<b>pas de balise</b>" and e["kids"] == 0, "flux 3 : texte brut (la balise <b> n'est pas interpretee)", e)
        rapport(e["pstHidden"] and not e["rowHidden"] and e["foldHidden"], "flux 3 sans pochette : la description est montree seule (ligne visible, pas de bouton de repli)", e)

        await ev("window.__r.setIdx(3)"); await pg.wait_for_timeout(500)
        e = await etat()
        rapport(e["hidden"] and e["rowHidden"], "flux 4 sans pochette ni description : rien", e)

        print("--- 4. le bouton de repli de la pochette replie aussi la description")
        await ev("window.__r.setIdx(0)"); await attendre_image(90); await pg.wait_for_timeout(300)
        await ev("document.getElementById('soundPosterFold').click()"); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["hidden"] and e["pstHidden"] and not e["foldHidden"], "replie : pochette et description cachees, le bouton reste", e)
        await ev("window.__r.setIdx(2)"); await pg.wait_for_timeout(500)
        e = await etat()
        rapport(not e["hidden"] and e["txt"].startswith("Pas de pochette ici."), "replie, flux sans pochette : sa description reste montree (rien a replier)", e)
        await ev("window.__r.setIdx(0)"); await attendre_image(90); await pg.wait_for_timeout(300)
        await ev("document.getElementById('soundPosterFold').click()"); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(not e["hidden"] and not e["pstHidden"] and e["txt"].startswith("Jazz 24h/24."), "deplie : la pochette et la description du flux ecoute reviennent", e)
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()
    srv.shutdown()
    print("ECHECS : %d" % echecs if echecs else "TOUT PASSE")
    return echecs

if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
