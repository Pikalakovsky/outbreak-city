"""Vérifie les règles du village. Lance python tests.py."""

import json
import shutil
import subprocess

import exporter
import village as v

PLACE = {"reparti": False, "pont": True}
QUAI = {"reparti": True, "pont": True}
FERME = {"reparti": True, "pont": False}


def etats(**cas):
    """etats(h3=2) crée un village où seul l'habitant 3 est contagieux, pour 2 jours."""
    liste = [0] * v.POPULATION
    for nom, valeur in cas.items():
        liste[int(nom[1:])] = valeur
    return liste


def test_carte():
    assert all(len(ligne) == v.LARGEUR for ligne in v.CARTE)
    assert all(v.praticable(e, True) for e in v.ETALS + v.ETALS_REPARTIS + v.MAISONS)


def test_trajets_continus():
    # Personne ne saute une case, ne traverse un mur ou ne dort dehors.
    for plan in (PLACE, QUAI, FERME):
        for h in range(v.POPULATION):
            trajet = v.trajet_du_jour(h, 1, 5, plan)
            assert len(trajet) == v.PAS + 1 and trajet[0] == trajet[-1] == v.maison(h)
            assert all(v.praticable(c, plan["pont"]) for c in trajet)
            assert all(abs(x - a) + abs(y - b) <= 1 for (x, y), (a, b) in zip(trajet, trajet[1:]))


def test_rives_separees():
    # Pont fermé : aucun contact entre les rives, même après 5 jours à 100 %.
    est = {h for h in range(v.POPULATION) if v.maison(h)[0] > 20}
    for graine in range(1, 6):
        journal = v.partie(graine, FERME, 100)
        assert all((a in est) == (b in est) for j in journal for a, b in j["contacts"])
        touches = {h for h, e in enumerate(journal[-1]["etats"]) if e != 0}
        assert touches <= est or not touches & est


def test_pont_ouvert():
    # Les rives peuvent se rencontrer, et la transmission dépend encore du tirage.
    est = {h for h in range(v.POPULATION) if v.maison(h)[0] > 20}
    jour = v.journee(v.premier_matin(1), 1, 1, QUAI, 0)
    assert any((a in est) != (b in est) for a, b in jour["contacts"])
    assert not jour["nouveaux"]


def test_paire_comptee_une_fois():
    contacts = v.rencontres([[(1, 3)] * 10, [(1, 3)] * 10])
    assert contacts == {(0, 1): [0, (1, 3), 10]}


def test_croisement_face_a_face():
    # Sur le pont, 2 personnes échangent leurs cases sans jamais partager la même.
    contacts = v.rencontres([[(20, 8), (21, 8)], [(21, 8), (20, 8)]])
    assert list(contacts) == [(0, 1)]
    # 2 personnes qui se suivent ne se rencontrent pas.
    assert v.rencontres([[(20, 8), (21, 8)], [(21, 8), (22, 8)]]) == {}


def test_probabilite_0_et_100():
    contacts = {(0, 1): [4, (1, 3), 1]}
    assert v.contagion(etats(h0=3), contacts, 1, 1, 0) == set()
    assert v.contagion(etats(h0=3), contacts, 1, 1, 100) == {1}
    assert v.contagion(etats(h0=3, h1=-1), contacts, 1, 1, 100) == set()  # 1 est immunisé.


def test_pas_de_chaine_le_meme_jour():
    # 0 rencontre 1 le matin, puis 1 rencontre 2 le soir.
    contacts = {(0, 1): [5, (1, 3), 1], (1, 2): [90, (1, 3), 1]}
    matin = etats(h0=3)
    nouveaux = v.contagion(matin, contacts, 1, 1, 100)
    assert nouveaux == {1}
    assert v.contagion(v.soir(matin, nouveaux), contacts, 2, 1, 100) == {2}


def test_duree_de_contagion():
    village = etats(h0=v.DUREE)
    for _ in range(v.DUREE):
        assert village[0] > 0
        village = v.soir(village, set())
    assert village[0] == -1 and v.soir(village, set())[0] == -1


def test_rejouer_donne_la_meme_partie():
    assert v.partie(8, QUAI) == v.partie(8, QUAI)


def test_sans_contagieux_aucun_cas():
    assert not v.journee(etats(h0=-1), 4, 1, PLACE, 100)["nouveaux"]


def test_bilan():
    jour = v.journee(v.premier_matin(12), 1, 12, QUAI)
    b = v.bilan(jour)
    assert sum(b["lieux"].values()) == b["total"] == len(jour["contacts"])
    assert b["marche"] == v.POPULATION
    est_ferme = v.bilan(v.journee(v.premier_matin(12), 1, 12, {"reparti": False, "pont": False}))
    assert est_ferme["pont"] == 0 and est_ferme["marche"] == 30


def test_navigateur_identique():
    """Compare tous les trajets, contacts et états calculés par Python et par moteur.js."""
    if not shutil.which("node"):
        return "node est absent, comparaison sautée"
    demandes = [{"graine": g, "plan": p, "proba": q} for g in (1, 12, 77, 9999) for p in exporter.PLANS for q in (5, 100)]
    programme = """
const creer = require('./moteur.js'), { R, demandes } = JSON.parse(require('fs').readFileSync(0));
const M = creer(R);
console.log(JSON.stringify(demandes.map(d => M.partie(d.graine, d.plan, d.proba, R.jours).map(j => ({
  trajets: j.trajets, etats: j.etats, nouveaux: [...j.nouveaux].sort((a, b) => a - b), bilan: M.bilan(j),
  contacts: j.contacts.map(c => [c.a, c.b, c.pas, c.lieu, c.fois]) })))));"""
    sortie = subprocess.run(["node", "-e", programme], input=json.dumps({"R": exporter.reglages(), "demandes": demandes}),
                            capture_output=True, text=True, encoding="utf-8", check=True, cwd=exporter.DOSSIER).stdout
    case = lambda c: c[1] * v.LARGEUR + c[0]
    for d, navigateur in zip(demandes, json.loads(sortie), strict=True):
        for python, js in zip(v.partie(d["graine"], d["plan"], d["proba"]), navigateur, strict=True):
            assert [[case(c) for c in t] for t in python["trajets"]] == js["trajets"], d
            assert sorted([a, b, pas, case(c), n] for (a, b), (pas, c, n) in python["contacts"].items()) == sorted(js["contacts"]), d
            assert python["etats"] == js["etats"] and sorted(python["nouveaux"]) == js["nouveaux"], d
            assert v.bilan(python) == js["bilan"], d
    return f"{len(demandes)} parties identiques"


if __name__ == "__main__":
    tests = [f for nom, f in list(globals().items()) if nom.startswith("test_")]
    for test in tests:
        print("OK ", test.__name__, test() or "")
    print(f"Les {len(tests)} tests sont réussis.")
