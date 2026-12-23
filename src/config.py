from dataclasses import dataclass

# Dimensions
WIDTH, HEIGHT = 1240, 500

# Grid (detection can span more than one cell, so it is sized independently)
CELL_SIZE = 50
CELL_BORDER = 1

# Displays
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DEEP_SLATE_GREY = (48, 50, 52)

LONELY_BLUE = (79, 70, 229)
CROWDED_ORANGE = (249, 115, 22)


FONT_STYLE = "Arial"
FONT_SIZE = 12

@dataclass
class Settings:
    # Values the control panel can hold
    num_boids: int = 250 
    num_obstacles: int = 10
    max_speed: float = 3.0
    max_steering: float = 0.15
    detection_limit: int = 50
    separation_force: float = 1.5
    alignment_force: float = 1.5
    cohesion_force: float = 1.0
