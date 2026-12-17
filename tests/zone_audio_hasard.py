#!/usr/bin/env python3
"""Zones musique au hasard, avec silences, de jour ou de nuit (1.15.229) : cles shuffle, gap et when d'une zone music.

Hors navigateur (glb2html.py) : lues, nettoyees (gap 0 a 3600 s, when "day" ou "night", shuffle vrai seulement), ecrites seulement si elles servent ;
signalees comme ignorees sur une autre zone qu'une musique (shuffle reste celui du diaporama).
Dans Chromium : memes zones et memes messages en JavaScript ; deux zones au meme endroit, une de jour (3 pistes, au hasard, silences) et une de nuit (1 piste) :
seule celle du moment joue, la case Nuit fait passer de l'une a l'autre ; au hasard, jamais deux fois de suite la meme piste, toutes finissent par passer ;
apres une piste, silence (la ligne « Musique » le dit, rien ne joue), puis une autre piste ; une zone sans when joue de jour comme de nuit ;
viewer : champs Ordre au hasard, Silence et Joue dans la fiche d'une musique.

Les pistes sont des WAV d'une seconde servis en local (le Chromium du bac a sable n'a pas de decodeur MP3).
Prerequis : pip install playwright && playwright install chromium ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM.
Lancer : python tests/zone_audio_hasard.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, functools, http.server, importlib.util, json, math, os, pathlib, struct, subprocess, sys, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_hasard_"))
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
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob))
                     + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def wav(path, secondes=1, hz=440):
    n = int(8000 * secondes)
    data = bytes(int(128 + 100 * math.sin(2 * math.pi * hz * i / 8000)) for i in range(n))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def handle(self):   # la page abandonne un son en cours de chargement (piste suivante) : sans importance, pas de trace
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
CAS = [
    dict(id="jour", music="j", shuffle=True, gap=30, when="day", **P),
    dict(id="nuit", music="n", when="night", gap=0, **P),
    dict(id="borne", music="b", gap=99999, when="aube", shuffle="oui", **P),          # gap borne a 3600, when et shuffle invalides : retires
    dict(id="neg", music="b", gap=-4, **P),                                           # gap negatif : retire
    dict(id="texte", music="b", gap="12", **P),                                       # gap en texte : lu comme un nombre (comme les autres nombres)
    dict(id="diapo", image="", imageFolder="d", shuffle=True, gap=5, when="day", **P),  # diaporama : shuffle garde, gap et when signales
    dict(id="rad", radio=["https://exemple.invalid/r"], gap=3, when="night", shuffle=True, **P),   # radio : les trois signales
]


async def main():
    from playwright.async_api import async_playwright
    spec = importlib.util.spec_from_file_location("g2h", DIST / "glb2html.py"); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
    msgs = []
    pyz = g.clean_zones(CAS, "private", msgs)
    t = {z["id"]: z for z in pyz}
    rapport(t["jour"]["type"] == "audio" and t["jour"].get("shuffle") is True and t["jour"].get("gap") == 30 and t["jour"].get("when") == "day"
            and t["nuit"].get("when") == "night" and "gap" not in t["nuit"] and "shuffle" not in t["nuit"],
            "Python : shuffle, gap et when d'une musique lus et nettoyes ; gap 0 non ecrit", (t["jour"], t["nuit"]))
    rapport(t["borne"].get("gap") == 3600 and "when" not in t["borne"] and "shuffle" not in t["borne"] and "gap" not in t["neg"] and t["texte"].get("gap") == 12,
            "Python : gap borne a 3600 s, negatif retire, texte lu comme un nombre ; when inconnu et shuffle non booleen retires", (t["borne"], t["neg"], t["texte"]))
    ign = sorted((m[1], m[2]) for m in msgs if m[0] == "ignored")
    rapport(ign == [("diapo", "gap"), ("diapo", "when"), ("rad", "gap"), ("rad", "shuffle"), ("rad", "when")] and t["diapo"].get("shuffle") is True and "gap" not in t["diapo"],
            "Python : gap et when ignores (et signales) hors d'une musique ; shuffle reste celui du diaporama", ign)
    o = g.zone_out(t["jour"]); o2 = g.zone_out(t["nuit"])
    rapport(o.get("shuffle") is True and o.get("gap") == 30 and o.get("when") == "day" and o.get("music") == "j" and o2.get("when") == "night" and "gap" not in o2 and "shuffle" not in o2,
            "Python : ecriture : shuffle, gap et when ecrits seulement s'ils servent", (o, o2))
    rt = g.clean_zones([g.zone_out(z) for z in pyz], "private")
    rapport(norm(rt) == norm(pyz), "Python : aller-retour (ecrit puis relu) : memes zones")

    # ---- page : deux zones au meme endroit (jour : 3 pistes au hasard avec silences ; nuit : 1 piste) et une zone sans when plus loin
    sol_glb(tmp / "sol.glb")
    for k, n in enumerate(("a.wav", "b.wav", "c.wav")):
        wav(tmp / "jour" / n, 0.6, 300 + 150 * k)
    (tmp / "jour" / "playlist.json").write_text(json.dumps({"tracks": ["a.wav", "b.wav", "c.wav"]}), encoding="utf-8")
    wav(tmp / "nuit" / "hibou.wav", 0.6, 900)
    (tmp / "nuit" / "playlist.json").write_text(json.dumps({"tracks": ["hibou.wav"]}), encoding="utf-8")
    wav(tmp / "tout" / "t.wav", 0.6, 1200)
    (tmp / "tout" / "playlist.json").write_text(json.dumps({"tracks": ["t.wav"]}), encoding="utf-8")
    zones = [dict(id="zj", label="Oiseaux", music="jour", shuffle=True, gap=1.5, when="day", radius=10, x=0, y=15, z=0),
             dict(id="zn", label="Nuit", music="nuit", when="night", radius=10, x=0, y=15, z=0),
             dict(id="zt", label="Toujours", music="tout", radius=5, x=40, y=15, z=40)]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = tmp / "p.html"
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--zones", str(tmp / "z.json"), "--no-sea", *vend],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"[ECHEC] generation\n{r.stdout}{r.stderr}")
    subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(tmp / "q.html"), "--zones", str(tmp / "z.json"), "--no-sea", "--room", "q", *vend], capture_output=True)   # 1.15.232 : seconde region (salon q ; p.html a le salon sol, nom du .glb)
    h = out.read_text(encoding="utf-8")
    for a, b in (("const viewer = createViewer(", "const viewer = window.__v = createViewer("), ("const MUSIC = (() => {", "const MUSIC = window.__m = (() => {")):
        if a not in h:
            sys.exit(f"[ECHEC] marqueur absent de la page : {a}")
        h = h.replace(a, b, 1)
    out.write_text(h, encoding="utf-8")
    v = (DIST / "glb-viewer.html").read_text(encoding="utf-8")
    rapport(all(k in v for k in ("viewer.zf.audio.shuffle", "viewer.zf.audio.gap", "viewer.zf.audio.when")), "viewer : champs Ordre au hasard, Silence et Joue dans la fiche d'une musique")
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
        js = await pg.evaluate("(cas) => { const v = window.__v; const z = v.setZones(cas, { editor: false }); const r = { z, m: v.zoneMessages(), out: z.map(v.zoneOut) }; return r; }", CAS)
        rapport(sorted(map(tuple, js["m"])) == sorted(map(tuple, msgs)), "JavaScript : memes messages que Python", (js["m"], msgs))
        rapport(norm(js["z"]) == norm(pyz), "JavaScript : memes zones que Python",
                [(a["id"], {k: (a.get(k), b.get(k)) for k in set(a) | set(b) if norm(a.get(k)) != norm(b.get(k))}) for a, b in zip(js["z"], pyz) if norm(a) != norm(b)][:3])
        rapport(norm(js["out"]) == norm([g.zone_out(z) for z in pyz]), "JavaScript : zoneOut ecrit la meme chose que zone_out")
        await pg.evaluate("(z) => window.__v.setZones(z, { editor: false })", zones)
        info = lambda: pg.evaluate("(() => { const e = document.getElementById('musicInfo'); return e.hidden ? '' : e.textContent; })()")
        piste = lambda: pg.evaluate("window.__m.playing() ? window.__m.track() : ''")
        await pg.evaluate("window.__v.setCfg({ night: false })")
        await pg.evaluate("window.__v.walkStart({ pos: [0, 15, 2], yaw: 0 })"); await pg.wait_for_timeout(800)
        await pg.keyboard.press("ControlLeft")
        try:
            await pg.wait_for_function("window.__m.playing()", timeout=15000)
        except Exception:
            pass
        rapport(await piste() in ("a.wav", "b.wav", "c.wav") and "Oiseaux" in await info(), "jour : la zone de jour joue (pas celle de nuit, au meme endroit)", (await piste(), await info()))
        # silence apres une piste, puis une autre piste
        vus, silence, suite = [await piste()], False, []
        for _ in range(200):
            await pg.wait_for_timeout(50)
            n = await piste()
            if not n and "silence" in await info():
                silence = True
            if n and n != vus[-1]:
                vus.append(n)
            if silence and len(vus) >= 2:
                break
        rapport(silence and len(vus) >= 2, "apres une piste : silence (rien ne joue, la ligne « Musique » le dit), puis une autre piste", (vus, silence))
        # hasard : jamais deux fois de suite la meme, toutes passent (bouton suivant)
        seq = []
        for _ in range(40):
            await pg.evaluate("window.__m.next()"); seq.append(await pg.evaluate("window.__m.track()"))
        rapport(all(a != b for a, b in zip(seq, seq[1:])) and set(seq) == {"a.wav", "b.wav", "c.wav"} and seq not in ([("a.wav", "b.wav", "c.wav")[i % 3] for i in range(k, k + 40)] for k in range(3)),
                "au hasard : jamais deux fois de suite la meme piste, toutes passent, pas l'ordre de la liste", seq)
        # nuit : l'autre zone
        await pg.evaluate("window.__v.setCfg({ night: true })")
        try:
            await pg.wait_for_function("window.__m.playing() && window.__m.track() === 'hibou.wav'", timeout=10000)
        except Exception:
            pass
        rapport(await piste() == "hibou.wav" and "Nuit" in await info(), "nuit (case Nuit) : la zone de nuit joue a la place de celle de jour", (await piste(), await info()))
        await pg.wait_for_timeout(1500)
        rapport(await piste() == "hibou.wav", "nuit : une seule piste sans silence : elle boucle", await info())
        await pg.evaluate("window.__v.setCfg({ night: false })")
        try:
            await pg.wait_for_function("window.__m.playing() && window.__m.track() !== 'hibou.wav'", timeout=10000)
        except Exception:
            pass
        rapport(await piste() in ("a.wav", "b.wav", "c.wav"), "retour au jour : la zone de jour reprend", await info())
        # zone sans when : de jour comme de nuit
        await pg.evaluate("window.__v.teleportTo([40, 15, 41], 0)")
        ok = []
        for nuit in (False, True):
            await pg.evaluate(f"window.__v.setCfg({{ night: {'true' if nuit else 'false'} }})")
            try:
                await pg.wait_for_function("window.__m.playing() && window.__m.track() === 't.wav'", timeout=10000)
            except Exception:
                pass
            ok.append(await piste() == "t.wav")
        rapport(ok == [True, True], "zone sans when : joue de jour comme de nuit", ok)
        await pg.evaluate("(() => { const c = document.getElementById('visMusic'); c.checked = false; c.dispatchEvent(new Event('change')); })()")
        mem = await pg.evaluate("JSON.parse(localStorage.getItem('glb2html_src_sol') || '{}')")
        await pg.goto(f"http://127.0.0.1:{port}/q.html"); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        q_music = await pg.evaluate("document.getElementById('visMusic').checked")
        await pg.goto(f"http://127.0.0.1:{port}/p.html"); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
        p_music = await pg.evaluate("document.getElementById('visMusic').checked")
        rapport(mem.get("music") is False and q_music is True and p_music is False, "1.15.232 : « Musique des zones » retenue par region : decochee ici, cochee dans une autre region du site", (mem, q_music, p_music))
        rapport(not errs, "aucune erreur JavaScript", errs[:3])
        await br.close()
    srv.shutdown()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"{echecs} échec(s)"))
    sys.exit(1 if echecs else 0)


if __name__ == "__main__":
    asyncio.run(main())
