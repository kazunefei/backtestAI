from openai import AsyncOpenAI
from typing import List, Dict, Optional
import json
import re
from app.core.config import settings

class LLMService:
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def generate_stock_recommendations(
        self, 
        strategy: str, 
        max_stocks: int = 20,
        min_market_cap: Optional[float] = None,
        exclude_sectors: Optional[List[str]] = None
    ) -> List[Dict[str, any]]:
        """
        Use LLM to generate stock recommendations based on strategy
        """
        
        # Build the prompt
        prompt = self._build_stock_recommendation_prompt(
            strategy, max_stocks, min_market_cap, exclude_sectors
        )
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a professional financial analyst with expertise in portfolio construction and stock selection."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            # Parse the response
            recommendations = self._parse_stock_recommendations(
                response.choices[0].message.content
            )
            
            return recommendations
            
        except Exception as e:
            raise Exception(f"Error generating stock recommendations: {str(e)}")
    
    def _build_stock_recommendation_prompt(
        self, 
        strategy: str, 
        max_stocks: int,
        min_market_cap: Optional[float],
        exclude_sectors: Optional[List[str]]
    ) -> str:
        """Build the prompt for stock recommendations"""
        
        prompt = f"""
        Based on the following investment strategy: "{strategy}"
        
        Please recommend {max_stocks} stocks that align with this strategy. For each stock, provide:
        1. Stock symbol (use standard ticker symbols)
        2. Company name
        3. Sector
        4. Brief reasoning for inclusion
        5. Market cap (if known)
        
        Requirements:
        - Focus on liquid, well-known stocks
        - Ensure sector diversification unless strategy specifically focuses on one sector
        - Prioritize companies with strong fundamentals
        """
        
        if min_market_cap:
            prompt += f"\n- Minimum market cap: ${min_market_cap:,.0f}"
        
        if exclude_sectors:
            prompt += f"\n- Exclude these sectors: {', '.join(exclude_sectors)}"
        
        prompt += """
        
        Format your response as a JSON array with this structure:
        [
            {
                "symbol": "AAPL",
                "name": "Apple Inc.",
                "sector": "Technology",
                "reasoning": "Strong fundamentals and market leadership",
                "market_cap": 3000000000000
            }
        ]
        
        Only return the JSON array, no additional text.
        """
        
        return prompt
    
    def _parse_stock_recommendations(self, response: str) -> List[Dict[str, any]]:
        """Parse the LLM response into structured recommendations"""
        try:
            # Extract JSON from response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                recommendations = json.loads(json_str)
                
                # Validate and clean the data
                cleaned_recommendations = []
                for rec in recommendations:
                    if isinstance(rec, dict) and "symbol" in rec:
                        cleaned_rec = {
                            "symbol": rec.get("symbol", "").upper(),
                            "name": rec.get("name", ""),
                            "sector": rec.get("sector", ""),
                            "reasoning": rec.get("reasoning", ""),
                            "market_cap": rec.get("market_cap", 0)
                        }
                        cleaned_recommendations.append(cleaned_rec)
                
                return cleaned_recommendations
            else:
                raise ValueError("No JSON array found in response")
                
        except Exception as e:
            # Fallback: try to extract stock symbols from text
            symbols = re.findall(r'\b[A-Z]{1,5}\b', response)
            return [{"symbol": symbol, "name": "", "sector": "", "reasoning": "", "market_cap": 0} 
                   for symbol in symbols[:20]]
    
    async def analyze_portfolio_risk(self, portfolio: List[Dict[str, any]]) -> Dict[str, any]:
        """
        Use LLM to analyze portfolio risk and provide insights
        """
        portfolio_summary = self._create_portfolio_summary(portfolio)
        
        prompt = f"""
        Analyze the following portfolio for risk factors and provide insights:
        
        {portfolio_summary}
        
        Please provide:
        1. Overall risk assessment (Low/Medium/High)
        2. Key risk factors
        3. Sector concentration risks
        4. Recommendations for risk mitigation
        
        Format as JSON with keys: risk_level, risk_factors, sector_risks, recommendations
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a risk management expert specializing in portfolio analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            return self._parse_risk_analysis(response.choices[0].message.content)
            
        except Exception as e:
            return {
                "risk_level": "Medium",
                "risk_factors": ["Unable to analyze"],
                "sector_risks": {},
                "recommendations": ["Manual review recommended"]
            }
    
    def _create_portfolio_summary(self, portfolio: List[Dict[str, any]]) -> str:
        """Create a summary of the portfolio for LLM analysis"""
        summary = "Portfolio Holdings:\n"
        for stock in portfolio:
            summary += f"- {stock.get('symbol', 'N/A')}: {stock.get('weight', 0):.2%} "
            summary += f"({stock.get('sector', 'Unknown sector')})\n"
        
        # Add sector breakdown
        sectors = {}
        for stock in portfolio:
            sector = stock.get('sector', 'Unknown')
            weight = stock.get('weight', 0)
            sectors[sector] = sectors.get(sector, 0) + weight
        
        summary += "\nSector Allocation:\n"
        for sector, weight in sectors.items():
            summary += f"- {sector}: {weight:.2%}\n"
        
        return summary
    
    def _parse_risk_analysis(self, response: str) -> Dict[str, any]:
        """Parse risk analysis response"""
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
        except:
            pass
        
        return {
            "risk_level": "Medium",
            "risk_factors": ["Analysis unavailable"],
            "sector_risks": {},
            "recommendations": ["Manual review recommended"]
        }
