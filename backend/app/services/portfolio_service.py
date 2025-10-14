import yfinance as yf
import pandas as pd
import numpy as np
from typing import List, Dict, any
from datetime import datetime, timedelta
import asyncio

class PortfolioService:
    def __init__(self):
        self.risk_free_rate = 0.04  # Default 4% risk-free rate
    
    async def build_portfolio(
        self, 
        stock_recommendations: List[Dict[str, any]], 
        strategy: str
    ) -> Dict[str, any]:
        """
        Build a portfolio with optimized weights based on stock recommendations
        """
        try:
            # Get current stock data
            stock_data = await self._get_stock_data(stock_recommendations)
            
            # Calculate portfolio weights using equal weight or risk parity
            weights = self._calculate_portfolio_weights(stock_data, strategy)
            
            # Calculate portfolio metrics
            portfolio_metrics = self._calculate_portfolio_metrics(stock_data, weights)
            
            # Build response
            portfolio_stocks = []
            sector_allocation = {}
            
            for i, stock in enumerate(stock_data):
                weight = weights[i]
                sector = stock.get('sector', 'Unknown')
                
                portfolio_stocks.append({
                    "symbol": stock['symbol'],
                    "name": stock['name'],
                    "sector": sector,
                    "weight": weight,
                    "current_price": stock.get('current_price', 0),
                    "market_cap": stock.get('market_cap', 0),
                    "reasoning": stock.get('reasoning', '')
                })
                
                # Track sector allocation
                sector_allocation[sector] = sector_allocation.get(sector, 0) + weight
            
            return {
                "strategy": strategy,
                "stocks": portfolio_stocks,
                "total_weight": sum(weights),
                "sector_allocation": sector_allocation,
                "risk_metrics": portfolio_metrics
            }
            
        except Exception as e:
            raise Exception(f"Error building portfolio: {str(e)}")
    
    async def _get_stock_data(self, recommendations: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """Get current stock data for recommendations"""
        stock_data = []
        
        for rec in recommendations:
            try:
                symbol = rec['symbol']
                ticker = yf.Ticker(symbol)
                info = ticker.info
                
                # Get current price
                hist = ticker.history(period="1d")
                current_price = hist['Close'].iloc[-1] if not hist.empty else 0
                
                stock_data.append({
                    'symbol': symbol,
                    'name': info.get('longName', rec.get('name', '')),
                    'sector': info.get('sector', rec.get('sector', 'Unknown')),
                    'current_price': current_price,
                    'market_cap': info.get('marketCap', rec.get('market_cap', 0)),
                    'pe_ratio': info.get('trailingPE', 0),
                    'reasoning': rec.get('reasoning', ''),
                    'beta': info.get('beta', 1.0)
                })
                
            except Exception as e:
                print(f"Error getting data for {rec.get('symbol', 'unknown')}: {str(e)}")
                # Add with minimal data
                stock_data.append({
                    'symbol': rec.get('symbol', ''),
                    'name': rec.get('name', ''),
                    'sector': rec.get('sector', 'Unknown'),
                    'current_price': 0,
                    'market_cap': rec.get('market_cap', 0),
                    'pe_ratio': 0,
                    'reasoning': rec.get('reasoning', ''),
                    'beta': 1.0
                })
        
        return stock_data
    
    def _calculate_portfolio_weights(
        self, 
        stock_data: List[Dict[str, any]], 
        strategy: str
    ) -> List[float]:
        """Calculate portfolio weights based on strategy"""
        
        n_stocks = len(stock_data)
        if n_stocks == 0:
            return []
        
        # For now, use equal weight allocation
        # In the future, this could be enhanced with:
        # - Risk parity
        # - Mean-variance optimization
        # - Factor-based allocation
        
        if "equal" in strategy.lower() or "diversified" in strategy.lower():
            return [1.0 / n_stocks] * n_stocks
        
        # Default to equal weight
        return [1.0 / n_stocks] * n_stocks
    
    def _calculate_portfolio_metrics(
        self, 
        stock_data: List[Dict[str, any]], 
        weights: List[float]
    ) -> Dict[str, any]:
        """Calculate portfolio risk metrics"""
        
        if not stock_data or not weights:
            return {}
        
        # Calculate weighted average beta
        weighted_beta = sum(stock.get('beta', 1.0) * weight 
                           for stock, weight in zip(stock_data, weights))
        
        # Calculate sector concentration
        sector_weights = {}
        for stock, weight in zip(stock_data, weights):
            sector = stock.get('sector', 'Unknown')
            sector_weights[sector] = sector_weights.get(sector, 0) + weight
        
        # Calculate concentration risk (Herfindahl index)
        concentration_risk = sum(w**2 for w in sector_weights.values())
        
        # Calculate average market cap
        avg_market_cap = sum(stock.get('market_cap', 0) * weight 
                           for stock, weight in zip(stock_data, weights))
        
        return {
            "portfolio_beta": weighted_beta,
            "concentration_risk": concentration_risk,
            "sector_count": len(sector_weights),
            "avg_market_cap": avg_market_cap,
            "stock_count": len(stock_data)
        }
    
    async def rebalance_portfolio(
        self, 
        current_portfolio: List[Dict[str, any]], 
        target_weights: List[float]
    ) -> Dict[str, any]:
        """Rebalance portfolio to target weights"""
        
        if len(current_portfolio) != len(target_weights):
            raise ValueError("Portfolio and weights length mismatch")
        
        # Calculate rebalancing trades
        trades = []
        for i, (stock, target_weight) in enumerate(zip(current_portfolio, target_weights)):
            current_weight = stock.get('weight', 0)
            weight_change = target_weight - current_weight
            
            if abs(weight_change) > 0.001:  # Only trade if change > 0.1%
                trades.append({
                    'symbol': stock['symbol'],
                    'current_weight': current_weight,
                    'target_weight': target_weight,
                    'weight_change': weight_change,
                    'action': 'buy' if weight_change > 0 else 'sell'
                })
        
        return {
            'trades': trades,
            'total_trades': len(trades),
            'rebalance_cost': self._estimate_rebalance_cost(trades)
        }
    
    def _estimate_rebalance_cost(self, trades: List[Dict[str, any]]) -> float:
        """Estimate transaction costs for rebalancing"""
        # Assume 0.1% transaction cost per trade
        transaction_cost = 0.001
        total_cost = sum(abs(trade['weight_change']) * transaction_cost for trade in trades)
        return total_cost
    
    def calculate_portfolio_value(
        self, 
        portfolio: List[Dict[str, any]], 
        prices: Dict[str, float]
    ) -> float:
        """Calculate current portfolio value given current prices"""
        total_value = 0
        for stock in portfolio:
            symbol = stock['symbol']
            weight = stock.get('weight', 0)
            current_price = prices.get(symbol, stock.get('current_price', 0))
            total_value += weight * current_price
        
        return total_value
