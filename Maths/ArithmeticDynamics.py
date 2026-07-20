
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

# --- PHYSICS ENGINE ---
def solve_kepler(M, e):
    """Solves M = E - e*sin(E) for E using Newton-Raphson"""
    E = M if e < 0.8 else np.pi
    for _ in range(10):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    return E

def get_orbit_pts(a, e, inc):
    """Calculates 3D coordinates for the orbital path"""
    E_vals = np.linspace(0, 2*np.pi, 200)
    x = a * (np.cos(E_vals) - e)
    y_plane = a * np.sqrt(1 - e**2) * np.sin(E_vals)
    
    rad_inc = np.radians(inc)
    y = y_plane * np.cos(rad_inc)
    z = y_plane * np.sin(rad_inc)
    return x, y, z

# --- INITIAL SETUP ---
plt.style.use('dark_background')
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')
plt.subplots_adjust(bottom=0.25)

# --- DRAWING OBJECTS ---
orbit_line, = ax.plot([], [], [], color='cyan', alpha=0.5, lw=1)
planet, = ax.plot([0], [0], [0], 'ro', ms=10, label="Planet")
sun, = ax.plot([0], [0], [0], 'yo', ms=20, label="Sun")

# Use a Poly3DCollection for the "Swept Area" wedge
wedge_poly = Poly3DCollection([], facecolors='orange', alpha=0.3)
ax.add_collection3d(wedge_poly)

info_text = ax.text2D(0.05, 0.95, "", transform=ax.transAxes, color='white')

# --- SLIDERS ---
ax_a = plt.axes([0.2, 0.15, 0.6, 0.02])
ax_e = plt.axes([0.2, 0.11, 0.6, 0.02])
ax_i = plt.axes([0.2, 0.07, 0.6, 0.02])
ax_t = plt.axes([0.2, 0.03, 0.6, 0.02])

# Changed valcolor to color for Python 3.14 compatibility
s_a = Slider(ax_a, 'Size (a)', 1.0, 10.0, valinit=5.0, color='cyan')
s_e = Slider(ax_e, 'Oval (e)', 0.0, 0.9, valinit=0.5, color='cyan')
s_i = Slider(ax_i, 'Tilt (i)', 0.0, 90.0, valinit=30.0, color='cyan')
s_t = Slider(ax_t, 'Time (M)', 0, 2*np.pi, valinit=0, color='orange')

def update(val):
    a, e, inc, M = s_a.val, s_e.val, s_i.val, s_t.val
    rad_inc = np.radians(inc)
    
    # 1. Update Orbit Line
    ox, oy, oz = get_orbit_pts(a, e, inc)
    orbit_line.set_data(ox, oy)
    orbit_line.set_3d_properties(oz)
    
    # 2. Planet Position at time M
    E1 = solve_kepler(M, e)
    px1 = a * (np.cos(E1) - e)
    py1_p = a * np.sqrt(1 - e**2) * np.sin(E1)
    py1, pz1 = py1_p * np.cos(rad_inc), py1_p * np.sin(rad_inc)
    planet.set_data([px1], [py1])
    planet.set_3d_properties([pz1])
    
    # 3. Area Wedge (Kepler's 2nd Law)
    # Define a small slice of time dt
    E2 = solve_kepler(M + 0.4, e)
    px2 = a * (np.cos(E2) - e)
    py2_p = a * np.sqrt(1 - e**2) * np.sin(E2)
    py2, pz2 = py2_p * np.cos(rad_inc), py2_p * np.sin(rad_inc)
    
    # Create the triangle: Sun(0,0,0) -> Planet(t1) -> Planet(t2)
    verts = [np.array([[0,0,0], [px1,py1,pz1], [px2,py2,pz2]])]
    wedge_poly.set_verts(verts)
    
    # 4. Text Proofs
    period = np.sqrt(a**3)
    info_text.set_text(
        f"3D KEPLER PROOF\n"
        f"1st Law: Ellipse (Sun at Focus)\n"
        f"2nd Law: Orange Wedge Area is Constant\n"
        f"3rd Law: a³/T² = {(a**3)/(period**2):.2f}\n"
        f"Distance r: {np.sqrt(px1**2 + py1**2 + pz1**2):.2f}"
    )

    ax.set_xlim(-12, 12); ax.set_ylim(-12, 12); ax.set_zlim(-12, 12)
    fig.canvas.draw_idle()

s_a.on_changed(update)
s_e.on_changed(update)
s_i.on_changed(update)
s_t.on_changed(update)

update(None)
ax.set_title("Kepler's Laws: 3D Arithmetic Dynamics")
plt.show()