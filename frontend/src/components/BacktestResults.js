import React, { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts';

const BacktestResults = ({ portfolio, onRunBacktest, loading, backtestResults }) => {
  const [startDate, setStartDate] = useState('2020-01-01');
  const [endDate, setEndDate] = useState('2023-12-31');
  const [initialCapital, setInitialCapital] = useState(100000);

  const handleBacktest = () => {
    const backtestData = {
      portfolio: portfolio.stocks,
      start_date: startDate,
      end_date: endDate,
      initial_capital: initialCapital,
      rebalance_frequency: 'monthly'
    };
    onRunBacktest(backtestData);
  };

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(value);
  };

  const formatPercent = (value) => {
    return `${(value * 100).toFixed(2)}%`;
  };

  return (
    <div>
      {/* Portfolio Display */}
      <div className="card">
        <h2>Generated Portfolio</h2>
        <p><strong>Strategy:</strong> {portfolio.strategy}</p>
        
        <div className="grid" style={{ marginBottom: '20px' }}>
          <div className="metric">
            <div className="metric-value">{portfolio.stocks.length}</div>
            <div className="metric-label">Stocks</div>
          </div>
          <div className="metric">
            <div className="metric-value">{formatPercent(portfolio.total_weight)}</div>
            <div className="metric-label">Total Weight</div>
          </div>
          <div className="metric">
            <div className="metric-value">{Object.keys(portfolio.sector_allocation).length}</div>
            <div className="metric-label">Sectors</div>
          </div>
        </div>

        <h3>Portfolio Holdings</h3>
        <table className="portfolio-table">
          <thead>
            <tr>
              <th>Symbol</th>
              <th>Name</th>
              <th>Sector</th>
              <th>Weight</th>
              <th>Price</th>
              <th>Market Cap</th>
            </tr>
          </thead>
          <tbody>
            {portfolio.stocks.map((stock, index) => (
              <tr key={index}>
                <td><strong>{stock.symbol}</strong></td>
                <td>{stock.name}</td>
                <td>{stock.sector}</td>
                <td>{formatPercent(stock.weight)}</td>
                <td>{formatCurrency(stock.current_price)}</td>
                <td>{formatCurrency(stock.market_cap)}</td>
              </tr>
            ))}
          </tbody>
        </table>

        <h3>Sector Allocation</h3>
        <div style={{ marginTop: '16px' }}>
          {Object.entries(portfolio.sector_allocation).map(([sector, weight]) => (
            <div key={sector} style={{ 
              display: 'flex', 
              justifyContent: 'space-between', 
              marginBottom: '8px',
              padding: '8px',
              background: '#f8f9fa',
              borderRadius: '4px'
            }}>
              <span>{sector}</span>
              <span>{formatPercent(weight)}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Backtest Controls */}
      <div className="card">
        <h2>Run Backtest</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '16px', marginBottom: '20px' }}>
          <div className="form-group">
            <label htmlFor="startDate">Start Date</label>
            <input
              type="date"
              id="startDate"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="endDate">End Date</label>
            <input
              type="date"
              id="endDate"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
          <div className="form-group">
            <label htmlFor="initialCapital">Initial Capital</label>
            <input
              type="number"
              id="initialCapital"
              value={initialCapital}
              onChange={(e) => setInitialCapital(parseFloat(e.target.value))}
            />
          </div>
        </div>
        <button onClick={handleBacktest} disabled={loading}>
          {loading ? 'Running Backtest...' : 'Run Backtest'}
        </button>
      </div>

      {/* Backtest Results */}
      {backtestResults && (
        <div className="card">
          <h2>Backtest Results</h2>
          
          <div className="grid" style={{ marginBottom: '30px' }}>
            <div className="metric">
              <div className="metric-value">{formatPercent(backtestResults.portfolio_performance.total_return)}</div>
              <div className="metric-label">Total Return</div>
            </div>
            <div className="metric">
              <div className="metric-value">{formatPercent(backtestResults.portfolio_performance.annualized_return)}</div>
              <div className="metric-label">Annualized Return</div>
            </div>
            <div className="metric">
              <div className="metric-value">{formatPercent(backtestResults.portfolio_performance.volatility)}</div>
              <div className="metric-label">Volatility</div>
            </div>
            <div className="metric">
              <div className="metric-value">{backtestResults.portfolio_performance.sharpe_ratio?.toFixed(2) || 'N/A'}</div>
              <div className="metric-label">Sharpe Ratio</div>
            </div>
            <div className="metric">
              <div className="metric-value">{formatPercent(backtestResults.portfolio_performance.max_drawdown)}</div>
              <div className="metric-label">Max Drawdown</div>
            </div>
            <div className="metric">
              <div className="metric-value">{formatCurrency(backtestResults.portfolio_performance.final_value)}</div>
              <div className="metric-label">Final Value</div>
            </div>
          </div>

          {/* Benchmark Comparison */}
          {backtestResults.benchmark_performance && (
            <div style={{ marginBottom: '30px' }}>
              <h3>Benchmark Comparison</h3>
              <div className="grid">
                <div className="metric">
                  <div className={`metric-value ${backtestResults.comparison_metrics.excess_return > 0 ? 'positive' : 'negative'}`}>
                    {formatPercent(backtestResults.comparison_metrics.excess_return)}
                  </div>
                  <div className="metric-label">Excess Return vs S&P 500</div>
                </div>
                <div className="metric">
                  <div className="metric-value">
                    {backtestResults.comparison_metrics.outperformed ? 'Yes' : 'No'}
                  </div>
                  <div className="metric-label">Outperformed Benchmark</div>
                </div>
                <div className="metric">
                  <div className="metric-value">
                    {backtestResults.comparison_metrics.better_sharpe ? 'Yes' : 'No'}
                  </div>
                  <div className="metric-label">Better Sharpe Ratio</div>
                </div>
              </div>
            </div>
          )}

          {/* Performance Chart */}
          {backtestResults.monthly_returns && backtestResults.monthly_returns.length > 0 && (
            <div style={{ marginBottom: '30px' }}>
              <h3>Monthly Returns</h3>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={backtestResults.monthly_returns}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="date" />
                  <YAxis tickFormatter={(value) => formatPercent(value)} />
                  <Tooltip formatter={(value) => [formatPercent(value), 'Return']} />
                  <Line type="monotone" dataKey="return" stroke="#007bff" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default BacktestResults;
