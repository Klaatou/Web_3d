#!/usr/bin/env python3
"""Test 1.16.60 : assistant_server.py (assistant IA de la page d'accueil), avec de fausses IA locales : aucun acces a Internet, aucune cle.
Verifie : paragraphes trouves dans les vrais documents, en francais et en anglais ; ancres des liens ; page de scripts_oar.py (regions, effets, objets, adresses) ; ordre des IA et relais
(eteinte, 429, reponse vide, cle absente, quota du jour) ; carte des mondes (1.16.87) : createurs, categories, descriptions, visiteurs du moment avec un vrai presence_server.py ; origine, longueur, limites par visiteur et par jour ; en-tete du relais ; cles jamais rendues ; --check, --question ; dist/.
Lancer : python tests/assistant_server.py (apres python build.py)"""
import http.client, http.server, importlib.util, json, os, re, socket, subprocess, sys, tempfile, threading, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
os.environ["WEB3D_LANG"] = "fr"
spec = importlib.util.spec_from_file_location("assistant_mod", ROOT / "tools" / "assistant_server.py")
A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
import scripts_oar as S
bad = 0


def rapport(ok, nom, detail=""):
    global bad
    bad += not ok
    print(("[OK]    " if ok else "[ECHEC] ") + nom + ("" if ok else "  " + str(detail)[:500]), flush=True)


print("--- 1. documentation")
docs = A.lire_docs(str(ROOT / "docs"), "")
for langue, q, attendu in (("fr", "Comment convertir mon OAR en GLB ?", "MANUEL.md 3."), ("fr", "mettre une radio dans ma région", "PROCEDURES_SIMPLES.md 14."), ("fr", "ma région est trop lourde", "GUIDE.md 1.3"),
                           ("fr", "comment enlever le logo Réalisé avec Web_3d", "MANUEL.md 7.62"), ("fr", "convertir sous Linux", "MANUEL.md 3.11"), ("en", "how to add a video screen", "MANUAL.md 5.21"), ("en", "how do I moderate visitors", "MANUAL.md 7.68")):
    r = docs[langue].chercher(q)
    rapport(any((m[0] + " " + m[1]).startswith(attendu) for m in r), f"{langue} : « {q} » trouve {attendu}", [m[:2] for m in r])
    rapport(0 < sum(len(m[3]) for m in r) <= A.MAX_CONTEXTE and len(r) <= A.MAX_MORCEAUX, "   taille limitée")
for l, q, ns in (("en", "how to put an opensim region on web3d ?", ("1.2 ", "4. ")), ("en", "How do I put my OpenSim region online?", ("1.2 ", "3. ", "4. ")), ("fr", "Comment mettre ma région OpenSim en ligne ?", ("1.2 ", "3. ", "4. "))):
    r = [m[1] for m in docs[l].chercher(q) if m[0] == "GUIDE.md"]
    rapport(all(any(t.startswith(n) for t in r) for n in ns), f"{l} : « {q} » trouve les étapes du guide", [m[:2] for m in docs[l].chercher(q)])
r = [m for m in docs["fr"].chercher("Comment mettre une radio dans ma région ?") if m[1].startswith("14.")]
rapport([str(n) + ". **" in "\n".join(m[3] for m in r) for n in range(1, 8)] == [True] * 7, "procédure de la radio : ses sept étapes, dans l'ordre", [m[3][:60] for m in r])
for l, sujet, n, man in (("fr", "%s une radio dans ma région", "14.", "5.19"), ("fr", "%s de la musique dans ma région", "15.", "5.20"), ("fr", "%s une vidéo dans ma région", "17.", "5.21"), ("en", "%s a radio in my region", "14.", "5.19"), ("en", "%s music in my region", "15.", "5.20"), ("en", "%s a video in my region", "17.", "5.21")):
    r = [docs[l].chercher(sujet % v) for v in (("mettre", "poser", "ajouter") if l == "fr" else ("put", "place", "add"))]
    rapport(all(x[0][1].startswith((n + " ", man + " ")) and any(m[0] in ("PROCEDURES_SIMPLES.md", "SIMPLE_PROCEDURES.md") and m[1].startswith(n + " ") for m in x) for x in r), f"{l} : « {sujet} » : le bon sujet en tête et le pas à pas donné, quel que soit le verbe", [[m[:2] for m in x] for x in r])
for l, q, n in (("fr", "Comment conduire une voiture ?", "20."), ("fr", "Comment faire une porte qui s'ouvre ?", "21."), ("fr", "Comment s'asseoir ?", "22."), ("fr", "Comment supprimer un son de ma région ?", "23."), ("fr", "Mon GLB est refusé, trop lourd", "25."), ("fr", "Ajouter les véhicules à mes anciennes régions", "26."), ("fr", "Comment installer l'assistant IA sur mon site ?", "28."), ("fr", "relancer l'assistant", "28."), ("en", "How do I install the AI assistant?", "28."), ("en", "How do I put out a fire?", "23."), ("en", "My imported GLB is too heavy", "25."),
                ("fr", "comment changer d'avatar ?", "30."), ("fr", "je veux utiliser mon propre avatar", "30."), ("fr", "comment danser ?", "31."), ("fr", "comment poser une orbe de danse ?", "31."), ("fr", "comment passer à travers un mur ?", "32."), ("fr", "comment envoyer ma région à un ami ?", "33."),
                ("en", "how do I change my avatar?", "30."), ("en", "how do I dance?", "31."), ("en", "how do I go through a wall?", "32."), ("en", "how do I put my region in a single html file?", "33.")):
    r = docs[l].chercher(q)
    rapport(any(m[0] in ("PROCEDURES_SIMPLES.md", "SIMPLE_PROCEDURES.md") and m[1].startswith(n + " ") for m in r), f"{l} : « {q} » trouve la procédure § {n}", [m[:2] for m in r])
rapport([docs[l].chercher(q)[0][:2] for l, q in (("fr", "à quoi sert --sea-m ?"), ("en", "what does --sea-m do?"))] == [("REFERENCE_OPTIONS.md", "glb2html.py : `--sea-m`")] * 2, "option nommée : sa ligne de la référence en tête", docs["fr"].chercher("à quoi sert --sea-m ?")[0][:2])
r = [m[3] for l in ("fr", "en") for m in docs[l].morceaux if m[1] == "glb2html.py : `--sea-m`"]
rapport(len(r) == 2 and "hauteur de la mer" in r[0] and "sea height" not in r[0] and "hauteur" not in r[1], "options : chaque langue la sienne", r)
rapport(any(m[0] == "README.fr.md" for m in docs["fr"].chercher("où est le github de la démo")) and any(m[0] == "README.md" for m in docs["en"].morceaux), "README lu, et trouvé pour la démo")
rapport([A.place(c) for c in ("../README.fr.md", "fr/GUIDE.md", "REFERENCE_OPTIONS.md")] == ["README.fr.md", "docs/fr/GUIDE.md", "docs/REFERENCE_OPTIONS.md"] and all((ROOT / A.place(c)).is_file() for l in A.DOCS.values() for c in l), "chaque document existe dans le dépôt")
for l, q in (("fr", "comment je peux poser des objet ici ?"), ("fr", "je peux mettre une chaise ici ?"), ("fr", "comment ajouter un objet dans la région ?"), ("fr", "je voudrais poser un meuble"), ("fr", "comment importer un objet ?"), ("en", "how can I place an object here?"), ("en", "how do I add an object to the region?")):
    r = [m[1] for m in docs[l].chercher(q)]; rapport(any(x.startswith("35.") for x in r), f"{l} : « {q} » mène à la procédure § 35", r)
J1, J2, J3 = "Comment poser une radio dans ma région en éditant le fichier zones.json ?", "tu devrais trouver ça dans les détails des parametres des json", "dans le fichier docs/fr/REFERENCE_JSON.md il y a bien tous les parametre des json, donc toruve moi comment écrire le bloc pour une radio dans zones.json"
for l, q, av, mot in (("fr", J1, "", '"radio": ['), ("fr", J2, J1, '"radio": ['), ("fr", J3, J2, '"radio": ['), ("fr", "exemple de zone vidéo en json", "", '"video": "'), ("fr", "écrire un portail à la main dans NOM.zones.json", "", '"portal": '), ("fr", "que veut dire la clé posterFrame ?", "", "`posterFrame` | "),
                      ("en", "How do I add a radio by editing zones.json by hand?", "", '"radio": ['), ("en", "json example of a video zone", "", '"video": "'), ("fr", "quelle commande pour compresser les régions déjà converties ?", "", "--compress-site"), ("fr", "syntaxe d'une zone musique en json", "", '"music": "')):
    r = docs[l].chercher(q, avant=av)
    rapport(any(mot in m[3] for m in r) and sum(len(m[3]) for m in r) <= A.MAX_CONTEXTE, f"{l} : « {q[:70]} » : l'exemple ou la ligne utile est donné", [m[:2] for m in r])
r = [m for m in docs["fr"].morceaux if A.SOUS in m[1]]
rapport(len(r) > 15 and all("{" in m[3] for m in r) and not any("<form" in m[3] for d in docs.values() for m in d.morceaux), "exemples JSON : un paragraphe chacun, sous son titre ; pas le HTML", len(r))
rapport([docs["fr"].chercher(q, avant=J1)[0][1][:3] for q in ("comment installer l'assistant IA ?", "comment s'asseoir sur un banc ?")] == ["28.", "22."], "changer de sujet : la question d'avant ne prend pas le dessus")
bloc = re.findall(r"```json\n(.*?)```", (ROOT / "docs" / "fr" / "PROCEDURES_SIMPLES.md").read_text(encoding="utf-8").split("## 29. ")[1].split("\n## 30. ")[0], re.S)
rapport(len(bloc) == 6 and all(json.loads(b)["pos"] for b in bloc), "procédure 29 : six blocs JSON valides")
rapport(docs["fr"].chercher("xyzzy") == [] and docs["fr"].chercher("") == [], "question sans mot connu : aucun paragraphe")
rapport(all(len(m[3]) <= A.MAX_MORCEAU for d in docs.values() for m in d.morceaux), "aucun paragraphe trop long")
rapport(not any(m[0].startswith("MANU") and re.match(r"13\b", m[1]) for d in docs.values() for m in d.morceaux), "annexe des versions écartée")
rapport("Page Haut" in docs["fr"].fiche and "Page Up" in docs["en"].fiche and len(docs["fr"].fiche) < 4500, "fiche du visiteur lue")
for l, q, f in (("fr", "comment obtenir des objet GLB pour faire sa région web3d ?", "RESSOURCES_GLB.md"), ("fr", "où trouver des avatars gratuits ?", "RESSOURCES_GLB.md"), ("fr", "quels sites pour télécharger des modèles 3D ?", "RESSOURCES_GLB.md"), ("fr", "où trouver des OAR gratuits ?", "RESSOURCES_GLB.md"), ("en", "where can I download free OARs?", "GLB_RESOURCES.md"), ("en", "where can I get GLB objects for my region?", "GLB_RESOURCES.md"), ("en", "free avatars to download", "GLB_RESOURCES.md")):
    rapport(sum(m[0] == f for m in docs[l].chercher(q)[:4]) > 0, f"{l} : « {q} » mène aux ressources 3D", [m[:2] for m in docs[l].chercher(q)])
for l, q, a, f, t in (("fr", "pour les avatars en praticulier, quelles sont les ressources ?", "comment obtenir des objet GLB pour faire sa région web3d ?", "RESSOURCES_GLB.md", "3. "), ("fr", "pour les avatars en particulier, quelles sont les ressources ?", "comment obtenir des objet GLB pour faire sa région web3d ?", "RESSOURCES_GLB.md", "3. "), ("fr", "quelles sont les ressources ?", "", "RESSOURCES_GLB.md", "3. "),
                      ("en", "what about avatars in particular, which resources?", "where can I get GLB objects for my region?", "GLB_RESOURCES.md", "3. ")):      # 1.16.97 : document court donne en entier
    L = docs[l].chercher(q, avant=a)
    rapport(any(m[0] == f and m[1].startswith(t) for m in L) and sum(len(m[3]) for m in L) <= A.MAX_CONTEXTE, f"{l} : « {q} » : l'IA reçoit la liste des avatars", [m[:2] for m in L])
rapport(all(all(m in d.fiche for m in ("OpenSimulator", "Hypergrid", "Second Life", "GLB", "Blender")) for d in docs.values()), "fiche : ce que sont Web_3d, OpenSim et l'hypergrid")
rapport(all("github.com/Klaatou/Web_3d_demo" in d.fiche and "klaatou.github.io/Web_3d_demo" in d.fiche and "releases/latest" in d.fiche for d in docs.values()), "fiche : adresses de la démo et du téléchargement")
rapport(A.ancre("7.62 Icône « Réalisé avec Web_3d » (1.6.13)") == "762-icône--réalisé-avec-web_3d--1613" and A.ancre("4.1 Découper (`tools/glb2tiles.py`, v28)") == "41-découper-toolsglb2tilespy-v28", "ancres comme sur GitHub", A.ancre("7.62 Icône « Réalisé avec Web_3d » (1.6.13)"))

print("--- 2. page des scripts")
tmp = Path(tempfile.mkdtemp(prefix="assistant_"))
P = lambda *p: [list(x) for x in p]
res = [("Auto_Salone", [("Véhicules", 1, "Ferrari rouge", P((100, 50, 21), (10, 20, 21)), ["conduite"], [], "se conduit avec J"), ("Portes et parties mobiles au clic", 0, "Porte du hall", P((5, 5, 20)), ["door"], [], "")], "", ["Auto_Salone", 1, 128, 5, -128]),
       ("Lost City", [("Fumée, eau, feu (particules)", 0, "Grande cascade", P((1, 2, 3)), ["eau"], [], ""), ("Autres scripts", 3, "Réglage", P((0, 0, 0)), ["conf"], [], "")], "", ["Lost_City", 0, 0, 0, 0]),
       ("Sans site", [("Véhicules", 1, "Barque", P((1, 1, 1)), ["bateau"], [], "")], "", None)]
page = tmp / "scripts_oar.html"
page.write_text(S.page(res, "https://site.example/index.html"), encoding="utf-8")
sc = A.Scripts(str(page))
t, l = sc.chercher("Quelles régions ont des voitures à conduire ?", "fr")
rapport("Véhicules : 2 objets dans 1 régions" in t and "Auto_Salone (2" in t and "Sans site" not in t and [n for n, _ in l] == ["Auto_Salone"], "effet : régions du site seulement, nombre, lien", (t, l))
rapport(l and l[0][1] == "https://site.example/index.html?region=Auto_Salone/Auto_Salone#pos=78.0,17.0,31.0,0&look=78.0,16.0,28.0", "adresse devant l'objet, région tournée d'un quart de tour", l)
t, _ = sc.chercher("Quels scripts dans Lost City ?", "fr")
rapport("Lost City" in t and "Repris" in t and "Sans objet" not in t and "Auto_Salone" not in t, "région nommée : ses effets seulement", t)
t, l = sc.chercher("où est la cascade ?", "fr")
rapport("Grande cascade" in t and l and l[0][0] == "Lost City", "objet cherché par son nom", (t, l))
t, _ = sc.chercher("Which regions have vehicles?", "en")
rapport("2 objects in 1 regions" in t, "question en anglais", t)
rapport(sc.chercher("comment ouvrir une porte", "fr") == ("", []), "« comment ouvrir une porte » : la documentation, pas la liste")
rapport(A.Scripts().chercher("où est la cascade", "fr") == ("", []), "sans page des scripts : rien")

print("--- 3. les IA, dans l'ordre")
VU = []


class Fausse(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        VU.append((self.path.split("/")[1], self.headers.get("Authorization"), d))
        m = self.path.split("/")[1]
        code, texte = {"bon": (200, "<think>hum</think>**Appuyez** sur Début.\nSOURCES: 1, 99"), "vide": (200, "<think>sans fin"), "quota": (429, ""), "ferrari": (200, "Il y en a à Auto_Salone.\nSOURCES: 0"), "lent": (200, "ok"), "colle": (200, "Le cône apparaît. SOURCES: 1"), "cloture": (200, "Collez :\n```json\n{\"id\": \"a\"}\n```\nPuis F5.\nSOURCES: 0"), "phrase": (200, "Il y a deux sources : 3 radios et un mp3."), "jetons": (200, ""), "erreur": (200, ""), "refus": (401, ""), "traduit": (200, "How to add an image zone?"), "serbe": (200, "Serbian | Hello, which areas do you know?")}[m]
        if m == "lent": time.sleep(1.5)
        b = json.dumps({"error": {"code": 502, "message": "Provider returned error"}} if m == "erreur" else {"choices": [{"message": {"content": texte}, "finish_reason": "length" if m == "jetons" else "stop"}]}).encode()
        self.send_response(code); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)


ia_srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fausse); threading.Thread(target=ia_srv.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{ia_srv.server_port}/"
with socket.socket() as x: x.bind(("127.0.0.1", 0)); mort = x.getsockname()[1]
sv = lambda nom, m, **k: dict({"name": nom, "url": B + m + "/v1", "model": "m"}, **k)
regl = lambda services, **k: dict(A.DEFAUT, origins=["https://site.example"], services=services, **k)
ia = A.Assistant(regl([{"name": "Eteinte", "url": f"http://127.0.0.1:{mort}/v1"}, {"name": "ModeleNonRempli", "url": "https://ADRESSE/v1"}, sv("SansCle", "bon", key=""), sv("Quota", "quota", key="SECRET-Q"), sv("Vide", "vide"), sv("Bonne", "bon", key="SECRET-B", extra={"reasoning_effort": "low"})]), docs, sc)
r = ia.repondre("comment voler", "fr")
rapport(r and r["service"] == "Bonne" and r["answer"] == "Appuyez sur Début.", "relais jusqu'à la première IA qui répond ; réflexion, gras et ligne SOURCES ôtés", r)
rapport(r and len(r["sources"]) == 1 and r["sources"][0]["url"].startswith(A.DEPOT + "docs/fr/MANUEL.md#7"), "source : lien vers le paragraphe, numéro inventé ignoré", r)
rapport(r and not re.search(r"\d+\.\d+\.\d+", r["sources"][0]["title"]), "titre du lien sans numéros de version", r)
rapport([v[0] for v in VU] == ["quota", "vide", "bon"] and VU[-1][1] == "Bearer SECRET-B" and VU[-1][2]["reasoning_effort"] == "low", "une seule demande par IA, clé dans l'en-tête, réglage en plus transmis", [v[:2] for v in VU])
n = sum(len(m["content"]) for m in VU[-1][2]["messages"])
rapport(n < 12500, f"question complète : {n} caractères")
VU.clear(); ia.repondre("comment voler", "fr")
rapport([v[0] for v in VU] == ["bon"], "les IA en pause ne sont pas rappelées", [v[0] for v in VU])
j = A.Assistant(regl([sv("Un", "bon", perDay=1), sv("Deux", "bon")]), docs, sc)
rapport([j.repondre("voler", "fr")["service"] for _ in range(2)] == ["Un", "Deux"], "quota du jour atteint : la suivante")
rapport([A.langue_question(q, "fr") for q in ("how to put an opensim region on web3d ?", "comment voler", "guten tag", "radio")] == ["en", "fr", "", "fr"] and A.langue_question("Où mettre ma région ?", "en") == "fr", "langue de la documentation d'après la question")
r = [A.langue_question(q, d, docs) for q in ("Come aggiungere un'area immagine?", "¿Cómo añadir una zona de imagen?", "Wie füge ich ein Bild hinzu?", "Jak dodać strefę obrazu do regionu", "Как добавить картинку?") for d in ("fr", "en")]
rapport(r == [""] * 10, "autres langues reconnues", r)
r = [A.langue_question(q, q2, docs) for q, q2 in (("mettre des photos", "fr"), ("tuiles", "fr"), ("add a picture", "en"), ("portal", "en"), ("Quelles régions ont des voitures à conduire ?", "en"), ("Which regions have cars to drive?", "fr"))]
rapport(r == ["fr", "fr", "en", "en", "fr", "en"], "français et anglais : pas de traduction", r)
VU.clear(); r = A.Assistant(regl([sv("T", "traduit")]), docs, sc).repondre("Come aggiungere un'area immagine?", "fr")
rapport(len(VU) == 2 and "5.11" in VU[1][2]["messages"][1]["content"] and "Come aggiungere" in VU[1][2]["messages"][1]["content"] and r["answer"] == "How to add an image zone?", "question en italien : traduite pour la recherche, posée telle quelle à l'IA, le bon paragraphe trouvé", [v[2]["messages"][1]["content"][:80] for v in VU])
m = VU[1][2]["messages"][1]["content"]; rapport("LANGUAGE\nWrite your whole answer in the language of the QUESTION, whatever" in m and m.endswith("QUESTION\nCome aggiungere un'area immagine?"), "langue non nommee par l'IA : rappelee quand meme", m[-300:])
gk = {"region": "Zen", "presents": 1, "who": "Kla", "k": "k7", "private": False}; ia = A.Assistant(regl([sv("T", "serbe")]), docs, sc); ia.noter("fr", "et la mer ?", {"answer": "Bleue.", "service": "x"}, gk); VU.clear(); ia.repondre("Здраво, које области знаш?", "fr", guide=gk); m = VU[1][2]["messages"][1]["content"]
rapport("Toi : Bleue." not in m.split("LANGUAGE\n")[1] and "Write your whole answer in Serbian, in the Cyrillic alphabet, whatever" in m.split("CONVERSATION\n")[1] and m.endswith("QUESTION\nЗдраво, које области знаш?"), "question en serbe : langue et alphabet rappeles juste avant la question, apres la conversation en francais", m[-420:])
rapport([A.alphabet(x) for x in ("Здраво", "πώς", "飛び方", "voler", "")] == ["Cyrillic", "Greek", "", "", ""], "alphabets")
r = j.repondre("How do I put a radio in my region?", "fr")
rapport(r and "/docs/en/" in r["sources"][0]["url"], "question en anglais sur la page française : liens vers les documents anglais", r)
rapport(A.Assistant(regl([]), docs, sc).repondre("voler", "fr") is None, "aucune IA : aucune réponse")
r = A.Assistant(regl([sv("C", "colle")]), docs, sc).repondre("comment voler", "fr")
rapport(r["answer"] == "Le cône apparaît." and len(r["sources"]) == 1, "SOURCES collé à la dernière phrase : ôté, lien gardé", r)
r = A.Assistant(regl([sv("K", "cloture")]), docs, sc).repondre("comment voler", "fr")
rapport(r["answer"] == 'Collez :\n{"id": "a"}\nPuis F5.', "bloc JSON dans la réponse : gardé, sans les ```", r)
r = A.Assistant(regl([sv("P", "phrase")]), docs, sc).repondre("comment voler", "fr")
rapport(r["answer"] == "Il y a deux sources : 3 radios et un mp3.", "le mot « sources » dans une phrase : laissé", r)


def refus(d):
    try: return A.Service(d).demander([])
    except A.Refus as x: return str(x)


r = refus(sv("J", "jetons", extra={"max_tokens": 1234}))
rapport("1234" in r and "max_tokens" in r, "réponse vide faute de jetons : la raison est dite", r)
r = refus(sv("V", "vide")); rapport("réponse vide (stop)" in r, "autre réponse vide : la raison rendue par l'IA", r)
r = refus(sv("E", "erreur")); rapport("Provider returned error" in r, "erreur rendue avec un code 200 : son texte", r)
rapport("« key » absent" in refus(sv("R", "refus")) and "HTTP 401" in refus(sv("R", "refus", key="x")), "401 : champ key absent, ou clé refusée")
r = [A.Service({"name": "x", "url": u, **k}).pret() for u, k in (("https://api.groq.com/openai/v1", {}), ("https://openrouter.ai/api/v1", {}), ("https://openrouter.ai/api/v1", {"key": "x"}), ("http://127.0.0.1:3000/v1", {}))]
rapport(["key" in x for x in r] == [True, True, False, False] and r[2:] == ["", ""], "Groq et OpenRouter sans champ key : sautés ; une IA locale sans clé : essayée", r)
r = A.Assistant(regl([sv("F", "ferrari")]), docs, sc).repondre("quelles régions ont des voitures", "fr")
rapport([s["title"] for s in r["sources"]] == ["Auto_Salone"], "région citée dans la réponse : son lien", r)
j.preparer("et en vol ?", "fr", "comment prendre une voiture")
rapport("comment prendre une voiture" in j.preparer("et après ?", "fr", "comment prendre une voiture")[0][1]["content"], "question d'avant transmise")
# 1.17.6 : questions de Klaatou a Orbia : la liste des types de zones lui est donnee a lire, meme pour la suite de la question ; tous les types du programme y sont
G = {"region": "Zen", "presents": 1, "droits": {"import": True, "edit": True}}; Z1, Z2 = "salut orbia quelles sont les types de zone qu'on peut poser dans web3d ?", "je ne te demande pas de les poser mais leur liste pour quand je vais faire ma région, Orbia"
for l, q, av in (("fr", Z1, ""), ("fr", Z2, Z1), ("en", "hi Orbia, what kinds of zones can I place in web3d?", ""), ("en", "I am not asking you to place them, I want their list for my own region, Orbia", "hi Orbia, what kinds of zones can I place in web3d?")):
    m, ext, _ = j.preparer(q, l, av, guide=G); t = m[1]["content"].split("EXTRAITS" if l == "fr" else "EXTRACTS")
    rapport((av or any(("Liste des types de zones" if l == "fr" else "List of the types of zones") in x[3] for x in ext)) and ("projecteur" if l == "fr" else "spotlight") in t[0], f"{l} : « {q[:60]} » : la liste des zones est donnee a lire", [x[:2] for x in ext])
from importlib import import_module
sys.path.insert(0, str(ROOT / "dist")); T = import_module("glb2html").ZONE_TYPES; CLE = {"spawn": "arrival", "url": "link", "cast": "radio", "audio": "music"}
for f, u in (("fr/MANUEL.md", "**Liste des types de zones.**"), ("en/MANUAL.md", "**List of the types of zones.**")):
    p = (ROOT / "docs" / f).read_text(encoding="utf-8").split(u)[1].split("\n\n**")[0]; rapport(sorted(re.findall(r"^- \*\*[^*]+\*\* \(`(\w+)`\)", p, re.M)) == sorted(CLE.get(t, t) for t in T), f + " : la liste contient tous les types de zones du programme, et eux seuls", p[:200])
rapport([A.APPEL.sub(" ", x).strip() for x in ("Orbia, comment voler ?", "comment voler, Orbia ?", "comment installer Orbia ?", "comment faire venir Orbia chez moi")] == ["comment voler ?", "comment voler", "comment installer Orbia ?", "comment faire venir Orbia chez moi"], "son nom, quand on l'interpelle, n'est pas cherche ; quand on parle d'elle, si")

r = [(A.langue_question(q, d, docs)) for q, d in (("@Orbia comment tu vas ce matin ?", "fr"), ("ça va ?", "en"), ("bonne année Orbia", "fr"), ("how are you today", "fr"), ("Orbia, pourquoi tu clignotes bizarrement", "fr"))]
rapport(r == ["fr", "fr", "fr", "en", "fr"], "1.17.8 : politesses et phrases hors du sujet : le francais reste du francais", r)
print("--- 3 bis. la memoire d'Orbia (1.17.8)"); jl = tmp / "mem.jsonl"; quand = lambda s: time.strftime("%d/%m/%Y %H:%M:%S", time.localtime(time.time() - s)); JOUR = 86400
ligne = lambda s, q, a, **k: json.dumps(dict({"date": quand(s), "lang": "fr", "question": q, "service": "HAL", "answer": a, "who": "Kla", "region": "Zen"}, **k), ensure_ascii=False) + "\n"
jl.write_text(ligne(400 * JOUR, "comment voler ?", "Touche Début.") + "abîmée\n" + ligne(90 * JOUR, "secret vert", "Chut.", k="k1", private=True) + ligne(90 * JOUR, "autre", "Autre.", who="Bob", k="k2") + ligne(80 * JOUR, "bonjour", "Salut.", who="Visiteur#AB2C") + ligne(80 * JOUR, None, None, private=True)
              + "".join(ligne(30 * JOUR - i, "banale %d" % i, "Rien. " * 30, k="k1") for i in range(40)) + ligne(5 * JOUR, "perdu", None, k="k1") + ligne(60, "et la mer ?", "Bleue.", k="k1"), encoding="utf-8")
M = A.Memoire(str(jl)); qui = lambda **k: dict({"k": "k1", "who": "Kla", "private": False}, **k); lu = M.lire(qui())
rapport(len(lu[0]) == 1 and len(lu[1]) == 41 and lu[1][0][2] == "comment voler ?" and not any("secret" in x[2] for x in lu[1]), "journal relu : ancien echange retrouve par le pseudo, sans limite de date ; rien de prive en public", (lu[0], lu[1][:2]))
b = A.Memoire.bloc(lu, "rappelle-moi comment voler", "fr", 1500); rapport(len(b) < 1700 and "comment voler ?" in b and "banale 39" in b and b.endswith("CONVERSATION\nVisiteur : et la mer ?\nToi : Bleue."), "place comptee : la conversation, les plus recents, et celui qui parle du meme sujet", b)
rapport(A.Memoire.bloc(lu, "x", "fr", 0) == "" and A.Memoire.bloc(lu, "x", "fr", 60000).count("\n- ") == 41, "sans place : rien ; avec beaucoup de place : tout")
rapport(any("secret" in x[2] for x in M.lire(qui(private=True))[1]) and M.lire(qui(k="k9", who="Bob#AB2C")) == ([], []) and M.lire(qui(k="k3", who="Visiteur#AB2C")) == ([], []) and M.lire(qui(who="Visiteur#AB2C"))[1] == [], "prive en prive ; un autre navigateur : rien ; « Visiteur » : pas de souvenirs")
rapport([bool(A.SANS_PSEUDO.fullmatch(x)) for x in ("Visiteur#K3FZ", "VisiteurK3FZ", "visitor", "Besucher#ABCD", "", "Paul#K3FZ", "Visiteur du soir")] == [True] * 5 + [False] * 2, "qui n'a pas choisi de pseudo")
av = jl.read_text(encoding="utf-8"); M.oublier("k1", "Kla", "Atoll"); t = jl.read_text(encoding="utf-8"); M2 = A.Memoire(str(jl)); rapport(M.lire(qui(private=True)) == ([], []) == M2.lire(qui(private=True)) and t.startswith(av) and t[len(av):].count("\n") == 1 and '"forget": true' in t[len(av):] and M2.gens.keys() == M.gens.keys() and M.gens, "oublie : elle ne s'en sert plus, meme apres une relance ; le journal est entier, une ligne en plus", t[len(av):])
jl.write_text("", encoding="utf-8"); rapport(M.lire(qui(k="k2", who="Bob")) == ([], []), "journal vide a la main : elle oublie aussi")
ia = A.Assistant(regl([sv("Petite", "quota", key="x", memory=0), sv("Grande", "bon", memory=30000)]), docs, sc); G = {"region": "Zen", "presents": 1, "who": "Kla", "k": "k1", "private": False}; ia.noter("fr", "et la mer ?", {"answer": "Bleue.", "service": "x"}, G); VU.clear(); ia.repondre("comment voler", "fr", guide=G); c = [v[2]["messages"][1]["content"] for v in VU]
rapport("CONVERSATION" not in c[0] and "Toi : Bleue.\n\nQUESTION\ncomment voler" in c[1], "« memory » : chaque IA recoit ce qu'elle peut lire ; sans journal, la conversation tient quand meme", [x[-200:] for x in c]); print("        question d'Orbia, sans souvenirs :", sum(len(m["content"]) for m in VU[0][2]["messages"]), "caracteres")

print("--- 3 ter. ce qu'Orbia sait d'elle-meme (1.17.9)")
for lg, bloc, dit in (("fr", "INTERLOCUTEUR", "INTERLOCUTEUR donne aussi son pseudo, la date, l'heure et ta version"), ("en", "SPEAKER", "SPEAKER also gives his nickname, the date, the time and your version")):
    m = ia.preparer("quelle est ta version ?" if lg == "fr" else "what is your version?", lg, guide=dict(G, version="9.8.7 (01/01/2027)"))[0]
    rapport(dit in m[0]["content"] and "9.8.7 (01/01/2027)" in m[1]["content"].split(bloc + "\n")[1].split("\n")[0], lg + " : sa version lui est donnee, et la consigne lui dit de la repondre")
    rapport("ta version (" not in ia.preparer("x", lg)[0][0]["content"] and "your version (" not in ia.preparer("x", lg)[0][0]["content"], lg + " : rien de cela dans la page d'accueil")
rapport(not re.search(r"\b(?:let them be|if they ask|closer to them)\b", A.CONSIGNE_CHAT["en"]), "consigne anglaise : le visiteur est « he »")

print("--- 4. le serveur")
OUTIL = ROOT / "dist" / "assistant_server.py"
journal = tmp / "a.jsonl"


def lance(nom, reglage, relais=("--proxy-header", "X-Forwarded-For")):
    f = tmp / (nom + ".json"); f.write_text(json.dumps(reglage), encoding="utf-8")
    with socket.socket() as x: x.bind(("127.0.0.1", 0)); port = x.getsockname()[1]
    p = subprocess.Popen([sys.executable, str(OUTIL), "--config", str(f), "--docs", str(ROOT / "docs"), "--port", str(port), *relais], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    for _ in range(100):
        try: socket.create_connection(("127.0.0.1", port), 0.3).close(); break
        except OSError: time.sleep(0.1)
    return p, port


def dem(port, corps, origine="https://site.example", ip="1.2.3.4", methode="POST", chemin="/ask"):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
    c.request(methode, chemin, corps if isinstance(corps, (bytes, type(None))) else json.dumps(corps).encode(), {k: v for k, v in (("Origin", origine), ("X-Forwarded-For", ip), ("Content-Type", "application/json")) if v})
    r = c.getresponse(); b = r.read().decode(); c.close()
    return r.status, json.loads(b) if b else None, r.getheader("Access-Control-Allow-Origin")


base = {"origins": ["https://site.example/"], "services": [sv("Bonne", "bon", key="SECRET-B")], "scripts": "scripts_oar.html", "perVisitorPerDay": 2, "perDay": 5, "log": "a.jsonl"}
p, port = lance("un", base)
try:
    s, d, o = dem(port, {"question": "comment voler ?", "lang": "fr"})
    rapport(s == 200 and d["answer"] == "Appuyez sur Début." and o == "https://site.example", "question, réponse, origine autorisée", (s, d, o))
    rapport("SECRET" not in json.dumps(d), "aucune clé dans la réponse")
    rapport(dem(port, {"question": "x"}, origine="https://autre.example")[::2] == (403, None) and dem(port, {"question": "x"}, origine="")[0] == 403, "autre site ou sans origine : refusé")
    rapport(dem(port, None, origine="http://localhost:8000", methode="GET", chemin="/health")[2] == "http://localhost:8000" and dem(port, {"question": "x"}, origine="http://localhost.autre.example")[0] == 403, "page ouverte sur la même machine : acceptée")
    rapport(dem(port, None, methode="OPTIONS")[0] == 204 and dem(port, None, methode="OPTIONS", origine="https://autre.example")[0] == 403, "demande préalable du navigateur")
    rapport(dem(port, {"question": "x" * 301})[:2] == (413, {"error": "long"}) and dem(port, b"x" * 5000)[0] == 413, "question trop longue")
    rapport([dem(port, c)[0] for c in (b"{", b"[]", {"question": 3}, {"question": "  "})] == [400] * 4, "demandes mal formées")
    rapport(dem(port, {"question": "a b"}, ip="9.9.9.9, 1.2.3.4")[0] == 200 and dem(port, {"question": "voler"})[:2] == (429, {"error": "quota"}), "limite par visiteur ; en-tête complété par le visiteur sans effet")
    rapport([dem(port, {"question": "voler"}, ip=i)[0] for i in ("2001:db8::1", "2001:db8::2", "2001:db8::3")] == [200, 200, 429], "IPv6 comptée par préfixe")
    rapport([dem(port, {"question": "voler"}, ip=i)[0] for i in ("5.5.5.5", "6.6.6.6")] == [200, 429], "limite du jour pour tout le site")
    rapport([dem(port, {"question": "voler"}, origine="http://localhost:8010", ip="")[0] for _ in range(3)] == [200] * 3 and dem(port, {"question": "voler"}, origine="http://localhost:8010")[0] == 429, "avec un relais : seuls les essais faits sans passer par lui ne comptent pas")
    s, d, _ = dem(port, None, methode="GET", chemin="/health")
    rapport(s == 200 and d["ok"] is True and re.match(r"\d+\.\d+\.\d+ ", d["version"]), "/health", d)
    t = journal.read_text(encoding="utf-8")
    rapport("comment voler" in t and "1.2.3.4" not in t and "SECRET" not in t, "journal : questions, sans adresse IP ni clé")
finally:
    p.terminate(); sortie = p.communicate()[0].decode("utf-8", "replace")
rapport("SECRET" not in sortie and "3 régions, 5 objets" in sortie, "console : bilan, aucune clé", sortie)
p, port = lance("deux", dict(base, services=[sv("Q", "quota")], perVisitorPerDay=1))
try:
    rapport([dem(port, {"question": "voler"})[:2] for _ in range(2)] == [(503, {"error": "down"})] * 2, "aucune IA : le dire, sans compter la question")
finally:
    p.terminate(); p.communicate()
p, port = lance("trois", dict(base, services=[sv("L", "lent")], maxWaiting=1, perVisitorPerDay=9))
try:
    out = []; th = threading.Thread(target=lambda: out.append(dem(port, {"question": "voler"})[0])); th.start(); time.sleep(0.6)
    rapport(dem(port, {"question": "voler"})[:2] == (503, {"error": "busy"}), "trop de questions en même temps : occupé"); th.join(); rapport(out == [200], "la première aboutit", out)
finally:
    p.terminate(); p.communicate()

p, port = lance("quatre", dict(base, perVisitorPerDay=1), ())
try:
    rapport([dem(port, {"question": "voler"}, origine="http://localhost:8010")[0] for _ in range(3)] == [200] * 3 and [dem(port, {"question": "voler"})[0] for _ in range(2)] == [200, 429], "essais sur la même machine, sans relais : non comptés ; le site, si")
finally:
    p.terminate(); p.communicate()

print("--- 5. relance dans la même fenêtre")
import shutil
rel = tmp / "relance"; (rel / "depot").mkdir(parents=True)
shutil.copytree(ROOT / "docs", rel / "depot" / "docs"); [shutil.copy(ROOT / n, rel / "depot" / n) for n in ("README.md", "README.fr.md")]
prog, regl2, doc = rel / "assistant_server.py", rel / "assistant.json", rel / "depot" / "docs" / "fr" / "GUIDE.md"
shutil.copy(OUTIL, prog); d2 = dict(base, log="", scripts="", perVisitorPerDay=4); regl2.write_text(json.dumps(d2), encoding="utf-8")
with socket.socket() as x: x.bind(("127.0.0.1", 0)); port = x.getsockname()[1]
lignes = []
maitre = None
try:
    import pty
    maitre, esclave = pty.openpty()      # une vraie console, pour la touche r (Linux, macOS)
except ImportError:
    pass
p = subprocess.Popen([sys.executable, str(prog), "--config", str(regl2), "--docs", str(rel / "depot" / "docs"), "--port", str(port), "--proxy-header", "X-Forwarded-For"], stdin=esclave if maitre else subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
threading.Thread(target=lambda: [lignes.append(l.decode("utf-8", "replace").rstrip()) for l in p.stdout], daemon=True).start()
nb = lambda mot: sum(mot in l for l in lignes)


def attend(mot, n, s=25):
    f = time.time() + s
    while nb(mot) < n and time.time() < f: time.sleep(0.1)
    return nb(mot) >= n


try:
    rapport(attend("Assistant prêt", 1), "démarre", lignes)
    dem(port, {"question": "voler"}); dem(port, {"question": "voler"})
    avant = [l for l in lignes if "paragraphes" in l][-1]
    os.utime(doc); prog.write_bytes(prog.read_bytes()); time.sleep(10)
    rapport(nb("Relance") == 0, "fichiers réécrits à l'identique (build) : pas de relance", lignes)
    doc.write_text(doc.read_text(encoding="utf-8") + "\n## 99. Zygomorphe\n\nLe zygomorphe se pose ici.\n", encoding="utf-8")
    rapport(attend("Assistant prêt", 2) and [l for l in lignes if "paragraphes" in l][-1] != avant, "document changé : relancé, documents relus", lignes)
    rapport([dem(port, {"question": "voler"})[0] for _ in range(3)] == [200, 200, 429], "les limites du jour ne repartent pas de zéro")
    regl2.write_text("{ rate", encoding="utf-8")
    rapport(attend("Pas de relance", 1) and dem(port, None, methode="GET", chemin="/health")[0] == 200, "réglage cassé : l'ancien continue, et le dit", lignes)
    regl2.write_text(json.dumps(dict(d2, perVisitorPerDay=5)), encoding="utf-8")
    rapport(attend("Assistant prêt", 3) and [dem(port, {"question": "voler"})[0] for _ in range(2)] == [200, 429], "réglage réparé : relancé avec lui", lignes)
    bon = prog.read_text(encoding="utf-8")
    prog.write_text(bon + "\nraise RuntimeError('casse')\n", encoding="utf-8")
    rapport(attend("RuntimeError: casse", 1) and p.poll() is None, "programme cassé : l'ancien continue", lignes)
    prog.write_text(re.sub(r'^VERSION = ".*"', 'VERSION = "9.9.9 (01/01/2030)"', bon, flags=re.M), encoding="utf-8")
    rapport(attend("9.9.9", 1) and dem(port, None, methode="GET", chemin="/health")[1]["version"].startswith("9.9.9"), "nouveau programme : c'est lui qui tourne", lignes[-4:])
    regl2.write_text(json.dumps(dict(d2, services=[sv("L", "lent")], perVisitorPerDay=99, perDay=99)), encoding="utf-8")
    rapport(attend("Assistant prêt", 5), "relancé", lignes[-3:])
    if maitre:
        out = []; th = threading.Thread(target=lambda: out.append(dem(port, {"question": "voler"})[0])); th.start(); time.sleep(0.5)
        os.write(maitre, b"r\n")
        rapport(attend("Assistant prêt", 6), "r puis Entrée : relancé", lignes[-4:])
        th.join(); rapport(out == [200], "la réponse en cours aboutit", out)
        os.write(maitre, b"r\n"); rapport(attend("Assistant prêt", 7), "une seconde fois", lignes[-4:])
    rapport(p.poll() is None and dem(port, None, methode="GET", chemin="/health")[0] == 200, "toujours le même processus")
finally:
    p.terminate(); p.wait()

print("--- 6. la carte des mondes")
site = tmp / "site"; site.mkdir()
with socket.socket() as x: x.bind(("127.0.0.1", 0)); pp = x.getsockname()[1]
FICHES = [("Vieux Port", "vieux_port", "Ada Nord (Studio Nord)", ["Urban"], "Un port avec une marina et un phare."), ("Castle", "castle", "Studio Nord", ["Castle"], "Un donjon."), ("Autumn Castle", "autumn_castle", "Ada-Nord", ["Castle"], ""), ("Lagon", "lagon", "Bo Sud / Atelier 9", ["Island", "To Check"], "Une plage."),
          ("Jardin de Bo", "jardin", "Bo Sud and Ada Nord", ["Nature"], ""), ("Sans Nom", "sans_nom", "", ["Urban"], ""), ("Muette", "muette", "", [], "")]
(site / "regions.json").write_text(json.dumps({"showUrl": False, "regions": [{"name": n, "url": f"index.html?region={d.title()}/{d}", "room": d, "spawn": "quai" if d == "lagon" else "", "presence": f"ws://127.0.0.1:{mort if d == 'muette' else pp}"} for n, d, *_ in FICHES] + [{"name": "Piege", "url": "javascript:alert(1)"}, {"name": 3}, 5]}), encoding="utf-8")
(site / "categories.json").write_text(json.dumps({"version": 1, "regions": {d: {"cat": c, "by": b, "desc": {"fr": t, "en": ""}} for _, d, b, c, t in FICHES}}), encoding="utf-8")
pres = subprocess.Popen([sys.executable, str(ROOT / "dist" / "presence_server.py"), "--host", "127.0.0.1", "--port", str(pp)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    for _ in range(100):
        try: socket.create_connection(("127.0.0.1", pp), 0.3).close(); break
        except OSError: time.sleep(0.1)
    c = A.lire_carte(str(site), ["https://site.example"]); q = lambda s, l="fr": c.chercher(s, l)
    rapport(c and len(c.regions) == 7 and c.regions[3]["url"] == "https://site.example/index.html?region=Lagon/lagon#spawn=quai", "carte lue ; fiches fausses et adresses interdites ecartees", c and c.regions)
    t, l = q("Quelles régions a faites Ada Nord ?")
    rapport("Studio Nord" in t and " : 4\n" in t and all(n in t for n in ("Vieux Port", "Castle", "Autumn Castle", "Jardin de Bo")) and "Lagon" not in t, "createur ecrit de quatre facons : toutes ses regions", t)
    t, l = q("Qui a créé Autumn Castle ?"); rapport("Autumn Castle | créateur : Ada-Nord" in t and "description : non renseignée" in t and "\nCastle |" not in t, "region nommee : sa fiche seule, manque dit", t)
    t, l = q("Avez-vous des châteaux ?"); rapport("Châteaux : 2" in t and [n for n, _ in l] == ["Castle", "Autumn Castle", "Carte des mondes"], "categorie : nombre, noms, liens", (t, l))
    t, _ = q("une région avec une marina"); rapport("marina : 1" in t and "Vieux Port |" in t, "mot d'une description", t)
    t, _ = q("Quels sont les créateurs ?"); rapport("Bo Sud / Atelier 9 (2)" in t and "sans créateur renseigné : 2" in t, "liste des createurs", t)
    T = [q(s, l)[0] for s, l in (("quelles régions connais-tu ?", "fr"), ("Bonjour Orbia, quels endroits connaissez-vous ?", "fr"), ("Hello, which areas do you know?", "en"), ("what places are there?", "en"), ("tu as bien accès a la carte toi meme ! pourquoi tu ne réponds pas ?", "fr"), ("pourquoi ne peux tu pas me donner la liste des régions ?", "fr"), ("donne-moi la liste des régions", "fr"), ("why can't you give me the full list of regions?", "en"), ("c'est parce qu'il y a trop de régions a afficher ?", "fr"), ("POURQUOI NE peux tu pas afficher la liste des régions ici ???????", "fr"), ("c'est donc bien une question de taille de cette liste ?!", "fr"))] + [c.chercher("et bien c'est une question de quoi ?!", "fr", "c'est parce qu'il y a trop de régions a afficher ?")[0]]; rapport(all("7 r" in t and ("trop longue" in t or "too long" in t) and ("hasard" in t or "random" in t) for t in T), "« quelles regions connais-tu ? » : toute la carte et quelques exemples", T)
    T = [q(s, l)[0] for s, l in (("quelles zones existent ?", "fr"), ("what is a region?", "en"), ("quelles sont les touches pour voler ?", "fr"), ("pourquoi ma région est vide ?", "fr"), ("comment mettre ma région sur la carte ?", "fr"), ("et bien c'est une question de quoi ?!", "fr"))] + [c.chercher("et pour voler ?", "fr", "quelles régions connais-tu ?")[0]]; rapport(T == [""] * 7, "et ces questions-la restent a la documentation", T)
    t, _ = q("Combien de régions ?"); rapport("7 régions" in t and "Ville 2" in t and "À classer 1" in t, "comptes", t)
    sf = A.Carte("https://s/", {"regions": [{"name": n, "url": "index.html?region=" + n} for n in ("Orbite", "Lagon")]}, {"regions": {"orbite": {"cat": ["Sci-Fi"]}, "lagon": {"cat": ["Island"]}}})
    r = [sf.chercher(x, l)[0] for x, l in (("combien y a t il de région de SF dans la grille ?", "fr"), ("des régions SF ?", "fr"), ("how many SF regions?", "en"))]; rapport("Science-fiction : 1" in r[0] and "Science-fiction : 1" in r[1] and "Sci-Fi: 1" in r[2], "« SF » : la catégorie Science-fiction", r)
    t, _ = q("How many regions by Bo Sud?", "en"); rapport("created by" in t and ": 2\n" in t, "en anglais", t)
    # 1.16.91 : nom mal ecrit, « en ligne », suite de conversation, en francais et en anglais
    d = lambda s, l, av="": c.chercher(s, l, av)[0]
    for l, faux, ligne, qui, suite, chateaux, un, par in (("fr", "combien de regions de ada nort sont en ligne", "quelles régions sont en ligne ?", "qui est en ligne ?", "si elles sont sur la carte, elles sont en ligne !", "et ses châteaux ?", "les régions de Nord", "créées par"),
                                                          ("en", "how many regions by ada nort are online", "which regions are online?", "who is online?", "if they are on the map, they are online!", "does she have castles?", "regions by Nord", "created by")):
        t = d(faux, l); rapport(par in t and re.search(r" ?: 4\n", t) and "ada nort" in t and not re.search("En ce moment|Right now|ne répond|does not answer", t), l + " : nom mal ecrit, regions en ligne = sur la carte", t)
        rapport(re.search("Ville 2|Urban 2", d(ligne, l)) and re.search("ne répond pas|does not answer", d(qui, l)), l + " : regions en ligne, ou visiteurs en ligne", (d(ligne, l), d(qui, l)))
        t = d(suite, l, faux); rapport(re.search(r" ?: 4\n", t), l + " : « elles » reprend le createur d'avant", t)
        t = d(chateaux, l, faux); rapport(re.search(r"(Châteaux|Castle) ?: 2", t), l + " : ses chateaux", t)
        rapport(par in d(un, l), l + " : un seul mot du nom", d(un, l))
    rapport("Bo Sud" in d("qui l'a créé ?", "fr", "parle-moi de Lagon") and "Bo Sud" in d("who made it?", "en", "tell me about Lagon"), "« qui l'a cree ? » : la region d'avant")
    rapport(d("comment poser une zone ?", "fr", "les régions de Ada Nord") == "" and "Ada" not in d("quelles sont les catégories ?", "fr", "les régions de Ada Nord"), "nouvelle question : le createur d'avant est oublie")
    rapport([q(s) for s in ("comment convertir mon OAR en GLB ?", "comment voler ?", "comment être créateur ?", "comment mettre une radio dans ma région ?", "Comment exporter un castle ?")] == [("", [])] * 5, "questions de documentation : pas de carte")
    t, _ = q("où aller pour voir du monde ?"); rapport("ne répond pas" in t and "pour une partie" not in t and "personne" not in t, "personne en vue et un serveur muet : inconnu, pas « personne »", t)

    async def visiteurs():
        import asyncio, websockets
        ws = []
        for i, salon in enumerate(("lagon", "lagon", "castle")):
            w = await websockets.connect(f"ws://127.0.0.1:{pp}"); await w.send(json.dumps({"t": "hello", "room": salon, "name": f"v{i}", "uid": str(i) * 20})); await w.recv(); ws.append(w)
        c.compte = (0.0, {}, set()); r = await asyncio.get_running_loop().run_in_executor(None, lambda: [q("où aller pour voir du monde ?"), q("il y a quelqu'un sur Lagon ?"), q("Where are the people?", "en")])
        for w in ws: await w.close()
        return r
    import asyncio
    (t, l), (t2, _), (t3, _) = asyncio.run(visiteurs())
    rapport("en tout : 3 ; régions occupées : 2" in t and t.index("Lagon : 2") < t.index("Castle : 1") and [n for n, _ in l][:2] == ["Lagon", "Castle"] and "v0" not in t, "du monde : la plus frequentee d'abord, sans pseudo", (t, l))
    rapport("en tout : 2" in t2 and "Castle" not in t2 and "2 visitors" in t3, "une seule region, puis en anglais", (t2, t3))
    t0 = time.time(); q("où y a-t-il du monde ?"); rapport(time.time() - t0 < 0.2, "releve garde quelques secondes")
    ia, gk = A.Assistant(regl([sv("B", "bon")]), docs, sc, c), {"region": "Lagon", "presents": 1, "who": "Kla", "k": "k8", "private": False}
    for l, x, hors, ens in (("fr", "combien de langues principales existe-t-il dans le monde ?", "pas ton sujet", "ENSEMBLE : la carte du site compte 7 régions, de "), ("en", "how do I cook rice?", "not your subject", "OVERVIEW: the map of the site has 7 regions, by ")):
        g, p = ia.preparer(x, l, guide=gk)[0], ia.preparer(x, l)[0]
        rapport(hors not in g[0]["content"].replace("ce n'est pas ton sujet, même", "").replace("it is not your subject, even", "") and A.SUR_TOUT[l] in g[0]["content"] and ens in g[1]["content"] and hors in p[0]["content"] and A.SUR_TOUT[l] not in p[0]["content"] and "ENSEMBLE" not in p[1]["content"] and "OVERVIEW:" not in p[1]["content"], l + " : Orbia parle de tout, et sait toujours ce que contient la carte ; la page d'accueil garde sa limite", g[1]["content"][-500:])
    rapport(all(A.CONSIGNE[l].count(A.HORS_SUJET[l]) == 1 for l in ("fr", "en")) and "ENSEMBLE :" not in ia.preparer("Avez-vous des châteaux ?", "fr", guide=gk)[0][1]["content"], "question sur la carte : la carte, sans la ligne d'ensemble")
    T = [c.chercher(x, l)[0] for x, l in (("combien de langues principales existe t il dans le monde ?", "fr"), ("how many languages are there in the world?", "en"), ("quel est le meilleur fromage ?", "fr"), ("combien y a-t-il de planètes ?", "fr"))]; rapport(T == [""] * 4, "questions generales : la carte ne s'en mele pas", T)
    T = [c.chercher(x, l)[0] for x, l in (("combien de mondes ?", "fr"), ("combien de régions existe-t-il ?", "fr"), ("propose-moi un endroit", "fr"), ("conseille-moi une visite", "fr"), ("quelque chose de joli à voir", "fr"), ("combien de créateurs ?", "fr"))]; rapport(all("7 régions" in x for x in T), "et celles sur la carte la recoivent toujours", T)
    VU.clear(); A.Assistant(regl([sv("B", "bon")]), docs, sc, c).repondre("Avez-vous des châteaux ?", "fr"); m = VU[-1][2]["messages"][1]["content"]
    rapport("CARTE des régions du site" in m and "Châteaux : 2" in m and len(m) < 13000, "la carte est donnee a l'IA", m[-300:])
    a = A.Assistant(regl([sv("B", "bon")]), docs, sc, c)
    a.services = [type("S", (), {"nom": "S", "demander": lambda s, m, attente=0: "Il y a Autumn Castle et Lagon ; voyez la carte des mondes.\nSOURCES: 0"})()]
    r = a.repondre("Avez-vous des châteaux ou un lagon ?", "fr"); rapport([s["title"] for s in r["sources"]] == ["Autumn Castle", "Lagon", "Carte des mondes"], "liens dans l'ordre de la reponse ; « Castle » dans « Autumn Castle » n'est pas cite", r)
    # 1.16.92 : question generale, reponse de l'IA signalee par le programme
    dit = lambda t, l="fr", q="C'est quoi l'hypergrid ?": (setattr(a, "services", [type("S", (), {"nom": "S", "demander": lambda s, m, attente=0: t})()]), a.repondre(q, l))[1]
    for t in ("Un lien entre grilles.\nSOURCES: GENERAL", "Un lien entre grilles. SOURCES: GÉNÉRAL", "Un lien entre grilles.\n**SOURCES: general**"):
        r = dit(t); rapport(r["answer"] == "Un lien entre grilles.\n\n" + A.GENERALE["fr"] and r["sources"] == [], "reponse generale : signalee, sans lien", r)
    r = dit("A link between grids.\nSOURCES: GENERAL", "en", "What is the hypergrid?"); rapport(r["answer"].endswith(A.GENERALE["en"]), "en anglais", r)
    r = dit("L'hypergrid est une option d'OpenSim qui permet à un avatar de passer d'une grille à une autre. Second Life n'en fait pas partie.\nSOURCES: GENERAL"); rapport(A.GENERALE["fr"] not in r["answer"], "reponse tiree de la fiche, dite generale a tort : pas signalee", r)
    r = dit("OpenSim est un logiciel libre qui permet de créer et d'héberger des mondes virtuels 3D, souvent utilisés pour des expériences sociales, éducatives ou de jeu. Il fonctionne sur le principe de l'hypergrid, un réseau de mondes interconnectés où les avatars peuvent se téléporter. C'est l'alternative open source à Second Life, offrant aux créateurs la liberté de personnaliser leurs environnements.\nSOURCES: GENERAL"); rapport(A.GENERALE["fr"] in r["answer"], "reponse vraiment generale : signalee", r)
    r = dit("En général, on vole avec Début.\nSOURCES: 0"); rapport(A.GENERALE["fr"] not in r["answer"], "« general » dans la phrase : pas signale", r)
    rapport(A.lire_carte(str(tmp / "absent"), []) is None and A.lire_carte("", ["https://ADRESSE_DU_SITE"]) is None and A.Carte().chercher("combien de régions ?", "fr") == ("", []), "pas de carte : rien, sans erreur")
    # 1.17.39 : carte relue : ses nombres ne s'affichent que si elle a change
    dits, vrai = [], A.dire; A.dire = dits.append; lue = lambda: A.lire_carte(str(site), ["https://site.example"]); g = type("G", (), {"carte": lue()})()
    try:
        A.carte_neuve(g, lue()); n0 = len(dits); texte = (site / "categories.json").read_text(encoding="utf-8"); j = json.loads(texte); k = next(iter(j["regions"])); j["regions"][k]["cat"] = ["Nouvelle"]
        (site / "categories.json").write_text(json.dumps(j), encoding="utf-8"); c2 = lue(); A.carte_neuve(g, c2); A.carte_neuve(g, lue()); (site / "categories.json").write_text(texte, encoding="utf-8")
    finally:
        A.dire = vrai
    rapport(n0 == 0 and len(dits) == 1 and "7" in dits[0] and g.carte.regions == c2.regions, "1.17.39 : carte changee : une ligne avec les nombres ; inchangee : rien", dits)
    (site / "categories.json").unlink(); s = A.lire_carte(str(site), ["https://site.example"]); rapport(s and "7 régions, 0 créateurs" in s.chercher("combien de régions ?", "fr")[0], "sans categories.json : les noms seulement")
finally:
    pres.terminate(); pres.wait()

print("--- 7. la ligne de commande")
run = lambda *a: subprocess.run([sys.executable, str(OUTIL), *a], capture_output=True, stdin=subprocess.DEVNULL, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
r = run("--config", str(tmp / "un.json"), "--docs", str(ROOT / "docs"), "--check"); s = r.stdout.decode("utf-8")
rapport(r.returncode == 0 and "[OK]    Bonne" in s and "1 IA sur 1" in s, "--check", s)
r = run("--config", str(tmp / "un.json"), "--docs", str(ROOT / "docs"), "--question", "comment voler"); s = r.stdout.decode("utf-8")
rapport(r.returncode == 0 and "Appuyez sur Début." in s and "MANUEL.md#" in s, "--question", s)
r = run("--config", str(tmp / "rien.json"))
rapport(r.returncode == 1 and "introuvable" in r.stderr.decode("utf-8"), "réglage absent : message clair", r.stderr)
m = json.loads((ROOT / "docs" / "samples" / "assistant.sample.json").read_text(encoding="utf-8"))
rapport(set(m) == set(A.DEFAUT) and all(not s.get("key") for s in m["services"]) and all(A.Service(s).pret() for s in m["services"]), "modèle de réglage : toutes les clés, aucune IA utilisable avant d'être remplie")
rapport(json.loads((ROOT / "docs" / "samples" / "assistant.sample.json").read_text(encoding="utf-8"))["origins"] == ["https://ADRESSE_DU_SITE"], "modèle : aucune adresse réelle")

print("\nRÉSULTAT :", "tout est passé" if not bad else f"ÉCHEC ({bad})")
sys.exit(1 if bad else 0)
