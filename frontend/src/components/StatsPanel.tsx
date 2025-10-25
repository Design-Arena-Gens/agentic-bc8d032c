import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { TrendingUp, TrendingDown, Target, Award, AlertCircle, Database } from 'lucide-react';
import { apiClient, TradingStats } from '../lib/api';

export default function StatsPanel() {
  const [stats, setStats] = useState<TradingStats | null>(null);
  const [memoryStats, setMemoryStats] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadStats();
  }, []);

  const loadStats = async () => {
    try {
      const [tradingData, memoryData] = await Promise.all([
        apiClient.getTradingStats(),
        apiClient.getMemoryStats(),
      ]);
      setStats(tradingData);
      setMemoryStats(memoryData);
    } catch (err) {
      console.error('Failed to load stats:', err);
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="text-center py-12 text-slate-400">
        <Database className="w-12 h-12 animate-pulse mx-auto mb-4" />
        <p>Loading statistics...</p>
      </div>
    );
  }

  const winRate = stats?.win_rate || 0;
  const profitFactor =
    stats && stats.average_loss !== 0
      ? Math.abs(stats.average_win / stats.average_loss)
      : 0;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card className="bg-slate-800 border-slate-700">
          <CardHeader>
            <CardTitle className="text-white flex items-center gap-2">
              <Award className="w-5 h-5 text-yellow-500" />
              Performance Overview
            </CardTitle>
            <CardDescription className="text-slate-400">
              Key trading performance metrics
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-slate-400">Win Rate</span>
                <span className="text-white font-semibold">{winRate.toFixed(1)}%</span>
              </div>
              <Progress value={winRate} className="h-2" />
            </div>

            <div className="bg-slate-900 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-slate-400">Total Trades</span>
                <Target className="w-5 h-5 text-blue-500" />
              </div>
              <p className="text-2xl font-bold text-white">{stats?.total_trades || 0}</p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="bg-slate-900 rounded-lg p-3">
                <div className="flex items-center gap-2 mb-1">
                  <TrendingUp className="w-4 h-4 text-green-500" />
                  <span className="text-slate-400 text-sm">Wins</span>
                </div>
                <p className="text-xl font-bold text-green-400">
                  {stats?.winning_trades || 0}
                </p>
              </div>

              <div className="bg-slate-900 rounded-lg p-3">
                <div className="flex items-center gap-2 mb-1">
                  <TrendingDown className="w-4 h-4 text-red-500" />
                  <span className="text-slate-400 text-sm">Losses</span>
                </div>
                <p className="text-xl font-bold text-red-400">
                  {stats?.losing_trades || 0}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card className="bg-slate-800 border-slate-700">
          <CardHeader>
            <CardTitle className="text-white flex items-center gap-2">
              <TrendingUp className="w-5 h-5 text-green-500" />
              Profit Analysis
            </CardTitle>
            <CardDescription className="text-slate-400">
              Detailed profit and loss breakdown
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="bg-gradient-to-r from-green-900 to-blue-900 rounded-lg p-4 border border-green-700">
              <div className="flex items-center justify-between mb-2">
                <span className="text-slate-300">Total P&L</span>
                {(stats?.total_pnl || 0) >= 0 ? (
                  <TrendingUp className="w-5 h-5 text-green-400" />
                ) : (
                  <TrendingDown className="w-5 h-5 text-red-400" />
                )}
              </div>
              <p
                className={`text-3xl font-bold ${
                  (stats?.total_pnl || 0) >= 0 ? 'text-green-400' : 'text-red-400'
                }`}
              >
                ${stats?.total_pnl.toFixed(2) || '0.00'}
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="bg-slate-900 rounded-lg p-3">
                <span className="text-slate-400 text-sm">Avg Win</span>
                <p className="text-lg font-bold text-green-400">
                  ${stats?.average_win.toFixed(2) || '0.00'}
                </p>
              </div>

              <div className="bg-slate-900 rounded-lg p-3">
                <span className="text-slate-400 text-sm">Avg Loss</span>
                <p className="text-lg font-bold text-red-400">
                  ${stats?.average_loss.toFixed(2) || '0.00'}
                </p>
              </div>
            </div>

            <div className="bg-slate-900 rounded-lg p-3">
              <span className="text-slate-400 text-sm">Profit Factor</span>
              <p className="text-xl font-bold text-white">{profitFactor.toFixed(2)}</p>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card className="bg-slate-800 border-slate-700">
        <CardHeader>
          <CardTitle className="text-white flex items-center gap-2">
            <Database className="w-5 h-5 text-purple-500" />
            System Information
          </CardTitle>
          <CardDescription className="text-slate-400">
            AI memory and system statistics
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-slate-900 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Database className="w-5 h-5 text-blue-500" />
                <span className="text-slate-400">Stored Sessions</span>
              </div>
              <p className="text-2xl font-bold text-white">
                {memoryStats?.total_sessions || 0}
              </p>
            </div>

            <div className="bg-slate-900 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <AlertCircle className="w-5 h-5 text-yellow-500" />
                <span className="text-slate-400">Open Positions</span>
              </div>
              <p className="text-2xl font-bold text-white">{stats?.open_trades || 0}</p>
            </div>

            <div className="bg-slate-900 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Target className="w-5 h-5 text-green-500" />
                <span className="text-slate-400">Closed Trades</span>
              </div>
              <p className="text-2xl font-bold text-white">{stats?.closed_trades || 0}</p>
            </div>
          </div>

          <div className="mt-4 bg-blue-900 border border-blue-700 rounded-lg p-4">
            <div className="flex items-center gap-2 mb-2">
              <Award className="w-5 h-5 text-blue-400" />
              <span className="text-blue-300 font-semibold">AI Features Active</span>
            </div>
            <ul className="text-slate-300 text-sm space-y-1">
              <li>✓ EasyOCR Advanced Image Processing</li>
              <li>✓ Multi-Agent Decision System (3 Agents)</li>
              <li>✓ Vector Memory for Pattern Recognition</li>
              <li>✓ Real-time Order Flow Analysis</li>
              <li>✓ Risk Management Engine</li>
              <li>✓ Paper Trading Execution</li>
            </ul>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
