#!/usr/bin/env python3
"""Tests 1.16.55 : une portiere de voiture n'est pas un mur pour les lampes d'OpenSim (son ombre tournait par saccades avec une voiture sur un plateau).

 Une lampe, une voiture a portieres du fichier (extras.oarDoor), sur un plateau qui tourne, puis immobile : la carte des murs de la lampe ne change pas et n'a pas la portiere ; la porte d'une maison
 l'arrete toujours.
Non teste : un objet conduit ou pris en main ; Windows, Edge, la voiture de Klaatou. Lancer : python tests/portiere_lampe.py (apres python build.py)"""
import asyncio, json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import portiere

PORTE = {"k": "p", "d": 0.9, "m": {"c": [0, 0, 0], "s": [[0, 0, 0, 0, 0, 0, 0, 1], [0.9, 0, 0, 0, 0, 0.5, 0, 0.8660254]]}, "t": 1}


def region(path, haut=1.0, tourne=False):
    portiere.region(path); d = path.read_bytes(); n = struct.unpack("<I", d[12:16])[0]; J = json.loads(d[20:20 + n]); reste = d[20 + n:]
    N = {q["name"]: q for q in J["nodes"]}
    for q in ("PorteNoeud", "PorteFermee"): N[q]["scale"] = [1.6, 1.6, 1]; N[q]["extras"] = {"oarDoor": dict(PORTE, k=q)}
    N["Caisse"]["scale"] = [0.8, haut, 0.8]
    if tourne: N["Voiture"]["extras"] = {"spin": [0, 1, 0]}
    js = json.dumps(J).encode(); js += b" " * (-len(js) % 4); path.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(js) + len(reste)) + struct.pack("<I4s", len(js), b"JSON") + js + reste)


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}; br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            R = {}
            for nom, haut, tourne in (("plateau", 1.0, True), ("garee", 1.0, False), ("maison", 3.2, False)):
                s = tmp / ("pl_" + nom); s.mkdir(); region(s / "reg.glb", haut, tourne)
                (s / "reg.lights.json").write_text(json.dumps({"version": 1, "frame": "gltf", "lights": [{"name": "Lampe", "position": [100, 14.5, -96], "color": [1, 1, 1], "intensity": 1, "radius": 12, "falloff": 1}]}), encoding="utf-8")
                url = pose(s); o = await Onglet(br).ouvrir(url, viewer=False, viewport={"width": 700, "height": 500})
                await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await o.ev("window.__v.setCfg({ night: true, oarWalls: true })"); await o.ev("window.__v.walking || window.__v.toggleWalk()"); await o.pg.wait_for_timeout(1500)
                await o.ev("window.__v.teleportTo([3, 5, 8], 0)"); await o.pg.wait_for_timeout(2500)
                S = "[window.__v.oarWallInfo().on, window.__v.oarWallInfo().sigs, window.__v.doorInfo().length, window.__v.scene.getObjectByName('Voiture').rotation.y]"; L = []
                for _ in range(8): L.append(await o.ev(S)); await o.pg.wait_for_timeout(400)
                await o.ev("(() => { for (const n of ['PorteNoeud', 'PorteFermee']) window.__v.scene.getObjectByName(n).visible = false; })()"); await o.pg.wait_for_timeout(1500); R[nom] = (L, await o.ev(S), list(o.errs)); await o.pg.close()
            sig = lambda x: json.dumps(x[1])
            L, z, e = R["plateau"]; rapport(L[0][0] and L[0][2] == 2 and L[0][3] != L[-1][3], "la lampe eclaire, la voiture tourne, deux portieres", (L[0], L[-1])); rapport(len({sig(x) for x in L}) == 1 and sig(z) == sig(L[0]), "voiture sur un plateau : ses portieres ne sont pas des murs", sorted({sig(x) for x in L})); rapport(not e, "aucune erreur", e)
            L, z, e = R["garee"]; rapport(sig(z) == sig(L[-1]), "voiture garee : pas davantage", (L[-1], z))
            L, z, e = R["maison"]; rapport(sig(z) != sig(L[-1]), "maison : sa porte arrete toujours la lumiere", (L[-1], z))
        finally:
            await br.close()
    print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


def pose(s):
    import functools, http.server, threading
    html(s / "reg.glb", "--no-sea", "-o", s / "index.html"); f = s / "index.html"; t = f.read_text(encoding="utf-8")
    if "window.__v = createViewer(" not in t: f.write_text(t.replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(portiere.Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{sv.server_address[1]}/index.html"


if __name__ == "__main__":
    asyncio.run(main())
