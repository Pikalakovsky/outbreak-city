# Outbreak City

Sur les 1 000 habitants du port, 8 sont déjà contagieux. La fête approche. Avec 88 crédits, peux-tu rester sous le seuil de 100 personnes contagieuses à la fois pendant 24 jours ?

[![Télécharger le jeu](telecharger.svg)](https://github.com/Pikalakovsky/outbreak-city/releases/latest/download/Outbreak-City.html)

1. Clique sur **Télécharger le jeu**.
2. Dans **Téléchargements**, double-clique sur `Outbreak-City.html`.
3. Choisis une mesure ou clique sur **Attendre**. Chaque tour dure 3 jours.

Le jeu s’ouvre dans ton navigateur et fonctionne hors ligne, sans installation.

![Jour 18. Il reste 12 crédits avant la finale au stade.](port.png)

## Questions pour l’oral

### 1. À quoi sert la carte dans le calcul des contaminations ?

Elle n’intervient pas dans le calcul. Elle me permet de voir qui peut encore attraper le virus, qui est contagieux et qui a guéri.

Le programme calcule le risque de départ à partir du nombre de personnes contagieuses dans toute la ville. Le risque calculé ne change pas si une personne contagieuse habite dans mon immeuble ou de l’autre côté de la rivière. C’est une limite du modèle. En réalité, je croise bien plus souvent mes proches qu’un inconnu à l’autre bout de la ville.

### 2. Les masques sont donc plus efficaces que la ventilation, 55 % contre 25 % ?

Non. Les 55 % et les 25 % sont des valeurs choisies pour équilibrer le jeu. Le programme s’en sert pour calculer les contaminations. Il ne peut donc pas prouver que ces valeurs sont justes dans la réalité.

Même dans le jeu, la durée compte. Les masques réduisent le risque de 55 % pendant 3 jours. La ventilation le réduit de 25 % jusqu’à la fin de la partie. Si je l’achète au tour 1, elle agit pendant 24 jours.

## Voir le code Python

[Ouvrir le notebook dans Google Colab](https://colab.research.google.com/github/Pikalakovsky/outbreak-city/blob/main/Outbreak_City.ipynb) · [Lire les règles de la simulation](modele.py)

Le virus est fictif. La version hors ligne propose 3 séries de tirages au sort (graines 42, 17 et 43). Pour choisir une autre graine, utilise Colab ou Streamlit.

<details>
<summary>Lancer Streamlit ou refaire le fichier à télécharger</summary>

Avec Python 3.13, ouvre un terminal dans le dossier du projet.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Sous Windows, tu peux aussi double-cliquer sur `Jouer.cmd`.

La commande `python exporter.py` calcule les suites de décisions possibles avec le modèle Python et crée `Outbreak-City.html`. Le navigateur affiche les résultats de chaque choix en JavaScript.

</details>
