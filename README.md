# Money Controller

Analyse et prévision de dépenses personnelles. Je voulais savoir où part mon argent chaque mois et s'il est possible de prévoir ce que je vais dépenser le mois suivant, à partir de presque 4 ans de relevés bancaires (janvier 2023 à novembre 2026).

Tout le projet est dans le notebook **[money_controller.ipynb](money_controller.ipynb)**, déjà exécuté : les résultats, les graphiques et la conclusion sont visibles directement sur GitHub.

## Objectifs

- Nettoyer un export bancaire brut et le rendre exploitable
- Comprendre la répartition des dépenses (catégories, fixe et variable, saisonnalité, jours de la semaine)
- Construire des variables pour prévoir la dépense du mois suivant
- Estimer le revenu nécessaire pour vivre les prochaines années en tenant compte de la hausse des prix
- Comparer plusieurs modèles avec un protocole d'évaluation adapté aux séries temporelles

## Les données

Je ne voulais pas publier mes vrais relevés, donc `data/releves_bancaires.csv` est généré par `data/generer_donnees.py` (seed fixe, le fichier est toujours le même). Il imite un budget d'étudiant en Île-de-France (loyer, EDF, Navigo, abonnements, courses, restaurants, vacances...) et les défauts d'un vrai export de banque : séparateur `;`, virgules décimales, catégories écrites de plusieurs façons, catégories vides et doublons.

## Démarche

1. **Nettoyage** : doublons, normalisation des catégories, catégories vides retrouvées à partir du libellé, séparation fixe / variable, repérage des achats exceptionnels
2. **Analyse exploratoire** : catégories, évolution mensuelle, saisonnalité, jours de la semaine
3. **Feature engineering** : moyennes glissantes décalées pour éviter les fuites de données, dépense du mois précédent et de l'an dernier, fixe prévu, variables calendaires ; une seconde approche au niveau du jour
4. **Modèles** : références naïves, Holt-Winters, SARIMA, Ridge, Random Forest, Gradient Boosting, Random Forest journalier
5. **Évaluation** : réglage des hyperparamètres par `GridSearchCV` et `TimeSeriesSplit`, puis validation glissante sur les 12 derniers mois avec MAE, RMSE, MAPE et biais
6. **Prévision** des 6 mois suivants avec un intervalle tiré des erreurs observées
7. **Budget annuel nécessaire** pour 2027 à 2029 : hausse des prix estimée poste par poste par régression (courses, loyer, Navigo, abonnements), validation sur les années passées et intervalle par bootstrap

## Structure

```
money_controller.ipynb      le notebook du projet
data/
  releves_bancaires.csv     relevés bruts
  generer_donnees.py        génération des relevés
requirements.txt
```

## Lancer le projet

```
pip install -r requirements.txt
jupyter notebook money_controller.ipynb
```

## Outils

Python, pandas, NumPy, scikit-learn, statsmodels, Matplotlib, seaborn, Jupyter.
