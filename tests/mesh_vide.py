#!/usr/bin/env python3
"""Meshes vides de convoar (1.15.116) : convoar ecrit parfois un mesh sans « primitives » (mesh vide de l'OAR : uniqueHash = SHA-256 du vide).
glTF exige au moins une primitive par mesh : three.js (« Cannot read properties of undefined (reading 'length') ») et Blender (« couldn't parse ») refusent tout le fichier.
oar2glb.py (drop_empty_meshes) retire ces meshes, enleve le mesh des noeuds qui s'en servaient (leurs enfants restent) et renumerote les autres meshes ;
drop_empty_children retire les listes children vides (laissees par le retrait des prims invisibles), interdites aussi par glTF.
Aucun vrai OAR, aucun convoar : glTF synthetique. Lancer : python tests/mesh_vide.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import contextlib, copy, io, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb as T  # noqa: E402

bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)))


def prim(a):
    return {"attributes": {"POSITION": a}, "indices": a + 1, "material": 0}


VIDE = {"extras": {"uniqueHash": "E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855"}}
g = {
    "meshes": [{"name": "m0", "primitives": [prim(0)]}, copy.deepcopy(VIDE), {"name": "m2", "primitives": [prim(2)]}, {"name": "m3", "primitives": []}, {"name": "m4", "primitives": [prim(4)]}],
    "nodes": [
        {"name": "banc", "mesh": 0},
        {"name": "nonne", "mesh": 1, "children": [2]},
        {"name": "table", "mesh": 2},
        {"name": "nonne", "mesh": 1, "skin": 0, "weights": [0.5]},
        {"name": "vide2", "mesh": 3},
        {"name": "arbre", "mesh": 4},
        {"name": "groupe", "children": [0, 5]},
    ],
}
out = io.StringIO()
with contextlib.redirect_stdout(out):
    n = T.drop_empty_meshes(g)
log = out.getvalue()
rapport(n == 2, "deux meshes vides retirés (sans « primitives », et liste vide)", n)
rapport([m.get("name") for m in g["meshes"]] == ["m0", "m2", "m4"], "les autres meshes restent, dans l'ordre", [m.get("name") for m in g["meshes"]])
rapport(all(m.get("primitives") for m in g["meshes"]), "chaque mesh restant a au moins une primitive")
rapport([nd.get("mesh") for nd in g["nodes"]] == [0, None, 1, None, None, 2, None], "noeuds renumérotés, mesh retiré des noeuds qui utilisaient un mesh vide", [nd.get("mesh") for nd in g["nodes"]])
rapport(g["nodes"][1].get("children") == [2], "les enfants d'un noeud au mesh vide restent")
rapport("skin" not in g["nodes"][3] and "weights" not in g["nodes"][3], "skin et weights retirés avec le mesh vide")
rapport(len(g["nodes"]) == 7 and g["nodes"][6]["children"] == [0, 5], "aucun noeud retiré (les indices de noeuds ne changent pas)")
rapport("[mesh vide] 2" in log and "nonne" in log and "vide2" in log, "ligne du journal : nombre et noms des objets", log.strip())

# second passage : rien a faire, rien d'ecrit
out = io.StringIO()
with contextlib.redirect_stdout(out):
    n2 = T.drop_empty_meshes(g)
rapport(n2 == 0 and out.getvalue() == "", "second passage : rien à retirer, journal muet", (n2, out.getvalue()))

# GLB sans aucun mesh vide : inchange
g2 = {"meshes": [{"primitives": [prim(0)]}], "nodes": [{"mesh": 0}]}
avant = copy.deepcopy(g2)
with contextlib.redirect_stdout(io.StringIO()):
    n3 = T.drop_empty_meshes(g2)
rapport(n3 == 0 and g2 == avant, "glTF sans mesh vide : inchangé")

# seul mesh vide : tableau vide garde (les etapes suivantes, terrain compris, y ajoutent leurs meshes)
g3 = {"meshes": [{}], "nodes": [{"name": "seul", "mesh": 0}]}
with contextlib.redirect_stdout(io.StringIO()):
    T.drop_empty_meshes(g3)
rapport(g3["meshes"] == [] and "mesh" not in g3["nodes"][0], "dernier mesh vide retiré, tableau des meshes gardé pour les étapes suivantes")

# glTF sans meshes ni nodes : aucune erreur
with contextlib.redirect_stdout(io.StringIO()):
    rapport(T.drop_empty_meshes({}) == 0, "glTF sans meshes ni nodes : aucune erreur")

# listes children vides (1.15.116, meme classe : glTF invalide)
g4 = {"nodes": [{"name": "p", "children": []}, {"name": "q", "children": [0]}, {"name": "r"}]}
rapport(T.drop_empty_children(g4) == 1 and "children" not in g4["nodes"][0] and g4["nodes"][1]["children"] == [0] and "children" not in g4["nodes"][2],
        "liste children vide retirée, les autres intactes", g4)
g5 = {"nodes": [{"name": "racine", "children": [1]}, {"name": "feuille", "mesh": 0}], "meshes": [{"primitives": [prim(0)]}], "scenes": [{"nodes": [0]}]}
with contextlib.redirect_stdout(io.StringIO()):
    T.remove_node(g5, 1)
T.drop_empty_children(g5)
rapport("children" not in g5["nodes"][0], "retrait du dernier enfant (prim invisible) puis passe finale : plus de liste vide", g5["nodes"][0])

# appele dans la chaine de conversion, avant la reparation et avant l'ecriture du GLB
src = (ROOT / "tools" / "oar2glb.py").read_text(encoding="utf-8")
i_chk, i_pack = src.find("    check(g)\n    drop_empty_meshes(g)"), src.find("    drop_empty_meshes(g)\n    drop_empty_children(g)")
rapport(i_chk > 0 and i_pack > i_chk, "appel après la lecture du glTF de convoar et juste avant l'écriture du GLB")

print("RÉSULTAT : " + ("tout est passé" if not bad else f"{bad} échec(s)"))
sys.exit(1 if bad else 0)
