import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go

# Configuration de la page
st.set_page_config(
    page_title="Quant A - Single Asset Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Titre principal
st.title("📈 Quant A - Single Asset Analysis Module")

st.markdown("---")

# ========================
# DONNÉES DE TEST
# ========================

def generate_test_data(days=252):
    """Génère des données de test pour un actif"""
    dates = pd.date_range(end=datetime.now(), periods=days, freq='D')
    
    # Prix de l'actif (simulation d'une action avec tendance + bruit)
    np.random.seed(42)
    returns = np.random.normal(0.0005, 0.02, days)
    prices = 100 * np.exp(np.cumsum(returns))
    
    return pd.DataFrame({
        'date': dates,
        'price': prices
    })

# Cette fonction permettra de générer de la data aleatoirement 
# Cela va nous servir pour la phase de déceloppement du streamlit pour tester les visuels sans avoir connecter notre app à une API


def calculate_buy_and_hold(df, initial_capital=10000):
    """Stratégie Buy and Hold"""
    shares = initial_capital / df['price'].iloc[0]
    portfolio_value = shares * df['price']
    return portfolio_value

# Fonction pour calculer la valeur du portfolio (de 1 actif) avec une strategie buy and hold

def calculate_momentum_strategy(df, lookback=20, initial_capital=10000):
    """Stratégie Momentum simple"""
    # Signal: acheter si le prix est au-dessus de la moyenne mobile
    df['ma'] = df['price'].rolling(window=lookback).mean()
    df['signal'] = (df['price'] > df['ma']).astype(int)
    
    # Calcul de la performance
    portfolio_value = [initial_capital]
    cash = initial_capital
    shares = 0
    
    for i in range(1, len(df)):
        if df['signal'].iloc[i] == 1 and shares == 0:
            # Acheter
            shares = cash / df['price'].iloc[i]
            cash = 0
        elif df['signal'].iloc[i] == 0 and shares > 0:
            # Vendre
            cash = shares * df['price'].iloc[i]
            shares = 0
        
        # Valeur du portefeuille
        current_value = cash + shares * df['price'].iloc[i]
        portfolio_value.append(current_value)
    
    return pd.Series(portfolio_value, index=df.index)

# Fonction pour calculer la valeur du portfolio (de 1 actif) avec une strategie momentum

# ========================
# CALCUL DES MÉTRIQUES
# ========================

def calculate_metrics(portfolio_values, prices):
    """Calcule des métriques de performance complètes"""
    returns = portfolio_values.pct_change().dropna()
    
    # Rendement total
    total_return = (portfolio_values.iloc[-1] / portfolio_values.iloc[0] - 1) * 100
    
    # Rendement annualisé
    years = len(portfolio_values) / 252
    annualized_return = (((portfolio_values.iloc[-1] / portfolio_values.iloc[0]) ** (1/years)) - 1) * 100 if years > 0 else 0
    
    # Sharpe Ratio (annualisé, supposant rf=0)
    mean_return = returns.mean()
    std_return = returns.std()
    sharpe_ratio = (mean_return / std_return) * np.sqrt(252) if std_return != 0 else 0
    
    # Max Drawdown
    cummax = portfolio_values.cummax()
    drawdown = (portfolio_values - cummax) / cummax
    max_drawdown = drawdown.min() * 100
    
    # Volatilité annualisée
    volatility = returns.std() * np.sqrt(252) * 100
    
    # Sortino Ratio (pénalise uniquement la volatilité à la baisse)
    downside_returns = returns[returns < 0]
    downside_std = downside_returns.std() * np.sqrt(252)
    sortino_ratio = (mean_return * 252) / downside_std if downside_std != 0 else 0
    
    # Calmar Ratio
    calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
    
    # Win Rate
    win_rate = (returns > 0).sum() / len(returns) * 100 if len(returns) > 0 else 0
    
    return {
        'total_return': total_return,
        'annualized_return': annualized_return,
        'sharpe_ratio': sharpe_ratio,
        'sortino_ratio': sortino_ratio,
        'max_drawdown': max_drawdown,
        'volatility': volatility,
        'calmar_ratio': calmar_ratio,
        'win_rate': win_rate
    }

def calculate_drawdown_series(portfolio_values):
    """Calcule la série de drawdown"""
    cummax = portfolio_values.cummax()
    drawdown = (portfolio_values - cummax) / cummax * 100
    return drawdown


# Fonction pour calculer les differentes metriques de performance comme le rendement, le sharp ration, la vol ...

# ========================
# SIDEBAR - CONTRÔLES
# ========================

st.sidebar.header("⚙️ Paramètres")

# Sélection de l'actif
asset = st.sidebar.selectbox(
    "📊 Actif à analyser",
    ["ENGI.PA (Engie)", "BNP.PA (BNP Paribas)", "EUR/USD"]
)

# Période d'analyse
period = st.sidebar.selectbox(
    "📅 Période d'analyse",
    ["1 mois (30 jours)", "3 mois (90 jours)", "6 mois (180 jours)", "1 an (252 jours)"],
    index=3
)

period_days = {
    "1 mois (30 jours)": 30,
    "3 mois (90 jours)": 90,
    "6 mois (180 jours)": 180,
    "1 an (252 jours)": 252,
    "2 ans (504 jours)": 504
}[period]



# Sélection de la stratégie
st.sidebar.markdown("---")
st.sidebar.subheader("Stratégie de Trading")

strategy = st.sidebar.selectbox(
    "Choisir une stratégie",
    ["Buy and Hold", "Momentum"],
    help="Sélectionnez la stratégie de backtesting à appliquer"
)

# Paramètres de la stratégie Momentum
if strategy == "Momentum":
    lookback_period = st.sidebar.slider(
        "Période de lookback (jours)",
        min_value=5,
        max_value=50,
        value=20,
        step=5,
        help="Période pour calculer la ,moyenne mobile"
    )
else:
    lookback_period = 20

# Capital initial
initial_capital = st.sidebar.number_input(
    "💰 Capital initial (€)",
    min_value=1000,
    max_value=1000000,
    value=10000,
    step=1000,
    help="Capital initial pour le backtesting"
)

# Options d'affichage
st.sidebar.markdown("---")
st.sidebar.subheader("🎨 Options d'affichage")
show_signals = st.sidebar.checkbox("Afficher les signaux d'achat/vente", value=False)
show_volume = st.sidebar.checkbox("Afficher le volume", value=False)

# ========================
# GÉNÉRATION DES DONNÉES
# ========================

df = generate_test_data(days=period_days)

# Calcul des stratégies
buy_hold_portfolio = calculate_buy_and_hold(df, initial_capital)
momentum_portfolio = calculate_momentum_strategy(df, lookback_period, initial_capital)

# Sélection de la stratégie active
if strategy == "Buy and Hold":
    active_portfolio = buy_hold_portfolio
else:
    active_portfolio = momentum_portfolio

# ========================
# MÉTRIQUES EN HAUT
# ========================

col1, col2, col3, col4, col5 = st.columns(5)

# Prix actuel
current_price = df['price'].iloc[-1]
price_change = ((df['price'].iloc[-1] / df['price'].iloc[0]) - 1) * 100

with col1:
    st.metric(
        label="Prix Actuel",
        value=f"€{current_price:.2f}",
        delta=f"{price_change:+.2f}%"
    )

# Métriques de la stratégie
strategy_metrics = calculate_metrics(active_portfolio, df['price'])

with col2:
    st.metric(
        label="Rendement Total",
        value=f"{strategy_metrics['total_return']:.2f}%",
        delta=f"{strategy_metrics['total_return']:.2f}%"
    )

with col3:
    st.metric(
        label="Sharpe Ratio",
        value=f"{strategy_metrics['sharpe_ratio']:.2f}"
    )

with col4:
    st.metric(
        label="Max Drawdown",
        value=f"{strategy_metrics['max_drawdown']:.2f}%",
        delta=f"{strategy_metrics['max_drawdown']:.2f}%",
        delta_color="inverse"
    )

with col5:
    st.metric(
        label="Volatilité",
        value=f"{strategy_metrics['volatility']:.2f}%"
    )

st.markdown("---")


# ========================
# GRAPHIQUE PRINCIPAL
# ========================

st.subheader(f"Évolution de {asset} et Performance de la Stratégie")

# Normalisation pour avoir deux axes Y
fig = go.Figure()

# Prix de l'actif (axe Y gauche)
fig.add_trace(go.Scatter(
    x=df['date'],
    y=df['price'],
    name="Prix de l'actif",
    line=dict(color='#1f77b4', width=2),
    yaxis='y1'
))

# Performance de la stratégie (axe Y droit)
fig.add_trace(go.Scatter(
    x=df['date'],
    y=active_portfolio,
    name=f"Stratégie: {strategy}",
    line=dict(color='#ff7f0e', width=2),
    yaxis='y2'
))

# Configuration du layout avec deux axes Y
fig.update_layout(
    height=500,
    xaxis=dict(
        title="Date",
        showgrid=True,
        gridcolor='rgba(128,128,128,0.2)'
    ),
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
    hovermode='x unified',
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
# ANALYSE DÉTAILLÉE
# ========================

st.markdown("---")
st.subheader("📋 Analyse Détaillée")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📊 Statistiques de l'Actif")
    
    stats_data = {
        "Métrique": [
            "Prix d'ouverture",
            "Prix de clôture",
            "Plus haut",
            "Plus bas",
            "Rendement total",
            "Volatilité annualisée"
        ],
        "Valeur": [
            f"€{df['price'].iloc[0]:.2f}",
            f"€{df['price'].iloc[-1]:.2f}",
            f"€{df['price'].max():.2f}",
            f"€{df['price'].min():.2f}",
            f"{price_change:.2f}%",
            f"{df['price'].pct_change().std() * np.sqrt(252) * 100:.2f}%"
        ]
    }
    
    st.dataframe(
        pd.DataFrame(stats_data),
        hide_index=True,
        use_container_width=True
    )

with col2:
    st.markdown("### 💼 Performance de la Stratégie")
    
    strategy_data = {
        "Métrique": [
            "Capital initial",
            "Capital final",
            "Rendement total",
            "Sharpe Ratio",
            "Max Drawdown",
            "Volatilité"
        ],
        "Valeur": [
            f"€{initial_capital:,.2f}",
            f"€{active_portfolio.iloc[-1]:,.2f}",
            f"{strategy_metrics['total_return']:.2f}%",
            f"{strategy_metrics['sharpe_ratio']:.2f}",
            f"{strategy_metrics['max_drawdown']:.2f}%",
            f"{strategy_metrics['volatility']:.2f}%"
        ]
    }
    
    st.dataframe(
        pd.DataFrame(strategy_data),
        hide_index=True,
        use_container_width=True
    )

# ========================
# COMPARAISON DES STRATÉGIES
# ========================

st.markdown("---")
st.subheader("⚖️ Comparaison des Stratégies")

# Calcul des métriques pour les deux stratégies
bh_metrics = calculate_metrics(buy_hold_portfolio, df['price'])
mom_metrics = calculate_metrics(momentum_portfolio, df['price'])

comparison_data = {
    "Stratégie": ["Buy and Hold", "Momentum"],
    "Rendement Total": [
        f"{bh_metrics['total_return']:.2f}%",
        f"{mom_metrics['total_return']:.2f}%"
    ],
    "Sharpe Ratio": [
        f"{bh_metrics['sharpe_ratio']:.2f}",
        f"{mom_metrics['sharpe_ratio']:.2f}"
    ],
    "Max Drawdown": [
        f"{bh_metrics['max_drawdown']:.2f}%",
        f"{mom_metrics['max_drawdown']:.2f}%"
    ],
    "Volatilité": [
        f"{bh_metrics['volatility']:.2f}%",
        f"{mom_metrics['volatility']:.2f}%"
    ]
}

st.dataframe(
    pd.DataFrame(comparison_data),
    hide_index=True,
    use_container_width=True
)