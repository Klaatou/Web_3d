#!/usr/bin/env python3
"""Tests 1.17.20 : mode « Zones » : fenetre Mer (createur) et trou de la mer.

 1. fenetre : couleur, niveau, niveau vise, vagues, zone calme ; pour soi seul ; Annuler ; les curseurs de Reglages suivent ;
 2. trou : l'eau n'y est pas dessinee (mer fixe et mer animee), rayon, deplacement, retrait ;
 3. NOM.config.json : seules les cles changees sont ecrites, le reste du texte ne bouge pas (mot de passe, cles inconnues, mise en forme) ; ancien garde ; mauvais dossier : rien ; retrait de la cle ; avec une zone changee ; sans acces au dossier : telecharge ;
 4. apres F5 ; un visiteur qui avait deja touche un reglage voit la nouvelle mer, sauf celle qu'il change apres ; pas de bouton pour lui ;
 5. glb2html.py : --sea-hole, garde quand la page est refaite, --update, valeurs refusees.
 Non teste : Windows, Edge. Lancer : python tests/zones_mer.py (apres python build.py)"""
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

# couleur a l'ecran d'un point de la scene : [r, v, b]
PIXEL = """(([x, y, z]) => { const v = window.__v, c = v.camera; c.updateMatrixWorld(true); const p = c.position.clone().set(x, y, z).project(c); v.renderer.render(v.scene, c); const s = v.renderer.domElement, k = document.createElement('canvas'); k.width = s.width; k.height = s.height; const g = k.getContext('2d'); g.drawImage(s, 0, 0); return [...g.getImageData(Math.round((p.x + 1) / 2 * s.width), Math.round((1 - p.y) / 2 * s.height), 1, 1).data].slice(0, 3); })"""
CH = """([k, v]) => { const e = document.querySelector('#zdForm [data-k="' + k + '"]'); if (!e) return 'absent'; if (e.type === 'checkbox') { if (e.checked !== v) e.click(); return true; } e.value = v; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); return true; }"""


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "zm"; s.mkdir(); mur_glb(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--sea-m", "1")
    x = s / "index.html"; a = "const viewer = createViewer("; t0 = x.read_text(encoding="utf-8"); assert t0.count(a) == 1; x.write_text(t0.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); fc = s / "reg.config.json"
    CT = "{\n   \"Creator\" : true,\n   \"mien\": { \"a\": [1, 2] },\n" + json.dumps(c, ensure_ascii=False, indent=3)[2:]; fc.write_text(CT, encoding="utf-8"); (s / "reg.zones.json").write_text("[]"); (s / "invite.config.json").write_text(json.dumps(c)); (s / "invite.zones.json").write_text("[]"); (s / "invite.glb").write_bytes((s / "reg.glb").read_bytes())
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom, avant=None):
            o = Onglet(br); await o.ouvrir(base + nom, viewer=False); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            if avant: await o.ev(avant); await o.pg.reload(); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            await o.ev("(() => { const v = window.__v; if (!v.walking) v.walkStart({ pos: [0, 15, 0], yaw: 0 }); v.teleportTo([0, 15, 0], 0); for (const i of ['pad', 'dock', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; } })()"); await o.pg.wait_for_function("window.__v.walking"); await o.pg.wait_for_timeout(700); return o
        fini = lambda v, mot: v.pg.wait_for_function("m => { const e = document.getElementById('toast'); return !e.hidden && e.textContent.includes(m); }", arg=mot, timeout=12000)
        async def bouton(v, k, n="#movePad"): await v.ev("document.getElementById('toast').hidden = true"); await v.pg.click(n + " [data-act=" + k + "]"); await v.pg.wait_for_timeout(300)
        mer = lambda v, k: bouton(v, k, "#zdForm")
        async def champ(v, k, w): r = await v.ev(CH, [k, w]); await v.pg.wait_for_timeout(200); return r
        cfg = lambda v, k: v.ev("k => window.__v.cfg[k]", k)
        async def eau(v, x, z): y = await v.ev("window.__v.scene.children.find(o => o.userData.isSea).position.y"); q = await v.ev("(P => { const c = window.__v.camera, a = c.position.clone(), b = c.quaternion.clone(); c.position.set(P[0], P[1] + 6, P[2] + 4); c.lookAt(...P); const r = " + PIXEL + "(P); c.position.copy(a); c.quaternion.copy(b); c.updateMatrixWorld(true); return r; })", [x, y, z]); print("   ", x, y, z, q) if os.environ.get("VOIR") else None; return q[2] > q[0] + 60
        lit = lambda v, d: v.ev(LISTE, d)
        save = "document.querySelector('#movePad [data-act=save]')"
        try:
            print("--- 1. fenetre"); v = await ouvre("reg"); await v.ev("window.__v.zonesMode = true"); await v.pg.wait_for_timeout(400); await bouton(v, "mer"); rapport(await v.ev("!document.getElementById('zdMire').hidden") and await v.ev(save + ".hidden") and await v.ev("document.querySelector('#zdForm [data-k=level]').value") == "1", "niveau du fichier ; rien a enregistrer")
            await champ(v, "color", "#ff0000"); await champ(v, "level", "0.5"); rapport(await cfg(v, "seaColor") == 0xff0000 and await cfg(v, "seaM") == 0.5 and "mer" in await v.ev("document.getElementById('zdTodo').textContent"), "couleur et niveau"); n = await v.ev("window.__v.merVise()"); await mer(v, "merlevel"); rapport(abs(await cfg(v, "seaM") - n["m"]) < 0.011 and abs(n["m"] - 0.5) > 0.3, "eau au niveau vise", n)
            await champ(v, "waves", True); await champ(v, "wave", "2"); await champ(v, "calm", "55"); await mer(v, "calmemove"); rapport(await cfg(v, "anim") is True and await cfg(v, "wave") == 2 and abs(await cfg(v, "hole") - await cfg(v, "holeFade") - 69.2) < 0.01 and abs(await cfg(v, "holeZ") - n["cz"]) < 0.01, "vagues et zone calme"); rapport(await v.ev("[...document.querySelectorAll('#optsPanel input[type=range]')].some(e => e.max === '250' && Math.abs(e.value - window.__v.cfg.seaM) < 0.26)"), "les curseurs de Reglages suivent")
            await mer(v, "merundo"); rapport(await cfg(v, "seaColor") == c["seaColor"] and await cfg(v, "seaM") == 1 and await cfg(v, "anim") is False and await v.ev(save + ".hidden"), "Annuler : comme dans le fichier"); await mer(v, "trouadd"); a = await cfg(v, "seaHole"); await mer(v, "merundo"); rapport(bool(a) and not await cfg(v, "seaHole") and await v.ev(save + ".hidden"), "Annuler retire aussi un trou que le fichier n'a pas (1.17.31)")
            print("--- 2. trou"); rapport(await eau(v, 0, -3) and await eau(v, 1, -3), "l'eau couvre le sol"); await mer(v, "trouadd"); h = (await cfg(v, "seaHole"))[0]; rapport(h["radius"] == 5 and abs(h["z"] - n["z"]) < 0.01 and not await eau(v, 0, -3), "trou au point vise : l'eau n'y est plus dessinee", h)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_1.png")
            await champ(v, "radius", "0.6"); rapport(await eau(v, 0, -3), "rayon plus petit : l'eau revient a cote"); await champ(v, "radius", "5"); await champ(v, "waves", True); await champ(v, "wave", "0"); rapport(not await eau(v, 0, -3), "mer animee : le trou aussi")
            await mer(v, "trour"); await v.pg.keyboard.down("Control"); await mer(v, "trouf"); await v.pg.keyboard.up("Control"); g = (await cfg(v, "seaHole"))[0]; rapport(abs(g["x"] - h["x"] - 0.5) < 0.01 and abs(g["z"] - h["z"] + 0.1) < 0.01, "deplace de 50 cm, de 10 cm avec Ctrl", g)
            await mer(v, "troudel"); rapport(await eau(v, 0, -3) and await v.ev("!document.querySelector('#zdForm [data-k=radius]')"), "trou retire"); await champ(v, "wave", str(c["wave"])); await champ(v, "waves", False); await mer(v, "trouadd")
            print("--- 2 bis. plusieurs"); await champ(v, "radius", "1"); await v.ev("window.__v.teleportTo([0, 15, 0], 0.9)"); await v.pg.wait_for_timeout(500); await mer(v, "trouadd"); await champ(v, "radius", "2"); H = await cfg(v, "seaHole"); rapport(len(H) == 2 and H[0]["radius"] == 1 and H[1]["radius"] == 2 and H[1]["x"] < -3, "deuxieme trou, son rayon a lui", H)
            await v.ev("window.__v.teleportTo([-2, 15, 0], 0.3)"); await v.pg.wait_for_timeout(500); E = [await eau(v, H[0]["x"], H[0]["z"] + 0.3), await eau(v, H[1]["x"] + 0.5, H[1]["z"] + 0.5), await eau(v, (H[0]["x"] + H[1]["x"]) / 2, -3.5)]; rapport(E == [False, False, True], "les deux trous sont vides, l'eau reste entre eux", E)
            await mer(v, "troun1"); await mer(v, "troub"); G = await cfg(v, "seaHole"); rapport(G[1] == H[1] and G[0] != H[0], "choisir le 1 par son numero : lui seul bouge", G); await champ(v, "waves", True); await mer(v, "calmeadd"); await champ(v, "calm", "12"); await champ(v, "fade", "4"); K = await cfg(v, "calmZones"); rapport(len(K) == 1 and K[0]["radius"] == 28.2 and K[0]["fade"] == 2 and await cfg(v, "hole") == c["hole"], "deuxieme zone calme ; la premiere ne change pas", K)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_2.png")
            Q = []
            for w0, z in ((4, None), (4, [{"x": 0, "z": 90, "radius": 40, "fade": 2}]), (0, None)):   # pixel de la mer a 90 m, hors de la premiere zone calme (30 m)
                Q.append(await v.ev("([w, z]) => { const v = window.__v; v.setCfg({ seaM: -12, hole: 30, holeFade: 1, wave: w, calmZones: z }); v.camera.position.set(0, 60, 60); v.camera.lookAt(0, 3, 90); return " + PIXEL + "([0, 3, 90]); }", [w0, z]))
            await v.ev("([m, h, f, w, z]) => window.__v.setCfg({ seaM: m, hole: h, holeFade: f, wave: w, calmZones: z })", [1, c["hole"], c["holeFade"], c["wave"], K]); rapport(Q[1] == Q[2] and Q[0] != Q[2], "une zone calme de plus : les vagues s'y effacent", Q); L = []
            for w0, f in ((0, 10), (4, 10), (4, 16)):   # 1.17.36 : 30 m demandes dans la fenetre (54,2 et 10 dans le fichier) : plat jusqu'a 29 m du centre, et seulement si les valeurs sont celles de la fenetre
                L.append(await v.ev("([w, f]) => { const v = window.__v; v.setCfg({ seaM: -12, hole: 30, holeFade: 1, wave: w, calmZones: [{ x: 0, z: 90, radius: f === 10 ? 54.2 : 30, fade: 10 }] }); v.camera.position.set(0, 60, 89); v.camera.lookAt(0, 3, 90); return [[0, 3, 62], [25, 3, 103], [-29, 3, 90], [0, 3, 118]].map(p => JSON.stringify(" + PIXEL + "(p))).join(); }", [w0, f]))
            await v.ev("([m, h, f, w, z]) => window.__v.setCfg({ seaM: m, hole: h, holeFade: f, wave: w, calmZones: z })", [1, c["hole"], c["holeFade"], c["wave"], K]); rapport(L[0] == L[1] != L[2], "30 m dans la fenetre : eau plate sur 29 m ; avec l'ancien calcul, non", L);             await mer(v, "calmen1"); rapport(await v.ev("!document.querySelector('#zdForm [data-act=calmedel]')"), "la premiere zone calme ne se retire pas"); await mer(v, "calmen2"); await mer(v, "calmedel"); rapport(await cfg(v, "calmZones") is None, "la deuxieme se retire"); await champ(v, "waves", False); await mer(v, "troun2"); await mer(v, "troudel"); rapport(len(await cfg(v, "seaHole")) == 1, "un trou retire, l'autre reste"); await mer(v, "troudel"); await v.ev("window.__v.teleportTo([0, 15, 0], 0)"); await v.pg.wait_for_timeout(500); await mer(v, "trouadd")
            print("--- 3. fichier"); await v.ev(DOSSIER, ["autre", {"reg.zones.json": "[]"}]); await bouton(v, "save"); await fini(v, "pas de reg.config.json"); rapport(len(await lit(v, "autre")) == 1, "dossier sans le fichier : rien n'est ecrit")
            await v.ev(DOSSIER, ["reg", {"reg.zones.json": "[]", "reg.config.json": CT}]); await champ(v, "color", "#112233"); await bouton(v, "save"); await fini(v, "Mer enregistrée"); await fini(v, "ne montre pas encore"); F = await lit(v, "reg"); T = bytes(F["reg.config.json"]).decode(); J = json.loads(T); J0 = json.loads(CT); h = J.pop("seaHole")[0]; w = J.pop("seaColor"); J0.pop("seaColor")
            rapport(J == J0 and h["radius"] == 5 and w == 0x112233 and sum(a not in CT for a in T.splitlines()) <= 3 and "\"Creator\" : true" in T, "seules la couleur et le trou changent dans le texte", [a for a in T.splitlines() if a not in CT]); rapport(bytes(F["reg.config.bak.json"]).decode() == CT and "reg.zones.bak.json" not in F and await v.ev(save + ".hidden"), "ancien garde ; les zones pas touchees")
            await mer(v, "troudel"); await mer(v, "merclose"); await v.pg.select_option("#zdAdd", "light"); await v.pg.wait_for_timeout(400); await v.ev("window.__v.zonesSel('')"); await v.pg.wait_for_timeout(350); await bouton(v, "save"); await fini(v, "Mer enregistrée"); F = await lit(v, "reg"); G = json.loads(bytes(F["reg.config.json"]).decode()); rapport("seaHole" not in G and G["seaColor"] == 0x112233 and len(json.loads(bytes(F["reg.zones.json"]).decode())) == 1, "avec une zone : les deux fichiers ; cle du trou retiree")
            await bouton(v, "mer"); await mer(v, "trouadd"); await champ(v, "level", "0.5"); D = []; v.pg.on("download", lambda d: D.append(d)); await v.ev("window.__sdp = window.showDirectoryPicker; Object.defineProperty(window, 'showDirectoryPicker', { value: undefined, configurable: true })"); await bouton(v, "save"); await fini(v, "reg.config.json"); await v.pg.wait_for_timeout(300); await D[0].save_as(tmp / "c.json"); d = json.loads((tmp / "c.json").read_text(encoding="utf-8")); rapport([q.suggested_filename for q in D] == ["reg.config.json"] and d["seaM"] == 0.5 and d["seaHole"][0]["radius"] == 5 and d["mien"] == {"a": [1, 2]}, "sans acces au dossier : telecharge"); rapport(not [e for e in v.errs if "404" not in e], "aucune erreur", v.errs); await v.pg.close()
            print("--- 4. apres F5"); d2 = {k: q for k, q in d.items() if k not in ("Creator",)}; w = await ouvre("invite", "(() => { const e = document.querySelector('#optsPanel input[type=checkbox]'); e.click(); e.click(); })()"); k0 = await w.ev("Object.keys(localStorage).find(k => k.startsWith('glb2html_opts_'))"); rapport(k0 and await cfg(w, "seaM") == 1, "visiteur qui a touche un reglage", k0); rapport(await w.ev("document.getElementById('zonesBtn').hidden"), "pas de mode Zones pour lui"); L = await w.ev("k => localStorage.getItem(k)", k0); await w.pg.close(); (s / "invite.config.json").write_text(json.dumps(d2))
            w = await ouvre("invite", "localStorage.setItem(" + json.dumps(k0) + ", " + json.dumps(L) + ")"); rapport(await cfg(w, "seaM") == 0.5 and not await eau(w, 0, -3), "il voit le nouveau niveau, et le trou", await cfg(w, "seaM")); await w.ev("(() => { const e = [...document.querySelectorAll('#optsPanel input[type=range]')].find(e => e.max === '250'); e.value = 2; e.dispatchEvent(new Event('input')); })()"); L = await w.ev("k => localStorage.getItem(k)", k0); await w.pg.close(); w = await ouvre("invite", "localStorage.setItem(" + json.dumps(k0) + ", " + json.dumps(L) + ")"); rapport(await cfg(w, "seaM") == 2, "le niveau qu'il choisit ensuite est garde"); rapport(not [e for e in w.errs if "404" not in e], "aucune erreur", w.errs)
        finally:
            await br.close(); sv.shutdown()
    print("--- 5. glb2html.py"); q = tmp / "cli"; q.mkdir(); (q / "a.glb").write_bytes((s / "reg.glb").read_bytes()); lire = lambda: json.loads((q / "a.config.json").read_text(encoding="utf-8")); F = ("--shared-shell", q / "index.html", "-o", q / "a.html")
    html(q / "a.glb", *F, "--sea-hole", "3", "-4.5", "900"); a = lire().get("seaHole"); html(q / "a.glb", *F); b = lire().get("seaHole"); html(q / "a.glb", *F, "--sea-hole", "1", "2", "3"); d = lire().get("seaHole"); rapport(a == b == [{"x": 3, "z": -4.5, "radius": 600}] and d == [{"x": 1, "z": 2, "radius": 3}], "--sea-hole : borne, garde quand la page est refaite, remplace", (a, b, d))
    run(DIST / "glb2html.py", "--update", "--shared-shell", q / "index.html", "-o", q / "a.html", "--wave", "2"); a = lire().get("seaHole"); run(DIST / "glb2html.py", "--update", "--shared-shell", q / "index.html", "-o", q / "a.html", "--sea-hole", "0", "0", "0"); rapport(a == [{"x": 1, "z": 2, "radius": 3}] and "seaHole" not in lire(), "--update : garde ; 0 0 0 : retire", (a, lire().get("seaHole")))
    html(q / "a.glb", *F, "--sea-hole", "1", "2", "3", "--sea-hole", "4", "5", "6", "--calm-zone", "7", "8", "9", "2", "--calm-zone", "1", "1", "50", "900"); a = lire(); html(q / "a.glb", *F); b = lire(); rapport(a["seaHole"] == b["seaHole"] == [{"x": 1, "z": 2, "radius": 3}, {"x": 4, "z": 5, "radius": 6}] and a["calmZones"] == b["calmZones"] == [{"x": 7, "z": 8, "radius": 9, "fade": 2}, {"x": 1, "z": 1, "radius": 50, "fade": 200}], "options repetees ; gardees quand la page est refaite", (a.get("seaHole"), a.get("calmZones")))
    (q / "a.config.json").write_text(json.dumps(dict(a, seaHole={"x": 1, "z": 2, "radius": 3}))); html(q / "a.glb", *F); rapport(lire()["seaHole"] == [{"x": 1, "z": 2, "radius": 3}], "ecriture de la 1.17.20 (un seul objet) : lue")


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
