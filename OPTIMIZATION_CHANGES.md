# Trading Bot Optimization - Quick Mean Reversion Strategy

## Changes Made (2025-11-24)

### **Objective**: Transform from passive buy-and-hold to aggressive intraday mean reversion trader

---

## **1. New Trading Parameters**

| Parameter | Old Value | New Value | Reason |
|-----------|-----------|-----------|--------|
| **Profit Target** | 5% | 1.5% | More realistic for intraday, faster exits |
| **Stop Loss** | -2% | -1% | Tighter risk control |
| **Auto Profit-Taking** | None | 1.2% | Lock in gains automatically |
| **Time-Based Exit** | None | 45 minutes | Exit stale positions |
| **RSI Buy Threshold** | < 35 | < 30 | More selective entries |
| **RSI Sell Threshold** | > 65 | > 45 | Exit when bounce completes |

---

## **2. Exit Logic (3 Automatic Checks)**

### **Check 1: Hard Stop Loss (-1%)**
- Triggers at -1% loss (was -1.5%)
- Immediate exit, no AI consultation needed

### **Check 2: Time-Based Exit (45 minutes)**
- If position held > 45 min AND profit < 0.8%
- Reasoning: Mean reversion bounces happen fast or not at all
- Prevents capital from being tied up in dead trades

### **Check 3: Profit Taking (1.2%)**
- Automatic sell at 1.2%+ gain
- Locks in profits without waiting for AI
- Ensures we capture quick bounces

---

## **3. AI Prompt Changes**

### **Old Strategy:**
- "Ignore downtrend, buy oversold stocks"
- No time urgency
- 5% profit targets (unrealistic for intraday)

### **New Strategy:**
- **BUY**: Only if RSI < 30 AND expecting bounce in 30-60 min
- **SELL**: If position is profitable (>0.8%), stagnant (>30 min, <0.5% gain), or RSI normalized (>45)
- **HOLD**: Only if position is fresh (<30 min) AND showing reversal signs

### **Key Philosophy:**
- "We are NOT long-term investors"
- "We catch QUICK bounces and EXIT fast"
- "If stock doesn't bounce in 30-60 min, the trade was WRONG → SELL"

---

## **4. Expected Performance**

### **Daily Targets:**
- **Good days**: +1.5% to +2% (₹750-1000)
- **Average days**: +0.5% to +0.8% (₹250-400)
- **Bad days**: -0.2% to +0.2% (break even)

### **Risk Management:**
- **Max daily loss**: -0.5% (₹250) - then stop trading
- **Win rate target**: 65-70%
- **Average win**: +1% | Average loss**: -0.3%

### **Monthly Target:**
- **15-20% monthly** (which is exceptional by professional standards)
- Compounds to ~250% annually if sustained

---

## **5. Files Modified**

### **`backend/core/strategy.py`**
- Added time-based exit logic (lines 95-135)
- Added profit-taking check (lines 130-135)
- Lowered profit targets to 1.5% (line 184)
- Tightened stop loss to 1% (line 185)

### **`backend/core/llm.py`**
- Rewrote single-stock prompt (lines 37-62)
- Rewrote batch analysis prompt (lines 120-147)
- Changed RSI thresholds (< 30 for BUY, > 45 for SELL)
- Added time urgency and profit-taking instructions

---

## **6. How It Works Now**

### **Every 5 Minutes:**
1. **Scan** all 90+ stocks for technical data
2. **Filter** for extreme RSI (<40 or >60)
3. **Check existing positions** for:
   - Stop loss hits (-1%)
   - Stale positions (>45 min, <0.8% gain)
   - Profit targets (>1.2% gain)
4. **AI Analysis** on remaining candidates
5. **Execute** SELL orders first, then BUY orders
6. **Update** dashboard with real-time P&L

### **Position Lifecycle:**
- **Entry**: RSI < 30, expecting quick bounce
- **Hold**: 30-60 minutes max
- **Exit**: Either hit 1.2% profit, -1% loss, or 45-min timeout

---

## **7. Why This Works Better**

### **Problem with Old Strategy:**
- Bought 7 oversold stocks
- Held them indefinitely
- No exit plan except -1.5% stop loss
- Capital locked up in stagnant positions

### **Solution with New Strategy:**
- **Faster turnover**: 10-20 trades per day instead of 7 per week
- **Higher win rate**: More selective entries (RSI < 30)
- **Lower risk**: Tight stops (-1%) and time-based exits
- **Realistic targets**: 1-2% instead of 5%
- **Capital efficiency**: Money not stuck in dead trades

---

## **8. Monitoring**

### **Watch for:**
- **Win rate**: Should be 60-70%
- **Average hold time**: Should be 30-60 minutes
- **Profit factor**: (Total wins / Total losses) should be > 2
- **Daily P&L**: Should be positive 70% of days

### **Red Flags:**
- Win rate < 50% → AI is making bad calls
- Average hold time > 90 min → Exits not working
- Daily losses > -0.5% → Stop trading for the day

---

## **Next Steps**

1. **Monitor** the bot for the next 2-3 hours
2. **Check** if it's selling stale positions
3. **Verify** profit-taking is working at 1.2%
4. **Adjust** if needed based on real performance

**Goal**: Consistent +0.5% to +1% daily with controlled risk.
