#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""renommer_region.py : renomme un dossier d'un arbre « Sites » (celui de oars2site.py) et tout ce qui en dépend.

Sans argument : fenêtre (tkinter). On parcourt jusqu'au dossier à renommer, on tape le nouveau nom, « Aperçu » montre tout ce qui sera changé,
« Renommer » l'écrit. Pour revenir en arrière, il suffit de renommer dans l'autre sens.

Un dossier de région (Sites\\Alpha, qui contient Alpha.config.json, Alpha.glb ou Alpha.tiles.json...) :
  - le dossier devient Sites\\Nouveau et chaque fichier ou dossier Alpha.* devient Nouveau.* (Alpha.glb, Alpha.config.json, Alpha.zones.json,
    Alpha.tiles.json, Alpha.tiles\\, Alpha.overview.glb, Alpha.lights.json, Alpha.jpg, les .bak...) ; Alpha2.glb ne bouge pas ;
  - dans ces fichiers, les noms écrits à l'intérieur suivent (Alpha.tiles.json : « file » et « source » ; Alpha.config.json : « tiles ») ;
  - partout dans l'arbre, les adresses ?region=Alpha/Alpha deviennent ?region=Nouveau/Nouveau (regions.json, default.json, portails des zones
    des autres régions, carte de chaque config.json) ; la vignette (« thumb ») de regions.json suit ;
  - la fiche de la carte : « name » change s'il vaut le nom de la région (case « nom affiché ») ; le salon de présence (« room », et l'« id » qui en
    dérive) ne change que si on le demande : sa clé, côté serveur de présence, et dans les navigateurs, est liée à l'ancien nom.
Un dossier qui regroupe des régions (Sites\\Groupe\\Alpha\\...) : le dossier est renommé et les adresses ?region=Groupe/... suivent.
Chaque fichier JSON modifié garde son ancienne version en FICHIER.bak. Les fichiers du dossier Sites_work (journaux) et les OAR ne sont pas touchés.
Les pages autonomes NOM.html (pas la coquille commune) sont renommées mais leur contenu ne l'est pas.

En ligne de commande (aperçu par défaut, --apply pour écrire) :
    python renommer_region.py "...\\Sites\\Alpha" Nouveau [--apply] [--rename-room] [--keep-name] [--no-regions-json] [--root "...\\Sites"]
Code de sortie : 0 réussi (ou aperçu), 1 refusé ou échec. Python 3.8 ou plus.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

# <<I18N_PY>>
def _i18n_boot():   # depuis les sources : charge src/i18n_py.py ; fabriqué par build.py (dist\\) : ce bloc est remplacé par le texte de i18n_py.py avec les langues intégrées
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

RESERVES = {"CON", "PRN", "AUX", "NUL"} | {"COM%d" % i for i in range(1, 10)} | {"LPT%d" % i for i in range(1, 10)}
SAUTER = {"lib", "_bak", "node_modules"}     # dossiers qu'on ne parcourt pas
ABREGE = 110


class Erreur(Exception):
    pass


def _slug(s):
    """même règle que glb2html (identifiant de la fiche de la carte)"""
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9_-]+", "-", str(s or "").lower()))[:40]


def nom_refuse(nom):
    """texte du refus, ou '' si le nom convient (un seul nom de dossier : lettres, chiffres, _, -, espace, parenthèses)"""
    if not nom or nom != nom.strip():
        return _tr("py.renommer.name.empty")
    if len(nom) > 100:
        return _tr("py.renommer.name.long")
    if not re.fullmatch(r"[\w()\- ]+", nom):
        return _tr("py.renommer.name.chars")
    if nom.upper() in RESERVES:
        return _tr("py.renommer.name.reserved")
    return ""


def trouver_racine(dossier):
    """le dossier parent qui est la racine d'un arbre Sites : index.html (coquille commune) + default.json, regions.json ou lib\\"""
    for anc in Path(dossier).resolve().parents:
        if (anc / "index.html").is_file() and ((anc / "default.json").is_file() or (anc / "regions.json").is_file() or (anc / "lib").is_dir()):
            return anc
    return None


def court(v):
    t = json.dumps(v, ensure_ascii=False) if not isinstance(v, str) else v
    return t if len(t) <= ABREGE else t[:ABREGE - 1] + "…"


def detecter_indent(texte):
    if "\n" not in texte.strip():
        return None
    for lig in texte.split("\n")[1:]:
        m = re.match(r"^(\t+|[ ]+)\S", lig)
        if m:
            return "\t" if m.group(1)[0] == "\t" else len(m.group(1))
    return None


def serialiser(obj, modele):
    t = json.dumps(obj, ensure_ascii=False, indent=detecter_indent(modele))
    if modele.endswith("\n"):
        t += "\n"
    if "\r\n" in modele:          # fichier écrit sous Windows en mode texte : on garde ses fins de ligne
        t = t.replace("\n", "\r\n")
    return t.encode("utf-8")


class Plan:
    def __init__(self):
        self.racine = self.dossier = None
        self.ancien = self.nouveau = ""
        self.genre = ""                 # "region", "groupe" ou "plat" (site à plat d'un paquet d'exemple : la région est dans la racine, sans dossier à elle)
        self.rel_ancien = self.rel_nouveau = ""
        self.region_ancienne = self.region_nouvelle = ""
        self.renommages = []            # (ancien nom, nouveau nom) des entrées du dossier
        self.modifs = []                # (chemin, ancien octets, nouveaux octets, [lignes])
        self.avertissements = []
        self.regions_dedans = 0
        self.renommer_nom = True
        self.renommer_salon = False

    # ---- adresses ?region=
    def nouvelle_region(self, chemin):
        if self.genre in ("region", "plat"):
            return self.region_nouvelle if chemin == self.region_ancienne else None
        pre = self.rel_ancien + "/"
        return self.rel_nouveau + "/" + chemin[len(pre):] if chemin.startswith(pre) else None

    def texte_region(self, s):
        def rempl(m):
            cap = m.group(2)
            brut = urllib.parse.unquote(cap)
            nv = self.nouvelle_region(brut)
            if nv is None:
                return m.group(0)
            return m.group(1) + (urllib.parse.quote(nv, safe="/") if cap != brut else nv)
        return re.sub(r"(region=)([^#&]*)", rempl, s)

    def nouvelle_vignette(self, s):
        if self.genre == "plat":          # NOM.jpg (même nom que les fichiers de la région) suit ; vignette.jpg et les autres restent
            return self.nouveau + s[len(self.ancien):] if s.startswith(self.ancien + ".") else s
        pre = self.rel_ancien + "/"
        if not s.startswith(pre):
            return s
        reste = s[len(pre):]
        if self.genre == "region" and reste.startswith(self.ancien + "."):
            reste = self.nouveau + reste[len(self.ancien):]
        return self.rel_nouveau + "/" + reste

    def nouveau_nom_fichier(self, nom):
        """Alpha -> Nouveau ; Alpha.xxx -> Nouveau.xxx ; autre chose : None"""
        if nom == self.ancien or nom.startswith(self.ancien + "."):
            return self.nouveau + nom[len(self.ancien):]
        return None

    # ---- parcours d'un objet JSON
    def visiter(self, noeud, ctx, journal, chemin="", cle=None):
        if isinstance(noeud, str):
            nv = self.texte_region(noeud)
            if ctx["dedans"] and self.genre in ("region", "plat") and nv.startswith(self.ancien + "."):     # Alpha.tiles/T_0.glb, Alpha.glb... (jamais « Alpha » seul : c'est un nom, pas un fichier)
                nv = self.nouveau + nv[len(self.ancien):]
            if cle == "thumb" and not nv.startswith("data:"):
                nv = self.nouvelle_vignette(nv)
            if nv != noeud:
                journal.append("%s : %s -> %s%s" % (chemin or _tr("py.renommer.log.text"), court(noeud), court(nv), _tr("py.renommer.log.fullurl") if re.match(r"https?://", noeud) else ""))
            return nv
        if isinstance(noeud, list):
            return [self.visiter(v, ctx, journal, "%s[%d]" % (chemin, i), cle) for i, v in enumerate(noeud)]
        if isinstance(noeud, dict):
            notre = False
            if self.genre in ("region", "plat") and isinstance(noeud.get("url"), str):
                notre = self.texte_region(noeud["url"]) != noeud["url"]
            sortie = {}
            for k, v in noeud.items():
                sous = (chemin + "." + k) if chemin else k
                if isinstance(v, str) and self.genre in ("region", "plat") and (notre or (ctx["config_propre"] and chemin == "")):
                    nv = v
                    if k == "name" and notre and self.renommer_nom and v == self.ancien:
                        nv = self.nouveau
                    elif k == "room" and self.renommer_salon and v == self.ancien:
                        nv = self.nouveau
                    elif k == "id" and notre and self.renommer_salon and v == _slug(self.ancien) and _slug(self.nouveau):
                        nv = _slug(self.nouveau)
                    if nv != v:
                        journal.append("%s : %s -> %s" % (sous, court(v), court(nv)))
                        sortie[k] = nv
                        continue
                if k == "region" and ctx["defaut"] and isinstance(v, str):
                    nr = self.nouvelle_region(v)
                    if nr is not None:
                        journal.append("%s : %s -> %s" % (sous, court(v), court(nr)))
                        sortie[k] = nr
                        continue
                sortie[k] = self.visiter(v, ctx, journal, sous, k)
            return sortie
        return noeud


def site_a_plat(dossier):
    """nom de la région d'un site à plat (paquet d'exemple : index.html, default.json {"region": "NOM"}, NOM.glb ou NOM.config.json dans le même dossier), sinon None"""
    d = Path(dossier)
    if not (d / "index.html").is_file() or not (d / "default.json").is_file():
        return None
    try:
        nom = json.loads((d / "default.json").read_text(encoding="utf-8-sig")).get("region")
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(nom, str) or not nom or "/" in nom or "\\" in nom:
        return None
    return nom if any((d / (nom + e)).is_file() for e in (".config.json", ".glb", ".tiles.json")) else None


def preparer(dossier, nouveau, renommer_nom=True, renommer_salon=False, racine=None, maj_regions=True):
    """analyse sans rien écrire ; lève Erreur si le renommage est refusé"""
    p = Plan()
    dossier = Path(dossier)
    if not dossier.is_dir():
        raise Erreur(_tr("py.renommer.err.nodir", dossier))
    p.dossier = dossier.resolve()
    p.racine = Path(racine).resolve() if racine else (trouver_racine(p.dossier) or (p.dossier if site_a_plat(p.dossier) else None))
    if p.racine is None:
        raise Erreur(_tr("py.renommer.err.noroot"))
    try:
        rel = p.dossier.relative_to(p.racine)
    except ValueError:
        raise Erreur(_tr("py.renommer.err.notinroot", p.racine))
    plat = None
    if not rel.parts:
        plat = site_a_plat(p.dossier)
        if plat is None:
            raise Erreur(_tr("py.renommer.err.isroot"))
    elif rel.parts[0] in SAUTER or p.dossier.name in SAUTER:
        raise Erreur(_tr("py.renommer.err.notregion", p.dossier.name))
    p.ancien, p.nouveau = (plat or p.dossier.name), nouveau
    msg = nom_refuse(nouveau)
    if msg:
        raise Erreur(msg)
    if nouveau == p.ancien:
        raise Erreur(_tr("py.renommer.err.same"))
    p.renommer_nom, p.renommer_salon = bool(renommer_nom), bool(renommer_salon)
    parent_rel = "/".join(rel.parts[:-1])
    p.rel_ancien = "/".join(rel.parts) if not plat else p.ancien
    p.rel_nouveau = ((parent_rel + "/" if parent_rel else "") + nouveau) if not plat else nouveau
    cible = p.dossier.parent / nouveau
    if plat:
        deja = [e for e in sorted(os.listdir(str(p.dossier))) if (e == nouveau or e.startswith(nouveau + ".")) and p.nouveau_nom_fichier(e) is None]
        if deja:
            raise Erreur(_tr("py.renommer.err.exists", deja[0], p.dossier))
    elif cible.exists():
        try:
            meme = cible.samefile(p.dossier)       # Windows : Alpha -> alpha est le même dossier (changement de casse seul)
        except OSError:
            meme = False
        if not meme:
            raise Erreur(_tr("py.renommer.err.exists", nouveau, p.dossier.parent))
    marques = [p.ancien + s for s in (".config.json", ".glb", ".tiles.json", ".html")]
    if plat or any((p.dossier / m).is_file() for m in marques):
        p.genre = "plat" if plat else "region"
        p.region_ancienne = p.ancien if plat else p.rel_ancien + "/" + p.ancien
        p.region_nouvelle = nouveau if plat else p.rel_nouveau + "/" + nouveau
        for e in sorted(os.listdir(str(p.dossier))):
            nv = p.nouveau_nom_fichier(e)
            if nv is not None:
                p.renommages.append((e, nv))
        if (p.dossier / (p.ancien + ".html")).is_file():
            p.avertissements.append(_tr("py.renommer.warn.html", p.ancien))
        if nom_refuse(nouveau) == "" and " " in nouveau:
            p.avertissements.append(_tr("py.renommer.warn.space"))
    else:
        for chemin, dirs, files in os.walk(str(p.dossier)):
            dirs[:] = [d for d in dirs if d not in SAUTER and not d.endswith(".tiles")]
            p.regions_dedans += sum(1 for f in files if f.endswith(".config.json"))
        if not p.regions_dedans:
            raise Erreur(_tr("py.renommer.err.empty", p.ancien))
        p.genre = "groupe"
    # ---- fichiers JSON à relire
    candidats = []
    for chemin, dirs, files in os.walk(str(p.racine)):
        dirs[:] = [d for d in dirs if d not in SAUTER and not d.startswith(".") and not d.endswith(".tiles")]
        for f in files:
            if f == "regions.json" and not maj_regions:
                continue
            if f in ("regions.json", "default.json") or f.endswith(".config.json") or f.endswith(".zones.json"):
                candidats.append(Path(chemin) / f)
    if p.genre in ("region", "plat"):
        for f in os.listdir(str(p.dossier)):
            q = p.dossier / f
            if p.genre == "plat" and not f.startswith(p.ancien + "."):
                continue
            if f.endswith(".json") and q.is_file() and q not in candidats:
                candidats.append(q)
    if not maj_regions:
        p.avertissements.append(_tr("py.renommer.warn.noregions"))
    for q in sorted(candidats):
        try:
            brut = q.read_bytes()
            texte = brut.decode("utf-8-sig")
            obj = json.loads(texte)
        except (OSError, ValueError) as e:
            if any(s in q.name for s in (".config.json", "regions.json", "default.json")) and (q.parent == p.dossier or q.name in ("regions.json", "default.json")):
                p.avertissements.append(_tr("py.renommer.warn.unreadable", q.relative_to(p.racine).as_posix(), e))
            continue
        dedans = (p.genre == "region" and q.parent == p.dossier) or (p.genre == "plat" and q.parent == p.dossier and q.name.startswith(p.ancien + "."))
        ctx = {"dedans": dedans, "defaut": q.parent == p.racine and q.name == "default.json",
               "config_propre": dedans and q.name == p.ancien + ".config.json"}
        journal = []
        nouvel = p.visiter(obj, ctx, journal)
        if journal:
            p.modifs.append((q, brut, serialiser(nouvel, texte), journal))
            if serialiser(obj, texte) != brut.lstrip(b"\xef\xbb\xbf"):
                p.avertissements.append(_tr("py.renommer.warn.format", q.relative_to(p.racine).as_posix()))
    if p.genre in ("region", "plat") and not p.renommer_salon:
        try:
            salon = json.loads((p.dossier / (p.ancien + ".config.json")).read_text(encoding="utf-8-sig")).get("room")
        except (OSError, ValueError, AttributeError):
            salon = None
        if salon == p.ancien:
            p.avertissements.append(_tr("py.renommer.warn.room", salon))
    return p


def apercu(p):
    L = [_tr("py.renommer.pv.tree", p.racine),
         "%s : %s  ->  %s" % (_tr("py.renommer.pv.region") if p.genre == "region" else _tr("py.renommer.pv.flat") if p.genre == "plat" else _tr("py.renommer.pv.group", p.regions_dedans), p.rel_ancien, p.rel_nouveau)]
    if p.genre in ("region", "plat"):
        L.append(_tr("py.renommer.pv.address", p.region_ancienne, p.region_nouvelle))
    L += ["", _tr("py.renommer.pv.renames_flat" if p.genre == "plat" else "py.renommer.pv.renames")]
    if p.genre != "plat":
        L.append("  %s\\  ->  %s\\" % (p.ancien, p.nouveau))
    for a, b in p.renommages:
        L.append("    %s  ->  %s" % (a, b))
    if not p.renommages and p.genre == "groupe":
        L.append(_tr("py.renommer.pv.contentkept"))
    L += ["", _tr("py.renommer.pv.json", len(p.modifs))]
    for q, _, _, journal in p.modifs:
        L.append("  %s" % q.relative_to(p.racine).as_posix())
        for lig in journal:
            L.append("      " + lig)
    if not p.modifs:
        L.append(_tr("py.renommer.pv.none"))
    if p.avertissements:
        L += ["", _tr("py.renommer.pv.notes")] + ["  - " + a for a in p.avertissements]
    return "\n".join(L)


def _renommer(src, dst, fait):
    """os.rename, avec deux temps quand seule la casse change (Windows) ; fait reçoit (src, dst) pour pouvoir défaire"""
    if str(src).lower() == str(dst).lower() and str(src) != str(dst):
        tmp = Path(str(src) + ".tmp_renommage")
        os.rename(str(src), str(tmp))
        fait.append((src, tmp))
        os.rename(str(tmp), str(dst))
        fait.append((tmp, dst))
    else:
        os.rename(str(src), str(dst))
        fait.append((src, dst))


def appliquer(p):
    """écrit : JSON d'abord (avec .bak), puis les fichiers du dossier, puis le dossier. Rend les lignes du compte rendu. Défait les renommages si l'un échoue."""
    log, ecrits, fait = [], [], []
    try:
        for q, brut, nouveau, journal in p.modifs:
            bak = q.with_name(q.name + ".bak")
            bak.write_bytes(brut)
            tmp = q.with_name(q.name + ".tmp_renommage")
            tmp.write_bytes(nouveau)
            os.replace(str(tmp), str(q))
            ecrits.append((q, brut))
            log.append(_tr("py.renommer.ap.modified", q.relative_to(p.racine).as_posix(), bak.name))
        if p.genre in ("region", "plat"):
            for e in sorted(os.listdir(str(p.dossier))):       # relu : les .bak qu'on vient d'écrire suivent aussi
                nv = p.nouveau_nom_fichier(e)
                if nv is not None:
                    _renommer(p.dossier / e, p.dossier / nv, fait)
                    log.append(_tr("py.renommer.ap.renamed", e, nv))
        if p.genre != "plat":          # un site à plat garde son dossier : seuls les fichiers NOM.* changent
            _renommer(p.dossier, p.dossier.parent / p.nouveau, fait)
            log.append(_tr("py.renommer.ap.renamed", p.rel_ancien, p.rel_nouveau))
    except OSError as e:
        for src, dst in reversed(fait):
            try:
                os.rename(str(dst), str(src))
            except OSError:
                pass
        for q, brut in ecrits:
            try:
                q.write_bytes(brut)
            except OSError:
                pass
        raise Erreur(_tr("py.renommer.ap.fail", e))
    return log


# ----------------------------------------------------------------------------------------------------------------------------- fenêtre
FICHIER_MEMO = Path.home() / ".web3d_renommer_region.json"


def memo_lire():
    try:
        return json.loads(FICHIER_MEMO.read_text(encoding="utf-8")).get("dernier", "")
    except (OSError, ValueError, AttributeError):
        return ""


def memo_ecrire(dossier):
    try:
        FICHIER_MEMO.write_text(json.dumps({"dernier": str(dossier)}, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


class Fenetre:
    def __init__(self, tk_racine, dossier=""):
        import tkinter as tk
        from tkinter import ttk
        self.tk, self.ttk = tk, ttk
        self.fen = tk_racine
        self.fen.title(_tr("py.renommer.win.title"))
        self.fen.geometry("980x700")
        self.v_dossier = tk.StringVar(value=dossier)
        self.v_nouveau = tk.StringVar()
        self.v_nom = tk.BooleanVar(value=True)
        self.v_salon = tk.BooleanVar(value=False)
        self.v_regions = tk.BooleanVar(value=True)
        self.plan = None
        l1 = ttk.Frame(self.fen, padding=6); l1.pack(fill="x")
        ttk.Label(l1, text=_tr("py.renommer.win.folder")).pack(side="left")
        ttk.Entry(l1, textvariable=self.v_dossier).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(l1, text=_tr("py.renommer.win.browse"), command=self.parcourir).pack(side="left")
        l2 = ttk.Frame(self.fen, padding=(6, 0)); l2.pack(fill="x")
        ttk.Label(l2, text=_tr("py.renommer.win.newname")).pack(side="left")
        self.entree = ttk.Entry(l2, textvariable=self.v_nouveau, width=40); self.entree.pack(side="left", padx=6)
        ttk.Button(l2, text=_tr("py.renommer.win.preview"), command=self.apercu).pack(side="left")
        self.bouton = ttk.Button(l2, text=_tr("py.renommer.win.rename"), command=self.renommer); self.bouton.pack(side="left", padx=6)
        self.bouton.state(["disabled"])
        l3 = ttk.Frame(self.fen, padding=(6, 4)); l3.pack(fill="x")
        ttk.Checkbutton(l3, text=_tr("py.renommer.win.cb.regions"), variable=self.v_regions, command=self.invalider).pack(anchor="w")
        ttk.Checkbutton(l3, text=_tr("py.renommer.win.cb.name"), variable=self.v_nom, command=self.invalider).pack(anchor="w")
        ttk.Checkbutton(l3, text=_tr("py.renommer.win.cb.room"), variable=self.v_salon, command=self.invalider).pack(anchor="w")
        self.etat = ttk.Label(self.fen, text="", padding=(6, 2)); self.etat.pack(fill="x")
        cadre = ttk.Frame(self.fen, padding=6); cadre.pack(fill="both", expand=True)
        self.sortie = tk.Text(cadre, wrap="none")
        asc = ttk.Scrollbar(cadre, command=self.sortie.yview)
        self.sortie.configure(yscrollcommand=asc.set)
        self.sortie.pack(side="left", fill="both", expand=True); asc.pack(side="left", fill="y")
        self.v_nouveau.trace_add("write", lambda *a: self.invalider())
        self.v_dossier.trace_add("write", lambda *a: self.invalider())
        self.afficher(_tr("py.renommer.win.hint"))

    def afficher(self, texte):
        self.sortie.delete("1.0", "end")
        self.sortie.insert("1.0", texte)

    def invalider(self):
        self.plan = None
        self.bouton.state(["disabled"])

    def parcourir(self):
        from tkinter import filedialog
        d = self.v_dossier.get().strip() or memo_lire()
        init = d if d and Path(d).exists() else (str(Path(d).parent) if d and Path(d).parent.exists() else str(Path.home()))
        ch = filedialog.askdirectory(initialdir=init, title=_tr("py.renommer.win.dialog"), mustexist=True)
        if ch:
            self.v_dossier.set(os.path.normpath(ch))
            memo_ecrire(Path(ch).parent)
            self.entree.focus_set()

    def apercu(self):
        self.plan = None
        self.bouton.state(["disabled"])
        try:
            self.plan = preparer(self.v_dossier.get().strip(), self.v_nouveau.get(), self.v_nom.get(), self.v_salon.get(), maj_regions=self.v_regions.get())
        except Erreur as e:
            self.etat.configure(text=_tr("py.renommer.win.refused"))
            self.afficher(_tr("py.renommer.refused", e))
            return None
        self.etat.configure(text=_tr("py.renommer.win.ready", len(self.plan.renommages) + 1, len(self.plan.modifs)))
        self.afficher(apercu(self.plan))
        self.bouton.state(["!disabled"])
        return self.plan

    def renommer(self, confirmer=True):
        if self.plan is None:
            return
        from tkinter import messagebox
        p = self.plan
        if confirmer and not messagebox.askyesno(_tr("py.renommer.win.rename"), _tr("py.renommer.win.confirm", p.ancien, p.nouveau, len(p.modifs))):
            return
        try:
            log = appliquer(p)
        except Erreur as e:
            self.etat.configure(text=_tr("py.renommer.win.failed"))
            self.afficher(_tr("py.renommer.failed", e))
            return
        memo_ecrire(p.dossier.parent)
        self.plan = None
        self.bouton.state(["disabled"])
        self.v_dossier.set(str(p.dossier if p.genre == "plat" else p.dossier.parent / p.nouveau))
        self.etat.configure(text=_tr("py.renommer.win.done"))
        self.afficher(_tr("py.renommer.win.report", "\n".join(log), p.nouveau, p.ancien))


def gui(dossier=""):
    import tkinter as tk
    fen = tk.Tk()
    Fenetre(fen, dossier or "")
    fen.mainloop()
    return 0


def cli(argv):
    ap = argparse.ArgumentParser(description=_tr("py.renommer.desc"), add_help=False)
    i18n_add_common(ap)
    ap.add_argument("dossier", nargs="?", help=_tr("py.renommer.help.folder"))
    ap.add_argument("nouveau", nargs="?", help=_tr("py.renommer.help.new"))
    ap.add_argument("--apply", action="store_true", help=_tr("py.renommer.help.apply"))
    ap.add_argument("--rename-room", action="store_true", help=_tr("py.renommer.help.room"))
    ap.add_argument("--keep-name", action="store_true", help=_tr("py.renommer.help.keepname"))
    ap.add_argument("--no-regions-json", action="store_true", help=_tr("py.renommer.help.noregions"))
    ap.add_argument("--root", help=_tr("py.renommer.help.root"))
    a = ap.parse_args(argv)
    if not a.dossier and not a.nouveau:
        return gui()
    if not a.dossier or not a.nouveau:
        ap.error(_tr("py.renommer.err.args"))
    try:
        p = preparer(a.dossier, a.nouveau, not a.keep_name, a.rename_room, a.root, maj_regions=not a.no_regions_json)
        print(apercu(p))
        if not a.apply:
            print("\n" + _tr("py.renommer.cli.previewonly"))
            return 0
        print()
        for lig in appliquer(p):
            print(lig)
        print("\n" + _tr("py.renommer.cli.done", p.nouveau, p.ancien))
        return 0
    except Erreur as e:
        print(_tr("py.renommer.refused", e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass
    sys.exit(cli(sys.argv[1:]))
