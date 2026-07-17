import matplotlib.pyplot as plt
import numpy as np

class AngleBisectorVisualizer:
    def __init__(self):
        # Initial coordinates for triangle vertices A, B, C
        self.points = np.array([
            [5.0, 8.0],  # A (Top)
            [2.0, 2.0],  # B (Bottom Left)
            [9.0, 3.0]   # C (Bottom Right)
        ])
        
        self.selected_point = None
        self.fig, self.ax = plt.subplots(figsize=(12, 8))
        self.canvas = self.fig.canvas
        
        self.canvas.mpl_connect('button_press_event', self.on_press)
        self.canvas.mpl_connect('button_release_event', self.on_release)
        self.canvas.mpl_connect('motion_notify_event', self.on_motion)
        
        self.update_plot()
        print("Instructions: Drag the red vertices to reshape the triangle.")
        plt.show()

    def get_dist(self, p1, p2):
        return np.linalg.norm(p1 - p2)

    def get_perpendicular_point(self, P, A, B):
        """Finds the projection of point P onto the line segment AB."""
        u = B - A
        v = P - A
        v_proj_u = (np.dot(v, u) / np.dot(u, u)) * u
        return A + v_proj_u

    def update_plot(self):
        self.ax.clear()
        self.ax.set_xlim(0, 11)
        self.ax.set_ylim(0, 11)
        self.ax.set_aspect('equal')
        self.ax.grid(True, linestyle='--', alpha=0.3)

        A, B, C = self.points[0], self.points[1], self.points[2]
        
        # 1. Calculate side lengths
        c = self.get_dist(A, B) # Length AB
        b = self.get_dist(A, C) # Length AC
        a = self.get_dist(B, C) # Length BC

        # 2. Angle Bisector Theorem Logic
        # Point D divides BC in ratio c:b
        # D = (b*B + c*C) / (b + c)
        D = (b * B + c * C) / (b + c)

        # 3. Equidistance Logic
        # Pick a point P on the bisector AD (60% of the way down)
        P = A + 0.6 * (D - A)

        # Find points on AB and AC perpendicular to P
        P_on_AB = self.get_perpendicular_point(P, A, B)
        P_on_AC = self.get_perpendicular_point(P, A, C)

        # --- DRAWING ---
        # Draw Triangle
        tri = plt.Polygon([A, B, C], fill=False, edgecolor='black', linewidth=1.5)
        self.ax.add_patch(tri)

        # Draw Bisector AD
        self.ax.plot([A[0], D[0]], [A[1], D[1]], 'purple', linewidth=2, label='Angle Bisector (AD)')
        self.ax.scatter(D[0], D[1], color='purple', s=50, zorder=5)
        self.ax.text(D[0], D[1]-0.5, "D", fontweight='bold')

        # Draw perpendiculars from P to sides
        self.ax.plot([P[0], P_on_AB[0]], [P[1], P_on_AB[1]], 'r--', alpha=0.6)
        self.ax.plot([P[0], P_on_AC[0]], [P[1], P_on_AC[1]], 'r--', alpha=0.6)
        self.ax.scatter(P[0], P[1], color='darkorange', s=60, zorder=6, label='Point P on Bisector')

        # Draw Vertices
        labels = ['A', 'B', 'C']
        self.ax.scatter(self.points[:, 0], self.points[:, 1], color='red', s=100, zorder=10)
        for i, txt in enumerate(labels):
            self.ax.annotate(txt, (self.points[i,0]+0.2, self.points[i,1]+0.2), fontsize=12, fontweight='bold')

        # Calculations for UI
        dist_BD = self.get_dist(B, D)
        dist_DC = self.get_dist(D, C)
        ratio_sides = c / b
        ratio_segments = dist_BD / dist_DC
        
        dist_P_AB = self.get_dist(P, P_on_AB)
        dist_P_AC = self.get_dist(P, P_on_AC)

        # Info Box
        stats = (
            f"--- 1. Angle Bisector Theorem ---\n"
            f"Side AB: {c:.2f} | Side AC: {b:.2f}\n"
            f"Segment BD: {dist_BD:.2f} | Segment DC: {dist_DC:.2f}\n"
            f"Ratio AB/AC: {ratio_sides:.3f}\n"
            f"Ratio BD/DC: {ratio_segments:.3f}\n\n"
            f"--- 2. Equidistance Property ---\n"
            f"Dist(P to AB): {dist_P_AB:.3f}\n"
            f"Dist(P to AC): {dist_P_AC:.3f}"
        )
        props = dict(boxstyle='round', facecolor='azure', alpha=0.8)
        self.ax.text(0.2, 10.5, stats, transform=self.ax.transData, fontsize=10, verticalalignment='top', bbox=props, family='monospace')

        self.ax.set_title("Properties of Angle Bisectors", fontsize=15)
        self.ax.legend(loc='lower right')
        self.canvas.draw()

    # Interactivity Handlers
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
    AngleBisectorVisualizer()