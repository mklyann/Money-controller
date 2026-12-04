# Analyse et prévision des dépenses personnelles

Je voulais savoir où part mon argent chaque mois, et voir si on peut prévoir ce que je vais dépenser le mois suivant. J'ai pris presque 4 ans de relevés (janvier 2023 à novembre 2026), je les ai nettoyés, analysés, puis j'ai comparé plusieurs modèles de prévision avec un vrai protocole d'évaluation.

Tout le projet est dans un seul notebook : **[money_controller.ipynb](money_controller.ipynb)**. Il est déjà exécuté, les résultats et les graphiques sont visibles directement sur GitHub.

## Contenu du notebook

1. Chargement et état des données brutes
2. Nettoyage
3. Analyse exploratoire
4. Feature engineering
5. Protocole d'évaluation
6. Entraînement des modèles
7. Résultats et comparaison
8. Prévision des 6 prochains mois
9. Conclusion

## Les données

Je n'avais pas envie de mettre mes vrais relevés sur GitHub, donc `data/releves_bancaires.csv` est généré par `data/generer_donnees.py`. Il colle au maximum à un vrai budget en Île-de-France (loyer, EDF plus cher l'hiver, Navigo qui augmente chaque année, abonnements, courses, restos, vacances l'été...) et à un vrai export de banque, avec ses défauts : séparateur `;`, virgules décimales, catégories écrites de 34 façons différentes, 69 catégories vides et 14 doublons. Il y a une seed, donc le fichier est toujours le même.

## Lancer le projet

```
pip install -r requirements.txt
jupyter notebook money_controller.ipynb
```

## Nettoyage

- suppression des 14 doublons ;
- 34 orthographes de catégories ramenées à 11 (minuscules, sans accents, table de synonymes) ;
- les 69 catégories vides retrouvées par mots-clés dans le libellé, ou à défaut par la catégorie habituelle du commerçant ;
- séparation des dépenses fixes (loyer, abonnements, Navigo...) et variables ;
- repérage des achats exceptionnels (ordinateur, meuble, dentiste) avec un critère robuste par catégorie.

## Ce que montre l'analyse

En moyenne je dépense 1 919 EUR par mois, dont 48 % de dépenses fixes.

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

Les restos m'ont surpris : 238 EUR par mois, dont 53 EUR en livraison. Janvier (soldes), juin (réservation des vacances) et septembre (rentrée) sont les mois les plus chers, et le samedi est de loin le jour où je dépense le plus.

## Feature engineering

Le but est de prévoir, à la fin d'un mois, la dépense totale du mois suivant. Les variables n'utilisent que ce qui est connu à ce moment-là (tout l'historique est décalé d'un mois pour éviter les fuites) :

- moyennes glissantes sur 3, 6 et 12 mois de la dépense courante (hors fixe et hors achats exceptionnels) et volatilité sur 6 mois ;
- dépense du mois précédent et du même mois l'an dernier ;
- fixe prévu du mois (loyer, abonnements et échéancier connus d'avance) ;
- calendrier : nombre de jours de week-end, encodage cyclique du mois, indicateurs rentrée / juin / soldes / été, tendance.

J'ai aussi testé une deuxième approche au niveau du jour (environ 1 400 lignes au lieu de 41) avec des variables calendaires, en sommant ensuite les prévisions journalières.

## Évaluation

- Réglage des hyperparamètres avec `GridSearchCV` et `TimeSeriesSplit` sur la période d'entraînement seulement.
- Évaluation finale en validation glissante sur les 12 derniers mois (décembre 2025 à novembre 2026) : chaque mois, le modèle est réentraîné sur tout le passé puis prévoit le mois suivant.
- Métriques : MAE, RMSE, MAPE, biais et gain par rapport à la prévision naïve.

| Modèle | MAE | RMSE | MAPE | Gain vs naïf |
|---|---|---|---|---|
| Moyenne 12 mois | 132 EUR | 179 EUR | 6,6 % | 41 % |
| Gradient Boosting | 139 EUR | 185 EUR | 7,2 % | 38 % |
| Ridge | 149 EUR | 183 EUR | 7,6 % | 34 % |
| Random Forest | 151 EUR | 201 EUR | 7,8 % | 33 % |
| Random Forest journalier | 176 EUR | 234 EUR | 9,2 % | 21 % |
| Naïf saisonnier (N-12) | 209 EUR | 293 EUR | 11,0 % | 6 % |
| Naïf (mois précédent) | 223 EUR | 263 EUR | 11,6 % | 0 % |
| SARIMA | 250 EUR | 346 EUR | 13,5 % | -12 % |
| Holt-Winters | 260 EUR | 345 EUR | 13,8 % | -16 % |

## Conclusion

Les modèles de machine learning battent nettement les références naïves et les modèles de séries temporelles, mais pas la simple moyenne des 12 derniers mois. L'écart avec le Gradient Boosting (7 EUR sur 12 mois) n'est pas significatif, donc je garde le modèle le plus simple. Avec seulement 41 mois exploitables et une grosse part de variations imprévisibles d'un mois à l'autre, il y a trop peu de signal pour qu'un modèle complexe fasse mieux. Holt-Winters et SARIMA sont les pires : ils recopient les événements ponctuels de l'année précédente.

Prévision retenue : environ **1 930 EUR par mois** de décembre 2026 à mai 2027, soit 11 600 EUR sur 6 mois, avec un risque plutôt orienté à la hausse.

## Pour aller plus loin

- Plus d'historique pour laisser une vraie chance aux modèles saisonniers et au machine learning
- Prévoir catégorie par catégorie plutôt que le total
- Ajouter les revenus pour suivre l'épargne
- Catégoriser les transactions avec un petit classifieur de libellés au lieu de mots-clés
