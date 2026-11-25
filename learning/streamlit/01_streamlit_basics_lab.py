import time
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# 1. Page Configuration (Must be the FIRST Streamlit call in the script)
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Streamlit Core Functions Lab",
    page_icon="🧪",
    layout="wide",  # "centered" or "wide"
)

st.title("🧪 Streamlit Core Functions Lab")
st.caption("Practice core Streamlit UI, state, caching, layout, and feedback patterns before wiring up AI/data backends.")


# ---------------------------------------------------------------------------
# 2. Caching (@st.cache_data & @st.cache_resource)
# ---------------------------------------------------------------------------
# @st.cache_data: Caches return values of data/computation functions across reruns.
# Useful later for loading CSVs, API responses, or processed datasets without recomputing every click.
@st.cache_data(show_spinner="Loading sample dataset...")
def load_sample_dataframe(rows: int = 10) -> pd.DataFrame:
    time.sleep(0.5)  # Simulated delay — notice it only happens on the FIRST run or when `rows` changes
    return pd.DataFrame(
        {
            "step": range(1, rows + 1),
            "score": [i * 10 for i in range(1, rows + 1)],
            "status": ["pass" if i % 2 == 0 else "review" for i in range(1, rows + 1)],
        }
    )


# @st.cache_resource: Caches heavy/singleton objects (DB pools, ML models, clients, connections).
# Unlike cache_data, it is NOT pickled/copied per call.
@st.cache_resource
def get_shared_counter_store() -> dict:
    return {"clicks": 0}


# ---------------------------------------------------------------------------
# 3. Session State (Persisting data across script reruns)
# ---------------------------------------------------------------------------
# IMPORTANT: Every time a user clicks a button or types in an input, Streamlit reruns
# this script from top to bottom. Normal variables reset; `st.session_state` survives.
if "notes" not in st.session_state:
    st.session_state.notes = ["Learn st.session_state", "Practice layouts & forms"]

if "form_submissions" not in st.session_state:
    st.session_state.form_submissions = []


# ---------------------------------------------------------------------------
# 4. Sidebar & Input Widgets
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Controls & Inputs")

    user_name = st.text_input("Your Name", value="Learner")
    topic = st.selectbox(
        "Current Focus",
        options=["State Management", "Caching", "Layouts", "Forms & Streams"],
    )
    confidence = st.slider("Confidence Level (1–10)", min_value=1, max_value=10, value=5)
    show_debug = st.toggle("Show Session State Debug", value=False)

    # Immediate action button (triggers rerun right away)
    if st.button("Reset Notes", type="secondary", use_container_width=True):
        st.session_state.notes = []
        st.toast("Notes cleared!", icon="🗑️")


# ---------------------------------------------------------------------------
# 5. Layout: Columns & Tabs
# ---------------------------------------------------------------------------
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Learner", value=user_name)
with col2:
    st.metric(label="Focus Topic", value=topic)
with col3:
    st.metric(label="Confidence", value=f"{confidence}/10", delta="+1 target")

st.divider()

tab_notes, tab_form, tab_data = st.tabs(["📝 State & Streaming", "📋 Forms", "📊 Caching & Tables"])


# ---------------------------------------------------------------------------
# Tab 1: Session State, Write Stream & Status Feedback
# ---------------------------------------------------------------------------
with tab_notes:
    st.subheader("1. Session State + Live Streaming")

    new_note = st.text_input("Add a learning note", placeholder="e.g., Understand rerun behavior")
    add_clicked = st.button("Add Note", type="primary")

    if add_clicked and new_note.strip():
        st.session_state.notes.append(new_note.strip())
        st.success("Note added to `st.session_state.notes`!")
    elif add_clicked:
        st.warning("Please enter a non-empty note first.")

    st.markdown("**Saved Notes:**")
    if st.session_state.notes:
        for idx, note in enumerate(st.session_state.notes, start=1):
            st.write(f"{idx}. {note}")
    else:
        st.info("No notes yet. Add one above or click Reset Notes.")

    st.markdown("---")
    st.markdown("**Simulated Streaming Output (`st.write_stream`):**")
    # Later, you will pass a generator from `llm.stream(...)` into `st.write_stream(...)`.
    def fake_token_generator(name: str, current_topic: str):
        sample_text = (
            f"Hi {name}, practicing {current_topic} in Streamlit helps keep UI code clean "
            f"before connecting real APIs or pipelines."
        )
        for word in sample_text.split(" "):
            yield word + " "
            time.sleep(0.06)

    if st.button("Simulate Stream"):
        with st.status("Generating response...", expanded=True) as status:
            st.write("Preparing context...")
            time.sleep(0.3)
            st.write("Streaming tokens...")
            final_text = st.write_stream(fake_token_generator(user_name, topic))
            status.update(label="Done!", state="complete", expanded=False)
        st.caption(f"Returned string length: {len(final_text)} chars")


# ---------------------------------------------------------------------------
# Tab 2: Forms (`st.form` & `st.form_submit_button`)
# ---------------------------------------------------------------------------
with tab_form:
    st.subheader("2. Batching Inputs with `st.form`")
    st.caption("Unlike standalone widgets, inputs inside a form do NOT trigger a full rerun until submitted.")

    # Use `clear_on_submit=True` to clear input fields automatically after submission
    with st.form("practice_form", clear_on_submit=True):
        title = st.text_input("Task / Experiment Title")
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
            st.success(f"Saved submission: **{title.strip()}**")

    if st.session_state.form_submissions:
        st.dataframe(st.session_state.form_submissions, use_container_width=True)


# ---------------------------------------------------------------------------
# Tab 3: Caching & Data Display (`st.dataframe`, `st.expander`)
# ---------------------------------------------------------------------------
with tab_data:
    st.subheader("3. Caching & Data Display")

    row_count = st.select_slider("Rows in cached table", options=[5, 10, 20, 50], value=10)
    df = load_sample_dataframe(rows=row_count)

    # `st.dataframe` is interactive (sortable/searchable); `st.table` is static
    st.dataframe(df, use_container_width=True, hide_index=True)

    with st.expander("How `@st.cache_data` vs `@st.cache_resource` works"):
        st.markdown(
            """
            - **`@st.cache_data`**: Best for DataFrames, lists, dicts, or API results. Arguments (`rows`) act as cache keys.
            - **`@st.cache_resource`**: Best for unserializable or shared objects like database connections, clients, or models.
            """
        )


# ---------------------------------------------------------------------------
# 6. Optional Debug Inspector
# ---------------------------------------------------------------------------
if show_debug:
    st.divider()
    st.subheader("🔍 `st.session_state` Inspector")
    st.json(dict(st.session_state))