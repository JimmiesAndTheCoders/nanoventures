import os
import sys

# Ensure parent path is in sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pygame
import csv

pygame.init()

# ----------------------------
# CONFIG & LAYOUT CONSTANTS
# ----------------------------
GRID_COLS = 25
GRID_ROWS = 18
TILE_SIZE = 32

NAVBAR_HEIGHT = 32
STATUSBAR_HEIGHT = 24
SIDEBAR_WIDTH = 200

CANVAS_WIDTH = GRID_COLS * TILE_SIZE   # 800
CANVAS_HEIGHT = GRID_ROWS * TILE_SIZE  # 576

SCREEN_WIDTH = CANVAS_WIDTH + SIDEBAR_WIDTH  # 1000
SCREEN_HEIGHT = CANVAS_HEIGHT + NAVBAR_HEIGHT + STATUSBAR_HEIGHT # 632

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Nanoventures Level Editor Devlog 2")

clock = pygame.time.Clock()

# Color Palette
COLOR_BG = (30, 33, 40)
COLOR_CANVAS_BG = (40, 44, 52)
COLOR_GRID = (55, 60, 70)
COLOR_NAVBAR = (20, 22, 26)
COLOR_SIDEBAR = (25, 28, 34)
COLOR_STATUSBAR = (18, 20, 24)
COLOR_WHITE = (255, 255, 255)
COLOR_HIGHLIGHT = (50, 150, 250)
COLOR_TEXT = (200, 205, 215)
COLOR_YELLOW = (255, 215, 0)

# Tile Mapping
TILE_TYPES = {
    0: {"name": "Eraser / Air", "color": (40, 44, 52), "cat": "Tool"},
    1: {"name": "Grass Block", "color": (34, 139, 34), "cat": "Terrain"},
    2: {"name": "Wood Platform", "color": (160, 82, 45), "cat": "Terrain"},
    3: {"name": "Stone Brick", "color": (120, 125, 135), "cat": "Terrain"},
    4: {"name": "Coin", "color": (255, 215, 0), "cat": "Object"},
    5: {"name": "Spike Hazard", "color": (220, 20, 60), "cat": "Hazard"},
    6: {"name": "Goal Flag", "color": (50, 205, 50), "cat": "Object"},
    7: {"name": "Enemy Spawn", "color": (148, 0, 211), "cat": "Entity"},
    "P": {"name": "Player Spawn", "color": (34, 175, 245), "cat": "Entity"}
}

# ----------------------------
# EDITOR STATE
# ----------------------------
grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
player_spawn = [64, 200]
current_tile = 1          # Active tile ID or 'P'
draw_mode = "BRUSH"       # "BRUSH", "BOX", "BUCKET"
show_grid = True
playtest_mode = False

# Undo History
undo_stack = []

# Navbar Menu Dropdown States
active_menu = None # "FILE", "EDIT", "TOOLS" or None
status_msg = "Ready. Left-Click: Draw | Right-Click Drag: Erase | F5: Playtest"

font_menu = pygame.font.Font(None, 20)
font_ui = pygame.font.Font(None, 18)
font_title = pygame.font.Font(None, 22)

# ----------------------------
# HELPER FUNCTIONS & TOOLS
# ----------------------------
def push_undo():
    if len(undo_stack) > 25:
        undo_stack.pop(0)
    grid_copy = [row[:] for row in grid]
    undo_stack.append((grid_copy, player_spawn[:]))

def undo():
    global grid, player_spawn
    if undo_stack:
        prev_grid, prev_spawn = undo_stack.pop()
        grid = [row[:] for row in prev_grid]
        player_spawn = prev_spawn[:]

def set_status(msg):
    global status_msg
    status_msg = msg

def flood_fill(start_r, start_c, fill_val):
    target_val = grid[start_r][start_c]
    if target_val == fill_val:
        return
    
    queue = [(start_r, start_c)]
    grid[start_r][start_c] = fill_val

    while queue:
        r, c = queue.pop(0)
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_ROWS and 0 <= nc < GRID_COLS:
                if grid[nr][nc] == target_val:
                    grid[nr][nc] = fill_val
                    queue.append((nr, nc))

def save_nvl():
    os.makedirs("assets/levels", exist_ok=True)
    path = "assets/levels/level1.nvl"
    with open(path, "w", encoding="utf-8") as f:
        f.write("[METADATA]\n")
        f.write("name=Dev Level 2\n")
        f.write(f"tile_size={TILE_SIZE}\n")
        f.write("bg_color=40,44,52\n")
        f.write(f"player_spawn={player_spawn[0]},{player_spawn[1]}\n\n")
        f.write("[TILES]\n")
        for row in grid:
            f.write(",".join(map(str, row)) + "\n")
    set_status(f"Saved NVL file to '{path}'")

def export_csv():
    os.makedirs("assets/levels", exist_ok=True)
    path = "assets/levels/level1.csv"
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(grid)
    set_status(f"Exported CSV file to '{path}'")

def load_nvl():
    global grid, player_spawn
    path = "assets/levels/level1.nvl"
    if not os.path.exists(path):
        set_status(f"File not found: {path}")
        return

    grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
    with open(path, "r", encoding="utf-8") as f:
        lines = [l.strip() for l in f if l.strip()]

    section = None
    r_idx = 0
    for line in lines:
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].upper()
            continue
        if section == "METADATA" and "player_spawn=" in line:
            vals = line.split("=")[1].split(",")
            player_spawn = [int(vals[0]), int(vals[1])]
        elif section == "TILES" and r_idx < GRID_ROWS:
            vals = [int(c.strip()) for c in line.split(",") if c.strip()]
            for c_idx in range(min(len(vals), GRID_COLS)):
                grid[r_idx][c_idx] = vals[c_idx]
            r_idx += 1
    set_status(f"Loaded '{path}' successfully!")

load_nvl()

# ----------------------------
# IN-EDITOR PLAYTESTER
# ----------------------------
class Playtester:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 28, 56)
        self.vx = 0
        self.vy = 0
        self.speed = 5
        self.gravity = 0.8
        self.jump_force = -13
        self.on_ground = False

    def update(self):
        keys = pygame.key.get_pressed()
        self.vx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.speed
        if (keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE]) and self.on_ground:
            self.vy = self.jump_force
            self.on_ground = False

        # X Collisions
        self.rect.x += self.vx
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                if grid[r][c] in [1, 2, 3]: # Solid tiles
                    t_rect = pygame.Rect(c * TILE_SIZE, r * TILE_SIZE + NAVBAR_HEIGHT, TILE_SIZE, TILE_SIZE)
                    if self.rect.colliderect(t_rect):
                        if self.vx > 0: self.rect.right = t_rect.left
                        elif self.vx < 0: self.rect.left = t_rect.right

        # Y Collisions
        self.vy += self.gravity
        self.rect.y += self.vy
        self.on_ground = False
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                if grid[r][c] in [1, 2, 3]:
                    t_rect = pygame.Rect(c * TILE_SIZE, r * TILE_SIZE + NAVBAR_HEIGHT, TILE_SIZE, TILE_SIZE)
                    if self.rect.colliderect(t_rect):
                        if self.vy >= 0:
                            self.rect.bottom = t_rect.top
                            self.vy = 0
                            self.on_ground = True
                        elif self.vy < 0:
                            self.rect.top = t_rect.bottom
                            self.vy = 0

playtest_player = None
box_start = None

# ----------------------------
# MAIN GAME LOOP
# ----------------------------
running = True
is_drawing = False
is_erasing = False

while running:
    mouse_x, mouse_y = pygame.mouse.get_pos()
    
    # Grid coordinate calculations (relative to canvas viewport)
    canvas_x = mouse_x
    canvas_y = mouse_y - NAVBAR_HEIGHT
    
    in_canvas = (0 <= canvas_x < CANVAS_WIDTH) and (0 <= canvas_y < CANVAS_HEIGHT)
    grid_c = max(0, min(canvas_x // TILE_SIZE, GRID_COLS - 1))
    grid_r = max(0, min(canvas_y // TILE_SIZE, GRID_ROWS - 1))

    # Event Processing
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F5:
                playtest_mode = not playtest_mode
                if playtest_mode:
                    playtest_player = Playtester(player_spawn[0], player_spawn[1] + NAVBAR_HEIGHT)
                    set_status("PLAYTEST MODE ACTIVE (Press F5 or ESC to Exit)")
                else:
                    set_status("Editor Active")
            elif event.key == pygame.K_ESCAPE and playtest_mode:
                playtest_mode = False

            if not playtest_mode:
                if event.key == pygame.K_s:
                    save_nvl()
                elif event.key == pygame.K_e:
                    export_csv()
                elif event.key == pygame.K_l:
                    load_nvl()
                elif event.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    undo()
                    set_status("Undo Performed")
                elif event.key == pygame.K_b:
                    draw_mode = "BOX" if draw_mode == "BRUSH" else "BRUSH"
                    set_status(f"Tool Mode: {draw_mode}")
                elif event.key == pygame.K_f:
                    draw_mode = "BUCKET"
                    set_status("Tool Mode: BUCKET FILL")
                elif event.key == pygame.K_g:
                    show_grid = not show_grid

        elif event.type == pygame.MOUSEBUTTONDOWN and not playtest_mode:
            # Check Navbar Clicks
            if mouse_y < NAVBAR_HEIGHT:
                if 10 <= mouse_x <= 50:
                    active_menu = "FILE" if active_menu != "FILE" else None
                elif 60 <= mouse_x <= 100:
                    active_menu = "EDIT" if active_menu != "EDIT" else None
                elif 110 <= mouse_x <= 160:
                    active_menu = "TOOLS" if active_menu != "TOOLS" else None
                elif SCREEN_WIDTH - 110 <= mouse_x <= SCREEN_WIDTH - 10:
                    playtest_mode = True
                    playtest_player = Playtester(player_spawn[0], player_spawn[1] + NAVBAR_HEIGHT)

            # Check Navbar Dropdown Clicks
            elif active_menu and mouse_y < NAVBAR_HEIGHT + 150 and mouse_x < 180:
                dropdown_y = (mouse_y - NAVBAR_HEIGHT) // 28
                if active_menu == "FILE":
                    if dropdown_y == 0: # New
                        push_undo()
                        grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
                        set_status("Created New Level")
                    elif dropdown_y == 1: load_nvl()
                    elif dropdown_y == 2: save_nvl()
                    elif dropdown_y == 3: export_csv()
                    elif dropdown_y == 4: running = False
                elif active_menu == "EDIT":
                    if dropdown_y == 0: undo()
                    elif dropdown_y == 1:
                        push_undo()
                        grid = [[0 for _ in range(GRID_COLS)] for _ in range(GRID_ROWS)]
                elif active_menu == "TOOLS":
                    if dropdown_y == 0: draw_mode = "BRUSH"
                    elif dropdown_y == 1: draw_mode = "BOX"
                    elif dropdown_y == 2: draw_mode = "BUCKET"
                active_menu = None

            # Check Canvas Clicks
            elif in_canvas:
                active_menu = None
                push_undo()

                if event.button == 1: # Left Click
                    if draw_mode == "BRUSH":
                        is_drawing = True
                        if current_tile == "P":
                            player_spawn = [grid_c * TILE_SIZE, grid_r * TILE_SIZE]
                        else:
                            grid[grid_r][grid_c] = current_tile
                    elif draw_mode == "BOX":
                        box_start = (grid_c, grid_r)
                    elif draw_mode == "BUCKET":
                        if current_tile != "P":
                            flood_fill(grid_r, grid_c, current_tile)
                            set_status("Flood Fill Executed")

                elif event.button == 2: # Middle Click Eyedropper
                    current_tile = grid[grid_r][grid_c]
                    set_status(f"Picked: {TILE_TYPES.get(current_tile, {}).get('name', 'Tile')}")

                elif event.button == 3: # Right Click Erase
                    is_erasing = True
                    grid[grid_r][grid_c] = 0

            # Check Sidebar Clicks
            elif mouse_x >= CANVAS_WIDTH:
                active_menu = None
                # Check tool & palette selection in sidebar
                sb_y = mouse_y - NAVBAR_HEIGHT
                if 40 <= sb_y <= 80: # Tool Mode selector
                    if mouse_x < CANVAS_WIDTH + 60: draw_mode = "BRUSH"
                    elif mouse_x < CANVAS_WIDTH + 120: draw_mode = "BOX"
                    else: draw_mode = "BUCKET"
                elif sb_y > 100:
                    item_idx = (sb_y - 110) // 36
                    keys = list(TILE_TYPES.keys())
                    if 0 <= item_idx < len(keys):
                        current_tile = keys[item_idx]
                        set_status(f"Selected: {TILE_TYPES[current_tile]['name']}")

        elif event.type == pygame.MOUSEBUTTONUP and not playtest_mode:
            if event.button == 1:
                is_drawing = False
                if draw_mode == "BOX" and box_start and in_canvas:
                    sc, sr = box_start
                    min_c, max_c = min(sc, grid_c), max(sc, grid_c)
                    min_r, max_r = min(sr, grid_r), max(sr, grid_r)
                    fill_id = current_tile if current_tile != "P" else 0
                    for r in range(min_r, max_r + 1):
                        for c in range(min_c, max_c + 1):
                            grid[r][c] = fill_id
                    box_start = None

            elif event.button == 3:
                is_erasing = False

    # Continuous Drag Drawing / Erasing
    if not playtest_mode and in_canvas:
        if is_drawing and draw_mode == "BRUSH" and current_tile != "P":
            grid[grid_r][grid_c] = current_tile
        elif is_erasing: # Continuous Right-Click Erase
            grid[grid_r][grid_c] = 0

    # ----------------------------
    # RENDERING ENGINE
    # ----------------------------
    screen.fill(COLOR_BG)

    # 1. Render Canvas Area
    canvas_rect = pygame.Rect(0, NAVBAR_HEIGHT, CANVAS_WIDTH, CANVAS_HEIGHT)
    pygame.draw.rect(screen, COLOR_CANVAS_BG, canvas_rect)

    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            t_id = grid[r][c]
            r_x = c * TILE_SIZE
            r_y = r * TILE_SIZE + NAVBAR_HEIGHT
            tile_rect = pygame.Rect(r_x, r_y, TILE_SIZE, TILE_SIZE)

            if t_id in TILE_TYPES and t_id > 0:
                pygame.draw.rect(screen, TILE_TYPES[t_id]["color"], tile_rect)
                if t_id == 4: # Coin
                    pygame.draw.circle(screen, (255, 255, 200), tile_rect.center, 8)
                elif t_id == 5: # Spike
                    pygame.draw.polygon(screen, (255, 100, 100), [tile_rect.bottomleft, tile_rect.midtop, tile_rect.bottomright])

            if show_grid:
                pygame.draw.rect(screen, COLOR_GRID, tile_rect, 1)

    # Box Preview
    if draw_mode == "BOX" and box_start and in_canvas:
        sc, sr = box_start
        min_c, max_c = min(sc, grid_c), max(sc, grid_c)
        min_r, max_r = min(sr, grid_r), max(sr, grid_r)
        box_p_rect = pygame.Rect(min_c * TILE_SIZE, min_r * TILE_SIZE + NAVBAR_HEIGHT, (max_c - min_c + 1) * TILE_SIZE, (max_r - min_r + 1) * TILE_SIZE)
        pygame.draw.rect(screen, COLOR_WHITE, box_p_rect, 2)

    # Player Spawn Indicator
    p_rect = pygame.Rect(player_spawn[0], player_spawn[1] + NAVBAR_HEIGHT, TILE_SIZE, TILE_SIZE * 2)
    pygame.draw.rect(screen, (34, 175, 245), p_rect, 2)
    screen.blit(font_ui.render("P", True, (34, 175, 245)), (player_spawn[0] + 10, player_spawn[1] + NAVBAR_HEIGHT + 10))

    # Playtester Active Render
    if playtest_mode and playtest_player:
        playtest_player.update()
        pygame.draw.rect(screen, (34, 175, 245), playtest_player.rect)

    # 2. Render Sidebar
    sidebar_rect = pygame.Rect(CANVAS_WIDTH, NAVBAR_HEIGHT, SIDEBAR_WIDTH, CANVAS_HEIGHT)
    pygame.draw.rect(screen, COLOR_SIDEBAR, sidebar_rect)
    pygame.draw.line(screen, COLOR_NAVBAR, (CANVAS_WIDTH, NAVBAR_HEIGHT), (CANVAS_WIDTH, NAVBAR_HEIGHT + CANVAS_HEIGHT), 2)

    screen.blit(font_title.render("TOOLS & PALETTE", True, COLOR_WHITE), (CANVAS_WIDTH + 15, NAVBAR_HEIGHT + 12))

    # Draw Mode Buttons
    modes = [("Brush", "BRUSH"), ("Box", "BOX"), ("Fill", "BUCKET")]
    for idx, (m_lbl, m_val) in enumerate(modes):
        b_x = CANVAS_WIDTH + 10 + idx * 60
        b_rect = pygame.Rect(b_x, NAVBAR_HEIGHT + 40, 54, 26)
        b_col = COLOR_HIGHLIGHT if draw_mode == m_val else (40, 44, 52)
        pygame.draw.rect(screen, b_col, b_rect)
        pygame.draw.rect(screen, COLOR_GRID, b_rect, 1)
        screen.blit(font_ui.render(m_lbl, True, COLOR_WHITE), (b_x + 8, NAVBAR_HEIGHT + 46))

    # Sidebar Palette Items
    for idx, (k, t_info) in enumerate(TILE_TYPES.items()):
        i_y = NAVBAR_HEIGHT + 110 + idx * 36
        i_rect = pygame.Rect(CANVAS_WIDTH + 12, i_y, 24, 24)
        pygame.draw.rect(screen, t_info["color"], i_rect)

        if current_tile == k:
            pygame.draw.rect(screen, COLOR_WHITE, i_rect, 2)

        lbl = font_ui.render(f"{k}: {t_info['name']}", True, COLOR_WHITE if current_tile == k else COLOR_TEXT)
        screen.blit(lbl, (CANVAS_WIDTH + 44, i_y + 4))

    # 3. Render Top Navbar
    navbar_rect = pygame.Rect(0, 0, SCREEN_WIDTH, NAVBAR_HEIGHT)
    pygame.draw.rect(screen, COLOR_NAVBAR, navbar_rect)

    menus = [("File", 10), ("Edit", 60), ("Tools", 110)]
    for m_label, m_x in menus:
        txt_col = COLOR_YELLOW if active_menu == m_label.upper() else COLOR_WHITE
        screen.blit(font_menu.render(m_label, True, txt_col), (m_x, 8))

    # Playtest Navbar Button
    play_btn = pygame.Rect(SCREEN_WIDTH - 110, 4, 100, 24)
    pygame.draw.rect(screen, (40, 160, 70) if not playtest_mode else (200, 60, 60), play_btn)
    p_txt = "Play (F5)" if not playtest_mode else "Stop (F5)"
    screen.blit(font_ui.render(p_txt, True, COLOR_WHITE), (SCREEN_WIDTH - 95, 8))

    # Render Active Menu Dropdown
    if active_menu:
        dd_rect = pygame.Rect(10, NAVBAR_HEIGHT, 140, 140)
        pygame.draw.rect(screen, COLOR_NAVBAR, dd_rect)
        pygame.draw.rect(screen, COLOR_GRID, dd_rect, 1)

        dd_items = []
        if active_menu == "FILE": dd_items = ["New Level", "Load (.nvl)", "Save (.nvl)", "Export (.csv)", "Exit"]
        elif active_menu == "EDIT": dd_items = ["Undo (Ctrl+Z)", "Clear Grid"]
        elif active_menu == "TOOLS": dd_items = ["Brush Tool", "Box Fill Tool", "Bucket Fill Tool"]

        for idx, item_str in enumerate(dd_items):
            i_lbl = font_ui.render(item_str, True, COLOR_WHITE)
            screen.blit(i_lbl, (18, NAVBAR_HEIGHT + 8 + idx * 26))

    # 4. Render Bottom Statusbar
    statusbar_rect = pygame.Rect(0, SCREEN_HEIGHT - STATUSBAR_HEIGHT, SCREEN_WIDTH, STATUSBAR_HEIGHT)
    pygame.draw.rect(screen, COLOR_STATUSBAR, statusbar_rect)

    coord_str = f"Cell: ({grid_c}, {grid_r}) | Pos: ({mouse_x}, {mouse_y})" if in_canvas else "Pointer: Off-Canvas"
    screen.blit(font_ui.render(coord_str, True, COLOR_TEXT), (10, SCREEN_HEIGHT - 18))
    screen.blit(font_ui.render(status_msg, True, COLOR_YELLOW if playtest_mode else COLOR_TEXT), (320, SCREEN_HEIGHT - 18))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
