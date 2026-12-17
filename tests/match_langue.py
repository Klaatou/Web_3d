#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""match_nodes (1.15.222) : un noeud nomme par l'UUID du prim, seul candidat, est retenu quelle que soit la langue (fr/en), meme loin de la position de l'OAR.

  python .\\tests\\match_langue.py
"""
import os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
CODE = r'''
import importlib.util, sys
spec = importlib.util.spec_from_file_location("o", sys.argv[1]); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
U = "11111111-2222-3333-4444-555555555555"
g = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"name": U, "translation": [500.0, 0.0, 0.0]}]}
part = {"uuid": U, "name": "Primitive", "gpos": [1.0, 1.0, 1.0], "wpos": [1.0, 1.0, 1.0], "mesh": None}
r = M.match_nodes(g, {"groups": [{"file": "x", "parts": [part]}]})
print("OK" if U in r and r[U][0] == 0 else "ECHEC %r" % (r,))
'''
nb = 0
for lang in ("fr", "en"):
    env = dict(os.environ, WEB3D_LANG=lang, PYTHONIOENCODING="utf-8")
    o = subprocess.run([sys.executable, "-c", CODE, str(ROOT / "tools" / "oar2glb.py")], capture_output=True, text=True, env=env).stdout.strip().splitlines()
    ok = bool(o) and o[-1] == "OK"
    print(("[OK]    " if ok else "[ECHEC] ") + "noeud nomme par l'UUID du prim, loin de l'OAR, langue %s" % lang, "" if ok else o)
    nb += not ok
print("\nRESULTAT : " + ("tout est passe" if not nb else "%d echec(s)" % nb))
sys.exit(1 if nb else 0)
