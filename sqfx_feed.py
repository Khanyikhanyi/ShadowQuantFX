# filename: sqfx_feed.py
from flask import Flask, jsonify
import yfinance as yf
import threading, time, os

app = Flask(__name__)

# Your categories
categories = {
    "Stocks": ["AAPL", "MSFT", "GOOG", "TSLA"],
    "Indices": ["^GSPC", "^DJI", "^IXIC", "^J203.JO"],  # S&P 500, Dow, NASDAQ, SA index
    "Forex": ["EURUSD=X", "GBPUSD=X", "USDJPY=X"]
}

# In-memory store
latest_data = {}

def clear_console():
    """Clear console for updated table display."""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_table():
    """Prints a nicely formatted live table."""
    clear_console()
    print("=" * 55)
    print("📊  ShadowQuant Local Data Feed — Live Market Snapshot")
    print("=" * 55)
    for category, symbols in categories.items():
        print(f"\n▶ {category}")
        print("-" * 55)
        print(f"{'Symbol':<15}{'Last Price':>15}")
        print("-" * 55)
        for symbol in symbols:
            price = latest_data.get(symbol, '...')
            print(f"{symbol:<15}{price:>15}")
    print("\n⏱️  Last updated:", time.strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 55)

def fetch_prices_loop():
    """Background data fetch loop."""
    while True:
        for category, symbols in categories.items():
            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    data = ticker.history(period="1d", interval="1m")
                    if not data.empty:
                        latest_data[symbol] = round(data['Close'].iloc[-1], 5)
                except Exception as e:
                    latest_data[symbol] = f"Error: {str(e)[:20]}"
        print_table()
        time.sleep(60)  # refresh every 1 minute

# Run the fetch loop in background
threading.Thread(target=fetch_prices_loop, daemon=True).start()

@app.route('/prices', methods=['GET'])
def get_prices():
    return jsonify(latest_data)

if __name__ == '__main__':
    print("🚀 Starting ShadowQuant Local Data Server on http://localhost:5000/prices")
    app.run(host='0.0.0.0', port=5000)
