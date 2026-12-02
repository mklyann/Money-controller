import unicodedata

import pandas as pd

SYNONYMES = {
    "habitation": "logement",
    "courses": "alimentation",
    "restaurant": "restaurants",
    "restauration": "restaurants",
    "sorties": "restaurants",
    "transports": "transport",
    "abonnement": "abonnements",
    "telecom": "abonnements",
    "achats": "shopping",
    "culture": "loisirs",
    "vacances": "voyages",
    "voyage": "voyages",
    "especes": "retrait",
}

MOTS_CLES = {
    "LOYER": "logement", "EDF": "logement", "MAIF": "logement",
    "NAVIGO": "transport", "UBER TRIP": "transport", "SNCF": "voyages",
    "AIRBNB": "voyages", "BOOKING": "voyages",
    "FREE": "abonnements", "SPOTIFY": "abonnements", "NETFLIX": "abonnements",
    "UBER EATS": "restaurants", "DELIVEROO": "restaurants",
    "PHARMACIE": "sante", "MEDECIN": "sante", "DENTISTE": "sante", "CPAM": "sante",
    "RETRAIT": "retrait", "BASIC FIT": "loisirs",
}

ABOS = ["SPOTIFY", "NETFLIX", "FREE", "NAVIGO", "LOYER", "EDF", "MAIF", "BASIC FIT"]


def sans_accent(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def normaliser_cat(c):
    if pd.isna(c) or str(c).strip() == "":
        return None
    c = sans_accent(str(c)).strip().lower()
    return SYNONYMES.get(c, c)


def deviner_cat(lib):
    for mot, cat in MOTS_CLES.items():
        if mot in lib:
            return cat
    return None


def main():
    df = pd.read_csv("data/releves_bancaires.csv", sep=";", decimal=",", encoding="utf-8")
    n0 = len(df)
    print("Lignes brutes :", n0)

    df["Libelle"] = df["Libelle"].str.strip().str.upper()
    df = df.drop_duplicates()
    print("Doublons supprimes :", n0 - len(df))

    df["date"] = pd.to_datetime(df["Date"], format="%d/%m/%Y")
    df["categorie"] = df["Categorie"].apply(normaliser_cat)

    vides = df["categorie"].isna()
    print("Categories vides :", vides.sum())

    df.loc[vides, "categorie"] = df.loc[vides, "Libelle"].apply(deviner_cat)

    ref = df.dropna(subset=["categorie"]).groupby("Libelle")["categorie"].agg(lambda x: x.mode()[0])
    encore = df["categorie"].isna()
    df.loc[encore, "categorie"] = df.loc[encore, "Libelle"].map(ref)
    df["categorie"] = df["categorie"].fillna("autre")
    print("Categories restees inconnues :", (df["categorie"] == "autre").sum())

    df["montant"] = -df["Montant"]
    df["remboursement"] = (df["Montant"] > 0).astype(int)
    df["fixe"] = df["Libelle"].apply(lambda l: int(any(a in l for a in ABOS)))

    df["annee"] = df["date"].dt.year
    df["mois"] = df["date"].dt.month
    df["jour_semaine"] = df["date"].dt.dayofweek

    df = df.rename(columns={"Libelle": "libelle", "Moyen": "moyen"})
    df = df[["date", "libelle", "categorie", "montant", "moyen", "fixe", "remboursement",
             "annee", "mois", "jour_semaine"]].sort_values("date").reset_index(drop=True)

    df.to_csv("data/depenses_propres.csv", index=False)
    print("Lignes finales :", len(df))
    print()
    print(df["categorie"].value_counts())


if __name__ == "__main__":
    main()
