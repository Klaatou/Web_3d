# Patch changelog 1.15.25 a 1.15.27 : une entree par lot dans chaque CHANGELOG, sous Non publie / Unreleased.
# A lancer depuis la racine : python patch-changelog-1-15-27.py [--dry-run]
# Ne touche que CHANGELOG.fr.md, CHANGELOG.md. Sauvegarde dans ./bak/CHEMIN.bak_AAAAMMJJ_HHMMSS.
# Python 3.8+ , ASCII seulement.
import datetime, pathlib, sys
DRY = '--dry-run' in sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parent
def load(rel):
    p = ROOT / rel
    if not p.exists():
        print('ECHEC manque', rel)
        sys.exit(1)
    return p, p.read_bytes(), p.read_bytes().decode('utf-8')
jobs = []
# ---- FR ----
p, b, t = load('CHANGELOG.fr.md')
if '1.15.27' in t.split('## 1.15.0')[0] if '## 1.15.0' in t else '1.15.27' in t:
    print('ECHEC FR deja 1.15.27')
    sys.exit(1)
head = '## Non publi\u00e9'
if t.count(head) != 1:
    print('ECHEC FR ancre Non publie', t.count(head))
    sys.exit(1)
entree_fr = head + '\n\n### 07/12/2026 : vol des objets (U, J), tangage dans l\'axe de marche, Y par pas de 90\u00b0, aide H\n\n- **1.15.25** : vol des objets en U et en J : Page Haut / Page Bas pour monter / descendre, Espace pour monter en vol, C pour descendre, tangage (nez haut en mont\u00e9e, nez bas en descente).\n- **1.15.26** : tangage dans l\'axe de marche (plus \u00e0 90\u00b0) ; Y au volant par pas de 90\u00b0 progressifs (0,35 s), objet immobile, seul le cap tourne ; 2 appuis = 180\u00b0, 4 appuis = tour complet.\n- **1.15.27** : aide H, groupe Objets (U, J) ; textes `page.carry.take`, `page.drive.mount`, `page.drive.flip` mis \u00e0 jour (vol, Y 90\u00b0).\n'
t = t.replace(head, entree_fr, 1)
print('ok FR')
jobs.append((p, b, t))
# ---- EN ----
p, b, t = load('CHANGELOG.md')
if '1.15.27' in t.split('## 1.15.0')[0] if '## 1.15.0' in t else '1.15.27' in t:
    print('ECHEC EN deja 1.15.27')
    sys.exit(1)
head = '## Unreleased'
if t.count(head) != 1:
    print('ECHEC EN ancre Unreleased', t.count(head))
    sys.exit(1)
entree_en = head + '\n\n### 07/12/2026: flying objects (U, J), pitch in travel direction, Y in 90\u00b0 steps, H help\n\n- **1.15.25**: flying objects with U and J: Page Up / Page Down to go up / down, Space to go up in flight, C to go down, pitch (nose up when climbing, nose down when descending).\n- **1.15.26**: pitch in travel direction (no longer 90\u00b0 off); Y while driving in progressive 90\u00b0 steps (0.35 s), object still, only the heading turns; 2 presses = 180\u00b0, 4 presses = full turn.\n- **1.15.27**: H help, Objects group (U, J); texts `page.carry.take`, `page.drive.mount`, `page.drive.flip` updated (flight, Y 90\u00b0).\n'
t = t.replace(head, entree_en, 1)
print('ok EN')
jobs.append((p, b, t))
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
