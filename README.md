# Stock LLM Portfolio Generator

An AI-powered web application that generates stock portfolios based on natural language strategies and provides comprehensive backtesting capabilities.

## Features

- **AI Portfolio Generation**: Use natural language to describe investment strategies (e.g., "focus on chip manufacturers")
- **Intelligent Stock Selection**: LLM analyzes your strategy and recommends appropriate stocks
- **Comprehensive Backtesting**: Test portfolio performance against historical data
- **Benchmark Comparison**: Compare your portfolio against S&P 500 and other benchmarks
- **Risk Analysis**: Get detailed risk metrics including Sharpe ratio, volatility, and maximum drawdown
- **Interactive Frontend**: Modern React interface for easy portfolio management

## Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **OpenAI GPT-4**: For intelligent portfolio generation
- **yfinance**: Real-time stock data
- **pandas/numpy**: Data analysis and calculations
- **scikit-learn**: Machine learning utilities

### Frontend
- **React**: Modern UI framework
- **Recharts**: Data visualization
- **Axios**: HTTP client

## Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 16+
- OpenAI API key
- Alpha Vantage API key (optional, for additional data)

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create environment file:
```bash
cp .env.example .env
```

5. Add your API keys to `.env`:
```
OPENAI_API_KEY=your_openai_api_key_here
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
JWT_SECRET_KEY=your_jwt_secret_here
SUPABASE_URL=your_supabase_url_here
SUPABASE_KEY=your_supabase_key_here
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key_here
```

6. Run the backend server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The application will be available at `http://localhost:3000`

## Usage

1. **Generate Portfolio**: Enter a natural language strategy description (e.g., "Focus on renewable energy companies with strong ESG practices")

2. **Customize Parameters**: Set maximum number of stocks, minimum market cap, and exclude specific sectors

3. **Review Portfolio**: Examine the AI-generated portfolio with sector allocation and individual stock details

4. **Run Backtest**: Test the portfolio against historical data with customizable date ranges and initial capital

5. **Analyze Results**: Compare performance against benchmarks and review risk metrics

## API Endpoints

### Portfolio Generation
- `POST /api/stocks/generate-portfolio` - Generate AI portfolio
- `GET /api/stocks/stock-info/{symbol}` - Get stock information
- `GET /api/stocks/sectors` - Get available sectors

### Backtesting
- `POST /api/backtest/run-backtest` - Run portfolio backtest
- `GET /api/backtest/benchmarks` - Get available benchmarks
- `GET /api/backtest/risk-free-rate` - Get current risk-free rate

## Example Strategies

- "Focus on chip manufacturers with strong fundamentals"
- "ESG-focused companies in healthcare and technology"
- "Dividend-paying stocks with low volatility"
- "Growth stocks in emerging markets"
- "Value stocks with high free cash flow"

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details
