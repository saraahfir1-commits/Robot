"""grilles_test.py : scénarios de grilles (reproductibles) pour tests et démo."""

import random

from grille import creer_grille, ajouter_obstacle, OBSTACLE, LIBRE


def grille_vide(nb_lignes, nb_colonnes):
    """Grille sans obstacle."""
    return creer_grille(nb_lignes, nb_colonnes)


def grille_aleatoire(nb_lignes, nb_colonnes, taux=0.25, graine=1):
    """Grille avec obstacles tirés au hasard (graine fixe = même tirage)."""
    hasard = random.Random(graine)
    grille = creer_grille(nb_lignes, nb_colonnes)
    for ligne in range(nb_lignes):
        for colonne in range(nb_colonnes):
            if hasard.random() < taux:
                grille[ligne][colonne] = OBSTACLE
    # On garde toujours le départ et l'arrivée libres
    grille[0][0] = LIBRE
    grille[nb_lignes - 1][nb_colonnes - 1] = LIBRE
    return grille


def grille_labyrinthe(nb_lignes, nb_colonnes, graine=1):
    """Génère un labyrinthe par retour arrière (pile), départ (0, 0)."""
    hasard = random.Random(graine)
    grille = [[OBSTACLE] * nb_colonnes for _ in range(nb_lignes)]
    grille[0][0] = LIBRE
    pile = [(0, 0)]
    while len(pile) > 0:
        ligne, colonne = pile[-1]
        choix = []
        # Sauts de 2 cases pour garder des murs entre les couloirs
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
    """Grille vide mais l'arrivée (bas à droite) est murée."""
    grille = creer_grille(nb_lignes, nb_colonnes)
    ajouter_obstacle(grille, (nb_lignes - 2, nb_colonnes - 1))
    ajouter_obstacle(grille, (nb_lignes - 1, nb_colonnes - 2))
    return grille


def poser_obstacles_fixes(grille):
    """Ajoute 3 murs verticaux en quinconce (modifie 'grille' sur place)."""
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
    """Ajoute des obstacles fixes dispersés en gardant un chemin valide."""
    from recherche_chemin import trouver_chemin
    nb_lignes = len(grille)
    nb_colonnes = len(grille[0])
    depart = (0, 0)
    arrivee = (nb_lignes - 1, nb_colonnes - 1)
    hasard = random.Random(graine)

    for ligne in range(nb_lignes):
        for colonne in range(nb_colonnes):
            # Zone dégagée autour du départ et de l'arrivée
            trop_pres_depart = ligne + colonne <= 2
            trop_pres_arrivee = (nb_lignes - 1 - ligne) + (nb_colonnes - 1 - colonne) <= 2
            if trop_pres_depart or trop_pres_arrivee:
                continue
            if hasard.random() < taux:
                grille[ligne][colonne] = OBSTACLE

    # Vérification rapide qu'il reste au moins un chemin
    chemin, _ = trouver_chemin(grille, depart, arrivee)
    assert len(chemin) > 0, "aucun chemin : changer la graine"