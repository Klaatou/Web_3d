// ===== core partagé (viewer + export) =====
const FOLIAGE_KEYS = ['leaf','foliage','feuill','canopy','crown','branch','tree','bush','plant','palm','herbe','grass'];
const TRUNK_KEYS = ['bark','trunk','tronc','ecorce'];

function nameHas(name, tokens) {
  if (!name || !tokens.length) return false;
  const low = name.toLowerCase();
  const words = name.replace(/([a-z0-9])([A-Z])/g, '$1 $2').toLowerCase().split(/[^a-z0-9\u00e0-\u00ff]+/).filter(Boolean);
  const compact = words.join('');
  return tokens.some(t => t[0] === '=' ? low === t.slice(1) : (/[^a-z0-9\u00e0-\u00ff]/.test(t) ? low.includes(t) : (compact.startsWith(t) || words.some(w => w.startsWith(t)))));
}
// v36 : disposition du clavier. La marche garde les codes physiques (KeyW, KeyA, KeyS, KeyD : Z Q S D sur AZERTY, W A S D sur QWERTY) ;
// l'aide affiche les lettres RÉELLES. Réglage 'auto' (navigator.keyboard.getLayoutMap() si présent, sinon la langue du navigateur), 'azerty' ou 'qwerty'.
const KB = {
  pref: 'auto', detected: null, listeners: [],
  byLang() { const l = String((typeof navigator !== 'undefined' && (navigator.language || (navigator.languages || [])[0])) || ''); return /^fr(-(fr|be))?$/i.test(l) ? 'azerty' : 'qwerty'; },
  layout() { return this.pref === 'azerty' || this.pref === 'qwerty' ? this.pref : (this.detected || this.byLang()); },
  keys() { return this.layout() === 'azerty' ? { fwd: 'Z', left: 'Q', back: 'S', right: 'D' } : { fwd: 'W', left: 'A', back: 'S', right: 'D' }; },
  setPref(v) { this.pref = v === 'azerty' || v === 'qwerty' ? v : 'auto'; for (const f of this.listeners) { try { f(); } catch (_) {} } },
  detect() {
    try {
      if (typeof navigator !== 'undefined' && navigator.keyboard && navigator.keyboard.getLayoutMap) navigator.keyboard.getLayoutMap().then(m => {
        const w = m.get('KeyW'), q = m.get('KeyQ');
        const d = (w === 'z' || q === 'a') ? 'azerty' : ((w === 'w' && q === 'q') ? 'qwerty' : null);
        if (d && d !== this.detected) { this.detected = d; for (const f of this.listeners) { try { f(); } catch (_) {} } }
      }).catch(() => {});
    } catch (_) {}
  }
};
KB.detect();
// v39 : diagnostic à copier (bouton « Copier le diagnostic » de la page et du viewer) : état technique, durées des tuiles et 10 dernières erreurs.
// Jamais d'adresse de serveur (remplacée par ADRESSE) ni la partie # de l'adresse (pseudo, clé).
const DIAG = { errs: [] };
DIAG.mask = s => String(s).replace(/data:[^,\s]*,[^\s)]*/g, 'data:…').replace(/\b([a-z][a-z0-9+.-]*:\/\/)[^\/\s'"<>)]+/gi, '$1ADRESSE');
DIAG.str = x => {
  if (x && typeof x === 'object' && (x.message || x.stack)) {
    const at = String(x.stack || '').split('\n').map(l => l.trim()).filter(l => /^at |@/.test(l)).slice(0, 2);
    return String(x.message || x) + (at.length ? ' | ' + at.join(' | ') : '');
  }
  if (typeof x === 'string') return x;
  try { return JSON.stringify(x); } catch (_) { return String(x); }
};
DIAG.note = (kind, ...a) => {
  try {
    const s = DIAG.mask(a.map(DIAG.str).join(' ')).replace(/\b\d{1,3}(\.\d{1,3}){3}\b/g, 'ADRESSE').slice(0, 500);
    DIAG.errs.push((performance.now() / 1000).toFixed(1) + ' s [' + kind + '] ' + s);
    if (DIAG.errs.length > 10) DIAG.errs.shift();
  } catch (_) {}
};
if (typeof window !== 'undefined' && !window.__web3dDiag) {
  window.__web3dDiag = DIAG;
  addEventListener('error', e => {
    const t = e.target;
    if (t && t !== window && t.tagName) DIAG.note('load', t.tagName.toLowerCase() + ' ' + (t.currentSrc || t.src || t.href || ''));
    else DIAG.note('error', e.error || ((e.message || '') + (e.filename ? ' (' + e.filename + ':' + e.lineno + ')' : '')));
  }, true);
  addEventListener('unhandledrejection', e => DIAG.note('promise', e.reason));
  for (const k of ['error', 'warn']) { const f = console[k]; console[k] = function (...a) { DIAG.note(k, ...a); return f.apply(this, a); }; }
}
// v40 : manuel complet sur GitHub, dans la langue de la page (français, sinon anglais)
const manualUrl = () => 'https://github.com/Klaatou/Web_3d/blob/main/docs/' + (LANG === 'fr' ? 'fr/MANUEL.md' : 'en/MANUAL.md');
// nom du moteur de rendu WebGL (carte graphique, ou moteur logiciel)
function gpuName(r) {
  let gpu = '?';
  try {
    const gl = r.getContext(); gpu = String(gl.getParameter(gl.RENDERER) || '?');
    if (/^WebKit WebGL$|^Mozilla$/i.test(gpu)) { const ext = gl.getExtension('WEBGL_debug_renderer_info'); if (ext) gpu = String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)); }
  } catch (_) {}
  return gpu;
}
// v42 : rendu sans carte graphique (moteur logiciel) : la page propose le rendu léger
const softName = n => /Basic Render|SwiftShader|llvmpipe|softpipe|Software/i.test(n);
const softGpu = r => softName(gpuName(r));
// 1.10.9 : fenetre du diagnostic : le texte est affiche, selectionnable, EN PLUS d'etre copie dans le presse-papiers (page et viewer). Une seule fenetre (#diagWin),
// dont le champ de texte est #diagOut ; Echap ou la croix la ferme ; un nouvel appel met le texte et le message a jour. select : le texte est selectionne (copie refusee).
function diagShow(text, status, select) {
  let w = document.getElementById('diagWin');
  if (!w) {
    w = document.createElement('div'); w.id = 'diagWin'; w.setAttribute('role', 'dialog'); w.setAttribute('aria-label', tr('core.diag.win.title'));
    w.style.cssText = 'position:fixed;z-index:80;left:50%;top:50%;transform:translate(-50%,-50%);box-sizing:border-box;width:fit-content;max-width:96vw;max-height:94vh;display:flex;flex-direction:column;gap:6px;padding:8px 10px;background:#fff;color:#000;border:2px solid #000;border-radius:8px;box-shadow:0 8px 28px #000a;font:12px/1.4 ui-monospace,Consolas,monospace';
    const head = document.createElement('div'), ti = document.createElement('b'), st = document.createElement('span'), x = document.createElement('button'), ta = document.createElement('textarea');
    head.style.cssText = 'display:flex;align-items:center;gap:8px'; ti.textContent = tr('core.diag.win.title');
    st.id = 'diagStatus'; st.style.cssText = 'flex:1;min-width:0';
    x.type = 'button'; x.id = 'diagClose'; x.textContent = '\u00d7'; x.title = tr('core.diag.win.close'); x.setAttribute('aria-label', tr('core.diag.win.close'));
    x.style.cssText = 'font:inherit;font-size:16px;line-height:1;padding:0 8px;border:1px solid #000;border-radius:4px;background:#fff;color:#000;cursor:pointer';
    ta.id = 'diagOut'; ta.readOnly = true; ta.spellcheck = false; ta.setAttribute('aria-label', tr('core.diag.win.title'));
    ta.style.cssText = 'display:block;width:min(820px,90vw);box-sizing:border-box;resize:both;font:inherit;white-space:pre-wrap;overflow:auto';
    const close = () => { w.style.display = 'none'; };
    x.onclick = close;
    w.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); e.preventDefault(); close(); } });
    head.append(ti, st, x); w.append(head, ta); document.body.appendChild(w);
  }
  w.style.display = 'flex';
  const ta = document.getElementById('diagOut');
  ta.value = text; document.getElementById('diagStatus').textContent = status || '';
  ta.style.height = 'auto'; ta.style.height = Math.min(ta.scrollHeight + 4, Math.round(innerHeight * 0.8)) + 'px';      // la hauteur suit le texte (jusqu'a 80 % de l'ecran) ; le coin la change ensuite, dans les deux sens
  ta.focus(); if (select) ta.select(); else ta.setSelectionRange(0, 0);
}
// texte du diagnostic ; extra = { cfgVersion, lines } : version de la configuration de la région, lignes d'état propres à la page ou au viewer
function diagText(viewer, extra) {
  const x = extra || {}, L = (k, v) => tr('core.diag.line', k, v), out = [tr('core.diag.title')];
  const nb = (v, d) => (Number.isFinite(v) ? i18nNum(v, d || 0) : '?');   // nombres à la manière de la langue (virgule en français)
  out.push(L(tr('core.diag.version'), '__CORE_VERSION__' + (x.cfgVersion && x.cfgVersion !== '__CORE_VERSION__' ? ' ; ' + tr('core.diag.cfgver', x.cfgVersion) : '')));
  out.push(L(tr('core.diag.date'), new Date().toLocaleString(({ fr: 'fr-FR', en: 'en-GB' })[LANG]) + ' ; ' + tr('core.diag.uptime', nb(performance.now() / 1000))));
  out.push(L(tr('core.diag.page'), location.protocol + (location.host ? '//ADRESSE' : '//') + location.pathname + location.search));
  out.push(L(tr('core.diag.lang'), LANG + ' · ' + ((navigator.languages || []).join(',') || navigator.language || '?') + ' · ' + KB.layout().toUpperCase()));
  out.push(L(tr('core.diag.browser'), navigator.userAgent));
  const r = viewer && viewer.renderer;
  out.push(L(tr('core.diag.screen'), tr('core.diag.screen.v', innerWidth, innerHeight, nb(devicePixelRatio, 2), r ? nb(r.getPixelRatio(), 2) : '?')));
  if (r) {
    const gpu = gpuName(r);
    out.push(L(tr('core.diag.gpu'), tr('core.diag.gpu.v', gpu, r.capabilities && r.capabilities.isWebGL2 ? 2 : 1, r.capabilities ? r.capabilities.maxTextureSize : '?')));
    const i = r.info || {}, ri = i.render || {}, mi = i.memory || {};
    out.push(L(tr('core.diag.render'), tr('core.diag.render.v', ri.triangles, ri.calls, mi.geometries, mi.textures, (i.programs || []).length)));
  }
  if (viewer && viewer.cfg && viewer.renderStats) {
    // v42 : réglages du rendu léger en cours, images rendues sur les 5 dernières secondes et ce qui force le rendu continu
    const c = viewer.cfg, s = viewer.renderStats(), yn = v => (v ? tr('common.yes') : tr('common.no'));
    const rad = viewer.tiled && viewer.tilesState ? nb(viewer.tilesState().radius) + ' m' : '\u2014';
    out.push(L(tr('core.diag.light'), tr('core.diag.light.v', nb(Math.round((Number(c.pixelScale) > 0 ? Number(c.pixelScale) : 1) * 100)), Number(c.fpsMax) > 0 ? nb(Number(c.fpsMax)) : tr('core.diag.light.nolimit'), yn(!!c.ovOnly), rad, yn(c.antialias !== false))));
    const why = { sea: tr('core.diag.cause.sea'), peers: tr('core.diag.cause.peers'), walk: tr('core.diag.cause.walk'), tiles: tr('core.diag.cause.tiles') };
    out.push(L(tr('core.diag.fps'), tr('core.diag.fps.v', nb(s.rate, 1), s.causes.length ? s.causes.map(k => why[k]).join(', ') : tr('core.diag.cause.none'))));
    { const ms = viewer.mergeStats && viewer.mergeStats(); out.push(L(tr('core.diag.merge'), ms ? tr('core.diag.merge.v', ms.merged, ms.groups, ms.ms) : yn(false))); }
  }
  if (viewer && viewer.metalInfo) { const k = viewer.metalInfo(); out.push(L(tr('core.diag.metal'), tr('core.diag.metal.v', nb(k.pct), k.metal, k.total, k.env))); }   // 1.10.8 : reflets metalliques : reglage, materiaux metalliques charges, ceux qui ont les reflets
  if (viewer && viewer.imageDiag) for (const d of viewer.imageDiag().slice(0, 60)) out.push(L(tr('core.diag.image'), tr('core.diag.image.v', d.id, d.target || '\u2014', d.loaded || '\u2014', d.cap ? '\u00ab ' + d.cap + ' \u00bb (' + (d.src === 'txt' ? tr('core.diag.image.txt') : tr('core.diag.image.name')) + (d.vis ? '' : ', ' + tr('core.diag.image.hidden')) + ')' : '\u2014')));
  if (viewer && viewer.videoDiag) for (const d of viewer.videoDiag().slice(0, 60)) out.push(L(tr('core.diag.video'), tr('core.diag.video.v', d.id, d.target || '\u2014', d.loaded || '\u2014', ({ fail: tr('core.diag.video.s.fail'), wait: tr('core.diag.video.s.wait'), play: tr('core.diag.video.s.play'), pause: tr('core.diag.video.s.pause'), user: tr('core.diag.video.s.user') })[d.state] + (d.n > 1 ? tr('core.diag.video.trk', d.ti + 1, d.n, d.name) : '') + (d.snd > 0 ? tr('core.diag.video.snd', Math.round(d.snd * 100)) : (d.sound && d.state === 'play' ? tr('core.diag.video.mute') : '')))));   // 1.12.7 ; son : 1.12.9
  if (viewer && viewer.animInfo && viewer.imageDiag && viewer.imageDiag().length) {   // 1.6.16 : GIF animes decodes, changements d'image, mouvement reduit demande au systeme
    const a = viewer.animInfo(), red = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    out.push(L(tr('core.diag.anim'), tr('core.diag.anim.v', a.planes, a.ticks, red ? tr('common.yes') : tr('common.no'))));
  }
  const pm = performance.memory;
  out.push(L(tr('core.diag.mem'), pm && pm.usedJSHeapSize ? tr('core.diag.mem.v', nb(pm.usedJSHeapSize / 1048576), nb(pm.jsHeapSizeLimit / 1048576)) : tr('core.diag.na')));
  if (viewer && viewer.tiled && viewer.tilesState) {
    try {
      const s = viewer.tilesState(), ok = (s.log || []).filter(l => l.ok);
      out.push(L(tr('core.diag.tiles'), tr('core.diag.tiles.v', s.loaded, s.total, s.loading, s.failed)));
      if (ok.length) {
        const med = k => { const v = ok.map(l => l[k]).filter(Number.isFinite).sort((a, b) => a - b); return v.length ? v[v.length >> 1] + ' / ' + v[v.length - 1] : '?'; };
        out.push(L(tr('core.diag.times'), tr('core.diag.times.v', nb(ok[0].at / 1000, 1), nb(ok[ok.length - 1].at / 1000, 1), med('totalMs'), med('downloadMs'), med('parseMs'))));
      }
      if ((s.failedFiles || []).length) out.push(L(tr('core.diag.failed'), s.failedFiles.slice(0, 5).join(', ') + (s.failedFiles.length > 5 ? ' …' : '')));
    } catch (_) {}
  }
  if ((x.lines || []).length) { out.push('', tr('core.diag.state')); for (const l of x.lines) out.push('  ' + l); }
  out.push('', tr('core.diag.errors', DIAG.errs.length));
  if (DIAG.errs.length) for (const e of DIAG.errs) out.push('  ' + e); else out.push('  ' + tr('core.diag.noerror'));
  return DIAG.mask(out.join('\n'));
}
// la lettre imprimée par la touche (minuscule) : M, comme toute touche dont la place change d'une disposition à l'autre, se reconnaît à cette lettre et non au code physique
const keyChar = e => (typeof e.key === 'string' && e.key.length === 1 ? e.key.toLowerCase() : '');
function parseIgnore(s) { return String(s || '').toLowerCase().split(/[,;]+/).map(x => x.trim()).filter(Boolean); }

function describeObject(o, size) {
  const sz = size ? new THREE.Vector3().fromArray(size) : new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());
  const parents = []; for (let q = o.parent; q; q = q.parent) if (q.name) parents.push(q.name);
  const mats = (Array.isArray(o.material) ? o.material : [o.material]).map(m => m && m.name).filter(Boolean);
  const token = o.name || parents[0] || mats[0] || '';
  // objet racine = plus haut ancetre nomme (OAR : le prim racine du linkset, donc le nom du batiment) ; les enveloppes techniques (modele, tuiles) ne comptent pas
  // nom d'origine du fichier (userData.name) : le chargeur remplace les espaces par _ et ajoute _N aux doublons
  let building = '', rootNode = null; for (let q = o; q; q = q.parent) if (q.name && !(q.userData && q.userData.wrapper)) { building = (q.userData && q.userData.name) || q.name; rootNode = q; }
  return {
    name: token, mesh: o.name || '', building, isRoot: rootNode === o, parents, materials: mats, token, size: sz.toArray(),
    text: (building && rootNode !== o ? tr('core.pick.building', building) + '\n' : '') + tr('core.pick.mesh', o.name || tr('core.pick.noname')) + '\n' + tr('core.pick.parents', parents.slice(0, 3).join(' › ') || tr('core.pick.none')) + '\n' + tr('core.pick.material', mats.join(', ') || tr('core.pick.noname')) + '\n' + tr('core.pick.size', sz.toArray().map(v => v.toFixed(2)).join(' × '))
  };
}

// description d'un clic : nom de l'élément + point touché (x, y, z, 2 décimales)
// partie d'un mesh fusionne (mergeStatic) qui contient le triangle faceIndex : recherche dichotomique dans la table des plages
function mergedPart(o, faceIndex) {
  const t = o && o.userData && o.userData.mergedParts;
  if (!t || faceIndex == null) return null;
  let lo = 0, hi = t.length - 1;
  while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (t[mid].t0 <= faceIndex) lo = mid; else hi = mid - 1; }
  return t[lo];
}
function describePick(o, point, faceIndex) {
  const part = mergedPart(o, faceIndex);
  const d = part ? describeObject(part.node, part.size) : describeObject(o);
  if (point) { d.point = point; d.text += '\n' + tr('core.pick.point', point.map(v => v.toFixed(2)).join(', ')); }
  return d;
}

// Référence d'un élément pour le champ mesh d'une zone. Nom unique dans le modèle : le nom. Nom partagé par plusieurs objets
// (OAR : des dizaines de prims s'appellent pareil) : « nom#index », index = rang de l'objet parmi les objets de ce nom dans l'ordre
// de parcours (pré-ordre, enfants dans l'ordre du fichier). glb2html.py applique la même règle (resolve_mesh_ref).
function nodesNamed(root, name) { const out = []; root.traverse(o => { if (o.name === name) out.push(o); }); return out; }
function meshRefOf(root, o) {
  const same = nodesNamed(root, o.name);
  return same.length > 1 ? o.name + '#' + same.indexOf(o) : o.name;
}
// objets désignés par une référence : le nom exact d'abord (zones anciennes), sinon « base#index »
function resolveMeshRef(root, ref) {
  if (!root || !ref) return [];
  const exact = nodesNamed(root, ref);
  if (exact.length) return exact;
  const m = /^(.*)#(\d+)$/.exec(ref);
  if (!m) return [];
  const o = nodesNamed(root, m[1])[Number(m[2])];
  return o ? [o] : [];
}

function isIgnoredMesh(o, tokens) {
  if (!tokens.length) return false;
  for (let p = o; p; p = p.parent) if (nameHas(p.name, tokens)) return true;
  const mats = Array.isArray(o.material) ? o.material : [o.material];
  return mats.length > 0 && mats.every(m => !m || nameHas(m.name, tokens));
}

// 1.15.241 : partie fantome d'OpenSim (drapeau Phantom ; oar2glb pose extras.phantom sur le noeud de chaque partie de l'objet : true ou false). Le noeud le plus
// proche qui porte la clef decide, ancetres compris : une partie solide sous une racine fantome reste solide. Une partie fantome ne collisionne pas : on la traverse.
function isPhantomNode(o) {
  for (let p = o; p; p = p.parent) if (p.userData && typeof p.userData.phantom === 'boolean') return p.userData.phantom;
  return false;
}

function isFoliageName(n) {
  n = (n || '').toLowerCase();
  return !TRUNK_KEYS.some(k => n.includes(k)) && FOLIAGE_KEYS.some(k => n.includes(k));
}

// 1.15.262 : choix du createur ou d'un visiteur (Rendre fantome / Rendre solide) : le noeud le plus proche qui en porte un decide. 'solid' passe avant tout ce
// qui rend traversable : drapeau Phantom de l'OAR, matiere au nom de feuillage, noms de walkIgnore
function forceState(o) { for (let p = o; p; p = p.parent) if (p.userData) { if (p.userData.ghost === true) return 'ghost'; if (p.userData.solid === true) return 'solid'; } return ''; }
const skipMatName = (m, tokens) => !m || isFoliageName(m.name) || nameHas(m.name, tokens);
// 1.16.34 : plan d'eau pose en objet (lac, etang) : partie nommee « water », « lake », « eau »..., transparente, a plat (1,5 m au plus) et d'au moins 3 m de cote. On le traverse comme la mer (sauf Rendre
// solide), et les bateaux y flottent. Avant, l'avatar marchait dessus et un sous-marin s'y croyait a terre
const EAU_NOM = /^(water|lake|pond|river|sea|ocean|eau|lac|etang|étang|riviere|rivière|mer)([ _-]?(surface|plane|mesh))?[ _#.\d-]*$/i, EAU_BOX = new THREE.Box3();
function isWaterMesh(o) {
  if (!o.isMesh || !o.geometry || ![o, o.parent].some(p => p && (EAU_NOM.test((p.userData && p.userData.name) || '') || EAU_NOM.test(p.name || '')))) return false;
  if (!(Array.isArray(o.material) ? o.material : [o.material]).every(m => m && (m.transparent || m.opacity < 1))) return false;
  if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
  const b = EAU_BOX.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); return b.max.y - b.min.y <= 1.5 && Math.min(b.max.x - b.min.x, b.max.z - b.min.z) >= 3;
}
// vrai si ce mesh n'entre pas du tout dans la grille : on le traverse
function meshCrossable(o, tokens) {
  const f = forceState(o); if (f) return f === 'ghost';
  for (let p = o; p; p = p.parent) if (p.userData && p.userData.porte === true) return p.userData.porteC !== true && isPhantomNode(o);   // 1.15.272 : porte qui s'ouvre : solide meme si elle s'appelle « door » ou « porte » (walkIgnore)
  for (let p = o; p; p = p.parent) if (p.userData && p.userData.kfmLoin === true) return true;   // 1.15.269 : objet qui se deplace (mouvement programme) : pas de mur a sa place de depart
  if (tokens.length) for (let p = o; p; p = p.parent) if (nameHas(p.name, tokens)) return true;
  if (isWaterMesh(o)) return true;   // 1.16.34
  return isPhantomNode(o) || (Array.isArray(o.material) ? o.material : [o.material]).every(m => skipMatName(m, tokens));
}

// Grille XZ de triangles (monde) pour sol et murs : exclut le feuillage.
// Générateur : rend la main toutes les quelques milliers de triangles (mode tuiles : construction par tranches, sans figer l'image) ;
// buildCollisionGrid l'exécute d'une traite (promenade ordinaire, résultat identique).
function buildCollisionGrid(root, cell = 3, tokens = []) {
  const it = collisionGridSteps(root, cell, tokens);
  let r; do { r = it.next(); } while (!r.done);
  return r.value;
}
function* collisionGridSteps(root, cell = 3, tokens = []) {
  let work = 0;
  const meshes = []; let total = 0;
  root.traverseVisible(o => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || !o.geometry || !o.geometry.attributes.position) return;
    for (let p = o; p && p !== root; p = p.parent) if (p.userData && p.userData.kfmLoin !== undefined) return;   // 1.15.270 : objet a mouvement programme : grille a part, a sa pose du moment (kfmGrid)
    if (meshCrossable(o, tokens)) return;   // 1.15.184 : rendu fantome ; 1.15.241 : partie fantome de l'OAR ; feuillage ; walkIgnore ; 1.15.262 : sauf solide de force
    let force = forceState(o) === 'solid'; for (let p = o; p && !force; p = p.parent) if (p.userData && p.userData.porte === true) force = true;   // 1.15.272
    const g = o.geometry, cnt = Math.floor((g.index ? g.index.count : g.attributes.position.count) / 3);
    const isArr = Array.isArray(o.material), mats = isArr ? o.material : [o.material];
    const skipMat = m => !force && skipMatName(m, tokens);
    let ranges;
    if (isArr && g.groups.length) {
      ranges = [];
      for (const gr of g.groups) {
        const m = mats[gr.materialIndex];
        if (skipMat(m)) continue;
        const s = Math.floor(gr.start / 3), e = Math.min(Math.floor((gr.start + gr.count) / 3), cnt);
        if (e > s) ranges.push([s, e]);
      }
    } else ranges = [[0, cnt]];
    for (const r of ranges) total += r[1] - r[0];
    meshes.push({ o, g, ranges });
  });
  const T = new Float32Array(total * 9); let t = 0;
  const v = new THREE.Vector3();
  for (const { o, g, ranges } of meshes) {
    o.updateWorldMatrix(true, false);
    const M = o.matrixWorld, p = g.attributes.position, ix = g.index;
    for (const [s, e] of ranges) for (let i = s; i < e; i++, t++) {
      if ((++work & 4095) === 0) yield;
      for (let k = 0; k < 3; k++) {
        v.fromBufferAttribute(p, ix ? ix.getX(i * 3 + k) : i * 3 + k).applyMatrix4(M);
        T[t * 9 + k * 3] = v.x; T[t * 9 + k * 3 + 1] = v.y; T[t * 9 + k * 3 + 2] = v.z;
      }
    }
  }
  const cells = new Map(), big = [];
  const key = (ix, iz) => (ix + 32768) * 65536 + (iz + 32768);
  for (let i = 0; i < total; i++) {
    if ((++work & 2047) === 0) yield;
    const b = i * 9;
    const minX = Math.min(T[b], T[b + 3], T[b + 6]), maxX = Math.max(T[b], T[b + 3], T[b + 6]);
    const minZ = Math.min(T[b + 2], T[b + 5], T[b + 8]), maxZ = Math.max(T[b + 2], T[b + 5], T[b + 8]);
    if (!(maxX - minX < 1e7) || !(maxZ - minZ < 1e7)) continue;
    const x0 = Math.floor(minX / cell), x1 = Math.floor(maxX / cell), z0 = Math.floor(minZ / cell), z1 = Math.floor(maxZ / cell);
    if ((x1 - x0 + 1) * (z1 - z0 + 1) > 400) { big.push(i); continue; }
    for (let ix = x0; ix <= x1; ix++) for (let iz = z0; iz <= z1; iz++) {
      const k = key(ix, iz); let a = cells.get(k);
      if (!a) { a = []; cells.set(k, a); }
      a.push(i);
    }
  }
  // hauteur du sol la plus haute <= y0 en (x,z), sinon null
  function ground(x, z, y0) {
    let best = -Infinity;
    const test = i => {
      const b = i * 9;
      const ax = T[b], ay = T[b + 1], az = T[b + 2], bx = T[b + 3], by = T[b + 4], bz = T[b + 5], cx = T[b + 6], cy = T[b + 7], cz = T[b + 8];
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(d) < 1e-9) return;
      const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d;
      const l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d;
      const l3 = 1 - l1 - l2;
      if (l1 < -1e-6 || l2 < -1e-6 || l3 < -1e-6) return;
      const y = l1 * ay + l2 * by + l3 * cy;
      if (y <= y0 + 1e-4 && y > best) best = y;
    };
    const list = cells.get(key(Math.floor(x / cell), Math.floor(z / cell)));
    if (list) for (let i = 0; i < list.length; i++) test(list[i]);
    for (let i = 0; i < big.length; i++) test(big[i]);
    return best === -Infinity ? null : best;
  }
  // premier mur franchi par le rayon horizontal (dx,dz unitaire) sur dist : {t,nx,nz} ou null
  function wall(x, y, z, dx, dz, dist) {
    const ex = x + dx * dist, ez = z + dz * dist;
    const x0 = Math.floor(Math.min(x, ex) / cell), x1 = Math.floor(Math.max(x, ex) / cell);
    const z0 = Math.floor(Math.min(z, ez) / cell), z1 = Math.floor(Math.max(z, ez) / cell);
    let bestT = Infinity, bn = null;
    const test = i => {
      const b = i * 9;
      const ax = T[b], ay = T[b + 1], az = T[b + 2];
      const e1x = T[b + 3] - ax, e1y = T[b + 4] - ay, e1z = T[b + 5] - az;
      const e2x = T[b + 6] - ax, e2y = T[b + 7] - ay, e2z = T[b + 8] - az;
      const nx = e1y * e2z - e1z * e2y, ny = e1z * e2x - e1x * e2z, nz = e1x * e2y - e1y * e2x;
      const nl = Math.hypot(nx, ny, nz);
      if (nl < 1e-12 || Math.hypot(nx, nz) / nl < 0.3) return; // sols / pentes douces : pas des murs
      // Möller–Trumbore, direction (dx,0,dz)
      const px = -dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y;
      const det = e1x * px + e1y * py + e1z * pz;
      if (Math.abs(det) < 1e-9) return;
      const inv = 1 / det, tx = x - ax, ty = y - ay, tz = z - az;
      const u = (tx * px + ty * py + tz * pz) * inv;
      if (u < 0 || u > 1) return;
      const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x;
      const w = (dx * qx + dz * qz) * inv;
      if (w < 0 || u + w > 1) return;
      const tt = (e2x * qx + e2y * qy + e2z * qz) * inv;
      if (tt >= 0 && tt <= dist && tt < bestT) { bestT = tt; bn = { t: tt, nx, nz }; }
    };
    for (let ix = x0; ix <= x1; ix++) for (let iz = z0; iz <= z1; iz++) {
      const list = cells.get(key(ix, iz));
      if (list) for (let i = 0; i < list.length; i++) test(list[i]);
    }
    for (let i = 0; i < big.length; i++) test(big[i]);
    return bn;
  }
  return { count: total, ground, wall };
}

const SEA_VERT = `
uniform float uTime, uAmp, uHoleRadius, uHoleFade;
uniform vec2 uHoleCenter;
varying float vWave;
void main(){
  vec3 pos = position;
  float edge = smoothstep(uHoleRadius - uHoleFade, uHoleRadius + uHoleFade, length(pos.xy - uHoleCenter));
  float w1 = sin(pos.x * 0.03 + uTime) * 0.8;
  float w2 = cos(pos.y * 0.025 + uTime * 0.7) * 0.6;
  float w3 = sin(pos.x * 0.012 + pos.y * 0.012 + uTime * 0.5) * 0.35;
  float wave = ((w1 + w2) * uAmp + w3 * uAmp * 0.6) * edge;
  pos.z += wave;
  vWave = wave;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
}`;
const SEA_FRAG = `
uniform vec3 uColor;
varying float vWave;
void main(){
  gl_FragColor = vec4(uColor + vWave * 0.03, 1.0);
  #include <colorspace_fragment>
}`;

function disposeObject(root) {
  root.traverse(o => {
    if (o.geometry) o.geometry.dispose();
    if (!o.material) return;
    for (const m of (Array.isArray(o.material) ? o.material : [o.material])) {
      if (!m) continue;
      for (const k in m) { const v = m[k]; if (v && v.isTexture) v.dispose(); }
      m.dispose();
    }
  });
}

// v43 : valeurs du repère des zones en anglais (dot, range, none) ; les anciennes (discret, portee, aucun) restent lues
const ZM_OLD = { discret: 'dot', portee: 'range', aucun: 'none' };
const zmNorm = v => ZM_OLD[v] || v;
// WebGL indisponible (acceleration materielle coupee : les navigateurs recents ne se replient plus sur le rendu logiciel) : un message clair a la place de « Chargement… »
function webglMissing(host) {
  const text = tr('core.webgl.missing'), m = document.getElementById('msg');
  if (m) { m.removeAttribute('data-i18n'); m.style.cssText += ';white-space:pre-line;text-align:center;padding:2em;pointer-events:auto'; m.textContent = text; return; }
  const d = document.createElement('div');
  d.style.cssText = 'position:fixed;inset:0;display:grid;place-items:center;z-index:99;background:#fff;color:#000;padding:2em;text-align:center;white-space:pre-line;font:15px/1.5 sans-serif';
  d.textContent = text; (host && host.parentNode || document.body).appendChild(d);
}
function createViewer(container, cfg0, loader) {
  const cfg = Object.assign({}, cfg0);
  if (cfg.zoneMarker) cfg.zoneMarker = zmNorm(cfg.zoneMarker);
  let onJump = null;   // 1.15.295 : appele avant un saut de l'avatar dans la region, avec l'endroit quitte (« Revenir », lieux visites)
  const jumpFrom = (p, yaw) => { if (onJump) { try { onJump(p, yaw); } catch (e) { console.warn('[lieux]', e); } } };
  let onMur = null, onMouse = null, onView = null, onFly = null, onCfg = null, onWalk = null, onPick = null, onPresence = null, onChat = null, onHistory = null, onBlink = null, onBlinkEnd = null, onPeer = null, onPeerClick = null, onDM = null, onDMErr = null, onName = null, spectateOn = false, pickOrbit = false, walking = false, linkLock = false;
  const W = { pos: new THREE.Vector3(), spawn: new THREE.Vector3(), vy: 0, grounded: true, yaw: 0, pitch: 0, keys: new Set(), jumpReq: false, drag: false, mouseFree: false, saved: null, grid: null,
    fly: false, flyFloor: undefined, view: 'fps', cam: new THREE.Vector3(), cyaw: 0, cpitch: 0,
    tyaw: 0, tpitch: 0,   // v35 : caméra à la troisième personne (orbite propre) ; W.yaw reste l'orientation de l'avatar
    run: new Set(), tap: {}, upT: 0, moved: false, preciseCtrl: false,   // 1.15.126 : Ctrl tenu
    tdist: (() => { let d = 4; try { const v = parseFloat(localStorage.getItem('glb2html_tpsDist')); if (v >= 1 && v <= 30) d = v; } catch (_) {} return d; })() };   // v35 : distance de la caméra à la troisième personne (1 à 30 m, mémorisée)
  let home = null;   // v33 : point de retour { pos, yaw, forF } (arrivée « default » ou cible de départ)
  let model = null, modelRot = 0, fit = 1, sea = null, seaMat = null, dirty = true, foliageMats = [];
  let seaCx = 0, seaCz = 0;   // centre de la mer : l'origine, ou le centre de la région en mode tuiles
  // v1.9.15 : hauteur de la mer dans le repère de la région (cfg.seaM, en m : curseur de Réglages). cfg.seaY est dans le repère APRÈS recentrage :
  // setModel décale le modèle pour que la moyenne des origines de meshes soit à y = 15, ce qui dépend du modèle ; en mode tuiles il n'y a aucun
  // recentrage (décalage 0). seaShift() = ce décalage vertical ; seaYNow() = hauteur de la mer dans la scène.
  let modelShiftY = 0;
  const seaShift = () => modelShiftY;
  const seaYNow = () => (Number.isFinite(cfg.seaM) ? cfg.seaM + seaShift() : cfg.seaY);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(cfg.skyColor);
  scene.fog = new THREE.Fog(cfg.skyColor, 1500, 4500);
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 5000);
  camera.position.set(0, 22, 45);

  let renderer;
  try { renderer = new THREE.WebGLRenderer({ antialias: cfg.antialias !== false, powerPreference: 'high-performance' }); } catch (e) { webglMissing(container); throw e; }   // v42 : anticrénelage fixé à la création du contexte (rendu léger : pris au chargement)
  // 1.16.1 : les vraies transparences (vitres, voiles, eau) sont dessinees de la plus loin a la plus proche ; avant, dans l'ordre du fichier : un objet de l'interieur passait devant la vitre.
  // Les objets opaques gardent l'ordre de la scene, sans tri (leur profondeur suffit)
  renderer.sortObjects = true; renderer.setOpaqueSort(() => 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.shadowMap.enabled = false;
  container.appendChild(renderer.domElement);
  if (!Number.isFinite(cfg.metalEnv)) cfg.metalEnv = 0;      // 1.10.7 : reflets metalliques, en % (voir metalApply) ; 1.10.10 : 0 par defaut, la page PROPOSE de les activer quand la region a des metaux

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.fromArray(cfg.target);
  controls.enableDamping = true;
  controls.dampingFactor = 0.1;
  controls.minDistance = 1;
  controls.maxDistance = 2000;
  const BASE = { far: camera.far, fogNear: scene.fog.near, fogFar: scene.fog.far, maxDist: controls.maxDistance };   // rétablis par closeTiles()
  controls.maxPolarAngle = Math.PI / 2.05;
  controls.addEventListener('change', () => { dirty = true; });

  const ambL = new THREE.AmbientLight(0xffffff, 1.2); scene.add(ambL);
  const sun = new THREE.DirectionalLight(0xffffff, 1.8); sun.position.set(120, 200, 80); scene.add(sun);
  const sun2 = new THREE.DirectionalLight(0xffffff, 0.7); sun2.position.set(-80, 100, -120); scene.add(sun2);
  const hemi = new THREE.HemisphereLight(cfg.skyColor, 0xffe8b0, 0.8); scene.add(hemi);
  // 1.15.8 : cfg.ambient (0 a 1, defaut 1) multiplie l'eclairage de base (ambiante, deux soleils, hemispherique) : une region plus sombre fait ressortir les projecteurs (zones light)
  // 1.15.87 : nuit : eclairage de base x NIGHT_K, ciel, brouillard et hemispherique en NIGHT_SKY ; nuit = choix du visiteur (cfg.night : case Nuit de Reglages, defaut du createur night du config.json)
  // ou nuit imposee a tous par le createur ou le DJ (NIGHT_ID dans LIGHT.off, message light, cle du salon ou DJ ; le jour est rendu au choix de chacun avec on)
  const NIGHT_K = 0.15, NIGHT_SKY = 0x0b1430, NIGHT_ID = '@jour';
  const nightOn = () => cfg.night === true || LIGHT.off.has(NIGHT_ID);
  function ambientApply() {
    const k = Number(cfg.ambient), n = nightOn(), f = (Number.isFinite(k) ? Math.min(1, Math.max(0, k)) : 1) * (n ? NIGHT_K : 1), sky = n ? NIGHT_SKY : cfg.skyColor;
    ambL.intensity = 1.2 * f; sun.intensity = 1.8 * f; sun2.intensity = 0.7 * f; hemi.intensity = 0.8 * f;
    scene.background.set(sky); scene.fog.color.set(sky); hemi.color.set(sky); dirty = true;
  }

  function resize() {
    const w = container.clientWidth || innerWidth, h = container.clientHeight || innerHeight;
    const ps = Number(cfg.pixelScale), k = ps > 0 ? Math.min(1, Math.max(0.25, ps)) : 1;   // v42 : résolution du rendu (rendu léger) ; le navigateur agrandit l'image
    renderer.setPixelRatio((cfg.retina ? Math.min(Math.max(window.devicePixelRatio || 1, 2), 3) : 1) * k);
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    dirty = true;
  }
  new ResizeObserver(resize).observe(container);
  resize();

  function buildSea() {
    if (sea) { scene.remove(sea); sea.geometry.dispose(); seaMat.dispose(); sea = null; seaMat = null; }
    if (cfg.sea) {
      const seg = cfg.anim ? cfg.seaSegments : 1;
      const geo = new THREE.PlaneGeometry(cfg.seaSize, cfg.seaSize, seg, seg);
      if (cfg.anim) {
        seaMat = new THREE.ShaderMaterial({
          uniforms: {
            uTime: { value: 0 }, uAmp: { value: cfg.wave },
            uHoleRadius: { value: cfg.hole }, uHoleFade: { value: cfg.holeFade },
            uHoleCenter: { value: new THREE.Vector2(cfg.holeX, -cfg.holeZ) },
            uColor: { value: new THREE.Color(cfg.seaColor) }
          },
          vertexShader: SEA_VERT, fragmentShader: SEA_FRAG, side: THREE.FrontSide
        });
      } else {
        seaMat = new THREE.MeshStandardMaterial({ color: cfg.seaColor, roughness: 0.6, metalness: 0.1, side: THREE.DoubleSide });
      }
      seaMat.fog = false;
      // 1.15.298 : la mer reste a sa vraie hauteur. Avant (-2, -2) elle etait tiree vers la camera, d'autant plus que la vue est loin et rasante : rayures bleues sur le sol, puis sol
      // noye, meme 1,5 m plus haut qu'elle (region Houses). Un cheveu en arriere : un sol exactement a la hauteur de la mer passe devant, sans scintiller
      seaMat.polygonOffset = true; seaMat.polygonOffsetFactor = 0; seaMat.polygonOffsetUnits = 4;
      sea = new THREE.Mesh(geo, seaMat);
      sea.rotation.x = -Math.PI / 2;
      sea.position.set(seaCx, seaYNow(), seaCz);
      sea.frustumCulled = false;
      sea.renderOrder = -10;
      sea.userData.isSea = true;
      scene.add(sea);
    }
    dirty = true;
  }
  buildSea();

  // option solidMaterials : materiaux rendus opaques. Un materiau glTF en BLEND ne remplit pas le tampon de profondeur (GLTFLoader : depthWrite = false) :
  // les objets transparents derriere lui sont dessines par-dessus (on voit a travers un mur). « abc » : tout nom qui contient abc ; « =nom » : nom exact.
  function solidApply(m, tokens) {
    const n = (m.name || '').toLowerCase();
    const on = !!n && tokens.some(k => (k[0] === '=' ? n === k.slice(1) : n.includes(k)));
    if (on) {
      if (!m.userData.solidOrig) m.userData.solidOrig = { t: m.transparent, d: m.depthWrite, a: m.alphaTest };
      m.transparent = false; m.depthWrite = true; m.alphaTest = 0.5; m.needsUpdate = true;
    } else if (m.userData.solidOrig) {
      const o = m.userData.solidOrig; m.transparent = o.t; m.depthWrite = o.d; m.alphaTest = o.a; delete m.userData.solidOrig; m.needsUpdate = true;
    }
  }

  // 1.16.1 : OpenSim (et convoar) marque BLEND tout ce dont l'image a un canal alpha, meme un mur plein ou un feuillage decoupe. Un materiau BLEND n'ecrit pas sa profondeur : ce qui est derriere
  // lui et transparent aussi se dessine par-dessus (branches du fond devant les arbres, meubles devant les vitres). L'image dit ce qu'il en est :
  // 'plein' : aucun trou ; 'decoupe' : de vrais trous aux bords francs (feuillage, grille, frange) ; 'mixte' : du plein avec des parties vitrees (porte a carreaux) ;
  // 'verre' : le reste (vitre, voile, fumee, ombre floue, halo), laisse tel quel. Lecture au plus proche en 128 x 128 : une reduction adoucie rendrait flous les bords francs
  const ALPHA_N = 128, alphaKinds = new WeakMap();
  let alphaCtx = null;
  function alphaKind(im) {
    if (!im || !(im.width || im.videoWidth)) return 'verre';
    let k = alphaKinds.get(im);
    if (k) return k;
    k = 'verre';
    try {
      const N = ALPHA_N;
      if (!alphaCtx) { const c = document.createElement('canvas'); c.width = c.height = N; alphaCtx = c.getContext('2d', { willReadFrequently: true }); alphaCtx.imageSmoothingEnabled = false; }
      alphaCtx.clearRect(0, 0, N, N); alphaCtx.drawImage(im, 0, 0, N, N);
      const d = alphaCtx.getImageData(0, 0, N, N).data, A = (x, y) => d[(y * N + x) * 4 + 3], n = N * N;
      let vide = 0, plein = 0, fort = 0, net = 0, mi = 0, pas = 0;
      for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
        const a = A(x, y);
        if (a < 32) vide++; else { if (a >= 128) plein++; if (a >= 200) fort++; if (a >= 240) net++; }
        if (a >= 32 && a < 224) {   // bord franc ou degrade : plus grand ecart avec les quatre voisins
          mi++; pas += Math.max(x ? Math.abs(a - A(x - 1, y)) : 0, x < N - 1 ? Math.abs(a - A(x + 1, y)) : 0, y ? Math.abs(a - A(x, y - 1)) : 0, y < N - 1 ? Math.abs(a - A(x, y + 1)) : 0);
        }
      }
      const reste = Math.max(1, n - vide), franc = mi > 20 ? pas / mi : 255;
      if (net >= n * 0.995) k = 'plein';
      else if (vide >= n * 0.02 && plein >= reste * 0.5 && fort >= reste * 0.2 && franc >= 40) k = 'decoupe';
      else if (fort >= reste * 0.4 && plein >= reste * 0.9) k = 'mixte';
    } catch (e) { }   // image illisible (format comprime, autre origine) : comme avant
    alphaKinds.set(im, k);
    return k;
  }
  // une seule fois par materiau, au chargement ; userData.blendOrig garde l'etat d'origine pour les exports
  function blendApply(m, o) {
    if (!m || !m.transparent || m.opacity < 0.99 || m.userData.solidOrig || m.userData.blendOrig || m.userData.texAnim || m.alphaMap) return;
    const c = o && o.geometry && o.geometry.attributes.color; if (c && c.itemSize === 4) return;   // l'alpha est dans les sommets
    const k = m.map ? alphaKind(m.map.image) : 'plein';
    if (k === 'verre') return;
    m.userData.blendOrig = { t: m.transparent, a: m.alphaTest };
    m.depthWrite = true;
    if (k === 'mixte') m.alphaTest = 0.05;   // reste transparent, mais cache ce qui est derriere ; les trous n'ecrivent rien
    else { m.transparent = false; if (k === 'decoupe') { m.alphaTest = 0.4; m.alphaToCoverage = true; } }
    m.needsUpdate = true;
  }
  // 1.16.56 : fichier passe par Blender (export avec « Custom Properties ») : un reglage qu'il ne sait pas ranger (liste melant texte et nombre : le bruit d'une porte ou d'un moteur) revient en texte Python
  // ({'k': 'a', 't': True, 's': None}) : relu ici. Rend undefined si ce n'est pas un tel texte
  function pyLit(t) {
    let i = 0; const B = {}, blanc = () => { while (i < t.length && /\s/.test(t[i])) i++; }, faux = () => { throw B; };
    const lit = n => {
      blanc(); if (n > 12) faux(); const c = t[i];
      if (c === '{') { const o = {}; i++; for (;;) { blanc(); if (t[i] === '}') { i++; return o; } const k = lit(n + 1); blanc(); if (typeof k !== 'string' || k === '__proto__' || t[i++] !== ':') faux(); o[k] = lit(n + 1); blanc(); if (t[i] === ',') i++; else if (t[i] !== '}') faux(); } }
      if (c === '[' || c === '(') { const a = [], f = c === '[' ? ']' : ')'; i++; for (;;) { blanc(); if (t[i] === f) { i++; return a; } a.push(lit(n + 1)); blanc(); if (t[i] === ',') i++; else if (t[i] !== f) faux(); } }
      if (c === "'" || c === '"') { let s = ''; i++; for (;;) { if (i >= t.length) faux(); const d = t[i++]; if (d === c) return s; if (d !== '\\') { s += d; continue; } const e = t[i++], x = { n: '\n', r: '\r', t: '\t', x: 2, u: 4, U: 8 }[e]; if (typeof x === 'number') { const h = t.slice(i, i + x); if (!/^[0-9a-fA-F]+$/.test(h) || h.length !== x) faux(); s += String.fromCodePoint(parseInt(h, 16)); i += x; } else s += x || e; } }
      const m = /^(?:-?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?|True|False|None|true|false|null)/.exec(t.slice(i, i + 40)); if (!m) faux(); i += m[0].length; const w = m[0].toLowerCase(); return w === 'true' ? true : w === 'false' ? false : w === 'none' || w === 'null' ? null : Number(w);
    };
    try { const r = lit(0); blanc(); return i === t.length && r && typeof r === 'object' ? r : undefined; } catch (e) { return undefined; }
  }
  const EXTRAS = ['oarDoor', 'door', 'vehicle', 'pilote', 'danse', 'particles', 'particleTextures', 'sits', 'kfm', 'depuis', 'flexi', 'spin', 'texts', 'texAnim', 'box'];
  function extrasLire(root) {
    const lire = u => { if (u) for (const k of EXTRAS) if (typeof u[k] === 'string' && /^\s*[[{]/.test(u[k])) { const v = pyLit(u[k]); if (v !== undefined) u[k] = v; } };
    root.traverse(o => { lire(o.userData); if (o.isMesh) for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m) lire(m.userData); });
  }
  function blendFix(root) { root.traverse(o => { if (o.isMesh && o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) { blendApply(m, o); metalApply(m); } }); }   // 1.17.4 : reflets metalliques aussi, pour un objet importe ou un modele pose : sans eux un metal est noir

  // 1.15.23 : plusieurs primitives peuvent partager un seul tableau de sommets (meme accessor POSITION, cas de convoar : tout un objet lie sur un tableau),
  // chacune n'en indexant qu'une partie. GLTFLoader leur donne a toutes la boîte et la sphere du tableau entier (min / max de l'accessor) : Box3.setFromObject,
  // la prise et la conduite d'objet, la taille au clic, la fusion et le masquage hors champ voyaient chaque piece aussi grande que tout le tableau.
  // Boite et sphere recalculees sur les seuls sommets indexes, une fois par geometrie, au chargement.
  function fixSharedBounds(root) {
    const use = new Map();
    root.traverse(o => { const g = o.isMesh && o.geometry; if (g && g.index && g.attributes.position) { const p = g.attributes.position; if (!use.has(p)) use.set(p, new Set()); use.get(p).add(g); } });
    const v = new THREE.Vector3(); let n = 0;
    for (const gs of use.values()) {
      if (gs.size < 2) continue;
      for (const g of gs) {
        const p = g.attributes.position, ix = g.index, b = new THREE.Box3();
        for (let i = 0; i < ix.count; i++) b.expandByPoint(v.fromBufferAttribute(p, ix.getX(i)));
        if (b.isEmpty()) continue;
        g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); n++;
      }
    }
    return n;
  }

  function fixMaterials(root, append) {
    if (!append) foliageMats = [];
    const solidTok = parseIgnore(cfg.solidMaterials);
    root.traverse(o => {
      if (!o.isMesh || !o.material) return;
      let foliageMesh = false;
      for (const m of (Array.isArray(o.material) ? o.material : [o.material])) {
        if (!m) continue;
        const n = (m.name || '').toLowerCase();
        const trunk = TRUNK_KEYS.some(k => n.includes(k));
        const foliage = !trunk && FOLIAGE_KEYS.some(k => n.includes(k));
        if (m.map) m.map.colorSpace = THREE.SRGBColorSpace;
        if (m.emissiveMap) m.emissiveMap.colorSpace = THREE.SRGBColorSpace;
        if (foliage) {
          foliageMesh = true;
          foliageMats.push(m);
          m.transparent = false; m.depthWrite = true; m.side = THREE.DoubleSide;
          m.alphaTest = cfg.foliageCutout; m.alphaToCoverage = true; m.fog = false;
        } else {
          if (trunk) m.side = THREE.FrontSide;
          solidApply(m, solidTok); blendApply(m, o);
          if (m.emissive && !m.emissiveMap && m.emissive.getHex() !== 0 && (trunk || !(n.includes('light') || n.includes('emit')))) {
            m.emissive.setHex(0); m.emissiveIntensity = 0;
          }
        }
        if (m.isMeshStandardMaterial && !m.roughness) m.roughness = 0.75;
        metalApply(m);
        m.needsUpdate = true;
        if (m.userData && m.userData.texAnim) texAnimAdd(o, m);   // 1.15.223
      }
      o.castShadow = o.receiveShadow = false;
      o.renderOrder = foliageMesh ? 2 : 0;
    });
  }

  // 1.10.7 : reflets metalliques. Un materiau metallique (metalness 1) ne recoit pas la lumiere d'ambiance : il ne reflete que son environnement, et la scene n'en a pas.
  // Mesure (Chromium, three 0.160.0, memes lumieres que la page) : une sphere grise metallique de rugosite 0,7 donne 52 sur 255, la meme non metallique 114.
  // Un petit decor (ciel, horizon clair, sol chaud, un point lumineux) est filtre une fois (PMREM) et donne aux SEULS materiaux metalliques : le reste ne change pas.
  // cfg.metalEnv : intensite en % (0 = aucun reflet, et aucun cout ; defaut). Curseur « Reflets metalliques » de Reglages ; la page propose 60 % (ESTIMATION a ajuster en regardant de vrais OAR PBR) quand elle voit des metaux (metalInfo).
  // Mesure du cout : sur une surface metallique l'image coute environ 3 fois plus sous SwiftShader (9 puis 25 ms a 1440 x 900).
  // Mesure du curseur : metal gris de rugosite 0,7 vu de dessus, 52 sur 255 sans reflet, 107 a 60 % ; le meme objet non metallique, 249.
  let metalEnvTex = null;
  const METAL_MIN = 0.05;
  function metalEnvMap() {
    if (metalEnvTex) return metalEnvTex;
    const sc = new THREE.Scene(), geo = new THREE.SphereGeometry(50, 32, 16), pos = geo.attributes.position, col = [];
    const top = new THREE.Color(0x9fc5ff), hor = new THREE.Color(0xffffff), bot = new THREE.Color(0x8a7a60), c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) { const y = pos.getY(i) / 50; c.copy(hor); c.lerp(y >= 0 ? top : bot, Math.pow(Math.abs(y), y >= 0 ? 0.6 : 0.5)); col.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const dome = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })); sc.add(dome);
    const sun = new THREE.Mesh(new THREE.CircleGeometry(9, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(8, 7.6, 7), side: THREE.DoubleSide }));   // sans point lumineux, un metal brillant ressemble a une bille grise
    sun.position.set(30, 40, 20); sun.lookAt(0, 0, 0); sc.add(sun);
    const pm = new THREE.PMREMGenerator(renderer);
    metalEnvTex = pm.fromScene(sc, 0.02).texture; pm.dispose();
    geo.dispose(); dome.material.dispose(); sun.geometry.dispose(); sun.material.dispose();
    return metalEnvTex;
  }
  function metalInfo() {      // 1.10.8 : pour le diagnostic : reglage, materiaux metalliques charges, dont ceux qui ont l'environnement ; 1.10.14 : sans la mer (materiau de la page, metalness 0,1 quand elle n'est pas animee)
    const seen = new Set(); let metal = 0, env = 0;
    scene.traverse(o => { if (o.isMesh && o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m && m.isMeshStandardMaterial && m !== seaMat && !seen.has(m)) { seen.add(m); if (m.metalness > METAL_MIN) { metal++; if (metalEnvTex && m.envMap === metalEnvTex) env++; } } });
    return { pct: Number(cfg.metalEnv) || 0, metal, total: seen.size, env };
  }
  function metalApply(m) {
    if (!m || !m.isMeshStandardMaterial || (m.userData && m.userData.guide)) return;   // 1.17.5 : la boule d'Orbia garde ses reflets, quel que soit le reglage
    const k = Math.min(200, Math.max(0, Number(cfg.metalEnv) || 0)) / 100;
    const want = k > 0 && m.metalness > METAL_MIN;
    if (want) { const t = metalEnvMap(); if (m.envMap !== t) { m.envMap = t; m.needsUpdate = true; } m.envMapIntensity = k; }
    else if (metalEnvTex && m.envMap === metalEnvTex) { m.envMap = null; m.needsUpdate = true; }
  }

  function frame(camDir = cfg.camDir, target = cfg.target, zoom = cfg.zoom) {
    const dir = new THREE.Vector3().fromArray(camDir).normalize();
    controls.target.fromArray(target);
    camera.position.copy(controls.target).addScaledVector(dir, fit * zoom);
    controls.update();
    dirty = true;
  }

  // ---- fusion des parties opaques qui partagent un materiau (cfg.mergeStatic) : beaucoup moins d'appels de dessin (un par mesh), meme image.
  // Chaque mesh d'origine reste dans le graphe (nom, parents, enfants), avec une geometrie vide et sur la couche 30 (jamais rendue : visible=false cacherait
  // aussi ses enfants, ce qui arrive avec le prim racine d'un linkset) ; sa geometrie est gardee pour pouvoir defaire la fusion a chaud. Le clic retrouve
  // l'element d'origine par la table mergedParts. Les blocs sont decoupes en cellules de MERGE_CELL metres pour garder le masquage hors champ.
  // Jamais fusionnes : transparents (BLEND), skinnes, instances, morphs, tangentes, meshes lies a une zone (champ mesh), noms de cfg.walkIgnore (collisions).
  // Inactive en mode tuiles et dans l'editeur de zones (le viewer lie les zones aux noms d'elements).
  const MERGE_CELL = 16, MERGE_LAYER = 30;
  const MERGE = { on: false, out: [], orig: [], set: new Set(), stats: null };
  // 1.15.16 : objet pris avec U (voir carryToggle) ; node = noeud place directement sous l'enveloppe du modele
  const PICK = { node: null, terr: false, x: 0, z: 0 };   // 1.15.112 : menu du clic sur un objet
  const CARRY = { node: null, rx: 0, rz: 0, dx: 0, dz: 0, dyNode: 0, yOff: 0, lastG: null, px: NaN, py: NaN, pz: NaN, pa: NaN, ang: 0, wh: 0, q0: new THREE.Quaternion(), dyFly: 0, pitch: 0, pitchT: 0, pp: NaN, prevT: 0, precise: false, free: false, follow: [], fx: 0, fy: 0, fz: 0, cyOff: 0 };   // 1.15.182 : cyOff = hauteur du centre au-dessus du pivot (orbite de la camera libre)   // 1.15.181 : free = deplacement libre (U) : centre (fx, fz) et hauteur du pivot (fy) dans le monde
  const DELETED = new Set();
  const DELETED_NODES = new Map();   // 1.15.177 : noeuds masqués repiquables à leur ancienne position
  const MONO = { orig: null, edited: false, cb: null };   /* 1.15.189 : edited = le createur a modifie la region (deplace, efface, fantome, importe) */
  function markEdited() { if (!MONO.edited) { MONO.edited = true; } try { if (MONO.cb) MONO.cb(); } catch (e) { /* bouton seulement */ } }   // 1.15.189 : GLB d'origine de la page (octets) et etat des noeuds au chargement, createur seul, pour l'export complet
  const IMPORTED = new Set(); // 1.15.139 : refs des objets importes par GLB, visite seule
  const SAVED_TILE_MODS = new Map();   // 1.15.132 : tuile -> snapshot {deleted,moved} au moment de son export, pour dire si elle est encore modifiee   // 1.15.128 : effacement temporaire, visite seule, comme U   // 1.15.126 : precis
  // 1.15.19 : conduite (touche J) : l'objet pris est « monte », l'avatar est a son centre (voir driveToggle)
  const DRIVE = { on: false, v: 0, R: 1, a0: 0, yaw0: 0, prevView: 'fps', tdist0: 4, pitch0: 0, off: 0, yprev: 0, ef: 1, eb: 1, el: 1, er: 1, top: 2, camD: 4, look: 0, fwd: 0, fly: false, vy: 0, upT: 0, flipRemain: 0, veh: null, g: 0, seat: null, sp: null, sy: 0, boat: null };
  const DRIVE_VMAX = 9, DRIVE_VREV = 3, DRIVE_ACC = 6, DRIVE_BRAKE = 10, DRIVE_FRIC = 4;   // m/s, m/s, m/s2, m/s2, m/s2 (provisoires)
  const DRIVE_VSUB = 2.5, SUB_NOM = /sub-?marine|sous-?marin/i;   // 1.16.33 : sous-marin : plongee et remontee, m/s (x2 avec Maj)
  const driveSub = () => !!(DRIVE.on && !DRIVE.fly && DRIVE.boat && DRIVE.boat.sub && DRIVE.boat.on);   // sous-marin dans l'eau
  const DRIVE_VZ = 5, DRIVE_PITCH_MAX = 0.52;   // 1.15.25 : vol objet : montee/descente 5 m/s (x2 avec Maj), tangage max 30 deg
  let onCarry = null;
  const EMPTY_GEO = new THREE.BufferGeometry(); EMPTY_GEO.setAttribute('position', new THREE.BufferAttribute(new Float32Array(0), 3));
  function readAttr(at) {
    const n = at.count, k = at.itemSize, out = new Float32Array(n * k);
    if (!at.isInterleavedBufferAttribute && at.array instanceof Float32Array && !at.normalized) { out.set(at.array.subarray(at.offset || 0, (at.offset || 0) + n * k)); return out; }
    for (let i = 0; i < n; i++) { out[i * k] = at.getX(i); if (k > 1) out[i * k + 1] = at.getY(i); if (k > 2) out[i * k + 2] = at.getZ(i); if (k > 3) out[i * k + 3] = at.getW(i); }
    return out;
  }
  function mergeBuild(root) {
    const t0 = performance.now(), tokens = parseIgnore(cfg.walkIgnore);
    root.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(root.matrixWorld).invert();
    const linked = new Set();
    for (const z of zones) if (z.mesh && z.type !== 'spawn') for (const m of findMeshes(z.mesh)) linked.add(m);
    const st = { meshes: 0, merged: 0, groups: 0, skipped: { transparent: 0, skinned: 0, linked: 0, ignored: 0, other: 0 }, ms: 0 };
    const groups = new Map(), cv = new THREE.Vector3();
    root.traverseVisible(o => {
      if (!o.isMesh) return;
      st.meshes++;
      const g = o.geometry, m = o.material;
      if (o.isSkinnedMesh || o.isInstancedMesh) { st.skipped.skinned++; return; }
      if (!g || !m || Array.isArray(m) || !g.attributes.position || !g.attributes.position.count) { st.skipped.other++; return; }
      if (m.transparent) { st.skipped.transparent++; return; }
      if (CARRY.node) { if (carryHas(o)) { st.skipped.other++; return; } }   // l'objet porte ne se fusionne pas
      if (o.userData.spinning) { st.skipped.other++; return; }   // 1.15.238 : partie d'un objet qui tourne (extras.spin)
      if (forceState(o)) { st.skipped.other++; return; }   // 1.15.262 : rendu fantome ou solide : sa collision ne suit pas celle de sa matiere
      if (isPhantomNode(o)) { st.skipped.other++; return; }   // 1.15.241 : partie fantome : jamais dans une piece fusionnee (la grille de collision la saute, la fusion la ferait entrer)
      if (linked.has(o) || o.userData.oarGlow || o.userData.oarSlide || o.userData.oarFeu) { st.skipped.linked++; return; }   // 1.15.88 : objet source d'une lumiere de l'OAR (il brille quand elle est allumee)
      if (tokens.length) for (let q = o; q; q = q.parent) if (nameHas(q.name, tokens)) { st.skipped.ignored++; return; }
      if (g.attributes.tangent || (g.morphAttributes && Object.keys(g.morphAttributes).length) || (o.userData && (o.userData.zone || o.userData.ref))) { st.skipped.other++; return; }
      const names = Object.keys(g.attributes).sort();
      if (g.attributes.normal && g.attributes.normal.itemSize !== 3) { st.skipped.other++; return; }
      if (!g.boundingBox) g.computeBoundingBox();
      g.boundingBox.getCenter(cv).applyMatrix4(o.matrixWorld);
      const cell = Math.floor(cv.x / MERGE_CELL) + ',' + Math.floor(cv.y / MERGE_CELL) + ',' + Math.floor(cv.z / MERGE_CELL);
      const key = [m.uuid, o.renderOrder, g.index ? 'i' : 'n', names.map(n => n + g.attributes[n].itemSize).join(','), cell].join('|');
      let gr = groups.get(key); if (!gr) groups.set(key, gr = { mat: m, ro: o.renderOrder, names, indexed: !!g.index, list: [] });
      gr.list.push(o);
    });
    const v = new THREE.Vector3(), nm = new THREE.Matrix3();
    let id = 0;
    // 1.15.24 : une piece indexee ne recopie que les sommets qu'elle utilise (convoar met tout un objet, voire des milliers de pieces, sur un seul tableau :
    // la fusion recopiait le tableau entier pour chaque piece et la page manquait de memoire). Tableaux de travail reutilises d'une piece a l'autre :
    // stamp (marque de la piece en cours), remap (ancien numero -> nouveau), order (sommets utilises, dans l'ordre). Chaque attribut n'est lu qu'une fois (rd).
    let stamp = new Uint32Array(0), remap = stamp, order = stamp, S = 0;
    const prep = n => { if (stamp.length < n) { stamp = new Uint32Array(n); remap = new Uint32Array(n); order = new Uint32Array(n); S = 0; } return ++S; };
    const usedVerts = g => { const ix = g.index, s = prep(g.attributes.position.count); let u = 0; for (let i = 0; i < ix.count; i++) { const q = ix.getX(i); if (stamp[q] !== s) { stamp[q] = s; u++; } } return u; };
    const attrCache = new Map(), rd = at => { let a = attrCache.get(at); if (!a) attrCache.set(at, a = readAttr(at)); return a; };
    for (const gr of groups.values()) {
      if (gr.list.length < 2) continue;
      let nv = 0, ni = 0;
      for (const o of gr.list) { const g = o.geometry; if (gr.indexed) { nv += usedVerts(g); ni += g.index.count; } else nv += g.attributes.position.count; }
      const data = {}; for (const n of gr.names) data[n] = new Float32Array(nv * gr.list[0].geometry.attributes[n].itemSize);
      const idx = gr.indexed ? (nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni)) : null;
      const parts = []; let vb = 0, ib = 0, tri = 0;
      for (const o of gr.list) {
        const g = o.geometry, ix = gr.indexed ? g.index : null;
        let cnt = g.attributes.position.count, list = null;
        if (ix) { const s = prep(cnt); let u = 0; for (let i = 0; i < ix.count; i++) { const q = ix.getX(i); if (stamp[q] !== s) { stamp[q] = s; remap[q] = u; order[u++] = q; } } cnt = u; list = order; }
        const rel = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), flip = rel.determinant() < 0;   // miroir : l'ordre des sommets s'inverse
        nm.getNormalMatrix(rel);
        const bs = g.boundingBox.clone().applyMatrix4(o.matrixWorld).getSize(new THREE.Vector3());   // meme calcul que describeObject (Box3.setFromObject)
        for (const n of gr.names) {
          const src = rd(g.attributes[n]), k = g.attributes[n].itemSize, dst = data[n];
          if (n === 'position') {
            for (let i = 0; i < cnt; i++) { const j = list ? list[i] : i; v.set(src[j * k], src[j * k + 1], src[j * k + 2]).applyMatrix4(rel); dst[(vb + i) * k] = v.x; dst[(vb + i) * k + 1] = v.y; dst[(vb + i) * k + 2] = v.z; }
          } else if (n === 'normal') {
            for (let i = 0; i < cnt; i++) { const j = list ? list[i] : i; v.set(src[j * k], src[j * k + 1], src[j * k + 2]).applyMatrix3(nm).normalize(); dst[(vb + i) * k] = v.x; dst[(vb + i) * k + 1] = v.y; dst[(vb + i) * k + 2] = v.z; }
          } else if (list) {
            for (let i = 0; i < cnt; i++) { const j = list[i]; for (let e = 0; e < k; e++) dst[(vb + i) * k + e] = src[j * k + e]; }
          } else dst.set(src, vb * k);
        }
        let nt;
        if (ix) {
          const c = ix.count; nt = c / 3;
          for (let i = 0; i < c; i += 3) {
            const a = remap[ix.getX(i)] + vb, b = remap[ix.getX(i + 1)] + vb, d = remap[ix.getX(i + 2)] + vb;
            idx[ib + i] = a; idx[ib + i + 1] = flip ? d : b; idx[ib + i + 2] = flip ? b : d;
          }
          ib += c;
        } else nt = cnt / 3;
        parts.push({ t0: tri, node: o, size: bs.toArray() });
        tri += nt; vb += cnt;
      }
      const geo = new THREE.BufferGeometry();
      for (const n of gr.names) geo.setAttribute(n, new THREE.BufferAttribute(data[n], gr.list[0].geometry.attributes[n].itemSize));
      if (idx) geo.setIndex(new THREE.BufferAttribute(idx, 1));
      const mesh = new THREE.Mesh(geo, gr.mat);
      mesh.name = 'merged_' + (id++); mesh.renderOrder = gr.ro; mesh.userData.mergedParts = parts; mesh.matrixAutoUpdate = false;
      root.add(mesh); MERGE.out.push(mesh);
      for (const o of gr.list) { MERGE.orig.push({ o, geo: o.geometry, mask: o.layers.mask }); MERGE.set.add(o); o.geometry.dispose(); o.geometry = EMPTY_GEO; o.layers.set(MERGE_LAYER); }
      st.groups++; st.merged += gr.list.length;
    }
    st.ms = Math.round(performance.now() - t0);
    MERGE.stats = st; MERGE.on = true;
  }
  function mergeUndo() {
    for (const r of MERGE.orig) { r.o.geometry = r.geo; r.o.layers.mask = r.mask; }
    for (const m of MERGE.out) { if (m.parent) m.parent.remove(m); m.geometry.dispose(); }
    MERGE.out = []; MERGE.orig = []; MERGE.set.clear(); MERGE.on = false; MERGE.stats = null;
  }
  // aligne l'etat sur cfg.mergeStatic (appele par setCfg et a la fin de setModel)
  function mergeApply() {
    const want = !!cfg.mergeStatic && !!model && !TL.on && !zoneEditor;
    if (want && !MERGE.on) mergeBuild(model); else if (!want && MERGE.on) mergeUndo(); else return;
    dirty = true;
  }
  // une zone liee a un mesh (champ mesh) arrive apres la fusion (zones rechargees en direct, editees) : on refait la fusion sans ce mesh
  function mergeRefresh() {
    if (!MERGE.on) return;
    for (const z of zones) if (z.mesh && z.type !== 'spawn') for (const m of findMeshes(z.mesh)) if (MERGE.set.has(m)) { mergeUndo(); mergeBuild(model); dirty = true; return; }
  }

  let regBox = null;   // 1.16.15 : boite de la region sans ses objets en altitude ; null : aucun
  function setModel(root, asset) {   // asset : en-tete du GLB (1.15.263 : textes flottants des objets invisibles)
    if (walking) walkStop();
    MONO.orig = null; MONO.edited = false;
    landY = null; landKey = ''; CARRY.node = null; CARRY.follow = []; grpClear(); DELETED.clear(); DELETED_NODES.clear(); deletedChanged();   // 1.15.128 : visite seule DRIVE.on = false; DRIVE.v = 0; DRIVE.fly = false; DRIVE.vy = 0; DRIVE.upT = 0; DRIVE.flipRemain = 0; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN;
    if (model) { if (MERGE.on) mergeUndo(); scene.remove(model); disposeObject(model); PORTES.clear(); PORTE_OFF.clear(); PORTE_FILE.clear(); PIL.clear(); PIL_OFF.clear(); PIL_FILE.clear(); DAN.clear(); DAN_OFF.clear(); DAN_FILE.clear(); danStop(); LUM.clear(); LUM_FILE.clear(); LUM_OFF.clear(); oarLights = oarLights.filter(l => !l.obj); }   // 1.16.5
    model = root; root.userData.wrapper = true;
    fixSharedBounds(root);   // 1.15.23 : avant tout calcul de boîte
    fixMaterials(root);
    // rotation de la région autour de l'axe vertical : AVANT recentrage, boîte englobante, sol de promenade et capture de vignette
    modelRot = rotDeg();
    if (modelRot) root.quaternion.premultiply(new THREE.Quaternion().setFromAxisAngle(UPV, modelRot * Math.PI / 180));
    root.updateMatrixWorld(true);
    // centre = moyenne des origines de meshes, puis y+15
    const sum = new THREE.Vector3(), wp = new THREE.Vector3(); let cnt = 0;
    // 1.16.15 : objets loin de la region (extras.far : 1 a cote, 2 en altitude) : ni dans le centre (les zones deja posees ne bougent pas), ni, en altitude, dans le cadrage
    let loin = false;
    const centrer = o => { if (o.userData.far) { loin = true; return; } if (o.isMesh) { o.getWorldPosition(wp); sum.add(wp); cnt++; } for (const c of o.children) centrer(c); };
    centrer(root);
    const center = cnt ? sum.divideScalar(cnt) : new THREE.Box3().setFromObject(root).getCenter(new THREE.Vector3());
    root.position.sub(center); root.position.y += 15;
    modelShiftY = root.position.y;
    root.updateMatrixWorld(true);
    root.traverse(o => { if (o.isMesh) { o.updateMatrix(); o.matrixAutoUpdate = false; } });
    regBox = null; if (loin) { const b = new THREE.Box3(), q = new THREE.Box3(), boite = o => { if (o.userData.far === 2) return; if (o.isMesh && o.geometry) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); b.union(q.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld)); } for (const c of o.children) boite(c); }; boite(root); if (!b.isEmpty()) regBox = b; }   // avant la fusion
    kfmBind(root);   // 1.15.269 : mouvements programmes de l'OAR, avant la fusion eux aussi
    DOOR.nodes = []; DOOR.sonsF = {}; DOOR.list = DOOR.list.filter(d => { if (d.file || d.ref) DOOR.byKey.delete(d.key); return !d.file && !d.ref; }); doorsSons(asset); for (const d of DOOR.list) d.nodes = []; doorsBind(root);   // 1.15.272 : portes de l'OAR, avant la fusion
    spinBind(root);   // 1.15.238 : rotations continues de l'OAR, AVANT la fusion (elles n'y entrent pas)
    flexBind(root);   // 1.15.261 : prims souples
    LAMP.tp = 0; REPE.sits = []; REPE.veh = []; tpBind(root);   // 1.16.16
    ftBind(root); ftAdd(root, asset && asset.extras && asset.extras.texts, true);   // 1.15.263 : textes flottants
    oarGlowBind(false);   // 1.15.88 : objets sources des lumieres de l'OAR, AVANT la fusion (ils n'y entrent pas)
    mergeApply(); applyDeletedTo(root);   // 1.15.128 : effaces de la visite + APRES le recentrage : les meshes fusionnes (origine 0,0,0) fausseraient la moyenne des origines
    scene.add(root);
    if (sea) sea.position.y = seaYNow();
    if (zones.length) { zonesOarPlace(); resolveLinks(); buildZones(); }
    const size = (regBox || new THREE.Box3().setFromObject(root)).getSize(new THREE.Vector3());
    fit = Math.max(size.x, size.y, size.z) / 2 / Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) * 1.35 || 1;
    frame();
  }

  // 0, 90, 180 ou 270 (autre valeur : arrondie au quart de tour le plus proche)
  function rotDeg() { return ((Math.round((Number(cfg.rotate) || 0) / 90) * 90) % 360 + 360) % 360; }
  // aligne le modèle déjà chargé sur cfg.rotate : rotation autour de l'axe vertical passant par le centre de la région (origine)
  function applyRotation() {
    if (!model || TL.on) return;
    const d = rotDeg() - modelRot;
    if (!d) return;
    const q = new THREE.Quaternion().setFromAxisAngle(UPV, d * Math.PI / 180);
    model.quaternion.premultiply(q); model.position.applyQuaternion(q);
    modelRot = rotDeg();
    model.updateMatrixWorld(true);
    model.traverse(o => { if (o.isMesh) o.updateMatrix(); });
    if (zones.length) { zonesOarPlace(); resolveLinks(); buildZones(); }
    if (walking) W.grid = withSolids(buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore)));
    landKey = ''; dirty = true;
  }

  async function loadBuffer(buf) {
    const gltf = await loader.parseAsync(buf, '');
    extrasLire(gltf.scene); setModel(gltf.scene, gltf.asset);
    try {   // 1.15.189 : le createur garde le GLB d'origine et l'etat (position, rotation, echelle) de chaque noeud, pour que l'export complet corrige le fichier au lieu de le reconstruire
      const cr = (cfg && cfg.Creator) || (typeof window !== 'undefined' && window.__CREATOR__) || !!localStorage.getItem('glb2html_visits_' + String((cfg && cfg.room) || ''));
      // 1.15.262 : noeud du fichier de chaque objet, demande au chargeur par numero. Avant : parser.associations, dont la fiche est partagee par les objets qui
      // emploient le meme maillage : tous recevaient le numero du dernier, et l'export de region effacait, deplacait ou marquait un autre objet
      const A = new Map(); if (cr && !TL.on && gltf.parser) (await gltf.parser.getDependencies('node')).forEach((o, i) => { if (o) A.set(o, { nodes: i }); });
      if (cr && A.size && !TL.on) {
        const snap = new Map();
        gltf.scene.traverse(o => { const a = A.get(o); if (o === gltf.scene || !a || a.nodes === undefined) return; snap.set(o, { i: a.nodes, t: [o.position.x, o.position.y, o.position.z, o.quaternion.x, o.quaternion.y, o.quaternion.z, o.quaternion.w, o.scale.x, o.scale.y, o.scale.z] }); });
        MONO.orig = { buf: buf, snap: snap };
      }
    } catch (e) { MONO.orig = null; }
    try { ghostFromFile(model); } catch (e) {}   // 1.15.189 : fantomes ecrits dans le fichier
    try { pilFromFile(model); danFromFile(model); lumFromFile(model); } catch (e) { console.warn(e); }   // 1.16.49
    try { porteFromFile(model); if (porteBindAll()) { KFM.ver++; if (W.grid) regridRefs([...PORTES.keys()]); } } catch (e) { console.warn(e); }   // 1.16.5
    return gltf;
  }

  // ---- mode tuiles (champ cfg.tiles) : région découpée par tools/glb2tiles.py (X.tiles.json, docs/fr/MANUEL.md § 17 bis)
  // Les tuiles dont la boîte est proche de l'avatar (en vue globale : de la cible) sont chargées, les lointaines déchargées. Repère = celui du
  // modèle d'origine (aucun recentrage) ; la rotation de la région est appliquée à la racine des tuiles. Une grille de collision par tuile.
  // Zones liées à un élément (champ mesh) : ignorées (la référence nom#index se calcule sur tout le modèle).
  const TL = { on: !!cfg.tiles, src: null, refs: false, refsKnown: false, refIndex: new Map(), linkDirty: false, linkSig: '', root: null, tiles: [], extent: null, inflight: 0, gridQ: [], pending: null, forced: null, forcedUntil: 0,
    capB: 200 * 1048576, capT: 8e6, trim: false, vue: null, waitT: -1e9, waitAt: null, waitSince: 0, anchor: null, log: [], lastUpd: 0, infoKey: '', onInfo: null, onError: null, lastError: '', radius: 150, margin: 60, maxBytes: 200 * 1048576, maxTri: 8e6, conc: 4,
    moved: null, movedRefs: new Map(), mgrid: null };   // 1.15.113 : objets pris ou deplaces (groupe jamais decharge), par reference, et leur grille de collision
  // v33 : budget de temps (ms par image) de la construction des grilles de collision : normal, et généreux pour la tuile que l'avatar (ou l'arrivée demandée) attend
  const TILE_AVANCE = 40;   // m
  const GRID_MS = 6, GRID_MS_PRIO = 40;
  // vue d'ensemble (X.overview.glb, champ « overview » de X.tiles.json) : un nœud par fichier de tuile, masqué dès que la tuile détaillée est affichée
  // (groupe ajouté à la racine des tuiles) et réaffiché quand elle est déchargée. Jamais utilisée pour les collisions, le sol ni le budget des tuiles.
  const OV = { root: null, bytes: 0, tri: 0, cells: 0, state: 'none' };
  const ovSync = t => { if (t.ov) { const v = !t.grp; if (t.ov.visible !== v) { t.ov.visible = v; dirty = true; oarOvSync(); } } };   // 1.15.107 : points lumineux de la vue d'ensemble
  const ovCells = () => OV.root ? OV.root.children.filter(c => c.visible) : [];
  const TILE_M = 0.5;   // tolérance (m) des tests « le point est dans la boîte de la tuile »
  const safeRel = p => typeof p === 'string' && p !== '' && p.length < 400 && !/^[\/\\]/.test(p) && !/[\\:?#\u0000-\u001f]/.test(p) && !p.split('/').some(s => s === '' || s === '..');
  const relUrl = (p, base) => new URL(p.split('/').map(encodeURIComponent).join('/'), base);
  // source des fichiers d'une région en tuiles : http relatif à la page (coquille, viewer avec ?tiles=) ; le viewer en fournit une autre pour un dossier choisi
  const urlSource = () => ({
    async json(rel) { const r = await fetch(relUrl(rel, location.href).href, { cache: 'no-store' }); if (!r.ok) throw new Error(rel + ' : HTTP ' + r.status); return r.json(); },
    async buf(rel, signal) {   // 1.15.192 : empreinte (HEAD sans cache) puis fichier lu a ?v=empreinte, comme les images de zone : une tuile remplacee sur le serveur n'est plus servie depuis l'ancienne copie du navigateur ; HEAD impossible (autre site sans CORS) : lecture simple, comme avant
      const u = relUrl(rel, location.href).href;
      let r;
      try { r = await freshFetch(u, signal); } catch (e) { if (signal && signal.aborted) throw e; r = await fetch(u, signal ? { signal } : {}); }
      if (!r.ok) throw new Error('HTTP ' + r.status); return r.arrayBuffer();
    }
  });
  // références d'objets (extras.ref écrit par glb2tiles v32) : index des nœuds des tuiles chargées, pour les zones liées à un objet
  const refPieces = ref => (TL.refIndex.get(ref) || []).length;
  const zoneOff = z => TL.on && TL.refs && z.mesh && z.type !== 'spawn' && !zoneLink.has(z.id);   // zone liée dont la tuile n'est pas chargée : absente
  function refsAdd(t) {
    t.refObjs = [];
    t.grp.traverse(o => {
      const r = o.userData && o.userData.ref;
      if (typeof r !== 'string') return;
      let l = TL.refIndex.get(r); if (!l) TL.refIndex.set(r, l = []);
      l.push(o); t.refObjs.push(o);
    });
    if (t.refObjs.length) TL.linkDirty = true;
  }
  function refsRemove(t) {
    if (!t.refObjs) return;
    for (const o of t.refObjs) {
      const r = o.userData.ref, l = TL.refIndex.get(r);
      if (l) { const i = l.indexOf(o); if (i >= 0) l.splice(i, 1); if (!l.length) TL.refIndex.delete(r); }
    }
    if (t.refObjs.length) TL.linkDirty = true;
    t.refObjs = null;
  }
  const linkSignature = () => zones.filter(z => z.mesh && z.type !== 'spawn').map(z => z.id + ':' + refPieces(z.mesh)).join('|');
  function relinkZones() {
    if (!TL.on || !TL.refs) return;
    const sig = linkSignature();
    if (sig === TL.linkSig) return;
    resolveLinks(); buildZones();
    if (selId) zoneSelect(selId);
  }
  // fin du mode tuiles (le viewer ouvre un autre fichier) : tout est libéré, caméra, brouillard et distance maximale d'origine
  function closeTiles() {
    if (walking) walkStop();
    for (const t of TL.tiles) { if (t.ac) { try { t.ac.abort(); } catch (e) {} t.ac = null; } }
    if (TL.root) { for (const t of TL.tiles) if (t.grp) tileUnload(t); scene.remove(TL.root); if (model === TL.root) model = null; }
    if (OV.root) { scene.remove(OV.root); disposeObject(OV.root); }
    if (TL.moved) disposeObject(TL.moved);   // 1.15.113
    TL.moved = null; TL.movedRefs.clear(); TL.mgrid = null;
    OV.root = null; OV.bytes = OV.tri = OV.cells = OV.images = 0; OV.state = 'none';
    oarOvBuild();   // 1.15.107 : points lumineux de la vue d'ensemble retires
    TL.tiles = []; TL.root = null; TL.gridQ = []; TL.pending = null; TL.forced = null; TL.anchor = null; TL.waitAt = null; TL.refIndex.clear(); TL.refs = false; TL.refsKnown = false; TL.linkSig = ''; TL.src = null;
    TL.on = false;
    scene.fog.near = BASE.fogNear; scene.fog.far = BASE.fogFar; camera.far = BASE.far; camera.updateProjectionMatrix(); controls.maxDistance = BASE.maxDist;
    seaCx = seaCz = 0; if (sea) sea.position.set(0, seaYNow(), 0);
    resolveLinks(); buildZones(); landY = null; landKey = ''; dirty = true;
  }
  const inTile = (t, x, z, m) => x >= t.box[0] - m && x <= t.box[2] + m && z >= t.box[1] - m && z <= t.box[3] + m;
  const tileDist = (t, f) => Math.hypot(Math.max(t.box[0] - f.x, 0, f.x - t.box[2]), Math.max(t.box[1] - f.z, 0, f.z - t.box[3]));
  // grille composite : sol et murs des seules tuiles prêtes ; pending(x,z) = une tuile dont la boîte contient ce point n'est pas encore prête
  const TG = {
    tiled: true,
    get count() { let n = TL.mgrid ? TL.mgrid.count : 0; for (const t of TL.tiles) if (t.state === 'ready' && t.grid) n += t.grid.count; return n; },
    ground(x, z, y0) {
      let best = TL.mgrid ? TL.mgrid.ground(x, z, y0) : null;   // 1.15.113 : objets deplaces, partout
      for (const t of TL.tiles) {
        if (t.state !== 'ready' || !t.grid || !inTile(t, x, z, TILE_M)) continue;
        const g = t.grid.ground(x, z, y0);
        if (g !== null && (best === null || g > best)) best = g;
      }
      return best;
    },
    wall(x, y, z, dx, dz, dist) {
      const ex = x + dx * dist, ez = z + dz * dist, x0 = Math.min(x, ex) - TILE_M, x1 = Math.max(x, ex) + TILE_M, z0 = Math.min(z, ez) - TILE_M, z1 = Math.max(z, ez) + TILE_M;
      let best = TL.mgrid ? TL.mgrid.wall(x, y, z, dx, dz, dist) : null;   // 1.15.113
      for (const t of TL.tiles) {
        if (t.state !== 'ready' || !t.grid || t.box[0] > x1 || t.box[2] < x0 || t.box[1] > z1 || t.box[3] < z0) continue;
        const h = t.grid.wall(x, y, z, dx, dz, dist);
        if (h && (!best || h.t < best.t)) best = h;
      }
      return best;
    },
    pending(x, z) { for (const t of TL.tiles) if (t.state !== 'ready' && inTile(t, x, z, TILE_M)) return true; return false; }
  };
  function disposeTile(grp) {
    // 1.15.113 : les matieres et textures encore utilisees par un objet sorti de la tuile (objets deplaces) restent : une image fermee ne se recharge pas
    const keep = new Set();
    if (TL.moved) TL.moved.traverse(o => { if (o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m) { keep.add(m); for (const k in m) { const v = m[k]; if (v && v.isTexture) keep.add(v); } } });
    const texs = new Set();
    grp.traverse(o => {
      if (o.skeleton) o.skeleton.dispose();
      if (o.geometry) o.geometry.dispose();
      if (o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m && !keep.has(m)) { for (const k in m) { const v = m[k]; if (v && v.isTexture && !keep.has(v)) texs.add(v); } m.dispose(); }
    });
    for (const t of texs) { t.dispose(); const im = t.image; if (im && typeof im.close === 'function') { try { im.close(); } catch (e) {} } }   // libère aussi la mémoire CPU des images décodées
  }
  // ---- 1.15.113 : objets pris en mode tuiles. Un objet pris sort de sa tuile vers TL.moved (groupe jamais decharge, meme repere que les tuiles) : il reste ou on le
  // pose pendant la visite. Objet reparti par glb2tiles (plus de --whole-weight ou --whole-extent) : chaque tuile a une copie du noeud de l'objet (meme reference
  // extras.ref, meme transformation d'origine) avec ses seuls morceaux ; les copies chargees sont rattachees a la premiere (transformation remise a l'identite :
  // chaque morceau garde sa place dans l'objet), celles des tuiles chargees ensuite aussi (tileAbsorbMoved). Tuile rechargee : sa copie deja rattachee est retiree.
  const tileOfTop = o => o && o.parent ? TL.tiles.find(t => t.grp === o.parent) || null : null;
  function refsAddTree(o) { o.traverse(q => { const r = q.userData && q.userData.ref; if (typeof r !== 'string') return; let l = TL.refIndex.get(r); if (!l) TL.refIndex.set(r, l = []); if (!l.includes(q)) l.push(q); }); TL.linkDirty = true; }
  function refsKeep(t, o) {   // l'objet quitte la tuile : ses references restent dans l'index quand la tuile est dechargee
    if (!t || !t.refObjs) return;
    const s = new Set(); o.traverse(q => s.add(q));
    t.refObjs = t.refObjs.filter(q => !s.has(q));
  }
  function movedAttach(prim, c, t) {
    c.position.set(0, 0, 0); c.quaternion.identity(); c.scale.set(1, 1, 1); c.updateMatrix();
    prim.add(c); c.updateMatrixWorld(true); c.userData.fromTile = t.file;
    prim.userData.movedTiles.add(t.file);
  }
  function mgridBuild() {
    if (!TL.moved) return;
    const h = CARRY.node; if (h) carryVis(false);   // l'objet porte ou conduit n'est pas un obstacle pour lui-meme
    TL.moved.updateMatrixWorld(true);
    TL.mgrid = TL.moved.children.length ? buildCollisionGrid(TL.moved, 3, parseIgnore(cfg.walkIgnore)) : null;
    if (h) carryVis(true);
    landKey = ''; dirty = true;
  }
  function tileRegrid(t) {   // l'objet est sorti de la tuile : sa grille est refaite (sinon un mur fantome reste a l'ancienne place)
    if (!t || !t.grp) return;
    const gen = collisionGridSteps(t.grp, 3, parseIgnore(cfg.walkIgnore));
    if (t.state === 'building') { t.gen = gen; return; }   // grille en cours : reprise sur le contenu actuel
    if (t.state !== 'ready') return;
    let r; do r = gen.next(); while (!r.done);
    t.grid = r.value; landKey = ''; dirty = true;
  }
  // objet de premier niveau d'une tuile -> objet deplace (toutes les copies chargees reunies) ; regrid : grilles des tuiles touchees refaites
  function tilesAdopt(ref, n, regrid) {
    const have = TL.movedRefs.get(ref);
    if (have) return have;
    const t0 = tileOfTop(n);
    if (!t0 || !TL.moved) return null;
    if (!TL.moved.parent) TL.root.add(TL.moved);
    const touched = new Set([t0]);
    refsKeep(t0, n);
    TL.moved.add(n); n.updateMatrixWorld(true);   // tuile et groupe des objets deplaces : meme repere (identite sous TL.root)
    n.userData.movedTiles = new Set([t0.file]); n.userData.fromTile = t0.file;
    for (const c of (TL.refIndex.get(ref) || []).slice()) {
      const t = c === n ? null : tileOfTop(c);
      if (!t || n.userData.movedTiles.has(t.file)) continue;
      refsKeep(t, c); movedAttach(n, c, t); touched.add(t);
    }
    TL.movedRefs.set(ref, n);
    const mats = new Set(); n.traverse(o => { if (o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m) mats.add(m); });
    for (const a of [oarGlow, oarBrightM]) for (const e of a) if (e.t && mats.has(e.m)) e.t = null;   // lumiere et objet fullbright : gardes quand la tuile part
    if (regrid) for (const t of touched) tileRegrid(t);
    dirty = true;
    return n;
  }
  // 1.15.288 : prendre une PARTIE d'un objet en tuiles (Element) : l'objet entier sort de sa tuile, sans bouger, et la partie se deplace dedans : rien ne se perd
  // quand la tuile se decharge. partTile : tuile dont vient ce noeud ; movedParts : parties deplacees d'un objet sorti, et l'objet lui-meme s'il a bouge.
  function partAdopt(ref, n, regrid) {
    const top = carryNodeOf(n);
    if (!top || top === n) return tilesAdopt(ref, n, regrid);
    const tr0 = top.userData && top.userData.ref;
    if (typeof tr0 !== 'string' || !tilesAdopt(tr0, top, regrid)) return null;
    for (let q = n; q; q = q.parent) if (q === TL.moved) return n;
    return null;
  }
  function partTile(o) { for (let q = o; q && q !== TL.moved; q = q.parent) if (q.userData && q.userData.fromTile) return q.userData.fromTile; return null; }
  const topMoved = p => isImportedNode(p) || CARRY_ORIG.has(p);
  function movedParts(prim) { const out = []; prim.traverse(o => { if (o !== prim && o.userData && typeof o.userData.ref === 'string' && CARRY_ORIG.has(o)) out.push(o); }); return out; }
  // tuile qui arrive : copie d'un objet deplace deja rattachee (tuile rechargee) retiree ; morceau encore absent rattache. Rend true si un morceau a ete rattache.
  function tileAbsorbMoved(t, grp) {
    if (!TL.movedRefs.size) return false;
    let added = false;
    for (const c of grp.children.slice()) {
      const r = c.userData && c.userData.ref, prim = typeof r === 'string' ? TL.movedRefs.get(r) : null;
      if (!prim) continue;
      if (prim.userData.movedTiles.has(t.file)) { grp.remove(c); continue; }
      movedAttach(prim, c, t); refsAddTree(c); added = true;
    }
    return added;
  }
  // tuiles qui contiennent le point (x, z) ; à défaut la plus proche dans le rayon de chargement
  function tilesAt(x, z) {
    const set = TL.tiles.filter(t => inTile(t, x, z, TILE_M));
    if (set.length) return set;
    const n = TL.tiles.map(t => [tileDist(t, { x, z }), t]).filter(a => a[0] <= TL.radius).sort((a, b) => a[0] - b[0])[0];
    return n ? [n[1]] : [];
  }
  const tileDone = t => t.state === 'ready' || t.state === 'failed';
  const anchorOpen = () => !!TL.anchor && TL.anchor.tiles.some(t => !tileDone(t));   // l'arrivée demandée attend encore une tuile
  // v33 : ce que « Chargement du sol… » attend : la tuile du téléport en attente, de l'arrivée demandée ou du point où l'avatar est arrêté
  function waitInfo(now) {
    let at, since, kind, set;
    if (TL.pending) { at = TL.pending.at; since = TL.pending.t0 || TL.waitSince; kind = 'pending'; set = tilesAt(at.x, at.z); }
    else if (anchorOpen()) { at = TL.anchor; since = TL.anchor.t0; kind = 'anchor'; set = TL.anchor.tiles; }
    else if (now - TL.waitT < 600 && TL.waitAt) { at = TL.waitAt; since = TL.waitSince; kind = 'walk'; set = tilesAt(at.x, at.z); }
    else return null;
    return { kind, ready: set.filter(t => t.state === 'ready').length, total: set.length, secs: Math.max(0, Math.floor((now - since) / 1000)), files: set.map(t => t.file) };
  }
  function tilesStatus() {
    let loaded = 0, loading = 0, failed = 0, bytes = 0, got = 0, tri = 0;
    for (const t of TL.tiles) {
      // 1.4.4 : bytes = poids de l'index (budget, inchangé) ; got = poids réellement reçu (affichage), bytes tant que la tuile n'est pas arrivée
      if (t.state === 'ready') { loaded++; bytes += t.bytes; got += t.got || t.bytes; tri += t.tri; }
      else if (t.state === 'loading' || t.state === 'building') { loading++; bytes += t.bytes; got += t.got || t.bytes; tri += t.tri; }
      else if (t.state === 'failed') failed++;
    }
    const now = performance.now(), wait = waitInfo(now);
    // v1.4.2 : tuile(s) sous l'avatar (nom du fichier, sans dossier) ; vide hors promenade
    const here = walking ? TL.tiles.filter(t => inTile(t, W.pos.x, W.pos.z, TILE_M)).map(t => String(t.file).split('/').pop()) : [];
    return { total: TL.tiles.length, loaded, loading, failed, bytes, got, tri, here, waiting: !!TL.pending || now - TL.waitT < 600 || !!(wait && wait.kind === 'anchor'), wait, ov: { state: OV.state, bytes: OV.bytes, tri: OV.tri } };
  }
  function tilesInfo() {
    const s = tilesStatus(), w = s.wait, key = [s.loaded, s.loading, s.failed, s.bytes, s.got, s.tri, s.waiting ? 1 : 0, OV.state, OV.bytes, OV.tri, w ? w.kind + w.ready + '/' + w.total + ':' + w.secs : '', s.here.join(',')].join('|');
    if (key === TL.infoKey) return;
    TL.infoKey = key;
    if (TL.onInfo) TL.onInfo(s);
  }
  function tileFail(t, e) {
    t.state = 'failed'; t.fails = (t.fails || 0) + 1; t.retryAt = performance.now() + Math.min(30000, 3000 * Math.pow(2, t.fails - 1));
    const m = e && e.message ? e.message : String(e);
    console.warn(tr('core.tile.fail', t.file, m));
    const L = { file: t.file, ok: false, error: m, ms: Math.round(performance.now() - (t.tStart || performance.now())), at: Math.round(performance.now()) };
    TL.log.push(L); if (TL.log.length > 500) TL.log.shift();
    console.log(tr('core.tile.faillog', t.file, L.ms, m));
    if (TL.onError) TL.onError(t.file, m);
  }
  // v33 : une ligne par tuile qui devient prête (à coller dans le chat pour diagnostiquer un démarrage lent)
  function tileReady(t) {
    const now = performance.now();
    const L = { file: t.file, ok: true, bytes: t.got || t.bytes, tri: t.tri, startWaitMs: Math.round(t.tStart - (t.tWant === undefined ? t.tStart : t.tWant)), downloadMs: Math.round(t.dlMs), parseMs: Math.round(t.parseMs),
      queueMs: Math.round(t.qWait || 0), gridMs: Math.round(t.gridCpu || 0), gridWallMs: Math.round(now - t.qAt), totalMs: Math.round(now - (t.tWant === undefined ? t.tStart : t.tWant)), startAt: Math.round(t.tStart), at: Math.round(now) };
    TL.log.push(L); if (TL.log.length > 500) TL.log.shift();
    console.log(tr('core.tile.ready', t.file, (L.bytes / 1048576).toFixed(1), L.tri, L.startWaitMs, L.downloadMs, L.parseMs, L.queueMs, L.gridMs, L.gridWallMs, L.totalMs));
  }
  function tileUnload(t) {
    if (t.ac) { try { t.ac.abort(); } catch (e) {} t.ac = null; }
    const i = TL.gridQ.indexOf(t); if (i >= 0) TL.gridQ.splice(i, 1);
    if (t.grp) {
      oarTileDrop(t);   // 1.15.105
      TL.root.remove(t.grp);
      const ms = new Set(); t.grp.traverse(o => { if (o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m) ms.add(m); });
      foliageMats = foliageMats.filter(m => !ms.has(m));
      refsRemove(t);
      disposeTile(t.grp); t.grp = null;
    }
    ovSync(t);
    t.grid = null; t.gen = null; t.state = 'idle'; t.tWant = undefined; dirty = true;
  }
  async function tileStart(t) {
    const ac = new AbortController();
    t.state = 'loading'; t.ac = ac; TL.inflight++;
    t.tStart = performance.now(); t.gridCpu = 0; t.qWait = 0;
    try {
      const buf = await TL.src.buf(t.path, ac.signal);
      if (t.ac !== ac) return;
      t.dlMs = performance.now() - t.tStart; t.got = buf.byteLength;
      const tp = performance.now();
      const gltf = await loader.parseAsync(buf, '');
      t.parseMs = performance.now() - tp;
      if (t.ac !== ac) { disposeTile(gltf.scene); return; }
      const grp = gltf.scene; extrasLire(grp);
      grp.name = 'tile:' + t.file; grp.userData.wrapper = true;
      fixMaterials(grp, true); fixSharedBounds(grp);
      TL.root.add(grp); grp.updateMatrixWorld(true); applyDeletedTo(grp); ghostFromFile(grp); applyGhostTo(grp);   // 1.15.128 : effaces
      grp.traverse(o => { if (o.isMesh) { o.updateMatrix(); o.matrixAutoUpdate = false; } });
      kfmBind(grp);   // 1.15.269 : mouvements programmes de l'OAR dans cette tuile
      doorsSons(gltf.asset); doorsBind(grp);   // 1.15.272 : portes de l'OAR dans cette tuile
      spinBind(grp);   // 1.15.238 : rotations continues de l'OAR dans cette tuile
      flexBind(grp);   // 1.15.261 : prims souples de cette tuile
      tpBind(grp);   // 1.16.16 : sieges-teleporteurs de cette tuile
      ftBind(grp);   // 1.15.263 : textes flottants de cette tuile
      const adopted = tileAbsorbMoved(t, grp);   // 1.15.113 : copie d'un objet deplace retiree, morceau d'un objet reparti rattache a lui
      t.grp = grp; t.state = 'building';
      refsAdd(t);
      if (adopted) mgridBuild();
      try { pilFromFile(grp); danFromFile(grp); lumFromFile(grp); } catch (e) { console.warn(e); }   // 1.16.49
      try { porteFromFile(grp); porteBindAll(grp); } catch (e) { console.warn(e); }   // 1.16.5 : portes du createur dans cette tuile, avant sa grille de collision
      oarTileBind(t);   // 1.15.105 : objets lumineux de NOM.lights.json dans cette tuile
      ovSync(t);   // même bloc synchrone que l'ajout du groupe : jamais d'image avec les deux, ni avec aucun des deux
      t.gen = collisionGridSteps(grp, 3, parseIgnore(cfg.walkIgnore));   // construite par tranches (tilesTick)
      t.qAt = performance.now(); t.qFirst = true;
      TL.gridQ.push(t);
      dirty = true;
    } catch (e) {
      if (t.ac === ac) { t.ac = null; tileFail(t, e); }
    } finally { TL.inflight--; tilesInfo(); }
  }
  function tilesFocus(now) {
    if (TL.pending) return TL.pending.at;
    if (walking) return { x: W.pos.x, z: W.pos.z };
    if (TL.anchor) return TL.anchor;   // v33 : l'arrivée demandée reste la référence jusqu'à la promenade (plus de délai de 4 s)
    if (TL.forced && now < TL.forcedUntil) return TL.forced;
    return { x: controls.target.x, z: controls.target.z };
  }
  // 1.16.21 : vue globale : le detail se charge aussi devant la camera (15 m devant elle, ou la cible si elle est plus pres) ; avant, seulement autour de la cible : le premier plan restait en vue
  // d'ensemble, alors que le fond etait detaille. h : hauteur de la camera au-dessus de la cible, comptee comme une distance. Relu quand la camera est immobile depuis 0,4 s : tourner ne recharge pas tout
  function tilesVue(now) {
    if (walking || TL.pending || anchorOpen()) { TL.vue = null; return null; }
    const V = TL.vue || (TL.vue = { c: camera.position.clone(), t: now, p: null }), c = camera.position, g = controls.target;
    if (V.c.distanceTo(c) > 0.5) { V.c.copy(c); V.t = now; }
    if (!V.p || now - V.t > 400) {
      const dx = g.x - c.x, dz = g.z - c.z, l = Math.hypot(dx, dz), k = l > 15 ? 15 / l : 1;
      V.p = { x: c.x + dx * k, z: c.z + dz * k, h: Math.max(0, c.y - g.y) };
    }
    return V.p;
  }
  // 1.16.21 : « Decor detaille » (cartouche Qualite) : multiplie la place des tuiles ; une region dont le createur a baisse la limite la garde
  function tilesBudget() {
    const k = TL.capB >= 200 * 1048576 && TL.capT >= 8e6 ? Math.min(3, Math.max(1, Number(cfg.tileDetail) || 1)) : 1;
    if (TL.capB * k < TL.maxBytes) TL.trim = true;
    TL.maxBytes = TL.capB * k; TL.maxTri = TL.capT * k; TL.lastUpd = 0;
  }
  function tilesUsage() {
    let bytes = 0, tri = 0, n = 0;
    for (const t of TL.tiles) if (t.state === 'loading' || t.state === 'building' || t.state === 'ready') { bytes += t.bytes; tri += t.tri; n++; }
    return { bytes, tri, n };
  }
  // choisit les tuiles à charger (rayon, plus proches d'abord) et à décharger (rayon + marge, puis budget : les plus lointaines d'abord)
  function tilesUpdate(now) {
    if (!TL.root) return;
    TL.lastUpd = now;
    // l'ancre (arrivée demandée) est lâchée dès que la cible de la vue globale a bougé : l'utilisateur regarde ailleurs
    if (TL.anchor && Math.hypot(controls.target.x - TL.anchor.tx, controls.target.z - TL.anchor.tz) > 1) TL.anchor = null;
    // v42 : rendu léger, « vue d'ensemble seule » : hors promenade (et sans promenade ni téléport en attente), aucune tuile détaillée
    if (cfg.ovOnly && (OV.state === 'ready' || OV.state === 'loading') && !walking && !TL.pending) {
      releaseAnchor(); TL.forced = null;
      for (const t of TL.tiles) if (t.state !== 'idle' && t.state !== 'failed') tileUnload(t);
      tilesInfo(); return;
    }
    const f = tilesFocus(now);
    const vue = tilesVue(now);
    for (const t of TL.tiles) t.d = vue ? Math.min(tileDist(t, f), tileDist(t, vue) + vue.h) : tileDist(t, f);
    for (const t of TL.tiles) if (t.state !== 'idle' && t.state !== 'failed' && t.d > TL.radius + TL.margin) tileUnload(t);
    if (TL.trim) {   // reglage baisse : les plus lointaines partent
      TL.trim = false; const u = tilesUsage();
      for (const t of TL.tiles.filter(q => q.state !== 'idle' && q.state !== 'failed' && q.d > 1).sort((a, b) => b.d - a.d)) { if (u.bytes <= TL.maxBytes && u.tri <= TL.maxTri) break; u.bytes -= t.bytes; u.tri -= t.tri; tileUnload(t); }
    }
    let want = TL.tiles.filter(t => t.d <= TL.radius && (t.state === 'idle' || (t.state === 'failed' && now >= t.retryAt))).sort((a, b) => a.d - b.d);
    for (const t of want) if (t.tWant === undefined) t.tWant = now;
    // v33 : tant que les tuiles de l'arrivée demandée ne sont pas prêtes, aucune autre tuile ne démarre
    if (anchorOpen()) want = want.filter(t => TL.anchor.tiles.includes(t));
    // 1.16.18 : tuile du sol devant l'avatar arrete (markWait) : elle passe avant les autres et entre meme si le budget est plein, comme celle qui le contient. Avant, elle attendait que des tuiles
    // plus lointaines de 30 m partent : la ou de grands objets se chevauchent (plate-forme en altitude), il n'y en avait aucune, et l'avatar restait bloque
    const wa = walking && now - TL.waitT < 600 ? TL.waitAt : null, due = t => t.d === 0 || !!wa && inTile(t, wa.x, wa.z, TILE_M);
    // 1.16.20 : une tuile a moins de TILE_AVANCE m de l'avatar se charge d'avance, meme si le budget est depasse (de moitie au plus) : sinon, dans une region lourde, l'avatar s'arretait un instant a chaque
    // tuile. Pour faire de la place, seules partent d'abord les tuiles a plus de 30 m ; les plus proches ne partent qu'au-dela de cette moitie
    if (wa) want.sort((a, b) => due(b) - due(a) || a.d - b.d);
    for (const t of want) {
      if (TL.inflight >= TL.conc) break;
      // 1.15.304 : on compte d'abord la place que rendraient les tuiles plus lointaines, et on ne les decharge que si celle-ci peut alors entrer. Avant, elles partaient meme quand
      // la place restait trop petite, puis revenaient au releve suivant, en boucle : au loin, les feuillages (absents de la vue d'ensemble) clignotaient sur des troncs vides.
      // Hors de la tuile qui contient l'avatar, il faut 30 m d'ecart pour prendre la place d'une autre : deux tuiles a peu pres aussi loin ne se chassent plus l'une l'autre
      const u = tilesUsage(), far = TL.tiles.filter(q => (q.state === 'loading' || q.state === 'building' || q.state === 'ready') && (due(t) ? q.d > 1 && !due(q) : q.d > t.d + 30)).sort((a, b) => b.d - a.d), out = [];
      const full = () => u.bytes + t.bytes > TL.maxBytes || u.tri + t.tri > TL.maxTri;
      const plein = () => u.bytes + t.bytes > TL.maxBytes * 1.5 || u.tri + t.tri > TL.maxTri * 1.5;
      while (full() && out.length < far.length && (far[out.length].d > 30 || plein())) { const q = far[out.length]; out.push(q); u.bytes -= q.bytes; u.tri -= q.tri; u.n--; }
      if (full() && !due(t) && tilesUsage().n > 0 && !(walking && t.d <= TILE_AVANCE && !plein())) continue;   // pas assez de place : rien ne part, on attend
      for (const q of out) tileUnload(q);
      if (full()) console.warn(tr('core.tile.budget', t.file));
      tileStart(t);
    }
    tilesInfo();
  }
  // point dont la tuile est attendue : le téléport en attente, l'avatar, l'arrivée demandée
  function prioPoint() {
    if (TL.pending) return TL.pending.at;
    if (walking) return { x: W.pos.x, z: W.pos.z };
    return TL.anchor || null;
  }
  function releaseAnchor() { if (TL.anchor) { TL.anchor = null; TL.infoKey = ''; tilesInfo(); } }
  const markWait = (x, z) => { const n = performance.now(); if (n - TL.waitT > 600) TL.waitSince = n; TL.waitT = n; TL.waitAt = { x, z }; };
  function tilesPendingCheck() {
    const p = TL.pending;
    if (!p || TG.pending(p.at.x, p.at.z)) return;
    TL.pending = null;
    if (p.kind === 'walk') walkStart(p.opts); else teleportTo(p.pos, p.yaw, true);
    tilesInfo();
  }
  function tilesTick(now) {
    if (!TL.root) return;
    const t0 = performance.now();
    // v33 : la grille de la tuile qui contient l'avatar (ou l'arrivée / le téléport attendus) passe avant les autres, avec un budget par image plus généreux
    const foc = prioPoint(), wa = walking && now - TL.waitT < 600 ? TL.waitAt : null, vite = q => (!!foc && inTile(q, foc.x, foc.z, TILE_M)) || (!!wa && inTile(q, wa.x, wa.z, TILE_M));   // 1.16.20 : et celle qui l'arrete
    while (TL.gridQ.length) {
      const k = Math.max(0, TL.gridQ.findIndex(vite)), t = TL.gridQ[k], prio = vite(t);
      if (performance.now() - t0 >= (prio ? GRID_MS_PRIO : GRID_MS)) break;
      const s0 = performance.now();
      if (t.qFirst) { t.qFirst = false; t.qWait = s0 - t.qAt; }
      let r;
      try { r = t.gen.next(); } catch (e) { TL.gridQ.splice(k, 1); tileUnload(t); tileFail(t, e); continue; }
      t.gridCpu += performance.now() - s0;
      if (r.done) { TL.gridQ.splice(k, 1); t.grid = r.value; t.gen = null; t.state = 'ready'; t.fails = 0; t.tWant = undefined; dirty = true; landKey = ''; tileReady(t); tpsTri(); tilesPendingCheck(); tilesInfo(); }
    }
    if (TL.linkDirty) { TL.linkDirty = false; relinkZones(); }
    if (now - TL.lastUpd > 250) tilesUpdate(now);
    if (TL.waitT > 0 || TL.pending || TL.anchor) tilesInfo();
  }
  // 1.16.23 : formes repetees de la vue d'ensemble (nœud « web3d-formes » : une forme par enfant ; extras.poses : forme, tuile, place et orientation, voir table_poses de glb2tiles.py).
  // Chaque tuile recoit ses copies en un ou deux maillages : le fichier est petit, et il n'y a pas plus d'appels de dessin qu'avant
  function ovFormes(g) {
    const F = g.children.find(c => c.userData && c.userData.formes === 1 && Array.isArray(c.userData.tuiles) && typeof c.userData.poses === 'string'); if (!F) return;
    g.remove(F); F.updateMatrixWorld(true);
    const inv = F.matrixWorld.clone().invert(), sh = [], mats = [], v = new THREE.Vector3();
    for (const c of F.children) {
      const n = /^f(\d+)$/.exec(c.name); if (!n) continue; const L = sh[+n[1]] = [];
      c.traverse(o => {
        if (!o.isMesh) return; const a = o.geometry.attributes, N = a.position.count, M = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), q = { p: new Float32Array(N * 3), c: null, u: null, w: null, i: null, m: mats.indexOf(o.material) };
        if (q.m < 0) q.m = mats.push(o.material) - 1;
        for (let i = 0; i < N; i++) v.fromBufferAttribute(a.position, i).applyMatrix4(M).toArray(q.p, i * 3);
        q.c = new Uint8Array(N * 4).fill(255); if (a.color) for (let i = 0; i < N; i++) { q.c[i * 4] = a.color.getX(i) * 255 + 0.5; q.c[i * 4 + 1] = a.color.getY(i) * 255 + 0.5; q.c[i * 4 + 2] = a.color.getZ(i) * 255 + 0.5; }
        if (a.uv) { q.u = new Float32Array(N * 2); for (let i = 0; i < N; i++) { q.u[i * 2] = a.uv.getX(i); q.u[i * 2 + 1] = a.uv.getY(i); } }
        if (a.uv1) { q.w = new Float32Array(N * 2); for (let i = 0; i < N; i++) { q.w[i * 2] = a.uv1.getX(i); q.w[i * 2 + 1] = a.uv1.getY(i); } }   // 1.17.3 : vraies images
        q.i = o.geometry.index ? Uint32Array.from(o.geometry.index.array) : Uint32Array.from({ length: N }, (_, i) => i); L.push(q);
      });
    }
    const T = F.userData.tuiles, b = Uint8Array.from(atob(F.userData.poses), x => x.charCodeAt(0)), D = new DataView(b.buffer), par = new Map();
    for (let o = 0; o + 38 <= b.length; o += 38) {   // d'abord compter : sommets et indices de chaque tuile, par matiere
      const f = sh[D.getUint16(o, true)], t = D.getUint16(o + 2, true); if (!f || t >= T.length) continue;
      for (const q of f) { const k = t + '/' + q.m; let e = par.get(k); if (!e) par.set(k, e = { t, m: q.m, u: false, w: false, n: 0, k: 0, L: [] }); e.n += q.p.length / 3; e.k += q.i.length; e.u = e.u || !!q.u; e.w = e.w || !!q.w; e.L.push(o, q); }
    }
    const by = new Map(g.children.map(c => [c.userData && c.userData.tile, c]));
    for (const e of par.values()) {
      const P = new Float32Array(e.n * 3), C = new Uint8Array(e.n * 4), U = e.u ? new Float32Array(e.n * 2) : null, W = e.w ? new Float32Array(e.n * 2) : null, I = e.n > 65535 ? new Uint32Array(e.k) : new Uint16Array(e.k); let n = 0, k = 0;
      for (let j = 0; j < e.L.length; j += 2) {
        const o = e.L[j], q = e.L[j + 1], s = D.getFloat32(o + 16, true) / 32767, m = [], x = D.getFloat32(o + 4, true), y = D.getFloat32(o + 8, true), z = D.getFloat32(o + 12, true), p = q.p;
        for (let i = 0; i < 9; i++) m.push(D.getInt16(o + 20 + i * 2, true) * s);
        for (let i = 0, w = n * 3; i < p.length; i += 3, w += 3) { const a = p[i], h = p[i + 1], d = p[i + 2]; P[w] = m[0] * a + m[3] * h + m[6] * d + x; P[w + 1] = m[1] * a + m[4] * h + m[7] * d + y; P[w + 2] = m[2] * a + m[5] * h + m[8] * d + z; }
        C.set(q.c, n * 4); if (U && q.u) U.set(q.u, n * 2); if (W && q.w) W.set(q.w, n * 2);
        for (let i = 0; i < q.i.length; i++) I[k++] = q.i[i] + n;
        n += p.length / 3;
      }
      const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(P, 3)); G.setAttribute('color', new THREE.BufferAttribute(C, 4, true));
      if (U && W) { G.setAttribute('uv', new THREE.BufferAttribute(U, 2)); G.setAttribute('uv1', new THREE.BufferAttribute(W, 2)); }   // sans normales : ombrage plat
      else if (U) { G.setAttribute('uv', new THREE.BufferAttribute(U, 2)); const N = new Int8Array(e.n * 4); for (let i = 1; i < N.length; i += 4) N[i] = 127; G.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(N, 4), 3, 0, true)); }   // feuillage : eclaire par le haut
      G.setIndex(new THREE.BufferAttribute(I, 1));
      let c = by.get(T[e.t]); if (!c) { c = new THREE.Group(); c.name = T[e.t]; c.userData.tile = T[e.t]; by.set(T[e.t], c); g.add(c); }
      c.add(new THREE.Mesh(G, mats[e.m]));
    }
    F.traverse(o => { if (o.isMesh) o.geometry.dispose(); });
  }
  // 1.17.3 : vraies images de la vue d'ensemble (matiere « vue-images » de glb2tiles.py) : la planche, rangee dans l'image emissive eteinte, est decoupee en une pile d'images
  // (texture a couches, WebGL2) : chacune se repete sans deborder sur sa voisine, en un seul appel de dessin par tuile. uv : couche ; uv1 : place dans l'image.
  // Pile impossible : la matiere reste telle quelle et montre la couleur moyenne de chaque piece.
  const OV_VS = 'attribute vec2 ovUv;\nattribute float ovN;\nvarying vec2 vOvUv;\nflat varying float vOvN;\n',
    OV_FS = 'uniform highp sampler2DArray ovT;\nvarying vec2 vOvUv;\nflat varying float vOvN;\n';
  function ovImages(g) {
    const M = new Map(); g.traverse(o => { if (o.isMesh && o.material && o.material.name === 'vue-images' && o.material.emissiveMap && o.geometry.attributes.uv && o.geometry.attributes.uv1) { if (!M.has(o.material)) M.set(o.material, []); M.get(o.material).push(o); } });
    if (!M.size || !renderer.capabilities.isWebGL2) return;
    const m0 = M.keys().next().value, img = m0.emissiveMap.image, n = m0.userData.images | 0, s = m0.userData.size | 0, par = Math.min(n, m0.userData.columns | 0), R = m0.userData.row | 0, max = renderer.getContext().getParameter(0x88FF);   // MAX_ARRAY_TEXTURE_LAYERS : 256 au moins, 2048 en general
    if (!img || n < 1 || s < 8 || par < 1 || R < n || img.width !== par * s || img.height !== Math.ceil(n / par) * s) return;
    const nc = n <= max ? n : max - 1, moy = [];   // images de trop pour cette carte graphique : couche blanche et couleur moyenne
    const cv = document.createElement('canvas'); cv.width = img.width; cv.height = s; const cx = cv.getContext('2d', { willReadFrequently: true }), D = new Uint8Array((nc < n ? max : n) * s * s * 4).fill(255), L = s * s * 4;
    for (let k = 0; k < n; k++) {
      if (k % par === 0) cx.drawImage(img, 0, k / par * s, img.width, s, 0, 0, img.width, s);
      const d = cx.getImageData(k % par * s, 0, s, s).data; if (k < nc) { D.set(d, k * L); continue; }
      const c = [0, 0, 0], q = new THREE.Color(); for (let i = 0; i < L; i += 4) { q.setRGB(d[i] / 255, d[i + 1] / 255, d[i + 2] / 255, THREE.SRGBColorSpace); c[0] += q.r; c[1] += q.g; c[2] += q.b; } moy[k] = c.map(v => v * 4 / L);
    }
    const T = new THREE.DataArrayTexture(D, s, s, D.length / L);
    T.format = THREE.RGBAFormat; T.type = THREE.UnsignedByteType; T.colorSpace = THREE.SRGBColorSpace; T.wrapS = T.wrapT = THREE.RepeatWrapping; T.magFilter = THREE.LinearFilter; T.minFilter = THREE.LinearMipmapLinearFilter;
    T.generateMipmaps = true; T.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy()); T.needsUpdate = true;
    for (const [m, O] of M) {
      if (m.map) m.map.dispose(); m.emissiveMap.dispose(); m.map = m.emissiveMap = null; m.ovT = T;   // ovT : libere avec la matiere (disposeObject)
      m.onBeforeCompile = function (sh) {
        THREE.Material.prototype.onBeforeCompile.call(this, sh); sh.uniforms.ovT = { value: T };
        sh.vertexShader = OV_VS + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvOvUv = ovUv; vOvN = ovN;');
        sh.fragmentShader = OV_FS + sh.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.rgb *= texture( ovT, vec3( vOvUv, vOvN ) ).rgb;');
      };
      m.needsUpdate = true;
      for (const o of O) {
        const G = o.geometry, u = G.attributes.uv, N = new Uint16Array(u.count); let C = G.attributes.color;
        if (!C && nc < n) { G.setAttribute('color', C = new THREE.BufferAttribute(new Uint8Array(u.count * 4).fill(255), 4, true)); }
        for (let i = 0; i < N.length; i++) { const k = Math.min(n - 1, Math.floor(u.getX(i) * R)); N[i] = Math.min(k, nc); if (k >= nc) C.setXYZ(i, C.getX(i) * moy[k][0], C.getY(i) * moy[k][1], C.getZ(i) * moy[k][2]); }
        G.setAttribute('ovUv', G.attributes.uv1); G.setAttribute('ovN', new THREE.BufferAttribute(N, 1)); G.deleteAttribute('uv'); G.deleteAttribute('uv1');
      }
    }
    OV.images = nc;
  }
  // vue d'ensemble : chargée avant les tuiles ; un échec n'est pas fatal (la région fonctionne alors comme en v30)
  async function loadOverview(ov, dir) {
    OV.state = 'loading';
    try {
      const buf = await TL.src.buf(dir + ov.file);
      const gltf = await loader.parseAsync(buf, '');
      const g = gltf.scene; g.name = 'overview'; g.userData.wrapper = true;
      ovFormes(g);   // 1.16.23
      ovImages(g);   // 1.17.3
      g.quaternion.copy(TL.root.quaternion);
      const byFile = new Map(TL.tiles.map(t => [t.file, t]));
      // v52 : le chemin ecrit dans le .overview.glb (extras.tile) est celui du decoupage ; apres un renommage des dossiers et de l'index il ne correspond plus :
      // repli sur le nom du fichier de la tuile (T_niveau_i_j.glb), unique dans une region (sinon pas de repli : la cellule reste visible)
      const baseOf = p => String(p || '').split('/').pop(), byBase = new Map(), dupBase = new Set();
      for (const t of TL.tiles) { const b = baseOf(t.file); if (byBase.has(b)) dupBase.add(b); else byBase.set(b, t); }
      let tri = 0, cells = 0;
      for (const c of g.children) {
        c.traverse(o => { if (o.isMesh) { o.matrixAutoUpdate = false; o.castShadow = o.receiveShadow = false; const gm = o.geometry; tri += gm.index ? gm.index.count / 3 : gm.attributes.position.count / 3; } });
        const tn = c.userData && c.userData.tile;
        const t = byFile.get(tn) || (dupBase.has(baseOf(tn)) ? undefined : byBase.get(baseOf(tn)));   // extras.tile : GLTFLoader retire « / », « . » et les espaces des noms de nœuds
        if (t) { t.ov = c; c.name = t.file; cells++; }
      }
      g.updateMatrixWorld(true);
      g.traverse(o => { if (o.isMesh) o.updateMatrix(); });
      scene.add(g);
      OV.root = g; OV.bytes = buf.byteLength; OV.tri = Math.round(tri); OV.cells = cells; OV.state = 'ready';
      for (const t of TL.tiles) ovSync(t);
      oarOvBuild();   // 1.15.107 : points lumineux de la vue d'ensemble (si NOM.lights.json est deja lu)
      dirty = true;
    } catch (e) {
      OV.state = 'failed';
      console.warn(tr('core.ov.unavailable', ov.file, e && e.message ? e.message : e));
    }
  }
  // charge X.tiles.json puis les tuiles autour du point de départ ; rend la main quand les tuiles qui contiennent ce point sont prêtes
  // (ou en échec). opts : spawn (id d'arrivée du lien, sinon « default »), radius (?radius=)
  async function loadTiles(rel, opts) {
    opts = opts || {};
    if (opts.force) {
      if (TL.root) closeTiles();
      if (model) { if (walking) walkStop(); scene.remove(model); disposeObject(model); model = null; }   // un GLB unique ouvert avant
      TL.on = true; modelShiftY = 0;   // tuiles : repère d'origine, aucun recentrage
    }   // le viewer ouvre une région en tuiles sans champ « tiles » dans une configuration
    if (!TL.on) throw new Error(tr('core.tile.off'));
    if (!safeRel(rel)) throw new Error(tr('core.tile.badpath', rel));
    // source des fichiers : adresses http relatives à la page (coquille, ou viewer avec ?tiles=), ou fichiers choisis dans un dossier (viewer)
    TL.src = opts.source || urlSource();
    const doc = await TL.src.json(rel);
    if (!doc || !Array.isArray(doc.tiles)) throw new Error(tr('core.tile.badformat', rel));
    const dir = rel.lastIndexOf('/') >= 0 ? rel.slice(0, rel.lastIndexOf('/') + 1) : '';
    TL.refs = !!doc.nodeRefs; TL.refsKnown = true; TL.refIndex.clear(); TL.linkSig = '';
    const num = (v, d, lo, hi) => { v = Number(v); return Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d; };
    TL.radius = num(opts.radius, num(cfg.tileRadius, 150, 10, 5000), 10, 5000);
    TL.margin = num(cfg.tileMargin, 60, 0, 5000);
    TL.capB = num(cfg.tileMaxMB !== undefined ? cfg.tileMaxMB : cfg.tileMaxMo, 200, 1, 1e5) * 1048576;
    TL.capT = num(cfg.tileMaxTriangles !== undefined ? cfg.tileMaxTriangles : cfg.tileMaxTri, 8e6, 1e3, 1e9);
    TL.maxBytes = 0; tilesBudget(); TL.trim = false;
    TL.conc = Math.round(num(cfg.tileConcurrency, 4, 1, 16));
    modelRot = rotDeg();
    const root = new THREE.Group(); root.name = 'tiles'; root.userData.wrapper = true;
    if (modelRot) root.quaternion.setFromAxisAngle(UPV, modelRot * Math.PI / 180);
    root.updateMatrixWorld(true);
    const v = new THREE.Vector3(), ext = new THREE.Box3();
    for (const d of doc.tiles) {
      const ok = d && safeRel(d.file) && /\.glb$/i.test(d.file) && Array.isArray(d.min) && Array.isArray(d.max) && d.min.length === 3 && d.max.length === 3 && d.min.concat(d.max).every(Number.isFinite);
      if (!ok) { console.warn(tr('core.tile.ignored', rel), d && d.file); continue; }
      const b = new THREE.Box3();
      for (let k = 0; k < 8; k++) b.expandByPoint(v.set(k & 1 ? d.max[0] : d.min[0], k & 2 ? d.max[1] : d.min[1], k & 4 ? d.max[2] : d.min[2]).applyQuaternion(root.quaternion));
      ext.union(b);
      TL.tiles.push({ file: d.file, path: dir + d.file, bytes: Math.max(0, Number(d.bytes) || 0), tri: Math.max(0, Number(d.triangles) || 0),
        box: [b.min.x, b.min.z, b.max.x, b.max.z], ymin: b.min.y, ymax: b.max.y, state: 'idle', d: 0, fails: 0, retryAt: 0, ac: null, grp: null, grid: null, gen: null });
    }
    TL.moved = new THREE.Group(); TL.moved.name = 'moved'; TL.moved.userData.wrapper = true; TL.movedRefs.clear(); TL.mgrid = null;   // 1.15.113 : ajoute sous root au premier objet pris (tilesAdopt), meme repere que les tuiles
    regBox = Number.isFinite(doc.top) && doc.top < ext.max.y ? ext.clone() : null; if (regBox) regBox.max.y = Math.max(doc.top, regBox.min.y + 1);
    TL.root = root; model = root; TL.extent = ext; scene.add(root); TL.log = []; TL.anchor = null;
    ftAdd(root, doc.texts, true);   // 1.15.263 : textes flottants des objets invisibles
    if (zonesOarPlace()) { resolveLinks(); buildZones(); }   // 1.15.231 : zones posees par la conversion d'un OAR (repere des tuiles = GLB d'origine)
    if (!TL.refs && !isImportedNode(PICK.node)) /* 1.15.142 bypass sans-refs importe */ {   // tuiles sans références d'objets : les zones liées déjà posées sont retirées (avertissement), les libres restent
      const bad = zones.filter(z => z.mesh && z.type !== 'spawn');
      if (bad.length && !(PICK && PICK.node && PICK.node.userData && PICK.node.userData.imported) /* 1.15.149 : importe bypass sans-refs */ ) { for (const z of bad) console.warn(tilesNoRefs(z)); zones = zones.filter(z => !bad.includes(z)); resolveLinks(); buildZones(); }
    }
    // v33 : arrivée demandée (lien #spawn=, #pos=, arrivée « default » à l'ouverture) : point de référence du chargeur jusqu'à la promenade ;
    // les tuiles qui la contiennent démarrent AVANT la vue d'ensemble et avant toute autre tuile
    let f = null;
    if (Array.isArray(opts.anchor) && opts.anchor.length >= 3 && opts.anchor.every(Number.isFinite)) f = { x: opts.anchor[0], z: opts.anchor[2] };
    else if (opts.spawn !== undefined) {
      const id = slug(opts.spawn), s = zones.find(z => z.type === 'spawn' && z.id === id) || zones.find(z => z.type === 'spawn' && z.id === 'default');
      if (s) f = { x: s.x, z: s.z };
    }
    if (f) {
      const now0 = performance.now();
      TL.anchor = { x: f.x, z: f.z, t0: now0, tx: controls.target.x, tz: controls.target.z, tiles: tilesAt(f.x, f.z) };
      tilesUpdate(now0);
    }
    const ovd = doc.overview;
    if (ovd && typeof ovd === 'object' && safeRel(ovd.file) && /\.glb$/i.test(ovd.file)) await loadOverview(ovd, dir);
    else if (ovd) console.warn(tr('core.ov.ignored'), ovd && ovd.file);
    const tanH = Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2);
    if (OV.state === 'ready' && !ext.isEmpty()) {
      // la vue d'ensemble montre toute la région : la caméra se cadre sur l'étendue entière (brouillard et plan lointain suivent)
      const haut = Number.isFinite(doc.top) ? Math.min(doc.top, ext.max.y) : ext.max.y;   // 1.16.15 : dessus de la region sans ses objets en altitude
      fit = Math.max(ext.max.x - ext.min.x, ext.max.z - ext.min.z, haut - ext.min.y, 200) / 2 / tanH * 1.35;
      const D = fit * Math.max(1, Number(cfg.zoom) || 1);
      controls.maxDistance = Math.max(controls.maxDistance, D * 1.5);
      scene.fog.near = Math.max(scene.fog.near, D * 1.1); scene.fog.far = Math.max(scene.fog.far, D * 3);
      camera.far = Math.max(camera.far, scene.fog.far + D); camera.updateProjectionMatrix();
    } else {
      // pas de vue d'ensemble : la caméra se cadre sur le rayon de chargement, pas sur toute la région
      fit = Math.max(2 * TL.radius, 200) / 2 / tanH * 1.35;
    }
    if (!ext.isEmpty()) { seaCx = (ext.min.x + ext.max.x) / 2; seaCz = (ext.min.z + ext.max.z) / 2; if (sea) sea.position.set(seaCx, seaYNow(), seaCz); }
    frame(cfg.camDir, opts.target || cfg.target, cfg.zoom);
    if (TL.anchor) { TL.anchor.tx = controls.target.x; TL.anchor.tz = controls.target.z; }
    if (!f) f = { x: controls.target.x, z: controls.target.z };
    const now = performance.now();
    if (!TL.anchor) { TL.forced = f; TL.forcedUntil = now + 4000; }   // le temps que la coquille démarre la promenade (sans arrivée demandée)
    tilesUpdate(now);
    // attend les tuiles qui contiennent le point de départ (sinon la plus proche) : prêtes ou en échec, au plus opts.waitMs (15 s par défaut) ;
    // ensuite la page continue : la promenade démarre dès que la tuile est prête (TL.pending), « Chargement du sol… » reste affiché
    const waitSet = TL.anchor ? TL.anchor.tiles : tilesAt(f.x, f.z);
    const t1 = performance.now(), maxMs = Number.isFinite(opts.waitMs) ? opts.waitMs : 15000;
    await new Promise(res => { const chk = () => (waitSet.every(tileDone) || performance.now() - t1 > maxMs) ? res() : setTimeout(chk, 100); chk(); });
    dirty = true;
    return { tiles: TL.tiles.length, extent: ext.isEmpty() ? null : ext.min.toArray().concat(ext.max.toArray()), ready: waitSet.every(t => t.state === 'ready'), waited: Math.round(performance.now() - t1) };
  }
  function tilesState() {
    const names = t => TL.tiles.filter(q => t.includes(q.state)).map(q => q.file);
    return Object.assign(tilesStatus(), { on: TL.on, radius: TL.radius, margin: TL.margin, maxBytes: TL.maxBytes, maxTri: TL.maxTri, conc: TL.conc,
      overview: { state: OV.state, bytes: OV.bytes, tri: OV.tri, cells: OV.cells, images: OV.images || 0, visible: OV.root ? OV.root.children.filter(c => c.visible).map(c => c.name) : [], hidden: OV.root ? OV.root.children.filter(c => !c.visible).map(c => c.name) : [] },
      ready: names(['ready']), loadingFiles: names(['loading', 'building']), failedFiles: names(['failed']), groups: TL.root ? TL.root.children.filter(c => c !== TL.moved).map(c => c.name) : [], moved: TL.movedRefs.size, inflight: TL.inflight, gridQueue: TL.gridQ.length,
      anchor: TL.anchor ? { x: TL.anchor.x, z: TL.anchor.z, files: TL.anchor.tiles.map(t => t.file) } : null, log: TL.log.slice() });
  }

  function setCfg(p) {
    Object.assign(cfg, p);
    if ('zoneMarker' in p) cfg.zoneMarker = zmNorm(cfg.zoneMarker);
    if ('retina' in p || 'pixelScale' in p) resize();
    if ('mergeStatic' in p) mergeApply();
    if ('oarSpin' in p && cfg.oarSpin === false) spinReset();   // 1.15.239 : cases « Animations OpenSim » de Reglages
    if ('oarKfm' in p && cfg.oarKfm === false) kfmReset();   // 1.15.269
    if ('oarAnimTex' in p && cfg.oarAnimTex === false) texAnimReset();
    if ('oarSlides' in p && cfg.oarSlides === false) slidesReset();   // 1.16.36
    if ('oarFlicker' in p && cfg.oarFlicker === false) oarFlickReset();
    if ('oarWalls' in p) lightLast = OARW.last = 0;   // 1.15.278
    if ('oarParticles' in p && cfg.oarParticles === false) psReset();   // 1.15.243
    if ('oarFlex' in p && cfg.oarFlex === false) flexReset();   // 1.15.261
    if ('oarText' in p && cfg.oarText === false) ftReset();   // 1.15.263
    if ('ambient' in p || 'skyColor' in p || 'night' in p) ambientApply();   // 1.15.87 : la couleur du ciel passe aussi par ambientApply (nuit)
    // v42 : rayon des tuiles et vue d'ensemble seule, pris en compte au prochain tour de choix des tuiles (250 ms au plus)
    if ('tileRadius' in p && TL.on && Number(cfg.tileRadius) > 0) { TL.radius = Math.min(5000, Math.max(10, Number(cfg.tileRadius))); TL.lastUpd = 0; }
    if ('tileDetail' in p && TL.on && TL.root) tilesBudget();
    if ('ovOnly' in p && TL.on) TL.lastUpd = 0;
    if ('rotate' in p) applyRotation();
    if ('sea' in p || 'anim' in p || 'seaSegments' in p) buildSea();
    else if (seaMat) {
      if ('seaColor' in p) { if (seaMat.uniforms) seaMat.uniforms.uColor.value.set(cfg.seaColor); else seaMat.color.set(cfg.seaColor); }
      if (seaMat.uniforms) {
        seaMat.uniforms.uAmp.value = cfg.wave;
        seaMat.uniforms.uHoleRadius.value = cfg.hole;
        seaMat.uniforms.uHoleFade.value = cfg.holeFade;
        seaMat.uniforms.uHoleCenter.value.set(cfg.holeX, -cfg.holeZ);
      }
    }
    if (sea) sea.position.set(seaCx, seaYNow(), seaCz);
    if ('zoneMarker' in p || 'showSpawns' in p) buildZones();
    if ('foliageCutout' in p) foliageMats.forEach(m => { m.alphaTest = cfg.foliageCutout; m.needsUpdate = true; });
    if ('metalEnv' in p) { scene.traverse(o => { if (o.isMesh && o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) metalApply(m); }); dirty = true; }
    if ('solidMaterials' in p) {
      const tk = parseIgnore(cfg.solidMaterials);
      scene.traverse(o => { if (o.isMesh && o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material])) if (m && !foliageMats.includes(m)) { solidApply(m, tk); blendApply(m, o); } });
      dirty = true;
    }
    dirty = true;
    if (onCfg) onCfg(cfg);
  }

  function getCameraState() {
    const off = camera.position.clone().sub(controls.target);
    const dist = off.length();
    return { camDir: off.normalize().toArray(), target: controls.target.toArray(), zoom: dist / fit };
  }

  function setZoom(z) {
    const off = camera.position.clone().sub(controls.target);
    if (off.lengthSq() < 1e-8) off.set(0, 0.25, 1);
    camera.position.copy(controls.target).addScaledVector(off.normalize(), fit * z);
    controls.update();
    dirty = true;
  }

  // ---- promenade à hauteur d'avatar
  const dom = renderer.domElement;
  const STEP_UP = 0.6;
  // v33 : vol (touche Début : E monte, C descend, pas de gravité, murs solides, jamais sous le sol) et trois vues (V) :
  // 'fps' subjective, 'tps' à la troisième personne (la caméra tourne autour de l'avatar), 'free' caméra libre (l'avatar reste sur place)
  const VIEWS = ['fps', 'tps', 'free'], VIEW_NAMES = { fps: tr('core.view.fps'), tps: tr('core.view.tps'), free: tr('core.view.free') };
  let selfAv = null, selfKey = '';
  // 1.16.46 : place de l'avatar assis ou au volant, reglee par le visiteur (pave ouvert par un clic long sur son avatar, fleches gauche et droite en 3e personne) : v : decalage (m, repere du siege, qui peut
  // pencher), a : rotation, l : allonge. Retenue par le navigateur pour ce siege ou ce vehicule. Les autres recoivent la place et l'angle comme avant ; « lie » demande un serveur de presence 1.16.46
  const AJ = { v: new THREE.Vector3(), a: 0, p: 0, r: 0, l: false, k: '', open: false, t: 0, q: new THREE.Quaternion(), w: new THREE.Vector3() }, AJ_MAX = 3;
  const ajSiege = () => DRIVE.on ? (DRIVE.sp ? DRIVE.seat : null) : W.seat, ajCle = () => 'glb2html_assis_' + String(cfg.room || '');
  const ajLitTout = () => { try { const o = JSON.parse(localStorage.getItem(ajCle()) || '{}'); return o && typeof o === 'object' && !Array.isArray(o) ? o : {}; } catch (e) { return {}; } };
  const ajNom = (S, veh) => (veh ? 'v|' : S.m ? 'c|' : 's|') + String((S.n && carryName(S.n)) || '').slice(0, 60) + '|' + S.l.toArray().map(c => c.toFixed(1)).join(',');   // c| : place recentree (1.16.81) ; s| : place d'avant, ses reglages restent valables
  function ajOuvre(S, veh) {   // reglage retenu pour cette place
    const x = S ? ajNom(S, veh) : ''; AJ.k = x; AJ.open = false;
    const e = x ? ajLitTout()[x] : null, ok = Array.isArray(e) && (e.length === 5 || e.length === 7) && e.every(Number.isFinite); AJ.v.set(0, 0, 0); AJ.a = AJ.p = AJ.r = 0; AJ.l = false;
    if (ok) { AJ.v.set(e[0], e[1], e[2]).clampLength(0, AJ_MAX); AJ.a = e[3]; AJ.l = e[4] === 1; AJ.p = e[5] || 0; AJ.r = e[6] || 0; }
  }
  function ajGarde() {
    clearTimeout(AJ.t); AJ.t = setTimeout(() => {
      if (!AJ.k) return; const o = ajLitTout(), r = c => Math.round(c * 1000) / 1000; delete o[AJ.k];
      if (AJ.v.length() > 0.001 || Math.abs(AJ.a) + Math.abs(AJ.p) + Math.abs(AJ.r) > 0.001 || AJ.l) o[AJ.k] = [r(AJ.v.x), r(AJ.v.y), r(AJ.v.z), r(AJ.a), AJ.l ? 1 : 0, r(AJ.p), r(AJ.r)];
      const k = Object.keys(o); for (const x of k.slice(0, Math.max(0, k.length - 200))) delete o[x]; try { localStorage.setItem(ajCle(), JSON.stringify(o)); } catch (e) {}
    }, 300); dirty = true;
  }
  const ajPose = (p, n) => p.add(AJ.w.copy(AJ.v).applyQuaternion(n.getWorldQuaternion(AJ.q)));
  const ajYaw = () => (DRIVE.on ? DRIVE.sy : W.seat.yaw) + AJ.a;
  function ajBouge(f, s, u, pas) {   // dans le sens du regard, comme le pave des objets
    const S = ajSiege(); if (!S) return false; const y = W.view === 'free' ? W.cyaw : W.view === 'tps' ? W.tyaw : W.yaw, d = pas || (AJ.fin ? 0.01 : 0.03);
    AJ.v.add(AJ.w.set((-Math.sin(y) * f + Math.cos(y) * s) * d, u * d, (-Math.cos(y) * f - Math.sin(y) * s) * d).applyQuaternion(S.n.getWorldQuaternion(AJ.q).invert())).clampLength(0, AJ_MAX); ajGarde(); return true;
  }
  function ajTourne(a) { if (!ajSiege()) return false; AJ.a = Math.atan2(Math.sin(AJ.a + a), Math.cos(AJ.a + a)); if (!DRIVE.on) W.yaw += a; ajGarde(); return true; }
  // 1.16.51 : incliner l'avatar sur sa place, autour du bassin : p : tangage (positif : vers l'arriere), r : roulis (positif : vers la gauche) ; s'ajoute a l'inclinaison gardee pour tous (fiche du vehicule, i)
  const ajTour = a => Math.atan2(Math.sin(a), Math.cos(a)), ajInc = () => { const i = DRIVE.on && DRIVE.veh && DRIVE.veh.i; return i ? [ajTour(i[0] + AJ.p), ajTour(i[1] + AJ.r)] : [AJ.p, AJ.r]; };
  function ajPenche(p, r) { if (!ajSiege()) return false; AJ.p = ajTour(AJ.p + p); AJ.r = ajTour(AJ.r + r); ajGarde(); return true; }
  function ajZero() { if (!ajSiege()) return false; if (!DRIVE.on) W.yaw -= AJ.a; AJ.v.set(0, 0, 0); AJ.a = AJ.p = AJ.r = 0; AJ.l = false; ajGarde(); return true; }
  function ajClic(nx, ny) {   // l'avatar du visiteur est-il sous le pointeur ? Ce sur quoi il est assis (cabine, dossier) ne le cache pas ; le reste du decor, si
    const S = ajSiege(); if (!walking || zoneEditor || W.view === 'fps' || !S || !selfAv || !selfAv.visible) return false;
    camera.updateMatrixWorld(true); tpV.set(nx, ny); tpRay.setFromCamera(tpV, camera); const h = tpRay.intersectObject(selfAv, true).find(x => x.object.visible); if (!h) return false;
    const top = isImportedNode(S.n) ? importedTop(S.n) : carryNodeOf(S.n) || S.n, tokens = parseIgnore(cfg.walkIgnore);
    for (const m of tpRay.intersectObjects(rayModels(), true)) {
      if (m.distance >= h.distance - 0.05) break; if (!m.object.isMesh || !visibleUp(m.object) || isIgnoredMesh(m.object, tokens)) continue;
      const pt = mergedPart(m.object, m.faceIndex), n = pt ? pt.node : m.object; if ((isImportedNode(n) ? importedTop(n) : carryNodeOf(n)) !== top) return false;
    }
    return true;
  }
  let nomsOff = false; const nomVu = () => !(nomsOff && walking && W.view !== 'fps');   // 1.16.81 : cartouches des pseudos cachees en 3e personne et en camera libre, au choix du visiteur
  function updateSelf() {
    danTick();
    const show = walking && W.view !== 'fps' && (!DRIVE.on || !!DRIVE.sp);   // 1.16.30 : au volant, l'avatar est assis dans l'objet, pour lui comme pour les autres (avant : cache pour lui seul)
    if (!show) { if (selfAv && selfAv.visible) { selfAv.visible = false; dirty = true; } return; }
    const col = P.myColor !== null ? P.myColor : (P.serverColor !== null ? P.serverColor : 0x3366cc), key = P.name + '|' + col + '|' + P.myAv + '|' + P.myGait + '|' + (MONAV ? monAvN : '');
    if (!selfAv || selfKey !== key) { if (selfAv) disposeAvatar(selfAv); selfAv = makeAvatar(P.name || 'Moi', col, P.myAv, MONAV, P.myGait); avTaille(selfAv, P.myCm); scene.add(selfAv); selfKey = key; }
    const D = DRIVE.on ? DRIVE : null, q = D ? D.sp : W.pos; selfAv.visible = true; { const l = selfAv.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse); if (l) l.visible = nomVu(); } selfAv.userData.danse = danMoi; selfAv.position.set(q.x, q.y, q.z); selfAv.rotation.y = D || W.seat ? ajYaw() : W.yaw; selfAv.userData.sit = !!(D || W.seat); selfAv.userData.fly = W.fly && !D && !W.seat; selfAv.userData.lie = selfAv.userData.sit && AJ.l; selfAv.userData.inc = selfAv.userData.sit ? ajInc() : null; avatarGait(selfAv); dirty = true;
  }
  // sol sous un point de caméra : la surface la plus haute à moins de 1 m au-dessus, sinon (point enfoui sous le relief) la plus haute à moins de 12 m au-dessus
  const eyeH = () => W.seat ? SIT_H + (AJ.l ? 0.3 : SIT_EYE * P.myCm / 175) : yeux();   // 1.16.10 : hauteur des yeux au-dessus de W.pos
  const yeux = () => cfg.eyeHeight * P.myCm / 175;   // 1.16.74 : debout, les yeux suivent la taille de l'avatar
  function floorAt(G, x, z, y) { let g = G.ground(x, z, y + 1); if (g === null) g = G.ground(x, z, y + 12); return g; }
  function placeCamera(G, hasGround) {
    const eyeY = W.pos.y + eyeH();
    if (W.view === 'free') { camera.position.copy(W.cam); camera.rotation.set(W.cpitch, W.cyaw, 0); return; }
    if (W.view === 'tps') {
      const cp = Math.cos(W.tpitch), sp = Math.sin(W.tpitch), sy = Math.sin(W.tyaw), cy = Math.cos(W.tyaw);
      const fx = -sy * cp, fy = sp, fz = -cy * cp;   // direction du regard de la caméra (v35 : indépendante de l'orientation de l'avatar)
      let D = W.tdist;
      if (hasGround) {   // un mur entre l'avatar et la caméra : la caméra se rapproche
        const hl = Math.hypot(fx, fz) || 1, s0 = W.seat ? 0.9 : 0, hit = G.wall(W.pos.x - fx / hl * s0, eyeY, W.pos.z - fz / hl * s0, -fx / hl, -fz / hl, Math.max(0.1, D * Math.max(cp, 0.3) + 0.3 - s0));   // 1.16.10 : assis, le dossier n'approche pas la camera
        if (hit) D = Math.max(0.5, (s0 + hit.t - 0.3) / Math.max(cp, 0.3));
      }
      const cx = W.pos.x - fx * D, cz = W.pos.z - fz * D; let cy2 = eyeY - fy * D;
      if (hasGround) { const g = floorAt(G, cx, cz, cy2); if (g !== null && cy2 < g + 0.3) cy2 = g + 0.3; }   // la caméra ne traverse pas le sol
      camera.position.set(cx, cy2, cz); camera.lookAt(W.pos.x, eyeY, W.pos.z);
      return;
    }
    if (DRIVE.on) {   // 1.15.22 : vue avant : au nez de l'objet, a hauteur de capot (3/4 de sa hauteur, au moins celle des yeux) ; la souris regarde autour sans braquer
      const fx = -Math.sin(W.yaw), fz = -Math.cos(W.yaw), d = DRIVE.ef + 0.1 + DRIVE.fwd;   // 1.15.23 : la molette avance ou recule la camera le long de l'objet
      camera.position.set(W.pos.x + fx * d, W.pos.y + Math.max(cfg.eyeHeight, 0.75 * DRIVE.top), W.pos.z + fz * d);
      camera.rotation.set(W.pitch, W.yaw + DRIVE.look, 0);
      return;
    }
    camera.position.set(W.pos.x, eyeY, W.pos.z);
    camera.rotation.set(W.pitch, W.yaw, 0);
  }
  const walkFrom = new THREE.Vector3();
  function walkStep(dt) {
    walkFrom.copy(W.pos);
    const k = W.keys, free = W.view === 'free', tps = W.view === 'tps';
    for (const c of W.run) if (!k.has(c)) W.run.delete(c);   // v35 : course par double appui (W, S, ↑, ↓) : tant que la touche reste enfoncée
    const run = !(DRIVE.on && driveGears()) && (k.has('ShiftLeft') || k.has('ShiftRight') || W.run.size > 0 || !!W.runLatch);   // 1.16.30 : vehicule a rapports : Maj les passe   // v46 : bouton « Courir » des flèches à l'écran (un clic l'allume, un clic l'éteint)
    if (run !== !!W.runOn) { W.runOn = run; if (onView) onView(); }   // v37 : la ligne « Mode » de l'état affiche la course
    // 1.15.181 : U = deplacement libre : fleches / ZQSD et Page Haut / Bas (ou Espace / C) bougent l'objet seul, dans le sens du regard, 1 m/s (Maj : 3 m/s),
    // sans collision ni sol (il peut s'enfoncer dans le decor) ; l'avatar reste sur place. Ctrl ou Precis : 1 cm par appui (keydown), rien en continu.
    // Camera libre (V ou bouton du pave) : les touches bougent la camera comme d'habitude, l'objet reste ou il est.
    if (zedKeys()) {   // 1.17.11 : zone choisie (mode « Zones ») : les touches la deplacent, comme un objet pris ; l'avatar reste sur place
      if (!(ZED.fin || W.preciseCtrl)) {
        const n = q => (k.has(q[0]) || k.has(q[1]) ? 1 : 0), fZ = n(['KeyW', 'ArrowUp']) - n(['KeyS', 'ArrowDown']), sZ = n(['KeyD', 'ArrowRight']) - n(['KeyA', 'ArrowLeft']), uZ = n(['PageUp', 'Space']) - n(['PageDown', 'KeyC']);
        if ((fZ || sZ || uZ) && dt > 0) zedStep(fZ, sZ, uZ, (run ? 3 : 1) * dt);
      }
      placeCamera(W.grid, W.grid && (W.grid.count > 0 || W.grid.tiled)); updateSelf();
      if (dt > 0) { zoneTick(); if (zoneLabs.length) zoneLabelTick(); }
      return;
    }
    if (CARRY.node && CARRY.free && !DRIVE.on && W.view !== 'free') {
      if (!(CARRY.precise || W.preciseCtrl)) {
        const fP = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
        const sP = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0);
        const upP = (k.has('PageUp') || k.has('Space') ? 1 : 0) - (k.has('PageDown') || k.has('KeyC') ? 1 : 0);
        if ((fP || sP || upP) && dt > 0) moveStep(fP, sP, upP, (run ? 3 : 1) * dt);
      }
      const Gp = W.grid, hasGp = Gp && (Gp.count > 0 || Gp.tiled);
      placeCamera(Gp, hasGp); updateSelf();
      if (dt > 0) { zoneTick(); if (zoneLabs.length) zoneLabelTick(); }
      return;
    }
    const turn = DRIVE.on ? 0 : (k.has('ArrowLeft') ? 1 : 0) - (k.has('ArrowRight') ? 1 : 0);   // 1.15.19 : au volant les fleches braquent (driveStep)
    if (free) orbTick(dt);
    if (turn) { if (free) W.cyaw += 1.8 * dt * turn; else if (tps && W.seat) ajTourne(1.8 * dt * turn); else if (tps) W.tyaw += 1.8 * dt * turn; else W.yaw += 1.8 * dt * turn; }
    const f = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    const s = (k.has('KeyD') ? 1 : 0) - (k.has('KeyA') ? 1 : 0);
    const up = (k.has('PageUp') || (W.fly && k.has('Space')) ? 1 : 0) - (k.has('KeyC') || k.has('PageDown') ? 1 : 0);   // v36 : monter = Page Haut ou Espace maintenu (en vol) ; E ne sert plus qu'aux zones
    const G = W.grid, hasGround = G && (G.count > 0 || G.tiled);
    if (DRIVE.on) { driveStep(dt, G, hasGround, run); carryTick(); driveSeatTick(); motorTick(); placeCamera(G, hasGround); updateSelf(); if (dt > 0) { zoneTick(); if (zoneLabs.length) zoneLabelTick(); } return; }   // 1.15.19 : au volant
    let speed = cfg.walkSpeed * (run ? 2.2 : 1); if (W.preciseCtrl && !CARRY.node) speed = Math.min(speed, 0.1);   // 1.15.127 : Ctrl sans objet porte : marche lente 1 cm
    if (free) {
      // v35 : la vitesse suit la distance caméra-avatar (au moins la marche, 0,5 x la distance par seconde, 60 m/s au plus) ; Maj la multiplie par 3
      const dd = camLoin();
      speed = Math.min(60, Math.max(cfg.walkSpeed, 0.5 * dd)) * ((k.has('ShiftLeft') || k.has('ShiftRight')) ? 3 : 1);
      // caméra libre : les touches déplacent la caméra (dans le sens du regard), l'avatar reste sur place
      const sy = Math.sin(W.cyaw), cy = Math.cos(W.cyaw), cp = Math.cos(W.cpitch), sp = Math.sin(W.cpitch);
      let mx = -sy * cp * f + cy * s, my = sp * f + up, mz = -cy * cp * f - sy * s;
      const len = Math.hypot(mx, my, mz);
      if (len > 0 && dt > 0) {
        const d = speed * dt / len, nx = W.cam.x + mx * d, nz = W.cam.z + mz * d;
        if (hasGround && G.tiled && G.pending(nx, nz)) markWait(nx, nz);
        else { W.cam.x = nx; W.cam.z = nz; W.cam.y += my * d; }
      }
      if (hasGround) { const g = floorAt(G, W.cam.x, W.cam.z, W.cam.y); if (g !== null && W.cam.y < g + 0.3) W.cam.y = g + 0.3; }   // jamais sous le sol
    }
    if (W.seat) {   // 1.16.10 : assis : on regarde autour ; avancer, reculer, aller de cote, sauter ou monter : debout
      const leve = W.seat.up || (!free && (f || s || W.jumpReq || k.has('Space') || k.has('PageUp'))); W.jumpReq = false;
      if (dt > 0 && (leve || !seatTick())) seatOff(true);
      else { placeCamera(G, hasGround); updateSelf(); if (dt > 0) { zoneTick(); if (zoneLabs.length) zoneLabelTick(); } return; }
    }
    const mf = free ? 0 : f, ms = free ? 0 : s;
    const my0 = tps ? W.tyaw : W.yaw, sy = Math.sin(my0), cy = Math.cos(my0);   // v35 : à la troisième personne la marche suit la caméra
    let mx = -sy * mf + cy * ms, mz = -cy * mf - sy * ms;
    const len = Math.hypot(mx, mz);
    if (len > 0 && dt > 0) {
      mx /= len; mz /= len;
      if (tps) { let d = Math.atan2(-mx, -mz) - W.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); W.yaw += d * (1 - Math.exp(-dt * 8)); }   // l'avatar se tourne vers sa direction de déplacement (lissé)
      const dist = speed * dt;
      let dx = mx * dist, dz = mz * dist;
      if (hasGround) {
        const hit = MUR.on ? null : G.wall(W.pos.x, W.pos.y + 0.9, W.pos.z, mx, mz, dist + 0.35);   // 1.16.82
        if (hit) {
          W.choc = dist + 0.35; W.chocT = performance.now();   // 1.16.20 : distance ou il est arrete (elle grandit avec la vitesse et la duree d'une image) : portes au contact
          let nx = hit.nx, nz = hit.nz; const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
          if (nx * mx + nz * mz > 0) { nx = -nx; nz = -nz; }
          const d = dx * nx + dz * nz; dx -= d * nx; dz -= d * nz;
        }
        // mode tuiles : jamais d'avancée vers une zone dont la tuile n'est pas prête (indicateur « Chargement du sol… »)
        if (G.tiled && !W.fly && G.pending(W.pos.x + dx, W.pos.z + dz)) markWait(W.pos.x + dx, W.pos.z + dz);   // 1.16.20 : en vol, il continue : rien a fouler
        else if (W.fly || G.ground(W.pos.x + dx, W.pos.z + dz, W.pos.y + STEP_UP) !== null) { W.pos.x += dx; W.pos.z += dz; }
      } else { W.pos.x += dx; W.pos.z += dz; }
    }
    // v36 : Page Haut maintenu au sol plus de 0,4 s : décollage (vol + montée) ; un appui bref a déjà fait sauter l'avatar
    if (k.has('PageUp') && !W.fly && !free && canFly()) { W.upT += dt; if (W.upT > 0.4) startFly(); } else W.upT = 0;
    if (W.fly) {
      // en vol : pas de gravité ; E monte, C descend ; jamais sous le sol des tuiles chargées (tuile dessous pas prête : on ne descend pas)
      W.vy = 0; W.grounded = false; W.jumpReq = false;
      const gF = hasGround ? G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP) : null;
      if (gF !== null) W.flyFloor = gF;
      let ny = W.pos.y + (free ? 0 : up) * speed * dt;
      if (hasGround && G.tiled && G.pending(W.pos.x, W.pos.z)) { if (ny < W.pos.y) { ny = W.pos.y; markWait(W.pos.x, W.pos.z); } }
      else if (hasGround) {
        const fl = gF !== null ? gF : W.flyFloor;
        if (fl !== undefined && ny < fl) ny = fl;
        // v34 : en descendant jusqu'au sol, l'avatar atterrit tout seul (le vol s'arrête ; jamais sous le sol)
        if (fl !== undefined && up < 0 && !free && ny <= fl + 1e-3) { W.pos.y = fl; W.fly = false; W.vy = 0; W.grounded = true; W.keys.delete('KeyC'); W.keys.delete('PageDown'); if (onFly) onFly(false); dirty = true; ny = fl; }
      }
      W.pos.y = ny;
    } else {
      if ((W.jumpReq || k.has('Space')) && W.grounded && !free) { W.vy = 5.5; W.grounded = false; W.pos.y += 0.02; }
      W.jumpReq = false;
      let g = hasGround ? G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP) : null;
      if (MUR.on && W.grounded && hasGround) {   // 1.16.82 : sans murs, une grande enjambee (machine lente, course) passerait sous l'escalier : on le monte par petits pas
        const ex = W.pos.x - walkFrom.x, ez = W.pos.z - walkFrom.z, n = Math.ceil(Math.hypot(ex, ez) / 0.12); let y = W.pos.y;
        for (let i = 1; i <= n && n < 60; i++) { const h = G.ground(walkFrom.x + ex * i / n, walkFrom.z + ez * i / n, y + STEP_UP); if (h !== null && h > y) y = h; } if (y > W.pos.y) { W.pos.y = y; if (g === null || y > g) g = y; }
      }
      if (W.grounded) {
        if (g !== null) {
          if (W.pos.y - g > 0.6) W.grounded = false;
          else W.pos.y += (g - W.pos.y) * Math.min(1, dt * 18);
        }
      }
      if (!W.grounded && !(G && G.tiled && G.pending(W.pos.x, W.pos.z))) {
        W.vy -= 15 * dt; W.pos.y += W.vy * dt;
        if (g !== null && W.pos.y <= g) { W.pos.y = g; W.vy = 0; W.grounded = true; }
        if (W.pos.y < W.spawn.y - 400) { W.pos.copy(W.spawn); W.vy = 0; W.grounded = true; }
      }
    }
    placeCamera(G, hasGround);
    updateSelf();
    if (dt > 0) { zoneTick(); if (zoneLabs.length) zoneLabelTick(); }
  }
  function setView(v) {
    if (walking && DRIVE.on) {   // 1.15.22 : au volant : vue de derriere (tps) ou vue avant (fps) ; le cap ne change pas
      if ((v !== 'tps' && v !== 'fps') || v === W.view) return W.view;
      W.view = v;
      if (v === 'tps') { W.tyaw = W.yaw; W.tpitch = -0.35; W.tdist = DRIVE.camD; DRIVE.off = 0; DRIVE.yprev = W.yaw; } else { DRIVE.look = 0; W.pitch = -0.05; }
      walkStep(0); dirty = true;
      if (onView) onView(v, VIEW_NAMES[v]);
      return v;
    }
    if (!walking || !VIEWS.includes(v) || v === W.view) return W.view;
    const fromTps = W.view === 'tps';
    if (v === 'free') { W.cam.copy(camera.position); W.cyaw = fromTps ? W.tyaw : W.yaw; W.cpitch = fromTps ? W.tpitch : W.pitch; }
    else if (W.view === 'free') W.keys.clear();
    if (v === 'tps') { W.tyaw = W.yaw; W.tpitch = fromTps ? W.tpitch : W.pitch; }   // v35 : la caméra repart de la direction du regard
    else if (fromTps) { W.yaw = W.tyaw; W.pitch = W.tpitch; }   // retour à la vue subjective : le regard garde la direction de la caméra
    W.view = v; ORB.f = ORB.back = null; ORB.c = false; walkStep(0); dirty = true;
    if (onView) onView(v, VIEW_NAMES[v]);
    return v;
  }
  const cycleView = () => setView(DRIVE.on ? (W.view === 'tps' ? 'fps' : 'tps') : VIEWS[(VIEWS.indexOf(W.view) + 1) % VIEWS.length]);   // 1.15.22 : au volant V alterne derriere / avant
  // 1.15.41 : --no-fly ("fly": false) interdit tout vol : l'avatar seul, avec un objet porte (U) ou conduit (J) ; seul le createur (cle du salon memorisee, dite par la page : viewer.flyCheck) vole quand meme
  let flyCheck = null;
  function canFly() { return cfg.fly !== false || !!(flyCheck && flyCheck()); }
  function startFly() {   // décollage par touche maintenue : les touches tenues restent actives (la montée continue)
    if (!walking || W.fly || !canFly()) return false;
    if (DRIVE.on) { if (DRIVE.fly || driveSub()) return false; DRIVE.fly = true; DRIVE.vy = 0; DRIVE.upT = 0; if (onFly) onFly(true); dirty = true; return true; }
    seatOff(true); W.fly = true; W.vy = 0; W.grounded = false; W.upT = 0;
    if (onFly) onFly(true);
    dirty = true;
    return true;
  }
  // v35 : touche M / Fin / Alt+clic : la caméra revient derrière l'avatar
  function setTpsDist(d) { W.tdist = Math.max(1, Math.min(30, d)); try { localStorage.setItem('glb2html_tpsDist', String(W.tdist)); } catch (_) {} }
  function recenterCam() {
    if (!walking) return false;
    if (DRIVE.on) {   // 1.15.22 : au volant : camera derriere l'objet a sa distance de conduite, ou regard droit devant en vue avant
      if (W.view === 'tps') { W.tyaw = W.yaw; W.tpitch = -0.35; W.tdist = DRIVE.camD; DRIVE.off = 0; DRIVE.yprev = W.yaw; } else { DRIVE.look = 0; W.pitch = -0.05; }
      walkStep(0); dirty = true; return true;
    }
    W.tyaw = W.yaw; W.tpitch = 0.12;
    if (W.view === 'tps') setTpsDist(4);
    else if (W.view === 'free') {   // caméra libre : derrière l'avatar, à la distance par défaut, le regard sur lui
      const D = 4, cp = Math.cos(W.tpitch), sp = Math.sin(W.tpitch), eyeY = W.pos.y + yeux();
      W.cam.set(W.pos.x + Math.sin(W.yaw) * cp * D, eyeY - sp * D, W.pos.z + Math.cos(W.yaw) * cp * D); W.cyaw = W.yaw; W.cpitch = W.tpitch;
      const G = W.grid; if (G && (G.count > 0 || G.tiled)) { const g = floorAt(G, W.cam.x, W.cam.z, W.cam.y); if (g !== null && W.cam.y < g + 0.3) W.cam.y = g + 0.3; }
    }
    walkStep(0); dirty = true; return true;
  }
  function toggleFly() {
    if (!walking || (!canFly() && !W.fly && !DRIVE.fly)) return false;   // 1.15.41 : atterrir reste toujours possible
    if (driveSub()) return false;   // 1.16.33
    if (DRIVE.on) { DRIVE.fly = !DRIVE.fly; DRIVE.vy = 0; DRIVE.upT = 0; if (onFly) onFly(DRIVE.fly); dirty = true; return DRIVE.fly; }
    seatOff(true); W.fly = !W.fly; W.vy = 0; W.keys.clear(); W.upT = 0;
    if (W.fly) W.grounded = false; else W.grounded = false;   // à l'atterrissage la gravité ramène l'avatar sur le sol des tuiles chargées
    if (onFly) onFly(W.fly);
    dirty = true;
    return W.fly;
  }
  // v36 : arrivée occupée. À chaque pose de l'avatar sur un point (ouverture, arrivée par défaut, R, portail, « Aller à », #pos), si un autre visiteur EN PROMENADE
  // est à moins de 1 m en horizontal (2 m en vertical), le NOUVEL ARRIVANT passe au point libre le plus proche : anneaux de 1,2, 2,4 puis 3,6 m (12, 16, 24 candidats),
  // sol à moins de 1 m d'écart de hauteur, aucun mur entre le point demandé et le candidat, aucun visiteur à moins de 1 m. Sans place libre : pose à l'endroit demandé.
  // Présence pas encore connectée (liste des visiteurs inconnue) : le contrôle est refait à la réception de la liste, seulement si l'avatar n'a pas bougé de plus de 0,3 m.
  const DODGE = { pending: null };
  function peerNear(x, y, z, rh, rv) {
    for (const q of P.peers.values()) if (q.g.visible && Math.hypot(q.tx - x, q.tz - z) < rh && Math.abs(q.ty - y) < rv) return true;
    return false;
  }
  // v37 : le point libre le plus proche de l'OCCUPANT (anneaux de 1,5 puis 2,0 puis 3,0 m autour de lui, 16 candidats), le plus proche du point demandé dans l'anneau ;
  // l'arrivant est ensuite tourné vers l'occupant le plus proche (avant = (-sin yaw, -cos yaw), comme getWalk().yaw)
  function dodgeSpot(x, y, z) {
    if (!peerNear(x, y, z, 1, 2)) return null;
    const G = W.grid; if (!G) return null;
    let occ = null, od = 1e9;
    for (const q of P.peers.values()) { if (!q.g.visible || Math.abs(q.ty - y) >= 2) continue; const d = Math.hypot(q.tx - x, q.tz - z); if (d < 1 && d < od) { od = d; occ = q; } }
    if (!occ) return null;
    const ox = occ.tx, oz = occ.tz, oy = occ.ty;
    // 1.15.93 : toute arrivee (region, lien, portail, Aller a, Rejoindre) prend la place la plus proche du point situe 1,5 m DEVANT l'occupant (son tyaw) : avant, la place
    // la plus proche du point demande, qui est a moins d'un metre de l'occupant (souvent sur lui) : toutes les places d'un anneau a peu pres a egale distance, la premiere
    // (a l'est) gagnait et on arrivait souvent dans son dos ; dodgeNow tourne ensuite l'arrivant vers lui : face a face
    const px = ox - Math.sin(occ.tyaw) * 1.5, pz = oz - Math.cos(occ.tyaw) * 1.5;
    for (const r of [1.5, 2.0, 3.0]) {
      const n = 16, found = [];
      for (let i = 0; i < n; i++) {
        const a = i / n * Math.PI * 2, cx = ox + Math.cos(a) * r, cz = oz + Math.sin(a) * r;
        if (G.tiled && G.pending(cx, cz)) continue;
        const g = G.ground(cx, cz, y + 1);
        if (g === null || Math.abs(g - y) > 1) continue;
        if (G.wall(ox, oy + 0.9, oz, Math.cos(a), Math.sin(a), r + 0.3)) continue;
        if (peerNear(cx, g, cz, 1, 2)) continue;
        found.push({ x: cx, y: g, z: cz, r, dp: Math.hypot(cx - px, cz - pz), dy: Math.abs(g - y) });
      }
      if (found.length) { found.sort((p, q) => (p.dp - q.dp) || (p.dy - q.dy)); return found[0]; }
    }
    return null;
  }
  function dodgeNow() {
    const x0 = W.pos.x, z0 = W.pos.z, s = dodgeSpot(x0, W.pos.y, z0);
    if (!s) return false;
    W.pos.set(s.x, s.y, s.z); W.spawn.copy(W.pos);
    let near = null, nd = 4;
    for (const q of P.peers.values()) { if (!q.g.visible) continue; const d = Math.hypot(q.tx - s.x, q.tz - s.z); if (d < nd) { nd = d; near = q; } }
    if (near) { W.yaw = W.tyaw = Math.atan2(-(near.tx - s.x), -(near.tz - s.z)); W.pitch = 0; }
    console.log(tr('core.dodge.log', (Math.round(Math.hypot(s.x - x0, s.z - z0) * 10) / 10).toFixed(1), s.r.toFixed(1)));
    return true;
  }
  function dodgeApply() {
    DODGE.pending = null;
    if (!cfg.presenceUrl) return;
    if (P.ws && P.ws.readyState === 1 && P.id) dodgeNow();
    else DODGE.pending = { x: W.pos.x, y: W.pos.y, z: W.pos.z, t: performance.now() };
  }
  function dodgeWelcome() {
    const d = DODGE.pending; DODGE.pending = null;
    if (d && walking && W.grid && performance.now() - d.t < 20000 && Math.hypot(W.pos.x - d.x, W.pos.y - d.y, W.pos.z - d.z) <= 0.3) { dodgeNow(); dirty = true; }
  }
  function walkStart(opts) {
    if (!model || walking) return walking;
    // v33 : F sans point demandé démarre à l'arrivée « default » tant que la cible n'a pas bougé (sinon à la cible, comme avant)
    if (!opts && home && home.forF && Math.hypot(controls.target.x - home.pos[0], controls.target.z - home.pos[2]) < 0.05) opts = { pos: home.pos, yaw: home.yaw };
    if (TL.on) {
      // la promenade attend que la tuile sous l'avatar soit prête (F de nouveau : annuler)
      const at = (opts && opts.pos) ? { x: opts.pos[0], z: opts.pos[2] } : { x: controls.target.x, z: controls.target.z };
      if (TG.pending(at.x, at.z)) { TL.pending = { kind: 'walk', opts, at, t0: TL.pending ? TL.pending.t0 : (TL.anchor ? TL.anchor.t0 : performance.now()) }; markWait(at.x, at.z); tilesUpdate(TL.waitT); return false; }
      TL.pending = null; TL.forced = null; releaseAnchor();
    }
    W.grid = withSolids(TL.on ? TG : buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore)));
    W.saved = { pos: camera.position.clone(), target: controls.target.clone(), fov: camera.fov };
    const t = (opts && opts.pos) ? new THREE.Vector3().fromArray(opts.pos) : controls.target, fx = t.x - camera.position.x, fz = t.z - camera.position.z;
    W.yaw = (opts && Number.isFinite(opts.yaw)) ? opts.yaw : (Math.hypot(fx, fz) > 1e-3 ? Math.atan2(-fx, -fz) : 0);
    W.pitch = 0; W.tyaw = W.yaw; W.tpitch = 0; W.run.clear(); W.upT = 0; W.runOn = false;
    let g = W.grid.ground(t.x, t.z, t.y + 2);
    if (g === null) g = solHaut(t.x, t.y, t.z);
    W.pos.set(t.x, g === null ? t.y : g, t.z); W.spawn.copy(W.pos);
    dodgeApply();
    W.vy = 0; W.grounded = true; W.keys.clear(); W.drag = false; W.fly = false; W.flyFloor = undefined; W.view = 'fps'; W.mouseFree = false;
    controls.enabled = false;
    camera.fov = 70; camera.updateProjectionMatrix();
    camera.rotation.order = 'YXZ';
    walking = true;
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    zoneInside.clear(); nearZone = null;
    for (const z of zones) if (zoneEntrant(z) && z.trigger !== 'click' && !zoneOff(z) && zoneDist(z).d <= actR(z)) zoneInside.add(z.id);
    walkStep(0); dirty = true;
    tpsTri();
    presenceEnter();
    if (onWalk) onWalk(true);
    return true;
  }
  // P (et le bouton) : entre ou sort de la promenade
  function toggleWalk() {
    if (TL.pending) { TL.pending = null; tilesInfo(); return false; }
    return walking ? walkStop() : walkStart();
  }
  // v36 : F (comme P) entre en promenade et en sort, en vue globale comme en promenade, y compris pendant l'attente d'une tuile (annule) ; le vol se bascule avec Début ou le bouton
  function pressF() { return toggleWalk(); }
  function walkStop() {
    if (!walking) return;
    if (DRIVE.on) { DRIVE.on = false; DRIVE.v = 0; W.tdist = DRIVE.tdist0; driveOff(); }   // 1.15.19
    if (CARRY.node) carryDrop(true);   // 1.15.16 : quitter la promenade pose l'objet pris
    seatOff(false); murSet(false); walking = false; W.keys.clear(); W.drag = false; W.fly = false; W.view = 'fps'; W.runLatch = false; updateSelf();
    if (document.pointerLockElement === dom && document.exitPointerLock) document.exitPointerLock();
    camera.rotation.order = 'XYZ';
    camera.fov = W.saved.fov; camera.updateProjectionMatrix();
    // v31 : la cible de la vue globale (cercle d'atterrissage) passe au sol sous l'avatar ; la caméra garde le décalage (distance et direction)
    // qu'elle avait avant l'entrée en promenade. En mode tuiles le chargeur suit cette cible : les tuiles autour de l'avatar restent.
    const off = W.saved.pos.clone().sub(W.saved.target);
    let gy = W.grid ? W.grid.ground(W.pos.x, W.pos.z, W.pos.y + 2) : null;
    if (gy === null) gy = W.pos.y;
    controls.target.set(W.pos.x, gy, W.pos.z);
    camera.position.copy(controls.target).add(off);
    controls.enabled = true; controls.update();
    landKey = '';
    W.grid = null; dirty = true;
    zoneInside.clear(); if (nearZone) { nearZone = null; if (onNear) onNear(null); }
    castReset(); audioReset();
    DODGE.pending = null;
    presenceLeave();
    if (zoneLabs.length) zoneLabelTick();
    if (onWalk) onWalk(false);
  }

  // 1.16.15 : rien sous le point demande : la surface la plus haute au-dessus, d'abord a moins de 300 m : une plate-forme en altitude ne prend pas l'arrivee du sol
  const solHaut = (x, y, z) => { const g = W.grid.ground(x, z, y + 300); return g === null ? W.grid.ground(x, z, 1e6) : g; };
  // téléportation dans la même région (portail interne) : pose l'avatar en pos/yaw sans quitter la promenade
  function teleportTo(pos, yaw, suite) {   // suite : fin d'un saut qui attendait sa tuile (deja annonce)
    if (!model) return false;
    if (!walking) return walkStart({ pos, yaw });
    if (suite && tpsMort(pos)) { if (onCarry) onCarry('tpvide', ''); return false; }   // 1.16.28 : la tuile attendue n'a rien sous cette arrivee
    seatOff(false); if (!suite) jumpFrom(W.pos.toArray(), W.yaw);
    const x = pos[0], y = pos[1], z = pos[2];
    if (TL.on && TG.pending(x, z)) { TL.pending = { kind: 'tp', pos, yaw, at: { x, z }, t0: TL.pending ? TL.pending.t0 : performance.now() }; markWait(x, z); tilesUpdate(TL.waitT); return true; }
    let g = W.grid.ground(x, z, y + 2);
    if (g === null) g = solHaut(x, y, z);
    W.pos.set(x, g === null ? y : g, z); W.spawn.copy(W.pos);
    dodgeApply();
    if (Number.isFinite(yaw)) { W.yaw = yaw; W.tyaw = yaw; }
    W.pitch = 0; W.vy = 0; W.grounded = true;
    zoneInside.clear(); nearZone = null; if (onNear) onNear(null);
    for (const q of zones) if (zoneEntrant(q) && q.trigger !== 'click' && !zoneOff(q) && zoneDist(q).d <= actR(q)) zoneInside.add(q.id);
    walkStep(0); dirty = true;
    return true;
  }
  // 1.16.14 : #look=x,y,z : pose l'avatar la ou l'on voit ce point, a quelques metres, tourne vers lui, et montre le point 20 s par une fleche visible a travers les murs. Rend faux tant que
  // le sol d'autour n'est pas charge ; vrai une fois fait (sans place degagee : l'avatar reste ou le lien l'a mis, la fleche est montree quand meme)
  let lookMark = null;
  // place degagee autour du point T d'ou on le voit : angles essayes a partir de a0, sol a bas metres au plus sous le point ; n < 10 : on le voit
  function vueDe(T, a0, bas) {
    const G = W.grid, e = new THREE.Vector3(), r = new THREE.Raycaster(); let best = null;
    for (const d of [3, 4.5, 2]) for (let i = 0; i < 12; i++) {
      const a = a0 + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * Math.PI / 6, x = T.x + Math.sin(a) * d, z = T.z + Math.cos(a) * d, g = G.ground(x, z, T.y + 1.5); if (g === null || g < T.y - bas) continue;
      let n = 0; for (let k = 0; k < 8; k++) if (G.wall(x, g + 1, z, Math.sin(k * Math.PI / 4), Math.cos(k * Math.PI / 4), 0.45)) n += 3;      // coince contre quelque chose
      const der = G.wall(x, g + 1.6, z, Math.sin(a), Math.cos(a), 2.5); if (der) n += 1;                                            // pas de recul pour la camera
      e.set(x, g + yeux(), z); const l = e.distanceTo(T); r.set(e, T.clone().sub(e).normalize()); r.near = 0.05; r.far = l;
      const h = r.intersectObject(model, true).find(q => q.object.isMesh && visibleUp(q.object)); if (h && h.distance < l - 1) n += 10;   // quelque chose cache le point (l'objet lui-meme : a 1 m au plus)
      n += Math.abs(g + 1 - T.y) * 0.3 + i * 0.02 + (d === 3 ? 0 : 0.5); if (!best || n < best.n) best = { n, x, g, z };
    }
    return best;
  }
  function lookAtPoint(t) {
    const G = W.grid; if (!model || !walking || !G || !Array.isArray(t) || t.length !== 3 || !t.every(Number.isFinite)) return false;
    if (G.pending && G.pending(t[0], t[2])) return false;
    const T = new THREE.Vector3(t[0], t[1] + 0.3, t[2]), best = vueDe(T, 0, 5);
    if (best && best.n < 10) { W.pos.set(best.x, best.g, best.z); W.spawn.copy(W.pos); W.yaw = W.tyaw = Math.atan2(best.x - T.x, best.z - T.z); W.pitch = 0; W.vy = 0; W.grounded = true; walkStep(0); }
    if (lookMark) scene.remove(lookMark);
    const m = lookMark = new THREE.Group(), c = (s, col, o) => { const q = new THREE.Mesh(new THREE.ConeGeometry(0.16 * s, 0.45 * s, 4), new THREE.MeshBasicMaterial({ color: col, depthTest: false, transparent: true, toneMapped: false, fog: false })); q.rotation.x = Math.PI; q.renderOrder = o; q.raycast = () => {}; m.add(q); };
    c(1.35, 0x000000, 998); c(1, 0xffffff, 999); m.name = 'lookMark'; m.position.set(t[0], t[1] + 1.3, t[2]); scene.add(m); dirty = true;
    setTimeout(() => { if (lookMark === m) { scene.remove(m); lookMark = null; dirty = true; } }, 20000);
    return true;
  }
  // v46 : vue globale pas à pas (flèches à l'écran) : fwd, side, dir dans [-1, 1], dt en secondes. Le pas suit la distance de la caméra à la cible
  // (60 % de cette distance par seconde, 2 m au moins) ; tourner : 1,2 rad/s autour de la cible (gauche = sens inverse des aiguilles vu d'en haut) ;
  // rapprocher / éloigner : facteur e^(1,2 dt), dans les bornes d'OrbitControls. Sans effet en promenade.
  function globalMove(fwd, side, dt) {
    if (walking || !Number.isFinite(dt) || dt <= 0) return false;
    const off = camera.position.clone().sub(controls.target), d = off.length();
    const f = new THREE.Vector3(-off.x, 0, -off.z); if (f.lengthSq() < 1e-9) f.set(0, 0, -1); f.normalize();
    const r = new THREE.Vector3(-f.z, 0, f.x), step = Math.max(2, d) * 0.6 * Math.min(dt, 0.25);
    const m = f.multiplyScalar((fwd || 0) * step).add(r.multiplyScalar((side || 0) * step));
    camera.position.add(m); controls.target.add(m); controls.update(); landKey = ''; dirty = true;
    return true;
  }
  function globalTurn(dir, dt) {
    if (walking || !Number.isFinite(dt) || dt <= 0) return false;
    const off = camera.position.clone().sub(controls.target).applyAxisAngle(new THREE.Vector3(0, 1, 0), (dir || 0) * 1.2 * Math.min(dt, 0.25));
    camera.position.copy(controls.target).add(off); controls.update(); dirty = true;
    return true;
  }
  function globalZoom(dir, dt) {
    if (walking || !Number.isFinite(dt) || dt <= 0) return false;
    const off = camera.position.clone().sub(controls.target), d = off.length() || 1;
    const nd = Math.max(controls.minDistance, Math.min(controls.maxDistance, d * Math.exp((dir || 0) * 1.2 * Math.min(dt, 0.25))));
    camera.position.copy(controls.target).add(off.multiplyScalar(nd / d)); controls.update(); dirty = true;
    return true;
  }
  // v33 : aller à un point (champ « Aller à », retour à l'arrivée) : en promenade, téléportation (attend la tuile, « Chargement du sol… ») ;
  // en vue globale, la cible se déplace (la caméra la suit, avec le même décalage) et le chargeur de tuiles aussi
  function goTo(pos, yaw) {
    if (!model || !Array.isArray(pos) || pos.length < 3 || !pos.every(Number.isFinite)) return false;
    if (walking) return teleportTo(pos.slice(0, 3), yaw);
    const d = new THREE.Vector3().fromArray(pos).sub(controls.target);
    camera.position.add(d); controls.target.add(d); controls.update();
    landKey = ''; dirty = true;
    if (TL.on) { TL.forced = { x: pos[0], z: pos[2] }; TL.forcedUntil = performance.now() + 15000; tilesUpdate(performance.now()); }
    return true;
  }
  const returnHome = () => (home ? goTo(home.pos, home.yaw) : false);
  // v34 : souris libre (le pointeur vient d'être libéré en promenade : Échap, perte de focus). Après la v52, un clic, un double-clic ou un clic sur une zone
  // ne capturent JAMAIS la souris : la capture est volontaire (touche G, bouton « Capturer la souris »). L'état « libre » ne sert plus qu'à l'afficher.
  function grabMouse() {
    if (!walking) return false;
    W.mouseFree = false;
    try { const p = dom.requestPointerLock(); if (p && p.catch) p.catch(() => {}); } catch (_) {}
    if (onMouse) onMouse(mouseState());
    return true;
  }
  // après la v52 : la touche G BASCULE (capture si la souris est libre, libère si elle est capturée) ; le bouton « Capturer la souris » ne fait que capturer
  // (un pointeur verrouillé ne peut rien cliquer). exitPointerLock déclenche pointerlockchange : l'état « libre » et l'interface suivent.
  function toggleMouse() {
    if (!walking) return false;
    if (document.pointerLockElement === dom) { try { document.exitPointerLock(); } catch (_) {} return true; }
    return grabMouse();
  }
  const mouseState = () => (document.pointerLockElement === dom ? 'captured' : (W.mouseFree ? 'free' : 'idle'));
  document.addEventListener('pointerlockchange', () => {
    if (!walking) return;   // sortie de promenade : walkStop libère le pointeur lui-même
    W.mouseFree = document.pointerLockElement !== dom;
    if (onMouse) onMouse(mouseState());
  });
  const typing = e => { const n = e.target && e.target.tagName; return n === 'INPUT' || n === 'TEXTAREA' || n === 'SELECT'; };
  // 1.15.40 : une case, un bouton radio ou un curseur coché à la souris ne garde pas le focus : sinon typing() bloquerait les touches de la promenade (U, J, Y, flèches...) ; au clavier (Tab puis Espace), le focus reste
  if (!window.__w3dBlurCk) { window.__w3dBlurCk = true; document.addEventListener('change', e => { const t = e.target; if (!t || t.tagName !== 'INPUT' || !['checkbox', 'radio', 'range'].includes(t.type)) return; let kb = false; try { kb = t.matches(':focus-visible'); } catch (x) {} if (!kb) t.blur(); }, true); }
  const MOVE_KEYS = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyC', 'PageUp', 'PageDown', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'ShiftLeft', 'ShiftRight']);
  const RUN_TAP = new Set(['KeyW', 'KeyS', 'ArrowUp', 'ArrowDown']);
  window.addEventListener('keydown', e => {
    if (!walking || typing(e)) return;
    if (e.code === 'AltLeft' || e.code === 'AltRight') { e.preventDefault(); return; }   // Alt seul n'ouvre pas le menu du navigateur
    if (e.repeat) return;
    const mod = e.ctrlKey || e.metaKey || e.altKey;
    if (e.code === 'Home' && (canFly() || W.fly || DRIVE.fly)) { toggleFly(); e.preventDefault(); }
    else if (e.code === 'End' && !mod) { orbRend(); recenterCam(); e.preventDefault(); }
    else if (e.code === 'KeyV' && !mod) cycleView();
    else if (keyChar(e) === 'm' && !mod) setView(W.view === 'tps' ? 'fps' : 'tps');   // v36 : reconnue par la lettre imprimée (« m »), pas par la place de la touche ; v35 : M bascule vue subjective / troisième personne (Ctrl+M : carte des mondes)
    else if (e.code === 'KeyG' && !mod) toggleMouse();
  });
  window.addEventListener('keydown', e => { if (!walking || typing(e) || !MOVE_KEYS.has(e.code) || e.metaKey || e.altKey || (e.ctrlKey && e.code === 'KeyC')) return;   // 1.15.180 : Ctrl+C toujours libre (copie), C ne sert pas au precis   // 1.15.126 : Ctrl + fleches / lettres = precis   // v34 : Ctrl+C copie (le texte de l'aide est sélectionnable)
    const c = e.code;
    if (ORB.back && MOVE_DIR[c]) { const assis = !!W.seat; orbRend(); if (assis) { e.preventDefault(); return; } }   // 1.16.81 : il marche : la camera revient a lui ; assis, la premiere touche ramene seulement la vue
    if (AJ.open && W.seat && W.view !== 'free' && c !== 'ArrowLeft' && c !== 'ArrowRight' && MOVE_DIR[c]) { const d = MOVE_DIR[c]; ajBouge(d[0], d[1], d[2], e.ctrlKey ? 0.01 : 0); e.preventDefault(); return; }   // 1.16.46 : pave ouvert : les touches deplacent l'avatar sur son siege
    if (W.seat && W.view !== 'free' && c !== 'ArrowLeft' && c !== 'ArrowRight' && !/^(Shift|Control)/.test(c)) W.seat.up = true;   // 1.16.10 : un appui bref suffit pour se lever
    if (e.ctrlKey) W.preciseCtrl = true;
    if (zedKeys()) {   // 1.17.11
      if (e.ctrlKey || ZED.fin) { const d = MOVE_DIR[c]; if (d) zedStep(d[0], d[1], d[2], 0.01); } else W.keys.add(c);
      e.preventDefault(); return;
    }
    if (CARRY.node && CARRY.free && !DRIVE.on && W.view !== 'free') {   // 1.15.181 : deplacement libre (U)
      if (e.ctrlKey || CARRY.precise) { const d = MOVE_DIR[c]; if (d) moveStep(d[0], d[1], d[2], 0.01); }   // 1 cm par appui (repetition du clavier comprise)
      else W.keys.add(c);
      e.preventDefault(); return;
    }
    if (DRIVE.on && e.shiftKey && driveGears() && (c === 'ArrowRight' || c === 'ArrowLeft' || c === 'KeyD' || c === 'KeyA')) { if (!e.repeat) driveGear(c === 'ArrowRight' || c === 'KeyD' ? 1 : -1); e.preventDefault(); return; }   // 1.16.30 : rapports du vehicule, comme dans Second Life
    if (c === 'Space' && !W.fly && !e.ctrlKey) W.jumpReq = true;
    if (!e.repeat) {
      const now = performance.now();
      if (!e.ctrlKey && RUN_TAP.has(c)) { if (W.tap[c] !== undefined && now - W.tap[c] < 300) W.run.add(c); W.tap[c] = now; }   // v35 : double appui rapide = course
      if (c === 'PageUp' && !e.ctrlKey && !W.fly && W.view !== 'free') W.jumpReq = true;   // appui bref au sol = saut (maintenu plus de 0,4 s : décollage)
    }
    W.keys.add(c); e.preventDefault(); });
  window.addEventListener('keyup', e => { W.keys.delete(e.code); W.run.delete(e.code); if (e.code === 'ControlLeft' || e.code === 'ControlRight') W.preciseCtrl = false; if (e.code === 'AltLeft' || e.code === 'AltRight') ORB.p = undefined; if (walking && (e.code === 'AltLeft' || e.code === 'AltRight')) e.preventDefault(); });
  window.addEventListener('blur', () => { W.keys.clear(); W.run.clear(); W.preciseCtrl = false; });
  // 1.16.54 : camera libre, Alt + glisser : la camera tourne autour du point clique, qui reste sous le pointeur ; ORB.p : ce point, null : rien sous le pointeur (l'avatar, ou l'objet en main), undefined : a chercher
  // 1.16.81 : comme dans OpenSim, Alt + clic centre la vue sur le point clique, depuis n'importe quelle vue (la camera quitte alors l'avatar : ORB.back = la vue a rendre des qu'il marche) ;
  // ORB.f : ce point, garde apres le geste ; ORB.c : la vue glisse encore vers lui
  const ORB = { f: null, c: false, back: null, p: undefined, o: new THREE.Vector3(), a: new THREE.Vector3(), y: new THREE.Vector3(0, 1, 0) };
  function orbPoint(e) {
    ORB.p = null; if (!model) return null; const r = dom.getBoundingClientRect(), locked = document.pointerLockElement === dom;
    camera.updateMatrixWorld(true); tpV.set(locked ? 0 : (e.clientX - r.left) / r.width * 2 - 1, locked ? 0 : -((e.clientY - r.top) / r.height) * 2 + 1); tpRay.setFromCamera(tpV, camera);
    const h = tpRay.intersectObjects(rayModels(), true).find(x => x.object.isMesh && x.object.visible && visibleUp(x.object)); const moi = h && selfAv && selfAv.visible && W.view !== 'fps' ? tpRay.intersectObject(selfAv, true).find(x => x.object.isMesh && x.object.visible) : null;
    if (h && !(moi && moi.distance < h.distance)) ORB.p = h.point.clone(); return ORB.p;
  }
  function orbTurn(mx, my) {   // rotation d'un bloc autour du point : place et regard ensemble, le point ne bouge pas a l'ecran
    const p1 = Math.max(-1.45, Math.min(1.45, W.cpitch - my * 0.0022)), dp = p1 - W.cpitch, dy = -mx * 0.0022;
    ORB.o.copy(W.cam).sub(ORB.p).applyAxisAngle(ORB.a.set(Math.cos(W.cyaw), 0, -Math.sin(W.cyaw)), dp).applyAxisAngle(ORB.y, dy); W.cyaw += dy; W.cpitch = p1; W.cam.copy(ORB.p).add(ORB.o);
    const G = W.grid; if (G && (G.count > 0 || G.tiled)) { const g = floorAt(G, W.cam.x, W.cam.z, W.cam.y); if (g !== null && W.cam.y < g + 0.3) W.cam.y = g + 0.3; }
    walkStep(0); dirty = true;
  }
  function orbVise(e) {   // le point sous le pointeur devient le centre de la vue ; sur l'avatar ou dans le vide : rien, on reste autour de l'avatar
    if (DRIVE.on || !orbPoint(e)) return false; const v = W.view; if (v !== 'free') { setView('free'); ORB.back = v; }
    ORB.f = ORB.p.clone(); ORB.c = true; dirty = true; return true;
  }
  function orbTick(dt) {   // la vue glisse vers le point vise, en un tiers de seconde environ
    if (!ORB.c) return; if (!ORB.f || W.view !== 'free') { ORB.c = false; return; } if (!(dt > 0)) return;
    const x = ORB.f.x - W.cam.x, y = ORB.f.y - W.cam.y, z = ORB.f.z - W.cam.z, l = Math.hypot(x, y, z); if (l < 1e-3) { ORB.c = false; return; }
    const a = Math.atan2(-x, -z) - W.cyaw, da = Math.atan2(Math.sin(a), Math.cos(a)), dp = Math.max(-1.45, Math.min(1.45, Math.asin(y / l))) - W.cpitch, k = 1 - Math.exp(-dt * 12);
    if (Math.abs(da) + Math.abs(dp) < 0.002) { W.cyaw += da; W.cpitch += dp; ORB.c = false; } else { W.cyaw += da * k; W.cpitch += dp * k; } dirty = true;
  }
  const camLoin = () => (ORB.f ? ORB.f.distanceTo(W.cam) : Math.hypot(W.cam.x - W.pos.x, W.cam.y - (W.pos.y + yeux()), W.cam.z - W.pos.z));   // 1.16.81 : vitesses de la camera libre : d'apres le point vise s'il y en a un, sinon l'avatar
  function orbRend() { const v = ORB.back; if (!v || W.view !== 'free' || !walking) return false; ORB.back = null; setView(v); return true; }
  dom.addEventListener('mousedown', e => { if (walking) { W.drag = true; W.moved = false; if (e.altKey && e.button === 0) orbVise(e); else ORB.p = undefined; } });
  window.addEventListener('mouseup', () => { W.drag = false; });
  window.addEventListener('mousemove', e => {
    if (!walking || !(W.drag || document.pointerLockElement === dom)) return;
    if (W.drag && (e.movementX || e.movementY)) W.moved = true;
    if (W.view === 'free' && e.altKey) {   // v35 : Alt + glisser : la caméra orbite ; sans rien sous le pointeur, autour de l'avatar en gardant sa distance, le regard sur lui
      if (ORB.p === undefined) orbPoint(e);
      if (ORB.p) { orbTurn(e.movementX || 0, e.movementY || 0); return; }
      const mv = CARRY.node && CARRY.free && !DRIVE.on;   // 1.15.182 : objet en deplacement libre : la camera tourne autour de son centre
      const ex = mv ? CARRY.fx : W.pos.x, ey = mv ? CARRY.fy + CARRY.cyOff : W.pos.y + yeux(), ez = mv ? CARRY.fz : W.pos.z;
      let ox = W.cam.x - ex, oy = W.cam.y - ey, oz = W.cam.z - ez; const d = Math.hypot(ox, oy, oz) || 1;
      let az = Math.atan2(ox, oz) - (e.movementX || 0) * 0.0022, el = Math.max(-1.45, Math.min(1.45, Math.asin(oy / d) + (e.movementY || 0) * 0.0022));
      W.cam.set(ex + d * Math.cos(el) * Math.sin(az), ey + d * Math.sin(el), ez + d * Math.cos(el) * Math.cos(az));
      const G = W.grid; if (G && (G.count > 0 || G.tiled)) { const g = floorAt(G, W.cam.x, W.cam.z, W.cam.y); if (g !== null && W.cam.y < g + 0.3) W.cam.y = g + 0.3; }
      const fx = ex - W.cam.x, fy = ey - W.cam.y, fz = ez - W.cam.z, fl = Math.hypot(fx, fy, fz) || 1;
      W.cyaw = Math.atan2(-fx, -fz); W.cpitch = Math.asin(fy / fl);
      walkStep(0); dirty = true;
      return;
    }
    lookBy(e.movementX || 0, e.movementY || 0);
  });
  // v46 : regard (souris, doigt) : mx, my en pixels de déplacement de la souris ; caméra libre, troisième personne (orbite autour de l'avatar), subjective
  function lookBy(mx, my) {
    if (DRIVE.on && W.view === 'fps') {   // 1.15.22 : vue avant au volant : regarder autour sans braquer
      DRIVE.look = Math.max(-2.6, Math.min(2.6, DRIVE.look - mx * 0.0022));
      W.pitch = Math.max(-1.45, Math.min(1.45, W.pitch - my * 0.0022));
      return;
    }
    if (W.view === 'free') {
      if (mx || my) { ORB.c = false; ORB.f = null; }   // 1.16.81 : on regarde ailleurs : le point vise est oublie
      W.cyaw -= mx * 0.0022;
      W.cpitch = Math.max(-1.45, Math.min(1.45, W.cpitch - my * 0.0022));
      return;
    }
    if (W.view === 'tps') {   // v35 : la souris fait orbiter la caméra autour de l'avatar sans le tourner
      W.tyaw -= mx * 0.0022;
      W.tpitch = Math.max(-1.45, Math.min(1.45, W.tpitch - my * 0.0022));
      return;
    }
    W.yaw -= mx * 0.0022;
    W.pitch = Math.max(-1.45, Math.min(1.45, W.pitch - my * 0.0022));
  }
  // v46 : écran tactile en promenade : un doigt qui glisse sur la scène fait regarder (on tire le décor : doigt vers la droite, regard vers la gauche) ;
  // un seul doigt suivi ; les gestes de la vue globale restent ceux d'OrbitControls
  let touchLook = null;
  dom.addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && walking && !touchLook) touchLook = { id: e.pointerId, x: e.clientX, y: e.clientY }; });
  dom.addEventListener('pointermove', e => {
    if (!touchLook || e.pointerId !== touchLook.id) return;
    if (!walking) { touchLook = null; return; }
    const dx = e.clientX - touchLook.x, dy = e.clientY - touchLook.y; touchLook.x = e.clientX; touchLook.y = e.clientY;
    if (dx || dy) { W.moved = true; lookBy(-dx * 1.6, -dy * 1.6); dirty = true; }
  });
  for (const ev of ['pointerup', 'pointercancel']) dom.addEventListener(ev, e => { if (touchLook && e.pointerId === touchLook.id) touchLook = null; });
  // v35 : molette en promenade. Caméra libre : avance / recule la caméra le long du regard (pas = 15 % de la distance à l'avatar, 0,5 à 20 m) ;
  // troisième personne : règle la distance de la caméra (1 à 30 m) ; vue subjective : rien. La page ne défile pas.
  window.addEventListener('wheel', e => {
    if (!walking) return;
    const t = e.target;
    if (t === dom || t === document.body || t === document.documentElement) e.preventDefault();
    if (t !== dom && t !== document.body && t !== document.documentElement) return;
    const sgn = Math.sign(e.deltaY); if (!sgn) return;
    // 1.15.182 : la molette reste a la camera meme avec un objet en main (avant : 1.15.17, elle tournait l'objet) ; tourner : boutons du pave
    if (DRIVE.on && W.view === 'fps') {   // 1.15.23 : vue avant : molette vers soi = la camera recule le long de l'objet, vers l'avant = elle avance (au plus 3 m devant le nez)
      const D = DRIVE, st = Math.max(0.3, 0.1 * (D.ef + D.eb));
      D.fwd = Math.max(-(D.ef + D.eb), Math.min(3, D.fwd - sgn * st));
      walkStep(0); dirty = true; return;
    }
    if (e.altKey && !DRIVE.on && !(W.view === 'free' && ORB.f)) orbVise(e);   // 1.16.81 : Alt + molette sans point vise : celui qui est sous le pointeur
    if (W.view === 'tps') { if (DRIVE.on) W.tdist = Math.max(1, Math.min(30, W.tdist * (sgn > 0 ? 1.15 : 1 / 1.15))); else setTpsDist(W.tdist * (sgn > 0 ? 1.15 : 1 / 1.15)); walkStep(0); dirty = true; }   // 1.15.22 : au volant la distance n'est pas memorisee
    else if (W.view === 'free' && e.altKey && ORB.f) {   // 1.16.54 : Alt + molette : vers le point vise, 15 % de sa distance par cran, a 20 cm au plus pres
      const d = ORB.f.distanceTo(W.cam), k = Math.max(0.2, d * (sgn > 0 ? 1.15 : 1 / 1.15)) / (d || 1); W.cam.sub(ORB.f).multiplyScalar(k).add(ORB.f);
      const G = W.grid; if (G && (G.count > 0 || G.tiled)) { const g = floorAt(G, W.cam.x, W.cam.z, W.cam.y); if (g !== null && W.cam.y < g + 0.3) W.cam.y = g + 0.3; }
      walkStep(0); dirty = true;
    }
    else if (W.view === 'free') {
      const dd = camLoin();
      const step = Math.max(0.5, Math.min(20, 0.15 * dd)) * -sgn;
      const cp = Math.cos(W.cpitch), sp = Math.sin(W.cpitch), sy = Math.sin(W.cyaw), cy = Math.cos(W.cyaw);
      const G = W.grid, hasGround = G && (G.count > 0 || G.tiled);
      const nx = W.cam.x - sy * cp * step, nz = W.cam.z - cy * cp * step;
      if (hasGround && G.tiled && G.pending(nx, nz)) markWait(nx, nz);
      else { W.cam.x = nx; W.cam.z = nz; W.cam.y += sp * step; }
      if (hasGround) { const g = floorAt(G, W.cam.x, W.cam.z, W.cam.y); if (g !== null && W.cam.y < g + 0.3) W.cam.y = g + 0.3; }
      walkStep(0); dirty = true;
    }
  }, { passive: false });
  // téléportation : double-clic (ou double-clic au centre si la souris est capturée)
  const tpRay = new THREE.Raycaster(), tpV = new THREE.Vector2();
  function walkTeleport(nx, ny) {
    if (!model || !walking) return false;
    camera.updateMatrixWorld(true);
    tpV.set(nx, ny);
    tpRay.setFromCamera(tpV, camera);
    const tokens = parseIgnore(cfg.walkIgnore);
    for (const h of tpRay.intersectObjects(rayModels(), true)) {   // 1.12.39 : + les modeles solid des zones
      const o = h.object;
      if (!o.isMesh || !o.visible || !visibleUp(o)) continue;   // 1.15.195 : + ancetres caches
      const m = Array.isArray(o.material) ? o.material[h.face ? h.face.materialIndex : 0] : o.material;
      if (m && (isFoliageName(m.name) || nameHas(m.name, tokens))) continue;
      let skip = false;
      if (tokens.length) for (let p = o; p; p = p.parent) if (nameHas(p.name, tokens)) { skip = true; break; }
      if (skip) continue;
      const n = h.face ? h.face.normal.clone().transformDirection(o.matrixWorld) : new THREE.Vector3(0, 1, 0);
      if (n.dot(tpRay.ray.direction) > 0) n.negate();
      let x = h.point.x, z = h.point.z; const y = h.point.y;
      if (n.y < 0.5) { const hl = Math.hypot(n.x, n.z) || 1; x += n.x / hl * 0.5; z += n.z / hl * 0.5; } // mur : on se place devant
      if (W.grid && W.grid.tiled && W.grid.pending(x, z)) { markWait(x, z); return false; }
      const g = W.grid ? W.grid.ground(x, z, y + STEP_UP + 0.05) : null;
      jumpFrom(W.pos.toArray(), W.yaw);
      W.pos.set(x, g === null ? y : g, z); W.vy = 0; W.grounded = true;
      dom.style.transition = 'opacity .12s'; dom.style.opacity = '0.35';
      setTimeout(() => { dom.style.opacity = '1'; }, 120);
      dirty = true;
      return true;
    }
    return false;
  }
  // 1.15.195 : un mesh dont un ancetre est cache (objet efface, groupe) n'est pas pointable : le raycaster ignore la visibilite, et seul le mesh etait teste
  function visibleUp(o) { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; }
  // nom de l'élément visé (clic simple)
  function pickNdc(nx, ny, add) {
    if (!model) return null;
    camera.updateMatrixWorld(true);
    tpV.set(nx, ny); tpRay.setFromCamera(tpV, camera);
    PICK.node = null;
    if (add) FINE = true;
    for (const h of tpRay.intersectObject(model, true)) if (h.object.isMesh && h.object.visible && visibleUp(h.object)) {
      const d = describePick(h.object, h.point.toArray(), h.faceIndex);
      if (walking && !zoneEditor) {   // 1.15.112 : menu de l'objet clique (Prendre, Conduire, S'approcher), taille de l'objet entier
        const part = mergedPart(h.object, h.faceIndex), src = part ? part.node : h.object, n = (typeof carryNodeFine === 'function' ? carryNodeFine(src) : carryNodeOf(src));   // 1.15.129 : Element
        PICK.terr = isTerrainObj(src, n); PICK.x = W.pos.x; PICK.z = W.pos.z; PICK.hit = h.object; PICK.src = src;   // 1.15.129 : pour rebasculer Element
        PICK.pt = h.point.clone(); PICK.nr = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld) : new THREE.Vector3(0, 1, 0); PICK.up = h.face ? Math.abs(PICK.nr.y) : 0;   // 1.16.10 : point clique et son inclinaison (1 : horizontal)
        grpClean();   // 1.15.289 : groupe : ajouter ou retirer ; clic simple sur une partie choisie : la bulle du groupe ; ailleurs : nouvelle selection
        if (add && !CARRY.node) { if (PICK.terr) { selDraw(); return null; } grpToggle(n); }
        else if (!(GROUP.length > 1 && GROUP.includes(n))) GROUP = FINE && !PICK.terr ? [n] : [];
        selDraw(); if (add && !GROUP.length) return null;
        PICK.node = GROUP.length && !PICK.terr ? GROUP[0] : n;
        d.carry = carryState(PICK.node, PICK.terr);
      }
      return d;
    }
    if (add) return null;
    if (walking && !zoneEditor && DELETED_NODES.size) {
      let best = null;
      const wasMerged = MERGE.on;
      if (wasMerged) mergeUndo();
      try {
        for (const [ref, root] of DELETED_NODES) {
          if (!root) continue;
          root.traverse(o => {
            if (!o.isMesh) return;
            const changed = [];
            for (let q = o; q; q = q.parent) { if (!q.visible) { changed.push(q); q.visible = true; } if (q === model) break; }
            try { const h = tpRay.intersectObject(o, false)[0]; if (h && (!best || h.distance < best.distance)) best = { hit: h, ref, root }; } catch (e) {}
            for (const q of changed) q.visible = false;
          });
        }
      } finally { if (wasMerged) mergeApply(); }
      if (best) {
        const h = best.hit, d = describePick(h.object, h.point.toArray(), h.faceIndex), n = best.root;
        if (!GROUP.includes(n)) GROUP = [n]; selDraw();   // 1.15.289 : groupe efface : un clic a sa place le propose en entier
        PICK.node = GROUP[0]; PICK.terr = false; PICK.x = W.pos.x; PICK.z = W.pos.z; PICK.hit = h.object; PICK.src = n;
        d.carry = carryState(PICK.node, false) || { state: 'deleted' };
        d.carry.state = 'deleted';
        return d;
      }
    }
    if (GROUP.length) { GROUP = []; selDraw(); }
    return null;
  }
  function doPick(e, locked, add) {
    if (!onPick) return;
    const r = dom.getBoundingClientRect();
    const info = pickNdc(locked ? 0 : (e.clientX - r.left) / r.width * 2 - 1, locked ? 0 : -((e.clientY - r.top) / r.height) * 2 + 1, add);
    onPick(info, locked ? r.left + r.width / 2 : e.clientX, locked ? r.top + r.height / 2 : e.clientY);
  }
  // 1.12.31 : visiteur sous le pointeur (avatar, etiquette de nom ou bulle) : le plus proche, s'il n'est pas cache derriere un element plein
  function peerFromClick(nx, ny) {
    if (!P.peers.size) return null;
    camera.updateMatrixWorld(true);
    tpV.set(nx, ny); tpRay.setFromCamera(tpV, camera);
    let best = null;
    for (const q of P.peers.values()) {
      if (!q.g.visible) continue;
      const h = tpRay.intersectObject(q.g, true).find(x => x.object.visible);
      if (h && (!best || h.distance < best.d)) best = { q, d: h.distance };
    }
    if (!best || best.d > 40) return null;
    if (model) {
      const tokens = parseIgnore(cfg.walkIgnore);
      for (const m of tpRay.intersectObjects(rayModels(), true)) {
        if (m.distance >= best.d - 0.05) break;
        if (m.object.isMesh && m.object.visible && !isIgnoredMesh(m.object, tokens)) return null;
      }
    }
    return best.q;
  }
  const peerScreen = q => { camera.updateMatrixWorld(true); const r = dom.getBoundingClientRect(), p = q.g.position.clone(); p.y += 1; const pr = p.project(camera); return { sx: r.left + (pr.x + 1) / 2 * r.width, sy: r.top + (1 - pr.y) / 2 * r.height, front: pr.z < 1 }; };   // position du corps du visiteur a l'ecran (tests)
  let downPos = null, lastClick = { t: 0, x: 0, y: 0 };
  // 1.15.272 : porte : le clic simple l'ouvre ou la ferme, le clic long (DOOR_LONG ms sans bouger) ouvre la bulle habituelle (Prendre, Effacer...). La minuterie, et non le relachement,
  // ouvre la bulle : au doigt, un appui long ne donne pas toujours de clic. Le clic qui suit est avale.
  const DOOR_LONG = 500; let doorPress = null, doorSwallow = 0, onHold = null, onMark = null;   // 1.16.47 : onHold(x, y) : repere affiche sous le pointeur ; onMark(repere, x, y) : son menu
  const doorPressOff = () => { if (doorPress) { clearTimeout(doorPress.tm); doorPress = null; } };
  const doorNdc = e => { if (document.pointerLockElement === dom) return [0, 0]; const r = dom.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1]; };
  dom.addEventListener('pointerdown', e => {
    downPos = [e.clientX, e.clientY]; doorPressOff(); doorSwallow = 0;
    if (ZED.on) return;   // 1.17.11 : mode « Zones » : ni porte, ni son, ni menu d'objet
    if (onMark && model && !zoneEditor && !linkLock && !e.altKey && !e.shiftKey && !(e.pointerType === 'mouse' && e.button !== 0) && document.pointerLockElement !== dom) {   // 1.16.47 : clic long sur un repere, ou sur le rond ou le cone d'un son
      const x = e.clientX, y = e.clientY; let m = onHold ? onHold(x, y) : null;
      if (!m) { const p = doorNdc(e), z = zoneFromClick(p[0], p[1], walking ? zoneInfoDist() : 0); if (z && sonEff(z)) { const v = markPlace(z); m = markSon({ k: 'sound', n: String(zlabel(z) || z.id).slice(0, 60), p: v.toArray(), d: v.distanceTo(walking ? W.pos : camera.position) }, z); } }
      if (m) { doorPress = { x, y, tm: setTimeout(() => { doorPress = null; doorSwallow = performance.now() + 3000; onMark(m, x, y); }, DOOR_LONG) }; return; }
    }
    if (ajSiege() && walking && !linkLock && !e.altKey && !e.shiftKey && !(e.pointerType === 'mouse' && e.button !== 0)) {   // 1.16.46 : clic long sur son avatar assis ou au volant : le pave de sa place
      const p = doorNdc(e); if (ajClic(p[0], p[1])) { doorPress = { x: e.clientX, y: e.clientY, tm: setTimeout(() => { doorPress = null; if (!ajSiege()) return; doorSwallow = performance.now() + 3000; AJ.open = true; if (onPick) onPick(null, 0, 0); }, DOOR_LONG) }; return; }
    }
    if (!clicNb() || !walking || linkLock || e.altKey || e.shiftKey || ADD || (e.pointerType === 'mouse' && e.button !== 0)) return;
    const locked = document.pointerLockElement === dom, x = e.clientX, y = e.clientY, p = doorNdc(e);
    doorPress = { x, y, tm: setTimeout(() => { doorPress = null; if (!clicAt(p[0], p[1])) return; doorSwallow = performance.now() + 3000; doPick({ clientX: x, clientY: y }, locked); }, DOOR_LONG) };
  });
  dom.addEventListener('pointermove', e => { if (doorPress && Math.hypot(e.clientX - doorPress.x, e.clientY - doorPress.y) >= 6) doorPressOff(); });
  for (const ev of ['pointerup', 'pointercancel']) dom.addEventListener(ev, doorPressOff);
  dom.addEventListener('click', e => {
    if (linkLock) return;   // mode « Lier à un élément » : exclusif, aucun autre clic n'agit
    if (doorSwallow > performance.now()) { doorSwallow = 0; return; }   // 1.15.272 : fin d'un clic long sur une porte
    if (walking && e.altKey) { if (!W.moved && !(W.view === 'free' && ORB.p)) { orbRend(); recenterCam(); } return; }   // v35 : Alt + clic = caméra derrière l'avatar (Alt + glisser : orbite, pas de recentrage)
    const locked = document.pointerLockElement === dom, now = e.timeStamp || performance.now();
    if (walking && !zoneEditor && onPick && (e.shiftKey || ADD)) { if (locked || !W.moved) doPick(e, locked, true); return; }   // 1.15.289 : ajoute la partie au groupe, ou l'en retire ; ni zone, ni porte, ni teleportation
    {
      const rc = dom.getBoundingClientRect();
      const cnx = locked ? 0 : (e.clientX - rc.left) / rc.width * 2 - 1, cny = locked ? 0 : -((e.clientY - rc.top) / rc.height) * 2 + 1;
      const still = !!downPos && Math.hypot(e.clientX - downPos[0], e.clientY - downPos[1]) < 6;
      if (ZED.on && walking) { if (!locked && !still) return; const id = zedPick(cnx, cny); if (id) { zedSel(id); lastClick.t = 0; return; } }   // 1.17.11
      if (!ZED.on && zones.length && onZone && (walking || (still && !zoneEditor))) {
        const zc = zoneFromClick(cnx, cny, walking ? zoneInfoDist() : 0, true);
        if (zc) { fireZone(zc, 'click'); return; }
      }
    }
    if (!walking) {
      const still = !!downPos && Math.hypot(e.clientX - downPos[0], e.clientY - downPos[1]) < 6;
      if (pickOrbit && onPick && still) doPick(e, false);
      return;
    }
    if (now - lastClick.t < 400 && (locked || Math.hypot(e.clientX - lastClick.x, e.clientY - lastClick.y) < 12)) {
      lastClick.t = 0;
      const r = dom.getBoundingClientRect();
      walkTeleport(locked ? 0 : (e.clientX - r.left) / r.width * 2 - 1, locked ? 0 : -((e.clientY - r.top) / r.height) * 2 + 1);
      if (onPick) onPick(null, 0, 0);
      return;
    }
    lastClick = { t: now, x: e.clientX, y: e.clientY };
    if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
    if (ZED.on) return;   // 1.17.11 : le double clic garde la teleportation, le reste attend la fin du mode
    if (onPeerClick && P.id) {   // 1.12.31 : clic simple sur un visiteur (avatar ou nom) ; un double clic reste la teleportation (on attend 350 ms qu'il n'y ait pas de second clic)
      const rc = dom.getBoundingClientRect(), pq = peerFromClick(locked ? 0 : (e.clientX - rc.left) / rc.width * 2 - 1, locked ? 0 : -((e.clientY - rc.top) / rc.height) * 2 + 1);
      if (pq) { const t0 = now; setTimeout(() => { if (lastClick.t === t0 && walking && P.peers.get(pq.id) === pq && onPeerClick) onPeerClick({ id: pq.id, name: pq.name, k: pq.k }); }, 350); return; }
    }
    if (downPos && Math.hypot(e.clientX - downPos[0], e.clientY - downPos[1]) < 6 || locked) { const p = doorNdc(e), d = clicAt(p[0], p[1]); if (d && clicDo(d)) { if (onPick) onPick(null, 0, 0); return; } }   // 1.15.272
    // un clic ne capture jamais la souris : seulement G ou le bouton « Capturer la souris » (grabMouse) ; sans capture, glisser bouton enfonce tourne la vue
    doPick(e, locked);
  });

  dom.addEventListener('dblclick', e => { if (!walking && !linkLock) setLanding(e); });

  // ---- présence : autres visiteurs (WebSocket)
  let uid = (() => {
    let u = ''; try { u = localStorage.getItem('glb2html_uid') || ''; } catch (_) {}
    if (u.length < 16) {
      const a = new Uint8Array(16);
      if (window.crypto && crypto.getRandomValues) crypto.getRandomValues(a); else for (let i = 0; i < 16; i++) a[i] = Math.random() * 256;
      u = [...a].map(b => b.toString(16).padStart(2, '0')).join('');
      try { localStorage.setItem('glb2html_uid', u); } catch (_) {}
    }
    return u;
  })();
  const P = { ws: null, id: null, chatMax: 500, peers: new Map(), last: 0, name: '', want: '', state: 'off', retry: 0, timer: 0, sent: [0, 0, 0, 0], myColor: null, myAv: 0, myGait: 0, myCm: 175, serverColor: null, opened: false, closeCode: null, closeReason: '', everOpened: false, stopped: false, dm: false, ignored: new Set() };   // 1.12.30 : dm = le serveur accepte les messages prives ; ignored = cles (k) a ne plus afficher
  const PRES_TRIES_NEVER = 5, PRES_TRIES_LOST = 12;   // essais de connexion consecutifs avant d'arreter jusqu'au rechargement : jamais ouverte / ouverte puis perdue
  const r2 = v => Math.round(v * 100) / 100, r4 = v => Math.round(v * 1e4) / 1e4;
  const cleanName = s => String(s || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 24);
  function pStatus(state, reason, stopped) { P.state = state; if (onPresence) onPresence({ state, count: state === 'online' ? [...P.peers.values()].filter(q => !q.guide).length + (walking ? 1 : 0) : 0, spectator: !walking, reason: reason || '', stopped: !!stopped }); }
  // 1.17.7 : P.want = pseudo voulu, sans le suffixe #XXXX du serveur ('' : aucun choisi, « Visiteur ») ; P.name = pseudo que les autres voient
  const nomVoulu = s => { s = cleanName(String(s || '').replace(/#[A-Z2-7]{4}\s*$/, '')).replace(/#/g, '').trim(); return /^(visiteur|visitor|besucher|visitante|visitatore)$/i.test(s) || /^Visiteur[A-Z2-7]{4}$/.test(s) ? '' : s; };
  function setMyName(n) { n = cleanName(n); if (!n) return; clearTimeout(P.nameTm); P.name = n; if (onName) onName(n); }
  function askName(n) {
    P.want = nomVoulu(n);
    if (!P.ws || P.ws.readyState !== 1) { P.name = P.want; return; }
    clearTimeout(P.nameTm);
    P.nameTm = setTimeout(() => {   // le serveur ignore un second changement en moins de 2 s
      if (!P.ws || P.ws.readyState !== 1) return;
      P.nameAt = Date.now(); P.ws.send(JSON.stringify({ t: 'name', name: P.want }));
      P.nameTm = setTimeout(() => setMyName(P.name), 4000);   // serveur d'avant la 1.17.7 : muet quand le nom reste le meme
    }, Math.max(0, (P.nameAt || 0) + 2500 - Date.now()));
  }
  function makeLabel(text) {
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 64;
    const g = cv.getContext('2d');
    g.fillStyle = 'rgba(255,255,255,0.92)'; g.fillRect(0, 0, 256, 64);
    g.strokeStyle = '#000'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, 253, 61);
    g.fillStyle = '#000'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text || '?', 128, 34, 240);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, fog: false }));
    sp.scale.set(1.6, 0.4, 1);
    return sp;
  }
  // 1.13.68 : petites parentheses qui palpitent « ( ( • ) ) » : au-dessus d'un avatar qui parle (voix reellement entendue, ou la sienne) et d'une zone dont on entend la source (radio, musique) ; --no-pulse les retire
  // 1.13.70 : renderer.sortObjects est a false (plus haut) : renderOrder est donc ignore, et un objet transparent (mur en BLEND) dessine apres un
  // sprite le recouvre. Ce qui doit rester au-dessus (parentheses, etiquettes et cadres de l'editeur) est sur la couche 1 et dessine dans une seconde
  // passe, apres tout le reste, sans effacer ni l'image ni la profondeur (les parentheses d'un avatar restent cachees derriere un mur opaque).
  const OVL = { vis: new Set(), ed: false };
  function overTop(o) { o.layers.set(1); OVL.ed = true; return o; }
  function overlayRender() {
    for (const o of OVL.vis) if (!o.visible || !o.parent) OVL.vis.delete(o);
    if (!OVL.ed && !OVL.vis.size) return;
    const bg = scene.background, au = renderer.autoClear, mw = scene.matrixWorldAutoUpdate;
    scene.background = null; renderer.autoClear = false; scene.matrixWorldAutoUpdate = false; camera.layers.set(1);
    try { renderer.render(scene, camera); } finally { camera.layers.set(0); renderer.autoClear = au; scene.background = bg; scene.matrixWorldAutoUpdate = mw; }
  }
  const PULSE = { tex: null, heard: '' };
  function pulseTex() {
    if (PULSE.tex) return PULSE.tex;
    PULSE.tex = [0, 1, 2].map(n => {
      const cv = document.createElement('canvas'); cv.width = 128; cv.height = 48;
      const g = cv.getContext('2d'); g.lineCap = 'round';
      const arcs = r => { for (const a of [[-0.85, 0.85, 1], [Math.PI - 0.85, Math.PI + 0.85, 1]]) { g.beginPath(); g.arc(64, 24, r, a[0], a[1]); g.stroke(); } };
      for (const pass of [[9, '#000'], [4, '#fff']]) {   // contour noir puis trait blanc : lisible sur tout fond
        g.lineWidth = pass[0]; g.strokeStyle = pass[1]; g.fillStyle = pass[1];
        if (n >= 1) arcs(17);
        if (n >= 2) arcs(31);
        g.beginPath(); g.arc(64, 24, pass[0] === 9 ? 9 : 5, 0, Math.PI * 2); g.fill();
      }
      const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.userData.shared = true; return t;
    });
    return PULSE.tex;
  }
  function makePulse(onTop) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: pulseTex()[2], transparent: true, fog: false, depthTest: !onTop }));
    sp.scale.set(0.45, 0.17, 1); sp.visible = false; sp.userData.isPulse = true; sp.layers.set(1); if (onTop) sp.renderOrder = 999;
    return sp;
  }
  function pulseSet(sp, on, fr, y, k) {
    if (!sp) return;
    if (!on) { OVL.vis.delete(sp); if (sp.visible) { sp.visible = false; dirty = true; } return; }
    const m = PULSE.tex[fr]; if (sp.material.map !== m) sp.material.map = m;
    if (y !== null) { sp.position.y = y; sp.scale.set(0.45 * k, 0.17 * k, 1); }
    sp.visible = true; OVL.vis.add(sp); dirty = true;
  }
  function pulseTick(now) {
    if (cfg.pulse === false) return;
    pulseTex();
    const fr = [0, 1, 2, 1][Math.floor(now / 230) % 4];
    if (selfAv) pulseSet(selfAv.userData.pulse, !!(selfAv.visible && V.speaking), fr, null, 1);
    for (const q of P.peers.values()) {
      const pu = q.g.userData.pulse; if (!pu) continue;
      const l = V.links.get(q.id), on = !!(l && l.speaking && q.g.visible);
      const k = Math.max(1, camera.position.distanceTo(q.g.position) / 28);
      pulseSet(pu, on, fr, avNom(q.g) + 0.55 * (k - 1) - 0.3 * k, k);
    }
    for (const g of zoneGroup.children) {
      const id = g.userData.zoneId, pu = g.userData.pulse;
      if (id !== PULSE.heard) { if (pu) pulseSet(pu, false); continue; }
      let sp = pu;
      if (!sp) { sp = makePulse(true); g.add(sp); g.userData.pulse = sp; }
      const lab = g.children.find(o => o.isSprite && !o.userData.isPulse), k = Math.max(1, camera.position.distanceTo(g.position) / 28);
      pulseSet(sp, true, fr, (lab ? lab.position.y + 0.45 * k : 1.6) , k * 1.3);
    }
  }
  // reperage des zones image (page exportee, case « Numeros des zones image ») : un gros numero devant chaque zone, masque par le decor (depthTest), jamais cliquable
  function zoneNumText(z) {
    const f = String(z.target || '').split(/[?#]/)[0].split('/').pop(), m = /^\d+/.exec(f) || /\d+/.exec(f);   // numero au debut du nom de fichier, sinon le premier numero du nom
    return m ? String(parseInt(m[0], 10)) : (zlabel(z) || z.id);
  }
  function makeNumber(z) {
    const text = zoneNumText(z), cv = document.createElement('canvas'); cv.width = 256; cv.height = 128;
    const g = cv.getContext('2d');
    g.font = 'bold ' + (text.length > 4 ? 56 : 96) + 'px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    g.lineWidth = 12; g.strokeStyle = '#000'; g.strokeText(text, 128, 68, 240); g.fillStyle = '#fff'; g.fillText(text, 128, 68, 240);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const w = Math.min(2, Math.max(0.8, z.w * 0.8));
    const sp = new THREE.Mesh(new THREE.PlaneGeometry(w, w / 2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: true, depthWrite: false, fog: false }));   // a plat dans le plan de l'image (une etiquette tournee vers la camera s'enfoncait dans le mur et coupait les dizaines)
    sp.position.z = 0.06; sp.userData.zoneNum = text;
    return sp;
  }
  function setZoneNumbers(on) {
    zoneNums = !!on;
    for (const g of zoneGroup.children) {
      const old = g.children.find(o => o.userData && o.userData.zoneNum !== undefined);
      if (old) { g.remove(old); old.geometry.dispose(); old.material.map.dispose(); old.material.dispose(); }
      const z = zoneNums && !zoneEditor ? zones.find(q => q.id === g.userData.zoneId) : null;
      if (z && z.type === 'image') g.add(makeNumber(z));
    }
    dirty = true;
  }
  // 1.14.34 : types d'avatar (av = type * 2 + variante) : 0 et 1 quille (defaut ; 1 : avec couettes), 2 et 3 humanoide, 4 et 5 robot, 6 et 7 animal doux.
  // Formes procedurales (aucun fichier), face vers -Z, pieds a y = 0, sommet vers 1,75 m : le nom (2,1), l'impulsion (1,81) et le losange (2,75) restent ou ils etaient.
  // Les pieces teintees (userData.tint) prennent la couleur du visiteur ; le reste garde sa couleur (peau, cheveux, pieces de robot).
  const AV_N = 8, AV_TINT = 'tint';
  function avatarBody(av, color) {
    const T = av >> 1, F = av & 1, G = new THREE.Group(), limbs = [];
    const add = (par, geo, c, x, y, z) => {
      const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: c === AV_TINT ? color : c, roughness: 0.75 }));
      if (c === AV_TINT) m.userData.tint = true;
      m.position.set(x, y, z); par.add(m); return m;
    };
    const limb = (x, y, s) => { const p = new THREE.Group(); p.position.set(x, y, 0); G.add(p); limbs.push({ o: p, s, k: null }); return p; };   // articulation : s = sens du balancement
    // 1.16.10 : jambe en deux moities (cuisse, tibia) autour du genou, pour s'asseoir ; debout, meme silhouette qu'avant
    const leg = (x, y, s, r0, r1, c, foot) => { const l = limb(x, y, s), k = new THREE.Group(), rm = (r0 + r1) / 2; k.position.y = -0.38; add(l, new THREE.CylinderGeometry(r0, rm, 0.38, 8), c, 0, -0.19, 0); add(k, new THREE.SphereGeometry(rm, 8, 6), c, 0, 0, 0); add(k, new THREE.CylinderGeometry(rm, r1, 0.38, 8), c, 0, -0.19, 0); add(k, new THREE.BoxGeometry(foot[0], foot[1], foot[2]), dark, 0, foot[3] + 0.38, -0.04); l.add(k); limbs[limbs.length - 1].k = k; };
    const skin = 0xf0c8a0, hair = 0x5a3a22, dark = 0x222a38, pink = 0xd4537e, grey = 0xb8bec9;
    const cap = (y, r) => { const m = add(G, new THREE.SphereGeometry(r * 1.05, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.58), hair, 0, y, 0); m.rotation.x = 0.4; return m; };   // calotte : front degage, nuque couverte
    const nose = (y, r, c) => { const m = add(G, new THREE.ConeGeometry(0.04, 0.1, 8), c, 0, y, -r - 0.02); m.rotation.x = -Math.PI / 2; return m; };
    if (T === 0) {   // quille : formes d'origine (1.14.33 et avant), variante 1 : calotte et deux couettes
      add(G, new THREE.CapsuleGeometry(0.26, 0.85, 4, 12), AV_TINT, 0, 0.69, 0);
      const head = add(G, new THREE.SphereGeometry(0.17, 16, 12), 0xf0c8a0, 0, 1.56, 0); head.material.roughness = 0.8;
      const n = add(G, new THREE.ConeGeometry(0.05, 0.12, 8), 0x333333, 0, 1.56, -0.2); n.rotation.x = -Math.PI / 2; n.material.roughness = 1;
      if (F) {
        cap(1.56, 0.17);
        for (const s of [-1, 1]) {
          const c = add(G, new THREE.CapsuleGeometry(0.045, 0.14, 4, 8), hair, s * 0.2, 1.46, 0.02); c.rotation.z = s * 0.15;
          add(G, new THREE.SphereGeometry(0.035, 8, 6), pink, s * 0.185, 1.57, 0.01);
        }
      }
    } else if (T === 1) {   // humanoide
      for (const s of [-1, 1]) {
        leg(s * (F ? 0.075 : 0.1), 0.8, s, F ? 0.05 : 0.07, F ? 0.042 : 0.06, F ? skin : 0x3a3f55, [0.12, 0.07, 0.24, -0.77]);
        const a = limb(s * (F ? 0.235 : 0.285), 1.38, -s);
        add(a, new THREE.CylinderGeometry(F ? 0.042 : 0.055, F ? 0.036 : 0.05, 0.56, 8), AV_TINT, 0, -0.28, 0);
        add(a, new THREE.SphereGeometry(0.055, 8, 6), skin, 0, -0.6, 0);
      }
      if (F) {
        add(G, new THREE.CapsuleGeometry(0.16, 0.22, 4, 10), AV_TINT, 0, 1.22, 0).scale.z = 0.7;
        add(G, new THREE.CylinderGeometry(0.15, 0.27, 0.42, 14), AV_TINT, 0, 0.98, 0);
        add(G, new THREE.CapsuleGeometry(0.12, 0.28, 4, 8), hair, 0, 1.45, 0.1).scale.z = 0.7;   // cheveux longs, dans le dos
      } else add(G, new THREE.CapsuleGeometry(0.19, 0.3, 4, 10), AV_TINT, 0, 1.12, 0).scale.z = 0.7;
      add(G, new THREE.SphereGeometry(0.16, 16, 12), skin, 0, 1.6, 0);
      cap(1.6, 0.16);
      nose(1.6, 0.16, 0xd49a6a);   // petit nez : repere de direction
    } else if (T === 2) {   // robot
      for (const s of [-1, 1]) {
        leg(s * (F ? 0.085 : 0.11), 0.78, s, F ? 0.05 : 0.065, F ? 0.045 : 0.06, grey, [0.14, 0.07, 0.25, -0.75]);
        const a = limb(s * (F ? 0.27 : 0.31), 1.38, -s);
        add(a, new THREE.CylinderGeometry(F ? 0.042 : 0.05, F ? 0.042 : 0.05, 0.56, 8), grey, 0, -0.28, 0);
        add(a, new THREE.SphereGeometry(F ? 0.05 : 0.06, 8, 6), dark, 0, -0.6, 0);
      }
      if (F) {
        add(G, new THREE.BoxGeometry(0.34, 0.38, 0.24), AV_TINT, 0, 1.26, 0);
        add(G, new THREE.CylinderGeometry(0.18, 0.27, 0.28, 8), AV_TINT, 0, 0.95, 0);
      } else {
        add(G, new THREE.BoxGeometry(0.46, 0.62, 0.3), AV_TINT, 0, 1.12, 0);
        add(G, new THREE.BoxGeometry(0.2, 0.14, 0.01), 0xd9e4fa, 0, 1.2, -0.155);
      }
      add(G, new THREE.CylinderGeometry(0.05, 0.05, 0.08, 8), dark, 0, 1.45, 0);
      add(G, new THREE.BoxGeometry(0.36, 0.3, 0.32), grey, 0, 1.61, 0);
      add(G, new THREE.BoxGeometry(0.28, 0.11, 0.02), dark, 0, 1.62, -0.165);   // visiere : repere de direction
      for (const s of [-1, 1]) {
        add(G, new THREE.BoxGeometry(0.05, 0.04, 0.01), 0x7fe0ff, s * 0.07, 1.62, -0.178);
        add(G, new THREE.CylinderGeometry(0.045, 0.045, 0.05, 10), dark, s * 0.21, 1.61, 0).rotation.z = Math.PI / 2;
        if (F) { const w = add(G, new THREE.BoxGeometry(0.06, 0.012, 0.01), dark, s * 0.07, 1.67, -0.178); w.rotation.z = -s * 0.3; }
      }
      if (F) {   // noeud sur le cote de la tete
        for (const s of [-1, 1]) { const c = add(G, new THREE.ConeGeometry(0.05, 0.1, 6), pink, 0.13 + s * 0.05, 1.78, -0.02); c.rotation.z = -s * Math.PI / 2; }
        add(G, new THREE.SphereGeometry(0.027, 8, 6), 0x993556, 0.13, 1.78, -0.02);
      }
    } else {   // animal doux
      add(G, new THREE.SphereGeometry(0.4, 18, 14), AV_TINT, 0, 0.8, 0).scale.y = 1.7;
      for (const s of [-1, 1]) {
        add(G, new THREE.ConeGeometry(0.1, 0.3, 8), AV_TINT, s * 0.2, 1.5, 0).rotation.z = -s * 0.3;
        add(G, new THREE.ConeGeometry(0.05, 0.18, 8), 0xf4c0d1, s * 0.2, 1.49, -0.035).rotation.z = -s * 0.3;
        add(G, new THREE.SphereGeometry(0.1, 10, 8), 0x444a5a, s * 0.15, 0.07, -0.03).scale.y = 0.6;
        add(G, new THREE.SphereGeometry(0.045, 8, 6), 0x111111, s * 0.13, 1.05, -0.345);
        if (F) {
          add(G, new THREE.SphereGeometry(0.05, 8, 6), 0xf4c0d1, s * 0.22, 0.92, -0.31).scale.z = 0.4;
        } else { const w = add(G, new THREE.BoxGeometry(0.09, 0.015, 0.01), 0x222a38, s * 0.13, 1.13, -0.32); w.rotation.z = -s * 0.2; }
      }
      add(G, new THREE.SphereGeometry(0.09, 10, 8), AV_TINT, 0, 0.35, 0.4);   // petite queue ronde (visible de dos)
      add(G, new THREE.SphereGeometry(0.04, 8, 6), 0x111111, 0, 0.95, -0.385);
      if (F) {   // noeud pres de l'oreille gauche
        for (const s of [-1, 1]) { const c = add(G, new THREE.ConeGeometry(0.045, 0.09, 6), pink, -0.2 + s * 0.045, 1.43, -0.1); c.rotation.z = -s * Math.PI / 2; }
        add(G, new THREE.SphereGeometry(0.025, 8, 6), 0x993556, -0.2, 1.43, -0.1);
      }
    }
    G.userData.limbs = limbs;
    return G;
  }
  // ---- 1.16.69 : avatar personnel : un GLB du visiteur, garde dans son navigateur (vu de lui seul pour l'instant)
  // Os reconnus a leur nom : Mixamo, VRM / VRoid, Blender (Rigify, MPFB), Unreal, 3ds Max, Quaternius, KayKit, Grab3D. Les noms arrivent sans « : », « . » ni « / » (GLTFLoader).
  function avOs(nom) {
    const c = String(nom || '').replace(/^.*mixamorig\d*[:_]?/i, ''), s = c.toLowerCase();
    if (/twist|roll|pole|target|ctrl|helper|(^|[^a-z])(ik|fk|mch|org|sec)([^a-z]|$)/.test(s)) return null;
    const g = /left/.test(s) || /(^|[^a-z])l([^a-z]|$)/.test(s) || /[a-z0-9]L(_?\d+)?$/.test(c) || /(arm|leg|foot|hand|thigh|calf|shin|knee|elbow)l$/.test(s), d = /right/.test(s) || /(^|[^a-z])r([^a-z]|$)/.test(s) || /[a-z0-9]R(_?\d+)?$/.test(c) || /(arm|leg|foot|hand|thigh|calf|shin|knee|elbow)r$/.test(s);
    if (/hips?$|pelvis/.test(s) && !g && !d) return 'hips';
    if (!g && !d && /spine|chest|torso|abdomen/.test(s)) return 'dos';   // 1.16.75 : le plus bas (premier rencontre)
    if (!g && !d && /(^|[^a-z])head$/.test(s)) return 'tete';
    if (g === d) return null;
    const n = s.replace(/left|right/g, '').replace(/[^a-z]/g, ''), q = g ? 'L' : 'R', nu = n.replace(/^(def|jbip|bip|valvebiped)+/, '').replace(/^[lr](?=arm$|leg$|thigh|calf|upper|lower|fore|foot|hand)/, '').replace(/^(arm|leg|foot|hand)[lr]$/, '$1');
    if (/upleg|upperleg|thigh/.test(n)) return 'cuisse' + q;
    if (/lowerleg|calf|shin|knee/.test(n) || nu === 'leg') return 'tibia' + q;
    if (/upperarm|uparm/.test(n)) return 'bras' + q;
    if (/lowerarm|forearm|elbow/.test(n)) return 'avant' + q;
    if (/foot|ankle/.test(n)) return 'pied' + q;
    return nu === 'arm' ? 'bras' + q : null;
  }
  const AV_H = 1.75, AV_CM = [20, 500];   // 1.16.74 : AV_CM : bornes de la taille choisie, en centimetres
  // 1.16.75 : marche et repos feminins captes sur de vraies personnes (universite Carnegie Mellon, prises 104_20 (rendue symetrique, pieds sur une ligne), 35_19, 113_21 et 137_37, voir THIRD-PARTY.md) : [duree, images, donnees, suite [image, heure] si elle n'est pas reguliere] ; par image, 47 nombres x 32000 :
  // bassin x et z (en longueurs de jambe), directions bras, avant-bras, cuisse, tibia (gauche puis droite), rotations bassin, buste, tete, pied gauche, pied droit, hauteur des pieds au-dessus du sol ; repere de la page (-Z devant)
  const AV_HOM = [1.167, 24, '5gNLAV3xKobQF0T00ogt3F8Bp484yVMGAJ5WTWQUnYU0D24M8Y8Gyqzz/oSB7QL0dIwmLkH5CQAoAs18iPxIAc0A8Xym/9r/kf8Aff3pOBZQB814WvxA/Q/1cHwAAO0DoAFd8VmIEyGG832Gd+VJAaCUBMDyA/+LZC7ZFkKFHQYbCAiXnbz78saDJfuS8xuO/DEo+Sv/HAPFfPj8AgLoAPJ84/9OAD3//3yT+xQQHgiee3L7hf3x9Gd8AAC7A8QBafE9iy0qcvIXhbnthwHll9S6UAGDgzYLpxh9hR/9uAO4npix3vJMhD4M2vJXjlUy4/g5/gcEuHwh/WsCxwDxfCcAvgD2/v584g+xBxMIfHuV+Tr82vRHfAAARQPQASzyGY6YMYrwY4S09XMCX5muuA3/L4Tc7p8ZJIYV9Q0Av6WEqQDz54chIM/y24zTLpf4Bv3KBKd87/yyAqQA73xgACEBwP79fAIg3P6LB5d4Vvde+gL1FnwAAI4CggHW88KPpzUO7k6Ecv6LA32aJreC/jOG8ePeGcuGuu/g/cKqmqRS80iOUzJM9AiMKS1/+Pj7ewWXfJH8EgOjAOp8fwBwAaH+/HyLI5P6eAd8d93zAfpr9dB7AACTAY8A1fWij841qevlhIAHWgQxnN+0bgCthJ7rlxnqhnHubf2qrN6iqPQGkyw8h/Zuj4I1tviT+5kFlXxJ/KADzQDkfHsApgGZ/vt8fhm6/DQIDnp/6/n52vW+egAAWQAU/zT3To4yM+3pwoXwDUcFA53as+UDGIMd/cEYZ4b38FP+7KpwpMf3mZEKOtr3YJpUSBj5y/tRBKp8MvwhBAMB33xWAL4Bq/77fCAKYAErCT585NsP9lb23XYAAAP/tf0/98KMni8V6e2FDQ71BnuaZ7cIB9yD1Aw6F52FrPUQANClc6kM/EOLhCyQ96CswFxr+R38tAHBfC78MwQkAd58GQC4AdT+/Hza/zUD5gmRfK/JlOxS945uAADR/TP97vVZi8YrNulEhXQGCAm7lHjADAlyheEWFhXkhBf7bgKvnpaxiv8rhS8XZPY0v3Zqh/lJ/Bb/xnwX/J4DEgHifNX/lAES//18F/3KAWgKhXzwvgTi3fgvZgAA+/zR/bjz24nxJmjqE4UO+XIKn45rzFIKC4fMHbcSaoToAEwFXJfVu8wAAoPw/qD138i1b3D5pvzX/cR87Pt8Ar8A6Hyb/1UBX//+fJX9oAC/CoN8kMCI3C/6iGUAAIP8KP8b8S2IUyCj7KSGKen6CiGK3tc/C8OIyCOhEFeEgwc1CByR5cYkAD2FcugM9nDEcm1Q+ZD99v3IfNz7HAEzAO18ff//ALf//3yE/ZUB6Ap9fM3LJ96K+khsAABB/HsAWe6hhiAYv+9Sih3Zdgseh1DixQuRii0pOQ/dhC0PdgpNjNzRDv8YioDWk/eus6NiQ/nV/kP+zXwT/Mr/m//wfID/mAAUAP981PzbAuwKc3y02uXj2vnJcwAAGvxLAZzrnYU0D5Lz8Y8GylQM/oSB7f4LdIwmLqMOKobQF7wL0ogt3KH+p484ya35AJ5WTUH59//Y/c18iPy4/jP/8Xym/yYAbwAAfVr8wALxCnB8/enI6bD4zXgAABP8oAEn6UKFHQbl9wiXnbwFDcaDJftuDBuO/DGjDlmIEyF6DH2Gd+W3/qCUBMAO/P+LZC4o+dUA5PzFfPj8/v0Y//J84/+y/8MA/3xy+3sCDwtnfJP77O/i9557AABF/MQBWed9hR/9SPy4npixIg1MhD4MJg1XjlUylw49iy0qjg0Xhbntef7ll9S6sP6DgzYL4/jHAfn7uHwh/ZX9Of/xfCcAQv8KAf58lfnGAyYLR3ziD0/47fd8ewAAu/zQAWHmJIYV9fP/v6WEqQAN54chIDEN24zTLtQNGY6YMXYPY4S09Y39X5muuPMAL4Tc7pf4+gI2+6d87/xO/Vz/73xgAN/+QAH9fFb3ogX+ChZ8AiAkAXX4l3gAAHL9ggEi5suGuu8gAsKqmqSuDEiOUzK0CwiMKS0qDMKPpzXyEU6Ecv51/H2aJrd+ATOG8eN/+AgEhfqXfJH87vxd/+p8fwCQ/l8B/Hzd8/8FlQrQe4sjbQWI+Hx3AABt/o8AaebqhnHukwKqrN6iWAsGkyw8eQluj4I1Kwqij841VxTlhIAHpvsxnN+0kv+thJ7rtvhtBGf6lXxJ/GD8M//kfHsAWv5nAft8f+sHBiYKvnp+GUYDzPcOegAAp/8U/z/nZ4b38K0B7KpwpDkImZEKOiYIYJpUSMwITo4yMxMWwoXwDbn6A53asxv8GIMd/Rj5NQSv+6p8Mvzf+/3+33xWAEL+VQH7fOTb8QmqCd12IAqg/tX2PnwAAP0Atf3G6J2FrPXw/9Clc6n0A0OLhCxwCKCswFzBCMKMni/rFu2FDQ4L+XuaZ7f4+NyD1Axr+eMDTP7BfC78zfvc/t58GQBI/iwB/HyvyWwTrgiObtr/y/wa9pF8AAAvAjP96urkhBf7kv2vnpaxdgArhS8XnAk0v3ZqEgpZi8YryhZEhXQG+Pa7lHjA9PZyheEWh/m3A+oAxnwX/GL87v7ifNX/bP7uAP188L78HSMHL2YX/Tb+mPWFfAAABQPR/UntaoToALT6XJfVuzT/AoPw/mAK38i1b0gM24nxJpgVE4UO+Y71n45rzK71C4fMHXD5WgMpAsR87PuE/UH/6Hyb/6v+oQD+fJDAeCPRBYhllf1g/0H1g3wAAH0DKP9f71eEgwfL9xyR5cbc/z2Fcuj0CXDEcm3lDi2IUyBdE6SGKekG9SGK3tfB9MOIyCNQ+XACCgLIfNz75P7N/+18ff8B/0kA/3zNy9khdgVIbIT9a/4Y9X18AAC/A3sAx/DdhC0PivVNjNzR8gAYioDWbQius6NipxGhhiAYQRBSih3ZivQeh1DiO/SRii0pQ/krAb0BzXwT/DYAZQDwfID/aP/s//98tNobHCYGyXPU/CX9FPVzfAAA'];   // 1.16.79 : marche souple au choix, avatars masculins : prise 07_07 de la meme base, rendue symetrique, bras degages
  const AV_FEM = {
    walk: [1.083, 24, 'FgRyANjinYqLH6bgfogF7WUD74u30SAX8prXRfoe9YazAysW7JlZuyvzQoQrDMTtbId0G6MDff6aBsN88/okARr+4Xyu/yEAKP//fHfloAfpB6h5ngLq/hr2k3wAAOEDLAGC45+Mvibp36mHXPU/A+mO2MqBFpOKdyQ8ItGH8PzzEj6iiK/e87iF7BYy7dOIsSD0Arj9SAe7fEj7KAJ4/uJ8CQC/AL3+/nxL+HkHYAdSfOkBZP8a9pd8AACAA8QB4+RejncsFd97h+r7dATWjhjLBhSzhHT7ECXriJH3FRCwqhGmdPRjh7secux/i9songEI/dwIpHw3+/oCgv7dfGEAUQFn/vt8uQyGBbIGDHz5/zD/JPacfAAAKgMFAjfnq4/oMDHerIetATEG9o0wzZ4Qu4kc2zsnB4oJ82sO3LGCnwn0QoksJVXsWo97Mh0AW/ylCn580Po4A3P+13yeAMwBLf75fKAbVAIgBrx5NP6U/vj1k3wAAMcCrwGZ6WKQoDPD3fWHfga5BsCOhsuJDweNedFuKL6KdfB3DnS295tC89iLZCzJ7DqUWDwz/+77SAtsfEj6HAO6/tN8sAAnAhP+93wrHk4A9AUpefj7k/6f9X98AAAHArYADevxj0Yz/90NiAAJJwYvkX/GTBEfiXPdpSidihbyzw9nt3qbRvOzjkAzK+0Nm0VHVv8f/O8Ji3zY+XYDhP/NfJEAWwIb/vZ8chWxAFUG+3pl9A//ifUEfAAAzABr/4TrJY5bL5bexodTB30GoJLVw/gSN4VB8iso4Ilb+JURwbOFnkL0Uo/UNCrt3aWIVF8A8vziBsZ8k/mMBJYAwHxKAGYCRf73fHUKFQIcB1d8nuOD/jX2VXkAAFj/Vf6Q68WLNSlB316HXwCGCImQEsgAE3qEaAImJ0qJjABpE3+r9qXa9daLCC3F7JK0zmGxAe/9FQPvfHP5fAWYAbN87v9IAo3++XwzBVsCAgidfPjND/yk9y1yAAAX/t/9U+uyiaoiL+Clh7z0qgrciwfTgxLwhL8LcSX3iFMHpxWXoDOy4/eRhoIc0+tAwTVqswKj/mT/9nxq+SQFTAKzfJb/AgLv/vt8MgVbAb0IlHy+vgb59fgnagAALv0e/j/qKIgXHL7hdIlg5p4LW4ds4YYSpYWjEfcimogeDJgYQZYMwuP5Z4P0B27qx8TyazsDG/9f/Od8hPl1A68CwXxZ/5kBYv/9fHQFlwAtCYt8qLxz9zH5vWgAAIX80P7h5xiHmhQD5CuNUdcKDI+EcfCkEleG0BU6IG6IABG1G86OydIu+76DRPNW6Xq9X2eCA7X/bvrUfNf5bwG6As98SP8WAeD//nwCBN8AdAmTfBbGvPeN+DduAAAQ/Kb/jeSlhgYMxea7ksnIqAymg/L+XxLUhpYYKx4Iia8XEh6Lipnh6vsshz7g7+gBrnxbtAOWAKL5yHxh+u3/aQLafGf/fwBfAP98xQJVAbcJlnwJ1W74AvjedAAA6vtyAAbh9YazA9Xp7JlZu9UMQoQrDDwSbId0GygdnYqLH1offogF7Zv874u30eDo8prXRaMDgwFm+cN88/rc/uYB4Xyu/9//2AD/fJ4CFgHmCZN8d+Vg+Bf4qHkAAB/8LAHE3dGH8PwN7T6iiK8iDLiF7BbOEtOIsSB+HJ+MviYXIKmHXPXB/OmO2Mp/6ZOKdyT0AkgCuPi7fEj72P2IAeJ8CQBB/0MB/nzpAZwA5gmXfEv4h/ig+FJ8AACA/MQB8NrriJH36++wqhGmjAtjh7sejhN/i9soHRtejncs6yB7h+r7jPvWjhjL+uuzhHT7ngH4AiT3pHw3+wb9fgHdfGEAr/6ZAft8+f/QANwJnHy5DHr6TvkMfAAA1vwFAsXYB4oJ85Xx3LGCn/cLQoksJasTWo97MskYq4/oMM8hrIetAc/59o0wzWLvu4kc2x0ApQNb9X580PrI/I0B13yeADT+0wH5fDT+bAEICpN8oBus/eD5vHkAADn9rwGS176KdfCJ8XS295u+DNiLZCw3EzqUWDxnFmKQoDM9IvWHfgZH+cCOhst38AeNedEz/xIEuPRsfEj65PxGAdN8sADZ/e0B93z4+20BYQp/fCsesv8M+il5AAD5/bYAW9edihbyMfBnt3qbugyzjkAz1RINm0VH8xTxj0YzASINiAAJ2fkvkX/GtO4fiXPdVv/hAxH2i3zY+Yr8fADNfJEApf3lAfZ8ZfTxAHcKBHxyFU//q/n7egAANP9r/9XX4Ilb+GvuwbOFnr4LUo/UNNYS3aWIVHwUJY5bL2ohxodTB4P5oJLVwwjtN4VB8l8ADgMe+cZ8k/l0+2r/wHxKAJr9uwH3fJ7jfQHLCVV5dQrr/eT4V3wAAKgAVf7a2EqJjACX7H+r9qUmCtaLCC07E5K0zmFwFMWLNSm/IF6HXwB694mQEsgA7XqEaAKxAREC6/zvfHP5hPpo/rN87v+4/XMB+Xz4zfEDXAgtcjMFpf3+9518AADpAd/9j9r3iFMHWeqXoDOyHQiRhoIcLRRAwTVqrRSyiaoi0R+lh7z0VvXciwfTfe3whL8LswJdAZwA9nxq+dz6tP2zfJb//v0RAft8vr76BgsHJ2oyBaX+Q/eUfAAA0gIe/gndmogeDGjnQZYMwh0GZ4P0B5IVx8Tya8EVKIgXHEIedIlg5mL0W4ds4XrtpYWjETsD5QChA+d8hPmL/FH9wXxZ/2f+ngD9fKi8jQjPBr1odAVp/9P2i3wAAHsD0P7G326IABFL5M6OydLSBL6DRPOqFnq9X2cfGBiHmhT9GyuNUdf284+EcfBc7VeG0BWCA0sAkgXUfNf5kf5G/c98SP/q/iAA/nwWxkQIcwc3bgIEIf+M9pN8AADwA6b/1eEIia8X7uGLipnhFgQshz7gERcBrnxbcxulhgYMOxm7ksnIWPOmg/L+oe3UhpYYtANq/14GyHxh+hMAl/3afGf/gf+h//98CdWSB/4H3nTFAqv+SfaWfAAA'],
    run: [0.75, 18, 'TwB8DUvy/Z1cTHUcCc+RkPfxzJlquWQGP85+cgIDxYhsJX3GeRZRkwfnNoe264PyYaK4UQD7nf5/BcV8OfOwAE78SnwS/b0ASQD3fCK9Fw0iFaVmBO7s8zXoyniLAA0AqgYe9zmkZlTbENjHm5EG+Nyd/7IvBJCs+1zZA2eHpiDBwPEjWZol6FuFwwPX9RapQ1mn+fD/KAW7fLjyhwSS+yF8IP1sAS8A9Xwk06YHohYzcq3f/fgM5rh1UQMPAFAALgAgqOZYVwEWwmuTRP0Sm0+24gL4j1839gNSh1cgyboHJhyfluzmhiIYoflSq7pb1vkgBD8EtXyK9TgItPs3fGb9EQIZAPV8wOoT/AYZjHj6xCz+8uZJa7oFw/+h+iYHq6kdWtH1U8FUlBABN5S0wPUCmYPXCzoEuofKIRe55COFn7bvfolFJHIAq6/FXyj5ZAVfA6d8l/ZXC/z7EHwl/cYC7f/wfOz5ovHKF7h5w7BPAubsvl4mBe7/d/eLC+up5lm18N/E8JIYAoiRisXMCX+DsvoaBYeIaCSAtT8cr5+P7U2JkSKiChTA5Gpl+coFMgSffLn2hwxo/Pl73Pw2A97/63xjBMD2KhrNeYGq2QLt8ORZLgO9AHj2QgzYpbZV7PL1ypKPcAFBkQzGsBK7hPsIlgYiihgpprJwDbueg+oxhg0S0RR03AR2FvvTB5kConyU9RgNkv3aewr9UgP2/+x8rPsV9soeqng/o0H9z/Y+U8cAKAGk9lcK/53mTOb6vNM2i7sDH46ZzBAWaYtPJ1kIFI12MD+z1fXdnWfuzYRN9KQT9fT0emL88ghh/6B8UfQaDG/+2nsE/SADBADtfGD7KfzSITB4jp579Jb6P00AAMUA1PhNBkOTVT2dBTjiu4bEChuIUd4QFLWVpj76CTyREDkouZPhnJ3i+3GNJ860BY75tHxy+iAFJ/y2fILyiggQ//l7I/1ZAuL/8nwM+bADQB/GeDKi0ugd+hVPAACBAD78sgNHjB4vpg7N9UiEYw1BhHf0ERL1nWhLkgsamIhEh8GC2c6a3AL2nwuw+/uM36Z4v/mYAeL7xHw48GYCMf73e1z9VwG///d8BvLdBcIddXg+rYflEvUyWQAAQwAW/vj9YolhJysaGgowhisOm4QSDvYNmqQgVKIJmJ6/TZvMi9bdlfgAdKwHo6T6QLqXZ7P4+v7A/L18tPIy/N/9N3wf/f7/3P/3fADiwQFaHnp1UcC37W7uiGhoAeH/Wv7E9AGIKCHrKGkWCIzqCwCJXSQNCjSnZ1f7A2qk+1SG2vnQapKi/Q2vyKDw+bOYH0bF9wj8jP6ofGfyD/cD/eZ7yvzp/g0A9Hw0xs74qRzTaurYB/gr6nB0rwOy/5D+FO3/h28dpjT+GGuRUwlGjggzjgQArHVc4f0xqPFYHOcIzBOR9fv1qnqkh/cphpsa9vd6+AEAhHze8wTzfvyue7P8BP4IAPF8trEE8V4Wp11w7yb9Aum2efYIjf+R/0TpxojkHXw8nhb5lGAI2Y+PNqf+U7hmZlj4par/WizwZcoxkKH7F6Rlq3706YNI9iD4tfhp/od87/Ny8Fj8Y3ud/HP99//ufBCqfugzFRNVIAKW/BfooHr2CTD/+wB36X2JvSDTPJcMhpPpCMyMsC/U9kXOUHIr9B+pF1kF9YzKio+K+qGgYa+J8dKEavB4+Xv4Dv6WfIbzOPAH/E97+fwp/U4A7nwqoiLmUhV5S4UGLPiJ5vR5lwbd/ssC7OsRij8kLDhM/V6QIweUh78g0PQF7OJ6NvQdpO1To/I/zhyOivo4nxSxbO1qhIICsvv89fb+hXxB8xLx0PtheyT9av2TAPB8wJ2W70kYgEea/c77DeX3eWoBOP/ZBGnusItHKvsxwe68jqz9LoNCBov8lgLtfC334ptSSrTpldfWi0j14pyZtMvqU4kLIbP8KvZKAZB80vMm80v7pnsO/S3+uADzfMSa0AXyEplGtgC4+jvjh3kAALv/gQim71qQyDXyKl/eh4/37p+GeOeTBl8Gqnyq/P2RQTuE3N/oZYqN63mXkr5o7d6RIDgg/IP2ggZpfJzzC/Ys++R7g/0l/40A+XyDnnAPPBNASij/UfSR5tN5AABWAJQLce+gl8JCQiVd1POQZu3NkAXKhwg48LV7WgDzi3Eun9AOAVWMaucJjuvSDfADm+pHfftX+wcFu3wz8k36mvsHfKz9/P9pAPp8JKosEEwUEFca+4vxZOn9eQAA'],
    idle: [19.8, 40, 'tAxC/sP564PDDZIKHpBGyY/yxIau5BLt/YqwJ9gJa4NX/Qr6hJDIx+P3P4Ri8K30CohEIYT4qP39CG58twPAAs0B53xC/GsDjfitfO7+fP5XDGB8IQK8BELjinkAANsO3/48+eGDKg21C92RDcYu80qHLOK86FSMRyloCGqDUvpa+86RLcUh9m+E5e9W8l2IiyEu+U7/pwpbfA4F9wJbAN18gvnQ/672fHwa/t/+7wmWfEgC+AT84Th5AACtD5j/ZPjugywN8AcpkL3Ize9AiAXg7en1i+QoOQmGg0b59ftukvrDMfWahEDv1PF4iLUhlvmXAGoLUHwpBUsDtADZfHj5Kv+D9nd8Vf/E/oUKjHxJAv4EteEmeQAASQ/2/6H85IOBDk0Hh5Dpx2jxk4ga3ibpiowYKkYLsINW+dH6AJLbxLn1ioRc7xnyX4h6Idz5awFfDDp8TgUIBakBxnwK+RH/J/d9fOH+7v4NCpZ8fAIkBdDhKnkAAHYNzv9h/eWDrg6FBx6Qw8jI8i6Jgtvv6g2NXCw5DMaDYPks/PqRzMTq9l+E7+8R9EuI9SEz+iECeg0efAUFywU8Ar98XPhV/7X3fXyv/l//0QqGfF0C/QTW4m15AABRCbz+eP7wgzQPrAesj7PJWPRniJLdF/ARjPIrhA3fgyb61v4QkWjGjvrfg03y5feyh/UgnfnMABYNJXySBNwFTQO8fD/3Cf/G+Ht8kv/A/sMNPHxrAvkE2OTkeQAAtQOy/a3+BoToD3kH5I5Syyf74IT96o32OYh8Iq0MsYOI/KD8Wo/tyST/X4No9iH/r4YcHkX4sP7HBpJ82QMrBmEEtnyf9WH/lvt9fK7/T/2iEbh7JAHmBKnos3oAAEv+L/14/smD5g18B2yPMso//9CDyvGf/XWGGB3LC6KDofvY+zqQMcgTBFWD4fctBaKGdx1L+Lr9fwOxfEwEWAVwBLx8qfVXAFn+j3yeAOz7fxUSezoAfgTa60l7AACc+HD+5v31g0oPswqjjm/MiAEqhA/vGQVahk4cfwp/g1H8kP1dkNHHYwkwhJbxzwpxhzYfjfcW+5sBm3zxA9kCMwTWfHn30AFW/7J8KAIR+rsZKXolANkD3e7DewAAPfO3AcH4zITWE+UL4YtI0wAC9oQI6vUNiIb+GZgGLoMH/+7+K5AqyCwOBYjt3/kR2oq7J5L3tPdp/GN83QDo/goD9XxA+SsCJgDMfEoBPPe1Hth4k/5yA5DyOHwAAEfwQwNj9tWEBhNyELeMkdK6BF2FSOhWEKCGBxnJBBiDpwCR/rSQHse/DqGHs+GtFUyKESSA9yH3X/1efFoA8/zjAfN8SfswAxgA33zAAVP31B+OeGT+UQOR9Gx8AADB708EDPenhCsSEhJOjbXRcAWShWHnfBCQhqAYAwYlgzoA/v9IkO7Htg/Dh6nh+RXfiXYiL/jL9rX9ZXwvANj8AwLyfPb8ZAQBAON8fQKK990fjHi5/rYDovRsfAAAsPD3BIf4woSDE/YREI1F0pAEt4V/5rYPZYZNGOkGMoMEARgAKpAqyHoORogg3xYVEoquIz74Evdk/Wl8wP81/QYD73yt/sAEVQDnfMEDdfeIH5l4gf4oA1L0Z3wAACrykwRR+bOEbxMkEViNQdG0A8GFLeZGDmGGGhlgBziDngCXAPaPlMg2DnCIbN4yEwqKoSTr9233L/1pfO7/lf1dA+58wgEQAhUA+HzXA8T30h7NeBv/cQNG8018AAAc9W0Ddvm7hK0TdhD2jPXR7gCKhfHm4gtUhhMaIwc1g/wAZ/8YkE/IMwtjiHjdLhHHitwnovfq9238aHz9/+L8ZAPqfOwEqP1D/+F8hgKY97cdGXn8/kcDQfIyfAAAdflSAVj6zYRdFFoQ+Yzk0Tr/2oSU6usFQYa3G9QIUIMIABf/4o++yNYIvocP38sKbooNKTb3xff2/GJ8RAAW/EgD5XxDB8j1q/5dfD8D1/iIGuZ5mv8AAl7v33sAAML+bv6v+22EUxJjE5ONkNGX/dGD8PEv/W6G8Rz1CWeD+/6IAa6QK8eSA8WFEuZZBFyJHif89qv2wP9TfGoBpvloA8l8wQZZ8+z9KHwoAp36qhX5elP/LgLs61t7AACtAo38z/szhMUQwhVOjtXQzfuAg6n1FPcch4IerAyogzb+kwELkXbGPv9vhCXt+P9GiOwjpfZT9mECQHxgAlv4VQOzfLUF3fEH/Qh83P/E+04SlHtW/8cCg+ntegAAewUS/O75H4SMD/gUEY+xzqL5sIOP9Jzz44dQIDoLhoP1/VQACJF3xiL92oO18YL8f4cLIQX3V/dcBE18EAPG+CACvHzSA13xDvwFfOj+kPxbEN97aACwA5DniHoAAH0I2PwY+S2EpA+sERqPVs1q90uEQfCa8LiIECKiCWWDqP3A+0aRJ8YT++yDrfE/+ZSH1CBm97j5dwVtfE0DFfxSAeN87gDe91X7pXya/mb9lA4dfHoBCgTS5Sd6AAAjAgIAC84BoodBBkBKpDDIMtYRjSnmSvZjkG837UzirOc0ptYlm9DCsO6RhJH2yOm3jvAvef8QEdINDntrAswCXwLsfIH63uj09Dh6pvDgCGcO5XqYAojuI+YDeQAA+wHmAILAOqLrNNVHUaSf0rHZv4ul5oHvQZKFOd5Ab6mjPmngz5+wtmvwqIQE85DleI4hLTb/iAcGDRd8RASX+LIAtXyE+R/qMfaCevXvnwOVDEZ7tQLq7EfkWngAABsBQgHzsT2pyCzjSSWqI8sw3u+Ih+657vuQyDa1Ok6kaD2M4UenYa1F88WEWu975DePVi5lAKwDpQxOfA0HoPfo/oR8bvN290L55HuA+PIDVwsyfCoCM+4341B4AAAqAAoCJaPDrJsIDkScwgCrXuAFiNvwKPEikMM1fzQKoIE8ct5orWGo+PS0hKjuHuUtj50u8ALHA3QMSXw8CK37Vf2gfAPwtgBD/fF7zQD0DzEG0nsdAvftreNjeAAAYf+DAmyr9Kt62lMnlb4CnbLfLYgQ8cnzhY8jNYAyjJ0mOtPcI7GgpTP1vIRI7m7mBo/9Lt8DMQS9C1F8vQgW+rj7e3zv8XIBU/4wfNX+wxaIBch6VwIU7mjkkngAALH+wgHuuPioO8mTJJ3c1I2b3w+IPfIH9J+PaTXWLlKcHzu135mzfaKh9ZiEBe8Q5yaPni/lA+wDmwtWfGUJaPif+kx8xfP0AMb+ZHwj/K8UIwcCe3ECXO0q5aF4AACJ/hEA2KzqtT/HODhG2uyWg946iHLzSvXNjw42Zy9jnMg6xNyts32jqvRnhCvxreiQj2MxsAP7BXILR3yqCVz7oPpsfIX1fwJKAIl81PrAE0gIC3s5AnrtKubfeAAAA/++/rOkkryhyzU2KNIemUzc84iz8rv2I5ABN7k1vJ2GN3jUCLKIqH/zOYTY8wHq+Y/mMt0DMwoiDO574QipAVX7lnwY9hMFewF/fAb6QhMdCQd7nQGC7fDmDHkAAFH/OP61oyu7U8+sNLDQ/Jgb21uJU/Kk9wiQ8DYQOiueyzMr0CmxnauM8jKEMfUx602QHDRCBPMM4wuve9YIigSv+4h8qPWtBU8Bb3w3+XYSEQoIe6MB/O2G5z15AAAo/3T++KPpujLPIjZS0OuZS9tniXLxvvcVkA43FTpmnjU0cdCXsP6rZPI4hCX1iusjkOQzQQQTDdcLrXuHCF4Ej/uOfP/1XwVSAXp8d/hPEasKG3voAQXuuOdHeQAAuf40/2Kqv6tq3eg71c7tnWLd+Ijt7wL3GZD5NtQ5ZqAMOB/Rka2Prn7yRoRo9Nbrm4/aMqgDTwykC8t7BQbpAhH7uXy8+V0EzgK8fBn4oxCZCi57UwLW7efnSHkAAIr+gv8ssjmeM/2HULq/Oblh3TSJSe4j9wqQ3zYtOvKi2Ttb006qtLCo8kSES/Tr60GPGTJwAoQM9AvGez0ECQKB+9V85P87BN4C5Xxs9/cPEAsve2gC9u3L50d5AADK/k//yrZ0n7cezkzwvca2Nty0iU3tqfcJkPM2VjzgpKw8ItOup8SzOPJAhAD1Mew7jyky5QGtDT0MoXvSAxcEZvzTfD4EYgQ/AtV8pPZBD7sLKHttAlruxOdUeQAAHf9E/9y2sqfHMT88W6/ltULbJ4pS7Er4+Y/qNhJB7aVAOV/PCqYeuOnxOYS79YLsU49+Mv4BSQ8uDHJ7ggOWBvL8vXxqBRkFOgHGfAD2wQ5cDBt7igIO763naHkAAIP/Wv9UvmWxpUfDPNelU8Ki2oiKRuti+AWQBjfYQFGnojtg0BCk+LnC8TuE3PUZ7E2PRzIzAcMPKwxme9QCfQfN/bl8egaHBf4AtXxB9SYOvQwTe4kC1u6I51l5AAApAFv/ksiHsPlOFjkwo7/CpNn9ioXqO/j9j+82W0a/qeI4fs9foMK/Q/FAhFH21utMjykyLQHiEDkMP3vMAc0JOACafFYG3gYAAaV8V/QiDUINDHtmApfududNeQAA6gCN/zDHhaXkQBE7cp/1yp3X04u16ZD3tY9CNmlK/qsNN83OnJxVxnfvfoQg9nfrD495MeH/6hDGDDF7t/9kDL0BX3wZBR4I0wChfFbzCgy2DQN7qAKa7jjnQHkAAE0BFACox6Wm1ELOOzGeL87M1wqMS+jW9siPTDbvSPysbjoQ0cab5MWy74KEkPWP6uCOqTBI/8oQ2gwye33+xguPAW18fATgB4EArHzb8hULwA0Me6YCae635h55AACVATEAGMiqpjhDYjxtnm3ORNdsjFrnuvbkj4A26kgKrYg6CtKzmz/FT++RhH/1WurXjnwwLP/fEPYMLHta/mkLkwF1fNYDnQfs/7V8IvJtCgQO/3qwAoLujOYYeQAA5QE8AKrI+qRnQa8+RqCtzZDW8Ywg5rj2FZDkNgpL7KsWNkjSVZz+w23up4Tx9ZXqx45zMG7/lxFaDQh7JQCNCJ0Bsnxq/2b79vnFfG/x4gk9Du962QLV7ovmI3kAAA==', [[0,0],[1,0.25],[2,0.5],[3,0.75],[4,1.0],[5,1.25],[6,1.5],[7,1.75],[8,2.0],[9,2.25],[10,2.5],[11,2.75],[12,3.0],[13,3.25],[14,3.5],[15,3.75],[16,4.0],[17,4.25],[18,4.5],[19,4.75],[0,5.0],[1,5.25],[2,5.5],[3,5.75],[4,6.0],[5,6.25],[6,6.5],[7,6.75],[8,7.0],[9,7.25],[10,7.5],[11,7.75],[12,8.0],[13,8.25],[14,8.5],[15,8.75],[16,9.0],[17,9.25],[18,9.5],[19,9.75],[20,10.9],[21,11.1],[22,11.3],[23,11.5],[24,11.7],[25,11.9],[26,12.1],[27,12.3],[28,12.5],[29,12.7],[30,12.9],[31,13.1],[32,13.3],[33,13.5],[34,13.7],[35,13.9],[36,14.1],[37,14.3],[38,14.5],[39,14.7],[20,14.9],[21,15.1],[22,15.3],[23,15.5],[24,15.7],[25,15.9],[26,16.1],[27,16.3],[28,16.5],[29,16.7],[30,16.9],[31,17.1],[32,17.3],[33,17.5],[34,17.7],[35,17.9],[36,18.1],[37,18.3],[38,18.5],[39,18.7]]] };
  // lit un GLB : { erreur, detail } ou la fiche A de l'avatar (scene d'origine, jamais affichee : chaque avatar affiche en est un clone)
  async function avatarLire(ab, tour) {
    let J; try { J = glbSplit(ab).json; } catch (e) { return { erreur: 'file', detail: String(e && e.message || e) }; }
    if (!(J.skins || []).length) return { erreur: 'skin' };
    let gl; try { gl = await loader.parseAsync(ab, ''); } catch (e) { return { erreur: 'file', detail: String(e && e.message || e) }; }
    const sc = gl.scene || (gl.scenes || [])[0]; let skin = 0, tris = 0; const tex = new Set(), os = {}, noms = new Map(), jeu = new Set();
    if (!sc) return { erreur: 'file', detail: '' };
    sc.traverse(o => {
      if (!o.name) { o.name = 'av_' + o.uuid.replace(/-/g, ''); noms.set(o.uuid, o.name); }   // une animation vise un noeud sans nom par son uuid, qu'un clone n'a plus
      if (o.isLight || o.isCamera) o.visible = false;
      if (!o.isMesh) return;
      if (o.isSkinnedMesh) { skin++; for (const b of o.skeleton.bones) jeu.add(b); }
      const n = o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count; tris += n / 3;
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) for (const k in m) if (m[k] && m[k].isTexture) tex.add(m[k]);
    });
    if (!skin) return { erreur: 'skin' };
    sc.traverse(o => { if (!jeu.has(o)) return; const k = avOs(o.name); if (k && !os[k]) os[k] = o; });
    const clips = (gl.animations || []).map(c => { for (const t of c.tracks) { const i = t.name.indexOf('.'), n = noms.get(t.name.slice(0, i)); if (n) t.name = n + t.name.slice(i); } return c; });
    let cote = 0; for (const t of tex) { const i = t.image; if (i) cote = Math.max(cote, i.width || 0, i.height || 0); }
    const pose0 = []; sc.traverse(o => pose0.push([o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]));
    const A = { sc, os, clips, pose0, tex, tour: 0, info: { size: ab.byteLength, tris: Math.round(tris), images: tex.size, cote, os: jeu.size, humain: ['cuisseL', 'cuisseR', 'tibiaL', 'tibiaR', 'brasL', 'brasR'].every(k => os[k]), anims: clips.map(c => c.name) } };
    try { avatarPrepare(A, tour | 0); } catch (e) { avatarLibere(A); return { erreur: 'file', detail: String(e && e.message || e) }; }
    return A;
  }
  // animation du fichier qui correspond le mieux au mot cherche : le nom le plus court, sans pas de cote, recul, saut...
  function avClip(clips, oui) {
    const l = clips.filter(c => c.duration > 0 && oui.test(c.name) && !/back|strafe|left|right|jump|crouch|sneak|turn|start|stop|attack|shoot|gun|carry|hold|sit|lying|laying|death/i.test(c.name)).sort((a, b) => a.name.length - b.name.length);
    if (!l.length) return null;
    const c = l[0].clone();
    for (const t of c.tracks) {   // sur place : l'avancee eventuelle de l'animation est retiree (c'est la page qui deplace l'avatar)
      if (!/\.position$/.test(t.name) || t.times.length < 2 || !(t.values instanceof Float32Array) || t.values.length !== t.times.length * 3) continue;
      const v = t.values = t.values.slice(), n = t.times.length, t0 = t.times[0], d = t.times[n - 1] - t0;
      if (d > 0) for (let k = 0; k < 3; k++) { const e = v[(n - 1) * 3 + k] - v[k]; for (let i = 0; i < n; i++) v[i * 3 + k] -= e * (t.times[i] - t0) / d; }
    }
    return c;
  }
  // oriente, met a 1,75 m, pieds a 0, et complete les animations : repos, marche, course et assis fabriques avec les os reconnus quand le fichier ne les a pas
  function avatarPrepare(A, tour) {
    const os = A.os, G = new THREE.Group(), H = new THREE.Group(), v = new THREE.Vector3(), w = new THREE.Vector3(), q = new THREE.Quaternion(), qp = new THREE.Quaternion(), pos = (o, r) => r.setFromMatrixPosition(o.matrixWorld);
    A.tour = tour & 3; const remet = P0 => { for (const [o, p, r, s] of P0) { o.position.copy(p); o.quaternion.copy(r); o.scale.copy(s); } G.updateMatrixWorld(true); };
    G.add(H); H.add(A.sc); remet(A.pose0);
    // avant : la gauche du personnage est a sa gauche ; sans os reconnus, +Z (regle du glTF)
    const pr = os.cuisseL && os.cuisseR ? ['cuisseL', 'cuisseR'] : os.brasL && os.brasR ? ['brasL', 'brasR'] : null; let a = 0;
    if (pr) { pos(os[pr[0]], v).sub(pos(os[pr[1]], w)); if (Math.hypot(v.x, v.z) > 1e-6) a = Math.round(Math.atan2(-v.z, v.x) / (Math.PI / 2)) * Math.PI / 2; }
    H.rotation.y = Math.PI - a + A.tour * Math.PI / 2; G.updateMatrixWorld(true);
    const cl = A.jeu = { idle: avClip(A.clips, /idle|stand|breath|rest/i), walk: avClip(A.clips, /walk|marche/i), run: avClip(A.clips, /run|jog|sprint/i), fly: avClip(A.clips, /fly|flying|hover/i), sit: null }; A.fait = { idle: !!cl.idle, walk: !!cl.walk, run: !!cl.run, fly: !!cl.fly };
    const os2 = []; A.sc.traverse(o => { if (o.isBone) os2.push(o); });
    const photo = () => A.pose0.map(([o]) => [o, o.position.clone(), o.quaternion.clone(), o.scale.clone()]);
    const instant = c => { const m = new THREE.AnimationMixer(A.sc); m.clipAction(c).play(); m.update(0); const r = photo(); m.stopAllAction(); m.uncacheRoot(A.sc); remet(r); return r; };
    // dirige l'os b (vers son enfant e) dans la direction d, dans le repere de l'avatar (-Z devant, +X a droite)
    const vise = (b, e, d) => {
      if (!b || !e) return; pos(e, v).sub(pos(b, w)); if (v.lengthSq() < 1e-12) return; v.normalize(); w.set(d[0], d[1], d[2]).normalize();
      q.setFromUnitVectors(v, w); q.multiply(b.getWorldQuaternion(qp)); b.parent.getWorldQuaternion(qp); b.quaternion.copy(qp.invert().multiply(q)); b.updateWorldMatrix(false, true);
    };
    const bout = o => o && (o.children.find(c => c.isBone && !/twist|roll/i.test(c.name)) || null);
    const membre = (n1, n2, d1, d2) => { vise(os[n1], os[n2] || bout(os[n1]), d1); if (os[n2]) vise(os[n2], bout(os[n2]), d2); };
    // 1.16.72 : bras ; si les pouces ont des os, l'avant-bras tourne sur lui-meme (la moitie prise par le bras) pour que le pouce pointe vers p : main contre la cuisse debout, a plat sur le genou assis
    const pouce = {}; for (const c of 'LR') if (os['avant' + c]) os['avant' + c].traverse(o => { if (o.isBone && /thumb/i.test(o.name)) pouce[c] = o; });
    const bras = (c, d1, d2, p) => {
      membre('bras' + c, 'avant' + c, d1, d2); const b = os['bras' + c], a = os['avant' + c], m = bout(a), t = pouce[c]; if (!t || !m) return;
      const ecart = () => { const x = pos(m, new THREE.Vector3()).sub(pos(a, w)).normalize(), u = pos(t, new THREE.Vector3()).sub(pos(m, w)).projectOnPlane(x), g = new THREE.Vector3(...p).projectOnPlane(x); return u.lengthSq() < 1e-12 || g.lengthSq() < 1e-6 ? 0 : Math.atan2(x.dot(w.crossVectors(u, g)), u.dot(g)); };
      const roule = (o, e, r) => { const x = pos(e, new THREE.Vector3()).sub(pos(o, w)).normalize(); q.setFromAxisAngle(x, r).multiply(o.getWorldQuaternion(qp)); o.parent.getWorldQuaternion(qp); o.quaternion.copy(qp.invert().multiply(q)); o.updateWorldMatrix(false, true); };
      roule(b, a, ecart() / 2); vise(a, m, d2); roule(a, m, ecart());
    };
    // jambe ; squelettes ou le pied n'est pas attache au tibia (Quaternius) : il est porte par lui, comme dans la pose de base
    const libre = {}; for (const c of 'LR') { const t = os['tibia' + c], p = os['pied' + c]; let x = p; while (x && x !== t) x = x.parent; libre[c] = !!(t && p && !x); }
    const jambe = (c, d1, d2) => {
      const t = os['tibia' + c], p = os['pied' + c]; if (!libre[c]) return membre('cuisse' + c, 'tibia' + c, d1, d2);
      const M = t.matrixWorld.clone().invert().multiply(p.matrixWorld), porte = () => { p.parent.matrixWorld.clone().invert().multiply(t.matrixWorld).multiply(M).decompose(p.position, p.quaternion, p.scale); p.updateWorldMatrix(false, true); };
      vise(os['cuisse' + c], t, d1); porte(); vise(t, p, d2); porte();
    };
    const cles = (nom, T, n, f) => {   // n poses regulieres (n = 1 : pose fixe) -> animation
      const t = [], K = os2.map(() => [[], []]);
      for (let i = 0; i < n + (n > 1); i++) { remet(base); f(i / n * 2 * Math.PI); t.push(n > 1 ? i / n * T : 0); os2.forEach((o, k) => { K[k][0].push(...o.position.toArray()); K[k][1].push(...o.quaternion.toArray()); }); }
      return new THREE.AnimationClip(nom, T, os2.flatMap((o, k) => [new THREE.VectorKeyframeTrack(o.name + '.position', t, K[k][0]), new THREE.QuaternionKeyframeTrack(o.name + '.quaternion', t, K[k][1])]));
    };
    let base = A.pose0; const hum = A.info.humain, S = { L: -1, R: 1 };
    if (cl.idle) base = instant(cl.idle);
    else if (hum) {
      const wk = cl.walk || cl.run;   // 1.16.72 : bras, mains et doigts partent de la marche du fichier : en pose de depart (bras ecartes), les paumes regardent souvent vers l'avant
      if (wk) { const br = new Set(); for (const k of ['brasL', 'brasR']) os[k].traverse(o => br.add(o)); const P = instant(wk).filter(x => br.has(x[0])).map(([o, , r]) => [o, r]); remet(A.pose0); for (const [o, r] of P) o.quaternion.copy(r); G.updateMatrixWorld(true); }
      for (const c of 'LR') bras(c, [S[c] * 0.16, -1, 0.02], [S[c] * 0.1, -1, -0.12], [-S[c] * 0.35, 0, -1]); base = photo(); cl.idle = cles('idle', 1, 1, () => {}); }
    else if (cl.walk || cl.run) { base = instant(cl.walk || cl.run); cl.idle = cles('idle', 1, 1, () => {}); }
    if (hum) {
      const pas = (am, pli, br, cd) => ph => { for (const c of 'LR') {
        const p = ph + (c === 'L' ? 0 : Math.PI), x = Math.sin(p) * am, k = pli * (0.12 + 0.88 * Math.max(0, Math.cos(p))), y = -Math.sin(p) * br;
        jambe(c, [S[c] * 0.03, -Math.cos(x), -Math.sin(x)], [S[c] * 0.02, -Math.cos(x - k), -Math.sin(x - k)]);
        membre('bras' + c, 'avant' + c, [S[c] * 0.16, -Math.cos(y), -Math.sin(y)], [S[c] * 0.08, -Math.cos(y + cd), -Math.sin(y + cd)]); } };
      if (!cl.walk) cl.walk = cles('walk', 1.05, 16, pas(0.45, 0.8, 0.4, 0.25));
      if (!cl.run) cl.run = A.fait.walk ? null : cles('run', 0.7, 16, pas(0.75, 1.5, 0.7, 1.3));
      cl.sit = cles('sit', 1, 1, () => { for (const c of 'LR') { jambe(c, [S[c] * 0.12, -0.05, -1], [0, -1, -0.03]); const d1 = [S[c] * 0.18, -1, -0.38], av = os['avant' + c], m = bout(av); membre('bras' + c, 'avant' + c, d1, [0, -0.35, -1]);
        const L = m ? pos(m, new THREE.Vector3()).distanceTo(pos(av, w)) : 1, s = m ? Math.min(0.8, Math.max(0.1, (pos(av, w).y - pos(os['tibia' + c], v).y) / L - 0.62)) : 0.33;   // la main arrive juste au-dessus du genou
        bras(c, d1, [-S[c] * 0.05, -s, -Math.sqrt(1 - s * s)], [-S[c], 0, 0]); } });
      // 1.16.70 : vol : jambes pendantes, une un peu pliee, bras ecartes vers l'arriere, leger battement ; c'est le corps entier que la page penche en avant (avVol)
      if (!cl.fly) cl.fly = cles('fly', 2.4, 12, ph => { const o = Math.sin(ph) * 0.07; jambe('L', [-0.05, -1, 0.06 + o], [-0.04, -1, 0.3 + o]); jambe('R', [0.05, -1, -0.22 - o], [0.04, -1, 0.55 - o]); for (const c of 'LR') membre('bras' + c, 'avant' + c, [S[c] * (0.55 + o), -1, 0.4], [S[c] * (0.35 + o), -1, 0.25]); });
      cl.lie = cles('lie', 1, 1, () => { for (const c of 'LR') { jambe(c, [S[c] * 0.04, -1, 0], [S[c] * 0.04, -1, 0]); bras(c, [S[c] * 0.16, -1, 0], [S[c] * 0.1, -1, 0], [-S[c] * 0.35, 0, -1]); } });
    }
    const boite = () => { const b = new THREE.Box3(); G.updateMatrixWorld(true); A.sc.traverse(o => { if (!o.isMesh || !visibleUp(o)) return; if (o.isSkinnedMesh) { o.computeBoundingBox(); b.union(o.boundingBox.clone().applyMatrix4(o.matrixWorld)); o.boundingBox = null; } else b.expandByObject(o); }); return b; };
    // 1.16.75 : variante feminine : la marche, la course et le repos captes, poses sur les os de l'avatar, quel que soit le fichier ; l'original reste dans A.jeu
    A.fem = A.poseur = null; A.danses = new Map(); const dt = os.hips && os.dos && ['L', 'R'].every(c => os['pied' + c] && bout(os['avant' + c]));
    if (hum && dt) {
      const pt = o => pos(o, new THREE.Vector3()), qm = o => o.getWorldQuaternion(new THREE.Quaternion()), monde = (o, r) => { o.quaternion.copy(qm(o.parent).invert().multiply(r)); o.updateWorldMatrix(false, true); };
      const dos = []; for (let x = os.tete && os.tete.parent; x && x !== os.hips; x = x.parent) dos.unshift(x); if (!dos.includes(os.dos)) dos.splice(0, dos.length, os.dos);
      const mains = new Set(); for (const k of ['brasL', 'brasR']) os[k].traverse(o => mains.add(o)); const debout = base; remet(debout); const sol = boite().min.y; base = A.pose0.map((x, i) => mains.has(x[0]) ? debout[i] : x);   // doigts de la pose debout, le reste dans la pose de depart
      remet(A.pose0); const dy = sol - boite().min.y, r0 = new Map([os.hips, os.tete, os.piedL, os.piedR, ...dos].filter(Boolean).map(o => [o, qm(o)])), h0 = pt(os.hips), Lg = pt(os.cuisseL).distanceTo(pt(os.tibiaL)) + pt(os.tibiaL).distanceTo(pt(os.piedL)), bas = ['L', 'R'].flatMap(c => [os['pied' + c], bout(os['pied' + c])]).filter(Boolean).map(o => [o, pt(o).y + dy]);   // dy : le sol de la page est celui de la pose debout du fichier
      // 1.16.80 : bras degages selon la carrure et les vetements : demi-largeur du corps (sans les bras) par tranche de hauteur, epaisseur des manches et des mains, dans la pose debout ;
      // pendant la marche, chaque bras s'ouvre juste assez pour laisser un vide au coude et a la main
      const TR = 48, larg = new Float32Array(TR), ep = { L: [0, 0], R: [0, 0] }; remet(debout); const bb = boite(), hh = bb.max.y - bb.min.y || 1, x0 = pt(os.hips).x, tr1 = y => Math.max(0, Math.min(TR - 1, Math.floor((y - bb.min.y) / hh * TR)));
      { const qui = new Map(); for (const c of 'LR') { os['bras' + c].traverse(o => qui.set(o, c + 0)); os['avant' + c].traverse(o => qui.set(o, c + 1)); }
        const T2 = Array.from({ length: TR }, () => []), E2 = {}, ax = {}, m = new THREE.Vector3(); for (const c of 'LR') { E2[c + 0] = []; E2[c + 1] = []; ax[c + 0] = [pt(os['bras' + c]), pt(os['avant' + c])]; ax[c + 1] = [pt(os['avant' + c]), pt(bout(os['avant' + c]))]; }
        A.sc.traverse(o => { if (!o.isSkinnedMesh || !visibleUp(o)) return; const J = o.geometry.attributes.skinIndex, W2 = o.geometry.attributes.skinWeight, n = J.count, st = Math.max(1, Math.floor(n / 6000));
          for (let i = 0; i < n; i += st) { const p = [W2.getX(i), W2.getY(i), W2.getZ(i), W2.getW(i)], k = p.indexOf(Math.max(...p)), r = qui.get(o.skeleton.bones[[J.getX(i), J.getY(i), J.getZ(i), J.getW(i)][k]]); o.getVertexPosition(i, m).applyMatrix4(o.matrixWorld);
            if (!r) T2[tr1(m.y)].push(Math.abs(m.x - x0)); else { const [a, b] = ax[r], u = b.clone().sub(a), t = m.clone().sub(a).dot(u) / (u.lengthSq() || 1); if (t > 0.3 && t < 1) E2[r].push(m.distanceTo(a.clone().addScaledVector(u, t))); } } });
        const q9 = (L, q) => { L.sort((x, y) => x - y); return L.length ? L[Math.min(L.length - 1, Math.floor(L.length * q))] : 0; }; T2.forEach((L, i) => { larg[i] = q9(L, 0.97); }); for (const c of 'LR') ep[c] = [q9(E2[c + 0], 0.7), q9(E2[c + 1], 0.7)]; }
      const ouvre = (d, c, a) => { const e = Math.min(1.3, Math.asin(Math.max(-1, Math.min(1, d[0] * S[c]))) + a), r = Math.hypot(d[1], d[2]) || 1, k = Math.cos(e) / r; return [Math.sin(e) * S[c], d[1] * k, d[2] * k]; };
      const vide = (c, d1, d2) => {   // plus petit angle qui laisse 1 cm au coude et 4 cm a la main (pour 1,75 m) ; 17 degres au plus ; l'avant-bras retombe plus droit
        const o = pt(os['bras' + c]), e = pt(os['avant' + c]), l1 = o.distanceTo(e), l2 = e.distanceTo(pt(bout(os['avant' + c]))), k = hh / 1.75;
        for (let a = 0; ; a += 0.02) { const u = ouvre(d1, c, a), w2 = ouvre(d2, c, a * 0.6); let bon = true;
          for (const [s1, s2, r, m] of [[0.9, 0, ep[c][0], 0.01], [1, 0.6, ep[c][1], 0.025], [1, 1, ep[c][1], 0.04], [1, 1.35, ep[c][1] * 0.6, 0.04]]) { const x = (o.x - x0) * S[c] + (u[0] * l1 * s1 + w2[0] * l2 * s2) * S[c], i = tr1(o.y + u[1] * l1 * s1 + w2[1] * l2 * s2); if (x - r - Math.max(larg[Math.max(0, i - 1)], larg[i], larg[Math.min(TR - 1, i + 1)]) < m * k) bon = false; }
          if (bon || a >= 0.3) return a; }
      };
      A.ecart = {};
      const joue = (nom, [T, n, d, suite], libre) => {
        const s = atob(d), v = new Int16Array(Uint8Array.from(s, c => c.charCodeAt(0)).buffer), P = [], ou = { L: 0, R: 0 };
        if (libre) { remet(debout); ['L', 'R'].forEach((c, k) => { const m = [0, 0, 0, 0, 0, 0]; for (let im = 0; im < n; im++) for (let j = 0; j < 6; j++) m[j] += v[im * 47 + 2 + k * 12 + j] / 32000 / n; ou[c] = vide(c, m.slice(0, 3), m.slice(3)); }); ou.L = ou.R = Math.max(ou.L, ou.R); A.ecart[libre] = ou.L; }
        for (let im = 0; im < n; im++) {
          remet(base); const f = i => v[im * 47 + i] / 32000, dir = i => [f(i), f(i + 1), f(i + 2)], rot = i => new THREE.Quaternion(f(i), f(i + 1), f(i + 2), f(i + 3)).normalize(), pose = (o, r) => monde(o, r.clone().multiply(r0.get(o)));
          const rh = rot(26), rb = rot(30), p = h0.clone(); p.x += f(0) * Lg; p.z += f(1) * Lg;
          for (let t = 0; t < 2; t++) {   // la hauteur du bassin vient du pied qui porte
            pose(os.hips, rh); os.hips.position.copy(os.hips.parent.worldToLocal(p.clone())); os.hips.updateWorldMatrix(false, true);
            ['L', 'R'].forEach((c, k) => { jambe(c, dir(8 + k * 12), dir(11 + k * 12)); pose(os['pied' + c], rot(38 + k * 4)); }); if (!t) p.y += f(46) * Lg - Math.min(...bas.map(([o, y]) => pt(o).y - y));
          }
          dos.forEach((o, i) => pose(o, rh.clone().slerp(rb, Math.min(1, (i + 1) / Math.max(1, dos.length - 1))))); if (os.tete) pose(os.tete, rot(34));
          ['L', 'R'].forEach((c, k) => bras(c, ouvre(dir(2 + k * 12), c, ou[c]), ouvre(dir(5 + k * 12), c, ou[c] * 0.6), [-S[c] * 0.35, 0, -1])); P.push(os2.map(o => [o.position.toArray(), o.quaternion.toArray()]));
        }
        const L = suite || P.map((x, i) => [i, T * i / n]), h = L.map(x => x[1]).concat(T), I = L.map(x => x[0]).concat(L[0][0]);
        return new THREE.AnimationClip(nom, T, os2.flatMap((o, k) => [new THREE.VectorKeyframeTrack(o.name + '.position', h, I.flatMap(i => P[i][k][0])), new THREE.QuaternionKeyframeTrack(o.name + '.quaternion', h, I.flatMap(i => P[i][k][1]))]));
      };
      A.fem = { walk: joue('walk', AV_FEM.walk, 'fem'), run: joue('run', AV_FEM.run), idle: joue('idle', AV_FEM.idle) };
      const mixte = base; base = debout;
      A.poseur = (nom, M, libre) => {   // 1.16.77 : une danse, posee a la demande : l'original reprend sa place de mesure le temps du calcul
        const p = H.position.clone(), s = H.scale.x; H.position.set(0, 0, 0); H.scale.setScalar(1); H.add(A.sc); base = mixte;
        try { return joue(nom, M, libre); } finally { base = debout; remet(A.pose0); H.remove(A.sc); A.sc.updateMatrixWorld(true); H.position.copy(p); H.scale.setScalar(s); G.updateMatrixWorld(true); }
      };
    }
    remet(base);
    let b = boite(); const h = b.max.y - b.min.y; if (!(h > 1e-6) || !Number.isFinite(h)) throw new Error('taille nulle');
    A.info.haut = h; H.scale.setScalar(AV_H / h); G.updateMatrixWorld(true); b = boite();
    if (os.hips) pos(os.hips, v); else b.getCenter(v);
    H.position.set(-v.x, -b.min.y, -v.z); G.updateMatrixWorld(true); A.boite = boite();
    A.assise = 0; A.recul = 0.15;   // recul : du bassin a l'arriere des fesses, assis (1.16.81)
    if (cl.sit) {   // dessous des cuisses et du bassin une fois assis : il touche le siege
      instant(cl.sit); const zs = [], ys = [], bas = new Set([os.hips, os.cuisseL, os.cuisseR].filter(Boolean));
      A.sc.traverse(o => { if (!o.isSkinnedMesh) return; const J = o.geometry.attributes.skinIndex, W2 = o.geometry.attributes.skinWeight, n = J.count, st = Math.max(1, Math.floor(n / 4000));
        for (let i = 0; i < n; i += st) { const p = [W2.getX(i), W2.getY(i), W2.getZ(i), W2.getW(i)], m = p.indexOf(Math.max(...p)); if (bas.has(o.skeleton.bones[[J.getX(i), J.getY(i), J.getZ(i), J.getW(i)][m]])) { ys.push(o.getVertexPosition(i, v).applyMatrix4(o.matrixWorld).y); if (o.skeleton.bones[[J.getX(i), J.getY(i), J.getZ(i), J.getW(i)][m]] === os.hips) zs.push(v.z); } } });
      zs.sort((x, y) => x - y); if (zs.length > 20) A.recul = Math.max(0.05, Math.min(0.4, zs[Math.floor(zs.length * 0.95)] - pos(os.hips, w).z));
      ys.sort((x, y) => x - y); A.assise = ys.length ? ys[Math.floor(ys.length * 0.05)] : pos(os.cuisseL, v).y - 0.07;
    }
    remet(A.pose0); H.remove(A.sc); A.sc.updateMatrixWorld(true);
    A.H = { p: H.position.clone(), r: H.rotation.y, s: H.scale.x };
  }
  function avatarLibere(A) { if (!A || !A.sc) return; for (const t of A.tex) { t.dispose(); if (t.image && t.image.close) t.image.close(); } A.sc.traverse(o => { if (!o.isMesh) return; o.geometry.dispose(); for (const m of Array.isArray(o.material) ? o.material : [o.material]) m.dispose(); if (o.skeleton) o.skeleton.dispose(); }); A.sc = null; }
  // un exemplaire affichable : squelette et matieres a lui, geometrie et images partagees
  const avStyle = (av, gait) => (av & 1 ? 1 : gait ? 2 : 0);   // 1.16.79 : 1 : variante feminine ; 2 : marche souple choisie ; 0 : animations du fichier
  function avatarGlb(A, mat, style) {   // style : avStyle
    const fem = style === 1; if (style === 2 && A.poseur && !A.hom) A.hom = { walk: A.poseur('walk', AV_HOM, 'hom') };
    const G = new THREE.Group(), H = new THREE.Group(), c = A.sc.clone(true), de = new Map(), va = []; H.position.copy(A.H.p); H.rotation.y = A.H.r; H.scale.setScalar(A.H.s); G.add(H); H.add(c);
    const paire = (a, b) => { de.set(a, b); for (let i = 0; i < a.children.length; i++) paire(a.children[i], b.children[i]); }; paire(A.sc, c);
    const ms = new Map(), mm = (m, o) => { let n = ms.get(m); if (!n) { n = m.clone(); mat(n, o); ms.set(m, n); } return n; };
    for (const [a, b] of de) { if (!b.isMesh) continue; b.material = Array.isArray(a.material) ? a.material.map(m => mm(m, b)) : mm(a.material, b); if (!a.isSkinnedMesh) continue;
      const s = a.skeleton.clone(); s.bones = s.bones.map(o => de.get(o) || o); b.bind(s, a.bindMatrix); b.frustumCulled = false; va.push(b); }
    const mx = new THREE.AnimationMixer(c), I = { A, mx, ac: {}, peaux: va, course: 0, fem: !!(fem && A.fem), hom: !!(style === 2 && A.hom), dn: '', dp: {} };
    for (const k of ['idle', 'walk', 'run', 'fly', 'sit', 'lie']) { const c = fem && A.fem && A.fem[k] || style === 2 && A.hom && A.hom[k] || A.jeu[k]; if (c) { I.ac[k] = mx.clipAction(c); I.ac[k].play(); } }
    avGlbPose(I, 'idle'); G.userData.limbs = []; G.userData.glb = I; return G;
  }
  function avGlbPoids(I, p) { const s = Object.keys(I.ac); for (const k of s) { I.ac[k].enabled = true; I.ac[k].setEffectiveWeight(p[k] || 0); } }
  function avGlbPose(I, k) { avGlbPoids(I, { [I.ac[k] ? k : 'idle']: 1 }); I.mx.update(0); for (const o of I.peaux) { o.boundingSphere = null; o.boundingBox = null; } }
  // 1.16.77 : danse id ('' : aucune) : l'image vient de l'heure du serveur (tout le monde ensemble) ; fondu d'un tiers de seconde ; rend le poids total des danses
  function avGlbDanse(I, id, dt, w) {
    let k = ''; const x = id && I.A.poseur && danLib ? danLib.get(id) : null;
    if (x) { k = 'd:' + id; if (!I.ac[k]) { if (!I.A.danses.has(id)) I.A.danses.set(id, I.A.poseur(k, x.data)); const a = I.ac[k] = I.mx.clipAction(I.A.danses.get(id)); a.play(); a.setEffectiveTimeScale(0); } }
    if (k && !(k in I.dp)) I.dp[k] = 0; let t = 0; const h = danHeure();
    for (const q of Object.keys(I.dp)) { const b = q === k ? 1 : 0; I.dp[q] += Math.sign(b - I.dp[q]) * Math.min(Math.abs(b - I.dp[q]), dt * 3); if (I.dp[q] > 0) { const a = I.ac[q]; a.time = h % a.getClip().duration; w[q] = I.dp[q]; t += I.dp[q]; } else if (!b) delete I.dp[q]; }
    if (t > 1) for (const q in I.dp) if (w[q]) w[q] /= t; return Math.min(1, t);
  }
  function avGlbMarche(I, sp, amp, dt, vol, ek, dn) {   // melange repos / marche / course d'apres la vitesse ; vol : 0 a 1
    dt = Math.min(dt, 0.1); sp = I.v = (I.v || 0) + (sp - (I.v || 0)) * Math.min(1, dt * 5);   // 1.16.71 : vitesse lissee : celle des autres visiteurs, mesuree d'apres leurs positions, varie beaucoup
    const vm = Number(cfg.walkSpeed) > 0 ? Number(cfg.walkSpeed) : 3.5, c = Math.min(1, Math.max(0, (sp / vm - 1.4) / 0.35));   // 1.16.72 : course d'apres la vitesse de marche de la region (3,5 m/s par defaut, course a 2,2 fois), plus un seuil fixe de 2,1 m/s : on courait toujours
    I.course += (c - I.course) * Math.min(1, dt * 8);
    const a = I.ac, r = a.run ? (a.walk ? I.course : 1) : 0, m = a.walk || a.run ? amp : 0;
    if (a.walk) a.walk.setEffectiveTimeScale(Math.max(0.5, Math.min(I.fem ? 0.92 : I.hom ? 1.1 : 1.5, sp / 1.6 / (ek || 1))));   /* 1.16.77 : marche feminine a son propre rythme, comme un AO : jamais acceleree */ if (a.run) a.run.setEffectiveTimeScale(Math.max(0.5, Math.min(1.5, sp / 3.5 / (ek || 1))));
    const V = a.fly ? vol || 0 : 0, w = {}, D = dn || Object.keys(I.dp).length ? avGlbDanse(I, dn, dt, w) : 0, s = (1 - V) * (1 - D); avGlbPoids(I, Object.assign(w, { idle: s * (1 - m), walk: a.walk ? s * m * (1 - r) : 0, run: s * m * r, fly: V * (1 - D) })); I.mx.update(dt); return amp > 0 || V > 0 || D > 0;
  }
  // 1.16.70 : vol : le corps se penche en avant (a : radians) autour du bassin
  function avVol(b, a) { b.rotation.x = -a; b.position.set(0, 0.95 * (1 - Math.cos(a)), 0.95 * Math.sin(a)); }
  const AV_VOL = 1.05;
  function avatarCorpsLibere(b) { if (b.userData.glb) { const I = b.userData.glb; I.mx.stopAllAction(); I.mx.uncacheRoot(I.mx.getRoot()); for (const o of I.peaux) o.skeleton.dispose(); b.traverse(o => { if (o.isMesh) for (const m of Array.isArray(o.material) ? o.material : [o.material]) m.dispose(); }); return; } b.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); }
  // apercu anime dans un canevas de la fenetre « Mon avatar » : moteur de rendu a part, rendu a la fermeture
  function avatarScene(cv, A) {
    const r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true, preserveDrawingBuffer: true }), sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, cv.width / cv.height, 0.1, 50), T = new THREE.Group(); sc.add(T); let b = null, mode = 'walk', t = 0, id = 0, fin = false;
    r.setPixelRatio(1); r.setSize(cv.width, cv.height, false); r.setClearColor(0, 0); sc.add(new THREE.HemisphereLight(0xffffff, 0x8f9aa8, 1.9)); const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(-2, 3, -4); sc.add(dl);
    const cadre = () => { const b = A.boite, r = A.info.humain ? 0 : Math.max(-b.min.x, b.max.x, -b.min.z, b.max.z); cam.position.set(0, 1.0, -Math.max(4.9, r * 6)); cam.lookAt(0, 0.9, 0); }; cadre();   // 1.16.74 : un animal est plus long que haut : on recule
    const corps = () => { if (b) { T.remove(b); avatarCorpsLibere(b); } b = avatarGlb(A, m => { if (m.metalness > 0.2) m.metalness = 0.2; }, avStyle(P.myAv, P.myGait)); T.add(b); pose(mode); };   // sans environnement, un metal serait noir
    const pose = m => { mode = m; if (m === 'sit' || m === 'idle') avGlbPose(b.userData.glb, m); avVol(b, m === 'fly' ? 0.8 : 0); if (m === 'sit') b.position.y = 0.5 - A.assise; };
    const pas = dt => { const I = b.userData.glb; if (mode === 'walk' || mode === 'run') { const v = (Number(cfg.walkSpeed) > 0 ? Number(cfg.walkSpeed) : 3.5) * (mode === 'run' ? 2.2 : 1); I.course = mode === 'run' ? 1 : 0; I.v = v; avGlbMarche(I, v, 1, dt); /* 1.16.72 : les vitesses de la region */ } else if (mode === 'fly') avGlbMarche(I, 0, 0, dt, 1); else if (mode === 'idle') I.mx.update(dt); r.render(sc, cam); };
    const boucle = n => { if (fin) return; id = requestAnimationFrame(boucle); const dt = t ? (n - t) / 1000 : 0; if (t && dt < 0.03) return; t = n; pas(Math.min(0.1, dt)); };
    corps(); id = requestAnimationFrame(boucle);
    return { pose, get mode() { return mode; }, tourne() { avatarPrepare(A, A.tour + 1); cadre(); corps(); }, regarde(a) { T.rotation.y += a; }, /* 1.16.70 : tourne la vue, pas l'avatar */ get corps() { return b; },
      image() { r.render(sc, cam); },
      vignette() { const m = mode, y = T.rotation.y; T.rotation.y = -0.45; pose('idle'); r.render(sc, cam); const u = cv.toDataURL('image/png'); T.rotation.y = y; pose(m); return u; },
      ferme() { if (fin) return; fin = true; cancelAnimationFrame(id); T.remove(b); avatarCorpsLibere(b); r.dispose(); r.forceContextLoss(); } };
  }
  // 1.16.71 : fichier envoye aux autres visiteurs : sans les animations que la page n'emploie pas ni les expressions du visage (jamais animees), puis compresse ; les images restent a leur taille
  async function avatarEnvoi(ab, A) {
    let r = ab;
    try {
      const sp = glbSplit(ab), J = sp.json, X = (J.extensionsUsed || []).concat(J.extensionsRequired || []);
      if (!X.some(e => /draco|meshopt/i.test(e))) {
        const bon = new Set(['idle', 'walk', 'run', 'fly'].filter(k => A.fait[k]).map(k => A.jeu[k].name)), nul = w => !(w || []).some(v => v);
        J.animations = (J.animations || []).filter(a => bon.has(a.name)); for (const a of J.animations) a.channels = a.channels.filter(h => h.target.path !== 'weights'); J.animations = J.animations.filter(a => a.channels.length); if (!J.animations.length) delete J.animations;
        for (const m of J.meshes || []) if (nul(m.weights) && !(J.nodes || []).some(n => J.meshes[n.mesh] === m && !nul(n.weights))) { delete m.weights; for (const p of m.primitives) delete p.targets; for (const n of J.nodes) if (J.meshes[n.mesh] === m) delete n.weights; }
        // accesseurs encore employes, renumerotes
        const num = new Map(), L = [], u = i => { if (i === undefined) return i; if (!num.has(i)) { num.set(i, L.length); L.push(J.accessors[i]); } return num.get(i); };
        for (const m of J.meshes || []) for (const p of m.primitives) { for (const t of [p.attributes].concat(p.targets || [])) for (const k in t) t[k] = u(t[k]); if (p.indices !== undefined) p.indices = u(p.indices); }
        for (const s of J.skins || []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = u(s.inverseBindMatrices);
        for (const a of J.animations || []) { const g = new Map(), sm = []; for (const h of a.channels) { if (!g.has(h.sampler)) { const s = a.samplers[h.sampler]; g.set(h.sampler, sm.length); sm.push(Object.assign({}, s, { input: u(s.input), output: u(s.output) })); } h.sampler = g.get(h.sampler); } a.samplers = sm; }
        J.accessors = L; r = await impComp(glbJoin(J, sp.bin), true);
        const B = await avatarLire(r.slice(0), A.tour); if (B.erreur) r = ab; else avatarLibere(B);   // relu avant d'etre envoye : au moindre doute, l'original
      }
    } catch (e) { console.log('[avatar] compression', e); r = ab; }
    return r.byteLength < ab.byteLength ? r : ab;
  }
  let onAvatar = null, avEnv = null, avFin = 0;   // avEnv : { A, jeton } : avatar envoye (ou en cours) sur cette connexion
  const avLa = () => walking && P.ws && P.ws.readyState === 1 && P.id;
  async function avatarPousse() {   // appele toutes les 0,5 s : mon avatar part au serveur quand il change, et a chaque connexion
    const A = MONAV; if (!avLa() || (avEnv ? avEnv.A : null) === A || performance.now() - avFin < 1500) return;
    const E = avEnv = { A }; avFin = performance.now(); if (!A) { if (P.avmax > 0) P.ws.send(JSON.stringify({ t: 'avoff' })); return; }
    if (!(P.avmax > 0)) { if (onAvatar) onAvatar(P.avmax === 0 ? 'off' : 'old'); return; }
    const vif = () => avEnv === E && avLa(), ws = P.ws, src = A.fichier && A.fichier.buf; if (!src) return;
    A.envoi = A.envoi || avatarEnvoi(src, A); const u8 = new Uint8Array(await A.envoi); if (!vif() || P.ws !== ws) return;
    const mo = u8.length / 1048576; if (mo > P.avmax) { ws.send(JSON.stringify({ t: 'avoff' })); if (onAvatar) onAvatar('size', mo, P.avmax); return; }
    const n = Math.max(1, Math.ceil(u8.length / IMP_CHUNK));
    for (let i = 0; i < n; i++) {
      while (ws.bufferedAmount > 120000) { await new Promise(f => setTimeout(f, 40)); if (!vif() || P.ws !== ws) return; }
      const part = u8.subarray(i * IMP_CHUNK, (i + 1) * IMP_CHUNK); let bin = ''; for (let k = 0; k < part.length; k += 8192) bin += String.fromCharCode.apply(null, part.subarray(k, k + 8192));
      ws.send(JSON.stringify({ t: 'avup', tour: A.tour, size: u8.length, i, n, d: btoa(bin) })); await new Promise(f => setTimeout(f, 0)); if (!vif() || P.ws !== ws) return;
    }
    avFin = performance.now();
  }
  // avatars personnels des autres : AVG : cle (fichier + sens) -> { A, t (dernier emploi), rate } ; un seul telechargement a la fois ; reglage avDetail : all, near (moins de 20 m), none
  const avSite = new Map();   // 1.16.72 : empreinte -> adresse des avatars proposes par le site
  const AVG = new Map(), AV_PRES = 20; let avReq = null;
  const avCle = g => g.h + '/' + g.tour, avOk = g => g && typeof g === 'object' && /^[0-9a-f]{16}$/.test(g.h) && Number.isInteger(g.tour) && g.tour >= 0 && g.tour < 4 ? { h: g.h, tour: g.tour, size: g.size } : null;
  function avatarVoulu(q) {
    const d = cfg.avDetail || 'all'; if (!q.glb || !q.g.visible || d === 'none' || (q.k && P.ignored.has(q.k))) return false;
    const r = walking ? W.pos : camera.position; return d !== 'near' || Math.hypot(q.tx - r.x, q.ty - r.y, q.tz - r.z) < AV_PRES + (q.glbA ? 5 : 0);
  }
  function avatarsTick(now) {
    const vus = new Set(); let suiv = null, sd = Infinity;
    for (const q of P.peers.values()) {
      const k = q.glb ? avCle(q.glb) : ''; if (k) vus.add(k); const e = k && AVG.get(k), A = avatarVoulu(q) && e && e.A || null;
      if (e) e.t = now; if ((q.glbA || null) !== A) { avatarSetType(q.g, q.av, q.color, A); q.glbA = A; dirty = true; }
      if (k && !e && avatarVoulu(q)) { const d = camera.position.distanceTo(q.g.position); if (d < sd) { sd = d; suiv = q; } }
    }
    for (const [k, e] of AVG) if (!vus.has(k) && now - e.t > 60000) { AVG.delete(k); if (e.A) avatarLibere(e.A); }   // garde une minute : une coupure ou un aller-retour ne retelecharge pas
    if (avReq && !avReq.lit && now - avReq.t > 15000) avReq = null;
    if (!avReq && suiv && avSite.has(suiv.glb.h)) {   // 1.16.72 : avatar propose par ce site : pris dans son dossier avatars, pas au serveur de presence
      const g = suiv.glb, R = avReq = { id: -1, h: g.h, tour: g.tour, lit: true }, u = avSite.get(g.h);
      fetch(u).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null).then(b => { if (!b) avSite.delete(g.h); else return avatarRange(R, b); }).finally(() => { if (avReq === R) avReq = null; });
    }
    if (!avReq && suiv && P.ws && P.ws.readyState === 1 && P.id) { avReq = { id: suiv.id, h: suiv.glb.h, tour: suiv.glb.tour, parts: [], t: now }; P.ws.send(JSON.stringify({ t: 'avget', id: suiv.id })); }
  }
  async function avatarRecu(m) {
    const r = avReq; if (!r || r.lit || m.id !== r.id) return;
    if (!(Number.isInteger(m.n) && m.n > 0 && m.n <= 8000) || m.h !== r.h) { avReq = null; return; }   // parti, ou avatar change entre-temps
    if (m.i !== r.parts.length || typeof m.d !== 'string') return;
    r.t = performance.now(); try { const b = atob(m.d), u = new Uint8Array(b.length); for (let k = 0; k < b.length; k++) u[k] = b.charCodeAt(k); r.parts.push(u); } catch (e) { avReq = null; return; }
    if (r.parts.length < m.n) return;
    r.lit = true; await avatarRange(r, await new Blob(r.parts).arrayBuffer()); if (avReq === r) avReq = null;
  }
  async function avatarRange(r, ab) {
    let A; try { A = await avatarLire(ab, r.tour); } catch (e) { A = { erreur: 'file', detail: String(e) }; }
    if (A.erreur) { console.log('[avatar] recu', A.erreur, A.detail || ''); A = null; }   // illisible : la forme simple reste, sans nouvel essai
    AVG.set(r.h + '/' + r.tour, { A, t: performance.now() });
  }
  let MONAV = null, monAvN = 0;   // avatar personnel en service (fiche de avatarLire)
  // remplace le corps de l'avatar g par celui du type av (le nom, l'impulsion et le losange ne bougent pas)
  function avatarSetType(g, av, color, A) {
    const old = g.userData.bodyG;
    if (old) { old.parent.remove(old); avatarCorpsLibere(old); }
    let K = g.userData.ech; if (!K) { K = g.userData.ech = new THREE.Group(); g.add(K); }   // 1.16.74 : groupe a l'echelle de la taille choisie
    av = Number.isInteger(av) && av >= 0 && av < AV_N ? av : 0;
    const b = A ? avatarGlb(A, (m, o) => { blendApply(m, o); metalApply(m); }, avStyle(av, g.userData.gait)) : avatarBody(av, color); K.add(b);
    g.userData.bodyG = b; g.userData.av = av; g.userData.gt = undefined;
  }
  // 1.16.74 : taille en centimetres (175 : celle de toujours) ; le nom, l'impulsion et le losange restent a la meme distance de la tete ; assis, c'est l'assise qui ne bouge pas
  const cmOk = v => Number.isInteger(v) && v >= AV_CM[0] && v <= AV_CM[1] ? v : 175, avEch = g => g.userData.cm ? g.userData.cm / 175 : 1, avNom = g => 0.35 + AV_H * avEch(g);
  function avTaille(g, cm) {
    const u = g.userData; u.cm = cmOk(cm); u.ech.scale.setScalar(avEch(g)); avPied(g); if (u.pulse) u.pulse.position.y = avNom(g) - 0.29; if (u.beacon) u.beacon.position.y = avNom(g) + 0.65;
    const l = g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse); if (l) l.position.y = avNom(g); dirty = true;
  }
  function avPied(g) { const u = g.userData; u.ech.position.y = u.bodyG && u.bodyG.userData.sit ? SIT_H * (1 - avEch(g)) : 0; }
  // marche : bras et jambes se balancent selon la vitesse reellement parcourue (les pairs sont lisses, pas animes par le serveur), l'animal fait de petits rebonds ; vrai tant que ca bouge
  function danSimple(b, amp) {   // 1.16.77 : formes simples, ou avatar sans os reconnus : balancement en mesure (120 a la minute), bras leves
    const p = danHeure() * Math.PI * 2, k = 1 - amp; b.userData.saute = true; b.position.y = Math.abs(Math.sin(p)) * 0.07 * k; b.rotation.set(0, Math.sin(p / 4) * 0.5 * k, Math.sin(p) * 0.07 * k);
    for (const l of b.userData.limbs) { if (l.k) { const s = Math.max(0, Math.sin(p) * l.s); l.o.rotation.x = 0.7 * s * k; l.k.rotation.x = -1.1 * s * k; } else l.o.rotation.x = (1.6 + 0.8 * Math.sin(p) * l.s) * k; }
  }
  function avatarGait(g) {
    if (g.userData.guide) return guidePalpite(g.userData);
    const u = g.userData, b = u.bodyG, now = performance.now(), dn = u.danse && !u.sit && !u.fly ? danDe(u.danse) : '', sim = !!(dn && b && !(b.userData.glb && b.userData.glb.A.poseur)); if (dn && !danLib) danCharge();
    if (b && b.userData.saute && !sim) { b.userData.saute = false; b.rotation.set(0, 0, 0); b.position.y = 0; for (const l of b.userData.limbs) { l.o.rotation.x = 0; if (l.k) l.k.rotation.x = 0; } }
    { const s = u.sit ? (u.lie ? 2 : 1) : 0; if (b && (b.userData.sit || 0) !== s) { const o = b.userData.droit; if (o) { b.position.copy(o.p); b.quaternion.copy(o.q); b.userData.droit = null; } avatarSit(g, s); avPied(g); } if (b && s) avatarPenche(b, u.inc); }
    if (u.sit) { u.gt = undefined; u.vol = u.pen = 0; return false; }   // 1.16.10 : assis : pas de marche, meme si le siege bouge
    if (u.gt === undefined) { u.gt = now; u.gx = g.position.x; u.gz = g.position.z; u.amp = 0; u.ph = 0; return false; }
    const dt = (now - u.gt) / 1000;
    if (dt < 0.004) return u.amp > 0;
    u.gt = now;
    const dx = g.position.x - u.gx, dz = g.position.z - u.gz; u.gx = g.position.x; u.gz = g.position.z;
    const sp = dt > 0.5 ? 0 : Math.min(6, Math.hypot(dx, dz) / dt);
    // 1.16.70 : en vol : ni marche ni course ; plus ou moins penche en avant selon la vitesse
    const va = u.vol || 0, pa = u.pen || 0, lis = (x, y) => Math.abs(y - x) < 0.004 ? y : x + (y - x) * Math.min(1, dt * 6); u.vol = lis(va, u.fly ? 1 : 0); u.pen = lis(pa, u.fly ? Math.min(1, sp / 2.5) : 0);
    u.amp += ((sp > 0.15 && !u.fly ? Math.min(1, sp / 1.6) : 0) - u.amp) * Math.min(1, dt * 10);
    if (u.amp < 0.01) u.amp = 0;
    const ek = Math.max(0.4, avEch(g)); u.ph += sp * dt * 4.5 / ek;   // 1.16.74 : petit avatar, pas plus rapides
    if (!b) return false;
    const V = u.vol, bouge = u.amp > 0 || V !== va || u.pen !== pa; if (V || va || pa) avVol(b, u.pen * AV_VOL);
    if (sim) danSimple(b, u.amp);
    if (b.userData.glb) return avGlbMarche(b.userData.glb, dt > 0.5 ? 0 : Math.hypot(dx, dz) / dt, u.amp, dt, V, ek, dn) || bouge || !!dn;   // 1.16.69
    if (b.userData.saute) return true;
    const sw = Math.sin(u.ph) * 0.7 * u.amp;
    for (const l of b.userData.limbs) { l.o.rotation.x = sw * l.s + V * (l.k ? (l.s > 0 ? 0.25 : -0.1) : -0.35); if (l.k) l.k.rotation.x = V * (l.s > 0 ? -0.6 : -0.2); }
    if (u.av >> 1 === 3 && !V) b.position.y = Math.abs(Math.sin(u.ph)) * 0.05 * u.amp;
    return bouge;
  }
  // 1.16.10 : pose assise : l'avatar est place SIT_H sous l'assise ; cuisses a l'horizontale, tibias vers le bas, mains vers les genoux ; quille et animal (sans jambes) : poses sur l'assise
  const SIT_H = 0.5, SIT_EYE = 0.75;
  function avatarPenche(b, i) {   // 1.16.51 : droit : la pose assise ou allongee, sans inclinaison ; le corps tourne autour du bassin, le nom et le losange restent droits
    const p = (i && i[0]) || 0, r = (i && i[1]) || 0, k = p.toFixed(3) + ',' + r.toFixed(3); let o = b.userData.droit; if (o ? o.k === k : k === '0.000,0.000') return;
    if (!o) o = b.userData.droit = { p: b.position.clone(), q: b.quaternion.clone() };
    o.k = k; const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(p, 0, r, 'ZXY')); b.quaternion.copy(q).multiply(o.q); b.position.copy(o.p); b.position.y -= SIT_H; b.position.applyQuaternion(q); b.position.y += SIT_H; dirty = true;
  }
  const incOk = i => (Array.isArray(i) && i.length === 2 && i.every(x => Number.isFinite(x) && Math.abs(x) <= 3.2) ? [i[0], i[1]] : null);
  function avatarSit(g, on) {
    const b = g.userData.bodyG, T = g.userData.av >> 1; b.userData.sit = on; dirty = true;
    if (b.userData.glb) {   // 1.16.69 : avatar personnel : pose assise de ses os ; allonge : sur le dos, comme les autres
      const I = b.userData.glb, A = I.A; avGlbPose(I, on === 1 ? 'sit' : on === 2 ? 'lie' : 'idle'); b.scale.y = 1; b.rotation.x = on === 2 ? Math.PI / 2 : 0;
      if (on === 2) b.position.set(0, SIT_H + 0.02 + A.boite.max.z, -AV_H / 2); else b.position.set(0, on ? SIT_H - A.assise : 0, on ? 0.15 - A.recul : 0);   // 1.16.81 : l'arriere des fesses a 15 cm de la place, quelle que soit la carrure
      return;
    }
    for (const l of b.userData.limbs) { l.o.rotation.x = !on ? 0 : l.k ? Math.PI / 2 - 0.05 : 0.7; if (l.k) l.k.rotation.x = on ? -Math.PI / 2 + 0.05 : 0; }
    const j = b.userData.limbs.find(l => l.k); b.position.y = !on ? 0 : j ? SIT_H + 0.07 - j.o.position.y : SIT_H; b.scale.y = on && !j ? (T === 0 ? 0.7 : 0.8) : 1; b.position.z = on && T === 3 ? -0.18 : 0;
    b.rotation.x = 0; if (on !== 2 || T === 3) return;   // 1.16.46 : allonge sur le dos, tete a l'oppose du regard, milieu du corps a la place du siege ; un animal reste assis
    for (const l of b.userData.limbs) { l.o.rotation.x = 0; if (l.k) l.k.rotation.x = 0; }
    b.scale.y = 1; b.position.set(0, 0, 0); b.updateMatrix(); const x = new THREE.Box3(), m = new THREE.Matrix4(), q = new THREE.Matrix4().makeRotationX(Math.PI / 2);
    g.updateMatrixWorld(true); const iv = new THREE.Matrix4().copy(b.parent.matrixWorld).invert();
    b.traverse(o => { if (!o.isMesh || !o.geometry) return; if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); x.union(new THREE.Box3().copy(o.geometry.boundingBox).applyMatrix4(m.copy(q).multiply(iv).multiply(o.matrixWorld))); });
    b.rotation.x = Math.PI / 2; if (!x.isEmpty()) b.position.set(0, SIT_H + 0.02 - x.min.y, -(x.min.z + x.max.z) / 2);
  }
  function makeAvatar(name, color, av, A, gait) {
    const g = new THREE.Group(); g.userData.gait = gait === 1;   // 1.16.79
    avatarSetType(g, av, color, A);
    const label = makeLabel(name); label.position.y = 2.1; g.add(label);
    if (cfg.pulse !== false) { const pu = makePulse(false); pu.position.y = 1.81; g.add(pu); g.userData.pulse = pu; }   // 1.13.68
    // losange flottant (style « plumbob ») à la couleur du visiteur, avec contour noir : visible sans dépendre de la couleur, masqué par les murs
    const beacon = new THREE.Group();
    const dia = new THREE.Mesh(new THREE.OctahedronGeometry(0.26, 0), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.95, fog: false }));
    dia.scale.y = 1.6; dia.userData.tint = true; beacon.add(dia);
    const edg = new THREE.LineSegments(new THREE.EdgesGeometry(dia.geometry), new THREE.LineBasicMaterial({ color: 0x000000, fog: false }));
    edg.scale.y = 1.6; beacon.add(edg);
    beacon.position.y = 2.75; g.add(beacon);
    g.userData.beacon = beacon;
    return g;
  }
  // 1.16.100 : le message y est toujours entier (avant : quatre lignes) : un texte long prend une bulle un peu plus large, en lettres plus petites, pour ne pas monter trop haut
  const CHAT_MAX = 500;      // caracteres d'un message ; le serveur dit le sien (--max-chat)
  function makeBubble(text) {
    const m = document.createElement('canvas').getContext('2d'); m.font = '28px sans-serif';
    const coupe = l => {
      const lines = []; let cur = '';
      for (let w of String(text).split(/\s+/)) {
        const t = cur ? cur + ' ' + w : w; if (m.measureText(t).width <= l) { cur = t; continue; }
        if (cur) lines.push(cur);
        while (w.length > 1 && m.measureText(w).width > l) { let n = w.length - 1; while (n > 1 && m.measureText(w.slice(0, n)).width > l) n--; lines.push(w.slice(0, n)); w = w.slice(n); }   // adresse plus longue qu'une ligne
        cur = w;
      }
      if (cur) lines.push(cur);
      return lines;
    };
    let W = 512, mw = 2.56, shown = coupe(470); if (shown.length > 4) { W = 768; mw = 2.9; shown = coupe(726); if (shown.length > 6) { W = 1024; mw = 3.2; shown = coupe(982); } }
    const lh = 36, h = shown.length * lh + 20;
    const cv = document.createElement('canvas'); cv.width = W; cv.height = h;
    const g = cv.getContext('2d');
    g.fillStyle = 'rgba(255,255,255,0.95)'; g.fillRect(0, 0, W, h);
    g.strokeStyle = '#000'; g.lineWidth = 4; g.strokeRect(2, 2, W - 4, h - 4);
    g.fillStyle = '#000'; g.font = '28px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    shown.forEach((l, i) => g.fillText(l, W / 2, 10 + lh / 2 + i * lh, W - 32));
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, fog: false }));
    sp.scale.set(mw, h * mw / W, 1);
    sp.userData.isBubble = true; sp.userData.lignes = shown; sp.userData.w = mw; sp.userData.h = h * mw / W;   // taille de base : agrandie avec le même k que le nom
    return sp;
  }
  // hauteurs (repère de l'avatar) du nom, de la bulle et du losange : bas, haut ; pour les tests
  function avatarStack(q) {
    const box = (o, half) => o ? { y: o.position.y, bottom: o.position.y - half, top: o.position.y + half } : null;
    const lab = q.g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse), bc = q.g.userData.beacon;
    return { label: box(lab, lab ? lab.scale.y / 2 : 0), bubble: box(q.bubble, q.bubble ? q.bubble.scale.y / 2 : 0), beacon: box(bc, bc ? 0.26 * 1.6 * bc.scale.y : 0), dist: camera.position.distanceTo(q.g.position) };
  }
  function removeBubble(q) { if (q.bubble) { q.g.remove(q.bubble); q.bubble.material.map.dispose(); q.bubble.material.dispose(); q.bubble = null; } }
  function showBubble(q, text) { removeBubble(q); q.bubble = makeBubble(text); q.bubbleUntil = cfg.chatFade > 0 ? performance.now() + cfg.chatFade * 1000 : Infinity; q.g.add(q.bubble); }
  function disposeAvatar(g) {
    scene.remove(g); const b = g.userData.bodyG; if (b && b.userData.glb) { b.parent.remove(b); avatarCorpsLibere(b); }   // 1.16.69 : geometrie et images de l'avatar personnel gardees
    g.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) { if (o.material.map && !o.material.map.userData.shared) o.material.map.dispose(); o.material.dispose(); } });
  }
  // 1.16.96 : le guide IA (Orbia) : une sphere doree qui flotte a hauteur de tete, entouree d'un anneau ; « (IA) » apres son nom, partout. Ni jambes ni marche ; il ne compte pas parmi les visiteurs
  const nomIA = n => tr('core.guide.name', cleanName(n) || '?');
  // 1.16.99 : elle palpite tant qu'elle cherche ou donne une reponse : orbia.py le dit par « fly » de ses positions, que le serveur transmet deja ; vrai tant que ca bouge
  function guidePalpite(u) {
    const o = u.guide, now = performance.now(), dt = Math.min(0.1, (now - o.t) / 1000), va = o.k; o.t = now;
    const calme = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    let tourne = false;
    if (o.boule && !calme && now - o.tr > 30) {   // 1.17.5 : elle tourne sur elle-meme sur deux axes, dans un sens puis dans l'autre, sans a-coup ; image refaite 30 fois par seconde au plus, et seulement si on peut la voir de pres
      const v = o.v.setFromMatrixPosition(o.s.matrixWorld).sub(camera.position), d = v.length();
      if (d < 40 && (d < 1 || v.dot(camera.getWorldDirection(o.w)) > 0)) { const x = now / 1000; o.tr = now; o.s.rotation.set(2.2 * Math.sin(x * 0.19), 6.3 * Math.sin(x * 0.13), 0); tourne = true; }
    }
    if (u.fly && !o.k) o.t0 = now;
    o.k = u.fly ? Math.min(1, o.k + dt * 3) : Math.max(0, o.k - dt * 3); if (!o.k && !va) return tourne;
    const p = calme ? 1 : 0.5 - 0.5 * Math.cos((now - o.t0) / 1000 * Math.PI * 2);
    o.s.scale.setScalar(1 + (calme ? 0 : 0.28 * p * o.k)); o.a.scale.setScalar(1 + (calme ? 0 : 0.12 * p * o.k)); for (const m of o.m) m.emissiveIntensity = o.e + 0.75 * p * o.k; o.a.material.emissiveIntensity = 0.9 + 0.6 * p * o.k;
    return true;
  }
  function avatarGuide(g) {
    const u = g.userData, b = new THREE.Group(), or = o => new THREE.MeshStandardMaterial(Object.assign({ color: 0xffc93c, emissive: 0xb87400, emissiveIntensity: 0.55, metalness: 0.35, roughness: 0.3 }, o)); avatarCorpsLibere(u.bodyG); u.bodyG.parent.remove(u.bodyG);
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.2, 32, 24), or({})), a = new THREE.Mesh(new THREE.TorusGeometry(0.31, 0.012, 8, 48), or({ emissiveIntensity: 0.9 })); a.rotation.x = Math.PI / 2 - 0.35; b.add(s, a); b.children.forEach(o => { o.position.y = 1.5; }); b.userData.limbs = []; u.guide = { s, a, m: [s.material], e: 0.55, boule: false, tr: 0, v: new THREE.Vector3(), w: new THREE.Vector3(), k: 0, t: 0, t0: 0 };
    u.ech.add(b); u.bodyG = b; if (u.beacon) { g.remove(u.beacon); disposeObject(u.beacon); u.beacon = null; }
    guideBoule(u, b);
  }
  // 1.17.5 : boule propre au site : avatars/orbia.glb, a cote de index.html ; absente ou illisible : la sphere doree. N'importe quel objet convient, ramene a 40 cm.
  let onGuide = null, guideGlb = null;
  function guideBoule(u, b) {
    if (!onGuide) return;
    if (!guideGlb) guideGlb = Promise.resolve().then(onGuide).then(d => loader.parseAsync(d, '')).then(f => f.scene);
    guideGlb.then(sc => {
      const o = u.guide, bx = new THREE.Box3().setFromObject(sc), t = bx.getSize(new THREE.Vector3()), k = 0.4 / Math.max(t.x, t.y, t.z); if (u.bodyG !== b || o.boule || !(k > 0) || !Number.isFinite(k)) return;
      const s = new THREE.Group(), d = new THREE.Group(), c = sc.clone(true), L = [];
      c.position.sub(bx.getCenter(new THREE.Vector3())); d.scale.setScalar(k); d.add(c); s.add(d); s.position.copy(o.s.position);
      c.traverse(x => {
        if (!x.isMesh) return; x.geometry = x.geometry.clone(); const l = (Array.isArray(x.material) ? x.material : [x.material]).map(m => m.clone()); x.material = Array.isArray(x.material) ? l : l[0];
        for (const m of l) { if (!m.isMeshStandardMaterial) continue; L.push(m); m.userData.guide = true; m.envMap = metalEnvMap(); m.envMapIntensity = 1; if (m.map) m.map.userData.shared = true; if (m.map && !m.emissiveMap) { m.emissiveMap = m.map; m.emissive.setHex(0xffffff); } }
      });
      if (!L.length) return;
      b.remove(o.s); o.s.geometry.dispose(); o.s.material.dispose(); b.add(s); o.s = s; o.m = L; o.e = 0.35; for (const m of L) m.emissiveIntensity = o.e; o.boule = true; dirty = true;
    }).catch(() => {});
  }
  function addPeer(q) {
    if (!q || q.id === P.id || P.peers.has(q.id)) return;
    const av = Number.isInteger(q.av) && q.av >= 0 && q.av < AV_N ? q.av : 0;   // 1.14.34 : un ancien serveur n'envoie rien : quille
    const guide = q.guide === 1, g = makeAvatar(guide ? nomIA(q.name) : q.name, guide ? 0xffc93c : q.color | 0, av, null, q.gait); if (guide) avatarGuide(g); avTaille(g, guide ? 175 : q.cm); g.visible = false; scene.add(g);
    const peer = { id: q.id, name: q.name, color: guide ? 0xffc93c : q.color | 0, av, guide, k: typeof q.k === 'string' ? q.k.slice(0, 24) : '', g, tx: 0, ty: 0, tz: 0, tyaw: 0 };
    peer.glb = avOk(q.glb); g.userData.fly = q.fly === true;   // 1.16.71
    g.userData.sit = q.sit === true; g.userData.lie = q.lie === true; g.userData.inc = incOk(q.inc); g.userData.danse = danRef(q.dance);   // 1.16.10 ; 1.16.46 ; 1.16.51 ; 1.16.77
    if (Array.isArray(q.p)) { peer.tx = q.p[0]; peer.ty = q.p[1]; peer.tz = q.p[2]; peer.tyaw = q.yaw || 0; g.position.set(peer.tx, peer.ty, peer.tz); g.rotation.y = peer.tyaw; g.visible = true; }
    P.peers.set(q.id, peer);
  }
  // v34 : ma couleur choisie part au serveur au plus toutes les 300 ms (le sélecteur de couleur émet en continu) ; la dernière valeur part toujours (le serveur ignore deux changements à moins de 0,2 s)
  let colorT = 0, colorTimer = 0;
  function pushColor() {
    clearTimeout(colorTimer);
    if (P.myColor === null || !P.ws || P.ws.readyState !== 1 || !P.id) return;
    const wait = 300 - (performance.now() - colorT);
    if (wait > 0) { colorTimer = setTimeout(pushColor, wait); return; }
    colorT = performance.now(); P.ws.send(JSON.stringify({ t: 'color', color: P.myColor }));
  }
  // 1.14.34 : mon type d'avatar part au serveur au plus toutes les 300 ms ; la derniere valeur part toujours (le serveur ignore deux changements a moins de 0,2 s)
  let avT = 0, avTimer = 0;
  function pushAv() {
    clearTimeout(avTimer);
    if (!P.ws || P.ws.readyState !== 1 || !P.id) return;
    const wait = 300 - (performance.now() - avT);
    if (wait > 0) { avTimer = setTimeout(pushAv, wait); return; }
    avT = performance.now(); P.ws.send(JSON.stringify({ t: 'av', av: P.myAv, gait: P.myGait || undefined }));
  }
  // 1.16.74 : ma taille, comme la couleur : au plus toutes les 300 ms, la derniere valeur part toujours
  let cmT = 0, cmTimer = 0;
  function pushCm() {
    clearTimeout(cmTimer);
    if (!P.ws || P.ws.readyState !== 1 || !P.id) return;
    const wait = 300 - (performance.now() - cmT);
    if (wait > 0) { cmTimer = setTimeout(pushCm, wait); return; }
    cmT = performance.now(); P.ws.send(JSON.stringify({ t: 'avcm', cm: P.myCm }));
  }
  // v34 : un visiteur change de couleur en cours de connexion : corps et losange prennent la nouvelle couleur
  function recolorPeer(q, color) { q.color = color; q.g.traverse(o => { if (o.userData.tint && o.material) o.material.color.setHex(color); }); dirty = true; }
  function removePeer(id) { vPeerGone(id); const q = P.peers.get(id); if (q) { disposeAvatar(q.g); P.peers.delete(id); } if (MARK.id === id) markClear('gone'); }
  // 1.15.92 : reperer un visiteur et le rejoindre (fenetre « Visiteurs » de la page) ; la liste ne prend que les visiteurs en promenade (avatar visible) ;
  // distance et direction depuis l'avatar en promenade, depuis le centre de la vue en vue globale (1.15.95) ; dir = angle en degres par rapport au regard (0 devant, 90 a droite, -90 a gauche)
  function peerList() {
    // 1.15.95 : en vue globale, distance et hauteur depuis le centre de la vue (controls.target) et non depuis la camera, a distance de cadrage (le chiffre suivait le zoom)
    const ref = walking ? W.pos : controls.target, f = new THREE.Vector3(); camera.getWorldDirection(f);
    let fx = f.x, fz = f.z; const fl = Math.hypot(fx, fz); if (fl < 1e-6) { fx = -Math.sin(W.yaw); fz = -Math.cos(W.yaw); } else { fx /= fl; fz /= fl; }
    const out = [];
    for (const q of P.peers.values()) {
      if (!q.g.visible) continue;
      const dx = q.tx - ref.x, dz = q.tz - ref.z;
      out.push({ id: q.id, name: q.guide ? nomIA(q.name) : q.name, k: q.k, color: q.color, guide: q.guide, dist: Math.hypot(dx, dz), dy: q.ty - ref.y, dir: Math.atan2(dx * -fz + dz * fx, dx * fx + dz * fz) * 180 / Math.PI, marked: MARK.id === q.id });
    }
    return out.sort((a, b) => a.dist - b.dist);
  }
  // repere : colonne verticale fine (60 m) a la couleur du visiteur, chevron pointe vers le bas au-dessus de sa pile (nom, bulle, losange) et etiquette « pseudo · distance » ;
  // couche 1 (overTop) et depthTest coupe : vu a travers les murs ; il s'efface quand on arrive pres du visiteur (apres en avoir ete a plus de 6 m), quand le visiteur part ou sur demande
  const MARK = { id: null, g: null, mats: [], color: -1, txt: '', armed: false, cv: null, tex: null, lab: null, beam: null, chev: null };
  let onMarkEnd = null;
  function markDispose() {
    if (!MARK.g) return;
    scene.remove(MARK.g);
    MARK.g.traverse(o => { if (o.geometry) o.geometry.dispose(); });
    for (const m of MARK.mats) m.dispose();
    if (MARK.tex) MARK.tex.dispose();
    Object.assign(MARK, { g: null, mats: [], color: -1, txt: '', cv: null, tex: null, lab: null, beam: null, chev: null });
  }
  function markClear(why) {
    const id = MARK.id; MARK.id = null; markDispose(); dirty = true;
    if (id !== null && why && onMarkEnd) onMarkEnd({ id, why });
  }
  function markLabel(text) {
    const g = MARK.cv.getContext('2d');
    g.clearRect(0, 0, 320, 64); g.fillStyle = 'rgba(255,255,255,0.95)'; g.fillRect(0, 0, 320, 64);
    g.strokeStyle = '#000'; g.lineWidth = 4; g.strokeRect(2, 2, 316, 60);
    g.fillStyle = '#000'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(text, 160, 34, 300);
    MARK.tex.needsUpdate = true; MARK.txt = text;
  }
  function markPeer(id) {
    if (id === null || id === undefined) { markClear(''); return true; }
    const q = P.peers.get(id);
    if (!q || !q.g.visible) return false;
    markDispose(); MARK.id = id;
    const g = new THREE.Group(), mat = o => { o.depthTest = false; o.depthWrite = false; o.fog = false; o.transparent = true; MARK.mats.push(o); return o; };
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 60, 10, 1, true), mat(new THREE.MeshBasicMaterial({ color: q.color, opacity: 0.6, side: THREE.DoubleSide })));
    beam.position.y = 30; beam.userData.tint = true; g.add(overTop(beam));
    const chev = new THREE.Group(), cone = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.85, 4), mat(new THREE.MeshBasicMaterial({ color: q.color, opacity: 0.95 })));
    cone.rotation.x = Math.PI; cone.userData.tint = true; chev.add(overTop(cone));
    chev.add(overTop(new THREE.LineSegments(new THREE.EdgesGeometry(cone.geometry), mat(new THREE.LineBasicMaterial({ color: 0x000000 })))));
    chev.children[1].rotation.x = Math.PI; g.add(chev);
    MARK.cv = document.createElement('canvas'); MARK.cv.width = 320; MARK.cv.height = 64;
    MARK.tex = new THREE.CanvasTexture(MARK.cv); MARK.tex.colorSpace = THREE.SRGBColorSpace;
    const lab = new THREE.Sprite(mat(new THREE.SpriteMaterial({ map: MARK.tex }))); g.add(overTop(lab));
    Object.assign(MARK, { g, beam, chev, lab, color: q.color, armed: false });
    scene.add(g); markTick(0); dirty = true;
    return true;
  }
  function markTick(dt) {
    if (MARK.id === null) return;
    const q = P.peers.get(MARK.id);
    if (!q) { markClear('gone'); return; }
    if (!MARK.g) return;
    MARK.g.visible = q.g.visible;
    if (!q.g.visible) return;
    if (q.color !== MARK.color) { MARK.color = q.color; MARK.g.traverse(o => { if (o.userData.tint && o.material) o.material.color.setHex(q.color); }); }
    const p = q.g.position, ref = walking ? W.pos : controls.target, d = Math.hypot(p.x - ref.x, p.z - ref.z);   // 1.15.95 : meme reference que peerList
    if (walking) { if (d > 6) MARK.armed = true; else if (MARK.armed && d < 4 && Math.abs(p.y - ref.y) < 3) { markClear('near'); return; } }
    // tailles a peu pres constantes a l'ecran au-dela de 9 m (etiquette lisible a 100 m), jamais plus petites qu'a 9 m
    const cd = camera.position.distanceTo(p), k = Math.max(1, cd / 9), ks = Math.max(1, cd / 20);
    const bc = q.g.userData.beacon, top = (bc ? bc.position.y : 2.75) + 0.6;
    MARK.g.position.copy(p);
    MARK.chev.scale.setScalar(ks); MARK.chev.position.y = top + 0.45 * ks;
    // 1.15.95 : colonne deux fois plus large de loin (2 pixels a 1 km avant) et plus haute de loin (60 m fixes avant : a 1 km elle restait cachee derriere l'etiquette)
    const bw = Math.max(1, cd / 12), bh = Math.max(1, cd / 100);
    MARK.beam.scale.set(bw, bh, bw); MARK.beam.position.y = top + 0.9 * ks + 30 * bh;
    MARK.lab.scale.set(2 * k, 0.4 * k, 1); MARK.lab.position.y = top + 0.9 * ks + 0.25 * k;
    const txt = (q.name || '?') + ' \u00b7 ' + Math.round(d) + ' m';
    if (txt !== MARK.txt) markLabel(txt);
    dirty = true;
  }
  // rejoindre : la position du visiteur (sol sous lui s'il vole) ; en promenade la teleportation cherche une place libre autour de lui et tourne l'arrivant vers lui (dodgeSpot) ;
  // en vue globale la camera se recentre sur lui (goTo) ; le repere, s'il est sur lui, s'effacera a l'arrivee
  function joinPeer(id) {
    const q = P.peers.get(id);
    if (!q || !q.g.visible) return false;
    if (MARK.id === id) MARK.armed = true;
    return goTo([q.tx, q.ty, q.tz]);
  }
  // 1.14.14 : playlist commune (serveur de presence, message sync) : heure de depart t0 par zone et par liste (perm = attente permanente, live = DJ), en heure du serveur ;
  // srvOff = heure du serveur - heure de cette page (secondes), estime a l'accueil puis affine par les reponses a get (c = heure d'envoi, la plus courte aller-retour gagne)
  const SY = { map: new Map(), off: 0, rtt: Infinity, ok: false }, syKey = (z, l) => z + '|' + l;
  let onSync = null, onSyncErr = null;
  // 1.14.15 : etat d'une liste : t0, et selon le cas url (fichier distant d'un live), len (sa duree), pause (secondes ecoulees quand le live est en pause)
  function syState(e) { const s = { t0: e.t0 }; if (typeof e.url === 'string' && /^https?:\/\/\S+$/i.test(e.url) && e.url.length <= 600 && Number.isFinite(e.len) && e.len > 0 && e.len < 86400) { s.url = e.url; s.len = e.len; if (Number.isFinite(e.v)) s.v = e.v; } if (Number.isFinite(e.pause) && e.pause >= 0) s.pause = e.pause; return s; }
  function syNow() { return SY.ok ? Date.now() / 1000 + SY.off : null; }
  function syEmit(z, l) { if (onSync) onSync(z, l, SY.map.get(syKey(z, l)) || null); }
  function syReset() { const old = [...SY.map.keys()]; SY.map.clear(); SY.ok = false; SY.rtt = Infinity; for (const k of old) { const i = k.lastIndexOf('|'); syEmit(k.slice(0, i), k.slice(i + 1)); } }
  function syWelcome(m) {
    if (Number.isFinite(m.now)) { SY.off = m.now - Date.now() / 1000; SY.ok = true; SY.rtt = Infinity; }
    const old = new Set(SY.map.keys()); SY.map.clear();
    for (const e of (Array.isArray(m.sync) ? m.sync : []).slice(0, 64)) if (e && typeof e.zone === 'string' && (e.list === 'perm' || e.list === 'live') && Number.isFinite(e.t0)) { SY.map.set(syKey(e.zone, e.list), syState(e)); old.delete(syKey(e.zone, e.list)); syEmit(e.zone, e.list); }
    for (const k of old) { const i = k.lastIndexOf('|'); syEmit(k.slice(0, i), k.slice(i + 1)); }
  }
  function syMsg(m) {
    if (typeof m.zone !== 'string' || (m.list !== 'perm' && m.list !== 'live')) return;
    if (Number.isFinite(m.now)) {
      if (Number.isFinite(m.c)) { const rtt = Date.now() - m.c; if (rtt >= 0 && rtt < SY.rtt) { SY.rtt = rtt; SY.off = m.now - (m.c + rtt / 2) / 1000; SY.ok = true; } }
      else if (!SY.ok) { SY.off = m.now - Date.now() / 1000; SY.ok = true; }
    }
    if (m.off === true || !Number.isFinite(m.t0)) SY.map.delete(syKey(m.zone, m.list)); else SY.map.set(syKey(m.zone, m.list), syState(m));
    syEmit(m.zone, m.list);
  }
  const crF = () => (cfg && cfg.Creator) ? true : undefined;   // 1.15.241 : Creator du config.json : declare au serveur (le serveur l'accepte par defaut, sauf --no-trust-creator)
  function syGet(zone, list) { if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'sync', cr: crF(), zone: String(zone).slice(0, 64), list, op: 'get', c: Date.now() })); }
  function syCmd(zone, list, op, key, extra) { if (!(P.ws && P.ws.readyState === 1 && P.id) || typeof key !== 'string' || (!key && V.djId !== P.id && !crF()) || !['start', 'stop', 'pause', 'resume'].includes(op) || (list !== 'perm' && list !== 'live')) return false; P.ws.send(JSON.stringify(Object.assign({ t: 'sync', cr: crF(), zone: String(zone).slice(0, 64), list, op, key }, extra && typeof extra === 'object' ? { len: extra.len, url: extra.url } : {}))); return true; }   // 1.14.15 : ordres du DJ (cle du salon) : start (url, len), stop, pause, resume
  function syMode() { return P.ws && P.ws.readyState === 1 && P.id ? 'on' : (cfg.presenceUrl && !P.stopped && P.state !== 'refused' && P.state !== 'full' && (P.state === 'connecting' || P.state === 'off' || (P.state === 'error' && P.retry < 3)) ? 'wait' : 'off'); }
  // 1.15.34 : projecteurs par le DJ (message light) : LIGHT.off = zones eteintes (absent = allume, defaut) ; le balayage reste sur l'horloge serveur (1.15.33), eteint puis rallume, le projecteur rejoint le balayage commun sans repartir du debut.
  const LIGHT = { off: new Set() };
  let onLight = null, onLightErr = null;
  function lightEmit(z) { if (onLight) onLight(z, LIGHT.off.has(z) ? { off: true } : null); }
  function lightReset() { const old = [...LIGHT.off]; LIGHT.off.clear(); for (const z of old) lightEmit(z); ambientApply(); }   // 1.15.87 : ambientApply : nuit imposee levee
  function lightWelcome(m) { LIGHT.off.clear(); for (const e of (Array.isArray(m.light) ? m.light : []).slice(0, 64)) if (e && typeof e.zone === 'string' && e.off === true) LIGHT.off.add(e.zone); for (const z of [...LIGHT.off]) lightEmit(z); lightLast = 0; dirty = true; ambientApply(); }   // 1.15.87 : nuit imposee (NIGHT_ID)
  function lightMsg(m) { if (typeof m.zone !== 'string') return; if (m.off === true) LIGHT.off.add(m.zone); else LIGHT.off.delete(m.zone); lightLast = 0; dirty = true; if (m.zone === NIGHT_ID) ambientApply(); lightEmit(m.zone); }
  function lightCmd(zone, op, key) {   // 1.15.70 : zone = un identifiant, ou une liste (groupe : allumes / eteints d'un seul message, jamais get)
    if (crF() && (op === 'on' || op === 'off')) {   // 1.15.242 : createur (Creator du config.json) : appliquee ici d'abord, sans serveur de presence ; le serveur, s'il est la, la diffuse aux autres (avec --trust-creator ou la clef du salon)
      for (const z of (Array.isArray(zone) ? zone : [zone]).map(z => String(z).slice(0, 64)).filter(Boolean).slice(0, 64)) lightMsg({ zone: z, off: op === 'off' ? true : undefined });
      if (!(P.ws && P.ws.readyState === 1 && P.id)) return true;
    }
    if (!(P.ws && P.ws.readyState === 1 && P.id) || !['on', 'off', 'get'].includes(op)) return false; if (op !== 'get' && (typeof key !== 'string' || (!key && V.djId !== P.id && !crF()))) return false;
    if (Array.isArray(zone)) { const zs = [...new Set(zone.map(z => String(z).slice(0, 64)).filter(Boolean))].slice(0, 64); if (!zs.length || op === 'get') return false; P.ws.send(JSON.stringify({ t: 'light', cr: crF(), zones: zs, op, key })); return true; }
    P.ws.send(JSON.stringify({ t: 'light', cr: crF(), zone: String(zone).slice(0, 64), op, key: op === 'get' ? undefined : key })); return true;
  }
  // 1.15.36 : radios par le DJ, sans stream ni live (message radiocut) : RADIOCUT.off = zones coupees (absent = joue, defaut) ; la regie enverra les memes messages, avec ou sans playlist
  const RADIOCUT = { off: new Set() };
  let onRadioCut = null, onRadioCutErr = null;
  function radioCutEmit(z) { if (onRadioCut) onRadioCut(z, RADIOCUT.off.has(z) ? { off: true } : null); }
  function radioCutReset() { const old = [...RADIOCUT.off]; RADIOCUT.off.clear(); for (const z of old) radioCutEmit(z); }
  function radioCutWelcome(m) { RADIOCUT.off.clear(); for (const e of (Array.isArray(m.radiocut) ? m.radiocut : []).slice(0, 64)) if (e && typeof e.zone === 'string' && e.off === true) RADIOCUT.off.add(e.zone); for (const z of [...RADIOCUT.off]) radioCutEmit(z); }
  function radioCutMsg(m) { if (typeof m.zone !== 'string') return; if (m.off === true) RADIOCUT.off.add(m.zone); else RADIOCUT.off.delete(m.zone); radioCutEmit(m.zone); }
  function radioCutCmd(zone, op, key) { if (!(P.ws && P.ws.readyState === 1 && P.id) || !['on', 'off', 'get'].includes(op)) return false; if (op !== 'get' && (typeof key !== 'string' || (!key && V.djId !== P.id && !crF()))) return false; P.ws.send(JSON.stringify({ t: 'radiocut', cr: crF(), zone: String(zone).slice(0, 64), op, key: op === 'get' ? undefined : key })); return true; }
  function clearPeers() { markClear('off'); for (const id of [...P.peers.keys()]) removePeer(id); vReset(); syReset(); lightReset(); radioCutReset(); OBJ_HELD.clear(); MOTS.m.clear(); }   // 1.15.40 : les objets tenus par les autres sont oublies a la deconnexion (le serveur les a liberes)
  // ===== 1.13.15 : voix. WebRTC de navigateur a navigateur : l'audio ne passe PAS par le serveur de presence, qui ne fait que relayer la signalisation (messages 'rtc' {to, d}).
  // d.k : 'hi' (ma voix est active), 'bye' (je coupe ma voix), 'o' offre, 'a' reponse, 'c' candidat ICE, 'x' (je ferme ce lien). Un lien par visiteur proche (au plus VOICE_MAX, a moins de
  // VOICE_RANGE m ; il se ferme au-dela de VOICE_DROP), le plus petit identifiant fait l'offre. Son spatialise (PannerNode). Mode orateur : sa voix est entendue de tout le salon,
  // sans distance (au plus VOICE_SPEAKER_MAX auditeurs : l'orateur envoie sa voix a chacun). Un lien qui echoue (reseau) n'est pas retente avant VOICE_RETRY ms.
  const VOICE_RANGE = 30, VOICE_DROP = 36, VOICE_MAX = 8, VOICE_SPEAKER_MAX = 20, VOICE_WAIT = 20000, VOICE_RETRY = 60000, VOICE_LOST = 6000;
  const V = { ok: false, ice: [], speaker: 0, djId: 0, mute: false, dj: false, on: false, mic: false, talk: false, vol: 1, stream: null, track: null, ctx: null, master: null, an: null, buf: null, level: 0, speaking: false,
    links: new Map(), hi: new Set(), hiSent: new Set(), fail: new Map(), near: new Set(), pv: { id: 0, st: '', t: 0 }, t1: 0, t2: 0, sig: '', tmp: new THREE.Vector3() };   // near : visiteurs a portee de voix (1.13.62)
  let onSon = null, onVoice = null, onVoiceErr = null, onVoicePv = null, onLive = null, onMod = null, onModErr = null, onDoorSound = null, onLamp = null, onTps = null, onGear = null, onMotor = null;
  const vOK = () => V.ok && walking && !!P.ws && P.ws.readyState === 1 && !!P.id;
  // 1.13.19 : muet du public : l'orateur a coupe les micros ; seul l'orateur parle (son micro reste libre) ; la page de chacun ferme son micro et ne joue que la voix de l'orateur
  const vMuted = () => V.dj || (V.mute && V.speaker !== 0 && V.speaker !== P.id);   // 1.13.21 : V.dj = un DJ est en direct dans la zone radio ou je me trouve (le serveur le dit) : micro coupe, meme pour l'orateur
  const vTrack = () => { if (V.track) V.track.enabled = V.talk && !vMuted(); };
  const vSend = (id, d) => { if (!P.ws || P.ws.readyState !== 1 || !P.id) return false; P.ws.send(JSON.stringify({ t: 'rtc', to: id, d })); return true; };
  // ===== 1.13.64 : voix privee entre deux visiteurs, sans limite de distance. Messages 'rtc' {k:'pv', s:'inv'|'ok'|'no'|'end', w:motif} (le serveur les relaie comme le reste, rien a changer).
  // V.pv = { id (0 = aucune), st : 'out' (j'ai invite) | 'in' (on m'invite) | 'on' (dialogue en cours) }. Pendant 'on' : seul le lien du partenaire reste ouvert (mon micro n'est branche que sur lui),
  // les autres liens sont fermes (x + bye), leurs offres et 'hi' ignores ; la voix du partenaire est directe (pas de position, comme l'orateur). Fin : bouton, depart du partenaire, voix coupee, orateur.
  const VOICE_PV_WAIT = 30000;
  const vPvName = id => { const q = P.peers.get(id); return q ? q.name : '?'; };
  const vPvNote = (kind, id, why) => { if (onVoicePv) onVoicePv({ kind, id, name: vPvName(id), why: why || '' }); };
  const vPvIgn = id => { const q = P.peers.get(id); return !!q && !!q.k && P.ignored.has(q.k); };
  function vPvEnd(tell, kind, why) {      // termine ou annule (invitation) ; tell : prevenir l'autre
    const id = V.pv.id, st = V.pv.st; if (!id) return;
    V.pv.id = 0; V.pv.st = '';
    if (tell) vSend(id, { k: 'pv', s: 'end' });
    for (const l of V.links.values()) vMix(l);
    V.t1 = 0; vPvNote(kind || (st === 'on' ? 'ended' : 'cancel'), id, why); vEmit(true);
  }
  function vPvOn() {
    const id = V.pv.id; V.pv.st = 'on'; V.pv.t = performance.now();
    for (const x of [...V.links.keys()]) if (x !== id) vClose(x, true);
    for (const x of [...V.hiSent]) if (x !== id) { vSend(x, { k: 'bye' }); V.hiSent.delete(x); }
    for (const x of [...V.hi]) if (x !== id) V.hi.delete(x);
    V.near.clear(); for (const l of V.links.values()) vMix(l);
    V.t1 = 0; vPvNote('started', id); vEmit(true);
  }
  async function vPvInvite(id) {
    if (!vOK()) return { ok: false, why: 'off' };
    if (!Number.isInteger(id) || id === P.id || !P.peers.has(id)) return { ok: false, why: 'gone' };
    if (vPvIgn(id)) return { ok: false, why: 'ignored' };
    if (V.speaker) return { ok: false, why: 'speaker' };
    if (V.pv.id) return { ok: false, why: 'busy' };
    if (!V.on) { const r = await vStart(true); if (!r.ok) return r; }
    if (V.pv.id || V.speaker || !P.peers.has(id)) return { ok: false, why: V.speaker ? 'speaker' : V.pv.id ? 'busy' : 'gone' };
    V.pv.id = id; V.pv.st = 'out'; V.pv.t = performance.now();
    vSend(id, { k: 'pv', s: 'inv' }); vEmit(true); return { ok: true };
  }
  async function vPvAnswer(id, yes) {
    if (V.pv.id !== id || V.pv.st !== 'in') return { ok: false, why: 'gone' };
    const no = w => { if (V.pv.id === id) { V.pv.id = 0; V.pv.st = ''; vSend(id, { k: 'pv', s: 'no', w }); vEmit(true); } };
    if (!yes) { no(''); return { ok: true }; }
    if (V.speaker) { no('speaker'); return { ok: false, why: 'speaker' }; }
    if (!V.on) { const r = await vStart(true); if (!r.ok) { no('mic'); return r; } }
    if (V.pv.id !== id || V.pv.st !== 'in') return { ok: false, why: 'gone' };      // annulee pendant l'attente du micro
    if (V.speaker) { no('speaker'); return { ok: false, why: 'speaker' }; }
    vSend(id, { k: 'pv', s: 'ok' }); vPvOn(); return { ok: true };
  }
  function vPvRecv(id, d) {
    const s = d.s; if (!P.peers.has(id)) return;
    if (s === 'inv') {
      if (V.speaker) { vSend(id, { k: 'pv', s: 'no', w: 'speaker' }); return; }
      if (V.pv.id === id && V.pv.st === 'in') { V.pv.t = performance.now(); return; }
      if (V.pv.id === id && V.pv.st === 'out') { vSend(id, { k: 'pv', s: 'ok' }); vPvOn(); return; }      // invitations croisees : l'une vaut acceptation de l'autre
      if (V.pv.id) { vSend(id, { k: 'pv', s: 'no', w: 'busy' }); return; }
      V.pv.id = id; V.pv.st = 'in'; V.pv.t = performance.now(); vPvNote('invite', id); vEmit(true); return;
    }
    if (V.pv.id !== id) return;
    if (s === 'ok' && V.pv.st === 'out') vPvOn();
    else if (s === 'no' && V.pv.st === 'out') vPvEnd(false, 'declined', String(d.w || '').slice(0, 8));
    else if (s === 'end') { if (V.pv.st === 'out') vPvEnd(false, 'declined', 'time'); else vPvEnd(false, V.pv.st === 'on' ? 'ended' : 'cancel', 'peer'); }
  }
  function vPvTick(now) { if (V.pv.id && V.pv.st !== 'on' && now - V.pv.t > VOICE_PV_WAIT) vPvEnd(true, V.pv.st === 'out' ? 'declined' : 'cancel', 'time'); }
  function vInfo() {
    const peers = [], seen = new Set();
    for (const l of V.links.values()) { const q = P.peers.get(l.id); seen.add(l.id); peers.push({ id: l.id, name: q ? q.name : '?', k: q ? q.k : '', state: l.state, speaking: !!l.speaking }); }
    for (const id of V.fail.keys()) { const q = P.peers.get(id); if (q && !seen.has(id)) peers.push({ id, name: q.name, k: q.k, state: 'fail', speaking: false }); }
    // 1.13.62 : near = visiteurs a portee de voix (30 m, 36 m une fois comptes) sans lien de voix : la voix n'est pas active de leur cote ou du mien ; peers ne change pas (les liens)
    const near = [];
    if (walking && V.pv.st !== 'on') {
      const me = W.pos;
      for (const q of P.peers.values()) {
        if (q.guide || seen.has(q.id) || V.fail.has(q.id) || !q.g.visible || (q.k && P.ignored.has(q.k))) { V.near.delete(q.id); continue; }
        if (Math.hypot(q.tx - me.x, q.ty - me.y, q.tz - me.z) <= (V.near.has(q.id) ? VOICE_DROP : VOICE_RANGE)) { V.near.add(q.id); near.push({ id: q.id, name: q.name, k: q.k }); } else V.near.delete(q.id);
      }
    } else V.near.clear();
    return { ok: vOK(), on: V.on, mic: V.mic, talk: V.talk, speaking: V.speaking, level: Math.round(V.level * 100) / 100, speaker: V.speaker, djId: V.djId, djMe: V.djId !== 0 && V.djId === P.id, mute: V.mute && V.speaker !== 0, dj: V.dj, muted: vMuted(), me: P.id, peers, near, pv: V.pv.id ? { id: V.pv.id, name: vPvName(V.pv.id), st: V.pv.st } : null };
  }
  function vEmit(force) {
    const i = vInfo(), sig = [i.ok, i.on, i.mic, i.talk, i.speaking, i.speaker, i.mute, i.dj, i.muted, (i.pv ? i.pv.id + i.pv.st : ''), i.peers.map(p => p.id + ':' + p.state + ':' + (p.speaking ? 1 : 0)).join(',') + '/' + i.near.map(p => p.id).join(',')].join('|');
    if (!force && sig === V.sig) return;
    V.sig = sig; if (onVoice) onVoice(i);
  }
  function vClose(id, tell) {
    const l = V.links.get(id); if (!l) return;
    V.links.delete(id);
    if (tell) vSend(id, { k: 'x' });
    try { l.pc.onicecandidate = null; l.pc.ontrack = null; l.pc.onconnectionstatechange = null; l.pc.close(); } catch (e) {}
    try { if (l.el) { l.el.pause(); l.el.srcObject = null; } for (const n of [l.src, l.pn, l.gs, l.gd, l.an]) if (n) n.disconnect(); } catch (e) {}
  }
  function vFail(l) { if (V.links.get(l.id) !== l) return; V.fail.set(l.id, performance.now()); vClose(l.id, true); vEmit(true); }
  function vMix(l) { if (!l.gs) return; const sp = (V.speaker && V.speaker === l.id) || (V.pv.st === 'on' && V.pv.id === l.id), cut = !sp && V.mute && V.speaker !== 0; l.gs.gain.value = sp || cut ? 0 : 1; l.gd.gain.value = sp ? 1 : 0; }   // 1.13.19 : muet du public : seul le lien de l'orateur est joue
  function vAttach(l, stream) {
    if (!V.ctx || l.src) return;
    const el = new Audio(); el.muted = true; el.srcObject = stream; const pl = el.play(); if (pl && pl.catch) pl.catch(() => {}); l.el = el;   // Chrome : un flux distant n'entre dans Web Audio que s'il est aussi branche sur un element media
    l.src = V.ctx.createMediaStreamSource(stream);
    l.an = V.ctx.createAnalyser(); l.an.fftSize = 512; l.buf = new Uint8Array(l.an.fftSize); l.src.connect(l.an);
    l.pn = V.ctx.createPanner(); l.pn.panningModel = 'HRTF'; l.pn.distanceModel = 'linear'; l.pn.refDistance = 1; l.pn.maxDistance = VOICE_RANGE; l.pn.rolloffFactor = 1;
    l.gs = V.ctx.createGain(); l.gd = V.ctx.createGain();
    l.src.connect(l.pn); l.pn.connect(l.gs); l.gs.connect(V.master);      // voix de proximite : position et distance
    l.src.connect(l.gd); l.gd.connect(V.master);                          // voix de l'orateur : directe, partout pareil
    vMix(l);
  }
  function vOpen(id, initiator) {
    if (V.links.has(id) || !V.on || typeof RTCPeerConnection === 'undefined') return null;
    const pc = new RTCPeerConnection({ iceServers: V.ice.length ? [{ urls: V.ice.slice() }] : [] });
    const l = { id, pc, state: 'wait', t0: performance.now(), initiator, queue: [], remote: false, speaking: false, quiet: 0, dis: 0, el: null, src: null, an: null, buf: null, pn: null, gs: null, gd: null };
    V.links.set(id, l);
    if (initiator) { const tc = pc.addTransceiver('audio', { direction: 'sendrecv' }); if (V.track) tc.sender.replaceTrack(V.track).catch(() => {}); }   // 1.13.18 : seul l'offreur cree sa ligne audio ; le repondeur utilise celle que l'offre lui fait creer
    pc.onicecandidate = e => { if (e.candidate) vSend(id, { k: 'c', c: { candidate: e.candidate.candidate, sdpMid: e.candidate.sdpMid, sdpMLineIndex: e.candidate.sdpMLineIndex } }); };
    pc.ontrack = e => vAttach(l, e.streams && e.streams[0] ? e.streams[0] : new MediaStream([e.track]));
    pc.onconnectionstatechange = () => {
      if (V.links.get(id) !== l) return;
      const s = pc.connectionState;
      if (s === 'connected') { l.state = 'link'; l.dis = 0; vEmit(true); }
      else if (s === 'failed' || s === 'closed') vFail(l);
      else if (s === 'disconnected') l.dis = performance.now();
    };
    return l;
  }
  async function vOffer(l) {
    try { const o = await l.pc.createOffer(); await l.pc.setLocalDescription(o); vSend(l.id, { k: 'o', sdp: l.pc.localDescription.sdp }); } catch (e) { vFail(l); }
  }
  async function vFlush(l) { const q = l.queue; l.queue = []; for (const c of q) { try { await l.pc.addIceCandidate(c); } catch (e) {} } }
  async function vRtc(m) {
    const d = m.d; if (!d || typeof d !== 'object' || !Number.isInteger(m.id)) return;
    const q = P.peers.get(m.id), k = d.k;
    if (q && q.k && P.ignored.has(q.k)) return;
    if (k === 'pv') { vPvRecv(m.id, d); return; }
    if (V.pv.st === 'on' && m.id !== V.pv.id && (k === 'hi' || k === 'o')) return;      // 1.13.64 : voix privee : plus de lien ni de reponse pour les autres
    if (k === 'hi') { if (!V.on) return; V.hi.add(m.id); if (d.r !== 1) { V.hiSent.add(m.id); vSend(m.id, { k: 'hi', r: 1 }); } V.t1 = 0; return; }   // un 'hi' recu recoit toujours une reponse (r:1, qui n'en appelle pas d'autre) : le 'hi' envoye avant que l'autre active sa voix est perdu
    if (k === 'bye') { V.hi.delete(m.id); V.hiSent.delete(m.id); V.fail.delete(m.id); vClose(m.id, false); vEmit(true); return; }
    if (k === 'x') { const l = V.links.get(m.id); if (l && l.state !== 'link') V.fail.set(m.id, performance.now()); vClose(m.id, false); vEmit(true); return; }
    if (!V.on || !q) return;
    if (k === 'o') {
      if (typeof d.sdp !== 'string' || d.sdp.length > 3000) return;
      vClose(m.id, false);      // une nouvelle offre remplace le lien (l'autre a recommence)
      const l = vOpen(m.id, false); if (!l) return;
      V.hi.add(m.id);
      try { await l.pc.setRemoteDescription({ type: 'offer', sdp: d.sdp }); l.remote = true; for (const x of l.pc.getTransceivers()) { x.direction = 'sendrecv'; if (V.track) await x.sender.replaceTrack(V.track); } await vFlush(l); const a = await l.pc.createAnswer(); await l.pc.setLocalDescription(a); vSend(m.id, { k: 'a', sdp: l.pc.localDescription.sdp }); } catch (e) { vFail(l); }
    }
    else if (k === 'a') {
      const l = V.links.get(m.id); if (!l || typeof d.sdp !== 'string' || d.sdp.length > 3000) return;
      try { await l.pc.setRemoteDescription({ type: 'answer', sdp: d.sdp }); l.remote = true; await vFlush(l); } catch (e) { vFail(l); }
    }
    else if (k === 'c') {
      const l = V.links.get(m.id), c = d.c; if (!l || !c || typeof c.candidate !== 'string') return;
      const ci = { candidate: c.candidate.slice(0, 400), sdpMid: typeof c.sdpMid === 'string' ? c.sdpMid.slice(0, 20) : null, sdpMLineIndex: Number.isInteger(c.sdpMLineIndex) ? c.sdpMLineIndex : null };
      if (l.remote) { try { await l.pc.addIceCandidate(ci); } catch (e) {} } else l.queue.push(ci);
    }
  }
  function vWelcome(m) {
    V.ok = m.voice === true;
    V.ice = Array.isArray(m.ice) ? m.ice.filter(u => typeof u === 'string' && /^stuns?:/.test(u)).slice(0, 4) : [];
    V.speaker = Number.isInteger(m.speaker) ? m.speaker : 0; V.djId = Number.isInteger(m.dj) ? m.dj : 0; djVerrou(); V.mute = m.mute === true && (V.speaker !== 0 || V.djId !== 0); vTrack();
    V.t1 = 0; vEmit(true);
  }
  function vPeerGone(id) { if (V.pv.id === id) vPvEnd(false, V.pv.st === 'on' ? 'ended' : 'cancel', 'gone'); vClose(id, false); V.hi.delete(id); V.hiSent.delete(id); V.fail.delete(id); V.near.delete(id); if (V.speaker === id) { V.speaker = 0; V.mute = false; vTrack(); } if (V.djId === id) { V.djId = 0; vEmit(true); } }
  function vReset() {      // la connexion de presence est perdue : plus de lien, plus d'orateur ; le micro reste pris, la voix repart au prochain welcome
    vPvEnd(false, 'ended', 'conn');
    for (const id of [...V.links.keys()]) vClose(id, false);
    V.hi.clear(); V.hiSent.clear(); V.fail.clear(); V.speaker = 0; V.djId = 0; djVerrou(true); V.mute = false; V.dj = false; if (onLive) onLive([]); V.ok = false; vTrack(); vEmit(true);
  }
  async function vStart(mic) {
    if (V.on) return { ok: true, mic: V.mic };
    if (!vOK()) return { ok: false, why: 'off' };
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC || typeof RTCPeerConnection === 'undefined') return { ok: false, why: 'support' };
    const ctx = new AC();      // cree tout de suite (dans le geste du visiteur) : le navigateur le laisse alors sonner
    let stream = null;
    if (mic) {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { try { ctx.close(); } catch (e) {} return { ok: false, why: 'nomic' }; }
      try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); }
      catch (e) { try { ctx.close(); } catch (x) {} return { ok: false, why: e && (e.name === 'NotAllowedError' || e.name === 'SecurityError') ? 'denied' : 'nomic' }; }
    }
    if (!vOK() || V.on) { if (stream) stream.getTracks().forEach(t => t.stop()); try { ctx.close(); } catch (e) {} return { ok: V.on, why: 'off' }; }
    V.ctx = ctx; V.master = ctx.createGain(); V.master.gain.value = V.vol; V.master.connect(ctx.destination);
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
    V.stream = stream; V.track = stream ? stream.getAudioTracks()[0] || null : null; V.mic = !!V.track;
    if (V.track) { vTrack(); const s = ctx.createMediaStreamSource(new MediaStream([V.track])); V.an = ctx.createAnalyser(); V.an.fftSize = 512; V.buf = new Uint8Array(V.an.fftSize); s.connect(V.an); }
    V.on = true; V.t1 = 0; vEmit(true);
    return { ok: true, mic: V.mic };
  }
  function vStop() {
    if (!V.on) return;
    vPvEnd(true, 'ended', 'off');
    for (const id of V.hiSent) vSend(id, { k: 'bye' });
    for (const id of [...V.links.keys()]) vClose(id, false);
    if (V.speaker && V.speaker === P.id && P.ws && P.ws.readyState === 1) P.ws.send(JSON.stringify({ t: 'speaker', cr: crF(), off: true }));
    V.hi.clear(); V.hiSent.clear(); V.fail.clear();
    if (V.stream) V.stream.getTracks().forEach(t => t.stop());
    if (V.ctx) { try { V.ctx.close(); } catch (e) {} }
    V.on = false; V.mic = false; V.stream = V.track = V.ctx = V.master = V.an = V.buf = null; V.level = 0; V.speaking = false;
    vEmit(true);
  }
  function vTalk(b) { V.talk = !!b; vTrack(); V.t2 = 0; }
  function vVol(v) { V.vol = Math.max(0, Math.min(1, Number(v) || 0)); if (V.master) V.master.gain.value = V.vol; }
  function vRms(an, buf) { an.getByteTimeDomainData(buf); let s = 0; for (let i = 0; i < buf.length; i++) { const v = (buf[i] - 128) / 128; s += v * v; } return Math.sqrt(s / buf.length); }
  function vPos(node, x, y, z) { if (node.positionX) { node.positionX.value = x; node.positionY.value = y; node.positionZ.value = z; } else node.setPosition(x, y, z); }
  function vLinks(now) {
    if (!vOK()) return;
    if (V.pv.st === 'on') vLinksPv(now); else vLinksNear(now);
    for (const l of [...V.links.values()]) {
      if (l.state === 'wait' && now - l.t0 > VOICE_WAIT) vFail(l);
      else if (l.dis && l.pc.connectionState !== 'connected' && now - l.dis > VOICE_LOST) vFail(l);
    }
    for (const [id, t] of [...V.fail]) if (now - t >= VOICE_RETRY) V.fail.delete(id);
  }
  function vLinksPv(now) {      // 1.13.64 : voix privee en cours : seul le partenaire, a n'importe quelle distance
    const id = V.pv.id, q = P.peers.get(id);
    if (!q) { vPvEnd(true, 'ended', 'gone'); return; }
    if (vPvIgn(id)) { vPvEnd(true, 'ended', 'ignored'); return; }
    for (const x of [...V.links.keys()]) if (x !== id) vClose(x, true);
    for (const x of [...V.hiSent]) if (x !== id) { vSend(x, { k: 'bye' }); V.hiSent.delete(x); }
    const lk = V.links.get(id), blocked = V.fail.has(id) && now - V.fail.get(id) < VOICE_RETRY;
    if (!V.hiSent.has(id)) { V.hiSent.add(id); vSend(id, { k: 'hi' }); }
    if (!lk && !blocked && V.hi.has(id) && P.id < id) { const l = vOpen(id, true); if (l) vOffer(l); }
  }
  function vLinksNear(now) {
    const sp = V.speaker, iAmSp = !!sp && sp === P.id, me = W.pos, cand = [];
    for (const q of P.peers.values()) {
      if (!q.g.visible || q.guide) continue;
      const d = Math.hypot(q.tx - me.x, q.ty - me.y, q.tz - me.z), ign = !!q.k && P.ignored.has(q.k), lk = V.links.get(q.id), spRel = !!sp && (q.id === sp || iAmSp);
      cand.push({ q, d, spRel, want: !ign && (spRel || (!(V.mute && sp) && d <= (lk ? VOICE_DROP : VOICE_RANGE))), ign });
    }
    cand.sort((a, b) => a.d - b.d);
    let nNear = 0, nSp = 0;
    for (const c of cand) {
      c.ok = c.want;
      if (c.ok) { if (c.spRel) { if (++nSp > (iAmSp ? VOICE_SPEAKER_MAX : 1)) c.ok = false; } else if (++nNear > VOICE_MAX) c.ok = false; }
    }
    for (const c of cand) {
      const id = c.q.id, lk = V.links.get(id), blocked = V.fail.has(id) && now - V.fail.get(id) < VOICE_RETRY;
      if (c.ign) { if (V.hiSent.has(id)) { vSend(id, { k: 'bye' }); V.hiSent.delete(id); V.hi.delete(id); } if (lk) vClose(id, true); continue; }
      if (c.ok) {
        if (!V.hiSent.has(id)) { V.hiSent.add(id); vSend(id, { k: 'hi' }); }
        if (!lk && !blocked && V.hi.has(id) && P.id < id) { const l = vOpen(id, true); if (l) vOffer(l); }
      }
      else if (lk) vClose(id, true);
    }
  }
  function vTick(dt, now) {
    vPvTick(now);
    if (!V.on) { if (walking && now - V.t2 > 400) { V.t2 = now; vEmit(false); } return; }   // 1.13.62 : voix coupee : la liste des visiteurs a portee reste a jour
    if (!walking) { vStop(); return; }
    if (V.ctx && V.ctx.state === 'suspended') V.ctx.resume().catch(() => {});
    if (V.ctx) {
      const L = V.ctx.listener, p = camera.position, f = camera.getWorldDirection(V.tmp);
      if (L.positionX) { L.positionX.value = p.x; L.positionY.value = p.y; L.positionZ.value = p.z; L.forwardX.value = f.x; L.forwardY.value = f.y; L.forwardZ.value = f.z; L.upX.value = 0; L.upY.value = 1; L.upZ.value = 0; }
      else { L.setPosition(p.x, p.y, p.z); L.setOrientation(f.x, f.y, f.z, 0, 1, 0); }
      for (const l of V.links.values()) { const q = P.peers.get(l.id); if (l.pn && q) vPos(l.pn, q.g.position.x, q.g.position.y + 1.6 * avEch(q.g), q.g.position.z); }
    }
    if (now - V.t1 > 400) { V.t1 = now; vLinks(now); }
    if (now - V.t2 > 120) {
      V.t2 = now;
      vTrack(); if (V.an) { V.level = vRms(V.an, V.buf); V.speaking = V.talk && !vMuted() && V.level > 0.02; }
      for (const l of V.links.values()) if (l.an) { if (vRms(l.an, l.buf) > 0.015) l.quiet = now; l.speaking = now - l.quiet < 400; }
      vEmit(false);
    }
  }
  async function vStats() {
    const out = [];
    for (const l of V.links.values()) {
      let bytes = 0, sent = 0;
      try { (await l.pc.getStats()).forEach(r => { if (r.type === 'inbound-rtp' && r.kind === 'audio') bytes += r.bytesReceived || 0; if (r.type === 'outbound-rtp' && r.kind === 'audio') sent += r.bytesSent || 0; }); } catch (e) {}
      out.push({ id: l.id, state: l.state, received: bytes, sent, conn: l.pc.connectionState, spatial: !((V.speaker && V.speaker === l.id) || (V.pv.st === 'on' && V.pv.id === l.id)), heard: !!l.gs && (l.gs.gain.value > 0 || l.gd.gain.value > 0) });
    }
    return out;
  }
  function presenceMsg(m) {
    if (!m || typeof m !== 'object') return;
    if (m.t === 'welcome') {
      P.id = m.id; P.avmax = Number.isFinite(m.avmax) ? m.avmax : undefined; avEnv = null; avReq = null; /* 1.16.71 */ P.dm = m.dm === true; P.chatMax = Number.isInteger(m.maxchat) && m.maxchat > 0 ? Math.min(CHAT_MAX, m.maxchat) : CHAT_MAX; (m.peers || []).forEach(addPeer); pStatus('online'); dodgeWelcome(); vWelcome(m); syWelcome(m); lightWelcome(m); radioCutWelcome(m); versAccueil(m); doorWelcome(m);
      P.serverColor = Number.isInteger(m.color) && m.color >= 0 && m.color <= 0xFFFFFF ? m.color : null;
      if (m.name) setMyName(m.name);
      if (m.role === 'spectator' && walking && P.ws) P.ws.send(JSON.stringify({ t: 'role', walker: true, name: P.want }));
      if (radioWant && P.ws) P.ws.send(JSON.stringify({ t: 'radio', url: radioWant }));   // reconnexion : le titre de la radio écoutée
      liveSent = '[]'; liveSend();   // 1.13.21 : reconnexion : la zone radio ou je me trouve
      if (onChat && cfg.chat !== false) (m.history || []).forEach(h => onChat({ id: h.id, name: cleanName(h.name) || '?', text: String(h.text || '').slice(0, CHAT_MAX), self: false, history: true, n: Number.isFinite(h.n) ? h.n : undefined, ts: Number.isFinite(h.t) ? h.t : undefined }));
    }
    else if (m.t === 'join') { const had = P.peers.has(m.id) || m.id === P.id; addPeer(m); pStatus('online'); if (m.guide === 1) return; /* 1.16.96 : le guide arrive sans bruit */ if (onChat && cfg.chat !== false) onChat({ system: true, text: tr('core.joined', cleanName(m.name) || '?') }); if (!had && onPeer) onPeer('join', cleanName(m.name) || '?'); }   // v36 : onPeer = visiteur EN PROMENADE qui arrive ou part (jamais moi, jamais la liste initiale)
    else if (m.t === 'leave') { const q = P.peers.get(m.id); removePeer(m.id); pStatus('online'); if (q && q.guide) return; if (q && onChat && cfg.chat !== false) onChat({ system: true, text: tr('core.left', q.name) }); if (q && onPeer) onPeer('leave', q.name); }
    else if (m.t === 'chat' && cfg.chat !== false) {
      const text = String(m.text || '').slice(0, CHAT_MAX), q = P.peers.get(m.id);
      if (q && q.k && P.ignored.has(q.k)) return;   // 1.12.30 : visiteur ignore : ni ligne de chat ni bulle
      if (q) showBubble(q, text);
      if (onChat) onChat({ id: m.id, name: q && q.guide ? nomIA(q.name) : cleanName(m.name) || (q && q.name) || '?', text, self: m.id === P.id, history: false, n: Number.isFinite(m.n) ? m.n : undefined, ts: Number.isFinite(m.ts) ? m.ts : undefined });
    }
    else if (m.t === 'dm') {   // 1.12.30 : message prive (le serveur ne le garde pas) ; un ignore n'arrive jamais jusqu'a la page
      const k = typeof m.k === 'string' ? m.k.slice(0, 24) : '', self = m.self === true;
      if (!onDM || cfg.chat === false || (!self && k && P.ignored.has(k))) return;
      const g = P.peers.get(m.id); onDM({ id: m.id, name: g && g.guide ? nomIA(g.name) : cleanName(m.name) || '?', k, text: String(m.text || '').slice(0, CHAT_MAX), self, ts: Number.isFinite(m.ts) ? m.ts : Date.now() / 1000 });
    }
    else if (m.t === 'dmerr') { if (onDMErr) onDMErr({ to: m.to, why: String(m.why || '').slice(0, 12) }); }
    else if (m.t === 'sync') syMsg(m);
    else if (m.t === 'syncerr') { if (onSyncErr) onSyncErr({ zone: String(m.zone || '').slice(0, 64), why: String(m.why || '').slice(0, 12) }); }   // 1.14.14 : playlist commune
    else if (m.t === 'light') lightMsg(m);
    else if (m.t === 'door') { if (typeof m.k === 'string') doorFar(m.k, m.open === true, Number(m.c) > 0 ? Number(m.c) : 0); }   // 1.15.272
    else if (m.t === 'lighterr') { if (onLightErr) onLightErr({ zone: String(m.zone || '').slice(0, 64), why: String(m.why || '').slice(0, 12) }); }   // 1.15.34 : projecteurs par le DJ
    else if (m.t === 'radiocut') radioCutMsg(m);
    else if (m.t === 'radiocuterr') { if (onRadioCutErr) onRadioCutErr({ zone: String(m.zone || '').slice(0, 64), why: String(m.why || '').slice(0, 12) }); }   // 1.15.36 : radios par le DJ, sans stream
    else if (m.t === 'rtc') vRtc(m);
    else if (m.t === 'rtcerr') { if (m.why === 'off') { V.ok = false; vEmit(true); } else if (m.why === 'gone' && Number.isInteger(m.to)) vClose(m.to, false); }
    else if (m.t === 'live') { V.dj = m.on === true; if (onLive) onLive(V.dj && Array.isArray(m.urls) ? m.urls.filter(u => typeof u === 'string').slice(0, 8) : []); vTrack(); V.t1 = 0; vEmit(true); }   // 1.13.21 : DJ en direct dans ma zone radio (voir liveSet)
    else if (m.t === 'speaker') { V.speaker = Number.isInteger(m.id) ? m.id : 0; V.mute = m.mute === true && (V.speaker !== 0 || V.djId !== 0); if (V.speaker) vPvEnd(true, V.pv.st === 'on' ? 'ended' : 'cancel', 'speaker'); vTrack(); for (const l of V.links.values()) vMix(l); V.t1 = 0; vEmit(true); }
    else if (m.t === 'mod') {   // 1.13.24 : moderation depuis la page : etat du salon (visiteurs, bannissements)
      if (onMod) onMod({ peers: (Array.isArray(m.peers) ? m.peers : []).slice(0, 200).filter(q => q && Number.isInteger(q.id)).map(q => ({ id: q.id, name: cleanName(q.name), spectator: q.spectator === true })),
        bans: (Array.isArray(m.bans) ? m.bans : []).slice(0, 200).filter(b => b && Number.isFinite(b.at)).map(b => ({ at: b.at, name: String(b.name || '').slice(0, 40), until: Number.isFinite(b.until) ? b.until : 0, reason: String(b.reason || '').slice(0, 100) })) });
    }
    else if (m.t === 'moderr') { if (onModErr) onModErr({ why: String(m.why || '').slice(0, 12) }); }
    else if (m.t === 'speakererr') { if (onVoiceErr) onVoiceErr({ why: String(m.why || '').slice(0, 12) }); }
     else if (m.t === 'dj') { V.djId = Number.isInteger(m.id) ? m.id : 0; vEmit(true); djVerrou(); }
     else if (m.t === 'djerr') { if (onVoiceErr) onVoiceErr({ why: String(m.why || '').slice(0, 12) }); }
    else if (m.t === 'history') {   // v37 : page plus ancienne de l'historique du salon (réponse à requestHistory)
      if (onHistory && cfg.chat !== false) onHistory({ more: m.more === true, msgs: (Array.isArray(m.msgs) ? m.msgs : []).slice(0, 100).map(h => ({ id: h.id, name: cleanName(h.name) || '?', text: String(h.text || '').slice(0, CHAT_MAX), self: false, history: true, n: Number.isFinite(h.n) ? h.n : undefined, ts: Number.isFinite(h.t) ? h.t : undefined })) });
    }
    else if (m.t === 'notice') { if (onChat && cfg.chat !== false) onChat({ system: true, text: String(m.text || '').slice(0, 120) }); }
    else if (m.t === 'radio') { if (onRadio) onRadio(String(m.url || ''), String(m.title || '').slice(0, 200)); }   // 1.10.34 : titre du morceau d'un flux radio (serveur --radios)
    else if (m.t === 'pos') {
      const q = P.peers.get(m.id);
      if (q && Array.isArray(m.p) && m.p.every(Number.isFinite)) {
        q.tx = m.p[0]; q.ty = m.p[1]; q.tz = m.p[2]; q.tyaw = Number.isFinite(m.yaw) ? m.yaw : q.tyaw; if (q.g.userData.sit !== (m.sit === true)) { q.g.userData.sit = m.sit === true; dirty = true; } { const i = incOk(m.inc), o = q.g.userData.inc; if (String(i) !== String(o || null)) { q.g.userData.inc = i; dirty = true; } }   /* 1.16.51 */
        if (!!q.g.userData.fly !== (m.fly === true)) { q.g.userData.fly = m.fly === true; dirty = true; }   /* 1.16.71 */
        if (!!q.g.userData.lie !== (m.lie === true)) { q.g.userData.lie = m.lie === true; dirty = true; }   /* 1.16.46 */
        if (!q.g.visible) { q.g.position.set(q.tx, q.ty, q.tz); q.g.rotation.y = q.tyaw; q.g.visible = true; }
      }
    }
    else if (m.t === 'obj') { objApply(m); motNote(m, false); }
    else if (m.t === 'objdel') { objDelApply(m.ref, m.del === true); }   // 1.15.246
    else if (m.t === 'objlight') lumApply(m.ref, m.v === undefined ? null : m.v);   // 1.16.88
    else if (m.t === 'objdance') { danApply(m.ref, m.v === undefined ? null : m.v); }   // 1.16.77
    else if (m.t === 'dance') { const q = P.peers.get(m.id); if (q) { q.g.userData.danse = danRef(m.ref); dirty = true; } }
    else if (m.t === 'objveh') { pilApply(m.ref, m.v === undefined ? null : m.v); }   // 1.16.49
    else if (m.t === 'objdoor') { porteApply(m.ref, m.v === undefined ? null : m.v, m.p); }   // 1.16.5
    else if (m.t === 'objghost') { objGhostApply(m.ref, m.ghost === true ? 'ghost' : m.solid === true ? 'solid' : ''); }   // 1.15.255 ; 1.15.262 : solide
    else if (m.t === 'objkeep') { if (typeof m.ref === 'string' && m.ref) { if (m.keep === true) OBJ_KEEP.add(m.ref); else OBJ_KEEP.delete(m.ref); modsChanged(); } }   // 1.15.255
    else if (m.t === 'objimp') { impWant(m.ref, m.name); }
    else if (m.t === 'impdata') { impRecv(m); }
    else if (m.t === 'verstate') versEtatRecu(m);   // 1.16.94
    else if (m.t === 'vers') { const L = versPropre(m.l), n = L.find(v => v.id === m.new); P.vers = L; versDit(n && n.pid !== P.id ? { new: n.name } : {}); }
    else if (m.t === 'vererr') versRep({ error: String(m.why || '').slice(0, 12) });
    else if (m.t === 'imperr') { if (onCarry) onCarry('impfail', ''); }
    else if (m.t === 'objtake') {
      if (typeof m.ref === 'string' && m.ref) {
        OBJ_HELD.set(m.ref, m.id); motNote(m, true);
        if ((OBJ_MINE === m.ref || CARRY.follow.some(f => objRef(f.n) === m.ref)) && CARRY.node) { carryDrop(true, true); if (onCarry) onCarry('taken', ''); }
      }
    }
    else if (m.t === 'objdrop') { if (typeof m.ref === 'string') { OBJ_HELD.delete(m.ref); MOTS.m.delete(m.ref); regridLater(m.ref); } }   // 1.15.251 : objet pose par un autre : mes collisions refaites a sa place
    else if (m.t === 'objtakeerr') {
      if (typeof m.ref === 'string' && (OBJ_MINE === m.ref || CARRY.follow.some(f => objRef(f.n) === m.ref)) && CARRY.node) { carryDrop(true, true); if (onCarry) onCarry('taken', ''); }
    }
    else if (m.t === 'name') {
      const q = P.peers.get(m.id);
      if (q) { q.name = cleanName(m.name); const old = q.g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse); if (old) { q.g.remove(old); old.material.map.dispose(); old.material.dispose(); } const l = makeLabel(q.name); l.position.y = avNom(q.g); q.g.add(l); }
    }
    else if (m.t === 'you') { setMyName(m.name); }
    else if (m.t === 'color') {
      const q = P.peers.get(m.id);
      if (q && Number.isInteger(m.color) && m.color >= 0 && m.color <= 0xFFFFFF) recolorPeer(q, m.color);
    }
    else if (m.t === 'av') {   // 1.14.34 : un visiteur change de type d'avatar : son corps est refait, le nom et la bulle restent
      const q = P.peers.get(m.id);
      if (q && Number.isInteger(m.av) && m.av >= 0 && m.av < AV_N && (m.av !== q.av || (m.gait === 1) !== q.g.userData.gait)) { q.av = m.av; q.g.userData.gait = m.gait === 1; avatarSetType(q.g, m.av, q.color, q.glbA || null); dirty = true;   /* 1.16.75 : la demarche suit la variante */ }
    }
    else if (m.t === 'avcm') { const q = P.peers.get(m.id); if (q && cmOk(m.cm) === m.cm) avTaille(q.g, m.cm); }   // 1.16.74
    else if (m.t === 'avglb') { const q = P.peers.get(m.id); if (q) q.glb = avOk(m.glb); }   // 1.16.71
    else if (m.t === 'avdata') { avatarRecu(m); }
    else if (m.t === 'avok') { if (onAvatar) onAvatar('ok'); }
    else if (m.t === 'averr') { if (onAvatar) onAvatar(m.why === 'size' ? 'size' : 'full', null, m.max); }
    else if (m.t === 'kicked' || m.t === 'banned') {
      P.blocked = true;
      let r = String(m.reason || '').slice(0, 120);
      if (m.t === 'banned' && m.until) r += tr('core.ban.until', new Date(m.until * 1000).toLocaleString(i18nLocale));
      pStatus(m.t, r);
    }
    else if (m.t === 'refused') {   // v51 : refus d'un serveur à créateurs (origine non déclarée, créateur suspendu, salon hors préfixe, trop de salons) : pas de nouvelle tentative
      P.blocked = true;
      const RF = { origin: tr('core.pres.refused.origin'), off: tr('core.pres.refused.off'), room: tr('core.pres.refused.room'), rooms: tr('core.pres.refused.rooms') };
      pStatus('refused', RF[m.why] || tr('core.pres.refused.unknown'));
    }
    else if (m.t === 'full') { pStatus('full'); }
    dirty = true;
  }
  // v51 : adresse de présence ; « * » à la place du nom = le même nom que la page (la présence au même endroit que la page ; disque et viewer : 127.0.0.1) ; 0.0.0.0 -> 127.0.0.1
  function presUrl(u) { return String(u || '').trim().replace(/^(wss?:\/\/)(\*|0\.0\.0\.0)(?=[:/]|$)/i, (m, p, h) => p + (h === '*' ? (location.hostname || '127.0.0.1') : '127.0.0.1')); }
  function presenceConnect() {
    if (!cfg.presenceUrl || P.ws) return;
    P.blocked = false; P.opened = false; P.stopped = false; P.closeCode = null; P.closeReason = '';
    pStatus('connecting');
    let ws;
    try { ws = new WebSocket(presUrl(cfg.presenceUrl)); } catch (e) { pStatus('error', e && e.name === 'SecurityError' ? tr('core.pres.secerr') : tr('core.pres.never')); return; }
    P.ws = ws;
    ws.onopen = () => { P.cr = isCreator162(); P.retry = 0; P.opened = true; P.everOpened = true; { const h = { t: 'hello', room: cfg.room || cfg.roomDefault || '', name: P.want, uid, spectator: !walking }; if (P.cr) h.creator = true; if (cfg.noEdit === true) h.noEdit = true; if (cfg.noDrive === true) h.noDrive = true; if (cfg.noImport === true) h.noImport = true; /* 1.15.246 : declaration du salon */ if (P.myColor !== null) h.color = P.myColor; if (P.myAv) h.av = P.myAv; if (P.myGait) h.gait = 1; if (P.myCm !== 175) h.cm = P.myCm; ws.send(JSON.stringify(h)); } };
    ws.onmessage = ev => { let m; try { m = JSON.parse(ev.data); } catch (_) { return; } presenceMsg(m); };
    ws.onerror = () => {};
    ws.onclose = ev => {
      if (P.ws !== ws) return;
      const code = ev && Number.isInteger(ev.code) ? ev.code : null, why = String((ev && ev.reason) || '').slice(0, 120);   // v45 : code et raison de la fermeture (jamais ouverte : le navigateur donne 1006 sans raison)
      P.closeCode = code; P.closeReason = why;
      P.ws = null; P.id = null; clearPeers();
      if (P.blocked) return;
      if ((walking || spectateOn) && P.state !== 'full') {
        const why2 = P.opened ? tr('core.pres.closed', code === null ? '?' : code, why ? ' : ' + why : '') : tr('core.pres.never');
        clearTimeout(P.timer);
        if (P.retry + 1 >= (P.everOpened ? PRES_TRIES_LOST : PRES_TRIES_NEVER)) { P.stopped = true; pStatus('error', why2, true); }   // essais arretes jusqu'au rechargement de la page (ou jusqu'a un nouveau passage en promenade)
        else { pStatus('error', why2); P.timer = setTimeout(presenceConnect, Math.min(15000, 1500 * (++P.retry))); }
      }
      else if (!walking) pStatus('off');
    };
  }
  function presenceEnter() {
    if (!cfg.presenceUrl) return;
    if (P.ws && P.ws.readyState === 1 && P.id) { P.ws.send(JSON.stringify({ t: 'role', walker: true, name: P.want })); pStatus('online'); }
    else if (!P.ws) presenceConnect();
  }
  function presenceLeave() {
    if (spectateOn && P.ws && P.ws.readyState === 1) { P.ws.send(JSON.stringify({ t: 'role', walker: false })); pStatus('online'); }
    else presenceDisconnect();
  }
  function presenceDisconnect() {
    clearTimeout(P.timer);
    const ws = P.ws; P.ws = null; P.id = null;
    if (ws) { try { ws.close(); } catch (_) {} }
    clearPeers(); if (P.state !== 'off') pStatus('off');
  }
  // v37 : alerte « pseudo cité » : demi-seconde visible, demi-seconde cachée, SANS limite de durée, jusqu'à ma première action (touche, clic, mouvement de l'avatar, envoi) ;
  // concerne l'étiquette du nom de l'auteur, sa bulle (si elle existe encore) et, côté page, la ligne du message (onBlink / onBlinkEnd). Plusieurs citations : toutes clignotent.
  const BL = { on: false, t0: 0, vis: true, px: 0, pz: 0, yaw: 0 };
  function blinkStop() {
    if (!BL.on) return;
    BL.on = false; BL.vis = true;
    for (const q of P.peers.values()) {
      if (!q.blink) continue;
      q.blink = null;
      const lab = q.g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse); if (lab) lab.visible = true;
      if (q.bubble) q.bubble.visible = true;
    }
    dirty = true;
    if (onBlinkEnd) onBlinkEnd();
  }
  function blinkStart(id) {
    const q = id === undefined ? null : P.peers.get(id);
    if (!BL.on) { BL.on = true; BL.t0 = performance.now(); BL.vis = true; BL.px = W.pos.x; BL.pz = W.pos.z; BL.yaw = W.yaw; }
    if (q) { q.blink = { t0: BL.t0 }; q.blinkHidden = q.blinkHidden || 0; }
    dirty = true;
    return !!q;
  }
  function blinkTick(now) {
    if (!BL.on) return;
    if (walking && (Math.hypot(W.pos.x - BL.px, W.pos.z - BL.pz) > 0.05 || Math.abs(Math.atan2(Math.sin(W.yaw - BL.yaw), Math.cos(W.yaw - BL.yaw))) > 0.02)) { blinkStop(); return; }
    const v = Math.floor((now - BL.t0) / 500) % 2 === 0;
    if (v !== BL.vis) {
      BL.vis = v; dirty = true;
      if (!v) for (const q of P.peers.values()) if (q.blink) q.blinkHidden = (q.blinkHidden || 0) + 1;
      if (onBlink) onBlink(v);
    }
  }
  for (const ev of ['keydown', 'pointerdown']) window.addEventListener(ev, e => { if (BL.on) blinkStop(); }, true);
  // 1.15.31 : presence objets : envoi de l'objet porte, reception d'un objet distant
  let OBJ_LAST = 0, OBJ_SENT = null, OBJ_REF = '';
  let OBJ_DRV = false, CARRY_FOR_DRIVE = false;   // 1.15.246 : l'objet en main sert a conduire (autorise meme avec noEdit)
  let OBJ_MINE = ''; const OBJ_HELD = new Map();   // 1.15.32 : ref que je tiens, refs tenues par les autres
  // 1.15.260 : GLB unique : objRef d'un noeud du modele parcourt toute la region (meshRefOf : nom + rang parmi les noeuds du meme nom). Dans une boucle sur
  // la region, cela faisait n x n parcours (HOME SAILS, environ 80 000 objets : page figee a Restaurer). refTable() calcule en UN parcours la meme reference
  // pour chaque noeud du modele (meme ordre de parcours que nodesNamed, donc meme rang) ; objRefT(n, table) la lit. Tuiles : null, objRef ordinaire (deja direct).
  const OWN = '::own';   // 1.15.288 : fin de la reference d'une partie principale prise seule (voir ownPart)
  const refTable = () => { if (TL.on || !model) return null; const by = new Map(); model.traverse(o => { let a = by.get(o.name); if (!a) by.set(o.name, a = []); a.push(o); }); const m = new Map(); for (const [nm, a] of by) { if (a.length === 1) m.set(a[0], nm); else a.forEach((o, i) => m.set(o, nm + '#' + i)); } return m; };
  const objRefT = (n, M) => { if (!M || (n && n.userData && n.userData.ownPart)) return objRef(n); for (let q = n; q; q = q.parent) if (q.userData && typeof q.userData.importRef === 'string' && q.userData.importRef) return q.userData.importRef; return M.has(n) ? M.get(n) : meshRefOf(model, n); };
  const objRef = n => { for (let q = n; q; q = q.parent) if (q.userData && typeof q.userData.importRef === 'string' && q.userData.importRef) return q.userData.importRef; if (!TL.on && n && n.userData && n.userData.ownPart && n.parent) return meshRefOf(model, n.parent) + OWN; return TL.on ? ((n && n.userData && typeof n.userData.ref === 'string') ? n.userData.ref : '') : meshRefOf(model, n); };   // 1.15.176 : ref stable des imports mono et tuiles
  const OBJ_V = new THREE.Vector3(), OBJ_Q = new THREE.Quaternion(), OBJ_QP = new THREE.Quaternion();
  // 1.15.289 : groupe en main : le serveur accepte 25 places par seconde et par visiteur : une partie a la fois, a tour de role, seulement celles qui ont bouge.
  // A la pose, les places pas encore envoyees partent, puis les verrous sont rendus
  const GS = { t: 0, i: 0, last: new Map() };
  const wsOK = () => !!P.ws && P.ws.readyState === 1 && !!P.id;
  function objCur(n) { n.updateWorldMatrix(true, true); n.getWorldPosition(OBJ_V); n.getWorldQuaternion(OBJ_Q); const o0 = CARRY_ORIG.get(n), k = o0 && o0.s.x > 0 ? Math.round(n.scale.x / o0.s.x * 1000) / 1000 : 1; return [r4(OBJ_V.x), r4(OBJ_V.y), r4(OBJ_V.z), r4(OBJ_Q.x), r4(OBJ_Q.y), r4(OBJ_Q.z), r4(OBJ_Q.w), k]; }
  function grpSendOne(L) {
    for (let j = 0; j < L.length; j++) {
      const n = L[(GS.i + j) % L.length], ref = objRef(n), c = objCur(n), l = GS.last.get(ref);
      if (l && c.every((v, i) => Math.abs(v - l[i]) <= 0.004)) continue;
      GS.last.set(ref, c); GS.i = (GS.i + j + 1) % L.length; movedAdd(ref);
      if (wsOK()) P.ws.send(JSON.stringify({ t: 'obj', ref, p: c.slice(0, 3), q: c.slice(3, 7), s: c[7] }));
      return true;
    }
    return false;
  }
  function grpSent() {   // a la prise : verrous demandes, places de depart notees
    GS.last.clear(); GS.i = 0; if (!CARRY.follow.length) return;
    for (const n of [CARRY.node, ...CARRY.follow.map(f => f.n)]) { GS.last.set(objRef(n), objCur(n)); if (n !== CARRY.node && wsOK()) P.ws.send(JSON.stringify({ t: 'objtake', ref: objRef(n) })); }
  }
  function grpTail(L) {
    const last = new Map(GS.last), step = () => {
      const keep = GS.last, i = GS.i; GS.last = last; GS.i = 0; const more = grpSendOne(L); GS.last = keep; GS.i = i;
      if (more && wsOK()) { setTimeout(step, 60); return; }
      if (wsOK()) for (const n of L) if (!carryHas(n)) P.ws.send(JSON.stringify({ t: 'objdrop', ref: objRef(n) }));
    };
    setTimeout(step, 60);
  }
  // 1.16.94 : la derniere place, puis le verrou rendu. Avant, ce qui avait bouge depuis le dernier envoi (90 ms) se perdait : un objet conduit s'arretait 30 cm plus loin chez les autres que chez son conducteur
  function objPose(n, ref, drv) {
    const c = objCur(n), gen = VG.n; if (OBJ_REF === ref && OBJ_SENT && c.every((v, i) => Math.abs(v - OBJ_SENT[i]) <= 0.004)) { P.ws.send(JSON.stringify({ t: 'objdrop', ref })); return; }
    setTimeout(() => { if (!wsOK() || gen !== VG.n || carryHas(n)) return; movedAdd(ref); P.ws.send(JSON.stringify({ t: 'obj', ref, p: c.slice(0, 3), q: c.slice(3, 7), s: c[7], drv: drv || undefined })); P.ws.send(JSON.stringify({ t: 'objdrop', ref })); }, 60);
  }
  function objSend(now) {
    if (CARRY.node && CARRY.follow.length) { if (walking && now - GS.t >= 60 && grpSendOne([CARRY.node, ...CARRY.follow.map(f => f.n)])) GS.t = now; return; }
    if (!walking || !CARRY.node || !model || !P.ws || P.ws.readyState !== 1 || !P.id) return;
    if (now - OBJ_LAST < 90) return;
    const n = CARRY.node;
    n.updateWorldMatrix(true, true);
    const ref = objRef(n);
    n.getWorldPosition(OBJ_V);
    n.getWorldQuaternion(OBJ_Q);
    const o0 = CARRY_ORIG.get(n), k = o0 && o0.s.x > 0 ? Math.round(n.scale.x / o0.s.x * 1000) / 1000 : 1;   // 1.15.246 : taille relative a l'origine
    const cur = [r4(OBJ_V.x), r4(OBJ_V.y), r4(OBJ_V.z), r4(OBJ_Q.x), r4(OBJ_Q.y), r4(OBJ_Q.z), r4(OBJ_Q.w), k];   // 1.16.54 : au dixieme de mm et de degre (avant : 1 cm et 0,6 degre)
    if (OBJ_SENT && OBJ_REF === ref && now - OBJ_LAST < 1000) {
      let moved = false;
      for (let i = 0; i < 8; i++) if (Math.abs(cur[i] - OBJ_SENT[i]) > 0.004) { moved = true; break; }
      if (!moved) return;
    }
    OBJ_LAST = now; OBJ_SENT = cur; OBJ_REF = ref; movedAdd(ref);
    P.ws.send(JSON.stringify({ t: 'obj', ref, p: cur.slice(0, 3), q: cur.slice(3, 7), s: cur[7], drv: OBJ_DRV || undefined }));
  }
  // 1.15.246 : objets partages : un objet pas encore trouve (tuile non chargee, GLB importe en route) est retente une fois par seconde, 3 minutes au plus
  const OBJ_TODO = new Map(), IMP_NODES = new Map(), IMP_WANT = new Map();
  let OBJ_TODO_T = 0;
  function objLater(key, fn) { if (!OBJ_TODO.has(key)) OBJ_TODO.set(key, { fn, t: performance.now() }); }
  function objTodoTick(now) {
    if (!OBJ_TODO.size || now - OBJ_TODO_T < 1000) return;
    OBJ_TODO_T = now;
    for (const [k, e] of [...OBJ_TODO]) { let ok = false; try { ok = e.fn(true); } catch (err) { ok = true; } if (ok || (now - e.t > 180000 && !(TL.on && k.startsWith('o:')))) OBJ_TODO.delete(k); }   // 1.16.90 : en tuiles, la place d'un objet attend sa tuile sans limite (avant : perdue si on y arrivait plus de 3 minutes apres)
  }
  function objFind(ref) {
    const g = IMP_NODES.get(ref); if (g) return g;
    if (ref.endsWith(OWN)) ownWake(ref);
    if (TL.on) { const l = TL.refIndex.get(ref) || []; return TL.movedRefs.get(ref) || l.find(o => tileOfTop(o)) || l.find(o => o.parent && o.parent !== TL.moved) || null; }   // 1.15.288 : une partie d'un objet aussi
    if (ref.endsWith(OWN)) { const b = resolveMeshRef(model, ref.slice(0, -OWN.length))[0]; return (b && b.children.find(c => c.userData.ownPart)) || null; }
    return model ? (resolveMeshRef(model, ref)[0] || null) : null;
  }
  function objApply(m, retry) {
    if (!m || typeof m.ref !== 'string' || !Array.isArray(m.p) || !Array.isArray(m.q)) return true;
    if (!m.p.every(Number.isFinite) || !m.q.every(Number.isFinite)) return true;
    movedAdd(m.ref);   // 1.15.255
    let n = model ? objFind(m.ref) : null;
    if (!n) { if (!retry) { const mm = m; OBJ_TODO.delete('o:' + m.ref); objLater('o:' + m.ref, r => objApply(mm, r)); } return false; }
    if (TL.on && !IMP_NODES.has(m.ref) && n !== CARRY.node && !TL.movedRefs.has(m.ref)) n = partAdopt(m.ref, n, false);   // 1.15.113 : objet deja deplace, sinon copie de premier niveau d'une tuile chargee (sortie de sa tuile, grilles non refaites comme en GLB unique)
    if (!n || n === CARRY.node || CARRY.follow.some(f => f.n === n)) return true;
    if (MERGE.on) mergeUndo();
    kfmRest(n);   // 1.15.269
    if (!CARRY_ORIG.has(n)) CARRY_ORIG.set(n, { p: n.position.clone(), q: n.quaternion.clone(), s: n.scale.clone() });   // l'etat d'origine avant la premiere modification, la mienne ou celle d'un autre
    if (n.parent) n.parent.updateWorldMatrix(true, false);
    OBJ_V.set(m.p[0], m.p[1], m.p[2]);
    if (n.parent) n.parent.worldToLocal(OBJ_V);
    n.position.copy(OBJ_V);
    OBJ_Q.set(m.q[0], m.q[1], m.q[2], m.q[3]).normalize();
    if (n.parent) { n.parent.getWorldQuaternion(OBJ_QP); n.quaternion.copy(OBJ_QP).invert().multiply(OBJ_Q); }
    else n.quaternion.copy(OBJ_Q);
    if (Number.isFinite(m.s) && m.s >= 0.01 && m.s <= 100) n.scale.copy(CARRY_ORIG.get(n).s).multiplyScalar(m.s);
    n.updateMatrix();
    n.updateMatrixWorld(true);
    if (retry) { try { regridRef(m.ref); } catch (e) {} }   // objet retrouve apres coup (arrivee, import distant) : collisions refaites
    dirty = true;
    return true;
  }
  // arrivee dans le salon : places, objets effaces et GLB importes gardes par le serveur
  function objWelcome(m) {
    if (m.objs && typeof m.objs === 'object') for (const ref of Object.keys(m.objs)) { const v = m.objs[ref]; if (Array.isArray(v) && v.length >= 7) objApply({ ref, p: v.slice(0, 3), q: v.slice(3, 7), s: v[7] }); }
    if (Array.isArray(m.objdel)) for (const ref of m.objdel) objDelApply(ref, true);
    if (Array.isArray(m.objghost)) for (const ref of m.objghost) objGhostApply(ref, 'ghost');   // 1.15.255
    if (Array.isArray(m.objsolid)) for (const ref of m.objsolid) objGhostApply(ref, 'solid');   // 1.15.262
    if (m.objdoor && typeof m.objdoor === 'object') for (const ref of Object.keys(m.objdoor)) { const e = m.objdoor[ref]; if (e && typeof e === 'object') porteApply(ref, e.v === undefined ? null : e.v, e.p); }   // 1.16.5
    if (m.objveh && typeof m.objveh === 'object') for (const ref of Object.keys(m.objveh)) pilApply(ref, m.objveh[ref] && m.objveh[ref].v !== undefined ? m.objveh[ref].v : null);   // 1.16.49
    if (m.objdance && typeof m.objdance === 'object') for (const ref of Object.keys(m.objdance)) danApply(ref, m.objdance[ref] && m.objdance[ref].v !== undefined ? m.objdance[ref].v : null);   // 1.16.77
    if (m.objlight && typeof m.objlight === 'object') for (const ref of Object.keys(m.objlight)) lumApply(ref, m.objlight[ref] && m.objlight[ref].v);   // 1.16.88
    if (danMoi) danEnvoi();
    OBJ_KEEP.clear(); if (Array.isArray(m.objkeep)) for (const ref of m.objkeep) if (typeof ref === 'string') OBJ_KEEP.add(ref);
    modsChanged();
    if (Array.isArray(m.objimp)) for (const e of m.objimp) if (e && typeof e.ref === 'string') impWant(e.ref, e.name);
  }
  function objDelApply(ref, del) {
    if (typeof ref !== 'string' || !ref || ref.length > 300) return;
    if (ref[0] === '@') { sonEfface(ref, del, true); return; }   // 1.16.47 : zone de son
    if (del) {
      if (DELETED.has(ref)) return;
      const f = r => { const n = objFind(ref); if (n) { deleteNode(n, true); return true; } if (TL.on) { DELETED.add(ref); deletedChanged(); return true; } return false; };
      if (!f()) objLater('d:' + ref, f);
    } else { OBJ_TODO.delete('d:' + ref); restoreDeleted(ref, true); }
  }
  // 1.15.255 : fantomes partages ; « Garder » par objet (decide par le createur, le serveur applique)
  const OBJ_MOVED = new Set(), OBJ_KEEP = new Set();
  function modsChanged() { try { if (typeof window !== 'undefined') window.dispatchEvent(new Event('glb2html-mods')); } catch (e) {} }
  function movedAdd(ref) { if (!OBJ_MOVED.has(ref)) { OBJ_MOVED.add(ref); modsChanged(); } }
  function objGhostSend(ref, st) { mien(ref, 'force'); if (ref && P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objghost', ref, ghost: st === 'ghost', solid: st === 'solid' })); }
  function objGhostApply(ref, st) {   // st : 'ghost', 'solid' ou '' (comme dans le fichier)
    if (typeof ref !== 'string' || !ref || ref.length > 300 || forceOf(ref) === st) return;
    let n = 0; forceMerge(() => { n = forceSet(ref, st).length; });
    if (n || TL.on) regridLater(ref);
    else objLater('g:' + ref, r => { let k = 0; forceMerge(() => { k = forceSet(ref, forceOf(ref)).length; }); if (!k) return false; try { regridRef(ref); } catch (e) {} return true; });
    modsChanged();
  }
  function modsList() {
    const m = new Map(); const add = (ref, k) => { if (!m.has(ref)) m.set(ref, []); m.get(ref).push(k); };
    for (const r of SDEL) if (sonZone(r)) add(r, 'del'); for (const r of DELETED) add(r, 'del'); for (const r of GHOST) if (FORCE_FILE.get(r) !== 'ghost') add(r, 'ghost'); for (const r of SOLID) if (FORCE_FILE.get(r) !== 'solid') add(r, 'solid'); for (const [r, c] of PORTES) if (PORTE_FILE.get(r) !== JSON.stringify([c.v, c.p])) add(r, 'door'); for (const r of PORTE_FILE.keys()) if (PORTE_OFF.has(r)) add(r, 'nodoor'); for (const [r, c] of PIL) if (PIL_FILE.get(r) !== JSON.stringify(c)) add(r, 'veh'); for (const r of PIL_FILE.keys()) if (PIL_OFF.has(r)) add(r, 'noveh'); for (const [r, c] of DAN) if (DAN_FILE.get(r) !== JSON.stringify(c)) add(r, 'dance'); for (const r of DAN_FILE.keys()) if (DAN_OFF.has(r)) add(r, 'nodance'); for (const [r, v] of LUM) if (lumObj(r)) { if (LUM_FILE.get(r) !== JSON.stringify(v)) add(r, 'lamp'); } else if (lumDe(r).length) add(r, 'light'); for (const r of LUM_OFF) if (LUM_FILE.has(r)) add(r, 'nolamp'); for (const r of OBJ_MOVED) add(r, 'moved'); for (const r of IMP_NODES.keys()) add(r, 'imp');
    const out = [];
    for (const [ref, kinds] of m) { if (ORBE.test(ref) && DELETED.has(ref)) continue; const sz = ref[0] === '@' ? sonZone(ref) : null; if (sz) { out.push({ ref, kinds, name: tr('core.son.nom', zlabel(sz) || sz.id), keep: OBJ_KEEP.has(ref) }); continue; } if (ref.startsWith('lum:')) { const l = lumDe(ref)[0]; out.push({ ref, kinds, name: tr('core.lum.nom', l.name || ref.slice(4)), keep: OBJ_KEEP.has(ref) }); continue; } let n = null; try { n = objFind(ref); } catch (e) {} out.push({ ref, kinds, name: n ? carryName(n) : (ref.length > 40 ? '...' + ref.slice(-37) : ref), keep: OBJ_KEEP.has(ref) }); }
    return out;
  }
  // 1.16.90 : sauvegarde perso. MIEN : ce que le visiteur a modifie lui-meme pendant cette visite (reference -> genres), garde par l'onglet (sessionStorage) pour survivre a un F5 ; IMP_BLOB : ses GLB importes.
  // Le fichier : un zip sans compression, sauvegarde.json (memes formes que l'arrivee dans un salon : objs, objdel, objghost, objsolid, objdoor, objveh, objdance, objlight, objimp) et les GLB importes en entier
  const IMP_BLOB = new Map(), mienCle = () => 'glb2html_mien_' + String(cfg.room || '') + '|' + location.pathname + location.search + (P.ver ? '|' + P.ver : '');   // 1.16.94 : par version
  const MIEN = new Map(); let mienT = 0, mienLu = false;
  function mienLire() { if (mienLu) return; mienLu = true; try { for (const [r, k] of JSON.parse(sessionStorage.getItem(mienCle()) || '[]')) if (typeof r === 'string' && Array.isArray(k)) MIEN.set(r, new Set(k)); } catch (e) {} }
  function mien(ref, k) {
    if (typeof ref !== 'string' || !ref || ref.length > 300) return; mienLire(); if (!MIEN.has(ref)) MIEN.set(ref, new Set()); MIEN.get(ref).add(k);
    if (!mienT) mienT = setTimeout(() => { mienNote(); modsChanged(); }, 300);
  }
  function mienNote() { clearTimeout(mienT); mienT = 0; if (mienLu) try { sessionStorage.setItem(mienCle(), JSON.stringify([...MIEN].map(([r, s]) => [r, [...s]]))); } catch (e) {} }
  function mienBouge(n) { const o = CARRY_ORIG.get(n); return !!o && (o.p.distanceTo(n.position) > 1e-3 || o.q.angleTo(n.quaternion) > 1e-3 || o.s.distanceTo(n.scale) > 1e-4); }
  function versEtat() {   // l'etat a l'ecran de ce que le visiteur a modifie ; L : pour la liste de la fenetre
    mienLire(); const j = { objs: {}, objdel: [], objghost: [], objsolid: [], objdoor: {}, objveh: {}, objdance: {}, objlight: {}, objimp: [] }, L = [], sans = [];
    const regl = (M, OFF, FILE, r, v) => (M.has(r) ? (FILE.get(r) !== JSON.stringify(v(M.get(r))) ? { v: M.get(r) } : null) : OFF.has(r) && FILE.has(r) ? { v: null } : null);
    for (const [r, K] of MIEN) {
      const imp = IMP_NODES.has(r) || K.has('imp'), k = [], n = r[0] === '@' || r.startsWith('lum:') ? null : objFind(r); let e;
      if (imp) { if (!K.has('imp') || !n || DELETED.has(r)) continue; const b = IMP_BLOB.get(r); if (!b) { sans.push(versNom(r, n)); continue; } j.objimp.push({ ref: r, name: b.name, file: 'imports/' + (j.objimp.length + 1) + '.glb' }); j.objs[r] = objCur(n); k.push('imp'); }
      else if (K.has('pos') && n && mienBouge(n)) { j.objs[r] = objCur(n); k.push('moved'); }
      if (K.has('del') && (DELETED.has(r) || SDEL.has(r))) { j.objdel.push(r); k.push('del'); }
      if (K.has('force')) { const f = forceOf(r); if (f && FORCE_FILE.get(r) !== f) { (f === 'ghost' ? j.objghost : j.objsolid).push(r); k.push(f); } }
      if (K.has('door')) { const c = PORTES.get(r); if (c ? PORTE_FILE.get(r) !== JSON.stringify([c.v, c.p]) : PORTE_OFF.has(r) && PORTE_FILE.has(r)) { j.objdoor[r] = { v: c ? c.v : null, p: c ? c.p : [] }; k.push(c ? 'door' : 'nodoor'); } }
      if (K.has('veh') && (e = regl(PIL, PIL_OFF, PIL_FILE, r, c => c))) { j.objveh[r] = e; k.push(e.v ? 'veh' : 'noveh'); }
      if (K.has('dance') && (e = regl(DAN, DAN_OFF, DAN_FILE, r, c => c))) { j.objdance[r] = e; k.push(e.v ? 'dance' : 'nodance'); }
      if (K.has('light')) { if (!lumObj(r)) { if (LUM.has(r)) { j.objlight[r] = { v: LUM.get(r) }; k.push('light'); } } else if ((e = regl(LUM, LUM_OFF, LUM_FILE, r, c => c))) { j.objlight[r] = e; k.push(e.v ? 'lamp' : 'nolamp'); } }
      if (k.length) L.push({ ref: r, name: versNom(r, n), kinds: k });
    }
    return { j, L, sans };
  }
  function versNom(r, n) { const z = r[0] === '@' ? sonZone(r) : null, l = r.startsWith('lum:') ? lumDe(r)[0] : null; return z ? tr('core.son.nom', zlabel(z) || z.id) : r.startsWith('lum:') ? tr('core.lum.nom', (l && l.name) || r.slice(4)) : n ? (n.userData.imported && n.userData.importName) || carryName(n) : r.length > 40 ? '...' + r.slice(-37) : r; }
  const versRegion = () => String(cfg.room || '').trim() || decodeURIComponent(location.pathname.split('/').pop() || '').replace(/\.html?$/i, '') || 'region';
  async function versEnregistre() {
    if (CARRY.node) carryDrop(false); const e = versEtat(); if (!e.L.length) return { n: 0, sans: e.sans };
    const j = Object.assign({ format: 'web3d-sauvegarde', version: 1, region: versRegion(), author: P.name || '', date: new Date().toISOString() }, e.j), F = [{ name: 'sauvegarde.json', data: new TextEncoder().encode(JSON.stringify(j, null, 1)) }];
    for (const o of j.objimp) F.push({ name: o.file, data: new Uint8Array(await IMP_BLOB.get(o.ref).blob.arrayBuffer()) });
    return { n: e.L.length, sans: e.sans, region: j.region, data: zipStore(F) };
  }
  async function zipLit(ab) {   // zip simple (sans compression, ou recompresse par un outil) -> Map nom -> Uint8Array
    const D = new DataView(ab), U = new Uint8Array(ab), M = new Map(); let e = ab.byteLength - 22; while (e >= 0 && D.getUint32(e, true) !== 0x06054b50) e--; if (e < 0) throw new Error('zip');
    let p = D.getUint32(e + 16, true); const N = D.getUint16(e + 10, true); let total = 0;
    for (let i = 0; i < N; i++) {
      if (D.getUint32(p, true) !== 0x02014b50) throw new Error('zip'); const m = D.getUint16(p + 10, true), c = D.getUint32(p + 20, true), t = D.getUint32(p + 24, true), a = D.getUint16(p + 28, true), nom = new TextDecoder().decode(U.subarray(p + 46, p + 46 + a)), q = D.getUint32(p + 42, true);
      p += 46 + a + D.getUint16(p + 30, true) + D.getUint16(p + 32, true); if (nom.endsWith('/')) continue; if ((total += t) > 2e9) throw new Error('zip'); const d = q + 30 + D.getUint16(q + 26, true) + D.getUint16(q + 28, true), z = U.subarray(d, d + c); if (z.length !== c) throw new Error('zip');
      if (m === 0) M.set(nom, z); else if (m === 8) M.set(nom, new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer())); else throw new Error('zip');
    }
    return M;
  }
  async function versLit(file) {   // le fichier choisi, verifie ; { error } s'il n'est pas bon
    let M, j; try { M = await zipLit(await file.arrayBuffer()); const k = [...M.keys()].find(x => /(^|\/)sauvegarde\.json$/.test(x)), d = k ? k.slice(0, -15) : ''; j = JSON.parse(new TextDecoder().decode(M.get(k))); if (!j || j.format !== 'web3d-sauvegarde') return { error: 'bad' }; if (!(j.version <= 1)) return { error: 'newer' }; j.objimp = (Array.isArray(j.objimp) ? j.objimp : []).filter(o => o && typeof o.ref === 'string' && o.ref.startsWith('import') && o.ref.length <= 300 && M.has(d + o.file)).slice(0, 500).map(o => ({ ref: o.ref, name: String(o.name || 'import').slice(0, 60), data: M.get(d + o.file) })); }
    catch (e) { return { error: 'bad' }; }
    return { j, region: String(j.region || ''), author: String(j.author || '').slice(0, 40), date: String(j.date || ''), autre: String(j.region || '') !== versRegion() };
  }
  const versLocal = () => !cfg.presenceUrl;   // sans serveur : restaurer ici meme ; avec : versions partagees
  // 1.16.94 : versions partagees. Le serveur range a part ce que contient une sauvegarde restauree : on y passe (verstate), la page remet la region comme dans son fichier puis pose l'etat recu. P.ver : version affichee
  // ('' : la region), P.vers : versions ouvertes (null : serveur trop ancien, ou pas de serveur). VG : compte des passages, et GLB importes de l'etat affiche ; un import encore en route pour un autre etat est jete
  const VG = { n: 0, imp: new Set(), rep: null, t: 0 }, verCle = () => 'glb2html_ver_' + String(cfg.room || '');
  const versPropre = l => (Array.isArray(l) ? l : []).filter(v => v && typeof v.id === 'string' && v.id.length <= 20).slice(0, 50).map(v => ({ id: v.id, name: cleanName(v.name) || '?', pid: v.pid, n: Number.isInteger(v.n) ? v.n : 0 }));
  function versDit(d) { try { window.dispatchEvent(new CustomEvent('glb2html-vers', { detail: d || {} })); } catch (e) {} }
  function versRep(r) { const f = VG.rep; VG.rep = null; clearTimeout(VG.t); if (f) f(r); }
  function versDemande(m) {   // une demande a la fois ; reponse : l'etat recu, ou { error }
    if (!(P.ws && P.ws.readyState === 1 && P.id) || !P.vers) return Promise.resolve({ error: 'server' }); if (VG.rep) return Promise.resolve({ error: 'wait' });
    return new Promise(f => { VG.rep = f; VG.t = setTimeout(() => versRep({ error: 'server' }), 15000); P.ws.send(JSON.stringify(m)); });
  }
  function versAccueil(m) {   // arrivee ou reconnexion : la region d'abord, puis la version qu'on affichait si elle est toujours ouverte
    let v = P.ver || ''; if (!v) try { v = sessionStorage.getItem(verCle()) || ''; } catch (e) {} P.vers = Array.isArray(m.vers) ? versPropre(m.vers) : null; VG.imp = new Set((Array.isArray(m.objimp) ? m.objimp : []).map(e => e && e.ref));
    if (P.ver) versBascule(Object.assign({}, m, { ver: '', held: null })); else objWelcome(m);
    if (v && P.vers && !V.djId && P.vers.some(x => x.id === v)) versDemande({ t: 'verview', ver: v }); else if (v) { try { sessionStorage.removeItem(verCle()); } catch (e) {} versDit({ why: 'closed' }); } else versDit();
  }
  function versEtatRecu(m) {
    if (typeof m.ver !== 'string') return; versBascule(m); if (m.doors) doorWelcome(m); const why = String(m.why || '');
    if (why === 'closed' || why === 'dj') versDit({ why, name: cleanName(m.name) || '' }); else { versRep({ ok: true }); versDit(); }
  }
  function versBascule(m) {
    if (DRIVE.on) driveStop(); if (CARRY.node) { QUIET = CARRY.rend = true; try { carryDrop(false, true); } finally { QUIET = CARRY.rend = false; } } if (W.seat) seatOff(true);
    mienNote(); VG.n++; VG.imp = new Set((Array.isArray(m.objimp) ? m.objimp : []).map(e => e && e.ref)); const R = versRemise();
    P.ver = m.ver; P.verNom = m.ver ? cleanName(m.name) || '' : ''; try { if (m.ver) sessionStorage.setItem(verCle(), m.ver); else sessionStorage.removeItem(verCle()); } catch (e) {}
    MIEN.clear(); mienLu = false; OBJ_HELD.clear(); MOTS.m.clear(); if (m.held && typeof m.held === 'object') for (const r of Object.keys(m.held)) if (m.held[r] !== P.id) OBJ_HELD.set(r, m.held[r]);
    objWelcome(m); for (const r of Object.keys(m.objs || {})) R.add(r); try { regridRefs([...R]); } catch (e) {} mergeApply(); PICK.node = null; if (onPick) onPick(null, 0, 0); deletedChanged(); dirty = true;
  }
  function impOte(ref, node) {   // un import s'en va vraiment
    const g = IMP_NODES.get(ref), n = node || g; if (n && n.parent) n.parent.remove(n); if (n && PICK.node && importedTop(PICK.node) === n) PICK.node = null; if (n) disposeObject(n); if (g && g !== n) return;
    IMP_NODES.delete(ref); IMP_WANT.delete(ref); IMPORTED.delete(ref); OBJ_MOVED.delete(ref); if (TL.movedRefs) TL.movedRefs.delete(ref);
  }
  function versRemise() {   // tout ce qui a ete modifie redevient comme dans le fichier de la region ; rend les objets touches
    const R = new Set(), W1 = VG.imp; if (MERGE.on) mergeUndo(); OBJ_TODO.clear();
    for (const r of [...DELETED]) { R.add(r); restoreDeleted(r, true); } for (const r of [...SDEL]) { sonEfface(r, false, true); SREV.delete(r); }
    for (const r of [...PORTES.keys(), ...PORTE_OFF]) { const f = PORTE_FILE.get(r), c = PORTES.get(r); if (f ? c && f === JSON.stringify([c.v, c.p]) : !c) { if (!f) PORTE_OFF.delete(r); continue; } if (c) for (const x of [r, ...c.p]) R.add(x); const j = f ? JSON.parse(f) : [null, []]; porteApply(r, j[0], j[1]); if (!f) PORTE_OFF.delete(r); }
    for (const [M, OFF, FILE, ap] of [[PIL, PIL_OFF, PIL_FILE, pilApply], [DAN, DAN_OFF, DAN_FILE, danApply], [LUM, LUM_OFF, LUM_FILE, lumApply]]) for (const r of new Set([...M.keys(), ...OFF])) { const f = FILE.get(r); if (f ? M.has(r) && f === JSON.stringify(M.get(r)) : !M.has(r)) { if (!f) OFF.delete(r); continue; } ap(r, f ? JSON.parse(f) : null); if (!f) OFF.delete(r); }
    for (const r of new Set([...GHOST, ...SOLID, ...FORCE_FILE.keys()])) { const f = FORCE_FILE.get(r) || ''; if (forceOf(r) !== f) { objGhostApply(r, f); R.add(r); } }
    for (const r of OBJ_MOVED) { const n = objFind(r), o = n && CARRY_ORIG.get(n); if (!o) continue; n.position.copy(o.p); n.quaternion.copy(o.q); n.scale.copy(o.s); n.updateMatrix(); n.updateMatrixWorld(true); CARRY_ORIG.delete(n); R.add(r); }
    OBJ_MOVED.clear(); for (const r of [...IMP_NODES.keys()]) if (!W1.has(r)) { impOte(r); GHOST.delete(r); SOLID.delete(r); } for (const r of [...IMP_WANT.keys()]) if (!IMP_NODES.has(r)) IMP_WANT.delete(r);
    return R;
  }
  const versVoir = id => versDemande({ t: 'verview', ver: id });
  async function versRestaureEnLigne(z) {   // ouvre une version, y verse le fichier, la propose aux autres
    if (!walking || !model) return { error: 'nowalk' }; if (!P.vers) return { error: 'server' }; if (V.djId) return { error: 'dj' }; if (!editOK()) return { error: 'noedit' };
    const r = await versDemande({ t: 'veropen' }); if (r.error) return r; const g = VG.n, j = z.j, rate = [], parti = () => g !== VG.n || !(P.ws && P.ws.readyState === 1); mienLire(); MIEN.clear();
    if (!importOK()) { for (const o of j.objimp) rate.push(o.name); j.objimp = []; }
    for (const o of j.objimp) { const ok = await new Promise(f => impSend(o.ref, o.name, o.data.slice().buffer, f)); if (parti()) return { error: 'stop' }; if (!ok) { versVoir(''); return { error: 'stop' }; } }
    const E = [], sans = new Set(rate.length ? Object.keys(j.objs || {}).filter(x => x.startsWith('import')) : []), ob = o => (o && typeof o === 'object' && !Array.isArray(o) ? Object.entries(o) : []);
    for (const [k, x] of [['o', j.objs], ['p', j.objdoor], ['v', j.objveh], ['a', j.objdance], ['l', j.objlight]]) for (const [a, b] of ob(x)) if (!sans.has(a)) E.push([k, a, b]); for (const [k, x] of [['d', j.objdel], ['g', j.objghost], ['s', j.objsolid]]) for (const a of Array.isArray(x) ? x : []) E.push([k, a, 1]);
    for (let i = 0; i < E.length;) { let n = 0; const L = []; while (i < E.length && L.length < 500) { const c = JSON.stringify(E[i]).length * 3; if (L.length && n + c > 50000) break; n += c; L.push(E[i++]); } P.ws.send(JSON.stringify({ t: 'verset', e: L })); }
    const q = await versPose(j); if (parti()) return { error: 'stop' }; P.ws.send(JSON.stringify({ t: 'verready' })); q.rate.push(...rate); return q;
  }
  async function versRestaure(z) {
    if (!z || !z.j) return { error: 'bad' }; if (!versLocal()) return versRestaureEnLigne(z); if (!walking || !model) return { error: 'nowalk' }; if (!editOK()) return { error: 'noedit' }; if (CARRY.node) carryDrop(false); return versPose(z.j);
  }
  async function versPose(j) {
    const R = new Set(), rate = [], cles = o => (o && typeof o === 'object' && !Array.isArray(o) ? Object.keys(o) : []), refs = a => (Array.isArray(a) ? a.filter(r => typeof r === 'string' && r && r.length <= 300) : []), note = (r, k) => { R.add(r); mien(r, k); };
    for (const o of j.objimp) { note(o.ref, 'imp'); if (IMP_NODES.has(o.ref)) { if (DELETED.has(o.ref)) restoreDeleted(o.ref, true); continue; } const r = await importGLBFromFile(new File([o.data], o.name + '.glb', { type: 'model/gltf-binary' }), { remoteRef: o.ref }); if (!r || !r.ok) { rate.push(o.name); R.delete(o.ref); MIEN.delete(o.ref); } }
    objWelcome({ objs: j.objs, objdel: refs(j.objdel), objghost: refs(j.objghost), objsolid: refs(j.objsolid), objdoor: j.objdoor, objveh: j.objveh, objdance: j.objdance, objlight: j.objlight, objkeep: [...OBJ_KEEP] });
    for (const r of cles(j.objs)) if (!IMP_NODES.has(r)) note(r, 'pos'); for (const r of refs(j.objdel)) note(r, 'del'); for (const r of [...refs(j.objghost), ...refs(j.objsolid)]) note(r, 'force'); for (const [k, g] of [['objdoor', 'door'], ['objveh', 'veh'], ['objdance', 'dance'], ['objlight', 'light']]) for (const r of cles(j[k])) note(r, g);
    for (const r of cles(j.objs)) try { regridRef(r); } catch (e) {} markEdited(); dirty = true;
    const abs = TL.on ? [] : [...R].filter(r => (r[0] === '@' ? !sonZone(r) : r.startsWith('lum:') ? !lumDe(r).length : !objFind(r)));   // en tuiles, un objet peut attendre sa tuile
    return { n: R.size - abs.length, absents: abs.map(r => versNom(r, null)), rate };
  }
  // 1.17.12 : les objets importes par ce visiteur (ou rendus par sa sauvegarde), devant lui et en main d'un seul bloc : leurs places entre eux ne changent pas
  function importsIci(surPlace) {
    mienLire(); if (!walking || !model || zoneEditor || DRIVE.on) return { error: 'nowalk' }; if (!editOK()) return { error: 'noedit' }; if (CARRY.node) carryDrop(false); if (ZED.on) zedMode(false);
    const N = [...IMP_NODES].filter(([r, n]) => MIEN.has(r) && MIEN.get(r).has('imp') && !DELETED.has(r) && !OBJ_HELD.has(r) && n.parent && n.visible).map(e => e[1]); if (!N.length) return { error: 'none' };
    const b = new THREE.Box3(), q = new THREE.Box3(); for (const n of N) { n.updateWorldMatrix(true, true); b.union(q.setFromObject(n)); } if (b.isEmpty()) return { error: 'none' };
    if (!carryTake(N[0], false, N.length > 1 ? N : undefined)) return { error: 'none' };
    if (surPlace === true) return { n: N.length };
    const c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3()), d = Math.max(2, Math.hypot(s.x, s.z) / 2 + 2);
    moveBy(W.pos.x - Math.sin(W.yaw) * d - c.x, W.pos.y - b.min.y, W.pos.z - Math.cos(W.yaw) * d - c.z); return { n: N.length };
  }
  function modsKeep(ref, on) {
    if (!isCreator162() || typeof ref !== 'string' || !ref) return false;
    if (on) OBJ_KEEP.add(ref); else OBJ_KEEP.delete(ref);
    crSync(); if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objkeep', ref, keep: on }));
    modsChanged(); return true;
  }
  function modsKeepAll(on) {   // 1.15.266 : Tout garder / Ne rien garder : un seul redessin de la liste
    if (!isCreator162()) return false;
    crSync();
    for (const o of modsList()) {
      if (!!o.keep === !!on) continue;
      if (on) OBJ_KEEP.add(o.ref); else OBJ_KEEP.delete(o.ref);
      if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objkeep', ref: o.ref, keep: !!on }));
    }
    modsChanged(); return true;
  }
  function objDelSend(ref, del) { mien(ref, 'del'); if (ref && P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objdel', ref, del })); }
  // GLB importe : le createur l'envoie au serveur en morceaux, les autres le demandent et l'importent a la place gardee par le serveur
  // 1.15.265 : cle du salon saisie (ou effacee) apres l'arrivee : le serveur en est prevenu. Avant, il ne le savait que par le hello : la page montrait
  // « Modifies (n) » mais rien n'etait garde avant un rechargement
  function crSync() {
    if (!(P.ws && P.ws.readyState === 1 && P.id)) return;
    const c = isCreator162(); if (c === P.cr) return;
    P.cr = c; P.ws.send(JSON.stringify({ t: 'creator', creator: c, noEdit: cfg.noEdit === true, noDrive: cfg.noDrive === true, noImport: cfg.noImport === true }));
  }
  const IMP_CHUNK = 40000;
  function impSend(ref, name, ab, fin) {   // fin (1.16.94) : appelee quand tout est parti (vrai), ou si la connexion se coupe (faux)
    const fini = ok => { if (fin) fin(ok); };
    if (!P.ws || P.ws.readyState !== 1 || !P.id || !ab || !ab.byteLength) { fini(false); return; }
    crSync();
    const u8 = new Uint8Array(ab), n = Math.max(1, Math.ceil(u8.length / IMP_CHUNK));
    let i = 0;
    const next = () => {
      if (!P.ws || P.ws.readyState !== 1) { fini(false); return; }
      if (P.ws.bufferedAmount > 400000) { setTimeout(next, 100); return; }
      let bin = ''; const part = u8.subarray(i * IMP_CHUNK, (i + 1) * IMP_CHUNK);
      for (let k = 0; k < part.length; k += 8192) bin += String.fromCharCode.apply(null, part.subarray(k, k + 8192));
      P.ws.send(JSON.stringify({ t: 'impup', ref, name: String(name || '').slice(0, 60), size: u8.length, i, n, d: btoa(bin) }));
      if (++i < n) setTimeout(next, 0); else fini(true);
    };
    next();
  }
  function impWant(ref, name) {
    if (typeof ref !== 'string' || !ref || IMP_NODES.has(ref) || IMP_WANT.has(ref)) return;
    IMP_WANT.set(ref, { name: String(name || 'import'), parts: [], n: 0, t: performance.now() });
    if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'impget', ref }));
  }
  function impRecv(m) {
    const w = m && IMP_WANT.get(m.ref);
    if (!w || w.done || !Number.isInteger(m.i) || !Number.isInteger(m.n) || typeof m.d !== 'string' || m.n < 1 || m.n > 2000) return;
    if (m.i === 0) { w.parts = []; w.n = m.n; }
    if (m.n !== w.n || m.i !== w.parts.length) return;
    try { const bin = atob(m.d), u = new Uint8Array(bin.length); for (let k = 0; k < bin.length; k++) u[k] = bin.charCodeAt(k); w.parts.push(u); } catch (e) { IMP_WANT.delete(m.ref); return; }
    if (w.parts.length < w.n) return;
    const ref = m.ref; IMP_WANT.delete(ref);
    const file = new File(w.parts, w.name + '.glb', { type: 'model/gltf-binary' });
    const nm = w.name;
    const gen = VG.n; importGLBFromFile(file, { remoteRef: ref }).then(r => { if (gen !== VG.n) { if (r && r.node) impOte(ref, r.node); if (VG.imp.has(ref)) { IMP_WANT.delete(ref); impWant(ref, nm); } return; }   // 1.16.94 : version changee pendant la lecture
      if (r && r.ok) { IMP_WANT.set(ref, { done: true }); for (const d of [0, 1500, 5000]) setTimeout(() => { try { regridRef(ref); } catch (e) {} }, d); /* 1.15.253 : collisions refaites apres l'arrivee de l'import (effacer puis restaurer le faisait a la main) */ } else { IMP_WANT.delete(ref); const t0 = performance.now(); objLater('i:' + ref, () => { if (performance.now() - t0 < 1500) return false; impWant(ref, nm); return true; }); } });   // 1.15.252 : le serveur ignore une demande a moins de 0,3 s de la precedente   // echec (modele pas pret) : une nouvelle demande dans une seconde
  }
  function presenceTick(dt, now) {
    blinkTick(now);
    vTick(dt, now);
    markTick(dt);
    if (P.peers.size) {
      const a = 1 - Math.exp(-dt * 10);
      for (const q of P.peers.values()) {
        if (q.bubble && now > q.bubbleUntil) removeBubble(q);
        if (!q.g.visible) continue;
        q.g.position.x += (q.tx - q.g.position.x) * a; q.g.position.y += (q.ty - q.g.position.y) * a; q.g.position.z += (q.tz - q.g.position.z) * a;
        const d = Math.atan2(Math.sin(q.tyaw - q.g.rotation.y), Math.cos(q.tyaw - q.g.rotation.y));
        q.g.rotation.y += d * a;
        if (avatarGait(q.g)) dirty = true;   // 1.14.34 : marche animee tant que le visiteur bouge
        const dist = camera.position.distanceTo(q.g.position), k = Math.max(1, dist / 28);
        const lab = q.g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse), bc = q.g.userData.beacon;
        if (lab && !q.blink) lab.visible = nomVu();   // 1.16.81
        if (q.blink) { if (lab) lab.visible = BL.vis && nomVu(); if (q.bubble) q.bubble.visible = BL.vis; }   // v37 : étiquette du nom et bulle clignotent ensemble
        const ks = Math.max(1, dist / 45), ly = avNom(q.g) + 0.55 * (k - 1);
        if (lab) { lab.scale.set(1.6 * k, 0.4 * k, 1); lab.position.y = ly; }
        // pile de bas en haut : nom, bulle (si elle existe), losange, avec une marge entre chacun ; tailles réelles des sprites (scale.y)
        let top = ly + 0.2 * k;                                        // haut du nom
        if (q.bubble) {
          const u = q.bubble.userData; q.bubble.scale.set(u.w * k, u.h * k, 1);
          q.bubble.position.y = top + 0.1 * k + q.bubble.scale.y / 2; top = q.bubble.position.y + q.bubble.scale.y / 2;
        }
        if (bc) {
          bc.scale.setScalar(ks);
          const want = top + 0.5 * ks;                                  // sans bulle : ly + 0,2 k + 0,5 ks, comme avant
          bc.position.y = q.bcY === undefined ? want : q.bcY + (want - q.bcY) * (1 - Math.exp(-dt * 12));   // glisse à l'apparition / disparition de la bulle
          q.bcY = bc.position.y; bc.rotation.y += dt * 1.2;
        }
      }
      dirty = true;
    }
    if (now - (P.crT || 0) > 500) { P.crT = now; crSync(); avatarPousse().catch(e => console.log('[avatar] envoi', e)); avatarsTick(now); }
    if (walking && P.ws && P.ws.readyState === 1 && P.id && now - P.last > 90) {
      const D = DRIVE.on && DRIVE.sp ? DRIVE : null, q = D ? D.sp : W.pos, cur = [r2(q.x), r2(q.y), r2(q.z), r2(D || W.seat ? ajYaw() : W.yaw), D || W.seat ? (AJ.l ? 2 : 1) : 0, ...(D || W.seat ? ajInc().map(r2) : [0, 0]), W.fly && !D && !W.seat ? 1 : 0], s = P.sent;   // 1.16.30 : au volant : assis
      if (now - P.last > 1000 || cur.some((v, i) => Math.abs(v - s[i]) > 0.004)) {
        P.last = now; P.sent = cur;
        P.ws.send(JSON.stringify({ t: 'pos', p: cur.slice(0, 3), yaw: cur[3], sit: cur[4] > 0 || undefined, lie: cur[4] === 2 || undefined, inc: cur[5] || cur[6] ? cur.slice(5, 7) : undefined, fly: cur[7] ? true : undefined }));
      }
    }
    objSend(now);
    objTodoTick(now);
  }

  // ---- zones : panneaux, portails, liens, commandes
  const zoneGroup = new THREE.Group(); scene.add(zoneGroup);
  let selId = null;
  let zones = [], zoneHit = [], zoneAll = [], zoneInside = new Set(), nearZone = null, zoneEditor = false, selBox = null, onZone = null, onNear = null;
  let castCur = null, castGain = 0, onCast = null, onRadio = null, castTipIdx = null, radioWant = '', liveWant = '[]', liveSent = '[]', liveAt = -1e9, liveTm = 0;   // radioWant : flux dont la page veut le titre (redemandé à la reconnexion)   // 1.10.32 : zone radio (type cast) la plus proche a portee et son gain (1 au centre, 0 au bord) ; onCast(zone|null, gain) a chaque changement
  let castM = -1, audM = -1, castO = false, audO = false;   // 1.11.18 : castO / audO : la zone est hors de portee (affichee seulement, jusqu'a 2 fois la portee)   // 1.11.17 : distance entiere (m) deja transmise a la page pour la radio et pour la musique
  // 1.13.21 : les flux de la zone radio ou je me trouve (a portee, que je l'ecoute ou non) sont dits au serveur, qui coupe mon micro quand un DJ est en direct sur l'un d'eux (--live) ;
  // au plus un message par 1,5 s (la derniere valeur voulue est envoyee a l'echeance), le serveur ignore ce qui arrive moins d'une seconde apres le precedent
  function liveSend() {
    if (liveWant === liveSent || !(P.ws && P.ws.readyState === 1 && P.id)) return;
    const wait = liveAt + 1500 - performance.now();
    if (wait > 0) { clearTimeout(liveTm); liveTm = setTimeout(liveSend, wait); return; }
    liveSent = liveWant; liveAt = performance.now(); P.ws.send(JSON.stringify({ t: 'live', urls: JSON.parse(liveWant) }));
  }
  function liveSet() {
    const z = castCur && !castO ? castCur : null, u = [];
    if (z && Array.isArray(z.streams)) for (const s of z.streams) { const a = String(Array.isArray(s) ? s[1] : s || '').slice(0, 600); if (a && u.length < 8) u.push(a); }
    liveWant = JSON.stringify(u); liveSend();
  }
  function castReset() { const was = castCur; castCur = null; castGain = 0; castM = -1; castO = false; if (was && onCast) onCast(null, 0, 0, false); liveSet(); }
  let audCur = null, audGain = 0, onAudio = null;   // 1.11.4 : zone audio (type audio) la plus proche a portee et son gain, comme la radio ; onAudio(zone|null, gain) a chaque changement
  // 1.15.234 : sons d'ambiance (zones audio ambient) : les AMB_MAX plus proches a portee jouent ensemble, a part (onAmbient([{ z, d, g }])) ; elles n'entrent pas dans le choix de la musique
  const AMB_MAX = 3; let ambSig = '', onAmbient = null;
  function audioReset() { const was = audCur; audCur = null; audGain = 0; audM = -1; audO = false; if (was && onAudio) onAudio(null, 0, 0, false); if (ambSig && onAmbient) onAmbient([]); ambSig = ''; }
  const imgH = new Map();   // 1.12.35 : hauteur reelle de chaque tableau (m), connue au chargement de l'image ; sert a boardReach
  // 1.12.35 : un tableau se touche si les pieds sont entre 4 m sous son bord bas et 0,5 m au-dessus de son bord haut (avant : 3,5 m autour de son centre ; un tableau accroche haut etait intouchable)
  const boardReach = (z, dy) => { const hh = imgH.get(z.id) || (z.h > 0 ? z.h : z.w * 0.75); return dy >= -hh / 2 - 4 && dy <= hh / 2 + 0.5; };
  const imgGone = new Set();   // ids des tableaux dont l'image est introuvable (page exportee) : ni cliquables ni zone proche
  let zoneNums = false;   // reperage des zones image : un gros numero devant chacune (jamais memorise ; voir setZoneNumbers)
  // zones liées à un élément du modèle (champ mesh = nom exact) : id de zone -> { meshes, box } ; mesh 3D -> zone
  const zoneLink = new Map(), meshZone = new Map();
  const zoneOf = o => o.userData.zone || meshZone.get(o) || null;
  // boîte englobante (monde) de ces meshes, matrices à jour depuis la racine (modèle recentré, décalé ou mis à l'échelle) ; null si vide
  function boxOfMeshes(meshes) {
    if (model) model.updateMatrixWorld(true);
    const b = new THREE.Box3();
    for (const m of meshes) b.expandByObject(m);
    return b.isEmpty() || !Number.isFinite(b.min.x + b.max.x + b.min.y + b.max.y + b.min.z + b.max.z) ? null : b;
  }
  function findMeshes(ref) {
    const out = new Set();
    // mode tuiles : nœuds des tuiles chargées dont extras.ref est exactement la référence (calculée par glb2tiles sur le GLB entier)
    const objs = TL.on ? (TL.refIndex.get(ref) || []) : resolveMeshRef(model, ref);
    for (const o of objs) o.traverse(c => { if (c.isMesh) out.add(c); });
    return [...out];
  }
  // boîte (monde) de l'élément : en mode tuiles, celle de l'objet ENTIER (extras.box, même si une partie seulement est chargée), sinon celle des morceaux
  function refBox(ref, meshes) {
    if (TL.on && TL.root) {
      for (const o of TL.refIndex.get(ref) || []) {
        const b = o.userData.box;
        if (!Array.isArray(b) || b.length !== 6 || !b.every(Number.isFinite)) continue;
        TL.root.updateMatrixWorld(true);
        const box = new THREE.Box3(), v = new THREE.Vector3();
        for (let k = 0; k < 8; k++) box.expandByPoint(v.set(k & 1 ? b[3] : b[0], k & 2 ? b[4] : b[1], k & 4 ? b[5] : b[2]).applyMatrix4(TL.root.matrixWorld));
        return box;
      }
    }
    return boxOfMeshes(meshes);
  }
  function resolveLinks() {
    zoneLink.clear();
    for (const z of zones) {
      if (!z.mesh || z.type === 'spawn') continue;
      const meshes = findMeshes(z.mesh);
      if (!meshes.length) { if (!TL.on) console.warn(tr('core.zone.nomesh', z.id, z.mesh)); continue; }
      const box = refBox(z.mesh, meshes);
      if (!box) { console.warn(tr('core.zone.nogeom', z.id, z.mesh)); continue; }
      zoneLink.set(z.id, { meshes, box });
    }
    TL.linkSig = linkSignature();
  }
  // contour d'un élément (noir + blanc décalé, lisible sur tout fond)
  function outlineOf(box) {
    const g = new THREE.Group();
    for (const [b, c] of [[box.clone(), 0x000000], [box.clone().expandByScalar(0.05), 0xffffff]]) {
      const h = new THREE.Box3Helper(b, c); h.material.depthTest = false; h.material.transparent = true; h.material.fog = false; h.renderOrder = 999; overTop(h); g.add(h);
    }
    return g;
  }
  const hoverG = new THREE.Group(); hoverG.visible = false; scene.add(hoverG);
  let hoverZone = null, hoverT = 0;
  // page exportée : marqueur discret au sol (id de zone -> matériaux), infobulle au survol
  const MARK_OP = 0.4, markerMat = new Map();
  let tipEl = null;
  // 1.13.2 : 2e ligne de la bulle d'une radio : le nom du flux choisi (celui qui joue si c'est la radio ecoutee, sinon le premier), a defaut son adresse
  function castTipSub(z) {
    const s = z.streams || [];
    if (!s.length) return '';
    const i = castTipIdx ? castTipIdx(z) : 0, st = s[i] || s[0];
    return st[0] || st[1];
  }
  // 1.13.5 : nom d'une zone dans la langue de la page (labs.fr / labs.en), sinon label ; '' si aucun des deux
  function zlabel(z) { return (z && z.labs && z.labs[LANG]) || (z && z.label) || ''; }
  // 1.13.5 : 2e ligne de la bulle d'un lien : le titre de la page (linkTitle) s'il existe, sinon « youtube.com » pour un lien YouTube (pas l'adresse entiere), sinon l'adresse
  const YT_RX = /^https?:\/\/(?:www\.|m\.|music\.)?(?:youtube\.com|youtube-nocookie\.com|youtu\.be)\//i;
  function linkSub(z, u) { return z.ltitle || (YT_RX.test(String(u || '')) ? 'youtube.com' : (u || '')); }
  function zoneTipText(z) {
    const name = zlabel(z) || z.id;
    if (z.type === 'url') return [name, linkSub(z, z.target)];
    if (z.type === 'cast') return [name, castTipSub(z)];
    if (sonAmb(z)) return [name, sonFeu(z) ? tr('core.tip.son.fire') : sonCoupe(z) ? tr('core.tip.son.on') : tr('core.tip.son.off')];   // 1.16.44
    if (z.type === 'audio') return [name, z.folder || ''];
    if (z.type === 'image') return [name, linkSub(z, z.link)];
    if (z.type === 'video') return [name, (z.folder || (z.tracks && z.tracks.length > 1) ? tr('core.tip.video.list') : tr('core.tip.video'))];
    if (z.type === 'ha') return [name, tr('core.tip.cmd', name)];
    return [name, tr('core.tip.region', (String(z.target || '').trim() || tr('core.tip.thisregion')) + (z.spawn ? ' #' + z.spawn : ''))];
  }
  function tipShow(z, cx, cy) {
    if (!z) { if (tipEl) tipEl.hidden = true; return; }
    if (!tipEl) {
      tipEl = document.createElement('div'); tipEl.id = 'zoneTip';
      tipEl.style.cssText = 'position:fixed;left:0;top:0;z-index:40;pointer-events:none;max-width:min(420px,90vw);overflow-wrap:anywhere;font:12px/1.4 ui-monospace,Consolas,monospace;background:#000;color:#fff;border:1px solid #fff;border-radius:6px;padding:5px 9px';
      document.body.appendChild(tipEl);
    }
    const [t, sub] = zoneTipText(z);
    const ds = tipObj ? ' · ' + tr('core.tip.dist', coneDist(tipObj)) : '';   // v37 : distance au visiteur, mise à jour à chaque mouvement
    const key = z.id + '|' + sub + '|' + ds;
    if (tipEl.dataset.zone !== key) {
      tipEl.dataset.zone = key; tipEl.textContent = '';
      const b = document.createElement('b'); b.textContent = sub ? t : t + ds; tipEl.appendChild(b);
      if (sub) { tipEl.appendChild(document.createElement('br')); tipEl.appendChild(document.createTextNode(sub + ds)); }
    }
    tipEl.hidden = false;
    const w = tipEl.offsetWidth, h = tipEl.offsetHeight;
    tipEl.style.left = Math.max(4, Math.min(innerWidth - w - 4, cx + 14)) + 'px';
    tipEl.style.top = Math.max(4, Math.min(innerHeight - h - 4, cy + 18)) + 'px';
  }
  const ZONE_TYPES = ['url', 'ha', 'portal', 'spawn', 'image', 'cast', 'audio', 'video', 'model', 'light'];   // audio (1.11.4) : fichiers son d'un dossier joues en boucle a portee ; cast (1.10.32) : radio, flux Icecast / SHOUTcast joue en promenade a portee, volume selon la distance
  const slug = s => String(s || '').toLowerCase().replace(/[^a-z0-9_-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);
  function vidEnter(z) { return z.type === 'video' && (z.act === 'portal' || z.act === 'ha'); }   // 1.12.42 : ecran video qui porte un portail ou une commande : se declenche en s'approchant
  function actR(z) { return z.type === 'video' ? (z.aradius || 2) : z.radius; }   // rayon de declenchement : actionRadius pour un ecran video (radius = portee de lecture), radius pour les autres
  function zoneEntrant(z) { return z.type === 'portal' || z.type === 'url' || (z.type === 'image' && !!z.link) || vidEnter(z); }   // zones qui se declenchent aussi en marchant dedans (trigger enter ou both) : portail et lien (hop:// compris)
  // 1.11.4 : nom d'une piste : fichier relatif (sans « .. »), chemin /… ou adresse http(s) ; '' si autre chose (javascript:, data:, ...)
  function audioName(s) {
    if (typeof s !== 'string') return '';
    s = s.replace(/[\u0000-\u001f]/g, '').replace(/\\/g, '/').trim().slice(0, 300);
    if (!s || s.split('/').includes('..')) return '';
    return /^[a-z][a-z0-9+.\-]*:/i.test(s) && !/^https?:/i.test(s) ? '' : s;
  }
  // 1.12.35 : format unifie des zones (fichiers JSON) : plus de type ni de target. Ce qu'on voit (image, video, mesh ; sinon anneau, ou panneau avec shape board)
  // + ce qui se passe (link, portal, ha, radio, music) ; arrival : point d'arrivee. zoneIn : zone du fichier -> zone interne (celle de cleanZone, ex-format a type)
  // et messages [code, id, a, b] ; zoneOut : zone interne -> zone du fichier (cles utiles seulement). Miroir exact de zone_in / zone_out (gen_tpl.py).
  // L'ancien format (cle type ou target) reste lu tel quel : c'est le format interne.
  const ZONE_KEYS = ['id', 'label', 'x', 'y', 'z', 'yaw', 'radius', 'trigger', 'showName', 'private', 'cone', 'shape', 'w', 'h', 'image', 'video', 'videoFolder', 'tracks', 'sound', 'mesh',
    'link', 'frame', 'portal', 'spawn', 'ha', 'confirm', 'radio', 'music', 'poster', 'posterLink', 'posterFrame', 'arrival', 'pos', 'model', 'scale', 'pitch', 'roll', 'solid', 'actionRadius', 'labels', 'linkTitle', 'imageFolder', 'every', 'fade', 'shuffle', 'gap', 'when', 'oar', 'ambient', 'removed', 'sync', 'live', 'light', 'color', 'intensity', 'range', 'angle', 'aim', 'sweep', 'speed', 'loop', 'group'];
  const ZONE_VIS = ['image', 'video', 'mesh', 'model', 'light'], ZONE_ACT = ['link', 'portal', 'ha', 'radio', 'music'];
  function zoneLegacy(z) { return !!z && typeof z === 'object' && ('type' in z || 'target' in z); }
  function zoneIn(z) {
    const id = String(z.id == null ? '' : z.id), msgs = [];
    const on = k => z[k] !== undefined && z[k] !== null && z[k] !== false;
    const set = k => on(k) && z[k] !== '';
    const str = v => typeof v === 'string' ? v : '';
    for (const k of Object.keys(z)) if (!ZONE_KEYS.includes(k)) msgs.push(['unknown', id, k]);
    let px = z.x, py = z.y, pz = z.z;
    if (z.pos !== undefined && z.pos !== null) {   // 1.12.38 : pos [x, y, z] = x, y, z (meme ecriture que target de config.json) ; pos l'emporte
      if (Array.isArray(z.pos) && z.pos.length === 3 && z.pos.every(n => typeof n === 'number' && isFinite(n))) {
        if (z.x !== undefined || z.y !== undefined || z.z !== undefined) msgs.push(['posboth', id]);
        [px, py, pz] = z.pos;
      } else msgs.push(['posbad', id]);
    }
    const o = { id: z.id, label: z.label, x: px, y: py, z: pz, yaw: z.yaw, private: z.private };
    if (z.oar !== undefined && z.oar !== null) o.oar = z.oar;   // 1.15.231 : position dans le repere du GLB brut (zone posee par la conversion d'un OAR), voir zonesOarPlace
    if (z.labels !== undefined && z.labels !== null) o.labs = z.labels;   // 1.13.5 : labels { fr, en } = nom de la zone selon la langue de la page (cle interne labs : labels est deja la liste des noms de flux de l'ancienne radio)
    if (on('arrival')) {
      for (const k of ZONE_KEYS) if (!['id', 'label', 'labels', 'x', 'y', 'z', 'pos', 'yaw', 'private', 'arrival'].includes(k) && set(k)) msgs.push(['ignored', id, k]);
      o.type = 'spawn'; return { z: o, msgs };
    }
    const vis = ZONE_VIS.filter(on), act = ZONE_ACT.filter(on);
    if (vis.length > 1) msgs.push(['visuals', id, vis[0], vis.slice(1).join(', ')]);
    if (act.length > 1) msgs.push(['actions', id, act[0], act.slice(1).join(', ')]);
    const v = vis[0] || '', a = act[0] || '';
    if ((v === 'video' || v === 'mesh') && (a === 'radio' || a === 'music')) { msgs.push(['combo', id, v, a]); return { z: null, msgs }; }   // 1.12.36 : un tableau va avec toutes les actions
    if (v === 'light' && a) { msgs.push(['combo', id, v, a]); return { z: null, msgs }; }   // 1.15.8 : un projecteur ne porte aucune action
    if (!a && v !== 'image' && v !== 'video' && v !== 'model' && v !== 'light') { msgs.push(['empty', id]); return { z: null, msgs }; }
    const sound = a === 'radio' || a === 'music', wh = v === 'image' || v === 'video' || (!v && z.shape === 'board'), deco = (v === 'model' || v === 'light') && !a;   // 1.12.39 : model seul = decor (ni rayon, ni repere, ni nom) ; 1.15.8 : un projecteur (light) aussi
    const sl = v === 'image' && (!a || a === 'link');   // 1.13.42 : diaporama (imageFolder, tracks, every, fade, shuffle)
    const ok = { imageFolder: sl, every: sl, fade: sl, shuffle: sl || a === 'music', gap: a === 'music', when: a === 'music', ambient: a === 'music', removed: sound, radius: !deco, showName: !deco, cone: v !== 'image' && v !== 'video' && !deco, trigger: (a === 'link' || a === 'portal') && v !== 'video', shape: !v, w: wh, h: wh, scale: v === 'model', pitch: v === 'model', roll: v === 'model', solid: v === 'model',
      color: v === 'light', intensity: v === 'light', range: v === 'light', angle: v === 'light', aim: v === 'light', sweep: v === 'light', speed: v === 'light', loop: v === 'light', group: v === 'light',
      videoFolder: v === 'video', sound: v === 'video', tracks: v === 'video' || a === 'music' || sl, frame: a === 'link', spawn: a === 'portal', confirm: a === 'ha', poster: sound, posterLink: sound, posterFrame: sound, sync: a === 'music' || v === 'video', live: a === 'music', actionRadius: v === 'video' && (a === 'portal' || a === 'ha'), linkTitle: a === 'link' };
    for (const k of Object.keys(ok)) if (!ok[k] && set(k)) msgs.push(['ignored', id, k]);
    let t;
    if (v === 'image' && (!a || a === 'link')) { t = 'image'; o.target = str(z.image); o.folder = z.imageFolder; o.every = z.every; o.fade = z.fade; o.shuffle = z.shuffle; if (a === 'link') { o.link = str(z.link); o.frame = z.frame; } }
    else if (v === 'video') {
      t = 'video'; o.target = str(z.video); o.folder = z.videoFolder; o.sound = z.sound; o.sync = z.sync;   // 1.15.44 : ecran synchronise (sync true / "first" / "dj")
      if (a) {   // 1.12.42 : un ecran video avec un lien (titre de la barre), un portail ou une commande (a l'approche)
        o.act = a === 'link' ? 'url' : a; o.atarget = str(z[a]);
        if (a === 'link') o.frame = z.frame; else if (a === 'portal') o.spawn = z.spawn; else o.confirm = z.confirm;
        if (a !== 'link') o.aradius = z.actionRadius;
      }
    }
    else if (deco) t = v === 'model' ? 'model' : 'light';
    else if (a === 'link') { t = 'url'; o.target = str(z.link); o.frame = z.frame; }
    else if (a === 'portal') { t = 'portal'; o.target = str(z.portal); o.spawn = z.spawn; }
    else if (a === 'ha') { t = 'ha'; o.target = str(z.ha); o.confirm = z.confirm; }
    else if (a === 'radio') { t = 'cast'; o.streams = Array.isArray(z.radio) ? z.radio : [z.radio]; }
    else { t = 'audio'; o.folder = str(z.music); }
    if (ok.tracks) o.tracks = z.tracks;
    if (a === 'music') { o.sync = z.sync; o.live = z.live; o.shuffle = z.shuffle; o.gap = z.gap; o.when = z.when; o.ambient = z.ambient; }   // 1.14.14 : playlist commune (sync) et dossier du live du DJ (live) ; 1.15.229 : au hasard (shuffle), silence entre deux pistes (gap), jour ou nuit (when)
    if (sound) { o.poster = z.poster; o.link = z.posterLink; o.pframe = z.posterFrame; o.removed = z.removed; }
    if (v === 'mesh') o.mesh = z.mesh;
    if (a === 'link' && str(z.linkTitle)) o.ltitle = z.linkTitle;   // 1.13.5 : titre de la page du lien (ex. d'une video YouTube), montre dans la bulle a la place de l'adresse
    if (v === 'model') { o.mdl = str(z.model); o.mscale = z.scale; o.pitch = z.pitch; o.roll = z.roll; o.solid = z.solid; }   // 1.12.39 : fichier .glb pose a part (decor ou porteur d'une action)
    if (v === 'light') { o.lcol = z.color; o.lint = z.intensity; o.lrng = z.range; o.lang = z.angle; o.laim = z.aim; o.lswp = z.sweep; o.lspd = z.speed; o.lloop = z.loop; o.lgrp = z.group; }   // 1.15.8 : projecteur : couleur, intensite, portee (m), demi-angle du cone (degres), point vise
    if (v === 'image' && t !== 'image') o.pic = str(z.image);   // 1.12.36 : tableau-portail, tableau-commande, tableau qui joue une radio ou une musique : l'image est dans pic
    for (const k of ['radius', 'trigger', 'showName', 'cone', 'shape', 'w', 'h']) if (ok[k]) o[k] = z[k];
    if (ok.cone) o.cone = z.cone === true;   // 1.12.41 : format unifie : sans la cle cone, pas de cone (faux par defaut pour tout)
    o.type = t;
    return { z: o, msgs };
  }
  // cone d'une zone de l'ancien format qui n'a pas la cle cone (comportement d'avant, voir coneFor) : zoneOut l'ecrit tel quel pour que le fichier garde le meme aspect
  const coneAuto = o => o.type === 'portal' || o.type === 'cast' || o.type === 'audio' || (o.trigger !== 'click' && o.type !== 'image' && o.type !== 'video');
  function zoneOut(o) {
    const t = o.type, r = { id: o.id };
    if (o.label) r.label = o.label;
    if (o.labs && Object.keys(o.labs).length) r.labels = o.labs;
    r.x = o.x; r.y = o.y; r.z = o.z;
    if (o.oar && (!o.oarAt || (o.oarAt[0] === o.x && o.oarAt[1] === o.y && o.oarAt[2] === o.z))) r.oar = o.oar;   // 1.15.231 : gardee tant que la zone n'a pas ete deplacee
    if (o.yaw) r.yaw = o.yaw;
    if (t === 'spawn') { r.arrival = true; if (o.private) r.private = true; return r; }
    const rng = t === 'cast' || t === 'audio' || t === 'video';
    if (t !== 'model' && t !== 'light' && o.radius !== (rng ? 20 : 2)) r.radius = o.radius;
    if ((t === 'url' || t === 'portal' || (t === 'image' && o.link)) && o.trigger && o.trigger !== 'click') r.trigger = o.trigger;
    let w0 = 2.4, h0 = 1.2, wh = false;
    if (t === 'image') { r.image = o.target; if (o.folder) r.imageFolder = o.folder; if (o.tracks) r.tracks = o.tracks; if (o.every !== undefined && o.every !== 8) r.every = o.every; if (o.fade !== undefined && o.fade !== 1) r.fade = o.fade; if (o.shuffle) r.shuffle = true; w0 = 1.2; h0 = 0; wh = true; }
    else if (t === 'video') { r.video = o.target; if (o.folder) r.videoFolder = o.folder; if (o.tracks) r.tracks = o.tracks; if (o.sound) r.sound = true; if (o.sync) r.sync = o.sync === 'dj' ? 'dj' : true; h0 = 0; wh = true; }
    else if (o.pic) { r.image = o.pic; w0 = 1.2; h0 = 0; wh = true; }   // 1.12.36
    else if (t === 'light') {   // 1.15.8 : projecteur (cles ecrites seulement si elles different des valeurs par defaut)
      r.light = true; if (o.lcol && o.lcol !== '#ffffff') r.color = o.lcol; if (o.lint !== undefined && o.lint !== 1) r.intensity = o.lint; if (o.lrng !== undefined && o.lrng !== 20) r.range = o.lrng; if (o.lang !== undefined && o.lang !== 35) r.angle = o.lang; if (o.laim) r.aim = o.laim; if (o.lswp) { r.sweep = o.lswp; if (o.lspd !== undefined && o.lspd !== 2) r.speed = o.lspd; if (o.lloop === 'cycle') r.loop = 'cycle'; } if (o.lgrp) r.group = o.lgrp;   // 1.15.70 : groupe de projecteurs
    }
    else if (t === 'model' || o.mdl) { r.model = o.mdl || ''; if (o.mscale !== undefined && o.mscale !== 1) r.scale = o.mscale; if (o.pitch) r.pitch = o.pitch; if (o.roll) r.roll = o.roll; if (o.solid) r.solid = true; }   // 1.12.39
    else if (o.mesh) r.mesh = o.mesh;
    else if (o.shape === 'board') { r.shape = 'board'; wh = true; }
    if (wh) { if (o.w !== w0) r.w = o.w; if (o.h !== h0) r.h = o.h; }
    if (t === 'video' && o.act) {   // 1.12.42
      if (o.act === 'url') { r.link = o.atarget; if (o.frame) r.frame = true; }
      else if (o.act === 'portal') { r.portal = o.atarget; if (o.spawn) r.spawn = o.spawn; }
      else { r.ha = o.atarget; if (o.confirm) r.confirm = true; }
      if (o.act !== 'url' && o.aradius !== undefined && o.aradius !== 2) r.actionRadius = o.aradius;
    }
    if (t === 'url' || (t === 'image' && o.link)) { r.link = t === 'url' ? o.target : o.link; if (o.frame) r.frame = true; }
    else if (t === 'portal') { r.portal = o.target; if (o.spawn) r.spawn = o.spawn; }
    else if (t === 'ha') { r.ha = o.target; if (o.confirm) r.confirm = true; }
    else if (t === 'cast') r.radio = o.streams || [];
    else if (t === 'audio') { r.music = o.folder || ''; if (o.tracks) r.tracks = o.tracks; if (o.sync) r.sync = o.sync === 'dj' ? 'dj' : true; if (o.live) r.live = o.live === true ? true : o.live; if (o.shuffle) r.shuffle = true; if (o.gap) r.gap = o.gap; if (o.when) r.when = o.when; if (o.ambient) r.ambient = true; }   // 1.15.229 : shuffle, gap, when
    if ((t === 'url' || t === 'video' || (t === 'image' && o.link)) && o.ltitle) r.linkTitle = o.ltitle;
    if (t === 'cast' || t === 'audio') { if (o.removed) r.removed = true; if (o.poster) r.poster = o.poster; if (o.link) r.posterLink = o.link; if (o.pframe) r.posterFrame = true; }   // 1.13.46 : posterFrame : le lien de la pochette s'ouvre dans la fenetre flottante
    if (t !== 'model' && t !== 'light' && (o.cone === true || (typeof o.cone !== 'boolean' && coneAuto(o)))) r.cone = true;   // 1.12.41 : ecrit seulement quand il est vrai (faux = defaut)
    if (o.showName && t !== 'model' && t !== 'light') r.showName = true;
    if (o.private) r.private = true;
    return r;
  }
  function cleanLabs(v) {   // 1.13.5 : { fr: '...', en: '...' } (60 caracteres au plus) ; les autres langues sont ignorees ; null s'il n'y a rien
    if (!v || typeof v !== 'object' || Array.isArray(v)) return null;
    const r = {};
    for (const k of ['fr', 'en']) { const s = typeof v[k] === 'string' ? v[k].replace(/[\u0000-\u001f]/g, '').trim().slice(0, 60) : ''; if (s) r[k] = s; }
    return Object.keys(r).length ? r : null;
  }
  function cleanZone(z, i) {
    const num = (v, d, lo, hi) => { v = Number(v); return Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d; };
    const type = ZONE_TYPES.includes(z.type) ? z.type : 'portal';
    const img = type === 'image';   // image : tableau plaque sur un mur ; h = 0 : hauteur d'apres le rapport de l'image
    const vid = type === 'video', rng = type === 'cast' || type === 'audio' || vid;
    const act = vid && ['url', 'portal', 'ha'].includes(z.act) ? z.act : '';   // 1.12.42 : action d'un ecran video (act, atarget, aradius : portail et commande se declenchent a moins de aradius m)
    const pic = ['portal', 'ha', 'cast', 'audio'].includes(type) ? String(z.pic || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600) : '';   // 1.12.36 : image d'un tableau qui porte une autre action qu'un lien
    const mdl = ['model', 'portal', 'ha', 'url', 'cast', 'audio'].includes(type) && !pic ? String(z.mdl || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600) : '';   // 1.12.39 : fichier .glb d'une zone model, ou d'un portail, d'une commande, d'un lien, d'une radio, d'une musique
    const board = img || vid || !!pic, pimg = img || !!pic;   // 1.12.7 : video : ecran sur un mur, joue a portee (comme musique et radio : portee 20 m par defaut, jusqu'a 200)
    const o = {
      id: slug(z.id) || ('z' + (i + 1)), type, label: (z.label && typeof z.label === 'object') ? '' : String(z.label || '').slice(0, 60),   // 1.13.5 : label { fr, en } = labels (jamais « [object Object] »)
      x: num(z.x, 0, -1e5, 1e5), y: num(z.y, 0, -1e5, 1e5), z: num(z.z, 0, -1e5, 1e5), yaw: num(z.yaw, 0, -7, 7),
      shape: z.shape === 'board' ? 'board' : 'ring', trigger: ['click', 'enter', 'both'].includes(z.trigger) ? z.trigger : 'click',
      radius: num(z.radius, rng ? 20 : 2, 0.5, rng ? 200 : 50), w: num(z.w, pimg ? 1.2 : 2.4, board ? 0.1 : 0.5, board ? 100 : 10), h: board ? num(z.h, 0, 0, 100) : num(z.h, 1.2, 0.3, 6),
      target: type === 'cast' ? '' : String(z.target || '').slice(0, 600), spawn: slug(z.spawn), confirm: !!z.confirm, private: !!z.private, showName: !!z.showName,
      mesh: type === 'spawn' || type === 'cast' || type === 'audio' || board ? '' : String(z.mesh || '').replace(/[\u0000-\u001f]/g, '').slice(0, 200)
    };
    if (type !== 'portal' && type !== 'url' && !img) o.trigger = 'click';   // 1.12.34 : un tableau image garde son declenchement (enter : le lien s'ouvre en marchant devant ; sans lien, il est ignore)
    if (pic) { o.pic = pic; o.shape = 'ring'; }
    if (mdl || type === 'model') {   // 1.12.39 : mdl, mscale (0,01 a 100), pitch et roll (radians, comme yaw), solid : ecrits seulement s'ils servent, comme gen_tpl.py
      o.mdl = mdl; o.mesh = ''; o.shape = 'ring';
      const ms = num(z.mscale, 1, 0.01, 100); if (ms !== 1) o.mscale = ms;
      const pt2 = num(z.pitch, 0, -7, 7); if (pt2) o.pitch = pt2;
      const rl = num(z.roll, 0, -7, 7); if (rl) o.roll = rl;
      if (z.solid === true) o.solid = true;
    }
    if (type === 'light') {   // 1.15.8 : projecteur : lcol (#rrggbb, defaut #ffffff), lint (0,05 a 20, defaut 1), lrng (1 a 200 m, defaut 20), lang (5 a 89 degres, defaut 35), laim ([x, y, z]) ; ecrits seulement s'ils servent, comme gen_tpl.py
      o.mesh = ''; o.shape = 'ring';
      const lc = typeof z.lcol === 'string' ? z.lcol.trim().toLowerCase() : ''; if (/^#[0-9a-f]{6}$/.test(lc) && lc !== '#ffffff') o.lcol = lc;
      const li = num(z.lint, 1, 0.05, 20); if (li !== 1) o.lint = li;
      const lr = num(z.lrng, 20, 1, 200); if (lr !== 20) o.lrng = lr;
      const la = num(z.lang, 35, 5, 89); if (la !== 35) o.lang = la;
      if (Array.isArray(z.laim) && z.laim.length === 3 && z.laim.every(n => typeof n === 'number' && isFinite(n))) o.laim = z.laim.map(n => num(n, 0, -1e5, 1e5));
      if (Array.isArray(z.lswp)) {   // 1.15.13 : balayage : 2 a 64 points [x, y, z] valides ; sans 2 points valides, ni balayage, ni vitesse, ni fin de trajet (miroir de clean_zones)
        const sp = z.lswp.filter(p => Array.isArray(p) && p.length === 3 && p.every(n => typeof n === 'number' && isFinite(n))).slice(0, 64).map(p => p.map(n => num(n, 0, -1e5, 1e5)));
        if (sp.length >= 2) { o.lswp = sp; const ls = num(z.lspd, 2, 0.05, 50); if (ls !== 2) o.lspd = ls; if (z.lloop === 'cycle') o.lloop = 'cycle'; }
      }
      const gp = typeof z.lgrp === 'string' ? slug(z.lgrp) : ''; if (gp) o.lgrp = gp;   // 1.15.70 : groupe : minuscules, chiffres, - et _, 40 caracteres ; ecrit seulement s'il est rempli, comme gen_tpl.py
    }
    if (act) {   // 1.12.42 : ecrits seulement s'il y a une action, comme gen_tpl.py ; portail et commande : declenchement a l'approche
      o.act = act; o.atarget = String(z.atarget || '').slice(0, 600);
      if (act !== 'url') { o.trigger = 'enter'; o.aradius = num(z.aradius, 2, 0.5, 50); }
    }
    if (vid && (z.sync === 'dj' || z.sync === true || z.sync === 'first')) o.sync = z.sync === 'dj' ? 'dj' : 'first';   // 1.15.44 : ecran video commun : demarre au premier visiteur (first) ou a la demande du DJ (dj), comme une zone audio ; ecrit seulement s'il est rempli, comme gen_tpl.py
    if (vid && z.sound === true) o.sound = true;   // 1.12.9 : ecran video avec son (muet par defaut) ; ecrit seulement s'il est vrai, comme gen_tpl.py
    if (typeof z.cone === 'boolean' && type !== 'spawn' && !board) o.cone = z.cone;   // radio (1.10.35) : cone par defaut, cone: false pour le retirer   // repere (cone) facultatif : vrai = toujours, faux = jamais ; absent = selon le declenchement ; ecrit seulement s'il est vrai ou faux
    if (type === 'cast') {   // radio : tableau d'URLs (flux Icecast / SHOUTcast) ; on joue la premiere a portee, puis on enchaîne
      // 1.11.26 : streams = [[label, url], ...] (le label d'abord, "" sans label ; 1.13.46 : [label, url, { poster, link, frame }] pour une pochette et un lien propres au flux) ; l'ancienne forme (urls + labels dans le meme ordre, ou target seul) est lue et convertie ; seule streams est ecrite
      let raw = [];
      if (Array.isArray(z.streams)) raw = z.streams.map(s => Array.isArray(s) ? (s.length > 1 ? [s[0], s[1], s[2]] : ['', s[0]]) : ['', s]);
      else { const us = Array.isArray(z.urls) ? z.urls : (z.target ? [z.target] : []), lb = Array.isArray(z.labels) ? z.labels : []; raw = us.map((u, k) => [lb[k], u]); }
      const ss = [];
      for (let k = 0; k < raw.length && ss.length < 500; k++) {
        const u = String(raw[k][1] || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600);
        if (!u) continue;   // une URL vide supprime aussi son label
        const st = [String(raw[k][0] || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 60), u];
        // 1.13.46 : 3e element facultatif { poster, link, frame } : pochette et lien propres au flux (frame : le lien s'ouvre dans la fenetre flottante) ; ecrit seulement s'il est rempli, comme gen_tpl.py
        const e3 = raw[k][2] && typeof raw[k][2] === 'object' && !Array.isArray(raw[k][2]) ? raw[k][2] : null;
        const xp = e3 ? String(e3.poster || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600) : '', xl = e3 ? String(e3.link || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600) : '';
        const xg = e3 && typeof e3.gain === 'number' && e3.gain >= 0.01 && e3.gain < 1 ? Math.round(e3.gain * 1000) / 1000 : 0;   // 1.13.49 : gain facultatif (0,01 a moins de 1) : volume propre au flux, pour egaliser les flux ; absent = 1 ; 1 et plus : ignore (on ne peut que baisser)
        const xd = e3 && typeof e3.desc === 'string' ? e3.desc.replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f]/g, '').split('\n').slice(0, 8).join('\n').slice(0, 600).trim() : '';   // 1.13.56 : description du flux (texte), facultative : retours a la ligne gardes (\r\n devient \n), autres controles retires, 8 lignes et 600 caracteres au plus ; ce qui n'est pas du texte ou qui est vide est ecarte
        if (xp || xl || xg || xd) { const x = {}; if (xp) x.poster = xp; if (xl) { x.link = xl; if (e3.frame === true) x.frame = true; } if (xg) x.gain = xg; if (xd) x.desc = xd; st.push(x); }
        ss.push(st);
      }
      if (ss.length) o.streams = ss;
    }
    const oa = v => Array.isArray(v) && v.length === 3 && v.every(n => typeof n === 'number' && isFinite(n));   // 1.15.231 : oar [x, y, z] (repere du GLB brut) ; oarAt : derniere position calculee (interne, jamais ecrite)
    if (oa(z.oar)) { o.oar = z.oar.map(n => num(n, 0, -1e5, 1e5)); if (oa(z.oarAt)) o.oarAt = z.oarAt.slice(); }
    if (type === 'audio' || vid || img) {   // 1.13.42 : image : diaporama ; 1.11.4 : dossier des pistes (video : 1.12.12, liste a la place du fichier) (sous-dossier de la region) et liste facultative ecrite dans la zone ; ecrits seulement s'ils sont remplis
      const fd = String(z.folder || '').replace(/[\u0000-\u001f]/g, '').replace(/\\/g, '/').replace(/^\/+|\/+$/g, '').trim().slice(0, 200);
      if (fd && !fd.split('/').includes('..')) o.folder = fd;
      if (Array.isArray(z.tracks)) { const tk = z.tracks.map(audioName).filter(Boolean).slice(0, 500); if (tk.length) o.tracks = tk; }
    }
    if (type === 'audio') {   // 1.14.14 : playlist commune : sync 'first' (la liste d'attente demarre au premier visiteur) ou 'dj' (elle demarre a la demande du DJ) ; live : dossier de la liste du DJ (qui rend la zone commune) ; ecrits seulement s'ils sont remplis, comme gen_tpl.py
      const lu = typeof z.live === 'string' && z.live.trim().length <= 600 && /^https?:\/\/[^\s\u0000-\u001f]+$/i.test(z.live.trim()) ? z.live.trim() : '';   // 1.14.17 : live : adresse http(s) d'un fichier distant, fixe dans la zone (le DJ le remplace sous le meme nom)
      const lf = z.live === true || lu ? '' : String(z.live || '').replace(/[\u0000-\u001f]/g, '').replace(/\\/g, '/').replace(/^\/+|\/+$/g, '').trim().slice(0, 200), lv = lf && !lf.includes(':') && !lf.split('/').includes('..') ? lf : '';
      const lt = z.live === true;   // 1.14.15 : live: true : pas de dossier, le DJ donne l'adresse d'un fichier au lancement
      if (lu) o.live = lu; else if (lv) o.live = lv; else if (lt) o.live = true;
      if (z.sync === 'dj') o.sync = 'dj'; else if (z.sync === true || z.sync === 'first' || lu || lv || lt) o.sync = 'first';
      if (z.shuffle === true) o.shuffle = true;   // 1.15.229 : piste tiree au hasard (jamais deux fois de suite la meme) ; silence de 0 a gap secondes entre deux pistes (0 a 3600) ; when : 'day' ou 'night' (mode nuit du visiteur) ; ecrits seulement s'ils servent, comme gen_tpl.py
      const gp = num(z.gap, 0, 0, 3600); if (gp > 0) o.gap = gp;
      if (z.when === 'day' || z.when === 'night') o.when = z.when;
      if (z.ambient === true) o.ambient = true;   // 1.15.234 : son d'ambiance (voir zoneTick : jusqu'a AMB_MAX a la fois, ne coupe aucune autre source)
    }
    if (img && (o.folder || o.tracks)) {   // 1.13.42 : diaporama : duree d'une image (s), fondu (s), ordre melange ; ecrits seulement s'ils different des valeurs par defaut, comme gen_tpl.py
      const ev = num(z.every, 8, 1, 3600), fd2 = num(z.fade, 1, 0, 30); if (ev !== 8) o.every = ev; if (fd2 !== 1) o.fade = fd2; if (z.shuffle === true) o.shuffle = true;
    }
    if ((type === 'url' || img || act === 'url') && z.frame === true) o.frame = true;   // 1.12.3 : lien ouvert dans une fenetre flottante de la page au lieu d'un nouvel onglet (1.12.34 : aussi pour le lien d'un tableau image) ; ecrit seulement s'il est vrai, comme gen_tpl.py
    if (type === 'audio' || type === 'cast') {   // 1.12.26 : pochette (image) et lien facultatifs d'une zone radio / musique, montres dans la fenetre Son ; ecrits seulement s'ils sont remplis, comme gen_tpl.py
      const pt = String(z.poster || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600); if (pt) o.poster = pt;
      const lk2 = String(z.link || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600); if (lk2) o.link = lk2;
      if (z.removed === true) o.removed = true;   // 1.16.47 : son efface par le createur, comme gen_tpl.py
      if (z.pframe === true && o.link) o.pframe = true;   // 1.13.46 : le lien de la pochette s'ouvre dans la fenetre flottante ; ecrit seulement s'il est vrai et s'il y a un lien, comme gen_tpl.py
    }
    if (img) { const lk = String(z.link || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 600); if (lk) o.link = lk; }
    const lb = cleanLabs(z.labs !== undefined ? z.labs : (Array.isArray(z.labels) ? undefined : (z.labels !== undefined && z.labels !== null ? z.labels : z.label))); if (lb) o.labs = lb;   // 1.13.5 : nom par langue (fr, en) ; ecrit seulement s'il est rempli, comme gen_tpl.py
    if (type === 'url' || (img && o.link) || act === 'url') { const lt = String(z.ltitle || '').replace(/[\u0000-\u001f]/g, '').trim().slice(0, 120); if (lt) o.ltitle = lt; }   // lien facultatif d'un tableau : page ouverte au clic ou a E ; ecrit seulement s'il est rempli
    return o;
  }
  function boardTex(label, sub, w, h) {
    const W2 = 512, H2 = Math.max(96, Math.round(512 * h / w));
    const cv = document.createElement('canvas'); cv.width = W2; cv.height = H2;
    const g = cv.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, W2, H2);
    g.strokeStyle = '#000'; g.lineWidth = 10; g.strokeRect(5, 5, W2 - 10, H2 - 10);
    g.fillStyle = '#000'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = 'bold 46px sans-serif';
    const words = String(label).split(/\s+/), lines = []; let cur = '';
    for (const w3 of words) { const t = cur ? cur + ' ' + w3 : w3; if (g.measureText(t).width > W2 - 60 && cur) { lines.push(cur); cur = w3; } else cur = t; }
    if (cur) lines.push(cur);
    const shown = lines.slice(0, 3), lh = 54, y0 = H2 / 2 - 14 - (shown.length - 1) * lh / 2;
    shown.forEach((l, i) => g.fillText(l, W2 / 2, y0 + i * lh, W2 - 60));
    g.font = '28px sans-serif'; g.fillText(sub, W2 / 2, H2 - 34, W2 - 60);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    return tex;
  }
  // v36 : repère de portail (page exportée seulement) : petit cône pointé vers le bas (0,35 m de large, 0,5 m de haut), sommet à 2,0 m au-dessus du centre de la zone,
  // teinte claire neutre avec contour sombre (lisible sans dépendre de la couleur). Au-dessus de chaque portail et de chaque zone « enter » ou « both » ; les arrivées
  // n'en ont qu'avec --show-spawns (cfg.showSpawns). Visible jusqu'à zoneInfoDist en promenade ; T affiche / masque tous les cônes (choix mémorisé, défaut cfg.zoneCone).
  let coneOn = (() => { let v = cfg.zoneCone !== false; try { const s = localStorage.getItem('glb2html_cones'); if (s === '0' || s === '1') v = s === '1'; } catch (_) {} return v; })();
  let onCones = null, lightBodies = [], lightBodyOn = true;   // 1.15.11 : corps visibles des projecteurs (cylindres) ; 1.15.12 : montres ou masques par la case de Reglages (setLightBodies), plus avec les cones de portail
  function coneFor(g, z, box) {
    if (zoneEditor) return false;
    if (!(z.type === 'spawn' ? cfg.showSpawns : (typeof z.cone === 'boolean' ? z.cone : (z.type === 'portal' || z.type === 'cast' || z.type === 'audio' || (z.trigger !== 'click' && z.type !== 'image'))))) return false;
    const geo = new THREE.ConeGeometry(0.175, 0.5, 16);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: 0xe8e8e8, fog: false }));
    m.rotation.x = Math.PI;   // pointe vers le bas
    if (box) m.position.set((box.min.x + box.max.x) / 2, box.max.y + 0.75, (box.min.z + box.max.z) / 2); else m.position.set(0, 2.25, 0);
    m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo), new THREE.LineBasicMaterial({ color: 0x111111, fog: false })));
    m.userData.cone = true; m.userData.zone = z; m.visible = coneOn; m.userData.base = m.position.clone();
    g.add(m); zoneLabs.push(m); zoneAll.push(m);
    if (z.type !== 'spawn') zoneHit.push(m);
    return true;
  }
  // v37 : taille apparente constante : l'échelle suit la distance à la caméra (distance / 12, entre 1 et 12), la pointe reste au même point
  function coneScaleTick() {
    for (const o of zoneLabs) {
      if (!o.userData.cone || !o.visible || !o.parent) continue;
      const b = o.userData.base, px = o.parent.position.x + b.x, py = o.parent.position.y + b.y, pz = o.parent.position.z + b.z;
      const d = Math.hypot(camera.position.x - px, camera.position.y - py, camera.position.z - pz);
      const k = Math.min(12, Math.max(1, d / 12));
      if (Math.abs(o.scale.x - k) > 1e-3) { o.scale.setScalar(k); o.position.y = b.y - 0.25 + 0.25 * k; }
    }
  }
  // distance affichée dans l'infobulle d'un cône : promeneur -> cône, sinon caméra -> cône (arrondie au mètre)
  function coneDist(o) {
    const b = o.userData.base, p = o.parent ? o.parent.position : { x: 0, y: 0, z: 0 }, ref = walking ? W.pos : camera.position;
    return Math.round(Math.hypot(ref.x - (p.x + b.x), ref.y - (p.y + b.y), ref.z - (p.z + b.z)));
  }
  function setLightBodies(on) { lightBodyOn = !!on; for (const b of lightBodies) b.visible = zoneEditor || lightBodyOn; dirty = true; }   // 1.15.12 : corps des projecteurs montres (editeur : toujours)
  function setCones(on, quiet) {
    coneOn = !!on; try { localStorage.setItem('glb2html_cones', coneOn ? '1' : '0'); } catch (_) {}
    zoneLabelTick(); if (hoverZone) setHover(null); dirty = true;
    if (onCones && !quiet) onCones(coneOn);
    return coneOn;
  }
  window.addEventListener('keydown', e => {
    if (e.code === 'KeyT' && !e.repeat && !typing(e) && !e.ctrlKey && !e.metaKey && !e.altKey && !zoneEditor && zones.length) setCones(!coneOn);
  });
  // zone « image » : un plan texture, a plat contre un mur ; adresse relative a la page ou http(s) ou data: ; introuvable : rien dans la page exportee, panneau dans l'editeur
  // fichier toujours a jour : une requete HEAD sans cache donne l'empreinte du fichier (ETag ou Last-Modified, et taille) ; le fichier est ensuite lu a l'adresse ?v=empreinte,
  // dans le cache s'il y est (aucun retelechargement si le fichier n'a pas change), sinon sur le reseau : un fichier remplace, plus vieux ou plus recent, change d'adresse.
  // cache: 'no-cache' seul ne suffit pas : un serveur repond inchange a un fichier plus vieux que la copie du navigateur. Sans empreinte (ni ETag ni Last-Modified, HEAD refuse) : cache: 'reload'
  // (toujours juste, mais telechargement complet). Comme fetch : renvoie la reponse (404 comprise) ; rejette si la requete est impossible (autre site sans CORS, file://)
  async function freshFetch(u, signal) {   // 1.15.192 : signal d'abandon facultatif (chargement des tuiles), passe aux deux requetes
    const o = x => signal ? Object.assign({ signal }, x) : x;
    const h = await fetch(u, o({ method: 'HEAD', cache: 'no-store' }));
    if (h.status === 404 || h.status === 410) return h;
    const sig = h.ok ? (h.headers.get('etag') || h.headers.get('last-modified')) : '';
    if (!sig) return fetch(u, o({ cache: 'reload' }));
    return fetch(u + (u.includes('?') ? '&' : '?') + 'v=' + encodeURIComponent(sig + '|' + (h.headers.get('content-length') || '')), o({ cache: 'force-cache' }));
  }
  // adresse complete d'une image de zone : http(s):, data:, ou /chemin tels quels ; sinon relative au dossier de la region (cfg.imageBase, pose par la coquille), sinon a la page
  function imageUrl(t) {
    t = String(t || '').trim();
    if (!t) return '';
    try { return new URL(/^([a-z][a-z0-9+.\-]*:|\/)/i.test(t) ? t : (cfg.imageBase || '') + t, document.baseURI).href; } catch (_) { return t; }
  }
  // 1.11.4 : pistes d'une zone audio : [{ name, url }] dans l'ordre de la liste. Liste = z.tracks (ecrite dans la zone), sinon <dossier>/playlist.json
  // (tableau de noms ou { "tracks": [...] }, ecrit par glb2html.py --audio-list ou par le viewer). Un site heberge ne peut pas lister un dossier : la liste est un fichier.
  // Dossiers cherches comme les images : <mediaDir>/<folder>/ d'abord, puis <folder>/, a partir du dossier de la region (cfg.imageBase). Refus : Error(cause)
  async function audioTracks(z, listName) {
    if (z.fx) { const n = z.fx.snd.file, u = FX.data ? FX.data[n] : FX.base + n; if (!u) throw new Error(n); return [{ name: z.fx.n, url: u }]; }   // 1.16.41 : bruit d'un feu
   // 1.13.42 : listName : nom du fichier de liste (diaporama.json pour une zone image), playlist.json par defaut
    const lst = listName || 'playlist.json', cl = s => String(s || '').replace(/^[\\/]+|[\\/]+$/g, '');
    const md = cl(cfg.mediaDir === undefined ? 'medias' : (cfg.mediaDir || '')), fd = cl(z.folder), sub = fd ? fd + '/' : '';
    const dirs = md ? [md + '/' + sub, sub] : [sub];
    const abs = t => /^([a-z][a-z0-9+.\-]*:|\/)/i.test(t);
    const enc = t => t.split('/').map(encodeURIComponent).join('/');
    const at = rel => new URL((cfg.imageBase || '') + enc(rel), document.baseURI).href;
    const head = async u => { try { return (await fetch(u, { method: 'HEAD', cache: 'no-store' })).ok; } catch (_) { return false; } };
    let names = Array.isArray(z.tracks) ? z.tracks.map(audioName).filter(Boolean) : null, durs = null, base = null, why = '';
    if (!names) {
      if (!fd) throw new Error(tr('core.audio.nofolder'));
      for (const d of dirs) {
        let r; try { r = await fetch(at(d + lst), { cache: 'no-store' }); } catch (e) { why = String(e && e.message || e); continue; }
        if (!r.ok) { why = 'HTTP ' + r.status; continue; }
        try { const j = await r.json(), raw = (Array.isArray(j) ? j : (j && j.tracks)), dd = (j && !Array.isArray(j) && Array.isArray(j.durations)) ? j.durations : []; names = null; if (Array.isArray(raw)) { names = []; durs = []; raw.forEach((x, i) => { const n = audioName(x); if (n) { names.push(n); durs.push(dd[i]); } }); } } catch (e) { why = tr('core.audio.badjson'); continue; }   // 1.14.12 : durations (secondes, meme ordre que tracks) lues avec les noms
        if (names) { base = d; break; }
        why = tr('core.audio.badjson');
      }
      if (!names) throw new Error(tr('core.audio.nolist', dirs.map(d => d + lst).join(' | '), why));
    } else if (names.length) {
      const first = names.find(n => !abs(n));
      if (first) { base = dirs[dirs.length - 1]; for (const d of dirs) if (await head(at(d + first))) { base = d; break; } }
    }
    if (!names.length) throw new Error(tr('core.audio.empty'));
    const dur = i => { const d = durs && durs[i]; return typeof d === 'number' && d > 0 && d < 86400 ? d : null; };   // 1.14.12 : duree en secondes de la piste, null si inconnue ou invalide
    return names.slice(0, 500).map((n, i) => ({ name: n.split('/').pop(), dur: dur(i), url: abs(n) ? new URL(n, document.baseURI).href : at((base || '') + n) }));
  }
  // apercu depuis un dossier choisi (editeur) : f(cible) renvoie une adresse blob: ou null (alors adresse habituelle) ; hors editeur : aucun effet
  // GIF anime (1.6.15) : un navigateur n'expose pas l'image courante d'un GIF anime (drawImage et la texture ne donnent que la premiere image : constate sous Chromium, meme pour une image affichee
  // et animee a l'ecran), donc la page decode le GIF elle-meme (LZW, palettes, transparence, modes de disposition, entrelacement), garde les images composees et dessine l'image courante dans une
  // texture canvas. Un GIF d'une seule image, ou dont les images decodees depassent 64 Mo, suit le chemin ordinaire (image fixe). animTick (boucle de rendu) change d'image d'apres les durees du
  // fichier, au plus ~15 fois par seconde, pour les plans visibles (dans le champ, au moins 8 px de large, les 8 plus grands) ; rien si l'utilisateur demande moins d'animations (prefers-reduced-motion).
  function melange(id, n) {   // ordre melange (Fisher-Yates), graine = identifiant et nombre d'images (mulberry32) : le meme chez tous les visiteurs
    let s = 0; for (const ch of id + ':' + n) s = (Math.imul(s, 31) + ch.charCodeAt(0)) | 0;
    const o = [], rnd = () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    for (let i = 0; i < n; i++) o.push(i);
    for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); const q = o[i]; o[i] = o[j]; o[j] = q; }
    return o;
  }
  const slidePlanes = new Map(); let slideLast = 0;   // 1.13.42 : diaporamas (voir imagePlane)
  const animPlanes = new Map(), animFrustum = new THREE.Frustum(), animM = new THREE.Matrix4(), animP = new THREE.Vector3(); let animLast = 0, animTicks = 0;
  function gifLzw(buf, mcs, n) {   // decompression LZW des indices de palette d'une image GIF
    const clear = 1 << mcs, end = clear + 1, out = new Uint8Array(n), pre = new Int16Array(4096), suf = new Uint8Array(4096), stack = new Uint8Array(4097);
    for (let i = 0; i < clear; i++) suf[i] = i;
    let size = mcs + 1, next = end + 1, prev = -1, first = 0, bits = 0, nb = 0, pos = 0, o = 0;
    while (o < n) {
      while (nb < size && pos < buf.length) { bits |= buf[pos++] << nb; nb += 8; }
      if (nb < size) break;
      const code = bits & ((1 << size) - 1); bits >>= size; nb -= size;
      if (code === clear) { size = mcs + 1; next = end + 1; prev = -1; continue; }
      if (code === end) break;
      if (prev === -1) { out[o++] = suf[code]; prev = code; first = code; continue; }
      let c = code, sp = 0;
      if (code >= next) { stack[sp++] = first; c = prev; }
      while (c >= clear) { stack[sp++] = suf[c]; c = pre[c]; }
      first = suf[c]; stack[sp++] = first;
      while (sp > 0 && o < n) out[o++] = stack[--sp];
      if (next < 4096) { pre[next] = prev; suf[next] = first; next++; if (next === (1 << size) && size < 12) size++; }
      prev = code;
    }
    return out;
  }
  // { w, h, frames: [{ img: ImageData, ms }], total } ; null : pas un GIF, une seule image ou fichier abime ; { big: Mo } : images decodees trop lourdes
  function decodeGif(u8, maxBytes) {
    try {
      if (u8.length < 14 || u8[0] !== 0x47 || u8[1] !== 0x49 || u8[2] !== 0x46) return null;
      const w = u8[6] | u8[7] << 8, h = u8[8] | u8[9] << 8; if (!w || !h) return null;
      let p = 13, gct = null; const fl = u8[10];
      if (fl & 0x80) { const n = 1 << ((fl & 7) + 1); gct = u8.subarray(p, p + 3 * n); p += 3 * n; }
      const frames = []; let gce = null, cv = new Uint8ClampedArray(w * h * 4), total = 0;
      while (p < u8.length) {
        const b = u8[p++];
        if (b === 0x3B) break;
        if (b === 0x21) {
          const label = u8[p++];
          if (label === 0xF9) gce = { disp: (u8[p + 1] >> 2) & 7, delay: u8[p + 2] | u8[p + 3] << 8, tr: (u8[p + 1] & 1) ? u8[p + 4] : -1 };
          while (p < u8.length && u8[p]) p += u8[p] + 1; p++;
        } else if (b === 0x2C) {
          const x0 = u8[p] | u8[p + 1] << 8, y0 = u8[p + 2] | u8[p + 3] << 8, iw = u8[p + 4] | u8[p + 5] << 8, ih = u8[p + 6] | u8[p + 7] << 8, f = u8[p + 8]; p += 9;
          let ct = gct; if (f & 0x80) { const n = 1 << ((f & 7) + 1); ct = u8.subarray(p, p + 3 * n); p += 3 * n; }
          const mcs = u8[p++], parts = []; let len = 0;
          while (p < u8.length && u8[p]) { parts.push(u8.subarray(p + 1, p + 1 + u8[p])); len += u8[p]; p += u8[p] + 1; } p++;
          if ((frames.length + 1) * w * h * 4 > maxBytes) return { big: Math.ceil((frames.length + 1) * w * h * 4 / 1048576) };
          const buf = new Uint8Array(len); let o = 0; for (const q of parts) { buf.set(q, o); o += q.length; }
          const idx = gifLzw(buf, mcs, iw * ih), before = gce && gce.disp === 3 ? cv.slice() : null;
          const rows = []; if (f & 0x40) { for (const [s, st] of [[0, 8], [4, 8], [2, 4], [1, 2]]) for (let r = s; r < ih; r += st) rows.push(r); } else for (let r = 0; r < ih; r++) rows.push(r);
          const tr = gce ? gce.tr : -1;
          for (let k = 0; k < idx.length; k++) {
            const v = idx[k]; if (v === tr || !ct) continue;
            const X = x0 + k % iw, Y = y0 + rows[Math.floor(k / iw)]; if (X >= w || Y >= h) continue;
            const d = (Y * w + X) * 4; cv[d] = ct[v * 3]; cv[d + 1] = ct[v * 3 + 1]; cv[d + 2] = ct[v * 3 + 2]; cv[d + 3] = 255;
          }
          const ms = !gce || gce.delay <= 1 ? 100 : gce.delay * 10; total += ms;
          frames.push({ img: new ImageData(cv.slice(), w, h), ms });
          if (gce && gce.disp === 2) { for (let r = 0; r < ih; r++) for (let c = 0; c < iw; c++) { const X = x0 + c, Y = y0 + r; if (X < w && Y < h) cv.fill(0, (Y * w + X) * 4, (Y * w + X) * 4 + 4); } }
          else if (before) cv = before;
          gce = null;
        } else break;
      }
      return frames.length > 1 ? { w, h, frames, total } : null;
    } catch (_) { return null; }
  }
  const gifAnime = u => /^(blob|data):/i.test(u)
    ? fetch(u).then(r => r.blob()).then(b => b.slice(0, 4).arrayBuffer().then(h => String.fromCharCode(...new Uint8Array(h)) === 'GIF8' ? b.arrayBuffer().then(a => decodeGif(new Uint8Array(a), 64 * 1048576)) : null)).catch(() => null)
    : Promise.resolve(null);
  function slideTick(now) {
    if (!slidePlanes.size || now - slideLast < 100) return;
    slideLast = now;
    camera.updateMatrixWorld(); animM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); animFrustum.setFromProjectionMatrix(animM);
    for (const [pl, S] of [...slidePlanes]) {
      let o = pl; while (o.parent) o = o.parent;
      if (o !== scene) { for (const e of S.tex.values()) if (e.tex) e.tex.dispose(); slidePlanes.delete(pl); continue; }   // zone retiree
      if (pl.visible && animFrustum.intersectsObject(pl)) S.tick();
    }
  }
  // 1.15.223 : animations de texture par vignettes (flammes). oar2glb --anim-play garde la planche dans le GLB et ecrit material.extras.texAnim
  // {sx, sy, seq (vignettes dans l'ordre), rate (vignettes par seconde), loop, pingpong, reverse, rest (vignette fixe)} ; comme dans OpenSim, la page decale
  // la texture d'une vignette a la fois (repeat / offset), vignette = colonne c = n mod sx, rangee r = n div sx, rangee 0 en haut. Chaque materiau a sa propre
  // copie de texture (meme image) : deux prims de meme planche ne se genent pas. Rendu a la demande : l'image n'est redemandee que si une vignette change
  // et que la prim est dans le champ, a moins de 150 m.
  const TA = { list: [], last: 0, m: new THREE.Matrix4(), fr: new THREE.Frustum(), p: new THREE.Vector3(), sp: new THREE.Sphere(), byMat: new WeakMap() };
  function texAnimFrame(a, step) {
    const n = a.seq.length; let k = step;
    if (a.pingpong && n > 1) { const per = 2 * (n - 1); k %= per; if (k >= n) k = per - k; }
    else if (a.loop === false) k = Math.min(k, n - 1);
    else k %= n;
    if (a.reverse) k = n - 1 - k;
    return a.seq[k];
  }
  function texAnimSet(e, f) {
    const a = e.a, w = (e.t.image && e.t.image.width) || 256, h = (e.t.image && e.t.image.height) || 256, ex = 0.5 / w, ey = 0.5 / h;   // demi-pixel de retrait : pas de bavure de la vignette voisine
    e.t.repeat.set(1 / a.sx - 2 * ex, 1 / a.sy - 2 * ey);
    e.t.offset.set((f % a.sx) / a.sx + ex, (Math.floor(f / a.sx) % a.sy) / a.sy + ey);
    e.f = f;
  }
  // 1.15.241 : animations de texture CONTINUES (defilement, rotation, zoom, aller-retour : SMOOTH, ROTATE, SCALE de llSetTextureAnim). oar2glb --anim-play pose
  // material.extras.texAnim = {cont: 1, flags, sx, sy, start, length, rate} (les valeurs du <TextureAnimation>) ; texContCalc rejoue LLViewerTextureAnim::animateTextures
  // (llviewertextureanim.cpp) : t en secondes, rend le decalage (os, ot), l'echelle (ss, st) et la rotation (rot) du repere de la visionneuse (v vers le haut). texContSet
  // les met dans la texture (repere glTF, v vers le bas : decalage v et rotation changent de signe, centre 0,5 comme la matrice de texture de la visionneuse).
  // Les UV du GLB gardent la transformation de texture de la face : le decalage s'y AJOUTE (celui de la visionneuse le remplace ; identique quand la face n'en a pas).
  function texContCalc(a, t) {
    const F = a.flags | 0, LOOP = 2, REV = 4, PING = 8, SMOOTH = 16, ROT = 32, SCALE = 64;
    const sx = a.sx | 0, sy = a.sy | 0, n = a.length ? a.length : Math.max(1, sx * sy);
    let full = n;
    if (F & PING) full = (F & SMOOTH) ? 2 * n : Math.max(1, (F & LOOP) ? 2 * n - 2 : 2 * n - 1);
    let fc = t * a.rate;
    fc = (F & LOOP) ? fc % full : Math.min(full - 1, fc);
    if (!(F & SMOOTH)) fc = Math.min(full - 1, Math.floor(fc + 0.01));
    if ((F & PING) && fc >= n) fc = (F & SMOOTH) ? n - (fc - n) : (n - 1.99) - (fc - n);
    if (F & REV) fc = (F & SMOOTH) ? n - fc : (n - 0.99) - fc;
    fc += a.start;
    if (!(F & SMOOTH)) fc = Math.floor(fc + 0.5);
    const r = { os: 0, ot: 0, ss: 1, st: 1, rot: 0 };
    if (F & ROT) r.rot = fc;
    else if (F & SCALE) r.ss = r.st = fc;
    else if (sx && sy) {
      r.ss = 1 / sx; r.st = 1 / sy;
      r.os = (-0.5 + 0.5 * r.ss) + (fc % sx) * r.ss;
      r.ot = (0.5 - 0.5 * r.st) - Math.trunc(fc / sx) * r.st;
    } else r.os = fc;
    return r;
  }
  function texContSet(e, t, repos) {
    const r = repos ? { os: 0, ot: 0, ss: 1, st: 1, rot: 0 } : texContCalc(e.a, t), x = e.t, b = e.b;
    x.center.set(0.5, 0.5);
    x.repeat.set(b.rx * r.ss, b.ry * r.st);
    x.rotation = b.rot - r.rot;
    x.offset.set(b.ox + r.os, b.oy - r.ot);
    e.f = repos ? -1 : t;
  }
  function texAnimAdd(mesh, m) {
    const a = m.userData.texAnim, cont = !!(a && a.cont);
    if (cont ? (!a || !m.map || !Number.isFinite(a.rate) || !Number.isFinite(a.start) || !Number.isFinite(a.length)) : (!a || !m.map || !(a.sx >= 1) || !(a.sy >= 1) || !Array.isArray(a.seq) || !a.seq.length)) return;
    // 1.15.224 : un materiau est partage par toutes les prims de meme planche (deux flammes d'une torche, cinq torches) : UNE entree par materiau, avec tous
    // ses maillages (avant, seul le premier comptait : sorti du champ, il figeait toutes les autres). La sphere englobante est prise ici : en fusion
    // (MERGE) la geometrie d'origine est videe ensuite.
    const g = mesh.geometry; let c = null, r = 0;
    if (g && g.attributes && g.attributes.position && g.attributes.position.count) { if (!g.boundingSphere) g.computeBoundingSphere(); c = g.boundingSphere.center.clone(); r = g.boundingSphere.radius; }
    const it = { mesh, c, r };
    // l'entree n'est PAS rangee dans m.userData (elle reference les maillages : structure circulaire, et les materiaux sont recopies en JSON, par les tuiles)
    const deja = TA.byMat.get(m);
    if (deja) { if (!deja.items.some(x => x.mesh === mesh)) deja.items.push(it); return; }
    const t = m.map.clone(); t.matrixAutoUpdate = true; t.needsUpdate = true;
    if (m.emissiveMap === m.map) m.emissiveMap = t;
    m.map = t;
    const e = { items: [it], a, t, f: -1, t0: performance.now() - Math.random() * 1000 };     // depart decale : deux flammes ne sont pas en phase
    TA.byMat.set(m, e);
    if (cont) {
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      e.cont = true; e.b = { ox: t.offset.x, oy: t.offset.y, rx: t.repeat.x, ry: t.repeat.y, rot: t.rotation };
      texContSet(e, 0);
    } else texAnimSet(e, Number.isFinite(a.rest) ? a.rest : a.seq[0]);
    TA.list.push(e);
  }
  function texAnimVu(e) {
    // vrai si l'un des maillages du materiau est affiche, a moins de 150 m et dans le champ
    for (let k = e.items.length - 1; k >= 0; k--) {
      const it = e.items[k]; let o = it.mesh; while (o.parent) o = o.parent;
      if (o !== scene) { e.items.splice(k, 1); continue; }                    // tuile dechargee, zone refaite
      if (!it.mesh.visible) continue;
      it.mesh.updateWorldMatrix(true, false);
      if (it.c) TA.p.copy(it.c).applyMatrix4(it.mesh.matrixWorld); else it.mesh.getWorldPosition(TA.p);
      const rr = it.r * it.mesh.matrixWorld.getMaxScaleOnAxis();
      if (TA.p.distanceTo(camera.position) - rr > 150) continue;
      if (rr > 0 ? TA.fr.intersectsSphere(TA.sp.set(TA.p, rr)) : TA.fr.containsPoint(TA.p)) return true;
    }
    return false;
  }
  // 1.15.239 : case « Textures animées » decochee (cfg.oarAnimTex === false) : chaque planche revient a sa vignette de repos, plus rien ne change
  function texAnimReset() {
    for (const e of TA.list) { if (e.cont) { texContSet(e, 0, true); continue; } const a = e.a, f = Number.isFinite(a.rest) ? a.rest : a.seq[0]; if (f !== e.f) texAnimSet(e, f); }
    dirty = true;
  }
  function texAnimTick(now) {
    if (!TA.list.length || cfg.oarAnimTex === false || now - TA.last < 40) return;
    TA.last = now;
    const reduit = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    camera.updateMatrixWorld(); TA.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); TA.fr.setFromProjectionMatrix(TA.m);
    for (let i = TA.list.length - 1; i >= 0; i--) {
      const e = TA.list[i], a = e.a;
      if (!e.items.length) { TA.list.splice(i, 1); continue; }
      if (e.cont) {      // 1.15.241 : defilement, rotation, zoom continus : l'horloge de la page (t en secondes), seulement si visible
        if (!texAnimVu(e)) continue;
        texContSet(e, reduit ? 0 : now / 1000); dirty = true; continue;
      }
      const f = reduit || !(a.rate > 0) ? (Number.isFinite(a.rest) ? a.rest : a.seq[0]) : texAnimFrame(a, Math.floor((now - e.t0) * a.rate / 1000));
      if (f === e.f) continue;
      if (!texAnimVu(e)) continue;
      texAnimSet(e, f); dirty = true;
    }
  }
  // 1.15.238 : rotations continues des OAR (llTargetOmega). oar2glb pose extras.spin = [x, y, z] (rad/s) sur le noeud de la partie, axe dans le repere du
  // PARENT du noeud. Comme la visionneuse (llviewerobject.cpp, applyAngularVelocity : setRotation(getRotation() * dQ)) : q <- dQ . q, autour de l'origine du
  // noeud, ses enfants avec lui. L'angle suit l'horloge de la page (vitesse x temps, pas des increments d'image) : deux copies d'un meme noeud (objet reparti
  // sur deux tuiles) restent en phase. Seulement pour un objet affiche, dans le champ et a moins de SPIN_DIST : sinon rien ne bouge ni n'est redessine, et il
  // rattrape son angle au retour. Rien quand le visiteur demande moins d'animations (prefers-reduced-motion). Hors fusion (mergeBuild) ; la grille de
  // collision garde la pose qu'elle a lue.
  const SPIN_DIST = 150, SPIN_MIN = 0.00316;   // SPIN_MIN : seuil de la visionneuse (omega^2 > 0,00001)
  const SPIN = { list: [], m: new THREE.Matrix4(), fr: new THREE.Frustum(), p: new THREE.Vector3(), sp: new THREE.Sphere(), q: new THREE.Quaternion(), b: new THREE.Box3() };
  function spinBind(root) {
    const found = [];
    root.traverse(o => {
      const s = o.userData && o.userData.spin;
      if (o.userData && o.userData.kfmLoin !== undefined) return;   // 1.15.269 : un mouvement programme decide seul de la pose de ce noeud (OpenSim met alors sa rotation continue a zero)
      if (!Array.isArray(s) || s.length !== 3 || !s.every(Number.isFinite)) return;
      const w = Math.hypot(s[0], s[1], s[2]);
      if (w > SPIN_MIN) found.push([o, s, w]);
    });
    if (!found.length) return;
    root.updateMatrixWorld(true);
    for (const [o, s, w] of found) {
      o.traverse(c => { c.userData.spinning = true; });
      o.getWorldPosition(SPIN.p); SPIN.b.setFromObject(o);
      const r = SPIN.b.isEmpty() ? 0 : SPIN.b.getBoundingSphere(SPIN.sp).radius + SPIN.sp.center.distanceTo(SPIN.p);   // tout l'objet, quelle que soit sa pose autour de l'origine
      SPIN.list.push({ o, ax: new THREE.Vector3(s[0] / w, s[1] / w, s[2] / w), w, r, a: 0, q0: o.quaternion.clone() });   // 1.15.239 : q0 : pose du fichier (case decochee)
    }
  }
  // 1.15.239 : case « Objets qui tournent » decochee (cfg.oarSpin === false) : chaque objet revient a la pose du fichier, plus rien ne tourne ni ne redessine
  // 1.15.243 : particules des OAR (NOM.particles.json ecrit par oar2glb 1.15.240, repere du GLB brut). Regles reprises de la visionneuse (llviewerpartsource.cpp, llviewerpartsim.cpp) :
  // salves (burstRate, burstCount) tant que la source vit (srcMaxAge), motifs drop / explode / angle / cone, vitesse min-max, rayon, acceleration, vie maxAge, couleur et taille
  // interpolees (interpColor, interpScale), emissive ou fusion additive = additif, suivi de la source (followSrc), cible (targetLinear / targetPos), rebond (bounce).
  // Limites de la visionneuse : plafond global (PS_MAX, amorti a partir de 90 %), plafond par source (PS_SRC_MAX), emission seulement pres (PS_NEAR, eclaircie jusqu'a PS_FAR) et dans le champ, ou a moins de PS_BACK.
  // Estimations (a juger a l'oeil) : pas de vent, pas de rubans (ribbon), pas de faisceau (beam), lueur (glow) ignoree, alpha interpole lineairement, ni le LOD adaptatif ni la reduction par fps.
  // Rendu : plans face camera instancies (un lot par texture et mode de fusion), sans eclairage, sans ecriture de profondeur. cfg.oarParticles === false : tout est retire, plus rien n'est emis.
  const PS_MAX = 2000, PS_SRC_MAX = 400, PS_NEAR = 60, PS_FAR = 140, PS_BACK = 30, PS_LIST_MAX = 512, PS_TEX_URL_MAX = 200;
  const PS = { src: [], base: '', data: null, groups: new Map(), tex: new Map(), def: null, count: 0, last: 0, m: new THREE.Matrix4(), fr: new THREE.Frustum(), sp: new THREE.Sphere(), v: new THREE.Vector3(), w: new THREE.Vector3(),
    q: new THREE.Quaternion(), q2: new THREE.Quaternion(), qm: new THREE.Quaternion(), sc: 1, M: null, rnd: Math.random, frames: 0, imp: new Map() };   // imp : textures venues d'un objet importe (1.16.52)
  const psNum = v => typeof v === 'number' && Number.isFinite(v);
  const psVec = (a, n) => Array.isArray(a) && a.length === n && a.every(psNum);
  function psDefTex() {
    if (PS.def) return PS.def;
    const cv = document.createElement('canvas'); cv.width = cv.height = 64; const g = cv.getContext('2d');
    const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.7)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
    PS.def = new THREE.CanvasTexture(cv); PS.def.colorSpace = THREE.SRGBColorSpace; return PS.def;   // sprite doux par defaut (la visionneuse prend « pixiesmall »)
  }
  function psTexture(name) {
    if (!name || typeof name !== 'string' || name.length > PS_TEX_URL_MAX || /[\/\\]|\.\./.test(name)) return psDefTex();
    let t = PS.tex.get(name);
    if (t) return t.ready ? t.tex : psDefTex();
    t = { tex: null, ready: false }; PS.tex.set(name, t);
    const url = PS.imp.has(name) ? PS.imp.get(name) : FX.imgs.has(name) ? (FX.data ? (Object.prototype.hasOwnProperty.call(FX.data, name) && /^data:image\//.test(FX.data[name]) ? FX.data[name] : '') : FX.base + name) : PS.data ? (Object.prototype.hasOwnProperty.call(PS.data, name) && /^data:image\//.test(PS.data[name]) ? PS.data[name] : '') : PS.base + name;   // 1.15.275 : page autonome : images dans la page, aucune requete
    if (!url) return psDefTex();
    try {
      new THREE.TextureLoader().load(url, tx => { tx.colorSpace = THREE.SRGBColorSpace; t.tex = tx; t.ready = true; for (const g of PS.groups.values()) if (g.name === name) g.mat.uniforms.map.value = tx; dirty = true; }, undefined, () => { t.tex = null; });
    } catch (e) {}
    return psDefTex();
  }
  function psGroup(name, add) {
    const key = (name || '') + '|' + (add ? 1 : 0);
    let g = PS.groups.get(key); if (g) return g;
    const geo = new THREE.InstancedBufferGeometry(); const pl = new THREE.PlaneGeometry(1, 1);
    geo.index = pl.index; geo.setAttribute('position', pl.getAttribute('position')); geo.setAttribute('uv', pl.getAttribute('uv'));
    const off = new THREE.InstancedBufferAttribute(new Float32Array(PS_MAX * 3), 3), col = new THREE.InstancedBufferAttribute(new Float32Array(PS_MAX * 4), 4), siz = new THREE.InstancedBufferAttribute(new Float32Array(PS_MAX * 2), 2);
    for (const a of [off, col, siz]) a.setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('iOff', off); geo.setAttribute('iCol', col); geo.setAttribute('iSize', siz);
    const mat = new THREE.ShaderMaterial({
      uniforms: { map: { value: psTexture(name) } }, transparent: true, depthWrite: false, depthTest: true, side: THREE.DoubleSide, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending,
      vertexShader: 'attribute vec3 iOff; attribute vec4 iCol; attribute vec2 iSize; varying vec2 vUv; varying vec4 vCol; void main() { vUv = uv; vCol = vec4(pow(iCol.rgb, vec3(2.2)), iCol.a); vec4 mv = modelViewMatrix * vec4(iOff, 1.0); mv.xy += position.xy * iSize; gl_Position = projectionMatrix * mv; }',
      fragmentShader: 'uniform sampler2D map; varying vec2 vUv; varying vec4 vCol; void main() { vec4 t = texture2D(map, vUv) * vCol; if (t.a < 0.004) discard; gl_FragColor = t;\n#include <colorspace_fragment>\n }' });
    const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.renderOrder = 50; mesh.visible = false; mesh.matrixAutoUpdate = false;
    geo.instanceCount = 0; scene.add(mesh);
    g = { key, name, add, geo, mat, mesh, off, col, siz, list: [] }; PS.groups.set(key, g); return g;
  }
  function psClear() {
    for (const g of PS.groups.values()) { scene.remove(g.mesh); g.geo.dispose(); g.mat.dispose(); }
    PS.groups.clear(); PS.count = 0; for (const s of PS.src) { s.n = 0; s.t = 0; s.lp = 0; s.dead = false; s.rot.identity(); } dirty = true;
  }
  function psReset() {   // case « Particules » decochee : tout disparait, les sources repartent de zero quand elle est recochee
    for (const g of PS.groups.values()) { g.list.length = 0; g.geo.instanceCount = 0; g.mesh.visible = false; }
    PS.count = 0; for (const s of PS.src) { s.n = 0; s.t = 0; s.lp = 0; s.dead = false; s.rot.identity(); } dirty = true;
  }
  function psSource(e) {   // une source, ou null si elle est illisible
    if (!e || !psVec(e.position, 3) || !psVec(e.rotation, 4) || !psVec(e.omega, 3) || !psVec(e.accel, 3) || !psVec(e.speed, 2) || !psVec(e.angle, 2) || !psVec(e.startColor, 4) || !psVec(e.endColor, 4) || !psVec(e.startScale, 2) || !psVec(e.endScale, 2)) return null;
    if (!psNum(e.burstRate) || !psNum(e.burstCount) || !psNum(e.burstRadius) || !psNum(e.maxAge) || e.maxAge <= 0) return null;
    const fl = new Set(Array.isArray(e.flags) ? e.flags.filter(f => typeof f === 'string') : []);
    const bl = Array.isArray(e.blend) && e.blend.length === 2 ? e.blend : null;
    return ({ e, name: typeof e.name === 'string' ? e.name : '', p: e.position.slice(), q: e.rotation.slice(), pat: typeof e.pattern === 'string' ? e.pattern : 'none', rate: Math.max(0.01, e.burstRate), count: Math.min(256, Math.max(0, Math.round(e.burstCount))),
      radius: Math.max(0, e.burstRadius), speed: [Math.max(0, Math.min(e.speed[0], e.speed[1])), Math.max(0, Math.max(e.speed[0], e.speed[1]))], angle: e.angle.slice(), newAngle: e.newAngle === true,
      srcMax: psNum(e.srcMaxAge) ? Math.max(0, e.srcMaxAge) : 0, startAge: psNum(e.startAge) ? Math.max(0, e.startAge) : 0, omega: e.omega.slice(), accel: e.accel.slice(), maxAge: Math.min(60, e.maxAge),
      c0: e.startColor.map(v => Math.min(1, Math.max(0, v))), c1: e.endColor.map(v => Math.min(1, Math.max(0, v))), s0: e.startScale.map(v => Math.min(8, Math.max(0, v))), s1: e.endScale.map(v => Math.min(8, Math.max(0, v))),
      iCol: fl.has('interpColor'), iScl: fl.has('interpScale'), bounce: fl.has('bounce'), follow: fl.has('followSrc'), tLin: fl.has('targetLinear'), tPos: fl.has('targetPos'),
      add: fl.has('emissive') || (bl !== null && bl[1] === 0), tex: typeof e.texture === 'string' ? e.texture : '', target: psVec(e.target, 3) ? e.target.slice() : null,
      n: 0, t: 0, lp: 0, dead: false, rot: new THREE.Quaternion(), w: new THREE.Vector3(), tw: new THREE.Vector3(), wq: new THREE.Quaternion() });
  }
  function psSet(j, base, data) {
    psClear(); PS.src = PS.src.filter(s => s.imp && markLa(s.sn)); PS.tex.clear(); PS.data = data && typeof data === 'object' ? data : null;
    if (typeof base === 'string') PS.base = base;
    for (const e of (j && j.version === 1 && Array.isArray(j.sources) ? j.sources : []).slice(0, PS_LIST_MAX)) { const x = psSource(e); if (x) PS.src.push(x); }
    fxSources();   // 1.16.41
    dirty = true; return PS.src.length;
  }
  // direction d'une particule neuve : axe local Y du glTF (Z d'OpenSim), angle autour de X (signe au hasard), cone : tour autour de Y, puis rotation de la source et rotation cumulee (omega)
  function psDir(s, out) {
    const r = PS.rnd;
    out.set(0, 1, 0);
    if (s.pat === 'angle' || s.pat === 'cone' || s.pat === 'cone_empty') {
      let a = s.angle[0] + r() * (s.angle[1] - s.angle[0]); if (r() < 0.5) a = -a;
      PS.q.setFromAxisAngle(PS.v.set(1, 0, 0), a); out.applyQuaternion(PS.q);
      if (s.pat !== 'angle') { PS.q.setFromAxisAngle(PS.v.set(0, 1, 0), r() * 4 * Math.PI); out.applyQuaternion(PS.q); }
      if (!s.newAngle) { PS.q.setFromAxisAngle(PS.v.set(1, 0, 0), s.angle[1]); out.applyQuaternion(PS.q); }   // ancien comportement (LL_PART_USE_NEW_ANGLE absent)
      out.applyQuaternion(s.wq).applyQuaternion(s.rot);
    } else if (s.pat === 'explode') {
      let l = 0, k = 0; do { out.set(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1); l = out.lengthSq(); } while ((l > 1 || l < 0.01) && ++k < 32);   // bornee : un generateur bloque ne fige pas la page
      if (l > 1 || l < 0.01) out.set(0, 1, 0); else out.normalize();
    }
    return out;
  }
  function psEmit(s, dt, now) {
    let first = s.t <= 0; s.t += dt;
    let du = s.t - s.lp;
    if (s.srcMax > 0 && s.startAge + s.t + du > s.srcMax) { s.dead = true; return; }
    const w = s.omega, wl = Math.hypot(w[0], w[1], w[2]);
    du = Math.min(Math.max(1, 10 * s.rate), du);
    const near = s.dist <= PS_NEAR ? 0 : (s.dist - PS_NEAR) / (PS_FAR - PS_NEAR);
    let guard = 0;
    while ((du > s.rate || first) && guard++ < 12) {
      if (wl > 0) { PS.q.setFromAxisAngle(PS.v.set(w[0] / wl, w[1] / wl, w[2] / wl), wl * s.rate); s.rot.multiply(PS.q); } else s.rot.identity();
      if (PS.count >= PS_MAX) { s.lp = s.t; break; }
      const soft = PS.count > 0.9 * PS_MAX ? (PS.count / PS_MAX - 0.9) * 9 : 0;
      for (let i = 0; i < s.count; i++) {
        if (s.n >= PS_SRC_MAX || PS.count >= PS_MAX) break;
        if (PS.rnd() < Math.max(soft, near)) continue;
        const g = psGroup(s.tex, s.add), pa = { s, g, p: new THREE.Vector3(), v: new THREE.Vector3(), a: new THREE.Vector3(), age: 0, off: new THREE.Vector3() };
        psDir(s, PS.w);
        const sp = s.speed[0] + PS.rnd() * (s.speed[1] - s.speed[0]);
        pa.p.copy(s.w);
        if (!s.follow && !s.tLin && s.radius > 0 && s.pat !== 'drop' && s.pat !== 'none') pa.p.addScaledVector(PS.w, s.radius * PS.sc);
        if (s.pat === 'drop' || s.pat === 'none') pa.v.set(0, 0, 0); else pa.v.copy(PS.w).multiplyScalar(sp * PS.sc);
        pa.a.set(s.accel[0], s.accel[1], s.accel[2]).applyQuaternion(PS.qm).multiplyScalar(PS.sc);
        pa.off.copy(pa.p).sub(s.w);
        g.list.push(pa); s.n++; PS.count++;
      }
      s.lp = s.t; du -= s.rate; first = false;   // comme first_run du viewer : une seule salve d'amorcage
    }
  }
  function psStep(dt, now) {
    if (!PS.src.length || cfg.oarParticles === false) return;
    const M = model && model.matrixWorld; if (!M) return;
    PS.sc = M.getMaxScaleOnAxis() || 1; PS.qm.setFromRotationMatrix(PS.m.copy(M).scale(PS.v.set(1 / PS.sc, 1 / PS.sc, 1 / PS.sc)));
    camera.updateMatrixWorld(); PS.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); PS.fr.setFromProjectionMatrix(PS.m);
    const still = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    for (const s of PS.src) {
      suitPos(s, M, s.w); if (s.sn) s.sn.getWorldQuaternion(s.wq).multiply(s.sq); else s.wq.set(s.q[0], s.q[1], s.q[2], s.q[3]).premultiply(PS.qm);   // 1.16.52 : sn : objet que la source suit
      if (s.target) s.tw.set(s.target[0], s.target[1], s.target[2]).applyMatrix4(M); else s.tw.copy(s.w);
      s.dist = s.w.distanceTo(camera.position);
      if (s.fx ? !fxOn(s.fx) : s.ff ? feuOff(s.ff) : s.feu && FEU.off) {   /* 1.16.44 : feu : sans script au clic, eteint par « tous les feux » */ if (s.t) { s.t = 0; s.lp = 0; s.rot.identity(); } s.dead = false; continue; }   // 1.16.41 : eteinte par un clic : plus de salve, les dernieres particules finissent leur vie
      if (s.dead || still || (s.sn ? !visibleUp(s.sn) : s.imp)) continue;
      const rr = Math.min(12, s.speed[1] * s.maxAge * PS.sc + s.radius * PS.sc + 1);
      if (s.dist > PS_FAR || (s.dist > PS_BACK && !PS.fr.intersectsSphere(PS.sp.set(s.w, rr)))) { s.lp = s.t > 0 ? s.t : 0; continue; }   // trop loin, ou hors champ au-dela de PS_BACK : pas de salve (pas de rattrapage au retour) ; 1.15.244 : en dessous de PS_BACK une source hors champ continue, sinon elle paraissait eteinte quand on se retourne
      psEmit(s, dt, now);
    }
    for (const g of PS.groups.values()) {
      const L = g.list; let k = 0;
      for (let i = 0; i < L.length; i++) {
        const pa = L[i], s = pa.s; pa.age += dt;
        if (pa.age > s.maxAge) { s.n--; PS.count--; continue; }
        const f = pa.age / s.maxAge;
        if (s.tLin) { pa.p.copy(s.w).lerp(s.tw, f); }
        else if (s.follow) { pa.p.copy(s.w).add(pa.off); }
        else {
          if (s.tPos) { const rem = Math.max(0.01, s.maxAge - (pa.age - dt)), step = Math.min(0.1, dt / rem) * 5; PS.v.copy(s.tw).sub(pa.p).divideScalar(rem); pa.v.multiplyScalar(1 - step).addScaledVector(PS.v, step); }
          pa.p.addScaledVector(pa.v, dt).addScaledVector(pa.a, 0.5 * dt * dt); pa.v.addScaledVector(pa.a, dt);
        }
        if (s.bounce && pa.p.y < s.w.y) { pa.p.y += -2 * (pa.p.y - s.w.y); pa.v.y *= -0.75; }
        const c0 = s.c0, c1 = s.c1, o = k * 4;
        if (s.iCol) { g.col.array[o] = c0[0] + (c1[0] - c0[0]) * f; g.col.array[o + 1] = c0[1] + (c1[1] - c0[1]) * f; g.col.array[o + 2] = c0[2] + (c1[2] - c0[2]) * f; g.col.array[o + 3] = c0[3] + (c1[3] - c0[3]) * f; }
        else { g.col.array[o] = c0[0]; g.col.array[o + 1] = c0[1]; g.col.array[o + 2] = c0[2]; g.col.array[o + 3] = c0[3]; }
        const sx = s.iScl ? s.s0[0] + (s.s1[0] - s.s0[0]) * f : s.s0[0], sy = s.iScl ? s.s0[1] + (s.s1[1] - s.s0[1]) * f : s.s0[1];
        g.siz.array[k * 2] = sx * PS.sc; g.siz.array[k * 2 + 1] = sy * PS.sc;
        g.off.array[k * 3] = pa.p.x; g.off.array[k * 3 + 1] = pa.p.y; g.off.array[k * 3 + 2] = pa.p.z;
        L[k++] = pa;
      }
      L.length = k; g.geo.instanceCount = k; g.mesh.visible = k > 0;
      if (k) { g.off.needsUpdate = g.col.needsUpdate = g.siz.needsUpdate = true; dirty = true; }
    }
  }

  // 1.16.52 : particules et lampes de l'OAR qui suivent leur objet (fumee d'echappement, phares) quand il est conduit, deplace, efface ou anime. Leurs fichiers ne donnent que des places : la source est rattachee
  // a l'objet la premiere fois qu'il bouge, d'apres sa pose d'origine : la partie du meme nom a cette place si le GLB l'a, sinon (partie invisible) l'objet de 12 m au plus dont la boite contient la source.
  // e.sn : objet, e.sl : place dans son repere, e.sq : rotation. Pose d'origine : extras.depuis (objet deplace puis exporte), sinon celle d'avant la premiere prise
  const SUIT = { t: 0, faits: new Map(), dep: [], a: null, b: null, n: -1, v: new THREE.Vector3(), m: new THREE.Matrix4() }, SUIT_MARGE = 0.2;
  const suitListe = () => [PS.src, oarLights];
  function origOf(n) {
    const d = n && n.userData && n.userData.depuis; if (Array.isArray(d) && d.length === 10 && d.every(Number.isFinite)) return { p: new THREE.Vector3(d[0], d[1], d[2]), q: new THREE.Quaternion(d[3], d[4], d[5], d[6]), s: new THREE.Vector3(d[7], d[8], d[9]) };
    return CARRY_ORIG.get(n);
  }
  function suitOrig(n) {   // matrice monde d'origine
    const k = KFM.by.get(n), o = origOf(n) || (k && k.bp && k.bq ? { p: k.bp, q: k.bq, s: n.scale } : null); if (!o) return n.matrixWorld.clone();
    const m = new THREE.Matrix4().compose(o.p, o.q, o.s); return n.parent ? m.premultiply(n.parent.matrixWorld) : m;
  }
  function suitNoms(L) {   // e.st : objet qui porte la partie du meme nom a la place de la source, ou null
    const N = new Map(), M = model.matrixWorld; for (const e of L) { e.st = null; if (!e.name) continue; if (!N.has(e.name)) N.set(e.name, []); N.get(e.name).push([e, new THREE.Vector3(e.p[0], e.p[1], e.p[2]).applyMatrix4(M)]); }
    if (!N.size) return; const cache = new Map(), w = new THREE.Vector3();
    model.traverse(o => { const c = N.get((o.userData && o.userData.name) || ''); if (!c) return; const top = carryNodeOf(o); if (!top || isImportedNode(top)) return; let m = cache.get(top); if (!m) cache.set(top, m = suitOrig(top).multiply(new THREE.Matrix4().copy(top.matrixWorld).invert())); w.setFromMatrixPosition(o.matrixWorld).applyMatrix4(m); for (const [e, p] of c) if (!e.st && w.distanceTo(p) < 0.06) e.st = top; });
  }
  function suitLie(n) {   // rattache a l'objet n les sources qui lui appartiennent
    if (!model || !n || isImportedNode(n)) return 0; n.updateWorldMatrix(true, true);
    const L = [].concat(...suitListe()).filter(e => !e.imp && e.sn !== n && e.p); if (!L.length) return 0;
    const O = suitOrig(n), inv = new THREE.Matrix4().copy(O).invert(), M = model.matrixWorld, bx = new THREE.Box3(), t = new THREE.Box3(), ni = new THREE.Matrix4().copy(n.matrixWorld).invert(), og = mergeOrig(), w = SUIT.v, sz = new THREE.Vector3(), sO = new THREE.Vector3(), qO = new THREE.Quaternion(), pO = new THREE.Vector3();
    n.traverse(o => { if (!o.isMesh) return; const g = (og && og.get(o)) || o.geometry; if (!g || !g.attributes || !g.attributes.position || !g.attributes.position.count) return; if (!g.boundingBox) g.computeBoundingBox(); bx.union(t.copy(g.boundingBox).applyMatrix4(SUIT.m.multiplyMatrices(ni, o.matrixWorld))); });
    O.decompose(pO, qO, sO); if (bx.isEmpty()) return 0; bx.getSize(sz).multiply(sO); const grand = Math.max(sz.x, sz.y, sz.z) > 12, vol = sz.x * sz.y * sz.z, k = SUIT_MARGE / (Math.min(Math.abs(sO.x), Math.abs(sO.y), Math.abs(sO.z)) || 1);
    const C = L.filter(e => bx.distanceToPoint(w.set(e.p[0], e.p[1], e.p[2]).applyMatrix4(M).applyMatrix4(inv)) <= k), neuf = C.filter(e => e.st === undefined || (e.st && !markLa(e.st))); if (neuf.length) suitNoms(neuf);
    let r = 0; const qi = qO.clone().invert();
    for (const e of C) {
      let a = false, b = false; if (e.st) for (let q = e.st; q; q = q.parent) if (q === n) a = true; if (e.st) for (let q = n; q; q = q.parent) if (q === e.st) b = true;
      if (e.st ? !(a || b) : grand || (e.sn && markLa(e.sn) && e.sv <= vol)) continue;
      e.sn = n; e.sv = vol; e.sl = new THREE.Vector3(e.p[0], e.p[1], e.p[2]).applyMatrix4(M).applyMatrix4(inv); e.sq = Array.isArray(e.q) ? qi.clone().multiply(new THREE.Quaternion().setFromRotationMatrix(SUIT.m.extractRotation(M))).multiply(new THREE.Quaternion(e.q[0], e.q[1], e.q[2], e.q[3])) : null; r++;
    }
    return r;
  }
  function suitPos(e, M, out) { if (e.sn) { if (markLa(e.sn)) return out.copy(e.sl).applyMatrix4(e.sn.matrixWorld); if (!e.imp) e.sn = null; } return out.set(e.p[0], e.p[1], e.p[2]).applyMatrix4(M); }
  function suitTick(now) {   // trois fois par seconde : les objets qui viennent de bouger, d'etre effaces, ou qui bougent seuls
    if (now - SUIT.t < 300 || !model || (!PS.src.length && !oarLights.length)) return; SUIT.t = now;
    if (PS.src.some(q => q.imp && !markLa(q.sn))) { for (const q of PS.src) if (q.imp && !markLa(q.sn)) delete q.sn.userData.partLu; PS.src = PS.src.filter(q => !q.imp || markLa(q.sn)); }   // objet importe efface du decor, tuile dechargee
    if (SUIT.a !== PS.src || SUIT.b !== oarLights || SUIT.n !== PS.src.length) { SUIT.a = PS.src; SUIT.b = oarLights; SUIT.n = PS.src.length; SUIT.faits.clear(); }
    let budget = 12; const F = SUIT.faits, fait = (cle, n) => { if (!n || F.get(cle) === n) return; F.set(cle, n); suitLie(n); budget--; };
    if (CARRY.node) { fait(CARRY.node, CARRY.node); for (const f of CARRY.follow) fait(f.n, f.n); }
    SUIT.dep = SUIT.dep.filter(markLa); for (const n of SUIT.dep) if (budget > 0) fait(n, n);
    for (const [r, n] of DELETED_NODES) if (budget > 0) fait(r, n);
    for (const r of OBJ_MOVED) { const n = F.get(r); if (budget <= 0) break; if (n && (n === 1 ? now - SUIT.r < 3000 : markLa(n))) continue; const x = objFind(r); budget--; if (x) { F.set(r, x); suitLie(x); } else { F.set(r, 1); SUIT.r = now; } }
    for (const e of KFM.list) if (budget > 0 && e.o && !e.door) fait(e.o, e.o);
  }
  // particules d'un objet a ecrire dans un GLB (extras.particles, places dans le repere voulu ; textures en data:)
  async function partOut(n, pos, rot) {
    n.updateWorldMatrix(true, true); suitLie(n); const L = [], T = {}, v = new THREE.Vector3(), q = new THREE.Quaternion(), r = x => Math.round(x * 1e5) / 1e5 + 0;
    for (const s of PS.src) {
      if (s.sn !== n || s.fx || !s.e || L.length >= 32) continue; pos(v.copy(s.sl)); rot(q.copy(s.sq)); const e = Object.assign({}, s.e, { position: v.toArray().map(r), rotation: q.toArray().map(r) }); delete e.uuid; delete e.target;
      if (s.tex && !T[s.tex]) try { const u = PS.imp.get(s.tex) || (PS.data ? PS.data[s.tex] : PS.base + s.tex), b = await (await fetch(u)).blob(); if (/^image\//.test(b.type) && b.size < 300000) T[s.tex] = await new Promise((ok, no) => { const f = new FileReader(); f.onload = () => ok(f.result); f.onerror = no; f.readAsDataURL(b); }); } catch (x) { console.log('[export] texture de particules', s.tex, x); }
      if (s.tex && !T[s.tex]) e.texture = null; L.push(e);
    }
    return L.length ? Object.assign({ particles: L }, Object.keys(T).length ? { particleTextures: T } : null) : null;
  }
  function partIn(o) {   // extras.particles d'un objet importe, ou d'une region exportee
    const u = o.userData, L = u && u.particles; if (!Array.isArray(L) || u.partLu) return; Object.defineProperty(u, 'partLu', { value: true, enumerable: false, configurable: true });
    const T = u.particleTextures && typeof u.particleTextures === 'object' ? u.particleTextures : {}; for (const k of Object.keys(T).slice(0, 16)) if (typeof T[k] === 'string' && /^data:image\/(png|jpeg|webp);base64,/.test(T[k]) && T[k].length < 450000 && !/[\/\\]|\.\./.test(k) && k.length <= PS_TEX_URL_MAX) PS.imp.set(k, T[k]);
    for (const e of L.slice(0, 32)) { if (PS.src.length >= PS_LIST_MAX) break; const s = psSource(e); if (!s) continue; s.imp = true; s.sn = o; s.sl = new THREE.Vector3(...s.p); s.sq = new THREE.Quaternion(...s.q); PS.src.push(s); }
  }
  function suitBind(root) { root.traverse(o => { if (!o.userData) return; if (o.userData.depuis) SUIT.dep.push(o); if (o.userData.particles) partIn(o); }); }
  function psTick(now) {
    suitTick(now);   // 1.16.52
    if (!PS.src.length) return;
    const dt = PS.last ? Math.min(0.1, (now - PS.last) / 1000) : 0; PS.last = now;
    if (dt > 0) psStep(dt, now);
  }
  // 1.15.269 : mouvements programmes des OAR (llSetKeyframedMotion). oar2glb pose extras.kfm = { d, k: [[t, x, y, z, qx, qy, qz, qw]...], c } sur le noeud du haut de
  // l'objet : un cycle de d secondes, dans le repere du noeud tel qu'il est dans le fichier (translation et rotation). Comme OpenSim (KeyframeMotion.cs, DoOnTimer) : position en
  // ligne droite et rotation en slerp d'une etape a l'autre, en boucle. Horloge du monde (Date.now) : tous les visiteurs voient l'objet a peu pres au meme endroit.
  // b : pose de base (celle du fichier, ou la derniere donnee par un visiteur, une remise a l'origine ou le reseau) ; l : derniere pose posee ici. Une pose qui n'est
  // plus l vient d'ailleurs : elle devient la base, et le mouvement reprend a partir de la. En main ou conduit : l'objet revient a sa base et ne bouge plus seul.
  // Exports et objets partages : toujours la base (kfmPose, kfmRest). Un objet dont le trajet depasse KFM_SOLIDE m se traverse (kfmLoin, meshCrossable), sauf Rendre solide.
  // 1.15.270 : collisions : jamais dans la grille de la region (elle garderait la pose du fichier) ; une petite grille par objet, refaite a sa pose affichee, seulement quand on
  // la consulte pres de lui (kfmGrid). Sept rayons serres pour les murs (une tige de 10 cm ne passe pas entre deux). Le sens des faces ne
  // compte pas (1.15.271) : convoar en ecrit une partie a l'envers, les ignorer laissait passer a travers la tete d'une pompe.
  const KFM_DIST = 300, KFM_SOLIDE = 0.5, KFM_MAX = 4096;
  const KFM = { list: [], ver: 0, by: new WeakMap(), m: new THREE.Matrix4(), fr: new THREE.Frustum(), sp: new THREE.Sphere(), bx: new THREE.Box3(), v: new THREE.Vector3(), w: new THREE.Vector3(), q: new THREE.Quaternion(), q2: new THREE.Quaternion() };
  function kfmBind(root) {
    const found = [];
    root.traverse(o => {
      const e = o.userData && o.userData.kfm;
      if (!e || !(e.d > 0) || !Array.isArray(e.k) || e.k.length < 2 || e.k.length > KFM_MAX || !e.k.every(a => Array.isArray(a) && a.length === 8 && a.every(Number.isFinite))) return;
      for (let q = o.parent; q; q = q.parent) if (found.some(f => f[0] === q)) return;
      found.push([o, e]);
    });
    if (!found.length) return;
    root.updateMatrixWorld(true);
    for (const [o, e] of found) {
      o.getWorldPosition(KFM.v); KFM.bx.setFromObject(o);
      const r = KFM.bx.isEmpty() ? 0 : KFM.bx.getBoundingSphere(KFM.sp).radius + KFM.sp.center.distanceTo(KFM.v);
      let a = [Infinity, Infinity, Infinity], z = [-Infinity, -Infinity, -Infinity];
      for (const k of e.k) for (let i = 0; i < 3; i++) { a[i] = Math.min(a[i], k[i + 1]); z[i] = Math.max(z[i], k[i + 1]); }
      o.traverse(c => { c.userData.spinning = true; });   // hors fusion, comme un objet qui tourne
      o.userData.kfmLoin = Math.hypot(z[0] - a[0], z[1] - a[1], z[2] - a[2]) > KFM_SOLIDE;
      const c = Array.isArray(e.c) && e.c.length === 3 && e.c.every(Number.isFinite) ? new THREE.Vector3(e.c[0], e.c[1], e.c[2]) : null;
      const s = { o, d: e.d, k: e.k, c, r, bp: o.position.clone(), bq: o.quaternion.clone(), lp: o.position.clone(), lq: o.quaternion.clone(), i: 0, s0: o.scale.x || 1, gm: new THREE.Matrix4(), ver: -1, grid: null };
      KFM.list.push(s); KFM.by.set(o, s);
    }
  }
  const KFM_RAYONS = [0, -0.08, 0.08, -0.16, 0.16, -0.25, 0.25];   // demi-largeur de l'avatar, sans trou plus large que 9 cm
  function kfmGrid(e, x, z) {   // grille de l'objet a sa pose du moment, ou null s'il est loin, cache, ou en main
    const n = e.o, d = e.door;
    if (d && (!doorsOn() || d.s !== (d.open ? d.d : 0))) return null;   // 1.15.272 : porte en mouvement, ou case decochee : on la traverse
    if (d) { const m = n.matrixWorld.elements; if (Math.hypot(m[12] - x, m[14] - z) > e.r * Math.max(1, n.scale.x / e.s0) + 6) return null; }
    for (let o = n; ; o = o.parent) { if (!o.visible || o === CARRY.node) return null; if (!o.parent) { if (o !== scene) return null; break; } }
    n.updateWorldMatrix(true, false);
    const M = n.matrixWorld.elements; if (Math.hypot(M[12] - x, M[14] - z) > e.r * Math.max(1, n.scale.x / e.s0) + 3) return null;
    if (e.grid && e.ver === KFM.ver && e.gm.equals(n.matrixWorld)) return e.grid;
    n.updateMatrixWorld(true); e.gm.copy(n.matrixWorld); e.ver = KFM.ver;
    return e.grid = buildCollisionGrid(n, 1, parseIgnore(cfg.walkIgnore));
  }
  function kfmGround(x, z, y0, b) {
    for (const l of [KFM.list, DOOR.nodes]) for (const e of l) { const G = kfmGrid(e, x, z); if (!G || !G.count) continue; const g = G.ground(x, z, y0); if (g !== null && (b === null || g > b)) b = g; }
    return b;
  }
  function kfmWall(x, y, z, dx, dz, dist, b) {
    for (const l of [KFM.list, DOOR.nodes]) for (const e of l) {
      const G = kfmGrid(e, x, z); if (!G || !G.count) continue;
      for (const k of KFM_RAYONS) { const h = G.wall(x - dz * k, y, z + dx * k, dx, dz, dist); if (h && (!b || h.t < b.t)) b = h; }
    }
    return b;
  }
  function kfmSync(e) {   // pose changee par quelqu'un d'autre que kfmTick : nouvelle base
    if (e.o.position.equals(e.lp) && e.o.quaternion.equals(e.lq)) return;
    e.bp.copy(e.o.position); e.bq.copy(e.o.quaternion); e.lp.copy(e.bp); e.lq.copy(e.bq);
  }
  function kfmRest(o) {   // l'objet revient a sa base (prise en main, pose recue du reseau)
    const e = KFM.by.get(o); if (!e) return;
    kfmSync(e); o.position.copy(e.bp); o.quaternion.copy(e.bq); e.lp.copy(o.position); e.lq.copy(o.quaternion); o.updateMatrix(); o.updateMatrixWorld(true);
  }
  function kfmPose(o) {   // pose a ecrire dans un export
    const e = KFM.by.get(o); if (!e) return o;
    kfmSync(e); return { position: e.bp, quaternion: e.bq };
  }
  function kfmReset() { for (const e of KFM.list) if (KFM.by.get(e.o) === e) kfmRest(e.o); dirty = true; }
  function kfmAt(e, t) {   // t : secondes dans le cycle ; KFM.v, KFM.q : deplacement et rotation depuis la base, dans son repere
    const K = e.k; let i = e.i;
    if (!(i < K.length - 1) || t < K[i][0]) i = 0;
    while (i < K.length - 2 && t >= K[i + 1][0]) i++;
    e.i = i;
    const a = K[i], b = K[i + 1], f = b[0] > a[0] ? Math.min(1, Math.max(0, (t - a[0]) / (b[0] - a[0]))) : 1;
    KFM.v.set(a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f);
    KFM.q.set(a[4], a[5], a[6], a[7]).slerp(KFM.q2.set(b[4], b[5], b[6], b[7]), f);
    if (e.c) KFM.v.add(e.c).sub(KFM.w.copy(e.c).applyQuaternion(KFM.q));   // pivot ailleurs qu'a l'origine du noeud
  }
  function kfmTick() {
    if (!KFM.list.length || cfg.oarKfm === false || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    camera.updateMatrixWorld(); KFM.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); KFM.fr.setFromProjectionMatrix(KFM.m);
    const now = Date.now() / 1000;
    for (let i = KFM.list.length - 1; i >= 0; i--) {
      const e = KFM.list[i], n = e.o;
      let o = n, vis = true, tenu = false, dans = false;
      for (; ; o = o.parent) { if (!o.visible) vis = false; if (o === CARRY.node) tenu = true; if (o !== n && KFM.by.has(o)) dans = true; if (!o.parent) break; }
      if (o !== scene || dans) { KFM.list.splice(i, 1); KFM.by.delete(n); continue; }   // modele remplace, tuile dechargee, morceau rattache a un objet qui bouge deja
      if (!vis || tenu) continue;
      kfmSync(e);
      n.getWorldPosition(KFM.w); const vu0 = KFM.fr.intersectsSphere(KFM.sp.set(KFM.w, e.r));
      kfmAt(e, now % e.d);
      KFM.v.applyQuaternion(e.bq).add(e.bp); KFM.w.copy(KFM.v); if (n.parent) n.parent.localToWorld(KFM.w);
      if (KFM.w.distanceTo(camera.position) - e.r > KFM_DIST && !vu0) continue;
      if (KFM.w.distanceTo(camera.position) - e.r > KFM_DIST || (!vu0 && !KFM.fr.intersectsSphere(KFM.sp.set(KFM.w, e.r)))) continue;
      KFM.q.premultiply(e.bq).normalize();
      if (KFM.v.equals(n.position) && KFM.q.equals(n.quaternion)) continue;
      n.position.copy(KFM.v); n.quaternion.copy(KFM.q); e.lp.copy(n.position); e.lq.copy(n.quaternion);
      n.updateMatrix(); dirty = true;
    }
  }
  // 1.15.272 : portes et tiroirs des OAR (NOM.doors.json, ecrit par oar2glb.py qui a joue leurs scripts ; repere du GLB brut). Une porte deplace une ou plusieurs parties (moves : trajet
  // rigide autour d'un pivot, axes du monde), retrouvees par leur nom et leur place comme les objets qui eclairent. Elle s'ouvre au clic (touch), au contact (bump), a l'approche (near) ou
  // quand l'avatar traverse une boite invisible (zones), et se referme seule apres close secondes. Fermee ou ouverte : solide la ou on la voit, meme si son nom est dans walkIgnore ;
  // en mouvement : on la traverse. Ses noeuds partagent la mecanique des mouvements programmes : pose de base (exports, objets pris), grille de collision a part.
  // Le salon partage l'etat (message door) : k : porte (nom et place de sa premiere partie), c : secondes avant la fermeture.
  const DOOR_MAX = 4096, DOOR_CLIC = 15, DOOR_BUMP = 0.6, DOOR_TOL = 0.01, DOOR_HOLD = 8;
  const DOOR = { list: [], byKey: new Map(), nodes: [], last: 0, t: 0, late: new Map(), sonsF: {}, sons: {}, v: new THREE.Vector3(), w: new THREE.Vector3(), q: new THREE.Quaternion(), q2: new THREE.Quaternion(), m: new THREE.Matrix4() };
  const PORTE_T = new WeakMap();   // noeud a cliquer -> porte (1.16.8 ; avant : son rang dans DOOR.list)
  const doorsOn = () => cfg.oarDoors !== false;
  function doorsSet(j) {
    const num = v => typeof v === 'number' && Number.isFinite(v), arr = (a, n) => Array.isArray(a) && a.length === n && a.every(num);
    const parts = a => (Array.isArray(a) ? a : []).filter(p => p && typeof p.n === 'string' && arr(p.p, 3)).slice(0, 400);
    for (const e of DOOR.nodes) { kfmRest(e.o); KFM.by.delete(e.o); delete e.o.userData.kfmLoin; delete e.o.userData.porte; }
    for (const d of DOOR.list) if (d.open && !d.ref) DOOR.late.set(d.key, d.end ? Math.max(0.5, (d.end - performance.now()) / 1000 - d.d) : 0);   // 1.16.8 : une porte du GLB peut deja etre ouverte quand doors.json arrive
    DOOR.list = []; DOOR.byKey.clear(); DOOR.nodes = []; DOOR.sons = Object.assign({}, DOOR.sonsF, j && j.sounds && typeof j.sounds === 'object' ? j.sounds : {}); const vj = /(\d+)\.(\d+)\.(\d+)/.exec(String((j && j.generator) || '')), neuf = !!vj && (vj[1] - 1 || vj[2] - 16 || vj[3] - 20) >= 0;   // 1.16.20 : doors.json refait par --doors-only : voir doorsFile
    for (const c of PORTES.values()) { if (c.d && c.d.open) DOOR.late.set(c.d.key, c.d.close); c.d = null; }   // 1.16.5 : reposees plus bas
    for (const d of (j && j.version === 1 && Array.isArray(j.doors) ? j.doors : []).slice(0, DOOR_MAX)) {
      if (!d || !num(d.d) || d.d <= 0) continue;
      const mv = (Array.isArray(d.moves) ? d.moves : []).slice(0, 64).map(m => ({ parts: parts(m && m.parts), c: m && m.c, k: m && m.k })).filter(m => m.parts.length && arr(m.c, 3) && Array.isArray(m.k) && m.k.length > 1 && m.k.length <= 256 && m.k.every(r => arr(r, 8)));
      if (!mv.length) continue;
      const e = { d: Math.min(30, d.d), mv, close: num(d.close) ? Math.min(600, Math.max(0.5, d.close)) : 0, touch: parts(d.touch), bump: d.bump === true,
        near: (Array.isArray(d.near) ? d.near : []).filter(n => n && arr(n.p, 3) && num(n.r)).map(n => ({ p: n.p, r: Math.min(96, n.r) })), zones: (Array.isArray(d.zones) ? d.zones : []).filter(z => z && arr(z.p, 3) && arr(z.q, 4) && arr(z.h, 3)),
        snd: doorSnd(d.snd), neuf, json: neuf, open: false, s: 0, end: 0, dedans: false, tient: false, renouv: 0, nodes: [], bx: new THREE.Box3(), bxOk: false };
      const p0 = mv[0].parts[0]; e.key = (p0.n.slice(0, 60) + '@' + p0.p.map(v => v.toFixed(2)).join(',')); if (DOOR.byKey.has(e.key)) e.key += '#' + DOOR.list.length;
      DOOR.byKey.set(e.key, e); DOOR.list.push(e);
    }
    if (model) {   // 1.16.8 : meme sans porte dans doors.json : celles du GLB se reposent
      const redo = MERGE.on; if (redo) mergeUndo();
      if (TL.on) { for (const t of TL.tiles) if (t.grp) doorsBind(t.grp); if (TL.moved) doorsBind(TL.moved); } else doorsBind(model);   // 1.16.55 : objets deplaces et importes compris
      if (redo) mergeBuild(model);
      if (DOOR.nodes.length) { if (TL.on) { for (const t of TL.tiles) if (t.grp && DOOR.nodes.some(e => { let q = e.o; while (q.parent && q !== t.grp) q = q.parent; return q === t.grp; })) tileRegrid(t); } else if (W.grid) W.grid = withSolids(buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore))); }
    }
    const nOar = DOOR.list.length; if (porteBindAll()) KFM.ver++;
    for (const [k, c] of DOOR.late) doorFar(k, true, c, true);
    dirty = true; return nOar;
  }
  // cherche les parties des portes dans scope (la region, ou le groupe d'une tuile), avant la fusion et la grille de collision
  function doorsBind(scope) {
    if (!model) return; doorsFile(scope); if (!DOOR.list.length) return;
    model.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), noms = new Map(), wp = new THREE.Vector3();
    scope.traverse(o => { const n = o.userData && o.userData.name; if (typeof n === 'string' && n) { let a = noms.get(n); if (!a) noms.set(n, a = []); a.push(o); } });
    const cherche = p => { let b = null, bd = DOOR_TOL; for (const o of noms.get(p.n) || []) { o.getWorldPosition(wp).applyMatrix4(inv); const d = Math.hypot(wp.x - p.p[0], wp.y - p.p[1], wp.z - p.p[2]); if (d <= bd) { bd = d; b = o; } } return b; };
    DOOR.list.forEach(d => {
      for (const p of d.touch) { const o = cherche(p); if (o) PORTE_T.set(o, d); }
      for (const m of d.mv) {
        const os = m.parts.map(cherche).filter(o => o && !KFM.by.has(o)), lot = new Set(os);
        for (const o of os) {
          let q = o.parent; while (q && !lot.has(q)) q = q.parent; if (q) continue;   // deja emmenee par un ancetre
          doorNode(o, m, d, inv);
        }
      }
    });
  }
  function doorNode(o, m, d, inv) {   // o suit le mouvement m (pivot m.c, etapes m.k, repere de la region) de la porte d
    // trajet dans le repere du noeud (translation, rotation), comme extras.kfm : pivot c, deplacement et rotation a chaque etape
    const wp = new THREE.Vector3();
    o.updateWorldMatrix(true, false); DOOR.m.multiplyMatrices(inv, o.matrixWorld);
    const p0 = new THREE.Vector3(), q0 = new THREE.Quaternion(), s0 = new THREE.Vector3(); DOOR.m.decompose(p0, q0, s0); const qi = q0.clone().invert();
    let ech = 1; if (o.parent) { DOOR.m.multiplyMatrices(inv, o.parent.matrixWorld); ech = Math.hypot(DOOR.m.elements[0], DOOR.m.elements[1], DOOR.m.elements[2]) || 1; }
    const k = m.k.map(r => { const v = new THREE.Vector3(r[1], r[2], r[3]).applyQuaternion(qi).divideScalar(ech), a = new THREE.Vector3(r[4], r[5], r[6]).applyQuaternion(qi); return [r[0], v.x, v.y, v.z, a.x, a.y, a.z, r[7]]; });
    const c = new THREE.Vector3(m.c[0], m.c[1], m.c[2]).sub(p0).applyQuaternion(qi).divideScalar(ech);
    o.getWorldPosition(wp); KFM.bx.setFromObject(o); const r = KFM.bx.isEmpty() ? 0 : KFM.bx.getBoundingSphere(KFM.sp).radius + KFM.sp.center.distanceTo(wp);
    o.traverse(x => { x.userData.spinning = true; }); o.userData.kfmLoin = false; o.userData.porte = true;
    if (!d.ref && !d.nodes.length) d.loc = doorLoc(d, p0, qi, false);   // pour l'ecrire dans un export
    return doorEntry(o, k, c, d, r);
  }
  function doorEntry(o, k, c, d, r) {
    const e = { o, k, c, d: d.d, r, bp: o.position.clone(), bq: o.quaternion.clone(), lp: o.position.clone(), lq: o.quaternion.clone(), i: 0, s0: o.scale.x || 1, gm: new THREE.Matrix4(), ver: -1, grid: null, door: d };
    DOOR.nodes.push(e); KFM.by.set(o, e); d.nodes.push(e); if (d.s > 0) doorPose(e, d.s);
    return e;
  }
  // approche et zones d'une porte : du repere de la region vers celui de son premier noeud (p0, qi : inverse de sa rotation), ou l'inverse
  function doorLoc(x, p0, q, sens) {
    const pt = p => { const v = new THREE.Vector3(p[0], p[1], p[2]); return (sens ? v.applyQuaternion(q).add(p0) : v.sub(p0).applyQuaternion(q)).toArray(); };
    return { near: x.near.map(n => ({ p: pt(n.p), r: n.r })), zones: x.zones.map(z => ({ p: pt(z.p), q: q.clone().multiply(new THREE.Quaternion(z.q[0], z.q[1], z.q[2], z.q[3])).normalize().toArray(), h: z.h })) };
  }
  // 1.16.8 : portes ecrites dans le GLB (extras.oarDoor sur les noeuds, par oar2glb.py ou par un export) : { k : porte, d : duree, m : { c, s } : mouvement du noeud dans son repere, t : a cliquer,
  // et sur le premier noeud close, snd, bump, near, zones }. Elles passent devant celles de doors.json (meme cle) : un objet deplace, exporte ou mis en tuiles garde sa porte.
  function doorsFile(scope) {
    const L = []; scope.traverse(o => { const x = o.userData && o.userData.oarDoor; if (x && typeof x === 'object' && typeof x.k === 'string' && x.k && x.k.length <= 160 && !KFM.by.has(o)) L.push([o, x]); });
    if (!L.length) return;
    const num = v => typeof v === 'number' && Number.isFinite(v), arr = (a, n) => Array.isArray(a) && a.length === n && a.every(num);
    model.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3();
    // 1.16.20 : un doors.json d'une 1.16.20 ou plus recente (--doors-only) corrige les portes ecrites dans un GLB plus ancien : ses bruits, et son mouvement si la porte n'a pas ete deplacee
    for (const [o, x] of L) {
      const d = DOOR.byKey.get(x.k); if (!d || !d.json || !x.m) continue;
      o.getWorldPosition(wp).applyMatrix4(inv); if (!d.mv.some(m => m.parts.some(p => p.n === o.userData.name && Math.hypot(wp.x - p.p[0], wp.y - p.p[1], wp.z - p.p[2]) <= DOOR_TOL))) d.json = false;
    }
    for (const [o, x] of L) {
      let d = DOOR.byKey.get(x.k); if (d && d.json) continue;
      if (!d) {
        if (DOOR.list.length >= DOOR_MAX || !(x.d > 0)) continue;
        d = { d: Math.min(30, x.d), mv: [], close: 0, touch: [], bump: false, near: [], zones: [], snd: null, open: false, s: 0, end: 0, dedans: false, tient: false, renouv: 0, nodes: [], bx: new THREE.Box3(), bxOk: false, key: x.k };
        DOOR.byKey.set(x.k, d); DOOR.list.push(d);
        if (DOOR.late.has(x.k)) { doorSet(d, true, DOOR.late.get(x.k), true); DOOR.late.delete(x.k); }
      }
      if (!d.file) { d.file = true; d.mv = []; d.touch = []; d.near = []; d.zones = []; }   // le GLB passe devant doors.json
      if (x.t === 1) PORTE_T.set(o, d);
      const m = x.m; if (!m || typeof m !== 'object' || !arr(m.c, 3) || !Array.isArray(m.s) || m.s.length < 2 || m.s.length > 256 || !m.s.every(r => arr(r, 8))) continue;
      if (KFM.by.has(o)) continue;
      if (x.close > 0) d.close = Math.min(600, Math.max(0.5, x.close)); if (x.bump === true) d.bump = true; if (x.snd && !d.neuf) d.snd = doorSnd(x.snd) || d.snd;
      const near = (Array.isArray(x.near) ? x.near : []).filter(n => n && arr(n.p, 3) && num(n.r)).map(n => ({ p: n.p, r: Math.min(96, n.r) })), zn = (Array.isArray(x.zones) ? x.zones : []).filter(z => z && arr(z.p, 3) && arr(z.q, 4) && arr(z.h, 3));
      if (near.length || zn.length) { DOOR.m.multiplyMatrices(inv, o.matrixWorld); const p0 = new THREE.Vector3(), q0 = new THREE.Quaternion(); DOOR.m.decompose(p0, q0, new THREE.Vector3()); const l = doorLoc({ near, zones: zn }, p0, q0, true); d.near = l.near; d.zones = l.zones; }
      o.getWorldPosition(wp); KFM.bx.setFromObject(o); const r = KFM.bx.isEmpty() ? 0 : KFM.bx.getBoundingSphere(KFM.sp).radius + KFM.sp.center.distanceTo(wp);
      o.traverse(q => { q.userData.spinning = true; }); o.userData.kfmLoin = false; o.userData.porte = true;
      doorEntry(o, m.s, new THREE.Vector3(m.c[0], m.c[1], m.c[2]), d, r);
    }
  }
  // sons des portes ecrits dans l'en-tete du GLB ou d'une tuile (asset.extras.doorSounds)
  function doorsSons(asset) { const s = asset && asset.extras && asset.extras.doorSounds; if (s && typeof s === 'object') { Object.assign(DOOR.sonsF, s); DOOR.sons = Object.assign({}, s, DOOR.sons); } }
  // porte de doors.json (ou d'un export precedent) a ecrire sur un noeud exporte : extras.oarDoor, ou null si le noeud n'en porte pas
  function doorOut(o) {
    const e = KFM.by.get(o), d = e && e.door && !e.door.ref ? e.door : null, t = PORTE_T.get(o); if (!d && !t) return null;
    const a = (v, n) => v.map(x => { const y = Number(x.toFixed(n)); return y === 0 ? 0 : y; }), q = d || t, x = { k: q.key, d: q.d };
    if (d) {
      x.m = { c: a(e.c ? e.c.toArray() : [0, 0, 0], 5), s: e.k.map(r => a(r, 6)) };
      if (d.nodes[0] === e) {
        if (d.close > 0) x.close = d.close; if (d.bump) x.bump = true; if (d.snd) { x.snd = {}; for (const k of ['open', 'close']) if (d.snd[k]) x.snd[k] = d.snd[k]; }
        const f = o.userData.oarDoor, l = f && f.m ? { near: f.near || [], zones: f.zones || [] } : d.loc || { near: [], zones: [] };
        if (l.near.length) x.near = l.near.map(n => ({ p: a(n.p, 4), r: n.r })); if (l.zones.length) x.zones = l.zones.map(z => ({ p: a(z.p, 4), q: a(z.q, 6), h: z.h }));
      }
    }
    if (t === q) x.t = 1; return x;
  }
  // 1.16.55 : export d'un objet (writeGLB, qui aplatit tout) : chaque battant et chaque partie a cliquer porte sa porte (userData.porteX), copiee avec le clone ; les portes ouvertes sont refermees le temps
  // de la copie. Celles du createur deviennent des portes du fichier (extras.oarDoor), qui ne citent aucune reference ; portes liees : une seule. Rend de quoi tout remettre
  function doorMark(root) {
    const L = [], O = [], a = (v, n) => v.map(x => Number(x.toFixed(n)) + 0), s = new THREE.Vector3();
    root.traverse(o => {
      const e = KFM.by.get(o), d = e && e.door; let x = null;
      if (d && d.s > 0) O.push(e);
      if (d && d.ref) { x = { k: d.lien ? 'l' + d.lien : 'r' + d.ref.slice(-60), d: d.d, m: { c: a(e.c ? e.c.toArray() : [0, 0, 0], 5), s: e.k.map(r => a(r, 6)) }, t: 1 }; if (d.close > 0) x.close = d.close; if (d.snd) x.snd = { open: d.snd.open, close: d.snd.close }; }
      else x = doorOut(o);
      if (x) L.push([o, x]);
    });
    for (const [o, x] of L) o.userData.porteX = { x, e: o.parent ? o.parent.getWorldScale(s).x || 1 : 1 };
    for (const e of O) doorPose(e, 0);
    return { n: L.length, fin: () => { for (const [o] of L) delete o.userData.porteX; for (const e of O) doorPose(e, e.door.s); } };
  }
  // objet importe : ses portes lui sont propres (deux copies du meme fichier ne s'ouvrent pas ensemble), sous le meme nom chez tous
  function doorsImport(grp, ref, asset) {
    let k = 0; doorsSons(asset); grp.traverse(o => { const x = o.userData && o.userData.oarDoor; if (x && typeof x === 'object' && typeof x.k === 'string') { x.k = 'i:' + ref.slice(-70) + ':' + x.k.replace(/^i:.*:/, '').slice(-80); k++; } });
    if (k) { forceMerge(() => doorsFile(grp)); KFM.ver++; } return k;
  }
  function doorExtras(J, n, x) {   // ecrit x sur le noeud n du fichier J, et les sons qu'il cite dans son en-tete
    if (!x) return; if (!n.extras) n.extras = {}; n.extras.oarDoor = x;
    for (const k of ['open', 'close']) { const s = x.snd && x.snd[k] && x.snd[k][0]; if (!s || typeof DOOR.sons[s] !== 'string') continue; if (!J.asset) J.asset = { version: '2.0' }; if (!J.asset.extras) J.asset.extras = {}; if (!J.asset.extras.doorSounds) J.asset.extras.doorSounds = {}; J.asset.extras.doorSounds[s] = DOOR.sons[s]; }
  }
  // 1.16.5 : portes du createur (« Rendre ouvrable ») : une partie sans script s'ouvre comme une porte de l'OAR. Reglage v = [genre (0 gonds, 1 coulissante), cote des gonds ou de la
  // glissade (-1, 1, le long de la largeur du battant), sens de rotation (-1, 1), angle en degres, secondes avant fermeture (0 : reste ouverte), numero commun (portes liees, 0 : seule),
  // bruit (0 ou 1 ; 1.16.6, absent : 1), charniere : decalage en cm le long de la largeur et de l'epaisseur (1.16.54, absents : 0)] ;
  // p : references des parties qui suivent le battant (poignee, vitre). La geometrie du battant donne la largeur, l'epaisseur et la verticale : le meme reglage donne le meme mouvement partout.
  const PORTES = new Map(), PORTE_DE = new WeakMap(), PORTE_FILE = new Map(), PORTE_OFF = new Set();   // ref -> { v, p, d } ; noeud -> porte ; ref -> reglage lu dans le fichier (extras.door) ; portes retirees
  const PORTE_MAX = 6, PORTE_EP = 1.2;   // m : largeur et epaisseur au plus d'un battant (hauteur : 12)
  function porteV(v) {
    if (!Array.isArray(v) || ![6, 7, 9].includes(v.length) || !v.every(Number.isFinite)) return null;
    const s = x => x < 0 ? -1 : 1; return [v[0] ? 1 : 0, s(v[1]), s(v[2]), Math.min(180, Math.max(10, Math.round(v[3]))), Math.min(600, Math.max(0, Math.round(v[4]))), Math.max(0, Math.round(v[5])), v.length < 7 || v[6] ? 1 : 0, ...(v[7] || v[8] ? [v[7], v[8]].map(x => Math.min(300, Math.max(-300, Math.round(x)))) : [])];
  }
  function porteBox(n) {   // boite de n dans son propre repere : axes de la verticale (u), de la largeur (w) et de l'epaisseur (e), tailles en metres ; null si vide
    n.updateWorldMatrix(true, true);
    const inv = new THREE.Matrix4().copy(n.matrixWorld).invert(), b = new THREE.Box3(), x = new THREE.Box3(), m = new THREE.Matrix4();
    const O = mergeOrig();   // objet fusionne : sa geometrie d'origine
    n.traverse(o => { const g = o.isMesh && ((O && O.get(o)) || o.geometry); if (!g || !g.attributes || !g.attributes.position || !g.attributes.position.count) return; if (!g.boundingBox) g.computeBoundingBox(); b.union(x.copy(g.boundingBox).applyMatrix4(m.multiplyMatrices(inv, o.matrixWorld))); });
    if (b.isEmpty()) return null;
    const ax = [0, 1, 2].map(i => new THREE.Vector3().setFromMatrixColumn(n.matrixWorld, i)), lo = b.min.toArray(), hi = b.max.toArray(), t = ax.map((a, i) => a.length() * (hi[i] - lo[i]));
    const dir = ax.map(a => a.clone().normalize()), u = [0, 1, 2].reduce((p, i) => Math.abs(dir[i].y) > Math.abs(dir[p].y) + 1e-6 ? i : p, 0), r = [0, 1, 2].filter(i => i !== u);
    const w = t[r[0]] >= t[r[1]] ? r[0] : r[1], ep = w === r[0] ? r[1] : r[0];
    return { lo, hi, dir, u, w, ep, t };
  }
  const porteOk = b => !!b && b.t[b.w] <= PORTE_MAX && b.t[b.ep] <= PORTE_EP && b.t[b.u] <= 12 && b.t[b.w] > 0.05 && b.t[b.u] > 0.2;
  function porteMove(n, v, inv) {   // mouvement dans le repere de la region, battant a sa place fermee
    const b = porteBox(n); if (!b) return null;
    const m = new THREE.Matrix4().multiplyMatrices(inv, n.matrixWorld), c = [0, 1, 2].map(i => (b.lo[i] + b.hi[i]) / 2); c[b.w] = v[1] > 0 ? b.hi[b.w] : b.lo[b.w];
    if (!v[0] && v.length > 8) for (const [i, d] of [[b.w, v[7]], [b.ep, v[8]]]) c[i] += d / 100 * (b.hi[i] - b.lo[i]) / (b.t[i] || 1);
    const col = i => new THREE.Vector3().setFromMatrixColumn(m, i), piv = new THREE.Vector3(c[0], c[1], c[2]).applyMatrix4(m);
    if (v[0]) { const g = col(b.w).multiplyScalar(v[1] * (b.hi[b.w] - b.lo[b.w]) * 0.95); return { c: piv.toArray(), k: [[0, 0, 0, 0, 0, 0, 0, 1], [PORTE_S, g.x, g.y, g.z, 0, 0, 0, 1]] }; }
    const up = col(b.u).normalize(); if (up.y < 0) up.negate();
    const q = new THREE.Quaternion().setFromAxisAngle(up, v[2] * v[3] * Math.PI / 180);
    return { c: piv.toArray(), k: [[0, 0, 0, 0, 0, 0, 0, 1], [PORTE_S, 0, 0, 0, q.x, q.y, q.z, q.w]] };
  }
  const PORTE_S = 0.9;   // duree de l'ouverture
  // 1.16.54 : battant modele de biais dans son repere (portiere dessinee ouverte) : sa vraie direction et sa vraie charniere, tirees de ses faces. cote : v[1]. Rend { c : decalage de la charniere [cm, cm], d : de la
  // charniere vers l'autre bord (monde, a plat) }
  function porteTrace(n, b, cote) {
    const L = b.dir[b.w].clone().multiplyScalar(-cote), droit = { c: [0, 0], d: L.setY(0).normalize() };
    const inv = new THREE.Matrix4().copy(n.matrixWorld).invert(), m = new THREE.Matrix4(), O = mergeOrig(), P = [], T = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], N = new THREE.Vector3(), E = new THREE.Vector3();
    const ech = [0, 1, 2].map(i => b.t[i] / ((b.hi[i] - b.lo[i]) || 1)), mil = [0, 1, 2].map(i => (b.lo[i] + b.hi[i]) / 2);
    n.traverse(o => {
      const g = o.isMesh && ((O && O.get(o)) || o.geometry), a = g && g.attributes && g.attributes.position; if (!a) return; m.multiplyMatrices(inv, o.matrixWorld);
      const ix = g.index, k = ix ? ix.count : a.count, pas = 3 * Math.max(1, Math.ceil(k / 300000));
      for (let i = 0; i + 2 < k; i += pas) {
        for (let j = 0; j < 3; j++) { T[j].fromBufferAttribute(a, ix ? ix.getX(i + j) : i + j).applyMatrix4(m); T[j].set((T[j].getComponent(0) - mil[0]) * ech[0], (T[j].getComponent(1) - mil[1]) * ech[1], (T[j].getComponent(2) - mil[2]) * ech[2]); }
        const s = N.subVectors(T[1], T[0]).cross(E.subVectors(T[2], T[0])).length(); if (s > 0) for (const t of T) P.push([t.getComponent(b.w), t.getComponent(b.ep), s]);
      }
    });
    let S = 0, x = 0, y = 0; for (const p of P) { S += p[2]; x += p[0] * p[2]; y += p[1] * p[2]; } if (!S) return droit; x /= S; y /= S;
    let xx = 0, yy = 0, xy = 0; for (const p of P) { const u = p[0] - x, v = p[1] - y; xx += u * u * p[2]; yy += v * v * p[2]; xy += u * v * p[2]; }
    const a = 0.5 * Math.atan2(2 * xy, xx - yy), h = Math.hypot((xx - yy) / 2, xy), s = (xx + yy) / 2; if (Math.abs(a) < 12 * Math.PI / 180 || s + h < 5 * (s - h)) return droit;   // droit, ou trop epais pour en juger
    const ca = Math.cos(a), sa = Math.sin(a); let t0 = 1e9, t1 = -1e9; for (const p of P) { const t = p[0] * ca + p[1] * sa; t0 = Math.min(t0, t); t1 = Math.max(t1, t); }
    const bout = cote > 0 ? t1 : t0, marge = (t1 - t0) * 0.06; let q = 0, qs = 0; for (const p of P) if (Math.abs(p[0] * ca + p[1] * sa - bout) <= marge) { q += p[2]; qs += p[2] * (p[1] * ca - p[0] * sa); } const l = q ? qs / q : 0;
    const w = bout * ca - l * sa, e = bout * sa + l * ca, d = b.dir[b.w].clone().multiplyScalar(-cote * ca).addScaledVector(b.dir[b.ep], -cote * sa).setY(0).normalize();
    return { c: [Math.round((w - cote * b.t[b.w] / 2) * 100), Math.round(e * 100)], d };
  }
  // l'objet dont n est une portiere : vehicule, ou objet de la taille d'une voiture ; null sinon
  function porteAuto(n) {
    const top = pilTop(n); if (!top || top === n) return null; const vh = vehOf(top); if (vh) return { top, vh };
    const s = nodeBox(top, new THREE.Box3()).getSize(new THREE.Vector3()), l = Math.max(s.x, s.z); return s.y >= 0.8 && s.y <= 2.8 && l >= 2.5 && l <= 9 ? { top, vh: null } : null;
  }
  const PORTE_AV = new Map();   // ref -> places du fichier, avant que la page ne referme la portiere
  function portePlace(L) { forceMerge(() => { for (const m of L) { const o = objFind(m.ref); if (o && TL.on) partAdopt(m.ref, o, true); objApply(m); } }); }
  // tourne la place fermee autour de la charniere : a degres vers la fermeture ; rend les places d'avant et d'apres
  function porteTourne(d, n, v, a) {
    const m = porteMove(n, v, new THREE.Matrix4().copy(model.matrixWorld).invert()), b = porteBox(n), up = b.dir[b.u].clone(); if (up.y < 0) up.negate();
    const piv = new THREE.Vector3(...m.c).applyMatrix4(model.matrixWorld), q = new THREE.Quaternion().setFromAxisAngle(up, -v[2] * a * Math.PI / 180), V = new Map(), av = [], ap = [];
    for (const o of d) { const r = objRef(o); if (r && !V.has(r)) V.set(r, o); }
    for (const [ref, o] of V) {
      o.updateWorldMatrix(true, false); const p = o.getWorldPosition(new THREE.Vector3()), r = o.getWorldQuaternion(new THREE.Quaternion()), o0 = CARRY_ORIG.get(o), s = o0 && o0.s.x > 0 ? Math.round(o.scale.x / o0.s.x * 1000) / 1000 : 1;
      av.push({ ref, p: p.toArray(), q: r.toArray(), s }); p.sub(piv).applyQuaternion(q).add(piv); r.premultiply(q); ap.push({ ref, p: p.toArray().map(r4), q: r.toArray().map(r4), s });
    }
    return { av, ap };
  }
  // places a envoyer : le serveur en prend 25 par seconde et par visiteur : une a la fois, la derniere de chaque partie ; puis le reglage de la porte
  const PENV = { m: new Map(), r: new Set(), tm: 0 };
  function porteEnvoi(L, ref) {
    for (const m of L) { PENV.m.set(m.ref, m); mien(m.ref, 'pos'); } if (ref) PENV.r.add(ref); if (PENV.tm) return;
    const pas = () => { PENV.tm = 0; const e = PENV.m.entries().next().value; if (e) { PENV.m.delete(e[0]); if (wsOK()) P.ws.send(JSON.stringify(Object.assign({ t: 'obj' }, e[1]))); PENV.tm = setTimeout(pas, 60); return; } for (const r of PENV.r) porteSend(r); PENV.r.clear(); }; pas();
  }
  // noeuds les plus hauts des references voulues (S), en un seul parcours de root
  function porteIndex(root, S) {
    const I = new Map(); if (!root) return I; for (const r of S) if (r.endsWith(OWN)) ownWake(r, TL.on ? root : null);
    const M = refTable(); root.traverse(o => { if (o === root || (o.userData && o.userData.wrapper)) return; const r = objRefT(o, M); if (!r || !S.has(r)) return; let l = I.get(r); if (!l) I.set(r, l = []); for (let q = o.parent; q; q = q.parent) if (l.includes(q)) return; l.push(o); });
    return I;
  }
  const porteRefs = L => { const S = new Set(); for (const r of L) { S.add(r); const c = PORTES.get(r); if (c) for (const q of c.p) S.add(q); } return S; };
  // pose la porte ref sur ses noeuds presents (copies comprises) ; rend le nombre de battants. A appeler hors fusion (forceMerge)
  function porteBind(ref, I) {
    const P0 = PORTES.get(ref); if (!P0 || !model) return 0;
    const L0 = I.get(ref) || []; if (!L0.length) return 0;
    if (!P0.d) {
      const key = 'r:' + ref.slice(-150);
      P0.d = { d: PORTE_S, mv: [], close: P0.v[4], touch: [], bump: false, near: [], zones: [], open: false, s: 0, end: 0, dedans: false, tient: false, renouv: 0, nodes: [], bx: new THREE.Box3(), bxOk: false, key, ref };
      if (DOOR.late.has(key)) { doorSet(P0.d, true, DOOR.late.get(key), true); DOOR.late.delete(key); }
    }
    const d = P0.d; d.close = P0.v[4]; d.lien = P0.v[5]; d.slide = P0.v[0] === 1; d.snd = P0.v[6] ? { open: ['', 0.5], close: ['', 0.5] } : null; DOOR.byKey.set(d.key, d); if (!DOOR.list.includes(d)) DOOR.list.push(d);
    model.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), a = new THREE.Vector3(), b = new THREE.Vector3(); let k = 0;
    const suite = P0.p.map(r => I.get(r) || []);
    if (!d.bat) d.bat = new WeakSet();   // 1.16.55 : ses battants ; leur reference change si on importe un objet de meme nom
    for (const n of L0) {
      if (KFM.by.has(n)) { if (PORTE_DE.get(n) === d) k++; continue; }
      const m = porteMove(n, P0.v, inv); if (!m) continue;
      n.getWorldPosition(a);
      const L = [n]; for (const s of suite) { let q = null, qd = 12; for (const o of s) { if (KFM.by.has(o)) continue; const dd = o.getWorldPosition(b).distanceTo(a); if (dd < qd) { qd = dd; q = o; } } if (q) L.push(q); }   // la copie la plus proche
      for (const o of L) { let q = o.parent; while (q && !L.includes(q)) q = q.parent; if (!q) { doorNode(o, m, d, inv); o.userData.porteC = true; } PORTE_DE.set(o, d); }
      d.bat.add(n); k++;
    }
    return k;
  }
  function porteUnbind(ref) {
    const P0 = PORTES.get(ref), d = P0 && P0.d; if (!d) return;
    d.open = false; d.s = 0;
    for (const e of d.nodes) { kfmRest(e.o); KFM.by.delete(e.o); e.o.traverse(x => { if (!SPIN.list.some(z => z.o === x)) delete x.userData.spinning; }); delete e.o.userData.kfmLoin; delete e.o.userData.porte; delete e.o.userData.porteC; }
    const I = porteIndex(TL.on ? TL.root : model, porteRefs([ref]));
    DOOR.nodes = DOOR.nodes.filter(e => e.door !== d); d.nodes = []; DOOR.list = DOOR.list.filter(x => x !== d); DOOR.byKey.delete(d.key);
    for (const l of I.values()) for (const n of l) if (PORTE_DE.get(n) === d) PORTE_DE.delete(n);
    P0.d = null;
  }
  function porteSet(ref, v, p) {   // v null : la porte redevient une partie ordinaire
    const old = PORTES.get(ref);
    forceMerge(() => {
      if (old) { porteUnbind(ref); PORTES.delete(ref); }
      if (!v) { PORTE_OFF.add(ref); return; }
      PORTE_OFF.delete(ref); for (const r of [ref, ...p]) if (forceOf(r) === 'ghost') forceSet(r, '');   // une porte arrete l'avatar
      PORTES.set(ref, { v, p, d: null }); porteBind(ref, porteIndex(TL.on ? TL.root : model, porteRefs([ref])));
    });
    KFM.ver++; const R = old ? [...new Set([ref, ...p, ...old.p])] : [ref, ...p];
    return R;
  }
  function porteApply(ref, v, p) {   // venue du serveur
    if (typeof ref !== 'string' || !ref || ref.length > 300) return;
    v = v === null ? null : porteV(v); p = (Array.isArray(p) ? p : []).filter(r => typeof r === 'string' && r && r.length <= 300).slice(0, 30);
    const pose = () => { const R = porteSet(ref, v, p); for (const r of R) regridLater(r); const c = PORTES.get(ref); return !v || !!(c && c.d && c.d.nodes.length); };
    if (!pose() && !TL.on) objLater('p:' + ref, () => { const c = PORTES.get(ref); if (!c) return true; let k = 0; forceMerge(() => { k = porteBind(ref, porteIndex(model, porteRefs([ref]))); }); if (k) regridRef(ref); return k > 0; });
    modsChanged();
  }
  function porteSend(ref) { mien(ref, 'door'); const c = PORTES.get(ref); crSync(); if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objdoor', ref, v: c ? c.v : null, p: c ? c.p : [], file: PORTE_FILE.has(ref) })); }   // file : porte ecrite dans le fichier : son retrait doit etre retenu aussi
  // extras.door ecrit par un export : { g : numero de la porte dans le fichier, v : reglage sur le battant seulement }
  function porteFromFile(root) {
    if (!root) return; const G = new Map();
    root.traverse(o => { const x = o.userData && o.userData.door; if (!x || typeof x !== 'object' || !Number.isFinite(x.g)) return; if (!G.has(x.g)) G.set(x.g, { v: null, n: null, p: [] }); const e = G.get(x.g), v = porteV(x.v); if (v && !e.v) { e.v = v; e.n = o; } else e.p.push(o); });
    if (!G.size) return; const M = refTable();
    for (const e of G.values()) { const r = e.v && objRefT(e.n, M); if (!r) continue; const p = e.p.map(o => objRefT(o, M)).filter(Boolean); PORTE_FILE.set(r, JSON.stringify([e.v, p])); if (!PORTES.has(r) && !PORTE_OFF.has(r)) PORTES.set(r, { v: e.v, p, d: null }); }
  }
  function porteBindAll(root) {   // root : une tuile qui arrive, sinon toute la region
    if (!PORTES.size || !model) return 0;
    const I = porteIndex(root || (TL.on ? TL.root : model), porteRefs(PORTES.keys())); let k = 0;
    if ([...I.keys()].some(r => PORTES.has(r))) forceMerge(() => { for (const r of PORTES.keys()) k += porteBind(r, I); });
    return k;
  }
  // etat a ecrire dans un export : pour chaque noeud, null ou { g, v } ; num : numeros des portes dans ce fichier
  function porteOut(o, num) { const d = PORTE_DE.get(o); if (!d || !PORTES.has(d.ref)) return null; if (!num.has(d)) num.set(d, num.size); const x = { g: num.get(d) }; if (d.bat.has(o)) x.v = PORTES.get(d.ref).v; return x; }
  function porteExtras(n, x) { if (x) { if (!n.extras) n.extras = {}; n.extras.door = x; } else if (n.extras && n.extras.door !== undefined) delete n.extras.door; }
  // reglage courant d'une partie, pour la bulle : null si elle ne peut pas etre une porte, sinon { on, v }
  function porteRef(n) { const d = PORTE_DE.get(n); return d ? d.ref : ''; }
  let PORTE_UI = null, PORTE_LAST = '', PORTE_PREV = '';
  const porteAutre = r => { const x = r === PORTE_LAST ? PORTE_PREV : PORTE_LAST; return x !== r && PORTES.has(x) ? x : ''; };   // la porte reglee juste avant celle-ci (Relier)
  function porteState(n, g) {
    if (!isCreator162() || !n || isImportedNode(n)) return null;
    const r = porteRef(n) || g.map(porteRef).find(Boolean) || '', c = r ? PORTES.get(r) : null;
    if (c) return { on: true, ui: PORTE_UI === n, v: c.v.slice(), link: !!porteAutre(r) && (c.v[5] === 0 || c.v[5] !== PORTES.get(porteAutre(r)).v[5]), linked: c.v[5] > 0 };
    if (KFM.by.has(n)) return null;   // porte ou mouvement de l'OAR
    return { on: false, ui: PORTE_UI === n, ok: porteOk(porteBox(porteMain(g))), v: null };
  }
  function porteMain(L) { let m = L[0], s = -1; for (const n of L) { selBoxTo(n, PORTE_BX); const t = PORTE_BX.getSize(carrySz), a = Math.max(t.x, t.z) * t.y; if (a > s) { s = a; m = n; } } return m; }   // le battant : la plus grande surface verticale
  const PORTE_BX = new THREE.Box3();
  function porteAct(n, g, act) {
    if (!isCreator162()) return false;
    if (act === 'door') { PORTE_UI = PORTE_UI === n ? null : n; return true; }
    let ref = porteRef(n) || g.map(porteRef).find(Boolean) || ''; const c = ref ? PORTES.get(ref) : null; let v = c ? c.v.slice() : null, p = c ? c.p : null;
    if (act === 'door:try') { if (c && c.d) doorToggle(c.d); return true; }
    if (act === 'door:off') { if (!c) return false; const L = porteSet(ref, null, []), a = PORTE_AV.get(ref); if (a) { PORTE_AV.delete(ref); portePlace(a); } markEdited(); regridRefs(L); PORTE_UI = null; porteEnvoi(a || [], ref); modsChanged(); return true; }
    if (!c) {
      const L = g.length ? g : [n], m = porteMain(L); ref = objRef(m); if (!ref || KFM.by.has(m)) return false;
      p = L.filter(q => q !== m).map(q => objRef(q)).filter(Boolean).slice(0, 30); v = [0, 1, 1, 90, 0, 0, 1]; n = m;
    } else if (c.d) { c.d.open = false; c.d.s = 0; for (const e of c.d.nodes) doorPose(e, 0); n = (c.d.nodes.find(e => objRef(e.o) === ref) || { o: n }).o; }
    const G0 = () => { const o = objFind(ref) || n, S = [o]; for (const r of p) { const q = objFind(r); if (!q) continue; let k = q.parent; while (k && k !== o) k = k.parent; if (!k) S.push(q); } return S; };   // le battant et ce qui le suit sans etre dessous
    let bouge = null, montre = '';
    if (act === 'door:l' || act === 'door:r' || act === 'door:s') {
      const a0 = PORTE_AV.get(ref); if (a0) { PORTE_AV.delete(ref); portePlace(a0); bouge = a0; n = objFind(ref) || n; }   // repart de la place du fichier
      const b = porteBox(n); if (!b || (!porteOk(b) && !c)) return false;
      camera.updateMatrixWorld(true);
      const dr = new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld, 0), g1 = b.dir[b.w].dot(dr) >= 0 ? 1 : -1;   // la droite de l'ecran le long de la largeur du battant
      v[0] = act === 'door:s' ? 1 : 0; v[1] = act === 'door:l' ? -g1 : g1;
      if (!v[0]) {   // la porte s'ouvre en s'eloignant de celui qui la regle
        const bord = b.dir[b.w].clone().multiplyScalar(-v[1]), up = new THREE.Vector3(0, 1, 0), va = up.cross(bord), vu = new THREE.Vector3(); selBoxTo(n, PORTE_BX); PORTE_BX.getCenter(vu).sub(camera.position); vu.y = 0;
        v[2] = va.dot(vu) >= 0 ? 1 : -1;
        // 1.16.54 : portiere : elle s'ouvre vers l'exterieur, de 60 degres ; dessinee ouverte, la page la referme dans l'axe de la voiture et l'ouvre jusqu'a la place dessinee
        const auto = porteAuto(n), t = porteTrace(n, b, v[1]); v.length = 7; if (t.c[0] || t.c[1]) v.push(t.c[0], t.c[1]);
        if (auto) {
          const f = (auto.vh && pilDe(auto.top, auto.vh)) || { f: pilAvant(auto.top) }, x = new THREE.Vector3(...f.f).applyQuaternion(auto.top.getWorldQuaternion(new THREE.Quaternion())).setY(0).normalize(); if (x.dot(t.d) < 0) x.negate();
          const e = Math.atan2(new THREE.Vector3().crossVectors(t.d, x).y, t.d.dot(x)) * 180 / Math.PI;   // de la portiere vers l'axe
          if (Math.abs(e) > 8) { v[2] = e > 0 ? -1 : 1; v[3] = Math.max(10, Math.round(Math.abs(e))); const r = porteTourne(G0(), n, v, Math.abs(e)); PORTE_AV.set(ref, r.av); portePlace(r.ap); bouge = r.ap; n = objFind(ref) || n; }
          else { v[3] = 60; const c1 = nodeBox(auto.top, PORTE_BX).getCenter(new THREE.Vector3()), c2 = nodeBox(n, PORTE_BX).getCenter(new THREE.Vector3()).sub(c1); c2.y = 0; v[2] = new THREE.Vector3(0, 1, 0).cross(t.d).dot(c2) >= 0 ? 1 : -1; }
        }
      }
    } else if (!c) return false;
    else if (act === 'door:inv') { if (v[0]) v[1] = -v[1]; else v[2] = -v[2]; }
    else if (/^door:[oftu]:-?\d+$/.test(act)) {   // 1.16.54 : o : ouverture, f : place fermee (degres) ; t, u : charniere le long du battant, a travers (cm, droite et fond de l'ecran)
      const k = act[5], x = parseInt(act.slice(7), 10); if (v[0] || !x || Math.abs(x) > 90) return false;
      if (k === 'o') { v[3] = Math.min(180, Math.max(10, v[3] + x)); montre = 'o'; }
      else if (k === 'f') { const r = porteTourne(G0(), n, v, x); portePlace(r.ap); bouge = r.ap; montre = 'f'; }
      else {
        const b = porteBox(n), i = k === 't' ? 7 : 8, a = b.dir[k === 't' ? b.w : b.ep], e = new THREE.Vector3(); camera.updateMatrixWorld(true);
        if (k === 't') e.setFromMatrixColumn(camera.matrixWorld, 0); else { selBoxTo(n, PORTE_BX); PORTE_BX.getCenter(e).sub(camera.position); } e.y = 0;
        while (v.length < 9) v.push(0); v[i] = Math.max(-300, Math.min(300, v[i] + (a.dot(e) >= 0 ? x : -x))); montre = 'o';
      }
      v = porteV(v);
    }
    else if (act === 'door:close') { const A = [0, 3, 5, 10, 30]; v[4] = A[(A.indexOf(v[4]) + 1) % A.length]; }
    else if (act === 'door:snd') v[6] = v[6] ? 0 : 1;
    else if (act === 'door:link') {
      const l = porteAutre(ref), o = PORTES.get(l); if (!o) return false;
      let k = o.v[5]; if (!k) { k = 1 + Math.floor(Math.random() * 2e9); const w = o.v.slice(); w[5] = k; regridRefs(porteSet(l, w, o.p)); porteSend(l); }
      v[5] = k;
    } else return false;
    for (const r of [ref, ...p]) if (forceOf(r) === 'ghost') objGhostSend(r, '');
    markEdited(); regridRefs(porteSet(ref, v, p)); if (bouge || PENV.tm) porteEnvoi(bouge || [], ref); else porteSend(ref); modsChanged(); if (PORTE_LAST !== ref) { PORTE_PREV = PORTE_LAST; PORTE_LAST = ref; }
    const nc = PORTES.get(ref); if (nc && nc.d && montre === 'o') { doorSet(nc.d, true, nc.d.close, true); nc.d.s = nc.d.d; for (const e of nc.d.nodes) doorPose(e, nc.d.s); }   // le resultat, sans rejouer le mouvement
    else if (nc && nc.d && !montre && act !== 'door:close' && act !== 'door:link') doorToggle(nc.d);   // montre le mouvement tout de suite
    return true;
  }
  function doorPose(e, s) {
    kfmSync(e); const o = e.o;
    if (s <= 0) { o.position.copy(e.bp); o.quaternion.copy(e.bq); }
    else { kfmAt(e, s); o.position.copy(KFM.v.applyQuaternion(e.bq).add(e.bp)); o.quaternion.copy(KFM.q.premultiply(e.bq).normalize()); }
    e.lp.copy(o.position); e.lq.copy(o.quaternion); o.updateMatrix(); o.updateMatrixWorld(true); dirty = true;
  }
  // 1.16.6 : bruit des portes : { open, close } : [son, volume] ; son : identifiant dans sounds de doors.json, ou '' (bruit ordinaire, fabrique par la page)
  const DOOR_ENTEND = 20;   // m
  function doorSnd(x) { const f = a => Array.isArray(a) && typeof a[0] === 'string' && Number(a[1]) > 0 ? [a[0], Math.min(1, Number(a[1]))] : null, o = x && typeof x === 'object' ? { open: f(x.open), close: f(x.close) } : null; return o && (o.open || o.close) ? o : null; }
  function doorNoise(d, open) {   // la porte commence a s'ouvrir ou a se fermer : la page joue le bruit, plus faible de loin
    if (!onDoorSound || !d.nodes.length || !d.snd || !doorsOn()) return;
    const x = open ? d.snd.open : d.snd.close; if (!x) return;
    KFM.bx.setFromObject(d.nodes[0].o); if (KFM.bx.isEmpty()) return; const c = KFM.bx.getCenter(DOOR.w), k = 1 - c.distanceTo(camera.position) / DOOR_ENTEND; if (k <= 0) return;
    camera.updateMatrixWorld(true); const v = DOOR.v.copy(c).applyMatrix4(DOOR.m.copy(camera.matrixWorld).invert());
    onDoorSound({ id: x[0], data: x[0] && typeof DOOR.sons[x[0]] === 'string' ? DOOR.sons[x[0]] : '', gain: x[1] * k * k, pan: v.length() > 0.5 ? Math.max(-0.8, Math.min(0.8, v.x / v.length())) : 0, open, slide: d.slide === true, d: d.d });
  }
  function doorSet(d, open, c, muet) { if (open !== d.open && !muet) doorNoise(d, open); d.open = open; d.end = open && c > 0 ? performance.now() + (c + d.d) * 1000 : 0; dirty = true; }
  function doorSend(d, c) { if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'door', k: d.key, open: d.open, c: d.open && c > 0 ? c : undefined })); }
  // 1.16.16 : ce qu'un clic simple actionne, comme une porte : lampe de l'OAR (cles click et tap de NOM.lights.json : le script joue par oar2glb.py l'allume et l'eteint) ou siege-teleporteur.
  // Etat d'une lampe partage par le message door, cle « lamp:place », open = changee par rapport a l'OAR (le serveur ne garde que celles-la)
  const LAMP = { n: 0, v: 0, t: 0, byKey: new Map(), late: new Set(), de: new WeakMap(), tp: 0 };
  const lampTap = a => (Array.isArray(a) ? a : []).slice(0, 200).filter(e => e && typeof e.n === 'string' && Array.isArray(e.p) && e.p.length === 3 && e.p.every(Number.isFinite));
  function lampBind(scope) {   // noeud de chaque partie a cliquer : meme nom, meme place
    if (!LAMP.n || !model) return;
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3(), par = new Map();
    for (const l of oarLights) if (l.cb !== null) for (const e of l.tap) { const k = e.n; if (!par.has(k)) par.set(k, []); par.get(k).push([l, e.p]); }
    scope.traverse(o => {
      const c = o.userData && par.get(o.userData.name); if (!c) return;
      o.getWorldPosition(wp).applyMatrix4(inv);
      for (const [l, p] of c) if (Math.hypot(wp.x - p[0], wp.y - p[1], wp.z - p[2]) <= OAR_GLOW_TOL) { const L = LAMP.de.get(o) || []; if (!L.includes(l)) L.push(l); LAMP.de.set(o, L); }
    });
  }
  function lampSet(l, inv) { if (l.inv === inv) return; l.inv = inv; LAMP.v++; lightLast = 0; if (oarOv) oarOvSync(); dirty = true; }
  // 1.16.40 : un interrupteur peut commander quarante lampes ; le serveur prend une trentaine de messages d'un coup, puis 33 par seconde : le reste part au meme rythme, avec l'etat du moment
  function lampDit(k, etat) {
    if (!(P.ws && P.ws.readyState === 1 && P.id)) return;
    const t = performance.now(), dit = () => { if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify(Object.assign({ t: 'door', k }, etat()))); };
    LAMP.t = Math.max(LAMP.t, t) + 36; if (LAMP.t - t < 800) dit(); else setTimeout(dit, LAMP.t - t - 800);
  }
  function lampClick(L, etat) {   // toutes les lampes que cette partie commande ; etat (1.16.41) : impose par les flammes du meme objet
    const on = etat === undefined ? !oarLit(L[0]) : etat;
    for (const l of L) { lampSet(l, l.cb !== on); lampDit(l.key, () => ({ open: l.inv })); }
    if (onLamp) onLamp(on);
  }
  // 1.16.41 : feux, fumees, fontaines : ce qu'un clic allume et eteint (NOM.effects.json et NOM.effects/, ecrits par oar2glb.py qui a joue le script ; repere du GLB brut). Une fiche par partie : ses
  // particules (deja dans NOM.particles.json, ou donnees par le script si l'OAR etait sauvegarde eteint), son bruit en boucle, sa lampe (menu). Etat partage par le message door, cle « fx:nom:place »,
  // open = different de l'OAR ; effet bref (for) : open et sa duree, il s'arrete seul chez tous
  const FX = { list: [], n: 0, byKey: new Map(), late: new Map(), de: new WeakMap(), imgs: new Set(), base: '', data: null, zones: null, zfx: new Map() };
  const fxOn = e => e.dur ? e.fin > performance.now() : e.on !== e.inv;
  const fxPres = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) <= OAR_GLOW_TOL;
  function fxSet(j, base, data) {
    const v3 = a => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite);
    FX.list = []; FX.byKey.clear(); FX.de = new WeakMap(); FX.imgs.clear(); FX.zones = null; FX.base = base || ''; FX.data = data || null;
    for (const e of (j && j.version === 1 && Array.isArray(j.effects) ? j.effects : []).slice(0, 4096)) {
      if (!e || typeof e.n !== 'string' || !v3(e.p)) continue;
      const tap = lampTap(e.tap), src = e.particles && e.particles !== true ? psSource(e.particles) : null, S = e.sound, L = e.light;
      const f = { key: 'fx:' + e.n.slice(0, 80) + ':' + e.p.map(v => v.toFixed(2)).join(','), n: e.n, p: e.p.slice(), on: e.on === true, inv: false, dur: Number.isFinite(e.for) && e.for > 0 ? Math.min(600, e.for) : 0, fin: 0, tap, ps: e.particles === true, src,
        snd: S && typeof S.file === 'string' && /^[\w-]+\.(ogg|wav)$/.test(S.file) ? { file: S.file, g: Number.isFinite(S.gain) ? Math.min(1, Math.max(0, S.gain)) : 1, r: Number.isFinite(S.radius) ? Math.min(100, Math.max(1, S.radius)) : 20 } : null, lum: L && v3(L.position) ? L : null, z: null, cache: lampTap(e.hide), nodes: [] };
      if (!tap.length || (!f.ps && !src && !f.snd && !f.lum) || FX.byKey.has(f.key)) continue;
      if (src && src.tex) FX.imgs.add(src.tex);
      FX.byKey.set(f.key, f); FX.list.push(f);
      if (FX.late.has(f.key)) { const c = FX.late.get(f.key); FX.late.delete(f.key); if (f.dur) f.fin = c; else f.inv = true; }
    }
    FX.n = FX.list.length;
    fxSources(); if (FX.list.some(f => f.lum)) oarLightsSet(oarJson || { version: 1, lights: [] });
    if (model && FX.n) forceMerge(() => { if (TL.on) { for (const t of TL.tiles) if (t.grp) fxBind(t.grp); if (TL.moved) fxBind(TL.moved); } else fxBind(model); });
    dirty = true; return FX.n;
  }
  function fxSources() { fxSourcesLie(); feuxTri(); }   // les deux fichiers arrivent dans n'importe quel ordre
  function fxSourcesLie() {
    if (!FX.n) return;
    PS.src = PS.src.filter(s => !s.ajout);
    for (const f of FX.list) if (f.src) { f.src.fx = f; f.src.ajout = true; PS.src.push(f.src); } else if (f.ps) for (const s of PS.src) if (s.name === f.n && fxPres(s.p, f.p)) s.fx = f;
  }
  function fxBind(scope) {   // parties a cliquer : meme nom, meme place
    if (!FX.n || !model) return;
    model.updateMatrixWorld(true); scope.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3(), par = new Map();
    for (const f of FX.list) for (const [l, h] of [[f.tap, false], [f.cache, true]]) for (const e of l) { if (!par.has(e.n)) par.set(e.n, []); par.get(e.n).push([f, e.p, h]); }
    scope.traverse(o => {
      const c = o.userData && par.get(o.userData.name || ''); if (!c || (o.userData.name === undefined && !o.isMesh)) return;
      o.getWorldPosition(wp).applyMatrix4(inv); const w = origOf(o); if (w && o.parent) wp.copy(w.p).applyMatrix4(o.parent.matrixWorld).applyMatrix4(inv);
      for (const [f, p, h] of c) if (fxPres([wp.x, wp.y, wp.z], p)) { if (h) { if (!f.nodes.includes(o)) { f.nodes.push(o); o.traverse(q => { q.userData.oarFeu = true; }); fxCache(f); } continue; } const L = FX.de.get(o) || []; if (!L.includes(f)) L.push(f); FX.de.set(o, L); }
    });
  }
  function fxCache(f) { const eff = new Set(DELETED_NODES.values()); f.nodes = f.nodes.filter(o => o.parent); for (const o of f.nodes) if (!eff.has(o)) o.visible = fxOn(f); }   // 1.16.42 : flammes dessinees sur des plans : cachees avec le feu (hors fusion : oarFeu)
  const fxSert = f => (cfg.oarParticles !== false && (f.ps || f.src)) || f.snd || (f.lum && cfg.spots !== false && !LIGHT.off.has(OAR_ID));   // rien a voir ni a entendre : le clic ne sert pas
  function fxPut(f, on, c) {   // c : secondes restantes d'un effet bref
    if (f.dur) { f.fin = on ? performance.now() + (c > 0 ? c : f.dur) * 1000 : 0; for (const s of PS.src) if (s.fx === f) { s.t = 0; s.lp = 0; s.dead = false; } } else f.inv = on !== f.on;
    f.vu = true; fxCache(f); if (f.lum) { LAMP.v++; lightLast = 0; if (oarOv) oarOvSync(); }
    dirty = true;
  }
  function fxClick(E, L) {   // tout ce que cette partie commande, lampes au clic comprises : un seul geste, un seul etat
    const la = oarLights.filter(l => l.cb !== null && E.some(f => !f.dur && fxPres(l.p, f.p))); if (la.length) L = [...new Set([...(L || []), ...la])];   // 1.16.42 : la lampe de la meme partie suit, meme si l'on a clique le pied du chandelier
    const tete = E.find(f => !f.dur), on = tete ? !fxOn(tete) : L ? !oarLit(L[0]) : true;
    for (const f of E) if (on || !f.dur) { fxPut(f, on); lampDit(f.key, () => f.dur ? (fxOn(f) ? { open: true, c: Math.max(0.1, (f.fin - performance.now()) / 1000) } : { open: false }) : { open: f.inv }); }
    if (on) sonRend(E);
    if (L) lampClick(L, on); else if (onLamp) onLamp(on, true);
  }
  // 1.16.44, 1.16.45 : tous les feux s'eteignent et se rallument, d'un clic ou tous d'un coup. Un feu : son nom, celui de son objet, des particules qui vont du jaune ou de l'orange au rouge, ou
  // une flamme animee pres d'une lumiere chaude ; ni fontaine, ni brouillard. Ceux dont le script repond au clic sont dans FX. Les autres (FEU.feux, trouves dans le decor charge) : flammes dessinees,
  // particules, lampe et son a moins de FEU_PRES m, dans le meme objet. Cle « fx:@f:objet:place », open = a l'inverse des autres ; « fx:@feux », open = tous eteints, meme dans les tuiles pas chargees
  const FEU = { off: false, inv: new Set(), feux: new Map(), de: new WeakMap(), zo: new WeakMap(), fixes: [], v: 0, pret: false }, FEU_CLE = 'fx:@feux', FEU_PRES = 1.5;
  const FEU_NOM = /fire(?!fl|work|hydr|ext|storm|fox|fight|truck|man\b)|flam(?!ing|enco|boy)|torch|candle|bougie|chandel|brazier|brasero|feuer|fackel|kerze|\bfeux?\b|fuoco|fuego|fogata|candela|crackl/i;
  const estFeu = s => FEU_NOM.test(s.name) || (s.add && s.iCol && s.c0[0] >= 0.7 && s.c0[0] - s.c0[2] >= 0.4 && s.c1[0] >= 0.4 && s.c1[1] <= 0.5 * s.c1[0] && s.c1[2] <= 0.5 * s.c1[0]);
  const feuD = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), feuPres = (F, p, d) => F.pts.some(q => feuD(q, p) <= d), feuOff = F => FEU.off !== FEU.inv.has(F.k);
  function feuxTri() {
    for (const s of PS.src) { s.feu = estFeu(s); s.ff = null; }
    for (const f of FX.list) f.feu = !f.dur && (f.cache.length > 0 || FEU_NOM.test(f.n) || PS.src.some(s => s.fx === f && s.feu));
    if (FEU.pret && model) forceMerge(() => { if (TL.on) { for (const t of TL.tiles) if (t.grp) feuBind(t.grp); if (TL.moved) feuBind(TL.moved); } else feuBind(model); });   // les fichiers peuvent arriver apres le decor
    feuFixesTri();
  }
  function feuFixesTri() { FEU.fixes = PS.src.filter(s => s.feu && !s.fx && !s.ff); FEU.v++; }
  const feuAnime = o => o.isMesh && (Array.isArray(o.material) ? o.material : [o.material]).some(m => m && m.userData && m.userData.texAnim && !m.userData.texAnim.cont);
  function feuBind(scope) {
    FEU.pret = true; if (!model) return; model.updateMatrixWorld(true); scope.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3(), m = new THREE.Matrix4(), par = new Map(), tops = new Map(), chaud = oarLights.filter(l => l.cb === null && !l.fx && !l.obj && l.b.c[0] - l.b.c[2] >= 0.25 && l.b.c[0] >= l.b.c[1]);
    for (const s of PS.src) if (!s.fx) { if (!par.has(s.name)) par.set(s.name, []); par.get(s.name).push(s); }
    const nomme = o => { let p = o; while (p && p !== scope && !(p.userData && p.userData.name)) p = p.parent; return p && p !== scope ? p : o; };
    const lieu = (o, top) => {   // place dans l'OAR, meme si l'objet a ete deplace
      const w = origOf(top); if (w) { m.compose(w.p, w.q, w.s); if (top.parent) m.premultiply(top.parent.matrixWorld); m.multiply(new THREE.Matrix4().copy(top.matrixWorld).invert()).multiply(o.matrixWorld); wp.setFromMatrixPosition(m); } else o.getWorldPosition(wp);
      return wp.applyMatrix4(inv).toArray();
    };
    const note = (o, mesh, src) => { const top = carryNodeOf(o); if (!top || isImportedNode(o)) return; if (!tops.has(top)) tops.set(top, []); tops.get(top).push({ o, mesh, src, p: lieu(o, top) }); };
    scope.traverse(o => {
      if (feuAnime(o)) note(nomme(o), o, null);
      const c = o.userData && o.userData.name !== undefined && par.get(o.userData.name); if (c) { const top = carryNodeOf(o), p = top && lieu(o, top); if (p) for (const s of c) if (fxPres(p, s.p)) note(o, null, s); }
    });
    const nomDe = o => (o.userData && o.userData.name) || o.name || '';
    for (const [top, E] of tops) {
      for (const [k, F] of FEU.feux) if (F.top === top) FEU.feux.delete(k);
      const gr = [], bx = new THREE.Box3().setFromObject(top).getSize(new THREE.Vector3()), petit = Math.max(bx.x, bx.y, bx.z) <= 8;
      for (const e of E) { const v = gr.filter(g => g.some(q => feuD(q.p, e.p) <= FEU_PRES)); const n = [e].concat(...v); for (const g of v) gr.splice(gr.indexOf(g), 1); gr.push(n); }
      const F = [];
      for (const g of gr) {
        if (FX.list.some(f => !f.dur && g.some(e => feuD(f.p, e.p) <= FEU_PRES))) continue;   // deja commande par son script
        if (!((petit && FEU_NOM.test(nomDe(top))) || g.some(e => FEU_NOM.test(nomDe(e.o)) || (e.src && e.src.feu) || (e.mesh && chaud.some(l => feuD(l.p, e.p) <= FEU_PRES))))) continue;
        const p = g.map(e => e.p).sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]), n = nomDe(top) || nomDe(g[0].o);
        const f = { k: 'fx:@f:' + n.slice(0, 60) + ':' + p[0].map(v => v.toFixed(1)).join(','), n, top, pts: p, nodes: [...new Set(g.map(e => e.mesh).filter(Boolean))], src: g.map(e => e.src).filter(Boolean), seul: true };
        for (const s of f.src) s.ff = f; for (const o of f.nodes) { o.userData.oarFeu = true; FEU.de.set(o, f); }
        FEU.feux.set(f.k, f); F.push(f);
      }
      if (F.length) top.traverse(o => {   // parties a cliquer : tout l'objet s'il est petit, sinon ce qui touche au feu
        if (o.isMesh && !(o.userData && o.userData.oarFeu)) for (const f of F) f.seul = false;
        if (!o.userData || o.userData.name === undefined) return; const p = lieu(o, top); let f = null, d = petit ? Infinity : 2;
        for (const x of F) for (const q of x.pts) { const e = feuD(q, p); if (e < d) { d = e; f = x; } } if (f) FEU.de.set(o, f);
      });
    }
    feuFixesTri(); feuxMontre();
  }
  function feuxMontre() {
    const eff = new Set(DELETED_NODES.values()); for (const F of FEU.feux.values()) for (const o of F.nodes) if (o.parent && !eff.has(o)) o.visible = !feuOff(F);
    LAMP.v++; lightLast = 0; if (oarOv) oarOvSync(); dirty = true;
  }
  const feuFixe = p => FEU.fixes.some(s => fxPres(s.p, p));
  function feuLampe(l) {   // le feu dont cette lumiere fait partie ; true : un feu d'une tuile pas chargee ; null
    if (l.fv !== FEU.v) { l.fv = FEU.v; l.ff = l.cb !== null || l.fx || l.obj ? null : [...FEU.feux.values()].find(F => feuPres(F, l.p, l.b.c[0] - l.b.c[2] >= 0.25 ? FEU_PRES : 0.05)) || (feuFixe(l.p) ? true : null); }
    return l.ff;
  }
  function feuSon(z) {   // de meme pour un son d'ambiance : sur le feu, ou a 3 m au plus s'il en a le nom
    const c = FEU.zo.get(z); if (c && c.v === FEU.v) return c.f;
    const nom = FEU_NOM.test(z.label || '') || FEU_NOM.test(z.folder || ''), f = !Array.isArray(z.oar) ? null : [...FEU.feux.values()].find(F => feuPres(F, z.oar, nom ? 3 : 0.5)) || (feuFixe(z.oar) ? true : null);
    FEU.zo.set(z, { v: FEU.v, f }); return f;
  }
  const feuNoir = F => F === true ? FEU.off : !!F && feuOff(F);
  function feuxInfo() { const c = FX.list.filter(f => f.feu), r = [...FEU.feux.values()], n = FEU.fixes.length; return { n: c.length + r.length + n, on: c.filter(fxOn).length + r.filter(F => !feuOff(F)).length + (FEU.off ? 0 : n) }; }
  function feuClick(F, L) {
    const on = feuOff(F); if (FEU.inv.has(F.k)) FEU.inv.delete(F.k); else FEU.inv.add(F.k); lampDit(F.k, () => ({ open: FEU.inv.has(F.k) })); feuxMontre(); if (on) sonRend([], [F]);
    if (L) lampClick(L, on); else if (onLamp) onLamp(on, true);
  }
  function feuxTous(on) {   // 1.16.57 : pour tout visiteur (avant : le createur seul)
    const E = FX.list.filter(f => f.feu && fxOn(f) !== on);
    for (const f of E) { fxPut(f, on); lampDit(f.key, () => ({ open: f.inv })); }
    for (const l of oarLights) if (l.cb !== null && oarLit(l) !== on && E.some(f => fxPres(l.p, f.p))) { lampSet(l, l.cb !== on); lampDit(l.key, () => ({ open: l.inv })); }
    for (const k of [...FEU.inv]) { FEU.inv.delete(k); lampDit(k, () => ({ open: FEU.inv.has(k) })); }
    if (FEU.off === on) { FEU.off = !on; lampDit(FEU_CLE, () => ({ open: FEU.off })); }
    feuxMontre(); if (on) sonRend(E, [...FEU.feux.values()]); return true;
  }
  // 1.16.44 : sons d'ambiance coupes et remis d'un clic sur leur rond, ou sur leur repere : pour tous, par le message door, cle « son:place », open = coupe. La zone de jour et celle de nuit d'un
  // meme objet partagent la cle. A part, un son pose sur un feu se tait quand ce feu est eteint (sonFeu), et revient quand on le rallume
  const SON = { off: new Set(), ronds: false }, sonAmb = z => z.type === 'audio' && z.ambient === true;
  const sonCle = z => 'son:' + (Array.isArray(z.oar) ? z.oar.map(v => v.toFixed(2)).join(',') : z.id.slice(0, 120));
  const sonFeu = z => { const L = FX.zfx.get(z.id); return !!L && L.every(f => !fxOn(f) && (f.snd || f.on || f.vu)) || feuNoir(feuSon(z)); };
  const sonCoupe = z => SON.off.has(sonCle(z));
  function sonPut(k, off) { if (off) { if (SON.off.size < 512) SON.off.add(k); } else SON.off.delete(k); dirty = true; }
  function sonClick(z) {
    if (sonFeu(z)) { if (onSon) onSon(z, 'feu'); return true; }
    const k = sonCle(z); sonPut(k, !SON.off.has(k)); lampDit(k, () => ({ open: SON.off.has(k) })); if (onSon) onSon(z, SON.off.has(k) ? 'off' : 'on'); return true;
  }
  function sonRend(E, R) { if (!SON.off.size) return; fxZones(); for (const z of zones) { if (!sonAmb(z)) continue; const L = FX.zfx.get(z.id), k = sonCle(z); if (SON.off.has(k) && ((L && L.some(f => E.includes(f))) || (R && R.includes(feuSon(z))))) { sonPut(k, false); lampDit(k, () => ({ open: SON.off.has(k) })); } } }
  function fxFar(k, open, c) {
    if (k === FEU_CLE) { FEU.off = open; feuxMontre(); return; }   // 1.16.44
    if (k.startsWith('fx:@f:')) { if (!open) FEU.inv.delete(k); else if (FEU.inv.size < 512) FEU.inv.add(k); feuxMontre(); return; }   // 1.16.45
    const f = FX.byKey.get(k); if (!f) { if (!open) FX.late.delete(k); else if (FX.late.size < 512) FX.late.set(k, performance.now() + c * 1000); return; }
    fxPut(f, f.dur ? open : open !== f.on, c);
  }
  // bruits des effets allumes : dans le choix des sons d'ambiance ; le meme bruit deja pose en zone par la conversion (cle oar, meme place) suit l'effet au lieu d'etre double
  function fxZones() {
    if (FX.zones === zones) return; FX.zones = zones; FX.zfx.clear();
    // 1.16.44 : aussi le son d'un feu dont le script ne le coupe pas (marmite de Green Valley) : pose a la meme place, ou sur une autre partie du meme objet a 3 m au plus
    const S = FX.list.filter(f => f.snd), pris = new Set();
    for (const z of zones) if (sonAmb(z) && Array.isArray(z.oar)) {
      const f = S.find(f => fxPres(f.p, z.oar)); if (f) pris.add(f);
      const L = FX.list.filter(f => (f.snd && fxPres(f.p, z.oar)) || (!f.dur && (fxPres(f.p, z.oar) || (Math.hypot(f.p[0] - z.oar[0], f.p[1] - z.oar[1], f.p[2] - z.oar[2]) <= 3 && f.tap.some(t => fxPres(t.p, z.oar)))))); if (L.length) FX.zfx.set(z.id, L);
    }
    for (const f of S) f.z = pris.has(f) ? null : { id: f.key, type: 'audio', ambient: true, radius: f.snd.r, x: 0, y: 0, z: 0, label: f.n, fx: f };
  }
  function fxSons(amb) {
    if (!model) return;
    for (const f of FX.list) {
      if (!f.z || !fxOn(f)) continue;
      const v = PS.v.set(f.p[0], f.p[1], f.p[2]).applyMatrix4(model.matrixWorld); f.z.x = v.x; f.z.y = v.y; f.z.z = v.z;
      const { d, dy } = mediaDist(f.z); if (d <= f.z.radius && dy > -4 && dy < 8) amb.push({ z: f.z, d, g: Math.max(0.05, 1 - d / f.z.radius) * f.snd.g });
    }
  }
  // 1.16.36 : objets de l'OAR dont un script change l'image (NOM.slides.json et NOM.slides/, ecrits par oar2glb.py qui a joue le script ; repere du GLB brut). Seule (every, en secondes) : l'image se
  // deduit de l'horloge, comme le diaporama des zones image : la meme pour tous, sans serveur. Au clic (tap : suivante, back : precedente) : rang partage par le message door, cle « slide:nom:place:rang »
  // (le serveur ne garde que les cles ouvertes : une par objet change). Une image '' est celle du GLB. Images chargees a SLI_LOIN m au plus, oubliees apres une minute sans servir. Pas de fondu : OpenSim n'en a pas
  const SLI = { list: [], n: 0, vus: 0, byKey: new Map(), late: new Map(), de: new WeakMap(), base: '', data: null, tex: new Map(), last: 0, w: new THREE.Vector3() }, SLI_LOIN = 60;
  const slidesOn = () => cfg.oarSlides !== false;
  function slidesSet(j, base, data) {
    const v3 = a => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite), im = x => x === '' || (typeof x === 'string' && /^[\w-]+\.(png|jpg|webp)$/.test(x));
    slidesReset(); SLI.base = base || ''; SLI.data = data || null; SLI.byKey.clear(); SLI.de = new WeakMap(); SLI.list = [];
    for (const e of (j && j.version === 1 && Array.isArray(j.slides) ? j.slides : []).slice(0, 4096)) {
      if (!e || !Array.isArray(e.on)) continue;
      const on = e.on.slice(0, 64).filter(x => x && typeof x.n === 'string' && v3(x.p) && Array.isArray(x.img) && x.img.length > 1 && x.img.length <= 256 && x.img.every(im)), n = on.length ? on[0].img.length : 0;
      if (!on.length || on.some(x => x.img.length !== n)) continue;
      const every = Number.isFinite(e.every) && e.every > 0 ? Math.max(0.1, e.every) : 0, tap = lampTap(e.tap), back = lampTap(e.back), p = on[0].p.map(v => v.toFixed(2)).join(',');
      if (!every && !tap.length) continue;
      const s = { key: 'slide:' + on[0].n.slice(0, 80) + ':' + p + ':' + (Array.isArray(on[0].f) ? on[0].f[0] : '*'), n, every, tap: every ? [] : tap, back: every ? [] : back, i: 0, vu: 0, faces: [], ordre: null,
        on: on.map(x => ({ n: x.n, p: x.p.slice(), img: x.img.slice(), f: Array.isArray(x.f) ? x.f.filter(Number.isInteger) : null, nf: Number.isInteger(x.nf) ? x.nf : 0, g: Array.isArray(x.g) && Number.isInteger(x.g[0]) && Array.isArray(x.g[1]) ? x.g : null })) };
      if (every && e.random === true) s.ordre = melange(s.key, n);
      if (SLI.byKey.has(s.key)) continue;
      SLI.byKey.set(s.key, s); SLI.list.push(s); if (SLI.late.has(s.key)) { s.i = SLI.late.get(s.key) % n; SLI.late.delete(s.key); }
    }
    SLI.n = SLI.list.filter(s => !s.every).length;
    if (model && SLI.list.length) forceMerge(() => { if (TL.on) { for (const t of TL.tiles) if (t.grp) slidesBind(t.grp); if (TL.moved) slidesBind(TL.moved); } else slidesBind(model); });
    dirty = true; return SLI.list.length;
  }
  function slidesBind(scope) {   // parties retrouvees par leur nom et leur place, faces par leur numero (n-ieme morceau du noeud), comme les objets qui eclairent
    if (!SLI.list.length || !model) return;
    model.updateMatrixWorld(true); scope.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3(), par = new Map(), add = (x, f) => { if (!par.has(x.n)) par.set(x.n, []); par.get(x.n).push([x.p, f]); };
    for (const s of SLI.list) { for (const x of s.on) add(x, o => slideFaces(s, x, o)); for (const [l, d] of [[s.tap, 1], [s.back, -1]]) for (const x of l) add(x, o => { if (!SLI.de.has(o)) SLI.de.set(o, { s, d }); }); }
    scope.traverse(o => {
      const c = o.userData && par.get(o.userData.name || ''); if (!c || (o.userData.name === undefined && !o.isMesh)) return;
      o.getWorldPosition(wp).applyMatrix4(inv); const w = origOf(o); if (w && o.parent) wp.copy(w.p).applyMatrix4(o.parent.matrixWorld).applyMatrix4(inv);   // deja deplace par quelqu'un : sa place d'origine
      for (const [p, f] of c) if (Math.hypot(wp.x - p[0], wp.y - p[1], wp.z - p[2]) <= OAR_GLOW_TOL) f(o);
    });
  }
  function slideFaces(s, x, o) {
    const all = o.isMesh ? [o] : []; for (const c of o.children) if (c.isMesh && !(c.userData && c.userData.name)) all.push(c);
    let l = all;
    if (x.f && all.length > 1) {
      if (!x.nf || all.length >= x.nf) l = x.f.filter(k => k < all.length).map(k => all[k]);
      else if (x.g && x.g[0] === all.length) l = x.g[1].filter(k => k < all.length).map(k => all[k]);   // tuile compressee : faces de meme aspect reunies en un morceau
      else return;
    }
    for (const h of l) {
      const g = h.geometry; if (!h.material || Array.isArray(h.material) || !g || !g.attributes.uv || s.faces.some(q => q.h === h)) continue;
      if (!h.userData.oarGlow && !h.userData.oarSlide) h.material = h.material.clone();   // une matiere partagee changerait d'autres objets
      h.userData.oarSlide = true; const m = h.material;
      s.faces.push({ h, x, m, i: x.img[0] ? -1 : 0, c: new Map(), o: { map: m.map, em: m.emissiveMap, tr: m.transparent, at: m.alphaTest, dw: m.depthWrite, ac: m.alphaToCoverage } });
    }
  }
  function slideTex(nom) {   // { st, tex } d'une image, chargee une fois pour toutes les faces
    let e = SLI.tex.get(nom); const now = performance.now(); if (e) { e.vu = now; return e; }
    e = { st: 'load', tex: null, vu: now }; SLI.tex.set(nom, e);
    const u = SLI.data ? (Object.prototype.hasOwnProperty.call(SLI.data, nom) ? SLI.data[nom] : '') : SLI.base + nom;
    if (!u) { e.st = 'fail'; return e; }
    new THREE.TextureLoader().load(u, t => { t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; e.tex = t; e.st = 'ok'; dirty = true; }, undefined, () => { e.st = 'fail'; });
    return e;
  }
  function slidePut(q, k) {   // image de rang k sur cette face ; faux : pas encore chargee
    const nom = q.x.img[k], m = q.m, o = q.o; let t = o.map, e = null;
    if (nom) { e = slideTex(nom); if (e.st === 'load') return false; if (e.st === 'fail') { q.i = k; return true; } }
    if (e && q.c.has(nom)) t = q.c.get(nom);
    else if (e) {
      t = e.tex.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
      if (o.map) { t.wrapS = o.map.wrapS; t.wrapT = o.map.wrapT; t.channel = o.map.channel; t.offset.copy(o.map.offset); t.repeat.copy(o.map.repeat); t.center.copy(o.map.center); t.rotation = o.map.rotation; }   // UV quantifiees d'un GLB compresse : leur echelle est dans la texture
      t.needsUpdate = true; q.c.set(nom, t);
    }
    if (e) {
      const a = /\.(png|webp)$/.test(nom) ? alphaKind(e.tex.image) : 'plein', op = m.opacity < 0.99;
      m.transparent = op || a === 'verre' || a === 'mixte'; m.depthWrite = !(op || a === 'verre'); m.alphaTest = a === 'mixte' ? 0.05 : a === 'decoupe' ? 0.4 : 0; m.alphaToCoverage = a === 'decoupe';
    } else { m.transparent = o.tr; m.alphaTest = o.at; m.depthWrite = o.dw; m.alphaToCoverage = o.ac; }
    const av = m.map; if (m.emissiveMap && m.emissiveMap === av) m.emissiveMap = t; else if (!e && !m.emissiveMap && o.em) m.emissiveMap = o.em;
    m.map = t; m.needsUpdate = true; q.i = k;
    if (q.x.img.length > 16) for (const [n, v] of q.c) if (v !== t) { v.dispose(); q.c.delete(n); }   // courte suite : textures gardees sur la carte graphique
    dirty = true; return true;
  }
  function slidesReset() { for (const s of SLI.list) for (const q of s.faces) if (q.i || q.c.size) { const x = q.x; q.x = { img: [''] }; slidePut(q, 0); q.x = x; q.i = -1; for (const v of q.c.values()) v.dispose(); q.c.clear(); } }
  function slideTick2(now) {
    if (!SLI.list.length || !slidesOn() || now - SLI.last < 60) return; SLI.last = now;
    const reduit = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches), T = Date.now() / 1000, pret = (q, k) => !q.x.img[k] || slideTex(q.x.img[k]).st !== 'load';
    for (const s of SLI.list) {
      if (!s.faces.length) continue;
      s.faces = s.faces.filter(q => { let o = q.h; while (o.parent) o = o.parent; if (o === scene) return true; for (const v of q.c.values()) v.dispose(); return false; });   // tuile dechargee
      if (!s.faces.length || !s.faces.some(q => visibleUp(q.h))) continue;
      if (now - s.vu > 500 || s.pres === undefined) { s.vu = now; s.pres = s.faces.some(q => { const g = q.h.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); q.h.updateWorldMatrix(true, false); SLI.w.copy(g.boundingSphere.center).applyMatrix4(q.h.matrixWorld); return SLI.w.distanceTo(camera.position) - g.boundingSphere.radius * q.h.matrixWorld.getMaxScaleOnAxis() < SLI_LOIN; }); }
      if (!s.pres) continue;
      let k = s.i, a = -1;
      if (s.every) { if (reduit) continue; const c = Math.floor(T / s.every), r = z => (s.ordre ? s.ordre[z % s.n] : z % s.n); k = r(c); a = r(c + 1); }
      else if (s.touche) a = (k + 1) % s.n;   // la suivante est prete avant le clic suivant
      if (a >= 0) for (const q of s.faces) pret(q, a);
      if (s.faces.every(q => q.i === k)) { for (const q of s.faces) if (q.x.img[k]) slideTex(q.x.img[k]); continue; }
      if (s.faces.map(q => pret(q, k)).every(Boolean)) for (const q of s.faces) if (q.i !== k) slidePut(q, k);   // toutes les faces d'un coup
    }
    for (const [n, e] of SLI.tex) if (e.st !== 'load' && now - e.vu > 60000) { if (e.tex) e.tex.dispose(); SLI.tex.delete(n); }
  }
  function slideClick(c) {   // image suivante (d = 1) ou precedente
    const s = c.s, av = s.i, envoi = (k, open) => { if (k && P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'door', k: s.key + ':' + k, open })); };
    s.i = (s.i + c.d + s.n) % s.n; s.touche = true; s.vu = SLI.last = 0; envoi(av, false); envoi(s.i, true); dirty = true;
  }
  function slideFar(k, open) {   // rang choisi par un autre visiteur, ou garde par le serveur
    const m = /^(slide:.*):(\d+)$/.exec(k); if (!m) return; const s = SLI.byKey.get(m[1]), i = Number(m[2]);
    if (!s) { if (open) { if (SLI.late.size < 512) SLI.late.set(m[1], i); } else if (SLI.late.get(m[1]) === i) SLI.late.delete(m[1]); return; }
    if (open) s.i = i % s.n; else if (s.i === i) s.i = 0; else return; SLI.last = 0; dirty = true;
  }
  const tpSits = o => { if (TPS.non.has(o)) return false; const a = o.userData && o.userData.sits; return Array.isArray(a) && a.some(x => x && Array.isArray(x.p) && x.p.length === 3 && Math.hypot(x.p[0], x.p[1], x.p[2]) > SIT_TP); };
  // 1.16.39 : reperes du cartouche « Affichage » : { k : genre, n : nom, p : place dans la scene } des portails et teleporteurs, portes, lampes, vehicules et sieges. Les places viennent des fichiers de la
  // region (elles valent donc aussi pour les tuiles pas chargees), ou du noeud s'il est la (il a pu bouger) ; les sieges, ecrits dans le GLB, ne se voient que dans les tuiles chargees
  const REPE = { sits: [], veh: [], src: new WeakMap(), v: new THREE.Vector3(), b: new THREE.Box3() };
  const markLa = o => { let q = o; while (q.parent) q = q.parent; return q === scene; };
  // 1.16.47 : zones de son (ambiance, musique, radio) effacees par le createur : pour tous et pour les arrivants, par le meme message que les objets effaces, cle « @son:place » ou « @son:id ».
  // removed (NOM.zones.json) : effacee dans le fichier : elle y reste, pour que la conversion ne la remette pas. SDEL : effacees depuis ; SREV : remises depuis. Un tableau ou un modele qui joue
  // un son ne s'efface pas ainsi : son image partirait avec
  const SDEL = new Set(), SREV = new Set(), SREF = new WeakMap(), sonEff = z => (z.type === 'audio' || z.type === 'cast') && !z.pic && !z.mdl;
  const sonRef = z => { let r = SREF.get(z); if (!r) SREF.set(z, r = '@' + (sonAmb(z) ? sonCle(z) : 'son:' + z.id.slice(0, 120))); return r; };
  const sonSup = z => !zoneEditor && (SDEL.size > 0 || z.removed === true) && sonEff(z) && (SDEL.has(sonRef(z)) || (z.removed === true && !SREV.has(sonRef(z))));
  const sonZone = ref => zones.find(z => sonEff(z) && sonRef(z) === ref) || null;
  function sonsVus() { const m = new Map(zones.map(z => [z.id, z])); for (const g of zoneGroup.children) { const z = m.get(g.userData.zoneId); if (z && sonEff(z)) g.visible = !sonSup(z);
    if (z && (z.type === 'audio' || z.type === 'cast')) for (const o of g.children) if (o.userData.marker) o.visible = SON.ronds || zoneEditor; } dirty = true; }   // 1.16.101 : le repere au sol d'un son (ambiance, musique, radio) seulement avec la case « Sons » d'Affichage
  function sonEfface(ref, on, remote) {
    if (typeof ref !== 'string' || !ref.startsWith('@son:') || (!remote && (!isCreator162() || !sonZone(ref)))) return false;
    if (on) { SDEL.add(ref); SREV.delete(ref); } else { SDEL.delete(ref); SREV.add(ref); }
    if (!remote) { markEdited(); objDelSend(ref, on); }
    if (hoverZone && sonSup(hoverZone)) setHover(null);
    sonsVus(); deletedChanged(); modsChanged(); return true;
  }
  const sonsModif = () => zones.filter(z => sonEff(z) && sonSup(z) !== (z.removed === true));   // ce que NOM.zones.json ne dit pas encore
  // NOM.zones.json a jour : le fichier du site relu en entier (la page ne voit pas les zones privees), seule la cle removed change. Rend null s'il n'y a rien a ecrire
  // 1.17.11 : et la place des zones deplacees dans la page (mode « Zones », voir ZED)
  const zonesNom = () => { const f = cfg.zonesFile || cfg.zonesLive || cfg.zonesNew || ''; return f ? decodeURIComponent(new URL(f, location.href).pathname.split('/').pop()) : (String(cfg.room || 'region').replace(/[^\w-]+/g, '_') || 'region') + '.zones.json'; };
  // identifiants internes des zones d'un fichier, dans son ordre (null : zone privee que la page ne voit pas, ou refusee) : memes regles que la coquille puis setZones (zone sans id, ids en double)
  function zonesIds(L) {
    const prive = cfg.profile === 'private' || cfg.profile === 'perso', seen = new Set(); let k = 0;
    return L.map(z => {
      if (!z || (!prive && z.private)) return null;
      const q = typeof z !== 'object' || zoneLegacy(z) ? z : zoneIn(z).z; if (q === null) return null;
      const id0 = cleanZone(q || {}, k++).id; let id = id0, n = 2; while (seen.has(id)) id = id0 + '-' + (n++);
      seen.add(id); return id;
    });
  }
  // texte d'un fichier de zones -> { txt, n } avec les sons effaces et les places changees ici ; tout le reste est garde ; erreur si une zone changee n'y est pas (autre region, fichier modifie depuis)
  function zonesEcrit(txt) {
    const L = JSON.parse(String(txt).replace(/^\ufeff/, '')), M = new Map(sonsModif().map(z => [z.id, { son: sonSup(z) }])); let n = 0;
    if (!Array.isArray(L)) throw new Error('format');
    for (const e of zedModifs()) M.set(e.z.id, Object.assign(M.get(e.z.id) || {}, e));
    zonesIds(L).forEach((id, i) => {
      const m = id && M.get(id), z = L[i]; if (!m) return; M.delete(id); n++;
      if (m.son === true) z.removed = true; else if (m.son === false) delete z.removed;
      if (m.pos) { delete z.oar; if (Array.isArray(z.pos)) z.pos = [m.z.x, m.z.y, m.z.z]; else { z.x = m.z.x; z.y = m.z.y; z.z = m.z.z; } }
      if (m.yaw) { if (m.z.yaw) z.yaw = m.z.yaw; else delete z.yaw; }
      if (m.set) {   // 1.17.12 : reglages : seules les cles changees ; l'ancien format passe au format unifie
        const a = zedCles(m.o), b = zedCles(m.z), y = zoneOut(m.z);
        if (zoneLegacy(z)) { for (const k of Object.keys(z)) delete z[k]; Object.assign(z, y); }
        else { for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) if (JSON.stringify(a[k]) !== JSON.stringify(b[k])) { if (b[k] === undefined) delete z[k]; else z[k] = b[k]; } if (z.labels && z.label && typeof z.label === 'object') delete z.label; }
      }
      if (m.aim) { const k = zoneLegacy(z) ? 'laim' : 'aim'; if (m.z.laim) z[k] = m.z.laim.slice(); else delete z[k]; }
    });
    if (ZED.sup.length) {   // 1.17.12 : zones supprimees ; l'identifiant que la page donnait aux suivantes (sans id, ou en double) dependait de leur rang : il est ecrit
      const I0 = zonesIds(L), S = new Set(ZED.sup.map(e => e.z.id));
      for (let i = L.length - 1; i >= 0; i--) if (I0[i] && S.has(I0[i])) { L.splice(i, 1); S.delete(I0[i]); n++; } else if (I0[i] && I0[i] !== slug(L[i].id)) L[i].id = I0[i];
      if (S.size) throw new Error('zones absentes : ' + [...S].join(', '));
    }
    const pris = new Set(L.map(z => z && slug(z.id)));
    for (const z of zones) if (ZED.neuf.has(z.id)) { const y = zoneOut(z); let q = 2; while (pris.has(y.id)) y.id = z.id + '-' + (q++); pris.add(y.id); L.push(y); n++; }   // une zone privee du fichier peut deja porter ce nom
    if (M.size) throw new Error('zones absentes : ' + [...M.keys()].join(', '));
    const pas = /^\s*\[\r?\n([ \t]+)/.exec(txt); let out = JSON.stringify(L, null, pas ? pas[1] : 1);
    out = out.replace(/\[\s+(-?[\d.eE+-]+(?:,\s+-?[\d.eE+-]+)*)\s+\]/g, (t, v) => '[' + v.replace(/,\s+/g, ', ') + ']');   // une position tient sur une ligne
    if (/\n$/.test(txt)) out += '\n'; if (txt.includes('\r\n')) out = out.replace(/\n/g, '\r\n');
    return { txt: out, n };
  }
  async function zonesExport() {
    if (!zedNb() || !isCreator162()) return null;
    try {
      const f = cfg.zonesFile || cfg.zonesLive || ''; let txt;
      if (f) { const r = await fetch(new URL(f, location.href).href, { cache: 'no-store' }); if (!r.ok) throw new Error('http ' + r.status); txt = await r.text(); } else txt = JSON.stringify(cfg.zones || [], null, 1);
      const e = zonesEcrit(txt);
      return { name: zonesNom(), data: new TextEncoder().encode(e.txt), n: e.n };
    } catch (e) { console.log('[exportZones] fail', e); return { error: 'zones' }; }
  }
  async function avecZones(r) {   // export d'une tuile ou d'une region : avec des sons effaces ou des lampes reglees (1.16.88), un zip du GLB, du fichier des zones et de celui des lumieres
    if (!r || !r.data) return r; const z = await zonesExport(), l = lumExport(); if (z && z.error) r.zonesFail = true; const F = [z, l].filter(x => x && x.data); if (!F.length) return r;
    return Object.assign({}, r, { name: r.name.replace(/\.glb$/i, '') + '.zip', data: zipStore([{ name: r.name, data: new Uint8Array(r.data) }, ...F.map(x => ({ name: x.name, data: x.data }))]), mime: 'application/zip', zones: z && z.data ? z.n : 0, lights: l ? l.n : 0 });
  }
  const marksSons = () => { const vus = new Set(); return zones.filter(z => { if ((z.type !== 'audio' && z.type !== 'cast') || zoneOff(z) || sonSup(z)) return false; if (!sonAmb(z)) return true; const k = sonCle(z); return !vus.has(k) && !!vus.add(k); }); };   // 1.16.44 : jour et nuit au meme endroit : un seul repere
  const marksZones = () => [...new Set(zoneHit.map(zoneOf))].filter(z => z && z.type !== 'portal' && z.type !== 'audio' && z.type !== 'cast' && (z.trigger !== 'enter' || z.type === 'video') && !zoneOff(z));   // ce qu'un clic actionne : lien, commande, image avec lien, ecran video
  function marksCount() {
    const tp = zones.filter(z => z.type === 'portal' && !zoneOff(z)).length + TPS.list.filter(e => e.at && !e.v).length;
    return { portal: tp, door: DOOR.list.length, lamp: oarLights.length + lightZones.length, vehicle: VEH.list.length + VEH.imp + PIL.size, seat: REPE.sits.length, sound: marksSons().length, zone: marksZones().length + FX.n + FEU.feux.size + SLI.list.filter(e => e.tap.length).length };
  }
  const markPlace = z => { const l = zoneLink.get(z.id), c = zoneGroup.children.find(q => q.userData.zoneId === z.id); return l ? l.box.getCenter(new THREE.Vector3()) : c ? c.getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(z.x, z.y, z.z); };
  const markSon = (m, z) => { if (sonEff(z)) m.ref = sonRef(z); if (sonAmb(z)) Object.assign(m, { id: z.id, off: sonFeu(z) || sonCoupe(z) }); return m; };
  function marksList(genres, max, loin) {   // les plus proches de l'avatar (de la camera en vue globale), a loin metres au plus
    if (!model) return []; model.updateMatrixWorld(true);
    const M = model.matrixWorld, out = [], ref = walking ? REPE.v.set(W.pos.x, W.pos.y + 1, W.pos.z).clone() : camera.position.clone(), brut = a => new THREE.Vector3(a[0], a[1], a[2]).applyMatrix4(M);
    const add = (k, n, p, o) => { const e = { k, n: String(n || '').trim().slice(0, 60), p: p.toArray(), d: p.distanceTo(ref) }; if (o) Object.defineProperty(e, 'o', { value: o }); out.push(e); }, g = new Set(genres);
    const noeud = o => { REPE.b.setFromObject(o); return REPE.b.isEmpty() ? o.getWorldPosition(new THREE.Vector3()) : REPE.b.getCenter(new THREE.Vector3()); };
    const place = markPlace;
    if (g.has('sound')) for (const z of marksSons()) { add('sound', zlabel(z) || z.id, place(z)); markSon(out[out.length - 1], z); }   // 1.16.44
    if (g.has('zone')) {
      for (const z of marksZones()) add('zone', zlabel(z) || z.id, place(z));
      const feu = (n, p, k, off) => { add('zone', n, brut(p)); Object.assign(out[out.length - 1], { id: k, off, feu: true }); };   // 1.16.45 : aussi les objets qu'un clic actionne : feux, fumees, fontaines, images
      for (const f of FX.list) if (f.dur) add('zone', f.n, brut(f.p)); else feu(f.n, f.p, f.key, !fxOn(f));
      for (const F of FEU.feux.values()) feu(F.n, F.pts[0], F.k, feuOff(F));
      for (const e of SLI.list) if (e.tap.length) add('zone', e.tap[0].n, brut(e.tap[0].p));
    }
    if (g.has('portal')) {
      for (const z of zones) if (z.type === 'portal' && !zoneOff(z)) add('portal', z.label || z.id, place(z));
      for (const e of TPS.list) if (e.at && !e.v) add('portal', e.n, brut(e.at));
    }
    if (g.has('door')) for (const d of DOOR.list) { const e = d.nodes.find(q => markLa(q.o) && visibleUp(q.o)); if (e) add('door', d.mv && d.mv[0] ? d.mv[0].parts[0].n : e.o.userData.name, noeud(e.o), e.o); else if (d.nodes.length === 0 && d.mv && d.mv[0]) add('door', d.mv[0].parts[0].n, brut(d.mv[0].parts[0].p)); }
    if (g.has('lamp')) { for (const l of oarLights) if (l.obj ? lumLa(l) && visibleUp(l.sn) : !l.sn || visibleUp(l.sn)) { add('lamp', l.name, suitPos(l, M, new THREE.Vector3())); out[out.length - 1].lum = lumRef(l); } for (const z of lightZones) add('lamp', z.label || z.id, new THREE.Vector3(z.x, z.y, z.z)); }
    if (g.has('vehicle')) {
      REPE.veh = REPE.veh.filter(markLa); const vus = new Set();
      for (const o of REPE.veh) { const t = carryNodeOf(o) || o; if (vus.has(t) || !visibleUp(o)) continue; vus.add(t); add('vehicle', (t.userData && t.userData.name) || o.userData.name || t.name, noeud(t), t); const f = REPE.src.get(o); if (f) vus.add(f); }
      for (const r of PIL.keys()) { const t = objFind(r); if (!t || vus.has(t) || !markLa(t) || !visibleUp(t)) continue; vus.add(t); add('vehicle', carryName(t), noeud(t), t); }   // 1.16.49
      if (TL.on) for (const e of VEH.list) if (!vus.has(e) && !REPE.veh.some(o => REPE.src.get(o) === e)) add('vehicle', e.n, brut(e.p));
    }
    if (g.has('seat')) {   // une seule marque par objet : un canape a trois places n'en fait pas trois
      REPE.sits = REPE.sits.filter(markLa); const vus = new Set();
      for (const o of REPE.sits) { const t = carryNodeOf(o) || o; if (vus.has(t) || !visibleUp(o) || tpSits(o)) continue; vus.add(t); add('seat', (t.userData && t.userData.name) || o.userData.name, noeud(o), o); }
    }
    return (loin > 0 ? out.filter(e => e.d <= loin) : out).sort((a, b) => a.d - b.d).slice(0, max || 30);
  }
  function marksPlace(l) {   // place a l'ecran (pixels de la page) de chaque marque, ou null hors du champ ; distance a jour
    camera.updateMatrixWorld(true); const r = dom.getBoundingClientRect(), ref = walking ? [W.pos.x, W.pos.y + 1, W.pos.z] : camera.position.toArray();
    return l.map(e => { const v = REPE.v.set(e.p[0], e.p[1], e.p[2]).applyMatrix4(camera.matrixWorldInverse); if (v.z > -0.2) return null; v.applyMatrix4(camera.projectionMatrix); if (Math.abs(v.x) > 1 || Math.abs(v.y) > 1) return null;
      return { x: r.left + (v.x + 1) / 2 * r.width, y: r.top + (1 - v.y) / 2 * r.height, d: Math.hypot(e.p[0] - ref[0], e.p[1] - ref[1], e.p[2] - ref[2]) }; });
  }
  // 1.16.47 : menu du clic long sur un repere : S'approcher. Un objet large : devant son bord, comme S'approcher de sa bulle ; sinon la place la plus degagee d'ou l'on voit le point, d'abord du cote de
  // l'avatar. Tuile pas chargee, ou vue globale : l'avatar part d'abord au point, puis se place des que le sol est la (40 s au plus)
  let NEAR = 0;
  function markNear(m) {
    if (!model || zoneEditor || !m || !Array.isArray(m.p) || m.p.length !== 3 || !m.p.every(Number.isFinite)) return false;
    if (CARRY.node) carryDrop(false);
    const T = new THREE.Vector3(m.p[0], m.p[1], m.p[2]), moi = ++NEAR, a0 = walking ? Math.atan2(W.pos.x - T.x, W.pos.z - T.z) : 0, d0 = walking ? W.pos.toArray() : null;
    const va = premier => {
      const G = W.grid; if (!walking || !G || (G.pending && G.pending(T.x, T.z))) return false;
      const sp = W.spawn.clone(); let ok = false, o = m.o && markLa(m.o) ? m.o : null;
      if (o) { REPE.b.setFromObject(o); if (REPE.b.isEmpty()) o = null; else { const s = REPE.b.getSize(new THREE.Vector3()); if (Math.max(s.x, s.z) <= 2.5) o = null; } }
      if (o) ok = carryNear(o);
      else { const b = vueDe(T, a0, 12), f = b && b.n < 10 ? [b.x, b.g, b.z] : [T.x + Math.sin(a0) * 2, T.y, T.z + Math.cos(a0) * 2]; ok = teleportTo(f, Math.atan2(f[0] - T.x, f[2] - T.z), !premier); }
      if (premier) W.spawn.copy(sp); return ok;
    };
    if (va(true)) return true;
    if (!teleportTo(m.p.slice(), a0)) return false;
    const t0 = performance.now(), it = setInterval(() => { if (moi !== NEAR || performance.now() - t0 > 40000 || va(false)) clearInterval(it); }, 300);
    return true;
  }
  let vueNette = false;   // ecran propre : les cones se cachent aussi, sans changer le choix de la touche T
  function cleanView(on) { vueNette = !!on; zoneLabelTick(); if (hoverZone) setHover(null); dirty = true; }
  function tpBind(root) { suitBind(root); root.traverse(o => { if (Array.isArray(o.userData.sits) && o.userData.sits.length && !tpSits(o)) REPE.sits.push(o); }); if (!LAMP.tp) root.traverse(o => { if (tpSits(o)) LAMP.tp++; }); tpsBind(root); vehBind(root); slidesBind(root); fxBind(root); feuBind(root); }
  // 1.16.25 : panneaux de teleportation de l'OAR (NOM.teleports.json, repere du GLB brut) : destinations pour la fenetre Arrivees (touche L), et parties a cliquer de ceux qu'un script
  // commande (cle tap ; les sieges-teleporteurs se reconnaissent dans le GLB). Le fichier dit tout, meme les panneaux des tuiles pas encore chargees
  const TPS = { list: [], n: 0, de: new WeakMap(), sans: [], non: new WeakSet() };   // sans, non : places assises lointaines qui ne sont pas des teleporteurs (cle not, 1.16.27)
  function tpsNom(e) { const n = typeof e.n === 'string' ? e.n.slice(0, 80) : ''; return !Number.isInteger(e.no) ? n : n ? tr('core.tp.num', n, e.no) : tr('core.tp.num0', e.no); }   // 1.16.26 : bouton numerote
  function tpsSet(j) {
    const v3 = a => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite);
    TPS.list = (j && j.version === 1 && Array.isArray(j.teleports) ? j.teleports : []).slice(0, 4096).filter(e => e && v3(e.to)).map(e => ({ n: tpsNom(e), at: v3(e.at) ? e.at.slice() : null, to: e.to.slice(), f: v3(e.f) ? e.f.slice() : null, tap: lampTap(e.tap), entre: e.in === true }));
    TPS.n = TPS.list.filter(e => e.tap.length).length; TPS.de = new WeakMap(); TPS.sans = lampTap(j && j.version === 1 ? j.not : null); TPS.non = new WeakSet();
    if (model) { if (TL.on) { for (const t of TL.tiles) if (t.grp) tpsBind(t.grp); } else tpsBind(model); }
    tpsTri(); return TPS.list.length;
  }
  function tpsBind(scope) {   // comme les lampes : meme nom, meme place
    if (!(TPS.n || TPS.sans.length) || !model) return;
    model.updateMatrixWorld(true); scope.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3(), par = new Map();
    for (const e of TPS.list) for (const t of e.tap) { if (!par.has(t.n)) par.set(t.n, []); par.get(t.n).push([e, t.p]); }
    for (const t of TPS.sans) { if (!par.has(t.n)) par.set(t.n, []); par.get(t.n).push([null, t.p]); }
    scope.traverse(o => { const c = o.userData && par.get(o.userData.name); if (!c) return; o.getWorldPosition(wp).applyMatrix4(inv); for (const [e, p] of c) if (Math.hypot(wp.x - p[0], wp.y - p[1], wp.z - p[2]) <= OAR_GLOW_TOL) { if (!e) { TPS.non.add(o); continue; } const l = TPS.de.get(o); if (!l) TPS.de.set(o, [e]); else if (!l.includes(e)) l.push(e); } });
  }
  // 1.16.30 : vehicules de l'OAR (NOM.vehicles.json, repere du GLB brut) : la partie qui porte le script est retrouvee par son nom et sa place ; userData.vehicle la suit dans les copies des
  // tuiles : f : avant, s : place du conducteur, d : son regard (repere du noeud), v : rapports (m/s), r : marche arriere, a : temps de reponse, snd : bruits du moteur
  const VEH = { list: [], sons: {}, sonsImp: {}, imp: 0 }, VEH_SONS_MAX = 6e6;   // 1.16.32 : sonsImp : bruits des vehicules importes (caracteres base64, au plus VEH_SONS_MAX)
  const vehSon = id => { if (id.startsWith('@m:')) return '@'; const x = Object.prototype.hasOwnProperty.call(VEH.sons, id) ? VEH.sons[id] : Object.prototype.hasOwnProperty.call(VEH.sonsImp, id) ? VEH.sonsImp[id] : null; return typeof x === 'string' ? x : null; };
  function vehLit(e) {   // reglages d'une fiche (vehicles.json, ou GLB exporte), verifies ; places et directions laissees dans leur repere
    const v3 = a => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite), num = (x, a, b) => (Number.isFinite(x) && x >= a && x <= b ? x : 0), son = x => Array.isArray(x) && typeof x[0] === 'string' && num(x[1], 0, 1) ? [x[0], x[1]] : null;
    const vs = (Array.isArray(e.v) ? e.v : []).filter(x => num(x, 0.1, 400)).slice(0, 32), syn = PIL_G.includes(e.syn) ? e.syn : '';   // 1.16.49 : syn : bruit fabrique par la page ; sub : sous-marin ; ex : place exacte
    return { t: e.t === 'boat' || e.t === 'fly' ? e.t : 'car', sub: e.sub === true, ex: e.ex === true, muet: e.mute === true, i: incOk(e.i), syn, f: v3(e.f) ? e.f : null, s: v3(e.s) ? e.s : null, z: v3(e.seat) ? e.seat : null, d: v3(e.d) ? e.d : null,
      v: vs, r: num(e.r, 0.1, 100), a: num(e.a, 0.01, 20), start: e.snd ? son(e.snd.start) : null,
      loops: syn ? pilSons(syn, vs.length ? Math.max(...vs) : DRIVE_VMAX) : (e.snd && Array.isArray(e.snd.loops) ? e.snd.loops : []).slice(0, 8).map(x => Array.isArray(x) && Number.isFinite(x[0]) && son(x.slice(1)) ? [x[0], ...son(x.slice(1))] : null).filter(Boolean) };
  }
  function vehSet(j) {
    const v3 = a => Array.isArray(a) && a.length === 3 && a.every(Number.isFinite), ok = j && j.version === 1 && Array.isArray(j.vehicles);
    VEH.sons = ok && j.sounds && typeof j.sounds === 'object' ? j.sounds : {};
    VEH.list = (ok ? j.vehicles : []).slice(0, 4096).filter(e => e && typeof e.n === 'string' && v3(e.p)).map(e => ({ n: e.n, p: e.p.slice(), ...vehLit(e) }));
    if (model) { if (TL.on) { for (const t of TL.tiles) if (t.grp) vehBind(t.grp); if (TL.moved) vehBind(TL.moved); } else vehBind(model); }
    return VEH.list.length;
  }
  function vehBind(scope) {
    if (!VEH.list.length || !model) return;
    model.updateMatrixWorld(true); scope.updateMatrixWorld(true);
    const M = model.matrixWorld, inv = new THREE.Matrix4().copy(M).invert(), par = new Map(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), z = new THREE.Vector3(), wp = new THREE.Vector3();
    for (const e of VEH.list) { if (!par.has(e.n)) par.set(e.n, []); par.get(e.n).push(e); }
    scope.traverse(o => {
      const c = o.userData && par.get(o.userData.name || ''); if (!c || (o.userData.name === undefined && !o.isMesh)) return;
      const top = carryNodeOf(o), w = top && origOf(top); m.copy(vehRepos(o, top));   // 1.16.32 : portiere fermee, roue a l'arret
      if (w) { const a = new THREE.Matrix4().compose(w.p, w.q, w.s); if (top.parent) a.premultiply(top.parent.matrixWorld); m.premultiply(new THREE.Matrix4().copy(top.matrixWorld).invert()).premultiply(a); }   // deja deplace par quelqu'un : sa place d'origine
      wp.setFromMatrixPosition(m).applyMatrix4(inv);
      const e = c.find(x => Math.hypot(wp.x - x.p[0], wp.y - x.p[1], wp.z - x.p[2]) <= OAR_GLOW_TOL); if (!e) return;
      m.decompose(z.clone(), q, z.clone()); q.invert(); const b = new THREE.Matrix4().copy(m).invert(), dir = a => a && new THREE.Vector3(...a).transformDirection(M).applyQuaternion(q).toArray();
      if (!REPE.veh.includes(o)) REPE.veh.push(o); REPE.src.set(o, e);
      o.userData.vehicle = { t: e.t, v: e.v, r: e.r, a: e.a, f: dir(e.f), d: dir(e.d), s: e.s && new THREE.Vector3(...e.s).applyMatrix4(M).applyMatrix4(b).toArray(), z: e.z && new THREE.Vector3(...e.z).applyMatrix4(M).applyMatrix4(b).toArray(), start: e.start, loops: e.loops };
    });
  }
  // 1.16.32 : la partie qui porte la fiche peut etre une portiere (racine de l'objet invisible) ou tourner : sa place porte fermee, a l'arret, sous top. Avant, portiere ouverte, l'avant et le siege tournaient avec elle
  function vehRepos(o, top) {
    const L = []; let q = o; for (; q.parent && q !== top; q = q.parent) L.push(q);
    const m = q.matrixWorld.clone(), l = new THREE.Matrix4();
    for (const x of L.reverse()) { const k = KFM.by.get(x), t = SPIN.list.find(e => e.o === x); m.multiply(k ? l.compose(k.bp, k.bq, x.scale) : t ? l.compose(x.position, t.q0, x.scale) : l.compose(x.position, x.quaternion, x.scale)); }
    return m;
  }
  // fiche a ecrire dans un objet exporte (repere du fichier : axes du monde, origine o) et ses bruits ; null : pas un vehicule, ou une partie seulement
  function vehOut(n, o) {
    if (carryNodeOf(n) !== n && !isImportedNode(n)) return null;
    const vh = vehOf(n); if (!vh) return null; n.updateWorldMatrix(true, true);
    const V = vh.V, m = vehRepos(vh.o, n), q = new THREE.Quaternion(), a = v => v.toArray().map(x => Math.round(x * 1e4) / 1e4 + 0); m.decompose(new THREE.Vector3(), q, new THREE.Vector3());
    const pt = p => a(new THREE.Vector3(...p).applyMatrix4(m).sub(o)), dir = d => a(new THREE.Vector3(...d).applyQuaternion(q)), x = { version: 1, t: V.t }, sons = {};
    if (V.v && V.v.length) x.v = V.v; if (V.r) x.r = V.r; if (V.a) x.a = V.a; if (V.f) x.f = dir(V.f); if (V.d) x.d = dir(V.d); if (V.s) x.s = pt(V.s); if (V.z) x.seat = pt(V.z); if (V.sub) x.sub = true; if (V.ex) x.ex = true; if (V.syn) x.syn = V.syn; if (V.muet) x.mute = true; if (V.i) x.i = V.i;
    const la = e => { if (e.startsWith('@')) return false; const b = vehSon(e); if (b) sons[e] = b; return !!b; }, st = V.start && la(V.start[0]) ? V.start : null, lo = (V.loops || []).filter(l => la(l[1]));
    if (st || lo.length) { x.snd = {}; if (st) x.snd.start = st; if (lo.length) x.snd.loops = lo; }
    return { scene: { vehicle: x }, asset: Object.keys(sons).length ? { vehicleSounds: sons } : null };
  }
  function vehIn(grp, asset) {   // vehicule importe : reglages verifies, dans le repere du groupe importe
    const e = grp.userData.vehicle; grp.traverse(o => { if (o.userData && o.userData.vehicle) delete o.userData.vehicle; });
    if (!e || typeof e !== 'object' || e.version !== 1) return;
    grp.userData.vehicle = vehLit(e); VEH.imp++; REPE.veh.push(grp);
    const S = asset && asset.extras && asset.extras.vehicleSounds; if (!S || typeof S !== 'object') return;
    let n = 0; for (const k in VEH.sonsImp) n += VEH.sonsImp[k].length;
    for (const k of Object.keys(S).slice(0, 16)) { const b = S[k]; if (k.length > 64 || typeof b !== 'string' || b.length > 900000 || vehSon(k) || n + b.length > VEH_SONS_MAX) continue; VEH.sonsImp[k] = b; n += b.length; }
  }
  function vehScript(n) { let r = null; n.traverse(o => { if (!r && o.userData && o.userData.vehicle && typeof o.userData.vehicle === 'object') r = { o, V: o.userData.vehicle }; }); return r; }
  function vehOf(n) { const b = vehScript(n), c = PIL.size ? PIL.get(objRef(n)) : null; return c ? pilMix(n, c, b) : b; }
  // 1.16.49 : objets rendus pilotables par le createur, comme s'ils avaient un script de vehicule OpenSim. PIL : reference -> { t : genre, f : avant, m : vitesse maximale (m/s), b : bruit 0 ou 1, s et d : place
  // et regard du conducteur ou null } (directions et place dans le repere de l'objet). Partage par le message objveh, garde par le serveur, ecrit dans extras.pilote par les exports. Pose sur un vehicule de
  // l'OAR, le reglage le corrige : ses rapports, ses bruits et sa place restent tant qu'ils ne sont pas changes. PIL_FILE : lu dans le fichier ; PIL_OFF : retires
  const PIL = new Map(), PIL_FILE = new Map(), PIL_OFF = new Set(), PIL_G = ['car', 'moto', 'boat', 'fly', 'heli', 'sub'], PIL_M = [2, 3, 5, 8, 10, 15, 20, 30, 40, 60, 80, 120]; let PIL_UI = null, pilFl = null;
  const pilSons = (g, m) => [[0, '@m:' + g + ':0', 0.5], [0.15 * m, '@m:' + g + ':1', 0.6], [0.55 * m, '@m:' + g + ':2', 0.7]];   // bruits de moteur de la page (SND)
  // 1.16.53 : regime du bruit de la page (vitesse de lecture) : voiture et moto montent dans chacun de leurs quatre rapports, puis retombent ; les autres montent avec la vitesse. Moto (se conduit comme une voiture) et helicoptere (comme un engin volant) : genres du createur, sinon reconnus au nom
  const VEH_MOTO = /moto(?!r)|motor[ _-]?(bike|cycle)|bike|scooter|vespa|harley|chopper/i, VEH_HELI = /h[ée]li(?!os|um)|copter|chopper/i, RAP_B = [0, 0.18, 0.4, 0.68, 1], RAP_D = [0.85, 1.15, 1.25, 1.35];
  function vehGenre(V, n) {   // un de PIL_G ; le choix du createur passe avant le nom
    if (V.g) return V.g; if (V.sub || pilNom(n)) return 'sub'; if (V.syn) return V.syn;
    const nom = [carryName(n), n.name, (n.userData && n.userData.importName) || ''].join(' '); return V.t === 'car' && VEH_MOTO.test(nom) ? 'moto' : V.t === 'fly' && VEH_HELI.test(nom) ? 'heli' : V.t;
  }
  function motTaux(id, av, V) {
    if (!id.startsWith('@m:')) return 1; const g = id.split(':')[1], r = Math.min(1, av / (V.v && V.v.length ? Math.max(...V.v) : DRIVE_VMAX));
    if (g === 'car' || g === 'moto') { if (r < 0.02) return 0.8; let i = 0; while (i < 3 && r >= RAP_B[i + 1]) i++; return RAP_D[i] + (r - RAP_B[i]) / (RAP_B[i + 1] - RAP_B[i]) * (1.8 - RAP_D[i]); }
    return g === 'boat' ? 0.8 + 0.7 * r : g === 'fly' ? 0.8 + 0.5 * r : g === 'heli' ? 0.88 + 0.22 * r : 0.8 + 0.45 * r;
  }
  // 1.16.51 : boucles de moteur d'un vehicule (V : sa fiche ; n : l'objet) : celles de son script si on les a, sinon celles de la page pour son genre, meme sans reglage du createur ; rien s'il l'a rendu muet,
  // ni pour ce qui n'a pas de moteur d'apres son nom (velo, voilier...), sauf si le createur demande du bruit
  const VEH_L = new WeakMap(), VEH_CALME = /bicycl|bike-rot|v[ée]lo\b|\bsail|voilier|folkboat|ocean race|cano[eë]|kayak|rowboat|barque|surf|skate|horse|cheval/i;
  function vehBruits(V, n) {
    let L = VEH_L.get(V); if (L) return L; L = V.muet ? [] : (V.loops || []).filter(x => vehSon(x[1]));
    if (!L.length && !V.muet && (V.c || !VEH_CALME.test([carryName(n), n.name].join(' ')))) L = pilSons(vehGenre(V, n), V.v && V.v.length ? Math.max(...V.v) : DRIVE_VMAX);
    VEH_L.set(V, L); return L;
  }
  const pilR = a => a.map(x => Math.round(x * 1e4) / 1e4 + 0);
  function pilOk(e) {
    const v3 = (a, l) => Array.isArray(a) && a.length === 3 && a.every(x => Number.isFinite(x) && Math.abs(x) <= l);
    if (!e || typeof e !== 'object' || !PIL_G.includes(e.t) || !v3(e.f, 1.01) || Math.hypot(...e.f) < 0.5 || !Number.isFinite(e.m) || e.m < 1 || e.m > 400 || (e.b !== 0 && e.b !== 1)) return null;
    const s = v3(e.s, 1e5) ? pilR(e.s) : null; return { t: e.t, f: pilR(e.f), m: Math.round(e.m * 10) / 10, b: e.b, s, d: s && v3(e.d, 1.01) ? pilR(e.d) : null, i: s && incOk(e.i) ? pilR(e.i) : null };
  }
  const pilNom = n => SUB_NOM.test([carryName(n), n.name, (n.userData && n.userData.importName) || ''].join(' '));
  const pilQ = n => n.getWorldQuaternion(new THREE.Quaternion()).invert();
  function pilVers(vh, n) {   // d'une fiche (repere de la partie qui la porte) au repere de l'objet
    const m = vehRepos(vh.o, n), q = new THREE.Quaternion(), i = new THREE.Matrix4().copy(n.matrixWorld).invert(), qi = pilQ(n); m.decompose(new THREE.Vector3(), q, new THREE.Vector3());
    return { pt: p => (p ? pilR(new THREE.Vector3(...p).applyMatrix4(m).applyMatrix4(i).toArray()) : null), dir: d => (d ? pilR(new THREE.Vector3(...d).applyQuaternion(q).applyQuaternion(qi).toArray()) : null) };
  }
  // axe long d'un nuage de points a plat [x, z, x, z...] : angle (radians) depuis x. Pour chaque angle, la part de l'empreinte qui retombe sur elle-meme de l'autre cote d'un axe ; une portiere ou une ombre qui
  // depasse compte peu. L'axe de depart est garde s'il vaut presque autant
  function pilAxe(P) {
    if (P.length < 6) return 0; const D = Math.PI / 180, N = 56; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
    for (let i = 0; i < P.length; i += 2) { x0 = Math.min(x0, P[i]); x1 = Math.max(x1, P[i]); z0 = Math.min(z0, P[i + 1]); z1 = Math.max(z1, P[i + 1]); }
    const c = Math.max(x1 - x0, z1 - z0, 0.01) / 48, G = new Float64Array(N * N), S = new Float64Array(N * N), Z = new Float64Array(N * N), Q = [], M = [0, 0]; let T = 0;
    for (let i = 0; i < P.length; i += 2) { const k = (Math.floor((P[i + 1] - z0) / c) + 4) * N + Math.floor((P[i] - x0) / c) + 4; G[k]++; S[k] += P[i]; Z[k] += P[i + 1]; }
    for (let k = 0; k < N * N; k++) if (G[k]) { const w = Math.sqrt(G[k]), x = S[k] / G[k], z = Z[k] / G[k]; Q.push(x, z, w); T += w; M[0] += x * w; M[1] += z * w; G[k] = w; } M[0] /= T; M[1] /= T;
    const lu = (x, z) => { const a = (x - x0) / c + 3.5, b = (z - z0) / c + 3.5, i = Math.floor(a), j = Math.floor(b); if (i < 0 || j < 0 || i > N - 2 || j > N - 2) return 0; const u = a - i, v = b - j, k = j * N + i; return (G[k] * (1 - u) + G[k + 1] * u) * (1 - v) + (G[k + N] * (1 - u) + G[k + N + 1] * u) * v; };
    const note = (t, d) => { const nx = -Math.sin(t), nz = Math.cos(t); let s = 0; for (let i = 0; i < Q.length; i += 3) { const e = Q[i] * nx + Q[i + 1] * nz - d; s += Math.min(Q[i + 2], lu(Q[i] - 2 * e * nx, Q[i + 1] - 2 * e * nz)); } return s / T; };
    const milieu = t => { const L = [], nx = -Math.sin(t), nz = Math.cos(t); for (let i = 0; i < Q.length; i += 3) L.push([Q[i] * nx + Q[i + 1] * nz, Q[i + 2]]); L.sort((a, b) => a[0] - b[0]); let s = 0; for (const [e, w] of L) { s += w; if (s >= T / 2) return e; } return 0; };
    let b = [-1, 0, 0]; const vois = (t, d, h) => { let r = -1; for (let k = -4; k <= 4; k++) { const s = note(t, d + k * h); if (s > r) r = s; if (s > b[0]) b = [s, t, d + k * h]; } return r; };
    const n0 = Math.max(vois(0, milieu(0), c), vois(Math.PI / 2, milieu(Math.PI / 2), c)); for (let g = 2; g < 180; g += 2) vois(g * D, milieu(g * D), c);
    if (b[0] < 0.5 || n0 >= b[0] - 0.02) b = [n0, 0, 0]; else { const t = b[1], d = b[2]; for (let g = -2; g <= 2; g += 0.25) vois(t + g * D, d, c / 4); }
    let u2 = 0, w2 = 0; const k = Math.cos(b[1]), s = Math.sin(b[1]); for (let i = 0; i < Q.length; i += 3) { const x = Q[i] - M[0], z = Q[i + 1] - M[1]; u2 += (x * k + z * s) ** 2 * Q[i + 2]; w2 += (z * k - x * s) ** 2 * Q[i + 2]; }
    return b[1] + (w2 > 1.04 * u2 ? Math.PI / 2 : 0);   // symetrique en long ou en travers : l'etendue tranche
  }
  function pilAvant(n) {   // avant propose : l'axe long de l'objet, dans le sens le plus proche du regard
    n.updateWorldMatrix(true, true); const q = n.getWorldQuaternion(new THREE.Quaternion()), v = new THREE.Vector3(), c = n.getWorldPosition(new THREE.Vector3()); let ax = 1, az = 0, bh = -1;
    for (const t of [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) { v.set(...t).applyQuaternion(q); const h = Math.hypot(v.x, v.z); if (h > bh) { bh = h; ax = v.x / h; az = v.z / h; } }
    // 1.16.58 : l'axe est celui de la symetrie gauche / droite de l'objet vu de dessus (le plus petit rectangle, 1.16.56, se trompait de 4 degres sur une vraie voiture, de 36 avec des vitres ouvertes) ; sans ses portieres
    const P = [], K = []; n.traverse(o => { if (o !== n && o.visible && o.userData.porte === true) K.push(o); });
    for (const o of K) o.visible = false; try { drivePoints(n, (x, y, z) => { const dx = x - c.x, dz = z - c.z; P.push(dx * ax + dz * az, -dx * az + dz * ax); }); } finally { for (const o of K) o.visible = true; }
    if (P.length < 60000) {   // peu de sommets (voiture en prims) : des points le long des aretes de chaque triangle, tous les 5 cm
      const m = P.length - P.length % 6; for (let i = 0; i < m && P.length < 400000; i += 6) for (const [u, v] of [[0, 2], [2, 4], [4, 0]]) { const x = P[i + u], z = P[i + u + 1], dx = P[i + v] - x, dz = P[i + v + 1] - z, k = Math.min(400, Math.floor(Math.hypot(dx, dz) / 0.05)); for (let j = 1; j < k; j++) P.push(x + dx * j / k, z + dz * j / k); }
    }
    const t = pilAxe(P); if (t) [ax, az] = [ax * Math.cos(t) - az * Math.sin(t), az * Math.cos(t) + ax * Math.sin(t)];
    const y = W.view === 'tps' ? W.tyaw : W.yaw; if (-Math.sin(y) * ax - Math.cos(y) * az < 0) { ax = -ax; az = -az; }
    return pilR(v.set(ax, 0, az).applyQuaternion(q.invert()).toArray());
  }
  function pilDe(n, vh, place) {   // reglage tire d'un vehicule deja reconnu ; place : avec sa place (export d'un objet importe)
    n.updateWorldMatrix(true, true); const V = vh.V, k = pilVers(vh, n), z = place && V.z ? k.pt(V.z) : null;
    return pilOk({ t: vehGenre(V, n), f: k.dir(V.f) || pilAvant(n), m: V.v && V.v.length ? Math.max(1, ...V.v) : DRIVE_VMAX, b: vehBruits(V, n).length ? 1 : 0, s: z, d: z ? k.dir(V.d) : null, i: z ? V.i : null });
  }
  function pilMix(n, c, b) {   // fiche complete : le reglage du createur, sur celle du script s'il y en a une
    const B = b && b.V, bv = B && B.v && B.v.length ? B.v : null, k = bv ? c.m / Math.max(...bv) : 1, r = x => Math.round(x * 10) / 10;
    const V = { c: true, t: c.t === 'boat' ? 'boat' : c.t === 'fly' || c.t === 'heli' ? 'fly' : 'car', g: c.t, sub: c.t === 'sub', f: c.f, v: bv ? bv.map(x => Math.max(0.1, r(x * k))) : [0.2, 0.45, 0.7, 1].map(x => Math.max(0.5, r(x * c.m))), r: bv && B.r ? Math.max(0.1, r(B.r * k)) : Math.max(1, Math.min(5, r(c.m / 3))), a: (B && B.a) || 1, start: null, loops: [], s: null, z: c.s, d: c.d, i: c.i, ex: !!c.s, syn: '', muet: !c.b };
    if (c.b) { if (B && ((B.loops || []).some(x => vehSon(x[1])) || (B.start && vehSon(B.start[0])))) {   /* 1.16.50 : des bruits cites par le script mais absents : ceux de la page */ V.start = B.start; V.loops = (B.loops || []).map(x => [x[0] * k, x[1], x[2]]); V.syn = B.syn || ''; } else { V.syn = c.t; V.loops = pilSons(c.t, c.m); } }
    if (!c.s && B) { n.updateWorldMatrix(true, true); const t = pilVers(b, n); V.z = t.pt(B.z); V.s = t.pt(B.s); V.d = t.dir(B.d); V.ex = !!B.ex; V.i = B.i || null; }
    return { o: n, V };
  }
  function pilSet(ref, c, remote) {   // c null : l'objet redevient ce qu'il etait
    if (c) { PIL.set(ref, c); PIL_OFF.delete(ref); } else { PIL.delete(ref); PIL_OFF.add(ref); }
    for (const e of MOTS.m.values()) e.o = undefined;
    if (DRIVE.on && CARRY.node && objRef(CARRY.node) === ref) { const vh = vehOf(CARRY.node); DRIVE.veh = vh ? vh.V : null; if (DRIVE.veh && DRIVE.g >= DRIVE.veh.v.length) DRIVE.g = Math.max(0, DRIVE.veh.v.length - 1); DRIVE.mk = ''; if (!DRIVE.veh && onMotor) onMotor(null); }   // 1.16.51
    if (!remote) { mien(ref, 'veh'); markEdited(); crSync(); if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objveh', ref, v: c, file: PIL_FILE.has(ref) })); }
    modsChanged(); dirty = true;
  }
  function pilApply(ref, v) { if (typeof ref !== 'string' || !ref || ref.length > 300) return; const c = v === null ? null : pilOk(v); if (c || v === null) pilSet(ref, c, true); }   // venu du serveur
  function pilFromFile(root) {
    const L = []; if (root) root.traverse(o => { if (o.userData && o.userData.pilote) L.push(o); }); if (!L.length) return;
    const M = refTable(); for (const o of L) { const c = pilOk(o.userData.pilote), r = c && objRefT(o, M); if (!r) continue; PIL_FILE.set(r, JSON.stringify(c)); if (!PIL.has(r) && !PIL_OFF.has(r)) PIL.set(r, c); } modsChanged();
  }
  function pilExtras(n, ref) { const c = ref ? PIL.get(ref) : null; if (c) { if (!n.extras) n.extras = {}; n.extras.pilote = Object.assign({}, c); } else if (PIL_OFF.has(ref) && n.extras) delete n.extras.pilote; }
  // 1.16.77 : objets qui font danser, choisis par le createur (l'orbe de danse, ou n'importe quel objet). DAN : reference -> { d : danse }. Partage par le message objdance, garde par le serveur, ecrit dans
  // extras.danse par les exports, comme PIL. Un clic d'un visiteur le fait danser (message dance, avec la reference de l'objet) ; un autre clic, ou un pas, l'arrete. Changer la danse de l'objet change celle de tous
  // ses danseurs. Les mouvements (avatars/dances.json, memes nombres que AV_FEM) ne sont demandes au site qu'a la premiere danse.
  const DAN = new Map(), DAN_FILE = new Map(), DAN_OFF = new Set(); let DAN_UI = null, danMoi = '', danP = null, danLib = null, danCh = null, danT = 0, danTimer = 0, onDanses = null, onDanse = null;
  const danOk = v => (v && typeof v === 'object' && typeof v.d === 'string' && /^[\w-]{1,24}$/.test(v.d) ? { d: v.d } : null), danRef = r => (typeof r === 'string' && r && r.length <= 300 ? r : ''), danDe = r => { const c = r ? DAN.get(r) : null; return c ? c.d : ''; };
  const danHeure = () => { const t = syNow(); return t === null ? Date.now() / 1000 : t; };
  function danCharge() {
    if (danCh) return danCh; if (!onDanses) return Promise.resolve(null);
    return danCh = Promise.resolve().then(onDanses).then(j => {
      const L = new Map(); for (const x of (j && Array.isArray(j.dances) ? j.dances : []).slice(0, 200)) { const D = x && x.data; if (!danOk({ d: x && x.id }) || !Array.isArray(D) || !(D[0] >= 0.5 && D[0] <= 120) || !Number.isInteger(D[1]) || D[1] < 2 || D[1] > 1800 || typeof D[2] !== 'string' || !/^[A-Za-z0-9+/]+=*$/.test(D[2]) || atob(D[2]).length !== D[1] * 94) continue; L.set(x.id, { data: D.slice(0, 3), names: x.names || {} }); }
      if (!L.size) throw new Error('aucune danse'); danLib = L; dirty = true; return L;
    }).catch(e => { console.log('[danse]', e); setTimeout(() => { danCh = null; }, 30000); return null; });
  }
  function danSet(ref, c, remote) {
    if (c) { DAN.set(ref, c); DAN_OFF.delete(ref); } else { DAN.delete(ref); DAN_OFF.add(ref); if (danMoi === ref) danStop(); }
    if (!remote) { mien(ref, 'dance'); markEdited(); crSync(); if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objdance', ref, v: c, file: DAN_FILE.has(ref) })); }
    modsChanged(); dirty = true;
  }
  function danApply(ref, v) { if (!danRef(ref)) return; const c = v === null ? null : danOk(v); if (c || v === null) danSet(ref, c, true); }
  function danFromFile(root) {
    const L = []; if (root) root.traverse(o => { if (o.userData && o.userData.danse) L.push(o); }); if (!L.length) return;
    const M = refTable(); for (const o of L) { const c = danOk(o.userData.danse), r = c && objRefT(o, M); if (!r) continue; DAN_FILE.set(r, JSON.stringify(c)); if (!DAN.has(r) && !DAN_OFF.has(r)) DAN.set(r, c); } modsChanged();
  }
  function danExtras(n, ref) { const c = ref ? DAN.get(ref) : null; if (c) { if (!n.extras) n.extras = {}; n.extras.danse = Object.assign({}, c); } else if (DAN_OFF.has(ref) && n.extras) delete n.extras.danse; }
  function danEnvoi() {   // au plus toutes les 300 ms, la derniere valeur part toujours
    clearTimeout(danTimer); if (!P.ws || P.ws.readyState !== 1 || !P.id) return;
    const w = 300 - (performance.now() - danT); if (w > 0) { danTimer = setTimeout(danEnvoi, w); return; } danT = performance.now(); P.ws.send(JSON.stringify({ t: 'dance', ref: danMoi || null }));
  }
  function danStop() { if (!danMoi) return; danMoi = ''; danP = null; danEnvoi(); dirty = true; if (onDanse) onDanse(''); }
  function danClic(ref) {
    if (danMoi === ref) { danStop(); return; } if (W.seat) seatOff(true); if (W.fly) toggleFly();
    danMoi = ref; danP = W.pos.clone(); danCharge(); if (W.view === 'fps') setView('tps'); danEnvoi(); dirty = true; if (onDanse) onDanse(danDe(ref));
  }
  function danTick() { if (danMoi && (!walking || !DAN.has(danMoi) || DELETED.has(danMoi) || W.seat || W.fly || DRIVE.on || Math.hypot(W.pos.x - danP.x, W.pos.z - danP.z) > 0.3)) danStop(); }
  function danCible(o) { if (!DAN.size) return ''; const t = pilTop(o), r = t && objRef(t); return r && DAN.has(r) ? r : ''; }
  // 1.16.79 : le DJ designe pose l'orbe et choisit la danse des objets qui font deja danser ; meme si les objets ne sont pas modifiables, il deplace et efface une orbe importee
  // 1.16.82 : les orbes posees par le bouton (import_orbe_...) : un second clic les efface toutes ; effacees, elles ne laissent rien dans « Modifies » ni sur le serveur
  const ORBE = /^(import:)?import_orbe_/, orbesLa = () => [...DAN.keys()].filter(r => ORBE.test(r) && !DELETED.has(r));
  function orbeRetire() { if (!danDroit()) return 0; const L = orbesLa(); for (const r of L) { const n = objFind(r); if (n) deleteNode(n); else { objDelApply(r, true); objDelSend(r, true); } } modsChanged(); return L.length; }
  const danDj = () => cfg.danseSeul === true || (V.djId !== 0 && V.djId === P.id),   /* 1.16.85 : danseSeul : page autonome sans serveur de presence */
    danDroit = () => isCreator162() || danDj(), danOrbe = n => { if (!danDj() || !n) return false; const r = objRef(n); return !!r && /^(import:)?import_/.test(r) && DAN.has(r);   /* 1.16.82 : en tuiles, la reference commence par import: ; le DJ n'y deplacait pas son orbe */ };
  function danState(n, g) { if (!danDroit() || !n || g.length > 1 || FINE || pilTop(n) !== n) return null; const ref = objRef(n); return ref && (isCreator162() || DAN.has(ref)) ? { on: DAN.has(ref), d: danDe(ref), ui: DAN_UI === n, off: isCreator162(), orbe: danOrbe(n) } : null; }
  function danAct(n, act) {
    if (!danDroit() || pilTop(n) !== n) return false; const ref = objRef(n); if (!ref || !(isCreator162() || DAN.has(ref))) return false;
    if (act === 'dan') { DAN_UI = DAN_UI === n ? null : n; PIL_UI = PORTE_UI = null; danCharge(); return true; }
    if (act === 'dan:off') { if (!DAN.has(ref) || !isCreator162()) return false; danSet(ref, null); DAN_UI = null; return true; }
    const c = danOk({ d: act.slice(4) }); if (!c) return false; danSet(ref, c); return true;
  }
  // 1.16.88 : regler une lampe de l'OAR depuis la page : allumee ou non, couleur, force, portee. LUM : reference « lum:place » (la place de la lampe dans NOM.lights.json, comme sa cle « lamp: ») -> { o, c, i, r },
  // chacun facultatif ; ce qui manque vient du fichier (l.b). Partage par le message objlight, garde par le serveur comme le reste (createur : garde ; visiteur et DJ : oublie quand le salon se vide), ecrit dans
  // NOM.lights.json par lumExport. Une lampe a script, ou la lumiere d'un feu, s'allume et s'eteint par son propre chemin (lampSet, fxClick, feuClick) : le meme etat que par un clic dans la region.
  const LUM = new Map(), LUM_I = 3, LUM_R = 60, lumRef = l => l.obj || 'lum:' + l.key.slice(5), lumDe = ref => oarLights.filter(l => lumRef(l) === ref), lumDroit = () => editOK() || danDj();
  // 1.16.89 : faire eclairer un objet : LUM garde aussi { p, c, i, r, o } sous la reference de l'objet ; p : place de la lampe dans son repere. Sa lampe est ajoutee a la fin de oarLights (l.obj : la reference) et suit
  // l'objet par l.sn, l.sl comme les autres. Ecrit dans extras.lumiere par les exports ; LUM_FILE : lu dans le fichier ; LUM_OFF : retires
  const LUM_FILE = new Map(), LUM_OFF = new Set(), LUM_NEUF = { c: '#ffd9a0', i: 1, r: 8 }, lumObj = r => typeof r === 'string' && !!r && r.length <= 300 && !r.startsWith('lum:'), lumLa = l => !!l.sn && markLa(l.sn);
  let lumT = 0;
  function lumLampe(ref) {   // cree, change ou retire la lampe d'un objet ; vrai si le nombre a change
    const v = LUM.get(ref), a = lumDe(ref)[0]; if (a) { if (v) { lumPose(a); return false; } oarLights = oarLights.filter(l => l !== a); }
    else { if (!v) return false; const l = { obj: ref, name: '', fa: [], p: [0, 0, 0], fo: 1, fl: false, nt: false, dc: null, cb: null, off: false, inv: false, key: 'lamp:' + ref, tap: [], imp: true, sn: null, sl: new THREE.Vector3(), b: { c: lumRgb(LUM_NEUF.c), nc: null, it: LUM_NEUF.i, rd: LUM_NEUF.r, o: null } }; oarLights = oarLights.concat(l); lumPose(l); lumT = 0; lumCherche(performance.now()); }
    oarPoolSet(); return true;
  }
  function lumCherche(now) {   // deux fois par seconde : l'objet de chaque lampe, s'il vient d'arriver (tuile, import) ou a change de noeud
    if (now - lumT < 500 || !model) return; lumT = now; let k = 8, vu = false;
    for (const l of oarLights) if (l.obj && !lumLa(l) && !(now < l.at) && k-- > 0) { let n = null; try { n = objFind(l.obj); } catch (e) {} l.sn = n && markLa(n) ? n : null; if (!l.sn) { l.at = now + 2000; continue; } l.at = 0; l.name = carryName(n); lumPlace(l); vu = true; }
    if (vu) { lightLast = 0; if (oarOv || TL.on) oarOvBuild(); dirty = true; }
  }
  function lumPlace(l) { if (!lumLa(l) || !model) return; l.sn.updateWorldMatrix(true, false); l.p = model.worldToLocal(l.sl.clone().applyMatrix4(l.sn.matrixWorld)).toArray(); l.pl = true; }
  function lumFromFile(root) {
    const L = []; if (root) root.traverse(o => { if (o.userData && o.userData.lumiere) L.push(o); }); if (!L.length) return; const M = refTable(); let k = false;
    for (const o of L) { const v = lumOk(o.userData.lumiere), r = v && v.p && objRefT(o, M); if (!r || !lumObj(r)) continue; LUM_FILE.set(r, JSON.stringify(v)); if (!LUM.has(r) && !LUM_OFF.has(r)) { LUM.set(r, v); if (lumLampe(r)) k = true; } } if (k) lumVu(true); modsChanged();
  }
  function lumExtras(n, ref) { const v = ref && lumObj(ref) ? LUM.get(ref) : null; if (v) { if (!n.extras) n.extras = {}; n.extras.lumiere = JSON.parse(JSON.stringify(v)); } else if (LUM_OFF.has(ref) && n.extras) delete n.extras.lumiere; }
  function lumPeut(n) { const r = n && model && !FINE && pilTop(n) === n ? objRef(n) : ''; return r && lumObj(r) && !LUM.has(r) ? r : ''; }
  function lumCree() {   // au centre de l'objet choisi ; rend sa reference
    const n = PICK.node, r = lumDroit() && !PICK.terr && lumPeut(n); if (!r || DELETED.has(r)) return null; const b = nodeBox(n, new THREE.Box3()); if (b.isEmpty()) return null;
    lumSet(r, Object.assign({ p: lumLocal(n, b.getCenter(new THREE.Vector3())) }, LUM_NEUF)); return r;
  }
  const lumLocal = (n, w) => n.worldToLocal(w).toArray().map(x => Math.round(x * 1e6) / 1e6 + 0);
  function lumHaut(ref, y) {   // hauteur de la lampe au-dessus du bas de l'objet, et celle de l'objet ; y : la change
    const l = lumDe(ref)[0]; if (!l || !l.obj || !lumLa(l)) return null; const b = nodeBox(l.sn, new THREE.Box3()); if (b.isEmpty()) return null; const w = suitPos(l, model.matrixWorld, new THREE.Vector3()), H = b.max.y - b.min.y;
    if (y !== undefined) { w.y = b.min.y + Math.min(H * 1.25 + 0.5, Math.max(0, y)); lumRegle(ref, { p: lumLocal(l.sn, w) }); } return { h: w.y - b.min.y, H };
  }
  const lumHex = c => '#' + c.map(v => Math.round(Math.min(1, Math.max(0, v)) * 255).toString(16).padStart(2, '0')).join(''), lumRgb = h => [1, 3, 5].map(k => Math.round(parseInt(h.slice(k, k + 2), 16) / 255 * 1e4) / 1e4);
  function lumOk(v) {
    if (!v || typeof v !== 'object') return null; const o = {}; if (Array.isArray(v.p) && v.p.length === 3 && v.p.every(x => Number.isFinite(x) && Math.abs(x) <= 1e6)) o.p = v.p.slice(); if (v.o === 0 || v.o === 1) o.o = v.o; if (typeof v.c === 'string' && /^#[0-9a-f]{6}$/.test(v.c)) o.c = v.c;
    if (Number.isFinite(v.i) && v.i >= 0 && v.i <= LUM_I) o.i = Math.round(v.i * 1000) / 1000; if (Number.isFinite(v.r) && v.r >= 0.1 && v.r <= LUM_R) o.r = Math.round(v.r * 1000) / 1000; return Object.keys(o).length ? o : null;
  }
  function lumPose(l) {   // reglage du fichier, puis celui de LUM
    const v = LUM.get(lumRef(l)) || {}, b = l.b; l.c = v.c ? lumRgb(v.c) : b.c; l.nc = v.c ? null : b.nc; l.mc = !!v.c; l.it = v.i !== undefined ? v.i : b.it; l.rd = v.r !== undefined ? v.r : b.rd; l.o = v.o !== undefined ? v.o === 1 : b.o; if (l.obj && v.p) { l.sl.fromArray(v.p); lumPlace(l); }
  }
  function lumVu(c) { LAMP.v++; for (const q of oarPool) q.sig = null; lightLast = 0; if (oarOv) { if (c) oarOvBuild(); else oarOvSync(); } dirty = true; try { window.dispatchEvent(new Event('glb2html-lum')); } catch (e) {} }
  function lumSet(ref, v, remote) {
    const a = (LUM.get(ref) || {}).c, obj = lumObj(ref); let k = false; if (v) { LUM.set(ref, v); LUM_OFF.delete(ref); } else { LUM.delete(ref); if (obj) LUM_OFF.add(ref); else OBJ_KEEP.delete(ref); }
    if (obj) k = lumLampe(ref); else for (const l of lumDe(ref)) lumPose(l); lumVu(k || a !== (v || {}).c);
    if (!remote) { mien(ref, 'light'); markEdited(); crSync(); if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objlight', ref, v, file: LUM_FILE.has(ref) || undefined })); } modsChanged();
  }
  function lumApply(ref, v) { const obj = lumObj(ref); if (!obj && (typeof ref !== 'string' || !/^lum:[-\d.,]{5,60}$/.test(ref))) return; const c = lumOk(v); if (v === null || (c && !!c.p === obj)) lumSet(ref, c, true); }
  function lumObjet(n) {   // lampes de l'objet clique, la plus proche du point clique d'abord
    const t = n && model ? pilTop(n) : null; if (!t || !oarLights.length) return []; suitLie(t); const ref = objRef(t), M = model.matrixWorld, p = PICK.pt || t.getWorldPosition(new THREE.Vector3());
    return [...new Set(oarLights.filter(l => l.obj ? l.obj === ref : l.sn === t).map(l => [l, suitPos(l, M, new THREE.Vector3()).distanceTo(p)]).sort((a, b) => a[1] - b[1]).map(x => lumRef(x[0])))];
  }
  function lumInfo(ref) {
    const l = lumDe(ref)[0]; if (!l) return null; const F = feuLampe(l), v = LUM.get(ref);
    return { ref, name: l.name, on: oarLit(l), night: l.nt && l.o === null, bouge: F !== true, c: lumHex(l.c), i: l.it, r: l.rd, mod: !!v, obj: !!l.obj, haut: lumHaut(ref), coupe: cfg.spots === false || LIGHT.off.has(OAR_ID) || oarDose() <= 0 };
  }
  function lumRegle(ref, x) { const l = lumDe(ref)[0]; if (!l || !lumDroit()) return false; const v = lumOk(Object.assign({}, LUM.get(ref), x)); if (!v) return false; lumSet(ref, v); return true; }
  function lumBascule(ref) {
    const l = lumDe(ref)[0]; if (!l || !lumDroit()) return false; const F = feuLampe(l); if (F === true) return false;
    if (F) feuClick(F); else if (l.fx) fxClick([l.fx]); else if (l.cb !== null) { for (const q of lumDe(ref)) lampSet(q, !q.inv); lampDit(l.key, () => ({ open: l.inv })); lumVu(false); } else return lumRegle(ref, { o: oarLit(l) ? 0 : 1 });
    return true;
  }
  function lumOrigine(ref) { if (!lumDroit() || !LUM.has(ref)) return false; lumSet(ref, null); return true; }
  let lumRep = null;
  function lumMontre(ref) {   // la lampe choisie, montree 4 s a travers les murs
    if (lumRep) { scene.remove(lumRep); disposeObject(lumRep); lumRep = null; dirty = true; } const l = lumDe(ref)[0]; if (!l || !model) return; const g = lumRep = new THREE.Group();
    for (const [r, col, o] of [[0.16, 0x000000, 998], [0.11, 0xffffff, 999]]) { const q = new THREE.Mesh(new THREE.OctahedronGeometry(r), new THREE.MeshBasicMaterial({ color: col, depthTest: false, transparent: true, toneMapped: false, fog: false })); q.renderOrder = o; q.raycast = () => {}; g.add(q); }
    g.name = 'lumRepere'; suitPos(l, model.matrixWorld, g.position); scene.add(g); dirty = true; setTimeout(() => { if (lumRep === g) lumMontre(''); }, 4000);
  }
  const lumModif = () => [...LUM.keys()].filter(r => !lumObj(r) && lumDe(r).length).length;
  function lumExport() {   // NOM.lights.json a jour (createur) ; null s'il n'y a rien a ecrire
    if (!isCreator162() || !lumModif()) return null; const j = JSON.parse(JSON.stringify(oarJson || { version: 1, frame: 'gltf', lights: [] })); if (!Array.isArray(j.lights)) j.lights = [];
    const cle = e => (e && Array.isArray(e.position) ? 'lum:' + e.position.map(v => Number(v).toFixed(2)).join(',') : ''); let n = 0;
    for (const [ref, v] of LUM) {
      if (lumObj(ref)) continue;
      let L = j.lights.filter(e => cle(e) === ref); if (!L.length) { const l = lumDe(ref)[0]; if (!l || !l.fx || !l.fx.lum) continue; const e = JSON.parse(JSON.stringify(l.fx.lum)); if (!e.name) e.name = l.name; j.lights.push(e); L = [e]; }   // lumiere d'un feu a menu : elle n'etait que dans NOM.effects.json
      for (const e of L) { if (v.c) { e.color = lumRgb(v.c); if (e.night) e.nightColor = e.color.slice(); } if (v.i !== undefined) e.intensity = v.i; if (v.r !== undefined) e.radius = v.r; if (v.o === 0) e.off = true; if (v.o === 1) { delete e.off; delete e.night; delete e.nightColor; delete e.dayColor; } } n++;
    }
    const f = String(cfg.lightsUrl || '').split(/[?#]/)[0].split('/').pop(); let nom = ''; try { nom = decodeURIComponent(f); } catch (e) {}
    return n ? { name: nom || (String(cfg.room || 'region').replace(/[^\w-]+/g, '_') || 'region') + '.lights.json', data: new TextEncoder().encode(JSON.stringify(j, null, 1)), n } : null;
  }
  const pilTop = n => (n ? (isImportedNode(n) ? importedTop(n) : carryNodeOf(n)) : null);
  function pilState(n, g) {   // pour la bulle : null si l'objet ne peut pas l'etre
    if (!isCreator162() || !n || g.length > 1 || FINE || pilTop(n) !== n) return null; const ref = objRef(n); if (!ref) return null;
    const c = PIL.get(ref), vh = vehOf(n), x = c || (vh ? pilDe(n, vh) : null); return { on: !!x, man: !!c, oar: !!vehScript(n), ui: PIL_UI === n, t: x ? x.t : '', m: x ? x.m : 0, b: x ? x.b : 0, seat: !!(c && c.s) };
  }
  function pilAct(n, act) {
    if (!isCreator162() || pilTop(n) !== n) return false;
    if (act === 'pil') { PIL_UI = PIL_UI === n ? null : n; PORTE_UI = null; return true; }
    const ref = objRef(n), a = act.slice(4), vh = vehOf(n); if (!ref) return false;
    if (a === 'off') { if (!PIL.has(ref)) return false; pilSet(ref, null); if (!vehScript(n)) PIL_UI = null; return true; }
    let c = PIL.get(ref) || (vh ? pilDe(n, vh) : null); if (!c && !PIL_G.includes(a)) return false;
    c = Object.assign({}, c || { f: pilAvant(n), m: a === 'fly' || a === 'heli' ? 30 : a === 'car' || a === 'moto' ? 20 : 10, b: 1, s: null, d: null });
    if (PIL_G.includes(a)) { c.t = a; if ((PIL.has(ref) || vh) && !vehScript(n)) { const f = pilAvant(n), h = f.reduce((s, v, i) => s + v * c.f[i], 0); c.f = h < -0.3 ? f.map(v => -v + 0) : f; } }   // 1.16.58 : recliquer un genre refait l'avant, du meme cote (avant : garde, meme de travers)
    else if (a === 'av' || /^r:-?\d+$/.test(a)) { const g = a === 'av' ? 90 : parseInt(a.slice(2), 10), q = n.getWorldQuaternion(new THREE.Quaternion()), v = new THREE.Vector3(...c.f).applyQuaternion(q).applyAxisAngle(new THREE.Vector3(0, 1, 0), g * Math.PI / 180); c.f = pilR(v.applyQuaternion(q.invert()).toArray()); }
    else if (a === 'plus') c.m = PIL_M.find(x => x > c.m) || c.m;
    else if (a === 'moins') c.m = [...PIL_M].reverse().find(x => x < c.m) || c.m;
    else if (a === 'son') c.b = c.b ? 0 : 1;
    else return false;
    c = pilOk(c); if (!c) return false; pilSet(ref, c); if (a === 'av' || a[1] === ':' || PIL_G.includes(a)) pilFleche(n, c); return true;
  }
  function pilFleche(n, c) {   // l'avant choisi, montre 6 s par une fleche visible a travers l'objet
    if (pilFl) { scene.remove(pilFl); disposeObject(pilFl); pilFl = null; }
    const b = nodeBox(n, new THREE.Box3()); if (b.isEmpty()) return; const v = new THREE.Vector3(...c.f).applyQuaternion(n.getWorldQuaternion(new THREE.Quaternion())), s = b.getSize(new THREE.Vector3()), L = Math.max(1.2, Math.min(6, Math.max(s.x, s.z) * 0.6)), g = pilFl = new THREE.Group();
    const m = (geo, k, col, o) => { const q = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: col, depthTest: false, transparent: true, toneMapped: false, fog: false })); q.renderOrder = o; q.raycast = () => {}; g.add(q); return q; };
    for (const [e, col, o] of [[0.05 * L, 0x000000, 998], [0, 0xffffff, 999]]) { m(new THREE.CylinderGeometry(0.04 * L + e * 0.5, 0.04 * L + e * 0.5, 0.7 * L + e, 8), e, col, o).position.y = 0; m(new THREE.ConeGeometry(0.13 * L + e, 0.3 * L + e * 1.5, 16), e, col, o).position.y = 0.5 * L; }
    g.name = 'pilFleche'; b.getCenter(g.position); g.position.y = b.max.y + 0.3; g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.setY(0).normalize()); scene.add(g); dirty = true;
    setTimeout(() => { if (pilFl === g) { scene.remove(g); disposeObject(g); pilFl = null; dirty = true; } }, 6000);
  }
  function pilBruit() {   // 1.16.51 : au volant : bruit du moteur, coupe ou remis pour tous (createur)
    const n = CARRY.node; if (!DRIVE.on || !n || !isCreator162() || pilTop(n) !== n) return null; const ref = objRef(n), vh = vehOf(n), c = ref && vh && (PIL.get(ref) || pilDe(n, vh)); if (!c) return null;
    pilSet(ref, Object.assign({}, c, { b: c.b ? 0 : 1 })); return !c.b;
  }
  function pilGarde() {   // au volant : la place reglee par le pave devient celle de tous les conducteurs
    const D = DRIVE, n = CARRY.node; if (!D.on || !D.sp || !n || !isCreator162() || pilTop(n) !== n) return false;
    const ref = objRef(n), vh = vehOf(n), c0 = ref && (PIL.get(ref) || (vh ? pilDe(n, vh) : null)); if (!c0) return false;
    n.updateWorldMatrix(true, false); const y = ajYaw(), s = new THREE.Vector3(D.sp.x, D.sp.y + SIT_H, D.sp.z).applyMatrix4(new THREE.Matrix4().copy(n.matrixWorld).invert()), d = new THREE.Vector3(-Math.sin(y), 0, -Math.cos(y)).applyQuaternion(pilQ(n)), c = pilOk(Object.assign({}, c0, { s: s.toArray(), d: d.toArray(), i: ajInc() })); if (!c) return false;
    const lie = AJ.l, o = ajLitTout(); clearTimeout(AJ.t); delete o[AJ.k]; try { localStorage.setItem(ajCle(), JSON.stringify(o)); } catch (e) {}
    pilSet(ref, c); D.seat = driveSeat(n, vehOf(n)); ajOuvre(D.seat, true); AJ.v.set(0, 0, 0); AJ.a = AJ.p = AJ.r = 0; AJ.l = lie; AJ.open = true; ajGarde(); driveSeatTick(); return true;
  }
  function tpsPres(l, pt) {   // 1.16.26 : plusieurs boutons sur la meme partie visible (les autres sont invisibles) : le plus proche du point clique
    if (l.length < 2 || !pt) return l[0];
    const p = model.worldToLocal(pt.clone()), d = e => (e.at ? Math.hypot(p.x - e.at[0], p.y - e.at[1], p.z - e.at[2]) : 1e9);
    return l.reduce((a, b) => (d(b) < d(a) ? b : a));
  }
  // 1.16.27 : rien sous l'arrivee a 40 m : on n'y va pas (chute de 1 380 m vue sur Alpha Centauri Trek). Tuile pas chargee : on ne sait pas
  function tpsVide(p) {
    if (!walking || !W.grid || (TL.on && TG.pending(p[0], p[2]))) return false;
    const g = W.grid.ground(p[0], p[2], p[1] + 2); return g !== null && g < p[1] - 40;
  }
  // 1.16.28 : le tri par la page, qui connait le vrai decor (l'outil ne voit que des boites) : une arrivee sans rien dessous sort de la liste. A l'entree en promenade, puis a chaque tuile chargee
  function tpsTri() {
    let n = 0; if (!model || !walking || !W.grid || !TPS.list.length) return;
    model.updateMatrixWorld(true);
    for (const e of TPS.list) if (!e.v && !e.entre && tpsVide(tpsDest(e).pos)) { e.v = true; n++; }
    if (n && onTps) onTps();
  }
  const tpsMort = p => TPS.list.some(e => { if (!e.v) return false; const q = tpsDest(e).pos; return Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]) < 0.1; });
  function tpsDest(e) {   // arrivee et regard dans la page
    const p = new THREE.Vector3(...e.to).applyMatrix4(model.matrixWorld), f = e.f && new THREE.Vector3(...e.f).transformDirection(model.matrixWorld);
    return { pos: p.toArray(), yaw: f && Math.hypot(f.x, f.z) > 0.05 ? Math.atan2(-f.x, -f.z) : undefined };
  }
  function tpsList() {   // une ligne par destination (a 3 m pres ; 15 m pour deux du meme nom, 1.16.26), avec le nom que le plus de panneaux lui donnent
    if (!model) return [];
    model.updateMatrixWorld(true); const out = [];
    for (const e of TPS.list) {
      if (e.entre || e.v) continue;
      const d = tpsDest(e), g = out.find(q => Math.hypot(q.pos[0] - d.pos[0], q.pos[1] - d.pos[1], q.pos[2] - d.pos[2]) <= (e.n && q.noms.has(e.n) ? 15 : 3));
      if (g) { g.nb++; if (e.n) g.noms.set(e.n, (g.noms.get(e.n) || 0) + 1); } else out.push(Object.assign(d, { nb: 1, noms: new Map(e.n ? [[e.n, 1]] : []) }));
    }
    return out.map(g => ({ pos: g.pos, yaw: g.yaw, nb: g.nb, name: [...g.noms].sort((a, b) => b[1] - a[1])[0]?.[0] || '' }));
  }
  // la lampe ou le siege-teleporteur que porte la partie cliquee : elle-meme, ou l'objet entier s'il est petit (un panneau, pas une maison)
  const feuVu = F => FEU.feux.get(F.k) === F && (F.nodes.length > 0 || cfg.oarParticles !== false);
  function clicOf(o) {
    let p = o; while (p && p !== model && !(p.userData && p.userData.name)) p = p.parent;
    if (!p || p === model) return null;
    const c = clicAutre(p), E = FX.n ? (FX.de.get(p) || []).filter(fxSert) : [];   // 1.16.41 : flammes, bruit et lampe d'un seul geste
    if (E.length) return Object.assign(c || {}, { fx: E });
    const F = FEU.feux.size && (!c || c.lamp) ? FEU.de.get(p) || FEU.de.get(o) : null; return F && feuVu(F) ? Object.assign(c || {}, { feu: F }) : c;   // 1.16.45
  }
  function clicAutre(p) {
    const L = cfg.spots !== false && !LIGHT.off.has(OAR_ID) && LAMP.de.get(p); if (L) return { lamp: L };
    const T = TPS.n ? TPS.de.get(p) : null; if (T) return { to: T };   // 1.16.25
    const S = SLI.n && slidesOn() ? SLI.de.get(p) : null; if (S) return { slide: S };   // 1.16.36
    if (LAMP.tp) for (let q = p, k = 0; q && q !== model && k < 8; q = q.parent, k++) if (tpSits(q)) { let n = 0; if (q !== p) q.traverse(x => { if (x.isMesh) n++; }); return n <= 20 ? { tp: q } : null; }
    return null;
  }
  const clicNb = () => DAN.size + DOOR.list.length + LAMP.n + LAMP.tp + TPS.n + SLI.n + FX.n + FEU.feux.size;
  function clicAt(nx, ny) {   // { door }, { lamp } ou { tp, pt } sous le pointeur, a portee de l'avatar ; null
    if (!clicNb() || !walking || zoneEditor || CARRY.node || DRIVE.on) return null;
    camera.updateMatrixWorld(true); tpV.set(nx, ny); tpRay.setFromCamera(tpV, camera);
    for (const h of tpRay.intersectObject(model, true)) {
      const eteint = !h.object.visible && h.object.parent && FEU.de.get(h.object);   // 1.16.45 : flamme sans support : eteinte, elle se rallume en cliquant a sa place
      if (eteint && eteint.seul && feuOff(eteint) && visibleUp(h.object.parent) && h.point.distanceTo(DOOR.v.set(W.pos.x, W.pos.y + 0.9, W.pos.z)) <= DOOR_CLIC) return { feu: eteint, pt: h.point.clone() };
      if (!h.object.isMesh || !h.object.visible || !visibleUp(h.object)) continue;
      if (h.point.distanceTo(DOOR.v.set(W.pos.x, W.pos.y + 0.9, W.pos.z)) > DOOR_CLIC) return null;
      const pt = mergedPart(h.object, h.faceIndex), o = pt ? pt.node : h.object, d = doorsOn() ? doorOf(o) : null;
      { const r = danCible(o); if (r) return { danse: r }; }   // 1.16.77
      if (d && d.nodes.length) return { door: d };
      const c = clicOf(o); if (c) c.pt = h.point.clone(); return c;
    }
    return null;
  }
  function clicDo(c) {   // vrai : le clic a servi
    if (c.danse) { danClic(c.danse); return true; }   // 1.16.77
    if (c.door) { doorToggle(c.door); return true; }
    if (c.fx) { fxClick(c.fx, c.lamp); if (!c.slide && !c.to && !c.tp) return true; }   // 1.16.41 : le halo d'un teleporteur part avec lui
    else if (c.feu) { feuClick(c.feu, c.lamp); return true; }   // 1.16.45
    else if (c.lamp) { lampClick(c.lamp); return true; }
    if (c.slide) { slideClick(c.slide); return true; }   // 1.16.36
    if (c.to) { const d = tpsDest(tpsPres(c.to, c.pt)); if (onPick) onPick(null, 0, 0); if (tpsVide(d.pos)) { if (onCarry) onCarry('tpvide', ''); return true; } return teleportTo(d.pos, d.yaw); }   // 1.16.25
    if (onPick) onPick(null, 0, 0); const s = tpOf(c.tp); if (!s) { if (onCarry) onCarry('tpvide', ''); return true; } return teleportTo(s.p.toArray(), s.yaw);   // 1.16.30 : la place de la partie cliquee, pas celles du batiment entier (fleches d'Hometown : un siege ordinaire du meme objet passait devant, et le clic ouvrait le menu)
  }
  function doorFar(k, open, c, muet) {   // etat venu d'un autre visiteur, ou garde par le serveur a l'arrivee
    if (k.startsWith('slide:')) { slideFar(k, open); return; }   // 1.16.36
    if (k.startsWith('fx:')) { fxFar(k, open, c); return; }   // 1.16.41
    if (k.startsWith('son:')) { sonPut(k, open); return; }   // 1.16.44
    if (k.startsWith('lamp:')) { const l = LAMP.byKey.get(k); if (l) lampSet(l, open); else if (open) { if (LAMP.late.size < 512) LAMP.late.add(k); } else LAMP.late.delete(k); return; }
    const d = DOOR.byKey.get(k); if (!d) { if (open) { if (DOOR.late.size < 512) DOOR.late.set(k, c); } else DOOR.late.delete(k); return; }
    DOOR.late.delete(k); doorSet(d, open, c, muet);
  }
  function doorWelcome(m) { for (const e of (Array.isArray(m.doors) ? m.doors : []).slice(0, 512)) if (e && typeof e.k === 'string') doorFar(e.k, true, Number(e.c) > 0 ? Number(e.c) : 0, true); }
  function doorToggle(d) {
    doorSet(d, !d.open, d.close); d.tient = false; doorSend(d, d.close);
    if (d.lien) for (const q of DOOR.list) if (q !== d && q.lien === d.lien && q.open !== d.open) { doorSet(q, d.open, q.close); q.tient = false; doorSend(q, q.close); }   // 1.16.5 : portes liees
    return d.open;
  }
  const doorFree = () => walking && doorsOn() && !zoneEditor && !CARRY.node && !DRIVE.on;
  function doorOf(o) { for (let p = o; p && p !== model; p = p.parent) { const d = PORTE_DE.get(p); if (d) return d; const t = PORTE_T.get(p); if (t) return t; } return null; }
  // porte visee : premier element visible sous le pointeur, a DOOR_CLIC m au plus de l'avatar
  function doorAt(nx, ny) {
    if (!DOOR.list.length || !doorFree()) return null;
    camera.updateMatrixWorld(true); tpV.set(nx, ny); tpRay.setFromCamera(tpV, camera);
    for (const h of tpRay.intersectObject(model, true)) {
      if (!h.object.isMesh || !h.object.visible || !visibleUp(h.object)) continue;
      const pt = mergedPart(h.object, h.faceIndex), d = doorOf(pt ? pt.node : h.object);
      return d && d.nodes.length && h.point.distanceTo(DOOR.v.set(W.pos.x, W.pos.y + 0.9, W.pos.z)) <= DOOR_CLIC ? d : null;
    }
    return null;
  }
  const doorPousse = () => performance.now() - (W.chocT || -1e9) < 300;   // l'avatar avance contre un obstacle
  function doorPres(d) {   // l'avatar est-il assez pres pour l'ouvrir ? rend 'near', 'pass' ou ''
    const M = model.matrixWorld, y = W.pos.y + 0.9;
    for (const n of d.near) if (DOOR.v.set(n.p[0], n.p[1], n.p[2]).applyMatrix4(M).distanceTo(DOOR.w.set(W.pos.x, y, W.pos.z)) <= n.r) return 'near';
    for (const z of d.zones) {
      DOOR.v.set(W.pos.x, y, W.pos.z).applyMatrix4(DOOR.m.copy(M).invert()).sub(DOOR.w.set(z.p[0], z.p[1], z.p[2])).applyQuaternion(DOOR.q.set(z.q[0], z.q[1], z.q[2], z.q[3]).invert());
      if (Math.abs(DOOR.v.x) <= z.h[0] + 0.4 && Math.abs(DOOR.v.y) <= z.h[1] + 0.9 && Math.abs(DOOR.v.z) <= z.h[2] + 0.4) return 'pass';
    }
    if (d.bump && d.nodes.length) {
      if (!d.bxOk && d.s === 0) { d.bx.makeEmpty(); for (const e of d.nodes) d.bx.expandByObject(e.o); d.bxOk = true; }
      const b = d.bx, g = doorPousse() ? Math.max(DOOR_BUMP, W.choc + 0.05) : DOOR_BUMP;   // 1.16.20 : arrete par un obstacle, il touche la porte de plus loin que DOOR_BUMP quand les images sont lentes
      if (d.bxOk && W.pos.x >= b.min.x - g && W.pos.x <= b.max.x + g && W.pos.z >= b.min.z - g && W.pos.z <= b.max.z + g && y >= b.min.y - 0.9 && y <= b.max.y + 0.9) return 'pass';
    }
    return '';
  }
  function doorTick(now) {
    const dt = Math.min(0.5, Math.max(0, (now - DOOR.t) / 1000)); DOOR.t = now;   // heure reelle : une image lente ne ralentit pas la porte
    if (!DOOR.list.length || !model) return;
    const pas = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 1e9 : dt;
    if (now - DOOR.last > 150) {
      DOOR.last = now;
      for (let i = DOOR.nodes.length - 1; i >= 0; i--) { const e = DOOR.nodes[i]; let o = e.o; while (o.parent) o = o.parent; if (o !== scene) { DOOR.nodes.splice(i, 1); KFM.by.delete(e.o); e.door.nodes = e.door.nodes.filter(x => x !== e); } }
      if (doorFree()) for (const d of DOOR.list) {
        if (!d.near.length && !d.zones.length && !d.bump) continue;
        const pr = doorPres(d);
        if (pr && !d.open && (!d.dedans || (pr === 'pass' && d.s === 0 && doorPousse()))) {    doorSet(d, true, pr === 'near' ? DOOR_HOLD : d.close); d.tient = pr === 'near'; d.renouv = now; doorSend(d, pr === 'near' ? DOOR_HOLD : d.close); }
        else if (pr === 'near' && d.tient && d.open && now - d.renouv > 4000) { d.renouv = now; doorSet(d, true, DOOR_HOLD); doorSend(d, DOOR_HOLD); }   // il est toujours la : la porte reste ouverte
        else if (!pr && d.dedans && d.tient && d.open) { d.tient = false; const c = d.close || 1; doorSet(d, true, c); doorSend(d, c); }
        d.dedans = !!pr;
      }
    }
    for (const d of DOOR.list) {
      if (d.open && ((d.end && now > d.end) || !doorsOn())) { doorNoise(d, false); d.open = false; d.end = 0; d.tient = false; }
      if (CARRY.node && d.nodes.some(e => { for (let q = e.o; q; q = q.parent) if (q === CARRY.node) return e.o === CARRY.node; return false; })) { d.open = false; d.s = 0; continue; }   // porte en main : fermee (kfmRest)
      const but = d.open ? d.d : 0; if (d.s === but) continue;
      d.s = d.s < but ? Math.min(but, d.s + pas) : Math.max(but, d.s - pas); d.bxOk = false;
      for (const e of d.nodes) doorPose(e, d.s);
    }
  }
  function spinReset() {
    for (const e of SPIN.list) { e.o.quaternion.copy(e.q0); e.o.updateMatrix(); e.a = 0; }
    dirty = true;
  }
  // 1.16.56 : un objet ne tourne plus si on a efface sa partie principale (celle du script) ou son socle (une partie effacee qui couvre au moins la moitie de l'objet vu de dessus), ni quand on le conduit ;
  // un vehicule conduit ou deplace ne se remet pas a tourner
  function spinArret(o) {
    for (let q = o; q; q = q.parent) if (q === CARRY.node) return DRIVE.on || CARRY_FOR_DRIVE;
    const top = pilTop(o); if (top && CARRY_ORIG.has(top) && vehOf(top)) return true;
    let r = false, b = null; const s = new THREE.Vector3();
    o.traverse(q => {
      if (r || q === o || q.visible || !DELETED.has(objRef(q))) return; if (q.userData.ownPart && q.parent === o) { r = true; return; }
      if (!b) { b = nodeBox(o, new THREE.Box3()).getSize(new THREE.Vector3()); } nodeBox(q, new THREE.Box3()).getSize(s); r = s.x * s.z >= 0.5 * b.x * b.z && s.y < b.y;
    });
    return r;
  }
  // copie a exporter : un objet qui ne tourne plus, ou un vehicule qui tourne tout entier (sur un plateau), n'emporte pas sa rotation
  function spinCopie(n, clone) { const A = [], B = []; n.traverse(o => A.push(o)); clone.traverse(o => B.push(o)); A.forEach((o, i) => { if (B[i] && Array.isArray(o.userData.spin) && ((o === n && vehOf(n)) || spinArret(o))) delete B[i].userData.spin; }); }
  function spinTick(now) {
    if (!SPIN.list.length || cfg.oarSpin === false || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    camera.updateMatrixWorld(); SPIN.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); SPIN.fr.setFromProjectionMatrix(SPIN.m);
    const t = now / 1000;
    for (let i = SPIN.list.length - 1; i >= 0; i--) {
      const e = SPIN.list[i];
      let o = e.o, vis = true;
      for (; o.parent; o = o.parent) if (!o.visible) vis = false;
      if (!e.o.visible) vis = false;
      if (o !== scene) { SPIN.list.splice(i, 1); continue; }   // modele remplace, tuile dechargee
      if (!vis) continue;
      e.o.getWorldPosition(SPIN.p);
      if (SPIN.p.distanceTo(camera.position) - e.r > SPIN_DIST) continue;
      if (e.r > 0 ? !SPIN.fr.intersectsSphere(SPIN.sp.set(SPIN.p, e.r)) : !SPIN.fr.containsPoint(SPIN.p)) continue;
      if (!(now < e.at)) { e.at = now + 500; const st = spinArret(e.o); if (st && !e.st && !CARRY_ORIG.has(pilTop(e.o)) && e.a) { e.o.quaternion.copy(e.q0); e.o.updateMatrix(); e.a = 0; dirty = true; } e.st = st; }   // arrete : a sa place du fichier, la meme pour tous
      if (e.st) { if (CARRY_ORIG.has(pilTop(e.o))) e.a = e.w * t; continue; }
      const a = e.w * t, d = (a - e.a) % (2 * Math.PI);
      e.a = a;
      if (!d) continue;
      e.o.quaternion.premultiply(SPIN.q.setFromAxisAngle(e.ax, d)).normalize();
      e.o.updateMatrix(); dirty = true;
    }
  }
  // 1.15.261 : prims souples des OAR (PathCurve 128). oar2glb (1.15.259) pose extras.flexi = {s, t, d, g, w, f} sur le noeud de la partie. Calcul de la
  // visionneuse (llflexibleobject.cpp, doFlexibleUpdate) : chaine de 2^s sections ancree au bas de l'axe Z du noeud, poussee par la gravite, le vent et la force
  // propre, ramenee par la tension, freinee par le frottement, angle entre deux sections limite ; pas fixe de 1/60 s. convoar dessine ces prims d'un seul
  // tenant : la page les redecoupe en FLEX_K tranches le long de Z (geometrie a part, l'originale est gardee : exports, case decochee). La region n'a pas de
  // vent dans la page : flexVent en donne un, doux et variable. Sans vent (w = 0) : la partie prend sa courbure de repos une fois, puis ne coute plus rien
  // (sauf si on la deplace). Seulement a moins de FLEX_DIST m, FLEX_MAX parties agitees au plus (les plus proches), dans le champ. Jamais dans la fusion ni dans
  // la grille de collision (parties fantomes).
  const FLEX_DIST = 60, FLEX_MAX = 250, FLEX_K = 8, FLEX_DT = 1 / 60, FLEX_TRI = 20000;
  const FLEX = { list: [], act: [], rest: [], src: new WeakMap(), sel: 0, last: 0, ms: 0, rm: null, m: new THREE.Matrix4(), fr: new THREE.Frustum(), sp: new THREE.Sphere(),
    a: new THREE.Vector3(), b: new THREE.Vector3(), c: new THREE.Vector3(), w: new THREE.Vector3(), pos: new THREE.Vector3(), scl: new THREE.Vector3(), nq: new THREE.Quaternion(),
    iq: new THREE.Quaternion(), pq: new THREE.Quaternion(), dq: new THREE.Quaternion(), hq: new THREE.Quaternion(), z: new THREE.Vector3(),
    fp: Array.from({ length: FLEX_K + 1 }, () => new THREE.Vector3()), fm: Array.from({ length: FLEX_K + 1 }, () => new THREE.Matrix4()) };
  const flexGeo = o => FLEX.src.get(o.geometry) || o.geometry;   // geometrie du fichier (droite) d'un mesh, plie ou non : exports
  const flexCalme = () => { if (!FLEX.rm && window.matchMedia) FLEX.rm = window.matchMedia('(prefers-reduced-motion: reduce)'); return !!(FLEX.rm && FLEX.rm.matches); };
  function flexBind(root) {
    root.traverse(o => {
      const f = o.userData && o.userData.flexi;
      if (!f || typeof f !== 'object' || ![f.s, f.t, f.d, f.g, f.w].every(Number.isFinite)) return;
      // meshes de la partie elle-meme : le noeud (une matiere) ou ses primitives (sans transformation ni clef phantom), jamais les parties liees rangees sous lui
      const ms = o.isMesh ? [o] : o.children.filter(c => c.isMesh && typeof c.userData.phantom !== 'boolean' && !c.userData.flexi && c.position.lengthSq() === 0 && Math.abs(c.quaternion.w) === 1);
      if (!ms.length) return;
      const v = Array.isArray(f.f) && f.f.length === 3 && f.f.every(Number.isFinite) ? f.f : [0, 0, 0];
      FLEX.list.push({ o, ms, n: 1 << Math.max(0, Math.min(3, Math.round(f.s))), t: f.t, d: f.d, g: f.g, w: f.w, f: new THREE.Vector3(v[0], v[1], v[2]), root, geo: null, bad: false, S: null, dist: 0, me: new Float64Array(16), awake: 0 });
    });
    FLEX.sel = 0;
  }
  // un triangle coupe par les plans des tranches ; sommet = [t, composantes...], t = place le long de l'axe, de 0 a FLEX_K
  function flexCut(tri, emit) {
    let poly = tri;
    const lerp = (a, b, k) => { const u = (k - a[0]) / (b[0] - a[0]), r = a.map((x, i) => x + (b[i] - x) * u); r[0] = k; return r; };
    const lo = Math.min(tri[0][0], tri[1][0], tri[2][0]), hi = Math.max(tri[0][0], tri[1][0], tri[2][0]);
    const fan = p => { for (let i = 2; i < p.length; i++) emit(p[0], p[i - 1], p[i]); };
    for (let k = Math.floor(lo + 1e-4) + 1; k < hi - 1e-4; k++) {
      const under = [], over = [];
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        if (a[0] <= k) under.push(a);
        if (a[0] >= k) over.push(a);
        if ((a[0] < k && b[0] > k) || (a[0] > k && b[0] < k)) { const c = lerp(a, b, k); under.push(c); over.push(c); }
      }
      fan(under); poly = over;
    }
    fan(poly);
  }
  function flexBuild(e) {
    let z0 = Infinity, z1 = -Infinity, r2 = 0, nt = 0; const v = FLEX.a;
    for (const m of e.ms) {
      const g = flexGeo(m), p = g.attributes.position, ix = g.index, c = ix ? ix.count : p.count; nt += c / 3;
      if (nt > FLEX_TRI) break;
      for (let i = 0; i < c; i++) { v.fromBufferAttribute(p, ix ? ix.getX(i) : i); if (v.z < z0) z0 = v.z; if (v.z > z1) z1 = v.z; r2 = Math.max(r2, v.x * v.x + v.y * v.y); }
    }
    const L = z1 - z0;
    if (!(L > 0.01) || nt > FLEX_TRI) { e.bad = true; return false; }
    e.z0 = z0; e.L = L; e.r = L + Math.sqrt(r2); e.geo = [];
    for (const m of e.ms) {
      const g0 = flexGeo(m), ix = g0.index, cnt = ix ? ix.count : g0.attributes.position.count;
      const names = Object.keys(g0.attributes), at = names.map(n => g0.attributes[n]), va = at.map(readAttr), ip = 1 + at.slice(0, names.indexOf('position')).reduce((s, a) => s + a.itemSize, 0);
      // readAttr (1.15.283) : dans un GLB compresse, les normales sont entrelacees et n'ont pas getComponent : la prim souple plantait au moment de plier
      const rd = i => { const r = [0]; at.forEach((a, q) => { for (let k = 0; k < a.itemSize; k++) r.push(va[q][i * a.itemSize + k]); }); r[0] = Math.min(FLEX_K, Math.max(0, (r[ip + 2] - z0) / L * FLEX_K)); return r; };
      const seen = new Map(), out = [], idx = [];
      const add = r => { const k = r.map(x => Math.round(x * 1e5)).join(); let i = seen.get(k); if (i === undefined) { i = out.length; seen.set(k, i); out.push(r); } idx.push(i); };
      for (let i = 0; i + 2 < cnt; i += 3) flexCut([0, 1, 2].map(k => rd(ix ? ix.getX(i + k) : i + k)), (a, b, c) => { add(a); add(b); add(c); });
      const g = new THREE.BufferGeometry(), bend = {}; let off = 1;
      names.forEach((n, q) => {
        const s = at[q].itemSize, d = new Float32Array(out.length * s);
        out.forEach((r, i) => { for (let k = 0; k < s; k++) d[i * s + k] = r[off + k]; });
        off += s; const ba = new THREE.BufferAttribute(d, s);
        if (n === 'position' || n === 'normal') { ba.setUsage(THREE.DynamicDrawUsage); bend[n] = { a: ba, b: d.slice() }; }
        g.setAttribute(n, ba);
      });
      g.setIndex(idx);
      if (!g0.boundingBox) g0.computeBoundingBox();
      g.boundingBox = g0.boundingBox.clone();   // taille annoncee, prise en main : celles de la prim droite
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, z0), e.r);   // toutes les courbures possibles
      FLEX.src.set(g, g0);
      e.geo.push({ m, g, g0, pos: bend.position, nor: bend.normal, t: Float32Array.from(out, r => r[0]) });
    }
    return true;
  }
  // vent de la page (m/s, repere du monde) : direction qui tourne lentement, rafales, decale d'un endroit a l'autre
  function flexVent(p, t, out) {
    const s = 5 * (1 + 0.6 * Math.sin(t * 0.9 + p.x * 0.35 + p.z * 0.25) + 0.35 * Math.sin(t * 2.3 + p.x * 0.8 - p.z * 0.6 + p.y));
    const a = 0.8 + 0.7 * Math.sin(t * 0.13) + 0.5 * Math.sin(t * 0.7 + p.x * 0.1 + p.z * 0.07);
    return out.set(Math.cos(a) * s, 0.5 * Math.sin(t * 1.7 + p.x + p.z), Math.sin(a) * s);
  }
  // pose du noeud dans le monde ; rend vrai si elle a change depuis la derniere fois
  function flexPose(e) {
    const a = e.o.matrixWorld.elements, b = e.me; let ch = false;
    for (let i = 0; i < 16; i++) if (Math.abs(a[i] - b[i]) > 1e-5) { ch = true; break; }
    if (ch) for (let i = 0; i < 16; i++) b[i] = a[i];
    return ch;
  }
  function flexStep(e, n, t, wind) {
    const S = e.S, F = FLEX, N = e.n, a = F.a, b = F.b, c = F.c;
    e.o.matrixWorld.decompose(F.pos, F.nq, F.scl);
    const sl = e.L * F.scl.z / N, ff = sl * FLEX_DT, maxA = Math.atan(sl * 2), wf = wind ? e.w * 0.1 * ff : 0;
    const tf = Math.min(0.99, e.t * 0.1 * (1 - Math.pow(0.85, FLEX_DT * 30))), mom = 1 / Math.max(1, Math.pow(10, (e.d * 2 + 1) * FLEX_DT));
    F.b.set(0, 0, e.z0).applyMatrix4(e.o.matrixWorld);
    if (S[0].p.distanceToSquared(F.b) > 4) flexDroit(e);   // teleporte, ou premiere fois : on repart de la prim droite
    S[0].p.copy(F.b); S[0].d.set(0, 0, 1).applyQuaternion(F.nq);
    e.parent.copy(e.root.quaternion); c.copy(e.f).applyQuaternion(e.parent).multiplyScalar(ff);   // force propre : repere de la region (tournee avec elle)
    F.z.copy(c); let mv = 0;
    for (let k = 0; k < n; k++) {
      S[0].q.copy(F.nq); F.pq.copy(F.nq); mv = 0;
      if (wf) flexVent(S[0].p, t + k * FLEX_DT, F.w).multiplyScalar(wf);
      for (let i = 1; i <= N; i++) {
        const s = S[i], p = S[i - 1]; b.copy(s.p);
        s.p.y -= e.g * ff; if (wf) s.p.add(F.w); s.p.add(F.z);
        a.copy(i === 1 ? S[0].d : S[i - 2].d).multiplyScalar(sl).sub(c.copy(s.p).sub(p.p)); s.p.addScaledVector(a, tf);
        s.p.addScaledVector(s.v, mom);
        a.copy(s.p).sub(p.p); if (a.lengthSq() < 1e-12) a.copy(p.d); a.normalize();
        F.dq.setFromUnitVectors(p.d, a);
        const an = 2 * Math.acos(Math.min(1, Math.abs(F.dq.w)));
        if (an > maxA) F.dq.copy(F.hq.identity().slerp(F.dq, maxA / an));
        s.d.copy(p.d).applyQuaternion(F.dq).normalize();
        s.p.copy(p.p).addScaledVector(s.d, sl);
        F.pq.premultiply(F.dq).normalize(); s.q.copy(F.pq);
        if (i > 1) p.q.premultiply(F.hq.identity().slerp(F.dq, 0.5));
        s.v.copy(s.p).sub(b); const l = s.v.lengthSq(); if (l > 1) s.v.normalize(); mv = Math.max(mv, l);
      }
    }
    return Math.sqrt(mv);   // plus grand deplacement du dernier pas (m)
  }
  function flexDroit(e) {
    e.o.matrixWorld.decompose(FLEX.pos, FLEX.nq, FLEX.scl);
    if (!e.S) { e.S = Array.from({ length: e.n + 1 }, () => ({ p: new THREE.Vector3(), d: new THREE.Vector3(), v: new THREE.Vector3(), q: new THREE.Quaternion() })); e.parent = new THREE.Quaternion(); }
    e.S.forEach((s, i) => { s.p.set(0, 0, e.z0 + e.L * i / e.n).applyMatrix4(e.o.matrixWorld); s.d.set(0, 0, 1).applyQuaternion(FLEX.nq); s.q.copy(FLEX.nq); s.v.set(0, 0, 0); });
    FLEX.b.copy(e.S[0].p);
  }
  // sections -> tranches (interpolation cubique de la visionneuse, remapSections), puis sommets dans le repere du noeud
  function flexWrite(e) {
    const F = FLEX, S = e.S, N = e.n, tan = (i, o) => o.copy(S[Math.min(N, i + 1)].p).sub(S[Math.max(0, i - 1)].p).multiplyScalar(i > 0 && i < N ? 0.5 : 1);
    e.o.matrixWorld.decompose(F.pos, F.nq, F.scl); F.iq.copy(F.nq).invert();
    for (let k = 0; k <= FLEX_K; k++) {
      const u = k * N / FLEX_K, i = Math.min(N - 1, Math.floor(u)), t = u - i, D = S[i].p, Q = S[i + 1].p, C = tan(i, F.a), E = tan(i + 1, F.b), P = F.fp[k];
      for (const x of ['x', 'y', 'z']) { const X = Q[x] - D[x] - C[x], Y = E[x] - C[x], A = Y - 2 * X, B = X - A; P[x] = t * t * (t * A + B) + t * C[x] + D[x]; }
      P.sub(F.pos).applyQuaternion(F.iq).divide(F.scl);
      F.fm[k].makeRotationFromQuaternion(F.dq.copy(S[i].q).slerp(S[i + 1].q, t).premultiply(F.iq));
    }
    for (const h of e.geo) {
      const o = h.pos.a.array, b = h.pos.b, no = h.nor && h.nor.a.array, nb = h.nor && h.nor.b;
      for (let i = 0, j = 0; i < h.t.length; i++, j += 3) {
        const k = Math.min(FLEX_K - 1, Math.floor(h.t[i])), f = h.t[i] - k, g = 1 - f, A = F.fm[k].elements, B = F.fm[k + 1].elements, P = F.fp[k], Q = F.fp[k + 1], x = b[j], y = b[j + 1];
        o[j] = (A[0] * x + A[4] * y + P.x) * g + (B[0] * x + B[4] * y + Q.x) * f;
        o[j + 1] = (A[1] * x + A[5] * y + P.y) * g + (B[1] * x + B[5] * y + Q.y) * f;
        o[j + 2] = (A[2] * x + A[6] * y + P.z) * g + (B[2] * x + B[6] * y + Q.z) * f;
        if (no) { const nx = nb[j], ny = nb[j + 1], nz = nb[j + 2]; for (let r = 0; r < 3; r++) no[j + r] = (A[r] * nx + A[4 + r] * ny + A[8 + r] * nz) * g + (B[r] * nx + B[4 + r] * ny + B[8 + r] * nz) * f; }
      }
      h.pos.a.needsUpdate = true; if (h.nor) h.nor.a.needsUpdate = true;
      if (h.m.geometry !== h.g) h.m.geometry = h.g;
    }
    dirty = true;
  }
  function flexReset() {   // case decochee : toutes les prims souples redeviennent droites, comme dans le fichier
    for (const e of FLEX.list) if (e.geo) { for (const h of e.geo) { h.m.geometry = h.g0; h.g.dispose(); } e.geo = null; e.S = null; }
    FLEX.act = []; FLEX.rest = []; FLEX.sel = 0; dirty = true;
  }
  // deux fois par seconde : parties affichees et proches ; celles qui ont du vent (les plus proches), et les autres
  function flexChoose(calme) {
    const near = [];
    FLEX.list = FLEX.list.filter(e => {
      let o = e.o, vis = o.visible;
      for (; o.parent; o = o.parent) if (!o.parent.visible) vis = false;
      if (o !== scene) { if (e.geo) for (const h of e.geo) { h.g.dispose(); h.g0.dispose(); } return false; }   // modele remplace, tuile dechargee
      const m = e.o.matrixWorld.elements; e.dist = Math.hypot(m[12] - camera.position.x, m[13] - camera.position.y, m[14] - camera.position.z);
      if (vis && !e.bad && e.dist < FLEX_DIST) near.push(e);
      return true;
    });
    near.sort((a, b) => a.dist - b.dist);
    const w = calme ? [] : near.filter(e => e.w > 0.001).slice(0, FLEX_MAX), s = new Set(w);
    FLEX.act = w; FLEX.rest = near.filter(e => !s.has(e));
  }
  function flexTick(now) {
    if (!FLEX.list.length || cfg.oarFlex === false || now - FLEX.last < 30) return;
    const n = Math.min(6, Math.max(1, Math.round((now - FLEX.last) / 1000 / FLEX_DT))), t = now / 1000, calme = flexCalme(); FLEX.last = now;
    if (now - FLEX.sel > 500) { FLEX.sel = now; flexChoose(calme); }
    camera.updateMatrixWorld(); FLEX.m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); FLEX.fr.setFromProjectionMatrix(FLEX.m);
    let neuf = 20;   // redecoupages par passage : une foret de fougeres ne fige pas l'image
    const pret = e => { if (e.geo) return true; if (neuf <= 0) return false; neuf--; if (!flexBuild(e)) return false; flexDroit(e); flexPose(e); return true; };
    for (const e of FLEX.act) {
      const neuve = !e.geo; if (!e.o.parent || !pret(e)) continue;
      if (!neuve && !FLEX.fr.intersectsSphere(FLEX.sp.set(FLEX.a.set(0, 0, e.z0).applyMatrix4(e.o.matrixWorld), e.r * e.o.matrixWorld.getMaxScaleOnAxis()))) continue;
      flexStep(e, neuve ? 240 : n, t, true); flexWrite(e); e.awake = 1;
    }
    for (const e of FLEX.rest) {
      const neuve = !e.geo; if (!e.o.parent || !pret(e)) continue;
      if (flexPose(e)) e.awake = 1;   // objet deplace, tourne ou agrandi : il se remet a pendre
      if (!neuve && !e.awake) continue;
      const mv = flexStep(e, neuve ? 400 : n, t, false); flexWrite(e);
      e.awake = !neuve && mv > 2e-5 ? 1 : 0;
    }
    FLEX.ms = performance.now() - now;   // cout du passage (tests)
  }
  // 1.15.263 : textes flottants des OAR (llSetText). oar2glb pose extras.texts = [{ t, c : [r, g, b, a] (0 a 255), h, r, p }] sur le noeud qui porte le texte ; p : decalage
  // dans le repere du noeud, quand la prim du texte est invisible (retiree du GLB) et qu'une autre partie de l'objet le porte. Objet entierement invisible : asset.extras.texts
  // du GLB, ou cle texts de X.tiles.json (p : repere du GLB). Regles de la visionneuse (llviewerobject.cpp updateText, llhudtext.cpp) : bas du texte a h (0,6 x la
  // hauteur de la prim) au-dessus du centre, avance vers la camera de r (rayon de la prim), taille fixe a l'ecran, plein jusqu'a 8 m, efface a 12 m, cache par le decor.
  const FT_PLEIN = 8, FT_FIN = 12, FT_MAX = 60, FT_PX = 14, FT_LARGE = 420;
  const FT = { list: [], vis: [], sel: 0, p: new THREE.Vector3(), d: new THREE.Vector3(), s: new THREE.Vector3() };
  function ftAdd(o, a, w) {
    for (const x of Array.isArray(a) ? a : []) {
      if (!x || typeof x.t !== 'string' || !x.t.trim()) continue;
      const c = Array.isArray(x.c) && x.c.length === 4 && x.c.every(Number.isFinite) ? x.c.map(v => Math.min(255, Math.max(0, v))) : [255, 255, 255, 255];
      FT.list.push({ o, w: !!w, t: x.t.slice(0, 1024), c, h: Number.isFinite(x.h) ? x.h : 0.3, r: Number.isFinite(x.r) ? x.r : 0, p: Array.isArray(x.p) && x.p.length === 3 && x.p.every(Number.isFinite) ? new THREE.Vector3(x.p[0], x.p[1], x.p[2]) : null, sp: null, k: 1, dist: 0, pos: new THREE.Vector3() });
    }
    FT.sel = 0;
  }
  function ftBind(root) { root.traverse(o => { if (o.userData && o.userData.texts) ftAdd(o, o.userData.texts, false); }); }
  function ftSprite(e) {
    const D = 2, cv = document.createElement('canvas'), g = cv.getContext('2d'), font = (FT_PX * D) + 'px sans-serif', L = []; g.font = font;
    for (const l of e.t.replace(/\r/g, '').split('\n')) {   // lignes du texte (les vides gardees : elles servent a le remonter), coupees aux mots au-dela de FT_LARGE
      let cur = '';
      for (const m of l.split(' ')) { const n = cur ? cur + ' ' + m : m; if (cur && g.measureText(n).width > FT_LARGE * D) { L.push(cur); cur = m; } else cur = n; }
      L.push(cur);
    }
    const lh = Math.round(FT_PX * 1.25), w = Math.min(FT_LARGE, Math.max(8, ...L.map(l => g.measureText(l).width / D))) + 8, h = L.length * lh + 6;
    cv.width = Math.ceil(w * D); cv.height = Math.ceil(h * D); g.font = font; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    g.lineWidth = 2.5 * D; g.strokeStyle = 'rgba(0,0,0,0.55)'; g.fillStyle = 'rgb(' + e.c.slice(0, 3).map(Math.round).join() + ')';
    L.forEach((l, i) => { const y = (3 + lh * (i + 0.5)) * D, x = cv.width / 2; g.strokeText(l, x, y, FT_LARGE * D); g.fillText(l, x, y, FT_LARGE * D); });
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, fog: false, toneMapped: false, depthWrite: false, sizeAttenuation: false }));
    sp.center.set(0.5, 0); sp.renderOrder = 5; sp.raycast = () => {}; sp.userData.px = [w, h]; sp.userData.floatText = true;
    return sp;
  }
  function ftDrop(e) { if (!e.sp) return; if (e.sp.parent) e.sp.parent.remove(e.sp); e.sp.material.map.dispose(); e.sp.material.dispose(); e.sp = null; }
  // place du texte dans le monde (sans l'avance vers la camera)
  function ftPos(e) {
    const m = e.o.matrixWorld; if (e.p) e.pos.copy(e.p).applyMatrix4(m); else e.pos.setFromMatrixPosition(m);
    e.k = e.w ? 1 : FT.s.setFromMatrixScale(m).z || 1; e.pos.y += e.h * e.k; return e.pos;   // objet agrandi : le texte monte avec lui
  }
  function ftReset() { for (const e of FT.list) ftDrop(e); FT.vis = []; FT.sel = 0; dirty = true; }
  function ftChoose() {
    const near = [], vus = new Set();
    FT.list = FT.list.filter(e => {
      let o = e.o, vis = o.visible; for (; o.parent; o = o.parent) if (!o.parent.visible) vis = false;
      if (o !== scene) { ftDrop(e); return false; }   // modele remplace, tuile dechargee
      e.dist = ftPos(e).distanceTo(camera.position) - e.r * e.k;
      if (vis && e.dist < FT_FIN + 1) near.push(e); else if (e.sp && e.dist > 40) ftDrop(e);
      return true;
    });
    const vis = near.sort((a, b) => a.dist - b.dist).filter(e => {   // objet reparti sur deux tuiles : son noeud y est deux fois, un seul texte
      const k = e.t + '|' + e.pos.toArray().map(v => v.toFixed(2)).join(); if (vus.has(k)) return false; vus.add(k); return true;
    }).slice(0, FT_MAX), S = new Set(vis);
    for (const e of FT.list) if (e.sp && e.sp.parent && !S.has(e)) { scene.remove(e.sp); dirty = true; }
    for (const e of vis) { if (!e.sp) e.sp = ftSprite(e); if (!e.sp.parent) { scene.add(e.sp); dirty = true; } }
    FT.vis = vis;
  }
  function ftTick(now) {
    if (!FT.list.length || cfg.oarText === false) return;
    if (now - FT.sel > 250) { FT.sel = now; ftChoose(); }
    if (!FT.vis.length) return;
    const k = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2) / Math.max(1, renderer.domElement.clientHeight || 1);   // un pixel de l'ecran a 1 m
    for (const e of FT.vis) {
      if (!e.sp) continue;
      const p = ftPos(e), d = FT.d.copy(p).sub(camera.position), l = d.length(), av = Math.min(e.r * e.k, Math.max(0, l - camera.near - 0.1)); if (l > 0) d.divideScalar(l);
      e.sp.position.copy(p).addScaledVector(d, -av);
      const a = Math.min(1, Math.max(0, 1 - (l - av - FT_PLEIN) / (FT_FIN - FT_PLEIN))) * e.c[3] / 255;
      if (Math.abs(a - e.sp.material.opacity) > 0.004) { e.sp.material.opacity = a; dirty = true; }
      e.sp.visible = a > 0.01; e.sp.scale.set(e.sp.userData.px[0] * k, e.sp.userData.px[1] * k, 1);
    }
  }
  function animTick(now) {
    if (!animPlanes.size || now - animLast < 66) return;
    animLast = now;
    for (const pl of [...animPlanes.keys()]) { let o = pl; while (o.parent) o = o.parent; if (o !== scene) animPlanes.delete(pl); }   // zone retiree (reconstruction des zones) : son plan n'est plus dans la scene
    if (!animPlanes.size || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
    camera.updateMatrixWorld(); animM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); animFrustum.setFromProjectionMatrix(animM);
    const k = (renderer.domElement.clientHeight || 600) / 2 / Math.tan(THREE.MathUtils.degToRad(camera.fov || 50) / 2), cand = [];
    for (const [pl, an] of animPlanes) {
      if (!pl.visible || !animFrustum.intersectsObject(pl)) continue;
      pl.getWorldPosition(animP);
      const px = pl.scale.x * k / Math.max(animP.distanceTo(camera.position), 0.01);   // largeur du plan a l'ecran, en pixels
      if (px >= 8) cand.push([px, pl, an]);
    }
    cand.sort((x, y) => y[0] - x[0]);
    let n = 0;
    for (const [, pl, an] of cand.slice(0, 8)) {   // au plus 8 plans a la fois, les plus grands
      let t = (now - an.t0) % an.total, i = 0;
      while (i < an.frames.length - 1 && t >= an.frames[i].ms) { t -= an.frames[i].ms; i++; }
      if (i !== an.i) { an.g.putImageData(an.frames[i].img, 0, 0); an.i = i; pl.material.map.needsUpdate = true; n++; }
    }
    if (n) { dirty = true; animTicks++; }
  }
  // 1.12.7 : zone video : un ecran sur un mur (comme un tableau « image »), dont la texture est un fichier video (mp4, webm...). 1.13.7 : vu (dans le champ, a moins de zoneInfoDist), l'ecran charge
  // le debut du fichier et montre sa premiere image ; a portee (radius) et dans le champ de la camera, ou apres un clic, la video joue, sans son, en boucle, et se met en pause quand on s'eloigne ou qu'on regarde ailleurs. Le nom du fichier se
  // cherche comme celui d'une image (medias/ puis dossier de la region ; sans extension : .mp4, .webm, .m4v, .ogv). Au plus VID_MAX videos jouent a la fois : les plus proches.
  // Une video d'un autre site doit autoriser le CORS, sinon WebGL refuse la texture.
  const vidPlanes = new Map(), vidFrustum = new THREE.Frustum(), vidM = new THREE.Matrix4(), vidP = new THREE.Vector3(), vidEye = new THREE.Vector3(); let vidSyncT = 0, videoSound = null, onVideoTalk = null, onVideoAct = null, vidTalkId = '', vidTalkG = 0, vidLast = 0, vidDec = 0, vidHover = null, vidAim = null;   // 1.12.9 : videoSound() rend le niveau sonore voulu (0 a 1) ; 0 = muet (reglage Son coupe, pas encore de geste de l'utilisateur) ; fourni par la page
  const VID_MAX = 8, VID_PEEK = 4, VID_EXTS = ['mp4', 'webm', 'm4v', 'ogv'];
  function videoPlane(z) {
    const mat = new THREE.MeshBasicMaterial({ color: 0x111111, transparent: true });   // sombre tant que la video n'a pas de premiere image
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat); backOf(pl);
    const hOf = (vw, vh) => z.h > 0 ? z.h : z.w * (vw && vh ? vh / vw : 9 / 16);
    pl.scale.set(z.w, hOf(0, 0), 1);
    const capText = imageCaption(z.target), cap = capText ? captionPlane(capText, z.w) : null;
    const place = () => { if (cap) cap.position.y = -(pl.scale.y / 2 + z.w * 96 / 2048 + 0.03); if (pl.userData.barMesh) pl.userData.barMesh.position.y = -(pl.scale.y / 2 + z.w / 16 + 0.04); };
    place(); if (cap) pl.userData.cap = cap;
    const st = { v: null, ready: false, failed: false, want: false, dead: false, i: 0, ct: -1, seen: 0, loaded: '', objUrl: '', set: null }; pl.userData.vid = st;
    st.sync = z.sync === 'dj' ? 'dj' : (z.sync ? 'first' : '');   // 1.15.44 : ecran commun : la position vient de l'horloge du serveur de presence (liste 'perm' de la zone, comme une attente audio)
    const tz = String(z.target || '').trim();
    if (zoneEditor) { mat.color.set(0xffffff); mat.map = boardTex(z.label || z.id, tr('core.video.board', tz || z.folder || '-'), z.w, pl.scale.y); mat.needsUpdate = true; return pl; }   // dans l'editeur : l'ecran est un panneau, la video ne joue pas
    const absent = () => {
      console.warn(tr('core.video.missing', tz || z.folder || '-'));
      st.failed = true; pl.visible = false; if (cap) cap.visible = false; dirty = true;
    };
    // 1.12.12 : un fichier (target, avec ses emplacements possibles) ou une liste (folder / tracks, comme une zone audio : tracks, sinon <dossier>/playlist.json) ; sans target, la liste est lue
    const plist = !tz && (!!z.folder || (Array.isArray(z.tracks) && z.tracks.length > 0));
    const bare = !/^([a-z][a-z0-9+.\-]*:|\/)/i.test(tz), hasExt = /\.[A-Za-z0-9]{2,5}$/.test(tz), stem = tz.replace(/\.[A-Za-z0-9]{2,5}$/, '');
    if (!plist && (!tz || (!bare && !/^(https?:|\/)/i.test(tz)))) { absent(); return pl; }   // ni javascript:, ni data:, ni blob: ecrits dans la zone
    let cands = [];
    if (!plist) {
      const md = String(cfg.mediaDir === undefined ? 'medias' : (cfg.mediaDir || '')).replace(/^[\\/]+|[\\/]+$/g, ''), dirs = md ? [md + '/', ''] : [''];
      if (!bare) cands = [tz];
      else if (hasExt) cands = dirs.map(d => d + tz);
      else { for (const d of dirs) for (const e of VID_EXTS) cands.push(d + stem + '.' + e); }
    }
    st.tracks = plist ? null : [{ name: tz, c: cands }]; st.ti = 0; st.bad = new Set();
    const reduced = () => !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    const vOk = () => !!(st.tracks && st.tracks.length && st.tracks.every(t => t.dur));   // 1.15.44 : toutes les durees connues (playlist.json ou duree du fichier seul)
    const vsw = () => {   // piste et position d'apres l'horloge commune ; null : pas d'horloge (hors ligne, liste pas demarree, durees inconnues)
      if (!st.sync || !vOk() || syMode() !== 'on') return null;
      const now = syNow(); if (now === null) return null;
      const pm = SY.map.get(syKey(z.id, 'perm'));
      if (!pm) { if (st.sync === 'first' && performance.now() - (st.getT || -9e9) > 1200) { st.getT = performance.now(); syGet(z.id, 'perm'); } return null; }
      let el = Math.max(0, now - pm.t0) % st.tracks.reduce((s, t) => s + t.dur, 0), i = 0;
      while (i < st.tracks.length - 1 && el >= st.tracks[i].dur) { el -= st.tracks[i].dur; i++; }
      return { i, off: el };
    };
    const vhold = () => st.sync === 'dj' || (!!st.sync && syMode() !== 'off' && vOk());   // l'ecran attend l'horloge commune : pas de lecture locale, pas de pause ni de piste au clic
    st.hold = vhold;
    const vseek = off => { const v = st.v; if (v && Math.abs(v.currentTime - off) > 1.2) { try { v.currentTime = off; } catch (e) {} } };
    const play = () => { const v = st.v; if (!v || !st.ready || reduced()) return;
      if (st.sync) { const w = vsw(); if (w) { if (w.i !== st.ti) { st.ti = w.i; st.i = 0; nextCand(); return; } vseek(w.off); } else if (vhold()) { if (!v.paused) v.pause(); return; } }   // 1.15.44
      vidApplySound(st, performance.now());   // le son est regle avant le demarrage (1.12.13)
      const r = v.play();
      if (r && r.catch) r.catch(e => {   // 1.12.14 : le navigateur refuse le son sans geste de l'utilisateur (NotAllowedError) : l'ecran joue muet et retente le son dans 5 s ; un autre refus (chargement interrompu) ne change rien
        if (!e || e.name !== 'NotAllowedError' || v.muted) return;
        v.muted = true; st.snd = 0; st.blk = performance.now() + 5000;
        const r2 = v.play(); if (r2 && r2.catch) r2.catch(() => {});
      });
    };
    const nextCand = () => {   // emplacement suivant de la piste courante ; plus aucun : piste illisible
      if (st.dead || !st.tracks) return;
      const tk = st.tracks[st.ti], v = st.v;
      if (st.i >= tk.c.length) { skip(); return; }
      const c = tk.c[st.i++];
      Promise.resolve().then(() => imageResolver ? imageResolver(c) : null).then(u => u || imageUrl(c), () => imageUrl(c)).then(u => {
        if (st.dead) { if (/^blob:/.test(u)) URL.revokeObjectURL(u); return; }
        if (st.objUrl) { URL.revokeObjectURL(st.objUrl); st.objUrl = ''; }
        st.loaded = c; if (/^blob:/.test(u)) st.objUrl = u;
        v.src = u; v.load();
      });
    };
    const skip = () => {   // piste illisible : on passe a la suivante ; toutes illisibles : l'ecran disparait (comme un fichier absent)
      st.bad.add(st.ti);
      if (st.bad.size >= st.tracks.length) { absent(); return; }
      go(1);
    };
    const go = step => {   // piste suivante (1) ou precedente (-1), les illisibles sautees, en boucle
      const n = st.tracks.length; let k = st.ti;
      for (let a = 0; a < n; a++) { k = (k + step + n) % n; if (!st.bad.has(k)) break; }
      st.ti = k; st.i = 0; nextCand();
    };
    st.step = d => { if (!st.tracks || st.tracks.length < 2 || st.failed) return false; go(d); st.barUntil = performance.now() + 3000; return true; };
    // barre de pistes sous l'ecran (liste de plusieurs pistes) : « 2/4 nom » et trois icones dessinees (precedente, pause / lecture, suivante), centres a 62 %, 76 % et 90 % de la largeur
    const makeBar = () => {
      if (st.bar || st.dead || !pl.parent || !st.tracks || (st.tracks.length < 2 && z.act !== 'url')) return;   // 1.12.42 : une seule video avec un lien a aussi sa barre (le titre-lien)
      const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 128;
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
      const bm = new THREE.MeshBasicMaterial({ map: tex, transparent: true });
      const bar = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), bm); backOf(bar);
      bar.scale.set(z.w, z.w / 8, 1); bar.visible = false;
      for (const m of [bar, bar.userData.bk]) { m.userData.vbar = true; m.userData.zone = z; }
      pl.parent.add(bar); zoneAll.push(bar, bar.userData.bk); zoneHit.push(bar, bar.userData.bk);
      st.bar = { mesh: bar }; pl.userData.barMesh = bar; place();
      st.barDraw = () => {
        const tk = st.tracks[st.ti], pause = !!(st.v && !st.v.paused), lock = !!(st.hold && st.hold()), sig = st.ti + '|' + pause + '|' + (tk ? tk.name : '') + '|' + lock;
        if (st.bar.sig === sig) return; st.bar.sig = sig;
        const c = cv.getContext('2d'), W = 1024, H = 128, cy = H / 2;
        c.clearRect(0, 0, W, H); c.fillStyle = 'rgba(0,0,0,0.8)'; c.fillRect(0, 0, W, H);
        c.fillStyle = '#fff'; c.font = 'bold 40px sans-serif'; c.textBaseline = 'middle';
        const lk = z.act === 'url', list = st.tracks.length > 1, ttl = lk ? (zlabel(z) || (tk ? tk.name : '')) : (tk ? tk.name : '');   // 1.12.42 : avec un lien, le titre est le lien (souligne, fleche), un clic dessus ouvre la page
        const txt = (list ? (st.ti + 1) + '/' + st.tracks.length + '   ' : '') + ttl, maxw = lk ? 470 : 520; let sh = txt;
        while (sh.length > 2 && c.measureText(sh).width > maxw) sh = sh.slice(0, -1);
        const shown = sh === txt ? txt : sh.trimEnd() + '\u2026'; c.fillText(shown, 28, cy);
        if (lk) { const x1 = 28 + c.measureText(shown).width; c.fillRect(28, cy + 24, x1 - 28, 4); c.strokeStyle = '#fff'; c.lineWidth = 6; c.beginPath(); c.moveTo(x1 + 16, cy + 12); c.lineTo(x1 + 40, cy - 12); c.moveTo(x1 + 22, cy - 12); c.lineTo(x1 + 40, cy - 12); c.lineTo(x1 + 40, cy + 6); c.stroke(); }
        if (!list || lock) { tex.needsUpdate = true; dirty = true; return; }   // 1.15.44 : ecran commun : pas d'icones, la liste suit l'horloge   // une seule video : le titre-lien seulement, sans les trois icones
        c.fillRect(0.62 * W - 24, cy - 26, 8, 52); c.beginPath(); c.moveTo(0.62 * W - 12, cy); c.lineTo(0.62 * W + 16, cy - 26); c.lineTo(0.62 * W + 16, cy + 26); c.fill();   // precedente
        if (pause) { c.fillRect(0.76 * W - 14, cy - 26, 10, 52); c.fillRect(0.76 * W + 4, cy - 26, 10, 52); }   // joue : icone pause
        else { c.beginPath(); c.moveTo(0.76 * W - 14, cy - 26); c.lineTo(0.76 * W + 18, cy); c.lineTo(0.76 * W - 14, cy + 26); c.fill(); }   // en pause : icone lecture
        c.fillRect(0.90 * W + 16, cy - 26, 8, 52); c.beginPath(); c.moveTo(0.90 * W + 12, cy); c.lineTo(0.90 * W - 16, cy - 26); c.lineTo(0.90 * W - 16, cy + 26); c.fill();   // suivante
        tex.needsUpdate = true; dirty = true;
      };
    };
    st.mk = makeBar;
    st.resync = () => {   // 1.15.44 : une fois par seconde : bonne piste, bonne position, lecture / pause selon l'horloge commune
      const v = st.v; if (!st.sync || !v || !st.ready || st.failed || !st.want) return;
      const w = vsw();
      if (w) { if (w.i !== st.ti) { st.ti = w.i; st.i = 0; nextCand(); } else if (v.paused) play(); else vseek(w.off); }
      else if (vhold() && !v.paused) v.pause();
    };
    const ensure = () => {
      if (st.v || st.failed || st.dead) return;
      const v = document.createElement('video');
      v.muted = true; v.defaultMuted = true; v.loop = !st.sync; v.playsInline = true; v.preload = 'metadata';   // 1.13.7 : le debut du fichier seulement, assez pour la premiere image ; la lecture charge le reste
      v.crossOrigin = 'anonymous';
      v.setAttribute('muted', ''); v.setAttribute('playsinline', '');
      st.v = v;
      v.addEventListener('error', () => { if (!st.dead && st.tracks) nextCand(); });   // fichier absent ou illisible : emplacement suivant, puis piste suivante
      v.addEventListener('ended', () => { if (st.dead) return; if (st.sync && vhold()) { st.resync(); return; } if (st.tracks && st.tracks.length > 1) go(1); });   // 1.15.44 : ecran commun : c'est l'horloge qui choisit la suite
      v.addEventListener('loadedmetadata', () => { if (st.sync && st.tracks && st.tracks.length === 1 && !st.tracks[0].dur && isFinite(v.duration) && v.duration > 0 && v.duration < 86400) st.tracks[0].dur = v.duration; });   // 1.15.44 : une seule video : sa duree vient du fichier   // fin d'une piste d'une liste : la suivante (une seule piste : boucle)
      v.addEventListener('loadeddata', () => {   // premiere image d'une piste disponible : elle devient la texture
        if (st.dead) return;
        if (!st.ready) {
          st.ready = true;
          const tex = new THREE.VideoTexture(v); tex.colorSpace = THREE.SRGBColorSpace;
          mat.map = tex; mat.color.set(0xffffff); mat.needsUpdate = true;
        }
        if (mat.map) mat.map.needsUpdate = true;   // 1.13.7 : video en pause (apercu) : l'image courante est envoyee quand meme (VideoTexture ne suit que les images jouees)
        pl.scale.y = hOf(v.videoWidth, v.videoHeight); place(); dirty = true;   // chaque piste a son rapport largeur / hauteur
        if (st.want) play();
      });
      if (plist) {
        audioTracks(z).then(l => {
          if (st.dead) return;
          st.tracks = l.map(q => ({ name: q.name, c: [q.url], dur: q.dur })); v.loop = st.tracks.length === 1 && !st.sync; makeBar(); nextCand();
        }, e => { console.warn(tr('core.video.list', z.label || z.id, e && e.message || e)); if (!st.dead) absent(); });
      } else nextCand();
    };
    st.peek = ensure;   // 1.13.7 : ecran vu (dans le champ, a moins de zoneInfoDist) : la video se charge sans jouer, sa premiere image et ses proportions remplacent le pave sombre
    st.set = on => {   // demande de lecture (a portee et visible) ou de pause
      st.want = on;
      if (on) { ensure(); if (st.ready && st.v.paused) play(); } else if (st.v && st.ready && !st.v.paused) st.v.pause();
    };
    pl.userData.vdispose = () => {
      st.dead = true; const v = st.v;
      if (v) { v.pause(); v.removeAttribute('src'); try { v.load(); } catch (e) {} }
      if (st.objUrl) { URL.revokeObjectURL(st.objUrl); st.objUrl = ''; }
      vidPlanes.delete(pl);
    };
    vidPlanes.set(pl, { z, st });
    return pl;
  }
  function videoTick(now) {
    if (!vidPlanes.size || now - vidLast < 33) return;
    vidLast = now;
    if (now - vidDec >= 150) {   // decision de lecture : dix fois par seconde au plus
      vidDec = now;
      for (const pl of [...vidPlanes.keys()]) { let o = pl; while (o.parent) o = o.parent; if (o !== scene) vidPlanes.delete(pl); }   // ecran retire de la scene
      if (!vidPlanes.size) return;
      camera.updateMatrixWorld(); vidM.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); vidFrustum.setFromProjectionMatrix(vidM);
      const cand = []; let peeks = 0;
      for (const { st } of vidPlanes.values()) if (st.v && !st.ready && !st.failed) peeks++;   // 1.13.7 : chargements en cours
      for (const [pl, { z, st }] of vidPlanes) {
        if (st.failed) continue;
        let d = 0, want = false;
        if (pl.visible && !document.hidden) { pl.getWorldPosition(vidP); d = vidP.distanceTo(walking ? vidEye.set(W.pos.x, W.pos.y + 1.7, W.pos.z) : camera.position); if (d > z.radius) st.off = false; const inV = vidFrustum.intersectsObject(pl); want = (d <= z.radius || st.go) && !st.off && inV;
          if (!want && inV && !st.v && st.peek && d <= zoneInfoDist() && peeks < VID_PEEK) { peeks++; st.peek(); } }   // 1.13.7 : st.go = lancee par un clic hors de portee ; apercu (premiere image) des ecrans vus, VID_PEEK chargements a la fois   // st.off : arretee par un clic ; reprend seulement par un autre clic, ou en revenant apres etre sorti de la portee
        if (want) cand.push([d, st, z]); else if (st.want && now - st.seen > 1000) { st.go = false; st.set(false); }   // une seconde de grace : un regard de cote ne coupe pas la video
      }
      cand.sort((a, b) => a[0] - b[0]);
      cand.forEach(([, st], i) => { if (i < VID_MAX) { st.seen = now; if (!st.want) st.set(true); } else if (st.want) st.set(false); });
      // son (1.12.9) : seul l'ecran a son le plus proche parle, volume = (1 - distance / portee) x niveau de la page ; les autres restent muets
      const talk = cand.slice(0, VID_MAX).find(c => c[2].sound && c[0] <= c[2].radius);   // 1.13.7 : un ecran lance hors de portee joue sans son
      // 1.12.21 : l'ecran a son le plus proche est signale a la page (onVideoTalk : zone, gain 0.05 a 1, distance) a chaque changement ; la page decide (arbitrage radio / musique / video) puis videoSound() rend le niveau
      const tId = talk ? talk[2].id : '', tG = talk ? Math.max(0.05, 1 - talk[0] / talk[2].radius) : 0;
      if (tId !== vidTalkId || Math.abs(tG - vidTalkG) > 0.01) { vidTalkId = tId; vidTalkG = tG; if (onVideoTalk) onVideoTalk(talk ? talk[2] : null, tG, talk ? talk[0] : 0); }
      const lvl = videoSound ? Math.max(0, Math.min(1, +videoSound() || 0)) : 0;
      for (const { z, st } of vidPlanes.values()) { st.g = talk && talk[1] === st && lvl > 0 ? Math.max(0.05, 1 - talk[0] / z.radius) * lvl : 0; vidApplySound(st, now); }
      // barre de pistes (1.12.13) : visible au survol, a la visee (promenade, pointeur capture) et 3 s apres un clic ; redessinee quand la piste ou l'etat change
      vidAim = null;
      if (walking && document.pointerLockElement === dom && zoneHit.length) { const zc = zoneFromClick(0, 0, zoneInfoDist(), false); if (zc && zc.type === 'video') vidAim = zc.id; }
      for (const { z, st } of vidPlanes.values()) {
        if (!st.bar && st.mk && z.act === 'url') st.mk();   // 1.12.42 : la barre d'une seule video avec un lien se cree quand l'ecran est dans la scene
        if (!st.bar) continue;
        const vis = st.ready && !st.failed && !document.hidden && (vidHover === z.id || vidAim === z.id || now < (st.barUntil || 0));
        if (st.bar.mesh.visible !== vis) { st.bar.mesh.visible = vis; dirty = true; }
        if (vis && st.barDraw) st.barDraw();
      }
    }
    if (now - vidSyncT >= 1000) { vidSyncT = now; for (const { st } of vidPlanes.values()) if (st.resync) st.resync(); }   // 1.15.44 : ecrans communs : recalage sur l'horloge
    let n = 0;
    for (const { st } of vidPlanes.values()) { const v = st.v; if (v && st.ready && !v.paused && v.currentTime !== st.ct) { st.ct = v.currentTime; n++; } }
    if (n) dirty = true;   // nouvelle image video : la scene est redessinee (la boucle ne dessine qu'a la demande)
  }
    // clic sur un ecran : pause si elle joue, lecture si elle a ete arretee par un clic, ou lancee hors de portee (1.13.7) ; sans effet apres un echec.
  // 1.12.13 : clic sur la barre de pistes (bar = vrai) : u < 0.55 rien, jusqu'a 0.69 precedente, jusqu'a 0.83 pause / lecture, au-dela suivante (memes bornes que le dessin de la barre)
  function videoClick(id, u, bar) {
    for (const { z, st } of vidPlanes.values()) {
      if (z.id !== id || st.failed) continue;
      const now = performance.now(); st.barUntil = now + 3000;
      if (bar && u < 0.55) { if (z.act === 'url') fireZone(z, 'act'); return; }   // 1.12.42 : le titre de la barre est le lien de l'ecran
      if (st.hold && st.hold()) return;   // 1.15.44 : ecran commun : ni pause, ni piste au clic
      if (bar && st.tracks && st.tracks.length < 2) return;   // barre d'une seule video (titre-lien seulement) : pas de boutons
      if (bar && (u < 0.69 || u >= 0.83)) { if (st.step) { st.off = false; st.go = true; vidDec = 0; vidLast = 0; st.step(u < 0.69 ? -1 : 1); dirty = true; if (onVideoAct) onVideoAct(z); } return; }   // 1.12.21 : onVideoAct : le visiteur lance un ecran (la page le rend prioritaire)
      if (st.off) { st.off = false; vidDec = 0; vidLast = 0; if (onVideoAct) onVideoAct(z); }   // la decision de lecture est refaite tout de suite
      else if (st.want) { st.off = true; st.go = false; st.set(false); }
      else { st.go = true; vidDec = 0; vidLast = 0; }   // 1.13.7 : hors de portee, un clic lance l'ecran (sans son) tant qu'il reste dans le champ ; un autre clic l'arrete
      dirty = true; return;
    }
  }
  // son d'un ecran : st.g = niveau voulu (0 = muet), calcule a chaque decision pour tous les ecrans (meme pas encore prets) ; applique ici, et juste avant le premier play() d'une piste
  function vidApplySound(st, now) {
    const v = st.v; if (!v || !st.ready) return;
    const g = st.g || 0;
    if (g > 0 && now >= (st.blk || 0)) {
      if (v.muted) v.muted = false;
      v.volume = Math.min(1, g); st.snd = v.volume;
    } else { if (!v.muted) v.muted = true; st.snd = 0; }
  }
  function videoDiag() { const o = []; for (const { z, st } of vidPlanes.values()) o.push({ id: z.id, target: z.target, loaded: st.loaded, bar: !!(st.bar && st.bar.mesh.visible), sound: !!z.sound, snd: st.snd || 0, n: st.tracks ? st.tracks.length : 0, ti: st.ti, name: st.tracks && st.tracks[st.ti] ? st.tracks[st.ti].name : '', state: st.failed ? 'fail' : (!st.ready ? 'wait' : (st.v && !st.v.paused ? 'play' : (st.off ? 'user' : 'pause'))) }); return o; }
  let imageResolver = null;
  function setImageResolver(f) { imageResolver = typeof f === 'function' ? f : null; if (zones.length) { buildZones(); dirty = true; } }
  // legende d'une image de zone : texte entre le premier « - » du nom de fichier et l'extension (« 1-Soleil_couchant.jpg » : « Soleil couchant »), « _ » devient espace
  function imageCaption(t) {
    t = String(t || '').trim();
    if (!t || /^data:/i.test(t)) return '';
    let b = t.split(/[?#]/)[0].split(/[\\/]+/).pop() || '';
    try { b = decodeURIComponent(b); } catch (_) {}
    b = b.replace(/\.[A-Za-z0-9]{2,5}$/, '');
    const i = b.indexOf('-');
    return i < 0 ? '' : b.slice(i + 1).replace(/_/g, ' ').trim();
  }
  // plan a double face : un second plan, tourne de 180 degres, avec la meme image et le meme texte ; chacun n'est visible que de son cote (FrontSide), donc rien ne se lit en miroir par derriere
  function backOf(mesh) { const b = new THREE.Mesh(mesh.geometry, mesh.material); b.rotation.y = Math.PI; b.userData.back = true; mesh.add(b); mesh.userData.bk = b; return b; }
  function captionPlane(text, w) {
    const W2 = 1024, H2 = 96, cv = document.createElement('canvas'); cv.width = W2; cv.height = H2;
    const g = cv.getContext('2d');
    g.fillStyle = 'rgba(255,255,255,0.92)'; g.fillRect(0, 0, W2, H2);
    g.fillStyle = '#111'; g.textAlign = 'center'; g.textBaseline = 'middle';
    let px = 56; g.font = px + 'px sans-serif';
    while (px > 22 && g.measureText(text).width > W2 - 40) { px -= 4; g.font = px + 'px sans-serif'; }
    g.fillText(text, W2 / 2, H2 / 2);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w * H2 / W2), new THREE.MeshBasicMaterial({ map: tex, transparent: true }));
    backOf(m); m.userData.caption = text; return m;
  }
  function imagePlane(z) {
    const slide = !!(z.folder || (Array.isArray(z.tracks) && z.tracks.length));   // 1.13.42 : diaporama (voir plus bas)
    const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true });
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), mat); backOf(pl);
    const hOf = (iw, ih) => z.h > 0 ? z.h : z.w * (iw && ih ? ih / iw : 0.75);
    pl.scale.set(z.w, hOf(0, 0), 1); imgH.set(z.id, pl.scale.y);
    const capText = imageCaption(z.target); let cap = capText ? captionPlane(capText, z.w) : null;
    const place = () => { if (cap) cap.position.y = -(pl.scale.y / 2 + z.w * 96 / 2048 + 0.03); };
    place(); if (cap) pl.userData.cap = cap;
    const dg = { id: z.id, target: z.target, loaded: '', cap: capText || '', src: capText ? 'name' : '', vis: () => !!(cap && cap.visible) }; pl.userData.diag = dg;   // lu par « Copier le diagnostic »
    const absent = () => {
      console.warn(tr('core.image.missing', z.target || '-'));
      if (zoneEditor) { mat.map = boardTex(z.label || z.id, tr('core.image.missing', z.target || '-'), z.w, pl.scale.y); mat.needsUpdate = true; } else { pl.visible = false; if (cap) cap.visible = false; imgGone.add(z.id); for (const L of [zoneHit, zoneAll]) for (const o of [pl, pl.userData.bk]) { const k = L.indexOf(o); if (k >= 0) L.splice(k, 1); } }
      dirty = true;
    };
    if (!slide && (!z.target || /^\s*(javascript|vbscript):/i.test(z.target))) { absent(); return pl; }
    const setTex = (tex, iw, ih, ok) => {
      tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
      mat.map = tex; mat.needsUpdate = true;
      pl.scale.y = hOf(iw, ih); imgH.set(z.id, pl.scale.y); place(); dirty = true; if (ok) ok();
    };
    // 1.13.41 : image a pixels transparents : la couleur cachee des pixels d'alpha 0 (rouge, blanc, noir selon le logiciel de dessin) est melangee a celle des voisins par le filtrage
    // lineaire et dessine un liseré colore au bord de la decoupe. On la remplace donc par celle du pixel opaque voisin (quelques passes) ; image sans transparence : inchangee.
    // Texture de donnees : un canvas premultiplie en interne et perdrait cette couleur.
    const bordTransparent = tex => {
      const im = tex.image, w = im.width, h = im.height; if (!w || !h) return null;
      const cv = document.createElement('canvas'); cv.width = w; cv.height = h; const g = cv.getContext('2d', { willReadFrequently: true });
      g.drawImage(im, 0, 0); let d = g.getImageData(0, 0, w, h).data, vide = false;
      for (let i = 3; i < d.length; i += 4) if (d[i] === 0) { vide = true; break; }
      if (!vide) return null;
      let plein = new Uint8Array(w * h); for (let k = 0; k < w * h; k++) plein[k] = d[k * 4 + 3] ? 1 : 0;
      for (let passe = 0; passe < 6; passe++) {
        const nd = new Uint8ClampedArray(d), np = new Uint8Array(plein);
        for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
          const k = y * w + x; if (plein[k]) continue;
          for (let dy = -1; dy <= 1 && !np[k]; dy++) for (let dx = -1; dx <= 1; dx++) {
            const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue;
            const q = yy * w + xx; if (!plein[q]) continue;
            nd[k * 4] = d[q * 4]; nd[k * 4 + 1] = d[q * 4 + 1]; nd[k * 4 + 2] = d[q * 4 + 2]; np[k] = 1; break;
          }
        }
        d = nd; plein = np;
      }
      const out = new Uint8Array(w * h * 4);
      for (let y = 0; y < h; y++) out.set(d.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4);   // lignes retournees : une DataTexture n'est pas retournee par three.js
      const t = new THREE.DataTexture(out, w, h, THREE.RGBAFormat, THREE.UnsignedByteType);
      t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
    };
    const loadTex = (u, tmp, fail, ok, put) => new THREE.TextureLoader().load(u, tex => {
      if (tmp) URL.revokeObjectURL(u);
      const w = tex.image.width, h = tex.image.height, t2 = bordTransparent(tex); if (t2) tex.dispose();
      (put || setTex)(t2 || tex, w, h, ok);
    }, undefined, () => { if (tmp) URL.revokeObjectURL(u); (fail || absent)(); });
    // 1.6.15 : un GIF d'au moins deux images est decode par la page et dessine dans un canvas (voir animTick) ; sinon chemin ordinaire
    const fromUrl = (u, tmp, fail, ok, put) => (put ? Promise.resolve(null) : gifAnime(u)).then(an => {   // 1.13.42 : diaporama (put) : image fixe, pas de GIF anime
      if (an && an.big) { console.warn(tr('core.image.gifbig', an.big, z.target)); an = null; }
      if (!an) return loadTex(u, tmp, fail, ok, put);
      if (tmp) URL.revokeObjectURL(u);
      const cv = document.createElement('canvas'); cv.width = an.w; cv.height = an.h; an.g = cv.getContext('2d'); an.g.putImageData(an.frames[0].img, 0, 0);
      const tex = new THREE.CanvasTexture(cv); tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
      an.i = 0; an.t0 = performance.now(); animPlanes.set(pl, an); dg.anim = true;
      setTex(tex, an.w, an.h, ok);
    });
    // image toujours a jour (freshFetch) : une image remplacee sous le meme nom, plus vieille ou plus recente, apparait sans vider le cache du navigateur ;
    // une balise img n'offre aucun reglage de cache, d'ou fetch puis adresse blob: (liberee apres chargement par fromUrl)
    const fresh = (cand, fail, ok, put) => {
      const u = imageUrl(cand);
      if (!u || /^(data|blob):/i.test(u)) return fromUrl(u, false, fail, ok, put);
      freshFetch(u).then(
        r => r.ok ? r.blob().then(b => fromUrl(URL.createObjectURL(b), true, fail, ok, put), () => fail()) : fail(),
        () => fromUrl(u, false, fail, ok, put));   // fetch impossible (autre site sans CORS, file://) : chargement direct, comme avant
    };
    const loadCand = (cand, fail, ok, put) => {
      if (imageResolver) Promise.resolve().then(() => imageResolver(cand)).then(u => u ? fromUrl(u, true, fail, ok, put) : fresh(cand, fail, ok, put), () => fresh(cand, fail, ok, put));
      else fresh(cand, fail, ok, put);
    };
    // titre : premiere ligne non vide de <nom>.txt s'il existe (a cote de l'image), qui remplace le texte apres le premier tiret du nom de fichier
    const setCap = txt => {
      txt = String(txt || '').replace(/^\uFEFF/, '').split(/\r?\n/).map(s => s.trim()).find(s => s);
      if (!txt) return;
      txt = txt.replace(/\s+/g, ' ').slice(0, 200);
      if (cap) { if (cap.parent) cap.parent.remove(cap); cap.geometry.dispose(); cap.material.map.dispose(); cap.material.dispose(); }
      cap = captionPlane(txt, z.w); cap.visible = pl.visible; pl.userData.cap = cap; dg.cap = txt; dg.src = 'txt';
      if (pl.parent && pl.parent.parent) pl.parent.add(cap);
      place(); dirty = true;
    };
    const captionFromText = names => {   // essaie les noms dans l'ordre (dossier medias, puis dossier de la region) et prend le premier qui existe
      const next = rest => {
        if (!rest.length) return;
        const name = rest[0], more = () => next(rest.slice(1));
        const direct = () => freshFetch(imageUrl(name)).then(r => r.ok ? r.text() : Promise.reject(new Error('absent'))).then(setCap, more);
        if (imageResolver) Promise.resolve().then(() => imageResolver(name)).then(u => u ? fetch(u).then(r => r.text()).then(t => { URL.revokeObjectURL(u); setCap(t); }, () => { URL.revokeObjectURL(u); more(); }) : direct(), () => direct());
        else direct();
      };
      next(names);
    };
    // 1.13.42 : diaporama (zone image avec folder / tracks). Tout se deduit de l'horloge UTC du visiteur : image n = floor(heure / every) modulo le nombre d'images, fondu sur les `fade`
    // dernieres secondes de chaque image. Aucun serveur, aucune position : deux visiteurs voient la meme image au meme instant, a l'ecart de leurs horloges pres. Ordre melange (shuffle)
    // determine par l'identifiant de la zone, donc le meme pour tous. Seules l'image courante et la suivante sont chargees (les autres sont liberees) ; un plan hors du champ ne travaille pas.
    if (slide) {
      const m2 = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
      const pl2 = new THREE.Mesh(pl.geometry, m2); pl2.position.z = 0.002; pl2.visible = false; pl.add(pl2);
      const every = z.every || 8, fade = Math.min(z.fade === undefined ? 1 : z.fade, every), S = { items: null, order: [], tex: new Map(), shown: -1 };
      mat.visible = false; dg.slide = true;
      const setSlideCap = txt => {
        txt = String(txt || '').replace(/\s+/g, ' ').trim().slice(0, 200);
        if (txt === dg.cap) return;
        if (cap) { if (cap.parent) cap.parent.remove(cap); cap.geometry.dispose(); cap.material.map.dispose(); cap.material.dispose(); cap = null; }
        dg.cap = txt; dg.src = txt ? 'name' : '';
        if (txt) { cap = captionPlane(txt, z.w); cap.visible = pl.visible; pl.userData.cap = cap; if (pl.parent && pl.parent.parent) pl.parent.add(cap); } else delete pl.userData.cap;
        place(); dirty = true;
      };
      const load = k => {
        if (S.tex.has(k)) return;
        const e = { st: 'load' }; S.tex.set(k, e);
        loadCand(S.items[k].url, () => { e.st = 'fail'; }, null, (tex, w, h) => { tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; e.tex = tex; e.w = w; e.h = h; e.st = 'ok'; dirty = true; });
      };
      S.tick = () => {
        const n = S.order.length; if (!n) return;
        const T = Date.now() / 1000, slot = Math.floor(T / every), ph = T - slot * every, ci = S.order[slot % n], ni = S.order[(slot + 1) % n];
        load(ci); if (ni !== ci) load(ni);
        for (const [k, e] of [...S.tex]) if (k !== ci && k !== ni && k !== S.shown && e.st !== 'load') { if (e.tex) e.tex.dispose(); S.tex.delete(k); }
        const c = S.tex.get(ci);
        if (c.st === 'ok' && S.shown !== ci) {
          mat.map = c.tex; mat.visible = true; mat.needsUpdate = true; pl.scale.y = hOf(c.w, c.h); imgH.set(z.id, pl.scale.y); place();
          S.shown = ci; dg.loaded = S.items[ci].name; setSlideCap(imageCaption(S.items[ci].name)); dirty = true;
        }
        const nx = ni !== ci ? S.tex.get(ni) : null, b = fade > 0 && ph > every - fade ? (ph - (every - fade)) / fade : 0;
        const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        if (b > 0 && nx && nx.st === 'ok' && S.shown === ci && !reduce) {
          if (m2.map !== nx.tex) { m2.map = nx.tex; m2.needsUpdate = true; }
          pl2.scale.y = hOf(nx.w, nx.h) / pl.scale.y; m2.opacity = b; pl2.visible = true; dirty = true;
        } else if (pl2.visible) { pl2.visible = false; dirty = true; }
      };
      audioTracks(z, 'diaporama.json').then(l => {
        const n = l.length, o = l.map((_, i) => i); S.items = l;
        S.order = z.shuffle ? melange(String(z.id), n) : o; slidePlanes.set(pl, S); S.tick();
      }, e => { console.warn(String(e && e.message || e)); absent(); });
      return pl;
    }
    const tz = String(z.target).trim(), bare = !/^([a-z][a-z0-9+.\-]*:|\/)/i.test(tz), hasExt = /\.[A-Za-z0-9]{2,5}$/.test(tz), stem = tz.replace(/\.[A-Za-z0-9]{2,5}$/, '');
    // sous-dossier des medias de la region (cle facultative mediaDir de la config : « medias » par defaut, vide = aucun) : cherche dedans d'abord, puis dans le dossier de la region
    const md = String(cfg.mediaDir === undefined ? 'medias' : (cfg.mediaDir || '')).replace(/^[\\/]+|[\\/]+$/g, ''), dirs = md ? [md + '/', ''] : [''];
    let cands;
    if (!bare) cands = [z.target];
    else if (hasExt) cands = dirs.map(d => d + tz);
    else {   // « 12 » : la page essaie 12.jpg, 12.png... (cfg.imageExts) dans chaque dossier et garde le premier trouve
      const exts = String(cfg.imageExts || 'jpg,jpeg,png,webp,gif,avif').split(/[\s,;]+/).map(e => e.replace(/^\./, '')).filter(Boolean);
      cands = []; for (const d of dirs) for (const e of exts) cands.push(d + stem + '.' + e);
    }
    const go = i => i >= cands.length ? absent() : loadCand(cands[i], () => go(i + 1), () => { dg.loaded = cands[i]; });
    go(0);
    if (bare) captionFromText(dirs.map(d => d + stem + '.txt'));
    return pl;
  }
  function imageDiag() { const o = []; zoneGroup.traverse(n => { const d = n.userData && n.userData.diag; if (d) o.push({ id: d.id, target: d.target, loaded: d.loaded, cap: d.cap, src: d.src, vis: d.vis() }); }); return o; }
  // 1.12.39 : zones model : un fichier .glb pose a part (decor, ou porteur d'une action : lien, portail, commande, radio, musique). Charge a la demande : a moins de cfg.modelLazy metres
  // de la zone (150 par defaut ; 0 = tous charges des le depart, sans plafond) ; au plus MODEL_CAP charges en meme temps (le plus loin est libere) et MODEL_PAR chargements a la fois.
  // solid : ses triangles s'ajoutent a la grille de collision de la marche (withSolids) et ses meshes aux rayons de teleportation et de clic (rayModels).
  const MODEL_CAP = 16, MODEL_PAR = 2;
  const mdlState = new Map();   // id de zone -> { z, g, hold, st : empty | idle | loading | ready | failed, d, grid, meshes, err }
  let mdlGen = 0, mdlLast = 0;
  const solidGrids = [];
  function withSolids(base) {
    if (!base) return base;
    return {
      get tiled() { return base.tiled; }, get count() { let n = base.count; for (const q of solidGrids) n += q.count; return n + KFM.list.length + DOOR.nodes.length; },
      pending: base.pending ? (x, z) => base.pending(x, z) : undefined,
      ground(x, z, y0) { let b = base.ground(x, z, y0); for (const q of solidGrids) { const g = q.ground(x, z, y0); if (g !== null && (b === null || g > b)) b = g; } return kfmGround(x, z, y0, b); },
      wall(x, y, z, dx, dz, dist) { let b = base.wall(x, y, z, dx, dz, dist); for (const q of solidGrids) { const h = q.wall(x, y, z, dx, dz, dist); if (h && (!b || h.t < b.t)) b = h; } return kfmWall(x, y, z, dx, dz, dist, b); }
    };
  }
  function rayModels() { const a = [model]; for (const e of mdlState.values()) if (e.st === 'ready' && e.z.solid) a.push(e.hold); return a; }
  function mdlAdd(z, g) {
    const hold = new THREE.Group(); hold.rotation.set(z.pitch || 0, z.yaw || 0, z.roll || 0, 'YXZ'); hold.scale.setScalar(z.mscale || 1); g.add(hold);
    mdlState.set(z.id, { z, g, hold, st: z.mdl ? 'idle' : 'empty', d: 1e9, grid: null, meshes: [], err: '' });
  }
  async function mdlLoad(e) {
    const gen = mdlGen; e.st = 'loading';
    try {
      let buf = null;
      if (imageResolver) {   // 1.13.12 : dans le viewer, le modele se lit d'abord dans le dossier de la region choisi (comme les images) ; absent ou refuse : adresse habituelle
        let u = null; try { u = await imageResolver(e.z.mdl); } catch (_) { u = null; }
        if (u) { try { const q = await fetch(u); if (q.ok) buf = await q.arrayBuffer(); } catch (_) {} URL.revokeObjectURL(u); }
      }
      if (!buf) { const r = await freshFetch(imageUrl(e.z.mdl)); if (!r.ok) throw new Error('HTTP ' + r.status); buf = await r.arrayBuffer(); }
      const gltf = await loader.parseAsync(buf, '');
      if (gen !== mdlGen || mdlState.get(e.z.id) !== e) { disposeObject(gltf.scene); return; }
      blendFix(gltf.scene); mdlReady(e, gltf.scene);
    } catch (err) {
      if (gen !== mdlGen) return;
      e.st = 'failed'; e.err = String(err && err.message || err); console.warn(tr('core.model.fail', e.z.id, e.z.mdl, e.err));
    }
  }
  function mdlReady(e, root) {
    const z = e.z, hit = !zoneEditor && z.type !== 'model' && (z.type === 'cast' || z.type === 'audio' || z.trigger !== 'enter');   // 1.12.40 : le modele d'une radio ou d'une musique ouvre / ferme la fenetre Son, comme son cone
    e.hold.add(root); e.hold.updateWorldMatrix(true, true);
    root.traverse(o => { if (o.isMesh) e.meshes.push(o); });
    if (zoneEditor || hit) for (const o of e.meshes) { o.userData.zone = z; zoneAll.push(o); if (hit) zoneHit.push(o); }
    if (z.solid) { e.grid = buildCollisionGrid(e.hold, 3, parseIgnore(cfg.walkIgnore)); solidGrids.push(e.grid); }
    e.st = 'ready'; dirty = true;
    if (zoneEditor && selId === z.id) zoneSelect(z.id);   // le cadre de selection suit le modele charge
  }
  function mdlUnload(e) {
    if (e.grid) { const i = solidGrids.indexOf(e.grid); if (i >= 0) solidGrids.splice(i, 1); e.grid = null; }
    if (e.meshes.length) { const s2 = new Set(e.meshes); zoneAll = zoneAll.filter(o => !s2.has(o)); zoneHit = zoneHit.filter(o => !s2.has(o)); e.meshes = []; }
    for (const c of [...e.hold.children]) { e.hold.remove(c); disposeObject(c); }
    e.st = 'idle'; dirty = true;
  }
  function modelTick(now) {
    if (!mdlState.size || now - mdlLast < 250) return;
    mdlLast = now;
    const lazy = zoneEditor ? 0 : (cfg.modelLazy === undefined ? 150 : Math.max(0, Number(cfg.modelLazy) || 0)), ref = walking ? W.pos : camera.position;
    let busy = 0; const cand = [], ready = [];
    for (const e of mdlState.values()) {
      e.d = Math.hypot(ref.x - e.z.x, ref.y - e.z.y, ref.z - e.z.z);
      if (e.st === 'loading') busy++; else if (e.st === 'ready') ready.push(e); else if (e.st === 'idle' && (!lazy || e.d <= lazy)) cand.push(e);
    }
    cand.sort((a, b) => a.d - b.d);
    for (const e of cand) {
      if (busy >= MODEL_PAR) break;
      if (lazy && ready.length + busy >= MODEL_CAP) {
        ready.sort((a, b) => b.d - a.d);
        if (!ready.length || ready[0].d <= e.d) continue;
        mdlUnload(ready.shift());
      }
      mdlLoad(e); busy++;
    }
  }
  // 1.15.8 : zones light = projecteurs (THREE.SpotLight). three.js recompile toutes les matieres quand le nombre de lumieres change : le nombre de projecteurs de la scene est fixe au
  // chargement des zones (celui des zones light, au plus LIGHT_MAX) et ne bouge plus ; ils sont reaffectes (tous les 250 ms) aux zones les plus proches du visiteur ; les autres
  // restent a intensite 0. cfg.spots === false (rendu leger) : tous a 0. Intensite : lint x LIGHT_K candelas (decroissance physique), portee lrng m, demi-angle lang degres.
  const LIGHT_MAX = 4, LIGHT_K = 60, lightPool = [];
  let lightZones = [], lightLast = 0, sweepLast = 0;
  // 1.15.85 : lumieres de l'OAR (NOM.lights.json ecrit par oar2glb.py, repere du GLB brut, format version 1) : jeu fixe de OAR_MAX PointLight a part, cree a la lecture du fichier,
  // reaffecte (avec les projecteurs, tous les 250 ms) aux lumieres les plus proches du visiteur ; position = point du fichier passe par la transformation du modele (rotation, recentrage,
  // racine des tuiles) ; un seul interrupteur partage pour toutes : '@os' dans LIGHT.off (meme message light que les projecteurs, cle du salon ou DJ) ; cfg.spots === false : eteintes.
  // Intensite : intensite d'OpenSim (0 a 1) x LIGHT_K, portee = radius d'OpenSim (estimation, a juger a l'oeil) ; projecteurs d'OpenSim traites comme des lumieres ponctuelles.
  // 1.15.86 : decroissance = falloff d'OpenSim (0 a 2, absent : 2) au lieu de 2 fixe : une lampe eclaire le sol a quelques metres comme dans OpenSim, pas seulement ce qui la touche ;
  // l'intensite est ramenee pour donner a OAR_REF (3 m, hauteur d'un lampadaire) le meme eclairement qu'avant (LIGHT_K x intensite / 3^2) : moins de surexposition pres de la lampe (estimation).
  const OAR_MAX = 10, OAR_REF = 3, OAR_LIST_MAX = 4096, OAR_ID = '@os', oarPool = [], oarV = new THREE.Vector3();
  // 1.15.99 : dosage des lumieres de l'OAR (cfg.oarLight, facteur 0 a 3, 0,2 par defaut depuis la 1.16.42 : curseur Lumieres OpenSim de Reglages) ; pris dans la signature de chaque PointLight : applique au tour suivant (250 ms au plus)
  const oarDose = () => { const k = Number(cfg.oarLight); return Number.isFinite(k) ? Math.min(3, Math.max(0, k)) : 0.2; };
  // 1.15.294 : plus de plafond fixe (20 avant) : autant de lumieres ensemble que la carte graphique en accepte, 20 au moins, 200 au plus. Une lumiere prend 5 vecteurs d'uniformes
  // (4 pour three.js, 1 pour les murs), 160 sont laisses au reste ; la texture des murs a un carre de 512 par lumiere, huit par ligne
  const OAR_MAX_HAUT = (() => { try { const g = renderer.getContext(), u = Math.floor((g.getParameter(g.MAX_FRAGMENT_UNIFORM_VECTORS) - 160) / 5), t = 8 * Math.floor(renderer.capabilities.maxTextureSize / 512); return Math.max(20, Math.min(200, u, t) || 0); } catch (_) { return 20; } })();
  // 1.15.294 : portee des lumieres de l'OAR multipliee (cfg.oarRange, 1 a 5 ; cle oarRange de NOM.config.json, puis curseur Portee de Reglages)
  const oarPortee = () => { const k = Number(cfg.oarRange); return Number.isFinite(k) ? Math.min(5, Math.max(1, k)) : 1; };
  let oarLights = [], oarBright = [];   // 1.15.100 : oarBright : objets fullbright sans lumiere (cle bright de NOM.lights.json), dessines sans eclairage
  const OAR_BRIGHT_MAX = 4096;
  // 1.15.271 : lampe qu'un script d'OpenSim allume au coucher du soleil (cle night de NOM.lights.json) : allumee quand il fait nuit dans la page (case Nuit, ou nuit imposee),
  // eteinte le jour, avec la couleur que son script lui donne eteinte (dayColor ; valeurs brutes, comme les couleurs de convoar dans le GLB)
  // 1.16.16 : cb : allumee (ou non) dans l'OAR, null si aucun clic ne la commande ; inv : un visiteur l'a changee
  const oarLit = l => feuNoir(feuLampe(l)) ? false : l.fx ? fxOn(l.fx) : l.cb !== null ? l.cb !== l.inv : l.o !== null ? l.o : !l.nt || nightOn();   // 1.16.88 : o : allumee ou eteinte depuis la page (ou cle off du fichier)   // 1.16.41 : fx : lampe d'un feu a menu
  let oarJson = null;
  let oarMaxN = OAR_MAX;   // 1.15.268 : nombre de lumieres OpenSim allumees en meme temps : cle oarMaxLights de NOM.config.json (1 a OAR_MAX_HAUT, defaut 10), puis curseur de Reglages
  // jeu de PointLight refait a chaque changement de nombre : three.js recompile alors les matieres (une courte pause), le curseur n'applique donc qu'au relachement
  function oarPoolSet() {
    const n = Math.min(oarMaxN, oarLights.length); if (n === oarPool.length) return;
    for (const q of oarPool) { scene.remove(q.l); q.l.dispose(); }
    oarPool.length = 0;
    for (let i = 0; i < n; i++) { const l = new THREE.PointLight(0xffffff, 0, 10, 2); scene.add(l); oarPool.push({ l, sig: null, fl: false }); }
    lightLast = 0; dirty = true;
  }
  function oarLightMax(n) { n = Math.floor(Number(n)); if (n >= 1) { oarMaxN = Math.min(OAR_MAX_HAUT, n); oarPoolSet(); } return oarMaxN; }
  function oarLightsSet(j) {
    const out = [], num = v => typeof v === 'number' && Number.isFinite(v), rgb = a => Array.isArray(a) && a.length === 3 && a.every(num) ? a.map(v => Math.min(1, Math.max(0, v))) : null;
    queueMicrotask(feuxTri);   // 1.16.45 : une lumiere chaude aide a reconnaitre un feu
    oarJson = j; const deja = (j && j.version === 1 && Array.isArray(j.lights) ? j.lights : []).slice(0, OAR_LIST_MAX);
    const feux = FX.list.filter(f => f.lum), ajout = feux.filter(f => !deja.some(e => e && Array.isArray(e.position) && fxPres(e.position, f.lum.position))).map(f => f.lum);   // 1.16.41 : lampe eteinte dans l'OAR, allumee par un menu
    for (const e of deja.concat(ajout)) {
      if (!e || !Array.isArray(e.position) || e.position.length !== 3 || !e.position.every(num)) continue;
      const it = num(e.intensity) ? Math.min(LUM_I, Math.max(0, e.intensity)) : 1; if (it <= 0) continue;   // 1.16.88 : plus de 1 : reglee dans la page (OpenSim : 0 a 1)
      const c = Array.isArray(e.color) && e.color.length === 3 && e.color.every(num) ? e.color.map(v => Math.min(1, Math.max(0, v))) : [1, 1, 1];
      out.push({ name: typeof e.name === 'string' ? e.name : '', fa: Array.isArray(e.faces) ? e.faces.filter(n => Number.isInteger(n) && n >= 0 && n < 32) : null, p: e.position.slice(), c, it, rd: num(e.radius) ? Math.min(LUM_R, Math.max(0.1, e.radius)) : 10, fo: num(e.falloff) ? Math.min(2, Math.max(0, e.falloff)) : 2, fl: e.flicker === true, nt: e.night === true, nc: rgb(e.nightColor), dc: rgb(e.dayColor), cb: typeof e.click === 'boolean' ? e.click : null, off: e.off === true, inv: false, key: 'lamp:' + e.position.map(v => v.toFixed(2)).join(','), tap: lampTap(e.tap) });   // 1.15.235 : fl : flamme (cle flicker) ; 1.15.271 : nt : lampe de nuit (cles night, nightColor, dayColor)
    }
    out.forEach((l, k) => { l.b = { c: l.c, nc: l.nc, it: l.it, rd: l.rd, o: l.off ? false : null }; lumPose(l); });   // 1.16.88 : reglages du fichier, puis ceux de la page
    const br = [];   // 1.15.100 : objets fullbright sans lumiere : nom, position (repere du GLB brut), faces ; sans faces lisibles : ignore
    for (const e of (j && j.version === 1 && Array.isArray(j.bright) ? j.bright : []).slice(0, OAR_BRIGHT_MAX)) {
      if (!e || !Array.isArray(e.position) || e.position.length !== 3 || !e.position.every(num) || !Array.isArray(e.faces)) continue;
      const fa = e.faces.filter(n => Number.isInteger(n) && n >= 0 && n < 32); if (!fa.length) continue;
      br.push({ name: typeof e.name === 'string' ? e.name : '', fa, p: e.position.slice() });
    }
    for (const f of feux) for (const l of out) if (l.cb === null && !l.nt && fxPres(l.p, f.lum.position)) l.fx = f;
    oarLights = out.concat(oarLights.filter(l => l.obj)); oarBright = br; LAMP.byKey.clear(); LAMP.de = new WeakMap(); LAMP.n = 0; for (const l of out) if (l.cb !== null && l.tap.length) { LAMP.n++; LAMP.byKey.set(l.key, l); if (LAMP.late.delete(l.key)) l.inv = true; } for (const q of oarPool) q.sig = null;
    oarPoolSet();
    oarFlickN = out.filter(o => o.fl).length;   // 1.15.235
    lightLast = 0; dirty = true;
    oarGlowBind();   // 1.15.88 : le fichier peut arriver apres le modele
    return out.length;
  }
  // 1.15.88 : l'objet qui porte chaque lumiere de l'OAR brille (emissive = couleur de la lumiere) tant qu'elle est allumee, comme le fullbright / glow que les scripts d'OpenSim
  // basculent avec la lumiere ; convoar ne garde pas l'UUID dans le GLB : objet retrouve par son nom (userData.name, nom d'origine du noeud) ET sa position dans le repere du GLB brut
  // (a OAR_GLOW_TOL pres ; les positions de NOM.lights.json sont arrondies au millimetre) ; faces de la prim seulement (pas les prims enfants d'un ensemble lie) ; matiere clonee
  // (une matiere partagee ferait briller d'autres objets) ; hors fusion (mergeBuild) ; region en tuiles (1.15.105) : objets cherches dans chaque tuile a son chargement
  // (oarTileBind), oublies a son dechargement (oarTileDrop) ; la vue d'ensemble (un bloc par tuile, sans objets nommes) ne brille pas.
  const OAR_GLOW_TOL = 0.01, OAR_AMPOULE = 0.6, OAR_AMPOULE_K = 2.5, oarGlow = [], oarBrightM = [];
  let oarGlowSig = null, oarBrightSig = null;
  function oarGlowBind(remerge = true) {
    for (const e of oarGlow) oarGlowOff(e);
    for (const e of oarBrightM) { e.m.color.copy(e.c0); e.m.emissive.copy(e.e0); e.m.emissiveIntensity = e.i0; e.m.emissiveMap = e.em0; e.m.needsUpdate = true; }   // 1.15.100
    oarGlow.length = 0; oarBrightM.length = 0; oarGlowSig = null;
    if (!model || (!oarLights.length && !oarBright.length)) { oarOvBuild(); return; }
    if (TL.on) { for (const t of TL.tiles) if (t.grp) oarBindIn(t.grp, t); oarStateApply(); oarOvBuild(); return; }   // 1.15.105 : region en tuiles : tuiles deja chargees
    const redo = remerge && MERGE.on;
    if (redo) mergeUndo();
    oarBindIn(model, null);
    oarStateApply();   // 1.15.101 : etat de la case Lumieres et de @os des la pose
    if (redo) mergeBuild(model);
  }
  // 1.15.105 : cherche les objets de NOM.lights.json dans scope (le modele, ou le groupe d'une tuile) ; positions dans le repere de model (GLB brut ; en tuiles, TL.root,
  // repere du modele d'origine) ; t : tuile a qui appartiennent les entrees (null : modele unique)
  function oarBindIn(scope, t) {
    lampBind(scope);
    model.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(model.matrixWorld).invert(), wp = new THREE.Vector3(), byName = new Map();
    scope.traverse(o => { const n = o.userData && o.userData.name; if (typeof n === 'string' && n) { if (!byName.has(n)) byName.set(n, []); byName.get(n).push(o); } });
    const meshes = l => {   // matieres (clonees) des faces de l'objet de l'OAR : meme nom, meme position (a OAR_GLOW_TOL pres)
      let best = null, bd = OAR_GLOW_TOL;
      for (const o of byName.get(l.name) || []) { o.getWorldPosition(wp).applyMatrix4(inv); const d = Math.hypot(wp.x - l.p[0], wp.y - l.p[1], wp.z - l.p[2]); if (d <= bd) { bd = d; best = o; } }
      if (!best) return [];
      const all = [];
      if (best.isMesh) all.push(best);
      for (const c of best.children) if (c.isMesh && !(c.userData && c.userData.name)) all.push(c);   // primitives du meme noeud (GLTFLoader, dans l'ordre des faces de la prim), pas les prims enfants
      // faces qui brillent : celles que NOM.lights.json donne (fullbright ou glow dans l'OAR, oar2glb 1.15.88 : face n = n-ieme primitive, verifie sur la region airport) ;
      // fichier plus ancien (sans faces) : la seule face tournee vers le bas (dessous d'un pave, d'une tete de lampadaire), ou l'objet entier s'il n'a qu'une face
      let ms = all;
      if (l.fa) ms = l.fa.filter(k => k < all.length).map(k => all[k]);
      else if (all.length > 1) {
        let low = null, ly = Infinity;
        const nv = new THREE.Vector3(), nm = new THREE.Matrix3();
        for (const o of all) {
          const na = o.geometry && o.geometry.attributes.normal, ix = o.geometry && o.geometry.index; if (!na) continue;
          // les primitives d'un meme mesh partagent souvent un seul tampon de sommets (convoar) : seuls les indices disent quels sommets sont a cette face
          nv.set(0, 0, 0); const n = ix ? ix.count : na.count;
          for (let k = 0; k < n; k++) { const v = ix ? ix.getX(k) : k; nv.x += na.getX(v); nv.y += na.getY(v); nv.z += na.getZ(v); }
          nv.applyMatrix3(nm.getNormalMatrix(o.matrixWorld)).normalize();
          if (nv.y < ly) { ly = nv.y; low = o; }
        }
        ms = low ? [low] : [];
      }
      const bx = new THREE.Box3(); for (const o of all) bx.expandByObject(o);
      const d = bx.getSize(new THREE.Vector3()), petit = Math.max(d.x, d.y, d.z) <= OAR_AMPOULE;
      return ms.filter(o => o.material && !Array.isArray(o.material) && o.material.emissive).map(o => { if (!o.userData.oarGlow) { if (!o.userData.oarSlide) o.material = o.material.clone(); o.userData.oarGlow = true; } o.material.userData.oarPetit = petit; return o.material; });
    };
    oarLights.forEach((l, i) => { for (const m of meshes(l)) oarGlow.push({ i, m, t, c0: m.color.clone(), e0: m.emissive.clone(), i0: m.emissiveIntensity, em0: m.emissiveMap, o0: m.opacity, k: 1, verre: !!l.fa && m.transparent && m.opacity < 0.999, petit: !!m.userData.oarPetit }); });
    // 1.15.100 : face fullbright d'un objet sans lumiere : dessinee sans eclairage, comme dans OpenSim (meme aspect de jour et de nuit ; interrupteur @os et case Projecteurs sans effet) :
    // couleur de base -> emissive, texture -> emissiveMap, couleur diffuse a 0 ; region en tuiles : tuile par tuile, comme l'eclat des lumieres (1.15.105)
    oarBright.forEach(l => { for (const m of meshes(l)) { if (oarBrightM.some(e => e.m === m)) continue; oarBrightM.push({ name: l.name, m, t, c0: m.color.clone(), e0: m.emissive.clone(), i0: m.emissiveIntensity, em0: m.emissiveMap }); } });
  }
  // 1.15.101 / 1.15.105 : applique tout de suite l'etat de la case Lumieres (cfg.spots) et de @os aux objets trouves (modele ou nouvelle tuile)
  function oarStateApply() { oarGlowSig = null; oarBrightSig = null; const off = cfg.spots === false || LIGHT.off.has(OAR_ID); oarGlowTick(off); oarBrightTick(off); dirty = true; oarOvSync(); }
  // 1.15.105 : tuile chargee : ses objets lumineux ; tuile dechargee : ses entrees retirees (ses matieres sont liberees avec elle)
  function oarTileBind(t) { if (!t.grp || !model || (!oarLights.length && !oarBright.length)) return; oarBindIn(t.grp, t); oarStateApply(); }
  function oarTileDrop(t) {
    for (const a of [oarGlow, oarBrightM]) { let k = 0; for (const e of a) if (e.t !== t) a[k++] = e; a.length = k; }
  }
  // 1.15.107 : vue d'ensemble d'une region en tuiles : glb2tiles.py n'y garde pas les objets de moins de 3 m (--ov-threshold) et n'y met qu'une matiere par tuile (couleurs
  // de sommets) : ni la lampe ni l'objet fullbright n'y sont. A la place, un point lumineux de taille fixe a l'ecran a la position de chaque lumiere de l'OAR (sa couleur) et
  // de chaque objet fullbright (blanc), dessine seulement la ou la cellule de la vue d'ensemble est affichee (tuile detaillee absente : ovSync). Un seul objet Points, dans
  // le repere de la scene (position passee par la transformation du modele, comme les PointLight) ; tuile d'un point : la plus petite boîte qui le contient ; index des points
  // visibles refait quand une cellule change ; eteint par la case Lumieres (cfg.spots) et l'interrupteur @os (lightTick). Rien en un seul GLB ni sans vue d'ensemble.
  const OAR_OV_PX = 6;
  let oarOv = null, oarOvTex = null;
  function oarOvBuild() {
    if (oarOv) { scene.remove(oarOv.pts); oarOv.pts.geometry.dispose(); oarOv.pts.material.dispose(); oarOv = null; dirty = true; }
    if (!TL.on || !model || OV.state !== 'ready' || (!oarLights.length && !oarBright.length)) return;
    model.updateMatrixWorld(true);
    const M = model.matrixWorld, c = new THREE.Color(), pos = [], col = [], tl = [], nt = [];
    const all = oarLights.map(o => o.c).concat(oarBright.map(() => [1, 1, 1])), pts = oarLights.concat(oarBright);
    pts.forEach((o, i) => {
      if (o.obj && !o.pl) return;   // 1.16.89 : objet pas encore vu
      oarV.set(o.p[0], o.p[1], o.p[2]).applyMatrix4(M);
      let best = null, ba = Infinity;
      for (const t of TL.tiles) if (t.ov && inTile(t, oarV.x, oarV.z, 0)) { const a = (t.box[2] - t.box[0]) * (t.box[3] - t.box[1]); if (a < ba) { ba = a; best = t; } }
      if (!best) return;
      c.setRGB(all[i][0], all[i][1], all[i][2], THREE.SRGBColorSpace);
      pos.push(oarV.x, oarV.y, oarV.z); col.push(c.r, c.g, c.b); tl.push(best); nt.push(o);
    });
    if (!tl.length) return;
    if (!oarOvTex) {
      const cv = document.createElement('canvas'); cv.width = cv.height = 32;
      const x = cv.getContext('2d'), gr = x.createRadialGradient(16, 16, 0, 16, 16, 16);
      gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      x.fillStyle = gr; x.fillRect(0, 0, 32, 32);
      oarOvTex = new THREE.CanvasTexture(cv); oarOvTex.colorSpace = THREE.SRGBColorSpace;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    const m = new THREE.PointsMaterial({ size: OAR_OV_PX, sizeAttenuation: false, vertexColors: true, map: oarOvTex, transparent: true, depthWrite: false, fog: false, toneMapped: false, blending: THREE.AdditiveBlending });
    const p = new THREE.Points(g, m); p.name = 'oarOverviewLights'; p.renderOrder = 1;
    scene.add(p);
    oarOv = { pts: p, tl, nt, off: null, nuit: null, n: 0 };
    oarOvSync();
  }
  function oarOvSync() {
    if (!oarOv) return;
    const off = cfg.spots === false || LIGHT.off.has(OAR_ID), nuit = nightOn(), idx = [];
    if (!off) oarOv.tl.forEach((t, i) => { if (t.ov && t.ov.visible && (oarOv.nt[i].c === undefined || oarLit(oarOv.nt[i]))) idx.push(i); });
    oarOv.off = off; oarOv.nuit = nuit; oarOv.n = idx.length;
    oarOv.pts.geometry.setIndex(idx); oarOv.pts.visible = idx.length > 0; dirty = true;
  }
  // 1.15.267 : une face lumineuse garde sa texture et sa couleur, comme le fullbright d'OpenSim. Avant, elle prenait la couleur unie de la lumiere : un lampadaire
  // entierement fullbright a texture noire (« Classic Street Light - Duel Globes ») devenait tout blanc. Face blanche : couleur de la lumiere, comme avant ; face
  // texturee : dessinee sans eclairage (diffuse a 0) avec sa texture
  function oarGlowOff(e, l) { const m = e.m, n = m.emissiveMap !== e.em0; if (l && l.nt && l.dc) m.color.setRGB(l.dc[0], l.dc[1], l.dc[2]); else m.color.copy(e.c0); m.emissive.copy(e.e0); m.emissiveIntensity = e.i0; m.emissiveMap = e.em0; m.opacity = e.o0; if (n) m.needsUpdate = true; }
  function oarGlowOn(e, l) {
    // 1.15.268 : le verre (face transparente d'un objet qui eclaire : globe d'un lampadaire) prend la couleur de la lumiere, un peu plus opaque ; une ampoule (objet qui
    // eclaire de 60 cm au plus) brille plus fort que sa texture : choix d'affichage, plus lumineux qu'OpenSim (qui dessine un halo, le glow, que la page n'a pas)
    if (e.verre) {
      const v = e.m, r = v.emissiveMap !== null;
      v.emissive.setRGB(l.c[0], l.c[1], l.c[2], THREE.SRGBColorSpace); v.emissiveMap = null; v.color.setRGB(0, 0, 0); v.emissiveIntensity = l.fl ? l.it : 1; v.opacity = Math.max(e.o0, 0.6); if (r) v.needsUpdate = true; return;
    }
    const m = e.m, c = l.nt && l.nc ? new THREE.Color(l.nc[0], l.nc[1], l.nc[2]) : e.c0, n = m.emissiveMap !== m.map;
    if (l.nt) m.color.copy(c);   // 1.15.271 : la couleur eteinte du jour s'efface
    if (l.mc || Math.min(c.r, c.g, c.b) > 0.95) m.emissive.setRGB(l.c[0], l.c[1], l.c[2], THREE.SRGBColorSpace); else m.emissive.copy(c);
    m.emissiveMap = m.map; m.emissiveIntensity = l.it;
    if (m.map) { m.color.setRGB(0, 0, 0); if (!l.fl) m.emissiveIntensity = 1; if (e.petit) { e.k = OAR_AMPOULE_K; m.emissiveIntensity *= e.k; } }
    if (n) m.needsUpdate = true;
  }
  function oarGlowTick(off) {
    const sig = off ? '0' : (nightOn() ? '2' : '1') + ':' + LAMP.v;   // 1.15.271 : 2 : nuit (lampes de nuit allumees)
    if (sig === oarGlowSig || !oarGlow.length) return;
    oarGlowSig = sig; dirty = true;
    for (const e of oarGlow) {
      const l = oarLights[e.i];
      if (off || !oarLit(l)) oarGlowOff(e, l); else oarGlowOn(e, l);
    }
  }
  // 1.15.101 : fullbright sans lumiere eteint avec la case Lumieres (cfg.spots) et l'interrupteur @os : matiere d'origine, eclairee par la scene ; allume : sans eclairage
  function oarBrightTick(off) {
    const sig = off ? '0' : '1';
    if (sig === oarBrightSig || !oarBrightM.length) return;
    oarBrightSig = sig; dirty = true;
    for (const e of oarBrightM) {
      const m = e.m;
      if (off) { m.color.copy(e.c0); m.emissive.copy(e.e0); m.emissiveIntensity = e.i0; m.emissiveMap = e.em0; } else { m.emissive.copy(e.c0); m.emissiveMap = m.map; m.color.setRGB(0, 0, 0); m.emissiveIntensity = 1; }
      m.needsUpdate = true;
    }
  }
  function oarTick(ref, off) {
    oarGlowTick(off || LIGHT.off.has(OAR_ID));   // 1.15.88
    const root = model, cand = [];
    if (!off && root && !LIGHT.off.has(OAR_ID)) {
      const M = root.matrixWorld;
      oarLights.forEach((o, i) => { if (!oarLit(o) || (o.obj && !lumLa(o))) return; suitPos(o, M, oarV); if (o.sn && !visibleUp(o.sn)) return; cand.push({ i, x: oarV.x, y: oarV.y, z: oarV.z, d: Math.hypot(ref.x - oarV.x, ref.y - oarV.y, ref.z - oarV.z) }); });
      cand.sort((a, b) => a.d - b.d);
    }
    const dose = oarDose(), port = oarPortee();
    oarPool.forEach((q, k) => {
      const e = cand[k], sig = e ? e.i + ':' + e.x.toFixed(3) + ',' + e.y.toFixed(3) + ',' + e.z.toFixed(3) + ':' + dose + ':' + port : '';
      q.d = e ? e.d : Infinity;   // 1.15.235 : distance au visiteur (vacillement seulement a portee)
      if (sig === q.sig) return;
      q.sig = sig; dirty = true;
      if (!e) { q.l.intensity = 0; q.fl = false; return; }
      const o = oarLights[e.i];
      q.l.position.set(e.x, e.y, e.z); q.l.color.setRGB(o.c[0], o.c[1], o.c[2], THREE.SRGBColorSpace); q.l.intensity = LIGHT_K * dose * o.it * Math.pow(OAR_REF, o.fo - 2); q.l.distance = o.rd * port; q.l.decay = o.fo;
      q.i = e.i; q.fl = o.fl; q.b = q.l.intensity;   // 1.15.235 : intensite de base du vacillement
    });
  }
  // 1.15.278 : murs qui arretent les lumieres de l'OAR (cfg.oarWalls, case « Murs qui arretent la lumiere ») : pour chaque lumiere allumee, distance du premier grand obstacle opaque dans
  // chaque direction, dessinee une fois (six vues de OARW_N pixels autour de la lampe, reportees dans un carre de OARW_O) dans une seule texture (un carre par lumiere) lue par toutes les matieres eclairees ; refaite seulement
  // quand la lumiere ou un obstacle a sa portee change (porte, objet deplace, tuile chargee) : empreinte relevee tous les OARW_MS. Pas d'ombre three.js : une texture par lumiere, limite de 16.
  // Obstacles : murs, planchers, toits opaques (oarWallGrand), pleine lumiere comprise (1.15.279 : les maisons de This_n_That sont en fullbright et etaient ecartees a tort) ; ni vitres
  // (transparent), ni feuillages (alphaTest), ni meubles, ni la prim qui porte la lumiere, ni l'objet de moins de 4 m qui la contient. Faces de devant seulement : une lampe prise dans
  // l'epaisseur d'un mur n'y voit que des dos et n'est pas enfermee ; une lampe posee a quelques centimetres d'un mur (foyer mural) est bien arretee par lui.
  const OARW_N = 256, OARW_O = 512, OARW_MS = 500, OARW_PRES = 0.02, OARW_ROWS = OAR_MAX_HAUT, OARW_COL = 8;
  const OARW = { rt: null, cube: null, oct: null, keys: [], sigs: [], last: 0, mat: null, sc: null, cam: null, prox: [], n: 0, ms: 0, tms: 0, geo: new Map(), out: null,
    u: { oarwT: { value: null }, oarwP: { value: new THREE.Vector2(0, OARW_O) }, oarwL: { value: Array.from({ length: OARW_ROWS }, () => new THREE.Vector4(0, 0, 0, -1)) } } };
  const OARW_F = [[1, 0, 0, 0, 1, 0], [-1, 0, 0, 0, 1, 0], [0, 0, 1, 0, 1, 0], [0, 0, -1, 0, 1, 0], [0, 1, 0, 0, 0, 1], [0, -1, 0, 0, 0, 1]].map(a => {   // axe vise, haut -> matrice de la camera
    const f = new THREE.Vector3(a[0], a[1], a[2]), u = new THREE.Vector3(a[3], a[4], a[5]), r = new THREE.Vector3().crossVectors(f, u); return new THREE.Matrix4().makeBasis(r, u, f.negate()); });
  {
    const C = THREE.ShaderChunk, a = 'getPointLightInfo( pointLight, geometryPosition, directLight );';
    if (!C.lights_pars_begin.includes('oarwVu') && C.lights_fragment_begin.includes(a)) {
      C.lights_pars_begin += `
#if NUM_POINT_LIGHTS > 0
uniform sampler2D oarwT; uniform vec2 oarwP; uniform vec4 oarwL[ NUM_POINT_LIGHTS ];
float oarwVu( in vec3 d, const in vec3 n, const in float range, const in float row ) {
  vec3 a = abs( d ), b = abs( n ); d += n * ( 0.01 + 0.01 * max( a.x, max( a.y, a.z ) ) ); a = abs( d );
  // marge : un point de la texture couvre un petit angle ; l'erreur de distance depend de l'inclinaison de la surface (nulle de face). Une marge fixe laissait passer la lumiere sous un plancher a 12 cm du terrain
  float m = max( a.x, max( a.y, a.z ) ), g = b.x + b.y + b.z - ( m == a.x ? b.x : m == a.y ? b.y : b.z ), e = min( 0.3, 0.004 + 0.002 * g * m / max( 0.001, abs( dot( n, d ) ) ) );
  vec2 q = d.xz / ( a.x + a.y + a.z ), s = vec2( q.x < 0.0 ? - 1.0 : 1.0, q.y < 0.0 ? - 1.0 : 1.0 );
  if ( d.y < 0.0 ) q = ( 1.0 - abs( q.yx ) ) * s;
  vec4 t = texelFetch( oarwT, ivec2( ( q * 0.5 + 0.5 ) * oarwP.y + oarwP.y * vec2( mod( row, ${OARW_COL}.0 ), floor( ( row + 0.5 ) / ${OARW_COL}.0 ) ) ), 0 );
  return m * ( 1.0 - e ) - 0.01 <= ( t.r + t.g / 255.0 ) * range ? 1.0 : 0.0;
}
#endif
`;
      // une lumiere hors de portee, de dos ou cachee n'ajoute rien : son calcul est saute (rendu logiciel, dix lumieres : environ 15 % de temps d'image en moins, plus que le cout des murs)
      const b = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
      // 1.15.294 : la boucle des lumieres reste une boucle (three.js la recopiait une fois par lumiere : avec 100 lumieres, matieres tres longues a preparer) ; les ombres three.js ne servent pas ici
      {
        const L0 = C.lights_fragment_begin, i0 = L0.indexOf('#pragma unroll_loop_start'), i1 = L0.indexOf('#pragma unroll_loop_end'), bo = L0.slice(i0, i1);
        if (i0 > 0 && i1 > i0 && bo.includes('i < NUM_POINT_LIGHTS')) C.lights_fragment_begin = L0.slice(0, i0) + bo.replace('#pragma unroll_loop_start', '').replace(/#if defined\( USE_SHADOWMAP \)[\s\S]*?#endif/, '').replace('pointLight = pointLights[ i ];', `{ vec3 oarwD = pointLights[ i ].position - geometryPosition; float oarwR = pointLights[ i ].distance;
		if ( ( oarwR > 0.0 && dot( oarwD, oarwD ) > oarwR * oarwR ) || dot( geometryNormal, oarwD ) <= 0.0 ) continue; }   // hors de portee ou de dos : rien d'autre a calculer
		pointLight = pointLights[ i ];`) + L0.slice(i1 + '#pragma unroll_loop_end'.length);
      }
      C.lights_fragment_begin = C.lights_fragment_begin.replace(a, a + `
		directLight.visible = directLight.visible && dot( geometryNormal, directLight.direction ) > 0.0;
		if ( oarwP.x > 0.5 && directLight.visible && oarwL[ i ].w >= 0.0 ) directLight.visible = oarwVu( oarwX - oarwL[ i ].xyz, oarwN, pointLight.distance, oarwL[ i ].w ) > 0.5;`).replace(b, 'if ( directLight.visible ) ' + b).replace('	PointLight pointLight;', '	PointLight pointLight; vec3 oarwX = cameraPosition + geometryPosition * mat3( viewMatrix ), oarwN = geometryNormal * mat3( viewMatrix );');
    }
    THREE.Material.prototype.onBeforeCompile = function (sh) { if (sh.uniforms) Object.assign(sh.uniforms, OARW.u); };   // memes objets d'uniformes pour toutes les matieres
  }
  // 1.16.82 : passe-muraille, pour ce visiteur seulement : les murs et les objets ne l'arretent plus ; sols, etages, marches et rampes le portent toujours. 1.16.83 : rien ne change a l'ecran
  const MUR = { on: false };
  function murSet(on) { on = !!on && walking; if (on === MUR.on) return on; MUR.on = on; walkStep(0); dirty = true; if (onMur) onMur(on); return on; }
  renderer.domElement.addEventListener('webglcontextrestored', () => { OARW.keys.length = 0; OARW.sigs.length = 0; OARW.last = 0; });
  function oarWallOff() { if (OARW.u.oarwP.value.x) { OARW.u.oarwP.value.x = 0; dirty = true; } }
  function oarWallInit(rows) {
    const W0 = OARW;
    if (!W0.mat) {
      W0.mat = new THREE.ShaderMaterial({ side: THREE.FrontSide, toneMapped: false, uniforms: { c: { value: new THREE.Vector3() }, r: { value: 1 } },
        vertexShader: 'varying vec3 w; void main() { vec4 p = modelMatrix * vec4( position, 1.0 ); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
        fragmentShader: 'uniform vec3 c; uniform float r; varying vec3 w; void main() { vec3 a = abs( w - c ); float d = min( max( a.x, max( a.y, a.z ) ) / r, 1.0 ) * 255.0; gl_FragColor = d >= 255.0 ? vec4( 1.0 ) : vec4( floor( d ) / 255.0, fract( d ), 0.0, 1.0 ); }' });
      W0.sc = new THREE.Scene(); W0.sc.matrixWorldAutoUpdate = false;
      W0.cam = new THREE.PerspectiveCamera(90, 1, OARW_PRES, 20); W0.cam.matrixAutoUpdate = false; W0.cam.matrixWorldAutoUpdate = false;
    }
    if (!W0.cube) {   // les six vues, puis leur report dans un carre (projection octaedrique : une seule division par lecture)
      W0.cube = new THREE.WebGLRenderTarget(6 * OARW_N, OARW_N, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
      const q = new THREE.Mesh(g, new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, toneMapped: false, uniforms: { t: { value: W0.cube.texture } },
        vertexShader: 'varying vec2 p; void main() { p = position.xy; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
        fragmentShader: `uniform sampler2D t; varying vec2 p; void main() {
          vec3 d = vec3( p.x, 1.0 - abs( p.x ) - abs( p.y ), p.y ); if ( d.y < 0.0 ) d.xz = ( 1.0 - abs( p.yx ) ) * vec2( p.x < 0.0 ? - 1.0 : 1.0, p.y < 0.0 ? - 1.0 : 1.0 );
          vec3 a = abs( d ); float m, f; vec2 q;
          if ( a.x >= a.y && a.x >= a.z ) { m = a.x; f = d.x > 0.0 ? 0.0 : 1.0; q = vec2( d.x > 0.0 ? d.z : - d.z, d.y ); }
          else if ( a.z >= a.y ) { m = a.z; f = d.z > 0.0 ? 2.0 : 3.0; q = vec2( d.z > 0.0 ? - d.x : d.x, d.y ); }
          else { m = a.y; f = d.y > 0.0 ? 4.0 : 5.0; q = vec2( d.y > 0.0 ? d.x : - d.x, d.z ); }
          gl_FragColor = texelFetch( t, ivec2( clamp( floor( ( q / m * 0.5 + 0.5 ) * ${OARW_N}.0 ), 0.0, ${OARW_N - 1}.0 ) + vec2( f * ${OARW_N}.0, 0.0 ) ), 0 ); }` }));
      q.frustumCulled = false; W0.oct = new THREE.Scene(); W0.oct.add(q);
    }
    if (W0.rt && W0.n === rows) return;
    if (W0.rt) W0.rt.dispose();
    W0.rt = new THREE.WebGLRenderTarget(Math.min(OARW_COL, rows) * OARW_O, Math.ceil(rows / OARW_COL) * OARW_O, {   // huit carres par ligne : 128 lumieres tiennent dans 4096 x 8192
      depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false });
    W0.n = rows; W0.keys = new Array(rows).fill(null); W0.sigs = new Array(rows).fill(null);
    W0.u.oarwT.value = W0.rt.texture;
  }
  const oarwS = new THREE.Sphere(), oarwV = new THREE.Vector3(), oarwB = new THREE.Box3();
  // boite (repere de la partie) de toute la prim : les faces d'une meme prim sont des enfants sans nom d'origine (GLTFLoader)
  function oarWallPrim(o, geoOf) {
    const p = !(o.userData && o.userData.name) && o.parent && o.parent !== model && o.parent.userData && o.parent.userData.name ? o.parent : o, b = oarwB.makeEmpty();
    for (const c of p === o ? [o] : p.children.concat(p.isMesh ? [p] : [])) if (c.isMesh && (c === o || c === p || !(c.userData && c.userData.name))) { const g = geoOf(c); if (g && g.attributes.position) { if (!g.boundingBox) g.computeBoundingBox(); b.union(g.boundingBox); } }
    return b;
  }
  // mur, plancher ou toit, pas un meuble : au moins 4 m, ou plat (0,6 m d'epaisseur au plus) : dresse d'au moins 1,5 m sur 0,6 m, couche d'au moins 2,5 m sur 2,5 m ; une face seule : 1,5 m sur 0,4 m
  function oarWallGrand(c, x, y, z, M, prim) {
    const e = [[c.x * x, Math.abs(M[1]) / (x || 1)], [c.y * y, Math.abs(M[5]) / (y || 1)], [c.z * z, Math.abs(M[9]) / (z || 1)]].sort((p, q) => q[0] - p[0]), a = e[0][0], b = e[1][0];
    if (a < 1.5 || b < 0.4) return false;
    return !prim || a >= 4 || (e[2][0] <= 0.6 && b >= (e[2][1] > 0.7 ? 2.5 : 0.6));
  }
  function oarWallTick(now) {
    const act = [];
    if (cfg.oarWalls !== false && model) oarPool.forEach((q, k) => { if (k < OARW_ROWS && q.sig && q.l.intensity > 0) act.push({ k, q, key: q.i + ':' + q.l.position.toArray().map(v => v.toFixed(3)).join() + ':' + q.l.distance.toFixed(3), r: q.l.distance }); });
    if (!act.length) { oarWallOff(); return; }
    oarWallInit(Math.min(OARW_ROWS, oarPool.length));
    const neuf = act.some(e => !OARW.keys.includes(e.key));
    if (neuf || now - OARW.last >= OARW_MS) {
      OARW.last = now; const t0 = performance.now(), garde = new Set(act.map(e => e.key));
      for (const e of act) {
        e.row = OARW.keys.indexOf(e.key);
        if (e.row < 0) { e.row = OARW.keys.findIndex(x => !x || !garde.has(x)); OARW.keys[e.row] = e.key; OARW.sigs[e.row] = null; }
        e.list = []; e.h = 0;
      }
      if (OARW.out !== MERGE.out) { OARW.out = MERGE.out; OARW.geo = new Map(); }
      if (OARW.geo.size !== MERGE.orig.length) { OARW.geo.clear(); for (const r of MERGE.orig) OARW.geo.set(r.o, r.geo); }
      const geoOf = o => OARW.geo.get(o) || o.geometry;
      const voir = (m, o, g, t, n) => {   // m : maillage dessine ; o, g : partie d'origine et sa geometrie ; t, n : ses sommets dans m (n = 0 : tout)
        if (!g.boundingSphere) g.computeBoundingSphere();
        oarwS.copy(g.boundingSphere).applyMatrix4(o.matrixWorld);
        let pr = null;
        for (const e of act) {
          const L = e.q.l.position, d = L.distanceTo(oarwS.center); if (d > e.r + oarwS.radius) continue;
          if (!pr) {
            if (!g.boundingBox) g.computeBoundingBox();
            const M = o.matrixWorld.elements, x = Math.hypot(M[0], M[1], M[2]), y = Math.hypot(M[4], M[5], M[6]), z = Math.hypot(M[8], M[9], M[10]);
            if (!oarWallGrand(g.boundingBox.getSize(oarwV), x, y, z, M, false)) return;
            const b = oarWallPrim(o, geoOf).clone(); b.getSize(oarwV); const G = Math.max(oarwV.x * x, oarwV.y * y, oarwV.z * z);
            if (!oarWallGrand(oarwV, x, y, z, M, true)) return;
            pr = { b, petit: G < 4, s: Math.min(x, y, z) || 1, inv: null };
          }
          if (Math.hypot(o.matrixWorld.elements[12] - L.x, o.matrixWorld.elements[13] - L.y, o.matrixWorld.elements[14] - L.z) < 0.03) continue;   // la prim qui porte la lumiere (centre de la lumiere = centre de la prim)
          if (pr.petit) { if (!pr.inv) pr.inv = new THREE.Matrix4().copy(o.matrixWorld).invert(); if (pr.b.distanceToPoint(oarwV.copy(L).applyMatrix4(pr.inv)) * pr.s < 0.3) continue; }
          const M = o.matrixWorld.elements; let h = (o.id * 31 + t) | 0; for (const q of [0, 1, 2, 5, 10, 12, 13, 14]) h = Math.imul(h ^ Math.round(M[q] * 1000), 16777619);
          e.h = (e.h + h) | 0; e.list.push([m, t, n]);
        }
      };
      const main = new Set([CARRY.node, ...CARRY.follow]); for (const r of OBJ_HELD.keys()) main.add(objFind(r));   // 1.16.55 : ce qui est en main ou conduit n'est pas un mur avant d'etre pose
      const passe = o => {
        if (!o.visible || main.has(o)) return;
        if (o.isMesh && (o.layers.mask & 1) && !o.isSkinnedMesh && !o.isInstancedMesh && o.geometry && o.geometry.attributes.position && (o.userData.spinning ? oarWallPorte(o) : true)) {
          const m = Array.isArray(o.material) ? o.material[0] : o.material;
          if (m && m.visible && !m.transparent && (!(m.alphaTest > 0) || m.userData.solidOrig)) {
            const P = o.userData.mergedParts;
            if (P) { const g = o.geometry, tot = (g.index ? g.index.count : g.attributes.position.count) / 3; P.forEach((p, i) => voir(o, p.node, geoOf(p.node), p.t0 * 3, ((i + 1 < P.length ? P[i + 1].t0 : tot) - p.t0) * 3)); }
            else voir(o, o, o.geometry, 0, 0);
          }
        }
        for (const c of o.children) passe(c);
      };
      if (neuf) model.updateMatrixWorld(); passe(model);
      let fait = 0;
      for (const e of act) if (OARW.sigs[e.row] !== e.h) { oarWallDraw(e); OARW.sigs[e.row] = e.h; fait++; }
      OARW.tms = performance.now() - t0; if (fait) { dirty = true; OARW.ms = OARW.tms; }
    }
    for (const v of OARW.u.oarwL.value) v.w = -1;
    for (const e of act) { const p = e.q.l.position; OARW.u.oarwL.value[e.k].set(p.x, p.y, p.z, OARW.keys.indexOf(e.key)); }
    if (!OARW.u.oarwP.value.x) { OARW.u.oarwP.value.x = 1; dirty = true; }
  }
  // une porte arrete la lumiere (elle bouge, mais c'est un mur) ; 1.16.55 : pas la portiere d'un vehicule, d'un objet de la taille d'une voiture, ou d'un objet qui tourne ou se deplace :
  // la carte des murs, refaite deux fois par seconde au plus, la suivait par saccades
  const OARW_PORT = new WeakMap();
  function oarWallPorte(o) {
    for (let p = o; p && p !== model; p = p.parent) if (p.userData && p.userData.porte === true) {
      for (let q = p.parent; q && q !== model; q = q.parent) if (Array.isArray(q.userData.spin) || (KFM.by.has(q) && !KFM.by.get(q).door)) return false;
      const top = pilTop(p); if (top && top !== p && vehOf(top)) return false;
      let a = OARW_PORT.get(p); if (a === undefined) OARW_PORT.set(p, a = !!porteAuto(p)); return !a;
    }
    return false;
  }
  function oarWallDraw(e) {
    const W0 = OARW, L = e.q.l.position, by = new Map(), rt0 = renderer.getRenderTarget(), ac = renderer.autoClear, cc = renderer.getClearColor(new THREE.Color()), ca = renderer.getClearAlpha();
    for (const [m, t, n] of e.list) { let a = by.get(m); if (!a) by.set(m, a = []); if (n) a.push({ start: t, count: n, materialIndex: 0 }); }
    W0.sc.clear(); const rendu = []; let i = 0;
    for (const [m, gr] of by) {
      const p = W0.prox[i] || (W0.prox[i] = new THREE.Mesh()); i++; p.matrixAutoUpdate = false; p.geometry = m.geometry; p.matrixWorld.copy(m.matrixWorld); p.material = gr.length ? [W0.mat] : W0.mat; W0.sc.add(p);
      if (gr.length) { rendu.push([m.geometry, m.geometry.groups]); m.geometry.groups = gr; }
    }
    W0.mat.uniforms.c.value.copy(L); W0.mat.uniforms.r.value = e.r; W0.cam.far = e.r * 1.05; W0.cam.near = Math.min(OARW_PRES, e.r / 4); W0.cam.updateProjectionMatrix();
    try {
      renderer.autoClear = true; renderer.setClearColor(0xffffff, 1); W0.cube.scissorTest = W0.rt.scissorTest = true;
      for (let f = 0; f < 6; f++) {
        W0.cube.viewport.set(f * OARW_N, 0, OARW_N, OARW_N); W0.cube.scissor.copy(W0.cube.viewport); renderer.setRenderTarget(W0.cube);
        W0.cam.matrixWorld.copy(OARW_F[f]).setPosition(L); W0.cam.matrixWorldInverse.copy(W0.cam.matrixWorld).invert();
        renderer.render(W0.sc, W0.cam);
      }
      W0.rt.viewport.set((e.row % OARW_COL) * OARW_O, Math.floor(e.row / OARW_COL) * OARW_O, OARW_O, OARW_O); W0.rt.scissor.copy(W0.rt.viewport); renderer.setRenderTarget(W0.rt); renderer.render(W0.oct, W0.cam);
    } finally {
      for (const [g, a] of rendu) g.groups = a;
      renderer.setRenderTarget(rt0); renderer.autoClear = ac; renderer.setClearColor(cc, ca); W0.sc.clear();
      for (const p of W0.prox) p.geometry = EMPTY_GEO;
    }
  }
  // 1.15.235 : lumieres des flammes (cle flicker de NOM.lights.json, posee par oar2glb sur une lumiere a 1,5 m au plus d'une partie animee par vignettes du meme objet) :
  // intensite de la PointLight et eclat de l'objet multiplies par oarFlick (trois sinus de frequences sans rapport simple, dephases par lumiere : environ 0,78 a 1,22 ; estimation
  // a juger a l'oeil), teinte un peu plus rouge quand la flamme baisse ; recalcule OAR_FLICK_HZ fois par seconde au plus, seulement pour une lumiere allumee dont le visiteur
  // est a moins de deux fois la portee (sinon la page redessinerait sans cesse pour rien) ; case Lumieres, @os et curseur de dosage : inchanges (oarTick, oarGlowTick)
  const OAR_FLICK_HZ = 20;
  let oarFlickN = 0, oarFlickLast = 0;
  const oarFlick = (i, t) => 1 + 0.12 * Math.sin(t * 8.17 + i * 1.7) + 0.06 * Math.sin(t * 23.3 + i * 4.1) + 0.04 * Math.sin(t * 41.9 + i * 2.3);
  // 1.15.239 : case « Flammes qui vacillent » decochee (cfg.oarFlicker === false) : intensite, teinte et eclat de base
  function oarFlickReset() {
    for (const q of oarPool) if (q.fl && q.l.intensity > 0) { const o = oarLights[q.i]; q.l.intensity = q.b; q.l.color.setRGB(o.c[0], o.c[1], o.c[2], THREE.SRGBColorSpace); }
    if (oarGlowSig > '0') for (const e of oarGlow) { const l = oarLights[e.i]; if (l.fl && oarLit(l)) e.m.emissiveIntensity = l.it * e.k; }
    dirty = true;
  }
  function oarFlickerTick(now) {
    if (!oarFlickN || cfg.oarFlicker === false || now - oarFlickLast < 1000 / OAR_FLICK_HZ) return;
    oarFlickLast = now;
    const t = now / 1000, near = new Set();
    for (const q of oarPool) {
      if (!q.fl || !(q.l.intensity > 0)) continue;
      const o = oarLights[q.i];
      if (!(q.d <= 2 * q.l.distance)) {   // hors de portee : intensite et couleur de base, une fois
        if (q.l.intensity !== q.b) { q.l.intensity = q.b; q.l.color.setRGB(o.c[0], o.c[1], o.c[2], THREE.SRGBColorSpace); dirty = true; }
        continue;
      }
      const f = oarFlick(q.i, t), k = Math.min(1, 1 - 0.3 * (1 - f));
      q.l.intensity = q.b * f; q.l.color.setRGB(o.c[0], o.c[1] * k, o.c[2] * k * k, THREE.SRGBColorSpace);
      near.add(q.i); dirty = true;
    }
    if (oarGlowSig > '0') for (const e of oarGlow) { const l = oarLights[e.i]; if (l.fl && oarLit(l)) e.m.emissiveIntensity = e.k * (near.has(e.i) ? l.it * oarFlick(e.i, t) : l.it); }   // hors de portee : eclat fixe
  }
  const lightSweep = new Map();   // 1.15.13 : balayage des projecteurs : id -> { pts, cum (longueurs cumulees), cyc, total, spd }
  function lightsBuild() {
    for (const p of lightPool) { scene.remove(p.l); scene.remove(p.l.target); p.l.dispose(); }
    lightPool.length = 0;
    lightZones = zones.filter(z => z.type === 'light');
    lightSweep.clear();
    for (const z of lightZones) if (z.lswp) {
      const pts = z.lswp, cyc = z.lloop === 'cycle', cum = [0];
      for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]));
      const last = pts[pts.length - 1], close = cyc ? Math.hypot(pts[0][0] - last[0], pts[0][1] - last[1], pts[0][2] - last[2]) : 0;
      lightSweep.set(z.id, { pts, cum, cyc, total: cum[cum.length - 1] + close, spd: z.lspd === undefined ? 2 : z.lspd });
    }
    for (let i = 0; i < Math.min(LIGHT_MAX, lightZones.length); i++) {
      const l = new THREE.SpotLight(0xffffff, 0, 20, 0.6, 0.35, 2); scene.add(l); scene.add(l.target);
      lightPool.push({ l, zid: null });
    }
    lightLast = 0; dirty = true;
  }
  // 1.15.33 : heure du balayage : heure du serveur de presence (SY, deja estimee pour la playlist commune) si connecte, sinon Date.now(). Tous les visiteurs connectes voient le meme point vise au meme instant, sans l'ecart de leurs horloges.
  function lightNowMs() { const s = syNow(); return s !== null ? s * 1000 : Date.now(); }
  // 1.15.13 : point vise d'un projecteur a l'instant tMs (millisecondes, horloge serveur si presence, sinon Date.now() : tous les visiteurs voient le meme balayage) ; sans balayage : le point vise fixe, ou 1 m sous la source
  function lightAimAt(z, tMs) {
    const w = lightSweep.get(z.id);
    if (!w) return z.laim || [z.x, z.y - 1, z.z];
    if (w.total <= 0) return w.pts[0];
    const n = w.pts.length, period = w.cyc ? w.total : 2 * w.total;
    let s = ((tMs / 1000) * w.spd) % period; if (s > w.total) s = period - s;   // aller-retour : on repart en sens inverse
    for (let i = 1; i <= (w.cyc ? n : n - 1); i++) {
      const a = w.pts[i - 1], b = w.pts[i % n], s0 = w.cum[i - 1], s1 = i < n ? w.cum[i] : w.total;
      if (s <= s1 || i === (w.cyc ? n : n - 1)) { const f = s1 > s0 ? Math.min(1, Math.max(0, (s - s0) / (s1 - s0))) : 0; return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]; }
    }
    return w.pts[0];
  }
  const AIM_DOWN = new THREE.Vector3(0, -1, 0);
  // 1.15.13 : mouvement du point vise : au plus 30 fois par seconde, seulement pour les projecteurs allumes et les corps visibles pres du visiteur (rien ne bouge dans l'editeur : il montre le trajet)
  function sweepTick(now) {
    if (!lightSweep.size || zoneEditor || now - sweepLast < 33) return;
    sweepLast = now;
    const t = lightNowMs(), ref = walking ? W.pos : camera.position;
    for (const p of lightPool) {
      if (!p.zid || p.l.intensity === 0) continue;
      const z = lightZones.find(q => q.id === p.zid); if (!z || !lightSweep.has(z.id)) continue;
      const ai = lightAimAt(z, t); p.l.target.position.set(ai[0], ai[1], ai[2]); p.l.target.updateMatrixWorld(); dirty = true;
    }
    if (lightBodyOn) for (const b of lightBodies) {
      const z = b.userData.lightZone; if (!z || !lightSweep.has(z.id) || LIGHT.off.has(z.id) || !b.visible || Math.hypot(ref.x - z.x, ref.y - z.y, ref.z - z.z) > zoneInfoDist()) continue;   // 1.15.34 : corps d'un projecteur eteint : fige
      const ai = lightAimAt(z, t), dx = ai[0] - z.x, dy = ai[1] - z.y, dz = ai[2] - z.z, dd = Math.hypot(dx, dy, dz) || 1;
      b.quaternion.setFromUnitVectors(AIM_DOWN, new THREE.Vector3(dx / dd, dy / dd, dz / dd)); dirty = true;
    }
  }
  function lightTick(now) {
    lumCherche(now);   // 1.16.89
    if (oarOv && (oarOv.off !== (cfg.spots === false || LIGHT.off.has(OAR_ID)) || oarOv.nuit !== nightOn())) oarOvSync();   // 1.15.107 : points de la vue d'ensemble (case Lumieres, @os)
    if ((!lightPool.length && !oarPool.length && !oarBrightM.length) || now - lightLast < 250) return;
    lightLast = now;
    const ref = walking ? W.pos : camera.position, off = cfg.spots === false;
    oarBrightTick(off || LIGHT.off.has(OAR_ID));   // 1.15.101 : fullbright sans lumiere (case Lumieres, @os)
    if (oarPool.length) { oarTick(ref, off); oarWallTick(now); }   // 1.15.85 : lumieres de l'OAR ; 1.15.278 : murs
    const cand = lightZones.filter(z => !LIGHT.off.has(z.id)).map(z => ({ z, d: Math.hypot(ref.x - z.x, ref.y - z.y, ref.z - z.z) })).sort((a, b) => a.d - b.d);   // 1.15.34 : un projecteur eteint libere sa place parmi les 4 plus proches
    lightPool.forEach((p, i) => {
      const z = off || !cand[i] ? null : cand[i].z, zid = z ? z.id : null;
      if (zid === p.zid && p.sig === (z ? JSON.stringify([z.x, z.y, z.z, z.lcol, z.lint, z.lrng, z.lang, z.lswp ? 1 : z.laim]) : '')) return;
      p.zid = zid; p.sig = z ? JSON.stringify([z.x, z.y, z.z, z.lcol, z.lint, z.lrng, z.lang, z.lswp ? 1 : z.laim]) : '';
      if (!z) { p.l.intensity = 0; dirty = true; return; }
      p.l.position.set(z.x, z.y, z.z);
      const ai = lightAimAt(z, lightNowMs()); p.l.target.position.set(ai[0], ai[1], ai[2]);   // 1.15.13 : fixe ou, avec un balayage, le point du moment (ensuite suivi par sweepTick)
      p.l.color.set(z.lcol || '#ffffff'); p.l.intensity = LIGHT_K * (z.lint === undefined ? 1 : z.lint);
      p.l.distance = z.lrng === undefined ? 20 : z.lrng; p.l.angle = (z.lang === undefined ? 35 : z.lang) * Math.PI / 180;
      p.l.target.updateMatrixWorld(); dirty = true;
    });
  }
  // 1.17.12 : seules : liste de zones a refaire (mode « Zones ») sans toucher aux autres (leurs videos, images et modeles restent) ; sans liste : tout, comme avant
  function zoneOte(L) {
    const S = new Set(L), ids = new Set(L.map(z => z.id)), G = zoneGroup.children.filter(c => ids.has(c.userData.zoneId));
    for (const z of L) { const e = mdlState.get(z.id); if (e) { const i = e.grid ? solidGrids.indexOf(e.grid) : -1; if (i >= 0) solidGrids.splice(i, 1); mdlState.delete(z.id); disposeObject(e.hold); } imgGone.delete(z.id); imgH.delete(z.id); markerMat.delete(z.id); actZones.delete(z); }
    zoneHit = zoneHit.filter(o => !S.has(zoneOf(o))); zoneAll = zoneAll.filter(o => !S.has(zoneOf(o))); zoneLabs = zoneLabs.filter(o => !G.includes(o.parent)); lightBodies = lightBodies.filter(o => !S.has(o.userData.lightZone));
    for (const [m, z] of [...meshZone]) if (S.has(z)) meshZone.delete(m);
    if (hoverZone && S.has(hoverZone)) setHover(null); G.forEach(zoneJette); if (L.some(z => z.type === 'light')) lightsBuild(); dirty = true;
  }
  function zoneJette(c) {
    zoneGroup.remove(c);
    c.traverse(o => { if (o.userData && o.userData.vdispose) o.userData.vdispose(); if (o.geometry) o.geometry.dispose(); if (o.material) { if (o.material.map && !o.material.map.userData.shared) o.material.map.dispose(); o.material.dispose(); } });   // vdispose : arrete la video d'un ecran (1.12.7)
  }
  function buildZones(seules) {
    if (seules) zoneOte(seules); else {
    mdlGen++; for (const e of mdlState.values()) disposeObject(e.hold); mdlState.clear(); solidGrids.length = 0;
    lightsBuild();   // 1.15.8 : projecteurs des zones light (jeu fixe, refait seulement quand les zones changent)
    for (const c of [...zoneGroup.children]) zoneJette(c);
    if (selBox) { scene.remove(selBox); selBox.geometry.dispose(); selBox.material.dispose(); selBox = null; }
    zoneHit = []; zoneAll = []; zoneLabs = []; lightBodies = []; meshZone.clear(); imgGone.clear(); imgH.clear();
    setHover(null);
    markerMat.clear();
    }
    for (const z of seules || zones) {
      if (zoneOff(z)) continue;   // mode tuiles : zone liée à un objet dont aucune tuile n'est chargée
      const link = zoneLink.get(z.id);
      const g = new THREE.Group(); g.userData.zoneId = z.id;
      if (!link) { g.position.set(z.x, z.y, z.z); g.rotation.y = z.yaw; }
      if (z.type === 'light') {   // 1.15.8 : projecteur : rien a voir en promenade ; dans l'editeur de zones, un anneau et un nom (comme un modele)
        g.rotation.set(0, 0, 0);
        const A0 = zoneEditor && z.lswp ? z.lswp[0] : lightAimAt(z, lightNowMs());   // 1.15.13 : point vise a montrer : dans l'editeur, le premier point du balayage
        if (zoneEditor) {
          const rm = new THREE.Mesh(new THREE.RingGeometry(0.25, 0.4, 24), new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide, fog: false }));
          rm.rotation.x = -Math.PI / 2; rm.position.y = 0.05; rm.userData.zone = z; g.add(rm); zoneAll.push(rm);
          const lab = makeLabel((zlabel(z) || z.id) + (z.private ? tr('core.private') : '')); lab.position.y = 2.9; lab.material.depthTest = false; lab.renderOrder = 999; overTop(lab); g.add(lab);
          // 1.15.10 : le faisceau vu de l'editeur : cone filaire de la longueur de la portee (au-dela, rien n'est eclaire), ligne et losange au point vise
          const ax = A0[0] - z.x, ay = A0[1] - z.y, az = A0[2] - z.z, ad = Math.hypot(ax, ay, az);
          if (ad > 0.01) {
            const len = z.lrng === undefined ? 20 : z.lrng, rad = Math.min(40, len * Math.tan((z.lang === undefined ? 35 : z.lang) * Math.PI / 180));
            const cg = new THREE.ConeGeometry(rad, len, 24, 1, true); cg.translate(0, -len / 2, 0);
            const cone = new THREE.Mesh(cg, new THREE.MeshBasicMaterial({ color: 0xffcc00, wireframe: true, transparent: true, opacity: 0.35, depthTest: false, fog: false }));
            cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), new THREE.Vector3(ax / ad, ay / ad, az / ad)); cone.renderOrder = 998; cone.userData.lightCone = true; g.add(cone);
            const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(ax, ay, az)]), new THREE.LineBasicMaterial({ color: 0xffcc00, depthTest: false, fog: false })); ln.renderOrder = 998; g.add(ln);
            const dm = new THREE.Mesh(new THREE.OctahedronGeometry(0.3), new THREE.MeshBasicMaterial({ color: 0xffcc00, depthTest: false, fog: false })); dm.position.set(ax, ay, az); dm.renderOrder = 999; g.add(dm);
          }
          if (z.lswp) {   // 1.15.13 : trajet du point vise : ligne jaune (refermee en boucle), losange a chaque point
            const pp = z.lswp.map(q => new THREE.Vector3(q[0] - z.x, q[1] - z.y, q[2] - z.z)); if (z.lloop === 'cycle') pp.push(pp[0].clone());
            const pl = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pp), new THREE.LineBasicMaterial({ color: 0xffcc00, depthTest: false, fog: false })); pl.renderOrder = 998; pl.userData.lightPath = true; g.add(pl);
            for (const q of z.lswp.slice(1)) { const d2 = new THREE.Mesh(new THREE.OctahedronGeometry(0.2), new THREE.MeshBasicMaterial({ color: 0xffcc00, depthTest: false, fog: false })); d2.position.set(q[0] - z.x, q[1] - z.y, q[2] - z.z); d2.renderOrder = 999; g.add(d2); }
          }
        }
        {   // 1.15.11 : corps du projecteur : cylindre a l'origine de la lumiere, face avant (la plus large) vers le point vise, surface de la face proportionnelle a l'intensite (rayon = 0,08 m x racine de l'intensite, au moins 0,04 m) ; page : montre ou masque avec les reperes de portail (T) ; editeur : toujours montre
          const bx = A0[0] - z.x, by = A0[1] - z.y, bz = A0[2] - z.z, bd = Math.hypot(bx, by, bz) || 1;
          const br = Math.max(0.04, 0.08 * Math.sqrt(z.lint === undefined ? 1 : z.lint)), bl = 3 * br;
          const bg = new THREE.CylinderGeometry(br * 0.7, br, bl, 16, 1); bg.translate(0, bl / 2, 0);
          const body = new THREE.Mesh(bg, new THREE.MeshBasicMaterial({ color: 0x3a3a3a, fog: false }));   // 1.15.12 : gris fonce, pas la couleur de la lumiere ; contour clair (lisible sur fond sombre comme sur fond clair)
          body.add(new THREE.LineSegments(new THREE.EdgesGeometry(bg), new THREE.LineBasicMaterial({ color: 0xe0e0e0, fog: false })));
          body.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), new THREE.Vector3(bx / bd, by / bd, bz / bd));
          body.userData.lightBody = z.id; body.userData.lightZone = z; body.visible = zoneEditor || lightBodyOn; lightBodies.push(body); g.add(body);
        }
        zoneGroup.add(g);
        continue;
      }
      if (z.mdl || z.type === 'model') {   // 1.12.39 : modele .glb pose a part ; g reste sans rotation : le cone d'une action ne penche pas avec pitch et roll
        g.rotation.set(0, 0, 0); mdlAdd(z, g);
        if (zoneEditor) {
          const rm = new THREE.Mesh(new THREE.RingGeometry(0.25, 0.4, 24), new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide, fog: false }));
          rm.rotation.x = -Math.PI / 2; rm.position.y = 0.05; rm.userData.zone = z; g.add(rm); zoneAll.push(rm);
          const lab = makeLabel((zlabel(z) || z.id) + (z.private ? tr('core.private') : '')); lab.position.y = 2.9; lab.material.depthTest = false; lab.renderOrder = 999; overTop(lab); g.add(lab);
        } else if (z.type !== 'model') coneFor(g, z);
        zoneGroup.add(g);
        continue;
      }
      if (z.type === 'video') {   // 1.12.7 : ecran video : tableau plaque sur un mur ; rien a cliquer en promenade ; selectionnable dans l'editeur comme une image
        const pl = videoPlane(z); g.add(pl); if (pl.userData.cap) g.add(pl.userData.cap);
        if (!zoneEditor) { pl.userData.zone = z; pl.userData.bk.userData.zone = z; zoneAll.push(pl, pl.userData.bk); zoneHit.push(pl, pl.userData.bk); }   // 1.12.10 : cliquable (pause / lecture) ; un ecran masque (fichier absent) ne reagit pas, voir zoneFromClick
        if (zoneEditor) { pl.userData.zone = z; pl.userData.bk.userData.zone = z; zoneAll.push(pl, pl.userData.bk); const lab = makeLabel(z.label || z.id); lab.position.y = (z.h > 0 ? z.h : z.w * 0.5625) / 2 + 0.3; lab.material.depthTest = false; lab.renderOrder = 999; overTop(lab); g.add(lab); }
        zoneGroup.add(g);
        continue;
      }
      if (z.type === 'image' || z.pic) {   // 1.12.36 : aussi le tableau d'un portail, d'une commande, d'une radio ou d'une musique (image dans pic)
        const pl = imagePlane(z.pic ? Object.assign({}, z, { target: z.pic }) : z); g.add(pl); if (pl.userData.cap) g.add(pl.userData.cap);
        if ((z.type === 'image' ? z.link : (z.type === 'portal' || z.type === 'ha') && z.trigger !== 'enter') && !zoneEditor && pl.visible) { pl.userData.zone = z; pl.userData.bk.userData.zone = z; zoneAll.push(pl, pl.userData.bk); zoneHit.push(pl, pl.userData.bk); }   // tableau avec lien : cliquable (survol, clic, E) ; sans lien ou image absente : il ne reagit pas
        if (zoneEditor) { pl.userData.zone = z; pl.userData.bk.userData.zone = z; zoneAll.push(pl, pl.userData.bk); const lab = makeLabel(z.label || z.id); lab.position.y = (z.h > 0 ? z.h : z.w * 0.75) / 2 + 0.3; lab.material.depthTest = false; lab.renderOrder = 999; overTop(lab); g.add(lab); }   // etiquette toujours entiere : le mur peut avoir des reliefs devant elle
        if (zoneNums && !zoneEditor && z.type === 'image') g.add(makeNumber(z));   // meme si l'image manque : le numero repere l'emplacement
        zoneGroup.add(g);
        continue;
      }
      const kind = z.type === 'url' && /^\s*hop:/i.test(z.target) ? tr('core.kind.hop') : { url: tr('core.kind.url'), ha: tr('core.kind.ha'), portal: tr('core.kind.portal'), spawn: tr('core.kind.spawn'), cast: tr('core.kind.cast'), audio: tr('core.kind.audio') }[z.type];   // lien hop:// : « Monde virtuel », pas « Lien web »
      const priv = zoneEditor && z.private ? tr('core.private') : '';
      const clickable = z.type !== 'spawn' && z.type !== 'cast' && (z.type !== 'audio' || (z.ambient === true && cfg.zoneMarker !== 'range' && cfg.zoneMarker !== 'none')) && z.trigger !== 'enter';   // 1.16.44 : un son d'ambiance se coupe d'un clic sur son rond ; radio et musique : ni clic ni invite, elle joue toute seule a portee
      let main = null;
      if (link) {
        // zone liée à un élément : l'élément est la zone (cliquable, E à moins de radius m). Aucun objet ajouté dans la page exportée.
        for (const m of link.meshes) if (!meshZone.has(m)) meshZone.set(m, z);
        zoneAll.push(...link.meshes); if (clickable) zoneHit.push(...link.meshes);
        const hasCone = coneFor(g, z, link.box);
        if (!zoneEditor && !z.showName && !hasCone) continue;
        if (zoneEditor) g.add(outlineOf(link.box));
        if (zoneEditor || z.showName) { const lab = makeLabel(zoneEditor ? (z.label || kind) + ' ⇢ ' + z.mesh + priv : (zlabel(z) || z.id)); lab.position.set((link.box.min.x + link.box.max.x) / 2, link.box.max.y + 0.9, (link.box.min.z + link.box.max.z) / 2); g.add(lab); if (!zoneEditor) zoneLabs.push(lab); }
        zoneGroup.add(g);
        continue;
      }
      if (z.type === 'spawn') {
        if (!zoneEditor) {
          // page exportée : les arrivées ne sont jamais dessinées, sauf avec --show-spawns (cfg.showSpawns) : petit marqueur discret au sol
          if (!cfg.showSpawns) continue;
          const sm = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: MARK_OP, side: THREE.DoubleSide, depthWrite: false, fog: false });
          const sd = new THREE.Mesh(new THREE.CircleGeometry(0.15, 24), sm); sd.rotation.x = -Math.PI / 2; sd.position.y = 0.04; sd.userData.marker = 'spawn'; g.add(sd);
          const sr = new THREE.Mesh(new THREE.RingGeometry(0.15, 0.2, 24), sm.clone()); sr.material.color.set(0xffffff); sr.rotation.x = -Math.PI / 2; sr.position.y = 0.045; sr.userData.marker = 'spawn'; g.add(sr);
          coneFor(g, z);
          zoneGroup.add(g);
          continue;
        }
        const cone = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.9, 12), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, depthTest: false, fog: false }));
        cone.rotation.x = -Math.PI / 2; cone.position.y = 0.6; g.add(cone); main = cone;
        const l = makeLabel(tr('core.spawn.label', z.id)); l.position.y = 1.7; g.add(l);
      } else if (zoneEditor) {
        // éditeur : le cylindre (portée de la zone) reste toujours visible, pour repérer et positionner ; le panneau s'y ajoute
        if (z.shape === 'board') {
          const sub = kind + (clickable ? tr('core.clickable') : '') + priv;
          const plane = new THREE.Mesh(new THREE.PlaneGeometry(z.w, z.h), new THREE.MeshBasicMaterial({ map: boardTex(zlabel(z) || kind, sub, z.w, z.h), fog: false }));
          plane.position.y = 0.9 + z.h / 2; g.add(plane); main = plane; backOf(plane);
          const post = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.92, 0.1), new THREE.MeshStandardMaterial({ color: 0x333333 })); post.position.y = 0.46; g.add(post);
        }
        const rad = z.shape === 'board' ? Math.max(z.radius, 2) : z.radius;
        const cyl = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad, 2.4, 48, 1, true), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.16, side: THREE.DoubleSide, depthWrite: false, fog: false }));
        cyl.position.y = 1.2; g.add(cyl); if (!main) main = cyl; else { cyl.userData.zone = z; zoneAll.push(cyl); }
        const r1 = new THREE.Mesh(new THREE.RingGeometry(Math.max(0.05, rad - 0.16), rad, 64), new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide, fog: false }));
        r1.rotation.x = -Math.PI / 2; r1.position.y = 0.05; g.add(r1);
        const r2 = new THREE.Mesh(new THREE.RingGeometry(Math.max(0.02, rad - 0.3), Math.max(0.04, rad - 0.16), 64), new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, fog: false }));
        r2.rotation.x = -Math.PI / 2; r2.position.y = 0.055; g.add(r2);
        if (z.shape !== 'board') { const lab = makeLabel((zlabel(z) || kind) + priv); lab.position.y = 2.9; g.add(lab); }
      } else if (z.showName && z.shape === 'board') {
        // page exportée, « Toujours afficher le nom » : le panneau
        const plane = new THREE.Mesh(new THREE.PlaneGeometry(z.w, z.h), new THREE.MeshBasicMaterial({ map: boardTex(zlabel(z) || kind, kind + (clickable ? tr('core.clickable') : ''), z.w, z.h), fog: false }));
        plane.position.y = 0.9 + z.h / 2; g.add(plane); main = plane; backOf(plane); zoneLabs.push(plane);
        const post = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.92, 0.1), new THREE.MeshStandardMaterial({ color: 0x333333 })); post.position.y = 0.46; g.add(post); zoneLabs.push(post);
      } else {
        // page exportée, selon cfg.zoneMarker : « dot » (défaut) disque plat 0,4 m + anneau fin ; « range » anneau fin et net au rayon réel de la zone
        // (visible de loin, sans cylindre) ; « none » rien. La zone de visée plus large et invisible reste dans les trois cas.
        const mkind = cfg.zoneMarker === 'range' || cfg.zoneMarker === 'none' ? cfg.zoneMarker : 'dot';
        if (mkind === 'dot') {
          const mat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: MARK_OP, side: THREE.DoubleSide, depthWrite: false, fog: false });
          const disc = new THREE.Mesh(new THREE.CircleGeometry(0.2, 32), mat); disc.rotation.x = -Math.PI / 2; disc.position.y = 0.04; disc.userData.marker = 'disc'; g.add(disc);
          const ring = new THREE.Mesh(new THREE.RingGeometry(0.2, 0.26, 32), mat.clone()); ring.material.color.set(0xffffff); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.045; ring.userData.marker = 'ring'; g.add(ring);
          markerMat.set(z.id, [mat, ring.material]);
        } else if (mkind === 'range') {
          const rad = z.shape === 'board' ? Math.max(z.radius, 2) : z.radius;
          const rb = new THREE.Mesh(new THREE.RingGeometry(Math.max(0.02, rad - 0.1), rad, 96), new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.DoubleSide, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
          rb.rotation.x = -Math.PI / 2; rb.position.y = 0.05; rb.userData.marker = 'range'; rb.userData.radius = rad; g.add(rb);
          const rw = new THREE.Mesh(new THREE.RingGeometry(Math.max(0.01, rad - 0.17), Math.max(0.02, rad - 0.1), 96), new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, fog: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
          rw.rotation.x = -Math.PI / 2; rw.position.y = 0.055; rw.userData.marker = 'range'; g.add(rw);
          const pts = []; for (let i = 0; i < 96; i++) { const a = i / 96 * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * rad, 0.06, Math.sin(a) * rad)); }
          const ln = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0x000000, fog: false })); ln.userData.marker = 'range'; g.add(ln);   // trait d'un pixel : reste visible de très loin
        }
        if (clickable) {
          // v34 : zone de survol et de clic = l'anneau visible avec « range » (rayon réel de la zone) ; avec « dot » un peu plus large qu'avant (0,6 m au moins, 1 m au plus)
          const hr = z.type === 'audio' ? 0.35 : mkind === 'range' ? (z.shape === 'board' ? Math.max(z.radius, 2) : z.radius) : (mkind === 'dot' ? Math.max(0.6, Math.min(z.radius, 1)) : 0.6);
          const hit = new THREE.Mesh(new THREE.CircleGeometry(hr, hr > 1 ? 48 : 16), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); hit.visible = false;
          hit.rotation.x = -Math.PI / 2; hit.position.y = 0.06; hit.userData.rond = z.type === 'audio'; g.add(hit); main = hit;
        }
        if (z.showName) { const lab = makeLabel(zlabel(z) || z.id); lab.position.y = 1.2; g.add(lab); zoneLabs.push(lab); }
      }
      coneFor(g, z);
      if (main) { main.userData.zone = z; zoneAll.push(main); if (clickable) zoneHit.push(main); }
      if (main && main.userData.bk) { const b = main.userData.bk; b.userData.zone = z; zoneAll.push(b); if (clickable) zoneHit.push(b); }   // panneau : le plan arrière réagit comme le plan avant
      zoneGroup.add(g);
    }
    dirty = true;
    sonsVus();   // 1.16.47
  }
  // 1.15.231 : zones posees par la conversion d'un OAR (cle oar : position dans le repere du GLB brut, comme NOM.lights.json) : x, y, z = matrice du modele x oar,
  // recalcules a chaque chargement du modele et a chaque setZones ; une zone deplacee depuis (x, y, z differents de oarAt, la derniere position calculee) perd oar et garde sa place
  function zonesOarPlace() {
    if (!model) return false;
    model.updateMatrixWorld(true);
    const v = new THREE.Vector3(), r3 = n => Math.round(n * 1000) / 1000; let ch = false;
    for (const z of zones) {
      if (!z || !z.oar) continue;
      if (z.oarAt && (z.oarAt[0] !== z.x || z.oarAt[1] !== z.y || z.oarAt[2] !== z.z)) { delete z.oar; delete z.oarAt; continue; }
      v.set(z.oar[0], z.oar[1], z.oar[2]).applyMatrix4(model.matrixWorld);
      const p = [r3(v.x), r3(v.y), r3(v.z)];
      if (p[0] !== z.x || p[1] !== z.y || p[2] !== z.z) ch = true;
      z.x = p[0]; z.y = p[1]; z.z = p[2]; z.oarAt = p;
    }
    return ch;
  }
  const tilesNoRefs = z => tr('core.zone.norefs', z.id, z.mesh);
  let zoneMsgs = [];   // 1.12.35 : messages du dernier setZones (cles ignorees, zones refusees), voir zoneIn
  function setZones(list, opts) {
    zoneEditor = !!(opts && opts.editor);
    const seen = new Set();
    zoneMsgs = [];
    zones = (Array.isArray(list) ? list : []).map(z => { if (!z || zoneLegacy(z) || typeof z !== 'object') return z; const r = zoneIn(z); zoneMsgs.push(...r.msgs); return r.z; })   // 1.12.35 : format unifie lu ici (page, viewer, coquille, zones relues)
      .filter(z => z !== null).map((z, i) => cleanZone(z || {}, i)).map(z => {
      let id = z.id, n = 2; while (seen.has(id)) id = z.id + '-' + (n++);
      seen.add(id); z.id = id; return z;
    }).filter(z => {
      if (TL.on && TL.refsKnown && !TL.refs && z.mesh && z.type !== 'spawn' && !isImportedNode(PICK.node)) { /* 1.15.141 : importe bypass sans-refs */ console.warn(tilesNoRefs(z)); return false; }
      return true;
    });
    for (const m of zoneMsgs) console.warn(tr('core.zmsg.' + m[0], ...m.slice(1)));
    nearZone = null; zoneInside.clear(); castReset(); audioReset();
    ZED.org.clear(); ZED.neuf.clear(); ZED.sup.length = 0; ZED.id = ''; ZED.aim = false;   // 1.17.11
    zonesOarPlace();
    resolveLinks();
    mergeRefresh();
    buildZones();
    return zones.map(z => Object.assign({}, z));
  }
  function zoneSelect(id) {
    selId = id;
    if (selBox) { scene.remove(selBox); selBox.geometry.dispose(); selBox.material.dispose(); selBox = null; }
    const g = zoneGroup.children.find(c => c.userData.zoneId === id);
    const zl = g && zoneLink.get(id);
    if (zl) { selBox = new THREE.Box3Helper(zl.box.clone(), 0x000000); selBox.material.depthTest = false; selBox.material.transparent = true; selBox.material.fog = false; selBox.renderOrder = 999; overTop(selBox); scene.add(selBox); }
    else if (g) { selBox = new THREE.BoxHelper(g, 0x000000); selBox.material.depthTest = false; selBox.material.transparent = true; overTop(selBox); scene.add(selBox); }
    dirty = true;
  }
  const actZones = new WeakMap();
  function actZone(z) {   // 1.12.42 : l'action d'un ecran video (lien, portail, commande) vue comme une zone ordinaire de ce type : la page la traite comme les autres
    let a = actZones.get(z);
    if (!a) { a = Object.assign({}, z, { type: z.act, target: z.atarget }); actZones.set(z, a); }
    return a;
  }
  function fireZone(z, how) {
    if (sonAmb(z)) { sonClick(z); if (hoverZone === z) setHover(null); return; }   // 1.16.44
    if (z.type === 'video') {
      if (z.act && (how === 'enter' || how === 'act')) { z = actZone(z); if (how === 'act') how = 'click'; }   // 1.12.42 : portail et commande en s'approchant (enter), lien par le titre de la barre (act)
      else { videoClick(z.id, lastHitU, !!(lastHitObj && lastHitObj.userData.vbar)); return; }
    }   // 1.12.10 : un clic sur un ecran video = pause / lecture (rien n'est envoye a la presence, aucune action de zone)
    if (walking && P.ws && P.ws.readyState === 1 && P.id && z.type !== 'cast' && z.type !== 'audio') P.ws.send(JSON.stringify({ t: 'zone', id: z.id, type: z.type, label: z.label }));   // 1.11.24 : le clic sur le cone d'une radio ou d'une musique ouvre la fenetre Son : rien a signaler
    if (onZone) onZone(z, how);
  }
  // v35 : distance de survol et de clic des zones en promenade (config zoneInfoDist, 5 à 500 m, défaut 150 depuis la v37) ; les noms affichés (showName) la suivent
  const zoneInfoDist = () => Math.max(5, Math.min(500, Number(cfg.zoneInfoDist) || 150));
  let zoneLabs = [];
  function zoneLabelTick() {
    for (const o of zoneLabs) { let v = !walking || !o.parent || Math.hypot(W.pos.x - (o.parent.position.x + o.position.x), W.pos.z - (o.parent.position.z + o.position.z)) <= zoneInfoDist(); if (o.userData.cone) v = v && coneOn && !vueNette; if (o.visible !== v) { o.visible = v; dirty = true; } }
  }
  let lastHitObj = null, tipObj = null, lastHitU = 0.5;   // lastHitU : abscisse (0 a 1) du point cliqué sur le plan touché
  function zoneFromClick(nx, ny, maxDist, forClick) {
    if (!zoneHit.length) return null;
    camera.updateMatrixWorld(true);
    tpV.set(nx, ny); tpRay.setFromCamera(tpV, camera);
    // v36 : un cône masqué (T) ne répond pas ; le cône d'un portail « enter » seul n'a qu'une infobulle (pas de clic)
    const h = tpRay.intersectObjects(zoneHit, false).find(q => !(q.object.userData.rond && !SON.ronds) && !(zoneOf(q.object) && sonSup(zoneOf(q.object))) && !(q.object.userData.cone && (!q.object.visible || !coneOn || (forClick && q.object.userData.zone.trigger === 'enter'))) && !(q.object.userData.zone && q.object.userData.zone.type === 'video' && !(q.object.userData.back ? q.object.parent : q.object).visible));
    lastHitObj = null;
    if (!h || (maxDist && h.distance > maxDist)) return null;
    lastHitObj = h.object; lastHitU = h.uv ? h.uv.x : 0.5;
    const z = zoneOf(h.object), link = z && zoneLink.get(z.id);
    if (model) {
      // un élément traversable (walkIgnore) ne bloque pas le clic, ni les autres morceaux de l'élément visé
      const tokens = parseIgnore(cfg.walkIgnore);
      for (const m of tpRay.intersectObjects(rayModels(), true)) {
        if (m.distance >= h.distance - 0.05) break;
        if (isIgnoredMesh(m.object, tokens) || (link && link.meshes.includes(m.object))) continue;
        return null;
      }
    }
    return z;
  }
  function setHover(z, cx, cy) {
    vidHover = z && z.type === 'video' ? z.id : null;   // 1.12.13 : la barre de pistes d'un ecran video apparait au survol
    if (z && cx !== undefined) tipShow(z, cx, cy);
    if (z === hoverZone) return;
    if (hoverZone) for (const m of markerMat.get(hoverZone.id) || []) m.opacity = MARK_OP;
    if (!z) tipShow(null);
    hoverZone = z;
    if (z) { const mm = markerMat.get(z.id); if (mm) for (const m of mm) m.opacity = 0.8; }
    const link = z && zoneLink.get(z.id);
    hoverG.visible = !!link;
    if (link) { hoverG.clear(); hoverG.add(outlineOf(link.box)); }
    dom.style.cursor = z ? 'pointer' : '';
    dirty = true;
  }
  dom.addEventListener('pointermove', e => {
    if (linkLock || zoneEditor || ZED.on || !onZone || !zoneHit.length || e.buttons || document.pointerLockElement === dom) { if (hoverZone) setHover(null); return; }
    const now = performance.now(); if (now - hoverT < 50) return; hoverT = now;
    const r = dom.getBoundingClientRect();
    const zh = zoneFromClick((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1, walking ? zoneInfoDist() : 0);
    tipObj = zh && lastHitObj && lastHitObj.userData.cone ? lastHitObj : null;
    setHover(zh, e.clientX, e.clientY);
  });
  dom.addEventListener('pointerleave', () => setHover(null));
  // 1.15.272 : main au survol d'une porte
  let doorHoverT = 0, doorHover = false;
  dom.addEventListener('pointermove', e => {
    if (!clicNb() || e.pointerType === 'touch') return;
    const now = performance.now(); if (now - doorHoverT < 120) return; doorHoverT = now;
    const p = doorNdc(e), h = !e.buttons && !hoverZone && document.pointerLockElement !== dom && !!clicAt(p[0], p[1]);
    if (h !== doorHover && !hoverZone) { doorHover = h; dom.style.cursor = h ? 'pointer' : ''; }
  });
  function zonePickAt(cx, cy) {
    if (!zoneAll.length) return null;
    const r = dom.getBoundingClientRect();
    camera.updateMatrixWorld(true);
    tpV.set((cx - r.left) / r.width * 2 - 1, -((cy - r.top) / r.height) * 2 + 1); tpRay.setFromCamera(tpV, camera);
    const h = tpRay.intersectObjects(zoneAll, false)[0];
    return h ? zoneOf(h.object) : null;
  }
  // ---- 1.17.11 : mode « Zones » (createur, en promenade) : une etiquette par zone, un clic la choisit, le pave et les touches la deplacent. Rien n'est reconstruit pendant le deplacement (setZones
  // relancerait les sons et les videos) : seul ce que la zone montre bouge. Pour soi seul jusqu'a l'enregistrement de NOM.zones.json. org : place d'origine des zones touchees ; aim : point vise d'un projecteur
  const ZED = { on: false, id: '', aim: false, fin: false, neuf: new Set(), sup: [], org: new Map(), h: new Map(), g: new THREE.Group(), ray: new THREE.Raycaster(), t: 0 }, ZED_LOIN = 60, ZED_MAX = 40, zedV = new THREE.Vector3();
  scene.add(ZED.g); ZED.ray.layers.enable(1);
  const zedR = v => Math.round(v * 1000) / 1000, zedZ = () => (ZED.id && zones.find(z => z.id === ZED.id)) || null;
  const zedKeys = () => ZED.on && !!ZED.id && !CARRY.node && !DRIVE.on && !W.seat && W.view !== 'free';
  const zedPlan = z => z.type === 'image' || z.type === 'video' || !!z.pic || (z.shape === 'board' && !z.mdl);   // ce qui a une face : tableau, ecran, panneau
  const zedTurns = z => !zoneLink.has(z.id) && (zedPlan(z) || z.type === 'spawn' || !!z.mdl);
  const zedAvec = z => sonAmb(z) ? zones.filter(q => q === z || (sonAmb(q) && q.x === z.x && q.y === z.y && q.z === z.z)) : [z];   // sons de jour et de nuit au meme endroit : ensemble
  const zedDit = () => window.dispatchEvent(new CustomEvent('glb2html-zones'));
  function zedChange(z) {
    const o = ZED.org.get(z.id); if (!o || ZED.neuf.has(z.id)) return null;
    const c = { o, pos: o.x !== z.x || o.y !== z.y || o.z !== z.z, yaw: o.yaw !== z.yaw, aim: JSON.stringify(o.laim) !== JSON.stringify(z.laim), set: JSON.stringify(zedCles(o)) !== JSON.stringify(zedCles(z)) };
    return c.pos || c.yaw || c.aim || c.set ? c : null;
  }
  function zedCles(z) { const r = zoneOut(z); for (const k of ['id', 'x', 'y', 'z', 'yaw', 'aim', 'oar', 'removed']) delete r[k]; return r; }   // 1.17.12 : les reglages d'une zone, dans les mots du fichier, sans sa place
  const zedModifs = () => zones.map(z => ({ z, c: zedChange(z) })).filter(e => e.c).map(e => Object.assign({ z: e.z }, e.c));
  const zedNb = () => zedModifs().length + sonsModif().filter(z => !zedChange(z) && !ZED.neuf.has(z.id)).length + ZED.neuf.size + ZED.sup.length;
  const zedGarde = z => { if (!ZED.org.has(z.id)) ZED.org.set(z.id, Object.assign({}, z)); if (sonEff(z)) sonRef(z); };   // sonRef : la cle d'un son vient de sa place d'origine : la garder pour les autres visiteurs
  function zedShow(z) {   // ce que la zone montre suit ses nouvelles valeurs
    const g = zoneGroup.children.find(c => c.userData.zoneId === z.id), e = mdlState.get(z.id);
    if (g && !zoneLink.has(z.id)) { g.position.set(z.x, z.y, z.z); if (z.type !== 'light' && !e) g.rotation.y = z.yaw; }
    if (e) e.hold.rotation.set(z.pitch || 0, z.yaw || 0, z.roll || 0, 'YXZ');
    if (z.type === 'light') {
      const b = lightBodies.find(q => q.userData.lightZone === z), a = lightAimAt(z, lightNowMs()); lightLast = 0;
      if (b && zedV.set(a[0] - z.x, a[1] - z.y, a[2] - z.z).lengthSq() > 1e-8) b.quaternion.setFromUnitVectors(AIM_DOWN, zedV.normalize());
    }
    dirty = true; ZED.t = 0;
  }
  function zedPose(z) {   // zone lachee : un modele solide l'est a sa nouvelle place
    const e = mdlState.get(z.id); if (!e || !e.grid) return;
    const i = solidGrids.indexOf(e.grid); if (i >= 0) solidGrids.splice(i, 1);
    e.hold.updateWorldMatrix(true, true); e.grid = buildCollisionGrid(e.hold, 3, parseIgnore(cfg.walkIgnore)); solidGrids.push(e.grid);
  }
  function zedSel(id) {
    const a = zedZ(); if (a && zedChange(a)) zedPose(a);
    ZED.id = ZED.on && zones.some(z => z.id === id) ? id : ''; ZED.aim = false; ZED.t = 0; W.keys.clear(); dirty = true; zedDit(); return !!ZED.id;
  }
  // f avant, s droite, u haut (metres d), dans le sens du regard a plat ; un tableau, un ecran ou un panneau suit ses propres axes, les plus proches du regard : il glisse le long de son mur
  function zedStep(f, s, u, d) {
    const z = zedZ(); if (!z || !walking || zoneLink.has(z.id)) return false;
    camera.getWorldDirection(zedV); zedV.y = 0; if (zedV.lengthSq() < 1e-8) zedV.set(-Math.sin(W.yaw), 0, -Math.cos(W.yaw)); zedV.normalize();
    if (zedPlan(z)) { const a = z.yaw + Math.round((Math.atan2(zedV.x, zedV.z) - z.yaw) / (Math.PI / 2)) * Math.PI / 2; zedV.set(Math.sin(a), 0, Math.cos(a)); }
    const dx = (zedV.x * f - zedV.z * s) * d, dy = u * d, dz = (zedV.z * f + zedV.x * s) * d;
    if (ZED.aim && z.type === 'light') { zedGarde(z); const a = z.laim || [z.x, z.y - 1, z.z]; z.laim = [zedR(a[0] + dx), zedR(a[1] + dy), zedR(a[2] + dz)]; zedShow(z); }
    else for (const q of zedAvec(z)) { zedGarde(q); q.x = zedR(q.x + dx); q.y = zedR(q.y + dy); q.z = zedR(q.z + dz); delete q.oar; delete q.oarAt; zedShow(q); }
    zedDit(); return true;
  }
  function zedTurn(a) {
    const z = zedZ(); if (!z || !zedTurns(z)) return false;
    zedGarde(z); const y = z.yaw + a; z.yaw = Math.round(Math.atan2(Math.sin(y), Math.cos(y)) * 10000) / 10000 || 0; zedShow(z); zedDit(); return true;
  }
  function zedReset() {
    const z = zedZ(); if (!z) return false;
    for (const q of zedAvec(z)) { const o = ZED.org.get(q.id), c = zedChange(q); if (!o) continue; ZED.org.delete(q.id); if (c && c.set) zedMet(q, o); else { for (const k of Object.keys(q)) if (!(k in o)) delete q[k]; Object.assign(q, o); zedShow(q); zedPose(q); } }
    zedDit(); return true;
  }
  // ---- 1.17.12 : regler, ajouter, copier, supprimer
  function zedMet(z, n) {   // la zone garde son identite (les liens vers elle restent bons) et prend les valeurs de n ; elle seule est redessinee
    const t = z.type; for (const k of Object.keys(z)) delete z[k]; Object.assign(z, n); resolveLinks(); buildZones([z]);
    if (t === 'cast' || z.type === 'cast') castReset(); if (t === 'audio' || z.type === 'audio') audioReset(); ZED.t = 0;
  }
  const zedInterne = f => { const q = zoneIn(f).z; return q ? cleanZone(q, 0) : null; };
  const zedLibre = b => { const s = new Set([...zones.map(z => z.id), ...ZED.sup.map(e => e.z.id)]); let n = 1; while (s.has(b + '-' + n)) n++; return b + '-' + n; };
  // champs de la fiche : [cle du fichier, genre, min, max] ; d'apres ce que la zone montre et ce qu'elle fait
  function zedFiche() {
    const z = zedZ(); if (!z) return null; const f = zoneOut(z), t = z.type, a = t === 'video' ? z.act : t, L = [['label', 'text']], son = t === 'audio' || t === 'cast';
    if (t === 'image' || z.pic) L.push(['image', 'text'], ['w', 'num', 0.1, 100], ['h', 'num', 0, 100]);
    if (t === 'video') L.push(['video', 'text'], ['w', 'num', 0.1, 100], ['h', 'num', 0, 100], ['sound', 'bool']);
    if (z.mdl !== undefined) L.push(['model', 'text'], ['scale', 'num', 0.01, 100], ['pitch', 'deg', -180, 180], ['roll', 'deg', -180, 180], ['solid', 'bool']);
    if (t === 'light') L.push(['color', 'color'], ['intensity', 'num', 0.05, 20], ['range', 'num', 1, 200], ['angle', 'num', 5, 89], ['group', 'text']);
    if (t === 'audio') L.push(['music', 'text'], ['ambient', 'bool']);
    if (t === 'cast' && (z.streams || []).length < 2) L.push(['radio', 'text']);
    if (t === 'url' || t === 'image' || a === 'url') L.push(['link', 'text']); if (t === 'url' || (t === 'image' && z.link)) L.push(['frame', 'bool']);
    if (a === 'portal') L.push(['portal', 'text'], ['spawn', 'text']); if (a === 'ha') L.push(['ha', 'text']);
    if (t === 'url' || t === 'portal' || (t === 'image' && z.link)) L.push(['trigger', 'sel']);
    if (t !== 'spawn' && t !== 'model' && t !== 'light' && (t !== 'image' || z.link)) L.push(['radius', 'num', 0.5, son || t === 'video' ? 200 : 50]);
    if ((t === 'url' || t === 'portal' || t === 'ha' || son) && !z.pic) L.push(['cone', 'bool'], ['showName', 'bool']);
    const DEF = { w: z.w, h: z.h, scale: 1, pitch: 0, roll: 0, color: '#ffffff', intensity: 1, range: 20, angle: 35, trigger: 'click', radius: z.radius };
    return { id: z.id, type: t, label: L.map(([k, g, lo, hi]) => { let v = k === 'label' ? zlabel(z) : k === 'radio' ? ((z.streams || [])[0] || ['', ''])[1] : f[k] === undefined ? DEF[k] : f[k]; if (g === 'deg') v = Math.round((v || 0) * 1800 / Math.PI) / 10; if (g === 'bool') v = v === true; return { k, g, v: v === undefined ? '' : v, lo, hi }; }),
      flux: t === 'cast' ? (z.streams || []).length : 0, manque: imgGone.has(z.id) || (mdlState.get(z.id) || {}).st === 'failed' };
  }
  function zedRegle(k, v) {
    const z = zedZ(), F = zedFiche(), c = F && F.label.find(q => q.k === k); if (!c) return false; const f = zoneOut(z), OBL = { image: 'image', video: 'video', url: 'link', cast: 'radio', audio: 'music', portal: 'portal', ha: 'ha', model: 'model' };
    if (c.g === 'num' || c.g === 'deg') { v = Number(v); if (!Number.isFinite(v)) return false; v = Math.min(c.hi, Math.max(c.lo, v)); if (c.g === 'deg') v = v * Math.PI / 180; } else if (c.g === 'bool') v = !!v; else v = String(v).trim();
    if (k === 'label') { if (z.labs) f.labels = Object.assign({}, z.labs, { [LANG in z.labs || ['fr', 'en'].includes(LANG) ? LANG : 'en']: v }); else f.label = v; }
    else if (k === 'radio') { const s = (z.streams || [])[0]; f.radio = [s ? [s[0], v].concat(s.slice(2)) : ['', v]]; if (!v) f.radio = ''; }
    else if (v === '' && OBL[z.type] !== k && !(z.pic && k === 'image') && !(z.mdl && k === 'model')) delete f[k];
    else f[k] = v;
    const n = zedInterne(f); if (!n) return false; n.id = z.id; if (z.oarAt && n.oar) n.oarAt = z.oarAt; if (z.removed) n.removed = true;
    if (JSON.stringify(zoneOut(n)) === JSON.stringify(zoneOut(z))) return false;
    zedGarde(z); zedMet(z, n); zedDit(); return true;
  }
  const ZED_GENRES = ['portal', 'link', 'image', 'video', 'model', 'music', 'radio', 'light', 'arrival'];
  function zedAjoute(g) {   // devant l'avatar ; un tableau ou un ecran se plaque sur le mur vise, s'il y en a un a moins de 10 m
    if (!ZED.on || !ZED_GENRES.includes(g)) return false;
    camera.updateMatrixWorld(true); const d = camera.getWorldDirection(new THREE.Vector3()); d.y = 0; if (d.lengthSq() < 1e-8) d.set(-Math.sin(W.yaw), 0, -Math.cos(W.yaw)); d.normalize();
    const p = [W.pos.x + d.x * 3, W.pos.y, W.pos.z + d.z * 3], f = { id: g === 'arrival' && !zones.some(z => z.id === 'default') ? 'default' : zedLibre(g) }; let yaw = 0;
    if (g === 'image' || g === 'video') {
      p[1] += 1.6; yaw = Math.atan2(-d.x, -d.z); f.w = g === 'image' ? 1.2 : 2.4;
      if (model) { ZED.ray.setFromCamera(new THREE.Vector2(0, 0), camera); const tk = parseIgnore(cfg.walkIgnore), h = ZED.ray.intersectObjects(rayModels(), true).find(m => m.object.isMesh && m.object.visible && m.face && !isIgnoredMesh(m.object, tk));
        if (h && h.distance < 10) { const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (n.dot(ZED.ray.ray.direction) > 0) n.negate(); if (Math.abs(n.y) < 0.3) { p[0] = h.point.x + n.x * 0.02; p[1] = h.point.y; p[2] = h.point.z + n.z * 0.02; yaw = Math.atan2(n.x, n.z); } } }
    }
    if (g === 'arrival') yaw = Math.atan2(-d.x, -d.z); if (g === 'light') { f.aim = p.map(zedR); p[1] += 4; }
    [f.x, f.y, f.z] = p.map(zedR); f.yaw = Math.round(yaw * 10000) / 10000; f[g] = g === 'arrival' || g === 'light' ? true : '';
    if (g === 'portal') f.trigger = 'both'; if (g === 'portal' || g === 'link' || g === 'radio' || g === 'music') f.cone = true;
    return zedNeuve(zedInterne(f));
  }
  function zedNeuve(z) { if (!z) return false; zones.push(z); ZED.neuf.add(z.id); buildZones([z]); if (z.type === 'light') lightsBuild(); return zedSel(z.id); }
  function zedCopie() {   // a cote, sur la droite du regard ; un tableau : a cote, sur son mur ; le point vise d'un projecteur suit
    const z = zedZ(); if (!z || zoneLink.has(z.id)) return false; const n = cleanZone(JSON.parse(JSON.stringify(z)), 0), b = z.id.replace(/-\d+$/, '') || 'zone';
    n.id = zedLibre(b); delete n.oar; delete n.oarAt; const l = zedPlan(z) ? z.w + 0.3 : 1; if (!zedNeuve(n)) return false; const a = [n.x, n.y, n.z]; zedStep(0, 1, 0, l); ZED.org.delete(n.id);
    const d = [n.x - a[0], 0, n.z - a[2]], dec = p => [zedR(p[0] + d[0]), p[1], zedR(p[2] + d[2])]; if (n.laim) n.laim = dec(n.laim); if (n.lswp) n.lswp = n.lswp.map(dec); if (n.type === 'light') { buildZones([n]); } ZED.t = 0; zedDit(); return true;
  }
  function zedSuppr() {
    const z = zedZ(); if (!z) return false; const i = zones.indexOf(z); zones.splice(i, 1); zoneOte([z]); zoneLink.delete(z.id); zoneInside.delete(z.id); if (z.type === 'cast') castReset(); if (z.type === 'audio') audioReset();
    if (ZED.neuf.delete(z.id)) ZED.org.delete(z.id); else ZED.sup.push({ z, i }); ZED.id = ''; if (z.type === 'light') lightsBuild(); ZED.t = 0; zedDit(); return true;
  }
  function zedRend() {   // la derniere zone supprimee revient, telle qu'elle etait au moment de la suppression
    const e = ZED.sup.pop(); if (!e) return false; zones.splice(Math.min(e.i, zones.length), 0, e.z); resolveLinks(); buildZones([e.z]); if (e.z.type === 'light') lightsBuild(); return zedSel(e.z.id);
  }
  const zedNom = z => String(zlabel(z) || z.id).slice(0, 40);
  function zedLabel(txt, sel) {   // la zone choisie : etiquette noire a texte blanc
    const cv = document.createElement('canvas'), g = cv.getContext('2d'), ft = 'bold 30px sans-serif'; g.font = ft; cv.width = Math.min(512, Math.ceil(g.measureText(txt).width) + 28); cv.height = 52;
    g.fillStyle = sel ? '#000' : '#fff'; g.fillRect(0, 0, cv.width, 52); g.strokeStyle = sel ? '#fff' : '#000'; g.lineWidth = 3; g.strokeRect(1.5, 1.5, cv.width - 3, 49);
    g.fillStyle = sel ? '#fff' : '#000'; g.font = ft; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, cv.width / 2, 28, cv.width - 16);
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, fog: false, depthTest: false })); sp.userData.k = cv.width / 52; return overTop(sp);
  }
  const zedOte = id => { const h = ZED.h.get(id); if (!h) return; ZED.g.remove(h); ZED.h.delete(id); h.traverse(o => { if (o.geometry && !o.isSprite) o.geometry.dispose(); if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); } }); dirty = true; };
  const zedLieu = z => { const l = zoneLink.get(z.id); return l ? l.box.getCenter(new THREE.Vector3()) : new THREE.Vector3(z.x, z.y, z.z); };
  function zedListe() {   // zones a montrer : pas celles d'une tuile absente ni les sons effaces ; des sons au meme endroit : une seule etiquette, celle de la zone choisie d'abord
    const vus = new Set(), L = zones.filter(z => !zoneOff(z) && !sonSup(z)); if (ZED.id) L.sort((a, b) => (b.id === ZED.id) - (a.id === ZED.id));
    return L.filter(z => { if (!sonAmb(z)) return true; const k = z.x + ',' + z.y + ',' + z.z; return !vus.has(k) && !!vus.add(k); });
  }
  function zedTick() {
    const now = performance.now(); if (now - ZED.t < 100) return; ZED.t = now;
    const L = zedListe().map(z => ({ z, p: zedLieu(z) })), garde = new Set(); for (const e of L) e.d = e.p.distanceTo(camera.position);
    L.sort((a, b) => a.d - b.d);
    for (const e of L.filter((q, i) => q.z.id === ZED.id || (i < ZED_MAX && q.d <= ZED_LOIN))) {
      const z = e.z, sel = z.id === ZED.id, sig = JSON.stringify([zedNom(z), sel, !!zedChange(z) || ZED.neuf.has(z.id), z.type, !!z.lswp]); garde.add(z.id); let h = ZED.h.get(z.id);
      if (!h || h.userData.sig !== sig) {
        zedOte(z.id); h = new THREE.Group(); h.userData.sig = sig; const mat = () => new THREE.MeshBasicMaterial({ color: sel ? 0xffffff : 0x000000, fog: false, depthTest: false });
        h.add(zedLabel(zedNom(z) + (zedChange(z) || ZED.neuf.has(z.id) ? ' *' : ''), sel)); h.add(overTop(new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), mat())));
        if (z.type === 'spawn') { const c = new THREE.ConeGeometry(0.16, 0.7, 12); c.rotateX(-Math.PI / 2); c.translate(0, 0.9, 0); const m = overTop(new THREE.Mesh(c, mat())); m.userData.fl = true; h.add(m); }   // arrivee : la fleche montre le sens du regard
        if (z.type === 'light' && sel && !z.lswp) { const m = overTop(new THREE.Mesh(new THREE.OctahedronGeometry(0.18), mat())), l = overTop(new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]), new THREE.LineBasicMaterial({ color: 0xffffff, fog: false, depthTest: false }))); m.userData.aim = l.userData.aim = true; h.add(m, l); }
        h.traverse(o => { o.userData.zed = z.id; }); ZED.h.set(z.id, h); ZED.g.add(h);
      }
      h.position.copy(e.p); const sp = h.children[0], k = Math.max(0.2, Math.min(3, e.d * 0.045));
      sp.scale.set(k * sp.userData.k, k, 1); sp.position.y = (zoneLink.has(z.id) ? 0 : zedPlan(z) && z.shape !== 'board' ? (imgH.get(z.id) || z.h || z.w * 0.6) / 2 : z.type === 'spawn' ? 1.4 : z.type === 'light' ? 0.15 : 0.9) + k * 0.8;
      for (const o of h.children) if (o.userData.fl) o.rotation.y = z.yaw; else if (o.userData.aim) { const a = lightAimAt(z, 0), v = [a[0] - z.x, a[1] - z.y, a[2] - z.z]; if (o.isLine) { o.geometry.attributes.position.setXYZ(1, v[0], v[1], v[2]); o.geometry.attributes.position.needsUpdate = true; o.frustumCulled = false; } else o.position.set(v[0], v[1], v[2]); }
    }
    for (const id of [...ZED.h.keys()]) if (!garde.has(id)) zedOte(id);
    dirty = true;
  }
  function zedPick(nx, ny) {   // une etiquette d'abord ; sinon ce que la zone montre (tableau, modele, repere), s'il n'est pas derriere un mur
    camera.updateMatrixWorld(true); ZED.ray.setFromCamera(new THREE.Vector2(nx, ny), camera);
    const h = ZED.ray.intersectObjects(ZED.g.children, true)[0]; if (h) return h.object.userData.zed;
    const q = ZED.ray.intersectObjects(zoneGroup.children.filter(c => c.visible), true).find(x => x.distance <= ZED_LOIN); if (!q) return '';
    if (model) { const tk = parseIgnore(cfg.walkIgnore); for (const m of ZED.ray.intersectObjects(rayModels(), true)) { if (m.distance >= q.distance - 0.05) break; if (m.object.visible && !isIgnoredMesh(m.object, tk)) return ''; } }
    let o = q.object; while (o && !(o.userData && o.userData.zoneId)) o = o.parent; return o ? o.userData.zoneId : '';
  }
  function zedMode(v) {
    v = !!v && walking && !DRIVE.on && isCreator162(); if (v === ZED.on) return v;
    if (v) { if (CARRY.node) carryToggle(); setHover(null); ZED.on = true; ZED.t = 0; }
    else {
      ZED.on = false; zedSel(''); for (const id of [...ZED.h.keys()]) zedOte(id);
      zoneInside.clear(); if (walking) for (const z of zones) if (zoneEntrant(z) && z.trigger !== 'click' && !zoneOff(z) && zoneDist(z).d <= actR(z)) zoneInside.add(z.id);   // un portail pose sur l'avatar ne part pas tout seul
    }
    dirty = true; zedDit(); return v;
  }
  function zedInfo() { const z = zedZ(); return { n: zones.length, id: ZED.id, name: z ? zedNom(z) : '', type: z ? z.type : '', turn: !!z && zedTurns(z), link: !!z && zoneLink.has(z.id), light: !!z && z.type === 'light' && !z.lswp, moved: !!z && zedAvec(z).some(zedChange), neuf: !!z && ZED.neuf.has(z.id), sup: ZED.sup.length ? zedNom(ZED.sup[ZED.sup.length - 1].z) : '', modif: zedNb(), labels: [...ZED.h.keys()] }; }
  function zedSaved() { ZED.org.clear(); ZED.neuf.clear(); ZED.sup.length = 0; if (cfg.zonesNew && !cfg.zonesFile) cfg.zonesFile = cfg.zonesNew; for (const z of sonsModif()) if (sonSup(z)) z.removed = true; else delete z.removed; ZED.t = 0; zedDit(); }   // le fichier dit maintenant la meme chose que la page
  // distance horizontale du marcheur à la zone (ou à son élément s'il est lié) et écart vertical (0 = à hauteur de l'élément)
  function zoneDist(z) {
    const l = zoneLink.get(z.id);
    if (!l) return { d: Math.hypot(W.pos.x - z.x, W.pos.z - z.z), dy: W.pos.y - z.y };
    const b = l.box, p = W.pos;
    return { d: Math.hypot(Math.max(b.min.x - p.x, 0, p.x - b.max.x), Math.max(b.min.z - p.z, 0, p.z - b.max.z)), dy: p.y < b.min.y ? p.y - b.min.y : (p.y > b.max.y ? p.y - b.max.y : 0) };
  }
  // 1.12.11 : distance d'une source sonore (radio, musique) : en promenade celle du visiteur (zoneDist) ; hors promenade (vue d'ensemble) celle de la camera, en 3D, comme les ecrans video
  function mediaDist(z) {
    if (walking) return zoneDist(z);
    const l = zoneLink.get(z.id), p = camera.position;
    if (!l) return { d: Math.hypot(p.x - z.x, p.y - z.y, p.z - z.z), dy: 0 };
    const b = l.box;
    return { d: Math.hypot(Math.max(b.min.x - p.x, 0, p.x - b.max.x), Math.max(b.min.y - p.y, 0, p.y - b.max.y), Math.max(b.min.z - p.z, 0, p.z - b.max.z)), dy: 0 };
  }
  let mediaLast = 0;
  function mediaTick(now) { if (walking || zoneEditor || (!zones.length && !FX.n) || now - mediaLast < 100) return; mediaLast = now; camera.updateMatrixWorld(); zoneTick(); }   // hors promenade : seules la radio et la musique des zones sont suivies (pas d'invite, pas d'entree)
  function zoneTick() {
    if (ZED.on) zedTick();
    if (!zones.length && !FX.n) return;
    const amb = [];   // 1.15.234
    if (FX.n) { fxZones(); fxSons(amb); }   // 1.16.41
    let best = null, bd = 1e9, cast = null, cd = 1e9, aud = null, ad = 1e9, audLv = 2, castF = null, cdF = 1e9, audF = null, adF = 1e9;   // castF / audF : zone la plus proche hors de portee (jusqu'a 2 fois la portee)
    for (const z of zones) {
      if (sonSup(z)) continue;   // 1.16.47
      if (z.type === 'audio') {   // 1.11.4 : musique : comme la radio, la plus proche dont on est a portee
        if (z.when && (z.when === 'night') !== nightOn()) continue;   // 1.15.229 : zone de jour la nuit, ou de nuit le jour : comme absente (deux zones au meme endroit, une seule joue)
        const { d, dy } = mediaDist(z);
        if (z.ambient && (sonFeu(z) || sonCoupe(z))) continue;   // 1.16.41 : feu eteint : son bruit aussi ; 1.16.44 : son coupe d'un clic
        if (z.ambient) { if (d <= z.radius && dy > -4 && dy < 8) amb.push({ z, d, g: Math.max(0.05, 1 - d / z.radius) }); continue; }   // 1.15.234 : ambiance, a part
        const lv = z.live && SY.map.has(syKey(z.id, 'live')) ? 0 : 1;   // 1.14.14 : un live en cours dans la zone passe devant les autres zones audio a portee
        if (d <= z.radius && dy > -4 && dy < 8) { if (lv < audLv || (lv === audLv && d < ad)) { aud = z; ad = d; audLv = lv; } } else if (d <= 2 * z.radius && dy > -4 && dy < 8 && d < adF) { audF = z; adF = d; }
        continue;
      }
      if (z.type === 'cast') {   // radio : la plus proche dont on est a portee (en x et z ; de 4 m sous la zone a 8 m au-dessus)
        const { d, dy } = mediaDist(z);
        if (d <= z.radius && dy > -4 && dy < 8) { if (d < cd) { cast = z; cd = d; } } else if (d <= 2 * z.radius && dy > -4 && dy < 8 && d < cdF) { castF = z; cdF = d; }
        continue;
      }
      if (!walking || ZED.on) continue;   // hors promenade : ni invite, ni entree dans une zone ; 1.17.11 : ni pendant qu'on deplace les zones
      if (z.type === 'spawn' || (z.type === 'video' && !vidEnter(z)) || z.type === 'model' || z.type === 'light' || zoneOff(z) || (z.type === 'image' && !z.link) || ((z.type === 'image' || z.pic) && imgGone.has(z.id))) continue;   // un tableau sans lien n'est pas une zone proche (pas d'invite « clic ou E »)
      const { d, dy } = zoneDist(z);
      if (zoneEntrant(z) && z.trigger !== 'click') {
        const inside = d <= actR(z) && (z.type === 'image' || z.pic || z.type === 'video' ? boardReach(z, dy) : dy > -1.5 && dy < 3.5), was = zoneInside.has(z.id);   // 1.12.34 : un tableau est accroche plus haut que les pieds : meme tranche de hauteur que l'invite « clic ou E »
        if (inside && !was) { zoneInside.add(z.id); fireZone(z, 'enter'); }
        else if (!inside && was) zoneInside.delete(z.id);
      }
      if (z.trigger !== 'enter') {
        const reach = zoneLink.has(z.id) ? z.radius : (z.shape === 'board' ? Math.max(z.radius, 2) : z.radius) + 1.5;
        if (d <= reach && (z.type === 'image' || z.pic ? boardReach(z, dy) : Math.abs(dy) < 3.5) && d < bd) { best = z; bd = d; }
      }
    }
    if (best !== nearZone) { nearZone = best; if (onNear) onNear(best); }
    const cg = cast ? Math.max(0.05, 1 - cd / cast.radius) : 0;
    const cs = cast || castF, co = !cast && !!castF, cdd = cast ? cd : cdF, cm = cs ? Math.round(cdd) : -1;   // 1.11.17 : la page affiche la distance a la source : rappel aussi quand les metres entiers changent
    if (cs !== castCur || Math.abs(cg - castGain) > 0.01 || cm !== castM || co !== castO) { castCur = cs; castGain = cg; castM = cm; castO = co; if (onCast) onCast(cs, cg, cs ? cdd : 0, co); liveSet(); }
    const ag = aud ? Math.max(0.05, 1 - ad / aud.radius) : 0;
    const as = aud || audF, ao = !aud && !!audF, add = aud ? ad : adF, am = as ? Math.round(add) : -1;
    if (as !== audCur || Math.abs(ag - audGain) > 0.01 || am !== audM || ao !== audO) { audCur = as; audGain = ag; audM = am; audO = ao; if (onAudio) onAudio(as, ag, as ? add : 0, ao); }
    amb.sort((x, y) => x.d - y.d); if (amb.length > AMB_MAX) amb.length = AMB_MAX;
    const asig = amb.map(e => e.z.id + ':' + Math.round(e.g * 50)).join('|');   // rappel quand la liste ou un gain (par pas de 2 %) change
    if (asig !== ambSig) { ambSig = asig; if (onAmbient) onAmbient(amb); }
  }
  // v36 : E déclenche la zone proche (déclenchement « clic » ou « both »), comme avant la v35 ; E ne fait rien d'autre
  window.addEventListener('keydown', e => {
    if (e.code === 'KeyE' && !e.repeat && walking && !typing(e) && !e.ctrlKey && !e.metaKey && !e.altKey && nearZone && onZone) fireZone(nearZone, 'key');
  });
  // ---- 1.15.16 : U prend l'objet vise (au centre de l'ecran, a 6 m au plus de l'avatar), le porte devant l'avatar, pose sur le sol ; U le lache.
  // Unite = le noeud place directement sous l'enveloppe du modele (groupe lie d'OpenSim). Local et temporaire : rien n'est enregistre, les autres visiteurs ne voient rien.
  // En tuiles (1.15.113) : l'objet sort de sa tuile vers TL.moved (tilesAdopt). Les meshes ont matrixAutoUpdate = false : on recompose la matrice du seul noeud, puis le monde de son sous-arbre.
  const CARRY_REACH = 6, CARRY_MAX = 100, carryRay = new THREE.Raycaster(), carryV = new THREE.Vector2(0, 0), carryBox = new THREE.Box3(), carryP = new THREE.Vector3(), carryC = new THREE.Vector3(), carrySz = new THREE.Vector3(), carryW = new THREE.Vector3();
  const carryNodeOf = o => { if (o && o.userData && o.userData.importedRoot) return o.userData.importedRoot; for (let q = o; q; q = q.parent) if (q.userData && q.userData.imported) return q; let n = null; for (let q = o; q && !(q.userData && q.userData.wrapper); q = q.parent) n = q; return n; }; // 1.15.144 : importe = groupe entier // 1.15.160
  const carryName = n => n.userData && n.userData.ownPart && n.parent ? carryName(n.parent) : (n.userData && n.userData.name) || n.name || '?';   // 1.15.179 : retablie (ligne de 1.15.16, perdue en 1.15.172 avec la reecriture de carryNodeOf : ReferenceError a chaque appel)
  let FINE = false; // 1.15.144 : restaure, 1.15.142 l'avait mange
  // 1.15.288 : Element : la partie touchee, en tuiles (extras.ref) comme en un seul GLB (nom du fichier). Avant : l'objet entier en tuiles, et partout pour une partie a une
  // seule matiere (le mesh est alors le noeud lui-meme, et son parent l'objet)
  const isPart = q => !!q.userData && !q.userData.floatText && (TL.on ? typeof q.userData.ref === 'string' : !!q.userData.name || !!q.userData.ownPart);
  function carryNodeFine(o) {
    if (isImportedNode(o)) return importedTop(o);   // 1.15.159 : importe = 1 objet
    const top = carryNodeOf(o); if (!top || !FINE) return top;
    let n = null; for (let q = o; q; q = q.parent) { if (isPart(q)) { n = q; break; } if (q === top) break; }
    if (!n) return top;
    return ownPart(n) || n;
  }
  // 1.15.289 : plusieurs parties a la fois (Element) : Maj + clic ou « Ajouter une partie » ajoute ou retire, « Elargir » prend les voisines qui touchent.
  // GROUP[0] est le meneur : c'est lui que tiennent PICK.node et CARRY.node ; les autres le suivent (CARRY.follow), chacun restant a sa place dans le fichier.
  let GROUP = [], ADD = false, REG = null, QUIET = false;
  const grpOf = n => (GROUP.length > 1 && n === GROUP[0] ? GROUP : [n]);
  const grpName = k => tr('page.pick.part.n', k);
  const under = (a, b) => { for (let q = a.parent; q; q = q.parent) if (q === b) return true; return false; };   // a est range sous b
  function grpClean() { if (GROUP.length) GROUP = GROUP.filter(n => model && (n === model || under(n, model))); }   // parties d'une tuile dechargee
  function grpAdd(n) { if (GROUP.some(q => q === n || under(n, q))) return false; GROUP = GROUP.filter(q => !under(q, n)); GROUP.push(n); return true; }
  function grpToggle(n) { const i = GROUP.indexOf(n); if (i >= 0) GROUP.splice(i, 1); else grpAdd(n); }
  function grpClear() { GROUP = []; ADD = false; selDraw(); }
  // Elargir : les parties du meme objet dont la boite touche (3 cm) celle d'une partie choisie ; les grandes (murs, sol, toit : plus de 3 m, ou plus que la plus
  // grande deja choisie) restent. Objet reparti sur plusieurs tuiles : tous ses morceaux charges sont regardes
  const GROW_MAX = 3, GROW_GAP = 0.03;
  function grpGrow() {
    grpClean(); if (!GROUP.length) return 0;
    const O = mergeOrig(), sz = new THREE.Vector3(), big = b => { b.getSize(sz); return Math.max(sz.x, sz.y, sz.z); }, tops = new Set();
    const have = GROUP.map(n => nodeBox(n, new THREE.Box3(), O)).filter(b => !b.isEmpty()), max = Math.max(GROW_MAX, ...have.map(big));
    for (const n of GROUP) { const t = carryNodeOf(n); if (!t || isImportedNode(t)) continue; tops.add(t); const r = TL.on && t.userData.ref; if (r) for (const c of TL.refIndex.get(r) || []) tops.add(c); }
    const cand = new Set(); for (const t of tops) t.traverse(q => { if (q !== t && !isPart(q)) return; const own = ownPart(q); if (own) cand.add(own); else if (!q.userData.ownPart || q.parent) { let deep = false; q.traverse(c => { if (c !== q && isPart(c)) deep = true; }); if (!deep) cand.add(q); } });
    const O2 = mergeOrig(); let k = 0; const add = [];
    for (const n of cand) {
      if (GROUP.includes(n) || !visibleUp(n) || isTerrainObj(n, carryNodeOf(n))) continue;
      const b = nodeBox(n, new THREE.Box3(), O2); if (b.isEmpty() || big(b) > max) continue;
      b.expandByScalar(GROW_GAP); if (have.some(h => h.intersectsBox(b))) add.push(n);
    }
    for (const n of add) if (grpAdd(n)) k++;
    return k;
  }
  // contour des parties choisies : une boite dans le repere de chaque partie, en tirets noirs sur jaune, visible a travers les murs
  const SEL = { o: null, a: null, b: null };
  function selDraw() {
    if (SEL.o) { scene.remove(SEL.o); SEL.a.geometry.dispose(); SEL.o = null; dirty = true; }
    const L = FINE && walking ? GROUP.filter(n => visibleUp(n)) : []; if (!L.length) return;
    const O = mergeOrig(), pos = [], inv = new THREE.Matrix4(), m = new THREE.Matrix4(), b = new THREE.Box3(), t = new THREE.Box3(), v = new THREE.Vector3();
    for (const n of L) {
      n.updateWorldMatrix(true, true); inv.copy(n.matrixWorld).invert(); b.makeEmpty();
      n.traverseVisible(o => { if (!o.isMesh) return; const g = (O && O.get(o)) || o.geometry; if (!g || !g.attributes.position || !g.attributes.position.count) return; if (!g.boundingBox) g.computeBoundingBox(); b.union(t.copy(g.boundingBox).applyMatrix4(m.multiplyMatrices(inv, o.matrixWorld))); });
      if (b.isEmpty()) continue;
      for (let i = 0; i < 8; i++) for (const k of [1, 2, 4]) if (!(i & k)) for (const j of [i, i | k]) { v.set(j & 1 ? b.max.x : b.min.x, j & 2 ? b.max.y : b.min.y, j & 4 ? b.max.z : b.min.z).applyMatrix4(n.matrixWorld); pos.push(v.x, v.y, v.z); }
    }
    if (!pos.length) return;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    if (!SEL.ma) { SEL.ma = new THREE.LineBasicMaterial({ color: 0xffe000, fog: false }); SEL.mb = new THREE.LineDashedMaterial({ color: 0x000000, fog: false, dashSize: 0.06, gapSize: 0.06 }); }
    SEL.a = new THREE.LineSegments(g, SEL.ma); SEL.b = new THREE.LineSegments(g, SEL.mb); SEL.b.computeLineDistances(); SEL.b.renderOrder = 1;
    SEL.o = new THREE.Group(); SEL.o.name = 'selection'; SEL.o.add(SEL.a, SEL.b); SEL.o.traverse(o => { o.frustumCulled = false; overTop(o); }); scene.add(SEL.o); dirty = true;
  }
  // les autres parties du groupe en main suivent le meneur : meme deplacement, meme rotation, meme changement de taille
  const FOL = { inv: new THREE.Matrix4(), d: new THREE.Matrix4(), m: new THREE.Matrix4() };
  function followBase(n) { n.updateWorldMatrix(true, true); FOL.inv.copy(n.matrixWorld).invert(); for (const f of CARRY.follow) { f.n.updateWorldMatrix(true, true); f.w = f.n.matrixWorld.clone(); } }
  function followSync(n) {
    if (CARRY.follow.length) {
      FOL.d.multiplyMatrices(n.matrixWorld, FOL.inv);
      for (const f of CARRY.follow) { FOL.m.multiplyMatrices(FOL.d, f.w); if (f.n.parent) FOL.m.premultiply(new THREE.Matrix4().copy(f.n.parent.matrixWorld).invert()); FOL.m.decompose(f.n.position, f.n.quaternion, f.n.scale); f.n.updateMatrix(); f.n.updateMatrixWorld(true); }
    }
    if (SEL.o) selDraw();
  }
  function carryVis(v) { if (CARRY.node) CARRY.node.visible = v; for (const f of CARRY.follow) f.n.visible = v; }
  const carryHas = o => { for (let q = o; q; q = q.parent) if (q === CARRY.node || CARRY.follow.some(f => f.n === q)) return true; return false; };
  const followTmp = new THREE.Box3();
  function carryBoxOf(n) { carryBox.setFromObject(n); for (const f of CARRY.follow) carryBox.union(followTmp.setFromObject(f.n)); return carryBox; }
  // plusieurs effets d'un coup : fusion defaite et grilles de collision refaites une seule fois
  function regridBatch(fn) { if (REG) return fn(); REG = new Set(); try { forceMerge(fn); } finally { const l = [...REG]; REG = null; if (l.length) regridRefs(l); } }
  // 1.15.288 : partie principale seule. Les autres parties sont rangees sous son noeud : agir dessus emportait tout l'objet. Sa forme passe dans un noeud a part
  // (userData.ownPart), a la meme place, avec sa reference (celle du noeud + OWN). Fait a la demande : au clic, ou quand un choix deja fait la concerne (ownWake).
  // null : le noeud n'a pas d'autres parties sous lui (il se prend tel quel), pas de forme a lui, ou une forme animee (souple, squelette) qu'on ne separe pas
  function ownPart(n) {
    if (!n || !n.userData || n.userData.ownPart || isImportedNode(n)) return null;
    const had = n.children.find(c => c.userData.ownPart); if (had) return had;
    const deep = c => { let r = false; c.traverse(q => { if (!r && isPart(q)) r = true; }); return r; }, mesh = c => { let r = false; c.traverse(q => { if (q.isMesh) r = true; }); return r; };
    if (!n.children.some(deep) || n.userData.flexi || n.isSkinnedMesh || n.isInstancedMesh) return null;
    const kids = n.children.filter(c => !deep(c) && mesh(c)), self = n.isMesh && n.geometry !== undefined && (MERGE.set.has(n) || n.geometry.attributes.position.count > 0);
    if (!kids.length && !self) return null;
    const own = new THREE.Group(); own.name = n.name + '__own'; own.userData.ownPart = true;
    if (TL.on) { if (typeof n.userData.ref !== 'string') return null; own.userData.ref = n.userData.ref + OWN; }
    const make = () => {
      if (self) {
        const m = new THREE.Mesh(n.geometry, n.material); m.name = n.name + '__mesh'; m.renderOrder = n.renderOrder; m.layers.mask = n.layers.mask; m.castShadow = n.castShadow; m.receiveShadow = n.receiveShadow; m.matrixAutoUpdate = false;
        for (const k of ['spinning', 'oarGlow']) if (n.userData[k] !== undefined) m.userData[k] = n.userData[k];
        n.geometry = EMPTY_GEO; own.add(m);
      }
      for (const c of kids) own.add(c);
      own.updateMatrix(); own.matrixAutoUpdate = false; n.add(own); n.updateWorldMatrix(true, true);
    };
    if (self) forceMerge(make); else make();
    if (TL.on) { let g = n; while (g.parent && !(g.userData && g.userData.wrapper)) g = g.parent; const t = TL.tiles.find(x => x.grp === g); if (t && t.refObjs) t.refObjs.push(own); if ((t && t.refObjs) || g === TL.moved) refsAddTree(own); }   // tuile en cours d'arrivee : refsAdd s'en charge
    return own;
  }
  // separe les parties principales deja visees par un choix (effacee, fantome, solide, deplacee) ; root : tuile qui arrive
  function ownWake(ref, root) {
    const b = ref.slice(0, -OWN.length); if (!model) return;
    if (!TL.on) { const n = resolveMeshRef(model, b)[0]; if (n) ownPart(n); return; }
    if (!root) { for (const n of (TL.refIndex.get(b) || []).slice()) ownPart(n); return; }
    const l = []; root.traverse(o => { if (o.userData && o.userData.ref === b) l.push(o); }); for (const n of l) ownPart(n);
  }
  function ownWakeAll(root) { for (const st of [DELETED, GHOST, SOLID]) for (const r of [...st]) if (r.endsWith(OWN)) ownWake(r, root); }
  const carryUp = new THREE.Vector3(0, 1, 0), carryQ = new THREE.Quaternion(), carryQp = new THREE.Quaternion();
  const carryX = new THREE.Vector3(1, 0, 0), carryQ2 = new THREE.Quaternion();   // 1.15.25 : tangage (axe corrige en 1.15.26)
  const carryLat = new THREE.Vector3(1, 0, 0);   // 1.15.26 : axe lateral monde, perpendiculaire au cap de reference (carryYaw)
  // 1.15.114 : cap de reference de l'objet porte. A la troisieme personne, celui de la camera (W.tyaw) : l'avatar se tourne vers sa direction de marche
  // (recul, pas de cote), l'objet ne doit pas tourner autour de lui pour autant. Premiere personne, vue libre et volant : le cap de l'avatar (W.yaw).
  const carryYaw = () => (!DRIVE.on && W.view === 'tps') ? W.tyaw : W.yaw;
  function carryPlace(x, y, z) {
  /* 1.15.178 : tous les déplacements passent par la conversion monde -> parent ci-dessous */
    const n = CARRY.node; carryP.set(x, y, z);
    if (n.parent) { n.parent.worldToLocal(carryP); n.parent.getWorldQuaternion(carryQp); } else carryQp.identity();
    n.position.copy(carryP);
    carryQ.setFromAxisAngle(carryUp, CARRY.ang);   // 1.15.17 : rotation autour de la verticale du monde, exprimee dans le repere du parent
    { const y = carryYaw(); carryLat.set(Math.cos(y), 0, -Math.sin(y)); }   // 1.15.26 : lateral monde = cap croise haut, tangage dans l'axe de marche
    carryQ2.setFromAxisAngle(carryLat, CARRY.pitch);   // 1.15.26 : nez en haut si pitch > 0, nez en bas si pitch < 0
    n.quaternion.copy(carryQp).invert().multiply(carryQ2).multiply(carryQ).multiply(carryQp).multiply(CARRY.q0);
    n.updateMatrix(); n.updateMatrixWorld(true); followSync(n);
    CARRY.px = x; CARRY.py = y; CARRY.pz = z; CARRY.pa = CARRY.ang; CARRY.pp = CARRY.pitch; dirty = true;
  }
  const CARRY_CONE = [[0.06, 0], [-0.06, 0], [0, 0.06], [0, -0.06], [0.12, 0], [-0.12, 0], [0, 0.12], [0, -0.12], [0.12, 0.12], [-0.12, 0.12], [0.12, -0.12], [-0.12, -0.12]];
  function isCreator162() { try { if (typeof cfg !== 'undefined' && cfg && cfg.Creator) return true; if (typeof window !== 'undefined' && window.__CREATOR__) return true; if (typeof localStorage !== 'undefined') { const _k = 'glb2html_visits_' + String((typeof cfg !== 'undefined' && cfg && cfg.room) || ''); if (localStorage.getItem(_k)) return true; } } catch(e){} return false; } /* 1.15.162 : Createur = Creator=True OU clef salon */
  function carryTooBig(n) { if (MERGE.on) return false; if (typeof isImportedNode === 'function' && isImportedNode(n)) return false; /* 1.15.161 U pour importes meme gros */ carryBox.setFromObject(n); carryBox.getSize(carrySz); return Math.max(carrySz.x, carrySz.z) > CARRY_MAX; }   // fusion faite : les meshes d'origine sont vides, la taille se verifie apres mergeUndo
  // premier mesh visible touche par le rayon (x, y en coordonnees d'ecran normalisees) ; null s'il est au-dela de la portee ; lenient : saute les objets trop grands (sol, mur)
  function carryAimAt(vx, vy, tokens, lenient) {
    carryRay.setFromCamera(new THREE.Vector2(vx, vy), camera);
    for (const h of carryRay.intersectObject(model, true)) {
      if (!h.object.isMesh || !visibleUp(h.object) || isIgnoredMesh(h.object, tokens)) continue;   // 1.15.289 : visibleUp : pas une partie effacee
      const part = mergedPart(h.object, h.faceIndex), n = carryNodeFine(part ? part.node : h.object);   // 1.15.129 : U sur Element   // fusion active : le mesh touche est un bloc, l'element d'origine est dans la table
      if (lenient && carryTooBig(n)) continue;
      return h.point.distanceTo(carryW.set(W.pos.x, W.pos.y + 0.9, W.pos.z)) <= CARRY_REACH ? n : null;
    }
    return null;
  }
  function carryToggle() {
    if (!walking || zoneEditor || !model) return false;
    if (DRIVE.on) { driveStop(); return true; }   // 1.15.19 : U descend aussi
    if (CARRY.node) { carryDrop(false); return true; }
    camera.updateMatrixWorld(true);
    carryRay.setFromCamera(carryV, camera);
    const tokens = parseIgnore(cfg.walkIgnore);
    let node = carryAimAt(0, 0, tokens, false);
    // 1.15.21 : visee tolerante : si le centre de l'ecran ne tombe sur rien (ou sur un objet trop grand, le sol ou un mur derriere), on cherche dans un petit cone autour
    if (!node || carryTooBig(node)) { let alt = null; for (const [vx, vy] of CARRY_CONE) { alt = carryAimAt(vx, vy, tokens, true); if (alt) break; } if (alt) node = alt; }
    if (!node) { if (onCarry) onCarry('none', ''); return false; }
    if (GROUP.length > 1 && GROUP.includes(node) && !CARRY_FOR_DRIVE) return carryTake(GROUP[0], true, GROUP);   // 1.15.289 : U sur une partie choisie : tout le groupe
    return carryTake(node, true);
  }
  // 1.15.112 : prise d'un objet deja choisi (visee de U, ou menu du clic) ; limit : refus au-dela de CARRY_MAX (U seulement : le menu montre la taille avant)
  // 1.15.128 : effacement temporaire, visite seule, comme U : l'objet revient au rechargement / depart
  function isDeletedRef(ref) { return ref && DELETED.has(ref); }
  // 1.15.195 : recap des objets effaces (bouton « Effaces (n) » de la page) ; le nombre change -> evenement glb2html-deleted
  // 1.16.82 : une orbe effacee s'en va vraiment (rien a restaurer) : retiree de la scene une fois les collisions refaites
  function orbeFin() {
    for (const r of [...DELETED]) if (ORBE.test(r)) setTimeout(() => {
      if (!DELETED.has(r)) return; const n = IMP_NODES.get(r); if (n && n.parent) n.parent.remove(n); if (PICK.node && n && (PICK.node === n || importedTop(PICK.node) === n)) { PICK.node = null; if (onPick) onPick(null, 0, 0); }
      IMP_NODES.delete(r); IMPORTED.delete(r); DELETED.delete(r); DELETED_NODES.delete(r); DAN.delete(r); DAN_OFF.delete(r); OBJ_MOVED.delete(r); OBJ_KEEP.delete(r); if (TL.movedRefs) TL.movedRefs.delete(r); modsChanged(); deletedChanged(); dirty = true;
    }, 1500);
  }
  function deletedChanged() { for (const r of DELETED) if (ORBE.test(r)) { orbeFin(); break; } try { if (typeof window !== 'undefined') window.dispatchEvent(new Event('glb2html-deleted')); } catch (e) {} }
  function deletedList() { const out = []; if (isCreator162()) for (const ref of SDEL) { const z = sonZone(ref); if (z) out.push({ ref, name: tr('core.son.nom', zlabel(z) || z.id), pos: markPlace(z).toArray() }); } for (const ref of DELETED) { if (ORBE.test(ref)) continue; let n = DELETED_NODES.get(ref); if (!n) { try { n = objFind(ref); } catch (e) { n = null; } if (n) DELETED_NODES.set(ref, n); } if (!n) { out.push({ ref, name: ref.length > 40 ? '...' + ref.slice(-37) : ref, pos: null }); continue; } /* 1.15.250 : effaces a l'arrivee (tuile pas encore chargee) : listes quand meme */ const p = new THREE.Vector3(); try { n.getWorldPosition(p); } catch (e) {} out.push({ ref, name: carryName(n) || ref, pos: p.toArray() }); } return out; }
  function deletedNear(ref) { if (ref[0] === '@') { const z = sonZone(ref); return !!z && markNear({ p: markPlace(z).toArray() }); } const n = DELETED_NODES.get(ref); return !!n && carryNear(n); }   // 1.15.196 : S'approcher d'un objet efface (liste « Effaces »)
  function restoreAllDeleted() { let k = 0; for (const ref of [...DELETED, ...(isCreator162() ? SDEL : [])]) if (restoreDeleted(ref)) k++; return k; }
  // 1.15.184 : Rendre fantome / Rendre solide (visite seule, comme Effacer) : l'objet devient traversable, sans changer d'aspect ; ses copies chargees aussi (tuiles)
  // 1.15.262 : SOLID : objets rendus solides de force (userData.solid) ; FORCE_FILE : choix deja ecrit dans le fichier (extras.ghost ou extras.solid d'un export)
  const GHOST = new Set(), SOLID = new Set(), FORCE_FILE = new Map();
  const forceOf = ref => GHOST.has(ref) ? 'ghost' : SOLID.has(ref) ? 'solid' : '';
  function setForce(node, st) { node.userData.ghost = st === 'ghost'; node.userData.solid = st === 'solid'; }   // aspect inchange : seule la collision change (forceState)
  function forceSet(ref, st, n) {   // note le choix et le pose sur tous les noeuds de cette reference ; n : noeud clique, au cas ou la reference ne le retrouve pas
    GHOST.delete(ref); SOLID.delete(ref); if (st === 'ghost') GHOST.add(ref); else if (st === 'solid') SOLID.add(ref);
    const ns = ghostNodes(ref); if (n && !ns.includes(n) && !ns.some(q => { for (let p = n; p; p = p.parent) if (p === q) return true; return false; })) ns.push(n);
    for (const o of ns) setForce(o, st);
    return ns;
  }
  function forceMerge(fn) { const on = MERGE.on; if (on) mergeUndo(); try { fn(); } finally { if (on) mergeApply(); } }   // un objet fusionne sort de la fusion quand sa collision change
  // ce que fait l'objet quand on marche dessus : 'all' (tout est solide), 'none' (tout se traverse) ou 'mix'
  function forceCollide(n) {
    const tk = parseIgnore(cfg.walkIgnore); let a = 0, b = 0;
    n.traverseVisible(o => { if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || !o.geometry || !o.geometry.attributes) return; if (meshCrossable(o, tk)) b++; else a++; });
    return b === 0 ? 'all' : a === 0 ? 'none' : 'mix';
  }
  function ghostNodes(ref) {   if (ref.endsWith(OWN)) ownWake(ref);   // noeuds les plus hauts portant cette reference (GLB unique : la region ; tuiles : tuiles chargees et objets deplaces)
    const found = [], root = TL.on ? TL.root : model; if (!root) return found;
    const M = refTable(); root.traverse(o => { if (o === root || (o.userData && o.userData.wrapper)) return; if (objRefT(o, M) === ref) { for (let q = o.parent; q; q = q.parent) if (found.includes(q)) return; found.push(o); } });
    return found;
  }
  // 1.15.189 : un noeud ecrit avec extras.ghost (export) se recharge fantome : sa reference rejoint GHOST, Rendre solide le retrouve ; 1.15.262 : extras.solid de meme
  function ghostFromFile(root) { if (!root) return; const M = refTable(); root.traverse(o => { const u = o.userData; if (o === root || !u || u.wrapper || (u.ghost !== true && u.solid !== true)) return; let r = ''; try { r = objRefT(o, M); } catch (e) { r = ''; } if (!r) return; const st = u.ghost === true ? 'ghost' : 'solid'; FORCE_FILE.set(r, st); if (!forceOf(r)) (st === 'ghost' ? GHOST : SOLID).add(r); }); }
  function applyGhostTo(root) { if (!root || !(GHOST.size + SOLID.size)) return; ownWakeAll(TL.on ? root : null); const M = refTable(); root.traverse(o => { if (o === root || (o.userData && o.userData.wrapper)) return; const r = objRefT(o, M), st = r && forceOf(r); if (!st) return; for (let q = o.parent; q && q !== root; q = q.parent) if (objRefT(q, M) === r) return; setForce(o, st); }); }
  // grilles de collision apres un changement d'un objet (effacer, restaurer, fantome) : GLB unique : toute la grille ; tuiles : les tuiles qui le contiennent et les objets deplaces
  // (1.15.184 : avant, Effacer et Restaurer refaisaient en tuiles une grille non tuilee de « model » a la place de celle des tuiles)
  // 1.15.289 : changements venus des autres visiteurs : un groupe de parties arrive en plusieurs messages, les grilles ne sont refaites qu'une fois
  const LATER = { s: new Set(), t: 0 };
  function regridLater(ref) { LATER.s.add(ref); if (LATER.t) return; LATER.t = setTimeout(() => { const l = [...LATER.s]; LATER.s.clear(); LATER.t = 0; if (model) try { regridRefs(l); } catch (e) {} }, 150); }
  function regridRef(ref) { if (REG) REG.add(ref); else regridRefs([ref]); }
  function regridRefs(refs) {
    const S = new Set(refs);
    KFM.ver++;   // 1.15.270 : grilles des objets a mouvement programme refaites aussi (fantome, solide, efface)
    if (!TL.on) { if (W.grid) W.grid = withSolids(buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore))); dirty = true; return; }
    for (const t of TL.tiles) { if (!t.grp) continue; let hit = false; t.grp.traverse(o => { if (!hit && S.has(objRef(o))) hit = true; }); if (hit) tileRegrid(t); }
    if (TL.moved && refs.some(ref => TL.movedRefs.has(ref) || (TL.refIndex.get(ref) || []).some(o => partTile(o)))) mgridBuild();   // 1.15.288 : partie d'un objet sorti
    landKey = ''; dirty = true;
  }
  // want : 'ghost' ou 'solid'. Annuler le choix contraire suffit quand l'objet redevient ce qu'on veut ; sinon (drapeau Phantom, feuillage...) le choix est force.
  // Les choix faits avant sur ses elements sont oublies : l'objet entier suit.
  function ghostToggle(n, want) {
    const ref = objRef(n); if (!ref) return false;
    markEdited();
    const had = forceOf(ref), sub = []; let st = had && had !== want && !FORCE_FILE.has(ref) ? '' : want;
    forceMerge(() => {
      n.traverse(o => { if (o !== n && o.userData && (o.userData.ghost === true || o.userData.solid === true)) sub.push([o, objRef(o)]); });
      for (const [o, r] of sub) { if (r && r !== ref && forceOf(r)) { forceSet(r, ''); objGhostSend(r, ''); } setForce(o, ''); }
      forceSet(ref, st, n);
      if (!st) { const c = forceCollide(n); if (want === 'ghost' ? c !== 'none' : c === 'none') forceSet(ref, st = want, n); }
    });
    if (CARRY.node && !REG) { carryVis(false); regridRef(ref); carryVis(true); } else regridRef(ref);
    objGhostSend(ref, st); modsChanged();   // 1.15.255 : fantome partage
    if (onCarry && !QUIET) onCarry(want, carryName(n));
    return true;
  }
  function applyDeletedTo(root) { if (!root || !DELETED.size) return; ownWakeAll(TL.on ? root : null); const M = refTable(); root.traverse(o => { if (o === root || (o.userData && o.userData.wrapper)) return; /* 1.15.162 : ne plus sauter les meshes pour DELETED */ const r = objRefT(o, M); if (r && DELETED.has(r)) o.visible = false; }); }   // 1.15.129 : sous-elements aussi
  function deleteNode(node, remote) { if (!remote && !editOK() && !danOrbe(node)) return false; const ref = objRef(node); if (!ref) return false; if (!remote) markEdited(); if (CARRY.node === node) carryDrop(false); DELETED.add(ref); DELETED_NODES.set(ref, node); try { if (typeof window !== 'undefined') window.__lastDeletedRef = ref; } catch(e){} /* 1.15.167 : Restaurer flottant */ { let f = false; if (MERGE.on) node.traverse(o => { if (MERGE.set.has(o)) f = true; }); if (f) forceMerge(() => { node.visible = false; }); else node.visible = false; } /* 1.15.288 : fusion : l'objet efface sort des blocs fusionnes (avant : il restait visible) */ (remote ? regridLater : regridRef)(ref); if (onCarry && !remote && !QUIET) onCarry('delete', carryName(node)); dirty = true; deletedChanged(); if (!remote) objDelSend(ref, true); return true; }
  function restoreDeleted /* 1.15.169 : Restaurer = point d'entree du menu Effacer->Restaurer */(ref, remote) { if (typeof ref === 'string' && ref[0] === '@') return sonEfface(ref, false, remote); if (!remote && !editOK()) return false; try { if (typeof window !== 'undefined' && window.__lastDeletedRef === ref) window.__lastDeletedRef = null; } catch(e){} /* 1.15.167 */ if (!ref || !DELETED.has(ref)) return false; if (!remote) markEdited(); DELETED.delete(ref); DELETED_NODES.delete(ref); /* 1.15.177 : retire le noeud mémorisé */ /* 1.15.166 REPAIR : restaure groupe + mesh seul */
  if (model) { const M = refTable(); model.traverse(o => { if (objRefT(o, M) === ref) o.visible = true; }); }   // 1.15.260 : une seule table (avant : n x n parcours, page figee)
  if (TL.on && TL.root) for (const t of TL.tiles) { if (t.grp) t.grp.traverse(o => { if (objRef(o) === ref) o.visible = true; }); }
  (remote ? regridLater : regridRef)(ref); dirty = true; deletedChanged(); if (!remote) objDelSend(ref, false); return true; }   // 1.15.184 : tuiles comprises
  function driveOK() { return cfg.noDrive !== true || isCreator162(); }   // 1.15.246 : --no-drive-objects
  // 1.16.89 : un DJ est actif : les visiteurs n'importent et ne modifient plus rien (le serveur refuse aussi) ; portes, interrupteurs, sieges, danse et conduite restent permis
  const djBloque = () => V.djId !== 0 && V.djId !== P.id && !isCreator162(); let djEtait = false;
  function djVerrou(muet) {
    const b = djBloque(); if (b === djEtait) return; djEtait = b; if (b && CARRY.node && !DRIVE.on) carryRend();
    try { window.dispatchEvent(new CustomEvent('glb2html-dj', { detail: { on: b, muet: muet === true || cfg.noEdit === true } })); window.dispatchEvent(new Event('glb2html-lum')); } catch (e) {}
  }
  function carryRend() {   // l'objet tenu, et ceux de son groupe, retournent ou ils etaient avant d'etre pris ; la place part aux autres, puis les verrous
    const L = [CARRY.node, ...CARRY.follow.map(f => f.n)], seul = L.length < 2;
    for (const n of L) { const o = CARRY.from && CARRY.from.get(n); if (o) { n.position.copy(o.p); n.quaternion.copy(o.q); n.scale.copy(o.s); n.updateMatrix(); n.updateWorldMatrix(true, true); } }
    if (seul) GS.last.clear(); QUIET = CARRY.rend = true; try { carryDrop(false, seul); } finally { QUIET = CARRY.rend = false; } if (seul) grpTail(L); if (SEL.o) selDraw();
  }
  function editOK() { return (cfg.noEdit !== true && !djBloque()) || isCreator162(); }   // 1.15.246 : --no-edit-objects : seul le createur modifie les objets
  function importOK() { return (cfg.noImport !== true && cfg.noEdit !== true && !djBloque()) || isCreator162(); }   // 1.15.280 : importer un GLB est permis a tous ; noImport: true (ou noEdit) le reserve au createur
  function isCreator168() { return isCreator162(); } /* 1.15.209 : meme test que partout (Creator de la config, drapeau de la page, cle du salon) ; avant : drapeau mal ecrit (__CREATOR) et cle du salon ignoree */
  const carryDisplayName = node => { try { if (CARRY.follow.length) return grpName(CARRY.follow.length + 1); return typeof carryName === 'function' ? (carryName(node) || node.name || '?') : (node && node.name) || '?'; } catch (e) { return (node && node.name) || '?'; } };
  function carryTake /* 1.15.170 : Pris/Pose via toast170 + pave des l'import */(node, limit, grp) {
  if (CARRY_FOR_DRIVE ? !driveOK() : !editOK() && !danOrbe(node)) { if (onCarry) onCarry(CARRY_FOR_DRIVE ? 'nodrive' : 'noedit', ''); return false; }   // 1.15.246 : Conduire a son propre drapeau (noDrive) ; Prendre et deplacer dependent de noEdit
  if (isCreator168()) limit = false; /* 1.15.209 : limit est un indicateur (le seuil est CARRY_MAX) : 1e9 restait vrai et la limite n'etait jamais levee */ /* 1.15.167 SECOURS : Createur passe partout, oeuf trop large bypass */
    const tokens = parseIgnore(cfg.walkIgnore);
    if (MERGE.on) mergeUndo();   // tant que la fusion est faite, les meshes d'origine ont une geometrie vide
    const rest = (grp || []).filter(n => n !== node && !DELETED.has(objRef(n))); CARRY.follow = [];   // 1.15.289 : autres parties du groupe
    const fail = k => { CARRY.follow = []; mergeApply(); if (onCarry) onCarry(k, ''); return false; };
    const ref = objRef(node);
    if (TL.on && (!TL.refs || !ref) && !isImportedNode(node)) return fail('norefs');   // 1.15.113 : tuiles sans references (avant la v32, --no-refs) : l'objet reviendrait a sa place au rechargement
    // 1.15.173 FIX : supprime shadowing carryName (1.15.151) : sinon carryName(node) ligne suivante plantait, pas de Pris
    if (OBJ_HELD.has(ref) || rest.some(n => OBJ_HELD.has(objRef(n)))) return fail('taken');
    if (TL.on && rest.some(n => !objRef(n))) return fail('norefs');
    if (TL.on) { node = partAdopt(ref, node, true); if (!node) return fail('none'); }
    kfmRest(node);   // 1.15.269 : mouvement programme : pris a sa place de base, il y reprendra son mouvement une fois pose
    node.updateWorldMatrix(true, true);
    if (!CARRY_ORIG.has(node)) CARRY_ORIG.set(node, { p: node.position.clone(), q: node.quaternion.clone(), s: node.scale.clone() });   // 1.15.211 : etat d'origine (premiere prise de la visite) : bouton « Remettre a l'origine » du pave
    for (const n0 of rest) {
      const n = TL.on ? partAdopt(objRef(n0), n0, true) : n0; if (!n || n === node) continue;
      kfmRest(n); n.updateWorldMatrix(true, true); if (!CARRY_ORIG.has(n)) CARRY_ORIG.set(n, { p: n.position.clone(), q: n.quaternion.clone(), s: n.scale.clone() });
      CARRY.follow.push({ n, w: null });
    }
    if (grp) GROUP = [node, ...CARRY.follow.map(f => f.n)];
    followBase(node);
    carryBoxOf(node);
    if (carryBox.isEmpty()) return fail('none');
    carryBox.getSize(carrySz);
    if (limit && Math.max(carrySz.x, carrySz.z) > CARRY_MAX) return fail('big');
    carryBox.getCenter(carryC);
    node.getWorldPosition(carryP);
    CARRY.dx = carryP.x - carryC.x; CARRY.dz = carryP.z - carryC.z; CARRY.dyNode = carryP.y - carryBox.min.y;
    // 1.15.18 : position du centre par rapport a l'avatar, dans le repere de son regard : l'objet ne bouge pas a la prise (avant : saut a 2,5 m devant l'avatar, ou plus pour un grand objet)
    { const wx = carryC.x - W.pos.x, wz = carryC.z - W.pos.z, y = carryYaw(), cy = Math.cos(y), sy = Math.sin(y); CARRY.rx = wx * cy - wz * sy; CARRY.rz = wx * sy + wz * cy; }
    // sol sous l'objet, l'objet masque : la grille ne le compte plus (sinon son propre dessus serait « le sol » et un mur fantome resterait a sa place)
    node.visible = false; for (const f of CARRY.follow) f.n.visible = false;
    if (TL.on) mgridBuild(); else W.grid = withSolids(buildCollisionGrid(model, 3, tokens));   // 1.15.113 : en tuiles, grille des objets deplaces seulement (W.grid lit TG)
    node.visible = true; for (const f of CARRY.follow) f.n.visible = true;
    const g = floorAt(W.grid, carryC.x, carryC.z, W.pos.y + 0.5);   // meme sondage du sol que carryTick : pas de saut vertical a la prise
    CARRY.yOff = g === null ? 0 : carryBox.min.y - g; CARRY.lastG = g === null ? carryBox.min.y : g;
    CARRY.from = new Map([node, ...CARRY.follow.map(f => f.n)].map(n => [n, { p: n.position.clone(), q: n.quaternion.clone(), s: n.scale.clone() }]));   // 1.16.89 : place avant la prise
    CARRY.node = node; CARRY.px = NaN; CARRY.pa = NaN; CARRY.ang = 0; CARRY.wh = 0; CARRY.q0.copy(node.quaternion); CARRY.dyFly = carryP.y - W.pos.y; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN; CARRY.prevT = performance.now();
    CARRY.free = true; CARRY.fx = carryC.x; CARRY.fz = carryC.z; CARRY.fy = carryP.y; CARRY.cyOff = carryC.y - carryP.y;   // 1.15.181 : U = deplacement libre (J repasse en mode accroche : carryRebase)
    if (onCarry) onCarry('take', carryDisplayName(node));
    OBJ_MINE = ref; OBJ_DRV = CARRY_FOR_DRIVE; if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'objtake', ref: OBJ_MINE, drv: OBJ_DRV || undefined }));
    grpSent();
    return true;
  }
  function carryDrop(stopping, noSend) {
    const n = CARRY.node; if (!n) return;
    const nom = carryDisplayName(n), fol = CARRY.follow; CARRY.node = null; CARRY.follow = []; markEdited(); if (!OBJ_DRV && !CARRY.rend) for (const o of [n, ...fol.map(f => f.n)]) mien(objRef(o), 'pos');   // 1.16.90 : conduire n'est pas modifier
    if (fol.length) grpTail([n, ...fol.map(f => f.n)]);
    else if (OBJ_MINE && !noSend && wsOK()) objPose(n, OBJ_MINE, OBJ_DRV);
    OBJ_MINE = ''; OBJ_DRV = false;
    if (TL.on) mgridBuild();   // 1.15.113 : objets deplaces, meme a l'arret de la promenade (la grille sert a la suivante)
    else if (!stopping && W.grid) W.grid = withSolids(buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore)));   // l'objet est solide a sa nouvelle place
    if (MERGE.on) mergeUndo();
    mergeApply();   // fusion refaite avec l'objet a sa nouvelle place
    dirty = true;
    if (!stopping && onCarry && !QUIET) onCarry('drop', nom);
  }
  // chaque image, apres le pas de marche : l'objet pris suit l'avatar en gardant sa place relative (distance et direction de la prise), pose sur le sol
  // 1.15.181 : deplacement libre (U). Direction : regard de la camera a plat ; f avant, s droite, u haut ; d en metres.
  const MOVE_DIR = { KeyW: [1, 0, 0], ArrowUp: [1, 0, 0], KeyS: [-1, 0, 0], ArrowDown: [-1, 0, 0], KeyD: [0, 1, 0], ArrowRight: [0, 1, 0], KeyA: [0, -1, 0], ArrowLeft: [0, -1, 0], PageUp: [0, 0, 1], Space: [0, 0, 1], PageDown: [0, 0, -1], KeyC: [0, 0, -1] };
  const moveV = new THREE.Vector3(), moveQ = new THREE.Quaternion(), moveQy = new THREE.Quaternion(), moveC0 = new THREE.Vector3(), moveC1 = new THREE.Vector3();
  function moveStep(f, s, u, d) {
    if (!CARRY.node || !CARRY.free || DRIVE.on) return false;
    camera.getWorldDirection(moveV); moveV.y = 0;
    if (moveV.lengthSq() < 1e-8) moveV.set(-Math.sin(W.yaw), 0, -Math.cos(W.yaw));
    moveV.normalize();
    CARRY.fx += (moveV.x * f - moveV.z * s) * d; CARRY.fz += (moveV.z * f + moveV.x * s) * d; CARRY.fy += u * d;
    carryTick(); dirty = true; return true;
  }
  function moveBy(dx, dy, dz) { if (!CARRY.node || !CARRY.free || DRIVE.on) return false; CARRY.fx += dx; CARRY.fy += dy; CARRY.fz += dz; carryTick(); dirty = true; return true; }   // deplacement en coordonnees du monde (tests, outils)
  function moveYaw(a) { if (!CARRY.node || !CARRY.free || DRIVE.on) return false; CARRY.ang += a; carryTick(); dirty = true; return true; }   // autour du centre (dx, dz)
  // retourner : demi-tour autour de l'axe horizontal droite de la camera, autour du centre de l'objet ; puis nouvelle base (q0, ang = 0)
  function moveFlip(angle, fwd) {   // 1.15.183 : fwd : axe avant de la camera (roulis) au lieu de l'axe droite (tangage)
    const n = CARRY.node; if (!n || !CARRY.free || DRIVE.on) return false;
    n.updateWorldMatrix(true, true); carryBoxOf(n); carryBox.getCenter(moveC0);
    camera.getWorldDirection(moveV); moveV.y = 0; if (moveV.lengthSq() < 1e-8) moveV.set(-Math.sin(W.yaw), 0, -Math.cos(W.yaw)); moveV.normalize();
    if (fwd) carryW.copy(moveV); else carryW.set(-moveV.z, 0, moveV.x);   // avant (roulis) ou droite (tangage) de la camera
    moveQ.setFromAxisAngle(carryW, angle === undefined ? Math.PI : angle);
    n.getWorldQuaternion(carryQ2); carryQ2.premultiply(moveQ);
    if (n.parent) { n.parent.getWorldQuaternion(carryQp); carryQ2.premultiply(carryQp.invert()); }
    n.quaternion.copy(carryQ2); n.updateMatrix(); n.updateMatrixWorld(true); followSync(n);
    carryBoxOf(n); carryBox.getCenter(moveC1);
    n.getWorldPosition(carryP); carryP.add(moveC0).sub(moveC1);
    if (n.parent) n.parent.worldToLocal(carryP);
    n.position.copy(carryP); n.updateMatrix(); n.updateMatrixWorld(true); followSync(n);
    carryRebase(); CARRY.free = true;
    dirty = true; return true;
  }
  // 1.15.206 : taille de l'objet en main (U) : uniforme, par le facteur k ; le pied (y le plus bas) et le centre horizontal ne bougent pas, l'objet grandit vers le haut
  const CARRY_ORIG = new WeakMap();
  // 1.15.211 : remet l'objet en main a sa position, son orientation et sa taille d'origine (celles d'avant sa premiere prise de la visite) ; il reste en main, en deplacement libre
  function moveReset() {
    const n = CARRY.node; if (!n || !CARRY.free || DRIVE.on) return false;
    const o = CARRY_ORIG.get(n); if (!o) return false;
    n.position.copy(o.p); n.quaternion.copy(o.q); n.scale.copy(o.s); n.updateMatrix(); n.updateWorldMatrix(true, true);
    for (const f of CARRY.follow) { const c = CARRY_ORIG.get(f.n); if (c) { f.n.position.copy(c.p); f.n.quaternion.copy(c.q); f.n.scale.copy(c.s); f.n.updateMatrix(); f.n.updateWorldMatrix(true, true); } } followBase(n); if (SEL.o) selDraw();
    carryRebase(); carryTick(); dirty = true;
    if (onCarry) onCarry('reset', carryDisplayName(n));
    return true;
  }
  function moveScale(k) {
    const n = CARRY.node; if (!n || !CARRY.free || DRIVE.on) return false;
    const s = n.scale.x * k; if (!(s >= 0.01 && s <= 100)) return false;
    n.updateWorldMatrix(true, true); carryBoxOf(n); if (carryBox.isEmpty()) return false;
    carryBox.getCenter(moveC0); const y0 = carryBox.min.y;
    n.scale.multiplyScalar(k); n.updateMatrix(); n.updateMatrixWorld(true); followSync(n);
    carryBoxOf(n); carryBox.getCenter(moveC1);
    n.getWorldPosition(carryP); carryP.x += moveC0.x - moveC1.x; carryP.z += moveC0.z - moveC1.z; carryP.y += y0 - carryBox.min.y;
    if (n.parent) n.parent.worldToLocal(carryP);
    n.position.copy(carryP); n.updateMatrix(); n.updateMatrixWorld(true); followSync(n);
    carryRebase(); CARRY.free = true;
    dirty = true; return true;
  }
  // nouvelle base de l'objet en main, a sa place actuelle : orientation (q0, ang = 0), centre, pied, place par rapport a l'avatar (J), position libre (U)
  function carryRebase() {
    const n = CARRY.node; if (!n) return;
    n.updateWorldMatrix(true, true); carryBoxOf(n); if (carryBox.isEmpty()) return;
    carryBox.getCenter(carryC); n.getWorldPosition(carryP);
    CARRY.q0.copy(n.quaternion); CARRY.ang = 0; CARRY.wh = 0; CARRY.pitch = 0; CARRY.pitchT = 0; CARRY.pp = NaN; CARRY.px = NaN; CARRY.pa = NaN;
    CARRY.dx = carryP.x - carryC.x; CARRY.dz = carryP.z - carryC.z; CARRY.dyNode = carryP.y - carryBox.min.y;
    { const wx = carryC.x - W.pos.x, wz = carryC.z - W.pos.z, y = carryYaw(), cy = Math.cos(y), sy = Math.sin(y); CARRY.rx = wx * cy - wz * sy; CARRY.rz = wx * sy + wz * cy; }
    const g = W.grid ? floorAt(W.grid, carryC.x, carryC.z, W.pos.y + 0.5) : null;
    CARRY.yOff = g === null ? 0 : carryBox.min.y - g; CARRY.lastG = g === null ? carryBox.min.y : g;
    CARRY.dyFly = carryP.y - W.pos.y;
    CARRY.fx = carryC.x; CARRY.fz = carryC.z; CARRY.fy = carryP.y; CARRY.cyOff = carryC.y - carryP.y;
  }
  function carryTick() {
    const c = CARRY, n = c.node;
    if (!n || !walking) return;
    if (c.free && !DRIVE.on) {   // 1.15.181 : deplacement libre : l'objet est ou on l'a mis (pas de sol, pas d'avatar, pas de tangage)
      c.pitch = 0; c.pitchT = 0; c.prevT = performance.now();
      const ca = Math.cos(c.ang), sa = Math.sin(c.ang), x = c.fx + c.dx * ca + c.dz * sa, z = c.fz - c.dx * sa + c.dz * ca, y = c.fy;
      if (!(Math.abs(x - c.px) + Math.abs(y - c.py) + Math.abs(z - c.pz) <= 1e-4 && c.pa === c.ang && Math.abs(c.pitch - c.pp) <= 1e-4)) carryPlace(x, y, z);
      return;
    }
    const ry = carryYaw(), cy = Math.cos(ry), sy = Math.sin(ry), tx = W.pos.x + c.rx * cy + c.rz * sy, tz = W.pos.z - c.rx * sy + c.rz * cy;
    let g = W.grid ? floorAt(W.grid, tx, tz, W.pos.y + 0.5) : null;
    if (DRIVE.on && DRIVE.boat) g = W.pos.y;   // 1.16.30 : bateau : sur l'eau (driveStep), pas sur le fond
    if (g === null) g = c.lastG; else c.lastG = g;
    const flying = W.fly || DRIVE.fly;
    const now = performance.now(); let dt = (now - (c.prevT || now)) / 1000; c.prevT = now; if (!(dt > 0 && dt < 0.5)) dt = 0.016;
    if (DRIVE.on && DRIVE.fly) { const vh = Math.abs(DRIVE.v); let tt = Math.atan2(DRIVE.vy, Math.max(vh, 2)); c.pitchT = Math.max(-DRIVE_PITCH_MAX, Math.min(DRIVE_PITCH_MAX, tt)); }
    else if (W.fly && !DRIVE.on) { const up = (W.keys.has('PageUp') || W.keys.has('Space') ? 1 : 0) - (W.keys.has('KeyC') || W.keys.has('PageDown') ? 1 : 0); c.pitchT = up * DRIVE_PITCH_MAX; }
    else if (driveSub()) c.pitchT = Math.max(-DRIVE_PITCH_MAX, Math.min(DRIVE_PITCH_MAX, Math.atan2(DRIVE.vy, Math.max(Math.abs(DRIVE.v), 5))));   // 1.16.33
    else c.pitchT = 0;
    const kk = 1 - Math.exp(-dt * 8); c.pitch += (c.pitchT - c.pitch) * kk; if (Math.abs(c.pitchT - c.pitch) < 0.001) c.pitch = c.pitchT;
    const ca = Math.cos(c.ang), sa = Math.sin(c.ang);
    const x = tx + c.dx * ca + c.dz * sa, y = (flying || isCreator168()) ? W.pos.y + c.dyFly : g + c.yOff + c.dyNode, z = tz - c.dx * sa + c.dz * ca;   // 1.15.176 : import fantome createur non accroche au relief
    if (!(Math.abs(x - c.px) + Math.abs(y - c.py) + Math.abs(z - c.pz) <= 1e-4 && c.pa === c.ang && Math.abs(c.pitch - c.pp) <= 1e-4)) carryPlace(x, y, z);
  }
  // ---- 1.15.19 : J monte sur l'objet vise (ou sur celui qu'on porte) et le conduit ; J ou U descend. L'objet reste un objet « pris » (carryTick le place) : l'avatar est a son centre.
  // 1.15.22 : gabarit reel mesure a la montee, parties visibles seulement (devant / derriere, gauche / droite, hauteur) : collision, camera, descente et vue avant en dependent
  // (avant : un carre de la plus grande dimension, d'ou camera trop loin, descente loin et du mauvais cote, demarrage bloque par les murs voisins dans une rue).
  // « avant » = l'axe long de l'objet, dans le sens le plus proche du regard (objet presque carre : l'axe le plus proche du regard) ; Y l'inverse. V / M : vue de derriere ou vue avant.
  // Local et temporaire comme U (les autres visiteurs ne voient rien bouger). Pas de saut ni de vol au volant.
  const driveV = new THREE.Vector3();
  // sommets des meshes visibles de l'objet (materiaux invisibles ou transparents a moins de 5 % ignores), en coordonnees du monde ; ~200 000 sommets lus au plus
  function drivePoints(n, fn) {
    let total = 0; n.traverse(o => { const g = o.isMesh && o.geometry; if (g && g.attributes.position) total += g.index ? g.index.count : g.attributes.position.count; });
    const step = Math.max(1, Math.ceil(total / 200000));
    let seen = 0;
    n.traverseVisible(o => {
      if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
      const ms = Array.isArray(o.material) ? o.material : [o.material];
      if (ms.every(m => !m || m.visible === false || (m.transparent && m.opacity < 0.05))) return;
      const p = o.geometry.attributes.position, ix = o.geometry.index, m = ix ? ix.count : p.count;   // 1.15.23 : par les indices : seuls les sommets de la piece (tableau partage)
      for (let i = 0; i < m; i += step) { driveV.fromBufferAttribute(p, ix ? ix.getX(i) : i).applyMatrix4(o.matrixWorld); fn(driveV.x, driveV.y, driveV.z); seen++; }
    });
    return seen;
  }
  // 1.15.112 : menu du clic sur un objet. PICK = dernier objet clique en promenade (unite de U), position de l'avatar au clic (la bulle se ferme apres 1 m)
  const pickBox = new THREE.Box3(), pickTmp = new THREE.Box3();
  // boîte monde de l'objet entier, fusion faite ou non (la fusion garde la geometrie d'origine dans MERGE.orig)
  const mergeOrig = () => { if (!MERGE.on) return null; const m = new Map(); for (const r of MERGE.orig) m.set(r.o, r.geo); return m; };
  function selBoxTo(n, box) { const O = mergeOrig(); box.makeEmpty(); for (const q of grpOf(n)) box.union(nodeBox(q, new THREE.Box3(), O)); return box; }   // 1.15.289 : boite de tout le groupe
  function nodeBox(n, box, orig) {
    box.makeEmpty(); n.updateWorldMatrix(true, true);
    if (orig === undefined) orig = mergeOrig();
    n.traverse(o => {
      if (!o.isMesh) return;
      const g = (orig && orig.get(o)) || o.geometry;
      if (!g || !g.attributes || !g.attributes.position || !g.attributes.position.count) return;
      if (!g.boundingBox) g.computeBoundingBox();
      box.union(pickTmp.copy(g.boundingBox).applyMatrix4(o.matrixWorld));
    });
    return box;
  }
  // terrain (patches « Terrain i,j » d'oar2glb, extras.terrain, ou ancien noeud « Terrain » de convoar) : jamais propose a la prise
  function isTerrainObj(o, top) {
    for (let q = o; q; q = q.parent) {
      const u = q.userData || {};
      if (u.terrain || /^Terrain([ _]\d+,\d+)?$/.test(u.name || q.name || '')) return true;
      if (q === top) break;
    }
    return false;
  }
  // etat du menu : ok (Prendre, Conduire), far (S'approcher), held (Poser, Conduire), driving (Descendre), busy, tiles, terrain, taken, none ; size = boîte de l'objet entier
  function carryState(n, terr) {
    if (!n || !model) return null;
    const s = { state: 'none', size: null, dist: 0, fine: FINE, ghost: false, mix: false, part: FINE && !isImportedNode(n) ? carryName(n) : '', main: !!(n.userData && n.userData.ownPart), whole: n === carryNodeOf(n) };   // 1.15.288 : part : nom de la partie prise ; main : partie principale ; whole : c'est l'objet entier
    const g = grpOf(n); s.count = g.length; s.add = ADD;   // 1.15.289
    { const c = new Set(g.map(forceCollide)); s.ghost = c.size === 1 && c.has('none'); s.mix = c.has('mix') || c.size > 1; }   // 1.15.262 : ce que l'objet fait vraiment : traversable (Rendre solide), solide (Rendre fantome), ou les deux (deux boutons)   // 1.15.129 : Element
    selBoxTo(n, pickBox);
    if (!pickBox.isEmpty()) { pickBox.getSize(carrySz); s.size = [carrySz.x, carrySz.y, carrySz.z]; }
    if (DELETED.has(objRef(n))) { s.state = 'deleted'; if (!pickBox.isEmpty()) { pickBox.getSize(carrySz); s.size = [carrySz.x, carrySz.y, carrySz.z]; } return s; }   // 1.15.128 : efface
    if (DRIVE.on) { s.state = CARRY.node === n ? 'driving' : 'busy'; return s; }
    if (CARRY.node === n) { s.state = 'held'; s.precise = CARRY.precise; return s; }   // 1.15.126 : precis
    if (terr) { s.state = 'terrain'; return s; }
    if (pickBox.isEmpty()) return s;
    if (TL.on && (!TL.refs || !objRef(n)) && !isImportedNode(n)) /* 1.15.145 : importe bypass sans-refs, n pas PICK.node */ { s.state = 'norefs'; return s; }   // 1.15.113
    if (g.some(q => OBJ_HELD.has(objRef(q)))) { s.state = 'taken'; return s; }
    s.dist = pickBox.distanceToPoint(carryW.set(W.pos.x, W.pos.y + 0.9, W.pos.z)); s.door = porteState(n, g);   // 1.16.5
    { const a = s.dist <= SIT_LOIN && CARRY.node !== n ? seatFind(n) : null; s.sit = !!a; s.sitLibre = !!(a && a.libre); }   // 1.16.10 ; 1.16.48 : libre : aucune vraie place, l'avatar s'assoit au point clique
    s.state = s.dist <= CARRY_REACH ? 'ok' : 'far'; s.pil = pilState(n, g); s.dan = danState(n, g); s.lum = lumDroit() && g.length < 2 ? lumObjet(n) : []; s.lumN = lumDroit() && g.length < 2 && !s.lum.length && !!lumPeut(n);   // 1.16.49 ; 1.16.88 : ses lampes
    return s;
  }
  // S'approcher : au sol, 1,5 m devant le bord de la boîte de l'objet, du cote de l'avatar, tourne vers son centre ; l'arrivee (R) ne change pas
  function carryNear(n) {
    selBoxTo(n, pickBox); if (pickBox.isEmpty()) return false;
    pickBox.getCenter(carryC);
    let dx = W.pos.x - carryC.x, dz = W.pos.z - carryC.z; const l = Math.hypot(dx, dz);
    if (l < 1e-3) { dx = 0; dz = 1; } else { dx /= l; dz /= l; }
    const hx = (pickBox.max.x - pickBox.min.x) / 2, hz = (pickBox.max.z - pickBox.min.z) / 2;
    const t = Math.min(Math.abs(dx) > 1e-6 ? hx / Math.abs(dx) : Infinity, Math.abs(dz) > 1e-6 ? hz / Math.abs(dz) : Infinity) + 1.5;
    const sp = W.spawn.clone();
    const ok = teleportTo([carryC.x + dx * t, pickBox.min.y, carryC.z + dz * t], Math.atan2(dx, dz));
    W.spawn.copy(sp);
    return ok;
  }
  // 1.16.10 : s'asseoir. Places : extras.sits des parties de l'objet (llSitTarget de l'OAR, ecrit par oar2glb.py : p : place, f : direction du regard, repere du noeud sans echelle) ; sinon le
  // point clique s'il est a plat, sinon le dessus de l'objet juste derriere lui. W.seat = { n : noeud suivi, l : place dans son repere, d : regard dans son repere, yaw, back : place d'avant }
  const SIT_LOIN = 15, SIT_PRIS = 0.45;
  const seatTaken = p => { for (const q of P.peers.values()) if (q.g.visible && q.g.userData.sit && Math.hypot(q.tx - p.x, q.ty + SIT_H - p.y, q.tz - p.z) < SIT_PRIS) return true; return false; };
  // 1.16.14 : hauteur de l'assise pour la place p d'un script. llSitTarget donne a peu pres le milieu du corps, pas le dessus du siege : on prend la surface a plat de l'objet la plus proche de
  // 40 cm sous p (de 1,3 m dessous a 30 cm dessus) ; sinon celle d'un autre objet (boule de pose au-dessus d'un canape), de 70 cm dessous a 20 cm dessus ; sinon p. Avant : 45 cm dessous au
  // plus, et jusqu'a 50 cm dessus : l'avatar restait en l'air, ou prenait le plateau de la table pour le banc.
  const SIT_RAY = new THREE.Raycaster();
  function seatHaut(top, p) {
    let a = null, b = null; const but = p.y - 0.4;
    SIT_RAY.set(new THREE.Vector3(p.x, p.y + 0.3, p.z), new THREE.Vector3(0, -1, 0)); SIT_RAY.near = 0; SIT_RAY.far = 1.6;
    for (const h of SIT_RAY.intersectObject(model, true)) {
      const o = h.object; if (!o.isMesh || !visibleUp(o) || !h.face || Math.abs(h.face.normal.clone().transformDirection(o.matrixWorld).y) < 0.5) continue;
      const m = Array.isArray(o.material) ? o.material[h.face.materialIndex] : o.material; if (m && m.transparent && m.opacity === 0) continue;
      const part = mergedPart(o, h.faceIndex), src = part ? part.node : o, y = h.point.y, lui = (isImportedNode(src) ? importedTop(src) : carryNodeOf(src)) === top;
      if (lui) { if (a === null || Math.abs(y - but) < Math.abs(a - but)) a = y; }
      else if (y > p.y - 0.7 && y < p.y + 0.2 && (b === null || Math.abs(y - but) < Math.abs(b - but))) b = y;
    }
    return a !== null ? a : b !== null ? b : p.y;
  }
  // 1.16.18 : rien a la bonne hauteur sous la place du script, et la place est a cote de la partie qui la porte : si celle-ci a la taille d'un siege, l'avatar s'assoit dessus. Certains scripts
  // decalent la place pour rattraper leur animation, que la page ne joue pas : assis dans le comptoir, devant la balancoire du bar. Rend la place corrigee, ou null
  function seatSur(o, p) {
    const ms = o.isMesh ? [o] : []; for (const c of o.children) if (c.isMesh && !(c.userData && c.userData.name)) ms.push(c);
    const b = new THREE.Box3(), inv = new THREE.Matrix4().copy(o.matrixWorld).invert(), m = new THREE.Matrix4();
    for (const c of ms) if (c.geometry) { if (!c.geometry.boundingBox) c.geometry.computeBoundingBox(); if (!c.geometry.boundingBox.isEmpty()) b.union(new THREE.Box3().copy(c.geometry.boundingBox).applyMatrix4(m.multiplyMatrices(inv, c.matrixWorld))); }
    if (b.isEmpty()) return null;
    const e = o.matrixWorld.elements, ax = [0, 1, 2].map(k => new THREE.Vector3(e[4 * k], e[4 * k + 1], e[4 * k + 2])), ech = ax.map(a => a.length()), up = ax.map((a, k) => Math.abs(a.y) / (ech[k] || 1)), h = up.indexOf(Math.max(...up));
    if (up[h] < 0.9) return null;   // partie couchee de travers : on ne sait pas ou s'asseoir
    const lo = b.min.toArray(), hi = b.max.toArray(), l = p.clone().applyMatrix4(inv).toArray(), t = [0, 1, 2].map(k => (hi[k] - lo[k]) * ech[k]), cotes = [0, 1, 2].filter(k => k !== h); let ecart = 0;
    if (Math.min(...cotes.map(k => t[k])) < 0.2 || Math.max(...cotes.map(k => t[k])) < 0.35 || Math.max(...t) > 4) return null;   // boule de pose, poteau, sol
    for (const k of cotes) { const c = (lo[k] + hi[k]) / 2, d = Math.max(0, (hi[k] - lo[k]) / 2 - 0.2 / (ech[k] || 1)), v = Math.min(c + d, Math.max(c - d, l[k])); ecart += Math.pow(Math.max(0, lo[k] - l[k], l[k] - hi[k]) * ech[k], 2); l[k] = v; }
    ecart = Math.sqrt(ecart); if (ecart < 0.1 || ecart > 1) return null;
    l[h] = ax[h].y > 0 ? hi[h] : lo[h]; const q = new THREE.Vector3(...l).applyMatrix4(o.matrixWorld); if (q.y > p.y + 0.2 || q.y < p.y - 1.1) return null;
    SIT_RAY.set(new THREE.Vector3(q.x, q.y + 0.05, q.z), new THREE.Vector3(0, -1, 0)); SIT_RAY.near = 0; SIT_RAY.far = 0.5; const x = SIT_RAY.intersectObjects(ms, false)[0]; if (x) q.y = x.point.y;
    return q;
  }
  const SIT_TP = 12;   // m : une place assise plus loin que cela est un siege-teleporteur (on s'y assoit pour etre emmene ailleurs)
  function tpOf(o) {   // 1.16.30 : ou emmene le siege-teleporteur porte par cette partie ; null : rien sous l'arrivee
    const G = W.grid, q = new THREE.Quaternion(); if (!G) return null; o.updateWorldMatrix(true, false); o.getWorldQuaternion(q);
    for (const x of o.userData.sits.slice(0, 32)) {
      if (!x || !Array.isArray(x.p) || !Array.isArray(x.f) || x.p.length !== 3 || x.f.length !== 3 || ![...x.p, ...x.f].every(Number.isFinite) || Math.hypot(...x.p) <= SIT_TP) continue;
      const p = new THREE.Vector3(...x.p).applyQuaternion(q).add(o.getWorldPosition(new THREE.Vector3())), f = new THREE.Vector3(...x.f).applyQuaternion(q), g = G.ground(p.x, p.z, p.y + 2);
      if (g !== null ? g > p.y - 40 : G.pending && G.pending(p.x, p.z)) return { p, yaw: Math.hypot(f.x, f.z) > 0.05 ? Math.atan2(-f.x, -f.z) : W.yaw };   // 40 m : comme la fenetre Arrivees
    }
    return null;
  }
  function seatFind(n) {   // { p : point de l'assise, yaw, n, taken } ou null ; la place libre la plus proche du point clique ; { tp : arrivee, yaw } pour un siege-teleporteur
    const G = W.grid, pt = PICK.pt; if (!G || !pt || !n) return null;
    const top = isImportedNode(n) ? importedTop(n) : carryNodeOf(n) || n, q = new THREE.Quaternion(), L = [];
    top.updateWorldMatrix(true, true);
    top.traverse(o => {
      const a = o.userData && o.userData.sits; if (!Array.isArray(a) || !visibleUp(o)) return;
      for (const x of a.slice(0, 32)) {
        if (!x || !Array.isArray(x.p) || !Array.isArray(x.f) || x.p.length !== 3 || x.f.length !== 3 || ![...x.p, ...x.f].every(Number.isFinite)) continue;
        o.getWorldQuaternion(q); const p = new THREE.Vector3(...x.p).applyQuaternion(q).add(o.getWorldPosition(new THREE.Vector3())), f = new THREE.Vector3(...x.f).applyQuaternion(q);
        const yaw = Math.hypot(f.x, f.z) > 0.05 ? Math.atan2(-f.x, -f.z) : W.yaw;
        if (p.distanceTo(pt) > SIT_TP) { if (TPS.non.has(o)) continue; const g = G.ground(p.x, p.z, p.y + 2); if (g !== null ? g > p.y - 8 : G.pending && G.pending(p.x, p.z)) L.push({ p, tp: p.toArray(), yaw, taken: false }); continue; }   // sans sol a l'arrivee : ignoree
        { const h = seatHaut(top, p), q = Math.abs(h - p.y + 0.4) > 0.2 ? seatSur(o, p) : null; if (q) p.copy(q); else p.y = h; }
        L.push({ p, yaw, n: o, taken: seatTaken(p) });
      }
    });
    if (L.length) { L.sort((a, b) => !!a.tp - !!b.tp || a.taken - b.taken || a.p.distanceTo(pt) - b.p.distanceTo(pt)); return L[0]; }
    const p = pt.clone();
    if (PICK.up < 0.7) {   // clic sur le dossier ou un cote : une surface de l'objet juste devant ou juste derriere, la plus proche de 50 cm de haut
      const dx = pt.x - camera.position.x, dz = pt.z - camera.position.z, l = Math.hypot(dx, dz) || 1, b = nodeBox(top, new THREE.Box3()).expandByScalar(0.02); let ok = null, e = 9;
      for (const d of [0.25, -0.25, 0.45, -0.45]) { const x = pt.x + dx / l * d, z = pt.z + dz / l * d, g = G.ground(x, z, pt.y + 0.4); if (g === null || g < b.min.y + 0.07 || (g > pt.y + 0.25 && g > W.pos.y + 0.65) || !b.containsPoint(carryW.set(x, g, z))) continue; const q = Math.abs(g - W.pos.y - 0.5) + Math.abs(d) * 0.2; if (q < e) { e = q; ok = [x, g, z]; } }
      if (!ok) return seatLibre(n, pt); p.set(ok[0], ok[1], ok[2]);
    }
    const h = p.y - W.pos.y; if (h < 0.12 || h > 3) return seatLibre(n, pt);   // un sol, un tapis, un toit
    // dossier : le cote ou l'objet monte ; on lui tourne le dos. Sans dossier : face a celui qui s'assoit
    let bx = 0, bz = 0; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, x = Math.sin(a), z = Math.cos(a), w = G.wall(p.x, p.y + 0.35, p.z, x, z, 0.7); if (w) { bx += x * (0.8 - w.t); bz += z * (0.8 - w.t); } }
    const yaw = Math.hypot(bx, bz) > 0.15 ? Math.atan2(bx, bz) : Math.atan2(p.x - W.pos.x, p.z - W.pos.z);
    return { p, yaw, n: PICK.src && PICK.src.parent ? PICK.src : n, taken: seatTaken(p) };
  }
  // 1.16.48 : comme dans OpenSim, tout objet sert de siege : sans vraie place, l'avatar s'assoit au point clique : sur une surface a plat, face a l'endroit d'ou il vient ; contre une paroi, le dos a elle.
  // Le pave (clic long sur l'avatar) regle le reste
  function seatLibre(n, pt) {
    const f = (PICK.nr || new THREE.Vector3(0, 1, 0)).clone(), vx = W.pos.x - pt.x, vz = W.pos.z - pt.z; if (f.dot(carryW.copy(camera.position).sub(pt)) < 0) f.negate();
    const l = Math.hypot(f.x, f.z), mur = PICK.up < 0.7 && l > 0.05, p = pt.clone(); if (mur) { p.x += f.x / l * 0.25; p.z += f.z / l * 0.25; }
    return { p, yaw: mur ? Math.atan2(-f.x, -f.z) : Math.atan2(-vx, -vz), n: PICK.src && PICK.src.parent ? PICK.src : n, taken: seatTaken(p), libre: true };
  }
  // 1.16.81 : les fesses au milieu du siege, plus au bord. La surface est suivie dans le sens du regard, devant et derriere la place : s'il y a un dossier, le bassin va jusqu'a lui ; sans dossier, au milieu ;
  // siege profond (canape, lit) : au moins une longueur de cuisse derriere le bord. Une place deja reglee par le visiteur n'est pas touchee. Rend le nouveau point, ou null
  function seatMilieu(p, yaw) {
    const G = W.grid, k = P.myCm / 175, fx = -Math.sin(yaw), fz = -Math.cos(yaw), PAS = 0.02, N = 50, t0 = performance.now(); if (!G) return null;
    const grille = (x, z) => { const g = G.ground(x, z, p.y + 0.12); return g !== null && Math.abs(g - p.y) < 0.1; };
    const rayon = (x, z) => { SIT_RAY.set(new THREE.Vector3(x, p.y + 0.12, z), new THREE.Vector3(0, -1, 0)); SIT_RAY.near = 0; SIT_RAY.far = 0.22; return SIT_RAY.intersectObject(model, true).some(h => h.object.isMesh && visibleUp(h.object) && h.face && Math.abs(h.face.normal.clone().transformDirection(h.object.matrixWorld).y) > 0.5); };
    const pres = f => { for (const s of [0, -0.06, 0.06, -0.12, 0.12, -0.2, 0.2, -0.3, 0.3]) if (f(p.x + fx * s, p.z + fz * s)) return s; return null; };
    let sur = grille, s0 = pres(grille), pas = PAS; if (s0 === null) { sur = rayon; pas = 0.04; s0 = pres(rayon); if (s0 === null) return null; }   // objet sans collision
    const bord = d => { let s = s0, vide = 0; for (let i = 1; i <= N * PAS / pas; i++) { if (performance.now() - t0 > 200) return null; const x = s0 + d * i * pas; if (sur(p.x + fx * x, p.z + fz * x)) { s = x; vide = 0; } else if ((vide += pas) > 0.07) return s; } return null; };   // null : pas de bord a moins d'un metre ; joints entre les planches ignores
    const av = bord(1); if (av === null) return null; let ar = bord(-1), dos = false;
    for (const h of [0.15, 0.3]) { const w = G.wall(p.x + fx * s0, p.y + h, p.z + fz * s0, -fx, -fz, 1); if (w && (ar === null || s0 - w.t > ar - 0.12)) { ar = Math.max(ar === null ? -9 : ar, s0 - w.t); dos = true; } }
    const D = ar === null ? 9 : av - ar, E = 0.17 * k, C = 0.38 * k, a = av; let c = a;   // c : distance du bord avant a la place
    if (D < 0.1) return null;
    if (D <= 0.8 * Math.max(1, k)) c = dos ? Math.max(D / 2, Math.min(D - E, C + 0.04)) : Math.min(D / 2, C); else c = Math.min(Math.max(a, C), Math.max(C, D - E));
    const s = av - c; return Math.abs(s) < 0.01 || Math.abs(s) > 0.6 ? null : new THREE.Vector3(p.x + fx * s, p.y, p.z + fz * s);
  }
  function seatOn(n) {
    const s = seatFind(n); if (!s) return false;
    if (s.taken) { if (onCarry) onCarry('sittaken', ''); return false; }
    if (s.tp) { if (CARRY.node) carryDrop(false); if (onPick) onPick(null, 0, 0); return teleportTo(s.tp, s.yaw); }   // 1.16.14
    if (CARRY.node) carryDrop(false); const back = W.seat ? W.seat.back : { p: W.pos.clone(), yaw: W.yaw };
    if (W.fly) { W.fly = false; if (onFly) onFly(false); }
    s.n.updateWorldMatrix(true, false); const inv = new THREE.Matrix4().copy(s.n.matrixWorld).invert(), q = s.n.getWorldQuaternion(new THREE.Quaternion()).invert();
    W.seat = { n: s.n, l: s.p.clone().applyMatrix4(inv), d: new THREE.Vector3(-Math.sin(s.yaw), 0, -Math.cos(s.yaw)).applyQuaternion(q), yaw: s.yaw, p0: s.p.clone(), back };
    if (!s.libre && !ajLitTout()[ajNom(W.seat, false)]) { const m = seatMilieu(s.p, s.yaw); if (m) { const y = seatHaut(isImportedNode(s.n) ? importedTop(s.n) : carryNodeOf(s.n) || s.n, new THREE.Vector3(m.x, m.y + 0.4, m.z)); if (Math.abs(y - m.y) < 0.1) m.y = y; W.seat.l.copy(m).applyMatrix4(inv); W.seat.p0.copy(m); W.seat.m = true; } }   // 1.16.81
    ajOuvre(W.seat, false); W.keys.clear(); W.run.clear(); W.vy = 0; W.jumpReq = false; W.grounded = true; W.yaw = s.yaw + AJ.a; W.tyaw = s.yaw; W.pitch = 0;
    seatTick(); if (onCarry) onCarry('sit', ''); if (onPick) onPick(null, 0, 0); walkStep(0); dirty = true; return true;
  }
  function seatTick() {   // l'avatar suit son siege (balancoire, vehicule, objet deplace) ; faux si le siege n'est plus la
    const S = W.seat, o = S.n; let r = o; while (r.parent) r = r.parent; if (r !== scene || !visibleUp(o)) return false;
    o.updateWorldMatrix(true, false); const p = S.l.clone().applyMatrix4(o.matrixWorld); S.pb = p.clone(); ajPose(p, o); const f = S.d.clone().applyQuaternion(o.getWorldQuaternion(new THREE.Quaternion()));
    if (Math.hypot(f.x, f.z) > 0.05) { const y = Math.atan2(-f.x, -f.z), d = Math.atan2(Math.sin(y - S.yaw), Math.cos(y - S.yaw)); if (Math.abs(d) > 1e-5) { S.yaw = y; W.yaw += d; W.tyaw += d; dirty = true; } }
    if (Math.abs(p.x - W.pos.x) + Math.abs(p.y - SIT_H - W.pos.y) + Math.abs(p.z - W.pos.z) > 1e-6) { W.pos.set(p.x, p.y - SIT_H, p.z); dirty = true; } return true;
  }
  function seatOff(place) {   // debout ; place : a l'endroit d'avant s'il est encore a cote, sinon devant le siege
    const S = W.seat; if (!S) return; W.seat = null; AJ.open = false; dirty = true; if (!place || !W.grid) return;
    const p = S.pb || new THREE.Vector3(W.pos.x, W.pos.y + SIT_H, W.pos.z), b = S.back.p, G = W.grid;
    if (b.distanceTo(p) < 4 && p.distanceTo(S.p0) < 0.5) W.pos.copy(b);
    else { const x = p.x - Math.sin(S.yaw) * 0.7, z = p.z - Math.cos(S.yaw) * 0.7, g = G.ground(x, z, p.y + 0.3); W.pos.set(x, g === null ? p.y : g, z); }
    W.vy = 0; W.grounded = true; W.jumpReq = false; PICK.x = W.pos.x; PICK.z = W.pos.z;
  }
  // action d'un bouton du menu (take, drive, drop, leave, near) sur l'objet clique ; rend le nouvel etat (pour redessiner la bulle) ou null
  function importedTop(node) { if (node && node.userData && node.userData.importedRoot) return node.userData.importedRoot; var t = node, top = null; while (t) { if (t.userData && t.userData.imported) top = t; t = t.parent; } return top || node; } // 1.15.176 : remonte au groupe importe entier
  function isImportedTop(node) { var t = node; while (t) { if (t.userData && t.userData.imported) return true; t = t.parent; } return false; } // 1.15.153 : vrai si node ou un parent est importe
  function pickAct(act) {
    // 1.16.59 : reglages de la porte et du vehicule : une fenetre a part, qui reste quand l'avatar s'eloigne ou que la bulle se ferme : ses boutons visent toujours son objet
    { const u = act.startsWith('door:') ? PORTE_UI : act.startsWith('pil:') ? PIL_UI : act.startsWith('dan:') ? DAN_UI : null; if (u && u !== PICK.node) { PICK.node = u; PICK.terr = false; } }
    let n = PICK.node; if (act === 'pil:try') act = 'drive';   // 1.16.49
    if (!walking || zoneEditor || !model || !n) return null;
    const s = carryState(n, PICK.terr);
    if (!s) return null;
    if (djBloque() && ['ghost', 'solid'].includes(act)) { if (onCarry) onCarry('noedit', ''); return s; }   // 1.16.89
    if (!editOK() && !danOrbe(n) && ['take', 'delete', 'restore', 'flip', 'pivot', 'tilt', 'roll', 'straight'].includes(act)) { if (onCarry) onCarry('noedit', ''); return s; }
    if (!driveOK() && act === 'drive') { if (onCarry) onCarry('nodrive', ''); return s; }   // 1.15.246
    const g = grpOf(n), each = (nom, L, fn) => { if (L.length < 2) return L.length ? fn(L[0]) : false; QUIET = true; let ok = false; try { regridBatch(() => { for (const q of L) if (fn(q)) ok = true; }); } finally { QUIET = false; } if (ok && nom && onCarry) onCarry(nom, grpName(L.length)); return ok; };   // 1.15.289 : la meme action sur chaque partie du groupe
    if (act === 'add') { ADD = !ADD; }
    else if (act === 'grow') { if (!CARRY.node) { grpGrow(); n = PICK.node = GROUP[0] || n; } }
    else if (act === 'fine') { FINE = !FINE; ADD = false; if (!CARRY.node) GROUP = []; if (PICK.hit && !CARRY.node) { PICK.node = carryNodeFine(PICK.src || PICK.hit); n = PICK.node; PICK.terr = isTerrainObj(PICK.src || PICK.hit, n); if (FINE && !PICK.terr) GROUP = [n]; } }   // 1.15.129 : bascule Element, sans changer l'objet porte
    else if (act === 'flip') { if (PICK.node) { (isImportedNode(PICK.node) ? importedTop(PICK.node).rotateOnWorldAxis(new THREE.Vector3(1,0,0), Math.PI) : PICK.node.rotateX(Math.PI)); { try { regridRef(objRef(PICK.node)); } catch(e){} } dirty = true;   /* 1.15.186 : tuiles comprises (regridRef) */ } } /* 1.15.145 : Retourner importe 180 X, pour City-Egg a l'envers */ /* 1.15.160 flip monde pour importe */
    else if (act === 'pivot') { if (PICK.node) { (isImportedNode(PICK.node) ? importedTop(PICK.node).rotateOnWorldAxis(new THREE.Vector3(0,1,0), Math.PI / 2) : PICK.node.rotateY(Math.PI / 2)); { try { regridRef(objRef(PICK.node)); } catch(e){} } dirty = true;   /* 1.15.186 : tuiles comprises (regridRef) */ } } /* 1.15.145 : Pivoter importe 90 Y */ /* 1.15.160 pivot monde pour importe */
    else if (act === 'tilt') { if (PICK.node) { const _t = (typeof isImportedNode === 'function' && isImportedNode(PICK.node)) ? importedTop(PICK.node) : PICK.node; _t.rotateOnWorldAxis(new THREE.Vector3(1,0,0), Math.PI / 2); { try { regridRef(objRef(PICK.node)); } catch(e){} } dirty = true;   /* 1.15.186 : tuiles comprises (regridRef) */ } } /* 1.15.161 Basculer 90 X monde, redresse oeuf */
    else if (act === 'roll') { if (PICK.node) { const _t = (typeof isImportedNode === 'function' && isImportedNode(PICK.node)) ? importedTop(PICK.node) : PICK.node; _t.rotateOnWorldAxis(new THREE.Vector3(0,0,1), Math.PI / 2); { try { regridRef(objRef(PICK.node)); } catch(e){} } dirty = true;   /* 1.15.186 : tuiles comprises (regridRef) */ } } /* 1.15.161 Rouler 90 Z monde */
    else if (act === 'straight') { if (PICK.node) { const _t = (typeof isImportedNode === 'function' && isImportedNode(PICK.node)) ? importedTop(PICK.node) : PICK.node; const _pq = new THREE.Quaternion(); if (_t.parent) _t.parent.getWorldQuaternion(_pq); _t.quaternion.copy(_pq.invert()); _t.updateMatrix(); _t.updateMatrixWorld(true); { try { regridRef(objRef(PICK.node)); } catch(e){} } dirty = true;   /* 1.15.186 : tuiles comprises (regridRef) */ } } /* 1.15.161 Redresser Y-up monde en 1 clic */
    else if ((act === 'ghost' || act === 'solid') && (s.state === 'ok' || s.state === 'held' || s.state === 'far')) { const w = act === 'solid' || s.ghost ? 'solid' : 'ghost'; if (g.length < 2) ghostToggle(n, w); else each(w, g, q => (forceCollide(q) === (w === 'ghost' ? 'none' : 'all') ? false : ghostToggle(q, w))); }   // 1.15.184 ; 1.15.262
    else if ((act === 'door' || act.startsWith('door:')) && (s.state === 'ok' || s.state === 'far')) { PIL_UI = DAN_UI = null; porteAct(n, g, act); }   // 1.16.5
    else if ((act === 'pil' || act.startsWith('pil:')) && (s.state === 'ok' || s.state === 'far')) { DAN_UI = null; pilAct(n, act); }   // 1.16.49
    else if ((act === 'dan' || act.startsWith('dan:')) && (s.state === 'ok' || s.state === 'far')) danAct(n, act);   // 1.16.77
    else if (act === 'sit' && (s.state === 'ok' || s.state === 'far')) seatOn(n);   // 1.16.10
    else if (act === 'leave') { if (s.state === 'driving') driveStop(); }
    else if (act === 'precis' && s.state === 'held') { CARRY.precise = !CARRY.precise; }   // 1.15.126 : bascule precis
    else if (act === 'delete' && (s.state === 'ok' || s.state === 'held')) { if (g.length > 1 && CARRY.node) carryDrop(false); if (each('delete', g, q => deleteNode(q))) s.state = 'deleted'; }   // 1.15.178 : menu Restaurer seulement après succès
    else if (act === 'restore' && s.state === 'deleted') { each('', g.filter(q => DELETED.has(objRef(q))), q => restoreDeleted(objRef(q))); }   // 1.15.128 : restaure
    else if (act === 'drop') { if (s.state === 'held') carryDrop(false); }
    else if (act === 'drive' && s.state === 'held') driveToggle();
    else if ((act === 'take' || act === 'drive') && s.state === 'ok') { if (CARRY.node) carryDrop(false); CARRY_FOR_DRIVE = act === 'drive'; let _ok = false; try { _ok = carryTake(n, false, g.length > 1 ? g : null); } finally { CARRY_FOR_DRIVE = false; } if (_ok && act === 'drive') driveToggle(); }
    else if (act === 'near' && s.state === 'far') carryNear(n);
    PICK.x = W.pos.x; PICK.z = W.pos.z; selDraw();
    return carryState(n, PICK.terr);
  }
  // 1.15.120 : ecrivain GLB minimal integre, sans GLTFExporter.js (pas de fichier a copier)
  // 1.15.133 : writeGLB dedup - ne bake plus la matrice monde dans les sommets, exporte les noeuds avec TRS, partage geometrie / materiau / image par contenu. 24721 materiaux -> 78.
  // 1.15.134 : writeGLB multi-mat - un mesh a plusieurs materiaux sort avec chaque groupe / sa texture, pas seulement le premier. Sinon prim boîte 6 faces -> tout noir, lionne perdue.
  // 1.15.280 : ce qui fait vivre une partie suit l'export (avant : perdu, un buisson souple devenait immobile et solide) : extras.flexi, phantom et texts du noeud de la partie,
  // material.extras.texAnim, et le noeud des objets qui tournent (extras.spin, un noeud parent dans le fichier). importGLBFromFile les relit (animBind)
  function partNode(o) {   // noeud de la partie : le mesh lui-meme, ou son parent s'il n'en est qu'une matiere (primitive : ni nom d'origine, ni transformation)
    const p = o.parent, u = o.userData;
    return p && !p.isMesh && !u.name && !u.flexi && !u.texts && typeof u.phantom !== 'boolean' && o.position.lengthSq() === 0 && Math.abs(o.quaternion.w) === 1 && p.userData ? p : o;
  }
  function animBind(root) {
    root.traverse(o => { if (o.isMesh) for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m && m.userData && m.userData.texAnim) texAnimAdd(o, m); });
    spinBind(root); flexBind(root); ftBind(root); dirty = true;
  }
  // 1.15.283 : comp : geometrie compressee (EXT_meshopt_compression, lue par toutes les pages), textures opaques en JPEG ; memes noeuds, noms, extras et matieres.
  // Positions et UV gardent 15 bits de precision, normales 8 bits, comme les tuiles compressees par gltfpack. L'encodeur n'est lance qu'au premier export compresse.
  let MENC = null;
  async function meshEncoder() {
    if (!MENC) MENC = (() => {
/*__MESHOPT_ENCODER__*/
      return MeshoptEncoder;
    })();
    if (!MENC.supported) return null;
    await MENC.ready;
    return MENC;
  }
  const exportComp = () => cfg.exportCompress !== false;
  // 1.16.33 : teinte du fichier d'une matiere : une lampe allumee ou un objet lumineux est mis au noir par la page, sa vraie couleur est gardee a cote. Avant, toute matiere a texture sortait en blanc :
  // une carrosserie noire (texture claire, teinte noire) redevenait blanche a l'import
  function matTeinte(m) { for (const l of [oarBrightM, oarGlow]) for (const e of l) if (e.m === m) return e.c0; return m.color || null; }
  async function writeGLB(root, ox, oy, oz, comp, plus) {   // plus : { scene, asset } : extras de la scene et de l'en-tete (1.16.32 : vehicule)
    const enc3 = comp ? await meshEncoder().catch(e => { console.log('[export] encodeur', e); return null; }) : null;
    const items = [], dits = new Set();
    root.updateMatrixWorld(true);
    ox = ox || 0; oy = oy || 0; oz = oz || 0;
    const m4 = new THREE.Matrix4();
    const q1 = new THREE.Quaternion(); const p1 = new THREE.Vector3(); const s1 = new THREE.Vector3();
    const rootInv = new THREE.Matrix4().copy(root.matrixWorld).invert();
    const cache = o => { for (let q = o; q && q !== root; q = q.parent) if (!q.visible) return true; return false; };   // 1.16.56 : une partie effacee cache son groupe, pas ses maillages : elle revenait dans le fichier
    root.traverse(o => {
      if (!o.isMesh || !o.visible || cache(o)) return;
      const _mats = Array.isArray(o.material) ? o.material : [o.material];
      if (_mats.length && _mats.every(m => m && m.transparent && m.opacity === 0)) return;
      const g = flexGeo(o);   // 1.15.261 : prim souple : droite, comme dans le fichier
      if (!g || !g.attributes || !g.attributes.position) return;
      const posA = g.attributes.position; const norA = g.attributes.normal; const uvA = g.attributes.uv;
      const cnt = posA.count;
      const idxSrc = g.index ? g.index : null;
      // Groupes : un groupe = {start, count, materialIndex} sur les indices. Sans groupes -> un seul groupe tout le mesh.
      let groups = null;
      if (g.groups && g.groups.length) groups = g.groups;
      else if (idxSrc) groups = [{ start: 0, count: idxSrc.count, materialIndex: 0 }];
      else groups = [{ start: 0, count: cnt, materialIndex: 0 }];
      m4.copy(o.matrixWorld).premultiply(rootInv);
      const nd = partNode(o), ex = {};   // 1.15.280
      if (nd.userData.flexi) ex.flexi = nd.userData.flexi;
      if (isPhantomNode(o)) ex.phantom = true;
      if (Array.isArray(nd.userData.texts) && !dits.has(nd)) { dits.add(nd); ex.texts = nd.userData.texts; }
      let tour = null;
      for (let q = o; q && q !== root; q = q.parent) if ((Array.isArray(q.userData.spin) && q.userData.spin.length === 3) || q.userData.porteX) { tour = q; break; }   // 1.16.55 : battant de porte aussi
      if (tour) m4.copy(o.matrixWorld).premultiply(new THREE.Matrix4().copy(tour.matrixWorld).invert());
      m4.decompose(p1, q1, s1);
      if (!tour) { p1.x -= ox; p1.y -= oy; p1.z -= oz; }
      const trs = { p: [p1.x, p1.y, p1.z], q: [q1.x, q1.y, q1.z, q1.w], s: [s1.x, s1.y, s1.z] };
      for (const gr of groups) {
        const mat = _mats[gr.materialIndex] || _mats[0] || null;
        if (mat && mat.transparent && mat.opacity === 0) continue;
        const start = gr.start || 0; const count = gr.count !== undefined ? gr.count : (idxSrc ? idxSrc.count - start : cnt - start);
        const used = new Map(); const order = [];
        if (idxSrc) { for (let i = start; i < start + count && i < idxSrc.count; i++) { const oi = idxSrc.getX(i); if (!used.has(oi)) { used.set(oi, order.length); order.push(oi); } } } else { for (let i = start; i < start + count && i < cnt; i++) { used.set(i, i); order.push(i); } }
        if (!order.length) continue;
        const ncnt = order.length;
        const pos = new Float32Array(ncnt * 3); const nor = new Float32Array(ncnt * 3);
        for (let j = 0; j < ncnt; j++) { const i = order[j]; pos[j * 3] = posA.getX(i); pos[j * 3 + 1] = posA.getY(i); pos[j * 3 + 2] = posA.getZ(i); if (norA) { const nx = norA.getX(i), ny = norA.getY(i), nz = norA.getZ(i), nl = Math.hypot(nx, ny, nz) || 1; nor[j * 3] = nx / nl; nor[j * 3 + 1] = ny / nl; nor[j * 3 + 2] = nz / nl; } }   // 1.15.185 : normales de longueur 1 (glTF ; l'œuf exporte avait 0,5)
        let uv = null; if (uvA) { uv = new Float32Array(ncnt * 2); for (let j = 0; j < ncnt; j++) { const i = order[j]; uv[j * 2] = uvA.getX(i); uv[j * 2 + 1] = uvA.getY(i); } }
        let idx = null; if (idxSrc) { idx = new Uint32Array(count); for (let i = 0; i < count; i++) idx[i] = used.get(idxSrc.getX(start + i)); } else { idx = new Uint32Array(ncnt); for (let i = 0; i < ncnt; i++) idx[i] = i; }
        let col = [1, 1, 1, 1]; let metallic = 0; let roughness = 0.9;
        if (mat) { const c = matTeinte(mat); if (c) col = [c.r, c.g, c.b, mat.opacity !== undefined ? mat.opacity : 1]; if (mat.metalness !== undefined) metallic = mat.metalness; if (mat.roughness !== undefined) roughness = mat.roughness; }
        // 1.15.136 log lisible + emissive + COLOR_0
        const _hasColAttr = !!(g && g.attributes && g.attributes.color);
        const _hasEmiMap = !!(mat && mat.emissiveMap && mat.emissiveMap.image);
        const _emi = (mat && mat.emissive) ? mat.emissive.getHexString() : 'none';
        const _emiI = (mat && mat.emissiveIntensity !== undefined) ? mat.emissiveIntensity : 1;
        if (mat && mat.map && mat.map.image) { if (_hasColAttr || _emi !== '000000') console.log('[export] mat', o.name, 'col', col.join(','), 'map', true, 'img', mat.map.image.width + 'x' + mat.map.image.height, 'emi', _emi, 'emiI', _emiI, 'emiMap', _hasEmiMap, 'metal', metallic, 'rough', roughness, 'COLOR_0', _hasColAttr); if (mat.emissiveMap && Math.max(col[0], col[1], col[2]) < 0.001) col = [1, 1, 1, col[3]]; } else if (mat) { console.log('[export] mat no-map', o.name, 'col', col.join(','), 'emi', _emi, 'emiI', _emiI, 'metal', metallic, 'rough', roughness, 'COLOR_0', _hasColAttr, 'op', mat.opacity, 'transp', !!mat.transparent); }
        let colAttr = null; if (g.attributes.color) { colAttr = new Float32Array(ncnt * 3); for (let j = 0; j < ncnt; j++) { const i = order[j]; colAttr[j * 3] = g.attributes.color.getX(i); colAttr[j * 3 + 1] = g.attributes.color.getY(i); colAttr[j * 3 + 2] = g.attributes.color.getZ(i); } }
        const _emiI2 = (mat && mat.emissiveIntensity !== undefined) ? mat.emissiveIntensity : 1;
      const _emiF = (mat && mat.emissive) ? [mat.emissive.r * _emiI2, mat.emissive.g * _emiI2, mat.emissive.b * _emiI2] : [0, 0, 0];
      const _emiMap = (mat && mat.emissiveMap) ? mat.emissiveMap : null;
        items.push({ deux: !!mat && mat.side === THREE.DoubleSide, pos: pos, nor: norA ? nor : null, uv: uv, idx: idx, col: col, metallic: metallic, roughness: roughness, name: o.name || '', map: mat ? mat.map : null, pbr: mat ? { mr: mat.metalnessMap || mat.roughnessMap || null, nm: mat.normalMap || null, ns: mat.normalScale ? Math.abs(mat.normalScale.x) : 1, ao: mat.aoMap || null, as: mat.aoMapIntensity !== undefined ? mat.aoMapIntensity : 1 } : {}, anim: mat && mat.userData && mat.userData.texAnim ? (TA.byMat.get(mat) || {}) : null, transparent: mat ? !!(mat.transparent || (mat.userData && mat.userData.blendOrig)) : false, opacity: mat && mat.opacity !== undefined ? mat.opacity : 1, alphaTest: mat && mat.alphaTest !== undefined ? (mat.userData && mat.userData.blendOrig ? mat.userData.blendOrig.a : mat.alphaTest) : 0, emissive: _emiF, emissiveMap: _emiMap, colAttr: colAttr, trs: trs, ex: ex, tour: tour, texAnim: mat && mat.userData ? mat.userData.texAnim : undefined });
      }
    });

    if (!items.length) return null;
    const imgBytes = new Map(), donnees = new Set();   // 1.17.4 : reliefs, metal, rugosite et ombres suivent (avant : perdus, tout l'objet devenait metallique) ; ce sont des mesures, le JPEG les abimerait
    for (const it of items) for (const tp of [it.pbr.mr, it.pbr.nm, it.pbr.ao]) if (tp && tp.image) donnees.add(tp.image);
    for (const it of items) {
      for (const tp of [it.map, it.emissiveMap, it.pbr.mr, it.pbr.nm, it.pbr.ao]) { if (!tp || !tp.image) continue;
      const img = tp.image;
      if (imgBytes.has(img)) continue;
      try {
        const w = img.width || img.videoWidth || 1; const h = img.height || img.videoHeight || 1;
        const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
        const ctx = cv.getContext('2d'); ctx.drawImage(img, 0, 0, w, h);
        let blob = await new Promise(res => cv.toBlob(res, 'image/png'));
        if (!blob) continue;
        if (enc3 && !donnees.has(img)) {   // 1.15.283 : image sans aucun pixel transparent : JPEG s'il est plus leger
          const px = ctx.getImageData(0, 0, w, h).data; let plein = true;
          for (let k = 3; k < px.length; k += 4) if (px[k] !== 255) { plein = false; break; }
          const jpg = plein ? await new Promise(res => cv.toBlob(res, 'image/jpeg', 0.92)) : null;
          if (jpg && jpg.type === 'image/jpeg' && jpg.size < blob.size) blob = jpg;
        }
        const ab = await blob.arrayBuffer();
        imgBytes.set(img, { u8: new Uint8Array(ab), mime: blob.type || 'image/png' });
      } catch (e) { console.log('[export] texture skipped', e); } }
    }
    const matMap = new Map(); const materials = []; const texMap = new Map(); const images = []; const textures = []; const samplers = [{ magFilter: 9729, minFilter: 9987, wrapS: 10497, wrapT: 10497 }];
    function texIndexFor(tp) {
      if (!tp || !tp.image || !imgBytes.has(tp.image)) return -1;
      const img = tp.image;
      if (texMap.has(img)) return texMap.get(img);
      const idx = textures.length;
      texMap.set(img, idx);
      textures.push({ sampler: 0, source: -1, _tb: imgBytes.get(img).u8, _mt: imgBytes.get(img).mime });
      return idx;
    }
    // 1.17.4 : repetition, decalage et rotation de l'image (KHR_texture_transform), sinon une image repetee revenait en un seul exemplaire ; texture animee : ceux d'avant l'animation
    let place = false;
    function texRef(tp, anim) {
      const i = texIndexFor(tp); if (i < 0 || (tp.channel || 0) !== 0) return null;
      const b = anim ? anim.b : { ox: tp.offset.x, oy: tp.offset.y, rx: tp.repeat.x, ry: tp.repeat.y, rot: tp.rotation }, r = { index: i };
      if (b && tp.center.x === 0 && tp.center.y === 0 && (b.ox || b.oy || b.rot || b.rx !== 1 || b.ry !== 1)) { place = true; r.extensions = { KHR_texture_transform: { offset: [b.ox, b.oy], rotation: b.rot, scale: [b.rx, b.ry] } }; }
      return r;
    }
    const binParts = []; let binLen = 0;
    function pushArr(u8) { while (binLen % 4) { binParts.push(new Uint8Array([0])); binLen += 1; } const off = binLen; binParts.push(u8); binLen += u8.byteLength; return off; }
    const bufferViews = []; const accessors = [];
    let fall = 0;   // taille du tampon decompresse (buffers[1], sans donnees dans le fichier)
    function addPack(u8, count, stride, mode, filter, target) {
      const z = enc3.encodeGltfBuffer(u8, count, stride, mode, 0), off = pushArr(z), x = { buffer: 0, byteOffset: off, byteLength: z.byteLength, byteStride: stride, count: count, mode: mode };
      if (filter) x.filter = filter;
      const bv = { buffer: 1, byteOffset: fall, byteLength: count * stride, target: target, extensions: { EXT_meshopt_compression: x } };
      if (mode === 'ATTRIBUTES') bv.byteStride = stride;
      fall += (count * stride + 3) & ~3; bufferViews.push(bv); return bufferViews.length - 1;
    }
    function packGeo(it) {   // sommets et triangles ranges pour la compression, puis chaque attribut ; un nombre invalide (NaN) devient 0
      const n = it.pos.length / 3, ix = it.idx.slice(), [remap, nu] = enc3.reorderMesh(ix, true, true), b8 = a => new Uint8Array(a.buffer, a.byteOffset, a.byteLength);
      const ranger = (a, k, kk) => { const r = new Float32Array(nu * kk); for (let i = 0; i < n; i++) { const d = remap[i]; if (d === 0xFFFFFFFF || d >= nu) continue; for (let c = 0; c < k; c++) { const v = a[i * k + c]; r[d * kk + c] = Number.isFinite(v) ? v : 0; } } return r; };
      const at = { count: nu };
      at.pos = addPack(enc3.encodeFilterExp(b8(ranger(it.pos, 3, 3)), nu, 12, 15, 'SharedVector'), nu, 12, 'ATTRIBUTES', 'EXPONENTIAL', 34962);
      if (it.nor) at.nor = addPack(enc3.encodeFilterOct(b8(ranger(it.nor, 3, 4)), nu, 4, 8), nu, 4, 'ATTRIBUTES', 'OCTAHEDRAL', 34962);
      if (it.uv) at.uv = addPack(enc3.encodeFilterExp(b8(ranger(it.uv, 2, 2)), nu, 8, 15, 'Separate'), nu, 8, 'ATTRIBUTES', 'EXPONENTIAL', 34962);
      if (it.colAttr) at.col = addPack(b8(ranger(it.colAttr, 3, 3)), nu, 12, 'ATTRIBUTES', '', 34962);
      const petit = nu <= 65535, ii = petit ? new Uint16Array(ix) : ix;
      at.idx = addPack(b8(ii), ix.length, petit ? 2 : 4, 'TRIANGLES', '', 34963); at.comp = petit ? 5123 : 5125;
      return at;
    }
    function addView(arr, target) { const off = pushArr(new Uint8Array(arr.buffer, arr.byteOffset, arr.byteLength)); const bv = { buffer: 0, byteOffset: off, byteLength: arr.byteLength }; if (target) bv.target = target; bufferViews.push(bv); return bufferViews.length - 1; }
    function addAcc(view, comp, count, type, mn, mx) { accessors.push({ bufferView: view, componentType: comp, count: count, type: type, min: mn, max: mx }); return accessors.length - 1; }
    for (const it of items) {
      const ti = texRef(it.map, it.anim), ei = texRef(it.emissiveMap, it.emissiveMap === it.map ? it.anim : null), P = it.pbr, mr = texRef(P.mr), nm = texRef(P.nm), ao = texRef(P.ao);
      const key = it.col.join(',') + '|' + it.metallic + '|' + it.roughness + '|' + (it.transparent ? 1 : 0) + '|' + it.opacity + '|' + it.alphaTest + '|' + JSON.stringify([ti, ei, mr, nm, nm && P.ns, ao, ao && P.as]) + '|' + (it.emissive ? it.emissive.join(',') : '0,0,0') + (it.texAnim ? '|' + JSON.stringify(it.texAnim) : '') + (it.deux ? '|2' : '');
      it._matKey = key;
      if (!matMap.has(key)) {
        const pbr = { baseColorFactor: it.col, metallicFactor: it.metallic, roughnessFactor: it.roughness };
        if (ti) pbr.baseColorTexture = ti; if (mr) pbr.metallicRoughnessTexture = mr;
        const mDef = { name: it.name, pbrMetallicRoughness: pbr }; if (it.emissive && (it.emissive[0] > 0.001 || it.emissive[1] > 0.001 || it.emissive[2] > 0.001)) mDef.emissiveFactor = it.emissive; if (ei) mDef.emissiveTexture = ei; else if (it.emissiveMap && it.emissive) { mDef.emissiveFactor = [0, 0, 0]; }
        if (it.alphaTest > 0) { mDef.alphaMode = 'MASK'; mDef.alphaCutoff = it.alphaTest; } else if (it.transparent || it.opacity < 1) { mDef.alphaMode = 'BLEND'; }
        if (nm) mDef.normalTexture = Object.assign(P.ns !== 1 ? { scale: P.ns } : {}, nm); if (ao) mDef.occlusionTexture = Object.assign(P.as !== 1 ? { strength: P.as } : {}, ao);
        if (it.deux) mDef.doubleSided = true;   // 1.16.33
        if (it.texAnim) mDef.extras = { texAnim: it.texAnim };   // 1.15.280
        matMap.set(key, materials.length); materials.push(mDef);
      }
      it._matIdx = matMap.get(key);
    }
    for (const tx of textures) { const iv2 = addView(tx._tb, null); images.push({ bufferView: iv2, mimeType: tx._mt }); delete tx._mt; tx.source = images.length - 1; delete tx._tb; }
    const geoMap = new Map(); const meshDefs = []; const nodes = [], haut = [], tours = new Map(), sonsP = [];
    // 1.15.280 : objet qui tourne : un noeud a son origine ; l'axe est dans le repere du parent, ici la racine du fichier ; 1.16.55 : battant de porte aussi, et l'un dans l'autre
    const garde = q0 => {
      let t = tours.get(q0); if (t) return t;
      let par = q0.parent; while (par && par !== root && !(Array.isArray(par.userData.spin) && par.userData.spin.length === 3) && !par.userData.porteX) par = par.parent; if (q0 === root || par === root) par = null;
      const base = par || root, rq = new THREE.Quaternion(), px = q0.userData.porteX, ex = {};
      m4.copy(base.matrixWorld).invert().multiply(q0.matrixWorld).decompose(p1, q1, s1); if (!par) { p1.x -= ox; p1.y -= oy; p1.z -= oz; }
      t = { name: q0.name || (px ? 'porte' : 'spin'), translation: p1.toArray(), rotation: [q1.x, q1.y, q1.z, q1.w], scale: s1.toArray(), extras: ex, children: [] };
      if (Array.isArray(q0.userData.spin) && q0.userData.spin.length === 3) { const ax = new THREE.Vector3().fromArray(q0.userData.spin); if (q0.parent) ax.applyQuaternion(q0.parent.getWorldQuaternion(rq)); ax.applyQuaternion(base.getWorldQuaternion(rq).invert()); ex.spin = ax.toArray(); }
      if (px) {   // le trajet est en unites du parent du battant : celui du fichier n'a pas forcement son echelle
        const x = JSON.parse(JSON.stringify(px.x)), k = px.e / (base.getWorldScale(new THREE.Vector3()).x || 1);
        if (x.m) { x.m.c = x.m.c.map(v => v * k); x.m.s = x.m.s.map(r => [r[0], r[1] * k, r[2] * k, r[3] * k, r[4], r[5], r[6], r[7]]); } sonsP.push([t, x]);
      }
      tours.set(q0, t); nodes.push(t); const i = nodes.length - 1; if (par) garde(par).children.push(i); else haut.push(i); return t;
    };
    for (const it of items) {
      let h = it.pos.length + '|' + it.idx.length + '|';
      for (let k = 0; k < Math.min(it.pos.length, 60); k += 3) h += it.pos[k].toFixed(4) + ',' + it.pos[k + 1].toFixed(4) + ',' + it.pos[k + 2].toFixed(4) + ';';
      for (let k = 0; k < Math.min(it.idx.length, 30); k++) h += it.idx[k] + ',';
      h += '|' + (it.uv ? it.uv.length : 0) + '|' + (it.nor ? 1 : 0) + '|' + (it.colAttr ? 1 : 0);
      let chk = 0; for (let k = 0; k < it.pos.length; k += 7) chk = (chk * 31 + Math.round(it.pos[k] * 1000)) | 0; h += '|chk' + chk;
      h += '|mat' + it._matIdx;
      it._geoKey = h;
      if (!geoMap.has(h)) {
        let mn = [1e9, 1e9, 1e9]; let mx = [-1e9, -1e9, -1e9];
        for (let i = 0; i < it.pos.length; i += 3) { for (let k = 0; k < 3; k++) { if (it.pos[i + k] < mn[k]) mn[k] = it.pos[i + k]; if (it.pos[i + k] > mx[k]) mx[k] = it.pos[i + k]; } }
        const attrs = {}; let ia;
        if (enc3 && it.idx.length && it.idx.length % 3 === 0) {   // 1.15.283
          const z = packGeo(it), n = z.count;
          attrs.POSITION = addAcc(z.pos, 5126, n, 'VEC3', mn, mx);
          if (it.nor) { attrs.NORMAL = addAcc(z.nor, 5120, n, 'VEC3'); accessors[attrs.NORMAL].normalized = true; }
          if (it.uv) attrs.TEXCOORD_0 = addAcc(z.uv, 5126, n, 'VEC2');
          if (it.colAttr) attrs.COLOR_0 = addAcc(z.col, 5126, n, 'VEC3');
          ia = addAcc(z.idx, z.comp, it.idx.length, 'SCALAR');
        } else {
          const pv = addView(it.pos, 34962); const pa = addAcc(pv, 5126, it.pos.length / 3, 'VEC3', mn, mx);
          attrs.POSITION = pa;
          if (it.nor) { const nv = addView(it.nor, 34962); const na = addAcc(nv, 5126, it.nor.length / 3, 'VEC3', [-1, -1, -1], [1, 1, 1]); attrs.NORMAL = na; }
          if (it.uv) { const uvv = addView(it.uv, 34962); const uva = addAcc(uvv, 5126, it.uv.length / 2, 'VEC2', [0, 0], [1, 1]); attrs.TEXCOORD_0 = uva; }
          if (it.colAttr) { const cv = addView(it.colAttr, 34962); const ca = addAcc(cv, 5126, it.colAttr.length / 3, 'VEC3', [0, 0, 0], [1, 1, 1]); attrs.COLOR_0 = ca; }
          const iv = addView(it.idx, 34963); ia = addAcc(iv, 5125, it.idx.length, 'SCALAR', [0], [it.idx.reduce((q, v) => v > q ? v : q, 0)]);
        }
        geoMap.set(h, meshDefs.length);
        meshDefs.push({ name: it.name, primitives: [{ attributes: attrs, indices: ia, material: it._matIdx }] });
      }
      it._meshIdx = geoMap.get(h);
      const def = { mesh: it._meshIdx, name: it.name, translation: it.trs.p, rotation: it.trs.q, scale: it.trs.s };
      if (Object.keys(it.ex).length) def.extras = it.ex;
      nodes.push(def);
      if (!it.tour) { haut.push(nodes.length - 1); continue; }
      const ni = nodes.length - 1; garde(it.tour).children.push(ni);
    }
    const json = { asset: { version: '2.0', generator: 'Web_3D export' }, scene: 0, scenes: [{ nodes: haut }], nodes: nodes, meshes: meshDefs, materials: materials, accessors: accessors, bufferViews: bufferViews, buffers: [{ byteLength: binLen }], images: images, textures: textures, samplers: samplers };
    if (plus && plus.scene) json.scenes[0].extras = plus.scene; if (plus && plus.asset) json.asset.extras = Object.assign({}, plus.asset);
    for (const [n, x] of sonsP) doorExtras(json, n, x);   // 1.16.55
    if (fall) {
      json.buffers.push({ byteLength: fall, extensions: { EXT_meshopt_compression: { fallback: true } } });
      json.extensionsUsed = ['EXT_meshopt_compression', 'KHR_mesh_quantization']; json.extensionsRequired = json.extensionsUsed.slice();
    }
    if (place) json.extensionsUsed = (json.extensionsUsed || []).concat('KHR_texture_transform');
    const enc = new TextEncoder(); const jBytes = enc.encode(JSON.stringify(json));
    const jPad = (4 - (jBytes.length % 4)) % 4; const bPad = (4 - (binLen % 4)) % 4;
    const total = 12 + 8 + jBytes.length + jPad + 8 + binLen + bPad;
    const out = new Uint8Array(total); const dv = new DataView(out.buffer);
    dv.setUint32(0, 0x46546C67, true); dv.setUint32(4, 2, true); dv.setUint32(8, total, true);
    dv.setUint32(12, jBytes.length + jPad, true); dv.setUint32(16, 0x4E4F534A, true);
    out.set(jBytes, 20); for (let i = 0; i < jPad; i++) out[20 + jBytes.length + i] = 32;
    const bOff = 20 + jBytes.length + jPad; dv.setUint32(bOff, binLen + bPad, true); dv.setUint32(bOff + 4, 0x004E4942, true);
    let p = bOff + 8; for (const part of binParts) { out.set(part, p); p += part.byteLength; }
    return out.buffer;
  }
  // 1.15.125 : boîte sur les sommets utilises seulement (sommets partages, convoar)
  function usedBox(root) {
    const box = new THREE.Box3();
    const v = new THREE.Vector3();
    root.updateWorldMatrix(true, true);
    root.traverseVisible(o => {
      if (!o.isMesh) return;
      const _mats = Array.isArray(o.material) ? o.material : [o.material];
      if (_mats.length && _mats.every(m => m && m.transparent && m.opacity === 0)) return;
      const g = flexGeo(o);   // 1.15.261
      if (!g || !g.attributes || !g.attributes.position) return;
      const posA = g.attributes.position;
      const idx = g.index;
      if (idx) {
        for (let i = 0; i < idx.count; i++) {
          v.fromBufferAttribute(posA, idx.getX(i)).applyMatrix4(o.matrixWorld);
          box.expandByPoint(v);
        }
      } else {
        for (let i = 0; i < posA.count; i++) {
          v.fromBufferAttribute(posA, i).applyMatrix4(o.matrixWorld);
          box.expandByPoint(v);
        }
      }
    });
    return box;
  }
  // 1.15.119 : export GLB de l'objet clique (option B : boîte centree, bas a y=0)
  async function pickExport() {
    const n = PICK.node;
    if (!walking || zoneEditor || !model || !n) return null;
    if (PICK.terr) return null;
    let building = '';
    for (let q = n; q; q = q.parent) if (q.name && !(q.userData && q.userData.wrapper)) building = (q.userData && q.userData.name) || q.name;
    const undone = MERGE.on;
    if (undone) mergeUndo();
    try {
      const poser = n => {
        const pm = doorMark(n), clone = n.clone(true); pm.fin(); spinCopie(n, clone);   // 1.16.55 ; avant : portes perdues, et figees ouvertes clone.visible = true;
        n.updateWorldMatrix(true, false);
        const q0 = new THREE.Quaternion(), s0 = new THREE.Vector3(), p0 = new THREE.Vector3();
        n.getWorldQuaternion(q0);
        n.getWorldScale(s0);
        n.getWorldPosition(p0);
        clone.quaternion.copy(q0);
        clone.scale.copy(s0);
        clone.position.copy(p0);
        return clone;
      };
      // 1.15.289 : groupe : un seul GLB, chaque partie a sa place, chacune sous un noeud neutre qui garde son etat traversable
      const g = grpOf(n).filter(q => !DELETED.has(objRef(q))); let clone;
      if (g.length < 2) clone = poser(g[0] || n); else { clone = new THREE.Group(); for (const q of g) { const c = new THREE.Group(); c.userData.phantom = isPhantomNode(q); c.add(poser(q)); clone.add(c); } }
      clone.updateMatrixWorld(true);
      const box = usedBox(clone);
      if (box.isEmpty()) return null;
      const ctr = box.getCenter(new THREE.Vector3());
      const wrap = new THREE.Group(); wrap.userData.phantom = isPhantomNode(n); wrap.add(clone); wrap.updateMatrixWorld(true);   // 1.15.185 : racine neutre : writeGLB annule le repere de sa racine (rootInv, 1.15.133) ; sur le clone lui-meme, l'objet perdait rotation et echelle du monde et sortait decale de moins le centre
      const data = await writeGLB(wrap, ctr.x, box.min.y, ctr.z, exportComp(), g.length < 2 ? await (async () => { const x = g[0] || n, V = vehOut(x, new THREE.Vector3(ctr.x, box.min.y, ctr.z)), S = await partOut(x, v => v.applyMatrix4(x.matrixWorld).sub(new THREE.Vector3(ctr.x, box.min.y, ctr.z)), q => q.premultiply(x.getWorldQuaternion(new THREE.Quaternion()))), e = LUM.get(objRef(x)), K = e && e.p ? { lumiere: Object.assign({}, e, { p: new THREE.Vector3().fromArray(e.p).applyMatrix4(x.matrixWorld).sub(new THREE.Vector3(ctr.x, box.min.y, ctr.z)).toArray().map(v => Math.round(v * 1e5) / 1e5 + 0) }) } : null; return S || K ? { scene: Object.assign({}, V && V.scene, S, K), asset: V && V.asset } : V; })() : null);   // 1.16.89 : lumiere   // 1.16.32 : un vehicule garde ses vitesses, son siege et ses bruits
      let raw = String(building || n.name || '').trim();
      let clean = '';
      for (const ch of raw) { const c = ch.charCodeAt(0); if (c === 92 || c === 47 || c === 58 || c === 42 || c === 63 || c === 34 || c === 60 || c === 62 || c === 124) continue; if (c === 9 || c === 10 || c === 13) { clean += ' '; continue; } clean += ch; }
      clean = clean.trim().split(' ').join('-');
      while (clean.includes('--')) clean = clean.split('--').join('-');
      while (clean.startsWith('-') || clean.startsWith('.')) clean = clean.slice(1);
      while (clean.endsWith('-') || clean.endsWith('.')) clean = clean.slice(0, -1);
      clean = clean.slice(0, 60);
      if (!clean) clean = 'objet';
      return { name: clean + '.glb', data: data };
    } catch (e) {
      console.log('[export] fail', e);
      return null;
    } finally {
      if (undone) mergeApply();
    }
  }
  // 1.15.130 : export GLB complet avec modifs deplacement / effacement, createur seul. GLB unique seulement, tuiles bloquees.
  // Pas de recentrage : clone remis a position 0 / quaternion identite pour retrouver les coords d'origine, sinon cfg.rotate serait bake 2 fois.
  // Les deplacements U sont deja dans les positions locales. Les DELETED sont elagues du clone en parallele de l'original, sinon writeGLB re-exporterait les enfants d'un groupe efface.
  // 1.15.132 : tuiles - modifs par tuile. Effaces : nuds visible=false dans leur tuile, ref dans DELETED. Deplaces : TL.movedRefs + movedTiles.
  // Tuile deja en coords monde (grp = gltf.scene, ajoute tel quel sous TL.root), donc clone tel quel, sans recentrage. Moved prims rajoutes tels quels, meme repere.
  function tileFileOfNode(node) {
    for (let q = node; q; q = q.parent) {
      if (q.name && q.name.indexOf('tile:') === 0) return q.name.slice(5);
      if (q === TL.moved) break;
    }
    return null;
  }
  function tileMods() {
    const mods = new Map();
    const ensure = (f) => { if (!mods.has(f)) mods.set(f, { deleted: new Set(), moved: new Set() }); return mods.get(f); };
    if (TL.on && TL.root) {
      TL.root.traverse(o => {
        if (o.isMesh || (o.userData && o.userData.wrapper)) return;
        let r = null;
        try { r = objRef(o); } catch (e) { r = null; }
        if (r && DELETED.has(r)) {
          let f = tileFileOfNode(o);
          if (!f && !(o.userData && o.userData.movedTiles)) f = partTile(o);   // 1.15.288 : partie d'un objet sorti de sa tuile
          if (!f && o.userData && o.userData.movedTiles && o.userData.movedTiles.size) { const a = [...o.userData.movedTiles]; if (a.length) f = a[0]; }
          if (f) ensure(f).deleted.add(r);
        }
      });
      if (TL.movedRefs) {   // 1.16.59 : meme quand un import est choisi (avant : les objets deplaces manquaient au zip)
        for (const entry of TL.movedRefs.entries()) {
          const ref = entry[0]; const prim = entry[1];
          const tiles = prim && prim.userData && prim.userData.movedTiles ? [...prim.userData.movedTiles] : [];
          if (topMoved(prim)) for (const f of tiles) ensure(f).moved.add(ref);
          for (const o of movedParts(prim)) { const f = partTile(o); if (f) ensure(f).moved.add(o.userData.ref); }   // 1.15.288
        }
      }
    }
    return mods;
  }
  function tileStatus() {
    if (!TL.on || !TL.root) return null;
    const mods = tileMods();
    let curFile = null;
    try {
      const here = TL.tiles.filter(t => inTile(t, W.pos.x, W.pos.z, TILE_M));
      if (here.length) curFile = here[0].file;
    } catch (e) {}
    const curMods = curFile ? mods.get(curFile) : null;
    const cur = { file: curFile, base: curFile ? String(curFile).split('/').pop() : null, deleted: curMods ? curMods.deleted.size : 0, moved: curMods ? curMods.moved.size : 0 };
    cur.modified = !!(cur.deleted || cur.moved);
    let saved = false;
    if (curFile) {
      const snap = SAVED_TILE_MODS.get(curFile);
      if (snap) {
        const d = curMods ? [...curMods.deleted].sort().join(',') : '';
        const m = curMods ? [...curMods.moved].sort().join(',') : '';
        saved = (snap.deleted === d && snap.moved === m);
      } else if (!cur.modified) saved = true;
    }
    cur.saved = saved;
    const others = [];
    for (const entry of mods.entries()) {
      const f = entry[0]; const m = entry[1];
      if (f === curFile) continue;
      if (m.deleted.size || m.moved.size) others.push({ file: f, base: String(f).split('/').pop(), deleted: m.deleted.size, moved: m.moved.size });
    }
    return { current: cur, others: others };
  }
  let _exportTileBusy = false;
  // 1.15.139 : importer un GLB depuis la page de visite, visite seule. Place 2 m devant l'avatar, bas au sol, dans la tuile courante (tuiles) ou dans model (mono GLB). Marque comme moved via TL.movedRefs pour que tileStatus + export tuile le voient comme modifie, et que pickExportTile ne le duplique pas (cloneRefs). En mono GLB, pickExportFull clone model donc il est inclus aussi.
  let _importSeq = 0;
  function isImportedNode(o) { for (let q = o; q; q = q.parent) if (q.userData && (q.userData.imported || q.userData.importedRoot)) return true; return false; } // 1.15.141 : bypass sans-refs pour importes // 1.15.160 : importedRoot meme detache par fusion
  // 1.16.43 : GLB importe allege comme un export (case « Compresser les GLB ») avant d'etre pose et envoye : geometrie par glbRepack, images PNG opaques en JPEG (jamais les reliefs ni les reflets,
  // que le JPEG abimerait). Rend l'original si le fichier est deja compresse, n'est pas un GLB complet, ou ne maigrit pas. Noeuds, noms, extras et matieres ne changent pas.
  const IMP_MAX = 50 * 1024 * 1024;
  async function impComp(ab, force) {   // force (1.16.71) : meme si l'export compresse est decoche
    try {
      const sp = glbSplit(ab), J = sp.json; let B = sp.bin;
      const used = (J.extensionsUsed || []).concat(J.extensionsRequired || []);
      if (used.some(e => /draco|meshopt/i.test(e)) || (J.buffers || []).length !== 1 || J.buffers[0].uri || !(await meshEncoder())) return ab;
      const reste = JSON.stringify(Object.assign({}, J, { bufferViews: 0, accessors: 0, images: 0 })); if (reste.includes('"bufferView"')) return ab;   // donnees d'une extension inconnue : glbRepack les perdrait
      const img = new Map(), garde = new Set(), note = (t, ok) => { const x = t && (J.textures || [])[t.index]; if (!x) return; if (ok && !x.extensions && x.source !== undefined) img.set(x.source, 1); else for (const s of [x.source].concat(Object.values(x.extensions || {}).map(e => e && e.source))) garde.add(s); };
      for (const m of J.materials || []) { const p = m.pbrMetallicRoughness || {}; note(p.baseColorTexture, !m.extensions); note(m.emissiveTexture, !m.extensions); note(p.metallicRoughnessTexture); note(m.normalTexture); note(m.occlusionTexture); }
      const plus = []; let len = (B.length + 3) & ~3;
      for (const i of img.keys()) {
        const im = J.images[i], v = im && J.bufferViews[im.bufferView]; if (!v || garde.has(i)) continue;
        const o = v.byteOffset || 0, d = B.subarray(o, o + v.byteLength); if (d[0] !== 0x89 || d[1] !== 0x50) continue;   // PNG seulement
        try {
          const bm = await createImageBitmap(new Blob([d], { type: 'image/png' }), { colorSpaceConversion: 'none' }), cv = document.createElement('canvas'), w = cv.width = bm.width, h = cv.height = bm.height;
          const ctx = cv.getContext('2d', { willReadFrequently: true }); ctx.drawImage(bm, 0, 0); bm.close();
          let plein = true; for (let y = 0; plein && y < h; y += 256) { const px = ctx.getImageData(0, y, w, Math.min(256, h - y)).data; for (let k = 3; k < px.length; k += 4) if (px[k] !== 255) { plein = false; break; } }
          const jpg = plein ? await new Promise(res => cv.toBlob(res, 'image/jpeg', 0.92)) : null;
          if (!jpg || jpg.type !== 'image/jpeg' || jpg.size >= d.length) continue;
          const u = new Uint8Array(await jpg.arrayBuffer()); J.bufferViews.push({ buffer: 0, byteOffset: len, byteLength: u.length }); plus.push([len, u]); len = (len + u.length + 3) & ~3;
          im.bufferView = J.bufferViews.length - 1; im.mimeType = 'image/jpeg';
        } catch (e) { console.log('[importGLB] image gardee', i, e); }
      }
      if (plus.length) { const n = new Uint8Array(len); n.set(B); for (const [o, u] of plus) n.set(u, o); B = n; }
      const out = await glbRepack(J, B, force); return out.byteLength < ab.byteLength ? out : ab;
    } catch (e) { console.log('[importGLB] compression', e); return ab; }
  }
  // 1.15.140 : fix import invisible - recentre sur le centre de la bbox, bas au sol, distance selon taille, worldToLocal parent, logs F12
  async function importGLBFromFile(file, opts) {
    try {
      const remoteRef = opts && typeof opts.remoteRef === 'string' ? opts.remoteRef : '';   // 1.15.246 : GLB importe par un createur, recu du serveur
      if ((!walking && !remoteRef) || zoneEditor || !model) return { error: 'nowalk' };   // 1.15.246 : un GLB distant s'importe aussi pour un visiteur qui regarde seulement
      if (!remoteRef && !importOK() && !(opts && opts.orbe === true && danDroit())) return { error: 'noimport' };   // 1.15.280 : tout visiteur importe, sauf noImport (ou noEdit)
      if (!file) return { error: 'nofile' };
      const comp = !remoteRef && exportComp(), orig = file.size || 0;   // 1.16.43 : case cochee : la limite se compte apres compression
      if (!comp && orig > IMP_MAX) return { error: 'toolarge', size: orig, orig, comp: false };
      const ab0 = await file.arrayBuffer(); let ab = comp ? await impComp(ab0) : ab0;
      const mod = await import('three/addons/loaders/GLTFLoader.js');
      const lire = new mod.GLTFLoader();
      if (loader && loader.meshoptDecoder) lire.setMeshoptDecoder(loader.meshoptDecoder);   // 1.15.283 : sans les decodeurs de la page, un GLB compresse ne s'importait pas
      if (loader && loader.dracoLoader) lire.setDRACOLoader(loader.dracoLoader);
      const parse = b => new Promise((res, rej) => { try { lire.parse(b, '', res, rej); } catch (e) { rej(e); } });
      if (ab.byteLength > IMP_MAX) return { error: 'toolarge', size: ab.byteLength, orig: ab0.byteLength, comp };
      let gltf; try { gltf = await parse(ab); } catch (e) { if (ab === ab0) throw e; console.log('[importGLB] fichier compresse illisible, original repris', e); ab = ab0; if (ab.byteLength > IMP_MAX) return { error: 'toolarge', size: ab.byteLength, orig: ab.byteLength, comp }; gltf = await parse(ab); }
      if (comp && !walking) return { error: 'nowalk' };   // promenade quittee pendant la compression
      const grp = gltf.scene || gltf.scenes[0]; if (grp) { extrasLire(grp); blendFix(grp); vehIn(grp, gltf.asset); partIn(grp); }   // 1.16.32
      if (!grp) return { error: 'empty' };
      _importSeq++;
      const baseName = String(file.name || 'import').replace(/\.(glb|gltf)$/i, '').replace(/[^A-Za-z0-9_\- ]/g, '_');
      grp.name = 'import_' + baseName + '_' + _importSeq + (remoteRef ? '_r' : '_' + Math.random().toString(36).slice(2, 8));   // 1.15.246 : le suffixe aleatoire rend la ref unique entre createurs ; 1.16.90 : hors ligne aussi, une sauvegarde restauree ne doit pas se confondre avec un autre import du meme nom
      grp.userData.imported = true;
      grp.traverse(function(o) { Object.defineProperty(o.userData, 'importedRoot', { value: grp, writable: true, configurable: true, enumerable: false }); }); /* 1.15.187 : non enumerable, sinon clone(true) (JSON.stringify de userData) echoue sur la boucle grp.userData.importedRoot === grp */ // 1.15.160 : chaque sous-element connait son groupe, meme detache par fusion
      grp.userData.importName = baseName;
      grp.userData.ref = 'import:' + grp.name; // 1.15.141 : ref propre pour objRef / DELETED / movedRefs
      grp.visible = true;
      // Parent d'abord, pour worldToLocal
      let parent = null; let tileFile = null;
      try {
        if (TL && TL.on && TL.tiles) {
          const here = TL.tiles.filter(t => { try { return inTile(t, W.pos.x, W.pos.z, TILE_M); } catch (e) { return false; } });
          if (here.length && here[0].grp) { tileFile = here[0].file; if (!TL.moved.parent) TL.root.add(TL.moved); parent = TL.moved; }   // 1.15.184 : objets deplaces (avant : la tuile : l'objet disparaissait quand elle se dechargeait)
        }
      } catch (e) {}
      if (!parent && remoteRef && TL && TL.on && TL.moved) { if (!TL.moved.parent) TL.root.add(TL.moved); parent = TL.moved; }   // 1.15.253 : import distant sans tuile chargee sous l'avatar : groupe des objets deplaces (sinon visible mais sans collision)
      if (!parent) { try { parent = model; } catch (e) { parent = null; } }
      if (!parent) { try { parent = TL.root; } catch (e) {} }
      if (!parent) return { error: 'noparent' };
      // Bbox a l'origine : on met grp a 0 pour mesurer sa vraie geometrie, sinon la bbox inclut l'ancienne position
      grp.position.set(0, 0, 0); // 1.15.141 : garde rotation/scale d'origine, sinon GLB Z-up -> a l'envers
      grp.updateMatrixWorld(true);
      const bb0 = new THREE.Box3().setFromObject(grp);
      const size = new THREE.Vector3(); bb0.getSize(size);
      const center = new THREE.Vector3(); bb0.getCenter(center);
      // 1.15.143 : OpenSim Z-up - si centre loin (>50m), c'est un GLB en coords region OpenSim, hauteur en Z, pas en Y. On convertit Z->Y par -90 X, sinon il est couche / a l'envers. Divans Blender Y-up, centre pres de 0, ne sont pas touches.
      if (center.length() > 50 && /opensim|second.life|opensimulator/i.test((gltf.asset && gltf.asset.generator) || '')) /* 1.15.144 : centre loin != OpenSim, Web_3D export est deja Y-up, on ne tourne pas */ { console.log('[importGLB] OpenSim Z-up detecte, centre loin', center.toArray().join(','), 'generator', (gltf.asset && gltf.asset.generator) || 'inconnu', '-> rotation -90 X'); grp.rotateX(-Math.PI / 2); grp.updateMatrixWorld(true); const bbZ = new THREE.Box3().setFromObject(grp); bb0.copy(bbZ); bbZ.getSize(size); bbZ.getCenter(center); console.log('[importGLB] apres -90 X bbox size', size.toArray().join(','), 'center', center.toArray().join(',')); }
      console.log('[importGLB] fichier', file.name, 'bbox min', bb0.min.toArray().join(','), 'max', bb0.max.toArray().join(','), 'size', size.toArray().join(','), 'center', center.toArray().join(','), 'grp rot deg', [grp.rotation.x*180/Math.PI, grp.rotation.y*180/Math.PI, grp.rotation.z*180/Math.PI].join(','), 'grp scale', grp.scale.toArray().join(','));
      if (!isFinite(size.x) || !isFinite(size.y) || !isFinite(size.z) || size.length() < 0.001) { console.log('[importGLB] bbox vide'); return { error: 'empty' }; }
      // Placement monde : devant avatar, distance selon taille pour ne pas etre dedans si gros objet, bas au sol
      let px = 0, pz = 0, py = 0;
      try { px = W.pos.x; pz = W.pos.z; py = W.pos.y || 0; } catch (e) {}
      let fx = 0, fz = -1;
      try { if (typeof W.yaw === 'number') { fx = -Math.sin(W.yaw); fz = -Math.cos(W.yaw); } } catch (e) {}
      const radius = Math.sqrt(size.x * size.x + size.z * size.z) / 2;
      const dist = Math.max(2, radius + 2);
      const worldTarget = new THREE.Vector3(px + fx * dist - center.x, py - bb0.min.y, pz + fz * dist - center.z);
      let localTarget = worldTarget.clone();
      try { parent.updateMatrixWorld(true); localTarget = parent.worldToLocal(worldTarget.clone()); } catch (e) {}
      grp.position.copy(localTarget);
      grp.userData.imported = true; grp.traverse(o => { if (o.isMesh) { o.visible = true; o.userData.importedRoot = grp; } });
            // 1.15.142 : contre-rotation parent - preserve rotation d'origine, puis inverse parent. Y-up Blender doit rester Y-up monde, meme si TL.root est a -90 X (Z-up OpenSim). Sans ca, l'importe est retourne par le parent. local = inverse(parentWorld) * original.
      try { const _pq = new THREE.Quaternion(); parent.getWorldQuaternion(_pq); grp.quaternion.premultiply(_pq.clone().invert()); } catch (e) {}
      parent.add(grp);
      try { doorsImport(grp, remoteRef || objRef(grp) || grp.name, gltf.asset); } catch (e) { console.log('[importGLB] portes', e); }   // 1.16.55
      // 1.15.143 : collision - sinon l'importe n'a pas de collision, on traverse dedans
      try { if (TL.on) mgridBuild(); else if (W.grid && typeof buildCollisionGrid === 'function') { W.grid = withSolids(buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore))); } dirty = true; } catch (e) { console.log('[importGLB] collision rebuild fail', e); }   // 1.15.186 : en tuiles, grille des objets deplaces ; avant, W.grid devenait une grille figee de toutes les tuiles chargees (plus jamais mise a jour : objet deplace traversable, fantome sans effet)
      
      grp.updateMatrixWorld(true);
      const bb1 = new THREE.Box3().setFromObject(grp);
      console.log('[importGLB] ok', grp.name, 'parent', parent.name, 'tile', tileFile || 'mono', 'pos local', grp.position.toArray().join(','), 'world bbox min', bb1.min.toArray().join(','), 'max', bb1.max.toArray().join(','), 'dist', dist, 'avatar', [px,py,pz].join(','), 'parentWorldQuat', (()=>{try{const q=new THREE.Quaternion(); parent.getWorldQuaternion(q); return [q.x,q.y,q.z,q.w].join(',');}catch(e){return 'err';}})(), 'TLroot rot deg', (()=>{try{return [TL.root.rotation.x*180/Math.PI, TL.root.rotation.y*180/Math.PI, TL.root.rotation.z*180/Math.PI].join(',');}catch(e){return 'no TLroot';}})(), 'grp world quat', (()=>{try{const q=new THREE.Quaternion(); grp.getWorldQuaternion(q); return [q.x,q.y,q.z,q.w].join(',');}catch(e){return 'err';}})());
      if (typeof center !== 'undefined' && center && (Math.abs(center.x) > 50 || Math.abs(center.z) > 50)) { // 1.15.152 Z-up OpenSim simple, sans try/catch
        grp.children.forEach(function(c) { c.position.sub(center); });
        grp.position.add(center);
        // grp.rotation.x = -PI/2 SUPPRIME 1.15.158 : mettait l'oeuf a 90 deg, on garde sub(center)+add(center) pour la position
      }
      try {
        let ref = null; try { ref = objRef(grp); } catch (e) { ref = null; }
        if (remoteRef) ref = remoteRef;
        if (!ref) ref = 'imported:' + grp.name;
        IMPORTED.add(ref); if (!remoteRef) markEdited();
        grp.userData.importRef = ref; IMP_NODES.set(ref, grp);
        if (!remoteRef) mien(ref, 'imp'); mienLire(); if (MIEN.has(ref) && MIEN.get(ref).has('imp')) IMP_BLOB.set(ref, { name: baseName, blob: new Blob([ab]) });   // 1.16.90 : le fichier, pour la sauvegarde
        if (TL && TL.movedRefs && (tileFile || (remoteRef && parent === TL.moved))) {   // 1.16.59 : sans regarder l'objet choisi : importer pendant qu'un autre import etait choisi donnait un objet ni prenable (U) ni conduisible (J) en tuiles
          grp.userData.movedTiles = new Set(tileFile ? [tileFile] : []);
          TL.movedRefs.set(ref, grp);
        }
      } catch (e) {}
      animBind(grp);   // 1.15.280 : prims souples, objets qui tournent, vignettes et textes du fichier importe
      if (remoteRef) { grp.userData.remote = true; dirty = true; return { ok: true, name: grp.name, tile: tileFile, size: [size.x, size.y, size.z], dist: dist, remote: true, node: grp }; }   // 1.15.246 : copie d'un import distant : pas de prise, la place vient du serveur
      try { impSend(grp.userData.importRef, baseName, ab); } catch (e) { console.log('[importGLB] envoi', e); }
      if (danDroit()) { let d = null; grp.traverse(o => { d = d || danOk(o.userData && o.userData.danse); }); const r = d && objRef(grp); if (r) danSet(r, d); }   // 1.16.77 : orbe de danse
      if (lumDroit()) { let v = null; grp.updateWorldMatrix(true, true); grp.traverse(o => { const x = !v && lumOk(o.userData && o.userData.lumiere); if (x && x.p) { v = x; v.p = lumLocal(grp, new THREE.Vector3().fromArray(x.p).applyMatrix4(o.matrixWorld)); } }); const r = v && objRef(grp); if (r) lumSet(r, v); }   // 1.16.89
      try { if (CARRY.node) carryDrop(false); carryTake(grp, false); } catch (e) { console.log('[importGLB] take', e); }   // 1.15.181 : l'objet importe s'ouvre en deplacement libre (pave)
      return { ok: true, name: grp.name, tile: tileFile, size: [size.x, size.y, size.z], dist: dist, bytes: ab.byteLength, orig: ab0.byteLength };
    } catch (err) { console.log('[importGLB] fail', err); return { error: 'fail', detail: String(err && err.message ? err.message : err) }; }
  }
  // 1.15.188 : export d'une tuile = le GLB d'origine de la tuile, corrige. Hierarchie, noms, extras.ref / box et images d'origine restent tels quels ;
  // on retire les noeuds effaces, on remet la transformation des objets deplaces, et on ajoute les objets importes (seuls a passer par writeGLB).
  function glbSplit(ab) {
    const dv = new DataView(ab);
    if (ab.byteLength < 20 || dv.getUint32(0, true) !== 0x46546C67) throw new Error('not a GLB');
    let off = 12, json = null, bin = null;
    while (off + 8 <= ab.byteLength) {
      const len = dv.getUint32(off, true), typ = dv.getUint32(off + 4, true);
      const body = new Uint8Array(ab, off + 8, len);
      if (typ === 0x4E4F534A) json = JSON.parse(new TextDecoder().decode(body));
      else if (typ === 0x004E4942 && !bin) bin = body;
      off += 8 + len;
    }
    if (!json) throw new Error('GLB without JSON chunk');
    return { json: json, bin: bin || new Uint8Array(0) };
  }
  function glbJoin(json, bin) {
    const jb = new TextEncoder().encode(JSON.stringify(json));
    const jlen = (jb.length + 3) & ~3, blen = (bin.length + 3) & ~3;
    const out = new Uint8Array(20 + jlen + 8 + blen); const dv = new DataView(out.buffer);
    dv.setUint32(0, 0x46546C67, true); dv.setUint32(4, 2, true); dv.setUint32(8, out.length, true);
    dv.setUint32(12, jlen, true); dv.setUint32(16, 0x4E4F534A, true);
    out.set(jb, 20); for (let i = jb.length; i < jlen; i++) out[20 + i] = 0x20;
    dv.setUint32(20 + jlen, blen, true); dv.setUint32(24 + jlen, 0x004E4942, true);
    out.set(bin, 28 + jlen);
    return out.buffer;
  }
  // 1.15.284 : region ou tuile exportee : compressee (EXT_meshopt_compression) ou ordinaire selon la case de Reglages, quel que soit le fichier de depart. Noeuds, noms,
  // extras, matieres, images, nombre et ordre des faces et des sommets ne changent pas : seules les donnees de geometrie sont reecrites, accesseur par accesseur.
  // Compresser : positions au millimetre (plus de bits pour un grand maillage), UV 15 bits, normales 8 bits, le reste sans perte ; ce qui est deja compresse est recopie.
  // Decompresser : positions, normales, tangentes et UV remises en flottants (aucune extension dans le fichier).
  async function glbRepack(J, B, force) {
    const X = 'EXT_meshopt_compression', comp = force === true || exportComp(), V = J.bufferViews || [], A = J.accessors || [], extV = v => v && v.extensions && v.extensions[X];
    const has = V.some(extV), other = (J.extensionsUsed || []).some(e => e === 'KHR_draco_mesh_compression' || e === 'KHR_meshopt_compression');
    if (other || (J.buffers || []).some(b => b.uri) || (!comp && !has)) return glbJoin(J, B);
    const enc = comp ? await meshEncoder().catch(e => { console.log('[export] encodeur', e); return null; }) : null, dec = loader && loader.meshoptDecoder;
    if (comp ? !enc : !dec) return glbJoin(J, B);
    if (dec && dec.ready) await dec.ready;
    const role = new Map();   // accesseur -> role : attribut, ou IDX (triangles)
    for (const m of J.meshes || []) for (const p of m.primitives) {
      for (const t of [p.attributes].concat(p.targets || [])) for (const k in t) if (!role.has(t[k])) role.set(t[k], t === p.attributes ? k : 'BRUT');
      if (p.indices !== undefined) { const r = (p.mode === undefined || p.mode === 4) ? 'IDX' : 'BRUT'; if (role.get(p.indices) !== 'BRUT') role.set(p.indices, r); }
    }
    const NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT2: 4, MAT3: 9, MAT4: 16 }, TA = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
    const NORM = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 }, u8 = a => new Uint8Array(a.buffer, a.byteOffset, a.byteLength);
    const raw = new Map(), views = [], parts = [], copied = new Map(); let len = 0, fall = 0, t0 = performance.now();
    const push = a => { if (len & 3) { const z = 4 - (len & 3); parts.push(new Uint8Array(z)); len += z; } const o = len; parts.push(a); len += a.length; return o; };
    function bytes(vi) {   // octets d'une vue, decompressee si besoin
      const v = V[vi], x = extV(v);
      if (!x) return B.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
      if (!raw.has(vi)) { const o = x.byteOffset || 0, d = new Uint8Array(x.count * x.byteStride); dec.decodeGltfBuffer(d, x.count, x.byteStride, B.subarray(o, o + x.byteLength), x.mode, x.filter); raw.set(vi, d); }
      return raw.get(vi);
    }
    function lire(a) {   // valeurs serrees d'un accesseur, dans son type
      const n = NC[a.type], T = TA[a.componentType], v = V[a.bufferView], sz = n * T.BYTES_PER_ELEMENT, st = v.byteStride || sz, b = bytes(a.bufferView), o0 = a.byteOffset || 0, r = new Uint8Array(a.count * sz);
      if (st === sz) r.set(b.subarray(o0, o0 + r.length)); else for (let i = 0; i < a.count; i++) for (let c = 0, o = o0 + i * st; c < sz; c++) r[i * sz + c] = b[o + c];
      return new T(r.buffer);
    }
    // une seule vue par sorte de donnees (positions, normales, UV, triangles...) : une region a des milliers de petits morceaux, une vue chacun alourdirait le fichier
    const pools = new Map();
    function verser(p) {
      if (!p.count) return;
      const d = new Uint8Array(p.count * p.stride); let o = 0; for (const c of p.parts) { d.set(c, o); o += c.length; }
      const v = { buffer: 0, byteLength: d.length, target: p.mode === 'TRIANGLES' ? 34963 : 34962 };
      if (p.mode !== 'TRIANGLES') v.byteStride = p.stride;
      if (comp) {
        const z = enc.encodeGltfBuffer(d, p.count, p.stride, p.mode, 0), x = { buffer: 0, byteOffset: push(z), byteLength: z.byteLength, byteStride: p.stride, count: p.count, mode: p.mode };
        if (p.filter) x.filter = p.filter;
        v.buffer = 1; v.byteOffset = fall; v.extensions = { [X]: x }; fall += (d.length + 3) & ~3;
      } else v.byteOffset = push(d);
      views.push(v); for (const [a, off] of p.acc) { a.bufferView = views.length - 1; a.byteOffset = off; }
      p.parts = []; p.acc = []; p.count = 0;
    }
    function ranger(a, d, count, stride, mode, filter, type) {
      const k = mode + stride + filter; let p = pools.get(k); if (!p) pools.set(k, p = { stride: stride, mode: mode, filter: filter, parts: [], acc: [], count: 0 });
      if ((p.count + count) * stride > 16e6) verser(p);
      p.acc.push([a, p.count * stride]); p.parts.push(d); p.count += count;
      if (type) { a.componentType = type; delete a.normalized; }
    }
    function copie(vi) {   // vue gardee : une image, un accesseur d'un autre usage, ou deja compressee
      if (copied.has(vi)) return copied.get(vi);
      const v = Object.assign({}, V[vi]), x = extV(v);
      if (x && comp) { v.extensions = Object.assign({}, v.extensions, { [X]: Object.assign({}, x, { buffer: 0, byteOffset: push(B.subarray(x.byteOffset || 0, (x.byteOffset || 0) + x.byteLength)) }) }); v.buffer = 1; v.byteOffset = fall; fall += (v.byteLength + 3) & ~3; }
      else { const b = bytes(vi); if (x) { v.extensions = Object.assign({}, v.extensions); delete v.extensions[X]; if (!Object.keys(v.extensions).length) delete v.extensions; } v.buffer = 0; v.byteOffset = push(b); v.byteLength = b.length; }
      views.push(v); copied.set(vi, views.length - 1); return views.length - 1;
    }
    for (let i = 0; i < A.length; i++) {
      const a = A[i], r = role.get(i);
      if (performance.now() - t0 > 60) { await new Promise(f => setTimeout(f, 0)); t0 = performance.now(); }   // la page reste vivante sur une grosse region
      if (a.sparse) { if (a.bufferView !== undefined) a.bufferView = copie(a.bufferView); for (const s of [a.sparse.indices, a.sparse.values]) s.bufferView = copie(s.bufferView); continue; }
      if (a.bufferView === undefined) continue;
      const fl = a.componentType === 5126, geo = /^(POSITION|NORMAL|TANGENT|TEXCOORD_\d+)$/.test(r || '');
      if (!comp) {
        if (!geo || fl) { a.bufferView = copie(a.bufferView); continue; }
        const d = lire(a), f = new Float32Array(d.length), q = a.normalized ? NORM[a.componentType] : 1;
        for (let k = 0; k < d.length; k++) f[k] = a.normalized ? Math.max(-1, d[k] / q) : d[k];
        if (r === 'NORMAL') for (let k = 0; k < f.length; k += 3) { const l = Math.hypot(f[k], f[k + 1], f[k + 2]) || 1; f[k] /= l; f[k + 1] /= l; f[k + 2] /= l; }
        ranger(a, u8(f), a.count, 4 * NC[a.type], 'ATTRIBUTES', r, 5126);
        for (const w of ['min', 'max']) if (a[w]) { if (q !== 1) a[w] = a[w].map(v => Math.max(-1, v / q)); }
        continue;
      }
      if (extV(V[a.bufferView]) || !r || r === 'BRUT' || !a.count) { a.bufferView = copie(a.bufferView); continue; }
      if (r === 'IDX') {
        if (a.count % 3) { a.bufferView = copie(a.bufferView); continue; }
        let d = lire(a); if (a.componentType === 5121) { d = new Uint16Array(d); a.componentType = 5123; }
        ranger(a, u8(d), a.count, d.BYTES_PER_ELEMENT, 'TRIANGLES', ''); continue;
      }
      const n = a.count, d = lire(a), k = NC[a.type];
      if (fl && geo && r !== 'TANGENT') {
        let g = 0; for (let j = 0; j < d.length; j++) { if (!Number.isFinite(d[j])) d[j] = 0; else if (Math.abs(d[j]) > g) g = Math.abs(d[j]); }
        if (r === 'NORMAL') {
          const f = new Float32Array(n * 4); for (let j = 0; j < n; j++) { const x = d[j * 3], y = d[j * 3 + 1], z = d[j * 3 + 2], l = Math.hypot(x, y, z) || 1; f[j * 4] = x / l; f[j * 4 + 1] = y / l; f[j * 4 + 2] = z / l; }
          ranger(a, enc.encodeFilterOct(u8(f), n, 4, 8), n, 4, 'ATTRIBUTES', 'OCTAHEDRAL', 5120); a.normalized = true; delete a.min; delete a.max;
        } else {
          const bits = r === 'POSITION' ? Math.min(24, Math.max(15, 11 + Math.ceil(Math.log2(Math.max(1, g))))) : 15;
          ranger(a, enc.encodeFilterExp(u8(d), n, k * 4, bits, r === 'POSITION' ? 'SharedVector' : 'Separate'), n, k * 4, 'ATTRIBUTES', 'EXPONENTIAL');
        }
        continue;
      }
      const sz = k * d.BYTES_PER_ELEMENT, st = (sz + 3) & ~3; let b = u8(d);   // couleurs, tangentes... : sans perte, pas multiple de 4
      if (st !== sz) { const q = new Uint8Array(n * st); for (let j = 0; j < n; j++) q.set(b.subarray(j * sz, j * sz + sz), j * st); b = q; }
      ranger(a, b, n, st, 'ATTRIBUTES', '');
    }
    for (const p of pools.values()) verser(p);
    for (const im of J.images || []) if (im.bufferView !== undefined) im.bufferView = copie(im.bufferView);
    J.bufferViews = views;
    const bin = new Uint8Array((len + 3) & ~3); { let o = 0; for (const p of parts) { bin.set(p, o); o += p.length; } }
    J.buffers = [{ byteLength: bin.length }]; if (fall) J.buffers.push({ byteLength: fall, extensions: { [X]: { fallback: true } } });
    const Q = 'KHR_mesh_quantization';
    for (const k of ['extensionsUsed', 'extensionsRequired']) { const s = new Set(J[k] || []); for (const e of [X, Q]) { if (fall) s.add(e); else s.delete(e); } if (s.size) J[k] = [...s]; else delete J[k]; }
    return glbJoin(J, bin);
  }
  // ajoute le contenu de aJ / aB (un GLB ecrit par writeGLB) a J / B sous un noeud englobant ; rend le nouveau binaire
  function glbMerge(J, B, aJ, aB, wrapper) {
    const pad = (B.length + 3) & ~3;
    const nb = new Uint8Array(pad + aB.length); nb.set(B, 0); nb.set(aB, pad);
    for (const k of ['bufferViews', 'accessors', 'images', 'textures', 'samplers', 'materials', 'meshes', 'nodes']) if (!J[k]) J[k] = [];
    const bv0 = J.bufferViews.length, ac0 = J.accessors.length, im0 = J.images.length, tx0 = J.textures.length, sm0 = J.samplers.length, mt0 = J.materials.length, ms0 = J.meshes.length, nd0 = J.nodes.length;
    if (!J.buffers || !J.buffers.length) J.buffers = [{ byteLength: nb.length }];
    for (const v of aJ.bufferViews || []) {
      const c = JSON.parse(JSON.stringify(v)), x = c.extensions && c.extensions.EXT_meshopt_compression;
      if (x) {   // 1.15.283 : donnees compressees dans le tampon 0 ; la vue decompressee va au bout du tampon sans donnees
        let k = J.buffers.findIndex(b => b.extensions && b.extensions.EXT_meshopt_compression && b.extensions.EXT_meshopt_compression.fallback);
        if (k < 0) { k = J.buffers.length; J.buffers.push({ byteLength: 0, extensions: { EXT_meshopt_compression: { fallback: true } } }); }
        x.byteOffset = (x.byteOffset || 0) + pad; c.buffer = k; c.byteOffset = (J.buffers[k].byteLength + 3) & ~3; J.buffers[k].byteLength = c.byteOffset + c.byteLength;
      } else { c.buffer = 0; c.byteOffset = (c.byteOffset || 0) + pad; }
      J.bufferViews.push(c);
    }
    for (const a of aJ.accessors || []) { const c = Object.assign({}, a); if (c.bufferView !== undefined) c.bufferView += bv0; J.accessors.push(c); }
    for (const s of aJ.samplers || []) J.samplers.push(Object.assign({}, s));
    for (const i of aJ.images || []) { const c = Object.assign({}, i); if (c.bufferView !== undefined) c.bufferView += bv0; J.images.push(c); }
    for (const t of aJ.textures || []) { const c = Object.assign({}, t); if (c.source !== undefined) c.source += im0; if (c.sampler !== undefined) c.sampler += sm0; J.textures.push(c); }
    const tix = o => { if (o && o.index !== undefined) o.index += tx0; };
    for (const m of aJ.materials || []) { const c = JSON.parse(JSON.stringify(m)); const p = c.pbrMetallicRoughness; if (p) { tix(p.baseColorTexture); tix(p.metallicRoughnessTexture); } tix(c.normalTexture); tix(c.occlusionTexture); tix(c.emissiveTexture); J.materials.push(c); }
    for (const m of aJ.meshes || []) { const c = JSON.parse(JSON.stringify(m)); for (const p of c.primitives) { for (const k in p.attributes) p.attributes[k] += ac0; if (p.indices !== undefined) p.indices += ac0; if (p.material !== undefined) p.material += mt0; } J.meshes.push(c); }
    const sc = aJ.scenes && aJ.scenes[aJ.scene || 0];
    const roots = (sc && sc.nodes) || [];
    for (const n of aJ.nodes || []) { const c = Object.assign({}, n); if (c.mesh !== undefined) c.mesh += ms0; if (c.children) c.children = c.children.map(i => i + nd0); J.nodes.push(c); }
    const w = Object.assign({}, wrapper); w.children = roots.map(i => i + nd0);
    J.nodes.push(w);
    J.scenes[J.scene || 0].nodes.push(J.nodes.length - 1);
    for (const k of ['extensionsUsed', 'extensionsRequired']) if (aJ[k]) J[k] = Array.from(new Set((J[k] || []).concat(aJ[k])));
    J.buffers[0].byteLength = nb.length; delete J.buffers[0].uri;
    return nb;
  }
  // ajoute un objet importe (groupe g, reference ref) a J / B sous un noeud englobant : transformation locale, extras.ref et extras.box ; rend le nouveau binaire (null : rien a ajouter)
  // 1.16.52 : pose d'origine d'un objet deplace, ecrite a cote de la nouvelle : fumees, phares et fiches de vehicule, connus par leur place, le retrouvent
  function depuisExtras(n, o) { const w = origOf(o); if (!w || isImportedNode(o)) return; if (!n.extras) n.extras = {}; n.extras.depuis = [...w.p.toArray(), ...w.q.toArray(), ...w.s.toArray()].map(x => Math.round(x * 1e6) / 1e6 + 0); }
  async function glbAddImported(J, B, g, ref) {
    let g1 = g; { const pm = doorMark(g); if (pm.n) { g1 = g.clone(true); g1.updateMatrixWorld(true); } pm.fin(); }   // 1.16.55 : un objet importe garde ses portes
    const part = await writeGLB(g1, 0, 0, 0, exportComp());   // 1.15.284 : comme le reste du fichier (glbRepack)
    if (!part) return null;
    const sp2 = glbSplit(part);
    { const s = sp2.json.asset && sp2.json.asset.extras && sp2.json.asset.extras.doorSounds; if (s) { if (!J.asset) J.asset = { version: '2.0' }; if (!J.asset.extras) J.asset.extras = {}; J.asset.extras.doorSounds = Object.assign({}, s, J.asset.extras.doorSounds); } }
    g.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(g);
    const w = { name: g.name || ref, translation: [g.position.x, g.position.y, g.position.z], rotation: [g.quaternion.x, g.quaternion.y, g.quaternion.z, g.quaternion.w], scale: [g.scale.x, g.scale.y, g.scale.z], extras: { ref: ref } };
    forceExtras(w, forceState(g), null);
    if (!bb.isEmpty()) w.extras.box = [bb.min.x, bb.min.y, bb.min.z, bb.max.x, bb.max.y, bb.max.z];
    { const x = await partOut(g, v => v, q => q); if (x) Object.assign(w.extras, x); }   // 1.16.52
    { const vh = vehOf(g), c = vh && pilDe(g, vh, true); if (c) w.extras.pilote = c; } { const c = DAN.get(ref); if (c) w.extras.danse = Object.assign({}, c); } lumExtras(w, ref);   // 1.16.77   // 1.16.49 : un vehicule importe reste pilotable (bruit de son genre)
    return glbMerge(J, B, sp2.json, sp2.bin, w);
  }
  // fin d'export : noeuds sortis de la scene retires du tableau (indices refaits), tableaux vides retires
  function glbFinish(J, deleted) {
    if (deleted && !J.skins && !J.animations) {
      // les noeuds retires de la scene sont retires du tableau (indices des enfants et de la scene refaits) ; les maillages orphelins restent dans le binaire
      const seen = new Set(); const stack = J.scenes.reduce((a, q) => a.concat(q.nodes || []), []);
      while (stack.length) { const i = stack.pop(); if (seen.has(i)) continue; seen.add(i); for (const c of J.nodes[i].children || []) stack.push(c); }
      const remap = new Map(); const nn = [];
      J.nodes.forEach((n, i) => { if (seen.has(i)) { remap.set(i, nn.length); nn.push(n); } });
      for (const n of nn) if (n.children) n.children = n.children.map(c => remap.get(c));
      for (const q of J.scenes) if (q.nodes) q.nodes = q.nodes.map(c => remap.get(c));
      J.nodes = nn;
    }
    for (const k of ['bufferViews', 'accessors', 'images', 'textures', 'samplers', 'materials', 'meshes']) if (J[k] && !J[k].length) delete J[k];
  }
  // 1.15.288 : dans le fichier exporte, la forme d'une partie principale prise seule passe elle aussi dans un noeud a part (meme regle que ownPart) ; rend son numero ou -1
  function jsonOwn(J, i, ref) {
    const n = J.nodes[i]; if (!n) return -1;
    const kid = c => J.nodes[c], had = (n.children || []).find(c => kid(c).extras && kid(c).extras.ownPart); if (had !== undefined) return had;
    const part = c => { const k = kid(c); return !!k.name || !!(k.extras && k.extras.ref) || (k.children || []).some(part); }, mesh = c => kid(c).mesh !== undefined || (kid(c).children || []).some(mesh);
    if (n.skin !== undefined) return -1;
    const mv = (n.children || []).filter(c => !part(c) && mesh(c)); if (n.mesh === undefined && !mv.length) return -1;
    const o = { name: (n.name || '') + '__own', extras: { ownPart: true } }; if (ref) o.extras.ref = ref;
    if (n.mesh !== undefined) { o.mesh = n.mesh; delete n.mesh; if (n.weights) { o.weights = n.weights; delete n.weights; } }
    if (mv.length) o.children = mv;
    J.nodes.push(o); n.children = (n.children || []).filter(c => !mv.includes(c)).concat(J.nodes.length - 1);
    return J.nodes.length - 1;
  }
  const trsSet = (n, o) => { const po = kfmPose(o); delete n.matrix; n.translation = po.position.toArray(); n.rotation = po.quaternion.toArray().slice(0, 4); n.scale = o.scale.toArray(); };
  async function tilePatchedGLB(buf, file) {
    const sp = glbSplit(buf); const J = sp.json; let B = sp.bin;
    if (!J.nodes) J.nodes = [];
    if (!J.scenes || !J.scenes.length) J.scenes = [{ nodes: J.nodes.map((n, i) => i) }];
    const sc = J.scenes[J.scene || 0];
    const refOf = n => (n && n.extras && typeof n.extras.ref === 'string') ? n.extras.ref : '';
    const mparts = new Map(); for (const [r, p] of TL.movedRefs) if (!IMPORTED.has(r)) for (const o of movedParts(p)) mparts.set(o.userData.ref, o);   // 1.15.288 : parties deplacees
    for (const r of new Set([...DELETED, ...GHOST, ...SOLID, ...porteRefs(PORTES.keys()), ...mparts.keys()])) if (r.endsWith(OWN)) { const i = J.nodes.findIndex(n => refOf(n) === r.slice(0, -OWN.length) && (n.mesh !== undefined || (n.children || []).some(c => J.nodes[c].mesh !== undefined && !refOf(J.nodes[c])))); if (i >= 0 && !J.nodes.some(n => refOf(n) === r)) jsonOwn(J, i, r); }
    const parentOf = new Map();
    J.nodes.forEach((n, i) => { for (const c of n.children || []) parentOf.set(c, i); });
    const stat = { deleted: 0, moved: 0, imported: 0, ghost: 0, solid: 0 };
    J.nodes.forEach((n, i) => {
      const r = refOf(n);
      if (!r || !DELETED.has(r)) return;
      const p = parentOf.get(i);
      const list = p === undefined ? sc.nodes : J.nodes[p].children;
      const k = list.indexOf(i);
      if (k >= 0) { list.splice(k, 1); stat.deleted++; }
    });
    if (TL.movedRefs) for (const entry of TL.movedRefs.entries()) {
      const ref = entry[0], prim = entry[1];
      if (!prim || !prim.userData || !prim.userData.movedTiles) continue;
      if (!prim.userData.movedTiles.has(file)) {   // 1.15.254 : import recu sans tuile memorisee : tuile qui contient sa position
        if (prim.userData.movedTiles.size || !IMPORTED.has(ref)) continue;
        const tt = TL.tiles.find(t => t.file === file); const wp = new THREE.Vector3(); let inn = false;
        try { prim.getWorldPosition(wp); inn = !!tt && inTile(tt, wp.x, wp.z, TILE_M); } catch (e) {}
        if (!inn) continue;
      }
      if (DELETED.has(ref)) continue;
      if (IMPORTED.has(ref)) {
        const nb = await glbAddImported(J, B, prim, ref);
        if (nb) { B = nb; stat.imported++; }
        continue;
      }
      if (topMoved(prim)) for (const i of sc.nodes) {
        const n = J.nodes[i];
        if (refOf(n) !== ref) continue;
        delete n.matrix;
        const po = kfmPose(prim);   // 1.15.269 : base, pas la pose de l'instant
        n.translation = [po.position.x, po.position.y, po.position.z];
        n.rotation = [po.quaternion.x, po.quaternion.y, po.quaternion.z, po.quaternion.w];
        n.scale = [prim.scale.x, prim.scale.y, prim.scale.z];
        depuisExtras(n, prim);   // 1.16.52
        stat.moved++;
      }
    }
    for (const n of J.nodes) { const o = mparts.get(refOf(n)); if (o && !DELETED.has(refOf(n))) { trsSet(n, o); stat.moved++; } }   // 1.15.288
    {   // 1.15.189 : fantomes : extras.ghost ecrit ou retire selon l'etat vivant du noeud de meme reference (tuile chargee, objets deplaces)
      const live = new Map(), num = new Map(), pt = new Map(), dt = new Map(), note = (r, o) => { live.set(r, forceOwn(o)); pt.set(r, porteOut(o, num)); dt.set(r, doorOut(o)); };
      const tl = TL.tiles.find(t => t.file === file);
      if (tl && tl.grp) tl.grp.traverse(o => { const r = o.userData && o.userData.ref; if (typeof r === 'string') note(r, o); });
      if (TL.movedRefs) for (const entry of TL.movedRefs.entries()) { const q = entry[1]; if (q && q.userData && q.userData.movedTiles && q.userData.movedTiles.has(file) && !IMPORTED.has(entry[0])) q.traverse(o => { const r = o.userData && o.userData.ref; if (typeof r === 'string') note(r, o); }); }   // 1.15.288 : ses parties aussi
      for (const n of J.nodes) {
        const r = refOf(n);
        if (r) { pilExtras(n, r); danExtras(n, r); lumExtras(n, r); }   // 1.16.49
        if (!r || !live.has(r)) continue;
        forceExtras(n, live.get(r), stat);   // 1.15.262 : fantome ou solide
        porteExtras(n, pt.get(r)); doorExtras(J, n, dt.get(r));   // 1.16.5 ; 1.16.8
      }
    }
    glbFinish(J, stat.deleted);
    TILE_STAT.last = stat;   // 1.15.256
    console.log('[exportTile] ' + file + ' : ' + stat.deleted + ' efface(s) retire(s), ' + stat.moved + ' deplace(s) remis, ' + stat.imported + ' importe(s) ajoute(s), ' + stat.ghost + ' fantome(s)');
    return glbRepack(J, B);
  }
  // 1.15.256 : toutes les tuiles modifiees d'un coup : un zip (sans compression) de tuiles T_x_y_z-modifie.glb
  const TILE_STAT = { last: null };
  function modifiedTileFiles() {
    if (!TL.on || !TL.root) return [];
    const out = new Set();
    for (const f of tileMods().keys()) out.add(f);
    { const R = [...PIL].filter(([r, c]) => PIL_FILE.get(r) !== JSON.stringify(c)).map(x => x[0]).concat([...PIL_OFF].filter(r => PIL_FILE.has(r)), [...DAN].filter(([r, c]) => DAN_FILE.get(r) !== JSON.stringify(c)).map(x => x[0]), [...DAN_OFF].filter(r => DAN_FILE.has(r)), [...LUM].filter(([r, v]) => lumObj(r) && LUM_FILE.get(r) !== JSON.stringify(v)).map(x => x[0]), [...LUM_OFF].filter(r => LUM_FILE.has(r)));   // 1.16.49 : objet rendu pilotable, ou qui ne l'est plus : toutes ses tuiles chargees
      for (const [r, c] of PORTES) if (PORTE_FILE.get(r) !== JSON.stringify([c.v, c.p])) R.push(r, ...c.p); for (const r of PORTE_OFF) if (PORTE_FILE.has(r)) R.push(r, ...JSON.parse(PORTE_FILE.get(r))[1]);   // 1.16.55 : porte rendue ouvrable, reglee ou retiree
      for (const r of R) for (const o of TL.refIndex.get(r) || []) { const f = tileFileOfNode(o) || partTile(o); if (f) out.add(f); else if (o.userData.movedTiles) for (const q of o.userData.movedTiles) out.add(q); } }
    for (const t of TL.tiles) { if (!t.grp) continue; let g = false; t.grp.traverse(o => { if (g || !o.userData || o.userData.wrapper) return; const s = forceOwn(o); if (s && FORCE_FILE.get(objRef(o)) !== s) g = true; }); if (g) out.add(t.file); }   // 1.15.262 : choix deja dans le fichier : tuile non modifiee
    if (TL.movedRefs) for (const [ref, prim] of TL.movedRefs) {
      const mt = prim && prim.userData && prim.userData.movedTiles; if (!mt) continue;
      if (!IMPORTED.has(ref)) prim.traverse(o => { const s = forceOwn(o); if (o !== prim && s && FORCE_FILE.get(objRef(o)) !== s) { const f = partTile(o); if (f) out.add(f); } });   // 1.15.288 : partie fantome ou solide d'un objet sorti
      if (mt.size) { if (topMoved(prim) || (forceOwn(prim) && FORCE_FILE.get(ref) !== forceOwn(prim))) for (const f of mt) out.add(f); }
      else if (IMPORTED.has(ref)) { const wp = new THREE.Vector3(); try { prim.getWorldPosition(wp); } catch (e) {} const tt = TL.tiles.find(t => { try { return inTile(t, wp.x, wp.z, TILE_M); } catch (e) { return false; } }); if (tt) out.add(tt.file); }
    }
    return [...out].sort();
  }
  function crc32(u8) {
    if (!crc32.t) { crc32.t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1); crc32.t[n] = c >>> 0; } }
    let crc = 0xFFFFFFFF; for (let i = 0; i < u8.length; i++) crc = crc32.t[(crc ^ u8[i]) & 255] ^ (crc >>> 8);
    return (crc ^ 0xFFFFFFFF) >>> 0;
  }
  function zipStore(files) {   // files : [{ name, data: Uint8Array }] -> Blob zip, fichiers stockes sans compression
    const enc = new TextEncoder(), parts = [], cen = []; let off = 0;
    for (const f of files) {
      const nm = enc.encode(f.name), crc = crc32(f.data), sz = f.data.length;
      const lh = new DataView(new ArrayBuffer(30)); lh.setUint32(0, 0x04034b50, true); lh.setUint16(4, 20, true); lh.setUint16(6, 0x0800, true); lh.setUint16(12, 0x21, true); lh.setUint32(14, crc, true); lh.setUint32(18, sz, true); lh.setUint32(22, sz, true); lh.setUint16(26, nm.length, true);
      parts.push(new Uint8Array(lh.buffer), nm, f.data);
      const ch = new DataView(new ArrayBuffer(46)); ch.setUint32(0, 0x02014b50, true); ch.setUint16(4, 20, true); ch.setUint16(6, 20, true); ch.setUint16(8, 0x0800, true); ch.setUint16(14, 0x21, true); ch.setUint32(16, crc, true); ch.setUint32(20, sz, true); ch.setUint32(24, sz, true); ch.setUint16(28, nm.length, true); ch.setUint32(42, off, true);
      cen.push(new Uint8Array(ch.buffer), nm);
      off += 30 + nm.length + sz;
    }
    let cs = 0; for (const p of cen) cs += p.length;
    const end = new DataView(new ArrayBuffer(22)); end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true); end.setUint32(12, cs, true); end.setUint32(16, off, true);
    return new Blob([...parts, ...cen, new Uint8Array(end.buffer)], { type: 'application/zip' });
  }
  async function exportModifiedTiles() {
    if (_exportTileBusy) return null;
    if (!walking || zoneEditor || !model) return null;
    if (!TL.on) return { error: 'notiles' };
    if (!isCreator162()) return null;
    if (CARRY.node) carryDrop(false);
    const files = modifiedTileFiles();
    if (!files.length) return { error: 'none' };
    _exportTileBusy = true;
    try {
      const out = [], tot = { deleted: 0, moved: 0, imported: 0, ghost: 0, solid: 0 };
      for (const file of files) {
        const tile = TL.tiles.find(t => t.file === file); if (!tile) continue;
        const buf = await TL.src.buf(tile.path);
        const data = await tilePatchedGLB(buf, file);
        const s = TILE_STAT.last; if (s) for (const k of Object.keys(tot)) tot[k] += s[k] || 0;
        const base = String(file).split('/').pop().replace(/\.glb$/i, '');
        out.push({ name: base + '-modifie.glb', data: new Uint8Array(data) });
        const mods = tileMods().get(file);
        SAVED_TILE_MODS.set(file, { deleted: mods ? [...mods.deleted].sort().join(',') : '', moved: mods ? [...mods.moved].sort().join(',') : '' });
      }
      if (!out.length) return null;
      const nb = out.length, zf = await zonesExport(), lf = lumExport(); for (const f of [zf, lf]) if (f && f.data) out.push({ name: f.name, data: f.data });   // 1.16.47 ; 1.16.88
      return { name: 'tuiles-modifiees.zip', blob: zipStore(out), count: nb, stat: tot, zones: zf ? zf.n : 0, lights: lf ? lf.n : 0, zonesFail: !!(zf && zf.error) };
    } finally { _exportTileBusy = false; }
  }
  async function pickExportTile() {
    if (_exportTileBusy) return null;
    if (!walking || zoneEditor || !model) return null;
    if (!TL.on) return { error: 'notiles' };
    { const _isCr = (() => { try { if (cfg && cfg.Creator) return true; if (typeof window !== 'undefined' && window.__CREATOR__) return true; const _k = 'glb2html_visits_' + String((cfg && cfg.room) || ''); return !!localStorage.getItem(_k); } catch (e) { return false; } })(); if (!_isCr) return null; }
    if (CARRY.node) carryDrop(false);
    const st = tileStatus();
    if (!st || !st.current.file) return null;
    const file = st.current.file;
    const tile = TL.tiles.find(t => t.file === file);
    if (!tile) return null;
    _exportTileBusy = true;
    try {
      const mods = tileMods();
      const curMods = mods.get(file);
      const buf = await TL.src.buf(tile.path);
      const data = await tilePatchedGLB(buf, file);
      const base = String(file).split('/').pop().replace(/\.glb$/i, '');
      const name = base + '-modifie.glb';
      SAVED_TILE_MODS.set(file, { deleted: curMods ? [...curMods.deleted].sort().join(',') : '', moved: curMods ? [...curMods.moved].sort().join(',') : '' });
      const st2 = tileStatus();
      return await avecZones({ name: name, data: data, file: file, base: base, others: st2 ? st2.others : [] });
    } finally { _exportTileBusy = false; }
  }
  // 1.15.189 : export complet d'un GLB unique = le GLB d'origine corrige (comme l'export de tuile) : noeuds effaces retires, transformations des noeuds deplaces,
  // fantomes (extras.ghost), objets importes ajoutes ; le reste (hierarchie, noms, extras, images) reste tel quel
  // 1.15.262 : ecrit le choix dans les extras d'un noeud exporte (extras.ghost ou extras.solid), ou les retire
  function forceExtras(n, st, stat) {
    if (st) { if (!n.extras) n.extras = {}; n.extras[st] = true; if (stat) stat[st]++; }
    for (const k of ['ghost', 'solid']) if (k !== st && n.extras && n.extras[k] !== undefined) delete n.extras[k];
  }
  const forceOwn = o => o.userData && o.userData.ghost === true ? 'ghost' : o.userData && o.userData.solid === true ? 'solid' : '';
  async function monoPatchedGLB() {
    const O = MONO.orig;
    const sp = glbSplit(O.buf); const J = sp.json; let B = sp.bin;
    if (!J.nodes) J.nodes = [];
    if (!J.scenes || !J.scenes.length) J.scenes = [{ nodes: J.nodes.map((n, i) => i) }];
    const sc = J.scenes[J.scene || 0];
    const owns = []; for (const [o, e] of O.snap) for (const c of o.children) if (c.userData.ownPart && !O.snap.has(c) && (!c.visible || forceOwn(c) || PORTE_DE.has(c) || CARRY_ORIG.has(c))) owns.push([c, e.i]);   // 1.15.288 : parties principales prises seules
    const ownI = new Map(); for (const [c, i] of owns) { const k = jsonOwn(J, i); if (k >= 0) ownI.set(c, k); }
    const parentOf = new Map();
    J.nodes.forEach((n, i) => { for (const c of J.nodes[i].children || []) parentOf.set(c, i); });
    const stat = { deleted: 0, moved: 0, imported: 0, ghost: 0, solid: 0 };
    const near = o => { for (let q = o; q; q = q.parent) { const e = O.snap.get(q); if (e) return e; } return null; };
    const gone = new Set();
    for (const ref of DELETED) {
      if (IMPORTED.has(ref)) continue;
      let o = DELETED_NODES.get(ref); const e = !o ? null : ownI.has(o) ? { i: ownI.get(o) } : o.userData.ownPart && !O.snap.has(o) ? null : near(o);
      if (!e) continue;
      const i = e.i; if (gone.has(i)) continue; gone.add(i);
      const p = parentOf.get(i); const list = p === undefined ? sc.nodes : J.nodes[p].children; const k = list.indexOf(i);
      if (k >= 0) { list.splice(k, 1); stat.deleted++; }
    }
    const num = new Map();
    for (const entry of O.snap.entries()) {
      const o = entry[0], e = entry[1], n = J.nodes[e.i];
      if (!n || gone.has(e.i)) continue;
      const po = kfmPose(o), t = [po.position.x, po.position.y, po.position.z, po.quaternion.x, po.quaternion.y, po.quaternion.z, po.quaternion.w, o.scale.x, o.scale.y, o.scale.z];
      if (t.some((v, k) => Math.abs(v - e.t[k]) > 1e-6)) {
        delete n.matrix; n.translation = t.slice(0, 3); n.rotation = t.slice(3, 7); n.scale = t.slice(7, 10); stat.moved++; depuisExtras(n, o);   // 1.16.52
      }
      forceExtras(n, forceOwn(o), stat);   // 1.15.262 : fantome ou solide
      porteExtras(n, porteOut(o, num)); doorExtras(J, n, doorOut(o)); pilExtras(n, objRef(o)); danExtras(n, objRef(o)); lumExtras(n, objRef(o));   // 1.16.5 ; 1.16.8 ; 1.16.49
    }
    for (const [o, i] of ownI) { if (gone.has(i)) continue; if (CARRY_ORIG.has(o)) { trsSet(J.nodes[i], o); stat.moved++; } forceExtras(J.nodes[i], forceOwn(o), stat); porteExtras(J.nodes[i], porteOut(o, num)); doorExtras(J, J.nodes[i], doorOut(o)); }   // 1.15.288
    for (const g of model.children) {
      const ref = g.userData && g.userData.importRef;
      if (!ref || !IMPORTED.has(ref) || DELETED.has(ref)) continue;
      const nb = await glbAddImported(J, B, g, ref);
      if (nb) { B = nb; stat.imported++; }
    }
    glbFinish(J, stat.deleted);
    console.log('[exportFull] ' + stat.deleted + ' efface(s) retire(s), ' + stat.moved + ' deplace(s) remis, ' + stat.imported + ' importe(s) ajoute(s), ' + stat.ghost + ' fantome(s)');
    return glbRepack(J, B);
  }
  async function pickExportFull() {
    if (!walking || zoneEditor || !model) return null;
    { const _isCr = (() => { try { if (cfg && cfg.Creator) return true; if (typeof window !== 'undefined' && window.__CREATOR__) return true; const _k = 'glb2html_visits_' + String((cfg && cfg.room) || ''); return !!localStorage.getItem(_k); } catch (e) { return false; } })(); if (!_isCr) return null; }   // 1.15.131 : Creator=True
    if (TL.on) return { error: 'tiles' };
    if (!MONO.orig) return { error: 'noorig' };
    if (CARRY.node) carryDrop(false);
    const undone = MERGE.on;
    if (undone) mergeUndo();
    try {
      const data = await monoPatchedGLB();
      let raw = String((cfg && cfg.room) || 'region').trim();
      let clean = '';
      for (const ch of raw) { const c = ch.charCodeAt(0); if (c === 92 || c === 47 || c === 58 || c === 42 || c === 63 || c === 34 || c === 60 || c === 62 || c === 124) continue; if (c === 9 || c === 10 || c === 13) { clean += ' '; continue; } clean += ch; }
      clean = clean.trim().split(' ').join('-');
      while (clean.includes('--')) clean = clean.split('--').join('-');
      while (clean.startsWith('-') || clean.startsWith('.')) clean = clean.slice(1);
      while (clean.endsWith('-') || clean.endsWith('.')) clean = clean.slice(0, -1);
      clean = clean.slice(0, 50);
      if (!clean) clean = 'region';
      return await avecZones({ name: clean + '-modifie.glb', data: data });
    } catch (e) {
      console.log('[exportFull] fail', e);
      return null;
    } finally {
      if (undone) mergeApply();
    }
  }
  function pickTick() {
    if (GROUP.length && !walking) grpClear(); else if (GROUP.length) { const k = GROUP.length; grpClean(); if (GROUP.length !== k) selDraw(); }   // 1.15.289
    if (!PICK.node) return;
    if (!walking || Math.hypot(W.pos.x - PICK.x, W.pos.z - PICK.z) > 1) { PICK.node = null; if (GROUP.length === 1 && !ADD) grpClear(); if (onPick) onPick(null, 0, 0); }
  }
  // 1.16.59 : ce que J prend, dans l'ordre : l'objet choisi par la bulle, ce que vise le centre de l'ecran, le vehicule le plus proche ; a 6 m au plus. Partie d'un vehicule (bouton Element) : le vehicule entier.
  // null : rien (carryToggle le dit)
  function driveVise() {
    const pres = n => { selBoxTo(n, carryBox); return carryBox.isEmpty() ? 1e9 : carryBox.distanceToPoint(carryW.set(W.pos.x, W.pos.y + 0.9, W.pos.z)); };
    const tout = n => { const t = n && pilTop(n); return t && vehOf(t) ? t : n; }, bon = n => n && !DELETED.has(objRef(n)) && visibleUp(n) && pres(n) <= CARRY_REACH;
    if (PICK.node && !PICK.terr) { const n = tout(PICK.node); if (bon(n)) return n; }
    camera.updateMatrixWorld(true); const v = carryAimAt(0, 0, parseIgnore(cfg.walkIgnore), false); if (v && !carryTooBig(v)) return tout(v);
    let r = null, d = CARRY_REACH; const vus = new Set(), vu = o => { const t = o && pilTop(o); if (!t || vus.has(t) || !vehOf(t)) return; vus.add(t); if (!bon(t)) return; const e = pres(t); if (e <= d) { d = e; r = t; } };
    model.traverse(o => { if (o.userData && o.userData.vehicle) vu(o); }); for (const k of PIL.keys()) vu(objFind(k)); return r;
  }
  function driveToggle() {
    if (!walking || zoneEditor || !model) return false;
    if (DRIVE.on) { driveStop(); return true; }
    seatOff(true);
    if (CARRY.follow.length) return false;   // 1.15.289 : un groupe de parties ne se conduit pas
    if (!CARRY.node) { CARRY_FOR_DRIVE = true; let _ok = false; try { const v = driveVise(); _ok = v ? carryTake(v, true) : carryToggle(); } finally { CARRY_FOR_DRIVE = false; } if (!_ok) return false; }   // 1.15.181 : (suite) un objet en deplacement libre repart de sa place actuelle
    if (CARRY.free) { carryRebase(); CARRY.free = false; }   // vise et prend l'objet (les messages « rien a prendre », « trop grand », « tuiles » sont deja envoyes)
    const c = CARRY, n = c.node, D = DRIVE;
    const wasFly = W.fly;
    if (W.fly) { W.fly = false; W.vy = 0; }
    const ry = carryYaw(), cy = Math.cos(ry), sy = Math.sin(ry), tx = W.pos.x + c.rx * cy + c.rz * sy, tz = W.pos.z - c.rx * sy + c.rz * cy;
    n.getWorldPosition(carryP); const nodeY = carryP.y;
    if (wasFly) { W.pos.set(tx, W.pos.y, tz); D.fly = true; D.vy = 0; D.upT = 0; if (onFly) onFly(true); } else { W.pos.set(tx, c.lastG === null ? W.pos.y : c.lastG, tz); D.fly = false; D.vy = 0; D.upT = 0; }
    c.dyFly = nodeY - W.pos.y; D.flipRemain = 0; W.grounded = true; W.vy = 0;
    c.rx = 0; c.rz = 0;
    // deux axes horizontaux de l'objet : le plus horizontal de ses trois axes propres (A) et sa perpendiculaire (B)
    n.updateWorldMatrix(true, true); n.getWorldQuaternion(carryQp);
    let ax = 1, az = 0, bh = -1;
    for (const [vx, vy, vz] of [[1, 0, 0], [0, 1, 0], [0, 0, 1]]) { carryW.set(vx, vy, vz).applyQuaternion(carryQp); const h = Math.hypot(carryW.x, carryW.z); if (h > bh) { bh = h; ax = carryW.x / h; az = carryW.z / h; } }
    let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
    const cnt = drivePoints(n, (x, y, z) => { const dx = x - W.pos.x, dz = z - W.pos.z, a = dx * ax + dz * az, b = -dx * az + dz * ax; if (a < a0) a0 = a; if (a > a1) a1 = a; if (b < b0) b0 = b; if (b > b1) b1 = b; });
    if (!cnt) { carryBox.setFromObject(n); carryBox.getSize(carrySz); a1 = b1 = 0.5 * Math.max(carrySz.x, carrySz.z); a0 = b0 = -a1; }
    const la = a1 - a0, lb = b1 - b0, cand = [];
    if (lb < 1.15 * la) cand.push([ax, az], [-ax, -az]);   // A est l'axe long (ou objet presque carre)
    if (la < 1.15 * lb) cand.push([-az, ax], [az, -ax]);   // B est l'axe long (ou objet presque carre)
    { const gaze = W.view === 'tps' ? W.tyaw : W.yaw; let best = gaze, bd = 9;
      for (const [fx, fz] of cand) { const d = Math.atan2(Math.sin(Math.atan2(-fx, -fz) - gaze), Math.cos(Math.atan2(-fx, -fz) - gaze)); if (Math.abs(d) < bd) { bd = Math.abs(d); best = gaze + d; } }
      W.yaw = best; }
    const vh = vehOf(n), vm = vh && vehRepos(vh.o, n), vq = new THREE.Quaternion(); if (vm) vm.decompose(new THREE.Vector3(), vq, new THREE.Vector3()); D.veh = vh ? vh.V : null; D.g = 0;
    if (vh && vh.V.f) { const f = new THREE.Vector3(...vh.V.f).applyQuaternion(vq); if (Math.hypot(f.x, f.z) > 0.05) W.yaw = Math.atan2(-f.x, -f.z); }   // 1.16.30 : l'avant est dit par le script
    if (driveGears()) { const i = D.veh.v.findIndex(v => v >= DRIVE_DEPART); D.g = i < 0 ? D.veh.v.length - 1 : i; }
    // gabarit dans le repere du cap retenu, par rapport au centre (l'avatar) : devant, derriere, droite, gauche, hauteur au-dessus du sol
    const fx = -Math.sin(W.yaw), fz = -Math.cos(W.yaw);
    let ef = 0, eb = 0, er = 0, el = 0, top = W.pos.y + 1;
    if (cnt) drivePoints(n, (x, y, z) => { const dx = x - W.pos.x, dz = z - W.pos.z, f = dx * fx + dz * fz, r = -dx * fz + dz * fx; if (f > ef) ef = f; if (-f > eb) eb = -f; if (r > er) er = r; if (-r > el) el = -r; if (y > top) top = y; });
    else { ef = eb = er = el = a1; top = carryBox.max.y; }
    const lim = v => Math.max(0.2, Math.min(50, v));
    D.ef = lim(ef); D.eb = lim(eb); D.er = lim(er); D.el = lim(el); D.top = Math.max(0.3, top - W.pos.y);
    D.camD = Math.max(3, Math.min(30, D.eb + 3.5));   // la camera de derriere est a 3,5 m de l'arriere de l'objet
    D.v = 0; D.a0 = c.ang; D.yaw0 = W.yaw; D.prevView = W.view; D.tdist0 = W.tdist; D.pitch0 = W.pitch; D.look = 0; D.fwd = 0;
    setView('tps'); W.tyaw = W.yaw; W.tpitch = -0.35; W.tdist = D.camD;   // camera 20 degres au-dessus
    D.off = 0; D.yprev = W.yaw;
    D.boat = null; LACS.t = -1e9; { const bas = c.yOff + c.lastG, eau = eauVers(tx, tz, W.grid ? W.grid.ground(tx, tz, bas + STEP_UP) : null, bas);   // 1.16.30 : bateau : tirant d'eau (celui de l'OAR s'il flotte deja), et a flot ou non
      if (D.veh && D.veh.t === 'boat' && Number.isFinite(eau) && !wasFly) { const g = W.grid ? W.grid.ground(tx, tz, bas + STEP_UP) : null, flotte = bas <= eau + 0.3 && bas + D.top > eau && (g === null || g < eau - 0.05); D.boat = { on: flotte, y: flotte ? Math.min(bas, eau) : eau - Math.min(0.5, D.top / 4) }; D.boat.off = D.boat.y - eau;
        W.pos.y = bas; c.yOff = 0; c.lastG = bas; c.dyFly = nodeY - bas; } }
    { const G = W.grid, eau = eauVers(tx, tz, G ? G.ground(tx, tz, c.yOff + c.lastG + STEP_UP) : null, c.yOff + c.lastG);   // 1.16.33 : sous-marin, reconnu a son nom : niveau de surface y (a flot : celui de l'OAR ; sinon a demi enfonce), profondeur z ; il part d'ou il est, meme si l'avatar volait
      if (Number.isFinite(eau) && G && (G.count > 0 || G.tiled) && (D.veh && D.veh.c ? D.veh.sub : (D.veh && D.veh.sub) || pilNom(n))) {
        const bas = c.yOff + c.lastG, g = G.ground(tx, tz, bas + STEP_UP), y = bas <= eau + 0.3 && bas + D.top > eau ? Math.min(bas, eau) : eau - D.top / 2, on = bas <= eau + 0.3 && (g === null || g < eau - 0.05);
        D.boat = { sub: true, on, y, off: y - eau, z: Math.min(bas, y) }; W.pos.y = bas; c.yOff = 0; c.lastG = bas; c.dyFly = nodeY - bas; if (on && D.fly) { D.fly = false; if (onFly) onFly(false); }
      } }
    D.on = true; D.seat = driveSeat(n, vh); ajOuvre(D.seat, true); driveSeatTick(); D.mk = ''; D.start = !!(D.veh && D.veh.start);
    walkStep(0); dirty = true;
    if (onCarry) onCarry('mount', carryName(n));
    return true;
  }
  // Y au volant : le cap tourne de 90 deg par appui, progressivement (0.35 s), l'objet ne tourne pas.
  // 1 appui = 90 deg vers la gauche (W.yaw augmente ; 1.15.40 : le commentaire disait droite), 2 appuis = 180 deg (ancien comportement), 4 appuis = tour complet.
  // Si l'axe detecte a la montee etait le mauvais (largeur au lieu de longueur), 1 appui le corrige.
  // Gabarit tourne d'un coup (collisions, camera), cap tourne en douceur (driveStep, flipRemain).
  function driveFlip() {
    const D = DRIVE; if (!D.on) return false;
    D.flipRemain += Math.PI / 2; D.v = 0;
    const oEf = D.ef, oEb = D.eb, oEl = D.el, oEr = D.er; D.ef = oEl; D.eb = oEr; D.er = oEf; D.el = oEb; D.fwd = 0;   // 1.15.40 : cap + 90 deg (vers la gauche) : l'avant devient l'ancien cote gauche, la droite l'ancien avant
    D.camD = Math.max(3, Math.min(30, D.eb + 3.5)); if (W.view === 'tps') W.tdist = D.camD;
    walkStep(0); dirty = true;
    if (onCarry) onCarry('flip', CARRY.node ? carryName(CARRY.node) : '?');
    return true;
  }
  function driveStop() {
    const D = DRIVE, n = CARRY.node;
    if (!D.on) return;
    const pont = D.boat && D.boat.on && D.sp ? D.sp.clone() : null; driveOff();
    D.on = false; D.v = 0; D.fly = false; D.vy = 0; D.upT = 0; D.flipRemain = 0; if (onFly) onFly(false);
    const G = W.grid, hasG = G && (G.count > 0 || G.tiled), cx = W.pos.x, cz = W.pos.z, sy = Math.sin(W.yaw), cy = Math.cos(W.yaw);
    // a cote de l'objet, a sa vraie demi-largeur (ou demi-longueur) + 0,8 m : gauche, droite, derriere, devant
    const sides = [[-cy, sy, D.el], [cy, -sy, D.er], [sy, cy, D.eb], [-sy, -cy, D.ef]];
    let done = !hasG;
    if (!hasG) { const d = D.el + 0.8; W.pos.x = cx - cy * d; W.pos.z = cz + sy * d; }
    for (const strict of [true, false]) {   // d'abord un cote libre (sol et pas de mur entre l'objet et l'avatar), sinon n'importe quel cote avec du sol
      for (let i = 0; i < 4 && !done; i++) {
        const [ux, uz, e] = sides[i], d = e + 0.8, x = cx + ux * d, z = cz + uz * d, g = G.ground(x, z, W.pos.y + STEP_UP);
        if (g !== null && !(strict && G.wall(cx, W.pos.y + 0.9, cz, ux, uz, d + 0.3))) { W.pos.set(x, g, z); done = true; }
      }
    }
    if (pont) W.pos.set(pont.x, pont.y + SIT_H + 0.05, pont.z);   // 1.16.30 : a flot : debout sur le bateau, pas au fond de l'eau
    W.grounded = true; W.vy = 0;
    if (W.view !== D.prevView) setView(D.prevView);
    if (D.prevView === 'fps') W.pitch = D.pitch0;   // le regard retrouve son inclinaison d'avant
    W.tdist = D.tdist0;
    const nm = n ? carryName(n) : '?';
    carryDrop(false);   // l'objet est solide a sa nouvelle place, la fusion est refaite
    if (onCarry) onCarry('unmount', nm);
    walkStep(0); dirty = true;
  }
  // 1.16.34 : niveau de l'eau en (x, z) : la mer ou un plan d'eau pose en objet, au-dessus du sol g, le plus proche de ref (un bassin sur un toit n'attire pas le bateau qui passe dessous) ; NaN : pas d'eau
  const LACS = { t: -1e9, l: [] }, LAC_RAY = new THREE.Raycaster();
  function eauVers(x, z, g, ref) {
    const now = performance.now(), L = [], s = seaYNow(); if (Number.isFinite(s)) L.push(s);
    if (now - LACS.t > 2000) { LACS.t = now; LACS.l = []; scene.traverseVisible(o => { if (o.isMesh && isWaterMesh(o) && forceState(o) !== 'solid') LACS.l.push(o); }); }   // relu : les tuiles arrivent en chemin
    if (LACS.l.length) {
      LAC_RAY.set(new THREE.Vector3(x, 1e4, z), new THREE.Vector3(0, -1, 0));
      const h = LAC_RAY.intersectObjects(LACS.l, false).filter(k => { const m = Array.isArray(k.object.material) ? k.object.material[k.face.materialIndex] : k.object.material; return m && m.opacity > 0.02; });
      for (const k of h) if (!L.some(y => Math.abs(y - k.point.y) < 1 && y >= k.point.y)) L.push(k.point.y);   // de haut en bas : la surface, pas le dessous d'une plaque
    }
    const M = g === null ? L : L.filter(y => y > g + 0.05); return (M.length ? M : L).reduce((a, y) => (Number.isFinite(a) && Math.abs(a - ref) <= Math.abs(y - ref) ? a : y), NaN);
  }
  const boatY = (x, z, g) => { const B = DRIVE.boat, e = eauVers(x, z, g, B.on ? B.y - B.off : W.pos.y); return Number.isFinite(e) ? e + B.off : -1e9; };   // hauteur de flottaison
  // 1.16.30 : hauteur du sol sous l'objet conduit ; bateau : l'eau, ou la terre s'il y roule ; null : on ne passe pas (bord de la region, rive quand il est a flot)
  function driveSol(G, x, z, ici) {
    const g = G.ground(x, z, W.pos.y + STEP_UP), B = DRIVE.boat; if (!B || g === null) return g;
    const y = boatY(x, z, g); if (ici) B.y = y;
    if (B.sub) {   // 1.16.33 : sous-marin : a sa profondeur, il suit le fond quand il remonte
      if (!B.on) { if (g > y) return g; if (ici) { B.on = true; B.z = y; } return y; }
      if (!ici) return g > y + 0.05 ? null : Math.max(Math.min(B.z, y), g);
      return (B.z = Math.min(B.y, Math.max(B.z, g)));
    }
    if (g <= y) { if (ici) B.on = true; return y; }
    return B.on && !ici ? (g > y + 0.05 ? null : y) : B.on ? y : g;
  }
  const DRIVE_DEPART = 8;   // m/s : on part sur le premier rapport qui va au moins a cette vitesse
  const driveGears = () => !!(DRIVE.veh && DRIVE.veh.v && DRIVE.veh.v.length);
  function driveGear(d) {
    const D = DRIVE; if (!D.on || !driveGears()) return false;
    const g = Math.max(0, Math.min(D.veh.v.length - 1, D.g + d)), n = g !== D.g; D.g = g; if (onGear) onGear({ g: g + 1, n: D.veh.v.length, v: D.veh.v[g] }); dirty = true; return n;
  }
  function driveOff() { const D = DRIVE; AJ.open = false; D.veh = null; D.seat = null; D.sp = null; D.boat = null; if (onMotor && D.mk) onMotor(null); D.mk = ''; }
  // place du conducteur { n : noeud, l : place dans son repere, d : regard dans son repere, ou null : celui du cap } : celle du script ; sinon une place assise de l'objet, celle qui regarde le plus
  // vers l'avant ; sinon au centre, sur la premiere surface a plat qui laisse 85 cm libres au-dessus d'elle (le siege ou le plancher d'une voiture, la selle d'une moto)
  function driveSeat(n, vh) {
    const top = isImportedNode(n) ? importedTop(n) : n, q = new THREE.Quaternion(), pose = (o, p, d) => ({ n: o, l: p.clone().applyMatrix4(new THREE.Matrix4().copy(o.matrixWorld).invert()), d });
    const haut = (o, p) => { const h = seatHaut(top, p), s = Math.abs(h - p.y + 0.4) > 0.2 ? seatSur(o, p) : null; if (s) p.copy(s); else p.y = h; return p; };
    n.updateWorldMatrix(true, true);
    const vm = vh && vehRepos(vh.o, n), vd = vh && vh.V.d ? new THREE.Vector3(...vh.V.d).applyQuaternion(new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().extractRotation(vm))).applyQuaternion(n.getWorldQuaternion(new THREE.Quaternion()).invert()) : null;   // 1.16.32 : place et regard gardes dans le repere de l'objet, pas de sa portiere
    if (vh && vh.V.z) {   // 1.16.31 : le dessus du siege, donne par l'animation de conduite : au plus 25 cm de correction, jusqu'a la surface de l'objet la plus proche
      const p = new THREE.Vector3(...vh.V.z).applyMatrix4(vm), y0 = p.y; if (vh.V.ex) return pose(n, p, vd);   // 1.16.49 : place reglee par le createur : telle quelle
      let e = 0.25; SIT_RAY.set(new THREE.Vector3(p.x, y0 + 0.25, p.z), new THREE.Vector3(0, -1, 0)); SIT_RAY.near = 0; SIT_RAY.far = 0.5;
      for (const x of SIT_RAY.intersectObject(n, true)) if (x.face && x.object.isMesh && visibleUp(x.object) && Math.abs(x.face.normal.clone().transformDirection(x.object.matrixWorld).y) > 0.5 && Math.abs(x.point.y - y0) < e) { e = Math.abs(x.point.y - y0); p.y = x.point.y; }
      return pose(n, p, vd);
    }
    if (vh && vh.V.s) return pose(n, haut(vh.o, new THREE.Vector3(...vh.V.s).applyMatrix4(vm)), vd);
    let best = null, note = -9; const fx = -Math.sin(W.yaw), fz = -Math.cos(W.yaw);
    n.traverse(o => {
      const a = o.userData && o.userData.sits; if (!Array.isArray(a) || !visibleUp(o)) return; o.getWorldQuaternion(q);
      for (const x of a.slice(0, 32)) {
        if (!x || !Array.isArray(x.p) || !Array.isArray(x.f) || x.p.length !== 3 || x.f.length !== 3 || ![...x.p, ...x.f].every(Number.isFinite) || Math.hypot(...x.p) > SIT_TP) continue;
        const p = new THREE.Vector3(...x.p).applyQuaternion(q).add(o.getWorldPosition(new THREE.Vector3())), f = new THREE.Vector3(...x.f).applyQuaternion(q), av = f.x * fx + f.z * fz, e = av * 10 + ((p.x - W.pos.x) * fx + (p.z - W.pos.z) * fz) * 0.1;
        if (!seatTaken(p) && e > note) { note = e; best = { o, p, d: new THREE.Vector3(...x.f) }; }
      }
    });
    if (best) return pose(best.o, haut(best.o, best.p), best.d);
    const h = [], b = nodeBox(n, new THREE.Box3()), v = new THREE.Vector3(); if (b.isEmpty()) return null;
    SIT_RAY.set(v.set(W.pos.x, b.max.y + 1, W.pos.z), new THREE.Vector3(0, -1, 0)); SIT_RAY.near = 0; SIT_RAY.far = b.max.y - b.min.y + 2;
    for (const x of SIT_RAY.intersectObject(n, true)) if (x.face && x.object.isMesh && visibleUp(x.object)) h.push([x.point.y, Math.abs(x.face.normal.clone().transformDirection(x.object.matrixWorld).y) > 0.5]);
    h.sort((x, y) => x[0] - y[0]); let y = null; for (let i = 0; i < h.length && y === null; i++) { const s = h.slice(i + 1).find(z => z[0] > h[i][0] + 0.03); if (h[i][1] && (!s || s[0] - h[i][0] >= 0.85)) y = h[i][0]; }
    return pose(n, v.set(W.pos.x, y === null ? b.min.y + SIT_H : y, W.pos.z), null);
  }
  function driveSeatTick() {   // la place suit l'objet, inclinaison comprise
    const D = DRIVE, S = D.seat; if (!S) return; S.n.updateWorldMatrix(true, false);
    if (!D.sp) D.sp = new THREE.Vector3(); ajPose(D.sp.copy(S.l).applyMatrix4(S.n.matrixWorld), S.n); D.sp.y -= SIT_H; D.sy = W.yaw;
    if (S.d) { driveV.copy(S.d).applyQuaternion(S.n.getWorldQuaternion(carryQp)); if (Math.hypot(driveV.x, driveV.z) > 0.05) D.sy = Math.atan2(-driveV.x, -driveV.z); }
  }
  function motorTick() {   // bruit du moteur : la boucle du script pour cette vitesse ; redonnee deux fois par seconde (volume regle entre-temps)
    const D = DRIVE; if (!onMotor || !D.veh) return;
    const now = performance.now(), av = Math.abs(D.v), x = vehBruits(D.veh, CARRY.node).filter(x => x[0] <= av).pop() || null, k = x ? x[1] + x[2] : '-', rate = x ? motTaux(x[1], av, D.veh) : 1;
    if (k === D.mk && now - D.mt < (Math.abs(rate - D.mr) > 0.005 ? 80 : 500)) return; D.mk = k; D.mt = now; D.mr = rate;
    const st = D.start && vehSon(D.veh.start[0]) ? { id: D.veh.start[0], data: vehSon(D.veh.start[0]), gain: D.veh.start[1] } : null; D.start = false;
    onMotor(x || st ? { id: x ? x[1] : '', rate, data: x ? vehSon(x[1]) : '', gain: x ? x[2] : 0, start: st } : { id: '' });
  }
  // 1.16.31 : moteurs des autres visiteurs : qui bouge quoi vient des messages d'objets (obj, objtake), et « assis » dit qu'il conduit au lieu de porter ; les 4 plus proches, a 60 m au plus
  const MOTS = { m: new Map(), t: 0, on: new Set() }, MOTEUR_ENTEND = 60, MOTEURS_MAX = 4;
  function motNote(m, pris) {
    if (typeof m.ref !== 'string' || !m.ref || m.id === undefined || (!VEH.list.length && !VEH.imp && !PIL.size)) return;
    let e = MOTS.m.get(m.ref); if (!e || e.id !== m.id) { if (MOTS.m.size > 256) return; MOTS.m.set(m.ref, e = { id: m.id, p: null, t: 0, v: 0, start: pris, o: undefined, vu: 0 }); }
    if (!Array.isArray(m.p)) return;
    const now = performance.now(), dt = (now - e.t) / 1000; if (e.p && dt > 0.02) { const v = Math.hypot(m.p[0] - e.p[0], m.p[1] - e.p[1], m.p[2] - e.p[2]) / dt; e.v = dt > 1 ? v : e.v + (v - e.v) * 0.5; } e.p = m.p.slice(0, 3); e.t = now;
  }
  function motorsTick(now) {
    if (!onMotor || (!MOTS.m.size && !MOTS.on.size) || now - MOTS.t < 200) return; MOTS.t = now;
    const L = [], w = new THREE.Vector3(); camera.updateMatrixWorld(true);
    for (const [ref, e] of MOTS.m) {
      const q = P.peers.get(e.id); if (!q) { MOTS.m.delete(ref); continue; }
      if (!q.g.userData.sit || !q.g.visible) continue;
      let vieux = false; for (const [r, x] of MOTS.m) if (r !== ref && x.id === e.id && x.t > e.t + 1000) vieux = true; if (vieux) continue;   // un objet qu'il a quitte pour un autre
      if (now - e.t > 350) e.v = 0;   // plus de message : il est arrete
      if (e.o === undefined || (e.o && !e.o.o.parent) || (!e.o && now - e.vu > 2000)) { e.vu = now; const n = model ? objFind(ref) : null; e.o = n ? vehOf(n) : null; }
      if (!e.o) continue;
      e.o.o.getWorldPosition(w); const d = w.distanceTo(camera.position), k = 1 - d / MOTEUR_ENTEND; if (k <= 0) continue;
      const x = vehBruits(e.o.V, pilTop(e.o.o) || e.o.o).filter(x => x[0] <= e.v).pop() || null, s = e.start && e.o.V.start && vehSon(e.o.V.start[0]) ? e.o.V.start : null; e.start = false;
      if (!x && !s) continue;
      w.applyMatrix4(camera.matrixWorldInverse); const pan = w.length() > 0.5 ? Math.max(-0.8, Math.min(0.8, w.x / w.length())) : 0;
      L.push([d, { ch: ref, id: x ? x[1] : '', rate: x ? motTaux(x[1], e.v, e.o.V) : 1, data: x ? vehSon(x[1]) : '', gain: x ? x[2] * k * k : 0, pan, start: s ? { id: s[0], data: vehSon(s[0]), gain: s[1] * k * k } : null }]);
    }
    L.sort((a, b) => a[0] - b[0]); L.length = Math.min(L.length, MOTEURS_MAX); const vus = new Set(L.map(x => x[1].ch));
    for (const c of MOTS.on) if (!vus.has(c)) onMotor({ ch: c, id: '' });
    MOTS.on = vus; for (const x of L) onMotor(x[1]);
  }
  // un pas de conduite : fleches / ZQSD (W S A D) ; accelerer, freiner (puis reculer), braquer (proportionnel a la vitesse, inverse en marche arriere)
  function driveStep(dt, G, hasGround, run) {
    const D = DRIVE, k = W.keys, gears = driveGears();
    { const d0 = W.tyaw - D.yprev; D.off = Math.atan2(Math.sin(d0), Math.cos(d0)); }   // 1.15.21 : la souris change le decalage de la camera par rapport au cap, il est garde quand l'objet tourne
    W.jumpReq = false; W.vy = 0; W.grounded = true;
    const f = (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0) - (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0);
    const st = (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0) - (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0);
    const up = (k.has('PageUp') || ((D.fly || driveSub()) && k.has('Space')) ? 1 : 0) - (k.has('KeyC') || k.has('PageDown') ? 1 : 0);   // 1.15.25 : montee/descente en vol objet, comme l'avatar
    if (dt > 0) {
      if (D.flipRemain) { const step = Math.PI / 2, maxD = step * dt / 0.35; const dd = Math.abs(D.flipRemain) <= maxD ? D.flipRemain : Math.sign(D.flipRemain) * maxD; W.yaw += dd; D.yaw0 += dd; W.tyaw += dd; D.yprev += dd; D.flipRemain -= dd; }
      if (hasGround && driveSub()) {   // 1.16.33 : Page Bas plonge, Page Haut remonte jusqu'a la surface ; pose sur le fond, il y reste
        const B = D.boat, vt = up * DRIVE_VSUB * (run ? 2 : 1), g = G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP); D.vy += (vt - D.vy) * (1 - Math.exp(-dt * 6)); if (Math.abs(vt - D.vy) < 0.01) D.vy = vt;
        const z = g === null ? B.z : Math.min(B.y, Math.max(g, B.z + D.vy * dt)); if (z !== B.z + D.vy * dt) D.vy = 0; B.z = z;
      }
      if (!D.fly) { if (k.has('PageUp') && canFly() && !driveSub()) { D.upT += dt; if (D.upT > (D.veh && D.veh.t === 'fly' ? 0 : 0.4)) { D.fly = true; D.vy = 0; D.upT = 0; if (onFly) onFly(true); } } else D.upT = 0; }
      if (D.fly) { const vzT = up * (gears ? Math.max(DRIVE_VZ, 0.4 * Math.abs(D.v)) : DRIVE_VZ * (run ? 2 : 1)); const kv = 1 - Math.exp(-dt * 6); D.vy += (vzT - D.vy) * kv; if (Math.abs(vzT - D.vy) < 0.01) D.vy = vzT; let ny = W.pos.y + D.vy * dt; if (hasGround) { const gF = G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP); if (gF !== null && ny <= gF) { ny = gF; D.fly = false; D.vy = 0; D.upT = 0; if (onFly) onFly(false); } } W.pos.y = ny;
        if (D.fly && D.boat && D.boat.sub) D.boat.y = boatY(W.pos.x, W.pos.z, hasGround ? G.ground(W.pos.x, W.pos.z, W.pos.y + STEP_UP) : null);
        if (D.fly && D.vy < 0 && D.boat && D.boat.sub && ny <= D.boat.y) { D.fly = false; D.boat.on = true; D.boat.z = ny; if (onFly) onFly(false); } }   // 1.16.33 : du vol a l'eau
      if (gears) {   // 1.16.30 : vitesses et temps de reponse du script
        const vb = f > 0 ? D.veh.v[D.g] : f < 0 ? -(D.veh.r || DRIVE_VREV) : 0, fr = Math.max(DRIVE_BRAKE, Math.abs(D.v));
        if (f && D.v * f >= 0) D.v += (vb - D.v) * (1 - Math.exp(-dt / Math.max(0.3, Math.min(3, D.veh.a || 1)))); else { const d = (f ? fr : fr / 2) * dt; D.v = Math.abs(D.v) <= d ? 0 : D.v - Math.sign(D.v) * d; }
        if (Math.abs(vb - D.v) < 0.02) D.v = vb;
      } else if (f > 0) D.v += (D.v < 0 ? DRIVE_BRAKE : DRIVE_ACC) * dt;
      else if (f < 0) D.v -= (D.v > 0 ? DRIVE_BRAKE : DRIVE_ACC) * dt;
      else if (D.v !== 0) { const d = DRIVE_FRIC * dt; D.v = Math.abs(D.v) <= d ? 0 : D.v - Math.sign(D.v) * d; }
      if (!gears) D.v = Math.max(-DRIVE_VREV, Math.min(DRIVE_VMAX * (run ? 2 : 1), D.v));
      if (D.fly && Math.abs(D.v) < 0.5) W.yaw += st * 1.8 * dt; else W.yaw += st * 1.8 * dt * Math.min(1, Math.abs(D.v) / 3) * (D.v >= 0 ? 1 : -1) / (gears ? 1 + Math.abs(D.v) / 25 : 1);   // 1.15.25 : en vol stationnaire on tourne sur place
      const sgn = D.v >= 0 ? 1 : -1, fx = -Math.sin(W.yaw) * sgn, fz = -Math.cos(W.yaw) * sgn, pas = gears || D.boat ? Math.min(40, Math.ceil(Math.abs(D.v) * dt / 0.5) || 1) : 1, dist = Math.abs(D.v) * dt / pas, x0 = W.pos.x, z0 = W.pos.z; let bute = false;   // 1.16.30 : a grande vitesse, par pas de 50 cm : le relief et les murs comptent
      for (let ip = 0; ip < pas && dist > 0 && D.v !== 0; ip++) {
        let dx = fx * dist, dz = fz * dist;
        if (hasGround) {
          // 1.15.22 : rayons repartis sur la vraie largeur de l'objet (1 m d'ecart au plus), portee = longueur devant (derriere en marche arriere) + pas + 0,25 m
          const rx = Math.cos(W.yaw), rz = -Math.sin(W.yaw), lo = -D.el + 0.05, hi = D.er - 0.05, reach = (sgn > 0 ? D.ef : D.eb) + 0.25;
          const nr = Math.max(3, Math.min(9, Math.ceil(Math.max(0, hi - lo)) + 1));
          let hit = null, best = 1e9;
          for (let i = 0; i < nr; i++) {
            const o = lo + (hi - lo) * i / (nr - 1);
            const h = G.wall(W.pos.x + rx * o, W.pos.y + 0.5, W.pos.z + rz * o, fx, fz, dist + reach);
            if (h && h.t < best) { best = h.t; hit = h; }
          }
          if (hit) { bute = true;   // on glisse le long du mur, la vitesse tombe
            let nx = hit.nx, nz = hit.nz; const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
            if (nx * fx + nz * fz > 0) { nx = -nx; nz = -nz; }
            const q = dx * nx + dz * nz; dx -= q * nx; dz -= q * nz;
            D.v *= Math.max(0, 1 - 6 * dt / pas);
          }
          const sol = D.fly ? 0 : driveSol(G, W.pos.x + dx, W.pos.z + dz);
          if (sol !== null) { W.pos.x += dx; W.pos.z += dz; if (pas > 1 && !D.fly) W.pos.y = sol; }
          else { D.v = 0; if (G.tiled && G.pending(W.pos.x + dx, W.pos.z + dz)) markWait(W.pos.x + dx, W.pos.z + dz); else bute = true; }   // 1.15.113 : tuile pas encore prete devant : « Chargement du sol… »   // bord de la region : arret (en vol on passe au-dessus du vide)
        } else { W.pos.x += dx; W.pos.z += dz; }
      }
      // 1.16.35 : bloque (mur, bord de la region, rive) : retour au rapport 1. Juge sur le chemin fait : gaz tenus contre un mur, D.v garde plusieurs m/s ; un frottement (plus du tiers du chemin fait) ne change rien
      if (bute && gears && D.g > 0 && Math.hypot(W.pos.x - x0, W.pos.z - z0) < 0.35 * dist * pas) driveGear(-D.g);
      W.tyaw = W.yaw + D.off;   // la camera garde son decalage par rapport au cap (derriere au depart ; la souris ou la touche Fin le changent)
    }
    if (hasGround && !D.fly) { const g = driveSol(G, W.pos.x, W.pos.z, true); if (g !== null) W.pos.y += (g - W.pos.y) * Math.min(1, Math.max(dt, 0) * 18); }   // 1.15.25 : en vol on ne recolle pas au sol
    D.yprev = W.yaw;
    CARRY.ang = D.a0 + (W.yaw - D.yaw0);
  }
  window.addEventListener('keydown', e => {
    if (e.code === 'KeyU' && !e.repeat && walking && !typing(e) && !e.ctrlKey && !e.metaKey && !e.altKey) { if (ZED.on) zedSel(''); else carryToggle(); }   // 1.17.11 : U pose la zone choisie
    if (e.code === 'KeyJ' && !e.repeat && walking && !ZED.on && !typing(e) && !e.ctrlKey && !e.metaKey && !e.altKey) driveToggle();
    if (keyChar(e) === 'y' && !e.repeat && walking && DRIVE.on && !typing(e) && !e.ctrlKey && !e.metaKey && !e.altKey) driveFlip();   // 1.15.22 : lettre imprimee « y » (QWERTZ compris)
  });
  // ---- repère d'atterrissage : un cercle posé sur le sol, sous la cible de la vue globale (où F pose l'avatar)
  let onLanding = null, landY = null, landKey = '', landT = 0, landDirty = false;
  const UPV = new THREE.Vector3(0, 1, 0), landN = new THREE.Vector3(0, 1, 0);
  function faceUp(h, out) {
    out.copy(UPV);
    if (h.face) { const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (n.y < 0) n.negate(); if (n.y > 0.6) out.copy(n); }
  }
  const landing = new THREE.Group(); landing.visible = false; scene.add(landing);
  {
    const bm = o => Object.assign({ transparent: true, opacity: 0.85, depthTest: true, depthWrite: false, fog: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }, o);
    const ro = new THREE.Mesh(new THREE.RingGeometry(0.75, 0.9, 40), new THREE.MeshBasicMaterial(bm({ color: 0x000000 })));
    ro.rotation.x = -Math.PI / 2; ro.position.y = 0.06; landing.add(ro);
    const ri = new THREE.Mesh(new THREE.RingGeometry(0.6, 0.75, 40), new THREE.MeshBasicMaterial(bm({ color: 0xffffff })));
    ri.rotation.x = -Math.PI / 2; ri.position.y = 0.065; landing.add(ri);
  }
  const downRay = new THREE.Raycaster(), DOWN = new THREE.Vector3(0, -1, 0);
  function solidHit(h, tokens) {
    const o = h.object;
    if (!o.isMesh || !o.visible) return false;
    const m = Array.isArray(o.material) ? o.material[h.face ? h.face.materialIndex : 0] : o.material;
    if (m && (isFoliageName(m.name) || nameHas(m.name, tokens))) return false;
    return !isIgnoredMesh(o, tokens);
  }
  // même règle que l'atterrissage : surface la plus haute à moins de 2 m au-dessus de la cible, sinon la plus haute du modèle
  function groundUnder(t) {
    if (!model) return null;
    const tokens = parseIgnore(cfg.walkIgnore);
    for (const oy of [t.y + 2, t.y + 300, 1e5]) {
      downRay.set(new THREE.Vector3(t.x, oy, t.z), DOWN);
      for (const h of downRay.intersectObject(model, true)) if (solidHit(h, tokens)) { faceUp(h, landN); return h.point.y; }
    }
    return null;
  }
  const tkey = t => t.x.toFixed(2) + ',' + t.y.toFixed(2) + ',' + t.z.toFixed(2);
  function landingTick(now) {
    const show = !!model && !walking && cfg.landingMarker !== false;
    if (landing.visible !== show) { landing.visible = show; dirty = true; }
    if (!show) return;
    const t = controls.target, k = tkey(t);
    if (k !== landKey) { landKey = k; landT = now; landDirty = true; }
    if (landDirty && now - landT > 120) { landDirty = false; landY = groundUnder(t); dirty = true; }
    landing.position.set(t.x, landY === null ? t.y : landY, t.z);
    landing.quaternion.setFromUnitVectors(UPV, landN);
    landing.scale.setScalar(Math.max(1, camera.position.distanceTo(t) / 60));
  }
  function setLanding(e) {
    if (!model) return false;
    const r = dom.getBoundingClientRect();
    camera.updateMatrixWorld(true);
    tpV.set((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); tpRay.setFromCamera(tpV, camera);
    const tokens = parseIgnore(cfg.walkIgnore);
    for (const h of tpRay.intersectObject(model, true)) {
      if (!solidHit(h, tokens)) continue;
      controls.target.copy(h.point); controls.update(); dirty = true;
      landY = h.point.y; landKey = tkey(controls.target); landDirty = false; faceUp(h, landN);
      if (onLanding) onLanding(h.point.toArray());
      return true;
    }
    // mode tuiles : la vue d'ensemble sert à désigner un point lointain (la cible suit, les tuiles se chargent) ; le sol réel est repris dès que la tuile est prête
    if (OV.root) for (const h of tpRay.intersectObjects(ovCells(), true)) {
      if (!h.object.isMesh) continue;
      controls.target.copy(h.point); controls.update(); dirty = true;
      landY = h.point.y; landKey = tkey(controls.target); landDirty = false; faceUp(h, landN);
      if (onLanding) onLanding(h.point.toArray());
      return true;
    }
    return false;
  }

  const clock = new THREE.Clock();
  const RS = { times: [], last: 0, calls: 0, tri: 0, mv: -1e9 };   // v42 : instants des derniers rendus (diagnostic), plafond d'images par seconde (cfg.fpsMax, 0 = sans limite)
  function renderStats() {
    const now = performance.now(), causes = [];
    if (seaMat && seaMat.uniforms) causes.push('sea');
    if (P.peers.size) causes.push('peers');
    if (walking) causes.push('walk');
    if (TL.on && (TL.inflight > 0 || TL.gridQ.length)) causes.push('tiles');
    return { rate: RS.times.filter(t => now - t <= 5000).length / 5, still: now - RS.mv > 5000, causes, calls: RS.calls, tri: RS.tri };   // calls, tri : passe principale du dernier rendu (la passe des reperes superposes ecraserait renderer.info)
  }
  // temps d'un rendu complet, GPU synchronise (lecture d'un pixel) : un rendu d'echauffement, puis n rendus ; mediane en ms (question « rendu leger » au premier lancement)
  function benchRender(n) {
    const gl = renderer.getContext(), px = new Uint8Array(4), ts = [];
    const one = () => { const t = performance.now(); renderer.render(scene, camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); return performance.now() - t; };
    one(); for (let i = 0; i < (n || 3); i++) ts.push(one());
    dirty = true; ts.sort((a, b) => a - b); return ts[ts.length >> 1];
  }
  ambientApply();
  // 1.15.298 : vue globale : le plan proche de la camera suit sa distance a la cible (un millieme, de 10 cm a 2 m). Avec 10 cm partout, la precision de profondeur tombait a plus d'un
  // metre au-dela de 1 500 m : rayures entre faces voisines (facades, routes, mer). En promenade : 10 cm, comme avant
  const NEAR0 = camera.near;
  const nearTick = () => {
    const n = walking ? NEAR0 : Math.min(2, Math.max(NEAR0, camera.position.distanceTo(controls.target) / 1000));
    if (n === camera.near || (n > NEAR0 && Math.abs(n - camera.near) < camera.near * 0.1)) return;
    camera.near = n; camera.updateProjectionMatrix();
  };
  renderer.setAnimationLoop(() => {
    const dt = Math.min(clock.getDelta(), 0.1);
    let moved = false;
    if (walking) { walkStep(dt); moved = true; } else moved = controls.update();
    if (TL.on) tilesTick(performance.now());
    presenceTick(dt, performance.now());
    pulseTick(performance.now());
    landingTick(performance.now());
    animTick(performance.now());
    texAnimTick(performance.now());
    kfmTick();   // 1.15.269 : mouvements programmes
    doorTick(performance.now());   // 1.15.272 : portes
    spinTick(performance.now());   // 1.15.238
    flexTick(performance.now());   // 1.15.261 : prims souples
    ftTick(performance.now());   // 1.15.263 : textes flottants
    psTick(performance.now());   // 1.15.243 : particules des OAR
    slideTick(performance.now()); slideTick2(performance.now());   // 1.16.36
    videoTick(performance.now());
    mediaTick(performance.now());
    modelTick(performance.now());
    carryTick(); pickTick(); motorsTick(performance.now());   // 1.16.31
    lightTick(performance.now()); sweepTick(performance.now()); oarFlickerTick(performance.now());   // 1.15.235 : flammes
    if (seaMat && seaMat.uniforms) { seaMat.uniforms.uTime.value = clock.elapsedTime; dirty = true; }
    if (moved) RS.mv = performance.now();   // 1.16.26 : vue immobile : la page ne redessine que ce qui bouge, ce rythme ne dit rien de la carte graphique
    if (dirty || moved) {
      const now = performance.now(), fm = Number(cfg.fpsMax);
      if (fm > 0 && now - RS.last < 1000 / fm - 2) { dirty = true; return; }   // plafond atteint : l'image attend le tour suivant
      RS.last = now; RS.times.push(now); if (RS.times.length > 400) RS.times.splice(0, RS.times.length - 400);
      nearTick(); if (zoneLabs.length) coneScaleTick(); renderer.render(scene, camera); RS.calls = renderer.info.render.calls; RS.tri = renderer.info.render.triangles; overlayRender(); dirty = false;
    }
  });

  return {
    scene, camera, renderer, controls, cfg, setCfg, mergeStats: () => (MERGE.on ? MERGE.stats : null), benchRender, seaShift, metalEnvReady: () => !!metalEnvTex, metalInfo, setModel, loadBuffer, imageUrl, freshFetch, videoDiag, setImageResolver, animInfo: () => ({ planes: animPlanes.size, ticks: animTicks }), frame, getCameraState, setZoom, renderStats,
    get model() { return model; }, get sea() { return sea; }, set onCfg(f) { onCfg = f; }, get onWalk() { return onWalk; }, set onWalk(f) { onWalk = f; },   /* 1.15.207 : lecteur ajoute : la liste « Effaces » enveloppe le gestionnaire (const ow = viewer.onWalk), sans lecteur elle l'ecrasait depuis la 1.15.195 */ set onEdited(f) { MONO.cb = f; }, get edited() { return MONO.edited; }, set onPick(f) { onPick = f; }, set onCarry(f) { onCarry = f; }, get carrying() { return CARRY.node ? (CARRY.follow.length ? grpName(CARRY.follow.length + 1) : carryName(CARRY.node)) : null; }, get editAllowed() { return editOK(); }, get driveAllowed() { return driveOK(); }, carryToggle, get driving() { return DRIVE.on; }, driveToggle, pickAct, pickExport, pickExportFull, pickExportTile, exportModifiedTiles, modifiedTileFiles, lastTileStat() { return TILE_STAT.last; }, tileStatus, importGLBFromFile, set pickOrbit(v) { pickOrbit = !!v; }, set onPresence(f) { onPresence = f; }, set onChat(f) { onChat = f; }, set onPeer(f) { onPeer = f; }, set onPeerClick(f) { onPeerClick = f; },
    setZones, setZoneNumbers, zoneSelect, zonePickAt, oarWallInfo: () => ({ on: OARW.u.oarwP.value.x > 0, ms: OARW.ms, tms: OARW.tms, rows: OARW.keys.slice(), sigs: OARW.sigs.slice(), row: OARW.u.oarwL.value.map(v => v.w) }), findMeshes, imageDiag, lightCount: () => lightZones.length, setLightBodies, lightAim: (id, t) => { const z = lightZones.find(q => q.id === id); return z ? lightAimAt(z, t === undefined ? lightNowMs() : t).slice() : null; },
    // v36 : repères de portail (cônes) : affichés ou non (T), rappel, état pour les tests
    marksCount, marksList, marksPlace, markNear, sonEfface, sonsModif: () => sonsModif().length, zonesExport, zonesEcrit, zonesNom, zonesSaved: zedSaved, zonesInfo: zedInfo, zonesSel: zedSel, zonesStep: (f, s, u) => zedStep(f, s, u, ZED.fin ? 0.01 : 0.1), zonesTurn: sg => zedTurn(sg * (ZED.fin ? Math.PI / 180 : Math.PI / 12)), zonesReset: zedReset, zonesFiche: zedFiche, zonesRegle: zedRegle, zonesAjoute: zedAjoute, zonesCopie: zedCopie, zonesSuppr: zedSuppr, zonesRend: zedRend, zonesGenres: ZED_GENRES, importsIci,
    get zonesMode() { return ZED.on; }, set zonesMode(v) { zedMode(v); }, get zonesFine() { return ZED.fin; }, set zonesFine(v) { ZED.fin = !!v; }, get zonesAim() { return ZED.aim; }, set zonesAim(v) { const z = zedZ(); ZED.aim = !!v && !!z && z.type === 'light' && !z.lswp; }, lumInfo, lumRegle, lumBascule, lumOrigine, lumMontre, lumCree, lumHaut, versListe: () => { const e = versEtat(); return { L: e.L, sans: e.sans }; }, versEnregistre, versLit, versRestaure, get versLocal() { return versLocal(); }, get versServeur() { return !versLocal() && !!P.vers && !!P.id; }, get versions() { return (P.vers || []).map(v => Object.assign({ moi: v.pid === P.id, ici: v.id === P.ver }, v)); }, get version() { return P.ver || ''; }, get versionNom() { return P.verNom || ''; }, versVoir, versFerme: () => { if (P.ws && P.ws.readyState === 1) P.ws.send(JSON.stringify({ t: 'verclose' })); }, get djLock() { return djBloque(); }, lumModif, lumExport, get lumAllowed() { return lumDroit() && walking && !zoneEditor; }, set onHold(f) { onHold = f; }, set onMark(f) { onMark = f; }, cleanView, setCones, get cones() { return coneOn; }, set onCones(f) { onCones = f; },
    getCones() { const out = []; zoneGroup.traverse(o => { if (o.userData && o.userData.cone) { const p = o.getWorldPosition(new THREE.Vector3()); camera.updateMatrixWorld(true); const r = dom.getBoundingClientRect(), pr = p.clone().project(camera), d = camera.position.distanceTo(p); out.push({ id: o.userData.zone.id, visible: o.visible, pos: p.toArray(), scale: o.scale.x, dist: d, sx: r.left + (pr.x + 1) / 2 * r.width, sy: r.top + (1 - pr.y) / 2 * r.height, px: 0.35 * o.scale.x / (2 * d * Math.tan(camera.fov * Math.PI / 360)) * r.height }); } }); return out; },
    // mode tuiles (cfg.tiles) : voir loadTiles ; tilesState sert aux tests
    closeTiles, releaseAnchor, get seaCenter() { return [seaCx, seaCz]; },
    // v32 : le point visé (rayon THREE.Raycaster) sur la vue d'ensemble, hors tuiles chargées ; null si rien
    overviewHit(ray) { for (const h of ray.intersectObjects(ovCells(), true)) if (h.object.isMesh) return h.point.toArray(); return null; },
    // v32 : demande le chargement des tuiles autour de (x, z) pendant 15 s ; rend les fichiers des tuiles qui contiennent ce point
    tilesForce(x, z) { TL.forced = { x, z }; TL.forcedUntil = performance.now() + 15000; tilesUpdate(performance.now()); return TL.tiles.filter(t => inTile(t, x, z, TILE_M)).map(t => t.file); },
    // v32 : état des zones telles que la scène les montre (tests, diagnostic)
    getZoneState() {
      return zones.map(z => {
        const l = zoneLink.get(z.id), g = zoneGroup.children.find(c => c.userData.zoneId === z.id), off = zoneOff(z);
        return { id: z.id, type: z.type, mesh: z.mesh || '', linked: !!l, off, shown: !off, box: l ? l.box.min.toArray().concat(l.box.max.toArray()) : null,
          pos: l ? [(l.box.min.x + l.box.max.x) / 2, l.box.min.y, (l.box.min.z + l.box.max.z) / 2] : (g ? g.position.toArray() : [z.x, z.y, z.z]) };
      });
    },
    // v33 : marqueurs dessinés pour chaque zone (tests, diagnostic) : types (disc, ring, range, spawn) et rayon de l'anneau de portée
    getMarkers() {
      return zoneGroup.children.map(g => { const k = []; let radius = null; g.traverse(o => { if (o.userData && o.userData.marker) { k.push(o.userData.marker); if (o.userData.radius) radius = o.userData.radius; } }); return { id: g.userData.zoneId, kinds: k, radius }; });
    },
    loadTiles, tilesState, get tiled() { return TL.on; }, set onTiles(f) { TL.onInfo = f; TL.infoKey = ''; if (f) tilesInfo(); }, set onTileError(f) { TL.onError = f; },
    // référence (champ mesh d'une zone) de cet objet du modèle : nom, ou nom#index si le nom est partagé
    meshRef(o) {
      if (TL.on && TL.root) { for (let p = o; p && p !== TL.root; p = p.parent) if (p.userData && typeof p.userData.ref === 'string') return p.userData.ref; return ''; }
      return model ? meshRefOf(model, o) : (o.name || '');
    }, get rotation() { return modelRot; },
    // boîte (monde) de l'élément de ce nom : { min, max, center, count } ou null
    meshInfo(name) { const m = findMeshes(name); const b = m.length ? refBox(name, m) : null; if (!b) return null; return { min: b.min.toArray(), max: b.max.toArray(), center: b.getCenter(new THREE.Vector3()).toArray(), size: b.getSize(new THREE.Vector3()).toArray(), count: m.length }; },
    set linkMode(v) { linkLock = !!v; },
    isTraversable(o) { return isIgnoredMesh(o, parseIgnore(cfg.walkIgnore)); }, getZones() { return zones.filter(z => !sonSup(z)).map(z => Object.assign({}, z)); }, setHeard(id) { PULSE.heard = id ? String(id) : ''; dirty = true; }, pulseInfo() { const pv = o => !!(o && o.userData.pulse && o.userData.pulse.visible); return { on: cfg.pulse !== false, self: pv(selfAv), peers: [...P.peers.values()].filter(q => pv(q.g)).map(q => q.id), zones: zoneGroup.children.filter(pv).map(g => g.userData.zoneId), heard: PULSE.heard, equipped: [...P.peers.values()].every(q => !!q.g.userData.pulse) }; }, zoneLabel: zlabel, zoneMessages() { return zoneMsgs.slice(); }, zoneIn, zoneOut, set onZone(f) { onZone = f; }, set videoSound(f) { videoSound = typeof f === 'function' ? f : null; }, set onVideoTalk(f) { onVideoTalk = typeof f === 'function' ? f : null; }, set onVideoAct(f) { onVideoAct = typeof f === 'function' ? f : null; }, set onNear(f) { onNear = f; }, set onCast(f) { onCast = f; }, set onAudio(f) { onAudio = f; }, set onAmbient(f) { onAmbient = typeof f === 'function' ? f : null; }, audioTracks, set onRadio(f) { onRadio = f; }, set castTipIdx(f) { castTipIdx = typeof f === 'function' ? f : null; }, radioAsk(url) { radioWant = String(url || ''); if (P.ws && P.ws.readyState === 1 && P.id) P.ws.send(JSON.stringify({ t: 'radio', url: radioWant })); },
    captureTop(size = 320, hide = []) {
      if (!model) return null;
      const box = regBox || new THREE.Box3().setFromObject(model), c = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
      const h = (Math.max(sz.x, sz.z) * 0.53) || 50, cv = renderer.domElement, W = cv.width, H = cv.height, a = W / H;
      const cam = new THREE.OrthographicCamera(-h * a, h * a, h, -h, 1, (box.max.y - box.min.y) + 3000);
      cam.position.set(c.x, box.max.y + (regBox ? 2 : 500), c.z); cam.up.set(0, 0, -1); cam.lookAt(c.x, 0, c.z);
      cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
      const hidden = [];
      for (const o of [landing, zoneGroup, hoverG, selfAv, ...hide, ...[...P.peers.values()].map(q => q.g)]) if (o && o.visible) { o.visible = false; hidden.push(o); }
      const fog = scene.fog; scene.fog = null;
      renderer.render(scene, cam);
      const out = document.createElement('canvas'); out.width = out.height = size;
      const s = Math.min(W, H);
      out.getContext('2d').drawImage(cv, (W - s) / 2, (H - s) / 2, s, s, 0, 0, size, size);
      const url = out.toDataURL('image/jpeg', 0.82);
      scene.fog = fog; hidden.forEach(o => { o.visible = true; }); dirty = true;
      return url;
    },
    getName() { return P.name; }, wantName() { return P.want; }, set onLanding(f) { onLanding = f; }, set onName(f) { onName = f; },
    spectate(on) { spectateOn = !!on; if (spectateOn) { if (cfg.presenceUrl && !P.ws) presenceConnect(); } else if (!walking) presenceDisconnect(); },
    // v37 : demande les n messages précédant le message numéro `before` ; un ancien serveur ne répond pas (la page masque alors le bouton)
    requestHistory(before, n) { if (!P.ws || P.ws.readyState !== 1 || !P.id || !Number.isFinite(before)) return false; P.ws.send(JSON.stringify({ t: 'history', before, n: n || 50 })); return true; },
    set onHistory(f) { onHistory = f; },
    // 1.13.15 : voix (WebRTC) : voiceOK / voiceOn / voiceStart(avecMicro) / voiceStop / voiceTalk(b) / voiceVolume(0..1) / voiceInfo() / voiceStats() ; mode orateur : voiceSpeaker(cle, versId) / voiceSpeakerOff(cle) / voiceMute(cle, oui) ; onVoice(info) / onVoiceErr({why})
    get voiceOK() { return vOK(); }, get voiceOn() { return V.on; },
    voiceStart(mic) { return vStart(mic !== false); }, voiceStop() { vStop(); }, voiceTalk(b) { vTalk(b); }, voiceVolume(v) { vVol(v); }, voiceInfo() { return vInfo(); }, voiceStats() { return vStats(); },
    voiceSpeaker(key, to) {
      if (!vOK()) return false;
      const m = { t: 'speaker', cr: crF(), key: String(key || '').slice(0, 40) }; if (Number.isInteger(to)) m.to = to;
      P.ws.send(JSON.stringify(m)); return true;
    },
    voiceSpeakerOff(key) { if (!vOK()) return false; const m = { t: 'speaker', cr: crF(), off: true }; if (key) m.key = String(key).slice(0, 40); P.ws.send(JSON.stringify(m)); return true; },
     voiceDJ(key, to) { if (!P.ws || P.ws.readyState !== 1 || !P.id || !walking) return false; const m = { t: 'dj', cr: crF(), key: String(key || '').slice(0, 40) }; if (Number.isInteger(to)) m.to = to; P.ws.send(JSON.stringify(m)); return true; },
     voiceDJOff(key) { if (!P.ws || P.ws.readyState !== 1 || !P.id || !walking) return false; const m = { t: 'dj', cr: crF(), off: true }; if (key) m.key = String(key).slice(0, 40); P.ws.send(JSON.stringify(m)); return true; },
    voiceMute(key, on) { if (!vOK()) return false; const m = { t: 'speaker', cr: crF(), mute: on !== false }; if (key || V.djId !== P.id) m.key = String(key || '').slice(0, 40); P.ws.send(JSON.stringify(m)); return true; },   // 1.15.40 : le DJ designe, sans cle, n'envoie pas de cle (le serveur l'accepte sans)   // 1.13.19 : couper (true) ou rendre (false) les micros du public ; il faut un orateur
    voicePrivate(id) { return vPvInvite(id); }, voicePrivateAnswer(id, yes) { return vPvAnswer(id, yes !== false); }, voicePrivateEnd() { vPvEnd(true, '', 'me'); },   // 1.13.64 : voix privee a deux : invitation / reponse / fin ; onVoicePv({kind: invite|started|ended|declined|cancel, id, name, why})
    get onVoice() { return onVoice; }, set onVoice(f) { onVoice = f; }, set onDoorSound(f) { onDoorSound = typeof f === 'function' ? f : null; }, set onLamp(f) { onLamp = typeof f === 'function' ? f : null; }, set onSon(f) { onSon = typeof f === 'function' ? f : null; }, markClick: id => { if (zoneEditor) return false; const z = zones.find(q => q.id === id); if (z) return sonAmb(z) && sonClick(z); const F = FEU.feux.get(id), f = FX.byKey.get(id); if (F) feuClick(F); else if (f) fxClick([f]); return !!(F || f); }, feuxListe: () => [...FEU.feux.values()].map(F => ({ k: F.k, n: F.n, on: !feuOff(F), nodes: F.nodes.map(o => o.visible), src: F.src.map(s => s.n), seul: F.seul, lum: oarLights.filter(l => feuLampe(l) === F).map(oarLit) })), feuxInfo, feuxTous, set onTps(f) { onTps = typeof f === 'function' ? f : null; }, oarEffects: fxSet, fxLamps: () => oarLights.filter(l => l.fx).map(l => [l.name, oarLit(l)]), fxInfo: () => FX.list.map(f => ({ key: f.key, on: fxOn(f), dur: f.dur, zone: !!f.z, plans: f.nodes.map(o => o.visible), src: PS.src.filter(s => s.fx === f).map(s => s.n) })), oarTeleports: tpsSet, oarVehicles: vehSet, set onGear(f) { onGear = typeof f === 'function' ? f : null; }, set onMotor(f) { onMotor = typeof f === 'function' ? f : null; }, get driveInfo() { return DRIVE.on ? { v: DRIVE.v, gears: driveGears() ? DRIVE.veh.v.slice() : [], g: DRIVE.g, t: DRIVE.veh ? DRIVE.veh.t : '', sit: DRIVE.sp ? { p: DRIVE.sp.toArray(), yaw: DRIVE.sy } : null, afloat: !!(DRIVE.boat && DRIVE.boat.on), sub: !!(DRIVE.boat && DRIVE.boat.sub), fly: DRIVE.fly } : null; }, driveGear: d => driveGear(d), teleports: tpsList, teleportVide: tpsVide, lampInfo: () => oarLights.filter(l => l.cb !== null).map(l => ({ name: l.name, on: oarLit(l), key: l.key })), clicAt: (x, y) => { const c = clicAt(x, y); return c ? c.door ? 'door' : c.lamp ? 'lamp' : 'tp' : ''; }, set onVoiceErr(f) { onVoiceErr = f; }, set onVoicePv(f) { onVoicePv = f; }, set onLive(f) { onLive = f; }, set onSync(f) { onSync = typeof f === 'function' ? f : null; }, set onSyncErr(f) { onSyncErr = typeof f === 'function' ? f : null; }, syncCmd: syCmd, syncNow: syNow, syncGet: syGet, syncMode: syMode, syncState: (z, l) => SY.map.get(syKey(z, l)) || null, syncDrop(z, l) { SY.map.delete(syKey(z, l)); }, set onLight(f) { onLight = typeof f === 'function' ? f : null; }, set onLightErr(f) { onLightErr = typeof f === 'function' ? f : null; }, lightCmd, lightState: (z) => LIGHT.off.has(z) ? { off: true } : null, oarLights: oarLightsSet, oarLightMax, oarLightCap: OAR_MAX_HAUT, oarLightCount: () => oarLights.length, oarGlowCount: () => oarGlow.length, oarBrightCount: () => oarBrightM.length, oarOverviewInfo: () => oarOv ? { total: oarOv.tl.length, shown: oarOv.pts.visible ? oarOv.n : 0, off: !!oarOv.off, px: OAR_OV_PX, pos: Array.from(oarOv.pts.geometry.attributes.position.array.slice(0, 48), v => Math.round(v * 1000) / 1000) } : null, oarBrightInfo: () => oarBrightM.map(e => ({ name: e.name, emissive: e.m.emissive.getHexString(THREE.SRGBColorSpace), color: e.m.color.getHexString(THREE.SRGBColorSpace), map: !!e.m.emissiveMap })), /* 1.15.100 : objets fullbright sans lumiere (tests) */ oarGlowInfo: () => oarGlow.map(e => ({ i: e.i, name: oarLights[e.i].name, night: oarLights[e.i].nt, color: [e.m.color.r, e.m.color.g, e.m.color.b], emissive: e.m.emissive.getHexString(THREE.SRGBColorSpace), ei: e.m.emissiveIntensity })), oarDoors: doorsSet, doorInfo: () => DOOR.list.map(d => ({ key: d.key, open: d.open, s: d.s, d: d.d, close: d.close, n: d.nodes.length, p: d.nodes.map(e => e.o.position.toArray()), q: d.nodes.map(e => e.o.quaternion.toArray()), names: d.nodes.map(e => e.o.name) })), /* 1.15.272 : portes */ kfmInfo: () => KFM.list.map(e => ({ name: e.o.name, d: e.d, n: e.k.length, loin: e.o.userData.kfmLoin, bp: e.bp.toArray(), bq: e.bq.toArray(), p: e.o.position.toArray(), q: e.o.quaternion.toArray() })),   /* 1.15.269 : mouvements programmes (tests) */ oarFxCount: () => ({ tex: TA.list.length, spin: SPIN.list.length, kfm: KFM.list.length, doors: DOOR.list.length, flicker: oarFlickN, walls: oarLights.length, part: PS.src.length, flex: FLEX.list.length, text: FT.list.length, slides: SLI.list.length }), slideInfo: () => SLI.list.map(s => ({ key: s.key, i: s.i, n: s.n, every: s.every, faces: s.faces.map(q => ({ i: q.i, nom: q.x.img[q.i] || '', name: q.h.name })) })), oarSlides: slidesSet, textInfo: () => FT.vis.map(e => ({ t: e.t, pos: e.pos.toArray(), a: e.sp ? e.sp.material.opacity : 0, on: !!(e.sp && e.sp.parent && e.sp.visible), px: e.sp ? e.sp.userData.px : null })), flexMs: () => FLEX.ms, flexInfo: () => FLEX.list.map(e => ({ name: e.o.name, w: e.w, plie: !!e.geo, awake: e.awake, meshes: e.ms.length, dist: e.dist, tris: e.geo ? e.geo.map(h => h.g.index.count / 3) : [], bout: e.S ? e.S[e.n].p.toArray() : null })),   /* 1.15.261 : prims souples (tests) */   /* 1.15.239 : textures animees, objets qui tournent, flammes (cases de Reglages) */ oarParticles: psSet, psStep: (dt, n) => { psStep(dt, n || 0); }, psSources: () => PS.src.map(q => ({ name: q.name, w: q.w.toArray(), suit: !!q.sn, n: q.n })), psInfo: () => ({ sources: PS.src.length, count: PS.count, groups: [...PS.groups.values()].map(g => ({ key: g.key, add: g.add, n: g.list.length, visible: g.mesh.visible })), src: PS.src.map(s => ({ name: s.name, n: s.n, dead: s.dead, dist: s.dist, w: s.w.toArray() })) }), psParts: () => [...PS.groups.values()].flatMap(g => g.list.map(pa => ({ p: pa.p.toArray(), v: pa.v.toArray(), age: pa.age, add: g.add, c: [...g.col.array.slice(0, 4)] }))), psRnd: f => { PS.rnd = f || Math.random; }, /* 1.15.243 : particules (tests) */ texContCalc, /* 1.15.241 : formule des animations de texture continues (tests) */ spinInfo: () => SPIN.list.map(e => ({ name: e.o.name, w: e.w, ax: e.ax.toArray(), q: e.o.quaternion.toArray(), a: e.a })),   /* 1.15.238 : objets qui tournent (tests) */ oarLightInfo: () => oarPool.map(q => ({ pos: q.l.position.toArray(), intensity: q.l.intensity, distance: q.l.distance, decay: q.l.decay, color: q.l.color.getHexString(THREE.SRGBColorSpace), flicker: !!q.fl, base: q.fl ? q.b : q.l.intensity })),   /* 1.15.235 : flicker, base (intensite avant vacillement) */ /* 1.15.85 : lumieres de l'OAR (oarLightInfo : etat des PointLight, pour les tests) */ set onRadioCut(f) { onRadioCut = typeof f === 'function' ? f : null; }, set onRadioCutErr(f) { onRadioCutErr = typeof f === 'function' ? f : null; }, radioCutCmd, radioCutState: (z) => RADIOCUT.off.has(z) ? { off: true } : null,   // 1.13.67 : onLive(urls) : flux en direct de ma zone radio ([] : plus de direct)
   
    // 1.13.24 : moderation depuis la page (cle du salon) : modRequest(cle, 'list' | 'kick' | 'ban' | 'unban', { to, minutes, reason, at }) ; onMod({peers, bans}) ; onModErr({why})
    modRequest(key, act, o) {
      if (!P.ws || P.ws.readyState !== 1 || !P.id) return false;
      const m = { t: 'mod', cr: crF(), key: String(key || '').slice(0, 40), act: String(act) }; o = o || {};
      if (Number.isInteger(o.to)) m.to = o.to;
      if (Number.isFinite(o.minutes)) m.minutes = o.minutes;
      if (o.reason) m.reason = String(o.reason).slice(0, 80);
      if (Number.isFinite(o.at)) m.at = o.at;
      P.ws.send(JSON.stringify(m)); return true;
    },
    set onMod(f) { onMod = f; }, set onModErr(f) { onModErr = f; },
    // 1.12.30 : messages prives : sendDM(id, texte) ; onDM / onDMErr ; setIgnored(cles) remplace la liste des visiteurs ignores (chat, bulles et MP)
    sendDM(to, text) {
      const t = String(text || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, P.chatMax);
      if (!t || !Number.isInteger(to) || !P.dm || !walking || !P.ws || P.ws.readyState !== 1 || !P.id) return false;
      P.ws.send(JSON.stringify({ t: 'dm', to, text: t })); return true;
    },
    set onDM(f) { onDM = f; }, set onDMErr(f) { onDMErr = f; },
    setIgnored(keys) { P.ignored = new Set((Array.isArray(keys) ? keys : []).filter(k => typeof k === 'string' && k)); },
    setSoundRings(on) { SON.ronds = !!on; if (hoverZone && !SON.ronds) setHover(null); sonsVus(); },      // 1.16.101
    get chatMax() { return P.chatMax; },      // 1.16.100
    get dmOK() { return P.dm && walking && !!P.ws && P.ws.readyState === 1 && !!P.id; },
    sendChat(text) {
      const t = String(text || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, P.chatMax);
      if (!t || !P.ws || P.ws.readyState !== 1 || !P.id) return false;
      P.ws.send(JSON.stringify({ t: 'chat', text: t })); return true;
    },
    releaseKeys() { W.keys.clear(); },
    // v33 : touches fléchées tenues depuis la saisie du chat (les lettres vont dans le texte, les flèches déplacent l'avatar)
    holdKey(code, on) { if (!walking || !code.startsWith('Arrow')) return; if (on) W.keys.add(code); else W.keys.delete(code); },
    // v46 : flèches à l'écran : touche tenue (avancer, reculer, tourner, monter, descendre), saut, course allumée par un clic, vue globale pas à pas
    get moving() { return !!(CARRY.node && CARRY.free && !DRIVE.on); }, get movePrecise() { return !!CARRY.precise; }, set movePrecise(v) { CARRY.precise = !!v; },   // 1.15.181 : pave de deplacement
    moveStep(f, s, u) { return moveStep(f, s, u, CARRY.precise ? 0.01 : 0.1); }, moveTurn(sg) { return moveYaw(sg * (CARRY.precise ? Math.PI / 180 : Math.PI / 12)); }, moveFlip() { return moveFlip(); }, moveTilt(sg) { return moveFlip(sg * (CARRY.precise ? Math.PI / 180 : Math.PI / 12)); }, moveRoll(sg) { return moveFlip(sg * (CARRY.precise ? Math.PI / 180 : Math.PI / 12), true); }, /* 1.15.183 : roulis */ get camPos() { return camera.position.toArray(); },   // 1.15.182 : basculer autour de l'axe droite de la camera
    movePivot() { return moveYaw(Math.PI / 2); }, moveSize(sg) { return moveScale(Math.pow(CARRY.precise ? 1.01 : 1.1, sg)); }, moveReset, moveBy,
    padKey(code, on) { if (!['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'KeyA', 'KeyD', 'PageUp', 'PageDown'].includes(code)) return false; if (!walking) { W.keys.delete(code); return false; } if (DRIVE.on && driveGears() && (code === 'KeyA' || code === 'KeyD')) { if (on) driveGear(code === 'KeyD' ? 1 : -1); W.keys.delete(code); return true; } if (on) W.keys.add(code); else W.keys.delete(code); return true; },
    padJump() { if (!walking || W.fly || W.view === 'free') return false; W.jumpReq = true; return true; },
    get runLatch() { return !!W.runLatch && walking; }, set runLatch(v) { W.runLatch = !!v && walking; if (onView) onView(); },
    globalMove, globalTurn, globalZoom,
    // v33 : point de retour ({ pos, yaw, forF }), aller à, retour, vol, vues, couleur choisie, clignotement de bulle
    setHome(h) { home = h && Array.isArray(h.pos) && h.pos.length >= 3 && h.pos.every(Number.isFinite) ? { pos: h.pos.slice(0, 3), yaw: Number.isFinite(h.yaw) ? h.yaw : undefined, forF: !!h.forF } : null; },
    get home() { return home; }, goTo, returnHome, toggleFly, cycleView, setView,
    set onMouse(f) { onMouse = f; }, set onJump(f) { onJump = typeof f === 'function' ? f : null; }, set flyCheck(f) { flyCheck = typeof f === 'function' ? f : null; }, get canFly() { return canFly(); }, grabMouse, get mouseState() { return mouseState(); }, set onView(f) { onView = f; }, set onFly(f) { onFly = f; }, tickPresence(dt, now) { presenceTick(dt, now); },   // tickPresence : pas de présence à la main, pour les tests (bulle qui clignote)
    get viewName() { return VIEW_NAMES[W.view]; }, get view() { return W.view; }, get flying() { return W.fly; }, getHeading() {   // v37 : cap en degrés (0 = nord, sens horaire). Nord d'OpenSim = -Z du modèle ; + rotation de la région + cfg.northDeg
      let psi;
      if (walking) psi = W.yaw;
      else { const d = camera.getWorldDirection(new THREE.Vector3()); if (Math.hypot(d.x, d.z) < 1e-4) return null; psi = Math.atan2(-d.x, -d.z); }
      const deg = rotDeg() - psi * 180 / Math.PI + (Number(cfg.northDeg) || 0);
      return ((deg % 360) + 360) % 360;
    },
    get running() { return !!W.runOn && walking; },
    // v34 : la couleur choisie est envoyée au serveur aussitôt si la connexion est ouverte (sinon dans « hello ») ; l'avatar du visiteur la prend
    setMyColor(c) {
      P.myColor = Number.isInteger(c) && c >= 0 && c <= 0xFFFFFF ? c : null;
      pushColor();
      if (walking) updateSelf();
    },
    // 1.14.34 : type d'avatar choisi (0 a 7 : type * 2 + variante) : envoye au serveur aussitot si la connexion est ouverte (sinon dans « hello ») ; l'avatar du visiteur le prend
    setMyAvatar(a) {
      a = Number.isInteger(a) && a >= 0 && a < AV_N ? a : 0;
      if (a === P.myAv) return;
      P.myAv = a; pushAv();
      if (walking) updateSelf();
    },
    // 1.16.69 : avatar personnel : lecture et controle d'un GLB, apercu anime, mise en service (null : retour a la forme choisie)
    avatarLire, avatarScene, avatarLibere,
    setMonAvatar(A) { const v = MONAV; MONAV = A || null; monAvN++; if (selfAv) { disposeAvatar(selfAv); selfAv = null; } if (v && v !== MONAV) avatarLibere(v); if (walking) updateSelf(); dirty = true; },
    get monAvatar() { return MONAV; }, get monCorps() { return selfAv ? selfAv.userData.bodyG : null; },
    get noWalls() { return MUR.on; }, set noWalls(v) { murSet(v); }, set onNoWalls(f) { onMur = f; }, orbeRetire, get orbes() { return orbesLa().length; },   // 1.16.82
    get seated() { return !!W.seat; }, get adjusting() { return AJ.open && !!ajSiege(); }, set adjusting(v) { AJ.open = !!v && !!ajSiege(); }, get adjustFine() { return !!AJ.fin; }, set adjustFine(v) { AJ.fin = !!v; }, get adjustLie() { return AJ.l; }, set adjustLie(v) { if (ajSiege()) { AJ.l = !!v; ajGarde(); } },
    adjustStep: ajBouge, adjustTurn: ajTourne, adjustTilt: ajPenche, adjustReset: ajZero, adjustInfo: () => { const S = ajSiege(); return S ? { k: AJ.k, v: AJ.v.toArray(), a: AJ.a, l: AJ.l, i: ajInc(), yaw: ajYaw(), p: DRIVE.on ? DRIVE.sp.toArray() : W.pos.toArray() } : null; }, adjustKeep: pilGarde, adjustNoise: pilBruit, get motorOn() { return DRIVE.on && !!DRIVE.veh && !!CARRY.node && vehBruits(DRIVE.veh, CARRY.node).length > 0; }, get adjustVeh() { return DRIVE.on && isCreator162() && !!CARRY.node && pilTop(CARRY.node) === CARRY.node && !!vehOf(CARRY.node); }, reglageFin: () => { PORTE_UI = PIL_UI = DAN_UI = null; }, pilAxe, pilInfo: () => [...PIL].map(([ref, c]) => Object.assign({ ref }, c)), selfClick: ajClic, peerPoses: () => [...P.peers.values()].filter(q => q.g.visible).map(q => ({ id: q.id, sit: !!q.g.userData.sit, lie: !!q.g.userData.lie, inc: q.g.userData.inc || null, p: [q.tx, q.ty, q.tz], yaw: q.tyaw })),   // 1.16.10
    // 1.16.77 : danse
    set onGuide(f) { onGuide = typeof f === 'function' ? f : null; }, set onDanses(f) { onDanses = typeof f === 'function' ? f : null; }, set onDanse(f) { onDanse = typeof f === 'function' ? f : null; }, danses: () => danCharge().then(L => (L ? [...L].map(([k, x]) => [k, x.names]) : [])), danceInfo: () => ({ objs: [...DAN].map(([r, c]) => [r, c.d]), moi: danMoi, peers: [...P.peers.values()].map(q => danDe(q.g.userData.danse)) }), danceStop: danStop, danceClic: danClic,
    // 1.16.74 : taille de mon avatar en centimetres (20 a 500, 175 par defaut), quelle que soit sa forme
    setMyCm(v) { v = cmOk(v); if (v === P.myCm) return; P.myCm = v; pushCm(); if (selfAv) avTaille(selfAv, v); if (walking) walkStep(0); dirty = true; },
    get myCm() { return P.myCm; }, peerCm: () => [...P.peers.values()].map(q => q.g.userData.cm),
    get myAvatar() { return P.myAv; }, get hideNames() { return nomsOff; }, set hideNames(v) { nomsOff = !!v; if (walking) updateSelf(); dirty = true; }, get camFocus() { return ORB.f ? ORB.f.toArray() : null; },   // 1.16.81
    setMyGait(v) { v = v ? 1 : 0; if (v === P.myGait) return; P.myGait = v; pushAv(); if (walking) updateSelf(); dirty = true; }, get myGait() { return P.myGait; }, peerGaits: () => [...P.peers.values()].map(q => [q.g.userData.gait, !!(q.g.userData.bodyG.userData.glb && q.g.userData.bodyG.userData.glb.hom)]),   // 1.16.79
    // 1.14.34 : couleur actuelle de mon avatar (celle choisie, sinon celle tiree par le serveur, sinon le bleu par defaut)
    get myColorNow() { return P.myColor !== null ? P.myColor : (P.serverColor !== null ? P.serverColor : 0x3366cc); },
    // 1.14.35 : vignettes (adresses data: PNG, fond transparent) de plusieurs types d'avatar a une couleur, de trois quarts ; UN moteur de rendu a part, cree puis libere
    // aussitot (aucun contexte WebGL ne reste ouvert) ; rend une liste (null aux places non dessinees, ou partout si le navigateur ne sait pas : pas de WebGL)
    avatarPreviews(avs, color, w, h) {
      const out = (Array.isArray(avs) ? avs : []).slice(0, 8).map(() => null);
      let r = null;
      try {
        w = Math.max(16, Math.min(512, w | 0 || 144)); h = Math.max(16, Math.min(512, h | 0 || 180));
        color = Number.isInteger(color) && color >= 0 && color <= 0xFFFFFF ? color : 0x3366cc;
        r = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
        r.setPixelRatio(1); r.setSize(w, h, false); r.setClearColor(0x000000, 0);
        const sc = new THREE.Scene();
        sc.add(new THREE.HemisphereLight(0xffffff, 0x8f9aa8, 1.9));
        const dl = new THREE.DirectionalLight(0xffffff, 1.6); dl.position.set(-2, 3, -4); sc.add(dl);
        const cam = new THREE.PerspectiveCamera(26, w / h, 0.1, 50);
        cam.position.set(0, 1.0, -4.7); cam.lookAt(0, 0.92, 0);
        out.forEach((_, i) => {
          const av = avs[i], b = avatarBody(Number.isInteger(av) && av >= 0 && av < AV_N ? av : 0, color);
          b.rotation.y = -0.55; sc.add(b);   // face vers -Z, tournee un peu pour montrer le nez et le profil
          try { r.render(sc, cam); out[i] = r.domElement.toDataURL('image/png'); } catch (e) {}
          sc.remove(b); b.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
        });
      } catch (e) {}
      if (r) { try { r.dispose(); r.forceContextLoss(); } catch (e) {} }
      return out;
    },
    // v34 : clé d'identité du navigateur (lien personnel) : lecture, remplacement (la connexion est refaite pour que le serveur reconnaisse la clé)
    getUid() { return uid; },
    setUid(k) {
      if (!/^[0-9a-f]{32}$/.test(String(k))) return false;
      uid = String(k); try { localStorage.setItem('glb2html_uid', uid); } catch (_) {}
      if (P.ws) { const ws = P.ws; P.ws = null; P.id = null; try { ws.close(); } catch (_) {} clearPeers(); if (walking || spectateOn) presenceConnect(); }
      return true;
    },
    blinkBubble: blinkStart, blinkStop, get blinking() { return BL.on; }, set onBlink(f) { onBlink = f; }, set onBlinkEnd(f) { onBlinkEnd = f; },
    setName(n) { askName(n); },
    getPresence() { return { state: P.state, id: P.id, opened: P.opened, stopped: P.stopped, tries: P.retry, closeCode: P.closeCode, closeReason: P.closeReason, dm: P.dm, peers: [...P.peers.values()].map(q => ({ id: q.id, name: q.name, guide: q.guide, k: q.k, screen: peerScreen(q), pos: q.g.position.toArray(), visible: q.g.visible, bubble: !!q.bubble, bubbleVisible: !!q.bubble && q.bubble.visible, labelVisible: (q.g.children.find(o => o.isSprite && !o.userData.isBubble && !o.userData.isPulse) || { visible: null }).visible, blinking: !!q.blink, blinkHidden: q.blinkHidden || 0, color: q.color, av: q.av, stack: avatarStack(q) })) }; }, get walking() { return walking; },
    walkTick(dt) { if (walking) walkStep(dt); },
    refreshCollision() { KFM.ver++; if (TL.on) { mgridBuild(); for (const t of TL.tiles) if (t.state === 'ready' && t.grp) { t.state = 'building'; t.grid = null; t.gen = collisionGridSteps(t.grp, 3, parseIgnore(cfg.walkIgnore)); t.qAt = performance.now(); t.qFirst = true; t.gridCpu = 0; TL.gridQ.push(t); } } else if (walking && model) W.grid = withSolids(buildCollisionGrid(model, 3, parseIgnore(cfg.walkIgnore))); },
    teleportNdc(nx, ny) { return walkTeleport(nx, ny); },
    toggleWalk, pressF, recenterCam, startFly, walkStart, walkStop, teleportTo, peerList, markPeer, joinPeer, get marked() { return MARK.id; }, set onAvatar(f) { onAvatar = f; }, avatarsSite(l) { avSite.clear(); for (const [h, u] of l) avSite.set(h, u); }, avatarsInfo: () => ({ voit: [...P.peers.values()].filter(q => q.glbA).map(q => q.name), fichiers: AVG.size, max: P.avmax }), set onMarkEnd(f) { onMarkEnd = typeof f === 'function' ? f : null; },
    deletedList, restoreDeleted, restoreAllDeleted, deletedNear,   // 1.15.195
    modsList, modsKeep, modsKeepAll, get isCreator() { return isCreator162(); }, get importAllowed() { return importOK(); }, get danceAllowed() { return danDroit(); },   // 1.15.255
    lookAtPoint,
    getWalk() { return { pos: W.pos.toArray(), yaw: W.yaw, pitch: W.pitch, grounded: W.grounded, tris: W.grid ? W.grid.count : 0, flying: W.fly, view: W.view, camYaw: W.view === 'tps' ? W.tyaw : (W.view === 'free' ? W.cyaw : W.yaw), tpsDist: W.tdist, camPitch: W.view === 'tps' ? W.tpitch : (W.view === 'free' ? W.cpitch : W.pitch), running: W.run.size > 0 || W.keys.has('ShiftLeft') || W.keys.has('ShiftRight') || !!W.runLatch, cam: camera.position.toArray(), selfVisible: !!(selfAv && selfAv.visible) }; }, get fit() { return fit; }, requestRender() { dirty = true; }
  };
}
