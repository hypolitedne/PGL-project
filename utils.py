import streamlit as st
import pandas as pd
import yfinance as yf

class FinnhubFetcher: 
    """
    Fetcher class to handle data retrieval. 
    Kept the name FinnhubFetcher for compatibility with existing imports.
    Now uses Yahoo Finance as the primary source for reliable historical data.
    """
    def __init__(self, api_key):
        self.api_key = api_key

    def get_historical_data(self, symbol, days=252):
        """Retrieves historical price data via Yahoo Finance (Free and Unlimited)"""
        try:
            # Ticker conversion for Yahoo Finance compatibility
            # Maps Finnhub/Crypto formats to Yahoo Finance symbols
            ticker_map = {
                "FX:EURUSD": "EURUSD=X",
                "BINANCE:BTCUSDT": "BTC-USD",
                "BINANCE:ETHUSDT": "ETH-USD",
                "GC=F": "GC=F",        # Gold Futures
                "MC.PA": "MC.PA",      # LVMH
                "OR.PA": "OR.PA",      # L'Oréal
                "NVDA": "NVDA"         # Nvidia
            }
            yf_symbol = ticker_map.get(symbol, symbol)
            
            # Downloading data
            df = yf.download(yf_symbol, period=f"{days}d", interval="1d", progress=False)
            
            if not df.empty:
                # Data cleaning for PortfolioManager compatibility
                df = df[['Close']].reset_index()
                df.columns = ['date', 'price']
                
                # Removing timezones to prevent calculation errors
                df['date'] = df['date'].dt.tz_localize(None)
                return df
            else:
                st.warning(f"No data found for {yf_symbol}")
        except Exception as e:
            st.error(f"Error retrieving data for {symbol}: {e}")
            
        return pd.DataFrame()