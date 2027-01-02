#!/usr/bin/env python3
"""Tests 1.17.19 : mode « Zones » : balayage d'un projecteur et scenes du DJ (createur).

 1. balayage : ajouter des points au centre de l'ecran (le point eclaire d'avant est le debut), les choisir par leur numero, les deplacer, les supprimer ; vitesse et fin du trajet ; la lumiere suit ; annuler ; un seul point restant : projecteur fixe ; ce qui est ecrit ;
 2. scenes : essai des lumieres pour soi seul, enregistrer comme scene, voir, renommer, monter, supprimer, annuler ; une scene ecrite a la main est gardee telle quelle ;
 3. fichier NOM.scenes.json : ecrit seul ou avec les zones, ancien garde ; dossier qui n'a pas les memes scenes : refuse, rien n'est ecrit ; region sans scenes ; projecteur renomme a l'enregistrement : la scene suit ; sans acces au dossier : telecharge ;
 4. apres F5 : la fenetre DJ joue la scene.
 Non teste : Windows, Edge. Lancer : python tests/zones_balayage.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


def mur_glb(p):   # le sol de h37 et un mur a z = -8, face vers +z
    sol_glb(p, 20.0); b = p.read_bytes(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); reste = b[20 + n:]; g["nodes"].append({"mesh": 0, "name": "mur", "translation": [0, 0, -8], "rotation": [math.sqrt(0.5), 0, 0, math.sqrt(0.5)]}); g["scenes"][0]["nodes"] = [0, 1]
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4); p.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(reste)) + struct.pack("<I4s", len(j), b"JSON") + j + reste)


I = "window.__v.zonesInfo()"
Z = "(id => window.__v.getZones().find(z => z.id === id))"
DOSSIER = """(async ([nom, F]) => { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle(nom, { create: true }); for (const [n, t] of Object.entries(F)) { let e = d; const P = n.split('/'), f = P.pop(); for (const p of P) e = await e.getDirectoryHandle(p, { create: true });
  const w = await (await e.getFileHandle(f, { create: true })).createWritable(); await w.write(Array.isArray(t) ? new Uint8Array(t) : t); await w.close(); } window.showDirectoryPicker = async () => d; })"""
LISTE = """(async nom => { const o = {}, va = async (d, p) => { for await (const [n, h] of d.entries()) if (h.kind === 'directory') await va(h, p + n + '/'); else o[p + n] = Array.from(new Uint8Array(await (await h.getFile()).arrayBuffer())); }; await va(await (await navigator.storage.getDirectory()).getDirectoryHandle(nom), ''); return o; })"""

CHAMP = """([k, v]) => { const e = document.querySelector('#zdForm [data-k="' + k + '"]'); if (!e) return 'absent'; e.value = v; e.dispatchEvent(new Event('change')); return true; }"""
SPOT = "(() => { let r = null; window.__v.scene.traverse(o => { if (o.isSpotLight && o.intensity > 0 && !r) r = o.target.position.toArray(); }); return r; })()"
MUR = "(() => { let z = 0; window.__v.scene.traverse(o => { if (o.name === 'mur') { o.updateWorldMatrix(true, false); z = o.matrixWorld.elements[14]; } }); return z; })()"
NSPOT = "(() => { let n = 0; window.__v.scene.traverse(o => { if (o.isSpotLight && o.intensity > 0) n++; }); return n; })()"
NUM = """(i => { const v = window.__v, c = v.camera, r = document.querySelector('canvas').getBoundingClientRect(); let q = null; v.scene.traverse(o => { if (o.userData.zpt === i) q = o; }); if (!q) return null; c.updateMatrixWorld(true); q.updateWorldMatrix(true, false); const p = c.position.clone().setFromMatrixPosition(q.matrixWorld).project(c); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; })"""
FI = [{"id": "face", "label": "Face", "x": 0, "y": 19, "z": -3, "light": True, "aim": [0, 15, -3], "group": "plateau"}, {"id": "cour", "label": "Cour", "x": 3, "y": 19, "z": -3, "light": True, "group": "plateau"}, {"id": "light-1", "label": "Secret", "private": True, "x": 0, "y": 15, "z": 9, "light": True}]
MAIN = {"name": "Main", "do": ["light @plateau off", "wait 1  # une seconde", "light face on"], "note": "garder"}


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "zb"; s.mkdir(); mur_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea")
    x = s / "index.html"; a = "const viewer = createViewer("; t0 = x.read_text(encoding="utf-8"); assert t0.count(a) == 1; x.write_text(t0.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); (s / "reg.config.json").write_text(json.dumps(dict(c, Creator=True))); (s / "nue.config.json").write_text(json.dumps(dict(c, Creator=True))); (s / "nue.glb").write_bytes((s / "reg.glb").read_bytes())
    ZT = json.dumps(FI, indent=1); ST = json.dumps([MAIN]); (s / "reg.zones.json").write_text(ZT, encoding="utf-8"); (s / "nue.zones.json").write_text(ZT, encoding="utf-8"); (s / "reg.scenes.json").write_text(ST, encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom):
            o = Onglet(br); await o.ouvrir(base + nom, viewer=False); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            await o.ev("(() => { const v = window.__v; if (!v.walking) v.walkStart({ pos: [0, 15, 0], yaw: 0 }); v.teleportTo([0, 15, 0], 0); for (const i of ['pad', 'dock', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; } })()"); await o.pg.wait_for_function("window.__v.walking"); await o.pg.wait_for_timeout(700); return o
        fini = lambda v, mot: v.pg.wait_for_function("m => { const e = document.getElementById('toast'); return !e.hidden && e.textContent.includes(m); }", arg=mot, timeout=12000)
        async def bouton(v, k, n="#movePad"): await v.ev("document.getElementById('toast').hidden = true"); await v.pg.click(n + " [data-act=" + k + "]"); await v.pg.wait_for_timeout(300)
        async def prend(v, i): await v.ev("i => window.__v.zonesSel(i)", i); await v.pg.wait_for_timeout(350)
        async def regarde(v, yaw): await v.ev("y => window.__v.teleportTo([0, 15, 0], y)", yaw); await v.pg.wait_for_timeout(500)
        txt = lambda v, k: v.ev("k => (document.querySelector('#movePad [data-act=' + k + ']') || {}).textContent", k)
        lit = lambda v, d: v.ev(LISTE, d)
        lamp = lambda v, i, on: v.pg.set_checked("#zdForm [data-lamp='" + i + "']", on)
        noms = lambda v: v.ev("[...document.querySelectorAll('#zdForm .zsR input')].map(e => e.value)")
        J = lambda F, n: json.loads(bytes(F[n]).decode())
        try:
            print("--- 1. balayage"); v = await ouvre("reg"); await v.ev("window.__v.zonesMode = true"); await prend(v, "face"); rapport(await v.ev("!document.getElementById('zdMire').hidden") and await v.ev("document.querySelector('#movePad [data-act=ptdel]').hidden"), "croix au centre de l'ecran")
            await bouton(v, "ptadd"); z = await v.ev(Z + "('face')"); mz = z["lswp"][1][2] if z.get("lswp") else 0; rapport(len(z.get("lswp", [])) == 2 and z["lswp"][0] == [0, 15, -3] and abs(mz - await v.ev(MUR)) < 0.01 and "point 2" in await txt(v, "aim"), "premier ajout : du point eclaire d'avant au mur vise ; le nouveau point est choisi", z.get("lswp"))
            await bouton(v, "ptadd"); await fini(v, "même endroit"); rapport((await v.ev(I))["sweep"] == 2, "meme endroit : refuse, dit"); await regarde(v, 0.5); await bouton(v, "ptadd"); z = await v.ev(Z + "('face')"); rapport(len(z["lswp"]) == 3 and z["lswp"][2][0] < -2, "troisieme point, ailleurs sur le mur", z["lswp"]); await regarde(v, 0)
            q = await v.ev(NUM, 1); await v.pg.mouse.click(*q); await v.pg.wait_for_timeout(400); i = await v.ev(I); rapport(i["id"] == "face" and i["pt"] == 1, "clic sur le numero 2 : point 2 choisi", (q, i)); await bouton(v, "right"); await bouton(v, "up"); n = (await v.ev(Z + "('face')")); rapport(abs(n["lswp"][1][0] - z["lswp"][1][0] - 0.1) < 0.011 and abs(n["lswp"][1][1] - z["lswp"][1][1] - 0.1) < 0.011 and n["lswp"][0] == z["lswp"][0] and n["x"] == 0, "les fleches deplacent ce point, pas le projecteur", n["lswp"])
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_1.png")
            await bouton(v, "aim"); await bouton(v, "up"); n2 = await v.ev(Z + "('face')"); rapport(abs(n2["y"] - 19.1) < 0.011 and n2["lswp"] == n["lswp"] and await v.ev("document.querySelector('#movePad [data-act=ptdel]').hidden"), "bouton relache : elles deplacent le projecteur, le trajet reste")
            await bouton(v, "set"); r = [await v.ev(CHAMP, [k, w]) for k, w in (("speed", "6"), ("loop", "cycle"))]; await v.pg.wait_for_function("() => " + SPOT, timeout=30000); a = await v.ev(SPOT); await v.pg.wait_for_timeout(700); b = await v.ev(SPOT); n = await v.ev(Z + "('face')"); rapport(r == [True, True] and n["lspd"] == 6 and n["lloop"] == "cycle" and a != b, "vitesse, boucle ; la lumiere suit le trajet", (r, a, b))
            await v.ev("window.__v.zonesSel('face')"); await v.ev("window.__v.zonesAim = true"); await v.pg.wait_for_timeout(300); await bouton(v, "ptdel"); await bouton(v, "ptdel"); n = await v.ev(Z + "('face')"); rapport("lswp" not in n and "lspd" not in n and len(n["laim"]) == 3 and (await v.ev(I))["sweep"] == 0 and await v.ev("!document.querySelector('#zdForm [data-k=speed]')"), "un seul point restant : projecteur fixe, la fiche suit", n)
            await bouton(v, "reset"); n = await v.ev(Z + "('face')"); rapport((await v.ev(I))["modif"] == 0 and n["laim"] == [0, 15, -3] and n["y"] == 19, "Annuler : comme avant", n); await bouton(v, "ptadd"); await v.ev(CHAMP, ["speed", "3"])
            print("--- 2. scenes"); await bouton(v, "drop"); await bouton(v, "scenes"); await v.pg.wait_for_selector("#zdForm.zsW"); rapport(await noms(v) == ["Main"] and await v.ev("document.querySelectorAll('#zdForm [data-lamp]').length") == 2, "projecteurs et scene existante"); await v.pg.wait_for_function(NSPOT + " === 2", timeout=5000); await lamp(v, "cour", False); await v.pg.wait_for_function(NSPOT + " === 1", timeout=5000); rapport(not await v.ev("window.__v.lightState('cour')"), "eteint pour soi seul : l'etat commun ne change pas")
            await v.pg.fill("#zsNom", "Main"); await bouton(v, "scadd", "#zdForm"); await fini(v, "autre nom"); await v.pg.fill("#zsNom", "Solo"); await bouton(v, "scadd", "#zdForm"); rapport(await noms(v) == ["Main", "Solo"] and await v.ev("(t => t.includes('(changé)') && t.includes('scènes du DJ'))(document.getElementById('zdTodo').textContent)"), "nom d'une scene ecrite a la main : refuse ; nouvelle scene", (await noms(v), await txt(v, "save")))
            await lamp(v, "face", False); await v.pg.fill("#zsNom", "Noir"); await bouton(v, "scadd", "#zdForm"); await v.pg.click("#zdForm .zsR:nth-of-type(n+1) [data-act=scsee] >> nth=1"); await v.pg.wait_for_function(NSPOT + " === 1", timeout=5000); e = await v.ev("[...document.querySelectorAll('#zdForm [data-lamp]')].map(e => e.checked)"); rapport(e == [True, False], "Voir : les lumieres de la scene", e)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_2.png")
            await v.pg.click("#zdForm [data-act=scup] >> nth=2"); await v.pg.fill("#zdForm .zsR input >> nth=1", "Tout noir"); await v.pg.keyboard.press("Enter"); await v.pg.wait_for_timeout(200); rapport(await noms(v) == ["Main", "Tout noir", "Solo"], "monter, renommer", await noms(v))
            await bouton(v, "scclose", "#zdForm"); await v.pg.wait_for_function(NSPOT + " === 2", timeout=5000); rapport(True, "fenetre fermee : les lumieres communes reviennent")
            print("--- 3. fichier"); await v.ev(DOSSIER, ["autre", {"reg.zones.json": ZT, "reg.scenes.json": "[]"}]); await bouton(v, "save"); await fini(v, "pas les mêmes scènes"); F = await lit(v, "autre"); rapport(bytes(F["reg.zones.json"]).decode() == ZT and len(F) == 2, "dossier avec d'autres scenes : rien n'est ecrit", list(F))
            await v.ev(DOSSIER, ["reg", {"reg.zones.json": ZT, "reg.scenes.json": ST}]); await prend(v, ""); await v.pg.select_option("#zdAdd", "light"); await v.pg.wait_for_timeout(400); i = (await v.ev(I))["id"]; await bouton(v, "drop"); await bouton(v, "scenes"); await v.pg.fill("#zsNom", "Trois"); await bouton(v, "scadd", "#zdForm"); await bouton(v, "save"); await fini(v, "Scènes enregistrées"); F = await lit(v, "reg"); S = J(F, "reg.scenes.json"); N = {z["id"]: z for z in J(F, "reg.zones.json")}
            rapport(S[0] == MAIN and [o["name"] for o in S] == ["Main", "Tout noir", "Solo", "Trois"] and S[1]["do"] == ["light face,cour off"] and S[2]["do"] == ["light cour off", "light face on"], "scenes ecrites ; celle faite a la main intacte", S); rapport(i == "light-1" and "light-1-2" in N and S[3]["do"] == ["light face,cour,light-1-2 on"], "nom deja pris par une zone privee : la scene suit", S[3])
            rapport(bytes(F["reg.scenes.bak.json"]).decode() == ST and N["face"]["sweep"][0] == [0, 15, -3] and N["face"]["speed"] == 3 and "loop" not in N["face"], "ancien fichier garde ; balayage ecrit", N["face"]); await v.pg.wait_for_timeout(400); rapport(await v.ev("document.querySelector('#movePad [data-act=save]').hidden"), "plus rien a enregistrer")
            await v.pg.click("#zdForm [data-act=scdel] >> nth=3"); await v.pg.wait_for_timeout(400); await bouton(v, "save"); await fini(v, "Scènes enregistrées"); G = await lit(v, "reg"); rapport(len(J(G, "reg.scenes.json")) == 3 and G["reg.zones.json"] == F["reg.zones.json"], "scenes seules : le fichier des zones n'est pas touche"); await v.pg.click("#zdForm [data-act=scdel] >> nth=0"); await bouton(v, "scundo", "#zdForm"); rapport(len(await noms(v)) == 3, "Annuler les changements des scenes")
            D = []; v.pg.on("download", lambda d: D.append(d.suggested_filename)); await v.ev("Object.defineProperty(window, 'showDirectoryPicker', { value: undefined, configurable: true })"); await v.pg.click("#zdForm [data-act=scdel] >> nth=2"); await v.pg.wait_for_timeout(400); await bouton(v, "save"); await fini(v, "reg.scenes.json"); await v.pg.wait_for_timeout(300); rapport(D == ["reg.scenes.json"], "sans acces au dossier : telecharge", D); rapport(not [e for e in v.errs if "404" not in e], "aucune erreur", v.errs); await v.pg.close()
            w = await ouvre("nue"); await w.ev("window.__v.zonesMode = true"); await w.pg.wait_for_timeout(400); await bouton(w, "scenes"); await w.pg.wait_for_selector("#zsNom"); await w.pg.fill("#zsNom", "Un"); await bouton(w, "scadd", "#zdForm"); await w.ev(DOSSIER, ["nue", {"nue.zones.json": ZT}]); await bouton(w, "save"); await fini(w, "Scènes enregistrées"); H = await lit(w, "nue"); rapport(J(H, "nue.scenes.json") == [{"name": "Un", "do": ["light face,cour on"]}] and "nue.scenes.bak.json" not in H, "region sans scenes : fichier cree", list(H)); await w.pg.close()
            print("--- 4. fenetre DJ")
            for n in ("reg.zones.json", "reg.scenes.json"): (s / n).write_bytes(bytes(G[n]))
            w = await ouvre("reg"); await w.ev("document.getElementById('djBtn').click()"); await w.pg.wait_for_function("[...document.querySelectorAll('span')].some(e => e.textContent === 'Solo')", timeout=8000); await w.ev("[...document.querySelectorAll('.vcRow')].find(r => r.textContent.includes('Solo')).querySelector('button').click()"); await w.pg.wait_for_function("window.__v.lightState('cour') && !window.__v.lightState('face')", timeout=8000); rapport(True, "apres F5 : la scene se joue"); rapport(not [e for e in w.errs if "404" not in e], "aucune erreur", w.errs)
        finally:
            await br.close(); sv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
