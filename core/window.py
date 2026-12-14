"""Модуль окна."""

from collections.abc import Callable, Generator

import arcade
import pyglet

import config
from views import GameView, LoadView, MenuView

from .assets_manager import AssetsManager
from .sound_manager import SoundManager


class Window(arcade.Window):
    """Окно."""

    def __init__(
            self,
            assets_manager: AssetsManager,
            sound_manager: SoundManager,
            loader: Generator,
            on_finish_loading: Callable,
    ) -> None:
        """Создает окно."""
        self.assets_manager = assets_manager
        self.sound_manager = sound_manager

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

        self.views = {
            "load": LoadView(
                self,
                self.assets_manager,
                self.sound_manager,
                loader,
                on_finish_loading,
            ),
        }

    def make_views(self) -> None:
        """Создает остальные представления."""
        views = {
            "menu": MenuView(self, self.assets_manager, self.sound_manager),
            "game": GameView(self, self.assets_manager, self.sound_manager),
        }
        self.views.update(views)

    def start_new_game(self) -> None:
        """Начинает новую игру."""
        self.views["game"].setup()
        self.is_continue_game_button_visible = True
        self.switch_view("game")

    def continue_game(self) -> None:
        """Продолжает игру."""
        self.switch_view("game")

    def switch_view(self, view_name: str) -> None:
        """Включает представление."""
        view = self.views.get(view_name)
        if not view:
            error_message = f"Представление {view_name} не найдено."
            raise RuntimeError(error_message)
        self.show_view(view)
