from datetime import datetime
import json
import os
from .fees import ZerodhaFeeCalculator

class SimulationEngine:
    def __init__(self, initial_capital=50000):
        self.state_file = "simulation_state.json"
        self.fee_calc = ZerodhaFeeCalculator()
        self.initial_capital = initial_capital
        
        # Load or Initialize State
        self.state = self.load_state()

    def load_state(self):
        if os.path.exists(self.state_file):
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    
                    # Ensure api_stats exists (for backward compatibility with old state files)
                    if 'api_stats' not in state:
                        state['api_stats'] = {
                            "total_pings": 0,
                            "last_ping_time": None,
                            "pings_today": 0,
                            "last_reset_date": str(datetime.now().date())
                        }
                        # Save the updated state
                        with open(self.state_file, 'w') as f_write:
                            json.dump(state, f_write, indent=4)
                    
                    return state
            except:
                pass
        
        # Default State
        return {
            "capital": self.initial_capital,
            "start_date": str(datetime.now().date()),
            "positions": {},  # {symbol: {qty, avg_price, type, entry_time}}
            "trades": [],     # History of closed trades
            "logs": [],       # Detailed logs with reasoning
            "api_stats": {    # API usage tracking
                "total_pings": 0,
                "last_ping_time": None,
                "pings_today": 0,
                "last_reset_date": str(datetime.now().date())
            }
        }

    def save_state(self):
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=4)

    def execute_buy(self, symbol, price, quantity, trade_type, reasoning, stop_loss, target, position_side="LONG"):
        """
        Execute a BUY order (can be LONG or SHORT cover)
        position_side: "LONG" (normal buy) or "SHORT" (this is actually opening a short position)
        """
        cost = price * quantity
        
        # 1. Risk Check: Do we have enough capital?
        if cost > self.state['capital']:
            return {"status": "failed", "reason": "Insufficient Capital"}

        # 2. Execute
        self.state['capital'] -= cost
        
        # 3. Update Positions
        if symbol in self.state['positions']:
            old_pos = self.state['positions'][symbol]
            total_qty = old_pos['qty'] + quantity
            avg_price = ((old_pos['qty'] * old_pos['avg_price']) + (quantity * price)) / total_qty
            self.state['positions'][symbol] = {
                "qty": total_qty,
                "avg_price": avg_price,
                "type": trade_type,
                "side": position_side,
                "entry_time": str(datetime.now())
            }
        else:
            self.state['positions'][symbol] = {
                "qty": quantity,
                "avg_price": price,
                "type": trade_type,
                "side": position_side,  # NEW: Track if LONG or SHORT
                "entry_time": str(datetime.now())
            }

        # 4. Log
        action_label = "SHORT" if position_side == "SHORT" else "BUY"
        log_entry = {
            "timestamp": str(datetime.now()),
            "action": action_label,
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "reasoning": reasoning,
            "plan": f"Target: {target}, SL: {stop_loss}",
            "side": position_side
        }
        self.state['logs'].append(log_entry)
        self.save_state()
        return {"status": "success", "data": log_entry}

    def execute_sell(self, symbol, price, quantity, reasoning):
        if symbol not in self.state['positions']:
            return {"status": "failed", "reason": "No position found"}
        
        pos = self.state['positions'][symbol]
        if pos['qty'] < quantity:
            return {"status": "failed", "reason": "Insufficient quantity"}

        # 1. Calculate Fees
        trade_type = pos['type']
        buy_price = pos['avg_price']
        
        if trade_type == "Intraday":
            fees = self.fee_calc.calculate_intraday(buy_price, price, quantity)
        else:
            fees = self.fee_calc.calculate_delivery(buy_price, price, quantity)

        # 2. Credit Capital (Principal + Net P&L)
        # Net P&L = (Sell - Buy) - Charges
        # Cash Back = (Buy * Qty) + Net P&L
        principal = buy_price * quantity
        cash_back = principal + fees['net_pnl']
        self.state['capital'] += cash_back

        # 3. Update Position
        pos['qty'] -= quantity
        if pos['qty'] <= 0:
            del self.state['positions'][symbol]

        # 4. Record Trade History
        trade_record = {
            "timestamp": str(datetime.now()),
            "symbol": symbol,
            "type": trade_type,
            "quantity": quantity,
            "buy_price": buy_price,
            "sell_price": price,
            "gross_pnl": fees['gross_pnl'],
            "net_pnl": fees['net_pnl'],
            "charges": fees['total_charges'],
            "reasoning": reasoning
        }
        self.state['trades'].append(trade_record)
        
        # 5. Log
        log_entry = {
            "timestamp": str(datetime.now()),
            "action": "SELL",
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "pnl": fees['net_pnl'],
            "reasoning": reasoning
        }
        self.state['logs'].append(log_entry)
        
        self.save_state()
        return {"status": "success", "data": trade_record}

    def get_dashboard_data(self, current_prices):
        """
        Compiles all data for the frontend.
        """
        # Calculate Portfolio Value
        holdings_value = 0
        open_positions = []
        
        for sym, pos in self.state['positions'].items():
            curr_price = current_prices.get(sym, pos['avg_price'])
            val = pos['qty'] * curr_price
            holdings_value += val
            
            # Unrealized P&L (inverted for SHORT positions)
            position_side = pos.get('side', 'LONG')  # Default to LONG for old positions
            if position_side == "SHORT":
                # For shorts: profit when price drops, loss when price rises
                unrealized = (pos['avg_price'] - curr_price) * pos['qty']
            else:
                # For longs: profit when price rises, loss when price drops
                unrealized = (curr_price - pos['avg_price']) * pos['qty']
            
            open_positions.append({
                "symbol": sym,
                "qty": pos['qty'],
                "avg_price": pos['avg_price'],
                "current_price": curr_price,
                "value": val,
                "unrealized_pnl": unrealized,
                "type": pos['type'],
                "side": position_side  # NEW: Include side in dashboard data
            })

        total_value = self.state['capital'] + holdings_value
        total_pnl = total_value - self.initial_capital
        
        return {
            "capital": self.state['capital'],
            "portfolio_value": total_value,
            "total_pnl": total_pnl,
            "pnl_percent": (total_pnl / self.initial_capital) * 100,
            "positions": open_positions,
            "trades": self.state['trades'],
            "logs": self.state['logs'][-50:] # Last 50 logs
        }

    def log_event(self, action, message):
        """Logs a generic event (Scan, Info, Error)"""
        entry = {
            "timestamp": str(datetime.now()),
            "action": action,
            "symbol": "MARKET",
            "reasoning": message,
            "price": 0,
            "quantity": 0
        }
        self.state['logs'].append(entry)
        self.save_state()
