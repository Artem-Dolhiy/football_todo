"""Консольні команди: кожна команда — окрема функція do_<назва>.

Усі обробники мають однакову сигнатуру (data, argument) і повертають
True (продовжувати діалог) або False (вийти).
"""
import config
import core


def parse_category(text):
    """Знаходить категорію за назвою без урахування регістру; None, якщо немає."""
    for category in config.CATEGORIES:
        if category.lower() == text.lower():
            return category
    return None


def parse_number(argument):
    """Перетворює рядок на ціле число.

    :raises ValueError: якщо це не ціле число
    """
    try:
        return int(argument)
    except ValueError:
        raise ValueError("Введіть цілий номер завдання")


def make_bar(value, width=20):
 
    span = config.MAX_RATING - config.MIN_RATING
    filled = round((value - config.MIN_RATING) / span * width)
    return "█" * filled + "░" * (width - filled)


def do_add(data, argument):
    """add <категорія> <текст> — додає завдання."""
    parts = argument.split(maxsplit=1)
    if len(parts) < 2:
        print("\tФормат: add <категорія> <текст>")
        print("\tКатегорії:", ", ".join(config.CATEGORIES))
        return True
    category = parse_category(parts[0])
    if category is None:
        print("\tНевідома категорія. Доступні:", ", ".join(config.CATEGORIES))
        return True
    core.add_task(data, parts[1], category)
    print(f"Додано: [{category}] {parts[1].strip()}")
    return True


def do_show(data, argument):
    """show — показує всі завдання."""
    if not data["tasks"]:
        print("\tСписок порожній")
    for number, task in enumerate(data["tasks"], start=1):
        print(f"{number} -- {core.format_task(task)}")
    return True


def do_remove(data, argument):
    """remove <номер> — видаляє завдання."""
    task = core.remove_task(data, parse_number(argument))
    print(f'Видалено: "{task["title"]}"')
    return True


def do_complete(data, argument):
    """complete <номер> — виконує завдання і підвищує рейтинг."""
    task, gained = core.complete_task(data, parse_number(argument))
    card = core.get_card(data)
    print(f'Виконано: "{task["title"]}"')
    print(f"{task['category']}: +{gained} (тепер {card['stats'][task['category']]})")
    print(f"Загальний рейтинг: {card['overall']} ({card['rank']})")
    return True


def do_card(data, argument):
    """card — показує картку футболіста."""
    card = core.get_card(data)
    print(f"=== {card['name']} ===")
    print(f"Загальний рейтинг: {card['overall']} ({card['rank']})")
    for category, value in card["stats"].items():
        print(f"{category.ljust(12)} {make_bar(value)} {value}")
    return True


def do_categories(data, argument):
    """categories — показує список категорій."""
    print("Категорії:", ", ".join(config.CATEGORIES))
    return True


def do_exit(data, argument):
    """exit — завершує діалог."""
    return False


# Таблиця команд: назва -> функція-обробник
COMMANDS = {
    "add": do_add,
    "show": do_show,
    "remove": do_remove,
    "complete": do_complete,
    "card": do_card,
    "categories": do_categories,
    "exit": do_exit,
}


def dispatch(data, user_action):
    """Виконує одну команду з рядка введення.

    :return: True — продовжувати діалог, False — вийти
    """
    parts = user_action.strip().split(maxsplit=1)
    if not parts:
        print("Введіть команду")
        return True
    command = parts[0].lower()
    argument = parts[1] if len(parts) > 1 else ""

    handler = COMMANDS.get(command)
    if handler is None:
        print("Невідома команда")
        return True

    try:
        return handler(data, argument)
    except ValueError as error:   # некоректне число, порожній текст тощо
        print(f"\t{error}")
        return True
    except IndexError:            # номер поза межами списку
        print("\tНевірний номер завдання")
        return True
