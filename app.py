from flask import Flask, jsonify
from flask_cors import CORS
from backend.core.strategy import TradingStrategy
from backend.core.report_generator import DailyReportGenerator
from apscheduler.schedulers.background import BackgroundScheduler
import atexit

app = Flask(__name__)
CORS(app) # Enable CORS for React Frontend

strategy = TradingStrategy()
report_generator = DailyReportGenerator(strategy.sim, strategy.ai)

# Schedule Analysis every 5 minutes
scheduler = BackgroundScheduler()
scheduler.add_job(func=strategy.run_analysis_cycle, trigger="interval", minutes=5, id='market_scan')
scheduler.start()
atexit.register(lambda: scheduler.shutdown())

@app.route('/api/status', methods=['GET'])
def get_status():
    """Returns full dashboard data"""
    data = strategy.get_status()
    
    # Add Next Scan Time
    job = scheduler.get_job('market_scan')
    if job and job.next_run_time:
        data['next_scan_time'] = job.next_run_time.isoformat()
    else:
        data['next_scan_time'] = None
        
    return jsonify(data)

@app.route('/api/scan', methods=['POST'])
def trigger_scan():
    """Manually trigger a market scan"""
    logs = strategy.run_analysis_cycle()
    return jsonify({"status": "success", "logs": logs})

@app.route('/api/daily-report', methods=['GET'])
def get_daily_report():
    """Generate and return comprehensive daily trading report"""
    report = report_generator.generate_daily_report()
    return jsonify(report)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
