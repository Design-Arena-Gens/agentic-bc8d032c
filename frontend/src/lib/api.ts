const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface TradingSignal {
  signal_id: string;
  timestamp: string;
  signal_type: 'buy' | 'sell' | 'hold';
  entry_price: number;
  stop_loss?: number;
  take_profit?: number;
  confidence: number;
  reasoning: string;
  risk_reward_ratio?: number;
  position_size?: number;
}

export interface AnalysisResponse {
  session_id: string;
  ocr_result: any;
  agent_results: any;
  trading_signal?: TradingSignal;
  similar_sessions: any[];
  processing_time: number;
  timestamp: string;
}

export interface TradeExecution {
  trade_id: string;
  signal_id: string;
  timestamp: string;
  execution_type: string;
  signal_type: string;
  entry_price: number;
  quantity: number;
  stop_loss?: number;
  take_profit?: number;
  status: string;
  exit_price?: number;
  pnl?: number;
  pnl_percentage?: number;
}

export interface TradingStats {
  total_trades: number;
  closed_trades: number;
  open_trades: number;
  winning_trades: number;
  losing_trades: number;
  win_rate: number;
  total_pnl: number;
  average_win: number;
  average_loss: number;
}

class APIClient {
  private token: string | null = null;

  setToken(token: string) {
    this.token = token;
    localStorage.setItem('auth_token', token);
  }

  getToken(): string | null {
    if (!this.token) {
      this.token = localStorage.getItem('auth_token');
    }
    return this.token;
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem('auth_token');
  }

  private async request(endpoint: string, options: RequestInit = {}) {
    const token = this.getToken();
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...(options.headers as Record<string, string>),
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || 'Request failed');
    }

    return response.json();
  }

  async getDemoToken() {
    const data = await this.request('/api/v1/auth/demo-token', {
      method: 'POST',
    });
    this.setToken(data.access_token);
    return data;
  }

  async register(username: string, email: string, password: string) {
    const data = await this.request('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify({ username, email, password }),
    });
    this.setToken(data.access_token);
    return data;
  }

  async login(username: string, password: string) {
    const data = await this.request('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    });
    this.setToken(data.access_token);
    return data;
  }

  async analyzeImage(imageBase64: string, sessionId?: string, metadata?: any): Promise<AnalysisResponse> {
    return this.request('/api/v1/analysis/analyze', {
      method: 'POST',
      body: JSON.stringify({
        image_base64: imageBase64,
        session_id: sessionId,
        metadata,
      }),
    });
  }

  async getSession(sessionId: string) {
    return this.request(`/api/v1/analysis/session/${sessionId}`);
  }

  async getSessions() {
    return this.request('/api/v1/analysis/sessions');
  }

  async closeSession(sessionId: string) {
    return this.request(`/api/v1/analysis/session/${sessionId}/close`, {
      method: 'POST',
    });
  }

  async executePaperTrade(signal: TradingSignal): Promise<{ success: boolean; execution: TradeExecution }> {
    return this.request('/api/v1/execution/execute/paper', {
      method: 'POST',
      body: JSON.stringify(signal),
    });
  }

  async getExecutions(): Promise<{ executions: TradeExecution[]; total: number }> {
    return this.request('/api/v1/execution/executions');
  }

  async getPositions(): Promise<{ positions: TradeExecution[]; total: number }> {
    return this.request('/api/v1/execution/positions');
  }

  async closePosition(tradeId: string, exitPrice: number) {
    return this.request(`/api/v1/execution/execution/${tradeId}/close`, {
      method: 'POST',
      body: JSON.stringify({ exit_price: exitPrice }),
    });
  }

  async getTradingStats(): Promise<TradingStats> {
    return this.request('/api/v1/execution/stats');
  }

  async getMemoryStats() {
    return this.request('/api/v1/analysis/memory/stats');
  }

  createWebSocket(userId: string): WebSocket {
    const wsUrl = API_URL.replace('http', 'ws');
    return new WebSocket(`${wsUrl}/api/v1/ws/ws/${userId}`);
  }
}

export const apiClient = new APIClient();
