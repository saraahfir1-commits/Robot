"""simulation.py : niveau 2, déplacement du robot avec obstacles en temps réel.

A chaque pas, le robot vérifie que tout le chemin restant est libre :
- si oui, il avance d'une case ;
- sinon, il recalcule un chemin depuis sa position actuelle.
(Ainsi la ligne affichée est mise à jour dès qu'un obstacle la coupe.)

Niveau 3 : avec recalcul_si_changement=True, le chemin est aussi recalculé quand un
obstacle APPARAÎT OU DISPARAÎT n'importe où, pour garder le plus court chemin
(il faut alors donner un algorithme du plus court chemin).
"""

from grille import case_libre
from recherche_chemin import trouver_chemin

EN_MARCHE = "en_marche"
ARRIVE = "arrive"
BLOQUE = "bloque"      # aucun chemin possible


class Simulation:
    def __init__(self, grille, depart, arrivee, algorithme=trouver_chemin,
                 recalcul_si_changement=False):
        self.grille = grille
        self.algorithme = algorithme                  # fonction (grille, depart, arrivee) -> (chemin, nb)
        self.recalcul_si_changement = recalcul_si_changement
        self.copie_grille = self.copier_grille()     # pour repérer les changements
        self.position = depart
        self.arrivee = arrivee
        self.chemin_restant = []      # cases qu'il reste à parcourir
        self.nb_recalculs = 0
        self.etat = EN_MARCHE
        self.calculer_chemin()

    def copier_grille(self):
        return [ligne[:] for ligne in self.grille]

    def calculer_chemin(self):
        """Cherche un chemin depuis la position actuelle jusqu'à l'arrivée."""
        chemin, _ = self.algorithme(self.grille, self.position, self.arrivee)
        if len(chemin) == 0:
            self.chemin_restant = []
            self.etat = BLOQUE
        else:
            self.chemin_restant = chemin[1:]     # on enlève la case où il est déjà
            self.etat = EN_MARCHE
            if self.position == self.arrivee:
                self.etat = ARRIVE

    def chemin_libre(self):
        """Vrai si toutes les cases du chemin restant sont libres."""
        for case in self.chemin_restant:
            if not case_libre(self.grille, case):
                return False
        return True

    def avancer_un_pas(self):
        """Fait un seul pas. Renvoie l'état : EN_MARCHE, ARRIVE ou BLOQUE."""
        if self.etat != EN_MARCHE:
            return self.etat

        # La grille a-t-elle changé depuis le dernier pas ?
        changement = (self.grille != self.copie_grille)
        if changement:
            self.copie_grille = self.copier_grille()

        if not self.chemin_libre() or (changement and self.recalcul_si_changement):
            # Chemin coupé (ou grille modifiée en mode plus court chemin) : on recalcule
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

    # Test 1 : un obstacle apparaît juste devant le robot, un détour existe
    grille = creer_grille(8, 8)
    sim = Simulation(grille, (0, 0), (7, 7))
    parcours = [sim.position]
    while sim.etat == EN_MARCHE:
        if sim.position == (7, 2):
            ajouter_obstacle(grille, (7, 3))          # obstacle juste devant
        sim.avancer_un_pas()
        parcours.append(sim.position)
    afficher_grille(grille, parcours, (0, 0), (7, 7))
    print("état :", sim.etat, "| pas :", len(parcours) - 1, "| recalculs :", sim.nb_recalculs)
    assert sim.etat == ARRIVE and sim.nb_recalculs >= 1
    assert all(case_libre(grille, case) for case in parcours)   # jamais sur un obstacle

    # Test 2 : aucun obstacle, aucun recalcul
    sim = Simulation(creer_grille(6, 6), (0, 0), (5, 5))
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
    assert sim.etat == ARRIVE and sim.nb_recalculs == 0
    print("sans obstacle : OK")

    # Test 3 : l'arrivée devient inaccessible
    grille = creer_grille(5, 5)
    sim = Simulation(grille, (0, 0), (4, 4))
    sim.avancer_un_pas()
    ajouter_obstacle(grille, (3, 4))
    ajouter_obstacle(grille, (4, 3))
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
    assert sim.etat == BLOQUE
    print("arrivée inaccessible : état bloqué, OK")

    # Test 4 : un obstacle disparaît, le robot arrive quand même
    grille = creer_grille(5, 5)
    sim = Simulation(grille, (0, 0), (4, 4))
    retirer_obstacle(grille, (2, 2))
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
    assert sim.etat == ARRIVE
    # Test 6 (niveau 3) : un mur disparaît, un raccourci apparaît -> recalcul
    from plus_court_chemin import plus_court_chemin_deux_cotes
    grille = creer_grille(5, 7)
    for ligne in range(4):
        ajouter_obstacle(grille, (ligne, 3))             # mur avec un passage en bas
    sim = Simulation(grille, (0, 0), (0, 6), plus_court_chemin_deux_cotes, True)
    pas_prevus = len(sim.chemin_restant)                 # chemin long (détour par le bas)
    sim.avancer_un_pas()
    retirer_obstacle(grille, (0, 3))                     # raccourci direct
    pas = 1
    while sim.etat == EN_MARCHE:
        sim.avancer_un_pas()
        pas += 1
    assert sim.etat == ARRIVE and pas < pas_prevus and sim.nb_recalculs == 1
    print("niveau 3 : raccourci pris après", pas, "pas au lieu de", pas_prevus, ", OK")

    # Test 5 : sur la grille de test, boucher le couloir (4, 4) rend l'arrivée inaccessible
    grille = grille_de_test()
    sim = Simulation(grille, (0, 0), (7, 7))
    while sim.etat == EN_MARCHE:
        if sim.position == (4, 3):
            ajouter_obstacle(grille, (4, 4))
        sim.avancer_un_pas()
    assert sim.etat == BLOQUE
    print("couloir bouché : état bloqué, OK")
    print("tous les tests passent")