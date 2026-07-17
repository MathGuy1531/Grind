
import matplotlib.pyplot as plt
import numpy as np

class MedianVisualizer:
    def __init__(self):
        # Initial coordinates for triangle vertices A, B, C
        self.points = np.array([
            [2.0, 8.0],  # A
            [1.0, 2.0],  # B
            [9.0, 3.0]   # C
        ])
        
        self.selected_point = None
        self.fig, self.ax = plt.subplots(figsize=(10, 8))
        self.canvas = self.fig.canvas
        
        # Connect events
        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        
        self.update_plot()
        plt.title("Theorem: Medians divide each other in 2:1 ratio", fontsize=14)
        print("Instructions: Click and drag the red vertices to change the triangle shape.")
        plt.show()

    def get_dist(self, p1, p2):
        return np.sqrt(np.sum((p1 - p2)**2))

    def update_plot(self):
        self.ax.clear()
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 10)
        self.ax.set_aspect('equal')
        self.ax.grid(True, linestyle='--', alpha=0.6)

        A, B, C = self.points[0], self.points[1], self.points[2]

        # 1. Calculate Midpoints
        M_bc = (B + C) / 2
        M_ac = (A + C) / 2
        M_ab = (A + B) / 2

        # 2. Calculate Centroid (G)
        # The centroid is the average of the vertices
        G = (A + B + C) / 3

        # 3. Draw Triangle sides
        triangle = plt.Polygon([A, B, C], fill=False, edgecolor='black', linewidth=2)
        self.ax.add_patch(triangle)

        # 4. Draw Medians
        self.ax.plot([A[0], M_bc[0]], [A[1], M_bc[1]], 'r--', label='Median AM', alpha=0.7)
        self.ax.plot([B[0], M_ac[0]], [B[1], M_ac[1]], 'g--', label='Median BM', alpha=0.7)
        self.ax.plot([C[0], M_ab[0]], [C[1], M_ab[1]], 'b--', label='Median CM', alpha=0.7)

        # 5. Draw Points
        self.ax.scatter(self.points[:, 0], self.points[:, 1], color='red', s=100, zorder=5) # Vertices
        self.ax.scatter(G[0], G[1], color='black', s=80, zorder=6) # Centroid

        # 6. Calculate and Display Ratios
        # Let's take Median A -> M_bc
        dist_AG = self.get_dist(A, G)
        dist_GM = self.get_dist(G, M_bc)
        ratio = dist_AG / dist_GM if dist_GM != 0 else 0

        # Annotate calculations
        info_text = (
            f"Vertex A: ({A[0]:.1f}, {A[1]:.1f})\n"
            f"Distance A to Centroid (AG): {dist_AG:.2f}\n"
            f"Distance Centroid to Midpoint (GM): {dist_GM:.2f}\n"
            f"Ratio AG/GM: {ratio:.2f} : 1"
        )
        
        props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
        self.ax.text(0.5, 9.5, info_text, transform=self.ax.transData, fontsize=10,
                verticalalignment='top', bbox=props)

        # Label Vertices
        self.ax.text(A[0], A[1] + 0.2, 'A')
        self.ax.text(B[0], B[1] - 0.4, 'B')
        self.ax.text(C[0], C[1] - 0.4, 'C')
        self.ax.text(G[0] + 0.1, G[1] + 0.1, 'G (Centroid)', fontweight='bold')

        self.canvas.draw()

    def on_press(self, event):
        if event.inaxes != self.ax: return
        # Find which vertex is closest to the click
        dists = np.sqrt(np.sum((self.points - [event.xdata, event.ydata])**2, axis=1))
        if np.min(dists) < 0.5: # Sensitivity threshold
            self.selected_point = np.argmin(dists)

    def on_release(self, event):
        self.selected_point = None

    def on_motion(self, event):
        if self.selected_point is None or event.inaxes != self.ax:
            return
        # Update point position
        self.points[self.selected_point] = [event.xdata, event.ydata]
        self.update_plot()

if __name__ == "__main__":
    MedianVisualizer()