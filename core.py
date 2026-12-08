"""Уся логіка застосунку: завдання та рейтинг футболіста.


"""
import config
import functions


def clamp(value):
    """Обмежує значення рейтингу діапазоном MIN_RATING..MAX_RATING."""
    return max(config.MIN_RATING, min(config.MAX_RATING, value))


def calc_overall(stats):
    """Рахує загальний рейтинг як середнє арифметичне всіх показників.

    :param stats: словник {категорія: значення}
    :return: ціле число від 50 до 99
    """
    average = sum(stats.values()) / len(stats)
    return clamp(int(average + 0.5))  # звичайне округлення «від .5 вгору»


def get_rank(overall):
    """Повертає статус футболіста за загальним рейтингом."""
    if overall < 60:
        return "Резерв"
    if overall < 70:
        return "Ротація"
    if overall < 80:
        return "Основний склад"
    if overall < 90:
        return "Зірка"
    return "Легенда"


def get_card(data):
    """Формує дані картки футболіста.

    :param data: словник з даними
    :return: {"name", "stats", "overall", "rank"}
    """
    stats = data["player"]["stats"]
    overall = calc_overall(stats)
    return {
        "name": data["player"]["name"],
        "stats": dict(stats),
        "overall": overall,
        "rank": get_rank(overall),
    }


def _check_number(data, number):
    """Кидає IndexError, якщо завдання з таким номером немає."""
    if number < 1 or number > len(data["tasks"]):
        raise IndexError


def add_task(data, title, category):
    """Додає нове завдання й зберігає дані.

    :raises ValueError: порожній текст або невідома категорія
    """
    title = title.strip()
    if not title:
        raise ValueError("Введіть текст завдання")
    if category not in config.CATEGORIES:
        raise ValueError("Невідома категорія. Доступні: " + ", ".join(config.CATEGORIES))
    data["tasks"].append({"title": title, "category": category, "done": False})
    functions.save_data(data)


def remove_task(data, number):
    """Видаляє завдання за номером; рейтинг не змінюється.

    :return: видалене завдання (словник)
    :raises IndexError: немає завдання з таким номером
    """
    _check_number(data, number)
    task = data["tasks"].pop(number - 1)
    functions.save_data(data)
    return task


def complete_task(data, number):
    """Позначає завдання виконаним і підвищує відповідний показник.

    :return: кортеж (завдання, на скільки зріс показник)
    :raises IndexError: немає завдання з таким номером
    :raises ValueError: завдання вже виконане (щоб не накручувати рейтинг)
    """
    _check_number(data, number)
    task = data["tasks"][number - 1]
    if task["done"]:
        raise ValueError("Це завдання вже виконане")
    stats = data["player"]["stats"]
    old_value = stats[task["category"]]
    stats[task["category"]] = clamp(old_value + config.POINTS_PER_TASK)
    task["done"] = True
    functions.save_data(data)
    return task, stats[task["category"]] - old_value


def format_task(task):
    """Повертає завдання одним рядком для відображення у списку."""
    mark = "✔" if task["done"] else "○"
    return f"{mark} [{task['category']}] {task['title']}"
