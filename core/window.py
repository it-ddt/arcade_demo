"""Модуль окна."""

import arcade
import pyglet

import config


class Window(arcade.Window):
    """Окно."""

    def __init__(self) -> None:
        """Создает окно."""
        # убирает рваные края у текстовых объектов
        pyglet.options.dpi_scaling = "real"

        # выбирает второй экран
        display = pyglet.display.get_display()
        screens = display.get_screens()
        screen = screens[0]

        super().__init__(
            fullscreen=True,
            update_rate=1 / config.FPS,
            draw_rate=1 / config.FPS,
            screen=screen,
        )
