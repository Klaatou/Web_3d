#!/usr/bin/env python3
"""Test 1.15.300 : oars2site.py --html-arg=--update recale les zones posees a la main quand le nouveau modele change le repere de la page.

La page centre une region en un seul GLB sur la moyenne de ses morceaux (setModel de core.js), et pas une region en tuiles. Region synthetique convertie, zones ajoutees a la main,
puis reconvertie avec un modele qui a des morceaux en plus (GLB deja fait : --reuse-glb, ni convoar ni OAR lu) : ecart attendu calcule a part ; passage en tuiles puis retour ;
region tournee d'un quart de tour ; meme modele : rien ne bouge ; modele tout autre : rien ne bouge, avertissement ; zone de la conversion (cle oar) laissee ; copies .bak.
Verifie dans Chromium : la zone reste sur le meme morceau du modele. Prerequis : python build.py, playwright. Lancer : python tests/recalage_zones.py
"""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

VEND = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
oars, site = tmp / "oars", tmp / "site"
oars.mkdir(); site.mkdir()
(oars / "Reg.oar").write_bytes(b"pas lu avec --reuse-glb")
A = [("Tour", 10, 21, -40), ("Pont", 60, 22, -80), ("Phare", 120, 25, -200), ("Quai", 30, 20.5, -100)]
B = A + [("Neuf%d" % i, 200 + i, 60, -20) for i in range(4)]
AUTRE = [("X%d" % i, 5 * i, 21, -7 * i) for i in range(5)]


def modele(objets):
    """un cube plat par objet, chacun un noeud nomme"""
    sol_glb(tmp / "un.glb", 3.0)
    d = (tmp / "un.glb").read_bytes(); n = struct.unpack_from("<I", d, 12)[0]
    g = json.loads(d[20:20 + n]); g["nodes"] = [{"mesh": 0, "name": o[0], "translation": list(o[1:])} for o in objets]; g["scenes"][0]["nodes"] = list(range(len(objets)))
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4); reste = d[20 + n:]
    (oars / "Reg.glb").write_bytes(d[:8] + struct.pack("<I", 20 + len(js) + len(reste)) + struct.pack("<I", len(js)) + d[16:20] + js + reste)
    return [sum(o[1 + k] for o in objets) / len(objets) for k in range(3)]


def lancer(*plus):
    r = subprocess.run([sys.executable, str(DIST / "oars2site.py"), str(oars), str(site), "--reuse-glb", "--force", "--no-compress", "--lang", "fr", *VEND, *plus],
                       capture_output=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8"))
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
    return r


def lire(ext):
    return json.loads((site / "Reg" / ("Reg" + ext)).read_text(encoding="utf-8"))


def ecrire(ext, o):
    (site / "Reg" / ("Reg" + ext)).write_text(json.dumps(o, indent=1), encoding="utf-8")


def place(objet, centre):          # position dans la page d'un objet du modele
    return [objet[1 + k] - centre[k] + (15 if k == 1 else 0) for k in range(3)]


def pres(a, b):
    return all(abs(x - y) < 0.01 for x, y in zip(a, b))


xyz = lambda z: [z["x"], z["y"], z["z"]]
MAJ = "--html-arg=--update"

print("--- 1. premiere conversion, zones posees a la main")
ca = modele(A)
rapport(lancer("--split", "never").returncode == 0, "conversion")
p = place(A[2], ca)
Z = [{"id": "phare", "arrival": True, "x": p[0], "y": p[1], "z": p[2]}, {"id": "projo", "light": True, "pos": list(p), "aim": list(p), "sweep": [list(p), [0, 0, 0]]},
     {"id": "son", "music": "sons/a", "x": 1, "y": 2, "z": 3, "oar": [120, 25, -200], "ambient": True}]
ecrire(".zones.json", Z)
cfg = lire(".config.json"); cfg.update(target=list(p), seaY=10.0); ecrire(".config.json", cfg)

print("--- 2. meme modele, puis modele avec des morceaux en plus")
r = lancer("--split", "never", MAJ)
rapport(r.returncode == 0 and xyz(lire(".zones.json")[0]) == p and "recal" not in r.stdout, "meme modele : rien ne bouge", r.stdout[-400:])
cb = modele(B); r = lancer("--split", "never", MAJ); q = place(B[2], cb); z = lire(".zones.json"); c = lire(".config.json")
rapport(not pres(p, q) and pres(xyz(z[0]), q) and "2 recalée(s)" in r.stdout, "morceaux en plus : l'arrivee suit le phare, message", (xyz(z[0]), q, r.stdout[-400:]))
rapport(pres(z[1]["pos"], q) and pres(z[1]["aim"], q) and pres(z[1]["sweep"][0], q), "projecteur : place, point vise et balayage suivent", z[1])
rapport(xyz(z[2]) == [1, 2, 3] and z[2]["oar"] == [120, 25, -200], "zone de la conversion (cle oar) laissee : la page la place", z[2])
rapport(pres(c["target"], q) and abs(c["seaY"] - (10 + q[1] - p[1])) < 0.01, "vue de depart et mer suivent", (c["target"], c["seaY"]))
rapport(xyz(json.loads((site / "Reg" / "Reg.zones.json.bak").read_text(encoding="utf-8"))[0]) == p, "anciennes zones gardees en .bak")
r = lancer("--split", "never", MAJ)
rapport(pres(xyz(lire(".zones.json")[0]), q), "relance : pas de second decalage")

print("--- 3. passage en tuiles, puis retour")
r = lancer("--split", "always", MAJ)
rapport((site / "Reg" / "Reg.tiles.json").exists() and pres(xyz(lire(".zones.json")[0]), B[2][1:]), "en tuiles : repere d'origine", (xyz(lire(".zones.json")[0]), r.stdout[-300:]))
r = lancer("--split", "always", MAJ)
rapport(pres(xyz(lire(".zones.json")[0]), B[2][1:]), "tuiles vers tuiles : rien ne bouge")
r = lancer("--split", "never", MAJ)
rapport(pres(xyz(lire(".zones.json")[0]), q), "retour a un seul GLB : zones recentrees")


async def page():
    """la zone est-elle sur le phare, dans la vraie page ?"""
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await pw.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        http, port = serveur(site)
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{port}/index.html?region=Reg/Reg", locale="fr-FR")
            return await o.ev("""(() => { const v = window.__viewer, z = v.getZones().find(z => z.id === 'phare'), i = v.meshInfo('Phare'); return [Math.abs(i.center[0] - z.x), Math.abs(i.center[1] - z.y), Math.abs(i.center[2] - z.z)]; })()""")
        finally:
            http.kill(); await br.close()

print("--- 4. dans la page, et region tournee d'un quart de tour")
d = asyncio.run(page()); rapport(max(d) < 0.02, "Chromium : l'arrivee est sur le phare", d)
rapport(lancer("--split", "never", MAJ, "--html-arg=--rotate", "--html-arg=90").returncode == 0, "rotation de 90 degres ecrite")
rapport(lire(".config.json").get("rotate") == 90, "config : rotate 90")
v = [q[2], q[1], -q[0]]            # la zone, reposee a la main sur le phare dans la region tournee
z = lire(".zones.json"); z[0].update(x=v[0], y=v[1], z=v[2]); ecrire(".zones.json", z)
d = asyncio.run(page()); rapport(max(d) < 0.02, "region tournee : l'arrivee est sur le phare", d)
modele(A); lancer("--split", "never", MAJ); d = asyncio.run(page()); rapport(max(d) < 0.02, "region tournee, autre modele : l'arrivee suit le phare", d)

print("--- 5. modele tout autre")
av = xyz(lire(".zones.json")[0]); modele(AUTRE); r = lancer("--split", "never", MAJ)
rapport(r.returncode == 0 and xyz(lire(".zones.json")[0]) == av and "ATTENTION" in r.stdout, "modele tout autre : zones laissees, avertissement", r.stdout[-400:])
print("\nRÉSULTAT : " + ("tout est passé" if not h37.resultat() else f"{h37.resultat()} échec(s)"))
sys.exit(1 if h37.resultat() else 0)
