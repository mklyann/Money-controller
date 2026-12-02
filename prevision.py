import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings("ignore")

HORIZON = 6


def series():
    df = pd.read_csv("data/depenses_propres.csv", parse_dates=["date"])
    df["periode"] = df["date"].dt.to_period("M")
    total = df.groupby("periode")["montant"].sum()
    fixe = df[df["fixe"] == 1].groupby("periode")["montant"].sum().reindex(total.index, fill_value=0)
    variable = total - fixe
    return total, fixe, variable


def naif(train, h):
    return np.repeat(train.iloc[-1], h)


def naif_saisonnier(train, h):
    return np.array([train.iloc[-12 + (i % 12)] for i in range(h)])


def moyenne_mobile(train, h, k=3):
    return np.repeat(train.iloc[-k:].mean(), h)


def moyenne_12(train, h):
    return np.repeat(train.iloc[-12:].mean(), h)


def profil_saisonnier(train):
    d = pd.DataFrame({"v": train.values, "mois": train.index.month, "an": train.index.year})
    d["ratio"] = d["v"] / d.groupby("an")["v"].transform("mean")
    return d.groupby("mois")["ratio"].mean()


def moyenne_saison(train, h):
    prof = profil_saisonnier(train)
    base = train.iloc[-12:].mean()
    futurs = pd.period_range(train.index[-1] + 1, periods=h, freq="M")
    return np.array([base * prof[p.month] for p in futurs])


def ridge(train, h):
    def X(idx, t0):
        t = np.arange(t0, t0 + len(idx))
        m = pd.get_dummies(pd.Categorical(idx.month, categories=range(1, 13))).values
        return np.column_stack([t, m])
    model = Ridge(alpha=1.0).fit(X(train.index, 0), train.values)
    futurs = pd.period_range(train.index[-1] + 1, periods=h, freq="M")
    return model.predict(X(futurs, len(train)))


def holt_winters(train, h):
    m = ExponentialSmoothing(train.values, trend="add", damped_trend=True,
                             seasonal="add", seasonal_periods=12).fit()
    return m.forecast(h)


def sarima(train, h):
    m = SARIMAX(train.values, order=(1, 0, 0), seasonal_order=(0, 1, 1, 12), trend="c").fit(disp=False)
    return m.forecast(h)


MODELES = {
    "Naif (dernier mois)": naif,
    "Naif saisonnier (N-12)": naif_saisonnier,
    "Moyenne mobile 3 mois": moyenne_mobile,
    "Moyenne 12 mois": moyenne_12,
    "Moyenne 12 mois x saison": moyenne_saison,
    "Ridge tendance + mois": ridge,
    "Holt-Winters": holt_winters,
    "SARIMA": sarima,
}


def metriques(vrai, pred):
    vrai = np.asarray(vrai)
    pred = np.asarray(pred)
    e = vrai - pred
    return {
        "MAE": np.abs(e).mean(),
        "RMSE": np.sqrt((e ** 2).mean()),
        "MAPE_%": (np.abs(e) / vrai).mean() * 100,
        "biais": -e.mean(),
    }


def fixe_plus_variable(fixe_train, var_train, h, f_var):
    pf = naif_saisonnier(fixe_train, h) + (fixe_train.iloc[-1] - fixe_train.iloc[-13])
    return pf + f_var(var_train, h)


def main():
    total, fixe, variable = series()
    out = []

    def p(s=""):
        print(s)
        out.append(s)

    p("Serie mensuelle : {} mois, de {} a {}".format(len(total), total.index[0], total.index[-1]))
    p("Moyenne {:.0f} EUR, ecart-type {:.0f} EUR".format(total.mean(), total.std()))
    p()

    train, test = total.iloc[:-HORIZON], total.iloc[-HORIZON:]
    p("Train : {} -> {} ({} mois)".format(train.index[0], train.index[-1], len(train)))
    p("Test  : {} -> {} ({} mois)".format(test.index[0], test.index[-1], len(test)))
    p()

    res = {}
    preds = {}
    for nom, f in MODELES.items():
        preds[nom] = f(train, HORIZON)
        res[nom] = metriques(test.values, preds[nom])

    ftr, vtr = fixe.iloc[:-HORIZON], variable.iloc[:-HORIZON]
    for nom, f in [("Fixe connu + variable moy. 12 mois", moyenne_12),
                   ("Fixe connu + variable moy. x saison", moyenne_saison),
                   ("Fixe connu + variable Holt-Winters", holt_winters)]:
        preds[nom] = fixe_plus_variable(ftr, vtr, HORIZON, f)
        res[nom] = metriques(test.values, preds[nom])

    tab = pd.DataFrame(res).T.sort_values("MAE")
    p("Test sur les 6 derniers mois (horizon 6)")
    p(tab.round(1).to_string())
    p()

    detail = pd.DataFrame({"reel": test.values}, index=test.index.astype(str))
    for nom in tab.index[:3]:
        detail[nom] = np.round(preds[nom], 0)
    p("Detail mois par mois (3 meilleurs)")
    p(detail.round(0).to_string())
    p()

    p("Validation glissante a 1 mois sur les 12 derniers mois")
    glissant = {nom: [] for nom in list(MODELES) + ["Fixe connu + variable moy. x saison"]}
    vrais = []
    for i in range(len(total) - 12, len(total)):
        tr = total.iloc[:i]
        vrais.append(total.iloc[i])
        for nom, f in MODELES.items():
            glissant[nom].append(f(tr, 1)[0])
        glissant["Fixe connu + variable moy. x saison"].append(
            fixe_plus_variable(fixe.iloc[:i], variable.iloc[:i], 1, moyenne_saison)[0])
    tab2 = pd.DataFrame({nom: metriques(vrais, v) for nom, v in glissant.items()}).T.sort_values("MAE")
    p(tab2.round(1).to_string())
    p()

    communs = tab.index.intersection(tab2.index)
    score = ((tab.loc[communs, "MAE"] + tab2.loc[communs, "MAE"]) / 2).sort_values()
    p("MAE moyenne sur les deux validations")
    p(score.round(1).to_string())
    p()

    meilleur = score.index[0]
    p("Modele retenu : " + meilleur)
    rmse = tab.loc[meilleur, "RMSE"]

    if meilleur.startswith("Fixe connu"):
        f_var = {"Fixe connu + variable moy. 12 mois": moyenne_12,
                 "Fixe connu + variable moy. x saison": moyenne_saison,
                 "Fixe connu + variable Holt-Winters": holt_winters}[meilleur]
        prev = fixe_plus_variable(fixe, variable, HORIZON, f_var)
    else:
        prev = MODELES[meilleur](total, HORIZON)

    futurs = pd.period_range(total.index[-1] + 1, periods=HORIZON, freq="M")
    p()
    p("Prevision {} -> {} (fourchette +/- 1 RMSE = {:.0f} EUR)".format(futurs[0], futurs[-1], rmse))
    for per, v in zip(futurs, prev):
        p("  {}  {:7.0f} EUR   [{:.0f} ; {:.0f}]".format(per, v, v - rmse, v + rmse))
    p("  Total 6 mois : {:.0f} EUR".format(prev.sum()))
    p("  Moyenne      : {:.0f} EUR / mois".format(prev.mean()))

    with open("resultats_prevision.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
