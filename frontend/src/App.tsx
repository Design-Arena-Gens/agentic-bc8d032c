import { useState, useEffect } from 'react';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Activity, TrendingUp, BarChart3, Upload, Brain } from 'lucide-react';
import AnalysisPanel from './components/AnalysisPanel';
import TradingDashboard from './components/TradingDashboard';
import ExecutionPanel from './components/ExecutionPanel';
import StatsPanel from './components/StatsPanel';
import { apiClient } from './lib/api';

function App() {
  const [, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const initAuth = async () => {
      try {
        const token = apiClient.getToken();
        if (!token) {
          await apiClient.getDemoToken();
        }
        setIsAuthenticated(true);
      } catch (err) {
        setError('Failed to authenticate. Please refresh the page.');
      } finally {
        setIsLoading(false);
      }
    };

    initAuth();
  }, []);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center">
        <div className="text-center">
          <Brain className="w-16 h-16 text-blue-500 animate-pulse mx-auto mb-4" />
          <p className="text-white text-xl">Initializing AI Trading Assistant...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 flex items-center justify-center p-4">
        <Alert className="max-w-md bg-red-900 border-red-700">
          <AlertDescription className="text-white">{error}</AlertDescription>
        </Alert>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      <div className="container mx-auto p-4 md:p-6">
        <header className="mb-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Brain className="w-10 h-10 text-blue-500" />
              <div>
                <h1 className="text-3xl font-bold text-white">AI Trading Assistant</h1>
                <p className="text-slate-400">Institutional-Grade Multi-Agent Trading System</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <div className="px-3 py-1 bg-green-900 rounded-full">
                <span className="text-green-300 text-sm font-medium">v2.5.0 Live</span>
              </div>
            </div>
          </div>
        </header>

        <Tabs defaultValue="analysis" className="space-y-4">
          <TabsList className="grid w-full grid-cols-4 bg-slate-800 border border-slate-700">
            <TabsTrigger value="analysis" className="data-[state=active]:bg-blue-600">
              <Upload className="w-4 h-4 mr-2" />
              Analysis
            </TabsTrigger>
            <TabsTrigger value="dashboard" className="data-[state=active]:bg-blue-600">
              <Activity className="w-4 h-4 mr-2" />
              Dashboard
            </TabsTrigger>
            <TabsTrigger value="execution" className="data-[state=active]:bg-blue-600">
              <TrendingUp className="w-4 h-4 mr-2" />
              Execution
            </TabsTrigger>
            <TabsTrigger value="stats" className="data-[state=active]:bg-blue-600">
              <BarChart3 className="w-4 h-4 mr-2" />
              Statistics
            </TabsTrigger>
          </TabsList>

          <TabsContent value="analysis" className="space-y-4">
            <AnalysisPanel />
          </TabsContent>

          <TabsContent value="dashboard" className="space-y-4">
            <TradingDashboard />
          </TabsContent>

          <TabsContent value="execution" className="space-y-4">
            <ExecutionPanel />
          </TabsContent>

          <TabsContent value="stats" className="space-y-4">
            <StatsPanel />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

export default App;
