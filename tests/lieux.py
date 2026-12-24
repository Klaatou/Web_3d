#!/usr/bin/env python3
"""Tests 1.15.295 : lieux visites (« Revenir », fenetre « Lieux », fichier du PC).

Deux sites (deux ports : deux memoires de navigateur separees). Verifie : le double-clic, « Aller a » et le portail notent l'endroit quitte ; Retour arriere remonte saut par saut, dans
la region, vers une autre region du site et vers un autre site (l'endroit quitte passe dans l'adresse, qui est nettoyee) ; fenetre Lieux : liste, recherche, garder et nommer, effacer,
tout effacer sauf les gardes, retour en un clic, conservation apres rechargement ; copie enregistree puis recuperee ; fichier du PC : cree, tenu a jour, repris apres rechargement,
commun a deux sites (fusion), un fichier qui n'est pas une liste de lieux n'est pas modifie ; adresses et donnees non valables refusees ; aucune erreur de page.
Le choix du fichier par la fenetre de Windows ne peut pas etre teste ici : il est remplace par un vrai fichier du navigateur (meme interface). Lancer : python tests/lieux.py (apres build)
"""
import asyncio, json, os, sys
from urllib.parse import quote
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *

PICK = """(() => { const f = async n => { const d = await navigator.storage.getDirectory(); return d.getFileHandle(n, { create: true }); };
  window.showSaveFilePicker = () => f('lieux_web3d.json'); window.showOpenFilePicker = async () => [await f(window.__nom || 'lieux_web3d.json')];
  if (window.FileSystemHandle && !FileSystemHandle.prototype.requestPermission) { FileSystemHandle.prototype.requestPermission = async () => 'granted'; FileSystemHandle.prototype.queryPermission = async () => 'granted'; } })()"""
LIRE = "async n => { const d = await navigator.storage.getDirectory(); return (await (await d.getFileHandle(n || 'lieux_web3d.json')).getFile()).text(); }"
ECRIRE = "async ([n, t]) => { const d = await navigator.storage.getDirectory(), h = await d.getFileHandle(n, { create: true }), w = await h.createWritable(); await w.write(t); await w.close(); }"
POS = "() => window.__viewer.getWalk().pos.map(v => Math.round(v * 10) / 10)"
LISTE = "() => [...document.querySelectorAll('#lxList .lxL')].map(e => e.querySelector('.lxGo') ? e.querySelector('.lxGo b').textContent : '?')"


async def main():
    from playwright.async_api import async_playwright
    s1, s2 = tmp / "s1", tmp / "s2"
    s1.mkdir(); s2.mkdir()
    p1, port1 = serveur(s1); p2, port2 = serveur(s2)
    b1, b2 = f"http://127.0.0.1:{port1}/", f"http://127.0.0.1:{port2}/"
    Z = {"A": [("versB", b1 + "index.html?region=B"), ("versC", b2 + "index.html?region=C")], "B": [], "C": []}
    for d, n in ((s1, "A"), (s1, "B"), (s2, "C")):
        sol_glb(d / (n + ".glb"))
        zs = [{"id": "default", "type": "spawn", "x": 0, "y": 15, "z": 0, "yaw": 0.0}] + [{"id": i, "type": "portal", "label": i, "target": u, "x": 5, "y": 15, "z": 5 if i == "versB" else 9, "radius": 1, "trigger": "click"} for i, u in Z[n]]
        (tmp / "z.json").write_text(json.dumps(zs), encoding="utf-8")
        html(d / (n + ".glb"), "-o", d / (n + ".html"), "--shared-shell", "--zones", tmp / "z.json", "--no-sea", "--target", "0,0,0", "--title", "Region " + n)
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        ctx = await br.new_context(locale="fr-FR", viewport={"width": 1100, "height": 750}, accept_downloads=True)
        await ctx.add_init_script(PICK)
        pg = await ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "404" not in m.text else None)
        ev = pg.evaluate

        async def pret(region):
            await pg.wait_for_function("r => location.search.includes('region=' + r) && document.getElementById('msg') === null && window.__viewer && window.__viewer.walking", arg=region, timeout=60000)
            await pg.wait_for_timeout(700)

        async def touche(k):
            await pg.keyboard.press(k); await pg.wait_for_timeout(500)
        try:
            print("--- 1. dans la region")
            await pg.goto(b1 + "index.html?region=A#pos=0,15,0,0"); await pret("A")
            rapport(await ev("document.getElementById('backBtn').hidden") and not await ev("document.getElementById('placesBtn').hidden"), "au depart : pas de bouton Revenir, bouton Lieux visible")
            await pg.mouse.dblclick(760, 520); await pg.wait_for_timeout(500); a = await ev(POS)
            rapport(abs(a[0]) + abs(a[2]) > 1, "double-clic : saut", a)
            await ev("window.__viewer.goTo([8, 15, -8], 1)"); await pg.wait_for_timeout(400)
            rapport(await ev(POS) == [8, 15, -8] and not await ev("document.getElementById('backBtn').hidden"), "Aller a : saut, bouton Revenir visible")
            await touche("Backspace"); r1 = await ev(POS); await touche("Backspace"); r2 = await ev(POS)
            rapport(r1 == a and r2 == [0, 15, 0], "Retour arriere : remonte les deux sauts, dans l'ordre", (r1, r2))
            rapport(await ev("document.getElementById('backBtn').hidden"), "plus rien a remonter : bouton cache")
            print("--- 2. autre region du site, puis autre site, par les portails")
            await ev("window.__viewer.goTo([5, 15, 5], 0)"); await pg.wait_for_timeout(300)
            await touche("KeyE"); await pret("B")
            rapport("from=" not in await ev("location.hash"), "portail : arrivee dans B, l'adresse ne garde pas l'endroit quitte", await ev("location.hash"))
            await touche("Backspace"); await pret("A")
            rapport(await ev(POS) == [5, 15, 5], "Retour arriere : de B vers A, au bon endroit", await ev(POS))
            await ev("window.__viewer.goTo([5, 15, 9], 0)"); await pg.wait_for_timeout(400); await touche("KeyE"); await pret("C")
            rapport(not await ev("document.getElementById('backBtn').hidden"), "autre site : le bouton Revenir est la")
            await ev("document.getElementById('placesBtn').click()")
            txt = await ev("document.querySelector('#lxList').textContent"); rapport("Region A" in txt and f"127.0.0.1:{port1}" in txt, "autre site : la fenetre Lieux montre l'endroit quitte et son site", txt)
            await ev("document.getElementById('backBtn').click()"); await pret("A")
            rapport(await ev(POS) == [5, 15, 9], "Revenir : de l'autre site vers A, au bon endroit", await ev(POS))
            print("--- 3. fenetre Lieux")
            await ev("window.__viewer.goTo([-9, 15, 9], 0)"); await pg.wait_for_timeout(300)
            await ev("document.getElementById('placesBtn').click()"); n = len(await ev(LISTE)); rapport(n >= 4, "la liste a les endroits quittes", await ev(LISTE))
            if os.environ.get("LIEUX_PNG"):
                await pg.screenshot(path=os.environ["LIEUX_PNG"])
            await ev("document.getElementById('lxHere').click()"); await pg.keyboard.type("Mon banc"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(200)
            rapport((await ev(LISTE))[0] == "Mon banc" and await ev("document.querySelector('.lxL button').textContent") == "★", "Garder ici : nom et etoile", await ev(LISTE))
            rapport(await ev(POS) == [-9, 15, 9], "taper un nom ne deplace pas l'avatar", await ev(POS))
            await pg.fill("#lxFind", "banc"); rapport(await ev(LISTE) == ["Mon banc"], "recherche", await ev(LISTE)); await pg.fill("#lxFind", "")
            await ev("document.getElementById('lxKept').click()"); rapport(await ev(LISTE) == ["Mon banc"], "seulement les lieux gardes", await ev(LISTE)); await ev("document.getElementById('lxKept').click()")
            m = len(await ev(LISTE)); await ev("[...document.querySelectorAll('.lxL')].at(-1).lastElementChild.click()"); rapport(len(await ev(LISTE)) == m - 1, "effacer un lieu")
            await ev("window.__viewer.goTo([0, 15, 0], 0)"); await pg.wait_for_timeout(300)
            await ev("[...document.querySelectorAll('.lxGo')].find(b => b.textContent.includes('Mon banc')).click()"); await pg.wait_for_timeout(400)
            rapport(await ev(POS) == [-9, 15, 9], "un clic ramene au lieu", await ev(POS))
            await pg.reload(); await pret("A"); await ev("document.getElementById('placesBtn').click()"); rapport("Mon banc" in await ev(LISTE), "liste gardee apres rechargement")
            print("--- 4. copie et fichier du PC")
            async with pg.expect_download() as d:
                await ev("document.getElementById('lxSave').click()")
            f = tmp / "copie.json"; await (await d.value).save_as(f); n = len(json.loads(f.read_text(encoding="utf-8"))["l"]); rapport(n >= 3, "copie enregistree", n)
            await ev("document.getElementById('lxClear').click()"); q = len(await ev(LISTE)); await ev("document.getElementById('lxClear').click()"); rapport(q > 1 and await ev(LISTE) == ["Mon banc"], "Tout effacer : demande confirmation, garde les etoiles", (q, await ev(LISTE)))
            await ev("document.getElementById('lxNew').click()"); await pg.wait_for_timeout(800); j = json.loads(await ev(LIRE, "")); rapport([x.get("s") for x in j["l"]] == ["Mon banc"] and "lieux_web3d.json" in await ev("document.getElementById('lxFileRow').textContent"), "nouveau fichier : ecrit", j)
            await ev("window.__viewer.goTo([3, 15, 3], 0)"); await pg.wait_for_timeout(2500); k = len(json.loads(await ev(LIRE, ""))["l"]); rapport(k == 2, "un saut : le fichier est mis a jour tout seul", k)
            await pg.reload(); await pret("A"); await pg.wait_for_timeout(500); await ev("window.__viewer.goTo([12, 15, -3], 0)"); await pg.wait_for_timeout(2500); t1 = await ev(LIRE, ""); rapport(len(json.loads(t1)["l"]) == 4, "apres rechargement, le fichier est repris sans rien demander", t1)
            await ctx.add_init_script("if (window.FileSystemHandle) { FileSystemHandle.prototype.queryPermission = async () => window.__ok || 'prompt'; FileSystemHandle.prototype.requestPermission = async () => 'granted'; }")
            await pg.reload(); await pret("A"); await pg.wait_for_timeout(400); b = await ev("document.getElementById('placesBtn').textContent"); await ev("document.getElementById('placesBtn').click()"); v = await ev("!!document.getElementById('lxAllow')"); await ev("document.getElementById('lxAllow').click()"); await pg.wait_for_timeout(700)
            rapport(b.endswith("(!)") and v and not (await ev("document.getElementById('placesBtn').textContent")).endswith("(!)"), "autorisation a redonner : signalee sur le bouton, rendue d'un clic", (b, v))
            await pg.goto(b2 + "index.html?region=C#pos=0,15,0,0"); await pret("C"); await ev(ECRIRE, ["lieux_web3d.json", t1]); await ev("document.getElementById('placesBtn').click()")
            await ev("document.getElementById('lxOpen').click()"); await pg.wait_for_timeout(900); l2 = await ev(LISTE)
            rapport("Mon banc" in l2 and len(l2) >= 4, "le meme fichier choisi sur l'autre site : historique commun", l2)
            t2 = json.loads(await ev(LIRE, "")); us = {x["u"].split("?")[0] for x in t2["l"]}; rapport(us == {b1 + "index.html"} or len(us) == 2, "le fichier garde les lieux du premier site", us)
            await ev("[...document.querySelectorAll('.lxGo')].find(b => b.textContent.includes('Mon banc')).click()"); await pret("A"); rapport(await ev(POS) == [-9, 15, 9], "un clic ramene sur l'autre site, au bon endroit", await ev(POS))
            await ev(ECRIRE, ["autre.json", '{"regions": [1]}']); await ev("document.getElementById('placesBtn').click(); document.getElementById('lxForget').click()"); await pg.wait_for_timeout(300); await ev("window.__nom = 'autre.json'; document.getElementById('lxOpen').click()"); await pg.wait_for_timeout(600)
            rapport(await ev(LIRE, "autre.json") == '{"regions": [1]}', "un fichier qui n'est pas une liste de lieux n'est pas modifie")
            avant = len(await ev(LISTE)); await pg.set_input_files("#lxFile", str(f)); await pg.wait_for_timeout(400); rapport(len(await ev(LISTE)) >= avant, "copie recuperee")
            print("--- 5. donnees non valables")
            for mauvais in ('{"u":"javascript:alert(1)","p":[0,0,0]}', "pas du json", '{"u":"http://x/","p":["a",0,0]}'):
                m = await ev("(JSON.parse(localStorage.getItem('web3d_lieux')) || { l: [] }).l.length"); await pg.goto("about:blank"); await pg.goto(b1 + "index.html?region=B#pos=0,15,0&from=" + quote(mauvais)); await pret("B")
                r = await ev("[(JSON.parse(localStorage.getItem('web3d_lieux')) || { l: [] }).l.some(x => /^javascript|^http:\\/\\/x/.test(x.u)), location.hash.includes('from')]"); rapport(r == [False, False], "refuse : " + mauvais[:32], r)
            rapport(not errs, "aucune erreur de page", errs[:4])
        finally:
            await br.close(); p1.terminate(); p2.terminate()


if __name__ == "__main__":
    asyncio.run(main())
    print("\nRESULTAT : " + ("tout est passe" if not resultat() else f"{resultat()} echec(s)"))
    sys.exit(1 if resultat() else 0)
