# 📊 Multi-Asset Portfolio Management Tool

Developed as part of a Quantitative Finance and DevOps project by **Romain DANNEELS** and **Hypolite DANIEL**.

This tool provides a professional-grade dashboard for real-time portfolio analysis, risk management, and automated daily reporting. It is designed to run on a Linux VM and utilizes real-market data via the Yahoo Finance API.

## 🚀 Key Features

### 1. Market Dashboard (Homepage)
* **Global Trading Hours**: Real-time clocks for Paris (CET), London (GMT), and New York (EST).
* **Market Movers**: Automated tracking of the top gainers and laggards within a custom watchlist.
* **Live Data**: Dynamic updates of asset prices and daily variations.

### 2. Single Asset Analysis (Quant A Module)
* **Dynamic Asset Selection**: Analyze a wide range of assets including US & EU Stocks, Commodities (Gold), Forex, and Cryptocurrencies.
* **Algorithmic Trading Strategies**:
    * **Buy and Hold**: Benchmark strategy calculating returns from initial purchase.
    * **Momentum Strategy**: Implements a Trend-Following algorithm using Moving Averages to generate Buy/Sell signals.
* **Backtesting Engine**:
    * **Visual Comparison**: Interactive dual-axis charts comparing asset price vs. portfolio value.
    * **Performance Metrics**: Comparative table showing Total Return, Sharpe Ratio, Max Drawdown, and Volatility for both strategies.
* **Advanced Forecasting (Bonus)**:
    * **ARIMA Predictive Modeling**: Integrated Time-Series forecasting using the ARIMA model.
    * **Auto-Parameter Search**: Includes a grid-search algorithm to automatically find the best `(p, d, q)` parameters (minimizing AIC).
    * **Uncertainty Visualization**: Forecasts include 95% confidence intervals to visualize prediction risk.

### 2. Quantitative Portfolio Analysis (Quant B Module)
* **Multi-Asset Support**: Track a diversified portfolio including Stocks (US & EU), Forex, Crypto, and Commodities (Gold).
* **Dynamic Allocation**:
    * **Equal Weighting**: Automatic 1/N allocation.
    * **Custom Weights**: Interactive sliders with real-time weight normalization.
* **Advanced Backtesting Strategy**:
    * **Rebalancing Frequency**: Choose between Monthly, Quarterly, or Yearly rebalancing to maintain target allocations.
    * **Risk Rules**: Integrated "Portfolio Stop-Loss" logic (e.g., exiting to cash if the portfolio drops by 10%).
* **Risk Metrics**:
    * Annualized Volatility & Sharpe Ratio.
    * Maximum Drawdown tracking.
    * **Correlation Matrix**: Heatmap visualization of asset interdependencies.
    * **Diversification Effect**: Quantitative calculation of risk reduction achieved through diversification.

### 3. DevOps & Automation
* **Automated Refresh**: The dashboard automatically refreshes every 5 minutes to ensure data accuracy.
* **Daily Cron Reporting**: A Python script (`report.py`) runs every day at 20:00 via a Linux **Cron Job**, generating a performance summary saved in the `/reports` directory.
* **Secure Secrets Management**: API keys are handled securely via Streamlit Secrets and environment variables.

## 🛠 Tech Stack
* **Language**: Python 3.x
* **Framework**: Streamlit (Dashboard UI)
* **Data Sources**: Finnhub API, Yahoo Finance (yfinance)
* **Visualization**: Plotly (Interactive charts)
* **Deployment**: Linux VM (Ubuntu/Debian)

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YourUsername/PGL-project.git](https://github.com/YourUsername/PGL-project.git)
   cd PGL-project
