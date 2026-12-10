from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
from chatbot import BookstoreBot

st.set_page_config(page_title="PageTurner Books Support", page_icon="📚", layout="centered")
st.html('<style>[data-testid="stCaptionContainer"] { opacity: 1; }</style>')
st.title("PageTurner Books")
st.write("Instant answers on store hours, returns, shipping, and order tracking.")
st.divider()

if "bot" not in st.session_state:
    st.session_state.bot = BookstoreBot()
    st.session_state.messages = []


def answer(text):
    result = st.session_state.bot.get_response(text)
    st.session_state.messages.append({"role": "user", "content": text})
    st.session_state.messages.append({"role": "assistant", "content": result["reply"], "result": result})


def queue_question():
    st.session_state.pending_question = st.session_state.quick_question
    st.session_state.quick_question = None


def clear_conversation():
    st.session_state.bot = BookstoreBot()
    st.session_state.messages = []
    st.session_state.pop("pending_question", None)
    st.session_state.quick_question = None


inspect = st.sidebar.toggle("Show Rule & Context Inspector", value=False)
st.sidebar.button("Clear Conversation", on_click=clear_conversation, width="stretch")

pending = st.session_state.pop("pending_question", None)
if pending:
    answer(pending)

if not st.session_state.messages:
    with st.chat_message("assistant", avatar=":material/support_agent:"):
        st.write("Welcome to PageTurner Books. How can I help you today?")

for message in st.session_state.messages:
    avatar = ":material/person:" if message["role"] == "user" else ":material/support_agent:"
    with st.chat_message(message["role"], avatar=avatar):
        st.write(message["content"])
        if inspect and "result" in message:
            result = message["result"]
            fixes = ", ".join(result["typos"]) or "None"
            context = "Used" if result["used_context"] else "Direct match"
            st.caption(f"Intent: {result['intent']} | Typo Fixes: {fixes} | Context: {context}")

st.pills("Quick questions", ["What are your opning hours?", "What about Sundays?",
                            "Can I return a book I ordered?", "How much is shipping?"],
         selection_mode="single", key="quick_question", on_change=queue_question)
prompt = st.chat_input("Ask about orders, returns, hours, or books...")
if prompt:
    answer(prompt)
    st.rerun()
