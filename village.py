# %% Les bibliothèques
from collections import deque
from functools import lru_cache

# %% Les cartes
VILLAGE = """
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

VILLE = """
T......T...........~~~~......T..........
.##.T##.##.##.##...~~~~.T##.##..##..T...
.##..##.##.##.##.T.~~~~..##.##..##....T.
.#M..#M.#M.#M.#M...~~~~..#M.#M..#M...T..
.------------------~~~~----------------.
....-............-.~~~~........-........
T.T.-.PEPPEPPEPP.-.~~~~QEQQEQQ.-.T.....T
.##.-.PPPPPPPPPP.-T~~~~QQQQQQQ.-.##.##..
.##.-.PPPPPPPPPP.-.~~~~QQQQQQQ.-.##.##..
.#M.-.PEPPPPPEPP.-.~~~~QQQQQQQ.-.#M.#M..
.-----PPPPPPPPPP---====QQQQQQQ---------.
....-.PPPPEPPPPP.-.~~~~QQQQEQQ.-........
..T.-.PPPPPPPPPP.-.~~~~QQQQQQQ.-.T..T...
.##.-##.##.##.##.-T~~~~..##.##.-##.##..T
.##.-##.##.##.##.-.~~~~..##.##.-##.##...
.#M.-#M.#M.#M.#M.-.~~~~..#M.#M.-#M.#M.T.
.------------------====----------------.
...................~~~~.................
T...T...T....T...T.~~~~..T....T....T...T
...................~~~~.................
""".split()

SOLS = {"M": "maison", "-": "rue", "P": "place", "Q": "quai", "=": "pont"}

LIEUX = {
    "Village": {
        "carte": VILLAGE, "population": 40, "k": 2.5, "premiers": 1,
        "etals": [(10, 7), (12, 7), (14, 7), (10, 10), (12, 10), (14, 10)],
        "etals_repartis": [(10, 7), (12, 7), (14, 7), (25, 6), (27, 6), (26, 10)],
    },
    "Ville": {
        "carte": VILLE, "population": 120, "k": 4, "premiers": 3,
        "etals": [(7, 7), (10, 7), (13, 7), (7, 10), (10, 12), (13, 10)],
        "etals_repartis": [(7, 7), (10, 7), (13, 7), (24, 7), (27, 7), (27, 12)],
    },
}

for lieu in LIEUX.values():
    lieu["maisons"] = [(x, y) for y, ligne in enumerate(lieu["carte"])
                       for x, case in enumerate(ligne) if case == "M"]

# %% Les virus
VIRUS = {
    "Grippe": {"beta": 13, "D": 6, "I": 2, "P": 1, "S": 40, "M": 0.1, "J": 0},
    "COVID-19 (2020)": {"beta": 20, "D": 7, "I": 5, "P": 2, "S": 25, "M": 0.7, "J": 0},
    "Variole": {"beta": 40, "D": 14, "I": 12, "P": 0, "S": 70, "M": 30, "J": 0},
}

DUREES = [1, 7, 14, 30]
PAS = 120
VISITES = 3
ARRET = 3
HASARD = 12
PREMIERS, DEPART, ACHATS, CONTAGION, REPOS, MORT = 1, 2, 3, 4, 5, 6


# %% La formule du R₀
# R₀ est le nombre moyen de personnes qu'un malade infecte quand personne n'est immunisé.
# Au-dessus de 1, l'épidémie grandit. En dessous de 1, elle s'éteint.
#
#   R₀ = β × k × [P + (D - P) × (1 - S)]
#
#   β  chance de transmettre le virus pendant un contact proche, en %
#   k  nombre de contacts proches par personne et par jour
#   D  nombre de jours où la personne est contagieuse
#   P  jours contagieux avant les symptômes : la personne sort comme d'habitude
#   S  gravité des symptômes : part des contacts perdus parce que le malade reste chez lui, en %
#
# I, l'incubation, est absente de la formule. Elle change la vitesse de l'épidémie.
def r0(virus, k, k_mort=0):
    beta, s, m = virus["beta"] / 100, virus["S"] / 100, virus["M"] / 100

    # Avant les symptômes, chaque jour compte en entier.
    jours_sans_symptomes = virus["P"]

    # Pendant les symptômes, un jour compte moins : avec S = 25 %, il vaut 0,75 jour.
    jours_avec_symptomes = (virus["D"] - virus["P"]) * (1 - s)

    vivant = beta * k * (jours_sans_symptomes + jours_avec_symptomes)

    # Si le virus survit après la mort (J > 0), le corps ne touche plus que les gens de sa maison.
    # M est la part des malades qui meurent, k_mort le nombre de ces contacts par jour.
    mort = m * beta * k_mort * virus["J"]

    return vivant + mort


# %% Le hasard
def tirage(*nombres):
    h = 2166136261
    for n in nombres:
        h = ((h ^ n) * 16777619) % 2**32
        h ^= h >> 15
    h = (h * 2246822507) % 2**32
    h ^= h >> 13
    h = (h * 3266489909) % 2**32
    h ^= h >> 16
    return h % 10000


# %% Les trajets
def maison(lieu, habitant):
    maisons = LIEUX[lieu]["maisons"]
    return maisons[habitant % len(maisons)]


def praticable(carte, x, y, pont):
    if not (0 <= y < len(carte) and 0 <= x < len(carte[0])):
        return False
    return carte[y][x] in SOLS and (pont or carte[y][x] != "=")


@lru_cache(maxsize=None)
def chemin(lieu, depart, arrivee, pont):
    carte = LIEUX[lieu]["carte"]
    origine = {depart: None}
    file = deque([depart])
    while file:
        x, y = file.popleft()
        for voisine in [(x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)]:
            if voisine not in origine and praticable(carte, *voisine, pont):
                origine[voisine] = (x, y)
                file.append(voisine)
    if arrivee not in origine:
        return None
    trajet = []
    while arrivee != depart:
        trajet.append(arrivee)
        arrivee = origine[arrivee]
    return trajet[::-1]


def etals_du_jour(lieu, habitant, jour, reparti, pont):
    if reparti:
        etals = LIEUX[lieu]["etals_repartis"]
        groupes = [etals[3:], etals[:3]] if habitant % 2 == 0 else [etals[:3], etals[3:]]
    else:
        groupes = [LIEUX[lieu]["etals"]]
    for groupe in groupes:
        if chemin(lieu, maison(lieu, habitant), groupe[0], pont) is not None:
            ordre = sorted(groupe, key=lambda case: tirage(jour, ACHATS, habitant, *case))
            return ordre[:VISITES]
    return []


def trajet_du_jour(lieu, habitant, jour, reparti, pont):
    chez_lui = ici = maison(lieu, habitant)
    trajet = [ici] * (1 + tirage(jour, DEPART, habitant) % 20)
    for etal in etals_du_jour(lieu, habitant, jour, reparti, pont):
        trajet += chemin(lieu, ici, etal, pont) + [etal] * ARRET
        ici = etal
    if ici != chez_lui:
        trajet += chemin(lieu, ici, chez_lui, pont)
    return trajet + [chez_lui] * (PAS + 1 - len(trajet))


# %% Les croisements
@lru_cache(maxsize=None)
def croisements(lieu, jour, reparti=False, pont=True):
    trajets = [trajet_du_jour(lieu, h, jour, reparti, pont) for h in range(LIEUX[lieu]["population"])]
    paires = {}
    for pas in range(PAS + 1):
        presents = {}
        for habitant, trajet in enumerate(trajets):
            for autre in presents.setdefault(trajet[pas], []):
                paires.setdefault((autre, habitant), pas)
            presents[trajet[pas]].append(habitant)
        if pas > 0:
            for habitant, trajet in enumerate(trajets):
                for autre in presents.get(trajet[pas - 1], []):
                    if autre > habitant and trajets[autre][pas - 1] == trajet[pas]:
                        paires.setdefault((habitant, autre), pas)
    return paires


@lru_cache(maxsize=None)
def croisements_moyens(lieu):
    total = sum(len(croisements(lieu, jour)) for jour in range(1, 31))
    return round(2 * total / 30 / LIEUX[lieu]["population"], 1)


# %% La maladie
def etat(jours, habitant, virus, hasard):
    debut = virus["I"] - virus["P"]
    if jours < 0:
        return "sain"
    if jours < debut:
        return "incubation"
    if jours < virus["I"]:
        return "contagieux"
    if jours < debut + virus["D"]:
        return "malade"
    return "mort" if tirage(hasard, MORT, habitant) < virus["M"] * 100 else "guéri"


def transmet(jours, habitant, virus, hasard):
    fin = virus["I"] - virus["P"] + virus["D"]
    situation = etat(jours, habitant, virus, hasard)
    return situation in ("contagieux", "malade") or (situation == "mort" and jours < fin + virus["J"])


def reste_chez_lui(jours, habitant, virus, hasard, jour):
    situation = etat(jours, habitant, virus, hasard)
    if situation == "malade":
        return tirage(hasard, jour, REPOS, habitant) < virus["S"] * 100
    return situation == "mort"


# %% Une journée
def premier_matin(lieu, virus, hasard):
    population = LIEUX[lieu]["population"]
    ordre = sorted(range(population), key=lambda h: tirage(hasard, PREMIERS, h))
    infectes = ordre[:LIEUX[lieu]["premiers"]]
    return [virus["I"] - virus["P"] if h in infectes else -1 for h in range(population)]


def journee(lieu, virus, k, matin, jour, hasard, reparti=False, pont=True):
    chez_eux = {h for h, j in enumerate(matin) if reste_chez_lui(j, h, virus, hasard, jour)}
    sources = {h for h, j in enumerate(matin) if transmet(j, h, virus, hasard)}
    seuil = virus["beta"] * 100 * k / croisements_moyens(lieu)
    nouveaux, total = {}, 0
    for (a, b), pas in croisements(lieu, jour, reparti, pont).items():
        if (a in chez_eux or b in chez_eux) and maison(lieu, a) != maison(lieu, b):
            continue
        total += 1
        for source, cible in [(a, b), (b, a)]:
            if source in sources and matin[cible] < 0 and tirage(hasard, jour, CONTAGION, a, b) < seuil:
                nouveaux[cible] = min(pas, nouveaux.get(cible, PAS))
    soir = [0 if h in nouveaux else j + 1 if j >= 0 else -1 for h, j in enumerate(matin)]
    return {"soir": soir, "nouveaux": nouveaux, "chez_eux": chez_eux, "croisements": total}


# %% Une partie
def partie(lieu, virus, k, jours, hasard=HASARD, reparti=False, pont=True):
    matin = premier_matin(lieu, virus, hasard)
    journal = []
    for jour in range(1, jours + 1):
        journal.append(journee(lieu, virus, k, matin, jour, hasard, reparti, pont))
        matin = journal[-1]["soir"]
    return journal


def bilan(lieu, virus, journal, hasard=HASARD):
    population, soir = LIEUX[lieu]["population"], journal[-1]["soir"]
    morts = sum(etat(j, h, virus, hasard) == "mort" for h, j in enumerate(soir))
    vus = sum(j["croisements"] for j in journal)
    return {
        "infectés (%)": int(100 * sum(j >= 0 for j in soir) / population + 0.5),
        "morts": morts,
        "croisements par jour": int(2 * vus / population / len(journal) + 0.5),
    }


def message(reponse, resultat):
    ecart = abs(reponse - resultat)
    if ecart <= 10:
        return "Bravo !"
    if ecart <= 30:
        return "Pas mal !"
    return "Tu peux faire mieux."
