import { useEffect, useState } from 'react';
import { getStatus, triggerScan } from './api';
import { DashboardData } from './types';
import { Activity, RefreshCw, Wallet, TrendingUp, DollarSign, History, AlertCircle, BarChart2 } from 'lucide-react';
import { BarChart, Bar, YAxis, Tooltip, ResponsiveContainer, Cell, ReferenceLine } from 'recharts';

function App() {
    const [data, setData] = useState<DashboardData | null>(null);
    const [loading, setLoading] = useState(true);
    const [scanning, setScanning] = useState(false);
    const [timeLeft, setTimeLeft] = useState<string>("--:--");

    const fetchData = async () => {
        try {
            const result = await getStatus();
            setData(result);
        } catch (error) {
            console.error("Failed to fetch status", error);
        } finally {
            setLoading(false);
        }
    };

    const handleScan = async () => {
        setScanning(true);
        try {
            await triggerScan();
            await fetchData(); // Refresh data after scan
        } catch (error) {
            console.error("Scan failed", error);
        } finally {
            setScanning(false);
        }
    };

    // Poll every 5 seconds for real-time updates
    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 5000);
        return () => clearInterval(interval);
    }, []);

    // Countdown Timer Effect
    useEffect(() => {
        if (!data?.next_scan_time) return;

        const timer = setInterval(() => {
            const now = new Date().getTime();
            const next = new Date(data.next_scan_time!).getTime();
            const diff = next - now;

            if (diff <= 0) {
                setTimeLeft("Scanning...");
            } else {
                const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
                const seconds = Math.floor((diff % (1000 * 60)) / 1000);
                setTimeLeft(`${minutes}:${seconds.toString().padStart(2, '0')}`);
            }
        }, 1000);

        return () => clearInterval(timer);
    }, [data?.next_scan_time]);

    if (loading) return <div className="flex h-screen items-center justify-center text-xl text-blue-400">Loading Simulation...</div>;
    if (!data) return <div className="flex h-screen items-center justify-center text-red-500">Backend Offline. Please start 'app.py'</div>;

    return (
        <div className="min-h-screen bg-gray-900 p-6 text-gray-100 font-sans">
            {/* Header */}
            <header className="mb-8 flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-800 pb-6">
                <div>
                    <h1 className="text-3xl font-bold text-blue-400 flex items-center gap-2">
                        <Activity className="h-8 w-8" /> Antigravity Simulation
                    </h1>
                    <div className="flex items-center gap-3 mt-2">
                        <p className="text-gray-400">Indian Stock Market (NSE) • Virtual Capital: ₹50,000</p>
                        <span className={`px-2 py-1 rounded text-xs font-bold ${data.market_open
                            ? 'bg-green-900/50 text-green-400 border border-green-800'
                            : 'bg-red-900/50 text-red-400 border border-red-800'
                            }`}>
                            {data.market_open ? '● MARKET OPEN' : '● MARKET CLOSED'}
                        </span>
                    </div>
                </div>
                <div className="flex items-center gap-4">
                    <div className="text-right hidden md:block">
                        <p className="text-xs text-gray-500 uppercase font-bold">Next Scan In</p>
                        <p className="text-sm font-mono text-green-400">{timeLeft}</p>
                    </div>
                    <button
                        onClick={handleScan}
                        disabled={scanning || !data.market_open}
                        className={`flex items-center gap-2 rounded-lg px-6 py-3 font-bold transition-all shadow-lg ${scanning || !data.market_open ? 'bg-gray-700 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-500 hover:shadow-blue-500/20'
                            }`}
                    >
                        <RefreshCw className={`h-5 w-5 ${scanning ? 'animate-spin' : ''}`} />
                        {scanning ? 'Analyzing Market...' : !data.market_open ? 'Market Closed' : 'Run Manual Scan'}
                    </button>
                    <a
                        href="/report"
                        className="flex items-center gap-2 rounded-lg px-6 py-3 font-bold transition-all shadow-lg bg-purple-600 hover:bg-purple-500 hover:shadow-purple-500/20"
                    >
                        <BarChart2 className="h-5 w-5" />
                        View Daily Report
                    </a>
                </div>
            </header>

            {/* Key Metrics */}
            <div className="grid grid-cols-1 gap-6 md:grid-cols-4 mb-8">
                <StatCard
                    title="Total Portfolio Value"
                    value={`₹${data.portfolio_value.toFixed(2)}`}
                    icon={<TrendingUp className="text-green-400 h-6 w-6" />}
                    subtext={
                        <span className={`font-bold ${data.total_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                            {data.total_pnl >= 0 ? '+' : ''}₹{data.total_pnl.toFixed(2)} ({data.pnl_percent.toFixed(2)}%)
                        </span>
                    }
                />
                <StatCard
                    title="Available Capital"
                    value={`₹${data.capital.toFixed(2)}`}
                    icon={<Wallet className="text-blue-400 h-6 w-6" />}
                />
                <StatCard
                    title="Active Positions"
                    value={data.positions.length.toString()}
                    icon={<Activity className="text-purple-400 h-6 w-6" />}
                />
                <StatCard
                    title="Realized P&L"
                    value={`₹${data.trades.reduce((acc, t) => acc + t.net_pnl, 0).toFixed(2)}`}
                    icon={<DollarSign className="text-yellow-400 h-6 w-6" />}
                />
            </div>

            <div className="grid grid-cols-1 gap-8 lg:grid-cols-3">

                {/* Main Content Column */}
                <div className="lg:col-span-2 space-y-8">

                    {/* Market Pulse Section (Enhanced) */}
                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                        {/* Chart */}
                        <div className="lg:col-span-2 rounded-xl bg-gray-800 shadow-lg border border-gray-700 overflow-hidden">
                            <div className="p-6 border-b border-gray-700">
                                <h2 className="text-xl font-bold text-white flex items-center gap-2">
                                    <BarChart2 className="h-5 w-5 text-orange-400" /> Live Market Pulse (RSI)
                                </h2>
                            </div>

                            {data.market_scan && data.market_scan.length > 0 ? (
                                <div className="p-6">
                                    <div className="h-[300px] w-full">
                                        <ResponsiveContainer width="100%" height="100%">
                                            <BarChart data={data.market_scan}>
                                                <YAxis stroke="#9ca3af" domain={[0, 100]} />
                                                <Tooltip content={<CustomTooltip />} cursor={{ fill: '#374151', opacity: 0.4 }} />
                                                <ReferenceLine y={70} stroke="red" strokeDasharray="3 3" label="Overbought" />
                                                <ReferenceLine y={30} stroke="green" strokeDasharray="3 3" label="Oversold" />
                                                <Bar dataKey="rsi" radius={[4, 4, 0, 0]}>
                                                    {data.market_scan.map((entry, index) => (
                                                        <Cell key={`cell-${index}`} fill={entry.rsi > 70 ? '#ef4444' : entry.rsi < 30 ? '#22c55e' : '#4b5563'} />
                                                    ))}
                                                </Bar>
                                            </BarChart>
                                        </ResponsiveContainer>
                                    </div>
                                </div>
                            ) : (
                                <div className="p-8 text-center text-gray-500 italic">
                                    No market data available yet. Run a scan to populate.
                                </div>
                            )}
                        </div>

                        {/* Top Opportunities Panel */}
                        <div className="rounded-xl bg-gray-800 shadow-lg border border-gray-700 overflow-hidden flex flex-col h-[400px]">
                            <div className="p-6 border-b border-gray-700">
                                <h2 className="text-lg font-bold text-white flex items-center gap-2">
                                    <TrendingUp className="h-5 w-5 text-green-400" /> Key Opportunities
                                </h2>
                            </div>
                            <div className="p-4 flex-1 overflow-y-auto custom-scrollbar space-y-4">
                                {data.market_scan && data.market_scan.length > 0 ? (
                                    <>
                                        <div>
                                            <h3 className="text-xs font-bold text-green-400 uppercase mb-2">Oversold (Buy Watch)</h3>
                                            <div className="space-y-2">
                                                {data.market_scan
                                                    .filter(s => s.rsi < 35)
                                                    .sort((a, b) => a.rsi - b.rsi)
                                                    .slice(0, 3)
                                                    .map(s => (
                                                        <div key={s.symbol} className="bg-gray-900/50 p-2 rounded border border-green-900/30 flex justify-between items-center">
                                                            <span className="font-bold text-sm">{s.symbol}</span>
                                                            <span className="text-green-400 font-mono text-sm">RSI {s.rsi.toFixed(1)}</span>
                                                        </div>
                                                    ))}
                                                {data.market_scan.filter(s => s.rsi < 35).length === 0 && <p className="text-gray-500 text-xs italic">None found</p>}
                                            </div>
                                        </div>

                                        <div>
                                            <h3 className="text-xs font-bold text-red-400 uppercase mb-2">Overbought (Sell Watch)</h3>
                                            <div className="space-y-2">
                                                {data.market_scan
                                                    .filter(s => s.rsi > 65)
                                                    .sort((a, b) => b.rsi - a.rsi)
                                                    .slice(0, 3)
                                                    .map(s => (
                                                        <div key={s.symbol} className="bg-gray-900/50 p-2 rounded border border-red-900/30 flex justify-between items-center">
                                                            <span className="font-bold text-sm">{s.symbol}</span>
                                                            <span className="text-red-400 font-mono text-sm">RSI {s.rsi.toFixed(1)}</span>
                                                        </div>
                                                    ))}
                                                {data.market_scan.filter(s => s.rsi > 65).length === 0 && <p className="text-gray-500 text-xs italic">None found</p>}
                                            </div>
                                        </div>
                                    </>
                                ) : (
                                    <p className="text-gray-500 text-sm italic text-center mt-4">Waiting for scan...</p>
                                )}
                            </div>
                        </div>
                    </div>

                    {/* Open Positions */}
                    <div className="rounded-xl bg-gray-800 shadow-lg border border-gray-700 overflow-hidden">
                        <div className="p-6 border-b border-gray-700 flex justify-between items-center">
                            <h2 className="text-xl font-bold text-white flex items-center gap-2">
                                <Activity className="h-5 w-5 text-blue-400" /> Open Positions
                            </h2>
                        </div>

                        {data.positions.length === 0 ? (
                            <div className="p-12 text-center text-gray-500">
                                <p className="italic">No active positions currently held.</p>
                                <p className="text-sm mt-2">Run a scan to find opportunities.</p>
                            </div>
                        ) : (
                            <div className="overflow-x-auto">
                                <table className="w-full text-left">
                                    <thead className="bg-gray-900/50 text-gray-400 text-sm uppercase font-semibold">
                                        <tr>
                                            <th className="px-6 py-4">Symbol</th>
                                            <th className="px-6 py-4">Side</th>
                                            <th className="px-6 py-4">Qty</th>
                                            <th className="px-6 py-4">Avg Price</th>
                                            <th className="px-6 py-4">Current</th>
                                            <th className="px-6 py-4">P&L</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-gray-700">
                                        {data.positions.map((pos) => (
                                            <tr key={pos.symbol} className="hover:bg-gray-700/30 transition-colors">
                                                <td className="px-6 py-4 font-bold text-blue-300">{pos.symbol}</td>
                                                <td className="px-6 py-4">
                                                    <span className={`px-2 py-1 rounded text-xs font-bold ${pos.side === 'SHORT'
                                                        ? 'bg-red-900/50 text-red-400 border border-red-800'
                                                        : 'bg-green-900/50 text-green-400 border border-green-800'
                                                        }`}>
                                                        {pos.side || 'LONG'}
                                                    </span>
                                                </td>
                                                <td className="px-6 py-4">{pos.qty}</td>
                                                <td className="px-6 py-4">₹{pos.avg_price.toFixed(2)}</td>
                                                <td className="px-6 py-4">₹{pos.current_price.toFixed(2)}</td>
                                                <td className={`px-6 py-4 font-bold ${pos.unrealized_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                                    {pos.unrealized_pnl >= 0 ? '+' : ''}₹{pos.unrealized_pnl.toFixed(2)}
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </div>

                    {/* Trade History */}
                    <div className="rounded-xl bg-gray-800 shadow-lg border border-gray-700 overflow-hidden">
                        <div className="p-6 border-b border-gray-700">
                            <h2 className="text-xl font-bold text-white flex items-center gap-2">
                                <History className="h-5 w-5 text-purple-400" /> Trade History
                            </h2>
                        </div>
                        <div className="max-h-[400px] overflow-y-auto">
                            {data.trades.length === 0 ? (
                                <div className="p-8 text-center text-gray-500 italic">No closed trades yet.</div>
                            ) : (
                                <table className="w-full text-left text-sm">
                                    <thead className="bg-gray-900/50 text-gray-400 sticky top-0">
                                        <tr>
                                            <th className="px-6 py-3">Time</th>
                                            <th className="px-6 py-3">Symbol</th>
                                            <th className="px-6 py-3">Type</th>
                                            <th className="px-6 py-3">Net P&L</th>
                                            <th className="px-6 py-3">Reasoning</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-gray-700">
                                        {data.trades.slice().reverse().map((trade, i) => (
                                            <tr key={i} className="hover:bg-gray-700/30">
                                                <td className="px-6 py-3 text-gray-400">{trade.timestamp.split(' ')[1].split('.')[0]}</td>
                                                <td className="px-6 py-3 font-medium">{trade.symbol}</td>
                                                <td className="px-6 py-3 uppercase text-xs font-bold text-gray-500">{trade.type}</td>
                                                <td className={`px-6 py-3 font-bold ${trade.net_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                                                    {trade.net_pnl >= 0 ? '+' : ''}₹{trade.net_pnl.toFixed(2)}
                                                </td>
                                                <td className="px-6 py-3 text-gray-400 italic truncate max-w-xs" title={trade.reasoning}>
                                                    {trade.reasoning}
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            )}
                        </div>
                    </div>

                    {/* API Usage Statistics */}
                    {data.api_stats && (
                        <div className="rounded-xl bg-gray-800 shadow-lg border border-gray-700 overflow-hidden">
                            <div className="p-6 border-b border-gray-700">
                                <h2 className="text-xl font-bold text-white flex items-center gap-2">
                                    <Activity className="h-5 w-5 text-cyan-400" /> Gemini API Usage
                                </h2>
                            </div>
                            <div className="p-6">
                                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                                    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700">
                                        <p className="text-xs text-gray-400 uppercase font-bold mb-1">Total Pings</p>
                                        <p className="text-2xl font-bold text-cyan-400">{data.api_stats.total_pings}</p>
                                    </div>
                                    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700">
                                        <p className="text-xs text-gray-400 uppercase font-bold mb-1">Today's Usage</p>
                                        <p className="text-2xl font-bold text-blue-400">{data.api_stats.pings_today}</p>
                                    </div>
                                    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700">
                                        <p className="text-xs text-gray-400 uppercase font-bold mb-1">Daily Limit</p>
                                        <p className="text-2xl font-bold text-gray-400">{data.api_stats.daily_limit}</p>
                                    </div>
                                    <div className="bg-gray-900/50 p-4 rounded-lg border border-gray-700">
                                        <p className="text-xs text-gray-400 uppercase font-bold mb-1">Remaining</p>
                                        <p className={`text-2xl font-bold ${(data.api_stats.daily_limit - data.api_stats.pings_today) < 100
                                                ? 'text-red-400'
                                                : (data.api_stats.daily_limit - data.api_stats.pings_today) < 300
                                                    ? 'text-yellow-400'
                                                    : 'text-green-400'
                                            }`}>
                                            {data.api_stats.daily_limit - data.api_stats.pings_today}
                                        </p>
                                    </div>
                                </div>
                                {data.api_stats.last_ping_time && (
                                    <div className="mt-4 text-sm text-gray-400">
                                        <span className="font-bold">Last API Call:</span> {new Date(data.api_stats.last_ping_time).toLocaleString()}
                                    </div>
                                )}
                                <div className="mt-4">
                                    <div className="w-full bg-gray-700 rounded-full h-2">
                                        <div
                                            className={`h-2 rounded-full transition-all ${(data.api_stats.pings_today / data.api_stats.daily_limit) > 0.9
                                                    ? 'bg-red-500'
                                                    : (data.api_stats.pings_today / data.api_stats.daily_limit) > 0.7
                                                        ? 'bg-yellow-500'
                                                        : 'bg-green-500'
                                                }`}
                                            style={{ width: `${Math.min((data.api_stats.pings_today / data.api_stats.daily_limit) * 100, 100)}%` }}
                                        />
                                    </div>
                                    <p className="text-xs text-gray-500 mt-2 text-center">
                                        {((data.api_stats.pings_today / data.api_stats.daily_limit) * 100).toFixed(1)}% of daily quota used
                                    </p>
                                </div>
                            </div>
                        </div>
                    )}

                </div>

                {/* Sidebar: Live Logs */}
                <div className="rounded-xl bg-gray-800 shadow-lg border border-gray-700 h-[calc(100vh-140px)] flex flex-col">
                    <div className="p-6 border-b border-gray-700 bg-gray-800 rounded-t-xl">
                        <h2 className="text-xl font-bold text-white flex items-center gap-2">
                            <AlertCircle className="h-5 w-5 text-yellow-400" /> Live Decision Logs
                        </h2>
                    </div>
                    <div className="flex-1 overflow-y-auto p-4 space-y-4 custom-scrollbar">
                        {data.logs.length === 0 ? (
                            <p className="text-gray-500 italic text-center mt-10">Waiting for market analysis...</p>
                        ) : (
                            data.logs.slice().reverse().map((log, i) => (
                                <div key={i} className="bg-gray-900/50 rounded-lg p-4 border border-gray-700/50 text-sm">
                                    <div className="flex justify-between items-start mb-2">
                                        <span className={`px-2 py-0.5 rounded text-xs font-bold uppercase ${log.action === 'BUY' ? 'bg-green-900/50 text-green-400 border border-green-800' :
                                            log.action === 'SHORT' ? 'bg-orange-900/50 text-orange-400 border border-orange-800' :
                                                log.action === 'SELL' ? 'bg-red-900/50 text-red-400 border border-red-800' :
                                                    log.action === 'AI_PING' ? 'bg-purple-900/50 text-purple-400 border border-purple-800 animate-pulse' :
                                                        'bg-blue-900/50 text-blue-400'
                                            }`}>
                                            {log.action}
                                        </span>
                                        <span className="text-xs text-gray-500">{log.timestamp.split(' ')[1].split('.')[0]}</span>
                                    </div>
                                    <div className="font-bold text-gray-200 mb-1">
                                        {log.symbol} {log.quantity && `• ${log.quantity} Qty`} {log.price && `• @ ₹${log.price.toFixed(2)}`}
                                    </div>
                                    <p className="text-gray-400 italic mb-2">"{log.reasoning}"</p>
                                    {log.plan && (
                                        <div className="text-xs text-gray-500 border-t border-gray-800 pt-2 mt-2">
                                            🎯 Plan: {log.plan}
                                        </div>
                                    )}
                                </div>
                            ))
                        )}
                    </div>
                </div>

            </div>
        </div>
    );
}

// Custom Tooltip Component
const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload;
        return (
            <div className="bg-gray-800 border border-gray-700 p-4 rounded-lg shadow-xl text-sm">
                <p className="text-lg font-bold text-white mb-2">{data.symbol}</p>
                <div className="space-y-1">
                    <p className="flex justify-between gap-4">
                        <span className="text-gray-400">Price:</span>
                        <span className="font-mono text-white">₹{data.current_price.toFixed(2)}</span>
                    </p>
                    <p className="flex justify-between gap-4">
                        <span className="text-gray-400">RSI (14):</span>
                        <span className={`font-bold ${data.rsi > 70 ? 'text-red-400' : data.rsi < 30 ? 'text-green-400' : 'text-blue-400'}`}>
                            {data.rsi.toFixed(2)}
                        </span>
                    </p>
                    <p className="flex justify-between gap-4">
                        <span className="text-gray-400">MACD:</span>
                        <span className={data.macd > data.macd_signal ? 'text-green-400' : 'text-red-400'}>
                            {data.macd > data.macd_signal ? 'Bullish' : 'Bearish'}
                        </span>
                    </p>
                    <p className="flex justify-between gap-4">
                        <span className="text-gray-400">Trend (EMA):</span>
                        <span className={data.current_price > data.ema_50 ? 'text-green-400' : 'text-red-400'}>
                            {data.current_price > data.ema_50 ? 'Uptrend' : 'Downtrend'}
                        </span>
                    </p>
                </div>
            </div>
        );
    }
    return null;
};

function StatCard({ title, value, icon, subtext }: { title: string, value: string, icon: React.ReactNode, subtext?: React.ReactNode }) {
    return (
        <div className="rounded-xl bg-gray-800 p-6 shadow-lg border border-gray-700 flex items-start justify-between hover:border-blue-500/30 transition-colors">
            <div>
                <h3 className="text-sm font-medium text-gray-400 uppercase tracking-wider">{title}</h3>
                <p className="mt-2 text-2xl font-bold text-white">{value}</p>
                {subtext && <p className="mt-1 text-sm">{subtext}</p>}
            </div>
            <div className="rounded-lg bg-gray-700/30 p-3 border border-gray-600/30">
                {icon}
            </div>
        </div>
    );
}

export default App;
