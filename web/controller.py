"""Контролер: прошарок між веб-інтерфейсом і логікою (core).

Кожен виклик заново читає дані з файлу, бо Streamlit перезапускає скрипт
після кожної дії користувача.
"""
import core
import functions


def get_data():
    """Повертає актуальні дані з JSON-файлу."""
    return functions.load_data()


def create_task(title, category):
    """Додає завдання (може кинути ValueError)."""
    core.add_task(get_data(), title, category)


def finish_task(number):
    """Виконує завдання; повертає (завдання, приріст показника)."""
    return core.complete_task(get_data(), number)


def delete_task(number):
    """Видаляє завдання."""
    return core.remove_task(get_data(), number)
