#!/usr/bin/env python3
"""Renvois entre documents : numeros de section en double et renvois vers une section qui n'existe pas.

Controle les README et docs/ (fr et en), sauf les historiques (HISTORIQUE, HISTORY : ils suivent l'ancien plan du manuel).
1. Un titre numerote (`### 7.60 ...`) ne doit apparaitre qu'une fois par document.
2. Un renvoi « FICHIER.md § N » ou « manuel § N » (avec « et § M », « a § M ») doit viser un titre existant du fichier cite.
Ignore les blocs de code. Un renvoi sans nom de fichier n'est pas controle.
Lancer : python tests/renvois.py
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {"HISTORIQUE.md", "HISTORY.md"}
docs = [ROOT / "README.md", ROOT / "README.fr.md"] + sorted((ROOT / "docs").rglob("*.md"))
docs = [d for d in docs if d.exists() and d.name not in SKIP]
HEAD = re.compile(r'^#{1,4} (\d+(?:\.\d+)*)\.?[  ]')
REF = re.compile(r'(`?[A-Za-z_]+\.md`?|manuel|manual)\s*(§§?\s*\d+(?:\.\d+)*(?:\s*(?:,|et|à|and|to|or|ou)\s*§\s*\d+(?:\.\d+)*)*)', re.I)
NUM = re.compile(r'\d+(?:\.\d+)*')


def lignes(d):
    fence = False
    for no, l in enumerate(d.read_text(encoding="utf-8").splitlines(), 1):
        if l.lstrip().startswith("```"):
            fence = not fence
            continue
        if not fence:
            yield no, l


titres = {}
echecs = []
for d in docs:
    vus = {}
    for no, l in lignes(d):
        m = HEAD.match(l)
        if m:
            n = m.group(1)
            if n in vus:
                echecs.append(f"{d.relative_to(ROOT).as_posix()}:{no} : titre {n} en double (deja ligne {vus[n]})")
            vus.setdefault(n, no)
    titres[d.name] = set(vus)

nref = 0
for d in docs:
    en = "/en/" in d.as_posix() or d.name == "README.md"
    for no, l in lignes(d):
        for m in REF.finditer(l):
            cible = m.group(1).strip("`")
            if cible.lower() in ("manuel", "manual"):
                cible = "MANUAL.md" if en else "MANUEL.md"
            if cible not in titres:
                continue
            for n in NUM.findall(m.group(2)):
                nref += 1
                if n not in titres[cible]:
                    echecs.append(f"{d.relative_to(ROOT).as_posix()}:{no} : « {cible} § {n} » : ce titre n'existe pas")

print(f"{len(docs)} document(s), {nref} renvoi(s) verifies")
for e in echecs:
    print("[ECHEC] " + e)
if not echecs:
    print("[OK]    aucun titre en double, aucun renvoi mort")
print("\nRÉSULTAT : " + ("tout est passé" if not echecs else f"ÉCHEC ({len(echecs)})"))
sys.exit(1 if echecs else 0)
