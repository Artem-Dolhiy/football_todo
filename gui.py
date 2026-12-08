
"""
Ліворуч — картка футболіста зі шкалами, праворуч — список завдань.
"""
import FreeSimpleGUI as sg

import config
import core
import functions

BAR_MAX = config.MAX_RATING - config.MIN_RATING  # довжина шкали


def build_card_frame(data):
    """Створює рамку з карткою футболіста (ім'я, рейтинг, 4 шкали)."""
    rows = [
        [sg.Text(data["player"]["name"], font=("Helvetica", 20, "bold"))],
        [sg.Text("", key="overall", font=("Helvetica", 16))],
    ]
    for category in config.CATEGORIES:
        rows.append([
            sg.Text(category, size=(12, 1)),
            sg.ProgressBar(BAR_MAX, orientation="h", size=(20, 18), key=f"bar_{category}"),
            sg.Text("", size=(3, 1), key=f"val_{category}"),
        ])
    return sg.Frame("Картка футболіста", rows)


def build_tasks_frame():
    """Створює рамку зі списком завдань і кнопками."""
    return sg.Frame("Завдання", [
        [sg.Combo(config.CATEGORIES, default_value=config.CATEGORIES[0],
                  readonly=True, key="category", size=(12, 1))],
        [sg.Input(key="title", size=(30, 1)), sg.Button("Додати", key="add")],
        [sg.Listbox(values=[], key="tasks", size=(45, 10))],
        [
            sg.Button("Виконати", key="complete"),
            sg.Button("Видалити", key="remove"),
            sg.Button("Вихід", key="exit"),
        ],
    ])


def refresh(window, data):
    """Оновлює картку й список завдань відповідно до поточних даних."""
    card = core.get_card(data)
    window["overall"].update(f"Рейтинг: {card['overall']} ({card['rank']})")
    for category, value in card["stats"].items():
        window[f"bar_{category}"].update(current_count=value - config.MIN_RATING)
        window[f"val_{category}"].update(str(value))
    window["tasks"].update(values=[core.format_task(t) for t in data["tasks"]])


def selected_number(window):
    """Повертає номер (з 1) вибраного завдання або None."""
    indexes = window["tasks"].get_indexes()
    return indexes[0] + 1 if indexes else None


def main():
    data = functions.load_data()
    layout = [[build_card_frame(data), build_tasks_frame()]]
    window = sg.Window("Футбольний To-Do", layout, font=("Helvetica", 14), finalize=True)
    refresh(window, data)

    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, "exit"):
            break
        try:
            if event == "add":
                core.add_task(data, values["title"], values["category"])
                window["title"].update("")
            elif event in ("remove", "complete"):
                number = selected_number(window)
                if number is None:
                    sg.popup_error("Оберіть завдання")
                    continue
                if event == "remove":
                    core.remove_task(data, number)
                else:
                    task, gained = core.complete_task(data, number)
                    sg.popup(f"{task['category']} +{gained}")
        except (ValueError, IndexError) as error:
            sg.popup_error(str(error) or "Невірний номер завдання")
            continue
        refresh(window, data)

    window.close()


if __name__ == "__main__":
    main()
