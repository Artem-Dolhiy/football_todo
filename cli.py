"""Консольна версія (лабораторна №1): діалог або команда під час запуску.

Приклади:
    python cli.py                        -> діалог (REPL)
    python cli.py add Фізика Пробіжка 5 км
    python cli.py show
    python cli.py complete 1
    python cli.py card
"""
import argparse
import sys

import commands
import config
import functions


def repl():
    """Читає введення й передає кожну команду диспетчеру."""
    data = functions.load_data()
    while True:
        user_action = input("add, show, remove, complete, card, categories, exit: ")
        if not commands.dispatch(data, user_action):
            break


def build_parser():
    """Створює парсер аргументів командного рядка."""
    parser = argparse.ArgumentParser(
        prog="python cli.py", description="To-Do лист футболіста: діалог або команда."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Додати завдання")
    # type=str.capitalize дозволяє писати «фізика» малими літерами
    p_add.add_argument("category", type=str.capitalize, choices=config.CATEGORIES)
    p_add.add_argument("text", nargs="+", help="Текст завдання (одне або більше слів)")

    sub.add_parser("show", help="Показати список")
    p_remove = sub.add_parser("remove", help="Видалити завдання")
    p_remove.add_argument("number", type=int, help="Номер завдання (1..n)")
    p_complete = sub.add_parser("complete", help="Виконати завдання")
    p_complete.add_argument("number", type=int, help="Номер завдання (1..n)")
    sub.add_parser("card", help="Показати картку футболіста")
    sub.add_parser("categories", help="Показати категорії")
    sub.add_parser("repl", help="Запустити діалог")
    return parser


def run_from_args(args):
    """Передає розібрану команду наявній логіці (commands.dispatch)."""
    if args.command == "repl":
        repl()
        return
    data = functions.load_data()
    if args.command == "add":
        commands.dispatch(data, f"add {args.category} {' '.join(args.text)}")
    elif args.command in ("remove", "complete"):
        commands.dispatch(data, f"{args.command} {args.number}")
    else:  # show, card, categories
        commands.dispatch(data, args.command)


def main():
    if len(sys.argv) == 1:
        repl()
        return
    run_from_args(build_parser().parse_args())


if __name__ == "__main__":
    main()
    print("Бувай!")
