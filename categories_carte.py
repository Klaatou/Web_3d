#!/usr/bin/env python3
# -*- coding: ascii -*-
"""categories_carte : ecrit categories.json (carte des mondes) depuis un tableau Excel (.xlsx).

La carte (carte.html, 1.15.276 ou plus recente) lit categories.json a cote de regions.json : createur, categories et description de chaque region.
Usage :  python .\\categories_carte.py "TABLEAU.xlsx" "DOSSIER Sites" [--dry-run]

Colonnes de la premiere feuille (premiere ligne = titres, ordre libre) :
  NOM              nom de l'OAR ou du dossier de la region
  Creator          createur (facultatif)
  Labels_EN        categories separees par | : Urban | Shop ; la region apparait dans chacune
  Note_source_FR   description en francais ; Note_source_EN : en anglais
  Confidence, Ok ? une seule des deux suffit : la description n'est ecrite que si la ligne est validee (Sure, Ok, Oui, Yes ou x)
Une description qui contient une note de travail (a verifier, doublon, utilisateur...) n'est pas ecrite : son nom est affiche.
Le tableau n'est jamais modifie. Garde une copie : categories.json.bak-AAAAMMJJ-HHMMSS. Rien a installer (bibliotheque standard seule)."""
import json, re, sys, time, unicodedata, urllib.parse, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

VALIDE = {"sure", "ok", "oui", "yes", "x"}
TRAVAIL = re.compile(r"utilisateur|doublon|fiable|verifier|d'apres (le nom|vignette)|\blabels?\b|constat|passer en|annotation|aucun indice|"
                     r"pas de description|sans description|inconnu$|"
                     r"\breliable|name alone|no (content )?description|unverified|the user\b|user's|duplicate|unknown whether", re.I)


def simple(s):
    s = unicodedata.normalize("NFD", str(s)).replace("\u2019", "'").replace("\u00a0", " ")
    return "".join(c for c in s if not unicodedata.combining(c)).strip()


def dossier_de(nom):
    # meme regle que tools/oars2site.py (nom_region), sans la casse
    return re.sub(r"[^A-Za-z0-9_-]+", "_", str(nom).strip()).strip("_").lower()


def dossier_url(url):
    # meme regle que la page (folder) : premier dossier de ?region=, sinon nom de la page
    m = re.search(r"[?&]region=([^&#]+)", url)
    s = m.group(1) if m else re.sub(r"\.html?$", "", re.split(r"[?#]", url)[0], flags=re.I)
    p = re.sub(r"^\.?/", "", urllib.parse.unquote(s)).split("/")
    return (p[0] if m else p[-1]).lower()


def lire_xlsx(chemin):
    """Lignes de la premiere feuille : listes de textes."""
    def nu(e):
        return e.tag.rsplit("}", 1)[-1]

    def texte(e):   # sans la lecture phonetique (rPh)
        if nu(e) == "t":
            return e.text or ""
        return "".join(texte(x) for x in e if nu(x) != "rPh")
    with zipfile.ZipFile(str(chemin)) as z:
        noms = set(z.namelist())
        communs = []
        if "xl/sharedStrings.xml" in noms:
            communs = [texte(si) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rid = None
        for e in ET.fromstring(z.read("xl/workbook.xml")).iter():
            if nu(e) == "sheet":
                rid = next(v for k, v in e.attrib.items() if k.endswith("}id"))
                break
        cible = next(e.attrib["Target"] for e in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")) if e.attrib.get("Id") == rid)
        cible = cible.lstrip("/") if cible.startswith("/") else "xl/" + cible
        lignes = []
        for row in ET.fromstring(z.read(cible)).iter():
            if nu(row) != "row":
                continue
            ligne = {}
            for i, c in enumerate(x for x in row if nu(x) == "c"):
                col = i
                lettres = re.match(r"[A-Z]+", c.attrib.get("r", ""))
                if lettres:
                    col = 0
                    for ch in lettres.group(0):
                        col = col * 26 + ord(ch) - 64
                    col -= 1
                t, v = c.attrib.get("t"), ""
                for x in c:
                    if nu(x) == "is":
                        v = texte(x)
                    elif nu(x) == "v":
                        v = communs[int(x.text)] if t == "s" else (x.text or "")
                ligne[col] = v
            lignes.append([ligne.get(i, "") for i in range(max(ligne) + 1)] if ligne else [])
    return lignes


def montre(titre, noms):
    if noms:
        print("%s (%d) : %s" % (titre, len(noms), ", ".join(noms)))


def main(argv):
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(errors="replace")
    sec = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    if len(args) != 2:
        print(__doc__)
        return 2
    tab, sites = Path(args[0]), Path(args[1])
    reg, sortie = sites / "regions.json", sites / "categories.json"
    if not tab.is_file():
        print("ERREUR : tableau introuvable : %s" % tab)
        return 1
    if not reg.is_file():
        print("ERREUR : %s introuvable" % reg)
        return 1
    try:
        lignes = lire_xlsx(tab)
    except PermissionError:
        print("ERREUR : %s est verrouille : ferme-le dans Excel puis relance" % tab)
        return 1
    except Exception as e:
        print("ERREUR : %s n'est pas un tableau .xlsx lisible (%s)" % (tab, e))
        return 1
    titres = [re.sub(r"[^a-z0-9]", "", simple(t).lower()) for t in (lignes[0] if lignes else [])]
    def col(*noms):
        return next((titres.index(n) for n in noms if n in titres), None)
    c_nom, c_cat = col("nom", "name"), col("labelsen", "labels", "categories", "categorie")
    c_par, c_fr, c_en = col("creator", "createur"), col("notesourcefr", "descriptionfr"), col("notesourceen", "descriptionen")
    c_ok = [c for c in (col("confidence"), col("ok")) if c is not None]
    if c_nom is None or c_cat is None:
        print("ERREUR : colonnes NOM et Labels_EN introuvables dans la premiere ligne de %s" % tab)
        return 1
    data = json.loads(reg.read_bytes().decode("utf-8-sig"))
    liste = data.get("regions") if isinstance(data, dict) else data
    dossiers = {}
    for r in liste if isinstance(liste, list) else []:
        if isinstance(r, dict) and r.get("url"):
            d = dossier_url(str(r["url"]))
            dossiers.setdefault(d, str(r.get("name") or d))

    def val(l, c):
        return " ".join(str(l[c]).split()) if c is not None and c < len(l) else ""
    trouve, reste, double = {}, [], []
    for l in lignes[1:]:
        nom = val(l, c_nom)
        if not nom:
            continue
        d = dossier_de(nom)
        if d in trouve:
            double.append(nom)
        elif d in dossiers:
            trouve[d] = l
        else:
            reste.append((nom, d, l))
    proches, sans = [], []
    for nom, d, l in reste:   # OAR renomme : une seule region sans ligne dont le nom commence celui du tableau
        c = [x for x in dossiers if x not in trouve and d.startswith(x + "_")]
        if len(c) == 1:
            trouve[c[0]] = l
            proches.append("%s -> %s" % (nom, c[0]))
        else:
            sans.append(nom)
    regions, notes, attente, cats, nb = {}, [], [], {}, 0
    for d in sorted(trouve):
        l = trouve[d]
        cat = []
        for x in val(l, c_cat).split("|"):
            x = x.strip()
            if x and x.lower() not in [y.lower() for y in cat]:
                cat.append(x)
        for x in cat:
            cats[x] = cats.get(x, 0) + 1
        e = {"cat": cat}
        if val(l, c_par):
            e["by"] = val(l, c_par)
        desc = {k: v for k, v in (("fr", val(l, c_fr)), ("en", val(l, c_en))) if v}
        if desc:
            if c_ok and not any(simple(val(l, c)).lower() in VALIDE for c in c_ok):
                attente.append(val(l, c_nom))
            elif any(TRAVAIL.search(simple(v)) for v in desc.values()):
                notes.append(val(l, c_nom))
            else:
                e["desc"] = desc
                nb += 1
        regions[d] = e
    print("%d region(s) de la carte sur %d dans le tableau, %d description(s)" % (len(regions), len(dossiers), nb))
    print("Categories : " + ", ".join("%s %d" % (k, cats[k]) for k in sorted(cats, key=lambda k: (-cats[k], k))))
    montre("Descriptions pas encore validees, non ecrites", attente)
    montre("Descriptions avec une note de travail, non ecrites", notes)
    montre("Rapprochees", proches)
    montre("Lignes du tableau sans region", sans)
    montre("Lignes en double, ignorees", double)
    montre("Regions sans ligne dans le tableau", sorted(dossiers[d] for d in dossiers if d not in trouve))
    if not regions:
        print("ERREUR : aucune region commune, rien n'est ecrit")
        return 1
    neuf = (json.dumps({"version": 1, "regions": regions}, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    ancien = sortie.read_bytes() if sortie.is_file() else None
    if ancien == neuf:
        print("Rien a ecrire : %s est deja a jour" % sortie)
        return 0
    if sec:
        print("--dry-run : rien n'est ecrit")
        return 0
    if ancien is not None:
        Path(str(sortie) + time.strftime(".bak-%Y%m%d-%H%M%S")).write_bytes(ancien)
    sortie.write_bytes(neuf)
    print("Ecrit : %s" % sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
