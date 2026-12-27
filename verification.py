"""verification.py : contrôle qu'un chemin est correct."""

from grille import case_libre


def chemin_est_valide(grille, chemin, depart, arrivee):
    """Vrai si le chemin va du départ à l'arrivée, sans obstacle, case voisine par case voisine."""
    if len(chemin) == 0 or chemin[0] != depart or chemin[-1] != arrivee:
        return False
    for i, case in enumerate(chemin):
        if not case_libre(grille, case):
            return False
        if i > 0:
            ligne_avant, colonne_avant = chemin[i - 1]
            ligne, colonne = case
            if abs(ligne - ligne_avant) + abs(colonne - colonne_avant) != 1:
                return False
    return True