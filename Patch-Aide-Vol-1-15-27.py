# Patch 1.15.27 : aide H + textes vol objet (U, J, Y 90 deg) + VERSION 1.15.27.
# A lancer depuis la racine du depot : python patch_aide_vol_1_15_27.py [--dry-run]
# Pre-requis : patchs 1.15.25 et 1.15.26 deja appliques (vol objet + Y 90 deg).
# Ne touche que src/i18n/fr.json, src/i18n/en.json, src/template.html, VERSION.
# Regles : chaque passage doit exister exactement une fois, sinon rien n'est touche.
# Sauvegarde : avant toute ecriture, copie exacte de chaque original dans ./bak/CHEMIN.bak_AAAAMMJJ_HHMMSS
#   (separateurs du chemin remplaces par __, que des _ , pas de -).
#   En --dry-run, aucune ecriture, aucune sauvegarde.
# Python 3.8+ , ASCII seulement.
import datetime, pathlib, sys
DRY = '--dry-run' in sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parent
def load(rel):
    p = ROOT / rel
    if not p.exists():
        print('ECHEC fichier manquant', rel)
        sys.exit(1)
    b = p.read_bytes()
    return p, b, b.decode('utf-8')
def rep(txt, old, new, name):
    n = txt.count(old)
    if n != 1:
        print('ECHEC', name, 'trouve', n, 'fois, abandon')
        sys.exit(1)
    print('ok', name)
    return txt.replace(old, new, 1)
jobs = []
# ---- fr.json ----
p, b, t = load('src/i18n/fr.json')
if not p.exists():
    p = ROOT / 'fr.json'
    b = p.read_bytes(); t = b.decode('utf-8')
t = rep(t, '"page.carry.take": "Objet pris : {0} (U pour le l\u00e2cher, molette pour le tourner)"', '"page.carry.take": "Objet pris : {0} (U pour le l\u00e2cher, molette pour le tourner, Page Haut / Page Bas pour voler avec)"', 'fr carry.take')
t = rep(t, '"page.drive.mount": "Au volant : {0} (fl\u00e8ches pour conduire, Maj pour acc\u00e9l\u00e9rer, Y pour inverser l\'avant, V pour la vue avant, J pour descendre)"', '"page.drive.mount": "Au volant : {0} (fl\u00e8ches pour conduire, Maj pour acc\u00e9l\u00e9rer, Page Haut / Page Bas pour voler, Y pour tourner le cap de 90\u00b0, V pour la vue avant, J pour descendre)"', 'fr drive.mount')
t = rep(t, '"page.drive.flip": "Avant invers\u00e9"', '"page.drive.flip": "Cap tourn\u00e9 de 90\u00b0"', 'fr drive.flip')
t = rep(t, '"page.help.g.zones": "Zones",', '"page.help.g.zones": "Zones",\n  "page.help.g.objects": "Objets",\n  "page.help.take": "U : prendre / poser l\'objet vis\u00e9 (molette : le tourner, Page Haut / Page Bas : voler avec)",\n  "page.help.drive": "J : conduire l\'objet vis\u00e9 (fl\u00e8ches : rouler, Page Haut / Page Bas : voler, Y : cap + 90\u00b0, V : vue avant, J : descendre)",', 'fr help objets')
jobs.append((p, b, t))
# ---- en.json ----
p, b, t = load('src/i18n/en.json')
if not p.exists():
    p = ROOT / 'en.json'
    b = p.read_bytes(); t = b.decode('utf-8')
t = rep(t, '"page.carry.take": "Picked up: {0} (U to drop it, mouse wheel to turn it)"', '"page.carry.take": "Picked up: {0} (U to drop it, mouse wheel to turn it, Page Up / Page Down to fly with it)"', 'en carry.take')
t = rep(t, '"page.drive.mount": "Driving: {0} (arrows to drive, Shift to speed up, Y to swap front and back, V for the front view, J to get off)"', '"page.drive.mount": "Driving: {0} (arrows to drive, Shift to speed up, Page Up / Page Down to fly, Y to turn the heading 90\u00b0, V for the front view, J to get off)"', 'en drive.mount')
t = rep(t, '"page.drive.flip": "Front and back swapped"', '"page.drive.flip": "Heading turned 90\u00b0"', 'en drive.flip')
t = rep(t, '"page.help.g.zones": "Zones",', '"page.help.g.zones": "Zones",\n  "page.help.g.objects": "Objects",\n  "page.help.take": "U: pick up / drop the aimed object (mouse wheel: turn it, Page Up / Page Down: fly with it)",\n  "page.help.drive": "J: drive the aimed object (arrows: drive, Page Up / Page Down: fly, Y: heading + 90\u00b0, V: front view, J: get off)",', 'en help objets')
jobs.append((p, b, t))
# ---- template.html ----
p, b, t = load('src/template.html')
if not p.exists():
    p = ROOT / 'template.html'
    b = p.read_bytes(); t = b.decode('utf-8')
t = rep(t, "    fly ? grp(tr('page.help.g.fly'), [tr('page.help.fly'), tr('page.help.up'), tr('page.help.takeoff'), tr('page.help.down')]) : null,", "    fly ? grp(tr('page.help.g.fly'), [tr('page.help.fly'), tr('page.help.up'), tr('page.help.takeoff'), tr('page.help.down')]) : null,\n    grp(tr('page.help.g.objects'), [tr('page.help.take'), tr('page.help.drive')]),", 'template help objets')
jobs.append((p, b, t))
# ---- VERSION ----
p = ROOT / 'VERSION'
if not p.exists():
    print('ECHEC VERSION manquant, abandon')
    sys.exit(1)
b = p.read_bytes()
vt = b.decode('utf-8').strip()
if '1.15.27' in vt:
    print('ECHEC VERSION deja en 1.15.27, abandon')
    sys.exit(1)
if not vt.startswith('1.15.'):
    print('ECHEC VERSION inattendu', repr(vt), ', abandon')
    sys.exit(1)
print('ok VERSION', repr(vt), '-> 1.15.27')
jobs.append((p, b, '1.15.27 (07/12/2026)\n'))
if DRY:
    print('dry-run ok : passages trouves, rien ecrit, aucune sauvegarde')
    sys.exit(0)
bak_dir = ROOT / 'bak'
bak_dir.mkdir(parents=True, exist_ok=True)
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
for (pp, orig_b, new_t) in jobs:
    try:
        rel = pp.relative_to(ROOT)
    except ValueError:
        rel = pathlib.Path(pp.name)
    base = str(rel).replace('/', '__').replace(chr(92), '__') + '.bak_' + stamp
    bak = bak_dir / base
    i = 1
    while bak.exists():
        i += 1
        bak = bak_dir / (base + '_' + str(i))
    bak.write_bytes(orig_b)
    print('sauvegarde :', bak)
    pp.write_bytes(new_t.encode('utf-8'))
    print('ecrit :', pp)
print('patch applique')
