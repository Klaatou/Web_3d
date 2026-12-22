#!/usr/bin/env python3
"""Tests 1.15.264 : oar2glb.match_nodes range les noeuds par cases : meme resultat que la recherche complete d'avant (recopiee ici), et beaucoup plus vite.

Verifie : 60 regions tirees au hasard (noms partages, positions identiques ou proches, parties sans noeud, noeuds en trop, positions aberrantes ou infinies,
UUID dans le nom) : memes couples partie -> noeud ; 6 000 parties du meme nom en moins de 10 s. Lancer : python tests/match_rapide.py
"""
import math, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
sys.path.insert(0, str(ROOT / "tools"))
import oar2glb
from oar2glb import Tree, node_uuids, nom_cle


def ancienne(g, scan):
    tree, uu, names = Tree(g), node_uuids(g), {}
    for i, n in enumerate(g["nodes"]):
        if n.get("name"): names.setdefault(nom_cle(n["name"]), []).append(i)
    res, used = {}, set()
    for grp in scan["groups"]:
        for p in grp["parts"]:
            cand, par_prim = [], False
            if p["uuid"] in uu: cand, par_prim = uu[p["uuid"]], True
            elif p["mesh"] and p["mesh"] in uu: cand = uu[p["mesh"]]
            elif nom_cle(p["name"]) in names: cand = names[nom_cle(p["name"])]
            if not cand: continue
            if par_prim and len(cand) == 1:
                res[p["uuid"]] = cand[0]; used.add(cand[0]); continue
            def dist(i):
                q = tree.pos_os(i); return min(math.dist(q, p["wpos"]), math.dist(q, grp["parts"][0]["gpos"]))
            free = [i for i in cand if i not in used] or cand
            best = min(free, key=lambda i: (round(dist(i), 2), i))
            if dist(best) <= 2.0: res[p["uuid"]] = best; used.add(best)
    return res


def region(rnd, n, cote):
    noms = ["Primitive", "Object", " primitive ", "Banc", "Fire  Prim"]; nodes, groups, k = [], [], 0
    while k < n:
        gp = [rnd.uniform(0, cote) for _ in range(3)]; parts, kids, rac = [], [], len(nodes); taille = min(n - k, rnd.choice([1, 1, 2, 5, 12]))
        nodes.append({"name": rnd.choice(noms), "translation": [gp[0], gp[2], -gp[1]]})
        for j in range(taille):
            off = [0, 0, 0] if j == 0 else [round(rnd.uniform(-3, 3), rnd.choice([0, 1, 3])) for _ in range(3)]; w = [a + b for a, b in zip(gp, off)]
            nom = nodes[rac]["name"] if j == 0 else rnd.choice(noms); u = "%08x-0000-0000-0000-%012x" % (k, rnd.randrange(1 << 40)); k += 1
            if rnd.random() < 0.02: w = [w[0], 9.8e31, w[2]]
            parts.append({"uuid": u, "name": nom, "mesh": None, "wpos": w, "gpos": gp})
            if j and rnd.random() < 0.9:
                e = rnd.choice([0, 0, 0.5, 1.99, 2.004, 2.3]); kids.append(len(nodes)); nodes.append({"name": nom + (" " + u if rnd.random() < 0.1 else ""), "translation": [off[0] + e, off[2], -off[1]]})
        if kids: nodes[rac]["children"] = kids
        groups.append({"parts": parts})
        if rnd.random() < 0.1: nodes.append({"name": "Primitive", "translation": [float("inf") if rnd.random() < 0.2 else gp[0], gp[2], -gp[1]]})
    return {"nodes": nodes, "scenes": [{"nodes": []}]}, {"groups": groups}


ecarts = []
for s in range(60):
    g, scan = region(random.Random(s), 250, random.Random(s).choice([6, 20, 80])); a = ancienne(g, scan); b = {k: v[0] for k, v in oar2glb.match_nodes(g, scan).items()}
    if a != b: ecarts.append((s, len(a), len(b), [(k, a.get(k), b.get(k)) for k in set(a) | set(b) if a.get(k) != b.get(k)][:3]))
rapport(not ecarts, "60 regions au hasard : memes couples partie -> noeud qu'avant", ecarts[:3])
g, scan = region(random.Random(1), 6000, 250)
for n in g["nodes"]: n["name"] = "Primitive"
for gr in scan["groups"]:
    for p in gr["parts"]: p["name"] = "Primitive"
t = time.time(); r = oar2glb.match_nodes(g, scan); d = time.time() - t
rapport(len(r) > 4000 and d < 10, "6 000 parties du meme nom : %.1f s" % d, (len(r), d))
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})"))
sys.exit(1 if h37.bad else 0)
