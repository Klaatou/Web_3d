#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""tools/renommer_region.py : renommer un dossier d'un arbre Sites (region ou groupe de regions) et tout ce qui en depend.

Arbre fabrique : coquille commune, default.json, regions.json, quatre regions (Alpha en GLB seul, Beta en tuiles, Alpha2 qui ne doit pas bouger,
Delta dont la fiche porte le meme « name » qu'Alpha), un groupe Groupe\\Gamma, une region « Mon Lieu » (espace dans le nom).
Verifie : l'apercu n'ecrit rien ; les refus ; fichiers NOM.* renommes (pas Alpha2.*) ; adresses ?region= de regions.json, default.json, config.json et
des portails des autres regions (forme brute et forme %20) ; name / vignette ; salon (room, id) seulement sur demande ; tuiles (file, source, tiles) ;
mise en forme des JSON conservee a l'octet pres ; .bak ; aller-retour = arbre identique ; retour en arriere si un renommage echoue ; groupe ;
ligne de commande ; fenetre (tkinter + Xvfb, ignore si absents) ; et, avec Chromium, une vraie region fabriquee par glb2html qui s'ouvre sous son nouveau nom.
Non teste ici : Windows (dossier tenu ouvert par l'explorateur, casse seule), Edge.
Prerequis : python build.py avant (partie navigateur). Variables facultatives : THREE_DIR, CHROMIUM. Lancer : python tests/renommer_region.py
"""
import importlib.util, json, os, pathlib, shutil, socket, struct, subprocess, sys, tempfile, time
os.environ["WEB3D_LANG"] = "fr"      # 1.15.212 : l'outil est traduit ; le test lit les textes francais (la langue anglaise est verifiee plus bas)

ROOT = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.mkdtemp(prefix="renommer_region_"))
echecs = 0
ignores = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else "  " + str(detail)[:600]), flush=True)
    echecs += not ok


spec = importlib.util.spec_from_file_location("renommer_region", ROOT / "tools" / "renommer_region.py")
rr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rr)


def ecrire(p, obj, indent=1):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes((json.dumps(obj, ensure_ascii=False, indent=indent) + ("\n" if indent == 2 else "")).encode("utf-8"))   # LF partout, quel que soit le systeme


def fiche(nom, url, room=None, **plus):
    return dict({"id": rr._slug(room or nom), "name": nom, "url": url, "x": 0, "y": 0, "spawn": "", "room": room or nom, "thumb": "", "presence": "ws://ADRESSE:8765"}, **plus)


def faire_arbre(base):
    s = base / "Sites"
    s.mkdir(parents=True)
    (s / "index.html").write_text("<html>coquille</html>", encoding="utf-8")
    (s / "lib").mkdir(); (s / "lib" / "x.js").write_text("// Alpha ?region=Alpha/Alpha", encoding="utf-8")
    ecrire(s / "default.json", {"region": "Alpha/Alpha"}, None)
    regs = [fiche("Alpha", "index.html?region=Alpha/Alpha", thumb="Alpha/Alpha.jpg"),
            fiche("Beta", "index.html?region=Beta/Beta"),
            fiche("Alpha2", "index.html?region=Alpha2/Alpha2"),
            fiche("Alpha", "index.html?region=Delta/Delta", room="Delta"),          # meme « name » qu'Alpha, autre region
            fiche("Gamma", "index.html?region=Groupe/Gamma/Gamma", thumb="Groupe/Gamma/Gamma.jpg"),
            fiche("Mon Lieu", "index.html?region=Mon%20Lieu/Mon%20Lieu")]
    ecrire(s / "regions.json", regs)
    portail_alpha = lambda spawn: {"id": "p", "type": "ring", "portal": "index.html?region=Alpha/Alpha#spawn=" + spawn}
    # Alpha : GLB seul
    a = s / "Alpha"; a.mkdir()
    (a / "Alpha.glb").write_bytes(b"glTF-Alpha")
    (a / "Alpha.glb.bak").write_bytes(b"ancien")
    (a / "Alpha.jpg").write_bytes(b"jpg")
    ecrire(a / "Alpha.lights.json", {"lights": []})
    ecrire(a / "Alpha.config.json", {"room": "Alpha", "presenceUrl": "ws://ADRESSE:8765", "map": [regs[0], regs[1]], "title": "Alpha", "walkSpeed": 3.5, "zones": []})
    ecrire(a / "Alpha.zones.json", [portail_alpha("hall"), {"id": "b", "type": "ring", "portal": "index.html?region=Beta/Beta#spawn=x"}, {"id": "i", "type": "image", "target": "Alpha.pano.jpg"}])
    # Beta : tuiles
    b = s / "Beta"; (b / "Beta.tiles").mkdir(parents=True)
    (b / "Beta.tiles" / "T_0.glb").write_bytes(b"tuile"); (b / "Beta.overview.glb").write_bytes(b"vue")
    ecrire(b / "Beta.tiles.json", {"source": "Beta.glb", "generator": "glb2tiles 1.15.78", "tiles": [{"file": "Beta.tiles/T_0.glb"}], "overview": {"file": "Beta.overview.glb"}}, 2)
    ecrire(b / "Beta.config.json", {"room": "Beta", "tiles": "Beta.tiles.json", "map": [regs[0], regs[5]], "zones": []})
    ecrire(b / "Beta.zones.json", [portail_alpha("hall"), {"id": "q", "type": "ring", "portal": "index.html?region=Alpha/Alpha"},
                                   {"id": "m", "type": "ring", "portal": "index.html?region=Mon%20Lieu/Mon%20Lieu#spawn=a"}, {"id": "l", "type": "ring", "portal": "https://exemple.org/?region=Alpha/Alpha"}])
    # Alpha2 : ne doit jamais bouger
    c = s / "Alpha2"; c.mkdir()
    (c / "Alpha2.glb").write_bytes(b"glTF-Alpha2")
    ecrire(c / "Alpha2.config.json", {"room": "Alpha2", "map": [], "zones": []})
    ecrire(c / "Alpha2.zones.json", [{"id": "z", "type": "ring", "portal": "index.html?region=Alpha2/Alpha2"}])
    # Delta : un « room » qui vaut « Alpha » par erreur ; aucune adresse d'Alpha
    d = s / "Delta"; d.mkdir()
    (d / "Delta.glb").write_bytes(b"glTF-Delta")
    ecrire(d / "Delta.config.json", {"room": "Alpha", "map": [regs[3]], "zones": []})
    ecrire(d / "Delta.zones.json", [])
    # groupe
    g = s / "Groupe" / "Gamma"; g.mkdir(parents=True)
    (g / "Gamma.glb").write_bytes(b"glTF-Gamma"); (g / "Gamma.jpg").write_bytes(b"jpg")
    ecrire(g / "Gamma.config.json", {"room": "Gamma", "map": [], "zones": []})
    ecrire(g / "Gamma.zones.json", [portail_alpha("g"), {"id": "g", "type": "ring", "portal": "index.html?region=Groupe/Gamma/Gamma#spawn=z"}])
    # Mon Lieu
    m = s / "Mon Lieu"; m.mkdir()
    (m / "Mon Lieu.glb").write_bytes(b"glTF-Mon")
    ecrire(m / "Mon Lieu.config.json", {"room": "Mon Lieu", "map": [], "zones": []})
    ecrire(m / "Mon Lieu.zones.json", [])
    return s


def instantane(s, sans_bak=False):
    out = {}
    for p in sorted(s.rglob("*")):
        if p.is_file() and not (sans_bak and p.name.endswith(".bak")):
            out[p.relative_to(s).as_posix()] = p.read_bytes()
    return out


def lire(s, rel):
    return (s / rel).read_bytes().decode("utf-8")


def js(s, rel):
    return json.loads(lire(s, rel))


def renomme(s, rel, nouveau, **kw):
    p = rr.preparer(s / rel, nouveau, **kw)
    return p, rr.appliquer(p)


def refuse(s, rel, nouveau, **kw):
    try:
        rr.preparer(s / rel, nouveau, **kw)
        return None
    except rr.Erreur as e:
        return str(e)


# ---------------------------------------------------------------------------------------------- racine, apercu, refus
S = faire_arbre(tmp / "t1")
orig = instantane(S)
rapport(rr.trouver_racine(S / "Alpha") == S.resolve() and rr.trouver_racine(S / "Groupe" / "Gamma") == S.resolve(), "racine de l'arbre trouvee depuis une region et depuis un sous-dossier")
rapport(rr.trouver_racine(tmp) is None, "hors d'un arbre Sites : pas de racine")
p = rr.preparer(S / "Alpha", "Omega")
txt = rr.apercu(p)
rapport(instantane(S) == orig, "apercu : rien n'est ecrit sur le disque")
rapport(p.genre == "region" and p.region_ancienne == "Alpha/Alpha" and p.region_nouvelle == "Omega/Omega" and "Alpha.glb  ->  Omega.glb" in txt and "Alpha.tiles" not in txt, "apercu : une region, ses renommages", txt[:400])
rapport(all(x not in txt for x in ("Alpha2", "lib/")), "apercu : Alpha2 et lib ne sont pas cites")
for nom, att in (("", "vide"), ("a/b", "barre"), ("x.y", "point"), ("con", "reserve"), ("a" * 101, "long"), (" Omega", "espace au bord"), ("a:b", "deux-points")):
    rapport(refuse(S, "Alpha", nom) is not None, "refus : nom " + att)
rapport("existe déjà" in (refuse(S, "Alpha", "Beta") or ""), "refus : le nom existe deja")
rapport("déjà le nom" in (refuse(S, "Alpha", "Alpha") or ""), "refus : meme nom")
rapport("racine" in (refuse(S, ".", "Omega") or "") or refuse(S, ".", "Omega") is not None, "refus : la racine de l'arbre")
rapport("n'est pas une région" in (refuse(S, "lib", "Omega") or ""), "refus : lib")
(S / "Vide").mkdir()
rapport("rien à renommer" in (refuse(S, "Vide", "Omega") or ""), "refus : dossier sans region")
os.rmdir(str(S / "Vide"))
rapport("pas dans un arbre" in (refuse(tmp, "t1", "Omega") or ""), "refus : dossier hors d'un arbre Sites")
rapport(instantane(S) == orig, "refus : rien n'est ecrit")

# ---------------------------------------------------------------------------------------------- renommer une region (GLB seul)
p, log = renomme(S, "Alpha", "Omega")
apres = instantane(S)
rapport(not (S / "Alpha").exists() and (S / "Omega").is_dir(), "region : dossier Alpha devenu Omega")
noms = sorted(f.name for f in (S / "Omega").iterdir())
rapport(noms == sorted(["Omega.glb", "Omega.glb.bak", "Omega.jpg", "Omega.lights.json", "Omega.config.json", "Omega.config.json.bak", "Omega.zones.json", "Omega.zones.json.bak"]), "region : fichiers NOM.* renommes (les .bak aussi)", noms)
rapport(all(apres[k] == v for k, v in orig.items() if k.startswith(("Alpha2/", "Delta/", "lib/", "Mon Lieu/", "index.html"))), "region : Alpha2, Delta, Mon Lieu, lib et la coquille intacts")
rapport(js(S, "default.json") == {"region": "Omega/Omega"} and lire(S, "default.json") == '{"region": "Omega/Omega"}', "default.json : la region par defaut suit, mise en forme identique", lire(S, "default.json"))
regs = js(S, "regions.json")
rapport(regs[0]["url"] == "index.html?region=Omega/Omega" and regs[0]["name"] == "Omega" and regs[0]["thumb"] == "Omega/Omega.jpg" and regs[0]["room"] == "Alpha" and regs[0]["id"] == "alpha", "regions.json : url, name et vignette suivent ; room et id gardes", regs[0])
rapport(regs[3]["name"] == "Alpha" and regs[3]["url"] == "index.html?region=Delta/Delta" and regs[1:3] == js(tmp / "t1" / "Sites", "regions.json")[1:3] and regs[2]["url"].endswith("Alpha2/Alpha2"), "regions.json : la fiche d'une autre region qui s'appelle aussi « Alpha » et Alpha2 ne bougent pas")
rapport(lire(S, "regions.json") == json.dumps(regs, ensure_ascii=False, indent=1), "regions.json : mise en forme conservee (indentation 1)")
rapport((S / "regions.json.bak").read_bytes() == orig["regions.json"], "regions.json.bak : l'ancienne version")
vz = lambda rel, ancien_rel: lire(S, rel) == orig[ancien_rel].decode("utf-8").replace("region=Alpha/Alpha", "region=Omega/Omega")
rapport(vz("Beta/Beta.zones.json", "Beta/Beta.zones.json"), "portails d'une autre region (Beta) : adresse suivie, tout le reste du fichier identique a l'octet", lire(S, "Beta/Beta.zones.json"))
rapport(vz("Groupe/Gamma/Gamma.zones.json", "Groupe/Gamma/Gamma.zones.json"), "portail d'une region d'un groupe : adresse suivie")
rapport(any("adresse complète" in l for _, _, _, j in p.modifs for l in j), "apercu : une adresse complete (https://...) est signalee")
cb = js(S, "Beta/Beta.config.json")
rapport(cb["map"][0]["url"] == "index.html?region=Omega/Omega" and cb["map"][0]["name"] == "Omega" and cb["tiles"] == "Beta.tiles.json", "config.json d'une autre region : sa carte (map) suit, le reste est garde", cb)
cfg = js(S, "Omega/Omega.config.json")
rapport(cfg["room"] == "Alpha" and cfg["title"] == "Alpha" and cfg["map"][0]["url"] == "index.html?region=Omega/Omega" and cfg["map"][1]["url"] == "index.html?region=Beta/Beta" and cfg["walkSpeed"] == 3.5, "Omega.config.json : room et title gardes, sa carte suit", cfg)
zo = js(S, "Omega/Omega.zones.json")
rapport(zo[0]["portal"] == "index.html?region=Omega/Omega#spawn=hall" and zo[1]["portal"].endswith("Beta/Beta#spawn=x") and zo[2]["target"] == "Omega.pano.jpg", "Omega.zones.json : portail vers soi-meme et image NOM.* suivent, portail vers Beta garde", zo)
rapport(js(S, "Delta/Delta.config.json")["room"] == "Alpha" and js(S, "Delta/Delta.config.json") == json.loads(orig["Delta/Delta.config.json"]), "Delta : son room « Alpha » ne bouge pas")
rapport((S / "Beta" / "Beta.zones.json.bak").read_bytes() == orig["Beta/Beta.zones.json"] and (S / "Omega" / "Omega.config.json.bak").read_bytes() == orig["Alpha/Alpha.config.json"], ".bak : l'ancienne version de chaque JSON modifie")

SANS_BAK = lambda o: {k: v for k, v in o.items() if not k.endswith(".bak")}

# ---------------------------------------------------------------------------------------------- aller-retour : arbre identique
p2, log2 = renomme(S, "Omega", "Alpha")
rapport(instantane(S, True) == SANS_BAK(orig), "aller-retour Alpha -> Omega -> Alpha : arbre identique a l'octet (hors .bak)", sorted(set(instantane(S, True)) ^ set(SANS_BAK(orig)))[:5])
rapport(all(instantane(S).get(k) == v for k, v in orig.items() if k.endswith(".bak")), "aller-retour : les .bak d'origine sont toujours la")
shutil.rmtree(str(tmp / "t1"))

# ---------------------------------------------------------------------------------------------- salon (room, id) sur demande
S = faire_arbre(tmp / "t2"); orig = instantane(S)
p, log = renomme(S, "Alpha", "Omega", renommer_salon=True)
regs = js(S, "regions.json"); cfg = js(S, "Omega/Omega.config.json")
rapport(regs[0]["room"] == "Omega" and regs[0]["id"] == "omega" and cfg["room"] == "Omega" and cfg["map"][0]["room"] == "Omega", "salon demande : room et id de la fiche, room de la config, room de sa carte", (regs[0], cfg["room"]))
rapport(regs[3]["room"] == "Delta" and js(S, "Delta/Delta.config.json")["room"] == "Alpha" and js(S, "Beta/Beta.config.json")["room"] == "Beta" and js(S, "Beta/Beta.config.json")["map"][0]["room"] == "Omega", "salon demande : les autres salons ne bougent pas (sauf la fiche d'Omega copiee dans la carte de Beta)")
renomme(S, "Omega", "Alpha", renommer_salon=True)
rapport(instantane(S, True) == SANS_BAK(orig), "salon : aller-retour avec salon = arbre identique")
shutil.rmtree(str(tmp / "t2"))

# ---------------------------------------------------------------------------------------------- garder le nom affiche
S = faire_arbre(tmp / "t3")
renomme(S, "Alpha", "Omega", renommer_nom=False)
rapport(js(S, "regions.json")[0]["name"] == "Alpha" and js(S, "regions.json")[0]["url"] == "index.html?region=Omega/Omega", "nom affiche : « garder » laisse name, l'adresse suit quand meme")
shutil.rmtree(str(tmp / "t3"))

# ---------------------------------------------------------------------------------------------- regions.json laisse tel quel (case decochee)
S = faire_arbre(tmp / "t3b"); orig = instantane(S)
p, _ = renomme(S, "Alpha", "Omega", maj_regions=False)
rapport(instantane(S)["regions.json"] == orig["regions.json"] and not (S / "regions.json.bak").exists(), "sans regions.json : le fichier est intact, pas de .bak")
rapport(js(S, "default.json") == {"region": "Omega/Omega"} and "region=Omega/Omega#spawn=x" in lire(S, "Beta/Beta.zones.json") or "region=Omega/Omega" in lire(S, "Beta/Beta.zones.json"), "sans regions.json : default.json et les portails suivent quand meme")
rapport(any("regions.json n'est pas modifié" in a for a in p.avertissements), "sans regions.json : l'apercu le signale")
shutil.rmtree(str(tmp / "t3b"))

# ---------------------------------------------------------------------------------------------- tuiles
S = faire_arbre(tmp / "t4"); orig = instantane(S)
renomme(S, "Beta", "Zeta")
tj = js(S, "Zeta/Zeta.tiles.json")
rapport(tj["tiles"][0]["file"] == "Zeta.tiles/T_0.glb" and tj["overview"]["file"] == "Zeta.overview.glb" and tj["source"] == "Zeta.glb" and tj["generator"] == "glb2tiles 1.15.78", "tuiles : file, overview et source de NOM.tiles.json suivent, generator garde", tj)
rapport((S / "Zeta" / "Zeta.tiles" / "T_0.glb").read_bytes() == b"tuile" and (S / "Zeta" / "Zeta.overview.glb").is_file() and not (S / "Beta").exists(), "tuiles : le dossier NOM.tiles et la vue d'ensemble sont renommes, les tuiles gardent leur nom")
tt = lire(S, "Zeta/Zeta.tiles.json")
rapport(js(S, "Zeta/Zeta.config.json")["tiles"] == "Zeta.tiles.json" and tt.endswith("}\n") and tt.split("\n")[1].startswith('  "'), "tuiles : cle tiles de la config suit ; NOM.tiles.json garde son indentation 2 et sa fin de ligne")
rapport(js(S, "regions.json")[1]["url"] == "index.html?region=Zeta/Zeta" and "region=Zeta/Zeta#spawn=x" in lire(S, "Alpha/Alpha.zones.json"), "tuiles : adresse de la region dans regions.json et dans le portail d'Alpha")
renomme(S, "Zeta", "Beta")
rapport(instantane(S, True) == SANS_BAK(orig), "tuiles : aller-retour = arbre identique")
shutil.rmtree(str(tmp / "t4"))

# ---------------------------------------------------------------------------------------------- espace dans le nom (forme %20)
S = faire_arbre(tmp / "t5"); orig = instantane(S)
renomme(S, "Mon Lieu", "Nouveau Lieu")
rapport(js(S, "regions.json")[5]["url"] == "index.html?region=Nouveau%20Lieu/Nouveau%20Lieu" and "region=Nouveau%20Lieu/Nouveau%20Lieu#spawn=a" in lire(S, "Beta/Beta.zones.json") and (S / "Nouveau Lieu" / "Nouveau Lieu.glb").is_file(), "nom avec espace : adresses en %20 conservees, fichiers renommes")
rapport(js(S, "regions.json")[5]["name"] == "Nouveau Lieu", "nom avec espace : name de la fiche suit")
renomme(S, "Nouveau Lieu", "Mon Lieu")
rapport(instantane(S, True) == SANS_BAK(orig), "nom avec espace : aller-retour = arbre identique")
shutil.rmtree(str(tmp / "t5"))

# ---------------------------------------------------------------------------------------------- fichiers a fins de ligne Windows (CRLF)
S = faire_arbre(tmp / "t5b")
for f in S.rglob("*.json"):
    f.write_bytes(f.read_bytes().replace(b"\n", b"\r\n"))
orig = instantane(S)
renomme(S, "Alpha", "Omega")
rapport(b"\r\n" in (S / "regions.json").read_bytes() and b"\n" not in (S / "regions.json").read_bytes().replace(b"\r\n", b""), "CRLF : les JSON modifies gardent leurs fins de ligne CRLF, sans melange")
renomme(S, "Omega", "Alpha")
rapport(instantane(S, True) == SANS_BAK(orig), "CRLF : aller-retour = arbre identique a l'octet")
shutil.rmtree(str(tmp / "t5b"))

# ---------------------------------------------------------------------------------------------- groupe de regions
S = faire_arbre(tmp / "t6")
ecrire(S / "default.json", {"region": "Groupe/Gamma/Gamma"}, None)
orig = instantane(S)
pg = rr.preparer(S / "Groupe", "Collection")
rapport(pg.genre == "groupe" and pg.regions_dedans == 1 and "Groupe\\  ->  Collection\\" in rr.apercu(pg), "groupe : reconnu, une region dedans", rr.apercu(pg)[:300])
pr = rr.preparer(S / "Groupe" / "Gamma", "Gamma2")
rapport(pr.genre == "region" and pr.region_nouvelle == "Groupe/Gamma2/Gamma2", "region dans un groupe : adresse Groupe/NOUVEAU/NOUVEAU")
rr.appliquer(pg)
rapport((S / "Collection" / "Gamma" / "Gamma.glb").is_file() and not (S / "Groupe").exists(), "groupe : dossier renomme, contenu garde ses noms")
regs = js(S, "regions.json")
rapport(regs[4]["url"] == "index.html?region=Collection/Gamma/Gamma" and regs[4]["thumb"] == "Collection/Gamma/Gamma.jpg" and regs[4]["name"] == "Gamma" and js(S, "default.json") == {"region": "Collection/Gamma/Gamma"}, "groupe : url, vignette et default.json suivent ; name garde", regs[4])
zg = lire(S, "Collection/Gamma/Gamma.zones.json")
rapport("region=Collection/Gamma/Gamma#spawn=z" in zg and "region=Alpha/Alpha#spawn=g" in zg, "groupe : portails vers le groupe suivent, autres gardes")
rr.appliquer(rr.preparer(S / "Collection", "Groupe"))
rapport(instantane(S, True) == SANS_BAK(orig), "groupe : aller-retour = arbre identique")
shutil.rmtree(str(tmp / "t6"))

# ---------------------------------------------------------------------------------------------- echec en cours de route : tout est remis
S = faire_arbre(tmp / "t7"); orig = instantane(S)
p = rr.preparer(S / "Alpha", "Omega")
vrai = rr.os.rename


def casse(a, b):
    if str(a) == str(S.resolve() / "Alpha"):          # le renommage du dossier lui-meme echoue, apres ceux des fichiers
        raise OSError("dossier tenu ouvert")
    return vrai(a, b)


rr.os.rename = casse
lev = False
try:
    try:
        rr.appliquer(p)
    except rr.Erreur as e:
        lev = "remis comme avant" in str(e)
finally:
    rr.os.rename = vrai
rapport(lev and instantane(S, True) == SANS_BAK(orig) and (S / "Alpha").is_dir(), "echec du renommage du dossier : fichiers et JSON remis comme avant", sorted(set(instantane(S, True)) ^ set(SANS_BAK(orig)))[:6])
shutil.rmtree(str(tmp / "t7"))

# ---------------------------------------------------------------------------------------------- ligne de commande
S = faire_arbre(tmp / "t8"); orig = instantane(S)
cmd = [sys.executable, str(ROOT / "tools" / "renommer_region.py")]
env = dict(os.environ, PYTHONIOENCODING="utf-8")
r = subprocess.run(cmd + [str(S / "Alpha"), "Omega"], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 0 and "Aperçu seulement" in r.stdout and instantane(S) == orig, "CLI : apercu par defaut, rien n'est ecrit", r.stdout[-200:] + r.stderr[-200:])
r = subprocess.run(cmd + [str(S / "Alpha"), "Beta", "--apply"], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 1 and "REFUSÉ" in r.stderr and instantane(S) == orig, "CLI : nom deja pris -> code 1, rien n'est ecrit", r.stderr[-200:])
r = subprocess.run(cmd + [str(S / "Alpha"), "Omega", "--apply"], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 0 and (S / "Omega" / "Omega.glb").is_file() and "Pour revenir en arrière" in r.stdout, "CLI : --apply renomme", r.stdout[-200:] + r.stderr[-200:])
avant_regs = instantane(S)["regions.json"]
r = subprocess.run(cmd + [str(S / "Omega"), "Alpha", "--apply", "--no-regions-json"], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 0 and instantane(S)["regions.json"] == avant_regs, "CLI : --no-regions-json laisse regions.json intact", r.stdout[-200:] + r.stderr[-200:])
r = subprocess.run(cmd + [str(S / "Alpha"), "Omega", "--apply", "--root", str(S / "Beta")], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 1 and "REFUSÉ" in r.stderr, "CLI : --root qui n'est pas la racine -> refuse", r.stderr[-200:])
shutil.rmtree(str(tmp / "t8"))
# 1.15.212 : en anglais (WEB3D_LANG=en ou --lang en) : apercu, refus, ecriture, aide, aucune cle brute « py. »
S = faire_arbre(tmp / "t8en"); orig = instantane(S)
env_en = dict(env, WEB3D_LANG="en")
r = subprocess.run(cmd + [str(S / "Alpha"), "Omega"], capture_output=True, text=True, encoding="utf-8", env=env_en)
rapport(r.returncode == 0 and "Preview only" in r.stdout and "Renames:" in r.stdout and "JSON files changed" in r.stdout and "py." not in r.stdout and instantane(S) == orig, "CLI en anglais : apercu", r.stdout[-300:] + r.stderr[-200:])
r = subprocess.run(cmd + [str(S / "Alpha"), "Beta", "--apply"], capture_output=True, text=True, encoding="utf-8", env=env_en)
rapport(r.returncode == 1 and "REFUSED" in r.stderr and "already exists" in r.stderr and instantane(S) == orig, "CLI en anglais : nom deja pris -> refus", r.stderr[-200:])
r = subprocess.run(cmd + [str(S / "Alpha"), "Omega", "--apply", "--lang", "en"], capture_output=True, text=True, encoding="utf-8", env=dict(env, WEB3D_LANG="fr"))
rapport(r.returncode == 0 and "To go back" in r.stdout and "renamed:" in r.stdout and (S / "Omega" / "Omega.glb").is_file(), "CLI : --lang en l'emporte sur WEB3D_LANG=fr", r.stdout[-300:])
r = subprocess.run(cmd + ["--help", "--lang", "en"], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 0 and "Renames a folder" in r.stdout and "py." not in r.stdout and "--no-regions-json" in r.stdout, "aide en anglais, aucune cle brute", r.stdout[-200:])
r = subprocess.run(cmd + ["--help", "--lang", "fr"], capture_output=True, text=True, encoding="utf-8", env=env)
rapport(r.returncode == 0 and "Renomme un dossier" in r.stdout and "py." not in r.stdout, "aide en francais, aucune cle brute", r.stdout[-200:])
shutil.rmtree(str(tmp / "t8en"))

# ---------------------------------------------------------------------------------------------- fenetre (tkinter + Xvfb)
GUI = r'''
import sys, importlib.util, pathlib
spec = importlib.util.spec_from_file_location("rr", sys.argv[1]); rr = importlib.util.module_from_spec(spec); spec.loader.exec_module(rr)
import tkinter as tk
S = pathlib.Path(sys.argv[2])
fen = tk.Tk(); w = rr.Fenetre(fen); fen.update()
w.v_dossier.set(str(S / "Alpha")); w.v_nouveau.set("Beta"); fen.update()
print("ETAT1", w.apercu() is None, "REFUSÉ" in w.sortie.get("1.0", "end"), w.bouton.instate(["disabled"]))
w.v_nouveau.set("Omega"); fen.update()
pl = w.apercu(); fen.update()
print("ETAT2", pl is not None, w.bouton.instate(["!disabled"]), "Omega.glb" in w.sortie.get("1.0", "end"))
w.v_nouveau.set("Omega2"); fen.update()
print("ETAT3", w.plan is None, w.bouton.instate(["disabled"]))
w.v_nouveau.set("Omega"); w.apercu(); w.renommer(confirmer=False); fen.update()
print("ETAT4", (S / "Omega" / "Omega.glb").is_file(), not (S / "Alpha").exists(), w.v_dossier.get().endswith("Omega"), "FAIT." in w.sortie.get("1.0", "end"))
fen.destroy()
'''


def python_tk():
    for py in (sys.executable, "/usr/bin/python3.12", "/usr/bin/python3"):
        if py and os.path.exists(py) and subprocess.run([py, "-c", "import tkinter"], capture_output=True).returncode == 0:
            return py
    return None


py = python_tk()
xvfb = shutil.which("xvfb-run")
if not py or (not os.environ.get("DISPLAY") and not xvfb and sys.platform.startswith("linux")):
    print("[IGNORE] fenetre : tkinter ou Xvfb absent")
    ignores += 1
else:
    S = faire_arbre(tmp / "t9")
    cmd = ([xvfb, "-a"] if (xvfb and not os.environ.get("DISPLAY")) else []) + [py, "-c", GUI, str(ROOT / "tools" / "renommer_region.py"), str(S)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=120)
    sortie = {l.split()[0]: l.split()[1:] for l in r.stdout.splitlines() if l.startswith("ETAT")}
    rapport(sortie.get("ETAT1") == ["True", "True", "True"], "fenetre : nom deja pris -> « REFUSÉ » affiche, bouton Renommer inactif", (r.stdout + r.stderr)[-400:])
    rapport(sortie.get("ETAT2") == ["True", "True", "True"], "fenetre : apercu valide -> bouton Renommer actif, liste des renommages affichee", (r.stdout + r.stderr)[-400:])
    rapport(sortie.get("ETAT3") == ["True", "True"], "fenetre : changer le nom apres l'apercu rend le bouton inactif (il faut refaire l'apercu)", (r.stdout + r.stderr)[-400:])
    rapport(sortie.get("ETAT4") == ["True", "True", "True", "True"], "fenetre : Renommer ecrit, le champ dossier suit, le compte rendu s'affiche", (r.stdout + r.stderr)[-400:])
    shutil.rmtree(str(tmp / "t9"))


# ---------------------------------------------------------------------------------------------- une vraie region, ouverte dans Chromium sous son nouveau nom
def glb(path):
    def boite(hx, hy, hz):
        v = [(x * hx, y * hy, z * hz) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
        idx = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6]
        return v, idx
    objets = [("Terrain 0,0", (0, 0, 0), [(-30, 0, -30), (30, 0, -30), (30, 0, 30), (-30, 0, 30)], [0, 2, 1, 0, 3, 2]), ("caisse", (4, 1.5, 0), *boite(0.5, 1.5, 0.5))]
    blob = b""; views = []; accs = []; meshes = []; nodes = []
    for nom, tr, v, idx in objets:
        pos = b"".join(struct.pack("<3f", *q) for q in v)
        ib = struct.pack("<%dH" % len(idx), *idx); ib += bytes(-len(ib) % 4)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(pos)}); blob += pos
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(idx) * 2}); blob += ib
        accs.append({"bufferView": len(views) - 2, "componentType": 5126, "count": len(v), "type": "VEC3", "min": [min(q[k] for q in v) for k in range(3)], "max": [max(q[k] for q in v) for k in range(3)]})
        accs.append({"bufferView": len(views) - 1, "componentType": 5123, "count": len(idx), "type": "SCALAR"})
        meshes.append({"primitives": [{"attributes": {"POSITION": len(accs) - 2}, "indices": len(accs) - 1}]})
        nodes.append({"mesh": len(meshes) - 1, "name": nom, "translation": list(tr), **({"extras": {"terrain": True}} if nom.startswith("Terrain ") else {})})
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs, "meshes": meshes, "nodes": nodes, "scenes": [{"nodes": list(range(len(nodes)))}], "scene": 0}
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def serveur(dossier):
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=str(dossier), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); return proc, port
        except OSError:
            time.sleep(0.1)
    sys.exit("[ECHEC] serveur http")


async def navigateur(site):
    from playwright.async_api import async_playwright
    proc, port = serveur(site)
    res = {}
    try:
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            for cle, adresse in (("nouveau", "index.html?region=Omega/Omega"), ("defaut", "index.html"), ("ancien", "index.html?region=Alpha/Alpha")):
                pg = await br.new_page(locale="fr-FR", viewport={"width": 900, "height": 600}); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto("http://127.0.0.1:%d/%s" % (port, adresse))
                try:
                    await pg.wait_for_function("document.getElementById('msg') === null", timeout=30000 if cle != "ancien" else 8000)
                    res[cle] = ("charge", errs)
                except Exception:
                    res[cle] = ("msg", await pg.evaluate("(document.getElementById('msg') || {}).textContent || ''"))
                await pg.close()
            await br.close()
    finally:
        proc.kill()
    return res


try:
    import asyncio
    from playwright.async_api import async_playwright  # noqa: F401
    ok_nav = True
except ImportError:
    ok_nav = False
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
if not ok_nav or not (ROOT / "dist" / "glb2html.py").is_file():
    print("[IGNORE] navigateur : playwright ou dist/glb2html.py absent")
    ignores += 1
else:
    base = tmp / "reel"; site = base / "Sites"; (site / "Alpha").mkdir(parents=True)
    glb(base / "Alpha.glb")
    r = subprocess.run([sys.executable, str(ROOT / "dist" / "glb2html.py"), str(base / "Alpha.glb"), "--shared-shell", str(site / "index.html"), "-o", str(site / "Alpha" / "Alpha.html"), "--no-sea",
                        "--register", str(site / "regions.json"), *vend], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    rapport(r.returncode == 0 and (site / "default.json").is_file(), "region reelle : fabriquee par glb2html (coquille commune, default.json, regions.json)", r.stdout[-300:] + r.stderr[-300:])
    if r.returncode == 0:
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "renommer_region.py"), str(site / "Alpha"), "Omega", "--apply"], capture_output=True, text=True, encoding="utf-8", env=env)
        rapport(r.returncode == 0 and (site / "Omega" / "Omega.glb").is_file(), "region reelle : renommee par la ligne de commande", r.stdout[-300:] + r.stderr[-300:])
        res = asyncio.run(navigateur(site))
        rapport(res.get("nouveau", ("", ""))[0] == "charge" and not res["nouveau"][1], "region reelle : index.html?region=Omega/Omega s'ouvre, sans erreur JavaScript", res.get("nouveau"))
        rapport(res.get("defaut", ("", ""))[0] == "charge", "region reelle : l'adresse sans region (default.json) ouvre la region renommee", res.get("defaut"))
        rapport(res.get("ancien", ("", ""))[0] == "msg", "region reelle : l'ancienne adresse ne s'ouvre plus (sens inverse)", res.get("ancien"))

shutil.rmtree(str(tmp), ignore_errors=True)
print("\nRESULTAT : " + ("tout est passe" if not echecs else "ECHEC (%d)" % echecs) + (" (%d partie(s) ignoree(s))" % ignores if ignores else ""))
sys.exit(1 if echecs else 0)
