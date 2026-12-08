#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""foliageCutout (1.15.65) : le seuil de transparence des feuillages est borne a 0..0,5, comme le disent REFERENCE_JSON.md, l'aide de --foliage-cutout
et le curseur du viewer. Hors navigateur. Lire dist/glb2html.py (python build.py d'abord) ou le fichier donne en argument (ex. src/gen_tpl.py).

  python .\\tests\\foliage_borne.py [CHEMIN_DU_GENERATEUR]
"""
import pathlib, re, runpy, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
GEN = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "glb2html.py"
NB = 0


def rapport(ok, msg, detail=""):
    global NB
    print(("[OK]    " if ok else "[ECHEC] ") + msg + ("" if ok else "  " + str(detail)))
    if not ok:
        NB += 1


G = runpy.run_path(str(GEN), run_name="foliage_borne")
build = G["build_cfg"]
for v, att in ((0.0, 0.0), (0.12, 0.12), (0.5, 0.5), (0.8, 0.5), (1, 0.5), (7, 0.5), (-1, 0.0)):
    got = build("x", foliage_cutout=v)["foliageCutout"]
    rapport(abs(got - att) < 1e-9, "build_cfg : foliage_cutout %s -> %s" % (v, att), got)
texte = GEN.read_text(encoding="utf-8")
m = re.search(r"foliage_cutout=clamp\(a\.foliage_cutout, ([0-9.]+), ([0-9.]+)\)", texte)
rapport(bool(m) and (m.group(1), m.group(2)) == ("0", "0.5"), "ligne de commande : --foliage-cutout borne a 0..0.5", m.groups() if m else "ligne absente")
print("\nRESULTAT : " + ("tout est passe" if not NB else "%d echec(s)" % NB))
sys.exit(1 if NB else 0)
