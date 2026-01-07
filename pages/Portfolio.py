import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# IMPORTING the class from utils.py
from utils import FinnhubFetcher 

# 1. Automatic Refresh (every 5 minutes)
st_autorefresh(interval=300000, key="datarefresh")

# 2. Page Configuration
st.set_page_config(
    page_title="Quant B - Multi-Asset Portfolio Analysis",
    layout="wide"
)

# ==========================================
# CLASSES AND LOGICAL FUNCTIONS
# ==========================================

class PortfolioManager:
    def __init__(self, assets, weights, data_fetcher):
        self.assets = assets
        self.weights = weights
        self.fetcher = data_fetcher
        self.data = pd.DataFrame()

    def load_data(self):
        """Loads real-world data for all selected assets"""
        temp_data = {}
        for asset in self.assets:
            # Retrieves approximately 252 trading days for history
            df = self.fetcher.get_historical_data(asset, days=252)
            if not df.empty:
                temp_data[asset] = df.set_index('date')['price']
        self.data = pd.DataFrame(temp_data).dropna()

    def get_portfolio_performance_with_strategy(self, initial_capital, freq, rule):
        """Calculates portfolio value over time applying rebalancing and allocation rules"""
        returns = self.data.pct_change().dropna()
        n_days = len(returns)
        
        # Mapping frequencies to trading days (approx.)
        freq_map = {
            "Monthly": 21, 
            "Quarterly": 63, 
            "Yearly": 252, 
            "No rebalancing": n_days + 1
        }
        step = freq_map.get(freq, n_days + 1)
        
        portfolio_values = []
        current_weights = self.weights.copy()
        cash = initial_capital
        
        for i in range(len(returns)):
            # Daily return calculation
            day_return = (returns.iloc[i] * current_weights).sum()
            cash *= (1 + day_return)
            
            # 1. Rebalancing Rule
            if (i + 1) % step == 0:
                current_weights = self.weights.copy()
                
            # 2. Allocation Rule (Stop-loss)
            if rule == "Portfolio Stop-Loss (-10%)":
                if (cash / initial_capital) - 1 < -0.10:
                    current_weights = np.zeros(len(self.weights)) # Exit the market
            
            portfolio_values.append(cash)
            
        return pd.Series(portfolio_values, index=returns.index)

def calculate_portfolio_metrics(portfolio_returns):
    """Calculates key performance indicators for the portfolio"""
    total_return = (portfolio_returns.iloc[-1] / portfolio_returns.iloc[0] - 1) * 100
    daily_returns = portfolio_returns.pct_change().dropna()
    mean_return = daily_returns.mean()
    std_return = daily_returns.std()
    
    # Annualized Sharpe Ratio (assuming 252 trading days)
    sharpe_ratio = (mean_return / std_return) * np.sqrt(252) if std_return != 0 else 0
    
    # Maximum Drawdown calculation
    cummax = portfolio_returns.cummax()
    drawdown = (portfolio_returns - cummax) / cummax
    max_drawdown = drawdown.min() * 100
    
    # Annualized Volatility
    volatility = std_return * np.sqrt(252) * 100
    
    return {
        'total_return': total_return,
        'sharpe_ratio': sharpe_ratio,
        'max_drawdown': max_drawdown,
        'volatility': volatility
    }

# ==========================================
# INITIALIZATION AND SIDEBAR
# ==========================================

st.title("Quant B - Multi-Asset Portfolio Module")
st.markdown("---")

# Fetcher initialization
api_key = st.secrets["FINNHUB_API_KEY"]
fetcher = FinnhubFetcher(api_key)

st.sidebar.header("⚙️ Configuration")

# Available assets list
available_tickers = [
    "AAPL", "MSFT", "NVDA", "TSLA",  # US Tech
    "MC.PA", "OR.PA",                # French Luxury (LVMH, L'Oréal)
    "GC=F",                          # Gold Futures
    "BINANCE:BTCUSDT", "BINANCE:ETHUSDT", # Crypto
    "FX:EURUSD"                      # Forex
]

selected_assets = st.sidebar.multiselect(
    "Portfolio Assets (min 3)",
    options=available_tickers,
    default=["AAPL", "MSFT", "NVDA"]
)

if len(selected_assets) < 3:
    st.error("⚠️ Please select at least 3 assets.")
    st.stop()

# Investment Technique Selection
allocation_method = st.sidebar.radio(
    "Allocation Method",
    ["Equal Weight", "Custom Weights"]
)

initial_capital = st.sidebar.number_input("Initial Capital (€)", value=10000, step=1000)

st.sidebar.markdown("---")
st.sidebar.subheader("🎯 Strategy Parameters")

# Rebalancing Frequency (Required Feature)
rebalance_freq = st.sidebar.selectbox(
    "Rebalancing Frequency",
    ["No rebalancing", "Monthly", "Quarterly", "Yearly"],
    index=0
)

# Allocation Rule (Required Feature)
allocation_rule = st.sidebar.selectbox(
    "Allocation Rule",
    ["None (Fixed weights)", "Portfolio Stop-Loss (-10%)"],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.subheader("Asset Weights")

n_assets = len(selected_assets)
weights = []

if allocation_method == "Equal Weight":
    weights = np.array([1.0 / n_assets] * n_assets)
    for asset in selected_assets:
        st.sidebar.text(f"✅ {asset}: {100/n_assets:.1f}%")
else:
    raw_weights = []
    for asset in selected_assets:
        w = st.sidebar.slider(f"Weight {asset}", 0.0, 1.0, 1.0/n_assets, key=f"slider_{asset}")
        raw_weights.append(w)
    
    # Normalization logic
    total_raw = sum(raw_weights)
    weights = np.array(raw_weights) / total_raw if total_raw > 0 else np.array([1.0 / n_assets] * n_assets)

    # Displaying normalized weights for user transparency
    st.sidebar.markdown("---")
    st.sidebar.write("📊 **Actual Allocation (Normalized)**")
    
    weight_df = pd.DataFrame({
        "Asset": selected_assets,
        "Weight (%)": [f"{w*100:.1f}%" for w in weights]
    })
    st.sidebar.table(weight_df)

# ==========================================
# CALCULATIONS AND DISPLAY
# ==========================================

# Instantiating the manager with selected assets and weights
port_manager = PortfolioManager(selected_assets, weights, fetcher)

with st.spinner('Analyzing portfolio data...'):
    port_manager.load_data()

if not port_manager.data.empty:
    portfolio_value = port_manager.get_portfolio_performance_with_strategy(initial_capital, rebalance_freq, allocation_rule)
    metrics = calculate_portfolio_metrics(portfolio_value)
    
    # 1. METRICS DASHBOARD
    st.subheader("📊 Multi-Asset Portfolio Performance")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Final Capital", f"€{portfolio_value.iloc[-1]:,.2f}")
    c2.metric("Sharpe Ratio", f"{metrics['sharpe_ratio']:.2f}")
    c3.metric("Ann. Volatility", f"{metrics['volatility']:.2f}%")
    c4.metric("Max Drawdown", f"{metrics['max_drawdown']:.2f}%")

    # 2. PERFORMANCE CHART
    st.subheader("📈 Value Evolution")
    df_norm = (port_manager.data / port_manager.data.iloc[0]) * initial_capital
    fig = go.Figure()
    for asset in selected_assets:
        fig.add_trace(go.Scatter(x=df_norm.index, y=df_norm[asset], name=f"{asset} (Norm.)", line=dict(dash='dot')))
    fig.add_trace(go.Scatter(x=portfolio_value.index, y=portfolio_value, name="PORTFOLIO", line=dict(width=3, color='darkred')))
    
    fig.update_layout(hovermode='x unified', plot_bgcolor='white')
    st.plotly_chart(fig, use_container_width=True)

    # 3. DETAILED ANALYSIS
    st.markdown("---")
    st.subheader("📋 Detailed Analysis")
    
    col_a, col_b = st.columns(2)
    
    with col_a:
        # Correlation Matrix
        st.write("### 🎲 Correlation Matrix")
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
        # Asset Allocation Chart
        st.write("### 🍰 Portfolio Allocation")
        fig_pie = px.pie(
            values=weights, 
            names=selected_assets, 
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_layout(margin=dict(t=20, b=20, l=0, r=0), height=300)
        st.plotly_chart(fig_pie, use_container_width=True)

        # Diversification Effect Analysis
        st.write("### 💼 Diversification")
        daily_ret = port_manager.data.pct_change().dropna()
        
        # Actual portfolio volatility (considering correlations)
        port_vol = daily_ret.dot(weights).std() * np.sqrt(252)
        
        # Theoretical volatility without diversification (weighted sum of individual volatilities)
        weighted_vol = (daily_ret.std() * weights).sum() * np.sqrt(252)
        
        diff_vol = weighted_vol - port_vol
        
        st.info(f"""
        **Risk Analysis:**
        * Portfolio Volatility: `{port_vol*100:.2f}%`
        * Volatility reduction due to diversification: **`{diff_vol*100:.2f}%`**
        """)

else:
    # Error handling for empty data
    st.error("Unable to load data. Please check asset symbols or API configuration.")