#!/usr/bin/env python3
"""Tests 1.14.34 (page) : types d'avatar (quille, humanoide, robot, animal doux ; masculin ou feminin).

Pages ouvertes dans Chromium sans tete (sol plat synthetique) avec le vrai presence_server.py : les 8 formes (dimensions, hauteurs du nom et du losange
inchangees, couleur, petit nez des humanoides), choix dans les Reglages vu en direct par un autre visiteur et retenu apres rechargement, marche animee,
compatibilite avec un serveur qui ne connait pas le champ (quille). Variable facultative AVATARS_PNG : enregistre une image des 8 avatars (de face puis de dos).

Prerequis : pip install playwright websockets ; python build.py avant.   Variables facultatives : THREE_DIR, CHROMIUM.   Lancer : python tests/avatars_page.py
"""
import os as _os_lang; _os_lang.environ["WEB3D_LANG"] = "fr"
import asyncio, json, os, pathlib, re, shutil, socket, struct, subprocess, sys, tempfile, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
import glbfab
from vider_tube import vider

DIST = ROOT / "dist"
tmp = pathlib.Path(tempfile.mkdtemp(prefix="glb2html_av_"))
vend = ["--vendor", os.environ["THREE_DIR"]] if os.environ.get("THREE_DIR") else []
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)), flush=True)


def run(script, *a, cwd=None, ok=True):
    r = subprocess.run([sys.executable, str(script), *map(str, a)], capture_output=True, text=True, cwd=cwd or tmp)
    if ok and r.returncode:
        sys.exit(f"[ECHEC] {script.name} {' '.join(map(str, a))}\n{r.stdout}{r.stderr}")
    return r


def html(*a, ok=True):
    return run(DIST / "glb2html.py", *a, *vend, ok=ok)


def port_libre():
    with socket.socket() as so:
        so.bind(("127.0.0.1", 0))
        return so.getsockname()[1]


def attendre_port(port, proc, nom):
    for _ in range(80):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
            return
        except OSError:
            time.sleep(0.1)
    proc.kill()
    sys.exit(f"[ECHEC] {nom} ne démarre pas")


def serveur(dossier):
    port = port_libre()
    proc = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=dossier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    attendre_port(port, proc, "http.server")
    return proc, port


def lancer_presence():
    port = port_libre()
    proc = subprocess.Popen([sys.executable, str(DIST / "presence_server.py"), "--host", "127.0.0.1", "--port", str(port), "--identities", ""],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tmp)
    vider(proc)      # Windows : un tube non lu se remplit (4 Ko) et bloque le serveur
    attendre_port(port, proc, "presence_server")
    return proc, port


def sol_glb(path):
    pos = struct.pack("<12f", -20, 0, -20, 20, 0, -20, 20, 0, 20, -20, 0, 20)
    blob = pos + struct.pack("<6H", 0, 2, 1, 0, 3, 2) + b"\0\0"
    g = {"asset": {"version": "2.0"}, "buffers": [{"byteLength": len(blob)}],
         "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 48}, {"buffer": 0, "byteOffset": 48, "byteLength": 12}],
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": 4, "type": "VEC3", "min": [-20, 0, -20], "max": [20, 0, 20]},
                       {"bufferView": 1, "componentType": 5123, "count": 6, "type": "SCALAR"}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
         "nodes": [{"mesh": 0, "name": "sol"}], "scenes": [{"nodes": [0]}], "scene": 0}
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    path.write_bytes(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


# ---------- fabrication ----------
import math
print("--- 0. fabrication des pages")
presence, pport = lancer_presence()
PURL = f"ws://127.0.0.1:{pport}"
site = tmp / "site"
site.mkdir()
sol_glb(site / "sol.glb")
(tmp / "z.json").write_text(json.dumps([{"id": "default", "type": "spawn", "x": 0, "y": 15, "z": 0, "yaw": 0.0}]), encoding="utf-8")
base = ["--shared-shell", "--zones", tmp / "z.json", "--no-sea", "--target", "0,0,0", "--room", "tav", *vend]
html(site / "sol.glb", "-o", site / "Avatars.html", *base, "--presence-url", PURL)
FAKE_PORT = port_libre()
html(site / "sol.glb", "-o", site / "Ancien.html", *base, "--presence-url", f"ws://127.0.0.1:{FAKE_PORT}")
rapport(True, "pages generees")

STUB = """(() => {
  let el = null;
  Object.defineProperty(document, 'pointerLockElement', { get: () => el, configurable: true });
  Element.prototype.requestPointerLock = function () { el = this; setTimeout(() => document.dispatchEvent(new Event('pointerlockchange')), 0); };
  document.exitPointerLock = () => { el = null; setTimeout(() => document.dispatchEvent(new Event('pointerlockchange')), 0); };
})();"""

# liste des avatars visibles de la scene : type, nombre de formes, hauteurs (repere de l'avatar), pieces teintees, petit nez, articulations
LISTE = """() => { const v = window.__viewer, out = [], V3 = v.scene.position.constructor;
  v.scene.traverse(g => { if (!g.userData || !g.userData.bodyG || !g.visible) return;
    g.updateMatrixWorld(true);
    let y0 = 1e9, y1 = -1e9, n = 0, nose = 0, clair = 0, queue = 0; const tint = [];
    g.userData.bodyG.traverse(m => { if (!m.isMesh) return; n++; m.updateWorldMatrix(true, false);
      m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox;
      for (const x of [b.min.x, b.max.x]) for (const y of [b.min.y, b.max.y]) for (const z of [b.min.z, b.max.z]) { const p = new V3(x, y, z).applyMatrix4(m.matrixWorld); y0 = Math.min(y0, p.y - g.position.y); y1 = Math.max(y1, p.y - g.position.y); }
      if (m.userData.tint) tint.push(m.material.color.getHex());
      if (m.material.color.getHex() === 0xeaf0fb) clair++;
      if (m.userData.tint && m.position.z > 0.3 && m.position.y < 0.6) queue++;
      if (m.geometry.type === 'ConeGeometry' && m.position.z < -0.15 && m.position.y > 1.4 && Math.abs(m.rotation.x + Math.PI / 2) < 0.01) nose++; });
    const bc = g.userData.beacon && g.userData.beacon.children[0];
    out.push({ av: g.userData.av, n, y0, y1, nose, clair, queue, tint, beacon: bc ? bc.material.color.getHex() : null, limbs: g.userData.bodyG.userData.limbs.map(l => l.o.rotation.x), pos: g.position.toArray(), bob: g.userData.bodyG.position.y }); });
  return out; }"""


class Onglet:
    def __init__(self, br):
        self.br, self.errs = br, []

    async def ouvrir(self, url, ctx=None):
        self.ctx = ctx or await self.br.new_context(locale="fr-FR", viewport={"width": 1000, "height": 700})
        await self.ctx.add_init_script(STUB)
        self.pg = await self.ctx.new_page()
        self.pg.on("pageerror", lambda e: self.errs.append(str(e)))
        self.pg.on("console", lambda m: self.errs.append("console.error " + m.text) if m.type == "error" and "WebSocket" not in m.text and "404" not in m.text else None)
        await self.pg.goto(url)
        await self.pg.wait_for_function("document.getElementById('msg') === null && window.__viewer", timeout=40000)
        return self

    async def ev(self, js, arg=None):
        return await self.pg.evaluate(js, arg)

    async def walk(self, pos=(0, 15, 6), yaw=0):
        await self.ev("([p, y]) => window.__viewer.walkStart({ pos: p, yaw: y })", [list(pos), yaw])
        await self.pg.wait_for_function("window.__viewer.walking", timeout=10000)


async def main():
    import websockets
    from playwright.async_api import async_playwright
    COL = [0x3366cc, 0xcc3333, 0x33aa55, 0xddaa22, 0x9944cc, 0x22aaaa, 0xdd6699, 0x888888]
    fakes = []

    async def drain(ws):
        try:
            async for _ in ws:
                pass
        except Exception:
            pass

    for i in range(8):
        ws = await websockets.connect(PURL)
        await ws.send(json.dumps({"t": "hello", "room": "tav", "name": "P%d" % i, "uid": chr(97 + i) * 20, "color": COL[i], "av": i}))
        await ws.recv()
        await ws.send(json.dumps({"t": "pos", "p": [-3.5 + i, 15, 0], "yaw": math.pi}))
        asyncio.ensure_future(drain(ws))
        fakes.append(ws)
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)
        proc, port = serveur(site)
        base_url = f"http://127.0.0.1:{port}/index.html?region="
        try:
            print("--- 1. les 8 formes (huit visiteurs, un par type)")
            A = await Onglet(br).ouvrir(base_url + "Avatars#name=Alice")
            await A.walk((0, 15, 6))
            for _ in range(80):
                await A.ev("window.__viewer.walkTick(0.05)")
                if await A.ev("window.__viewer.getWalk().grounded"):
                    break
            await A.pg.wait_for_function("window.__viewer.getPresence().peers.length === 8", timeout=20000)
            await A.pg.wait_for_timeout(600)
            L = sorted(await A.ev(LISTE), key=lambda o: o["av"])
            rapport([o["av"] for o in L] == list(range(8)), "huit avatars de huit types differents", [o["av"] for o in L])
            pres = {q["name"]: q for q in await A.ev("window.__viewer.getPresence().peers")}
            rapport(all(pres["P%d" % i]["av"] == i for i in range(8)), "le serveur transmet le type de chacun (welcome)", {k: v["av"] for k, v in pres.items()})
            for o in L:
                nom = "type %d" % o["av"]
                rapport(o["n"] >= 3 and -0.02 <= o["y0"] <= 0.12 and 1.6 <= o["y1"] <= 1.86, nom + " : dimensions (pieds au sol, sommet entre 1,6 et 1,86 m)", (o["n"], round(o["y0"], 3), round(o["y1"], 3)))
                rapport(o["tint"] and all(c == COL[o["av"]] for c in o["tint"]) and o["beacon"] == COL[o["av"]], nom + " : corps et losange a la couleur du visiteur", (o["tint"], o["beacon"]))
                st = pres["P%d" % o["av"]]["stack"]
                rapport(st["label"]["bottom"] > o["y1"] + 0.05 and st["beacon"]["bottom"] > st["label"]["top"], nom + " : le nom et le losange restent au-dessus de la tete", (st["label"], st["beacon"], o["y1"]))
            rapport(all(o["nose"] == 1 for o in L if o["av"] in (2, 3)), "humanoides (masculin et feminin) : un petit nez tourne vers l'avant", [(o["av"], o["nose"]) for o in L])
            rapport(all(len(o["limbs"]) == 4 for o in L if o["av"] in (2, 3, 4, 5)) and all(len(o["limbs"]) == 0 for o in L if o["av"] in (0, 1, 6, 7)), "articulations : quatre pour humanoides et robots, aucune pour quille et animal", [(o["av"], len(o["limbs"])) for o in L])
            rapport(all(o["clair"] == 0 for o in L if o["av"] in (6, 7)) and all(o["queue"] == 1 for o in L if o["av"] in (6, 7)), "animal doux : plus de tache claire sous le museau (prise pour une bouche), une petite queue a la place", [(o["av"], o["clair"], o["queue"]) for o in L if o["av"] in (6, 7)])
            if os.environ.get("AVATARS_PNG"):
                dest = pathlib.Path(os.environ["AVATARS_PNG"])
                cache = await A.pg.add_style_tag(content="body *{visibility:hidden!important} canvas{visibility:visible!important}")   # image : la scene seule, sans les fenetres
                await A.pg.screenshot(path=str(dest.with_name(dest.stem + "_face" + dest.suffix)))
                for i, ws in enumerate(fakes):
                    await ws.send(json.dumps({"t": "pos", "p": [-3.5 + i, 15, 0], "yaw": 0}))
                await A.pg.wait_for_timeout(1500)
                await A.pg.screenshot(path=str(dest.with_name(dest.stem + "_dos" + dest.suffix)))
                for i, ws in enumerate(fakes):
                    await ws.send(json.dumps({"t": "pos", "p": [-3.5 + i, 15, 0], "yaw": math.pi}))
                await cache.evaluate("e => e.remove()")
            print("--- 2. choix dans les Reglages, vu en direct, retenu apres rechargement")
            B = await Onglet(br).ouvrir(base_url + "Avatars#name=Bob")
            await B.walk((6, 15, 6))
            await B.pg.wait_for_function("window.__viewer.getPresence().peers.some(q => q.name === 'Alice')", timeout=20000)
            alice = lambda: B.ev("(window.__viewer.getPresence().peers.find(q => q.name === 'Alice') || {}).av")
            rapport(await alice() in (0, None), "Alice arrive en quille (choix par defaut)", await alice())
            await A.ev("() => { const s = document.getElementById('visAvSex'); s.value = '0'; s.dispatchEvent(new Event('change')); document.getElementById('visAvT1').click(); }")
            try:
                await B.pg.wait_for_function("(window.__viewer.getPresence().peers.find(q => q.name === 'Alice') || {}).av === 2", timeout=10000)
            except Exception:
                print("DEBUG", await alice(), await A.ev("localStorage.getItem('glb2html_visitor')"))
                raise
            rapport(True, "Bob voit Alice passer en humanoide masculin (type 2) en direct")
            await A.ev("() => { const s = document.getElementById('visAvSex'); s.value = '1'; s.dispatchEvent(new Event('change')); }")
            await B.pg.wait_for_function("(window.__viewer.getPresence().peers.find(q => q.name === 'Alice') || {}).av === 3", timeout=10000)
            rapport(True, "puis en humanoide feminin (type 3)")
            await A.ev("window.__viewer.setView('tps')")
            moi = [o for o in await A.ev(LISTE) if abs(o["pos"][0]) < 0.5 and abs(o["pos"][2] - 6) < 1.5]
            rapport(len(moi) == 1 and moi[0]["av"] == 3 and moi[0]["nose"] == 1, "a la troisieme personne, Alice voit son propre avatar humanoide feminin avec son nez", moi)
            bl = await B.ev("(() => { const a = window.__viewer.getPresence().peers.find(q => q.name === 'Alice'); return a.stack.label ? a.stack.label.y : null; })()")
            rapport(bl is not None, "le nom d'Alice est conserve apres le changement de forme", bl)
            await A.ev("window.__viewer.setMyColor(0x12ab34)")
            await B.pg.wait_for_function("(window.__viewer.getPresence().peers.find(q => q.name === 'Alice') || {}).color === 0x12ab34", timeout=10000)
            teintes = [o for o in await B.ev(LISTE) if o["av"] == 3 and o["tint"] and o["tint"][0] == 0x12ab34]
            rapport(teintes and all(c == 0x12ab34 for c in teintes[0]["tint"]) and teintes[0]["beacon"] == 0x12ab34, "la couleur choisie teint aussi la nouvelle forme (vetements et losange)", teintes)
            print("--- 2b. rangee de quatre vignettes (variante choisie), type repere")
            RANGEE = """() => [0, 1, 2, 3].map(i => { const b = document.getElementById('visAvT' + i), im = b.querySelector('img');
                return { pressed: b.getAttribute('aria-pressed'), etoile: b.textContent.startsWith('\u2605'), bord: getComputedStyle(b).borderTopWidth, src: im.hidden ? null : im.src }; })"""
            await A.pg.wait_for_function("[0, 1, 2, 3].every(i => { const im = document.querySelector('#visAvT' + i + ' img'); return !im.hidden && im.src.startsWith('data:image/png'); })", timeout=15000)
            r1 = await A.ev(RANGEE)
            rapport(all(x["src"] and x["src"].startswith("data:image/png") and len(x["src"]) > 1500 for x in r1) and len({x["src"] for x in r1}) == 4, "quatre vignettes PNG differentes dans les Reglages", [x["src"] and len(x["src"]) for x in r1])
            rapport([x["pressed"] for x in r1] == ["false", "true", "false", "false"] and [x["etoile"] for x in r1] == [False, True, False, False] and [x["bord"] for x in r1] == ["1px", "3px", "1px", "1px"],
                    "le type choisi (humanoide) est repere par un cadre epais et une etoile, pas seulement par la couleur", r1)
            pix = await A.ev('''async (u) => { const im = new Image(); im.src = u; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
                const x = c.getContext('2d'); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0, col = {};
                for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 200) { n++; const k = (d[i] >> 5) + '-' + (d[i + 1] >> 5) + '-' + (d[i + 2] >> 5); col[k] = 1; }
                return { w: im.width, h: im.height, n, couleurs: Object.keys(col).length, total: d.length / 4 }; }''', r1[1]["src"])
            rapport(pix["w"] == 144 and pix["h"] == 180 and 0.05 < pix["n"] / pix["total"] < 0.7 and pix["couleurs"] >= 4, "une vignette n'est pas vide : personnage, fond transparent, plusieurs teintes", pix)
            await A.ev("() => { const s = document.getElementById('visAvSex'); s.value = '0'; s.dispatchEvent(new Event('change')); }")
            await A.pg.wait_for_function("(a) => document.querySelector('#visAvT1 img').src !== a", arg=r1[1]["src"], timeout=10000)
            r2 = await A.ev(RANGEE)
            rapport([x["src"] for x in r2] != [x["src"] for x in r1] and r2[1]["pressed"] == "true", "la rangee est refaite avec la variante choisie (masculin), le meme type reste repere")
            await A.ev("() => { const s = document.getElementById('visAvSex'); s.value = '1'; s.dispatchEvent(new Event('change')); }")
            await A.ev("document.getElementById('visAvT3').click()")
            await A.pg.wait_for_function("document.getElementById('visAvT3').getAttribute('aria-pressed') === 'true'", timeout=5000)
            r3 = await A.ev(RANGEE)
            rapport([x["pressed"] for x in r3] == ["false", "false", "false", "true"] and r3[3]["etoile"] and not r3[1]["etoile"], "un clic sur une vignette choisit ce type (animal doux) et deplace le repere", r3)
            await A.ev("""() => { const cb = document.getElementById('visColorOn'); cb.checked = true; cb.dispatchEvent(new Event('change'));
                const i = document.getElementById('visColor'); i.value = '#dd2222'; i.dispatchEvent(new Event('input')); }""")
            await A.pg.wait_for_function("(a) => document.querySelector('#visAvT0 img').src !== a", arg=r3[0]["src"], timeout=10000)
            rapport(True, "les vignettes changent avec la couleur choisie")
            await A.ev("document.getElementById('visAvT1').click()")
            stock = json.loads(await A.ev("localStorage.getItem('glb2html_visitor')"))
            rapport(stock.get("avType") == 1 and stock.get("avSex") == 1, "le choix est retenu dans le navigateur", stock)
            ctx = A.ctx
            await A.pg.close()
            A2 = await Onglet(br).ouvrir(base_url + "Avatars#name=Alice", ctx=ctx)
            await A2.walk((0, 15, 6))
            rapport(await A2.ev("[document.getElementById('visAvT1').getAttribute('aria-pressed'), document.getElementById('visAvSex').value, window.__viewer.myAvatar]") == ["true", "1", 3], "apres rechargement : la variante, le type repere et l'avatar sont restaures")
            await B.pg.wait_for_function("(window.__viewer.getPresence().peers.find(q => q.name === 'Alice') || {}).av === 3", timeout=15000)
            rapport(True, "Bob revoit Alice en type 3 apres sa reconnexion (hello)")
            A = A2
            print("--- 3. marche animee")
            await A.ev("window.__viewer.setView('tps')")
            await A.ev("() => window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyW' }))")
            vus = []
            for i in range(16):
                await A.ev("window.__viewer.walkTick(0.06)")
                await A.pg.wait_for_timeout(60)
                if i >= 6:
                    mp = await A.ev("window.__viewer.getWalk().pos")
                    la = [max(abs(x) for x in o["limbs"]) for o in await A.ev(LISTE) if o["av"] == 3 and abs(o["pos"][0] - mp[0]) < 0.3 and abs(o["pos"][2] - mp[2]) < 0.3 and o["limbs"]]
                    lb = [max(abs(x) for x in o["limbs"]) for o in await B.ev(LISTE) if o["av"] == 3 and math.hypot(o["pos"][0] - mp[0], o["pos"][2] - mp[2]) < 2.5 and o["limbs"]]
                    vus.append((max(la or [0]), max(lb or [0])))
            await A.ev("() => window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW' }))")
            rapport(max(v[0] for v in vus) > 0.15, "en marchant, bras et jambes d'Alice se balancent (sa vue)", [round(v[0], 2) for v in vus])
            rapport(max(v[1] for v in vus) > 0.1, "Bob voit Alice marcher (balancement chez un autre visiteur)", [round(v[1], 2) for v in vus])
            for _ in range(14):
                await A.ev("window.__viewer.walkTick(0.06)")
                await A.pg.wait_for_timeout(60)
            mp = await A.ev("window.__viewer.getWalk().pos")
            arret = [o for o in await A.ev(LISTE) if abs(o["pos"][0] - mp[0]) < 0.05 and abs(o["pos"][2] - mp[2]) < 0.05]
            rapport(arret and max(abs(x) for x in arret[0]["limbs"]) < 0.02, "a l'arret, les membres reviennent au repos", arret and arret[0]["limbs"])
            print("--- 4. un serveur qui ne connait pas le champ (ancien serveur)")
            recus = []

            async def ancien(ws):
                recus.append(json.loads(await ws.recv()))
                await ws.send(json.dumps({"t": "welcome", "id": 1, "name": "Zoe", "color": 0x112233, "peers": [{"id": 2, "name": "Old", "color": 0xff0000, "k": "kk", "p": [0, 0, 0], "yaw": 0}],
                                          "history": [], "role": "walker", "dm": True, "voice": False, "ice": [], "speaker": 0, "mute": False, "now": time.time(), "sync": []}))
                try:
                    async for m in ws:
                        recus.append(json.loads(m))
                except Exception:
                    pass

            srv = await websockets.serve(ancien, "127.0.0.1", FAKE_PORT)
            Z = await Onglet(br).ouvrir(f"http://127.0.0.1:{port}/index.html?region=Ancien#name=Zoe")
            await Z.walk((0, 15, 6))
            await Z.pg.wait_for_function("window.__viewer.getPresence().peers.length === 1", timeout=15000)
            await Z.pg.wait_for_timeout(300)
            old = [o for o in await Z.ev(LISTE)]
            rapport(len(old) == 1 and old[0]["av"] == 0, "un pair sans champ « av » (ancien serveur) s'affiche en quille", old)
            rapport(recus and recus[0].get("t") == "hello" and "av" not in recus[0], "le hello d'un visiteur en quille ne contient pas le champ « av »", recus[:1])
            await Z.ev("document.getElementById('visAvT3').click()")
            await Z.pg.wait_for_timeout(700)
            rapport(any(m.get("t") == "av" and m.get("av") == 6 for m in recus), "le changement part au serveur en message {t:'av'}", [m for m in recus if m.get("t") != "pos"])
            srv.close()
            rapport(not (A.errs or B.errs or Z.errs), "aucune erreur JavaScript", A.errs + B.errs + Z.errs)
            for x in (A, B, Z):
                await x.ctx.close()
        finally:
            await br.close()
            proc.terminate()
    for ws in fakes:
        await ws.close()


try:
    asyncio.run(main())
finally:
    presence.terminate()
print("\nRESULTAT : " + ("tout est bon" if not bad else "%d echec(s)" % bad))
sys.exit(1 if bad else 0)
