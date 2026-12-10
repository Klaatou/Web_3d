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

Avec --lumieres (1.15.76 ; 1.15.90 : sous-dossiers compris, site facultatif) : le critere devient les lumieres de l'OAR (prims qui eclairent,
dont les projecteurs, lues comme oar2glb.py --diag). Pour chaque OAR qui en a, X.lights.json est "a jour" s'il a ete ecrit par oar2glb VERSION_MIN_LUM
(1.15.100) ou plus recent (faces lumineuses, objets aux caracteres XML interdits relus, objets fullbright sans lumiere), sinon "A RESCANNER" ; il est cherche a cote de l'OAR sans site, dans site\\NOM\\NOM.lights.json
avec un site (region pas encore dans le site : rien a faire). Termine par une ligne PowerShell qui relit les lumieres de chaque OAR a rescanner
(oar2glb.py --lights-only --output : quelques secondes par OAR, sans convoar, le GLB n'est pas touche) ; --lancer la lance lui-meme.
Usage : python regions_a_refaire.py "dossier_des_oar" ["dossier_du_site"] --lumieres [--lancer]

Avec le seul dossier des OAR (1.15.79) : aucun GLB ni site n'est regarde ; une ligne par OAR : nombre de sculpts, dont ceux a texture
tournee (rotation qui n'est pas un multiple de 180 degres : la 1.15.15 les retournait sur le mauvais axe), nombre de lumieres, dont les
projecteurs ; etat : "A RECONVERTIR" (sculpts), "lumieres a reprendre plus tard" (lumieres seules), "rien". L'outil ne sait pas
si une region a deja ete reconvertie : chaque OAR concerne est liste. 1.15.80 : termine par une ligne PowerShell qui lance
oar2glb.py sur chaque OAR a reconvertir (le GLB s'ecrit a cote de l'OAR).
Usage : python regions_a_refaire.py "dossier_des_oar"

--outils DOSSIER (1.15.80) : dossier ou sont oar2glb.py et oars2site.py (avec convoar\\ a cote de oar2glb.py), cite dans les commandes
donnees ; par defaut dist\\ du depot quand l'outil est lance depuis tools\\, sinon le dossier de l'outil. Si le script n'y est pas, la
commande n'est pas donnee et le rapport le dit. 1.15.82 : pas de commande non plus si oar2glb.py de ce dossier est plus ancien que
1.15.82 ou ne trouve pas convoar (oar2glb.py --check-convoar).

--lancer (1.15.82) : apres le rapport, lance lui-meme la commande (oars2site.py avec le site ; oar2glb.py OAR par OAR sans site) :
plus de longue ligne a copier. Code de retour : celui de oars2site.py, ou 1 si une conversion oar2glb.py a echoue.
"""
import json
import math
import os
import re
import struct
import subprocess
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oar2glb  # noqa: E402  (meme lecture des lumieres que oar2glb.py --diag)

# 1.15.91 : archive abimee : tarfile ne leve pas toujours TarError ; une donnee compressee invalide remonte de zlib (zlib.error, vu sur un OAR
# de 4-freedom.oar a la suite dans le dossier de Klaatou) : l'OAR est note ILLISIBLE et la liste continue
ERR_ARCHIVE = (tarfile.TarError, OSError, EOFError, zlib.error)

RE_SC = re.compile(r"<SculptEntry>\s*true\s*</SculptEntry>", re.I)
RE_TY = re.compile(r"<SculptType>\s*(\d+)\s*</SculptType>")
RE_LUM = re.compile(r"<LightEntry>\s*true\s*</LightEntry>", re.I)
RE_TE = re.compile(r"<TextureEntry>\s*([^<]*?)\s*</TextureEntry>")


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


def analyser_oar(chemin):
    """1.15.79 : (sculpts, sculpts a texture tournee, lumieres, projecteurs, objets fullbright sans lumiere (1.15.100)) des prims de l'archive.
    Sculpt : meme critere que a_des_sculpts. Texture tournee : rotation de la face 0 (lue par oar2glb.te_uv_face0) qui n'est pas un multiple
    de 180 degres ; un TextureEntry illisible compte comme tourne (a verifier). Lumieres : oar2glb.lumiere_partie ; une forme illisible est sautee."""
    sc = tour = n = np = nb = 0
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
                        sc += 1
                        te = RE_TE.search(sh)
                        uvt = oar2glb.te_uv_face0(te.group(1)) if te and te.group(1) else oar2glb.UVT_NEUTRE
                        if uvt is None or abs(math.sin(uvt[4])) > 1e-3:
                            tour += 1
                li = None
                if RE_LUM.search(sh) or ("<ExtraParams>" in sh and "<LightEntry>" not in sh):
                    try:
                        li = oar2glb.lumiere_partie(ET.fromstring(oar2glb.xml_caracteres_valides(("<Shape>" + sh + "</Shape>").encode("utf-8"))))
                    except ET.ParseError:
                        continue
                if li:
                    n += 1
                    np += li["proj"] is not None
                    continue
                te = RE_TE.search(sh)   # 1.15.100 : objet fullbright sans lumiere (cle bright de X.lights.json)
                if te and te.group(1) and oar2glb.te_faces_lumineuses(te.group(1), True):
                    nb += 1
    return sc, tour, n, np, nb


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


def dossier_outils():
    """1.15.80 : --outils DOSSIER, sinon dist\\ du depot (outil lance depuis tools\\), sinon le dossier de l'outil"""
    if "--outils" in sys.argv:
        i = sys.argv.index("--outils")
        if i + 1 < len(sys.argv):
            return os.path.abspath(sys.argv[i + 1])
    ici = os.path.dirname(os.path.abspath(__file__))
    dist = os.path.join(os.path.dirname(ici), "dist")
    return dist if os.path.basename(ici) == "tools" and os.path.isdir(dist) else ici


def ps(chemin):
    # chaine PowerShell entre guillemets doubles : ` et $ y sont neutralises
    return '"%s"' % chemin.replace("`", "``").replace("$", "`$").replace('"', '`"')


VERSION_MIN_OAR2GLB = (1, 15, 82)    # 1.15.82 : sculpts dans le repere de leur texture (1.15.77), X.lights.json (1.15.81), --check-convoar


def outils_prets(outils, script, vmin=VERSION_MIN_OAR2GLB, convoar=True):
    """1.15.82 : True si script est dans outils, avec un oar2glb.py de 1.15.82 ou plus recent qui trouve convoar ; sinon un message et False
    1.15.90 : version minimale vmin ; convoar=False (relecture des lumieres seulement) : convoar n'est pas demande"""
    p = os.path.join(outils, script)
    if not os.path.isfile(p):
        print("%s introuvable dans %s : commande non donnee (dossier des outils : --outils DOSSIER)." % (script, outils))
        return False
    o = os.path.join(outils, "oar2glb.py")
    if not os.path.isfile(o):
        print("oar2glb.py introuvable dans %s : commande non donnee." % outils)
        return False
    try:
        r = subprocess.run([sys.executable, o, "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        m = re.search(rb"(\d+)\.(\d+)\.(\d+)", r.stdout)
    except (OSError, subprocess.SubprocessError):
        m = None
    v = tuple(int(x) for x in m.groups()) if m else None
    if not v or v < vmin:
        print("%s est en version %s : %s ou plus recente requise (copier celui de dist\\) ; commande non donnee."
              % (o, ".".join(map(str, v)) if v else "inconnue", ".".join(map(str, vmin))))
        return False
    if not convoar:
        return True
    r = subprocess.run([sys.executable, o, "--check-convoar"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode:
        print("%s ne trouve pas convoar : commande non donnee." % o)
        print(r.stdout.decode("utf-8", "replace").strip())
        return False
    return True


def commande_outil(outils, script, suite, vmin=VERSION_MIN_OAR2GLB, convoar=True):
    """ligne de commande avec le script du dossier des outils, ou None (message) si les outils ne sont pas prets"""
    if not outils_prets(outils, script, vmin, convoar):
        return None
    return suite % ps(os.path.join(outils, script))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--outils" in sys.argv:
        i = sys.argv.index("--outils")
        args = [a for a in args if i + 1 >= len(sys.argv) or a != sys.argv[i + 1]]
    outils = dossier_outils()
    avant = time.mktime(time.strptime(time.strftime("%d/%m/%Y"), "%d/%m/%Y"))
    if "--avant" in sys.argv:
        i = sys.argv.index("--avant")
        avant = time.mktime(time.strptime(sys.argv[i + 1], "%d/%m/%Y"))
        args = [a for a in args if a != sys.argv[i + 1]]
    if not args:
        print(__doc__)
        return 1
    dossier = args[0]
    if "--lumieres" in sys.argv:          # 1.15.90 : sous-dossiers compris, avec ou sans site
        return main_lumieres(oars_arbo(dossier), args[1] if len(args) > 1 else None, outils)
    oars = sorted(os.path.join(dossier, f) for f in os.listdir(dossier) if f.lower().endswith((".oar", ".tgz")))
    if len(args) < 2:
        return main_oar(oars, outils)
    site = args[1]
    refaire = []
    for o in oars:
        nom = nom_region(o)
        try:
            sc = a_des_sculpts(o)
        except ERR_ARCHIVE as e:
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
        c = commande_outil(outils, "oars2site.py", 'python %%s %s %s --force --only "^(%s)$"' % (ps(os.path.abspath(dossier)).replace("%", "%%"), ps(os.path.abspath(site)).replace("%", "%%"), "|".join(refaire)))
        if c:
            print("Commande (--force ecrase la config et les zones de ces regions) :")
            print(c)
            if "--lancer" in sys.argv:          # 1.15.82
                print("\n--lancer : lancement de oars2site.py")
                sys.stdout.flush()
                return subprocess.call([sys.executable, os.path.join(outils, "oars2site.py"), os.path.abspath(dossier), os.path.abspath(site),
                                        "--force", "--only", "^(%s)$" % "|".join(refaire)])
    return 0


def main_oar(oars, outils):
    # 1.15.79 : rapport sur les seuls OAR (aucun GLB, aucun site)
    refaire, tournes, lum, total, lus, chemins = [], 0, [], 0, 0, []
    for o in oars:
        try:
            sc, tour, n, np, nb = analyser_oar(o)
        except ERR_ARCHIVE as e:
            print("%-32s %s (%s)" % ("ILLISIBLE", os.path.basename(o), e))
            continue
        lus += 1
        etat = "A RECONVERTIR" if sc else ("lumieres (voir --lumieres)" if n or nb else "rien")
        if sc:
            refaire.append(nom_region(o))
            chemins.append(os.path.abspath(o))
            tournes += tour > 0
        if n or nb:
            lum.append(nom_region(o))
            total += n
        detail = "sculpts %d (dont %d a texture tournee), lumieres %d (dont %d projecteur(s))" % (sc, tour, n, np) + (", objets fullbright %d" % nb if nb else "")
        print("%-32s %-70s %s" % (etat, detail, os.path.basename(o)))
    print("\n%d OAR : %d a reconvertir (sculpts), dont %d avec des sculpts a texture tournee (mal retournes par la 1.15.15) ; "
          "%d avec des lumieres (%d en tout), a relire avec --lumieres (sans convoar) ; %d sans rien."
          % (len(oars), len(refaire), tournes, len(lum), total, lus - len(set(refaire) | set(lum))))
    print("L'outil ne regarde aucun GLB : une region deja reconvertie (1.15.77 ou plus recent) reste listee.")
    if refaire:
        print("A reconvertir : " + ", ".join(refaire))
        # 1.15.80 : une seule ligne PowerShell pour tout reconvertir ; chaque GLB s'ecrit a cote de son OAR
        c = commande_outil(outils, "oar2glb.py", "foreach ($o in @(%s)) { python %%s $o --nopause }" % ",".join(ps(p).replace("%", "%%") for p in chemins))
        if c:
            print("Commande PowerShell (chaque GLB s'ecrit a cote de son OAR) :")
            print(c)
            if "--lancer" in sys.argv:          # 1.15.82 : oar2glb.py OAR par OAR
                echecs = []
                for k, p in enumerate(chemins, 1):
                    print("\n--lancer [%d/%d] %s" % (k, len(chemins), os.path.basename(p)))
                    sys.stdout.flush()
                    code = subprocess.call([sys.executable, os.path.join(outils, "oar2glb.py"), p, "--nopause"])
                    if code:
                        echecs.append(os.path.basename(p))
                print("\n--lancer : %d OAR converti(s), %d echec(s)%s" % (len(chemins) - len(echecs), len(echecs), (" : " + ", ".join(echecs)) if echecs else ""))
                return 1 if echecs else 0
    return 0


VERSION_MIN_LUM = (1, 15, 100)   # 1.15.90 : oar2glb.py --lights-only ; X.lights.json avec les faces lumineuses (1.15.88) ; 1.15.94 : objets aux caracteres XML invalides relus ; 1.15.100 : objets fullbright sans lumiere (cle bright)


def lumieres_a_jour(chemin):
    """1.15.90 : vrai si chemin (X.lights.json) a ete ecrit par oar2glb VERSION_MIN_LUM ou plus recent (champ generator)"""
    try:
        with open(chemin, encoding="utf-8") as f:
            j = json.load(f)
    except (OSError, ValueError):
        return False
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", str(j.get("generator", "")) if isinstance(j, dict) else "")
    return bool(m) and tuple(int(x) for x in m.groups()) >= VERSION_MIN_LUM


def oars_arbo(dossier):
    """1.15.90 : les OAR (.oar, .tgz) du dossier ET de ses sous-dossiers (dossiers X-GLTF de convoar sautes), dans l'ordre"""
    out = []
    for r, ds, fs in os.walk(dossier):
        ds[:] = sorted(d for d in ds if not d.endswith("-GLTF"))
        out += [os.path.join(r, f) for f in sorted(fs) if f.lower().endswith((".oar", ".tgz"))]
    return out


def main_lumieres(oars, site, outils):
    # 1.15.76 : regions dont l'OAR a des lumieres ; 1.15.90 : leur X.lights.json est relu par oar2glb.py --lights-only (quelques secondes, sans convoar,
    # le GLB n'est pas touche) : a cote de l'OAR sans site, dans site\NOM\NOM.lights.json avec un site (region deja convertie par oars2site) ;
    # a jour = ecrit par oar2glb VERSION_MIN_LUM ou plus recent ; --lancer relit lui-meme chaque OAR a rescanner
    rescan, total, absentes = [], 0, 0
    for o in oars:
        nom = nom_region(o)
        try:
            n, np, nb = analyser_oar(o)[2:]
        except ERR_ARCHIVE as e:
            print("%-60s %s (%s)" % ("ILLISIBLE", o, e))
            continue
        if not n and not nb:
            print("%-60s %s" % ("ok (aucune lumiere)", o))
            continue
        fb = ", %d objet(s) fullbright" % nb if nb else ""   # 1.15.100
        total += n
        if site:
            if not os.path.exists(os.path.join(site, nom, nom + ".config.json")):
                absentes += 1
                print("%-60s %s" % ("pas encore dans le site (%d lumiere(s)%s) : rien a faire" % (n, fb), o))
                continue
            cible = os.path.join(site, nom, nom + ".lights.json")
        else:
            cible = os.path.splitext(o)[0] + ".lights.json"
        if lumieres_a_jour(cible):
            print("%-60s %s" % ("ok (lumieres a jour, %d%s)" % (n, fb), o))
            continue
        rescan.append((os.path.abspath(o), os.path.abspath(cible)))
        print("%-60s %s" % ("A RESCANNER (%d lumiere(s), dont %d projecteur(s)%s)" % (n, np, fb), o))
    print("\n%d OAR (sous-dossiers compris) : %d a rescanner (%d lumiere(s) en tout dans les OAR qui en ont)%s."
          % (len(oars), len(rescan), total, (", %d pas encore dans le site" % absentes) if absentes else ""))
    if not rescan:
        return 0
    if not outils_prets(outils, "oar2glb.py", VERSION_MIN_LUM, False):
        return 0
    script = ps(os.path.join(outils, "oar2glb.py"))   # une ligne : une commande par OAR, separees par ; (un tableau PowerShell d'un seul couple serait aplati)
    c = "; ".join("python %s %s --lights-only --output %s --nopause" % (script, ps(o), ps(cible)) for o, cible in rescan)
    print("Commande PowerShell (relit les lumieres de chaque OAR, sans convoar ; le GLB n'est pas touche) :")
    print(c)
    if "--lancer" not in sys.argv:
        return 0
    echecs = []
    for k, (o, cible) in enumerate(rescan, 1):
        print("\n--lancer [%d/%d] %s" % (k, len(rescan), o))
        sys.stdout.flush()
        if subprocess.call([sys.executable, os.path.join(outils, "oar2glb.py"), o, "--lights-only", "--output", cible, "--nopause"]):
            echecs.append(os.path.basename(o))
    print("\n--lancer : %d OAR relu(s), %d echec(s)%s" % (len(rescan) - len(echecs), len(echecs), (" : " + ", ".join(echecs)) if echecs else ""))
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
