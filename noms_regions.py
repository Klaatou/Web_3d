#!/usr/bin/env python3
# -*- coding: ascii -*-
"""noms_regions : remet dans regions.json (carte des mondes) le vrai nom des regions converties par oars2site.

Une fiche dont le nom est encore celui du dossier (Anawigi_s_Garden) recoit le nom de son OAR (Anawigi's Garden.oar -> Anawigi's Garden),
les _ lus comme des espaces (Green_Valley.oar -> Green Valley). Seules ces fiches changent : un nom deja corrige a la main, une fiche externe
ou une fiche sans OAR correspondant restent telles quelles. Aucun config.json n'est touche.
Usage :  python .\\noms_regions.py "DOSSIER Sites" "DOSSIER OARs" [--dry-run]
Garde une copie : regions.json.bak-AAAAMMJJ-HHMMSS a cote du fichier."""
import json, re, sys, time, urllib.parse
from pathlib import Path


def nom_region(oar):
    # copie exacte de tools/oars2site.py : nom du dossier de la region
    n = re.sub(r"[^A-Za-z0-9_-]+", "_", oar.name.split(".")[0]).strip("_")
    return n or "region"


def nom_affiche(oar):
    # copie exacte de tools/oars2site.py (1.15.230) : nom montre dans la carte
    return " ".join(Path(oar.name).stem.replace("_", " ").split())[:60]


def main(argv):
    sec = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    if len(args) != 2:
        print(__doc__)
        return 2
    sites, oars = Path(args[0]), Path(args[1])
    reg = sites / "regions.json"
    if not reg.is_file():
        print("ERREUR : %s introuvable" % reg)
        return 1
    if not oars.is_dir():
        print("ERREUR : dossier des OAR introuvable : %s" % oars)
        return 1
    noms = {}
    for p in sorted(oars.iterdir()):
        if p.is_file() and p.suffix.lower() in (".oar", ".tgz"):
            noms.setdefault(nom_region(p), []).append(p)
    brut = reg.read_bytes()
    crlf = b"\r\n" in brut
    data = json.loads(brut.decode("utf-8-sig"))
    liste = data.get("regions") if isinstance(data, dict) else data
    if not isinstance(liste, list):
        print("ERREUR : %s ne contient pas de liste de regions" % reg)
        return 1
    change, garde, sans_oar, double = [], 0, [], []
    for r in liste:
        if not isinstance(r, dict):
            continue
        url = str(r.get("url") or "")
        m = re.match(r"^index\.html\?region=([^&#]+)$", url)
        if not m:
            continue                                  # fiche externe ou autre adresse
        dossier = urllib.parse.unquote(m.group(1)).split("/")[-1]
        nom = str(r.get("name") or "")
        if nom != dossier:
            garde += 1                                # nom deja choisi (a la main, ou titre de la config)
            continue
        cand = noms.get(dossier, [])
        if len(cand) > 1:
            double.append((dossier, [p.name for p in cand]))
            continue
        if not cand:
            if "_" in dossier:
                sans_oar.append(dossier)
            continue
        neuf = nom_affiche(cand[0])
        if neuf and neuf != nom:
            change.append((nom, neuf))
            r["name"] = neuf
    for a, b in change:
        print("  %s  ->  %s" % (a, b))
    print("%d nom(s) corrige(s) ; %d deja choisi(s), laisse(s) tel(s) quel(s)" % (len(change), garde))
    for d in sans_oar:
        print("  sans OAR correspondant, laisse : %s" % d)
    for d, l in double:
        print("  plusieurs OAR pour %s (%s), laisse" % (d, ", ".join(l)))
    if not change:
        print("Rien a ecrire.")
        return 0
    if sec:
        print("Essai a blanc : rien n'a ete ecrit.")
        return 0
    bak = reg.with_name(reg.name + ".bak-" + time.strftime("%Y%m%d-%H%M%S"))
    bak.write_bytes(brut)
    txt = json.dumps(data, ensure_ascii=False, indent=1)
    if brut.rstrip(b" \t").endswith((b"\n",)):
        txt += "\n"
    out = txt.encode("utf-8")
    reg.write_bytes(out.replace(b"\n", b"\r\n") if crlf else out)
    print("Ecrit : %s (copie : %s)" % (reg, bak.name))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
