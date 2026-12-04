import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

random.seed(2023)
np.random.seed(2023)

DEBUT = date(2023, 1, 1)
FIN = date(2026, 11, 30)

COURSES = ["CARREFOUR CITY", "MONOPRIX", "LIDL", "FRANPRIX", "PICARD", "AUCHAN"]
RESTOS = ["BURGER KING", "O TACOS", "SUSHI SHOP", "BRASSERIE LE BALTO", "LE PETIT CAFE",
          "BOULANGERIE PAUL", "STARBUCKS", "KFC", "PIZZA HUT", "BAR LE COMPTOIR"]
LIVRAISON = ["UBER EATS", "DELIVEROO"]
SHOPPING = ["ZARA", "H&M", "DECATHLON", "AMAZON", "FNAC", "UNIQLO", "IKEA", "ACTION"]
LOISIRS = ["UGC CINE CITE", "PATHE", "STEAM", "FNAC SPECTACLES", "BOWLING", "LASER GAME"]

CAT_BANQUE = {
    "Logement": ["Logement", "logement", "LOGEMENT", "Habitation"],
    "Alimentation": ["Alimentation", "alimentation", "Courses", "ALIMENTATION "],
    "Restaurants": ["Restaurants", "Restaurant", "restauration", "Sorties"],
    "Transport": ["Transport", "transports", "TRANSPORT"],
    "Abonnements": ["Abonnements", "abonnement", "Telecom"],
    "Shopping": ["Shopping", "shopping", "Achats"],
    "Loisirs": ["Loisirs", "loisirs", "Culture"],
    "Sante": ["Sante", "Santé", "sante"],
    "Voyages": ["Voyages", "Vacances", "voyage"],
    "Cadeaux": ["Cadeaux", "cadeaux"],
    "Retrait": ["Retrait", "Especes"],
}

lignes = []


def ajout(d, lib, cat, montant, moyen):
    r = random.random()
    if r < 0.04:
        c = ""
    else:
        c = random.choice(CAT_BANQUE[cat]) if random.random() < 0.3 else cat
    lignes.append([d, lib, c, -round(montant, 2), moyen])


def navigo(a):
    return {2023: 84.10, 2024: 86.40, 2025: 88.80, 2026: 90.80}[a]


def spotify(d):
    if d < date(2024, 6, 1):
        return 10.99
    if d < date(2025, 7, 1):
        return 11.12
    return 12.14


def inflation(d):
    mois = (d.year - 2023) * 12 + d.month
    return 1 + 0.004 * mois


d = DEBUT
while d <= FIN:
    a, m, j = d.year, d.month, d.day
    we = d.weekday() >= 5

    if j == 5:
        loyer = 650 if d < date(2024, 9, 1) else 720
        ajout(d, "PRLV SEPA SCI LES TILLEULS LOYER", "Logement", loyer, "Prelevement")
    if j == 8:
        hiver = m in (11, 12, 1, 2, 3)
        ajout(d, "PRLV SEPA EDF", "Logement", np.random.normal(58 if hiver else 36, 4), "Prelevement")
        ajout(d, "PRLV SEPA MAIF ASSURANCE HAB", "Logement", 12.50, "Prelevement")
    if j == 2:
        ajout(d, "PRLV SEPA COMUTITRES NAVIGO", "Transport", navigo(a), "Prelevement")
    if j == 12:
        ajout(d, "PRLV SEPA FREE MOBILE", "Abonnements", 15.99, "Prelevement")
        ajout(d, "PRLV SEPA FREEBOX", "Abonnements", 29.99, "Prelevement")
    if j == 18:
        ajout(d, "CB SPOTIFY", "Abonnements", spotify(d), "CB")
    if j == 21 and not (date(2024, 3, 1) <= d < date(2024, 9, 1)):
        ajout(d, "CB NETFLIX.COM", "Abonnements", 13.49 if a < 2025 else 14.99, "CB")
    if j == 1 and date(2023, 10, 1) <= d < date(2025, 6, 1):
        ajout(d, "PRLV SEPA BASIC FIT", "Loisirs", 29.99, "Prelevement")

    p_course = 0.30 if not we else 0.42
    if random.random() < p_course:
        mag = random.choice(COURSES)
        base = np.random.gamma(3.2, 9.5)
        if mag in ("LIDL", "AUCHAN"):
            base *= 1.6
        ajout(d, "CB " + mag, "Alimentation", max(3.5, base * inflation(d)), "CB")

    p_resto = 0.55 if we else 0.28
    if m in (7, 8):
        p_resto *= 0.7
    if random.random() < p_resto:
        ajout(d, "CB " + random.choice(RESTOS), "Restaurants", max(2.8, np.random.gamma(2.2, 7.5)), "CB")
    if random.random() < (0.12 if we else 0.06):
        ajout(d, "CB " + random.choice(LIVRAISON), "Restaurants", np.random.uniform(14, 34), "CB")

    if random.random() < 0.05:
        ajout(d, "CB UBER TRIP", "Transport", np.random.uniform(9, 28), "CB")

    p_shop = 0.07
    if m in (1, 9, 11):
        p_shop = 0.13
    if random.random() < p_shop:
        ajout(d, "CB " + random.choice(SHOPPING), "Shopping", np.random.gamma(2.0, 22), "CB")

    if random.random() < (0.10 if we else 0.04):
        ajout(d, "CB " + random.choice(LOISIRS), "Loisirs", np.random.uniform(8, 45), "CB")

    if random.random() < 0.03:
        if random.random() < 0.6:
            ajout(d, "CB PHARMACIE DU MARCHE", "Sante", np.random.uniform(4, 25), "CB")
        else:
            ajout(d, "CB DR MARTIN MEDECIN", "Sante", 30.0, "CB")

    if random.random() < 0.035:
        ajout(d, "RETRAIT DAB", "Retrait", random.choice([20, 20, 40, 50]), "Retrait")

    if m == 12 and 5 <= j <= 23 and random.random() < 0.3:
        ajout(d, "CB " + random.choice(["AMAZON", "FNAC", "NATURE ET DECOUVERTES", "SEPHORA"]),
              "Cadeaux", np.random.uniform(15, 70), "CB")

    d += timedelta(days=1)

for a in range(2023, 2027):
    depart = date(a, 7, random.randint(10, 20))
    ajout(depart - timedelta(days=40), "CB SNCF CONNECT", "Voyages", np.random.uniform(70, 140), "CB")
    ajout(depart - timedelta(days=35), "CB AIRBNB", "Voyages", np.random.uniform(280, 480), "CB")
    for k in range(7):
        jour = depart + timedelta(days=k)
        ajout(jour, "CB " + random.choice(RESTOS[:5] + ["CARREFOUR MARKET"]), "Voyages",
              np.random.uniform(12, 45), "CB")
    hiver = date(a, 2, random.randint(10, 20))
    if hiver <= FIN:
        ajout(hiver - timedelta(days=20), "CB SNCF CONNECT", "Voyages", np.random.uniform(50, 100), "CB")
    oct_ = date(a, 10, random.randint(20, 28))
    if oct_ <= FIN and a != 2025:
        ajout(oct_ - timedelta(days=25), "CB BOOKING.COM", "Voyages", np.random.uniform(120, 220), "CB")

ajout(date(2024, 9, 14), "CB FNAC", "Shopping", 1149.00, "CB")
ajout(date(2025, 3, 22), "CB IKEA", "Shopping", 386.40, "CB")
ajout(date(2026, 4, 9), "CB DR DUPONT DENTISTE", "Sante", 230.00, "CB")

lignes.append([date(2024, 9, 30), "AMAZON REMBOURSEMENT", "Shopping", 34.99, "Virement"])
lignes.append([date(2025, 4, 3), "CPAM REMBOURSEMENT", "Sante", 18.50, "Virement"])
lignes.append([date(2026, 4, 20), "CPAM REMBOURSEMENT", "Sante", 161.00, "Virement"])
lignes.append([date(2025, 12, 28), "FNAC REMBOURSEMENT", "Cadeaux", 39.90, "Virement"])

df = pd.DataFrame(lignes, columns=["Date", "Libelle", "Categorie", "Montant", "Moyen"])
doublons = df.sample(14, random_state=7)
df = pd.concat([df, doublons]).sort_values("Date", kind="stable").reset_index(drop=True)

df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%d/%m/%Y")
df["Montant"] = df["Montant"].map(lambda x: "{:.2f}".format(x).replace(".", ","))

df.to_csv(Path(__file__).parent / "releves_bancaires.csv", sep=";", index=False, encoding="utf-8")
print(len(df), "lignes ecrites")
