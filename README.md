# DGIE POC - Data Management System

This project is a Proof of Concept (POC) for a data management system for DGIE (Direction Générale de l'Investissement et des Exportations).

## Project Overview

The system manages various aspects of DGIE projects including:
- Projects data
- Partners information
- Project-partner relationships
- Beneficiaries
- Indicators
- Project-indicator relationships
- Budget history

## Files Structure

- `setup_database.py` - Database setup and schema creation
- `generate_data.py` - Data generation scripts
- `requetes_powerbi.sql` - SQL queries for PowerBI integration
- `requirements.txt` - Python dependencies
- `data_poc/` - Excel data files containing sample data

## Setup Instructions

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up the database:**
   ```bash
   python setup_database.py
   ```

3. **Generate sample data:**
   ```bash
   python generate_data.py
   ```

## Database Schema

The system uses PostgreSQL and includes the following main tables:
- `projets` - Project information
- `partenaires` - Partner details
- `projets_partenaires` - Project-partner relationships
- `beneficiaires` - Beneficiary information
- `indicateurs` - Performance indicators
- `projets_indicateurs` - Project-indicator relationships
- `historique_budget` - Budget history tracking

## PowerBI Integration

The `requetes_powerbi.sql` file contains optimized SQL queries for PowerBI dashboard integration.

## Requirements

- Python 3.8+
- PostgreSQL
- Required Python packages (see requirements.txt)

## Data Files

The `data_poc/` directory contains Excel files with sample data:
- `01_projets_dgie.xlsx` - Projects data
- `02_partenaires.xlsx` - Partners data
- `03_projets_partenaires.xlsx` - Project-partner relationships
- `04_beneficiaires.xlsx` - Beneficiaries data
- `05_indicateurs.xlsx` - Indicators data
- `06_projets_indicateurs.xlsx` - Project-indicator relationships
- `07_historique_budget.xlsx` - Budget history data
