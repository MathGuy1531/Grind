import numpy as np
import matplotlib.pyplot as plt

# 1. GENERATE SYNTHETIC FINANCE DATA
np.random.seed(42)
n_points = 400

# Regime 1: Stable (Assets A & B move independently)
asset_a_stable = np.cumsum(np.random.normal(0, 1, n_points // 2))
asset_b_stable = np.cumsum(np.random.normal(0, 1, n_points // 2))

# Regime 2: Crash (Assets A & B become 100% correlated/systemic)
common_crash_trend = np.cumsum(np.random.normal(-0.5, 1, n_points // 2))
asset_a_crash = asset_a_stable[-1] + common_crash_trend
asset_b_crash = asset_b_stable[-1] + common_crash_trend

# Combine
a = np.concatenate([asset_a_stable, asset_a_crash])
b = np.concatenate([asset_b_stable, asset_b_crash])
time = np.arange(n_points)

# 2. SHEAF CONSTRUCTION (Manual Mapper)
# We create an overlapping cover of the time axis (the Base Space)
n_intervals = 12
overlap = 0.4
step = n_points / n_intervals

nodes = []
for i in range(n_intervals):
    # Define the interval (The "Open Set" in our cover)
    start = int(max(0, i * step - overlap * step))
    end = int(min(n_points, (i + 1) * step + overlap * step))
    
    # Extract data in this interval
    slice_a = a[start:end]
    slice_b = b[start:end]
    
    # Calculate "Local Sections" (Simplified clustering: High vs Low Volatility)
    # In a real sheaf, these would be mathematical sections of the data
    avg_val = np.mean(slice_a + slice_b)
    nodes.append({
        'id': i,
        'time_center': (start + end) / 2,
        'val_center': avg_val,
        'indices': set(range(start, end)),
        'color': 'blue' if i < n_intervals//2 else 'red'
    })

# 3. VISUALIZATION (No NetworkX required)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), gridspec_kw={'height_ratios': [1, 2]})

# --- TOP PLOT: Raw Financial Data ---
ax1.plot(time, a, label='Asset A', color='black', alpha=0.7)
ax1.plot(time, b, label='Asset B', color='gray', alpha=0.5)
ax1.axvline(x=n_points//2, color='red', linestyle='--', label='Regime Shift (Crash)')
ax1.set_title("Financial Time Series: Stable vs Systemic Crash")
ax1.legend()

# --- BOTTOM PLOT: The Sheaf/Mapper Topology ---
# We draw nodes at (Time, Average Asset Value)
# We draw edges if intervals share enough data points (The Gluing Condition)

# Draw Gluing/Edges
for i in range(len(nodes)):
    for j in range(i + 1, len(nodes)):
        # Check intersection of data points (Gluing consistency)
        intersection = nodes[i]['indices'].intersection(nodes[j]['indices'])
        if len(intersection) > 5: # Threshold for overlap
            ax2.plot([nodes[i]['time_center'], nodes[j]['time_center']], 
                     [nodes[i]['val_center'], nodes[j]['val_center']], 
                     color='black', alpha=0.3, zorder=1)

# Draw Nodes
for node in nodes:
    ax2.scatter(node['time_center'], node['val_center'], 
                s=400, color=node['color'], edgecolors='black', zorder=2)
    label = "Stable" if node['color'] == 'blue' else "Crash"
    ax2.text(node['time_center'], node['val_center'] + 1, label, ha='center', fontsize=9)

ax2.set_title("Sheaf Topology (Mapper Graph Approximation)\nEdges represent data 'Gluing' across overlapping time intervals")
ax2.set_xlabel("Time (Base Space)")
ax2.set_ylabel("Data Value (Fiber Projection)")

plt.tight_layout()
plt.show()

print("Visualization Complete.")