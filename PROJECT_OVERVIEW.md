# Trade Bot - Project Overview

## 📋 Summary
This is an **AI-powered stock trading simulation bot** for the Indian NSE market. It uses **Google Gemini AI** (currently) to make trading decisions based on technical analysis. The bot runs automated scans every 5 minutes, analyzes stocks from a watchlist of ~90 NSE stocks, and executes simulated trades with accurate Zerodha fee calculations.

**Current Status**: Built with Gemini 3 Flash, but you've exceeded the quota and want to switch to **Claude Sonnet**.

---

## 🏗️ Architecture

### **Backend** (Python + Flask)
- **Framework**: Flask with CORS enabled
- **Scheduler**: APScheduler (runs market scans every 5 minutes)
- **AI Provider**: Google Gemini Flash (needs to be replaced with Claude Sonnet)

### **Frontend** (React + TypeScript)
- **Framework**: Vite + React + TypeScript
- **Styling**: Tailwind CSS
- **Features**: Real-time dashboard showing portfolio, trades, and AI decision logs

---

## 📁 Project Structure

```
Trade bot/
├── app.py                      # Flask server entry point
├── requirements.txt            # Python dependencies
├── simulation_state.json       # Persistent state (capital, positions, trades)
│
├── backend/
│   ├── core/
│   │   ├── market.py          # Market data fetching (Yahoo Finance)
│   │   ├── fees.py            # Zerodha fee calculator
│   │   ├── llm.py             # **GEMINI AI INTEGRATION** (needs replacement)
│   │   ├── simulation.py      # Trading simulation engine
│   │   ├── strategy.py        # Main trading logic & decision flow
│   │   └── recorder.py        # Market data logging
│   │
│   └── api/                   # (Empty, not used)
│
└── frontend/
    ├── src/
    │   ├── App.tsx            # Main React component
    │   └── main.tsx           # React entry point
    ├── package.json
    └── vite.config.ts
```

---

## 🔑 Key Components

### 1. **Market Engine** (`market.py`)
- **Watchlist**: 90+ NSE stocks (Nifty 50 + Nifty Next 50 + high-volume F&O stocks)
- **Data Source**: Yahoo Finance API (free, no authentication)
- **Indicators Calculated**:
  - RSI (14-period)
  - MACD (12, 26, 9)
  - EMA (50, 200)
  - Volume

### 2. **LLM Integration** (`llm.py`) ⚠️ **NEEDS REPLACEMENT**
- **Current Provider**: Google Gemini Flash
- **API Key**: Hardcoded in line 10 (you'll need to remove this)
- **Rate Limiting**: 
  - 10-second throttle between API calls
  - Daily limit of 1000 requests
- **Decision Flow**:
  - Receives technical data (RSI, MACD, EMA, price)
  - Returns JSON: `{"action": "BUY/SELL/HOLD", "reasoning": "...", "confidence": "..."}`
- **Batch Mode**: Can analyze multiple stocks in a single API call to save quota

### 3. **Trading Strategy** (`strategy.py`)
- **Scan Cycle** (every 5 minutes):
  1. Fetch data for all 90+ stocks
  2. Filter candidates based on RSI extremes (<40 or >60)
  3. Send top 5 candidates + existing positions to AI
  4. Execute AI decisions (SELL first, then BUY)
  
- **Risk Management**:
  - **Hard Stop Loss**: Auto-sell if position drops 1.5% (line 106)
  - **Max Positions**: 7 stocks at a time
  - **Position Sizing**: ₹10,000 per trade

- **Trading Style**: Aggressive mean reversion (buy oversold, sell overbought)

### 4. **Simulation Engine** (`simulation.py`)
- **Starting Capital**: ₹50,000
- **State Persistence**: Saves to `simulation_state.json`
- **Tracks**:
  - Available capital
  - Open positions (symbol, qty, avg price, entry time)
  - Trade history (closed trades with P&L)
  - Decision logs (all AI reasoning)

### 5. **Fee Calculator** (`fees.py`)
- **Broker**: Zerodha
- **Fees Included**:
  - Brokerage (₹20 or 0.03% per order)
  - STT (0.025% on sell for intraday, 0.1% both sides for delivery)
  - Transaction charges (0.00325%)
  - GST (18%)
  - Stamp duty (0.003% on buy)
  - SEBI charges (₹10/crore)
  - DP charges (₹15.34 for delivery)

---

## 🔄 How It Works (Flow)

1. **Scheduler** triggers `strategy.run_analysis_cycle()` every 5 minutes
2. **Market Engine** fetches live data for all watchlist stocks
3. **Strategy** filters stocks with extreme RSI values
4. **LLM** (Gemini → needs to be Sonnet) analyzes top candidates
5. **Simulation Engine** executes trades and updates state
6. **Frontend** polls `/api/status` to display real-time dashboard

---

## 🔧 What Needs to Change (Gemini → Sonnet)

### **File to Modify**: `backend/core/llm.py`

#### Current Implementation (Gemini):
```python
import google.generativeai as genai
import os
from dotenv import load_dotenv

class GeminiTrader:
    def __init__(self, simulation_engine):
        load_dotenv()
        self.api_key = os.getenv("GEMINI_API_KEY")  # Loaded from .env file
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-flash-latest')
    
    def get_decision(self, symbol, data):
        # Sends prompt to Gemini
        response = self.model.generate_content(prompt)
        return json.loads(response.text)
    
    def get_batch_decisions(self, candidates):
        # Batch analysis (multiple stocks in one call)
        response = self.model.generate_content(batch_prompt)
        return results_dict
```

#### What You Need:
1. **Replace Gemini SDK** with Anthropic SDK (Claude)
2. **Update API calls** to use Claude's message format
3. **Keep the same interface** (`get_decision()` and `get_batch_decisions()`)
4. **Maintain rate limiting** (adjust for Claude's limits)

---

## 📊 Current Trading Logic (AI Prompt)

The AI is instructed to be an **aggressive mean reversion trader**:

- **BUY Signal**: RSI < 35 (oversold, expecting bounce)
- **SELL Signal**: RSI > 65 (overbought, expecting correction)
- **HOLD**: RSI between 40-60 (no extreme)

**Key Instruction**: "Ignore trends, focus on short-term reversals"

---

## 🚀 Running the Project

### Backend:
```bash
pip install -r requirements.txt
python app.py
# Runs on http://127.0.0.1:5000
```

### Frontend:
```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:5173
```

---

## 📝 Dependencies

### Python (`requirements.txt`):
```
flask==3.0.0
flask-cors==4.0.0
apscheduler==3.10.4
requests==2.31.0
google-generativeai==0.3.2  # ← REMOVE THIS
```

**After switching to Sonnet, add**:
```
anthropic==0.X.X  # Claude SDK
```

---

## 🎯 Migration Checklist

- [ ] Install Anthropic SDK: `pip install anthropic`
- [ ] Remove `google-generativeai` from requirements.txt
- [ ] Rewrite `backend/core/llm.py`:
  - [ ] Replace `GeminiTrader` class with `ClaudeTrader`
  - [ ] Update `get_decision()` to use Claude API
  - [ ] Update `get_batch_decisions()` for batch analysis
  - [ ] Adjust rate limiting for Claude's quotas
- [ ] Update `strategy.py` import (line 4):
  - Change `from .llm import GeminiTrader` → `from .llm import ClaudeTrader`
- [ ] Test with a manual scan: `POST /api/scan`
- [ ] Monitor logs to ensure AI decisions appear

---

## 🔐 Security Note

**API Key Management**: The project now uses environment variables for API keys.

1. **Configuration**: API keys are stored in `.env` file (which is gitignored)
2. **Usage**: Code loads keys using `python-dotenv`
   ```python
   from dotenv import load_dotenv
   import os
   
   load_dotenv()
   api_key = os.getenv("GEMINI_API_KEY")
   ```
3. **Setup**: Copy `.env.example` to `.env` and add your API key
4. **Never commit** `.env` file to version control

---

## 📈 Current Performance Metrics

- **Initial Capital**: ₹50,000
- **Max Positions**: 7 stocks
- **Position Size**: ₹10,000 per trade
- **Stop Loss**: -1.5% (hard limit)
- **Scan Frequency**: Every 5 minutes
- **Watchlist Size**: 90+ NSE stocks

---

## 🐛 Known Issues (from conversation history)

1. **AI Rate Limits**: Gemini quota exceeded (reason for migration)
2. **AI Decision Logs**: Sometimes don't appear on dashboard (check if logs are being saved)
3. **Stop Loss**: 1.5% hard stop loss is implemented (line 106 in `strategy.py`)

---

## 📞 Next Steps

1. **Review this document** to understand the full architecture
2. **Decide on Claude model**: 
   - `claude-3-5-sonnet-20241022` (recommended for quality)
   - `claude-3-haiku-20240307` (faster, cheaper)
3. **Get Anthropic API key** from console.anthropic.com
4. **I'll help you rewrite `llm.py`** to use Claude instead of Gemini

---

**Questions?** Let me know what you'd like to tackle first!
