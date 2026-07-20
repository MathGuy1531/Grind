
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

def get_geom(A, B, C):
    # Side lengths
    a = np.linalg.norm(C - B)
    b = np.linalg.norm(C - A)
    c = np.linalg.norm(B - A)
    s = (a + b + c) / 2
    area = np.sqrt(s * (s - a) * (s - b) * (s - c))
    
    # --- 1. CIRCUMCENTER (O) & RADIUS (R) ---
    D = 2 * (A[0]*(B[1]-C[1]) + B[0]*(C[1]-A[1]) + C[0]*(A[1]-B[1]))
    ux = ((A[0]**2+A[1]**2)*(B[1]-C[1]) + (B[0]**2+B[1]**2)*(C[1]-A[1]) + (C[0]**2+C[1]**2)*(A[1]-B[1])) / D
    uy = ((A[0]**2+A[1]**2)*(C[0]-B[0]) + (B[0]**2+B[1]**2)*(A[0]-C[0]) + (C[0]**2+C[1]**2)*(B[0]-A[0])) / D
    O = np.array([ux, uy])
    R = (a * b * c) / (4 * area)

    # --- 2. ORTHOCENTER (H) ---
    # Property: H = A + B + C - 2O (for origin-centered, but we use vector sum)
    H = A + B + C - 2*(O - np.array([0,0])) # General formula relative to origin
    # More robust H:
    def get_h(p1, p2, p3):
        # Slope of p2-p3
        if p3[0] == p2[0]: return np.array([p1[0], p2[1]])
        m = (p3[1]-p2[1])/(p3[0]-p2[0])
        perp_m = -1/m if m != 0 else 1e9
        # Altitude from p1: y - p1[1] = perp_m(x - p1[0])
        return perp_m
    
    # --- 3. NINE-POINT CENTER (N) & RADIUS (Rn) ---
    # N is the midpoint of OH (Euler Line)
    # Re-calculating H properly for the visual
    ma = (C[1]-B[1])/(C[0]-B[0]) if C[0]!=B[0] else 1e9
    mb = (C[1]-A[1])/(C[0]-A[0]) if C[0]!=A[0] else 1e9
    h_x = A[0] if C[0]==B[0] else (ma*mb*A[1] + ma*(B[0]+C[0]) - mb*(A[0]+C[0]) + C[1]-A[1])/(ma-mb) # Simplified intersection
    # Let's use the Euler Line property: N = (O + H)/2. Since Rn = R/2:
    Rn = R / 2
    # The Nine point center is the midpoint between Circumcenter and Orthocenter
    # For simplicity in this interactive, we calculate N directly as the midpoint of H and O.
    # H = 3G - 2O where G is centroid
    G = (A + B + C) / 3
    H = 3*G - 2*O
    N = (O + H) / 2
    
    # --- 4. INCENTER & EXCENTERS ---
    I = (a*A + b*B + c*C)/(a+b+c)
    r = area/s
    Ia = (-a*A + b*B + c*C)/(-a+b+c)
    ra = area/(s-a)
    
    return O, R, H, N, Rn, I, r, Ia, ra

# --- UI SETUP ---
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(10, 10))
plt.subplots_adjust(bottom=0.2)
ax.set_aspect('equal')

A, B = np.array([0, 0]), np.array([6, 0])
s_cx = Slider(plt.axes([0.2, 0.1, 0.6, 0.02]), 'Vertex Cx', -5.0, 10.0, valinit=2.0, color='cyan')
s_cy = Slider(plt.axes([0.2, 0.05, 0.6, 0.02]), 'Vertex Cy', 1.0, 10.0, valinit=5.0, color='cyan')

# Visual elements
tri, = ax.plot([], [], 'w', lw=2)
inc_p = plt.Circle((0,0), 0, color='lime', fill=False, label="Incircle")
npc_p = plt.Circle((0,0), 0, color='white', fill=False, lw=2, ls='--', label="9-Point Circle")
exa_p = plt.Circle((0,0), 0, color='red', fill=False, label="Excircle A")
ax.add_patch(inc_p); ax.add_patch(npc_p); ax.add_patch(exa_p)
dots, = ax.plot([], [], 'yo', ms=4)

def update(val):
    C = np.array([s_cx.val, s_cy.val])
    O, R, H, N, Rn, I, r, Ia, ra = get_geom(A, B, C)
    
    tri.set_data([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]])
    inc_p.set_center(I); inc_p.set_radius(r)
    npc_p.set_center(N); npc_p.set_radius(Rn)
    exa_p.set_center(Ia); exa_p.set_radius(ra)
    
    # Points on Nine Point Circle
    Mab, Mbc, Mca = (A+B)/2, (B+C)/2, (C+A)/2
    dots.set_data([Mab[0], Mbc[0], Mca[0]], [Mab[1], Mbc[1], Mca[1]])
    
    limit = ra + 5
    ax.set_xlim(N[0]-limit, N[0]+limit); ax.set_ylim(N[1]-limit, N[1]+limit)
    fig.canvas.draw_idle()

s_cx.on_changed(update); s_cy.on_changed(update)
update(None)
ax.legend(loc='upper right')
plt.show()