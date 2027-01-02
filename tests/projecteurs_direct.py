#!/usr/bin/env python3
"""Tests 1.17.23 : projecteurs regles en direct par le DJ (couleur, force, balayage), vrai presence_server.py, vraie page, Chromium.

Verifie :
1.  serveur : {t:'lightset', l:[...]} avec la cle : tout le salon recoit l'etat entier ; ce qui n'est pas donne reste ; un arrivant le recoit ; valeurs fausses
    ignorees ; sans cle : refuse ; off : reglages du createur ; salon vide : tout est oublie ; une page plus ancienne ne recoit aucun message light ;
2.  page (createur avec cle, puis DJ designe sans cle) : " Regler " sur la ligne d'un projecteur et d'un groupe ; couleur, force et balayage vus chez l'autre visiteur, dans la vraie lumiere ; meme point
    vise chez les deux ; arret sur place ; vitesse changee sans saut ; un trajet enregistre est suivi, sinon un cercle ; retour aux reglages du createur ;
    une valeur lachee en fin de glisse arrive bien ; le mode " Zones " montre les reglages du createur ;
3.  page du createur sans serveur, et avec un serveur d'avant la 1.17.23 : il voit son changement, et un message le previent dans le second cas.
Non teste : Windows, Edge, vraie carte graphique. Lancer : python tests/projecteurs_direct.py (apres python build.py)
"""
import asyncio, functools, hashlib, http.server, json, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import websockets

SALON, CLE, SEL = "direct", "ABCD-EFGH-JKMN", "sel-direct"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def fichier_cles():
    h = hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest()
    p = tmp / "cles_direct.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": h, "added": 0}}}), encoding="utf-8")
    return str(p)


async def client(port, nom, uid):
    ws = await websockets.connect(f"ws://127.0.0.1:{port}")
    await ws.send(json.dumps({"t": "hello", "room": SALON, "name": nom, "uid": uid * 24, "spectator": True}))
    while True:
        m = json.loads(await asyncio.wait_for(ws.recv(), 5))
        if m.get("t") == "welcome":
            return ws, m


async def lire(ws, duree=0.6):
    out, fin = [], time.monotonic() + duree
    while time.monotonic() < fin:
        try:
            out.append(json.loads(await asyncio.wait_for(ws.recv(), max(0.05, fin - time.monotonic()))))
        except asyncio.TimeoutError:
            break
    return [m for m in out if m.get("t") in ("light", "lightset", "lighterr")]


async def serveur_seul(port):
    print("--- serveur")
    A, wa = await client(port, "Regie", "a")
    B, _ = await client(port, "Public", "b")
    rapport(wa.get("lightset") == [], "accueil : liste vide, la page sait que le serveur connait ce message", wa.get("lightset"))

    async def dit(ws, l, cle=CLE):
        await ws.send(json.dumps({"t": "lightset", "l": l, "key": cle})); await asyncio.sleep(0.15)
    await dit(A, [{"zone": "p1", "c": "#FF2020"}, {"zone": "p2", "i": 3}])
    r = await lire(B)
    rapport(len(r) == 1 and r[0]["t"] == "lightset" and r[0]["l"] == [{"c": "#ff2020", "zone": "p1"}, {"i": 3, "zone": "p2"}], "un seul message pour deux projecteurs, aucun message light", r)
    await dit(A, [{"zone": "p1", "b": {"on": True, "v": 4, "p": 1.5}}])
    r = await lire(B)
    e = r[0]["l"][0] if r else {}
    rapport(e.get("c") == "#ff2020" and e.get("b", {}).get("v") == 4 and abs(e["b"]["t"] - time.time()) < 3, "la couleur d'avant reste, le balayage recoit l'heure du serveur", r)
    C, w = await client(port, "Arrivant", "c")
    rapport([x["zone"] for x in w.get("lightset", [])] == ["p1", "p2"] and w["lightset"][0]["c"] == "#ff2020", "un arrivant recoit les reglages du moment", w.get("lightset"))
    await C.close()
    await dit(A, [{"zone": "p3", "c": "rouge"}, {"zone": "p3", "i": 99}, {"zone": "p3", "i": True}, {"zone": 7, "i": 1}, 5, {"zone": "p3", "b": {"on": 1, "v": 2, "p": 0}}])
    await dit(A, "x")
    rapport(not await lire(B), "valeurs fausses : rien n'est diffuse")
    await lire(A, 0.3); await dit(B, [{"zone": "p1", "c": "#00ff00"}], "")
    rb, ra = await lire(B), await lire(A, 0.3)
    rapport([m["t"] for m in rb] == ["lighterr"] and rb[0]["why"] == "key" and not ra, "sans cle ni DJ : refuse, rien ne change", (rb, ra))
    await dit(A, [{"zone": "p1", "off": True}])
    r = await lire(B)
    rapport(r and r[0]["l"] == [{"zone": "p1"}], "off : retour aux reglages du createur", r)
    await A.close(); await B.close(); await asyncio.sleep(0.5)
    D, w = await client(port, "Lendemain", "d")
    rapport(w.get("lightset") == [], "salon vide : tout est oublie", w.get("lightset"))
    await D.close()


WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
REGLER = "(re => { const w = %s; const r = w && [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); const b = r && r.querySelector('button[data-act=\"prj:set\"]'); if (!b) return false; b.click(); return true; })" % WIN
ACT = "(a => { const b = document.querySelector('#regWin button[data-act=\"' + a + '\"]'); if (!b || b.disabled) return false; b.click(); return true; })"
CURSEUR = "(([id, L]) => { const e = document.getElementById(id); for (const v of L) { e.value = v; e.dispatchEvent(new Event('input')); } e.dispatchEvent(new Event('change')); })"
# lumiere reelle d'un projecteur, trouvee par sa place : couleur, intensite (60 = force 1), point vise
LUMI = "(x => { let r = null; window.__v.scene.traverse(o => { if (o.isSpotLight && o.intensity > 0 && Math.abs(o.position.x - x) < 0.01) r = { c: '#' + o.color.getHexString(), i: Math.round(o.intensity / 0.6) / 100, t: o.target.position.toArray() }; }); return r; })"
AIM = "(id => window.__v.lightAim(id))"
ecart = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def page(site, nom, port, *opts):
    zones = [{"id": "face", "label": "face", "light": True, "x": 0, "y": 20, "z": 0, "aim": [0, 15, 5], "group": "scene"},
             {"id": "cour", "label": "cour", "light": True, "x": -5, "y": 20, "z": 0, "aim": [-5, 15, 5], "group": "scene"},
             {"id": "solo", "label": "solo", "light": True, "x": 9, "y": 20, "z": 0, "aim": [9, 15, 0], "color": "#3060ff", "intensity": 2},
             {"id": "trajet", "label": "trajet", "light": True, "x": 5, "y": 20, "z": 0, "sweep": [[5, 15, 0], [5, 15, 8]], "speed": 1}]
    (tmp / "z.json").write_text(json.dumps(zones), encoding="utf-8")
    out = site / nom
    html(site / "sol.glb", "-o", out, "--zones", tmp / "z.json", "--no-sea", *(["--presence-url", f"ws://127.0.0.1:{port}", "--room", SALON] if port else []), *opts)
    t = out.read_text(encoding="utf-8")
    a = "const viewer = createViewer("
    assert a in t
    t = t.replace(a, "const viewer = window.__v = createViewer(", 1)
    if nom != "p.html":
        b = '"version":'
        assert b in t
        t = t.replace(b, '"Creator":true,' + b, 1)
    out.write_text(t, encoding="utf-8")


async def ouvre(br, url, ligne=True):
    o = await Onglet(br).ouvrir(url, init=None, viewer=False)
    await o.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=180000)
    await o.ev("window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })")
    if ligne:
        await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
    return o


async def attend(o, js, quoi):
    try:
        await o.pg.wait_for_function(js, timeout=15000); rapport(True, quoi)
    except Exception:
        rapport(False, quoi, await o.ev("[0, -5, 9, 5].map(%s)" % LUMI))


async def main():
    ps, pport = lancer_presence("--visits-keys", fichier_cles(), "--lang", "fr", "--max-per-ip", "50")
    await serveur_seul(pport)
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); sol_glb(site / "sol.glb")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    web = f"http://127.0.0.1:{srv.server_address[1]}/"
    page(site, "p.html", pport)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- page : deux visiteurs")
            A, B = await ouvre(br, web + "p.html"), await ouvre(br, web + "p.html")
            await A.ev("localStorage.setItem([...Object.keys(localStorage)].find(k => /vkey/.test(k)) || 'x', '')")
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000)
            await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE))
            await A.pg.wait_for_timeout(1300)
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_timeout(900)
            rapport(await B.ev("document.getElementById('djBtn').hidden"), "un visiteur ordinaire n'a pas la fenetre DJ")
            rapport(await A.ev(REGLER + "(/^solo/)"), "bouton Regler sur la ligne du projecteur")
            d = await A.ev("({ t: document.querySelector('#regWin b').textContent, h: document.getElementById('prjHex').value, n: document.querySelector('#regWin').innerText, off: document.querySelector('#regWin button[data-act=\"prj:fin\"]').disabled })")
            rapport("solo" in d["t"] and d["h"] == "#3060ff" and "200 %" in d["n"] and "\u25cf bleu" in d["n"] and d["off"], "la fenetre montre les reglages du createur, avec le nom de la couleur", d)
            rapport(await A.ev("(() => { const r = document.getElementById('regWin').getBoundingClientRect(), d = %s.getBoundingClientRect(); return r.right <= d.left && r.left >= 0; })()" % WIN), "elle s'ouvre a cote de la fenetre DJ, pas dessus")
            await A.ev(ACT + "('prj:c:r')")
            await attend(B, LUMI + "(9).c === '#ff2020'", "rouge : la vraie lumiere change chez l'autre visiteur")
            await A.ev(CURSEUR, ["prjI", list(range(50, 82, 2))])
            await attend(B, LUMI + "(9).i === 6", "force glissee d'un trait : la derniere valeur arrive (600 %)")
            rapport((await B.ev(LUMI + "(9)"))["c"] == "#ff2020" and (await B.ev(LUMI + "(0)"))["c"] == "#ffffff", "la couleur reste, les autres projecteurs ne changent pas")
            await A.pg.wait_for_timeout(1200)
            rapport("\u25cf" in await A.ev("(() => { const r = [...%s.querySelectorAll('.vcRow')].find(r => /^solo/.test(r.textContent)); return r.textContent; })()" % WIN), "la ligne signale un projecteur change")

            print("--- balayage sans trajet")
            a0 = await B.ev(AIM + "('solo')"); rapport(a0 == [9, 15, 0], "avant : point fixe", a0)
            await A.ev(ACT + "('prj:go')")
            await attend(B, "Math.hypot(%s('solo')[0] - 9, %s('solo')[2]) > 1" % (AIM, AIM), "la lumiere tourne autour du point vise")
            await B.pg.wait_for_timeout(600)
            R, T = [], []
            for _ in range(6):
                x, y = await asyncio.gather(A.ev(AIM + "('solo')"), B.ev(AIM + "('solo')")); R.append(ecart(x, y)); T.append(ecart(y, [9, 15, 0])); await B.pg.wait_for_timeout(300)
            rapport(max(R) < 1.2, "meme point vise chez les deux visiteurs", R)
            rapport(all(1.6 < t < 1.9 for t in T), "cercle regulier (1,75 m pour 5 m de haut)", T)
            SUIVI = "(async () => { const o = []; for (let i = 0; i < 70; i++) { o.push([performance.now(), ...window.__v.lightAim('solo')]); await new Promise(r => setTimeout(r, 40)); } return o; })()"
            tache = asyncio.ensure_future(B.ev(SUIVI)); await A.pg.wait_for_timeout(500)
            await A.ev(CURSEUR, ["prjV", [20, 30, 62]])
            S = await tache
            sauts = [ecart(S[i][1:], S[i - 1][1:]) / max(0.02, (S[i][0] - S[i - 1][0]) / 1000) for i in range(1, len(S))]
            sig = sorted(sauts); rapport(sig[-3] < 8, "vitesse changee (2 puis environ 4,7 m/s) : pas de saut", sig[-5:])
            rapport(4 < (await B.ev("window.__v.lightSetInfo(['solo'])"))["v"] < 5.5, "nouvelle vitesse recue")
            await A.ev(ACT + "('prj:go')")
            await attend(B, "window.__v.lightSetInfo(['solo']).run === false", "arreter")
            x = await B.ev(AIM + "('solo')"); await B.pg.wait_for_timeout(700); y = await B.ev(AIM + "('solo')"); l = await B.ev(LUMI + "(9)")
            rapport(x == y and ecart(y, [9, 15, 0]) > 1.6 and ecart(l["t"], y) < 0.01, "la lumiere reste ou elle est", (x, y, l))

            print("--- arrivant, mode Zones, retour")
            V = await ouvre(br, web + "p.html")
            await attend(V, LUMI + "(9) && " + LUMI + "(9).c === '#ff2020' && " + LUMI + "(9).i === 6", "un arrivant voit les reglages du moment")
            z = await V.ev(LUMI + "(9)"); rapport(ecart(z["t"], y) < 0.05, "et la lumiere au meme endroit", (z, y))
            await V.pg.context.close()
            if await A.ev("window.__v.zonesMode = true, window.__v.zonesMode"):
                await attend(A, LUMI + "(9).c === '#3060ff'", "mode Zones : couleur du createur")
                await A.ev("window.__v.zonesMode = false"); await attend(A, LUMI + "(9).c === '#ff2020'", "mode Zones quitte : couleur du direct")
            else:
                rapport(False, "mode Zones : pas ouvert")
            await A.ev(ACT + "('prj:fin')")
            await attend(B, LUMI + "(9).c === '#3060ff' && " + LUMI + "(9).i === 2 && " + LUMI + "(9).t[0] === 9", "reglages du createur : couleur, force et point vise d'origine")

            await A.pg.wait_for_timeout(600); await A.ev(REGLER + "(/^solo/)")
            await A.ev("() => { (" + ACT + ")('prj:c:r'); (" + REGLER + ")(/^trajet/); (" + CURSEUR + ")(['prjV', [60]]); }")
            await attend(B, "window.__v.lightSetInfo(['trajet']).v > 3", "deux projecteurs regles coup sur coup : le second reglage arrive aussi")
            rapport((await B.ev(LUMI + "(9)"))["c"] == "#ff2020", "et le premier")
            await A.pg.wait_for_timeout(600); await A.ev("k => window.__v.lightSetCmd(['solo', 'trajet'], null, k)", CLE)
            await attend(B, "!window.__v.lightSetHas('solo') && !window.__v.lightSetHas('trajet')", "retour des deux"); await A.pg.wait_for_timeout(300)

            print("--- trajet enregistre, groupe")
            rapport(await A.ev(REGLER + "(/^trajet/)") and not await A.ev("[...document.querySelectorAll('#regWin div')].some(d => !d.hidden && /Sans trajet/.test(d.textContent) && !d.children.length)"), "trajet enregistre : pas de mention du cercle")
            rapport((await B.ev("window.__v.lightSetInfo(['trajet'])"))["run"], "il balaie deja")
            await A.ev(CURSEUR, ["prjV", [60]]); await attend(B, "window.__v.lightSetInfo(['trajet']).v > 3", "sa vitesse change")
            P = [await B.ev(AIM + "('trajet')") for _ in range(5)]
            rapport(all(q[0] == 5 and q[1] == 15 and 0 <= q[2] <= 8 for q in P), "il suit toujours son trajet", P)
            rapport(await A.ev(REGLER + "(/^.?Groupe scene/)"), "bouton Regler du groupe")
            await A.ev(ACT + "('prj:c:v')")
            await attend(B, LUMI + "(0).c === '#20ff40' && " + LUMI + "(-5).c === '#20ff40'", "groupe : les deux projecteurs en vert")
            await A.ev("(() => { const c = document.getElementById('prjHex'); c.value = 'FF9A3C'; c.dispatchEvent(new Event('change')); })()")
            await attend(B, LUMI + "(0).c === '#ff9a3c'", "code de couleur tape, sans # et en majuscules")
            print("--- DJ designe, sans cle")
            rapport(await B.ev("window.__v.lightSetCmd(['solo'], { c: '#a040ff' }, '')") == "key", "avant d'etre designe : refuse")
            await A.ev("([k, id]) => window.__v.voiceDJ(k, id)", [CLE, await B.ev("window.__v.voiceInfo().me || window.__v.getPresence().id")])
            await attend(B, "window.__v.voiceInfo().djMe", "B est designe DJ")
            await B.pg.wait_for_function("!document.getElementById('djBtn').hidden", timeout=15000); await B.ev("document.getElementById('djBtn').click()"); await B.pg.wait_for_timeout(600)
            await B.ev(REGLER + "(/^solo/)"); await B.ev(ACT + "('prj:c:p')")
            await attend(A, LUMI + "(9).c === '#a040ff'", "il regle un projecteur, le createur le voit")
            await B.ev("window.__v.voiceDJOff('')")
            await attend(B, "!document.getElementById('regWin')", "plus DJ : sa fenetre de reglage se ferme")
            rapport(await A.ev("!!document.getElementById('regWin')") and not A.errs and not B.errs, "aucune erreur de page", (A.errs, B.errs))
            await A.pg.context.close(); await B.pg.context.close()

            print("--- createur sans serveur, puis avec un serveur d'avant")
            page(site, "seul.html", 0)
            O = await ouvre(br, web + "seul.html", False)
            rapport(await O.ev("window.__v.lightSetCmd(['solo'], { c: '#ff2020', b: 'go', v: 3 }, '')") == "ok", "sans serveur : ordre accepte")
            await attend(O, LUMI + "(9).c === '#ff2020' && window.__v.lightSetInfo(['solo']).run", "le createur voit son changement")
            await O.ev("window.__v.lightSetCmd(['solo'], null, '')"); await attend(O, LUMI + "(9).c === '#3060ff' && !window.__v.lightSetInfo(['solo']).sweep", "et le retour")
            await O.pg.context.close()
            vieux = tmp / "vieux_serveur.py"; v = (DIST / "presence_server.py").read_text(encoding="utf-8")
            for a, b in (('"lightset": lset_list(room), ', ''), ('elif t == "lightset":', 'elif t == "lightset-absent":')):
                assert a in v; v = v.replace(a, b)
            vieux.write_text(v, encoding="utf-8")
            p2 = port_libre(); sv = subprocess.Popen([sys.executable, str(vieux), "--host", "127.0.0.1", "--port", str(p2), "--identities", "", "--objects-dir", str(tmp / "o2")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=tmp); attendre_port(p2, sv, "ancien serveur")
            try:
                page(site, "vieux.html", p2)
                O = await ouvre(br, web + "vieux.html")
                await O.pg.wait_for_function("!document.getElementById('djBtn').hidden", timeout=15000); await O.ev("document.getElementById('djBtn').click()"); await O.pg.wait_for_timeout(600)
                await O.ev(REGLER + "(/^solo/)"); await O.ev(ACT + "('prj:c:r')")
                await attend(O, LUMI + "(9).c === '#ff2020'", "serveur d'avant : le createur voit son changement")
                rapport("trop ancien" in await O.ev("document.body.innerText"), "et un message dit que les autres ne le voient pas")
                rapport(not O.errs, "aucune erreur de page", O.errs)
            finally:
                sv.kill()
        finally:
            await br.close()
    ps.kill()


asyncio.run(main())
sys.exit(1 if h37.bad else 0)
