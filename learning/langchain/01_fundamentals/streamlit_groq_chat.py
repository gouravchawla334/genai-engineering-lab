import os
import sys
from pathlib import Path
from dotenv import load_dotenv
import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq

# ---------------------------------------------------------------------------
# 1. Environment & API Key Setup
# ---------------------------------------------------------------------------
# Project root se .env load karein taaki kisi bhi folder se run karne par key mil jaye
PROJECT_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# ---------------------------------------------------------------------------
# 2. Reusable LangChain Functions (Inko non-Streamlit scripts mein bhi import kar sakte hain)
# ---------------------------------------------------------------------------
def build_llm(model_name: str = "openai/gpt-oss-20b", temperature: float = 0.2) -> ChatGroq:
    """
    LangChain ChatGroq model instance banata hai.
    Ye function Streamlit UI se alag rakha gaya hai taaki business logic reusable rahe.
    """
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY .env file mein nahi mili.")

    return ChatGroq(
        model=model_name,
        api_key=GROQ_API_KEY,
        temperature=temperature,
    )


def format_history_for_langchain(chat_history: list[dict], system_prompt: str) -> list:
    """
    UI ke simple list-of-dicts format ko LangChain ke typed message objects mein convert karta hai.
    """
    messages = [SystemMessage(content=system_prompt)]

    for msg in chat_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))

    return messages


def stream_langchain_reply(
    llm: ChatGroq,
    chat_history: list[dict],
    system_prompt: str,
):
    """
    Same core LangChain streaming function:
    History + system prompt leta hai aur tokens ko chunk-by-chunk yield karta hai.
    Streamlit ka st.write_stream() is generator ko directly consume kar sakta hai.
    """
    lc_messages = format_history_for_langchain(chat_history, system_prompt)

    for chunk in llm.stream(lc_messages):
        if chunk.content:
            yield chunk.content


# ---------------------------------------------------------------------------
# 3. Streamlit UI & Session State
# ---------------------------------------------------------------------------
def main() -> None:
    # Page configuration hamesha pehla Streamlit command hona chahiye
    st.set_page_config(
        page_title="LangChain + Groq Learning App",
        page_icon="⚡",
        layout="centered",
    )

    st.title("⚡ LangChain + Groq with Streamlit")
    st.caption("Same LangChain helper functions power the UI and can be reused in plain Python scripts.")

    # API key missing ho toh yahin clear message dikha kar stop karein
    if not GROQ_API_KEY:
        st.error("`GROQ_API_KEY` missing hai. Apni `.env` file mein `GROQ_API_KEY=...` set karein.")
        st.stop()

    # Sidebar controls: model aur temperature runtime par badalne ke liye
    with st.sidebar:
        st.header("Settings")
        model_name = st.selectbox(
            "Select Groq Model",
            options=[
                "openai/gpt-oss-20b",
                "qwen/qwen3.8-27b",
                "openai/gpt-oss-120b",
            ],
            index=0,
        )
        temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.1)
        system_prompt = st.text_area(
            "System Instruction",
            value="You are a concise, practical Python and LangChain tutor.",
            height=90,
        )

        # Chat history reset karne ka button
        if st.button("Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    # Streamlit har interaction par script top-to-bottom dobara chalata hai.
    # Isliye chat messages ko st.session_state mein persist karte hain.
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Purane messages ko screen par render karein
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # User input box (screen ke bottom mein fix rehta hai)
    user_input = st.chat_input("Ask anything about Python or LangChain...")

    if user_input:
        # 1. User message ko session state mein save aur UI mein show karein
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # 2. LangChain LLM banayein aur streaming response ko UI mein render karein
        try:
            llm = build_llm(model_name=model_name, temperature=temperature)

            with st.chat_message("assistant"):
                # st.write_stream() generator se aane wale chunks ko live type karta hai
                # aur poora text complete hone par final string return karta hai
                full_reply = st.write_stream(
                    stream_langchain_reply(
                        llm=llm,
                        chat_history=st.session_state.messages,
                        system_prompt=system_prompt,
                    )
                )

            # 3. Assistant ka complete reply history mein save karein taaki agle turn mein context rahe
            st.session_state.messages.append({"role": "assistant", "content": full_reply})

        except Exception as exc:
            st.error(f"Error calling Groq via LangChain: {exc}")


if __name__ == "__main__":
    # Agar koi galti se `python file.py` se chalaye toh helpful hint de
    if not os.environ.get("STREAMLIT_SERVER_PORT") and "streamlit" not in sys.argv[0].lower():
        print("Tip: Run with `streamlit run learning/langchain/01_fundamentals/streamlit_groq_chat.py`")
    main()