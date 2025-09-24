# core/rag_pipeline.py

import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import UnstructuredHTMLLoader
from langchain.agents import tool
from dotenv import load_dotenv

# Import the core logic function directly, not the tool wrapper
from agents.data_tools import _fetch_filing_content_logic

load_dotenv()

def download_and_process_filing(ticker: str, filing_type: str = "10-K") -> object:
    """
    Downloads the latest filing using the FMP tool, processes it,
    and stores it in a FAISS vector store.
    This function can be called for any company ticker dynamically.
    """
    filings_dir = "./filings"
    os.makedirs(filings_dir, exist_ok=True)
    
    try:
        # Call the core function directly with keyword arguments
        filing_html = _fetch_filing_content_logic(ticker=ticker, filing_type=filing_type)
        
        if isinstance(filing_html, str) and ("error" in filing_html.lower() or "not found" in filing_html.lower()):
            print(f"FMP Tool returned an error for {ticker}: {filing_html}")
            return None

        # Step 2: Save the downloaded HTML to a local file
        file_name = f"{ticker}_{filing_type}.html"
        file_path = os.path.join(filings_dir, file_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(filing_html)
        print(f"Downloaded and saved {file_path}")

        # Step 3: Load and process the filing
        loader = UnstructuredHTMLLoader(file_path)
        docs = loader.load()
        
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunked_docs = text_splitter.split_documents(docs)
        
        embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
        db = FAISS.from_documents(chunked_docs, embeddings)
        
        return db.as_retriever(search_kwargs={"k": 3})

    except Exception as e:
        print(f"Error during filing download/processing for {ticker}: {e}")
        return None

# Fixed SEC filing analysis tool - separate tools for different companies
@tool
def analyze_sec_filing_risks(ticker: str) -> str:
    """
    Analyzes SEC 10-K filings for risk factors for any company ticker (e.g., NVDA, AAPL, TSLA).
    Specifically searches for risk factors and business challenges.
    """
    try:
        retriever = download_and_process_filing(ticker, "10-K")
        if retriever is None:
            return f"Could not retrieve 10-K filing for {ticker}. This may be due to API rate limits or the filing not being available."
        
        # Search for risk-related information
        risk_queries = ["risk factors", "risks", "uncertainties", "challenges"]
        all_relevant_docs = []
        
        for query in risk_queries:
            docs = retriever.get_relevant_documents(query)
            all_relevant_docs.extend(docs[:2])  # Get top 2 for each query
        
        if not all_relevant_docs:
            return f"No risk information found in {ticker}'s 10-K filing."
        
        # Remove duplicates and combine content
        seen_content = set()
        unique_content = []
        
        for doc in all_relevant_docs:
            content_snippet = doc.page_content[:300]  # First 300 chars for dedup
            if content_snippet not in seen_content:
                seen_content.add(content_snippet)
                unique_content.append(doc.page_content[:800])  # Longer content for output
        
        combined_content = "\n\n---\n\n".join(unique_content[:3])  # Top 3 unique sections
        
        return f"Risk Analysis for {ticker} from 10-K filing:\n\n{combined_content}"
        
    except Exception as e:
        return f"Error analyzing SEC filing for {ticker}: {e}"

@tool  
def analyze_sec_filing_business(ticker: str) -> str:
    """
    Analyzes SEC 10-K filings for business description and operations for any company ticker.
    Provides insights into what the company does and how it operates.
    """
    try:
        retriever = download_and_process_filing(ticker, "10-K")
        if retriever is None:
            return f"Could not retrieve 10-K filing for {ticker}. This may be due to API rate limits."
        
        # Search for business-related information
        business_queries = ["business overview", "operations", "products", "services", "revenue"]
        all_relevant_docs = []
        
        for query in business_queries:
            docs = retriever.get_relevant_documents(query)
            all_relevant_docs.extend(docs[:2])
        
        if not all_relevant_docs:
            return f"No business information found in {ticker}'s 10-K filing."
        
        # Process and combine content
        seen_content = set()
        unique_content = []
        
        for doc in all_relevant_docs:
            content_snippet = doc.page_content[:300]
            if content_snippet not in seen_content:
                seen_content.add(content_snippet)
                unique_content.append(doc.page_content[:800])
        
        combined_content = "\n\n---\n\n".join(unique_content[:3])
        
        return f"Business Analysis for {ticker} from 10-K filing:\n\n{combined_content}"
        
    except Exception as e:
        return f"Error analyzing SEC filing for {ticker}: {e}"

@tool
def analyze_sec_filing_financials(ticker: str) -> str:
    """
    Analyzes SEC 10-K filings for financial performance and metrics for any company ticker.
    Looks for revenue, expenses, profitability discussions.
    """
    try:
        retriever = download_and_process_filing(ticker, "10-K")
        if retriever is None:
            return f"Could not retrieve 10-K filing for {ticker}. This may be due to API rate limits."
        
        # Search for financial information
        financial_queries = ["revenue", "net income", "financial performance", "results of operations"]
        all_relevant_docs = []
        
        for query in financial_queries:
            docs = retriever.get_relevant_documents(query)
            all_relevant_docs.extend(docs[:2])
        
        if not all_relevant_docs:
            return f"No financial information found in {ticker}'s 10-K filing."
        
        # Process content
        seen_content = set()
        unique_content = []
        
        for doc in all_relevant_docs:
            content_snippet = doc.page_content[:300]
            if content_snippet not in seen_content:
                seen_content.add(content_snippet)
                unique_content.append(doc.page_content[:800])
        
        combined_content = "\n\n---\n\n".join(unique_content[:3])
        
        return f"Financial Analysis for {ticker} from 10-K filing:\n\n{combined_content}"
        
    except Exception as e:
        return f"Error analyzing SEC filing financials for {ticker}: {e}"