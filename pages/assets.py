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