#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""oars2site.py : transforme un dossier de sauvegardes de région OpenSim (.oar, .tgz) en un site web fait avec Web_3d, une région après l'autre.

Pour chaque OAR, il lance les outils existants : oar2glb.py (OAR vers GLB), glb2tiles.py (qui décide seul s'il faut des tuiles), glb2html.py avec
--shared-shell (le dossier de la région), puis, à la fin, glb2html.py --scan-sites (la carte des mondes). Il ne modifie ni les OAR ni les outils.
Une région déjà convertie (son NOM.config.json est plus récent que l'OAR) est sautée ; une région qui échoue est notée dans son journal et la suivante
continue. Journaux et fichiers de travail sont écrits hors du dossier du site. Tous les messages et l'aide : --lang fr|en|auto (python oars2site.py --help).
Mode d'emploi : docs/fr/CONVERTIR_OARS.md (anglais : docs/en/CONVERT_OARS.md).
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

# <<I18N_PY>>
def _i18n_boot():   # depuis les sources : charge src/i18n_py.py ; fabriqué par build.py (dist\\) : ce bloc est remplacé par le texte de i18n_py.py avec les langues intégrées
    import importlib.util, pathlib
    here = pathlib.Path(__file__).resolve().parent
    for p in (here / "i18n_py.py", here.parent / "src" / "i18n_py.py"):
        if p.is_file():
            spec = importlib.util.spec_from_file_location("i18n_py", p)
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            return m
    raise SystemExit("i18n_py.py not found / introuvable")


_I18N = _i18n_boot()
_tr, i18n_add_common = _I18N._tr, _I18N.i18n_add_common
# <</I18N_PY>>

VERSION = "__VERSION__"      # remplacé par build.py (fichier VERSION) dans dist/oars2site.py
MARK = "__MARK__"      # empreinte du fichier fabriqué, inscrite par build.py ; reste telle quelle depuis tools/

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass

ICI = Path(__file__).resolve().parent
OUTILS = ("oar2glb.py", "glb2tiles.py", "glb2html.py")
VERSION_TEX_SIZE = (1, 10, 20)      # première version de oar2glb.py qui connaît --tex-size
VERSION_TEX_QUALITY = (1, 10, 21)   # première version qui connaît --tex-quality seul
VERSION_CHECK_CONVOAR = (1, 15, 82)  # première version qui connaît --check-convoar


def version_tag():
    return VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)


def trouver_outils(arg):
    cands = [Path(arg)] if arg else [ICI, ICI / "dist", ICI / "web_3d" / "dist", Path.cwd(), Path.cwd() / "dist"]
    for d in cands:
        if all((d / o).exists() for o in OUTILS):
            return d.resolve()
    sys.exit(_tr("py.oars2site.erreur_outils_introuvables", ", ".join(str(c) for c in cands)))


def nom_region(oar):
    """nom de fichier -> nom de région : lettres, chiffres, _ et - seulement (c'est un nom de dossier et une partie de l'adresse web)"""
    n = re.sub(r"[^A-Za-z0-9_-]+", "_", oar.name.split(".")[0]).strip("_")
    return n or "region"


def nom_affiche(oar):
    """1.15.230 : nom montre dans la carte des mondes et l'onglet (titre de la config) : le nom de l'OAR sans son extension, les _ lus comme des espaces,
    60 caractères au plus (Anawigi's Garden.oar -> Anawigi's Garden, Green_Valley.oar -> Green Valley) ; le dossier et l'adresse gardent nom_region"""
    return " ".join(Path(oar.name).stem.replace("_", " ").split())[:60]


def sons_site(fj, fd, dest, nom):
    """1.15.231 : zones de son ecrites par oar2glb (X.sounds.json) ajoutees a NOM.zones.json (seulement les identifiants absents : rien n'est retire ni remplace,
    une zone que tu as changee reste telle quelle), fichiers copies dans le dossier de la region (sons/...) ; rend (ajoutees, deja la, fichier des zones) ou None"""
    if not fj.exists():
        return None
    try:
        nouv = json.loads(fj.read_text(encoding="utf-8")).get("zones") or []
    except (OSError, ValueError, AttributeError):
        return None
    if fd.is_dir():
        shutil.copytree(str(fd), str(dest), dirs_exist_ok=True)
    zf = dest / (nom + ".zones.json")
    try:
        brut = zf.read_bytes() if zf.exists() else b""
        cur = json.loads(brut.decode("utf-8-sig")) if brut.strip() else []
    except (OSError, ValueError):
        return 0, len(nouv), zf      # fichier des zones illisible : on n'y touche pas
    if not isinstance(cur, list):
        return 0, len(nouv), zf
    ids = {str(z.get("id")) for z in cur if isinstance(z, dict)}
    plus = [z for z in nouv if isinstance(z, dict) and str(z.get("id")) not in ids]
    if plus:
        if brut:
            (dest / (nom + ".zones.json.bak")).write_bytes(brut)
        txt = json.dumps(cur + plus, ensure_ascii=False, indent=1).encode("utf-8")
        zf.write_bytes(txt.replace(b"\n", b"\r\n") if b"\r\n" in brut else txt)
    return len(plus), len(nouv) - len(plus), zf


def lister_oars(dossier, only):
    rx = re.compile(only, re.IGNORECASE) if only else None
    out = []
    for p in sorted(Path(dossier).iterdir()):
        if p.is_file() and p.suffix.lower() in (".oar", ".tgz") and (not rx or rx.search(p.stem)):
            out.append(p)
    return out


class Journal:
    def __init__(self, chemin):
        chemin.parent.mkdir(parents=True, exist_ok=True)
        self.f = open(chemin, "a", encoding="utf-8", errors="replace")

    def ecrire(self, texte):
        self.f.write(texte)
        self.f.flush()

    def fermer(self):
        self.f.close()


LIGNE_RETIRE = re.compile(r"^\[[^\]]+\] node \d+ '.*' \D*\[([^\[\],]+), ([^\[\],]+), ([^\[\],]+)\]")      # py.oar2glb.hors_region_node_0_1_a, dans les 5 langues
FIN_OK = "[end] ok"


def objets_a_reprendre(journal, cote=1300.0, haut=10000.0):
    """1.16.15 : d'apres le journal d'une region, objets retires par oar2glb.py avant la 1.16.15 (plus de 600 m de haut, plus de 10 m du bord) et qu'il garde maintenant.
    0 si une conversion reussie a suivi. cote : large, la taille de la region n'est pas dans le journal ; au pire, une region est refaite pour rien, une seule fois"""
    trouves = set()
    try:
        with open(journal, encoding="utf-8", errors="replace") as f:
            for ligne in f:
                if ligne.startswith(FIN_OK):
                    trouves.clear()
                    continue
                m = LIGNE_RETIRE.match(ligne)
                if m:
                    try:
                        x, y, z = (float(v) for v in m.groups())
                    except ValueError:
                        continue
                    if -cote <= x <= 4096 + cote and -cote <= -z <= 4096 + cote and abs(y) <= haut:
                        trouves.add(ligne)
    except OSError:
        pass
    return len(trouves)


def langue_courante():
    """code de la langue des messages (--lang) : dans dist\\ le texte de i18n_py.py est intégré à ce fichier (I18N_LANG est une de ses variables) ;
    depuis les sources, c'est celle du module chargé (_I18N)"""
    try:
        return I18N_LANG
    except NameError:
        return _I18N.I18N_LANG


def env_outils():
    """environnement des outils lancés : sans console, en UTF-8, dans la langue de ce script"""
    return dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", WEB3D_LANG=langue_courante())


def lancer(cmd, journal, timeout_min, cwd=None):
    """lance un outil : pas de saisie (entrée fermée), UTF-8, même langue ; la sortie est ajoutée au journal ; rend (code, secondes)"""
    journal.ecrire("\n$ " + " ".join('"%s"' % c if " " in c else c for c in cmd) + "\n")
    t0 = time.time()
    try:
        r = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env_outils(), cwd=cwd,
                           timeout=(timeout_min * 60 if timeout_min else None))
        journal.ecrire(r.stdout.decode("utf-8", "replace"))
        code = r.returncode
    except subprocess.TimeoutExpired as e:
        journal.ecrire((e.stdout or b"").decode("utf-8", "replace") + "\n" + _tr("py.oars2site.journal_delai", timeout_min) + "\n")
        code = 124
    return code, time.time() - t0


def _mul(a, b):              # matrices 4 x 4 en colonnes, comme glTF
    return [sum(a[k * 4 + l] * b[c * 4 + k] for k in range(4)) for c in range(4) for l in range(4)]


def _locale(n):
    if "matrix" in n:
        return n["matrix"]
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    sx, sy, sz = n.get("scale", [1, 1, 1])
    t = n.get("translation", [0, 0, 0])
    return [(1 - 2 * (y * y + z * z)) * sx, 2 * (x * y + z * w) * sx, 2 * (x * z - y * w) * sx, 0,
            2 * (x * y - z * w) * sy, (1 - 2 * (x * x + z * z)) * sy, 2 * (y * z + x * w) * sy, 0,
            2 * (x * z + y * w) * sz, 2 * (y * z - x * w) * sz, (1 - 2 * (x * x + y * y)) * sz, 0, t[0], t[1], t[2], 1]


def mesurer_glb(p):
    """1.15.300 : (centre, {nom: [positions]}) d'un GLB, lu dans son en-tete. centre = moyenne des origines des morceaux, un par primitive, comme setModel de la page
    (core.js) : la page y met le milieu d'une region en un seul GLB, a 15 m de haut. Fichier illisible : None"""
    try:
        with open(p, "rb") as f:
            t = f.read(20)
            j = json.loads(f.read(int.from_bytes(t[12:16], "little")).decode("utf-8"))
        ns, ms = j["nodes"], j.get("meshes", [])
        pile = [(i, _locale(ns[i])) for i in j["scenes"][j.get("scene", 0)]["nodes"]]
        som, nb, noms = [0.0, 0.0, 0.0], 0, {}
        while pile:
            i, m = pile.pop()
            if (ns[i].get("extras") or {}).get("far"):      # 1.16.15 : objet garde loin de la region (oar2glb.py) : la page ne le compte pas dans le centre
                continue
            if ns[i].get("name"):
                noms.setdefault(ns[i]["name"], []).append(m[12:15])
            if "mesh" in ns[i]:
                k = len(ms[ns[i]["mesh"]]["primitives"])
                nb += k
                som = [som[a] + m[12 + a] * k for a in range(3)]
            pile += [(c, _mul(m, _locale(ns[c]))) for c in ns[i].get("children", [])]
        return ([v / nb for v in som], noms) if nb else None
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return None


def meme_repere(a, b):
    """les objets de l'ancien modele se retrouvent-ils aux memes places dans le nouveau ? (au moins 3, et 40 % d'entre eux, a 20 cm pres) : sinon l'OAR a trop change"""
    vus = {(n, round(q[0] * 5) + i, round(q[1] * 5) + j, round(q[2] * 5) + k) for n in b for q in b[n] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)}
    tous = [(n, p) for n in a for p in a[n]]
    pareils = sum((n, round(p[0] * 5), round(p[1] * 5), round(p[2] * 5)) in vus for n, p in tous)
    return pareils >= 3 and pareils / len(tous) >= 0.4


def ecart_repere(dest, nom, glb, mode):
    """1.15.300 : de combien les positions de la region (repere de la page) doivent bouger quand son modele est remplace : [dx, dy, dz], None si rien a faire,
    False si l'ancien et le nouveau modele ne se ressemblent pas assez. Avant la copie du nouveau modele dans le site. Tuiles : repere d'origine, sans centrage"""
    try:
        cfg = json.loads((dest / (nom + ".config.json")).read_text(encoding="utf-8-sig"))
        tourne = round(float(cfg.get("rotate") or 0) / 90) % 4
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    sans = [0.0, 15.0, 0.0]
    ancien, nouveau = dest / (nom + ".glb"), None
    if cfg.get("tiles") and (dest / str(cfg["tiles"])).is_file():
        if mode == "tiles":
            return None
        ca = sans
    else:
        va, nouveau = mesurer_glb(ancien), mesurer_glb(glb)
        if not va or not nouveau:
            return None
        if not meme_repere(va[1], nouveau[1]):
            return False
        ca = va[0]
    if mode == "tiles":
        cn = sans
    else:
        nouveau = nouveau or mesurer_glb(glb)
        if not nouveau:
            return None
        cn = nouveau[0]
    dx, dy, dz = (ca[k] - cn[k] for k in range(3))
    for _ in range(tourne):          # region tournee : l'ecart tourne avec elle (quart de tour de three.js autour de la verticale)
        dx, dz = dz, -dx
    return [dx, dy, dz] if max(abs(dx), abs(dy), abs(dz)) >= 0.005 else None


def recaler(dest, nom, d):
    """1.15.300 : ajoute l'ecart d aux zones posees a la main (NOM.zones.json et zones de la config), a la vue de depart et a la mer ; les zones de la conversion
    (cle oar) se placent seules. Anciens fichiers en .bak. Rend le nombre de zones deplacees"""
    r = lambda v, k: round(v + d[k], 3)
    nombre = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    point = lambda p: [r(p[k], k) for k in range(3)] + list(p[3:]) if isinstance(p, list) and len(p) >= 3 and all(nombre(v) for v in p[:3]) else p

    def zones(liste):
        nb = 0
        for z in liste if isinstance(liste, list) else []:
            if not isinstance(z, dict) or z.get("oar"):
                continue
            for k, c in enumerate("xyz"):
                if nombre(z.get(c)):
                    z[c] = r(z[c], k)
            for c in ("pos", "aim", "laim"):
                if c in z:
                    z[c] = point(z[c])
            for c in ("sweep", "lswp"):
                if isinstance(z.get(c), list):
                    z[c] = [point(p) for p in z[c]]
            nb += 1
        return nb

    total = 0
    for f in (dest / (nom + ".zones.json"), dest / (nom + ".config.json")):
        try:
            brut = f.read_bytes()
            o = json.loads(brut.decode("utf-8-sig"))
        except (OSError, ValueError):
            continue
        if isinstance(o, dict):
            total += zones(o.get("zones"))
            if "target" in o:
                o["target"] = point(o["target"])
            for c, k in (("holeX", 0), ("seaY", 1), ("holeZ", 2)):
                if nombre(o.get(c)):
                    o[c] = r(o[c], k)
        else:
            total += zones(o)
        txt = json.dumps(o, ensure_ascii=False, indent=1).encode("utf-8")
        f.with_name(f.name + ".bak").write_bytes(brut)
        f.write_bytes(txt.replace(b"\n", b"\r\n") if b"\r\n" in brut else txt)
    return total


def convertir(oar, a, outils, site, travail, journal):
    """une région ; rend un dict pour le rapport"""
    nom = nom_region(oar)
    rep = {"oar": oar.name, "region": nom, "status": "failed", "address": "index.html?region=%s/%s" % (nom, nom), "seconds": 0, "mode": None, "message": ""}
    t0 = time.time()
    config = site / nom / (nom + ".config.json")
    if config.exists() and not a.force and config.stat().st_mtime >= oar.stat().st_mtime:
        rep.update(status="skipped", message=_tr("py.oars2site.msg_deja_fait"))
        return rep
    py = sys.executable
    tr = a.timeout_min
    glb_voisin = oar.with_suffix(".glb")
    lum_voisin = oar.with_name(oar.stem + ".lights.json")         # 1.15.81 : lumières écrites par oar2glb à côté de l'OAR (seulement si l'OAR en a)
    snd_voisin, snd_voisin_d = oar.with_name(oar.stem + ".sounds.json"), oar.with_name(oar.stem + ".sounds")   # 1.15.231 : sons d'ambiance (oar2glb)
    portes_voisin = oar.with_name(oar.stem + ".doors.json")      # 1.15.272 : portes (oar2glb)
    tp_voisin = oar.with_name(oar.stem + ".teleports.json")      # 1.16.25 : panneaux de téléportation (oar2glb)
    veh_voisin = oar.with_name(oar.stem + ".vehicles.json")      # 1.16.30 : véhicules (oar2glb)
    img_voisin, img_voisin_d = oar.with_name(oar.stem + ".slides.json"), oar.with_name(oar.stem + ".slides")   # 1.16.36 : objets qui changent d'image (oar2glb)
    fx_voisin, fx_voisin_d = oar.with_name(oar.stem + ".effects.json"), oar.with_name(oar.stem + ".effects")   # 1.16.41 : feux, fumees et fontaines au clic (oar2glb)
    ps_voisin, ps_voisin_d = oar.with_name(oar.stem + ".particles.json"), oar.with_name(oar.stem + ".particles")   # 1.15.240 : particules (oar2glb)
    if glb_voisin.exists() and not a.reuse_glb:
        rep["message"] = _tr("py.oars2site.msg_glb_voisin", glb_voisin.name)
        return rep
    w = travail / nom
    if w.exists():
        shutil.rmtree(w)
    w.mkdir(parents=True)
    glb = w / (nom + ".glb")
    lum = w / (nom + ".lights.json")
    snd, snd_d = w / (nom + ".sounds.json"), w / (nom + ".sounds")
    portes = w / (nom + ".doors.json")
    tp = w / (nom + ".teleports.json")
    veh = w / (nom + ".vehicles.json")
    img, img_d = w / (nom + ".slides.json"), w / (nom + ".slides")
    fx, fx_d = w / (nom + ".effects.json"), w / (nom + ".effects")
    ps, ps_d = w / (nom + ".particles.json"), w / (nom + ".particles")
    if a.reuse_glb and glb_voisin.exists():
        shutil.copy2(glb_voisin, glb)
        if lum_voisin.exists():
            shutil.copy2(lum_voisin, lum)
        if portes_voisin.exists():
            shutil.copy2(portes_voisin, portes)
        if tp_voisin.exists():
            shutil.copy2(tp_voisin, tp)
        if veh_voisin.exists():
            shutil.copy2(veh_voisin, veh)
        if img_voisin.exists():
            shutil.copy2(img_voisin, img)
            if img_voisin_d.is_dir():
                shutil.copytree(str(img_voisin_d), str(img_d))
        if fx_voisin.exists():
            shutil.copy2(fx_voisin, fx)
            if fx_voisin_d.is_dir():
                shutil.copytree(str(fx_voisin_d), str(fx_d))
        if snd_voisin.exists():
            shutil.copy2(snd_voisin, snd)
            if snd_voisin_d.is_dir():
                shutil.copytree(str(snd_voisin_d), str(snd_d))
        if ps_voisin.exists():
            shutil.copy2(ps_voisin, ps)
            if ps_voisin_d.is_dir():
                shutil.copytree(str(ps_voisin_d), str(ps_d))
        journal.ecrire("\n" + _tr("py.oars2site.journal_reutilise", glb_voisin) + "\n")
    else:
        cmd = [py, str(outils / "oar2glb.py"), str(oar), "--nopause", "--pbr-size", str(a.pbr_size)]
        cmd += (["--tex-size", str(a.tex_size)] if a.tex_size else []) + (["--tex-quality", str(a.tex_quality)] if a.tex_quality is not None else []) + a.oar2glb_arg
        code, _ = lancer(cmd, journal, tr)
        if not glb_voisin.exists() or glb_voisin.stat().st_size == 0:
            rep["message"] = _tr("py.oars2site.msg_oar2glb_echec", code)
            return rep
        shutil.move(str(glb_voisin), str(glb))                      # oar2glb écrit son GLB à côté de l'OAR : on le déplace dans le dossier de travail
        if lum_voisin.exists():
            shutil.move(str(lum_voisin), str(lum))                  # 1.15.81 : ses lumières aussi
        if portes_voisin.exists():
            shutil.move(str(portes_voisin), str(portes))            # 1.15.272 : ses portes aussi
        if tp_voisin.exists():
            shutil.move(str(tp_voisin), str(tp))                    # 1.16.29 : ses panneaux de téléportation aussi (oublié en 1.16.25 : la conversion retirait ceux du site)
        if veh_voisin.exists():
            shutil.move(str(veh_voisin), str(veh))
        if img_voisin.exists():
            shutil.move(str(img_voisin), str(img))                  # 1.16.36
        if img_voisin_d.is_dir():
            shutil.move(str(img_voisin_d), str(img_d))
        if fx_voisin.exists():
            shutil.move(str(fx_voisin), str(fx))                    # 1.16.41
        if fx_voisin_d.is_dir():
            shutil.move(str(fx_voisin_d), str(fx_d))
        if snd_voisin.exists():
            shutil.move(str(snd_voisin), str(snd))                  # 1.15.231 : ses sons aussi
        if snd_voisin_d.is_dir():
            shutil.move(str(snd_voisin_d), str(snd_d))
        if ps_voisin.exists():
            shutil.move(str(ps_voisin), str(ps))                    # 1.15.240 : ses particules aussi
        if ps_voisin_d.is_dir():
            shutil.move(str(ps_voisin_d), str(ps_d))
        if code:
            journal.ecrire("\n" + _tr("py.oars2site.journal_code_garde", code) + "\n")
    mode = "glb"
    entree = [str(glb)]
    note = ""
    # 1.16.2 : « auto » : une région déjà en un seul GLB dans le site le reste (avant, une reconversion pouvait la passer en tuiles) ; --split always, ou --tiles-arg=--force, la découpe
    garde = a.split == "auto" and (site / nom / (nom + ".glb")).exists() and not (site / nom / (nom + ".tiles.json")).exists() and not {"--force", "--forcer"} & set(a.tiles_arg)
    if garde:
        note = _tr("py.oars2site.msg_garde_glb")
        journal.ecrire("\n" + note + "\n")
    if a.split != "never" and not garde:
        cmd = [py, str(outils / "glb2tiles.py"), str(glb), "--nopause"] + (["--force"] if a.split == "always" else []) + a.tiles_arg   # 1.15.197 : --tiles-arg
        if a.compresser and "--compress" not in a.tiles_arg:
            cmd.append("--compress")                              # 1.15.281 : tuiles compressees d'office
        code, _ = lancer(cmd, journal, tr)
        tuiles = w / (nom + ".tiles.json")
        if code == 3 and tuiles.exists():                         # tuiles ecrites, une partie non compressee : la region est bonne, seulement plus lourde
            code, note = 0, _tr("py.oars2site.msg_compression")
        if code:
            rep["message"] = _tr("py.oars2site.msg_glb2tiles_echec", code)
            return rep
        if tuiles.exists():
            mode, entree = "tiles", ["--tiles", str(tuiles)]
    rep["mode"] = mode
    dest = site / nom
    existait = dest.exists()
    ecart = ecart_repere(dest, nom, glb, mode) if existait and {"--update", "--maj"} & set(a.html_arg) else None      # 1.15.300 : avant que l'ancien modele soit remplace
    cmd = [py, str(outils / "glb2html.py")] + entree + ["--shared-shell", str(site / "index.html"), "-o", str(site / nom / (nom + ".html"))]
    if a.vendor:
        cmd += ["--vendor", a.vendor]
    cmd += a.html_arg
    titre = nom_affiche(oar)
    if titre and titre != nom and not ({"--update", "--maj"} & set(a.html_arg)) and not any(x == "--title" or x.startswith("--title=") for x in a.html_arg):
        cmd += ["--title", titre]         # 1.15.230 : vrai nom de l'OAR pour la carte et l'onglet ; une mise a jour (--html-arg=--update) garde le titre de la config
    if a.no_export is True:               # 1.15.200 : --no-export / --allow-export de oars2site (aussi pour une mise a jour)
        cmd.append("--no-export")
    elif a.no_export is False:
        cmd.append("--allow-export")
    elif not ({"--update", "--maj", "--no-export", "--allow-export"} & set(a.html_arg)):
        cmd.append("--no-export")         # defaut d'une region neuve ; une mise a jour (--html-arg=--update) garde la config existante
    code, _ = lancer(cmd, journal, tr)
    if code or not config.exists():
        if not existait:                 # région nouvelle : pas de dossier à moitié fait dans le site (une région déjà là reste telle quelle)
            shutil.rmtree(dest, ignore_errors=True)
        rep["message"] = _tr("py.oars2site.msg_glb2html_echec", code)
        return rep
    if ecart is not None:                # 1.15.300 : config et zones gardees, modele change : les zones posees a la main suivent le nouveau repere
        m = _tr("py.oars2site.recale_non") if ecart is False else _tr("py.oars2site.recale", recaler(dest, nom, ecart), *("%+.2f" % v for v in ecart))
        print("  " + m)
        journal.ecrire("\n" + m + "\n")
    if mode == "glb":                    # un passage précédent a pu utiliser l'autre mode : jamais d'ancien GLB complet (ni d'anciennes tuiles) dans le site
        for v in (dest / (nom + ".overview.glb"), dest / (nom + ".tiles.json")):
            if v.exists():
                v.unlink()
        shutil.rmtree(dest / (nom + ".tiles"), ignore_errors=True)
        try:                             # 1.15.300 : config gardee (--update) d'une region qui etait en tuiles : sans cette cle en moins, la page cherchait encore ses tuiles
            brut = config.read_bytes()
            c = json.loads(brut.decode("utf-8-sig"))
            if c.pop("tiles", None):
                txt = json.dumps(c, ensure_ascii=False, indent=1).encode("utf-8")
                config.write_bytes(txt.replace(b"\n", b"\r\n") if b"\r\n" in brut else txt)
        except (OSError, ValueError, AttributeError):
            pass
    elif (dest / (nom + ".glb")).exists():
        (dest / (nom + ".glb")).unlink()
    lum_site = dest / (nom + ".lights.json")                       # 1.15.81 : NOM.lights.json suit la région ; plus de lumières : l'ancien fichier est retiré
    if lum.exists():
        shutil.copy2(lum, lum_site)
    elif lum_site.exists():
        lum_site.unlink()
    portes_site = dest / (nom + ".doors.json")                     # 1.15.272 : NOM.doors.json suit la région, comme les lumières
    if portes.exists():
        shutil.copy2(portes, portes_site)
    elif portes_site.exists():
        portes_site.unlink()
    tp_site = dest / (nom + ".teleports.json")                     # 1.16.25 : NOM.teleports.json suit la région, comme les portes
    if tp.exists():
        shutil.copy2(tp, tp_site)
    elif tp_site.exists():
        tp_site.unlink()
    veh_site = dest / (nom + ".vehicles.json")                     # 1.16.30 : NOM.vehicles.json de même
    if veh.exists():
        shutil.copy2(veh, veh_site)
    elif veh_site.exists():
        veh_site.unlink()
    img_site, img_site_d = dest / (nom + ".slides.json"), dest / (nom + ".slides")   # 1.16.36 : NOM.slides.json et NOM.slides/ de même
    shutil.rmtree(img_site_d, ignore_errors=True)
    if img.exists():
        shutil.copy2(img, img_site)
        if img_d.is_dir():
            shutil.copytree(str(img_d), str(img_site_d))
    elif img_site.exists():
        img_site.unlink()
    fx_site, fx_site_d = dest / (nom + ".effects.json"), dest / (nom + ".effects")   # 1.16.41 : NOM.effects.json et NOM.effects/ de même
    shutil.rmtree(fx_site_d, ignore_errors=True)
    if fx.exists():
        shutil.copy2(fx, fx_site)
        if fx_d.is_dir():
            shutil.copytree(str(fx_d), str(fx_site_d))
    elif fx_site.exists():
        fx_site.unlink()
    ps_site, ps_site_d = dest / (nom + ".particles.json"), dest / (nom + ".particles")   # 1.15.240 : NOM.particles.json et NOM.particles/ suivent la region ; plus de particules : retires
    shutil.rmtree(ps_site_d, ignore_errors=True)
    if ps.exists():
        shutil.copy2(ps, ps_site)
        if ps_d.is_dir():
            shutil.copytree(str(ps_d), str(ps_site_d))
    elif ps_site.exists():
        ps_site.unlink()
    rs = sons_site(snd, snd_d, dest, nom)                         # 1.15.231 : zones de son ajoutees a NOM.zones.json, fichiers dans NOM/sons/
    if rs:
        m = _tr("py.oars2site.sons_zones", rs[0], rs[1], rs[2].name)
        print("  " + m)
        journal.ecrire("\n" + m + "\n")
    if a.thumbs:
        for ext in (".jpg", ".png", ".webp"):
            v = Path(a.thumbs) / (nom + ext)
            if v.exists():
                shutil.copy2(v, site / nom / (nom + ext))
                break
    if mode == "glb" and a.compresser and (dest / (nom + ".glb")).exists():      # 1.15.285 : region en un seul GLB : compressee d'office, comme les tuiles ; un echec laisse l'original
        code, _ = lancer([py, str(outils / "glb2tiles.py"), "--compress-site", str(site), "--only", "^" + re.escape(nom) + "$", "--nopause"], journal, tr)
        if code:
            note = _tr("py.oars2site.msg_compression")
    rep.update(status="ok", message=note)
    rep["seconds"] = round(time.time() - t0, 1)
    return rep


def portes_seules(oars, a, outils, site, travail):
    """1.15.273 : --doors-only : refait seulement NOM.doors.json des regions deja dans le site (ni convoar, ni GLB, ni config) ; une ligne par region"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    avec = total = sans = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f = site / nom / (nom + ".doors.json")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        if f.exists() and not a.force and f.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(travail / "logs" / (nom + ".doors.log"))
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--doors-only", "--nopause", "--output", str(f)], journal, a.timeout_min)
        journal.fermer()
        n = 0
        if not code and f.exists():
            try:
                n = len(json.loads(f.read_text(encoding="utf-8"))["doors"])
            except (ValueError, KeyError, TypeError):
                code = 1
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, travail / "logs" / (nom + ".doors.log")), flush=True)
        elif n:
            avec, total = avec + 1, total + n
            print(_tr("py.oars2site.portes_nb", n, "%.0f" % s), flush=True)
        else:
            sans += 1
            print(_tr("py.oars2site.portes_zero", "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr("py.oars2site.portes_bilan", total, avec, sans, saute, ko))
    return 1 if ko else 0


def lumieres_seules(oars, a, outils, site, travail):
    """1.16.16 : --lights-only : refait seulement NOM.lights.json des regions deja dans le site (ni convoar, ni GLB, ni config) ; une ligne par region"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    total = clics = refaites = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f, log = site / nom / (nom + ".lights.json"), travail / "logs" / (nom + ".lights.log")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        fini = log.exists() and log.read_text(encoding="utf-8", errors="replace").rstrip().endswith(FIN_OK)      # une region sans lumiere n'a pas de fichier : son journal dit qu'elle est faite
        if fini and not a.force and log.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(log)
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--lights-only", "--nopause", "--output", str(f)], journal, a.timeout_min)
        l = []
        if not code and f.exists():
            try:
                l = json.loads(f.read_text(encoding="utf-8"))["lights"]
            except (ValueError, KeyError, TypeError):
                code = 1
        if not code:
            journal.ecrire("\n" + FIN_OK + "\n")
        journal.fermer()
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, log), flush=True)
            continue
        c = sum("click" in e for e in l)
        total, clics, refaites = total + len(l), clics + c, refaites + 1
        print(_tr("py.oars2site.lum_nb", len(l), c, "%.0f" % s) if l else _tr("py.oars2site.lum_zero", "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr("py.oars2site.lum_bilan", total, clics, refaites, saute, ko))
    return 1 if ko else 0


def lieux_tp(fiches):
    """1.16.26 : nombre de lieux ou menent les panneaux : deux arrivees a 3 m au plus ne font qu'une ligne dans la page"""
    l = []
    for e in fiches:
        if not any(sum((a - b) ** 2 for a, b in zip(e["to"], q)) <= 9 for q in l):
            l.append(e["to"])
    return len(l)


def teleports_seuls(oars, a, outils, site, travail, sorte="teleports", mots=("py.oars2site.tp_nb", "py.oars2site.tp_zero", "py.oars2site.tp_bilan"), compte=lambda l: lieux_tp(l)):
    """1.16.25 : --teleports-only : refait seulement NOM.teleports.json des regions deja dans le site (ni convoar, ni GLB, ni config) ; une ligne par region.
    1.16.30 : --vehicles-only : de meme pour NOM.vehicles.json (sorte) ; 1.16.36 : --slides-only : NOM.slides.json et NOM.slides/ ; 1.16.41 : --effects-only : de meme"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    total = avec = sans = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f, log = site / nom / (nom + "." + sorte + ".json"), travail / "logs" / (nom + "." + sorte + ".log")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        fini = log.exists() and log.read_text(encoding="utf-8", errors="replace").rstrip().endswith(FIN_OK)
        if fini and not a.force and log.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(log)
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--%s-only" % sorte, "--nopause", "--output", str(f)], journal, a.timeout_min)
        n = 0
        if not code and f.exists():
            try:
                n = compte(json.loads(f.read_text(encoding="utf-8"))[sorte])
            except (ValueError, KeyError, TypeError):
                code = 1
        if not code:
            journal.ecrire("\n" + FIN_OK + "\n")
        journal.fermer()
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, log), flush=True)
            continue
        total, avec, sans = total + n, avec + (n > 0), sans + (n == 0)
        print(_tr(mots[0], n, "%.0f" % s) if n else _tr(mots[1], "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr(mots[2], total, avec, sans, saute, ko))
    return 1 if ko else 0


def sons_seuls(oars, a, outils, site, travail):
    """1.17.40 : --sounds-only : relit seulement les sons des OAR des regions deja dans le site (ni convoar, ni GLB, ni config) et ajoute a NOM.zones.json ceux qui n'y sont pas ;
    rien n'est retire ni remplace (sons_site)"""
    faits = [o for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()]
    if len(faits) < len(oars):
        print(_tr("py.oars2site.portes_hors_site", len(oars) - len(faits)))
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    total = avec = sans = saute = ko = 0
    for k, o in enumerate(faits, 1):
        nom = nom_region(o)
        f, d, log = travail / (nom + ".sounds.json"), travail / (nom + ".sounds"), travail / "logs" / (nom + ".sounds.log")
        print("[%*d/%d] %s : " % (len(str(len(faits))), k, len(faits), o.stem), end="", flush=True)
        fini = log.exists() and log.read_text(encoding="utf-8", errors="replace").rstrip().endswith(FIN_OK)
        if fini and not a.force and log.stat().st_mtime >= o.stat().st_mtime:
            saute += 1
            print(_tr("py.oars2site.portes_deja"), flush=True)
            continue
        if a.dry_run:
            print(_tr("py.oars2site.portes_a_faire"), flush=True)
            continue
        journal = Journal(log)
        code, s = lancer([sys.executable, str(outils / "oar2glb.py"), str(o), "--sounds-only", "--nopause", "--output", str(f)], journal, a.timeout_min)
        r = None if code else sons_site(f, d, site / nom, nom)
        if r and not r[0] and not zones_lisibles(r[2]):
            code = 1                          # fichier des zones abime : laisse tel quel, et dit
        if not code:
            journal.ecrire("\n" + FIN_OK + "\n")
        journal.fermer()
        if f.exists():
            f.unlink()
        shutil.rmtree(d, ignore_errors=True)
        if code:
            ko += 1
            print(_tr("py.oars2site.portes_echec", code, log), flush=True)
            continue
        n, deja = (r[0], r[1]) if r else (0, 0)
        total, avec, sans = total + n, avec + (n > 0), sans + (n == 0)
        print(_tr("py.oars2site.son_nb", n, deja, "%.0f" % s), flush=True)
    if not a.dry_run:
        print(_tr("py.oars2site.son_bilan", total, avec, sans, saute, ko))
    return 1 if ko else 0


def zones_lisibles(zf):
    try:
        return not zf.exists() or not zf.read_bytes().strip() or isinstance(json.loads(zf.read_text(encoding="utf-8-sig")), list)
    except (OSError, ValueError):
        return False


def version_outil(outils, nom):
    """(majeur, mineur, correctif) lu avec --version de l'outil, ou None"""
    r = subprocess.run([sys.executable, str(outils / nom), "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env_outils())
    m = re.search(rb"(\d+)\.(\d+)\.(\d+)", r.stdout)
    return tuple(int(x) for x in m.groups()) if m else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=_tr("py.oars2site.desc", version_tag()), epilog=_tr("py.oars2site.epilog"),
                                 formatter_class=argparse.RawDescriptionHelpFormatter, add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version=f"oars2site {version_tag()}", help=_tr("py.common.version"))
    ap.add_argument("oars", help=_tr("py.oars2site.help.oars"))
    ap.add_argument("site", help=_tr("py.oars2site.help.site"))
    ap.add_argument("--tools", help=_tr("py.oars2site.help.tools"))
    ap.add_argument("--only", help=_tr("py.oars2site.help.only"))
    ap.add_argument("--pbr-size", type=int, default=512, metavar="N", help=_tr("py.oars2site.help.pbr_size"))
    ap.add_argument("--tex-size", type=int, default=0, metavar="N", help=_tr("py.oars2site.help.tex_size"))
    ap.add_argument("--tex-quality", type=int, default=None, metavar="Q", help=_tr("py.oars2site.help.tex_quality"))
    ap.add_argument("--split", choices=("auto", "never", "always"), default="auto", help=_tr("py.oars2site.help.split"))
    ap.add_argument("--thumbs", help=_tr("py.oars2site.help.thumbs"))
    ap.add_argument("--vendor", help=_tr("py.oars2site.help.vendor"))
    ap.add_argument("--work", help=_tr("py.oars2site.help.work"))
    ap.add_argument("--timeout-min", type=float, default=0, metavar="MIN", help=_tr("py.oars2site.help.timeout"))
    ap.add_argument("--force", action="store_true", help=_tr("py.oars2site.help.force"))
    ap.add_argument("--reuse-glb", action="store_true", help=_tr("py.oars2site.help.reuse_glb"))
    ap.add_argument("--keep-work", action="store_true", help=_tr("py.oars2site.help.keep_work"))
    ap.add_argument("--oar2glb-arg", action="append", default=[], metavar="ARG", help=_tr("py.oars2site.help.oar2glb_arg"))
    ap.add_argument("--html-arg", action="append", default=[], metavar="ARG", help=_tr("py.oars2site.help.html_arg"))
    ap.add_argument("--tiles-arg", action="append", default=[], metavar="ARG", help=_tr("py.oars2site.help.tiles_arg"))   # 1.15.197
    ap.add_argument("--no-compress", dest="compresser", action="store_false", help=_tr("py.oars2site.help.no_compress"))   # 1.15.281
    ap.add_argument("--no-export", dest="no_export", action="store_const", const=True, default=None, help=_tr("py.oars2site.help.no_export"))   # 1.15.200
    ap.add_argument("--allow-export", dest="no_export", action="store_const", const=False, default=None, help=_tr("py.oars2site.help.allow_export"))
    ap.add_argument("--doors-only", action="store_true", help=_tr("py.oars2site.help.doors_only"))   # 1.15.273
    ap.add_argument("--lights-only", action="store_true", help=_tr("py.oars2site.help.lights_only"))   # 1.16.16
    ap.add_argument("--teleports-only", action="store_true", help=_tr("py.oars2site.help.teleports_only"))   # 1.16.25
    ap.add_argument("--vehicles-only", action="store_true", help=_tr("py.oars2site.help.vehicles_only"))   # 1.16.30
    ap.add_argument("--slides-only", action="store_true", help=_tr("py.oars2site.help.slides_only"))   # 1.16.36
    ap.add_argument("--effects-only", action="store_true", help=_tr("py.oars2site.help.effects_only"))   # 1.16.41
    ap.add_argument("--sounds-only", action="store_true", help=_tr("py.oars2site.help.sounds_only"))   # 1.17.40
    ap.add_argument("--missing-objects", action="store_true", help=_tr("py.oars2site.help.missing_objects"))   # 1.16.15
    ap.add_argument("--dry-run", action="store_true", help=_tr("py.oars2site.help.dry_run"))
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)

    outils = trouver_outils(a.tools)
    if a.tex_size or a.tex_quality is not None:
        if a.tex_size and not 16 <= a.tex_size <= 8192:
            sys.exit(_tr("py.oars2site.erreur_tex_size"))
        if a.tex_quality is not None and not 1 <= a.tex_quality <= 95:
            sys.exit(_tr("py.oars2site.erreur_tex_quality"))
        besoin = VERSION_TEX_QUALITY if a.tex_quality is not None else VERSION_TEX_SIZE
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < besoin:
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"),
                         "--tex-quality" if a.tex_quality is not None else "--tex-size", ".".join(str(x) for x in besoin)))
    if a.sounds_only:                     # 1.17.40
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 17, 40):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--sounds-only", "1.17.40"))
    elif a.effects_only:                  # 1.16.41
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 41):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--effects-only", "1.16.41"))
    elif a.slides_only:                  # 1.16.36
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 36):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--slides-only", "1.16.36"))
    elif a.vehicles_only:                # 1.16.30
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 30):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--vehicles-only", "1.16.30"))
    elif a.teleports_only:               # 1.16.25
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 25):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--teleports-only", "1.16.25"))
    elif a.lights_only:                  # 1.16.16
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 16):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--lights-only", "1.16.16"))
    elif a.doors_only:                   # 1.15.273
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 15, 272):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--doors-only", "1.15.272"))
    elif not a.reuse_glb:                # 1.15.82 : convoar introuvable : arrêt avant le premier OAR (au lieu d'un échec par région)
        version = version_outil(outils, "oar2glb.py")
        if version and version >= VERSION_CHECK_CONVOAR:
            r = subprocess.run([sys.executable, str(outils / "oar2glb.py"), "--check-convoar"] + a.oar2glb_arg, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env_outils())
            if r.returncode:
                sys.exit(_tr("py.oars2site.erreur_convoar", outils / "oar2glb.py", r.stdout.decode("utf-8", "replace").strip()))
    oars_dir = Path(a.oars)
    if not oars_dir.is_dir():
        sys.exit(_tr("py.oars2site.erreur_pas_un_dossier", oars_dir))
    site = Path(a.site).resolve()
    travail = Path(a.work).resolve() if a.work else site.with_name(site.name + "_work")
    oars = lister_oars(oars_dir, a.only)
    if not oars:
        sys.exit(_tr("py.oars2site.erreur_aucun_oar", oars_dir))
    if a.missing_objects:                # 1.16.15 : seules les regions du site dont le journal montre des objets retires que oar2glb.py garde maintenant ; reglages et zones gardes
        version = version_outil(outils, "oar2glb.py")
        if version is None or version < (1, 16, 15):
            sys.exit(_tr("py.oars2site.erreur_oar2glb_ancien", ".".join(str(x) for x in version) if version else _tr("py.oars2site.version_inconnue"), "--missing-objects", "1.16.15"))
        n = {o: objets_a_reprendre(travail / "logs" / (nom_region(o) + ".log")) for o in oars if (site / nom_region(o) / (nom_region(o) + ".config.json")).exists()}
        oars = [o for o in oars if n.get(o)]
        print(_tr("py.oars2site.objets_a_reprendre", len(oars), sum(n.values())))
        if not oars:
            return 0
        a.force = True
        if "--update" not in a.html_arg:
            a.html_arg.append("--update")
    noms = {}
    for o in oars:
        noms.setdefault(nom_region(o), []).append(o.name)
    dup = {n: f for n, f in noms.items() if len(f) > 1}
    if dup:
        sys.exit(_tr("py.oars2site.erreur_noms_en_double", "; ".join("%s <- %s" % (n, ", ".join(f)) for n, f in dup.items())))
    print(_tr("py.oars2site.banniere", outils, site, travail, len(oars)))
    if a.sounds_only:
        return sons_seuls(oars, a, outils, site, travail)
    if a.effects_only:
        return teleports_seuls(oars, a, outils, site, travail, "effects", ("py.oars2site.fx_nb", "py.oars2site.fx_zero", "py.oars2site.fx_bilan"), len)
    if a.slides_only:
        return teleports_seuls(oars, a, outils, site, travail, "slides", ("py.oars2site.img_nb", "py.oars2site.img_zero", "py.oars2site.img_bilan"), len)
    if a.vehicles_only:
        return teleports_seuls(oars, a, outils, site, travail, "vehicles", ("py.oars2site.veh_nb", "py.oars2site.veh_zero", "py.oars2site.veh_bilan"), len)
    if a.teleports_only:
        return teleports_seuls(oars, a, outils, site, travail)
    if a.lights_only:
        return lumieres_seules(oars, a, outils, site, travail)
    if a.doors_only:
        return portes_seules(oars, a, outils, site, travail)
    if a.dry_run:
        for o in oars:
            fait = (site / nom_region(o) / (nom_region(o) + ".config.json")).exists() and not a.force
            print(_tr("py.oars2site.dry_saute", o.name, site, nom_region(o)) if fait else _tr("py.oars2site.dry_convertir", o.name, site, nom_region(o)))
        if not (site / "carte.html").exists():
            print(_tr("py.oars2site.dry_carte", site))
        return 0
    if a.compresser and a.split != "never" and not (shutil.which("gltfpack") or shutil.which("npx")):   # 1.15.281
        a.compresser = False
        print(_tr("py.oars2site.sans_gltfpack"))
    site.mkdir(parents=True, exist_ok=True)
    (travail / "logs").mkdir(parents=True, exist_ok=True)
    carte = site / "carte.html"
    if not carte.exists():               # la page de la carte des mondes : copiée au début si elle manque, jamais écrasée
        if (outils / "carte.html").is_file():
            shutil.copy2(outils / "carte.html", carte)
            print(_tr("py.oars2site.carte_copiee"))
        else:
            print(_tr("py.oars2site.carte_absente", outils))
    if not (site / "avatars").exists() and (outils / "avatars").is_dir():      # 1.16.72 : avatars proposes dans Reglages, jamais ecrases
        shutil.copytree(outils / "avatars", site / "avatars")
        print(_tr("py.oars2site.avatars_copies"))
    rapport = []
    for k, o in enumerate(oars, 1):
        journal = Journal(travail / "logs" / (nom_region(o) + ".log"))
        journal.ecrire("=== %s : %s ===\n" % (datetime.datetime.now().isoformat(timespec="seconds"), o))
        print(_tr("py.oars2site.progres", k, len(oars), o.name), flush=True)
        try:
            r = convertir(o, a, outils, site, travail, journal)
        except Exception as e:                       # une région ne doit jamais arrêter les autres
            r = {"oar": o.name, "region": nom_region(o), "status": "failed", "message": _tr("py.oars2site.msg_inattendue", e), "seconds": 0, "mode": None, "address": ""}
        journal.ecrire("\n" + (FIN_OK if r["status"] == "ok" else "[end] " + r["status"]) + "\n")
        journal.fermer()
        if not a.keep_work:
            shutil.rmtree(travail / nom_region(o), ignore_errors=True)      # aussi après un échec (le journal suffit à comprendre, un GLB peut être énorme)
        rapport.append(r)
        mot = {"ok": _tr("py.oars2site.statut_ok"), "skipped": _tr("py.oars2site.statut_saute"), "failed": _tr("py.oars2site.statut_echec")}[r["status"]]
        detail = " (%s, %.0f s)" % (r["mode"], r["seconds"]) if r["status"] == "ok" else ""
        print("        " + mot + detail + (" : " + r["message"] if r["message"] else ""), flush=True)
    if any(r["status"] == "ok" for r in rapport):
        journal = Journal(travail / "logs" / "_scan-sites.log")
        code, _ = lancer([sys.executable, str(outils / "glb2html.py"), "--scan-sites", str(site)], journal, a.timeout_min)
        journal.fermer()
        print(_tr("py.oars2site.scan_ok") if code == 0 else _tr("py.oars2site.scan_echec", code, travail / "logs" / "_scan-sites.log"))
    (travail / "conversion_report.json").write_text(json.dumps(
        {"date": datetime.datetime.now().isoformat(timespec="seconds"), "site": str(site), "regions": rapport}, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = sum(r["status"] == "ok" for r in rapport)
    sk = sum(r["status"] == "skipped" for r in rapport)
    ko = sum(r["status"] == "failed" for r in rapport)
    print(_tr("py.oars2site.bilan", ok, sk, ko, travail))
    return 1 if ko else 0


if __name__ == "__main__":
    sys.exit(main())
