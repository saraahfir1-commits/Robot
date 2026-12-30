"""application.py : fenêtre principale avec un onglet par niveau (1, 2 et 3)."""

import random
import time
import tkinter as tk
import tkinter.font as tkfont
import ctypes
from pathlib import Path

import interface as ui
from interface import Interface
from grille import (creer_grille, ajouter_obstacle, retirer_obstacle, LIBRE,
                    NB_LIGNES, NB_COLONNES)
from grilles_test import poser_obstacles_eparpilles
from recherche_chemin import trouver_chemin
from plus_court_chemin import chercher_plus_court, chercher_automatique
from simulation import Simulation, EN_MARCHE, ARRIVE, BLOQUE


def charger_polices_google():
    """Charge les polices .ttf locales sous Windows si le dossier fonts/ existe."""
    dossier = Path(__file__).resolve().parent / "fonts"
    if dossier.exists() and hasattr(ctypes, "windll"):
        for fichier in dossier.glob("*.ttf"):
            ctypes.windll.gdi32.AddFontResourceW(str(fichier))


charger_polices_google()


def activer_nettete_windows():
    """Active la mise à l'échelle DPI pour éviter les textes flous sous Windows."""
    if hasattr(ctypes, "windll"):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except (AttributeError, OSError):
            pass


activer_nettete_windows()

NIVEAUX = {
    1: ("Recherche d'un chemin",
        "Trouvez un chemin valide entre le robot et la destination, en évitant les obstacles fixes.",
        "Grille prête. Cliquez sur Calculer pour tracer la route."),
    2: ("Obstacles en temps réel",
        "Des obstacles apparaissent et disparaissent pendant la marche. Le robot replanifie dès que sa route est bloquée.",
        "Cliquez sur la grille pour poser ou retirer un obstacle mobile, même en pleine course."),
    3: ("Plus court chemin sous contrainte de temps",
        "Choisissez l'algorithme et son budget de calcul. Les mesures se mettent à jour en direct.",
        "Un budget serré interrompt la recherche : le chemin du niveau 1 sert alors de secours."),
}

# Taille de case forcée (en pixels) ; None = calcul auto selon l'écran
TAILLE_CASE_FORCEE = None

VITESSES = {1: ("Très lente", 400), 2: ("Lente", 250), 3: ("Moyenne", 150),
            4: ("Rapide", 70), 5: ("Très rapide", 25)}

ALGORITHMES = [
    ("auto", "Automatique", "Choisit la méthode selon la situation"),
    ("glouton", "Glouton + retour arrière", "Niveau 1 : rapide, pas forcément le plus court"),
    ("vagues", "Vagues", "Plus court chemin, explore tout autour"),
    ("deux_cotes", "Vagues des deux côtés", "Plus court chemin, explore moins"),
]


class BoutonArrondi:
    """Bouton custom sur Canvas pour garder des coins arrondis propres."""
    def __init__(self, parent, texte, commande, fond, premier_plan,
                 survol, alignement="center", police=None, hauteur=36,
                 bordure="#e4e1ee", numero=None, largeur=None):
        self.commande = commande
        self.state = tk.NORMAL
        self.text = texte
        self.bg = fond
        self.fg = premier_plan
        self.survol = survol
        self.alignement = alignement
        self.police = police or ui.police(11, gras=True)
        self.bordure = bordure
        self.numero = numero

        hauteur = ui.px(hauteur)
        self.frame = tk.Frame(parent, bg=parent["bg"], height=hauteur)
        if largeur is not None:
            self.frame.config(width=ui.px(largeur))
        self.frame.pack_propagate(False)
        self.canvas = tk.Canvas(self.frame, height=hauteur,
                                highlightthickness=0, bg=parent["bg"],
                                cursor="hand2")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._clic)
        self.canvas.bind("<Enter>", self._survol)
        self.canvas.bind("<Leave>", self._sortie)
        self.frame.bind("<Configure>", lambda e: self.redessiner())

    def _clic(self, evenement=None):
        if self.state == tk.NORMAL:
            self.commande()

    def _survol(self, evenement=None):
        if self.state == tk.NORMAL:
            self.redessiner(self.survol)

    def _sortie(self, evenement=None):
        self.redessiner()

    def redessiner(self, fond=None):
        """Redessine le fond arrondi, le numéro éventuel et le libellé."""
        largeur = max(20, self.frame.winfo_width())
        hauteur = max(20, self.frame.winfo_height())
        self.canvas.delete("all")
        couleur_fond = fond if fond is not None else self.bg
        couleur_bord = couleur_fond if couleur_fond == ui.ONGLET_ACTIF else self.bordure
        ui.dessiner_arrondi(self.canvas, 0, 0, largeur, hauteur, ui.px(8),
                            couleur_fond, couleur_bord)
        couleur_texte = ui.TEXTE_COULEUR if self.state == tk.DISABLED else self.fg
        if self.numero is not None:
            couleur_numero = "#d9cdff" if couleur_fond == ui.ONGLET_ACTIF else "#6b6880"
            self.canvas.create_text(ui.px(11), hauteur // 2, text=self.numero,
                                    fill=couleur_numero,
                                    font=ui.police_titre(11),
                                    anchor="w")
            self.canvas.create_text(ui.px(32), hauteur // 2, text=self.text,
                                    fill=couleur_texte,
                                    font=self.police,
                                    anchor="w")
        else:
            x = ui.px(13) if self.alignement == "w" else largeur // 2
            anchor = "w" if self.alignement == "w" else "center"
            self.canvas.create_text(x, hauteur // 2, text=self.text,
                                    fill=couleur_texte, font=self.police,
                                    anchor=anchor)

    def pack(self, *args, **kwargs):
        self.frame.pack(*args, **kwargs)
        self.frame.after_idle(self.redessiner)

    def pack_forget(self):
        self.frame.pack_forget()

    def config(self, **kwargs):
        if "text" in kwargs:
            self.text = kwargs["text"]
        if "bg" in kwargs:
            self.bg = kwargs["bg"]
        if "fg" in kwargs:
            self.fg = kwargs["fg"]
        if "activebackground" in kwargs:
            self.survol = kwargs["activebackground"]
        if "state" in kwargs:
            self.state = kwargs["state"]
        self.redessiner()

    configure = config


class CarteArrondie:
    """Conteneur arrondi qui embarque un Frame Tkinter."""
    def __init__(self, parent, largeur=None, fond=None, bord=None, rayon=10):
        self.fond = fond or ui.CARTE
        self.bord = bord or ui.BORD
        self.rayon = ui.px(rayon)
        self.marge = ui.px(4)
        self.frame = tk.Frame(parent, bg=parent["bg"])
        if largeur is not None:
            self.frame.config(width=ui.px(largeur))
        self.frame.pack_propagate(False)
        self.canvas = tk.Canvas(self.frame, bg=parent["bg"],
                                highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.contenu = tk.Frame(self.canvas, bg=self.fond)
        self.id_contenu = self.canvas.create_window(
            self.marge, self.marge, anchor="nw", window=self.contenu)
        self.frame.bind("<Configure>", lambda e: self.redessiner())
        self.canvas.bind("<Configure>", lambda e: self.redessiner())

    def redessiner(self):
        """Adapte le fond arrondi et la zone intérieure à la taille actuelle."""
        largeur = max(20, self.frame.winfo_width())
        hauteur = max(20, self.frame.winfo_height())
        self.canvas.delete("fond")
        ui.dessiner_arrondi(self.canvas, 0, 0, largeur, hauteur, self.rayon,
                            self.fond, self.bord, tags="fond")
        self.canvas.tag_lower("fond")
        self.canvas.itemconfig(self.id_contenu,
                               width=max(1, largeur - 2 * self.marge),
                               height=max(1, hauteur - 2 * self.marge))

    def pack(self, *args, **kwargs):
        self.frame.pack(*args, **kwargs)
        self.frame.after_idle(self.redessiner)

    def pack_forget(self):
        self.frame.pack_forget()

    def pack_propagate(self, valeur):
        self.frame.pack_propagate(valeur)

    def ajuster_a_contenu(self):
        """Ajuste la hauteur de la carte à son contenu interne."""
        self.contenu.update_idletasks()
        self.frame.configure(height=self.contenu.winfo_reqheight() + 2 * self.marge)
        self.frame.after_idle(self.redessiner)


class Application:
    def __init__(self):
        self.fenetre = tk.Tk()
        self.fenetre.title("Robot - Navigation")
        self.fenetre.configure(bg=ui.FOND_FENETRE)
        self.fenetre.resizable(False, False)

        # Grille unique partagée entre l'IHM et la simulation
        self.grille = creer_grille()
        self.depart = (0, 0)
        self.arrivee = (NB_LIGNES - 1, NB_COLONNES - 1)
        poser_obstacles_eparpilles(self.grille)
        self.mobiles = set()

        self.choisir_echelle()

        # État de la simulation et des mesures
        self.niveau = 1
        self.simulation = None
        self.en_animation = False
        self.tache = None
        self.pas = 0
        self.cumul_explorees = 0
        self.dernier_temps_ms = 0.0
        self.cumul_calcul_ms = 0.0
        self.dernier_optimal = True
        self.derniere_decision = ""
        self.mobiles_actifs = True
        self.temps_ecoule = 0.0
        self.debut_segment = None
        self.tache_chrono = None

        self.choix_algo = tk.StringVar(value="auto")
        self.vitesse = tk.IntVar(value=3)
        self.budget = tk.IntVar(value=50)

        self.construire_fenetre()
        self.changer_niveau(1)
        self.ajuster_fenetre()

    def creer_carte(self, parent, titre, hauteur):
        """Crée une carte arrondie avec son titre et renvoie le frame intérieur."""
        panneau = CarteArrondie(parent, fond=ui.CARTE, bord=ui.BORD)
        panneau.frame.config(height=ui.px(hauteur))
        carte = panneau.contenu
        carte._enveloppe = panneau
        ui.TitreEspace(carte, titre, ui.TEXTE_COULEUR).pack(
            anchor="w", padx=ui.px(9), pady=(ui.px(9), ui.px(9)))
        return carte

    def creer_bouton(self, parent, texte, commande, principal=False):
        """Crée un bouton stylé selon son rôle (principal, effacer, secondaire)."""
        if principal:
            fond, premier_plan, survol, bordure = (
                ui.BOUTON_FOND, ui.BOUTON_TEXTE, ui.BOUTON_ACTIF, ui.BOUTON_FOND)
        elif texte == "Effacer":
            fond, premier_plan, survol, bordure = (
                "#fcf0ea", "#95582f", "#f9e4da", "#f3ddd2")
        else:
            fond, premier_plan, survol, bordure = (
                ui.BOUTON_SECONDAIRE, ui.BOUTON_FOND, ui.SELECTION, "#dcd8e8")
        return BoutonArrondi(parent, texte, commande, fond, premier_plan,
                             survol, alignement="center", hauteur=36,
                             bordure=bordure)

    def construire_fenetre(self):
        """Monte l'en-tête, le rail gauche, la grille centrale et la colonne droite."""
        px = ui.px

        # En-tête
        entete = tk.Frame(self.fenetre, bg=ui.CARTE, height=px(92))
        entete.pack(fill=tk.X)
        entete.pack_propagate(False)

        logo = tk.Canvas(entete, width=px(36), height=px(36), bg=ui.CARTE, highlightthickness=0)
        logo.place(x=px(12), y=px(28))
        ui.dessiner_arrondi(logo, 0, 0, px(36), px(36), px(8), "#ece7fd")
        ui.dessiner_pastille(logo, px(18), px(18), px(20), "#ffffff", "#cfe2fb", 1)
        ui.dessiner_pastille(logo, px(18), px(18), px(12), ui.ROBOT_COULEUR)

        marque = tk.Frame(entete, bg=ui.CARTE)
        marque.place(x=px(61), y=px(7))
        self.etiquette_niveau = ui.TitreEspace(marque, "NIVEAU 1", ui.ONGLET_ACTIF)
        self.etiquette_niveau.pack(anchor="w")
        self.etiquette_titre = tk.Label(marque, bg=ui.CARTE, fg=ui.TEXTE_FONCE, bd=0, padx=0, pady=0,
                                        font=ui.police_titre(19), anchor="w")
        self.etiquette_titre.pack(anchor="w", pady=(px(3), px(3)))
        self.etiquette_sous_titre = tk.Label(marque, bg=ui.CARTE, fg=ui.TEXTE_COULEUR,
                                             bd=0, padx=0, pady=0, justify=tk.LEFT,
                                             font=ui.police(12, gras=True), anchor="w",
                                             wraplength=px(900))
        self.etiquette_sous_titre.pack(anchor="w")

        corps = tk.Frame(self.fenetre, bg=ui.FOND_FENETRE)
        corps.pack(fill=tk.BOTH, expand=True, padx=(px(12), px(14)), pady=(px(19), px(17)))

        # Rail gauche : missions et contrôles
        panneau_rail = CarteArrondie(corps, largeur=176, fond=ui.CARTE, bord=ui.BORD)
        panneau_rail.pack(side=tk.LEFT, anchor="n", padx=(0, px(16)))
        rail = panneau_rail.contenu
        self.panneau_rail = panneau_rail

        ui.TitreEspace(rail, "MISSIONS", ui.TEXTE_COULEUR).pack(
            anchor="w", padx=px(10), pady=(px(9), px(7)))
        self.boutons_niveaux = {}
        for numero, libelle in ((1, "Chemin"), (2, "Temps réel"), (3, "Optimal")):
            bouton = BoutonArrondi(
                rail, libelle, lambda n=numero: self.changer_niveau(n),
                ui.CARTE, ui.TEXTE_FONCE, ui.SELECTION,
                alignement="w", hauteur=36, bordure=ui.BORD,
                numero=f"{numero:02d}")
            bouton.pack(fill=tk.X, padx=px(10), pady=px(3))
            self.boutons_niveaux[numero] = bouton

        tk.Frame(rail, bg=ui.BORD, height=1).pack(fill=tk.X, padx=px(10), pady=(px(14), px(14)))
        ui.TitreEspace(rail, "CONTRÔLES", ui.TEXTE_COULEUR).pack(
            anchor="w", padx=px(10), pady=(0, px(6)))
        self.barre_boutons = tk.Frame(rail, bg=ui.CARTE)
        self.barre_boutons.pack(fill=tk.X, padx=px(10), pady=(0, px(6)))
        self.boutons = {
            "calculer": self.creer_bouton(self.barre_boutons, "Calculer", self.calculer_chemin, True),
            "effacer": self.creer_bouton(self.barre_boutons, "Effacer", self.effacer_chemin),
            "demarrer": self.creer_bouton(self.barre_boutons, "Démarrer", self.demarrer_simulation),
            "reinit": self.creer_bouton(self.barre_boutons, "Réinitialiser", self.reinitialiser),
        }

        # Colonne droite : mesures, légende, algorithme (niveau 3)
        colonne = tk.Frame(corps, bg=ui.FOND_FENETRE, width=px(204))
        colonne.pack(side=tk.RIGHT, fill=tk.Y)
        colonne.pack_propagate(False)

        # Zone centrale : consigne, grille et barre de statut
        panneau_centre = CarteArrondie(corps, fond=ui.CARTE, bord=ui.BORD)
        panneau_centre.pack(side=tk.LEFT, anchor="n", fill=tk.X,
                            expand=True, padx=(0, px(16)))
        centre = panneau_centre.contenu
        self.panneau_centre = panneau_centre

        barre_grille = tk.Frame(centre, bg=ui.CARTE)
        barre_grille.pack(fill=tk.X, padx=px(10), pady=(px(9), px(9)))
        tk.Label(barre_grille, text="Cliquez sur une case pour ajouter ou retirer un obstacle.",
                 bg=ui.CARTE, fg=ui.TEXTE_COULEUR, font=ui.police(12, gras=True),
                 bd=0, padx=0, pady=0, anchor="w").pack(side=tk.LEFT)

        ensemble_grille = tk.Frame(centre, bg=ui.CARTE)
        ensemble_grille.pack()

        self.interface = Interface(ensemble_grille, self.grille, self.depart, self.arrivee,
                                   self.taille_case)
        self.interface.obstacles_mobiles = self.mobiles
        self.interface.sur_clic = self.clic_sur_case

        statut_canvas = tk.Canvas(centre, height=px(34), width=px(100),
                                  bg=ui.CARTE, highlightthickness=0)
        statut_canvas.pack(fill=tk.X, padx=px(10), pady=(px(12), px(9)))
        self.etiquette_info = statut_canvas
        statut_canvas.bind("<Configure>", lambda e: self.dessiner_message())

        # Carte Mesures
        self.carte_mesures = self.creer_carte(colonne, "MESURES", hauteur=130)
        grille_mesures = tk.Frame(self.carte_mesures, bg=ui.CARTE)
        grille_mesures.pack(anchor="w", padx=px(9))
        self.valeurs = {}
        self.blocs_mesures = {}
        legendes = [("pas", ("Pas",), 53), ("explorees", ("Cases", "explorées"), 62),
                    ("temps", ("Temps", "(s)"), 53)]
        for i, (cle, lignes, largeur) in enumerate(legendes):
            bloc = tk.Canvas(grille_mesures, width=px(largeur), height=px(76),
                             bg=ui.CARTE, highlightthickness=0)
            bloc.pack(side=tk.LEFT, padx=(0 if i == 0 else px(4), 0))
            ui.dessiner_arrondi(bloc, 0, 0, px(largeur), px(76), px(8), "#f6f5fd")
            for n, ligne in enumerate(lignes):
                bloc.create_text(px(largeur) // 2, px(42 + 17 * n), text=ligne,
                                 fill=ui.TEXTE_COULEUR, font=ui.police(10, gras=True))
            variable = tk.StringVar(value="–")
            variable.trace_add("write", lambda *_, c=cle: self.dessiner_valeur(c))
            self.valeurs[cle] = variable
            self.blocs_mesures[cle] = bloc
            self.dessiner_valeur(cle)

        # Carte Légende
        self.carte_legende = self.creer_carte(colonne, "LÉGENDE", hauteur=172)
        self.lignes_legende = {}
        elements = [("robot", "Robot", ui.ROBOT_COULEUR),
                    ("arrivee", "Destination", ui.ARRIVEE_COULEUR),
                    ("fixe", "Obstacle fixe", ui.OBSTACLE_COULEUR),
                    ("chemin", "Chemin prévu", ui.CHEMIN_COULEUR),
                    ("mobile", "Obstacle mobile", ui.OBSTACLE_MOBILE)]
        cote = px(14)
        for cle, texte, couleur in elements:
            ligne = tk.Canvas(self.carte_legende, height=px(24.5), bg=ui.CARTE, highlightthickness=0)
            milieu = px(24.5) // 2
            x_texte = px(23)
            if cle in ("robot", "arrivee"):
                ui.dessiner_pastille(ligne, cote // 2, milieu, cote, couleur)
            elif cle == "chemin":
                ui.dessiner_arrondi(ligne, 0, milieu - px(2), px(19), milieu - px(2) + px(5),
                                    px(2), couleur)
                x_texte = px(28)
            else:
                haut = milieu - cote // 2
                ui.dessiner_arrondi(ligne, 0, haut, cote, haut + cote, px(4), couleur)
            ligne.create_text(x_texte, milieu, text=texte, anchor="w",
                              fill=ui.TEXTE_FONCE, font=ui.police(12, gras=True))
            ligne.pack(fill=tk.X, padx=px(9))
            self.lignes_legende[cle] = ligne

        # Carte Algorithme (affichée uniquement au niveau 3)
        self.carte_algo = self.creer_carte(colonne, "ALGORITHME", hauteur=126)
        self.radios_algo = {}
        for valeur, libelle, _ in ALGORITHMES:
            ligne = tk.Frame(self.carte_algo, bg=ui.CARTE)
            ligne.pack(fill=tk.X, padx=px(8), pady=px(1))
            rb = tk.Radiobutton(
                ligne, text=libelle, variable=self.choix_algo, value=valeur,
                command=self._sur_changement_algo, bg=ui.CARTE, fg=ui.TEXTE_FONCE,
                activebackground=ui.CARTE, activeforeground=ui.TEXTE_FONCE,
                selectcolor="#ede9fd", indicatoron=True, bd=0, highlightthickness=0,
                font=ui.police(10, gras=True), anchor="w", cursor="hand2",
            )
            rb.pack(fill=tk.X)
            self.radios_algo[valeur] = rb
        self.cartes = [self.carte_mesures, self.carte_legende, self.carte_algo]

    def changer_niveau(self, numero):
        """Bascule vers le niveau demandé et réinitialise l'état courant."""
        self.arreter_animation()
        self.simulation = None
        self.retirer_tous_les_mobiles()
        self.niveau = numero
        self.reinitialiser_mesures()
        self.interface.rafraichir(self.depart, [])

        titre, sous_titre, indication = NIVEAUX[numero]
        self.etiquette_niveau.ecrire(f"NIVEAU {numero}")
        self.etiquette_titre.config(text=titre)
        self.etiquette_sous_titre.config(text=sous_titre)
        self.afficher_message(indication)

        for n, bouton in self.boutons_niveaux.items():
            if n == numero:
                bouton.config(bg=ui.ONGLET_ACTIF, fg=ui.BOUTON_TEXTE,
                              activebackground=ui.ONGLET_ACTIF)
            else:
                bouton.config(bg=ui.CARTE, fg=ui.TEXTE_FONCE,
                              activebackground=ui.SELECTION)

        for bouton in self.boutons.values():
            bouton.pack_forget()
        visibles = ["calculer", "demarrer", "effacer"] if numero == 1 else [
            "calculer", "effacer", "demarrer", "reinit"]
        for cle in visibles:
            self.boutons[cle].pack(fill=tk.X, pady=ui.px(4))
        if hasattr(self, "panneau_rail"):
            self.fenetre.after_idle(lambda: self.panneau_rail.ajuster_a_contenu())

        for carte in self.cartes:
            getattr(carte, "_enveloppe", carte).pack_forget()
        affichees = [self.carte_mesures, self.carte_legende]
        if numero == 3:
            affichees.append(self.carte_algo)
        for carte in affichees:
            getattr(carte, "_enveloppe", carte).pack(fill=tk.X, pady=(0, ui.px(12)))
        self.ajuster_fenetre()

    def choisir_echelle(self):
        """Calcule la taille de case adaptée à l'écran."""
        plus_grand_cote = max(NB_LIGNES, NB_COLONNES)
        zoom = max(1, self.fenetre.winfo_fpixels("1i") / 96)
        hauteur = self.fenetre.winfo_screenheight() - 70 * zoom
        largeur = self.fenetre.winfo_screenwidth() - 10
        echelle = min(hauteur / 784, largeur / 1024, 1.35 * zoom)
        self.taille_case = TAILLE_CASE_FORCEE or max(4, int(540 * echelle / plus_grand_cote))
        ui.ECHELLE = self.taille_case * plus_grand_cote / 540

    def _sur_changement_algo(self):
        """Recalcule l'aperçu au niveau 3 quand on change d'algorithme."""
        if self.niveau == 3 and self.simulation is None:
            self.calculer_chemin()

    def ajuster_fenetre(self):
        """Ajuste la hauteur de la fenêtre au contenu visible."""
        self.panneau_centre.ajuster_a_contenu()
        for carte in self.cartes:
            env = getattr(carte, "_enveloppe", None)
            if env is not None and env.frame.winfo_manager():
                env.ajuster_a_contenu()
        self.fenetre.update_idletasks()
        hauteur_cible = max(
            self.panneau_centre.frame.winfo_reqheight() + ui.px(138),
            self.carte_mesures.master.winfo_reqheight() + ui.px(138),
        )
        self.fenetre.geometry(f"{ui.px(1024)}x{hauteur_cible}")
        self.fenetre.update_idletasks()

    def afficher_message(self, texte):
        """Met à jour la barre de statut et affiche le message dans la console."""
        self._dernier_message = texte
        self.dessiner_message()
        print(texte)

    def dessiner_message(self):
        """Dessine le bandeau de statut (violet normal, orangé si blocage)."""
        texte = getattr(self, "_dernier_message", "")
        alerte = ("Aucun chemin" in texte or "Bloqué" in texte)
        fond, couleur = ("#fdf0ea", "#b4421a") if alerte else ("#ede9fd", "#35285f")
        point = couleur if alerte else ui.ONGLET_ACTIF
        canvas = self.etiquette_info
        canvas.delete("all")
        largeur = max(20, canvas.winfo_width())
        hauteur = ui.px(34)
        ui.dessiner_arrondi(canvas, 0, 0, largeur, hauteur, ui.px(8), fond)
        ui.dessiner_pastille(canvas, ui.px(14), hauteur // 2, ui.px(6), point)
        place = largeur - ui.px(34)
        taille = 11
        while taille > 9 and tkfont.Font(font=ui.police(taille, gras=True)).measure(texte) > place:
            taille -= 1
        canvas.create_text(ui.px(25), hauteur // 2, text=texte, fill=couleur,
                           font=ui.police(taille, gras=True), anchor="w", width=max(1, place))

    def dessiner_valeur(self, cle):
        """Écrit la valeur d'une tuile de mesure en réduisant la police si besoin."""
        bloc = self.blocs_mesures[cle]
        texte = self.valeurs[cle].get()
        largeur = int(bloc["width"])
        taille = 18
        while taille > 8 and tkfont.Font(font=ui.police_titre(taille)).measure(texte) > largeur - ui.px(6):
            taille -= 1
        bloc.delete("valeur")
        bloc.create_text(largeur // 2, ui.px(21), text=texte, fill=ui.TEXTE_FONCE,
                         font=ui.police_titre(taille), tags="valeur")

    def nom_algorithme(self):
        """Retourne l'algorithme actif selon le niveau."""
        if self.niveau < 3:
            return "glouton"
        return self.choix_algo.get()

    def executer(self, nom):
        """Enrobe l'algorithme choisi pour tracer temps CPU et cases explorées."""
        def algorithme(grille, depart, arrivee):
            debut = time.perf_counter()
            if nom == "glouton":
                chemin, nb_explorees = trouver_chemin(grille, depart, arrivee)
                self.dernier_optimal = True
            elif nom == "auto":
                chemin, nb_explorees, optimal, methode, raison = chercher_automatique(
                    grille, depart, arrivee, self.budget.get() / 1000)
                self.dernier_optimal = optimal
                self.derniere_decision = f"{methode} ({raison})"
            else:
                chemin, nb_explorees, optimal = chercher_plus_court(
                    grille, depart, arrivee, self.budget.get() / 1000,
                    deux_cotes=(nom == "deux_cotes"))
                self.dernier_optimal = optimal
            self.dernier_temps_ms = (time.perf_counter() - debut) * 1000
            self.cumul_explorees += nb_explorees
            self.cumul_calcul_ms = getattr(self, "cumul_calcul_ms", 0.0) + self.dernier_temps_ms
            return chemin, nb_explorees
        return algorithme

    def reinitialiser_mesures(self):
        """Remet compteurs, chronomètre et tuiles à zéro."""
        self.pas = 0
        self.cumul_explorees = 0
        self.dernier_temps_ms = 0.0
        self.cumul_calcul_ms = 0.0
        self.dernier_optimal = True
        self.temps_ecoule = 0.0
        self.debut_segment = None
        for variable in self.valeurs.values():
            variable.set("–")

    def maj_mesures(self, pas, recalculs=None, avec_temps=False):
        """Met à jour Pas et Cases explorées (le chronomètre gère Temps)."""
        self.valeurs["pas"].set(str(pas))
        self.valeurs["explorees"].set(str(self.cumul_explorees))

    def maj_etat_boutons(self):
        """Met à jour le libellé Pause/Reprendre/Démarrer."""
        en_cours = self.simulation is not None and self.simulation.etat == EN_MARCHE
        if en_cours:
            texte = "Pause" if self.en_animation else "Reprendre"
            self.boutons["demarrer"].config(text=texte, state=tk.NORMAL)
        else:
            self.boutons["demarrer"].config(text="Démarrer", state=tk.NORMAL)

    def calculer_chemin(self):
        """Calcule et affiche un chemin statique depuis le départ."""
        self.arreter_animation()
        self.simulation = None
        self.reinitialiser_mesures()
        algorithme = self.executer(self.nom_algorithme())
        chemin, _ = algorithme(self.grille, self.depart, self.arrivee)
        self.interface.rafraichir(self.depart, chemin)
        recalculs = 0 if self.niveau > 1 else None
        if len(chemin) == 0:
            self.maj_mesures("–", recalculs)
            self.afficher_message("Aucun chemin possible.")
        else:
            self.maj_mesures(len(chemin) - 1, recalculs)
            texte = f"Chemin trouvé : {len(chemin) - 1} pas, calculé en {self.dernier_temps_ms:.2f} ms."
            if self.niveau == 3 and not self.dernier_optimal:
                texte += " Budget dépassé : chemin de secours, pas forcément le plus court."
            if self.niveau == 3 and self.nom_algorithme() == "auto":
                texte += f" Méthode choisie : {self.derniere_decision}."
            self.afficher_message(texte)
        self.maj_etat_boutons()

    def effacer_chemin(self):
        """Efface le chemin affiché et réinitialise les mesures."""
        self.arreter_animation()
        self.simulation = None
        self.reinitialiser_mesures()
        self.interface.rafraichir(self.depart, [])
        self.afficher_message("Chemin effacé.")
        self.maj_etat_boutons()

    def demarrer_simulation(self):
        """Démarre la simulation pas à pas (ou bascule pause/reprise si active)."""
        if self.simulation is not None and self.simulation.etat == EN_MARCHE:
            self.pause_ou_reprise()
            return
        self.arreter_animation()
        self.reinitialiser_mesures()
        nom = self.nom_algorithme()
        recalcul_optimal = (self.niveau == 3 and nom != "glouton")
        self.simulation = Simulation(self.grille, self.depart, self.arrivee,
                                     self.executer(nom), recalcul_optimal)
        if nom == "auto":
            self.afficher_message(f"Méthode choisie : {self.derniere_decision}.")
        else:
            self.afficher_message("Le robot avance vers la destination.")
        self.en_animation = True
        self.reprendre_chrono()
        self.tick_chrono()
        self.interface.rafraichir(self.depart, [self.simulation.position] + self.simulation.chemin_restant)
        self.faire_un_pas()

    def delai(self):
        """Retourne le délai d'animation en ms selon la vitesse choisie."""
        return VITESSES[self.vitesse.get()][1]

    def faire_un_pas(self):
        """Exécute un pas d'animation, met à jour l'IHM et planifie le suivant."""
        if not self.en_animation or self.simulation is None:
            return
        if self.mobiles_actifs and self.niveau >= 2:
            self.faire_bouger_obstacles()
        avant = self.simulation.position
        etat = self.simulation.avancer_un_pas()
        if self.simulation.position != avant:
            self.pas += 1
        chemin_affiche = [self.simulation.position] + self.simulation.chemin_restant
        self.interface.rafraichir(self.simulation.position, chemin_affiche)
        total = self.pas + len(self.simulation.chemin_restant)
        self.maj_mesures(f"{self.pas}/{total}", self.simulation.nb_recalculs)

        if etat == EN_MARCHE:
            self.tache = self.fenetre.after(self.delai(), self.faire_un_pas)
        else:
            self.en_animation = False
            self.tache = None
            self.arreter_chrono()
            self.afficher_temps()
            if self.tache_chrono is not None:
                self.fenetre.after_cancel(self.tache_chrono)
                self.tache_chrono = None
            if etat == ARRIVE:
                message = f"Arrivé en {self.pas} pas et {self.temps_total():.1f} s"
                if self.niveau >= 2:
                    message += (f", {self.simulation.nb_recalculs} recalcul(s), "
                                f"calcul total {self.cumul_calcul_ms:.2f} ms")
                self.afficher_message(message + ".")
            elif etat == BLOQUE:
                self.afficher_message("Bloqué : aucun chemin possible vers la destination.")
        self.maj_etat_boutons()

    def pause_ou_reprise(self):
        """Bascule entre pause et reprise tout en gérant le chronomètre."""
        if self.simulation is None or self.simulation.etat != EN_MARCHE:
            return
        if self.en_animation:
            self.arreter_animation()
            self.afficher_message("En pause. Cliquez sur Reprendre pour continuer.")
        else:
            self.en_animation = True
            self.afficher_message("Le robot reprend sa route.")
            self.reprendre_chrono()
            self.tick_chrono()
            self.maj_etat_boutons()
            self.faire_un_pas()
            return
        self.maj_etat_boutons()

    def arreter_animation(self):
        """Coupe la boucle d'animation, fige le chrono et annule les timers after()."""
        self.en_animation = False
        self.arreter_chrono()
        if self.tache is not None:
            self.fenetre.after_cancel(self.tache)
            self.tache = None
        if self.tache_chrono is not None:
            self.fenetre.after_cancel(self.tache_chrono)
            self.tache_chrono = None

    def reinitialiser(self):
        """Remet le robot au départ, retire les obstacles mobiles et efface les mesures."""
        self.arreter_animation()
        self.simulation = None
        self.retirer_tous_les_mobiles()
        self.reinitialiser_mesures()
        self.interface.rafraichir(self.depart, [])
        self.afficher_message("Robot remis au départ, obstacles mobiles retirés.")
        self.maj_etat_boutons()

    # Chronomètre segmenté (exclut les temps de pause)
    def reprendre_chrono(self):
        """Démarre un nouveau segment de mesure."""
        self.debut_segment = time.perf_counter()

    def arreter_chrono(self):
        """Cumule le segment courant dans temps_ecoule."""
        if self.debut_segment is not None:
            self.temps_ecoule += time.perf_counter() - self.debut_segment
            self.debut_segment = None

    def temps_total(self):
        """Retourne le temps total écoulé en secondes (segment actif inclus)."""
        total = self.temps_ecoule
        if self.debut_segment is not None:
            total += time.perf_counter() - self.debut_segment
        return total

    def afficher_temps(self):
        """Met à jour la tuile Temps (en secondes)."""
        self.valeurs["temps"].set(f"{self.temps_total():.1f}")

    def tick_chrono(self):
        """Rafraîchit l'affichage du chronomètre toutes les 100 ms en course."""
        self.afficher_temps()
        if self.en_animation:
            self.tache_chrono = self.fenetre.after(100, self.tick_chrono)
        else:
            self.tache_chrono = None

    def changer_theme(self, nom):
        """Applique un thème puis reconstruit la fenêtre au niveau courant."""
        ui.appliquer_theme(nom)
        self.arreter_animation()
        self.simulation = None
        for widget in self.fenetre.winfo_children():
            widget.destroy()
        self.fenetre.configure(bg=ui.FOND_FENETRE)
        self.construire_fenetre()
        self.changer_niveau(self.niveau)
        self.ajuster_fenetre()

    def retirer_tous_les_mobiles(self):
        """Supprime tous les obstacles mobiles de la grille et de l'ensemble."""
        for case in list(self.mobiles):
            retirer_obstacle(self.grille, case)
        self.mobiles.clear()

    def clic_sur_case(self, case):
        """Ajoute ou retire un obstacle mobile au clic (niveaux 2 et 3)."""
        if self.niveau < 2:
            return
        position = self.simulation.position if self.simulation else self.depart
        if case in (self.depart, self.arrivee, position):
            return
        ligne, colonne = case
        if self.grille[ligne][colonne] == LIBRE:
            ajouter_obstacle(self.grille, case)
            self.mobiles.add(case)
        elif case in self.mobiles:
            retirer_obstacle(self.grille, case)
            self.mobiles.discard(case)
        self.interface.rafraichir()

    def faire_bouger_obstacles(self):
        """Fait apparaître un obstacle non bloquant devant le robot et en retire un ancien."""
        chemin_devant = self.simulation.chemin_restant
        if random.random() < 0.2 and len(chemin_devant) > 3:
            case = random.choice(chemin_devant[2:-1])
            if case not in (self.depart, self.arrivee, self.simulation.position):
                ajouter_obstacle(self.grille, case)
                chemin, _ = trouver_chemin(self.grille, self.simulation.position, self.arrivee)
                if len(chemin) == 0:
                    retirer_obstacle(self.grille, case)
                else:
                    self.mobiles.add(case)
        if random.random() < 0.3 and len(self.mobiles) > 0:
            case = random.choice(list(self.mobiles))
            retirer_obstacle(self.grille, case)
            self.mobiles.discard(case)

    def demarrer_application(self):
        """Lance la boucle principale Tkinter."""
        self.fenetre.mainloop()