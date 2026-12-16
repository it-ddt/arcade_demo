"""Модуль игрового процесса."""

import config


class Game:
    """Игра."""

    def __init__(self, window_width: float, window_height: float) -> None:
        """Создает игру."""
        self.world_width = window_width * config.WORLD_WIDTH
        self.world_height = window_height * config.WORLD_HEIGHT
        self.mice_spawn_interval = 1  # сек
        self.mice_spawn_timer = self.mice_spawn_interval
        self.mice_caught_counter = 0
        self.mice_max = 1000

    def setup(self) -> None:
        """Возвращает игру в исходное состояние."""
        self.mice_caught_counter = 0
        self.mice_spawn_timer = self.mice_spawn_interval

    # TODO: изготовить спрайты для представления игры
