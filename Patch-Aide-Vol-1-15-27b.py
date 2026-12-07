# Patch 1.15.27b : aide H + textes vol objet, version robuste (remplace par cle, pas par ligne entiere).
# A lancer depuis la racine du depot : python patch-aide-vol-1-15-27b.py [--dry-run]
# Ne touche que src/i18n/fr.json, src/i18n/en.json, src/template.html, VERSION.
# Sauvegarde dans ./bak/CHEMIN.bak_AAAAMMJJ_HHMMSS (que des _ , pas de -). En --dry-run, rien d'ecrit.
# Python 3.8+ , ASCII seulement.
import datetime, pathlib, re, sys
DRY = '--dry-run' in sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parent
def load(rel):
    p = ROOT / rel
    if not p.exists():
        print('ECHEC manque', rel, 'lance depuis la racine, patch dans la racine')
        sys.exit(1)
    b = p.read_bytes()
    return p, b, b.decode('utf-8')
def set_json(txt, key, val, name):
    pat = re.compile(r'("' + re.escape(key) + r'"\s*:\s*")[^"]*(")', re.DOTALL)
    m = pat.search(txt)
    if not m:
        print('ECHEC', name, 'cle introuvable', key)
        sys.exit(1)
    print('ok', name)
    return txt[:m.start(2)] + val + txt[m.end(2):] if False else pat.sub(lambda mm: mm.group(1) + val + mm.group(2), txt, count=1)
def insert_help(txt, lang):
    if 'page.help.g.objects' in txt:
        print('ECHEC help deja present', lang)
        sys.exit(1)
    anchor = '"page.help.g.zones": "Zones",'
    if txt.count(anchor) != 1:
        print('ECHEC ancre g.zones', lang, txt.count(anchor))
        sys.exit(1)
    if lang == 'fr':
        add = anchor + '\n  "page.help.g.objects": "Objets",\n  "page.help.take": "U : prendre / poser l\'objet vis\u00e9 (molette : le tourner, Page Haut / Page Bas : voler avec)",\n  "page.help.drive": "J : conduire l\'objet vis\u00e9 (fl\u00e8ches : rouler, Page Haut / Page Bas : voler, Y : cap + 90\u00b0, V : vue avant, J : descendre)",'
    else:
        add = anchor + '\n  "page.help.g.objects": "Objects",\n  "page.help.take": "U: pick up / drop the aimed object (mouse wheel: turn it, Page Up / Page Down: fly with it)",\n  "page.help.drive": "J: drive the aimed object (arrows: drive, Page Up / Page Down: fly, Y: heading + 90\u00b0, V: front view, J: get off)",'
    print('ok help', lang)
    return txt.replace(anchor, add, 1)
jobs = []
p, b, t = load('src/i18n/fr.json')
t = set_json(t, 'page.carry.take', 'Objet pris : {0} (U pour le l\u00e2cher, molette pour le tourner, Page Haut / Page Bas pour voler avec)', 'fr carry.take')
t = set_json(t, 'page.drive.mount', 'Au volant : {0} (fl\u00e8ches pour conduire, Maj pour acc\u00e9l\u00e9rer, Page Haut / Page Bas pour voler, Y pour tourner le cap de 90\u00b0, V pour la vue avant, J pour descendre)', 'fr drive.mount')
t = set_json(t, 'page.drive.flip', 'Cap tourn\u00e9 de 90\u00b0', 'fr drive.flip')
t = insert_help(t, 'fr')
jobs.append((p, b, t))
p, b, t = load('src/i18n/en.json')
t = set_json(t, 'page.carry.take', 'Picked up: {0} (U to drop it, mouse wheel to turn it, Page Up / Page Down to fly with it)', 'en carry.take')
t = set_json(t, 'page.drive.mount', 'Driving: {0} (arrows to drive, Shift to speed up, Page Up / Page Down to fly, Y to turn the heading 90\u00b0, V for the front view, J to get off)', 'en drive.mount')
t = set_json(t, 'page.drive.flip', 'Heading turned 90\u00b0', 'en drive.flip')
t = insert_help(t, 'en')
jobs.append((p, b, t))
p, b, t = load('src/template.html')
anchor = "fly ? grp(tr('page.help.g.fly')"
if t.count(anchor) != 1:
    print('ECHEC ancre template', t.count(anchor))
    sys.exit(1)
if 'page.help.g.objects' in t:
    print('ECHEC template deja fait')
    sys.exit(1)
# insere apres la ligne fly : on repere la fin de la ligne fly
idx = t.find(anchor)
eol = t.find('\n', idx)
if eol == -1:
    print('ECHEC fin ligne template')
    sys.exit(1)
t = t[:eol+1] + "    grp(tr('page.help.g.objects'), [tr('page.help.take'), tr('page.help.drive')]),\n" + t[eol+1:]
print('ok template')
jobs.append((p, b, t))
p = ROOT / 'VERSION'
if not p.exists():
    print('ECHEC VERSION manque')
    sys.exit(1)
b = p.read_bytes()
vt = b.decode('utf-8').strip()
if '1.15.27' in vt:
    print('ECHEC VERSION deja 1.15.27')
    sys.exit(1)
if not vt.startswith('1.15.'):
    print('ECHEC VERSION inattendu', repr(vt))
    sys.exit(1)
print('ok VERSION', repr(vt), '-> 1.15.27')
jobs.append((p, b, '1.15.27 (07/12/2026)\n'))
if DRY:
    print('dry-run ok, rien ecrit')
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
