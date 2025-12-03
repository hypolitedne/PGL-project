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