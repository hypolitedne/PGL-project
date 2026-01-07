import streamlit as st
import pandas as pd
import yfinance as yf
from datetime import datetime
import pytz
from utils import FinnhubFetcher

# 1. Page Configuration
st.set_page_config(page_title="Quant Portfolio Manager", layout="wide")

# Custom CSS to create the rectangle effect
st.markdown("""
    <style>
    .clock-container {
        border: 2px solid #4f8bf9;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        background-color: #0e1117;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.5);
    }
    </style>
    """, unsafe_allow_html=True)

st.title("📊 Portfolio Management Tool")
st.markdown("### Developed by Romain DANNEELS and Hypolite DANIEL")
st.markdown("---")

# ==========================================
# WORLD CLOCKS SECTION (Styled Rectangles)
# ==========================================
st.subheader("🌍 Market Trading Hours")

def get_time_in_timezone(tz_name):
    tz = pytz.timezone(tz_name)
    return datetime.now(tz).strftime("%H:%M:%S")

# Creating three distinct columns
clock_col1, clock_col2, clock_col3 = st.columns(3)

with clock_col1:
    with st.container(border=True): # Built-in Streamlit border for the rectangle look
        st.metric("Paris (CET)", get_time_in_timezone("Europe/Paris"))

with clock_col2:
    with st.container(border=True):
        st.metric("London (GMT)", get_time_in_timezone("Europe/London"))

with clock_col3:
    with st.container(border=True):
        st.metric("New York (EST)", get_time_in_timezone("America/New_York"))

st.markdown("---")

# ==========================================
# MARKET MOVERS SECTION (Daily Variations)
# ==========================================
st.subheader("🚀 Daily Market Movers")

# Watchlist tickers
ticker_list = ["AAPL", "MSFT", "NVDA", "TSLA", "MC.PA", "GC=F", "BTC-USD", "EURUSD=X"]

@st.cache_data(ttl=300)
def get_daily_movers(tickers):
    data = []
    for t in tickers:
        try:
            stock = yf.Ticker(t)
            hist = stock.history(period="2d")
            if len(hist) >= 2:
                prev_close = hist['Close'].iloc[-2]
                curr_price = hist['Close'].iloc[-1]
                variation = ((curr_price - prev_close) / prev_close) * 100
                data.append({"Ticker": t, "Price": curr_price, "Variation (%)": variation})
        except:
            continue
    return pd.DataFrame(data)

with st.spinner("Fetching market variations..."):
    df_movers = get_daily_movers(ticker_list)

if not df_movers.empty:
    df_sorted = df_movers.sort_values(by="Variation (%)", ascending=False)
    best = df_sorted.iloc[0]
    worst = df_sorted.iloc[-1]
    
    m1, m2 = st.columns(2)
    with m1:
        st.success(f"**Top Gainer:** {best['Ticker']}")
        st.metric(label=f"{best['Ticker']} Price", value=f"{best['Price']:.2f}", delta=f"{best['Variation (%)']:.2f}%")
        
    with m2:
        st.error(f"**Top Laggard:** {worst['Ticker']}")
        st.metric(label=f"{worst['Ticker']} Price", value=f"{worst['Price']:.2f}", delta=f"{worst['Variation (%)']:.2f}%")

    st.markdown("### All Watchlist Assets")
    st.dataframe(df_sorted.set_index("Ticker"), use_container_width=True)

else:
    st.warning("Could not load market data at the moment.")

st.sidebar.info("Navigate to the **Assets** page to see detailed informations on the assets or the **Portfolio** page to manage your assets.")