# app.py
# Author: Jason Nguyen

import streamlit as st

from agent import SupportChatbot
from database import (
    all_appointments,
    appointment_status_report,
    approve_request,
    create_tables,
    reject_request,
    service_names,
    set_service_price,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import NailSalonTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Write text in the page without treating prices as math."""
    st.markdown(text.replace("$", "\\$"))


create_tables(DB_FILE)
st.title("Lily Nail Salon")

choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])
st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file an appointment change."
)

if "bot" not in st.session_state:
    tools = NailSalonTools(DB_FILE)
    st.session_state.bot = SupportChatbot("Lily", INSTRUCTIONS, tools, KeywordModel())

bot = st.session_state.bot
bot.model = make_model(choice)

chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask Lily about a service, appointment, or appointment change"
    )

    if user_message:
        with st.spinner("Lily is thinking..."):
            bot.respond(user_message)
        st.rerun()

with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['appointment_id']} to {request['new_time']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    st.subheader("Appointments")
    st.dataframe(all_appointments(DB_FILE))

    st.subheader("Appointments by status")
    st.dataframe(appointment_status_report(DB_FILE))

    st.subheader("Update a service price")

    with st.form("update_price"):
        name = st.selectbox("Service", service_names(DB_FILE))
        price = st.number_input("New price", min_value=0.0, step=0.01)

        if st.form_submit_button("Save"):
            set_service_price(DB_FILE, name, price)
            st.session_state.notice = f"The {name} now costs ${price:.2f}."
            st.rerun()
