"""interface.py : la grille dessinée dans un Canvas Tkinter.

Ce fichier ne contient aucun algorithme : il dessine ce qu'on lui donne.
Fonctions de dessin : dessiner_grille, dessiner_robot, dessiner_chemin, rafraichir.

Le fond (les cases libres) est dessiné une seule fois ; seuls les obstacles, le chemin
et le robot sont redessinés à chaque pas, ce qui rend l'animation plus fluide.
"""

import base64
import io
import math
import tkinter as tk
import tkinter.font as tkfont
from grille import OBSTACLE

try:                                   # Pillow : permet de lisser les bords (vrais coins arrondis)
    from PIL import Image, ImageDraw
    AVEC_PIL = True
except ImportError:
    AVEC_PIL = False

# --- Thèmes de couleurs : on peut en changer depuis l'application ---
THEMES = {
    "Orbit": {
        "FOND_FENETRE": "#f6f5fb", "CARTE": "#ffffff", "BORD": "#e9e7f1",
        "QUADRILLAGE": "#eeebf6", "GRILLE": "#ffffff", "GRILLE_BORD": "#eeebf6",
        "OBSTACLE_COULEUR": "#2c2a3e", "OBSTACLE_BORD": "#2c2a3e",
        "OBSTACLE_MOBILE": "#ed8d78", "OBSTACLE_MOBILE_BORD": "#ed8d78",
        "DEPART_COULEUR": "#50b49a", "ARRIVEE_COULEUR": "#f2a100",
        "ROBOT_COULEUR": "#2f80ed", "ROBOT_BORD": "#ffffff", "CHEMIN_COULEUR": "#6d3bf0",
        "TEXTE_COULEUR": "#45415c", "TEXTE_FONCE": "#1d1b2e",
        "BOUTON_FOND": "#6d3bf0", "BOUTON_ACTIF": "#5a2ad8", "BOUTON_TEXTE": "#ffffff",
        "BOUTON_SECONDAIRE": "#ffffff", "SELECTION": "#efe9ff", "ONGLET_ACTIF": "#6d3bf0",
        "EXPLOREES": "#e6e0fc",
    },
    "Studio": {
        "FOND_FENETRE": "#0b1020", "CARTE": "#151d2f", "BORD": "#26344a",
        "QUADRILLAGE": "#26344a", "GRILLE": "#eef3f8", "GRILLE_BORD": "#dbe4ee",
        "OBSTACLE_COULEUR": "#1b2638", "OBSTACLE_BORD": "#1b2638",
        "OBSTACLE_MOBILE": "#fb7185", "OBSTACLE_MOBILE_BORD": "#fb7185",
        "DEPART_COULEUR": "#34d399", "ARRIVEE_COULEUR": "#fbbf24",
        "ROBOT_COULEUR": "#38bdf8", "ROBOT_BORD": "#ffffff", "CHEMIN_COULEUR": "#818cf8",
        "TEXTE_COULEUR": "#91a0b8", "TEXTE_FONCE": "#f8fafc",
        "BOUTON_FOND": "#818cf8", "BOUTON_ACTIF": "#6366f1", "BOUTON_TEXTE": "#ffffff",
        "BOUTON_SECONDAIRE": "#20293c", "SELECTION": "#293651", "ONGLET_ACTIF": "#818cf8",
    },
    "Nuit": {               # inspiré de la maquette : fond sombre violet, grille claire
        "FOND_FENETRE": "#100e24", "CARTE": "#1a1836", "BORD": "#2e2b57", "QUADRILLAGE": "#2e2b57",
        "GRILLE": "#f4f4f8", "GRILLE_BORD": "#dedee8",
        "OBSTACLE_COULEUR": "#14122b", "OBSTACLE_BORD": "#14122b",
        "OBSTACLE_MOBILE": "#e07aa6", "OBSTACLE_MOBILE_BORD": "#e07aa6",
        "DEPART_COULEUR": "#2fbf8a", "ARRIVEE_COULEUR": "#f3c55f",
        "ROBOT_COULEUR": "#2fbf8a", "ROBOT_BORD": "#ffffff", "CHEMIN_COULEUR": "#8b6cf6",
        "TEXTE_COULEUR": "#a29fcf", "TEXTE_FONCE": "#f1efff",
        "BOUTON_FOND": "#7c5cf0", "BOUTON_ACTIF": "#9174f5", "BOUTON_TEXTE": "#ffffff",
        "BOUTON_SECONDAIRE": "#221f45", "SELECTION": "#2d2a5c", "ONGLET_ACTIF": "#7c5cf0",
    },
    "Capture": {            # fond crème, obstacles sombres
        "FOND_FENETRE": "#f2efe8", "CARTE": "#fbfaf7", "BORD": "#e3dfd3", "QUADRILLAGE": "#ebe7db",
        "OBSTACLE_COULEUR": "#252a35", "OBSTACLE_BORD": "#252a35",
        "OBSTACLE_MOBILE": "#b4808c", "OBSTACLE_MOBILE_BORD": "#b4808c",
        "DEPART_COULEUR": "#2a9d8f", "ARRIVEE_COULEUR": "#e9c46a",
        "ROBOT_COULEUR": "#2a9d8f", "ROBOT_BORD": "#ffffff", "CHEMIN_COULEUR": "#1f6f8b",
        "TEXTE_COULEUR": "#6b6f7a", "TEXTE_FONCE": "#1f2433",
        "BOUTON_FOND": "#1f2433", "BOUTON_ACTIF": "#3a4156", "BOUTON_TEXTE": "#ffffff",
        "SELECTION": "#e4e6ee", "ONGLET_ACTIF": "#1f2433",
    },
    "Océan": {
        "FOND_FENETRE": "#eaf4f7", "CARTE": "#ffffff", "BORD": "#d4e6ec", "QUADRILLAGE": "#e4eff3",
        "OBSTACLE_COULEUR": "#7d97b0", "OBSTACLE_BORD": "#6a839c",
        "OBSTACLE_MOBILE": "#f4a9bd", "OBSTACLE_MOBILE_BORD": "#e78fa8",
        "DEPART_COULEUR": "#86d6b4", "ARRIVEE_COULEUR": "#ffcb6b",
        "ROBOT_COULEUR": "#3f8fd8", "ROBOT_BORD": "#ffffff", "CHEMIN_COULEUR": "#8e6fe0",
        "TEXTE_COULEUR": "#5b7080", "TEXTE_FONCE": "#2d4356",
        "BOUTON_FOND": "#cde8f0", "BOUTON_ACTIF": "#b4dbe8", "ONGLET_ACTIF": "#4f9fc4",
    },
    "Bonbon": {
        "FOND_FENETRE": "#fdf1f4", "CARTE": "#fffafb", "BORD": "#f3d9e2", "QUADRILLAGE": "#f7e7ed",
        "OBSTACLE_COULEUR": "#b39ac9", "OBSTACLE_BORD": "#9d82b8",
        "OBSTACLE_MOBILE": "#ffb88f", "OBSTACLE_MOBILE_BORD": "#f59f70",
        "DEPART_COULEUR": "#9be0c4", "ARRIVEE_COULEUR": "#ffd56b",
        "ROBOT_COULEUR": "#6b9df0", "ROBOT_BORD": "#ffffff", "CHEMIN_COULEUR": "#27b5a3",
        "TEXTE_COULEUR": "#7a6070", "TEXTE_FONCE": "#4a3342",
        "BOUTON_FOND": "#fbd3e1", "BOUTON_ACTIF": "#f6bcd2", "ONGLET_ACTIF": "#ec7fa6",
    },
}

for _palette in THEMES.values():          # valeurs communes aux thèmes qui ne les définissent pas
    _palette.setdefault("GRILLE", _palette["CARTE"])
    _palette.setdefault("GRILLE_BORD", _palette["QUADRILLAGE"])
    _palette.setdefault("BOUTON_TEXTE", _palette["TEXTE_FONCE"])
    _palette.setdefault("BOUTON_SECONDAIRE", "#ffffff")
    _palette.setdefault("SELECTION", _palette["BOUTON_FOND"])
    _palette.setdefault("EXPLOREES", _palette["GRILLE_BORD"])


def appliquer_theme(nom):
    """Change les couleurs utilisées partout (variables du module)."""
    globals().update(THEMES[nom])


# Couleurs actuelles (définies ici pour que l'éditeur les reconnaisse ;
# appliquer_theme() les remplace quand on change de thème)
FOND_FENETRE = THEMES["Nuit"]["FOND_FENETRE"]
CARTE = THEMES["Nuit"]["CARTE"]
BORD = THEMES["Nuit"]["BORD"]
QUADRILLAGE = THEMES["Nuit"]["QUADRILLAGE"]
GRILLE = THEMES["Nuit"]["GRILLE"]
GRILLE_BORD = THEMES["Nuit"]["GRILLE_BORD"]
OBSTACLE_COULEUR = THEMES["Nuit"]["OBSTACLE_COULEUR"]
OBSTACLE_BORD = THEMES["Nuit"]["OBSTACLE_BORD"]
OBSTACLE_MOBILE = THEMES["Nuit"]["OBSTACLE_MOBILE"]
OBSTACLE_MOBILE_BORD = THEMES["Nuit"]["OBSTACLE_MOBILE_BORD"]
DEPART_COULEUR = THEMES["Nuit"]["DEPART_COULEUR"]
ARRIVEE_COULEUR = THEMES["Nuit"]["ARRIVEE_COULEUR"]
ROBOT_COULEUR = THEMES["Nuit"]["ROBOT_COULEUR"]
ROBOT_BORD = THEMES["Nuit"]["ROBOT_BORD"]
CHEMIN_COULEUR = THEMES["Nuit"]["CHEMIN_COULEUR"]
TEXTE_COULEUR = THEMES["Nuit"]["TEXTE_COULEUR"]
TEXTE_FONCE = THEMES["Nuit"]["TEXTE_FONCE"]
BOUTON_FOND = THEMES["Nuit"]["BOUTON_FOND"]
BOUTON_ACTIF = THEMES["Nuit"]["BOUTON_ACTIF"]
BOUTON_TEXTE = THEMES["Nuit"]["BOUTON_TEXTE"]
BOUTON_SECONDAIRE = THEMES["Nuit"]["BOUTON_SECONDAIRE"]
SELECTION = THEMES["Nuit"]["SELECTION"]
ONGLET_ACTIF = THEMES["Nuit"]["ONGLET_ACTIF"]
EXPLOREES = THEMES["Nuit"]["EXPLOREES"]

appliquer_theme("Orbit")          # thème principal : tableau de bord clair et précis
POLICE = "Open Sans"
POLICE_DEMI_GRASSE = "Open Sans SemiBold"      # utilisée si elle est installée, sinon gras normal
POLICE_SPARTAN = "League Spartan"
# Échelle générale : 1 = fenêtre de 1024 pixels de large (réglée selon l'écran)
ECHELLE = 1.0
# Arrondi des obstacles : 0.15 = coins légèrement arrondis, 0.5 = cercle
RAYON_OBSTACLES = 0.2
VERSION = "v5 : angles arrondis lissés (Pillow)" if AVEC_PIL else "v5 : sans Pillow, arrondis simplifiés"
print("interface.py chargé,", VERSION)      # pour vérifier qu'on utilise le bon fichier
if not AVEC_PIL:
    print("Pour des coins arrondis bien lisses, installe Pillow :  pip install pillow")


def melanger(couleur1, couleur2, t):
    """Mélange deux couleurs "#rrggbb" : t = 0 donne couleur1, t = 1 donne couleur2."""
    rgb1 = [int(couleur1[k:k + 2], 16) for k in (1, 3, 5)]
    rgb2 = [int(couleur2[k:k + 2], 16) for k in (1, 3, 5)]
    rgb = [round(a + (b - a) * t) for a, b in zip(rgb1, rgb2)]
    return "#%02x%02x%02x" % tuple(rgb)


def points_arrondis(x1, y1, x2, y2, rayon, pas=4):
    """Points d'un rectangle aux angles arrondis (quatre quarts de cercle)."""
    rayon = min(rayon, (x2 - x1) / 2, (y2 - y1) / 2)
    coins = [(x2 - rayon, y1 + rayon, -90),    # haut droite
             (x2 - rayon, y2 - rayon, 0),      # bas droite
             (x1 + rayon, y2 - rayon, 90),     # bas gauche
             (x1 + rayon, y1 + rayon, 180)]    # haut gauche
    points = []
    for centre_x, centre_y, debut in coins:
        for k in range(pas + 1):
            angle = math.radians(debut + 90 * k / pas)
            points.append(centre_x + rayon * math.cos(angle))
            points.append(centre_y + rayon * math.sin(angle))
    return points


# ---------- outils de mise en page ----------
def px(valeur):
    """Convertit une mesure de la maquette (1024 pixels de large) en pixels réels."""
    return max(1, round(valeur * ECHELLE))


def police(taille, gras=False):
    """Police des textes ; la taille est en pixels de la maquette."""
    if not gras:
        return (POLICE, -px(taille))
    if POLICE_DEMI_GRASSE in tkfont.families():
        return (POLICE_DEMI_GRASSE, -px(taille))
    return (POLICE, -px(taille), "bold")


def police_titre(taille):
    return (POLICE_SPARTAN, -px(taille), "bold")


_images = {}                       # images déjà dessinées (Tkinter exige d'en garder une référence)


def image_tk(cle, dessiner):
    """Renvoie l'image demandée ; elle n'est dessinée que la première fois."""
    if cle not in _images:
        tampon = io.BytesIO()
        dessiner().save(tampon, "PNG", compress_level=1)
        _images[cle] = tk.PhotoImage(data=base64.b64encode(tampon.getvalue()))
    return _images[cle]


def dessiner_arrondi(canvas, x1, y1, x2, y2, rayon, fond, bord=None, tags="arrondi"):
    """Rectangle à coins arrondis lissés (avec Pillow), bord de 1 pixel."""
    bord = bord or fond
    if not AVEC_PIL:
        canvas.create_polygon(points_arrondis(x1, y1, x2 - 1, y2 - 1, rayon, 6),
                              fill=fond, outline=bord, tags=tags)
        return
    largeur, hauteur, derriere = int(x2 - x1), int(y2 - y1), canvas["bg"]

    def dessiner():
        e = 4
        grand = Image.new("RGB", (largeur * e, hauteur * e), derriere)
        ImageDraw.Draw(grand).rounded_rectangle(
            [0, 0, largeur * e - 1, hauteur * e - 1],
            radius=rayon * e, fill=fond, outline=bord, width=e)
        return grand.resize((largeur, hauteur), Image.BOX)

    image = image_tk(("arrondi", largeur, hauteur, rayon, fond, bord, derriere), dessiner)
    canvas.create_image(x1, y1, anchor="nw", image=image, tags=tags)


def dessiner_pastille(canvas, x, y, diametre, couleur, contour=None, epaisseur=0, tags="pastille"):
    """Disque lissé centré en (x, y), avec un contour éventuel."""
    diametre = int(diametre)
    contour = contour or couleur
    if not AVEC_PIL:
        r = diametre / 2
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=contour, outline="", tags=tags)
        r -= epaisseur
        canvas.create_oval(x - r, y - r, x + r, y + r, fill=couleur, outline="", tags=tags)
        return

    def dessiner():
        e = 8
        cote = diametre * e
        rgb = tuple(int(contour[k:k + 2], 16) for k in (1, 3, 5))
        grand = Image.new("RGBA", (cote, cote), rgb + (0,))
        crayon = ImageDraw.Draw(grand)
        crayon.ellipse([0, 0, cote - 1, cote - 1], fill=contour)
        m = epaisseur * e
        crayon.ellipse([m, m, cote - 1 - m, cote - 1 - m], fill=couleur)
        return grand.resize((diametre, diametre), Image.BOX)

    image = image_tk(("pastille", diametre, couleur, contour, epaisseur), dessiner)
    canvas.create_image(int(x), int(y), image=image, tags=tags)


class TitreEspace(tk.Canvas):
    """Petit titre en capitales aux lettres espacées (Tkinter ne sait pas le faire seul)."""
    def __init__(self, parent, texte, couleur, taille=11, espacement=1.2):
        super().__init__(parent, bg=parent["bg"], highlightthickness=0, height=px(taille + 5))
        self.couleur, self.taille, self.espacement = couleur, taille, espacement
        self.ecrire(texte)

    def ecrire(self, texte):
        self.delete("all")
        fonte = tkfont.Font(font=police_titre(self.taille))
        x, y = 0, int(self["height"]) // 2
        for lettre in texte:
            self.create_text(round(x), y, text=lettre, anchor="w", fill=self.couleur,
                             font=police_titre(self.taille))
            x += fonte.measure(lettre) + self.espacement * ECHELLE
        self.config(width=round(x))


class Interface:
    def __init__(self, parent, grille, depart, arrivee, taille_case=13):
        self.grille = grille            # la MEME liste que celle de la simulation
        self.depart = depart
        self.arrivee = arrivee
        self.taille_case = taille_case
        self.position_robot = depart
        self.chemin = []                # cases à relier par la ligne du chemin
        self.obstacles_mobiles = set()  # cases à dessiner en "obstacle mobile"
        self.sur_clic = None            # fonction appelée avec la case cliquée
        self.base = None                # image du fond (cases libres), avec Pillow
        self.sprites = {}               # petites images d'obstacle, avec Pillow
        self.image_tk = None
        self.id_image = None
        self.dernier_cadre = None

        nb_lignes = len(grille)
        nb_colonnes = len(grille[0])
        self.cadre = tk.Canvas(parent, bg=parent["bg"], highlightthickness=0)   # contour arrondi
        self.cadre.pack()
        self.canvas = tk.Canvas(self.cadre,
                                width=nb_colonnes * taille_case,
                                height=nb_lignes * taille_case,
                                bg=GRILLE_BORD, highlightthickness=0, bd=0, relief=tk.FLAT,
                                scrollregion=(0, 0, nb_colonnes * taille_case, nb_lignes * taille_case))
        self.dessiner_cadre()
        self.canvas.bind("<Button-1>", self.clic_sur_case)
        self.preparer_fond()
        self.rafraichir()

    def dessiner_cadre(self):
        """Contour clair et arrondi autour de la grille."""
        marge = px(3)
        largeur = len(self.grille[0]) * self.taille_case + 2 * marge
        hauteur = len(self.grille) * self.taille_case + 2 * marge
        self.cadre.delete("all")
        self.cadre.config(width=largeur, height=hauteur)
        dessiner_arrondi(self.cadre, 0, 0, largeur, hauteur, px(5), GRILLE_BORD)
        self.cadre.create_window(marge, marge, anchor="nw", window=self.canvas)

    def changer_taille(self, taille_case):
        """Change la taille des cases (la grille est redessinée)."""
        self.taille_case = taille_case
        largeur = len(self.grille[0]) * taille_case
        hauteur = len(self.grille) * taille_case
        self.canvas.config(width=largeur, height=hauteur, scrollregion=(0, 0, largeur, hauteur))
        self.dessiner_cadre()
        self.canvas.delete("all")
        self.preparer_fond()
        self.rafraichir()

    def clic_sur_case(self, evenement):
        colonne = evenement.x // self.taille_case
        ligne = evenement.y // self.taille_case
        if not (0 <= ligne < len(self.grille) and 0 <= colonne < len(self.grille[0])):
            return
        if self.sur_clic is not None:
            self.sur_clic((ligne, colonne))

    # ---------- dessin ----------
    def coordonnees_case(self, case):
        ligne, colonne = case
        t = self.taille_case
        return colonne * t, ligne * t, (colonne + 1) * t, (ligne + 1) * t

    def centre_case(self, case):
        x1, y1, x2, y2 = self.coordonnees_case(case)
        # la dernière ligne de pixels de la case est le quadrillage : le centre est avant
        return (x1 + x2 - 1) // 2, (y1 + y2 - 1) // 2

    # ---------- avec Pillow : dessin lissé (suréchantillonné) ----------
    def preparer_fond(self):
        if AVEC_PIL:
            self.preparer_images()
            self.id_image = self.canvas.create_image(0, 0, anchor="nw", tags="image")
        else:
            self.dessiner_fond()

    def preparer_images(self):
        """Dessine le fond et les obstacles en grand, puis réduit : les bords sont lissés."""
        echelle = 4
        t = self.taille_case
        nb_lignes = len(self.grille)
        nb_colonnes = len(self.grille[0])
        if hasattr(Image, "Resampling"):
            lissage = Image.Resampling.LANCZOS
        else:
            lissage = Image.LANCZOS

        # cases blanches séparées par un quadrillage fin d'un pixel
        self.base = Image.new("RGB", (nb_colonnes * t, nb_lignes * t), GRILLE)
        crayon = ImageDraw.Draw(self.base)
        trait = melanger(GRILLE_BORD, GRILLE, 0.15)
        for colonne in range(1, nb_colonnes):
            crayon.line([colonne * t - 1, 0, colonne * t - 1, nb_lignes * t], fill=trait)
        for ligne in range(1, nb_lignes):
            crayon.line([0, ligne * t - 1, nb_colonnes * t, ligne * t - 1], fill=trait)

        cote = t - 1
        self.sprites = {}
        for nom, couleur in (("fixe", OBSTACLE_COULEUR), ("mobile", OBSTACLE_MOBILE)):
            rouge, vert, bleu = (int(couleur[k:k + 2], 16) for k in (1, 3, 5))
            sprite = Image.new("RGBA", (cote * echelle, cote * echelle), (rouge, vert, bleu, 0))
            ImageDraw.Draw(sprite).rounded_rectangle(
                [0, 0, cote * echelle - 1, cote * echelle - 1],
                radius=cote * echelle * RAYON_OBSTACLES, fill=(rouge, vert, bleu, 255))
            self.sprites[nom] = sprite.resize((cote, cote), lissage)

    def composer_image(self, grille):
        """Pose les obstacles sur le fond et affiche l'image dans le canvas."""
        cadre = self.base.copy()
        t = self.taille_case
        for ligne in range(len(grille)):
            for colonne in range(len(grille[0])):
                if grille[ligne][colonne] != OBSTACLE:
                    continue
                if (ligne, colonne) in self.obstacles_mobiles:
                    sprite = self.sprites["mobile"]
                else:
                    sprite = self.sprites["fixe"]
                cadre.paste(sprite, (colonne * t, ligne * t), sprite)
        self.dernier_cadre = cadre
        tampon = io.BytesIO()
        cadre.save(tampon, "PNG", compress_level=1)
        self.image_tk = tk.PhotoImage(data=base64.b64encode(tampon.getvalue()))
        self.canvas.itemconfig(self.id_image, image=self.image_tk)

    # ---------- sans Pillow : dessin simple ----------
    def dessiner_fond(self):
        """Les cases libres : un fond blanc et un quadrillage fin, dessinés une seule fois."""
        t = self.taille_case
        largeur = len(self.grille[0]) * t
        hauteur = len(self.grille) * t
        trait = melanger(GRILLE_BORD, GRILLE, 0.15)
        self.canvas.create_rectangle(0, 0, largeur, hauteur, fill=GRILLE, outline="", tags="fond")
        for x in range(t - 1, largeur - 1, t):
            self.canvas.create_line(x, 0, x, hauteur, fill=trait, tags="fond")
        for y in range(t - 1, hauteur - 1, t):
            self.canvas.create_line(0, y, largeur, y, fill=trait, tags="fond")

    def dessiner_carre_arrondi(self, x1, y1, x2, y2, remplissage, bord, rayon, tags="dyn"):
        """Carré aux angles arrondis, dessiné avec de vrais quarts de cercle."""
        pas = 4 if tags == "dyn" else 3
        self.canvas.create_polygon(points_arrondis(x1, y1, x2, y2, rayon, pas),
                                   fill=remplissage, outline=bord, tags=tags)

    def dessiner_grille(self, grille):
        """Les obstacles : des carrés aux angles bien arrondis."""
        if AVEC_PIL:
            self.composer_image(grille)
            return
        for ligne in range(len(grille)):
            for colonne in range(len(grille[0])):
                if grille[ligne][colonne] != OBSTACLE:
                    continue
                case = (ligne, colonne)
                x1, y1, x2, y2 = self.coordonnees_case(case)
                if case in self.obstacles_mobiles:
                    remplissage, bord = OBSTACLE_MOBILE, OBSTACLE_MOBILE_BORD
                else:
                    remplissage, bord = OBSTACLE_COULEUR, OBSTACLE_BORD
                cote = self.taille_case - 1
                self.dessiner_carre_arrondi(x1, y1, x2 - 2, y2 - 2,
                                            remplissage, bord, cote * RAYON_OBSTACLES)

    def diametre(self, proportion):
        """Diamètre en pixels, de même parité que la case pour rester bien centré."""
        cote = self.taille_case - 1
        d = max(4, round(cote * proportion))
        return d if (cote - d) % 2 == 0 else d + 1

    def dessiner_marque_depart(self):
        if self.position_robot == self.depart:      # le robot est dessus : rien à marquer
            return
        x, y = self.centre_case(self.depart)
        dessiner_pastille(self.canvas, x, y, self.diametre(0.75), GRILLE,
                          melanger(ROBOT_COULEUR, GRILLE, 0.35), 1.5, tags="dyn")

    def dessiner_destination(self):
        x, y = self.centre_case(self.arrivee)
        dessiner_pastille(self.canvas, x, y, self.diametre(1), ARRIVEE_COULEUR,
                          melanger(ARRIVEE_COULEUR, GRILLE, 0.78), 1.3, tags="dyn")

    def dessiner_chemin(self, chemin):
        if len(chemin) < 2:
            return
        points = []
        for case in chemin:
            x, y = self.centre_case(case)
            points.extend([x, y])
        # halo clair sous la ligne, puis la ligne
        self.canvas.create_line(points, fill=melanger(CHEMIN_COULEUR, GRILLE, 0.72),
                                width=max(4, round(self.taille_case * 0.6)),
                                capstyle=tk.ROUND, joinstyle=tk.ROUND, tags="dyn")
        self.canvas.create_line(points, fill=CHEMIN_COULEUR,
                                width=max(2, round(self.taille_case * 0.23)),
                                capstyle=tk.ROUND, joinstyle=tk.ROUND, tags="dyn")

    def dessiner_robot(self, position):
        x, y = self.centre_case(position)
        dessiner_pastille(self.canvas, x, y, self.diametre(0.8), ROBOT_COULEUR, tags="dyn")

    def rafraichir(self, position=None, chemin=None):
        """Redessine les obstacles, le chemin et le robot (le fond reste en place)."""
        if position is not None:
            self.position_robot = position
        if chemin is not None:
            self.chemin = chemin
        self.canvas.delete("dyn")
        self.dessiner_grille(self.grille)
        self.dessiner_marque_depart()
        self.dessiner_chemin(self.chemin)
        self.dessiner_destination()
        self.dessiner_robot(self.position_robot)