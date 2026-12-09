"""Модуль игрока."""

import arcade

from .base_sprite import BaseSprite
from .text_outlined import TextOutlined


class Player(BaseSprite):
    """Игрок."""

    def __init__(self, x: int, y: int, texture: arcade.Texture) -> None:
        """Конструктор класса.

        Задает текстуру, координаты, скорость и направления движения.
        """
        self.pivot_offset_x = 50
        self.pivot_offset_y = 50
        super().__init__(x, y, texture)
        self.motion_speed = 300
        self.rotation_speed = 100
        self.turn_direction = 0
        self.move_direction = 0
        self.tag = TextOutlined(
            "",
            x,
            y,
        )
