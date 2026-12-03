# Analyse et prévision des dépenses personnelles

Je voulais savoir où part mon argent chaque mois, et voir si on peut prévoir ce que je vais dépenser les mois suivants. J'ai donc pris presque 4 ans de relevés (janvier 2023 à novembre 2026), je les ai nettoyés, analysés, puis j'ai testé plusieurs méthodes de prévision.

## Les données

Je n'avais pas envie de mettre mes vrais relevés sur GitHub, donc `data/releves_bancaires.csv` est généré par `generer_donnees.py`. J'ai essayé de coller au maximum à un vrai budget en Île-de-France (loyer, EDF plus cher l'hiver, Navigo avec les hausses chaque année, abonnements, courses, restos, vacances l'été...) et à un vrai export de banque, avec ses défauts : séparateur `;`, virgules décimales, catégories écrites de 34 façons différentes, des catégories vides et quelques doublons. Il y a une seed, donc le fichier est toujours le même.

## Lancer le projet

```
pip install -r requirements.txt
python generer_donnees.py
python nettoyage.py
python analyse.py
python prevision.py
```

La première ligne est facultative, les CSV sont déjà dans `data/`. Les résultats de la prévision sont aussi dans `resultats_prevision.txt`.

## Nettoyage

J'ai supprimé les 14 doublons et ramené les catégories à 11, en passant tout en minuscules sans accents et avec une petite table de synonymes ("courses" devient "alimentation", par exemple). Pour les 69 catégories vides, je les retrouve avec des mots-clés dans le libellé (LOYER, NAVIGO, PHARMACIE...) ou, à défaut, avec la catégorie habituelle du même commerçant. J'ai aussi ajouté une colonne pour séparer les dépenses fixes (loyer, abonnements, Navigo...) du reste.

## Ce que montre l'analyse

En moyenne je dépense 1 919 EUR par mois.

| Catégorie | Par mois | Part |
|---|---|---|
| logement | 747 | 38,9 % |
| alimentation | 403 | 21,0 % |
| restaurants | 238 | 12,4 % |
| shopping | 150 | 7,8 % |
| transport | 113 | 5,9 % |
| voyages | 76 | 4,0 % |
| abonnements | 70 | 3,6 % |
| autres (loisirs, retraits, santé, cadeaux) | 122 | 6,3 % |

Logement et courses font plus de 60 % du budget, et presque la moitié (48 %) part en dépenses fixes avant même que je fasse un achat. Ce qui m'a le plus surpris, ce sont les restos : 238 EUR par mois, dont environ 52 EUR rien qu'en Uber Eats et Deliveroo. Si je dois économiser quelque part, c'est là.

Côté saison, il y a trois mois plus chers que les autres : septembre (+16 %, la rentrée, et l'ordi acheté en 2024), juin (+13 %, je réserve les vacances un mois avant) et janvier (+11 %, les soldes). Août est l'un des moins chers puisque je ne suis pas là une partie du mois. Et contrairement à ce que je pensais, décembre n'a rien d'exceptionnel.

Le samedi est de loin le jour où je dépense le plus, et le week-end représente 36 % des dépenses variables alors qu'il ne fait que 29 % des jours.

## Prévision

J'ai gardé les 6 derniers mois (juin à novembre 2026) pour tester, et vérifié en plus avec une validation glissante sur les 12 derniers mois (on prévoit chaque mois à partir de tout ce qui précède). J'ai essayé 11 méthodes, des plus simples (dernier mois, moyennes) jusqu'à Holt-Winters, SARIMA et une régression Ridge.

| Méthode | Erreur moyenne (test 6 mois) | Erreur moyenne (glissante) |
|---|---|---|
| Moyenne 12 mois | 136 EUR | 132 EUR |
| Moyenne mobile 3 mois | 117 EUR | 166 EUR |
| Naïf saisonnier | 183 EUR | 209 EUR |
| Ridge tendance + mois | 196 EUR | 206 EUR |
| SARIMA | 243 EUR | 251 EUR |
| Holt-Winters | 250 EUR | 254 EUR |

Je m'attendais à ce que Holt-Winters ou SARIMA gagnent vu la saisonnalité, mais c'est l'inverse : les modèles saisonniers sont les pires. Avec seulement 3 ans d'historique, ils apprennent des événements ponctuels (l'ordi de septembre 2024 par exemple) et les répètent l'année d'après. J'ai aussi testé une idée qui me paraissait maligne, prévoir le fixe à part puisque je le connais et ne modéliser que le variable, mais elle sous-estime trop.

Je garde la moyenne des 12 derniers mois, la plus régulière sur les deux validations, avec une erreur autour de 130 EUR (moins de 7 %). Elle prévoit 1 930 EUR par mois de décembre 2026 à mai 2027, à environ 190 EUR près, donc à peu près 11 600 EUR sur 6 mois.

## Pour aller plus loin

- Plus d'historique, pour laisser une vraie chance aux modèles saisonniers
- Prévoir catégorie par catégorie plutôt que le total
- Retirer les grosses dépenses exceptionnelles avant d'entraîner
- Ajouter les revenus pour suivre l'épargne
- Catégoriser les transactions avec un petit modèle de NLP au lieu de mots-clés