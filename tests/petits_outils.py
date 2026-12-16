#!/usr/bin/env python3
"""Test 1.15.215 : ou_est.py, verif_radios.py et config_regions.py (outils de tools\\ et leur copie de dist\\) en francais et en anglais.
Verifie : --lang fr/en (et WEB3D_LANG), --help sans cle brute, la position donnee par ou_est (tuile fabriquee a la main), l'absence d'objet,
le rapport de verif_radios en anglais, l'apercu puis l'ecriture de config_regions (fichier .bak, adresse refusee, aucun reglage demande) dans les deux langues.
Lancer : python tests/petits_outils.py (apres python build.py)."""
import json, os, pathlib, struct, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.mkdtemp(prefix="petits_outils_"))
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {str(detail)[:500]}"))
    echecs += not ok


def lance(script, *args, lang=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")   # sous Windows, une sortie redirigee est en cp1252 par defaut
    env.pop("WEB3D_LANG", None)
    if lang:
        env["WEB3D_LANG"] = lang
    r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=env, stdin=subprocess.DEVNULL, timeout=60)
    return r.returncode, r.stdout, r.stderr


def glb(chemin, nodes):
    j = json.dumps({"asset": {"version": "2.0"}, "nodes": nodes}).encode()
    j += b" " * (-len(j) % 4)
    chemin.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j)) + struct.pack("<I4s", len(j), b"JSON") + j)


tuiles = tmp / "tuiles"
tuiles.mkdir()
glb(tuiles / "T_0_0.glb", [{"name": "Fireplace flames", "mesh": 0, "translation": [1, 2, 3]}, {"name": "autre", "mesh": 0}])
for dossier in ("tools", "dist"):
    for nom in ("ou_est.py", "verif_radios.py", "config_regions.py"):
        src = ROOT / dossier / nom
        for lang in ("fr", "en"):
            rc, out, err = lance(src, "--help", lang=lang)
            rapport(rc == 0 and "py." not in out + err and len(out) > 100, f"{dossier}/{nom} --help ({lang}) : marche, aucune cle brute", (rc, out[-200:], err[-200:]))
    ou = ROOT / dossier / "ou_est.py"
    rc, out, _ = lance(ou, tuiles, "--nom", "fireplace", lang="en")
    rapport(rc == 0 and "T_0_0.glb" in out and "x 1.0  y 2.0  z 3.0" in out and "#pos=1.0,4.0,3.0" in out, f"{dossier}/ou_est : position et fragment #pos", out)
    for lang, mot in (("fr", "Aucun nœud"), ("en", "No node")):
        rc, out, _ = lance(ou, tuiles, "--nom", "absent", lang=lang)
        rapport(rc == 1 and mot in out, f"{dossier}/ou_est : objet absent ({lang})", out)
    rc, out, _ = lance(ou, tuiles, "--nom", "fireplace", "--lang", "en", lang="fr")
    rapport(rc == 0 and "T_0_0.glb" in out, f"{dossier}/ou_est : --lang prime sur WEB3D_LANG")

    vr = ROOT / dossier / "verif_radios.py"
    rad, zon = tmp / "radios.json", tmp / "NOM.zones.json"
    rad.write_text("[]", encoding="utf-8")
    zon.write_text(json.dumps([{"id": "z1", "radio": "https://h/a"}, {"id": "z2", "radio": "ftp://h/b"}]), encoding="utf-8")
    rc, out, _ = lance(vr, rad, zon, lang="en")
    rapport(rc == 1 and "[MISSING] 1 address(es)" in out and "[IGNORED] zone z2" in out and "1 address" not in out.split("\n")[0] and "stream(s) in 1 zone file(s)" in out, f"{dossier}/verif_radios : rapport en anglais", out)
    rc, out, _ = lance(vr, rad, zon, lang="fr")
    rapport(rc == 1 and "[MANQUE] 1 adresse(s)" in out and "[IGNOREE] zone z2" in out, f"{dossier}/verif_radios : rapport en francais", out)
    rc2, out2, err2 = lance(vr, rad, tmp / "absent.json", lang="en")
    rapport(rc2 == 2 and "[ERROR]" in err2, f"{dossier}/verif_radios : fichier illisible (en)", err2)
    rc, out, _ = lance(vr, tmp / f"neuf_{dossier}.json", zon, "--ajouter", lang="en")
    rapport("(file created)" in out, f"{dossier}/verif_radios : --ajouter, fichier cree (en)", out)

    cr = ROOT / dossier / "config_regions.py"
    for lang in ("fr", "en"):
        site = tmp / f"sites_{dossier}_{lang}" / "Ma"
        site.mkdir(parents=True)
        cfg = site / "Ma.config.json"
        cfg.write_text(json.dumps({"walk": True}), encoding="utf-8")
        mots = {"fr": ("[à changer] Ma", "[écrit] Ma", "(retiré)", "ERREUR", "aucun réglage demandé"), "en": ("[to change] Ma", "[written] Ma", "(removed)", "ERROR", "no setting requested")}[lang]
        rc, out, _ = lance(cr, site.parent, "--presence-url", "wss://srv:1", "--no-export", lang=lang)
        rapport(rc == 0 and mots[0] in out and "presenceUrl" in out and json.loads(cfg.read_text(encoding="utf-8")) == {"walk": True}, f"{dossier}/config_regions : apercu ({lang}), rien n'est ecrit", out)
        rc, out, _ = lance(cr, site.parent, "--presence-url", "wss://srv:1", "--apply", lang=lang)
        nouveau = json.loads(cfg.read_text(encoding="utf-8"))
        rapport(rc == 0 and mots[1] in out and nouveau.get("presenceUrl") == "wss://srv:1" and (site / "Ma.config.json.bak").is_file(), f"{dossier}/config_regions : ecriture ({lang}) et .bak", out)
        rc, out, _ = lance(cr, site.parent, "--allow-export", "--apply", lang=lang)
        rapport(rc == 0, f"{dossier}/config_regions : --allow-export ({lang})", out)
        rc, out, _ = lance(cr, site.parent, "--presence-url", "http://x", lang=lang)
        rapport(rc == 1 and mots[3] in out, f"{dossier}/config_regions : adresse refusee ({lang})", out)
        rc, out, err = lance(cr, site.parent, lang=lang)
        rapport(rc == 2 and mots[4] in err, f"{dossier}/config_regions : aucun reglage demande ({lang})", err)

# fenetre de config_regions (tkinter et un ecran, par exemple xvfb-run) : textes francais et anglais, aucune cle brute
try:
    import tkinter as tk
    tk.Tk().destroy()
    fenetre = True
except Exception as e:
    fenetre = False
    print(f"[IGNORE] fenetre de config_regions : pas de tkinter ou pas d'ecran ({type(e).__name__})")
if fenetre:
    for lang in ("fr", "en"):
        r = subprocess.run([sys.executable, "-c", (
            "import sys, tkinter as tk; sys.path.insert(0, %r); import config_regions as c\n"
            "tk.Tk.mainloop = lambda self, n=0: print('|'.join(sorted(w.cget('text') for w in walk(self) if 'text' in w.keys())) + '|' + self.title())\n"
            "def walk(w):\n    yield w\n    for x in w.winfo_children(): yield from walk(x)\n"
            "import pathlib; c.gui(%r)") % (str(ROOT / "tools"), str(tmp))], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, WEB3D_LANG=lang, PYTHONIOENCODING="utf-8"), timeout=60)
        mots = {"fr": ("Dossier des sites :", "Aperçu", "Appliquer"), "en": ("Sites folder:", "Preview", "Apply")}[lang]
        rapport(r.returncode == 0 and all(m in r.stdout for m in mots) and "py." not in r.stdout, f"config_regions : fenetre ({lang})", r.stdout[-300:] + r.stderr[-300:])

print("\nTous les controles passent." if not echecs else f"\n{echecs} echec(s).")
sys.exit(1 if echecs else 0)
