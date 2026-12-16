#!/usr/bin/env python3
"""ou_est.py : LECTURE SEULE. Donne la position (x, y, z de la page : celles de la ligne d'etat) d'un objet nomme dans les tuiles d'une region,
avec l'adresse a ouvrir pour s'y poser.

Usage :
    python ou_est.py DOSSIER_TUILES --nom "fireplace flames"
Affiche jusqu'a 6 noeuds : tuile, nom, x y z, et le fragment  #pos=x,y,z  a ajouter a l'adresse de la region
(index.html?region=NOM/NOM#pos=x,y,z : le visiteur est pose a cet endroit, 2 m au-dessus de l'objet). Python 3.8 ou plus.
"""
import argparse
import glob
import json
import os
import struct
import sys


def lire(chemin):
    with open(chemin, "rb") as f:
        b = f.read(20)
        if len(b) < 20 or b[0:4] != b"glTF":
            raise ValueError("pas un GLB")
        jl = struct.unpack_from("<I", b, 12)[0]
        if b[16:20] != b"JSON":
            raise ValueError("structure GLB inattendue")
        return json.loads(f.read(jl).decode("utf-8"))


def mat_noeud(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = n.get("translation", [0, 0, 0])
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    s = n.get("scale", [1, 1, 1])
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[0][0] * s[0], r[0][1] * s[1], r[0][2] * s[2], t[0]],
            [r[1][0] * s[0], r[1][1] * s[1], r[1][2] * s[2], t[1]],
            [r[2][0] * s[0], r[2][1] * s[1], r[2][2] * s[2], t[2]],
            [0, 0, 0, 1]]


def produit(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def main():
    ap = argparse.ArgumentParser(description="Position d'un objet nomme dans les tuiles (lecture seule).")
    ap.add_argument("dossier")
    ap.add_argument("--nom", required=True)
    a = ap.parse_args()
    nom = a.nom.lower()
    n = 0
    for chemin in sorted(glob.glob(os.path.join(a.dossier, "T_*.glb"))):
        try:
            g = lire(chemin)
        except (ValueError, OSError, struct.error):
            continue
        nd = g.get("nodes", [])
        pere = {}
        for i, x in enumerate(nd):
            for c in x.get("children", []):
                pere[c] = i
        for i, x in enumerate(nd):
            if x.get("mesh") is None or nom not in (x.get("name") or "").lower():
                continue
            m, j, k = mat_noeud(x), i, 0
            while j in pere and k < 50:
                j = pere[j]
                m = produit(mat_noeud(nd[j]), m)
                k += 1
            px, py, pz = m[0][3], m[1][3], m[2][3]
            print("%s : %s  x %.1f  y %.1f  z %.1f   ->  #pos=%.1f,%.1f,%.1f" % (os.path.basename(chemin), (x.get("name") or "")[:40], px, py, pz, px, py + 2, pz))
            n += 1
            if n >= 6:
                return 0
    if not n:
        print("Aucun noeud nomme ainsi dans ces tuiles.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
