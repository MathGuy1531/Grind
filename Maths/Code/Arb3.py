
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from scipy import signal
import sys

def run_final_manifold_scan():
    print("🛰️  INITIATING FINAL MANIFOLD SCAN (1-MONTH HORIZON)...")

    # 1. DOWNLOAD DATA - Using 1-hour interval for 100% success rate
    tickers = ["BTC-USD", "ETH-USD", "ETH-BTC"]
    prices = {}
    
    for t in tickers:
        print(f"📡 Accessing {t} archives...")
        # period='1mo' with interval='1h' is very stable and rarely blocked
        df = yf.download(t, period="1mo", interval="1h", progress=False)
        if not df.empty:
            # Standardizing column access
            if isinstance(df.columns, pd.MultiIndex):
                prices[t] = df['Close'][t]
            else:
                prices[t] = df['Close']
        else:
            print(f"⚠️ Warning: Could not reach {t}.")

    if len(prices) < 3:
        print("❌ CRITICAL ERROR: Market connection failed. Check your internet.")
        return

    # 2. ALIGN AND SYNC
    data = pd.concat(prices.values(), axis=1, keys=prices.keys()).ffill().dropna()
    print(f"✅ MANIFOLD LOCKED: {len(data)} Hourly Snapshots.")

    # 3. CALCULATE CEVA CURVATURE (Geometric Slack)
    # log(ETH/BTC) + log(BTC/USD) - log(ETH/USD)
    curvature = np.log(data['ETH-BTC']) + np.log(data['BTC-USD']) - np.log(data['ETH-USD'])
    # Center the data around zero
    curvature_centered = curvature.values - np.mean(curvature.values)

    # 4. COMPUTE SPECTROGRAM (The Heatmap of Inefficiency)
    # fs=1.0 (1 sample per hour)
    nperseg = 48 # Analyzing in 48-hour "windows" to see cycles
    f, t_spec, Sxx = signal.spectrogram(curvature_centered, fs=1.0, nperseg=nperseg)

    # --- THE VISUALIZATION ---
    plt.style.use('dark_background')
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), gridspec_kw={'height_ratios': [1, 2]})

    # Top Plot: Time Domain Slack
    ax1.plot(data.index, curvature_centered, color='#00FF41', lw=1.5, label="Ceva Slack")
    ax1.axhline(0, color='white', ls='--', alpha=0.3)
    ax1.set_title("Ceva Manifold: Geometric Equilibrium Over 1 Month", fontsize=16)
    ax1.set_ylabel("Geometric Slack", fontsize=12)
    ax1.grid(alpha=0.1)

    # Bottom Plot: The Spectrogram (Heatmap)
    # This shows the 'Heat' of the market breaking
    pcm = ax2.pcolormesh(t_spec, f, 10 * np.log10(Sxx + 1e-15), shading='gouraud', cmap='magma')
    plt.colorbar(pcm, ax=ax2, label='Intensity (Energy dB)')
    
    ax2.set_title("Manifold Resonance Heatmap: The 'Pulse' of Market Inefficiency", fontsize=16)
    ax2.set_ylabel("Frequency (Cycles/Hour)", fontsize=12)
    ax2.set_xlabel("Time (Hours since start of month)", fontsize=12)

    plt.tight_layout()
    print("🚀 Rendering Manifold... Success.")
    plt.show()

if __name__ == "__main__":
    run_final_manifold_scan()