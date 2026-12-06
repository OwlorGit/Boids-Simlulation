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
LIGHT_BLUE = (173, 216, 230)

FONT_STYLE = "Arial"
FONT_SIZE = 12

@dataclass
class Settings:
    # Values the control panel can hold
    
    num_boids: int = 250 
    num_obstacles: int = 10
    boids_speed: float = 0.5
    max_acceleration: float = 1.0
    friction: float = 0.85
    detection_limit: int = 50
    separation_force: float = 1.0
    alignment_force: float = 1.0
    cohesion_force: float = 1.0
