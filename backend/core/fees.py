import math

class ZerodhaFeeCalculator:
    """
    Accurate Fee Calculator for Zerodha (Equity) as per User Specifications.
    """
    
    def calculate_intraday(self, buy_price, sell_price, quantity):
        turnover = (buy_price + sell_price) * quantity
        
        # Brokerage: Flat ₹20 or 0.03% (whichever is lower) per executed order
        buy_brokerage = min(20, buy_price * quantity * 0.0003)
        sell_brokerage = min(20, sell_price * quantity * 0.0003)
        brokerage = buy_brokerage + sell_brokerage
        
        # STT: 0.025% on the SELL Side only
        stt = round(sell_price * quantity * 0.00025)
        
        # Transaction Charges (NSE): 0.00325% (Standard NSE rate)
        txn_charges = turnover * 0.0000325
        
        # SEBI Charges: ₹10 / crore (0.0001%)
        sebi_charges = turnover * 0.000001
        
        # Stamp Duty: 0.003% on BUY side only
        stamp_duty = round(buy_price * quantity * 0.00003)
        
        # GST: 18% on (Brokerage + SEBI + Txn Charges)
        gst = (brokerage + txn_charges + sebi_charges) * 0.18
        
        total_charges = brokerage + stt + txn_charges + sebi_charges + stamp_duty + gst
        
        gross_pnl = (sell_price - buy_price) * quantity
        net_pnl = gross_pnl - total_charges
        
        return {
            "type": "Intraday",
            "turnover": turnover,
            "brokerage": round(brokerage, 2),
            "stt": round(stt, 2),
            "txn_charges": round(txn_charges, 2),
            "gst": round(gst, 2),
            "sebi_charges": round(sebi_charges, 2),
            "stamp_duty": round(stamp_duty, 2),
            "dp_charges": 0,
            "total_charges": round(total_charges, 2),
            "gross_pnl": round(gross_pnl, 2),
            "net_pnl": round(net_pnl, 2)
        }

    def calculate_delivery(self, buy_price, sell_price, quantity):
        turnover = (buy_price + sell_price) * quantity
        
        # Brokerage: ₹0 for delivery
        brokerage = 0
        
        # STT: 0.1% on BUY & SELL
        stt = round(turnover * 0.001)
        
        # Transaction Charges (NSE): 0.00325%
        txn_charges = turnover * 0.0000325
        
        # SEBI Charges: ₹10 / crore
        sebi_charges = turnover * 0.000001
        
        # Stamp Duty: 0.015% on BUY side
        stamp_duty = round(buy_price * quantity * 0.00015)
        
        # DP Charges: ₹15.34 on SELL side (approx ₹13.5 + GST)
        dp_charges = 15.34
        
        # GST: 18% on (Brokerage + SEBI + Txn)
        # Note: DP charges usually include GST, but for calculation breakdown we separate if needed. 
        # Zerodha calculator usually adds GST on Brokerage+Txn+SEBI separately.
        gst = (brokerage + txn_charges + sebi_charges) * 0.18
        
        total_charges = brokerage + stt + txn_charges + sebi_charges + stamp_duty + gst + dp_charges
        
        gross_pnl = (sell_price - buy_price) * quantity
        net_pnl = gross_pnl - total_charges
        
        return {
            "type": "Delivery",
            "turnover": turnover,
            "brokerage": 0,
            "stt": round(stt, 2),
            "txn_charges": round(txn_charges, 2),
            "gst": round(gst, 2),
            "sebi_charges": round(sebi_charges, 2),
            "stamp_duty": round(stamp_duty, 2),
            "dp_charges": dp_charges,
            "total_charges": round(total_charges, 2),
            "gross_pnl": round(gross_pnl, 2),
            "net_pnl": round(net_pnl, 2)
        }
