"""grilles_test.py : grilles de test pour les comparaisons."""

import random

from grille import creer_grille, ajouter_obstacle, OBSTACLE, LIBRE


def grille_vide(nb_lignes, nb_colonnes):
    return creer_grille(nb_lignes, nb_colonnes)


def grille_aleatoire(nb_lignes, nb_colonnes, taux=0.25, graine=1):
    """Obstacles tirés au hasard (la graine rend le résultat reproductible)."""
    hasard = random.Random(graine)
    grille = creer_grille(nb_lignes, nb_colonnes)
    for ligne in range(nb_lignes):
        for colonne in range(nb_colonnes):
            if hasard.random() < taux:
                grille[ligne][colonne] = OBSTACLE
    grille[0][0] = LIBRE
    grille[nb_lignes - 1][nb_colonnes - 1] = LIBRE
    return grille


def grille_labyrinthe(nb_lignes, nb_colonnes, graine=1):
    """Labyrinthe (dimensions impaires conseillées). Départ (0,0), arrivée en bas à droite."""
    hasard = random.Random(graine)
    grille = [[OBSTACLE] * nb_colonnes for _ in range(nb_lignes)]
    grille[0][0] = LIBRE
    pile = [(0, 0)]
    while len(pile) > 0:
        ligne, colonne = pile[-1]
        choix = []
        for dl, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            l2, c2 = ligne + dl, colonne + dc
            if 0 <= l2 < nb_lignes and 0 <= c2 < nb_colonnes and grille[l2][c2] == OBSTACLE:
                choix.append((l2, c2, ligne + dl // 2, colonne + dc // 2))
        if len(choix) == 0:
            pile.pop()
        else:
            l2, c2, lm, cm = hasard.choice(choix)
            grille[lm][cm] = LIBRE
            grille[l2][c2] = LIBRE
            pile.append((l2, c2))
    return grille


def grille_arrivee_bloquee(nb_lignes, nb_colonnes):
    """Grille vide dont l'arrivée (bas à droite) est entourée d'obstacles."""
    grille = creer_grille(nb_lignes, nb_colonnes)
    ajouter_obstacle(grille, (nb_lignes - 2, nb_colonnes - 1))
    ajouter_obstacle(grille, (nb_lignes - 1, nb_colonnes - 2))
    return grille


def poser_obstacles_fixes(grille):
    """Pose trois grands murs verticaux avec un passage en bas, en haut, puis en bas.
    Modifie la grille donnée (la même liste), sans la remplacer."""
    nb_lignes = len(grille)
    nb_colonnes = len(grille[0])
    colonnes_des_murs = [nb_colonnes // 4, nb_colonnes // 2, 3 * nb_colonnes // 4]
    for numero, colonne in enumerate(colonnes_des_murs):
        for ligne in range(nb_lignes):
            if numero % 2 == 0:
                passage = ligne >= nb_lignes - 3      # passage en bas
            else:
                passage = ligne < 3                   # passage en haut
            if not passage:
                grille[ligne][colonne] = OBSTACLE


def poser_obstacles_eparpilles(grille, taux=0.10, graine=7):
    """Pose des obstacles fixes éparpillés (pas de murs), toujours les mêmes
    grâce à la graine. Jamais près du départ ni de l'arrivée, et on garantit
    qu'un chemin existe. Modifie la grille donnée (la même liste)."""
    from recherche_chemin import trouver_chemin
    nb_lignes = len(grille)
    nb_colonnes = len(grille[0])
    depart = (0, 0)
    arrivee = (nb_lignes - 1, nb_colonnes - 1)
    hasard = random.Random(graine)

    for ligne in range(nb_lignes):
        for colonne in range(nb_colonnes):
            trop_pres_depart = ligne + colonne <= 2
            trop_pres_arrivee = (nb_lignes - 1 - ligne) + (nb_colonnes - 1 - colonne) <= 2
            if trop_pres_depart or trop_pres_arrivee:
                continue
            if hasard.random() < taux:
                grille[ligne][colonne] = OBSTACLE

    chemin, _ = trouver_chemin(grille, depart, arrivee)
    assert len(chemin) > 0, "aucun chemin : changer la graine"