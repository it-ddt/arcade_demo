"""Модуль представлений."""

from __future__ import annotations

import math
import random
from typing import TYPE_CHECKING

import arcade

import config
import utils
from sprites import (
    BaseSprite,
    Mouse,
    Obstacle,
    Player,
    TextOutlined,
)

from .base_view import BaseView

if TYPE_CHECKING:
    from core import AssetsManager, SoundManager, Window


class GameView(BaseView):
    """Представление геймплея."""

    def __init__(
            self,
            window: Window,
            assets_manager: AssetsManager,
            sound_manager: SoundManager,
    ) -> None:
        """Конструктор класса.

        Создает спрайтлисты: все (для отрисовки), мыши (для столкновений);
        Создает спрайты: игрок и фон;
        Подгоняет фон к размеру окна (не оставляет пустых областей).
        """
        arcade.enable_timings()  # Для сбора диагностической информации
        super().__init__(
            window,
            assets_manager,
            sound_manager,
            "game_bg",
        )
        self.world_width = self.window.width * config.WORLD_WIDTH
        self.world_height = self.window.height * config.WORLD_HEIGHT

        # ресайз фона
        bg = self.bg_sprites[0]
        bg.scale = utils.get_scale(
            self.world_width,
            self.world_height,
            bg.texture.width,
            bg.texture.height,
        )
        bg.center_x = self.world_width / 2
        bg.center_y = self.world_height / 2

        self.sprites: arcade.SpriteList[BaseSprite] = arcade.SpriteList()
        self.mice: arcade.SpriteList[Mouse] = arcade.SpriteList()
        self.obstacles: arcade.SpriteList[Obstacle] = arcade.SpriteList()
        self.debug_sprites: arcade.SpriteList[
            arcade.SpriteSolidColor | arcade.SpriteCircle
        ] = arcade.SpriteList()

        self.player = Player(
            0,
            0,
            self.textures["player"],
        )
        self.sprites.append(self.player)
        self.debug_sprites.append(self.player.collider)
        self.debug_sprites.append(self.player.pivot_marker)

        self.mice_spawn_interval = 1  # сек
        self.mice_spawn_timer = self.mice_spawn_interval
        self.mice_caught_counter = 0
        self.mice_max = 1000

        self.score = TextOutlined(
            str(self.mice_caught_counter),
            self.window.width // 2,
            int(self.window.height * 0.9),
            font_size=100,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
        )
        self.text_objects.append(self.score)

        self.camera_player = arcade.Camera2D()
        self.fps_hud = TextOutlined(
            "",
            self.window.width * 0.1,
            int(self.window.height * 0.9),
            font_size=50,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
            anchor_x="left",
        )
        self.text_objects.append(self.fps_hud)

        self.mice_hud = TextOutlined(
            "",
            self.window.width * 0.9,
            int(self.window.height * 0.9),
            font_size=50,  # TODO: рассчитать от размера окна
            font_name=self.fonts[config.FONT_SCORE],
            anchor_x="right",
        )
        self.text_objects.append(self.mice_hud)

        self.make_world_bounds()

        self.is_debug = False

    def make_world_bounds(self) -> None:
        """Создает 4 стены вокруг мира."""
        obstacle = Obstacle(
            self.world_width / 2,
            self.world_height,
            self.world_width,
            self.world_height * 0.1,
        )  # верхняя
        self.obstacles.append(obstacle)
        obstacle = Obstacle(
            self.world_width / 2,
            0,
            self.world_width,
            self.world_height * 0.1,
        )  # нижняя
        self.obstacles.append(obstacle)
        obstacle = Obstacle(
            0,
            self.world_height / 2,
            self.world_height * 0.1,
            self.world_height,
        )  # левая
        self.obstacles.append(obstacle)
        obstacle = Obstacle(
            self.world_width,
            self.world_height / 2,
            self.world_height * 0.1,
            self.world_height,
        )  # правая
        self.obstacles.append(obstacle)

    def on_draw(self) -> None:
        """Сначала рисует все, а потом границы мира."""
        self.clear()
        self.camera_player.use()
        self.bg_sprites.draw()
        self.sprites.draw()
        self.obstacles.draw()

        if self.is_debug:
            self.debug_sprites.draw()

        self.camera_hud.use()
        for text_object in self.text_objects:
            text_object.draw()
        for button in self.buttons:
            button.on_draw()

    def setup(self) -> None:
        """Возвращает игру в исходное состояние."""
        self.sprites.clear()
        self.mice.clear()
        self.debug_sprites.clear()

        self.player.center_x = self.world_width / 2
        self.player.center_y = self.world_height / 2
        self.player.angle = 0
        self.sprites.append(self.player)
        self.debug_sprites.append(self.player.collider)
        self.debug_sprites.append(self.player.pivot_marker)

        self.mice_caught_counter = 0
        self.score.text = str(self.mice_caught_counter)
        self.mice_spawn_timer = self.mice_spawn_interval

    def on_key_press(self, symbol: int, _: int) -> None:
        """Система ввода: нажатие клавиш."""
        if symbol == arcade.key.ESCAPE:
            self.window.switch_view("menu")

        if symbol == arcade.key.D:
            self.player.turn_direction = 1
        if symbol == arcade.key.A:
            self.player.turn_direction = -1

        if symbol == arcade.key.W:
            self.player.move_direction = 1
        if symbol == arcade.key.S:
            self.player.move_direction = -1

        if symbol == arcade.key.SPACE:
            self.is_debug = not self.is_debug

    def on_key_release(self, symbol: int, _: int) -> None:
        """Система ввода: отпускание клавиш."""
        if symbol == arcade.key.D:
            self.player.turn_direction = 0
        if symbol == arcade.key.A:
            self.player.turn_direction = 0

        if symbol == arcade.key.W:
            self.player.move_direction = 0
        if symbol == arcade.key.S:
            self.player.move_direction = 0

    def on_update(self, delta_time: float) -> None:
        """Спавнит мышей, двигает игрока, удаляет пойманных мышей."""
        self.spawn_mouse(delta_time)
        for mouse in self.mice:
            mouse.move(self.player.center_x, self.player.center_y)

        self.sprites.update(delta_time)
        self.rotate_sprites()
        self.move_sprites()

        self._catch_mice()

        self.update_camera()

        self.fps_hud.text = f"FPS: {round(arcade.get_fps(config.FPS), 2)}"
        self.mice_hud.text = f"мышей: {len(self.mice)}"

    def move_sprites(self) -> None:
        """Двигает активные спрайты."""
        active_sprites: list[Player, Mouse] = [self.player, *self.mice]
        for sprite in active_sprites:
            if not sprite.d_x and not sprite.d_y:
                continue

            distance_to_go = math.hypot(sprite.d_x, sprite.d_y)
            steps = math.ceil(math.log2(max(distance_to_go, 2)))
            step_x = sprite.d_x / steps
            step_y = sprite.d_y / steps

            for _ in range(steps):
                old_x = sprite.center_x
                old_y = sprite.center_y

                sprite.center_x += step_x
                sprite.center_y += step_y

                if sprite.collider.collides_with_list(self.obstacles):
                    sprite.center_x = old_x
                    sprite.center_y = old_y
                    break

    def _catch_mice(self) -> None:
        """Ловит мышей."""
        mice_caught: list[Mouse] = arcade.check_for_collision_with_list(
            self.player,
            self.mice,
        )
        for mouse in mice_caught:
            self.window.sound_manager.play_sound("catch")
            mouse.remove_from_sprite_lists()
            self.mice_caught_counter += 1
            self.score.text = str(self.mice_caught_counter)

    def rotate_sprites(self) -> None:
        """Поворачивает активные спрайты."""
        active_sprites: list[Player, Mouse] = [self.player, *self.mice]
        for sprite in active_sprites:
            if not sprite.d_angle:
                continue

            total_steps = abs(math.ceil(sprite.d_angle))
            angle = sprite.d_angle / total_steps

            for _ in range(total_steps):
                old_angle = sprite.angle
                sprite.angle += angle
                if sprite.collider.collides_with_list(self.obstacles):
                    sprite.angle = old_angle
                    break

    def update_camera(self) -> None:
        """Камера игрока следует за игрком.

        Камера перестает двигаться, когда игрок пересечет середины крайних экранов.
        """
        cam_y = self.player.center_y

        min_x = self.window.width / 2
        cam_x = self.player.center_x
        max_x = self.world_width - self.window.width / 2

        min_y = self.window.height / 2
        cam_y = self.player.center_y
        max_y = self.world_height - self.window.height / 2

        cam_x = max(min_x, min(cam_x, max_x))
        cam_y = max(min_y, min(cam_y, max_y))
        self.camera_player.position = (cam_x, cam_y)

    def spawn_mouse(self, delta_time: float) -> None:
        """Спавн мыши.

        Создает спрайт с текстурой в случайных координатах
        (отступ 10% от каждого края).
        """
        self.mice_spawn_timer += delta_time
        if self.mice_spawn_timer < self.mice_spawn_interval:
            return

        if len(self.mice) >= self.mice_max:
            return

        self.mice_spawn_timer = 0
        x = random.randint(
            int(self.world_width * 0.1),
            int(self.world_width * 0.9),
        )
        y = random.randint(
            int(self.world_height * 0.1),
            int(self.world_height * 0.9),
        )
        texture = self.textures["mouse"]
        mouse = Mouse(x, y, texture, 0.1)
        self.sprites.append(mouse)
        self.mice.append(mouse)
        self.debug_sprites.append(mouse.collider)
        self.debug_sprites.append(mouse.pivot_marker)
