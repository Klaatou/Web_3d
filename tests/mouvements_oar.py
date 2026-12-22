#!/usr/bin/env python3
"""Tests 1.15.269 : mouvements programmes des OAR (llSetKeyframedMotion, KeyframeMotion).

Verifie :
1.  oar2glb.kfm_decode : bloc .NET (vrai bloc d'un OAR) et bloc « KFM » version 1 (OpenSim recent) ; bloc tronque ou inconnu : illisible, sans erreur ;
2.  oar2glb.kfm_trajet : boucle, aller-retour (passe aller et passe retour), demi-tour en une etape, boucle d'un quart de tour repetee ; laisses immobiles : objet arrete,
    aller simple, boucle qui ne revient pas ;
3.  oar2glb.mouvements_ecrire : extras.kfm du noeud, verifie par le calcul (place et rotation du monde a chaque etape), racine sans noeud : chaque morceau, avec son pivot ;
4.  page (vraie page, Chromium) : place a l'instant voulu, enfant compris ; hors fusion ; objet qui se deplace traversable, objet qui se balance solide ; pris en main : il
    revient a sa base et s'arrete, pose : il repart de sa nouvelle place ; export de region : pose de base ; case decochee : pose du fichier ; region en tuiles.
Non teste : Windows, Edge, vraie carte graphique. Lancer : python tests/mouvements_oar.py (apres python build.py)
"""
import asyncio, base64, functools, http.server, json, math, os, struct, sys, threading, zlib
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb

NET = zlib.decompress(base64.b64decode(
    "eNrVVUtv00AQ9rZO6zR9qBJIcMuBG5HVwgH1EJU2qIDaqo9E5VEFs02Xyoof0e66KJx64C9w54iE+A3tif/Aq7wf5SWQeBUQMOPEpU3sQk0vbGRvdibzzezMNxOFKIryExbuuDpb4DUxUWFO3rT1ab"
    "Zguo4+wqnNLrq8nEnPMC5AlO3TB/R+vS+TznmW9DjLOsyTnFqZ9KQ3Z5mlUVYtuGXmZB3PsjpbAfQkgo4zSRcBghWqFSY2w/mfv4NLYLB6VIx6vsQcJnQwuYCycVeCPgUme2xDMG5Sy7zE5iddYaKi"
    "2zbmqGANx2lX0vqx5HHOHOnja7bhY4qUbZTr+KLNNmx3nsE2TyVN2gb3HMd0Fjptw5SM+zhoIMpmZcx1K0KF1QoPhLR3S1L0GVaSLj/cuq1m31bNlEfBiwNOUHlkZ2k5GByx7DdIvioks/Wca1ngD+"
    "PWj4MVN0v6mCnk+f7Z2Zj4mfQuc6pYHIgZymyxJUaiJi1aHYcyo+1OPR8DXoy43KYSrYmm4Zb4Dm0XXWVympwhZ+FLKpXC8/7L13InKuXcgdXsMPkGpmgeCG+eGxhOfAVBJDfUDUhySqmh+rDBWl9R"
    "ln/kioOJdUCJS6J2ANKCTtKCHurKS8plcGormGCXT+JWAJnVM+QseBblM8xyS6as1n4eoPhtoqoxu2FbpabF6T6/gl9C8k8+gwBr0JhS8qlBAcJlVK5Bvq72ANzHOtymeijkQ5OPoeFkF2iS3cie9z"
    "HqFHAY52f7IrU8ZhiKT0afkO8AMj61m0F9Gl9Jqv591K7/b8LgBdpwiNsiYQj419CMxRqSuvMhsHX8aFqyF9MDz/VRSFy3Uj+hUv2XKU7eQhmxi8mbZlodJa8byKgoS4MjqalD5FWToraQoX5wL8NY"
    "uhYmfBFE8Py3dqn+rJBnURE8/VMET8KcPQ4RtvfuXjofBZd5GNb0D6Ka/n5E0+Nl/KZfDbvMvZCmJ3frEXR0kDsRKdoAuB2GeitEmPoFWLeLbw=="))
ID = [0.0, 0.0, 0.0, 1.0]


def proche(a, b, e=1e-4):
    return len(a) == len(b) and all(abs(x - y) <= e for x, y in zip(a, b))


def memerot(a, b, e=1e-4):
    return abs(abs(sum(x * y for x, y in zip(a, b))) - 1) <= e


def qz(a):
    return [0.0, 0.0, math.sin(a / 2), math.cos(a / 2)]


def bloc_kfm(pos, rot, cles, mode, run, it):
    def cle(dp, dq, ms):
        return (bytes([(1 if dp else 0) | (2 if dq else 0)]) + (struct.pack("<3f", *dp) if dp else b"") + (struct.pack("<4f", *dq) if dq else b"")
                + struct.pack("<4f", *ID) + struct.pack("<ii", ms, ms) + struct.pack("<6f", *[0] * 6))
    return (b"KFM\x01" + struct.pack("<3f", *pos) + struct.pack("<3f", *pos) + struct.pack("<4f", *rot) + cle([0, 0, 0], ID, 1) + struct.pack("<i", 1) + cle([1, 1, 1], ID, 5)
            + struct.pack("<i", len(cles)) + b"".join(cle(*c) for c in cles) + struct.pack("<ii?ii", mode, 3, run, it, 0))


def mv(cles, mode=2, run=True, it=1, pos=(10, 20, 30), rot=ID):
    return {"serpos": list(pos), "pos": list(pos), "rot": list(rot), "cles": cles, "mode": mode, "run": run, "it": it}


def test_lecture():
    print("--- 1. lecture")
    d = oar2glb.kfm_decode(NET)
    rapport(d["mode"] == 2 and d["run"] is True and len(d["cles"]) == 2 and [c[2] for c in d["cles"]] == [4000, 4000] and proche(d["cles"][0][0], [0, 0, 2]) and memerot(d["cles"][0][1], [0, 0, 1, 0]),
            "bloc .NET d'un vrai OAR : boucle, 2 etapes de 4 s, montee de 2 m et demi-tour", d)
    b = bloc_kfm([1, 2, 3], qz(0.5), [([0, 0, 1], None, 500), (None, qz(1), 700)], 3, True, 4)
    d = oar2glb.kfm_decode(b)
    rapport(d["mode"] == 3 and d["it"] == 4 and d["pos"] == [1, 2, 3] and d["cles"][0][1] is None and d["cles"][1][0] is None and proche(d["cles"][1][1], qz(1)) and [c[2] for c in d["cles"]] == [500, 700],
            "bloc KFM version 1 (OpenSim recent) : etapes sans rotation ou sans deplacement", d)
    f = lambda o: oar2glb.mouvement_objet(ET.fromstring("<SceneObjectGroup><KeyframeMotion>%s</KeyframeMotion></SceneObjectGroup>" % base64.b64encode(o).decode()))
    rapport(f(NET)["run"] is True and all(f(x) == {"illisible": True} for x in (NET[:900], NET[:1], b[:60], b"KFM\x02" + b[4:], b"\xff" * 300)), "blocs tronques ou inconnus : illisibles, sans erreur")
    rapport(oar2glb.mouvement_objet(ET.fromstring("<SceneObjectGroup/>")) is None and f(b"") is None, "pas de mouvement : None")


def test_trajet():
    print("--- 2. trajet")
    t = oar2glb.kfm_trajet
    ha = [([0, 0, 2], None, 1000), ([0, 0, -2], None, 3000)]
    r = t(mv(ha))
    rapport([x[0] for x in r] == [0, 1000, 4000] and proche(r[1][1], [10, 20, 32]) and proche(r[2][1], [10, 20, 30]), "boucle : monte puis redescend", r)
    al = [([5, 0, 0], qz(1), 1000), ([0, 3, 0], None, 2000)]
    r1 = t(mv(al, mode=3, it=2))
    r2 = t(mv(al, mode=3, it=1, pos=(15, 23, 30), rot=qz(1)))
    att = [[10, 20, 30], [15, 20, 30], [15, 23, 30], [15, 20, 30], [10, 20, 30]]
    rapport([x[0] for x in r1] == [0, 1000, 3000, 5000, 6000] and all(proche(a[1], b) for a, b in zip(r1, att)) and memerot(r1[3][2], qz(1)) and memerot(r1[4][2], ID), "aller-retour : les memes etapes a l'envers", r1)
    rapport(all(proche(a[1], b[1]) and memerot(a[2], b[2]) for a, b in zip(r1, r2)), "aller-retour enregistre pendant la passe aller (place de fin gardee par OpenSim) : meme trajet", r2)
    r = t(mv([([0, 0, 2], [0, 0, 1, 0], 4000), ([0, 0, -2], [0, 0, 1, 0], 4000)]))
    rapport([x[0] for x in r] == [0, 2000, 4000, 6000, 8000] and memerot(r[1][2], qz(math.pi / 2)) and memerot(r[3][2], qz(3 * math.pi / 2)) and proche(r[1][1], [10, 20, 31]), "demi-tour : passe par le quart de tour, toujours dans le meme sens", r)
    r = t(mv([(None, qz(math.pi / 2), 500)]))
    rapport(len(r) == 5 and r[-1][0] == 2000 and memerot(r[-1][2], ID), "quart de tour en boucle : repete 4 fois", r)
    rapport([t(mv(ha, run=False)), t(mv(ha, mode=0)), t(mv(ha, mode=1)), t(mv([([1, 0, 0], None, 500)])), t(mv([])), t(mv([([0, 0, 0], None, 0)]))] == [None] * 6,
            "immobiles : arrete, aller simple, boucle qui s'en va, vide, duree nulle")


def monde(g, i, e, c):
    """place et rotation (matrice) du noeud i du GLB a l'etape c de son mouvement, comme la page les pose"""
    n = g["nodes"][i]
    p0, q0 = n["translation"], n.get("rotation", ID)
    piv = e.get("c", [0, 0, 0])
    v = [a + b - d for a, b, d in zip(piv, c[1:4], oar2glb.rot_vec(c[4:], piv))]
    return [a + b for a, b in zip(p0, oar2glb.rot_vec(q0, v))], oar2glb._qmul(q0, c[4:])


def test_ecriture():
    print("--- 3. ecriture")
    U = ["%08d-0000-0000-0000-000000000000" % k for k in range(4)]
    s = math.sqrt(0.5)
    y_haut = [-s, 0, 0, s]                                      # noeud racine de convoar : Y en haut
    q_os = qz(0.7)
    k = mv([([4, 0, 0], qz(0.6), 1000), ([-4, 0, 0], qz(-0.6), 1000)], rot=q_os)
    # pose du fichier : l'objet a ete enregistre au bout de la premiere etape
    gpos, rot = [14, 20, 30], oar2glb._qmul(q_os, qz(0.6))
    k["serpos"] = list(gpos)
    scan = {"groups": [{"parts": [{"uuid": U[0], "name": "Navette", "mesh": None, "wpos": gpos, "gpos": gpos, "rot": rot, "kfm": k},
                                  {"uuid": U[1], "name": "Aile", "mesh": None, "wpos": [14, 22, 30], "gpos": gpos, "rot": ID}]},
                       {"parts": [{"uuid": U[2], "name": "Arret", "mesh": None, "wpos": [50, 50, 30], "gpos": [50, 50, 30], "rot": ID, "kfm": dict(k, run=False)}]},
                       {"parts": [{"uuid": U[3], "name": "Abime", "mesh": None, "wpos": [60, 50, 30], "gpos": [60, 50, 30], "rot": ID, "kfm": {"illisible": True}}]}]}
    autres = [{"name": "Arret " + U[2], "translation": [50, 30, -50]}, {"name": "Abime " + U[3], "translation": [60, 30, -50]}]
    qn = oar2glb._qmul(y_haut, rot)
    g = {"asset": {"version": "2.0"}, "nodes": [{"name": "Navette " + U[0], "translation": [14, 30, -20], "rotation": qn, "children": [1]}, {"name": "Aile " + U[1], "translation": [0, 2, 0]}] + autres}
    res = oar2glb.mouvements_ecrire(g, scan)
    rapport(res == (1, 1, 1, 0) and g["asset"]["extras"]["kfm"] == 1, "1 ecrit, 1 arrete, 1 illisible", res)
    e = g["nodes"][0]["extras"]["kfm"]
    att = [([10, 30, -20], q_os), ([14, 30, -20], rot), ([10, 30, -20], q_os)]
    got = [monde(g, 0, e, c) for c in e["k"]]
    rapport(e["d"] == 2 and "c" not in e and "kfm" not in (g["nodes"][1].get("extras") or {}) and all(proche(a[0], b[0], 1e-3) and memerot(a[1], oar2glb._qmul(y_haut, b[1])) for a, b in zip(got, att)),
            "racine : bonne place et bonne orientation a chaque etape, repere du noeud", (e, got))
    # racine invisible retiree du GLB : l'aile seule, a 2 m du pivot
    aile = [14, 22, 30]
    g = {"asset": {"version": "2.0"}, "nodes": [{"name": "Aile " + U[1], "translation": [14, 30, -22], "rotation": y_haut}] + autres}
    res = oar2glb.mouvements_ecrire(g, scan)
    e = g["nodes"][0]["extras"]["kfm"]
    ok = "c" in e and abs(math.hypot(*e["c"]) - 2) < 1e-3
    for c, (p, q) in zip(e["k"], [([10, 20, 30], q_os), ([14, 20, 30], rot), ([10, 20, 30], q_os)]):
        d = oar2glb._qmul(q, oar2glb._qconj(rot))
        w = [a + b for a, b in zip(p, oar2glb.rot_vec(d, [a - b for a, b in zip(aile, gpos)]))]
        ok = ok and proche(monde(g, 0, e, c)[0], [w[0], w[2], -w[1]], 1e-3)
    rapport(res == (1, 1, 1, 0) and ok, "racine absente du GLB : le morceau restant tourne autour du pivot de l'objet", (res, e))
    rapport(oar2glb.mouvements_ecrire({"asset": {}, "nodes": []}, {"groups": [{"parts": [{"uuid": U[0], "name": "x"}]}]}) == (0, 0, 0, 0), "aucun mouvement : rien d'ecrit")


D = 6.0
NAV = {"d": D, "k": [[0, 0, 0, 0, 0, 0, 0, 1], [3, 12, 0, 0, 0, 1, 0, 0], [6, 0, 0, 0, 0, 0, 0, -1]]}
BAL = {"d": 2.0, "k": [[0, 0, 0, 0, 0, 0, 0, 1], [1, 0, 0, 0, 0, 0, math.sin(0.15), math.cos(0.15)], [2, 0, 0, 0, 0, 0, 0, 1]]}


def glb(path):
    c = [(-0.5, -0.5, -0.5), (0.5, -0.5, -0.5), (0.5, 0.5, -0.5), (-0.5, 0.5, -0.5), (-0.5, -0.5, 0.5), (0.5, -0.5, 0.5), (0.5, 0.5, 0.5), (-0.5, 0.5, 0.5)]
    sol = [(-60, 0, -60), (60, 0, -60), (60, 0, 60), (-60, 0, 60)]
    pos = struct.pack("<%df" % 12, *[v for p in sol for v in p]) + struct.pack("<%df" % 24, *[v for p in c for v in p])
    blob = pos + struct.pack("<6H", 0, 2, 1, 0, 3, 2) + struct.pack("<36H", 0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 6, 2, 3, 7, 6, 0, 7, 3, 0, 4, 7, 1, 2, 6, 1, 6, 5) + struct.pack("<36H", 2, 0, 1, 3, 0, 2, 5, 4, 6, 6, 4, 7, 1, 0, 5, 5, 0, 4, 6, 3, 2, 7, 3, 6, 7, 0, 3, 4, 0, 7, 2, 1, 6, 6, 1, 5)
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 96}, {"buffer": 0, "byteOffset": 144, "byteLength": 12}, {"buffer": 0, "byteOffset": 156, "byteLength": 72}, {"buffer": 0, "byteOffset": 228, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-60, 0, -60], "max": [60, 0, 60]}, {"bufferView": 1, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-0.5] * 3, "max": [0.5] * 3},
                       {"bufferView": 2, "componentType": 5123, "count": 6, "type": "SCALAR"}, {"bufferView": 3, "componentType": 5123, "count": 36, "type": "SCALAR"}, {"bufferView": 4, "componentType": 5123, "count": 36, "type": "SCALAR"}],
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}, {"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.3, 0.3, 1]}}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 2, "material": 0}]}, {"primitives": [{"attributes": {"POSITION": 1}, "indices": 3, "material": 1}]}, {"primitives": [{"attributes": {"POSITION": 1}, "indices": 4, "material": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}, {"mesh": 1, "name": "Navette", "translation": [-6, 1, -4], "scale": [1, 2, 1], "extras": {"kfm": NAV}, "children": [2]},
                   {"mesh": 1, "name": "Aile", "translation": [2, 0, 0]}, {"mesh": 1, "name": "Pompe", "translation": [4, 0.5, 2], "extras": {"kfm": BAL}},
                   {"mesh": 1, "name": "Fixe", "translation": [18, 0.5, 0]}, {"mesh": 1, "name": "Fixe", "translation": [19.5, 0.5, 0]},
                   {"mesh": 1, "name": "Tete", "translation": [-30, 6, 0], "extras": {"kfm": BAL}, "children": [7]}, {"mesh": 2, "name": "Tige", "translation": [0, -3, 0], "scale": [0.1, 5.8, 0.1]}],
         "scenes": [{"nodes": [0, 1, 3, 4, 5, 6]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


INFO = "Object.fromEntries(window.__v.kfmInfo().map(e => [e.name, e]))"
HORL = "(t => { window.__T = t; if (!window.__D0) { window.__D0 = Date.now; Date.now = () => window.__T === null ? window.__D0() : window.__T; } })"      # horloge du monde figee a t ms (null : heure normale)


async def a_l_instant(o, t):
    await o.ev(HORL + f"({t})")
    await o.pg.wait_for_timeout(400)
    return await o.ev(INFO)


async def test_page():
    from playwright.async_api import async_playwright
    print("--- 4. page")
    site = tmp / "site_mouvements"; site.mkdir(); glb(site / "reg.glb")
    (tmp / "zk.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 10, "yaw": 0.0}]), encoding="utf-8")
    a = "const viewer = createViewer("

    def ouvre(out):
        t = out.read_text(encoding="utf-8"); assert a in t
        out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    html(site / "reg.glb", "-o", site / "reg.html", "--modular", "--zones", tmp / "zk.json", "--no-sea"); ouvre(site / "reg.html")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            async def page(nom):
                o = await Onglet(br).ouvrir(base + nom, init="window.__CREATOR__ = true", viewer=False, viewport={"width": 1100, "height": 750})
                await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
                return o
            o = await page("reg.html")
            sol = await o.ev("(() => { const s = window.__v.model.getObjectByName('sol'); return s.getWorldPosition(s.position.clone()).toArray(); })()")
            va = lambda x, z, yaw=0: o.ev(f"window.__v.walkStop(); window.__v.walkStart({{ pos: [{sol[0] + x}, {sol[1] + 0.05}, {sol[2] + z}], yaw: {yaw} }})")
            await va(0, 12)
            for ms, dx, ang in ((0, 0, 0), (1500, 6, math.pi / 2), (3000, 12, math.pi), (4500, 6, 3 * math.pi / 2)):
                i = (await a_l_instant(o, 6000000 + ms))["Navette"]
                rapport(proche([i["p"][k] - i["bp"][k] for k in range(3)], [dx, 0, 0], 0.01) and memerot(i["q"], [0, math.sin(ang / 2), 0, math.cos(ang / 2)], 1e-3), f"a {ms / 1000} s : {dx} m plus loin, tournee de {round(math.degrees(ang))} degres", i)
            ai = await o.ev("(() => { const m = window.__v.model, a = m.getObjectByName('Aile'), n = m.getObjectByName('Navette'); const w = a.getWorldPosition(a.position.clone()), v = n.getWorldPosition(n.position.clone()); return [w.x - v.x, w.y - v.y, w.z - v.z]; })()")
            rapport(proche(ai, [0, 0, 2], 0.01), "l'enfant suit (a 2 m, tourne avec elle)", ai)
            i = await a_l_instant(o, 6001000)
            rapport(i["Navette"]["loin"] and not i["Pompe"]["loin"] and memerot(i["Pompe"]["q"], [0, 0, math.sin(0.15), math.cos(0.15)], 1e-4), "la pompe se balance sur place", i["Pompe"])
            await o.ev("window.__v.setCfg({ mergeStatic: true })"); await o.pg.wait_for_timeout(500)
            fus = await o.ev("(() => { const n = []; window.__v.model.traverse(q => { if (q.isMesh && q.name.startsWith('merged_')) n.push(q.userData.mergedParts.length); }); return { n, st: window.__v.mergeStats() }; })()")
            rapport(fus["n"] == [2], "fusion : les deux cubes fixes seulement", fus)
            await o.ev("window.__v.setCfg({ mergeStatic: false })")

            async def avance(x, z):
                await va(x, z)
                await o.pg.keyboard.down("ArrowUp"); await o.pg.wait_for_timeout(2500); await o.pg.keyboard.up("ArrowUp")
                return (await o.ev("window.__v.getWalk().pos"))[2] - sol[2]
            await a_l_instant(o, 6003000)                        # la navette est a 12 m de son depart
            z1, z2 = await avance(-6, -1.5), await avance(4, 4.5)
            rapport(z1 < -4.6, "objet qui se deplace : pas de mur invisible a sa place de depart", z1)
            rapport(z2 > 2.4, "objet qui se balance : solide", z2)
            # 1.15.270 : tige de 10 cm sous une tete a 6 m, inclinee de 0,3 rad a 1 s : a hauteur d'avatar elle est a 1,6 m de sa place de repos
            await a_l_instant(o, 6001000); dx = (6 - 0.95) * math.tan(0.3)
            z3, z4, z5 = await avance(-30 + dx, 2.5), max([await avance(-30 + dx + e, 2.5) for e in (-0.2, -0.12, 0.1)], key=lambda v: -v), await avance(-30, 2.5)
            rapport(z3 > 0.2 and z4 > 0.2, "tige qui se balance (faces a l'envers, comme convoar en ecrit) : solide la ou on la voit, meme prise 10, 12 ou 20 cm a cote", (z3, z4))
            rapport(z5 < -2, "et plus rien a sa place de repos", z5)
            await a_l_instant(o, 6000000); z6 = await avance(-30, 2.5)
            rapport(z6 > 0.2, "revenue au repos : solide au repos", z6)
            await a_l_instant(o, 6003000)
            z7 = await avance(6, -1.5)
            await o.ev("window.__v.model.getObjectByName('Navette').userData.solid = true; window.__v.refreshCollision()"); z8 = await avance(6, -1.5)
            rapport(z7 < -4.6 and z8 > -3.6, "navette : traversable, puis solide la ou elle se trouve apres Rendre solide", (z7, z8))
            await o.ev("window.__v.model.getObjectByName('Navette').userData.solid = false; window.__v.refreshCollision()")
            # prise en main
            await o.ev(HORL + "(null)")
            await o.ev("window.__v.teleportTo([%f, %f, %f], 0)" % (sol[0] + 4, sol[1], sol[2] + 6.5)); await o.pg.wait_for_timeout(700)
            x, y = await o.ev("(() => { const v = window.__v; v.camera.updateMatrixWorld(true); const n = v.model.getObjectByName('Pompe'), w = n.getWorldPosition(n.position.clone()).project(v.camera), r = v.renderer.domElement.getBoundingClientRect(); return [r.left + (w.x + 1) / 2 * r.width, r.top + (1 - w.y) / 2 * r.height]; })()")
            await o.pg.mouse.move(x, y); await o.pg.mouse.click(x, y); await o.pg.wait_for_timeout(500)
            await o.ev("document.querySelector(\"#nameTag button[data-act='take']\").click()"); await o.pg.wait_for_timeout(500)
            i0 = (await a_l_instant(o, 6000500))["Pompe"]; i1 = (await a_l_instant(o, 6001000))["Pompe"]
            tenu = await o.ev("window.__v.carrying")
            rapport(tenu == "Pompe" and i0["q"] == i1["q"] and memerot(i1["q"], ID, 1e-6), "prise en main : revenue a sa base, elle ne bouge plus seule", (tenu, i0, i1))
            await o.ev(HORL + "(null)")
            for _ in range(3):
                await o.ev("window.__v.moveStep(1, 0, 0)")
            await o.pg.wait_for_timeout(300)
            await o.pg.keyboard.press("KeyU"); await o.pg.wait_for_timeout(500)
            i2 = (await a_l_instant(o, 6001000))["Pompe"]
            dep = math.dist(i2["bp"], i["Pompe"]["bp"])
            rapport(0.2 < dep < 0.5 and memerot(i2["q"], [0, 0, math.sin(0.15), math.cos(0.15)], 1e-3) and proche(i2["p"], i2["bp"], 1e-3), "posee 30 cm plus loin : le mouvement reprend a la nouvelle place", (dep, i2))
            raw = await o.ev("(async () => { const r = await window.__v.pickExportFull(); return r && r.data ? Array.from(new Uint8Array(r.data)) : r; })()")
            if isinstance(raw, list):
                raw = bytes(raw); j = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]]); n = {x["name"]: x for x in j["nodes"]}
                rapport(proche(n["Navette"]["translation"], [-6, 1, -4], 1e-3) and memerot(n["Pompe"].get("rotation", ID), ID, 1e-4) and abs(math.dist(n["Pompe"]["translation"], [4, 0.5, 2]) - dep) < 1e-3 and n["Pompe"]["extras"]["kfm"] == BAL,
                        "export de region : poses de base (pas celles de l'instant), mouvement garde", (n["Navette"], n["Pompe"]))
            else:
                rapport(False, "export de region", raw)
            await o.ev("document.getElementById('optsBtn').click()")
            rapport(await o.ev("(() => { const e = document.getElementById('optOarKfm'); return e.checked && !e.closest('label').hidden && !document.getElementById('oarFx').hidden; })()"), "case « Mouvements programmes » visible et cochee")
            await o.ev("document.getElementById('optOarKfm').click()"); i = await a_l_instant(o, 6001500)
            rapport(i["Navette"]["p"] == i["Navette"]["bp"] and i["Navette"]["q"] == i["Navette"]["bq"], "decochee : pose du fichier, immobile", i["Navette"])
            await o.ev("document.getElementById('optOarKfm').click()"); i = await a_l_instant(o, 6001500)
            rapport(i["Navette"]["p"] != i["Navette"]["bp"], "recochee : elle repart")
            rapport(not o.errs, "aucune erreur de page", o.errs)
            print("--- 5. tuiles")
            (site / "t").mkdir(); (site / "t" / "reg.glb").write_bytes((site / "reg.glb").read_bytes())
            run(ROOT / "tools" / "glb2tiles.py", site / "t" / "reg.glb", "--force", "--nopause")
            run(DIST / "glb2html.py", "-o", site / "tu.html", "--modular", "--tiles", site / "t" / "reg.tiles.json", "--no-sea", *vend); ouvre(site / "tu.html")
            o = await page("tu.html")
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 2, 12], yaw: 0 })")
            try:
                await o.pg.wait_for_function("window.__v.kfmInfo().length === 3", timeout=30000)
            except Exception:
                pass
            i = await a_l_instant(o, 6003000)
            rapport(sorted(i) == ["Navette", "Pompe", "Tete"] and proche([i["Navette"]["p"][k] - i["Navette"]["bp"][k] for k in range(3)], [12, 0, 0], 0.01), "region en tuiles : meme mouvement", i)
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close()
    srv.shutdown()


test_lecture()
test_trajet()
test_ecriture()
asyncio.run(test_page())
sys.exit(1 if h37.bad else 0)
