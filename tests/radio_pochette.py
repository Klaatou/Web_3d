#!/usr/bin/env python3
"""Test 1.13.46 : pochette, lien et fenetre flottante propres a chaque flux d'une radio.
Un flux peut avoir un 3e element { poster, link, frame } : [nom, adresse, { "poster": "x.png", "link": "https://...", "frame": true }] ; la zone garde poster, posterLink
et posterFrame (cle interne pframe) comme valeurs par defaut. Hors navigateur : zone_in / zone_out / clean_zones (Python) gardent et nettoient le 3e element (caracteres de controle,
600 caracteres, frame seulement avec un lien, cles absentes si vides) et posterFrame ; JavaScript (zoneIn, zoneOut, setZones) fait pareil. Dans Chromium : la pochette montree
suit le flux ecoute (changer de flux la change), un flux sans pochette garde celle de la zone, un clic ouvre le lien du flux dans la fenetre flottante (frame) ou dans un nouvel
onglet, deux flux ont chacun leur fenetre, le lien du premier flux n'est pas perdu quand l'editeur change son adresse.
Prerequis : pip install playwright websockets && playwright install chromium ; python build.py avant. Variables : THREE_DIR, CHROMIUM.
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, json, math, os, pathlib, runpy, struct, subprocess, sys, tempfile, threading, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_radio_pochette_"))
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

print("--- 1. Python : zone_in / zone_out / clean_zones")
L1, L2 = "https://h/un", "https://h/deux"
nouveau = [
    {"id": "r1", "x": 1, "y": 2, "z": 3, "radio": [["A", "https://h/a", {"poster": "  a.png ", "link": L1, "frame": True}], ["B", "https://h/b", {"poster": "b\x01.png"}], ["C", "https://h/c"], ["D", "https://h/d", {"link": L2, "frame": False}]],
     "poster": "zone.png", "posterLink": "https://h/zone", "posterFrame": True},
    {"id": "r2", "x": 1, "y": 2, "z": 3, "radio": [["A", "https://h/a", {"frame": True}], ["B", "https://h/b", {}], ["C", "https://h/c", "texte"], ["", "", {"poster": "x.png"}]],
     "poster": "z.png", "posterFrame": True},
    {"id": "m1", "x": 1, "y": 2, "z": 3, "music": "audio", "poster": "m.png", "posterLink": "hop://h/r/1/2/3", "posterFrame": True},
    {"id": "u1", "x": 1, "y": 2, "z": 3, "link": "https://h/", "posterFrame": True},
    {"id": "long", "x": 1, "y": 2, "z": 3, "radio": [["A", "https://h/a", {"poster": "p" * 700, "link": "l" * 700, "frame": True}]]},
]
pyz, pymsgs = [], []
for z in nouveau:
    o, m = G["zone_in"](z)
    pyz.append(o); pymsgs.append(m)
pyz = G["clean_zones"]([z for z in pyz if z], "private")
PZ = {z["id"]: z for z in pyz}
rapport(PZ["r1"]["streams"][0] == ["A", "https://h/a", {"poster": "a.png", "link": L1, "frame": True}], "flux 1 : poster nettoye, link et frame gardes", PZ["r1"]["streams"][0])
rapport(PZ["r1"]["streams"][1] == ["B", "https://h/b", {"poster": "b.png"}], "flux 2 : caractere de controle retire, ni link ni frame", PZ["r1"]["streams"][1])
rapport(PZ["r1"]["streams"][2] == ["C", "https://h/c"], "flux 3 sans 3e element : inchange", PZ["r1"]["streams"][2])
rapport(PZ["r1"]["streams"][3] == ["D", "https://h/d", {"link": L2}], "flux 4 : frame false n'est pas ecrit", PZ["r1"]["streams"][3])
rapport(PZ["r1"].get("poster") == "zone.png" and PZ["r1"].get("link") == "https://h/zone" and PZ["r1"].get("pframe") is True, "zone : poster, posterLink et posterFrame (pframe) gardes", PZ["r1"])
rapport(PZ["r2"]["streams"] == [["A", "https://h/a"], ["B", "https://h/b"], ["C", "https://h/c"]] and "pframe" not in PZ["r2"], "frame sans lien : ecarte (flux et zone) ; flux sans adresse retire avec son 3e element", PZ["r2"])
rapport(PZ["m1"].get("pframe") is True and PZ["m1"].get("link") == "hop://h/r/1/2/3", "musique : posterFrame gardé aussi", PZ["m1"])
rapport("pframe" not in PZ["u1"] and any(x[0] == "ignored" and x[2] == "posterFrame" for x in pymsgs[3]), "zone lien : posterFrame ignore, avec un message", pymsgs[3])
lg = PZ["long"]["streams"][0][2]
rapport(len(lg["poster"]) == 600 and len(lg["link"]) == 600 and lg["frame"] is True, "600 caracteres au plus")
sortie = [G["zone_out"](z) for z in pyz]
so = {z["id"]: z for z in sortie}
rapport(so["r1"]["radio"] == PZ["r1"]["streams"] and so["r1"].get("posterFrame") is True and so["r1"].get("posterLink") == "https://h/zone", "zone_out : radio avec 3e element, posterLink, posterFrame", so["r1"])
rapport(G["clean_zones"](pyz, "private") == pyz, "clean_zones idempotent")
rep = [G["zone_in"](z)[0] for z in sortie]
rapport(G["clean_zones"]([z for z in rep if z], "private") == pyz, "aller-retour zone_out puis zone_in : memes zones")


def page(port):
    u = lambda n: f"http://127.0.0.1:{port}/{n}"
    w = lambda n: f"http://localhost:{port}/{n}"   # une autre origine que la page : sur la meme origine, la page ne cree pas de cadre
    zones = [{"id": "radio", "label": "Zone radio", "x": 0, "y": 15, "z": 0, "radius": 30,
              "radio": [["Jazz", u("flux.wav"), {"poster": "jazz.png", "link": w("page1.html"), "frame": True}],
                        ["Rock", u("flux.wav"), {"poster": "rock.png", "link": w("page2.html")}],
                        ["Pop", u("flux.wav"), {"poster": "pop.png", "link": w("page3.html"), "frame": True}],
                        ["Nu", u("flux.wav")]],
              "poster": "zone.png", "posterLink": w("zone.html")},
             {"id": "radio2", "label": "Zone fenetre", "x": 100, "y": 15, "z": 0, "radius": 30, "radio": [["Un", u("flux.wav")], ["Deux", u("flux.wav")]],
              "poster": "zone.png", "posterLink": w("zone.html"), "posterFrame": True}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = tmp / "p.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--zones", str(tmp / "z.json"), "--no-sea", *vend], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    t = out.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const SRC = {", "const SRC = window.__s = {"), ("const RADIO = (() => {", "const RADIO = window.__r = (() => {")):
        if a not in t:
            sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
        t = t.replace(a, b, 1)
    out.write_text(t, encoding="utf-8")
    return out


async def main():
    from playwright.async_api import async_playwright
    sol_glb(tmp / "sol.glb"); wav(tmp / "flux.wav")
    for n, w in (("jazz", 90), ("rock", 100), ("pop", 110), ("zone", 120)):
        png(tmp / (n + ".png"), w, 60)
    for n in ("page1", "page2", "page3", "zone"):
        (tmp / (n + ".html")).write_text(f"<!doctype html><title>{n}</title><p>{n}", encoding="utf-8")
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
        await ev("window.__o = []; window.open = (...a) => { window.__o.push(a); return null; }; 0")
        etat = lambda: ev("(() => { const b = document.getElementById('soundPoster'), i = b.querySelector('img'), f = document.querySelector('#frameWin iframe'); return { hidden: b.hidden, src: i.getAttribute('src') || '', w: i.naturalWidth, role: b.getAttribute('role'), alt: i.alt, title: b.title, frame: f ? f.getAttribute('src') : null, ftitle: (document.querySelector('#frameWin .fwTitle') || {}).textContent || null }; })()")

        async def attendre_image(n):
            try:
                await pg.wait_for_function(f"document.getElementById('soundPoster').querySelector('img').naturalWidth === {n}", timeout=8000)
            except Exception:
                pass

        async def clic():
            await ev("document.getElementById('soundPoster').click()"); await pg.wait_for_timeout(300)

        await ev("window.__v.walkStart({ pos: [0, 15, 250], yaw: 0 })"); await pg.wait_for_timeout(400)
        await ev("window.__v.teleportTo([0, 15, 10], 0)"); await pg.wait_for_timeout(700)
        print("--- 2. dans Chromium : la pochette suit le flux ecoute")
        await attendre_image(90)
        e = await etat()
        rapport(await ev("window.__s.win") == "radio" and e["src"].endswith("/jazz.png") and e["w"] == 90, "flux 1 (Jazz) : sa pochette", e)
        await clic()
        e = await etat()
        rapport(e["frame"] == f"http://localhost:{port}/page1.html" and e["ftitle"] == "Jazz" and await ev("window.__o") == [], "flux 1 : son lien s'ouvre dans la fenetre flottante (titre = nom du flux), pas d'onglet", (e, await ev("window.__o")))

        await ev("window.__r.setIdx(1)"); await attendre_image(100); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["src"].endswith("/rock.png") and e["w"] == 100, "flux 2 (Rock) : la pochette change avec le flux", e)
        await clic()
        o = await ev("window.__o")
        rapport(len(o) == 1 and o[0][0] == f"http://localhost:{port}/page2.html" and o[0][1] == "_blank", "flux 2 : sans frame, son lien s'ouvre dans un nouvel onglet", o)
        ttl = await ev("document.getElementById('soundPoster').title")
        rapport(ttl.endswith(f"\nhttp://localhost:{port}/page2.html"), "flux 2 : l'infobulle de la pochette donne l'adresse reellement ouverte", ttl)

        await ev("window.__r.setIdx(2)"); await attendre_image(110); await pg.wait_for_timeout(300)
        await clic()
        e = await etat()
        rapport(e["frame"] == f"http://localhost:{port}/page3.html" and e["ftitle"] == "Pop", "flux 3 : sa propre fenetre (remplace celle du flux 1, pas une fenetre restee sur la page 1)", e)
        n = await ev("document.querySelectorAll('#frameWin').length")
        rapport(n == 1, "une seule fenetre flottante a la fois", n)

        await ev("window.__r.setIdx(3)"); await attendre_image(120); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["src"].endswith("/zone.png") and e["w"] == 120, "flux 4 sans pochette : celle de la zone", e)
        n0 = len(await ev("window.__o"))
        await clic()
        o = await ev("window.__o")
        rapport(len(o) == n0 + 1 and o[-1][0] == f"http://localhost:{port}/zone.html", "flux 4 : le lien de la zone, nouvel onglet (la zone n'a pas posterFrame)", o)

        await ev("window.__r.setIdx(0)"); await attendre_image(90); await pg.wait_for_timeout(300)
        e = await etat()
        rapport(e["src"].endswith("/jazz.png"), "retour au flux 1 : sa pochette", e)

        print("--- 2 bis. 1.13.50 : replier la pochette (la fenetre Son garde le nom du flux)")
        rp = lambda: ev("(() => { const b = document.getElementById('soundPoster'), f = document.getElementById('soundPosterFold'), l = document.getElementById('soundRadioInfo'); return { pst: !b.hidden, bouton: !f.hidden, txt: f.textContent, etendu: f.getAttribute('aria-expanded'), ligne: !l.hidden && l.textContent.length > 0, stock: JSON.parse(localStorage.getItem('glb2html_visitor') || '{}').posterFold === true }; })()")
        r0 = await rp()
        rapport(r0["pst"] and r0["bouton"] and r0["etendu"] == "true" and not r0["stock"], "pochette montree : bouton de repli present, deplie, rien de retenu", r0)
        geo = lambda: ev("(() => { const q = id => document.getElementById(id).getBoundingClientRect(), f = q('soundPosterFold'), b = q('soundPoster'), s = q('soundRadioSel'), fb = document.getElementById('soundPosterFold'); return { parent: fb.parentElement.id, f: [f.left, f.top, f.right, f.bottom], b: [b.left, b.top, b.right, b.bottom], dy: Math.abs((f.top + f.bottom) / 2 - (s.top + s.bottom) / 2), gauche: f.right <= s.left + 1, suivant: fb.nextElementSibling && fb.nextElementSibling.id, fh: f.height, rowH: document.getElementById('soundPosterRow').hidden }; })()")
        g0 = await geo()
        rapport(g0["parent"] == "soundPosterRow" and g0["f"][0] >= g0["b"][2] - 1 and abs(g0["f"][1] - g0["b"][1]) <= 4, "deplie : le bouton est a droite de la pochette, en haut", g0)
        await ev("document.getElementById('soundPosterFold').click()"); await pg.wait_for_timeout(200)
        g1 = await geo()
        rapport(g1["suivant"] == "soundRadioSel" and g1["gauche"] and g1["dy"] <= 6 and g1["rowH"], "replie : le bouton est tout a gauche du choix du flux, au meme niveau, sans ligne vide au-dessus", g1)
        r1 = await rp()
        rapport(not r1["pst"] and r1["bouton"] and r1["etendu"] == "false" and r1["ligne"] and r1["stock"], "replie : pochette cachee, bouton garde, ligne du flux gardee, choix retenu", r1)
        await ev("window.__r.setIdx(1)"); await pg.wait_for_timeout(500)
        r2 = await rp()
        rapport(not r2["pst"] and r2["bouton"], "autre flux pendant que c'est replie : reste replie", r2)
        await ev("document.getElementById('soundPosterFold').click()"); await attendre_image(100)
        r3 = await rp()
        rapport(r3["pst"] and r3["etendu"] == "true" and not r3["stock"], "deplie : la pochette du flux ecoute revient", r3)
        await ev("window.__r.setIdx(0)"); await attendre_image(90); await pg.wait_for_timeout(200)
        await ev("document.getElementById('diagBtn').click()"); await pg.wait_for_timeout(800)
        dg = await ev("[...document.querySelectorAll('textarea')].map(t => t.value).join('\\n')")
        rapport(("Niveau de la radio" in dg and "curseur Son 50 %" in dg) or ("Radio level" in dg and "Sound slider 50 %" in dg), "1.13.51 : le diagnostic donne le niveau de la radio et ses facteurs", dg[-400:])
        await ev("document.getElementById('diagBtn').click()"); await pg.wait_for_timeout(200)

        print("--- 3. posterFrame de la zone (flux sans lien propre)")
        await ev("window.__v.teleportTo([100, 15, 10], 0)"); await pg.wait_for_timeout(700)
        await attendre_image(120)
        e = await etat()
        rapport(e["src"].endswith("/zone.png") and e["w"] == 120, "zone 2 : pochette de la zone", e)
        n0 = len(await ev("window.__o"))
        await clic()
        e = await etat()
        rapport(e["frame"] == f"http://localhost:{port}/zone.html" and len(await ev("window.__o")) == n0, "posterFrame : le lien de la zone s'ouvre dans la fenetre flottante", (e, await ev("window.__o")))
        await ev("window.__r.setIdx(1)"); await pg.wait_for_timeout(400)
        e = await etat()
        rapport(e["src"].endswith("/zone.png"), "zone 2, flux 2 : meme pochette de zone", e)

        print("--- 4. JavaScript = Python")
        js = await pg.evaluate("""(cas) => { const v = window.__v; const z = v.setZones(cas, { editor: false }); return { z, m: v.zoneMessages(), out: z.map(v.zoneOut) }; }""", nouveau)
        jz = {z["id"]: z for z in js["z"]}
        cles = lambda z: norm({k: z[k] for k in ("streams", "poster", "link", "pframe") if k in z})
        rapport(all(cles(jz[i]) == cles(PZ[i]) for i in PZ), "setZones (JavaScript) : memes flux, poster, link et pframe que clean_zones", {i: (cles(jz[i]), cles(PZ[i])) for i in PZ if cles(jz[i]) != cles(PZ[i])})
        rapport(norm(js["out"]) == norm(sortie), "zoneOut (JavaScript) ecrit la meme chose que zone_out", [(a, b) for a, b in zip(norm(js["out"]), norm(sortie)) if a != b])
        rapport(any(m[0] == "ignored" and m[1] == "u1" and m[2] == "posterFrame" for m in js["m"]), "zone lien : posterFrame ignore avec un message (JavaScript)", js["m"])
        # editeur du viewer : changer la premiere adresse garde le 3e element du premier flux (meme forme de correctif que viewer_tpl.html)
        ed = lambda expr: pg.evaluate("(() => { const l = window.__v.getZones(); const z = l.find(x => x.id === 'r1'); const v = 'http://nouveau.invalid/x'; Object.assign(z, { streams: [" + expr + ", ...(z.streams || []).slice(1)] }); const o = window.__v.setZones(l, { editor: true }).find(x => x.id === 'r1'); return o.streams[0]; })()")
        nv = "[z.streams && z.streams[0] ? z.streams[0][0] : '', v, ...(z.streams && z.streams[0] ? z.streams[0].slice(2) : [])]"
        r = await ed(nv)
        rapport(r == ["A", "http://nouveau.invalid/x", {"poster": "a.png", "link": L1, "frame": True}] and nv in (DIST / "glb-viewer.html").read_text(encoding="utf-8"), "editeur : modifier la premiere adresse garde le nom et le 3e element du premier flux ; le viewer contient ce correctif", r)
        r = await ed("[z.streams && z.streams[0] ? z.streams[0][0] : '', v]")
        rapport(r == ["A", "http://nouveau.invalid/x"], "(controle) l'ancienne ecriture perdait le 3e element", r)
        rapport(not errs, "aucune erreur JavaScript", errs)
        await br.close()
    srv.shutdown()
    print("ECHECS : %d" % echecs if echecs else "TOUT PASSE")
    return echecs

if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
