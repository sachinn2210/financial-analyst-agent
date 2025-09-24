import streamlit as st
import os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json

# Import your existing agent
from core.agent_creator import create_financial_agent
from agents.data_tools import _fetch_stock_data_logic, _fetch_news_logic

# Page configuration
st.set_page_config(
    page_title="Financial Analyst Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .news-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #e6e6e6;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stButton > button {
        background-color: #1f77b4;
        color: white;
        border-radius: 10px;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

def initialize_agent():
    """Initialize the financial agent"""
    if st.session_state.agent is None:
        with st.spinner("Initializing Financial Analyst Agent..."):
            try:
                st.session_state.agent = create_financial_agent()
                st.success("✅ Agent initialized successfully!")
                return True
            except Exception as e:
                st.error(f"❌ Failed to initialize agent: {str(e)}")
                return False
    return True

def get_stock_data_ui(ticker):
    """Get stock data with nice formatting"""
    try:
        data = _fetch_stock_data_logic(ticker)
        if "error" not in data:
            return data
        else:
            st.error(f"Error fetching data for {ticker}: {data}")
            return None
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return None

def create_stock_chart(ticker, data):
    """Create interactive stock chart using Plotly"""
    try:
        if 'price_history_df' in data:
            df = pd.read_json(data['price_history_df'])
            df.index = pd.to_datetime(df.index)
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df.index,
                y=df['Close'],
                mode='lines',
                name='Close Price',
                line=dict(color='#1f77b4', width=2)
            ))
            
            fig.update_layout(
                title=f'{ticker.upper()} Stock Price (Last Year)',
                xaxis_title='Date',
                yaxis_title='Price (USD)',
                template='plotly_white',
                hovermode='x unified'
            )
            
            return fig
        return None
    except Exception as e:
        st.error(f"Error creating chart: {str(e)}")
        return None

def display_news(company_name):
    """Display news in a clean format"""
    try:
        articles = _fetch_news_logic(company_name)
        
        if isinstance(articles, list) and articles and "error" not in articles[0]:
            st.subheader(f"📰 Recent News for {company_name}")
            
            for i, article in enumerate(articles[:5], 1):
                with st.container():
                    st.markdown(f"""
                    <div class="news-card">
                        <h4 style="color: #1f77b4; margin-bottom: 0.5rem;">{i}. {article['title']}</h4>
                        <p style="color: #666; font-size: 0.9rem; margin-bottom: 0.5rem;">
                            📅 {article.get('published_at', 'N/A')}
                        </p>
                        <p style="margin-bottom: 0.5rem;">{article['content_snippet']}</p>
                        <a href="{article['url']}" target="_blank" style="color: #1f77b4; text-decoration: none;">
                            🔗 Read more
                        </a>
                    </div>
                    """, unsafe_allow_html=True)
            return True
        else:
            st.warning(f"No news found for {company_name}")
            return False
    except Exception as e:
        st.error(f"Error fetching news: {str(e)}")
        return False

# Main App
def main():
    # Header
    st.markdown('<h1 class="main-header">📊 Financial Analyst Agent</h1>', unsafe_allow_html=True)
    st.markdown("### Analyze any publicly traded company with AI-powered insights")
    
    # Sidebar
    st.sidebar.title("🔧 Controls")
    
    # Company input
    company_input = st.sidebar.text_input(
        "Enter Company Ticker", 
        placeholder="e.g., AAPL, NVDA, TSLA",
        help="Enter the stock ticker symbol"
    ).upper()
    
    # Analysis options
    st.sidebar.subheader("📋 Quick Analysis")
    show_stock_data = st.sidebar.checkbox("Stock Data", value=True)
    show_chart = st.sidebar.checkbox("Price Chart", value=True)
    show_news = st.sidebar.checkbox("Recent News", value=True)
    
    # Initialize agent
    if not initialize_agent():
        st.stop()
    
    # Main content area
    if company_input:
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📈 Quick Analysis", "🤖 AI Chat", "📊 Advanced"])
        
        with tab1:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                if show_stock_data:
                    st.subheader(f"💰 Stock Data - {company_input}")
                    stock_data = get_stock_data_ui(company_input)
                    
                    if stock_data:
                        # Display metrics in cards
                        metrics_col1, metrics_col2 = st.columns(2)
                        
                        with metrics_col1:
                            st.metric(
                                "Current Price", 
                                f"${stock_data.get('current_price', 'N/A')}"
                            )
                            st.metric(
                                "P/E Ratio", 
                                stock_data.get('pe_ratio', 'N/A')
                            )
                            st.metric(
                                "52W High", 
                                f"${stock_data.get('52_week_high', 'N/A')}"
                            )
                        
                        with metrics_col2:
                            market_cap = stock_data.get('market_cap')
                            if market_cap:
                                market_cap_formatted = f"${market_cap/1e9:.2f}B" if market_cap > 1e9 else f"${market_cap/1e6:.2f}M"
                            else:
                                market_cap_formatted = "N/A"
                                
                            st.metric("Market Cap", market_cap_formatted)
                            st.metric("EPS", f"${stock_data.get('eps', 'N/A')}")
                            st.metric("52W Low", f"${stock_data.get('52_week_low', 'N/A')}")
                
                if show_chart and stock_data:
                    st.subheader(f"📈 Price Chart - {company_input}")
                    chart = create_stock_chart(company_input, stock_data)
                    if chart:
                        st.plotly_chart(chart, use_container_width=True)
            
            with col2:
                if show_news:
                    # Try both ticker and company name for news
                    company_names = {
                        'AAPL': 'Apple',
                        'NVDA': 'NVIDIA', 
                        'TSLA': 'Tesla',
                        'MSFT': 'Microsoft',
                        'GOOGL': 'Google',
                        'AMZN': 'Amazon'
                    }
                    
                    company_name = company_names.get(company_input, company_input)
                    display_news(company_name)
        
        with tab2:
            st.subheader("🤖 AI Financial Analyst Chat")
            st.markdown("Ask any question about the company or financial markets!")
            
            # Chat input
            user_question = st.text_input(
                "Your Question:",
                placeholder=f"e.g., What are the main risks for {company_input}?",
                key="chat_input"
            )
            
            if st.button("Ask AI Analyst", key="ask_button"):
                if user_question and st.session_state.agent:
                    with st.spinner("🤔 AI Analyst is thinking..."):
                        try:
                            # Add company context to question if not present
                            if company_input.lower() not in user_question.lower():
                                enhanced_question = f"{user_question} for {company_input}"
                            else:
                                enhanced_question = user_question
                            
                            response = st.session_state.agent.invoke({"input": enhanced_question})
                            
                            # Display response
                            st.markdown("### 🤖 AI Analyst Response:")
                            st.markdown(response['output'])
                            
                            # Add to chat history
                            st.session_state.chat_history.append({
                                "question": user_question,
                                "answer": response['output'],
                                "timestamp": datetime.now()
                            })
                            
                        except Exception as e:
                            if "429" in str(e):
                                st.error("⚠️ API quota exceeded. Please try again later or upgrade your API plan.")
                            else:
                                st.error(f"Error: {str(e)}")
            
            # Display chat history
            if st.session_state.chat_history:
                st.markdown("### 💬 Chat History")
                for chat in reversed(st.session_state.chat_history[-3:]):  # Show last 3
                    with st.expander(f"Q: {chat['question'][:50]}..." if len(chat['question']) > 50 else f"Q: {chat['question']}"):
                        st.markdown(f"**Question:** {chat['question']}")
                        st.markdown(f"**Answer:** {chat['answer']}")
                        st.markdown(f"**Time:** {chat['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
        
        with tab3:
            st.subheader("📊 Advanced Analysis")
            st.markdown("Coming soon: Comparative analysis, portfolio insights, and more!")
            
            # Placeholder for advanced features
            st.info("🚀 Advanced features like company comparisons, risk analysis, and portfolio optimization will be added here.")
    
    else:
        # Welcome screen
        st.markdown("""
        ### 👋 Welcome to the Financial Analyst Agent!
        
        **Features:**
        - 📈 Real-time stock data and charts
        - 📰 Latest financial news
        - 🤖 AI-powered analysis and insights
        - 💡 Company risk assessment
        - 📊 Interactive visualizations
        
        **Get started:**
        1. Enter a stock ticker in the sidebar (e.g., AAPL, NVDA, TSLA)
        2. Choose what information you want to see
        3. Ask questions in the AI Chat tab
        
        **Example tickers:** AAPL, NVDA, TSLA, MSFT, GOOGL, AMZN
        """)

if __name__ == "__main__":
    main()