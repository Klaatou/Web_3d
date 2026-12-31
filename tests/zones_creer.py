#!/usr/bin/env python3
"""Tests 1.17.12 : mode « Zones » : ajouter, regler, copier, supprimer (createur).

 1. region sans aucune zone : le bouton est la, chaque genre s'ajoute devant soi (un tableau sur le mur vise), fiche de reglages ; le fichier est cree dans le dossier reconnu a son NOM.config.json ; apres F5, tout y est ;
 2. region existante : reglages (seules les cles changees sont ecrites, ancien format unifie, nom par langue), copie, suppression, retablir ; identifiants des zones sans id ou en double, et d'une zone privee du meme nom ;
    les autres zones ne sont pas redessinees ; annuler ; fichier absent signale ;
 3. visiteurs presents prevenus dans le chat, seulement quand le site montre le nouveau fichier.
 Non teste : Windows, Edge, telephone, son reellement entendu. Lancer : python tests/zones_creer.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


def png(w, h):
    m = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + m(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + m(b"IDAT", zlib.compress(b"".join(b"\0" + b"\xc8\x14\x14" * w for _ in range(h)))) + m(b"IEND", b"")


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


def mur_glb(p):   # le sol de h37 et un mur a z = -8, face vers +z
    sol_glb(p, 20.0); b = p.read_bytes(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); reste = b[20 + n:]; g["nodes"].append({"mesh": 0, "name": "mur", "translation": [0, 0, -8], "rotation": [math.sqrt(0.5), 0, 0, math.sqrt(0.5)]}); g["scenes"][0]["nodes"] = [0, 1]
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4); p.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(reste)) + struct.pack("<I4s", len(j), b"JSON") + j + reste)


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


CHAMP = """([k, v]) => { const e = document.querySelector('#zdForm [data-k="' + k + '"]'); if (!e) return 'absent'; if (e.type === 'checkbox') { if (e.checked !== v) e.click(); return true; } e.value = v; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); return true; }"""
GRP = "(id => { let u = ''; window.__v.scene.traverse(o => { if (o.userData.zoneId === id) u = o.uuid; }); return u; })"
FI = [{"id": "tab", "label": {"fr": "Tableau", "en": "Picture"}, "x": 0, "y": 17, "z": -5, "image": "t.png", "w": 2, "note": "garder"}, {"label": "Premier", "link": "https://exemple.test/1", "x": 5, "y": 15, "z": 5}, {"label": "Second", "link": "https://exemple.test/2", "x": 7, "y": 15, "z": 5},
      {"id": "light-1", "label": "Secret", "private": True, "x": 0, "y": 15, "z": 9, "link": "https://exemple.test/s"}, {"id": "vieux", "label": "Vieux", "type": "url", "target": "https://exemple.test/v", "x": -5, "y": 15, "z": 5}, {"id": "jumeau", "label": "A", "link": "https://exemple.test/a", "x": 3, "y": 15, "z": 8}, {"id": "jumeau", "label": "B", "link": "https://exemple.test/b", "x": 4, "y": 15, "z": 8}]


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50"); s = tmp / "zc"; s.mkdir(); mur_glb(s / "vide.glb"); sol_glb(s / "caisse.glb", 0.5); (s / "t.png").write_bytes(png(8, 4))
    html(s / "vide.glb", "--shared-shell", s / "index.html", "-o", s / "vide.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "zc", "--chat"); f = s / "vide.zones.json"
    if f.exists(): f.unlink()
    x = s / "index.html"; a = "const viewer = createViewer("; t0 = x.read_text(encoding="utf-8"); assert t0.count(a) == 1; x.write_text(t0.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "vide.config.json").read_text(encoding="utf-8")); simple = dict(c, chat=True); c["Creator"] = True; (s / "vide.config.json").write_text(json.dumps(dict(c, presenceUrl="")))
    for n, k in (("reg", dict(c, chat=True)), ("invite", simple)): (s / (n + ".config.json")).write_text(json.dumps(k)); (s / (n + ".glb")).write_bytes((s / "vide.glb").read_bytes()); (s / (n + ".zones.json")).write_text(json.dumps(FI, indent=2), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom):
            o = Onglet(br); await o.ouvrir(base + nom, viewer=False); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            await o.ev("(() => { const v = window.__v; if (!v.walking) v.walkStart({ pos: [0, 15, 0], yaw: 0 }); v.teleportTo([0, 15, 0], 0); for (const i of ['pad', 'dock', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; } })()"); await o.pg.wait_for_function("window.__v.walking"); await o.pg.wait_for_timeout(700); return o
        dort = lambda v, n: v.pg.wait_for_timeout(n)
        async def ajoute(v, g): await v.pg.select_option("#zdAdd", g); await dort(v, 350); return (await v.ev(I))["id"]
        async def champ(v, k, w): r = await v.ev(CHAMP, [k, w]); await dort(v, 150); return r
        async def bouton(v, k): await v.pg.click("#movePad [data-act=" + k + "]"); await dort(v, 350)
        fini = lambda v, mot: v.pg.wait_for_function("m => document.getElementById('toast').textContent.includes(m)", arg=mot, timeout=8000)
        fiche = lambda v: v.ev("(window.__v.zonesFiche() || { label: [] }).label.map(c => c.k)")
        try:
            print("--- 1. region sans zones"); v = await ouvre("vide"); await v.pg.wait_for_function("!document.getElementById('zonesBtn').hidden", timeout=5000); await v.ev("document.getElementById('zonesBtn').click()"); await dort(v, 400)
            rapport(await v.ev("document.querySelectorAll('#zdAdd option').length") == 10 and (await v.ev(I))["n"] == 0, "bouton Zones, liste des neuf genres"); await v.pg.mouse.move(500, 350)
            mz = await v.ev("(() => { let z = 0; window.__v.scene.traverse(o => { if (o.name === 'mur') { o.updateWorldMatrix(true, false); z = o.matrixWorld.elements[14]; } }); return z; })()"); i = await ajoute(v, "image"); z = await v.ev(Z + "('" + i + "')"); rapport(i == "image-1" and abs(z["z"] - mz - 0.02) < 0.01 and abs(z["yaw"]) < 0.01 and z["w"] == 1.2 and await v.ev("!!document.getElementById('zdForm')"), "tableau : plaque sur le mur vise, la fiche s'ouvre", z)
            await champ(v, "image", "absente.png"); await dort(v, 900); m = await v.ev("document.getElementById('zdMiss').textContent"); await champ(v, "image", "t.png"); await dort(v, 900); m2 = await v.ev("document.getElementById('zdMiss').textContent"); d = await v.ev("window.__v.imageDiag().map(q => [q.id, q.loaded])")
            rapport("introuvable" in m and m2 == "" and d == [["image-1", "t.png"]], "fichier absent : dit ; bon nom : l'image s'affiche", (m, m2, d)); await champ(v, "w", "2.5"); await champ(v, "label", "Affiche"); z = await v.ev(Z + "('image-1')"); rapport(z["w"] == 2.5 and z["label"] == "Affiche" and "Affiche" in await v.ev("document.querySelector('#movePad .mpT').textContent") and "Affiche" in await v.ev("document.querySelector('#zdForm .mpT').textContent"), "largeur et nom", z)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_1.png")
            u = await v.ev(GRP + "('image-1')"); await bouton(v, "copy"); z2 = await v.ev(Z + "('image-2')"); rapport(z2 and abs(z2["x"] - z["x"] - 2.8) < 0.01 and z2["z"] == z["z"] and z2["target"] == "t.png" and (await v.ev(I))["id"] == "image-2" and await v.ev(GRP + "('image-1')") == u, "Copier : a cote sur le mur, la copie est choisie ; l'original n'est pas redessine", z2)
            await bouton(v, "drop"); i = await ajoute(v, "light"); z = await v.ev(Z + "('light-1')"); await champ(v, "color", "#ff8800"); await champ(v, "intensity", "3"); await champ(v, "angle", "500"); await champ(v, "group", "Scène 1"); l = await v.ev(Z + "('light-1')")
            rapport(i == "light-1" and abs(z["y"] - 19) < 0.01 and z["laim"][1] == 15 and l["lcol"] == "#ff8800" and l["lint"] == 3 and l["lang"] == 89 and l["lgrp"] == "sc-ne-1", "projecteur : 4 m au-dessus de ce qu'il eclaire ; couleur, intensite, angle borne, groupe", l)
            await dort(v, 500); rapport(await v.ev("(() => { let n = 0; window.__v.scene.traverse(o => { if (o.isSpotLight && o.intensity > 0 && o.color.getHexString() === 'ff8800') n++; }); return n; })()") == 1, "il eclaire dans la page, a la bonne couleur")
            await bouton(v, "copy"); k = await v.ev(Z + "('light-2')"); rapport(k and abs(k["x"] - l["x"] - 1) < 0.01 and abs(k["laim"][0] - l["laim"][0] - 1) < 0.01 and k["lcol"] == "#ff8800", "copie du projecteur : le point vise suit", k); await bouton(v, "drop")
            ids = {}
            for g, L in (("portal", {"portal": "index.html?region=reg", "spawn": "", "trigger": "enter"}), ("link", {"link": "https://exemple.test/", "frame": True}), ("video", {"video": "clip.mp4", "sound": True}), ("model", {"model": "caisse.glb", "scale": "2", "pitch": "90"}), ("music", {"music": "sons", "radius": "30"}), ("radio", {"radio": "https://exemple.test/flux"}), ("arrival", {"label": "Entrée"})):
                ids[g] = await ajoute(v, g); R = [await champ(v, a, b) for a, b in L.items()]; assert all(r is True for r in R), (g, R, await fiche(v)); await bouton(v, "drop")
            await dort(v, 700); rapport(ids["arrival"] == "default" and await v.ev("(() => { let n = 0; window.__v.scene.traverse(o => { if (o.isMesh && o.name === 'sol') n++; }); return n; })()") >= 2, "les autres genres ; le modele est charge ; le premier point d'arrivee s'appelle default", ids)
            N = (await v.ev(I))["modif"]; await v.ev(DOSSIER + "(" + json.dumps(["ailleurs", {"x.txt": "x"}]) + ")"); await v.pg.click("#movePad [data-act=save]"); await fini(v, "pas de vide.config.json"); rapport(N == 11, "mauvais dossier : reconnu a l'absence de NOM.config.json", N)
            await v.ev(DOSSIER + "(" + json.dumps(["neuf", {"vide.config.json": "{}"}]) + ")"); await v.pg.click("#movePad [data-act=save]"); await fini(v, "Fichier créé"); await fini(v, "ne montre pas encore"); t = await v.ev(LIT + "(['neuf', 'vide.zones.json'])"); J = {z["id"]: z for z in json.loads(t)}
            rapport(len(J) == 11 and await v.ev(LIT + "(['neuf', 'vide.zones.bak.json'])") is None and (await v.ev(I))["modif"] == 0, "fichier cree, sans copie de secours ; le site ne l'a pas : dit", list(J))
            rapport(J["portal-1"]["portal"] == "index.html?region=reg" and J["portal-1"]["trigger"] == "enter" and J["link-1"]["frame"] is True and J["video-1"]["sound"] is True and J["model-1"]["scale"] == 2 and abs(J["model-1"]["pitch"] - math.pi / 2) < 1e-6 and J["music-1"]["music"] == "sons" and J["music-1"]["radius"] == 30 and J["radio-1"]["radio"] == [["", "https://exemple.test/flux"]] and J["default"]["arrival"] is True and J["default"]["label"] == "Entrée" and not any("type" in z for z in J.values()), "ce qui est ecrit, au format unifie", J)
            await v.ev("window.__v.zonesSel('model-1'); window.__v.zonesStep(0, 0, 1)"); await dort(v, 350); await v.pg.click("#movePad [data-act=save]"); await fini(v, "Ancien fichier gardé"); rapport(True, "deuxieme enregistrement : comme un fichier existant"); rapport(not [e for e in v.errs if "404" not in e], "aucune erreur", v.errs)
            f.write_text(t, encoding="utf-8"); w = await ouvre("vide"); g = await w.ev("window.__v.getZones().map(z => z.id)"); rapport(sorted(g) == sorted(J), "apres F5 : les onze zones", g); await w.pg.close(); await v.pg.close()

            print("--- 2. region existante"); v = await ouvre("reg"); w = await ouvre("invite"); await v.ev("window.__v.zonesMode = true"); await dort(v, 400); u = await v.ev(GRP + "('z2')")
            async def prend(i): await v.ev("i => window.__v.zonesSel(i)", i); await dort(v, 350)
            await prend("tab"); await bouton(v, "set"); await champ(v, "label", "Tableau neuf"); await champ(v, "w", "3"); await champ(v, "link", "https://exemple.test/t"); k = await fiche(v); rapport("frame" in k and "trigger" in k, "un lien sur le tableau : ses reglages apparaissent", k)
            await prend("vieux"); await champ(v, "radius", "5"); await prend("jumeau-2"); await champ(v, "label", "B neuf"); await bouton(v, "reset"); rapport((await v.ev(Z + "('jumeau-2')"))["label"] == "B", "Annuler : les reglages aussi")
            await prend("z2"); n = await v.ev(I); await bouton(v, "del"); rapport(await v.ev(Z + "('z2')") is None and await v.ev(GRP + "('z2')") == "" and "z2" not in (await v.ev(I))["labels"] and "Premier" in await v.ev("document.querySelector('[data-act=undel]').textContent"), "Supprimer : elle disparait, Retablir est propose")
            await bouton(v, "undel"); rapport((await v.ev(I))["id"] == "z2" and [z["id"] for z in await v.ev("window.__v.getZones()")][1] == "z2" and (await v.ev(I))["modif"] == 2, "Retablir : a son rang, plus comptee", await v.ev(I)); await bouton(v, "del"); await prend("jumeau"); await bouton(v, "del"); await ajoute(v, "light"); await bouton(v, "drop")
            await v.ev(DOSSIER + "(" + json.dumps(["reg", {"reg.zones.json": json.dumps(FI, indent=2)}]) + ")"); await v.ev("(() => { const f = window.fetch; window.fetch = async (u, o) => { if (String(u).endsWith('reg.zones.json')) { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle('reg'); return new Response(await (await (await d.getFileHandle('reg.zones.json')).getFile()).text()); } return f(u, o); }; })()")
            await v.pg.click("#movePad [data-act=save]"); await fini(v, "enregistrée"); t = await v.ev(LIT + "(['reg', 'reg.zones.json'])"); J = json.loads(t); D = {z.get("id"): z for z in J}
            rapport(D["tab"] == {**FI[0], "label": D["tab"].get("label"), "w": 3, "link": "https://exemple.test/t", "labels": {"fr": "Tableau neuf", "en": "Picture"}} or (D["tab"]["labels"] == {"fr": "Tableau neuf", "en": "Picture"} and "label" not in D["tab"] and D["tab"]["note"] == "garder" and D["tab"]["w"] == 3), "tableau : nom francais change, l'anglais et une cle inconnue gardes", D["tab"])
            rapport("type" not in D["vieux"] and D["vieux"]["link"] == "https://exemple.test/v" and D["vieux"]["radius"] == 5, "ancien format : passe au format unifie", D["vieux"])
            rapport("z2" not in D and D["z3"]["label"] == "Second" and "jumeau" not in D and D["jumeau-2"]["label"] == "B", "apres suppression, les zones sans id ou en double gardent le nom qu'elles avaient", list(D)); rapport(D["light-1"]["label"] == "Secret" and D["light-1-2"]["light"] is True and len(J) == 6, "zone privee du meme nom : intacte, la nouvelle en prend un autre", list(D))
            print("--- 3. visiteurs"); await w.pg.wait_for_function("(document.getElementById('chatLog') || { textContent: '' }).textContent.includes('F5')", timeout=6000); rapport("La région a changé" in await w.ev("document.getElementById('chatLog').textContent"), "le visiteur present est prevenu dans le chat")
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_2.png")
            (s / "reg.zones.json").write_text(t, encoding="utf-8"); await v.pg.close(); v = await ouvre("reg"); g = await v.ev("window.__v.getZones().map(z => z.id)"); rapport(g == ["tab", "z3", "vieux", "jumeau-2", "light-1-2"], "apres F5 : ce qu'on a laisse", g); rapport(not v.errs and not w.errs, "aucune erreur", (v.errs, w.errs))
        finally:
            await br.close(); sv.shutdown(); pres.kill()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
