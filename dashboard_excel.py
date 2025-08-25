import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os

st.set_page_config(
    page_title="Dash streamlit",
    layout="wide",
    initial_sidebar_state="collapsed"
)

@st.cache_data
def load_excel_data():
    data_folder = "data_poc"
    
    if not os.path.exists(data_folder):
        st.error(f"{data_folder} introuvable. Fais generate_data.py")
        return None
    
    try:
        projets = pd.read_excel(f"{data_folder}/projets.xlsx")
        partenaires = pd.read_excel(f"{data_folder}/partenaires.xlsx")
        beneficiaires = pd.read_excel(f"{data_folder}/beneficiaires.xlsx")
        indicateurs = pd.read_excel(f"{data_folder}/indicateurs.xlsx")
        projets_partenaires = pd.read_excel(f"{data_folder}/projets_partenaires.xlsx")
        projets_indicateurs = pd.read_excel(f"{data_folder}/projets_indicateurs.xlsx")
        historique_budget = pd.read_excel(f"{data_folder}/historique_budget.xlsx")
        
        return {
            'projets': projets,
            'partenaires': partenaires,
            'beneficiaires': beneficiaires,
            'indicateurs': indicateurs,
            'projets_partenaires': projets_partenaires,
            'projets_indicateurs': projets_indicateurs,
            'historique_budget': historique_budget
        }
    except Exception as e:
        st.error(f"Erreur lors du chargement des données: {str(e)}")
        return None

def get_column_safely(df, possible_columns):
    for col in possible_columns:
        if col in df.columns:
            return col
    return None

def create_overview_metrics(data):
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_projets = len(data['projets'])
        projets_actifs = len(data['projets'][data['projets']['STATUT'] == 'En cours'])
        st.metric("Total Projets", total_projets, f"{projets_actifs} actifs")
    
    with col2:
        total_budget = data['projets']['BUDGET_TOTAL_XOF'].sum()
        st.metric("Budget Total", f"{total_budget:,.0f} FCFA")
    
    with col3:
        total_beneficiaires = len(data['beneficiaires'])
        st.metric("Bénéficiaires", f"{total_beneficiaires:,}")
    
    with col4:
        total_partenaires = len(data['partenaires'])
        st.metric("Partenaires", total_partenaires)

def create_projects_section(data):
    st.markdown('<h3>Analyse Projets</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        status_counts = data['projets']['STATUT'].value_counts()
        fig_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Par statut",
            color_discrete_sequence=['#0891b2', '#3730a3', '#059669', '#dc2626']
        )
        st.plotly_chart(fig_status, use_container_width=True)
    
    with col2:
        direction_counts = data['projets']['DIRECTION'].value_counts()
        fig_direction = px.bar(
            x=direction_counts.values,
            y=direction_counts.index,
            orientation='h',
            title="Par Direction",
            color_discrete_sequence=['#0891b2']
        )
        fig_direction.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_direction, use_container_width=True)

    st.subheader("Analyse Budgétaire")
    col1, col2 = st.columns(2)
    
    with col1:
        budget_direction = data['projets'].groupby('DIRECTION')['BUDGET_TOTAL_XOF'].sum().sort_values(ascending=True)
        fig_budget = px.bar(
            x=budget_direction.values,
            y=budget_direction.index,
            orientation='h',
            title="Budget par Direction",
            color_discrete_sequence=['#3730a3']
        )
        st.plotly_chart(fig_budget, use_container_width=True)
    
    with col2:
        data['projets']['DATE_DEBUT'] = pd.to_datetime(data['projets']['DATE_DEBUT'])
        monthly_budget = data['projets'].groupby(data['projets']['DATE_DEBUT'].dt.to_period('M'))['BUDGET_TOTAL_XOF'].sum()
        fig_evolution = px.line(
            x=monthly_budget.index.astype(str),
            y=monthly_budget.values,
            title="Évolution du Budget Mensuel",
            color_discrete_sequence=['#059669']
        )
        st.plotly_chart(fig_evolution, use_container_width=True)

def create_partners_section(data):
    st.markdown('<h3>Partenaires</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        type_counts = data['partenaires']['TYPE'].value_counts()
        fig_types = px.pie(
            values=type_counts.values,
            names=type_counts.index,
            title="Par Type de Partenaire",
            color_discrete_sequence=['#0891b2', '#3730a3', '#059669', '#dc2626', '#7c3aed']
        )
        st.plotly_chart(fig_types, use_container_width=True)
    
    with col2:
        country_counts = data['partenaires']['PAYS'].value_counts().head(10)
        fig_countries = px.bar(
            x=country_counts.values,
            y=country_counts.index,
            orientation='h',
            title="Top 10 Pays des Partenaires",
            color_discrete_sequence=['#3730a3']
        )
        fig_countries.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_countries, use_container_width=True)

    st.subheader("Analyse")
    partnerships = data['projets_partenaires']
    
    col1, col2 = st.columns(2)
    
    with col1:
        partnership_types = partnerships['TYPE_PARTENARIAT'].value_counts()
        fig_partnership_types = px.bar(
            x=partnership_types.values,
            y=partnership_types.index,
            orientation='h',
            title="Types de Partenariat",
            color_discrete_sequence=['#059669']
        )
        st.plotly_chart(fig_partnership_types, use_container_width=True)
    
    with col2:
        top_contributors = partnerships.groupby('NOM_PARTENAIRE')['MONTANT_CONTRIBUTION_XOF'].sum().sort_values(ascending=False).head(10)
        fig_contributors = px.bar(
            x=top_contributors.values,
            y=top_contributors.index,
            orientation='h',
            title="Top 10 par Contribution",
            color_discrete_sequence=['#7c3aed']
        )
        st.plotly_chart(fig_contributors, use_container_width=True)

    partnership_summary = partnerships.groupby('NOM_PARTENAIRE').agg({
        'CODE_PROJET': 'count',
        'MONTANT_CONTRIBUTION_XOF': 'sum',
        'MONTANT_CONTRIBUTION_EUR': 'sum'
    }).rename(columns={
        'CODE_PROJET': 'Nombre de Projets',
        'MONTANT_CONTRIBUTION_XOF': 'Contribution FCFA',
        'MONTANT_CONTRIBUTION_EUR': 'Contribution EUR'
    }).sort_values('Contribution FCFA', ascending=False)
    
    st.subheader("Résumé")
    st.dataframe(partnership_summary, use_container_width=True)

def create_beneficiaries_section(data):
    st.markdown('<h3>Bénéficiaires</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        country_counts = data['beneficiaires']['PAYS_RESIDENCE'].value_counts().head(10)
        fig_countries = px.bar(
            x=country_counts.values,
            y=country_counts.index,
            orientation='h',
            title="Top 10 Pays de Résidence",
            color_discrete_sequence=['#0891b2']
        )
        fig_countries.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_countries, use_container_width=True)
    
    with col2:
        sector_counts = data['beneficiaires']['SECTEUR_ACTIVITE'].value_counts().head(10)
        fig_sectors = px.bar(
            x=sector_counts.values,
            y=sector_counts.index,
            orientation='h',
            title="Top 10 Secteurs",
            color_discrete_sequence=['#3730a3']
        )
        fig_sectors.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_sectors, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        type_counts = data['beneficiaires']['TYPE_BENEFICIAIRE'].value_counts()
        fig_types = px.pie(
            values=type_counts.values,
            names=type_counts.index,
            title="Répartition par Type de Bénéficiaire",
            color_discrete_sequence=['#0891b2', '#3730a3', '#059669', '#dc2626']
        )
        st.plotly_chart(fig_types, use_container_width=True)
    
    with col2:
        status_counts = data['beneficiaires']['STATUT'].value_counts()
        fig_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Répartition par Statut",
            color_discrete_sequence=['#059669', '#dc2626', '#7c3aed']
        )
        st.plotly_chart(fig_status, use_container_width=True)
    
    st.subheader("Répartition par Ville")
    city_counts = data['beneficiaires']['VILLE_RESIDENCE'].value_counts().head(15)
    fig_cities = px.bar(
        x=city_counts.values,
        y=city_counts.index,
        orientation='h',
        title="Top 15 Villes de Résidence",
        color_discrete_sequence=['#7c3aed']
    )
    fig_cities.update_layout(yaxis={'categoryorder':'total ascending'})
    st.plotly_chart(fig_cities, use_container_width=True)

    st.subheader("Évolution des Inscriptions")
    data['beneficiaires']['DATE_INSCRIPTION'] = pd.to_datetime(data['beneficiaires']['DATE_INSCRIPTION'])
    monthly_registrations = data['beneficiaires'].groupby(data['beneficiaires']['DATE_INSCRIPTION'].dt.to_period('M')).size()
    fig_timeline = px.line(
        x=monthly_registrations.index.astype(str),
        y=monthly_registrations.values,
        title="Évolution Mensuelle des Inscriptions",
        color_discrete_sequence=['#0891b2']
    )
    fig_timeline.update_xaxes(tickangle=45)
    st.plotly_chart(fig_timeline, use_container_width=True)

def create_indicators_section(data):
    st.markdown('<h3>Performance</h3>', unsafe_allow_html=True)
    perf_data = data['projets_indicateurs'].copy()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_performance = perf_data['TAUX_REALISATION'].mean()
        st.metric("Taux de Réalisation Moyen", f"{avg_performance:.1f}%")
    
    with col2:
        indicators_on_track = len(perf_data[perf_data['TAUX_REALISATION'] >= 100])
        st.metric("Atteints", f"{indicators_on_track}/{len(perf_data)}")
    
    with col3:
        total_indicators = len(data['indicateurs'])
        st.metric("Total Indicateurs", total_indicators)
    perf_with_types = perf_data.merge(
        data['indicateurs'][['CODE_INDICATEUR', 'TYPE_INDICATEUR']], 
        on='CODE_INDICATEUR', 
        how='left'
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        perf_by_type = perf_with_types.groupby('TYPE_INDICATEUR')['TAUX_REALISATION'].mean().sort_values(ascending=False)
        fig_perf_type = px.bar(
            x=perf_by_type.values,
            y=perf_by_type.index,
            orientation='h',
            title="Taux de Réalisation Moyen par Type (%)",
            color_discrete_sequence=['#0891b2']
        )
        fig_perf_type.add_vline(x=100, line_dash="dash", line_color="red", annotation_text="Objectif")
        st.plotly_chart(fig_perf_type, use_container_width=True)

def main():
    data = load_excel_data()
    if data is None:
        st.stop()

    page = st.sidebar.selectbox(
        "Sections :",
        ["Vue d'ensemble", "Projets", "Partenaires", "Bénéficiaires", "Indicateurs"]
    )
    
    if page == "Vue d'ensemble":
        st.markdown('<h3>Vue d\'ensemble</h3>', unsafe_allow_html=True)
        create_overview_metrics(data)

        col1, col2 = st.columns(2)
        with col1:
            status_counts = data['projets']['STATUT'].value_counts()
            fig = px.pie(values=status_counts.values, names=status_counts.index, 
                        title="Statut des Projets", color_discrete_sequence=['#0891b2', '#3730a3', '#059669'])
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            country_counts = data['beneficiaires']['PAYS_RESIDENCE'].value_counts().head(5)
            fig = px.bar(x=country_counts.values, y=country_counts.index, orientation='h',
                        title="Top 5 Pays des Bénéficiaires", color_discrete_sequence=['#3730a3'])
            st.plotly_chart(fig, use_container_width=True)
    
    elif page == "Projets":
        create_projects_section(data)
    
    elif page == "Partenaires":
        create_partners_section(data)
    
    elif page == "Bénéficiaires":
        create_beneficiaries_section(data)
    
    elif page == "Indicateurs":
        create_indicators_section(data)

    st.markdown("---")
    st.markdown("**DGIE POC -**")

if __name__ == "__main__":
    main()