# -*- coding: utf-8 -*-
"""Liste, region par region, ce que la conversion d'un OAR laisse de cote : objets dont le script fait quelque chose que la page ne reprend pas (1.16.11). Ne modifie rien, ne lance pas convoar.

Usage : python laisse_de_cote.py "dossier_des_oar" [--sortie "laisse_de_cote.html"] [--region MOT]
Un fichier .oar ou .tgz seul est accepte aussi. Les sous-dossiers sont lus ; les dossiers X-GLTF sont sautes.

Pour chaque objet : ce que fait son script, sa place dans OpenSim (X, Y, Z), les adresses ou les destinations ecrites dans le script, et ce qu'on peut faire dans la page a la place
(portail, zone lien, zone radio, zone video, tableau en diaporama...). Les parcelles sont lues aussi : musique et media de la parcelle. Ecrit une page HTML a ouvrir dans le navigateur,
et a cote le meme tableau en CSV (separateur point-virgule, pour un tableur). Les scripts sont lus, pas executes : un script qui contient une fonction sans s'en servir est cite quand meme.
Les portes sans mouvement et les sons laisses sont dits par oar2glb.py pendant la conversion ; ils ne sont pas ici.
"""
import argparse
import csv
import html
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

# (cle, titre, ce que la page propose, condition sur le code, details cherches)
GENRES = [
    ("tp", "Téléporteurs", "portail (zone portail) vers la région, ou portail interne dans la même région", re.compile(r"\b(?:osTeleportAgent|llTeleportAgent\w*|osTeleportOwner|llMapDestination)\s*\("), "dest"),
    ("lien", "Liens vers une page web", "zone lien (URL) sur l'objet", re.compile(r"\bllLoadURL\s*\("), "url"),
    ("media", "Radio, vidéo, média", "zone radio, zone musique ou zone vidéo", re.compile(r"\b(?:llSetPrimMediaParams|llSetLinkMedia|llParcelMediaCommandList|osSetParcelMediaURL|osSetParcelMusicURL|llSetParcelMusicURL)\s*\("), "url"),
    ("images", "Diaporamas et panneaux qui changent", "tableau (zone image) en diaporama", None, "images"),
    ("dessin", "Images dessinées par le script", "tableau (zone image) avec une image fixe", re.compile(r"\bosSetDynamicTexture\w*\s*\("), "url"),
    ("pnj", "Personnages (PNJ)", "rien pour l'instant", re.compile(r"\bosNpcCreate\s*\("), ""),
    ("anim", "Danses, poses et animations", "le siège est repris (S'asseoir), pas la pose ni la danse", re.compile(r"\b(?:llStartAnimation|osAvatarPlayAnimation)\s*\("), "anims"),
    ("vehicule", "Véhicules", "Conduire (J), sur n'importe quel objet", re.compile(r"\bllSetVehicleType\s*\("), ""),
    ("don", "Vendeurs et distributeurs", "zone lien vers une page, ou panneau", re.compile(r"\b(?:llGiveInventory|llGiveInventoryList|llGiveMoney|llSetPayPrice)\s*\(|\bmoney\s*\(\s*key"), "objets"),
    ("rez", "Objets qui en font apparaître d'autres", "rien pour l'instant ; ce qui apparaît n'est pas dans la région", re.compile(r"\b(?:llRezObject|llRezAtRoot)\s*\("), "objets"),
    ("accueil", "Messages d'accueil et détecteurs", "zone texte, ou message d'arrivée", None, "phrases"),
    ("menu", "Menus au clic", "zone lien ou panneau, selon ce que faisait le menu", None, "phrases"),
    ("clic", "Objets qui réagissent au clic", "rien pour l'instant", None, "effets"),
]
TOUCHE = re.compile(r"\btouch(?:_start|_end)?\s*\(")
EFFETS = [("bruit", re.compile(r"\b(?:ll|os)(?:Play|Trigger|Loop)Sound\w*\s*\(")), ("couleur", re.compile(r"\bllSet(?:Link)?Color\s*\(|\bPRIM_COLOR\b")), ("apparition ou disparition", re.compile(r"\bllSet(?:Link)?Alpha\s*\(")),
          ("taille", re.compile(r"\bllSetScale\s*\(|\bPRIM_SIZE\b")), ("lumière allumée ou éteinte", re.compile(r"\bPRIM_(?:POINT_LIGHT|FULLBRIGHT|GLOW)\b")), ("particules (fumée, eau, feu)", re.compile(r"\bll(?:Link)?ParticleSystem\s*\(")),
          ("message", re.compile(r"\bll(?:Say|Shout|Whisper)\s*\(\s*(?:0|PUBLIC_CHANNEL)\s*,|\bll(?:RegionSayTo|InstantMessage)\s*\("))]
TITRES = {g[0]: g[1] for g in GENRES}
TITRES["parcelle"] = "Musique et média des parcelles"
FAIRE = {g[0]: g[2] for g in GENRES}
FAIRE["parcelle"] = "zone radio ou zone vidéo"
ORDRE = ["parcelle"] + [g[0] for g in GENRES]


def sans_commentaires(s):
    return COMMENTAIRE.sub(lambda m: m.group(1) or " ", s)


def genres(code, nb_images):
    """cles des GENRES que ce script (sans commentaires) concerne"""
    out = [g[0] for g in GENRES if g[3] is not None and g[3].search(code)]
    if nb_images > 1 and re.search(r"\b(?:llSetTexture|llSetLinkTexture)\s*\(|\bPRIM_TEXTURE\b", code) and re.search(r"\b(?:timer|touch_start|touch_end|touch)\s*\(", code):
        out.append("images")
    if re.search(r"\b(?:llSensorRepeat|osGetAvatarList|llGetAgentList|collision_start)\b", code) and re.search(r"\b(?:llInstantMessage|llRegionSayTo|llSay\s*\(\s*(?:0|PUBLIC_CHANNEL)\s*,|llDialog)\b", code) and not out:
        out.append("accueil")
    if not out and TOUCHE.search(code) and not oar2glb.PORTE_BOUGE.search(code):      # 1.16.12 : une porte est reprise par la conversion
        if re.search(r"\bllDialog\s*\(", code):
            out.append("menu")
        elif effets(code):
            out.append("clic")
    return out


def effets(code):
    """1.16.12 : ce qu'un clic change, en clair"""
    return [nom for nom, r in EFFETS if r.search(code)]


def details(sorte, code, part, notes):
    """ce qui aide a refaire l'objet : destinations, adresses, noms des images, des objets donnes, des animations"""
    noms = lambda ty: [n for n, _, t in part.get("inv") or [] if t == ty]
    chaines = [c.replace('\\"', '"').strip() for c in CHAINE.findall(code)]
    textes = chaines + [l.strip() for a in [a for _, a, t in part.get("inv") or [] if t == 7] for l in (notes.get(a) or "").splitlines()] + [part.get("desc") or ""]
    if sorte == "dest":
        l = [t for t in textes if DEST.match(t)]
    elif sorte == "url":
        l = [u for t in textes for u in URL.findall(t) if not re.search(r"//(?:www\.)?(?:creativecommons|gnu|opensimulator|wiki\.secondlife)\.", u)]
    elif sorte == "images":
        l = noms(0)
    elif sorte == "anims":
        l = noms(20)
    elif sorte == "objets":
        l = noms(6) + noms(7) + noms(3)
    elif sorte == "effets":
        l = effets(code) + [n for n in noms(1)]
    elif sorte == "phrases":
        l = [c for c in chaines if " " in c and len(c) > 11]
    else:
        l = []
    vus = []
    for x in l:
        if x and x not in vus:
            vus.append(x)
    return vus[:6] + (["… et %d autres" % (len(vus) - 6)] if len(vus) > 6 else [])


def lire(chemin):
    """[(cle, objet, [places], [details])] d'un OAR, en un seul passage"""
    objets, scripts, notes, lignes, illisibles = [], {}, {}, [], 0
    with tarfile.open(chemin, "r:*") as t:
        for m in t:
            if not m.isfile():
                continue
            if m.name.startswith("objects/") and m.name.endswith(".xml"):
                b = t.extractfile(m).read()
                if b"<TaskInventoryItem>" not in b:
                    continue                      # rien dans l'inventaire : pas de script
                try:
                    p = oar2glb.parse_object(oar2glb.xml_caracteres_valides(b))
                except Exception:                 # un objet illisible n'arrete pas la liste
                    illisibles += 1
                    continue
                if p and p[0].get("gpos"):
                    objets.append(p)
            elif m.name.startswith("assets/") and m.name.endswith("_script.lsl") and m.size <= 524288:
                scripts[m.name[7:43].lower()] = sans_commentaires(t.extractfile(m).read().decode("utf-8", "replace"))
            elif m.name.startswith("assets/") and m.name.endswith("_notecard.txt") and m.size <= 65536:
                c = re.search(r"Text length \d+\r?\n(.*)\}\s*\0?$", t.extractfile(m).read().decode("utf-8", "replace"), re.S)
                if c:
                    notes[m.name[7:43].lower()] = c.group(1)
            elif m.name.startswith("landdata/") and m.name.endswith(".xml"):
                try:
                    r = ET.fromstring(oar2glb.xml_caracteres_valides(t.extractfile(m).read()))
                except ET.ParseError:
                    continue
                v = {e.tag: (e.text or "").strip() for e in r.iter()}
                for tag, quoi in (("MusicURL", "musique : "), ("MediaURL", "média : ")):
                    if URL.match(v.get(tag, "")):
                        lignes.append(("parcelle", v.get("Name") or "parcelle", [], [quoi + v[tag]]))
    par = {}
    for parts in objets:
        nom, g = (parts[0].get("name") or "?").strip() or "?", parts[0]["gpos"]
        trouve = {}
        for p in parts:
            images = sum(1 for _, _, ty in p.get("inv") or [] if ty == 0)
            for _, a, ty in p.get("inv") or []:
                code = scripts.get(a) if ty == 10 else None
                for k in genres(code, images) if code else []:
                    d = trouve.setdefault(k, [])
                    d += [x for x in details(next(q[4] for q in GENRES if q[0] == k), code, p, notes) if x not in d]
        for k, d in trouve.items():
            par.setdefault((k, nom, tuple(d[:8])), []).append(tuple(round(v) for v in g))
    lignes += [(k, nom, places, list(d)) for (k, nom, d), places in par.items()]
    lignes.sort(key=lambda x: (ORDRE.index(x[0]), x[1].lower()))
    return lignes, illisibles


def oars(chemin):
    if os.path.isfile(chemin):
        return [chemin]
    out = []
    for d, ds, fs in os.walk(chemin):
        ds[:] = sorted(x for x in ds if not x.upper().endswith("-GLTF"))
        out += [os.path.join(d, f) for f in sorted(fs) if f.lower().endswith((".oar", ".tgz", ".oar.gz"))]
    return out


def page(res):
    e = lambda s: html.escape(str(s))
    lie = lambda s: re.sub(r"https?://[^\s<]+", lambda m: '<a href="%s" rel="noreferrer">%s</a>' % (m.group(0), m.group(0)), e(s))
    tot = {k: [sum(max(1, len(x[2])) for _, l, _ in res for x in l if x[0] == k), sum(any(x[0] == k for x in l) for _, l, _ in res)] for k in ORDRE}
    o = ['<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Ce que la conversion laisse de côté</title><style>',
         "body{font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:24px auto;padding:0 16px;color:#111;background:#fff}table{border-collapse:collapse;width:100%;margin:8px 0 20px}td,th{border:1px solid #999;padding:5px 8px;text-align:left;vertical-align:top}th{background:#eee}"
         "summary{font-weight:bold;cursor:pointer;padding:6px 0}td{overflow-wrap:anywhere}input{font:inherit;padding:6px 10px;width:min(420px,90%)}</style></head><body><h1>Ce que la conversion laisse de côté</h1>",
         "<p>Écrit le %s par laisse_de_cote.py. Les places sont celles d'OpenSim (X, Y, Z). Les scripts sont lus, pas exécutés.</p>" % time.strftime("%d/%m/%Y à %H:%M"),
         "<table><tr><th>Quoi</th><th>Objets</th><th>Régions</th><th>Dans la page</th></tr>"]
    o += ["<tr><td>%s</td><td>%d</td><td>%d</td><td>%s</td></tr>" % (e(TITRES[k]), tot[k][0], tot[k][1], e(FAIRE[k])) for k in ORDRE if tot[k][0]]
    o.append('</table><p><input id="f" placeholder="Chercher une région, un objet, une adresse" aria-label="Chercher"></p>')
    for nom, l, note in res:
        n = sum(max(1, len(x[2])) for x in l)
        o.append("<details><summary>%s : %s</summary>" % (e(nom), e(note) if note and not l else "%d objet(s)%s" % (n, " ; " + e(note) if note else "") if l else "rien"))
        if l:
            o.append("<table><tr><th>Quoi</th><th>Objet</th><th>Place</th><th>Détails</th></tr>")
            for k, objet, places, d in l:
                pl = " ; ".join("%d, %d, %d" % p for p in places[:4]) + (" ; … (%d en tout)" % len(places) if len(places) > 4 else "")
                o.append("<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (e(TITRES[k]), e(objet), pl, "<br>".join(lie(x) for x in d)))
            o.append("</table>")
        o.append("</details>")
    o.append("""<script>document.getElementById('f').oninput = ev => { const m = ev.target.value.trim().toLowerCase(); for (const d of document.querySelectorAll('details')) { const r = d.querySelector('summary').textContent.toLowerCase().includes(m); let vu = false;
for (const t of d.querySelectorAll('tr')) { if (t.querySelector('th')) continue; const ok = !m || r || t.textContent.toLowerCase().includes(m); t.hidden = !ok; vu = vu || ok; } d.hidden = !!m && !r && !vu; d.open = !!m && vu; } };</script></body></html>""")
    return "\n".join(o)


def main():
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("oars", help="dossier des OAR, ou un seul fichier")
    ap.add_argument("--sortie", default="laisse_de_cote.html", help="page a ecrire ; le CSV porte le meme nom (defaut : laisse_de_cote.html, dans le dossier courant)")
    ap.add_argument("--region", default="", help="seulement les OAR dont le nom contient ce mot")
    a = ap.parse_args()
    if not os.path.exists(a.oars):
        sys.exit("[ERREUR] introuvable : " + a.oars)
    l = [f for f in oars(a.oars) if a.region.lower() in os.path.basename(f).lower()]
    if not l:
        sys.exit("[ERREUR] aucun OAR dans " + a.oars)
    res = []
    for i, f in enumerate(l, 1):
        nom, t0 = re.sub(r"\.(?:oar|tgz|oar\.gz)$", "", os.path.basename(f), flags=re.I), time.time()
        try:
            r, ill = lire(f)
            res.append((nom, r, "%d objet(s) illisible(s)" % ill if ill else ""))
            print("[%d/%d] %s : %d objet(s) (%.0f s)" % (i, len(l), nom, sum(max(1, len(x[2])) for x in r), time.time() - t0), flush=True)
        except ERR_ARCHIVE as x:
            res.append((nom, [], "OAR illisible (%s)" % x))
            print("[%d/%d] %s : ILLISIBLE (%s)" % (i, len(l), nom, x), flush=True)
    base = re.sub(r"\.html?$", "", a.sortie, flags=re.I)
    with open(base + ".html", "w", encoding="utf-8", newline="\n") as f:
        f.write(page(res))
    with open(base + ".csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Region", "Quoi", "Objet", "Places (X, Y, Z)", "Details", "Dans la page"])
        sur = lambda s: "'" + s if s and s[0] in "=+-@" else s      # un tableur ne doit pas prendre un nom pour une formule
        for nom, r, _ in res:
            for k, objet, places, d in r:
                w.writerow([sur(nom), TITRES[k], sur(objet), " | ".join("%d, %d, %d" % p for p in places), sur(" | ".join(d)), FAIRE[k]])
    print("\nEcrit : %s et %s" % (os.path.abspath(base + ".html"), os.path.abspath(base + ".csv")))


if __name__ == "__main__":
    main()
