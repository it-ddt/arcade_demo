"""Модуль базового представления - родительского для всех."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core import AssetsManager, SoundManager, Window
    from sprites import BaseSprite, Button

import arcade

import utils


class BaseView(arcade.View, ABC):
    """Базовое представление."""

    @abstractmethod
    def __init__(
        self,
        window: Window,
        assets_manager: AssetsManager,
        sound_manager: SoundManager,
        bg_name: str = "",

    ) -> None:
        """Создает базовое представление."""
        self.window = window
        super().__init__(window)
        self.textures = assets_manager.textures
        self.fonts = assets_manager.fonts
        self.sound_manager = sound_manager

        self.bg_sprites: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self.sprites: arcade.SpriteList[BaseSprite] = arcade.SpriteList()
        self.buttons: arcade.SpriteList[Button] = arcade.SpriteList()
        self.text_objects: list[arcade.Text] = []
        self.tags: list[arcade.Text] = []

        if bg_name:
            self.make_bg(bg_name)

        self.camera_hud = arcade.Camera2D()

    def make_bg(self, bg_name: str) -> None:
        """Создает фон."""
        bg_x = self.window.width // 2
        bg_y = self.window.height // 2
        bg_texture = self.textures[bg_name]
        bg = arcade.Sprite()
        bg.texture = bg_texture
        bg.center_x = bg_x
        bg.center_y = bg_y
        bg.scale = utils.get_scale(
            self.window.width,
            self.window.height,
            bg.texture.width,
            bg.texture.height,
        )
        self.bg_sprites.append(bg)

    def on_draw(self) -> None:
        """Отрисовывает фоны, спрайты, кнопки и текстовые объекты."""
        self.clear()
        self.camera_hud.use()
        self.bg_sprites.draw()
        self.sprites.draw()
        for tag in self.tags:
            tag.draw()
        for text_object in self.text_objects:
            text_object.draw()
        for button in self.buttons:
            button.on_draw()

    def on_update(self, _: float) -> None:
        """Обновляет менеджер звуков."""
        self.sound_manager.update()

    def setup(self) -> None:
        """Возвращает представление в исходное состояние."""
