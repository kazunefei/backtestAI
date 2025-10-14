from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Optional
import yfinance as yf
import pandas as pd
import numpy as np
from pydantic import BaseModel
from app.services.llm_service import LLMService
from app.services.portfolio_service import PortfolioService

router = APIRouter()

class PortfolioStrategyRequest(BaseModel):
    strategy_description: str
    max_stocks: int = 20
    min_market_cap: Optional[float] = None
    exclude_sectors: Optional[List[str]] = None

class PortfolioResponse(BaseModel):
    strategy: str
    stocks: List[Dict[str, any]]
    total_weight: float
    sector_allocation: Dict[str, float]
    risk_metrics: Dict[str, float]

@router.post("/generate-portfolio", response_model=PortfolioResponse)
async def generate_portfolio(request: PortfolioStrategyRequest):
    """
    Generate a portfolio based on LLM strategy description
    """
    try:
        # Initialize services
        llm_service = LLMService()
        portfolio_service = PortfolioService()
        
        # Get stock recommendations from LLM
        stock_recommendations = await llm_service.generate_stock_recommendations(
            strategy=request.strategy_description,
            max_stocks=request.max_stocks,
            min_market_cap=request.min_market_cap,
            exclude_sectors=request.exclude_sectors
        )
        
        # Build portfolio with weights
        portfolio = await portfolio_service.build_portfolio(
            stock_recommendations=stock_recommendations,
            strategy=request.strategy_description
        )
        
        return portfolio
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating portfolio: {str(e)}")

@router.get("/stock-info/{symbol}")
async def get_stock_info(symbol: str):
    """
    Get detailed information about a specific stock
    """
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        return {
            "symbol": symbol,
            "name": info.get("longName", ""),
            "sector": info.get("sector", ""),
            "industry": info.get("industry", ""),
            "market_cap": info.get("marketCap", 0),
            "pe_ratio": info.get("trailingPE", 0),
            "price": info.get("currentPrice", 0),
            "description": info.get("longBusinessSummary", "")
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Stock not found: {str(e)}")

@router.get("/sectors")
async def get_sectors():
    """
    Get list of available sectors for filtering
    """
    return {
        "sectors": [
            "Technology", "Healthcare", "Financial Services", "Consumer Discretionary",
            "Industrials", "Consumer Staples", "Energy", "Materials", "Real Estate",
            "Utilities", "Communication Services"
        ]
    }
