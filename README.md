# Analyse et prévision des dépenses personnelles

L'idée de départ était simple : savoir où part mon argent chaque mois et voir si on peut prévoir combien je vais dépenser les mois suivants. J'ai pris environ 4 ans de relevés bancaires (janvier 2023 à novembre 2026), je les ai nettoyés, analysés, puis j'ai testé plusieurs méthodes de prévision sur le total mensuel.

## Les données

Je ne voulais pas mettre mes vrais relevés sur GitHub, donc le fichier `data/releves_bancaires.csv` est généré par `generer_donnees.py`. J'ai essayé de le rendre le plus proche possible d'un vrai export de banque et d'un vrai budget de jeune en Île-de-France :

- loyer prélevé le 5 du mois (650 EUR, puis 720 EUR après un déménagement en septembre 2024), EDF plus cher en hiver, assurance habitation
- Navigo avec les vraies hausses de prix chaque année, forfait mobile, box, Spotify, Netflix (avec une pause de quelques mois), salle de sport pendant un an et demi
- courses, restos, livraison, shopping, loisirs, santé, retraits... avec plus de sorties le week-end et un peu d'inflation sur les courses
- des vacances l'été (réservées environ un mois avant), quelques week-ends, des cadeaux en décembre
- quelques grosses dépenses ponctuelles (un ordi, un passage chez IKEA, le dentiste) et des remboursements

Et surtout, le fichier a les défauts d'un vrai export : séparateur `;`, virgule comme séparateur décimal, dates au format jj/mm/aaaa, montants négatifs pour les débits, catégories écrites n'importe comment ("Alimentation", "alimentation", "Courses", "ALIMENTATION "...), environ 4 % de catégories vides et 14 lignes en double. Le script est fixé avec une seed, donc il redonne exactement le même fichier à chaque fois.

Colonnes du fichier brut : `Date`, `Libelle`, `Categorie`, `Montant`, `Moyen` (CB, Prelevement, Virement, Retrait).

## Contenu du repo

- `data/releves_bancaires.csv` : le relevé brut (1943 lignes)
- `data/depenses_propres.csv` : le relevé après nettoyage
- `generer_donnees.py` : génère le relevé brut
- `nettoyage.py` : nettoie le relevé et crée `depenses_propres.csv`
- `analyse.py` : toute l'analyse, affichée dans la console
- `prevision.py` : comparaison des méthodes de prévision et prévision des 6 prochains mois
- `resultats_prevision.txt` : la sortie de `prevision.py`
- `requirements.txt`

Pour tout relancer :

```
pip install -r requirements.txt
python generer_donnees.py
python nettoyage.py
python analyse.py
python prevision.py
```

La première étape est facultative, les deux CSV sont déjà dans `data/`.

## Nettoyage

Ce que fait `nettoyage.py` :

1. lecture avec le bon séparateur et la virgule décimale, conversion des dates
2. suppression des doublons exacts : 14 lignes enlevées, il en reste 1929
3. harmonisation des catégories : minuscules, sans accents, espaces enlevés, et une table de synonymes (courses devient alimentation, sorties devient restaurants, telecom devient abonnements, etc.). On passe d'une trentaine d'orthographes différentes à 11 catégories
4. les 69 catégories vides sont retrouvées à partir du libellé, d'abord avec des mots-clés (LOYER, NAVIGO, SPOTIFY, PHARMACIE...) puis, pour ce qui reste, avec la catégorie la plus fréquente du même commerçant ailleurs dans le relevé. Au final il ne reste aucune ligne sans catégorie
5. les montants sont passés en positif pour les dépenses, les remboursements deviennent négatifs, comme ça ils se déduisent tout seuls des totaux
6. ajout d'une colonne `fixe` pour les dépenses récurrentes (loyer, EDF, assurance, Navigo, abonnements, salle de sport), plus l'année, le mois et le jour de la semaine

Un petit défaut que j'ai laissé : quand un resto pendant les vacances n'a pas de catégorie, il est rangé dans "restaurants" alors que la banque l'aurait sûrement mis dans "voyages". Ça concerne quelques lignes, ça ne change rien aux conclusions.

## Analyse

### En gros

Sur les 47 mois, ça fait 90 195 EUR de dépenses, soit **1 919 EUR par mois** en moyenne. Il y a eu 4 remboursements pour un total de 254 EUR.

| Année | Total | Mois | Moyenne mensuelle |
|---|---|---|---|
| 2023 | 21 308 | 12 | 1 776 |
| 2024 | 25 052 | 12 | 2 088 |
| 2025 | 22 596 | 12 | 1 883 |
| 2026 | 21 240 | 11 | 1 931 |

2024 est l'année la plus chère, mais c'est surtout à cause de l'ordinateur (1 149 EUR en septembre) et de la hausse de loyer qui démarre cette année là.

### Par catégorie

| Catégorie | Total | Par mois | Part |
|---|---|---|---|
| logement | 35 121 | 747 | 38,9 % |
| alimentation | 18 939 | 403 | 21,0 % |
| restaurants | 11 177 | 238 | 12,4 % |
| shopping | 7 070 | 150 | 7,8 % |
| transport | 5 306 | 113 | 5,9 % |
| voyages | 3 590 | 76 | 4,0 % |
| abonnements | 3 286 | 70 | 3,6 % |
| loisirs | 2 670 | 57 | 3,0 % |
| retrait | 1 730 | 37 | 1,9 % |
| santé | 721 | 15 | 0,8 % |
| cadeaux | 584 | 12 | 0,6 % |

Le logement prend presque 40 % du budget à lui tout seul, ce qui est assez normal en région parisienne. Avec les courses, on dépasse 60 %.

Ce qui m'a le plus marqué c'est les restaurants : 238 EUR par mois, plus que le transport et le shopping. Rien que la livraison (Uber Eats et Deliveroo) représente 104 commandes et 2 468 EUR sur la période, soit à peu près 52 EUR par mois. C'est clairement le premier poste sur lequel je pourrais faire des économies.

### Fixe et variable

| | Par mois |
|---|---|
| Dépenses fixes | 917 EUR |
| Dépenses variables | 1 002 EUR |

Le fixe représente 47,8 % du total. Concrètement ça veut dire que presque la moitié du budget part avant même d'avoir acheté quoi que ce soit, et que la marge de manoeuvre se joue uniquement sur l'autre moitié.

Le fixe a augmenté au fil du temps (loyer, Navigo, Spotify et Netflix qui augmentent leurs prix), et il a un peu baissé mi 2025 quand j'ai arrêté la salle de sport. On le voit dans la catégorie loisirs qui passe de 80 EUR par mois en 2024 à 27 EUR en 2026.

### Saisonnalité

Moyenne des dépenses selon le mois de l'année :

| Mois | Moyenne | Écart à la moyenne |
|---|---|---|
| janvier | 2 122 | +10,6 % |
| février | 1 807 | -5,8 % |
| mars | 1 901 | -0,9 % |
| avril | 1 820 | -5,2 % |
| mai | 1 753 | -8,6 % |
| juin | 2 173 | +13,2 % |
| juillet | 1 972 | +2,7 % |
| août | 1 738 | -9,5 % |
| septembre | 2 234 | +16,4 % |
| octobre | 1 774 | -7,5 % |
| novembre | 1 849 | -3,7 % |
| décembre | 1 874 | -2,3 % |

Trois pics qui s'expliquent bien :
- **septembre**, la rentrée avec plus de shopping (et l'ordi en 2024, d'où un max à 3 313 EUR)
- **juin**, parce que c'est là que je paie le logement et le train des vacances d'été, un mois avant de partir
- **janvier**, avec les soldes (novembre a aussi un peu plus de shopping avec le Black Friday, mais pas assez pour que le mois sorte du lot)

Août est par contre un des mois les moins chers, je suis absent une partie du mois donc moins de courses et de sorties. Et surprise, décembre n'est pas du tout le mois le plus cher alors que je m'attendais à l'inverse. Les cadeaux restent assez modestes (12 EUR par mois lissé sur l'année) et ça ne suffit pas à faire décoller le mois.

Par contre ces écarts restent faibles par rapport à la variabilité d'une année sur l'autre. Par exemple janvier varie entre 1 669 et 2 541 EUR selon l'année. Ça aura son importance pour la prévision.

### Jours de la semaine

En enlevant les prélèvements, le samedi est de loin le jour où je dépense le plus (49 EUR par semaine en moyenne contre 26 à 33 EUR les jours de semaine). Le week-end représente 36,4 % des dépenses variables alors qu'il ne fait que 28,6 % des jours.

### Dépenses inhabituelles

J'ai repéré les dépenses qui dépassent la moyenne de leur catégorie + 3 écarts-types. On retrouve bien les achats ponctuels : l'ordinateur (1 149 EUR), les Airbnb des vacances (autour de 450 EUR), IKEA (386 EUR), le dentiste (230 EUR, en partie remboursé ensuite). Le reste ce sont surtout de grosses courses chez Lidl ou Auchan (120 à 150 EUR), ce qui n'a rien d'anormal. La méthode est simple mais elle fait le travail.

Mois le plus cher : septembre 2024 (3 313 EUR). Mois le moins cher : octobre 2025 (1 491 EUR).

## Prévision

Objectif : prévoir le total dépensé chaque mois. J'ai gardé les 6 derniers mois (juin à novembre 2026) comme test, et entraîné sur les 41 mois d'avant.

Méthodes testées :
- naïf : on reprend le dernier mois
- naïf saisonnier : on reprend le même mois de l'année précédente
- moyenne mobile sur 3 mois
- moyenne sur les 12 derniers mois
- moyenne 12 mois multipliée par un coefficient saisonnier (calculé sur les années du train)
- régression Ridge avec une tendance + une variable par mois
- Holt-Winters (tendance amortie + saisonnalité additive)
- SARIMA (1,0,0)(0,1,1)12
- une approche "fixe connu + variable prévue" : comme je connais à peu près mes prélèvements à l'avance, je prévois le fixe à part (même mois l'an dernier, corrigé de l'évolution sur un an) et je ne prévois avec un modèle que la partie variable

### Test sur les 6 derniers mois

| Méthode | MAE | RMSE | MAPE | Biais |
|---|---|---|---|---|
| Moyenne mobile 3 mois | 116,7 | 156,2 | 5,6 % | -48,9 |
| Moyenne 12 mois | 135,8 | 188,1 | 6,5 % | -115,8 |
| Fixe connu + variable moy. 12 mois | 156,9 | 211,7 | 7,5 % | -151,2 |
| Naïf | 175,5 | 229,6 | 8,4 % | -175,3 |
| Naïf saisonnier | 182,6 | 274,5 | 9,0 % | -147,0 |
| Ridge tendance + mois | 196,1 | 247,7 | 10,1 % | +28,4 |
| SARIMA | 242,5 | 314,2 | 12,6 % | +111,7 |
| Fixe connu + variable Holt-Winters | 250,0 | 302,7 | 12,9 % | -6,8 |
| Holt-Winters | 250,4 | 312,7 | 12,9 % | +21,4 |
| Fixe connu + variable moy. x saison | 260,0 | 293,8 | 13,1 % | -116,4 |
| Moyenne 12 mois x saison | 261,4 | 296,0 | 13,2 % | -82,3 |

(Le biais c'est prévision moins réel en moyenne, donc négatif = le modèle sous-estime.)

Comme 6 mois de test c'est peu, j'ai aussi fait une validation glissante : pour chacun des 12 derniers mois, on entraîne sur tout ce qui précède et on prévoit uniquement le mois suivant.

| Méthode | MAE | RMSE | MAPE |
|---|---|---|---|
| Moyenne 12 mois | 131,6 | 178,7 | 6,6 % |
| Moyenne mobile 3 mois | 166,3 | 190,2 | 8,4 % |
| Ridge tendance + mois | 205,6 | 271,9 | 10,9 % |
| Naïf saisonnier | 209,0 | 292,9 | 11,0 % |
| Naïf | 223,4 | 262,7 | 11,6 % |
| Fixe connu + variable moy. x saison | 243,8 | 291,6 | 12,6 % |
| SARIMA | 250,5 | 345,8 | 13,5 % |
| Moyenne 12 mois x saison | 251,0 | 303,7 | 13,0 % |
| Holt-Winters | 254,1 | 336,6 | 13,5 % |

### Ce que j'en retiens

Honnêtement je pensais que Holt-Winters ou SARIMA allaient gagner, puisqu'on voyait une saisonnalité dans l'analyse. Mais non, ce sont les deux moyennes toutes bêtes qui sont devant, sur les deux validations. Tous les modèles qui essaient de reproduire la saisonnalité font moins bien que ceux qui l'ignorent.

Je pense que c'est parce que la saisonnalité est réelle mais trop bruitée. Avec seulement 3 ans d'historique pour apprendre chaque mois, un modèle saisonnier se cale sur des événements qui ne se reproduisent pas (l'ordi de septembre 2024, un janvier 2024 avec énormément de courses et de shopping...) et il les reprojette l'année suivante. La moyenne, elle, lisse tout ça.

L'approche fixe + variable ne gagne pas non plus, ce qui m'a un peu déçu parce que l'idée me paraissait logique. Le problème c'est qu'elle sous-estime beaucoup (biais de -151 EUR), surtout parce que la partie variable a été plutôt haute en juin et octobre 2026.

Pour choisir entre les deux moyennes, j'ai fait la moyenne de la MAE sur les deux validations :

| Méthode | MAE moyenne |
|---|---|
| **Moyenne 12 mois** | **133,7** |
| Moyenne mobile 3 mois | 141,5 |
| Naïf saisonnier | 195,8 |

Je garde donc la **moyenne des 12 derniers mois**. Elle est première en validation glissante, deuxième sur le test, et c'est la plus stable des deux. Son défaut, c'est qu'elle a tendance à sous-estimer un peu, comme presque tous les modèles ici, puisque les dépenses montent doucement avec le temps.

### Prévision de décembre 2026 à mai 2027

| Mois | Prévision | Fourchette (+/- 1 RMSE) |
|---|---|---|
| décembre 2026 | 1 930 | 1 742 - 2 118 |
| janvier 2027 | 1 930 | 1 742 - 2 118 |
| février 2027 | 1 930 | 1 742 - 2 118 |
| mars 2027 | 1 930 | 1 742 - 2 118 |
| avril 2027 | 1 930 | 1 742 - 2 118 |
| mai 2027 | 1 930 | 1 742 - 2 118 |

Soit environ **11 580 EUR sur les 6 prochains mois**. La prévision est plate, c'est le principe d'une moyenne. En pratique je m'attends à un janvier un peu au dessus (soldes) et à un mois de mai en dessous, mais d'après les tests, essayer de le modéliser fait plus de mal que de bien.

## Conclusion

- Je dépense en moyenne un peu plus de 1 900 EUR par mois, dont presque la moitié est fixe.
- Logement et alimentation font plus de 60 % du budget. Le poste le plus facile à réduire, c'est les restaurants et surtout la livraison (environ 52 EUR par mois).
- Il y a des pics en septembre, juin et janvier, mais ils sont faibles par rapport aux variations d'une année sur l'autre.
- Pour prévoir le mois suivant, une simple moyenne sur 12 mois fait mieux que Holt-Winters, SARIMA ou une régression, avec une erreur moyenne d'environ 130 EUR (moins de 7 %).

## Pistes d'amélioration

- Avoir plus d'historique. Avec 6 ou 7 ans de données, les modèles saisonniers auraient sûrement de meilleures chances.
- Prévoir catégorie par catégorie au lieu du total. Certaines catégories sont très régulières (courses, abonnements) et d'autres pas du tout (voyages, shopping).
- Retirer les grosses dépenses exceptionnelles avant d'entraîner les modèles, puis les rajouter à la main si on sait qu'elles vont arriver.
- Ajouter les revenus pour suivre aussi l'épargne et faire de vraies alertes de budget.
- Classer automatiquement les transactions à partir du libellé avec un petit modèle de NLP, plutôt qu'avec des mots-clés écrits à la main.
