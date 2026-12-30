"""simulation.py : déplacement du robot pas à pas et recalcul dynamique."""

from grille import case_libre
from recherche_chemin import trouver_chemin

# États possibles de la simulation
EN_MARCHE = "en_marche"
ARRIVE = "arrive"
BLOQUE = "bloque"


class Simulation:
    def __init__(self, grille, depart, arrivee, algorithme=trouver_chemin,
                 recalcul_si_changement=False):
        self.grille = grille
        self.algorithme = algorithme                  # (grille, depart, arrivee) -> (chemin, nb)
        self.recalcul_si_changement = recalcul_si_changement
        self.copie_grille = self.copier_grille()     # sert à détecter les changements (niveau 3)
        self.position = depart
        self.arrivee = arrivee
        self.chemin_restant = []      # cases restantes après la position actuelle
        self.nb_recalculs = 0
        self.etat = EN_MARCHE
        self.calculer_chemin()

    def copier_grille(self):
        """Copie superficielle ligne par ligne pour comparer l'état de la grille."""
        return [ligne[:] for ligne in self.grille]

    def calculer_chemin(self):
        """Calcule un chemin depuis la position actuelle vers l'arrivée."""
        chemin, _ = self.algorithme(self.grille, self.position, self.arrivee)
        if len(chemin) == 0:
            self.chemin_restant = []
            self.etat = BLOQUE
        else:
            self.chemin_restant = chemin[1:]     # retire la case de départ déjà occupée
            self.etat = EN_MARCHE
            if self.position == self.arrivee:
                self.etat = ARRIVE

    def chemin_libre(self):
        """Renvoie True si aucune case du chemin restant n'est bloquée."""
        for case in self.chemin_restant:
            if not case_libre(self.grille, case):
                return False
        return True

    def avancer_un_pas(self):
        """Avance d'une case si possible et renvoie l'état courant."""
        if self.etat != EN_MARCHE:
            return self.etat

        # Détecte si un obstacle a été ajouté ou retiré depuis le pas précédent
        changement = (self.grille != self.copie_grille)
        if changement:
            self.copie_grille = self.copier_grille()

        if not self.chemin_libre() or (changement and self.recalcul_si_changement):
            # Chemin coupé (niveau 2+) ou modification de grille (niveau 3)
            self.nb_recalculs += 1
            self.calculer_chemin()
            if self.etat != EN_MARCHE:
                return self.etat

        case_suivante = self.chemin_restant[0]
        self.position = case_suivante
        self.chemin_restant.pop(0)
        if self.position == self.arrivee:
            self.etat = ARRIVE
        return self.etat


if __name__ == "__main__":
    from grille import (grille_de_test, creer_grille, ajouter_obstacle,
                        retirer_obstacle, afficher_grille)

    # Test 1 : obstacle posé devant le robot -> détour et arrivée
    grille = creer_grille(8, 8)
    sim = Simulation(grille, (0, 0), (7, 7))
    parcours = [sim.position]
    while sim.etat == EN_MARCHE:
        if sim.position == (7, 2):
            ajouter_obstacle(grille, (7, 3))
        sim.avancer_un_pas()
        parcours.append(sim.position)
    afficher_grille(grille, parcours, (0, 0), (7, 7))
    print("état :", sim.etat, "| pas :", len(parcours) - 1, "| recalculs :", sim.nb_recalculs)
    assert sim.etat == ARRIVE and sim.nb_recalculs >= 1
    assert all(case_libre(grille, case) for case in parcours)

    # Test 2 : grille sans obstacle -> aucun recalcul
    sim = Simulation(creer_grille(6, 6), (0, 0), (5, 5))
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
    assert sim.etat == ARRIVE and sim.nb_recalculs == 0
    print("sans obstacle : OK")

    # Test 3 : arrivée murée en cours de route -> BLOQUE
    grille = creer_grille(5, 5)
    sim = Simulation(grille, (0, 0), (4, 4))
    sim.avancer_un_pas()
    ajouter_obstacle(grille, (3, 4))
    ajouter_obstacle(grille, (4, 3))
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
    assert sim.etat == BLOQUE
    print("arrivée inaccessible : état bloqué, OK")

    # Test 4 : disparition d'obstacle -> arrivée quand même
    grille = creer_grille(5, 5)
    sim = Simulation(grille, (0, 0), (4, 4))
    retirer_obstacle(grille, (2, 2))
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
    assert sim.etat == ARRIVE

    # Test 5 (niveau 3) : ouverture d'un raccourci -> recalcul immédiat
    from plus_court_chemin import plus_court_chemin_deux_cotes
    grille = creer_grille(5, 7)
    for ligne in range(4):
        ajouter_obstacle(grille, (ligne, 3))
    sim = Simulation(grille, (0, 0), (0, 6), plus_court_chemin_deux_cotes, True)
    pas_prevus = len(sim.chemin_restant)
    sim.avancer_un_pas()
    retirer_obstacle(grille, (0, 3))
    pas = 1
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
        pas += 1
    assert sim.etat == ARRIVE and pas < pas_prevus and sim.nb_recalculs == 1
    print("niveau 3 : raccourci pris après", pas, "pas au lieu de", pas_prevus, ", OK")

    # Test 6 : couloir bouché sur la grille de test -> BLOQUE
    grille = grille_de_test()
    sim = Simulation(grille, (0, 0), (7, 7))
    while sim.etat == EN_MARCHE:
        if sim.position == (4, 3):
            ajouter_obstacle(grille, (4, 4))
        sim.avancer_un_pas()
    assert sim.etat == BLOQUE
    print("couloir bouché : état bloqué, OK")
    print("tous les tests passent")