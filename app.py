# app.py
# Author: Breanna Ramirez

import streamlit as st

from agent import SupportChatbot
from database import (
    all_orders,
    approve_request,
    create_tables,
    product_names,
    reject_request,
    restock,
    status_report,
    waiting_requests,
)
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import LittleCrumbTools

COURSE_MODEL = "Course model, keyword rules if it is down"
KEYWORDS_ONLY = "Keyword rules only (no AI)"


def make_model(choice):
    """Return the model the sidebar asks for."""
    if choice == KEYWORDS_ONLY:
        return KeywordModel()
    return FallbackModel(OllamaModel(MODEL_NAME), KeywordModel())


def show(text):
    """Display text without treating dollar signs as math."""
    st.markdown(text.replace("$", "\\$"))


# Sidebar
create_tables(DB_FILE)
st.title("Little Crumb Bakery")
choice = st.sidebar.radio("Model", [COURSE_MODEL, KEYWORDS_ONLY])

st.sidebar.caption(
    "If Ollama is not running, the keyword rules answer instead. "
    "They can look things up but cannot file a pickup-time change."
)

# Create the chatbot once per session
if "bot" not in st.session_state:
    tools = LittleCrumbTools(DB_FILE)
    st.session_state.bot = SupportChatbot("Crumb", INSTRUCTIONS, tools, KeywordModel())

bot = st.session_state.bot
bot.model = make_model(choice)

# Tabs
chat_tab, staff_tab = st.tabs(["Chat", "Staff"])

# Chat tab
with chat_tab:
    for message in bot.history:
        if message["role"] != "tool":
            with st.chat_message(message["role"]):
                show(message["content"])

    user_message = st.chat_input(
        "Ask Crumb about an order, product stock, or a pickup-time change"
    )

    if user_message:
        with st.spinner("Crumb is thinking..."):
            bot.respond(user_message)
        st.rerun()


# Staff tab
with staff_tab:
    if "notice" in st.session_state:
        st.success(st.session_state.notice)
        del st.session_state.notice

    # Pickup-time change requests
    st.subheader("Waiting for approval")
    waiting = waiting_requests(DB_FILE)

    if waiting == []:
        st.write("Nothing is waiting.")

    for request in waiting:
        number = request["number"]
        text_col, approve_col, reject_col = st.columns([4, 1, 1])

        text_col.text(
            f"Request {number}: {request['order_id']} to {request['new_value']}"
        )

        if approve_col.button("Approve", key=f"approve{number}"):
            st.session_state.notice = approve_request(DB_FILE, number)
            st.rerun()

        if reject_col.button("Reject", key=f"reject{number}"):
            st.session_state.notice = reject_request(DB_FILE, number)
            st.rerun()

    # Current orders
    st.subheader("Orders")
    st.dataframe(all_orders(DB_FILE))

    # Order status report
    st.subheader("Orders by status")
    st.dataframe(status_report(DB_FILE))

    # Product stock edit form
    st.subheader("Restock a product")

    with st.form("restock"):
        name = st.selectbox("Product", product_names(DB_FILE))
        stock = st.number_input("New stock", min_value=0, step=1)

        if st.form_submit_button("Save"):
            restock(DB_FILE, name, int(stock))
            st.session_state.notice = f"The {name} now has {int(stock)} in stock."
            st.rerun()
