import { useState, useRef } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Upload, Image as ImageIcon, Loader2, CheckCircle, TrendingUp, TrendingDown } from 'lucide-react';
import { apiClient, AnalysisResponse } from '../lib/api';

export default function AnalysisPanel() {
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (event) => {
        setSelectedImage(event.target?.result as string);
        setAnalysisResult(null);
        setError(null);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleAnalyze = async () => {
    if (!selectedImage) return;

    setIsAnalyzing(true);
    setError(null);

    try {
      const result = await apiClient.analyzeImage(selectedImage);
      setAnalysisResult(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleExecuteTrade = async () => {
    if (!analysisResult?.trading_signal) return;

    try {
      await apiClient.executePaperTrade(analysisResult.trading_signal);
      alert('Paper trade executed successfully!');
    } catch (err) {
      alert('Failed to execute trade: ' + (err instanceof Error ? err.message : 'Unknown error'));
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
      <Card className="bg-slate-800 border-slate-700">
        <CardHeader>
          <CardTitle className="text-white">Upload Trading Screenshot</CardTitle>
          <CardDescription className="text-slate-400">
            Upload a screenshot from your trading platform for AI analysis
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div
            className="border-2 border-dashed border-slate-600 rounded-lg p-8 text-center cursor-pointer hover:border-blue-500 transition-colors"
            onClick={() => fileInputRef.current?.click()}
          >
            {selectedImage ? (
              <div className="space-y-2">
                <img src={selectedImage} alt="Selected" className="max-h-64 mx-auto rounded" />
                <p className="text-slate-400 text-sm">Click to change image</p>
              </div>
            ) : (
              <div className="space-y-2">
                <ImageIcon className="w-12 h-12 text-slate-500 mx-auto" />
                <p className="text-slate-400">Click to upload or drag and drop</p>
                <p className="text-slate-500 text-sm">PNG, JPG up to 10MB</p>
              </div>
            )}
          </div>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            onChange={handleImageSelect}
            className="hidden"
          />

          <Button
            onClick={handleAnalyze}
            disabled={!selectedImage || isAnalyzing}
            className="w-full bg-blue-600 hover:bg-blue-700"
          >
            {isAnalyzing ? (
              <>
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Upload className="w-4 h-4 mr-2" />
                Analyze with AI
              </>
            )}
          </Button>

          {error && (
            <Alert className="bg-red-900 border-red-700">
              <AlertDescription className="text-white">{error}</AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>

      <Card className="bg-slate-800 border-slate-700">
        <CardHeader>
          <CardTitle className="text-white">Analysis Results</CardTitle>
          <CardDescription className="text-slate-400">
            AI-powered multi-agent analysis and trading signals
          </CardDescription>
        </CardHeader>
        <CardContent>
          {!analysisResult ? (
            <div className="text-center py-12 text-slate-500">
              <p>Upload and analyze an image to see results</p>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="bg-slate-900 rounded-lg p-4">
                <h3 className="text-white font-semibold mb-2">OCR Extraction</h3>
                <p className="text-slate-400 text-sm">
                  Confidence: {(analysisResult.ocr_result.confidence * 100).toFixed(1)}%
                </p>
                <p className="text-slate-300 text-sm mt-2">
                  {analysisResult.ocr_result.text.substring(0, 200)}...
                </p>
              </div>

              {analysisResult.trading_signal && (
                <div className="bg-gradient-to-r from-blue-900 to-purple-900 rounded-lg p-4 border border-blue-700">
                  <div className="flex items-center justify-between mb-3">
                    <h3 className="text-white font-bold text-lg">Trading Signal</h3>
                    {analysisResult.trading_signal.signal_type === 'buy' ? (
                      <TrendingUp className="w-6 h-6 text-green-400" />
                    ) : (
                      <TrendingDown className="w-6 h-6 text-red-400" />
                    )}
                  </div>

                  <div className="grid grid-cols-2 gap-3 mb-3">
                    <div>
                      <p className="text-slate-400 text-xs">Type</p>
                      <p className={`font-bold ${
                        analysisResult.trading_signal.signal_type === 'buy' 
                          ? 'text-green-400' 
                          : 'text-red-400'
                      }`}>
                        {analysisResult.trading_signal.signal_type.toUpperCase()}
                      </p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Confidence</p>
                      <p className="text-white font-bold">
                        {(analysisResult.trading_signal.confidence * 100).toFixed(1)}%
                      </p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">Entry Price</p>
                      <p className="text-white font-bold">
                        ${analysisResult.trading_signal.entry_price.toFixed(2)}
                      </p>
                    </div>
                    <div>
                      <p className="text-slate-400 text-xs">R:R Ratio</p>
                      <p className="text-white font-bold">
                        {analysisResult.trading_signal.risk_reward_ratio?.toFixed(2) || 'N/A'}
                      </p>
                    </div>
                  </div>

                  <div className="mb-3">
                    <p className="text-slate-400 text-xs mb-1">Reasoning</p>
                    <p className="text-slate-300 text-sm">
                      {analysisResult.trading_signal.reasoning}
                    </p>
                  </div>

                  <Button
                    onClick={handleExecuteTrade}
                    className="w-full bg-green-600 hover:bg-green-700"
                  >
                    <CheckCircle className="w-4 h-4 mr-2" />
                    Execute Paper Trade
                  </Button>
                </div>
              )}

              <div className="bg-slate-900 rounded-lg p-4">
                <h3 className="text-white font-semibold mb-2">Processing Time</h3>
                <p className="text-slate-300">
                  {analysisResult.processing_time.toFixed(2)}s
                </p>
              </div>

              {analysisResult.similar_sessions && analysisResult.similar_sessions.length > 0 && (
                <div className="bg-slate-900 rounded-lg p-4">
                  <h3 className="text-white font-semibold mb-2">Similar Past Sessions</h3>
                  <div className="space-y-2">
                    {analysisResult.similar_sessions.map((session, idx) => (
                      <div key={idx} className="text-sm text-slate-400">
                        {session.signal_type} - Confidence: {(session.confidence * 100).toFixed(0)}%
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
