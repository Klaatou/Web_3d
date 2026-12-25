#!/usr/bin/env python3
"""Tests 1.16.19 : tools/portes_ouvertes.py : portes enregistrees ouvertes. Pas de convoar.

OAR fabrique : porte ouverte devant son encadrement (murs tournes de 2,2 degres, comme le moulin d'Island of Peace), la meme fermee, porte entre deux murs, ouverte et fermee, porte ouverte
rabattue le long d'un mur, porte d'un autre objet que la maison, porte seule, coulissante, pivot au bord de la piece. Etat, angle, CSV, page, liens, reglages retenus.
Lancer : python tests/portes_ouvertes.py"""
import csv, io, json, math, os, sys, tarfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

TOURNE = """integer ouverte = FALSE; tourne(float a) { llSetLocalRot(llEuler2Rot(<0, 0, a * DEG_TO_RAD>) * llGetLocalRot()); }
default { touch_start(integer n) { if (ouverte) tourne(-90); else tourne(90); ouverte = !ouverte; } }  // door"""
GLISSE = "integer o; default { touch_start(integer n) { if (o) llSetPos(llGetLocalPos() - <1.5,0,0>); else llSetPos(llGetLocalPos() + <1.5,0,0>); o = !o; } }  // door"
S = {"%08d-0000-4000-8000-0000000000aa" % i: s for i, s in enumerate((TOURNE, GLISSE))}; T1, G1 = S


def oar(path, objets):
    def met(nom, b): i = tarfile.TarInfo(nom); i.size = len(b); t.addfile(i, io.BytesIO(b))
    v = lambda n, a: "<%s>%s</%s>" % (n, "".join("<%s>%s</%s>" % (c, x, c) for c, x in zip("XYZW", a)), n); k = 0
    with tarfile.open(path, "w:gz") as t:
        for u, s in S.items(): met("assets/%s_script.lsl" % u, s.encode())
        for parts in objets:
            x = []; g = parts[0][1]
            for i, (nom, c, yaw, taille, *sc) in enumerate(parts):      # pieces donnees en position du monde ; racine jamais tournee
                k += 1; it = "".join("<TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><ItemID><UUID>%s</UUID></ItemID><InvType>10</InvType><Name>door</Name><Type>10</Type></TaskInventoryItem>" % (u, u) for u in sc)
                x.append("<SceneObjectPart><UUID><UUID>%08d-0000-4000-8000-000000000001</UUID></UUID><Name>%s</Name><TaskInventory>%s</TaskInventory><LinkNum>%d</LinkNum>%s%s%s%s</SceneObjectPart>" % (k, nom, it, i + 1 if len(parts) > 1 else 0,
                         v("GroupPosition", g), v("OffsetPosition", [a - b for a, b in zip(c, g)] if i else (0, 0, 0)), v("RotationOffset", (0, 0, math.sin(math.radians(yaw) / 2), math.cos(math.radians(yaw) / 2))), v("Scale", taille)))
            met("objects/o_%d.xml" % k, ("<SceneObjectGroup><RootPart>%s</RootPart><OtherParts>%s</OtherParts></SceneObjectGroup>" % (x[0], "".join("<Part>%s</Part>" % q for q in x[1:]))).encode())


def murs(x, y, yaw=0.0):      # deux murs de part et d'autre d'un trou de 1,2 m
    u = (math.cos(math.radians(yaw)), math.sin(math.radians(yaw))); return [("Mur", (x + s * 2.6 * u[0], y + s * 2.6 * u[1], 21.5), yaw, (4, 0.3, 3)) for s in (-1, 1)]
def cadre(x, y, yaw=0.0): return ("Cadre", (x, y, 21.3), yaw, (1.6, 0.3, 2.8))
def porte(nom, x, y, yaw, *plus): return (nom, (x, y, 21.2), yaw, (1.2, 0.1, 2.4), *(plus or (T1,)))


bord = lambda x, y, yaw: (x + 0.6 * math.cos(math.radians(yaw)), y + 0.6 * math.sin(math.radians(yaw)))
rab = bord(120, 40, 0)
src, site = tmp / "oars", tmp / "site"; src.mkdir(); site.mkdir()
oar(src / "Portes.oar", [
    [("Sol", (20, 20, 19.9), 0, (10, 10, 0.2)), cadre(20, 20, 92.2), porte("Ouverte cadre", 20, 20, 0)],
    [("Sol", (40, 20, 19.9), 0, (10, 10, 0.2)), cadre(40, 20, 2.2), porte("Fermee cadre", 40, 20, 0)],
    [("Sol", (60, 20, 19.9), 0, (10, 10, 0.2)), *murs(60, 20, 90), porte("Ouverte murs", 60, 20, 0)],
    [("Sol", (80, 20, 19.9), 0, (10, 10, 0.2)), *murs(80, 20), porte("Fermee murs", 80, 20, 0)],
    [("Sol", (100, 20, 19.9), 0, (10, 10, 0.2)), cadre(100, 20)], [porte("Fermee a part", 100, 20, 0)],
    [("Sol", (20, 60, 19.9), 0, (10, 10, 0.2)), cadre(20, 60, 90)], [porte("Ouverte a part", 20, 60, 0)],
    # pivot au bord : la piece fait 2,4 m, seule une moitie est pleine ; l'encadrement est a 60 cm du pivot
    [("Sol", (40, 60, 19.9), 0, (10, 10, 0.2)), ("Cadre", (40, 60.6, 21.3), 90, (1.6, 0.3, 2.8)), ("Ouverte bord", (40, 60, 21.2), 0, (2.4, 0.1, 2.4), T1)],
    [("Sol", (60, 60, 19.9), 0, (10, 10, 0.2)), porte("Seule", 60, 60, 0)],
    [("Sol", (80, 60, 19.9), 0, (10, 10, 0.2)), cadre(80, 60), porte("Glisse", 80, 60, 0, G1)],
])
(src / "Casse.oar").write_bytes(b"pas une archive")
(tmp / "r.json").write_text(json.dumps({"oars": str(src), "site": str(site), "adresse": "https://exemple.org/index.html"}), encoding="utf-8")
d = site / "Portes"; d.mkdir(); (d / "Portes.config.json").write_text('{"tiles": "x.tiles.json", "rotate": 90}', encoding="utf-8")
r = subprocess.run([sys.executable, str(ROOT / "tools" / "portes_ouvertes.py")], cwd=str(tmp), stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8", SCRIPTS_OAR_REGLAGES=str(tmp / "r.json"))); s = (r.stdout + r.stderr).decode("utf-8", "replace")
rapport(r.returncode == 0 and "Casse : ERREUR" in s, "sans parametre : dossiers retenus ; OAR abime : dit, sans arreter la liste", s)
L = {x["Objet"]: x for x in csv.DictReader(open(tmp / "portes_ouvertes.csv", encoding="utf-8-sig", newline=""), delimiter=";")}
for n, e, ang in (("Ouverte cadre", "Ouverte", 92.2), ("Fermee cadre", "Fermée", None), ("Ouverte murs", "Ouverte", 90), ("Fermee murs", "Fermée", None), ("Fermee a part", "Fermée", None), ("Ouverte a part", "Ouverte", 90), ("Ouverte bord", "Ouverte", 90), ("Seule", "Inconnue", None), ("Glisse", "Inconnue", None)):
    x = L.get(n); rapport(x and x["Etat"] == e and (ang is None or abs(float(x["Angle qui ferme"]) - ang) < 0.2), "%s : %s" % (n, e), x)
rapport(L.get("Fermee cadre", {}).get("Ecart") == "2.2", "porte fermee mal alignee : ecart de 2,2 degres", L.get("Fermee cadre"))
h = (tmp / "portes_ouvertes.html").read_text(encoding="utf-8"); rapport("https://exemple.org/index.html?region=Portes/Portes#pos=-20.0,22.2,-17.0,0&amp;look=-20.0,21.2,-20.0" in h, "page : lien devant la porte, region tournee", h[-700:])
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
