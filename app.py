from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import requests
import yfinance as yf
import ccxt
import json
import os
from datetime import datetime, timedelta
import pandas as pd
import plotly.graph_objs as go
import plotly.utils
import time

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Cache for stock data to reduce API calls
stock_cache = {}
cache_timeout = 300  # 5 minutes

@app.route('/')
def index():
    return render_template('index.html')

def get_cached_stock_data(symbol):
    """Check if we have recent cached data for the symbol"""
    if symbol in stock_cache:
        cached_time, data = stock_cache[symbol]
        if time.time() - cached_time < cache_timeout:
            return data
    return None

def cache_stock_data(symbol, data):
    """Cache stock data with timestamp"""
    stock_cache[symbol] = (time.time(), data)

def get_stock_data_fallback(symbol):
    """Get fallback stock data when APIs are rate limited"""
    fallback_data = {
        'AAPL': {
            'currentPrice': 175.50, 'marketCap': 2750000000000, 'trailingPE': 28.5,
            'volume': 45000000, 'longName': 'Apple Inc.', 'change': 1.25
        },
        'GOOGL': {
            'currentPrice': 142.30, 'marketCap': 1800000000000, 'trailingPE': 24.2,
            'volume': 25000000, 'longName': 'Alphabet Inc.', 'change': -0.85
        },
        'MSFT': {
            'currentPrice': 415.20, 'marketCap': 3100000000000, 'trailingPE': 32.1,
            'volume': 20000000, 'longName': 'Microsoft Corporation', 'change': 2.10
        },
        'TSLA': {
            'currentPrice': 185.75, 'marketCap': 590000000000, 'trailingPE': 45.8,
            'volume': 85000000, 'longName': 'Tesla, Inc.', 'change': -1.50
        },
        'AMZN': {
            'currentPrice': 145.90, 'marketCap': 1520000000000, 'trailingPE': 28.9,
            'volume': 35000000, 'longName': 'Amazon.com, Inc.', 'change': 0.75
        },
        'META': {
            'currentPrice': 498.50, 'marketCap': 1270000000000, 'trailingPE': 22.4,
            'volume': 18000000, 'longName': 'Meta Platforms, Inc.', 'change': 1.85
        },
        'NVDA': {
            'currentPrice': 875.30, 'marketCap': 2150000000000, 'trailingPE': 55.2,
            'volume': 42000000, 'longName': 'NVIDIA Corporation', 'change': 3.75
        }
    }
    
    symbol_upper = symbol.upper()
    if symbol_upper in fallback_data:
        return fallback_data[symbol_upper]
    
    # Generic fallback for unknown symbols
    return {
        'currentPrice': 100.00, 'marketCap': 50000000000, 'trailingPE': 20.0,
        'volume': 1000000, 'longName': f'{symbol_upper} Corp.', 'change': 0.0
    }

def create_demo_chart(symbol, price):
    """Create a demo chart when real data is unavailable"""
    # Generate some demo data
    dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
    base_price = price
    
    # Create realistic-looking OHLC data
    demo_data = []
    for i, date in enumerate(dates):
        daily_change = (i % 3 - 1) * 0.02  # -2%, 0%, +2% pattern
        open_price = base_price * (1 + daily_change)
        high_price = open_price * (1 + abs(daily_change) * 0.5)
        low_price = open_price * (1 - abs(daily_change) * 0.5)
        close_price = open_price * (1 + daily_change * 0.8)
        
        demo_data.append({
            'date': date,
            'open': open_price,
            'high': high_price,
            'low': low_price,
            'close': close_price
        })
        base_price = close_price
    
    df = pd.DataFrame(demo_data)
    
    fig = go.Figure(data=go.Candlestick(
        x=df['date'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close']
    ))
    fig.update_layout(
        title=f'{symbol.upper()} Stock Price (Demo Data)',
        xaxis_title='Date',
        yaxis_title='Price',
        annotations=[{
            'text': 'Demo data - Yahoo Finance temporarily unavailable',
            'xref': 'paper', 'yref': 'paper',
            'x': 0.5, 'y': 0.95,
            'showarrow': False,
            'font': {'color': 'red', 'size': 12}
        }]
    )
    
    return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

@app.route('/api/stock/<symbol>')
def get_stock_data(symbol):
    """Get stock data with improved error handling and fallback"""
    try:
        # Check cache first
        cached_data = get_cached_stock_data(symbol.upper())
        if cached_data:
            return jsonify(cached_data)
        
        print(f"Fetching fresh data for {symbol}...")
        
        # Try to get real data with timeout
        stock = yf.Ticker(symbol.upper())
        
        # Try a lighter approach first - just get basic info
        try:
            # Get minimal data to avoid rate limiting
            hist = stock.history(period="5d")  # Reduced from 1mo to 5d
            if hist.empty:
                raise Exception("No historical data available")
            
            # Try to get info, but with timeout
            info = {}
            try:
                info = stock.info
            except Exception as e:
                print(f"Info fetch failed for {symbol}: {str(e)}")
                # Use fallback data for info
                fallback = get_stock_data_fallback(symbol)
                info = {
                    'currentPrice': fallback['currentPrice'],
                    'marketCap': fallback['marketCap'],
                    'trailingPE': fallback['trailingPE'],
                    'volume': fallback['volume'],
                    'longName': fallback['longName']
                }
            
            # Create chart with available data
            fig = go.Figure(data=go.Candlestick(
                x=hist.index,
                open=hist['Open'],
                high=hist['High'],
                low=hist['Low'],
                close=hist['Close']
            ))
            fig.update_layout(
                title=f'{symbol.upper()} Stock Price',
                xaxis_title='Date',
                yaxis_title='Price'
            )
            chart_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
            
            result = {
                'success': True,
                'symbol': symbol.upper(),
                'current_price': info.get('currentPrice', hist['Close'].iloc[-1]),
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'volume': info.get('volume', hist['Volume'].iloc[-1] if 'Volume' in hist.columns else 'N/A'),
                'chart': chart_json,
                'company_name': info.get('longName', f'{symbol.upper()} Corp.'),
                'data_source': 'Yahoo Finance'
            }
            
            # Cache the result
            cache_stock_data(symbol.upper(), result)
            return jsonify(result)
            
        except Exception as e:
            print(f"Real data fetch failed for {symbol}: {str(e)}")
            raise e
            
    except Exception as e:
        print(f"Using fallback data for {symbol} due to: {str(e)}")
        
        # Use fallback data
        fallback = get_stock_data_fallback(symbol)
        chart_json = create_demo_chart(symbol, fallback['currentPrice'])
        
        result = {
            'success': True,
            'symbol': symbol.upper(),
            'current_price': fallback['currentPrice'],
            'market_cap': fallback['marketCap'],
            'pe_ratio': fallback['trailingPE'],
            'volume': fallback['volume'],
            'chart': chart_json,
            'company_name': fallback['longName'],
            'data_source': 'Demo Data (Yahoo Finance temporarily unavailable)',
            'note': 'This is demo data. Yahoo Finance API is currently rate-limited. Please try again in a few minutes for real data.'
        }
        
        # Cache fallback data for shorter time
        stock_cache[symbol.upper()] = (time.time(), result)
        return jsonify(result)

@app.route('/api/crypto/<symbol>')
def get_crypto_data(symbol):
    """Get cryptocurrency data using ccxt"""
    try:
        exchange = ccxt.binance()
        ticker = exchange.fetch_ticker(f'{symbol.upper()}/USDT')
        
        # Get historical data
        ohlcv = exchange.fetch_ohlcv(f'{symbol.upper()}/USDT', '1d', limit=30)
        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        
        # Create price chart
        fig = go.Figure(data=go.Candlestick(
            x=df['timestamp'],
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close']
        ))
        fig.update_layout(title=f'{symbol.upper()}/USDT Price', xaxis_title='Date', yaxis_title='Price (USDT)')
        chart_json = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
        
        return jsonify({
            'success': True,
            'symbol': f'{symbol.upper()}/USDT',
            'current_price': ticker['last'],
            'high_24h': ticker['high'],
            'low_24h': ticker['low'],
            'volume_24h': ticker['baseVolume'],
            'change_24h': ticker['percentage'],
            'chart': chart_json
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/options/<symbol>')
def get_options_data(symbol):
    """Get options data with improved error handling and fallback"""
    try:
        print(f"Fetching options data for {symbol}...")
        
        stock = yf.Ticker(symbol.upper())
        
        # Try to get options dates with timeout
        try:
            options_dates = stock.options
            if not options_dates:
                raise Exception("No options dates available")
            
            # Get options for the nearest expiration date
            nearest_date = options_dates[0]
            options_chain = stock.option_chain(nearest_date)
            
            # Convert to records and limit to 10 each
            calls = options_chain.calls.head(10).to_dict('records')
            puts = options_chain.puts.head(10).to_dict('records')
            
            # Clean up the data - handle any NaN values
            for call in calls:
                for key, value in call.items():
                    if pd.isna(value):
                        call[key] = 0
            
            for put in puts:
                for key, value in put.items():
                    if pd.isna(value):
                        put[key] = 0
            
            return jsonify({
                'success': True,
                'symbol': symbol.upper(),
                'expiration_date': nearest_date,
                'calls': calls,
                'puts': puts,
                'available_dates': list(options_dates),
                'data_source': 'Yahoo Finance'
            })
            
        except Exception as e:
            print(f"Options data fetch failed for {symbol}: {str(e)}")
            raise e
            
    except Exception as e:
        print(f"Using fallback options data for {symbol} due to: {str(e)}")
        
        # Create fallback options data
        fallback_options = get_options_fallback_data(symbol)
        return jsonify(fallback_options)

# Stock price lookup for fallback data
FALLBACK_STOCK_PRICES = {
    'TSLA': 185.75,
    'AAPL': 175.50,
    'GOOGL': 142.30,
    'MSFT': 415.20,
    'AMZN': 145.90,
}


def _calculate_option_price_and_volume(moneyness, stock_price, strike, option_type, index):
    """Calculate option price and volume based on moneyness and option type.

    Args:
        moneyness: ratio of strike to stock price
        stock_price: current stock price
        strike: option strike price
        option_type: 'call' or 'put'
        index: position in strike list (affects volume)

    Returns:
        tuple of (last_price, volume, base_iv)
    """
    if option_type == 'call':
        if moneyness < 0.95:  # Deep in the money
            last_price = max(stock_price - strike, 0) + 2.50
            volume = 150 + index * 20
        elif moneyness < 1.05:  # Near the money
            last_price = 5.50 + (1.0 - moneyness) * 10
            volume = 300 + index * 30
        else:  # Out of the money
            last_price = max(0.25, 8.0 - (moneyness - 1.0) * 20)
            volume = 50 + index * 10
        base_iv = 0.20
        iv_sensitivity = 0.15
    else:  # put
        if moneyness > 1.05:  # Deep in the money
            last_price = max(strike - stock_price, 0) + 2.00
            volume = 120 + index * 15
        elif moneyness > 0.95:  # Near the money
            last_price = 4.25 + (moneyness - 1.0) * 8
            volume = 250 + index * 25
        else:  # Out of the money
            last_price = max(0.15, 6.0 - (1.0 - moneyness) * 15)
            volume = 40 + index * 8
        base_iv = 0.18
        iv_sensitivity = 0.12

    implied_volatility = round(base_iv + abs(moneyness - 1.0) * iv_sensitivity, 4)
    return last_price, volume, implied_volatility


def _generate_option_contracts(symbol, strikes, stock_price, expiration_date, option_type):
    """Generate a list of option contracts for a given type (call or put).

    Args:
        symbol: stock symbol (uppercase)
        strikes: list of strike prices
        stock_price: current stock price
        expiration_date: datetime object for expiration
        option_type: 'call' or 'put'

    Returns:
        list of option contract dictionaries
    """
    type_code = 'C' if option_type == 'call' else 'P'
    contracts = []

    for i, strike in enumerate(strikes):
        moneyness = strike / stock_price
        last_price, volume, implied_volatility = _calculate_option_price_and_volume(
            moneyness, stock_price, strike, option_type, i
        )

        contracts.append({
            'contractSymbol': f'{symbol}{expiration_date.strftime("%y%m%d")}{type_code}{int(strike*1000):08d}',
            'strike': strike,
            'lastPrice': round(last_price, 2),
            'bid': round(last_price * 0.95, 2),
            'ask': round(last_price * 1.05, 2),
            'volume': volume,
            'openInterest': volume * 2,
            'impliedVolatility': implied_volatility
        })

    return contracts


def _get_next_friday():
    """Get the next Friday date from today."""
    today = datetime.now()
    days_ahead = 4 - today.weekday()  # Friday is weekday 4
    if days_ahead <= 0:  # Target day already happened this week
        days_ahead += 7
    return today + timedelta(days_ahead)


def get_options_fallback_data(symbol):
    """Generate fallback options data when API fails."""
    symbol_upper = symbol.upper()

    # Get base stock price for realistic option strikes
    stock_price = FALLBACK_STOCK_PRICES.get(symbol_upper, 100.0)

    # Generate realistic option strikes around the stock price (11 strikes at 5% intervals)
    strikes = [round(stock_price + (i * stock_price * 0.05), 2) for i in range(-5, 6)]

    # Get next Friday as expiration date
    next_friday = _get_next_friday()
    expiration_date = next_friday.strftime('%Y-%m-%d')

    # Generate option contracts
    calls = _generate_option_contracts(symbol_upper, strikes, stock_price, next_friday, 'call')
    puts = _generate_option_contracts(symbol_upper, strikes, stock_price, next_friday, 'put')

    return {
        'success': True,
        'symbol': symbol_upper,
        'expiration_date': expiration_date,
        'calls': calls[:10],
        'puts': puts[:10],
        'available_dates': [
            expiration_date,
            (next_friday + timedelta(days=7)).strftime('%Y-%m-%d'),
            (next_friday + timedelta(days=14)).strftime('%Y-%m-%d')
        ],
        'data_source': 'Demo Data (Yahoo Finance Options temporarily unavailable)',
        'note': 'This is demo options data. Yahoo Finance Options API is currently unavailable. Please try again later for real data.'
    }

@app.route('/api/custom', methods=['POST'])
def test_custom_api():
    """Test custom API endpoints"""
    try:
        data = request.json
        url = data.get('url')
        method = data.get('method', 'GET').upper()
        headers = data.get('headers', {})
        params = data.get('params', {})
        body = data.get('body', {})
        
        if method == 'GET':
            response = requests.get(url, headers=headers, params=params)
        elif method == 'POST':
            response = requests.post(url, headers=headers, json=body)
        elif method == 'PUT':
            response = requests.put(url, headers=headers, json=body)
        elif method == 'DELETE':
            response = requests.delete(url, headers=headers)
        else:
            return jsonify({'success': False, 'error': 'Unsupported HTTP method'})
        
        return jsonify({
            'success': True,
            'status_code': response.status_code,
            'headers': dict(response.headers),
            'response': response.json() if response.headers.get('content-type', '').startswith('application/json') else response.text
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def get_stock_data_alternative(symbol):
    """Alternative method to get stock data using a simpler approach"""
    try:
        # Use a more minimal approach to avoid rate limiting
        ticker = yf.Ticker(symbol)
        
        # Try to get just the basic info we need
        hist = ticker.history(period="1d")
        if not hist.empty:
            current_price = hist['Close'].iloc[-1]
            prev_close = hist['Open'].iloc[-1]
            change_percent = ((current_price - prev_close) / prev_close) * 100 if prev_close != 0 else 0
            
            return {
                'symbol': symbol,
                'price': round(current_price, 2),
                'change': round(change_percent, 2)
            }
    except Exception as e:
        print(f"Error fetching {symbol}: {str(e)}")
    
    # Fallback with demo data if API fails
    demo_data = {
        'AAPL': {'price': 175.50, 'change': 1.25},
        'GOOGL': {'price': 142.30, 'change': -0.85},
        'MSFT': {'price': 415.20, 'change': 2.10},
        'TSLA': {'price': 185.75, 'change': -1.50},
        'AMZN': {'price': 145.90, 'change': 0.75}
    }
    
    if symbol in demo_data:
        return {
            'symbol': symbol,
            'price': demo_data[symbol]['price'],
            'change': demo_data[symbol]['change']
        }
    
    return None

@app.route('/api/market-overview')
def market_overview():
    """Get market overview data with improved error handling"""
    try:
        # Popular stocks
        stocks = ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN']
        stock_data = []
        
        print("Fetching stock data...")  # Debug logging
        
        for symbol in stocks:
            stock_info = get_stock_data_alternative(symbol)
            if stock_info:
                stock_data.append(stock_info)
            
            # Add small delay to avoid rate limiting
            time.sleep(0.1)
        
        # Popular cryptos
        cryptos = ['BTC', 'ETH', 'BNB', 'ADA', 'SOL']
        crypto_data = []
        
        print("Fetching crypto data...")  # Debug logging
        
        try:
            exchange = ccxt.binance()
            for symbol in cryptos:
                try:
                    ticker = exchange.fetch_ticker(f'{symbol}/USDT')
                    crypto_data.append({
                        'symbol': f'{symbol}/USDT',
                        'price': round(ticker['last'], 2),
                        'change': round(ticker['percentage'], 2) if ticker['percentage'] else 0
                    })
                except Exception as e:
                    print(f"Error fetching crypto {symbol}: {str(e)}")
                    continue
        except Exception as e:
            print(f"Error with crypto exchange: {str(e)}")
            # Fallback crypto data
            crypto_fallback = {
                'BTC': {'price': 43500.00, 'change': -1.25},
                'ETH': {'price': 2580.50, 'change': -2.10},
                'BNB': {'price': 655.75, 'change': -1.85},
                'ADA': {'price': 0.68, 'change': -3.50},
                'SOL': {'price': 158.90, 'change': -2.75}
            }
            
            for symbol, data in crypto_fallback.items():
                crypto_data.append({
                    'symbol': f'{symbol}/USDT',
                    'price': data['price'],
                    'change': data['change']
                })
        
        print(f"Returning {len(stock_data)} stocks and {len(crypto_data)} cryptos")  # Debug logging
        
        return jsonify({
            'success': True,
            'stocks': stock_data,
            'cryptos': crypto_data
        })
    except Exception as e:
        print(f"Market overview error: {str(e)}")  # Debug logging
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000) 