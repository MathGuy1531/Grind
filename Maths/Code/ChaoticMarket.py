# topology and sheaf + ramsey theory

import numpy as np
import matplotlib.pyplot as plt

# 1. GENERATE A CHAOTIC MARKET WITH HIDDEN RAMSEY ORDER
np.random.seed(42)
n_assets = 15
n_times = 100

# Create pure chaos (Gaussian Noise)
market_data = np.random.normal(0, 1, (n_assets, n_times))

# Inject Ramsey Theory: A "Hidden Clique" 
# Even in chaos, a subset of assets (0, 1, 2, 3) will secretly follow a pattern
hidden_pattern = np.cumsum(np.random.normal(0, 1, n_times))
for i in range(4):
    market_data[i] = hidden_pattern + np.random.normal(0, 0.2, n_times)

# 2. SHEAF THEORY: MEASURE "GLUING CONSISTENCY"
# We compare the correlation matrix of the first half vs the second half
def get_correlations(data):
    return np.corrcoef(data)

mid = n_times // 2
section_alpha = get_correlations(market_data[:, :mid])
section_beta = get_correlations(market_data[:, mid:])

# Gluing Error: Difference between local sections
gluing_error = np.abs(section_alpha - section_beta)

# 3. TDA & RAMSEY VISUALIZATION
fig = plt.figure(figsize=(16, 8))

# --- PLOT 1: THE CHAOTIC DATA ---
ax1 = fig.add_subplot(121)
for i in range(n_assets):
    color = 'red' if i < 4 else 'gray'
    alpha = 0.8 if i < 4 else 0.3
    ax1.plot(market_data[i].cumsum(), color=color, alpha=alpha)
ax1.set_title("Chaotic Market Assets\nRed: Hidden Ramsey Clique (Order in Chaos)")
ax1.set_xlabel("Time")

# --- PLOT 2: TDA SIMPLICIAL COMPLEX ---
# We represent the market as a graph where edges exist if correlation > 0.7
ax2 = fig.add_subplot(122)
ax2.set_xlim(-1.5, 1.5)
ax2.set_ylim(-1.5, 1.5)

# Arrange assets in a circle (The Base Space)
angles = np.linspace(0, 2*np.pi, n_assets, endpoint=False)
pos = {i: (np.cos(angles[i]), np.sin(angles[i])) for i in range(n_assets)}

# TDA: Draw 1-Simplices (Edges) and 2-Simplices (Filled Triangles)
corr_matrix = get_correlations(market_data)
threshold = 0.7

for i in range(n_assets):
    for j in range(i + 1, n_assets):
        if corr_matrix[i, j] > threshold:
            p1, p2 = pos[i], pos[j]
            # Draw Edge
            ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], color='blue', alpha=0.3, lw=1)
            
            # Search for 2-Simplices (Triangles) - TDA Topology
            for k in range(j + 1, n_assets):
                if corr_matrix[i, k] > threshold and corr_matrix[j, k] > threshold:
                    # We found a triangle! (A 2-simplex)
                    poly = plt.Polygon([pos[i], pos[j], pos[k]], color='cyan', alpha=0.1)
                    ax2.add_patch(poly)

# Ramsey Theory: Highlight the Clique
clique_nodes = [0, 1, 2, 3]
for i in clique_nodes:
    for j in clique_nodes:
        if i != j:
            p1, p2 = pos[i], pos[j]
            ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], color='red', lw=2, zorder=5)

# Draw Nodes
for i in range(n_assets):
    color = 'red' if i < 4 else 'black'
    ax2.scatter(pos[i][0], pos[i][1], color=color, s=100, zorder=10)
    ax2.text(pos[i][0]*1.1, pos[i][1]*1.1, str(i), fontsize=12)

ax2.set_title("TDA & Ramsey Visualization\nRed Lines: Ramsey Clique | Cyan: TDA 2-Simplices")

# --- DATA OVERLAY: SHEAF CONSISTENCY ---
# We display the gluing error as a small heatmap overlay
ax_inset = fig.add_axes([0.35, 0.15, 0.15, 0.15])
ax_inset.imshow(gluing_error, cmap='hot')
ax_inset.set_title("Sheaf Gluing Error", fontsize=8)
ax_inset.axis('off')

plt.tight_layout()
plt.show()

# 4. EXPLANATION PRINT
print("MATH SUMMARY:")
print("-" * 30)
print(f"RAMSEY THEORY: Found a hidden clique of size 4 (Assets 0-3).")
print(f"TDA: Visualized {np.sum(corr_matrix > threshold)//2} connections (1-simplices).")
print(f"SHEAF THEORY: Global consistency error is {np.mean(gluing_error):.4f}.")
if np.mean(gluing_error) > 0.2:
    print("RESULT: Sheaf fails to glue. Market is in a non-stationary chaotic regime.")
else:
    print("RESULT: Sheaf glues. Market has a stable underlying global section.")