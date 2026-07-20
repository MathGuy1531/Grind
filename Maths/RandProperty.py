import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# --- INITIAL PARAMETERS ---
initial_c = 5.0    # Base length
initial_x = 2.0    # Vertex C x-position
initial_h = 4.0    # Altitude (Vertex C y-position)

def calculate_geometry(c, x, h):
    # Coordinates
    A = np.array([0, 0])
    B = np.array([c, 0])
    C = np.array([x, h])
    
    # Side lengths
    a = np.linalg.norm(C - B)
    b = np.linalg.norm(C - A)
    side_c = c
    
    # Circumradius R = (a*b*c) / (4 * Area)
    # Area = 0.5 * c * h
    # Simplified: R = (a * b) / (2 * h)
    R = (a * b) / (2 * h)
    diameter = 2 * R
    
    # Circumcenter Calculation (for plotting)
    ox = c / 2
    oy = (h/2) - (x - c/2) * (x/h) if h != 0 else 0
    
    # Theorem Verification
    lhs = a * b
    rhs = diameter * h
    
    return A, B, C, ox, oy, R, a, b, diameter, lhs, rhs

# --- SETUP FIGURE ---
fig, ax = plt.subplots(figsize=(10, 8))
plt.subplots_adjust(bottom=0.25)
ax.set_aspect('equal')

# --- INITIAL PLOT ---
A, B, C, ox, oy, R, a, b, diam, lhs, rhs = calculate_geometry(initial_c, initial_x, initial_h)

# Drawing
triangle, = ax.plot([0, B[0], C[0], 0], [0, 0, C[1], 0], 'cyan', lw=2, label="Triangle")
altitude, = ax.plot([C[0], C[0]], [0, C[1]], 'red', ls='--', label="Altitude (h)")
circle = plt.Circle((ox, oy), R, color='white', fill=False, ls='--', alpha=0.5, label="Circumcircle")
ax.add_artist(circle)
center_dot, = ax.plot([ox], [oy], 'wo', ms=4)

# Text Info
text_info = ax.text(0.05, 0.95, f"a*b: {lhs:.4f}\n2R*h: {rhs:.4f}", 
                    transform=ax.transAxes, color='white', verticalalignment='top',
                    bbox=dict(boxstyle='round', facecolor='black', alpha=0.5))

# --- SLIDERS ---
ax_c = plt.axes([0.2, 0.15, 0.65, 0.03])
ax_x = plt.axes([0.2, 0.10, 0.65, 0.03])
ax_h = plt.axes([0.2, 0.05, 0.65, 0.03])

s_c = Slider(ax_c, 'Base (c)', 1.0, 10.0, valinit=initial_c)
s_x = Slider(ax_x, 'Vertex X', -5.0, 10.0, valinit=initial_x)
s_h = Slider(ax_h, 'Altitude', 1.0, 10.0, valinit=initial_h)

def update(val):
    c = s_c.val
    x = s_x.val
    h = s_h.val
    
    A_n, B_n, C_n, ox_n, oy_n, R_n, a_n, b_n, diam_n, lhs_n, rhs_n = calculate_geometry(c, x, h)
    
    # Update visual elements
    triangle.set_data([0, B_n[0], C_n[0], 0], [0, 0, C_n[1], 0])
    altitude.set_data([C_n[0], C_n[0]], [0, C_n[1]])
    circle.set_center((ox_n, oy_n))
    circle.set_radius(R_n)
    center_dot.set_data([ox_n], [oy_n])
    
    # Update text
    text_info.set_text(f"Side a: {a_n:.3f}\nSide b: {b_n:.3f}\nDiameter (2R): {diam_n:.3f}\nAltitude (h): {h:.3f}\n\nLHS (a*b): {lhs_n:.5f}\nRHS (2R*h): {rhs_n:.5f}")
    
    # Dynamic Axis Scaling
    ax.set_xlim(-6, 11)
    ax.set_ylim(-6, 11)
    fig.canvas.draw_idle()

s_c.on_changed(update)
s_x.on_changed(update)
s_h.on_changed(update)

# --- PANDAS OUTPUT ---
def print_table():
    _, _, _, _, _, _, a, b, diam, lhs, rhs = calculate_geometry(s_c.val, s_x.val, s_h.val)
    df = pd.DataFrame({
        "Variable": ["Side a", "Side b", "Diam (2R)", "Altitude (h)", "LHS (a*b)", "RHS (2R*h)"],
        "Value": [a, b, diam, s_h.val, lhs, rhs]
    })
    print("\n" + "="*30)
    print(df)
    print("="*30)

update(None)
plt.style.use('dark_background')
plt.legend(loc='upper right')
print_table()
plt.show()