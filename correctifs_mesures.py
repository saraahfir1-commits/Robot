"""correctifs_mesures.py : corrige les mesures de application.py (à lancer une seule fois).

    python correctifs_mesures.py

Avant : la tuile « Temps » montrait tantôt le temps de calcul, tantôt le temps de marche,
et « Pas » tantôt la longueur du chemin, tantôt les pas déjà faits.
Après  : - Pas       = pas faits / pas du chemin (par exemple 14/122)
         - Cases     = cases explorées par les calculs
         - Temps (s) = temps de marche du robot (chronomètre), « – » avant le départ
         - le temps de CALCUL est écrit dans le message (en ms).
Une copie de sauvegarde est faite dans application.py.bak.
"""

import re
import shutil
import sys

FICHIER = sys.argv[1] if len(sys.argv) > 1 else "application.py"

texte = open(FICHIER, encoding="utf-8").read()
shutil.copy(FICHIER, FICHIER + ".bak")
resultats = []


def regex(description, motif, nouveau, drapeaux=re.MULTILINE | re.DOTALL):
    global texte
    nouveau_texte, nombre = re.subn(motif, lambda _: nouveau, texte, count=1, flags=drapeaux)
    if nombre:
        texte = nouveau_texte
    resultats.append((description, bool(nombre)))
    return bool(nombre)


def exact(description, ancien, nouveau):
    global texte
    ok = texte.count(ancien) == 1
    if ok:
        texte = texte.replace(ancien, nouveau)
    resultats.append((description, ok))
    return ok


NOUVELLE_MAJ_MESURES = '''    def maj_mesures(self, pas, recalculs=None, avec_temps=False):
        """Met à jour Pas et Cases explorées. Le temps de marche est géré par le chronomètre."""
        self.valeurs["pas"].set(str(pas))
        self.valeurs["explorees"].set(str(self.cumul_explorees))

'''

# 1) maj_mesures : on remplace la fonction (même si son retrait est faux), ou on l'insère
if not regex("fonction maj_mesures", r"^[ \t]*def maj_mesures\(.*?(?=^[ \t]*def maj_etat_boutons|\Z)",
             NOUVELLE_MAJ_MESURES):
    exact("insertion de maj_mesures", "    def maj_etat_boutons(self):",
          NOUVELLE_MAJ_MESURES + "    def maj_etat_boutons(self):")

# 2) pendant la marche : « pas faits / pas du chemin »
regex("pas faits / pas du chemin",
      r"self\.maj_mesures\(self\.pas, self\.simulation\.nb_recalculs[^\n]*\)",
      "total = self.pas + len(self.simulation.chemin_restant)\n"
      "        self.maj_mesures(f\"{self.pas}/{total}\", self.simulation.nb_recalculs)")

# 3) le chronomètre : en secondes
regex("chronomètre en secondes",
      r"def afficher_temps\(self\):\n[ \t]+self\.valeurs\[\"temps\"\]\.set\([^\n]*\)\n",
      "def afficher_temps(self):\n        self.valeurs[\"temps\"].set(f\"{self.temps_total():.1f}\")\n")
exact("légende de la tuile Temps", '("temps", ("Temps", "(ms)"), 53)', '("temps", ("Temps", "(s)"), 53)')

# 4) temps de calcul cumulé (affiché dans les messages)
exact("cumul du temps de calcul", "            self.cumul_explorees += nb_explorees\n",
      "            self.cumul_explorees += nb_explorees\n"
      "            self.cumul_calcul_ms = getattr(self, \"cumul_calcul_ms\", 0.0) + self.dernier_temps_ms\n")
exact("remise à zéro du cumul",
      "        self.dernier_temps_ms = 0.0\n        self.dernier_optimal = True\n        self.temps_ecoule = 0.0\n",
      "        self.dernier_temps_ms = 0.0\n        self.cumul_calcul_ms = 0.0\n"
      "        self.dernier_optimal = True\n        self.temps_ecoule = 0.0\n")

# 5) messages
exact("message après Calculer", 'texte = f"Chemin trouvé : {len(chemin) - 1} pas."',
      'texte = f"Chemin trouvé : {len(chemin) - 1} pas, calculé en {self.dernier_temps_ms:.2f} ms."')
exact("message à l'arrivée",
      '                    f"{self.simulation.nb_recalculs} recalcul(s).")',
      '                    f"{self.simulation.nb_recalculs} recalcul(s), "\n'
      '                    f"calcul total {self.cumul_calcul_ms:.2f} ms.")')
exact("message au départ du robot",
      '            self.afficher_message(f"Méthode choisie : {self.derniere_decision}.")\n        self.en_animation = True',
      '            self.afficher_message(f"Méthode choisie : {self.derniere_decision}.")\n'
      '        else:\n            self.afficher_message("Le robot avance vers la destination.")\n'
      '        self.en_animation = True')

open(FICHIER, "w", encoding="utf-8").write(texte)

for description, ok in resultats:
    print(("OK          " if ok else "NON TROUVÉ  ") + description)
manquants = [d for d, ok in resultats if not ok]
print()
if manquants:
    print("Certaines modifications n'ont pas pu être appliquées (voir ci-dessus).")
    print("Envoie-moi ce résultat. Ton fichier d'origine est dans", FICHIER + ".bak")
else:
    print("Tout est appliqué. Lance maintenant : python main.py")