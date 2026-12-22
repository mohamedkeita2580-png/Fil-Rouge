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

# 2) Résiliation: On compte le nombre de nombre d'abonnés distincts qui sont résiliés
def nb_resilies_distincts(liste, colonne_id="id_abonne", colonne_statut="statut"):
    ids_resilies = set()
    for ligne in liste:
        abonne_id = (ligne.get(colonne_id) or "").strip()
        statut = (ligne.get(colonne_statut) or "").strip().lower()
        if abonne_id and statut == "résilié":
            ids_resilies.add(abonne_id)
    return len(ids_resilies)

# 2) Résiliation: connaissant le nombre de d'abonnés distincts et le nombre d'abonnés distincts résiliés, on peut faire le calcul suivant:
def taux_resilies(nb_ids_resilies, nb_id_distincts):
    try:
        return (nb_ids_resilies / nb_id_distincts) * 100
    except ZeroDivisionError:
        print(f"Erreur: Division par zéro impossible. Le nombre d'abonnés distincts est égale à {nb_id_distincts}")
        return 0.0

# compte final:
nb_resilies = nb_resilies_distincts(lignes_abonnes)
nb_id_distincts = compter_identifiantD(lignes_abonnes)
taux = taux_resilies(nb_resilies, nb_id_distincts)
# Résultat
print(f"Résiliés distincts : {nb_resilies:5} / {nb_id_distincts:5} | Taux : {taux:.2f}%")

# 3) Offres: 
CHEMIN_OFFRES = "donnees/offres.csv"

try:
    with open(CHEMIN_OFFRES, "r", encoding="utf-8", newline="") as f:
        lignes_offres = list(csv.DictReader(f))
except FileNotFoundError:
    print(f"Erreur : fichier introuvable ({CHEMIN_OFFRES}). Vérifiez le chemin.")
    lignes_offres = []

def indexer_offres(lignes, colonne_id="id_offre"):
    catalogue = {}
    for ligne in lignes:
        offre_id = (ligne.get(colonne_id) or "").strip()
        if offre_id:
            catalogue[offre_id] = ligne
    return catalogue

# 3) Offres:
def extraire_abonnes_distincts(liste, colonne_id="id_abonne", colonne_offre="id_offre", colonne_statut="statut"):
    abonnes = {}
    for ligne in liste:
        abonne_id = (ligne.get(colonne_id) or "").strip()
        if not abonne_id:
            continue
        offre_id = (ligne.get(colonne_offre) or "").strip()
        statut = (ligne.get(colonne_statut) or "").strip().lower()
        est_resilie = statut == "résilié"

        if abonne_id not in abonnes:
            abonnes[abonne_id] = {"id_offre": offre_id, "resilie": est_resilie}
        elif est_resilie:
            abonnes[abonne_id]["resilie"] = True
    return abonnes

# 3) Offres:
def stats_par_offre(abonnes_distincts, catalogue_offres, colonne_nom="nom_offre"):
    compteurs = {}
    for infos in abonnes_distincts.values():
        offre_id = infos["id_offre"] or "INCONNU"
        if offre_id not in compteurs:
            compteurs[offre_id] = {"total": 0, "resilies": 0}
        compteurs[offre_id]["total"] += 1
        if infos["resilie"]:
            compteurs[offre_id]["resilies"] += 1

    resultats = []
    for offre_id, compte in compteurs.items():
        ligne_offre = catalogue_offres.get(offre_id, {})
        nom = (ligne_offre.get(colonne_nom) or ligne_offre.get("nom") or offre_id).strip()
        taux = taux_resilies(compte["resilies"], compte["total"])
        resultats.append((offre_id, nom, compte["total"], compte["resilies"], taux))

    return sorted(resultats, key=lambda x: x[2], reverse=True)

# 3) Offres:
def taux_par_type_offre(abonnes_distincts, catalogue_offres, colonne_type="type_offre"):
    totaux = {"prépayé": 0, "forfait": 0}
    resilies = {"prépayé": 0, "forfait": 0}

    for infos in abonnes_distincts.values():
        ligne_offre = catalogue_offres.get(infos["id_offre"], {})
        type_offre = (ligne_offre.get(colonne_type) or ligne_offre.get("categorie") or "").strip().lower()
        if type_offre in totaux:
            totaux[type_offre] += 1
            if infos["resilie"]:
                resilies[type_offre] += 1

    return {
        categorie: taux_resilies(resilies[categorie], totaux[categorie])
        for categorie in totaux
    }

# test final:
catalogue_offres = indexer_offres(lignes_offres)
abonnes_distincts = extraire_abonnes_distincts(lignes_abonnes)

print("\n--- Répartition par offre ---")
for offre_id, nom, total, nb_res, taux_offre in stats_par_offre(abonnes_distincts, catalogue_offres):
    print(f"{offre_id} | {nom:25} | Abonnés: {total:4} | Résiliés: {nb_res:4} | Taux: {taux_offre:.2f}%")

taux_types = taux_par_type_offre(abonnes_distincts, catalogue_offres)
print(f"\nTaux résiliation prépayés : {taux_types['prépayé']:.2f}%")
print(f"Taux résiliation forfait  : {taux_types['forfait']:.2f}%")

# 4) Régions : 
def compter_regions_brutes(liste, colonne_region="region"):
    compteur = {}
    for ligne in liste:
        region = ligne.get(colonne_region)
        if region is None:
            region = ""
        compteur[region] = compteur.get(region, 0) + 1
    return compteur

# 4) Régions :
regions_brutes = compter_regions_brutes(lignes_abonnes)

print("\n--- Régions (libellés bruts) ---")
for libelle, nb in sorted(regions_brutes.items(), key=lambda x: x[1], reverse=True):
    print(f"{repr(libelle):25} : {nb:5}")

# 5) 
def analyser_ages(liste, colonne_age="age", age_min=10, age_max=100):
    manquants = 0
    aberrants = 0
    valides = []

    for ligne in liste:
        raw = (ligne.get(colonne_age) or "").strip()
        if not raw:
            manquants += 1
            continue

        try:
            age = int(float(raw))
        except ValueError:
            manquants += 1
            continue

        if age < age_min or age > age_max:
            aberrants += 1
        else:
            valides.append(age)

    moyenne = (sum(valides) / len(valides)) if valides else 0.0
    return {
        "manquants": manquants,
        "aberrants": aberrants,
        "nb_valides": len(valides),
        "moyenne": moyenne,
    }

# test final:
stats_age = analyser_ages(lignes_abonnes)

print("\n--- Âge ---")
print(
    f"Manquants : {stats_age['manquants']} | "
    f"Aberrants (<10 ou >100) : {stats_age['aberrants']} | "
    f"Valides : {stats_age['nb_valides']} | "
    f"Âge moyen : {stats_age['moyenne']:.2f} ans"
)

# 6) Revenu d'abonnement:
def extraire_prix_offres(lignes_offres, colonne_id="id_offre", colonne_nom="nom_offre", colonne_prix="prix_mensuel_gnf"):
    prix_par_offre = {}
    for ligne in lignes_offres:
        offre_id = (ligne.get(colonne_id) or "").strip()
        if not offre_id:
            continue

        nom = (ligne.get(colonne_nom) or "").strip().lower()
        if "pass" in nom:
            prix_par_offre[offre_id] = 0.0
            continue

        raw_prix = (ligne.get(colonne_prix) or "").strip().replace(" ", "").replace(",", ".")
        try:
            prix_par_offre[offre_id] = float(raw_prix)
        except ValueError:
            prix_par_offre[offre_id] = 0.0
    return prix_par_offre

#  6) Revenu d'abonnement:
def revenu_mensuel_moyen_actifs(lignes_abonnes, prix_par_offre, colonne_id="id_abonne", colonne_offre="id_offre", colonne_statut="statut"):
    # Déduplication : un abonné est considéré actif s'il n'est pas marqué "résilié" sur ses lignes
    statuts_abonnes = {}
    offres_abonnes = {}

    for ligne in lignes_abonnes:
        abonne_id = (ligne.get(colonne_id) or "").strip()
        if not abonne_id:
            continue
        offre_id = (ligne.get(colonne_offre) or "").strip()
        statut = (ligne.get(colonne_statut) or "").strip().lower()

        offres_abonnes[abonne_id] = offre_id
        if statut == "résilié":
            statuts_abonnes[abonne_id] = "résilié"
        elif abonne_id not in statuts_abonnes:
            statuts_abonnes[abonne_id] = statut

    prix_actifs = []
    offres_non_trouvees = set()

    for abonne_id, statut in statuts_abonnes.items():
        if statut == "actif":
            offre_id = offres_abonnes.get(abonne_id, "")
            if offre_id in prix_par_offre:
                prix_actifs.append(prix_par_offre[offre_id])
            else:
                offres_non_trouvees.add(offre_id)

    moyenne = (sum(prix_actifs) / len(prix_actifs)) if prix_actifs else 0.0
    return {
        "nb_actifs": len(prix_actifs),
        "revenu_total": sum(prix_actifs),
        "prix_moyen": moyenne,
        "offres_non_trouvees": sorted(offres_non_trouvees),
    }

# test final:
prix_par_offre = extraire_prix_offres(lignes_offres)
stats_revenu = revenu_mensuel_moyen_actifs(lignes_abonnes, prix_par_offre)

print("\n--- Revenu d'abonnement (actifs) ---")
print(
    f"Actifs : {stats_revenu['nb_actifs']} | "
    f"Revenu mensuel cumulé : {stats_revenu['revenu_total']:.2f} | "
    f"Prix mensuel moyen : {stats_revenu['prix_moyen']:.2f}"
)
if stats_revenu["offres_non_trouvees"]:
    print("Offres absentes du catalogue :", stats_revenu["offres_non_trouvees"])