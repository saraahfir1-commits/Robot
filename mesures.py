"""mesures.py : mesure le temps moyen, la longueur et l'exploration d'un algo."""

import time


def mesurer(algorithme, grille, depart, arrivee, repetitions=1):
    """Exécute l'algorithme 'repetitions' fois et renvoie un résumé chiffré.

    Clés retournées : temps_ms, longueur (None si bloqué), explorees, chemin.
    """
    debut = time.perf_counter()
    for _ in range(repetitions):
        chemin, nb_explorees = algorithme(grille, depart, arrivee)
    duree = time.perf_counter() - debut

    # Nombre de pas = nombre de cases du chemin moins le départ
    if len(chemin) > 0:
        longueur = len(chemin) - 1
    else:
        longueur = None

    return {
        "temps_ms": duree * 1000 / repetitions,
        "longueur": longueur,
        "explorees": nb_explorees,
        "chemin": chemin,
    }