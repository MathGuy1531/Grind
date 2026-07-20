
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def run_stat_arb_engine():
    print("🚀 Initializing Vectorized StatArb Engine...")
    
    # 1. DOWNLOAD LIVE DATA (Last 5 days, 1-minute intervals)
    # We use a triplet that must mathematically close: EURUSD * USDJPY = EURJPY
    tickers = ["EURUSD=X", "JPY=X", "EURJPY=X"]
    data = yf.download(tickers, period="5d", interval="1m")['Close']
    
    # Cleanup: Rename columns for clarity
    data.columns = ['EURJPY', 'EURUSD', 'USDJPY']
    data = data.dropna()

    # 2. VECTORIZED CALCULATION OF THE "GEOMETRIC GAP"
    # Theoretically: (EUR/USD) * (USD/JPY) / (EUR/JPY) = 1.000
    data['Actual_Cross'] = data['EURUSD'] * data['USDJPY']
    data['Arbitrage_Ratio'] = data['Actual_Cross'] / data['EURJPY']
    
    # 3. STATISTICAL ANALYSIS (The "Tightness" Metric)
    # We use a rolling window to define 'normal' tightness
    window = 60 # 1 hour of trading
    data['Rolling_Mean'] = data['Arbitrage_Ratio'].rolling(window=window).mean()
    data['Rolling_Std'] = data['Arbitrage_Ratio'].rolling(window=window).std()
    
    # Z-Score: How many standard deviations are we away from 'Tightness'?
    data['Z_Score'] = (data['Arbitrage_Ratio'] - data['Rolling_Mean']) / data['Rolling_Std']

    # 4. TRADING SIGNALS (Vectorized Logic)
    # If Z > 2: Market is too "Loose" (Overvalued) -> Sell the gap
    # If Z < -2: Market is too "Compressed" (Undervalued) -> Buy the gap
    data['Upper_Threshold'] = 2.0
    data['Lower_Threshold'] = -2.0

    # --- VISUALIZATION ---
    plt.style.use('dark_background')
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), sharex=True)

    # Subplot 1: The Geometric Gap
    ax1.plot(data.index, data['Arbitrage_Ratio'], color='cyan', lw=1, label='Triangular Ratio')
    ax1.axhline(1.0, color='white', ls='--', alpha=0.5)
    ax1.set_title("Geometric Tightness: (EURUSD * USDJPY) / EURJPY")
    ax1.legend()

    # Subplot 2: Statistical Arbitrage (Z-Score)
    ax2.plot(data.index, data['Z_Score'], color='magenta', lw=1, label='Z-Score (Tightness)')
    ax2.axhline(2.0, color='red', ls='--')
    ax2.axhline(-2.0, color='red', ls='--')
    ax2.fill_between(data.index, 2.0, data['Z_Score'], where=(data['Z_Score'] >= 2.0), color='red', alpha=0.5)
    ax2.fill_between(data.index, -2.0, data['Z_Score'], where=(data['Z_Score'] <= -2.0), color='green', alpha=0.5)
    ax2.set_title("StatArb Signals: Mean Reversion on Tightness")
    ax2.legend()

    plt.tight_layout()
    
    # Final Analysis Output
    last_z = data['Z_Score'].iloc[-1]
    print(f"\n--- Live Market Analysis ---")
    print(f"Current Z-Score: {last_z:.4f}")
    if abs(last_z) > 2:
        print("🚨 STATUS: ARBITRAGE OPPORTUNITY DETECTED (Market is Loose)")
    else:
        print("✅ STATUS: MARKET IS TIGHT (Efficient)")
    
    plt.show()

if __name__ == "__main__":
    run_stat_arb_engine()