"""Модуль представления меню."""

from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING

import arcade

if TYPE_CHECKING:
    from core import AssetsManager, SoundManager, Window

import config
from sprites import Button, TextOutlined

from .base_view import BaseView


class MenuView(BaseView):
    """Меню."""

    def __init__(
            self,
            window: Window,
            assets_manager: AssetsManager,
            sound_manager: SoundManager,
    ) -> None:
        """Конструктор класса.

        Создает и показывает текст.
        """
        super().__init__(
            window,
            assets_manager,
            sound_manager,
            "menu_bg",
        )

        self.title = TextOutlined(
            config.TITLE,
            self.window.width // 2,
            self.window.height * 0.85,
            anchor_x="center",
            anchor_y="center",
            font_size=50,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_TITLE],
        )
        self.text_objects.append(self.title)
        self.make_buttons()

    def on_key_press(self, symbol: int, _: int) -> None:
        """Тагл меню по ESC."""
        if symbol == arcade.key.ESCAPE:
            pass  # TODO: реализовать закрытие меню по ESC

    def on_mouse_press(self, x: int, y: int, button: int, _: int) -> None:
        """Клик на кнопки."""
        if button != arcade.MOUSE_BUTTON_LEFT:
            return
        for button_sprite in self.buttons:
            if button_sprite.collides_with_point((x, y)):
                button_sprite.on_click()
                self.make_buttons()

    def make_buttons(self) -> None:
        """Создает кнопки.

        Очищает кнопки,
        Создает действия для кнопок,
        Создает все кнопки в одинаковых координатах,
        Рассчитывает полную высоту блока кнопок,
        Ставит каждую кнопку в правильное место.
        """
        self.buttons.clear()
        buttons_actions = {"новая игра": self.window.start_new_game}

        if self.window.is_continue_game_button_visible:
            buttons_actions["продолжить игру"] = partial(
                self.window.switch_view, "game",
            )

        if self.sound_manager.volume > 0.0:
            buttons_actions["выключить звук"] = partial(
                setattr, self.sound_manager, "volume", 0.0,
            )
        else:
            buttons_actions["включить звук"] = partial(
                setattr, self.sound_manager, "volume", 1.0,
            )

        buttons_actions["выйти"] = arcade.exit

        # создать все кнопки
        x = self.window.width // 2
        y = 0
        for text, action in buttons_actions.items():
            button = Button(
                x,
                y,
                text=text,
                action=action,
                font_name=self.fonts[config.FONT_BUTTON],
            )
            self.buttons.append(button)

        offset_y = 50  # вертикальное расстояние между кнопками
        heights = [button.height for button in self.buttons]
        total_buttons_height = sum(heights) + offset_y * (len(self.buttons) - 1)

        y = (
            self.window.height // 2
            + total_buttons_height // 2
            - self.buttons[0].height // 2
        )
        for button in self.buttons:
            button.center_y = y
            y -= button.height + offset_y
