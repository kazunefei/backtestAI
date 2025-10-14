import yfinance as yf
import pandas as pd
import numpy as np
from typing import List, Dict, any, Optional
from datetime import datetime, timedelta
import asyncio

class BacktestService:
    def __init__(self):
        self.risk_free_rate = 0.04  # Default 4% risk-free rate
    
    async def run_portfolio_backtest(
        self,
        portfolio: List[Dict[str, any]],
        start_date: str,
        end_date: str,
        initial_capital: float = 100000,
        rebalance_frequency: str = "monthly"
    ) -> Dict[str, any]:
        """
        Run backtest on a portfolio
        """
        try:
            # Parse dates
            start_dt = pd.to_datetime(start_date)
            end_dt = pd.to_datetime(end_date)
            
            # Get historical data for all stocks
            symbols = [stock['symbol'] for stock in portfolio]
            weights = [stock['weight'] for stock in portfolio]
            
            # Download historical data
            price_data = await self._get_historical_data(symbols, start_date, end_date)
            
            if price_data.empty:
                raise ValueError("No historical data available for the specified period")
            
            # Calculate portfolio returns
            portfolio_returns = self._calculate_portfolio_returns(
                price_data, weights, rebalance_frequency
            )
            
            # Calculate performance metrics
            performance_metrics = self._calculate_performance_metrics(
                portfolio_returns, initial_capital
            )
            
            # Calculate risk metrics
            risk_metrics = self._calculate_risk_metrics(portfolio_returns)
            
            # Generate monthly returns data
            monthly_returns = self._generate_monthly_returns(portfolio_returns)
            
            return {
                "total_return": performance_metrics["total_return"],
                "annualized_return": performance_metrics["annualized_return"],
                "volatility": risk_metrics["volatility"],
                "sharpe_ratio": risk_metrics["sharpe_ratio"],
                "max_drawdown": risk_metrics["max_drawdown"],
                "final_value": performance_metrics["final_value"],
                "monthly_returns": monthly_returns,
                "risk_metrics": risk_metrics,
                "performance_metrics": performance_metrics
            }
            
        except Exception as e:
            raise Exception(f"Error running backtest: {str(e)}")
    
    async def _get_historical_data(
        self, 
        symbols: List[str], 
        start_date: str, 
        end_date: str
    ) -> pd.DataFrame:
        """Get historical price data for symbols"""
        
        # Download data for all symbols
        data = {}
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(start=start_date, end=end_date)
                if not hist.empty:
                    data[symbol] = hist['Close']
            except Exception as e:
                print(f"Error downloading data for {symbol}: {str(e)}")
                continue
        
        if not data:
            return pd.DataFrame()
        
        # Combine into single DataFrame
        df = pd.DataFrame(data)
        return df.dropna()
    
    def _calculate_portfolio_returns(
        self, 
        price_data: pd.DataFrame, 
        weights: List[float], 
        rebalance_frequency: str
    ) -> pd.Series:
        """Calculate portfolio returns with rebalancing"""
        
        # Calculate daily returns for each stock
        returns = price_data.pct_change().dropna()
        
        # Apply weights
        portfolio_returns = (returns * weights).sum(axis=1)
        
        # Handle rebalancing frequency
        if rebalance_frequency == "monthly":
            # Rebalance monthly (first trading day of each month)
            rebalance_dates = returns.groupby(returns.index.to_period('M')).first().index
            portfolio_returns = self._apply_rebalancing(portfolio_returns, rebalance_dates)
        elif rebalance_frequency == "quarterly":
            # Rebalance quarterly
            rebalance_dates = returns.groupby(returns.index.to_period('Q')).first().index
            portfolio_returns = self._apply_rebalancing(portfolio_returns, rebalance_dates)
        # For daily, no rebalancing needed
        
        return portfolio_returns
    
    def _apply_rebalancing(
        self, 
        portfolio_returns: pd.Series, 
        rebalance_dates: pd.DatetimeIndex
    ) -> pd.Series:
        """Apply rebalancing at specified dates"""
        # For now, just return the portfolio returns as-is
        # In a full implementation, this would reset weights at rebalance dates
        return portfolio_returns
    
    def _calculate_performance_metrics(
        self, 
        portfolio_returns: pd.Series, 
        initial_capital: float
    ) -> Dict[str, any]:
        """Calculate performance metrics"""
        
        # Calculate cumulative returns
        cumulative_returns = (1 + portfolio_returns).cumprod()
        final_value = initial_capital * cumulative_returns.iloc[-1]
        
        # Total return
        total_return = (final_value - initial_capital) / initial_capital
        
        # Annualized return
        years = len(portfolio_returns) / 252  # Assuming 252 trading days per year
        annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
        
        return {
            "total_return": total_return,
            "annualized_return": annualized_return,
            "final_value": final_value,
            "initial_capital": initial_capital
        }
    
    def _calculate_risk_metrics(self, portfolio_returns: pd.Series) -> Dict[str, any]:
        """Calculate risk metrics"""
        
        # Volatility (annualized)
        volatility = portfolio_returns.std() * np.sqrt(252)
        
        # Sharpe ratio
        excess_returns = portfolio_returns - (self.risk_free_rate / 252)
        sharpe_ratio = excess_returns.mean() / portfolio_returns.std() * np.sqrt(252)
        
        # Maximum drawdown
        cumulative_returns = (1 + portfolio_returns).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Value at Risk (95% confidence)
        var_95 = np.percentile(portfolio_returns, 5)
        
        # Expected Shortfall (Conditional VaR)
        es_95 = portfolio_returns[portfolio_returns <= var_95].mean()
        
        return {
            "volatility": volatility,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown,
            "var_95": var_95,
            "expected_shortfall_95": es_95
        }
    
    def _generate_monthly_returns(self, portfolio_returns: pd.Series) -> List[Dict[str, any]]:
        """Generate monthly returns data for visualization"""
        
        monthly_returns = portfolio_returns.resample('M').apply(lambda x: (1 + x).prod() - 1)
        
        result = []
        for date, return_val in monthly_returns.items():
            result.append({
                "date": date.strftime("%Y-%m"),
                "return": float(return_val)
            })
        
        return result
    
    def compare_with_benchmark(
        self, 
        portfolio_results: Dict[str, any], 
        benchmark_results: Dict[str, any]
    ) -> Dict[str, any]:
        """Compare portfolio performance with benchmark"""
        
        portfolio_return = portfolio_results.get("annualized_return", 0)
        benchmark_return = benchmark_results.get("annualized_return", 0)
        
        portfolio_vol = portfolio_results.get("volatility", 0)
        benchmark_vol = benchmark_results.get("volatility", 0)
        
        portfolio_sharpe = portfolio_results.get("sharpe_ratio", 0)
        benchmark_sharpe = benchmark_results.get("sharpe_ratio", 0)
        
        return {
            "excess_return": portfolio_return - benchmark_return,
            "excess_volatility": portfolio_vol - benchmark_vol,
            "sharpe_difference": portfolio_sharpe - benchmark_sharpe,
            "outperformed": portfolio_return > benchmark_return,
            "better_sharpe": portfolio_sharpe > benchmark_sharpe,
            "return_ratio": portfolio_return / benchmark_return if benchmark_return != 0 else 0,
            "volatility_ratio": portfolio_vol / benchmark_vol if benchmark_vol != 0 else 0
        }
    
    async def monte_carlo_simulation(
        self,
        portfolio: List[Dict[str, any]],
        num_simulations: int = 1000,
        time_horizon: int = 252  # 1 year in trading days
    ) -> Dict[str, any]:
        """Run Monte Carlo simulation for portfolio"""
        
        # Get historical returns for volatility estimation
        symbols = [stock['symbol'] for stock in portfolio]
        weights = [stock['weight'] for stock in portfolio]
        
        # Use last 2 years of data for volatility estimation
        end_date = datetime.now()
        start_date = end_date - timedelta(days=730)
        
        price_data = await self._get_historical_data(
            symbols, 
            start_date.strftime("%Y-%m-%d"), 
            end_date.strftime("%Y-%m-%d")
        )
        
        if price_data.empty:
            return {"error": "Insufficient data for Monte Carlo simulation"}
        
        returns = price_data.pct_change().dropna()
        portfolio_returns = (returns * weights).sum(axis=1)
        
        # Calculate statistics
        mean_return = portfolio_returns.mean()
        std_return = portfolio_returns.std()
        
        # Run simulations
        simulations = []
        for _ in range(num_simulations):
            random_returns = np.random.normal(mean_return, std_return, time_horizon)
            final_value = (1 + random_returns).prod()
            simulations.append(final_value)
        
        simulations = np.array(simulations)
        
        return {
            "mean_final_value": float(np.mean(simulations)),
            "median_final_value": float(np.median(simulations)),
            "percentile_5": float(np.percentile(simulations, 5)),
            "percentile_25": float(np.percentile(simulations, 25)),
            "percentile_75": float(np.percentile(simulations, 75)),
            "percentile_95": float(np.percentile(simulations, 95)),
            "probability_of_loss": float(np.mean(simulations < 1.0))
        }
