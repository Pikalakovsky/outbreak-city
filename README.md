# Outbreak City

Un virus arrive dans un village de 40 habitants ou dans une ville de 120 habitants. Combien de personnes va-t-il infecter ?

[![Télécharger le jeu](telecharger.svg)](https://github.com/Pikalakovsky/outbreak-city/releases/latest/download/Outbreak-City.html)

1. Clique sur **Télécharger le jeu**.
2. Dans **Téléchargements**, double-clique sur `Outbreak-City.html`.
3. Choisis le lieu, le virus et la durée. Devine le résultat et lance la partie.

Le jeu s'ouvre dans le navigateur, sans installation ni connexion.

![La ville au jour 9 : les malades en rouge, les personnes en incubation en jaune.](capture.png)

## Le R₀

Le R₀ est le nombre moyen de personnes qu'un malade infecte quand personne n'est immunisé. Au-dessus de 1, l'épidémie grandit.

**R₀ = β × k × [P + (D − P) × (1 − S)]**

| | Signification | Grippe | COVID-19 (2020) | Variole |
|---|---|---|---|---|
| β | Transmission par contact proche | 13 % | 20 % | 40 % |
| k | Contacts proches par jour, village / ville | 2,5 / 4 | 2,5 / 4 | 2,5 / 4 |
| D | Jours contagieux | 6 | 7 | 14 |
| I | Incubation en jours | 2 | 5 | 12 |
| P | Jours contagieux sans symptômes | 1 | 2 | 0 |
| S | Gravité : contacts perdus pendant les symptômes | 40 % | 25 % | 70 % |
| M | Mortalité | 0,1 % | 0,7 % | 30 % |
| | **R₀ dans le village** | **1,3** | **2,9** | **4,2** |

Toutes ces valeurs se changent dans le jeu. Un réglage permet aussi de rendre les morts contagieux pendant J jours. La formule ajoute alors M × β × k mort × J.

## Q&A

**Comment le programme sait-il que 2 habitants se croisent ?**
Il range les habitants par case dans un dictionnaire, à chaque étape de la journée. Ceux qui sont sur la même case se croisent. Il compte aussi ceux qui passent face à face.

**Pourquoi l'incubation est-elle absente de la formule ?**
Elle ne change pas le nombre de personnes infectées par un malade. Elle retarde le moment où il devient contagieux, donc elle ralentit l'épidémie.

**Pourquoi un virus grave peut-il moins circuler ?**
Un malade très fatigué reste chez lui et croise moins de monde. Avec S = 70 %, un jour de symptômes compte pour 0,3 jour.

**Pourquoi le même réglage donne-t-il des résultats différents ?**
Chaque contact est tiré au sort. Avec le COVID-19 dans le village, sur 100 parties de 2 semaines, 80 finissent entre 3 % et 55 % d'infectés.

**Partager le marché entre la place et le quai, est-ce utile ?**
En moyenne, oui. Dans le même village, la part d'infectés passe de 30 % à 19 %. Le résultat est meilleur dans 65 parties sur 100 et moins bon dans 29.

**Quelles sont les limites du modèle ?**
Tous les habitants vivent la même journée. Il n'y a ni école, ni hôpital, ni vaccin. β, k et S sont choisis pour retrouver les R₀ publiés. La variole reste contagieuse 3 à 4 semaines et le jeu en garde 14 jours. Le jeu ne prévoit aucune épidémie réelle.

## Le code

[Ouvrir le notebook dans Google Colab](https://colab.research.google.com/github/Pikalakovsky/outbreak-city/blob/main/Outbreak_City.ipynb)

| Fichier | Rôle |
|---|---|
| `village.py` | Les règles en Python |
| `moteur.js` | Les mêmes règles pour le navigateur |
| `page.html` | L'écran du jeu |
| `exporter.py` | Fabrique le jeu et le notebook |
| `tests.py` | Vérifie les règles et compare Python au navigateur |

Après un changement dans `village.py`, lance `python exporter.py` puis `python tests.py`. Si un calcul change, corrige aussi `moteur.js`.

## Sources

- COVID-19 : [R₀ et incubation](https://pmc.ncbi.nlm.nih.gov/articles/PMC9832936), [mortalité](https://pubmed.ncbi.nlm.nih.gov/33007452)
- Grippe : [R₀](https://pmc.ncbi.nlm.nih.gov/articles/PMC4169819/), [durées](https://www.cdc.gov/flu/about/keyfacts.htm), [mortalité](https://www.cdc.gov/flu/about/burden/past-seasons.html)
- Variole : [R₀](https://pubmed.ncbi.nlm.nih.gov/11742399/), [incubation et mortalité](https://www.cdc.gov/smallpox/clinicians/clinical-disease.html), [durée](https://www.cdc.gov/smallpox/signs-symptoms/index.html)
