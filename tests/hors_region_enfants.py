#!/usr/bin/env python3
"""Parties d'objet hors region (1.15.117) : un OAR peut contenir une partie de lien (prim enfant) a une position aberrante (9,8e31 m, Green Valley).
drop_far ne controlait que les noeuds racines de la scene : la partie restait, l'emprise de la region devenait immense et la page ne
montrait rien (en un seul GLB comme en tuiles), alors que Blender affiche le reste. drop_far applique maintenant la meme regle a chaque noeud enfant,
en position monde ; la partie part avec ses propres enfants, le reste de l'objet reste. Aucun vrai OAR : glTF synthetique.
Lancer : python tests/hors_region_enfants.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import contextlib, io, math, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb as T  # noqa: E402

bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


ROT_Y90 = [0.0, math.sqrt(0.5), 0.0, math.sqrt(0.5)]   # quart de tour autour de la verticale glTF
g = {
    "scenes": [{"nodes": [0, 5, 7]}],
    "nodes": [
        {"name": "maison", "translation": [100.0, 20.0, -100.0], "children": [1, 2, 4]},   # 0 racine dans la region
        {"name": "porte", "translation": [1.0, 0.0, 0.0]},                                 # 1 enfant normal
        {"name": "Primitive", "translation": [256.4, 259.6, 9.837419e+31], "children": [3]},  # 2 enfant aberrant (Z = 9,8e31)
        {"name": "poignee", "translation": [0.1, 0.0, 0.0]},                               # 3 petit-enfant de l'aberrant
        {"name": "outside rocks small", "translation": [87.3, 4.561947e+19, -212.9]},      # 4 enfant aberrant en hauteur
        {"name": "pont", "translation": [500.0, 20.0, -100.0], "rotation": ROT_Y90, "children": [6]},  # 5 racine pres du bord
        {"name": "rambarde", "translation": [-50.0, 0.0, 0.0]},                            # 6 local hors region (x -50), monde dans la region apres rotation
        {"name": "terrain", "translation": [0.0, 0.0, 0.0], "extras": {"terrain": True}, "children": [8]},  # 7 terrain
        {"name": "patch", "translation": [0.0, -9.0e9, 0.0], "extras": {"terrain": True}},  # 8 patch de terrain : jamais retire
    ],
}
out = io.StringIO()
with contextlib.redirect_stdout(out):
    n = T.drop_far(g, 600.0, (512.0, 512.0))
log = out.getvalue()
rapport(n == 2, "deux parties aberrantes retirées (position, hauteur)", (n, log))
rapport(g["nodes"][0]["children"] == [1], "la maison garde sa porte, perd ses deux parties aberrantes", g["nodes"][0].get("children"))
rapport(g["scenes"][0]["nodes"] == [0, 5, 7], "aucune racine retirée", g["scenes"][0]["nodes"])
rapport(g["nodes"][5]["children"] == [6], "enfant contrôlé en position monde (rotation du parent), pas en position locale", g["nodes"][5].get("children"))
rapport(g["nodes"][7]["children"] == [8], "patch de terrain jamais retiré", g["nodes"][7].get("children"))
rapport("[hors région] node 2 'Primitive'" in log and "[hors région] node 4 'outside rocks small'" in log, "ligne du journal par partie retirée", log.strip())
rapport("node 3" not in log, "le petit-enfant part avec sa partie, sans ligne à part")

# racine hors region : comportement inchange
g2 = {"scenes": [{"nodes": [0]}], "nodes": [{"name": "loin", "translation": [5000.0, 0.0, -10.0], "children": [1]}, {"name": "x", "translation": [0.0, 0.0, 0.0]}]}
with contextlib.redirect_stdout(io.StringIO()):
    n2 = T.drop_far(g2, 600.0, (256.0, 256.0))
rapport(n2 == 1 and g2["scenes"][0]["nodes"] == [], "racine hors région : retirée comme avant", (n2, g2["scenes"]))

# region saine : rien ne change
g3 = {"scenes": [{"nodes": [0]}], "nodes": [{"name": "a", "translation": [10.0, 5.0, -10.0], "children": [1]}, {"name": "b", "translation": [2.0, 1.0, 3.0]}]}
with contextlib.redirect_stdout(io.StringIO()):
    n3 = T.drop_far(g3, 600.0, (256.0, 256.0))
rapport(n3 == 0 and g3["nodes"][0]["children"] == [1], "région saine : rien retiré")

# valeur non finie : retiree aussi
g4 = {"scenes": [{"nodes": [0]}], "nodes": [{"name": "a", "translation": [10.0, 5.0, -10.0], "children": [1]}, {"name": "inf", "translation": [float("inf"), 0.0, 0.0]}]}
with contextlib.redirect_stdout(io.StringIO()):
    n4 = T.drop_far(g4, 600.0, (256.0, 256.0))
rapport(n4 == 1 and g4["nodes"][0]["children"] == [], "position infinie : partie retirée", (n4, g4["nodes"][0]))

# 1.16.15 : en altitude et a cote : gardes et marques ; ancienne mega-region : rien de marque a cote
def noeud(x, y, z): return {"name": "o", "translation": [float(x), float(y), float(z)]}
g5 = {"scenes": [{"nodes": list(range(20))}], "nodes": [noeud(10 + k, 20, -10) for k in range(16)] + [noeud(300, 20, -10), noeud(100, 4000, -100), noeud(100, 10001, -100), noeud(1400, 20, -10)]}
with contextlib.redirect_stdout(io.StringIO()):
    n5 = T.drop_far(g5, 10000.0, (256.0, 256.0))
far = [(k, x["extras"]["far"]) for k, x in enumerate(g5["nodes"]) if "extras" in x]
rapport(n5 == 2 and far == [(16, 1), (17, 2)] and g5["scenes"][0]["nodes"] == list(range(18)), "altitude (4000 m) et cote (300 m) : gardes et marques ; 10001 m et 1400 m : retires", (n5, far))
g6 = {"scenes": [{"nodes": list(range(12))}], "nodes": [noeud(10 + k, 20, -10) for k in range(8)] + [noeud(500 + k, 20, -10) for k in range(4)]}
with contextlib.redirect_stdout(io.StringIO()):
    n6 = T.drop_far(g6, 10000.0, (256.0, 256.0))
rapport(n6 == 0 and not any("extras" in x for x in g6["nodes"]), "mega-region annoncee trop petite : tout est garde, rien n'est marque a cote", n6)

print("RÉSULTAT : " + ("tout est passé" if not bad else f"{bad} échec(s)"))
sys.exit(1 if bad else 0)
