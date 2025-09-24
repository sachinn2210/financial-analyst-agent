# agents/data_tools.py

import os
import yfinance as yf
import requests
from bs4 import BeautifulSoup
from newsapi import NewsApiClient
from langchain.agents import tool
from dotenv import load_dotenv

load_dotenv()

# --- Core Logic Functions (NOT decorated with @tool) ---
# These can be called directly from other parts of your code.

def _fetch_stock_data_logic(ticker: str) -> dict:
    """Core logic for fetching stock data"""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        info = stock.info
        
        # Get current price with fallback
        current_price = info.get("currentPrice") or info.get("regularMarketPrice")
        if current_price is None and not hist.empty:
            current_price = hist['Close'].iloc[-1]
        
        market_data = {
            "current_price": current_price,
            "market_cap": info.get("marketCap"),
            "pe_ratio": info.get("trailingPE"),
            "eps": info.get("trailingEps"),
            "52_week_high": info.get("fiftyTwoWeekHigh"),
            "52_week_low": info.get("fiftyTwoWeekLow"),
            "price_history_df": hist.to_json()
        }
        return market_data
    except Exception as e:
        return {"error": f"An error occurred while fetching stock data: {e}"}

def _fetch_news_logic(company_name: str) -> list:
    """Core logic for fetching news"""
    try:
        api_key = os.getenv("NEWS_API_KEY")
        if not api_key:
            return [{"error": "NEWS_API_KEY not found in environment variables"}]
            
        newsapi = NewsApiClient(api_key=api_key)
        top_headlines = newsapi.get_everything(
            q=company_name,
            language='en',
            sort_by='publishedAt',
            page_size=10
        )
        articles_summary = []
        for article in top_headlines['articles']:
            try:
                response = requests.get(article['url'], timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                first_paragraph = soup.find('p')
                content_snippet = first_paragraph.get_text() if first_paragraph else "No content preview available."
                articles_summary.append({
                    "title": article['title'],
                    "url": article['url'],
                    "published_at": article['publishedAt'],
                    "content_snippet": content_snippet[:250] + "..." if len(content_snippet) > 250 else content_snippet
                })
            except Exception as e:
                print(f"Skipping article {article['url']} due to error: {e}")
                continue
        return articles_summary
    except Exception as e:
        return [{"error": f"An error occurred while fetching news: {e}"}]

def _fetch_filing_content_logic(ticker: str, filing_type: str = "10-K") -> str:
    """Core logic for fetching SEC filing content"""
    api_key = os.getenv("FMP_API_KEY")
    if not api_key:
        return "Error: FMP_API_KEY not found in environment variables"
        
    url = f"https://financialmodelingprep.com/api/v3/sec_filings/{ticker}?type={filing_type}&page=0&apikey={api_key}"
    try:
        response = requests.get(url, timeout=30)
        
        if response.status_code == 403:
            return f"Error: Access forbidden (403) - Please check if your FMP API key is valid and has sufficient permissions. You may have exceeded your rate limit or the key may be expired."
        elif response.status_code == 401:
            return f"Error: Unauthorized (401) - Invalid FMP API key."
        elif response.status_code == 429:
            return f"Error: Rate limit exceeded (429) - Too many requests to FMP API."
        
        response.raise_for_status()
        filings = response.json()
        
        if not filings:
            return f"No {filing_type} filings found for {ticker}."
            
        latest_filing_url = filings[0]['finalLink']
        content_response = requests.get(latest_filing_url, timeout=30)
        content_response.raise_for_status()
        return content_response.text
        
    except requests.exceptions.HTTPError as err:
        return f"HTTP error occurred: {err}"
    except Exception as e:
        return f"An error occurred: {e}"

# --- LangChain Tools (decorated with @tool) ---
# These are what the agent will actually call.

@tool
def get_stock_data(ticker: str) -> str:
    """Fetches comprehensive stock market data for any company ticker symbol (e.g., AAPL, NVDA, TSLA)."""
    result = _fetch_stock_data_logic(ticker)
    
    if "error" in result:
        return f"Error fetching stock data for {ticker}: {result['error']}"
    
    # Format the output as a readable string
    output = f"Stock Data for {ticker.upper()}:\n"
    output += f"Current Price: ${result.get('current_price', 'N/A')}\n"
    output += f"Market Cap: ${result.get('market_cap', 'N/A'):,}\n" if result.get('market_cap') else f"Market Cap: N/A\n"
    output += f"P/E Ratio: {result.get('pe_ratio', 'N/A')}\n"
    output += f"EPS: ${result.get('eps', 'N/A')}\n"
    output += f"52 Week High: ${result.get('52_week_high', 'N/A')}\n"
    output += f"52 Week Low: ${result.get('52_week_low', 'N/A')}\n"
    
    return output

@tool 
def get_price_history_json(ticker: str) -> str:
    """Fetches price history data in JSON format for creating charts. Use this before create_price_chart."""
    result = _fetch_stock_data_logic(ticker)
    if "error" in result:
        return f"Error: {result['error']}"
    return result.get('price_history_df', 'No price history available')

@tool
def get_financial_news(company_name: str) -> str:
    """Fetches recent financial news articles for any company. Use company name, not ticker (e.g., 'NVIDIA' not 'NVDA')."""
    articles = _fetch_news_logic(company_name)
    
    if isinstance(articles, list) and len(articles) == 1 and "error" in articles[0]:
        return f"Error fetching news for {company_name}: {articles[0]['error']}"
    
    if not articles:
        return f"No news articles found for {company_name}."
    
    output = f"Recent Financial News for {company_name}:\n\n"
    for i, article in enumerate(articles[:5], 1):  # Limit to 5 articles
        if "error" not in article:
            output += f"{i}. {article['title']}\n"
            output += f"   Published: {article.get('published_at', 'N/A')}\n"
            output += f"   Summary: {article['content_snippet']}\n"
            output += f"   URL: {article['url']}\n\n"
    
    return output

@tool
def get_sec_filing_content(ticker: str, filing_type: str = "10-K") -> str:
    """Fetches SEC filing content for any company ticker. Note: May fail due to API rate limits."""
    result = _fetch_filing_content_logic(ticker, filing_type)
    if "Error:" in result:
        return f"{result}\n\nNote: SEC filing content is unavailable due to API issues, but other financial data tools are still working."
    return f"SEC {filing_type} filing content retrieved for {ticker.upper()}. Content length: {len(result)} characters."