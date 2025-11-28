"""
Stock Price Tool using Alpha Vantage API
"""
import os
import requests
from typing import Optional, Dict, Any
from dotenv import load_dotenv
from langchain_core.tools import tool

# Load environment variables
load_dotenv()


class StockPriceTool:
    """Tool to fetch stock prices using Alpha Vantage API"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the stock price tool.
        
        Args:
            api_key: Alpha Vantage API key. If not provided, will use ALPHA_VANTAGE_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        if not self.api_key:
            raise ValueError("ALPHA_VANTAGE_API_KEY not found in environment variables")
        
        self.base_url = "https://www.alphavantage.co/query"
    
    def get_quote(self, symbol: str) -> Dict[str, Any]:
        """
        Get the current quote for a stock symbol.
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            
        Returns:
            Dictionary containing stock quote information
            
        Raises:
            requests.RequestException: If the API request fails
            ValueError: If the response is invalid
        """
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": symbol.upper(),
            "apikey": self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        # Check for API errors
        if "Error Message" in data:
            raise ValueError(f"Invalid symbol: {symbol}")
        
        if "Note" in data:
            raise ValueError("API rate limit exceeded. Please try again later.")
        
        if "Global Quote" not in data:
            raise ValueError(f"Unexpected API response: {data}")
        
        quote = data["Global Quote"]
        
        if not quote:
            raise ValueError(f"No data available for symbol: {symbol}")
        
        # Parse and return relevant information
        return {
            "symbol": quote.get("01. symbol", ""),
            "price": float(quote.get("05. price", 0)),
            "volume": int(quote.get("06. volume", 0)),
            "latest_trading_day": quote.get("07. latest trading day", ""),
            "previous_close": float(quote.get("08. previous close", 0)),
            "change": float(quote.get("09. change", 0)),
            "change_percent": quote.get("10. change percent", "").rstrip("%"),
        }
    
    def get_price(self, symbol: str) -> float:
        """
        Get just the current price for a stock symbol.
        
        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            
        Returns:
            Current stock price as a float
        """
        quote = self.get_quote(symbol)
        return quote["price"]
    
    def get_intraday(self, symbol: str, interval: str = "5min") -> Dict[str, Any]:
        """
        Get intraday time series data for a stock.
        
        Args:
            symbol: Stock ticker symbol
            interval: Time interval between data points (1min, 5min, 15min, 30min, 60min)
            
        Returns:
            Dictionary containing intraday time series data
        """
        params = {
            "function": "TIME_SERIES_INTRADAY",
            "symbol": symbol.upper(),
            "interval": interval,
            "apikey": self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if "Error Message" in data:
            raise ValueError(f"Invalid symbol: {symbol}")
        
        if "Note" in data:
            raise ValueError("API rate limit exceeded. Please try again later.")
        
        return data
    
    def get_crypto_price(self, symbol: str, market: str = "USD") -> Dict[str, Any]:
        """
        Get cryptocurrency price.
        
        Args:
            symbol: Cryptocurrency symbol (e.g., 'BTC', 'ETH')
            market: Market currency (default: 'USD')
            
        Returns:
            Dictionary containing crypto price information
        """
        params = {
            "function": "CURRENCY_EXCHANGE_RATE",
            "from_currency": symbol.upper(),
            "to_currency": market.upper(),
            "apikey": self.api_key
        }
        
        response = requests.get(self.base_url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if "Error Message" in data:
            raise ValueError(f"Invalid cryptocurrency symbol: {symbol}")
        
        if "Note" in data:
            raise ValueError("API rate limit exceeded. Please try again later.")
        
        if "Realtime Currency Exchange Rate" not in data:
            raise ValueError(f"Unexpected API response: {data}")
        
        rate_data = data["Realtime Currency Exchange Rate"]
        
        return {
            "from_currency": rate_data.get("1. From_Currency Code", ""),
            "from_name": rate_data.get("2. From_Currency Name", ""),
            "to_currency": rate_data.get("3. To_Currency Code", ""),
            "to_name": rate_data.get("4. To_Currency Name", ""),
            "exchange_rate": float(rate_data.get("5. Exchange Rate", 0)),
            "last_refreshed": rate_data.get("6. Last Refreshed", ""),
            "timezone": rate_data.get("7. Time Zone", ""),
        }


@tool
def get_stock_price(symbol: str) -> str:
    """
    Get the current stock price for a given ticker symbol.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
        
    Returns:
        Current stock price as a formatted string
    """
    try:
        stock_tool = StockPriceTool()
        price = stock_tool.get_price(symbol)
        return f"${price:.2f}"
    except Exception as e:
        return f"Error fetching stock price: {str(e)}"


@tool
def get_stock_quote(symbol: str) -> str:
    """
    Get detailed stock quote information including price, change, and volume.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
        
    Returns:
        Formatted string with stock quote information
    """
    try:
        stock_tool = StockPriceTool()
        quote = stock_tool.get_quote(symbol)
        return f"{quote['symbol']}: ${quote['price']:.2f} (Change: {quote['change']:+.2f}, {quote['change_percent']}%)"
    except Exception as e:
        return f"Error fetching stock quote: {str(e)}"


@tool
def get_bitcoin_price() -> str:
    """
    Get the current price of Bitcoin in USD.
    
    Returns:
        Current Bitcoin price as a formatted string
    """
    try:
        stock_tool = StockPriceTool()
        crypto_data = stock_tool.get_crypto_price("BTC", "USD")
        price = crypto_data["exchange_rate"]
        return f"Bitcoin (BTC): ${price:,.2f} USD"
    except Exception as e:
        return f"Error fetching Bitcoin price: {str(e)}"


@tool
def get_crypto_price(symbol: str, market: str = "USD") -> str:
    """
    Get the current price of a cryptocurrency.
    
    Args:
        symbol: Cryptocurrency symbol (e.g., 'BTC', 'ETH', 'DOGE')
        market: Market currency (default: 'USD')
        
    Returns:
        Current cryptocurrency price as a formatted string
    """
    try:
        stock_tool = StockPriceTool()
        crypto_data = stock_tool.get_crypto_price(symbol, market)
        price = crypto_data["exchange_rate"]
        from_name = crypto_data["from_name"]
        return f"{from_name} ({symbol.upper()}): ${price:,.2f} {market.upper()}"
    except Exception as e:
        return f"Error fetching {symbol} price: {str(e)}"


if __name__ == "__main__":
    # Example usage
    tool = StockPriceTool()
    
    # Test with a few popular stocks
    symbols = ["AAPL", "GOOGL", "MSFT"]
    
    for symbol in symbols:
        try:
            quote = tool.get_quote(symbol)
            print(f"\n{quote['symbol']}:")
            print(f"  Price: ${quote['price']:.2f}")
            print(f"  Change: {quote['change']:+.2f} ({quote['change_percent']}%)")
            print(f"  Volume: {quote['volume']:,}")
            print(f"  Latest Trading Day: {quote['latest_trading_day']}")
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
