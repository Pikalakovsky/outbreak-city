"""Fabrique Outbreak-City.html et Outbreak_City.ipynb à partir de village.py.

Lance python exporter.py après chaque changement de règle.
"""

import json
from pathlib import Path

import village as v

DOSSIER = Path(__file__).resolve().parent
PLANS = [{"reparti": r, "pont": p} for r in (False, True) for p in (True, False)]


def references():
    """Joue des parties avec Python. Le navigateur doit retrouver les mêmes états."""
    liste = []
    for graine in (3, v.GRAINE):
        for plan in PLANS:
            journal = v.partie(graine, plan, 10)
            liste.append({"graine": graine, "plan": plan, "proba": 10,
                          "etats": [j["etats"] for j in journal],
                          "contacts": [len(j["contacts"]) for j in journal]})
    return liste


def reglages():
    return {"carte": v.CARTE, "lieux": v.LIEUX, "etals": v.ETALS, "etalsRepartis": v.ETALS_REPARTIS,
            "maisons": v.MAISONS, "population": v.POPULATION, "jours": v.JOURS, "pas": v.PAS,
            "duree": v.DUREE, "proba": v.PROBA, "visites": v.VISITES, "arret": v.ARRET,
            "graine": v.GRAINE}


def exporter_page():
    page = (DOSSIER / "page.html").read_text(encoding="utf-8")
    moteur = (DOSSIER / "moteur.js").read_text(encoding="utf-8")
    donnees = json.dumps({**reglages(), "references": references()}, ensure_ascii=False, separators=(",", ":"))
    page = page.replace("/* MOTEUR */", moteur).replace("/* DONNEES */", donnees)
    (DOSSIER / "Outbreak-City.html").write_text(page, encoding="utf-8", newline="\n")


# Chaque partie de village.py devient une cellule du notebook, précédée de son explication.
EXPLICATIONS = {
    "La carte": "Chaque caractère représente une case. `CARTE[y][x]` donne la case de la ligne `y` et de la colonne `x`.",
    "Les réglages": "Change 1 valeur à la fois, puis relance tout le notebook.",
    "Le hasard": "La fonction `tirage` mélange les nombres qu'on lui donne. Avec les mêmes nombres, elle rend toujours le même résultat. Si on supprime une rencontre, les autres tirages ne changent pas.",
    "Les déplacements": "La fonction `chemin` explore la carte case par case. C'est un **parcours en largeur**. Elle visite d'abord les cases à 1 pas, puis à 2 pas. Le 1er chemin trouvé est donc un des plus courts.",
    "Les rencontres": "Pour comparer 40 habitants 2 à 2, il faut examiner 780 paires à chaque étape. Ici, un **dictionnaire** range les habitants par case. On compare seulement les personnes présentes au même endroit.",
    "La contagion": "Les nouveaux cas sont réunis dans un **ensemble**, puis enregistrés le soir. Une personne infectée aujourd'hui ne transmet rien avant demain.",
    "Une journée, puis une partie": "On assemble les fonctions précédentes.",
}
FIN = [
    ("markdown", "## L'expérience du marché\n\nLe village et les tirages sont les mêmes. Seul le plan change. Quelle solution réduit les rencontres ? Laquelle remplit le pont ?"),
    ("code", "plans = {\n    \"Tout sur la place\": {\"reparti\": False, \"pont\": True},\n    \"Place et quai\": {\"reparti\": True, \"pont\": True},\n}\nmatin = premier_matin(GRAINE)\nfor nom, plan in plans.items():\n    print(nom, bilan(journee(matin, 1, GRAINE, plan)))"),
    ("markdown", "## Est-ce le plan ou le hasard ?\n\nUne seule partie ne suffit pas pour conclure. On rejoue la semaine dans 20 villages."),
    ("code", "import matplotlib.pyplot as plt\n\nresultats = {}\nfor nom, plan in plans.items():\n    resultats[nom] = [sum(etat != 0 for etat in partie(graine, plan)[-1][\"etats\"]) for graine in range(1, 21)]\n    print(nom, \":\", sum(resultats[nom]) / 20, \"infectés en moyenne\")\n\nplt.boxplot(resultats.values())\nplt.xticks([1, 2], resultats.keys())\nplt.ylabel(\"Habitants infectés après 5 jours\")\nplt.show()"),
    ("markdown", "## À toi\n\n1. Ferme le pont avec `\"pont\": False`. Combien d'habitants ne peuvent plus aller au marché ?\n2. Mets `PROBA = 100`. Qui échappe encore au virus au jour 1 ?\n3. Dans `rencontres`, retire la partie `if pas > 0`. Que deviennent les contacts sur le pont ?"),
]


def exporter_notebook():
    source = (DOSSIER / "village.py").read_text(encoding="utf-8")
    cellules = [("markdown", "# Outbreak City · De proche en proche\n\n**Question.** Si le virus reste le même, pourquoi l'épidémie change-t-elle quand on déplace le marché du village ?\n\nDans Colab, clique sur **Exécution → Tout exécuter**. Le virus et les chiffres sont fictifs.")]
    for bloc in source.split("# %% ")[1:]:
        titre, code = bloc.split("\n", 1)
        cellules += [("markdown", f"## {titre}\n\n{EXPLICATIONS[titre]}"), ("code", code.strip())]
    cellules += FIN
    notebook = {"nbformat": 4, "nbformat_minor": 5,
                "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                             "language_info": {"name": "python"}},
                "cells": []}
    for numero, (genre, texte) in enumerate(cellules):
        cellule = {"cell_type": genre, "id": f"village-{numero:02}", "metadata": {}, "source": texte.splitlines(True)}
        if genre == "code":
            cellule |= {"execution_count": None, "outputs": []}
        notebook["cells"].append(cellule)
    (DOSSIER / "Outbreak_City.ipynb").write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    exporter_page()
    exporter_notebook()
    print("Outbreak-City.html et Outbreak_City.ipynb sont à jour.")
