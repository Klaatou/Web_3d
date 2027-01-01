#!/usr/bin/env python3
"""Regie du DJ (1.14.18) : enchaine les morceaux d'un dossier local comme « live » d'une zone musique, sans cliquer a chaque morceau.

Pour chaque morceau, dans l'ordre alphabetique (nombres compris comme des nombres) :
  1. copie le fichier dans le dossier du site (--publish), sous un nom qui alterne : dj-a.mp3, dj-b.mp3, dj-a.mp3... (un fichier n'est jamais remplace pendant qu'on le joue) ;
  2. dit au serveur de presence (message sync, avec la cle du salon) de lancer le live de la zone, avec l'adresse du fichier (--url-base) et sa duree (lue dans le fichier) ;
  3. attend la fin du morceau, moins --overlap secondes (1 par defaut : le suivant demarre un peu avant la fin, pour limiter le trou), et passe au suivant.
Le live du DJ (dossier de la zone) en cours est mis de cote, fige a sa position, quand la regie lance son premier morceau (option « over » du message sync) ; la regie finie
(ou Ctrl+C), il revient en pause a la meme position (message restore) : le DJ clique Reprendre. S'il n'y avait pas de live, la liste d'attente de la zone reprend. --remplacer : l'ancien comportement
(le live du DJ est remplace, il ne revient pas). Si le DJ clique Arreter, tout s'arrete, y compris ce qui etait mis de cote.

La zone doit etre une zone musique avec "live": true (le DJ donne l'adresse : ici, c'est la regie) ; la page qui joue doit etre servie en https si le fichier l'est.
La voix du DJ (mode orateur) se fait a part, dans la fenetre Voix de la page ; la regie n'y touche pas.

1.15.45 : COMMANDES (memes ordres que la fenetre DJ de la page, avec la cle du salon) : --cmd "..." (repetable), --scenario FICHIER, --interactif. Pas de dossier de morceaux, pas de --zone.
Une commande par ligne (# commentaire) ; les noms de zone sont ceux des zones du site :
  light ZONE on|off            projecteur allume / eteint (aussi : allumer, eteindre)
  light Z1,Z2,Z3 on|off        plusieurs projecteurs d'un seul ordre (1.15.70 ; 64 au plus, sans espace)
  light @GROUPE on|off         les projecteurs d'un groupe (cle group des zones ; il faut --zones NOM.zones.json, fichier ou adresse http(s))
  light CIBLE color red strength 200 sweep on speed 3      reglages d'un projecteur, d'une liste ou d'un groupe (1.17.26 ; serveur 1.17.23 ou plus), un ou plusieurs a la suite :
                               color (white, warm, orange, red, green, blue, purple, pink, ou RRGGBB), strength (5 a 2000 %), sweep on|off|reset, speed (0.05 a 50 m/s) ; sweep et speed : --zones
  light CIBLE reset            rend les reglages du createur
  light @os on|off             les lumieres de l'OAR (NOM.lights.json), un seul interrupteur pour toutes (1.15.85 ; sans --zones ; le groupe os est reserve)
  night on|off                 nuit imposee a tous les visiteurs (on), ou jour rendu au choix de chacun (off) (1.15.87)
  radio ZONE on|off            radio sans stream : on = remise, off = coupee (aussi : remettre, couper)
  perm ZONE start|stop         liste commune d'une zone musique (attente) ou d'un ecran video (aussi : attente, video ; lancer, arreter)
  live ZONE pause|resume|stop  live en cours d'une zone musique (aussi : reprendre, arreter)
  mute on|off                  micros du public coupes / rendus (il faut un orateur ou un DJ dans le salon ; aussi : couper, rendre)
  wait SECONDES                attend (scenario et --cmd)
Un scenario s'arrete a la premiere erreur (ligne indiquee) ; en --interactif l'erreur est affichee et on continue (help, quit).
  python regie.py --server ws://127.0.0.1:8765 --room SALON --cmd "light projo1 off" --cmd "perm ecran start"
  python regie.py --server ws://127.0.0.1:8765 --room SALON --scenario spectacle.txt
  python regie.py --server ws://127.0.0.1:8765 --room SALON --zones region.zones.json --cmd "light @scene off"
  python regie.py --server ws://127.0.0.1:8765 --room SALON --interactif

Usage :
  python regie.py --server ws://127.0.0.1:8765 --room SALON --zone scene --dir "C:\\Musique\\live" --publish "C:\\Sites\\region\\live" --url-base https://MON-SITE/region/live
  --key CLE         la cle du salon (a defaut : variable WEB3D_KEY, sinon elle est demandee sans s'afficher) ; elle n'est jamais ecrite
  --overlap S       secondes de recouvrement entre deux morceaux (0 a 10, defaut 1)
  --loop            recommence au premier morceau apres le dernier
  --from N          commence au morceau numero N de la liste (1 = le premier)
  --dry-run         montre la liste, les durees et les adresses, ne copie rien et ne se connecte pas
Prerequis : pip install websockets ; dist/glb2html.py a cote de ce script (ou dans ../dist) pour lire les durees (wav, flac, ogg, opus, mp3, m4a).
Non essaye : un vrai hebergeur distant, les mp3 dans un navigateur, Windows."""
import argparse, asyncio, getpass, json, math, os, pathlib, re, secrets, shutil, sys, time
from urllib.parse import quote

ICI = pathlib.Path(__file__).resolve().parent
EXTS = (".mp3", ".ogg", ".oga", ".opus", ".wav", ".m4a", ".flac")


def durees_module():
    """glb2html.py (dist) : sa fonction audio_duration lit les durees sans outil externe"""
    for d in (ICI, ICI.parent / "dist", ICI.parent):
        if (d / "glb2html.py").exists():
            sys.path.insert(0, str(d))
            try:
                import glb2html
                return glb2html
            except Exception:
                sys.path.pop(0)
    return None


def cle_tri(nom):
    """alphabetique sans tenir compte des majuscules, nombres comparés comme des nombres (comme --audio-list)"""
    return [(0, int(p), "") if p.isdigit() else (1, 0, p.lower()) for p in re.split(r"(\d+)", nom) if p != ""]


def plan(dossier, mod):
    """[(chemin, nom, duree)] ; ValueError avec la liste des fichiers dont la duree n'a pas pu etre lue"""
    noms = sorted((f for f in os.listdir(dossier) if f.lower().endswith(EXTS) and not f.startswith(".") and os.path.isfile(os.path.join(dossier, f))), key=cle_tri)
    sortie, illisibles = [], []
    for n in noms:
        d = mod.audio_duration(os.path.join(dossier, n)) if mod else None
        if not d or d <= 0:
            illisibles.append(n)
        else:
            sortie.append((os.path.join(dossier, n), n, float(d)))
    if illisibles:
        raise ValueError("duree illisible : " + ", ".join(illisibles))
    return sortie


def nom_publie(i, nom):
    return ("dj-a" if i % 2 == 0 else "dj-b") + os.path.splitext(nom)[1].lower()


def publier(src, dossier, nom):
    os.makedirs(dossier, exist_ok=True)
    tmp = os.path.join(dossier, nom + ".tmp")
    shutil.copyfile(src, tmp)
    os.replace(tmp, os.path.join(dossier, nom))      # remplacement d'un coup : jamais un fichier a moitie copie


class Etat:
    """1.17.26 : reglages des projecteurs dans le salon, d'apres l'accueil puis les messages lightset ; ecart : horloge du serveur moins la notre"""

    def __init__(self, accueil):
        l = accueil.get("lightset")
        self.connu, self.lset = isinstance(l, list), {}
        self.ecart = (accueil["now"] if isinstance(accueil.get("now"), (int, float)) else time.time()) - time.time()
        self.suivre(l)

    def suivre(self, l):
        for x in l if isinstance(l, list) else []:
            if isinstance(x, dict) and isinstance(x.get("zone"), str):
                e = {k: x[k] for k in ("c", "i", "b") if x.get(k) is not None}
                if e:
                    self.lset[x["zone"]] = e
                else:
                    self.lset.pop(x["zone"], None)


class Suivi:
    """la connexion, qui tient Etat a jour au passage"""

    def __init__(self, ws, etat):
        self.ws, self.etat = ws, etat

    def __getattr__(self, n):
        return getattr(self.ws, n)

    async def recv(self):
        t = await self.ws.recv()
        if isinstance(t, str) and '"lightset"' in t:
            try:
                m = json.loads(t)
                if m.get("t") == "lightset":
                    self.etat.suivre(m.get("l"))
            except ValueError:
                pass
        return t


async def connecter(args):
    import websockets
    ws = await websockets.connect(args.server, max_size=2 ** 20)
    await ws.send(json.dumps({"t": "hello", "room": args.room, "name": "Regie", "uid": secrets.token_hex(12), "spectator": True}))
    fin = time.monotonic() + 10
    while time.monotonic() < fin:
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), 10))
        except asyncio.TimeoutError:
            break
        if m.get("t") == "welcome":
            args.etat = Etat(m)
            return Suivi(ws, args.etat)
    raise RuntimeError("pas de reponse du serveur de presence (welcome)")


async def ordre(ws, args, cle, op, liste="live", **extra):
    """envoie un ordre sync ; rend (True, reponse) ou (False, raison)"""
    await ws.send(json.dumps(dict({"t": "sync", "zone": args.zone, "list": liste, "op": op, "key": cle}, **extra)))
    fin = time.monotonic() + 6
    while time.monotonic() < fin:
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), max(0.05, fin - time.monotonic())))
        except asyncio.TimeoutError:
            break
        if m.get("t") == "syncerr" and m.get("zone") == args.zone:
            return False, m.get("why", "?")
        if m.get("t") == "sync" and m.get("zone") == args.zone and m.get("list") == liste and (op == "restore" or (op == "stop") == bool(m.get("off"))):
            return True, m
    return False, "pas de reponse"


def fin_de(m):
    """moment (horloge locale) ou le live finit, d'apres le dernier message du serveur ; None s'il est en pause"""
    if m.get("pause") is not None:
        return None
    return time.monotonic() + (m["t0"] + m["len"] - m["now"])


async def attendre(ws, args, rep, recouvrement):
    """attend la fin du morceau (moins le recouvrement) en suivant les ordres du DJ : pause (on attend), reprise (la fin est decalee comme sur le serveur).
    Rend « fin » (passer au suivant), « arret » (le DJ a arrete le live) ou « autre » (un autre lancement a pris la place du notre)."""
    fin = fin_de(rep)
    while True:
        delai = None if fin is None else fin - recouvrement - time.monotonic()
        if delai is not None and delai <= 0:
            return "fin"
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), delai))
        except asyncio.TimeoutError:
            return "fin"
        except Exception:      # connexion perdue : on attend le reste du temps, la reconnexion se fait au morceau suivant
            if fin is not None:
                await asyncio.sleep(max(0.0, fin - recouvrement - time.monotonic()))
            return "fin"
        if m.get("t") == "sync" and m.get("zone") == args.zone and m.get("list") == "live":
            if m.get("off"):
                return "arret"
            if m.get("v") != rep.get("v") or m.get("url") != rep.get("url"):
                return "autre"
            fin = fin_de(m)


async def jouer(args, morceaux, cle):
    ws = await connecter(args)
    ordre_fin = fini = False
    try:
        i = tour = args.from_n - 1      # tour (1.17.10) : ne repart pas de zero en boucle : avec un nombre impair de morceaux, le nom du fichier qui joue revenait
        while True:
            if i >= len(morceaux):
                if not args.loop:
                    break
                i = 0
            src, nom, duree = morceaux[i]
            pub = nom_publie(tour, nom)
            publier(src, args.publish, pub)
            url = args.url_base.rstrip("/") + "/" + quote(pub)
            if ws.close_code is not None:      # connexion perdue : on se reconnecte avant le morceau
                ws = await connecter(args)
            debut = time.monotonic()
            ok, rep = await ordre(ws, args, cle, "start", len=duree, url=url, **({} if args.remplacer else {"over": True}))
            if not ok:
                print("[ERREUR] le serveur refuse le lancement : " + str(rep) + (" (cle du salon refusee)" if rep == "key" else ""))
                return 1
            print("[%d/%d] %s  %s  %s" % (i + 1, len(morceaux), time.strftime("%H:%M:%S"), nom, ("%d:%02d" % divmod(int(round(duree)), 60))))
            suivant = morceaux[i + 1] if i + 1 < len(morceaux) else (morceaux[0] if args.loop else None)
            if suivant:      # prepare le fichier suivant sous l'autre nom pendant que celui-ci joue
                publier(suivant[0], args.publish, nom_publie(tour + 1, suivant[1]))
            fin = await attendre(ws, args, rep, args.overlap if suivant else 0.0)
            if fin != "fin":
                print("[arret] " + ("le DJ a arrete le live" if fin == "arret" else "un autre live a pris la place"))
                return 0
            i, tour = i + 1, tour + 1
            if i >= len(morceaux) and not args.loop:
                break
        fini = True
        print("[fin] dernier morceau fini : " + ("la liste d'attente reprend" if args.remplacer else "le live du DJ revient en pause (Reprendre), sinon la liste d'attente reprend"))
        return 0
    except asyncio.CancelledError:
        ordre_fin = True
        raise
    finally:
        if (ordre_fin or fini) and ws.close_code is None:
            try:
                await ordre(ws, args, cle, "stop" if args.remplacer else "restore")
            except Exception:
                pass
        await ws.close()


# ---- 1.15.45 : commandes de la fenetre DJ (projecteurs, radios, listes communes, live, micros) ----
PAUSE_CMD = 0.35      # le serveur espace les demandes d'un meme client (0,2 s)
ON = {"on", "allumer", "remettre", "start", "lancer", "resume", "reprendre", "rendre"}
OFF = {"off", "eteindre", "couper", "stop", "arreter", "pause"}


def slug(s):
    """comme les identifiants et les groupes des zones (gen_tpl.py _slug) : minuscules, chiffres, - et _, 40 caracteres"""
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9_-]+", "-", str(s or "").lower()))[:40]


COULEURS = {"white": "#ffffff", "blanc": "#ffffff", "warm": "#ffd9a0", "chaud": "#ffd9a0", "orange": "#ff9a3c", "red": "#ff2020", "rouge": "#ff2020", "green": "#20ff40", "vert": "#20ff40",
            "blue": "#3060ff", "bleu": "#3060ff", "purple": "#a040ff", "violet": "#a040ff", "pink": "#ff50b0", "rose": "#ff50b0"}
PAUSE_LSET = 0.13      # 1.17.26 : le serveur espace ces demandes de 0,1 s


def sans_commentaire(t):
    """« # » commence un commentaire, sauf devant un code de couleur (color #ff2020)"""
    return re.sub(r"(\b(?:color|couleur)\s+)#([0-9a-fA-F]{6})(?=\s|$)", r"\1\2", t).split("#", 1)[0].strip()


def reglages(mots):
    """1.17.26 : mots apres la cible -> {c, i, b, v} ou None (reset : reglages du createur) ; ValueError si incompris ; memes mots que les scenes de la page (lumLit, template.html)"""
    aide = "light CIBLE color NOM|RRGGBB | strength 5..2000 | sweep on|off|reset | speed 0.05..50 | reset"
    w = [x.lower() for x in mots]
    if w == ["reset"]:
        return None
    if not w or len(w) % 2:
        raise ValueError(aide)

    def nb(t, a, z):
        v = float(t) if re.fullmatch(r"\d+(\.\d+)?", t) else -1
        return v if a <= v <= z else None
    o = {}
    for k, v in zip(w[::2], w[1::2]):
        k = {"couleur": "color", "force": "strength", "balayage": "sweep", "vitesse": "speed"}.get(k, k)
        if k == "color":
            o["c"] = COULEURS.get(v) or ("#" + v if re.fullmatch(r"[0-9a-f]{6}", v) else None)
        elif k == "strength":
            n = nb(v[:-1] if v.endswith("%") else v, 5, 2000)
            o["i"] = n and n / 100
        elif k == "sweep":
            o["b"] = {"on": "go", "start": "go", "lancer": "go", "off": "stop", "stop": "stop", "arreter": "stop", "reset": "reset"}.get(v)
        elif k == "speed":
            o["v"] = nb(v, 0.05, 50)
        else:
            raise ValueError(aide)
    if not all(o.values()):
        raise ValueError(aide)
    return o


def bouge(cmd):
    """la commande touche au balayage : il faut connaitre la place et le trajet des projecteurs"""
    return bool(cmd and cmd[0] == "lightset" and cmd[2] and (cmd[2].get("v") or cmd[2].get("b") in ("go", "stop")))


def lire_lampes(src):
    """1.17.26 : les projecteurs de NOM.zones.json, {identifiant: zone nettoyee comme le fait la page} ; None sans glb2html.py"""
    mod = durees_module()
    zs = lire_zones(src)
    return {z["id"]: z for z in mod.clean_zones(zs, "private") if z.get("type") == "light"} if mod else None


def periode(z):
    """longueur, en metres, du tour complet d'un balayage : le trajet du createur (aller et retour, ou boucle), sinon le cercle autour du point vise (sweepBuild et sweepRond, core.js)"""
    p = z.get("lswp")
    if p:
        d = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        return (d + math.dist(p[-1], p[0]) if z.get("lloop") == "cycle" else 2 * d) or 1
    o = [z.get(k) or 0 for k in "xyz"]
    d = math.dist(z.get("laim") or [o[0], o[1] - 1, o[2]], o) or 1
    return 64 * min(6, max(0.5, d * 0.35)) * math.sin(math.pi / 32)


def entrees(ids, x, etat, lampes):
    """1.17.26 : les elements du message lightset. Le serveur ne connait pas les trajets : la place dans le tour est calculee ici, pour qu'un changement de vitesse ne fasse pas sauter la lumiere"""
    if x is None:
        return [{"zone": z, "off": True} for z in ids]
    rendu, t = [], time.time() + etat.ecart
    for i in ids:
        q, z, s, b = {"zone": i}, (lampes or {}).get(i, {}), etat.lset.get(i, {}).get("b"), x.get("b")
        q.update({k: x[k] for k in ("c", "i") if k in x})
        if b == "reset":
            q["b"] = None
        elif (b or x.get("v")) and (s or z.get("lswp") or b == "go"):
            v = s["v"] if s else z.get("lspd") or 2
            m = s["p"] + ((t - s["t"]) * v if s["on"] else 0) if s else t * v if z.get("lswp") else 0
            q["b"] = {"on": b == "go" if b else bool(not s or s["on"]), "v": x.get("v") or v, "p": round(m % periode(z), 3)}
        if len(q) > 1:
            rendu.append(q)
    return rendu


def lire_groupes(src):
    """1.15.70 : NOM.zones.json (fichier ou adresse http(s)) -> {groupe: [identifiants des projecteurs]}, dans l'ordre du fichier ; ValueError si illisible"""
    g = {}
    for z in lire_zones(src):
        if not isinstance(z, dict) or not (z.get("light") is True or z.get("type") == "light"):
            continue
        gr = z.get("group") if "group" in z else z.get("lgrp")
        zid = slug(z.get("id"))
        if isinstance(gr, str) and slug(gr) and zid:
            g.setdefault(slug(gr), [])
            if zid not in g[slug(gr)]:
                g[slug(gr)].append(zid)
    return g


def lire_zones(src):
    """la liste de NOM.zones.json (fichier ou adresse http(s)) ; ValueError si illisible"""
    try:
        if re.match(r"^https?://", src, re.I):
            from urllib.request import urlopen
            with urlopen(src, timeout=20) as r:
                texte = r.read().decode("utf-8-sig")
        else:
            texte = pathlib.Path(src).read_text(encoding="utf-8-sig")
        zs = json.loads(texte)
    except Exception as e:
        raise ValueError("--zones illisible : " + str(e))
    if isinstance(zs, dict):
        zs = zs.get("zones", [])
    if not isinstance(zs, list):
        raise ValueError("--zones : une liste de zones est attendue")
    return zs


def cibles(mot, groupes):
    """1.15.70 : ZONE, Z1,Z2 ou @GROUPE -> un identifiant (texte) ou une liste d'identifiants ; 1.15.85 : @os = lumieres de l'OAR (un seul interrupteur, sans --zones)"""
    if mot.startswith("@") and slug(mot[1:]) == "os":
        return "@os"
    if mot.startswith("@"):
        if groupes is None:
            raise ValueError("light @GROUPE : il faut --zones NOM.zones.json")
        n = slug(mot[1:])
        if n not in groupes:
            raise ValueError("groupe inconnu : " + mot[1:] + " (groupes : " + (", ".join(sorted(groupes)) or "aucun") + ")")
        zs = groupes[n]
    elif "," in mot:
        zs = []
        for x in mot.split(","):
            if x.strip() and x.strip() not in zs:
                zs.append(x.strip())
        if not zs:
            raise ValueError("light Z1,Z2 : aucune zone")
    else:
        return mot
    if len(zs) > 64:
        raise ValueError("64 projecteurs au plus par ordre (" + str(len(zs)) + ")")
    return zs


def analyser(ligne, groupes=None):
    """ligne -> (verbe, zone, action) ; ValueError(message) si la ligne est incomprise. Verbes : light, radio, perm (attente, video), live, mute, wait.
    1.15.70 : pour light, zone peut etre une liste (Z1,Z2 ou @GROUPE, groupes lus par lire_groupes)."""
    mots = ligne.split()
    if not mots:
        return None
    v = mots[0].lower()
    if v in ("attente", "video"):
        v = "perm"
    if v == "wait":
        try:
            n = float(mots[1])
        except (IndexError, ValueError):
            raise ValueError("wait SECONDES")
        if not (0 <= n <= 86400):
            raise ValueError("wait : de 0 a 86400 secondes")
        return ("wait", "", n)
    if v in ("day", "jour"):   # 1.17.34 : day on = jour impose a tous (@nuit eteint), meme dans une region de nuit ; off = choix de chacun
        a = mots[1].lower() if len(mots) == 2 else ""
        if a not in ("on", "off", "allumer", "eteindre"):
            raise ValueError("day on|off")
        return ("light", "@nuit", "off" if a in ("on", "allumer") else "on")
    if v in ("night", "nuit"):   # 1.15.87 : night on = nuit imposee a tous (@jour eteint), off = jour rendu au choix de chacun
        a = mots[1].lower() if len(mots) == 2 else ""
        if a not in ("on", "off", "allumer", "eteindre"):
            raise ValueError("night on|off")
        return ("light", "@jour", "off" if a in ("on", "allumer") else "on")
    if v == "mute":
        a = mots[1].lower() if len(mots) == 2 else ""
        if a not in ("on", "couper", "off", "rendre"):
            raise ValueError("mute on|off")
        return ("mute", "", a in ("on", "couper"))           # vrai : micros du public coupes
    if v == "light" and (len(mots) > 3 or (len(mots) == 3 and mots[2].lower() == "reset")):   # 1.17.26 : couleur, force, balayage
        zone = cibles(mots[1], groupes)
        if zone == "@os":
            raise ValueError("light @os : on ou off seulement")
        return ("lightset", zone if isinstance(zone, list) else [zone], reglages(mots[2:]))
    if v in ("light", "radio", "perm", "live"):
        if len(mots) != 3:
            raise ValueError(v + " ZONE action")
        zone, a = mots[1], mots[2].lower()
        if v == "live":
            if a not in ("pause", "resume", "reprendre", "stop", "arreter"):
                raise ValueError("live ZONE pause|resume|stop")
            return ("live", zone, {"reprendre": "resume", "arreter": "stop"}.get(a, a))
        if v == "perm":
            if a not in ("start", "lancer", "stop", "arreter"):
                raise ValueError("perm ZONE start|stop")
            return ("perm", zone, "start" if a in ("start", "lancer") else "stop")
        if a not in ON | OFF or a in ("pause", "resume", "reprendre", "rendre", "start", "stop", "lancer", "arreter"):
            raise ValueError(v + " ZONE on|off")
        if v == "light":
            zone = cibles(zone, groupes)
        elif zone.startswith("@") or "," in zone:
            raise ValueError("radio : une seule zone par ordre (les groupes sont pour light)")
        return (v, zone, "on" if a in ON else "off")
    raise ValueError("commande inconnue : " + v + " (light, radio, perm, live, mute, wait)")


async def envoyer(ws, msg, ok, err, delai=6):
    await ws.send(json.dumps(msg))
    fin = time.monotonic() + delai
    while time.monotonic() < fin:
        try:
            m = json.loads(await asyncio.wait_for(ws.recv(), max(0.05, fin - time.monotonic())))
        except asyncio.TimeoutError:
            break
        if err(m):
            return False, m.get("why", "?")
        if ok(m):
            return True, m
    return False, "pas de reponse"


async def executer(ws, args, cle, cmd):
    """execute une commande analysee ; rend (True, '') ou (False, raison)"""
    v, zone, a = cmd
    if v == "wait":
        await asyncio.sleep(a)
        return True, ""
    if v == "lightset":   # 1.17.26
        etat, lampes = args.etat, getattr(args, "lampes", None)
        if bouge(cmd) and lampes is None:
            return False, "sweep, speed : il faut --zones NOM.zones.json"
        if not etat.connu:
            return False, "pas de reponse (serveur de presence plus ancien que 1.17.23 ?)"
        l = entrees(zone, a, etat, lampes)
        if not l:
            return True, ""
        faits = {x["zone"] for x in l}

        def vus(m):
            if m.get("t") == "lightset":
                faits.difference_update(x.get("zone") for x in m.get("l") or [] if isinstance(x, dict))
            return not faits
        ok, r = await envoyer(ws, {"t": "lightset", "l": l, "key": cle}, vus, lambda m: m.get("t") == "lighterr" and m.get("zone") == l[0]["zone"])
        await asyncio.sleep(PAUSE_LSET)
        return ok, "" if ok else str(r) + (" (cle du salon refusee)" if r == "key" else "")
    if v == "light" and isinstance(zone, list):   # 1.15.70 : plusieurs projecteurs d'un seul message ; fini quand le salon a vu chacun d'eux
        reste = set(zone)

        def tous(m):
            if m.get("t") == "light" and m.get("zone") in reste and bool(m.get("off")) == (a == "off"):
                reste.discard(m.get("zone"))
            return not reste
        ok, r = await envoyer(ws, {"t": "light", "zones": zone, "op": a, "key": cle}, tous,
                              lambda m: m.get("t") == "lighterr" and m.get("zone") == zone[0])
        if not ok and r == "pas de reponse":
            r = "pas de reponse (serveur de presence plus ancien que 1.15.70 ?)"
    elif v in ("light", "radio"):
        t = "light" if v == "light" else "radiocut"
        ok, r = await envoyer(ws, {"t": t, "zone": zone, "op": a, "key": cle},
                              lambda m: m.get("t") == t and m.get("zone") == zone and bool(m.get("off")) == (a == "off"),
                              lambda m: m.get("t") == t + "err" and m.get("zone") == zone)
    elif v == "mute":
        ok, r = await envoyer(ws, {"t": "speaker", "key": cle, "mute": a},
                              lambda m: m.get("t") == "speaker" and bool(m.get("mute")) == a,
                              lambda m: m.get("t") == "speakererr")
    else:
        args.zone = zone
        ok, r = await ordre(ws, args, cle, a, "perm" if v == "perm" else "live")
    await asyncio.sleep(PAUSE_CMD)
    if not ok:
        return False, str(r) + (" (cle du salon refusee)" if r == "key" else (" (ni orateur ni DJ dans le salon)" if r == "nospeaker" else (" (plus de 64 projecteurs eteints dans le salon)" if r == "full" else "")))
    return True, ""


async def commandes(args, lignes_ini, cle, groupes=None):
    """lignes_ini : [(numero, texte)] des --cmd et du scenario ; puis, avec --interactif, les lignes tapees. Rend le code de sortie."""
    ws = await connecter(args)
    try:
        for n, texte in lignes_ini:
            texte = sans_commentaire(texte)
            try:
                cmd = analyser(texte, groupes)
            except ValueError as e:
                print("[ERREUR] ligne %d : %s" % (n, e))
                return 2
            if cmd is None:
                continue
            ok, why = await executer(ws, args, cle, cmd)
            print(("[ok] " + texte) if ok else "[ERREUR] ligne %d : %s : %s" % (n, texte, why))
            if not ok:
                return 1
        if args.interactif:
            loop = asyncio.get_running_loop()
            print("Regie interactive : help, quit. Une commande par ligne.")
            while True:
                try:
                    texte = await loop.run_in_executor(None, sys.stdin.readline)
                except Exception:
                    break
                if not texte:
                    break
                texte = sans_commentaire(texte)
                if texte in ("quit", "exit", "q"):
                    break
                if texte == "help":
                    print("light ZONE|Z1,Z2|@GROUPE on|off | light CIBLE color red strength 200 sweep on speed 3 | light CIBLE reset | radio ZONE on|off | perm ZONE start|stop | live ZONE pause|resume|stop | mute on|off | wait S | quit")
                    continue
                try:
                    cmd = analyser(texte, groupes)
                except ValueError as e:
                    print("[ERREUR] " + str(e))
                    continue
                if cmd is None:
                    continue
                if ws.close_code is not None:
                    ws = await connecter(args)
                ok, why = await executer(ws, args, cle, cmd)
                print(("[ok] " + texte) if ok else "[ERREUR] %s : %s" % (texte, why))
        return 0
    finally:
        await ws.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description="Regie du DJ : enchaine les morceaux d'un dossier comme live d'une zone musique")
    ap.add_argument("--server", required=True, help="adresse du serveur de presence (ws://... ou wss://...)")
    ap.add_argument("--room", required=True, help="le salon (valeur room de la page)")
    ap.add_argument("--zone", default="", help="l'identifiant de la zone musique (live: true) ; pas utilise par les commandes")
    ap.add_argument("--dir", default="", help="dossier local des morceaux")
    ap.add_argument("--publish", default="", help="dossier du site ou copier les morceaux")
    ap.add_argument("--url-base", default="", help="adresse web de ce dossier (https://...)")
    ap.add_argument("--cmd", action="append", default=[], help="commande (repetable) : light ZONE|Z1,Z2|@GROUPE on|off|reset|color C|strength N|sweep on/off/reset|speed V, radio ZONE on|off, perm ZONE start|stop, live ZONE pause|resume|stop, mute on|off, wait S")
    ap.add_argument("--scenario", default="", help="fichier de commandes, une par ligne (# commentaire)")
    ap.add_argument("--interactif", action="store_true", help="lit les commandes au clavier")
    ap.add_argument("--zones", default="", help="NOM.zones.json du site (fichier ou adresse http(s)) : groupes de projecteurs pour light @GROUPE, trajets pour sweep et speed")
    ap.add_argument("--key", default="", help="cle du salon (sinon WEB3D_KEY, sinon demandee)")
    ap.add_argument("--overlap", type=float, default=1.0)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--remplacer", action="store_true", help="remplace le live du DJ au lieu de le mettre de cote (il ne reviendra pas)")
    ap.add_argument("--from", dest="from_n", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd or args.scenario or args.interactif:      # 1.15.45 : mode commandes
        if args.dir or args.publish or args.url_base or args.zone:
            print("[ERREUR] commandes : ni --dir, ni --publish, ni --url-base, ni --zone (la zone est dans chaque commande)")
            return 2
        lignes = [(i + 1, t) for i, t in enumerate(args.cmd)]
        if args.scenario:
            try:
                lignes += [(i + 1, t) for i, t in enumerate(pathlib.Path(args.scenario).read_text(encoding="utf-8-sig").splitlines())]
            except OSError as e:
                print("[ERREUR] scenario illisible : " + str(e))
                return 2
        groupes = args.lampes = None
        if args.zones:      # 1.15.70
            try:
                groupes, args.lampes = lire_groupes(args.zones), lire_lampes(args.zones)
            except ValueError as e:
                print("[ERREUR] " + str(e))
                return 2
        for n, t in lignes:       # tout est verifie avant la premiere commande
            try:
                c = analyser(sans_commentaire(t), groupes)
                if bouge(c) and args.lampes is None:
                    raise ValueError("sweep, speed : il faut --zones NOM.zones.json" + (" et dist/glb2html.py" if args.zones else ""))
                if args.lampes is not None and c and c[0] == "lightset" and [z for z in c[1] if z not in args.lampes]:
                    raise ValueError("projecteur absent de --zones : " + ", ".join(z for z in c[1] if z not in args.lampes))
            except ValueError as e:
                print("[ERREUR] ligne %d : %s" % (n, e))
                return 2
            if args.dry_run and c and isinstance(c[1], list):
                print("  ligne %d : %s -> %s" % (n, sans_commentaire(t), ", ".join(c[1])))
        if args.dry_run:
            print("[essai] %d ligne(s) comprises, aucune connexion." % len(lignes))
            return 0
        cle = args.key or os.environ.get("WEB3D_KEY", "") or getpass.getpass("Cle du salon : ")
        if not cle:
            print("[ERREUR] cle du salon absente")
            return 2
        try:
            import websockets      # noqa: F401
        except ImportError:
            print("[ERREUR] pip install websockets")
            return 2
        try:
            return asyncio.run(commandes(args, lignes, cle, groupes))
        except KeyboardInterrupt:
            return 0
        except Exception as e:
            print("[ERREUR] " + str(e))
            return 1
    if args.zones:
        print("[ERREUR] --zones : seulement avec --cmd, --scenario ou --interactif")
        return 2
    for opt, nom in ((args.zone, "--zone"), (args.dir, "--dir"), (args.publish, "--publish"), (args.url_base, "--url-base")):
        if not opt:
            ap.error("%s est requis (sauf avec --cmd, --scenario ou --interactif)" % nom)
    if not (0 <= args.overlap <= 10):
        print("[ERREUR] --overlap : de 0 a 10 secondes")
        return 2
    if not re.match(r"^https?://[^\s]+$", args.url_base, re.I):
        print("[ERREUR] --url-base : une adresse http(s)://")
        return 2
    if not os.path.isdir(args.dir):
        print("[ERREUR] dossier introuvable : " + args.dir)
        return 2
    mod = durees_module()
    if mod is None:
        print("[ERREUR] glb2html.py introuvable (il lit les durees) : le mettre a cote de regie.py ou dans ../dist")
        return 2
    try:
        morceaux = plan(args.dir, mod)
    except ValueError as e:
        print("[ERREUR] " + str(e) + " (formats lus : wav, flac, ogg, opus, mp3, m4a)")
        return 2
    if not morceaux:
        print("[ERREUR] aucun fichier son dans " + args.dir)
        return 2
    if not (1 <= args.from_n <= len(morceaux)):
        print("[ERREUR] --from : de 1 a %d" % len(morceaux))
        return 2
    for k, (src, nom, d) in enumerate(morceaux):
        print("  %2d. %-40s %6.1f s  ->  %s/%s" % (k + 1, nom, d, args.url_base.rstrip("/"), quote(nom_publie(k, nom))))
    if args.dry_run:
        print("[essai] rien n'a ete copie, aucune connexion.")
        return 0
    cle = args.key or os.environ.get("WEB3D_KEY", "") or getpass.getpass("Cle du salon : ")
    if not cle:
        print("[ERREUR] cle du salon absente")
        return 2
    try:
        import websockets      # noqa: F401
    except ImportError:
        print("[ERREUR] pip install websockets")
        return 2
    loop = asyncio.new_event_loop()
    tache = loop.create_task(jouer(args, morceaux, cle))
    try:
        return loop.run_until_complete(tache)
    except KeyboardInterrupt:
        tache.cancel()
        try:
            loop.run_until_complete(tache)
        except (asyncio.CancelledError, Exception):
            pass
        print("[arret] live arrete")
        return 0
    except Exception as e:
        print("[ERREUR] " + str(e))
        return 1
    finally:
        loop.close()


if __name__ == "__main__":
    sys.exit(main())
