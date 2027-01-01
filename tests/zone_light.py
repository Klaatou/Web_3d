#!/usr/bin/env python3
"""Zone « light » (1.15.8) : un projecteur (SpotLight) pose dans la region, et reglage `ambient` de l'eclairage de base (Chromium sans tete).

Verifie :
 - miroir Python (clean_zones, zone_out) / JavaScript (viewer : getZones, zoneOut) : memes zones, memes messages d'erreur, aller-retour sans perte ;
 - la valeur par defaut n'est jamais ecrite (couleur blanche, intensite 1, portee 20, demi-angle 35) ;
 - un projecteur avec une action est refuse (combo) ; radius, cone, showName ne s'ecrivent pas pour un projecteur ;
 - page exportee : --ambient 0 assombrit la region, un projecteur eclaire le sol visé (pixels), `spots: false` (rendu leger) le coupe ;
 - le nombre de projecteurs de la scene est fixe (celui des zones light, 4 au plus ici : cle maxSpots ; 8 par defaut depuis la 1.17.27, tests/projecteurs_nombre.py) et ne change pas quand le visiteur se deplace ;
 - les projecteurs vont aux zones les plus proches du visiteur ;
 - option --ambient dans l'aide de glb2html.py, cle ambient dans le zip et le script du viewer.
 - 1.15.70 : cle group (groupe de projecteurs), miroir Python / JavaScript et champ Groupe du viewer.

Prerequis : pip install playwright pillow ; python build.py avant. Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/zone_light.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, importlib.util, io, json, os, pathlib, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_light_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def ecrire_glb(path, v, idx, nom):
    pos = b"".join(struct.pack("<3f", *p) for p in v)
    ib = struct.pack("<%dH" % len(idx), *idx)
    blob = pos + ib
    mn = [min(p[k] for p in v) for k in range(3)]; mx = [max(p[k] for p in v) for k in range(3)]
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pos)}, {"buffer": 0, "byteOffset": len(pos), "byteLength": len(ib)}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(v), "type": "VEC3", "min": mn, "max": mx},
                       {"bufferView": 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": nom}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode(); js += b" " * (-len(js) % 4)
    blob += bytes(-len(blob) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js
                     + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def sol_glb(path):
    """sol plat de 60 x 60 m, normale vers le haut"""
    ecrire_glb(path, [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [0, 2, 1, 0, 3, 2], "sol")


def serveur(dossier):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); return proc, port
        except OSError:
            time.sleep(0.1)
    sys.exit("[ECHEC] serveur http")


# ---- zones du miroir Python / JavaScript (format du fichier)
MIROIR = [
    {"id": "defaut", "light": True, "pos": [1, 15, 2]},
    {"id": "complet", "light": True, "x": -3, "y": 18, "z": 4, "color": "#FFAA00", "intensity": 2.5, "range": 35, "angle": 50, "aim": [0, 15, 0]},
    {"id": "hors", "light": True, "x": 0, "y": 10, "z": 0, "intensity": 99, "range": 0, "angle": 200, "color": "rouge", "aim": [1, 2]},
    {"id": "blanc", "light": True, "x": 0, "y": 10, "z": 0, "color": "#ffffff", "intensity": 1, "range": 20, "angle": 35},
    {"id": "avec-lien", "light": True, "link": "https://example.org/", "x": 0, "y": 10, "z": 0},
    {"id": "avec-rayon", "light": True, "x": 0, "y": 10, "z": 0, "radius": 5, "cone": True, "showName": True},
    {"id": "inconnue", "light": True, "x": 0, "y": 10, "z": 0, "puissance": 3},
    {"id": "vide", "intensity": 3, "x": 0, "y": 10, "z": 0},
    {"id": "balaye", "light": True, "x": 0, "y": 12, "z": 0, "sweep": [[0, 0, 0], [10, 0, 0], [10, 0, 10]], "speed": 4, "loop": "cycle"},
    {"id": "un-point", "light": True, "x": 0, "y": 12, "z": 0, "sweep": [[1, 2, 3]], "speed": 9, "loop": "cycle"},
    {"id": "bornes", "light": True, "x": 0, "y": 12, "z": 0, "sweep": [[0, 0, 0], [1, 1], ["a", 0, 0], [0, 0, 1e9], [3, 3, 3]], "speed": 999, "loop": "zigzag"},
    {"id": "trop", "light": True, "x": 0, "y": 12, "z": 0, "sweep": [["x", 0, 0]] + [[i, 0, 0] for i in range(70)]},
    {"id": "defauts", "light": True, "x": 0, "y": 12, "z": 0, "sweep": [[0, 0, 0], [1, 0, 0]], "speed": 2, "loop": "pingpong"},
    {"id": "groupe", "light": True, "x": 0, "y": 12, "z": 0, "group": " Sc\u00e8ne 1 "},   # 1.15.70 : groupe de projecteurs
    {"id": "groupe-nombre", "light": True, "x": 0, "y": 12, "z": 0, "group": 5},
    {"id": "groupe-vide", "light": True, "x": 0, "y": 12, "z": 0, "group": "---"},
    {"id": "faisceau", "light": True, "x": 0, "y": 12, "z": 0, "beam": 0},   # 1.17.31
    {"id": "faisceau-fort", "light": True, "x": 0, "y": 12, "z": 0, "beam": 9},
    {"id": "faisceau-normal", "light": True, "x": 0, "y": 12, "z": 0, "beam": 1},
]
CLES = ("id", "type", "x", "y", "z", "lcol", "lint", "lrng", "lang", "laim", "lswp", "lspd", "lloop", "lgrp", "lbm")


def charger_python():
    spec = importlib.util.spec_from_file_location("g2h", DIST / "glb2html.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def miroir_python(m):
    msgs = []
    zs = m.clean_zones(MIROIR, "private", msgs)
    sortie = [m.zone_out(z) for z in zs]
    return zs, sortie, msgs


async def viewer(br, port_view, zs_py, out_py):
    errs = []
    pg = await br.new_page(locale="fr-FR", viewport={"width": 1000, "height": 700})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    await pg.goto(f"http://127.0.0.1:{port_view}/glb-viewer.html")
    await pg.wait_for_function("window.__viewer", timeout=60000)
    await pg.set_input_files("#fGlb", str(tmp / "sol.glb"))
    await pg.wait_for_function("window.__viewer.model", timeout=60000)
    (tmp / "miroir.json").write_text(json.dumps(MIROIR), encoding="utf-8")
    await pg.set_input_files("#fZones", str(tmp / "miroir.json"))
    await pg.wait_for_function("window.__viewer.getZones().length >= 6", timeout=10000)
    zs_js = await pg.evaluate("window.__viewer.getZones()")
    out_js = await pg.evaluate("window.__viewer.getZones().map(window.__viewer.zoneOut)")
    sub = lambda zs: [{k: z.get(k) for k in CLES if k in z} for z in zs]
    rapport(sub(zs_py) == sub(zs_js), "miroir : zones internes identiques en Python (clean_zones) et en JavaScript (viewer)", (sub(zs_py), sub(zs_js)))
    rapport(out_py == out_js, "miroir : fichier ecrit identique en Python (zone_out) et en JavaScript (zoneOut)", (out_py, out_js))
    ids = [z["id"] for z in zs_js]
    rapport("avec-lien" not in ids and "vide" not in ids and ids.count("defaut") == 1, "projecteur avec action ou sans visuel : refuse", ids)
    d = {z["id"]: z for z in out_js}
    rapport(d["defaut"] == {"id": "defaut", "x": 1, "y": 15, "z": 2, "light": True}, "valeurs par defaut jamais ecrites", d.get("defaut"))
    rapport(d["blanc"] == {"id": "blanc", "x": 0, "y": 10, "z": 0, "light": True}, "couleur blanche, intensite 1, portee 20, demi-angle 35 : rien d'ecrit", d.get("blanc"))
    c = d["complet"]
    rapport(c.get("color") == "#ffaa00" and c.get("intensity") == 2.5 and c.get("range") == 35 and c.get("angle") == 50 and c.get("aim") == [0, 15, 0] and "radius" not in c and "cone" not in c,
            "projecteur complet : couleur en minuscules, intensite, portee, angle, point vise", c)
    h = d["hors"]
    rapport(h.get("intensity") == 20 and h.get("range") == 1 and h.get("angle") == 89 and "color" not in h and "aim" not in h, "valeurs hors limites ramenees aux bornes, couleur et point vise invalides ignores", h)
    r = d["avec-rayon"]
    rapport("radius" not in r and "cone" not in r and "showName" not in r, "radius, cone et showName ne s'ecrivent pas pour un projecteur", r)
    b = d["balaye"]
    rapport(b.get("sweep") == [[0, 0, 0], [10, 0, 0], [10, 0, 10]] and b.get("speed") == 4 and b.get("loop") == "cycle", "balayage : points, vitesse 4 et boucle ecrits", b)
    u = d["un-point"]
    rapport("sweep" not in u and "speed" not in u and "loop" not in u, "balayage d'un seul point : refuse, avec sa vitesse et sa boucle", u)
    o = d["bornes"]
    rapport(o.get("sweep") == [[0, 0, 0], [0, 0, 100000], [3, 3, 3]] and o.get("speed") == 50 and "loop" not in o, "balayage : points invalides ignores, coordonnee ramenee a la borne, vitesse 999 ramenee a 50, boucle inconnue ignoree", o)
    t = d["trop"]
    rapport(len(t.get("sweep", [])) == 64 and t["sweep"][0] == [0, 0, 0] and t["sweep"][63] == [63, 0, 0], "balayage : 64 points au plus (le point invalide du debut ne compte pas)", len(t.get("sweep", [])))
    gr, gn, gv = d.get("groupe", {}), d.get("groupe-nombre", {}), d.get("groupe-vide", {})
    rapport(gr.get("group") == "sc-ne-1" and "group" not in gn and "group" not in gv, "groupe : ramene a minuscules, chiffres, - et _ ; nombre ou groupe vide : rien d'ecrit (1.15.70)", (gr, gn, gv))
    rapport(d["faisceau"].get("beam") == 0 and d["faisceau-fort"].get("beam") == 2 and "beam" not in d["faisceau-normal"], "faisceau : 0 garde, 9 ramene a 2, 1 jamais ecrit (1.17.31)", (d["faisceau"], d["faisceau-fort"]))
    df = d["defauts"]
    rapport("speed" not in df and "loop" not in df, "balayage : vitesse 2 et aller-retour (valeurs par defaut) jamais ecrits", df)
    # aller-retour : on relit ce qu'on a ecrit
    (tmp / "retour.json").write_text(json.dumps(out_js), encoding="utf-8")
    await pg.set_input_files("#fZones", str(tmp / "retour.json"))
    await pg.wait_for_timeout(500)
    zs2 = await pg.evaluate("window.__viewer.getZones()")
    rapport(sub(zs2) == sub(zs_js), "aller-retour : le fichier ecrit se relit en donnant les memes zones", (sub(zs2), sub(zs_js)))
    # 1.15.11 : corps visible des projecteurs (editeur : toujours montre)
    corps = {b["id"]: b for b in await pg.evaluate("(() => { const o = []; window.__viewer.scene.traverse(q => { if (q.userData && q.userData.lightBody) { const d = new q.position.constructor(0, -1, 0).applyQuaternion(q.quaternion); o.push({ id: q.userData.lightBody, r: Math.round(q.geometry.parameters.radiusBottom * 10000) / 10000, c: q.material.color.getHexString(), v: q.visible, d: [d.x, d.y, d.z].map(n => Math.round(n * 1000) / 1000) }); } }); return o; })()")}
    rapport(all(b["v"] for b in corps.values()) and len(corps) == len(zs_js), "viewer : un corps par projecteur, tous visibles dans l'editeur", (len(corps), len(zs_js)))
    rapport(corps["defaut"]["r"] == 0.08 and corps["complet"]["r"] == 0.1265 and corps["hors"]["r"] == 0.3578, "viewer : rayon du corps = 0,08 m x racine de l'intensite (1, 2,5 et 20)", {k: v["r"] for k, v in corps.items()})
    rapport(all(v["c"] == "3a3a3a" for v in corps.values()), "viewer : corps gris fonce, jamais la couleur de la lumiere", {k: v["c"] for k, v in corps.items()})
    rapport(corps["complet"]["d"] == [0.514, -0.514, -0.686], "viewer : le corps regarde vers le point vise", corps["complet"]["d"])
    # 1.15.10 : pose et reglage d'un projecteur dans le viewer
    opts = await pg.evaluate("[...document.querySelectorAll('#zNewType option')].map(o => o.value)")
    rapport("light" in opts, "viewer : « Projecteur » est dans la liste des types de zone", opts)
    n0 = len(await pg.evaluate("window.__viewer.getZones()"))
    cones0 = await pg.evaluate("(() => { let n = 0; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.lightCone) n++; }); return n; })()")
    await pg.evaluate("window.__viewer.toggleWalk()")
    await pg.wait_for_function("window.__viewer.walking", timeout=10000)
    await pg.select_option("#zNewType", "light")
    wp = await pg.evaluate("window.__viewer.getWalk().pos")
    await pg.keyboard.press("p"); await pg.wait_for_timeout(500)
    zl = await pg.evaluate("window.__viewer.getZones()")
    nz = zl[-1] if len(zl) == n0 + 1 else {}
    rapport(len(zl) == n0 + 1 and nz.get("type") == "light" and nz.get("lint") == 3, "viewer : touche P en promenade : un projecteur d'intensite 3 est pose", nz)
    rapport(abs(nz.get("x", 99) - wp[0]) < 0.02 and abs(nz.get("y", 99) - (wp[1] + 4)) < 0.02 and abs(nz.get("z", 99) - wp[2]) < 0.02, "viewer : il est 4 m au-dessus de la position", (nz.get("x"), nz.get("y"), nz.get("z"), wp))
    ai = nz.get("laim") or []
    rapport(len(ai) == 3 and abs(ai[1] - wp[1]) < 0.02 and 2.9 < ((ai[0] - wp[0]) ** 2 + (ai[2] - wp[2]) ** 2) ** 0.5 < 3.1, "viewer : il vise le sol a 3 m devant", ai)
    sortie = await pg.evaluate("(() => { const z = window.__viewer.getZones(); return window.__viewer.zoneOut(z[z.length - 1]); })()")
    rapport(sortie.get("light") is True and sortie.get("intensity") == 3 and sortie.get("aim") == ai and "color" not in sortie and "range" not in sortie and "angle" not in sortie and "yaw" not in sortie, "viewer : fichier ecrit : light, intensity, aim ; rien d'autre que ce qui sert", sortie)
    await pg.evaluate("window.__viewer.toggleWalk()"); await pg.wait_for_timeout(300)
    champ = lambda mot: "(() => { const l = [...document.querySelectorAll('#zoneList details[open] .row')].find(r => r.textContent.startsWith(%r)); return l ? l.querySelector('input') : null; })()" % mot
    async def saisir(mot, val):
        h = await pg.evaluate_handle(champ(mot))
        el = h.as_element()
        if el is None: return False
        await el.fill(str(val)); await el.dispatch_event("change"); await pg.wait_for_timeout(300); return True
    rapport(await pg.evaluate("!!document.querySelector('#zoneList details[open] input[type=color]')"), "viewer : la fiche du projecteur est ouverte, avec un selecteur de couleur")
    rapport(not await pg.evaluate("[...document.querySelectorAll('#zoneList details[open] .row')].some(r => r.textContent.startsWith('Cap'))"), "viewer : pas de champ de cap pour un projecteur")
    ok1 = await saisir("Intensité", 99)
    ok2 = await saisir("Portée", 40)
    ok3 = await saisir("Demi-angle", 3)
    ok4 = await saisir("Point visé : y", 123)
    z2 = (await pg.evaluate("window.__viewer.getZones()"))[-1]
    rapport(ok1 and ok2 and ok3 and ok4 and z2.get("lint") == 20 and z2.get("lrng") == 40 and z2.get("lang") == 5 and z2["laim"][1] == 123, "viewer : saisies de la fiche : intensite 99 ramenee a 20, portee 40, angle 3 ramene a 5, point vise y = 123", z2)
    rapport(await pg.evaluate("[...document.querySelectorAll('#zoneList details[open] input')].some(i => i.value === '20')"), "viewer : la valeur ramenee a la borne est reaffichee")
    cones = await pg.evaluate("(() => { let n = 0; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.lightCone) n++; }); return n; })()")
    rapport(cones == cones0 + 1, "viewer : le cone filaire du faisceau du nouveau projecteur est dans la scene (un de plus)", (cones0, cones))
    await pg.evaluate("(() => { const l = window.__viewer.getZones(); l.splice(l.length - 1, 1); window.__viewer.setZones(l, { editor: true }); })()")
    cones = await pg.evaluate("(() => { let n = 0; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.lightCone) n++; }); return n; })()")
    rapport(cones == cones0, "viewer : zone retiree : le cone disparait", (cones0, cones))
    await pg.select_option("#zNewType", "light")
    await pg.click("#bZoneAdd"); await pg.wait_for_timeout(200)
    await pg.mouse.click(500, 350); await pg.wait_for_timeout(600)
    zc = await pg.evaluate("window.__viewer.getZones()")
    nc = zc[-1] if len(zc) == n0 + 1 else {}
    ac = nc.get("laim") or []
    rapport(nc.get("type") == "light" and len(ac) == 3 and abs(nc["y"] - ac[1] - 4) < 0.02 and abs(nc["x"] - ac[0]) < 0.02 and abs(nc["z"] - ac[2]) < 0.02, "viewer : clic dans la scene : projecteur 4 m au-dessus du point touche, qui est le point vise", nc)
    # 1.15.13 : fiche du balayage dans le viewer
    await pg.select_option("#zNewType", "light")
    await pg.click("#bZoneAdd"); await pg.wait_for_timeout(200)
    await pg.mouse.click(500, 350); await pg.wait_for_timeout(600)
    zl = await pg.evaluate("window.__viewer.getZones()")
    idx = len(zl) - 1
    AIMROW = "[...document.querySelectorAll('#zoneList details[open] .row')].some(r => r.textContent.startsWith('Point visé'))"
    rapport(await pg.evaluate(AIMROW) and await pg.evaluate("!!document.querySelector('#zoneList details[open] textarea')"), "viewer : projecteur sans balayage : champs du point vise et zone de texte du balayage", zl[idx])
    ta = pg.locator("#zoneList details[open] textarea")
    await ta.fill("[0, 1, 2]\n3, 4, 5\n[6.5, 7, 8]"); await ta.dispatch_event("change"); await pg.wait_for_timeout(300)
    zs = (await pg.evaluate("window.__viewer.getZones()"))[idx]
    rapport(zs.get("lswp") == [[0, 1, 2], [3, 4, 5], [6.5, 7, 8]], "viewer : trois points saisis (avec ou sans crochets) pris en compte", zs.get("lswp"))
    rapport(not await pg.evaluate(AIMROW), "viewer : avec un balayage, les champs du point vise fixe disparaissent")
    n1 = await pg.evaluate("(() => { let n = 0; window.__viewer.scene.traverse(o => { if (o.userData && o.userData.lightPath) n++; }); return n; })()")
    rapport(n1 >= 1, "viewer : le trajet est dessine dans l'editeur", n1)
    ok = await saisir("Vitesse", 7)
    sel = await pg.evaluate_handle("[...document.querySelectorAll('#zoneList details[open] .row')].find(r => r.textContent.startsWith('Fin du trajet')).querySelector('select')")
    await sel.as_element().select_option("cycle"); await pg.wait_for_timeout(300)
    zs = (await pg.evaluate("window.__viewer.getZones()"))[idx]
    rapport(ok and zs.get("lspd") == 7 and zs.get("lloop") == "cycle", "viewer : vitesse 7 et boucle", zs)
    hg = (await pg.evaluate_handle("[...document.querySelectorAll('#zoneList details[open] .row')].find(r => r.textContent.startsWith('Groupe')).querySelector('input')")).as_element()
    if hg: await hg.fill("Sc\u00e8ne A"); await hg.dispatch_event("change"); await pg.wait_for_timeout(300)
    zs = (await pg.evaluate("window.__viewer.getZones()"))[idx]
    rapport(hg is not None and zs.get("lgrp") == "sc-ne-a" and (await pg.evaluate("window.__viewer.zoneOut(window.__viewer.getZones()[%d])" % idx)).get("group") == "sc-ne-a", "viewer : champ Groupe, saisi et exporte (1.15.70)", zs.get("lgrp"))
    await ta.fill("[1, 1, 1]"); await ta.dispatch_event("change"); await pg.wait_for_timeout(300)
    zs = (await pg.evaluate("window.__viewer.getZones()"))[idx]
    rapport(len(zs.get("lswp", [])) == 3, "viewer : un seul point : rien n'est change", zs.get("lswp"))
    await pg.mouse.click(520, 330); await pg.wait_for_timeout(400)
    await pg.evaluate("document.querySelectorAll('#zoneList details')[%d] && (document.querySelectorAll('#zoneList details')[%d].open = true)" % (idx, idx))
    for b in await pg.locator("#zoneList details[open] button").all():
        if (await b.text_content()).startswith("Ajouter le dernier"): await b.click(); break
    await pg.wait_for_timeout(400)
    zs = (await pg.evaluate("window.__viewer.getZones()"))[idx]
    rapport(len(zs.get("lswp", [])) == 4, "viewer : « Ajouter le dernier point touche » ajoute un point", zs.get("lswp"))
    for b in await pg.locator("#zoneList details[open] button").all():
        if (await b.text_content()).startswith("Effacer le balayage"): await b.click(); break
    await pg.wait_for_timeout(400)
    zs = (await pg.evaluate("window.__viewer.getZones()"))[idx]
    rapport("lswp" not in zs or zs["lswp"] is None, "viewer : « Effacer le balayage » le retire", zs.get("lswp"))
    rapport(not errs, "viewer : aucune erreur JavaScript", errs)
    await pg.close()


LUMI = """() => { const o = []; window.__v.scene.traverse(q => { if (q.isSpotLight) o.push({ i: q.intensity, p: q.position.toArray(), t: q.target.position.toArray(), d: q.distance, a: q.angle, c: q.color.getHexString() }); }); return o; }"""


def luminance(png):
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("L")
    w, h = im.size
    zone = im.crop((w // 2 - 30, h // 2 - 30, w // 2 + 30, h // 2 + 30))
    px = list(zone.tobytes())
    return sum(px) / len(px)


async def ouvrir(br, url, errs):
    pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600})
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append("console.error " + m.text) if m.type == "error" and "Failed to load resource" not in m.text and "Permissions policy" not in m.text and "404" not in m.text else None)
    await pg.goto(url)
    await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    return pg


async def vue_dessus(pg):
    """camera au-dessus du centre du sol (y = 15 dans le repere de la page), regard vers le bas"""
    await pg.evaluate("(() => { const v = window.__v; v.controls.enabled = false; v.camera.position.set(0.001, 45, 0.001); v.camera.up.set(0, 0, -1); v.camera.lookAt(0, 15, 0); v.camera.updateMatrixWorld(true); 0; })()")
    await pg.wait_for_timeout(700)


async def page_exportee(br, port):
    errs = []
    # 1 projecteur au-dessus du centre, region sombre (--ambient 0)
    pg = await ouvrir(br, f"http://127.0.0.1:{port}/un.html", errs)
    await vue_dessus(pg)
    lums = await pg.evaluate(LUMI)
    rapport(len(lums) == 1, "une zone light : un seul projecteur dans la scene", lums)
    l0 = lums[0] if lums else {}
    rapport(l0.get("i", 0) > 0 and abs(l0.get("a", 0) - 0.6981) < 0.01 and l0.get("d") == 20 and l0.get("p") == [0, 20, 0], "projecteur : intensite > 0, demi-angle 40 degres, portee 20 m, position [0, 20, 0]", l0)
    eclaire = luminance(await pg.screenshot())
    await pg.evaluate("window.__v.setCfg({ spots: false })")
    await pg.wait_for_timeout(900)
    coupe = luminance(await pg.screenshot())
    await pg.evaluate("window.__v.setCfg({ spots: true })")
    await pg.wait_for_timeout(900)
    rallume = luminance(await pg.screenshot())
    rapport(eclaire > coupe + 8, "ambient 0 : le projecteur eclaire le sol (centre plus clair qu'une fois coupe)", (eclaire, coupe))
    rapport(abs(rallume - eclaire) < 2, "spots remis a vrai : l'eclairage revient", (eclaire, rallume))
    await pg.evaluate("window.__v.setCfg({ ambient: 1 })")
    await pg.wait_for_timeout(900)
    plein = luminance(await pg.screenshot())
    await pg.evaluate("window.__v.setCfg({ ambient: 0, spots: false })")
    await pg.wait_for_timeout(900)
    noir = luminance(await pg.screenshot())
    rapport(plein > noir + 20, "ambient 1 : la region est eclairee, ambient 0 sans projecteur : sombre", (plein, noir))
    rapport(not errs, "page exportee (un projecteur) : aucune erreur JavaScript", errs)
    await pg.close()
    # 6 projecteurs : 4 au plus ; ils vont aux 4 zones les plus proches du visiteur
    pg = await ouvrir(br, f"http://127.0.0.1:{port}/six.html", errs)
    await pg.evaluate("window.__v.setCfg({ spotMax: 4 })")
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    await pg.evaluate("window.__v.teleportTo([-20, 15, 0], 0)")
    await pg.wait_for_timeout(900)
    a = await pg.evaluate(LUMI)
    xs_a = sorted(round(q["p"][0]) for q in a if q["i"] > 0)
    rapport(len(a) == 4 and len(xs_a) == 4, "six zones light : quatre projecteurs dans la scene, tous allumes", (len(a), xs_a))
    rapport(xs_a == [-20, -12, -4, 4], "visiteur a x = -20 : les quatre zones les plus proches (x = -20, -12, -4, 4)", xs_a)
    await pg.evaluate("window.__v.teleportTo([20, 15, 0], 0)")
    await pg.wait_for_timeout(900)
    b = await pg.evaluate(LUMI)
    xs_b = sorted(round(q["p"][0]) for q in b if q["i"] > 0)
    rapport(len(b) == 4, "le visiteur se deplace : toujours quatre projecteurs dans la scene (jamais de recompilation)", len(b))
    rapport(xs_b == [-4, 4, 12, 20], "visiteur a x = 20 : les projecteurs ont change de zone (x = -4, 4, 12, 20)", xs_b)
    await pg.evaluate("window.__v.setCfg({ spots: false })")
    await pg.wait_for_timeout(900)
    c = await pg.evaluate(LUMI)
    rapport(len(c) == 4 and all(q["i"] == 0 for q in c), "rendu leger (spots faux) : les quatre projecteurs restent dans la scene, a intensite 0", c)
    rapport(not errs, "page exportee (six projecteurs) : aucune erreur JavaScript", errs)
    await pg.close()
    # 1.15.9 : case « Projecteurs » du cartouche Qualite
    pg = await ouvrir(br, f"http://127.0.0.1:{port}/six.html", errs)
    await pg.evaluate("window.__v.toggleWalk()")
    await pg.wait_for_function("window.__v.walking", timeout=10000)
    await pg.evaluate("window.__v.teleportTo([-20, 15, 0], 0)")
    await pg.wait_for_selector("#qualSpots", state="attached", timeout=10000)
    ST = "[document.getElementById('qualSpots').checked, document.getElementById('qualLight').checked, [...document.querySelectorAll('#qualPanel .qrow')].filter(l => !l.hidden).length]"
    rapport(await pg.evaluate(ST) == [True, False, 4], "six zones light : la case Projecteurs existe (cochee hors rendu leger), quatre cases dans le cartouche", await pg.evaluate(ST))
    await pg.wait_for_timeout(900)
    rapport(sum(1 for q in await pg.evaluate(LUMI) if q["i"] > 0) == 6, "hors rendu leger : les six projecteurs sont allumes (1.17.27)")
    await pg.click("#qualLight"); await pg.wait_for_timeout(900)
    etat = await pg.evaluate(ST)
    rapport(etat == [False, True, 4], "rendu leger coche : la case Projecteurs se decoche", etat)
    rapport(all(q["i"] == 0 for q in await pg.evaluate(LUMI)), "rendu leger : projecteurs a intensite 0")
    await pg.click("#qualSpots"); await pg.wait_for_timeout(900)
    rapport(sum(1 for q in await pg.evaluate(LUMI) if q["i"] > 0) == 4, "rendu leger + case Projecteurs cochee : les quatre projecteurs sont allumes")
    rapport(await pg.evaluate("window.__v.cfg.pixelScale") == 0.5, "... et le rendu leger reste actif (resolution divisee par deux)")
    await pg.reload(); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    await pg.wait_for_selector("#qualSpots", state="attached", timeout=10000)
    etat = await pg.evaluate(ST)
    rapport(etat[:2] == [True, True], "apres rechargement : rendu leger et Projecteurs restent coches (retenus par le navigateur)", etat)
    await pg.click("#qualSpots"); await pg.wait_for_timeout(500)
    rapport(await pg.evaluate("window.__v.cfg.spots") is False, "case Projecteurs decochee : cfg.spots passe a faux")
    await pg.click("#qualLight"); await pg.wait_for_timeout(500)
    etat = await pg.evaluate(ST)
    rapport(etat[:2] == [True, False] and await pg.evaluate("window.__v.cfg.spots") is True, "rendu leger decoche : la case Projecteurs revient a sa valeur par defaut (cochee)", etat)
    rapport(not errs, "cartouche Projecteurs : aucune erreur JavaScript", errs)
    await pg.close()
    # 1.15.13 : balayage : point vise a des instants donnes, puis mouvement reel dans la page
    pg = await ouvrir(br, f"http://127.0.0.1:{port}/balaye.html", errs)
    AIM = lambda i, t: "window.__v.lightAim(%r, %d).map(n => Math.round(n * 100) / 100)" % (i, t)
    att = {("b", 0): [-10, 15, 0], ("b", 2500): [0, 15, 0], ("b", 5000): [10, 15, 0], ("b", 7500): [0, 15, 0], ("b", 10000): [-10, 15, 0], ("b", 40000 * 3 + 2500): [0, 15, 0],
           ("c", 0): [0, 15, 20], ("c", 1000): [5, 15, 20], ("c", 2000): [10, 15, 20], ("c", 4000): [10, 15, 30], ("c", 5414): [5, 15, 25], ("c", 6828): [0, 15, 20]}
    mal = []
    for (i, t), v in att.items():
        r = await pg.evaluate(AIM(i, t))
        if any(abs(r[k] - v[k]) > 0.05 for k in range(3)): mal.append((i, t, r, v))
    rapport(not mal, "balayage : point vise aux bons endroits (aller-retour 2 points ; boucle 3 points avec retour au premier ; plusieurs periodes)", mal)
    rapport(await pg.evaluate("window.__v.lightAim('inconnu', 0)") is None, "balayage : lightAim d'une zone inconnue : rien")
    await pg.wait_for_timeout(800)
    MV = """(() => { const o = {}; window.__v.scene.traverse(q => { if (q.isSpotLight && Math.abs(q.position.z) < 1) { const t = q.target.position, p = q.position, d = [t.x - p.x, t.y - p.y, t.z - p.z], n = Math.hypot(...d); o.l = d.map(v => v / n); o.x = t.x; }
      if (q.userData && q.userData.lightBody === 'b') { const w = new q.position.constructor(0, -1, 0).applyQuaternion(q.quaternion); o.b = [w.x, w.y, w.z]; } }); return o; })()"""
    # trois mesures sur 900 ms ; avec deux, un demi-tour entre elles peut ramener le point presque au meme endroit (8,04 puis 8,23 observes)
    m1 = await pg.evaluate(MV); await pg.wait_for_timeout(450); m3 = await pg.evaluate(MV); await pg.wait_for_timeout(450); m2 = await pg.evaluate(MV)
    xs = [m1["x"], m3["x"], m2["x"]]
    rapport(max(xs) - min(xs) > 1 and all(-10.01 <= x <= 10.01 for x in xs), "balayage : le point vise du projecteur bouge dans la page, sans sortir du trajet", xs)
    rapport(all(abs(m2["l"][k] - m2["b"][k]) < 0.06 for k in range(3)), "balayage : le corps du projecteur regarde le point vise du moment", (m2["l"], m2["b"]))
    rapport(not errs, "page : balayage : aucune erreur JavaScript", errs)
    await pg.close()
    # 1.15.12 : corps des projecteurs dans la page exportee : case de Reglages, la touche T ne les concerne pas
    pg = await ouvrir(br, f"http://127.0.0.1:{port}/six.html", errs)
    VIS = "(() => { const o = []; window.__v.scene.traverse(q => { if (q.userData && q.userData.lightBody) o.push(q.visible); }); return o; })()"
    await pg.evaluate("localStorage.removeItem('glb2html_visitor'); localStorage.removeItem('glb2html_cones')"); await pg.reload(); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000)
    v0 = await pg.evaluate(VIS)
    rapport(len(v0) == 6 and all(v0), "page : six projecteurs, six corps visibles au depart", v0)
    await pg.keyboard.press("t"); await pg.wait_for_timeout(300)
    v1 = await pg.evaluate(VIS)
    rapport(len(v1) == 6 and all(v1), "page : la touche T ne masque pas les corps des projecteurs", v1)
    await pg.keyboard.press("t"); await pg.wait_for_timeout(200)
    await pg.click("#optsBtn"); await pg.wait_for_timeout(300)
    rapport(await pg.evaluate("(() => { const c = document.getElementById('visSpotBody'); return !!c && !c.parentNode.hidden && c.checked; })()"), "page : Reglages montre la case « Corps des projecteurs », cochee")
    await pg.click("#visSpotBody"); await pg.wait_for_timeout(300)
    v2 = await pg.evaluate(VIS)
    rapport(len(v2) == 6 and not any(v2), "page : decocher la case masque les six corps", v2)
    await pg.reload(); await pg.wait_for_function("document.getElementById('msg') === null", timeout=60000); await pg.wait_for_timeout(500)
    v3 = await pg.evaluate(VIS)
    rapport(len(v3) == 6 and not any(v3), "page : le choix est retenu apres rechargement", v3)
    await pg.click("#optsBtn"); await pg.wait_for_timeout(300)
    await pg.click("#visSpotBody"); await pg.wait_for_timeout(300)
    v4 = await pg.evaluate(VIS)
    rapport(len(v4) == 6 and all(v4), "page : recocher la case les reaffiche", v4)
    rapport(not errs, "page : corps des projecteurs : aucune erreur JavaScript", errs)
    await pg.close()
    # aucune zone light : aucun projecteur, pas de case
    pg = await ouvrir(br, f"http://127.0.0.1:{port}/zero.html", errs)
    n = len(await pg.evaluate(LUMI))
    rapport(n == 0, "sans zone light : aucun projecteur dans la scene", n)
    await pg.wait_for_timeout(1500)
    await pg.click("#optsBtn"); await pg.wait_for_timeout(300)
    rapport(await pg.evaluate("(() => { const c = document.getElementById('visSpotBody'); return !c || c.parentNode.hidden; })()"), "sans zone light : pas de case « Corps des projecteurs » dans Reglages")
    rapport(await pg.evaluate("document.getElementById('qualSpots')") is None and await pg.evaluate("document.querySelectorAll('#qualPanel .qrow').length") == 3, "sans zone light : pas de case Projecteurs (trois cases comme avant)")
    await pg.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir()
    sol_glb(tmp / "sol.glb")
    (tmp / "un.json").write_text(json.dumps([{"id": "p", "light": True, "pos": [0, 20, 0], "aim": [0, 15, 0], "angle": 40, "intensity": 3}]), encoding="utf-8")
    six = [{"id": f"p{i}", "light": True, "pos": [-20 + 8 * i, 18, 0], "aim": [-20 + 8 * i, 15, 0]} for i in range(6)]
    (tmp / "six.json").write_text(json.dumps(six), encoding="utf-8")
    balaye = [{"id": "b", "light": True, "pos": [0, 18, 0], "sweep": [[-10, 15, 0], [10, 15, 0]], "speed": 4},
              {"id": "c", "light": True, "pos": [0, 18, 20], "sweep": [[0, 15, 20], [10, 15, 20], [10, 15, 30]], "speed": 5, "loop": "cycle"}]
    (tmp / "balaye.json").write_text(json.dumps(balaye), encoding="utf-8")
    (tmp / "zero.json").write_text(json.dumps([{"id": "s", "arrival": True, "x": 0, "y": 15, "z": 0}]), encoding="utf-8")

    def fabriquer(nom, zones, *extra):
        out = site / nom
        r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "sol.glb"), "-o", str(out), "--zones", str(zones), "--no-sea", *extra, *vend], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        if r.returncode:
            sys.exit(f"[ECHEC] generation {nom}\n{r.stdout}{r.stderr}")
        out.write_text(out.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
        return r.stdout
    fabriquer("un.html", tmp / "un.json", "--ambient", "0")
    fabriquer("six.html", tmp / "six.json")
    fabriquer("zero.html", tmp / "zero.json")
    fabriquer("balaye.html", tmp / "balaye.json")
    r = subprocess.run([sys.executable, str(DIST / "glb2html.py"), "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    rapport("--ambient" in r.stdout, "option --ambient dans l'aide de glb2html.py")
    g = charger_python()
    zs_py, out_py, msgs = miroir_python(g)
    codes = sorted(set(m[0] for m in msgs))
    rapport("combo" in codes and "ignored" in codes and "unknown" in codes and "empty" in codes, "messages Python : combo, ignored, unknown, empty", msgs)
    proc_site, port = serveur(site)
    proc_view, port_view = serveur(DIST)
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            await page_exportee(br, port)
            await viewer(br, port_view, zs_py, out_py)
            await br.close()
    finally:
        proc_site.kill(); proc_view.kill()
    print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({echecs})"))
    sys.exit(1 if echecs else 0)


asyncio.run(main())
