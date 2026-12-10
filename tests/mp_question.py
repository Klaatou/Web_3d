#!/usr/bin/env python3
"""Test 1.13.58 : la question « Ecrire un message prive a X ? » garde ses deux boutons sur la meme ligne.
Avant : #mpAsk partageait la largeur maximale de 340 px de #lightAsk et #metalAsk ; la phrase (avec le pseudo) et les deux boutons depassaient la place disponible et « Non » passait sous « Oui »
(ou sous la phrase). Maintenant : largeur maximale de 520 px (90 % de la fenetre au plus) et les deux boutons forment un groupe insecable. Mesure dans Chromium, avec la vraie page : pseudo court,
pseudo de 20 caracteres, fenetre etroite de telephone ; Oui et Non a la meme hauteur, cote a cote, dans la boite ; la boite ne depasse pas la fenetre ; Oui et Non marchent toujours.
Prerequis : pip install playwright websockets && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, os, pathlib, struct, subprocess, sys, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_mp_question_"))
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


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class Serveur(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            super().handle_error(request, client_address)


def page():
    out = tmp / "p.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--no-sea", "--presence-url", "ws://127.0.0.1:9", "--room", "mpq", "--chat", *vend], capture_output=True, text=True)   # une adresse de presence (rien n'ecoute) : sans elle, le code des messages prives n'est pas dans la page
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    t = out.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("viewer.onPeerClick = p => {", "viewer.onPeerClick = window.__pc = p => {")):   # __pc : le rappel du clic sur un visiteur (le viewer n'a pas de lecteur pour onPeerClick)
        if a not in t:
            sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
        t = t.replace(a, b, 1)
    out.write_text(t, encoding="utf-8")


MESURE = """() => { const b = document.getElementById('mpAsk'); if (!b) return null; const q = e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; };
  const bt = b.querySelectorAll('button'); return { box: q(b), oui: q(bt[0]), non: q(bt[1]), n: bt.length, vw: innerWidth, txt: b.textContent }; }"""


async def main():
    from playwright.async_api import async_playwright
    sol_glb(tmp / "sol.glb"); page()
    srv = Serveur(("127.0.0.1", 0), functools.partial(Handler, directory=str(tmp)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        for titre, largeur, nom, une_ligne in (("fenetre de bureau, pseudo court", 1000, "Klaatou", True), ("fenetre de bureau, pseudo de 20 caracteres", 1000, "Abcdefghij Klmnopqrs", False), ("fenetre etroite de telephone, pseudo court", 360, "Klaatou", False)):
            print("--- " + titre)
            pg = await (await br.new_context(locale="fr-FR", viewport={"width": largeur, "height": 700})).new_page(); errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://127.0.0.1:{port}/p.html")
            await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
            ev = pg.evaluate
            await ev("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
            await ev("Object.defineProperty(window.__v, 'dmOK', { get: () => true }); 0")   # les MP ne sont « disponibles » qu'avec un serveur de presence : on simule
            await ev(f"window.__pc({{ name: {json.dumps(nom)}, k: '', id: 7 }})"); await pg.wait_for_timeout(300)
            m = await pg.evaluate(MESURE)
            rapport(m is not None and m["n"] == 2 and nom in m["txt"], "la question est la avec le pseudo et ses deux boutons", m)
            if m:
                b, o, n = m["box"], m["oui"], m["non"]
                rapport(abs(o[1] - n[1]) <= 2 and n[0] >= o[2], "Oui et Non sont cote a cote, a la meme hauteur", (o, n))
                if une_ligne:   # la phrase et les deux boutons sur UNE ligne (une ligne de la boite fait environ 44 px, deux lignes environ 62 px) : independant de la police
                    rapport(b[3] - b[1] <= 54, "pseudo court, fenetre de bureau : toute la question tient sur une seule ligne", b)
                rapport(o[0] >= b[0] and n[2] <= b[2] and o[1] >= b[1] and n[3] <= b[3], "les deux boutons sont dans la boite", (b, o, n))
                rapport(b[0] >= 0 and b[2] <= m["vw"] and b[2] - b[0] <= min(520, 0.9 * m["vw"]) + 1, "la boite ne depasse ni la fenetre ni 520 px", (b, m["vw"]))
            await ev("document.querySelectorAll('#mpAsk button')[1].click()")
            rapport(await ev("!document.getElementById('mpAsk')"), "Non : la question disparait")
            await ev(f"window.__pc({{ name: {json.dumps(nom)}, k: '', id: 7 }})"); await pg.wait_for_timeout(200)
            await ev("document.querySelectorAll('#mpAsk button')[0].click()"); await pg.wait_for_timeout(300)
            rapport(await ev("!document.getElementById('mpAsk')"), "Oui : la question disparait")
            rapport(not errs, "aucune erreur JavaScript", errs)
            await pg.context.close()
        await br.close()
    srv.shutdown()
    print("ECHECS : %d" % echecs if echecs else "TOUT PASSE")
    return echecs

if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
