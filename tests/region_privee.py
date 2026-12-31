#!/usr/bin/env python3
"""Tests 1.17.16 : region privee : un mot de passe a l'entree (« password » de NOM.config.json).

 1. page : question avant tout chargement (ni GLB, ni zones, ni titre) ; mauvais mot de passe ; bon mot de passe, retenu ; en clair ou brouille (compare a hashlib) ; region ouverte inchangee.
 2. createur : fenetre « Region privee » : changer, ouvrir a tous ; seule la valeur de « password » change dans le fichier ; ancien fichier garde ; invite encore la renvoye a l'entree ; navigateur sans ecriture ; dossier faux.
 3. outils : une page refaite reste privee ; --scan-sites retire la region de la carte.
 Le selecteur de dossier est remplace par un faux dossier qui ecrit sur le disque du test. Non teste : Windows, Edge, telephone, un vrai site.
 Lancer : python tests/region_privee.py (apres python build.py)"""
import asyncio, functools, hashlib, http.server, json, os, re, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

DEMANDES = []


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
    def do_GET(self): DEMANDES.append(self.path); super().do_GET()
    def do_HEAD(self): DEMANDES.append(self.path); super().do_HEAD()


FAUX = """nom => { window.__pick = 0; window.showDirectoryPicker = async () => { window.__pick++; return { name: nom, queryPermission: async () => 'granted', getFileHandle: async (f, o) => {
  if (!(o && o.create) && await window.__lit(nom, f) === null) throw new DOMException('x', 'NotFoundError');
  return { getFile: async () => ({ text: async () => window.__lit(nom, f) }), createWritable: async () => { let t = ''; return { write: async x => { t += x; }, close: async () => window.__ecrit(nom, f, t) }; } }; } }; }; }"""
FEN = "(() => { const p = document.getElementById('privPanel'); return p ? p.textContent : ''; })()"
MSG = "(() => { const p = document.getElementById('msg'); return p ? p.textContent : null; })()"


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "rp"; s.mkdir(); (s / "Fort").mkdir(); (s / "autre").mkdir(); d = s / "Fort"; sol_glb(d / "Fort.glb", 20.0); html(d / "Fort.glb", "--shared-shell", s / "index.html", "-o", d / "Fort.html", "--no-sea"); cf = d / "Fort.config.json"
    f = s / "index.html"; t = f.read_text(encoding="utf-8"); a = "const viewer = createViewer("; assert t.count(a) == 1 and t.count("}, 60000);\n  }\n  const zdSave") == 1; f.write_text(t.replace(a, "const viewer = window.__v = createViewer(").replace("}, 60000);\n  }\n  const zdSave", "}, 1500);\n  }\n  const zdSave"), encoding="utf-8")
    j0 = json.loads(cf.read_text(encoding="utf-8")); j0["title"] = "Mon fort"; j0["room"] = "fort"
    pose = lambda **k: cf.write_text(json.dumps(dict(j0, **k), ensure_ascii=False, indent=2).replace("\n", "\r\n"), encoding="utf-8", newline="")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=Fort/Fort"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        prete = lambda v: v.pg.wait_for_function("window.__v && window.__v.model", timeout=40000); porte = lambda v: v.pg.wait_for_selector("#privForm", timeout=20000)
        async def ouvre(ctx): o = Onglet(br); await o.ouvrir(url, ctx=ctx, viewer=False); return o
        async def tape(v, mot): await v.pg.fill("#privMot", mot); await v.pg.keyboard.press("Enter"); await v.pg.wait_for_timeout(250)
        async def marche(v): await prete(v); await v.ev("void (window.__v.walking || window.__v.walkStart({ pos: [0, 15, 4], yaw: 0 }))"); await v.pg.wait_for_function("window.__v.walking"); await v.pg.wait_for_timeout(300)
        try:
            print("--- 1. entree"); pose(); c0 = await br.new_context(locale=LOC); v = await ouvre(c0); await prete(v); rapport(await v.ev("!document.getElementById('privForm')"), "region sans mot de passe : rien ne change"); await v.pg.close(); await c0.close()
            pose(password="Été 26"); c1 = await br.new_context(locale=LOC); DEMANDES.clear(); v = await ouvre(c1); await porte(v); await v.pg.wait_for_timeout(800); vu = [x for x in DEMANDES if "Fort" in x and "region=" not in x]
            rapport(vu == ["/Fort/Fort.config.json"] and "fort" not in (await v.pg.title()).lower() and "Région privée" in await v.ev(MSG), "la question d'abord : ni modele, ni zones, ni titre", (vu, await v.pg.title(), await v.ev(MSG)))
            await tape(v, "ete 26"); m = await v.ev(MSG); await tape(v, ""); rapport("incorrect" in m and await v.ev("!!document.getElementById('privForm')") and not any(".glb" in x for x in DEMANDES), "mauvais mot de passe : dit, rien n'est charge", m)
            await tape(v, " Été 26 "); await prete(v); rapport(await v.pg.title() == "Mon fort", "bon mot de passe : la region s'ouvre"); await v.pg.reload(); await prete(v); rapport(True, "F5 : il est retenu")
            H = lambda m, sel="0a1b": "sha256:%s:%s" % (sel, hashlib.sha256((sel + ":" + m).encode("utf-8")).hexdigest()); L = ["a", "Été 26", "x" * 51, "x" * 52, "é" * 40, "Орбија 飛", "z" * 100]
            await v.pg.close(); pose(password=H("Été 26")); v = await ouvre(c1); await prete(v); rapport(True, "mot de passe brouille : le meme mot marche")
            await v.pg.close(); r = []
            for m in L:
                pose(password=H(m)); c = await br.new_context(locale=LOC); w = await ouvre(c); await porte(w); await tape(w, m + "?"); non = await w.ev("!!document.getElementById('privForm')"); await tape(w, m); r.append((non, await w.ev("!document.getElementById('privForm')"))); await c.close()
            rapport(r == [(True, True)] * len(L), "empreinte : la meme que hashlib, de 1 a 100 lettres, tous alphabets", r)

            print("--- 2. createur"); pose(password=H("vieux"), Creator=True, note="a \"password\" b"); (s / "regions.json").write_text(json.dumps({"regions": [{"name": "Fort", "url": "index.html?region=Fort/Fort", "room": "fort", "x": 3, "y": 4}, {"name": "Lagon", "url": "https://x.example/l.html", "room": "l"}]}))
            async def createur(c):
                await c.expose_function("__lit", lambda n, f: (s / n / f).read_bytes().decode("utf-8") if (s / n / f).is_file() else None); await c.expose_function("__ecrit", lambda n, f, t: (s / n / f).write_bytes(t.encode("utf-8")))
            ci, cc = await br.new_context(locale=LOC), await br.new_context(locale=LOC); await createur(cc); i = await ouvre(ci); await porte(i); await tape(i, "vieux"); await prete(i); v = await ouvre(cc); await porte(v); await tape(v, "vieux"); await marche(v); await v.pg.wait_for_function("!document.getElementById('privBtn').hidden", timeout=6000)
            avant = cf.read_bytes().decode("utf-8"); await v.ev("document.getElementById('privBtn').click()"); rapport("est privée" in await v.ev(FEN) and await v.pg.is_visible("[data-act=privopen]"), "fenetre du createur", await v.ev(FEN))
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_fen.png"); q = await br.new_context(locale=LOC, viewport={"width": 700, "height": 450}); w = await ouvre(q); await porte(w); await tape(w, "non"); await w.pg.screenshot(path=os.environ["CAPTURE"] + "_porte.png"); await q.close()
            await v.ev("n => (" + FAUX + ")(n)", "autre"); await v.pg.fill("#privNew", "neuf 1"); await v.pg.click("[data-act=privsave]"); await v.pg.wait_for_timeout(500); rapport("Rien n'est enregistré" in await v.ev(FEN) and cf.read_bytes().decode("utf-8") == avant, "mauvais dossier : refuse, rien d'ecrit", await v.ev(FEN))
            await v.ev("n => (" + FAUX + ")(n)", "Fort"); await v.pg.click("[data-act=privsave]"); await v.pg.wait_for_timeout(900); ap = cf.read_bytes().decode("utf-8"); j = json.loads(ap); x = await v.ev(FEN)
            rapport(re.sub(r"sha256:\w+:\w+", "", ap) == re.sub(r"sha256:\w+:\w+", "", avant) and ap != avant and j["password"] == H("neuf 1", j["password"].split(":")[1]) and "neuf" not in ap and (d / "Fort.config.bak.json").read_bytes().decode("utf-8") == avant, "nouveau mot de passe : le reste du fichier ne bouge pas, l'ancien est garde", ap[-200:])
            rapport("L'ancien ne marche plus" in x and "encore sur la carte" in x and "hébergeur" not in x, "le site le montre deja ; la carte est signalee", x)
            await porte(i); m = await i.ev(MSG); await tape(i, "vieux"); m2 = await i.ev(MSG); await tape(i, "neuf 1"); await prete(i); rapport("a changé" in m and "incorrect" in m2, "l'invite encore la est renvoye a l'entree ; l'ancien ne marche plus", (m, m2))
            await v.pg.wait_for_timeout(3500); rapport(await v.ev("window.__v.walking"), "le createur, lui, reste"); await v.pg.reload(); await prete(v); rapport(True, "et n'a rien a retaper"); await marche(v)
            await v.ev("n => (" + FAUX + ")(n)", "Fort"); await v.pg.wait_for_function("!document.getElementById('privBtn').hidden", timeout=6000); await v.ev("document.getElementById('privBtn').click()"); await v.pg.click("[data-act=privopen]"); await v.pg.wait_for_timeout(800); c = await br.new_context(locale=LOC); w = await ouvre(c); await prete(w); rapport(json.loads(cf.read_bytes().decode("utf-8"))["password"] == "" and "ouverte à tous" in await v.ev(FEN), "Ouvrir a tous : plus de question", await v.ev(FEN)); await c.close()
            await v.pg.wait_for_timeout(2500); rapport(await i.ev("!!window.__v.model"), "l'invite reste aussi")
            pose(Creator=True); avant = cf.read_bytes().decode("utf-8"); await v.pg.fill("#privNew", "a\"b\\c"); await v.pg.click("[data-act=privsave]"); await v.pg.wait_for_timeout(800); ap = json.loads(cf.read_bytes().decode("utf-8")); rapport({k: x for k, x in ap.items() if k != "password"} == json.loads(avant) and ap["password"].startswith("sha256:"), "fichier sans la cle : elle est ajoutee", list(ap)[:3])
            await v.ev("void (window.showDirectoryPicker = undefined)"); await v.pg.fill("#privNew", "tel"); await v.pg.click("[data-act=privsave]"); await v.pg.wait_for_timeout(300); x = await v.ev(FEN); rapport("Fort.config.json" in x and '"password": "sha256:' in x, "navigateur qui n'ecrit pas : la ligne a mettre a la main", x)
            rapport(not v.errs and not i.errs, "aucune erreur de page", (v.errs, i.errs))
        finally:
            await br.close(); sv.shutdown()

    print("--- 3. outils"); mot = json.loads(cf.read_text(encoding="utf-8"))["password"]; html(d / "Fort.glb", "--shared-shell", s / "index.html", "-o", d / "Fort.html", "--no-sea"); rapport(json.loads(cf.read_text(encoding="utf-8")).get("password") == mot, "page refaite par glb2html.py : toujours privee")
    j = json.loads(cf.read_text(encoding="utf-8")); j["room"] = "fort"; cf.write_text(json.dumps(j), encoding="utf-8"); scan = lambda: subprocess.run([sys.executable, str(DIST / "glb2html.py"), "--scan-sites", str(s), "--lang", "fr"], capture_output=True, stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8")).stdout.decode("utf-8")
    o = scan(); L = json.loads((s / "regions.json").read_text(encoding="utf-8"))["regions"]; rapport([x["name"] for x in L] == ["Lagon"] and "région privée" in o and "3, 4" in o, "--scan-sites : retiree de la carte, sa place est dite", o)
    j["password"] = ""; cf.write_text(json.dumps(j), encoding="utf-8"); scan(); rapport(len(json.loads((s / "regions.json").read_text(encoding="utf-8"))["regions"]) == 2, "ouverte de nouveau : elle y revient")


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
