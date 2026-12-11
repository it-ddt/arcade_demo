"""Базовый спрайт - родительский для остальных."""

# FIXME: при спавне маркер точки вращения в неверных координатах!


import math
from abc import ABC, abstractmethod

import arcade
from arcade.math import rotate_point

from .text_outlined import TextOutlined


class BaseSprite(arcade.Sprite, ABC):
    """Базовый спрайт."""

    @abstractmethod
    def __init__(
        self,
        x: int,
        y: int,
        texture: arcade.Texture,
        scale: float = 1.0,
        pivot_offset_x: int = 0,
        pivot_offset_y: int = 0,
    ) -> None:
        """Создает базовый спрайт с центром в x y и текстурой texture."""
        super().__init__(texture, scale)
        self.collider = arcade.SpriteSolidColor(
            self.width,
            self.height,
            0,
            0,
            arcade.types.Color(255, 0, 0, 128),
        )

        self.pivot_marker = arcade.SpriteCircle(
            4,
            arcade.color.YELLOW,
            center_x=0,
            center_y=0,
        )

        self.pivot_offset_x = pivot_offset_x
        self.pivot_offset_y = pivot_offset_y

        self.center_x = x
        self.center_y = y

        self.motion_speed = 200
        self.rotation_speed = 100
        self.turn_direction = 0
        self.move_direction = 0
        self.tag: TextOutlined | None = None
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

    def _sync_pivot(self) -> None:
        """Ставит маркер вращения на центр вращения спрайта."""
        self.pivot_marker.position = self.get_pivot_position()

    def _sync_collider(self) -> None:
        """Синхронизирует центр коллайдера и спрайта."""
        self.collider.angle = self.angle
        self.collider.position = self.position

    @property
    def center_x(self) -> float:
        """"""
        return arcade.Sprite.center_x.fget(self)

    @center_x.setter
    def center_x(self, value: float) -> None:
        """"""
        arcade.Sprite.center_x.fset(self, value)
        self._sync_collider()
        self._sync_pivot()

    @property
    def center_y(self) -> float:
        """"""
        return arcade.Sprite.center_y.fget(self)

    @center_y.setter
    def center_y(self, value: float) -> None:
        """"""
        arcade.Sprite.center_y.fset(self, value)
        self._sync_collider()
        self._sync_pivot()

    @property
    def angle(self) -> float:
        return arcade.Sprite.angle.fget(self)

    @angle.setter
    def angle(self, value: float) -> None:
        if not (hasattr(self, "pivot_offset_x") and hasattr(self, "pivot_offset_y")):
            arcade.Sprite.angle.fset(self, value)
            return

        old_angle = self.angle
        pivot_x, pivot_y = self.get_pivot_position()
        arcade.Sprite.angle.fset(self, value)

        self.position = rotate_point(
            self.center_x,
            self.center_y,
            pivot_x,
            pivot_y,
            value - old_angle,
        )
        self._sync_pivot()
        self._sync_collider()

    def get_pivot_position(self) -> tuple[float, float]:
        """Возвращает координаты центра вращения."""
        offset_x, offset_y = rotate_point(
            self.pivot_offset_x,
            self.pivot_offset_y,
            0,
            0,
            self.angle,
        )

        return (
            self.center_x + offset_x,
            self.center_y + offset_y,
        )

    def remove_from_sprite_lists(self) -> None:
        """Удаляет спрайт из всех спрайтлистов.

        Удаляет тег, коллайдер, центр вращения и сам спрайт.
        """
        self.collider.remove_from_sprite_lists()
        self.pivot_marker.remove_from_sprite_lists()
        super().remove_from_sprite_lists()
