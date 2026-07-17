import matplotlib.pyplot as plt
import numpy as np

class TriangleGeometryVisualizer:
    def __init__(self):
        # Initial vertices of the triangle
        self.points = np.array([
            [4.0, 8.0],  # A
            [2.0, 3.0],  # B
            [8.0, 3.0]   # C
        ], dtype=float)
        
        self.selected_point = None
        self.fig, self.ax = plt.subplots(figsize=(10, 9))
        self.canvas = self.fig.canvas
        
        # Connect mouse events
        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        
        self.update_plot()
        plt.show()

    def get_line_intersection(self, p1, d1, p2, d2):
        """Finds intersection of two lines: P1 + t*D1 and P2 + s*D2"""
        A = np.array([d1, -d2]).T
        b = p2 - p1
        try:
            res = np.linalg.solve(A, b)
            return p1 + res[0] * d1
        except np.linalg.LinAlgError:
            return None

    def calculate_centers(self):
        A, B, C = self.points
        
        # --- 1. Circumcenter (O) ---
        # Intersection of perpendicular bisectors
        mid_AB = (A + B) / 2
        mid_BC = (B + C) / 2
        dir_AB = B - A
        dir_BC = C - B
        perp_AB = np.array([-dir_AB[1], dir_AB[0]])
        perp_BC = np.array([-dir_BC[1], dir_BC[0]])
        O = self.get_line_intersection(mid_AB, perp_AB, mid_BC, perp_BC)
        
        # --- 2. Orthocenter (H) ---
        # Intersection of altitudes
        alt_dir_A = np.array([-(C[1]-B[1]), C[0]-B[0]]) # Perp to BC
        alt_dir_B = np.array([-(C[1]-A[1]), C[0]-A[0]]) # Perp to AC
        H = self.get_line_intersection(A, alt_dir_A, B, alt_dir_B)
        
        # --- 3. Centroid (G) ---
        G = (A + B + C) / 3
        
        return O, H, G

    def update_plot(self):
        self.ax.clear()
        self.ax.set_xlim(-2, 12)
        self.ax.set_ylim(-2, 12)
        self.ax.set_aspect('equal')
        self.ax.grid(True, linestyle=':', alpha=0.6)
        
        A, B, C = self.points
        O, H, G = self.calculate_centers()
        
        # Draw Circumcircle
        if O is not None:
            radius = np.linalg.norm(O - A)
            circle = plt.Circle(O, radius, color='blue', fill=False, linestyle='--', alpha=0.3, label='Circumcircle')
            self.ax.add_artist(circle)
            self.ax.scatter(O[0], O[1], color='blue', s=100, zorder=5, label='Circumcenter (O)')
            self.ax.text(O[0], O[1]+0.2, ' O', color='blue', fontweight='bold')

        # Draw Orthocenter
        if H is not None:
            self.ax.scatter(H[0], H[1], color='red', s=100, zorder=5, label='Orthocenter (H)')
            self.ax.text(H[0], H[1]+0.2, ' H', color='red', fontweight='bold')
            # Draw Altitudes (thin lines)
            self.ax.plot([A[0], H[0]], [A[1], H[1]], 'r:', alpha=0.3)
            self.ax.plot([B[0], H[0]], [B[1], H[1]], 'r:', alpha=0.3)
            self.ax.plot([C[0], H[0]], [C[1], H[1]], 'r:', alpha=0.3)

        # Draw Euler Line (Connects H, G, O)
        if H is not None and O is not None:
            self.ax.plot([H[0], O[0]], [H[1], O[1]], color='purple', linewidth=1, label='Euler Line')
            self.ax.scatter(G[0], G[1], color='purple', s=50, zorder=5)
            self.ax.text(G[0], G[1]+0.2, ' G (Centroid)', color='purple', fontsize=8)

        # Draw Triangle
        triangle = plt.Polygon(self.points, fill=True, facecolor='green', alpha=0.1, edgecolor='black', linewidth=2)
        self.ax.add_patch(triangle)
        
        # Draw Vertices
        self.ax.scatter(self.points[:, 0], self.points[:, 1], color='black', s=100, zorder=10)
        labels = ['A', 'B', 'C']
        for i, txt in enumerate(labels):
            self.ax.annotate(txt, (self.points[i,0]+0.2, self.points[i,1]+0.2), fontsize=12)

        # Classification Text
        # Determinant to check if triangle is obtuse/acute via side lengths
        sides = [np.linalg.norm(B-C), np.linalg.norm(A-C), np.linalg.norm(A-B)]
        sides.sort()
        is_obtuse = sides[0]**2 + sides[1]**2 < sides[2]**2
        tri_type = "Obtuse" if is_obtuse else "Acute/Right"

        info = (f"Triangle Type: {tri_type}\n"
                f"Blue: Circumcenter (O)\n"
                f"Red: Orthocenter (H)\n"
                f"Purple: Euler Line")
        
        self.ax.text(-1.5, 11.5, info, bbox=dict(facecolor='white', alpha=0.8), verticalalignment='top', family='monospace')
        self.ax.set_title("Movement of Circumcenter & Orthocenter\n(Drag vertices A, B, or C)", fontsize=14)
        self.ax.legend(loc='lower right', fontsize='small')
        
        self.canvas.draw()

    # Interactivity functions
    def on_press(self, event):
        if event.inaxes != self.ax: return
        dists = np.linalg.norm(self.points - [event.xdata, event.ydata], axis=1)
        if np.min(dists) < 0.6:
            self.selected_point = np.argmin(dists)

    def on_release(self, event):
        self.selected_point = None

    def on_motion(self, event):
        if self.selected_point is None or event.inaxes != self.ax: return
        self.points[self.selected_point] = [event.xdata, event.ydata]
        self.update_plot()

if __name__ == "__main__":
    TriangleGeometryVisualizer()