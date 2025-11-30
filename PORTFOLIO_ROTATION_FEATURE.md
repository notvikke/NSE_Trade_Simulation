# Intelligent Portfolio Rotation Feature

## Overview
The bot now actively compares current holdings against new opportunities every 5 minutes and makes intelligent rotation decisions when at max capacity or low on capital.

## How It Works

### 1. Portfolio Context Analysis
Every scan, the AI receives:
- **Current Holdings**: All positions with entry price, current P&L%, RSI, and side (LONG/SHORT)
- **New Opportunities**: Potential trades with current technical indicators
- **Portfolio Status**: Number of positions (X/7), available capital, and constraints

### 2. Rotation Decision Logic

The AI is instructed to rotate positions when:

#### Scenario A: Portfolio is FULL (7/7 positions)
- **Cannot add new positions** without selling existing ones
- AI compares holdings vs opportunities
- **Rotation Criteria**:
  - New opportunity has RSI < 25 (extremely oversold) AND holding has RSI > 40 (normalized)
  - OR new opportunity has RSI > 75 (extremely overbought) AND holding has RSI < 60 (normalized)
  - **Minimum edge**: 10+ RSI point difference to justify swap
  - **Fee consideration**: Needs >0.5% edge after accounting for ~0.15% trading fees

#### Scenario B: Low Capital (<₹5,000)
- **Prioritize swaps** over new positions
- Sell underperforming/stagnant positions
- Buy/Short better setups with freed capital

### 3. Execution Flow

```
Every 5 minutes:
1. Scan market for candidates
2. Separate into:
   - Holdings (current positions)
   - Opportunities (new candidates)
3. Send BOTH to AI in single batch request
4. AI analyzes comparatively:
   - Which holdings should be SOLD (weak/normalized)
   - Which opportunities should be BOUGHT/SHORTED (strong setups)
5. Execute in 2 passes:
   - Pass 1: SELL weak holdings (frees up slots/capital)
   - Pass 2: BUY/SHORT strong opportunities (fills freed slots)
```

### 4. AI Prompt Enhancements

The AI now receives structured data:

```
**PORTFOLIO STATUS:**
- Positions: 7/7 (FULL - Must swap to add new)
- Available Capital: ₹3,245.00 (LOW - Prioritize swaps over new positions)

**CURRENT HOLDINGS:**
- INFY.NS (LONG)
  Entry: ₹1450.00 | Current: ₹1460.00 | P&L: +0.69%
  RSI: 42.50 | MACD: 5.2

- TCS.NS (SHORT)
  Entry: ₹3500.00 | Current: ₹3480.00 | P&L: +0.57%
  RSI: 58.30 | MACD: -2.1

**NEW OPPORTUNITIES:**
- RELIANCE.NS
  Price: ₹2450.00
  RSI: 24.50 | MACD: -8.5 | EMA: 2480.00
```

## Example Rotation Scenario

### Before Rotation:
- Portfolio: 7/7 positions
- Capital: ₹2,000
- Holdings include: INFY.NS (RSI: 45, P&L: +0.5%)
- New opportunity: RELIANCE.NS (RSI: 22, severely oversold)

### AI Decision:
```json
[
  {
    "symbol": "INFY.NS",
    "action": "SELL",
    "reasoning": "RSI normalized to 45, mean reversion complete. Rotating to better setup (RELIANCE RSI 22)"
  },
  {
    "symbol": "RELIANCE.NS",
    "action": "BUY",
    "reasoning": "RSI 22 extremely oversold, expecting 1-2% bounce. Better setup than INFY which normalized"
  }
]
```

### After Rotation:
- Portfolio: 7/7 positions (INFY replaced with RELIANCE)
- Capital: ₹2,000 + profit from INFY sale
- Better positioned for next reversal

## Benefits

1. **Active Management**: Bot doesn't get "stuck" with mediocre positions
2. **Capital Efficiency**: Always deployed in best available setups
3. **Opportunity Maximization**: Doesn't miss strong setups due to being full
4. **Risk Management**: Exits stagnant trades even if not at stop loss
5. **Fee Awareness**: Only rotates when edge justifies transaction costs

## Configuration

Current thresholds (can be adjusted):
- **Max Positions**: 7
- **Low Capital Threshold**: ₹5,000
- **Rotation RSI Difference**: 10+ points
- **Minimum Edge After Fees**: >0.5%
- **Scan Interval**: 5 minutes

## Monitoring

Watch the logs for rotation decisions:
```
[AI] SELL INFY.NS: RSI normalized to 45, rotating to RELIANCE (RSI 22)
[AI] BUY RELIANCE.NS: Extremely oversold, better setup than exited position
```

The API Usage panel will show if rotations are happening too frequently (monitor ping count).
