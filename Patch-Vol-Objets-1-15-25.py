# Patch 1.15.25 : vol des objets en U et en J, avec bascule (tangage).
# A lancer depuis la racine du depot : python patch_vol_objets_1_15_25.py [--dry-run]
# Ne touche que src/core.js. Local et temporaire comme U et J : pas de serveur, pas de GLB reecrit.
# Regles : chaque passage doit exister exactement une fois, sinon rien n'est touche.
# Sauvegarde : avant toute ecriture, copie exacte de l'original dans ./bak/CHEMIN.bak-AAAAMMJJ-HHMMSS
#   (separateurs du chemin remplaces par __, ex : bak/src__core.js.bak-20261207-103000).
#   En --dry-run, aucune ecriture, aucune sauvegarde.
# Python 3.8+ , ASCII seulement.
import datetime, pathlib, sys
DRY = '--dry-run' in sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parent
P = ROOT / 'src' / 'core.js'
if not P.exists():
    # repli pour un essai sur une copie : core.js a cote du patch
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
# 1 - CARRY : dyFly, pitch, pitchT, pp, prevT
rep(
"  const CARRY = { node: null, rx: 0, rz: 0, dx: 0, dz: 0, dyNode: 0, yOff: 0, lastG: null, px: NaN, py: NaN, pz: NaN, pa: NaN, ang: 0, wh: 0, q0: new THREE.Quaternion() };",
"  const CARRY = { node: null, rx: 0, rz: 0, dx: 0, dz: 0, dyNode: 0, yOff: 0, lastG: null, px: NaN, py: NaN, pz: NaN, pa: NaN, ang: 0, wh: 0, q0: new THREE.Quaternion(), dyFly: 0, pitch: 0, pitchT: 0, pp: NaN, prevT: 0 };",
"CARRY")
# 2 - DRIVE : fly, vy, upT
rep(
"  const DRIVE = { on: false, v: 0, R: 1, a0: 0, yaw0: 0, prevView: 'fps', tdist0: 4, pitch0: 0, off: 0, yprev: 0, ef: 1, eb: 1, el: 1, er: 1, top: 2, camD: 4, look: 0, fwd: 0 };",
"  const DRIVE = { on: false, v: 0, R: 1, a0: 0, yaw0: 0, prevView: 'fps', tdist0: 4, pitch0: 0, off: 0, yprev: 0, ef: 1, eb: 1, el: 1, er: 1, top: 2, camD: 4, look: 0, fwd: 0, fly: false, vy: 0, upT: 0 };",
"DRIVE")
# 3 - constantes vol
rep(
"  const DRIVE_VMAX = 9, DRIVE_VREV = 3, DRIVE_ACC = 6, DRIVE_BRAKE = 10, DRIVE_FRIC = 4;   // m/s, m/s, m/s2, m/s2, m/s2 (provisoires)",
"  const DRIVE_VMAX = 9, DRIVE_VREV = 3, DRIVE_ACC = 6, DRIVE_BRAKE = 10, DRIVE_FRIC = 4;   // m/s, m/s, m/s2, m/s2, m/s2 (provisoires)\n  const DRIVE_VZ = 5, DRIVE_PITCH_MAX = 0.52;   // 1.15.25 : vol objet : montee/descente 5 m/s (x2 avec Maj), tangage max 30 deg",
"constantes vol")
# 4 - reset setModel
rep(
"    landY = null; landKey = ''; CARRY.node = null; DRIVE.on = false; DRIVE.v = 0;",
"    landY = null; landKey = ''; CARRY.node = null; DRIVE.on = false; DRIVE.v = 0; DRIVE.fly = false; DRIVE.vy = 0; DRIVE.upT = 0; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN;",
"reset setModel")
# 5 - carryUp + carryX / carryQ2
rep(
"  const carryUp = new THREE.Vector3(0, 1, 0), carryQ = new THREE.Quaternion(), carryQp = new THREE.Quaternion();",
"  const carryUp = new THREE.Vector3(0, 1, 0), carryQ = new THREE.Quaternion(), carryQp = new THREE.Quaternion();\n  const carryX = new THREE.Vector3(1, 0, 0), carryQ2 = new THREE.Quaternion();   // 1.15.25 : tangage : rotation autour de l'axe lateral local",
"carryX")
# 6 - carryPlace : lacet + tangage, pp
rep(
"    carryQ.setFromAxisAngle(carryUp, CARRY.ang);   // 1.15.17 : rotation autour de la verticale du monde, exprimee dans le repere du parent",
"    carryQ.setFromAxisAngle(carryUp, CARRY.ang);   // 1.15.17 : rotation autour de la verticale du monde, exprimee dans le repere du parent\n    carryQ2.setFromAxisAngle(carryX, CARRY.pitch);   // 1.15.25 : tangage : nez en haut si pitch > 0, nez en bas si pitch < 0\n    carryQ.multiply(carryQ2);",
"carryPlace tangage")
rep(
"    CARRY.px = x; CARRY.py = y; CARRY.pz = z; CARRY.pa = CARRY.ang; dirty = true;",
"    CARRY.px = x; CARRY.py = y; CARRY.pz = z; CARRY.pa = CARRY.ang; CARRY.pp = CARRY.pitch; dirty = true;",
"carryPlace pp")
# 7 - carryToggle : dyFly, pitch reset
rep(
"    CARRY.node = node; CARRY.px = NaN; CARRY.pa = NaN; CARRY.ang = 0; CARRY.wh = 0; CARRY.q0.copy(node.quaternion);",
"    CARRY.node = node; CARRY.px = NaN; CARRY.pa = NaN; CARRY.ang = 0; CARRY.wh = 0; CARRY.q0.copy(node.quaternion); CARRY.dyFly = carryP.y - W.pos.y; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN; CARRY.prevT = performance.now();",
"carryToggle dyFly")
# 8 - carryTick : vol + tangage
old_tick = """  function carryTick() {
    const c = CARRY, n = c.node;
    if (!n || !walking) return;
    const cy = Math.cos(W.yaw), sy = Math.sin(W.yaw), tx = W.pos.x + c.rx * cy + c.rz * sy, tz = W.pos.z - c.rx * sy + c.rz * cy;
    let g = W.grid ? floorAt(W.grid, tx, tz, W.pos.y + 0.5) : null;
    if (g === null) g = c.lastG; else c.lastG = g;
    const ca = Math.cos(c.ang), sa = Math.sin(c.ang);   // le decalage origine -> centre tourne avec l'objet : le centre garde sa place par rapport a l'avatar
    const x = tx + c.dx * ca + c.dz * sa, y = g + c.yOff + c.dyNode, z = tz - c.dx * sa + c.dz * ca;
    if (!(Math.abs(x - c.px) + Math.abs(y - c.py) + Math.abs(z - c.pz) <= 1e-4 && c.pa === c.ang)) carryPlace(x, y, z);
  }"""
new_tick = """  function carryTick() {
    const c = CARRY, n = c.node;
    if (!n || !walking) return;
    const cy = Math.cos(W.yaw), sy = Math.sin(W.yaw), tx = W.pos.x + c.rx * cy + c.rz * sy, tz = W.pos.z - c.rx * sy + c.rz * cy;
    let g = W.grid ? floorAt(W.grid, tx, tz, W.pos.y + 0.5) : null;
    if (g === null) g = c.lastG; else c.lastG = g;
    const flying = W.fly || DRIVE.fly;
    const now = performance.now(); let dt = (now - (c.prevT || now)) / 1000; c.prevT = now; if (!(dt > 0 && dt < 0.5)) dt = 0.016;
    if (DRIVE.on && DRIVE.fly) { const vh = Math.abs(DRIVE.v); let tt = Math.atan2(DRIVE.vy, Math.max(vh, 2)); c.pitchT = Math.max(-DRIVE_PITCH_MAX, Math.min(DRIVE_PITCH_MAX, tt)); }
    else if (W.fly && !DRIVE.on) { const up = (W.keys.has('PageUp') || W.keys.has('Space') ? 1 : 0) - (W.keys.has('KeyC') || W.keys.has('PageDown') ? 1 : 0); c.pitchT = up * DRIVE_PITCH_MAX; }
    else c.pitchT = 0;
    const kk = 1 - Math.exp(-dt * 8); c.pitch += (c.pitchT - c.pitch) * kk; if (Math.abs(c.pitchT - c.pitch) < 0.001) c.pitch = c.pitchT;
    const ca = Math.cos(c.ang), sa = Math.sin(c.ang);
    const x = tx + c.dx * ca + c.dz * sa, y = flying ? W.pos.y + c.dyFly : g + c.yOff + c.dyNode, z = tz - c.dx * sa + c.dz * ca;
    if (!(Math.abs(x - c.px) + Math.abs(y - c.py) + Math.abs(z - c.pz) <= 1e-4 && c.pa === c.ang && Math.abs(c.pitch - c.pp) <= 1e-4)) carryPlace(x, y, z);
  }"""
rep(old_tick, new_tick, "carryTick")
# 9 - startFly : autorise DRIVE.on -> vol objet
rep(
"    if (!walking || W.fly || cfg.fly === false || DRIVE.on) return false;",
"    if (!walking || W.fly || cfg.fly === false) return false;\n    if (DRIVE.on) { if (DRIVE.fly) return false; DRIVE.fly = true; DRIVE.vy = 0; DRIVE.upT = 0; if (onFly) onFly(true); dirty = true; return true; }",
"startFly DRIVE")
# 10 - toggleFly : DRIVE.on -> bascule vol objet
rep(
"    if (!walking || cfg.fly === false || DRIVE.on) return false;",
"    if (!walking || cfg.fly === false) return false;\n    if (DRIVE.on) { DRIVE.fly = !DRIVE.fly; DRIVE.vy = 0; DRIVE.upT = 0; if (onFly) onFly(DRIVE.fly); dirty = true; return DRIVE.fly; }",
"toggleFly DRIVE")
# 11 - driveToggle : montee en vol garde l'altitude
rep(
"    if (W.fly) { W.fly = false; W.vy = 0; if (onFly) onFly(false); }",
"    const wasFly = W.fly;\n    if (W.fly) { W.fly = false; W.vy = 0; }",
"driveToggle wasFly")
rep(
"    W.pos.set(tx, c.lastG === null ? W.pos.y : c.lastG, tz); W.grounded = true; W.vy = 0;   // l'avatar prend la place du centre de l'objet : l'objet ne bouge pas",
"    n.getWorldPosition(carryP); const nodeY = carryP.y;\n    if (wasFly) { W.pos.set(tx, W.pos.y, tz); D.fly = true; D.vy = 0; D.upT = 0; if (onFly) onFly(true); } else { W.pos.set(tx, c.lastG === null ? W.pos.y : c.lastG, tz); D.fly = false; D.vy = 0; D.upT = 0; }\n    c.dyFly = nodeY - W.pos.y; W.grounded = true; W.vy = 0;",
"driveToggle altitude")
# 12 - driveStop : reset vol
rep(
"    D.on = false; D.v = 0;",
"    D.on = false; D.v = 0; D.fly = false; D.vy = 0; D.upT = 0; if (onFly) onFly(false);",
"driveStop reset vol")
# 13 - driveStep : vol, tangage via vy, virage sur place en vol, pas de colle au sol en vol
old_step_head = """  function driveStep(dt, G, hasGround, run) {
    const D = DRIVE, k = W.keys;
    { const d0 = W.tyaw - D.yprev; D.off = Math.atan2(Math.sin(d0), Math.cos(d0)); }   // 1.15.21 : la souris change le decalage de la camera par rapport au cap, il est garde quand l'objet tourne
    W.jumpReq = false; W.vy = 0; W.grounded = true;
    const f = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    const st = (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0) - (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0);
    if (dt > 0) {"""
new_step_head = """  function driveStep(dt, G, hasGround, run) {
    const D = DRIVE, k = W.keys;
    { const d0 = W.tyaw - D.yprev; D.off = Math.atan2(Math.sin(d0), Math.cos(d0)); }   // 1.15.21 : la souris change le decalage de la camera par rapport au cap, il est garde quand l'objet tourne
    W.jumpReq = false; W.vy = 0; W.grounded = true;
    const f = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    const st = (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0) - (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0);
    const up = (k.has('PageUp') || (D.fly && k.has('Space')) ? 1 : 0) - (k.has('KeyC') || k.has('PageDown') ? 1 : 0);   // 1.15.25 : montee/descente en vol objet, comme l'avatar
    if (dt > 0) {
      if (!D.fly) { if (k.has('PageUp')) { D.upT += dt; if (D.upT > 0.4) { D.fly = true; D.vy = 0; D.upT = 0; if (onFly) onFly(true); } } else D.upT = 0; }
      if (D.fly) { const vzT = up * DRIVE_VZ * (run ? 2 : 1); const kv = 1 - Math.exp(-dt * 6); D.vy += (vzT - D.vy) * kv; if (Math.abs(vzT - D.vy) < 0.01) D.vy = vzT; let ny = W.pos.y + D.vy * dt; if (hasGround) { const gF = G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP); if (gF !== null && ny <= gF) { ny = gF; D.fly = false; D.vy = 0; D.upT = 0; if (onFly) onFly(false); } } W.pos.y = ny; }"""
rep(old_step_head, new_step_head, "driveStep tete vol")
rep(
"      W.yaw += st * 1.8 * dt * Math.min(1, Math.abs(D.v) / 3) * (D.v >= 0 ? 1 : -1);",
"      if (D.fly && Math.abs(D.v) < 0.5) W.yaw += st * 1.8 * dt; else W.yaw += st * 1.8 * dt * Math.min(1, Math.abs(D.v) / 3) * (D.v >= 0 ? 1 : -1);   // 1.15.25 : en vol stationnaire on tourne sur place",
"driveStep virage vol")
rep(
"          if (G.ground(W.pos.x + dx, W.pos.z + dz, W.pos.y + STEP_UP) !== null) { W.pos.x += dx; W.pos.z += dz; } else D.v = 0;   // bord de la region : arret",
"          if (D.fly || G.ground(W.pos.x + dx, W.pos.z + dz, W.pos.y + STEP_UP) !== null) { W.pos.x += dx; W.pos.z += dz; } else D.v = 0;   // bord de la region : arret (en vol on passe au-dessus du vide)",
"driveStep bord vol")
rep(
"    if (hasGround) { const g = G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP); if (g !== null) W.pos.y += (g - W.pos.y) * Math.min(1, Math.max(dt, 0) * 18); }",
"    if (hasGround && !D.fly) { const g = G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP); if (g !== null) W.pos.y += (g - W.pos.y) * Math.min(1, Math.max(dt, 0) * 18); }   // 1.15.25 : en vol on ne recolle pas au sol",
"driveStep pas de colle")
if DRY:
    print('dry-run ok : passages trouves, rien ecrit, aucune sauvegarde')
    sys.exit(0)
# Sauvegarde AVANT ecriture, seulement si tous les passages ont ete trouves.
try:
    rel = P.relative_to(ROOT)
except ValueError:
    rel = pathlib.Path(P.name)
bak_dir = ROOT / 'bak'
bak_dir.mkdir(parents=True, exist_ok=True)
stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
base = str(rel).replace('/', '__').replace(chr(92), '__') + '.bak-' + stamp
bak = bak_dir / base
i = 1
while bak.exists():
    i += 1
    bak = bak_dir / (base + '-' + str(i))
bak.write_bytes(orig_bytes)
print('sauvegarde :', bak)
P.write_bytes(t.encode('utf-8'))
print('patch applique,', len(t), 'octets')
