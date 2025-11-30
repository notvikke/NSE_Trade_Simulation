export interface Position {
    symbol: string;
    qty: number;
    avg_price: number;
    current_price: number;
    value: number;
    unrealized_pnl: number;
    type: string;
    side?: string;  // NEW: "LONG" or "SHORT"
}

export interface Trade {
    timestamp: string;
    symbol: string;
    type: string;
    quantity: number;
    buy_price: number;
    sell_price: number;
    gross_pnl: number;
    net_pnl: number;
    charges: number;
    reasoning: string;
}

export interface LogEntry {
    timestamp: string;
    action: string;
    symbol: string;
    quantity?: number;
    price?: number;
    reasoning: string;
    plan?: string;
    side?: string;  // NEW: "LONG" or "SHORT"
}

export interface ApiStats {
    total_pings: number;
    last_ping_time?: string;
    pings_today: number;
    daily_limit: number;
}

export interface DashboardData {
    capital: number;
    portfolio_value: number;
    total_pnl: number;
    pnl_percent: number;
    positions: Position[];
    trades: Trade[];
    logs: LogEntry[];
    next_scan_time?: string;
    market_scan?: MarketMetric[];
    market_open?: boolean;  // NEW: Market status
    api_stats?: ApiStats;  // NEW: API usage tracking
}

export interface MarketMetric {
    symbol: string;
    current_price: number;
    rsi: number;
    macd: number;
    macd_signal: number;
    ema_50: number;
    ema_200: number;
    volume: number;
}
