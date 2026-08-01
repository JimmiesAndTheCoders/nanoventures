import csv
import os
import pygame
from entities.tile import Tile

class Level:
    def __init__(self, file_path):
        self.file_path = file_path
        self.tile_size = 32
        self.bg_color = (40, 44, 52) # Dark Slate BG matching editor.py
        self.player_spawn = (64, 200)
        self.level_name = os.path.basename(file_path)
        
        self.tiles = pygame.sprite.Group()

        if not os.path.exists(file_path):
            print(f"[Level Error] File not found: {file_path}")
            return

        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".nvl":
            self._load_nvl(file_path)
        elif ext == ".csv":
            self._load_csv(file_path)

        print(f"[Level Loaded] '{self.level_name}' - {len(self.tiles)} tiles created.")

    def _load_csv(self, file_path):
        with open(file_path, mode="r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row_idx, row in enumerate(reader):
                for col_idx, tile_id in enumerate(row): 
                    if not tile_id.strip():
                        continue
                    t_id = int(tile_id.strip())
                    if t_id > 0:
                        x = col_idx * self.tile_size
                        y = row_idx * self.tile_size
                        self.tiles.add(Tile(x, y, self.tile_size, t_id))

    def _load_nvl(self, file_path):
        with open(file_path, mode="r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip() and not l.strip().startswith("#")]

        current_section = None
        has_sections = any(l.startswith("[") and l.endswith("]") for l in lines)
        map_grid = []

        if has_sections:
            for line in lines:
                if line.startswith("[") and line.endswith("]"):
                    current_section = line[1:-1].strip().upper()
                    continue

                if current_section == "METADATA" and "=" in line:
                    key, val = line.split("=", 1)
                    key, val = key.strip().lower(), val.strip()
                    if key == "name": self.level_name = val
                    elif key == "tile_size": self.tile_size = int(val)
                    elif key == "bg_color": self.bg_color = tuple(map(int, val.split(",")))
                    elif key == "player_spawn": self.player_spawn = tuple(map(int, val.split(",")))

                elif current_section == "TILES":
                    delimiter = "," if "," in line else None
                    row = [int(cell.strip()) for cell in line.split(delimiter) if cell.strip()]
                    if row: map_grid.append(row)
        else:
            for line in lines:
                delimiter = "," if "," in line else None
                row = [int(cell.strip()) for cell in line.split(delimiter) if cell.strip()]
                if row: map_grid.append(row)

        for row_idx, row in enumerate(map_grid):
            for col_idx, tile_id in enumerate(row):
                if tile_id > 0:
                    x = col_idx * self.tile_size
                    y = row_idx * self.tile_size
                    self.tiles.add(Tile(x, y, self.tile_size, tile_id))
                    