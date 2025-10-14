import React, { useState } from 'react';
import axios from 'axios';
import PortfolioGenerator from './components/PortfolioGenerator';
import BacktestResults from './components/BacktestResults';
import './App.css';

const API_BASE_URL = 'http://localhost:8000/api';

function App() {
  const [portfolio, setPortfolio] = useState(null);
  const [backtestResults, setBacktestResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const generatePortfolio = async (strategyData) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.post(`${API_BASE_URL}/stocks/generate-portfolio`, strategyData);
      setPortfolio(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error generating portfolio');
    } finally {
      setLoading(false);
    }
  };

  const runBacktest = async (backtestData) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.post(`${API_BASE_URL}/backtest/run-backtest`, backtestData);
      setBacktestResults(response.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Error running backtest');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="App">
      <header className="app-header">
        <h1>Stock LLM Portfolio Generator</h1>
        <p>AI-powered portfolio generation and backtesting platform</p>
      </header>

      <div className="container">
        {error && (
          <div className="error">
            {error}
          </div>
        )}

        <PortfolioGenerator 
          onGenerate={generatePortfolio}
          loading={loading}
        />

        {portfolio && (
          <BacktestResults 
            portfolio={portfolio}
            onRunBacktest={runBacktest}
            loading={loading}
            backtestResults={backtestResults}
          />
        )}
      </div>
    </div>
  );
}

export default App;
