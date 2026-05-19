"""
Quick test for the fixed MF Analyzer
"""

import os
from dotenv import load_dotenv

load_dotenv()

def test_fixed_analyzer():
    print("🧪 Testing Fixed MF Analyzer...")
    
    # Check API key
    api_key = os.getenv('OPENROUTER_API_KEY')
    if not api_key or api_key == 'your_openrouter_api_key_here':
        print("❌ API key not configured")
        return False
    
    print("✅ API key found")
    
    try:
        from mf_analyzer import MutualFundAnalyzer
        print("✅ Analyzer imported successfully")
        
        analyzer = MutualFundAnalyzer()
        print("✅ Analyzer initialized successfully")
        
        # Quick test
        result = analyzer.analyze_mutual_fund("Test Fund", 100.0)
        if result.get("success"):
            print("✅ Analysis test passed!")
            print(f"Response length: {len(result.get('analysis', ''))}")
            return True
        else:
            print(f"❌ Analysis failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    if test_fixed_analyzer():
        print("\n🎉 Everything is working! You can now run:")
        print("streamlit run app.py")
    else:
        print("\n❌ There are still issues. Please check your .env file.")