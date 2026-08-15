import os
import requests
import streamlit as st

UPLOAD_URL = "https://<api-id>.execute-api.us-east-1.amazonaws.com/upload"
QUERY_URL = "https://<api-id>.execute-api.us-east-1.amazonaws.com/query"
CORPUS_URL = "https://<api-id>.execute-api.us-east-1.amazonaws.com/corpus"
CLEAR_CORPUS_URL = "https://<api-id>.execute-api.us-east-1.amazonaws.com/corpus/clear"

st.set_page_config(page_title="Serverless RAG", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.block-container { max-width: 1000px; padding-top: 3rem; padding-bottom: 5rem; }

div[data-testid="stRadio"] > div {
    flex-direction: row !important;
    flex-wrap: wrap !important;
    gap: 0.4rem !important;
}
div[data-testid="stRadio"] label {
    background: #ffffff !important;
    border: 1.5px solid #e2e8f0 !important;
    border-radius: 20px !important;
    padding: 0.28rem 0.85rem !important;
    font-size: 0.81rem !important;
    color: #64748b !important;
    cursor: pointer !important;
    transition: border-color 0.1s, background 0.1s, color 0.1s !important;
    width: auto !important;
    white-space: nowrap !important;
}
div[data-testid="stRadio"] label:hover {
    border-color: #cbd5e1 !important;
    color: #334155 !important;
    background: #f1f5f9 !important;
}
div[data-testid="stRadio"] label:has(input:checked) {
    background: #eef2ff !important;
    border-color: #a5b4fc !important;
    color: #4338ca !important;
}

div[data-testid="stRadio"] input[type="radio"] { display: none !important; }
div[data-testid="stRadio"] [data-baseweb="radio"] > div:first-child { display: none !important; }
div[data-testid="stRadio"] div[data-testid="stMarkdownContainer"] p { margin: 0 !important; }

div[data-testid="stButton"] > button:not([kind="primary"]) {
    background: #ffffff !important;
    border: 1.5px solid #22c55e !important;
    color: #16a34a !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    border-radius: 8px !important;
    letter-spacing: 0.01em !important;
    transition: background 0.12s, border-color 0.12s !important;
}
div[data-testid="stButton"] > button:not([kind="primary"]):hover {
    background: #f0fdf4 !important;
    border-color: #16a34a !important;
}


div[data-testid="stFileUploader"] section {
    border: 1.5px dashed #e2e8f0 !important;
    border-radius: 7px !important;
    background: #fafafa !important;
    padding: 0.6rem !important;
}
div[data-testid="stFileUploader"] span { font-size: 0.79rem !important; color: #94a3b8 !important; }

div[data-testid="stTextInput"] input {
    border-radius: 8px !important;
    border: 1.5px solid #e2e8f0 !important;
    font-size: 0.95rem !important;
    color: #0f172a !important;
    background: #f8fafc !important;
    padding: 0.7rem 0.95rem !important;
    transition: border-color 0.15s, box-shadow 0.15s, background 0.15s !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #6366f1 !important;
    background: #fff !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.09) !important;
}
div[data-testid="stTextInput"] input::placeholder { color: #c5cdd8 !important; }

div[data-testid="stButton"] > button[kind="primary"] {
    background: #0f172a !important;
    color: #f1f5f9 !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.01em !important;
    transition: background 0.15s !important;
}
div[data-testid="stButton"] > button[kind="primary"]:hover:not(:disabled) { background: #1e293b !important; }
div[data-testid="stButton"] > button[kind="primary"]:disabled {
    background: #f1f5f9 !important;
    color: #c5cdd8 !important;
}

div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button[kind="primary"] {
    background: #ffffff !important;
    border: 1.5px solid #ef4444 !important;
    color: #dc2626 !important;
}
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] > button[kind="primary"]:hover {
    background: #fef2f2 !important;
    border-color: #dc2626 !important;
}

.answer-block {
    background: #ffffff;
    border: 1.5px solid #e2e8f0;
    border-radius: 10px;
    padding: 1.25rem 1.4rem;
    line-height: 1.85;
    font-size: 1rem;
    color: #1e293b;
    margin-top: 1.25rem;
}

.sources-label {
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    color: #94a3b8;
    margin: 1.25rem 0 0.5rem;
}
div[data-testid="stExpander"] {
    border: 1px solid #f1f5f9 !important;
    border-radius: 7px !important;
    background: #fafafa !important;
    margin-bottom: 0.3rem !important;
}
div[data-testid="stExpander"] summary p { font-size: 0.81rem !important; color: #64748b !important; }

div[data-testid="stAlert"] { border-radius: 8px !important; font-size: 0.85rem !important; }
hr { border-color: #cbd5e1 !important; margin: 1.25rem 0 !important; }
#MainMenu, footer { display: none !important; }
</style>
""", unsafe_allow_html=True)

for key, default in {
    "answer": None,
    "sources": [],
    "selected_document": None,
    "upload_success": None,
    "show_upload": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


@st.cache_data(ttl=30)
def fetch_documents():
    resp = requests.get(CORPUS_URL, timeout=30)
    resp.raise_for_status()
    return resp.json().get("documents", [])


try:
    documents = fetch_documents()
except Exception as e:
    st.error(f"Could not load corpus: {e}")
    documents = []

if st.session_state.selected_document not in documents:
    st.session_state.selected_document = documents[0] if documents else None

st.markdown(
    '<p style="font-size:2rem;font-weight:700;color:#0f172a;letter-spacing:-0.03em;margin:0 0 0.35rem;">Serverless RAG</p>'
    '<p style="font-size:0.88rem;color:#94a3b8;margin:0 0 1.25rem;">Upload PDFs and ask questions grounded in the source document.</p>',
    unsafe_allow_html=True,
)
st.divider()

st.markdown(
    '<p style="font-size:1.35rem;font-weight:600;color:#0f172a;letter-spacing:-0.02em;margin:0;">Document library</p>'
    f'<p style="font-size:0.82rem;color:#94a3b8;margin:0.15rem 0 0.9rem;">'
    f'Loaded {len(documents)} document{"s" if len(documents) != 1 else ""}.</p>',
    unsafe_allow_html=True,
)

if st.session_state.upload_success:
    st.success(st.session_state.upload_success)
    st.session_state.upload_success = None

if documents:
    default_index = (
        documents.index(st.session_state.selected_document)
        if st.session_state.selected_document in documents
        else 0
    )
    selected = st.radio(
        "Documents",
        options=documents,
        index=default_index,
        format_func=lambda x: os.path.splitext(x)[0],
        label_visibility="collapsed",
        horizontal=True,
    )
    if selected != st.session_state.selected_document:
        st.session_state.selected_document = selected
else:
    st.markdown(
        '<p style="font-size:0.82rem;color:#c5cdd8;font-style:italic;">No documents yet.</p>',
        unsafe_allow_html=True,
    )

add_col, clear_col, _ = st.columns([0.8, 1.5, 4.5])
with add_col:
    if st.button("\\+ Add PDFs"):
        st.session_state.show_upload = not st.session_state.show_upload
with clear_col:
    if st.button("✕  Clear All PDFs", type="primary"):
        try:
            with st.spinner(""):
                r = requests.post(CLEAR_CORPUS_URL, timeout=60)
            if r.status_code == 200:
                st.cache_data.clear()
                st.session_state.selected_document = None
                st.session_state.show_upload = False
                st.rerun()
            else:
                st.error(f"{r.status_code}: {r.text}")
        except Exception as e:
            st.error(str(e))

if st.session_state.show_upload or not documents:
    uploaded_files = st.file_uploader(
        "Add PDFs", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed"
    )
    if uploaded_files:
        if st.button("Upload", type="primary", use_container_width=True):
            success_count = 0
            with st.spinner("Uploading…"):
                for f in uploaded_files:
                    try:
                        r = requests.post(
                            UPLOAD_URL,
                            data=f.getvalue(),
                            headers={"filename": f.name},
                            timeout=60,
                        )
                        if r.status_code == 200:
                            success_count += 1
                        else:
                            st.error(f"{f.name}: {r.status_code}")
                    except Exception as e:
                        st.error(str(e))
            if success_count:
                st.session_state.upload_success = (
                    f"{success_count} file{'s' if success_count != 1 else ''} added."
                )
                st.session_state.show_upload = False
                st.cache_data.clear()
                st.rerun()
            else:
                st.error("Upload failed.")

st.markdown("---")

active_doc = st.session_state.selected_document
active_name = os.path.splitext(active_doc)[0] if active_doc else None

st.markdown(
    '<p style="font-size:1.35rem;font-weight:600;color:#0f172a;letter-spacing:-0.02em;margin:0;">Ask a question</p>'
    + (
        f'<p style="font-size:0.83rem;color:#94a3b8;margin:0.2rem 0 1rem;">'
        f'Querying <strong style="color:#475569;font-weight:500;">{active_name}</strong>.</p>'
        if active_name
        else '<p style="font-size:0.83rem;color:#c5cdd8;margin:0.2rem 0 1rem;">Select a document above to get started.</p>'
    ),
    unsafe_allow_html=True,
)

query = st.text_input(
    "Question",
    placeholder="What is the conflict of interest policy?",
    label_visibility="collapsed",
    disabled=not active_doc,
)

if st.button("Ask", type="primary", use_container_width=True, disabled=not active_doc):
    if not query.strip():
        st.warning("Enter a question first.")
    else:
        with st.spinner(""):
            try:
                r = requests.post(
                    QUERY_URL,
                    json={"document": active_name, "query": query},
                    timeout=120,
                )
                if r.status_code == 200:
                    data = r.json()
                    st.session_state.answer = data.get("answer", "No answer returned.")
                    st.session_state.sources = data.get("sources", [])
                elif r.status_code == 500:
                    st.warning("Server error — try again in a moment.")
                else:
                    st.error(f"{r.status_code}: {r.text}")
            except Exception as e:
                st.error(str(e))

if st.session_state.answer:
    st.markdown(
        f'<div class="answer-block">{st.session_state.answer}</div>',
        unsafe_allow_html=True,
    )

    if st.session_state.sources:
        st.markdown('<div class="sources-label">Sources</div>', unsafe_allow_html=True)
        for src in st.session_state.sources:
            meta = src.get("metadata", {})
            label = f"{meta.get('source', 'Unknown')}  ·  p. {meta.get('page', '?')}"
            with st.expander(label):
                st.write(src.get("content", ""))
