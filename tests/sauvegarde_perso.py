#!/usr/bin/env python3
"""Tests 1.16.90 : sauvegarde perso (fenetre « Versions »).

 1. page autonome, sans serveur : objet deplace, efface, fantome, lampe, GLB importe et deplace ; enregistrer ; page rechargee : tout est parti ; restaurer : tout revient a sa place, et se reenregistre pareil ;
    objet absent liste ; fichier d'une autre region, illisible, trop recent, recompresse ; region non modifiable : refus ;
 2. region en ligne (un GLB, puis tuiles) : seulement ce que le visiteur a modifie lui-meme (pas les modifications ni les imports de l'autre, pas un objet conduit), encore la apres un F5 ; pas encore de restauration.
Non teste : Windows, Edge, telephone.   Lancer : python tests/sauvegarde_perso.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, subprocess, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as A
from asseoir import Page, Handler
from avatars_autonome import espion, entre

dort = lambda v, n: v.pg.wait_for_timeout(n)
POS = "n => { let o = null; window.__v.scene.traverse(x => { if (!o && x.name.startsWith(n)) o = x; }); if (!o) return null; o.updateWorldMatrix(true, false); let y = o; while (y && y.visible) y = y.parent; return y ? 'cache' : [12, 13, 14].map(i => Math.round(o.matrixWorld.elements[i] * 100) / 100); }"
LISTE = "window.__v.versListe().L.map(o => [o.name.slice(0, 12), o.kinds]).sort((a, b) => JSON.stringify(a) < JSON.stringify(b) ? -1 : 1)"
FEN = "(() => { const p = document.getElementById('verPanel'); return p ? p.textContent : ''; })()"
VUES = "window.__v.oarLightInfo().filter(l => l.intensity > 0).map(l => l.color)"
ACT = "a => document.querySelector('#verPanel [data-act=' + a + ']').click()"
IMP = "async () => { const r = await window.__v.pickExport(); const f = new File([r.data], 'pouf.glb'); return (await window.__v.importGLBFromFile(f)).ok; }"


async def importe(v, nom):   # l'export d'objet est reserve au createur : un GLB du depot
    g = base64.b64encode((DIST / "avatars" / "orbe.glb").read_bytes()).decode(); r = await v.ev("async ([g, n]) => { const s = atob(g), b = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i); return (await window.__v.importGLBFromFile(new File([b], n + '.glb'))).ok; }", [g, nom]); assert r; await dort(v, 1200); await v.pg.keyboard.press("u"); await dort(v, 900)


async def ouvre(br, page):
    v = Page(); ctx = await br.new_context(locale=LOC, viewport={"width": 1100, "height": 750}); v.o = o = Onglet(br); await o.ouvrir(page.as_uri(), init=None, ctx=ctx, viewer=False); v.pg, v.ev = o.pg, o.ev; await entre(v)
    v.base = {}; await v.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }"); return v


async def devant(v, nom, d=3):
    q = await v.ev(POS, nom); v.base = dict(getattr(v, 'base', None) or {}, **{nom: q}); await v.ev("([q, d]) => window.__v.teleportTo([q[0], q[1], q[2] + d], 0)", [q, d]); await dort(v, 600); return q


async def deplace(v, nom, dy=0.1, touche="ArrowLeft", ms=600):
    await devant(v, nom, 4); await v.bulle(nom, dy=dy); await v.bouton("take"); await v.pg.keyboard.down(touche); await dort(v, ms); await v.pg.keyboard.up(touche); await dort(v, 700); await v.pg.keyboard.press("u"); await dort(v, 500); return await v.ev(POS, nom)


async def enregistre(v):
    if not await v.ev(FEN):
        await v.ev("document.getElementById('verBtn').click()")
    await dort(v, 200)
    async with v.pg.expect_download(timeout=30000) as d: await v.ev(ACT, "versave")
    f = await d.value; b = open(await f.path(), "rb").read(); z = zipfile.ZipFile(io.BytesIO(b)); return f.suggested_filename, b, z.namelist(), json.loads(z.read("sauvegarde.json"))


async def restaure(v, b, attente=2500):
    if not await v.ev(FEN):
        await v.ev("document.getElementById('verBtn').click()")
    await v.pg.set_input_files("#verFile", {"name": "s.zip", "mimeType": "application/zip", "buffer": b}); await dort(v, attente); return await v.ev(FEN)


def refait(b, methode=zipfile.ZIP_STORED, dossier="", **k):
    z = zipfile.ZipFile(io.BytesIO(b)); o = io.BytesIO(); j = json.loads(z.read("sauvegarde.json")); f = k.pop("f", None); j.update(k); f and f(j)
    with zipfile.ZipFile(o, "w", methode) as w:
        for n in z.namelist():
            w.writestr(dossier + n, json.dumps(j) if n == "sauvegarde.json" else z.read(n))
    return o.getvalue()


async def seule(br):
    print("--- 1. page autonome"); A.region(tmp / "reg.glb"); (tmp / "favicon.ico").write_bytes((DIST / "favicon.ico").read_bytes()); html(tmp / "reg.glb", "-o", tmp / "seule.html", "--no-sea", "--no-avatars"); espion(tmp / "seule.html"); v = await ouvre(br, tmp / "seule.html")
    b = await v.ev("document.getElementById('verBtn').hidden"); await v.ev("document.getElementById('verBtn').click()"); t = await v.ev(FEN); d = await v.ev("document.querySelector('[data-act=versave]').disabled")
    rapport(b is False and "Vous n'avez rien modifié" in t and d and "Restaurer un fichier" in t, "fenetre Versions vide, rien a enregistrer", (b, t, d)); await v.ev(ACT, "closever")
    p0 = await v.ev(POS, "Tabouret"); p1 = await deplace(v, "Tabouret"); await devant(v, "Banc", 4); await v.bulle("Banc", dy=0); await v.bouton("lumn"); await v.bouton("lum:c:r"); await v.ev("document.getElementById('regWin').querySelector('.rgT button').click()")
    await devant(v, "Banc", 3); await v.bulle("Banc", dy=0); ok = await v.ev(IMP); await dort(v, 800); await v.pg.keyboard.press("u"); await dort(v, 500); pi = await v.ev(POS, "import_pouf")
    await devant(v, "Borne", 3); await v.bulle("Borne", dy=0); await v.bouton("ghost"); await devant(v, "Chaise", 3); await v.bulle("Chaise", dy=0.3); await v.bouton("delete"); await dort(v, 600)
    l = await v.ev(LISTE); nom, z, L, j = await enregistre(v); t = await v.ev(FEN)
    if os.environ.get("CAPTURE"):
        await v.pg.screenshot(path=os.environ["CAPTURE"] + ".png")
    rapport(ok and [k for _, k in l] == [["lamp"], ["ghost"], ["del"], ["moved"], ["imp", "lamp"]] or sorted(map(str, (k for _, k in l))) == sorted(map(str, [["lamp"], ["ghost"], ["del"], ["moved"], ["imp", "lamp"]])), "liste : lampe, fantome, efface, deplace, importe", l)
    rapport(L == ["sauvegarde.json", "imports/1.glb"] and len(j["objs"]) == 2 and len(j["objdel"]) == 1 and len(j["objghost"]) == 1 and len(j["objlight"]) == 2 and "sauvegarde" in nom and nom.endswith(".zip") and "Enregistré (5)" in t, "fichier enregistre", (nom, L, j, t))
    await v.pg.reload(); await entre(v); await v.ev("for (const i of ['pad', 'dock', 'chat', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; }")
    x = [await v.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf")]; rapport(x[0] == p0 and x[1] != "cache" and x[2] is None and await v.ev(LISTE) == [], "page rechargee : region d'origine", x)
    t = await restaure(v, z); x = [await v.ev(POS, n) for n in ("Tabouret", "Chaise", "import_pouf")]; await v.ev("q => window.__v.teleportTo([q[0], q[1], q[2] + 4], 0)", await v.ev(POS, "Banc")); await dort(v, 900); c = await v.ev(VUES)
    rapport("Restauré : 5" in t and math.dist(x[0], p1) < 0.02 and x[1] == "cache" and x[2] and math.dist(x[2], pi) < 0.02 and c == ["ff2020", "ff2020"], "restaure : chacun a sa place, efface, lampes rouges", (t, p1, pi, x, c)); rapport(await v.ev(LISTE) == l, "meme liste", await v.ev(LISTE))
    _, z2, L2, j2 = await enregistre(v); same = lambda k: json.dumps(j[k], sort_keys=True) == json.dumps(j2[k], sort_keys=True); d = max(abs(a - b) for r in j["objs"] for a, b in zip(j["objs"][r], j2["objs"][r])); rapport(L2 == L and all(same(k) for k in ("objdel", "objghost", "objlight", "objimp")) and d < 0.001 and zipfile.ZipFile(io.BytesIO(z2)).read(L[1]) == zipfile.ZipFile(io.BytesIO(z)).read(L[1]), "reenregistre a l'identique, import octet pour octet", (d, j2))
    t = await restaure(v, z); n = await v.ev("(() => { let n = 0; window.__v.scene.traverse(o => { if (o.userData.importRef) n++; }); return n; })()"); rapport("Restauré : 5" in t and n == 1, "restaure deux fois : pas de double", (t, n))
    t = await restaure(v, refait(z, f=lambda j: j["objs"].update({"n:Fauteuil disparu": [1, 2, 3, 0, 0, 0, 1, 1]}))); rapport("Introuvables dans cette région (1)" in t and "Fauteuil disparu" in t, "objet absent : liste", t)
    t = await restaure(v, refait(z, zipfile.ZIP_DEFLATED, "mon dossier/")); rapport("Restauré : 5" in t, "zip recompresse, dans un dossier : lu", t)
    t = await restaure(v, refait(z, region="Atoll"), 500); f = await v.ev("!!document.querySelector('[data-act=verforce]')"); await v.ev(ACT, "verforce"); await dort(v, 1500); t2 = await v.ev(FEN); rapport("autre région : Atoll" in t and f and "Restauré : 5" in t2, "autre region : prevenu, puis au choix", (t, t2))
    t = [await restaure(v, b, 400) for b in (b"rien", refait(z, format="x"), refait(z, version=9), z[:len(z) // 2])]; rapport("lisible" in t[0] and "lisible" in t[1] and "plus récente" in t[2] and "lisible" in t[3], "fichiers refuses, avec la raison", t)
    faux = [x for x in v.o.errs if "404" not in x]; rapport(not faux, "aucune erreur de page", faux[:3]); await v.pg.close()
    html(tmp / "reg.glb", "-o", tmp / "seule2.html", "--no-sea", "--no-avatars", "--no-edit-objects"); espion(tmp / "seule2.html"); v = await ouvre(br, tmp / "seule2.html"); r = await v.ev("async b => { const z = await window.__v.versLit(new File([new Uint8Array(b)], 's.zip')); return [z.error || '', (await window.__v.versRestaure(z)).error, document.getElementById('verBtn').hidden]; }", list(z)); rapport(r == ["", "noedit", True] and await v.ev(POS, "Tabouret") == p0, "region non modifiable : refus, rien n'est touche", r); await v.pg.close()


async def enligne(br, mode, port):
    T = lambda x: f"[{mode}] " + x; print("--- 2. en ligne :", mode); s = tmp / ("sv_" + mode); s.mkdir(); A.region(s / "reg.glb"); src = [s / "reg.glb"]; a = "const viewer = createViewer("
    if mode == "tuiles":
        r = subprocess.run([sys.executable, str(DIST / "glb2tiles.py"), str(s / "reg.glb"), "--output", str(s), "--force", "--nopause"], stdin=subprocess.DEVNULL, capture_output=True); assert r.returncode == 0; (s / "reg.glb").unlink(); src = ["--tiles", s / "reg.tiles.json"]
    html(*src, "--shared-shell", s / "index.html", "-o", s / "reg.html", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "sv" + mode, "--no-sea"); f = s / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(a, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); url = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    v = await Page().ouvrir(br, url, False); w = await Page().ouvrir(br, url, False); await dort(v, 800)
    p1 = await deplace(v, "Tabouret"); await deplace(w, "Chaise", dy=0.3); await importe(v, "pouf")
    await importe(w, "autre")
    await devant(v, "Borne", 3); await v.bulle("Borne", dy=0); await v.bouton("drive"); await v.pg.keyboard.down("ArrowUp"); await dort(v, 700); await v.pg.keyboard.up("ArrowUp"); await v.pg.keyboard.press("j"); await dort(v, 900)
    l, k = await v.ev(LISTE), await w.ev(LISTE); g = lambda L: sorted(str(x[1]) for x in L); rapport(g(l) == ["['imp']", "['moved']"] and g(k) == ["['imp']", "['moved']"] and l != k, T("chacun ne voit que ses modifications ; conduire n'en est pas une"), (l, k))
    nom, z, L, j = await enregistre(v); t = await v.ev(FEN); rapport(L == ["sauvegarde.json", "imports/1.glb"] and len(j["objs"]) == 2 and "pas encore possible" in t and not await v.ev("!!document.getElementById('verFile')"), T("enregistre ; restaurer : pas encore"), (L, j, t))
    await v.pg.reload(); await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000); await v.ev("window.__v.walking || window.__v.toggleWalk()"); await dort(v, 4500); await v.ev("q => window.__v.teleportTo([q[0], q[1], q[2] + 4], 0)", p1); await dort(v, 1500)
    l2 = await v.ev(LISTE); _, z2, L2, j2 = await enregistre(v); rapport(l2 == l and L2 == L and zipfile.ZipFile(io.BytesIO(z2)).read(L[1]) == zipfile.ZipFile(io.BytesIO(z)).read(L[1]), T("apres un F5 : pareil, import compris"), (l, l2, L2))
    if mode == "tuiles":      # tuile dechargee quand un autre deplace un objet, atteinte longtemps apres (ici 1,5 s au lieu de 3 minutes)
        h = f.read_text(encoding="utf-8"); assert h.count("now - e.t > 180000") == 1; (s / "vite.html").write_text(h.replace("now - e.t > 180000", "now - e.t > 1500"), encoding="utf-8")
        u = await Page().ouvrir(br, url.replace("index.html?region=reg", "vite.html?region=reg&radius=10"), False); q0 = await u.ev(POS, "Canape"); await u.ev("window.__v.teleportTo([900, 60, 900], 0)"); parti = True
        try:
            await u.pg.wait_for_function("!window.__v.scene.getObjectByName('Canape')", timeout=20000)
        except Exception:
            parti = False
        q1 = await deplace(w, "Canape"); await dort(u, 4500); await u.ev("q => window.__v.teleportTo([q[0], q[1], q[2] + 4], 0)", q0); await u.pg.wait_for_function("window.__v.scene.getObjectByName('Canape')", timeout=20000); await dort(u, 2500); q2 = await u.ev(POS, "Canape")
        rapport(parti and math.dist(q0, q1) > 0.2 and math.dist(q1, q2) < 0.03, T("objet deplace pendant que sa tuile est dechargee : a sa nouvelle place, meme tard"), (parti, q0, q1, q2)); await u.pg.close()
    faux = [x for x in v.o.errs + w.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, T("aucune erreur de page"), faux[:3]); await v.pg.close(); await w.pg.close(); sv.shutdown()


async def main():
    from playwright.async_api import async_playwright
    pres, port = lancer_presence("--max-per-ip", "50")
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            for m in os.environ.get("MODES", "seule un tuiles").split():
                await (seule(br) if m == "seule" else enligne(br, m, port))
        finally:
            await br.close(); pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
