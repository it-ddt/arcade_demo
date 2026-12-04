"""Базовый спрайт - родительский для остальных."""

import math
from abc import ABC, abstractmethod

import arcade

from .text_outlined import TextOutlined


class BaseSprite(arcade.Sprite, ABC):
    """Базовый спрайт."""

    @abstractmethod
    def __init__(self, x: int, y: int, texture: arcade.Texture) -> None:
        """Создает базовый спрайт с центром в x y и текстурой texture."""
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.texture = texture
        self.motion_speed = 200
        self.rotation_speed = 100
        self.turn_direction = 0
        self.move_direction = 0
        self.tag: TextOutlined | None = None

        self.collider = arcade.SpriteSolidColor(
            self.texture.width,
            self.texture.height,
            self.center_x,
            self.center_y,
            arcade.types.Color(255, 0, 0, 128),
        )
        self.d_angle = 0
        self.d_x = 0
        self.d_y = 0

    def update(self, delta_time: float) -> None:
        """Обновление.

        Перемещение и поворот.
        """
        self.d_angle = self.turn_direction * self.rotation_speed * delta_time
        angle_rad = math.radians(self.angle + self.d_angle)

        self.d_x = (
            math.sin(angle_rad)
            * self.move_direction
            * self.motion_speed
            * delta_time
        )
        self.d_y = (
            math.cos(angle_rad)
            * self.move_direction
            * self.motion_speed
            * delta_time
        )

        if not self.tag:
            return
        self.tag.x = self.center_x
        self.tag.y = self.center_y
        self.tag.text = f"{round(self.center_x)}, {round(self.center_y)}"

    def __str__(self) -> str:
        """Строковое представление."""
        return f"{self.__class__.__name__} в {self.center_x} {self.center_y}"
