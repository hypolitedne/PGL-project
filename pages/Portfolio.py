import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# IMPORTATION de ta classe depuis utils.py
from utils import FinnhubFetcher 

# 1. Refresh automatique (5 min)
st_autorefresh(interval=300000, key="datarefresh")

# 2. Configuration de la page
st.set_page_config(
    page_title="Quant B - Multi-Asset Portfolio Analysis",
    layout="wide"
)

# ==========================================
# CLASSES ET FONCTIONS LOGIQUES
# ==========================================

class PortfolioManager:
    def __init__(self, assets, weights, data_fetcher):
        self.assets = assets
        self.weights = weights
        self.fetcher = data_fetcher
        self.data = pd.DataFrame()

    def load_data(self):
        """Charge les données réelles pour tous les actifs"""
        temp_data = {}
        for asset in self.assets:
            # Récupère environ 252 jours par défaut pour avoir de l'historique
            df = self.fetcher.get_historical_data(asset, days=252)
            if not df.empty:
                temp_data[asset] = df.set_index('date')['price']
        self.data = pd.DataFrame(temp_data).dropna()

    def get_portfolio_performance(self, initial_capital):
        """Calcule la valeur du portefeuille dans le temps"""
        returns = self.data.pct_change().dropna()
        portfolio_returns = (returns * self.weights).sum(axis=1)
        portfolio_value = (1 + portfolio_returns).cumprod() * initial_capital
        return portfolio_value

def calculate_portfolio_metrics(portfolio_returns):
    """Calcule les métriques de performance du portefeuille"""
    total_return = (portfolio_returns.iloc[-1] / portfolio_returns.iloc[0] - 1) * 100
    daily_returns = portfolio_returns.pct_change().dropna()
    mean_return = daily_returns.mean()
    std_return = daily_returns.std()
    sharpe_ratio = (mean_return / std_return) * np.sqrt(252) if std_return != 0 else 0
    cummax = portfolio_returns.cummax()
    drawdown = (portfolio_returns - cummax) / cummax
    max_drawdown = drawdown.min() * 100
    volatility = std_return * np.sqrt(252) * 100
    return {
        'total_return': total_return,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'volatility': volatility
    }

# ==========================================
# INITIALISATION ET SIDEBAR
# ==========================================

st.title("Quant B - Multi-Asset Portfolio Module")
st.markdown("---")

# Initialisation unique du Fetcher
api_key = st.secrets["FINNHUB_API_KEY"]
fetcher = FinnhubFetcher(api_key)

st.sidebar.header("⚙️ Configuration")
available_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "FX:EURUSD", "BINANCE:BTCUSDT", "BINANCE:ETHUSDT"]
selected_assets = st.sidebar.multiselect(
    "Actifs (min 3)", 
    options=available_tickers, 
    default=["AAPL", "MSFT", "GOOGL"]
)

if len(selected_assets) < 3:
    st.error("⚠️ Sélectionnez au moins 3 actifs.")
    st.stop()

initial_capital = st.sidebar.number_input("Capital initial (€)", value=10000)

weights = []
for asset in selected_assets:
    w = st.sidebar.slider(f"Poids {asset}", 0.0, 1.0, 1.0/len(selected_assets))
    weights.append(w)

weights = np.array(weights) / sum(weights)

# ==========================================
# CALCULS ET AFFICHAGE
# ==========================================

port_manager = PortfolioManager(selected_assets, weights, fetcher)

with st.spinner('Chargement des données Finnhub...'):
    port_manager.load_data()
    st.write("Debug - Liste des actifs chargés :", port_manager.data.columns.tolist())
    st.write("Debug - Aperçu des données :", port_manager.data.head())

if not port_manager.data.empty:
    # Calculs de base
    portfolio_value = port_manager.get_portfolio_performance(initial_capital)
    metrics = calculate_portfolio_metrics(portfolio_value)
    
    # 1. Métriques en haut
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Capital Final", f"€{portfolio_value.iloc[-1]:,.2f}")
    col2.metric("Rendement", f"{metrics['total_return']:.2f}%")
    col3.metric("Sharpe", f"{metrics['sharpe_ratio']:.2f}")
    col4.metric("Volatilité", f"{metrics['volatility']:.2f}%")
    col5.metric("Max DD", f"{metrics['max_drawdown']:.2f}%")

    # 2. Graphique Principal
    st.subheader("📈 Performance Comparée")
    df_norm = (port_manager.data / port_manager.data.iloc[0]) * initial_capital
    fig = go.Figure()
    for asset in selected_assets:
        fig.add_trace(go.Scatter(x=df_norm.index, y=df_norm[asset], name=asset, line=dict(dash='dot', width=1)))
    fig.add_trace(go.Scatter(x=portfolio_value.index, y=portfolio_value, name="PORTEFEUILLE", line=dict(color='darkred', width=3)))
    st.plotly_chart(fig, use_container_width=True)

    # 3. Analyse détaillée
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("### 🎲 Corrélation")
        corr = port_manager.data.pct_change().corr()
        st.plotly_chart(px.imshow(corr, text_auto=".2f", color_continuous_scale='RdBu_r'), use_container_width=True)
    
    with col_b:
        st.write("### 💼 Diversification")
        daily_ret = port_manager.data.pct_change().dropna()
        port_vol = daily_ret.dot(weights).std() * np.sqrt(252)
        weighted_vol = (daily_ret.std() * weights).sum() * np.sqrt(252)
        st.info(f"Gain de diversification : **{(weighted_vol - port_vol)*100:.2f}%** de volatilité en moins.")

else:
    st.error("Erreur de récupération des données.")