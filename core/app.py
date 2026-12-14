"""Модуль приложения."""

import arcade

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
        # self.game = Game()

        self.loader = self.assets_manager.load_assets()

        self.window = Window(
            self.assets_manager,
            self.sound_manager,
            self.loader,
            self.on_setup,
        )
        self.window.switch_view("load")

        arcade.run()

    def on_setup(self) -> None:
        """Все ассеты загружены!."""
        all_sounds = self.assets_manager.sounds
        self.sound_manager.load_sounds(all_sounds)
        self.window.make_views()
        self.window.switch_view("menu")
        self.sound_manager.play_music()
