from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, stocks, backtest
from app.core.config import settings

app = FastAPI(
    title="Stock LLM App",
    description="AI-powered stock analysis and backtesting platform",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(stocks.router, prefix="/api/stocks", tags=["stocks"])
app.include_router(backtest.router, prefix="/api/backtest", tags=["backtesting"])

@app.get("/")
async def root():
    return {"message": "Stock LLM App API"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
