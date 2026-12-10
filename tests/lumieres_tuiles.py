#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lumieres de l'OAR dans une region en tuiles (1.15.105 ; points de la vue d'ensemble 1.15.107 ; Chromium sans tete, rendu logiciel).

Region synthetique de deux tuiles (glb2tiles.py) : un sol avec les objets L0, L1 (lumieres) et B0 (fullbright sans lumiere), et un second sol a 600 m.
Verifie, sans rotation puis avec --rotate 90 :
1. les PointLight de l'OAR sont a la position de leur objet dans la tuile ;
2. l'eclat des objets L0 et L1 (couleur de la lumiere) et l'objet fullbright B0 (dessine sans eclairage) dans la tuile chargee ;
3. case Lumieres decochee (spots false) : eclat eteint, B0 reprend sa matiere ; recochee : tout revient ;
4. le promeneur part a 600 m : la tuile se decharge, ses entrees sont retirees ; il revient : la tuile se recharge, l'eclat et B0 reviennent ;
5. 1.15.107 : vue d'ensemble : un point lumineux par lumiere et par objet fullbright (3), a leur position, caches tant que leur tuile detaillee est chargee,
   montres quand elle est dechargee, eteints par la case Lumieres et par l'interrupteur @os, caches de nouveau au retour ;
6. aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique, vraie region d'OAR. Lancer : python tests/lumieres_tuiles.py (apres python build.py)
"""
import asyncio, hashlib, json, os, struct, subprocess, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

DEC = (100.0, 0.0, 50.0)
SALON, CLE, SEL = "lumtuiles", "ABCD-EFGH-JKMN", "sel-lumtuiles"   # 1.15.107 : @os par la regie (vrai presence_server.py)
LUM = {"version": 1, "generator": "test", "frame": "gltf", "lights": [
    {"name": "L0", "position": [100, 3, 50], "color": [1, 0.5, 0], "intensity": 0.5, "radius": 7},
    {"name": "L1", "position": [105, 3, 50], "color": [1, 1, 1], "intensity": 1, "radius": 10, "faces": [0]}],
    "bright": [{"name": "B0", "position": [100, 3, 45], "faces": [0]}]}


def region(path):
    """sol de 80 m (noeud decale de DEC) avec L0, L1 et B0 (petits plans), et un second sol a 600 m (seconde tuile)"""
    demi = 40.0
    pos = struct.pack("<12f", -demi, 0, -demi, demi, 0, -demi, demi, 0, demi, -demi, 0, demi)
    nh = struct.pack("<12f", *([0, 1, 0] * 4))
    idx = struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    blob = pos + nh + idx
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 96, "byteLength": 12}, {"buffer": 0, "byteOffset": 48, "byteLength": 48}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-demi, 0, -demi], "max": [demi, 0, demi]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"},
                       {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC3"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 2}, "indices": 1}]}], "nodes": []}
    for nom, d, petit in (("sol", (0, 0, 0), False), ("L0", (0, 3, 0), True), ("L1", (5, 3, 0), True), ("B0", (0, 3, -5), True), ("loin", (600, 0, 0), False)):
        n = {"mesh": 0, "name": nom, "translation": [DEC[0] + d[0], DEC[1] + d[1], DEC[2] + d[2]]}
        if petit:
            n["scale"] = [0.01, 0.01, 0.01]
        g["nodes"].append(n)
    g["scenes"] = [{"nodes": list(range(len(g["nodes"])))}]
    g["scene"] = 0
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def tourne(p, rot):
    """repere du GLB -> repere de la page en tuiles (repere du modele d'origine, tourne de rot degres autour de Y comme --rotate)"""
    x, y, z = p
    return [z, y, -x] if rot == 90 else [x, y, z]


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_lumtuiles.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


def regie(pport, cmd):
    env = dict(os.environ, PYTHONIOENCODING="utf-8", WEB3D_KEY=CLE)
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "regie.py"), "--server", f"ws://127.0.0.1:{pport}", "--room", SALON, "--cmd", cmd],
                       capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
    rapport(r.returncode == 0, "regie : " + cmd, r.stdout + r.stderr)


def site_tuile(rot, pport):
    src = tmp / ("src%d" % rot); src.mkdir()
    site = tmp / ("site%d" % rot); site.mkdir()
    region(src / "reg.glb")
    run(DIST / "glb2tiles.py", src / "reg.glb", "--forcer", "--nopause", "--min", "64", "--budget-tri", "4")
    tiles = json.loads((src / "reg.tiles.json").read_text(encoding="utf-8"))["tiles"]
    (site / "z.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 5, "z": 0, "yaw": 0.0}]), encoding="utf-8")
    html("-o", site / "reg.html", "--shared-shell", "--tiles", src / "reg.tiles.json", "--rotate", str(rot), "--tile-radius", "60", "--tile-margin", "20",
         "--zones", site / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON)
    cfg = next(site.rglob("reg.config.json"))
    (cfg.parent / "reg.lights.json").write_text(json.dumps(LUM), encoding="utf-8")
    proche = next(t["file"] for t in tiles if t["min"][0] < 200)
    return site, len(tiles), proche.split("/")[-1]


async def main():
    from playwright.async_api import async_playwright
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for rot in (0, 90):
                print("--- rotation %d" % rot)
                site, n, tA = site_tuile(rot, pport)
                rapport(n == 2, "glb2tiles : deux tuiles", n)
                srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
                threading.Thread(target=srv.serve_forever, daemon=True).start()
                o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/index.html?region=reg", init=None, viewer=False, viewport={"width": 900, "height": 600})
                V = "window.__viewer"
                await o.pg.wait_for_function(V + " && %s.tilesState && %s.oarLightCount() === 2" % (V, V), timeout=60000)
                ici = tourne([100, 5, 50], rot)
                await o.ev("p => { window.__viewer.walkStop(); window.__viewer.walkStart({ pos: p, yaw: 0 }); }", ici)
                CHARGE = "%s.tilesState().ready.some(f => f.endsWith(%s))" % (V, json.dumps(tA))
                PRET = CHARGE + " && %s.oarGlowInfo().length === 2 && %s.oarBrightInfo().length === 1" % (V, V)
                await o.pg.wait_for_function(PRET, timeout=60000)
                rapport(True, "tuile chargee : eclat de L0 et L1, objet fullbright B0 trouves")
                await o.pg.wait_for_timeout(600)
                info = await o.ev(V + ".oarLightInfo()")
                pos = [tourne(l["position"], rot) for l in LUM["lights"]]
                rapport(all(any(all(abs(a - b) <= 0.02 for a, b in zip(q["pos"], pp)) and q["intensity"] > 0 for q in info) for pp in pos),
                        "PointLight a la position de L0 et L1 dans la tuile", (info, pos))
                g = {e["name"]: e for e in await o.ev(V + ".oarGlowInfo()")}
                b = (await o.ev(V + ".oarBrightInfo()"))[0]
                rapport(g["L0"]["emissive"] == "ff8000" and g["L1"]["emissive"] == "ffffff", "eclat : L0 orange, L1 blanc", g)
                rapport(b["emissive"] == "ffffff" and b["color"] == "000000", "B0 dessine sans eclairage", b)
                print("--- case Lumieres")
                await o.ev(V + ".setCfg({ spots: false })")
                await o.pg.wait_for_function("%s.oarGlowInfo().every(e => e.emissive === '000000') && %s.oarBrightInfo()[0].color === 'ffffff'" % (V, V), timeout=5000)
                rapport(True, "decochee : eclat eteint, B0 reprend sa matiere")
                await o.ev(V + ".setCfg({ spots: true })")
                await o.pg.wait_for_function("%s.oarGlowInfo().some(e => e.emissive === 'ff8000') && %s.oarBrightInfo()[0].color === '000000'" % (V, V), timeout=5000)
                rapport(True, "recochee : tout revient")
                print("--- tuile dechargee puis rechargee")
                await o.ev("p => { window.__viewer.walkStop(); window.__viewer.walkStart({ pos: p, yaw: 0 }); }", tourne([700, 5, 50], rot))
                await o.pg.wait_for_function("!(%s) && %s.oarGlowInfo().length === 0 && %s.oarBrightInfo().length === 0" % (CHARGE, V, V), timeout=60000)
                rapport(True, "a 600 m : tuile dechargee, ses entrees retirees")
                print("--- vue d'ensemble (1.15.107)")
                OVI = V + ".oarOverviewInfo()"
                await o.pg.wait_for_function("%s && %s.shown === 3" % (OVI, OVI), timeout=10000)
                ov = await o.ev(OVI)
                attendus = [tourne(e["position"], rot) for e in LUM["lights"] + LUM["bright"]]
                vus = [ov["pos"][k:k + 3] for k in range(0, 9, 3)]
                rapport(ov["total"] == 3 and all(any(all(abs(a - b) <= 0.02 for a, b in zip(v, pp)) for v in vus) for pp in attendus),
                        "tuile dechargee : 3 points lumineux a la position des lumieres et de l'objet fullbright", (ov, attendus))
                await o.pg.wait_for_timeout(300)
                png = await o.pg.screenshot()
                (tmp / ("ov%d.png" % rot)).write_bytes(png)
                await o.ev(V + ".setCfg({ spots: false })")
                await o.pg.wait_for_function("%s.shown === 0 && %s.off" % (OVI, OVI), timeout=5000)
                rapport(True, "case Lumieres decochee : points eteints")
                await o.ev(V + ".setCfg({ spots: true })")
                await o.pg.wait_for_function("%s.shown === 3" % OVI, timeout=5000)
                rapport(True, "case Lumieres recochee : points revenus")
                await o.pg.wait_for_function(V + ".getPresence().state === 'online'", timeout=30000)
                regie(pport, "light @os off")
                await o.pg.wait_for_function("%s.shown === 0 && %s.off" % (OVI, OVI), timeout=8000)
                regie(pport, "light @os on")
                await o.pg.wait_for_function("%s.shown === 3" % OVI, timeout=8000)
                rapport(True, "interrupteur @os : points eteints puis rallumes")
                await o.ev("p => { window.__viewer.walkStop(); window.__viewer.walkStart({ pos: p, yaw: 0 }); }", ici)
                await o.pg.wait_for_function(PRET + " && %s.oarGlowInfo().some(e => e.emissive === 'ff8000') && %s.oarBrightInfo()[0].color === '000000'" % (V, V), timeout=60000)
                rapport(True, "retour : tuile rechargee, eclat et B0 revenus")
                rapport((await o.ev(OVI))["shown"] == 0, "retour : points de la vue d'ensemble caches (la tuile detaillee les remplace)")
                errs = [e for e in o.errs if "GL Driver" not in e]
                rapport(not errs, "aucune erreur de page", errs[:5])
                await o.ctx.close()
                srv.shutdown()
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else "%d échec(s)" % h37.bad))
sys.exit(1 if h37.bad else 0)
