# Trading API Tester

A comprehensive web application for testing APIs related to Stock, Options, and Cryptocurrency Trading. Built with Python Flask and featuring a modern, responsive interface with real-time data visualization.

![Trading API Tester](https://img.shields.io/badge/Python-3.11-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🚀 Features Overview

### 📈 Stock API Testing
- **Data Source**: Yahoo Finance API via `yfinance` library
- **Real-time stock data** with company fundamentals
- **Interactive candlestick charts** powered by Plotly.js
- **Comprehensive metrics**: Current price, market cap, P/E ratio, trading volume
- **Historical data**: 1-month price history with OHLC data
- **Support for all major exchanges**: NYSE, NASDAQ, international markets

### 🪙 Cryptocurrency API Testing
- **Data Source**: Binance Exchange API via `ccxt` library
- **Real-time cryptocurrency data** with trading pairs
- **30-day price charts** with candlestick visualization
- **Market metrics**: 24h price changes, highs, lows, trading volume
- **Multi-exchange support**: Binance as primary source
- **Major cryptocurrencies**: Bitcoin, Ethereum, and 100+ altcoins

### 📊 Options API Testing
- **Data Source**: Yahoo Finance Options API
- **Complete options chains** for stocks with derivatives
- **Call and Put options** with detailed pricing
- **Strike prices, premiums, volume** and open interest
- **Multiple expiration dates** support
- **Real-time options pricing** updates

### 🔧 Custom API Testing
- **Universal REST API client** for any endpoint
- **HTTP Methods**: GET, POST, PUT, DELETE support
- **Custom headers and authentication** (Bearer tokens, API keys)
- **JSON request/response** formatting and validation
- **Error handling** with detailed status codes
- **Perfect for testing** proprietary trading APIs

### 🌍 Market Overview Section - Detailed Data Explanation

The **Market Overview** section provides a real-time dashboard of popular financial instruments. Here's exactly what data is displayed and where it comes from:

#### 📊 Stock Data Sources & Metrics

**Selected Stocks**: 
- **AAPL** (Apple Inc.)
- **GOOGL** (Alphabet Inc.)
- **MSFT** (Microsoft Corporation)
- **TSLA** (Tesla Inc.)
- **AMZN** (Amazon.com Inc.)

**Data Source**: Yahoo Finance API via `yfinance` Python library

**Extracted Metrics**:
```python
stock_data = {
    'symbol': 'AAPL',                    # Stock ticker symbol
    'price': info.get('currentPrice'),   # Current market price in USD
    'change': info.get('regularMarketChangePercent')  # % change from previous close
}
```

**Data Fields Explained**:
- **Symbol**: Official stock ticker (e.g., AAPL, GOOGL)
- **Current Price**: Real-time stock price in USD
- **Percentage Change**: Day-over-day percentage change from previous close
  - 🟢 **Green**: Positive change (stock up)
  - 🔴 **Red**: Negative change (stock down)

#### 💰 Cryptocurrency Data Sources & Metrics

**Selected Cryptocurrencies**:
- **BTC/USDT** (Bitcoin to Tether)
- **ETH/USDT** (Ethereum to Tether)
- **BNB/USDT** (Binance Coin to Tether)
- **ADA/USDT** (Cardano to Tether)
- **SOL/USDT** (Solana to Tether)

**Data Source**: Binance Exchange API via `ccxt` library

**Extracted Metrics**:
```python
crypto_data = {
    'symbol': 'BTC/USDT',              # Trading pair symbol
    'price': ticker['last'],           # Last traded price in USDT
    'change': ticker['percentage']     # 24-hour percentage change
}
```

**Data Fields Explained**:
- **Trading Pair**: Cryptocurrency paired with USDT (USD Tether)
- **Last Price**: Most recent transaction price in USDT
- **24h Change**: Percentage change over the last 24 hours
  - 🟢 **Green**: Price increase (bullish)
  - 🔴 **Red**: Price decrease (bearish)

#### 🔄 Data Refresh & Update Frequency

- **Manual Refresh**: Click "Load Market Data" button for instant updates
- **Auto-load**: Data loads automatically when page is first opened
- **Real-time**: Data is fetched directly from live APIs (not cached)
- **Error Handling**: Graceful fallbacks if individual symbols fail to load

#### 📡 API Integration Details

**Stock Data Flow**:
```
Browser → Flask App → yfinance → Yahoo Finance → Real-time Stock Data
```

**Crypto Data Flow**:
```
Browser → Flask App → ccxt → Binance API → Real-time Crypto Data
```

## 🛠 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Internet connection for API access
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd ApiTest
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python app.py
   ```

4. **Access the web interface:**
   ```
   http://localhost:5000
   ```

### Alternative Installation (Virtual Environment)

```bash
# Create virtual environment
python -m venv trading_api_env

# Activate virtual environment
# Windows:
trading_api_env\Scripts\activate
# macOS/Linux:
source trading_api_env/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run application
python app.py
```

## 📋 Dependencies & Libraries

### Core Framework
- **Flask 2.3.3**: Web framework and API server
- **Flask-CORS 4.0.0**: Cross-origin resource sharing

### Data Sources
- **yfinance 0.2.18**: Yahoo Finance API client for stocks/options
- **ccxt ≥4.4.0**: Cryptocurrency exchange API client
- **requests 2.31.0**: HTTP client for custom API testing

### Data Processing
- **pandas 2.0.3**: Data manipulation and analysis
- **numpy**: Numerical computing (dependency of pandas)

### Visualization
- **plotly 5.17.0**: Interactive charts and graphs

### Configuration
- **python-dotenv 1.0.0**: Environment variable management

## 🎯 Usage Examples

### Stock API Testing
```bash
# Test Apple stock
URL: GET /api/stock/AAPL

# Response:
{
  "success": true,
  "symbol": "AAPL",
  "current_price": 175.50,
  "market_cap": 2750000000000,
  "pe_ratio": 28.5,
  "volume": 45000000,
  "company_name": "Apple Inc.",
  "chart": "<plotly_json_data>"
}
```

### Crypto API Testing
```bash
# Test Bitcoin
URL: GET /api/crypto/BTC

# Response:
{
  "success": true,
  "symbol": "BTC/USDT",
  "current_price": 43250.75,
  "high_24h": 44000.00,
  "low_24h": 42500.00,
  "volume_24h": 15750.25,
  "change_24h": 2.35,
  "chart": "<plotly_json_data>"
}
```

### Custom API Testing
```bash
# Test external trading API
Method: POST
URL: https://api.example.com/trading/orders
Headers: {
  "Authorization": "Bearer your_api_key",
  "Content-Type": "application/json"
}
Body: {
  "symbol": "BTCUSD",
  "side": "buy",
  "amount": 0.1
}
```

## 🔧 Configuration Options

### Environment Variables
Create a `.env` file in the project root:

```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
DEBUG=True
HOST=0.0.0.0
PORT=5000

# Optional: Premium API Keys for enhanced features
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key
POLYGON_API_KEY=your_polygon_key
FINNHUB_API_KEY=your_finnhub_key
```

### Customizing Market Overview

To modify the stocks/cryptos displayed in Market Overview, edit `app.py`:

```python
# Line ~150: Popular stocks list
stocks = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'YOUR_STOCK']

# Line ~165: Popular cryptos list  
cryptos = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL', 'YOUR_CRYPTO']
```

## 🚨 Error Handling & Troubleshooting

### Common Issues

1. **Module not found errors**:
   ```bash
   pip install -r requirements.txt
   ```

2. **API rate limits**:
   - Yahoo Finance: ~2000 requests/hour
   - Binance: ~1200 requests/minute
   - Wait between requests if hitting limits

3. **Network errors**:
   - Check internet connection
   - Verify firewall settings
   - Some corporate networks block financial APIs

4. **Invalid symbols**:
   - Use correct ticker symbols (AAPL, not Apple)
   - Crypto symbols must exist on Binance
   - Check symbol format (BTC, not BITCOIN)

### Debug Mode

Enable detailed error logging:
```python
# In app.py
app.run(debug=True, host='0.0.0.0', port=5000)
```

## 🔒 Security Considerations

### API Keys
- Never commit API keys to version control
- Use environment variables for sensitive data
- Rotate keys regularly for production use

### CORS Policy
- Currently allows all origins for development
- Restrict origins in production:
```python
CORS(app, origins=['https://yourdomain.com'])
```

### Rate Limiting
Consider implementing rate limiting for production:
```python
from flask_limiter import Limiter
limiter = Limiter(app, key_func=get_remote_address)
```

## 🚀 Deployment Options

### Local Development
```bash
python app.py
# Access: http://localhost:5000
```

### Production Deployment

#### Using Gunicorn (Recommended)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

#### Using Docker
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

#### Cloud Platforms
- **Heroku**: Add `Procfile` with `web: gunicorn app:app`
- **AWS EC2**: Use systemd service with gunicorn
- **Google Cloud**: Use Cloud Run or App Engine
- **Azure**: Use App Service with Python runtime

## 🧪 Testing & Development

### Running Tests
```bash
# Install test dependencies
pip install pytest pytest-flask

# Run tests
pytest tests/

# Run with coverage
pytest --cov=app tests/
```

### API Testing with curl
```bash
# Test stock endpoint
curl http://localhost:5000/api/stock/AAPL

# Test crypto endpoint
curl http://localhost:5000/api/crypto/BTC

# Test custom API
curl -X POST http://localhost:5000/api/custom \
  -H "Content-Type: application/json" \
  -d '{"url": "https://api.example.com", "method": "GET"}'
```

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make changes and test thoroughly
4. Submit a pull request

### Code Style
- Follow PEP 8 for Python code
- Use meaningful variable names
- Add docstrings for new functions
- Include error handling

### Adding New Features
- **New API endpoints**: Add to `app.py` with proper error handling
- **New data sources**: Update `requirements.txt` and document usage
- **UI improvements**: Modify `templates/index.html` with responsive design

## 📊 Performance Optimization

### Caching
Implement Redis caching for frequently requested data:
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'redis'})

@cache.memoize(timeout=300)  # 5-minute cache
def get_stock_data(symbol):
    # Existing stock data logic
```

### Database Integration
For historical data storage:
```python
# Add to requirements.txt
# SQLAlchemy==2.0.0
# Flask-SQLAlchemy==3.0.0

from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy(app)
```

## 📈 Monitoring & Analytics

### Application Monitoring
```python
# Add logging
import logging
logging.basicConfig(level=logging.INFO)

# Monitor API response times
from time import time
start_time = time()
# API call
response_time = time() - start_time
app.logger.info(f"API call took {response_time:.2f}s")
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

**Important**: This application is designed for educational and testing purposes only. 

- **Not for actual trading**: Do not use for real financial decisions
- **Data accuracy**: Market data is provided "as-is" without guarantees
- **Financial advice**: This tool does not provide investment advice
- **Risk warning**: Trading financial instruments involves substantial risk
- **Regulatory compliance**: Ensure compliance with local financial regulations

Always consult with licensed financial professionals before making investment decisions.

## 🆘 Support & Contact

### Getting Help
1. **Documentation**: Check this README first
2. **Issues**: Search existing GitHub issues
3. **Discussions**: Use GitHub Discussions for questions
4. **Bug Reports**: Create detailed issue reports

### Reporting Problems
Include the following in bug reports:
- Python version
- Operating system
- Error messages (full traceback)
- Steps to reproduce
- Expected vs actual behavior

### Feature Requests
- Describe the use case clearly
- Explain the expected behavior
- Consider implementation complexity
- Check if similar features exist

---

**Built with ❤️ for the trading and development community** 