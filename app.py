import html

import streamlit as st

from models import model_a, model_b
from evaluation.metrics import (
    semantic_fact_score,
    tone_professionalism_score,
    structure_linguistic_score,
)

st.set_page_config(
    page_title="Email Generation Assistant",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* Hide Streamlit chrome */
    #MainMenu, footer, header { visibility: hidden; }

    /* Page background */
    .stApp { background: #F1F5F9; }

    /* Main content padding */
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1300px !important;
    }

    /* ── App header ── */
    .app-header {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
        border-radius: 18px;
        padding: 30px 36px;
        margin-bottom: 28px;
        color: white;
        box-shadow: 0 8px 32px rgba(79, 70, 229, 0.25);
    }
    .app-header h1 {
        font-size: 26px;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.3px;
    }
    .app-header p {
        margin: 0;
        font-size: 14px;
        opacity: 0.80;
    }
    .app-header .pills {
        display: flex;
        gap: 8px;
        flex-wrap: wrap;
        margin-top: 14px;
    }
    .app-header .pill {
        background: rgba(255,255,255,0.18);
        border: 1px solid rgba(255,255,255,0.28);
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 0.02em;
    }

    /* ── Model badge ── */
    .badge {
        display: inline-block;
        padding: 4px 13px;
        border-radius: 20px;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }
    .badge-a { background: #EDE9FE; color: #5B21B6; }
    .badge-b { background: #DBEAFE; color: #1E40AF; }

    /* ── Email card ── */
    .email-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 30px 34px;
        margin: 10px 0 14px 0;
        font-family: 'Georgia', 'Times New Roman', serif;
        font-size: 15px;
        line-height: 1.80;
        color: #0F172A;
        white-space: pre-wrap;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    /* ── Scores panel ── */
    .scores-panel {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 22px 26px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .scores-panel-title {
        font-size: 10px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.10em;
        color: #94A3B8;
        margin-bottom: 18px;
    }

    /* Score rows */
    .score-row {
        display: grid;
        grid-template-columns: 1fr auto;
        align-items: center;
        gap: 10px;
        margin-bottom: 14px;
    }
    .score-meta { }
    .score-label-text {
        font-size: 13px;
        font-weight: 600;
        color: #1E293B;
        margin-bottom: 5px;
    }
    .score-desc {
        font-size: 11px;
        color: #94A3B8;
    }
    .score-track {
        width: 100%;
        height: 7px;
        background: #F1F5F9;
        border-radius: 4px;
        overflow: hidden;
        margin-top: 6px;
    }
    .score-fill {
        height: 100%;
        border-radius: 4px;
    }
    .score-number {
        font-size: 20px;
        font-weight: 800;
        text-align: right;
        line-height: 1;
    }

    /* Color tokens */
    .clr-green { color: #059669; }
    .clr-amber { color: #D97706; }
    .clr-red   { color: #DC2626; }
    .bg-green { background: linear-gradient(90deg, #059669, #34D399); }
    .bg-amber { background: linear-gradient(90deg, #D97706, #FBBF24); }
    .bg-red   { background: linear-gradient(90deg, #DC2626, #F87171); }

    /* Overall score circle */
    .overall-block {
        border-top: 1px solid #F1F5F9;
        margin-top: 6px;
        padding-top: 18px;
        display: flex;
        align-items: center;
        gap: 16px;
    }
    .overall-circle {
        width: 64px;
        height: 64px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        font-weight: 800;
        color: white;
        flex-shrink: 0;
    }
    .overall-right { }
    .overall-title {
        font-size: 14px;
        font-weight: 700;
        color: #1E293B;
    }
    .overall-sub {
        font-size: 12px;
        color: #94A3B8;
        margin-top: 2px;
    }

    /* ── Comparison summary table ── */
    .cmp-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
        background: #FFFFFF;
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }
    .cmp-table thead tr {
        background: #F8FAFC;
        border-bottom: 2px solid #E2E8F0;
    }
    .cmp-table th {
        padding: 12px 18px;
        text-align: left;
        font-weight: 700;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748B;
    }
    .cmp-table td {
        padding: 12px 18px;
        border-bottom: 1px solid #F1F5F9;
        color: #1E293B;
    }
    .cmp-table tr:last-child td { border-bottom: none; }
    .cmp-table tr:hover td { background: #FAFBFC; }
    .td-winner { font-weight: 800; color: #059669; }

    /* ── Winner banner ── */
    .winner-banner {
        background: linear-gradient(135deg, #059669 0%, #10B981 100%);
        color: white;
        border-radius: 14px;
        padding: 18px 24px;
        margin-top: 16px;
        font-size: 15px;
        font-weight: 700;
        display: flex;
        align-items: center;
        gap: 10px;
        box-shadow: 0 4px 12px rgba(5,150,105,0.25);
    }

    /* ── Empty state ── */
    .empty-state {
        text-align: center;
        padding: 90px 20px;
        background: white;
        border-radius: 18px;
        border: 1px solid #E2E8F0;
    }
    .empty-icon { font-size: 56px; margin-bottom: 18px; }
    .empty-title { font-size: 20px; font-weight: 700; color: #1E293B; }
    .empty-sub { font-size: 14px; color: #94A3B8; margin-top: 8px; line-height: 1.6; }

    /* Sidebar tweaks */
    [data-testid="stSidebar"] > div:first-child {
        background: linear-gradient(180deg, #1E1B4B 0%, #312E81 100%);
        padding-top: 2rem;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stMarkdown,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] small { color: #C7D2FE !important; }
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: #FFFFFF !important; }
    [data-testid="stSidebar"] .stSelectbox > label,
    [data-testid="stSidebar"] .stTextInput > label,
    [data-testid="stSidebar"] .stTextArea > label,
    [data-testid="stSidebar"] .stRadio > label,
    [data-testid="stSidebar"] .stCheckbox > label { color: #A5B4FC !important; font-weight: 600; font-size: 13px; }
    [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,0.12) !important; }
    [data-testid="stSidebar"] .stButton > button {
        background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
        border: none !important;
        color: white !important;
        font-weight: 700 !important;
        border-radius: 10px !important;
        padding: 12px !important;
        letter-spacing: 0.03em !important;
        box-shadow: 0 4px 12px rgba(99,102,241,0.4) !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        box-shadow: 0 6px 16px rgba(99,102,241,0.5) !important;
        transform: translateY(-1px) !important;
    }
</style>
""", unsafe_allow_html=True)


def _clr(score: float) -> str:
    if score >= 0.80:
        return "green"
    elif score >= 0.60:
        return "amber"
    return "red"


def _score_row(label: str, desc: str, score: float) -> str:
    c = _clr(score)
    return f"""
    <div class="score-row">
        <div class="score-meta">
            <div class="score-label-text">{label}</div>
            <div class="score-desc">{desc}</div>
            <div class="score-track">
                <div class="score-fill bg-{c}" style="width:{score*100:.1f}%"></div>
            </div>
        </div>
        <div class="score-number clr-{c}">{score:.2f}</div>
    </div>
    """


def render_scores(scores: dict) -> str:
    rows = _score_row("SFCS", "Semantic Fact Coverage", scores["SFCS"])
    rows += _score_row("TCPS", "Tone & Professionalism", scores["TCPS"])
    rows += _score_row("SLQS", "Structure & Linguistics", scores["SLQS"])

    ov = scores["overall"]
    c = _clr(ov)
    circle_bg = {"green": "linear-gradient(135deg,#059669,#34D399)",
                 "amber": "linear-gradient(135deg,#D97706,#FBBF24)",
                 "red":   "linear-gradient(135deg,#DC2626,#F87171)"}[c]

    overall_block = f"""
    <div class="overall-block">
        <div class="overall-circle" style="background:{circle_bg}">{ov:.2f}</div>
        <div class="overall-right">
            <div class="overall-title">Overall Score</div>
            <div class="overall-sub">Mean of SFCS · TCPS · SLQS</div>
        </div>
    </div>
    """
    return f"""
    <div class="scores-panel">
        <div class="scores-panel-title">Evaluation Scores</div>
        {rows}
        {overall_block}
    </div>
    """


def render_email(badge_cls: str, label: str, email_text: str, scores: dict | None = None) -> None:
    escaped = html.escape(email_text)
    st.markdown(
        f'<span class="badge {badge_cls}">{label}</span>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="email-card">{escaped}</div>', unsafe_allow_html=True)
    if scores:
        st.markdown(render_scores(scores), unsafe_allow_html=True)


def compute_scores(email_text: str, facts: list[str], tone: str) -> dict:
    sfcs = semantic_fact_score(email_text, facts)
    tcps = tone_professionalism_score(email_text, tone)
    slqs = structure_linguistic_score(email_text)
    overall = (sfcs + tcps + slqs) / 3
    return {
        "SFCS": round(sfcs, 3),
        "TCPS": round(tcps, 3),
        "SLQS": round(slqs, 3),
        "overall": round(overall, 3),
    }

with st.sidebar:
    st.markdown("## ✉️ Email Assistant")
    st.caption("Generate professional emails with AI-powered prompting strategies.")
    st.divider()

    intent = st.text_input(
        "Intent",
        placeholder="e.g. Follow up after interview",
        help="The core purpose of the email.",
    )
    facts_raw = st.text_area(
        "Key Facts *(one per line)*",
        placeholder="Interviewed on 10th March\nRole: AI Engineer\nExcited about opportunity",
        height=130,
        help="These facts will be woven naturally into the email body.",
    )
    tone = st.selectbox(
        "Tone",
        ["formal", "professional", "polite", "empathetic", "urgent", "casual"],
    )

    st.divider()

    mode = st.radio(
        "Model",
        ["Model A — Zero-shot", "Model B — Few-shot", "Compare Both"],
        help=(
            "**Model A:** Structured zero-shot prompt.\n\n"
            "**Model B:** Few-shot examples + role-playing system prompt.\n\n"
            "**Compare:** Run both and compare outputs side by side."
        ),
    )
    evaluate = st.checkbox(
        "Run evaluation metrics",
        value=False,
        help="Scores the output on SFCS, TCPS, and SLQS (~15–30s extra).",
    )

    st.divider()
    generate_btn = st.button("Generate", type="primary", use_container_width=True)


st.markdown("""
<div class="app-header">
    <h1>✉️ Email Generation Assistant</h1>
    <p>Compare zero-shot and few-shot prompting strategies for professional email generation.</p>
    <div class="pills">
        <span class="pill">GPT-4o-mini</span>
        <span class="pill">Zero-shot vs Few-shot</span>
        <span class="pill">LLM-as-Judge Evaluation</span>
        <span class="pill">3 Custom Metrics</span>
    </div>
</div>
""", unsafe_allow_html=True)


if not generate_btn:
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">✉️</div>
        <div class="empty-title">Ready to generate</div>
        <div class="empty-sub">
            Enter your <strong>intent</strong>, <strong>key facts</strong>, and <strong>tone</strong> in the sidebar,<br>
            then click <strong>Generate</strong> to see your email.
        </div>
    </div>
    """, unsafe_allow_html=True)

else:
    facts = [
        f.strip().lstrip("•–-").strip()
        for f in facts_raw.strip().splitlines()
        if f.strip()
    ]

    if not intent.strip():
        st.error("Please enter an intent.")
        st.stop()
    if not facts:
        st.error("Please enter at least one key fact.")
        st.stop()

    if mode == "Compare Both":
        col1, col2 = st.columns(2, gap="large")

        with col1:
            with st.spinner("Model A generating…"):
                email_a = model_a.generate_email(intent, facts, tone)
            scores_a = None
            if evaluate:
                with st.spinner("Evaluating Model A…"):
                    scores_a = compute_scores(email_a, facts, tone)
            render_email("badge-a", "Model A · Zero-shot", email_a, scores_a)

        with col2:
            with st.spinner("Model B generating…"):
                email_b = model_b.generate_email(intent, facts, tone)
            scores_b = None
            if evaluate:
                with st.spinner("Evaluating Model B…"):
                    scores_b = compute_scores(email_b, facts, tone)
            render_email("badge-b", "Model B · Few-shot", email_b, scores_b)

        if evaluate and scores_a and scores_b:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Comparison Summary**")

            metrics = [
                ("SFCS",    "Fact Coverage"),
                ("TCPS",    "Tone & Professionalism"),
                ("SLQS",    "Structure & Linguistics"),
                ("overall", "Overall"),
            ]
            rows_html = ""
            for key, label in metrics:
                a = scores_a[key]
                b = scores_b[key]
                a_str = f'<strong class="td-winner">{a:.3f}</strong>' if a > b else f"{a:.3f}"
                b_str = f'<strong class="td-winner">{b:.3f}</strong>' if b > a else f"{b:.3f}"
                winner = ("A" if a > b else "B" if b > a else "—")
                rows_html += (
                    f"<tr><td>{label}</td><td>{a_str}</td>"
                    f"<td>{b_str}</td><td class='td-winner'>{winner}</td></tr>"
                )

            ov_a = scores_a["overall"]
            ov_b = scores_b["overall"]
            if ov_b > ov_a:
                winner_text = "Model B (Few-shot + Role-playing)"
                winner_reason = "higher overall score across SFCS, TCPS, and SLQS"
            elif ov_a > ov_b:
                winner_text = "Model A (Zero-shot)"
                winner_reason = "higher overall score across SFCS, TCPS, and SLQS"
            else:
                winner_text = "Tie"
                winner_reason = "identical overall scores"

            st.markdown(f"""
            <table class="cmp-table">
                <thead>
                    <tr>
                        <th>Metric</th>
                        <th>Model A</th>
                        <th>Model B</th>
                        <th>Winner</th>
                    </tr>
                </thead>
                <tbody>{rows_html}</tbody>
            </table>
            <div class="winner-banner">
                <span>🏆</span>
                <span>Recommended for production: {winner_text} — {winner_reason}.</span>
            </div>
            """, unsafe_allow_html=True)

    else:
        use_a = "A" in mode
        model_fn   = model_a.generate_email if use_a else model_b.generate_email
        badge_cls  = "badge-a" if use_a else "badge-b"
        label      = "Model A · Zero-shot" if use_a else "Model B · Few-shot"

        with st.spinner("Generating email…"):
            email_text = model_fn(intent, facts, tone)

        scores = None
        if evaluate:
            with st.spinner("Evaluating…"):
                scores = compute_scores(email_text, facts, tone)

        render_email(badge_cls, label, email_text, scores)
