# Complete Trading Strategy - System Overview

## 🎯 Core Strategy: Aggressive Intraday Mean Reversion

The bot is designed to catch **quick 1-2% reversals** in **30-60 minutes** by trading against extreme price movements in the Indian NSE market.

---

## 📊 Strategy Components

### 1. **Market Philosophy**
- **Type**: Contrarian / Mean Reversion
- **Direction**: Bi-directional (LONG and SHORT)
- **Timeframe**: Intraday (30-60 minute holds)
- **Target**: 1-2% per trade
- **Market**: Indian NSE (Nifty 50 + Next 50 + F&O stocks)

### 2. **Entry Signals**

#### BUY (LONG) Criteria:
- **RSI < 30** (severely oversold)
- Stock has dropped significantly and is due for a bounce UP
- Ignores trend - focuses purely on extreme oversold conditions
- Expects quick 1-2% bounce in next 30-60 minutes

#### SHORT Criteria:
- **RSI > 70** (severely overbought)
- Stock has rallied significantly and is due for a drop DOWN
- Ignores trend - focuses purely on extreme overbought conditions
- Expects quick 1-2% drop in next 30-60 minutes

#### AI Decision Process:
1. Local filter identifies stocks with RSI < 40 or > 60
2. Top 5 most extreme candidates sent to AI
3. AI evaluates if RSI is extreme enough (< 30 or > 70)
4. AI considers market context (time of day, day of week)
5. AI makes final BUY/SHORT/HOLD decision

---

## 🛡️ Risk Management

### 1. **Hard Stop Loss: -1.5%**
- **Automatic**: Triggers before AI is consulted
- **No exceptions**: Exits immediately if loss exceeds 1.5%
- **Applies to**: Both LONG and SHORT positions
- **Calculation**: 
  - LONG: `(current_price - entry_price) / entry_price`
  - SHORT: `(entry_price - current_price) / entry_price`

### 2. **Progressive Time-Based Exits**

#### After 15 minutes:
- Exit if losing > 0.3%
- **Logic**: "If not working in 15 min, cut it early"

#### After 30 minutes:
- Exit if profit < 0.3%
- **Logic**: "If barely profitable after 30 min, exit"

#### After 45 minutes:
- Exit if profit < 0.8%
- **Logic**: "If not hitting target after 45 min, position is stale"

### 3. **Quick Profit Taking: +1.2%**
- **Automatic**: Exits when profit reaches 1.2%
- **Logic**: "Lock in gains, don't be greedy"
- **Overrides**: AI decision (safety first)

### 4. **Position Limits**
- **Max Positions**: 7 simultaneous trades
- **Max Capital per Trade**: ₹10,000
- **Total Capital**: ₹50,000 (virtual)

---

## 🔄 Portfolio Rotation Strategy

### When Portfolio is FULL (7/7 positions):

**The Problem**: Can't buy new opportunities

**The Solution**: Intelligent position swapping

#### Rotation Criteria:
1. **Compare**: Current holdings vs new opportunities
2. **Identify Weak Holdings**: 
   - RSI normalized (40-60 range)
   - Stagnant (held >30 min with <0.5% gain)
   - Not moving as expected
3. **Identify Strong Opportunities**:
   - RSI < 25 (extremely oversold)
   - RSI > 75 (extremely overbought)
4. **Swap Decision**:
   - Only if new opportunity is **10+ RSI points** better
   - Factor in ~0.15% fees (need >0.5% edge)
   - AI makes final swap decision

#### Execution:
- **Pass 1**: SELL weak holdings (frees slots)
- **Pass 2**: BUY/SHORT strong opportunities (fills slots)
- **Result**: Portfolio constantly optimized for best setups

---

## ⏰ Market Context & Temporal Patterns

The AI receives time-based context to adjust its aggression:

### Daily Patterns (Intraday)

#### 9:15 AM - 10:30 AM: Morning Rally
- **Volume**: HIGH
- **Characteristics**: Strong directional moves, breakouts
- **Strategy**: **AGGRESSIVE** entries on extreme RSI
- **AI Instruction**: "High volume breakouts - be aggressive"

#### 10:30 AM - 12:00 PM: Mid-Morning
- **Volume**: MODERATE
- **Characteristics**: Trend continuation or pullback
- **Strategy**: Normal trading

#### 12:00 PM - 2:00 PM: Midday Lull
- **Volume**: LOW
- **Characteristics**: Choppy, sideways, low conviction
- **Strategy**: **AVOID NEW TRADES**
- **AI Instruction**: "Midday lull - manage existing only, no new entries"

#### 2:00 PM - 2:30 PM: Afternoon
- **Volume**: MODERATE
- **Characteristics**: Positioning for power hour
- **Strategy**: Look for setups aligning with morning trend

#### 2:30 PM - 3:30 PM: Power Hour
- **Volume**: VERY HIGH
- **Characteristics**: Settlement activity, strong moves
- **Strategy**: **QUICK EXITS** - don't hold overnight
- **AI Instruction**: "Power hour - take profits, exit before close"

### Weekly Patterns

#### Monday: Weekend Effect
- **Bias**: CAUTIOUS
- **Strategy**: Wait for clear direction, digest weekend news
- **AI Instruction**: "Monday - be cautious, avoid aggressive early entries"

#### Tuesday-Thursday: Normal Trading
- **Bias**: NEUTRAL
- **Strategy**: Follow technical signals

#### Friday: Weekend Position Closing
- **Bias**: PROFIT TAKING
- **Strategy**: Book gains early, avoid new longs late in day
- **AI Instruction**: "Friday afternoon - take profits, weekend risk-off"

### Monthly Patterns

#### Days 28-31 and 1-3: Turn of Month
- **Bias**: BULLISH
- **Strategy**: Favor long positions (institutional rebalancing)

#### January: January Effect
- **Bias**: BULLISH for small-caps
- **Strategy**: Look for oversold small-cap reversals

---

## 🤖 AI Decision-Making Process

### Input to AI (Batch Analysis):
```
1. Market Context:
   - Current time/day/month
   - Volume expectations
   - Risk-on/risk-off bias

2. Portfolio Status:
   - Positions: 7/7 (FULL)
   - Capital: ₹5,234 (LOW)

3. Current Holdings:
   - INFY.NS (LONG): Entry ₹1450, Current ₹1460, P&L +0.69%, RSI 42
   - TCS.NS (SHORT): Entry ₹3500, Current ₹3480, P&L +0.57%, RSI 58

4. New Opportunities:
   - RELIANCE.NS: Price ₹2450, RSI 24 (extremely oversold)
   - HDFC.NS: Price ₹1650, RSI 76 (extremely overbought)
```

### AI Output (JSON):
```json
[
  {
    "symbol": "INFY.NS",
    "action": "SELL",
    "reasoning": "RSI normalized to 42, mean reversion complete. Rotating to RELIANCE (RSI 24)"
  },
  {
    "symbol": "RELIANCE.NS",
    "action": "BUY",
    "reasoning": "RSI 24 extremely oversold, expecting 1-2% bounce. Better setup than INFY"
  },
  {
    "symbol": "HDFC.NS",
    "action": "SHORT",
    "reasoning": "RSI 76 extremely overbought, expecting 1-2% drop in power hour"
  }
]
```

---

## 📈 Execution Flow (Every 5 Minutes)

### Step 1: Market Hours Check
- ✅ Market open (9:15 AM - 3:30 PM IST, Mon-Fri)
- ❌ Market closed → Square off all positions

### Step 2: Data Collection
- Fetch live prices for 100+ stocks (Nifty 50 + Next 50 + F&O)
- Calculate RSI, MACD, EMA for each
- Record to CSV for analysis

### Step 3: Local Filtering
- **Priority 1**: All existing positions (always check)
- **Priority 2**: Stocks with RSI < 40 or > 60
- Sort by RSI extremeness
- Select top 5 new candidates

### Step 4: Pre-AI Risk Checks
For each existing position:
- ✅ **Stop Loss**: Exit if loss > 1.5%
- ✅ **Time-Based**: Exit if held too long without profit
- ✅ **Profit Target**: Exit if profit > 1.2%

### Step 5: Batch AI Analysis
- Get market context (time/day/month patterns)
- Send holdings + opportunities to AI in **ONE** batch request
- AI analyzes comparatively and returns decisions
- **Throttle**: 10 seconds between API calls (max 6/min)

### Step 6: Execution (Two-Pass)
**Pass 1: SELL Orders**
- Execute all SELL decisions first
- Frees up position slots
- Frees up capital

**Pass 2: BUY/SHORT Orders**
- Check position limit (7 max)
- Check capital availability
- Execute BUY/SHORT decisions
- Position sizing: ₹10,000 per trade

### Step 7: Market Close (3:30 PM)
- **Square off ALL positions** (intraday only)
- Close at market price
- Log all exits
- Reset for next day

---

## 💰 Position Sizing & Capital Management

### Fixed Allocation Model:
- **Per Trade**: ₹10,000
- **Max Positions**: 7
- **Max Deployed**: ₹70,000 (if all slots filled)
- **Reserve**: ₹50,000 - deployed amount

### Example:
```
Capital: ₹50,000
Position 1: ₹10,000 → 7 shares of RELIANCE @ ₹1,428
Position 2: ₹10,000 → 27 shares of PFC @ ₹370
Position 3: ₹10,000 → 2 shares of TRENT @ ₹4,256
...
Position 7: ₹10,000 → 21 shares of HINDPETRO @ ₹476

Deployed: ₹70,000
Reserve: -₹20,000 (over-allocated, will adjust)
```

### When Capital is Low (<₹5,000):
- **Prioritize**: Portfolio rotation over new positions
- **Strategy**: Sell underperformers, buy better setups
- **AI Instruction**: "Capital low - prioritize swaps"

---

## 📊 Performance Metrics

### Target Metrics:
- **Win Rate**: 50-60% (mean reversion is 50/50)
- **Avg Win**: +1.2% to +1.5%
- **Avg Loss**: -0.5% to -1.5% (stopped early)
- **Risk/Reward**: 1:1.5 to 1:2
- **Trades/Day**: 10-20 (5-minute scans)
- **Daily Target**: +2% to +5% on capital

### Actual Tracking:
- **Realized P&L**: Profit from closed trades
- **Unrealized P&L**: Floating profit on open positions
- **Total P&L**: Realized + Unrealized
- **API Usage**: Pings per day (limit: 1000)

---

## 🔧 Technical Implementation

### Backend (Python):
- **Flask API**: Serves dashboard data
- **APScheduler**: Runs scans every 5 minutes
- **Yahoo Finance**: Live price data
- **Gemini AI**: Trading decisions
- **Persistent State**: `simulation_state.json`

### Frontend (React + TypeScript):
- **Real-time Dashboard**: Updates every 5 seconds
- **Live P&L**: Fetches current prices
- **Market Pulse**: RSI visualization
- **Decision Logs**: AI reasoning display
- **API Stats**: Usage monitoring

### Data Flow:
```
Market Data (Yahoo) 
  → Technical Analysis (RSI/MACD/EMA)
  → Local Filtering (RSI extremes)
  → Market Context (Time patterns)
  → AI Batch Analysis (Gemini)
  → Risk Checks (Stop loss/Time)
  → Execution (Buy/Sell/Short)
  → State Persistence (JSON)
  → Dashboard Update (React)
```

---

## 🎯 Key Differentiators

### 1. **Bi-Directional Trading**
- Most retail traders only go LONG
- We profit from both UP and DOWN moves
- Doubles the opportunity set

### 2. **Aggressive Mean Reversion**
- Buys crashes, shorts rallies
- Ignores trend (contrarian)
- Catches violent reversals

### 3. **Time-Aware Intelligence**
- Avoids midday chop
- Aggressive in morning
- Exits before close/weekend

### 4. **Portfolio Rotation**
- Never "stuck" with bad positions
- Constantly optimizes for best setups
- Swaps weak for strong

### 5. **Multi-Layer Risk Management**
- Hard stop loss (1.5%)
- Time-based exits (15/30/45 min)
- Profit targets (1.2%)
- Position limits (7 max)
- Capital limits (₹10k per trade)

### 6. **AI-Powered Decisions**
- Batch analysis (fast, efficient)
- Context-aware (time/day/month)
- Comparative evaluation (holdings vs opportunities)
- Fee-aware (only swaps if worth it)

---

## ⚠️ Limitations & Risks

### 1. **Mean Reversion Can Fail**
- If trend is strong, reversals may not happen
- Time-based exits protect against this

### 2. **Intraday Only**
- All positions closed at 3:30 PM
- Misses overnight gaps (good and bad)

### 3. **API Rate Limits**
- Gemini free tier: 10 requests/min
- Throttled to 6/min (10s delay)
- Daily limit: 1000 requests

### 4. **Simulated Trading**
- Uses virtual capital (₹50,000)
- No real slippage/liquidity issues
- Assumes instant fills at market price

### 5. **Data Dependency**
- Relies on Yahoo Finance (can be unreliable)
- Fallback to cached prices if API fails

---

## 🚀 Future Enhancements

1. **Real Sentiment Data**: India VIX, FII/DII flows
2. **News Integration**: Event-driven signals
3. **Machine Learning**: Learn optimal aggression per time period
4. **Backtesting**: Validate strategy with historical data
5. **Live Trading**: Connect to broker API (Zerodha Kite)
6. **Options Trading**: Sell premium on mean reversion
7. **Multi-Timeframe**: Add 1-hour and 4-hour signals

---

## 📝 Summary

**The bot is an aggressive intraday mean reversion trader that:**
- Catches 1-2% reversals in 30-60 minutes
- Trades both LONG and SHORT
- Uses AI for final decisions
- Respects time-of-day patterns
- Manages risk with multiple safety nets
- Rotates portfolio for optimal positioning
- Operates only during market hours
- Squares off all positions at close

**It's designed to be fast, aggressive, and disciplined.**

**Risk is managed through:**
- Hard stop losses
- Time-based exits
- Profit targets
- Position limits
- Capital limits
- Market context awareness

**Success depends on:**
- Mean reversion working (50/50 odds)
- Quick exits when wrong
- Letting winners run (to 1.2%)
- Avoiding choppy periods (midday)
- Portfolio rotation (always in best setups)

---

**Current Status**: Fully operational with 7 active positions, monitoring API usage, ready for next scan.
