#!/usr/bin/env python3
"""Carte des mondes, 1.15.276 : « Chargement… », promeneurs et régions occupées, recherche, catégories, lettres, bulle de description ; outil categories_carte.py.

Verifie dans Chromium, avec 30 regions et un serveur de presence simule (WebSocket repondu par le test) ; le tableau .xlsx est fabrique ici, sans bibliotheque.
Prerequis : python build.py ; pip install playwright. Variable facultative : CHROMIUM. Lancer : python tests/carte_categories.py
"""
import asyncio, json, os, shutil, subprocess, sys, zipfile
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import pathlib
OUTIL = pathlib.Path(__file__).resolve().parent.parent / "categories_carte.py"


def xlsx(chemin, lignes):
    def cel(i, j, v):
        return f'<c r="{chr(65 + j)}{i + 1}" t="inlineStr"><is><t>{escape(v)}</t></is></c>' if v else ""   # cellule vide : absente, comme dans Excel
    rows = "".join(f'<row r="{i + 1}">' + "".join(cel(i, j, v) for j, v in enumerate(l)) + "</row>" for i, l in enumerate(lignes))
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    with zipfile.ZipFile(chemin, "w") as z:
        z.writestr("xl/workbook.xml", f'<workbook {ns} xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="A" sheetId="1" r:id="rId1"/></sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="x" Target="worksheets/sheet1.xml"/></Relationships>')
        z.writestr("xl/worksheets/sheet1.xml", f"<worksheet {ns}><sheetData>{rows}</sheetData></worksheet>")


site = tmp / "site"; site.mkdir()
WS = "ws://127.0.0.1:9/"
NOMS = ["Zinnia", "Élan Vert", "Atoll", "2 Lunes"] + [f"Monde {i}" for i in range(26)]
DOS = ["Zinnia", "Elan_Vert", "Atoll", "2_Lunes"] + [f"Monde_{i}" for i in range(26)]
REGS = [{"id": d.lower(), "name": n, "url": f"index.html?region={d}/{d}", "x": 0, "y": 0, "spawn": "", "room": d, "thumb": "v.png" if d != "Atoll" else "", "presence": WS} for n, d in zip(NOMS, DOS)]
(site / "regions.json").write_text(json.dumps({"showUrl": False, "regions": REGS}), encoding="utf-8")
(site / "v.png").write_bytes(__import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="))
shutil.copy(DIST / "carte.html", site / "carte.html")
tab = tmp / "t.xlsx"
xlsx(tab, [["NOM", "Creator", "Labels_EN", "Note_source_FR", "Note_source_EN", "Confidence", "Ok ?"],
           ["Zinnia", "Klaatou", "Nature | Shop", "Un jardin <b>fleuri</b>", "A flower garden", "Sure", ""],
           ["Elan Vert", "", "Nature|Bidule", "Brouillon", "Draft", "To Check", ""],
           ["Atoll", "Klaatou", "Shop box", "Une île, vérifier boîtes", "An island", "", "Ok"],
           ["2_Lunes", "", "To Check", "Deux lunes", "Two moons", "Likely", "ok"],
           ["Monde_0_ancien_nom", "", "Urban", "", "", "", ""],
           ["Absente", "", "Urban", "", "", "", ""]])


def outil(*a):
    return subprocess.run([sys.executable, str(OUTIL), str(tab), str(site), *a], capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))


r = outil("--dry-run")
rapport(r.returncode == 0 and not (site / "categories.json").exists(), "outil --dry-run : n'ecrit rien", r.stdout + r.stderr)
r = outil()
J = json.loads((site / "categories.json").read_text(encoding="utf-8"))["regions"]
rapport(set(J) == {"zinnia", "elan_vert", "atoll", "2_lunes", "monde_0"} and "Absente" in r.stdout and "Monde_0_ancien_nom -> monde_0" in r.stdout, "outil : lignes rapprochees des dossiers, ligne sans region signalee", r.stdout + r.stderr)
rapport(J["zinnia"] == {"cat": ["Nature", "Shop"], "by": "Klaatou", "desc": {"fr": "Un jardin <b>fleuri</b>", "en": "A flower garden"}} and "desc" in J["2_lunes"], "outil : categories, createur, description validee par l'une ou l'autre colonne", J)
rapport("desc" not in J["elan_vert"] and "desc" not in J["atoll"] and "note de travail, non ecrites (1) : Atoll" in r.stdout and "pas encore validees, non ecrites (1) : Elan Vert" in r.stdout,
        "outil : ligne non validee ou note de travail : pas de description, et la region est nommee", r.stdout)
r = outil()
rapport("Rien a ecrire" in r.stdout and not list(site.glob("*.bak-*")), "outil, seconde fois : rien a ecrire", r.stdout)
http, hport = serveur(site)
URL = f"http://127.0.0.1:{hport}/carte.html"
VUS = "() => [...document.querySelectorAll('.tile b')].map(b => b.textContent)"
ETAT = {"rooms": {"Zinnia": 1, "Monde_20": 1}, "visitors": {"Zinnia": 3, "Monde_20": 1}}


async def main():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        kw = dict(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        if os.environ.get("CHROMIUM"):
            kw["executable_path"] = os.environ["CHROMIUM"]
        br = await p.chromium.launch(**kw)

        async def page(etat, lent=False, **c):
            pg = await (await br.new_context(locale="fr-FR", **{"viewport": {"width": 1200, "height": 700}, **c})).new_page()
            pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e))); pg.go = asyncio.Event()
            await pg.route_web_socket(lambda u: u.startswith("ws://127.0.0.1:9"), lambda ws: ws.on_message(lambda m: ws.send(json.dumps({"t": "rooms", **etat}))))
            if lent:
                async def attend(route):
                    await pg.go.wait(); await route.continue_()
                await pg.route("**/regions.json", attend)
            await pg.goto(URL)
            return pg

        pg = await page(ETAT, lent=True)
        await pg.wait_for_timeout(300)
        t = await pg.inner_text("#grid")
        rapport(t == "Chargement…", "avant regions.json : « Chargement… »", t)
        pg.go.set()
        await pg.wait_for_function("document.querySelectorAll('.tile').length === 30 && document.querySelectorAll('#cats button').length && document.querySelectorAll('#occl button').length")
        rapport(await pg.is_hidden('#cats') and await pg.is_hidden('#letters'), '1.15.301 : categories et lettres repliees au depart')
        h = await pg.evaluate("document.getElementById('grid').getBoundingClientRect().top")
        rapport(h < 165, '1.15.301 : les vignettes commencent a moins de 165 pixels du haut (fenetre de 1200)', h)
        await pg.click("#modes button:has-text('Catégories')"); await pg.click("#modes button:has-text('A-Z')")
        rapport(await pg.is_visible('#cats') and await pg.is_visible('#letters') and await pg.get_attribute("#modes [data-k=c]", 'aria-expanded') == 'true', '1.15.301 : un clic les deplie')
        t = await pg.evaluate("document.getElementById('totrow').innerText.replace(/\\s+/g, ' ')")
        rapport("4 visiteurs, dont 2 en promenade" in t and "dans 2 régions : Zinnia (3) Monde 20 (1)" in t, "ligne du total : regions occupees, la plus frequentee d'abord", t)
        rapport((await pg.evaluate(VUS)) == NOMS, "« Tout » : ordre de regions.json", "")
        c = await pg.evaluate("[...document.querySelectorAll('#cats button')].map(b => b.textContent)")
        rapport(c == ["Bidule 1", "Boutique 1", "Boutique (boîtes fermées) 1", "Nature 2", "Ville 1", "À classer 1"], "categories traduites, comptees, « A classer » en dernier, inconnue gardee", c)
        t = await pg.evaluate("[...document.querySelectorAll('#cats button')].filter(b => b.title).map(b => [b.textContent, b.title])")
        rapport(len(t) == 1 and t[0][0].startswith("Boutique (boîtes") and "exporter hors d'OpenSim" in t[0][1], "1.15.303 : la bulle explique la categorie des boites fermees, elle seule", t)
        # clic sur une region occupee
        await pg.click("#occl button:has-text('Monde 20')")
        s = await pg.evaluate("() => { const t = document.querySelector('.tile.ici'), b = t && t.getBoundingClientRect(); return t && [t.querySelector('b').textContent, b.top >= document.getElementById('bar').getBoundingClientRect().bottom, b.bottom <= innerHeight]; }")
        rapport(s == ["Monde 20", True, True], "clic sur une region occupee : vignette visible sous la barre, encadree", s)
        await pg.wait_for_timeout(2700)
        rapport(await pg.locator(".tile.ici").count() == 0, "l'encadre disparait", "")
        # categorie, puis region hors du filtre
        await pg.click("#cats button:has-text('Nature')")
        s = [await pg.evaluate(VUS), await pg.inner_text("#shown"), await pg.inner_text("#total")]
        rapport(s[0] == ["Zinnia", "Élan Vert"] and s[1] == "2 régions affichées" and "30 régions" in s[2] and "4 visiteurs" in s[2], "categorie : filtre, total inchange", s)
        await pg.click("#modes [data-k=c]")
        rapport(await pg.is_hidden("#cats") and "Catégorie : Nature" in await pg.inner_text("#modes [data-k=c]"), "1.15.301 : rangee repliee, le bouton dit la categorie choisie", await pg.inner_text("#modes"))
        await pg.click("#modes [data-k=c]")
        await pg.click("#occl button:has-text('Monde 20')")
        rapport(len(await pg.evaluate(VUS)) == 30 and await pg.locator(".tile.ici b").inner_text() == "Monde 20", "region occupee hors du filtre : filtre retire", "")
        await pg.click("#modes button:has-text('Occupées')")
        rapport((await pg.evaluate(VUS)) == ["Zinnia", "Monde 20"], "bouton Occupees", await pg.evaluate(VUS))
        await pg.click("#modes button:has-text('Tout')")
        res = {}
        for q in ("elan", "klaatou", "FLEURI jardin", "boites fermees", "zzz"):
            await pg.fill("#q", q); res[q] = await pg.evaluate(VUS)
        rapport(res == {"elan": ["Élan Vert"], "klaatou": ["Zinnia", "Atoll"], "FLEURI jardin": ["Zinnia"], "boites fermees": ["Atoll"], "zzz": []}, "recherche : nom sans accent, createur, description, categorie", res)
        rapport("Aucune région ne correspond" in await pg.inner_text("#grid"), "recherche sans resultat : message", "")
        await pg.click("#modes button:has-text('Tout')")
        rapport(await pg.input_value("#q") == "" and len(await pg.evaluate(VUS)) == 30, "« Tout » vide la recherche", "")
        await pg.reload(); await pg.wait_for_function("document.querySelectorAll('.tile').length === 30 && document.querySelectorAll('#cats button').length")
        rapport(await pg.is_visible('#letters'), '1.15.301 : rangees depliees retenues par le navigateur')
        l = await pg.evaluate("[...document.querySelectorAll('#letters button')].map(b => b.textContent)")
        await pg.click("#letters button:has-text('Z')")
        v = await pg.evaluate(VUS)
        rapport(l == ["#", "A", "E", "M", "Z"] and v[:4] == ["2 Lunes", "Atoll", "Élan Vert", "Monde 0"] and v[-1] == "Zinnia" and v.index("Monde 2") < v.index("Monde 10"), "lettres : ordre alphabetique", [l, v[:6]])
        # bulle
        await pg.click("#modes button:has-text('Tout')"); await pg.evaluate("scrollTo(0, 0)")
        await pg.hover(".tile:has-text('Zinnia')")
        z = await pg.evaluate("[...document.querySelectorAll('#zoom p')].map(p => p.textContent)")
        rapport(z == ["Zinnia", "par Klaatou", "Nature, Boutique", "Un jardin <b>fleuri</b>"] and await pg.is_visible("#zoom img"), "bulle : nom, createur, categories, description (en texte)", z)
        await pg.hover(".tile:has-text('Atoll')")
        rapport(await pg.is_visible("#zoom") and not await pg.is_visible("#zoom img") and not await pg.is_visible(".ib >> nth=0"), "bulle d'une region sans vignette ; pas de bouton « i » a la souris", "")
        await pg.hover(".tile:has-text('Monde 1') >> nth=0")
        rapport(await pg.locator("#zoom p").count() == 0 and await pg.is_visible("#zoom img"), "region sans fiche : vignette agrandie seule", "")
        rapport(not pg.errs, "aucune erreur JavaScript", pg.errs)
        # une seule region
        pg = await page({"rooms": {"Zinnia": 2}, "visitors": {"Zinnia": 2}})
        await pg.wait_for_selector("#occl button")
        t = await pg.evaluate("document.getElementById('totrow').innerText.replace(/\\s+/g, ' ')")
        rapport(t.endswith("2 promeneurs dans 1 région : Zinnia"), "une seule region occupee : son nom", t)
        # 1.15.302 : heure de la derniere arrivee dans la bulle du bouton
        etat = {"rooms": {"Zinnia": 1}, "visitors": {"Zinnia": 1}}
        pg = await page(etat); await pg.wait_for_selector("#occl button"); a = await pg.get_attribute("#occl button", "title")
        etat["rooms"]["Atoll"] = 1; etat["visitors"]["Atoll"] = 1
        await pg.wait_for_function("document.querySelectorAll('#occl button').length === 2", timeout=15000)
        b = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('#occl button')].map(b => [b.textContent, b.title]))")
        rapport(a.startswith("Déjà occupée") and b["Atoll (1)"].startswith("Dernière arrivée : ") and b["Zinnia (1)"] == a and b["Atoll (1)"][-3] == ":", "bulle des regions occupees : heure de la derniere arrivee, ou deja occupee au premier releve", [a, b])
        # beaucoup de regions occupees
        o = {f"Monde_{i}": 1 for i in range(8)}
        pg = await page({"rooms": o, "visitors": o})
        await pg.wait_for_selector("#occl button")
        a = await pg.locator("#occl button").count(), await pg.locator("#occl button >> nth=5").inner_text()
        await pg.click("#occl button >> nth=5")
        rapport(a == (6, "et 3 autres") and await pg.locator("#occl button").count() == 8, "plus de cinq regions occupees : « et 3 autres » deplie", a)
        # tactile
        pg = await page({"rooms": {}}, viewport={"width": 390, "height": 800}, has_touch=True, is_mobile=True)
        await pg.wait_for_selector(".ib")
        await pg.tap(".cell:has-text('Zinnia') .ib"); a = await pg.is_visible("#zoom")
        await pg.tap(".cell:has-text('Zinnia') .ib"); b = await pg.is_visible("#zoom")
        w = await pg.evaluate("document.documentElement.scrollWidth <= innerWidth")
        rapport(a and not b and w and not pg.errs, "tactile : « i » ouvre puis ferme la bulle, la page ne deborde pas", [a, b, w, pg.errs])
        # sans categories.json
        (site / "categories.json").rename(site / "c.off")
        pg = await page({"rooms": {}})
        await pg.wait_for_function("document.querySelectorAll('.tile').length === 30")
        rapport(await pg.is_hidden("#cats") and await pg.locator("#modes [data-k=c]").count() == 0 and await pg.is_visible("#modes [data-k=l]") and not pg.errs, "sans categories.json : pas de categories, le reste marche", pg.errs)
        (site / "categories.json").write_text('{"regions": {"zinnia": {"cat": "x", "by": 3, "desc": []}, "atoll": null}}')
        pg = await page({"rooms": {}})
        await pg.wait_for_function("document.querySelectorAll('.tile').length === 30"); await pg.hover(".tile:has-text('Zinnia')")
        rapport(not pg.errs, "categories.json aux champs faux : pas d'erreur", pg.errs)
        d = json.loads((site / "regions.json").read_text(encoding="utf-8")); d["regions"] = d["regions"][:3]
        (site / "regions.json").write_text(json.dumps(d), encoding="utf-8"); (site / "categories.json").unlink()
        pg = await page({"rooms": {}})
        await pg.wait_for_function("document.querySelectorAll('.tile').length === 3")
        rapport(await pg.is_hidden("#find") and await pg.is_hidden("#letters"), "petite carte sans categories : pas de barre de recherche", "")
        await br.close()

try:
    asyncio.run(main())
finally:
    http.kill()
sys.exit(1 if resultat() else 0)
