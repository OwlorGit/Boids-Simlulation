import math
import pygame
from src.config import (
    WIDTH,
    HEIGHT,
    CELL_SIZE,
    CELL_BORDER,
    DEEP_SLATE_GREY,
    Settings
)


class SpatialGrid:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.num_rows = int(WIDTH / CELL_SIZE) 
        self.num_cols = int(HEIGHT / CELL_SIZE)
        self.cells = {}

    def reset(self):
        self.cells.clear()

    def draw(self, screen):
        for row in range(self.num_rows):
            for col in range(self.num_cols):
                x = row * CELL_SIZE
                y = col * CELL_SIZE
                rect = (x, y, CELL_SIZE, CELL_SIZE) 
                pygame.draw.rect(screen, DEEP_SLATE_GREY, rect, CELL_BORDER)

    def surrounding_boids(self, cell_x, cell_y):
        # The detection slider can reach beyond a single cell, so widen the
        # search ring when needed instead of always checking a fixed 3x3 block.
        ring = max(1, math.ceil(self.settings.detection_limit / CELL_SIZE))
        ring_x = min(ring, self.num_rows // 2)
        ring_y = min(ring, self.num_cols // 2)

        surrounding_boids = []
        for x_offset in range(-ring_x, ring_x + 1):
            for y_offset in range(-ring_y, ring_y + 1):
                surrounding_cell_x = (cell_x + x_offset) % self.num_rows
                surrounding_cell_y = (cell_y + y_offset) % self.num_cols

                if (surrounding_cell_x, surrounding_cell_y) in self.cells:
                    surrounding_boids.extend(
                        self.cells[(surrounding_cell_x, surrounding_cell_y)]
                    )

        return surrounding_boids
