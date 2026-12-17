#!/usr/bin/env python3
"""Tests 1.15.238 : rotations continues des OAR (llTargetOmega, AngularVelocity).

Verifie :
1.  oar2glb.rotation_partie : vitesse angulaire lue dans le XML ; partie physique (drapeau Physics, ecrit avec ou sans virgule) ou en mouvement (Velocity)
    marquee rejet ; vitesse sous le seuil de la visionneuse ou nulle : None ;
2.  oar2glb.rotations_ecrire : extras.spin sur le noeud de la racine (axe d'OpenSim mis en glTF : X, Z, -Y) et sur le noeud d'une partie liee (axe du repere
    de la racine d'OpenSim, ramene dans le repere monde du noeud parent, racine tournee comme celles de convoar) ; vitesse gardee ; partie physique et partie
    sans noeud comptees ; marque asset.extras.spin ; rien d'ecrit sans rotation ;
3.  page (vraie page, Chromium) : le noeud tourne autour de son axe (repere du parent) a la bonne vitesse, son enfant avec lui (meme distance a l'axe) ;
    fusion des elements cochee : les objets qui tournent n'y entrent pas et tournent toujours, les objets fixes sont fusionnes ; visiteur a plus de 150 m :
    plus rien ne tourne ; aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique, region en tuiles, vrai OAR converti par convoar. Lancer : python tests/rotation_oar.py (apres python build.py)
"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb


def xml_partie(av=None, vel=None, flags="None"):
    s = "<SceneObjectPart><Flags>%s</Flags>" % flags
    if av is not None:
        s += "<AngularVelocity><X>%s</X><Y>%s</Y><Z>%s</Z></AngularVelocity>" % tuple(av)
    if vel is not None:
        s += "<Velocity><X>%s</X><Y>%s</Y><Z>%s</Z></Velocity>" % tuple(vel)
    return ET.fromstring(s + "</SceneObjectPart>")


def test_lecture():
    print("--- 1. lecture (rotation_partie)")
    r = oar2glb.rotation_partie
    rapport(r(xml_partie((0, 0, 0.1), flags="Scripted")) == {"w": [0, 0, 0.1]}, "AngularVelocity lue", r(xml_partie((0, 0, 0.1))))
    rapport(r(xml_partie((0, 0, 0.1), flags="Physics, Scripted")) == {"w": [0, 0, 0.1], "rejet": True}
            and r(xml_partie((0, 0, 0.1), flags="Scripted Physics")).get("rejet"), "partie physique : rejet (avec ou sans virgule)")
    rapport(r(xml_partie((0, 0, 0.1), vel=(0, 0, -3))).get("rejet") and not r(xml_partie((0, 0, 0.1), vel=(0, 0, 0.001))).get("rejet"),
            "partie en mouvement (Velocity 3 m/s) : rejet ; 1 mm/s : non")
    rapport(r(xml_partie((0, 0, 0.003))) is None and r(xml_partie((0, 0, 0))) is None and r(xml_partie()) is None,
            "vitesse sous le seuil de la visionneuse, nulle ou absente : rien")
    rapport(r(xml_partie((0, 0, 0.004))) is not None, "0,004 rad/s (au-dessus du seuil) : gardee")


def q_axe(axe, ang):
    s = math.sin(ang / 2)
    return [axe[0] * s, axe[1] * s, axe[2] * s, math.cos(ang / 2)]


def proche(a, b, e=1e-5):
    return all(abs(x - y) <= e for x, y in zip(a, b))


def test_ecriture():
    print("--- 2. ecriture (rotations_ecrire)")
    U = ["%08d-0000-0000-0000-000000000000" % k for k in range(5)]
    q_os = q_axe([0, 0, 1], math.pi / 2)                       # racine tournee de 90 degres autour de z (OpenSim)
    q_n = oar2glb.mat_trs(oar2glb.mat_mul(oar2glb.quat_mat(q_axe([1, 0, 0], -math.pi / 2)), oar2glb.quat_mat(q_os)))[1]   # noeud racine de convoar : Y en haut
    g = {"asset": {"version": "2.0"}, "nodes": [
        {"name": "Moulin " + U[0], "translation": [10, 30, -20], "rotation": q_n, "children": [1]},
        {"name": "Pale " + U[1], "translation": [0, 0, 1]},
        {"name": "Balle " + U[2], "translation": [50, 30, -50]}]}
    scan = {"groups": [
        {"parts": [{"uuid": U[0], "name": "Moulin", "mesh": None, "wpos": [10, 20, 30], "gpos": [10, 20, 30], "rot": q_os, "spin": {"w": [0, 0, 0.5]}},
                   {"uuid": U[1], "name": "Pale", "mesh": None, "wpos": [10, 21, 30], "gpos": [10, 20, 30], "rot": [0, 0, 0, 1], "spin": {"w": [2, 0, 0]}},
                   {"uuid": U[3], "name": "Absente", "mesh": None, "wpos": [90, 90, 30], "gpos": [10, 20, 30], "rot": [0, 0, 0, 1], "spin": {"w": [0, 0, 1]}}]},
        {"parts": [{"uuid": U[2], "name": "Balle", "mesh": None, "wpos": [50, 50, 30], "gpos": [50, 50, 30], "rot": [0, 0, 0, 1], "spin": {"w": [1, 0, 0], "rejet": True}}]}]}
    res = oar2glb.rotations_ecrire(g, scan)
    rapport(res == (2, 1, 1), "2 ecrites, 1 physique ecartee, 1 sans noeud", res)
    sr = g["nodes"][0].get("extras", {}).get("spin")
    rapport(sr is not None and proche(sr, [0, 0.5, 0]), "racine : axe z d'OpenSim = Y de glTF (parent = la scene), 0,5 rad/s", sr)
    sc = g["nodes"][1].get("extras", {}).get("spin")
    # attendu : axe x du repere de la racine (tournee de 90 deg autour de z) = y du monde d'OpenSim = -Z de glTF ; ramene dans le repere du noeud racine
    tree = oar2glb.Tree(g)
    mw = tree.world(0)
    monde = [sum(mw[c * 4 + k] * sc[c] for c in range(3)) for k in range(3)] if sc else None
    rapport(sc is not None and proche(monde, [0, 0, -2]) and abs(math.hypot(*sc) - 2) < 1e-5,
            "partie liee : axe x de la racine = -Z du monde glTF une fois remis dans le repere du parent, 2 rad/s", (sc, monde))
    rapport("spin" not in (g["nodes"][2].get("extras") or {}), "partie physique : rien sur son noeud")
    rapport(g["asset"]["extras"].get("spin") == 2, "marque asset.extras.spin = 2", g["asset"].get("extras"))
    g2 = {"asset": {"version": "2.0"}, "nodes": [{"name": "x " + U[0]}]}
    rapport(oar2glb.rotations_ecrire(g2, {"groups": [{"parts": [{"uuid": U[0], "name": "x", "mesh": None, "wpos": [0, 0, 0], "gpos": [0, 0, 0], "rot": None, "spin": None}]}]}) == (0, 0, 0)
            and "extras" not in g2["asset"], "aucune rotation : rien d'ecrit")


def glb(path):
    """sol, roue (tourne autour de Y a 1 rad/s) avec une pale enfant a 2 m, et deux cubes fixes du meme materiau (fusionnes)"""
    c = [(-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5), (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5)]
    sol = [(-250, 0, -250), (250, 0, -250), (250, 0, 250), (-250, 0, 250)]
    pos = struct.pack("<%df" % (3 * len(sol)), *[v for p in sol for v in p]) + struct.pack("<%df" % (3 * len(c)), *[v for p in c for v in p])
    i_sol = struct.pack("<6H", 0, 2, 1, 0, 3, 2)
    i_cube = struct.pack("<36H", 0, 1, 2, 0, 2, 3, 4, 6, 5, 4, 7, 6, 0, 4, 5, 0, 5, 1, 3, 2, 6, 3, 6, 7, 0, 3, 7, 0, 7, 4, 1, 5, 6, 1, 6, 2)
    blob = pos + i_sol + i_cube
    o1 = len(pos)
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 96},
                         {"buffer": 0, "byteOffset": o1, "byteLength": 12}, {"buffer": 0, "byteOffset": o1 + 12, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-250, 0, -250], "max": [250, 0, 250]},
                       {"bufferView": 1, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3},
                       {"bufferView": 2, "componentType": 5123, "count": 6, "type": "SCALAR"},
                       {"bufferView": 3, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.3, 0.3, 1]}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 2, "material": 0}]},
                    {"primitives": [{"attributes": {"POSITION": 1}, "indices": 3, "material": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"},
                   {"mesh": 1, "name": "Roue", "translation": [0, 3, 0], "extras": {"spin": [0, 1.0, 0]}, "children": [2]},
                   {"mesh": 1, "name": "Pale", "translation": [2, 0, 0]},
                   {"mesh": 1, "name": "Fixe", "translation": [8, 3, 0]},
                   {"mesh": 1, "name": "Fixe", "translation": [9, 3, 0]}],
         "scene": 0}
    g["scenes"] = [{"nodes": [0, 1, 3, 4]}]
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    blob += b"\0" * ((4 - len(blob) % 4) % 4)
    g["buffers"][0]["byteLength"] = len(blob)
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


ECH = """async () => {
  const find = n => { let r = null; window.__v.model.traverse(o => { if (!r && o.name === n) r = o; }); return r; };
  const out = [];
  for (let k = 0; k < 2; k++) {
    const s = window.__v.spinInfo(), p = find('Pale'), w = p ? p.getWorldPosition(p.position.clone()) : null, r = find('Roue');
    const rw = r ? r.getWorldPosition(r.position.clone()) : null;
    out.push({ s, pale: w ? w.toArray() : null, roue: rw ? rw.toArray() : null });
    if (!k) await new Promise(f => setTimeout(f, 500));
  }
  return out;
}"""


def angle_q(q1, q2):
    """angle (rad) et axe de la rotation d = q2 . q1^-1"""
    x1, y1, z1, w1 = q1
    ix, iy, iz, iw = -x1, -y1, -z1, w1
    x2, y2, z2, w2 = q2
    dx = w2 * ix + x2 * iw + y2 * iz - z2 * iy
    dy = w2 * iy - x2 * iz + y2 * iw + z2 * ix
    dz = w2 * iz + x2 * iy - y2 * ix + z2 * iw
    dw = w2 * iw - x2 * ix - y2 * iy - z2 * iz
    if dw < 0:
        dx, dy, dz, dw = -dx, -dy, -dz, -dw
    s = math.hypot(dx, dy, dz)
    return 2 * math.atan2(s, dw), ([dx / s, dy / s, dz / s] if s > 1e-9 else [0, 0, 0])


def verifier_tour(e, quoi):
    s1, s2 = e[0]["s"], e[1]["s"]
    ok_n = len(s1) == 1 and len(s2) == 1
    rapport(ok_n, quoi + " : un objet qui tourne", s1)
    if not ok_n:
        return
    da = (s2[0]["a"] - s1[0]["a"]) % (2 * math.pi)
    ang, axe = angle_q(s1[0]["q"], s2[0]["q"])
    rapport(da > 0.2 and abs(min(ang, 2 * math.pi - ang) - min(da, 2 * math.pi - da)) < 1e-3 and (ang < 1e-6 or proche(axe, [0, 1, 0], 1e-3)),
            quoi + " : le noeud a tourne de vitesse x temps, autour de Y (repere du parent)", (da, ang, axe))
    p1, p2, c = e[0]["pale"], e[1]["pale"], e[0]["roue"]
    d1, d2 = math.hypot(p1[0] - c[0], p1[2] - c[2]), math.hypot(p2[0] - c[0], p2[2] - c[2])
    rapport(abs(d1 - 2) < 1e-3 and abs(d2 - 2) < 1e-3 and abs(p1[1] - p2[1]) < 1e-4 and math.hypot(p1[0] - p2[0], p1[2] - p2[2]) > 0.2,
            quoi + " : la pale enfant tourne avec lui, a 2 m de l'axe, a la meme hauteur", (p1, p2, c))


async def test_page():
    from playwright.async_api import async_playwright
    print("--- 3. page")
    site = tmp / "site_rotation"; site.mkdir()
    glb(site / "rot.glb")
    (tmp / "zr.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 10, "yaw": 0.0}]), encoding="utf-8")
    out = site / "reg.html"
    html(site / "rot.glb", "-o", out, "--modular", "--zones", tmp / "zr.json", "--no-sea")
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await Onglet(br).ouvrir(f"http://127.0.0.1:{srv.server_address[1]}/reg.html", init=None, viewer=False, viewport={"width": 800, "height": 600})
            await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
            await o.ev("window.__v.setCfg({ mergeStatic: false })")
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 12], yaw: 0 })")
            await o.pg.wait_for_timeout(600)
            verifier_tour(await o.ev(ECH), "sans fusion")
            await o.ev("window.__v.setCfg({ mergeStatic: true })")
            await o.pg.wait_for_timeout(600)
            fus = await o.ev("""(() => { const n = []; window.__v.model.traverse(o => { if (o.isMesh && o.name.startsWith('merged_')) n.push(o.userData.mergedParts.length); }); return { n, st: window.__v.mergeStats() }; })()""")
            rapport(fus["n"] == [2] and fus["st"]["skipped"]["other"] == 2, "fusion : les deux cubes fixes fusionnes, ni la roue ni sa pale (meme materiau)", fus)
            verifier_tour(await o.ev(ECH), "avec fusion")
            await o.ev("window.__v.setCfg({ mergeStatic: false })")
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 200], yaw: 0 })")
            await o.pg.wait_for_timeout(600)
            e = await o.ev(ECH)
            rapport(e[0]["s"][0]["a"] == e[1]["s"][0]["a"] and e[0]["s"][0]["q"] == e[1]["s"][0]["q"], "visiteur a 188 m : plus rien ne tourne", e[0]["s"])
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close()
    srv.shutdown()


test_lecture()
test_ecriture()
asyncio.run(test_page())
sys.exit(1 if h37.bad else 0)
