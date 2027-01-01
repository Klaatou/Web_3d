#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""regie_gui.py (1.17.10) : la régie du DJ dans une fenêtre. Les ordres sont ceux de regie.py (à côté), dont les fonctions servent ici ; regie.py marche toujours seul, en ligne de commande.

Trois parties : lumières et sons (un bouton par zone de la région, avec son état), morceaux (un dossier du PC joué comme live d'une zone musique : lancer, pause, suivant, arrêter),
scénario (un fichier de commandes, ou une scène de NOM.scenes.json).
La région se choisit par son dossier : le serveur de présence, le salon et les zones sont lus dans NOM.config.json et NOM.zones.json. La clé du salon est demandée, jamais enregistrée.
Une seule connexion, dans un fil à part (Moteur) ; la fenêtre ne fait que lire ses messages : le moteur s'essaie sans écran (tests/regie_gui.py).
Prérequis : pip install websockets ; tkinter (livré avec Python sous Windows) ; dist/glb2html.py (il lit les zones et les durées).
Lancer : python regie_gui.py [NOM.config.json ou dossier de la région] [--lang fr|en]
"""
import argparse, asyncio, json, math, os, queue, re, secrets, sys, threading, time, urllib.error, urllib.request
from pathlib import Path
from types import SimpleNamespace
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regie  # noqa: E402


# <<I18N_PY>>
def _i18n_boot():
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

REGLAGES = os.environ.get("WEB3D_REGIE_REGLAGES") or os.path.join(os.path.expanduser("~"), ".web3d_regie.json")      # derniers dossiers et adresse ; jamais la cle
SOUS_DOSSIER = "regie"      # les morceaux sont copies dans ce sous-dossier de la region
RETOUR = 5.0                # secondes avant de se reconnecter
ERREURS = ("key", "rate", "full", "nospeaker", "none", "url", "len", "off", "lost")


class Refus(Exception):
    """message deja traduit, a montrer tel quel"""


# ---------- la region ----------
def trouver_config(chemin):
    """NOM.config.json d'un dossier de region (ou le fichier lui-meme) ; None s'il n'y en a pas, ou s'il y en a plusieurs sans que l'un porte le nom du dossier"""
    p = Path(chemin)
    if p.is_file():
        return p if p.name.lower().endswith(".config.json") else None
    l = sorted(p.glob("*.config.json")) if p.is_dir() else []
    if len(l) == 1:
        return l[0]
    m = [x for x in l if x.name.lower() == p.name.lower() + ".config.json"]
    return m[0] if m else None


def lire_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        raise Refus(_tr("py.regie.err.json", Path(p).name, e))


def lire_region(config, mod, langue="fr"):
    """{nom, dossier, serveur, salon, lumieres, groupes, radios, listes, lives, os, scenes} ; les zones sont celles que voit la page (privees retirees d'une page publique)"""
    config = Path(config)
    base, d = config.name[:-len(".config.json")], config.parent
    cfg = lire_json(config)
    if not isinstance(cfg, dict):
        raise Refus(_tr("py.regie.err.json", config.name, "{ }"))
    zs = next((lire_json(p) for p in (d / (base + ".zones.json"), d / "zones.json") if p.is_file()), cfg.get("zones") or [])
    if isinstance(zs, dict):
        zs = zs.get("zones")
    prive = cfg.get("profile") in ("private", "perso")
    zs = [z for z in zs if isinstance(z, dict) and (prive or not z.get("private"))] if isinstance(zs, list) else []
    zs = [z for z in mod.clean_zones(zs, "private") if not z.get("removed")]

    def nom(z):
        lb = z.get("labs") if isinstance(z.get("labs"), dict) else {}
        return str(lb.get(langue) or z.get("label") or z["id"])
    groupes = {}
    for z in zs:
        if z["type"] == "light" and z.get("lgrp"):
            groupes.setdefault(z["lgrp"], []).append(z["id"])
    sc = d / (base + ".scenes.json")
    sc = lire_json(sc) if sc.is_file() else []
    scenes = [(str(o.get("name") or "").strip()[:40] or _tr("py.regie.scene_n", i + 1), [str(x) for x in o["do"][:200]]) for i, o in enumerate(sc[:32]) if isinstance(o, dict) and isinstance(o.get("do"), list)] if isinstance(sc, list) else []
    return {"nom": base, "dossier": d, "serveur": str(cfg.get("presenceUrl") or ""), "salon": str(cfg.get("room") or base),
            "lumieres": [(z["id"], nom(z)) for z in zs if z["type"] == "light"], "groupes": groupes, "lampes": {z["id"]: z for z in zs if z["type"] == "light"},
            "radios": [(z["id"], nom(z)) for z in zs if z["type"] == "cast"],
            "listes": [(z["id"], nom(z), z["type"]) for z in zs if z["type"] in ("audio", "video") and z.get("sync") == "dj"],
            "lives": [(z["id"], nom(z)) for z in zs if z["type"] == "audio" and z.get("live")],
            "os": (d / (base + ".lights.json")).is_file(), "scenes": scenes}


def lire_scenario(lignes, region):
    """[(numero, texte, commande)] ; Refus a la premiere ligne incomprise ou qui vise une zone absente de la region : le serveur, lui, l'accepterait sans rien faire"""
    rendu = []
    ids = {"lightset": {z for z, _ in region["lumieres"]}, "light": {z for z, _ in region["lumieres"]} | {"@os", "@jour", "@nuit"}, "radio": {z for z, _ in region["radios"]}, "perm": {z for z, _, _ in region["listes"]}, "live": {z for z, _ in region["lives"]}} if region else None
    for n, t in enumerate(lignes, 1):
        t = regie.sans_commentaire(t)
        try:
            c = regie.analyser(t, region["groupes"] if region else {})
        except ValueError:
            raise Refus(_tr("py.regie.err.ligne", n, t))
        if c is None:
            continue
        if ids and c[0] in ids:
            for z in c[1] if isinstance(c[1], list) else [c[1]]:
                if z not in ids[c[0]]:
                    raise Refus(_tr("py.regie.err.zone", n, z))
        rendu.append((n, t, c))
    if not rendu:
        raise Refus(_tr("py.regie.err.vide"))
    return rendu


# ---------- la connexion ----------
class Lien:
    """ce que voient les fonctions de regie.py a la place de la connexion : elles envoient, et recoivent leur propre copie des messages"""

    def __init__(self, moteur):
        self.m, self.q = moteur, asyncio.Queue()

    def __enter__(self):
        self.m.liens.add(self)
        return self

    def __exit__(self, *a):
        self.m.liens.discard(self)

    async def send(self, texte):
        if not self.m.ws:
            raise ConnectionError("lost")
        await self.m.ws.send(texte)

    async def recv(self):
        x = await self.q.get()
        if x is None:
            raise ConnectionError("lost")
        return x


class Moteur:
    """la connexion et les ordres, dans un fil a part. dire(genre, *donnees) est appele depuis ce fil : « etat », « connexion » (etat, detail), « morceau », « jeu », « scenario », « journal »"""

    def __init__(self, dire):
        self.dire, self.ws, self.liens, self.cle, self.salon = dire, None, set(), "", ""
        self.eteints, self.coupees, self.sync, self.muet, self.jeu, self.scene, self.vie = set(), set(), {}, False, None, None, None
        self.regl, self.lampes = regie.Etat({}), {}      # 1.17.26 : projecteurs regles en direct, et leurs zones
        self.loop = asyncio.new_event_loop()
        pret = threading.Event()

        def fil():
            asyncio.set_event_loop(self.loop)
            self.verrou, self.saut, self.la = asyncio.Lock(), asyncio.Event(), asyncio.Event()
            pret.set()
            self.loop.run_forever()
        self.fil = threading.Thread(target=fil, daemon=True)
        self.fil.start()
        pret.wait()

    def lancer(self, coro):
        return asyncio.run_coroutine_threadsafe(coro, self.loop)

    # -- vie de la connexion
    async def connecter(self, serveur, salon, cle):
        await self.deconnecter()
        self.salon, self.cle = salon, cle
        self.vie = asyncio.ensure_future(self._vivre(serveur, salon))

    async def deconnecter(self):
        await self.arreter_scene()
        await self.arreter_jeu()
        v, self.vie = self.vie, None
        if v:
            v.cancel()
            await asyncio.gather(v, return_exceptions=True)

    async def _vivre(self, serveur, salon):
        import websockets
        deja = False
        try:
            while True:
                self.dire("connexion", "essai", "")
                try:
                    ws = await asyncio.wait_for(websockets.connect(serveur, max_size=2 ** 23), 15)      # l'accueil porte aussi les objets deplaces
                    try:
                        await ws.send(json.dumps({"t": "hello", "room": salon, "name": "Regie", "uid": secrets.token_hex(12), "spectator": True}))
                        while True:
                            m = json.loads(await asyncio.wait_for(ws.recv(), 10))
                            if m.get("t") == "welcome":
                                break
                        self.accueil(m)
                        self.ws = ws
                        lecture = asyncio.ensure_future(self._lire(ws))
                        try:
                            if not deja:
                                r = await self._verifier_cle()
                                if r:
                                    self.dire("connexion", "refus", erreur(r))
                                    return
                            deja = True
                            self.la.set()
                            self.dire("connexion", "oui", "")
                            self.dire("etat")
                            await lecture
                        finally:
                            lecture.cancel()
                    finally:
                        self.ws = None
                        self.la.clear()
                        for l in list(self.liens):
                            l.q.put_nowait(None)
                        await ws.close()
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    detail = str(e) or type(e).__name__
                    if not deja:      # adresse fausse, serveur eteint : le dire et s'arreter la
                        self.dire("connexion", "echec", detail)
                        return
                self.dire("connexion", "perdue", "")
                await asyncio.sleep(RETOUR)
        except asyncio.CancelledError:
            self.dire("connexion", "non", "")

    async def _lire(self, ws):
        try:
            async for t in ws:
                m = json.loads(t)
                if m.get("t") in ("light", "lightset", "radiocut", "sync", "speaker"):
                    self.suivre(m)
                    self.dire("etat")
                for l in list(self.liens):
                    l.q.put_nowait(t)
        except asyncio.CancelledError:
            raise
        except Exception:
            pass

    async def _verifier_cle(self):
        """la cle est essayee par un ordre sans effet : la pause d'un live qui n'existe pas ; rend « » (juste) ou la raison du refus"""
        with Lien(self) as l:
            ok, r = await regie.ordre(l, SimpleNamespace(zone="regie-verif"), self.cle, "pause")
        return r if r in ("key", "rate") else ""

    # -- etat du salon
    def accueil(self, m):
        z = lambda k: {x.get("zone") for x in m.get(k) or [] if isinstance(x, dict) and x.get("off")}
        self.eteints, self.coupees, self.muet, self.regl = z("light"), z("radiocut"), bool(m.get("mute")), regie.Etat(m)
        self.sync = {(x["zone"], x["list"]): x for x in m.get("sync") or [] if isinstance(x, dict) and "zone" in x and "list" in x}
        for x in self.sync.values():      # le moment de reception : la position d'un morceau se compte depuis lui
            x.setdefault("now", m.get("now", x.get("t0", 0)))
            x["vu"] = time.monotonic()

    def suivre(self, m):
        t, z = m["t"], m.get("zone")
        if t == "lightset":
            self.regl.suivre(m.get("l"))
        elif t == "speaker":
            self.muet = bool(m.get("mute"))
        elif t == "sync":
            if m.get("off"):
                self.sync.pop((z, m.get("list")), None)
            else:
                self.sync[(z, m.get("list"))] = dict(m, vu=time.monotonic())
        else:
            e = self.eteints if t == "light" else self.coupees
            (e.add if m.get("off") else e.discard)(z)

    # -- ordres
    async def ordre(self, cmd):
        """un ordre analyse par regie.analyser ; rend "" ou la raison, traduite"""
        if cmd[0] == "wait":
            await asyncio.sleep(cmd[2])
            return ""
        try:
            async with self.verrou:
                with Lien(self) as l:
                    ok, r = await regie.executer(l, SimpleNamespace(zone="", etat=self.regl, lampes=self.lampes), self.cle, cmd)
        except asyncio.CancelledError:
            raise
        except Exception:
            ok, r = False, "lost"
        return "" if ok else erreur(r)

    async def bouton(self, texte, cmd, muet=False):
        r = await self.ordre(cmd)
        if r or not muet:      # 1.17.26 : muet : un curseur qui glisse n'ecrit pas une ligne par envoi
            self.dire("journal", (_tr("py.regie.ordre_non", texte, r) if r else _tr("py.regie.ordre_ok", texte)))
        self.dire("etat")

    # -- morceaux
    async def jouer(self, *a, **k):
        await self.arreter_jeu()
        self.jeu = asyncio.ensure_future(self._jouer(*a, **k))

    async def arreter_jeu(self):
        j, self.jeu = self.jeu, None
        if j and not j.done():
            j.cancel()
            await asyncio.gather(j, return_exceptions=True)

    def aller(self, i=None):
        """le morceau suivant, ou le morceau i (depuis n'importe quel fil)"""
        self.loop.call_soon_threadsafe(lambda: (setattr(self, "cible", i), self.saut.set()))

    async def _jouer(self, zone, morceaux, dossier, base, recouvrement=1.0, boucle=lambda: False, debut=0):
        ns, i, pret, rend = SimpleNamespace(zone=zone), debut, None, False
        en_cours, raison, premier = "", "fin", True
        self.saut.clear()
        travail = lambda f, *a: self.loop.run_in_executor(None, f, *a)
        apres = lambda i: i + 1 if i + 1 < len(morceaux) else (0 if boucle() else None)
        try:
            while i is not None:
                src, nom, duree = morceaux[i]
                pub = pret[1] if pret and pret[0] == i else await travail(copier, src, dossier, en_cours)
                url = base.rstrip("/") + "/" + quote(pub)
                if premier:
                    r = await travail(essayer, url)
                    if r == 404:
                        raise Refus(_tr("py.regie.err.404", url))
                    if r:
                        self.dire("journal", _tr("py.regie.pas_verifie", url, r))
                premier = False
                await asyncio.wait_for(self.la.wait(), 60)      # connexion perdue : attendre son retour
                with Lien(self) as l:
                    async with self.verrou:
                        ok, rep = await regie.ordre(l, ns, self.cle, "start", len=duree, url=url, over=True)
                        await asyncio.sleep(regie.PAUSE_CMD)
                    if not ok:
                        raise Refus(_tr("py.regie.err.lancement", erreur(rep)))
                    en_cours, rend = pub, True
                    self.dire("morceau", i, rep)
                    self.dire("journal", _tr("py.regie.joue", i + 1, len(morceaux), nom, mmss(duree)))
                    j, pret = apres(i), None
                    if j is not None:
                        pret = (j, await travail(copier, morceaux[j][0], dossier, en_cours))
                    attente, saut = asyncio.ensure_future(regie.attendre(l, ns, rep, recouvrement if j is not None else 0.0)), asyncio.ensure_future(self.saut.wait())
                    try:
                        await asyncio.wait({attente, saut}, return_when=asyncio.FIRST_COMPLETED)
                        if saut.done():
                            self.saut.clear()
                            i = self.cible if self.cible is not None else apres(i)
                            continue
                        raison = attente.result()
                    finally:
                        attente.cancel()
                        saut.cancel()
                        await asyncio.gather(attente, saut, return_exceptions=True)
                if raison != "fin":      # le DJ a arrete le live, ou un autre a pris la place : ne rien remettre
                    rend = False
                    break
                i = apres(i)
            self.dire("journal", _tr("py.regie.fin." + raison))
        except asyncio.CancelledError:
            self.dire("journal", _tr("py.regie.fin.stop"))
        except Refus as e:
            self.dire("journal", str(e))
        except Exception as e:
            self.dire("journal", _tr("py.regie.err.jeu", erreur("lost") if isinstance(e, (ConnectionError, asyncio.TimeoutError)) else e))
        finally:
            if rend and self.ws:      # le live du DJ mis de cote revient, en pause
                try:
                    async with self.verrou:
                        with Lien(self) as l:
                            await regie.ordre(l, ns, self.cle, "restore")
                        await asyncio.sleep(regie.PAUSE_CMD)
                except Exception:
                    pass
            self.dire("jeu", "fini")

    # -- scenario
    async def scenario(self, nom, lignes):
        await self.arreter_scene()
        self.scene = asyncio.ensure_future(self._scenario(nom, lignes))

    async def arreter_scene(self):
        s, self.scene = self.scene, None
        if s and not s.done():
            s.cancel()
            await asyncio.gather(s, return_exceptions=True)

    async def _scenario(self, nom, lignes):
        try:
            for k, (n, t, c) in enumerate(lignes):
                self.dire("scenario", k)
                r = await self.ordre(c)
                if r:
                    self.dire("journal", _tr("py.regie.sc.erreur", nom, n, t, r))
                    return
            self.dire("journal", _tr("py.regie.sc.fini", nom))
        except asyncio.CancelledError:
            self.dire("journal", _tr("py.regie.sc.arret", nom))
        finally:
            self.dire("scenario", None)

    def fermer(self):
        try:
            self.lancer(self.deconnecter()).result(8)
        except Exception:
            pass
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.fil.join(2)


def erreur(r):
    """raison d'un refus, en clair ; regie.py ajoute parfois une explication apres le code"""
    c = str(r).split(" ", 1)[0]
    return _tr("py.regie.why." + c) if c in ERREURS else _tr("py.regie.why.muet") if str(r).startswith("pas de reponse") else str(r)


def copier(src, dossier, en_cours):
    """copie un morceau dans le dossier du site, sous un nom qui n'est pas celui qui joue ; rend ce nom. Sous Windows, un fichier encore lu par le serveur web ne se remplace pas : un autre nom est pris"""
    fin, faute = os.path.splitext(src)[1].lower(), None
    for l in "abcd":
        nom = "dj-" + l + fin
        if nom == en_cours:
            continue
        try:
            regie.publier(src, str(dossier), nom)
            return nom
        except PermissionError as e:
            faute = e
    raise Refus(_tr("py.regie.err.copie", dossier, faute))


def essayer(url):
    """le fichier copie est-il en ligne ? 0 : oui ; 404 ; ou la raison, si ce PC ne peut pas le savoir"""
    try:
        q = urllib.request.Request(url + "?v=%d" % time.time(), headers={"User-Agent": "web3d-regie", "Range": "bytes=0-0"})
        with urllib.request.urlopen(q, timeout=8):
            return 0
    except urllib.error.HTTPError as e:
        return e.code
    except (OSError, ValueError) as e:
        return str(e)


def mmss(s):
    return "%d:%02d" % divmod(int(round(max(0, s))), 60)


# ---------- la fenetre ----------
def fenetre(mod, tk, ttk, filedialog, depart=None, langue="fr"):
    root = tk.Tk()
    root.title(_tr("py.regie.titre"))
    root.geometry("860x720")
    root.minsize(700, 520)
    try:
        import web3d_gui
        web3d_gui.appliquer_icone(root)
    except Exception:
        pass

    class F:
        pass
    f = F()
    f.root, f.file, f.region, f.morceaux, f.rep, f.lignes, f.lit, f.connecte = root, queue.Queue(), None, [], None, [], None, False
    f.moteur = m = Moteur(lambda *a: f.file.put(a))
    garde = {}
    try:
        garde = json.loads(Path(REGLAGES).read_text(encoding="utf-8"))
        garde = garde if isinstance(garde, dict) else {}
    except (OSError, ValueError):
        pass

    def garder(**k):
        garde.update(k)
        try:
            Path(REGLAGES).write_text(json.dumps(garde, ensure_ascii=False, indent=1), encoding="utf-8")
        except OSError:
            pass

    def dit(texte):
        f.journal.configure(state="normal")
        f.journal.insert("end", time.strftime("%H:%M:%S  ") + str(texte) + "\n")
        f.journal.see("end")
        f.journal.configure(state="disabled")

    def b(parent, cle, action, **k):
        x = ttk.Button(parent, text=_tr(cle), command=action, **k)
        return x

    # ---- connexion
    haut = ttk.LabelFrame(root, text=_tr("py.regie.connexion"), padding=8)
    haut.pack(fill="x", padx=8, pady=(8, 4))
    haut.columnconfigure(1, weight=1)
    f.v = {k: tk.StringVar(value=str(garde.get(k) or "")) for k in ("dir",)}
    f.v.update({k: tk.StringVar() for k in ("region", "serveur", "salon", "cle", "etat", "zone", "joue", "source", "site")})

    def champ(parent, l, cle, var, **k):
        ttk.Label(parent, text=_tr(cle)).grid(row=l, column=0, sticky="w", padx=(0, 8), pady=2)
        e = ttk.Entry(parent, textvariable=f.v[var], **k)
        e.grid(row=l, column=1, sticky="ew", pady=2)
        return e
    champ(haut, 0, "py.regie.region", "region", state="readonly")
    f.b_region = b(haut, "py.regie.choisir", lambda: choisir_region())
    f.b_region.grid(row=0, column=2, sticky="ew", padx=(6, 0))
    champ(haut, 1, "py.regie.serveur", "serveur")
    champ(haut, 2, "py.regie.salon", "salon")
    e_cle = champ(haut, 3, "py.regie.cle", "cle", show="*")
    e_cle.bind("<Return>", lambda e: connecter())
    f.b_co = b(haut, "py.regie.connecter", lambda: connecter())
    f.b_co.grid(row=3, column=2, sticky="ew", padx=(6, 0))
    ttk.Label(haut, textvariable=f.v["etat"]).grid(row=4, column=0, columnspan=3, sticky="w", pady=(4, 0))

    # ---- journal, en bas
    bas = ttk.LabelFrame(root, text=_tr("py.regie.journal"), padding=4)
    bas.pack(side="bottom", fill="x", padx=8, pady=(4, 8))
    f.journal = tk.Text(bas, height=7, wrap="word", state="disabled", relief="flat")
    s = ttk.Scrollbar(bas, command=f.journal.yview)
    f.journal.configure(yscrollcommand=s.set)
    s.pack(side="right", fill="y")
    f.journal.pack(fill="both", expand=True)

    f.nb = nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True, padx=8, pady=4)

    # ---- lumieres et sons : une ligne par zone
    p1 = ttk.Frame(nb)
    nb.add(p1, text=_tr("py.regie.onglet.zones"))
    cv = tk.Canvas(p1, highlightthickness=0)
    sb = ttk.Scrollbar(p1, command=cv.yview)
    cv.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y")
    cv.pack(side="left", fill="both", expand=True)
    f.liste = ttk.Frame(cv, padding=8)
    w = cv.create_window((0, 0), window=f.liste, anchor="nw")
    f.liste.bind("<Configure>", lambda e: cv.configure(scrollregion=cv.bbox("all")))
    cv.bind("<Configure>", lambda e: cv.itemconfigure(w, width=e.width))

    def molette(e):
        if nb.index("current") == 0 and f.liste.winfo_height() > cv.winfo_height():
            cv.yview_scroll(-1 if (getattr(e, "num", 0) == 4 or getattr(e, "delta", 0) > 0) else 1, "units")
    for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        root.bind(ev, molette, add="+")

    def lignes_zones():
        for x in f.liste.winfo_children():
            x.destroy()
        f.lignes, r = [], f.region
        f.liste.columnconfigure(0, weight=1)
        n = [0]

        def titre(cle):
            ttk.Label(f.liste, text=_tr(cle), font=("TkDefaultFont", 10, "bold")).grid(row=n[0], column=0, columnspan=5, sticky="w", pady=(10 if n[0] else 0, 2))
            n[0] += 1

        def ligne(nom, etat, *boutons):
            """etat() : cle de texte ; boutons : (cle du texte, commande, etats ou il est inutile)"""
            ttk.Label(f.liste, text=nom).grid(row=n[0], column=0, sticky="w", padx=(12, 8), pady=1)
            e = ttk.Label(f.liste, width=18)
            e.grid(row=n[0], column=1, sticky="w", padx=6)
            l = []
            for i, (cle, cmd, _) in enumerate(boutons):
                x = b(f.liste, cle, cmd if callable(cmd) else lambda c=cmd, t="%s : %s" % (nom, _tr(cle)): m.lancer(m.bouton(t, c)))
                x.grid(row=n[0], column=2 + i, sticky="ew", padx=2, pady=1)
                l.append((x, boutons[i][2]))
            f.lignes.append((nom, e, etat, l))
            n[0] += 1
        lum = lambda ids: lambda: "eteint" if all(i in m.eteints for i in ids) else "partie" if any(i in m.eteints for i in ids) else "allume"
        feu = lambda nom, cible, ids, regl=True: ligne(nom, lum(ids), ("py.regie.b.allumer", ("light", cible, "on"), ("allume",)), ("py.regie.b.eteindre", ("light", cible, "off"), ("eteint",)), *([("py.regie.b.regler", lambda: regler(nom, list(ids)), ())] if regl else []))
        titre("py.regie.t.ambiance")
        ligne(_tr("py.regie.nuit"), lambda: "nuit" if "@jour" in m.eteints else "libre", ("py.regie.b.nuit", ("light", "@jour", "off"), ("nuit",)), ("py.regie.b.jour", ("light", "@jour", "on"), ("libre",)))
        ligne(_tr("py.regie.micros"), lambda: "muet" if m.muet else "ouvert", ("py.regie.b.couper", ("mute", "", True), ("muet",)), ("py.regie.b.rendre", ("mute", "", False), ("ouvert",)))
        if r["lumieres"] or r["os"]:
            titre("py.regie.t.lumieres")
            if r["os"]:
                feu(_tr("py.regie.os"), "@os", ["@os"], False)
            for g, ids in sorted(r["groupes"].items()):
                feu(_tr("py.regie.groupe", g, len(ids)), ids[:64], ids[:64])
            for z, nom in r["lumieres"]:
                feu(nom, z, [z])
        if r["radios"]:
            titre("py.regie.t.radios")
            for z, nom in r["radios"]:
                ligne(nom, lambda z=z: "coupee" if z in m.coupees else "joue", ("py.regie.b.remettre", ("radio", z, "on"), ("joue",)), ("py.regie.b.couper", ("radio", z, "off"), ("coupee",)))
        if r["listes"]:
            titre("py.regie.t.listes")
            for z, nom, t in r["listes"]:
                ligne(nom if t == "audio" else _tr("py.regie.ecran", nom), lambda z=z: "lance" if (z, "perm") in m.sync else "arrete", ("py.regie.b.lancer", ("perm", z, "start"), ()), ("py.regie.b.arreter", ("perm", z, "stop"), ("arrete",)))
        if r["lives"]:
            titre("py.regie.t.lives")
            for z, nom in r["lives"]:
                ligne(nom, lambda z=z: etat_live(z), ("py.regie.b.pause", ("live", z, "pause"), ("arrete", "pause")), ("py.regie.b.reprendre", ("live", z, "resume"), ("arrete", "lance")), ("py.regie.b.arreter", ("live", z, "stop"), ("arrete",)))
        etats()

    # ---- 1.17.26 : couleur, force et balayage d'un projecteur ou d'un groupe ; memes echelles que la fenetre de la page
    f.reg = None
    vers, depuis = (lambda k, bas, n: float("%.2g" % (bas * n ** (k / 100)))), (lambda v, bas, n: max(0, min(100, 100 * math.log(max(v, bas) / bas) / math.log(n))))

    def regler(nom, ids):
        if f.reg:
            f.reg[0].destroy()
        w = tk.Toplevel(root)
        w.title(_tr("py.regie.r.titre", nom))
        w.transient(root)
        w.resizable(False, False)
        p = ttk.Frame(w, padding=10)
        p.pack(fill="both", expand=True)
        p.columnconfigure(0, weight=1)
        g = SimpleNamespace(att={}, apres=None, maj=False, touche=0.0)

        def part():
            g.apres = None
            x, g.att = g.att, {}
            if x:
                m.lancer(m.bouton(_tr("py.regie.r.titre", nom), ("lightset", ids, x), True))
                g.apres = root.after(250, part)

        def envoie(**x):      # quatre envois par seconde au plus ; la derniere valeur part toujours
            g.touche = time.monotonic()
            g.att.update(x)
            if g.apres is None:
                part()
        dire = lambda cle, x: m.lancer(m.bouton("%s : %s" % (nom, _tr(cle)), ("lightset", ids, x)))
        ttk.Label(p, text=_tr("py.regie.r.couleur")).grid(row=0, column=0, sticky="w")
        cc = ttk.Frame(p)
        cc.grid(row=1, column=0, sticky="w")
        teintes = {}
        for i, c in enumerate(("white", "warm", "orange", "red", "green", "blue", "purple", "pink")):
            x = tk.Button(cc, text=_tr("py.regie.c." + c), width=14, command=lambda h=regie.COULEURS[c]: envoie(c=h), highlightthickness=3, highlightbackground=regie.COULEURS[c])
            x.grid(row=i // 4, column=i % 4, padx=3, pady=3)
            teintes[regie.COULEURS[c]] = (x, _tr("py.regie.c." + c))
        code = ttk.Label(p)
        code.grid(row=2, column=0, sticky="w", pady=(2, 0))

        def autre():
            from tkinter import colorchooser
            h = colorchooser.askcolor(parent=w, title=_tr("py.regie.r.couleur"))[1]
            if h:
                envoie(c=h.lower())
        b(p, "py.regie.r.autre", autre).grid(row=3, column=0, sticky="w", pady=(2, 8))

        def curseur(l, cle, bas, n, k, unite):
            t = ttk.Label(p)
            t.grid(row=l, column=0, sticky="w")
            ecrit = lambda v: t.configure(text=_tr(cle, unite(v)))

            def bouge(v):
                if not g.maj:
                    v = vers(float(v), bas, n)
                    ecrit(v)
                    g.touche = time.monotonic()
                    if k != "v" or etat()[2]:      # sans balayage, la vitesse attend « Lancer »
                        envoie(**{k: v})
            s = ttk.Scale(p, from_=0, to=100, length=420, command=bouge)
            s.grid(row=l + 1, column=0, sticky="ew", pady=(0, 8))

            def pose(v):
                g.maj = True
                s.set(depuis(v, bas, n))
                g.maj = False
                ecrit(v)
            return s, pose

        def etat():
            """couleur, force, balaye ?, en mouvement ?, vitesse, change par le DJ ? : du premier projecteur"""
            z, r = m.lampes.get(ids[0], {}), m.regl.lset.get(ids[0], {})
            s = r.get("b")
            return r.get("c") or z.get("lcol") or "#ffffff", r.get("i") or z.get("lint") or 1, bool(s or z.get("lswp")), bool(s["on"] if s else z.get("lswp")), s["v"] if s else z.get("lspd") or 2, any(i in m.regl.lset for i in ids)
        _s1, force = curseur(4, "py.regie.r.force", 0.05, 400, "i", lambda v: "%d %%" % round(v * 100))
        b_bal = ttk.Button(p, command=lambda: dire("py.regie.r.stop", {"b": "stop"}) if etat()[3] else dire("py.regie.r.go", {"b": "go", "v": vers(s2.get(), 0.1, 500)}))
        b_bal.grid(row=6, column=0, sticky="w")
        ttk.Label(p, text=_tr("py.regie.r.rond"), wraplength=420, justify="left").grid(row=7, column=0, sticky="w")
        s2, vitesse = curseur(8, "py.regie.r.vitesse", 0.1, 500, "v", lambda v: "%g" % v)
        b_fin = b(p, "py.regie.r.fin", lambda: dire("py.regie.r.fin", None))
        b_fin.grid(row=10, column=0, sticky="w")
        vitesse(etat()[4])

        def maj():
            c, i, bal, va, v, change = etat()
            for h, (x, t) in teintes.items():
                x.configure(text=("\u25cf " if h == c else "") + t, state="normal" if f.connecte else "disabled")
            code.configure(text=_tr("py.regie.r.code", c))
            b_bal.configure(text=_tr("py.regie.r.stop" if va else "py.regie.r.go"), state="normal" if f.connecte else "disabled")
            b_fin.configure(state="normal" if f.connecte and change else "disabled")
            if not g.att and time.monotonic() - g.touche > 0.7:      # un curseur tenu ne revient pas en arriere
                force(i)
                if bal:
                    vitesse(v)

        def ferme():
            f.reg = None
            if g.apres:
                root.after_cancel(g.apres)
            w.destroy()
        w.protocol("WM_DELETE_WINDOW", ferme)
        f.reg = (w, maj, SimpleNamespace(teintes=teintes, force=_s1, vitesse=s2, bal=b_bal, fin=b_fin, ferme=ferme))
        maj()

    def etat_live(z):
        x = m.sync.get((z, "live"))
        return "arrete" if not x else "pause" if x.get("pause") is not None else "lance"

    def etats():
        for _nom, e, etat, l in f.lignes:
            v = etat()
            e.configure(text=_tr("py.regie.e." + v) if f.connecte else "")
            for x, inutile in l:
                x.configure(state="normal" if f.connecte and v not in inutile else "disabled")
        if f.reg:
            f.reg[1]()
        boutons_jeu()
        boutons_sc()

    # ---- morceaux
    p2 = ttk.Frame(nb, padding=8)
    nb.add(p2, text=_tr("py.regie.onglet.morceaux"))
    p2.columnconfigure(1, weight=1)
    p2.rowconfigure(4, weight=1)
    ttk.Label(p2, text=_tr("py.regie.zone")).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=2)
    f.c_zone = ttk.Combobox(p2, textvariable=f.v["zone"], state="readonly")
    f.c_zone.grid(row=0, column=1, sticky="ew", pady=2)
    f.c_zone.bind("<<ComboboxSelected>>", lambda e: etats())
    champ(p2, 1, "py.regie.dossier", "dir", state="readonly")
    b(p2, "py.regie.choisir", lambda: choisir_musique()).grid(row=1, column=2, padx=(6, 0))
    champ(p2, 2, "py.regie.site", "site")
    ttk.Label(p2, text=_tr("py.regie.site_aide", SOUS_DOSSIER), wraplength=760, justify="left").grid(row=3, column=0, columnspan=3, sticky="w", pady=(0, 4))
    cadre = ttk.Frame(p2)
    cadre.grid(row=4, column=0, columnspan=3, sticky="nsew")
    f.t_mor = ttk.Treeview(cadre, columns=("n", "nom", "duree"), show="headings", height=6, selectmode="browse")
    for c, l, a in (("n", 60, "e"), ("nom", 520, "w"), ("duree", 80, "e")):
        f.t_mor.heading(c, text=_tr("py.regie.col." + c), anchor=a)
        f.t_mor.column(c, width=l, anchor=a, stretch=c == "nom")
    s2 = ttk.Scrollbar(cadre, command=f.t_mor.yview)
    f.t_mor.configure(yscrollcommand=s2.set)
    s2.pack(side="right", fill="y")
    f.t_mor.pack(fill="both", expand=True)
    f.t_mor.bind("<Double-1>", lambda e: lancer() if f.t_mor.identify_row(e.y) else None)
    ttk.Label(p2, textvariable=f.v["joue"]).grid(row=5, column=0, columnspan=3, sticky="w", pady=4)
    bt = ttk.Frame(p2)
    bt.grid(row=6, column=0, columnspan=3, sticky="w")
    f.b_lancer, f.b_pause = b(bt, "py.regie.b.lancer", lambda: lancer()), b(bt, "py.regie.b.pause", lambda: pause())
    f.b_suiv, f.b_stop = b(bt, "py.regie.b.suivant", lambda: m.aller()), b(bt, "py.regie.b.arreter", lambda: m.lancer(m.arreter_jeu()))
    f.boucle = tk.BooleanVar(value=bool(garde.get("boucle")))
    f.bcl = [f.boucle.get()]
    f.boucle.trace_add("write", lambda *a: (f.bcl.__setitem__(0, bool(f.boucle.get())), garder(boucle=bool(f.boucle.get()))))
    for x in (f.b_lancer, f.b_pause, f.b_suiv, f.b_stop, ttk.Checkbutton(bt, text=_tr("py.regie.boucle"), variable=f.boucle)):
        x.pack(side="left", padx=(0, 6))

    def zone_jeu():
        i = f.c_zone.current()
        return f.region["lives"][i][0] if f.region and i >= 0 else ""

    def boutons_jeu():
        joue = f.lit is not None
        f.c_zone.configure(state="disabled" if joue else "readonly")
        f.b_lancer.configure(state="normal" if f.connecte and f.morceaux and zone_jeu() else "disabled")
        for x in (f.b_pause, f.b_suiv):
            x.configure(state="normal" if joue and f.connecte else "disabled")
        f.b_stop.configure(state="normal" if joue else "disabled")
        f.b_pause.configure(text=_tr("py.regie.b.reprendre" if joue and etat_live(f.lit[1]) == "pause" else "py.regie.b.pause"))

    def pause():
        c = "resume" if etat_live(f.lit[1]) == "pause" else "pause"
        m.lancer(m.bouton(_tr("py.regie.morceaux_ordre", _tr("py.regie.b.reprendre" if c == "resume" else "py.regie.b.pause")), ("live", f.lit[1], c)))

    def choisir_musique(d=None):
        d = d or filedialog.askdirectory(initialdir=f.v["dir"].get() or None, title=_tr("py.regie.dossier"))
        if d:
            f.v["dir"].set(d)
            charger_musique()

    def charger_musique():
        d = f.v["dir"].get()
        f.morceaux = []
        f.t_mor.delete(*f.t_mor.get_children())
        if not d:
            return
        if not os.path.isdir(d):
            return dit(_tr("py.regie.err.dossier", d))
        rates = []
        for n in sorted((x for x in os.listdir(d) if x.lower().endswith(regie.EXTS) and not x.startswith(".")), key=regie.cle_tri):
            p = os.path.join(d, n)
            t = mod.audio_duration(p) if os.path.isfile(p) else None
            if t and t > 0:
                f.morceaux.append((p, n, float(t)))
            else:
                rates.append(n)
        for i, (_p, n, t) in enumerate(f.morceaux):
            f.t_mor.insert("", "end", iid=str(i), values=(i + 1, n, mmss(t)))
        if rates:
            dit(_tr("py.regie.sans_duree", ", ".join(rates)))
        if not f.morceaux:
            dit(_tr("py.regie.err.musique", d))
        garder(dir=d)
        boutons_jeu()

    def lancer():
        """lance au morceau choisi dans la liste (le premier sans choix) ; pendant la lecture, passe a ce morceau"""
        if str(f.b_lancer["state"]) == "disabled":
            return
        i = int((f.t_mor.selection() or ("0",))[0])
        if f.lit is not None:
            return m.aller(i)
        site = f.v["site"].get().strip().rstrip("/")
        if not re.match(r"^https?://[^\s/?#]+[^\s?#]*$", site, re.I):
            return dit(_tr("py.regie.err.site"))
        garder(sites=dict(garde["sites"] if isinstance(garde.get("sites"), dict) else {}, **{f.region["nom"]: site}))
        f.lit = (None, zone_jeu())
        boutons_jeu()
        m.lancer(m.jouer(zone_jeu(), list(f.morceaux), f.region["dossier"] / SOUS_DOSSIER, site + "/" + SOUS_DOSSIER, 1.0, lambda: f.bcl[0], i))

    # ---- scenario
    p3 = ttk.Frame(nb, padding=8)
    nb.add(p3, text=_tr("py.regie.onglet.scenario"))
    p3.columnconfigure(1, weight=1)
    p3.rowconfigure(1, weight=1)
    ttk.Label(p3, text=_tr("py.regie.sc.source")).grid(row=0, column=0, sticky="w", padx=(0, 8))
    f.c_sc = ttk.Combobox(p3, textvariable=f.v["source"], state="readonly")
    f.c_sc.grid(row=0, column=1, sticky="ew", pady=2)
    f.c_sc.bind("<<ComboboxSelected>>", lambda e: montrer(f.region["scenes"][f.c_sc.current()][1]))
    b(p3, "py.regie.sc.ouvrir", lambda: ouvrir_sc()).grid(row=0, column=2, padx=(6, 0))
    f.t_sc = tk.Text(p3, height=10, wrap="none", undo=True)
    f.t_sc.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=4)
    f.t_sc.tag_configure("ici", underline=True, font=("TkFixedFont", 10, "bold"))
    bs = ttk.Frame(p3)
    bs.grid(row=2, column=0, columnspan=3, sticky="w")
    f.b_verif, f.b_sc = b(bs, "py.regie.sc.verifier", lambda: verifier()), b(bs, "py.regie.b.lancer", lambda: jouer_sc())
    f.b_scstop = b(bs, "py.regie.b.arreter", lambda: m.lancer(m.arreter_scene()))
    for x in (f.b_verif, f.b_sc, f.b_scstop):
        x.pack(side="left", padx=(0, 6))
    ttk.Label(p3, text=_tr("py.regie.sc.aide"), wraplength=760, justify="left").grid(row=3, column=0, columnspan=3, sticky="w", pady=(6, 0))
    f.sc = None

    def montrer(lignes):
        f.t_sc.delete("1.0", "end")
        f.t_sc.insert("1.0", "\n".join(lignes))

    def ouvrir_sc(p=None):
        p = p or filedialog.askopenfilename(title=_tr("py.regie.sc.ouvrir"), initialdir=str(f.region["dossier"]) if f.region else None, filetypes=[(_tr("py.regie.sc.fichiers"), "*.txt"), ("*", "*")])
        if not p:
            return
        try:
            montrer(Path(p).read_text(encoding="utf-8-sig").splitlines())
            f.v["source"].set(Path(p).name)
        except (OSError, ValueError) as e:
            dit(_tr("py.regie.err.json", Path(p).name, e))

    def verifier(muet=False):
        try:
            l = lire_scenario(f.t_sc.get("1.0", "end-1c").split("\n"), f.region)
        except Refus as e:
            return dit(e)
        if not muet:
            dit(_tr("py.regie.sc.bon", len(l)))
        return l

    def jouer_sc():
        l = verifier(True)
        if l:
            f.sc = l
            boutons_sc()
            m.lancer(m.scenario(f.v["source"].get() or _tr("py.regie.onglet.scenario"), l))

    def boutons_sc():
        f.b_sc.configure(state="normal" if f.connecte and not f.sc else "disabled")
        f.b_scstop.configure(state="normal" if f.sc else "disabled")
        f.t_sc.configure(state="disabled" if f.sc else "normal")

    # ---- region et connexion
    def choisir_region():
        d = filedialog.askdirectory(title=_tr("py.regie.region"), initialdir=str(f.region["dossier"].parent) if f.region else None)
        if not d:
            return
        c = trouver_config(d) or filedialog.askopenfilename(title=_tr("py.regie.config"), initialdir=d, filetypes=[("NOM.config.json", "*.config.json")])
        if c:
            ouvrir_region(c)

    def ouvrir_region(c):
        try:
            r = lire_region(c, mod, langue)
        except Refus as e:
            return dit(e)
        if f.connecte or f.lit:
            m.lancer(m.deconnecter())
        f.region, m.lampes = r, r["lampes"]
        if f.reg:
            f.reg[2].ferme()
        sites = garde.get("sites") if isinstance(garde.get("sites"), dict) else {}
        f.v["region"].set(str(r["dossier"]))
        f.v["serveur"].set(r["serveur"])
        f.v["salon"].set(r["salon"])
        f.v["cle"].set("")
        f.c_zone.configure(values=[n for _z, n in r["lives"]])
        f.v["zone"].set("")
        if r["lives"]:
            f.c_zone.current(0)
        else:
            dit(_tr("py.regie.sans_live"))
        f.c_sc.configure(values=[n for n, _l in r["scenes"]])
        f.v["source"].set("")
        f.v["site"].set(str(sites.get(r["nom"]) or ""))
        root.title("%s : %s" % (_tr("py.regie.titre"), r["nom"]))
        garder(region=str(c))
        lignes_zones()
        e_cle.focus_set()

    def connecter():
        if f.vit:
            return m.lancer(m.deconnecter())
        s, salon, cle = (f.v[k].get().strip() for k in ("serveur", "salon", "cle"))
        if not f.region:
            return dit(_tr("py.regie.err.region"))
        if not re.match(r"^wss?://\S+$", s, re.I):
            return dit(_tr("py.regie.err.serveur"))
        if not cle:
            return dit(_tr("py.regie.err.cle"))
        f.vit = True
        m.lancer(m.connecter(s, salon, cle))

    f.vit = False

    def evenement(g, *a):
        if g == "journal":
            dit(a[0])
        elif g == "connexion":
            f.connecte = a[0] == "oui"
            f.vit = a[0] in ("essai", "oui", "perdue")
            t = _tr("py.regie.co." + a[0], a[1])
            f.v["etat"].set(t)
            f.b_co.configure(text=_tr("py.regie.deconnecter" if f.vit else "py.regie.connecter"))
            if a[0] != "essai":
                dit(t)
            etats()
        elif g == "etat":
            etats()
        elif g == "morceau":
            f.lit = (a[0], f.lit[1] if f.lit else zone_jeu())
            f.t_mor.selection_set(str(a[0]))
            f.t_mor.see(str(a[0]))
            etats()
        elif g == "jeu":
            f.lit = None
            etats()
        elif g == "scenario":
            f.t_sc.tag_remove("ici", "1.0", "end")
            if a[0] is None:
                f.sc = None
            elif f.sc:
                n = f.sc[a[0]][0]
                f.t_sc.tag_add("ici", "%d.0" % n, "%d.end" % n)
                f.t_sc.see("%d.0" % n)
            boutons_sc()

    def horloge():
        """ou en est le morceau, d'apres le dernier message du serveur"""
        x = m.sync.get((f.lit[1], "live")) if f.lit and f.lit[0] is not None else None
        t = _tr("py.regie.rien")
        if x and f.lit[0] < len(f.morceaux):
            fait = x["pause"] if x.get("pause") is not None else x["now"] - x["t0"] + time.monotonic() - x["vu"]
            i = f.lit[0]
            t = _tr("py.regie.en_cours" if x.get("pause") is None else "py.regie.en_pause", i + 1, f.morceaux[i][1], mmss(min(fait, f.morceaux[i][2])), mmss(f.morceaux[i][2]))
        f.v["joue"].set(t)

    def pomper():
        try:
            while True:
                evenement(*f.file.get_nowait())
        except queue.Empty:
            pass
        horloge()
        f.apres = root.after(150, pomper)

    def fermer():
        root.after_cancel(f.apres)
        f.v["cle"].set("")
        m.fermer()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", fermer)
    f.fermer, f.ouvrir_region, f.choisir_musique, f.connecter, f.lancer, f.ouvrir_sc, f.jouer_sc, f.verifier, f.evenement = fermer, ouvrir_region, choisir_musique, connecter, lancer, ouvrir_sc, jouer_sc, verifier, evenement
    f.v["etat"].set(_tr("py.regie.co.non", ""))
    c = trouver_config(depart or garde.get("region") or "") if (depart or garde.get("region")) else None
    if c:
        ouvrir_region(c)
    elif depart:
        dit(_tr("py.regie.err.config", depart))
    if garde.get("dir"):
        charger_musique()
    etats()
    pomper()
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=_tr("py.regie.desc"), add_help=False)
    i18n_add_common(ap)
    ap.add_argument("region", nargs="?", help=_tr("py.regie.h_region"))
    a = ap.parse_args(argv)
    try:
        import tkinter as tk
        from tkinter import filedialog, ttk
    except ImportError:
        sys.exit(_tr("py.regie.sans_tk"))
    try:
        import websockets      # noqa: F401
    except ImportError:
        sys.exit(_tr("py.regie.sans_ws"))
    mod = regie.durees_module()
    if mod is None:
        sys.exit(_tr("py.regie.sans_glb2html"))
    f = fenetre(mod, tk, ttk, filedialog, a.region, _I18N.I18N_LANG)
    f.root.mainloop()


if __name__ == "__main__":
    main()
