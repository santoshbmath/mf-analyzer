# Mutual Fund Analyzer

A Python application that analyzes mutual funds using AI models via OpenRouter and provides comprehensive insights to users through an interactive web interface.

## Features

- 📊 AI-powered mutual fund analysis using multiple models (DeepSeek, LLaMA, Gemma)
- 🌐 Interactive web interface using Streamlit  
- 🔧 Automatic fallback across multiple AI models for reliability
- 🏢 Corporate network support with proxy and SSL bypass options
- 📋 Comprehensive analysis reports with investment recommendations

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure API key** - Create a `.env` file:
```
OPENROUTER_API_KEY=your_openrouter_api_key_here
VERIFY_SSL=false  # For corporate networks with certificate issues
```

3. **Run the application:**
```bash
streamlit run app.py
```

4. **Access the app:** Open `http://localhost:8501` in your browser

## Project Structure

- `app.py` - Main Streamlit web application
- `simple_analyzer.py` - Primary analyzer with direct HTTP requests (most reliable)
- `http_analyzer.py` - HTTP-based analyzer with multiple model support
- `mf_analyzer.py` - OpenAI client-based analyzer (backup)
- `test_analyzer.py` - Fallback test analyzer
- `quick_test.py` - Connection testing utility
- `requirements.txt` - Python dependencies
- `.env` - Environment configuration (API keys, proxy settings)

## Configuration Options

### SSL Certificate Issues (Corporate Networks)
```
VERIFY_SSL=false  # Disable SSL verification
```

### Proxy Configuration
```
HTTP_PROXY=http://your-proxy:port
HTTPS_PROXY=https://your-proxy:port
```

## Usage

1. Enter mutual fund name and current NAV
2. Click "Analyze Fund" to get comprehensive AI analysis
3. View detailed reports including performance, risk assessment, and recommendations
4. The app automatically tries multiple AI models for best reliability