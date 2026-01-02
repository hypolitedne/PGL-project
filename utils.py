import requests
import pandas as pd
import time

class FinnhubFetcher:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://finnhub.io/api/v1"

    def get_quote(self, symbol):
        """Récupère le prix actuel (Real-time)"""
        url = f"{self.base_url}/quote?symbol={symbol}&token={self.api_key}"
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Erreur API pour {symbol}")
            return None

    def get_historical_data(self, symbol, resolution='D', days=30):
        """Récupère l'historique pour les graphiques et calculs"""
        end = int(time.time())
        start = end - (days * 24 * 3600)
        url = f"{self.base_url}/stock/candle?symbol={symbol}&resolution={resolution}&from={start}&to={end}&token={self.api_key}"
        
        response = requests.get(url)
        if response.status_code == 200 and response.json().get('s') == 'ok':
            data = response.json()
            df = pd.DataFrame({
                'date': pd.to_datetime(data['t'], unit='s'),
                'price': data['c']
            })
            return df
        return pd.DataFrame()