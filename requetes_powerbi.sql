-- REQUÊTES SQL POUR POWER BI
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
