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

ABSENT = "<absent>"
# (cle du config.json, cle du libelle (src/i18n), genre)
REGLAGES = [
    ("presenceUrl", "py.cfgreg.lbl.presenceUrl", "url"),
    ("room", "py.cfgreg.lbl.room", "texte"),
    ("spectate", "py.cfgreg.lbl.spectate", "bool"),
    ("chat", "py.cfgreg.lbl.chat", "bool"),
    ("fly", "py.cfgreg.lbl.fly", "bool"),
    ("walk", "py.cfgreg.lbl.walk", "bool"),
    ("mapUrl", "py.cfgreg.lbl.mapUrl", "texte"),
    ("noExport", "py.cfgreg.lbl.noExport", "bool"),
    ("noImport", "py.cfgreg.lbl.noImport", "bool"),
    ("noGuide", "py.cfgreg.lbl.noGuide", "bool"),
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
        return u, _tr("py.cfgreg.url_scheme"), None
    v = re.sub(r"^(wss?://)(0\.0\.0\.0)(?=[:/]|$)", r"\g<1>127.0.0.1", u, flags=re.I)
    return v, None, (_tr("py.cfgreg.url_fixed") if v != u else None)


def calculer(cfg, nom, choix):
    """Nouveau dictionnaire (ordre des cles conserve) et liste des changements (cle, ancien, nouveau). choix : cle -> valeur, seulement les reglages appliques."""
    new = dict(cfg)
    for cle, val in choix.items():
        if cle in ("noExport", "noImport", "noGuide"):
            if val:
                new[cle] = True
            else:
                new.pop(cle, None)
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
            return [_tr("py.cfgreg.error", err, fix["presenceUrl"])], -1
        fix["presenceUrl"] = u
        if avert:
            out.append(_tr("py.cfgreg.warning", avert))
    for p in configs:
        nom = nom_region(p)
        try:
            ancien = p.read_bytes()
            cfg = json.loads(ancien.decode("utf-8-sig"))
            if not isinstance(cfg, dict):
                raise ValueError(_tr("py.cfgreg.not_object"))
        except (OSError, ValueError) as e:
            out.append(_tr("py.cfgreg.skip", nom, e))
            continue
        new, chg = calculer(cfg, nom, fix)
        if not chg:
            out.append(_tr("py.cfgreg.unchanged", nom))
            continue
        nb += 1
        out.append(_tr("py.cfgreg.written" if appliquer else "py.cfgreg.to_change", nom))
        for k, a, b in chg:
            out.append("    %s : %s -> %s" % (k, json.dumps(a, ensure_ascii=False) if a != ABSENT else ABSENT, json.dumps(b, ensure_ascii=False) if b != ABSENT else _tr("py.cfgreg.removed")))
        if appliquer:
            ecrire(p, new, ancien)
    return out, nb


# ---------------------------------------------------------------- ligne de commande

def cli(argv):
    ap = argparse.ArgumentParser(description=_tr("py.cfgreg.desc"), add_help=False)
    ap.add_argument("dossier", nargs="?", help=_tr("py.cfgreg.dossier_help"))
    ap.add_argument("--only", help=_tr("py.cfgreg.only_help"))
    ap.add_argument("--apply", action="store_true", help=_tr("py.cfgreg.apply_help"))
    ap.add_argument("--presence-url", dest="presenceUrl", help=_tr("py.cfgreg.lbl.presenceUrl"))
    ap.add_argument("--room", dest="room", help=_tr("py.cfgreg.room_help"))
    for cle, a, b in (("spectate", "--spectate", "--no-spectate"), ("chat", "--chat", "--no-chat"), ("fly", "--fly", "--no-fly"), ("walk", "--walk", "--no-walk"), ("noExport", "--no-export", "--allow-export"), ("noImport", "--no-import", "--allow-import"), ("noGuide", "--no-guide", "--allow-guide")):
        ap.add_argument(a, dest=cle, action="store_const", const=True, help=_tr("py.cfgreg.help_on." + cle))
        ap.add_argument(b, dest=cle, action="store_const", const=False, help=_tr("py.cfgreg.help_off." + cle))
    ap.add_argument("--map-url", dest="mapUrl", help=_tr("py.cfgreg.lbl.mapUrl"))
    i18n_add_common(ap)
    a = ap.parse_args(argv)
    if not a.dossier:
        return gui()
    choix = {k: getattr(a, k) for k, _, _ in REGLAGES if getattr(a, k) is not None}
    if not choix:
        ap.error(_tr("py.cfgreg.no_setting"))
    cfgs = trouver_configs(a.dossier)
    if a.only:
        rx = re.compile(a.only, re.I)
        cfgs = [p for p in cfgs if rx.search(nom_region(p))]
    if not cfgs:
        print(_tr("py.cfgreg.none_found"))
        return 1
    out, nb = traiter(cfgs, choix, a.apply)
    print("\n".join(out))
    if nb < 0:
        return 1
    print("\n" + _tr("py.cfgreg.total_done" if a.apply else "py.cfgreg.total_preview", nb, len(cfgs)))
    return 0


# ---------------------------------------------------------------- fenetre

def gui(dossier=""):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    fen = tk.Tk()
    fen.title(_tr("py.cfgreg.win.title"))
    fen.geometry("980x700")
    var_dossier = tk.StringVar(value=dossier)
    configs = []
    lig = ttk.Frame(fen, padding=6)
    lig.pack(fill="x")
    ttk.Label(lig, text=_tr("py.cfgreg.win.folder")).pack(side="left")
    ttk.Entry(lig, textvariable=var_dossier).pack(side="left", fill="x", expand=True, padx=6)
    corps = ttk.Frame(fen, padding=6)
    corps.pack(fill="both", expand=True)
    gauche = ttk.Frame(corps)
    gauche.pack(side="left", fill="y")
    ttk.Label(gauche, text=_tr("py.cfgreg.win.regions")).pack(anchor="w")
    liste = tk.Listbox(gauche, selectmode="extended", width=34, exportselection=False)
    ascen = ttk.Scrollbar(gauche, command=liste.yview)
    liste.configure(yscrollcommand=ascen.set)
    liste.pack(side="left", fill="y", expand=True)
    ascen.pack(side="left", fill="y")
    droite = ttk.Frame(corps)
    droite.pack(side="left", fill="both", expand=True, padx=(10, 0))
    ttk.Label(droite, text=_tr("py.cfgreg.win.hint")).pack(anchor="w")
    grille = ttk.Frame(droite)
    grille.pack(fill="x", pady=4)
    app, val = {}, {}
    for i, (cle, lib, genre) in enumerate(REGLAGES):
        app[cle] = tk.BooleanVar(value=False)
        ttk.Checkbutton(grille, text=_tr("py.cfgreg.win.apply_cb"), variable=app[cle]).grid(row=i, column=0, sticky="w", pady=2)
        ttk.Label(grille, text=_tr(lib)).grid(row=i, column=1, sticky="w", padx=8)
        if genre == "bool":
            val[cle] = tk.BooleanVar(value=(cle in ("spectate", "chat", "fly", "walk")))
            ttk.Checkbutton(grille, text=_tr("py.cfgreg.win.enabled"), variable=val[cle]).grid(row=i, column=2, sticky="w")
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
        ecrire_sortie([_tr("py.cfgreg.win.found", len(configs))])

    def parcourir():
        d = filedialog.askdirectory(title=_tr("py.cfgreg.win.folder_title"))
        if d:
            var_dossier.set(d)
            charger()

    def d_apres_fichier():
        f = filedialog.askopenfilename(title=_tr("py.cfgreg.win.ref_title"), filetypes=[("config.json", "*.json")])
        if not f:
            return
        try:
            ref = lire_cfg(f)
        except (OSError, ValueError) as e:
            messagebox.showerror(_tr("py.cfgreg.win.unreadable_title"), str(e))
            return
        for cle, _, genre in REGLAGES:
            if cle == "room":
                continue
            if cle in ref:
                val[cle].set(bool(ref[cle]) if genre == "bool" else str(ref[cle]))
        for cle in ("presenceUrl", "mapUrl", "spectate"):
            app[cle].set(bool(ref.get(cle)))
        ecrire_sortie([_tr("py.cfgreg.win.taken", f)])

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
            messagebox.showwarning(_tr("py.cfgreg.win.no_region_t"), _tr("py.cfgreg.win.no_region"))
            return
        if not c:
            messagebox.showwarning(_tr("py.cfgreg.win.no_setting_t"), _tr("py.cfgreg.win.no_setting"))
            return
        if appliquer and not messagebox.askyesno(_tr("py.cfgreg.win.confirm_t"), _tr("py.cfgreg.win.confirm", len(sel))):
            return
        out, nb = traiter(sel, c, appliquer)
        if nb >= 0:
            out.append("")
            out.append(_tr("py.cfgreg.win.total_done" if appliquer else "py.cfgreg.win.total_prev", nb, len(sel)))
        ecrire_sortie(out)

    barre = ttk.Frame(lig)
    barre.pack(side="left")
    ttk.Button(lig, text=_tr("py.cfgreg.win.browse"), command=parcourir).pack(side="left")
    ttk.Button(lig, text=_tr("py.cfgreg.win.refresh"), command=charger).pack(side="left", padx=4)
    bas = ttk.Frame(fen, padding=6)
    bas.pack(fill="x")
    ttk.Button(bas, text=_tr("py.cfgreg.win.all"), command=lambda: liste.select_set(0, "end")).pack(side="left")
    ttk.Button(bas, text=_tr("py.cfgreg.win.none"), command=lambda: liste.select_clear(0, "end")).pack(side="left", padx=4)
    ttk.Button(bas, text=_tr("py.cfgreg.win.from_file"), command=d_apres_fichier).pack(side="left", padx=12)
    ttk.Button(bas, text=_tr("py.cfgreg.win.apply"), command=lambda: lancer(True)).pack(side="right")
    ttk.Button(bas, text=_tr("py.cfgreg.win.preview"), command=lambda: lancer(False)).pack(side="right", padx=6)
    if dossier:
        charger()
    fen.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1:]))
