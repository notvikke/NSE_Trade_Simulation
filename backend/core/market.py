import requests
import time
from datetime import datetime

class MarketEngine:
    def __init__(self):
        # Nifty 50 + Nifty Next 50 + Liquid F&O Stocks
        self.watchlist = [
            # Nifty 50
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS", "BHARTIARTL.NS",
            "ITC.NS", "SBIN.NS", "LICI.NS", "HINDUNILVR.NS", "LT.NS", "BAJFINANCE.NS",
            "HCLTECH.NS", "MARUTI.NS", "SUNPHARMA.NS", "ADANIENT.NS", "TATAMOTORS.NS",
            "NTPC.NS", "ULTRACEMCO.NS", "AXISBANK.NS", "TITAN.NS", "ONGC.NS", "ADANIPORTS.NS",
            "M&M.NS", "POWERGRID.NS", "TATASTEEL.NS", "JSWSTEEL.NS", "BAJAJFINSV.NS",
            "COALINDIA.NS", "TECHM.NS", "ADANIGREEN.NS", "ADANIPOWER.NS", "BPCL.NS",
            "EICHERMOT.NS", "WIPRO.NS", "HINDALCO.NS", "SIEMENS.NS", "HAL.NS", "DLF.NS",
            "VARUN.NS", "BEL.NS", "VBL.NS", "ZOMATO.NS", "TRENT.NS", "JIOFIN.NS",
            
            # Nifty Next 50 / High Momentum
            "ABB.NS", "AMBUJACEM.NS", "BANKBARODA.NS", "BHEL.NS", "BOSCHLTD.NS", "CANBK.NS",
            "CHOLAFIN.NS", "COLPAL.NS", "DABUR.NS", "DMART.NS", "GAIL.NS", "GODREJCP.NS",
            "HAVELLS.NS", "HDFCAMC.NS", "HINDPETRO.NS", "INDIGO.NS", "INDUSINDBK.NS",
            "INDUSTOWER.NS", "IOC.NS", "IRCTC.NS", "JINDALSTEL.NS", "MARICO.NS",
            "MCDOWELL-N.NS", "MOTHERSON.NS", "NAUKRI.NS", "PIDILITIND.NS", "PNB.NS",
            "PFC.NS", "RECLTD.NS", "SBICARD.NS", "SHREECEM.NS", "SRF.NS", "TORNTPHARM.NS",
            "TVSMOTOR.NS", "VEDL.NS", "POLYCAB.NS", "OFSS.NS", "PERSISTENT.NS"
        ]
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def get_live_data(self, symbol):
        """Fetches live price using Yahoo Finance API"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
            resp = requests.get(url, headers=self.headers)
            data = resp.json()
            price = data['chart']['result'][0]['meta']['regularMarketPrice']
            return price
        except Exception as e:
            print(f"Error fetching live data for {symbol}: {e}")
            return None

    def calculate_ema(self, prices, span):
        """Calculates EMA for a list of prices"""
        if not prices: return 0
        k = 2 / (span + 1)
        ema = prices[0]
        for price in prices[1:]:
            ema = (price * k) + (ema * (1 - k))
        return ema

    def calculate_rsi(self, prices, period=14):
        """Calculates RSI for a list of prices"""
        if len(prices) < period + 1: return 50
        
        gains = []
        losses = []
        
        for i in range(1, len(prices)):
            delta = prices[i] - prices[i-1]
            if delta > 0:
                gains.append(delta)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(delta))
                
        # Initial Average
        avg_gain = sum(gains[:period]) / period
        avg_loss = sum(losses[:period]) / period
        
        # Smooth
        for i in range(period, len(prices) - 1):
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period
            
        if avg_loss == 0: return 100
        rs = avg_gain / avg_loss
        return 100 - (100 / (1 + rs))

    def calculate_macd(self, prices, fast=12, slow=26, signal=9):
        """Calculates MACD"""
        if len(prices) < slow: return 0, 0
        
        # We need series of EMAs to calculate Signal line
        # This is a simplified approximation for the simulation
        ema_fast = self.calculate_ema(prices, fast)
        ema_slow = self.calculate_ema(prices, slow)
        macd_line = ema_fast - ema_slow
        
        # For a proper signal line we need history of MACD lines
        # Here we'll just return the current MACD and a dummy signal for simplicity
        # or compare against previous MACD to determine trend
        return macd_line, macd_line * 0.9 # Dummy signal

    def analyze_stock(self, symbol):
        """
        Fetches history and calculates indicators using Pure Python
        """
        try:
            # Fetch 1 month of 15m data
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=15m&range=1mo"
            resp = requests.get(url, headers=self.headers)
            data = resp.json()
            
            # Validation: Check if data exists
            if 'chart' not in data or 'result' not in data['chart'] or not data['chart']['result']:
                # print(f"No data found for {symbol}")
                return None
                
            result = data['chart']['result'][0]
            
            if 'indicators' not in result or 'quote' not in result['indicators']:
                return None
                
            quotes = result['indicators']['quote'][0]
            
            if 'close' not in quotes or 'volume' not in quotes:
                return None
                
            closes = quotes['close']
            volumes = quotes.get('volume', [])
            
            # Filter None values (Yahoo sometimes returns nulls in the list)
            clean_closes = [c for c in closes if c is not None]
            
            if not clean_closes or len(clean_closes) < 50: # Need enough data for indicators
                return None
            
            current_price = clean_closes[-1]
            
            # Indicators
            rsi = self.calculate_rsi(clean_closes)
            macd, signal = self.calculate_macd(clean_closes)
            ema_50 = self.calculate_ema(clean_closes, 50)
            ema_200 = self.calculate_ema(clean_closes, 200)
            
            return {
                "symbol": symbol,
                "current_price": current_price,
                "rsi": rsi,
                "macd": macd,
                "macd_signal": signal,
                "ema_50": ema_50,
                "ema_200": ema_200,
                "volume": volumes[-1] if volumes else 0
            }
        except Exception as e:
            print(f"Analysis failed for {symbol}: {e}")
            return None
