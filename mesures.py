"""mesures.py : chronomètre, longueur du chemin, cases explorées."""

import time


def mesurer(algorithme, grille, depart, arrivee, repetitions=1):
    """Lance l'algorithme et renvoie un dictionnaire de mesures.

    temps_ms : temps moyen en millisecondes
    longueur : nombre de pas du chemin (None si aucun chemin)
    explorees : nombre de cases explorées
    chemin : le chemin trouvé"""
    debut = time.perf_counter()
    for _ in range(repetitions):
        chemin, nb_explorees = algorithme(grille, depart, arrivee)
    duree = time.perf_counter() - debut

    if len(chemin) > 0:
        longueur = len(chemin) - 1
    else:
        longueur = None
    return {"temps_ms": duree * 1000 / repetitions,
            "longueur": longueur,
            "explorees": nb_explorees,
            "chemin": chemin}