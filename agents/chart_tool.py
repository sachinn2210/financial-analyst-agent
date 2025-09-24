# agents/chart_tool.py

import pandas as pd
import matplotlib.pyplot as plt
import json
from langchain.agents import tool

@tool
def create_price_chart(price_history_json: str, company_name: str) -> str:
    """
    Generates a line chart of the stock's closing price over the last year
    and saves it to the 'reports' directory. Input must be a JSON string
    of the price history from the get_stock_data tool.
    """
    try:
        # Load the data from the JSON string
        price_history_df = pd.read_json(price_history_json)
        
        if 'Close' not in price_history_df.columns:
            return "Error: 'Close' column not found in price history data."

        plt.figure(figsize=(10, 5))
        plt.plot(price_history_df.index, price_history_df['Close'])
        plt.title(f'{company_name} Stock Price (Last Year)')
        plt.xlabel('Date')
        plt.ylabel('Closing Price (USD)')
        plt.grid(True)
        
        # Save the chart to a file
        chart_path = f'./reports/{company_name}_price_chart.png'
        plt.savefig(chart_path)
        plt.close() # Close the plot to free up memory
        
        return f"Chart saved successfully to {chart_path}"
    except Exception as e:
        return f"Failed to create chart. Error: {e}"