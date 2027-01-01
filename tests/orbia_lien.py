#!/usr/bin/env python3
"""Tests 1.17.24 : Orbia donne le lien d'une region, les adresses du chat se cliquent, la carte des mondes s'ouvre partout (vrai presence_server.py, vrai assistant, fausse IA, Chromium).

1. carte : regions nommees dans un texte, ligne « LIEN: » de l'IA, secours quand elle l'oublie, region inconnue, adresse collee au message ;
2. conversation : « donne moi le lien pour y aller » apres une reponse qui nomme une region : l'IA recoit cette region, le visiteur recoit l'adresse, le journal la garde ;
3. page : adresse cliquable dans le chat, l'historique et en prive ; region du site dans cet onglet, avec le pseudo ; autre adresse dans un nouvel onglet ; rien d'autre ne devient un lien ;
4. Ctrl + M dans une region sans mapUrl : ouvre la carte si regions.json est a cote de la coquille, sinon rien.
Non teste : une vraie IA, Windows, Edge.   Lancer : python tests/orbia_lien.py (apres python build.py)"""
import asyncio, functools, http.server, importlib.util, json, os, shutil, sys, threading, time, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as R
from asseoir import Page, Handler

CLE = "cle-de-test-orbia"
d = tmp / "hal"; d.mkdir()
for n in ("orbia.py", "assistant_server.py"):
    shutil.copy(DIST / n, d / n)
sys.path.insert(0, str(d))
spec = importlib.util.spec_from_file_location("orbia_mod", d / "orbia.py"); O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O); A = O.A
O.RELEVE, O.ARRIVEE, O.PRESENTE, O.ECART, O.PAUSE, O.ENTRE_SALUTS = 0.5, 1.0, 0.8, 0.75, 1.0, 4.0
O.dire = lambda t: None
RECU, REPONSE = [], [""]


class Ia(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        RECU.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))["messages"]); b = json.dumps({"choices": [{"message": {"content": REPONSE[0]}}]}).encode("utf-8")
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


def sert(h):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_address[1]


def seul():
    print("--- 1. carte")
    c = A.Carte("https://ADRESSE/", {"regions": [{"name": n, "url": "index.html?region=" + n} for n in ("We Are Borg", "Castle", "Autumn Castle", "\u00cele Bleue")]}, {})
    noms = lambda ix: [c.regions[i]["nom"] for i in ix]
    rapport(noms(c.citees("Il y a We Are Borg, et Autumn Castle : un castle.")) == ["We Are Borg", "Autumn Castle"] and noms(c.citees("we are borg", False)) == ["We Are Borg"] and c.citees("Castles") == [], "regions nommees : nom entier, majuscules, pas un nom dans un autre")
    s = types.SimpleNamespace(carte=c)
    L = lambda t, q="x", dites=(): (lambda r: (r[0], [x["url"] for x in r[1]]))(A.Assistant.liens_dits(s, t, q, "", dites, {"region": "Castle"}))
    borg = "https://ADRESSE/index.html?region=We%20Are%20Borg#spawn=default"
    rapport(L("Le voici.\nLIEN: We Are Borg") == L("Le voici. LINK: \u00ab we are borg \u00bb") == ("Le voici.", [borg]), "ligne LIEN: de l'IA : retiree, l'adresse vient de la carte")
    rapport(L("Je ne sais pas.", "ouais donne moi le lien pour y aller", [0])[1] == [borg] and L("We Are Borg est belle.", "quelle est son adresse ?")[1] == [borg], "ligne oubliee par l'IA : le programme donne quand meme le lien")
    rapport(L("Il vole.", "comment voler ?", [0])[1] == [] and L("Discord : https://discord.gg/x", "le lien du discord", [0])[1] == [], "pas de lien quand on n'en demande pas, ou pour autre chose")
    rapport(L("LIEN: Nulle Part") == ("Nulle Part", []) and L("Ouvrez-la.\nLIEN: carte des mondes")[1] == ["https://ADRESSE/carte.html"] and "%C3%8Ele%20Bleue" in L("LIEN: \u00cele Bleue")[1][0], "region inconnue : rien d'invente ; carte des mondes ; accents et espaces codes")
    u = {"title": "We Are Borg", "url": borg}
    rapport(O.avec_liens(["Le voici."], [u]) == ["Le voici. " + borg] and O.avec_liens(["a" * 480], [u]) == ["a" * 480, borg] and O.avec_liens(["a"], [{"title": "", "url": "javascript:x"}]) == ["a"] and O.avec_liens(["a"], None) == ["a"], "adresse en fin de message, ou dans un autre, jamais coupee")


async def main():
    seul()
    import websockets
    from playwright.async_api import async_playwright
    site = tmp / "site"; site.mkdir(); ps = sert(functools.partial(Handler, directory=str(site))); u = f"http://127.0.0.1:{ps}"; pia = sert(Ia)
    pres, port = lancer_presence("--max-per-ip", "50", "--chat-burst", "50", "--guide-key", CLE); w = f"ws://127.0.0.1:{port}"; vid = "const viewer = createViewer("
    for n in ("Ile", "Borg"):
        s = site / n; s.mkdir(); R.region(s / (n + ".glb")); html(s / (n + ".glb"), "--shared-shell", site / "index.html", "-o", s / (n + ".html"), "--presence-url", w, "--room", n.lower(), "--no-sea")
    f = site / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(vid, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    (site / "regions.json").write_text(json.dumps({"regions": [{"name": "\u00cele de la Paix", "url": "index.html?region=Ile/Ile", "room": "ile", "presence": w}, {"name": "We Are Borg", "url": "index.html?region=Borg/Borg", "room": "borg", "presence": w}]}), encoding="utf-8")
    (site / "categories.json").write_text(json.dumps({"regions": {"Borg": {"by": "Ada Nord", "cat": ["Sci-Fi"], "desc": {"fr": "Un vaisseau de Star Trek."}}}}), encoding="utf-8")
    c = d / "assistant.json"; c.write_text(json.dumps({"origins": ["https://site.example"], "map": u, "services": [{"name": "F", "url": f"http://127.0.0.1:{pia}/v1", "model": "m"}], "perVisitorPerDay": 50, "log": "j.jsonl", "guide": {"key": CLE, "regions": ["*"], "presence": w}}), encoding="utf-8")
    pa = port_libre(); ass = subprocess.Popen([sys.executable, str(d / "assistant_server.py"), "--docs", str(ROOT / "docs"), "--port", str(pa)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); g = O.Guide(str(c), f"http://127.0.0.1:{pa}")
    for _ in range(80):
        if g.assistant.la() if getattr(g, "assistant", None) else O.Assistant(f"http://127.0.0.1:{pa}", CLE).la(): break
        await asyncio.sleep(0.25)
    try:
        print("--- 2. conversation"); threading.Thread(target=g.tourner, daemon=True).start()
        a = await websockets.connect(w); await a.send(json.dumps({"t": "hello", "room": "ile", "name": "Ada", "uid": "a" * 20})); moi = json.loads(await a.recv())["id"]; await a.send(json.dumps({"t": "pos", "p": [0, 0, 0], "yaw": 0}))
        async def lire(fait, t=20):
            fin = time.time() + t
            while time.time() < fin:
                try: m = json.loads(await asyncio.wait_for(a.recv(), max(0.01, fin - time.time())))
                except Exception: return None
                if fait(m): return m
        await lire(lambda m: m["t"] == "chat" and "Hello" in m["text"])
        async def dis(t):
            await asyncio.sleep(1); await a.send(json.dumps({"t": "chat", "text": t})); m = await lire(lambda m: m["t"] == "chat" and m["id"] != moi); return m and m["text"]
        adr = u + "/index.html?region=Borg/Borg#spawn=default"
        REPONSE[0] = "Quelle id\u00e9e ! Une r\u00e9gion existe : We Are Borg.\nSOURCES: 0"
        r = await dis("Orbia, tu devrais creer un holodeck comme dans star trek !"); rapport(r and "http" not in r, "d'abord : elle nomme la region, sans lien", r)
        REPONSE[0] = "La voici, We Are Borg :\nLIEN: We Are Borg\nSOURCES: 0"
        r = await dis("Orbia, ouais donne moi le lien pour y aller"); q = RECU[-1][1]["content"]
        rapport(r == "La voici, We Are Borg : " + adr, "« donne moi le lien » : la vraie adresse", r)
        rapport("R\u00c9GIONS DITES" in q and "We Are Borg | cr\u00e9ateur : Ada Nord" in q.split("R\u00c9GIONS DITES")[1], "l'IA sait de quelle region on parle", q[-700:])
        REPONSE[0] = "Ada Nord.\nSOURCES: 0"; r = await dis("Orbia, qui l'a faite ?"); rapport(r == "Ada Nord." and "We Are Borg | " in RECU[-1][1]["content"], "« qui l'a faite ? » : elle le sait aussi", r)
        REPONSE[0] = "Je ne connais pas l'adresse exacte.\nSOURCES: 0"; r = await dis("Orbia, mais donne moi le lien !"); rapport(r and r.endswith(adr), "deux questions plus loin, et l'IA qui s'entete : le lien quand meme", r)
        j = [json.loads(x) for x in (d / "j.jsonl").read_text(encoding="utf-8").splitlines()]; rapport([x.get("links") for x in j] == [None, [adr], None, [adr]], "le journal garde les adresses donnees", j)

        print("--- 3. page")
        async with async_playwright() as p:
            kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
            try:
                v = await Page().ouvrir(br, u + "/index.html?region=Ile/Ile", False); await v.pg.wait_for_function("window.__v.getPresence().state === 'online'", timeout=30000)
                LI = "[...document.querySelectorAll('#chatLog a')].map(a => [a.textContent, a.target, !!a.onclick])"
                await v.pg.wait_for_function("[...document.querySelectorAll('#chatLog a')].length >= 2", timeout=15000); rapport((await v.ev(LI))[0] == [adr, "", True], "historique : les adresses d'Orbia sont des liens", await v.ev(LI))
                await a.send(json.dumps({"t": "chat", "text": "voir https://exemple.org/a?b=1. et <b>javascript:alert(1)</b> " + adr + "&name=Ada"})); await v.pg.wait_for_function("document.getElementById('chatLog').textContent.includes('exemple.org')", timeout=10000)
                n = await v.ev(LI); rapport(n[-2] == ["https://exemple.org/a?b=1", "_blank", False] and n[-1][1:] == ["", True] and await v.ev("!document.querySelector('#chatLog b b')"), "lien d'un visiteur : nouvel onglet ; le reste du texte ne devient rien", n)
                await v.ev("window.open = () => null"); pid = await v.ev("window.__v.getPresence().peers.find(p => p.name === 'Ada').id")
                await a.send(json.dumps({"t": "dm", "to": await v.ev("window.__v.getPresence().id || window.__v.voiceInfo().me"), "text": "viens : " + adr}))
                try: await v.pg.wait_for_function("[...document.querySelectorAll('.mpBody a')].length === 1", timeout=8000); ok = True
                except Exception: ok = False
                rapport(ok, "message prive : lien aussi")
                await v.ev("localStorage.setItem('glb2html_name', 'Kla')"); await v.ev("(() => { const L = document.querySelectorAll('#chatLog a'); L[L.length - 1].click(); })()"); await v.pg.wait_for_url("**region=Borg/Borg**", timeout=15000); h = v.pg.url
                rapport("#spawn=default&name=" in h and h.count("name=") == 1 and "name=Ada" not in h, "clic : la region s'ouvre ici, avec le pseudo du visiteur, pas celui de l'adresse", h)
                rapport(len(v.pg.context.pages) == 1, "dans le meme onglet")

                print("--- 4. carte des mondes")
                await v.pg.wait_for_function("document.getElementById('msg') === null && window.__v && !document.getElementById('mapBtn').hidden", timeout=60000)
                rapport(json.loads((site / "Borg" / "Borg.config.json").read_text(encoding="utf-8")).get("mapUrl", "") == "", "la region n'a pas de mapUrl")
                await v.pg.keyboard.press("Control+m"); await v.pg.wait_for_timeout(1200); rapport(await v.ev("!document.getElementById('mapOverlay').hidden && document.querySelectorAll('.mapTile').length") == 2, "Ctrl + M ouvre la carte")
                rapport("Ctrl+M" in await v.ev("document.getElementById('helpBody').textContent") or "carte des mondes" in await v.ev("document.getElementById('helpBody').textContent"), "l'aide en parle")
                faux = [x for x in v.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, "aucune erreur de page", faux[:3]); await v.pg.context.close()
                (site / "regions.json").unlink(); v = await Page().ouvrir(br, u + "/index.html?region=Ile/Ile", False); await v.pg.wait_for_timeout(1500); await v.pg.keyboard.press("Control+m")
                rapport(await v.ev("document.getElementById('mapOverlay').hidden && document.getElementById('mapBtn').hidden") and "carte des mondes" not in await v.ev("document.getElementById('helpBody').textContent"), "sans regions.json : ni carte, ni bouton, ni ligne dans l'aide")
            finally:
                await br.close()
    finally:
        pres.kill(); ass.kill()
    print("\nR\u00c9SULTAT :", "tout est pass\u00e9" if not h37.bad else f"{h37.bad} \u00e9chec(s)"); sys.stdout.flush(); os._exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
