import pygame
import random
import math
from pygame.math import Vector2
from src.config import (
    WIDTH, HEIGHT, CELL_SIZE, LONELY_BLUE, CROWDED_ORANGE,
    Settings
)

# Boid can only see 120 degree field of view. More realistic
MAX_NEIGHBOR_COUNT = 16
WAVE_LENGTH = 2 * math.pi

FOV_COS = math.cos(math.pi / 3) 
FOV_COS2 = FOV_COS * FOV_COS

BOID_RADIUS = 2
RAY_LENGTH = 3 
RAY_WIDTH = 1

class Boid:
    def __init__(self, settings: Settings):
        self.settings = settings

        self.phase = random.uniform(0, WAVE_LENGTH)
        self.num_neighbor = 0


        self.accel =  Vector2(0, 0)
        self.vel = Vector2(self.settings.max_speed, 0).rotate(random.uniform(0, 360))
        self.pos = Vector2(random.uniform(BOID_RADIUS, WIDTH - BOID_RADIUS),
                           random.uniform(BOID_RADIUS, HEIGHT - BOID_RADIUS))

    def draw(self, screen):
        color = self.heat_map(self.num_neighbor, 16, LONELY_BLUE, CROWDED_ORANGE)
        origin = self.pos
        end_ray = self.pos + self.vel * RAY_LENGTH
        pygame.draw.circle(screen, color, origin, BOID_RADIUS)
        pygame.draw.line(screen, color, origin, end_ray, RAY_WIDTH)
        self.num_neighbor = 0

    def wander(self):        
        if self.num_neighbor < MAX_NEIGHBOR_COUNT:
            self.phase += 0.05

            wave_displacement = (2 * math.sin(WAVE_LENGTH/random.uniform(1.25, 1.75) * self.phase) + 
                                 2 * math.sin(WAVE_LENGTH/random.uniform(-1.25, -1.75) * self.phase))

            self.vel.rotate_ip(wave_displacement * 2 / max(1, self.num_neighbor))

    def heat_map(self, num_neighbor, max_boid, cool, warm):
        t = max(0.0, min(1.0, num_neighbor / max_boid))

        r = int(cool[0] + (warm[0] - cool[0]) * t)
        g = int(cool[1] + (warm[1] - cool[1]) * t)
        b = int(cool[2] + (warm[2] - cool[2]) * t)

        return (r, g, b)

    def can_see(self, object, facing, distance):
        to_object = object.pos - self.pos
        dot = facing.dot(to_object)
        return dot > 0 and dot * dot >= FOV_COS2 * distance
 
    # Using Craig Reynolds algorithm for boid movement
    # Steering Force = Desired Velocity - Current Velocity
    def _steer_towards(self, target_vel):
        if target_vel.length_squared() == 0:
            return Vector2(0, 0)
        desired = target_vel.normalize() * self.settings.max_speed
        steer = desired - self.vel

        max_steer_sq = self.settings.max_steering ** 2
        if steer.length_squared() > max_steer_sq:
            steer.scale_to_length(self.settings.max_steering)
        return steer

    """
    Seperation: To prevent boids from colliding 
    Cohesion: To make clusters of boid
    Alignement: To make boids move in the same direction 
    """
    def steering_forces_boid(self, neighbors):
        normal_detect = self.settings.detection_limit ** 2
        sep_detect = (self.settings.detection_limit / 2) ** 2

        sep_sum = Vector2(0, 0)
        align_sum = Vector2(0, 0)
        coh_sum = Vector2(0, 0)
        sep_count = align_count = coh_count = 0

        if self.vel.length_squared() > 0:
            facing = self.vel.normalize()
        else:
            facing = Vector2(1, 0)

        for neighbor in neighbors:
            if neighbor is not self:
                diff_vec = self.pos - neighbor.pos 
                distance = diff_vec.length_squared()
                
                if 0 < distance < normal_detect and self.can_see(neighbor, facing, distance) == True:
                    coh_sum += neighbor.pos
                    coh_count += 1
                    
                    align_sum += neighbor.vel
                    align_count += 1

                if 0 < distance < sep_detect:
                    sep_sum += diff_vec / distance
                    sep_count += 1

        sep = self._steer_towards(sep_sum / sep_count) if sep_count > 0 else Vector2(0, 0)
        align = self._steer_towards(align_sum / align_count) if align_count > 0 else Vector2(0, 0)
        if coh_count > 0:
            center_mass = coh_sum / coh_count
            coh = self._steer_towards(center_mass - self.pos)
        else:
            coh = Vector2(0, 0)

        self.accel += sep * self.settings.separation_force
        self.accel += align * self.settings.alignment_force
        self.accel += coh * self.settings.cohesion_force
        self.num_neighbor += coh_count

    def avoid_obstacle(self, obstacles):
        sep_sum = 0
        sep = Vector2(0, 0) 
        detect_limit = self.settings.detection_limit

        if self.vel.length_squared() > 0:
            facing = self.vel.normalize()
        else:
            facing = Vector2(1, 0)

        for obstacle in obstacles:
            diff_vec = self.pos - obstacle.pos
            dist_sq = diff_vec.length_squared()
            max_range = detect_limit + obstacle.radius

            if dist_sq < max_range ** 2 and dist_sq > 0:
                if dist_sq <= obstacle.radius ** 2 or self.can_see(obstacle, facing, dist_sq):
                    dist = diff_vec.length()
                    edge_dist = max(1.0, diff_vec.length() - obstacle.radius)

                    away = diff_vec / dist
                    tangent = Vector2(-away.y, away.x)
                    if tangent.dot(facing) < 0:
                        tangent = -tangent

                    avoid_dir = (facing * 0.25 
                                 + away * 0.50 
                                 + tangent * 0.25).normalize()
                    sep += avoid_dir / edge_dist
                    sep_sum += 1

        sep_force = self._steer_towards(sep / sep_sum) if (sep_sum > 0) else Vector2(0, 0)
        self.accel += sep_force * self.settings.separation_force * 2    

    def movement(self):
        self.vel += self.accel
        max_speed_sq = self.settings.max_speed ** 2 
        if self.vel.length_squared() > max_speed_sq:
            self.vel.scale_to_length(self.settings.max_speed) 

        self.pos += self.vel
        self.accel *= 0 # reset acceleration each frame 

    def wall_collision(self):
        if self.pos.x < 0:
            self.pos.x += WIDTH
        elif self.pos.x >= WIDTH:
            self.pos.x -= WIDTH

        if self.pos.y < 0:
            self.pos.y += HEIGHT
        elif self.pos.y >= HEIGHT:
            self.pos.y -= HEIGHT

    def locate_in_grid(self, grid):
        cell_x = int(self.pos.x // CELL_SIZE) % grid.num_rows
        cell_y = int(self.pos.y // CELL_SIZE) % grid.num_cols

        if (cell_x, cell_y) not in grid.cells:
            grid.cells[(cell_x, cell_y)] = []

        grid.cells[(cell_x, cell_y)].append(self)
        return cell_x, cell_y
