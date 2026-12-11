"""Модуль импорта компонентов приложения."""

from .app import App
from .assets_manager import AssetsManager
from .sound_manager import SoundManager
from .window import Window

__all__ = [
    "App",
    "AssetsManager",
    "SoundManager",
    "Window",
]
