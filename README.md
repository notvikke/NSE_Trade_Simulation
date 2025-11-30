# NSE Trade Simulation 🚀

An **AI-powered stock trading simulation bot** for the Indian NSE market. Uses **Google Gemini AI** to make intelligent trading decisions based on technical analysis, with accurate Zerodha fee calculations.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![React](https://img.shields.io/badge/React-18+-61DAFB.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## ✨ Features

- 🤖 **AI-Powered Trading**: Uses Google Gemini Flash for intelligent decision-making
- 📊 **Real-time Market Data**: Live NSE stock data via Yahoo Finance
- 💰 **Accurate Fee Calculation**: Complete Zerodha fee structure (Brokerage, STT, GST, etc.)
- 📈 **Technical Analysis**: RSI, MACD, EMA indicators
- 🎯 **Mean Reversion Strategy**: Aggressive intraday trading (30-60 min holds)
- 🔄 **Portfolio Rotation**: Smart position management (max 7 stocks)
- 📱 **Real-time Dashboard**: Beautiful React UI with live updates
- 📝 **Detailed Logs**: Every decision explained with AI reasoning
- 🛡️ **Risk Management**: Hard stop-loss at -1.5%

## 🏗️ Architecture

### Backend (Python + Flask)
- **Framework**: Flask with CORS
- **Scheduler**: APScheduler (5-minute scans)
- **AI**: Google Gemini Flash API
- **Data Source**: Yahoo Finance (yfinance)

### Frontend (React + TypeScript)
- **Framework**: Vite + React + TypeScript
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **Features**: Real-time dashboard, trade history, AI logs

## 📁 Project Structure

```
NSE_Trade_Simulation/
├── app.py                      # Flask server entry point
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── simulation_state.json       # Persistent state (auto-generated)
│
├── backend/
│   └── core/
│       ├── market.py          # Market data & technical indicators
│       ├── fees.py            # Zerodha fee calculator
│       ├── llm.py             # Gemini AI integration
│       ├── simulation.py      # Trading simulation engine
│       ├── strategy.py        # Main trading logic
│       ├── recorder.py        # Market data logging
│       └── market_context.py  # Temporal & sentiment analysis
│
└── frontend/
    ├── src/
    │   ├── App.tsx            # Main React component
    │   ├── Report.tsx         # Daily report page
    │   └── main.tsx           # React entry point
    ├── package.json
    └── vite.config.ts
```

## 🚀 Getting Started

### Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **Google Gemini API Key** ([Get one here](https://makersuite.google.com/app/apikey))

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/NSE_Trade_Simulation.git
cd NSE_Trade_Simulation
```

### 2. Set Up Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your Gemini API key
# GEMINI_API_KEY=your_api_key_here
```

### 3. Start the Backend
```bash
# Install Python dependencies
pip install -r requirements.txt

# Start the Flask server
python app.py
```
Backend runs on `http://127.0.0.1:5000`

### 4. Start the Frontend
Open a **new terminal** window:
```bash
cd frontend

# Install Node dependencies
npm install

# Start the development server
npm run dev
```
Frontend runs on `http://localhost:5173`

## 📊 Trading Strategy

### Mean Reversion Approach
- **BUY (LONG)**: RSI < 30 → Oversold, expecting 1-2% bounce UP
- **SHORT**: RSI > 70 → Overbought, expecting 1-2% drop DOWN
- **SELL**: Exit when RSI normalizes (40-60) or target reached
- **HOLD**: Only if position < 30 min old and showing reversal signs

### Risk Management
- **Starting Capital**: ₹50,000
- **Position Size**: ₹10,000 per trade
- **Max Positions**: 7 stocks simultaneously
- **Stop Loss**: -1.5% (automatic)
- **Hold Time**: 30-60 minutes (intraday)

### Market Context
- Adjusts aggression based on time-of-day patterns
- Considers day-of-week effects
- Monitors market sentiment

## 🔐 Security

**IMPORTANT**: Never commit your `.env` file!

- API keys are stored in `.env` (gitignored)
- Use `.env.example` as a template
- The code uses `python-dotenv` to load environment variables securely

## 📈 API Endpoints

- `GET /api/status` - Current portfolio & capital
- `POST /api/scan` - Trigger manual market scan
- `POST /api/reset` - Reset simulation
- `GET /api/daily-report` - Generate AI-powered daily report

## 🛠️ Configuration

### Watchlist (90+ NSE Stocks)
Located in `backend/core/market.py`:
- Nifty 50 stocks
- Nifty Next 50 stocks
- High-volume F&O stocks

### AI Rate Limits
Configured in `backend/core/llm.py`:
- Daily limit: 1000 API calls
- Throttle: 10 seconds between calls
- Batch mode: Analyze multiple stocks per call

## 📝 Fee Structure (Zerodha)

All calculations include:
- **Brokerage**: ₹20 or 0.03% (whichever is lower)
- **STT**: 0.025% (intraday sell) / 0.1% (delivery both sides)
- **Transaction Charges**: 0.00325%
- **GST**: 18% on brokerage + transaction charges
- **Stamp Duty**: 0.003% on buy
- **SEBI Charges**: ₹10 per crore
- **DP Charges**: ₹15.34 (delivery only)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🛡️ Disclaimer

This is a **simulation tool for educational purposes only**. No real money is involved. Past performance does not guarantee future results. Always do your own research before making investment decisions.

## 📞 Support

For issues or questions, please open an issue on GitHub.

---

**Built with ❤️ for the Indian trading community**
