import os
import re
import string
from typing import List

import streamlit as st
from dotenv import load_dotenv

from exporter import is_excel_export_available, results_to_csv, results_to_excel
from pdf_parser import extract_text_from_pdf
from screener import ScreeningAPIError, ScreeningParseError, run_screening

load_dotenv()

st.set_page_config(
    page_title="Stackular Resume Screener",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
    :root {
        --bg: #f5f7fb;
        --surface: #ffffff;
        --text: #172033;
        --muted: #5b6477;
        --border: #dbe2ee;
        --navy: #0F1629;
        --green: #1f8f53;
        --green-soft: #e8f6ee;
        --amber: #b26b00;
        --amber-soft: #fff4dd;
        --red: #c0392b;
        --red-soft: #fdecea;
        --blue-soft: #eaf3ff;
        --summary: #f1f4f9;
    }

    .stApp {
        background: linear-gradient(180deg, #fafbfd 0%, #f5f7fb 100%);
        color: var(--text);
    }

    [data-testid="stSidebar"] {
        background: var(--navy);
    }

    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    [data-testid="stSidebar"] textarea,
    [data-testid="stSidebar"] input,
    [data-testid="stSidebar"] [data-baseweb="select"] > div,
    [data-testid="stSidebar"] [data-baseweb="slider"] {
        color: var(--text) !important;
    }

    .topbar {
        background: rgba(255, 255, 255, 0.96);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 1rem 1.25rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 10px 30px rgba(15, 22, 41, 0.05);
    }

    .topbar-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--text);
    }

    .topbar-subtitle {
        color: var(--muted);
        font-size: 0.95rem;
    }

    .info-banner {
        background: var(--blue-soft);
        border-left: 4px solid #1f6feb;
        padding: 1rem 1.1rem;
        border-radius: 12px;
        margin-bottom: 1rem;
        color: var(--text);
    }

    .resume-card,
    .metric-card,
    .summary-box {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 1rem 1.1rem;
        box-shadow: 0 12px 28px rgba(15, 22, 41, 0.05);
    }

    .metric-label {
        color: var(--muted);
        font-size: 0.9rem;
    }

    .metric-value {
        font-size: 1.9rem;
        font-weight: 700;
        color: var(--text);
    }

    .metric-green .metric-value { color: var(--green); }
    .metric-amber .metric-value { color: var(--amber); }
    .metric-red .metric-value { color: var(--red); }

    .candidate-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        flex-wrap: wrap;
        margin-bottom: 0.8rem;
    }

    .candidate-meta {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        flex-wrap: wrap;
    }

    .rank-badge,
    .verdict-badge {
        border-radius: 999px;
        padding: 0.35rem 0.8rem;
        font-size: 0.85rem;
        font-weight: 700;
        display: inline-block;
    }

    .rank-badge {
        background: #eef2f8;
        color: var(--text);
    }

    .verdict-shortlisted {
        background: var(--green-soft);
        color: var(--green);
    }

    .verdict-consider {
        background: var(--amber-soft);
        color: var(--amber);
    }

    .verdict-reject {
        background: var(--red-soft);
        color: var(--red);
    }

    .candidate-name {
        font-size: 1.1rem;
        font-weight: 700;
    }

    .final-score {
        font-size: 2rem;
        font-weight: 800;
        color: var(--text);
    }

    .muted {
        color: var(--muted);
    }

    .score-tile {
        background: #fafbfd;
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 0.8rem;
        text-align: center;
    }

    .score-name {
        color: var(--muted);
        font-size: 0.82rem;
        margin-bottom: 0.25rem;
    }

    .score-value {
        font-size: 1.2rem;
        font-weight: 700;
    }

    .summary-box {
        background: var(--summary);
    }

    div.stProgress > div > div > div {
        background: linear-gradient(90deg, #1f6feb 0%, #24a3ff 100%);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def initialise_state() -> None:
    if "manual_resumes" not in st.session_state:
        st.session_state.manual_resumes = []
    if "screening_results" not in st.session_state:
        st.session_state.screening_results = []
    if "has_run" not in st.session_state:
        st.session_state.has_run = False


def next_candidate_label(existing_count: int) -> str:
    letters = string.ascii_uppercase
    label_index = existing_count
    label = ""
    while True:
        label = letters[label_index % 26] + label
        label_index = (label_index // 26) - 1
        if label_index < 0:
            break
    return f"Candidate {label}"


def safe_strip(value) -> str:
    if value is None:
        return ""
    return str(value).strip()


def safe_float(value, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_label(value) -> str:
    return re.sub(r"\s+", " ", safe_strip(value)).lower()


def extract_contact_details(text: str, source_name: str = "") -> dict:
    clean_text = safe_strip(text)
    compact_text = re.sub(r"[\r\n\t]+", " ", clean_text)
    compact_text = compact_text.replace("\u00a0", " ").replace("\u200b", "").replace("\uf0b7", " ")
    compact_text = re.sub(r"\s*@\s*", "@", compact_text)
    compact_text = re.sub(r"\s*\.\s*", ".", compact_text)
    compact_text = re.sub(r"\s+", " ", compact_text).strip()

    emails = re.findall(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", compact_text)

    phone = ""
    phone_matches = re.findall(
        r"(?:(?:\+?\d{1,3}[\s\-().]*)?(?:\d[\s\-().]*){10,15})",
        compact_text,
    )
    for match in phone_matches:
        digits_only = re.sub(r"\D", "", match)
        if 10 <= len(digits_only) <= 15:
            phone = re.sub(r"\s+", " ", match).strip(" -.,()")
            break

    if not phone:
        lines = [safe_strip(line) for line in clean_text.splitlines() if safe_strip(line)]
        phone_hint_pattern = re.compile(r"(phone|mobile|mob|contact|tel|telephone|cell|ph)\b", re.IGNORECASE)
        for line in lines[:20]:
            normalized_line = line.replace("\u00a0", " ").replace("\u200b", "")
            if phone_hint_pattern.search(normalized_line):
                digits_only = re.sub(r"\D", "", normalized_line)
                if 10 <= len(digits_only) <= 15:
                    phone = digits_only
                    if normalized_line.strip().startswith("+"):
                        phone = f"+{digits_only}"
                    break

    if not phone:
        candidate_digit_runs = re.findall(r"(?:\+?\d[\d\s().-]{8,}\d)", compact_text)
        for match in candidate_digit_runs:
            digits_only = re.sub(r"\D", "", match)
            if 10 <= len(digits_only) <= 15:
                phone = f"+{digits_only}" if match.strip().startswith("+") else digits_only
                break

    def looks_like_name(line: str) -> bool:
        lowered = line.lower()
        blocked_terms = (
            "resume", "curriculum vitae", "cv", "profile", "summary", "experience",
            "education", "skills", "projects", "linkedin", "github", "portfolio",
            "email", "phone", "mobile", "contact", "engineer", "developer", "analyst",
        )
        if not line or any(term in lowered for term in blocked_terms):
            return False
        if "@" in line or re.search(r"\d", line):
            return False
        if len(line.split()) < 2 or len(line.split()) > 4:
            return False
        if len(re.findall(r"[A-Za-z]", line)) < max(6, len(line) // 2):
            return False
        if re.search(r"[^A-Za-z\s\-.']", line):
            return False
        title_like_words = sum(1 for word in line.split() if word[:1].isupper())
        return title_like_words >= max(2, len(line.split()) - 1)

    name = ""
    candidate_lines = []
    for raw_line in clean_text.splitlines()[:12]:
        line = safe_strip(raw_line.replace("|", " ").replace("•", " "))
        line = re.sub(r"\s+", " ", line)
        if line:
            candidate_lines.append(line)

    for line in candidate_lines:
        if looks_like_name(line):
            name = line
            break

    if not name and emails:
        local_part = emails[0].split("@", 1)[0]
        local_part = re.sub(r"[._\-]+", " ", local_part)
        local_part = re.sub(r"\d+", " ", local_part)
        local_part = re.sub(r"\s+", " ", local_part).strip()
        if 2 <= len(local_part.split()) <= 4:
            name = " ".join(part.capitalize() for part in local_part.split())

    if not name and source_name:
        filename = os.path.splitext(os.path.basename(source_name))[0]
        filename = re.sub(r"[_\-.]+", " ", filename)
        filename = re.sub(r"\b(resume|cv|profile|final|updated|latest)\b", " ", filename, flags=re.IGNORECASE)
        filename = re.sub(r"\d+", " ", filename)
        filename = re.sub(r"\s+", " ", filename).strip()
        if 2 <= len(filename.split()) <= 4:
            name = " ".join(part.capitalize() for part in filename.split())

    return {
        "name": name,
        "phone": phone,
        "email": emails[0] if emails else "",
    }


def sort_results(results: List[dict]) -> List[dict]:
    return sorted(results, key=lambda item: safe_float(item.get("final_score")), reverse=True)


def verdict_class(verdict: str) -> str:
    mapping = {
        "Shortlisted": "verdict-shortlisted",
        "Consider": "verdict-consider",
        "Reject": "verdict-reject",
    }
    return mapping.get(verdict, "verdict-consider")


def render_metric_card(label: str, value: int, class_name: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card {class_name}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def build_candidates(uploaded_files) -> list[dict]:
    candidates = []
    for index, uploaded_file in enumerate(uploaded_files):
        text = extract_text_from_pdf(uploaded_file)
        if text:
            candidates.append(
                {
                    "label": next_candidate_label(index),
                    "text": text,
                    **extract_contact_details(text, uploaded_file.name),
                }
            )

    manual_offset = len(uploaded_files)
    for idx, resume in enumerate(st.session_state.manual_resumes):
        label = safe_strip(resume.get("label")) or next_candidate_label(manual_offset + idx)
        text = safe_strip(resume.get("text"))
        candidates.append(
            {
                "label": label,
                "text": text,
                **extract_contact_details(text, label),
            }
        )
    return candidates


def truncate_candidate_text(text: str, limit: int = 12000) -> str:
    """Trim very large resume payloads to reduce model truncation risk."""
    clean_text = safe_strip(text)
    if len(clean_text) <= limit:
        return clean_text
    return clean_text[:limit].rstrip() + "\n\n[Resume truncated for model token budget]"


def render_resume_inventory(uploaded_files) -> None:
    total_count = len(uploaded_files) + len(st.session_state.manual_resumes)
    st.caption(f"Total resumes ready to screen: {total_count}")

    if not uploaded_files and not st.session_state.manual_resumes:
        return

    with st.container():
        for index, uploaded_file in enumerate(uploaded_files):
            st.markdown(
                f"""
                <div class="resume-card" style="margin-bottom: 0.6rem;">
                    <strong>{next_candidate_label(index)}</strong><br/>
                    <span class="muted">Uploaded PDF • {len(uploaded_file.getvalue()):,} bytes</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        for offset, resume in enumerate(st.session_state.manual_resumes, start=len(uploaded_files)):
            display_label = safe_strip(resume.get("label")) or next_candidate_label(offset)
            st.markdown(
                f"""
                <div class="resume-card" style="margin-bottom: 0.6rem;">
                    <strong>{display_label}</strong><br/>
                    <span class="muted">Manual entry • {len(safe_strip(resume.get('text'))):,} characters</span>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_results(results: list[dict]) -> None:
    shortlisted = sum(1 for item in results if item.get("verdict") == "Shortlisted")
    considered = sum(1 for item in results if item.get("verdict") == "Consider")
    rejected = sum(1 for item in results if item.get("verdict") == "Reject")

    metric_cols = st.columns(4)
    with metric_cols[0]:
        render_metric_card("Total Screened", len(results))
    with metric_cols[1]:
        render_metric_card("Shortlisted", shortlisted, "metric-green")
    with metric_cols[2]:
        render_metric_card("Consider", considered, "metric-amber")
    with metric_cols[3]:
        render_metric_card("Rejected", rejected, "metric-red")

    st.markdown("### Screening Results")
    for rank, result in enumerate(results, start=1):
        scores = result.get("scores", {})
        final_score = max(0.0, min(10.0, safe_float(result.get("final_score"))))
        concerns = result.get("concerns", [])
        red_flags = result.get("red_flags", [])
        interview_questions = result.get("suggested_interview_questions", [])

        with st.container():
            st.markdown('<div class="resume-card">', unsafe_allow_html=True)
            st.markdown(
                f"""
                <div class="candidate-header">
                    <div class="candidate-meta">
                        <span class="rank-badge">Rank #{rank}</span>
                        <span class="candidate-name">{result.get("label", f"Candidate {rank}")}</span>
                        <span class="verdict-badge {verdict_class(result.get("verdict", ""))}">{result.get("verdict", "Unknown")}</span>
                    </div>
                    <div class="final-score">{final_score:.1f}/10</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.progress(final_score / 10)

            must_have_gap = result.get("must_have_gap")
            if must_have_gap:
                st.error(f"Must-have gap: {must_have_gap}")

            if result.get("verdict_reason"):
                st.markdown(f'<p class="muted">{result["verdict_reason"]}</p>', unsafe_allow_html=True)

            score_cols = st.columns(6)
            score_items = [
                ("Skills", scores.get("skills_score")),
                ("Experience", scores.get("experience_score")),
                ("Domain", scores.get("domain_score")),
                ("Culture", scores.get("culture_score")),
                ("Achievements", scores.get("achievements_score")),
                ("Communication", scores.get("communication_score")),
            ]
            for col, (label, value) in zip(score_cols, score_items):
                with col:
                    st.markdown(
                        f"""
                        <div class="score-tile">
                            <div class="score-name">{label}</div>
                            <div class="score-value">{safe_float(value):.1f}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            with st.expander("Strengths"):
                strengths = result.get("strengths", [])
                if strengths:
                    for item in strengths:
                        st.markdown(f"- {item}")
                else:
                    st.caption("No strengths provided.")

            with st.expander("Concerns & Red Flags"):
                if concerns:
                    for item in concerns:
                        st.warning(item)
                if red_flags:
                    for item in red_flags:
                        st.error(item)
                if not concerns and not red_flags:
                    st.caption("No concerns or red flags provided.")

            with st.expander("Suggested Interview Question"):
                if interview_questions:
                    for item in interview_questions:
                        st.markdown(f"*{item}*")
                else:
                    st.caption("No interview question provided.")

            st.markdown(
                f"""
                <div class="summary-box" style="margin-top: 0.9rem;">
                    {result.get("overall_summary", "No summary provided.")}
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)


def merge_candidate_metadata(results: list[dict], candidates: list[dict]) -> list[dict]:
    merged_results = []
    for index, result in enumerate(results):
        candidate = candidates[index] if index < len(candidates) else {}
        merged = dict(result)
        if candidate.get("label"):
            merged["label"] = candidate.get("label")
        merged["name"] = candidate.get("name", "")
        merged["phone"] = candidate.get("phone", "")
        merged["email"] = candidate.get("email", "")
        merged_results.append(merged)
    return merged_results


initialise_state()

st.markdown(
    """
    <div class="topbar">
        <div class="topbar-title">Stackular Resume Screener</div>
        <div class="topbar-subtitle">Blind, evidence-based Round 1 screening for fairer candidate shortlisting.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## Stackular HR Screener")
    role = st.text_input("Role Title")
    model_name = st.text_input(
        "OpenRouter Model",
        value=os.getenv("OPENROUTER_MODEL", "openrouter/free"),
        help="Use openrouter/free for zero-cost routing, or set a specific OpenRouter model slug.",
    )
    fallback_model_name = st.text_input(
        "Fallback Model",
        value=os.getenv("OPENROUTER_FALLBACK_MODEL", "openai/gpt-4o-mini"),
        help="Used only if the primary model returns an empty completion body.",
    )
    max_tokens_value = st.slider(
        "Max Output Tokens",
        min_value=300,
        max_value=2000,
        value=int(os.getenv("OPENROUTER_MAX_TOKENS", "1000")),
        step=100,
        help="Lower this if OpenRouter says the request requires more credits or fewer max_tokens.",
    )
    jd = st.text_area("Job Description", height=200)
    must_haves = st.text_area("Must-Have Requirements", height=100, help="Enter one requirement per line.")
    weights = {
        "skills": 7,
        "experience": 8,
        "domain": 7,
        "culture": 5,
        "achievements": 6,
        "communication": 4,
    }
    run_clicked = st.button("🚀 Run Screening", type="primary", use_container_width=True)

st.markdown(
    """
    <div class="info-banner">
        Blind screening is active. Candidate names, demographic hints, and filenames should not influence the evaluation. Reviewers should use neutral labels only.
    </div>
    """,
    unsafe_allow_html=True,
)

uploaded_files = st.file_uploader(
    "Upload resumes (PDF only)",
    type=["pdf"],
    accept_multiple_files=True,
)

with st.expander("Or paste resume text manually"):
    manual_label = st.text_input("Candidate label", placeholder="Candidate D")
    manual_text = st.text_area("Resume text", height=220)
    if st.button("Add Resume"):
        if not manual_text.strip():
            st.warning("Please paste resume text before adding a manual resume.")
        else:
            st.session_state.manual_resumes.append(
                {"label": manual_label.strip(), "text": manual_text.strip()}
            )
            st.success("Manual resume added.")

render_resume_inventory(uploaded_files or [])

if run_clicked:
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or api_key == "your_openrouter_api_key_here":
        st.error("OPENROUTER_API_KEY not found in .env")
    elif not jd.strip():
        st.warning("Please enter a Job Description")
    else:
        os.environ["OPENROUTER_MODEL"] = model_name.strip() or "openrouter/free"
        os.environ["OPENROUTER_FALLBACK_MODEL"] = fallback_model_name.strip()
        os.environ["OPENROUTER_MAX_TOKENS"] = str(max_tokens_value)
        candidates = build_candidates(uploaded_files or [])
        candidates = [
            {**candidate, "text": truncate_candidate_text(candidate["text"])}
            for candidate in candidates
        ]
        if not candidates:
            st.warning("Please upload at least one resume")
        else:
            try:
                with st.spinner("Analysing resumes with Claude... this may take 20–40 seconds"):
                    response = run_screening(
                        role=role.strip(),
                        jd=jd.strip(),
                        must_haves=must_haves,
                        weights=weights,
                        candidates=candidates,
                    )

                results = response.get("results", [])
                enriched_results = merge_candidate_metadata(results, candidates)
                sorted_results = sort_results(enriched_results)
                st.session_state.screening_results = sorted_results
                st.session_state.has_run = True
            except ScreeningParseError as exc:
                st.error(str(exc))
                with st.expander("Debug: raw API response"):
                    st.code(exc.raw_response, language="json")
            except ScreeningAPIError as exc:
                st.error(str(exc))
                if exc.status_code == 402:
                    st.info(
                        "This OpenRouter key does not currently have enough credits for the configured model. "
                        "Add credits in OpenRouter, or change OPENROUTER_MODEL in .env to a cheaper model."
                    )
                with st.expander("Debug: raw API response"):
                    st.code(exc.raw_response or "", language="json")
            except Exception as exc:
                st.error(f"Screening failed: {exc}")

if st.session_state.has_run and st.session_state.screening_results:
    render_results(st.session_state.screening_results)

    st.markdown("### Export Results")
    if is_excel_export_available():
        st.download_button(
            "Download Excel Report",
            data=results_to_excel(st.session_state.screening_results),
            file_name="stackular_screening_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    else:
        st.warning("openpyxl is not installed in this environment, so Excel export is unavailable. CSV export is available instead.")
        st.download_button(
            "Download CSV Report",
            data=results_to_csv(st.session_state.screening_results),
            file_name="stackular_screening_results.csv",
            mime="text/csv",
        )
