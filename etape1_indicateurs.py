import csv

CHEMIN_ABONNES = "donnees/abonnes.csv"
# On met les lignes dans sous forme de dictionnaire puis, on les met dans une liste
try:
    with open(CHEMIN_ABONNES, "r", encoding="utf-8", newline="") as f:
        lignes_abonnes = list(csv.DictReader(f))
except FileNotFoundError:
    print(f"Erreur : fichier introuvable ({CHEMIN_ABONNES}). Vérifiez le chemin.")
    lignes_abonnes = []

# 1) Volume: On calcule nombre de ligne d'abord avec cette fonction 
def compter_ligne(lignes):
    return len(lignes)

# 1) Volume: On compte les identifiants distincts
def compter_identifiantD(liste, colonne_id = "id_abonne"):
    identifiants = set()
    for ligne in liste:
        id_unique = (ligne[colonne_id] or "").strip()
        if id_unique:
            identifiants.add(id_unique)
    return len(identifiants)

# 1) Volume: On fait la soustraction du nombre de ligne et du nombre d'identifiant unique dans cette fonciton
def compter_doublons(nb_lignes, nb_id_unique):
    return nb_lignes - nb_id_unique

# Le compte final
nb_lignes = compter_ligne(lignes_abonnes)
nb_id_distincts = compter_identifiantD(lignes_abonnes)
nb_doublons = compter_doublons(nb_lignes, nb_id_distincts)
#  Resultat
print(f"Nombre de lignes: {nb_lignes:5} | Nombre d'identifiant distincts : {nb_id_distincts:5} | Nombre de doublons: {nb_doublons}")