import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime, timedelta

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


# Place the button next to the input using columns
col1, col2 = st.columns([3,1])
with col1:
    ticker_input = st.text_input("Enter equity ticker:", "APPL", key="ticker_input")
with col2:
    show_data = st.button("Show Data")

# Fixed DataFrame for demonstration
sample_data = {
    "Ticker": [ticker_input],
    "Current Price": [123.45],
    "Volatility": [0.18],
    "Sharpe (Month)": [1.42],
    "Sharpe (Week)": [0.88],
    "Return 7d (%)": [2.3]
}
df = pd.DataFrame(sample_data)

# Display DataFrame on button click
if show_data and ticker_input:
    st.dataframe(df)

