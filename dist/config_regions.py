#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""config_regions.py : regle les principaux drapeaux de NOM.config.json (dont la connexion au serveur de presence) pour une ou plusieurs regions.

Sans argument : fenetre (tkinter). On choisit le dossier des sites (Sites\\Region\\Region.config.json), les regions, puis pour chaque reglage une case
« appliquer » : un reglage non coche n'est pas touche. « Apercu » montre les changements fichier par fichier, « Appliquer » les ecrit (l'ancien fichier
reste en NOM.config.json.bak, seulement si le contenu change). Le reste du fichier (camera, zones, mer, ...) n'est jamais modifie.

En ligne de commande (apercu par defaut, --apply pour ecrire) :
    python config_regions.py DOSSIER_SITES --presence-url wss://serveur --only "^(Green_Valley|Hang_Gliding)" --apply
    python config_regions.py DOSSIER_SITES --no-export --apply            (cache « Exporter » aux visiteurs, createur seul)
Regles : ws:// ou wss:// obligatoire ; 0.0.0.0 devient 127.0.0.1 ; avec une adresse de presence et sans --spectate / --no-spectate, la vue globale
des visiteurs suit l'adresse (comme glb2html --update). Salon : --room NOM, ou --room @nom pour « le nom de la region » (cas de base). Python 3.8 ou plus.
"""
import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.cfgreg.apply_help":"writes the changes (otherwise: preview)","py.cfgreg.desc":"Main settings of NAME.config.json (presence, chat, flight...) for one or more regions.","py.cfgreg.dossier_help":"folder of the sites (Sites\\Region\\Region.config.json) or a .config.json file; absent: window","py.cfgreg.error":"ERROR: {0} ({1})","py.cfgreg.help_off.chat":"turns off the chat between visitors","py.cfgreg.help_off.fly":"turns off flying while walking","py.cfgreg.help_off.noExport":"shows \"Export\" to visitors","py.cfgreg.help_off.noGuide":"lets the AI guide come (default)","py.cfgreg.help_off.noImport":"lets every visitor import GLB files (default)","py.cfgreg.help_off.spectate":"turns off: see walking visitors from the global view","py.cfgreg.help_off.walk":"turns off walk mode","py.cfgreg.help_on.chat":"turns on the chat between visitors","py.cfgreg.help_on.fly":"turns on flying while walking (F key)","py.cfgreg.help_on.noExport":"hides \"Export\" from visitors (the creator keeps it)","py.cfgreg.help_on.noGuide":"the AI guide (Orbia) does not come to the region (noGuide: true)","py.cfgreg.help_on.noImport":"keeps “Import GLB” for the creator (noImport: true)","py.cfgreg.help_on.spectate":"turns on: see walking visitors from the global view","py.cfgreg.help_on.walk":"turns on walk mode","py.cfgreg.lbl.chat":"Chat between visitors","py.cfgreg.lbl.fly":"Flying while walking (F key)","py.cfgreg.lbl.mapUrl":"World map: address of regions.json","py.cfgreg.lbl.noExport":"Hide \"Export\" from visitors (the creator keeps it)","py.cfgreg.lbl.noGuide":"No AI guide (Orbia) in this region","py.cfgreg.lbl.noImport":"Keep “Import GLB” for the creator (otherwise every visitor has it)","py.cfgreg.lbl.presenceUrl":"Presence server (ws:// or wss://, empty = none)","py.cfgreg.lbl.room":"Presence room (@nom = region name)","py.cfgreg.lbl.spectate":"See walking visitors from the global view","py.cfgreg.lbl.walk":"Walk mode","py.cfgreg.no_setting":"no setting requested","py.cfgreg.none_found":"No .config.json found.","py.cfgreg.not_object":"not a JSON object","py.cfgreg.only_help":"regular expression: only the regions whose name matches (case ignored)","py.cfgreg.removed":"(removed)","py.cfgreg.room_help":"room; @nom = region name","py.cfgreg.skip":"[skipped] {0}: unreadable ({1})","py.cfgreg.to_change":"[to change] {0}","py.cfgreg.total_done":"{0} file(s) changed out of {1}.","py.cfgreg.total_preview":"{0} file(s) to change out of {1} (preview: add --apply to write).","py.cfgreg.unchanged":"[unchanged] {0}","py.cfgreg.url_fixed":"0.0.0.0 replaced by 127.0.0.1","py.cfgreg.url_scheme":"the address must start with ws:// or wss://","py.cfgreg.warning":"warning: {0}","py.cfgreg.win.all":"Select all","py.cfgreg.win.apply":"Apply","py.cfgreg.win.apply_cb":"apply","py.cfgreg.win.browse":"Browse...","py.cfgreg.win.confirm":"Write the changes to {0} file(s)?\n(the old file stays as .bak)","py.cfgreg.win.confirm_t":"Apply","py.cfgreg.win.enabled":"enabled","py.cfgreg.win.folder":"Sites folder:","py.cfgreg.win.folder_title":"Sites folder","py.cfgreg.win.found":"{0} region(s) found.","py.cfgreg.win.from_file":"Take from a config.json...","py.cfgreg.win.hint":"Tick \"apply\" for each setting to write; the rest is left untouched.","py.cfgreg.win.no_region":"Pick at least one region.","py.cfgreg.win.no_region_t":"No region","py.cfgreg.win.no_setting":"Tick \"apply\" for at least one setting.","py.cfgreg.win.no_setting_t":"No setting","py.cfgreg.win.none":"None","py.cfgreg.win.preview":"Preview","py.cfgreg.win.ref_title":"Take the settings of a reference config.json","py.cfgreg.win.refresh":"Refresh","py.cfgreg.win.regions":"Regions (Ctrl/Shift to pick several)","py.cfgreg.win.taken":"Settings taken from {0}: check the \"apply\" boxes, then preview.","py.cfgreg.win.title":"Region settings (config.json)","py.cfgreg.win.total_done":"{0} file(s) changed out of {1}.","py.cfgreg.win.total_prev":"{0} file(s) to change out of {1}.","py.cfgreg.win.unreadable_title":"Unreadable file","py.cfgreg.written":"[written] {0}"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.cfgreg.apply_help":"écrit les changements (sinon : aperçu)","py.cfgreg.desc":"Réglages principaux de NOM.config.json (présence, chat, vol...) pour une ou plusieurs régions.","py.cfgreg.dossier_help":"dossier des sites (Sites\\Région\\Région.config.json) ou un fichier .config.json ; absent : fenêtre","py.cfgreg.error":"ERREUR : {0} ({1})","py.cfgreg.help_off.chat":"désactive le chat entre visiteurs","py.cfgreg.help_off.fly":"désactive le vol en promenade","py.cfgreg.help_off.noExport":"montre « Exporter » aux visiteurs","py.cfgreg.help_off.noGuide":"laisse venir le guide IA (défaut)","py.cfgreg.help_off.noImport":"laisse tous les visiteurs importer des GLB (défaut)","py.cfgreg.help_off.spectate":"désactive : voir les visiteurs en promenade depuis la vue globale","py.cfgreg.help_off.walk":"désactive le mode promenade","py.cfgreg.help_on.chat":"active le chat entre visiteurs","py.cfgreg.help_on.fly":"active le vol en promenade (touche F)","py.cfgreg.help_on.noExport":"cache « Exporter » aux visiteurs (le créateur le garde)","py.cfgreg.help_on.noGuide":"le guide IA (Orbia) ne vient pas dans la région (noGuide: true)","py.cfgreg.help_on.noImport":"réserve « Importer GLB » au créateur (noImport: true)","py.cfgreg.help_on.spectate":"active : voir les visiteurs en promenade depuis la vue globale","py.cfgreg.help_on.walk":"active le mode promenade","py.cfgreg.lbl.chat":"Chat entre visiteurs","py.cfgreg.lbl.fly":"Vol en promenade (touche F)","py.cfgreg.lbl.mapUrl":"Carte des mondes : adresse de regions.json","py.cfgreg.lbl.noExport":"Cacher « Exporter » aux visiteurs (le créateur le garde)","py.cfgreg.lbl.noGuide":"Pas de guide IA (Orbia) dans cette région","py.cfgreg.lbl.noImport":"Réserver « Importer GLB » au créateur (sinon, tous les visiteurs l'ont)","py.cfgreg.lbl.presenceUrl":"Serveur de présence (ws:// ou wss://, vide = aucun)","py.cfgreg.lbl.room":"Salon de présence (@nom = nom de la région)","py.cfgreg.lbl.spectate":"Voir les visiteurs en promenade depuis la vue globale","py.cfgreg.lbl.walk":"Mode promenade","py.cfgreg.no_setting":"aucun réglage demandé","py.cfgreg.none_found":"Aucun .config.json trouvé.","py.cfgreg.not_object":"pas un objet JSON","py.cfgreg.only_help":"expression régulière : seulement les régions dont le nom correspond (casse ignorée)","py.cfgreg.removed":"(retiré)","py.cfgreg.room_help":"salon ; @nom = nom de la région","py.cfgreg.skip":"[saut] {0} : illisible ({1})","py.cfgreg.to_change":"[à changer] {0}","py.cfgreg.total_done":"{0} fichier(s) modifié(s) sur {1}.","py.cfgreg.total_preview":"{0} fichier(s) à modifier sur {1} (aperçu : ajouter --apply pour écrire).","py.cfgreg.unchanged":"[inchangé] {0}","py.cfgreg.url_fixed":"0.0.0.0 remplacé par 127.0.0.1","py.cfgreg.url_scheme":"l'adresse doit commencer par ws:// ou wss://","py.cfgreg.warning":"avertissement : {0}","py.cfgreg.win.all":"Tout sélectionner","py.cfgreg.win.apply":"Appliquer","py.cfgreg.win.apply_cb":"appliquer","py.cfgreg.win.browse":"Parcourir…","py.cfgreg.win.confirm":"Écrire les changements dans {0} fichier(s) ?\n(l'ancien fichier reste en .bak)","py.cfgreg.win.confirm_t":"Appliquer","py.cfgreg.win.enabled":"activé","py.cfgreg.win.folder":"Dossier des sites :","py.cfgreg.win.folder_title":"Dossier des sites","py.cfgreg.win.found":"{0} région(s) trouvée(s).","py.cfgreg.win.from_file":"Reprendre d'un config.json…","py.cfgreg.win.hint":"Coche « appliquer » pour chaque réglage à écrire ; le reste n'est pas touché.","py.cfgreg.win.no_region":"Choisis au moins une région.","py.cfgreg.win.no_region_t":"Aucune région","py.cfgreg.win.no_setting":"Coche « appliquer » pour au moins un réglage.","py.cfgreg.win.no_setting_t":"Aucun réglage","py.cfgreg.win.none":"Aucune","py.cfgreg.win.preview":"Aperçu","py.cfgreg.win.ref_title":"Reprendre les réglages d'un config.json de référence","py.cfgreg.win.refresh":"Actualiser","py.cfgreg.win.regions":"Régions (Ctrl/Maj pour en choisir plusieurs)","py.cfgreg.win.taken":"Réglages repris de {0} : vérifie les cases « appliquer » puis fais un aperçu.","py.cfgreg.win.title":"Réglages des régions (config.json)","py.cfgreg.win.total_done":"{0} fichier(s) modifié(s) sur {1}.","py.cfgreg.win.total_prev":"{0} fichier(s) à modifier sur {1}.","py.cfgreg.win.unreadable_title":"Fichier illisible","py.cfgreg.written":"[écrit] {0}"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce"}}''')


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


ABSENT = "<absent>"
# (cle du config.json, cle du libelle (src/i18n), genre)
REGLAGES = [
    ("presenceUrl", "py.cfgreg.lbl.presenceUrl", "url"),
    ("room", "py.cfgreg.lbl.room", "texte"),
    ("spectate", "py.cfgreg.lbl.spectate", "bool"),
    ("chat", "py.cfgreg.lbl.chat", "bool"),
    ("fly", "py.cfgreg.lbl.fly", "bool"),
    ("walk", "py.cfgreg.lbl.walk", "bool"),
    ("mapUrl", "py.cfgreg.lbl.mapUrl", "texte"),
    ("noExport", "py.cfgreg.lbl.noExport", "bool"),
    ("noImport", "py.cfgreg.lbl.noImport", "bool"),
    ("noGuide", "py.cfgreg.lbl.noGuide", "bool"),
]


def trouver_configs(base):
    base = Path(base)
    if base.is_file():
        return [base]
    return sorted(set(base.glob("*.config.json")) | set(base.glob("*/*.config.json")), key=lambda p: str(p).lower())


def nom_region(p):
    return p.name[: -len(".config.json")]


def lire_cfg(p):
    with open(str(p), encoding="utf-8-sig") as f:
        return json.load(f)


def corriger_presence(u):
    """(url, message d'erreur ou None, avertissement ou None)"""
    u = (u or "").strip()
    if not u:
        return u, None, None
    if not re.match(r"^wss?://", u, re.I):
        return u, _tr("py.cfgreg.url_scheme"), None
    v = re.sub(r"^(wss?://)(0\.0\.0\.0)(?=[:/]|$)", r"\g<1>127.0.0.1", u, flags=re.I)
    return v, None, (_tr("py.cfgreg.url_fixed") if v != u else None)


def calculer(cfg, nom, choix):
    """Nouveau dictionnaire (ordre des cles conserve) et liste des changements (cle, ancien, nouveau). choix : cle -> valeur, seulement les reglages appliques."""
    new = dict(cfg)
    for cle, val in choix.items():
        if cle in ("noExport", "noImport", "noGuide"):
            if val:
                new[cle] = True
            else:
                new.pop(cle, None)
        elif cle == "room":
            val = (val or "").strip()
            new["room"] = nom if (not val or val == "@nom") else val
        else:
            new[cle] = val
    if "presenceUrl" in choix and "spectate" not in choix:
        new["spectate"] = bool(new.get("presenceUrl"))
    chg = []
    for k in list(cfg) + [k for k in new if k not in cfg]:
        a, b = cfg.get(k, ABSENT), new.get(k, ABSENT)
        if a != b or type(a) is not type(b):
            chg.append((k, a, b))
    return new, chg


def ecrire(p, new, ancien_octets):
    data = json.dumps(new, ensure_ascii=False, indent=1).encode("utf-8")   # meme format que glb2html : indentation 1, UTF-8 sans BOM
    bak = p.with_name(p.name + ".bak")
    for cible, contenu in ((bak, ancien_octets), (p, data)):
        fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=".cfg_", suffix=".tmp")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(contenu)
            os.replace(tmp, str(cible))
        except Exception:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise


def traiter(configs, choix, appliquer):
    """Rend la liste de lignes de rapport ; ecrit si appliquer. Un fichier illisible est signale et saute."""
    out, nb = [], 0
    fix = dict(choix)
    if "presenceUrl" in fix:
        u, err, avert = corriger_presence(fix["presenceUrl"])
        if err:
            return [_tr("py.cfgreg.error", err, fix["presenceUrl"])], -1
        fix["presenceUrl"] = u
        if avert:
            out.append(_tr("py.cfgreg.warning", avert))
    for p in configs:
        nom = nom_region(p)
        try:
            ancien = p.read_bytes()
            cfg = json.loads(ancien.decode("utf-8-sig"))
            if not isinstance(cfg, dict):
                raise ValueError(_tr("py.cfgreg.not_object"))
        except (OSError, ValueError) as e:
            out.append(_tr("py.cfgreg.skip", nom, e))
            continue
        new, chg = calculer(cfg, nom, fix)
        if not chg:
            out.append(_tr("py.cfgreg.unchanged", nom))
            continue
        nb += 1
        out.append(_tr("py.cfgreg.written" if appliquer else "py.cfgreg.to_change", nom))
        for k, a, b in chg:
            out.append("    %s : %s -> %s" % (k, json.dumps(a, ensure_ascii=False) if a != ABSENT else ABSENT, json.dumps(b, ensure_ascii=False) if b != ABSENT else _tr("py.cfgreg.removed")))
        if appliquer:
            ecrire(p, new, ancien)
    return out, nb


# ---------------------------------------------------------------- ligne de commande

def cli(argv):
    ap = argparse.ArgumentParser(description=_tr("py.cfgreg.desc"), add_help=False)
    ap.add_argument("dossier", nargs="?", help=_tr("py.cfgreg.dossier_help"))
    ap.add_argument("--only", help=_tr("py.cfgreg.only_help"))
    ap.add_argument("--apply", action="store_true", help=_tr("py.cfgreg.apply_help"))
    ap.add_argument("--presence-url", dest="presenceUrl", help=_tr("py.cfgreg.lbl.presenceUrl"))
    ap.add_argument("--room", dest="room", help=_tr("py.cfgreg.room_help"))
    for cle, a, b in (("spectate", "--spectate", "--no-spectate"), ("chat", "--chat", "--no-chat"), ("fly", "--fly", "--no-fly"), ("walk", "--walk", "--no-walk"), ("noExport", "--no-export", "--allow-export"), ("noImport", "--no-import", "--allow-import"), ("noGuide", "--no-guide", "--allow-guide")):
        ap.add_argument(a, dest=cle, action="store_const", const=True, help=_tr("py.cfgreg.help_on." + cle))
        ap.add_argument(b, dest=cle, action="store_const", const=False, help=_tr("py.cfgreg.help_off." + cle))
    ap.add_argument("--map-url", dest="mapUrl", help=_tr("py.cfgreg.lbl.mapUrl"))
    i18n_add_common(ap)
    a = ap.parse_args(argv)
    if not a.dossier:
        return gui()
    choix = {k: getattr(a, k) for k, _, _ in REGLAGES if getattr(a, k) is not None}
    if not choix:
        ap.error(_tr("py.cfgreg.no_setting"))
    cfgs = trouver_configs(a.dossier)
    if a.only:
        rx = re.compile(a.only, re.I)
        cfgs = [p for p in cfgs if rx.search(nom_region(p))]
    if not cfgs:
        print(_tr("py.cfgreg.none_found"))
        return 1
    out, nb = traiter(cfgs, choix, a.apply)
    print("\n".join(out))
    if nb < 0:
        return 1
    print("\n" + _tr("py.cfgreg.total_done" if a.apply else "py.cfgreg.total_preview", nb, len(cfgs)))
    return 0


# ---------------------------------------------------------------- fenetre

def gui(dossier=""):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    fen = tk.Tk()
    fen.title(_tr("py.cfgreg.win.title"))
    fen.geometry("980x700")
    var_dossier = tk.StringVar(value=dossier)
    configs = []
    lig = ttk.Frame(fen, padding=6)
    lig.pack(fill="x")
    ttk.Label(lig, text=_tr("py.cfgreg.win.folder")).pack(side="left")
    ttk.Entry(lig, textvariable=var_dossier).pack(side="left", fill="x", expand=True, padx=6)
    corps = ttk.Frame(fen, padding=6)
    corps.pack(fill="both", expand=True)
    gauche = ttk.Frame(corps)
    gauche.pack(side="left", fill="y")
    ttk.Label(gauche, text=_tr("py.cfgreg.win.regions")).pack(anchor="w")
    liste = tk.Listbox(gauche, selectmode="extended", width=34, exportselection=False)
    ascen = ttk.Scrollbar(gauche, command=liste.yview)
    liste.configure(yscrollcommand=ascen.set)
    liste.pack(side="left", fill="y", expand=True)
    ascen.pack(side="left", fill="y")
    droite = ttk.Frame(corps)
    droite.pack(side="left", fill="both", expand=True, padx=(10, 0))
    ttk.Label(droite, text=_tr("py.cfgreg.win.hint")).pack(anchor="w")
    grille = ttk.Frame(droite)
    grille.pack(fill="x", pady=4)
    app, val = {}, {}
    for i, (cle, lib, genre) in enumerate(REGLAGES):
        app[cle] = tk.BooleanVar(value=False)
        ttk.Checkbutton(grille, text=_tr("py.cfgreg.win.apply_cb"), variable=app[cle]).grid(row=i, column=0, sticky="w", pady=2)
        ttk.Label(grille, text=_tr(lib)).grid(row=i, column=1, sticky="w", padx=8)
        if genre == "bool":
            val[cle] = tk.BooleanVar(value=(cle in ("spectate", "chat", "fly", "walk")))
            ttk.Checkbutton(grille, text=_tr("py.cfgreg.win.enabled"), variable=val[cle]).grid(row=i, column=2, sticky="w")
        else:
            val[cle] = tk.StringVar(value="@nom" if cle == "room" else ("regions.json" if cle == "mapUrl" else ""))
            ttk.Entry(grille, textvariable=val[cle], width=46).grid(row=i, column=2, sticky="we")
    sortie = tk.Text(droite, height=18, wrap="none")
    sortie.pack(fill="both", expand=True, pady=(6, 0))

    def ecrire_sortie(lignes):
        sortie.configure(state="normal")
        sortie.delete("1.0", "end")
        sortie.insert("end", "\n".join(lignes))
        sortie.configure(state="disabled")

    def charger():
        configs[:] = trouver_configs(var_dossier.get()) if var_dossier.get().strip() else []
        liste.delete(0, "end")
        for p in configs:
            liste.insert("end", nom_region(p))
        liste.select_set(0, "end")
        ecrire_sortie([_tr("py.cfgreg.win.found", len(configs))])

    def parcourir():
        d = filedialog.askdirectory(title=_tr("py.cfgreg.win.folder_title"))
        if d:
            var_dossier.set(d)
            charger()

    def d_apres_fichier():
        f = filedialog.askopenfilename(title=_tr("py.cfgreg.win.ref_title"), filetypes=[("config.json", "*.json")])
        if not f:
            return
        try:
            ref = lire_cfg(f)
        except (OSError, ValueError) as e:
            messagebox.showerror(_tr("py.cfgreg.win.unreadable_title"), str(e))
            return
        for cle, _, genre in REGLAGES:
            if cle == "room":
                continue
            if cle in ref:
                val[cle].set(bool(ref[cle]) if genre == "bool" else str(ref[cle]))
        for cle in ("presenceUrl", "mapUrl", "spectate"):
            app[cle].set(bool(ref.get(cle)))
        ecrire_sortie([_tr("py.cfgreg.win.taken", f)])

    def choix():
        c = {}
        for cle, _, genre in REGLAGES:
            if app[cle].get():
                c[cle] = bool(val[cle].get()) if genre == "bool" else val[cle].get().strip()
        return c

    def lancer(appliquer):
        sel = [configs[i] for i in liste.curselection()]
        c = choix()
        if not sel:
            messagebox.showwarning(_tr("py.cfgreg.win.no_region_t"), _tr("py.cfgreg.win.no_region"))
            return
        if not c:
            messagebox.showwarning(_tr("py.cfgreg.win.no_setting_t"), _tr("py.cfgreg.win.no_setting"))
            return
        if appliquer and not messagebox.askyesno(_tr("py.cfgreg.win.confirm_t"), _tr("py.cfgreg.win.confirm", len(sel))):
            return
        out, nb = traiter(sel, c, appliquer)
        if nb >= 0:
            out.append("")
            out.append(_tr("py.cfgreg.win.total_done" if appliquer else "py.cfgreg.win.total_prev", nb, len(sel)))
        ecrire_sortie(out)

    barre = ttk.Frame(lig)
    barre.pack(side="left")
    ttk.Button(lig, text=_tr("py.cfgreg.win.browse"), command=parcourir).pack(side="left")
    ttk.Button(lig, text=_tr("py.cfgreg.win.refresh"), command=charger).pack(side="left", padx=4)
    bas = ttk.Frame(fen, padding=6)
    bas.pack(fill="x")
    ttk.Button(bas, text=_tr("py.cfgreg.win.all"), command=lambda: liste.select_set(0, "end")).pack(side="left")
    ttk.Button(bas, text=_tr("py.cfgreg.win.none"), command=lambda: liste.select_clear(0, "end")).pack(side="left", padx=4)
    ttk.Button(bas, text=_tr("py.cfgreg.win.from_file"), command=d_apres_fichier).pack(side="left", padx=12)
    ttk.Button(bas, text=_tr("py.cfgreg.win.apply"), command=lambda: lancer(True)).pack(side="right")
    ttk.Button(bas, text=_tr("py.cfgreg.win.preview"), command=lambda: lancer(False)).pack(side="right", padx=6)
    if dossier:
        charger()
    fen.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
