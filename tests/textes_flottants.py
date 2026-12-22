#!/usr/bin/env python3
"""Tests 1.15.263 : textes flottants des OAR (llSetText).

Verifie :
1.  oar2glb.texte_partie : texte et couleur lus, plusieurs lignes gardees, caracteres de controle retires, texte vide : None ; textes_places + textes_ecrire :
    extras.texts sur le noeud ; prim invisible retiree : le texte passe sur la racine, a la bonne place ; objet entierement invisible : asset.extras.texts ;
    texte transparent laisse de cote ; aucun noeud ajoute ;
2.  page (Chromium) : a 3 m le texte est affiche, 0,6 x la hauteur de la prim au-dessus de son centre ; il s'efface entre 8 et 12 m ; taille fixe a l'ecran ;
    objet efface : son texte part, restaure : il revient ; case « Textes flottants » ; le rendu leger la laisse cochee ; textes des prims invisibles a leur place ;
3.  region en tuiles : memes textes, une seule fois, celui de l'objet invisible lu dans X.tiles.json ; aucune erreur de page.
Non teste : Windows, Edge, vrai OAR converti par convoar. Lancer : python tests/textes_flottants.py (apres python build.py)
"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb

R2 = math.sqrt(0.5)
U = ["%08d-0000-0000-0000-000000000000" % k for k in range(6)]


def partie(t=None, c=None):
    s = "<SceneObjectPart>" + ("" if c is None else "<Color><R>%s</R><G>%s</G><B>%s</B><A>%s</A></Color>" % c) + ("" if t is None else "<Text>%s</Text>" % t)
    return ET.fromstring(s + "</SceneObjectPart>")


def region():
    """GLB comme celui de convoar (racines tournees : Z vers le haut) et releve de l'OAR ; positions OpenSim ; Socle porte Panneau (invisible, 1 m plus haut)"""
    v = [(x / 2, y / 2, z / 2) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]; F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    pb = b"".join(struct.pack("<3f", *q) for q in v); ib = struct.pack("<36H", *[i for f in F for i in (f[0], f[1], f[2], f[0], f[2], f[3])]); sol = b"".join(struct.pack("<3f", *q) for q in [(0, 0, 0), (60, 0, 0), (60, 0, -60), (0, 0, -60)])
    blob = pb + ib + sol + struct.pack("<6H", 0, 1, 2, 0, 2, 3)
    q = [-R2, 0, 0, R2]; N = lambda nom, u, x, y, z, **k: {"name": nom + " " + u, "mesh": 0, "translation": [x, z, -y], "rotation": q, **k}
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}, {"buffer": 0, "byteOffset": 168, "byteLength": 48}, {"buffer": 0, "byteOffset": 216, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-.5] * 3, "max": [.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"},
                       {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC3", "min": [0, 0, -60], "max": [60, 0, 0]}, {"bufferView": 3, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "materials": [{"name": "m", "doubleSided": True}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}, {"primitives": [{"attributes": {"POSITION": 2}, "indices": 3, "material": 0}]}],
         "nodes": [N("Enseigne", U[0], 10, 30, 0.5), N("Socle", U[1], 30, 30, 0.5, children=[2]), {"name": "Panneau " + U[2], "mesh": 0, "translation": [0, 0, 1]}, N("Esprit", U[3], 50, 30, 0.5), N("Muet", U[4], 20, 50, 0.5), {"name": "Sol", "mesh": 1}],
         "scenes": [{"nodes": [0, 1, 3, 4, 5]}], "scene": 0}
    T = lambda t, a=255: {"t": t, "c": [255, 200, 0, a]}
    P = lambda k, nom, x, y, z, tx: {"uuid": U[k], "name": nom, "mesh": None, "wpos": [x, y, z], "gpos": [x, y, z], "scale": [1, 1, 1], "text": tx}
    scan = {"groups": [{"parts": [P(0, "Enseigne", 10, 30, 0.5, T("Bienvenue\nau port"))]}, {"parts": [P(1, "Socle", 30, 30, 0.5, None), P(2, "Panneau", 30, 30, 1.5, T("Cloche"))]},
                       {"parts": [P(3, "Esprit", 50, 30, 0.5, T("Esprit"))]}, {"parts": [P(4, "Muet", 20, 50, 0.5, T("Secret", 0))]}]}
    return g, blob, scan


def test_oar():
    print("--- 1. conversion")
    f = oar2glb.texte_partie
    rapport(f(partie("Bonjour\nici", (255, 127, 0, 128))) == {"t": "Bonjour\nici", "c": [255, 127, 0, 128]}, "texte et couleur lus, lignes gardees")
    rapport(f(partie()) is None and f(partie("")) is None and f(partie(" \n ")) is None, "absent, vide ou blanc : None")
    rapport(f(partie("a\tb", ("x", 1, 2, 999))) == {"t": "ab", "c": [0, 1, 2, 255]}, "caractere de controle retire, couleur illisible ou hors bornes", f(partie("a\tb", ("x", 1, 2, 999))))
    g, blob, scan = region(); n0 = len(g["nodes"]); pl = oar2glb.textes_places(g, scan)
    for i in (2, 3): oar2glb.remove_node(g, i)      # ce que fait repair avec une prim invisible
    r = oar2glb.textes_ecrire(g, scan, pl, (60, 60), 600); ex = lambda i: (g["nodes"][i].get("extras") or {}).get("texts")
    rapport(r == (3, 2, 1), "3 textes ecrits, dont 2 de prims invisibles ; 1 transparent laisse", r)
    rapport(ex(0) == [{"t": "Bienvenue\nau port", "c": [255, 200, 0, 255], "h": 0.6, "r": 0.866}], "Enseigne : sur son noeud, sans decalage", ex(0))
    rapport(ex(1) and ex(1)[0]["t"] == "Cloche" and all(abs(a - b) < 1e-3 for a, b in zip(ex(1)[0]["p"], [0, 0, 1])), "Panneau invisible : sur le socle, 1 m plus haut dans son repere", ex(1))
    li = g["asset"]["extras"].get("texts"); rapport(li and [e["t"] for e in li] == ["Esprit"] and li[0]["p"] == [50, 0.5, -30], "objet entierement invisible : asset.extras.texts", li)
    rapport(len(g["nodes"]) == n0 and ex(4) is None, "aucun noeud ajoute, rien pour le texte transparent")
    g2, _, s2 = region(); [p.update(text=None) for gr in s2["groups"] for p in gr["parts"]]; rapport(oar2glb.textes_ecrire(g2, s2, oar2glb.textes_places(g2, s2), (60, 60), 600) == (0, 0, 0) and "extras" not in g2["asset"], "sans texte : rien d'ecrit")
    return g, blob


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


INFO = "Object.fromEntries(window.__v.textInfo().filter(e => e.on).map(e => [e.t.split('\\n')[0], e]))"


async def main(g, blob):
    from playwright.async_api import async_playwright
    site = tmp / "site_textes"; (site / "t").mkdir(parents=True); js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    raw = struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob
    (site / "reg.glb").write_bytes(raw); (site / "t" / "reg.glb").write_bytes(raw)
    run(ROOT / "tools" / "glb2tiles.py", site / "t" / "reg.glb", "--force", "--nopause")
    html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--no-sea"); html("-o", site / "tu.html", "--modular", "--no-sea", "--tiles", site / "t" / "reg.tiles.json")
    for f in ("reg.html", "tu.html"):
        t = (site / f).read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert a in t; (site / f).write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for tuiles in (False, True):
                print("--- 3. tuiles" if tuiles else "--- 2. page")
                o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/" + ("tu.html" if tuiles else "reg.html"), init=None, viewer=False, viewport={"width": 1000, "height": 700})
                await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)

                async def voir(x, y, z, d):      # camera (vue globale) a d metres au sud du point (repere du GLB)
                    if tuiles: s = [0, 0, 0]
                    else: s = await o.ev("window.__v.model.position.toArray()")
                    c = [x + s[0], z + s[1], -y + s[2]]
                    for _ in range(3):
                        await o.ev("([c, d]) => { const v = window.__v; v.controls.target.set(c[0], c[1], c[2]); v.camera.position.set(c[0], c[1], c[2] + d); v.controls.update(); }", [c, d]); await o.pg.wait_for_timeout(500)
                    return c, await o.ev(INFO)
                await voir(10, 30, 1.1, 6); await o.pg.wait_for_timeout(1500 if tuiles else 100)
                c, i = await voir(10, 30, 1.1, 5)
                rapport(list(i) == ["Bienvenue"] and math.dist(i["Bienvenue"]["pos"], c) < 0.02 and i["Bienvenue"]["a"] > 0.99, "Enseigne a 5 m : affichee, 0,6 m au-dessus du centre", (c, i))
                px = i["Bienvenue"]["px"] if i else None
                _, i = await voir(10, 30, 1.1, 11); rapport(i and 0.3 < i["Bienvenue"]["a"] < 0.7 and i["Bienvenue"]["px"] == px, "a 11 m : a demi effacee, meme taille a l'ecran", i)
                _, i = await voir(10, 30, 1.1, 14); rapport(not i, "a 14 m : plus rien", i)
                for nom, x, h in (("Cloche", 30, 2.1), ("Esprit", 50, 1.1)):
                    c, i = await voir(x, 30, h, 5); rapport(nom in i and math.dist(i[nom]["pos"], c) < 0.02, nom + " (prim invisible) : a sa place", (c, i))
                _, i = await voir(20, 50, 1.1, 5); rapport(not i, "texte transparent : rien", i)
                n = await o.ev("window.__v.scene.children.filter(q => q.userData.floatText).length"); await voir(10, 30, 1.1, 5)
                rapport(await o.ev("window.__v.scene.children.filter(q => q.userData.floatText).length") == 1 and n == 0, "un seul texte dans la scene", n)
                if not tuiles:
                    await o.ev("window.__v.scene.getObjectByName('Enseigne_%s').visible = false" % U[0]); _, i = await voir(10, 30, 1.1, 5); rapport(not i, "objet cache (efface) : son texte part", i)
                    await o.ev("window.__v.scene.getObjectByName('Enseigne_%s').visible = true" % U[0]); _, i = await voir(10, 30, 1.1, 5); rapport("Bienvenue" in i, "objet restaure : son texte revient", i)
                    await o.ev("document.getElementById('optsBtn').click()"); B = "document.getElementById('optOarText')"
                    rapport(await o.ev(f"{B}.checked && !{B}.closest('label').hidden"), "case « Textes flottants » visible et cochee")
                    await o.ev("document.getElementById('lightOn').click()"); rapport(await o.ev(B + ".checked"), "le rendu leger la laisse cochee"); await o.ev("document.getElementById('lightOn').click()")
                    await o.ev(B + ".click()"); _, i = await voir(10, 30, 1.1, 5); rapport(not i, "decochee : aucun texte", i)
                    await o.ev(B + ".click()"); _, i = await voir(10, 30, 1.1, 5); rapport("Bienvenue" in i, "recochee : il revient", i)
                rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close()
    srv.shutdown()


asyncio.run(main(*test_oar()))
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
