import os
import yfinance as yf
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def get_financial_data(ticker):
    print(f"--- Fetching Data for {ticker} ---")
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        return {
            "Company": info.get("longName"),
            "Price": info.get("currentPrice"),
            "Revenue": info.get("totalRevenue"),
            "Growth": info.get("revenueGrowth"),
            "Cash": info.get("totalCash"),
            "Debt": info.get("totalDebt"),
            "PE": info.get("trailingPE"),
        }
    except:
        return None

def run_stress_test(t1, t2, scenario):
    # 1. Get current data
    data_a = get_financial_data(t1)
    data_b = get_financial_data(t2)
    
    # 2. The Stress Test Prompt
    prompt = f"""
    You are a Senior Risk Officer. Perform a NUMERICAL STRESS TEST for these companies.
    
    SCENARIO: {scenario}
    
    COMPANY A (Numbers): {data_a}
    COMPANY B (Numbers): {data_b}
    
    Instructions:
    1. MATH: If the scenario happens, estimate the new Revenue and Growth for both.
    2. SOLVENCY: Look at their Debt vs Cash. Who goes bankrupt first in this scenario?
    3. STRATEGY: Which management team has the 'moat' to survive this?
    4. CONFIDENCE SCORE: Give a score (1-10) on how likely Company A is to outperform Company B in this specific crisis.
    """

    print(f"--- Analyst is running Stress Test: {scenario}... ---")
    
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile", 
        messages=[
            {"role": "system", "content": "You are a senior hedge fund risk manager."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1 # Very low temp for strict logical reasoning
    )
    
    return completion.choices[0].message.content

if __name__ == "__main__":
    print("\n" + "==="*15)
    print("SCENARIO STRATEGIST & RISK AGENT")
    print("==="*15)
    
    ticker1 = input("Enter first ticker: ").upper()
    ticker2 = input("Enter second ticker: ").upper()
    crisis = input("Enter a stress scenario (e.g. '20% Global Recession' or 'Interest rates double'): ")
    
    if ticker1 and ticker2 and crisis:
        result = run_stress_test(ticker1, ticker2, crisis)
        print("\n" + "="*50)
        print(f"STRESS TEST REPORT: {ticker1} vs {ticker2}")
        print(f"SCENARIO: {crisis}")
        print("="*50)
        print(result)