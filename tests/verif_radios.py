#!/usr/bin/env python3
"""Test 1.13.51 : verif_radios.py (controle du fichier --radios du serveur de presence contre les zones radio).
Verifie : les trois ecritures de la cle radio (adresse seule, liste d'adresses, liste de [nom, adresse, {...}]), les adresses deja presentes, les doublons entre zones,
les adresses qui ne sont pas http(s) (signalees), la forme { "zones": [...] }, le code de sortie (0 complet, 1 il manque, 2 fichier illisible), --ajouter (ajout, copie .bak,
fichier cree s'il manque) et le fait qu'un second passage trouve tout complet.
Lancer : python tests/verif_radios.py (sans navigateur ni build). Le script est tools/verif_radios.py.
"""
import json, os, pathlib, subprocess, sys, tempfile

os.environ["WEB3D_LANG"] = "fr"   # 1.15.215 : les textes verifies ici sont les francais
ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools" / "verif_radios.py"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="verif_radios_"))
echecs = 0


def rapport(ok, titre, detail=""):
    global echecs
    print(("[OK]    " if ok else "[ECHEC] ") + titre + ("" if ok else f"  {detail}"))
    echecs += not ok


def lance(*args):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))   # 1.15.215 : sous Windows, une sortie redirigee est en cp1252 par defaut
    return r.returncode, r.stdout, r.stderr


A, B, C, D, E, F = ("https://h/" + c for c in "abcdef")
zones = [
    {"id": "z1", "x": 0, "y": 0, "z": 0, "radio": [["Un", A, {"poster": "a.png"}], ["Deux", B], [C]]},
    {"id": "z2", "x": 0, "y": 0, "z": 0, "radio": D},
    {"id": "z3", "x": 0, "y": 0, "z": 0, "radio": [E, A, "ftp://h/x", "  " + F + "  "]},
    {"id": "z4", "x": 0, "y": 0, "z": 0, "music": "dossier"},
    {"id": "z5", "x": 0, "y": 0, "z": 0, "radio": [["Dup", D]]},
]
(tmp / "n.zones.json").write_text(json.dumps(zones), encoding="utf-8")
(tmp / "o.zones.json").write_text(json.dumps({"zones": [{"id": "z9", "radio": ["https://h/g"]}]}), encoding="utf-8")
radios = tmp / "radios.json"
radios.write_text(json.dumps([A, B, "https://h/inutile"]), encoding="utf-8")

rc, out, err = lance(radios, tmp / "n.zones.json")
lignes = [l.strip() for l in out.splitlines() if l.strip().startswith('"')]
rapport(rc == 1, "il manque des adresses : code de sortie 1", (rc, out, err))
rapport(lignes == [f'"{C}",', f'"{D}",', f'"{E}",', f'"{F}",'], "lignes a ajouter : dans l'ordre des zones, sans doublon, sans les adresses deja presentes (espaces retires)", lignes)
rapport("ftp://h/x" in out and "[IGNOREE]" in out, "adresse ftp:// signalee comme ignoree par le serveur", out)
rapport("zone z4" not in out, "une zone musique n'est pas un flux", out)
rapport("[EN TROP] 1 adresse" in out and "https://h/inutile" in out and out.count("https://h/inutile") == 1, "adresse du fichier --radios absente des zones : listee [EN TROP] (information)", out)
rapport(json.loads(radios.read_text(encoding="utf-8")) == [A, B, "https://h/inutile"], "sans --ajouter le fichier n'est pas modifie")

rc, out, err = lance(radios, tmp / "n.zones.json", tmp / "o.zones.json", "--ajouter")
rapport(rc == 0, "--ajouter : code de sortie 0", (rc, out, err))
reste = json.loads(radios.read_text(encoding="utf-8"))
rapport(reste == [A, B, "https://h/inutile", C, D, E, F, "https://h/g"], "--ajouter : adresses ajoutees a la suite (deuxieme fichier, forme { zones }, comprise)", reste)
rapport(json.loads(pathlib.Path(str(radios) + ".bak").read_text(encoding="utf-8")) == [A, B, "https://h/inutile"], "--ajouter : l'ancien fichier est gardé en .bak")
rc, out, err = lance(radios, tmp / "n.zones.json", tmp / "o.zones.json")
rapport("[EN TROP]" in out and "https://h/inutile" in out and "https://h/g" not in out.split("[EN TROP]")[1], "second passage : seule l'adresse inutile reste listee en trop (celle du 2e fichier de zones est utilisee)", out)
rapport(rc == 1 and "[OK] tous les flux sont dans le fichier." in out, "second passage : tout est present (code 1 seulement a cause de l'adresse ftp:// ignoree)", (rc, out))

(tmp / "propre.zones.json").write_text(json.dumps([zones[0]]), encoding="utf-8")
rc, out, err = lance(radios, tmp / "propre.zones.json")
rapport(rc == 0 and "[OK]" in out and "[EN TROP]" in out and "https://h/g" in out, "zones sans adresse manquante ni ignoree : code 0 (les adresses des autres zones sont en trop, sans effet sur le code)", (rc, out))

neuf = tmp / "neuf.json"
rc, out, err = lance(neuf, tmp / "propre.zones.json", "--ajouter")
rapport(rc == 0 and json.loads(neuf.read_text(encoding="utf-8")) == [A, B, C], "fichier --radios absent : cree avec --ajouter", (rc, out, err))

(tmp / "casse.json").write_text("[ pas du json", encoding="utf-8")
rc, out, err = lance(tmp / "casse.json", tmp / "propre.zones.json")
rapport(rc == 2 and "illisible" in err, "fichier --radios mal forme : erreur claire, code 2", (rc, err))
rc, out, err = lance(radios, tmp / "casse.json")
rapport(rc == 2 and "illisible" in err, "fichier de zones mal forme : erreur claire, code 2", (rc, err))
(tmp / "objet.json").write_text('{"a": 1}', encoding="utf-8")
rc, out, err = lance(objet := tmp / "objet.json", tmp / "propre.zones.json")
rapport(rc == 2 and "liste JSON" in err, "fichier --radios qui n'est pas une liste : code 2", (rc, err))

print("\nTous les controles passent." if not echecs else f"\n{echecs} echec(s).")
sys.exit(1 if echecs else 0)
