#!/usr/bin/env python3
"""Tests 1.16.11 : tools/laisse_de_cote.py, liste de ce que la conversion d'un OAR laisse de cote. Ni convoar ni navigateur.

OAR fabrique : teleporteur (destination dans le script, dans une carte et dans la description), lien, diaporama, danse, vendeur, porte (non citee), fonction en commentaire (non citee), parcelle
avec sa radio, objet illisible, archive abimee ; page HTML et CSV ; noms qui contiennent du HTML ou une formule de tableur.
Lancer : python tests/laisse_de_cote.py"""
import csv, io, sys, tarfile
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h37 import *
import h37

TP = 'default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), "grille.exemple.org:8002:Atoll", <1,2,3>, <0,0,0>); } }'
CARTE = 'default { touch_start(integer n) { osTeleportAgent(llDetectedKey(0), cible, <1,2,3>, <0,0,0>); } }'
LIEN = 'default { touch_start(integer n) { llLoadURL(llDetectedKey(0), "Voir", "https://exemple.org/page?a=1&b=2"); } }  // voir http://creativecommons.org/licenses/by/4.0/'
DIAPO = 'default { state_entry() { llSetTimerEvent(5); } timer() { llSetTexture(llGetInventoryName(0, i++), 0); } }'
DANSE = 'default { run_time_permissions(integer p) { llStartAnimation("danse 1"); } }'
VEND = 'default { touch_start(integer n) { llGiveInventory(llDetectedKey(0), "Cadeau"); } }'
PORTE = 'default { touch_start(integer n) { llSetRot(ZERO_ROTATION); } }'
COMM = '// llLoadURL(k, "x", "https://exemple.org/non");\n/* osNpcCreate( */ default { state_entry() { llSay(0, "http://pas-un-commentaire // ici"); } }'


MENU = 'default { touch_start(integer n) { llDialog(llDetectedKey(0), "Choisir la couleur du mur", ["Rouge"], -5); } }'
LAMPE = 'default { touch_start(integer n) { llPlaySound("Clic", 1.0); llSetPrimitiveParams([PRIM_POINT_LIGHT, TRUE, <1,1,1>, 1.0, 10.0, 0.5]); } }'
PORTE2 = 'default { touch_start(integer n) { llPlaySound("Grince", 1.0); llSetRot(ZERO_ROTATION); } }'


def oar(path):
    def met(nom, b):
        i = tarfile.TarInfo(nom); i.size = len(b); t.addfile(i, io.BytesIO(b))
    v = lambda n, a: "<%s>%s</%s>" % (n, "".join("<%s>%s</%s>" % (c, x, c) for c, x in zip("XYZW", a)), n)
    k = 0
    with tarfile.open(path, "w:gz") as t:
        def objet(nom, script, inv=(), desc=""):
            nonlocal k
            k += 1; u, a = "%08d-0000-4000-8000-000000000001" % k, "%08d-0000-4000-8000-000000000002" % k
            met("assets/%s_script.lsl" % a, script.encode())
            it = "".join("<TaskInventoryItem><AssetID><UUID>%s</UUID></AssetID><ItemID><UUID>%s</UUID></ItemID><InvType>0</InvType><Name>%s</Name><Type>%d</Type></TaskInventoryItem>" % (x, x, n, ty) for n, x, ty in [("s", a, 10)] + list(inv))
            met("objects/o_%d__%s.xml" % (k, u), ("<SceneObjectGroup><RootPart><SceneObjectPart><UUID><UUID>%s</UUID></UUID><Name>%s</Name><Description>%s</Description><TaskInventory>%s</TaskInventory><LinkNum>0</LinkNum>%s%s%s%s</SceneObjectPart></RootPart><OtherParts /></SceneObjectGroup>" % (
                u, nom, desc, it, v("GroupPosition", (20 + k, 40, 25)), v("OffsetPosition", (0, 0, 0)), v("RotationOffset", (0, 0, 0, 1)), v("Scale", (1, 1, 1)))).encode())
        n1, n2, c1 = "10000000-0000-4000-8000-00000000000a", "10000000-0000-4000-8000-00000000000b", "20000000-0000-4000-8000-00000000000c"
        met("assets/%s_notecard.txt" % c1, b"Linden text version 2\n{\nLLEmbeddedItems version 1\n{\ncount 0\n}\nText length 36\nautre.exemple.org:9000:Vallee\nbla bla\n}\n\0")
        objet("Portail", TP); objet("Portail a carte", CARTE, [("config", c1, 7)], "troisieme.exemple.org:8002:Lac")
        objet("Panneau &lt;b&gt;gras&lt;/b&gt;", LIEN); objet("Cadre", DIAPO, [("photo 1", n1, 0), ("photo 2", n2, 0)]); objet("Cadre vide", DIAPO)
        objet("Boule", DANSE, [("danse 1", n1, 20)]); objet("Boule", DANSE, [("danse 1", n1, 20)]); objet("=Vendeur", VEND, [("Cadeau", n1, 6)]); objet("Porte", PORTE); objet("Muet", COMM); objet("Mur", MENU); objet("Lampe", LAMPE, [("Clic", n1, 1)]); objet("Porte sonore", PORTE2)
        met("objects/casse__x.xml", b"<SceneObjectGroup><TaskInventoryItem>"); met("landdata/a.xml", b"<LandData><Name>Plage</Name><MusicURL>http://radio.exemple.org:8000/</MusicURL><MediaURL></MediaURL></LandData>")


src = tmp / "oars"; (src / "sous").mkdir(parents=True); oar(src / "Atoll.oar"); (src / "sous" / "Abime.oar").write_bytes(b"pas une archive")
r = subprocess.run([sys.executable, str(ROOT / "tools" / "laisse_de_cote.py"), str(src), "--sortie", str(tmp / "liste.html")], stdin=subprocess.DEVNULL, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8")); s = (r.stdout + r.stderr).decode("utf-8", "replace")
rapport(r.returncode == 0 and "Abime : ILLISIBLE" in s, "OAR abime : dit, sans arreter la liste", s)
L = list(csv.reader(open(tmp / "liste.csv", encoding="utf-8-sig", newline=""), delimiter=";"))[1:]; par = {x[2]: x for x in L}
rapport(par.get("Portail", [""] * 6)[4] == "grille.exemple.org:8002:Atoll" and par["Portail"][3] == "21, 40, 25", "teleporteur : destination et place", par.get("Portail"))
rapport("autre.exemple.org:9000:Vallee" in par["Portail a carte"][4] and "troisieme.exemple.org:8002:Lac" in par["Portail a carte"][4], "destination lue dans une carte et dans la description", par.get("Portail a carte"))
x = par.get("Panneau <b>gras</b>"); rapport(x and x[4] == "https://exemple.org/page?a=1&b=2", "lien : adresse, sans celle de la licence", x)
rapport(par.get("Cadre", [""] * 6)[4] == "photo 1 | photo 2" and "Cadre vide" not in par, "diaporama : noms des images ; pas d'image : rien", par.get("Cadre"))
rapport(par.get("Boule", [""] * 6)[3].count("|") == 1, "deux objets pareils : une ligne, deux places", par.get("Boule"))
rapport("'=Vendeur" in par, "un nom ne devient pas une formule de tableur", list(par))
rapport("Porte" not in par and "Muet" not in par, "porte et fonctions en commentaire : pas citees", list(par))
rapport(par.get("Mur", [""] * 6)[1] == "Menus au clic" and "Choisir la couleur du mur" in par["Mur"][4], "menu au clic", par.get("Mur"))
rapport(par.get("Lampe", [""] * 6)[4] == "bruit | lumière allumée ou éteinte | Clic" and "Porte sonore" not in par, "objet qui reagit au clic : ce qui change ; une porte n'y est pas", par.get("Lampe"))
rapport(par.get("Plage", [""] * 6)[4] == "musique : http://radio.exemple.org:8000/", "radio de la parcelle", par.get("Plage"))
h = (tmp / "liste.html").read_text(encoding="utf-8")
rapport("<b>gras" not in h and "&lt;b&gt;gras" in h and 'href="https://exemple.org/page?a=1&amp;b=2"' in h and "1 objet(s) illisible(s)" in h, "page : noms proteges, liens, objet illisible compte")
print("\nRÉSULTAT : " + ("tout est passé" if not h37.bad else f"ÉCHEC ({h37.bad})")); sys.exit(1 if h37.bad else 0)
