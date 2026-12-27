#!/usr/bin/env python3
"""Tests 1.16.45 : un feu dont le script ne repond pas au clic (torche, feu de camp) s'eteint et se rallume quand meme d'un clic.

 Torche (objet « Torch in holder », parties sans nom) : flamme dessinee, fumee, lumiere et son ensemble, pour l'autre visiteur et l'arrivant ; clic long : le menu. Flamme sans support : rallumee en cliquant a sa
 place. Cascade animee : ni feu, ni clic. Tous les feux : ceux-la aussi, meme un feu eteint a part. Reperes « Zones cliquables » : nom, « eteint », clic. Un seul GLB, fusion, tuiles.
Non teste : Windows, Edge. Lancer : python tests/feux_sans_script.py (apres python build.py)"""
import asyncio, functools, http.server, json, os, struct, subprocess, sys, threading, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import clic as C
import effets as E
from asseoir import Page, Handler

def png(n=32):
    k = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + k(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0)) + k(b"IDAT", zlib.compress(b"".join(b"\0" + bytes([255, 40 + 5 * y, 0] * n) for y in range(n)))) + k(b"IEND", b"")


PNG = png()
N = lambda s: s.replace(" ", "_")      # three.js change les espaces des noms
dort = lambda v, n: v.pg.wait_for_timeout(n)
F = "Object.fromEntries(window.__v.feuxListe().map(f => [f.n, { on: f.on, nodes: f.nodes, src: f.src }]))"
SONS = "(window.__amb || []).map(e => e.z.id).sort()"
LUM = "({ Feu: window.__v.feuxListe().find(f => f.n[0] === 'T').lum.join() })"
ANIM = {"sx": 2, "sy": 2, "seq": [0, 1, 2, 3], "rate": 8, "loop": True}


def region(path):
    C.region(path); d = path.read_bytes(); n = struct.unpack_from("<I", d, 12)[0]; g = json.loads(d[20:20 + n]); b = d[28 + n:]; b += b"\0" * (-len(b) % 4)
    uv = struct.pack("<16f", *[0, 0, 1, 0, 1, 1, 0, 1] * 2); P = g["meshes"][0]["primitives"][0]
    g["bufferViews"] += [{"buffer": 0, "byteOffset": len(b), "byteLength": len(uv)}, {"buffer": 0, "byteOffset": len(b) + len(uv), "byteLength": len(PNG)}]; b += uv + PNG; b += b"\0" * (-len(b) % 4); g["buffers"][0]["byteLength"] = len(b)
    g["accessors"].append({"bufferView": len(g["bufferViews"]) - 2, "componentType": 5126, "count": 8, "type": "VEC2"}); g["images"] = [{"bufferView": len(g["bufferViews"]) - 1, "mimeType": "image/png"}]; g["textures"] = [{"source": 0}]
    ms = []
    for i in range(3):      # chaque partie animee a sa matiere, comme a la conversion
        g["materials"].append({"name": "anim%d" % i, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}, "extras": {"texAnim": ANIM}})
        g["meshes"].append({"primitives": [{"attributes": dict(P["attributes"], TEXCOORD_0=len(g["accessors"]) - 1), "indices": P["indices"], "material": len(g["materials"]) - 1}]}); ms.append(len(g["meshes"]) - 1)
    def objet(nom, p, *enfants):
        k = len(g["nodes"]); g["nodes"] += [{"name": a, "mesh": m, "translation": t, "scale": s} for a, m, t, s in enfants]; g["nodes"].append({"name": nom, "translation": p, "children": list(range(k, k + len(enfants)))}); g["scenes"][0]["nodes"].append(len(g["nodes"]) - 1)
    objet("Torch in holder", [120, 10, -110], ("Primitive", 0, [0, 0.75, 0], [0.4, 1.5, 0.4]), ("Primitive", ms[0], [0, 1.9, 0], [0.5, 0.8, 0.05]))
    objet("Water rock", [124, 10, -110], ("Primitive", 0, [0, 0.5, 0], [1, 1, 1]), ("Primitive", ms[1], [0, 1.5, 0], [1, 1, 0.05]))
    objet("Animated FIRE flame", [128, 10, -110], ("Primitive", ms[2], [0, 1, 0], [1, 2, 0.05]))
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(b)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(b), b"BIN\0") + b)
    s = path.parent; f = s / "reg.lights.json"; j = json.loads(f.read_text(encoding="utf-8")); j["lights"].append({"name": "Feu", "position": [120, 11.9, -110], "color": [1, 0.6, 0.1], "intensity": 1.0, "radius": 10, "falloff": 1.0, "faces": []}); f.write_text(json.dumps(j), encoding="utf-8")
    src = {"uuid": "x", "rotation": [0, 0, 0, 1], "pattern": "explode", "burstRate": 0.1, "burstCount": 1, "burstRadius": 0, "speed": [0.4, 0], "angle": [0, 0], "newAngle": False, "objectRelative": False, "srcMaxAge": 0, "startAge": 0, "omega": [0, 0, 0], "accel": [0, 0.3, 0], "maxAge": 1.0, "startColor": [0.9, 0.9, 0.9, 1], "endColor": [1, 1, 1, 0], "startScale": [0.1, 0.1], "endScale": [0.5, 0.5], "flags": ["interpColor", "interpScale"], "texture": None}
    (s / "reg.particles.json").write_text(json.dumps({"version": 1, "sources": [dict(src, name="Primitive", position=[120, 11.9, -110]), dict(src, name="Primitive", position=[124, 11.5, -110])]}), encoding="utf-8")
    (s / "sons" / "x").mkdir(parents=True); (s / "sons" / "x" / "x.wav").write_bytes(E.wav()); (s / "sons" / "x" / "playlist.json").write_text('{"tracks": ["x.wav"]}', encoding="utf-8")
    z = lambda i, l, p: {"id": i, "label": l, "x": p[0], "y": p[1], "z": p[2], "oar": p, "music": "sons/x", "radius": 60, "ambient": True}
    (s / "reg.zones.json").write_text(json.dumps([z("crepite", "Torch in holder", [120.2, 11, -110]), z("oiseau", "Birds", [121, 11, -110])]), encoding="utf-8")


async def scenario(v, T, ouvre, w=None):
    await v.pg.wait_for_function("window.__v.feuxListe().length === 2", timeout=20000); await v.devant(N("Torch in holder"), 3); await dort(v, 1500)
    x = await v.ev(F); s = await v.ev(SONS); rapport(set(x) == {"Torch in holder", "Animated FIRE flame"} and x["Torch in holder"] == {"on": True, "nodes": [True], "src": x["Torch in holder"]["src"]} and x["Torch in holder"]["src"][0] > 0 and s == ["crepite", "oiseau"], T("deux feux reconnus, allumes ; pas la cascade"), (x, s))
    b = await v.bulle(N("Torch in holder"), dx=0, dy=0.6, long=False); t = await v.ev("document.getElementById('toast').textContent"); await dort(v, 1500); x = await v.ev(F); s = await v.ev(SONS); l = await v.ev(LUM)
    rapport(x["Torch in holder"] == {"on": False, "nodes": [False], "src": [0]} and x["Animated FIRE flame"]["on"] and l["Feu"] == "false" and s == ["oiseau"] and not b["txt"], T("un clic sur la torche : flamme, fumee, lumiere et bruit s'arretent ; l'oiseau et l'autre feu restent"), (x, l, s, b, t))
    b = await v.bulle(N("Torch in holder"), dx=0, dy=0.6, long=True); x = await v.ev(F); rapport(b["acts"] and not x["Torch in holder"]["on"], T("clic long : le menu"), (b, x)); await v.ev("document.getElementById('nameTag').hidden = true")
    if w:
        x = await w.ev(F); u = await ouvre(); await u.pg.wait_for_function("window.__v.feuxListe().length === 2"); await dort(u, 900); y = await u.ev(F); rapport(not x["Torch in holder"]["on"] and x["Torch in holder"]["nodes"] == [False] and not y["Torch in holder"]["on"] and y["Torch in holder"]["nodes"] == [False], T("l'autre visiteur et un arrivant : eteinte"), (x, y)); rapport(not u.o.errs, T("aucune erreur chez l'arrivant"), u.o.errs); await u.pg.close()
    await v.bulle(N("Torch in holder"), dx=0, dy=0.6, long=False); await dort(v, 1200); x = await v.ev(F); s = await v.ev(SONS); l = await v.ev(LUM); rapport(x["Torch in holder"]["on"] and x["Torch in holder"]["nodes"] == [True] and x["Torch in holder"]["src"][0] > 0 and l["Feu"] == "true" and s == ["crepite", "oiseau"], T("un autre clic : tout revient"), (x, l, s))
    await v.devant(N("Animated FIRE flame"), 3); a = await v.ev("window.__v.feuxListe().find(f => f.n[0] === 'A').seul"); await v.bulle(N("Animated FIRE flame"), dx=0, dy=0.6, long=False); x = await v.ev(F); await v.bulle(N("Animated FIRE flame"), dx=0, dy=0.6, long=False); y = await v.ev(F)
    rapport(a and x["Animated FIRE flame"]["nodes"] == [False] and y["Animated FIRE flame"]["nodes"] == [True], T("flamme sans support : eteinte, puis rallumee en cliquant a sa place"), (a, x, y))
    await v.devant(N("Water rock"), 3); await v.bulle(N("Water rock"), dx=0, dy=0.5, long=False); x = await v.ev(F); rapport(all(f["on"] for f in x.values()), T("cascade : un clic n'eteint rien"), x)
    m = await v.ev("window.__v.marksList(['zone'], 30).filter(e => /^fx:@f/.test(e.id || '')).map(e => [e.n, !!e.off])"); k = await v.ev("window.__v.markClick(window.__v.feuxListe().find(f => f.n[0] === 'T').k)"); await dort(v, 300); n = await v.ev("window.__v.marksList(['zone'], 30).filter(e => /^fx:@f/.test(e.id || '')).map(e => [e.n, !!e.off])")
    rapport(sorted(m) == [["Animated FIRE flame", False], ["Torch in holder", False]] and k and sorted(n) == [["Animated FIRE flame", False], ["Torch in holder", True]], T("reperes : les deux feux ; un clic sur le repere eteint"), (m, k, n))
    await v.ev("window.__CREATOR__ = true"); a = await v.ev("window.__v.feuxInfo()"); await v.ev("window.__v.feuxTous(false)"); await dort(v, 900); x = await v.ev(F); y = await w.ev(F) if w else x; rapport(a == {"n": 2, "on": 1} and not any(f["on"] or any(f["nodes"]) for f in [*x.values(), *y.values()]), T("tous les feux : eteints, meme celui qui l'etait deja"), (a, x, y))
    await v.devant(N("Torch in holder"), 3); await v.bulle(N("Torch in holder"), dx=0, dy=0.6, long=False); await dort(v, 700); x = await v.ev(F); y = await w.ev(F) if w else x; rapport(x["Torch in holder"]["on"] and y["Torch in holder"]["on"] and not x["Animated FIRE flame"]["on"], T("tous eteints : un clic rallume celui-la seul"), (x, y))
    await v.ev("window.__v.feuxTous(true)"); await dort(v, 900); x = await v.ev(F); y = await w.ev(F) if w else x; rapport(all(f["on"] and all(f["nodes"]) for f in [*x.values(), *y.values()]), T("tous rallumes"), (x, y))


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); a = "const viewer = createViewer("; hook = lambda t: t.replace(a, "const viewer = window.__v = createViewer(", 1).replace("viewer.onAmbient = L => AMB.set(L);", "viewer.onAmbient = L => { window.__amb = L; AMB.set(L); };", 1)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for mode in ("un", "fusion", "tuiles"):
                print("--- page :", mode); s = tmp / ("fs_" + mode); s.mkdir(); region(s / "reg.glb"); src = [s / "reg.glb"]
                if mode == "tuiles":
                    r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
                    (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
                html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "fs" + mode, *(["--merge-static"] if mode == "fusion" else []))
                f = s / "index.html"; f.write_text(hook(f.read_text(encoding="utf-8")), encoding="utf-8"); sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
                ouvre = lambda: Page().ouvrir(br, url, False); v = await ouvre(); w = await ouvre() if mode == "un" else None
                if w: await w.devant("Canape", 3)
                await scenario(v, lambda x: f"[{mode}] " + x, ouvre, w)
                for k in (v, w):
                    if k: rapport(not k.o.errs, f"[{mode}] aucune erreur de page", k.o.errs); await k.pg.close()
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
