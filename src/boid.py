import pygame
import random
from pygame.math import Vector2 
from src.config import (
    WIDTH, 
    HEIGHT, 
    CELL_SIZE, 
    FRICTION,
    MAX_ACCELERATION, 
    BOIDS_SPEED, 
    SEPARATION_FORCE, 
    ALIGNMENT_FORCE, 
    COHESION_FORCE, 
    DETECTION_LIMIT
)

class Boid:
    def __init__(self):
        self.radius = 1
        self.border = 1
        self.v = 4
        self.b = 5
        self.vel = Vector2(0, 0)
        self.accel = Vector2(0, 0)

        self.pos = Vector2(random.randint(self.radius, WIDTH - self.radius),
                        random.randint(self.radius, HEIGHT - self.radius))
        
        while self.accel == Vector2(0, 0):
            self.accel = Vector2(random.choice([-1, 0, 1]), random.choice([-1, 0, 1]))
            if self.accel.length() > 0:
                self.accel.normalize_ip()

    def rotate(self):
        point1 = Vector2(self.pos.x + 2 * self.v, self.pos.y)
        point2 = Vector2(self.pos.x - self.v, self.pos.y - self.b)
        point3 = Vector2(self.pos.x - self.v, self.pos.y + self.b)
        self.points = [point1, point2, point3] 

        if self.accel.length() > 0:
            direction = self.accel.normalize()
        else:
            direction = Vector2(0, 0)

        rotated_points = []
        for p in self.points:
            center_x = p[0] - self.pos.x
            center_y = p[1] - self.pos.y

            rotate_x = center_x * direction.x - center_y * direction.y + self.pos.x
            rotate_y = center_x * direction.y + center_y * direction.x + self.pos.y

            rotated_points.append((rotate_x, rotate_y))

        return rotated_points
        

    def draw(self, screen, color):
        rotated_points = self.rotate()
        pygame.draw.polygon(screen, color, rotated_points, self.border)
        pygame.draw.circle(screen, color, (int(self.pos.x), int(self.pos.y)), self.radius)

    def movement(self):
        # To prevent boids from getting infinite speed
        if self.accel.length_squared() > MAX_ACCELERATION * MAX_ACCELERATION:
            self.accel.scale_to_length(MAX_ACCELERATION)

        self.accel *= BOIDS_SPEED
        self.vel += self.accel
        self.vel *= FRICTION
        self.pos += self.vel

    def wall_collision(self):
        if self.pos.x < self.radius:
            self.pos.x += WIDTH
        elif self.pos.x > WIDTH - self.radius:
            self.pos.x -= WIDTH
        if self.pos.y < self.radius:
            self.pos.y += HEIGHT
        elif self.pos.y > HEIGHT - self.radius:
            self.pos.y -= HEIGHT  

    # Applies all three Craig Reynolds forces
    def physics(self, neighbors):
        count = 0
        sep = Vector2(0, 0)
        align = Vector2(0, 0)
        center_mass = Vector2(0, 0)
        detection_sq = DETECTION_LIMIT * DETECTION_LIMIT

        for neighbor in neighbors:
            if neighbor is self:
                continue

            dist_vec = self.pos - neighbor.pos
            dist_sq = dist_vec.length_squared()

            if 0 < dist_sq < detection_sq:
                # dist_vec / dist_sq == normalize(dist_vec) / distance,
                # but skips the square root entirely.
                sep += dist_vec / dist_sq
                align += neighbor.accel
                center_mass += neighbor.pos
                count += 1

        if count:
            # sep is normalised below, so dividing by count would be a no-op.
            if sep.length_squared() > 0:
                self.accel += sep.normalize() * SEPARATION_FORCE

            align /= count
            if align.length_squared() > 0:
                self.accel += align.normalize() * ALIGNMENT_FORCE

            coh = (center_mass / count) - self.pos
            if coh.length_squared() > 0:
                self.accel += coh.normalize() * COHESION_FORCE

    def locate_in_grid(self, grid):
        cell_x = int(self.pos.x // CELL_SIZE) % grid.num_rows
        cell_y = int(self.pos.y // CELL_SIZE) % grid.num_cols

        if (cell_x, cell_y) not in grid.cells:
            grid.cells[(cell_x, cell_y)] = []

        grid.cells[(cell_x, cell_y)].append(self)
        return cell_x, cell_y  