"""Règles d'Outbreak City. Le navigateur refait ces calculs dans moteur.js."""

# %% La carte
# M maison, - chemin, P place, Q quai, = pont, E étal, # mur, T arbre, ~ eau, . herbe
CARTE = """
T..T..T...T.....T..T~~~~...T.T...
..##.T.##..T.##..##.~~~~.T##..##.
.T#M...#M....#M..#M.~~~~..#M..#M.
.------------------.~~~~..------.
.T..-..T....-.T.-.T.~~~~..T.-.T..
....-.......-...-...~~~~QEQE-....
..##-##..PEPEPEP-##.~~~~QQQQ-.T..
.T#M-#M..PPPPPPP-#M.~~~~QQQQ-....
.--------PPPPPPP----====QQQQ---..
....-....PEPEPEP-...~~~~QQEQ-.T..
.T..-..T.PPPPPPP-.T.~~~~QQQQ-....
....-....PPPPPPP-...~~~~QQQQ-....
..##-.##....-...-##.~~~~.##.-.##.
.T#M-.#M.T..-..T-#M.~~~~.#M.-.#M.
.------------------.~~~~.-------.
T....T....T...T....T~~~~...T.....
""".split()
LARGEUR, HAUTEUR = len(CARTE[0]), len(CARTE)
LIEUX = {"M": "maison", "-": "chemin", "P": "place", "Q": "quai", "=": "pont"}

# Une case est un couple (colonne, ligne). On fait ses achats juste sous l'étal.
ETALS = [(10, 7), (12, 7), (14, 7), (10, 10), (12, 10), (14, 10)]
ETALS_REPARTIS = [(10, 7), (12, 7), (14, 7), (25, 6), (27, 6), (26, 10)]
MAISONS = [(x, y) for y in range(HAUTEUR) for x in range(LARGEUR) if CARTE[y][x] == "M"]

# %% Les réglages
POPULATION = 40
JOURS = 5
PAS = 120        # étapes de déplacement dans une journée
DUREE = 3        # jours pendant lesquels une personne est contagieuse
PROBA = 5        # chances sur 100 de transmettre le virus lors d'un contact
VISITES = 3      # étals visités par habitant
ARRET = 3        # étapes passées devant chaque étal
GRAINE = 12

# Chaque usage du hasard a son numéro, donc un tirage n'en décale jamais un autre.
PREMIER_CAS, DEPART, ACHATS, CONTAGION = 1, 2, 3, 4


# %% Le hasard
def tirage(*nombres):
    """Donne un entier de 0 à 9999. Les mêmes nombres donnent toujours le même résultat."""
    h = 2166136261
    for n in nombres:
        h = ((h ^ n) * 16777619) % 2**32
        h ^= h >> 15
    h = (h * 2246822507) % 2**32
    h ^= h >> 13
    h = (h * 3266489909) % 2**32
    h ^= h >> 16
    return h % 10000


# %% Les déplacements
def maison(habitant):
    return MAISONS[habitant % len(MAISONS)]


def praticable(case, pont_ouvert):
    x, y = case
    if not (0 <= x < LARGEUR and 0 <= y < HAUTEUR):
        return False
    return CARTE[y][x] in LIEUX and (pont_ouvert or CARTE[y][x] != "=")


chemins_connus = {}


def chemin(depart, arrivee, pont_ouvert):
    """Cherche le chemin le plus court, sans la case de départ. Renvoie None s'il n'existe pas."""
    cle = (depart, arrivee, pont_ouvert)
    if cle not in chemins_connus:
        origine = {depart: None}
        file = [depart]
        for case in file:  # La liste s'allonge pendant qu'on la parcourt.
            x, y = case
            for voisine in [(x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)]:
                if voisine not in origine and praticable(voisine, pont_ouvert):
                    origine[voisine] = case
                    file.append(voisine)
        if arrivee in origine:
            trajet = []
            case = arrivee
            while case != depart:
                trajet.append(case)
                case = origine[case]
            chemins_connus[cle] = trajet[::-1]
        else:
            chemins_connus[cle] = None
    return chemins_connus[cle]


def etals_du_jour(habitant, jour, graine, plan):
    """Choisit 3 étals. Quand le marché est réparti, les numéros pairs préfèrent le quai."""
    if plan["reparti"]:
        quai, place = [3, 4, 5], [0, 1, 2]
        preferences = [quai, place] if habitant % 2 == 0 else [place, quai]
        cases = ETALS_REPARTIS
    else:
        preferences = [[0, 1, 2, 3, 4, 5]]
        cases = ETALS
    for groupe in preferences:
        if chemin(maison(habitant), cases[groupe[0]], plan["pont"]) is not None:
            ordre = sorted(groupe, key=lambda e: (tirage(graine, jour, ACHATS, habitant, e), e))
            return [cases[e] for e in ordre[:VISITES]]
    return []  # Aucun marché accessible : l'habitant reste chez lui.


def trajet_du_jour(habitant, jour, graine, plan):
    """Donne la case occupée à chaque étape, du matin (étape 0) au soir (étape PAS)."""
    ici = maison(habitant)
    trajet = [ici] * (1 + tirage(graine, jour, DEPART, habitant) % 20)
    etals = etals_du_jour(habitant, jour, graine, plan)
    for etal in etals:
        trajet += chemin(ici, etal, plan["pont"]) + [etal] * ARRET
        ici = etal
    if etals:
        trajet += chemin(ici, maison(habitant), plan["pont"])
    return trajet + [maison(habitant)] * (PAS + 1 - len(trajet))


# %% Les rencontres
def rencontres(trajets):
    """Associe à chaque paire l'étape et la case de sa 1re rencontre, puis le nombre d'étapes communes.

    2 habitants se rencontrent s'ils sont sur la même case ou s'ils échangent leurs cases.
    Sans l'échange, 2 personnes face à face sur le pont se traverseraient sans se voir.
    """
    contacts = {}

    def noter(a, b, pas, case):
        paire = (min(a, b), max(a, b))
        if paire not in contacts:
            contacts[paire] = [pas, case, 0]
        contacts[paire][2] += 1

    for pas in range(len(trajets[0])):
        presents = {}
        for habitant, trajet in enumerate(trajets):
            case = trajet[pas]
            for autre in presents.get(case, []):
                noter(autre, habitant, pas, case)
            presents.setdefault(case, []).append(habitant)
        if pas > 0:
            for habitant, trajet in enumerate(trajets):
                avant, case = trajet[pas - 1], trajet[pas]
                if avant != case:
                    for autre in presents.get(avant, []):
                        if autre > habitant and trajets[autre][pas - 1] == case:
                            noter(habitant, autre, pas, case)
    return contacts


# %% La contagion
# État d'un habitant : 0 susceptible, 3 à 1 jours de contagion restants, -1 immunisé.
def contagion(etats, contacts, jour, graine, proba):
    """Donne les habitants infectés ce soir. Seuls les contagieux du matin transmettent."""
    nouveaux = set()
    for a, b in contacts:
        for source, cible in [(a, b), (b, a)]:
            if etats[source] > 0 and etats[cible] == 0:
                if tirage(graine, jour, CONTAGION, a, b) < proba * 100:
                    nouveaux.add(cible)
    return nouveaux


def soir(etats, nouveaux):
    """Fait vieillir la contagion d'un jour, puis enregistre les nouveaux cas ensemble."""
    demain = []
    for habitant, etat in enumerate(etats):
        if habitant in nouveaux:
            demain.append(DUREE)
        elif etat == 1:
            demain.append(-1)
        elif etat > 1:
            demain.append(etat - 1)
        else:
            demain.append(etat)
    return demain


# %% Une journée, puis une partie
def premier_matin(graine):
    etats = [0] * POPULATION
    etats[tirage(graine, PREMIER_CAS) % POPULATION] = DUREE
    return etats


def journee(etats, jour, graine, plan, proba=PROBA):
    trajets = [trajet_du_jour(h, jour, graine, plan) for h in range(POPULATION)]
    contacts = rencontres(trajets)
    nouveaux = contagion(etats, contacts, jour, graine, proba)
    return {"trajets": trajets, "contacts": contacts, "nouveaux": nouveaux,
            "etats": soir(etats, nouveaux)}


def bilan(resultat):
    """Compte les rencontres par lieu. Chaque paire compte 1 fois, là où elle s'est vue d'abord."""
    lieux = {nom: 0 for nom in LIEUX.values()}
    for _, (x, y), _ in resultat["contacts"].values():
        lieux[LIEUX[CARTE[y][x]]] += 1
    pont = sum(any(CARTE[y][x] == "=" for x, y in t) for t in resultat["trajets"])
    marche = sum(any(CARTE[y][x] in "PQ" for x, y in t) for t in resultat["trajets"])
    return {"lieux": lieux, "total": len(resultat["contacts"]), "pont": pont,
            "marche": marche, "nouveaux": len(resultat["nouveaux"])}


def partie(graine, plan, proba=PROBA, jours=JOURS):
    etats = premier_matin(graine)
    journal = []
    for jour in range(1, jours + 1):
        journal.append(journee(etats, jour, graine, plan, proba))
        etats = journal[-1]["etats"]
    return journal
