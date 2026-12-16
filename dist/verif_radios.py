#!/usr/bin/env python3
"""Controle que le fichier de --radios du serveur de presence contient les flux radio d'un ou plusieurs NOM.zones.json (1.13.51).

Le serveur de presence ne relit le titre d'un flux que si son adresse est dans le fichier donne a --radios (adresse identique, au caractere pres) ;
sinon le journal dit « adresse hors de --radios, pas de titre ». Ce script lit les zones radio, compare avec le fichier et donne les lignes a ajouter.

Usage :
  python verif_radios.py presence_radios.json NOM.zones.json [AUTRE.zones.json ...]          affiche les adresses manquantes (code de sortie 1 s'il en manque)
  python verif_radios.py presence_radios.json NOM.zones.json --ajouter                       les ajoute au fichier (copie .bak de l'ancien ; fichier absent : il est cree)
Un fichier de zones est une liste de zones ou { "zones": [...] } ; une zone radio a la cle "radio" (une adresse, ou une liste d'adresses ou de [nom, adresse, {...}]).
1.13.53 : il liste aussi les adresses du fichier --radios qui ne sont dans aucune des zones donnees ([EN TROP], pour information : elles servent peut-etre a une autre region ; rien n'est retire).
"""
import argparse, json, os, shutil, sys

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.radios.add_help":"adds the missing addresses to the --radios file (.bak copy)","py.radios.added":"[OK] {0} address(es) added to {1}{2}.","py.radios.added_bak":" (old file: {0}.bak)","py.radios.added_new":" (file created)","py.radios.all_ok":"[OK] all streams are in the file.","py.radios.desc":"Checks that the --radios file holds the streams of the radio zones.","py.radios.extra":"[EXTRA] {0} address(es) of {1} are in none of the given zones (remove them if unused; they may serve another region):","py.radios.ignored":"[IGNORED] zone {0} ({1}): the server only accepts http:// and https://: {2}","py.radios.list_expected":"[ERROR] {0}: a JSON list of addresses is expected","py.radios.missing":"[MISSING] {0} address(es) absent from {1}:","py.radios.missing_line":"  zone {0}: {1}","py.radios.radios_help":"JSON file given to --radios of the presence server","py.radios.summary":"{0} stream(s) in {1} zone file(s); {2} address(es) in {3}.","py.radios.to_add":"Lines to add to the list (a comma after each line except the last of the list):","py.radios.unreadable":"[ERROR] {0} unreadable: {1}","py.radios.zones_form":"a list of zones is expected (or { \"zones\": [...] })","py.radios.zones_help":"one or more NAME.zones.json"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.radios.add_help":"ajoute les adresses manquantes au fichier --radios (copie .bak)","py.radios.added":"[OK] {0} adresse(s) ajoutée(s) à {1}{2}.","py.radios.added_bak":" (ancien fichier : {0}.bak)","py.radios.added_new":" (fichier créé)","py.radios.all_ok":"[OK] tous les flux sont dans le fichier.","py.radios.desc":"Vérifie que le fichier --radios contient les flux des zones radio.","py.radios.extra":"[EN TROP] {0} adresse(s) de {1} ne sont dans aucune des zones données (à retirer si plus utilisées ; elles servent peut-être à une autre région) :","py.radios.ignored":"[IGNOREE] zone {0} ({1}) : le serveur n'accepte que http:// et https:// : {2}","py.radios.list_expected":"[ERREUR] {0} : une liste JSON d'adresses est attendue","py.radios.missing":"[MANQUE] {0} adresse(s) absente(s) de {1} :","py.radios.missing_line":"  zone {0} : {1}","py.radios.radios_help":"fichier JSON donné à --radios du serveur de présence","py.radios.summary":"{0} flux dans {1} fichier(s) de zones ; {2} adresse(s) dans {3}.","py.radios.to_add":"Lignes à ajouter dans la liste (virgule après chaque ligne sauf la dernière de la liste) :","py.radios.unreadable":"[ERREUR] {0} illisible : {1}","py.radios.zones_form":"liste de zones attendue (ou { \"zones\": [...] })","py.radios.zones_help":"un ou plusieurs NOM.zones.json"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce"}}''')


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



def lire_json(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def adresses_zone(z):
    """adresses des flux d'une zone radio, dans l'ordre (cle radio ; a defaut streams, ecriture interne de la page)"""
    r = z.get("radio") if z.get("radio") not in (None, False, "") else z.get("streams")
    if r in (None, False, ""):
        return []
    r = r if isinstance(r, list) else [r]
    sortie = []
    for s in r:
        if isinstance(s, list):
            u = s[1] if len(s) > 1 else (s[0] if s else "")
        else:
            u = s
        if isinstance(u, str) and u.strip():
            sortie.append(u.strip())
    return sortie


def flux_des_zones(chemin):
    """[(id de la zone, adresse), ...] ; ValueError si le fichier n'a pas la forme attendue"""
    d = lire_json(chemin)
    if isinstance(d, dict):
        d = d.get("zones")
    if not isinstance(d, list):
        raise ValueError(_tr("py.radios.zones_form"))
    return [(str(z.get("id", "?")), u) for z in d if isinstance(z, dict) for u in adresses_zone(z)]


def liste_en_trop(en_trop, radios):
    """adresses du fichier --radios qu'aucune zone donnee n'utilise (information seulement)"""
    if not en_trop:
        return
    print("\n" + _tr("py.radios.extra", len(en_trop), radios))
    for u in en_trop:
        print("  " + u)


def main(argv=None):
    ap = argparse.ArgumentParser(description=_tr("py.radios.desc"), add_help=False)
    ap.add_argument("radios", help=_tr("py.radios.radios_help"))
    ap.add_argument("zones", nargs="+", help=_tr("py.radios.zones_help"))
    ap.add_argument("--ajouter", action="store_true", help=_tr("py.radios.add_help"))
    i18n_add_common(ap)
    a = ap.parse_args(argv)

    existe = os.path.exists(a.radios)
    try:
        connues = lire_json(a.radios) if existe else []
    except (OSError, ValueError) as e:
        print(_tr("py.radios.unreadable", a.radios, e), file=sys.stderr)
        return 2
    if not isinstance(connues, list):
        print(_tr("py.radios.list_expected", a.radios), file=sys.stderr)
        return 2
    connues = [u.strip() for u in connues if isinstance(u, str)]
    ensemble = set(connues)

    manquantes, vues, mauvaises, total, utilisees = [], set(), [], 0, set()
    for chemin in a.zones:
        try:
            flux = flux_des_zones(chemin)
        except (OSError, ValueError) as e:
            print(_tr("py.radios.unreadable", chemin, e), file=sys.stderr)
            return 2
        for zid, u in flux:
            total += 1
            utilisees.add(u)
            if not u.lower().startswith(("http://", "https://")):
                mauvaises.append((chemin, zid, u))
            elif u not in ensemble and u not in vues:
                vues.add(u)
                manquantes.append((zid, u))

    print(_tr("py.radios.summary", total, len(a.zones), len(ensemble), a.radios))
    for chemin, zid, u in mauvaises:
        print(_tr("py.radios.ignored", zid, chemin, u))
    en_trop = [u for u in dict.fromkeys(connues) if u not in utilisees]
    if not manquantes:
        print(_tr("py.radios.all_ok"))
        liste_en_trop(en_trop, a.radios)
        return 1 if mauvaises else 0
    print(_tr("py.radios.missing", len(manquantes), a.radios))
    for zid, u in manquantes:
        print(_tr("py.radios.missing_line", zid, u))
    print("\n" + _tr("py.radios.to_add"))
    for zid, u in manquantes:
        print("  " + json.dumps(u, ensure_ascii=False) + ",")
    liste_en_trop(en_trop, a.radios)
    if a.ajouter:
        if existe:
            shutil.copyfile(a.radios, a.radios + ".bak")
        with open(a.radios, "w", encoding="utf-8", newline="\n") as f:
            json.dump(connues + [u for _, u in manquantes], f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("\n" + _tr("py.radios.added", len(manquantes), a.radios, _tr("py.radios.added_bak", a.radios) if existe else _tr("py.radios.added_new")))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
