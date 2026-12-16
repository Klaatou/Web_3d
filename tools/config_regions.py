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

ABSENT = "<absent>"
# (cle du config.json, libelle, genre)
REGLAGES = [
    ("presenceUrl", "Serveur de présence (ws:// ou wss://, vide = aucun)", "url"),
    ("room", "Salon de présence (@nom = nom de la région)", "texte"),
    ("spectate", "Voir les visiteurs en promenade depuis la vue globale", "bool"),
    ("chat", "Chat entre visiteurs", "bool"),
    ("fly", "Vol en promenade (touche F)", "bool"),
    ("walk", "Mode promenade", "bool"),
    ("mapUrl", "Carte des mondes : adresse de regions.json", "texte"),
    ("noExport", "Cacher « Exporter » aux visiteurs (le créateur le garde)", "bool"),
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
        return u, "l'adresse doit commencer par ws:// ou wss://", None
    v = re.sub(r"^(wss?://)(0\.0\.0\.0)(?=[:/]|$)", r"\g<1>127.0.0.1", u, flags=re.I)
    return v, None, ("0.0.0.0 remplacé par 127.0.0.1" if v != u else None)


def calculer(cfg, nom, choix):
    """Nouveau dictionnaire (ordre des cles conserve) et liste des changements (cle, ancien, nouveau). choix : cle -> valeur, seulement les reglages appliques."""
    new = dict(cfg)
    for cle, val in choix.items():
        if cle == "noExport":
            if val:
                new["noExport"] = True
            else:
                new.pop("noExport", None)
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
            return ["ERREUR : %s (%s)" % (err, fix["presenceUrl"])], -1
        fix["presenceUrl"] = u
        if avert:
            out.append("avertissement : " + avert)
    for p in configs:
        nom = nom_region(p)
        try:
            ancien = p.read_bytes()
            cfg = json.loads(ancien.decode("utf-8-sig"))
            if not isinstance(cfg, dict):
                raise ValueError("pas un objet JSON")
        except (OSError, ValueError) as e:
            out.append("[saut] %s : illisible (%s)" % (nom, e))
            continue
        new, chg = calculer(cfg, nom, fix)
        if not chg:
            out.append("[inchangé] %s" % nom)
            continue
        nb += 1
        out.append("[%s] %s" % ("écrit" if appliquer else "à changer", nom))
        for k, a, b in chg:
            out.append("    %s : %s -> %s" % (k, json.dumps(a, ensure_ascii=False) if a != ABSENT else ABSENT, json.dumps(b, ensure_ascii=False) if b != ABSENT else "(retiré)"))
        if appliquer:
            ecrire(p, new, ancien)
    return out, nb


# ---------------------------------------------------------------- ligne de commande

def cli(argv):
    ap = argparse.ArgumentParser(description="Réglages principaux de NOM.config.json (présence, chat, vol...) pour une ou plusieurs régions.")
    ap.add_argument("dossier", nargs="?", help="dossier des sites (Sites\\Région\\Région.config.json) ou un fichier .config.json ; absent : fenêtre")
    ap.add_argument("--only", help="expression régulière : seulement les régions dont le nom correspond (casse ignorée)")
    ap.add_argument("--apply", action="store_true", help="écrit les changements (sinon : aperçu)")
    ap.add_argument("--presence-url", dest="presenceUrl")
    ap.add_argument("--room", dest="room", help="salon ; @nom = nom de la région")
    for cle, a, b in (("spectate", "--spectate", "--no-spectate"), ("chat", "--chat", "--no-chat"), ("fly", "--fly", "--no-fly"), ("walk", "--walk", "--no-walk"), ("noExport", "--no-export", "--allow-export")):
        ap.add_argument(a, dest=cle, action="store_const", const=True)
        ap.add_argument(b, dest=cle, action="store_const", const=False)
    ap.add_argument("--map-url", dest="mapUrl")
    a = ap.parse_args(argv)
    if not a.dossier:
        return gui()
    choix = {k: getattr(a, k) for k, _, _ in REGLAGES if getattr(a, k) is not None}
    if not choix:
        ap.error("aucun réglage demandé")
    cfgs = trouver_configs(a.dossier)
    if a.only:
        rx = re.compile(a.only, re.I)
        cfgs = [p for p in cfgs if rx.search(nom_region(p))]
    if not cfgs:
        print("Aucun .config.json trouvé.")
        return 1
    out, nb = traiter(cfgs, choix, a.apply)
    print("\n".join(out))
    if nb < 0:
        return 1
    print("\n%d fichier(s) %s sur %d." % (nb, "modifié(s)" if a.apply else "à modifier (aperçu : ajouter --apply pour écrire)", len(cfgs)))
    return 0


# ---------------------------------------------------------------- fenetre

def gui(dossier=""):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    fen = tk.Tk()
    fen.title("Réglages des régions (config.json)")
    fen.geometry("980x700")
    var_dossier = tk.StringVar(value=dossier)
    configs = []
    lig = ttk.Frame(fen, padding=6)
    lig.pack(fill="x")
    ttk.Label(lig, text="Dossier des sites :").pack(side="left")
    ttk.Entry(lig, textvariable=var_dossier).pack(side="left", fill="x", expand=True, padx=6)
    corps = ttk.Frame(fen, padding=6)
    corps.pack(fill="both", expand=True)
    gauche = ttk.Frame(corps)
    gauche.pack(side="left", fill="y")
    ttk.Label(gauche, text="Régions (Ctrl/Maj pour en choisir plusieurs)").pack(anchor="w")
    liste = tk.Listbox(gauche, selectmode="extended", width=34, exportselection=False)
    ascen = ttk.Scrollbar(gauche, command=liste.yview)
    liste.configure(yscrollcommand=ascen.set)
    liste.pack(side="left", fill="y", expand=True)
    ascen.pack(side="left", fill="y")
    droite = ttk.Frame(corps)
    droite.pack(side="left", fill="both", expand=True, padx=(10, 0))
    ttk.Label(droite, text="Coche « appliquer » pour chaque réglage à écrire ; le reste n'est pas touché.").pack(anchor="w")
    grille = ttk.Frame(droite)
    grille.pack(fill="x", pady=4)
    app, val = {}, {}
    for i, (cle, lib, genre) in enumerate(REGLAGES):
        app[cle] = tk.BooleanVar(value=False)
        ttk.Checkbutton(grille, text="appliquer", variable=app[cle]).grid(row=i, column=0, sticky="w", pady=2)
        ttk.Label(grille, text=lib).grid(row=i, column=1, sticky="w", padx=8)
        if genre == "bool":
            val[cle] = tk.BooleanVar(value=(cle in ("spectate", "chat", "fly", "walk")))
            ttk.Checkbutton(grille, text="activé", variable=val[cle]).grid(row=i, column=2, sticky="w")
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
        ecrire_sortie(["%d région(s) trouvée(s)." % len(configs)])

    def parcourir():
        d = filedialog.askdirectory(title="Dossier des sites")
        if d:
            var_dossier.set(d)
            charger()

    def d_apres_fichier():
        f = filedialog.askopenfilename(title="Reprendre les réglages d'un config.json de référence", filetypes=[("config.json", "*.json")])
        if not f:
            return
        try:
            ref = lire_cfg(f)
        except (OSError, ValueError) as e:
            messagebox.showerror("Fichier illisible", str(e))
            return
        for cle, _, genre in REGLAGES:
            if cle == "room":
                continue
            if cle in ref:
                val[cle].set(bool(ref[cle]) if genre == "bool" else str(ref[cle]))
        for cle in ("presenceUrl", "mapUrl", "spectate"):
            app[cle].set(bool(ref.get(cle)))
        ecrire_sortie(["Réglages repris de %s : vérifie les cases « appliquer » puis fais un aperçu." % f])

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
            messagebox.showwarning("Aucune région", "Choisis au moins une région.")
            return
        if not c:
            messagebox.showwarning("Aucun réglage", "Coche « appliquer » pour au moins un réglage.")
            return
        if appliquer and not messagebox.askyesno("Appliquer", "Écrire les changements dans %d fichier(s) ?\n(l'ancien fichier reste en .bak)" % len(sel)):
            return
        out, nb = traiter(sel, c, appliquer)
        if nb >= 0:
            out.append("")
            out.append("%d fichier(s) %s sur %d." % (nb, "modifié(s)" if appliquer else "à modifier", len(sel)))
        ecrire_sortie(out)

    barre = ttk.Frame(lig)
    barre.pack(side="left")
    ttk.Button(lig, text="Parcourir…", command=parcourir).pack(side="left")
    ttk.Button(lig, text="Actualiser", command=charger).pack(side="left", padx=4)
    bas = ttk.Frame(fen, padding=6)
    bas.pack(fill="x")
    ttk.Button(bas, text="Tout sélectionner", command=lambda: liste.select_set(0, "end")).pack(side="left")
    ttk.Button(bas, text="Aucune", command=lambda: liste.select_clear(0, "end")).pack(side="left", padx=4)
    ttk.Button(bas, text="Reprendre d'un config.json…", command=d_apres_fichier).pack(side="left", padx=12)
    ttk.Button(bas, text="Appliquer", command=lambda: lancer(True)).pack(side="right")
    ttk.Button(bas, text="Aperçu", command=lambda: lancer(False)).pack(side="right", padx=6)
    if dossier:
        charger()
    fen.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
