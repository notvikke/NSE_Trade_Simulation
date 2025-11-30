import csv
import os
from datetime import datetime

class DataRecorder:
    def __init__(self):
        self.data_dir = "data"
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
    def log_market_snapshot(self, analysis):
        """
        Saves the analysis data (Price, RSI, MACD, etc.) to a daily CSV file.
        """
        if not analysis:
            return

        date_str = datetime.now().strftime("%Y-%m-%d")
        filename = f"{self.data_dir}/market_data_{date_str}.csv"
        
        # Add timestamp to the record
        record = analysis.copy()
        record['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Define columns order
        fieldnames = ['timestamp', 'symbol', 'current_price', 'volume', 'rsi', 'macd', 'macd_signal', 'ema_50', 'ema_200']
        
        # Ensure we only write known fields
        filtered_record = {k: record.get(k, '') for k in fieldnames}
        
        file_exists = os.path.isfile(filename)
        
        try:
            with open(filename, 'a', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                
                if not file_exists:
                    writer.writeheader()
                    
                writer.writerow(filtered_record)
        except Exception as e:
            print(f"Error recording data: {e}")
