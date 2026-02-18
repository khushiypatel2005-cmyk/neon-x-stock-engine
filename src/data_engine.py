import yfinance as yf
import pandas as pd

def get_stock_data(ticker, period="1y", interval="1d"):
    """Fetches and processes stock data with indicators."""
    try:
        df = yf.download(ticker, period=period, interval=interval)
        if df.empty:
            return None
        
        # Technical Indicators
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        
        # RSI Calculation
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        return df
    except Exception:
        return None