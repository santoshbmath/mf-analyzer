"""
Alternative analyzer for testing purposes - simulates API response
"""

import os
from dotenv import load_dotenv
from typing import Dict, Any
from datetime import datetime

load_dotenv()

class TestMutualFundAnalyzer:
    def __init__(self):
        """Initialize the test analyzer"""
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        if not self.api_key or self.api_key == 'your_openrouter_api_key_here':
            raise ValueError("OpenRouter API key not found or not configured.")
    
    def analyze_mutual_fund(self, fund_name: str, current_nav: float) -> Dict[str, Any]:
        """
        Simulate mutual fund analysis for testing
        """
        try:
            # Simulate analysis (for testing when API is not available)
            analysis_text = f"""
## Fund Overview
{fund_name} is a mutual fund with current NAV of ₹{current_nav}.

**Note**: This is a simulated analysis for testing purposes. The actual app would connect to OpenRouter (DeepSeek model) for real analysis.

## Key Points
- Fund Type: Equity Fund (Assumed)
- Current NAV: ₹{current_nav}
- Risk Level: Moderate to High (Typical for equity funds)
- Investment Horizon: Long-term (3+ years recommended)

## Performance Analysis
- Fund appears to be trading at ₹{current_nav} per unit
- Historical performance data would be analyzed here
- Benchmark comparison would be provided

## Investment Recommendation
- **Recommendation**: Hold/Review (Based on generic equity fund profile)
- **Rationale**: Further analysis with real-time data needed
- **Suitable for**: Long-term wealth creation goals

## Risk Assessment
- **Volatility**: Moderate to High (Typical for equity funds)
- **Market Risk**: Subject to market fluctuations
- **Suitable Investor**: Risk-tolerant with long-term horizon

## Next Steps
1. Configure proper internet connection for real analysis
2. Verify OpenAI API key and quota
3. Run actual ChatGPT analysis for detailed insights

*This is a test/demo analysis. For real fund analysis, please ensure proper API connectivity.*
            """
            
            return {
                "success": True,
                "fund_name": fund_name,
                "current_nav": current_nav,
                "analysis": analysis_text,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "test_mode": True
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "fund_name": fund_name,
                "current_nav": current_nav,
                "test_mode": True
            }
    
    def format_analysis_for_display(self, analysis_result: Dict[str, Any]) -> str:
        """Format analysis result for better display"""
        if not analysis_result.get("success"):
            return f"❌ **Error in Analysis**: {analysis_result.get('error', 'Unknown error')}"
        
        test_notice = ""
        if analysis_result.get("test_mode"):
            test_notice = """
        > **🧪 TEST MODE**: This is a simulated analysis. Real analysis requires proper API connectivity.
        
        """
        
        formatted_text = f"""
        # 📊 Mutual Fund Analysis Report
        
        {test_notice}
        **Fund Name**: {analysis_result['fund_name']}  
        **Current NAV**: ₹{analysis_result['current_nav']}  
        **Analysis Date**: {analysis_result['timestamp']}
        
        ---
        
        {analysis_result['analysis']}
        
        ---
        
        *This analysis is for demonstration purposes. Please ensure proper API setup for real analysis.*
        """
        
        return formatted_text