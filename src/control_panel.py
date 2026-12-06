from dataclasses import dataclass

import pygame
import pygame_gui
from pygame_gui import UIManager
from pygame_gui.elements import UILabel, UIPanel, UIHorizontalSlider

from src.config import Settings

PANEL_WIDTH = 240
ROW_HEIGHT = 52

THEME = {
    "#controls_panel": {
        "colours": {
            "normal_bg": "#20252AE6",
            "normal_border": "#3C444A",
        },
        "misc": {
            "shadow_width": "0",
            "border_width": "1",
        },
    },
    "label": {
        "colours": {"dark_bg": "#00000000"},
    },
}


# title, settings attribute, (min, max), starting value, arrow-button step, decimal places used when displaying the value
CONTROLS = [
    ("Boids", "num_boids", (10, 500), 250, 1, 0),
    ("Obstacles", "num_obstacles", (0, 25), 10, 1, 0),
    ("Speed", "boids_speed", (0.05, 2.0), 0.5, 0.05, 2),
    ("Max accel", "max_acceleration", (0.1, 5.0), 1.0, 0.1, 1),
    ("Friction", "friction", (0.5, 1.0), 0.85, 0.01, 2),
    ("Detection", "detection_limit", (1, 100), 50, 1, 0),
    ("Separation", "separation_force", (0.0, 3.0), 1.0, 0.05, 2),
    ("Alignment", "alignment_force", (0.0, 3.0), 1.0, 0.05, 2),
    ("Cohesion", "cohesion_force", (0.0, 3.0), 1.0, 0.05, 2),
]

@dataclass
class Control:
    title: str
    attribute: str
    decimals: int
    label: UILabel


class ControlPanel:
    """A pygame_gui overlay that edits the live Settings object."""

    def __init__(self, screen, settings: Settings):
        self.settings = settings
        self.manager = UIManager(screen.get_size(), theme_path=THEME)
        screen_width = screen.get_size()[0]

        self.panel = UIPanel(
            pygame.Rect(screen_width - PANEL_WIDTH, 0, PANEL_WIDTH, screen.get_size()[1]),
            manager=self.manager,
            object_id="#controls_panel",
        )

        self._controls = {}
        for index, (title, attribute, value_range, start, step, decimals) in enumerate(CONTROLS):
            y = 10 + index * ROW_HEIGHT
            label = UILabel(
                pygame.Rect(10, y, PANEL_WIDTH - 20, 20),
                text="",
                manager=self.manager,
                container=self.panel,
                object_id=f"#{attribute}_label",
            )
            slider = UIHorizontalSlider(
                pygame.Rect(10, y + 21, PANEL_WIDTH - 20, 22),
                start_value=start,
                value_range=value_range,
                manager=self.manager,
                container=self.panel,
                object_id=f"#{attribute}_slider",
                click_increment=step,
            )
            self._controls[slider] = Control(title, attribute, decimals, label)
            self._refresh_label(self._controls[slider])

    def _refresh_label(self, control: Control):
        value = getattr(self.settings, control.attribute)
        if control.decimals == 0:
            text = f"{control.title}: {int(value)}"
        else:
            text = f"{control.title}: {value:.{control.decimals}f}"
        control.label.set_text(text)

    def process_event(self, event):
        self.manager.process_events(event)
        if event.type == pygame_gui.UI_HORIZONTAL_SLIDER_MOVED:
            control = self._controls.get(event.ui_element)
            if control is not None:
                value = event.value
                if control.decimals == 0:
                    value = int(round(value))
                setattr(self.settings, control.attribute, value)
                self._refresh_label(control)

    def update(self, time_delta):
        self.manager.update(time_delta)

    def draw(self, screen):
        self.manager.draw_ui(screen)
