# Market Context & Temporal Pattern Analysis

## Overview
The bot now incorporates **temporal patterns** and **market sentiment** into its trading decisions. This makes the AI aware of time-of-day effects, day-of-week patterns, and monthly cycles that historically influence market behavior.

## What Was Added

### 1. Market Context Engine (`market_context.py`)
A new module that analyzes:
- **Daily Tendencies** (intraday patterns)
- **Weekly Effects** (day-of-week patterns)
- **Monthly Patterns** (calendar effects)
- **Sentiment Signals** (fear/greed indicators - placeholder for now)

### 2. Integration with AI Decision-Making
The market context is now passed to the AI with every batch analysis, informing its trading decisions.

## Daily Tendencies (Intraday Patterns)

### Morning Rally (9:15 AM - 10:30 AM)
- **Characteristics**: High volatility, strong directional moves, breakout opportunities
- **Volume**: HIGH
- **Strategy**: Aggressive entries on breakouts, tight stops
- **AI Instruction**: "AGGRESSIVE during MORNING_RALLY - high volume breakouts"

### Mid-Morning (10:30 AM - 12:00 PM)
- **Characteristics**: Trend continuation or pullback from morning move
- **Volume**: MODERATE
- **Strategy**: Wait for pullbacks to enter trending stocks

### Midday Lull (12:00 PM - 2:00 PM)
- **Characteristics**: Low volume, sideways choppy movement
- **Volume**: LOW
- **Strategy**: **AVOID new trades**, manage existing positions only
- **AI Instruction**: "AVOID new trades during MIDDAY_LULL - choppy, low volume"
- **Reversal Risk**: HIGH

### Afternoon (2:00 PM - 2:30 PM)
- **Characteristics**: Positioning for final hour, increasing volume
- **Volume**: MODERATE
- **Strategy**: Look for setups that align with morning trend

### Power Hour (2:30 PM - 3:30 PM)
- **Characteristics**: Highest volume, strong moves, settlement activity
- **Volume**: VERY HIGH
- **Strategy**: Quick scalps, exit before close, avoid holding overnight
- **AI Instruction**: "QUICK EXITS during POWER_HOUR - don't hold overnight"
- **Reversal Risk**: HIGH

## Weekly Effects (Day-of-Week Patterns)

### Monday - Weekend Effect
- **Bias**: CAUTIOUS - Historically lower returns
- **Strategy**: Wait for clear direction, avoid aggressive entries early
- **Sentiment**: Often bearish in first hour, reversal possible
- **AI Instruction**: "CAUTIOUS on Mondays - digest weekend news first"

### Tuesday - Mid-Week Strength
- **Bias**: NEUTRAL - Typically follows Monday's direction
- **Strategy**: Normal trading, trend continuation likely
- **Sentiment**: Stable, less emotional

### Wednesday - Mid-Week Pivot
- **Bias**: NEUTRAL - Potential trend reversal day
- **Strategy**: Watch for trend exhaustion signals
- **Sentiment**: Balanced

### Thursday - Pre-Friday Positioning
- **Bias**: SLIGHTLY BULLISH - Positioning for Friday
- **Strategy**: Look for continuation setups
- **Sentiment**: Optimistic if week is positive

### Friday - Weekend Position Closing
- **Bias**: PROFIT TAKING - Traders close positions before weekend
- **Strategy**: Take profits early, avoid new longs late in day, expect reversals
- **Sentiment**: Risk-off in afternoon, book profits
- **AI Instruction**: "PROFIT TAKING on Fridays afternoon - weekend risk-off"

## Monthly Patterns (Calendar Effects)

### Turn of Month Effect (Last 3 days + First 3 days)
- **Bias**: BULLISH - Institutional buying, portfolio rebalancing
- **Strategy**: Favor long positions, expect upward bias
- **Period**: Days 28-31 and 1-3 of month

### January Effect
- **Bias**: BULLISH for small-caps - Tax-loss selling reversal
- **Strategy**: Look for oversold small-cap reversals
- **Period**: January only

### Normal Period (Mid-Month)
- **Bias**: NEUTRAL - No strong calendar effect
- **Strategy**: Trade based on technicals and market structure

## Sentiment Signals (Future Enhancement)

Currently returns neutral baseline. Future integration will include:
- **India VIX** for fear/greed measurement
- **Put/Call Ratios** for contrarian signals
- **Advance/Decline Ratios** for market breadth
- **FII/DII Data** for institutional flow
- **News Sentiment API** for event-driven signals

## How It Works

### 1. Context Generation
Every scan cycle:
```python
market_context = self.context_engine.get_context_summary()
```

Returns formatted string like:
```
**MARKET CONTEXT & TEMPORAL PATTERNS:**

📅 **Daily Pattern (Morning Rally):**
- Characteristics: High volatility, strong directional moves
- Volume: HIGH
- Strategy Bias: Aggressive entries on breakouts
- Reversal Risk: MEDIUM

📆 **Weekly Effect (Monday/Weekend Effect):**
- Bias: CAUTIOUS - Historically lower returns
- Strategy: Wait for clear direction
- Sentiment: Often bearish in first hour

📊 **Monthly Pattern (Turn of Month Effect):**
- Bias: BULLISH - Institutional buying
- Strategy: Favor long positions

⚠️ **CRITICAL TIMING RULES:**
- AVOID new trades during MIDDAY_LULL (12:00-14:00)
- AGGRESSIVE during MORNING_RALLY (9:15-10:30)
- QUICK EXITS during POWER_HOUR (14:30-15:30)
```

### 2. AI Integration
The context is injected into the AI prompt:
```python
batch_decisions = self.ai.get_batch_decisions(final_list, market_context)
```

The AI now sees:
- Current time of day and associated patterns
- Day of week and historical tendencies
- Month-end effects if applicable
- Explicit instructions to adjust aggression

### 3. Decision Adjustment
The AI adjusts its decisions based on context:

**Example 1: Midday Lull**
- Time: 12:30 PM
- Context: "AVOID new trades during MIDDAY_LULL"
- AI Response: More likely to HOLD or SKIP new opportunities
- Rationale: "Midday lull - low volume, waiting for afternoon setup"

**Example 2: Friday Afternoon**
- Time: 2:45 PM, Friday
- Context: "PROFIT TAKING on Fridays - weekend risk-off"
- AI Response: More likely to SELL profitable positions
- Rationale: "Friday afternoon - booking profit before weekend"

**Example 3: Morning Rally**
- Time: 9:30 AM, Tuesday
- Context: "AGGRESSIVE during MORNING_RALLY"
- AI Response: More willing to take BUY/SHORT on extreme RSI
- Rationale: "Morning breakout on oversold RSI 24"

## Benefits

1. **Time-Aware Trading**: Avoids choppy midday periods
2. **Risk Management**: Exits before weekend and market close
3. **Opportunity Maximization**: Aggressive during high-probability windows
4. **Pattern Recognition**: Leverages historical market tendencies
5. **Adaptive Strategy**: Adjusts aggression based on market phase

## Configuration

All patterns are defined in `backend/core/market_context.py`:
- Trading session times (IST timezone)
- Weekly pattern descriptions
- Monthly effect thresholds
- Sentiment signal placeholders

## Monitoring

Watch the logs for context-aware decisions:
```
[AI] SKIP RELIANCE.NS: Midday lull - avoiding new positions, low volume period
[AI] SELL INFY.NS: Friday afternoon - booking +1.2% profit before weekend
[AI] BUY TCS.NS: Morning rally - aggressive entry on RSI 26 oversold
```

## Future Enhancements

1. **Real Sentiment Data**: Integrate India VIX, FII/DII flows
2. **News Integration**: Event-driven sentiment analysis
3. **Machine Learning**: Learn optimal aggression levels per time period
4. **Backtesting**: Validate pattern effectiveness with historical data
5. **Custom Patterns**: User-defined temporal rules

## Installation

The new dependency `pytz` is required for timezone handling:
```bash
pip install -r requirements.txt
```

## Testing

After restart, check logs for context messages:
- Morning scans should show "Morning Rally" context
- Midday scans should show "Midday Lull" warnings
- Friday scans should show "Weekend Position Closing" bias

The AI will now make more intelligent, time-aware trading decisions! ⏰📈
