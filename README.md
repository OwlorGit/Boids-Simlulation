# Boids Simulation

A real-time flocking simulation built with Python and Pygame, implementing Craig
Reynolds' classic [boids](https://en.wikipedia.org/wiki/Boids) model.

Each boid follows three simple steering rules that, together, produce emergent
flocking behaviour:

- **Separation** - steer away from nearby boids to avoid crowding.
- **Alignment** - steer towards the average heading of nearby boids.
- **Cohesion** - steer towards the average position of nearby boids.

Neighbour lookups use a spatial grid, so each boid only checks nearby cells
instead of every other boid. This keeps the simulation fast with hundreds of
boids on screen.

## Features

- 250 boids by default, updated at 60 FPS.
- Spatial-grid neighbour search for efficient collision avoidance.
- Toroidal (wrap-around) world edges.
- Live on-screen stats: entity count, force weights, detection range and FPS.
- `pygame_gui` control panel with sliders for every simulation setting, applied
  immediately without restarting.

## Requirements

- Python 3.8+
- [pygame](https://www.pygame.org/) or [pygame-ce](https://pyga.me/)
- [pygame_gui](https://pygame-gui.readthedocs.io/)

Install the dependencies:

```bash
pip install pygame-ce pygame_gui
```

Or, from the project root:

```bash
pip install -r requirements.txt
```

## Running

From the project root:

```bash
python main.py
```

Close the window to quit.

## Configuration

The starting values are the fields of `Settings` in `src/config.py`. They are
read live by the boids, grid and stats overlay, so the sliders can change them
while the simulation is running.

| Setting | Description |
| --- | --- |
| `WIDTH`, `HEIGHT` | Window and world size in pixels. |
| `CELL_SIZE` | Base size of a spatial-grid cell. |
| `num_boids` | Number of boids spawned. |
| `boids_speed` | How strongly acceleration translates into velocity. |
| `max_acceleration` | Per-frame acceleration cap. |
| `friction` | Velocity damping factor (closer to 1 = less drag). |
| `detection_limit` | Neighbour search radius. |
| `separation_force` | Weight of the separation rule. |
| `alignment_force` | Weight of the alignment rule. |
| `cohesion_force` | Weight of the cohesion rule. |

The slider ranges, labels and step sizes are defined in `CONTROLS` in
`src/control_panel.py`. The detection slider goes up to 100; the grid widens its
neighbour search automatically when detection exceeds one cell.

## Project structure

```
BoidsSimulation/
├── main.py              # Entry point
├── README.md
├── requirements.txt
└── src/
    ├── config.py        # Settings defaults, dimensions and colours
    ├── boid.py          # Boid state, drawing and steering forces
    ├── grid.py          # Spatial grid for neighbour lookup
    ├── simulation.py    # Main loop: init, update, draw
    ├── stats.py         # On-screen statistics overlay
    └── control_panel.py # pygame_gui sliders bound to Settings
```

## License

See [LICENSE](LICENSE).
