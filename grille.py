"""grille.py : socle commun du projet (grille, cases, voisins, obstacles)."""

# --- Valeurs possibles dans une case ---
LIBRE = 0
OBSTACLE = 1

# --- Taille par défaut (ne jamais écrire 60 en dur ailleurs dans le code) ---
NB_LIGNES = 60          # l'énoncé exige au minimum 60 x 60
NB_COLONNES = 60

# La grille est une liste de listes : grille[ligne][colonne]
# Une case est un tuple : (ligne, colonne)

# Les 4 déplacements possibles : (changement de ligne, changement de colonne)
DIRECTIONS = [
    (-1, 0),   # haut
    (1, 0),    # bas
    (0, -1),   # gauche
    (0, 1),    # droite
]


def creer_grille(nb_lignes=NB_LIGNES, nb_colonnes=NB_COLONNES):
    """Crée une grille où toutes les cases sont libres."""
    grille = []
    for _ in range(nb_lignes):
        ligne = [LIBRE] * nb_colonnes
        grille.append(ligne)
    return grille


def dans_la_grille(grille, case):
    """Vrai si la case est à l'intérieur de la grille."""
    ligne, colonne = case
    nb_lignes = len(grille)
    nb_colonnes = len(grille[0])
    return 0 <= ligne < nb_lignes and 0 <= colonne < nb_colonnes


def case_libre(grille, case):
    """Vrai si la case est dans la grille ET n'est pas un obstacle."""
    if not dans_la_grille(grille, case):
        return False
    ligne, colonne = case
    return grille[ligne][colonne] == LIBRE


def voisins(grille, case):
    """Liste des cases voisines où le robot peut aller (haut, bas, gauche, droite)."""
    ligne, colonne = case
    liste_voisins = []
    for decalage_ligne, decalage_colonne in DIRECTIONS:
        case_voisine = (ligne + decalage_ligne, colonne + decalage_colonne)
        if case_libre(grille, case_voisine):
            liste_voisins.append(case_voisine)
    return liste_voisins


def ajouter_obstacle(grille, case):
    """Pose un obstacle sur la case. Renvoie True si la grille a changé."""
    if not dans_la_grille(grille, case):
        return False
    ligne, colonne = case
    if grille[ligne][colonne] == OBSTACLE:
        return False
    grille[ligne][colonne] = OBSTACLE
    return True


def retirer_obstacle(grille, case):
    """Enlève l'obstacle de la case. Renvoie True si la grille a changé."""
    if not dans_la_grille(grille, case):
        return False
    ligne, colonne = case
    if grille[ligne][colonne] == LIBRE:
        return False
    grille[ligne][colonne] = LIBRE
    return True


def grille_de_test():
    """Petite grille 8x8 fixe pour les tests (départ (0,0), arrivée (7,7))."""
    grille = creer_grille(8, 8)
    obstacles = [
        (1, 1), (1, 2), (1, 3), (1, 4), (1, 5),
        (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (3, 7),
        (5, 0), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5),
        (6, 5), (6, 6),
    ]
    for case in obstacles:
        ajouter_obstacle(grille, case)
    return grille


def afficher_grille(grille, chemin=None, depart=None, arrivee=None):
    """Affiche la grille dans la console.
    # = obstacle, . = libre, * = chemin, D = départ, A = arrivée"""
    cases_du_chemin = set(chemin or [])
    for ligne in range(len(grille)):
        texte = ""
        for colonne in range(len(grille[0])):
            case = (ligne, colonne)
            if case == depart:
                texte += "D "
            elif case == arrivee:
                texte += "A "
            elif grille[ligne][colonne] == OBSTACLE:
                texte += "# "
            elif case in cases_du_chemin:
                texte += "* "
            else:
                texte += ". "
        print(texte)


if __name__ == "__main__":
    # Tests rapides : lance "python grille.py"
    grille = creer_grille(5, 5)
    assert len(voisins(grille, (0, 0))) == 2      # coin : 2 voisins
    assert len(voisins(grille, (0, 2))) == 3      # bord : 3 voisins
    assert len(voisins(grille, (2, 2))) == 4      # centre : 4 voisins
    ajouter_obstacle(grille, (2, 3))
    assert not case_libre(grille, (2, 3))
    assert len(voisins(grille, (2, 2))) == 3      # un voisin est bloqué
    assert not case_libre(grille, (-1, 0))        # hors de la grille
    retirer_obstacle(grille, (2, 3))
    assert case_libre(grille, (2, 3))
    print("Tous les tests passent.")
    afficher_grille(grille_de_test(), depart=(0, 0), arrivee=(7, 7))