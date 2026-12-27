# -*- coding: utf-8 -*-
"""Liste, region par region, de tous les scripts des OAR : ce que fait chaque objet, ou il est, et si la page le reprend (1.16.13 ; remplace laisse_de_cote.py). Ne modifie rien, ne lance pas convoar.

Usage : python scripts_oar.py          (les dossiers et l'adresse de la derniere fois ; seuls les OAR nouveaux ou changes sont lus)
        python scripts_oar.py "dossier_des_oar" [--site "dossier_du_site"] [--sortie "scripts_oar.html"] [--region MOT] [--textes MOT]
Un fichier .oar ou .tgz seul est accepte aussi. Les sous-dossiers sont lus ; les dossiers X-GLTF sont sautes.

Quatre etats, en toutes lettres : Repris (la page le fait), En partie, Non repris, Sans objet (rien a voir ni a entendre : reglages, messages entre scripts).
L'etat vient des fonctions de la conversion elle-meme (oar2glb.py : portes, lampes de nuit, sons, mouvements...), pas d'une devinette ; il vaut pour une region convertie avec cette version.
--site : ajoute a chaque place un lien qui ouvre la region devant l'objet (regions deja converties dans ce dossier).
--textes MOT : ecrit aussi, dans un .txt, le texte des scripts dont l'effet contient ce mot (exemple : --textes "lampes"), les plus repandus d'abord.
1.16.15 : les dossiers et l'adresse donnes sont retenus (~/.scripts_oar.json), la liste de chaque OAR aussi (dossier SORTIE.cache) : un OAR inchange n'est pas relu, sauf avec --textes, --relire
ou apres une mise a jour de l'outil. Plusieurs OAR sont lus en meme temps.
Ecrit une page HTML (filtres et recherche) et le meme tableau en CSV (separateur point-virgule). Les scripts sont lus, pas executes, sauf ceux des portes : une fonction ecrite mais jamais
appelee est citee quand meme.
"""
import argparse
import concurrent.futures
import contextlib
import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oar2glb  # noqa: E402

ERR_ARCHIVE = (tarfile.TarError, OSError, EOFError, zlib.error)
COMMENTAIRE = re.compile(r'("(?:[^"\\\n]|\\.)*")|//[^\n]*|/\*.*?\*/', re.S)
CHAINE = re.compile(r'"((?:[^"\\\n]|\\.){3,300})"')
URL = re.compile(r"https?://[^\s\"'<>\\]+", re.I)
DEST = re.compile(r"^(?:hop://|https?://|secondlife://)?[A-Za-z0-9.-]+\.[A-Za-z]{2,}:\d{2,5}(?:[:/ ].*)?$|^hop://", re.I)
OUI, PARTIE, NON, RIEN = 0, 1, 2, 3
ADRESSE = "http://localhost:8000/index.html"
REGLAGES = os.environ.get("SCRIPTS_OAR_REGLAGES") or os.path.join(os.path.expanduser("~"), ".scripts_oar.json")      # derniers dossiers et adresse donnes
ETATS = ["Repris", "En partie", "Non repris", "Sans objet"]


def appel(*noms):
    return re.compile(r"\b(?:%s)\s*\(" % "|".join(noms))


TOUCHE = appel("touch", "touch_start", "touch_end")
VIVANT = appel("touch", "touch_start", "touch_end", "timer", "listen", "sensor", "link_message", "collision_start", "http_response", "dataserver")
LAMPE = re.compile(r"\bPRIM_(?:POINT_LIGHT|FULLBRIGHT|GLOW)\b")
SON = re.compile(r"\b(?:ll|os)(?:Link)?(?:Play|Trigger|Loop)Sound\w*\s*\(")
EFFETS = [("bruit", SON), ("couleur", re.compile(r"\bllSet(?:Link)?Color\s*\(|\bPRIM_COLOR\b")), ("apparition ou disparition", re.compile(r"\bllSet(?:Link)?Alpha\s*\(")),
          ("taille", re.compile(r"\bllSetScale\s*\(|\bPRIM_SIZE\b")), ("image", re.compile(r"\bllSet(?:Link)?Texture\s*\(|\bPRIM_TEXTURE\b")),
          ("message", re.compile(r"\bll(?:Say|Shout|Whisper)\s*\(\s*(?:0|PUBLIC_CHANNEL)\s*,|\bll(?:RegionSayTo|InstantMessage)\s*\("))]
# effets jamais repris (ou autrement) : (titre, code, details, etat, ce que la page propose)
FIXES = [
    ("Téléporteurs", appel("osTeleportAgent", r"llTeleportAgent\w*", "osTeleportOwner", "llMapDestination"), "dest", NON, "à poser : portail vers la région, ou portail interne"),
    ("Liens vers une page web", appel("llLoadURL"), "url", NON, "à poser : zone lien (URL) sur l'objet"),
    ("Radio, vidéo, média", appel("llSetPrimMediaParams", "llSetLinkMedia", "llParcelMediaCommandList", "osSetParcelMediaURL", "osSetParcelMusicURL", "llSetParcelMusicURL"), "url", NON, "à poser : zone radio, musique ou vidéo"),
    ("Images dessinées par le script", appel(r"osSetDynamicTexture\w*"), "url", NON, "à poser : tableau (zone image) avec une image fixe"),
    ("Personnages (PNJ)", appel("osNpcCreate"), "", NON, ""),
    ("Danses, poses et animations", appel("llStartAnimation", "osAvatarPlayAnimation"), "anims", PARTIE, "on peut s'asseoir (S'asseoir) ; la pose et la danse ne sont pas jouées"),
    ("Véhicules", appel("llSetVehicleType"), "", PARTIE, "se conduit avec J, aux vitesses de la page : script pas compris"),
    ("Vendeurs et distributeurs", re.compile(r"\b(?:llGiveInventory|llGiveInventoryList|llGiveMoney|llSetPayPrice)\s*\(|\bmoney\s*\(\s*key"), "objets", NON, "à poser : zone lien ou panneau"),
    ("Objets qui en font apparaître d'autres", appel("llRezObject", "llRezAtRoot"), "objets", NON, "ce qui apparaît n'est pas dans la région"),
]


def sans_commentaires(s):
    return COMMENTAIRE.sub(lambda m: m.group(1) or " ", s)


def details(sorte, code, part, notes):
    """ce qui aide a refaire l'objet : destinations, adresses, noms des images, des objets donnes, des animations"""
    noms = lambda ty: [n for n, _, t in part.get("inv") or [] if t == ty]
    chaines = [c.replace('\\"', '"').strip() for c in CHAINE.findall(code)]
    textes = chaines + [x.strip() for a in [a for _, a, t in part.get("inv") or [] if t == 7] for x in (notes.get(a) or "").splitlines()] + [part.get("desc") or ""]
    if sorte == "dest":
        r = [t for t in textes if DEST.match(t)]
    elif sorte == "url":
        r = [u for t in textes for u in URL.findall(t) if not re.search(r"//(?:www\.)?(?:creativecommons|gnu|opensimulator|wiki\.secondlife)\.", u)]
    elif sorte == "images":
        r = noms(0)
    elif sorte == "anims":
        r = noms(20)
    elif sorte == "objets":
        r = noms(6) + noms(7) + noms(3)
    elif sorte == "phrases":
        r = [c for c in chaines if " " in c and len(c) > 11]
    else:
        r = []
    vus = list(dict.fromkeys(x for x in r if x))
    return vus[:6] + (["… et %d autres" % (len(vus) - 6)] if len(vus) > 6 else [])


def repere(p):
    """cle d'une partie dans NOM.doors.json : nom et place dans le repere du GLB"""
    w = p.get("wpos") or p.get("gpos") or [0, 0, 0]
    return p["name"] or "", round(w[0], 3) + 0.0, round(w[2], 3) + 0.0, round(-w[1], 3) + 0.0


def repris(scan, haut):
    """ce que la conversion reprend vraiment, par ses propres fonctions : (parties qui bougent ou se cliquent comme une porte, parties a lampe de nuit, places des sons)"""
    with contextlib.redirect_stdout(io.StringIO()):
        j, _ = oar2glb.portes_json(scan, scan["size"], haut)
        sons, _ = oar2glb.sons_sources(scan, scan["size"], haut)
        lampes = oar2glb.lampes_clic(scan)
        tps = oar2glb.teleports_json(scan, scan["size"], haut)[1]["objets"]
        vehs = oar2glb.vehicules_json(scan, scan["size"], haut)[1]["lus"]
        imgs = oar2glb.images_json(scan, scan["size"], haut)[1]
        feux = oar2glb.effets_json(scan, scan["size"], haut)[3]
    portes = {(x["n"], *x["p"]) for d in (j or {}).get("doors", []) for x in [y for m in d["moves"] for y in m["parts"]] + d.get("touch", [])}
    return portes, set(oar2glb.lampes_nuit(scan)), {tuple(s["pos"]) for s in sons}, set(lampes) | {q["uuid"] for x in lampes.values() for q in x["tap"]}, tps, vehs, imgs, feux


def effets_du_script(code, nom, p, parts, vrai):
    """[(titre, etat, explication, sorte de details)] d'un script (sans commentaires) de la partie p"""
    portes, nuits, sons = vrai[:3]
    racine, out = parts[0], []
    a = lambda cle: any(q.get(cle) for q in parts)
    porte = any(repere(q) in portes for q in parts)
    touche, vivant = bool(TOUCHE.search(code)), bool(VIVANT.search(code))
    for titre, rx, sorte, etat, dit in FIXES:
        if rx.search(code):
            if titre == "Téléporteurs" and racine["uuid"] in vrai[4]:      # 1.16.25
                etat, dit = OUI, "un clic emmène ; dans la liste des arrivées (touche L)"
            if titre == "Véhicules" and racine["uuid"] in vrai[5]:         # 1.16.30
                etat, dit = OUI, "J : vitesses, place du conducteur et moteur du script"
            out.append((titre, etat, dit, sorte))
    if EFFETS[4][1].search(code):      # 1.16.36 : les scripts sont joues : bougies, plantes et distributeurs ne passent plus pour des diaporamas
        if racine["uuid"] in vrai[6]["lus"]:
            out.append(("Diaporamas et panneaux qui changent", OUI, "les images changent dans la page, seules ou au clic", "images"))
        elif racine["uuid"] in vrai[6]["carres"]:
            out.append(("Diaporamas et panneaux qui changent", NON, "sol à menu (choix de l'herbe) : laissé, il garde son image", "images"))
        elif racine["uuid"] in vrai[6]["rates"]:
            out.append(("Diaporamas et panneaux qui changent", NON, "script pas compris : garde son image ; à poser : tableau (zone image) en diaporama", "images"))
    # --- ce que la conversion reprend
    vehicule = FIXES[6][1].search(code)
    if oar2glb.PORTE_BOUGE.search(code) and not vehicule:
        if oar2glb.PORTE_DECL.search(code) and (oar2glb.PORTE_MOT.search(code) or oar2glb.PORTE_MOT.search(nom + " " + (racine["name"] or "") + " " + (p["name"] or ""))):
            out.append(("Portes et parties mobiles au clic", OUI, "bouge dans la page", "") if porte else ("Portes et parties mobiles au clic", NON, "mouvement non compris ; « Rendre ouvrable » dans la page", ""))
        elif porte:
            out.append(("Portes et parties mobiles au clic", OUI, "bouge dans la page", ""))
        elif oar2glb.PORTE_DECL.search(code):
            out.append(("Objets qui bougent au clic ou à l'approche", NON, "reste à sa place ; « Rendre ouvrable » dans la page si c'est un battant", ""))
        else:
            k = racine.get("kfm")
            va = k and not k.get("illisible") and oar2glb.kfm_trajet(k)
            out.append(("Objets qui se déplacent", OUI, "le trajet est rejoué", "") if va else ("Objets qui se déplacent", NON, "reste à sa place", ""))
    if re.search(r"\b(?:llTargetOmega|PRIM_OMEGA)\b", code):
        t = any(q.get("spin") and not q["spin"].get("rejet") for q in parts)
        out.append(("Objets qui tournent", OUI, "tourne dans la page", "") if t else ("Objets qui tournent", NON, "à l'arrêt dans la sauvegarde", ""))
    if re.search(r"\bll(?:Link)?ParticleSystem\s*\(", code):
        out.append(("Fumée, eau, feu (particules)", OUI, "un clic les allume et les éteint", "") if touche and racine["uuid"] in vrai[7] else      # 1.16.41
                   ("Fumée, eau, feu (particules)", PARTIE if touche else OUI, "visibles, sans réagir au clic" if touche else "visibles dans la page", "") if a("ps") else ("Fumée, eau, feu (particules)", NON, "éteintes dans la sauvegarde", ""))
    if re.search(r"\bllSet(?:Link)?TextureAnim\s*\(", code):
        out.append(("Images animées", OUI, "l'animation est jouée", "") if a("texanim") else ("Images animées", NON, "à l'arrêt dans la sauvegarde", ""))
    if re.search(r"\bllSetText\s*\(|\bPRIM_TEXT\b", code):
        out.append(("Textes flottants", PARTIE if vivant else OUI, "texte de la sauvegarde, il ne change plus" if vivant else "affiché", "") if a("text") else ("Textes flottants", NON, "vide dans la sauvegarde", ""))
    if re.search(r"\b(?:llSitTarget|llLinkSitTarget|osSitTarget|PRIM_SIT_TARGET)\b", code):
        loin = p.get("sit") and math.hypot(*p["sit"]["p"])
        if loin and loin > 12:                    # comme SIT_TP de la page
            out.append(("Téléporteurs", OUI, "un clic emmène" + (", région à reconvertir si elle date d'avant la 1.16.17" if loin > 300 else ""), ""))
        out.append(("Places assises", OUI, "S'asseoir", "") if a("sit") else ("Places assises", PARTIE, "S'asseoir, à l'endroit cliqué", ""))
    # --- lampes
    if p["uuid"] in nuits or oar2glb.script_nuit(code):
        out.append(("Lampes de nuit", OUI, "s'allume quand il fait nuit", ""))
    elif LAMPE.search(code):
        if touche or p["uuid"] in vrai[3]:      # 1.16.40 : ou un interrupteur dans un autre objet
            out.append(("Lampes au clic", OUI, "un clic l'allume ou l'éteint", "") if p["uuid"] in vrai[3] else ("Lampes au clic", PARTIE if a("light") else NON, "éclaire comme dans la sauvegarde, ne réagit pas au clic" if a("light") else "éteinte dans la sauvegarde, ne réagit pas au clic", ""))
        elif a("light") or a("glowfaces"):
            out.append(("Lampes et objets lumineux", PARTIE if vivant else OUI, "comme dans la sauvegarde, sans changer" if vivant else "éclaire dans la page", ""))
        else:
            out.append(("Lampes et objets lumineux", NON, "éteint dans la sauvegarde", ""))
    # --- sons
    if SON.search(code):
        if tuple(p.get("wpos") or racine["gpos"]) in sons:
            out.append(("Sons d'ambiance", OUI, "joué dans la page", "sons"))
        elif porte and oar2glb.PORTE_BOUGE.search(code):
            out.append(("Bruit d'une porte ou d'une partie mobile", OUI, "joué quand elle bouge", "sons"))
        elif not touche:
            out.append(("Sons", NON, "", "sons"))
    # --- le reste
    fait = {x[0] for x in out}
    if touche and re.search(r"\bllDialog\s*\(", code):
        out.append(("Menus au clic", PARTIE, "un clic allume ou éteint la lampe ; le menu est laissé", "phrases") if p["uuid"] in vrai[3] else ("Menus au clic", NON, "à poser : zone lien ou panneau, selon le menu", "phrases"))
    elif touche and not fait & {"Portes et parties mobiles au clic", "Téléporteurs", "Liens vers une page web", "Vendeurs et distributeurs", "Diaporamas et panneaux qui changent"}:
        e = [n for n, r in EFFETS if r.search(code)]
        if e:
            out.append(("Autres réactions au clic", NON, "change au clic : " + ", ".join(e), "sons"))
    elif not touche and not fait and any(r.search(code) for _, r in EFFETS[1:5]):
        out.append(("Objets qui changent d'aspect", NON, "gardent l'aspect de la sauvegarde", ""))
    if not out and appel("llSensorRepeat", "osGetAvatarList", "llGetAgentList", "collision_start").search(code) and EFFETS[5][1].search(code):
        out.append(("Messages d'accueil et détecteurs", NON, "à poser : zone texte, ou message d'arrivée", "phrases"))
    return out or [("Autres scripts", RIEN, "rien à voir ni à entendre", "")]


def lire(chemin, haut=10000.0):
    """[(titre, etat, objet, [places], [scripts], [details], explication)] d'un OAR, objets illisibles, {texte de script: (nom, effets, nombre)}"""
    dit = io.StringIO()
    with contextlib.redirect_stdout(dit):
        scan = oar2glb.oar_scan_lire(chemin)
    scripts, notes = scan["scripts"], scan["notes"]
    vrai, propre, par, textes = repris(scan, haut), {u: sans_commentaires(t) for u, t in scripts.items()}, {}, {}
    for grp in scan["groups"]:
        parts = grp["parts"]
        g, nom, trouve = parts[0]["gpos"], (parts[0].get("name") or "?").strip() or "?", {}
        dehors = not oar2glb.dans_region(g[0], g[1], g[2], scan["size"], haut)
        for p in parts:
            for ns, u, ty in p.get("inv") or []:
                if ty != 10:
                    continue
                if u not in propre:
                    l = [("Autres scripts", RIEN, "texte du script absent de l'OAR", "")]
                else:
                    l = effets_du_script(propre[u], ns, p, parts, vrai)
                    x = textes.setdefault(u, [ns, set(), 0])
                    x[1] |= {t[0] for t in l}
                    x[2] += 1
                for titre, etat, dit_, sorte in l:
                    if dehors:
                        etat, dit_ = NON, "retiré à la conversion : loin de la région, ou à plus de %d m de haut" % haut
                    d = trouve.setdefault(titre, [etat, dit_, [], []])
                    if etat < d[0]:                    # plusieurs scripts, un effet : le meilleur etat
                        d[0], d[1] = etat, dit_
                    d[2] += [ns] if ns not in d[2] else []
                    s = [n for n, _, t in p.get("inv") or [] if t == 1][:6] if sorte == "sons" else details(sorte, propre.get(u, ""), p, notes)
                    d[3] += [y for y in s if y not in d[3]]
        for titre, (etat, dit_, ns, d) in trouve.items():
            par.setdefault((titre, etat, nom, dit_, tuple(ns[:6]), tuple(d[:8])), []).append(tuple(round(v, 1) for v in g))
    lignes = [(t, e, nom, pl, list(ns), list(d), x) for (t, e, nom, x, ns, d), pl in par.items()]
    lignes += parcelles(scan["parcelles"])
    lignes.sort(key=lambda x: (x[0].lower(), x[1], x[2].lower()))
    return lignes, dit.getvalue().count("objects/"), {u: (x[0], x[1], x[2], scripts[u]) for u, x in textes.items()}


def parcelles(fiches):
    out = []
    for brut in fiches:
        try:
            r = ET.fromstring(oar2glb.xml_caracteres_valides(brut))
        except ET.ParseError:
            continue
        v = {e.tag: (e.text or "").strip() for e in r.iter()}
        d = [quoi + v[tag] for tag, quoi in (("MusicURL", "musique : "), ("MediaURL", "média : ")) if URL.match(v.get(tag, ""))]
        if d:
            out.append(("Musique et média des parcelles", NON, v.get("Name") or "parcelle", [], [], d, "à poser : zone radio ou zone vidéo"))
    return out


def lire_un(t):
    """un OAR, dans un autre processus : (lignes, illisibles, {texte: [nom, nombre]} de l'effet cherche, erreur, secondes)"""
    chemin, haut, mot = t
    t0 = time.time()
    try:
        r, ill, tx = lire(chemin, haut)
    except ERR_ARCHIVE as x:
        return [], 0, {}, "OAR illisible (%s)" % x, time.time() - t0
    except Exception as x:                    # une region ne doit pas arreter la liste
        return [], 0, {}, "erreur (%s : %s)" % (type(x).__name__, x), time.time() - t0
    return r, ill, {x.strip(): [ns, n] for ns, ef, n, x in tx.values() if mot and any(mot.lower() in e.lower() for e in ef)}, "", time.time() - t0


def empreinte():
    """change avec les outils : une liste gardee par une autre version n'est pas reprise"""
    h = hashlib.sha256()
    for f in (os.path.abspath(__file__), oar2glb.__file__):
        with open(f, "rb") as x:
            h.update(x.read().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


def garde_lire(f, cle):
    try:
        with gzip.open(f, "rt", encoding="utf-8") as h:
            d = json.load(h)
        return (d["lignes"], d["illisibles"]) if d["cle"] == cle else None
    except (OSError, EOFError, ValueError, KeyError, TypeError, zlib.error):
        return None


def garde_ecrire(f, cle, lignes, ill):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with gzip.open(f + ".tmp", "wt", encoding="utf-8") as h:
        json.dump({"cle": cle, "lignes": lignes, "illisibles": ill}, h, ensure_ascii=False)
    os.replace(f + ".tmp", f)


def oars(chemin):
    if os.path.isfile(chemin):
        return [chemin]
    out = []
    for d, ds, fs in os.walk(chemin):
        ds[:] = sorted(x for x in ds if not x.upper().endswith("-GLTF"))
        out += [os.path.join(d, f) for f in sorted(fs) if f.lower().endswith((".oar", ".tgz", ".oar.gz"))]
    return out


def region_du_site(site, oar):
    """[nom, quart de tour, centre x, y, z] pour ouvrir la region du site devant un objet, ou None : la page centre une region en un seul GLB (15 m de haut), pas une region en tuiles"""
    import oars2site
    from pathlib import Path
    nom = oars2site.nom_region(Path(oar))
    d = Path(site) / nom
    try:
        cfg = json.loads((d / (nom + ".config.json")).read_text(encoding="utf-8-sig"))
        tour = round(float(cfg.get("rotate") or 0) / 90) % 4
    except (OSError, ValueError, TypeError, AttributeError):
        return None
    if cfg.get("tiles"):
        return [nom, tour, 0, 0, 0]
    m = oars2site.mesurer_glb(d / (nom + ".glb"))
    return [nom, tour, round(m[0][0], 3), round(m[0][1] - 15, 3), round(m[0][2], 3)] if m else None


PAGE = r"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Scripts des OAR</title><style>
body{font:16px/1.5 system-ui,sans-serif;max-width:1500px;margin:24px auto;padding:0 16px;color:#111;background:#fff}table{border-collapse:collapse;width:100%;margin:8px 0 20px}
td,th{border:1px solid #999;padding:5px 8px;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{overflow-wrap:normal;background:#eee;position:sticky;top:0}td.n{text-align:right;overflow-wrap:normal}
#f{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:end;margin:14px 0}#f label{display:flex;flex-direction:column;font-size:14px}input,select,button{font:inherit;padding:6px 10px;border:1px solid #000;border-radius:6px;background:#fff;color:#111;max-width:340px}
button{cursor:pointer}#t button.l{border:0;padding:0;text-align:left;text-decoration:underline}b.e{white-space:nowrap}summary{cursor:pointer;font-weight:bold}</style></head><body>
<h1>Scripts des OAR : ce que la page reprend</h1><p>Écrit le %DATE% par scripts_oar.py. Places d'OpenSim (X, Y, Z). ● Repris, ◐ En partie, ○ Non repris, – Sans objet (rien à voir ni à entendre).</p>
<details open><summary>Bilan (nombre d'objets ; cliquer sur un effet le montre plus bas)</summary><table id="t"></table></details>
<div id="f"><label>Région<select id="r"></select></label><label>Effet<select id="q"></select></label><label>État<select id="s"></select></label><label>Chercher<input id="m" placeholder="objet, script, adresse"></label>
<label id="al">Adresse du site<input id="a" value="%ADRESSE%"></label><button id="z">Tout montrer</button></div>
<p id="c" role="status"></p><table><thead><tr><th>Région</th><th>Effet</th><th>État</th><th>Objet</th><th>Où</th><th>Script</th><th>Dans la page</th><th>Détails</th></tr></thead><tbody id="b"></tbody></table><button id="p">Afficher la suite</button><p id="n"></p>
<script id="d" type="application/json">%DONNEES%</script><script>
const D = JSON.parse(document.getElementById('d').textContent), $ = i => document.getElementById(i), E = (t, x, ...k) => { const e = document.createElement(t); if (x !== null) e.textContent = x; e.append(...k); return e; };
const ET = D.etats, SG = ['●', '◐', '○', '–'], nb = l => Math.max(1, l[4].length), opt = (s, v, t) => { const o = E('option', t); o.value = v; s.append(o); };
opt($('r'), '', 'Toutes'); D.regions.forEach((r, i) => opt($('r'), i, r[0])); opt($('q'), '', 'Tous'); D.effets.forEach((q, i) => opt($('q'), i, q)); opt($('s'), '', 'Tous'); ET.forEach((s, i) => opt($('s'), i, SG[i] + ' ' + s));
if (!D.regions.some(r => r[1])) $('al').hidden = true;
try { const u = localStorage.getItem('scripts_oar_adresse'); if (u && $('a').value === D.defaut) $('a').value = u; } catch (_) {}   // l'adresse choisie dans la page est gardee
const voir = (r, p) => { const v = D.regions[r][1]; if (!v) return null; let x = p[0], z = -p[1]; for (let i = 0; i < v[1]; i++) [x, z] = [z, -x]; let c = [v[2], v[4]]; for (let i = 0; i < v[1]; i++) c = [c[1], -c[0]];
  return $('a').value.trim() + '?region=' + v[0] + '/' + v[0] + '#pos=' + [x - c[0], p[2] - v[3] + 1, z - c[1] + 3].map(q => q.toFixed(1)).join(',') + ',0&look=' + [x - c[0], p[2] - v[3], z - c[1]].map(q => q.toFixed(1)).join(','); };
let L = [], vu = 0;
function bilan() { const t = $('t'), T = D.effets.map(() => [0, 0, 0, 0, new Set()]), r = $('r').value; for (const l of D.lignes) if (r === '' || l[0] === +r) { T[l[1]][l[2]] += nb(l); T[l[1]][4].add(l[0]); }
  t.replaceChildren(E('tr', null, E('th', 'Effet'), ...ET.map((s, i) => E('th', SG[i] + ' ' + s)), E('th', 'Régions'))); const S = [0, 0, 0, 0];
  D.effets.forEach((q, i) => { if (!T[i][4].size) return; const b = E('button', q); b.className = 'l'; b.onclick = () => { $('q').value = i; $('s').value = ''; tri(); $('f').scrollIntoView(); }; t.append(E('tr', null, E('td', null, b), ...[0, 1, 2, 3].map(k => { S[k] += T[i][k]; const d = E('td', T[i][k] || ''); d.className = 'n'; return d; }), Object.assign(E('td', T[i][4].size), { className: 'n' }))); });
  t.append(E('tr', null, E('th', 'Total'), ...S.map(k => Object.assign(E('th', k), { style: 'text-align:right' })), E('th', ''))); }
function suite() { const f = document.createDocumentFragment(); for (const l of L.slice(vu, vu + 200)) { const ou = E('td', null), P = l[4];
    const pose = n => { P.slice(ou.childNodes.length ? 5 : 0, n).forEach((p, i) => { const t = p.map(Math.round).join(', '), h = voir(l[0], p); if (h) { const a = E('a', t); a.href = h; a.target = 'web3d'; a.title = 'Ouvrir la région devant cet objet'; ou.append(E('div', null, a)); } else ou.append(E('div', t)); }); };
    pose(5); if (P.length > 5) { const b = E('button', 'les ' + P.length + ' places'); b.onclick = () => { b.remove(); pose(P.length); }; ou.append(b); }
    const d = E('td', null); for (const x of l[6]) { const g = x.match(/https?:\/\/\S+/); if (g) { const a = E('a', x); a.href = g[0]; a.rel = 'noreferrer'; a.target = '_blank'; d.append(E('div', null, a)); } else d.append(E('div', x)); }
    const s = E('b', SG[l[2]] + ' ' + ET[l[2]]); s.className = 'e'; f.append(E('tr', null, E('td', D.regions[l[0]][0]), E('td', D.effets[l[1]]), E('td', null, s), E('td', l[3]), ou, E('td', l[5].join(', ')), E('td', D.dits[l[7]]), d)); }
  $('b').append(f); vu = Math.min(L.length, vu + 200); $('p').hidden = vu >= L.length; $('c').textContent = L.reduce((a, l) => a + nb(l), 0) + ' objet(s), ' + L.length + ' ligne(s)' + (vu < L.length ? ' ; ' + vu + ' affichées' : ''); }
function tri() { const r = $('r').value, q = $('q').value, s = $('s').value, m = $('m').value.trim().toLowerCase(); vu = 0; $('b').replaceChildren();
  L = D.lignes.filter(l => (r === '' || l[0] === +r) && (q === '' || l[1] === +q) && (s === '' || l[2] === +s) && (!m || [D.regions[l[0]][0], l[3], ...l[5], ...l[6]].join('\n').toLowerCase().includes(m))); suite(); }
$('r').onchange = () => { bilan(); tri(); }; $('q').onchange = $('s').onchange = tri; $('a').onchange = () => { try { localStorage.setItem('scripts_oar_adresse', $('a').value.trim()); } catch (_) {} tri(); }; let w; $('m').oninput = () => { clearTimeout(w); w = setTimeout(tri, 200); }; $('p').onclick = suite;
$('z').onclick = () => { for (const i of 'rqs') $(i).value = ''; $('m').value = ''; bilan(); tri(); };
$('n').textContent = D.regions.filter(r => r[2]).map(r => r[0] + ' : ' + r[2]).join(' ; '); bilan(); tri();
</script></body></html>"""


def page(res, adresse):
    effets, dits, lignes = sorted({x[0] for _, l, _, _ in res for x in l}, key=str.lower), {}, []
    rang = {t: i for i, t in enumerate(effets)}
    for k, (_, l, _, _) in enumerate(res):
        for t, e, objet, places, ns, d, dit in l:
            lignes.append([k, rang[t], e, objet, places, ns, d, dits.setdefault(dit, len(dits))])
    j = json.dumps({"etats": ETATS, "defaut": ADRESSE, "regions": [[n, v, note] for n, _, note, v in res], "effets": effets, "dits": list(dits), "lignes": lignes}, ensure_ascii=False, separators=(",", ":"))
    h = PAGE.replace("%DATE%", time.strftime("%d/%m/%Y à %H:%M")).replace("%ADRESSE%", adresse.replace("&", "&amp;").replace('"', "&quot;"))
    return h.replace("%DONNEES%", j.replace("<", "\\u003c"))


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("oars", nargs="?", help="dossier des OAR, ou un seul fichier (defaut : celui de la derniere fois)")
    ap.add_argument("--sortie", help="page a ecrire ; le CSV porte le meme nom (defaut : la derniere fois, sinon scripts_oar.html dans le dossier courant)")
    ap.add_argument("--region", default="", help="seulement les OAR dont le nom contient ce mot")
    ap.add_argument("--site", help="dossier du site : un lien par place, qui ouvre la region devant l'objet (defaut : la derniere fois)")
    ap.add_argument("--adresse", help="adresse du site pour ces liens (modifiable aussi dans la page ; defaut : la derniere fois, sinon " + ADRESSE + ")")
    ap.add_argument("--max", type=float, default=10000.0, help="hauteur au plus d'un objet garde par la conversion, en metres (comme oar2glb.py ; defaut : 10000)")
    ap.add_argument("--textes", default="", metavar="MOT", help="ecrit aussi le texte des scripts dont l'effet contient ce mot, 60 au plus, les plus repandus d'abord ; relit tous les OAR")
    ap.add_argument("--relire", action="store_true", help="relit tous les OAR, meme inchanges")
    a = ap.parse_args()
    try:
        with open(REGLAGES, encoding="utf-8") as f:
            avant = {k: v for k, v in json.load(f).items() if isinstance(v, str)}
    except (OSError, ValueError, AttributeError):
        avant = {}
    if not a.oars and not avant.get("oars"):
        sys.exit('[ERREUR] premiere fois : donner le dossier des OAR, par exemple python scripts_oar.py "P:\\chemin\\OAR" --site "P:\\chemin\\site"')
    if a.oars is None or os.path.isdir(a.oars):      # un seul fichier : rien n'est retenu
        for k in ("oars", "site", "sortie", "adresse"):
            v = getattr(a, k)
            setattr(a, k, avant.get(k) if v is None else os.path.abspath(v) if v and k != "adresse" else v)
        retenir = {k: getattr(a, k) for k in ("oars", "site", "sortie", "adresse") if getattr(a, k)}
        retenir["sortie"] = a.sortie = a.sortie or os.path.abspath("scripts_oar.html")
    else:
        retenir = None
    a.sortie, a.site, a.adresse = a.sortie or "scripts_oar.html", a.site or "", a.adresse or ADRESSE
    if not os.path.exists(a.oars):
        sys.exit("[ERREUR] introuvable : " + a.oars)
    if a.site and not os.path.isdir(a.site):
        sys.exit("[ERREUR] introuvable : " + a.site)
    l = [f for f in oars(a.oars) if a.region.lower() in os.path.basename(f).lower()]
    if not l:
        sys.exit("[ERREUR] aucun OAR dans " + a.oars)
    if retenir and retenir != avant:
        with open(REGLAGES, "w", encoding="utf-8") as f:
            json.dump(retenir, f, ensure_ascii=False, indent=1)
    print("OAR : %s\nSite : %s\nAdresse : %s\nPage : %s" % (a.oars, a.site or "(aucun lien)", a.adresse, a.sortie), flush=True)
    base = re.sub(r"\.html?$", "", os.path.abspath(a.sortie), flags=re.I)
    marque, faits, a_lire, textes = empreinte(), {}, [], {}
    nom_de = lambda f: re.sub(r"\.(?:oar|tgz|oar\.gz)$", "", os.path.basename(f), flags=re.I)
    garde = lambda f: os.path.join(base + ".cache", hashlib.sha256(os.path.abspath(f).encode("utf-8", "replace")).hexdigest()[:24] + ".json.gz")
    cles = {f: [os.path.basename(f), os.stat(f).st_size, os.stat(f).st_mtime_ns, marque, a.max] for f in l}
    for f in l:
        g = None if a.relire or a.textes else garde_lire(garde(f), cles[f])
        if g:
            faits[f] = (g[0], g[1], "")
        else:
            a_lire.append(f)
    if faits:
        print("%d OAR inchange(s), deja lu(s) ; %d a lire" % (len(faits), len(a_lire)), flush=True)
    if a_lire:
        with concurrent.futures.ProcessPoolExecutor(min(4, len(a_lire), max(1, (os.cpu_count() or 2) // 2))) as ex:
            attente = {ex.submit(lire_un, (f, a.max, a.textes)): f for f in a_lire}
            for i, q in enumerate(concurrent.futures.as_completed(attente), 1):
                f = attente[q]
                try:
                    r, ill, tx, err, sec = q.result()
                except Exception as x:            # processus arrete par le systeme (memoire)
                    r, ill, tx, err, sec = [], 0, {}, "erreur (%s : %s)" % (type(x).__name__, x), 0
                faits[f] = (r, ill, err)
                if err:
                    print("[%d/%d] %s : %s" % (i, len(a_lire), nom_de(f), err), flush=True)
                    continue
                garde_ecrire(garde(f), cles[f], r, ill)
                for t, (ns, n) in tx.items():
                    x = textes.setdefault(t, [ns, 0, set()])
                    x[1] += n
                    x[2].add(nom_de(f))
                n = [sum(max(1, len(x[3])) for x in r if x[1] == e) for e in range(4)]
                print("[%d/%d] %s : repris %d, en partie %d, non repris %d, sans objet %d (%.0f s)" % (i, len(a_lire), nom_de(f), *n, sec), flush=True)
    res = []
    for f in l:
        r, ill, err = faits[f]
        res.append((nom_de(f), r, err or ("%d objet(s) illisible(s)" % ill if ill else ""), region_du_site(a.site, f) if a.site and not err else None))
    with open(base + ".html", "w", encoding="utf-8", newline="\n") as f:
        f.write(page(res, a.adresse))
    with open(base + ".csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Region", "Effet", "Etat", "Objet", "Places (X, Y, Z)", "Script", "Dans la page", "Details"])
        sur = lambda s: "'" + s if s and s[0] in "=+-@" else s      # un tableur ne doit pas prendre un nom pour une formule
        for nom, r, _, _ in res:
            for t, e, objet, places, ns, d, dit in r:
                w.writerow([sur(nom), t, ETATS[e], sur(objet), " | ".join("%d, %d, %d" % tuple(round(v) for v in p) for p in places), sur(", ".join(ns)), dit, sur(" | ".join(d))])
    print("\nEcrit : %s et %s" % (os.path.abspath(base + ".html"), os.path.abspath(base + ".csv")))
    if a.textes:
        with open(base + ".txt", "w", encoding="utf-8", newline="\n") as f:
            for t, (ns, n, rs) in sorted(textes.items(), key=lambda x: -x[1][1])[:60]:
                f.write("===== %s : %d objet(s), %d region(s)\n%s\n\n" % (ns, n, len(rs), t))
        print("        %s : %d texte(s) sur %d" % (os.path.abspath(base + ".txt"), min(60, len(textes)), len(textes)))


if __name__ == "__main__":
    main()
