#!/usr/bin/env python3
"""Tests 1.15.85 (attente de la reaffectation et cadence du serveur rendues sures le 10/12/2026) : lumieres de l'OAR dans la page (NOM.lights.json ecrit par oar2glb.py), vrai presence_server.py, vraie page (mode coquille), Chromium.

Verifie :
1.  lecture : entrees sans position ou d'intensite nulle ignorees ; 4 PointLight au plus, donnees aux 4 lumieres les plus proches du visiteur ;
    position = point du fichier (repere du GLB brut) passe par le recentrage de la page (GLB dont le noeud est decale) ; couleur, intensite
    (intensite x 60) et portee (radius) reprises ; en se deplacant, les lumieres suivent le visiteur ;
    1.15.88 : l'objet source (meme nom, meme position) brille de la couleur de sa lumiere : faces donnees par le fichier (faces), sinon la face tournee vers le bas ;
    matiere clonee ; eteint avec la case Projecteurs et @os ;
    1.15.86 : decroissance = falloff (absent : 2), intensite ramenee pour garder l'eclairement a 3 m ;
2.  rotation de la region (rotate 90) : le point du noeud reste au centre, le voisin tourne avec la region ;
3.  region sans NOM.lights.json : aucune lumiere, pas de ligne OpenSim, pas de case Projecteurs ; aucune erreur ;
4.  case Projecteurs (spots) decochee : lumieres eteintes, recochee : rallumees ;
5.  fenetre DJ du createur : ligne " Lumieres OpenSim (7) : allumees " (6 lumieres + 1 objet fullbright, 1.15.101) ; un clic eteint toutes les lumieres chez A et chez B, un visiteur arrive
    ensuite les trouve eteintes, un second clic les rallume ;
4 bis. 1.15.99 : curseur Lumieres OpenSim de Reglages (dosage) : 50 % divise l'intensite par deux, 0 % eteint, garde par salon ; region sans lumieres : ligne cachee ;
6.  scenes du DJ : " light @os off " puis " light @OS on " ;
7.  tools/regie.py : " light @os off|on " sans --zones (--dry-run, puis vu par la page de B).
1.15.100 : objets fullbright sans lumiere (cle bright) : dessines sans eclairage ; fichier sans lumiere mais avec eclat.
1.15.101 : ils s'eteignent avec la case Lumieres (spots) et avec @os ; case Lumieres presente pour un fichier qui n'a que des objets fullbright.
1.15.104 : cle oarLight de NOM.config.json (--oar-light, bornee de 0 a 3) : depart du curseur (0.5 : 50 %, intensite moitie), Valeurs d'origine y revient ;
    option --oar-light dans l'aide et dans le viewer (ligne, ligne de commande, constante OAR_LIGHT du script exporte).
Non teste : Windows, Edge, vraie carte graphique, region en tuiles, rendu a l'oeil. Lancer : python tests/lumieres_page.py (apres python build.py)
"""
import asyncio, hashlib, json, math, os, struct, subprocess, sys, functools, http.server, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

SALON, CLE, SEL = "lumos", "ABCD-EFGH-JKMN", "sel-lumos"
DEC = (100.0, 0.0, 50.0)   # noeud du sol decale : la page recentre sur ce point (puis +15 m en hauteur)
LUM = {"version": 1, "generator": "test", "frame": "gltf", "lights": [
    {"name": "L0", "position": [100, 3, 50], "color": [1, 0.5, 0], "intensity": 0.5, "radius": 7},
    {"name": "L1", "position": [105, 3, 50], "color": [1, 1, 1], "intensity": 1, "radius": 10, "falloff": 0.75, "faces": [0, 7]},
    {"name": "L2", "position": [95, 3, 50], "color": [1, 1, 1], "intensity": 1, "radius": 10},
    {"name": "L3", "position": [100, 3, 58], "color": [1, 1, 1], "intensity": 1, "radius": 10},
    {"name": "L4", "position": [100, 3, 20], "color": [1, 1, 1], "intensity": 1, "radius": 10},
    {"name": "L5", "position": [130, 3, 50], "color": [0, 0, 1], "intensity": 1, "radius": 10},
    {"name": "sans position", "color": [1, 1, 1], "intensity": 1, "radius": 10},
    {"name": "eteinte", "position": [101, 3, 50], "intensity": 0, "radius": 10}],
    "bright": [{"name": "B0", "position": [100, 3, 45], "faces": [0]}, {"name": "absent", "position": [10, 3, 45], "faces": [0]},   # 1.15.100
               {"name": "B0", "position": [100, 3], "faces": [0]}, {"name": "B0", "position": [100, 3, 45], "faces": []}]}
ECLAT = {"version": 1, "generator": "test", "frame": "gltf", "lights": [], "bright": LUM["bright"][:1]}
SCENES = [{"name": "Noir", "do": ["light @os off"]}, {"name": "Jour", "do": ["light @OS on"]}]


def sol_decale(path, demi=40.0):
    """sol (noeud decale de DEC) ; 1.15.88 : objets sources des lumieres (meme nom, meme position) : L0 (une face), L1 et L2 (deux faces : dessus, dessous),
    et des contrepoids qui gardent la moyenne des origines des meshes au noeud du sol (donc le meme recentrage)"""
    pos = struct.pack("<12f", -demi, 0, -demi, demi, 0, -demi, demi, 0, demi, -demi, 0, demi)
    nh = struct.pack("<12f", *([0, 1, 0] * 4))
    nb = struct.pack("<12f", *([0, -1, 0] * 4))
    idx = struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    blob = pos + nh + nb + idx
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 144, "byteLength": 12},
                         {"buffer": 0, "byteOffset": 48, "byteLength": 48}, {"buffer": 0, "byteOffset": 96, "byteLength": 48}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-demi, 0, -demi], "max": [demi, 0, demi]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"},
                       {"bufferView": 2, "componentType": 5126, "count": 4, "type": "VEC3"},
                       {"bufferView": 3, "componentType": 5126, "count": 4, "type": "VEC3"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 2}, "indices": 1}]},
                    {"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 2}, "indices": 1}, {"attributes": {"POSITION": 0, "NORMAL": 3}, "indices": 1}]}],
         "nodes": [], "scene": 0}
    pt = [0.01, 0.01, 0.01]
    for nom, m, d in (("sol", 0, (0, 0, 0)), ("L0", 0, (0, 3, 0)), ("contre", 0, (0, -3, 0)), ("L1", 1, (5, 3, 0)), ("L2", 1, (-5, 3, 0)), ("contre", 1, (5, -3, 0)), ("contre", 1, (-5, -3, 0)), ("B0", 0, (0, 3, -5)), ("contre", 0, (0, -3, 5))):
        n = {"mesh": m, "name": nom, "translation": [DEC[0] + d[0], DEC[1] + d[1], DEC[2] + d[2]]}
        if nom != "sol":
            n["scale"] = pt
        g["nodes"].append(n)
    g["scenes"] = [{"nodes": list(range(len(g["nodes"])))}]
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_lumos.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


def page(site, nom, pport, *extra, lumieres=True, scenes=False, contenu=None, maxi=4):
    out = site / (nom + ".html")
    if "--oar-light" not in extra:
        extra += ("--oar-light", "1")      # 1.16.42 : 0.2 par defaut ; ces essais mesurent l'intensite de l'OAR
    html(site / "sol.glb", "-o", out, "--modular", "--zones", tmp / "z.json", "--no-sea", "--presence-url", f"ws://127.0.0.1:{pport}", "--room", SALON, *extra)
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    out.write_text(t.replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    if maxi:      # 1.15.268 : 10 lumieres par defaut ; ces essais verifient « les 4 plus proches »
        c = site / (nom + ".config.json"); j = json.loads(c.read_text(encoding="utf-8")); j["oarMaxLights"] = maxi; c.write_text(json.dumps(j), encoding="utf-8")
    if lumieres:
        (site / (nom + ".lights.json")).write_text(json.dumps(contenu or LUM), encoding="utf-8")
    if scenes:
        (site / (nom + ".scenes.json")).write_text(json.dumps(SCENES), encoding="utf-8")


def lum(png):
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("L")
    w, h = im.size
    px = im.crop((w // 2 - 60, h // 2 - 60, w // 2 + 60, h // 2 + 60)).tobytes()
    return sum(px) / len(px)


def proche(a, b, tol=0.02):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def attendu(p, rot=0):
    """point du fichier -> repere de la page : rotation autour de Y (comme la page : premultiply, angle rot degres), puis recentrage sur le noeud tourne, +15 m"""
    r = math.radians(rot)
    def tourne(x, z):
        return x * math.cos(r) + z * math.sin(r), -x * math.sin(r) + z * math.cos(r)
    x, z = tourne(p[0], p[2])
    cx, cz = tourne(DEC[0], DEC[2])
    return [x - cx, p[1] - DEC[1] + 15, z - cz]


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % WIN
PAUSE = 400   # le serveur ignore un second message light du meme visiteur a moins de 0,2 s : une pause avant chaque commande de A
CLIC = "(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button:last-child').click(); return true; })"
INFO = "window.__v.oarLightInfo()"
ETEINT = "window.__v.oarLightInfo().length === 4 && window.__v.oarLightInfo().every(l => l.intensity === 0)"
ALLUME = "window.__v.oarLightInfo().length === 4 && window.__v.oarLightInfo().every(l => l.intensity > 0)"


async def attendre(o, pts, timeout=8000):
    """1.15.85 (10/12/2026) : les lumieres sont reaffectees toutes les 250 ms d'apres la position du visiteur : attendre que chaque point attendu ait sa PointLight
    (lire tout de suite apres walkStart donnait encore les lumieres choisies d'apres la camera d'avant)"""
    try:
        await o.pg.wait_for_function("pts => pts.every(p => window.__v.oarLightInfo().some(l => l.intensity > 0 && l.pos.every((v, i) => Math.abs(v - p[i]) <= 0.02)))", arg=pts, timeout=timeout)
        return True
    except Exception:
        return False


async def ouvrir(br, url, pos=(0, 15, 6)):
    o = await Onglet(br).ouvrir(url, init=None, viewer=False, viewport={"width": 1000, "height": 900})
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    await o.ev("p => { window.__v.walkStop(); window.__v.walkStart({ pos: p, yaw: 0 }); }", list(pos))
    return o


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_decale(site / "sol.glb")
    (tmp / "z.json").write_text(json.dumps([{"id": "spawn", "type": "spawn", "x": 0, "y": 15, "z": 40, "yaw": 0.0}]), encoding="utf-8")
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    page(site, "reg", pport, scenes=True)
    page(site, "rot", pport, "--rotate", "90")
    page(site, "vide", pport, lumieres=False)
    page(site, "eclat", pport, contenu=ECLAT)
    page(site, "dose", pport, "--oar-light", "0.5")   # 1.15.104 : force de depart des lumieres de l'OAR
    page(site, "fort", pport, "--oar-light", "9", lumieres=False)   # bornee a 3
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = srv.server_address[1]
    U = lambda n: f"http://127.0.0.1:{web}/{n}.html"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 1. lecture, position, plus proches")
            A = await ouvrir(br, U("reg"), (0, 15, 0))
            await A.pg.wait_for_function(ALLUME, timeout=20000)
            await attendre(A, [attendu(LUM["lights"][i]["position"]) for i in range(4)])
            rapport(await A.ev("window.__v.oarLightCount()") == 6, "6 lumieres retenues (sans position et intensite nulle ignorees)", await A.ev("window.__v.oarLightCount()"))
            info = await A.ev(INFO)
            pos = sorted([round(v, 2) for v in l["pos"]] for l in info)
            att = sorted([round(v, 2) for v in attendu(LUM["lights"][i]["position"])] for i in range(4))
            rapport(all(proche(a, b) for a, b in zip(pos, att)), "4 PointLight aux 4 lumieres les plus proches, au point recentre (noeud decale de 100, 0, 50)", (pos, att))
            l0 = next((l for l in info if proche(l["pos"], attendu(LUM["lights"][0]["position"]))), None)
            rapport(l0 and abs(l0["intensity"] - 30) < 1e-6 and abs(l0["distance"] - 7) < 1e-6 and l0["color"] == "ff8000" and l0["decay"] == 2, "L0 : intensite 0,5 x 60, portee 7, couleur ff8000, sans falloff : decroissance 2", l0)
            l1 = next((l for l in info if proche(l["pos"], attendu(LUM["lights"][1]["position"]))), None)
            rapport(l1 and abs(l1["decay"] - 0.75) < 1e-6 and abs(l1["intensity"] - 60 * 3 ** (0.75 - 2)) < 1e-4, "1.15.86 : L1 falloff 0,75 : decroissance 0,75, intensite 60 x 3^(0,75 - 2) (meme eclairement qu'avant a 3 m)", l1)
            g = await A.ev("window.__v.oarGlowInfo()")
            rapport(sorted(x["name"] for x in g) == ["L0", "L1", "L2"] and g[0]["name"] == "L0" and g[0]["emissive"] == "ff8000" and abs(g[0]["ei"] - 0.5) < 1e-6,
                    "1.15.88 : les objets L0, L1 et L2 (meme nom, meme position) brillent, une face chacun ; L0 de la couleur de sa lumiere ; aucun contrepoids", g)
            faces = await A.ev("(() => { const r = {}; window.__v.scene.traverse(o => { const n = o.userData.name; if (n === 'L1' || n === 'L2') r[n] = (o.isMesh ? [o] : o.children.filter(c => c.isMesh && !c.userData.name)).map(m => m.userData.oarGlow ? 1 : 0); }); return r; })()")
            rapport(faces == {"L1": [1, 0], "L2": [0, 1]}, "L1 (faces [0, 7] dans le fichier) : la face 0 (dessus) seulement, 7 ignoree ; L2 (sans faces) : la face tournee vers le bas", faces)
            rapport(await A.ev("(() => { const o = []; window.__v.scene.traverse(m => { if (m.isMesh && m.userData.name === 'sol') o.push(m.material.emissive.getHexString()); }); return o.length === 1 && o[0] === '000000'; })()"), "matiere clonee : le sol (meme matiere au depart) ne brille pas")
            bi = await A.ev("window.__v.oarBrightInfo()")
            rapport(bi == [{"name": "B0", "emissive": "ffffff", "color": "000000", "map": False}], "1.15.100 : B0 (fullbright sans lumiere) dessine sans eclairage (couleur de base en emissive, diffuse a 0) ; objet absent, position incomplete, faces vides : ignores", bi)
            await A.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [28, 15, 0], yaw: 0 })")
            await A.pg.wait_for_function("window.__v.oarLightInfo().some(l => Math.abs(l.pos[0] - 30) < 0.02)", timeout=8000)
            rapport(True, "le visiteur se deplace vers x = 28 : L5 (x = 30) prend une place")
            print("--- 2. rotation 90")
            R = await ouvrir(br, U("rot"), (0, 15, 0))
            await R.pg.wait_for_function(ALLUME, timeout=20000)
            await attendre(R, [attendu(LUM["lights"][i]["position"], 90) for i in range(4)])
            info = await R.ev(INFO)
            c0, c1 = attendu(LUM["lights"][0]["position"], 90), attendu(LUM["lights"][1]["position"], 90)
            rapport(any(proche(l["pos"], c0) for l in info) and any(proche(l["pos"], c1) for l in info) and proche(c0, [0, 18, 0]) and abs(abs(c1[2]) - 5) < 0.02,
                    "rotate 90 : le point du noeud reste au centre, le voisin a 5 m tourne avec la region", (info, c0, c1))
            await R.ctx.close()
            print("--- 3. region sans fichier de lumieres")
            V = await ouvrir(br, U("vide"))
            await V.pg.wait_for_timeout(2500)
            rapport(await V.ev("window.__v.oarLightCount() === 0 && window.__v.oarLightInfo().length === 0 && !document.getElementById('qualSpots')"), "aucune lumiere, pas de case Projecteurs")
            rapport(await V.ev("(() => { document.getElementById('optsBtn').click(); const h = document.getElementById('visOarLight').parentNode.hidden; document.getElementById('optsBtn').click(); return h; })()"), "1.15.99 : ligne Lumieres OpenSim cachee (region sans lumieres)")
            rapport(not V.errs, "aucune erreur de page", V.errs)
            await V.ctx.close()
            E = await ouvrir(br, U("eclat"))
            await E.pg.wait_for_function("window.__v.oarBrightInfo().length === 1", timeout=20000)
            rapport(await E.ev("window.__v.oarLightCount() === 0 && window.__v.oarLightInfo().length === 0 && window.__v.oarBrightInfo()[0].emissive === 'ffffff'"),
                    "1.15.100 : fichier sans lumiere avec un objet fullbright : l'objet brille, aucune lumiere")
            await E.pg.wait_for_function("!!document.getElementById('qualSpots') && !document.getElementById('qualSpots').parentNode.hidden", timeout=8000)
            await E.ev("window.__v.setCfg({ spots: false })")
            await E.pg.wait_for_function("window.__v.oarBrightInfo()[0].emissive === '000000' && window.__v.oarBrightInfo()[0].color === 'ffffff'", timeout=5000)
            rapport(True, "1.15.101 : case Lumieres presente (objets fullbright seuls) ; decochee : l'objet reprend sa matiere d'origine")
            rapport(not E.errs, "aucune erreur de page (eclat seul)", E.errs)
            await E.ctx.close()
            print("--- 4. case Projecteurs")
            N = await Onglet(br).ouvrir(U("reg"), init=None, viewer=False, viewport={"width": 900, "height": 600})
            await N.pg.wait_for_function("document.getElementById('msg') === null && window.__v && " + ALLUME, timeout=60000)
            await N.ev("(() => { const v = window.__v; v.controls.enabled = false; v.camera.position.set(0.001, 35, 0.001); v.camera.up.set(0, 0, -1); v.camera.lookAt(0, 15, 0); v.camera.updateMatrixWorld(true); v.setCfg({}); })()")
            await N.pg.wait_for_timeout(1000)
            clair = lum(await N.pg.screenshot())
            await N.ev("window.__v.setCfg({ spots: false })")
            await N.pg.wait_for_function(ETEINT, timeout=5000)
            await N.pg.wait_for_timeout(1000)
            sombre = lum(await N.pg.screenshot())
            rapport(clair > sombre + 15, "vue de dessus : le sol est plus clair lumieres allumees (centre %.1f contre %.1f, ambient 1)" % (clair, sombre), (clair, sombre))
            await N.ctx.close()
            await A.ev("window.__v.setCfg({ spots: false })")
            await A.pg.wait_for_function(ETEINT + " && window.__v.oarGlowInfo().every(g => g.emissive === '000000') && window.__v.oarBrightInfo()[0].emissive === '000000' && window.__v.oarBrightInfo()[0].color === 'ffffff'", timeout=5000)
            await A.ev("window.__v.setCfg({ spots: true })")
            await A.pg.wait_for_function(ALLUME + " && window.__v.oarGlowInfo()[0].emissive === 'ff8000' && window.__v.oarBrightInfo()[0].emissive === 'ffffff' && window.__v.oarBrightInfo()[0].color === '000000'", timeout=5000)
            rapport(True, "1.15.101 : case Lumieres (spots) : B0 (fullbright) eteint puis rallume avec les lumieres")
            rapport(await A.ev("!!document.getElementById('qualSpots')"), "spots false : eteintes, true : rallumees ; case Projecteurs presente")
            print("--- 4 bis. dosage (curseur Lumieres OpenSim)")
            DOSE = "(v => { const r = document.getElementById('visOarLight'); r.value = v; r.dispatchEvent(new Event('input')); })"
            vis = await A.ev("(() => { document.getElementById('optsBtn').click(); const l = document.getElementById('visOarLight').parentNode; const r = !l.hidden && /OpenSim/.test(l.textContent) && /100 %/.test(l.textContent); document.getElementById('optsBtn').click(); return r; })()")
            rapport(vis, "ligne Lumieres OpenSim visible dans Reglages, 100 % par defaut")
            await A.ev(DOSE + "(50)")
            await A.pg.wait_for_function("window.__v.oarLightInfo().some(l => Math.abs(l.intensity - 15) < 1e-6)", timeout=5000)
            rapport(True, "50 % : L0 passe de 30 a 15")
            await A.ev(DOSE + "(0)")
            await A.pg.wait_for_function(ETEINT, timeout=5000)
            rapport(await A.ev("window.__v.oarGlowInfo()[0].emissive === 'ff8000'"), "0 % : PointLight a 0, l'eclat des objets ne change pas")
            await A.pg.reload()
            await A.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.oarLightCount() === 6", timeout=60000)
            await A.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 0], yaw: 0 })")
            await A.pg.wait_for_timeout(1000)
            rapport(await A.ev(ETEINT + " && window.__v.cfg.oarLight === 0"), "0 % garde apres rechargement (meme salon)", await A.ev(INFO))
            await A.ev(DOSE + "(100)")
            await A.pg.wait_for_function(ALLUME + " && window.__v.oarLightInfo().some(l => Math.abs(l.intensity - 30) < 1e-6)", timeout=5000)
            rapport(True, "100 % : intensites d'origine")
            print("--- 4 ter. 1.15.104 : cle oarLight de NOM.config.json (--oar-light)")
            cd = json.loads((site / "dose.config.json").read_text(encoding="utf-8"))
            cf = json.loads((site / "fort.config.json").read_text(encoding="utf-8"))
            cr = json.loads((site / "reg.config.json").read_text(encoding="utf-8"))
            rapport(cd.get("oarLight") == 0.5 and cf.get("oarLight") == 3.0 and cr.get("oarLight") == 1.0, "config : oarLight 0.5, 9 borne a 3, 1 par defaut", (cd.get("oarLight"), cf.get("oarLight"), cr.get("oarLight")))
            D = await ouvrir(br, U("dose"), (0, 15, 0))
            await D.pg.wait_for_function("window.__v.oarLightCount() === 6 && window.__v.oarLightInfo().some(l => Math.abs(l.intensity - 15) < 1e-6)", timeout=20000)
            rapport(True, "oarLight 0.5 : L0 a 15 (moitie de 30) des l'ouverture")
            LIGNE = "(() => { document.getElementById('optsBtn').click(); const r = document.getElementById('visOarLight'), t = r.parentNode.textContent; document.getElementById('optsBtn').click(); return [Number(r.value), t]; })()"
            v, t = await D.ev(LIGNE)
            rapport(v == 50 and "50 %" in t, "curseur a 50 % au depart", (v, t))
            await D.ev(DOSE + "(100)")
            await D.pg.wait_for_function("window.__v.oarLightInfo().some(l => Math.abs(l.intensity - 30) < 1e-6)", timeout=5000)
            rapport(True, "le visiteur monte a 100 % : L0 a 30")
            await D.ev("[...document.querySelectorAll('#optsPanel button')].find(b => /origine/.test(b.textContent)).click()")
            await D.pg.wait_for_function("window.__v.oarLightInfo().some(l => Math.abs(l.intensity - 15) < 1e-6)", timeout=5000)
            v, t = await D.ev(LIGNE)
            rapport(v == 50, "Valeurs d'origine : retour a 50 % (valeur du createur)", (v, t))
            await D.ctx.close()
            aide = run(DIST / "glb2html.py", "--help").stdout
            vw = (DIST / "glb-viewer.html").read_text(encoding="utf-8")
            rapport("--oar-light" in aide and "'oarLight'" in vw and "--oar-light" in vw and "OAR_LIGHT = " in vw, "--oar-light dans l'aide ; viewer : ligne, ligne de commande, constante OAR_LIGHT")
            print("--- 5. fenetre DJ")
            await A.ev("window.__v.walkStop(); window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })")
            B = await ouvrir(br, U("reg"))
            for o in (A, B):
                await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await B.pg.wait_for_function(ALLUME, timeout=20000)
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(1300)
            await A.ev("document.getElementById('djBtn').click()")
            await A.pg.wait_for_function("(%s).includes('OpenSim')" % TXT, timeout=8000)
            txt = await A.ev(TXT)
            rapport("Lumières OpenSim (7) : allumées" in txt, "ligne Lumieres OpenSim (7) : allumees (6 lumieres + 1 objet fullbright)", txt)
            rapport(not await B.ev("!!document.getElementById('djBtn') && !document.getElementById('djBtn').hidden"), "B (ni createur ni DJ) n'a pas de bouton DJ")
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev(CLIC % WIN + "(/OpenSim/)"), "clic eteindre")
            for o in (A, B):
                await o.pg.wait_for_function(ETEINT + " && !!window.__v.lightState('@os') && window.__v.oarGlowInfo()[0].emissive === '000000'", timeout=8000)
            rapport(True, "toutes les lumieres de l'OAR eteintes chez A et chez B")
            for o in (A, B):
                await o.pg.wait_for_function("window.__v.oarBrightInfo()[0].emissive === '000000'", timeout=5000)
            rapport(True, "1.15.101 : @os eteint aussi B0 (fullbright) chez A et chez B")
            await A.pg.wait_for_function("(%s).includes('OpenSim (7) : éteintes')" % TXT, timeout=5000)
            C = await ouvrir(br, U("reg"))
            await C.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
            await C.pg.wait_for_function("window.__v.oarLightCount() === 6", timeout=20000)
            await C.pg.wait_for_timeout(800)
            rapport(await C.ev(ETEINT), "un visiteur arrive ensuite : lumieres eteintes", await C.ev(INFO))
            await C.ctx.close()
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev(CLIC % WIN + "(/OpenSim/)"), "clic rallumer")
            await B.pg.wait_for_function(ALLUME + " && !window.__v.lightState('@os') && window.__v.oarBrightInfo()[0].emissive === 'ffffff'", timeout=8000)
            rapport(True, "rallumees chez B (B0 fullbright compris)")
            print("--- 6. scenes")
            await A.pg.wait_for_function("(%s).includes('Noir')" % TXT, timeout=8000)
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev("(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button').click(); return true; })(/^Noir/)" % WIN), "clic scene Noir")
            await B.pg.wait_for_function(ETEINT, timeout=8000)
            await A.pg.wait_for_function("!/ligne \\d/.test(%s)" % TXT, timeout=8000)   # 1.17.27 : « ligne 2 / 3 » ; le mot seul est aussi dans la note « Aucun projecteur »
            await A.pg.wait_for_timeout(PAUSE)
            rapport(await A.ev("(re => { const w = %s; const r = [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('button').click(); return true; })(/^Jour/)" % WIN), "clic scene Jour (@OS en majuscules)")
            await B.pg.wait_for_function(ALLUME, timeout=8000)
            rapport(True, "scenes : light @os off puis on, vu chez B")
            print("--- 7. regie")
            S = ["--server", f"ws://127.0.0.1:{pport}", "--room", SALON]
            env = dict(os.environ, PYTHONIOENCODING="utf-8", WEB3D_KEY=CLE)
            outil = str(ROOT / "tools" / "regie.py")
            r = subprocess.run([sys.executable, outil, *S, "--dry-run", "--cmd", "light @os off"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
            rapport(r.returncode == 0, "regie --dry-run : light @os off accepte sans --zones", r.stdout + r.stderr)
            r = subprocess.run([sys.executable, outil, *S, "--cmd", "light @os off"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
            rapport(r.returncode == 0, "regie : light @os off", r.stdout + r.stderr)
            await B.pg.wait_for_function(ETEINT, timeout=8000)
            r = subprocess.run([sys.executable, outil, *S, "--cmd", "light @os on"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
            await B.pg.wait_for_function(ALLUME, timeout=8000)
            rapport(r.returncode == 0, "regie : eteint puis rallume, vu chez B", r.stdout + r.stderr)
            rapport(not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
