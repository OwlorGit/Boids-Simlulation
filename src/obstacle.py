import pygame
import random
from pygame import Vector2
from src.config import HEIGHT, WIDTH, Settings


"""
Incoperate other objects if necssary 
"""

class Obstacle:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.radius = random.uniform(10, 50)
        self.pos = Vector2(random.uniform(0, WIDTH), random.uniform(0, HEIGHT))

    def draw(self, screen, color):
        pygame.draw.circle(screen, color, self.pos, self.radius)