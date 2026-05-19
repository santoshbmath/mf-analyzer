import openai
import os
from dotenv import load_dotenv
from typing import Dict, Any
import json

# Load environment variables
load_dotenv()

class MutualFundAnalyzer:
    def __init__(self):
        """Initialize the MF Analyzer with OpenRouter API key"""
        self.api_key = os.getenv('OPENROUTER_API_KEY')
        if not self.api_key or self.api_key == 'your_openrouter_api_key_here':
            raise ValueError("OpenRouter API key not found or not configured. Please set OPENROUTER_API_KEY in your .env file.")
        
        # Get proxy settings from environment
        http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
        https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
        
        # Initialize OpenAI-compatible client for OpenRouter
        try:
            # Try with proxy support if available
            if http_proxy or https_proxy:
                import httpx
                
                # Create httpx client with proxy
                proxy_dict = {}
                if http_proxy:
                    proxy_dict["http://"] = http_proxy
                if https_proxy:
                    proxy_dict["https://"] = https_proxy
                
                # Create custom httpx client
                httpx_client = httpx.Client(proxies=proxy_dict)
                
                self.client = openai.OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=self.api_key,
                    http_client=httpx_client,
                    default_headers={
                        "HTTP-Referer": "http://localhost:8502",
                        "X-Title": "Mutual Fund Analyzer",
                    }
                )
            else:
                # No proxy configuration
                self.client = openai.OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=self.api_key,
                    default_headers={
                        "HTTP-Referer": "http://localhost:8502",
                        "X-Title": "Mutual Fund Analyzer",
                    }
                )
        except Exception as e:
            # Fallback to basic configuration if proxy setup fails
            print(f"Warning: Proxy setup failed, using direct connection: {e}")
            self.client = openai.OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.api_key,
                default_headers={
                    "HTTP-Referer": "http://localhost:8502",
                    "X-Title": "Mutual Fund Analyzer",
                }
            )
        
    def analyze_mutual_fund(self, fund_name: str, current_nav: float) -> Dict[str, Any]:
        """
        Analyze mutual fund using OpenRouter API with DeepSeek model
        
        Args:
            fund_name (str): Name of the mutual fund
            current_nav (float): Current Net Asset Value
            
        Returns:
            Dict containing analysis results
        """
        try:
            # Create comprehensive prompt for analysis
            prompt = self._create_analysis_prompt(fund_name, current_nav)
            
            # List of free models to try in order of preference
            models_to_try = [
                "deepseek/deepseek-r1:free",
                "qwen/qwen3-8b:free",
                "google/gemma-2-9b-it:free"
            ]
            
            last_error = None
            
            for model in models_to_try:
                try:
                    # Call OpenRouter API with current model
                    response = self.client.chat.completions.create(
                        model=model,
                        messages=[
                            {
                                "role": "system", 
                                "content": "You are a professional financial advisor specializing in mutual fund analysis. Provide comprehensive, accurate, and actionable insights."
                            },
                            {
                                "role": "user", 
                                "content": prompt
                            }
                        ],
                        max_tokens=1500,
                        temperature=0.7
                    )
                    
                    # If successful, parse response and return
                    analysis_text = response.choices[0].message.content
                    
                    # Structure the response
                    return {
                        "success": True,
                        "fund_name": fund_name,
                        "current_nav": current_nav,
                        "analysis": analysis_text,
                        "model_used": model,
                        "timestamp": self._get_current_timestamp()
                    }
                    
                except Exception as e:
                    last_error = e
                    print(f"Model {model} failed: {str(e)}")
                    continue
            
            # If all models failed, return error
            return {
                "success": False,
                "error": f"All models failed. Last error: {str(last_error)}",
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
        """Create comprehensive analysis prompt for ChatGPT"""
        prompt = f"""
        Analyze the Indian mutual fund "{fund_name}", using live market data and the user’s purchase NAV: ₹{current_nav} Provide a recommendation on whether to hold or exit the investment. The analysis should include:

        Calculation of user's personal return (based on current NAV vs. purchase NAV)

        Fund’s recent performance trends (1-year, 3-year, 5-year returns)

        Current Indian market conditions (macroeconomic trends, sector movements)

        Analysis of top holdings and their outlook

        Expense ratio, fees, and applicable exit load

        Fund manager’s tenure and historical performance

        Comparison with benchmarks (e.g. Nifty 50, Sensex, or category average)

        Risk factors (volatility, drawdowns, beta, sector concentration)

        SEBI category classification (e.g. large-cap, mid-cap, hybrid, etc.)

        ✅ Output Format:

        Use bullet points for each section

        Clearly state the user’s absolute and annualized returns

        End with a brief summary and a final verdict: Hold or Exit

        Include a confidence level (Low / Medium / High)
       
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
        
        method_info = ""
        if analysis_result.get("method"):
            method_info = f"**Connection Method**: {analysis_result['method']}  \n"
        
        formatted_text = f"""
        # 📊 Mutual Fund Analysis Report
        
        **Fund Name**: {analysis_result['fund_name']}  
        **Current NAV**: ₹{analysis_result['current_nav']}  
        {model_info}{method_info}**Analysis Date**: {analysis_result['timestamp']}
        
        ---
        
        {analysis_result['analysis']}
        
        ---
        
        *This analysis is generated using AI via OpenRouter and should not be considered as financial advice. Please consult with a certified financial advisor before making investment decisions.*
        """
        
        return formatted_text