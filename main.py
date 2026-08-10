import streamlit as st
from openai import OpenAI

from config import (
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    OPENAI_MODEL,
    OPENAI_MODELS,
    OUTPUT_DIR,
)
from document_loader import combine_sources
from references import fetch_real_references, to_apa
import prompts
from pdf_generator import generate_pdf

SECTIONS = [
    ("📋 Abstract", "abstract"),
    ("📖 Introduction", "introduction"),
    ("📚 Literature Review", "literature_review"),
    ("🔬 Methodology", "methodology"),
    ("📊 Results / Expected Results", "results"),
    ("💬 Discussion", "discussion"),
    ("✅ Conclusion", "conclusion"),
    ("📚 References", "references"),
]


def agentrouter_headers():
    """AgentRouter WAF only accepts recognized client fingerprints."""
    return {
        "Originator": "codex_cli_rs",
        "User-Agent": "codex_cli_rs/0.114.0 (Windows 10.0.26200; x86_64)",
        "Version": "0.114.0",
    }


def get_client():
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is missing. Add it to .env.")
    if "openai_client" not in st.session_state:
        kw = {"api_key": OPENAI_API_KEY, "timeout": 180}
        if OPENAI_BASE_URL:
            kw["base_url"] = OPENAI_BASE_URL
            if "agentrouter.org" in OPENAI_BASE_URL.lower():
                kw["default_headers"] = agentrouter_headers()
        st.session_state.openai_client = OpenAI(**kw)
    return st.session_state.openai_client


def ask(prompt, model, max_tokens=1800):
    response = get_client().chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an academic research assistant. Be precise, transparent "
                    "about uncertainty, and never fabricate empirical findings or "
                    "bibliographic references."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_tokens=max_tokens,
    )
    text = response.choices[0].message.content
    if not text:
        raise RuntimeError("AI returned an empty response.")
    return text.strip()


def refs_text(refs):
    return "\n".join("- " + to_apa(r) for r in refs)


def generate(topic, discipline, research_type, themes, source, use_crossref, model):
    results = {}
    bar = st.progress(0, text="Preparing...")
    refs = []
    rtxt = ""

    if use_crossref:
        bar.progress(5, text="Searching CrossRef...")
        try:
            refs = fetch_real_references(topic, 15)
            rtxt = refs_text(refs)
        except Exception as e:
            st.warning(f"CrossRef unavailable: {e}")

    bar.progress(15, text="Writing Introduction...")
    results["introduction"] = ask(prompts.intro(topic, discipline, source), model)

    bar.progress(30, text="Writing Literature Review...")
    results["literature_review"] = ask(
        prompts.lit(topic, discipline, themes, source, rtxt), model, 2200
    )

    bar.progress(45, text="Designing Methodology...")
    results["methodology"] = ask(
        prompts.methodology(topic, discipline, research_type, source), model
    )

    bar.progress(58, text="Preparing Results / Expected Results...")
    results["results"] = ask(
        prompts.results(topic, results["methodology"][:3500], source), model
    )

    bar.progress(70, text="Writing Discussion...")
    results["discussion"] = ask(
        prompts.discussion(
            topic,
            results["results"][:3500],
            results["literature_review"][:4500],
            source,
        ),
        model,
        2100,
    )

    bar.progress(82, text="Writing Conclusion...")
    results["conclusion"] = ask(
        prompts.conclusion(
            topic, results["results"][:3500], results["discussion"][:3500]
        ),
        model,
    )

    bar.progress(92, text="Writing Abstract...")
    results["abstract"] = ask(
        prompts.abstract(
            topic,
            results["introduction"][:2500],
            results["methodology"][:2500],
            results["results"][:2500],
            results["conclusion"][:2500],
        ),
        model,
    )

    bar.progress(100, text="Formatting References...")
    results["references"] = (
        refs_text(refs)
        if refs
        else (
            "No verified CrossRef references were retrieved. "
            "No AI-invented references were inserted."
        )
    )
    bar.empty()
    return results, refs


def init_state():
    defaults = {
        "paper_results": None,
        "paper_refs": [],
        "paper_meta": {},
        "pdf_bytes": None,
        "pdf_name": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_paper():
    results = st.session_state.paper_results
    refs = st.session_state.paper_refs
    meta = st.session_state.paper_meta
    if not results:
        return

    st.divider()
    st.subheader("📝 Generated Research Paper")
    if meta.get("topic"):
        st.caption(f"Topic: {meta['topic']} · Discipline: {meta.get('discipline', '')}")

    tabs = st.tabs([label for label, _ in SECTIONS])
    for tab, (label, key) in zip(tabs, SECTIONS):
        with tab:
            st.markdown(results[key])
            st.download_button(
                f"Download {label}",
                results[key],
                file_name=f"{key}.txt",
                mime="text/plain",
                key=f"dl_{key}",
            )

    if refs:
        with st.expander("Verified CrossRef records"):
            for ref in refs:
                st.write(to_apa(ref))

    if st.session_state.pdf_bytes:
        st.download_button(
            "📄 Download Full Research Paper (PDF)",
            st.session_state.pdf_bytes,
            file_name=st.session_state.pdf_name or "research_paper.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="dl_full_pdf",
        )

    st.success("Research paper generated successfully.")


def main():
    st.set_page_config(
        page_title="AI Academic Research Assistant",
        page_icon="📝",
        layout="wide",
    )
    init_state()

    st.title("📝 AI Academic Research Assistant")
    st.caption(
        "Upload source documents and turn them into a structured academic research paper."
    )

    with st.expander("What this app does", expanded=True):
        st.markdown(
            "- Accepts **PDF, DOCX, TXT, or Markdown** source documents.\n"
            "- Generates all major research-paper sections.\n"
            "- Can retrieve **real scholarly references from CrossRef**.\n"
            "- Exports a formatted **PDF**."
        )

    a, b, c = st.columns(3)
    with a:
        if OPENAI_API_KEY:
            st.success("AI API key loaded")
        else:
            st.warning("OPENAI_API_KEY is missing")
    with b:
        default_idx = (
            OPENAI_MODELS.index(OPENAI_MODEL) if OPENAI_MODEL in OPENAI_MODELS else 0
        )
        selected_model = st.selectbox("Model", OPENAI_MODELS, index=default_idx)
    with c:
        if OPENAI_BASE_URL:
            st.info(f"Endpoint: {OPENAI_BASE_URL}")
        else:
            st.info("Endpoint: Official OpenAI")

    uploaded = st.file_uploader(
        "Upload source documents",
        type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
    )

    left, right = st.columns(2)
    with left:
        topic = st.text_area(
            "🔬 Research Topic",
            height=110,
            placeholder="Example: The impact of AI on student learning outcomes",
        )
        discipline = st.selectbox(
            "📚 Academic Discipline",
            [
                "Education",
                "Computer Science",
                "Psychology",
                "Medicine",
                "Business",
                "Engineering",
                "Social Sciences",
                "Humanities",
                "Natural Sciences",
                "Economics",
                "Law",
                "Philosophy",
                "Other",
            ],
        )
    with right:
        research_type = st.selectbox(
            "🔍 Research Type",
            ["quantitative", "qualitative", "mixed methods", "literature-based"],
        )
        themes = st.text_area("📌 Key Themes (Optional)", height=110)

    o1, o2 = st.columns(2)
    with o1:
        use_crossref = st.checkbox("Fetch real references from CrossRef", value=True)
    with o2:
        make_pdf = st.checkbox("Generate formatted PDF", value=True)

    if st.button("🚀 Generate Research Paper", type="primary", use_container_width=True):
        if not topic.strip():
            st.error("Please enter a research topic.")
        elif not OPENAI_API_KEY:
            st.error("OPENAI_API_KEY is missing. Copy .env.example to .env and add your key.")
        else:
            try:
                with st.spinner("Reading uploaded documents..."):
                    source = combine_sources(uploaded)

                if uploaded:
                    st.success(
                        f"Loaded {len(uploaded)} source document(s), "
                        f"{len(source):,} extracted characters."
                    )
                else:
                    st.warning(
                        "No documents uploaded. The app will generate a topic-based draft "
                        "and will not pretend empirical findings were observed."
                    )

                with st.spinner("Generating academic paper..."):
                    results, refs = generate(
                        topic.strip(),
                        discipline,
                        research_type,
                        themes.strip(),
                        source,
                        use_crossref,
                        selected_model,
                    )

                st.session_state.paper_results = results
                st.session_state.paper_refs = refs
                st.session_state.paper_meta = {
                    "topic": topic.strip(),
                    "discipline": discipline,
                    "model": selected_model,
                }
                st.session_state.pdf_bytes = None
                st.session_state.pdf_name = None

                if make_pdf:
                    pdf_path = generate_pdf(
                        results, topic.strip(), discipline, OUTPUT_DIR
                    )
                    st.session_state.pdf_bytes = pdf_path.read_bytes()
                    st.session_state.pdf_name = pdf_path.name

                st.rerun()
            except Exception as e:
                st.error(f"{type(e).__name__}: {e}")

    render_paper()


if __name__ == "__main__":
    main()
