# core/agent_creator.py

import os
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_react_agent

# Import all tools including the fixed SEC analysis tools
from agents.data_tools import get_stock_data, get_financial_news, get_sec_filing_content, get_price_history_json
from agents.chart_tool import create_price_chart
from core.rag_pipeline import analyze_sec_filing_risks, analyze_sec_filing_business, analyze_sec_filing_financials


def create_financial_agent():
    """
    Creates and returns a universal financial analysis agent that can analyze any company.
    Now includes powerful SEC filing analysis capabilities.
    """
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash", 
        temperature=0,
        max_tokens=1500,  # Increased for SEC analysis
    )

    # Complete tool set including SEC filing analysis
    tools = [
        get_stock_data,
        get_financial_news,  
        get_sec_filing_content,
        get_price_history_json,
        create_price_chart,
        analyze_sec_filing_risks,      # NEW: Risk analysis from 10-K
        analyze_sec_filing_business,   # NEW: Business analysis from 10-K  
        analyze_sec_filing_financials, # NEW: Financial analysis from 10-K
    ]

    # Check if there are any tools available
    if not tools:
        print("No tools available for the agent. Returning None.")
        return None

    # Enhanced prompt for SEC filing analysis
    prompt_template = """You are a professional financial analyst with expertise in SEC filings analysis. 
Answer questions about any publicly traded company using the available tools.

AVAILABLE TOOLS:
{tools}

TOOL USAGE GUIDE:
- Stock data: Use ticker symbols (AAPL, NVDA, TSLA)
- News: Use company names (Apple, NVIDIA, Tesla)
- Charts: First get_price_history_json, then create_price_chart
- SEC Analysis: Use analyze_sec_filing_risks/business/financials with ticker symbols

For SEC filing questions, choose the most appropriate tool:
- Risk questions → analyze_sec_filing_risks
- Business/operations questions → analyze_sec_filing_business  
- Financial performance questions → analyze_sec_filing_financials

FORMAT:
Question: {input}
Thought: I need to [describe your plan]
Action: [choose from: {tool_names}]
Action Input: [ticker symbol or company name]
Observation: [tool result]
Thought: [analyze the result]
Final Answer: [comprehensive answer with sources cited]

IMPORTANT: Always cite sources and provide actionable insights.

Question: {input}
Thought:{agent_scratchpad}"""
    
    prompt = PromptTemplate.from_template(prompt_template)
    
    # Create the ReAct Agent
    prompt = prompt.partial(
        tool_names=", ".join([tool.name for tool in tools]),
        tools="\n".join([f"• {tool.name}: {tool.description}" for tool in tools])
    )
    
    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)
    
    # Create the Agent Executor
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
        max_iterations=7,  # Increased for complex SEC analysis
        early_stopping_method="generate"
    )
    
    return agent_executor