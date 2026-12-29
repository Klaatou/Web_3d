#!/usr/bin/env python3
"""Tests 1.16.85 : avatars proposes, danses et orbe dans la page autonome (un seul .html, ouvert depuis le disque).

 1. glb2html.py : contenu du script « avf », --no-avatars, --no-walk, coquille sans ce script, glb2html.py copie seul ;
 2. page ouverte en file://, sans serveur de presence, simple visiteur : avatars proposes, choix garde, orbe posee, danse, orbe retiree, aucune requete ;
 3. page allegee : formes simples, pas d'orbe ; page avec serveur de presence : un simple visiteur ne pose pas d'orbe ;
 4. viewer : case cochee (meme contenu que glb2html.py), case decochee, commande fabriquee.
Non teste : Windows, Edge, telephone.   Lancer : python tests/avatars_autonome.py (apres python build.py)"""
import asyncio, base64, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
from asseoir import Page, region

NOMS = ["avatars.json", "dances.json", "fox.glb", "fox.png", "man.glb", "man.png", "orbe.glb", "woman.glb", "woman.png"]
VUS = "[...document.querySelectorAll('#visAvRow button[id^=visAvR_] span')].map(s => s.textContent)"
# la boule, pas le pied : le pave de fleches est devant
OU = """n => { const v = window.__v, o = v.scene.getObjectByName(n), q = o.getWorldPosition(v.camera.position.clone()), p = (q.y += 1.2, q).project(v.camera), r = document.querySelector('#view').getBoundingClientRect(); return [r.left + (p.x + 1) / 2 * r.width, r.top + (1 - p.y) / 2 * r.height]; }"""


def lire(page):
    m = re.findall(r'<script type="application/json" id="avf">(.*?)</script>', page.read_text(encoding="utf-8"), re.S)
    return json.loads(m[0]) if len(m) == 1 else None


def espion(page):
    t = page.read_text(encoding="utf-8"); a = "const viewer = createViewer("
    assert t.count(a) == 1
    page.write_text(t.replace(a, "const viewer = window.__v = createViewer("), encoding="utf-8")


def test_generateur():
    print("--- 1. glb2html.py"); region(tmp / "reg.glb"); (tmp / "favicon.ico").write_bytes((DIST / "favicon.ico").read_bytes())
    html(tmp / "reg.glb", "-o", tmp / "seule.html", "--no-sea"); j = lire(tmp / "seule.html")
    rapport(j is not None and sorted(j) == NOMS and all(base64.b64decode(j[n].split(",", 1)[1]) == (DIST / "avatars" / n).read_bytes() for n in NOMS), "les neuf fichiers du dossier avatars, octet pour octet", j and list(j))
    html(tmp / "reg.glb", "-o", tmp / "legere.html", "--no-sea", "--no-avatars"); d = (tmp / "seule.html").stat().st_size - (tmp / "legere.html").stat().st_size
    rapport(lire(tmp / "legere.html") == {} and 2.4e6 < d < 3e6, "--no-avatars : rien, page plus legere", d)
    html(tmp / "reg.glb", "-o", tmp / "fixe.html", "--no-walk"); rapport(lire(tmp / "fixe.html") == {}, "--no-walk : rien, ils ne serviraient pas")
    html(tmp / "reg.glb", "--shared-shell", tmp / "site" / "index.html", "-o", tmp / "site" / "reg.html"); rapport(lire(tmp / "site" / "index.html") is None, "coquille : pas de script « avf » (elle lit le dossier avatars)")
    s = tmp / "seul"; s.mkdir(); shutil.copy(DIST / "glb2html.py", s); r = subprocess.run([sys.executable, str(s / "glb2html.py"), str(tmp / "reg.glb"), "-o", str(s / "p.html"), *map(str, vend)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    rapport(r.returncode == 0 and lire(s / "p.html") == j, "glb2html.py copie seul, sans dossier avatars : pareil", r.stderr[-300:])


async def ouvre(br, page):
    espion(page); v = Page(); v.req = []
    ctx = await br.new_context(locale=LOC, viewport={"width": 1100, "height": 750}); ctx.on("request", lambda q: v.req.append(q.url) if not q.url.startswith(("data:", "blob:")) else None)
    v.o = o = Onglet(br); await o.ouvrir(page.as_uri(), init=None, ctx=ctx, viewer=False); v.pg, v.ev = o.pg, o.ev; await entre(v); return v


async def entre(v):
    await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v", timeout=60000)
    await v.ev("window.__v.walking || window.__v.toggleWalk()"); await v.pg.wait_for_function("window.__v.walking && window.__v.scene.getObjectByName('Chaise')", timeout=30000); await v.pg.wait_for_timeout(1500)


async def essai(br, page, nom):
    v = await ouvre(br, page); T = lambda x: nom + " : " + x
    await v.pg.wait_for_function("document.getElementById('visAvR_man')", timeout=10000); n = await v.ev(VUS); rapport(n == ["femme", "homme", "renard"], T("trois avatars proposes"), n)
    rapport(await v.ev("Promise.all([...document.querySelectorAll('#visAvRow button[id^=visAvR_] img')].map(i => fetch(i.src).then(r => r.blob()).then(createImageBitmap).then(b => b.width > 20))).then(l => l.length === 3 && l.every(Boolean))"), T("leurs vignettes"))
    await v.ev("document.getElementById('visAvR_man').click()"); await v.pg.wait_for_function("window.__v.monAvatar && window.__v.monAvatar.fichier.id === 'man'", timeout=20000); rapport(True, T("l'homme est en place"))
    await v.pg.reload(); await entre(v); await v.pg.wait_for_function("window.__v.monAvatar && window.__v.monAvatar.fichier.id === 'man'", timeout=30000); rapport(True, T("garde apres rechargement"))
    b = await v.ev("[document.getElementById('orbeBtn').hidden, window.__v.isCreator]"); rapport(b == [False, False], T("simple visiteur, seul : bouton de l'orbe"), b)
    await v.ev("document.getElementById('orbeBtn').click()"); await v.pg.wait_for_function("window.__v.danceInfo().objs.length === 1 && window.__v.scene.getObjectByName('boule')", timeout=20000); rapport(True, T("orbe posee")); await v.pg.keyboard.press("u"); await v.pg.wait_for_timeout(600)   # elle est en main apres la pose
    await v.ev("(() => { const p = window.__v.scene.getObjectByName('boule').getWorldPosition(window.__v.camera.position.clone()); window.__v.teleportTo([p.x, p.y, p.z + 2], 0); })()"); await v.pg.wait_for_timeout(1200)
    x = await v.ev(OU, "boule"); await v.pg.mouse.click(x[0], x[1])
    try:
        await v.pg.wait_for_function("window.__v.danceInfo().moi", timeout=10000)
    except Exception:
        pass
    n = await v.ev("window.__v.danses().then(l => l.length)"); i = await v.ev("window.__v.danceInfo()"); rapport(i["moi"] and n == 10, T("un clic : il danse ; dix danses"), (i, n))
    if os.environ.get("CAPTURE_PAGE"):
        await v.ev("window.__v.setView('tps')"); await v.pg.wait_for_timeout(1500); await v.pg.screenshot(path=os.environ["CAPTURE_PAGE"])
    await v.ev("document.getElementById('orbeBtn').click()"); await v.pg.wait_for_function("window.__v.danceInfo().objs.length === 0 && !window.__v.danceInfo().moi", timeout=10000); rapport(True, T("second clic : orbe retiree, danse arretee"))
    rapport(set(v.req) == {page.as_uri()} and not v.o.errs, T("aucune requete, aucune erreur"), (v.req, v.o.errs)); await v.pg.context.close()


async def main():
    from playwright.async_api import async_playwright
    test_generateur()
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw); pres = None
        try:
            print("--- 2. page ouverte depuis le disque"); shutil.copy(tmp / "seule.html", tmp / "essai.html"); await essai(br, tmp / "essai.html", "glb2html.py")
            print("--- 3. page allegee, puis serveur de presence"); v = await ouvre(br, tmp / "legere.html"); b = await v.ev("[document.querySelectorAll('#visAvRow button[id^=visAvR_]').length, document.getElementById('orbeBtn').hidden]")
            rapport(b == [0, True] and set(v.req) == {(tmp / "legere.html").as_uri()} and not v.o.errs, "--no-avatars : formes simples, pas d'orbe, aucune requete, aucune erreur", (b, v.req, v.o.errs)); await v.pg.context.close()
            pres, port = lancer_presence("--max-per-ip", "50"); html(tmp / "reg.glb", "-o", tmp / "enligne.html", "--no-sea", "--presence-url", f"ws://127.0.0.1:{port}", "--room", "auto1"); v = await ouvre(br, tmp / "enligne.html")
            b = await v.ev("[window.__v.getPresence().state, document.getElementById('orbeBtn').hidden, document.querySelectorAll('#visAvRow button[id^=visAvR_]').length]"); rapport(b == ["online", True, 3], "avec un serveur de presence : avatars oui, orbe reservee au createur et au DJ", b); await v.pg.context.close()
            print("--- 4. viewer"); o = await Onglet(br).ouvrir((DIST / "glb-viewer.html").as_uri(), init=None, viewer=False); pg = o.pg
            await pg.set_input_files("#fGlb", str(tmp / "reg.glb")); await pg.wait_for_function("!document.getElementById('bHtml').disabled", timeout=60000)
            async def exporte(nom):
                async with pg.expect_download() as dl:
                    await pg.click("#bHtml")
                await (await dl.value).save_as(tmp / nom); return lire(tmp / nom)
            rapport(await exporte("viewer.html") == lire(tmp / "seule.html"), "case cochee d'office : meme contenu que glb2html.py")
            if os.environ.get("CAPTURE"):
                await pg.locator("#expAv").scroll_into_view_if_needed(); await pg.screenshot(path=os.environ["CAPTURE"])
            CMD = "(() => { document.getElementById('bCmd').click(); return document.getElementById('cmdOut').value; })()"; c1 = await o.ev(CMD); await pg.click("#expAv"); c2 = await o.ev(CMD); await o.ev("document.getElementById('cmdShort').checked = true"); c3 = await o.ev(CMD); await o.ev("document.getElementById('cmdShared').checked = true"); c4 = await o.ev(CMD)
            rapport(["--no-avatars" in c for c in (c1, c2, c3, c4)] == [False, True, True, False], "commande : --no-avatars seulement si la case est decochee, page autonome", (c1, c2, c3, c4))
            rapport(await exporte("vlegere.html") == {}, "case decochee : page allegee"); rapport(not o.errs, "viewer : aucune erreur", o.errs); await pg.close()
            await essai(br, tmp / "viewer.html", "page du viewer")
        finally:
            await br.close()
            if pres:
                pres.kill()
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
