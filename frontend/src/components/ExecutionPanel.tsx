import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { TrendingUp, TrendingDown, X, Clock } from 'lucide-react';
import { apiClient, TradeExecution } from '../lib/api';

export default function ExecutionPanel() {
  const [executions, setExecutions] = useState<TradeExecution[]>([]);
  const [positions, setPositions] = useState<TradeExecution[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [closingTrade, setClosingTrade] = useState<string | null>(null);
  const [exitPrice, setExitPrice] = useState<{ [key: string]: string }>({});

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [execData, posData] = await Promise.all([
        apiClient.getExecutions(),
        apiClient.getPositions(),
      ]);
      setExecutions(execData.executions);
      setPositions(posData.positions.filter(p => p.status !== 'closed'));
    } catch (err) {
      console.error('Failed to load execution data:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleClosePosition = async (tradeId: string) => {
    const price = parseFloat(exitPrice[tradeId]);
    if (!price || price <= 0) {
      alert('Please enter a valid exit price');
      return;
    }

    setClosingTrade(tradeId);
    try {
      await apiClient.closePosition(tradeId, price);
      await loadData();
      setExitPrice({ ...exitPrice, [tradeId]: '' });
    } catch (err) {
      alert('Failed to close position: ' + (err instanceof Error ? err.message : 'Unknown error'));
    } finally {
      setClosingTrade(null);
    }
  };

  if (isLoading) {
    return (
      <div className="text-center py-12 text-slate-400">
        <Clock className="w-12 h-12 animate-pulse mx-auto mb-4" />
        <p>Loading executions...</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <Card className="bg-slate-800 border-slate-700">
        <CardHeader>
          <CardTitle className="text-white">Open Positions</CardTitle>
          <CardDescription className="text-slate-400">
            Manage your active trading positions
          </CardDescription>
        </CardHeader>
        <CardContent>
          {positions.length === 0 ? (
            <div className="text-center py-8 text-slate-500">
              <p>No open positions</p>
            </div>
          ) : (
            <div className="space-y-3">
              {positions.map((position) => (
                <div
                  key={position.trade_id}
                  className="bg-slate-900 rounded-lg p-4 border border-slate-700"
                >
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex items-center gap-2">
                      {position.signal_type === 'buy' ? (
                        <TrendingUp className="w-5 h-5 text-green-500" />
                      ) : (
                        <TrendingDown className="w-5 h-5 text-red-500" />
                      )}
                      <span className="text-white font-semibold">
                        {position.signal_type.toUpperCase()}
                      </span>
                      <Badge variant="outline" className="text-yellow-400 border-yellow-400">
                        {position.status}
                      </Badge>
                    </div>
                    <span className="text-slate-400 text-sm">
                      {new Date(position.timestamp).toLocaleString()}
                    </span>
                  </div>

                  <div className="grid grid-cols-3 gap-4 mb-3">
                    <div>
                      <p className="text-slate-400 text-xs">Entry Price</p>
                      <p className="text-white font-semibold">
                        ${position.entry_price.toFixed(2)}
                      </p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Quantity</p>
                      <p className="text-white font-semibold">{position.quantity}</p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Stop Loss</p>
                      <p className="text-white font-semibold">
                        ${position.stop_loss?.toFixed(2) || 'N/A'}
                      </p>
                    </div>
                  </div>

                  <div className="flex gap-2">
                    <Input
                      type="number"
                      placeholder="Exit price"
                      value={exitPrice[position.trade_id] || ''}
                      onChange={(e) =>
                        setExitPrice({ ...exitPrice, [position.trade_id]: e.target.value })
                      }
                      className="bg-slate-800 border-slate-600 text-white"
                    />
                    <Button
                      onClick={() => handleClosePosition(position.trade_id)}
                      disabled={closingTrade === position.trade_id}
                      className="bg-red-600 hover:bg-red-700"
                    >
                      <X className="w-4 h-4 mr-2" />
                      Close
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <Card className="bg-slate-800 border-slate-700">
        <CardHeader>
          <CardTitle className="text-white">Execution History</CardTitle>
          <CardDescription className="text-slate-400">
            All executed trades and their outcomes
          </CardDescription>
        </CardHeader>
        <CardContent>
          {executions.length === 0 ? (
            <div className="text-center py-8 text-slate-500">
              <p>No executions yet</p>
            </div>
          ) : (
            <div className="space-y-3">
              {executions.slice(0, 10).map((execution) => (
                <div
                  key={execution.trade_id}
                  className="bg-slate-900 rounded-lg p-4 border border-slate-700"
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      {execution.signal_type === 'buy' ? (
                        <TrendingUp className="w-5 h-5 text-green-500" />
                      ) : (
                        <TrendingDown className="w-5 h-5 text-red-500" />
                      )}
                      <span className="text-white font-semibold">
                        {execution.signal_type.toUpperCase()}
                      </span>
                      <Badge
                        variant="outline"
                        className={
                          execution.status === 'closed'
                            ? 'text-blue-400 border-blue-400'
                            : 'text-yellow-400 border-yellow-400'
                        }
                      >
                        {execution.status}
                      </Badge>
                    </div>
                    <span className="text-slate-400 text-sm">
                      {new Date(execution.timestamp).toLocaleString()}
                    </span>
                  </div>

                  <div className="grid grid-cols-4 gap-3">
                    <div>
                      <p className="text-slate-400 text-xs">Entry</p>
                      <p className="text-white text-sm">${execution.entry_price.toFixed(2)}</p>
                    </div>
                    {execution.exit_price && (
                      <div>
                        <p className="text-slate-400 text-xs">Exit</p>
                        <p className="text-white text-sm">${execution.exit_price.toFixed(2)}</p>
                      </div>
                    )}
                    {execution.pnl !== undefined && (
                      <div>
                        <p className="text-slate-400 text-xs">P&L</p>
                        <p
                          className={`text-sm font-semibold ${
                            execution.pnl >= 0 ? 'text-green-400' : 'text-red-400'
                          }`}
                        >
                          ${execution.pnl.toFixed(2)}
                        </p>
                      </div>
                    )}
                    {execution.pnl_percentage !== undefined && (
                      <div>
                        <p className="text-slate-400 text-xs">Return</p>
                        <p
                          className={`text-sm font-semibold ${
                            execution.pnl_percentage >= 0 ? 'text-green-400' : 'text-red-400'
                          }`}
                        >
                          {execution.pnl_percentage.toFixed(2)}%
                        </p>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
