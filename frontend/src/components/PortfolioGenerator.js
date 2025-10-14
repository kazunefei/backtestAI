import React, { useState } from 'react';

const PortfolioGenerator = ({ onGenerate, loading }) => {
  const [strategy, setStrategy] = useState('');
  const [maxStocks, setMaxStocks] = useState(20);
  const [minMarketCap, setMinMarketCap] = useState('');
  const [excludeSectors, setExcludeSectors] = useState([]);

  const sectors = [
    'Technology', 'Healthcare', 'Financial Services', 'Consumer Discretionary',
    'Industrials', 'Consumer Staples', 'Energy', 'Materials', 'Real Estate',
    'Utilities', 'Communication Services'
  ];

  const handleSubmit = (e) => {
    e.preventDefault();
    
    const strategyData = {
      strategy_description: strategy,
      max_stocks: maxStocks,
      min_market_cap: minMarketCap ? parseFloat(minMarketCap) : null,
      exclude_sectors: excludeSectors.length > 0 ? excludeSectors : null
    };

    onGenerate(strategyData);
  };

  const handleSectorToggle = (sector) => {
    setExcludeSectors(prev => 
      prev.includes(sector) 
        ? prev.filter(s => s !== sector)
        : [...prev, sector]
    );
  };

  return (
    <div className="card">
      <h2>Generate AI Portfolio</h2>
      <p>Describe your investment strategy and let AI generate a portfolio for you.</p>
      
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="strategy">Investment Strategy</label>
          <textarea
            id="strategy"
            value={strategy}
            onChange={(e) => setStrategy(e.target.value)}
            placeholder="e.g., Focus on chip manufacturers with strong fundamentals and growth potential"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="maxStocks">Maximum Number of Stocks</label>
          <input
            type="number"
            id="maxStocks"
            value={maxStocks}
            onChange={(e) => setMaxStocks(parseInt(e.target.value))}
            min="5"
            max="50"
          />
        </div>

        <div className="form-group">
          <label htmlFor="minMarketCap">Minimum Market Cap (Optional)</label>
          <input
            type="number"
            id="minMarketCap"
            value={minMarketCap}
            onChange={(e) => setMinMarketCap(e.target.value)}
            placeholder="e.g., 1000000000 for $1B"
          />
        </div>

        <div className="form-group">
          <label>Exclude Sectors (Optional)</label>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '8px', marginTop: '8px' }}>
            {sectors.map(sector => (
              <label key={sector} style={{ display: 'flex', alignItems: 'center', fontSize: '14px' }}>
                <input
                  type="checkbox"
                  checked={excludeSectors.includes(sector)}
                  onChange={() => handleSectorToggle(sector)}
                  style={{ marginRight: '8px' }}
                />
                {sector}
              </label>
            ))}
          </div>
        </div>

        <button type="submit" disabled={loading || !strategy.trim()}>
          {loading ? 'Generating Portfolio...' : 'Generate Portfolio'}
        </button>
      </form>
    </div>
  );
};

export default PortfolioGenerator;
