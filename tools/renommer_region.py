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
        return "Le nom est vide ou commence ou finit par une espace."
    if len(nom) > 100:
        return "Le nom est trop long (100 caractères au plus)."
    if not re.fullmatch(r"[\w()\- ]+", nom):
        return "Le nom ne peut contenir que des lettres, des chiffres, _, -, des espaces et des parenthèses (ni point, ni barre oblique, ni caractère interdit par Windows)."
    if nom.upper() in RESERVES:
        return "Nom réservé par Windows."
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
        self.genre = ""                 # "region" ou "groupe"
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
        if self.genre == "region":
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
            if ctx["dedans"] and self.genre == "region" and nv.startswith(self.ancien + "."):     # Alpha.tiles/T_0.glb, Alpha.glb... (jamais « Alpha » seul : c'est un nom, pas un fichier)
                nv = self.nouveau + nv[len(self.ancien):]
            if cle == "thumb" and not nv.startswith("data:"):
                nv = self.nouvelle_vignette(nv)
            if nv != noeud:
                journal.append("%s : %s -> %s%s" % (chemin or "(texte)", court(noeud), court(nv), "   [adresse complète : vérifie que c'est bien ton site]" if re.match(r"https?://", noeud) else ""))
            return nv
        if isinstance(noeud, list):
            return [self.visiter(v, ctx, journal, "%s[%d]" % (chemin, i), cle) for i, v in enumerate(noeud)]
        if isinstance(noeud, dict):
            notre = False
            if self.genre == "region" and isinstance(noeud.get("url"), str):
                notre = self.texte_region(noeud["url"]) != noeud["url"]
            sortie = {}
            for k, v in noeud.items():
                sous = (chemin + "." + k) if chemin else k
                if isinstance(v, str) and self.genre == "region" and (notre or (ctx["config_propre"] and chemin == "")):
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


def preparer(dossier, nouveau, renommer_nom=True, renommer_salon=False, racine=None, maj_regions=True):
    """analyse sans rien écrire ; lève Erreur si le renommage est refusé"""
    p = Plan()
    dossier = Path(dossier)
    if not dossier.is_dir():
        raise Erreur("Dossier introuvable : %s" % dossier)
    p.dossier = dossier.resolve()
    p.racine = Path(racine).resolve() if racine else trouver_racine(p.dossier)
    if p.racine is None:
        raise Erreur("Ce dossier n'est pas dans un arbre Sites : aucun dossier parent ne contient index.html avec default.json, regions.json ou lib\\. "
                     "Choisis un dossier à l'intérieur de l'arbre, ou donne la racine (--root).")
    try:
        rel = p.dossier.relative_to(p.racine)
    except ValueError:
        raise Erreur("Le dossier n'est pas dans la racine %s." % p.racine)
    if not rel.parts:
        raise Erreur("C'est la racine de l'arbre : choisis le dossier d'une région ou d'un groupe de régions.")
    if rel.parts[0] in SAUTER or p.dossier.name in SAUTER:
        raise Erreur("« %s » n'est pas une région." % p.dossier.name)
    p.ancien, p.nouveau = p.dossier.name, nouveau
    msg = nom_refuse(nouveau)
    if msg:
        raise Erreur(msg)
    if nouveau == p.ancien:
        raise Erreur("C'est déjà le nom actuel.")
    p.renommer_nom, p.renommer_salon = bool(renommer_nom), bool(renommer_salon)
    parent_rel = "/".join(rel.parts[:-1])
    p.rel_ancien = "/".join(rel.parts)
    p.rel_nouveau = (parent_rel + "/" if parent_rel else "") + nouveau
    cible = p.dossier.parent / nouveau
    if cible.exists():
        try:
            meme = cible.samefile(p.dossier)       # Windows : Alpha -> alpha est le même dossier (changement de casse seul)
        except OSError:
            meme = False
        if not meme:
            raise Erreur("« %s » existe déjà dans %s : abandon, rien n'est modifié." % (nouveau, p.dossier.parent))
    marques = [p.ancien + s for s in (".config.json", ".glb", ".tiles.json", ".html")]
    if any((p.dossier / m).is_file() for m in marques):
        p.genre = "region"
        p.region_ancienne = p.rel_ancien + "/" + p.ancien
        p.region_nouvelle = p.rel_nouveau + "/" + nouveau
        for e in sorted(os.listdir(str(p.dossier))):
            nv = p.nouveau_nom_fichier(e)
            if nv is not None:
                p.renommages.append((e, nv))
        if (p.dossier / (p.ancien + ".html")).is_file():
            p.avertissements.append("%s.html est renommé, mais son contenu (salon, adresses) n'est pas modifié ; une page de la coquille commune n'en a pas besoin." % p.ancien)
        if nom_refuse(nouveau) == "" and " " in nouveau:
            p.avertissements.append("Le nom contient une espace : dans une adresse elle s'écrit %20 (oars2site écrit des _).")
    else:
        for chemin, dirs, files in os.walk(str(p.dossier)):
            dirs[:] = [d for d in dirs if d not in SAUTER and not d.endswith(".tiles")]
            p.regions_dedans += sum(1 for f in files if f.endswith(".config.json"))
        if not p.regions_dedans:
            raise Erreur("Ce dossier ne contient ni fichiers %s.* ni région : rien à renommer." % p.ancien)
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
    if p.genre == "region":
        for f in os.listdir(str(p.dossier)):
            q = p.dossier / f
            if f.endswith(".json") and q.is_file() and q not in candidats:
                candidats.append(q)
    if not maj_regions:
        p.avertissements.append("regions.json n'est pas modifié (case décochée) : la fiche de la carte garde l'ancienne adresse, à corriger à la main.")
    for q in sorted(candidats):
        try:
            brut = q.read_bytes()
            texte = brut.decode("utf-8-sig")
            obj = json.loads(texte)
        except (OSError, ValueError) as e:
            if any(s in q.name for s in (".config.json", "regions.json", "default.json")) and (q.parent == p.dossier or q.name in ("regions.json", "default.json")):
                p.avertissements.append("%s illisible, non modifié : %s" % (q.relative_to(p.racine).as_posix(), e))
            continue
        dedans = p.genre == "region" and q.parent == p.dossier
        ctx = {"dedans": dedans, "defaut": q.parent == p.racine and q.name == "default.json",
               "config_propre": dedans and q.name == p.ancien + ".config.json"}
        journal = []
        nouvel = p.visiter(obj, ctx, journal)
        if journal:
            p.modifs.append((q, brut, serialiser(nouvel, texte), journal))
            if serialiser(obj, texte) != brut.lstrip(b"\xef\xbb\xbf"):
                p.avertissements.append("%s : mise en forme normalisée à l'écriture (comme glb2html)." % q.relative_to(p.racine).as_posix())
    if p.genre == "region" and not p.renommer_salon:
        try:
            salon = json.loads((p.dossier / (p.ancien + ".config.json")).read_text(encoding="utf-8-sig")).get("room")
        except (OSError, ValueError, AttributeError):
            salon = None
        if salon == p.ancien:
            p.avertissements.append("Salon de présence « %s » gardé (sa clé est liée à ce nom) ; coche « renommer aussi le salon » pour le changer." % salon)
    return p


def apercu(p):
    L = ["Arbre : %s" % p.racine,
         "%s : %s  ->  %s" % ("Région" if p.genre == "region" else "Groupe de %d région(s)" % p.regions_dedans, p.rel_ancien, p.rel_nouveau)]
    if p.genre == "region":
        L.append("Adresse : ?region=%s  ->  ?region=%s" % (p.region_ancienne, p.region_nouvelle))
    L += ["", "Renommages :", "  %s\\  ->  %s\\" % (p.ancien, p.nouveau)]
    for a, b in p.renommages:
        L.append("    %s  ->  %s" % (a, b))
    if not p.renommages and p.genre == "groupe":
        L.append("    (le contenu du dossier garde ses noms)")
    L += ["", "Fichiers JSON modifiés (%d) :" % len(p.modifs)]
    for q, _, _, journal in p.modifs:
        L.append("  %s" % q.relative_to(p.racine).as_posix())
        for lig in journal:
            L.append("      " + lig)
    if not p.modifs:
        L.append("  (aucun)")
    if p.avertissements:
        L += ["", "À savoir :"] + ["  - " + a for a in p.avertissements]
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
            log.append("modifié : %s (ancien : %s)" % (q.relative_to(p.racine).as_posix(), bak.name))
        if p.genre == "region":
            for e in sorted(os.listdir(str(p.dossier))):       # relu : les .bak qu'on vient d'écrire suivent aussi
                nv = p.nouveau_nom_fichier(e)
                if nv is not None:
                    _renommer(p.dossier / e, p.dossier / nv, fait)
                    log.append("renommé : %s -> %s" % (e, nv))
        _renommer(p.dossier, p.dossier.parent / p.nouveau, fait)
        log.append("renommé : %s -> %s" % (p.rel_ancien, p.rel_nouveau))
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
        raise Erreur("Échec, tout est remis comme avant (un programme tient peut-être un fichier du dossier ouvert : explorateur, serveur, Blender) : %s" % e)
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
        self.fen.title("Renommer une région (arbre Sites)")
        self.fen.geometry("980x700")
        self.v_dossier = tk.StringVar(value=dossier)
        self.v_nouveau = tk.StringVar()
        self.v_nom = tk.BooleanVar(value=True)
        self.v_salon = tk.BooleanVar(value=False)
        self.v_regions = tk.BooleanVar(value=True)
        self.plan = None
        l1 = ttk.Frame(self.fen, padding=6); l1.pack(fill="x")
        ttk.Label(l1, text="Dossier à renommer :").pack(side="left")
        ttk.Entry(l1, textvariable=self.v_dossier).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(l1, text="Parcourir…", command=self.parcourir).pack(side="left")
        l2 = ttk.Frame(self.fen, padding=(6, 0)); l2.pack(fill="x")
        ttk.Label(l2, text="Nouveau nom :").pack(side="left")
        self.entree = ttk.Entry(l2, textvariable=self.v_nouveau, width=40); self.entree.pack(side="left", padx=6)
        ttk.Button(l2, text="Aperçu", command=self.apercu).pack(side="left")
        self.bouton = ttk.Button(l2, text="Renommer", command=self.renommer); self.bouton.pack(side="left", padx=6)
        self.bouton.state(["disabled"])
        l3 = ttk.Frame(self.fen, padding=(6, 4)); l3.pack(fill="x")
        ttk.Checkbutton(l3, text="mettre à jour la fiche de la région dans regions.json (adresse, vignette, nom)", variable=self.v_regions, command=self.invalider).pack(anchor="w")
        ttk.Checkbutton(l3, text="changer aussi le nom affiché sur la carte (« name » de regions.json, s'il vaut l'ancien nom)", variable=self.v_nom, command=self.invalider).pack(anchor="w")
        ttk.Checkbutton(l3, text="renommer aussi le salon de présence (« room ») : sa clé, côté serveur et dans les navigateurs, est liée à l'ancien nom", variable=self.v_salon, command=self.invalider).pack(anchor="w")
        self.etat = ttk.Label(self.fen, text="", padding=(6, 2)); self.etat.pack(fill="x")
        cadre = ttk.Frame(self.fen, padding=6); cadre.pack(fill="both", expand=True)
        self.sortie = tk.Text(cadre, wrap="none")
        asc = ttk.Scrollbar(cadre, command=self.sortie.yview)
        self.sortie.configure(yscrollcommand=asc.set)
        self.sortie.pack(side="left", fill="both", expand=True); asc.pack(side="left", fill="y")
        self.v_nouveau.trace_add("write", lambda *a: self.invalider())
        self.v_dossier.trace_add("write", lambda *a: self.invalider())
        self.afficher("Choisis le dossier à renommer (Parcourir…), tape le nouveau nom, puis Aperçu.")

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
        ch = filedialog.askdirectory(initialdir=init, title="Dossier à renommer (une région, ou un groupe de régions)", mustexist=True)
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
            self.etat.configure(text="Refusé.")
            self.afficher("REFUSÉ : %s" % e)
            return None
        self.etat.configure(text="Aperçu prêt : %d renommage(s), %d fichier(s) JSON modifié(s)." % (len(self.plan.renommages) + 1, len(self.plan.modifs)))
        self.afficher(apercu(self.plan))
        self.bouton.state(["!disabled"])
        return self.plan

    def renommer(self, confirmer=True):
        if self.plan is None:
            return
        from tkinter import messagebox
        p = self.plan
        if confirmer and not messagebox.askyesno("Renommer", "Renommer « %s » en « %s » ?\n%d fichier(s) JSON seront modifiés (ancienne version en .bak)." % (p.ancien, p.nouveau, len(p.modifs))):
            return
        try:
            log = appliquer(p)
        except Erreur as e:
            self.etat.configure(text="Échec.")
            self.afficher("ÉCHEC : %s" % e)
            return
        memo_ecrire(p.dossier.parent)
        self.plan = None
        self.bouton.state(["disabled"])
        self.v_dossier.set(str(p.dossier.parent / p.nouveau))
        self.etat.configure(text="Fait.")
        self.afficher("FAIT.\n\n" + "\n".join(log) + "\n\nPour revenir en arrière : renomme « %s » en « %s »." % (p.nouveau, p.ancien))


def gui(dossier=""):
    import tkinter as tk
    fen = tk.Tk()
    Fenetre(fen, dossier or "")
    fen.mainloop()
    return 0


def cli(argv):
    ap = argparse.ArgumentParser(description="Renomme un dossier d'un arbre Sites et tout ce qui en dépend (sans argument : fenêtre).")
    ap.add_argument("dossier", nargs="?", help="dossier à renommer (une région, ou un groupe de régions)")
    ap.add_argument("nouveau", nargs="?", help="nouveau nom du dossier")
    ap.add_argument("--apply", action="store_true", help="écrit (sinon : aperçu)")
    ap.add_argument("--rename-room", action="store_true", help="renomme aussi le salon de présence (room) et l'id de la fiche de la carte")
    ap.add_argument("--keep-name", action="store_true", help="ne change pas le nom affiché de la fiche de la carte")
    ap.add_argument("--no-regions-json", action="store_true", help="ne touche pas à regions.json (la fiche de la carte garde l'ancienne adresse)")
    ap.add_argument("--root", help="racine de l'arbre Sites (sinon : le parent qui a index.html et default.json ou regions.json)")
    a = ap.parse_args(argv)
    if not a.dossier and not a.nouveau:
        return gui()
    if not a.dossier or not a.nouveau:
        ap.error("donne le dossier et le nouveau nom (ou rien pour la fenêtre)")
    try:
        p = preparer(a.dossier, a.nouveau, not a.keep_name, a.rename_room, a.root, maj_regions=not a.no_regions_json)
        print(apercu(p))
        if not a.apply:
            print("\nAperçu seulement : ajoute --apply pour écrire.")
            return 0
        print()
        for lig in appliquer(p):
            print(lig)
        print("\nFait. Pour revenir en arrière : renomme « %s » en « %s »." % (p.nouveau, p.ancien))
        return 0
    except Erreur as e:
        print("REFUSÉ : %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, OSError):
        pass
    sys.exit(cli(sys.argv[1:]))
