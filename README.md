# Outbreak City · De proche en proche

Dans un village de 40 habitants, 1 personne est contagieuse. Demain, tout le monde va au marché. Si le virus reste le même, pourquoi l'épidémie change-t-elle quand on déplace le marché ?

[![Télécharger le jeu](telecharger.svg)](https://github.com/Pikalakovsky/outbreak-city/releases/latest/download/Outbreak-City.html)

1. Clique sur **Télécharger le jeu**.
2. Dans **Téléchargements**, double-clique sur `Outbreak-City.html`.
3. Choisis où installer le marché, écris ton hypothèse et joue la journée.

Le jeu s'ouvre dans ton navigateur et fonctionne hors ligne, sans installation.

![Les trajets de 2 essais superposés. En violet, le marché réparti envoie plus d'habitants sur le pont.](capture.png)

## Démonstration en 3 minutes

| Temps | À faire | Question pour la classe |
|---|---|---|
| 0 à 1 min | Laisse le marché sur la place et joue le jour 1. Mets sur pause quand un cercle rouge apparaît. | Qui a pu rencontrer la personne contagieuse ? |
| 1 à 2 min | Clique sur **Revenir au matin**. Répartis le marché entre la place et le quai, puis rejoue. | Le pont va-t-il se remplir ? |
| 2 à 3 min | Coche **Superposer les trajets** et compare les 2 colonnes. | A-t-on réduit les rencontres ou déplacé la foule ? |

Dans le village n° 12, répartir le marché fait passer les rencontres de 436 à 358. Le nombre d'habitants sur le pont double, de 10 à 20. Le plan réduit donc les rencontres et déplace aussi une partie de la foule.

## Questions pour l'oral

### 1. Comment le programme sait-il que 2 habitants se rencontrent ?

Chaque habitant occupe 1 case à chaque étape. Le programme range les habitants par case dans un dictionnaire. Ceux qui partagent la même case se rencontrent. Il existe un 2ᵉ cas. Sur le pont, 2 personnes face à face échangent leurs cases sans jamais être ensemble sur la même. Le programme compte aussi cette rencontre.

### 2. Un contact suffit-il pour être infecté ?

Non. Chaque contact à risque donne lieu à un tirage au sort, avec 5 chances sur 100 au départ. On peut suivre un habitant qui a croisé un malade et qui reste vert.

### 3. Comment savoir si le résultat vient du plan ou du hasard ?

Les 2 essais utilisent les mêmes tirages. Une seule partie peut quand même tromper. Le bouton **Simuler 100 villages** joue la même semaine 100 fois. Répartir le marché réduit le nombre d'infectés dans 74 villages, l'augmente dans 17 et ne change rien dans 9.

### 4. Quelles sont les limites du modèle ?

Les habitants suivent tous la même journée et les chiffres sont inventés. Le jeu montre l'effet d'une règle de rencontre. Il ne prévoit aucune épidémie réelle.

## Voir le code Python

[Ouvrir le notebook dans Google Colab](https://colab.research.google.com/github/Pikalakovsky/outbreak-city/blob/main/Outbreak_City.ipynb) · [Lire les règles du village](village.py)

| Fichier | Rôle |
|---|---|
| `village.py` | Les règles : carte, trajets, rencontres et contagion |
| `moteur.js` | Les mêmes calculs pour le navigateur |
| `page.html` | L'écran du jeu |
| `exporter.py` | Fabrique le jeu à télécharger et le notebook |
| `tests.py` | Vérifie les règles et compare Python au navigateur |

<details>
<summary>Changer une règle</summary>

Modifie `village.py`, puis lance ces 2 commandes dans le dossier du projet.

```bash
python exporter.py
python tests.py
```

Si tu changes un calcul, change-le aussi dans `moteur.js`. Le dernier test signale tout écart entre les 2 fichiers. Il a besoin de Node.js.

</details>
