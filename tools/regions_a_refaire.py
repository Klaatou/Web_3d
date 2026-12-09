# -*- coding: utf-8 -*-
"""Liste les regions a refaire pour le correctif des sculpts (1.15.15, refait en 1.15.77 : marque sculptUV). Ne modifie rien.

Usage : python regions_a_refaire.py "dossier_des_oar" "dossier_du_site" [--avant jj/mm/aaaa]
Pour chaque NOM.oar / NOM.tgz du dossier :
  1. cherche des prims sculptees (types 1 a 4) dans l'archive ; sinon : rien a refaire ;
  2. regarde la region dans le site (dossier_du_site/NOM/) : si elle porte la marque "sculptUV" (1.15.77 ; l'ancienne marque sculptV
     ne suffit plus : palmes a texture tournee a l'envers), elle est corrigee. 1.15.78 : la marque est lue dans NOM.tiles.json (region en
     tuiles, glb2tiles 1.15.78 ou plus recent), sinon dans NOM.overview.glb, sinon dans NOM.glb (region sans tuiles) ; aucun de ces
     fichiers lisible : la date de NOM.config.json decide : avant la date donnee par --avant (par defaut : aujourd'hui, 00:00) = A REFAIRE.
Termine par la commande oars2site pour ces seules regions (--only) .

Avec --lumieres (1.15.76) : le critere devient les lumieres de l'OAR (prims qui eclairent, dont les projecteurs,
lues comme oar2glb.py --diag). Leur conversion n'existe pas encore : chaque region qui en a est listee
"a rescanner" avec son nombre de lumieres, et aucune commande n'est donnee (une reconversion ne changerait rien).
Usage : python regions_a_refaire.py "dossier_des_oar" "dossier_du_site" --lumieres
"""
import json
import os
import re
import struct
import sys
import tarfile
import time
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oar2glb  # noqa: E402  (meme lecture des lumieres que oar2glb.py --diag)

RE_SC = re.compile(r"<SculptEntry>\s*true\s*</SculptEntry>", re.I)
RE_TY = re.compile(r"<SculptType>\s*(\d+)\s*</SculptType>")
RE_LUM = re.compile(r"<LightEntry>\s*true\s*</LightEntry>", re.I)


def nom_region(fichier):
    n = re.sub(r"[^A-Za-z0-9_-]+", "_", os.path.basename(fichier).split(".")[0]).strip("_")
    return n or "region"


def a_des_sculpts(chemin):
    with tarfile.open(chemin, "r:*") as t:
        for m in t:
            if not (m.isfile() and m.name.startswith("objects/") and m.name.endswith(".xml")):
                continue
            s = t.extractfile(m).read().decode("utf-8", "ignore")
            for part in s.split("<Shape>")[1:]:
                sh = part.split("</Shape>")[0]
                if RE_SC.search(sh):
                    ty = RE_TY.search(sh)
                    if ty and (int(ty.group(1)) & 7) in (1, 2, 3, 4):
                        return True
    return False


def compter_lumieres(chemin):
    """(lumieres, projecteurs) des prims de l'archive ; une forme illisible est sautee"""
    n = np = 0
    with tarfile.open(chemin, "r:*") as t:
        for m in t:
            if not (m.isfile() and m.name.startswith("objects/") and m.name.endswith(".xml")):
                continue
            s = t.extractfile(m).read().decode("utf-8", "ignore")
            for part in s.split("<Shape>")[1:]:
                sh = part.split("</Shape>")[0]
                if not (RE_LUM.search(sh) or ("<ExtraParams>" in sh and "<LightEntry>" not in sh)):
                    continue
                try:
                    li = oar2glb.lumiere_partie(ET.fromstring("<Shape>" + sh + "</Shape>"))
                except ET.ParseError:
                    continue
                if li:
                    n += 1
                    np += li["proj"] is not None
    return n, np


def glb_corrige(chemin):
    """True / False ; None si le marqueur ne peut pas etre lu"""
    try:
        with open(chemin, "rb") as f:
            ent = f.read(20)
            if len(ent) < 20 or ent[:4] != b"glTF":
                return None
            n, typ = struct.unpack("<I4s", ent[12:20])
            if typ != b"JSON":
                return None
            j = json.loads(f.read(n).decode("utf-8"))
    except (OSError, ValueError):
        return None
    return "sculptUV" in ((j.get("asset") or {}).get("extras") or {})


def region_corrigee(rep, nom):
    """1.15.78 : True / False selon la marque sculptUV de la region dans le site ; None si aucun fichier ne se lit.
    Le premier fichier present decide : NOM.tiles.json (tuiles), puis NOM.overview.glb, puis NOM.glb (region sans tuiles)."""
    idx = os.path.join(rep, nom + ".tiles.json")
    if os.path.exists(idx):
        try:
            with open(idx, encoding="utf-8-sig") as f:
                return "sculptUV" in json.load(f)
        except (OSError, ValueError):
            return None
    for f in (nom + ".overview.glb", nom + ".glb"):
        p = os.path.join(rep, f)
        if os.path.exists(p):
            return glb_corrige(p)
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    avant = time.mktime(time.strptime(time.strftime("%d/%m/%Y"), "%d/%m/%Y"))
    if "--avant" in sys.argv:
        i = sys.argv.index("--avant")
        avant = time.mktime(time.strptime(sys.argv[i + 1], "%d/%m/%Y"))
        args = [a for a in args if a != sys.argv[i + 1]]
    if len(args) < 2:
        print(__doc__)
        return 1
    dossier, site = args[0], args[1]
    oars = sorted(os.path.join(dossier, f) for f in os.listdir(dossier) if f.lower().endswith((".oar", ".tgz")))
    if "--lumieres" in sys.argv:
        return main_lumieres(oars, site)
    refaire = []
    for o in oars:
        nom = nom_region(o)
        try:
            sc = a_des_sculpts(o)
        except (tarfile.TarError, OSError, EOFError) as e:
            print("%-34s %s (%s)" % ("ILLISIBLE", os.path.basename(o), e))
            continue
        rep = os.path.join(site, nom)
        cfg = os.path.join(rep, nom + ".config.json")
        if not sc:
            etat = "ok (aucun sculpt)"
        elif not os.path.exists(cfg):
            etat = "pas encore dans le site (a convertir)"
        else:
            c = region_corrigee(rep, nom)
            if c is None:
                c = os.path.getmtime(cfg) >= avant
                crit = "date"
            else:
                crit = "marque"
            etat = ("ok (corrige, %s)" if c else "A REFAIRE (ancien, %s)") % crit
            if not c:
                refaire.append(nom)
        print("%-34s %s" % (etat, os.path.basename(o)))
    print("\n%d region(s) sur %d a refaire." % (len(refaire), len(oars)))
    if refaire:
        print("Commande (a lancer depuis le dossier des outils ; --force ecrase la config et les zones de ces regions) :")
        print('python .\\oars2site.py "%s" "%s" --force --only "^(%s)$"' % (dossier, site, "|".join(refaire)))
    return 0


def main_lumieres(oars, site):
    # 1.15.76 : regions dont l'OAR a des lumieres ; leur conversion n'existe pas encore : toutes sont a rescanner plus tard
    rescan, total = [], 0
    for o in oars:
        nom = nom_region(o)
        try:
            n, np = compter_lumieres(o)
        except (tarfile.TarError, OSError, EOFError) as e:
            print("%-34s %s (%s)" % ("ILLISIBLE", os.path.basename(o), e))
            continue
        if not n:
            etat = "ok (aucune lumiere)"
        else:
            dans = os.path.exists(os.path.join(site, nom, nom + ".config.json"))
            etat = "A RESCANNER (%d lumiere(s), dont %d projecteur(s))%s" % (n, np, "" if dans else ", pas encore dans le site")
            rescan.append(nom)
            total += n
        print("%-60s %s" % (etat, os.path.basename(o)))
    print("\n%d region(s) sur %d ont des lumieres (%d en tout), a rescanner quand oar2glb.py les convertira ; aucune commande : une reconversion aujourd'hui n'y changerait rien." % (len(rescan), len(oars), total))
    if rescan:
        print("Regions : " + ", ".join(rescan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
