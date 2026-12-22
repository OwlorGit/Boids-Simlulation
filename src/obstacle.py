import pygame
import random
from pygame import Vector2
from src.config import HEIGHT, WIDTH, Settings


class Obstacle:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.radius = random.uniform(10, 50)
        self.pos = Vector2(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))

    def draw(self, screen, color):
        pygame.draw.circle(screen, color, self.pos, self.radius) 

    # def locate_in_grid(self, grid):
    #     cell_x = int(self.pos.x // CELL_SIZE) % grid.num_rows
    #     cell_y = int(self.pos.y // CELL_SIZE) % grid.num_cols

    #     if (cell_x, cell_y) not in grid.cells:
    #         grid.cells[(cell_x, cell_y)] = []

    #     grid.cells[(cell_x, cell_y)].append(self)
    #     return cell_x, cell_y