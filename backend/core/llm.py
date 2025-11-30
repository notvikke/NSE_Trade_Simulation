import google.generativeai as genai
import json
import time
import os
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class GeminiTrader:
    def __init__(self, simulation_engine):
        self.sim = simulation_engine
        # Configure API Key from environment variable
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables. Please set it in .env file")
        genai.configure(api_key=self.api_key)
        
        # Use the latest Flash model found in the list
        self.model = genai.GenerativeModel('gemini-flash-latest')
        
        # Daily limit for API calls
        self.daily_limit = 1000 # Strict limit to stay under 1500 free tier
        
        # Initialize API stats in state if not present
        if 'api_stats' not in self.sim.state:
            self.sim.state['api_stats'] = {
                "total_pings": 0,
                "last_ping_time": None,
                "pings_today": 0,
                "last_reset_date": str(datetime.now().date())
            }

    def _record_api_ping(self):
        """Records an API ping in the persistent state"""
        from datetime import datetime
        
        # Check if we need to reset daily counter
        today = str(datetime.now().date())
        if self.sim.state['api_stats']['last_reset_date'] != today:
            self.sim.state['api_stats']['pings_today'] = 0
            self.sim.state['api_stats']['last_reset_date'] = today
        
        # Increment counters
        self.sim.state['api_stats']['total_pings'] += 1
        self.sim.state['api_stats']['pings_today'] += 1
        self.sim.state['api_stats']['last_ping_time'] = datetime.now().isoformat()
        
        # Save state
        self.sim.save_state()

    def get_decision(self, symbol, data):
        """
        Sends technical data to Gemini and asks for a trading decision.
        """
        print(f"DEBUG: Entering get_decision for {symbol}")
        
        # 1. Rate Limiting Check
        if self.sim.state['api_stats']['pings_today'] >= self.daily_limit:
            print("DEBUG: Daily limit reached")
            return {"action": "HOLD", "reasoning": "Daily AI limit reached. Holding."}
        
        # Throttle: Ensure at least 10 seconds between calls to stay under 10 RPM limit
        last_ping = self.sim.state['api_stats']['last_ping_time']
        if last_ping:
            from datetime import datetime
            last_time = datetime.fromisoformat(last_ping).timestamp()
            time_since_last = time.time() - last_time
            if time_since_last < 10:
                time.sleep(10 - time_since_last)

        # 2. Construct the Prompt
        prompt = f"""
        You are an AGGRESSIVE INTRADAY Mean Reversion trader for the Indian NSE market.
        Your goal: Catch quick 1-2% reversals in 30-60 minutes (both UP and DOWN).

        Stock: {symbol}
        Current Price: ₹{data['current_price']}
        
        Technical Indicators:
        - RSI (14): {data['rsi']:.2f} (BUY if < 30, SHORT if > 70)
        - MACD: {data['macd']:.2f}
        - EMA 50: {data['ema_50']:.2f}
        
        Strategy Rules:
        1. **BUY (LONG):** If RSI < 30, stock is SEVERELY oversold. BUY for a quick 1-2% bounce UP.
        2. **SHORT:** If RSI > 70, stock is SEVERELY overbought. SHORT for a quick 1-2% drop DOWN.
        3. **SELL:** If RSI > 45 (for longs) or RSI < 55 (for shorts), the reversal is over. EXIT.
        4. **HOLD:** Only if RSI is between 30-45 (for longs) or 55-70 (for shorts) AND position is fresh (< 30 min old).

        We profit from BOTH directions. We catch QUICK reversals and exit fast.
        
        Output strictly in JSON format:
        {{
            "action": "BUY" | "SHORT" | "SELL" | "HOLD",
            "confidence": "High" | "Medium" | "Low",
            "reasoning": "Short reason focusing on RSI and expected reversal direction."
        }}
        """

        try:
            # 3. Call Gemini API
            self.sim.log_event("AI_PING", f"Asking Gemini about {symbol}...")
            response = self.model.generate_content(prompt)
            
            # Record the API ping
            self._record_api_ping()
            
            # 4. Parse Response
            raw_text = response.text
            
            # Clean up markdown if present
            clean_text = raw_text.replace('```json', '').replace('```', '').strip()
            
            try:
                decision = json.loads(clean_text)
                return decision
            except json.JSONDecodeError:
                print(f"JSON Parse Error. Raw Gemini Response: {raw_text}")
                return {"action": "HOLD", "reasoning": "AI Response format error"}
                
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return {"action": "HOLD", "reasoning": f"AI Error: {str(e)}"}

    def get_batch_decisions(self, candidates, market_context=""):
        """
        Sends a BATCH of stocks to Gemini in one single API call.
        Returns a dictionary {symbol: decision_dict}.
        
        Args:
            candidates: List of stock candidates with data
            market_context: String containing temporal and sentiment context
        """
        if not candidates:
            return {}

        print(f"DEBUG: Batch analyzing {len(candidates)} stocks...")

        # 1. Rate Limiting Check
        if self.sim.state['api_stats']['pings_today'] >= self.daily_limit:
            print("DEBUG: Daily limit reached")
            return {c['symbol']: {"action": "HOLD", "reasoning": "Daily Limit"} for c in candidates}
        
        # Throttle (10s)
        last_ping = self.sim.state['api_stats']['last_ping_time']
        if last_ping:
            from datetime import datetime
            last_time = datetime.fromisoformat(last_ping).timestamp()
            time_since_last = time.time() - last_time
            if time_since_last < 10:
                time.sleep(10 - time_since_last)

        # 2. Construct Batch Prompt with Portfolio Context
        
        # Separate holdings from new opportunities
        holdings = []
        opportunities = []
        
        for c in candidates:
            if c['symbol'] in self.sim.state['positions']:
                pos = self.sim.state['positions'][c['symbol']]
                d = c['data']
                entry_price = pos['avg_price']
                current_price = d['current_price']
                pnl_pct = ((current_price - entry_price) / entry_price) * 100
                
                holdings.append({
                    'symbol': c['symbol'],
                    'data': d,
                    'entry_price': entry_price,
                    'pnl_pct': pnl_pct,
                    'side': pos.get('side', 'LONG')
                })
            else:
                opportunities.append(c)
        
        # Build holdings summary
        holdings_str = ""
        if holdings:
            holdings_str = "\n**CURRENT HOLDINGS:**\n"
            for h in holdings:
                d = h['data']
                holdings_str += f"""
            - {h['symbol']} ({h['side']})
              Entry: ₹{h['entry_price']:.2f} | Current: ₹{d['current_price']:.2f} | P&L: {h['pnl_pct']:+.2f}%
              RSI: {d['rsi']:.2f} | MACD: {d['macd']:.2f}
            """
        
        # Build opportunities summary
        opportunities_str = ""
        if opportunities:
            opportunities_str = "\n**NEW OPPORTUNITIES:**\n"
            for c in opportunities:
                d = c['data']
                opportunities_str += f"""
            - {c['symbol']}
              Price: ₹{d['current_price']:.2f}
              RSI: {d['rsi']:.2f} | MACD: {d['macd']:.2f} | EMA: {d['ema_50']:.2f}
            """
        
        # Check portfolio status
        num_positions = len(self.sim.state['positions'])
        capital = self.sim.state['capital']
        portfolio_full = num_positions >= 7
        low_capital = capital < 5000
        
        portfolio_status = f"""
**PORTFOLIO STATUS:**
- Positions: {num_positions}/7 {'(FULL - Must swap to add new)' if portfolio_full else ''}
- Available Capital: ₹{capital:.2f} {'(LOW - Prioritize swaps over new positions)' if low_capital else ''}
"""

        prompt = f"""
        You are an AGGRESSIVE INTRADAY Mean Reversion trader. Your goal: Quick 1-2% moves in 30-60 minutes.
        
        {market_context}
        
        **CRITICAL RULES:**
        1. **BUY (LONG)** if RSI < 30 (extreme oversold) AND you believe a bounce UP will happen in 30-60 minutes.
        2. **SHORT** if RSI > 70 (extreme overbought) AND you believe a drop DOWN will happen in 30-60 minutes.
        3. **SELL** if:
           - Position is profitable (+0.8% or more) → TAKE PROFIT
           - Position is stagnant (held >30 min with <0.5% gain) → EXIT
           - RSI has normalized (back to 40-60 range) → MEAN REVERSION COMPLETE, EXIT
           - **PORTFOLIO ROTATION**: A new opportunity has MUCH better setup (RSI more extreme by 10+ points)
        4. **HOLD ONLY if:**
           - Position is <30 min old AND showing signs of reversal (RSI moving in our favor)
        
        {portfolio_status}
        
        **PORTFOLIO ROTATION STRATEGY:**
        When portfolio is FULL or capital is LOW:
        - Compare current holdings vs new opportunities
        - If a new opportunity has RSI < 25 and a holding has RSI > 40, consider SELLING the holding to BUY the better setup
        - If a new opportunity has RSI > 75 and a holding has RSI < 60, consider SELLING the holding to SHORT the better setup
        - Only rotate if the new setup is SIGNIFICANTLY better (difference of 10+ RSI points)
        - Factor in fees (~0.15% per trade) - need >0.5% edge to justify rotation
        
        {holdings_str}
        {opportunities_str}
        
        **Trading Philosophy:**
        - We profit from BOTH directions: buy oversold, short overbought
        - We are NOT long-term investors or trend followers
        - We catch QUICK reversals (30-60 min) and EXIT fast
        - If a stock doesn't reverse in 30-60 min, the trade was WRONG → EXIT
        - When full, actively rotate out of weak positions into strong setups
        - **RESPECT MARKET CONTEXT**: Adjust aggression based on time of day and day of week
        
        Output strictly as a JSON LIST of objects. Example:
        [
            {{"symbol": "INFY.NS", "action": "BUY", "reasoning": "RSI 28, severely oversold, expecting 1-2% bounce UP in next hour"}},
            {{"symbol": "TCS.NS", "action": "SHORT", "reasoning": "RSI 72, extremely overbought, expecting 1-2% drop DOWN in next hour"}},
            {{"symbol": "RELIANCE.NS", "action": "SELL", "reasoning": "RSI normalized to 45, mean reversion complete, take profit at +1.2%"}}
        ]
        
        **Valid actions: "BUY", "SHORT", "SELL", "HOLD"**
        """

        try:
            self.sim.log_event("AI_PING", f"Batch analyzing {len(candidates)} stocks...")
            response = self.model.generate_content(prompt)
            
            # Record the API ping
            self._record_api_ping()
            
            raw_text = response.text
            clean_text = raw_text.replace('```json', '').replace('```', '').strip()
            
            data = json.loads(clean_text)
            
            # Convert list to dict for easy lookup
            results = {}
            for item in data:
                results[item['symbol']] = item
            
            return results

        except Exception as e:
            print(f"Batch AI Error: {e}")
            return {c['symbol']: {"action": "HOLD", "reasoning": f"AI Error: {str(e)}"} for c in candidates}

    def get_stats(self):
        """Returns API usage statistics from persistent state"""
        stats = self.sim.state.get('api_stats', {
            "total_pings": 0,
            "last_ping_time": None,
            "pings_today": 0,
            "last_reset_date": str(datetime.now().date())
        })
        
        return {
            "total_pings": stats.get("total_pings", 0),
            "last_ping_time": stats.get("last_ping_time"),
            "pings_today": stats.get("pings_today", 0),
            "daily_limit": self.daily_limit
        }
