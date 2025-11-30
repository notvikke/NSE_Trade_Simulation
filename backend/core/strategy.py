from .market import MarketEngine
from .simulation import SimulationEngine
from .recorder import DataRecorder
from .llm import GeminiTrader
from .market_context import MarketContextEngine
import time
from datetime import datetime

class TradingStrategy:
    def __init__(self):
        self.market = MarketEngine()
        self.sim = SimulationEngine()
        self.recorder = DataRecorder()
        self.ai = GeminiTrader(self.sim)
        self.context_engine = MarketContextEngine()
        self.latest_scan_results = [] # Store latest market data for frontend

    def is_market_open(self):
        """Check if NSE market is open (9:15 AM - 3:30 PM IST, Mon-Fri)"""
        now = datetime.now()
        
        # Check if weekend
        if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return False
        
        # Market hours: 9:15 AM to 3:30 PM
        market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
        
        return market_open <= now <= market_close

    def run_analysis_cycle(self):
        """
        Main loop:
        1. Check market hours
        2. Iterate watchlist
        3. Analyze
        4. Buy/Sell Decision
        """
        # Check if market is open
        if not self.is_market_open():
            now = datetime.now()
            
            # If after market close (3:30 PM), close all positions
            if now.hour >= 15 and now.minute >= 30:
                self.close_all_positions_at_market_close()
                self.sim.log_event("INFO", "Market closed. All positions squared off. Bot will resume at 9:15 AM tomorrow.")
                return []
            
            # Before market open
            self.sim.log_event("INFO", f"Market is closed. Trading hours: 9:15 AM - 3:30 PM IST (Mon-Fri). Current time: {now.strftime('%I:%M %p')}")
            return []
        
        results = []
        market_data_snapshot = []
        self.sim.log_event("SCAN", "Starting market analysis...")
        
        # Get live prices for all holdings first (for valuation)
        current_prices = {}
        
        # 1. Scan & Filter (Local Only)
        candidates = []
        
        for symbol in self.market.watchlist:
            # Fetch Data
            analysis = self.market.analyze_stock(symbol)
            if not analysis:
                continue
            
            # Record Data
            self.recorder.log_market_snapshot(analysis)
            market_data_snapshot.append(analysis)
            
            current_prices[symbol] = analysis['current_price']
            
            # Filter Logic
            rsi = analysis['rsi']
            score = 0
            is_interesting = False
            
            # Priority 1: Existing Positions (Always check these)
            if symbol in self.sim.state['positions']:
                candidates.append({'symbol': symbol, 'data': analysis, 'priority': 100})
                continue

            # Priority 2: Extreme RSI (Potential Trades)
            if rsi < 40:
                score = 40 - rsi # Higher score = More Oversold
                is_interesting = True
            elif rsi > 60:
                score = rsi - 60 # Higher score = More Overbought
                is_interesting = True
                
            if is_interesting:
                candidates.append({'symbol': symbol, 'data': analysis, 'priority': score})

        # 2. Sort & Select Top Candidates
        # Sort by priority (descending). Top priority are existing positions, then most extreme RSI.
        candidates.sort(key=lambda x: x['priority'], reverse=True)
        
        # Limit to Top 5 to save API calls (plus any existing positions)
        # We count how many non-positions we are checking
        ai_checks = 0
        max_new_checks = 5
        
        # Check if portfolio is full
        portfolio_full = len(self.sim.state['positions']) >= 7
        
        final_list = []
        for c in candidates:
            is_holding = c['symbol'] in self.sim.state['positions']
            
            # ALWAYS check holdings (to potentially SELL)
            if is_holding:
                final_list.append(c)
                continue
            
            # Check new candidates (even if full, to see if they are better than holdings)
            if ai_checks < max_new_checks:
                final_list.append(c)
                ai_checks += 1
        
        self.sim.log_event("INFO", f"Identified {len(candidates)} candidates. Checking Top {len(final_list)} with AI.")

        # 3. AI Analysis Loop (BATCH MODE)
        
        # Phase A: Hard Stop Loss & Time-Based Exit Check
        from datetime import datetime, timedelta
        
        for symbol, pos in list(self.sim.state['positions'].items()):
             current_price = pos['avg_price'] # Default
             for c in final_list:
                 if c['symbol'] == symbol:
                     current_price = c['data']['current_price']
                     break
             
             # Calculate P&L (inverted for SHORT positions)
             position_side = pos.get('side', 'LONG')
             if position_side == "SHORT":
                 # For shorts: profit when price drops, loss when price rises
                 pnl_pct = (pos['avg_price'] - current_price) / pos['avg_price']
             else:
                 # For longs: profit when price rises, loss when price drops
                 pnl_pct = (current_price - pos['avg_price']) / pos['avg_price']
             
             # Check 1: Hard Stop Loss (-1.5%)
             if pnl_pct <= -0.015:
                reason = f"STOP LOSS TRIGGERED: Loss {pnl_pct*100:.2f}% exceeds 1.5% limit."
                self.sim.execute_sell(symbol, current_price, pos['qty'], reason)
                results.append(f"SOLD {symbol}: {reason}")
                final_list = [c for c in final_list if c['symbol'] != symbol]
                continue
             
             # Check 2: Progressive Time-Based Exits (Individual evaluation)
             try:
                 entry_time = datetime.fromisoformat(pos['entry_time'])
                 time_held = (datetime.now() - entry_time).total_seconds() / 60  # minutes
                 side_label = "LONG" if position_side == "LONG" else "SHORT"
                 
                 # Progressive exit thresholds based on time held
                 should_exit = False
                 exit_reason = ""
                 
                 if time_held >= 45:
                     # After 45 min: Exit if not profitable enough
                     if pnl_pct < 0.008:  # Less than 0.8% profit
                         should_exit = True
                         exit_reason = f"TIME EXIT (45min+): {side_label} position held {time_held:.0f}min with only {pnl_pct*100:.2f}% gain. Position is stale."
                 
                 elif time_held >= 30:
                     # After 30 min: Exit if losing or barely profitable
                     if pnl_pct < 0.003:  # Less than 0.3% profit
                         should_exit = True
                         exit_reason = f"TIME EXIT (30min+): {side_label} position held {time_held:.0f}min with only {pnl_pct*100:.2f}% gain. Not moving as expected."
                 
                 elif time_held >= 15:
                     # After 15 min: Exit if losing money
                     if pnl_pct < -0.003:  # Losing more than 0.3%
                         should_exit = True
                         exit_reason = f"EARLY EXIT (15min+): {side_label} position held {time_held:.0f}min with {pnl_pct*100:.2f}% loss. Cutting losing position early."
                 
                 if should_exit:
                     self.sim.execute_sell(symbol, current_price, pos['qty'], exit_reason)
                     results.append(f"SOLD {symbol}: {exit_reason}")
                     final_list = [c for c in final_list if c['symbol'] != symbol]
                     continue
                     
             except:
                 pass  # If entry_time parsing fails, skip time check
             
             # Check 3: Quick Profit Taking (1.2%+ gain)
             if pnl_pct >= 0.012:  # 1.2% or more profit
                 reason = f"PROFIT TARGET HIT: Gain {pnl_pct*100:.2f}% achieved. Locking in profit."
                 self.sim.execute_sell(symbol, current_price, pos['qty'], reason)
                 results.append(f"SOLD {symbol}: {reason}")
                 final_list = [c for c in final_list if c['symbol'] != symbol]
                 continue


        # Phase B: Batch AI Analysis with Market Context
        if not final_list:
            self.sim.log_event("INFO", "No candidates to analyze after filtering.")
            self.latest_scan_results = market_data_snapshot
            return results

        # Get market context for AI
        market_context = self.context_engine.get_context_summary()
        
        print(f"DEBUG: Sending {len(final_list)} stocks to AI for batch analysis...")
        batch_decisions = self.ai.get_batch_decisions(final_list, market_context)
        
        # Phase C: Execution (Two-Pass: SELL first, then BUY)
        
        # Pass 1: Process SELLS
        for item in final_list:
            symbol = item['symbol']
            decision = batch_decisions.get(symbol, {})
            action = decision.get('action', 'HOLD')
            
            if action == "SELL":
                price = item['data']['current_price']
                reason = f"[AI] {decision.get('reasoning', 'No reason')}"
                
                if symbol in self.sim.state['positions']:
                    pos = self.sim.state['positions'][symbol]
                    self.sim.execute_sell(symbol, price, pos['qty'], reason)
                    results.append(f"SOLD {symbol}: {reason}")
                    self.sim.log_event("INFO", f"SOLD {symbol}: {reason}")

        # Pass 2: Process BUYS
        for item in final_list:
            symbol = item['symbol']
            decision = batch_decisions.get(symbol, {})
            action = decision.get('action', 'HOLD')
            
            if action == "BUY":
                price = item['data']['current_price']
                reason = f"[AI] {decision.get('reasoning', 'No reason')}"
                
                # Check Position Limit (Max 7) - Check AGAIN because we might have sold something
                if len(self.sim.state['positions']) >= 7:
                    self.sim.log_event("INFO", f"SKIP {symbol}: Max positions (7) reached.")
                    continue

                if symbol not in self.sim.state['positions']:
                    # Position Sizing
                    target_allocation = 10000 
                    capital = self.sim.state['capital']
                    allocation = min(target_allocation, capital)
                    
                    if allocation < price:
                         self.sim.log_event("INFO", f"SKIP {symbol}: Insufficient capital.")
                         continue

                    qty = int(allocation // price)
                    if qty > 0:
                        target = price * 1.05
                        stop_loss = price * 0.98
                        self.sim.execute_buy(symbol, price, qty, "Intraday", reason, stop_loss, target)
                        results.append(f"BOUGHT {symbol}: {reason}")
            
            elif action == "HOLD":
                 # Log HOLDs only for existing positions to reduce noise
                 if symbol in self.sim.state['positions']:
                     reason = f"[AI] {decision.get('reasoning', 'No reason')}"
                     self.sim.log_event("INFO", f"HOLD {symbol}: {reason}")

        if not results:
            self.sim.log_event("INFO", "Scan complete. No trade signals found.")
            
        self.latest_scan_results = market_data_snapshot
        return results

    def close_all_positions_at_market_close(self):
        """Close all open positions at market close (3:30 PM)"""
        for symbol, pos in list(self.sim.state['positions'].items()):
            current_price = self.market.get_live_data(symbol)
            if not current_price:
                current_price = pos['avg_price']  # Fallback to entry price
            
            reason = "Market Close: Squaring off all intraday positions"
            self.sim.execute_sell(symbol, current_price, pos['qty'], reason)
            self.sim.log_event("INFO", f"Closed {symbol} at market close: ₹{current_price}")

    def get_status(self):
        """Returns current dashboard state with REAL-TIME P&L"""
        current_prices = {}
        
        # Fetch live prices for all active positions
        for symbol in self.sim.state['positions'].keys():
            price = self.market.get_live_data(symbol)
            if price:
                current_prices[symbol] = price
                
        state = self.sim.get_dashboard_data(current_prices) 
        state['market_scan'] = self.latest_scan_results
        
        # Add market status
        state['market_open'] = self.is_market_open()
        
        # Add API usage statistics
        state['api_stats'] = self.ai.get_stats()
        
        return state
