#!/usr/bin/env python3
"""Test 1.13.59 : bulle sur les listes de flux, adresse du flux dans la fenetre Son, fenetre flottante qui joue le flux.
1. La bulle de la ligne « Radio » (flux, titre, distance, commandes) est aussi posee sur les listes de choix du flux des fenetres Etat et Son, et suit le flux choisi.
2. Fenetre Son : derniere ligne a droite de la pochette = adresse du flux ecoute (lien souligne, tronque, adresse complete en infobulle) ; elle suit le flux, accompagne la pochette ou la
   description (jamais seule), se replie avec elles ; la pochette garde son comportement (son lien est celui du 3e element, jamais l'adresse du flux).
3. Un clic sur l'adresse ouvre la fenetre flottante sur le flux ; la radio de la page se tait tant qu'elle est ouverte ; fermee, elle reprend ; un geste sur une source (choix d'un flux)
   ferme la fenetre qui joue le flux ; adresse de la meme origine (cadre refuse) : nouvel onglet ; Ctrl + clic : laisse au navigateur.
Prerequis : pip install playwright websockets && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, math, os, pathlib, runpy, struct, subprocess, sys, tempfile, threading, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_radio_flux_lien_"))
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



def page(port, port2):
    u = lambda n: f"http://127.0.0.1:{port}/{n}"            # meme origine que la page : cadre refuse
    x = lambda n: f"http://localhost:{port2}/{n}"           # autre origine : cadre accepte
    zones = [{"id": "radio", "label": "Zone radio", "x": 0, "y": 15, "z": 0, "radius": 30,
              "radio": [["Jazz", x("jazz.wav"), {"poster": "jazz.png", "link": u("lien.html"), "desc": "Jazz 24h/24.\nAnime par la maison."}],
                        ["Rock", x("rock.wav"), {"poster": "rock.png"}],
                        ["Texte", x("texte.wav"), {"desc": "Description seule."}],
                        ["Nu", x("nu.wav")],
                        ["Local", u("local.wav"), {"desc": "Meme origine que la page."}]]}]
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
    sol_glb(tmp / "sol.glb")
    for n in ("jazz", "rock", "texte", "nu", "local"):
        wav(tmp / f"{n}.wav")
    (tmp / "lien.html").write_text("<html><body>lien web</body></html>", encoding="utf-8")
    png(tmp / "jazz.png", 90, 60); png(tmp / "rock.png", 100, 60)
    srv = Serveur(("127.0.0.1", 0), functools.partial(Handler, directory=str(tmp)))
    srv2 = Serveur(("127.0.0.1", 0), functools.partial(Handler, directory=str(tmp)))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); threading.Thread(target=srv2.serve_forever, daemon=True).start()
    port, port2 = srv.server_address[1], srv2.server_address[1]
    page(port, port2)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"], **kw)
        ctx = await br.new_context(locale="fr-FR", viewport={"width": 1100, "height": 760})
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/p.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        ev = pg.evaluate
        await ev("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
        await ev("window.__v.walkStart({ pos: [0, 15, 250], yaw: 0 })"); await pg.wait_for_timeout(400)
        await ev("window.__v.teleportTo([0, 15, 10], 0)"); await pg.wait_for_timeout(900)
        await ev("document.getElementById('soundUpRadio').click()"); await pg.wait_for_timeout(500)
        await ev("(() => { const s = document.getElementById('stateInfo'); if (s && s.hidden) { const h = document.getElementById('stateHead'); h && h.click(); } })()")

        print("--- 1. la bulle de la ligne Radio est aussi sur les listes de flux")
        tips = lambda: ev("({ ligne: document.getElementById('radioInfo').title, son: document.getElementById('soundRadioInfo').title, etat: document.getElementById('radioSel').title, selson: document.getElementById('soundRadioSel').title, hid: [document.getElementById('radioSel').hidden, document.getElementById('soundRadioSel').hidden] })")
        t = await tips()
        rapport(t["ligne"] != "" and "Flux" in t["ligne"], "la ligne Radio a sa bulle (flux, titre, distance, commandes)", t)
        rapport(t["selson"] == t["son"] and t["selson"] != "", "liste de la fenetre Son : la meme bulle que la ligne Radio de la fenetre Son", t)
        rapport(t["etat"] == t["ligne"] and t["etat"] != "", "liste de la fenetre Etat : la meme bulle que la ligne Radio de la fenetre Etat", t)
        await ev("window.__r.setIdx(1)"); await pg.wait_for_timeout(600)
        t2 = await tips()
        rapport("2/5" in t2["selson"] and "Rock" in t2["selson"] and t2["selson"] == t2["son"], "la bulle de la liste suit le flux choisi (Rock, 2/5)", t2)
        await ev("window.__r.setIdx(0)"); await pg.wait_for_timeout(600)

        print("--- 2. adresse du flux ecoute : derniere ligne a droite de la pochette")
        etat = lambda: ev("(() => { const l = document.getElementById('soundPosterLink'), d = document.getElementById('soundPosterDesc'), b = document.getElementById('soundPoster'), r = document.getElementById('soundPosterRow'), q = e => { const x = e.getBoundingClientRect(); return [x.left, x.top, x.right, x.bottom]; }; return { lien: !!l, hidden: l ? l.hidden : null, href: l ? l.getAttribute('href') : null, txt: l ? l.textContent : null, title: l ? l.title : null, tag: l ? l.tagName : '', ul: l ? getComputedStyle(l).textDecorationLine : '', ell: l ? getComputedStyle(l).textOverflow : '', l: l ? q(l) : null, d: q(d), b: q(b), descHidden: d.hidden, pstHidden: b.hidden, rowHidden: r.hidden, kids: d.children.length }; })()")
        async def attendre_image(n):
            try:
                await pg.wait_for_function(f"document.getElementById('soundPoster').querySelector('img').naturalWidth === {n}", timeout=8000)
            except Exception:
                pass
        await attendre_image(90); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["lien"] and not e["hidden"] and e["tag"] == "A" and e["href"] == f"http://localhost:{port2}/jazz.wav" and e["txt"] == e["href"], "flux 1 (Jazz) : la ligne montre l'adresse du flux ecoute (lien, pas celle de la pochette)", e)
        rapport("localhost" in e["title"] and e["title"].endswith(e["href"]) and "Jazz" in e["title"], "infobulle : nom du flux et adresse complete", e)
        rapport(e["ul"] == "underline" and e["ell"] == "ellipsis", "souligne (pas de couleur seule) et tronque par « ... »", e)
        rapport(e["l"][1] >= e["d"][3] - 1 and e["l"][0] >= e["b"][2] - 1 and e["kids"] == 0, "derniere ligne : sous la description, a droite de la pochette, la description reste du texte brut", e)
        rapport(e["l"][2] <= e["d"][2] + 1 and e["l"][2] - e["l"][0] > 40, "le lien ne depasse pas la colonne de droite", e)
        await ev("window.__r.setIdx(1)"); await attendre_image(100); await pg.wait_for_timeout(400)
        e = await etat()
        rapport(not e["hidden"] and e["href"].endswith("/rock.wav") and e["descHidden"], "flux 2 (Rock, pochette sans description) : l'adresse du flux accompagne la pochette", e)
        await ev("window.__r.setIdx(2)"); await pg.wait_for_timeout(500)
        e = await etat()
        rapport(not e["hidden"] and e["href"].endswith("/texte.wav") and e["pstHidden"], "flux 3 (description sans pochette) : l'adresse du flux suit la description", e)
        await ev("window.__r.setIdx(3)"); await pg.wait_for_timeout(500)
        e = await etat()
        rapport(e["hidden"] and e["rowHidden"], "flux 4 (ni pochette ni description) : rien, le lien n'est jamais seul", e)
        await ev("window.__r.setIdx(0)"); await attendre_image(90); await pg.wait_for_timeout(300)
        await ev("document.getElementById('soundPosterFold').click()"); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["hidden"] and e["pstHidden"] and e["descHidden"], "replie : l'adresse se replie avec la pochette et la description", e)
        await ev("document.getElementById('soundPosterFold').click()"); await attendre_image(90); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(not e["hidden"], "deplie : l'adresse revient", e)

        print("--- 3. la pochette garde son comportement (lien du 3e element)")
        ti = await ev("document.getElementById('soundPoster').title")
        rapport(f"http://127.0.0.1:{port}/lien.html" in ti and "jazz.wav" not in ti, "l'infobulle de la pochette donne le lien web du 3e element, pas l'adresse du flux", ti)
        await ev("document.getElementById('soundPoster').click()"); await pg.wait_for_timeout(700)
        fr = await ev("(() => { const f = document.querySelector('#frameWin iframe'); return f ? { src: f.src, stream: f.dataset.stream || '' } : null; })()")
        rapport(fr is None or (fr["src"].endswith("/lien.html") and fr["stream"] == ""), "cliquer la pochette n'ouvre jamais le flux : au plus la page du lien, sans marque de flux", fr)
        await ev("(() => { const w = document.getElementById('frameWin'); if (w) w.querySelectorAll('button')[1].click(); })()"); await pg.wait_for_timeout(300)

        print("--- 4. clic sur l'adresse : fenetre flottante, la radio de la page se tait")
        radio = lambda: ev("document.getElementById('soundRadioInfo').textContent")
        avant = await radio()
        rapport("coup" not in avant, "avant : la radio n'est pas coupee", avant)
        await ev("document.getElementById('soundPosterLink').click()"); await pg.wait_for_timeout(900)
        fr = await ev("(() => { const f = document.querySelector('#frameWin iframe'); return f ? { src: f.src, stream: f.dataset.stream || '' } : null; })()")
        rapport(fr is not None and fr["src"] == f"http://localhost:{port2}/jazz.wav" and fr["stream"] == "1", "fenetre flottante ouverte sur l'adresse du flux, marquee", fr)
        t = await radio()
        rapport("coup" in t and "flottante" in t, "la ligne Radio dit « son coupe : ... fenetre flottante » (la fenetre joue le flux)", t)
        a = await ev("(() => { const l = document.getElementById('soundPosterLink'); return l ? l.hidden : null; })()")
        rapport(a is False, "l'adresse reste affichee pendant que la fenetre est ouverte", a)
        await ev("document.querySelectorAll('#frameWin button')[1].click()"); await pg.wait_for_timeout(500)
        t = await radio()
        rapport(await ev("!document.getElementById('frameWin')") and "coup" not in t, "fermee : la fenetre disparait et la radio de la page reprend", t)

        print("--- 5. un geste sur une source ferme la fenetre qui joue le flux")
        await ev("document.getElementById('soundPosterLink').click()"); await pg.wait_for_timeout(700)
        rapport(await ev("!!document.getElementById('frameWin')"), "fenetre rouverte")
        await pg.select_option("#soundRadioSel", "1"); await pg.wait_for_timeout(700)
        t = await radio()
        rapport(await ev("!document.getElementById('frameWin')") and "coup" not in t, "choisir un autre flux ferme la fenetre (sinon le flux jouerait deux fois) ; la radio de la page joue le nouveau flux", t)
        await pg.select_option("#soundRadioSel", "0"); await attendre_image(90); await pg.wait_for_timeout(500)

        print("--- 6. adresse de la meme origine : cadre refuse, nouvel onglet ; Ctrl + clic laisse au navigateur")
        await pg.select_option("#soundRadioSel", "4"); await pg.wait_for_timeout(600)
        e = await etat()
        rapport(e["href"].startswith(f"http://127.0.0.1:{port}/") and not e["hidden"], "flux 5 (Local) : l'adresse est montree", e)
        async with ctx.expect_page(timeout=8000) as pop:
            await ev("document.getElementById('soundPosterLink').click()")
        nouveau = await pop.value
        rapport(nouveau.url.endswith("/local.wav") or "local.wav" in nouveau.url, "ouvert dans un nouvel onglet", nouveau.url)
        rapport(await ev("!document.getElementById('frameWin')"), "aucune fenetre flottante pour une adresse de la meme origine")
        await nouveau.close()
        dp = await ev("(() => { const l = document.getElementById('soundPosterLink'); const e = new MouseEvent('click', { bubbles: true, cancelable: true, ctrlKey: true }); l.dispatchEvent(e); return e.defaultPrevented; })()")
        rapport(dp is False, "Ctrl + clic : la page n'intercepte pas (le navigateur ouvre l'onglet)", dp)
        for pp in ctx.pages[1:]:
            await pp.close()
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()
    srv.shutdown(); srv2.shutdown()
    print("ECHECS : %d" % echecs if echecs else "TOUT PASSE")
    return echecs

if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
