#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""orbia.py : Orbia, le guide IA dans les regions (1.16.98). Elle vient quand quelqu'un se promene dans une region, se presente en une phrase, puis ne parle que si on l'appelle par son nom ou en message prive.

Elle n'a ni IA, ni cle d'IA, ni directives : ses questions vont a assistant_server.py, deja lance, qui a la documentation, la carte, les limites et le journal.
A mettre a cote de assistant_server.py et de assistant.json, dont elle lit « guide » : {"key": "...", "regions": ["Nom de la region"]}. La cle est celle de presence_server.py --guide-key.

Usage : python3 orbia.py --check      (verifie la cle, les regions, le serveur de presence et l'assistant, puis s'arrete)
        python3 orbia.py              (Ctrl + C pour l'arreter)
Elle se relance seule, dans la meme fenetre, quand orbia.py ou assistant_server.py change (1.16.101) ; assistant.json est relu sans relance.
Python 3.8 ou plus, rien d'autre a installer.
"""
import argparse
import http.client
import importlib
import json
import math
import os
import re
import secrets
import sys
import threading
import time
import urllib.parse
import urllib.request

# ---- langue des messages (v36) : textes intégrés par build.py (src/i18n/*.json, clés py.*) ; --lang fr|en|auto ou WEB3D_LANG ----
import json as _json, locale as _locale, os as _os, pathlib as _pl, sys as _sys

# fabrication (build.py) : la ligne suivante devient I18N_DATA = { "fr": {...}, "en": {...} }
I18N_DATA = _json.loads(r'''{"de":{"_name":"Deutsch","py.common.help":"diese Hilfe anzeigen und beenden","py.common.lang_help":"Sprache der Meldungen und der Hilfe: fr, en oder auto (Standard: Systemsprache; gleichwertig mit der Umgebungsvariable WEB3D_LANG). Verfügbar: {0}","py.common.optionals":"Optionen","py.common.positionals":"Argumente","py.common.version_mark":"{0}, Fingerabdruck {1}","py.common.version":"Version anzeigen und beenden"},"en":{"_name":"English","py.common.help":"show this help message and exit","py.common.lang_help":"language of the messages and of this help: fr, en or auto (default: the system's language; environment variable WEB3D_LANG is equivalent). Available: {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, fingerprint {1}","py.common.version":"show the version and exit","py.orbia.refus.key":"{0}: key refused; guide.key and --guide-key must be the same","py.orbia.refus.off":"{0}: the presence server runs without --guide-key","py.orbia.assistant_absent":"assistant_server.py does not answer on {0}: it waits","py.orbia.assistant_muet":"the assistant does not answer: {0}","py.orbia.assistant_refus":"the assistant refuses the question: {0} {1}","py.orbia.aucune":"[ERROR] none of the regions of guide.regions is on the map.","py.orbia.change":"file changed: checking that the copy is finished","py.orbia.config_illisible":"it does not go there, config.json cannot be read: {0} ({1})","py.orbia.coupee":"{0}: connection lost ({1})","py.orbia.desc":"Orbia, the AI guide in the regions: comes when somebody is walking, and answers in the chat or in private with the help of assistant_server.py.","py.orbia.fichiers":"program: {0}; with {1}, version {2}","py.orbia.h_assistant":"address of assistant_server.py (default: http://127.0.0.1:8766)","py.orbia.h_check":"checks the assistant, the key, the regions and the presence server, then exits","py.orbia.h_config":"settings file of the assistant, whose guide key is read (default: assistant.json next to the tool)","py.orbia.h_version":"prints the version and exits","py.orbia.inconnue":"[WARNING] region missing from the map, or without a presence room: {0}","py.orbia.noguide":"it does not go there (noGuide, or chat off, in config.json)","py.orbia.part":"{0}: it leaves","py.orbia.pret":"Orbia {0} watches: {1}","py.orbia.quel_serveur":"[ERROR] the map shows several presence servers: write yours in guide.presence, the key will go to it only. Found: {0}","py.orbia.relance":"Orbia restarts: its program has changed, or it was asked to","py.orbia.relance_non":"new program refused, the old one goes on: {0}","py.orbia.refus":"{0}: the presence server refuses ({1})","py.orbia.remplacee":"{0}: another orbia.py has taken its place; new try in ten minutes","py.orbia.sans_assistant":"[ERROR] assistant_server.py, 1.16.98 or newer, must be in the same folder as orbia.py.","py.orbia.sans_carte":"[ERROR] the map of the site cannot be read (regions.json): see map and origins in assistant.json.","py.orbia.sans_cle":"[ERROR] in assistant.json, write \"guide\": {\"key\": \"...\", \"regions\": [\"...\"]}; the key, at least 8 characters, is the one of presence_server.py --guide-key.","py.orbia.sans_region":"[ERROR] guide.regions is empty in assistant.json: write the names of the regions where it goes, or \"*\" for all.","py.orbia.touche":"It restarts by itself when its program changes. To restart it: r then Enter.","py.orbia.v_assistant":"assistant on {0}","py.orbia.v_cle_assistant":"the assistant knows the key","py.orbia.v_cle_refusee":"the assistant refuses the key, or it is older than 1.16.98","py.orbia.v_muet":"presence server silent: {0}","py.orbia.v_present":"presence server reached, {0} walking","py.orbia.vient":"{0}: it enters ({1} walking)"},"es":{"_name":"Español","py.common.help":"muestra este mensaje de ayuda y sale","py.common.lang_help":"idioma de los mensajes y de la ayuda: fr, en o auto (por defecto: idioma del sistema; equivale a la variable de entorno WEB3D_LANG). Disponibles: {0}","py.common.optionals":"opciones","py.common.positionals":"argumentos","py.common.version_mark":"{0}, huella {1}","py.common.version":"muestra la versión y sale"},"fr":{"_name":"Français","py.common.help":"afficher ce message d'aide et quitter","py.common.lang_help":"langue des messages et de l'aide : fr, en ou auto (défaut : langue du système ; variable d'environnement WEB3D_LANG équivalente). Disponibles : {0}","py.common.optionals":"options","py.common.positionals":"arguments","py.common.version_mark":"{0}, empreinte {1}","py.common.version":"afficher la version et quitter","py.orbia.refus.key":"{0} : clé refusée ; guide.key et --guide-key doivent être les mêmes","py.orbia.refus.off":"{0} : le serveur de présence tourne sans --guide-key","py.orbia.assistant_absent":"assistant_server.py ne répond pas sur {0} : elle attend","py.orbia.assistant_muet":"l'assistant ne répond pas : {0}","py.orbia.assistant_refus":"l'assistant refuse la question : {0} {1}","py.orbia.aucune":"[ERREUR] aucune des régions de guide.regions n'est sur la carte.","py.orbia.change":"fichier changé : je vérifie que la copie est finie","py.orbia.config_illisible":"elle n'y va pas, config.json illisible : {0} ({1})","py.orbia.coupee":"{0} : connexion coupée ({1})","py.orbia.desc":"Orbia, le guide IA dans les régions : vient quand quelqu'un se promène, et répond dans le chat ou en privé avec l'aide de assistant_server.py.","py.orbia.fichiers":"programme : {0} ; avec {1}, version {2}","py.orbia.h_assistant":"adresse de assistant_server.py (défaut : http://127.0.0.1:8766)","py.orbia.h_check":"vérifie l'assistant, la clé, les régions et le serveur de présence, puis s'arrête","py.orbia.h_config":"fichier de réglage de l'assistant, dont la clé guide est lue (défaut : assistant.json à côté de l'outil)","py.orbia.h_version":"affiche la version et s'arrête","py.orbia.inconnue":"[ATTENTION] région absente de la carte, ou sans salon de présence : {0}","py.orbia.noguide":"elle n'y va pas (noGuide, ou chat coupé, dans config.json)","py.orbia.part":"{0} : elle sort","py.orbia.pret":"Orbia {0} surveille : {1}","py.orbia.quel_serveur":"[ERREUR] la carte montre plusieurs serveurs de présence : écrire le tien dans guide.presence, la clé n'ira qu'à lui. Trouvés : {0}","py.orbia.relance":"Orbia se relance : son programme a changé, ou on le lui a demandé","py.orbia.relance_non":"nouveau programme refusé, l'ancien continue : {0}","py.orbia.refus":"{0} : le serveur de présence refuse ({1})","py.orbia.remplacee":"{0} : une autre orbia.py a pris la place ; nouvel essai dans dix minutes","py.orbia.sans_assistant":"[ERREUR] il faut assistant_server.py, 1.16.98 ou plus récent, dans le même dossier que orbia.py.","py.orbia.sans_carte":"[ERREUR] carte du site illisible (regions.json) : voir map et origins dans assistant.json.","py.orbia.sans_cle":"[ERREUR] dans assistant.json, écrire \"guide\": {\"key\": \"...\", \"regions\": [\"...\"]} ; la clé, 8 caractères au moins, est celle de presence_server.py --guide-key.","py.orbia.sans_region":"[ERREUR] guide.regions est vide dans assistant.json : écrire le nom des régions où elle va, ou \"*\" pour toutes.","py.orbia.touche":"Elle se relance seule quand son programme change. Pour la relancer : r puis Entrée.","py.orbia.v_assistant":"assistant sur {0}","py.orbia.v_cle_assistant":"l'assistant connaît la clé","py.orbia.v_cle_refusee":"l'assistant refuse la clé, ou il est plus ancien que la 1.16.98","py.orbia.v_muet":"serveur de présence muet : {0}","py.orbia.v_present":"serveur de présence joint, {0} en promenade","py.orbia.vient":"{0} : elle entre ({1} en promenade)"},"it":{"_name":"Italiano","py.common.help":"mostra questo messaggio di aiuto ed esce","py.common.lang_help":"lingua dei messaggi e dell'aiuto: fr, en o auto (predefinito: lingua del sistema; equivale alla variabile d'ambiente WEB3D_LANG). Disponibili: {0}","py.common.optionals":"opzioni","py.common.positionals":"argomenti","py.common.version_mark":"{0}, impronta {1}","py.common.version":"mostra la versione ed esce"}}''')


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


VERSION = "1.17.24 (01/01/2027)"
MARK = "ce861b4c"      # empreinte du fichier fabrique, inscrite par build.py ; reste telle quelle depuis tools/
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
try:
    import assistant_server as A      # le fichier d'a cote : carte des mondes, client WebSocket, mots
    A.LienWs, A.CONSIGNE_CHAT
except (ImportError, AttributeError):
    sys.exit(_tr("py.orbia.sans_assistant"))

RELEVE = 10.0           # secondes entre deux regards sur les regions
ARRIVEE = 15.0          # quelqu'un est la depuis ce temps : elle vient (avec le releve : 15 a 25 s)
PRESENTE = 4.0          # secondes entre son arrivee et sa phrase
ENTRE_SALUTS = 180.0    # au plus une phrase d'accueil par region dans ce temps
PAUSE, PAUSE_REFUS, RELIT = 30.0, 600.0, 600.0      # apres une coupure ; apres un refus (cle, noGuide) ; carte et config.json relus
ECART = 2.1             # secondes entre deux de ses messages : le serveur en accepte 5 par 10 s
LONG, TOTAL = 500, 600      # caracteres d'un message (1.16.100 : 500, au lieu de 200) et d'une reponse ; un serveur regle plus court : elle s'y plie
EN_ATTENTE = 3          # questions a la fois, par region
VITESSE, PAS = 4.0, 0.2
APPEL = r"[\s,;:!?.@]*\b(?:orbia?|орб(?:и(?:а|я|ја)|ія)|%s)\b(?:\s*\((?:ia|ai|ki)\))?[\s,;:!?.]*"      # son nom dans une phrase ; 1.17.14 : en cyrillique aussi (serbe, russe, ukrainien)
# 1.16.101 : ce qui passe d'une version du programme a la suivante : qui a ete salue aujourd'hui, et ou on l'a renvoyee
PARTAGE = globals().get("PARTAGE") or {"salues": {}, "etats": {}}
PARTAGE.setdefault("demande", threading.Event())      # 1.17.8 : « r » puis Entree dans sa fenetre
PARTAGE.setdefault("clavier", False)

SALUT = "Bonjour, je suis {0}, une IA. Dites mon nom, puis votre question. / Hello, I am {0}, an AI. Say my name, then your question."
DITS = {      # ce qu'elle dit sans l'aide de l'assistant ; dans la page, pas dans la console : pas de _tr
    "fr": {"oui": "Je suis là. Que voulez-vous savoir ?", "viens": "J'arrive.", "merci": "Avec plaisir.", "laisse": "Entendu, je ne vous dérange plus.", "pars": "Entendu, je m'en vais.", "attends": "Je cherche déjà une réponse, un instant.",
           "oublie": "Entendu, je ne viendrai plus vers vous et je ne me servirai plus de nos échanges. L'hôte en garde la trace dans son journal. Appelez-moi si besoin.",
           "oublie_non": "Entendu, je ne viendrai plus vers vous. Mais je n'arrive pas à mettre nos échanges de côté pour le moment : redemandez-moi dans un instant.",
           "busy": "Trop de questions en même temps : redemandez dans une minute.", "quota": "J'ai répondu à toutes les questions que je peux prendre aujourd'hui. À demain !", "down": "Je n'arrive pas à répondre pour le moment.", "long": "Votre question est trop longue.",
           "suite": " (La suite est dans la documentation.)"},
    "en": {"oui": "I am here. What would you like to know?", "viens": "On my way.", "merci": "You are welcome.", "laisse": "All right, I will leave you alone.", "pars": "All right, I am leaving.", "attends": "I am already looking for an answer, one moment.",
           "oublie": "All right, I will not come to you any more, nor use our exchanges. The host keeps a record of them in his log. Call me if you need me.",
           "oublie_non": "All right, I will not come to you any more. But I cannot set our exchanges aside right now: ask me again in a moment.",
           "busy": "Too many questions at the same time: ask again in a minute.", "quota": "I have answered all the questions I can take today. See you tomorrow!", "down": "I cannot answer right now.", "long": "Your question is too long.",
           "suite": " (The rest is in the documentation.)"}}
ORDRES = {      # phrase entiere, sans son nom, sans accent ni ponctuation
    "fr": {"laisse": r"(?:s il te plait )?(?:laisse(?:z)?(?: moi| nous)(?: tranquille)?|tais toi|taisez vous|va t en|allez vous en|pars|partez|chut|silence|(?:tu peux|vous pouvez) (?:t en aller|vous en aller|partir|disposer|me laisser|nous laisser))",
           "viens": r"(?:viens|venez|approche|approchez)(?: ici| la| me voir| vers moi| pres de moi)?",
           "oublie": r"oublie(?:z)?(?: moi| tout| nos (?:echanges|conversations|discussions)| ce que je t ai dit| tout ce que je t ai dit)",
           "merci": r"merci(?: beaucoup| bien)?", "oui": r"(?:bonjour|salut|bonsoir|coucou|ou es tu|t es la|tu es la|es tu la|vous etes la|etes vous la|tu es ou|t es ou|y a quelqu un)"},
    "en": {"laisse": r"(?:please )?(?:leave (?:me|us)(?: alone)?|go away|be quiet|shut up|leave|you (?:can|may) (?:go|leave)(?: now)?)", "viens": r"come(?: here| over| to me| closer)?",
           "oublie": r"forget (?:me|everything|our (?:conversations?|exchanges)|what i (?:said|told you))",
           "merci": r"(?:thanks|thank you)(?: a lot| very much)?", "oui": r"(?:hello|hi|hey|good morning|good evening|are you there|are you here|you there|where are you)"}}


def dire(texte):
    print("%s  %s" % (time.strftime("%d/%m/%Y %H:%M:%S"), texte), flush=True)


def simple(s):
    return " ".join(re.findall(r"[a-z0-9]+", A.plat(s)))


def ordre(texte):
    """(ordre, langue) : « laisse », « viens », « oublie », « merci », « oui », ou ("", "") : une question pour l'assistant"""
    t = re.sub(r"^(?:bonjour|salut|bonsoir|hello|hi|hey) (?=.)", "", simple(texte))
    if any(c.isalpha() and ord(c) > 0x24F for c in A.plat(texte)):      # 1.17.14 : cyrillique, grec, arabe, japonais... : une question ; ses lettres ne passent pas dans simple(), elle repondait « Je suis la »
        return "", ""
    if not t:
        return "oui", ""
    for langue, o in ORDRES.items():
        for nom, motif in o.items():
            if re.fullmatch(motif + "(?: s il te plait| stp| please)?", t):
                return nom, langue
    return "", ""


def decouper(texte, prefixe="", suite="", long=LONG):
    """une reponse de 600 caracteres environ, en messages de « long » caracteres au plus, coupes entre deux phrases, sinon entre deux mots"""
    t, out = prefixe + " ".join(texte.split()), []
    while t and len(out) < -(-TOTAL // long):
        dernier = len(out) == -(-TOTAL // long) - 1
        if len(t) <= long:
            out.append(t)
            break
        n = long - (len(suite) + 1 if dernier else 0)
        b = t[:n + 1]
        fins = [m.end() for m in re.finditer(r"[.!?;:](?= )", b) if m.end() > n // 3]
        k = fins[-1] if fins else b.rfind(" ") if b.rfind(" ") > n // 3 else n
        out.append(t[:k].rstrip() + (("" if fins else "\u2026") + suite if dernier else ""))
        t = t[k:].lstrip()
    return out


def avec_liens(messages, liens, long=LONG):
    """1.17.24 : les adresses donnees par l'assistant, a la fin du dernier message, ou dans un autre s'il n'y a plus la place ; jamais coupees"""
    for x in liens or []:
        u = str(x.get("url") or "")
        t = str(x.get("title") or "") + " : " + u if x.get("title") and len(liens) > 1 else u
        if not re.fullmatch(r"https?://\S+", u) or len(t) > long:
            continue
        if messages and len(messages[-1]) + 1 + len(t) <= long:
            messages[-1] += " " + t
        else:
            messages.append(t)
    return messages


def hauteur(q):
    """1.16.99 : de combien elle monte (ou descend) pour etre a la hauteur de la tete d'un visiteur ; la page dessine la sphere a 1,50 m, la tete d'un avatar de 1,75 m ; assis : comme SIT_H et SIT_EYE de core.js.
    1.17.6 : 30 cm plus haut, le centre de la boule au sommet de la tete : elle etait vue sous les yeux"""
    k = q["cm"] / 175.0
    return (0.5 + 1.05 * k if q["sit"] else 1.8 * k) - 1.5


def taille(cm):
    return cm if isinstance(cm, int) and not isinstance(cm, bool) and 10 <= cm <= 1000 else 175


def devant(q, avant=2.9, cote=0.0):      # 1.17.6 : un peu plus loin (avant : 2,2 m) : plus haute, sa bulle sortirait de l'ecran
    """un point devant un visiteur : en face de lui quand il lui parle (1.17.8 ; avant : un peu a sa droite), de cote quand elle arrive ; les pieds de l'avatar qu'elle n'a pas"""
    p, yaw = q["p"], q["yaw"]
    return [p[0] - math.sin(yaw) * avant + math.cos(yaw) * cote, p[1] + hauteur(q), p[2] - math.cos(yaw) * avant - math.sin(yaw) * cote]


class Assistant:
    """assistant_server.py, par son adresse locale"""
    def __init__(self, adresse, cle):
        u = urllib.parse.urlsplit(adresse)
        self.hote, self.port, self.cle = u.hostname or "127.0.0.1", u.port or 8766, cle

    def demander(self, chemin, corps=None, attente=5.0):
        c = http.client.HTTPConnection(self.hote, self.port, timeout=attente)
        try:
            c.request("POST" if corps else "GET", chemin, json.dumps(corps).encode("utf-8") if corps else None, {"Content-Type": "application/json", "Origin": "http://localhost"})
            r = c.getresponse()
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
        finally:
            c.close()

    def la(self):
        try:
            return self.demander("/health")[0] == 200
        except (OSError, ValueError, http.client.HTTPException):
            return False

    def oublier(self, q, region):
        """1.17.8 : vrai si l'assistant ne se sert plus des echanges de ce visiteur (1.17.14 : son journal, lui, reste entier)"""
        try:
            return self.demander("/ask", {"question": "", "guide": {"key": self.cle, "who": q["nom"], "k": q["k"], "region": region, "forget": True}}, 30)[1].get("forgot") is True
        except (OSError, ValueError, AttributeError, http.client.HTTPException) as x:
            dire(_tr("py.orbia.assistant_muet", x))
            return False

    def question(self, texte, guide):
        """({answer, lang...}, "") ou (None, raison)"""
        try:
            code, d = self.demander("/ask", {"question": texte, "lang": "fr", "guide": dict(guide, key=self.cle)}, 240)
        except (OSError, ValueError, http.client.HTTPException) as x:
            dire(_tr("py.orbia.assistant_muet", x))
            return None, "down"
        if code == 200 and d.get("answer"):
            return d, ""
        dire(_tr("py.orbia.assistant_refus", code, d.get("error", "?")))
        return None, {413: "long", 429: "quota"}.get(code, "busy" if d.get("error") == "busy" else "down")


class Visite(threading.Thread):
    """Orbia dans une region : une connexion, un fil ; seules les questions a l'assistant partent dans d'autres fils"""
    def __init__(self, guide, region, etat):
        super().__init__(daemon=True)
        self.guide, self.region, self.etat = guide, region, etat
        self.gens, self.sorties, self.verrou, self.en_cours = {}, [], threading.Lock(), set()
        self.moi, self.nom, self.prive, self.p, self.yaw, self.but, self.fin = 0, "Orbia", True, None, 0.0, None, False
        self.t_pos = self.t_dit = 0.0
        self.vide = self.face = None
        self.palpite, self.long, self.envoye = False, LONG, None

    def run(self):
        ws = None
        try:
            ws = A.LienWs(self.region["presence"], self.guide.origine, 8.0)
            self.visiter(ws)
        except Exception as x:                        # une region en panne ne doit pas arreter les autres
            code = getattr(ws, "code", 0)
            if code == 4009:                          # une autre orbia.py a pris la place : ne pas se chasser sans fin
                dire(_tr("py.orbia.remplacee", self.region["nom"]))
                self.etat["pause"] = time.time() + PAUSE_REFUS
            else:
                self.etat["pause"] = time.time() + PAUSE
                if code != 1000:
                    dire(_tr("py.orbia.coupee", self.region["nom"], "%s: %s" % (type(x).__name__, x)))
        finally:
            self.fin = True
            if ws:
                ws.fermer()
            if self.moi:
                dire(_tr("py.orbia.part", self.region["nom"]))

    def visiter(self, ws):
        ws.envoyer({"t": "hello", "room": self.region["salon"], "name": "Orbia", "uid": self.guide.uid, "guide": self.guide.cle})
        w = ws.recevoir(8.0)
        if not w or w.get("t") != "welcome":
            pourquoi = (w or {}).get("why") or (w or {}).get("t") or "?"
            if pourquoi != "empty":
                dire(_tr("py.orbia.refus." + pourquoi, self.region["nom"]) if pourquoi in ("off", "key") else _tr("py.orbia.refus", self.region["nom"], pourquoi))
                self.etat["pause"] = time.time() + PAUSE_REFUS
            return
        self.moi, self.nom, self.prive = w["id"], w["name"], w.get("dm") is not False
        self.guide.lire_ecart()
        self.long = max(100, min(LONG, w["maxchat"])) if isinstance(w.get("maxchat"), int) else LONG
        self.appel = re.compile(APPEL % re.escape(self.nom), re.I)
        for q in w.get("peers") or []:
            self.arrive(q, 0.0)
        dire(_tr("py.orbia.vient", self.region["nom"], len(self.gens)))
        t0 = time.time()
        while not self.fin:
            m = ws.recevoir(PAS)
            if isinstance(m, dict):
                self.recevoir(m)
            t = time.time()
            self.bouger(ws, t)
            if t - t0 > PRESENTE:
                self.saluer(t)
            self.parler(ws, t)
            if self.gens:
                self.vide = None
            elif self.vide is None:
                self.vide = t
            elif t - self.vide > 60:                  # plus que des spectateurs
                return

    # ---- les visiteurs
    def arrive(self, q, t=None):
        if not q.get("guide") and q.get("id") != self.moi:
            self.gens[q["id"]] = {"id": q["id"], "k": str(q.get("k") or q["id"]), "nom": str(q.get("name") or "?")[:40], "p": q.get("p"), "yaw": q.get("yaw") or 0.0, "cm": taille(q.get("cm")), "sit": q.get("sit") is True, "t": time.time() if t is None else t}

    def recevoir(self, m):
        t, q = m.get("t"), self.gens.get(m.get("id"))
        if t == "join":
            self.arrive(m)
        elif t == "leave":
            if q:
                self.gens.pop(q["id"])
                self.etat["laisses"].discard(q["k"])
                self.seule()
        elif t == "pos" and q:
            q["p"], q["yaw"], q["sit"] = m.get("p"), m.get("yaw") or 0.0, m.get("sit") is True
        elif t == "avcm" and q:                       # il change de taille devant elle
            avant, q["cm"] = hauteur(q), taille(m.get("cm"))
            if self.face == q["id"]:
                self.vise = [self.vise[0], self.vise[1] + hauteur(q) - avant, self.vise[2]]
        elif t == "name" and q and m.get("name"):
            q["nom"] = str(m["name"])[:40]
        elif self.envoye and (t == "chat" and m.get("id") == self.moi or t == "dm" and m.get("self")):
            self.revient(str(m.get("text") or ""))
        elif t == "chat" and q:
            texte = str(m.get("text") or "")
            if self.appel.search(texte):              # le reste du chat ne la regarde pas : ni garde, ni envoye
                self.entendre(q, " ".join(self.appel.sub(" ", texte).split()), False)
        elif t == "dm" and q and not m.get("self"):
            self.entendre(q, " ".join(self.appel.sub(" ", str(m.get("text") or "")).split()), True)

    def revient(self, texte):
        """son propre message, tel que le serveur l'a envoye : un serveur plus ancien que la 1.16.100 ne dit pas sa limite, il coupe ; elle envoie alors la suite, et s'y tient"""
        (prive, qui, dit), self.envoye = self.envoye, None
        if len(texte) < len(dit) and dit.startswith(texte) and len(texte) >= 100:
            self.long = len(texte)
            with self.verrou:
                self.sorties[:0] = [(prive, qui, x) for x in decouper(dit[len(texte):].strip(), long=self.long)]

    def entendre(self, q, texte, prive):
        o, langue = ordre(texte)
        dits = DITS[langue or ("fr" if A.langue_question(texte, "fr") == "fr" else "en")]
        if o == "laisse":
            return self.laisser(q, dits, prive)
        self.etat["laisses"].discard(q["k"])          # on la rappelle
        self.guide.ecarter(q["k"], o == "oublie")
        if q["p"] and o != "oublie":
            self.but = q["id"]
        if o and o != "oublie":
            return self.dire(q, dits[o] if langue else "Je suis là. / I am here.", prive)
        if q["k"] in self.en_cours or len(self.en_cours) >= EN_ATTENTE:
            return self.dire(q, dits["attends" if q["k"] in self.en_cours else "busy"], prive)
        if len(texte) > A.MAX_QUESTION:
            return self.dire(q, dits["long"], prive)
        self.en_cours.add(q["k"])
        threading.Thread(target=self.repondre, args=(dict(q), "" if o else texte, prive, dits), daemon=True).start()

    def laisser(self, q, dits, prive):
        self.etat["laisses"].add(q["k"])
        gens = list(self.gens.values())
        seul = all(x["k"] in self.etat["laisses"] or x["k"] in self.guide.ecart for x in gens)
        self.dire(q, dits["pars" if seul else "laisse"], prive)
        if seul:                                      # revient si quelqu'un d'autre arrive, ou a la prochaine visite
            self.etat["renvoi"] = len(gens)
            self.sorties.append(None)

    def seule(self):
        """1.17.14 : il ne reste que des visiteurs qui lui ont dit « oublie-moi » : elle disparait, puis revient au releve suivant sans se montrer, pour les entendre s'ils l'appellent"""
        if self.p and self.gens and all(x["k"] in self.guide.ecart for x in list(self.gens.values())):
            self.sorties.append(None)

    def repondre(self, q, texte, prive, dits):
        """texte vide : « oublie-moi ». La conversation et les souvenirs sont dans l'assistant, qui les lit dans son journal"""
        try:
            if not texte:
                self.dire(q, dits["oublie" if self.guide.assistant.oublier(q, self.region["nom"]) else "oublie_non"], prive)
                return self.seule()
            d, faute = self.guide.assistant.question(texte, {"version": VERSION, "region": self.region["nom"], "who": q["nom"], "k": q["k"], "private": prive, "present": len(self.gens), "rights": self.guide.droits.get(self.region["config"], {})})
            if d and d.get("order"):                  # 1.16.100 : l'IA a compris une demande dite autrement que dans ORDRES ; elle s'est deja approchee
                dits = DITS["fr" if d.get("lang") == "fr" else "en"]
                self.laisser(q, dits, prive) if d["order"] == "PARTIR" else self.dire(q, dits["viens"], prive)
            elif d:
                self.dire(q, d["answer"], prive, DITS["fr" if d.get("lang") == "fr" else "en"]["suite"], d.get("links"))
            else:
                self.dire(q, dits[faute], prive)
        finally:
            self.en_cours.discard(q["k"])

    # ---- ce qu'elle dit
    def dire(self, q, texte, prive, suite="", liens=None):
        prefixe = "" if prive or len(self.gens) < 2 else q["nom"] + " : "
        with self.verrou:
            self.sorties.extend((q["id"] if prive else 0, q["id"], x) for x in avec_liens(decouper(texte, prefixe, suite, self.long), liens, self.long))

    def saluer(self, t):
        """une phrase, au plus toutes les trois minutes, pour ceux qu'elle n'a pas salues aujourd'hui"""
        jour = time.strftime("%Y%m%d")
        neufs = [q for q in self.gens.values() if t - q["t"] > PRESENTE and q["k"] not in self.guide.ecart and self.guide.salues.get((self.region["nom"], q["k"])) != jour]
        if not neufs or t - self.etat["salut"] < ENTRE_SALUTS or self.sorties:
            return
        self.etat["salut"] = t
        for q in neufs:
            self.guide.salues[(self.region["nom"], q["k"])] = jour
        self.sorties.append((0, 0, SALUT.format(self.nom)))

    def parler(self, ws, t):
        if not self.sorties or t - self.t_dit < ECART:
            return
        with self.verrou:
            s = self.sorties.pop(0)
        if s is None:
            self.fin = True
            return
        prive, qui, texte = s
        if qui and qui not in self.gens:              # parti entre-temps
            return
        self.t_dit, self.envoye = t, s
        ws.envoyer({"t": "dm", "to": prive, "text": texte} if prive else dict({"t": "chat", "text": texte}, **({} if qui else {"tmp": True})))      # tmp : la phrase d'accueil n'est pas gardee dans l'historique

    # ---- ses deplacements
    def bouger(self, ws, t):
        if t - self.t_pos < PAS:
            return
        dt, self.t_pos = min(2 * PAS, t - self.t_pos), t
        if self.but is None and self.p is None:       # elle arrive : a quelques metres du dernier venu, en descendant
            q = max((q for q in self.gens.values() if q["p"] and q["k"] not in self.guide.ecart), key=lambda q: q["t"], default=None)
            if not q:
                return
            self.vise = devant(q, 3.5, 1.5)
            self.p, self.regarde = [self.vise[0], self.vise[1] + 6.0, self.vise[2]], q["p"]
            self.face = q["id"]
        elif self.but is not None:                    # on l'a appelee : devant celui qui parle, la ou il est maintenant
            q, self.but = self.gens.get(self.but), None
            if not q or not q["p"]:
                return
            self.vise, self.regarde, self.face = devant(q), q["p"], q["id"]
            if self.p is None:
                self.p = [self.vise[0], self.vise[1] + 6.0, self.vise[2]]
        d = [b - a for a, b in zip(self.p, self.vise)]
        reste = math.sqrt(sum(x * x for x in d))
        pas = max(VITESSE, reste) * dt                # de loin, plus vite
        p = list(self.vise) if reste <= pas else [a + x * pas / reste for a, x in zip(self.p, d)]
        yaw = math.atan2(p[0] - self.regarde[0], p[2] - self.regarde[2])
        actif = bool(self.en_cours) or any(s and s[1] for s in list(self.sorties))      # de la question a son dernier message
        if reste < 0.01 and abs(yaw - self.yaw) < 0.02 and actif == self.palpite:
            return
        self.p, self.yaw, self.palpite = p, yaw, actif
        ws.envoyer({"t": "pos", "p": [round(x, 2) for x in p], "yaw": round(yaw, 2), "fly": actif})      # fly : la page fait palpiter la sphere (1.16.99)


class Guide:
    def __init__(self, config, assistant):
        self.config, self.adresse, self.uid, self.salues, self.etats = config, assistant, secrets.token_hex(16), PARTAGE["salues"], PARTAGE["etats"]
        self.droits, self.ecart = {}, set()
        self.liste_ecart = os.path.join(os.path.dirname(os.path.abspath(config)), "orbia_away.json")
        self.suivis = [os.path.abspath(__file__), os.path.abspath(A.__file__)]
        self.vu, self.base, self.attente = A.dates(self.suivis), A.empreinte(self.suivis), None
        self.dit, self.lu, self.carte, self.prochaine, self.faute, self.confs, self.choix = "", None, None, 0.0, "", {}, []
        self.cle, self.origine, self.assistant = "", "", None

    def lire_ecart(self):
        """1.17.14 : ceux qui lui ont dit « oublie-moi » : ni approche ni accueil, jusqu'a ce qu'ils l'appellent ; dans un fichier, pour survivre a une relance"""
        try:
            with open(self.liste_ecart, encoding="utf-8") as h:
                self.ecart = {x for x in json.load(h) if isinstance(x, str)}
        except FileNotFoundError:
            self.ecart = set()
        except (OSError, ValueError, TypeError) as x:      # illisible : garder ce qu'elle sait
            dire("%s : %s" % (self.liste_ecart, x))

    def ecarter(self, k, oui):
        if (k in self.ecart) == oui:
            return
        self.ecart = self.ecart | {k} if oui else self.ecart - {k}
        try:
            with open(self.liste_ecart + ".tmp", "w", encoding="utf-8") as h:
                json.dump(sorted(self.ecart), h, indent=1)
            os.replace(self.liste_ecart + ".tmp", self.liste_ecart)
        except OSError as x:
            dire("%s : %s" % (self.liste_ecart, x))

    def lire(self):
        """assistant.json relu quand il change, la carte toutes les dix minutes ; rend une raison de ne rien faire, ou une chaine vide"""
        date = os.path.getmtime(self.config) if os.path.isfile(self.config) else 0
        if date != self.lu or time.time() > self.prochaine:
            self.lu = date
            try:
                self.faute = self.relire()
            except SystemExit as x:                   # assistant.json en cours de modification, ou faux
                self.faute = str(x)
            self.prochaine = time.time() + (60 if self.faute else RELIT)
        return self.faute

    def relire(self):
        r = A.lire_reglages(self.config)
        g = r["guide"]
        self.cle = str(g.get("key") or "")
        if len(self.cle) < 8:
            return _tr("py.orbia.sans_cle")
        self.carte = A.lire_carte(r["map"], r["origins"]) or self.carte      # illisible un moment : garder la precedente
        if not self.carte:
            return _tr("py.orbia.sans_carte")
        self.origine = "%s://%s" % urllib.parse.urlsplit(self.carte.site)[:2] if self.carte.site else ""
        self.assistant = Assistant(self.adresse, self.cle)
        return self.choisir(g)

    def choisir(self, g):
        noms = [str(x) for x in g.get("regions") or []] if isinstance(g.get("regions"), list) else []
        if not noms:
            return _tr("py.orbia.sans_region")
        la = [r for r in self.carte.regions if r["salon"] and r["presence"]]
        voulu = str(g.get("presence") or "").rstrip("/")
        if "*" in noms:
            serveurs = sorted({r["presence"].rstrip("/") for r in la})
            if not voulu and len(serveurs) > 1:       # la carte peut montrer les regions d'autres createurs : la cle ne part pas chez eux
                return _tr("py.orbia.quel_serveur", ", ".join(serveurs))
            self.choix = [r for r in la if not voulu or r["presence"].rstrip("/") == voulu]
        else:
            self.choix = []
            for n in noms:
                x = [r for r in la if simple(n).replace(" ", "") in (simple(r["nom"]).replace(" ", ""), simple(r["dossier"]).replace(" ", "")) and (not voulu or r["presence"].rstrip("/") == voulu)]
                if not x:
                    dire(_tr("py.orbia.inconnue", n))
                self.choix += x[:1]
        return "" if self.choix else _tr("py.orbia.aucune")

    def permise(self, r):
        """(vrai si elle peut y aller, raison) : "noGuide": true dans le config.json de la region l'interdit ; illisible : elle s'abstient"""
        c = self.confs.get(r["config"])
        if not c or time.time() - c[0] > RELIT:
            try:
                q = urllib.request.Request(r["config"], headers={"User-Agent": "web3d-assistant", "Cache-Control": "no-cache"})
                with urllib.request.urlopen(q, timeout=15) as h:
                    d = json.loads(h.read(A.MAX_FICHIER).decode("utf-8-sig"))
                c = (time.time(), d.get("noGuide") is not True and d.get("chat") is not False, _tr("py.orbia.noguide"))
                self.droits[r["config"]] = {"import": d.get("noImport") is not True and d.get("noEdit") is not True, "edit": d.get("noEdit") is not True, "drive": d.get("noDrive") is not True, "fly": d.get("fly") is not False}      # 1.16.102 : ce que la page permet aux visiteurs
            except (OSError, ValueError, AttributeError, http.client.HTTPException) as x:
                c = (time.time(), False, _tr("py.orbia.config_illisible", r["config"], x))
            self.confs[r["config"]] = c
        return c[1], c[2]

    def releve(self):
        """{adresse du serveur: {salon: promeneurs}} ; serveur muet : absent"""
        rendu = {}
        for p in sorted({r["presence"] for r in self.choix}):
            try:
                d = A.ouvrir_ws(p, self.origine, {"t": "rooms"}, 6.0)
                if isinstance(d.get("rooms"), dict):
                    rendu[p] = d["rooms"]
            except (OSError, ValueError, AttributeError, IndexError):
                pass
        return rendu

    def regarder(self, t):
        rendu, choix = self.releve(), {(r["presence"], r["salon"]) for r in self.choix}
        for k, e in self.etats.items():              # region retiree de assistant.json : elle en sort
            if k not in choix and e["visite"]:
                e["visite"].fin = True
        for r in self.choix:
            if r["presence"] not in rendu:
                continue
            e = self.etats.setdefault((r["presence"], r["salon"]), {"depuis": None, "visite": None, "pause": 0.0, "renvoi": None, "salut": 0.0, "laisses": set()})
            n = rendu[r["presence"]].get(r["salon"]) or 0
            if not n:
                e["depuis"], e["renvoi"] = None, None
                e["laisses"].clear()
                continue
            if e["visite"] and e["visite"].is_alive():
                continue
            if e["renvoi"] is not None and n <= e["renvoi"]:      # on l'a renvoyee : elle attend quelqu'un d'autre
                continue
            e["renvoi"] = None
            e["depuis"] = e["depuis"] or t
            if t - e["depuis"] < ARRIVEE or t < e["pause"]:
                continue
            ok, raison = self.permise(r)
            if ok and not self.assistant.la():
                ok, raison = False, _tr("py.orbia.assistant_absent", self.adresse)
                e["pause"] = t + PAUSE
            elif not ok:
                e["pause"] = t + PAUSE_REFUS
            if not ok:
                self.une_fois("%s : %s" % (r["nom"], raison))
                continue
            e["visite"] = Visite(self, r, e)
            e["visite"].start()

    def une_fois(self, texte):
        if texte != self.dit:
            self.dit = texte
            dire(texte)

    def suivante(self):
        """1.16.101 : la version suivante du programme (ses variables) si les fichiers ont change, et si elle se charge ; sinon None"""
        d, demande = A.dates(self.suivis), PARTAGE["demande"].is_set()      # 1.17.8 : « r » : tout de suite, meme sans changement
        if not demande:
            if d == self.vu:
                self.attente = None
                return None
            if d != self.attente:                     # copie en cours : attendre deux regards pareils
                if not self.attente:
                    dire(_tr("py.orbia.change"))
                self.attente = d
                return None
        visites = [e["visite"] for e in self.etats.values() if e["visite"] and e["visite"].is_alive()]
        if any(v.en_cours or v.sorties for v in visites):      # elle finit sa reponse d'abord
            return None
        PARTAGE["demande"].clear()
        self.vu, self.attente, e = d, None, A.empreinte(self.suivis)
        if e == self.base and not demande:
            return None
        self.base, ancien = e, sys.modules.pop("assistant_server", None)
        g = {"__name__": "orbia_relance", "__file__": __file__, "PARTAGE": PARTAGE}
        try:
            importlib.invalidate_caches()
            with open(__file__, "rb") as h:
                exec(compile(h.read(), __file__, "exec"), g)
            g["main"]
        except (Exception, SystemExit) as x:          # fichier abime ou incomplet : l'ancienne continue
            sys.modules["assistant_server"] = ancien
            dire(_tr("py.orbia.relance_non", x if isinstance(x, SystemExit) else "%s: %s" % (type(x).__name__, x)))
            return None
        dire(_tr("py.orbia.relance"))
        for v in visites:
            v.fin = True
        for v in visites:
            v.join(5)
        for e in self.etats.values():
            e["visite"], e["pause"] = None, 0.0
        return g

    def tourner(self):
        """rend la version suivante du programme quand il faut se relancer"""
        while True:
            g = self.suivante()
            if g:
                return g
            faute = self.lire()
            if faute:
                self.une_fois(faute)
            else:
                self.regarder(time.time())
            if PARTAGE["demande"].is_set():           # demande, mais elle finit sa reponse
                time.sleep(0.5)
            else:
                PARTAGE["demande"].wait(RELEVE)

    def verifier(self):
        """--check"""
        bon = True

        def ligne(ok, texte):
            nonlocal bon
            bon = bon and ok
            print(("[OK]    " if ok else "[--]    ") + texte, flush=True)

        faute = self.lire()
        if faute:
            ligne(False, faute)
            return False
        ligne(self.assistant.la(), _tr("py.orbia.v_assistant", self.adresse))
        try:                                          # question vide : l'assistant verifie la cle avant, et rien n'est compte
            code, d = self.assistant.demander("/ask", {"question": "", "guide": {"key": self.cle}})
        except (OSError, ValueError, http.client.HTTPException):
            code, d = 0, {}
        if code:
            ligne(d.get("guide") is True, _tr("py.orbia.v_cle_assistant" if d.get("guide") is True else "py.orbia.v_cle_refusee"))
        rendu = self.releve()
        for r in self.choix:
            ok, raison = self.permise(r)
            la = r["presence"] in rendu
            ligne(ok and la, "%s : %s" % (r["nom"], raison if not ok else _tr("py.orbia.v_present", rendu[r["presence"]].get(r["salon"]) or 0) if la else _tr("py.orbia.v_muet", r["presence"])))
        return bon


def ecouter_clavier():
    """« r » puis Entree : se relancer ; ce fil reste d'une version a l'autre"""
    while True:
        try:
            b = os.read(0, 256)
        except OSError:
            return
        if not b:
            return
        if b.strip().lower() == b"r":
            PARTAGE["demande"].set()


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=_tr("py.orbia.desc"), add_help=False)
    i18n_add_common(ap)
    ap.add_argument("--version", action="version", version="orbia.py " + (VERSION if MARK.startswith("__") else _tr("py.common.version_mark", VERSION, MARK)), help=_tr("py.orbia.h_version"))
    ap.add_argument("--config", metavar="FILE", default="", help=_tr("py.orbia.h_config"))
    ap.add_argument("--assistant", metavar="URL", default="http://127.0.0.1:8766", help=_tr("py.orbia.h_assistant"))
    ap.add_argument("--check", action="store_true", help=_tr("py.orbia.h_check"))
    a = ap.parse_args()
    g = Guide(a.config or os.path.join(ICI, "assistant.json"), a.assistant)
    if a.check:
        sys.exit(0 if g.verifier() else 1)
    faute = g.lire()
    if faute:
        sys.exit(faute)
    dire(_tr("py.orbia.pret", VERSION, ", ".join(r["nom"] for r in g.choix[:12]) + ("..." if len(g.choix) > 12 else "")))
    dire(_tr("py.orbia.fichiers", os.path.abspath(__file__), os.path.abspath(A.__file__), A.VERSION))      # 1.17.8 : on voit quel fichier tourne
    if sys.stdin and sys.stdin.isatty():
        dire(_tr("py.orbia.touche"))
        if not PARTAGE["clavier"]:
            PARTAGE["clavier"] = True
            threading.Thread(target=ecouter_clavier, daemon=True).start()
    try:
        return g.tourner()
    except KeyboardInterrupt:
        return None


if __name__ == "__main__":
    SUIVANT = main()
    while SUIVANT:                                    # la version relue tourne ici, dans le meme processus et la meme fenetre
        SUIVANT = SUIVANT["main"]()
