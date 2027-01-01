#!/usr/bin/env python3
"""Tests 1.17.26 : couleur, force et balayage dans les scenes du DJ et dans la regie. Vrai presence_server.py, vraie page, Chromium.

Verifie :
1.  tools/regie.py : mots compris et refuses ; " # " d'une couleur n'est pas un commentaire ; place dans le tour calculee comme la page ; sweep sans --zones : code 2, avant toute connexion ;
2.  ordres envoyes : le salon les recoit ; vitesse changee sans saut ; sweep reset rend le mouvement du createur et garde la couleur ; reset rend tout ; mauvaise cle : refusee ;
3.  page : une scene du DJ regle couleur, force et balayage chez l'autre visiteur ; une ligne mal ecrite est refusee avant le depart ;
4.  editeur de scenes (mode " Zones ") : les reglages du moment sont montres et enregistres, sans rien changer chez les autres ; decoche : lignes d'avant ; " Voir " ; la scene ecrite, jouee, redonne les memes reglages ;
4 bis. palette a cliquer : clic et glisse dans " Regler ", vus chez l'autre visiteur ; nom de la couleur ecrit ; fiche d'une zone ;
5.  fenetre de la regie (avec tkinter et un ecran, par exemple xvfb-run) : " Regler... " sur un projecteur et un groupe.
Non teste : Windows, Edge, vraie carte graphique. Lancer : python tests/scenes_reglages.py (apres python build.py)
"""
import asyncio, functools, hashlib, http.server, json, math, os, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import websockets
sys.path.insert(0, str(ROOT / "tools"))
os.environ["WEB3D_LANG"], os.environ["WEB3D_REGIE_REGLAGES"] = "fr", str(tmp / "reglages_gui.json")
import regie as R

SALON, CLE, SEL = "reglages", "ABCD-EFGH-JKMN", "sel-reglages"
ZONES = [{"id": "face", "label": "Face", "light": True, "group": "plateau", "x": -5, "y": 20, "z": 0, "color": "#ffd9a0", "intensity": 2},
         {"id": "cour", "label": "Cour", "light": True, "group": "plateau", "x": 0, "y": 20, "z": 0, "aim": [0, 15, 0]},
         {"id": "trajet", "label": "Trajet", "light": True, "x": 5, "y": 20, "z": 0, "sweep": [[5, 15, 0], [5, 15, 8]], "speed": 1}]
SCENES = [{"name": "Rouge", "do": ["light @plateau color red strength 300  # les deux", "light face sweep on speed 3", "light trajet color #20ff40 speed 2"]},
          {"name": "Fausse", "do": ["light face color red", "light cour color turquoise"]},
          {"name": "Rendre", "do": ["light face,cour,trajet reset"]}]
WIN = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
CLIC = "(n => { const w = %s; if (!w) return false; const r = [...w.querySelectorAll('.vcRow')].find(r => r.textContent.startsWith(n)); if (!r) return false; const b = r.querySelector('button'); if (b.disabled) return false; b.click(); return true; })" % WIN
LU = "(ids => window.__v.lightSetInfo(ids))"
LUMI = "(x => { let r = null; window.__v.scene.traverse(o => { if (o.isSpotLight && o.intensity > 0 && Math.abs(o.position.x - x) < 0.01) r = { c: '#' + o.color.getHexString(), i: Math.round(o.intensity / 0.6) / 100, t: o.target.position.toArray() }; }); return r; })"
VRAIE = '(c => { const l = (' + LUMI + ')(-5); return !!l && l.c === c; })'   # la vraie lumiere de « Face »
REGLER = "(re => { const w = %s; const r = w && [...w.querySelectorAll('.vcRow')].find(r => re.test(r.textContent)); const b = r && r.querySelector('button[data-act=\"prj:set\"]'); if (!b) return false; b.click(); return true; })" % WIN
LAMPES = "window.__v.zonesLampes().filter(l => l.id !== '@os')"


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


def cles():
    p = tmp / "cles_reglages.json"
    p.write_text(json.dumps({"rooms": {SALON: {"salt": SEL, "hash": hashlib.sha256((SEL + CLE.replace("-", "")).encode()).hexdigest(), "added": 0}}}), encoding="utf-8")
    return str(p)


def faux(mots):
    try: R.reglages(mots.split()); return False
    except ValueError: return True


def outil(port, *cmds, cle=CLE, zones=True):
    a = [sys.executable, str(ROOT / "tools" / "regie.py"), "--server", f"ws://127.0.0.1:{port}", "--room", SALON, *(["--zones", str(tmp / "z.json")] if zones else [])]
    for c in cmds: a += ["--cmd", c]
    return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8", WEB3D_KEY=cle), timeout=60)


async def salon(port):
    """un visiteur : rend la connexion et le dictionnaire des reglages, tenu a jour"""
    ws = await websockets.connect(f"ws://127.0.0.1:{port}"); await ws.send(json.dumps({"t": "hello", "room": SALON, "name": "Public", "uid": "b" * 24, "spectator": True})); d = {}
    def pose(l):
        for x in l: d[x["zone"]] = x
    async def lit():
        async for t in ws:
            m = json.loads(t)
            if m.get("t") in ("welcome", "lightset"): pose(m.get("lightset") or m.get("l") or [])
    return ws, d, asyncio.create_task(lit())


async def commandes(port):
    print("--- 1. mots")
    rapport(R.reglages("color red strength 200% sweep on speed 3".split()) == {"c": "#ff2020", "i": 2.0, "b": "go", "v": 3.0} and R.reglages(["couleur", "20FF40"]) == {"c": "#20ff40"} and R.reglages(["reset"]) is None and R.reglages("balayage arreter".split()) == {"b": "stop"}, "anglais et francais compris")
    m = [x for x in ("", "color", "color turquoise", "color red strength", "strength 0", "strength abc", "speed 999", "sweep encore", "danse 3", "color red reset", "strength nan") if not faux(x)]
    rapport(not m, "lignes fausses refusees", m)
    rapport(R.sans_commentaire("light a color #FF2020 strength 50 # rouge") == "light a color FF2020 strength 50" and R.sans_commentaire("light a off #ff2020") == "light a off", "« # » : couleur ou commentaire")
    L = R.lire_lampes(str(tmp / "z.json")); rapport(abs(R.periode(L["trajet"]) - 16) < 1e-6 and abs(R.periode(L["cour"]) - 64 * 1.75 * math.sin(math.pi / 32)) < 1e-6, "longueur du tour : trajet aller et retour, cercle", (R.periode(L["trajet"]), R.periode(L["cour"])))
    r = await asyncio.to_thread(outil, port, "light face sweep on", zones=False); rapport(r.returncode == 2 and "--zones" in r.stdout, "sweep sans --zones : refuse avant la connexion", r.stdout)
    r = await asyncio.to_thread(outil, port, "light absent color red"); rapport(r.returncode == 2 and "absent" in r.stdout, "projecteur absent de --zones : refuse", r.stdout)
    print("--- 2. ordres")
    ws, d, t = await salon(port)
    r = await asyncio.to_thread(outil, port, "light @plateau color red strength 200", "light face sweep on speed 3"); await asyncio.sleep(0.3)
    rapport(r.returncode == 0 and d["face"]["c"] == "#ff2020" and d["face"]["i"] == 2 and d["face"]["b"]["on"] and d["face"]["b"]["v"] == 3 and d["cour"]["c"] == "#ff2020" and not d["cour"].get("b"), "couleur, force, balayage : le salon les recoit", (r.stdout, d))
    r = await asyncio.to_thread(outil, port, "light cour strength 50", "light cour strength 60", "light cour strength 70"); await asyncio.sleep(0.3); rapport(r.returncode == 0 and d["cour"]["i"] == 0.7 and d["cour"]["c"] == "#ff2020", "trois ordres a la suite : aucun perdu, la couleur reste", (r.stdout, d["cour"]))
    a = d["face"]["b"]; r = await asyncio.to_thread(outil, port, "light face speed 1"); await asyncio.sleep(0.3); b = d["face"]["b"]; tour = R.periode(L["face"]); e = ((a["p"] + (b["t"] - a["t"]) * 3) - b["p"] + tour / 2) % tour - tour / 2
    rapport(b["v"] == 1 and b["on"] and abs(e) < 0.4, "vitesse changee : meme endroit du tour, a 0,4 m pres", e)
    r = await asyncio.to_thread(outil, port, "light face sweep off"); await asyncio.sleep(0.3); rapport(d["face"]["b"]["on"] is False, "sweep off : arret", d["face"])
    r = await asyncio.to_thread(outil, port, "light face sweep reset"); await asyncio.sleep(0.3); rapport(r.returncode == 0 and not d["face"].get("b") and d["face"]["c"] == "#ff2020", "sweep reset : mouvement du createur, couleur gardee", (r.stdout, d["face"]))
    r = await asyncio.to_thread(outil, port, "light face,cour reset", "light trajet sweep reset"); await asyncio.sleep(0.3); rapport(r.returncode == 0 and set(d["face"]) == set(d["cour"]) == {"zone"}, "reset : tout est rendu", (r.stdout, d))
    r = await asyncio.to_thread(outil, port, "light face color red", cle="AAAA-AAAA-AAAA"); rapport(r.returncode == 1 and "cle du salon refusee" in r.stdout, "mauvaise cle : refusee", r.stdout)
    t.cancel(); await ws.close()


async def page(port):
    from playwright.async_api import async_playwright
    s = tmp / "site"; s.mkdir(); sol_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", SALON)
    x = s / "index.html"; a = "const viewer = createViewer("; t = x.read_text(encoding="utf-8"); assert t.count(a) == 1; x.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); (s / "reg.config.json").write_text(json.dumps(dict(c, Creator=True)), encoding="utf-8"); (s / "reg.zones.json").write_text(json.dumps(ZONES), encoding="utf-8"); (s / "reg.scenes.json").write_text(json.dumps(SCENES), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); adr = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)

        async def ouvre():
            o = Onglet(br); await o.ouvrir(adr, viewer=False); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=60000); await o.ev("window.__v.walkStart({ pos: [0, 15, 6], yaw: 0 })"); await o.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000); return o

        async def attend(o, js, quoi):
            try: await o.pg.wait_for_function(js, timeout=12000); rapport(True, quoi)
            except Exception: rapport(False, quoi, await o.ev(LU + "(['face'])"))
        async def vraie(o, c):
            try: await o.pg.wait_for_function(VRAIE, arg=c, timeout=5000); return True
            except Exception: return False
        try:
            print("--- 3. scene jouee"); A, B = await ouvre(), await ouvre()
            await A.pg.wait_for_function("(() => { const b = document.getElementById('voiceBtn'); return !!b && !b.hidden; })()", timeout=20000); await A.ev("document.getElementById('voiceBtn').click()"); await A.pg.wait_for_timeout(400)
            await A.ev("(() => { const k = [...document.querySelectorAll('input[type=text]')].find(i => /cl[e\\u00e9]/i.test(i.placeholder)); k.value = %s; k.dispatchEvent(new Event('change', { bubbles: true })); })()" % json.dumps(CLE)); await A.pg.wait_for_timeout(1300)
            await A.ev("document.getElementById('djBtn').click()"); await A.pg.wait_for_function("(%s || { textContent: '' }).textContent.includes('Rouge')" % WIN, timeout=8000)
            rapport(await A.ev("[...%s.querySelectorAll('.vcRow')].find(r => r.textContent.startsWith('Fausse')).querySelector('button').disabled" % WIN), "couleur inconnue : scene refusee avant le depart")
            rapport(await A.ev(CLIC, "Rouge"), "scene lancee")
            await attend(B, f"(f => f.c === '#ff2020' && f.i === 3 && f.run && f.v === 3)({LU}(['face']))", "chez l'autre visiteur : rouge, 300 %, balaye a 3 m/s")
            await attend(B, f"(f => f.c === '#20ff40' && f.v === 2 && f.run)({LU}(['trajet'])) && {LU}(['cour']).c === '#ff2020'", "le trajet enregistre, et le groupe entier")
            print("--- 4. editeur de scenes"); await A.pg.wait_for_timeout(600); await A.ev("window.__v.zonesMode = true"); await A.pg.wait_for_timeout(400)
            rapport(await vraie(A, "#ffd9a0"), "mode Zones : reglages du createur")
            await A.ev("document.querySelector('#movePad [data-act=scenes]').click()"); await A.pg.wait_for_selector("#zsNom"); rapport(await A.ev("document.getElementById('zsReg').checked"), "case cochee d'elle-meme : des reglages sont en cours")
            l = {x["id"]: x["set"] for x in await A.ev(LAMPES)}; rapport(l["face"] == {"c": "#ff2020", "i": 3, "b": "on", "v": 3} and l["cour"]["b"] == "reset" and l["trajet"]["c"] == "#20ff40" and await vraie(A, "#ff2020"), "les reglages du moment sont montres", l)
            async def garde(n): await A.pg.fill("#zsNom", n); await A.ev("document.querySelector('#zdForm [data-act=scadd]').click()"); await A.pg.wait_for_timeout(300)
            if os.environ.get("CAPTURE"): await A.pg.screenshot(path=os.environ["CAPTURE"] + "_editeur.png")
            await A.pg.set_checked("#zdForm [data-lamp='cour']", False); await garde("Gardee"); await A.pg.click("#zsReg"); await A.pg.wait_for_timeout(300); rapport(await vraie(A, "#ffd9a0"), "decoche : reglages du createur"); await garde("Simple")
            n = await A.ev("[...document.querySelectorAll('#zdForm .zsR')].map(r => r.querySelector('input').value)"); voir = lambda i: A.ev("i => document.querySelectorAll('#zdForm .zsR')[i].querySelector('[data-act=scsee]').click()", i)
            await voir(n.index("Gardee")); await A.pg.wait_for_timeout(300); v = {x["id"]: (x["on"], x["set"]) for x in await A.ev(LAMPES)}
            rapport(v["face"] == (True, l["face"]) and v["trajet"] == (True, l["trajet"]) and v["cour"] == (False, None) and await A.ev("document.getElementById('zsReg').checked"), "Voir : la scene gardee redonne lumieres et reglages", v)
            await voir(n.index("Simple")); await A.pg.wait_for_timeout(300); v = {x["id"]: (x["on"], x["set"]) for x in await A.ev(LAMPES)}; rapport(v == {"face": (True, None), "cour": (False, None), "trajet": (True, None)}, "Voir : une scene sans reglages montre ceux du createur", v)
            rapport(await B.ev(f"{LU}(['face']).c === '#ff2020' && !window.__v.lightState('cour')"), "rien n'a change chez l'autre visiteur")
            await A.ev("""(async () => { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle('reg', { create: true }); for (const [n, t] of %s) { const w = await (await d.getFileHandle(n, { create: true })).createWritable(); await w.write(t); await w.close(); } window.showDirectoryPicker = async () => d; window.__d = d; })()""" % json.dumps([["reg.zones.json", json.dumps(ZONES)], ["reg.scenes.json", json.dumps(SCENES)]]))
            await A.ev("document.querySelector('#movePad [data-act=save]').click()"); await A.pg.wait_for_function("(() => { const e = document.getElementById('toast'); return !e.hidden && e.textContent.includes('Sc\\u00e8nes enregistr'); })()", timeout=12000)
            F = json.loads(await A.ev("(async () => await (await (await window.__d.getFileHandle('reg.scenes.json')).getFile()).text())()")); S = {o["name"]: o["do"] for o in F}
            rapport(S["Simple"] == ["light cour off", "light face,trajet on"] and S["Gardee"] == ["light face color ff2020 strength 300 sweep on speed 3", "light trajet color 20ff40 strength 100 sweep on speed 2"] + S["Simple"] and F[:3] == SCENES, "fichier : reglages puis lumieres ; sans la case, lignes d'avant ; scenes d'avant intactes", S)
            groupes = {"plateau": ["face", "cour"]}; rapport(all(R.analyser(R.sans_commentaire(x), groupes) for x in S["Gardee"]), "la regie comprend les lignes ecrites par l'editeur")
            await A.ev("document.querySelector('#zdForm [data-act=scclose]').click()"); await A.pg.wait_for_timeout(300); rapport(await vraie(A, "#ffd9a0"), "fenetre fermee : reglages du createur"); await A.ev("window.__v.zonesMode = false"); await A.pg.wait_for_timeout(300); rapport(await vraie(A, "#ff2020"), "mode quitte : reglages du moment")
            (s / "reg.scenes.json").write_text(json.dumps(F), encoding="utf-8"); V = await ouvre(); await V.pg.wait_for_function("(() => { const b = document.getElementById('djBtn'); return !!b && !b.hidden; })()", timeout=20000); await V.ev("document.getElementById('djBtn').click()")
            await A.ev("k => window.__v.lightSetCmd(['face', 'cour', 'trajet'], null, k)", CLE); await attend(B, "!window.__v.lightSetHas('face')", "tout est rendu")
            r = await asyncio.to_thread(outil, port, *S["Gardee"]); await attend(B, f"(f => f.c === '#ff2020' && f.i === 3 && f.run && f.v === 3)({LU}(['face'])) && window.__v.lightState('cour')", "la scene gardee, jouee par la regie, redonne les memes reglages")
            print("--- 4 bis. palette"); await A.pg.wait_for_timeout(600); rapport(await A.ev(REGLER + "(/trajet/i)"), "Regler, dans la fenetre DJ"); await A.pg.wait_for_selector("#regWin .palC canvas"); q = await A.pg.locator("#regWin .palC canvas").bounding_box(); dit = lambda o, w: o.ev("w => document.querySelector(w + ' .palC div').textContent", w)
            await A.pg.mouse.click(q["x"] + q["width"] * 240 / 360, q["y"] + q["height"] * 0.5 / 0.9); await attend(B, f"/^#0[0-9a-f]0[0-9a-f]f[0-9a-f]$/.test({LU}(['trajet']).c)", "clic aux deux tiers : bleu, chez l'autre visiteur"); rapport((await dit(A, "#regWin")).startswith("bleu \u00b7 #"), "nom et code ecrits", await dit(A, "#regWin"))
            await A.pg.mouse.move(q["x"] + q["width"] / 2, q["y"] + 20); await A.pg.mouse.down(); await A.pg.mouse.move(q["x"] + q["width"] / 3, q["y"] + 12, steps=6); await A.pg.mouse.up(); await attend(B, f"(c => parseInt(c.slice(3, 5), 16) > 245 && parseInt(c.slice(1, 3), 16) > 150 && parseInt(c.slice(5, 7), 16) > 150)({LU}(['trajet']).c)", "glisse : la derniere couleur arrive, vert clair"); rapport((await dit(A, "#regWin")).startswith("vert clair"), "nom : vert clair", await dit(A, "#regWin"))
            if os.environ.get("CAPTURE"): await A.pg.screenshot(path=os.environ["CAPTURE"] + "_palette.png")
            await A.ev("document.querySelector('#regWin button[data-act=\"prj:c:r\"]').click()"); await A.pg.wait_for_timeout(200); rapport((await dit(A, "#regWin")).startswith("rouge \u00b7 #ff2020"), "bouton rouge : la palette suit", await dit(A, "#regWin"))
            await V.ev("[...document.querySelectorAll('.vcWin')].forEach(x => { x.hidden = true; })"); await V.ev("window.__v.zonesMode = true"); await V.ev("window.__v.zonesSel('cour')"); await V.pg.wait_for_timeout(300); await V.pg.click('#movePad [data-act=set]'); await V.pg.wait_for_selector("#zdForm .palC canvas"); await V.pg.locator("#zdForm .palC canvas").scroll_into_view_if_needed(); q = await V.pg.locator("#zdForm .palC canvas").bounding_box(); await V.pg.mouse.click(q["x"] + 3, q["y"] + q["height"] * 0.5 / 0.9); await V.pg.wait_for_timeout(300)
            if os.environ.get("CAPTURE"): await V.pg.screenshot(path=os.environ["CAPTURE"] + "_fiche.png")
            c = await V.ev("window.__v.getZones().find(z => z.id === 'cour').lcol"); rapport(bool(c) and c[1:3] == "ff" and c[3:5] < "20" and (await dit(V, "#zdForm")).startswith("rouge"), "fiche d'une zone : la couleur de la palette est prise", (c, await dit(V, "#zdForm"))); t = await V.ev("document.getElementById('zdTodo').textContent"); rapport(t == "\u00c0 enregistrer : Cour (chang\u00e9)", "le pave nomme la zone changee", t); await V.ev("window.__v.zonesMode = false"); await V.pg.wait_for_timeout(300)
            await A.ev("k => window.__v.lightSetCmd(['face', 'cour', 'trajet'], null, k)", CLE); await attend(B, "!window.__v.lightSetHas('face')", "tout est rendu"); rapport(not A.errs and not B.errs and not V.errs, "aucune erreur de page", (A.errs, B.errs, V.errs))
        finally:
            await br.close(); sv.shutdown()


def fenetre(port):
    print("--- 5. fenetre de la regie")
    try:
        import tkinter as tk
        from tkinter import filedialog, ttk
        tk.Tk().destroy()
    except Exception as e:
        print(f"[IGNORE] pas de tkinter ou pas d'ecran ({type(e).__name__}) ; lancer avec xvfb-run pour cette partie"); return
    import regie_gui as G
    reg = tmp / "gui"; reg.mkdir(); (reg / "Salle.config.json").write_text(json.dumps({"presenceUrl": f"ws://127.0.0.1:{port}", "room": SALON}), encoding="utf-8"); (reg / "Salle.zones.json").write_text(json.dumps(ZONES), encoding="utf-8")
    f = G.fenetre(R.durees_module(), tk, ttk, filedialog, str(reg), "fr")
    def tourne(fait, au_plus=10):
        fin = time.time() + au_plus
        while not fait() and time.time() < fin: f.root.update(); time.sleep(0.02)
        return bool(fait())
    try:
        L = {x[0]: x for x in f.lignes}; b = L["Face"][3][2][0]; rapport(b["text"] == "Régler…" and len(L["Nuit pour tous"][3]) == 2, "bouton Regler sur un projecteur, pas sur la nuit")
        f.v["cle"].set(CLE); f.connecter(); tourne(lambda: f.connecte); b.invoke(); w = f.reg[2]; lu = lambda z: f.moteur.regl.lset.get(z, {})
        rapport(tourne(lambda: "blanc chaud" in w.teintes["#ffd9a0"][0]["text"] and "\u25cf" in w.teintes["#ffd9a0"][0]["text"]) and str(w.fin["state"]) == "disabled", "couleur du createur signalee par un point et son nom")
        w.teintes["#3060ff"][0].invoke(); rapport(tourne(lambda: lu("face").get("c") == "#3060ff" and "\u25cf" in w.teintes["#3060ff"][0]["text"]) and not lu("cour"), "bleu : recu, ce projecteur seul", f.moteur.regl.lset)
        for k in range(50, 80): w.force.set(k); f.root.update()
        rapport(tourne(lambda: abs(lu("face").get("i", 0) - float("%.2g" % (0.05 * 400 ** 0.79))) < 1e-6), "force glissee : la derniere valeur arrive", lu("face"))
        w.vitesse.set(60); f.root.update(); w.bal.invoke(); rapport(tourne(lambda: (lu("face").get("b") or {}).get("on") and "Arrêter" in w.bal["text"]) and lu("face")["b"]["v"] > 3, "balayage lance a la vitesse choisie", lu("face"))
        if os.environ.get("CAPTURE"): tourne(lambda: False, 0.5); os.system(f"import -window root '{os.environ['CAPTURE']}_regie.png'")
        w.bal.invoke(); rapport(tourne(lambda: lu("face")["b"]["on"] is False and "Lancer" in w.bal["text"]), "arrete"); w.fin.invoke(); rapport(tourne(lambda: not lu("face") and str(w.fin["state"]) == "disabled"), "reglages du createur")
        g = next(x for x in f.lignes if x[0].startswith("Groupe")); g[3][2][0].invoke(); f.reg[2].teintes["#ff2020"][0].invoke(); rapport(tourne(lambda: lu("face").get("c") == lu("cour").get("c") == "#ff2020"), "groupe : les deux", f.moteur.regl.lset); f.reg[2].ferme(); rapport(f.reg is None, "fenetre fermee")
    finally:
        f.fermer()


async def main():
    (tmp / "z.json").write_text(json.dumps(ZONES), encoding="utf-8"); ps, port = lancer_presence("--visits-keys", cles(), "--lang", "fr", "--max-per-ip", "50")
    try: await commandes(port); await page(port); await asyncio.to_thread(lambda: None); fenetre(port)
    finally: ps.kill()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
