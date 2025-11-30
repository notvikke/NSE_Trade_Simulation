import { useEffect, useState } from 'react';
import { getDailyReport } from './api';
import { ArrowLeft, TrendingUp, TrendingDown, Award, AlertTriangle, Target, Clock, DollarSign, BarChart3, Lightbulb } from 'lucide-react';

interface DailyReport {
    date: string;
    summary: {
        total_trades: number;
        winning_trades: number;
        losing_trades: number;
        win_rate: number;
        total_pnl: number;
        total_fees: number;
        net_pnl: number;
        avg_win: number;
        avg_loss: number;
        profit_factor: number;
    };
    breakdown: {
        stop_loss_exits: number;
        time_exits: number;
        profit_exits: number;
        market_close_exits: number;
        long_trades: number;
        short_trades: number;
    };
    trades: any[];
    best_trade: any;
    worst_trade: any;
    ai_analysis: {
        performance_grade: string;
        strengths: string[];
        weaknesses: string[];
        key_insights: string[];
        recommendations: Array<{
            category: string;
            issue: string;
            suggestion: string;
            priority: string;
        }>;
        tomorrow_focus: string;
    };
}

function Report() {
    const [report, setReport] = useState<DailyReport | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchReport = async () => {
            try {
                const data = await getDailyReport();
                setReport(data);
            } catch (error) {
                console.error('Failed to fetch report', error);
            } finally {
                setLoading(false);
            }
        };
        fetchReport();
    }, []);

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-900 flex items-center justify-center">
                <div className="text-xl text-blue-400">Generating Daily Report...</div>
            </div>
        );
    }

    if (!report) {
        return (
            <div className="min-h-screen bg-gray-900 flex items-center justify-center">
                <div className="text-xl text-red-400">Failed to load report</div>
            </div>
        );
    }

    const gradeColor = {
        'A': 'text-green-400',
        'B': 'text-blue-400',
        'C': 'text-yellow-400',
        'D': 'text-orange-400',
        'F': 'text-red-400'
    }[report.ai_analysis.performance_grade[0]] || 'text-gray-400';

    return (
        <div className="min-h-screen bg-gray-900 p-6 text-gray-100">
            {/* Header */}
            <div className="mb-8">
                <a href="/" className="inline-flex items-center gap-2 text-blue-400 hover:text-blue-300 mb-4">
                    <ArrowLeft className="h-5 w-5" />
                    Back to Dashboard
                </a>
                <h1 className="text-4xl font-bold text-white flex items-center gap-3">
                    <BarChart3 className="h-10 w-10 text-blue-400" />
                    Daily Trading Report
                </h1>
                <p className="text-gray-400 mt-2">{new Date(report.date).toLocaleDateString('en-IN', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}</p>
            </div>

            {/* Performance Grade */}
            <div className="mb-8 bg-gradient-to-r from-gray-800 to-gray-900 rounded-xl p-8 border border-gray-700 text-center">
                <h2 className="text-xl text-gray-400 mb-2">Performance Grade</h2>
                <div className={`text-8xl font-bold ${gradeColor}`}>
                    {report.ai_analysis.performance_grade}
                </div>
            </div>

            {/* Summary Stats */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
                <StatCard
                    title="Total Trades"
                    value={report.summary.total_trades.toString()}
                    icon={<BarChart3 className="h-6 w-6 text-blue-400" />}
                    subtext={`${report.summary.winning_trades} wins, ${report.summary.losing_trades} losses`}
                />
                <StatCard
                    title="Win Rate"
                    value={`${report.summary.win_rate.toFixed(1)}%`}
                    icon={<Target className="h-6 w-6 text-green-400" />}
                    subtext={report.summary.win_rate >= 60 ? 'Excellent' : report.summary.win_rate >= 50 ? 'Good' : 'Needs Work'}
                />
                <StatCard
                    title="Net P&L"
                    value={`₹${report.summary.net_pnl.toFixed(2)}`}
                    icon={report.summary.net_pnl >= 0 ? <TrendingUp className="h-6 w-6 text-green-400" /> : <TrendingDown className="h-6 w-6 text-red-400" />}
                    subtext={`Fees: ₹${report.summary.total_fees.toFixed(2)}`}
                    valueColor={report.summary.net_pnl >= 0 ? 'text-green-400' : 'text-red-400'}
                />
                <StatCard
                    title="Profit Factor"
                    value={report.summary.profit_factor.toFixed(2)}
                    icon={<DollarSign className="h-6 w-6 text-yellow-400" />}
                    subtext={`Avg Win: ₹${report.summary.avg_win.toFixed(2)} | Avg Loss: ₹${report.summary.avg_loss.toFixed(2)}`}
                />
            </div>

            {/* Trade Breakdown */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                {/* Exit Breakdown */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                    <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                        <Clock className="h-5 w-5 text-purple-400" />
                        Exit Breakdown
                    </h3>
                    <div className="space-y-3">
                        <BreakdownItem label="Profit Targets Hit" value={report.breakdown.profit_exits} color="text-green-400" />
                        <BreakdownItem label="Stop Losses Hit" value={report.breakdown.stop_loss_exits} color="text-red-400" />
                        <BreakdownItem label="Time-Based Exits" value={report.breakdown.time_exits} color="text-yellow-400" />
                        <BreakdownItem label="Market Close Exits" value={report.breakdown.market_close_exits} color="text-blue-400" />
                    </div>
                </div>

                {/* Position Types */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                    <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                        <TrendingUp className="h-5 w-5 text-green-400" />
                        Position Types
                    </h3>
                    <div className="space-y-3">
                        <BreakdownItem label="LONG Trades" value={report.breakdown.long_trades} color="text-green-400" />
                        <BreakdownItem label="SHORT Trades" value={report.breakdown.short_trades} color="text-orange-400" />
                    </div>
                </div>
            </div>

            {/* Best & Worst Trades */}
            {(report.best_trade || report.worst_trade) && (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                    {report.best_trade && (
                        <div className="bg-gradient-to-br from-green-900/20 to-gray-800 rounded-xl p-6 border border-green-800">
                            <h3 className="text-xl font-bold text-green-400 mb-4 flex items-center gap-2">
                                <Award className="h-5 w-5" />
                                Best Trade
                            </h3>
                            <TradeCard trade={report.best_trade} />
                        </div>
                    )}
                    {report.worst_trade && (
                        <div className="bg-gradient-to-br from-red-900/20 to-gray-800 rounded-xl p-6 border border-red-800">
                            <h3 className="text-xl font-bold text-red-400 mb-4 flex items-center gap-2">
                                <AlertTriangle className="h-5 w-5" />
                                Worst Trade
                            </h3>
                            <TradeCard trade={report.worst_trade} />
                        </div>
                    )}
                </div>
            )}

            {/* AI Analysis */}
            <div className="space-y-6">
                {/* Strengths & Weaknesses */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <div className="bg-gradient-to-br from-green-900/20 to-gray-800 rounded-xl p-6 border border-green-800">
                        <h3 className="text-xl font-bold text-green-400 mb-4">✅ Strengths</h3>
                        <ul className="space-y-2">
                            {report.ai_analysis.strengths.map((strength, i) => (
                                <li key={i} className="text-gray-300 flex items-start gap-2">
                                    <span className="text-green-400 mt-1">•</span>
                                    <span>{strength}</span>
                                </li>
                            ))}
                        </ul>
                    </div>

                    <div className="bg-gradient-to-br from-red-900/20 to-gray-800 rounded-xl p-6 border border-red-800">
                        <h3 className="text-xl font-bold text-red-400 mb-4">⚠️ Weaknesses</h3>
                        <ul className="space-y-2">
                            {report.ai_analysis.weaknesses.map((weakness, i) => (
                                <li key={i} className="text-gray-300 flex items-start gap-2">
                                    <span className="text-red-400 mt-1">•</span>
                                    <span>{weakness}</span>
                                </li>
                            ))}
                        </ul>
                    </div>
                </div>

                {/* Key Insights */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                    <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                        <Lightbulb className="h-5 w-5 text-yellow-400" />
                        Key Insights
                    </h3>
                    <ul className="space-y-2">
                        {report.ai_analysis.key_insights.map((insight, i) => (
                            <li key={i} className="text-gray-300 flex items-start gap-2">
                                <span className="text-yellow-400 mt-1">💡</span>
                                <span>{insight}</span>
                            </li>
                        ))}
                    </ul>
                </div>

                {/* Recommendations */}
                <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
                    <h3 className="text-xl font-bold text-white mb-4">🎯 Recommendations</h3>
                    <div className="space-y-4">
                        {report.ai_analysis.recommendations.map((rec, i) => (
                            <div key={i} className="bg-gray-900/50 rounded-lg p-4 border border-gray-700">
                                <div className="flex items-start justify-between mb-2">
                                    <span className="px-2 py-1 rounded text-xs font-bold bg-blue-900/50 text-blue-400 border border-blue-800">
                                        {rec.category}
                                    </span>
                                    <span className={`px-2 py-1 rounded text-xs font-bold ${rec.priority === 'High' ? 'bg-red-900/50 text-red-400 border border-red-800' :
                                            rec.priority === 'Medium' ? 'bg-yellow-900/50 text-yellow-400 border border-yellow-800' :
                                                'bg-gray-700 text-gray-400'
                                        }`}>
                                        {rec.priority} Priority
                                    </span>
                                </div>
                                <p className="text-gray-400 text-sm mb-2"><strong>Issue:</strong> {rec.issue}</p>
                                <p className="text-green-400 text-sm"><strong>Suggestion:</strong> {rec.suggestion}</p>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Tomorrow's Focus */}
                <div className="bg-gradient-to-r from-blue-900/30 to-purple-900/30 rounded-xl p-6 border border-blue-700">
                    <h3 className="text-xl font-bold text-white mb-2">🔮 Tomorrow's Focus</h3>
                    <p className="text-lg text-blue-300">{report.ai_analysis.tomorrow_focus}</p>
                </div>
            </div>
        </div>
    );
}

function StatCard({ title, value, icon, subtext, valueColor = 'text-white' }: { title: string; value: string; icon: React.ReactNode; subtext?: string; valueColor?: string }) {
    return (
        <div className="bg-gray-800 rounded-xl p-6 border border-gray-700">
            <div className="flex items-start justify-between mb-2">
                <h3 className="text-sm font-medium text-gray-400 uppercase">{title}</h3>
                {icon}
            </div>
            <p className={`text-3xl font-bold ${valueColor} mb-1`}>{value}</p>
            {subtext && <p className="text-sm text-gray-500">{subtext}</p>}
        </div>
    );
}

function BreakdownItem({ label, value, color }: { label: string; value: number; color: string }) {
    return (
        <div className="flex justify-between items-center">
            <span className="text-gray-400">{label}</span>
            <span className={`font-bold ${color}`}>{value}</span>
        </div>
    );
}

function TradeCard({ trade }: { trade: any }) {
    return (
        <div className="space-y-2">
            <div className="flex justify-between">
                <span className="text-gray-400">Symbol:</span>
                <span className="font-bold text-white">{trade.symbol}</span>
            </div>
            <div className="flex justify-between">
                <span className="text-gray-400">P&L:</span>
                <span className={`font-bold ${trade.net_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {trade.net_pnl >= 0 ? '+' : ''}₹{trade.net_pnl.toFixed(2)}
                </span>
            </div>
            <div className="flex justify-between">
                <span className="text-gray-400">Entry:</span>
                <span className="text-white">₹{trade.buy_price.toFixed(2)}</span>
            </div>
            <div className="flex justify-between">
                <span className="text-gray-400">Exit:</span>
                <span className="text-white">₹{trade.sell_price.toFixed(2)}</span>
            </div>
            <div className="text-xs text-gray-500 italic mt-2 pt-2 border-t border-gray-700">
                {trade.reasoning}
            </div>
        </div>
    );
}

export default Report;
