#!/usr/bin/env python3
"""Tests 1.16.98 : orbia.py, le guide IA dans les regions, avec le vrai presence_server.py, le vrai assistant_server.py, une fausse IA et un site local ; temps d'attente raccourcis.

 1. sans connexion : son nom, les ordres (laisse-moi, viens, merci), la coupe des messages longs ;
 2. assistant.json : cle, regions inconnues, plusieurs serveurs de presence sur la carte ; --check ;
 3. region : elle vient, se place, salue une fois sans encombrer l'historique, se tait, repond en public et en prive, transmet la region et la question d'avant, note pseudo et region (rien du texte prive),
    limite du jour, assistant arrete, « laisse-moi », noGuide, region retiree, region videe, deux orbia.py a la fois, relance quand le programme change ;
 4. page : elle s'approche et sa reponse s'affiche.
Non teste : une vraie IA, une vraie region, Windows.   Lancer : python tests/orbia.py (apres python build.py)"""
import asyncio, functools, http.server, importlib.util, json, math, os, shutil, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37
import asseoir as R
from asseoir import Page, Handler

CLE = "cle-de-test-orbia"
os.environ["WEB3D_LANG"] = "fr"
d = tmp / "hal"; d.mkdir()
for n in ("orbia.py", "assistant_server.py"):
    shutil.copy(DIST / n, d / n)
spec = importlib.util.spec_from_file_location("orbia_mod", d / "orbia.py"); O = importlib.util.module_from_spec(spec); sys.path.insert(0, str(d)); spec.loader.exec_module(O)
O.RELEVE, O.ARRIVEE, O.PRESENTE, O.ECART, O.PAUSE, O.ENTRE_SALUTS = 0.5, 1.0, 0.8, 0.75, 1.0, 4.0
dits = []; O.dire = lambda t: dits.append(t)
RECU, REPONSE, LENT = [], ["Bonne réponse.\nSOURCES: 0"], [0]


class Ia(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        RECU.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))["messages"]); time.sleep(LENT[0]); b = json.dumps({"choices": [{"message": {"content": REPONSE[0]}}]}).encode("utf-8")
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


def sert(h):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s, s.server_address[1]


async def main():
    import websockets
    from playwright.async_api import async_playwright
    print("--- 1. sans connexion")
    rapport([O.ordre(x)[0] for x in ("", "laisse-moi", "tu peux t'en aller", "Bonjour, laisse-moi tranquille stp", "va-t'en !", "oublie-moi", "forget me please", "leave me alone, please", "viens ici", "come here", "merci beaucoup", "tu es là ?", "are you there?", "salut")] == ["oui", "laisse", "laisse", "laisse", "laisse", "oublie", "oublie", "laisse", "viens", "viens", "merci", "oui", "oui", "oui"], "ordres compris")
    rapport([O.ordre(x) for x in ("Здраво, које области знаш?", "колико региона постоји у природи?", "πώς πετάω;", "飛び方は？", "كيف أطير؟")] == [("", "")] * 5 and [O.ordre(x)[0] for x in ("!", "♪")] == ["oui"] * 2, "autres alphabets : des questions, pas un simple appel")
    rapport([O.ordre(x)[0] for x in ("comment voler ?", "laisse-moi te demander comment voler", "bonjour, qui a créé cette région ?", "merci, et pour nager ?", "j'ai oublié la touche pour voler", "why is it so dark here")] == [""] * 6, "et les questions restent des questions")
    t = "Une phrase de taille moyenne, pour voir comment la coupe se fait. " * 20; m = O.decouper(t, "Ada : ", " (suite)")
    rapport(len(m) == 2 and all(len(x) <= 500 for x in m) and m[0].startswith("Ada : ") and m[0].endswith(".") and m[1].endswith("(suite)") and O.decouper("court") == ["court"] and max(map(len, O.decouper("x" * 1900, "", " (s)"))) <= 500 and len(O.SALUT.format("Orbia")) <= 200, "messages de 500 caracteres au plus", m)
    m = O.decouper(t, "Ada : ", " (suite)", 200); rapport(len(m) == 3 and all(len(x) <= 200 for x in m) and m[2].endswith("(suite)"), "ou de 200, si le serveur est regle ainsi", m)

    print("--- 2. reglage"); ia, pia = sert(Ia); site = tmp / "site"; site.mkdir(); sv, ps = sert(functools.partial(Handler, directory=str(site))); u = f"http://127.0.0.1:{ps}"
    pres, port = lancer_presence("--max-per-ip", "50", "--chat-burst", "50", "--guide-key", CLE); w = f"ws://127.0.0.1:{port}"; vid = 'const viewer = createViewer('
    s = site / "Ile"; s.mkdir(); R.region(s / "Ile.glb"); html(s / "Ile.glb", "--shared-shell", site / "index.html", "-o", s / "Ile.html", "--presence-url", w, "--room", "ile", "--no-sea"); f = site / "index.html"; f.write_text(f.read_text(encoding="utf-8").replace(vid, "const viewer = window.__v = createViewer(", 1), encoding="utf-8")
    (site / "Clos").mkdir(); (site / "Clos" / "Clos.config.json").write_text('{"noGuide": true}', encoding="utf-8")
    fiches = [{"name": "Île de la Paix", "url": "index.html?region=Ile/Ile", "room": "ile", "presence": w}, {"name": "Le Clos", "url": "index.html?region=Clos/Clos", "room": "clos", "presence": w}, {"name": "Perdue", "url": "index.html?region=Rien/Rien", "room": "perdue", "presence": w}, {"name": "Chez Bob", "url": "https://bob.example/b.html", "room": "b", "presence": "wss://bob.example"}]
    (site / "regions.json").write_text(json.dumps({"regions": fiches}), encoding="utf-8"); (site / "categories.json").write_text(json.dumps({"regions": {"Ile": {"by": "Ada Nord", "cat": ["Nature"], "desc": {"fr": "Une petite île calme.", "en": "A small quiet island."}}}}), encoding="utf-8")
    c = d / "assistant.json"; reg = {"origins": ["https://site.example"], "map": u, "services": [{"name": "F", "url": f"http://127.0.0.1:{pia}/v1", "model": "m"}], "perVisitorPerDay": 5, "log": "j.jsonl", "guide": {"key": CLE, "regions": ["ile de la paix"]}}
    ecrit = lambda **g: (c.write_text(json.dumps(dict(reg, guide=dict(reg["guide"], **g))), encoding="utf-8"), os.utime(c, (time.time(), ecrit.t)), setattr(ecrit, "t", ecrit.t + 5)); ecrit.t = time.time() - 10000
    def G(pa=9): O.PARTAGE = {"salues": {}, "etats": {}, "demande": threading.Event(), "clavier": False}; return O.Guide(str(c), f"http://127.0.0.1:{pa}")
    ecrit(key="court"); a = G().lire(); ecrit(regions=[]); b = G().lire(); ecrit(regions=["Atoll"]); e = G().lire(); rapport("guide" in a and "{0}" not in a and "regions" in b and "Atoll" in dits[-1] and "carte" in e, "cle trop courte, sans region, region inconnue : refus clairs", (a, b, e, dits))
    ecrit(regions=["*"]); a = G().lire(); ecrit(regions=["*"], presence=w); g = G(); rapport(w in a and "bob" in a and g.lire() == "" and [r["nom"] for r in g.choix] == ["Île de la Paix", "Le Clos", "Perdue"], "toutes les regions : la cle ne part que vers le serveur choisi", (a, g.choix))
    ecrit(regions=["Île de la Paix", "clos", "Perdue"]); pa = port_libre() if "port_libre" in globals() else 18766
    lance = lambda: subprocess.Popen([sys.executable, str(d / "assistant_server.py"), "--docs", str(ROOT / "docs"), "--port", str(pa), "--proxy-header", "X-Forwarded-For"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ass = lance(); g = G(pa)
    for _ in range(80):
        if O.Assistant(g.adresse, CLE).la(): break
        await asyncio.sleep(0.25)
    r = subprocess.run([sys.executable, str(d / "orbia.py"), "--check", "--assistant", g.adresse], capture_output=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=60); L = r.stdout.splitlines()
    rapport(r.returncode == 1 and [x[:4] for x in L] == ["[OK]", "[OK]", "[OK]", "[--]", "[--]"] and "noGuide" in L[3], "--check : assistant, cle, trois regions dont une fermee et une sans config.json", r.stdout + r.stderr)
    rapport(O.Assistant(g.adresse, "mauvaise-cle").demander("/ask", {"question": "x", "guide": {"key": "mauvaise-cle"}})[0] == 403 and not RECU, "l'assistant refuse une autre cle")

    print("--- 3. region"); threading.Thread(target=g.tourner, daemon=True).start()
    async def ouvre(n, room="ile", **k):
        x = await websockets.connect(w); await x.send(json.dumps(dict({"t": "hello", "room": room, "name": n, "uid": n[0].lower() * 20}, **k))); return x, json.loads(await x.recv())
    async def lire(x, t=1.0, jusqu=None):
        r, fin = [], time.time() + (t if not jusqu else 12)
        while time.time() < fin:
            try: r.append(json.loads(await asyncio.wait_for(x.recv(), max(0.01, fin - time.time()))))
            except Exception: break
            if jusqu and jusqu(r[-1]): break
        return r
    dit = lambda x, **m: x.send(json.dumps(m)); chats = lambda r: [m["text"] for m in r if m["t"] == "chat" and m.get("id") != moi and "Bob" != m.get("name")]
    clos, _ = await ouvre("Zoe", "clos"); perd, _ = await ouvre("Zed", "perdue")
    a, wa = await ouvre("Ada"); moi = wa["id"]; await dit(a, t="pos", p=[10, 2, 10], yaw=0); r = await lire(a, jusqu=lambda m: m["t"] == "join"); o = r[-1]; rapport(o.get("guide") == 1 and o["name"] == "Orbia", "quelqu'un se promene : elle vient", o)
    r = await lire(a, 3); po = [m for m in r if m["t"] == "pos"]; x = po[-1]["p"]; rapport(len(po) > 3 and po[0]["p"][1] > 5 and abs(x[1] - 2.3) < 0.01 and 2 < math.hypot(x[0] - 10, x[2] - 10) < 5 and x[2] < 10, "elle descend, et se place a quelques metres devant", (po[:1], po[-1:])); ch = chats(r); rapport(len(ch) == 1 and "Orbia" in ch[0] and "Hello" in ch[0], "une phrase d'accueil, en deux langues", ch)
    fx, fz = -math.sin(po[-1]["yaw"]), -math.cos(po[-1]["yaw"]); n = math.hypot(10 - x[0], 10 - x[2]); rapport(fx * (10 - x[0]) / n + fz * (10 - x[2]) / n > 0.98, "tournee vers le visiteur", po[-1])
    await dit(a, t="chat", text="Quel bel endroit, non ?"); r = await lire(a, 2); rapport(chats(r) == [] and RECU == [], "on ne lui parle pas : ni reponse, ni envoi a une IA", (chats(r), RECU))
    await dit(a, t="pos", p=[60, 5, 10], yaw=1.5); await dit(a, t="chat", text="orbia tu es là ?"); r = await lire(a, 5); po = [m["p"] for m in r if m["t"] == "pos"]; rapport(chats(r) == [O.DITS["fr"]["oui"]] and po and 1.5 < math.dist(po[-1], [60, 5, 10]) < 3.5 and math.hypot(po[-1][0] - 60 + 2.9 * math.sin(1.5), po[-1][2] - 10 + 2.9 * math.cos(1.5)) < 0.03 and RECU == [], "« tu es là ? » : elle repond sans IA, et se met en face", (chats(r), po[-1:]))
    await dit(a, t="chat", text="Orbia, qui a créé cette région ?"); r = await lire(a, jusqu=lambda m: m["t"] == "chat" and m["id"] != moi); q = RECU[-1]; rapport(chats(r) == ["Bonne réponse."] and "LIEU\nÎle de la Paix | créateur : Ada Nord" in q[1]["content"] and "petite île calme" in q[1]["content"] and "ici, en ce moment : 1 | permis aux visiteurs : poser un objet (Importer GLB), prendre, déplacer et effacer les objets, conduire les véhicules, voler\n" in q[1]["content"] and "Les visiteurs, eux, peuvent" in q[0]["content"] and "guide" in q[0]["content"] and "INTERLOCUTEUR\nAda ; autres visiteurs en promenade ici : aucun" in q[1]["content"] and "Version de ton programme : " + O.VERSION in q[1]["content"] and "CONVERSATION" not in q[1]["content"] and q[1]["content"].endswith("QUESTION\nqui a créé cette région ?"), "question : region, createur, description et droits des visiteurs donnes a l'IA", (chats(r), q[1]["content"][-900:]))
    await dit(a, t="avcm", cm=250); r = await lire(a, 2); z = [m["p"][1] for m in r if m["t"] == "pos"]; await dit(a, t="chat", text="Orbia, viens"); await lire(a, 3); await dit(a, t="pos", p=[60, 5, 12], yaw=1.5, sit=True); LENT[0] = 2; await dit(a, t="chat", text="Orbia, quelle est la taille de cette île ?"); r = await lire(a, 6); LENT[0] = 0; po = [m for m in r if m["t"] == "pos"]; f = [bool(m.get("fly")) for m in po]
    rapport(z and abs(z[-1] - 5 - (1.8 * 250 / 175 - 1.5)) < 0.02 and abs(po[-1]["p"][1] - 5 - (0.5 + 1.05 * 250 / 175 - 1.5)) < 0.02, "a la hauteur de la tete : avatar de 2,50 m, puis assis", (z, po[-1:])); i = r.index(next(m for m in r if m["t"] == "chat" and m["id"] != moi)); rapport(f[0] and f == sorted(f, reverse=True) and not f[-1] and r.index(po[f.index(False)]) > i, "elle palpite de la question a la fin de la reponse", f); await dit(a, t="avcm", cm=175)
    cf = s / "Ile.config.json"; brut = cf.read_text(encoding="utf-8"); cf.write_text(json.dumps(dict(json.loads(brut), noImport=True, fly=False)), encoding="utf-8"); g.confs.clear(); g.permise(g.choix[0]); L = g.carte.lieu("Île de la Paix", "fr", 1, g.droits[g.choix[0]["config"]]); cf.write_text(brut, encoding="utf-8")
    rapport("réservé au créateur : poser un objet (Importer GLB), voler" in L and "permis aux visiteurs : prendre, déplacer et effacer les objets, conduire les véhicules |" in L, "region qui interdit l'import et le vol : elle le sait", L); g.confs.clear(); g.permise(g.choix[0])
    REPONSE[0] = "Phrase longue qui explique le vol dans une région, avec les touches et le détail. " * 18 + "\nSOURCES: 0"; b, wb = await ouvre("Bob"); await dit(b, t="pos", p=[0, 0, 0], yaw=0); await lire(a, 0.5); rapport(not any("Hello" in m["text"] for m in wb["history"]) and any("Bonne" in m["text"] for m in wb["history"]), "historique : ses reponses, pas sa phrase d'accueil", wb["history"])
    await dit(a, t="chat", text="Orbi et pour voler ?"); r = await lire(a, 6); ch = [x for x in chats(r) if "Hello" not in x]; rapport(len(ch) == 2 and 200 < len(ch[0]) <= 500 and ch[0].startswith("Ada : ") and ch[1].endswith(O.DITS["fr"]["suite"]) and "CONVERSATION\nVisiteur : qui a créé cette région ?\nToi : Bonne réponse.\nVisiteur : quelle est la taille de cette île ?\nToi : Bonne réponse.\n\nQUESTION" in RECU[-1][1]["content"], "a plusieurs : le nom devant ; messages de 500 caracteres, la suite dans la documentation", ch); rapport(sum("Hello" in x for x in chats(r)) == 1, "le nouveau venu est salue", chats(r))
    REPONSE[0] = "Rien de secret.\nSOURCES: 0"; await dit(b, t="dm", to=o["id"], text="mon secret bleu"); r = await lire(b, jusqu=lambda m: m["t"] == "dm" and not m.get("self")); ra = await lire(a, 1); rapport(r[-1]["text"] == "Rien de secret." and chats(ra) == [], "message prive : reponse privee, sans dire son nom", (r[-1], chats(ra)))
    await dit(b, t="chat", text="Orbia, et ensuite ?"); await lire(b, jusqu=lambda m: m["t"] == "chat" and "secret" in m["text"]); rapport("secret bleu" not in RECU[-1][1]["content"], "une question privee ne ressort pas dans le chat", RECU[-1][1]["content"][-300:])
    j = [json.loads(x) for x in (d / "j.jsonl").read_text(encoding="utf-8").splitlines()]; rapport([(x["who"], x["region"], x["question"], x.get("private")) for x in j] == [("Ada", "Île de la Paix", "qui a créé cette région ?", None), ("Ada", "Île de la Paix", "quelle est la taille de cette île ?", None), ("Ada", "Île de la Paix", "et pour voler ?", None), ("Bob", "Île de la Paix", "mon secret bleu", True), ("Bob", "Île de la Paix", "et ensuite ?", None)] and j[3]["answer"] == "Rien de secret." and len({x["k"] for x in j}) == 2, "journal : pseudo, identifiant et region ; le message prive aussi", j)
    await dit(b, t="dm", to=o["id"], text="tu te souviens ?"); await lire(b, jusqu=lambda m: m["t"] == "dm" and not m.get("self")); rapport("mon secret bleu" in RECU[-1][1]["content"], "en prive, elle s'en souvient", RECU[-1][1]["content"][-300:])
    n = len(RECU); await dit(b, t="chat", text="Orbia, oublie-moi"); r = await lire(b, jusqu=lambda m: m["t"] == "chat" and m.get("id") != wb["id"]); j = (d / "j.jsonl").read_text(encoding="utf-8"); rapport(r[-1]["text"] == "Bob : " + O.DITS["fr"]["oublie"] and "secret bleu" in j and j.count('"Bob"') == 4 and '"forget": true' in j and j.count('"Ada"') == 3 and len(RECU) == n and len(json.loads((d / "orbia_away.json").read_text(encoding="utf-8"))) == 1, "« oublie-moi » : le journal reste entier, messages prives compris", j)
    n = len(RECU); await dit(b, t="chat", text="Орбија, колико региона постоји у природи?"); r = await lire(b, jusqu=lambda m: m["t"] == "chat" and m.get("id") != wb["id"]); ap = re.compile(O.APPEL % "Orbia", re.I); rapport(all(ap.sub(" ", x + ", где?").strip() == "где?" for x in ("Орбија", "Орбия", "Орбія", "Орбиа", "орбия", "Orbia", "Orbi")) and not ap.search("орбита орбиял"), "son nom en cyrillique, dans ses quatre ecritures"); rapport(len(RECU) == n + 2 and "Translate" in RECU[n][0]["content"] and RECU[-1][1]["content"].endswith("колико региона постоји у природи?") and O.DITS["fr"]["oui"][:10] not in r[-1]["text"], "question en cyrillique : traduite pour chercher, puis posee a l'IA telle quelle", (len(RECU) - n, r[-1:]))
    for i in range(3):
        await dit(a, t="chat", text=f"Orbia, question numéro {i} ?"); r = await lire(a, jusqu=lambda m: m["t"] == "chat" and m["text"].startswith("Ada : ")); await asyncio.sleep(0.8)
    rapport(r[-1]["text"].endswith(O.DITS["fr"]["quota"]), "limite du jour, par visiteur : elle le dit", r[-1]); n = len(RECU)
    ass.kill(); ass.wait(); await dit(b, t="chat", text="Orbia, how do I fly?"); r = await lire(b, jusqu=lambda m: m["t"] == "chat" and m["text"].startswith("Bob : ")); rapport(r[-1]["text"].endswith(O.DITS["en"]["down"]), "assistant arrete : elle le dit, dans la langue de la question", r[-1]); await lire(a, 0.8)
    await dit(a, t="chat", text="Orbia, laisse-moi"); r = await lire(a, 2); rapport([x for x in chats(r)] == ["Ada : " + O.DITS["fr"]["laisse"]], "« laisse-moi », avec quelqu'un d'autre : elle reste", chats(r)); await b.close(); await lire(a, 1)
    ass = lance()
    for _ in range(60):
        if g.assistant.la(): break
        await asyncio.sleep(0.25)
    j0 = json.loads(c.read_text(encoding="utf-8")); REPONSE[0] = "PARTIR\nSOURCES: 0"; c.write_text(json.dumps(dict(j0, perVisitorPerDay=20)), encoding="utf-8"); await asyncio.sleep(9); await dit(a, t="chat", text="Orbia, j'aimerais rester un peu seule maintenant"); r = await lire(a, jusqu=lambda m: m["t"] == "leave"); rapport("PARTIR" in RECU[-1][0]["content"], "demande dite autrement : l'IA la comprend", chats(r)); rapport(chats(r) == [O.DITS["fr"]["pars"]] and r[-1]["id"] == o["id"], "seul avec elle : elle s'en va", r[-2:]); r = await lire(a, 5); rapport(r == [], "et ne revient pas", r)
    for _ in range(60):
        if g.assistant.la(): break
        await asyncio.sleep(0.25)
    b, _ = await ouvre("Bob"); await dit(b, t="pos", p=[0, 0, 0], yaw=0); r = await lire(a, jusqu=lambda m: m["t"] == "join" and m.get("guide")); rapport(r[-1].get("guide") == 1, "quelqu'un d'autre arrive : elle revient", r[-1:]); r = await lire(a, 5); rapport(not any("Hello" in x for x in chats(r)), "sans resaluer ceux du jour", chats(r))
    for x in (clos, perd):
        r = await lire(x, 0.3); rapport(not any(m.get("guide") for m in r), "noGuide, ou config.json illisible : elle n'y va pas", r)
    rapport(sum("noGuide" in x for x in dits) == 1 and any("Perdue" in x for x in dits), "et la console dit pourquoi, une fois", dits)
    g2 = G(pa); threading.Thread(target=g2.tourner, daemon=True).start(); g2.lire(); e = g2.etats.setdefault((w, "ile"), {"depuis": 1, "visite": None, "pause": 0.0, "renvoi": None, "salut": time.time(), "laisses": set()}); r = await lire(a, 7); jo = [m["t"] for m in r if m["t"] in ("join", "leave")]; rapport(jo.count("join") == 1 and any("autre orbia" in x for x in dits), "deux orbia.py a la fois : la premiere cede la place, sans se chasser sans fin", (jo, dits[-4:]))
    ecrit(regions=["Perdue"]); r = await lire(a, jusqu=lambda m: m["t"] == "leave"); rapport(r and r[-1]["t"] == "leave", "region retiree de assistant.json : elle en sort, sans relance", r[-1:]); ecrit(regions=["Île de la Paix"])
    for x in (a, b, clos, perd): await x.close()
    await asyncio.sleep(2); g.etats.clear()
    eux = lambda r: ([m["text"] for m in r if m["t"] == "chat"], [m for m in r if m["t"] == "pos"])
    x, wx = await ouvre("Cid"); await dit(x, t="pos", p=[5, 0, 5], yaw=0); r = await lire(x, jusqu=lambda m: m["t"] == "chat"); rapport(r and "Hello" in r[-1].get("text", ""), "un nouveau visiteur, seul : elle vient et se presente", r[-1:])
    await dit(x, t="chat", text="Orbia, oublie-moi"); r = await lire(x, jusqu=lambda m: m["t"] == "leave"); rapport(O.DITS["fr"]["oublie"] in eux(r)[0] and r[-1]["t"] == "leave", "« oublie-moi », seul avec elle : elle repond, puis disparait", r[-2:])
    r = await lire(x, 9); rapport(any(m["t"] == "join" and m.get("guide") for m in r) and eux(r) == ([], []), "elle ecoute, sans se montrer ni parler", r)
    await x.close(); await asyncio.sleep(3); x, wx = await ouvre("Cid"); await dit(x, t="pos", p=[5, 0, 5], yaw=0); r = await lire(x, 9); rapport((any(m["t"] == "join" and m.get("guide") for m in r) or any(q.get("guide") for q in wx["peers"])) and eux(r) == ([], []), "a sa visite suivante : ni approche, ni accueil", r)
    y, wy = await ouvre("Dan"); await dit(y, t="pos", p=[90, 0, 90], yaw=0); r = await lire(x, 9); rapport(any("Hello" in m for m in eux(r)[0]) and eux(r)[1] and all(math.dist(m["p"], [90, 0, 90]) < 12 for m in eux(r)[1]), "un autre arrive : elle va vers lui", eux(r)); await y.close(); r = await lire(x, 9); rapport(any(m["t"] == "leave" and m["id"] != wy["id"] for m in r), "cet autre parti : elle disparait de nouveau", r)
    await dit(x, t="chat", text="Orbia, viens"); r = await lire(x, 5); rapport(O.DITS["fr"]["viens"] in eux(r)[0] and eux(r)[1] and json.loads((d / "orbia_away.json").read_text(encoding="utf-8")) == [], "il l'appelle : elle vient", r); await x.close()
    await asyncio.sleep(3); x, wx = await ouvre("Cid"); await dit(x, t="pos", p=[5, 0, 5], yaw=0); r = await lire(x, 9); rapport(bool(eux(r)[1]), "et a la visite d'apres, elle s'approche comme avant", r); await x.close(); await asyncio.sleep(2)

    print("--- 4. page"); REPONSE[0] = "Appuyez sur Début pour décoller, puis Page Haut et Page Bas pour monter et descendre. (test)\nSOURCES: 0"
    async with async_playwright() as p:
        kw = {"executable_path": os.environ["CHROMIUM"]} if os.environ.get("CHROMIUM") else {}
        br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"], **kw)
        try:
            v = await Page().ouvrir(br, u + "/index.html?region=Ile/Ile", False)
            for _ in range(40):
                await v.pg.wait_for_timeout(500)
                if await v.ev("window.__v.getPresence().peers.some(p => p.guide && p.visible)"): break
            await v.pg.wait_for_timeout(2500); t = await v.ev("document.getElementById('chat').textContent"); rapport("Orbia (IA)" in t and "Dites mon nom" in t, "elle entre et se presente dans la page", t[-300:])
            tour = "(() => { let s; window.__v.scene.traverse(x => { if (x.geometry && x.geometry.type === 'TorusGeometry' && x.geometry.parameters.radius === 0.31) s = x.parent.children[0]; }); return [s.scale.x, s.material.emissiveIntensity]; })()"
            z0 = await v.ev(tour); LENT[0] = 4; await v.ev("window.__v.sendChat('Orbia, comment voler ?')"); await v.pg.wait_for_timeout(1500); zz = []
            for _ in range(12): zz.append(await v.ev(tour)); await v.pg.wait_for_timeout(130)
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"] + ".gros.png")
            for _ in range(30):
                await v.pg.wait_for_timeout(500); t = await v.ev("document.getElementById('chat').textContent")
                if "Page Haut" in t: break
            await v.pg.wait_for_timeout(2500); z1 = await v.ev(tour); rapport(z0[0] == z1[0] == 1 and max(x[0] for x in zz) > 1.15 and min(x[0] for x in zz) < 1.1 and max(x[1] for x in zz) > 0.9 and abs(z1[1] - 0.55) < 0.01, "la sphere palpite pendant qu'elle cherche, puis se calme", (z0, zz, z1)); z = await v.ev("(() => { const q = window.__v.getPresence().peers.find(p => p.guide).pos, m = window.__v.getWalk().pos; return Math.hypot(q[0] - m[0], q[2] - m[2]); })()"); rapport("Page Haut" in t and 1.5 < z < 3.5, "on l'appelle : elle s'approche a 2 m et repond", (z, t[-300:]))
            if os.environ.get("CAPTURE"): await v.pg.screenshot(path=os.environ["CAPTURE"])
            faux = [x for x in v.o.errs if "404" not in x and "WebSocket" not in x]; rapport(not faux, "aucune erreur de page", faux[:3])
        finally:
            await br.close(); pres.kill(); ass.kill(); sv.shutdown(); sv.server_close()
    async def attend(fait, au_plus=40):               # le fait, pas une duree : les serveurs sont coupes ici, et Windows met environ deux secondes a refuser une connexion
        fin = time.time() + au_plus
        while not fait() and time.time() < fin: await asyncio.sleep(0.1)
        return fait()
    g.suivante = g2.suivante = lambda: {"fin": True}      # les deux premieres s'arretent : elles prenaient le « r » et ecrivaient dans les memes lignes
    print("--- 5. relance"); g3, fini = G(1), []; f = d / "orbia.py"; bon = f.read_text(encoding="utf-8"); g3.salues[("x", "y")] = "z"; threading.Thread(target=lambda: fini.append(g3.tourner()), daemon=True).start()
    f.write_text(bon + "\n(", encoding="utf-8"); await attend(lambda: any("refus" in x and "SyntaxError" in x for x in dits)); rapport(not fini and any("refus" in x and "SyntaxError" in x for x in dits), "programme abime : l'ancien continue", dits[-2:])
    n = len(dits); O.PARTAGE["demande"].set(); await attend(lambda: any("refus" in x for x in dits[n:])); rapport(not fini and not O.PARTAGE["demande"].is_set() and any("refus" in x for x in dits[n:]), "« r » avec un programme abime : refuse aussi", dits[-2:])
    f.write_text(bon.replace('VERSION = "', 'VERSION = "neuve ', 1), encoding="utf-8"); await attend(lambda: fini); n = fini and fini[0]; rapport(n and n["VERSION"].startswith("neuve ") and callable(n["main"]) and n["Guide"](str(c), "http://127.0.0.1:1").salues.get(("x", "y")) == "z", "nouveau programme : elle se relance, et se souvient de qui elle a salue", (fini and n["VERSION"], dits[-2:]))
    g4 = G(1); fini.clear(); threading.Thread(target=lambda: fini.append(g4.tourner()), daemon=True).start(); await asyncio.sleep(1); rapport(not fini, "rien ne change : elle ne se relance pas"); O.PARTAGE["demande"].set(); await attend(lambda: fini); rapport(fini and callable(fini[0]["main"]), "« r » : elle se relance, meme sans changement", dits[-1:])
    print("\nRÉSULTAT :", "tout est passé" if not h37.bad else f"{h37.bad} échec(s)"); sys.exit(1 if h37.bad else 0)


if __name__ == "__main__":
    asyncio.run(main())
