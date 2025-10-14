import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, any, List
from datetime import datetime, timedelta

class BenchmarkService:
    def __init__(self):
        self.benchmark_symbols = {
            "SPY": "S&P 500",
            "QQQ": "NASDAQ 100", 
            "IWM": "Russell 2000",
            "VTI": "Total Stock Market",
            "VEA": "Developed Markets",
            "VWO": "Emerging Markets"
        }
        self.risk_free_rate = 0.04
    
    async def get_benchmark_performance(
        self, 
        start_date: str, 
        end_date: str,
        benchmark: str = "SPY"
    ) -> Dict[str, any]:
        """
        Get benchmark performance for comparison
        """
        try:
            # Get benchmark data
            ticker = yf.Ticker(benchmark)
            hist = ticker.history(start=start_date, end=end_date)
            
            if hist.empty:
                raise ValueError(f"No data available for benchmark {benchmark}")
            
            # Calculate returns
            returns = hist['Close'].pct_change().dropna()
            
            # Calculate performance metrics
            performance_metrics = self._calculate_benchmark_metrics(returns)
            
            # Calculate risk metrics
            risk_metrics = self._calculate_benchmark_risk_metrics(returns)
            
            return {
                "benchmark": benchmark,
                "benchmark_name": self.benchmark_symbols.get(benchmark, benchmark),
                "total_return": performance_metrics["total_return"],
                "annualized_return": performance_metrics["annualized_return"],
                "volatility": risk_metrics["volatility"],
                "sharpe_ratio": risk_metrics["sharpe_ratio"],
                "max_drawdown": risk_metrics["max_drawdown"],
                "final_value": performance_metrics["final_value"],
                "monthly_returns": self._generate_benchmark_monthly_returns(returns)
            }
            
        except Exception as e:
            raise Exception(f"Error getting benchmark performance: {str(e)}")
    
    def _calculate_benchmark_metrics(self, returns: pd.Series) -> Dict[str, any]:
        """Calculate benchmark performance metrics"""
        
        # Calculate cumulative returns
        cumulative_returns = (1 + returns).cumprod()
        final_value = cumulative_returns.iloc[-1]
        
        # Total return
        total_return = final_value - 1
        
        # Annualized return
        years = len(returns) / 252  # Assuming 252 trading days per year
        annualized_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0
        
        return {
            "total_return": total_return,
            "annualized_return": annualized_return,
            "final_value": final_value
        }
    
    def _calculate_benchmark_risk_metrics(self, returns: pd.Series) -> Dict[str, any]:
        """Calculate benchmark risk metrics"""
        
        # Volatility (annualized)
        volatility = returns.std() * np.sqrt(252)
        
        # Sharpe ratio
        excess_returns = returns - (self.risk_free_rate / 252)
        sharpe_ratio = excess_returns.mean() / returns.std() * np.sqrt(252)
        
        # Maximum drawdown
        cumulative_returns = (1 + returns).cumprod()
        running_max = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - running_max) / running_max
        max_drawdown = drawdown.min()
        
        return {
            "volatility": volatility,
            "sharpe_ratio": sharpe_ratio,
            "max_drawdown": max_drawdown
        }
    
    def _generate_benchmark_monthly_returns(self, returns: pd.Series) -> List[Dict[str, any]]:
        """Generate monthly returns for benchmark"""
        
        monthly_returns = returns.resample('M').apply(lambda x: (1 + x).prod() - 1)
        
        result = []
        for date, return_val in monthly_returns.items():
            result.append({
                "date": date.strftime("%Y-%m"),
                "return": float(return_val)
            })
        
        return result
    
    async def get_multiple_benchmarks(
        self, 
        start_date: str, 
        end_date: str,
        benchmarks: List[str] = None
    ) -> Dict[str, Dict[str, any]]:
        """
        Get performance data for multiple benchmarks
        """
        if benchmarks is None:
            benchmarks = list(self.benchmark_symbols.keys())
        
        results = {}
        
        for benchmark in benchmarks:
            try:
                performance = await self.get_benchmark_performance(
                    start_date, end_date, benchmark
                )
                results[benchmark] = performance
            except Exception as e:
                print(f"Error getting data for {benchmark}: {str(e)}")
                continue
        
        return results
    
    async def get_sector_benchmarks(
        self, 
        start_date: str, 
        end_date: str
    ) -> Dict[str, Dict[str, any]]:
        """
        Get sector-specific benchmark performance
        """
        sector_etfs = {
            "XLK": "Technology",
            "XLV": "Healthcare", 
            "XLF": "Financial Services",
            "XLY": "Consumer Discretionary",
            "XLI": "Industrials",
            "XLP": "Consumer Staples",
            "XLE": "Energy",
            "XLB": "Materials",
            "XLRE": "Real Estate",
            "XLU": "Utilities",
            "XLC": "Communication Services"
        }
        
        results = {}
        
        for etf, sector in sector_etfs.items():
            try:
                performance = await self.get_benchmark_performance(
                    start_date, end_date, etf
                )
                results[sector] = performance
            except Exception as e:
                print(f"Error getting data for {etf} ({sector}): {str(e)}")
                continue
        
        return results
    
    def calculate_rolling_metrics(
        self, 
        returns: pd.Series, 
        window: int = 252
    ) -> Dict[str, pd.Series]:
        """
        Calculate rolling performance metrics
        """
        rolling_returns = returns.rolling(window=window)
        
        return {
            "rolling_volatility": rolling_returns.std() * np.sqrt(252),
            "rolling_sharpe": (rolling_returns.mean() - self.risk_free_rate/252) / rolling_returns.std() * np.sqrt(252),
            "rolling_max_drawdown": self._calculate_rolling_max_drawdown(returns, window)
        }
    
    def _calculate_rolling_max_drawdown(
        self, 
        returns: pd.Series, 
        window: int
    ) -> pd.Series:
        """Calculate rolling maximum drawdown"""
        
        rolling_max_dd = []
        
        for i in range(len(returns)):
            if i < window:
                window_returns = returns.iloc[:i+1]
            else:
                window_returns = returns.iloc[i-window+1:i+1]
            
            if len(window_returns) > 0:
                cumulative = (1 + window_returns).cumprod()
                running_max = cumulative.expanding().max()
                drawdown = (cumulative - running_max) / running_max
                max_dd = drawdown.min()
                rolling_max_dd.append(max_dd)
            else:
                rolling_max_dd.append(0)
        
        return pd.Series(rolling_max_dd, index=returns.index)
    
    async def get_risk_free_rate(self) -> float:
        """
        Get current risk-free rate (10-year Treasury)
        """
        try:
            treasury = yf.Ticker("^TNX")
            rate = treasury.history(period="1d")["Close"].iloc[-1]
            return float(rate) / 100  # Convert to decimal
        except Exception as e:
            print(f"Error getting risk-free rate: {str(e)}")
            return self.risk_free_rate
