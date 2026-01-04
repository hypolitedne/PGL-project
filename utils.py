import streamlit as st
import pandas as pd
import yfinance as yf

class FinnhubFetcher: # On garde le nom pour ne pas casser ton code ailleurs
    def __init__(self, api_key):
        self.api_key = api_key

    def get_historical_data(self, symbol, days=252):
        """Récupère l'historique via Yahoo Finance (Gratuit et Illimité)"""
        try:
            # Conversion des tickers pour Yahoo Finance
            # Finnhub "FX:EURUSD" -> Yahoo "EURUSD=X"
            # Finnhub "BINANCE:BTCUSDT" -> Yahoo "BTC-USD"
            ticker_map = {
                "FX:EURUSD": "EURUSD=X",
                "BINANCE:BTCUSDT": "BTC-USD",
                "BINANCE:ETHUSDT": "ETH-USD",
                "GC=F": "GC=F",        # Or
                "MC.PA": "MC.PA",      # LVMH
                "OR.PA": "OR.PA",      # L'Oréal
                "NVDA": "NVDA"         # Nvidia
            }
            yf_symbol = ticker_map.get(symbol, symbol)
            
            # Téléchargement
            df = yf.download(yf_symbol, period=f"{days}d", interval="1d", progress=False)
            
            if not df.empty:
                # Nettoyage pour ton PortfolioManager
                df = df[['Close']].reset_index()
                df.columns = ['date', 'price']
                # Suppression des fuseaux horaires pour éviter les erreurs de calcul
                df['date'] = df['date'].dt.tz_localize(None)
                return df
            else:
                st.warning(f"Aucune donnée trouvée pour {yf_symbol}")
        except Exception as e:
            st.error(f"Erreur lors de la récupération de {symbol}: {e}")
        return pd.DataFrame()