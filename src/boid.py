import pygame
import random
from pygame.math import Vector2
from src.config import WIDTH, HEIGHT, CELL_SIZE, Settings


class Boid:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.radius = 1
        self.border = 1
        
        self.base = 2
        self.height = 3
        
        self.vel = Vector2(0, 0)
        self.accel = Vector2(0, 0)

        self.pos = Vector2(random.randint(self.radius, WIDTH - self.radius),
                           random.randint(self.radius, HEIGHT - self.radius))

        while self.accel == Vector2(0, 0):
            self.accel = Vector2(random.choice([-1, 0, 1]), random.choice([-1, 0, 1]))
            if self.accel.length() > 0:
                self.accel.normalize_ip()

    def rotate(self):
        point1 = Vector2(self.pos.x + 2 * self.base, self.pos.y)
        point2 = Vector2(self.pos.x - self.base, self.pos.y - self.height)
        point3 = Vector2(self.pos.x - self.base, self.pos.y + self.height)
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
        # pygame.draw.circle(screen, color, (int(self.pos.x), int(self.pos.y)), self.radius) removes the little dot in the triangle

    def movement(self):
        # To prevent boids from getting infinite speed
        max_acceleration = self.settings.max_acceleration
        if self.accel.length_squared() > max_acceleration * max_acceleration:
            self.accel.scale_to_length(max_acceleration)

        self.accel *= self.settings.boids_speed
        self.vel += self.accel
        self.vel *= self.settings.friction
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
        detection_limit = self.settings.detection_limit
        detection_sq = detection_limit * detection_limit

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
                self.accel += sep.normalize() * self.settings.separation_force

            align /= count
            if align.length_squared() > 0:
                self.accel += align.normalize() * self.settings.alignment_force

            coh = (center_mass / count) - self.pos
            if coh.length_squared() > 0:
                self.accel += coh.normalize() * self.settings.cohesion_force

    def locate_in_grid(self, grid):
        cell_x = int(self.pos.x // CELL_SIZE) % grid.num_rows
        cell_y = int(self.pos.y // CELL_SIZE) % grid.num_cols

        if (cell_x, cell_y) not in grid.cells:
            grid.cells[(cell_x, cell_y)] = []

        grid.cells[(cell_x, cell_y)].append(self)
        return cell_x, cell_y
