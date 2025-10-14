from fastapi import APIRouter, HTTPException
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import pandas as pd
import numpy as np
from app.services.backtest_service import BacktestService
from app.services.benchmark_service import BenchmarkService
import yfinance as yf

router = APIRouter()

class BacktestRequest(BaseModel):
    portfolio: List[Dict[str, any]]  # List of stocks with weights
    start_date: str
    end_date: str
    initial_capital: float = 100000
    rebalance_frequency: str = "monthly"  # daily, weekly, monthly, quarterly

class BacktestResponse(BaseModel):
    portfolio_performance: Dict[str, any]
    benchmark_performance: Dict[str, any]
    comparison_metrics: Dict[str, any]
    monthly_returns: List[Dict[str, any]]
    risk_metrics: Dict[str, any]

@router.post("/run-backtest", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """
    Run backtest on a portfolio and compare with benchmarks
    """
    try:
        backtest_service = BacktestService()
        benchmark_service = BenchmarkService()
        
        # Run portfolio backtest
        portfolio_results = await backtest_service.run_portfolio_backtest(
            portfolio=request.portfolio,
            start_date=request.start_date,
            end_date=request.end_date,
            initial_capital=request.initial_capital,
            rebalance_frequency=request.rebalance_frequency
        )
        
        # Get benchmark performance
        benchmark_results = await benchmark_service.get_benchmark_performance(
            start_date=request.start_date,
            end_date=request.end_date
        )
        
        # Calculate comparison metrics
        comparison = backtest_service.compare_with_benchmark(
            portfolio_results, benchmark_results
        )
        
        return BacktestResponse(
            portfolio_performance=portfolio_results,
            benchmark_performance=benchmark_results,
            comparison_metrics=comparison,
            monthly_returns=portfolio_results.get("monthly_returns", []),
            risk_metrics=portfolio_results.get("risk_metrics", {})
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running backtest: {str(e)}")

@router.get("/benchmarks")
async def get_available_benchmarks():
    """
    Get list of available benchmark indices
    """
    return {
        "benchmarks": [
            {"symbol": "SPY", "name": "S&P 500", "description": "Large-cap US stocks"},
            {"symbol": "QQQ", "name": "NASDAQ 100", "description": "Large-cap tech stocks"},
            {"symbol": "IWM", "name": "Russell 2000", "description": "Small-cap US stocks"},
            {"symbol": "VTI", "name": "Total Stock Market", "description": "Broad US market"},
            {"symbol": "VEA", "name": "Developed Markets", "description": "International developed markets"},
            {"symbol": "VWO", "name": "Emerging Markets", "description": "Emerging market stocks"}
        ]
    }

@router.get("/risk-free-rate")
async def get_risk_free_rate():
    """
    Get current risk-free rate (10-year Treasury)
    """
    try:
        # Get 10-year Treasury rate
        treasury = yf.Ticker("^TNX")
        rate = treasury.history(period="1d")["Close"].iloc[-1]
        return {"risk_free_rate": float(rate)}
    except Exception as e:
        # Fallback rate
        return {"risk_free_rate": 0.04}
