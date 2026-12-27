"""main_niveau1.py : application du niveau 1 uniquement.

Énoncé : trouver un chemin valide entre le robot et la destination, dans un
environnement avec obstacles FIXES, et l'afficher sous forme d'une ligne.

Lancer : python main_niveau1.py
"""

import tkinter as tk

from grille import creer_grille, NB_LIGNES, NB_COLONNES
from grilles_test import poser_obstacles_eparpilles
from recherche_chemin import trouver_chemin
from interface import Interface


class ApplicationNiveau1:
    def __init__(self):
        self.fenetre = tk.Tk()
        self.fenetre.title("Robot - Niveau 1")

        self.grille = creer_grille()
        self.depart = (0, 0)
        self.arrivee = (NB_LIGNES - 1, NB_COLONNES - 1)
        poser_obstacles_eparpilles(self.grille)          # obstacles fixes, éparpillés

        self.interface = Interface(self.fenetre, self.grille, self.depart, self.arrivee)
        self.interface.definir_titre("Niveau 1 : recherche d'un chemin")
        self.interface.ajouter_bouton("Trouver le chemin", self.trouver_le_chemin)
        self.interface.ajouter_bouton("Effacer le chemin", self.effacer_le_chemin)
        self.interface.afficher_message(
            "Le robot (bleu) doit rejoindre la destination (rose) en évitant les obstacles.")

    def trouver_le_chemin(self):
        chemin, nb_explorees = trouver_chemin(self.grille, self.depart, self.arrivee)
        self.interface.rafraichir(self.depart, chemin)
        if len(chemin) == 0:
            self.interface.afficher_message("Aucun chemin possible.")
        else:
            self.interface.afficher_message(
                f"Chemin trouvé : {len(chemin) - 1} pas, {nb_explorees} cases explorées.")

    def effacer_le_chemin(self):
        self.interface.rafraichir(self.depart, [])
        self.interface.afficher_message("Chemin effacé.")

    def demarrer(self):
        self.fenetre.mainloop()


if __name__ == "__main__":
    ApplicationNiveau1().demarrer()