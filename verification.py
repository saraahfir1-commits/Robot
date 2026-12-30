"""verification.py : vérifie qu'un chemin respecte les règles de la grille."""

from grille import case_libre


def chemin_est_valide(grille, chemin, depart, arrivee):
    """Renvoie True si le chemin relie départ à arrivée sans saut ni obstacle."""
    # Chemin vide ou mauvais points d'extrémité
    if len(chemin) == 0 or chemin[0] != depart or chemin[-1] != arrivee:
        return False

    for i, case in enumerate(chemin):
        # Chaque case doit être dans la grille et libre
        if not case_libre(grille, case):
            return False
        # Deux cases consécutives doivent être voisines (distance de Manhattan == 1)
        if i > 0:
            ligne_avant, colonne_avant = chemin[i - 1]
            ligne, colonne = case
            if abs(ligne - ligne_avant) + abs(colonne - colonne_avant) != 1:
                return False

    return True