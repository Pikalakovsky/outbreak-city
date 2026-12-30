"""Règles de la simulation, reprises des parties 1 à 3 du notebook."""

import random

POPULATION = 1000
DEPART = 8
BUDGET = 88
SEUIL = 100
GRAINE = 42  # Garde ce nombre pour rejouer dans les mêmes conditions.
TOURS = 8
DUREE = 3
PRIX = {"0": 0, "1": 12, "2": 36, "3": 28}
ACTIONS = {"0": "Attendre", "1": "Masques", "2": "Ventilation", "3": "Vaccination"}
FETES = {4: "Fête du port", 7: "Finale au stade"}


def nouvelle_ville(graine):
    hasard = random.Random(graine)
    etats = [0] * POPULATION
    for numero in hasard.sample(range(POPULATION), DEPART):
        etats[numero] = 5

    return {
        "etats": etats, "budget": BUDGET, "air": False, "debut_vaccin": None,
        "public": set(hasard.sample(range(POPULATION), 300)),
        "hasard": hasard, "courbe": [DEPART], "choix": []
    }


def journee(ville, facteur, vaccin_actif):
    # Tout le monde part du même bilan, celui de la veille.
    risque = 0.48 * ville["courbe"][-1] / POPULATION * facteur
    demain = []
    for numero, etat in enumerate(ville["etats"]):
        # Un tirage par habitant et par jour, même dans la partie témoin.
        tirage = ville["hasard"].random()
        risque_individuel = risque
        if vaccin_actif and numero in ville["public"]:
            risque_individuel *= 0.30

        if etat == 0 and tirage < risque_individuel:
            etat = 5
        elif etat == 1:
            etat = -1
        elif etat > 1:
            etat -= 1
        demain.append(etat)

    ville["etats"] = demain
    contagieux = sum(1 for etat in demain if etat > 0)
    ville["courbe"].append(contagieux)


def autorise(ville, choix):
    if choix not in PRIX or PRIX[choix] > ville["budget"]:
        return False
    if choix == "2" and ville["air"]:
        return False
    if choix == "3" and (ville["debut_vaccin"] is not None or len(ville["choix"]) == TOURS - 1):
        return False
    return len(ville["choix"]) < TOURS


def jouer_tour(ville, choix):
    if not autorise(ville, choix):
        raise ValueError("Décision impossible pour ce tour.")

    tour = len(ville["choix"]) + 1
    ville["choix"].append(choix)
    ville["budget"] -= PRIX[choix]
    if choix == "2":
        ville["air"] = True
    if choix == "3":
        ville["debut_vaccin"] = tour + 1

    facteur = 1.6 if tour in FETES else 1
    if ville["air"]:
        facteur *= 0.75
    if choix == "1":
        facteur *= 0.45

    debut = ville["debut_vaccin"]
    for jour in range(DUREE):
        journee(ville, facteur, debut is not None and tour >= debut)
