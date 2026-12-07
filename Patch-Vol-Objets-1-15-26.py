# Patch 1.15.26 : vol objet, tangage dans l'axe de marche + Y par pas de 90 deg progressifs.
# A lancer depuis la racine du depot : python patch_vol_objets_1_15_26.py [--dry-run]
# Pre-requis : patch 1.15.25 deja applique (DRIVE_VZ, carryQ2, DRIVE.fly).
# Ne touche que src/core.js. Local et temporaire comme U et J.
# Regles : chaque passage doit exister exactement une fois, sinon rien n'est touche.
# Sauvegarde : avant toute ecriture, copie exacte de l'original dans ./bak/CHEMIN.bak_AAAAMMJJ_HHMMSS
#   (separateurs du chemin remplaces par __, tirets remplaces par _ : que des _ , pas de -).
#   En --dry-run, aucune ecriture, aucune sauvegarde.
# Python 3.8+ , ASCII seulement.
import datetime, pathlib, sys
DRY = '--dry-run' in sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parent
P = ROOT / 'src' / 'core.js'
if not P.exists():
    P = ROOT / 'core.js'
print('cible :', P)
orig_bytes = P.read_bytes()
t = orig_bytes.decode('utf-8')
def rep(old, new, name):
    global t
    n = t.count(old)
    if n != 1:
        print('ECHEC', name, 'trouve', n, 'fois, abandon')
        sys.exit(1)
    t = t.replace(old, new, 1)
    print('ok', name)
# 1 - DRIVE : flipRemain pour le Y progressif
rep(
"  const DRIVE = { on: false, v: 0, R: 1, a0: 0, yaw0: 0, prevView: 'fps', tdist0: 4, pitch0: 0, off: 0, yprev: 0, ef: 1, eb: 1, el: 1, er: 1, top: 2, camD: 4, look: 0, fwd: 0, fly: false, vy: 0, upT: 0 };",
"  const DRIVE = { on: false, v: 0, R: 1, a0: 0, yaw0: 0, prevView: 'fps', tdist0: 4, pitch0: 0, off: 0, yprev: 0, ef: 1, eb: 1, el: 1, er: 1, top: 2, camD: 4, look: 0, fwd: 0, fly: false, vy: 0, upT: 0, flipRemain: 0 };",
"DRIVE flipRemain")
# 2 - reset setModel : flipRemain
rep(
"    landY = null; landKey = ''; CARRY.node = null; DRIVE.on = false; DRIVE.v = 0; DRIVE.fly = false; DRIVE.vy = 0; DRIVE.upT = 0; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN;",
"    landY = null; landKey = ''; CARRY.node = null; DRIVE.on = false; DRIVE.v = 0; DRIVE.fly = false; DRIVE.vy = 0; DRIVE.upT = 0; DRIVE.flipRemain = 0; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN;",
"reset setModel flip")
# 3 - carryLat : axe lateral monde
rep(
"  const carryX = new THREE.Vector3(1, 0, 0), carryQ2 = new THREE.Quaternion();   // 1.15.25 : tangage : rotation autour de l'axe lateral local",
"  const carryX = new THREE.Vector3(1, 0, 0), carryQ2 = new THREE.Quaternion();   // 1.15.25 : tangage (axe corrige en 1.15.26)\n  const carryLat = new THREE.Vector3(1, 0, 0);   // 1.15.26 : axe lateral monde, perpendiculaire au cap W.yaw",
"carryLat")
# 4 - carryPlace : tangage dans l'axe de marche, pas a 90 deg
rep(
"    carryQ.setFromAxisAngle(carryUp, CARRY.ang);   // 1.15.17 : rotation autour de la verticale du monde, exprimee dans le repere du parent\n    carryQ2.setFromAxisAngle(carryX, CARRY.pitch);   // 1.15.25 : tangage : nez en haut si pitch > 0, nez en bas si pitch < 0\n    carryQ.multiply(carryQ2);\n    n.quaternion.copy(carryQp).invert().multiply(carryQ).multiply(carryQp).multiply(CARRY.q0);",
"    carryQ.setFromAxisAngle(carryUp, CARRY.ang);   // 1.15.17 : rotation autour de la verticale du monde, exprimee dans le repere du parent\n    carryLat.set(Math.cos(W.yaw), 0, -Math.sin(W.yaw));   // 1.15.26 : lateral monde = cap croise haut, tangage dans l'axe de marche\n    carryQ2.setFromAxisAngle(carryLat, CARRY.pitch);   // 1.15.26 : nez en haut si pitch > 0, nez en bas si pitch < 0\n    n.quaternion.copy(carryQp).invert().multiply(carryQ2).multiply(carryQ).multiply(carryQp).multiply(CARRY.q0);",
"carryPlace axe marche")
# 5 - driveToggle : reset flipRemain a la montee
rep(
"    c.dyFly = nodeY - W.pos.y; W.grounded = true; W.vy = 0;",
"    c.dyFly = nodeY - W.pos.y; D.flipRemain = 0; W.grounded = true; W.vy = 0;",
"driveToggle flip reset")
# 6 - driveFlip : Y = pas de 90 deg progressif, objet ne tourne pas, seul le cap tourne
old_flip = """  // Y au volant : l'avant et l'arriere s'echangent (le cap tourne de 180 degres, l'objet ne tourne pas)
  function driveFlip() {
    const D = DRIVE; if (!D.on) return false;
    W.yaw += Math.PI; D.yaw0 += Math.PI; W.tyaw += Math.PI; D.yprev += Math.PI; D.v = 0;
    [D.ef, D.eb] = [D.eb, D.ef]; [D.el, D.er] = [D.er, D.el]; D.fwd = 0;
    D.camD = Math.max(3, Math.min(30, D.eb + 3.5)); if (W.view === 'tps') W.tdist = D.camD;
    walkStep(0); dirty = true;
    if (onCarry) onCarry('flip', CARRY.node ? carryName(CARRY.node) : '?');
    return true;
  }"""
new_flip = """  // Y au volant : le cap tourne de 90 deg par appui, progressivement (0.35 s), l'objet ne tourne pas.
  // 1 appui = 90 deg vers la droite, 2 appuis = 180 deg (ancien comportement), 4 appuis = tour complet.
  // Si l'axe detecte a la montee etait le mauvais (largeur au lieu de longueur), 1 appui le corrige.
  // Gabarit tourne d'un coup (collisions, camera), cap tourne en douceur (driveStep, flipRemain).
  function driveFlip() {
    const D = DRIVE; if (!D.on) return false;
    D.flipRemain += Math.PI / 2; D.v = 0;
    const oEf = D.ef, oEb = D.eb, oEl = D.el, oEr = D.er; D.ef = oEr; D.eb = oEl; D.er = oEb; D.el = oEf; D.fwd = 0;
    D.camD = Math.max(3, Math.min(30, D.eb + 3.5)); if (W.view === 'tps') W.tdist = D.camD;
    walkStep(0); dirty = true;
    if (onCarry) onCarry('flip', CARRY.node ? carryName(CARRY.node) : '?');
    return true;
  }"""
rep(old_flip, new_flip, "driveFlip 90deg")
# 7 - driveStop : reset flipRemain
rep(
"    D.on = false; D.v = 0; D.fly = false; D.vy = 0; D.upT = 0; if (onFly) onFly(false);",
"    D.on = false; D.v = 0; D.fly = false; D.vy = 0; D.upT = 0; D.flipRemain = 0; if (onFly) onFly(false);",
"driveStop flip reset")
# 8 - driveStep : avance du Y progressif, avant le reste
rep(
"    if (dt > 0) {\n      if (!D.fly) { if (k.has('PageUp')) { D.upT += dt; if (D.upT > 0.4) { D.fly = true; D.vy = 0; D.upT = 0; if (onFly) onFly(true); } } else D.upT = 0; }",
"    if (dt > 0) {\n      if (D.flipRemain) { const step = Math.PI / 2, maxD = step * dt / 0.35; const dd = Math.abs(D.flipRemain) <= maxD ? D.flipRemain : Math.sign(D.flipRemain) * maxD; W.yaw += dd; D.yaw0 += dd; W.tyaw += dd; D.yprev += dd; D.flipRemain -= dd; }\n      if (!D.fly) { if (k.has('PageUp')) { D.upT += dt; if (D.upT > 0.4) { D.fly = true; D.vy = 0; D.upT = 0; if (onFly) onFly(true); } } else D.upT = 0; }",
"driveStep flip progressif")
if DRY:
    print('dry-run ok : passages trouves, rien ecrit, aucune sauvegarde')
    sys.exit(0)
try:
    rel = P.relative_to(ROOT)
except ValueError:
    rel = pathlib.Path(P.name)
bak_dir = ROOT / 'bak'
bak_dir.mkdir(parents=True, exist_ok=True)
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
base = str(rel).replace('/', '__').replace(chr(92), '__') + '.bak_' + stamp
bak = bak_dir / base
i = 1
while bak.exists():
    i += 1
    bak = bak_dir / (base + '_' + str(i))
bak.write_bytes(orig_bytes)
print('sauvegarde :', bak)
P.write_bytes(t.encode('utf-8'))
print('patch applique,', len(t), 'octets')
