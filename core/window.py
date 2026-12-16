"""Модуль окна."""

import arcade
import pyglet

import config
from views import BaseView


class Window(arcade.Window):
    """Окно."""

    def __init__(
            self,
            views: dict[str, BaseView] | None = None,
    ) -> None:
        """Создает окно."""
        self.views = views
        if views is None:
            self.views = {}

        self.is_continue_game_button_visible = False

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

    def start_new_game(self) -> None:
        """Начинает новую игру."""
        self.views["game"].setup()
        self.is_continue_game_button_visible = True
        self.switch_view("game")

    def switch_view(self, view_name: str) -> None:
        """Включает представление."""
        view = self.views.get(view_name)
        if not view:
            error_message = f"Представление {view_name} не найдено."
            raise RuntimeError(error_message)
        self.show_view(view)

    def add_view(self, name: str, view: BaseView) -> None:
        """Добавляет представление."""
        self.views[name] = view
