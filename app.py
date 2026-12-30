"""Pour lancer le jeu, tape python -m streamlit run app.py dans le terminal."""

from pathlib import Path
from base64 import b64encode
import streamlit as st
from modele import (ACTIONS, BUDGET, DUREE, FETES, GRAINE, POPULATION,
                    PRIX, SEUIL, TOURS, autorise, jouer_tour, nouvelle_ville)
from plan import graphique, plan

st.set_page_config(page_title="Outbreak City", layout="wide")
st.html(Path(__file__).with_name("style.css"))
session = st.session_state


def illustration(svg, classe, description):
    # L’image reste dans la page, sans fichier à télécharger.
    donnees = b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{classe}" alt="{description}" src="data:image/svg+xml;base64,{donnees}">'


def recommencer(graine):
    session.graine = graine
    session.ville = nouvelle_ville(graine)
    session.temoin = nouvelle_ville(graine)
    session.journal = []


def decider(choix, tour):
    # Un double clic ne doit pas faire passer 2 tours.
    ville = session.ville
    if tour != len(ville["choix"]) + 1 or not autorise(ville, choix):
        return
    avant = ville["etats"].count(0)
    jouer_tour(ville, choix)
    jouer_tour(session.temoin, "0")
    nouveaux = avant - ville["etats"].count(0)
    session.journal.append((ACTIONS[choix], nouveaux, ville["courbe"][-1], ville["budget"]))


if "ville" not in session:
    recommencer(GRAINE)

ville, temoin = session.ville, session.temoin
tour = len(ville["choix"]) + 1
jour = (tour - 1) * DUREE
fin = tour > TOURS
courbe = ville["courbe"]
pic = max(courbe)
gueris = ville["etats"].count(-1)
total = POPULATION - ville["etats"].count(0)

logo = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 42 42" width="43" height="43">
<circle cx="21" cy="21" r="20" fill="#00695c"/>
<path d="M4 23H12L16 13L22 30L27 19L30 23H38" stroke="white" fill="none" stroke-width="2.8" stroke-linejoin="round"/>
</svg>"""
st.html(f"""
<div class="bandeau"><div class="nom">
{illustration(logo, "logo", "")}<h1>Outbreak City</h1></div>
<div class="date">Jour <b>{jour}</b> sur {DUREE * TOURS}</div></div>""")

gauche, droite = st.columns([1.66, 1], gap="large")

with gauche:
    st.html(f"""<div class="legende">
    <span><i class="croix"></i><b>{courbe[-1]}</b> contagieux</span>
    <span><i class="carre"></i><b>{gueris}</b> guéris</span>
    <span><i class="point"></i><b>{POPULATION-total}</b> susceptibles</span>
    </div>{illustration(plan(ville["etats"]), "carte", "Plan du port, une marque par habitant. Les croix rouges indiquent les personnes contagieuses.")}""")
    if fin:
        titre = "Le pic de l’épidémie"
    elif tour in FETES:
        titre = FETES[tour] + " dans les 3 prochains jours"
    elif tour < 4:
        titre = "Le port se prépare pour la fête"
    elif tour < 7:
        titre = "La finale approche"
    else:
        titre = "Dernière ligne droite"
    if not session.journal:
        bilan = f"Le virus circule déjà parmi les 1 000 habitants. Garde le nombre de personnes contagieuses <b>en dessous de {SEUIL}</b> pendant 24 jours."
    else:
        action, cas, _, _ = session.journal[-1]
        bilan = f"Dernier choix : <b>{action.lower()}</b>. En 3 jours, la ville a enregistré <b>{cas} nouveaux cas</b>."
        if cas < 2:
            bilan = bilan.replace("nouveaux cas", "nouveau cas")
    if tour in FETES:
        bilan += " Le rassemblement multiplie le risque par 1,6 pendant ce tour."
    if pic >= SEUIL:
        bilan += f" Le seuil de {SEUIL} a été atteint au jour {next(j for j, v in enumerate(courbe) if v >= SEUIL)}."
    if fin:
        bilan = f"Le maximum a été atteint au jour {courbe.index(pic)} dans ta ville et au jour {temoin['courbe'].index(max(temoin['courbe']))} dans la ville témoin."
    st.html(f'<div class="recit" aria-live="polite"><h2>{titre}</h2><p>{bilan}</p></div>')

with droite:
    if not fin:
        st.html(f"""<div class="tour"><span>Tour {tour} / {TOURS}</span><b>{ville['budget']} crédits</b></div>
        <div class="decision"><h2>Que décides-tu ?</h2><p>1 décision pour les jours {jour+1} à {jour+DUREE}.</p></div>""")
        effets = {
            "1": "Risque réduit de 55 % pendant ce tour",
            "2": "Risque réduit de 25 % jusqu’à la fin",
            "3": "Dès le prochain tour, risque réduit de 70 % pour 300 habitants",
            "0": "Garder les crédits et les mesures en place"
        }
        for touche in ("1", "2", "3", "0"):
            cout = PRIX[touche]
            prix = f"{cout} crédits" if cout else "Gratuit"
            if touche == "2" and ville["air"]:
                prix = "En service"
            elif touche == "3" and ville["debut_vaccin"]:
                prix = "Campagne lancée"
                effets[touche] = f"Protection à partir du tour {ville['debut_vaccin']}"
            elif touche == "3" and tour == TOURS:
                prix = "Trop tard"
                effets[touche] = "La protection commencerait après la partie"
            elif cout > ville["budget"]:
                effets[touche] = "Crédits insuffisants"
            st.button(f"**{ACTIONS[touche]}** · {prix}  \n{effets[touche]}",
                      key=f"choix_{touche}", disabled=not autorise(ville, touche),
                      width="stretch", wrap=True, on_click=decider, args=(touche, tour))
        st.html('<div class="dates"><b>Tour 4</b> &nbsp; Fête du port &emsp; <b>Tour 7</b> &nbsp; Finale au stade</div>')
    else:
        resultat = "Défi réussi !" if pic < SEUIL else "Seuil atteint"
        st.html(f"""<div class="tour"><span>Fin de partie</span><b>{ville["budget"]} crédits</b></div>
        <div class="decision"><h2>{resultat}</h2><p>Objectif : moins de {SEUIL} personnes contagieuses à la fois.</p></div>
        <table class="scores"><thead><tr><th></th><th>Ta ville</th><th>Témoin</th></tr></thead>
        <tbody><tr><th>Pic</th><td>{pic}</td><td>{max(temoin['courbe'])}</td></tr>
        <tr><th>Cas cumulés</th><td>{total}</td><td>{POPULATION-temoin["etats"].count(0)}</td></tr>
        <tr><th>Jour du pic</th><td>{courbe.index(pic)}</td><td>{temoin["courbe"].index(max(temoin["courbe"]))}</td></tr></tbody></table>
        <p>Pour comparer tes stratégies, rejoue avec les mêmes tirages et change l’ordre des achats.</p>""")
        st.button("Rejouer les mêmes tirages", on_click=recommencer, args=(session.graine,), width="stretch", type="primary")
        st.button("Changer les tirages", on_click=recommencer, args=((session.graine+1) % 1000000,), width="stretch")

courbes, notes = st.columns([1.66, 1], gap="large")
with courbes:
    st.html(f"""<div class="section"><h2>Personnes contagieuses par jour</h2>
    <div class="legende traces"><span>Ta ville <b>{courbe[-1]}</b></span>
    <span>Témoin <b>{temoin["courbe"][-1]}</b></span><span>Seuil <b>{SEUIL}</b></span></div>
    {illustration(graphique(courbe, temoin["courbe"]), "courbes", "Nombre de personnes contagieuses par jour dans les 2 villes")}</div>""")
    st.caption("La ville témoin utilise les mêmes tirages et ne prend aucune mesure. Tant que les résultats sont identiques, les courbes se superposent.")
with notes:
    st.html('<div class="section"><h2>Carnet de bord</h2></div>')
    if session.journal:
        lignes = "".join(f"<tr><td>{i}</td><td>{a}</td><td>{n}</td><td>{b}</td></tr>"
                         for i, (a, n, _, b) in enumerate(session.journal, 1))
        st.html(f'<table><thead><tr><th>Tour</th><th>Décision</th><th>Nouveaux cas</th><th>Solde</th></tr></thead><tbody>{lignes}</tbody></table>')
    else:
        st.write("Après ton premier choix, tu retrouveras ici les nouveaux cas et le budget restant à chaque tour.")
    with st.expander("Comment lire la carte ?"):
        st.write("Chaque signe représente un habitant. Les personnes susceptibles peuvent encore attraper le virus. Les croix rouges indiquent les personnes contagieuses. Après 5 jours, les personnes guéries ne peuvent plus être infectées dans cette partie.")
        st.write("Les rues situent les habitants sur le plan. Dans le calcul, tout le monde a la même probabilité de se rencontrer.")
    with st.expander("Pic et cas cumulés, quelle différence ?"):
        st.write(f"Le pic, c’est le maximum de personnes contagieuses le même jour. Pour l’instant, il est de {pic}. Les cas cumulés comptent aussi les habitants qui ont déjà guéri. Il y a donc {courbe[-1]} + {gueris} = {total} cas depuis le début de la partie.")
        st.write("Si tu additionnais les valeurs de la courbe, tu compterais plusieurs fois la même personne.")
    with st.expander("Recommencer et choisir la graine"):
        graine = st.number_input("Graine des tirages", 0, 999999, min(session.graine, 999999), step=1)
        st.button("Recommencer la partie", on_click=recommencer, args=(graine,))
st.caption(f"Simulation pédagogique · Virus et chiffres fictifs · Graine {session.graine} · Budget initial de {BUDGET} crédits")

