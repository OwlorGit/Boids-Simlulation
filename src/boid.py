import pygame
import random
import math
from pygame.math import Vector2
from src.config import (
    WIDTH, HEIGHT, CELL_SIZE,
    MIN_SPEED, MAX_SPEED, MAX_ACCEL,
    Settings
)

class Boid:
    RADIUS = 1
    BORDER = 1
    TRIANGLE_BASE = 2
    TRIANGLE_HEIGHT = 3

    def __init__(self, settings: Settings):
        self.settings = settings
        self.vel = Vector2(random.uniform(MIN_SPEED, MAX_SPEED), 0).rotate(random.uniform(0, 360))
        self.pos = Vector2(random.uniform(self.RADIUS, WIDTH - self.RADIUS),
                           random.uniform(self.RADIUS, HEIGHT - self.RADIUS))

    def rotate(self):
        point1 = Vector2(self.pos.x + 2 * self.TRIANGLE_BASE, self.pos.y)
        point2 = Vector2(self.pos.x - self.TRIANGLE_BASE, self.pos.y - self.TRIANGLE_HEIGHT)
        point3 = Vector2(self.pos.x - self.TRIANGLE_BASE, self.pos.y + self.TRIANGLE_HEIGHT)
        points = [point1, point2, point3]

        if self.vel.length() > 0:
            direction = self.vel.normalize()
        else:
            direction = Vector2(1, 0)

        rotated_points = []
        for p in points:
            center_x = p[0] - self.pos.x
            center_y = p[1] - self.pos.y
            rotate_x = center_x * direction.x - center_y * direction.y + self.pos.x
            rotate_y = center_x * direction.y + center_y * direction.x + self.pos.y
            rotated_points.append((rotate_x, rotate_y))

        return rotated_points

    def draw(self, screen, color):
        rotated_points = self.rotate()
        pygame.draw.polygon(screen, color, rotated_points, self.BORDER)

    def wall_collision(self):
        if self.pos.x < 0:
            self.pos.x += WIDTH
        elif self.pos.x >= WIDTH:
            self.pos.x -= WIDTH

        if self.pos.y < 0:
            self.pos.y += HEIGHT
        elif self.pos.y >= HEIGHT:
            self.pos.y -= HEIGHT

    def detection_FOV(self, neighbor):
        to_neighbor = neighbor.pos - self.pos

        # Calculate if boid is inside a 120 degree field view
        # More realistic 
        facing_rad = math.pi / 3
        cos_threshold = math.cos(facing_rad)
        dir_fov = self.vel.normalize() 
        dir_to_neighbor = to_neighbor.normalize()
        return dir_fov.dot(dir_to_neighbor) >= cos_threshold

    # Applies all three Craig Reynolds forces when boids are inside a 120 FOV field
    def physics(self, neighbors):
        force = Vector2(0, 0)
        sep = Vector2(0, 0)
        align = Vector2(0, 0)
        center_mass = Vector2(0, 0)

        detection_limit = self.settings.detection_limit
        detection_sq = detection_limit * detection_limit
        count = 0

        for neighbor in neighbors:
            if neighbor is self:
                continue

            dist_vec = self.pos - neighbor.pos
            dist_sq = dist_vec.length_squared()

            if 0 < dist_sq < detection_sq:
                # dist_vec / dist_sq == normalize(dist_vec) / distance,
                # but skips the square root entirely.
                if self.detection_FOV(neighbor) == True:
                    sep += dist_vec / dist_sq
                    align += neighbor.vel
                    center_mass += neighbor.pos
                    count += 1

        if count > 0:
            sep /= count
            if sep.length_squared() > 0:
                force += sep.normalize() * self.settings.separation_force

            align /= count
            if align.length_squared() > 0:
                force += align.normalize() * self.settings.alignment_force

            coh = (center_mass / count) - self.pos
            if coh.length_squared() > 0:
                force += coh.normalize() * self.settings.cohesion_force
        
        return force

    def movement(self, neighbors):
        accel = self.physics(neighbors) 
        if accel.length() > MAX_ACCEL:
            accel.scale_to_length(MAX_ACCEL)

        accel *= self.settings.accel_change
        self.vel += accel
        self.vel *= self.settings.friction

        speed = self.vel.length()
        if speed > 0:
            if speed > MAX_SPEED:
                self.vel.scale_to_length(MAX_SPEED)
            elif speed < MIN_SPEED:
                self.vel.scale_to_length(MIN_SPEED)
        else:
            self.vel += Vector2(MAX_SPEED, 0).rotate(random.uniform(0, 360))

        self.pos += self.vel

    def locate_in_grid(self, grid):
        cell_x = int(self.pos.x // CELL_SIZE) % grid.num_rows
        cell_y = int(self.pos.y // CELL_SIZE) % grid.num_cols

        if (cell_x, cell_y) not in grid.cells:
            grid.cells[(cell_x, cell_y)] = []

        grid.cells[(cell_x, cell_y)].append(self)
        return cell_x, cell_y
