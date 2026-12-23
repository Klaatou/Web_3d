#!/usr/bin/env python3
"""Test 1.15.289 : bouton « Element » : plusieurs parties a la fois (vraie page, Chromium sans tete).

Meme region que element_partie.py, avec un foyer de six parties contre le mur de « Maison B ». En un seul GLB, avec --merge-static et en tuiles :
 - Maj + clic ajoute une partie, la retire ; « Ajouter une partie » fait pareil sans clavier ;
 - « Elargir » : de la buche a tout le foyer en trois fois, jamais le mur ni le toit ; contour des parties choisies ;
 - fantome, effacer, restaurer : tout le groupe ; exporter : un seul GLB, chaque partie a sa place ;
 - deplacer, tourner, agrandir, remettre a l'origine : le groupe reste assemble, le reste de la maison ne bouge pas ;
 - second visiteur et arrivant : meme scene ; tuile dechargee puis rechargee : meme scene ; export de la region ou de la tuile, rouvert.

Non teste : Windows, Edge, ecran tactile, vraie region.
Prerequis : comme element_partie.py. Lancer : python tests/element_groupe.py
"""
import asyncio, base64, os, pathlib, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import element_partie as E
from element_partie import rapport, bouton, bte, clic, lire, page, pres, pres_maisons, run, tmp, vend, DIST, BULLE, EXPORT

FOYER = [k + "@Maison B" for k in E.FOYER]
TOUT = E.NOMS + FOYER


async def ouvrir(*a):
    pg = await E.ouvrir(*a)   # les commandes de la page couvrent le bas de l'ecran, ou se trouvent les buches
    await pg.add_style_tag(content="#pad,#dock,#chat,#statusLine,#presence,#movePad{display:none!important}")
    return pg


async def scene(pg):
    return {n: await bte(pg, n) for n in TOUT}


def diff(a, b, e=.06):
    return {n: (a[n], b[n]) for n in TOUT if not ((a[n] is None and b[n] is None) or pres(a[n], b[n], e))}


async def maj(pg, p, touche=True):
    x, y = await pg.evaluate("p => window.__ecran(p)", p)
    if touche:
        await pg.keyboard.down("Shift")
    await pg.mouse.move(x, y); await pg.mouse.click(x, y)
    if touche:
        await pg.keyboard.up("Shift")
    await pg.wait_for_timeout(500)
    return await pg.evaluate(BULLE)


CONTOUR = "(() => { let n = 0; window.__v.scene.traverse(o => { if (o.name === 'selection') n = o.children[0].geometry.attributes.position.count / 24; }); return n; })()"


async def scenario(br, url, titre, errs, tuiles, second):
    T = lambda s: f"[{titre}] {s}"
    pg = await ouvrir(br, url, errs)
    if tuiles:
        await pres_maisons(pg)
    s0 = await scene(pg); rapport(all(s0.values()), T("toutes les parties sont la"), s0)
    await pg.evaluate("y => { window.__sol = y; }", s0["Maison B@Maison B"]["c"][1] - 1.5)
    autre = await ouvrir(br, url, errs) if second else None
    if autre and tuiles:
        await pres_maisons(autre)
    bu1, bu2, man = (s0[k + "@Maison B"]["c"] for k in ("Buche 1", "Buche 2", "Manteau"))
    bu1, bu2 = [bu1[0] - .26, *bu1[1:]], [bu2[0] + .26, *bu2[1:]]   # leurs bouts : l'une cache l'autre au milieu
    b = await clic(pg, bu1, 4)
    rapport("add" not in b["acts"] and "grow" not in b["acts"], T("sans Element : ni Ajouter, ni Elargir"), b)
    b = await bouton(pg, "fine"); rapport("Élément : Buche 1" in b["txt"] and "grow" in b["acts"] and await pg.evaluate(CONTOUR) == 1, T("une buche, son contour, les deux boutons"), b)
    b = await maj(pg, bu2); rapport("Élément : 2 parties" in b["txt"] and "drive" not in b["acts"] and await pg.evaluate(CONTOUR) == 2, T("Maj + clic : deux parties"), b)
    b = await maj(pg, bu2); rapport("Élément : Buche 1" in b["txt"], T("Maj + clic encore : retiree"), b)
    b = await bouton(pg, "add"); rapport("(on)" in b["txt"].split("Ajouter une partie")[1][:6], T("Ajouter une partie : active"), b)
    b = await maj(pg, man, False); rapport("2 parties" in b["txt"], T("clic simple : le manteau s'ajoute"), b)
    b = await maj(pg, man, False); await bouton(pg, "add")
    n = []
    for _ in range(4):
        b = await bouton(pg, "grow"); n.append(await pg.evaluate(CONTOUR))
    rapport(n == [2, 5, 6, 6] and "6 parties" in b["txt"] and "Taille : 2,0 ×" in b["txt"], T("Elargir : 2, 5 puis 6 parties, ni mur ni toit, taille du foyer"), (n, b))
    # exporter : un GLB, six parties a leur place relative
    await pg.evaluate("window.__v.setCfg({ exportCompress: false })")
    r = await pg.evaluate(EXPORT, "pickExport"); j = lire(base64.b64decode(r["b64"])) if r and r.get("b64") else {"nodes": []}
    c = sorted(tuple(round(v, 2) for v in q.get("translation", [0, 0, 0])) for q in j["nodes"] if "mesh" in q)
    att = sorted((round(p[0], 2), round(p[1] + 1.5, 2), round(p[2] - .65, 2)) for _, p in E.FOYER.values())
    rapport(len(c) == 6 and all(abs(x - y) < .02 for a, q in zip(c, att) for x, y in zip(a, q)), T("Exporter : un GLB de six parties, assemblees"), (c, att))
    b = await bouton(pg, "ghost"); g = [await clic(pg, s0[k]["c"], 4) for k in ("Manteau@Maison B", "Maison B@Maison B")]
    rapport("solide" in b["ghost"] and "6 parties" in g[0]["txt"], T("fantome : tout le groupe ; un clic sur l'une de ses parties redonne le groupe"), (b, g[0]))
    rapport("partie" in g[1]["txt"] and "6 parties" not in g[1]["txt"] and "Manteau" in g[1]["txt"] or "fantôme" in g[1]["ghost"], T("clic ailleurs : nouvelle selection"), g[1])

    async def choisir():
        await clic(pg, bu1, 4)
        for _ in range(3):
            q = await bouton(pg, "grow")
        return q
    b = await choisir(); rapport("6 parties" in b["txt"] and "solide" in b["ghost"], T("foyer choisi de nouveau, entierement fantome"), b)
    await bouton(pg, "ghost")
    b = await choisir(); b = await bouton(pg, "delete"); s = await scene(pg)
    rapport(all(s[k] is None for k in FOYER) and not diff({**s0, **{k: None for k in FOYER}}, s), T("Effacer : le foyer seul"), diff(s0, s))
    if autre:
        await autre.wait_for_timeout(1200); s = await scene(autre); rapport(all(s[k] is None for k in FOYER), T("second visiteur : foyer efface"), {k: s[k] for k in FOYER})
    b = await pg.evaluate(BULLE); rapport(b["acts"] == ["restore"], T("bulle : Restaurer"), b)
    await bouton(pg, "restore"); s = await scene(pg); rapport(not diff(s0, s), T("Restaurer : tout le groupe"), diff(s0, s))
    # deplacer, tourner d'un quart de tour, agrandir ; remettre a l'origine ; puis deplacer de nouveau
    await choisir(); await bouton(pg, "take"); rapport(await pg.evaluate("window.__v.carrying") == "6 parties", T("six parties en main"), await pg.evaluate("window.__v.carrying"))
    await pg.evaluate("() => { const v = window.__v; v.moveBy(1, 0, 3); v.movePivot(); for (let i = 0; i < 4; i++) v.moveSize(1); }"); await pg.wait_for_timeout(400)
    s = await scene(pg)
    cx, cz = s0["Atre@Maison B"]["c"][0], (s0["Atre@Maison B"]["c"][2] + .4 + s0["Manteau@Maison B"]["c"][2] - .3) / 2
    y0 = s0["Atre@Maison B"]["c"][1] - .1; vis = dict(s0)
    for k in FOYER:
        a, t = s0[k]["c"], s0[k]["t"]; dx, dz = a[0] - cx, a[2] - cz
        q = 1.1 ** 4; vis[k] = {"c": [cx + 1 + q * dz, y0 + q * (a[1] - y0), cz + 3 - q * dx], "t": [q * t[2], q * t[1], q * t[0]]}
    rapport(not diff(vis, s, .08), T("deplace, tourne, agrandi : le foyer reste assemble, la maison ne bouge pas"), diff(vis, s, .08))
    await pg.evaluate("window.__v.moveReset()"); await pg.wait_for_timeout(300); s = await scene(pg); rapport(not diff(s0, s), T("remettre a l'origine"), diff(s0, s))
    await pg.evaluate("() => { const v = window.__v; v.moveBy(1, 0, 3); v.movePivot(); for (let i = 0; i < 4; i++) v.moveSize(1); }"); await pg.wait_for_timeout(200)
    await pg.keyboard.press("KeyU"); await pg.wait_for_timeout(1500)
    rapport(await pg.evaluate("window.__v.carrying") is None, T("U : pose")); s = await scene(pg); rapport(not diff(vis, s, .08), T("pose : a sa place"), diff(vis, s, .08))
    if autre:
        await autre.wait_for_timeout(1000); s = await scene(autre); rapport(not diff(vis, s, .08), T("second visiteur : meme scene"), diff(vis, s, .08))
        tard = await ouvrir(br, url, errs)
        if tuiles:
            await pres_maisons(tard)
        await tard.wait_for_timeout(2500); s = await scene(tard); rapport(not diff(vis, s, .08), T("arrivant : meme scene"), diff(vis, s, .08)); await tard.close()
        # verrous rendus : l'autre peut prendre une partie du foyer
        await autre.evaluate("y => { window.__sol = y; }", s0["Maison B@Maison B"]["c"][1] - 1.5)
        await clic(autre, vis["Atre@Maison B"]["c"], 4); await bouton(autre, "fine"); q = await bouton(autre, "take")
        rapport(await autre.evaluate("window.__v.carrying") is not None, T("verrous rendus : l'autre visiteur prend une partie"), q)
        await autre.keyboard.press("KeyU"); await autre.wait_for_timeout(800); await autre.close()
    if tuiles:
        await pg.evaluate("window.__v.teleportTo([890, window.__sol, 0], 0)"); await pg.wait_for_timeout(2500); await pres_maisons(pg)
        s = await scene(pg); rapport(not diff(vis, s, .08), T("tuiles rechargees : meme scene"), diff(vis, s, .08))
    r = await pg.evaluate(EXPORT, "pickExportTile" if tuiles else "pickExportFull"); await pg.close()
    rapport(bool(r and r.get("b64")), T("export"), r and {k: v for k, v in r.items() if k != "b64"})
    return vis, base64.b64decode(r["b64"]) if r and r.get("b64") else None, r


async def rouvrir(br, url, titre, errs, vis):
    pg = await ouvrir(br, url, errs)
    if titre == "tuiles":
        await pres_maisons(pg)
    s = await scene(pg); d = [a - b for a, b in zip(s["Battant@Maison A"]["c"], vis["Battant@Maison A"]["c"])]
    for n in TOUT:
        if s[n]:
            s[n]["c"] = [a - b for a, b in zip(s[n]["c"], d)]
    rapport(not diff(vis, s, .08), f"[{titre}] fichier exporte rouvert : meme scene", diff(vis, s, .08)); await pg.close()


async def main():
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); glb = tmp / "Atoll.glb"; E.region(glb, True); pp, ph = E.port_libre(), E.port_libre()
    shutil.copy(DIST / "presence_server.py", tmp)
    srv = [subprocess.Popen([sys.executable, str(tmp / "presence_server.py"), "--host", "127.0.0.1", "--port", str(pp)], cwd=tmp, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL),
           subprocess.Popen([sys.executable, "-m", "http.server", str(ph), "--bind", "127.0.0.1"], cwd=site, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    ws = ["--presence", f"ws://127.0.0.1:{pp}"]; errs = []
    page(glb, site / "un.html", *ws, "--room", "un"); page(glb, site / "fusion.html", "--merge-static")
    run("glb2tiles.py", glb, "--force", "--budget-tri", "60", "--min", "64", "--nopause"); (site / "t").mkdir()
    run("glb2html.py", "-o", site / "t" / "Atoll.html", "--shared-shell", "--tiles", tmp / "Atoll.tiles.json", "--rotate", "0", "--tile-radius", "100", "--tile-margin", "30", "--no-sea", *ws, "--room", "tuiles", *vend)
    x = site / "t" / "index.html"; x.write_text(x.read_text(encoding="utf-8").replace("const viewer = createViewer(", "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    try:
        E.attendre_port(pp); E.attendre_port(ph); u = f"http://127.0.0.1:{ph}"
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            vis, out, _ = await scenario(br, u + "/un.html", "un GLB", errs, False, True)
            if out:
                (tmp / "refait.glb").write_bytes(out); page(tmp / "refait.glb", site / "refait.html"); await rouvrir(br, u + "/refait.html", "un GLB", errs, vis)
            await scenario(br, u + "/fusion.html", "fusion", errs, False, False)
            vis, out, r = await scenario(br, u + "/t/index.html?region=Atoll", "tuiles", errs, True, True)
            if out:
                import json
                (site / "t" / r["file"]).write_bytes(out); cf = site / "t" / "Atoll.config.json"; c = json.loads(cf.read_text(encoding="utf-8")); c["presenceUrl"] = ""; cf.write_text(json.dumps(c), encoding="utf-8")
                await rouvrir(br, u + "/t/index.html?region=Atoll", "tuiles", errs, vis)
            await br.close()
    finally:
        for s in srv:
            s.kill()
    rapport(not errs, "aucune erreur JavaScript", errs[:5])
    print("\nRÉSULTAT : " + ("tout est passé" if not E.echecs else f"ÉCHEC ({E.echecs})")); sys.exit(1 if E.echecs else 0)


if __name__ == "__main__":
    asyncio.run(main())
