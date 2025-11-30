from datetime import datetime
import json

class DailyReportGenerator:
    def __init__(self, simulation_engine, llm_trader):
        self.sim = simulation_engine
        self.ai = llm_trader
    
    def generate_daily_report(self):
        """Generate comprehensive daily trading report with AI analysis"""
        
        # Get today's trades
        today = datetime.now().strftime("%Y-%m-%d")
        today_trades = [t for t in self.sim.state['trades'] if t['timestamp'].startswith(today)]
        
        # Calculate statistics
        total_trades = len(today_trades)
        winning_trades = [t for t in today_trades if t['net_pnl'] > 0]
        losing_trades = [t for t in today_trades if t['net_pnl'] <= 0]
        
        total_pnl = sum(t['net_pnl'] for t in today_trades)
        total_fees = sum(t['charges'] for t in today_trades)
        
        win_rate = (len(winning_trades) / total_trades * 100) if total_trades > 0 else 0
        
        avg_win = sum(t['net_pnl'] for t in winning_trades) / len(winning_trades) if winning_trades else 0
        avg_loss = sum(t['net_pnl'] for t in losing_trades) / len(losing_trades) if losing_trades else 0
        
        # Categorize trades by exit reason
        stop_loss_exits = [t for t in today_trades if 'STOP LOSS' in t['reasoning']]
        time_exits = [t for t in today_trades if 'TIME EXIT' in t['reasoning']]
        profit_exits = [t for t in today_trades if 'PROFIT TARGET' in t['reasoning']]
        market_close_exits = [t for t in today_trades if 'MARKET CLOSE' in t['reasoning']]
        
        # Get position types
        long_trades = [t for t in today_trades if 'LONG' in t.get('reasoning', '')]
        short_trades = [t for t in today_trades if 'SHORT' in t.get('reasoning', '')]
        
        report = {
            "date": today,
            "summary": {
                "total_trades": total_trades,
                "winning_trades": len(winning_trades),
                "losing_trades": len(losing_trades),
                "win_rate": round(win_rate, 2),
                "total_pnl": round(total_pnl, 2),
                "total_fees": round(total_fees, 2),
                "net_pnl": round(total_pnl, 2),
                "avg_win": round(avg_win, 2),
                "avg_loss": round(avg_loss, 2),
                "profit_factor": round(abs(avg_win / avg_loss), 2) if avg_loss != 0 else 0
            },
            "breakdown": {
                "stop_loss_exits": len(stop_loss_exits),
                "time_exits": len(time_exits),
                "profit_exits": len(profit_exits),
                "market_close_exits": len(market_close_exits),
                "long_trades": len(long_trades),
                "short_trades": len(short_trades)
            },
            "trades": today_trades,
            "best_trade": max(today_trades, key=lambda t: t['net_pnl']) if today_trades else None,
            "worst_trade": min(today_trades, key=lambda t: t['net_pnl']) if today_trades else None
        }
        
        # Generate AI insights
        report['ai_analysis'] = self.generate_ai_insights(report)
        
        return report
    
    def generate_ai_insights(self, report):
        """Use AI to analyze the day's performance and suggest improvements"""
        
        summary = report['summary']
        breakdown = report['breakdown']
        
        prompt = f"""
        You are a professional trading coach analyzing today's trading performance.
        
        **Today's Results:**
        - Total Trades: {summary['total_trades']}
        - Win Rate: {summary['win_rate']}%
        - Net P&L: ₹{summary['net_pnl']}
        - Average Win: ₹{summary['avg_win']}
        - Average Loss: ₹{summary['avg_loss']}
        - Profit Factor: {summary['profit_factor']}
        
        **Exit Breakdown:**
        - Profit Targets Hit: {breakdown['profit_exits']}
        - Stop Losses Hit: {breakdown['stop_loss_exits']}
        - Time-Based Exits: {breakdown['time_exits']}
        - Market Close Exits: {breakdown['market_close_exits']}
        
        **Position Types:**
        - LONG trades: {breakdown['long_trades']}
        - SHORT trades: {breakdown['short_trades']}
        
        Provide a detailed analysis in JSON format:
        {{
            "performance_grade": "A/B/C/D/F",
            "strengths": ["List 2-3 things that went well"],
            "weaknesses": ["List 2-3 things that need improvement"],
            "key_insights": ["2-3 important observations about today's trading"],
            "recommendations": [
                {{
                    "category": "Risk Management/Entry Timing/Exit Strategy/Position Sizing",
                    "issue": "What's the problem?",
                    "suggestion": "Specific actionable improvement",
                    "priority": "High/Medium/Low"
                }}
            ],
            "tomorrow_focus": "One key thing to focus on tomorrow"
        }}
        
        Be specific, actionable, and honest. If performance was poor, say so and explain why.
        """
        
        try:
            response = self.ai.model.generate_content(prompt)
            raw_text = response.text.replace('```json', '').replace('```', '').strip()
            analysis = json.loads(raw_text)
            return analysis
        except Exception as e:
            return {
                "performance_grade": "N/A",
                "strengths": ["Unable to generate AI analysis"],
                "weaknesses": [f"Error: {str(e)}"],
                "key_insights": ["Manual review recommended"],
                "recommendations": [],
                "tomorrow_focus": "Review trading logs manually"
            }
