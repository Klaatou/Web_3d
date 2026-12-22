#!/usr/bin/env python3
"""Tests 1.15.261 : prims souples des OAR pliees par la page (extras.flexi, ecrit par oar2glb 1.15.259).

Verifie, dans la vraie page (Chromium) :
1.  une prim souple sans vent, posee a l'horizontale, pend ; son bout est au meme endroit que celui calcule par un portage en Python du code de la visionneuse
    (llflexibleobject.cpp) ; elle s'endort ensuite ; dressee, elle reste droite ; gravite negative : elle monte ; force propre : elle penche de ce cote ;
2.  une prim qui a du vent bouge sans arret ; elle est redecoupee en 8 tranches, longueur gardee ; plusieurs matieres : toutes les faces plient ensemble ; une
    partie liee ordinaire rangee sous elle garde sa forme ;
3.  Exporter sur une prim pliee : le fichier contient la prim droite ; case « Prims souples » : visible, decochee : geometrie du fichier, plus rien ne bouge,
    recochee : elle plie de nouveau ; visiteur a plus de 60 m : aucune prim redecoupee ;
4.  region en tuiles : les prims souples plient aussi ; aucune erreur de page.
Non teste : Windows, Edge, vraie carte graphique, vrai OAR converti par convoar. Lancer : python tests/souples_page.py (apres python build.py)
"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

COINS = [(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
FACES = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
FX = lambda **k: {"flexi": {"s": 3, "t": 1.0, "d": 2.0, "g": 0.3, "w": 0.0, "f": [0, 0, 0], **k}, "phantom": True}
R2 = math.sqrt(0.5)
# nom, position, rotation, extras, matieres ; prim de 0,4 x 0,04 x 1 m, axe Z local ; Mat : Z local vers le haut
OBJ = [("Fougere", (-4, 3, 0), None, FX(s=2), 1), ("Mat", (-2, 3, 0), (-R2, 0, 0, R2), FX(), 1), ("Plume", (0, 3, 0), None, FX(g=-0.7), 1),
       ("Poussee", (2, 3, 0), (-R2, 0, 0, R2), FX(g=0.0, f=[0.5, 0, 0]), 1), ("Cheveu", (4, 3, 0), None, FX(g=2.0, w=0.5), 6)]


def glb(path):
    blob, views, accs = b"", [], []

    def acc(data, ct, typ, n, **k):
        nonlocal blob
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)}); blob += data + bytes(-len(data) % 4)
        accs.append({"bufferView": len(views) - 1, "componentType": ct, "count": n, "type": typ, **k}); return len(accs) - 1

    def boite(h, faces):
        v = [(x * h[0], y * h[1], z * h[2]) for x, y, z in COINS]; p, no, uv, ix = [], [], [], []
        for f in faces:
            a, b, c = v[f[0]], v[f[1]], v[f[2]]; u = [b[i] - a[i] for i in range(3)]; w = [c[i] - a[i] for i in range(3)]
            n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]); l = math.sqrt(sum(x * x for x in n)); k = len(p)
            p += [v[i] for i in f]; no += [tuple(x / l for x in n)] * 4; uv += [(0, 0), (1, 0), (1, 1), (0, 1)]; ix += [k, k + 1, k + 2, k, k + 2, k + 3]
        P = lambda L: b"".join(struct.pack("<%df" % len(q), *q) for q in L)
        return {"attributes": {"POSITION": acc(P(p), 5126, "VEC3", len(p), min=[min(q[i] for q in p) for i in range(3)], max=[max(q[i] for q in p) for i in range(3)]),
                               "NORMAL": acc(P(no), 5126, "VEC3", len(no)), "TEXCOORD_0": acc(P(uv), 5126, "VEC2", len(uv))},
                "indices": acc(struct.pack("<%dH" % len(ix), *ix), 5123, "SCALAR", len(ix)), "material": 0}
    H = (0.2, 0.02, 0.5)
    meshes = [{"primitives": [boite((40, 0.1, 40), FACES)]}, {"primitives": [boite(H, FACES)]}, {"primitives": [boite(H, [f]) for f in FACES]}, {"primitives": [boite((0.1, 0.1, 0.1), FACES)]}]
    nodes = [{"mesh": 0, "name": "Sol"}]
    for nom, t, r, ex, n in OBJ:
        nodes.append({"mesh": 1 if n == 1 else 2, "name": nom, "translation": list(t), **({"rotation": list(r)} if r else {}), "extras": ex})
    nodes[-1]["children"] = [len(nodes)]
    racines = list(range(len(nodes)))
    nodes.append({"mesh": 3, "name": "Barrette", "translation": [0, 0.2, 0], "extras": {"phantom": False}})
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs, "meshes": meshes, "nodes": nodes,
         "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.8, 0.5, 0.3, 1]}, "doubleSided": True}], "scenes": [{"nodes": racines}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def visionneuse(axe, fl, L=1.0, pas=4000):
    """bout de la prim (par rapport a son ancrage) au repos : portage de LLVolumeImplFlexible::doFlexibleUpdate sans vent, 60 images par seconde, Y vers le haut"""
    N = 2 ** fl["s"]; dt = 1 / 60; sl = L / N; add = lambda a, b, k=1.0: [x + y * k for x, y in zip(a, b)]
    norm = lambda a: [x / math.sqrt(sum(y * y for y in a)) for x in a]
    P = [[c * sl * i for c in axe] for i in range(N + 1)]; D = [list(axe)] * (N + 1); V = [[0, 0, 0]] * (N + 1)
    tf = min(0.99, fl["t"] * 0.1 * (1 - 0.85 ** (dt * 30))); mom = 1 / max(1, 10 ** ((fl["d"] * 2 + 1) * dt)); maxa = math.atan(sl * 2)
    for _ in range(pas):
        for i in range(1, N + 1):
            av = P[i]; p = add(P[i], [0, -fl["g"] * sl * dt, 0]); p = add(p, fl["f"], sl * dt)
            cur = add(p, P[i - 1], -1); p = add(p, add([c * sl for c in (D[0] if i == 1 else D[i - 2])], cur, -1), tf); p = add(p, V[i], mom)
            d, q = norm(add(p, P[i - 1], -1)), D[i - 1]; cs = max(-1, min(1, sum(x * y for x, y in zip(d, q))))
            if math.acos(cs) > maxa:      # angle limite, dans le plan des deux directions
                n = norm(add(d, q, -cs)); d = add([c * math.cos(maxa) for c in q], n, math.sin(maxa))
            D[i] = d; P[i] = add(P[i - 1], d, sl); V[i] = add(P[i], av, -1); l = sum(x * x for x in V[i])
            if l > 1: V[i] = norm(V[i])
    return P[N]


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


INFO = "Object.fromEntries(window.__v.flexInfo().map(e => [e.name, e]))"
# sommets d'un objet (ses meshes a lui) dans le monde
SOM = """(nom => { const r = []; const n = window.__v.scene.getObjectByName(nom); n.updateWorldMatrix(true, true); const ms = n.isMesh ? [n] : n.children.filter(c => c.isMesh && c.name !== 'Barrette');
  for (const m of ms) { const p = m.geometry.attributes.position, q = window.__v.camera.position.clone(); for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); r.push([q.x, q.y, q.z]); } } return r; })"""
ORI = "(nom => { const n = window.__v.scene.getObjectByName(nom); n.updateWorldMatrix(true, false); const e = n.matrixWorld.elements; return [e[12] - e[8] / 2, e[13] - e[9] / 2, e[14] - e[10] / 2]; })"
ECRAN = """(p => { const v = window.__v; v.camera.updateMatrixWorld(true); const q = v.camera.position.clone().set(p[0], p[1], p[2]).project(v.camera), r = document.querySelector('canvas').getBoundingClientRect();
  return [r.left + (q.x + 1) / 2 * r.width, r.top + (1 - q.y) / 2 * r.height]; })"""


async def ouvrir(br, url):
    o = await Onglet(br).ouvrir(url, init=None, viewer=False, viewport={"width": 1100, "height": 750})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    return o


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site_souples"; site.mkdir(); glb(site / "reg.glb")
    (tmp / "zs.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 5, "yaw": 0.0}]), encoding="utf-8")

    def page(src, out):
        html(src, "-o", out, "--modular", "--zones", tmp / "zs.json", "--no-sea"); t = out.read_text(encoding="utf-8"); a = "const viewer = createViewer("
        assert a in t; out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    page(site / "reg.glb", site / "reg.html")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            o = await ouvrir(br, base + "reg.html")
            C = await o.ev(ORI + "('Plume')")
            await o.ev(f"window.__v.walkStop(); window.__v.walkStart({{ pos: [{C[0]}, {C[1] - 1.5}, {C[2] + 5}], yaw: 0 }})")
            await o.pg.wait_for_function(f"(() => {{ const i = {INFO}; return ['Fougere', 'Mat', 'Plume', 'Poussee'].every(n => i[n].plie && !i[n].awake) && i.Cheveu.plie; }})()", timeout=30000)
            print("--- 1. repos")
            i = await o.ev(INFO)
            for nom, t, r, ex, _ in OBJ[:4]:
                axe = [0, 1, 0] if r else [0, 0, 1]; att = visionneuse(axe, ex["flexi"]); a = await o.ev(ORI + f"('{nom}')"); b = [x - y for x, y in zip(i[nom]["bout"], a)]
                rapport(math.dist(att, b) < 0.01, f"{nom} : bout au meme endroit que dans la visionneuse (1 cm pres)", (att, b))
                print("        bout / ancrage :", [round(x, 2) for x in b])
                if nom == "Fougere": rapport(b[1] < -0.1, "Fougere : elle pend", b)
                if nom == "Mat": rapport(abs(b[1] - 1) < 1e-3, "Mat : reste droit", b)
                if nom == "Plume": rapport(b[1] > 0.1, "Plume (gravite negative) : elle monte", b)
                if nom == "Poussee": rapport(b[0] > 0.1, "Poussee : penche du cote de la force", b)
            s = await o.ev(SOM + "('Fougere')"); mil = min(s, key=lambda q: math.dist(q, i["Fougere"]["bout"]))
            rapport(math.dist(mil, i["Fougere"]["bout"]) < 0.25, "les sommets suivent les sections (un coin a 20 cm du bout)", mil)
            print("--- 2. vent")
            serie = []
            for _ in range(20):
                serie.append((await o.ev(INFO))["Cheveu"]["bout"]); await o.pg.wait_for_timeout(250)
            rapport(max(math.dist(serie[0], q) for q in serie) > 0.02, "Cheveu : il bouge (5 s)", serie)
            i = await o.ev(INFO)
            rapport(sorted(i["Cheveu"]["tris"]) == [2, 2, 30, 30, 30, 30], "Cheveu : 6 matieres, cotes en 8 tranches (2 triangles coupes par 7 plans : 30), bouts intacts", i["Cheveu"]["tris"])
            a = await o.ev("window.__v.scene.getObjectByName('Barrette').geometry.attributes.position.count")
            rapport(a == 24 and i["Cheveu"]["meshes"] == 6, "partie liee ordinaire : geometrie inchangee", (a, i["Cheveu"]["meshes"]))
            print("--- 3. export, case, distance")
            f = await o.ev(INFO); x, y = await o.ev(ECRAN + f"({json.dumps([C[0], C[1], C[2] + 0.3])})")
            await o.pg.mouse.move(x, y); await o.pg.mouse.click(x, y); await o.pg.wait_for_timeout(600)
            nom = await o.ev("document.getElementById('nameTag').textContent")
            raw = await o.ev("(async () => { const r = await window.__v.pickExport(); return r && r.data ? Array.from(new Uint8Array(r.data)) : null; })()")
            if raw:
                raw = bytes(raw); j = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]]); ac = [j["accessors"][q["attributes"]["POSITION"]] for m in j["meshes"] for q in m["primitives"]]
                dim = sorted(round(max(c["max"][k] for c in ac) - min(c["min"][k] for c in ac), 3) for k in range(3))
                rapport("Plume" in nom and dim == [0.04, 0.4, 1.0] and sum(c["count"] for c in ac) <= 36, "Exporter : prim droite de 0,04 x 0,4 x 1, sans redecoupage", (nom, dim))
            else:
                rapport(False, "Exporter : aucun fichier", nom)
            await o.ev("document.getElementById('optsBtn').click()")
            vu = await o.ev("(() => { const e = document.getElementById('optOarFlex'); return e.checked && !e.closest('label').hidden && !document.getElementById('oarFx').hidden; })()")
            rapport(vu, "case « Prims souples » visible et cochee")
            await o.ev("document.getElementById('optOarFlex').click()"); await o.pg.wait_for_timeout(500)
            i = await o.ev(INFO); s = await o.ev(SOM + "('Plume')")
            rapport(not any(e["plie"] for e in i.values()) and len(s) == 24 and max(q[1] for q in s) - min(q[1] for q in s) < 0.05, "decochee : prims droites, geometrie du fichier", len(s))
            await o.ev("document.getElementById('optOarFlex').click()"); await o.pg.wait_for_timeout(1500)
            i = await o.ev(INFO); rapport(all(e["plie"] for e in i.values()), "recochee : elles plient de nouveau")
            await o.ev("document.getElementById('optOarFlex').click()"); await o.ev(f"window.__v.walkStop(); window.__v.camera.position.set({C[0]}, {C[1] + 80}, {C[2]})")
            await o.ev("window.__v.setCfg({ oarFlex: true })"); await o.pg.wait_for_timeout(300)
            await o.ev(f"window.__v.camera.position.set({C[0]}, {C[1] + 80}, {C[2]})"); await o.pg.wait_for_timeout(1200)
            i = await o.ev(INFO); rapport(all(e["dist"] > 60 and not e["plie"] for e in i.values()), "a plus de 60 m : rien n'est redecoupe", [(e["dist"], e["plie"]) for e in i.values()])
            rapport(not o.errs, "aucune erreur de page", o.errs)
            print("--- 4. tuiles")
            (site / "t").mkdir(); (site / "t" / "reg.glb").write_bytes((site / "reg.glb").read_bytes())
            run(ROOT / "tools" / "glb2tiles.py", site / "t" / "reg.glb", "--force", "--nopause")
            tj = site / "t" / "reg.tiles.json"
            run(DIST / "glb2html.py", "-o", site / "tu.html", "--modular", "--tiles", tj, "--no-sea", *vend)
            t = (site / "tu.html").read_text(encoding="utf-8"); a = "const viewer = createViewer("
            assert a in t; (site / "tu.html").write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
            o = await ouvrir(br, base + "tu.html")
            await o.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 2, 5], yaw: 0 })")
            try:
                await o.pg.wait_for_function("window.__v.flexInfo().length >= 5 && window.__v.flexInfo().every(e => e.plie)", timeout=30000); ok = True
            except Exception:
                ok = False
            rapport(ok, "region en tuiles : les prims souples plient", await o.ev("window.__v.flexInfo()"))
            rapport(not o.errs, "aucune erreur de page (tuiles)", o.errs)
        finally:
            await br.close()
    srv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
