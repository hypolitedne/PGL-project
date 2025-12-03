import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px # Utilisé pour la matrice de corrélation

# Configuration de la page
st.set_page_config(
    page_title="Quant B - Multi-Asset Portfolio Analysis",
    layout="wide"
)

# Titre principal
st.title("Quant B - Multi-Asset Portfolio Module")
st.markdown("---")

# ========================
# DONNÉES DE TEST ET FONCTIONS
# ========================

def generate_multi_asset_test_data(assets, days=252):
    """Génère des données de prix de test pour plusieurs actifs avec corrélation."""
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    
    # Générer des rendements avec une certaine corrélation
    np.random.seed(43) # Graine différente pour des données différentes de Quant A
    
    # Matrice de covariance simple (pour introduire une certaine dépendance)
    n_assets = len(assets)
    # Volatilité quotidienne (exemple: 2% pour tous)
    daily_vols = np.array([0.02] * n_assets)
    # Matrice de corrélation de base (exemple: 30% de corrélation entre tous)
    corr_matrix = np.full((n_assets, n_assets), 0.3)
    np.fill_diagonal(corr_matrix, 1.0)
    
    # Matrice de covariance
    cov_matrix = np.diag(daily_vols) @ corr_matrix @ np.diag(daily_vols)
    
    # Simuler des rendements journaliers multivariés
    returns = np.random.multivariate_normal([0.0005] * n_assets, cov_matrix, days)
    
    # Convertir en prix (base 100)
    prices = 100 * np.exp(np.cumsum(returns, axis=0))
    
    df = pd.DataFrame(prices, index=dates, columns=assets)
    df.index.name = 'date'
    return df