#!/usr/bin/env python3
"""Tests 1.17.10 : tools/regie_gui.py (la regie du DJ dans une fenetre), avec le vrai presence_server.py et un petit site local.

1. region : serveur, salon et zones lus dans les fichiers ; zone privee ou son efface : absents ; scenario verifie avant de partir ;
2. moteur sans fenetre : mauvaise cle refusee, mauvaise adresse dite, ordres recus par le salon, etat suivi quand un autre agit, scenario et son arret ;
3. morceaux : enchainement, pause, suivant, boucle d'un nombre impair (jamais le nom du fichier qui joue), live du DJ remis en pause a la fin, adresse web fausse, connexion perdue puis retrouvee ;
4. fenetre (tkinter et un ecran, par exemple xvfb-run ; sinon ignoree, dit clairement) : boutons, etats, morceaux, scenario, cle jamais enregistree.
Prerequis : pip install websockets ; python build.py avant. Lancer : python tests/regie_gui.py      Non teste : Windows, un vrai hebergeur."""
import asyncio, functools, hashlib, http.server, json, math, os, struct, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import websockets
os.environ["WEB3D_LANG"], os.environ["WEB3D_REGIE_REGLAGES"] = "fr", str(tmp / "reglages.json")
sys.path.insert(0, str(ROOT / "tools"))
import regie, regie_gui as G
SALON, CLE, SEL = "salle", "ABCD-EFGH-JKMN", "sel"


def wav(p, s):
    n = int(8000 * s); data = bytes(int(128 + 90 * math.sin(i / 3)) for i in range(n)); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 8000, 1, 8) + b"data" + struct.pack("<I", n) + data)


class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


site, mus = tmp / "site", tmp / "musique"; reg = site / "Salle"; reg.mkdir(parents=True)
for n, s in (("2-b.wav", 2.5), ("10-c.wav", 2.5), ("1-a.wav", 2.5)): wav(mus / n, s)
(mus / "faux.mp3").write_bytes(b"pas du son"); (mus / "notes.txt").write_text("x")
web = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Muet, directory=str(site))); threading.Thread(target=web.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{web.server_address[1]}/Salle"
cles = tmp / "cles.json"; cles.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest(), "added": 0}}}), encoding="utf-8")
opts = ("--visits-keys", str(cles), "--lang", "fr", "--max-per-ip", "50")
proc, port = lancer_presence(*opts); url = f"ws://127.0.0.1:{port}"
Z = [{"id": "projo1", "label": {"fr": "Rampe", "en": "Ramp"}, "light": True, "x": 1, "y": 2, "z": 3, "group": "scene"}, {"id": "projo2", "label": "Poursuite", "light": True, "x": 1, "y": 2, "z": 3, "group": "scene"},
     {"id": "secret", "label": "Secret", "light": True, "x": 1, "y": 2, "z": 3, "private": True}, {"id": "radio1", "label": "Radio du bar", "radio": "https://exemple.test/flux", "x": 0, "y": 0, "z": 0},
     {"id": "radio2", "label": "Effacee", "radio": "https://exemple.test/flux", "x": 0, "y": 0, "z": 0, "removed": True}, {"id": "scene", "label": "Scène", "music": "audio", "live": True, "sync": "dj", "x": 0, "y": 0, "z": 0},
     {"id": "ecran", "label": "Grand écran", "video": "clip.mp4", "sync": "dj", "x": 0, "y": 0, "z": 0}, {"id": "ambiance", "label": "Ambiance", "music": "fond", "x": 0, "y": 0, "z": 0}]
(reg / "Salle.zones.json").write_text(json.dumps(Z), encoding="utf-8"); (reg / "Salle.lights.json").write_text("[]")
(reg / "Salle.config.json").write_text(json.dumps({"presenceUrl": url, "room": SALON, "profile": "public"}), encoding="utf-8")
(reg / "Salle.scenes.json").write_text(json.dumps([{"name": "Noir", "do": ["light @scene off", "wait 30", "light @scene on"]}]), encoding="utf-8")
mod = regie.durees_module()


def attends(fait, au_plus=15):
    fin = time.time() + au_plus
    while not fait() and time.time() < fin: time.sleep(0.03)
    return bool(fait())


class Salle:
    """un visiteur du salon : tout ce qu'il recoit, et ses propres ordres (le DJ dans la page)"""
    def __init__(self):
        self.recu, self.loop, self.pret = [], asyncio.new_event_loop(), threading.Event(); threading.Thread(target=lambda: self.loop.run_until_complete(self.vie()), daemon=True).start(); self.pret.wait(10)
    async def vie(self):
        async with websockets.connect(url) as self.ws:
            await self.ws.send(json.dumps({"t": "hello", "room": SALON, "name": "Ada", "uid": "a" * 24})); self.accueil = json.loads(await self.ws.recv()); self.pret.set()
            try:
                async for t in self.ws: self.recu.append((time.monotonic(), json.loads(t)))
            except websockets.ConnectionClosed: pass
    def dit(self, **m): asyncio.run_coroutine_threadsafe(self.ws.send(json.dumps(dict(m, key=CLE))), self.loop).result(5)
    def vu(self, **k): return [m for _t, m in self.recu if all(m.get(a) == b for a, b in k.items())]
    def lives(self): return [(t, m) for t, m in self.recu if m.get("t") == "sync" and m.get("list") == "live"]


try:
    print("--- 1. region")
    r = G.lire_region(G.trouver_config(reg), mod, "fr")
    rapport(r["serveur"] == url and r["salon"] == SALON and r["lumieres"] == [("projo1", "Rampe"), ("projo2", "Poursuite")] and r["groupes"] == {"scene": ["projo1", "projo2"]} and r["radios"] == [("radio1", "Radio du bar")]
            and [x[0] for x in r["listes"]] == ["scene", "ecran"] and r["lives"] == [("scene", "Scène")] and r["os"] and [s[0] for s in r["scenes"]] == ["Noir"], "serveur, salon, zones, groupes et scenes ; ni zone privee, ni son efface", r)
    rapport(G.lire_region(G.trouver_config(reg), mod, "en")["lumieres"][0][1] == "Ramp", "nom de la zone dans la langue de la fenetre")
    l = G.lire_scenario(["# titre", "", "light @scene off  # noir", "night on", "wait 1", "perm ecran start"], r)
    rapport([x[0] for x in l] == [3, 4, 5, 6] and l[0][2] == ("light", ["projo1", "projo2"], "off"), "scenario lu, numeros de ligne du fichier", l)
    fautes = []
    for t in (["light projo1 off", "danse"], ["light secret off"], ["radio projo1 on"], ["light @autre on"], ["# rien"]):
        try: G.lire_scenario(t, r); fautes.append("")
        except G.Refus as e: fautes.append(str(e))
    rapport(all(fautes) and "2" in fautes[0] and "secret" in fautes[1], "ligne incomprise, zone absente ou d'un autre genre, groupe inconnu, vide : refus avant tout envoi", fautes)
    (tmp / "deux").mkdir(); [(tmp / "deux" / (n + ".config.json")).write_text("{}") for n in ("A", "B")]
    rapport(G.trouver_config(tmp / "deux") is None and G.trouver_config(mus) is None and G.trouver_config(reg / "Salle.config.json").name == "Salle.config.json", "dossier sans region, ou a plusieurs : pas de choix au hasard")

    print("--- 2. moteur"); ev = []; m = G.Moteur(lambda *a: ev.append(a)); co = lambda: [a[1] for a in ev if a[0] == "connexion"]; jo = lambda: [a[1] for a in ev if a[0] == "journal"]
    m.lancer(m.connecter("ws://127.0.0.1:1", SALON, CLE)); rapport(attends(lambda: "echec" in co()), "serveur eteint : dit, sans insister", ev)
    ev.clear(); m.lancer(m.connecter(url, SALON, "AAAA-AAAA-AAAA")); rapport(attends(lambda: "refus" in co()) and "clé du salon refusée" in ev[-1][2] and "oui" not in co(), "mauvaise cle : refusee des la connexion", ev)
    ada = Salle(); ada.dit(t="light", zone="projo2", op="off"); time.sleep(0.3)
    ev.clear(); m.lancer(m.connecter(url, SALON, CLE)); rapport(attends(lambda: "oui" in co()) and m.eteints == {"projo2"} and not ada.lives(), "bonne cle : connectee, etat du salon connu, l'essai de la cle ne change rien", (ev, m.eteints))
    for c in ("light projo1,projo2 off", "night on", "radio radio1 off", "perm ecran start"): m.lancer(m.bouton(c, regie.analyser(c)))
    rapport(attends(lambda: len(jo()) == 4) and all("fait" in x for x in jo()) and attends(lambda: {x["zone"] for x in ada.vu(t="light", off=True)} == {"projo1", "projo2", "@jour"} and ada.vu(t="radiocut", zone="radio1", off=True) and ada.vu(t="sync", zone="ecran", list="perm"))
            and "@jour" in m.eteints and "radio1" in m.coupees and ("ecran", "perm") in m.sync, "quatre ordres d'un coup : tous passent, le salon les recoit", (jo(), m.eteints, m.coupees))
    m.lancer(m.bouton("mute", ("mute", "", True))); rapport(attends(lambda: any("orateur ou un DJ" in x for x in jo())), "micros sans orateur ni DJ : le refus est explique", jo())
    ada.dit(t="light", zone="projo1", op="on"); rapport(attends(lambda: "projo1" not in m.eteints), "ce que fait le DJ dans la page se voit ici")
    m.lancer(m.scenario("Noir", G.lire_scenario(["light projo1 off", "wait 30", "light projo1 on"], r))); ok = attends(lambda: ("scenario", 1) in ev)
    m.lancer(m.bouton("pendant", ("light", "projo2", "on"))); ok = ok and attends(lambda: "projo2" not in m.eteints, 3); m.lancer(m.arreter_scene()); rapport(ok and attends(lambda: ("scenario", None) in ev) and "projo1" in m.eteints and "arrêté" in jo()[-1], "scenario : un bouton marche pendant une attente ; arrete, la suite n'est pas jouee", ev[-5:])

    print("--- 3. morceaux"); M = [(str(mus / n), n, 2.5) for n in ("1-a.wav", "2-b.wav", "10-c.wav")]; pub = reg / "regie"; adr = base + "/regie"; boucle = [False]
    ada.dit(t="sync", zone="scene", list="live", op="start", len=600); time.sleep(0.4); n0 = len(ada.lives())
    m.lancer(m.jouer("scene", M, pub, adr, 0.5, lambda: boucle[0], 0)); ok = attends(lambda: ("jeu", "fini") in ev, 25); L = ada.lives()[n0:]; u = [x["url"].rsplit("/", 1)[1] for _t, x in L if x.get("url")]
    rapport(ok and len(u) == 3 and u[0] != u[1] != u[2] and "Dernier morceau" in jo()[-1] and 1.5 < L[1][0] - L[0][0] < 3.2, "trois morceaux a la suite, un autre nom de fichier a chaque fois", (u, jo()[-4:]))
    rapport(L[-1][1].get("pause") is not None and not L[-1][1].get("url"), "a la fin, le live du DJ revient, en pause", L[-1])
    ev.clear(); n0 = len(ada.lives()); boucle[0] = True; m.lancer(m.jouer("scene", M, pub, adr, 0.5, lambda: boucle[0], 2)); attends(lambda: ("morceau", 2) in [e[:2] for e in ev]); m.aller(); ok = attends(lambda: ("morceau", 0) in [e[:2] for e in ev], 5); m.aller(2); ok = ok and attends(lambda: [e[1] for e in ev if e[0] == "morceau"] == [2, 0, 2], 5)
    u = [x["url"].rsplit("/", 1)[1] for _t, x in ada.lives()[n0:] if x.get("url")]; rapport(ok and all(a != b for a, b in zip(u, u[1:])) and (pub / u[-1]).read_bytes() == (mus / "10-c.wav").read_bytes(), "Suivant apres le dernier, en boucle ; morceau choisi : le bon fichier, jamais sous le nom qui joue", (u, ev))
    m.lancer(m.bouton("pause", ("live", "scene", "pause"))); attends(lambda: m.sync[("scene", "live")].get("pause") is not None); time.sleep(3.2); k = [e[1] for e in ev if e[0] == "morceau"]; m.lancer(m.bouton("reprise", ("live", "scene", "resume")))
    rapport(k == [2, 0, 2] and attends(lambda: [e[1] for e in ev if e[0] == "morceau"][:4] == [2, 0, 2, 0], 6), "en pause, le morceau suivant attend ; puis reprise", k)
    m.lancer(m.arreter_jeu()); rapport(attends(lambda: ("jeu", "fini") in ev) and attends(lambda: ada.lives()[-1][1].get("pause") is not None and not ada.lives()[-1][1].get("url")), "Arreter : le live du DJ revient, en pause", ada.lives()[-1])
    ev.clear(); m.lancer(m.jouer("scene", M, pub, adr, 0.5)); attends(lambda: any(e[0] == "morceau" for e in ev)); ada.dit(t="sync", zone="scene", list="live", op="stop"); rapport(attends(lambda: ("jeu", "fini") in ev, 4) and "Le DJ a arrêté" in jo()[-1] and attends(lambda: ada.lives()[-1][1].get("off")), "le DJ arrete dans la page : tout s'arrete", jo())
    ev.clear(); n0 = len(ada.lives()); m.lancer(m.jouer("scene", M, pub, base + "/ailleurs", 0.5)); rapport(attends(lambda: ("jeu", "fini") in ev) and "introuvable" in jo()[-1] and len(ada.lives()) == n0, "adresse web fausse : dite, rien n'est lance", jo())
    G.RETOUR = 0.5; ev.clear(); proc.kill(); proc.wait(); ok = attends(lambda: "perdue" in co()); m.lancer(m.bouton("sans serveur", ("light", "projo1", "on"))); ok = ok and attends(lambda: any("connexion perdue" in x for x in jo()))
    libre, h37.port_libre = h37.port_libre, lambda: port; proc, _p = lancer_presence(*opts); h37.port_libre = libre
    rapport(ok and attends(lambda: "oui" in co(), 20) and m.eteints == set(), "serveur coupe puis relance : dit, reconnexion seule, etat relu", ev)
    m.fermer(); rapport(not m.fil.is_alive(), "moteur arrete")

    print("--- 4. fenetre")
    try:
        import tkinter as tk
        from tkinter import filedialog, ttk
        tk.Tk().destroy()
    except Exception as e:
        print(f"[IGNORE] pas de tkinter ou pas d'ecran ({type(e).__name__}) ; lancer avec xvfb-run pour cette partie"); tk = None
    if tk:
        (reg / "Salle.config.json").write_text(json.dumps({"presenceUrl": url, "room": SALON}), encoding="utf-8"); ada = Salle(); f = G.fenetre(mod, tk, ttk, filedialog, str(reg), "fr")
        def tourne(fait, au_plus=12):
            fin = time.time() + au_plus
            while not fait() and time.time() < fin: f.root.update(); time.sleep(0.02)
            return bool(fait())
        texte = lambda: f.journal.get("1.0", "end"); capture = lambda n: (tourne(lambda: False, 0.4), os.environ.get("CAPTURE") and os.system(f"import -window root '{os.environ['CAPTURE']}_{n}.png'"))
        L = {x[0]: x for x in f.lignes}; rapport(set(L) == {"Nuit pour tous", "Micros du public", "Lumières OpenSim", "Groupe scene (2 projecteurs)", "Rampe", "Poursuite", "Radio du bar", "Scène", "Écran : Grand écran"} and str(L["Rampe"][3][0][0]["state"]) == "disabled", "une ligne par zone, boutons eteints sans connexion", list(L))
        f.connecter(); rapport("clé du salon est à saisir" in texte(), "sans cle : dit"); f.v["cle"].set(CLE); f.connecter()
        rapport(tourne(lambda: f.connecte) and "acceptée" in f.v["etat"].get() and L["Rampe"][1]["text"] == "allumé" and str(L["Rampe"][3][0][0]["state"]) == "disabled" and str(L["Rampe"][3][1][0]["state"]) == "normal", "connectee : etats ecrits, seul le bouton utile est actif", texte())
        L["Rampe"][3][1][0].invoke(); rapport(tourne(lambda: L["Rampe"][1]["text"] == "éteint") and L["Groupe scene (2 projecteurs)"][1]["text"] == "en partie allumé" and tourne(lambda: "Rampe : Éteindre : fait" in texte()), "Eteindre : l'etat suit, celui du groupe aussi", texte()); capture("zones")
        f.nb.select(1); f.choisir_musique(str(mus)); rapport([f.t_mor.item(i)["values"][1] for i in f.t_mor.get_children()] == ["1-a.wav", "2-b.wav", "10-c.wav"] and "faux.mp3" in texte(), "liste dans l'ordre, fichier illisible signale", texte())
        f.lancer(); rapport("adresse web de la région est à saisir" in texte() and f.lit is None, "sans adresse web : dit"); f.v["site"].set(base + "/"); f.lancer()
        rapport(tourne(lambda: f.v["joue"].get().startswith("En cours : 1. 1-a.wav")) and str(f.b_suiv["state"]) == "normal", "morceau en cours affiche, avec sa position", f.v["joue"].get()); capture("morceaux")
        f.b_pause.invoke(); rapport(tourne(lambda: f.v["joue"].get().startswith("En pause")) and f.b_pause["text"] == "Reprendre", "Pause, puis le bouton dit Reprendre", f.v["joue"].get())
        f.b_suiv.invoke(); rapport(tourne(lambda: f.v["joue"].get().startswith("En cours : 2.")) and f.t_mor.selection() == ("1",), "Suivant", f.v["joue"].get()); f.b_stop.invoke(); rapport(tourne(lambda: f.lit is None and str(f.b_lancer["state"]) == "normal"), "Arreter")
        f.nb.select(2); f.c_sc.current(0); f.c_sc.event_generate("<<ComboboxSelected>>"); f.root.update(); f.b_sc.invoke(); rapport(tourne(lambda: f.t_sc.tag_ranges("ici") and str(f.t_sc.tag_ranges("ici")[0]) == "2.0") and str(f.b_sc["state"]) == "disabled", "scene de la region lancee, ligne en cours soulignee", texte()); capture("scenario")
        f.b_scstop.invoke(); rapport(tourne(lambda: str(f.b_sc["state"]) == "normal") and L["Rampe"][1]["text"] == "éteint", "scenario arrete")
        g = (tmp / "reglages.json").read_text(encoding="utf-8"); rapport(CLE not in g and CLE.replace("-", "") not in g and CLE not in texte() and base in g and "musique" in g, "la cle n'est ni enregistree ni ecrite ; les dossiers et l'adresse le sont", g)
        f.lancer(); tourne(lambda: f.v["joue"].get().startswith("En cours")); f.fermer(); rapport(attends(lambda: ada.lives()[-1][1].get("off"), 4), "fermer la fenetre arrete le live", ada.lives()[-1])
        f = G.fenetre(mod, tk, ttk, filedialog, None, "fr"); rapport(f.region and f.region["nom"] == "Salle" and f.v["site"].get() == base and len(f.morceaux) == 3 and f.v["cle"].get() == "", "rouverte : region, adresse et morceaux retrouves, pas la cle"); f.fermer()
finally:
    proc.kill(); web.shutdown()
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
