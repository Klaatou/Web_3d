#!/usr/bin/env python3
"""Tests 1.17.25 : poser depuis la fenetre DJ ce que le DJ commande, « Voir » un objet modifie, « A enregistrer » en clair (vrai presence_server.py, Chromium).

1. fenetre DJ d'une region sans projecteur : elle le dit ; « + Projecteur » ouvre le mode Zones et la fiche ; « Fermer » ramene a la fenetre DJ, avec « Regler » ; musique et ecran prets pour le DJ ; radio ;
2. fiche : liste commune, live, et les notes d'aide des champs (perdues depuis la 1.17.18) ;
3. pave : « A enregistrer » nomme ce qui a change ;
4. « Modifies », Voir (GLB unique et tuiles) : l'avatar devant l'objet, tourne vers lui, fleche et cadre ; objet efface, grand objet, objet inconnu ; refuse en mode Zones ;
5. un visiteur : ni boutons d'ajout, ni fenetre.
Non teste : Windows, Edge.   Lancer : python tests/dj_ajouter.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as R
from asseoir import Handler

DJW = "[...document.querySelectorAll('.vcWin')].find(x => !x.hidden)"
TXT = "(() => { const w = %s; return w ? w.querySelector('.vcBody').innerText : ''; })()" % DJW
AJ = "(k => { const w = %s, b = w && w.querySelector('[data-act=\"djadd:' + k + '\"]'); if (!b) return false; b.click(); return true; })" % DJW
CHAMP = """([k, v]) => { const e = document.querySelector('#zdForm [data-k="' + k + '"]'); if (!e) return 'absent'; e.value = v; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); return true; }"""
PAVE = "(a => { const e = document.querySelector('#movePad [data-act=' + a + ']'); if (!e) return false; for (const t of ['pointerdown', 'pointerup', 'click']) e.dispatchEvent(new PointerEvent(t, { bubbles: true, button: 0 })); return true; })"
VOIR = "(re => { const r = [...document.querySelectorAll('#modPanel .ml .dr')].find(r => re.test(r.textContent)); if (!r) return false; r.querySelector('[data-act=seemod]').click(); return true; })"
OU = "(() => { const v = window.__v, g = v.getWalk(); let b = null, f = null; v.scene.traverse(o => { if (o.name === 'modBoite') b = o.children[0].box ? [o.children[0].box.min.toArray(), o.children[0].box.max.toArray()] : 1; if (o.name === 'lookMark') f = o.position.toArray(); }); return { p: g.pos, yaw: g.yaw, b, f }; })()"


def grande(p):      # un sol de 600 m, trois cubes : au centre, et deux au loin
    sol_glb(p, 300.0); b = p.read_bytes(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); reste = b[20 + n:]
    for nom, x, z in (("Centre", 5, -5), ("Loin", 250, 250), ("Coin", -250, 250)): g["nodes"].append({"mesh": 0, "name": nom, "translation": [x, 1, z], "scale": [0.004, 1, 0.004]})
    g["scenes"][0]["nodes"] = list(range(len(g["nodes"]))); j = json.dumps(g).encode(); j += b" " * (-len(j) % 4); p.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(reste)) + struct.pack("<I4s", len(j), b"JSON") + j + reste)


async def main():
    from playwright.async_api import async_playwright
    import websockets
    pres, port = lancer_presence("--max-per-ip", "50"); s = tmp / "dja"; s.mkdir(); w = f"ws://127.0.0.1:{port}"
    R.region(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea", "--presence-url", w, "--room", "dja")
    x = s / "index.html"; a = "const viewer = createViewer("; t = x.read_text(encoding="utf-8"); assert t.count(a) == 1; x.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); (s / "invite.config.json").write_text(json.dumps(c)); (s / "invite.glb").write_bytes((s / "reg.glb").read_bytes()); c["Creator"] = True; (s / "reg.config.json").write_text(json.dumps(c))
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom, ou=(-3, 15, 6)):
            nonlocal base; o = Onglet(br); await o.ouvrir(base + nom, viewer=False, viewport={"width": 1200, "height": 900}); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            await o.ev("p => window.__v.walkStart({ pos: p, yaw: 0 })", list(ou)); await o.pg.wait_for_function("window.__v.walking && window.__v.getPresence().state === 'online'", timeout=20000); return o
        try:
            print("--- 1. fenetre DJ"); v = await ouvre("reg"); dort = v.pg.wait_for_timeout
            await v.pg.wait_for_function("!document.getElementById('djBtn').hidden", timeout=15000); await v.ev("document.getElementById('djBtn').click()"); await dort(600)
            t = await v.ev(TXT); rapport("Aucun projecteur" in t and "Ajouter pour le DJ" in t, "sans projecteur : elle le dit, et propose d'en poser", t)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_1.png")
            rapport(await v.ev(AJ + "('light')"), "bouton + Projecteur"); await dort(700)
            i = await v.ev("window.__v.zonesInfo()"); rapport(i["id"] == "light-1" and await v.ev("window.__v.zonesMode && !!document.getElementById('zdForm') && ![...document.querySelectorAll('.vcWin')].some(x => !x.hidden)"), "mode Zones, projecteur pose, fiche ouverte, fenetre DJ rangee", i)
            await v.ev(CHAMP, ["label", "Scene"]); await dort(500); t = await v.ev("document.getElementById('zdTodo').textContent + ' | ' + document.querySelector('#movePad [data-act=save]').textContent"); rapport(t == "À enregistrer : Scene (ajouté) | Enregistrer", "le pave nomme ce qui sera enregistre", t)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_2.png")
            await v.ev(PAVE + "('close')"); await dort(1500); t = await v.ev(TXT); rapport("Scene : projecteur" in t and "Régler" in t and "Aucun projecteur" not in t, "Fermer : la fenetre DJ revient, avec Regler", t)

            print("--- 2. musique, ecran, radio")
            await v.ev(AJ + "('music')"); await dort(600); z = await v.ev("window.__v.getZones().find(z => z.type === 'audio')"); n = await v.ev("document.getElementById('zdForm').innerText"); rapport(z and z["sync"] == "dj" and "playlist.json" in n and "Liste commune" in n and "Live du DJ" in n, "musique : lancee par le DJ ; notes d'aide la", (z, n))
            R1 = [await v.ev(CHAMP, ["music", "sons"]), await v.ev(CHAMP, ["sync", "no"])]; await dort(300); z = await v.ev("window.__v.getZones().find(z => z.type === 'audio')"); rapport(R1 == [True, True] and not z.get("sync") and z.get("folder") == "sons", "liste commune : non", z)
            await v.ev(CHAMP, ["live", "dj"]); await v.ev(CHAMP, ["sync", "dj"]); await dort(300); z = await v.ev("window.__v.getZones().find(z => z.type === 'audio')"); rapport(z.get("live") == "dj" and z.get("sync") == "dj", "live du DJ, liste lancee par le DJ", z)
            await v.ev(PAVE + "('close')"); await dort(1300); await v.ev(AJ + "('video')"); await dort(600); z = await v.ev("window.__v.getZones().find(z => z.type === 'video')"); rapport(z and z.get("sync") == "dj", "ecran : lance par le DJ", z); await v.ev(CHAMP, ["sync", "first"]); await dort(200); rapport((await v.ev("window.__v.getZones().find(z => z.type === 'video')")).get("sync") == "first", "ecran : au premier visiteur")
            await v.ev(CHAMP, ["sync", "dj"]); await v.ev(PAVE + "('close')"); await dort(1300); await v.ev(AJ + "('radio')"); await dort(600); rapport(await v.ev("window.__v.getZones().some(z => z.type === 'cast')"), "radio"); q = await v.ev("window.__v.zonesQuoi()"); rapport([x["k"] for x in q] == ["new"] * 4, "quatre ajouts a enregistrer", q)
            await v.ev(PAVE + "('close')"); await dort(1300); t = await v.ev(TXT); rapport("Lancer l'attente" in t and "Lancer la vidéo" in t and "Couper la radio" in t, "la fenetre DJ les commande tous", t)

            print("--- 3. Modifies, Voir")
            b = await websockets.connect(w); await b.send(json.dumps({"t": "hello", "room": "dja", "name": "Bob", "uid": "b" * 20})); await b.recv()
            for m in ({"t": "objtake", "ref": "Banc"}, {"t": "obj", "ref": "Banc", "p": [10, 14.8, -10], "q": [0, 0, 0, 1]}, {"t": "objdrop", "ref": "Banc"}, {"t": "objdel", "ref": "Chaise", "del": True}):
                await b.send(json.dumps(m)); await asyncio.sleep(0.3)
            await v.pg.wait_for_function("window.__v.modsList().length === 2", timeout=10000); await v.ev("document.getElementById('modsBtn').click()"); await dort(400)
            rapport(await v.ev("document.querySelectorAll('#modPanel [data-act=seemod]').length") == 2, "un bouton Voir par ligne")
            d = lambda o, T: (math.hypot(o["p"][0] - T[0], o["p"][2] - T[2]), abs((math.atan2(o["p"][0] - T[0], o["p"][2] - T[2]) - o["yaw"] + math.pi) % (2 * math.pi) - math.pi))
            rapport(await v.ev(VOIR + "(/Banc/i)"), "Voir le banc deplace"); await dort(900); o = await v.ev(OU); D = d(o, (10, 0, -10)); rapport(2 < D[0] < 6 and D[1] < 0.1 and o["b"] and abs(o["f"][0] - 10) < 0.1 and abs(o["p"][1] - 14.55) < 0.3, "l'avatar est devant, tourne vers lui ; fleche et cadre", (o, D))
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_3.png")
            await v.ev(VOIR + "(/Chaise/i)"); await dort(900); o = await v.ev(OU); D = d(o, (-6.95, 0, 0.06)); rapport(2 < D[0] < 6 and D[1] < 0.15, "objet efface : sa place", (o, D))
            rapport(await v.ev("window.__v.modsVoir('nulle-part')") == "loin", "objet pas charge, place inconnue : dit, sans bouger")
            await v.ev("window.__v.modsVoir('Sol')"); await dort(900); o = await v.ev(OU); rapport(o["b"] and math.isfinite(o["p"][0]), "tres grand objet : pas d'erreur", o)
            rapport(await v.ev("(() => { window.__v.zonesMode = true; const r = window.__v.modsVoir('Banc'); window.__v.zonesMode = false; return r; })()") == "non", "mode Zones ouvert : refuse")
            rapport(not [e for e in v.errs if "404" not in e], "aucune erreur de page", v.errs)

            print("--- 3 bis. region en tuiles"); tu = tmp / "tu"; tu.mkdir(); grande(tu / "reg.glb"); r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(tu / "reg.glb"), "--output", str(tu), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]; (tu / "reg.glb").unlink()
            html("--tiles", tu / "reg.tiles.json", "--shared-shell", tu / "index.html", "-o", tu / "reg.html", "--no-sea", "--presence-url", w, "--room", "djt"); q = tu / "index.html"; q.write_text(q.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8"); k = json.loads((tu / "reg.config.json").read_text(encoding="utf-8")); k["Creator"] = True; (tu / "reg.config.json").write_text(json.dumps(k))
            s2 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(tu))); threading.Thread(target=s2.serve_forever, daemon=True).start(); base2 = base; base = f"http://127.0.0.1:{s2.server_address[1]}/index.html?region="
            bt = await websockets.connect(w); await bt.send(json.dumps({"t": "hello", "room": "djt", "name": "Bea", "uid": "c" * 20})); await bt.recv()
            for m in ({"t": "objtake", "ref": "Loin"}, {"t": "obj", "ref": "Loin", "p": [260, 1, 250], "q": [0, 0, 0, 1]}, {"t": "objdrop", "ref": "Loin"}, {"t": "objdel", "ref": "Coin", "del": True}):
                await bt.send(json.dumps(m)); await asyncio.sleep(0.3)
            t = await ouvre("reg", [0, 1, 0]); await t.pg.wait_for_timeout(2500); L = await t.ev("window.__v.modsList().map(m => m.ref)"); rapport("Loin" in L, "objet deplace dans un morceau pas encore charge : dans la liste", L)
            r = await t.ev("window.__v.modsVoir('Loin')")
            try: await t.pg.wait_for_function("(() => { let b = 0; window.__v.scene.traverse(o => { if (o.name === 'modBoite') b = 1; }); return b; })()", timeout=40000)
            except Exception: pass
            await t.pg.wait_for_timeout(500); o = await t.ev(OU); D = d(o, (260, 0, 250)); rapport(r == "ok" and o["b"] and 2 < D[0] < 8 and D[1] < 0.15 and abs(o["p"][1]) < 1.5, "Voir : le morceau se charge, l'avatar arrive devant", (r, o, D))
            rapport(not [e for e in t.errs if "404" not in e], "aucune erreur de page (tuiles)", t.errs); base = base2; await bt.close(); await t.pg.close(); s2.shutdown()

            print("--- 4. visiteur"); u = await ouvre("invite"); await u.pg.wait_for_timeout(1500); rapport(await u.ev("document.getElementById('djBtn').hidden && document.getElementById('modsBtn').hidden"), "un visiteur n'a ni la fenetre DJ, ni Modifies"); await b.close()
        finally:
            await br.close(); sv.shutdown(); pres.kill()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
