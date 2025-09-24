# test_apis.py

import os
import yfinance as yf
import requests
from newsapi import NewsApiClient
from dotenv import load_dotenv

load_dotenv()

def test_apis():
    print("Testing API connections...\n")
    
    # Test 1: Google API (Gemini)
    print("1. Testing Google API (Gemini)...")
    google_api_key = os.getenv("GOOGLE_API_KEY")
    if google_api_key:
        print("✓ Google API key found")
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
            response = llm.invoke("Hello")
            print("✓ Google API working")
        except Exception as e:
            print(f"✗ Google API error: {e}")
    else:
        print("✗ Google API key not found")
    
    # Test 2: Yahoo Finance (yfinance)
    print("\n2. Testing Yahoo Finance...")
    try:
        stock = yf.Ticker("NVDA")
        hist = stock.history(period="5d")
        if not hist.empty:
            print("✓ Yahoo Finance working")
        else:
            print("✗ Yahoo Finance returned empty data")
    except Exception as e:
        print(f"✗ Yahoo Finance error: {e}")
    
    # Test 3: News API
    print("\n3. Testing News API...")
    news_api_key = os.getenv("NEWS_API_KEY")
    if news_api_key:
        print("✓ News API key found")
        try:
            newsapi = NewsApiClient(api_key=news_api_key)
            top_headlines = newsapi.get_everything(q="NVIDIA", page_size=1)
            if top_headlines['articles']:
                print("✓ News API working")
            else:
                print("✗ News API returned no articles")
        except Exception as e:
            print(f"✗ News API error: {e}")
    else:
        print("✗ News API key not found")
    
    # Test 4: FMP API
    print("\n4. Testing Financial Modeling Prep API...")
    fmp_api_key = os.getenv("FMP_API_KEY")
    if fmp_api_key:
        print("✓ FMP API key found")
        try:
            url = f"https://financialmodelingprep.com/api/v3/sec_filings/NVDA?type=10-K&page=0&apikey={fmp_api_key}"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                print("✓ FMP API working")
            elif response.status_code == 403:
                print("✗ FMP API: Access forbidden - check your API key validity and rate limits")
            elif response.status_code == 401:
                print("✗ FMP API: Unauthorized - invalid API key")
            else:
                print(f"✗ FMP API error: Status {response.status_code}")
        except Exception as e:
            print(f"✗ FMP API error: {e}")
    else:
        print("✗ FMP API key not found")
    
    print("\nAPI testing complete!")

if __name__ == "__main__":
    test_apis()