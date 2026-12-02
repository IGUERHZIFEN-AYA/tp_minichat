"""
Interface Streamlit du projet : tarification dynamique d'un hôtel marocain.

Lancement :  streamlit run app.py

Pages :
  1. Prévision et prix            (appelle agent.py)
  2. Comparaison des stratégies   (lit un fichier CSV d'évaluation)

Le thème (couleurs, police) est dans .streamlit/config.toml.
"""
from datetime import date
from html import escape
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from matplotlib.ticker import FuncFormatter

DOSSIER = Path(__file__).parent

# Page 2 : quand le vrai fichier sera prêt, il suffit de changer cette ligne
# par "resultats/evaluation_strategies.csv".
FICHIER_EVALUATION = "resultats/evaluation_test.csv"

VILLES = ["Marrakech", "Ifrane", "Casablanca"]
DATE_MIN, DATE_MAX = date(2023, 1, 1), date(2025, 12, 31)
NOMS_STRATEGIES = {"prix_fixe": "Prix fixe", "regle_simple": "Règle simple", "agent_llm": "Agent LLM"}
ORDRE_STRATEGIES = ["prix_fixe", "regle_simple", "agent_llm"]

# Palette
MARINE, OR, SABLE = "#1F3A5F", "#C9973A", "#FAF8F4"
GRIS, VERT, AMBRE = "#9AA8B8", "#2E7D5B", "#B7791F"
COULEURS_STRATEGIES = {"prix_fixe": GRIS, "regle_simple": OR, "agent_llm": MARINE}
COULEURS_NIVEAU = {"haute": VERT, "normale": "#5B7186", "basse": AMBRE}

st.set_page_config(page_title="Tarification dynamique", page_icon="🏨", layout="wide")

st.markdown(f"""
<style>
.block-container {{ padding-top: 2.2rem; max-width: 1150px; }}
h1 {{ color: {MARINE}; font-weight: 700; letter-spacing: -0.5px; padding-bottom: 0; }}
h2, h3, h4 {{ color: {MARINE}; }}
.sous-titre {{ color: #6B7280; margin: -0.4rem 0 1.4rem 0; font-size: 1.02rem; }}
.section {{ color: {MARINE}; font-weight: 650; font-size: 1.12rem; margin: 1.8rem 0 0.7rem 0;
           padding-left: 0.65rem; border-left: 4px solid {OR}; }}

/* cartes */
.kpi {{ background: #fff; border: 1px solid #E7E1D6; border-radius: 14px; padding: 15px 18px;
        box-shadow: 0 1px 3px rgba(31,58,95,.06); height: 100%; }}
.kpi .lab {{ color: #6B7280; font-size: .82rem; text-transform: uppercase; letter-spacing: .5px; }}
.kpi .val {{ color: {MARINE}; font-size: 1.9rem; font-weight: 650; line-height: 1.25; }}
.kpi .sub {{ color: #6B7280; font-size: .85rem; }}
.kpi.fort {{ border-color: {MARINE}; box-shadow: 0 2px 8px rgba(31,58,95,.18); }}

.prix-carte {{ background: linear-gradient(135deg, {MARINE} 0%, #2E5A8C 100%); color: #fff;
               border-radius: 18px; padding: 22px 26px; box-shadow: 0 4px 14px rgba(31,58,95,.28); }}
.prix-carte .lab {{ opacity: .8; font-size: .85rem; text-transform: uppercase; letter-spacing: .6px; }}
.prix-carte .prix {{ font-size: 3rem; font-weight: 700; line-height: 1.15; }}
.prix-carte .prix span {{ font-size: 1.1rem; font-weight: 400; opacity: .85; }}
.prix-carte .delta {{ display: inline-block; margin-top: 6px; padding: 2px 12px; border-radius: 999px;
                      background: rgba(255,255,255,.18); font-size: .88rem; }}

.explication {{ background: #fff; border: 1px solid #E7E1D6; border-radius: 14px; padding: 18px 22px;
                height: 100%; box-shadow: 0 1px 3px rgba(31,58,95,.06); }}
.explication p {{ margin: 10px 0 0 0; line-height: 1.55; color: #1F2933; }}

.badge {{ display: inline-block; padding: 3px 12px; border-radius: 999px; font-size: .82rem; font-weight: 600; }}
.badge.agent {{ background: #E3F3EB; color: {VERT}; }}
.badge.secours {{ background: #FBF0DA; color: {AMBRE}; }}

.pastille {{ display: inline-block; margin: 0 8px 8px 0; padding: 6px 16px; border-radius: 999px;
             font-size: .92rem; font-weight: 550; border: 1px solid #E0DACE; background: #F1EDE6; color: #9CA3AF; }}
.pastille.on {{ background: {OR}; border-color: {OR}; color: #fff; }}

/* jauge des bornes de prix */
.jauge {{ position: relative; height: 104px; margin: 6px 12px 0 12px; }}
.jauge .piste {{ position: absolute; top: 48px; left: 0; right: 0; height: 10px; border-radius: 6px;
                 background: linear-gradient(90deg, #E8EEF5, {GRIS}); }}
.jauge .repere {{ position: absolute; transform: translateX(-50%); text-align: center; white-space: nowrap;
                  font-size: .8rem; color: #6B7280; }}
.jauge .repere.prop {{ top: 8px; color: {MARINE}; font-weight: 650; font-size: .92rem; }}
.jauge .repere.prop::after {{ content: ""; position: absolute; left: 50%; top: 34px; transform: translateX(-50%);
                              width: 20px; height: 20px; background: {MARINE}; border: 3px solid #fff;
                              border-radius: 50%; box-shadow: 0 1px 4px rgba(0,0,0,.3); }}
.jauge .repere.ref {{ top: 74px; }}
.jauge .repere.ref::before {{ content: ""; position: absolute; left: 50%; top: -22px; width: 2px; height: 14px;
                              background: {OR}; transform: translateX(-50%); }}
.jauge-bornes {{ display: flex; justify-content: space-between; margin: 0 12px; color: {MARINE}; font-weight: 600; }}

/* barre latérale */
[data-testid="stSidebar"] {{ border-right: 1px solid #E7E1D6; }}
.marque {{ font-size: 1.25rem; font-weight: 700; color: {MARINE}; line-height: 1.2; }}
.marque-sub {{ color: #6B7280; font-size: .82rem; margin: 2px 0 14px 0; }}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ outils communs
@st.cache_resource(show_spinner="Chargement des données et du modèle…")
def charger_agent():
    """Importe agent.py une seule fois (il charge les données et le modèle à l'import)."""
    import agent
    return agent


@st.cache_data(show_spinner=False)
def calculer(ville: str, jour: str):
    """Un seul calcul par (ville, date) : évite de rappeler Gemini à chaque clic."""
    ag = charger_agent()
    return {
        "prix": ag.agent_prix(ville, jour),
        "demande": ag.prevoir_demande(ville, jour),
        "calendrier": ag.consulter_calendrier(jour),
        "limites": ag.limites_prix(ville),
    }


def entete(titre: str, sous_titre: str):
    st.title(titre)
    st.markdown(f'<div class="sous-titre">{escape(sous_titre)}</div>', unsafe_allow_html=True)


def section(titre: str):
    st.markdown(f'<div class="section">{escape(titre)}</div>', unsafe_allow_html=True)


def kpi(label: str, valeur: str, sous: str = "", fort: bool = False, couleur: str = ""):
    style = f' style="color:{couleur}"' if couleur else ""
    classe = "kpi fort" if fort else "kpi"
    return (f'<div class="{classe}"><div class="lab">{escape(label)}</div>'
            f'<div class="val"{style}>{escape(valeur)}</div><div class="sub">{escape(sous)}&nbsp;</div></div>')


def milliers(n) -> str:
    return f"{n:,.0f}".replace(",", " ")


# ------------------------------------------------------------------ page 1
def jauge_prix(lim: dict, prix: float) -> str:
    largeur = lim["prix_max"] - lim["prix_min"]

    def pos(v):
        return min(max((v - lim["prix_min"]) / largeur * 100, 3), 97) if largeur else 50

    return (f'<div class="jauge"><div class="piste"></div>'
            f'<div class="repere prop" style="left:{pos(prix):.1f}%">Proposé : {prix:.0f}</div>'
            f'<div class="repere ref" style="left:{pos(lim["prix_reference"]):.1f}%">Référence : {lim["prix_reference"]}</div></div>'
            f'<div class="jauge-bornes"><span>Min {lim["prix_min"]} MAD</span><span>Max {lim["prix_max"]} MAD</span></div>')


def page_prevision():
    entete("Prévision et prix", "Choisissez une ville et une date : l'agent propose un prix pour la nuit.")

    col1, col2, col3 = st.columns([2, 2, 1])
    ville = col1.selectbox("Ville", VILLES)
    jour = col2.date_input("Date", value=date(2025, 6, 7), min_value=DATE_MIN, max_value=DATE_MAX,
                           format="DD/MM/YYYY")
    col3.write("")
    col3.write("")
    lancer = col3.button("Calculer le prix", type="primary", width="stretch")

    if lancer:
        st.session_state["demande_page1"] = (ville, str(jour))

    if "demande_page1" not in st.session_state:
        st.info("Cliquez sur « Calculer le prix » pour lancer l'agent.")
        return

    ville, jour = st.session_state["demande_page1"]
    try:
        with st.spinner("L'agent réfléchit…"):
            r = calculer(ville, jour)
    except Exception as e:
        st.error(f"Impossible de calculer : {type(e).__name__} — {e}")
        return

    prix, dem, cal, lim = r["prix"], r["demande"], r["calendrier"], r["limites"]
    section(f"{ville} · {pd.Timestamp(jour).strftime('%d/%m/%Y')}")

    # --- prix proposé, source, explication
    ecart = prix["prix"] - lim["prix_reference"]
    if ecart > 0:
        delta = f"▲ +{ecart} MAD vs référence"
    elif ecart < 0:
        delta = f"▼ −{abs(ecart)} MAD vs référence"
    else:
        delta = "= identique à la référence"

    if prix["source"] == "agent":
        badge = f'<span class="badge agent">Agent LLM · {escape(str(prix.get("modele", "")))}</span>'
    else:
        if str(prix.get("modele", "")).startswith("aucun"):
            raison = "l'agent n'a pas répondu (clé Gemini, réseau ou quota)"
        else:
            raison = prix["raison"] or "réponse non valide"
        badge = f'<span class="badge secours">Règle de secours · {escape(raison)}</span>'

    a, b = st.columns([1, 2])
    a.markdown(f'<div class="prix-carte"><div class="lab">Prix proposé</div>'
               f'<div class="prix">{prix["prix"]} <span>MAD / nuit</span></div>'
               f'<div class="delta">{delta}</div></div>', unsafe_allow_html=True)
    b.markdown(f'<div class="explication">{badge}<p>{escape(prix["explication"])}</p></div>',
               unsafe_allow_html=True)

    # --- demande
    section("Demande prévue")
    c1, c2, c3 = st.columns(3)
    niveau = dem["niveau_demande"]
    c1.markdown(kpi("Arrivées prévues", str(dem["arrivees_prevues"]), "pour cette nuit"), unsafe_allow_html=True)
    c2.markdown(kpi("Moyenne de la ville", str(dem["arrivees_moyennes_ville"]), "arrivées par jour"), unsafe_allow_html=True)
    c3.markdown(kpi("Niveau de demande", niveau.capitalize(), "par rapport à la moyenne",
                    couleur=COULEURS_NIVEAU.get(niveau, MARINE)), unsafe_allow_html=True)

    # --- calendrier
    section("Calendrier")
    elements = [("Ramadan", cal["ramadan"]), ("Aïd", cal["aid"]),
                ("Jour férié", cal["jour_ferie"]), ("Vacances scolaires", cal["vacances_scolaires"])]
    st.markdown("".join(f'<span class="pastille{" on" if actif else ""}">{nom}</span>' for nom, actif in elements),
                unsafe_allow_html=True)
    if not any(actif for _, actif in elements):
        st.caption("Jour ordinaire : aucun événement au calendrier.")

    # --- bornes de prix
    section("Bornes de prix (MAD par nuit)")
    st.markdown(jauge_prix(lim, prix["prix"]), unsafe_allow_html=True)


# ------------------------------------------------------------------ page 2
@st.cache_data
def lire_evaluation(chemin: str) -> pd.DataFrame:
    df = pd.read_csv(DOSSIER / chemin, parse_dates=["date"])
    colonnes = {"ville", "date", "strategie", "prix", "demande", "revenu", "source"}
    manque = colonnes - set(df.columns)
    if manque:
        raise ValueError(f"Colonnes manquantes dans {chemin} : {sorted(manque)}")
    return df


def format_axe(v, _):
    return f"{v / 1e6:.1f} M" if v >= 1e6 else f"{v / 1e3:.0f} k"


def format_etiquette(v):
    return f"{v / 1e6:.2f} M" if v >= 1e6 else f"{v / 1e3:.0f} k"


def page_comparaison():
    entete("Comparaison des stratégies",
           "Revenu total par stratégie et par ville : prix fixe, règle simple, agent LLM.")

    try:
        df = lire_evaluation(FICHIER_EVALUATION)
    except Exception as e:
        st.error(f"Impossible de lire {FICHIER_EVALUATION} : {e}")
        return

    if "test" in FICHIER_EVALUATION:
        st.warning(f"Données de test (fictives) lues dans `{FICHIER_EVALUATION}`. "
                   "Les chiffres ne représentent pas de vrais résultats.")

    toutes = sorted(df["ville"].unique())
    villes = st.multiselect("Villes", toutes, default=toutes)
    d = df[df["ville"].isin(villes)]
    if d.empty:
        st.info("Sélectionnez au moins une ville.")
        return

    tot = d.pivot_table(index="ville", columns="strategie", values="revenu", aggfunc="sum")
    tot = tot.reindex(columns=[s for s in ORDRE_STRATEGIES if s in tot.columns])
    global_ = tot.sum()

    # --- cartes : revenu total par stratégie
    section("Revenu total (villes sélectionnées)")
    meilleure = global_.idxmax()
    cols = st.columns(len(global_))
    for col, s in zip(cols, global_.index):
        if "prix_fixe" in global_.index and s != "prix_fixe":
            sous = f"{(global_[s] / global_['prix_fixe'] - 1) * 100:+.1f} % vs prix fixe"
        else:
            sous = "stratégie de référence" if s == "prix_fixe" else ""
        col.markdown(kpi(NOMS_STRATEGIES.get(s, s), f"{milliers(global_[s])} MAD", sous, fort=(s == meilleure)),
                     unsafe_allow_html=True)

    # --- graphique
    section("Revenu par ville")
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    fig.patch.set_facecolor(SABLE)
    ax.set_facecolor(SABLE)
    n = len(tot.columns)
    largeur = 0.8 / n
    for i, s in enumerate(tot.columns):
        pos = [x + (i - (n - 1) / 2) * largeur for x in range(len(tot))]
        barres = ax.bar(pos, tot[s], width=largeur * 0.92, label=NOMS_STRATEGIES.get(s, s),
                        color=COULEURS_STRATEGIES.get(s, GRIS))
        for b in barres:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(), format_etiquette(b.get_height()),
                    ha="center", va="bottom", fontsize=8, color="#374151")
    ax.set_xticks(range(len(tot)))
    ax.set_xticklabels(tot.index, fontsize=10)
    ax.yaxis.set_major_formatter(FuncFormatter(format_axe))
    ax.set_ylabel("Revenu total (MAD)", color="#6B7280")
    ax.grid(axis="y", color="#E7E1D6", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=n, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(left=False)
    st.pyplot(fig)
    plt.close(fig)

    # --- tableau
    section("Tableau des revenus (MAD)")
    tab = tot.copy()
    tab.loc["Total"] = tab.sum()
    affiche = tab.rename(columns=NOMS_STRATEGIES).round(0).astype(int)
    if "prix_fixe" in tab.columns:
        for s in ("regle_simple", "agent_llm"):
            if s in tab.columns:
                affiche[f"Gain {NOMS_STRATEGIES[s]} vs prix fixe"] = (
                    ((tab[s] / tab["prix_fixe"] - 1) * 100).round(1).map("{:+.1f} %".format))
    st.dataframe(affiche.style.format(thousands=" ", precision=0), width="stretch")

    # --- part de l'agent vs secours
    if "agent_llm" in d["strategie"].values:
        a = d[d["strategie"] == "agent_llm"]
        part = (a["source"] == "secours").mean()
        st.caption(f"Agent LLM : {len(a)} décisions, dont {part:.0%} prises par la règle de secours.")


# ------------------------------------------------------------------ navigation
PAGES = {
    "1. Prévision et prix": page_prevision,
    "2. Comparaison des stratégies": page_comparaison,
}
with st.sidebar:
    st.markdown('<div class="marque">🏨 Tarification dynamique</div>'
                '<div class="marque-sub">Hôtels marocains · Marrakech, Ifrane, Casablanca</div>',
                unsafe_allow_html=True)
    choix = st.radio("Navigation", list(PAGES), label_visibility="collapsed")
PAGES[choix]()