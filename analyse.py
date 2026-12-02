import pandas as pd

pd.set_option("display.width", 120)
pd.set_option("display.max_columns", 20)

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["jan", "fev", "mars", "avr", "mai", "juin", "juil", "aout", "sept", "oct", "nov", "dec"]


def charger():
    df = pd.read_csv("data/depenses_propres.csv", parse_dates=["date"])
    df["periode"] = df["date"].dt.to_period("M")
    return df


def titre(t):
    print()
    print("=" * len(t))
    print(t)
    print("=" * len(t))


def main():
    df = charger()
    nb_mois = df["periode"].nunique()

    titre("Vue d'ensemble")
    print("Periode :", df["date"].min().date(), "->", df["date"].max().date(), "(", nb_mois, "mois )")
    print("Nombre de transactions :", len(df))
    print("Total depense : {:.2f} EUR".format(df["montant"].sum()))
    print("Moyenne par mois : {:.2f} EUR".format(df["montant"].sum() / nb_mois))
    print("Remboursements : {} pour {:.2f} EUR".format(df["remboursement"].sum(), -df.loc[df["remboursement"] == 1, "montant"].sum()))

    titre("Par annee")
    par_an = df.groupby("annee").agg(total=("montant", "sum"), nb_mois=("periode", "nunique"))
    par_an["moy_mensuelle"] = par_an["total"] / par_an["nb_mois"]
    print(par_an.round(2))

    titre("Par categorie")
    cat = df.groupby("categorie")["montant"].agg(["sum", "count", "mean"])
    cat.columns = ["total", "nb", "panier_moyen"]
    cat["par_mois"] = cat["total"] / nb_mois
    cat["part_%"] = cat["total"] / cat["total"].sum() * 100
    print(cat.sort_values("total", ascending=False).round(2))

    titre("Fixe / variable")
    fv = df.groupby("fixe")["montant"].sum() / nb_mois
    fv.index = ["variable", "fixe"]
    print(fv.round(2))
    print("Part du fixe : {:.1f} %".format(fv["fixe"] / fv.sum() * 100))

    titre("Evolution par categorie et par annee (moyenne mensuelle)")
    piv = df.pivot_table(index="categorie", columns="annee", values="montant", aggfunc="sum")
    piv = piv.div(par_an["nb_mois"], axis=1)
    print(piv.round(2))

    titre("Saisonnalite (moyenne par mois de l'annee)")
    mensuel = df.groupby(["annee", "mois"])["montant"].sum().reset_index()
    saison = mensuel.groupby("mois")["montant"].agg(["mean", "min", "max"])
    saison.index = [MOIS[i - 1] for i in saison.index]
    saison["ecart_moy_%"] = (saison["mean"] / mensuel["montant"].mean() - 1) * 100
    print(saison.round(1))

    titre("Variable uniquement, par mois de l'annee")
    var = df[df["fixe"] == 0].groupby(["annee", "mois"])["montant"].sum().reset_index()
    sv = var.groupby("mois")["montant"].mean()
    sv.index = [MOIS[i - 1] for i in sv.index]
    print(sv.round(1).to_string())

    titre("Par jour de la semaine (hors fixe)")
    cb = df[(df["fixe"] == 0) & (df["remboursement"] == 0)]
    js = cb.groupby("jour_semaine")["montant"].agg(["count", "sum", "mean"])
    js.index = JOURS
    js["par_semaine"] = js["sum"] / (cb["date"].max() - cb["date"].min()).days * 7
    print(js.round(2))
    we = cb[cb["jour_semaine"] >= 5]["montant"].sum()
    print("Part du week-end : {:.1f} % (pour 2 jours sur 7 = 28,6 %)".format(we / cb["montant"].sum() * 100))

    titre("Top 10 des commercants")
    top = cb.groupby("libelle")["montant"].agg(["count", "sum"]).sort_values("sum", ascending=False).head(10)
    print(top.round(2))

    titre("Mois les plus et les moins chers")
    m = df.groupby("periode")["montant"].sum().sort_values()
    print("Moins chers :")
    print(m.head(3).round(2).to_string())
    print("Plus chers :")
    print(m.tail(3).round(2).to_string())

    titre("Depenses inhabituelles (> moyenne + 3 ecarts-types dans leur categorie)")
    stats = cb.groupby("categorie")["montant"].agg(["mean", "std"])
    cb = cb.join(stats, on="categorie")
    anomalies = cb[cb["montant"] > cb["mean"] + 3 * cb["std"]]
    print(anomalies[["date", "libelle", "categorie", "montant"]].sort_values("montant", ascending=False).head(12).to_string(index=False))

    titre("Livraison de repas")
    livr = cb[cb["libelle"].str.contains("UBER EATS|DELIVEROO")]
    print("{} commandes, {:.2f} EUR au total, soit {:.2f} EUR par mois".format(len(livr), livr["montant"].sum(), livr["montant"].sum() / nb_mois))


if __name__ == "__main__":
    main()
