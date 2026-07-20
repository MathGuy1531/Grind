
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

# --- INITIAL MATH CONSTANTS ---
initial_R = 5.0
theta_A = 0.5 * np.pi   
theta_B = 1.2 * np.pi   
theta_C = 1.8 * np.pi   

def get_coords(R, t):
    return np.array([R * np.cos(t), R * np.sin(t)])

def get_angle_abc(v_common, v1, v2):
    vec1 = v1 - v_common
    vec2 = v2 - v_common
    unit_v1 = vec1 / np.linalg.norm(vec1)
    unit_v2 = vec2 / np.linalg.norm(vec2)
    dot_product = np.dot(unit_v1, unit_v2)
    return np.degrees(np.arccos(np.clip(dot_product, -1.0, 1.0)))

# --- SETUP PLOT ---
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(8, 8))
plt.subplots_adjust(bottom=0.25) # Space for sliders
ax.set_aspect('equal')

# --- UI ELEMENTS (SLIDERS) ---
# Format: [left, bottom, width, height]
ax_r = plt.axes([0.2, 0.15, 0.6, 0.02])
ax_a = plt.axes([0.2, 0.11, 0.6, 0.02])
ax_b = plt.axes([0.2, 0.07, 0.6, 0.02])
ax_c = plt.axes([0.2, 0.03, 0.6, 0.02])

# FIXED: Changed 'valcolor' to 'color'
s_r = Slider(ax_r, 'Radius (R)', 1.0, 10.0, valinit=initial_R, color='cyan')
s_a = Slider(ax_a, 'Vertex A ∠', 0, 2*np.pi, valinit=theta_A, color='orange')
s_b = Slider(ax_b, 'Vertex B ∠', 0, 2*np.pi, valinit=theta_B, color='orange')
s_c = Slider(ax_c, 'Vertex C ∠', 0, 2*np.pi, valinit=theta_C, color='orange')

# --- DRAWING OBJECTS ---
circle_pts = np.linspace(0, 2*np.pi, 100)
circum_line, = ax.plot([], [], 'w--', alpha=0.3)
line_ca, = ax.plot([], [], color='orange', lw=2, label="Inscribed ∠ (at C)")
line_cb, = ax.plot([], [], color='orange', lw=2)
line_oa, = ax.plot([], [], color='red', lw=2, label="Central ∠ (at O)")
line_ob, = ax.plot([], [], color='red', lw=2)
side_ab, = ax.plot([], [], 'w-', lw=1, alpha=0.5)

text_box = ax.text(-9, 9, "", color='white', fontsize=10, 
                    bbox=dict(facecolor='black', alpha=0.7))

def update(val):
    R = s_r.val
    ta, tb, tc = s_a.val, s_b.val, s_c.val
    
    O = np.array([0, 0])
    A = get_coords(R, ta)
    B = get_coords(R, tb)
    C = get_coords(R, tc)
    
    circum_line.set_data(R * np.cos(circle_pts), R * np.sin(circle_pts))
    line_ca.set_data([C[0], A[0]], [C[1], A[1]])
    line_cb.set_data([C[0], B[0]], [C[1], B[1]])
    line_oa.set_data([O[0], A[0]], [O[1], A[1]])
    line_ob.set_data([O[0], B[0]], [O[1], B[1]])
    side_ab.set_data([A[0], B[0]], [A[1], B[1]])
    
    c_ang = get_angle_abc(O, A, B)
    i_ang = get_angle_abc(C, A, B)
    
    text_box.set_text(
        f"Central Angle: {c_ang:.2f}°\n"
        f"Inscribed Angle: {i_ang:.2f}°\n"
        f"Ratio: {c_ang/i_ang:.2f}\n"
        f"Verified: {np.isclose(c_ang, 2*i_ang, atol=0.1)}"
    )
    
    ax.set_xlim(-11, 11)
    ax.set_ylim(-11, 11)
    fig.canvas.draw_idle()

s_r.on_changed(update)
s_a.on_changed(update)
s_b.on_changed(update)
s_c.on_changed(update)

update(None)
ax.legend(loc='lower right')
ax.set_title("Central Angle Theorem Proof", pad=20)

plt.show()