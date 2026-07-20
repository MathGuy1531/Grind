
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pykalman import KalmanFilter
import sys

def run_crypto_kalman():
    print("💎 Accessing the BTC-ETH-USD Live Manifold...")

    # 1. DOWNLOAD DATA
    # Crypto tickers on Yahoo are much more stable: BTC-USD, ETH-USD, ETH-BTC
    tickers = ["BTC-USD", "ETH-USD", "ETH-BTC"]
    
    try:
        # We'll use 1h to start for maximum reliability, then you can try 1m
        data = yf.download(tickers, period="1mo", interval="1h", progress=False)['Close']
        data = data.dropna()
        
        if data.empty:
            print("❌ Yahoo is still being difficult. Trying 1-day interval...")
            data = yf.download(tickers, period="max", interval="1d", progress=False)['Close']
            data = data.dropna()

        print(f"✅ Success! Captured {len(data)} snapshots of Crypto Tightness.")
    except Exception as e:
        print(f"❌ Error: {e}")
        return

    # 2. VECTORIZED GEOMETRIC LOG-RATIO
    # log(ETH/BTC) + log(BTC/USD) - log(ETH/USD) = 0
    data['Ratio'] = np.log(data['ETH-BTC']) + np.log(data['BTC-USD']) - np.log(data['ETH-USD'])

    # 3. KALMAN FILTER (The 'Tightness' Tracker)
    kf = KalmanFilter(
        transition_matrices=[1],
        observation_matrices=[1],
        initial_state_mean=0,
        initial_state_covariance=1,
        observation_covariance=0.0001, # Adjusted for Crypto volatility
        transition_covariance=0.00001  
    )

    state_means, state_covs = kf.filter(data['Ratio'].values)
    data['Kalman_Trend'] = state_means
    
    # 4. Z-SCORE (Measuring the 'Snap' of the equilibrium)
    data['Deviation'] = data['Ratio'] - data['Kalman_Trend']
    data['Stdev'] = np.sqrt(state_covs.flatten())
    data['Z_Score'] = data['Deviation'] / data['Stdev']

    # --- VISUALIZATION ---
    plt.style.use('dark_background')
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    # Plot 1: The Geometric Manifold
    ax1.plot(data.index, data['Ratio'], color='gray', alpha=0.5, label='Actual Ratio')
    ax1.plot(data.index, data['Kalman_Trend'], color='cyan', lw=2, label='Kalman Belief')
    ax1.set_title("Crypto Geometric Tightness: ETH-BTC-USD Triplet", fontsize=14)
    ax1.legend()

    # Plot 2: StatArb Signals
    ax2.plot(data.index, data['Z_Score'], color='magenta', lw=1)
    ax2.axhline(2.0, color='red', ls='--')
    ax2.axhline(-2.0, color='red', ls='--')
    ax2.fill_between(data.index, 2, data['Z_Score'], where=(data['Z_Score'] >= 2), color='red', alpha=0.5)
    ax2.fill_between(data.index, -2, data['Z_Score'], where=(data['Z_Score'] <= -2), color='green', alpha=0.5)
    ax2.set_title("Z-Score: Real-time Arbitrage Signals", fontsize=12)
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    run_crypto_kalman()