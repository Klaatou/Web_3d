#!/usr/bin/env python3
"""Tests 1.15.275 : portes, lumieres et particules d'un OAR dans la page autonome (un seul .html, ouvert depuis le disque).

 1. glb2html.py : contenu du script « oar », fichiers absents ou abimes, nom d'objet piege, chemin d'image refuse ; coquille sans ce script ;
 2. page ouverte en file:// (Chromium) : porte qui s'ouvre au clic, lumieres, particules et leur image, aucune requete ;
 3. viewer : dossier de la region ouvert, puis « Exporter HTML autonome » (meme contenu) et le .zip ; .glb seul : rien, et rien ne reste du dossier precedent.
Non teste : Windows, Edge, rendu a l'oeil. Lancer : python tests/page_autonome_oar.py (apres python build.py)
"""
import asyncio, base64, io, json, os, re, shutil, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from portes_oar import region, Visiteur
from particules_page import src, fic
from PIL import Image

IMG = "11111111-2222-3333-4444-555555555555.png"
PIEGE = "Lampe ___GLB_B64__ </script><!--<script> __GLB_B64__"
LUM = {"version": 1, "lights": [{"name": PIEGE, "position": [100, 12, -98], "color": [1, 0.5, 0.2], "intensity": 1, "radius": 8, "falloff": 1}]}


def lire(page):
    t = page.read_text(encoding="utf-8")
    m = re.findall(r'<script type="application/json" id="oar">(.*?)</script>', t, re.S)
    return json.loads(m[0]) if len(m) == 1 else None


def espion(page):
    t = page.read_text(encoding="utf-8"); a = "const viewer = createViewer("
    assert t.count(a) == 1
    page.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")


def prepare():
    d = tmp / "reg"; d.mkdir(); region(d / "reg.glb")
    (d / "reg.lights.json").write_text(json.dumps(LUM), encoding="utf-8")
    (d / "reg.particles.json").write_text(json.dumps(fic(src(position=[100, 12, -98], texture=IMG), src(texture="../secret.png"), src(texture="absente.png"))), encoding="utf-8")
    (d / "reg.particles").mkdir(); Image.new("RGBA", (8, 8), (255, 0, 0, 255)).save(d / "reg.particles" / IMG)
    (tmp / "favicon.ico").write_bytes((DIST / "favicon.ico").read_bytes())      # la page la demande a cote d elle, comme avant
    (d / "secret.png").write_bytes(b"secret")
    return d


def test_generateur(d):
    print("--- 1. glb2html.py")
    r = html(d / "reg.glb", "-o", tmp / "seule.html", "--no-sea"); j = lire(tmp / "seule.html")
    rapport(j is not None and len(j["doors"]["doors"]) == 3 and j["lights"] == LUM and len(j["particles"]["sources"]) == 3, "portes, lumieres et particules dans la page ; nom piege intact", j and list(j))
    rapport(list(j["textures"]) == [IMG] and base64.b64decode(j["textures"][IMG].split(",")[1]) == (d / "reg.particles" / IMG).read_bytes(), "image embarquee ; chemin vers un autre dossier et image absente ecartes", list(j.get("textures", {})))
    rapport("3 porte(s), 1 lumière(s), 3 source(s) de particules" in r.stdout, "message", r.stdout)
    n = tmp / "nu"; n.mkdir(); shutil.copy(d / "reg.glb", n / "reg.glb"); r = html(n / "reg.glb", "-o", n / "p.html")
    rapport(lire(n / "p.html") == {} and "[OAR]" not in r.stdout, "sans ces fichiers : rien de plus", r.stdout)
    (n / "reg.doors.json").write_text("{ abime", encoding="utf-8"); (n / "reg.lights.json").write_text("[]", encoding="utf-8"); r = html(n / "reg.glb", "-o", n / "p.html")
    rapport(lire(n / "p.html") == {} and "reg.doors.json" in r.stderr and "reg.lights.json" in r.stderr, "fichiers abimes : signales, page faite quand meme", r.stderr)
    html(d / "reg.glb", "--shared-shell", tmp / "site" / "index.html", "-o", tmp / "site" / "reg.html")
    rapport('id="oar"' not in (tmp / "site" / "index.html").read_text(encoding="utf-8").replace("getElementById('oar')", ""), "coquille : pas de script « oar » (elle lit toujours les fichiers a cote)")


async def essai_page(br, page, nom):
    espion(page); req = []
    v = Visiteur(); ctx = await br.new_context(locale=LOC, viewport={"width": 1100, "height": 750}); ctx.on("request", lambda q: req.append(q.url) if not q.url.startswith(("data:", "blob:")) else None)
    v.o = o = Onglet(br); await o.ouvrir(page.as_uri(), init="window.__CREATOR__ = true", ctx=ctx, viewer=False); v.pg, v.ev = o.pg, o.ev
    await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    await v.ev("window.__v.walking || window.__v.toggleWalk()")
    await v.pg.wait_for_function("window.__v.walking && window.__v.doorInfo().length === 3 && window.__v.doorInfo().every(d => d.n === 1)", timeout=30000)
    await v.devant("Door", 1.5); x = await v.xy(); await v.pg.mouse.click(x[0], x[1])
    rapport(await v.attendre("Door", True), nom + " : clic sur la porte, elle s'ouvre", await v.ev("window.__v.doorInfo()"))
    rapport(await v.ev("window.__v.oarLightCount()") == 1, nom + " : lumiere de l'OAR presente")
    await v.ev("window.__v.setCfg({ oarParticles: true })"); await v.pg.wait_for_timeout(1500)
    i = await v.ev("window.__v.psInfo()")
    rapport(len(i["src"]) == 3 and i["count"] > 0, nom + " : particules emises", i["count"])
    ok = await v.ev("(n => { let r = null; window.__v.scene.traverse(o => { const u = o.material && o.material.uniforms; if (u && u.map && u.map.value && u.map.value.image && u.map.value.image.naturalWidth === 8) r = u.map.value.image.src.slice(0, 15); }); return r; })()")
    rapport(ok == "data:image/png;", nom + " : image des particules lue dans la page", ok)
    rapport(req == [page.as_uri()] and not o.errs, nom + " : aucune requete, aucune erreur", (req, o.errs)); await ctx.close()


async def test_navigateur(d):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            print("--- 2. page ouverte depuis le disque"); await essai_page(br, tmp / "seule.html", "glb2html.py")
            print("--- 3. viewer")
            o = await Onglet(br).ouvrir((DIST / "glb-viewer.html").as_uri(), init=None, viewer=False); pg = o.pg
            await pg.set_input_files("#fDir", str(d)); await pg.wait_for_function("document.getElementById('stat').textContent.includes('3 porte(s), 1 ')", timeout=60000)
            async with pg.expect_download() as dl:
                await pg.click("#bHtml")
            await (await dl.value).save_as(tmp / "viewer.html"); a, b = lire(tmp / "viewer.html"), lire(tmp / "seule.html")
            rapport(a == b, "dossier ouvert, « Exporter HTML autonome » : meme contenu que glb2html.py", a and list(a))
            async with pg.expect_download() as dl:
                await pg.click("#bZip")
            await (await dl.value).save_as(tmp / "v.zip"); z = zipfile.ZipFile(tmp / "v.zip")
            rapport({"reg.doors.json", "reg.lights.json", "reg.particles.json", "reg.particles/" + IMG} <= set(z.namelist()) and z.testzip() is None, "le .zip contient les memes fichiers", z.namelist())
            await pg.set_input_files("#fGlb", str(tmp / "nu" / "reg.glb")); await pg.wait_for_function("!document.getElementById('stat').textContent.includes('porte(s)') && document.getElementById('stat').textContent.includes('meshes')", timeout=60000)
            async with pg.expect_download() as dl:
                await pg.click("#bHtml")
            await (await dl.value).save_as(tmp / "seul.html"); rapport(lire(tmp / "seul.html") == {}, ".glb seul : rien du dossier precedent")
            rapport(not o.errs, "viewer : aucune erreur", o.errs)
            await essai_page(br, tmp / "viewer.html", "page du viewer")
        finally:
            await br.close()


if __name__ == "__main__":
    d = prepare(); test_generateur(d); asyncio.run(test_navigateur(d))
    print("[ECHEC] %d" % h37.bad if h37.bad else "[OK] page_autonome_oar"); sys.exit(1 if h37.bad else 0)
