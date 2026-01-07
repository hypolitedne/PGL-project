import os
import pandas as pd
from datetime import datetime
from utils import FinnhubFetcher
# Importing PortfolioManager class from your main file
# Note: Since PortfolioManager is in Portfolio.py, ensure no Streamlit code 
# executes during import (usually fine if it's just class/function definitions).
from pages.Portfolio import PortfolioManager, calculate_portfolio_metrics

def generate_daily_report():
    # 1. Configuration (Same assets as your dashboard)
    assets = ["AAPL", "MSFT", "NVDA", "GC=F", "FX:EURUSD"]
    weights = [0.2, 0.2, 0.2, 0.2, 0.2]
    initial_capital = 10000
    
    # API Key retrieval (via env variable or fallback string)
    # Environment variables are standard for Linux VM deployments
    api_key = os.getenv("FINNHUB_API_KEY", "YOUR_API_KEY_HERE") 
    fetcher = FinnhubFetcher(api_key)
    
    # 2. Calculations
    manager = PortfolioManager(assets, weights, fetcher)
    manager.load_data()
    
    if manager.data.empty:
        print(f"[{datetime.now()}] Error: Unable to retrieve data.")
        return

    # Using the strategy-enabled performance method
    portfolio_value = manager.get_portfolio_performance_with_strategy(
        initial_capital, "No rebalancing", "None (Fixed weights)"
    )
    metrics = calculate_portfolio_metrics(portfolio_value)
    
    # 3. Report Saving
    report_dir = "reports"
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        
    date_str = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"{report_dir}/report_{date_str}.txt"
    
    with open(filename, "w") as f:
        f.write(f"--- DAILY PORTFOLIO REPORT ({date_str}) ---\n")
        f.write(f"Final Capital: {portfolio_value.iloc[-1]:.2f} €\n")
        f.write(f"Total Return: {metrics['total_return']:.2f}%\n")
        f.write(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}\n")
        f.write(f"Volatility: {metrics['volatility']:.2f}%\n")
        f.write(f"Max Drawdown: {metrics['max_drawdown']:.2f}%\n")
        f.write("-" * 50)
    
    print(f"Report successfully generated: {filename}")

if __name__ == "__main__":
    generate_daily_report()