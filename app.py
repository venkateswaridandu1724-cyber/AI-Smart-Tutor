import streamlit as st
from tutor_engine import StudyTutor, extract_pdf_text, extract_web_text

st.set_page_config(page_title="AI Study Tutor", page_icon="📚", layout="wide")

st.title("📚 AI Study Tutor")
st.caption("Turn your own study material into a tutor that checks real understanding.")
st.info("This tutor answers from the material you provide. If the material does not contain the answer, it will say so.")

if "tutor" not in st.session_state:
    st.session_state.tutor = StudyTutor()
if "material" not in st.session_state:
    st.session_state.material = ""
if "source_name" not in st.session_state:
    st.session_state.source_name = ""

with st.sidebar:
    st.header("1. Add study material")
    uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
    pasted = st.text_area("Or paste your notes here", height=180,
                          placeholder="Paste your class notes or study material...")
    url = st.text_input("Or enter a webpage URL")
    if st.button("Load material", type="primary", use_container_width=True):
        text, name = "", ""
        try:
            if uploaded is not None:
                text = extract_pdf_text(uploaded)
                name = uploaded.name
            elif pasted.strip():
                text = pasted.strip()
                name = "Pasted notes"
            elif url.strip():
                text = extract_web_text(url.strip())
                name = url.strip()
            else:
                st.warning("Upload a PDF, paste notes, or enter a webpage URL.")
            if text.strip():
                st.session_state.material = text
                st.session_state.source_name = name
                st.session_state.tutor.load(text)
                st.success(f"Loaded: {name}")
        except Exception as e:
            st.error(f"Could not load material: {e}")

    st.divider()
    st.header("2. Material status")
    if st.session_state.material:
        st.success(f"Ready: {st.session_state.source_name}")
        st.caption(f"{len(st.session_state.material.split())} words loaded")
        if st.button("Clear material"):
            st.session_state.material = ""
            st.session_state.source_name = ""
            st.session_state.tutor = StudyTutor()
            st.rerun()
    else:
        st.warning("No material loaded yet.")

if not st.session_state.material:
    st.markdown("""
    ### Get started
    1. Upload a PDF, paste your notes, or provide a webpage URL in the sidebar.
    2. Select **Load material**.
    3. Ask questions, create a quiz, or check your understanding.

    **Privacy:** Your material is processed by this app during your session. This starter version does not require an API key.
    """)
    st.stop()

tab1, tab2, tab3 = st.tabs(["💬 Ask the tutor", "🧠 Test my understanding", "📖 Study material"])

with tab1:
    st.subheader("Ask a question")
    question = st.text_input("What would you like to understand?", key="question")
    if st.button("Ask", key="ask_btn") and question.strip():
        answer, sources = st.session_state.tutor.answer(question)
        st.session_state.last_answer = answer
        st.session_state.last_sources = sources
    if "last_answer" in st.session_state:
        st.markdown("#### Tutor's answer")
        st.write(st.session_state.last_answer)
        if st.session_state.last_sources:
            with st.expander("Show supporting passages"):
                for i, passage in enumerate(st.session_state.last_sources, 1):
                    st.markdown(f"**Passage {i}**")
                    st.write(passage)

with tab2:
    st.subheader("Check what you really understand")
    count = st.slider("Number of questions", 3, 10, 5)
    if st.button("Generate practice questions"):
        st.session_state.quiz = st.session_state.tutor.make_quiz(count)
    if "quiz" in st.session_state:
        for i, item in enumerate(st.session_state.quiz, 1):
            st.markdown(f"**{i}. {item['question']}**")
            choice = st.radio("Choose your answer", item["options"], key=f"quiz_{i}", index=None)
            if st.button("Check answer", key=f"check_{i}"):
                if choice == item["answer"]:
                    st.success("Correct! " + item["explanation"])
                else:
                    st.error(f"Not quite. Correct answer: {item['answer']}. {item['explanation']}")

with tab3:
    st.subheader("Your loaded study material")
    st.caption(f"Source: {st.session_state.source_name}")
    with st.expander("View extracted text"):
        st.text(st.session_state.material[:20000])
        if len(st.session_state.material) > 20000:
            st.caption("Preview limited to the first 20,000 characters.")
