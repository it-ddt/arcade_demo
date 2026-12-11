"""Модуль игрока."""

import arcade

from .base_sprite import BaseSprite
from .text_outlined import TextOutlined


class Player(BaseSprite):
    """Игрок."""

    def __init__(
            self,
            x: int,
            y: int,
            texture: arcade.Texture,
            scale: float = 1.0,
    ) -> None:
        """Конструктор класса.

        Задает текстуру, координаты, скорость и направления движения.
        """
        super().__init__(
            x,
            y,
            texture,
            scale=scale,
            pivot_offset_x = 0,
            pivot_offset_y = 0,
        )

        self.motion_speed = 300
        self.rotation_speed = 100
        self.turn_direction = 0
        self.move_direction = 0
        self.tag = TextOutlined(
            "",
            x,
            y,
        )
