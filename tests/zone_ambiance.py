#!/usr/bin/env python3
"""Sons d'ambiance (1.15.234) : cle ambient d'une zone music.

Hors navigateur : ambient lu, nettoye (vrai seulement), ecrit ; ignore (et signale) hors d'une musique. JavaScript : memes zones, memes messages.
Dans Chromium : quatre zones d'ambiance et une zone musique au meme endroit ; les 3 plus proches jouent ensemble (la 4e non), la musique joue aussi (rien n'est coupe) ;
volume = gain de distance x volume d'ambiance ; ligne « Ambiance » du bloc d'etat ; une zone avec silence l'affiche ; case « Sons d'ambiance » : tout se tait ;
la case est retenue par region, le volume pour tout le site ; viewer : case « Son d'ambiance » dans la fiche d'une musique.
Pistes : WAV servis en local. Prerequis : pip install playwright ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/zone_ambiance.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, importlib.util, json, math, os, pathlib, struct, subprocess, sys, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_amb_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"), flush=True)
    echecs += not ok


def sol_glb(path):
    pos = struct.pack("<12f", -60, 0, -60, 60, 0, -60, 60, 0, 60, -60, 0, 60)
    blob = pos + struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-60, 0, -60], "max": [60, 0, 60]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def wav(path, secondes, hz):
    n = int(8000 * secondes)
    data = bytes(int(128 + 100 * math.sin(2 * math.pi * hz * i / 8000)) for i in range(n))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle(self):
        try:
            super().handle()
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            pass


def norm(v):
    if isinstance(v, float) and v == int(v):
        return int(v)
    if isinstance(v, list):
        return [norm(x) for x in v]
    if isinstance(v, dict):
        return {k: norm(x) for k, x in sorted(v.items()) if x is not None}
    return v


P = dict(x=1, y=2, z=3)
CAS = [dict(id="a", music="m", ambient=True, **P), dict(id="b", music="m", ambient="oui", **P), dict(id="r", radio=["https://exemple.invalid/r"], ambient=True, **P)]


async def main():
    from playwright.async_api import async_playwright
    spec = importlib.util.spec_from_file_location("g2h", DIST / "glb2html.py"); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    msgs = []
    pyz = g.clean_zones(CAS, "private", msgs)
    t = {z["id"]: z for z in pyz}
    rapport(t["a"].get("ambient") is True and "ambient" not in t["b"] and "ambient" not in t["r"] and g.zone_out(t["a"]).get("ambient") is True and "ambient" not in g.zone_out(t["b"]),
            "Python : ambient lu (vrai seulement), ecrit ; absent d'une radio", t)
    rapport(("ignored", "r", "ambient") in [tuple(m[:3]) for m in msgs], "Python : ambient signale comme ignore sur une radio", msgs)

    sol_glb(tmp / "sol.glb")
    for k in range(4):
        wav(tmp / f"amb{k}" / "s.wav", 3.0, 300 + 100 * k)
        (tmp / f"amb{k}" / "playlist.json").write_text(json.dumps({"tracks": ["s.wav"]}), encoding="utf-8")
    wav(tmp / "gap" / "g.wav", 0.4, 900); (tmp / "gap" / "playlist.json").write_text(json.dumps({"tracks": ["g.wav"]}), encoding="utf-8")
    wav(tmp / "mus" / "m.wav", 3.0, 1200); (tmp / "mus" / "playlist.json").write_text(json.dumps({"tracks": ["m.wav"]}), encoding="utf-8")
    zones = [dict(id=f"amb{k}", label=f"Ambiance {k}", music=f"amb{k}", ambient=True, radius=20, x=2 + 3 * k, y=15, z=0) for k in range(4)]
    zones += [dict(id="mus", label="Musique", music="mus", radius=20, x=0, y=15, z=0),
              dict(id="gap", label="Silences", music="gap", ambient=True, gap=3, radius=10, x=40, y=15, z=40)]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    for nom, room in (("p.html", "p"), ("q.html", "q")):
        r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(tmp / nom), "--zones", str(tmp / "z.json"), "--no-sea", "--room", room, *vend],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
        h = (tmp / nom).read_text(encoding="utf-8")
        for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const AMB = (() => {", "const AMB = window.__amb = (() => {"), ("const MUSIC = (() => {", "const MUSIC = window.__m = (() => {")):
            if a not in h:
                sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
            h = h.replace(a, b, 1)
        (tmp / nom).write_text(h, encoding="utf-8")
    v = (DIST / "glb-viewer.html").read_text(encoding="utf-8")
    rapport("viewer.zf.audio.ambient" in v, "viewer : case « Son d'ambiance » dans la fiche d'une musique")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(tmp)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--autoplay-policy=no-user-gesture-required"], **kw)
        pg = await br.new_page(locale="fr-FR"); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/p.html")
        await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        await pg.evaluate("document.getElementById('lightAskNo') && document.getElementById('lightAskNo').click()")
        js = await pg.evaluate("(cas) => { const v = window.__v; const zz = v.getZones(); const z = v.setZones(cas, { editor: false }); const r = { z, m: v.zoneMessages() }; v.setZones(zz, { editor: false }); return r; }", CAS)
        rapport(norm(js["z"]) == norm(pyz) and sorted(map(tuple, js["m"])) == sorted(map(tuple, msgs)), "JavaScript : memes zones et memes messages que Python", (js["z"], pyz, js["m"], msgs))
        await pg.evaluate("window.__v.walkStart({ pos: [0, 15, 0], yaw: 0 })"); await pg.wait_for_timeout(800)
        await pg.keyboard.press("ControlLeft")
        etat = lambda: pg.evaluate("window.__amb.state()")
        try:
            await pg.wait_for_function("window.__amb.state().filter(c => c.on).length === 3 && window.__m.playing()", timeout=15000)
        except Exception:
            pass
        s = await etat()
        rapport(sorted(c["id"] for c in s if c["on"]) == ["amb0", "amb1", "amb2"] and await pg.evaluate("window.__m.playing() && window.__m.track() === 'm.wav'"),
                "3 sons d'ambiance ensemble (les plus proches, pas le 4e) et la musique joue aussi", (s, await pg.evaluate("window.__m.playing()")))
        a0 = [c for c in s if c["id"] == "amb0"]
        rapport(a0 and abs(a0[0]["vol"] - (1 - 2 / 20) * 0.5) < 0.03, "volume = gain de distance x volume d'ambiance (50 %)", a0)
        ligne = await pg.evaluate("(() => { const e = document.getElementById('ambInfo'); return e && !e.hidden ? e.textContent : ''; })()")
        rapport("Ambiance 0" in ligne and "Ambiance 2" in ligne and "Ambiance 3" not in ligne, "ligne « Ambiance » du bloc d'etat", ligne)
        await pg.evaluate("(() => { const c = document.getElementById('visAmbient'); c.checked = false; c.dispatchEvent(new Event('change')); })()")
        await pg.wait_for_timeout(300)
        s2 = await etat()
        rapport(not any(c["on"] for c in s2) and await pg.evaluate("window.__m.playing()"), "case « Sons d'ambiance » decochee : l'ambiance se tait, la musique continue", s2)
        await pg.evaluate("(() => { const r = document.getElementById('visAmbVolume'); r.value = 30; r.dispatchEvent(new Event('input')); })()")
        mem = await pg.evaluate("[JSON.parse(localStorage.getItem('glb2html_src_p') || '{}'), JSON.parse(localStorage.getItem('glb2html_visitor') || '{}')]")
        await pg.goto(f"http://127.0.0.1:{port}/q.html"); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        q = await pg.evaluate("[document.getElementById('visAmbient').checked, document.getElementById('visAmbVolume').value]")
        rapport(mem[0].get("ambient") is False and mem[1].get("ambVolume") == 30 and q == [True, "30"], "case retenue par region (decochee ici, cochee ailleurs), volume pour tout le site", (mem, q))
        await pg.evaluate("window.__v.walkStart({ pos: [40, 15, 41], yaw: 0 })"); await pg.wait_for_timeout(800)
        await pg.keyboard.press("ControlLeft")
        vu = False
        for _ in range(120):
            await pg.wait_for_timeout(50)
            s3 = await etat()
            l3 = await pg.evaluate("(() => { const e = document.getElementById('ambInfo'); return e && !e.hidden ? e.textContent : ''; })()")
            if any(c["id"] == "gap" and c["gap"] for c in s3) and "silence" in l3:
                vu = True
                break
        rapport(vu, "zone d'ambiance avec silences : apres le son, un silence (la ligne le dit)", (s3, l3))
        rapport(not errs, "aucune erreur JavaScript", errs[:3])
        await br.close()
    srv.shutdown()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"{echecs} échec(s)"))
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    asyncio.run(main())
