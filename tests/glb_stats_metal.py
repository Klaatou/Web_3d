#!/usr/bin/env python3
"""Test 1.15.84 : glb-stats.py --metal (liste des matériaux métalliques ou brillants). Hors navigateur.

Vérifie : seuil 0,05 (comme la page) ; facteur absent = 1 (règle de glTF) ; origine (brillance Faible / Moyenne / Élevée d'OpenSim, autre) ;
image de la texture de base ; objets qui utilisent le matériau avec leur position X, Y, Z d'OpenSim (glTF X, Z, -Y), parent compris ;
liste limitée à 8 objets puis « et N autre(s) » ; tri par valeur décroissante ; GLB sans métal : une ligne qui le dit ; en français et en anglais.

Lancer : python tests/glb_stats_metal.py
"""
import json, os, pathlib, struct, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)), flush=True)


def glb(chemin, j):
    js = json.dumps(j).encode()
    js += b" " * (-len(js) % 4)
    chemin.write_bytes(b"glTF" + struct.pack("<II", 2, 20 + len(js)) + struct.pack("<I4s", len(js), b"JSON") + js)


def lancer(f, lang):
    env = dict(os.environ, WEB3D_LANG=lang, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "glb-stats.py"), str(f), "--metal"], capture_output=True, env=env, timeout=120)
    return r.returncode, r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


def pbr(v):
    return {"pbrMetallicRoughness": {"metallicFactor": v}}


mats = [dict(pbr(0), name="mat"), dict(pbr(0.25), name="faible"), dict(pbr(0.5), name="moyen"), {"name": "sans_pbr"}, dict(pbr(0.04), name="presque"),
        {"name": "eleve", "pbrMetallicRoughness": {"metallicFactor": 0.75, "baseColorTexture": {"index": 1}}}]
meshes = [{"primitives": [{"attributes": {"POSITION": 0}, "material": i}]} for i in range(len(mats))]
meshes.append({"primitives": [{"attributes": {"POSITION": 0}, "material": 1}, {"attributes": {"POSITION": 0}, "material": 2}]})   # 6 : deux matériaux
nodes = [{"name": "Socle", "translation": [10, 5, -20], "children": [1]}, {"name": "Lampe", "mesh": 6, "translation": [1, 2, 0]},
         {"name": "Brut", "mesh": 3, "translation": [100, 0, -50]}, {"name": "Neon", "mesh": 5, "translation": [7, 8, -9]}, {"name": "Mur", "mesh": 0}]
for k in range(10):
    nodes.append({"name": "Vitre%02d" % k, "mesh": 1, "translation": [k, 0, 0]})
j = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0, 2, 3, 4] + list(range(5, 15))}], "nodes": nodes, "meshes": meshes, "materials": mats,
     "accessors": [{"count": 3, "type": "VEC3", "componentType": 5126, "min": [0, 0, 0], "max": [1, 1, 1]}], "textures": [{"source": 0}, {"source": 3}],
     "images": [{"mimeType": "image/png"}] * 4}

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    f = tmp / "Atoll.glb"
    glb(f, j)
    rc, out = lancer(f, "fr")
    L = out.splitlines()
    rapport(rc == 0 and L and L[0].startswith("[métal] 4 matériau(x) sur 6 avec un facteur métallique supérieur à 0.05"), "titre : 4 matériaux au-dessus de 0,05 (0,04 et 0 exclus)", out)
    noms = [l.split("«")[1].split("»")[0].strip() for l in L if l.startswith("matériau ")]
    rapport(noms == ["sans_pbr", "eleve", "moyen", "faible"], "tri par valeur décroissante ; facteur absent = 1", noms)
    def bloc(nom):
        i = next((k for k, l in enumerate(L) if "« %s »" % nom in l), None)
        if i is None:
            return []
        b = [L[i]]
        for l in L[i + 1:]:
            if not l.startswith("    "):
                break
            b.append(l)
        return b
    b = bloc("sans_pbr")
    rapport(b and "métal 1.00 (autre valeur : matériau PBR, ou GLB d'une autre source) ; image - ; 1 objet(s)" in b[0] and b[1:] == ["    Brut : (100.0, 50.0, 0.0)"],
            "matériau sans facteur : autre valeur, pas d'image, position OpenSim (glTF X, Z, -Y)", b)
    b = bloc("eleve")
    rapport(b and "métal 0.75 (brillance Élevée d'OpenSim) ; image #3 ; 1 objet(s)" in b[0] and b[1:] == ["    Neon : (7.0, 9.0, 8.0)"], "brillance Élevée, image de la texture de base", b)
    b = bloc("moyen")
    rapport(b and "(brillance Moyenne d'OpenSim)" in b[0] and b[1:] == ["    Lampe : (11.0, 20.0, 7.0)"], "brillance Moyenne ; enfant : position avec celle du parent", b)
    b = bloc("faible")
    rapport(b and "(brillance Faible d'OpenSim)" in b[0] and "11 objet(s)" in b[0] and len(b) == 10 and b[-1] == "    … et 3 autre(s)", "brillance Faible : 11 objets, 8 listés puis « et 3 autre(s) »", b)
    rc, out = lancer(f, "en")
    rapport(rc == 0 and out.startswith("[metal] 4 material(s) out of 6") and "(OpenSim shininess Low)" in out and "    … and 3 more" in out, "en anglais", out[:400])
    for m in j["materials"]:
        m["pbrMetallicRoughness"] = {"metallicFactor": 0}
    glb(f, j)
    rc, out = lancer(f, "fr")
    rapport(rc == 0 and out.strip() == "[métal] aucun matériau métallique ou brillant : la page ne proposera pas les reflets", "GLB sans métal : une ligne", out)

print("\n" + ("TOUT EST BON" if not bad else "%d ECHEC(S)" % bad))
sys.exit(1 if bad else 0)
