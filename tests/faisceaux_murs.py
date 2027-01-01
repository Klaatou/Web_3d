#!/usr/bin/env python3
"""Tests 1.17.31 : projecteurs : un mur arrete la lumiere et le faisceau ; la face du projecteur est eclairee ; reglages dans le mode « Zones ».

 1. un mur entre le projecteur et le point vise : ni lumiere ni faisceau derriere ; mur retire puis remis ; case « Murs... » decochee ; une lampe ou pas ;
 2. le faisceau part de la face du projecteur, aussi large qu'elle ; la face brille quand il est allume, pas quand il est eteint ;
 3. fiche du projecteur : « Faisceau visible » ; 0 : aucun faisceau, la lumiere reste ;
 4. fenetre « Lumieres... » : pour soi seul, Annuler, NOM.config.json (seules les cles changees), apres F5, reglages du createur gardes.
 Non teste : Windows, Edge, vraie carte graphique. Lancer : python tests/faisceaux_murs.py (apres python build.py)"""
import asyncio, functools, http.server, io, json, os, re, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37, lumieres_murs as LM
from PIL import Image

LM.OBJ[:] = [("terrain", (-20, -0.4, -20, 20, 0, 20), 1), ("paroi", (0, 0, -6, 0.3, 7, 6), 1), ("fond", (-20, 0, -12, 20, 9, -11.8), 1)]
D = (-0.05, 12.4, 3.967)   # ou la page pose cette region
W = lambda q: [round(a + b, 3) for a, b in zip(q, D)]
ZONES = [{"id": "proj", "label": "", "light": True, **dict(zip("xyz", W((-6, 5, 0)))), "aim": W((4, 0, 0)), "color": "#ff2020", "intensity": 20, "angle": 12, "range": 30}]

CH = """([k, v]) => { const e = document.querySelector('#zdForm [data-k="' + k + '"]'); if (!e) return 'absent'; if (e.type === 'checkbox') { if (e.checked !== v) e.click(); return true; } e.value = v; e.dispatchEvent(new Event('input')); e.dispatchEvent(new Event('change')); return true; }"""
DOSSIER = """(async ([nom, F]) => { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle(nom, { create: true }); for (const [n, t] of Object.entries(F)) { let e = d; const P = n.split('/'), f = P.pop(); for (const p of P) e = await e.getDirectoryHandle(p, { create: true });
  const w = await (await e.getFileHandle(f, { create: true })).createWritable(); await w.write(Array.isArray(t) ? new Uint8Array(t) : t); await w.close(); } window.showDirectoryPicker = async () => d; })"""
LISTE = """(async nom => { const o = {}, va = async (d, p) => { for await (const [n, h] of d.entries()) if (h.kind === 'directory') await va(h, p + n + '/'); else o[p + n] = Array.from(new Uint8Array(await (await h.getFile()).arrayBuffer())); }; await va(await (await navigator.storage.getDirectory()).getDirectoryHandle(nom), ''); return o; })"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "fm"; s.mkdir(); LM.maison(s / "reg.glb"); html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea")
    x = s / "index.html"; a = "const viewer = createViewer("; t = x.read_text(encoding="utf-8"); assert t.count(a) == 1; x.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    fc = s / "reg.config.json"; c = json.loads(fc.read_text(encoding="utf-8")); c.update(night=True, ambient=0.2, Creator=True, mien={"a": 1}); CT = json.dumps(c, ensure_ascii=False, indent=3); fc.write_text(CT, encoding="utf-8"); (s / "reg.zones.json").write_text(json.dumps(ZONES), encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region=reg"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); o = Onglet(br); await o.ouvrir(base, viewer=False)
        pret = lambda: o.pg.wait_for_function("document.getElementById('msg') === null && window.__v && window.__v.model && window.__v.beamInfo().length", timeout=60000)
        async def vue(cam, vise): await o.ev("([c, t]) => { const v = window.__v; v.controls.maxPolarAngle = Math.PI; v.controls.target.set(...t); v.camera.position.set(...c); v.camera.lookAt(...t); v.controls.update(); v.setCfg({}); }", [W(cam), W(vise)]); await o.pg.wait_for_timeout(1200)
        async def vois(*pts, attente=1300):
            await o.pg.wait_for_timeout(attente)
            return await o.ev("""L => { const v = window.__v, c = v.camera, r = v.renderer, g = r.getContext(), W = r.domElement.width, H = r.domElement.height; c.updateMatrixWorld(true); r.render(v.scene, c);
              return L.map(q => { const p = c.position.clone().set(...q).project(c), b = new Uint8Array(4 * 25); g.readPixels(Math.round((p.x + 1) / 2 * W) - 2, Math.round((p.y + 1) / 2 * H) - 2, 5, 5, g.RGBA, g.UNSIGNED_BYTE, b); const s = [0, 0, 0]; for (let i = 0; i < 100; i++) if (i % 4 < 3) s[i % 4] += b[i] / 25; return s.map(Math.round); }); }""", [W(q) for q in pts])
        AV, AP, SOL, LOIN = (-3, 3.5, 0), (1.6, 1.4, 0), (4, 0, 0), (4, 0, -5)
        rouge = lambda q, n: q[0] - n[0]
        case = lambda: o.ev("document.getElementById('optOarWalls').click()")
        MUR = "dy => window.__v.model.traverse(q => { if (q.name === 'paroi') { q.position.y += dy; q.updateMatrix(); q.updateMatrixWorld(true); } })"
        fini = lambda mot: o.pg.wait_for_function("m => { const e = document.getElementById('toast'); return !e.hidden && e.textContent.includes(m); }", arg=mot, timeout=12000)
        async def bouton(k, n="#movePad"): await o.ev("document.getElementById('toast').hidden = true"); await o.pg.click(n + " [data-act=" + k + "]"); await o.pg.wait_for_timeout(400)
        async def champ(k, w): r = await o.ev(CH, [k, w]); await o.pg.wait_for_timeout(500); return r
        cfg = lambda k: o.ev("k => window.__v.cfg[k]", k)
        try:
            await pret(); print("--- 1. mur"); d = await o.ev("window.__v.model.position.toArray()"); rapport(max(abs(a - b) for a, b in zip(d, D)) < 0.01, "region posee ou les points sont comptes", d); await vue((3, 9, 14), (0, 2, 0)); await o.pg.wait_for_function("window.__v.oarWallInfo().on", timeout=8000); A = await vois(AV, AP, SOL, LOIN)
            if os.environ.get("CAPTURE"): await o.pg.screenshot(path=os.environ["CAPTURE"] + "_mur.png")
            await o.ev(MUR, 30); B = await vois(AV, AP, SOL, LOIN)
            rapport(rouge(B[2], B[3]) > 60 and rouge(B[1], B[3]) > 30, "sans mur : lumiere au sol et faisceau", B); rapport(rouge(A[0], A[3]) > 30, "devant le mur : le faisceau", A); rapport(abs(rouge(A[1], A[3])) < 8 and abs(rouge(A[2], A[3])) < 4, "derriere le mur : ni faisceau ni lumiere", A)
            await o.ev(MUR, -30); C = await vois(AP, SOL, LOIN); rapport(rouge(C[1], C[2]) < 4, "mur remis : plus rien derriere", C)
            m = await o.ev("window.__v.oarWallInfo().ms"); await o.pg.wait_for_timeout(1300); rapport(await o.ev("window.__v.oarWallInfo().ms") == m, "rien ne change : rien n'est redessine")
            rapport(await o.ev("!document.getElementById('optOarWalls').closest('label').hidden && !document.getElementById('oarFx').hidden"), "la case « Murs... » se montre avec des projecteurs seuls"); await case(); C = await vois(SOL, LOIN); rapport(rouge(C[0], C[1]) > 60, "case decochee : la lumiere traverse, comme avant", C); await case(); C = await vois(SOL, LOIN); rapport(rouge(C[0], C[1]) < 4, "recochee : elle s'arrete", C)
            HAL = (-6, 5.6, 0.6); await vue((3, 0.55, 0), (-6, 5, 0)); h1 = (await vois(HAL))[0]; await o.ev(MUR, 30); h2 = (await vois(HAL))[0]; await o.ev(MUR, -30); rapport(h1[0] - h1[1] < 8 and h2[0] - h2[1] > 40, "halo : arrete par le mur, vu sans lui (1.17.32)", (h1, h2)); await o.pg.wait_for_timeout(1300)
            print("--- 2. face"); await o.ev("window.__v.setLightBodies(true)"); R = await o.ev("(() => { const v = window.__v; let f = null, b = null; v.scene.traverse(q => { if (q.name === 'faisceau' && q.visible) f = q; if (q.userData.face) b = q; }); return [f.position.distanceTo(b.userData.face.getWorldPosition(f.position.clone())), b.geometry.parameters.radiusBottom, f.position.x]; })()")
            r = R[0] * __import__("math").tan(__import__("math").radians(12)); rapport(R[2] < -6.5 and abs(r - R[1]) < 0.03, "la pointe du cone est derriere : a la face, le faisceau a la largeur du projecteur", (r, R[1]))
            FACE = "(() => { let b = null; window.__v.scene.traverse(q => { if (q.userData.face) b = q; }); return b.userData.face.material.color.getHexString(); })()"; await vue((-3.5, 3.2, 1), (-6, 5, 0)); f1 = (await vois((-6, 5, 0)))[0]
            if os.environ.get("CAPTURE"): await o.pg.screenshot(path=os.environ["CAPTURE"] + "_face.png")
            await o.ev("window.__v.lightCmd(['proj'], 'off', '')"); f0 = (await vois((-6, 5, 0)))[0]; rapport(f1[0] > 200 and f0[0] < 60, "face eclairee quand il est allume, sombre quand il est eteint", (f1, f0)); await o.ev("window.__v.lightCmd(['proj'], 'on', ''), window.__v.lightSetCmd(['proj'], { c: '#2040ff' }, '')"); f2 = (await vois((-6, 5, 0)))[0]; rapport(f2[2] > f2[0] + 40, "couleur du direct : la face aussi", f2); await o.ev("window.__v.lightSetCmd(['proj'], null, '')")
            print("--- 3. fiche"); await o.ev("(() => { const v = window.__v; if (!v.walking) v.walkStart({ pos: [-9, 14, 12], yaw: 0 }); v.zonesMode = true; })()"); await o.pg.wait_for_timeout(700); await o.ev("window.__v.zonesSel('proj')"); await o.pg.wait_for_timeout(500); await bouton("set"); rapport(await champ("beam", "0") is True, "champ « Faisceau visible »"); z = await o.ev("window.__v.getZones().find(z => z.id === 'proj')"); await o.pg.wait_for_timeout(1500); q = await o.ev("[window.__v.beamInfo().length, window.__v.spotInfo().lit]"); rapport((z.get("beam"), z.get("lbm")) in ((0, None), (None, 0)) and q == [0, 1], "0 : plus de faisceau, la lumiere reste", (q, z))
            await champ("beam", "1"); await o.pg.wait_for_timeout(600); z = await o.ev("window.__v.getZones().find(z => z.id === 'proj')"); rapport("beam" not in z and "lbm" not in z and await o.ev("window.__v.beamInfo().length") == 1, "1 : comme avant, rien dans le fichier", z); await o.ev("window.__v.zonesSel('')"); await o.pg.wait_for_timeout(400)
            print("--- 4. fenetre Lumieres"); await bouton("lum"); T = await o.ev("document.getElementById('zdForm').innerText"); rapport("Lumières de la région" in T and not re.search(r"page\.zed|undefined", T), "fenetre ouverte", T[:120])
            if os.environ.get("CAPTURE"): await o.pg.screenshot(path=os.environ["CAPTURE"] + "_fenetre.png")
            k = (await o.ev("window.__v.beamInfo()"))[0]["k"]; await champ("ambient", "60"); await champ("beams", "150"); await champ("spots", "12"); k2 = (await o.ev("window.__v.beamInfo()"))[0]["k"]; rapport([await cfg(n) for n in ("ambient", "beams", "spotMax")] == [0.6, 1.5, 12] and k2 != k and "lumières" in await o.ev("document.getElementById('zdTodo').textContent"), "base, faisceaux, nombre : tout de suite, pour soi", (k, k2))
            await bouton("merundo", "#zdForm"); rapport([await cfg(n) for n in ("ambient", "beams", "spotMax", "night")] == [0.2, 1, 8, True], "Annuler : comme dans le fichier", [await cfg(n) for n in ("ambient", "beams", "spotMax", "night")])
            await champ("night", False); rapport(await cfg("night") is False, "nuit retiree : on le voit"); await champ("night", True); await champ("beams", "50"); await champ("spots", "12"); await bouton("mer"); T = await o.ev("document.getElementById('zdForm').innerText"); rapport("Lumières" not in T.split("\n")[0], "bouton Mer : la fenetre change", T[:60]); await bouton("lum"); rapport(await o.ev("document.querySelector('#zdForm [data-k=beams]').value") == "50", "retour : reglages gardes")
            await o.ev(DOSSIER, ["reg", {"reg.zones.json": json.dumps(ZONES), "reg.config.json": CT}]); await bouton("save"); await fini("Réglages de la région enregistrés"); J = json.loads(bytes((await o.ev(LISTE, "reg"))["reg.config.json"]).decode()); rapport(J == dict(c, beams=0.5, maxSpots=12), "NOM.config.json : beams et maxSpots, rien d'autre", {n: v for n, v in J.items() if c.get(n) != v}); fc.write_text(json.dumps(J), encoding="utf-8")
            await bouton("merclose", "#zdForm"); rapport([await cfg(n) for n in ("beams", "spotMax", "night")] == [0.5, 12, True] and await o.ev("document.getElementById('visBeams').value") == "50", "fenetre fermee : curseur de Reglages a jour", [await cfg(n) for n in ("beams", "spotMax", "night")])
            await o.pg.reload(); await pret(); rapport([await cfg(n) for n in ("beams", "spotMax")] == [0.5, 12], "apres F5 : les reglages de la region", [await cfg(n) for n in ("beams", "spotMax")])
            await o.ev("(() => { const v = window.__v; if (!v.walking) v.walkStart({ pos: [-9, 14, 12], yaw: 0 }); const e = document.getElementById('visBeams'); e.value = 120; e.dispatchEvent(new Event('input')); v.zonesMode = true; })()"); await o.pg.wait_for_timeout(600); await bouton("lum"); b = await cfg("beams"); await bouton("merclose", "#zdForm"); rapport(b == 0.5 and await cfg("beams") == 1.2, "createur qui regle la sienne : la fenetre montre celle de la region, puis la sienne revient", (b, await cfg("beams")))
            rapport(not o.errs, "aucune erreur de page", o.errs)
        finally:
            await br.close(); sv.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
    sys.exit(1 if h37.bad else 0)
