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

def calculate_portfolio_value(df_prices, weights, initial_capital=10000):
    """Calcule la valeur d'un portefeuille avec des poids fixes (Buy and Hold)"""
    
    # Normalisation des prix à 1.0 pour le point de départ
    normalized_prices = df_prices / df_prices.iloc[0]
    
    # Assurer que les poids sont un numpy array
    weights_arr = np.array(weights)
    
    # Valeur du portefeuille = Somme (Poids * Prix Normalisé) * Capital Initial
    portfolio_index = (normalized_prices * weights_arr).sum(axis=1)
    portfolio_value = portfolio_index * initial_capital
    
    return portfolio_value

def calculate_portfolio_metrics(portfolio_returns):
    """Calcule les métriques de performance du portefeuille"""
    # Utilise la même fonction de métriques que Quant A (à importer ou redéfinir si nécessaire)
    # Pour l'instant, on la redéfinit pour l'autonomie du fichier
    
    total_return = (portfolio_returns.iloc[-1] / portfolio_returns.iloc[0] - 1) * 100
    
    # Sharpe Ratio (annualisé, assumant des données quotidiennes)
    daily_returns = portfolio_returns.pct_change().dropna()
    mean_return = daily_returns.mean()
    std_return = daily_returns.std()
    # Taux sans risque (Risk-Free Rate) est supposé être 0 pour l'exemple
    sharpe_ratio = (mean_return / std_return) * np.sqrt(252) if std_return != 0 else 0
    
    # Max Drawdown
    cummax = portfolio_returns.cummax()
    drawdown = (portfolio_returns - cummax) / cummax
    max_drawdown = drawdown.min() * 100
    
    # Volatilité annualisée
    volatility = std_return * np.sqrt(252) * 100
    
    return {
        'total_return': total_return,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'volatility': volatility
    }