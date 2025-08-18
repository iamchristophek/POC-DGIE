# Générateur de données fictives pour POC DGIE
# Ce script crée des fichiers Excel avec des données réalistes

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from faker import Faker
import os

# Initialisation
fake = Faker('fr_FR')
np.random.seed(42)  # Pour reproductibilité

# Créer le dossier de données
os.makedirs('data_poc', exist_ok=True)

# Configuration
NOMBRE_PROJETS = 150
NOMBRE_PARTENAIRES = 30
NOMBRE_BENEFICIAIRES = 2000

# Listes de référence
DIRECTIONS = [
    'Direction des Études et Statistiques',
    'Direction de la Promotion Économique', 
    'Direction de la Formation et Insertion',
    'Direction du Digital et Innovation',
    'Direction des Affaires Sociales',
    'Direction Administrative et Financière'
]

TYPES_PROJETS = [
    'Formation professionnelle',
    'Transfert de compétences',
    'Investissement diaspora',
    'Innovation digitale',
    'Appui institutionnel',
    'Cartographie diaspora',
    'Événement networking',
    'Programme de retour'
]

STATUTS = ['PLANIFIE', 'EN_COURS', 'TERMINE', 'SUSPENDU', 'ANNULE']
PRIORITES = ['HAUTE', 'MOYENNE', 'FAIBLE']

PAYS_DIASPORA = [
    ('France', 0.4),
    ('États-Unis', 0.15),
    ('Canada', 0.1),
    ('Belgique', 0.08),
    ('Allemagne', 0.07),
    ('Royaume-Uni', 0.05),
    ('Italie', 0.05),
    ('Suisse', 0.03),
    ('Pays-Bas', 0.03),
    ('Autres', 0.04)
]

PARTENAIRES_TYPES = {
    'PTF': ['Banque Mondiale', 'BAD', 'Union Européenne', 'AFD', 'GIZ', 'USAID', 'OIM', 'PNUD'],
    'ONG': ['Fondation Magic System', 'ADECI', 'REPACI', 'Diaspora Ivoirienne France', 'AIED'],
    'PRIVE': ['Orange CI', 'MTN CI', 'Société Générale CI', 'BICICI', 'NSIA', 'Bloomfield'],
    'PUBLIC': ['Ministère du Plan', 'Ministère des Affaires Étrangères', 'CEPICI', 'ANSUT', 'ARTCI'],
    'MULTILATERAL': ['CEDEAO', 'UEMOA', 'Francophonie', 'Union Africaine']
}

# 1. Génération des Projets
print("Génération des projets...")

projets_data = []
for i in range(NOMBRE_PROJETS):
    # Dates du projet
    date_debut = fake.date_between(start_date='-2y', end_date='+6m')
    duree_mois = random.randint(3, 36)
    date_fin_prevue = date_debut + timedelta(days=duree_mois * 30)
    
    # Statut basé sur les dates
    if date_debut > datetime.now().date():
        statut = 'PLANIFIE'
    elif date_fin_prevue < datetime.now().date() - timedelta(days=60):
        statut = random.choice(['TERMINE', 'TERMINE', 'TERMINE', 'SUSPENDU'])
    else:
        statut = random.choice(['EN_COURS', 'EN_COURS', 'EN_COURS', 'SUSPENDU'])
    
    # Budget
    budget_base = random.choice([50000, 100000, 200000, 500000, 1000000, 2000000])
    budget_total = budget_base * random.uniform(0.8, 1.5)
    
    # Taux d'avancement
    if statut == 'TERMINE':
        taux_avancement = random.uniform(85, 100)
        taux_execution = random.uniform(75, 98)
    elif statut == 'EN_COURS':
        months_elapsed = (datetime.now().date() - date_debut).days / 30
        progress_ratio = min(months_elapsed / duree_mois, 1)
        taux_avancement = random.uniform(progress_ratio * 60, progress_ratio * 100)
        taux_execution = taux_avancement * random.uniform(0.7, 0.95)
    else:
        taux_avancement = 0
        taux_execution = 0
    
    projet = {
        'CODE_PROJET': f"{random.choice(['ENG', 'CART', 'FORM', 'INV', 'DIG'])}-{date_debut.year}-{i+1:03d}",
        'TITRE': f"{random.choice(TYPES_PROJETS)} - {fake.city()}",
        'DESCRIPTION': fake.paragraph(nb_sentences=3),
        'DIRECTION': random.choice(DIRECTIONS),
        'CHEF_PROJET_NOM': fake.name(),
        'CHEF_PROJET_EMAIL': fake.email(),
        'CHEF_PROJET_TELEPHONE': f"+225 {fake.numerify('## ## ## ##')}",
        'DATE_DEBUT': date_debut,
        'DATE_FIN_PREVUE': date_fin_prevue,
        'DATE_FIN_REELLE': date_fin_prevue + timedelta(days=random.randint(-30, 60)) if statut == 'TERMINE' else None,
        'STATUT': statut,
        'PRIORITE': random.choice(PRIORITES),
        'BUDGET_TOTAL_XOF': int(budget_total),
        'BUDGET_TOTAL_EUR': int(budget_total / 656),  # Taux de change approximatif
        'TAUX_EXECUTION_BUDGET': round(taux_execution, 2),
        'TAUX_AVANCEMENT_GLOBAL': round(taux_avancement, 2),
        'NOMBRE_BENEFICIAIRES_CIBLE': random.choice([50, 100, 200, 500, 1000, 2000]),
        'ZONE_PRINCIPALE': np.random.choice([p[0] for p in PAYS_DIASPORA], p=[p[1] for p in PAYS_DIASPORA])
    }
    projets_data.append(projet)

df_projets = pd.DataFrame(projets_data)
df_projets.to_excel('data_poc/01_projets_dgie.xlsx', index=False)
print(f"✓ {len(df_projets)} projets générés")

# 2. Génération des Partenaires
print("\nGénération des partenaires...")

partenaires_data = []
for type_part, liste_noms in PARTENAIRES_TYPES.items():
    for nom in liste_noms:
        partenaire = {
            'CODE_PARTENAIRE': f"{type_part[:3]}-{len(partenaires_data)+1:03d}",
            'NOM': nom,
            'TYPE': type_part,
            'PAYS': 'Côte d\'Ivoire' if type_part == 'PUBLIC' else random.choice(['France', 'USA', 'Belgique', 'Côte d\'Ivoire']),
            'CONTACT_NOM': fake.name(),
            'CONTACT_EMAIL': fake.company_email(),
            'CONTACT_TELEPHONE': fake.phone_number(),
            'WEBSITE': f"www.{nom.lower().replace(' ', '-')}.org",
            'DATE_PARTENARIAT': fake.date_between(start_date='-3y', end_date='today'),
            'STATUT_PARTENAIRE': random.choice(['ACTIF', 'ACTIF', 'ACTIF', 'INACTIF'])
        }
        partenaires_data.append(partenaire)

df_partenaires = pd.DataFrame(partenaires_data)
df_partenaires.to_excel('data_poc/02_partenaires.xlsx', index=False)
print(f"✓ {len(df_partenaires)} partenaires générés")

# 3. Génération des liens Projets-Partenaires
print("\nGénération des partenariats projets...")

projets_partenaires_data = []
for _, projet in df_projets.iterrows():
    # Chaque projet a entre 1 et 4 partenaires
    nb_partenaires = random.randint(1, 4)
    partenaires_projet = df_partenaires.sample(n=nb_partenaires)
    
    for _, partenaire in partenaires_projet.iterrows():
        montant_contribution = random.choice([0.1, 0.2, 0.3, 0.4, 0.5]) * projet['BUDGET_TOTAL_XOF']
        
        lien = {
            'CODE_PROJET': projet['CODE_PROJET'],
            'CODE_PARTENAIRE': partenaire['CODE_PARTENAIRE'],
            'NOM_PARTENAIRE': partenaire['NOM'],
            'TYPE_PARTENARIAT': random.choice(['FINANCIER', 'TECHNIQUE', 'MIXTE']),
            'MONTANT_CONTRIBUTION_XOF': int(montant_contribution),
            'MONTANT_CONTRIBUTION_EUR': int(montant_contribution / 656),
            'DATE_DEBUT_PARTENARIAT': projet['DATE_DEBUT'],
            'DATE_FIN_PARTENARIAT': projet['DATE_FIN_PREVUE']
        }
        projets_partenaires_data.append(lien)

df_projets_partenaires = pd.DataFrame(projets_partenaires_data)
df_projets_partenaires.to_excel('data_poc/03_projets_partenaires.xlsx', index=False)
print(f"✓ {len(df_projets_partenaires)} liens projets-partenaires générés")

# 4. Génération des Bénéficiaires
print("\nGénération des bénéficiaires...")

beneficiaires_data = []
types_beneficiaires = ['INDIVIDU', 'ASSOCIATION', 'ENTREPRISE']
secteurs = ['Tech', 'Commerce', 'Agriculture', 'Santé', 'Éducation', 'Services', 'Industrie', 'Artisanat']

for i in range(NOMBRE_BENEFICIAIRES):
    type_benef = random.choice(types_beneficiaires)
    pays = np.random.choice([p[0] for p in PAYS_DIASPORA], p=[p[1] for p in PAYS_DIASPORA])
    
    if type_benef == 'INDIVIDU':
        nom = fake.last_name()
        prenom = fake.first_name()
        organisation = None
    else:
        nom = fake.company()
        prenom = None
        organisation = nom
    
    # Assigner à un projet
    projet_associe = df_projets.sample(n=1).iloc[0]
    
    beneficiaire = {
        'CODE_BENEFICIAIRE': f"BEN-{i+1:05d}",
        'CODE_PROJET': projet_associe['CODE_PROJET'],
        'TYPE_BENEFICIAIRE': type_benef,
        'NOM': nom,
        'PRENOM': prenom,
        'ORGANISATION': organisation,
        'EMAIL': fake.email(),
        'TELEPHONE': fake.phone_number(),
        'PAYS_RESIDENCE': pays,
        'VILLE_RESIDENCE': fake.city(),
        'SECTEUR_ACTIVITE': random.choice(secteurs),
        'DATE_INSCRIPTION': fake.date_between(
            start_date=projet_associe['DATE_DEBUT'], 
            end_date='today'
        ),
        'STATUT': random.choice(['ACTIF', 'ACTIF', 'ACTIF', 'COMPLETE', 'INACTIF'])
    }
    beneficiaires_data.append(beneficiaire)

df_beneficiaires = pd.DataFrame(beneficiaires_data)
df_beneficiaires.to_excel('data_poc/04_beneficiaires.xlsx', index=False)
print(f"✓ {len(df_beneficiaires)} bénéficiaires générés")

# 5. Génération des Indicateurs de Performance
print("\nGénération des indicateurs...")

indicateurs_base = [
    ('IND-001', 'Nombre de bénéficiaires formés', 'NOMBRE', 'QUANTITATIF'),
    ('IND-002', 'Taux de satisfaction des bénéficiaires', 'POURCENTAGE', 'QUALITATIF'),
    ('IND-003', 'Nombre d\'emplois créés', 'NOMBRE', 'QUANTITATIF'),
    ('IND-004', 'Montant des investissements mobilisés', 'XOF', 'QUANTITATIF'),
    ('IND-005', 'Nombre de partenariats établis', 'NOMBRE', 'QUANTITATIF'),
    ('IND-006', 'Taux de complétion des formations', 'POURCENTAGE', 'QUANTITATIF'),
    ('IND-007', 'Nombre de projets financés', 'NOMBRE', 'QUANTITATIF'),
    ('IND-008', 'Délai moyen de traitement des dossiers', 'JOURS', 'QUANTITATIF')
]

indicateurs_data = []
for code, nom, unite, type_ind in indicateurs_base:
    indicateur = {
        'CODE_INDICATEUR': code,
        'NOM': nom,
        'DESCRIPTION': f"Mesure {nom.lower()} pour évaluer l'impact du projet",
        'UNITE_MESURE': unite,
        'TYPE_INDICATEUR': type_ind,
        'FREQUENCE_MESURE': random.choice(['MENSUEL', 'TRIMESTRIEL', 'SEMESTRIEL'])
    }
    indicateurs_data.append(indicateur)

df_indicateurs = pd.DataFrame(indicateurs_data)
df_indicateurs.to_excel('data_poc/05_indicateurs.xlsx', index=False)
print(f"✓ {len(df_indicateurs)} indicateurs générés")

# 6. Génération des valeurs d'indicateurs par projet
print("\nGénération des valeurs d'indicateurs...")

projets_indicateurs_data = []
for _, projet in df_projets.iterrows():
    # Chaque projet a 3-5 indicateurs
    nb_indicateurs = random.randint(3, 5)
    indicateurs_projet = df_indicateurs.sample(n=nb_indicateurs)
    
    for _, indicateur in indicateurs_projet.iterrows():
        if indicateur['UNITE_MESURE'] == 'POURCENTAGE':
            valeur_cible = random.choice([70, 80, 85, 90, 95])
            valeur_actuelle = valeur_cible * projet['TAUX_AVANCEMENT_GLOBAL'] / 100 * random.uniform(0.8, 1.1)
            valeur_actuelle = min(valeur_actuelle, 100)
        elif indicateur['UNITE_MESURE'] == 'NOMBRE':
            valeur_cible = random.choice([20, 50, 100, 200, 500])
            valeur_actuelle = valeur_cible * projet['TAUX_AVANCEMENT_GLOBAL'] / 100 * random.uniform(0.7, 1.2)
        elif indicateur['UNITE_MESURE'] == 'XOF':
            valeur_cible = random.choice([10000000, 50000000, 100000000, 500000000])
            valeur_actuelle = valeur_cible * projet['TAUX_AVANCEMENT_GLOBAL'] / 100 * random.uniform(0.6, 1.0)
        else:
            valeur_cible = random.choice([15, 30, 45, 60])
            valeur_actuelle = valeur_cible * random.uniform(0.8, 1.5)
        
        valeur_ind = {
            'CODE_PROJET': projet['CODE_PROJET'],
            'CODE_INDICATEUR': indicateur['CODE_INDICATEUR'],
            'NOM_INDICATEUR': indicateur['NOM'],
            'VALEUR_CIBLE': round(valeur_cible, 2),
            'VALEUR_ACTUELLE': round(valeur_actuelle, 2),
            'TAUX_REALISATION': round((valeur_actuelle / valeur_cible * 100) if valeur_cible > 0 else 0, 2),
            'DATE_MESURE': fake.date_between(start_date='-3m', end_date='today'),
            'COMMENTAIRE': fake.sentence() if random.random() > 0.7 else None
        }
        projets_indicateurs_data.append(valeur_ind)

df_projets_indicateurs = pd.DataFrame(projets_indicateurs_data)
df_projets_indicateurs.to_excel('data_poc/06_projets_indicateurs.xlsx', index=False)
print(f"✓ {len(df_projets_indicateurs)} valeurs d'indicateurs générées")

# 7. Génération d'un historique des budgets (pour les tendances)
print("\nGénération de l'historique budgétaire...")

historique_budget_data = []
mois_historique = 12

for i in range(mois_historique):
    date_mois = datetime.now().date() - timedelta(days=i*30)
    
    # Simuler l'évolution du budget
    budget_alloue = 2000000000 + i * 50000000  # Croissance du budget
    budget_consomme = budget_alloue * random.uniform(0.65, 0.85)
    
    for direction in DIRECTIONS:
        budget_direction = budget_alloue * random.uniform(0.1, 0.25)
        
        historique = {
            'ANNEE': date_mois.year,
            'MOIS': date_mois.month,
            'DIRECTION': direction,
            'BUDGET_ALLOUE_XOF': int(budget_direction),
            'BUDGET_CONSOMME_XOF': int(budget_direction * random.uniform(0.6, 0.9)),
            'NOMBRE_PROJETS': random.randint(5, 20),
            'NOMBRE_BENEFICIAIRES': random.randint(50, 500)
        }
        historique_budget_data.append(historique)

df_historique = pd.DataFrame(historique_budget_data)
df_historique.to_excel('data_poc/07_historique_budget.xlsx', index=False)
print(f"✓ {len(df_historique)} entrées d'historique générées")

# Résumé
print("\n" + "="*50)
print("GÉNÉRATION TERMINÉE AVEC SUCCÈS!")
print("="*50)
print(f"\nFichiers créés dans le dossier 'data_poc/':")
print("1. 01_projets_dgie.xlsx - Projets principaux")
print("2. 02_partenaires.xlsx - Liste des partenaires")
print("3. 03_projets_partenaires.xlsx - Liens projets-partenaires")
print("4. 04_beneficiaires.xlsx - Bénéficiaires des projets")
print("5. 05_indicateurs.xlsx - Référentiel des indicateurs")
print("6. 06_projets_indicateurs.xlsx - Valeurs des indicateurs")
print("7. 07_historique_budget.xlsx - Historique budgétaire")
print("\nStatistiques:")
print(f"- {len(df_projets)} projets")
print(f"- {len(df_partenaires)} partenaires")
print(f"- {len(df_beneficiaires)} bénéficiaires")
print(f"- {len(df_projets[df_projets['STATUT'] == 'EN_COURS'])} projets en cours")
print(f"- Budget total: {df_projets['BUDGET_TOTAL_EUR'].sum():,.0f} EUR")