#!/usr/bin/env python3
"""Controle que le fichier de --radios du serveur de presence contient les flux radio d'un ou plusieurs NOM.zones.json (1.13.51).

Le serveur de presence ne relit le titre d'un flux que si son adresse est dans le fichier donne a --radios (adresse identique, au caractere pres) ;
sinon le journal dit « adresse hors de --radios, pas de titre ». Ce script lit les zones radio, compare avec le fichier et donne les lignes a ajouter.

Usage :
  python verif_radios.py presence_radios.json NOM.zones.json [AUTRE.zones.json ...]          affiche les adresses manquantes (code de sortie 1 s'il en manque)
  python verif_radios.py presence_radios.json NOM.zones.json --ajouter                       les ajoute au fichier (copie .bak de l'ancien ; fichier absent : il est cree)
Un fichier de zones est une liste de zones ou { "zones": [...] } ; une zone radio a la cle "radio" (une adresse, ou une liste d'adresses ou de [nom, adresse, {...}]).
1.13.53 : il liste aussi les adresses du fichier --radios qui ne sont dans aucune des zones donnees ([EN TROP], pour information : elles servent peut-etre a une autre region ; rien n'est retire).
"""
import argparse, json, os, shutil, sys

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


def lire_json(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def adresses_zone(z):
    """adresses des flux d'une zone radio, dans l'ordre (cle radio ; a defaut streams, ecriture interne de la page)"""
    r = z.get("radio") if z.get("radio") not in (None, False, "") else z.get("streams")
    if r in (None, False, ""):
        return []
    r = r if isinstance(r, list) else [r]
    sortie = []
    for s in r:
        if isinstance(s, list):
            u = s[1] if len(s) > 1 else (s[0] if s else "")
        else:
            u = s
        if isinstance(u, str) and u.strip():
            sortie.append(u.strip())
    return sortie


def flux_des_zones(chemin):
    """[(id de la zone, adresse), ...] ; ValueError si le fichier n'a pas la forme attendue"""
    d = lire_json(chemin)
    if isinstance(d, dict):
        d = d.get("zones")
    if not isinstance(d, list):
        raise ValueError(_tr("py.radios.zones_form"))
    return [(str(z.get("id", "?")), u) for z in d if isinstance(z, dict) for u in adresses_zone(z)]


def liste_en_trop(en_trop, radios):
    """adresses du fichier --radios qu'aucune zone donnee n'utilise (information seulement)"""
    if not en_trop:
        return
    print("\n" + _tr("py.radios.extra", len(en_trop), radios))
    for u in en_trop:
        print("  " + u)


def main(argv=None):
    ap = argparse.ArgumentParser(description=_tr("py.radios.desc"), add_help=False)
    ap.add_argument("radios", help=_tr("py.radios.radios_help"))
    ap.add_argument("zones", nargs="+", help=_tr("py.radios.zones_help"))
    ap.add_argument("--ajouter", action="store_true", help=_tr("py.radios.add_help"))
    i18n_add_common(ap)
    a = ap.parse_args(argv)

    existe = os.path.exists(a.radios)
    try:
        connues = lire_json(a.radios) if existe else []
    except (OSError, ValueError) as e:
        print(_tr("py.radios.unreadable", a.radios, e), file=sys.stderr)
        return 2
    if not isinstance(connues, list):
        print(_tr("py.radios.list_expected", a.radios), file=sys.stderr)
        return 2
    connues = [u.strip() for u in connues if isinstance(u, str)]
    ensemble = set(connues)

    manquantes, vues, mauvaises, total, utilisees = [], set(), [], 0, set()
    for chemin in a.zones:
        try:
            flux = flux_des_zones(chemin)
        except (OSError, ValueError) as e:
            print(_tr("py.radios.unreadable", chemin, e), file=sys.stderr)
            return 2
        for zid, u in flux:
            total += 1
            utilisees.add(u)
            if not u.lower().startswith(("http://", "https://")):
                mauvaises.append((chemin, zid, u))
            elif u not in ensemble and u not in vues:
                vues.add(u)
                manquantes.append((zid, u))

    print(_tr("py.radios.summary", total, len(a.zones), len(ensemble), a.radios))
    for chemin, zid, u in mauvaises:
        print(_tr("py.radios.ignored", zid, chemin, u))
    en_trop = [u for u in dict.fromkeys(connues) if u not in utilisees]
    if not manquantes:
        print(_tr("py.radios.all_ok"))
        liste_en_trop(en_trop, a.radios)
        return 1 if mauvaises else 0
    print(_tr("py.radios.missing", len(manquantes), a.radios))
    for zid, u in manquantes:
        print(_tr("py.radios.missing_line", zid, u))
    print("\n" + _tr("py.radios.to_add"))
    for zid, u in manquantes:
        print("  " + json.dumps(u, ensure_ascii=False) + ",")
    liste_en_trop(en_trop, a.radios)
    if a.ajouter:
        if existe:
            shutil.copyfile(a.radios, a.radios + ".bak")
        with open(a.radios, "w", encoding="utf-8", newline="\n") as f:
            json.dump(connues + [u for _, u in manquantes], f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("\n" + _tr("py.radios.added", len(manquantes), a.radios, _tr("py.radios.added_bak", a.radios) if existe else _tr("py.radios.added_new")))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
