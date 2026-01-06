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