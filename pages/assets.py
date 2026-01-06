import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
from utils import FinnhubFetcher
from statsmodels.tsa.arima.model import ARIMA
import warnings
warnings.filterwarnings('ignore')

# Auto-refresh (5 min)
st_autorefresh(interval=300000, key="datarefresh")

# Configuration
st.set_page_config(
    page_title="Quant A - Single Asset Analysis",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Quant A - Single Asset Analysis Module")
st.markdown("---")

# ========================
# INITIALISATION API
# ========================

api_key = st.secrets["FINNHUB_API_KEY"]
fetcher = FinnhubFetcher(api_key)

# ========================
# STRATÉGIES
# ========================

def strategy_buy_and_hold(prices, initial_capital):
    """Stratégie Buy and Hold"""
    shares = initial_capital / prices.iloc[0]
    return shares * prices

def strategy_momentum(prices, lookback, initial_capital):
    """Stratégie Momentum"""
    ma = prices.rolling(window=lookback).mean()
    signal = (prices > ma).astype(int)
    
    portfolio_value = [initial_capital]
    cash = initial_capital
    shares = 0
    
    for i in range(1, len(prices)):
        if signal.iloc[i] == 1 and shares == 0:
            shares = cash / prices.iloc[i]
            cash = 0
        elif signal.iloc[i] == 0 and shares > 0:
            cash = shares * prices.iloc[i]
            shares = 0
        
        portfolio_value.append(cash + shares * prices.iloc[i])
    
    return pd.Series(portfolio_value, index=prices.index)

# ========================
# MÉTRIQUES
# ========================

def calculate_metrics(portfolio_values):
    """Calcule les métriques de performance"""
    returns = portfolio_values.pct_change().dropna()
    
    total_return = (portfolio_values.iloc[-1] / portfolio_values.iloc[0] - 1) * 100
    sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() != 0 else 0
    
    cummax = portfolio_values.cummax()
    drawdown = (portfolio_values - cummax) / cummax
    max_drawdown = drawdown.min() * 100
    
    volatility = returns.std() * np.sqrt(252) * 100
    
    return {
        'total_return': total_return,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'volatility': volatility
    }

# ========================
# AUTO-ARIMA
# ========================

def find_best_arima(prices, max_p=3, max_q=3):
    """Trouve les meilleurs paramètres ARIMA par grid search"""
    best_aic = np.inf
    best_order = (1, 1, 1)
    
    # Test des combinaisons classiques
    combinations = [
        (1, 1, 1), (1, 1, 0), (0, 1, 1),
        (2, 1, 1), (1, 1, 2), (2, 1, 2),
        (1, 0, 1), (2, 0, 2)
    ]
    
    for order in combinations:
        try:
            model = ARIMA(prices, order=order)
            fitted = model.fit()
            if fitted.aic < best_aic:
                best_aic = fitted.aic
                best_order = order
        except:
            continue
    
    return best_order, best_aic

# ========================
# SIDEBAR
# ========================

st.sidebar.header("⚙️ Configuration")

# Sélection de l'actif
available_assets = {
    "Actions": ["AAPL", "MSFT", "GOOGL", "TSLA"],
    "Forex": ["FX:EURUSD"],
    "Crypto": ["BINANCE:BTCUSDT"]
}

asset_type = st.sidebar.selectbox("Type d'actif", list(available_assets.keys()))
asset = st.sidebar.selectbox("Actif", available_assets[asset_type])

# Période
period_map = {
    "1 mois": 30,
    "3 mois": 90,
    "6 mois": 180,
    "1 an": 252,
    "2 ans": 504
}
period = st.sidebar.selectbox("Période", list(period_map.keys()), index=3)
period_days = period_map[period]

st.sidebar.markdown("---")
st.sidebar.subheader("💹 Stratégie")

# Stratégie
strategy = st.sidebar.selectbox(
    "Choisir une stratégie",
    ["Buy and Hold", "Momentum"]
)

# Paramètres Momentum
if strategy == "Momentum":
    lookback = st.sidebar.slider("Période lookback (jours)", 5, 50, 20, 5)
else:
    lookback = 20

# Capital initial
initial_capital = st.sidebar.number_input(
    "Capital initial (€)",
    min_value=1000,
    max_value=1000000,
    value=10000,
    step=1000
)

# ========================
# CHARGEMENT DES DONNÉES
# ========================

with st.spinner(f'📡 Chargement de {asset}...'):
    df = fetcher.get_historical_data(asset, days=period_days)

if df.empty:
    st.error(f"❌ Impossible de charger {asset}")
    st.stop()

df['date'] = pd.to_datetime(df['date'])
prices = df.set_index('date')['price']

# ========================
# CALCUL DES STRATÉGIES
# ========================

# Calcul des deux stratégies
portfolio_bh = strategy_buy_and_hold(prices, initial_capital)
portfolio_mom = strategy_momentum(prices, lookback, initial_capital)

# Sélection de la stratégie active
active_portfolio = portfolio_mom if strategy == "Momentum" else portfolio_bh

# Métriques
metrics = calculate_metrics(active_portfolio)
price_change = ((prices.iloc[-1] / prices.iloc[0]) - 1) * 100

# ========================
# AFFICHAGE DES MÉTRIQUES
# ========================

st.subheader("📊 Performance")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Prix Actuel", f"€{prices.iloc[-1]:.2f}", f"{price_change:+.2f}%")

with col2:
    st.metric("Rendement Total", f"{metrics['total_return']:.2f}%")

with col3:
    st.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")

with col4:
    st.metric("Max Drawdown", f"{metrics['max_drawdown']:.2f}%")

with col5:
    st.metric("Volatilité", f"{metrics['volatility']:.2f}%")

st.markdown("---")

# ========================
# GRAPHIQUE PRINCIPAL
# ========================

st.subheader(f"📈 {asset} - Stratégie: {strategy}")

fig = go.Figure()

# Courbe 1: Prix de l'actif (axe Y gauche)
fig.add_trace(go.Scatter(
    x=prices.index,
    y=prices,
    name="Prix de l'actif",
    line=dict(color='#1f77b4', width=2),
    yaxis='y1'
))

# Courbe 2: Valeur du portefeuille (axe Y droit)
fig.add_trace(go.Scatter(
    x=active_portfolio.index,
    y=active_portfolio,
    name=f"Portefeuille ({strategy})",
    line=dict(color='#ff7f0e', width=2),
    yaxis='y2'
))

# Configuration avec 2 axes Y
fig.update_layout(
    height=500,
    hovermode='x unified',
    xaxis=dict(title="Date", showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
    yaxis=dict(
        title=dict(text="Prix de l'actif (€)", font=dict(color='#1f77b4')),
        tickfont=dict(color='#1f77b4'),
        showgrid=True,
        gridcolor='rgba(128,128,128,0.2)'
    ),
    yaxis2=dict(
        title=dict(text="Valeur du Portefeuille (€)", font=dict(color='#ff7f0e')),
        tickfont=dict(color='#ff7f0e'),
        overlaying='y',
        side='right',
        showgrid=False
    ),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    plot_bgcolor='white'
)

st.plotly_chart(fig, use_container_width=True)


# ========================
# COMPARAISON DES STRATÉGIES
# ========================

st.markdown("---")
st.subheader("⚖️ Comparaison des Stratégies")

col1, col2 = st.columns(2)

with col1:
    # Graphique comparatif
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Scatter(
        x=portfolio_bh.index,
        y=portfolio_bh,
        name="Buy and Hold",
        line=dict(color='#1f77b4', width=2)
    ))
    fig_comp.add_trace(go.Scatter(
        x=portfolio_mom.index,
        y=portfolio_mom,
        name="Momentum",
        line=dict(color='#ff7f0e', width=2)
    ))
    fig_comp.update_layout(
        title="Évolution des Portefeuilles",
        xaxis_title="Date",
        yaxis_title="Valeur (€)",
        height=400,
        hovermode='x unified',
        plot_bgcolor='white'
    )
    st.plotly_chart(fig_comp, use_container_width=True)

with col2:
    # Tableau comparatif
    metrics_bh = calculate_metrics(portfolio_bh)
    metrics_mom = calculate_metrics(portfolio_mom)
    
    comparison = pd.DataFrame({
        "Métrique": ["Rendement Total", "Sharpe Ratio", "Max Drawdown", "Volatilité"],
        "Buy and Hold": [
            f"{metrics_bh['total_return']:.2f}%",
            f"{metrics_bh['sharpe_ratio']:.2f}",
            f"{metrics_bh['max_drawdown']:.2f}%",
            f"{metrics_bh['volatility']:.2f}%"
        ],
        "Momentum": [
            f"{metrics_mom['total_return']:.2f}%",
            f"{metrics_mom['sharpe_ratio']:.2f}",
            f"{metrics_mom['max_drawdown']:.2f}%",
            f"{metrics_mom['volatility']:.2f}%"
        ]
    })
    
    st.markdown("### 📊 Métriques")
    st.dataframe(comparison, hide_index=True, use_container_width=True)
    
    # Statistiques de l'actif
    st.markdown("### 📈 Statistiques de l'Actif")
    asset_stats = pd.DataFrame({
        "Métrique": ["Prix d'ouverture", "Prix actuel", "Plus haut", "Plus bas"],
        "Valeur": [
            f"€{prices.iloc[0]:.2f}",
            f"€{prices.iloc[-1]:.2f}",
            f"€{prices.max():.2f}",
            f"€{prices.min():.2f}"
        ]
    })
    st.dataframe(asset_stats, hide_index=True, use_container_width=True)
