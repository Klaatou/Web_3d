#!/usr/bin/env python3
"""ou_est.py : LECTURE SEULE. Donne la position (x, y, z de la page : celles de la ligne d'etat) d'un objet nomme dans les tuiles d'une region,
avec l'adresse a ouvrir pour s'y poser.

Usage :
    python ou_est.py DOSSIER_TUILES --nom "fireplace flames"
Affiche jusqu'a 6 noeuds : tuile, nom, x y z, et le fragment  #pos=x,y,z  a ajouter a l'adresse de la region
(index.html?region=NOM/NOM#pos=x,y,z : le visiteur est pose a cet endroit, 2 m au-dessus de l'objet). Python 3.8 ou plus.
"""
import argparse
import glob
import json
import os
import struct
import sys

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.ouest.desc":"Position of a named object in the tiles (read only).","py.ouest.dossier_help":"folder of the region's tiles (the one holding the T_*.glb files)","py.ouest.nom_help":"name of the object to find (part of the name is enough, case ignored)","py.ouest.none":"No node with that name in these tiles."},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.ouest.desc":"Position d'un objet nommé dans les tuiles (lecture seule).","py.ouest.dossier_help":"dossier des tuiles de la région (celui qui contient les T_*.glb)","py.ouest.nom_help":"nom de l'objet cherché (une partie du nom suffit, casse ignorée)","py.ouest.none":"Aucun nœud nommé ainsi dans ces tuiles."},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce"}}''')


def _load():
    if I18N_DATA is not None:
        return I18N_DATA
    here = _pl.Path(__file__).resolve().parent
    for d in (here / "i18n", here.parent / "src" / "i18n"):
        if d.is_dir():
            return {p.stem: _json.loads(p.read_text(encoding="utf-8")) for p in sorted(d.glob("*.json"))}
    return {}


_DATA = _load()
I18N_CODES = sorted(_DATA)


def _match(tag):
    c = str(tag or "").lower().replace("-", "_").split("_")[0]
    return c if c in _DATA else None


def i18n_system_lang():
    """langue du système (variables d'environnement, locale Python, langue d'interface de Windows) ; None si inconnue"""
    for v in ("LC_ALL", "LC_MESSAGES", "LANGUAGE", "LANG"):
        c = _match(_os.environ.get(v, "").split(":")[0])
        if c:
            return c
    try:
        c = _match((_locale.getlocale()[0] or ""))
        if c:
            return c
    except Exception:
        pass
    try:
        import ctypes
        lid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        c = _match(_locale.windows_locale.get(lid, ""))
        if c:
            return c
    except Exception:
        pass
    return None


def i18n_detect_lang(argv=None):
    """--lang CODE ou --lang=CODE dans argv, sinon WEB3D_LANG, sinon la langue du système, sinon l'anglais ('auto' = laisser le système décider)"""
    argv = list(_sys.argv[1:] if argv is None else argv)
    want = None
    for i, a in enumerate(argv):
        if a == "--lang" and i + 1 < len(argv):
            want = argv[i + 1]
        elif a.startswith("--lang="):
            want = a.split("=", 1)[1]
    for cand in (want, _os.environ.get("WEB3D_LANG")):
        if cand and cand.lower() != "auto" and _match(cand):
            return _match(cand)
    return i18n_system_lang() or ("en" if "en" in _DATA else (I18N_CODES[0] if I18N_CODES else "en"))


I18N_LANG = i18n_detect_lang()


def i18n_set_lang(code):
    global I18N_LANG
    I18N_LANG = _match(code) or I18N_LANG


def _tr(key, *a):
    """texte de la clé dans la langue courante (anglais, français, clé en repli) ; avec des arguments : str.format"""
    s = None
    for lg in (I18N_LANG, "en", "fr"):
        v = _DATA.get(lg, {}).get(key)
        if isinstance(v, str):
            s = v
            break
    if s is None:
        s = key
    return s.format(*a) if a else s


def i18n_lang_help():
    """texte d'aide de l'option --lang (codes disponibles)"""
    return _tr("py.common.lang_help", ", ".join(I18N_CODES))


def i18n_add_common(ap):
    """ajoute -h/--help traduit et --lang à un parseur créé avec add_help=False ; titres des groupes traduits"""
    ap.add_argument("-h", "--help", action="help", help=_tr("py.common.help"))
    ap.add_argument("--lang", default="auto", metavar="CODE", help=i18n_lang_help())
    try:
        ap._positionals.title = _tr("py.common.positionals")
        ap._optionals.title = _tr("py.common.optionals")
    except Exception:
        pass



def lire(chemin):
    with open(chemin, "rb") as f:
        b = f.read(20)
        if len(b) < 20 or b[0:4] != b"glTF":
            raise ValueError("pas un GLB")
        jl = struct.unpack_from("<I", b, 12)[0]
        if b[16:20] != b"JSON":
            raise ValueError("structure GLB inattendue")
        return json.loads(f.read(jl).decode("utf-8"))


def mat_noeud(n):
    if "matrix" in n:
        m = n["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = n.get("translation", [0, 0, 0])
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    s = n.get("scale", [1, 1, 1])
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[0][0] * s[0], r[0][1] * s[1], r[0][2] * s[2], t[0]],
            [r[1][0] * s[0], r[1][1] * s[1], r[1][2] * s[2], t[1]],
            [r[2][0] * s[0], r[2][1] * s[1], r[2][2] * s[2], t[2]],
            [0, 0, 0, 1]]


def produit(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def main():
    ap = argparse.ArgumentParser(description=_tr("py.ouest.desc"), add_help=False)
    ap.add_argument("dossier", help=_tr("py.ouest.dossier_help"))
    ap.add_argument("--nom", required=True, help=_tr("py.ouest.nom_help"))
    i18n_add_common(ap)
    a = ap.parse_args()
    nom = a.nom.lower()
    n = 0
    for chemin in sorted(glob.glob(os.path.join(a.dossier, "T_*.glb"))):
        try:
            g = lire(chemin)
        except (ValueError, OSError, struct.error):
            continue
        nd = g.get("nodes", [])
        pere = {}
        for i, x in enumerate(nd):
            for c in x.get("children", []):
                pere[c] = i
        for i, x in enumerate(nd):
            if x.get("mesh") is None or nom not in (x.get("name") or "").lower():
                continue
            m, j, k = mat_noeud(x), i, 0
            while j in pere and k < 50:
                j = pere[j]
                m = produit(mat_noeud(nd[j]), m)
                k += 1
            px, py, pz = m[0][3], m[1][3], m[2][3]
            print("%s : %s  x %.1f  y %.1f  z %.1f   ->  #pos=%.1f,%.1f,%.1f" % (os.path.basename(chemin), (x.get("name") or "")[:40], px, py, pz, px, py + 2, pz))
            n += 1
            if n >= 6:
                return 0
    if not n:
        print(_tr("py.ouest.none"))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
