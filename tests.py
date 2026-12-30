import json
import shutil
import subprocess

import exporter
import village as v

COVID = v.VIRUS["COVID-19 (2020)"]
MORTEL = {"beta": 100, "D": 3, "I": 2, "P": 1, "S": 0, "M": 100, "J": 0}


def proche(a, b):
    return abs(a - b) < 1e-9


def moyenne_secondaires(lieu, virus, k, parties):
    total = 0
    for hasard in range(1, parties + 1):
        matin = v.premier_matin(lieu, virus, hasard)
        source = next(h for h, j in enumerate(matin) if j >= 0)
        matin = [j if h == source else -1 for h, j in enumerate(matin)]
        for jour in range(1, virus["D"] + 1):
            total += len(v.journee(lieu, virus, k, matin, jour, hasard)["nouveaux"])
            matin[source] += 1
    return total / parties


def test_cartes():
    for nom, lieu in v.LIEUX.items():
        carte = lieu["carte"]
        assert len({len(ligne) for ligne in carte}) == 1
        for x, y in lieu["etals"] + lieu["etals_repartis"]:
            assert v.praticable(carte, x, y, True) and carte[y - 1][x] == "E"
        for h in range(lieu["population"]):
            assert len(v.etals_du_jour(nom, h, 1, False, True)) == v.VISITES


def test_trajets_continus():
    for nom, lieu in v.LIEUX.items():
        for reparti, pont in [(False, True), (True, True), (True, False), (False, False)]:
            for h in range(lieu["population"]):
                trajet = v.trajet_du_jour(nom, h, 1, reparti, pont)
                assert len(trajet) == v.PAS + 1 and trajet[0] == trajet[-1] == v.maison(nom, h)
                assert all(v.praticable(lieu["carte"], x, y, pont) for x, y in trajet)
                assert all(abs(x - a) + abs(y - b) <= 1 for (x, y), (a, b) in zip(trajet, trajet[1:]))


def test_ponts_fermes():
    for nom, lieu in v.LIEUX.items():
        rive = [v.maison(nom, h)[0] > 20 for h in range(lieu["population"])]
        assert all(rive[a] == rive[b] for a, b in v.croisements(nom, 1, True, False))
        assert any(rive[a] != rive[b] for a, b in v.croisements(nom, 1, True, True))


def test_formule_r0():
    assert proche(v.r0({"beta": 50, "D": 7, "I": 3, "P": 0, "S": 25, "M": 0, "J": 0}, 2.5), 0.5 * 2.5 * 7 * 0.75)
    assert proche(v.r0(COVID, 2.5), 2.875)
    assert proche(v.r0({**COVID, "M": 50, "J": 4}, 2.5, 2), 2.875 + 0.5 * 0.2 * 2 * 4)


def test_formule_et_carte_d_accord():
    for lieu, parties in [("Village", 400), ("Ville", 80)]:
        k = v.LIEUX[lieu]["k"]
        for nom, virus in v.VIRUS.items():
            mesure, attendu = moyenne_secondaires(lieu, virus, k, parties), v.r0(virus, k)
            assert abs(mesure - attendu) < 0.2 * attendu, (lieu, nom, mesure, attendu)


def test_etapes_de_la_maladie():
    suite = [v.etat(j, 0, {**COVID, "M": 0}, 1) for j in range(-1, 11)]
    assert suite == ["sain"] + ["incubation"] * 3 + ["contagieux"] * 2 + ["malade"] * 5 + ["guéri"]


def test_incubation_sans_transmission():
    matin = [0] + [-1] * 39
    for jour in range(1, COVID["I"] - COVID["P"] + 1):
        resultat = v.journee("Village", {**COVID, "beta": 100}, 20, matin, jour, 1)
        assert not resultat["nouveaux"]
        matin = resultat["soir"]
    assert v.journee("Village", {**COVID, "beta": 100}, 20, matin, 4, 1)["nouveaux"]


def test_symptomes_et_contacts():
    malade = [COVID["I"]] + [-1] * 39
    libre = v.journee("Village", {**COVID, "S": 0}, 2.5, malade, 1, 1)
    couche = v.journee("Village", {**COVID, "S": 100}, 2.5, malade, 1, 1)
    assert not libre["chez_eux"] and couche["chez_eux"] == {0}
    assert couche["croisements"] < libre["croisements"]


def test_morts():
    matin = [4] + [-1] * 39
    assert v.etat(4, 0, MORTEL, 1) == "mort"
    assert not v.journee("Village", MORTEL, 20, matin, 1, 1)["nouveaux"]
    contagieux = v.journee("Village", {**MORTEL, "J": 2}, 21.5, matin, 1, 1)
    foyer = {h for h in range(1, 40) if v.maison("Village", h) == v.maison("Village", 0)}
    assert contagieux["chez_eux"] == {0} and set(contagieux["nouveaux"]) == foyer


def test_beta_0():
    journal = v.partie("Village", {**COVID, "beta": 0}, 2.5, 30)
    assert sum(j >= 0 for j in journal[-1]["soir"]) == 1


def test_message():
    assert [v.message(30, r) for r in (30, 40, 41, 60, 61, 0)] == [
        "Bravo !", "Bravo !", "Pas mal !", "Pas mal !", "Tu peux faire mieux.", "Pas mal !"]


def test_notebook():
    notebook = json.loads((exporter.DOSSIER / "Outbreak_City.ipynb").read_text(encoding="utf-8"))
    codes = []
    for cellule in notebook["cells"]:
        texte = "".join(cellule["source"])
        if cellule["cell_type"] == "markdown":
            assert texte.startswith("#") and "\n" not in texte
        else:
            codes.append(texte)
            assert "def r0" in texte or not any(ligne.lstrip().startswith("#") for ligne in texte.splitlines())
    assert codes[0].count("import") >= 3


def test_navigateur_identique():
    if not shutil.which("node"):
        return "node est absent, comparaison sautée"
    demandes = []
    for lieu, infos in v.LIEUX.items():
        for virus in [*v.VIRUS.values(), {**MORTEL, "beta": 35.5, "J": 2, "S": 33}]:
            for hasard in (1, 12, 9999):
                for reparti, pont in [(False, True), (True, True), (False, False), (True, False)]:
                    demandes.append([lieu, virus, infos["k"], 30, hasard, reparti, pont])
    programme = """
const creer = require('./moteur.js'), { R, demandes } = JSON.parse(require('fs').readFileSync(0));
const M = creer(R), trier = l => [...l].sort((a, b) => a - b);
console.log(JSON.stringify(demandes.map(d => {
  const journal = M.partie(...d), b = M.bilan(d[0], d[1], journal, d[4]);
  return { r0: M.r0(d[1], d[2], 2), bilan: [b.infectes, b.morts, b.croisements],
    trajets: M.trajets(d[0], 3, d[5], d[6]),
    jours: journal.map(j => [j.soir, [...j.nouveaux].sort((a, b) => a[0] - b[0]), trier(j.chezEux), j.croisements]) };
})));"""
    entree = json.dumps({"R": exporter.reglages(), "demandes": demandes})
    sortie = subprocess.run(["node", "-e", programme], input=entree, capture_output=True, text=True,
                            encoding="utf-8", check=True, cwd=exporter.DOSSIER).stdout
    for demande, js in zip(demandes, json.loads(sortie), strict=True):
        lieu, virus, k, _, hasard, reparti, pont = demande
        journal = v.partie(*demande)
        largeur = len(v.LIEUX[lieu]["carte"][0])
        assert proche(v.r0(virus, k, 2), js["r0"])
        assert list(v.bilan(lieu, virus, journal, hasard).values()) == js["bilan"], demande
        assert js["jours"] == [[j["soir"], sorted(map(list, j["nouveaux"].items())), sorted(j["chez_eux"]), j["croisements"]]
                               for j in journal], demande
        assert js["trajets"] == [[y * largeur + x for x, y in v.trajet_du_jour(lieu, h, 3, reparti, pont)]
                                 for h in range(v.LIEUX[lieu]["population"])]
    return f"{len(demandes)} parties identiques"


if __name__ == "__main__":
    tests = [f for nom, f in list(globals().items()) if nom.startswith("test_")]
    for test in tests:
        print("OK ", test.__name__, test() or "")
    print(f"Les {len(tests)} tests sont réussis.")
