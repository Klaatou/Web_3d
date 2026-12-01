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
        raise ValueError("liste de zones attendue (ou { \"zones\": [...] })")
    return [(str(z.get("id", "?")), u) for z in d if isinstance(z, dict) for u in adresses_zone(z)]


def liste_en_trop(en_trop, radios):
    """adresses du fichier --radios qu'aucune zone donnee n'utilise (information seulement)"""
    if not en_trop:
        return
    print(f"\n[EN TROP] {len(en_trop)} adresse(s) de {radios} ne sont dans aucune des zones donnees (a retirer si plus utilisees ; elles servent peut-etre a une autre region) :")
    for u in en_trop:
        print("  " + u)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verifie que le fichier --radios contient les flux des zones radio.")
    ap.add_argument("radios", help="fichier JSON donne a --radios du serveur de presence")
    ap.add_argument("zones", nargs="+", help="un ou plusieurs NOM.zones.json")
    ap.add_argument("--ajouter", action="store_true", help="ajoute les adresses manquantes au fichier --radios (copie .bak)")
    a = ap.parse_args(argv)

    existe = os.path.exists(a.radios)
    try:
        connues = lire_json(a.radios) if existe else []
    except (OSError, ValueError) as e:
        print(f"[ERREUR] {a.radios} illisible : {e}", file=sys.stderr)
        return 2
    if not isinstance(connues, list):
        print(f"[ERREUR] {a.radios} : une liste JSON d'adresses est attendue", file=sys.stderr)
        return 2
    connues = [u.strip() for u in connues if isinstance(u, str)]
    ensemble = set(connues)

    manquantes, vues, mauvaises, total, utilisees = [], set(), [], 0, set()
    for chemin in a.zones:
        try:
            flux = flux_des_zones(chemin)
        except (OSError, ValueError) as e:
            print(f"[ERREUR] {chemin} illisible : {e}", file=sys.stderr)
            return 2
        for zid, u in flux:
            total += 1
            utilisees.add(u)
            if not u.lower().startswith(("http://", "https://")):
                mauvaises.append((chemin, zid, u))
            elif u not in ensemble and u not in vues:
                vues.add(u)
                manquantes.append((zid, u))

    print(f"{total} flux dans {len(a.zones)} fichier(s) de zones ; {len(ensemble)} adresse(s) dans {a.radios}.")
    for chemin, zid, u in mauvaises:
        print(f"[IGNOREE] zone {zid} ({chemin}) : le serveur n'accepte que http:// et https:// : {u}")
    en_trop = [u for u in dict.fromkeys(connues) if u not in utilisees]
    if not manquantes:
        print("[OK] tous les flux sont dans le fichier.")
        liste_en_trop(en_trop, a.radios)
        return 1 if mauvaises else 0
    print(f"[MANQUE] {len(manquantes)} adresse(s) absente(s) de {a.radios} :")
    for zid, u in manquantes:
        print(f"  zone {zid} : {u}")
    print("\nLignes a ajouter dans la liste (virgule apres chaque ligne sauf la derniere de la liste) :")
    for zid, u in manquantes:
        print("  " + json.dumps(u, ensure_ascii=False) + ",")
    liste_en_trop(en_trop, a.radios)
    if a.ajouter:
        if existe:
            shutil.copyfile(a.radios, a.radios + ".bak")
        with open(a.radios, "w", encoding="utf-8", newline="\n") as f:
            json.dump(connues + [u for _, u in manquantes], f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"\n[OK] {len(manquantes)} adresse(s) ajoutee(s) a {a.radios}" + (f" (ancien fichier : {a.radios}.bak)" if existe else " (fichier cree)") + ".")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
