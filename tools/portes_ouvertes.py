# -*- coding: utf-8 -*-
"""Cherche, region par region, les portes enregistrees OUVERTES dans les OAR (1.16.19). Ne modifie rien, ne lance pas convoar.

Usage : python portes_ouvertes.py          (dossiers et adresse retenus par scripts_oar.py)
        python portes_ouvertes.py "dossier_des_oar" [--site "dossier_du_site"] [--adresse URL] [--sortie portes_ouvertes.html] [--region MOT]

Une porte est comparee aux pieces voisines (encadrement, murs), dans sa position de l'OAR puis dans l'autre position que son script lui donne. Quatre etats :
  Ouverte  : dans l'autre position elle remplit un encadrement, ou prolonge les murs de chaque cote ; pas dans celle de l'OAR. Angle : la rotation exacte qui la ferme.
  Fermee   : c'est la position de l'OAR qui convient. Ecart : angle entre la porte et son encadrement (0 : bien alignee).
  Douteuse : les deux positions conviennent autant, ou une seule piece voisine le dit.
  Inconnue : aucune piece voisine a la bonne place (maison d'une seule piece, portail isole), porte coulissante ou a plusieurs mouvements.
Ecrit une page HTML, avec un lien vers chaque porte, et le meme tableau en CSV (separateur point-virgule)."""
import argparse
import collections
import concurrent.futures
import contextlib
import csv
import html
import io
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oar2glb  # noqa: E402
import scripts_oar  # noqa: E402

ETATS = ("Ouverte", "Douteuse", "Inconnue", "Fermée")
PAS = 4.0      # m : cases de recherche des pieces voisines


def piece(p, rac, i):
    """piece verticale et mince (battant, mur, encadrement) : (centre x, y, z, direction de la largeur en degres, largeur, epaisseur, hauteur), ou None"""
    if not p.get("scale") or not p.get("wpos") or not all(math.isfinite(v) for v in list(p["scale"]) + list(p["wpos"])):
        return None
    q = oar2glb._rn(p["rot"] or (0, 0, 0, 1))
    if i:
        q = oar2glb._rm(oar2glb._rn(rac["rot"] or (0, 0, 0, 1)), q)
    axes = [oar2glb._rv(q, a) for a in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    h = max(range(3), key=lambda k: abs(axes[k][2]))
    if abs(axes[h][2]) < 0.97:
        return None
    a, b = [k for k in range(3) if k != h]
    if p["scale"][a] < p["scale"][b]:
        a, b = b, a
    return (*p["wpos"], math.degrees(math.atan2(axes[a][1], axes[a][0])) % 180, p["scale"][a], p["scale"][b], p["scale"][h])


def ecart(a, b):
    """angle signe entre deux directions, a 180 degres pres : -90 a 90"""
    return (b - a + 90) % 180 - 90


def note(porte, voisins):
    """(note, angle a corriger) d'un battant dans une position : 3 : il remplit un encadrement ; 2 : il prolonge un mur de chaque cote ; 1 : d'un seul cote ; 0 : rien"""
    x, y, z, d, w, e, h = porte
    mieux = (0, 0.0)
    # le pivot est au milieu de la piece : battant entier, ou une seule moitie (l'autre est vide : porte coupee, ou mesh fait pour tourner autour de son bord)
    for l, m in ((w, 0.0), (w / 2, w / 4), (w / 2, -w / 4)):
        u = (math.cos(math.radians(d)), math.sin(math.radians(d)))
        cx, cy = x + u[0] * m, y + u[1] * m
        cotes = {}
        for vx, vy, vz, vd, vw, ve, vh in voisins:
            dev = ecart(d, vd)
            if abs(dev) > 12 or ve > 0.8 or min(z + h / 2, vz + vh / 2) - max(z - h / 2, vz - vh / 2) < 0.5 * h:
                continue
            long, trav = (vx - cx) * u[0] + (vy - cy) * u[1], abs(-(vx - cx) * u[1] + (vy - cy) * u[0])
            if trav > 0.35 + ve / 2:
                continue
            if 0.8 * l <= vw <= 2.0 * l + 0.4 and abs(long) <= 0.3 + 0.15 * l and vh <= 2 * h and vh >= 0.7 * h:
                mieux = max(mieux, (3, dev), key=lambda n: (n[0], -abs(n[1])))
            trou = abs(long) - (l + vw) / 2
            if -0.35 <= trou <= 0.3 and vw >= 0.3:
                cotes.setdefault(long > 0, dev)
        if cotes:
            mieux = max(mieux, (len(cotes), cotes.get(True, cotes.get(False))), key=lambda n: n[0])
    return mieux


def portes(scan, haut=10000.0):
    """[(etat, objet, place, angle qui ferme ou None, ecart d'alignement ou None, explication)]"""
    with contextlib.redirect_stdout(io.StringIO()):
        j, _ = oar2glb.portes_json(scan, scan["size"], haut)
    if not j:
        return []
    pieces, par, cases = {}, collections.defaultdict(list), collections.defaultdict(list)
    for grp in scan["groups"]:
        for i, p in enumerate(grp["parts"]):
            w = p.get("wpos")
            if not w or not all(math.isfinite(v) and abs(v) < 1e6 for v in w):
                continue
            v = piece(p, grp["parts"][0], i)
            par[(p["name"] or "", round(w[0], 2), round(w[1], 2), round(w[2], 2))].append((id(p), v))
            if v and not p["invisible"] and v[4] >= 0.3 and v[6] >= 1.2:
                pieces[id(p)] = v
                r = v[4] / 2 + 1
                for cx in range(int((w[0] - r) // PAS), int((w[0] + r) // PAS) + 1) if r < 60 else ():
                    for cy in range(int((w[1] - r) // PAS), int((w[1] + r) // PAS) + 1):
                        cases[(cx, cy)].append(id(p))
    trouve = lambda q: next((x for dx in (0, .01, -.01) for dy in (0, .01, -.01) for x in par.get((q["n"], round(q["p"][0] + dx, 2), round(-q["p"][2] + dy, 2), round(q["p"][1], 2)), [])), (None, None))
    battants = {trouve(q)[0] for d in j["doors"] for m in d["moves"] for q in m["parts"]}
    out = []
    for d in j["doors"]:
        cand = [(v[4] * v[6], v, m, q) for m in d["moves"] for q in m["parts"] for _, v in [trouve(q)] if v]
        q0 = d["moves"][0]["parts"][0]
        lieu = lambda q: (round(q["p"][0], 1), round(-q["p"][2], 1), round(q["p"][1], 1))
        if not cand:
            out.append(("Inconnue", q0["n"], lieu(q0), None, None, "battant qui n'est pas droit et vertical"))
            continue
        _, v, m, q = max(cand, key=lambda c: c[0])
        k = m["k"][-1]
        tourne = math.degrees(2 * math.atan2(k[5], k[7]))
        tourne = (tourne + 180) % 360 - 180
        if abs(k[4]) + abs(k[6]) > 0.05 or not 30 <= abs(tourne) <= 175:
            out.append(("Inconnue", q["n"], lieu(q), None, None, "coulissante, ou trop petit mouvement" if abs(tourne) < 30 else "ne tourne pas autour de la verticale"))
            continue
        c, rx, ry = m["c"], v[0] - m["c"][0], v[1] + m["c"][2]
        co, si = math.cos(math.radians(tourne)), math.sin(math.radians(tourne))
        autre = (c[0] + k[1] + co * rx - si * ry, -c[2] - k[3] + si * rx + co * ry, v[2] + k[2], (v[3] + tourne) % 180, *v[4:])
        vois = [pieces[i] for i in {i for p in (v, autre) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for i in cases.get((int(p[0] // PAS) + dx, int(p[1] // PAS) + dy), ())} - battants]
        a, b = note(v, vois), note(autre, vois)
        dit = {3: "un encadrement", 2: "un mur de chaque côté", 1: "un mur d'un seul côté", 0: "rien"}
        if a[0] == b[0] == 0:
            out.append(("Inconnue", q["n"], lieu(q), None, None, "aucune pièce voisine à sa place"))
        elif b[0] >= 2 and b[0] > a[0]:
            out.append(("Ouverte", q["n"], lieu(q), round(tourne + b[1], 1), None, "l'autre position trouve " + dit[b[0]] + ", celle de l'OAR : " + dit[a[0]]))
        elif a[0] >= 2 and a[0] > b[0]:
            out.append(("Fermée", q["n"], lieu(q), None, round(a[1], 1), "trouve " + dit[a[0]]))
        else:
            out.append(("Douteuse", q["n"], lieu(q), round(tourne + b[1], 1), round(a[1], 1), "position de l'OAR : " + dit[a[0]] + " ; autre position : " + dit[b[0]]))
    return out


def lire_un(f):
    t0 = time.time()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            scan = oar2glb.oar_scan_lire(f)
        return portes(scan), "", time.time() - t0
    except Exception as x:                    # une region ne doit pas arreter la liste
        return [], "%s : %s" % (type(x).__name__, x), time.time() - t0


def lien(r, adresse, p):
    """adresse qui ouvre la region devant ce point : meme calcul que la page de scripts_oar.py"""
    if not r:
        return ""
    nom, tour, cx, cy, cz = r
    x, z = p[0], -p[1]
    for _ in range(tour):
        x, z, cx, cz = z, -x, cz, -cx
    v = (x - cx, p[2] - cy, z - cz)
    return "%s?region=%s/%s#pos=%.1f,%.1f,%.1f,0&look=%.1f,%.1f,%.1f" % (adresse, nom, nom, v[0], v[1] + 1, v[2] + 3, *v)


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("oars", nargs="?", help="dossier des OAR, ou un seul fichier (defaut : celui retenu par scripts_oar.py)")
    ap.add_argument("--site", help="dossier du site : un lien par porte (defaut : celui retenu par scripts_oar.py)")
    ap.add_argument("--adresse", help="adresse du site pour ces liens (defaut : celle retenue par scripts_oar.py)")
    ap.add_argument("--sortie", default="portes_ouvertes.html", help="page a ecrire ; le CSV porte le meme nom (defaut : %(default)s, dans le dossier courant)")
    ap.add_argument("--region", default="", help="seulement les OAR dont le nom contient ce mot")
    a = ap.parse_args()
    try:
        with open(scripts_oar.REGLAGES, encoding="utf-8") as f:
            avant = json.load(f)
    except (OSError, ValueError):
        avant = {}
    a.oars, a.site, a.adresse = a.oars or avant.get("oars"), avant.get("site", "") if a.site is None else a.site, a.adresse or avant.get("adresse") or scripts_oar.ADRESSE
    if not a.oars or not os.path.exists(a.oars):
        sys.exit("[ERREUR] dossier des OAR introuvable : " + str(a.oars))
    l = [f for f in scripts_oar.oars(a.oars) if a.region.lower() in os.path.basename(f).lower()]
    if not l:
        sys.exit("[ERREUR] aucun OAR dans " + a.oars)
    nom_de = lambda f: os.path.basename(f).rsplit(".", 1)[0]
    faits = {}
    with concurrent.futures.ProcessPoolExecutor(min(4, len(l), max(1, (os.cpu_count() or 2) // 2))) as ex:
        attente = {ex.submit(lire_un, f): f for f in l}
        for i, q in enumerate(concurrent.futures.as_completed(attente), 1):
            f = attente[q]
            try:
                r, err, sec = q.result()
            except Exception as x:            # processus arrete par le systeme (memoire)
                r, err, sec = [], "%s : %s" % (type(x).__name__, x), 0
            faits[f] = r
            n = collections.Counter(x[0] for x in r)
            print("[%d/%d] %s : %s (%.0f s)" % (i, len(l), nom_de(f), "ERREUR " + err if err else ", ".join("%d %s" % (n[e], e.lower()) for e in ETATS if n[e]) or "aucune porte", sec), flush=True)
    lignes = []
    for f in l:
        r = scripts_oar.region_du_site(a.site, f) if a.site and faits[f] else None
        lignes += [(nom_de(f), *x, lien(r, a.adresse, x[2])) for x in faits[f]]
    lignes.sort(key=lambda x: (ETATS.index(x[1]), x[0].lower()))
    base = os.path.abspath(a.sortie)
    base = base[:-5] if base.lower().endswith(".html") else base
    tete, total = ["Region", "Etat", "Objet", "Place (X, Y, Z)", "Angle qui ferme", "Ecart", "Pourquoi"], collections.Counter(x[1] for x in lignes)
    txt = lambda x: [x[0], x[1], x[2], "%.1f, %.1f, %.1f" % x[3], "" if x[4] is None else "%.1f" % x[4], "" if x[5] is None else "%.1f" % x[5], x[6]]
    with open(base + ".csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(tete)
        w.writerows([["'" + c if c and c[0] in "=+@" else c for c in txt(x)] for x in lignes])
    e = html.escape
    with open(base + ".html", "w", encoding="utf-8", newline="\n") as f:
        f.write('<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Portes des OAR</title><style>body{font:16px/1.5 system-ui,sans-serif;max-width:1400px;margin:24px auto;padding:0 16px;color:#111;background:#fff}'
                'table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:5px 8px;text-align:left;vertical-align:top}th{background:#eee;position:sticky;top:0}</style></head><body><h1>Portes enregistrées ouvertes</h1><p>'
                + " ; ".join("%s : <b>%d</b>" % (x, total[x]) for x in ETATS) + "</p><table><tr>" + "".join("<th>%s</th>" % e(x) for x in tete) + "</tr>\n")
        for x in lignes:
            c = [e(v) for v in txt(x)]
            if x[7]:
                c[3] = '<a target="web3d" href="%s">%s</a>' % (e(x[7], quote=True), c[3])
            f.write("<tr>" + "".join("<td>%s</td>" % v for v in c) + "</tr>\n")
        f.write("</table></body></html>\n")
    print("\n" + ", ".join("%s : %d" % (x, total[x]) for x in ETATS) + "\nEcrit : %s.html et %s.csv" % (base, base))


if __name__ == "__main__":
    main()
