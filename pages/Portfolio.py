import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# IMPORTATION de la classe depuis utils.py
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
        temp_data = {}
        for asset in self.assets:
            df = self.fetcher.get_historical_data(asset, days=252)
            if not df.empty:
                temp_data[asset] = df.set_index('date')['price']
        self.data = pd.DataFrame(temp_data).dropna()

    def get_portfolio_performance_with_strategy(self, initial_capital, freq, rule):
        returns = self.data.pct_change().dropna()
        n_days = len(returns)
        
        # Mapping des fréquences en jours de bourse (approx.)
        freq_map = {"Mensuel": 21, "Trimestriel": 63, "Annuel": 252, "Pas de rééquilibrage": n_days + 1}
        step = freq_map.get(freq, n_days + 1)
        
        portfolio_values = []
        current_weights = self.weights.copy()
        cash = initial_capital
        
        for i in range(len(returns)):
            # Rendement du jour
            day_return = (returns.iloc[i] * current_weights).sum()
            cash *= (1 + day_return)
            
            # 1. Règle de Rééquilibrage
            if (i + 1) % step == 0:
                current_weights = self.weights.copy()
                
            # 2. Règle d'Allocation (Stop-loss)
            if rule == "Stop-Loss Portefeuille (-10%)":
                if (cash / initial_capital) - 1 < -0.10:
                    current_weights = np.zeros(len(self.weights)) # On sort du marché
            
            portfolio_values.append(cash)
            
        return pd.Series(portfolio_values, index=returns.index)

def calculate_portfolio_metrics(portfolio_returns):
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

# Initialisation du fetcher
api_key = st.secrets["FINNHUB_API_KEY"]
fetcher = FinnhubFetcher(api_key)

st.sidebar.header("⚙️ Configuration")

# --- AJOUT MANQUANT : Sélection des actifs ---
available_tickers = [
    "AAPL", "MSFT", "NVDA", "TSLA",  # Tech US (NVDA ajouté)
    "MC.PA", "OR.PA",                # Luxe Français (LVMH, L'Oréal)
    "GC=F",                          # Or (Gold) - Excellent pour la diversification
    "BINANCE:BTCUSDT", "BINANCE:ETHUSDT", # Crypto
    "FX:EURUSD"                      # Forex
]
selected_assets = st.sidebar.multiselect(
    "Actifs du portefeuille (min 3)",
    options=available_tickers,
    default=["AAPL", "MSFT", "GOOGL"]
)

if len(selected_assets) < 3:
    st.error("⚠️ Veuillez sélectionner au moins 3 actifs.")
    st.stop()

# Choix de la technique d'investissement
allocation_method = st.sidebar.radio(
    "Méthode d'allocation",
    ["Poids Égaux (Equal Weight)", "Poids Personnalisés"]
)

initial_capital = st.sidebar.number_input("Capital initial (€)", value=10000, step=1000)

st.sidebar.markdown("---")
st.sidebar.subheader("🎯 Paramètres Stratégiques")

# Fréquence de rééquilibrage (Demandé dans le sujet)
rebalance_freq = st.sidebar.selectbox(
    "Fréquence de rééquilibrage",
    ["Pas de rééquilibrage", "Mensuel", "Trimestriel", "Annuel"],
    index=0
)

# Règle d'allocation (Demandé dans le sujet)
allocation_rule = st.sidebar.selectbox(
    "Règle d'allocation",
    ["Aucune (Poids fixes)", "Stop-Loss Portefeuille (-10%)"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("Poids des Actifs")

n_assets = len(selected_assets)
weights = []

if allocation_method == "Poids Égaux (Equal Weight)":
    weights = np.array([1.0 / n_assets] * n_assets)
    for asset in selected_assets:
        st.sidebar.text(f"✅ {asset}: {100/n_assets:.1f}%")
else:
    raw_weights = []
    for asset in selected_assets:
        w = st.sidebar.slider(f"Poids {asset}", 0.0, 1.0, 1.0/n_assets, key=f"slider_{asset}")
        raw_weights.append(w)
    
    # Normalisation
    total_raw = sum(raw_weights)
    weights = np.array(raw_weights) / total_raw if total_raw > 0 else np.array([1.0 / n_assets] * n_assets)

    # --- AJOUT : Tableau récapitulatif dans la sidebar ---
    st.sidebar.markdown("---")
    st.sidebar.write("📊 **Répartition Réelle (Normalisée)**")
    
    # Création d'un petit DataFrame pour l'affichage
    weight_df = pd.DataFrame({
        "Actif": selected_assets,
        "Poids (%)": [f"{w*100:.1f}%" for w in weights]
    })
    st.sidebar.table(weight_df) # Utilisation de st.table pour un affichage propre et fixe
# ==========================================
# CALCULS ET AFFICHAGE
# ==========================================

# Instanciation du manager AVEC les actifs et les poids choisis
port_manager = PortfolioManager(selected_assets, weights, fetcher)

with st.spinner('Analyse du portefeuille en cours...'):
    port_manager.load_data()

if not port_manager.data.empty:
    portfolio_value = port_manager.get_portfolio_performance_with_strategy(initial_capital,rebalance_freq,allocation_rule)
    metrics = calculate_portfolio_metrics(portfolio_value)
    
    # 1. MÉTRIQUES
    st.subheader("📊 Performance du Portefeuille Multi-Actifs")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Capital Final", f"€{portfolio_value.iloc[-1]:,.2f}")
    c2.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
    c3.metric("Volatilité Ann.", f"{metrics['volatility']:.2f}%")
    c4.metric("Max Drawdown", f"{metrics['max_drawdown']:.2f}%")

    # 2. GRAPHIQUE (Remplace df_prices par port_manager.data)
    st.subheader("📈 Évolution de la Valeur")
    df_norm = (port_manager.data / port_manager.data.iloc[0]) * initial_capital
    fig = go.Figure()
    for asset in selected_assets:
        fig.add_trace(go.Scatter(x=df_norm.index, y=df_norm[asset], name=asset, line=dict(dash='dot')))
    fig.add_trace(go.Scatter(x=portfolio_value.index, y=portfolio_value, name="PORTEFEUILLE", line=dict(width=3, color='darkred')))
    st.plotly_chart(fig, use_container_width=True)

    # 3. CORRÉLATION
    st.markdown("---")
    st.subheader("📋 Analyse Détaillée")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        # 1. Matrice de Corrélation
        st.write("### 🎲 Matrice de Corrélation")
        corr = port_manager.data.pct_change().corr()
        fig_corr = px.imshow(
            corr, 
            text_auto=".2f", 
            color_continuous_scale='RdBu_r',
            aspect="auto"
        )
        fig_corr.update_layout(margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_corr, use_container_width=True)
    
    with col_b:
        # 2. Graphique d'Allocation (Donut Chart)
        # Répond à l'exigence : "Provide visual comparisons between single assets and the portfolio" [cite: 44]
        st.write("### 🍰 Allocation du Portefeuille")
        fig_pie = px.pie(
            values=weights, 
            names=selected_assets, 
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_layout(margin=dict(t=20, b=20, l=0, r=0), height=300)
        st.plotly_chart(fig_pie, use_container_width=True)

        # 3. Effet de Diversification
        # Répond à l'exigence : "Display portfolio metrics: diversification effects" [cite: 42]
        st.write("### 💼 Diversification")
        daily_ret = port_manager.data.pct_change().dropna()
        
        # Volatilité réelle du portefeuille (tenant compte des corrélations)
        port_vol = daily_ret.dot(weights).std() * np.sqrt(252)
        
        # Volatilité théorique sans diversification (somme pondérée des volatilités)
        weighted_vol = (daily_ret.std() * weights).sum() * np.sqrt(252)
        
        diff_vol = weighted_vol - port_vol
        
        st.info(f"""
        **Analyse du risque :**
        * Volatilité du portefeuille : `{port_vol*100:.2f}%`
        * Réduction de la volatilité grâce à la diversification : **`{diff_vol*100:.2f}%`**
        """)

else:
    # Feature 60 : "app must handle errors gracefully" [cite: 60]
    st.error("Impossible de charger les données. Veuillez vérifier les symboles ou la clé API.")