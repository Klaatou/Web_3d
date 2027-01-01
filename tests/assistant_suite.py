#!/usr/bin/env python3
"""Tests 1.17.28 : l'assistant de la page d'accueil suit la conversation et donne le lien d'une region, avec le meme code qu'Orbia. Vrai programme, par HTTP, comme le fait accueil.html ; fausse IA.

Verifie :
1.  « donne-moi le lien » apres une reponse qui nomme une region : l'IA recoit la conversation et cette region ; la page recoit l'adresse, en premier lien, meme si l'IA oublie la ligne « LIEN: » ;
2.  le fil continue sur plusieurs questions, s'oublie apres quinze minutes, et reste a son visiteur : une autre adresse, ou une autre question d'avant, ne le voit pas ;
3.  sans question d'avant, ou apres une relance : comme avant ; rien de la conversation n'est ecrit dans le journal avec l'adresse du visiteur ;
4.  le lien du manuel ou du Discord n'est pas celui d'une region ; carte des mondes ; site sans carte : la consigne des liens n'est pas donnee ;
5.  Orbia recoit la meme consigne qu'avant.
Non teste : une vraie IA, la vraie page d'accueil, Windows. Lancer : python tests/assistant_suite.py (apres python build.py)
"""
import http.client, http.server, importlib.util, json, os, pathlib, sys, tempfile, threading, time
ICI = pathlib.Path(__file__).resolve().parent.parent
os.environ["WEB3D_LANG"] = "fr"
spec = importlib.util.spec_from_file_location("assistant_mod", ICI / "dist" / "assistant_server.py"); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A); A.dire = lambda t: None
rate, VU, REP = 0, [], [""]


def rapport(ok, nom, detail=""):
    global rate
    rate += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)[:700]), flush=True)


class Fausse(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        VU.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"))["messages"]); b = json.dumps({"choices": [{"message": {"content": REP[0]}, "finish_reason": "stop"}]}).encode("utf-8")
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


def sert(h): s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s.server_address[1]


tmp = pathlib.Path(tempfile.mkdtemp()); journal = tmp / "j.jsonl"; pia = sert(Fausse); docs = A.lire_docs(str(ICI / "docs"), None)
regl = dict(A.DEFAUT, origins=["https://site.example"], services=[{"name": "IA", "url": "http://127.0.0.1:%d/v1" % pia, "model": "m"}], perVisitorPerDay=100, log=str(journal))
carte = lambda: A.Carte("https://site.example/", {"regions": [{"name": n, "url": "index.html?region=" + n} for n in ("We Are Borg", "Castle", "Autumn Castle")]}, {})
def assistant(c=None): return A.Assistant(regl, docs, A.Scripts(), c or carte())
etat = {"ia": assistant()}
port = sert(A.fabrique_gestionnaire(etat, "X-Forwarded-For"))
BORG = "https://site.example/index.html?region=We%20Are%20Borg#spawn=default"


def page(q, avant="", ip="1.2.3.4", rep="", lang="fr", **plus):
    """ce qu'envoie accueil.html ; rend (reponse, ce que l'IA a lu)"""
    REP[0] = rep; VU.clear(); c = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    c.request("POST", "/ask", json.dumps(dict({"question": q, "lang": lang, "previous": avant}, **plus)).encode("utf-8"), {"Origin": "https://site.example", "Content-Type": "application/json", "X-Forwarded-For": ip}); r = c.getresponse(); d = json.loads(r.read().decode("utf-8")); c.close()
    return d, (VU[-1][0]["content"], VU[-1][1]["content"]) if VU else ("", "")


print("--- 1. le lien"); Q1, Q2, Q3 = "une région sur Star Trek ?", "donne-moi le lien", "et qui l'a faite ?"
d, (s, m) = page(Q1, rep="Allez voir We Are Borg.\nSOURCES: 0"); rapport(d["answer"] == "Allez voir We Are Borg." and "CONVERSATION" not in m and "LIEN:" in s and "CONVERSATION donne" not in s, "premiere question : pas de conversation", (d, s[-300:]))
d, (s, m) = page(Q2, Q1, rep="Voici We Are Borg.\nLIEN: We Are Borg\nSOURCES: 0"); rapport(d["sources"][:1] == [{"title": "We Are Borg", "url": BORG}] and len(d["sources"]) == 1 and d["answer"] == "Voici We Are Borg." and "links" not in d, "le lien arrive, une seule fois, et la ligne LIEN: est otee", d)
rapport("Visiteur : " + Q1 + "\nToi : Allez voir We Are Borg." in m and "RÉGIONS DITES" in m and "Question d'avant" not in m and m.endswith("QUESTION\n" + Q2) and "CONVERSATION donne" in s, "l'IA a lu sa propre reponse et la region", m[-700:])
d, _ = page(Q2, Q1, rep="Je ne connais pas cette adresse.\nSOURCES: 0"); rapport(d["sources"][:1] == [{"title": "We Are Borg", "url": BORG}], "ligne oubliee par l'IA : le lien arrive quand meme", d)
print("--- 2. le fil"); d, (s, m) = page(Q3, Q2, rep="Je ne sais pas.\nSOURCES: 0"); rapport(Q1 in m and Q2 in m and "RÉGIONS DITES" in m, "troisieme question : les deux echanges d'avant", m[-600:])
d, (s, m) = page(Q2, Q1, ip="5.6.7.8", rep="Lequel ?"); rapport("Allez voir We Are Borg" not in m and "Question d'avant : " + Q1 in m, "une autre adresse ne voit pas cette conversation", m[-400:])
d, (s, m) = page(Q2, "autre chose", rep="Lequel ?"); rapport("Allez voir We Are Borg" not in m, "meme adresse, autre question d'avant : non plus", m[-400:])
ac = etat["ia"].accueil; [x.__setitem__(0, x[0] - 1000) for l in ac.gens.values() for x in l]; d, (s, m) = page(Q2, Q1, rep="Lequel ?"); rapport("CONVERSATION\n" not in m and "Question d'avant" in m, "apres quinze minutes : oubliee", m[-400:]); rapport(sum(map(len, ac.gens.values())) == 1, "et retiree de la memoire", ac.gens)
a = ""
for i in range(30): page("question %d" % i, a, rep="Réponse %d." % i); a = "question %d" % i
_, (s, m) = page("encore", a, rep="Oui."); rapport("Réponse 29." in m and "Réponse 10." not in m and max(map(len, ac.gens.values())) <= 20, "longue conversation : les derniers echanges seulement", m[-900:])
print("--- 3. vie privee, relance"); t = journal.read_text(encoding="utf-8"); rapport("1.2.3.4" not in t and "5.6.7.8" not in t and Q1 in t, "le journal n'a pas d'adresse de visiteur")
etat["ia"] = assistant(); d, (s, m) = page(Q2, Q1, rep="Lequel ?"); rapport("answer" in d and "Question d'avant" in m and "CONVERSATION\n" not in m, "apres une relance : comme avant ce lot", m[-300:])
print("--- 4. autres liens"); page(Q1, rep="Allez voir We Are Borg."); d, _ = page("donne-moi le lien du manuel", Q1, rep="Il est sur GitHub.\nSOURCES: 0"); rapport(not [x for x in d["sources"] if "region=" in x["url"]], "lien du manuel : pas celui d'une region", d)
d, _ = page("le lien de la carte ?", Q1, rep="La voici.\nLIEN: carte des mondes"); rapport(d["sources"][:1] == [{"title": "Carte des mondes", "url": "https://site.example/carte.html"}], "carte des mondes", d)
d, _ = page("the link please", "a castle?", lang="en", rep="Here.\nLINK: Castle"); rapport(d["sources"][0]["title"] == "Castle", "en anglais", d)
d, (s, m) = page("comment voler ?", Q1, rep="Touche Début.\nSOURCES: 1"); rapport("github.com" in d["sources"][0]["url"] and not [x for x in d["sources"] if "region=" in x["url"]], "question ordinaire : liens de la documentation, comme avant", d); rapport(len(s) + len(m) < 13500, "taille de la demande : %d caracteres" % (len(s) + len(m)))
etat["ia"] = assistant(A.Carte()); _, (s, m) = page("comment voler ?", rep="Début."); rapport("LIEN:" not in s, "site sans carte : consigne d'avant")
print("--- 5. Orbia"); s = assistant().preparer("salut", "fr", guide={"region": "Castle", "presents": 1, "who": "Kla", "k": "k", "private": False})[0][0]["content"]
rapport(s.count("« LIEN: »") == 1 and "que si on te la demande. Si le visiteur veut le lien" in s and "toi-même. Si le visiteur te demande, à toi, de partir" in s, "sa consigne n'a pas change", s[-900:])
print("\nRÉSULTAT :", "tout est passé" if not rate else "%d échec(s)" % rate); sys.exit(1 if rate else 0)
