"""recherche_chemin.py : niveau 1, recherche d'un chemin valide.

Méthode : le robot avance vers le voisin non visité le plus proche de
l'arrivée, garde la liste de son trajet, et recule quand il est coincé.
"""

from grille import voisins


def distance_restante(case, arrivee):
    """Nombre de pas jusqu'à l'arrivée, sans tenir compte des murs."""
    ligne, colonne = case
    ligne_arrivee, colonne_arrivee = arrivee
    return abs(ligne - ligne_arrivee) + abs(colonne - colonne_arrivee)


def trouver_chemin(grille, depart, arrivee):
    """Renvoie (chemin, nb_explorees). chemin = [] si aucun chemin n'existe."""
    trajet = [depart]
    cases_visitees = {depart}
    nb_explorees = 1

    while len(trajet) > 0:
        case_actuelle = trajet[-1]

        if case_actuelle == arrivee:
            return trajet, nb_explorees

        # Voisins où le robot n'est encore jamais allé
        voisins_non_visites = []
        for case_voisine in voisins(grille, case_actuelle):
            if case_voisine not in cases_visitees:
                voisins_non_visites.append(case_voisine)

        if len(voisins_non_visites) > 0:
            # Avancer : on choisit le voisin le plus proche de l'arrivée
            meilleure_case = voisins_non_visites[0]
            for case_voisine in voisins_non_visites:
                if distance_restante(case_voisine, arrivee) < distance_restante(meilleure_case, arrivee):
                    meilleure_case = case_voisine
            cases_visitees.add(meilleure_case)
            trajet.append(meilleure_case)
            nb_explorees += 1
        else:
            # Coincé : on recule d'une case
            trajet.pop()

    return [], nb_explorees


if __name__ == "__main__":
    from grille import (grille_de_test, creer_grille, afficher_grille,
                        ajouter_obstacle)

    # Test 1 : la grille de test
    grille = grille_de_test()
    chemin, nb_explorees = trouver_chemin(grille, (0, 0), (7, 7))
    afficher_grille(grille, chemin, (0, 0), (7, 7))
    print("longueur :", len(chemin), "| cases explorées :", nb_explorees)
    assert chemin[0] == (0, 0) and chemin[-1] == (7, 7)

    # Test 2 : grille vide 10x10
    grille = creer_grille(10, 10)
    chemin, nb_explorees = trouver_chemin(grille, (0, 0), (9, 9))
    assert len(chemin) == 19
    print("grille vide : OK, longueur", len(chemin))

    # Test 3 : arrivée entourée d'obstacles, aucun chemin
    grille = creer_grille(5, 5)
    for case in [(3, 4), (4, 3)]:
        ajouter_obstacle(grille, case)
    chemin, nb_explorees = trouver_chemin(grille, (0, 0), (4, 4))
    assert chemin == []
    print("arrivée bloquée : OK, chemin vide")

    # Test 4 : départ = arrivée
    chemin, _ = trouver_chemin(creer_grille(3, 3), (1, 1), (1, 1))
    assert chemin == [(1, 1)]
    print("tous les tests passent")