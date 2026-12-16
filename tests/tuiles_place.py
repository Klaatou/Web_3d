#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""place_tiles (src/gen_tpl.py) : une tuile reconvertie de MEME TAILLE (seules des valeurs changent, par ex. les UV des plantes) doit etre recopiee
dans le site ; une tuile inchangee ne l'est pas (les regions font plus d'un Go).

  python .\\tests\\tuiles_place.py
"""
import contextlib, importlib.util, io, os, pathlib, sys, tempfile, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("gen_tpl_test", str(ROOT / "src" / "gen_tpl.py"))
G = importlib.util.module_from_spec(spec)
sys.modules["gen_tpl_test"] = G
spec.loader.exec_module(G)
bad = 0


def rapport(ok, msg, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + msg + ("" if ok else "  " + str(detail)))


def placer(src_json, doc, dest):
    with contextlib.redirect_stdout(io.StringIO()):
        G.place_tiles(src_json, doc, dest)


with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    src, dst = td / "travail", td / "site"
    src.mkdir()
    dst.mkdir()
    doc = {"tiles": [{"file": "T_a.glb"}, {"file": "T_b.glb"}]}
    (src / "R.tiles.json").write_text("{}", encoding="utf-8")
    (src / "T_a.glb").write_bytes(b"AAAA" * 10)
    (src / "T_b.glb").write_bytes(b"BBBB" * 10)
    placer(src / "R.tiles.json", doc, dst)
    rapport((dst / "T_a.glb").read_bytes() == b"AAAA" * 10 and (dst / "T_b.glb").read_bytes() == b"BBBB" * 10, "tuiles absentes : copiees")
    m0 = (dst / "T_a.glb").stat().st_mtime
    time.sleep(0.05)
    placer(src / "R.tiles.json", doc, dst)
    rapport((dst / "T_a.glb").stat().st_mtime == m0, "rien n'a change : tuile non recopiee")
    # reconversion : meme taille, contenu different, fichier plus recent
    (src / "T_a.glb").write_bytes(b"CCCC" * 10)
    passe = time.time() - 3600
    os.utime(str(dst / "T_a.glb"), (passe, passe))      # la copie du site date d'il y a une heure, la source vient d'etre ecrite
    placer(src / "R.tiles.json", doc, dst)
    rapport((dst / "T_a.glb").read_bytes() == b"CCCC" * 10, "meme taille, source plus recente : recopiee (cas des UV recalees)")
    rapport((dst / "T_b.glb").read_bytes() == b"BBBB" * 10, "l'autre tuile reste")
    # taille differente
    (src / "T_b.glb").write_bytes(b"DDDDD" * 10)
    placer(src / "R.tiles.json", doc, dst)
    rapport((dst / "T_b.glb").read_bytes() == b"DDDDD" * 10, "taille differente : recopiee (comme avant)")
    # deuxieme passage apres une recopie : plus rien a faire
    m1 = (dst / "T_a.glb").stat().st_mtime
    time.sleep(0.05)
    placer(src / "R.tiles.json", doc, dst)
    rapport((dst / "T_a.glb").stat().st_mtime == m1, "apres recopie, un nouveau passage ne recopie plus")
print("\nRESULTAT : " + ("tout est passe" if not bad else "%d echec(s)" % bad))
sys.exit(1 if bad else 0)
