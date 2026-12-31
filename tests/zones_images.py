#!/usr/bin/env python3
"""Tests 1.17.18 : mode « Zones » : images du PC posees dans la region (createur).

 1. une image glissee : le mode s'ouvre, le tableau se plaque sur le mur sous la souris, l'image se voit ; Enregistrer la copie dans medias et ecrit la zone ; apres F5, elle y est ;
 2. nom deja pris par une autre image, sur le site ou seulement dans le dossier : numero, rien n'est ecrase ; la meme image : reprise sans copie ; nom nettoye ; mauvais dossier : rien n'est copie ;
 3. plusieurs images : diaporama (ordre des nombres), duree, diaporama.json ; dossier deja pris ;
 4. tres grande image : reduite, gardee, abandonnee ; transparence gardee ; fichier qui n'est pas une image ;
 5. fiche : choisir un fichier ; annuler ; image d'une zone supprimee : pas copiee ;
 6. sans ecriture dans un dossier : zip des images ; visiteur ordinaire et vue d'ensemble : rien n'est pose.
 Non teste : Windows, Edge, vrai glisser depuis l'Explorateur. Lancer : python tests/zones_images.py (apres python build.py)"""
import asyncio, functools, http.server, json, math, os, struct, sys, threading, zipfile, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()


def mur_glb(p):   # le sol de h37 et un mur a z = -8, face vers +z
    sol_glb(p, 20.0); b = p.read_bytes(); n = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + n]); reste = b[20 + n:]; g["nodes"].append({"mesh": 0, "name": "mur", "translation": [0, 0, -8], "rotation": [math.sqrt(0.5), 0, 0, math.sqrt(0.5)]}); g["scenes"][0]["nodes"] = [0, 1]
    j = json.dumps(g).encode(); j += b" " * (-len(j) % 4); p.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(reste)) + struct.pack("<I4s", len(j), b"JSON") + j + reste)


def png(w, h, c=b"\xc8\x14\x14"):
    m = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    return b"\x89PNG\r\n\x1a\n" + m(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + m(b"IDAT", zlib.compress(b"".join(b"\0" + c * w for _ in range(h)))) + m(b"IEND", b"")


I = "window.__v.zonesInfo()"
Z = "(id => window.__v.getZones().find(z => z.id === id))"
DOSSIER = """(async ([nom, F]) => { const d = await (await navigator.storage.getDirectory()).getDirectoryHandle(nom, { create: true }); for (const [n, t] of Object.entries(F)) { let e = d; const P = n.split('/'), f = P.pop(); for (const p of P) e = await e.getDirectoryHandle(p, { create: true });
  const w = await (await e.getFileHandle(f, { create: true })).createWritable(); await w.write(Array.isArray(t) ? new Uint8Array(t) : t); await w.close(); } window.showDirectoryPicker = async () => d; })"""
LISTE = """(async nom => { const o = {}, va = async (d, p) => { for await (const [n, h] of d.entries()) if (h.kind === 'directory') await va(h, p + n + '/'); else o[p + n] = Array.from(new Uint8Array(await (await h.getFile()).arrayBuffer())); }; await va(await (await navigator.storage.getDirectory()).getDirectoryHandle(nom), ''); return o; })"""
# L : [nom, type, octets ou [largeur, hauteur, transparent]] ; glisse au point x, y
GLISSE = """(async ([L, x, y]) => { const t = new DataTransfer(); for (const [n, m, o] of L) { let b; if (o.length === 3 && typeof o[2] === 'boolean') { const c = document.createElement('canvas'); c.width = o[0]; c.height = o[1]; const g = c.getContext('2d');
  for (let i = 0; i < 400; i++) { g.fillStyle = 'hsl(' + i * 37 % 360 + ',80%,50%)'; g.fillRect(i * 71 % o[0], i * 131 % o[1], o[0] / 5, o[1] / 5); } if (!o[2]) { g.globalCompositeOperation = 'destination-over'; g.fillStyle = '#fff'; g.fillRect(0, 0, o[0], o[1]); } else g.clearRect(0, 0, 200, 200); b = await new Promise(r => c.toBlob(r, m)); } else b = new Uint8Array(o); t.items.add(new File([b], n, { type: m })); }
  const c = document.querySelector('canvas'), ev = k => { const e = new DragEvent(k, { bubbles: true, cancelable: true, dataTransfer: t, clientX: x, clientY: y }); c.dispatchEvent(e); return e.defaultPrevented; }; const a = ev('dragover'); return [a, ev('drop')]; })"""
TAILLE = "(async o => { const b = await createImageBitmap(new Blob([new Uint8Array(o)])); return [b.width, b.height]; })"


async def main():
    from playwright.async_api import async_playwright
    s = tmp / "zi"; s.mkdir(); mur_glb(s / "reg.glb"); (s / "medias").mkdir(); A, B, C = png(8, 4), png(8, 4, b"\x14\xc8\x14"), png(4, 8, b"\x14\x14\xc8"); (s / "medias" / "prise.png").write_bytes(B)
    html(s / "reg.glb", "--shared-shell", s / "index.html", "-o", s / "reg.html", "--no-sea")
    x = s / "index.html"; a = "const viewer = createViewer("; t0 = x.read_text(encoding="utf-8"); assert t0.count(a) == 1; x.write_text(t0.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")
    c = json.loads((s / "reg.config.json").read_text(encoding="utf-8")); (s / "invite.config.json").write_text(json.dumps(c)); (s / "invite.glb").write_bytes((s / "reg.glb").read_bytes()); (s / "invite.zones.json").write_text("[]"); (s / "reg.config.json").write_text(json.dumps(dict(c, Creator=True)))
    f = s / "reg.zones.json"; f.write_text("[]", encoding="utf-8")
    sv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(s))); threading.Thread(target=sv.serve_forever, daemon=True).start(); base = f"http://127.0.0.1:{sv.server_address[1]}/index.html?region="
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        async def ouvre(nom, marche=True):
            o = Onglet(br); await o.ouvrir(base + nom, viewer=False); await o.pg.wait_for_function("window.__v && window.__v.model", timeout=40000)
            if marche:
                await o.ev("(() => { const v = window.__v; if (!v.walking) v.walkStart({ pos: [0, 15, 0], yaw: 0 }); v.teleportTo([0, 15, 0], 0); for (const i of ['pad', 'dock', 'opts']) { const e = document.getElementById(i); if (e) e.style.display = 'none'; } })()"); await o.pg.wait_for_function("window.__v.walking"); await o.pg.wait_for_timeout(700)
            return o
        fini = lambda v, mot: v.pg.wait_for_function("m => { const e = document.getElementById('toast'); return !e.hidden && e.textContent.includes(m); }", arg=mot, timeout=15000)
        vide = lambda v: v.ev("document.getElementById('toast').hidden = true")
        async def glisse(v, L, mot="posée", x=500, y=350):
            await vide(v); r = await v.ev(GLISSE, [[[n, m, list(o)] for n, m, o in L], x, y]); await fini(v, mot); return r
        async def image(v): i = (await v.ev(I))["id"]; return await v.ev(Z + "('" + i + "')")
        async def vue(v, i, n): await v.pg.wait_for_function("([i, n]) => window.__v.imageDiag().some(d => d.id === i && d.loaded === n)", arg=[i, n], timeout=8000); return True
        async def garde(v, mot="enregistrée"): await vide(v); await v.pg.click("#movePad [data-act=save]"); await fini(v, mot); return await v.ev("document.getElementById('toast').textContent")
        async def lache(v): await v.ev("window.__v.zonesSel('')"); await v.pg.wait_for_timeout(350)
        zs = lambda F: {z["id"]: z for z in json.loads(bytes(F["reg.zones.json"]).decode())}
        try:
            print("--- 1. une image"); v = await ouvre("reg"); mz = await v.ev("(() => { let z = 0; window.__v.scene.traverse(o => { if (o.name === 'mur') { o.updateWorldMatrix(true, false); z = o.matrixWorld.elements[14]; } }); return z; })()"); L = await v.ev("document.querySelector('canvas').getBoundingClientRect().width")
            r = await glisse(v, [("Vue 1.png", "image/png", A)], x=L * 0.7); z = await image(v); rapport(r == [True, True] and await v.ev("window.__v.zonesMode") and z["target"] == "Vue 1.png" and abs(z["z"] - mz - 0.02) < 0.01 and z["x"] > 0.5, "glissee : mode ouvert, tableau sur le mur, sous la souris", z)
            rapport(await vue(v, z["id"], "medias/Vue 1.png") and not await v.ev("window.__v.zonesFiche().manque"), "elle se voit avant toute copie")
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_1.png")
            await v.ev(DOSSIER, ["ailleurs", {"x.txt": "x"}]); await garde(v, "Rien n'est enregistré"); rapport(list(await v.ev(LISTE, "ailleurs")) == ["x.txt"], "mauvais dossier : rien n'y est copie")
            await v.ev(DOSSIER, ["reg", {"reg.zones.json": "[]", "medias/dossier.png": list(B), "medias/diaporama_1/diaporama.json": "[\"autre.png\"]"}]); await garde(v); await fini(v, "ne montre pas encore"); t = await v.ev("document.getElementById('toast').textContent"); F = await v.ev(LISTE, "reg"); rapport(bytes(F["medias/Vue 1.png"]) == A and zs(F)[z["id"]]["image"] == "Vue 1.png" and "medias/Vue 1.png" in t and "ne montre pas encore" in t, "Enregistrer : copiee dans medias, zone ecrite, dit", t)
            print("--- 2. noms"); await lache(v); await glisse(v, [("prise.png", "image/png", A)]); z1 = await image(v); await lache(v); await glisse(v, [("prise.png", "image/png", B)]); z2 = await image(v); await lache(v); await glisse(v, [("dossier.png", "image/png", A)]); z3 = await image(v); await lache(v); await glisse(v, [("50% d'été #2?.png", "image/png", C)]); z4 = await image(v)
            rapport(z1["target"] == "prise_2.png" and z2["target"] == "prise.png", "nom pris sur le site : numero ; la meme image : son nom", (z1, z2)); rapport(z4["target"] == "50_ d'été _2_.png" and await vue(v, z4["id"], "medias/" + z4["target"]), "nom nettoye", z4["target"])
            await garde(v); F = await v.ev(LISTE, "reg"); J = zs(F); rapport(bytes(F["medias/dossier.png"]) == B and bytes(F["medias/dossier_2.png"]) == A and J[z3["id"]]["image"] == "dossier_2.png" and bytes(F["medias/prise_2.png"]) == A, "nom pris dans le dossier seulement : rien d'ecrase, la zone suit", sorted(F)); rapport((await v.ev(I))["modif"] == 0, "plus rien a enregistrer")
            print("--- 3. plusieurs images"); await lache(v); await glisse(v, [("p10.png", "image/png", A), ("p2.png", "image/png", B), ("notes.txt", "text/plain", b"abc"), ("p1.png", "image/png", C)], "diaporama"); z = await image(v); t = await v.ev("document.getElementById('toast').textContent"); rapport(z["folder"] == "diaporama_1" and not z["target"] and "notes.txt" in t and "3 images" in t, "diaporama ; le fichier texte est refuse et nomme", (z, t))
            await v.pg.wait_for_function("i => window.__v.imageDiag().some(d => d.id === i && /^p(1|2|10)\\.png$/.test(d.loaded))", arg=z["id"], timeout=8000); await v.pg.click("#movePad [data-act=set]"); await v.ev("(() => { const e = document.querySelector('#zdForm [data-k=every]'); e.value = '5'; e.dispatchEvent(new Event('change')); })()"); await v.pg.wait_for_timeout(300)
            await garde(v); F = await v.ev(LISTE, "reg"); J = zs(F)[z["id"]]; rapport(J["imageFolder"] == "diaporama_2" and J["every"] == 5 and json.loads(bytes(F["medias/diaporama_2/diaporama.json"]).decode()) == {"tracks": ["p1.png", "p2.png", "p10.png"]} and bytes(F["medias/diaporama_1/diaporama.json"]) == b'["autre.png"]' and "medias/diaporama_1/p1.png" not in F, "dossier deja pris : un autre ; ordre des nombres ; duree", J)
            print("--- 4. grandes images"); await lache(v); g = ("grande.png", "image/png", (3000, 1500, False)); await vide(v); await v.ev(GLISSE, [[[g[0], g[1], list(g[2])]], 500, 350]); await v.pg.wait_for_selector("#zdAsk"); t = await v.ev("document.getElementById('zdAsk').textContent"); n0 = (await v.ev(I))["n"]
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + "_2.png")
            await v.pg.click("#zdAsk [data-act=imgcancel]"); await v.pg.wait_for_timeout(400); rapport("2048" in t and (await v.ev(I))["n"] == n0, "la page demande ; Annuler : rien", t)
            async def grande(nom, transp, choix): await vide(v); await v.ev(GLISSE, [[[nom, "image/png", [3000, 1500, transp]]], 500, 350]); await v.pg.click("#zdAsk [data-act=img" + choix + "]"); await fini(v, "posée"); q = await image(v); await lache(v); return q["target"]
            N = [await grande("un.png", False, "small"), await grande("deux.png", True, "small"), await grande("trois.png", False, "keep")]; await garde(v); F = await v.ev(LISTE, "reg"); T = [await v.ev(TAILLE, F["medias/" + n]) for n in N]
            rapport(N == ["un.jpg", "deux.webp", "trois.png"] and T == [[2048, 1024], [2048, 1024], [3000, 1500]], "reduite en JPEG ; transparente en WebP ; gardee telle quelle", (N, T)); n0 = (await v.ev(I))["n"]; await glisse(v, [("abime.png", "image/png", b"rien")], "Pas une image"); rapport((await v.ev(I))["n"] == n0, "fichier abime : refuse")
            print("--- 5. fiche"); (tmp / "neuve.png").write_bytes(C)
            async def choisit(sel, fs):
                await vide(v)
                async with v.pg.expect_file_chooser() as fc: await v.pg.click(sel)
                await (await fc.value).set_files(fs); await fini(v, "posée")
            i = z["id"]; await v.ev("i => window.__v.zonesSel(i)", i); await v.pg.wait_for_timeout(350)
            if not await v.ev("!!document.getElementById('zdForm')"): await v.pg.click("#movePad [data-act=set]")
            await choisit("#zdForm [data-act=imgpick]", [str(tmp / "neuve.png")]); q = await v.ev(Z + "('" + i + "')"); rapport(q["target"] == "neuve.png" and not q.get("folder") and "every" not in q and await vue(v, i, "medias/neuve.png") and await v.ev("document.querySelector('#zdForm [data-k=image]').value") == "neuve.png", "Choisir un fichier : remplace le diaporama", q)
            await v.pg.click("#movePad [data-act=reset]"); await v.pg.wait_for_timeout(300); q = await v.ev(Z + "('" + i + "')"); rapport(q["folder"] == "diaporama_2" and (await v.ev(I))["modif"] == 0 and await v.ev("window.__v.mediasListe().length") == 0, "Annuler : le diaporama revient, rien a copier", q)
            await lache(v); await choisit("#movePad [data-act=imgs]", [str(tmp / "neuve.png")]); await v.ev("window.__v.zonesSuppr()"); await lache(v); await glisse(v, [("autre.png", "image/png", A)]); await garde(v); F = await v.ev(LISTE, "reg"); rapport("medias/autre.png" in F and "medias/neuve.png" not in F and not any(q.get("image") == "neuve.png" for q in zs(F).values()), "bouton du pave ; image d'une zone supprimee : pas copiee")
            print("--- 6. ailleurs"); await v.ev("delete window.showDirectoryPicker; Object.defineProperty(window, 'showDirectoryPicker', { value: undefined, configurable: true })"); await lache(v); await glisse(v, [("zip.png", "image/png", C)]); D = []; v.pg.on("download", lambda d: D.append(d)); await vide(v); await v.pg.click("#movePad [data-act=save]"); await fini(v, "medias.zip")
            for _ in range(50):
                if len(D) >= 2: break
                await v.pg.wait_for_timeout(100)
            D = {d.suggested_filename: d for d in D}; q = tmp / "m.zip"; await D["reg.medias.zip"].save_as(q); rapport(set(D) == {"reg.zones.json", "reg.medias.zip"} and zipfile.ZipFile(q).namelist() == ["medias/zip.png"] and zipfile.ZipFile(q).read("medias/zip.png") == C, "sans acces au dossier : le fichier des zones et un zip des images", list(D))
            for n, o in F.items(): h = s / n; h.parent.mkdir(parents=True, exist_ok=True); h.write_bytes(bytes(o))
            w = await ouvre("reg"); J = zs(F); await w.pg.wait_for_function("n => window.__v.imageDiag().filter(d => d.loaded).length === n", arg=len(J), timeout=15000); rapport(True, "apres F5 : toutes les images se voient, du site", len(J)); rapport(not [e for e in v.errs + w.errs if "404" not in e], "aucune erreur", (v.errs, w.errs)); await v.pg.close(); await w.pg.close()
            w = await ouvre("invite"); await w.ev(GLISSE, [[["v.png", "image/png", list(A)]], 500, 350]); await w.pg.wait_for_timeout(500); rapport((await w.ev(I))["n"] == 0, "visiteur ordinaire : rien n'est pose"); await w.pg.close()
            w = await ouvre("reg", False)
            if await w.ev("window.__v.walking"): await w.ev("window.__v.walkStop()"); await w.pg.wait_for_timeout(400)
            n0 = (await w.ev(I))["n"]; r = await glisse(w, [("v.png", "image/png", A)], "promenade"); rapport(r[1] and (await w.ev(I))["n"] == n0, "vue d'ensemble : dit de passer en promenade")
        finally:
            await br.close(); sv.shutdown()


asyncio.run(main())
print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)")
sys.exit(1 if h37.bad else 0)
