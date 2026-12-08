"""Робота зі сховищем: читання та запис даних у JSON-файл.

Структура файлу:
{
    "player": {"name": "...", "stats": {"Фізика": 50, ...}},
    "tasks":  [{"title": "...", "category": "Фізика", "done": false}, ...]
}
"""
import json
import os

import config


def default_data():
    """Повертає порожні дані: новий футболіст зі стартовим рейтингом і без завдань."""
    return {
        "player": {
            "name": config.PLAYER_NAME,
            "stats": {category: config.MIN_RATING for category in config.CATEGORIES},
        },
        "tasks": [],
    }


def _is_valid(data):
    """Перевіряє, що прочитаний JSON має очікувану структуру.

    :param data: об'єкт, отриманий після json.load
    :return: True, якщо структура коректна
    """
    return (
        isinstance(data, dict)
        and isinstance(data.get("player"), dict)
        and isinstance(data["player"].get("stats"), dict)
        and all(c in data["player"]["stats"] for c in config.CATEGORIES)
        and isinstance(data.get("tasks"), list)
    )


def load_data(filepath=config.FILEPATH):
    """Зчитує JSON-файл і повертає словник з даними.

    Якщо файлу немає — повертає нові дані.
    Якщо файл пошкоджений — перейменовує його в *.broken (щоб не втратити)
    і повертає нові дані.

    :param filepath: шлях до JSON-файлу
    :return: словник {"player": ..., "tasks": ...}
    """
    if not os.path.exists(filepath):
        return default_data()
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError:
        data = None
    if not _is_valid(data):
        os.replace(filepath, filepath + ".broken")
        return default_data()
    return data


def save_data(data, filepath=config.FILEPATH):
    """Записує дані у JSON-файл (створює папку data, якщо її немає).

    :param data: словник з даними
    :param filepath: шлях до JSON-файлу
    """
    folder = os.path.dirname(filepath)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as file:
        # ensure_ascii=False — щоб українські літери не перетворювалися на \uXXXX
        json.dump(data, file, ensure_ascii=False, indent=4)
