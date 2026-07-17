import tkinter as tk
import math
class TriangleVisualizationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Interactive Triangle Geometry: Circumcentre & Orthocentre")
        self.root.geometry("1100x800")
        self.root.configure(bg="#1e1e2e")  # Dark Catppuccin Mocha theme
        # Active vertex dragging state
        self.dragged_vertex = None
        self.drag_offset = (0, 0)
        # Initial coordinates for vertices A, B, C
        # Using a nice, large default triangle
        self.vertices = {
            'A': [450, 180],
            'B': [250, 550],
            'C': [700, 550]
        }
        self.handle_radius = 12
        # Create main layout
        self.setup_ui()
        # Initial calculation and drawing
        self.update_geometry()
    def setup_ui(self):
        # Header / Title Bar
        header = tk.Frame(self.root, bg="#25253a", pady=12)
        header.pack(fill=tk.X)
        
        title_label = tk.Label(
            header,
            text="INTERACTIVE TRIANGLE CENTER VISUALIZATION",
            font=("Consolas", 16, "bold"),
            fg="#cdd6f4",
            bg="#25253a"
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            header,
            text="Drag the vertices (A, B, C) to modify the triangle. Observe how the centers move outside when obtuse.",
            font=("Consolas", 10),
            fg="#a6adc8",
            bg="#25253a"
        )
        subtitle_label.pack(pady=(2, 0))
        # Main Workspace: Canvas (Left) and Control/Info Panel (Right)
        main_frame = tk.Frame(self.root, bg="#1e1e2e")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        # Left: Interactive Canvas
        self.canvas = tk.Canvas(
            main_frame,
            bg="#181825",
            highlightthickness=2,
            highlightbackground="#313244",
            bd=0
        )
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        # Bind mouse events to canvas
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        # Right: Information Display
        info_panel = tk.Frame(main_frame, width=320, bg="#1e1e2e", padx=10)
        info_panel.pack(side=tk.RIGHT, fill=tk.Y)
        info_panel.pack_propagate(False)
        # Cards for Info
        self.create_info_cards(info_panel)
    def create_info_cards(self, parent):
        # Card 1: Triangle Classification & Angles
        card_triangle = tk.LabelFrame(
            parent,
            text=" TRIANGLE PROPERTIES ",
            font=("Consolas", 11, "bold"),
            fg="#89b4fa",
            bg="#1e1e2e",
            bd=2,
            relief=tk.GROOVE,
            padx=10,
            pady=10
        )
        card_triangle.pack(fill=tk.X, pady=(0, 10))
        self.lbl_type = tk.Label(card_triangle, text="Type: --", font=("Consolas", 12, "bold"), fg="#f9e2af", bg="#1e1e2e", anchor="w")
        self.lbl_type.pack(fill=tk.X, pady=2)
        
        self.lbl_angle_a = tk.Label(card_triangle, text="Angle A: --", font=("Consolas", 10), fg="#cdd6f4", bg="#1e1e2e", anchor="w")
        self.lbl_angle_a.pack(fill=tk.X, pady=1)
        self.lbl_angle_b = tk.Label(card_triangle, text="Angle B: --", font=("Consolas", 10), fg="#cdd6f4", bg="#1e1e2e", anchor="w")
        self.lbl_angle_b.pack(fill=tk.X, pady=1)
        self.lbl_angle_c = tk.Label(card_triangle, text="Angle C: --", font=("Consolas", 10), fg="#cdd6f4", bg="#1e1e2e", anchor="w")
        self.lbl_angle_c.pack(fill=tk.X, pady=1)
        # Card 2: Circumcentre (O) Info
        card_circum = tk.LabelFrame(
            parent,
            text=" CIRCUMCENTRE (O) ",
            font=("Consolas", 11, "bold"),
            fg="#89dceb",
            bg="#1e1e2e",
            bd=2,
            relief=tk.GROOVE,
            padx=10,
            pady=10
        )
        card_circum.pack(fill=tk.X, pady=10)
        self.lbl_circum_pos = tk.Label(card_circum, text="Position: --", font=("Consolas", 11, "bold"), fg="#cdd6f4", bg="#1e1e2e", anchor="w")
        self.lbl_circum_pos.pack(fill=tk.X, pady=2)
        
        desc_circum = tk.Label(
            card_circum,
            text="Intersection of perpendicular bisectors. Center of the circle passing through all three vertices.",
            font=("Consolas", 8),
            fg="#a6adc8",
            bg="#1e1e2e",
            wraplength=270,
            justify=tk.LEFT
        )
        desc_circum.pack(fill=tk.X, pady=5)
        # Card 3: Orthocentre (H) Info
        card_ortho = tk.LabelFrame(
            parent,
            text=" ORTHOCENTRE (H) ",
            font=("Consolas", 11, "bold"),
            fg="#f38ba8",
            bg="#1e1e2e",
            bd=2,
            relief=tk.GROOVE,
            padx=10,
            pady=10
        )
        card_ortho.pack(fill=tk.X, pady=10)
        self.lbl_ortho_pos = tk.Label(card_ortho, text="Position: --", font=("Consolas", 11, "bold"), fg="#cdd6f4", bg="#1e1e2e", anchor="w")
        self.lbl_ortho_pos.pack(fill=tk.X, pady=2)
        desc_ortho = tk.Label(
            card_ortho,
            text="Intersection of altitudes (lines perpendicular to sides drawn from opposite vertices).",
            font=("Consolas", 8),
            fg="#a6adc8",
            bg="#1e1e2e",
            wraplength=270,
            justify=tk.LEFT
        )
        desc_ortho.pack(fill=tk.X, pady=5)
        # Legend Card
        card_legend = tk.LabelFrame(
            parent,
            text=" LEGEND ",
            font=("Consolas", 11, "bold"),
            fg="#a6e3a1",
            bg="#1e1e2e",
            bd=2,
            relief=tk.GROOVE,
            padx=10,
            pady=10
        )
        card_legend.pack(fill=tk.X, pady=10)
        # Add visual colored dots to legend
        self.add_legend_item(card_legend, "#89dceb", "Circumcentre (O) & Circumcircle")
        self.add_legend_item(card_legend, "#f38ba8", "Orthocentre (H) & Altitudes")
        self.add_legend_item(card_legend, "#a6e3a1", "Perpendicular Bisectors")
        self.add_legend_item(card_legend, "#fab387", "Euler Line (connects O, G, H)")
    def add_legend_item(self, parent, color, text):
        frame = tk.Frame(parent, bg="#1e1e2e")
        frame.pack(fill=tk.X, pady=2)
        dot = tk.Label(frame, text="■", font=("Consolas", 12), fg=color, bg="#1e1e2e", width=2, anchor="w")
        dot.pack(side=tk.LEFT)
        lbl = tk.Label(frame, text=text, font=("Consolas", 9), fg="#cdd6f4", bg="#1e1e2e")
        lbl.pack(side=tk.LEFT)
    # --- Mouse Event Handlers ---
    def on_button_press(self, event):
        # Check if user clicked near any vertex
        x, y = event.x, event.y
        for name, pos in self.vertices.items():
            dist = math.sqrt((x - pos[0])**2 + (y - pos[1])**2)
            if dist <= self.handle_radius + 5:
                self.dragged_vertex = name
                self.drag_offset = (x - pos[0], y - pos[1])
                break
    def on_mouse_drag(self, event):
        if self.dragged_vertex:
            # Constrain to canvas limits to prevent dragging offscreen
            canvas_w = self.canvas.winfo_width()
            canvas_h = self.canvas.winfo_height()
            
            # Bound check with 20px padding
            new_x = max(20, min(canvas_w - 20, event.x - self.drag_offset[0]))
            new_y = max(20, min(canvas_h - 20, event.y - self.drag_offset[1]))
            
            self.vertices[self.dragged_vertex] = [new_x, new_y]
            self.update_geometry()
    def on_button_release(self, event):
        self.dragged_vertex = None
    # --- Geometry & Math Computations ---
    def update_geometry(self):
        self.canvas.delete("all")
        # Get vertex positions
        ax, ay = self.vertices['A']
        bx, by = self.vertices['B']
        cx, cy = self.vertices['C']
        # 1. Compute side lengths
        a = math.sqrt((bx - cx)**2 + (by - cy)**2)
        b = math.sqrt((ax - cx)**2 + (ay - cy)**2)
        c = math.sqrt((ax - bx)**2 + (ay - by)**2)
        # Prevent division by zero if vertices are coincident or collinear
        if a == 0 or b == 0 or c == 0:
            self.draw_warning("Vertices are coincident!")
            return
        # 2. Compute angles using Law of Cosines
        try:
            ang_a_rad = math.acos(max(-1.0, min(1.0, (b**2 + c**2 - a**2) / (2 * b * c))))
            ang_b_rad = math.acos(max(-1.0, min(1.0, (a**2 + c**2 - b**2) / (2 * a * c))))
            ang_c_rad = math.acos(max(-1.0, min(1.0, (a**2 + b**2 - c**2) / (2 * a * b))))
        except ValueError:
            self.draw_warning("Collinear vertices!")
            return
        ang_a = math.degrees(ang_a_rad)
        ang_b = math.degrees(ang_b_rad)
        ang_c = math.degrees(ang_c_rad)
        # Determine if obtuse, right, or acute
        angles = [ang_a, ang_b, ang_c]
        max_angle = max(angles)
        is_obtuse = max_angle > 90.1  # tolerance for floating point
        is_right = 89.9 <= max_angle <= 90.1
        if is_obtuse:
            tri_type = "OBTUSE"
            type_color = "#f38ba8"  # Soft Red
        elif is_right:
            tri_type = "RIGHT-ANGLED"
            type_color = "#f9e2af"  # Soft Yellow
        else:
            tri_type = "ACUTE"
            type_color = "#a6e3a1"  # Soft Green
        # 3. Compute Circumcentre (O)
        # Using Cramer's rule determinant formula
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-4:
            self.draw_warning("Collinear vertices!")
            return
        ox = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
        oy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
        r = math.sqrt((ox - ax)**2 + (oy - ay)**2)  # Circumradius
        # 4. Compute Centroid (G)
        gx = (ax + bx + cx) / 3
        gy = (ay + by + cy) / 3
        # 5. Compute Orthocentre (H) using Euler Line relation: H = 3G - 2O
        hx = 3 * gx - 2 * ox
        hy = 3 * gy - 2 * oy
        # 6. Test if O and H are inside the triangle
        o_inside = self.point_in_triangle(ox, oy, ax, ay, bx, by, cx, cy)
        h_inside = self.point_in_triangle(hx, hy, ax, ay, bx, by, cx, cy)
        # --- Draw everything onto Canvas ---
        # Draw background coordinate grid (decorative)
        self.draw_grid()
        # Faint triangle polygon fill
        self.canvas.create_polygon(
            ax, ay, bx, by, cx, cy,
            fill="#313244", outline="#45475a", width=2
        )
        # Draw Perpendicular Bisectors (drawn to the circumcentre O)
        # Midpoints of AB, BC, CA
        m_ab_x, m_ab_y = (ax + bx)/2, (ay + by)/2
        m_bc_x, m_bc_y = (bx + cx)/2, (by + cy)/2
        m_ca_x, m_ca_y = (cx + ax)/2, (cy + ay)/2
        
        self.canvas.create_line(m_ab_x, m_ab_y, ox, oy, fill="#a6e3a1", dash=(4, 4), width=1.5)
        self.canvas.create_line(m_bc_x, m_bc_y, ox, oy, fill="#a6e3a1", dash=(4, 4), width=1.5)
        self.canvas.create_line(m_ca_x, m_ca_y, ox, oy, fill="#a6e3a1", dash=(4, 4), width=1.5)
        # Draw Altitudes (drawn from vertices through orthocentre H to feet of altitudes)
        # Altitude feet projections
        f_a_x, f_a_y = self.project_point_on_line(ax, ay, bx, by, cx, cy)
        f_b_x, f_b_y = self.project_point_on_line(bx, by, cx, cy, ax, ay)
        f_c_x, f_c_y = self.project_point_on_line(cx, cy, ax, ay, bx, by)
        # Draw dotted extension lines if feet lie outside segments
        self.draw_extended_side_if_needed(bx, by, cx, cy, f_a_x, f_a_y)
        self.draw_extended_side_if_needed(cx, cy, ax, ay, f_b_x, f_b_y)
        self.draw_extended_side_if_needed(ax, ay, bx, by, f_c_x, f_c_y)
        # Draw actual altitudes
        self.canvas.create_line(ax, ay, f_a_x, f_a_y, fill="#f38ba8", dash=(2, 2), width=1.5)
        self.canvas.create_line(bx, by, f_b_x, f_b_y, fill="#f38ba8", dash=(2, 2), width=1.5)
        self.canvas.create_line(cx, cy, f_c_x, f_c_y, fill="#f38ba8", dash=(2, 2), width=1.5)
        # Draw Circumcircle
        # Create bounding box for circle (clamped range to avoid math range bugs)
        if 0 < r < 10000:
            self.canvas.create_oval(
                ox - r, oy - r, ox + r, oy + r,
                outline="#89dceb", width=1.5, dash=(6, 4)
            )
        # Draw Euler Line
        self.canvas.create_line(ox, oy, hx, hy, fill="#fab387", width=2)
        # Draw Centroid G (for reference/Euler line visualization)
        self.canvas.create_oval(gx - 4, gy - 4, gx + 4, gy + 4, fill="#cdd6f4", outline="#181825")
        self.canvas.create_text(gx, gy - 12, text="G", fill="#cdd6f4", font=("Consolas", 9, "bold"))
        # Draw Circumcentre O
        color_o = "#89dceb"
        self.canvas.create_oval(ox - 6, oy - 6, ox + 6, oy + 6, fill=color_o, outline="#181825", width=1.5)
        self.canvas.create_text(ox, oy - 14, text="O", fill=color_o, font=("Consolas", 11, "bold"))
        # Draw Orthocentre H
        color_h = "#f38ba8"
        self.canvas.create_oval(hx - 6, hy - 6, hx + 6, hy + 6, fill=color_h, outline="#181825", width=1.5)
        self.canvas.create_text(hx, hy + 14, text="H", fill=color_h, font=("Consolas", 11, "bold"))
        # Draw Triangle boundary (on top of background lines)
        self.canvas.create_line(ax, ay, bx, by, fill="#cdd6f4", width=3)
        self.canvas.create_line(bx, by, cx, cy, fill="#cdd6f4", width=3)
        self.canvas.create_line(cx, cy, ax, ay, fill="#cdd6f4", width=3)
        # Draw Vertices as interactive handles
        self.draw_vertex_handle('A', ax, ay)
        self.draw_vertex_handle('B', bx, by)
        self.draw_vertex_handle('C', cx, cy)
        # --- Update Sidebar UI Labels ---
        self.lbl_type.config(text=f"Type: {tri_type}", fg=type_color)
        self.lbl_angle_a.config(text=f"Angle A: {ang_a:.1f}°")
        self.lbl_angle_b.config(text=f"Angle B: {ang_b:.1f}°")
        self.lbl_angle_c.config(text=f"Angle C: {ang_c:.1f}°")
        # Color code angle values if they are obtuse
        self.highlight_obtuse_labels(ang_a, ang_b, ang_c)
        # Update position statuses
        self.lbl_circum_pos.config(
            text=f"Position: {'INSIDE' if o_inside else 'OUTSIDE'}",
            fg="#a6e3a1" if o_inside else "#f38ba8"
        )
        self.lbl_ortho_pos.config(
            text=f"Position: {'INSIDE' if h_inside else 'OUTSIDE'}",
            fg="#a6e3a1" if h_inside else "#f38ba8"
        )
    def draw_vertex_handle(self, label, x, y):
        # Draw a beautiful hoverable/draggable vertex handle
        r = self.handle_radius
        self.canvas.create_oval(x - r, y - r, x + r, y + r, fill="#11111b", outline="#cdd6f4", width=2.5, activefill="#585b70")
        self.canvas.create_text(x, y, text=label, fill="#cdd6f4", font=("Consolas", 10, "bold"))
    def draw_grid(self):
        # Canvas grid lines for spatial reference
        w = 1200
        h = 1000
        grid_size = 50
        for x in range(0, w, grid_size):
            self.canvas.create_line(x, 0, x, h, fill="#313244", width=1)
        for y in range(0, h, grid_size):
            self.canvas.create_line(0, y, w, y, fill="#313244", width=1)
    def draw_warning(self, message):
        self.canvas.delete("all")
        self.draw_grid()
        self.canvas.create_text(400, 300, text=message, fill="#f38ba8", font=("Consolas", 16, "bold"))
        
        # Redraw vertices so user can drag back to valid positions
        for label, pos in self.vertices.items():
            self.draw_vertex_handle(label, pos[0], pos[1])
    def highlight_obtuse_labels(self, a, b, c):
        self.lbl_angle_a.config(fg="#f38ba8" if a > 90.1 else "#cdd6f4")
        self.lbl_angle_b.config(fg="#f38ba8" if b > 90.1 else "#cdd6f4")
        self.lbl_angle_c.config(fg="#f38ba8" if c > 90.1 else "#cdd6f4")
    # --- Helper Geometry Functions ---
    def point_in_triangle(self, px, py, x1, y1, x2, y2, x3, y3):
        # Barycentric or cross-product sign test
        def sign(x_a, y_a, x_b, y_b, x_c, y_c):
            return (x_a - x_c) * (y_b - y_c) - (x_b - x_c) * (y_a - y_c)
        d1 = sign(px, py, x1, y1, x2, y2)
        d2 = sign(px, py, x2, y2, x3, y3)
        d3 = sign(px, py, x3, y3, x1, y1)
        # Check if the signs are either all positive or all negative
        has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        # A point is on the boundary or inside if it doesn't have both positive and negative components.
        # Since we care about being strictly or near strictly outside/inside:
        return not (has_neg and has_pos)
    def project_point_on_line(self, px, py, lx1, ly1, lx2, ly2):
        # Projects P onto line L1-L2
        dx = lx2 - lx1
        dy = ly2 - ly1
        len_sq = dx**2 + dy**2
        if len_sq == 0:
            return lx1, ly1
        
        # Projection coefficient t
        t = ((px - lx1) * dx + (py - ly1) * dy) / len_sq
        rx = lx1 + t * dx
        ry = ly1 + t * dy
        return rx, ry
    def draw_extended_side_if_needed(self, x1, y1, x2, y2, fx, fy):
        # If the projection (fx, fy) lies outside the segment (x1,y1)-(x2,y2),
        # draw a dotted line extending the segment to the projection foot.
        
        # Calculate t along the segment
        dx = x2 - x1
        dy = y2 - y1
        len_sq = dx**2 + dy**2
        if len_sq == 0:
            return
        
        t = ((fx - x1) * dx + (fy - y1) * dy) / len_sq
        
        # If t is outside [0, 1], it is extended
        if t < 0:
            self.canvas.create_line(x1, y1, fx, fy, fill="#585b70", dash=(2, 2))
        elif t > 1:
            self.canvas.create_line(x2, y2, fx, fy, fill="#585b70", dash=(2, 2))
if __name__ == "__main__":
    root = tk.Tk()
    app = TriangleVisualizationApp(root)
    root.mainloop()
