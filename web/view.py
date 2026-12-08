"""Вигляд веб-застосунку: дві сторінки, що перемикаються в бічній панелі."""
import streamlit as st

import config
import core
from web.controller import get_data, create_task, finish_task, delete_task


def flash(message):
    """Запам'ятовує повідомлення, щоб показати його після st.rerun()."""
    st.session_state["message"] = message


def show_flash():
    """Показує й одразу забуває збережене повідомлення."""
    message = st.session_state.pop("message", None)
    if message:
        st.success(message)


def render_card_page():
    """Сторінка «Картка футболіста»."""
    card = core.get_card(get_data())
    st.header(card["name"])
    st.metric("Загальний рейтинг", card["overall"], card["rank"], delta_color="off")
    span = config.MAX_RATING - config.MIN_RATING
    for category, value in card["stats"].items():
        st.write(f"**{category}** — {value}")
        st.progress((value - config.MIN_RATING) / span)


def render_tasks_page():
    """Сторінка «Завдання»: форма додавання та список завдань."""
    st.header("Завдання")
    show_flash()
    revision = st.session_state.setdefault("revision", 0)

    with st.form("add_form", clear_on_submit=True):
        category = st.selectbox("Категорія", config.CATEGORIES)
        title = st.text_input("Нове завдання")
        submitted = st.form_submit_button("Додати")
    if submitted:
        try:
            create_task(title, category)
        except ValueError as error:
            st.error(str(error))
        else:
            st.session_state["revision"] += 1
            st.rerun()

    tasks = get_data()["tasks"]
    if not tasks:
        st.info("Список порожній")
    for number, task in enumerate(tasks, start=1):
        col_text, col_done, col_del = st.columns([5, 2, 2])
        col_text.write(f"{number}. {core.format_task(task)}")
        # key містить revision, щоб після змін кнопки не «злипалися»
        if col_done.button("Виконати", key=f"done_{revision}_{number}", disabled=task["done"]):
            try:
                done_task, gained = finish_task(number)
            except (ValueError, IndexError) as error:
                st.error(str(error) or "Такого завдання вже немає")
            else:
                flash(f"{done_task['category']} +{gained}")
                st.session_state["revision"] += 1
                st.rerun()
        if col_del.button("Видалити", key=f"del_{revision}_{number}"):
            try:
                delete_task(number)
            except IndexError:
                st.error("Такого завдання вже немає")
            else:
                st.session_state["revision"] += 1
                st.rerun()


def render_app():
    """Точка входу: вибір сторінки."""
    st.set_page_config(page_title="Футбольний To-Do", page_icon="⚽")
    page = st.sidebar.radio("Сторінка", ["Завдання", "Картка футболіста"])
    if page == "Завдання":
        render_tasks_page()
    else:
        render_card_page()
