
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

def get_triangle_data(A, B, C):
    # Side lengths
    a = np.linalg.norm(C - B)
    b = np.linalg.norm(C - A)
    c = np.linalg.norm(B - A)
    peri = a + b + c
    s = peri / 2
    area = np.sqrt(s * (s - a) * (s - b) * (s - c))
    
    # 1. Incenter (I) and Inradius (r)
    incenter = (a * A + b * B + c * C) / peri
    r = area / s
    
    # 2. Excenters (Ia, Ib, Ic) and Exradii (ra, rb, rc)
    Ia = (-a * A + b * B + c * C) / (-a + b + c)
    ra = area / (s - a)
    
    Ib = (a * A - b * B + c * C) / (a - b + c)
    rb = area / (s - b)
    
    Ic = (a * A + b * B - c * C) / (a + b - c)
    rc = area / (s - c)
    
    return incenter, r, Ia, ra, Ib, rb, Ic, rc

# --- SETUP FIGURE ---
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(10, 10))
plt.subplots_adjust(bottom=0.2)
ax.set_aspect('equal')

# Initial Vertices
A = np.array([0, 0])
B = np.array([6, 0])
init_cx, init_cy = 2, 5

# --- DRAWING ELEMENTS ---
# Lines extending beyond vertices (The Tangents)
line_ab, = ax.plot([], [], 'w', alpha=0.3, lw=1)
line_bc, = ax.plot([], [], 'w', alpha=0.3, lw=1)
line_ca, = ax.plot([], [], 'w', alpha=0.3, lw=1)

triangle_poly, = ax.plot([], [], 'white', lw=3, label="Triangle")

# Circles
incircle_plt = plt.Circle((0,0), 0, color='lime', fill=False, lw=2, label="Incircle")
ex_a_plt = plt.Circle((0,0), 0, color='red', fill=False, lw=2, label="Excircle A")
ex_b_plt = plt.Circle((0,0), 0, color='magenta', fill=False, lw=2, label="Excircle B")
ex_c_plt = plt.Circle((0,0), 0, color='cyan', fill=False, lw=2, label="Excircle C")

ax.add_patch(incircle_plt)
ax.add_patch(ex_a_plt)
ax.add_patch(ex_b_plt)
ax.add_patch(ex_c_plt)

# Centers
centers_plt, = ax.plot([], [], 'wo', ms=5)

# --- SLIDERS ---
ax_cx = plt.axes([0.2, 0.1, 0.6, 0.02])
ax_cy = plt.axes([0.2, 0.05, 0.6, 0.02])
s_cx = Slider(ax_cx, 'Vertex C_x', -5.0, 10.0, valinit=init_cx, color='cyan')
s_cy = Slider(ax_cy, 'Vertex C_y', 1.0, 10.0, valinit=init_cy, color='cyan')

def update(val):
    C = np.array([s_cx.val, s_cy.val])
    I, r, Ia, ra, Ib, rb, Ic, rc = get_triangle_data(A, B, C)
    
    # Update Triangle
    triangle_poly.set_data([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]])
    
    # Update Infinite Tangent Lines (extended side lines)
    ext = 20
    def get_ext_line(p1, p2):
        direction = (p2 - p1) / np.linalg.norm(p2 - p1)
        start = p1 - direction * ext
        end = p2 + direction * ext
        return [start[0], end[0]], [start[1], end[1]]
    
    lab_x, lab_y = get_ext_line(A, B)
    line_ab.set_data(lab_x, lab_y)
    lbc_x, lbc_y = get_ext_line(B, C)
    line_bc.set_data(lbc_x, lbc_y)
    lca_x, lca_y = get_ext_line(C, A)
    line_ca.set_data(lca_x, lca_y)

    # Update Circles
    incircle_plt.set_center(I); incircle_plt.set_radius(r)
    ex_a_plt.set_center(Ia); ex_a_plt.set_radius(ra)
    ex_b_plt.set_center(Ib); ex_b_plt.set_radius(rb)
    ex_c_plt.set_center(Ic); ex_c_plt.set_radius(rc)
    
    # Update Center Dots
    centers_plt.set_data([I[0], Ia[0], Ib[0], Ic[0]], [I[1], Ia[1], Ib[1], Ic[1]])
    
    # Auto-scale
    limit = max(ra, rb, rc) + 5
    ax.set_xlim(I[0]-limit, I[0]+limit)
    ax.set_ylim(I[1]-limit, I[1]+limit)
    
    fig.canvas.draw_idle()

s_cx.on_changed(update)
s_cy.on_changed(update)

update(None)
ax.legend(loc='upper right', fontsize='small')
ax.set_title("Incircle & Three Excircles (The Four Tangents)")
plt.show()