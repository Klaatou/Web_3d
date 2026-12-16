#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test 1.15.219 : tools/renommer_region.py sur un site « a plat » (paquet d'exemple : la region est dans la racine, sans dossier a elle).
Prend le dossier site de paquets/region-simple et de paquets/salle-concert (avec un index.html factice, comme dans le zip) et verifie : la racine est reconnue
comme un site a plat ; l'apercu n'ecrit rien ; les fichiers NOM.* sont renommes, regions.json et default.json suivent, vignette.jpg et regions.json ne bougent pas de nom ;
le salon (room, id) ne change que sur demande ; un nom deja pris est refuse ; .bak ; aller-retour = meme contenu ; avec --rename-room, le resultat est le meme que celui du script
du paquet (renommer-region.sh) ; refus d'une racine qui n'est pas un site a plat ; ligne de commande.
Lancer : python tests/renommer_plat.py (sans navigateur ni build). Le script sh du paquet n'est essaye que si sh existe (Linux, macOS).
"""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile

os.environ["WEB3D_LANG"] = "fr"
ROOT = pathlib.Path(__file__).resolve().parent.parent
tmp = pathlib.Path(tempfile.mkdtemp(prefix="renommer_plat_"))
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else "  " + str(detail)[:500]), flush=True)
    echecs += not ok


spec = importlib.util.spec_from_file_location("renommer_region", ROOT / "tools" / "renommer_region.py")
rr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rr)


def etat(d):
    """{chemin relatif : octets} de tout le dossier, sans les .bak"""
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(pathlib.Path(d).rglob("*")) if p.is_file() and not p.name.endswith(".bak")}


def copie(paquet, nom):
    d = tmp / nom
    shutil.copytree(ROOT / "paquets" / paquet / "site", d)
    (d / "index.html").write_text("<html>coquille</html>", encoding="utf-8")
    return d


for paquet in ("region-simple", "salle-concert"):
    ancien = json.loads((ROOT / "paquets" / paquet / "site" / "default.json").read_text(encoding="utf-8"))["region"]
    site = copie(paquet, "site_" + paquet)
    avant = etat(site)
    rapport(rr.site_a_plat(site) == ancien, f"{paquet} : la racine est reconnue comme un site a plat (region « {ancien} »)", rr.site_a_plat(site))
    rapport(rr.site_a_plat(site / "medias") is None if (site / "medias").is_dir() else True, f"{paquet} : un sous-dossier n'est pas un site a plat")
    p = rr.preparer(site, "Nouveau")
    txt = rr.apercu(p)
    rapport(p.genre == "plat" and etat(site) == avant and "Site à plat" in txt and "?region=%s  ->  ?region=Nouveau" % ancien in txt, f"{paquet} : apercu, rien n'est ecrit", txt[:400])
    rapport(any(a == ancien + ".glb" for a, _ in p.renommages) and all(not a.startswith("regions") for a, _ in p.renommages), f"{paquet} : les fichiers {ancien}.* sont dans la liste, pas regions.json", p.renommages)
    log = rr.appliquer(p)
    apres = etat(site)
    rapport(f"Nouveau.glb" in apres and f"{ancien}.glb" not in apres and "Nouveau.config.json" in apres and "default.json" in apres and (site / "regions.json").is_file(), f"{paquet} : fichiers renommes, le dossier ne change pas", sorted(apres)[:12])
    rapport(json.loads(apres["default.json"])["region"] == "Nouveau", f"{paquet} : default.json suit")
    regs = json.loads(apres["regions.json"])["regions"]
    rapport(any(r["url"] == "index.html?region=Nouveau" for r in regs) and all("region=" + ancien not in r["url"] for r in regs), f"{paquet} : adresse de la fiche de la carte", [r["url"] for r in regs])
    rapport(all(r["room"] == ancien for r in regs if r["url"].endswith("Nouveau")) and json.loads(apres["Nouveau.config.json"]).get("room", ancien) in (ancien, None), f"{paquet} : le salon ne change pas sans --rename-room", regs)
    rapport(all(r["thumb"] == "vignette.jpg" for r in regs if r.get("thumb")) , f"{paquet} : la vignette ne bouge pas")
    p2 = rr.preparer(site, ancien)
    rr.appliquer(p2)
    rapport(etat(site) == avant, f"{paquet} : aller-retour : meme contenu qu'au depart")
    # un nom deja pris
    (site / "Pris.glb").write_bytes(b"x")
    try:
        rr.preparer(site, "Pris")
        rapport(False, f"{paquet} : nom deja pris refuse")
    except rr.Erreur as e:
        rapport("Pris.glb" in str(e) and etat(site).get("Pris.glb") == b"x", f"{paquet} : nom deja pris refuse, rien n'est modifie", str(e))
    (site / "Pris.glb").unlink()
    # comme le script du paquet (renommer-region.sh, .command, .bat, .ps1 : memes regles), salon compris
    if shutil.which("sh"):
        base = tmp / ("paquet_" + paquet)
        shutil.copytree(ROOT / "paquets" / paquet, base)
        (base / "site" / "index.html").write_text("<html>coquille</html>", encoding="utf-8")
        script = next(base.glob("renommer-*.sh"))
        r = subprocess.run(["sh", str(script), "Nouveau"], capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=60)
        # differences voulues : (1) le script du paquet laisse NOM.about.*.txt (texte « A propos » que la page cherche a cote de NOM.config.json) sous l'ancien nom, l'outil les suit ;
        # (2) l'id de la fiche est mis en minuscules par l'outil (meme regle que glb2html), tel quel par le script ; (3) la mise en page d'un JSON reecrit par l'outil peut changer : comparaison du contenu
        s_pkg = {(("Nouveau" + k[len(ancien):]) if k.startswith(ancien + ".about.") else k): v for k, v in etat(base / "site").items()}
        moi = copie(paquet, "moi_" + paquet)
        rr.appliquer(rr.preparer(moi, "Nouveau", renommer_salon=True))
        s_moi = etat(moi)

        def normal(k, v):
            if not k.endswith(".json"):
                return v
            o = json.loads(v.decode("utf-8-sig"))
            for r in (o.get("regions", []) if isinstance(o, dict) else []):
                r["id"] = str(r.get("id", "")).lower()
            return o
        s_pkg = {k: normal(k, v) for k, v in s_pkg.items()}
        s_moi = {k: normal(k, v) for k, v in s_moi.items()}
        diff = sorted(k for k in set(s_pkg) | set(s_moi) if s_pkg.get(k) != s_moi.get(k))
        rapport(r.returncode == 0 and not diff, f"{paquet} : avec le salon, meme resultat que le script du paquet ({script.name})", (r.returncode, r.stdout[-200:], r.stderr[-200:], diff))
    # --rename-room
    site2 = copie(paquet, "salon_" + paquet)
    rr.appliquer(rr.preparer(site2, "Nouveau", renommer_salon=True))
    cfg = json.loads((site2 / "Nouveau.config.json").read_text(encoding="utf-8")) if (site2 / "Nouveau.config.json").is_file() else {}
    regs = json.loads((site2 / "regions.json").read_text(encoding="utf-8"))["regions"]
    rapport(any(r["room"] == "Nouveau" for r in regs if r["url"].endswith("Nouveau")) and cfg.get("room", "Nouveau") == "Nouveau", f"{paquet} : --rename-room : salon de la fiche et de la config", regs)

# racine qui n'est pas un site a plat
vide = tmp / "vide"; vide.mkdir()
(vide / "index.html").write_text("x", encoding="utf-8"); (vide / "regions.json").write_text("[]", encoding="utf-8")
try:
    rr.preparer(vide, "X")
    rapport(False, "racine d'un arbre : refusee")
except rr.Erreur as e:
    rapport("racine" in str(e), "racine d'un arbre (pas un site a plat) : refusee", str(e))
# ligne de commande
cli = copie("region-simple", "cli")
env = dict(os.environ, PYTHONIOENCODING="utf-8", WEB3D_LANG="fr")
r = subprocess.run([sys.executable, str(ROOT / "tools" / "renommer_region.py"), str(cli), "Cli"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
rapport(r.returncode == 0 and "Site à plat" in r.stdout and (cli / "region.glb").is_file(), "ligne de commande : apercu d'un site a plat", r.stdout[-300:] + r.stderr[-300:])
r = subprocess.run([sys.executable, str(ROOT / "tools" / "renommer_region.py"), str(cli), "Cli", "--apply"], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
rapport(r.returncode == 0 and (cli / "Cli.glb").is_file() and not (cli / "region.glb").exists(), "ligne de commande : --apply", r.stdout[-300:] + r.stderr[-300:])
print("\nTous les controles passent." if not echecs else f"\n{echecs} echec(s).")
sys.exit(1 if echecs else 0)
