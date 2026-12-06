
import streamlit as st
import requests
import time
import os

API_URL =os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
).rstrip("/") + "/ask"

st.set_page_config(
    page_title="RepoLens AI",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

.stApp {
    background:
        radial-gradient(
            ellipse at 10% 5%,
            #DCEEFF 0%,
            transparent 40%
        ),
        radial-gradient(
            ellipse at 95% 25%,
            #D9EEFF 0%,
            transparent 35%
        ),
        linear-gradient(
            145deg,
            #F8FBFF,
            #EDF6FF
        );

    color: #10274C;
    font-family: 'Inter', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: #10274C !important;
}

p, label, input, textarea {
    font-family: 'Inter', sans-serif !important;
}

code, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1100px;
    padding-top: 2.5rem;
    padding-bottom: 2rem;
}

/* Branding */

.brand {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 30px;
    font-weight: 700;
    color: #10274C;
    letter-spacing: -1px;
}

.brand span {
    color: #3B82F6;
}

.brand-caption {
    font-size: 10px;
    letter-spacing: 2.5px;
    color: #64748B;
    font-weight: 600;
}

/* Hero section */

.hero {
    text-align: center;
    padding: 45px 15px 35px;
    animation: fadeUp 0.8s ease;
}

.eyebrow {
    display: inline-block;
    background: rgba(219, 234, 254, 0.7);
    border: 1px solid #BFDBFE;
    color: #2563EB;
    padding: 8px 18px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 2px;
}

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(36px, 5vw, 64px);
    font-weight: 700;
    line-height: 1.12;
    letter-spacing: -2px;
    margin: 24px 0 18px;
    color: #10274C;
}

.gradient-text {
    background: linear-gradient(
        90deg,
        #2563EB,
        #60A5FA,
        #0284C7
    );

    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-description {
    max-width: 650px;
    margin: auto;
    color: #64748B;
    font-size: 16px;
    line-height: 1.8;
}

/* Frosted glass container */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255,255,255,0.72);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(191,219,254,0.8);
    border-radius: 24px;
    box-shadow: 0 15px 45px rgba(59,130,246,0.08);
    padding: 14px;
}

/* Input fields */

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: #F5F9FF !important;
    color: #10274C !important;
    border-radius: 13px !important;
    padding: 14px !important;
}

[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    box-shadow: 0 0 0 3px rgba(59,130,246,0.12);
}

/* Suggested question buttons */

button[kind="secondary"] {
    background: rgba(239,246,255,0.9);
    color: #2563EB;
    border: 1px solid #D5E5FA;
    border-radius: 12px;
    transition: all 0.25s ease;
}

button[kind="secondary"]:hover {
    background: #DBEAFE;
    color: #1D4ED8;
    border-color: #93C5FD;
    transform: translateY(-2px);
}

/* Animated glass analyze button */

button[kind="primary"] {
    position: relative;
    overflow: hidden;
    width: 100%;

    background: linear-gradient(
        120deg,
        #60A5FA,
        #3B82F6,
        #2563EB
    ) !important;

    color: white !important;
    border: 1px solid rgba(255,255,255,0.85);
    border-radius: 15px;
    padding: 17px 26px;
    min-height: 58px;

    font-family: 'Space Grotesk', sans-serif;
    font-weight: 600;

    backdrop-filter: blur(12px);

    box-shadow:
        0 10px 28px rgba(59,130,246,0.28),
        inset 0 2px 4px rgba(255,255,255,0.65);

    transition: all 0.3s ease;
}

button[kind="primary"]::before {
    content: "";
    position: absolute;
    top: -100%;
    left: -60%;
    width: 30%;
    height: 300%;

    background: linear-gradient(
        90deg,
        transparent,
        rgba(255,255,255,0.6),
        transparent
    );

    transform: rotate(25deg);
    animation: glassShine 3.5s infinite;
    pointer-events: none;
}

@keyframes glassShine {
    0% {
        left: -60%;
    }

    55%, 100% {
        left: 145%;
    }
}

button[kind="primary"]:hover {
    transform: translateY(-4px);

    box-shadow:
        0 15px 35px rgba(59,130,246,0.42),
        inset 0 2px 5px rgba(255,255,255,0.7);
}

button[kind="primary"]:active {
    transform: scale(0.98);
}

/* Feature cards */

.feature-card {
    background: rgba(255,255,255,0.65);
    backdrop-filter: blur(15px);
    border: 1px solid #D4E5FA;
    border-radius: 20px;
    padding: 24px;
    min-height: 170px;

    box-shadow: 0 8px 25px rgba(59,130,246,0.06);

    transition: all 0.3s ease;
    animation: fadeUp 0.9s ease;
}

.feature-card:hover {
    transform: translateY(-6px);
    border-color: #93C5FD;
    box-shadow: 0 15px 35px rgba(59,130,246,0.14);
}

.feature-icon {
    display: inline-block;
    background: #E5F0FF;
    color: #2563EB;
    border-radius: 12px;
    padding: 9px 13px;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
}

.feature-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 18px;
    font-weight: 600;
    margin: 16px 0 8px;
}

.feature-description {
    font-size: 13px;
    color: #64748B;
    line-height: 1.7;
}

/* Page animations */

@keyframes fadeUp {
    from {
        opacity: 0;
        transform: translateY(18px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.footer {
    text-align: center;
    padding: 30px 0 10px;
    color: #7890AD;
    font-size: 11px;
    letter-spacing: 1.5px;
}

@media (prefers-reduced-motion: reduce) {
    * {
        animation: none !important;
        transition: none !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "answer" not in st.session_state:
    st.session_state.answer = None

if "question" not in st.session_state:
    st.session_state.question = ""

if "repo_url" not in st.session_state:
    st.session_state.repo_url = ""

if "response_time" not in st.session_state:
    st.session_state.response_time = 0

if "result_repository" not in st.session_state:
    st.session_state.result_repository = ""


def set_question(text):
    st.session_state.question = text


# ---------------- HEADER ----------------

st.html("""
    HTML content
""")

st.markdown("---")



# ---------------- HERO SECTION ----------------

st.html("""
<div class="hero">
    <div class="eyebrow">
        EXPLORE CODE WITH INTELLIGENCE
    </div>
    <div class="hero-title">
        Discover. Understand.<br>
        <span class="gradient-text">Build better.</span>
    </div>
    <div class="hero-description">
        Transform complex GitHub repositories into
        clear and meaningful insights with Agentic AI,
        semantic search and intelligent tools.
    </div>
</div>
""")

# ---------------- REPOSITORY EXPLORER ----------------

with st.container(border=True):

    st.subheader("Repository Explorer")

    st.caption(
        "Connect a public GitHub repository "
        "and explore its codebase."
    )

    repo_url = st.text_input(
        "GitHub repository URL",
        placeholder="https://github.com/fastapi/fastapi",
        key="repo_url"
    )

    question = st.text_area(
        "What would you like to explore?",
        placeholder="Ask about architecture, features or source code...",
        height=130,
        key="question"
    )

    st.caption("Suggested questions")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.button(
            "Architecture",
            use_container_width=True,
            on_click=set_question,
            args=(
                "Explain the architecture of this repository "
                "using semantic code search.",
            )
        )

    with col2:
        st.button(
            "Main features",
            use_container_width=True,
            on_click=set_question,
            args=(
                "Explain the main features of this repository.",
            )
        )

    with col3:
        st.button(
            "README",
            use_container_width=True,
            on_click=set_question,
            args=(
                "Read and summarize the README in five points.",
            )
        )

    with col4:
        st.button(
            "Source files",
            use_container_width=True,
            on_click=set_question,
            args=(
                "List the first 10 Python files.",
            )
        )

    analyze = st.button(
        "Analyze Repository  →",
        type="primary",
        use_container_width=True
    )

    if analyze:

        st.session_state.answer = None

        if not repo_url.strip() or not question.strip():

            st.warning(
                "Please enter a repository URL and question."
            )

        else:

            start_time = time.perf_counter()

            with st.spinner(
                "Exploring repository and analyzing source code..."
            ):

                try:

                    response = requests.post(
                        API_URL,
                        json={
                            "repo_url": repo_url.strip(),
                            "question": question.strip()
                        },
                        timeout=180
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.session_state.answer = data["answer"]

                        st.session_state.result_repository = (
                            data.get("repository", repo_url)
                        )

                        st.session_state.response_time = round(
                            time.perf_counter() - start_time,
                            2
                        )

                    else:

                        st.error(
                            f"Analysis failed. "
                            f"HTTP status: {response.status_code}"
                        )

                except requests.exceptions.ConnectionError:

                    st.error(
                        "Cannot connect to the FastAPI backend. "
                        "Make sure the server is running."
                    )

                except requests.exceptions.Timeout:

                    st.error(
                        "The repository analysis request timed out."
                    )

                except Exception:

                    st.error(
                        "An unexpected error occurred."
                    )


# ---------------- ANALYSIS RESULT ----------------

if st.session_state.answer is not None:

    st.markdown("")

    with st.container(border=True):

        st.subheader("Analysis Result")

        st.success("Repository analysis completed")

        st.caption(
            f"Repository: {st.session_state.result_repository}"
            f" | Response time: "
            f"{st.session_state.response_time} seconds"
        )

        st.divider()

        st.markdown(st.session_state.answer)

        st.download_button(
            label="Download Analysis",
            data=st.session_state.answer,
            file_name="repository_analysis.md",
            mime="text/markdown"
        )




# ---------------- FEATURE CARDS ----------------

st.markdown("")
st.markdown("### Intelligent exploration")

col1, col2, col3 = st.columns(3)

with col1:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">AI</div>
        <div class="feature-title">
            Agentic Intelligence
        </div>
        <div class="feature-description">
            LangGraph intelligently selects and executes
            the right tools for your repository questions.
        </div>
    </div>
    """)

with col2:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">RAG</div>
        <div class="feature-title">
            Semantic Search
        </div>
        <div class="feature-description">
            Google Embeddings and ChromaDB retrieve
            relevant source code using contextual similarity.
        </div>
    </div>
    """)

with col3:
    st.html("""
    <div class="feature-card">
        <div class="feature-icon">MCP</div>
        <div class="feature-title">
            Live GitHub Access
        </div>
        <div class="feature-description">
            Model Context Protocol connects the AI agent
            to live GitHub repository operations.
        </div>
    </div>
    """)


# ---------------- FOOTER ----------------

st.markdown("""
<div class="footer">
    POWERED BY LANGGRAPH · MCP · GROQ · RAG
    <br><br>
    RepoLens AI — Intelligent Repository Analysis
</div>
""", unsafe_allow_html=True)
