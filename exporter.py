"""Lance python exporter.py pour fabriquer le fichier qui fonctionne hors ligne."""

from copy import deepcopy
from pathlib import Path
import base64
import gzip
import json
import re

from modele import (ACTIONS, FETES, PRIX, POPULATION, DUREE, TOURS, SEUIL,
                    autorise, jouer_tour, nouvelle_ville)
from plan import plan

DOSSIER = Path(__file__).resolve().parent
GRAINES = [42, 17, 43]


def scenario(graine):
    # La clé "23" désigne une partie où on a choisi 2, puis 3.
    resultats = {}

    def explorer(ville, precedent):
        cle = "".join(ville["choix"])
        etats = ville["etats"]
        cas = [i for i, etat in enumerate(etats) if etat > 0 and precedent[i] == 0]
        gueris = [i for i, etat in enumerate(etats) if etat < 0 and precedent[i] > 0]
        # On garde les changements du tour, sans recopier la ville entière.
        resultats[cle] = [ville["budget"], ville["courbe"][-DUREE:], cas, gueris]
        for choix in ACTIONS:
            if autorise(ville, choix):
                suite = deepcopy(ville)
                jouer_tour(suite, choix)
                explorer(suite, etats)

    explorer(nouvelle_ville(graine), [0] * POPULATION)
    return resultats


def exporter():
    donnees = {
        "actions": ACTIONS, "fetes": FETES, "prix": PRIX, "graines": GRAINES,
        "duree": DUREE, "tours": TOURS, "seuil": SEUIL,
        "parties": [scenario(graine) for graine in GRAINES]
    }
    # Les symboles changent sur place au cours de la partie.
    carte = plan([0] * POPULATION)
    carte = re.sub(r'<circle cx="(-?\d+)" cy="(-?\d+)" r="2.65" fill="#536676"/>',
                   r'<use x="\1" y="\2" href="#sain"/>', carte)
    assert carte.count('<use ') == POPULATION
    page = (DOSSIER / "jeu.html.in").read_text(encoding="utf-8")
    page = page.replace("<!-- PLAN -->", carte)
    page = page.replace("/* STYLE */", (DOSSIER / "style.css").read_text(encoding="utf-8"))
    # La compression réduit la taille du fichier à télécharger.
    texte = json.dumps(donnees, ensure_ascii=False, separators=(",", ":"))
    archive = gzip.compress(texte.encode("utf-8"), compresslevel=6, mtime=0)
    page = page.replace("/* DONNEES */", base64.b64encode(archive).decode("ascii"))
    (DOSSIER / "Outbreak-City.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    exporter()

