#!/usr/bin/env python3
"""Tests 1.15.259 : parties souples des OAR (PathCurve 128).

Verifie :
1.  oar2glb.phantom_partie : une partie souple (PathCurve 128) est fantome, meme sans drapeau Phantom ; une partie droite sans drapeau reste solide ;
2.  oar2glb.souple_partie : None hors PathCurve 128 ; FlexiEntry faux ou absent : valeurs par defaut de la visionneuse (2, 1, 2, 0,3, 0) ; FlexiEntry vrai :
    valeurs lues et bornees (sections 0 a 3, tension, frottement, vent 0 a 10, gravite -10 a 10) ; gravite negative gardee ; force propre passee en repere
    glTF (X, Z, -Y), sans -0,0 ;
3.  oar2glb.souples_ecrire : extras.flexi sur le noeud de chaque partie souple, autres extras gardes, rien sur les parties droites, marque asset.extras.flexi,
    partie sans noeud comptee ; rien d'ecrit sans partie souple.
Non teste : vrai OAR converti par convoar, page (elle ne plie pas encore les souples). Lancer : python tests/souples_oar.py
"""
import json, os, sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

sys.path.insert(0, str(ROOT / "tools"))
import oar2glb


def partie(flags=None, curve=None, flexi=None):
    s = "<SceneObjectPart>"
    if flags is not None:
        s += "<Flags>%s</Flags>" % flags
    if curve is not None or flexi is not None:
        s += "<Shape>"
        if curve is not None:
            s += "<PathCurve>%s</PathCurve>" % curve
        for k, v in (flexi or {}).items():
            s += "<%s>%s</%s>" % (k, v, k)
        s += "</Shape>"
    return ET.fromstring(s + "</SceneObjectPart>")


def test_lecture():
    print("--- 1. phantom_partie")
    rapport(oar2glb.phantom_partie(partie(curve=128)), "partie souple sans drapeau Phantom : fantome")
    rapport(oar2glb.phantom_partie(partie("Phantom", curve=16)), "partie droite avec Phantom : fantome")
    rapport(not oar2glb.phantom_partie(partie("None", curve=16)) and not oar2glb.phantom_partie(partie()), "partie droite sans Phantom : solide")

    print("--- 2. souple_partie")
    DEF = {"s": 2, "t": 1.0, "d": 2.0, "g": 0.3, "w": 0.0, "f": [0.0, 0.0, 0.0]}
    rapport(oar2glb.souple_partie(partie(curve=16)) is None and oar2glb.souple_partie(partie()) is None, "hors PathCurve 128 : None")
    rapport(oar2glb.souple_partie(partie(curve=128)) == DEF, "FlexiEntry absent : valeurs par defaut de la visionneuse", oar2glb.souple_partie(partie(curve=128)))
    p = oar2glb.souple_partie(partie(curve=128, flexi={"FlexiEntry": "False", "FlexiSoftness": 3, "FlexiWind": 5}))
    rapport(p == DEF, "FlexiEntry faux : valeurs par defaut, parametres de l'OAR ignores", p)
    p = oar2glb.souple_partie(partie(curve=128, flexi={"FlexiEntry": "true", "FlexiSoftness": 3, "FlexiTension": 6, "FlexiDrag": 4.5,
                                                       "FlexiGravity": -0.7, "FlexiWind": 0.5, "FlexiForceX": 1, "FlexiForceY": 2, "FlexiForceZ": 3}))
    rapport(p == {"s": 3, "t": 6.0, "d": 4.5, "g": -0.7, "w": 0.5, "f": [1.0, 3.0, -2.0]}, "valeurs lues, gravite negative gardee, force en repere glTF", p)
    p = oar2glb.souple_partie(partie(curve=128, flexi={"FlexiEntry": "true", "FlexiSoftness": 7, "FlexiTension": 50, "FlexiDrag": -1,
                                                       "FlexiGravity": -30, "FlexiWind": 99, "FlexiForceX": "x"}))
    rapport(p == {"s": 3, "t": 10.0, "d": 0.0, "g": -10.0, "w": 10.0, "f": [0.0, 0.0, 0.0]}, "valeurs bornees comme la visionneuse, nombre illisible : defaut", p)
    rapport("-0.0" not in json.dumps(p), "aucune valeur -0,0 dans le JSON", json.dumps(p))


def test_ecriture():
    print("--- 3. souples_ecrire")
    U = ["%08d-0000-0000-0000-000000000000" % k for k in range(4)]
    F = {"s": 3, "t": 1.0, "d": 2.0, "g": 2.0, "w": 0.2, "f": [0.0, 0.0, 0.0]}
    g = {"asset": {"version": "2.0"}, "nodes": [{"name": "Racine " + U[0], "children": [1], "extras": {"phantom": False}}, {"name": "Voile " + U[1]},
                                                {"name": "Seul " + U[2]}]}

    def pt(u, nom, fl, pos=(0, 0, 0)):
        return {"uuid": u, "name": nom, "mesh": None, "wpos": list(pos), "gpos": [0, 0, 0], "rot": None, "flexi": fl}
    scan = {"groups": [{"parts": [pt(U[0], "Racine", None), pt(U[1], "Voile", F), pt(U[3], "Absente", F, (90, 90, 0))]}, {"parts": [pt(U[2], "Seul", None)]}]}
    res = oar2glb.souples_ecrire(g, scan)
    rapport(res == (1, 1), "1 partie souple ecrite, 1 sans noeud", res)
    rapport(g["nodes"][1].get("extras") == {"flexi": F}, "extras.flexi sur le noeud de la partie souple", g["nodes"][1].get("extras"))
    rapport(g["nodes"][0].get("extras") == {"phantom": False} and "extras" not in g["nodes"][2], "parties droites : rien d'ajoute, autres extras gardes",
            [n.get("extras") for n in g["nodes"]])
    rapport(g["asset"]["extras"].get("flexi") == 1, "marque asset.extras.flexi", g["asset"].get("extras"))
    g["nodes"][1]["extras"]["flexi"]["s"] = 0
    rapport(F["s"] == 3, "le noeud recoit une copie des parametres (pas le dictionnaire du releve)")
    g2 = {"asset": {"version": "2.0"}, "nodes": [{"name": "x " + U[2]}]}
    rapport(oar2glb.souples_ecrire(g2, {"groups": [{"parts": [pt(U[2], "x", None)]}]}) == (0, 0) and "extras" not in g2["asset"], "aucune partie souple : rien d'ecrit")


test_lecture()
test_ecriture()
sys.exit(1 if h37.bad else 0)
