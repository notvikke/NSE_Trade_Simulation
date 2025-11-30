from datetime import datetime, time as dt_time
import pytz

class MarketContextEngine:
    """
    Analyzes temporal patterns and market sentiment to provide context for trading decisions.
    Covers daily tendencies, weekly effects, and sentiment-based signals.
    """
    
    def __init__(self):
        self.ist = pytz.timezone('Asia/Kolkata')
    
    def get_market_context(self):
        """
        Returns comprehensive market context including time-based patterns and sentiment signals.
        """
        now = datetime.now(self.ist)
        
        context = {
            "daily_tendency": self._get_daily_tendency(now),
            "weekly_effect": self._get_weekly_effect(now),
            "monthly_effect": self._get_monthly_effect(now),
            "sentiment_signal": self._get_sentiment_signal(),
            "trading_session": self._get_trading_session(now),
            "timestamp": now.isoformat()
        }
        
        return context
    
    def _get_trading_session(self, now):
        """Identifies current trading session phase"""
        current_time = now.time()
        
        # NSE trading hours: 9:15 AM - 3:30 PM IST
        market_open = dt_time(9, 15)
        morning_end = dt_time(10, 30)  # First 75 minutes
        midday_start = dt_time(12, 0)
        midday_end = dt_time(14, 0)
        power_hour_start = dt_time(14, 30)
        market_close = dt_time(15, 30)
        
        if current_time < market_open:
            return "PRE_MARKET"
        elif market_open <= current_time < morning_end:
            return "MORNING_RALLY"
        elif morning_end <= current_time < midday_start:
            return "MID_MORNING"
        elif midday_start <= current_time < midday_end:
            return "MIDDAY_LULL"
        elif midday_end <= current_time < power_hour_start:
            return "AFTERNOON"
        elif power_hour_start <= current_time < market_close:
            return "POWER_HOUR"
        else:
            return "POST_MARKET"
    
    def _get_daily_tendency(self, now):
        """
        Analyzes intraday patterns and returns trading bias.
        """
        session = self._get_trading_session(now)
        
        patterns = {
            "MORNING_RALLY": {
                "phase": "Opening Range Breakout",
                "characteristics": "High volatility, strong directional moves, breakout opportunities",
                "strategy_bias": "Aggressive entries on breakouts, tight stops",
                "volume": "HIGH",
                "reversal_probability": "MEDIUM"
            },
            "MID_MORNING": {
                "phase": "Post-Opening Consolidation",
                "characteristics": "Trend continuation or pullback from morning move",
                "strategy_bias": "Wait for pullbacks to enter trending stocks",
                "volume": "MODERATE",
                "reversal_probability": "LOW"
            },
            "MIDDAY_LULL": {
                "phase": "Lunchtime Drift",
                "characteristics": "Low volume, sideways choppy movement, avoid new positions",
                "strategy_bias": "AVOID new trades, manage existing positions only",
                "volume": "LOW",
                "reversal_probability": "HIGH"
            },
            "AFTERNOON": {
                "phase": "Pre-Power Hour Setup",
                "characteristics": "Positioning for final hour, increasing volume",
                "strategy_bias": "Look for setups that align with morning trend",
                "volume": "MODERATE",
                "reversal_probability": "MEDIUM"
            },
            "POWER_HOUR": {
                "phase": "Closing Bell Rush",
                "characteristics": "Highest volume, strong moves, settlement activity",
                "strategy_bias": "Quick scalps, exit before close, avoid holding overnight",
                "volume": "VERY_HIGH",
                "reversal_probability": "HIGH"
            },
            "PRE_MARKET": {
                "phase": "Pre-Market",
                "characteristics": "No trading, planning phase",
                "strategy_bias": "WAIT for market open",
                "volume": "NONE",
                "reversal_probability": "N/A"
            },
            "POST_MARKET": {
                "phase": "Post-Market",
                "characteristics": "Market closed",
                "strategy_bias": "NO TRADING",
                "volume": "NONE",
                "reversal_probability": "N/A"
            }
        }
        
        return patterns.get(session, patterns["POST_MARKET"])
    
    def _get_weekly_effect(self, now):
        """
        Analyzes day-of-week patterns.
        """
        day_name = now.strftime("%A")
        day_num = now.weekday()  # 0=Monday, 4=Friday
        
        weekly_patterns = {
            "Monday": {
                "effect": "Monday/Weekend Effect",
                "bias": "CAUTIOUS - Historically lower returns, digest weekend news",
                "strategy": "Wait for clear direction, avoid aggressive entries early",
                "sentiment": "Often bearish in first hour, reversal possible"
            },
            "Tuesday": {
                "effect": "Mid-Week Strength",
                "bias": "NEUTRAL - Typically follows Monday's direction",
                "strategy": "Normal trading, trend continuation likely",
                "sentiment": "Stable, less emotional"
            },
            "Wednesday": {
                "effect": "Mid-Week Pivot",
                "bias": "NEUTRAL - Potential trend reversal day",
                "strategy": "Watch for trend exhaustion signals",
                "sentiment": "Balanced"
            },
            "Thursday": {
                "effect": "Pre-Friday Positioning",
                "bias": "SLIGHTLY BULLISH - Positioning for Friday",
                "strategy": "Look for continuation setups",
                "sentiment": "Optimistic if week is positive"
            },
            "Friday": {
                "effect": "Weekend Position Closing",
                "bias": "PROFIT TAKING - Traders close positions before weekend",
                "strategy": "Take profits early, avoid new longs late in day, expect reversals",
                "sentiment": "Risk-off in afternoon, book profits"
            },
            "Saturday": {
                "effect": "Weekend",
                "bias": "MARKET CLOSED",
                "strategy": "NO TRADING",
                "sentiment": "N/A"
            },
            "Sunday": {
                "effect": "Weekend",
                "bias": "MARKET CLOSED",
                "strategy": "NO TRADING",
                "sentiment": "N/A"
            }
        }
        
        return weekly_patterns.get(day_name, weekly_patterns["Tuesday"])
    
    def _get_monthly_effect(self, now):
        """
        Analyzes month-based patterns.
        """
        day_of_month = now.day
        month_name = now.strftime("%B")
        
        # Turn of month effect (last 3 days + first 3 days)
        is_month_end = day_of_month >= 28
        is_month_start = day_of_month <= 3
        
        if is_month_end or is_month_start:
            return {
                "effect": "Turn of Month Effect",
                "bias": "BULLISH - Institutional buying, portfolio rebalancing",
                "strategy": "Favor long positions, expect upward bias",
                "period": "Month-end/start window"
            }
        elif month_name == "January":
            return {
                "effect": "January Effect",
                "bias": "BULLISH for small-caps - Tax-loss selling reversal",
                "strategy": "Look for oversold small-cap reversals",
                "period": "January"
            }
        else:
            return {
                "effect": "Normal Period",
                "bias": "NEUTRAL - No strong calendar effect",
                "strategy": "Trade based on technicals and market structure",
                "period": "Mid-month"
            }
    
    def _get_sentiment_signal(self):
        """
        Placeholder for sentiment analysis.
        In a real implementation, this would analyze:
        - VIX/India VIX levels
        - Put/Call ratios
        - Advance/Decline ratios
        - News sentiment
        
        For now, returns a neutral baseline.
        """
        # TODO: Integrate real sentiment data sources
        # - India VIX for fear/greed
        # - NSE advance/decline ratio
        # - FII/DII data
        # - News sentiment API
        
        return {
            "fear_greed_index": "NEUTRAL",
            "contrarian_signal": "NONE",
            "herd_behavior": "MODERATE",
            "recommendation": "Follow technical signals, no extreme sentiment override"
        }
    
    def get_context_summary(self):
        """
        Returns a human-readable summary of current market context for AI prompt.
        """
        context = self.get_market_context()
        
        daily = context['daily_tendency']
        weekly = context['weekly_effect']
        monthly = context['monthly_effect']
        
        summary = f"""
**MARKET CONTEXT & TEMPORAL PATTERNS:**

📅 **Daily Pattern ({daily['phase']}):**
- Characteristics: {daily['characteristics']}
- Volume: {daily['volume']}
- Strategy Bias: {daily['strategy_bias']}
- Reversal Risk: {daily['reversal_probability']}

📆 **Weekly Effect ({weekly['effect']}):**
- Bias: {weekly['bias']}
- Strategy: {weekly['strategy']}
- Sentiment: {weekly['sentiment']}

📊 **Monthly Pattern ({monthly['effect']}):**
- Bias: {monthly['bias']}
- Strategy: {monthly['strategy']}

⚠️ **CRITICAL TIMING RULES:**
- AVOID new trades during MIDDAY_LULL (12:00-14:00) - choppy, low volume
- AGGRESSIVE during MORNING_RALLY (9:15-10:30) - high volume breakouts
- QUICK EXITS during POWER_HOUR (14:30-15:30) - don't hold overnight
- CAUTIOUS on Mondays - digest weekend news first
- PROFIT TAKING on Fridays afternoon - weekend risk-off
"""
        
        return summary.strip()
