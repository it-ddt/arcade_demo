"""Модуль приложения."""

import arcade

from game import Game
from views import GameView, LoadView, MenuView

from .assets_manager import AssetsManager
from .sound_manager import SoundManager
from .window import Window


class App:
    """Приложение."""

    def __init__(self) -> None:
        """Создает приложение.

        Системы:
            окно - менеджер представлений
            менеджер звуков
            менеджер игровых ресурсов
        """
        self.assets_manager = AssetsManager()
        self.sound_manager = SoundManager()
        self.window = Window()
        self.game = Game(self.window.width, self.window.height)

        loader = self.assets_manager.load_assets()
        load_view = LoadView(
            self.window,
            self.assets_manager,
            self.sound_manager,
            loader,
            self.on_finish_loading,
        )

        self.window.add_view("load", load_view)
        self.window.switch_view("load")

        arcade.run()

    def on_finish_loading(self) -> None:
        """Все ассеты загружены!."""
        all_sounds = self.assets_manager.sounds
        self.sound_manager.load_sounds(all_sounds)

        menu_view = MenuView(self.window, self.assets_manager, self.sound_manager)
        game_view = GameView(
            self.window,
            self.assets_manager,
            self.sound_manager,
            self.game,
        )
        self.window.add_view("game", game_view)
        self.window.add_view("menu", menu_view)

        self.window.switch_view("menu")
        self.sound_manager.play_music()
