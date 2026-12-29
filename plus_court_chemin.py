"""plus_court_chemin.py : niveau 3, plus court chemin avec temps de calcul borné.

Deux méthodes, qui trouvent toutes les deux un chemin de longueur minimale :

1. Propagation en vagues : on part du départ, la vague 1 = les voisins du départ,
   la vague 2 = leurs voisins non encore atteints, etc. Chaque case reçoit sa
   distance au départ (le numéro de sa vague). Dès qu'une vague touche l'arrivée,
   on remonte les "parents" pour reconstruire le chemin. La première fois qu'on
   touche l'arrivée, c'est forcément par le plus court chemin.

2. Vagues des deux côtés : même idée, mais on lance une vague depuis le départ ET
   une depuis l'arrivée, en faisant grandir à chaque fois la plus petite. Elles se
   rejoignent au milieu : on explore beaucoup moins de cases.

Temps borné : si la recherche dépasse temps_max secondes, on s'arrête et on renvoie
le chemin du niveau 1 (valide, mais pas forcément le plus court).
"""

import time

from grille import voisins, OBSTACLE
from recherche_chemin import trouver_chemin

TEMPS_MAX_PAR_DEFAUT = 1.0     # secondes


def remonter(parents, case):
    """Liste des cases de 'case' jusqu'à la racine, en suivant les parents."""
    liste = []
    while case is not None:
        liste.append(case)
        case = parents[case]
    return liste


# ---------------------------------------------------------------- méthode 1
def propager_vagues(grille, depart, arrivee, limite):
    """Renvoie (chemin, nb_explorees, termine). termine = False si le temps est dépassé."""
    if depart == arrivee:
        return [depart], 1, True

    parents = {depart: None}
    vague_actuelle = [depart]
    nb_explorees = 1

    while len(vague_actuelle) > 0:
        vague_suivante = []
        for case in vague_actuelle:
            if time.perf_counter() > limite:
                return [], nb_explorees, False
            for case_voisine in voisins(grille, case):
                if case_voisine not in parents:
                    parents[case_voisine] = case
                    nb_explorees += 1
                    if case_voisine == arrivee:
                        chemin = remonter(parents, arrivee)
                        chemin.reverse()                # départ -> arrivée
                        return chemin, nb_explorees, True
                    vague_suivante.append(case_voisine)
        vague_actuelle = vague_suivante

    return [], nb_explorees, True       # toutes les vagues sont éteintes : aucun chemin


# ---------------------------------------------------------------- méthode 2
def propager_deux_cotes(grille, depart, arrivee, limite):
    """Renvoie (chemin, nb_explorees, termine). Vagues depuis le départ et l'arrivée."""
    if depart == arrivee:
        return [depart], 1, True

    parents = [{depart: None}, {arrivee: None}]       # 0 = côté départ, 1 = côté arrivée
    distances = [{depart: 0}, {arrivee: 0}]
    vagues = [[depart], [arrivee]]
    nb_explorees = 2

    while len(vagues[0]) > 0 and len(vagues[1]) > 0:
        # On fait grandir le côté dont la vague est la plus petite
        if len(vagues[0]) <= len(vagues[1]):
            cote = 0
        else:
            cote = 1
        autre_cote = 1 - cote

        vague_suivante = []
        meilleure_rencontre = None          # (longueur, case de ce côté, case de l'autre côté)

        for case in vagues[cote]:
            if time.perf_counter() > limite:
                return [], nb_explorees, False
            for case_voisine in voisins(grille, case):
                if case_voisine in distances[autre_cote]:
                    # Les deux vagues se touchent
                    longueur = distances[cote][case] + 1 + distances[autre_cote][case_voisine]
                    if meilleure_rencontre is None or longueur < meilleure_rencontre[0]:
                        meilleure_rencontre = (longueur, case, case_voisine)
                elif case_voisine not in distances[cote]:
                    distances[cote][case_voisine] = distances[cote][case] + 1
                    parents[cote][case_voisine] = case
                    vague_suivante.append(case_voisine)
                    nb_explorees += 1

        if meilleure_rencontre is not None:
            _, case_ici, case_autre = meilleure_rencontre
            if cote == 0:
                partie_depart = remonter(parents[0], case_ici)
                partie_arrivee = remonter(parents[1], case_autre)
            else:
                partie_depart = remonter(parents[0], case_autre)
                partie_arrivee = remonter(parents[1], case_ici)
            partie_depart.reverse()
            return partie_depart + partie_arrivee, nb_explorees, True

        vagues[cote] = vague_suivante

    return [], nb_explorees, True

def formater_budget_ms(budget_ms):
    if budget_ms < 1:
        return f"{budget_ms:.2f} ms"   # ex. 0.01 ms
    return f"{int(round(budget_ms))} ms"  # ex. 50 ms


# ------------------------------------------------------- temps borné + repli
def chercher_plus_court(grille, depart, arrivee, temps_max=TEMPS_MAX_PAR_DEFAUT,
                        deux_cotes=True):
    """Renvoie (chemin, nb_explorees, est_optimal).

    Si le temps est dépassé, on renvoie le chemin du niveau 1 (est_optimal = False)."""
    limite = time.perf_counter() + temps_max
    if deux_cotes:
        chemin, nb_explorees, termine = propager_deux_cotes(grille, depart, arrivee, limite)
    else:
        chemin, nb_explorees, termine = propager_vagues(grille, depart, arrivee, limite)

    if termine:
        return chemin, nb_explorees, True

    chemin_secours, nb_secours = trouver_chemin(grille, depart, arrivee)
    return chemin_secours, nb_explorees + nb_secours, False


def plus_court_chemin_vagues(grille, depart, arrivee):
    """Contrat commun : (chemin, nb_explorees)."""
    chemin, nb_explorees, _ = chercher_plus_court(grille, depart, arrivee, deux_cotes=False)
    return chemin, nb_explorees


def plus_court_chemin_deux_cotes(grille, depart, arrivee):
    """Contrat commun : (chemin, nb_explorees)."""
    chemin, nb_explorees, _ = chercher_plus_court(grille, depart, arrivee, deux_cotes=True)
    return chemin, nb_explorees


# ----------------------------------------------- sélection dynamique de la méthode
COUT_PAR_CASE_MS = 0.0035     # coût mesuré d'une propagation : environ 3,5 microsecondes par case
SEUIL_DENSITE = 0.15          # au-dessus de 15 % d'obstacles, on lance les vagues des deux côtés


def choisir_methode(grille, temps_max):
    """Choisit la méthode la plus adaptée à la situation. Renvoie (méthode, raison).

    0. (dans chercher_automatique) Départ ou arrivée enfermé : on répond tout de suite.
    1. Si propager sur toute la grille coûterait plus que le budget : méthode rapide (glouton).
    2. Sinon, grille presque vide : une seule vague (moins de travail).
    3. Sinon, beaucoup d'obstacles : vagues des deux côtés (s'arrêtent vite quand il n'y a
       aucun chemin et explorent moins avec des obstacles)."""
    nb_cases = len(grille) * len(grille[0])
    nb_obstacles = sum(ligne.count(OBSTACLE) for ligne in grille)
    densite = nb_obstacles / nb_cases
    cout_estime_ms = nb_cases * COUT_PAR_CASE_MS
    budget_ms = temps_max * 1000

    if cout_estime_ms > budget_ms:
        budget_str = formater_budget_ms(budget_ms)
        return "glouton", (f"coût estimé (heuristique) ~{cout_estime_ms:.0f} ms > budget "
                           f"{budget_str} : méthode rapide")
    if densite < SEUIL_DENSITE:
        return "vagues", f"peu d'obstacles ({densite:.0%}) : une seule vague"
    return "deux_cotes", f"beaucoup d'obstacles ({densite:.0%}) : vagues des deux côtés"


def chercher_automatique(grille, depart, arrivee, temps_max=TEMPS_MAX_PAR_DEFAUT):
    """Renvoie (chemin, nb_explorees, est_optimal, méthode choisie, raison)."""
    # Contrôle immédiat : départ ou arrivée entouré d'obstacles -> aucun chemin, sans rien explorer
    if depart != arrivee and (len(voisins(grille, depart)) == 0 or len(voisins(grille, arrivee)) == 0):
        return [], 0, True, "contrôle", "départ ou arrivée entouré d'obstacles : aucun chemin"
    methode, raison = choisir_methode(grille, temps_max)
    if methode == "glouton":
        chemin, nb_explorees = trouver_chemin(grille, depart, arrivee)
        return chemin, nb_explorees, False, methode, raison
    chemin, nb_explorees, optimal = chercher_plus_court(
        grille, depart, arrivee, temps_max, deux_cotes=(methode == "deux_cotes"))
    return chemin, nb_explorees, optimal, methode, raison


def plus_court_chemin_auto(grille, depart, arrivee):
    """Contrat commun : (chemin, nb_explorees), méthode choisie automatiquement."""
    chemin, nb_explorees, _, _, _ = chercher_automatique(grille, depart, arrivee)
    return chemin, nb_explorees


if __name__ == "__main__":
    from grille import grille_de_test, creer_grille, afficher_grille

    grille = grille_de_test()
    for nom, fonction in (("vagues", plus_court_chemin_vagues),
                          ("deux côtés", plus_court_chemin_deux_cotes),
                          ("niveau 1", trouver_chemin)):
        chemin, nb_explorees = fonction(grille, (0, 0), (7, 7))
        print(f"{nom:11s}: longueur {len(chemin) - 1}, cases explorées {nb_explorees}")
    chemin, _ = plus_court_chemin_deux_cotes(grille, (0, 0), (7, 7))
    afficher_grille(grille, chemin, (0, 0), (7, 7))

    # Temps dépassé : repli sur le chemin du niveau 1
    grande = creer_grille(300, 300)
    chemin, _, optimal = chercher_plus_court(grande, (0, 0), (299, 299), temps_max=0.0)
    assert optimal is False and len(chemin) > 0
    print("temps dépassé : repli sur le niveau 1, OK")