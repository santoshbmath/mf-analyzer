import requests
import os
from dotenv import load_dotenv
from typing import Dict, Any
import json

# Load environment variables
load_dotenv()

class HttpMutualFundAnalyzer:
    def __init__(self):
        """Initialize the MF Analyzer with OpenRouter API key using requests"""
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        if not self.api_key or self.api_key == 'your_openrouter_api_key_here':
            raise ValueError("OpenRouter API key not found or not configured. Please set OPENROUTER_API_KEY in your .env file.")
        
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8502",
            "X-Title": "Mutual Fund Analyzer"
        }
        
        # Setup proxy configuration
        self.proxies = {}
        http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
        https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
        
        if http_proxy:
            self.proxies['http'] = http_proxy
        if https_proxy:
            self.proxies['https'] = https_proxy
        
    def analyze_mutual_fund(self, fund_name: str, current_nav: float) -> Dict[str, Any]:
        """
        Analyze mutual fund using OpenRouter API with direct HTTP requests
        """
        try:
            # Create comprehensive prompt for analysis
            prompt = self._create_analysis_prompt(fund_name, current_nav)
            
            # List of free models to try
            models_to_try = [
                "deepseek/deepseek-r1:free",
                "qwen/qwen3-8b:free",
                "google/gemma-2-9b-it:free"
            ]
            
            for model in models_to_try:
                try:
                    data = {
                        "model": model,
                        "messages": [
                            {
                                "role": "system", 
                                "content": "You are a professional financial advisor specializing in mutual fund analysis. Provide comprehensive, accurate, and actionable insights."
                            },
                            {
                                "role": "user", 
                                "content": prompt
                            }
                        ],
                        "max_tokens": 1500,
                        "temperature": 0.7
                    }
                    
                    response = requests.post(
                        self.base_url,
                        json=data,
                        headers=self.headers,
                        proxies=self.proxies if self.proxies else None,
                        timeout=60
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        analysis_text = result['choices'][0]['message']['content']
                        
                        return {
                            "success": True,
                            "fund_name": fund_name,
                            "current_nav": current_nav,
                            "analysis": analysis_text,
                            "model_used": model,
                            "timestamp": self._get_current_timestamp()
                        }
                    else:
                        print(f"Model {model} failed with status {response.status_code}: {response.text}")
                        continue
                        
                except requests.exceptions.RequestException as e:
                    print(f"Model {model} failed with network error: {e}")
                    continue
                except Exception as e:
                    print(f"Model {model} failed with error: {e}")
                    continue
            
            # If all models failed
            return {
                "success": False,
                "error": "All models failed or are temporarily unavailable. Please try again later.",
                "fund_name": fund_name,
                "current_nav": current_nav
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "fund_name": fund_name,
                "current_nav": current_nav
            }
    
    def _create_analysis_prompt(self, fund_name: str, current_nav: float) -> str:
        """Create comprehensive analysis prompt for AI"""
        prompt = f"""
        Please provide a comprehensive analysis of the mutual fund: {fund_name}
        Current NAV: ₹{current_nav}
        
        Please include the following in your analysis:
        
        1. **Fund Overview**: Brief description of the fund type, investment objective, and strategy
        
        2. **Performance Analysis**: 
           - Historical performance trends
           - Comparison with benchmark and category average
           - Risk-adjusted returns evaluation
        
        3. **Portfolio Composition**:
           - Sectoral allocation
           - Top holdings (if known)
           - Market cap distribution
        
        4. **Risk Assessment**:
           - Risk rating and volatility
           - Suitable investor profile
           - Market risk factors
        
        5. **Current Market Context**:
           - How current NAV compares to historical levels
           - Market conditions affecting the fund
        
        6. **Investment Recommendation**:
           - Buy/Hold/Sell recommendation with rationale
           - Investment horizon suggestions
           - Allocation recommendations
        
        7. **Key Strengths and Concerns**:
           - Positive factors
           - Potential risks or red flags
        
        Please format your response clearly with headings and bullet points for easy reading.
        If you don't have specific data about this fund, please provide general analysis framework and mention data limitations.
        """
        return prompt
    
    def _get_current_timestamp(self) -> str:
        """Get current timestamp for analysis"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def format_analysis_for_display(self, analysis_result: Dict[str, Any]) -> str:
        """Format analysis result for better display"""
        if not analysis_result.get("success"):
            return f"❌ **Error in Analysis**: {analysis_result.get('error', 'Unknown error')}"
        
        model_info = ""
        if analysis_result.get("model_used"):
            model_info = f"**AI Model**: {analysis_result['model_used']}  \n"
        
        formatted_text = f"""
        # 📊 Mutual Fund Analysis Report
        
        **Fund Name**: {analysis_result['fund_name']}  
        **Current NAV**: ₹{analysis_result['current_nav']}  
        {model_info}**Analysis Date**: {analysis_result['timestamp']}
        
        ---
        
        {analysis_result['analysis']}
        
        ---
        
        *This analysis is generated using AI via OpenRouter and should not be considered as financial advice. Please consult with a certified financial advisor before making investment decisions.*
        """
        
        return formatted_text