"""plus_court_chemin.py : niveau 3, plus court chemin avec budget de temps."""

import time

from grille import voisins, OBSTACLE
from recherche_chemin import trouver_chemin

TEMPS_MAX_PAR_DEFAUT = 1.0     # budget par défaut en secondes


def remonter(parents, case):
    """Reconstruit le chemin de 'case' vers la racine (ordre inversé)."""
    liste = []
    while case is not None:
        liste.append(case)
        case = parents[case]
    return liste


# ---------------------------------------------------------------- méthode 1
def propager_vagues(grille, depart, arrivee, limite):
    """BFS en vagues depuis le départ ; renvoie (chemin, nb_explorees, termine)."""
    if depart == arrivee:
        return [depart], 1, True

    parents = {depart: None}
    vague_actuelle = [depart]
    nb_explorees = 1

    while len(vague_actuelle) > 0:
        vague_suivante = []
        for case in vague_actuelle:
            if time.perf_counter() > limite:    # Vérification régulière du budget pour couper tôt si besoin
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

    return [], nb_explorees, True       # Plus aucune case à explorer : l'arrivée est inaccessible


# ---------------------------------------------------------------- méthode 2
def propager_deux_cotes(grille, depart, arrivee, limite):
    """BFS bidirectionnel (départ et arrivée) ; renvoie (chemin, nb_explorees, termine)."""
    if depart == arrivee:
        return [depart], 1, True

    parents = [{depart: None}, {arrivee: None}]       # 0 = départ, 1 = arrivée
    distances = [{depart: 0}, {arrivee: 0}]
    vagues = [[depart], [arrivee]]
    nb_explorees = 2

    while len(vagues[0]) > 0 and len(vagues[1]) > 0:
        # On développe le côté le plus petit pour limiter l'exploration
        if len(vagues[0]) <= len(vagues[1]):
            cote = 0
        else:
            cote = 1
        autre_cote = 1 - cote

        vague_suivante = []
        meilleure_rencontre = None         # (longueur, case_cote, case_autre_cote)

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
    # Repli : chemin valide mais pas forcément optimal
    chemin_secours, nb_secours = trouver_chemin(grille, depart, arrivee)
    return chemin_secours, nb_explorees + nb_secours, False


def plus_court_chemin_vagues(grille, depart, arrivee):
    """Raccourci au contrat commun (vagues simples)."""
    chemin, nb_explorees, _ = chercher_plus_court(grille, depart, arrivee, deux_cotes=False)
    return chemin, nb_explorees


def plus_court_chemin_deux_cotes(grille, depart, arrivee):
    """Raccourci au contrat commun (vagues des deux côtés)."""
    chemin, nb_explorees, _ = chercher_plus_court(grille, depart, arrivee, deux_cotes=True)
    return chemin, nb_explorees


# ----------------------------------------------- sélection dynamique de la méthode
COUT_PAR_CASE_MS = 0.0035     # coût mesuré d'une propagation : environ 3,5 microsecondes par case
SEUIL_DENSITE = 0.15          # au-dessus de 15 % d'obstacles, on lance les vagues des deux côtés


def choisir_methode(grille, temps_max):
    """Choisit 'glouton', 'vagues' ou 'deux_cotes' selon le budget et la densité"""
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
    """Sélectionne la méthode puis lance la recherche ; renvoie 5 valeurs"""
   # Cas évident : départ ou arrivée sans voisin libre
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
    """Raccourci au contrat commun avec sélection automatique"""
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

   # Test de repli quand le budget est à 0
    grande = creer_grille(300, 300)
    chemin, _, optimal = chercher_plus_court(grande, (0, 0), (299, 299), temps_max=0.0)
    assert optimal is False and len(chemin) > 0
    print("temps dépassé : repli sur le niveau 1, OK")