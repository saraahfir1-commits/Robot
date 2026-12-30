"""tests_comparaison.py : compare les algos et exporte resultats_comparaison.csv."""

import csv

from grilles_test import (grille_vide, grille_aleatoire, grille_labyrinthe,
                          grille_arrivee_bloquee)
from mesures import mesurer
from recherche_chemin import trouver_chemin
from plus_court_chemin import (plus_court_chemin_vagues, plus_court_chemin_deux_cotes,
                                plus_court_chemin_auto)
from verification import chemin_est_valide

# Algorithmes comparés (même signature : (grille, depart, arrivee) -> (chemin, nb_explorees))
ALGORITHMES = [
    ("Niveau 1 glouton", trouver_chemin),
    ("Vagues", plus_court_chemin_vagues),
    ("Vagues 2 côtés", plus_court_chemin_deux_cotes),
    ("Automatique", plus_court_chemin_auto),
]


def scenarios():
    """Construit la liste des grilles de test (tailles, densités, labyrinthes, blocage)."""
    liste = []
    for taille in (60, 100, 200):
        liste.append((f"vide {taille}x{taille}", grille_vide(taille, taille)))
        liste.append((f"aléatoire 25% {taille}x{taille}", grille_aleatoire(taille, taille, 0.25, 1)))
    # Dimensions impaires pour le générateur de labyrinthe
    for taille in (61, 101):
        liste.append((f"labyrinthe {taille}x{taille}", grille_labyrinthe(taille, taille, 1)))
    liste.append(("arrivée bloquée 60x60", grille_arrivee_bloquee(60, 60)))
    return liste


def contrainte_temps(m=60, limite_ms=60, nb_grilles=20):
    """Vérifie le temps moyen sur plusieurs grilles m x m face au budget de l'énoncé."""
    print(f"Contrainte temporelle : temps moyen sur {nb_grilles} grilles {m}x{m} (limite {limite_ms} ms)")
    jeux = {
        "vide": [grille_vide(m, m)],
        "aléatoire 10%": [grille_aleatoire(m, m, 0.10, s) for s in range(nb_grilles)],
        "aléatoire 25%": [grille_aleatoire(m, m, 0.25, s) for s in range(nb_grilles)],
        "aléatoire 35%": [grille_aleatoire(m, m, 0.35, s) for s in range(nb_grilles)],
    }
    for nom_jeu, grilles in jeux.items():
        for nom_algo, fonction in ALGORITHMES:
            total = 0.0
            for grille in grilles:
                total += mesurer(fonction, grille, (0, 0), (m - 1, m - 1))["temps_ms"]
            moyenne = total / len(grilles)
            verdict = "OK" if moyenne <= limite_ms else "TROP LENT"
            print(f"  {nom_jeu:15s} {nom_algo:17s} {moyenne:8.2f} ms  {verdict}")
    print()


def main():
    """Exécute les mesures, contrôle les chemins et écrit le CSV."""
    contrainte_temps()
    lignes = []
    print(f"{'scénario':28s} {'algorithme':17s} {'longueur':>9s} {'explorées':>10s} {'temps (ms)':>11s}")
    for nom_scenario, grille in scenarios():
        depart = (0, 0)
        arrivee = (len(grille) - 1, len(grille[0]) - 1)
        for nom_algo, fonction in ALGORITHMES:
            mesure = mesurer(fonction, grille, depart, arrivee, repetitions=3)
            # On vérifie que tout chemin renvoyé est bien valide sur la grille
            if mesure["longueur"] is not None:
                assert chemin_est_valide(grille, mesure["chemin"], depart, arrivee)
            longueur = "aucun" if mesure["longueur"] is None else mesure["longueur"]
            print(f"{nom_scenario:28s} {nom_algo:17s} {str(longueur):>9s} "
                  f"{mesure['explorees']:>10d} {mesure['temps_ms']:>11.2f}")
            lignes.append([nom_scenario, nom_algo, longueur, mesure["explorees"],
                           round(mesure["temps_ms"], 2)])
        print()

    # Point-virgule pour ouverture directe dans Excel/LibreOffice en français
    with open("resultats_comparaison.csv", "w", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.writer(fichier, delimiter=";")
        ecrivain.writerow(["scenario", "algorithme", "longueur", "cases_explorees", "temps_ms"])
        ecrivain.writerows(lignes)
    print("Résultats écrits dans resultats_comparaison.csv")


if __name__ == "__main__":
    main()