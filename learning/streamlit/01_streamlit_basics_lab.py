"""
Streamlit Core Reference Guide

How to run:
    streamlit run streamlit_core_reference.py

Core Mental Model of Streamlit:
    Streamlit executes this entire Python script from top to bottom every single time:
    1. A user opens or refreshes the page.
    2. A user interacts with any widget (clicks a button, types in an input, moves a slider).
    Because normal Python variables reset on every rerun, Streamlit provides `st.session_state`
    to remember values and `@st.cache_data` / `@st.cache_resource` to avoid re-running slow code.
"""

import time
import pandas as pd
import streamlit as st

# ===========================================================================
# 1. PAGE CONFIGURATION
# ===========================================================================
# `st.set_page_config` configures browser tab title, icon, and page width.
# RULE: This MUST be the very first `st.*` command executed in your script.
# - layout="wide" uses the full screen width (best for dashboards, data tables, and chat + debug views).
# - layout="centered" keeps content in a narrow center column (best for simple chat apps or forms).
st.set_page_config(
    page_title="Streamlit Core Reference Lab",
    layout="wide",
)

# `st.title` renders the main H1 heading at the top of the page.
st.title("Streamlit Core Reference Lab")

# `st.caption` renders small, muted helper text underneath titles or widgets.
st.caption("Complete reference for Streamlit state, caching, layouts, chat interfaces, and AI workflows.")


# ===========================================================================
# 2. CACHING (@st.cache_data & @st.cache_resource)
# ===========================================================================
# Why caching exists:
# Since the entire script reruns on every user click, loading CSVs, calling external APIs,
# or initializing LLM clients on every rerun would make the app slow and expensive.

# `@st.cache_data`:
# - Use for serializable data: pandas DataFrames, lists, dicts, strings, API JSON responses.
# - How it works: Streamlit hashes the function name and input arguments (`rows`).
#   If called again with the same `rows`, it skips the function body and returns a cached copy.
# - LangChain / LangGraph use case: Caching document loader outputs, parsed PDFs, or static embeddings lookups.
@st.cache_data(show_spinner="Loading sample dataset...")
def load_sample_dataframe(rows: int = 10) -> pd.DataFrame:
    time.sleep(0.5)  # Runs ONLY on the first call for a given `rows` value.
    return pd.DataFrame(
        {
            "step": range(1, rows + 1),
            "score": [i * 10 for i in range(1, rows + 1)],
            "status": ["pass" if i % 2 == 0 else "review" for i in range(1, rows + 1)],
        }
    )


# `@st.cache_resource`:
# - Use for global, unserializable, or heavy singleton objects:
#   Database connections, vector store clients (Chroma/FAISS), LangChain LLM objects (`ChatGroq`),
#   or compiled LangGraph state machines (`graph = workflow.compile()`).
# - How it works: Runs once and returns the exact same object reference in memory across all reruns.
@st.cache_resource
def get_shared_counter_store() -> dict:
    # In a real AI app, replace this with:
    # return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)
    # or: return build_and_compile_langgraph()
    return {"clicks": 0}


# ===========================================================================
# 3. SESSION STATE (Persisting Data Across Reruns)
# ===========================================================================
# Why `st.session_state` exists:
# If you write `notes = []` at the top of the script, it gets overwritten to `[]` on every button click.
# `st.session_state` is a dictionary-like object that persists across reruns for a single browser tab session.
#
# Pattern: Always check `if "key" not in st.session_state:` before initializing.
if "notes" not in st.session_state:
    st.session_state.notes = ["Learn st.session_state", "Practice layouts and forms"]

if "form_submissions" not in st.session_state:
    st.session_state.form_submissions = []

# Essential for LangChain / LangGraph chat apps: stores conversation history across reruns.
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hello! Ask me anything to test st.chat_message and st.chat_input."}
    ]

# Used in Section 7 to demonstrate programmatic reruns (`st.rerun()`).
if "approved_steps" not in st.session_state:
    st.session_state.approved_steps = 0


# ===========================================================================
# 4. SIDEBAR & INPUT WIDGETS
# ===========================================================================
# `with st.sidebar:` places all indented widgets inside a collapsible left-hand panel.
# Ideal for configuration parameters: model selection, temperature slider, API key input, or reset buttons.
with st.sidebar:
    st.header("Controls and Inputs")

    # Every widget returns its current value on every rerun.
    user_name = st.text_input("Your Name", value="Learner")

    topic = st.selectbox(
        "Current Focus",
        options=["State Management", "Caching", "Layouts", "Chat and LangGraph"],
    )

    # `st.slider` returns an int or float depending on min/max/value types.
    confidence = st.slider("Confidence Level (1-10)", min_value=1, max_value=10, value=5)

    # `st.toggle` renders a boolean switch (True/False).
    show_debug = st.toggle("Show Session State Debug", value=False)

    # `st.button` returns True ONLY on the single rerun triggered by clicking it, then resets to False.
    # `use_container_width=True` stretches the button to fill the sidebar width.
    if st.button("Reset Notes", type="secondary", use_container_width=True):
        st.session_state.notes = []
        # `st.toast` shows a brief, non-blocking pop-up notification in the bottom-right corner.
        st.toast("Notes cleared.")


# ===========================================================================
# 5. LAYOUT: COLUMNS, METRICS & TABS
# ===========================================================================
# `st.columns(3)` splits the horizontal space into 3 equal-width vertical containers.
# You can also pass ratios like `st.columns([2, 1])` for a 2:1 width split.
col1, col2, col3 = st.columns(3)
with col1:
    # `st.metric` displays a KPI card with a label, large primary value, and optional delta indicator.
    st.metric(label="Learner", value=user_name)
with col2:
    st.metric(label="Focus Topic", value=topic)
with col3:
    st.metric(label="Confidence", value=f"{confidence}/10", delta="+1 target")

# `st.divider()` draws a clean horizontal line across the container.
st.divider()

# `st.tabs` organizes content into switchable views without leaving the page.
# NOTE: Streamlit executes code inside ALL tabs on every rerun; tabs only control visual display.
tab_chat, tab_notes, tab_form, tab_data, tab_advanced = st.tabs(
    [
        "1. Chat UI (LangChain/LangGraph)",
        "2. State and Streaming",
        "3. Forms",
        "4. Caching and Tables",
        "5. Essential Missing Features",
    ]
)


# ===========================================================================
# TAB 1: CHAT UI (`st.chat_message` & `st.chat_input`) - CRITICAL FOR AI APPS
# ===========================================================================
with tab_chat:
    st.subheader("Chat Interface for LangChain and LangGraph")
    st.caption("Uses st.chat_message for message bubbles and st.chat_input for user prompts.")

    # Step 1: Render all previous messages stored in `st.session_state.chat_messages`.
    # Because the script reruns after every message, this loop redraws the conversation history.
    for msg in st.session_state.chat_messages:
        # `st.chat_message` accepts "user", "assistant", or custom role strings.
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Step 2: `st.chat_input` renders a fixed prompt bar at the bottom of the screen/container.
    # Using the walrus operator (`:=`) checks if the user submitted a prompt on this rerun.
    # Note: Unlike `st.text_input`, `st.chat_input` automatically clears itself after submission.
    if prompt := st.chat_input("Type a message to simulate an AI agent..."):
        # 2a. Save and display the user's message immediately.
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 2b. Stream the assistant's response inside an assistant chat bubble.
        with st.chat_message("assistant"):
            def simulated_agent_stream(user_prompt: str):
                # In LangChain, replace this generator with:
                # for chunk in chain.stream({"input": user_prompt}):
                #     yield chunk.content
                reply = (
                    f"Received: '{user_prompt}'. In LangChain or LangGraph, "
                    f"you pass your LLM or graph token stream directly into st.write_stream()."
                )
                for word in reply.split(" "):
                    yield word + " "
                    time.sleep(0.05)

            # `st.write_stream` renders tokens incrementally as they arrive and returns the full final string.
            full_response = st.write_stream(simulated_agent_stream(prompt))

        # 2c. Append the completed assistant reply to session_state so it persists on future reruns.
        st.session_state.chat_messages.append({"role": "assistant", "content": full_response})


# ===========================================================================
# TAB 2: SESSION STATE, STREAMING & STATUS CONTAINERS
# ===========================================================================
with tab_notes:
    st.subheader("Session State and Live Execution Status")

    new_note = st.text_input("Add a learning note", placeholder="e.g., Understand rerun behavior")
    add_clicked = st.button("Add Note", type="primary")

    # Mutate `st.session_state` when the button is clicked.
    if add_clicked and new_note.strip():
        st.session_state.notes.append(new_note.strip())
        st.success("Note added to st.session_state.notes.")
    elif add_clicked:
        st.warning("Please enter a non-empty note first.")

    st.markdown("**Saved Notes:**")
    if st.session_state.notes:
        for idx, note in enumerate(st.session_state.notes, start=1):
            st.write(f"{idx}. {note}")
    else:
        st.info("No notes yet. Add one above or click Reset Notes in the sidebar.")

    st.divider()
    st.markdown("**Multi-Step Agent Progress (`st.status` + `st.write_stream`):**")

    def fake_token_generator(name: str, current_topic: str):
        sample_text = (
            f"Hi {name}, practicing {current_topic} in Streamlit helps keep UI code clean "
            f"before connecting real APIs or LangGraph workflows."
        )
        for word in sample_text.split(" "):
            yield word + " "
            time.sleep(0.05)

    if st.button("Simulate Multi-Step Agent Run"):
        # `st.status` creates an expandable progress box ideal for showing LangGraph node transitions
        # (e.g., "Node 1: Retrieving docs..." -> "Node 2: Generating answer...").
        with st.status("Running agent pipeline...", expanded=True) as status:
            st.write("Step 1: Fetching context from vector store...")
            time.sleep(0.3)
            st.write("Step 2: Streaming final LLM response...")
            final_text = st.write_stream(fake_token_generator(user_name, topic))
            # Collapse and mark green once finished.
            status.update(label="Pipeline Complete", state="complete", expanded=False)

        st.caption(f"Returned string length: {len(final_text)} characters")


# ===========================================================================
# TAB 3: FORMS (`st.form` & `st.form_submit_button`)
# ===========================================================================
with tab_form:
    st.subheader("Batching Inputs with st.form")
    st.caption("Widgets inside st.form do NOT trigger a script rerun until the submit button is clicked.")

    # Why forms matter:
    # Normally, typing in a text box and pressing Enter reruns the whole app immediately.
    # Wrapping multiple inputs in `st.form` lets the user fill out all fields first,
    # and sends all values to Python in one single batch upon clicking `st.form_submit_button`.
    # `clear_on_submit=True` automatically resets the form inputs after submission.
    with st.form("practice_form", clear_on_submit=True):
        title = st.text_input("Task or Experiment Title")
        priority = st.radio("Priority", ["Low", "Medium", "High"], horizontal=True)
        notes_detail = st.text_area("Details", height=80)
        submitted = st.form_submit_button("Submit Form")

    if submitted:
        if not title.strip():
            st.error("Title is required.")
        else:
            st.session_state.form_submissions.append(
                {
                    "title": title.strip(),
                    "priority": priority,
                    "details": notes_detail.strip(),
                }
            )
            st.success(f"Saved submission: {title.strip()}")

    if st.session_state.form_submissions:
        st.dataframe(st.session_state.form_submissions, use_container_width=True)


# ===========================================================================
# TAB 4: CACHING & DATA DISPLAY (`st.dataframe`, `st.expander`)
# ===========================================================================
with tab_data:
    st.subheader("Caching and Interactive Data Display")

    row_count = st.select_slider("Rows in cached table", options=[5, 10, 20, 50], value=10)
    df = load_sample_dataframe(rows=row_count)

    # `st.dataframe` renders an interactive table (sortable columns, search, fullscreen, CSV download).
    # By contrast, `st.table(df)` renders a static, non-interactive HTML table.
    st.dataframe(df, use_container_width=True, hide_index=True)

    # `st.expander` creates a collapsible accordion section to hide secondary details (like retrieved chunks or SQL queries).
    with st.expander("Technical Comparison: @st.cache_data vs @st.cache_resource"):
        st.markdown(
            """
- **`@st.cache_data`**: Caches return values (DataFrames, lists, dicts, API responses). Returns a copy on each hit so mutations do not corrupt the cache.
- **`@st.cache_resource`**: Caches live objects (DB connections, LLM clients, compiled LangGraphs). Returns the exact same object reference without copying.
            """
        )


# ===========================================================================
# TAB 5: ESSENTIAL MISSING FEATURES FOR REAL APPS & LANGGRAPH
# ===========================================================================
with tab_advanced:
    st.subheader("Essential Streamlit Features Missing from the Basic Template")

    # 1. `st.file_uploader`: Essential for RAG apps (uploading PDFs, CSVs, or TXT files).
    st.markdown("**1. File Uploader (`st.file_uploader`)**")
    uploaded_file = st.file_uploader("Upload a CSV or TXT file", type=["csv", "txt"])
    if uploaded_file is not None:
        # `uploaded_file` behaves like a standard Python file-like BytesIO object.
        st.write(f"Filename: `{uploaded_file.name}` | Size: `{uploaded_file.size} bytes`")

    st.divider()

    # 2. `st.rerun()` and Human-in-the-Loop (HITL) Approval Pattern:
    # Essential for LangGraph `interrupt()` workflows where execution pauses for user approval.
    st.markdown("**2. Programmatic Rerun (`st.rerun`) for Human-in-the-Loop Approvals**")
    st.write(f"Approved Actions Count: **{st.session_state.approved_steps}**")
    if st.button("Approve Pending Tool Action"):
        st.session_state.approved_steps += 1
        # `st.rerun()` immediately stops the current run and restarts from line 1 with updated state.
        st.rerun()

    st.divider()

    # 3. `st.empty()`: Single-element placeholder that can be overwritten in place.
    # Useful for custom progress banners or replacing a loading message with final content.
    st.markdown("**3. Dynamic Placeholder (`st.empty`)**")
    placeholder = st.empty()
    placeholder.info("This placeholder box can be overwritten dynamically at any point in the script.")

    st.divider()

    # 4. `st.download_button`: Lets users export generated reports, CSVs, or chat transcripts.
    st.markdown("**4. Export / Download (`st.download_button`)**")
    sample_export = "\n".join(st.session_state.notes) if st.session_state.notes else "No notes available."
    st.download_button(
        label="Download Notes as TXT",
        data=sample_export,
        file_name="streamlit_notes.txt",
        mime="text/plain",
    )


# ===========================================================================
# 6. OPTIONAL DEBUG INSPECTOR
# ===========================================================================
if show_debug:
    st.divider()
    st.subheader("Session State Inspector")
    # `st.json` renders any Python dictionary as a collapsible, syntax-highlighted JSON tree.
    # Very helpful for inspecting LangGraph state dictionaries or debugging session_state bugs.
    st.json(dict(st.session_state))