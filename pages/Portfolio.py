import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px # Utilisé pour la matrice de corrélation
from streamlit_autorefresh import st_autorefresh

# Refresh toutes les 5 minutes (300 000 millisecondes)
st_autorefresh(interval=300000, key="datarefresh")

# Initialisation de l'API
fetcher = FinnhubFetcher(api_key=st.secrets["FINNHUB_API_KEY"])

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
            df = self.fetcher.get_historical_data(asset)
            if not df.empty:
                temp_data[asset] = df.set_index('date')['price']
        self.data = pd.DataFrame(temp_data).dropna()

    def get_portfolio_performance(self, initial_capital):
        """Calcule la valeur du portefeuille dans le temps"""
        returns = self.data.pct_change().dropna()
        # Calcul des rendements cumulés du portefeuille
        portfolio_returns = (returns * self.weights).sum(axis=1)
        portfolio_value = (1 + portfolio_returns).cumprod() * initial_capital
        return portfolio_value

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

# ========================
# SIDEBAR - CONTRÔLES (QUANT B)
# ========================

st.sidebar.header("⚙️ Paramètres du Portefeuille")

# Définition des actifs
asset_names = ["Asset X", "Asset Y", "Asset Z", "Asset W"]
selected_assets = st.sidebar.multiselect(
    "Choisir les actifs (min 3)",
    options=asset_names,
    default=asset_names[:3]
)

if len(selected_assets) < 3:
    st.warning("Veuillez sélectionner au moins 3 actifs pour l'analyse de portefeuille.")
    st.stop()

# Période d'analyse
period = st.sidebar.selectbox(
    "Période d'analyse",
    ["3 mois (90 jours)", "6 mois (180 jours)", "1 an (252 jours)"],
    index=2
)

period_days = {
    "3 mois (90 jours)": 90,
    "6 mois (180 jours)": 180,
    "1 an (252 jours)": 252
}[period]

# Capital initial
initial_capital = st.sidebar.number_input(
    "Capital initial (€)",
    min_value=1000,
    max_value=1000000,
    value=50000,
    step=5000
)

st.sidebar.markdown("---")
st.sidebar.subheader("Poids d'Allocation")

n_selected = len(selected_assets)
weights = []
total_weight = 0

# Sliders pour les poids d'allocation
for i, asset in enumerate(selected_assets):
    weight = st.sidebar.slider(
        f"Poids {asset}",
        min_value=0.0,
        max_value=1.0,
        value=1.0/n_selected,
        step=0.01,
        key=f"weight_{asset}"
    )
    weights.append(weight)
    total_weight += weight

# Normalisation des poids pour assurer la somme à 1
if total_weight > 0:
    weights = np.array(weights) / total_weight
else:
    weights = np.array([1.0/n_selected] * n_selected)
    
# Afficher les poids normalisés
st.sidebar.info(f"Poids normalisés: {', '.join([f'{w:.2f}' for w in weights])}. Somme: {weights.sum():.2f}")

# ========================
# GÉNÉRATION DES DONNÉES ET CALCULS
# ========================

# Générer les données pour les actifs sélectionnés
df_prices = generate_multi_asset_test_data(selected_assets, days=period_days)

# Calcul de la valeur du portefeuille
portfolio_value = calculate_portfolio_value(df_prices, weights, initial_capital)
portfolio_metrics = calculate_portfolio_metrics(portfolio_value)

# ========================
# MÉTRIQUES EN HAUT
# ========================

st.subheader("📊 Métriques Clés du Portefeuille")
col1, col2, col3, col4, col5 = st.columns(5)

# Valeur actuelle du portefeuille
with col1:
    st.metric(
        label="Capital Final",
        value=f"€{portfolio_value.iloc[-1]:,.2f}",
        delta=f"{(portfolio_value.iloc[-1] / portfolio_value.iloc[0] - 1)*100:+.2f}%"
    )

# Métriques de la stratégie
with col2:
    st.metric(
        label="Rendement Total",
        value=f"{portfolio_metrics['total_return']:.2f}%",
    )

with col3:
    st.metric(
        label="Sharpe Ratio",
        value=f"{portfolio_metrics['sharpe_ratio']:.2f}"
    )

with col4:
    st.metric(
        label="Volatilité",
        value=f"{portfolio_metrics['volatility']:.2f}%"
    )

with col5:
    st.metric(
        label="Max Drawdown",
        value=f"{portfolio_metrics['max_drawdown']:.2f}%",
        delta=f"{portfolio_metrics['max_drawdown']:.2f}%",
        delta_color="inverse"
    )

st.markdown("---")


# ========================
# GRAPHIQUE PRINCIPAL : ÉVOLUTION DU PORTEFEUILLE
# ========================

st.subheader("📈 Évolution du Portefeuille et des Actifs Composants")

# Normalisation des prix des actifs à la valeur de départ du portefeuille
df_normalized = (df_prices / df_prices.iloc[0]) * initial_capital

fig = go.Figure()

# Courbes des actifs individuels (normalisées)
for asset in selected_assets:
    fig.add_trace(go.Scatter(
        x=df_normalized.index,
        y=df_normalized[asset],
        name=f"Actif: {asset} (Norm.)",
        line=dict(dash='dot', width=1.5)
    ))

# Courbe de la performance du portefeuille (mise en évidence)
fig.add_trace(go.Scatter(
    x=portfolio_value.index,
    y=portfolio_value,
    name="Valeur du Portefeuille",
    line=dict(color='darkred', width=3),
    yaxis='y1' # Utiliser un seul axe Y pour la comparaison
))

fig.update_layout(
    height=550,
    xaxis_title="Date",
    yaxis_title="Valeur (€)",
    hovermode='x unified',
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    plot_bgcolor='white'
)

st.plotly_chart(fig, use_container_width=True)


# ========================
# ANALYSE DÉTAILLÉE DU PORTEFEUILLE
# ========================

st.markdown("---")
st.subheader("📋 Analyse Détaillée")

col_a, col_b = st.columns(2)

with col_a:
    st.markdown("### 🎲 Matrice de Corrélation")
    # Calcul de la matrice de corrélation
    correlation_matrix = df_prices.pct_change().corr()
    
    # Affichage avec Plotly Heatmap pour une meilleure visualisation
    fig_corr = px.imshow(
        correlation_matrix,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale='RdBu_r'
    )
    fig_corr.update_layout(height=400, margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_corr, use_container_width=True)

with col_b:
    st.markdown("### 💼 Statistiques du Portefeuille")
    
    # Calcul des rendements individuels annualisés
    annualized_returns = (df_prices.iloc[-1] / df_prices.iloc[0])**(252/period_days) - 1
    
    # Création du DataFrame d'analyse
    analysis_df = pd.DataFrame({
        'Actif': selected_assets,
        'Poids': [f'{w*100:.2f}%' for w in weights],
        'Rendement Annuel Est.': [f'{r*100:.2f}%' for r in annualized_returns],
        'Volatilité Annuelle': [
            f'{df_prices[a].pct_change().std() * np.sqrt(252) * 100:.2f}%' 
            for a in selected_assets
        ]
    }).set_index('Actif')

    st.dataframe(
        analysis_df,
        use_container_width=True
    )
    
    # Calcul de l'effet de diversification (exemple simple)
    # Volatilité du portefeuille
    daily_returns = df_prices.pct_change().dropna()
    port_vol = daily_returns.dot(weights).std() * np.sqrt(252)
    # Volatilité pondérée des actifs (non diversifiée)
    weighted_vols = daily_returns.std() * weights * np.sqrt(252)
    weighted_avg_vol = weighted_vols.sum()
    
    st.markdown("#### 🔗 Effet de Diversification")
    st.markdown(f"* **Volatilité Moyenne Pondérée (Non Diversifiée):** `{weighted_avg_vol*100:.2f}%`")
    st.markdown(f"* **Volatilité du Portefeuille (Réelle):** `{port_vol*100:.2f}%`")
    st.markdown(f"**Gain de Volatilité (Diversification):** `{(weighted_avg_vol - port_vol)*100:.2f}%`")