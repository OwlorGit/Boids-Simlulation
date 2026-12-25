import pygame
from src.grid import SpatialGrid
from src.boid import Boid
from src.object import Object
from src.control_panel import ControlPanel
from src.config import WIDTH, HEIGHT, BLACK, WHITE, Settings


class Simulation:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("BOID SIMULATION")
        self.clock = pygame.time.Clock()
        self.running = False

        self.settings = Settings()
        self.ui = ControlPanel(self.screen, self.settings)
        self.grid = SpatialGrid(self.settings)
        self.boids_list = [Boid(self.settings) for _ in range(self.settings.num_boids)]
        self.obstacle_list = [Object(self.settings) for _ in range(self.settings.num_obstacles)]

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            self.ui.process_event(event)

    def sync_boids(self):
        """Match the boid list to the count chosen on the slider."""
        target = self.settings.num_boids
        while len(self.boids_list) < target:
            self.boids_list.append(Boid(self.settings))
        if len(self.boids_list) > target:
            del self.boids_list[target:]

    def sync_obstacles(self):
        target = self.settings.num_obstacles
        while len(self.obstacle_list) < target:
            self.obstacle_list.append(Object(self.settings))
        if len(self.obstacle_list) > target:
            del self.obstacle_list[target:]

    def update(self):
        self.sync_boids()
        self.sync_obstacles()
        self.grid.reset()

        boid_cell_indices = [boid.locate_in_grid(self.grid) for boid in self.boids_list]

        for boid, (cell_x, cell_y) in zip(self.boids_list, boid_cell_indices):
            neighbors = self.grid.surrounding_boids(cell_x, cell_y)
            boid.wander()
            boid.steering_forces_boid(neighbors)
            boid.avoid_obstacle(self.obstacle_list)
            boid.movement()
            boid.wall_collision()
    

    def draw(self):
        self.screen.fill(BLACK)
        self.grid.draw(self.screen)

        for boid in self.boids_list:
            boid.draw(self.screen)

        for obstacle in self.obstacle_list:
            obstacle.draw(self.screen, WHITE)

        self.ui.draw(self.screen)
        pygame.display.flip()

    def run(self):
        self.running = True
        while self.running:
            time_delta = self.clock.tick(60) / 1000.0
            self.events()
            self.ui.update(time_delta)
            self.update()
            self.draw()
        pygame.quit()
