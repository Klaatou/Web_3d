#!/usr/bin/env python3
"""Tests 1.16.13 : tools/scripts_oar.py, liste de tous les scripts des OAR et de ce que la page reprend. Pas de convoar.

OAR fabrique : un objet par sorte d'effet (porte qui s'ouvre, porte non comprise, vehicule, lampe au clic, lampe de nuit, texte, siege, teleporteur, lien, diaporama, danse, vendeur, menu), fonctions
en commentaire, objet trop haut, parcelle avec sa radio, objet illisible, archive abimee. CSV, textes des scripts, page HTML dans Chromium (bilan, filtres, recherche, liens qui ouvrent la region).
Lancer : python tests/scripts_oar.py (apres python build.py)"""
import csv, io, json, math, struct, sys, tarfile
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

TP = 'default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), "grille.exemple.org:8002:Atoll", <1,2,3>, <0,0,0>); } }'
CARTE = 'default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), cible, <1,2,3>, <0,0,0>); } }'
LIEN = 'default { touch_start(integer n) { llLoadURL(llDetectedKey(0), "Voir", "https://exemple.org/page?a=1&b=2"); } }  // voir http://creativecommons.org/licenses/by/4.0/'
DIAPO = 'default { state_entry() { llSetTimerEvent(5); } timer() { llSetTexture(llGetInventoryName(0, i++), 0); } }'
DANSE = 'default { run_time_permissions(integer p) { llStartAnimation("danse 1"); } }'
VEND = 'default { touch_start(integer n) { llGiveInventory(llDetectedKey(0), "Cadeau"); } }'
PORTE = 'default { touch_start(integer n) { llSetRot(ZERO_ROTATION); } }'
COMM = '// llLoadURL(k, "x", "https://exemple.org/non");\n/* osNpcCreate( */ default { state_entry() { llSay(0, "http://pas-un-commentaire // ici"); } }'


MENU = 'default { touch_start(integer n) { llDialog(llDetectedKey(0), "Choisir la couleur du mur", ["Rouge"], -5); } }'
SIEGE = 'default { state_entry() { llSitTarget(<10,0,900>, ZERO_ROTATION); } }'
LAMPE = 'default { touch_start(integer n) { llPlaySound("Clic", 1.0); llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1,1,1>, 1.0, 10.0, 0.5]); } }'
PORTE2 = 'default { touch_start(integer n) { llPlaySound("Grince", 1.0); llSetRot(ZERO_ROTATION); } }'


PIVOT = """integer ouverte = FALSE; tourne(float a) { llSetLocalRot(llEuler2Rot(<0, 0, a * DEG_TO_RAD>) * llGetLocalRot()); }
default { touch_start(integer n) { if (ouverte) tourne(90); else tourne(-90); ouverte = !ouverte; } }"""
VOITURE = 'default { state_entry() { llSitTarget(<0,0,1>, ZERO_ROTATION); llSetVehicleType(VEHICLE_TYPE_CAR); } control(key i, integer a, integer b) { llSetRot(ZERO_ROTATION); } }'
NUIT = 'default { state_entry() { llSetTimerEvent(60); } timer() { vector s = llGetSunDirection(); if (s.z < 0) llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1,1,1>, 1.0, 10.0, 0.5]); else llSetPrimitiveParams([PRIM_POINT_LIGHT, FALSE, <1,1,1>, 1.0, 10.0, 0.5]); } }'
TEXTE = 'default { state_entry() { llSetText("Bonjour", <1,1,1>, 1.0); } }'
MUET2 = 'default { link_message(integer s, integer n, string m, key k) { llSetTimerEvent(0); } }'


def oar(path):
    def met(nom, b):
        i = tarfile.TarInfo(nom); i.size = len(b); t.addfile(i, io.BytesIO(b))
    v = lambda n, a: "<%s>%s</%s>" % (n, "".join("<%s>%s</%s>" % (c, x, c) for c, x in zip("XYZW", a)), n)
    k = 0
    with tarfile.open(path, "w:gz") as t:
        def objet(nom, script, inv=(), desc="", plus="", z=25):
            nonlocal k
            k += 1; u, a = "%08d-0000-4000-8000-000000000001" % k, "%08d-0000-4000-8000-000000000002" % k
            met("assets/%s_script.lsl" % a, script.encode())
            it = "".join("<TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><ItemID><UUID>%s</UUID></ItemID><InvType>0</InvType><Name>%s</Name><Type>%d</Type></TaskInventoryItem>" % (x, x, n, ty) for n, x, ty in [("s", a, 10)] + list(inv))
            met("objects/o_%d__%s.xml" % (k, u), ("<SceneObjectGroup><RootPart><SceneObjectPart><UUID><UUID>%s</UUID></UUID><Name>%s</Name><Description>%s</Description><TaskInventory>%s</TaskInventory><LinkNum>0</LinkNum>%s%s%s%s</SceneObjectPart></RootPart><OtherParts /></SceneObjectGroup>" % (
                u, nom, desc, it, plus + v("GroupPosition", (20 + k, 40, z)), v("OffsetPosition", (0, 0, 0)), v("RotationOffset", (0, 0, 0, 1)), v("Scale", (1, 1, 1)))).encode())
        n1, n2, c1 = "10000000-0000-4000-8000-00000000000a", "10000000-0000-4000-8000-00000000000b", "20000000-0000-4000-8000-00000000000c"
        met("assets/%s_notecard.txt" % c1, b"Linden text version 2\n{\nLLEmbeddedItems version 1\n{\ncount 0\n}\nText length 36\nautre.exemple.org:9000:Vallee\nbla bla\n}\n\0")
        objet("Portail", TP); objet("Portail a carte", CARTE, [("config", c1, 7)], "troisieme.exemple.org:8002:Lac")
        objet("Panneau &lt;b&gt;gras&lt;/b&gt;", LIEN); objet("Cadre", DIAPO, [("photo 1", n1, 0), ("photo 2", n2, 0)]); objet("Cadre vide", DIAPO)
        objet("Boule", DANSE, [("danse 1", n1, 20)]); objet("Boule", DANSE, [("danse 1", n1, 20)]); objet("=Vendeur", VEND, [("Cadeau", n1, 6)]); objet("Porte", PORTE); objet("Muet", COMM); objet("Mur", MENU); objet("Lampe", LAMPE, [("Clic", n1, 1)]); objet("Porte sonore", PORTE2)
        objet("Porte battante", PIVOT); objet("Voiture", VOITURE, (), "", v("SitTargetPosition", (0, 0, 1))); objet("Panneau TP", SIEGE, (), "", v("SitTargetPosition", (10, 0, 900))); objet("Veilleuse", NUIT); objet("Pancarte", TEXTE, (), "", "<Text>Bonjour</Text>"); objet("Pancarte vide", TEXTE)
        objet("Relais", MUET2); objet("Manege", PIVOT); objet("Perchee", LIEN, z=12800)
        met("objects/casse__x.xml", b"<SceneObjectGroup><TaskInventoryItem>"); met("landdata/a.xml", b"<LandData><Name>Plage</Name><MusicURL>http://radio.exemple.org:8000/</MusicURL><MediaURL></MediaURL></LandData>")


def glb(path, noeuds):
    """un GLB de cubes : {nom: place}"""
    p = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; f = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
    b = b"".join(struct.pack("<3f", *q) for q in p) + struct.pack("<36H", *f)
    g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(noeuds)))}], "nodes": [{"name": n, "mesh": 0, "translation": t, "scale": {"Sol": [200, 1, 200], "Tronc": [0.4, 8, 1.5]}.get(n, [1, 1, 1])} for n, t in noeuds], "buffers": [{"byteLength": len(b)}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}], "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 96}, {"buffer": 0, "byteOffset": 96, "byteLength": 72}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": [-.5] * 3, "max": [.5] * 3}, {"bufferView": 1, "componentType": 5123, "count": 36, "type": "SCALAR"}]}
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)


os.environ["SCRIPTS_OAR_REGLAGES"] = str(tmp / "reglages.json")
src, site = tmp / "oars", tmp / "site"; (src / "sous").mkdir(parents=True); site.mkdir(); oar(src / "Atoll.oar"); (src / "sous" / "Abime.oar").write_bytes(b"pas une archive")
glb(tmp / "Atoll.glb", [("Portail", [21, 25, -40]), ("Sol", [60, 22.5, -90]), ("Loin", [120, 3, -200]), ("Autre", [60, 8, -90]), ("Tronc", [19.4, 26, -40])])
c = subprocess.run([sys.executable, str(DIST / "glb2html.py"), str(tmp / "Atoll.glb"), "--shared-shell", str(site / "index.html"), "-o", str(site / "Atoll" / "Atoll.html"), "--rotate", "90"] + vend, stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
rapport(c.returncode == 0, "region d'essai fabriquee", (c.stdout + c.stderr).decode("utf-8", "replace")[-500:])
r = subprocess.run([sys.executable, str(ROOT / "tools" / "scripts_oar.py"), str(src), "--site", str(site), "--textes", "lampes au clic", "--sortie", str(tmp / "liste.html")], stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8")); s = (r.stdout + r.stderr).decode("utf-8", "replace")
rapport(r.returncode == 0 and "Abime : OAR illisible" in s, "OAR abime : dit, sans arreter la liste", s)
deux = subprocess.run([sys.executable, str(ROOT / "tools" / "scripts_oar.py")], stdin=subprocess.DEVNULL, capture_output=True, cwd=str(tmp), env=dict(os.environ, PYTHONIOENCODING="utf-8")); s2 = (deux.stdout + deux.stderr).decode("utf-8", "replace")
rapport(deux.returncode == 0 and "1 OAR inchange(s), deja lu(s) ; 1 a lire" in s2 and "Atoll :" not in s2 and str(tmp / "liste.html") in s2, "sans parametre : dossiers retenus, OAR inchange pas relu", s2)
avant = (tmp / "liste.csv").read_bytes(); os.utime(src / "Atoll.oar", (1, 1))
trois = subprocess.run([sys.executable, str(ROOT / "tools" / "scripts_oar.py")], stdin=subprocess.DEVNULL, capture_output=True, cwd=str(tmp), env=dict(os.environ, PYTHONIOENCODING="utf-8")); s2 = trois.stdout.decode("utf-8", "replace")
rapport("Atoll : repris" in s2 and (tmp / "liste.csv").read_bytes() == avant, "OAR change : relu, meme liste", s2)
L = list(csv.reader(open(tmp / "liste.csv", encoding="utf-8-sig", newline=""), delimiter=";"))[1:]; par = {}
for x in L: par.setdefault(x[3], {})[x[1]] = x
def est(objet, effet, etat, det=None):
    x = par.get(objet, {}).get(effet); return bool(x) and x[2] == etat and (det is None or det in x[7])
for objet, effet, etat, det in [("Portail", "Téléporteurs", "Non repris", "grille.exemple.org:8002:Atoll"), ("Portail a carte", "Téléporteurs", "Non repris", "autre.exemple.org:9000:Vallee | troisieme.exemple.org:8002:Lac"), ("Cadre", "Diaporamas et panneaux qui changent", "Non repris", "photo 1 | photo 2"),
                                ("Boule", "Danses, poses et animations", "En partie", "danse 1"), ("'=Vendeur", "Vendeurs et distributeurs", "Non repris", "Cadeau"), ("Mur", "Menus au clic", "Non repris", "Choisir la couleur du mur"), ("Lampe", "Lampes au clic", "Non repris", None),
                                ("Porte battante", "Portes et parties mobiles au clic", "Repris", None), ("Porte", "Portes et parties mobiles au clic", "Non repris", None), ("Manege", "Objets qui bougent au clic ou à l'approche", "Non repris", None), ("Voiture", "Véhicules", "En partie", None), ("Voiture", "Places assises", "Repris", None), ("Panneau TP", "Téléporteurs", "Repris", None), ("Veilleuse", "Lampes de nuit", "Repris", None),
                                ("Pancarte", "Textes flottants", "Repris", None), ("Pancarte vide", "Textes flottants", "Non repris", None), ("Relais", "Autres scripts", "Sans objet", None), ("Muet", "Autres scripts", "Sans objet", None), ("Plage", "Musique et média des parcelles", "Non repris", "musique : http://radio.exemple.org:8000/")]:
    rapport(est(objet, effet, etat, det), "%s : %s, %s" % (objet, effet, etat), par.get(objet))
x = par.get("Panneau <b>gras</b>", {}).get("Liens vers une page web"); rapport(x and x[7] == "https://exemple.org/page?a=1&b=2" and x[5] == "s", "lien : adresse, sans celle de la licence ; nom du script", x)
rapport("Portes et parties mobiles au clic" not in par["Voiture"] and "Lampes au clic" not in par["Veilleuse"], "une voiture n'est pas une porte, une lampe de nuit n'est pas une lampe au clic", (par["Voiture"], par["Veilleuse"]))
rapport("10000 m" in par["Perchee"]["Liens vers une page web"][6], "objet trop haut : retire a la conversion, c'est dit", par.get("Perchee"))
rapport(par["Boule"]["Danses, poses et animations"][4].count("|") == 1, "deux objets pareils : une ligne, deux places", par.get("Boule"))
t = (tmp / "liste.txt").read_text(encoding="utf-8"); rapport(LAMPE in t and PIVOT not in t and t.startswith("===== s : 1 objet(s)"), "--textes : les scripts demandes seulement", t[:300])
h = (tmp / "liste.html").read_text(encoding="utf-8"); rapport("<b>gras" not in h and "1 objet(s) illisible(s)" in h, "page : noms proteges, objet illisible compte")
http, port = serveur(site)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
    br = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); pg = br.new_page(); err = []; pg.on("pageerror", lambda e: err.append(str(e)))
    pg.goto((tmp / "liste.html").as_uri()); pg.wait_for_selector("#b tr"); n = pg.locator("#b tr").count()
    rapport(n == len(L) and not err, "page : autant de lignes que le CSV, sans erreur", (n, len(L), err))
    pg.locator("#t button", has_text="Portes et parties mobiles au clic").click(); rapport(pg.locator("#b tr").count() == 3, "clic dans le bilan : l'effet seul", pg.locator("#b").inner_text())
    pg.select_option("#s", label="● Repris"); rapport(pg.locator("#b tr").count() == 1 and "Porte battante" in pg.locator("#b").inner_text(), "filtre par etat", pg.locator("#b").inner_text())
    pg.click("#z"); pg.fill("#m", "grille.exemple"); pg.wait_for_timeout(400); rapport(pg.locator("#b tr").count() == 1, "recherche dans les details", pg.locator("#b").inner_text())
    pg.fill("#a", f"http://127.0.0.1:{port}/index.html"); pg.locator("#a").blur(); u = pg.locator("#b td a").first.get_attribute("href")
    pg.reload(); pg.wait_for_selector("#b tr"); rapport(pg.input_value("#a").endswith(f":{port}/index.html"), "adresse du site gardee d'une ouverture a l'autre", pg.input_value("#a"))
    if os.environ.get("CAPTURE"): pg.click("#z"); pg.screenshot(path=os.environ["CAPTURE"])
    c = (site / "index.html").read_text(encoding="utf-8"); k = "const viewer = createViewer("; assert k in c; (site / "index.html").write_text(c.replace(k, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    pg = br.new_page(viewport={"width": 900, "height": 600}); pg.goto(u); pg.wait_for_function("window.__v && window.__v.model", timeout=60000); pg.wait_for_timeout(1500)
    o = pg.evaluate("(() => { const v = window.__v; let q = null; v.model.updateMatrixWorld(true); v.model.traverse(o => { if (o.name === 'Portail') q = o; }); const e = q.matrixWorld.elements; return [e[12], e[13], e[14]]; })()"); a = [float(x) for x in u.split("#pos=")[1].split("&")[0].split(",")]; w = pg.evaluate("[window.__v.getWalk().pos, window.__v.getWalk().yaw, !!window.__v.scene.getObjectByName('lookMark')]"); dx, dz = o[0] - w[0][0], o[2] - w[0][2]
    rapport(w[2] and 1.8 < (dx * dx + dz * dz) ** .5 < 4.8 and abs(-math.sin(w[1]) * dz + math.cos(w[1]) * dx) < 0.05 and abs(dx) > 0.8, "un tronc cache l'objet : l'avatar est mis ailleurs, tourne vers lui, avec la fleche", (o, w))
    rapport(abs(o[0] - a[0]) < 0.06 and abs(o[1] + 1 - a[1]) < 0.06 and abs(o[2] + 3 - a[2]) < 0.06, "lien : region tournee et centree par la page, arrivee a 3 m de l'objet", (o, u))
    br.close()
http.kill()
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
