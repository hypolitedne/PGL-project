import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# Configuration de la page
st.set_page_config(
    page_title="Quant A - Single Asset Analysis",
    layout="wide"
)

# Titre principal
st.title("Quant A - Single Asset Analysis Module")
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

# Cette fonction permet de générer de la data aleatoirement 
# Cela va nous servir pour la phase de déceloppement du streamlit pour tester les visuels sans avoir connecter notre app à une API


# ========================
# SIDEBAR - CONTRÔLES
# ========================

st.sidebar.header("⚙️ Paramètres")

# Sélection de l'actif
asset = st.sidebar.selectbox(
    "Actif à analyser",
    ["ENGI.PA (Engie)", "BNP.PA (BNP Paribas)", "EUR/USD"]
)

# Période d'analyse
period = st.sidebar.selectbox(
    "Période d'analyse",
    ["1 mois (30 jours)", "3 mois (90 jours)", "6 mois (180 jours)", "1 an (252 jours)"],
    index=3
)

period_days = {
    "1 mois (30 jours)": 30,
    "3 mois (90 jours)": 90,
    "6 mois (180 jours)": 180,
    "1 an (252 jours)": 252
}[period]



# Sélection de la stratégie
st.sidebar.markdown("---")
st.sidebar.subheader("Stratégie de Trading")

strategy = st.sidebar.selectbox(
    "Choisir une stratégie",
    ["Buy and Hold", "Momentum"]
)

# Paramètres de la stratégie Momentum
if strategy == "Momentum":
    lookback_period = st.sidebar.slider(
        "Période de lookback (jours)",
        min_value=5,
        max_value=50,
        value=20,
        step=5
    )
else:
    lookback_period = 20

# Capital initial
initial_capital = st.sidebar.number_input(
    "Capital initial (€)",
    min_value=1000,
    max_value=1000000,
    value=10000,
    step=1000
)
