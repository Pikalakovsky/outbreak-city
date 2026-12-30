import json
from pathlib import Path

import village as v

DOSSIER = Path(__file__).resolve().parent

EXPERIENCES = [
    ("Le R₀ des 3 virus", """
for nom, virus in VIRUS.items():
    for lieu in LIEUX:
        print(nom, "·", lieu, ": R₀ =", round(r0(virus, LIEUX[lieu]["k"]), 1))
"""),
    ("Une partie de 14 jours", """
covid = VIRUS["COVID-19 (2020)"]
journal = partie("Village", covid, 2.5, 14)
print(bilan("Village", covid, journal))
"""),
    ("La courbe de l'épidémie", """
for nom, virus in VIRUS.items():
    journal = partie("Ville", virus, 4, 30)
    courbe = [100 * sum(j >= 0 for j in jour["soir"]) / 120 for jour in journal]
    plt.plot(range(1, 31), courbe, label=nom)

plt.xlabel("Jour")
plt.ylabel("Habitants infectés (%)")
plt.legend()
plt.show()
"""),
    ("La part du hasard", """
resultats = []
for hasard in range(1, 101):
    journal = partie("Village", covid, 2.5, 14, hasard)
    resultats.append(bilan("Village", covid, journal, hasard)["infectés (%)"])

plt.hist(resultats, bins=range(0, 101, 10), edgecolor="white")
plt.xlabel("Habitants infectés après 14 jours (%)")
plt.ylabel("Nombre de parties")
plt.show()
"""),
]


def reglages():
    lieux = {nom: {**lieu, "croisements": v.croisements_moyens(nom)} for nom, lieu in v.LIEUX.items()}
    return {"lieux": lieux, "sols": v.SOLS, "virus": v.VIRUS, "durees": v.DUREES, "pas": v.PAS,
            "visites": v.VISITES, "arret": v.ARRET, "hasard": v.HASARD}


def references():
    liste = []
    for lieu, infos in v.LIEUX.items():
        for nom, virus in v.VIRUS.items():
            for reparti in (False, True):
                journal = v.partie(lieu, virus, infos["k"], 14, 7, reparti)
                liste.append({"lieu": lieu, "virus": nom, "reparti": reparti, "soir": journal[-1]["soir"]})
    return liste


def exporter_page():
    page = (DOSSIER / "page.html").read_text(encoding="utf-8")
    moteur = (DOSSIER / "moteur.js").read_text(encoding="utf-8")
    donnees = json.dumps({**reglages(), "references": references()}, ensure_ascii=False, separators=(",", ":"))
    page = page.replace("/* MOTEUR */", moteur).replace("/* DONNEES */", donnees)
    (DOSSIER / "Outbreak-City.html").write_text(page, encoding="utf-8", newline="\n")


def exporter_notebook():
    source = (DOSSIER / "village.py").read_text(encoding="utf-8")
    blocs = [bloc.split("\n", 1) for bloc in source.split("# %% ")[1:]]
    blocs[0][1] = blocs[0][1].strip() + "\n\nimport matplotlib.pyplot as plt"
    cellules = [("markdown", "# Outbreak City")]
    for titre, code in blocs + EXPERIENCES:
        cellules += [("markdown", f"## {titre}"), ("code", code.strip())]
    notebook = {"nbformat": 4, "nbformat_minor": 5, "cells": [],
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}}}
    for numero, (genre, texte) in enumerate(cellules):
        cellule = {"cell_type": genre, "id": f"cellule-{numero:02}", "metadata": {}, "source": texte.splitlines(True)}
        if genre == "code":
            cellule |= {"execution_count": None, "outputs": []}
        notebook["cells"].append(cellule)
    texte = json.dumps(notebook, ensure_ascii=False, indent=1) + "\n"
    (DOSSIER / "Outbreak_City.ipynb").write_text(texte, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    exporter_page()
    exporter_notebook()
    print("Outbreak-City.html et Outbreak_City.ipynb sont à jour.")
