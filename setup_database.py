
#file created: 2025-08-12 by Chrisophe K
# This script sets up a PostgreSQL database and creates a table for storing data.

import pandas as pd
from sqlalchemy import create_engine
import os
import psycopg2
from psycopg2 import sql
from datetime import datetime

# Database connection parameters

DB_CONFIG = { 
    'host': 'localhost',
    'port': '5432',
    'database': 'dgie-poc',
    'user': 'postgres',
    'password': 'Admin1'
}
print("=" *60)
print("Configuration de la base de donnée DGIE - POC ...")
print("=" *60)

def create_database():
    """Crée la base de données si elle n'existe pas"""
    try:
        # Connexion à PostgreSQL (base par défaut)
        conn = psycopg2.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            database='postgres',
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Vérifier si la base existe
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_CONFIG['database'],)
        )
        
        if not cursor.fetchone():
            cursor.execute(f"CREATE DATABASE {DB_CONFIG['database']}")
            print(f"✓ Base de données '{DB_CONFIG['database']}' créée avec succès")
        else:
            print(f"→ Base de données '{DB_CONFIG['database']}' existe déjà")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Erreur lors de la création de la base: {e}")
        return False
    
    return True

def create_tables():
    """  crée la structure de la table """

    # script SQL pour créer des tables
    sql_script = """
    -- Supprimer la table si elle existe déjà ( pour le POC)
    DROP TABLE IF EXISTS projets_indicateurs CASCADE;
    DROP TABLE IF EXISTS projets_partenaires CASCADE;
    DROP TABLE IF EXISTS beneficiaires CASCADE;
    DROP TABLE IF EXISTS indicateurs CASCADE;
    DROP TABLE IF EXISTS partenaires CASCADE;
    DROP TABLE IF EXISTS projets CASCADE;
    DROP TABLE IF EXISTS historique_budget CASCADE;

    -- Création de la table projets
      CREATE TABLE projets (
        id SERIAL PRIMARY KEY,
        code_projet VARCHAR(50) UNIQUE NOT NULL,
        titre VARCHAR(500) NOT NULL,
        description TEXT,
        direction VARCHAR(255),
        chef_projet_nom VARCHAR(255),
        chef_projet_email VARCHAR(255),
        chef_projet_telephone VARCHAR(50),
        date_debut DATE,
        date_fin_prevue DATE,
        date_fin_reelle DATE,
        statut VARCHAR(20),
        priorite VARCHAR(20),
        budget_total_xof BIGINT,
        budget_total_eur INTEGER,
        taux_execution_budget DECIMAL(5,2),
        taux_avancement_global DECIMAL(5,2),
        nombre_beneficiaires_cible INTEGER,
        zone_principale VARCHAR(100),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );


-- creation de la table partenaires
        CREATE TABLE partenaires (
        id SERIAL PRIMARY KEY,
        code_partenaire VARCHAR(50) UNIQUE NOT NULL,
        nom VARCHAR(255) NOT NULL,
        type VARCHAR(50),
        pays VARCHAR(100),
        contact_nom VARCHAR(255),
        contact_email VARCHAR(255),
        contact_telephone VARCHAR(50),
        website VARCHAR(255),
        date_partenariat DATE,
        statut_partenaire VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );


     -- Table de liaison projets-partenaires
    CREATE TABLE projets_partenaires (
        id SERIAL PRIMARY KEY,
        code_projet VARCHAR(50) REFERENCES projets(code_projet),
        code_partenaire VARCHAR(50) REFERENCES partenaires(code_partenaire),
        nom_partenaire VARCHAR(255),
        type_partenariat VARCHAR(20),
        montant_contribution_xof BIGINT,
        montant_contribution_eur INTEGER,
        date_debut_partenariat DATE,
        date_fin_partenariat DATE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Création de la table beneficiaires
        CREATE TABLE beneficiaires (
        id SERIAL PRIMARY KEY,
        code_beneficiaire VARCHAR(50) UNIQUE NOT NULL,
        code_projet VARCHAR(50) REFERENCES projets(code_projet),
        type_beneficiaire VARCHAR(20),
        nom VARCHAR(255),
        prenom VARCHAR(255),
        organisation VARCHAR(255),
        email VARCHAR(255),
        telephone VARCHAR(50),
        pays_residence VARCHAR(100),
        ville_residence VARCHAR(100),
        secteur_activite VARCHAR(100),
        date_inscription DATE,
        statut VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );    


    -- Table pour les indicateurs
    CREATE TABLE indicateurs (
        id SERIAL PRIMARY KEY,
        code_indicateur VARCHAR(50) UNIQUE NOT NULL,
        nom VARCHAR(255) NOT NULL,
        description TEXT,
        unite_mesure VARCHAR(50),
        type_indicateur VARCHAR(20),
        frequence_mesure VARCHAR(20),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

       -- Table des valeurs d'indicateurs
    CREATE TABLE projets_indicateurs (
        id SERIAL PRIMARY KEY,
        code_projet VARCHAR(50) REFERENCES projets(code_projet),
        code_indicateur VARCHAR(50) REFERENCES indicateurs(code_indicateur),
        nom_indicateur VARCHAR(255),
        valeur_cible DECIMAL(15,2),
        valeur_actuelle DECIMAL(15,2),
        taux_realisation DECIMAL(5,2),
        date_mesure DATE,
        commentaire TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    
    -- Table pour l'historique des budgets
    CREATE TABLE historique_budget (    
        id SERIAL PRIMARY KEY,
        annee INTEGER,
        mois INTEGER,
        direction VARCHAR(255),
        budget_alloue_xof BIGINT,
        budget_consomme_xof BIGINT,
        nombre_projets INTEGER,
        nombre_beneficiaires INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Index pour améliorer les performances des requêtes   
    CREATE INDEX idx_projets_statut ON projets(statut);
    CREATE INDEX idx_projets_direction ON projets(direction);
    CREATE INDEX idx_projets_dates ON projets(date_debut, date_fin_prevue);
    CREATE INDEX idx_beneficiaires_projet ON beneficiaires(code_projet);
    CREATE INDEX idx_projets_partenaires_projet ON projets_partenaires(code_projet);
    CREATE INDEX idx_indicateurs_type ON indicateurs(type_indicateur);
    CREATE INDEX idx_historique_budget_annee ON historique_budget(annee);
    CREATE INDEX idx_historique_budget_mois ON historique_budget(mois); 


    -- Vues pour Power BI
    CREATE OR REPLACE VIEW v_projets_actifs AS
    SELECT 
        p.*,
        COUNT(DISTINCT b.id) as nombre_beneficiaires_actuel,
        COUNT(DISTINCT pp.code_partenaire) as nombre_partenaires,
        COALESCE(SUM(pp.montant_contribution_xof), 0) as total_contributions_xof,
        CASE 
            WHEN p.date_fin_prevue < CURRENT_DATE AND p.statut = 'EN_COURS' 
            THEN 'En retard'
            ELSE 'Dans les temps'
        END as statut_delai
    FROM projets p
    LEFT JOIN beneficiaires b ON b.code_projet = p.code_projet
    LEFT JOIN projets_partenaires pp ON pp.code_projet = p.code_projet
    GROUP BY p.id, p.code_projet;
    
    CREATE OR REPLACE VIEW v_synthese_directions AS
    SELECT 
        direction,
        COUNT(*) as nombre_projets,
        COUNT(CASE WHEN statut = 'EN_COURS' THEN 1 END) as projets_en_cours,
        COUNT(CASE WHEN statut = 'TERMINE' THEN 1 END) as projets_termines,
        SUM(budget_total_eur) as budget_total_eur,
        AVG(taux_avancement_global) as taux_avancement_moyen,
        SUM(nombre_beneficiaires_cible) as beneficiaires_cibles_total
    FROM projets
    GROUP BY direction;
    
    CREATE OR REPLACE VIEW v_partenaires_actifs AS
    SELECT 
        p.*,
        COUNT(DISTINCT pp.code_projet) as nombre_projets_finances,
        SUM(pp.montant_contribution_eur) as contribution_totale_eur
    FROM partenaires p
    LEFT JOIN projets_partenaires pp ON p.code_partenaire = pp.code_partenaire
    WHERE p.statut_partenaire = 'ACTIF'
    GROUP BY p.id, p.code_partenaire;
    """
    
    try:
        # Connexion à la base DGIE
        conn = psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Exécution du script
        cursor.execute(sql_script)
        conn.commit()
        
        print("✓ Tables créées avec succès")
        print("✓ Index créés")
        print("✓ Vues pour Power BI créées")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des tables: {e}")
        return False
    
    return True


# 3 import des données test pour excel 

def import_excel_data():
    """ Importe les données depuis un fichier Excel """

    engine= create_engine(f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
        f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"

    )

    try:
        print("\nImport des données...")

        # 1. Import des projets
        print("→ Import des projets...", end="")
        df_projets = pd.read_excel('data_poc/01_projets_dgie.xlsx')
        df_projets.columns = df_projets.columns.str.lower()
        df_projets.to_sql('projets', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_projets)} projets importés")
        
        # 2. Import des partenaires
        print("→ Import des partenaires...", end="")
        df_partenaires = pd.read_excel('data_poc/02_partenaires.xlsx')
        df_partenaires.columns = df_partenaires.columns.str.lower()
        df_partenaires.to_sql('partenaires', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_partenaires)} partenaires importés")
        
        # 3. Import des liens projets-partenaires
        print("→ Import des partenariats...", end="")
        df_pp = pd.read_excel('data_poc/03_projets_partenaires.xlsx')
        df_pp.columns = df_pp.columns.str.lower()
        df_pp.to_sql('projets_partenaires', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_pp)} partenariats importés")
        
        # 4. Import des bénéficiaires
        print("→ Import des bénéficiaires...", end="")
        df_benef = pd.read_excel('data_poc/04_beneficiaires.xlsx')
        df_benef.columns = df_benef.columns.str.lower()
        df_benef.to_sql('beneficiaires', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_benef)} bénéficiaires importés")
        
        # 5. Import des indicateurs
        print("→ Import des indicateurs...", end="")
        df_ind = pd.read_excel('data_poc/05_indicateurs.xlsx')
        df_ind.columns = df_ind.columns.str.lower()
        df_ind.to_sql('indicateurs', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_ind)} indicateurs importés")
        
        # 6. Import des valeurs d'indicateurs
        print("→ Import des valeurs d'indicateurs...", end="")
        df_pi = pd.read_excel('data_poc/06_projets_indicateurs.xlsx')
        df_pi.columns = df_pi.columns.str.lower()
        df_pi.to_sql('projets_indicateurs', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_pi)} valeurs importées")
        
        # 7. Import de l'historique
        print("→ Import de l'historique budgétaire...", end="")
        df_hist = pd.read_excel('data_poc/07_historique_budget.xlsx')
        df_hist.columns = df_hist.columns.str.lower()
        df_hist.to_sql('historique_budget', engine, if_exists='append', index=False)
        print(f" ✓ {len(df_hist)} entrées importées")
        
        print("\n✓ Import terminé avec succès!")
        
    except Exception as e:
        print(f"\n❌ Erreur lors de l'import: {e}")
        return False
    
    return True

#4. verification des données importées

def verify_data():
    """ Vérifie les données importées dans la base de données """

    try: 
        conn= psycopg2.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("\nVérification des données importées...:")
        print("_" * 40)

        tables = [
            ('projets', 'Projets'),
            ('partenaires', 'Partenaires'),
            ('beneficiaires', 'Bénéficiaires'),
            ('projets_partenaires', 'Partenariats'),
            ('indicateurs', 'Indicateurs'),
            ('projets_indicateurs', 'Valeurs indicateurs'),
            ('historique_budget', 'Historique budget')


        ]

        for table, label in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"{label:.<30} {count:>5} enregistrements")
        
        # Quelques statistiques
        print("\nStatistiques clés:")
        print("-" * 40)
        
        # Projets par statut
        cursor.execute("""
            SELECT statut, COUNT(*) 
            FROM projets 
            GROUP BY statut 
            ORDER BY COUNT(*) DESC
        """)
        print("\nProjets par statut:")
        for statut, count in cursor.fetchall():
            print(f"  {statut:.<20} {count:>3}")
        
        # Budget total
        cursor.execute("SELECT SUM(budget_total_eur) FROM projets")
        budget_total = cursor.fetchone()[0]
        print(f"\nBudget total: {budget_total:,.0f} EUR")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Erreur lors de la vérification: {e}")

# 5. Création d'un script de requêtes pour Power BI
def create_powerbi_queries():
    """Crée un fichier avec les requêtes SQL pour Power BI"""
    
    queries = """-- REQUÊTES SQL POUR POWER BI
-- Copiez ces requêtes dans Power BI Desktop

-- 1. Vue principale des projets
SELECT * FROM v_projets_actifs;

-- 2. Synthèse par direction
SELECT * FROM v_synthese_directions;

-- 3. Partenaires actifs
SELECT * FROM v_partenaires_actifs;

-- 4. Évolution mensuelle du budget
SELECT 
    annee,
    mois,
    TO_DATE(annee || '-' || LPAD(mois::text, 2, '0') || '-01', 'YYYY-MM-DD') as date_mois,
    SUM(budget_alloue_xof) as budget_alloue_total,
    SUM(budget_consomme_xof) as budget_consomme_total,
    SUM(nombre_projets) as nombre_projets_total,
    ROUND(SUM(budget_consomme_xof)::numeric / SUM(budget_alloue_xof)::numeric * 100, 2) as taux_execution
FROM historique_budget
GROUP BY annee, mois
ORDER BY annee DESC, mois DESC;

-- 5. Top 10 projets par budget
SELECT 
    code_projet,
    titre,
    direction,
    statut,
    budget_total_eur,
    taux_avancement_global,
    nombre_beneficiaires_cible
FROM projets
ORDER BY budget_total_eur DESC
LIMIT 10;

-- 6. Répartition géographique des bénéficiaires
SELECT 
    pays_residence,
    COUNT(*) as nombre_beneficiaires,
    COUNT(DISTINCT b.code_projet) as nombre_projets
FROM beneficiaires b
GROUP BY pays_residence
ORDER BY COUNT(*) DESC;

-- 7. Performance des indicateurs
SELECT 
    pi.code_projet,
    p.titre as projet_titre,
    pi.nom_indicateur,
    pi.valeur_cible,
    pi.valeur_actuelle,
    pi.taux_realisation,
    CASE 
        WHEN pi.taux_realisation >= 90 THEN 'Excellent'
        WHEN pi.taux_realisation >= 70 THEN 'Bon'
        WHEN pi.taux_realisation >= 50 THEN 'Moyen'
        ELSE 'Faible'
    END as performance
FROM projets_indicateurs pi
JOIN projets p ON pi.code_projet = p.code_projet
WHERE p.statut = 'EN_COURS';
"""

    with open('requetes_powerbi.sql', 'w', encoding='utf-8') as f:
        f.write(queries)
    
    print("\n✓ Fichier 'requetes_powerbi.sql' créé")

# Programme principal
if __name__ == "__main__":
    print("\nÉtape 1: Génération des données fictives")
    print("-" * 40)
    # Vérifier si les données existent déjà
    if not os.path.exists('data_poc'):
        print("❌ Dossier 'data_poc' non trouvé!")
        print("→ Exécutez d'abord le script de génération des données")
        exit(1)
    else:
        print("✓ Dossier 'data_poc' trouvé")
    print("\nÉtape 2: Configuration de PostgreSQL")
    print("-" * 40)
    # Créer la base de données
    if not create_database():
        exit(1)
    # Créer les tables
    if not create_tables():
        exit(1)
    # Importer les données
    if not import_excel_data():
        exit(1)
    # Vérifier les données
    verify_data()
    # Créer les requêtes pour Power BI
    create_powerbi_queries()
    print("\n" + "="*60)
    print("CONFIGURATION TERMINÉE AVEC SUCCÈS!")
    print("="*60)
    print("\nProchaines étapes:")
    print("1. Ouvrez Power BI Desktop")
    print("2. Choisissez 'Obtenir des données' > 'PostgreSQL'")
    print("3. Serveur: localhost")
    print("4. Base de données: dgie_poc")
    print("5. Utilisez les requêtes du fichier 'requetes_powerbi.sql'")
    print("\nBonne création de tableaux de bord! 🎯")

    
    