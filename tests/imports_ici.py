#!/usr/bin/env python3
"""Tests 1.17.12 : « Amener tout devant moi » (fenetre « Versions »).

 Deux GLB importes et poses dans une region, enregistres ; le zip restaure dans une AUTRE region : ils arrivent a leurs coordonnees d'origine, puis ensemble devant soi, en main, avec les memes places entre eux ;
 deplaces et tournes d'un bloc, poses, l'un repris seul ; un nouveau zip porte le nom et les places de la nouvelle region, restaurable la sans avertissement ; l'ancien zip ne change pas.
 Region qui n'autorise pas les modifications : refus. Non teste : Windows, tuiles, version partagee en ligne (tests/versions.py). Lancer : python tests/imports_ici.py (apres python build.py)"""
import asyncio, base64, functools, http.server, io, json, math, os, sys, threading, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


IMP = "async ([n, dx, dz]) => { const v = window.__v, r = await v.importGLBFromFile(new File([await (await fetch('caisse.glb')).arrayBuffer()], n + '.glb')); v.moveBy(dx, 0, dz); v.carryToggle(); return r.ok; }"
OU = "(() => { const R = {}; window.__v.scene.traverse(o => { if (o.userData.imported && o.name.startsWith('import_')) { o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; R[o.userData.importName] = [e[12], e[13], e[14]].map(x => Math.round(x * 1000) / 1000); } }); return R; })()"
ZIP = "async () => { const r = await window.__v.versEnregistre(); if (!r.n) return ''; const b = new Uint8Array(await r.data.arrayBuffer()); let s = ''; for (const x of b) s += String.fromCharCode(x); return btoa(s); }"
FEN = "(() => { const p = document.getElementById('verPanel'); return p ? p.textContent : ''; })()"


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "ii"; s.mkdir(); sol_glb(s / "caisse.glb", 0.5); sol_glb(s / "a.glb", 60.0); html(s / "a.glb", "--shared-shell", s / "index.html", "-o", s / "a.html", "--no-sea")
    x = s / "index.html"; a = "const viewer = createViewer("; t0 = x.read_text(encoding="utf-8"); assert t0.count(a) == 1; x.write_text(t0.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "a.config.json").read_text(encoding="utf-8")); c["room"] = "Atoll"; (s / "a.config.json").write_text(json.dumps(c))
    for n, k in (("b", dict(c, room="Phare")), ("ferme", dict(c, room="Phare", noEdit=True))): (s / (n + ".config.json")).write_text(json.dumps(k)); (s / (n + ".glb")).write_bytes((s / "a.glb").read_bytes())
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom, pos):
            o = Onglet(br); await o.ouvrir(base + nom, viewer=False); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            await o.ev("p => { const v = window.__v; if (!v.walking) v.walkStart({ pos: p, yaw: 0 }); v.teleportTo(p, 0); for (const i of ['pad', 'dock', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; } }", list(pos)); await o.pg.wait_for_function("window.__v.walking"); await o.pg.wait_for_timeout(600); return o
        lit = lambda b: json.loads(zipfile.ZipFile(io.BytesIO(b)).read("sauvegarde.json"))
        async def restaure(v, b):
            if not await v.ev(FEN): await v.ev("document.getElementById('verBtn').click()")
            await v.pg.set_input_files("#verFile", {"name": "s.zip", "mimeType": "application/zip", "buffer": b}); await v.pg.wait_for_timeout(1500); return await v.ev(FEN)
        ec = lambda P: [round(P["table"][i] - P["chaise"][i], 2) for i in range(3)]
        try:
            v = await ouvre("a", (20, 15, 20)); ok = [await v.ev(IMP, ["table", 0, 0]), await v.ev(IMP, ["chaise", 2.5, -1])]; await v.pg.wait_for_timeout(700); A = await v.ev(OU); z = base64.b64decode(await v.ev(ZIP)); j = lit(z); rapport(ok == [True, True] and len(j["objimp"]) == 2 and j["region"] == "Atoll", "region Atoll : deux imports enregistres", (A, j["region"])); await v.pg.close()
            v = await ouvre("b", (-30, 15, -10)); t = await restaure(v, z); rapport("autre région" in t and await v.ev(OU) == {}, "region Phare : la page previent, rien n'est encore pose", t); await v.ev("document.querySelector('#verPanel [data-act=verforce]').click()"); await v.pg.wait_for_timeout(2000); B = await v.ev(OU); rapport(all(abs(B[k][i] - A[k][i]) < 0.01 for k in A for i in range(3)), "restaures quand meme : aux coordonnees de l'autre region", (A, B))
            await v.ev("document.querySelector('#verPanel [data-act=imphere]').click()"); await v.pg.wait_for_timeout(500); D = await v.ev(OU); w = await v.ev("window.__v.getWalk().pos"); m = [(D["table"][i] + D["chaise"][i]) / 2 for i in range(3)]
            rapport(await v.ev("window.__v.moving") and ec(D) == ec(A) and abs(m[0] - w[0]) < 0.1 and 2 < w[2] - m[2] < 6 and abs(D["table"][1] - w[1]) < 0.05, "devant soi, au sol, en main, les memes places entre eux", (D, w, ec(A), ec(D)))
            for _ in range(5): await v.ev("window.__v.moveStep(0, 1, 0)")
            E = await v.ev(OU); rapport(ec(E) == ec(A) and abs(E["table"][0] - D["table"][0] - 0.5) < 0.01, "deplaces d'un bloc", E); await v.ev("window.__v.movePivot()"); F = await v.ev(OU); e, f = ec(A), ec(F); rapport(abs(math.hypot(e[0], e[2]) - math.hypot(f[0], f[2])) < 0.02 and abs(abs(f[0]) - abs(e[2])) < 0.02, "tournes d'un bloc", (e, f))
            await v.pg.keyboard.press("KeyU"); await v.pg.wait_for_timeout(400); await v.ev("document.getElementById('verBtn').click()"); await v.pg.wait_for_timeout(300); await v.ev("document.querySelector('#verPanel [data-act=imptake]').click()"); await v.pg.wait_for_timeout(300); H = await v.ev(OU); await v.ev("window.__v.moveStep(0, 0, 1)"); F2 = await v.ev(OU)
            rapport(H == F and ec(F2) == ec(F) and abs(F2["chaise"][1] - F["chaise"][1] - 0.1) < 0.01, "Tout prendre sur place : le bloc entier, sans qu'il bouge a la prise", (F, H, F2)); F = F2
            await v.pg.keyboard.press("KeyU"); await v.pg.wait_for_timeout(500); z2 = base64.b64decode(await v.ev(ZIP)); k = lit(z2); P = {o["name"]: k["objs"][o["ref"]][:3] for o in k["objimp"]}
            rapport(k["region"] == "Phare" and len(P) == 2 and all(abs(P[n][i] - F[n][i]) < 0.01 for n in P for i in range(3)) and not k["objdel"] and len(zipfile.ZipFile(io.BytesIO(z2)).namelist()) == 3, "nouveau zip : la nouvelle region, les nouvelles places, les deux GLB", (k["region"], P, F)); rapport(lit(z) == j, "l'ancien zip ne change pas"); await v.pg.close()
            v = await ouvre("b", (0, 15, 0)); t = await restaure(v, z2); G = await v.ev(OU); rapport("autre région" not in t and all(abs(G[n][i] - F[n][i]) < 0.01 for n in F for i in range(3)), "restaure dans Phare : sans avertissement, a la bonne place", (t[:200], G)); rapport(not v.errs, "aucune erreur", v.errs); await v.pg.close()
            v = await ouvre("ferme", (0, 15, 0)); rapport((await v.ev("window.__v.importsIci()")).get("error") == "noedit", "region non modifiable : refus")
        finally:
            await br.close(); sv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
