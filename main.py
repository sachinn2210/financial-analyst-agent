# main.py

import os
from core.agent_creator import create_financial_agent

def main():
    print("Financial Analyst Agent - Analyze any publicly traded company")
    print("=" * 60)
    
    # Check if required directories exist
    os.makedirs("./reports", exist_ok=True)
    os.makedirs("./filings", exist_ok=True)
    
    try:
        # Create a general financial agent (not tied to specific company)
        print("Initializing universal financial analyst agent...")
        analyst_agent = create_financial_agent()
        
        if analyst_agent is None:
            print("Failed to create the financial agent. Please check your configuration.")
            return
        
        print("Agent is ready! Ask questions about any publicly traded company.")
        print("Type 'exit' to quit.")
        print()
        print("Example questions:")
        print("- What is the current stock price of AAPL?")
        print("- Create a price chart for TSLA")
        print("- Get recent news about Microsoft")
        print("- What are the main risks for GOOGL from SEC filings?")
        print("- Compare the P/E ratios of NVDA and AMD")
        print()

        while True:
            user_query = input("Your question: ")
            if user_query.lower() == 'exit':
                break
            
            try:
                response = analyst_agent.invoke({"input": user_query})
                print("\n--- Analyst Report ---\n")
                print(response['output'])
                print("\n----------------------\n")
            except Exception as e:
                print(f"An error occurred while processing your query: {e}")
                print("Please try rephrasing your question or check your API keys.\n")
    
    except Exception as e:
        print(f"Failed to initialize the agent: {e}")
        print("Please check your .env file and API keys.")

if __name__ == "__main__":
    main()