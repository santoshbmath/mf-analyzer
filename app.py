import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv

# Always prioritize simple analyzer for better reliability
try:
    from simple_analyzer import SimpleMutualFundAnalyzer as MutualFundAnalyzer
    ANALYZER_MODE = "simple_http"
except Exception:
    # Check if proxy is configured
    http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
    https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
    use_proxy = bool(http_proxy or https_proxy)
    
    # Prefer HTTP analyzer when proxy is configured due to better compatibility
    if use_proxy:
        try:
            from http_analyzer import HttpMutualFundAnalyzer as MutualFundAnalyzer
            ANALYZER_MODE = "http_requests"
        except Exception:
            try:
                from mf_analyzer import MutualFundAnalyzer
                ANALYZER_MODE = "openai_client"
            except Exception:
                from test_analyzer import TestMutualFundAnalyzer as MutualFundAnalyzer
                ANALYZER_MODE = "test"
    else:
        try:
            from mf_analyzer import MutualFundAnalyzer
            ANALYZER_MODE = "openai_client"
        except Exception:
            try:
                from http_analyzer import HttpMutualFundAnalyzer as MutualFundAnalyzer
                ANALYZER_MODE = "http_requests"
            except Exception:
                from test_analyzer import TestMutualFundAnalyzer as MutualFundAnalyzer
                ANALYZER_MODE = "test"

# Load environment variables
load_dotenv()

# Configure Streamlit page
st.set_page_config(
    page_title="Mutual Fund Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 3rem;
    }
    .input-section {
        background-color: #f0f2f6;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .analysis-section {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 10px;
        border: 1px solid #e0e0e0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function"""
    
    # Header
    st.markdown('<h1 class="main-header">📊 Mutual Fund Analyzer</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Get AI-powered insights on mutual fund investments</p>', unsafe_allow_html=True)
    
    # Sidebar for information
    with st.sidebar:
        st.header("ℹ️ About")
        st.write("""
        This tool analyzes mutual funds using AI via OpenRouter (DeepSeek model) to provide:
        - Performance insights
        - Risk assessment
        - Investment recommendations
        - Portfolio analysis
        """)
        
        st.header("🔧 Setup")
        api_key_status = check_api_key()
        if api_key_status:
            st.success("✅ OpenRouter API key configured")
        else:
            st.error("❌ OpenRouter API key not found")
            st.write("Please add your OpenRouter API key to the .env file")
        
        # Show proxy status
        http_proxy = os.getenv('HTTP_PROXY') or os.getenv('http_proxy')
        https_proxy = os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')
        
        if http_proxy or https_proxy:
            st.info("🌐 Proxy configuration detected")
            if http_proxy:
                st.write(f"HTTP Proxy: {http_proxy}")
            if https_proxy:
                st.write(f"HTTPS Proxy: {https_proxy}")
        else:
            st.write("📡 Direct connection (no proxy)")
        
        # Show analyzer mode
        if ANALYZER_MODE == "test":
            st.warning("🧪 Running in TEST MODE")
            st.write("Using simulated analysis due to connectivity issues")
        elif ANALYZER_MODE == "http_requests":
            st.info("🌐 Using HTTP Requests mode")
            st.write("Direct API calls to OpenRouter")
        else:
            st.info("🚀 Using OpenAI Client mode")
            st.write("OpenAI-compatible client for OpenRouter")
        
        st.header("📋 Instructions")
        st.write("""
        1. Enter the mutual fund name
        2. Input current NAV value
        3. Click 'Analyze Fund' button
        4. Review the AI-generated analysis
        """)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown('<div class="input-section">', unsafe_allow_html=True)
        st.subheader("🔍 Fund Details")
        
        # Input form
        with st.form("fund_analysis_form"):
            fund_name = st.text_input(
                "Mutual Fund Name",
                placeholder="e.g., SBI Blue Chip Fund",
                help="Enter the complete name of the mutual fund"
            )
            
            current_nav = st.number_input(
                "Current NAV (₹)",
                min_value=0.01,
                max_value=10000.0,
                value=100.0,
                step=0.01,
                help="Enter the current Net Asset Value"
            )
            
            submitted = st.form_submit_button("🚀 Analyze Fund", use_container_width=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Sample funds for testing
        st.subheader("💡 Sample Funds")
        sample_funds = [
            {"name": "SBI Blue Chip Fund", "nav": 78.45},
            {"name": "HDFC Top 100 Fund", "nav": 156.23},
            {"name": "ICICI Prudential Technology Fund", "nav": 234.67},
            {"name": "Axis Long Term Equity Fund", "nav": 89.12}
        ]
        
        for fund in sample_funds:
            if st.button(f"{fund['name']} (₹{fund['nav']})", key=fund['name']):
                st.session_state.sample_fund_name = fund['name']
                st.session_state.sample_nav = fund['nav']
                st.rerun()
    
    with col2:
        st.markdown('<div class="analysis-section">', unsafe_allow_html=True)
        st.subheader("📈 Analysis Results")
        
        # Handle sample fund selection
        if hasattr(st.session_state, 'sample_fund_name'):
            fund_name = st.session_state.sample_fund_name
            current_nav = st.session_state.sample_nav
            submitted = True
            # Clear the session state
            del st.session_state.sample_fund_name
            del st.session_state.sample_nav
        
        # Process analysis
        if submitted and fund_name:
            if not check_api_key():
                st.error("❌ OpenRouter API key not configured. Please check your .env file.")
                return
            
            with st.spinner("🔄 Analyzing mutual fund... This may take a few moments."):
                try:
                    # Initialize analyzer
                    analyzer = MutualFundAnalyzer()
                    
                    # Perform analysis
                    result = analyzer.analyze_mutual_fund(fund_name, current_nav)
                    
                    if result["success"]:
                        # Display formatted analysis
                        formatted_analysis = analyzer.format_analysis_for_display(result)
                        st.markdown(formatted_analysis)
                        
                        # Show test mode warning if applicable
                        if result.get("test_mode"):
                            st.warning("⚠️ **Test Mode Active**: This is a simulated analysis. For real analysis, please check your internet connection and OpenAI API setup.")
                        
                        # Add download option
                        st.download_button(
                            label="📥 Download Analysis Report",
                            data=formatted_analysis,
                            file_name=f"{fund_name.replace(' ', '_')}_analysis.md",
                            mime="text/markdown"
                        )
                        
                    else:
                        st.error(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
                        
                        # Suggest fallback to test mode
                        if "Connection" in str(result.get('error', '')):
                            st.info("💡 **Tip**: There seems to be a connection issue. The app can still run in test mode for demonstration purposes.")
                            
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
                    
                    # Suggest test mode for connection issues
                    if "Connection" in str(e) or "network" in str(e).lower():
                        st.info("💡 **Suggestion**: If you're having connection issues, the app includes a test mode for demonstration purposes.")
                    
        elif submitted and not fund_name:
            st.warning("⚠️ Please enter a mutual fund name to analyze.")
        else:
            st.info("👆 Enter fund details and click 'Analyze Fund' to get started.")
            
            # Display placeholder content
            st.markdown("""
            ### What you'll get:
            
            📊 **Comprehensive Analysis**
            - Fund overview and investment strategy
            - Performance vs benchmarks
            - Risk assessment and rating
            
            💡 **Investment Insights**
            - Buy/Hold/Sell recommendations
            - Suitable investor profile
            - Allocation suggestions
            
            📈 **Market Context**
            - Current market conditions
            - Historical performance trends
            - Sector allocation breakdown
            
            ⚠️ **Risk Factors**
            - Volatility analysis
            - Market risks
            - Investment horizon guidance
            """)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Footer warning
    st.markdown('<div class="warning-box">', unsafe_allow_html=True)
    st.warning("⚠️ **Disclaimer**: This analysis is for informational purposes only and should not be considered as financial advice. Please consult with a certified financial advisor before making investment decisions.")
    st.markdown('</div>', unsafe_allow_html=True)

def check_api_key():
    """Check if OpenRouter API key is configured"""
    api_key = os.getenv('OPENROUTER_API_KEY')
    return api_key and api_key != 'your_openrouter_api_key_here' and len(api_key) > 10

if __name__ == "__main__":
    main()