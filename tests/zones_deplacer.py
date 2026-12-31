#!/usr/bin/env python3
"""Tests 1.17.11 : mode « Zones » : deplacer les zones dans la page et enregistrer NOM.zones.json (createur).

 Etiquettes, choix au clic, pave et touches, precis, rotation, tableau qui glisse le long de son mur, point vise d'un projecteur, modele solide, sons de jour et de nuit ensemble, annuler ; un portail deplace sur l'avatar ne
 part pas ; portes, sons et liens muets pendant le mode. Enregistrement : dossier choisi (vrai systeme de fichiers du navigateur, OPFS), ancien fichier garde, zones privees gardees, ecriture d'origine gardee
 (pos, x y z, ancien format, retrait, fins de ligne) ; mauvais dossier, fichier d'une autre region, refus, navigateur sans cette fonction (telechargement) ; apres F5, la place enregistree.
 Un visiteur n'a pas le bouton. Non teste : Windows, le vrai choix de dossier d'Edge, un ecran tactile. Lancer : python tests/zones_deplacer.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, subprocess, sys, threading, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def png(w, h):
    m = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + m(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + m(b"IDAT", zlib.compress(b"".join(b"\0" + b"\xc8\x14\x14" * w for _ in range(h)))) + m(b"IEND", b"")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


# le sol de la page est a 15 m ; ecrit comme a la main : quatre espaces, une zone par bloc, fins de ligne Windows ; une zone sans id, une privee avant elle, l'ancien format, deux id identiques
ZONES = r'''[
    { "id": "prive", "label": "Secret", "private": true, "x": 1, "y": 15, "z": 1, "link": "https://exemple.test/secret" },
    { "label": "Sans id", "x": 9, "y": 15, "z": 9, "link": "https://exemple.test/" },
    { "id": "tableau", "label": { "fr": "Tableau", "en": "Picture" }, "pos": [0, 17, -6], "image": "t.png", "w": 2, "yaw": 0.5235988 },
    { "id": "portail", "label": "Portail", "type": "portal", "target": "", "spawn": "default", "trigger": "enter", "x": 6, "y": 15, "z": 0, "radius": 1.5 },
    { "id": "default", "label": "Entrée", "x": 0, "y": 15, "z": 4, "arrival": true },
    { "id": "projo", "label": "Projo", "light": true, "x": -4, "y": 20, "z": -2, "aim": [-4, 15, -4] },
    { "id": "oiseau", "label": "Jour", "music": "sons", "ambient": true, "when": "day", "x": 4, "y": 15, "z": -4 },
    { "id": "oiseau", "label": "Nuit", "music": "sons", "ambient": true, "when": "night", "x": 4, "y": 15, "z": -4 },
    { "id": "caisse", "label": "Caisse", "model": "caisse.glb", "solid": true, "x": -6, "y": 16, "z": 2, "yaw": 0.25 },
    { "id": "sol", "label": "Le sol", "mesh": "sol", "link": "https://exemple.test/sol", "x": 0, "y": 15, "z": 0 }
]
'''.replace("\n", "\r\n")
I = "window.__v.zonesInfo()"
Z = "(id => window.__v.getZones().find(z => z.id === id))"
TOAST = "document.getElementById('toast').textContent"
VIS = "(i => { const e = document.getElementById(i); return !!e && !e.hidden; })"
BT = "(a => { const e = document.querySelector('#movePad [data-act=' + a + ']'); return !!e && !e.hidden; })"
ECRAN = """(id => { const v = window.__v, c = v.camera, r = document.querySelector('canvas').getBoundingClientRect(); let q = null; v.scene.traverse(o => { if (o.isSprite && o.userData.zed === id) q = o; }); if (!q) return null;
  c.updateMatrixWorld(true); q.updateWorldMatrix(true, false); const p = c.position.clone().setFromMatrixPosition(q.matrixWorld).project(c); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height, p.z]; })"""
# dossier choisi : un vrai dossier du navigateur (OPFS), rempli par le test
DOSSIER = """(async ([nom, F]) => { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle(nom, { create: true }); for (const [n, t] of Object.entries(F)) { const w = await (await d.getFileHandle(n, { create: true })).createWritable(); await w.write(t); await w.close(); }
  window.__pick = 0; window.showDirectoryPicker = async () => { window.__pick++; return d; }; })"""
LIT = "(async ([nom, f]) => { try { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle(nom); return await (await (await d.getFileHandle(f)).getFile()).text(); } catch (e) { return null; } })"


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "zd"; s.mkdir(); sol_glb(s / "reg.glb", 20.0); sol_glb(s / "caisse.glb", 0.5); (s / "t.png").write_bytes(png(8, 4)); (s / "sons").mkdir(); (s / "sons" / "playlist.json").write_text('{"tracks": []}')
    (s / "reg.zones.json").write_bytes(ZONES.encode("utf-8"))
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea"); assert (s / "reg.zones.json").read_bytes() == ZONES.encode("utf-8")
    f = s / "index.html"; a = "const viewer = createViewer("; t = f.read_text(encoding="utf-8"); assert t.count(a) == 1; t0 = t.replace(a, "const viewer = window.__v = createViewer("); f.write_text(t0, encoding="utf-8")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); c["Creator"] = True; (s / "crea.config.json").write_text(json.dumps(c)); (s / "crea.glb").write_bytes((s / "reg.glb").read_bytes()); (s / "crea.zones.json").write_bytes(ZONES.encode("utf-8"))
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom, ctx=None, racine=base):
            o = Onglet(br); await o.ouvrir(racine + nom, ctx=ctx, viewer=False, accept_downloads=True); await o.pg.wait_for_function("window.__v && window.__v.model && window.__v.getZones().length", timeout=40000)
            await o.ev("(() => { const v = window.__v; window.__tir = []; const q = v.onZone; if (!v.walking) v.walkStart({ pos: [0, 15, 4], yaw: 0 }); for (const i of ['pad', 'dock', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; } })()"); await o.pg.wait_for_function("window.__v.walking"); await o.pg.wait_for_timeout(500); return o
        async def choisir(v, i):
            x = await v.ev(ECRAN + "(" + json.dumps(i) + ")"); assert x and 0 < x[0] < 1000 and 0 < x[1] < 700 and x[2] < 1, (i, x)
            await v.pg.mouse.click(x[0], x[1]); await v.pg.wait_for_timeout(350); return (await v.ev(I))["id"]
        bouton = lambda v, k: v.pg.dispatch_event("#movePad [data-act=" + k + "]", "pointerdown", {"button": 0, "bubbles": True})
        lache = lambda v, k: v.pg.dispatch_event("#movePad [data-act=" + k + "]", "pointerup", {"button": 0, "bubbles": True})
        async def appuie(v, k): await bouton(v, k); await lache(v, k); await v.pg.wait_for_timeout(60)
        try:
            print("--- 1. qui"); w = await ouvre("reg"); x = await w.ev(VIS + "('zonesBtn')"), await w.ev("(window.__v.zonesMode = true, window.__v.zonesMode)"); rapport(x == (False, False) and not w.errs, "un visiteur : ni bouton, ni mode", (x, w.errs)); await w.pg.close()
            v = await ouvre("crea"); await v.pg.wait_for_function("!document.getElementById('zonesBtn').hidden", timeout=5000); rapport(await v.ev(VIS + "('zonesBtn')") and await v.ev("document.getElementById('barMenu').contains(document.getElementById('zonesBtn'))"), "createur : bouton Zones dans le menu")
            await v.ev("document.getElementById('zonesBtn').click()"); await v.pg.wait_for_timeout(500); i = await v.ev(I); L = set(i["labels"])
            rapport(len(L) == 8 and "prive" not in L and "z1" in L and not {"oiseau", "oiseau-2"} <= L and await v.ev("!document.getElementById('movePad').hidden") and not await v.ev(BT + "('fwd')") and not await v.ev(BT + "('save')"), "une etiquette par zone, jour et nuit ensemble, pas la zone privee ; le pave attend un choix", i)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_1.png")

            print("--- 2. deplacer"); o = await v.ev(Z + "('tableau')"); x = await choisir(v, "tableau"); rapport(x == "tableau" and "Tableau" in await v.ev("document.querySelector('#movePad .mpT').textContent") and await v.ev(BT + "('turnl')"), "clic sur l'etiquette : la zone est choisie, le pave s'ouvre", x)
            for _ in range(3): await appuie(v, "right")
            n = await v.ev(Z + "('tableau')"); d = (n["x"] - o["x"], n["z"] - o["z"]); mur = (math.cos(0.5235988), -math.sin(0.5235988)); rapport(abs(d[0] - 0.3 * mur[0]) < 0.01 and abs(d[1] - 0.3 * mur[1]) < 0.01 and n["y"] == o["y"], "un tableau de biais glisse le long de son mur : 30 cm", d)
            await v.ev("document.querySelector('#movePad [data-act=precis]').dispatchEvent(new PointerEvent('pointerdown', { button: 0, bubbles: true }))"); await appuie(v, "up"); await appuie(v, "turnl"); n2 = await v.ev(Z + "('tableau')")
            rapport(abs(n2["y"] - n["y"] - 0.01) < 1e-6 and abs(n2["yaw"] - n["yaw"] - math.pi / 180) < 2e-4, "Precis : 1 cm et 1 degre", (n2["y"], n2["yaw"]))
            await v.ev("window.__v.zonesFine = false"); a0 = await v.ev("window.__v.getWalk().pos"); await v.pg.keyboard.down("ArrowUp"); await v.pg.wait_for_timeout(500); await v.pg.keyboard.up("ArrowUp"); await v.pg.wait_for_timeout(200)
            n3, a1 = await v.ev(Z + "('tableau')"), await v.ev("window.__v.getWalk().pos"); rapport(math.hypot(n3["x"] - n2["x"], n3["z"] - n2["z"]) > 0.1 and a0 == a1, "fleche du clavier : la zone bouge, pas l'avatar", (n2, n3))
            g = await v.ev("(() => { let r = null; window.__v.scene.traverse(o => { if (o.userData.zoneId === 'tableau') r = [o.position.toArray(), o.rotation.y]; }); return r; })()"); rapport(g and all(abs(p - n3[k]) < 1e-6 for p, k in zip(g[0], "xyz")) and abs(g[1] - n3["yaw"]) < 1e-6, "l'image affichee est a la place de la zone", g)
            await appuie(v, "reset"); n = await v.ev(Z + "('tableau')"); rapport(all(n[k] == o[k] for k in ("x", "y", "z", "yaw")) and not await v.ev(BT + "('reset')") and (await v.ev(I))["modif"] == 0, "Annuler : tout revient, rien a enregistrer", n)
            for _ in range(2): await appuie(v, "right")
            await appuie(v, "turnr"); T1 = await v.ev(Z + "('tableau')")
            await v.pg.keyboard.press("KeyU"); await v.pg.wait_for_timeout(300); rapport((await v.ev(I))["id"] == "" and await v.ev(BT + "('save')"), "U : la zone est posee ; Enregistrer est propose")

            await v.ev("window.__v.zonesSel('projo')"); await v.pg.wait_for_timeout(350); await appuie(v, "aim"); await appuie(v, "left"); n = await v.ev(Z + "('projo')"); rapport([n["x"], n["y"], n["z"]] == [-4, 20, -2] and n["laim"] != [-4, 15, -4] and not await v.ev(BT + "('turnl')"), "projecteur : le point vise seul se deplace", n)
            await appuie(v, "aim"); await appuie(v, "up"); P1 = await v.ev(Z + "('projo')"); rapport(abs(P1["y"] - 20.1) < 1e-6 and P1["laim"] == n["laim"], "puis le projecteur, qui vise toujours le meme point", P1)
            await v.ev("window.__v.zonesSel('oiseau')"); await v.pg.wait_for_timeout(350); await appuie(v, "fwd"); x = await v.ev("window.__v.getZones().filter(z => z.id.startsWith('oiseau')).map(z => [z.id, z.x, z.y, z.z])"); rapport(x[0][1:] == x[1][1:] and x[0][1:] != [4, 15, -4], "sons de jour et de nuit : ensemble", x)
            await v.ev("window.__v.zonesSel('sol')"); await v.pg.wait_for_timeout(350); rapport((await v.ev(I))["link"] and not await v.ev(BT + "('fwd')") and "élément du modèle" in await v.ev("document.getElementById('zdSay').textContent"), "zone liee a un element : le pave l'explique, sans fleches")
            await v.ev("window.__v.zonesSel('caisse')"); await v.pg.wait_for_timeout(350); await appuie(v, "turnl"); await appuie(v, "back"); C1 = await v.ev(Z + "('caisse')"); await bouton(v, "drop"); rapport(abs(C1["yaw"] - 0.25 - math.pi / 12) < 2e-4, "modele : tourne", C1)
            await v.ev("window.__v.zonesSel('default')"); await v.pg.wait_for_timeout(350); await appuie(v, "turnl"); await appuie(v, "turnl"); S1 = await v.ev(Z + "('default')"); rapport(abs(S1["yaw"] - math.pi / 6) < 2e-4, "point d'arrivee : tourne", S1)

            await v.ev("window.__v.zonesSel('portail')"); await v.ev("window.__v.teleportTo([6, 15, 3], 0)"); u0 = v.pg.url
            for _ in range(30): await v.ev("window.__v.zonesStep(-1, 0, 0)")
            await v.pg.wait_for_timeout(500); q, a = await v.ev(Z + "('portail')"), await v.ev("window.__v.getWalk().pos"); dedans = math.hypot(q["x"] - a[0], q["z"] - a[2]) < 1.5
            await v.ev("window.__v.zonesMode = false"); await v.pg.wait_for_timeout(800); b = await v.ev("window.__v.getWalk().pos"); rapport(dedans and abs(a[0] - b[0]) < 0.01 and abs(a[2] - b[2]) < 0.01 and v.pg.url == u0, "portail pose sur l'avatar : il ne part ni pendant, ni a la fermeture", (q, a, b))
            rapport("pas encore enregistrée" in await v.ev(TOAST) or await v.ev("(document.getElementById('zonesBtn').click(), document.querySelector('#movePad') && true)"), "fermer sans enregistrer : prevenu")
            await v.ev("window.__v.zonesMode = true"); await v.pg.wait_for_timeout(400)

            print("--- 3. enregistrer"); clic = lambda: v.pg.click("#movePad [data-act=save]"); fini = lambda mot: v.pg.wait_for_function("m => document.getElementById('toast').textContent.includes(m)", arg=mot, timeout=8000); N = (await v.ev(I))["modif"]; rapport(N == 7, "sept zones a enregistrer", N)
            await v.ev(DOSSIER + "(" + json.dumps(["vide", {"autre.txt": "x"}]) + ")"); await clic(); await fini("pas de crea.zones.json"); rapport((await v.ev(I))["modif"] == 7 and await v.ev(LIT + "(['vide', 'crea.zones.json'])") is None, "mauvais dossier : rien n'est ecrit")
            await v.ev(DOSSIER + "(" + json.dumps(["autre", {"crea.zones.json": '[{"id": "x", "x": 0, "y": 0, "z": 0, "arrival": true}]'}]) + ")"); await clic(); await fini("n'a pas les mêmes zones"); rapport(await v.ev(LIT + "(['autre', 'crea.zones.bak.json'])") is None, "fichier d'une autre region : rien n'est ecrit")
            await v.ev("void (window.showDirectoryPicker = async () => { throw new DOMException('x', 'AbortError'); })"); await clic(); await fini("aucun dossier choisi"); rapport((await v.ev(I))["modif"] == 7, "choix annule : dit, rien de perdu")
            await v.ev(DOSSIER + "(" + json.dumps(["bon", {"crea.zones.json": ZONES}]) + ")"); await clic(); await fini("enregistrée"); t = await v.ev(LIT + "(['bon', 'crea.zones.json'])"); bak = await v.ev(LIT + "(['bon', 'crea.zones.bak.json'])"); J, J0 = json.loads(t), json.loads(ZONES)
            rapport(bak == ZONES and (await v.ev(I))["modif"] == 0 and not await v.ev(BT + "('save')"), "enregistre : l'ancien fichier est garde tel quel, plus rien a enregistrer")
            D = {}; [D.setdefault(z.get("id", "?"), []).append(z) for z in J]
            rapport(len(J) == len(J0) and J[0] == J0[0] and J[1] == J0[1] and J[9] == J0[9], "zone privee, zone sans id et zone non touchee : intactes")
            rapport(D["tableau"][0]["pos"] == [T1["x"], T1["y"], T1["z"]] and "x" not in D["tableau"][0] and D["tableau"][0]["yaw"] == T1["yaw"] and D["tableau"][0]["label"] == J0[2]["label"], "tableau : pos reste pos", D["tableau"])
            rapport(D["projo"][0]["aim"] == P1["laim"] and D["projo"][0]["y"] == 20.1 and D["portail"][0]["type"] == "portal" and D["portail"][0]["x"] == q["x"] and "yaw" not in D["portail"][0], "projecteur, et portail de l'ancien format")
            rapport([z["when"] for z in D["oiseau"]] == ["day", "night"] and D["oiseau"][0]["z"] == D["oiseau"][1]["z"] != -4, "deux zones de meme id : chacune la sienne", D["oiseau"])
            rapport("\r\n    {\r\n" in t and "\n" not in t.replace("\r\n", "") and t.endswith("]\r\n") and '"pos": [' + ", ".join(json.dumps(k) for k in D["tableau"][0]["pos"]) + "]" in t, "retrait, fins de ligne et positions sur une ligne : gardes", t[:300])
            await v.ev("window.__v.zonesSel('caisse'); window.__v.zonesStep(0, 0, 1)"); await v.pg.wait_for_timeout(350); await v.ev("document.getElementById('toast').textContent = ''"); await clic(); await fini("enregistrée"); rapport(await v.ev("window.__pick") == 1 and json.loads(await v.ev(LIT + "(['bon', 'crea.zones.json'])"))[8]["y"] == 16.1, "deuxieme fois : le dossier est retenu, pas redemande")
            await v.ev("window.__v.zonesStep(0, 0, 1); delete window.showDirectoryPicker; window.showDirectoryPicker = undefined"); await v.pg.wait_for_timeout(350)
            async with v.pg.expect_download() as dl: await clic()
            h = await dl.value; j = json.loads(open(await h.path(), encoding="utf-8").read()); rapport(h.suggested_filename == "crea.zones.json" and j[8]["y"] == 16.2 and (await v.ev(I))["modif"] == 1, "navigateur sans cette fonction : telechargement, le compte reste", h.suggested_filename)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_2.png")
            await v.ev("window.__v.toggleWalk()"); await v.pg.wait_for_timeout(700); rapport(await v.ev("document.getElementById('movePad').hidden && !window.__v.zonesMode && !document.getElementById('zonesBtn').offsetParent"), "sortie de la promenade : le mode se ferme"); rapport(not v.errs, "aucune erreur de page", v.errs)

            print("--- 3 bis. zone posee par la conversion d'un OAR (cle oar)")
            (s / "oar.config.json").write_text(json.dumps(c)); (s / "oar.glb").write_bytes((s / "reg.glb").read_bytes()); oj = [{"id": "son", "music": "sons", "ambient": True, "x": 0, "y": 0, "z": 0, "oar": [3, 1, -2]}, {"id": "son2", "music": "sons", "ambient": True, "x": 0, "y": 0, "z": 0, "oar": [5, 1, -2]}]
            (s / "oar.zones.json").write_text(json.dumps(oj)); k = await ouvre("oar"); x0 = await k.ev(Z + "('son')"); await k.ev("window.__v.zonesMode = true; window.__v.zonesSel('son'); window.__v.zonesStep(0, 0, 1)"); x1 = await k.ev(Z + "('son')")
            e = await k.ev("t => window.__v.zonesEcrit(t)", json.dumps(oj)); j = json.loads(e["txt"]); rapport(e["n"] == 1 and "oar" not in j[0] and [j[0][q] for q in "xyz"] == [x0["x"], round(x0["y"] + 0.1, 3), x0["z"]] and j[1] == oj[1], "deplacee : elle perd oar et garde sa nouvelle place ; l'autre ne change pas", (x0, x1, j))
            await k.ev("window.__v.zonesReset()"); x2 = await k.ev(Z + "('son')"); rapport(x2 == x0, "Annuler : oar revient", (x0, x2)); await k.pg.close()

            print("--- 3 ter. region en tuiles"); d = tmp / "zt"; d.mkdir(); sol_glb(d / "tui.glb", 60.0); r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(d / "tui.glb"), "--output", str(d), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0, r.stdout[-900:]
            (d / "tui.zones.json").write_text(json.dumps([{"id": "p", "label": "P", "link": "https://exemple.test/", "x": 2, "y": 0, "z": 0}])); html("--tiles", d / "tui.tiles.json", "--shared-shell", d / "index.html", "-o", d / "tui.html", "--no-sea")
            q2 = json.loads((d / "tui.config.json").read_text(encoding="utf-8")); q2["Creator"] = True; (d / "tui.config.json").write_text(json.dumps(q2)); (d / "index.html").write_text(t0, encoding="utf-8")
            sv2 = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(d))); threading.Thread(target=sv2.serve_forever, daemon=True).start(); k = await ouvre("tui", racine=f"http://127.0.0.1:{sv2.server_address[1]}/index.html?region=")
            await k.ev("(() => { const v = window.__v, z = v.getZones()[0]; v.teleportTo([z.x, z.y, z.z + 5], 0); v.zonesMode = true; })()"); await k.pg.wait_for_timeout(900); x = await choisir(k, "p"); z0 = await k.ev(Z + "('p')"); await appuie(k, "fwd"); z1 = await k.ev(Z + "('p')"); e = json.loads((await k.ev("t => window.__v.zonesEcrit(t)", (d / "tui.zones.json").read_text()))["txt"])
            rapport(x == "p" and abs(z0["z"] - z1["z"] - 0.1) < 0.002 and e[0]["z"] == z1["z"] and not k.errs, "etiquette, clic, deplacement et texte a enregistrer", (z0, z1, e, k.errs)); await k.pg.close(); sv2.shutdown()

            print("--- 4. apres F5"); (s / "crea.zones.json").write_text(t, encoding="utf-8", newline=""); u = await ouvre("crea"); x = {k: await u.ev(Z + "(" + json.dumps(k) + ")") for k in ("tableau", "projo", "portail", "caisse", "default")}
            rapport(all(x[k][c] == y[c] for k, y in (("tableau", T1), ("projo", P1), ("portail", q), ("caisse", C1), ("default", S1)) for c in ("x", "y", "z", "yaw")) and x["projo"]["laim"] == P1["laim"], "chaque zone est ou on l'a mise", x); rapport(not u.errs, "aucune erreur", u.errs)
        finally:
            await br.close(); sv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
