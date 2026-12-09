# ==========================================
# PhishGuard AI - Streamlit Web Application
# ==========================================
"""
Professional cybersecurity dashboard for the existing PyTorch phishing detector.

Run from the project root:

    streamlit run src/app.py

All predictions come from the saved checkpoint in models/phishguard_model.pth.
No model is trained here and no prediction result is fabricated.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# Make project modules importable whether Streamlit is launched from the root
# or from another directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = Path(__file__).resolve().parent
for _path in (str(PROJECT_ROOT), str(SRC_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from history import (  # noqa: E402
    append_record,
    clear_history,
    create_record,
    load_history,
    summarize,
)
from predict import get_model_info, load_bundle, predict_email, tokenize  # noqa: E402
from theme import (  # noqa: E402
    badge,
    brand,
    card_grid,
    empty_state,
    esc,
    footer,
    hero,
    info_card,
    kv_items,
    metric_cards,
    pipeline,
    render_css,
    result_card,
    section_heading,
    sidebar_status,
    stat_card,
    stat_grid,
)

MODEL_PATH = PROJECT_ROOT / "models" / "phishguard_model.pth"
DATASET_PATH = PROJECT_ROOT / "dataset" / "Phishing_Email.csv"

# Metrics supplied with the trained model. These are test-set results, not
# live dashboard statistics and not a promise of real-world performance.
EVALUATION_METRICS = [
    ("Accuracy", "97.29%"),
    ("Precision", "95.22%"),
    ("Recall", "98.02%"),
    ("F1-Score", "96.60%"),
]

PAGES = [
    "Dashboard",
    "Email Analyzer",
    "Analysis History",
    "About the Project",
    "Model Information",
]
NAV_LABELS = {
    "Dashboard": "▦   Dashboard",
    "Email Analyzer": "✉   Email Analyzer",
    "Analysis History": "◷   Analysis History",
    "About the Project": "◈   About the Project",
    "Model Information": "⚙   Model Information",
}

EXAMPLE_PLACEHOLDER = "Select an example…"
EXAMPLES = {
    "Safe: project follow-up": """Hi team,

Thanks for the update on the Q3 roadmap. The revised timeline looks good to me. Could you please share the meeting notes from Tuesday before Thursday so I can review the action items?

Thanks,
Alex""",
    "Phishing: urgent account verification": """URGENT SECURITY NOTICE

Dear user, your account will be suspended in 24 hours unless you verify your credentials immediately. Click here to confirm your password and payment details: https://account-verify-secure.example-login.com

Do not ignore this message. Replies to this address are not monitored.""",
}


# ==========================================
# Cached resources
# ==========================================

@st.cache_resource(show_spinner=False)
def cached_bundle(path: str):
    """Load the checkpoint once per session instead of on every rerun."""

    return load_bundle(path)


@st.cache_data(show_spinner=False)
def dataset_overview(path: str) -> dict:
    """Read only the label column for a fast, real dataset summary."""

    frame = pd.read_csv(path, usecols=["Email Type"])
    counts = frame["Email Type"].value_counts().to_dict()
    return {"rows": len(frame), "counts": counts}


# ==========================================
# Session state and callbacks
# ==========================================

def init_state() -> None:
    """Initialise all session state from real, locally stored data."""

    if "nav" not in st.session_state:
        st.session_state.nav = "Dashboard"
    if "history" not in st.session_state:
        st.session_state.history = load_history()
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "email_input" not in st.session_state:
        st.session_state.email_input = ""
    if "example_select" not in st.session_state:
        st.session_state.example_select = EXAMPLE_PLACEHOLDER
    if "confirm_clear" not in st.session_state:
        st.session_state.confirm_clear = False


def go_to(page: str) -> None:
    st.session_state.nav = page
    st.rerun()


def on_example_change() -> None:
    choice = st.session_state.get("example_select")
    if choice in EXAMPLES:
        st.session_state.email_input = EXAMPLES[choice]
        st.session_state.last_result = None


def clear_input() -> None:
    st.session_state.email_input = ""
    st.session_state.example_select = EXAMPLE_PLACEHOLDER
    st.session_state.last_result = None


def clear_all_history() -> None:
    clear_history()
    st.session_state.history = []
    st.session_state.confirm_clear = False
    st.session_state.last_result = None


def validate_email(text: str) -> str | None:
    """Reject empty or meaningless input before calling the model."""

    if not text or not text.strip():
        return "Please paste the email content you want to analyse."
    if len(tokenize(text)) < 3:
        return "This text is too short to analyse. Please provide at least a few words."
    return None


def format_time(timestamp: str) -> str:
    try:
        return datetime.fromisoformat(timestamp).strftime("%d %b %Y, %H:%M")
    except (TypeError, ValueError):
        return str(timestamp)


# ==========================================
# Charts
# ==========================================

def polished(fig: go.Figure, height: int = 280) -> go.Figure:
    """Apply the dark dashboard style to a Plotly figure."""

    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#9fb4cf", family="Inter, system-ui, sans-serif", size=12),
        margin=dict(l=12, r=12, t=12, b=12),
        hoverlabel=dict(
            bgcolor="#0f1b34", bordercolor="#22d3ee", font_color="#e6f4ff"
        ),
        legend=dict(
            orientation="h", y=-0.12, x=0.5, xanchor="center", font=dict(size=11)
        ),
    )
    return fig


def show_chart(fig: go.Figure) -> None:
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displayModeBar": False, "responsive": True},
    )


def distribution_chart(stats: dict) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=["Safe Email", "Phishing Email"],
            values=[stats["safe"], stats["phishing"]],
            hole=0.68,
            marker=dict(
                colors=["#22c55e", "#ef4444"],
                line=dict(color="#0a1226", width=2),
            ),
            textinfo="none",
            hovertemplate="%{label}<br>%{value} analyses (%{percent})<extra></extra>",
        )
    )
    fig.add_annotation(
        text=f"{stats['total']} total",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=18, color="#e6f4ff"),
    )
    return polished(fig, 270)


def confidence_chart(records: list[dict]) -> go.Figure:
    recent = records[-12:]
    fig = go.Figure(
        go.Bar(
            x=[f"#{index}" for index in range(1, len(recent) + 1)],
            y=[float(entry["confidence"]) for entry in recent],
            marker_color=[
                "#ef4444" if entry.get("is_phishing") else "#22c55e"
                for entry in recent
            ],
            customdata=[format_time(entry["timestamp"]) for entry in recent],
            hovertemplate=(
                "%{x}<br>%{customdata}<br>Confidence: %{y:.2f}%<extra></extra>"
            ),
        )
    )
    fig.update_yaxes(
        range=[0, 100],
        title="Confidence (%)",
        gridcolor="rgba(148,163,184,0.10)",
        zerolinecolor="rgba(148,163,184,0.15)",
    )
    fig.update_xaxes(showgrid=False)
    return polished(fig, 270)


# ==========================================
# Sidebar
# ==========================================

def render_sidebar(online: bool, error: str) -> None:
    with st.sidebar:
        st.markdown(brand(), unsafe_allow_html=True)
        st.markdown('<div class="side-label">WORKSPACE</div>', unsafe_allow_html=True)
        st.radio(
            "Navigation",
            PAGES,
            key="nav",
            format_func=lambda page: NAV_LABELS[page],
            label_visibility="collapsed",
        )
        st.markdown('<div class="side-divider"></div>', unsafe_allow_html=True)
        st.markdown(sidebar_status(online, error), unsafe_allow_html=True)
        st.markdown(
            '<div class="side-foot">Local session · preview-only history<br>'
            'Research prototype · Version 1.0</div>',
            unsafe_allow_html=True,
        )


# ==========================================
# Page: Dashboard
# ==========================================

def render_dashboard(bundle, stats: dict) -> None:
    st.markdown(
        hero(
            "AI-Powered Email Security",
            "Protect your inbox with intelligent phishing detection.",
            bundle is not None,
        ),
        unsafe_allow_html=True,
    )

    latest = stats["latest"]
    latest_value = latest["prediction"] if latest else "No analyses yet"
    latest_hint = (
        f"{format_time(latest['timestamp'])} · {float(latest['confidence']):.2f}% confidence"
        if latest
        else "Results appear after your first analysis"
    )
    st.markdown(
        stat_grid(
            [
                stat_card(
                    "Total Emails Analyzed", stats["total"],
                    "Saved in this browser session", "mail",
                ),
                stat_card(
                    "Safe Emails", stats["safe"],
                    "Classified as Safe Email", "check", "accent-green",
                ),
                stat_card(
                    "Phishing Emails", stats["phishing"],
                    "Classified as Phishing Email", "alert", "accent-red",
                ),
                stat_card(
                    "Latest Analysis Result", latest_value,
                    latest_hint, "clock", "accent-purple",
                ),
            ]
        ),
        unsafe_allow_html=True,
    )

    action_left, action_mid, action_right = st.columns([1, 1, 1])
    with action_left:
        st.button(
            "Analyze an email",
            type="primary",
            width="stretch",
            on_click=go_to,
            args=("Email Analyzer",),
        )
    with action_mid:
        st.button(
            "View analysis history",
            width="stretch",
            on_click=go_to,
            args=("Analysis History",),
        )
    with action_right:
        st.button(
            "Model information",
            width="stretch",
            on_click=go_to,
            args=("Model Information",),
        )

    chart_col, tips_col = st.columns([1.25, 1], gap="large")
    with chart_col:
        st.markdown(
            glass_html(
                '<div class="info-title">Classification distribution</div>'
                '<p class="info-body">Based only on emails analysed in this session.</p>'
            ),
            unsafe_allow_html=True,
        )
        if stats["total"]:
            show_chart(distribution_chart(stats))
        else:
            st.markdown(
                empty_state(
                    "No analysis data yet",
                    "Charts will appear here once you analyse an email.",
                    "chart",
                ),
                unsafe_allow_html=True,
            )

    with tips_col:
        tips = [
            (
                "Verify the sender",
                "Check the display name and reply-to address, not just the subject line.",
                "mail",
            ),
            (
                "Inspect links carefully",
                "Hover before clicking. Look for misspelled domains and unexpected redirects.",
                "scan",
            ),
            (
                "Protect credentials",
                "Never send passwords, OTPs or payment data in response to an email.",
                "lock",
            ),
        ]
        st.markdown(card_grid([info_card(title, body, ico) for title, body, ico in tips]), unsafe_allow_html=True)

    st.markdown(
        glass_html(
            '<div class="info-title">Detection pipeline</div>'
            '<p class="info-body">What happens to an email between paste and prediction.</p>'
            + pipeline(
                [
                    ("Tokenize", "Lowercase text is split into word tokens.", "mail"),
                    ("Encode", "Each token maps to an index in the saved vocabulary.", "cog"),
                    ("Pad / truncate", "Sequences are normalised to the saved length.", "chart"),
                    ("Neural network", "Embedding, hidden layer and classifier produce logits.", "spark"),
                    ("Result", "Softmax scores give the label and confidence.", "shield"),
                ]
            )
        ),
        unsafe_allow_html=True,
    )


def glass_html(content: str) -> str:
    """Small local wrapper so dashboard markup stays readable."""

    return f'<div class="glass-card">{content}</div>'


# ==========================================
# Page: Email Analyzer
# ==========================================

def render_analyzer(bundle, model_error: str) -> None:
    st.markdown(
        section_heading(
            "EMAIL ANALYZER",
            "Analyze an email",
            "Paste the complete email content below. The saved PyTorch model will "
            "classify it as Safe Email or Phishing Email and report its confidence.",
        ),
        unsafe_allow_html=True,
    )

    if model_error:
        st.error(
            "The trained model is unavailable, so analysis is disabled. "
            + model_error
        )

    st.markdown(
        '<div class="side-label" style="margin-top:4px">EMAIL CONTENT</div>',
        unsafe_allow_html=True,
    )
    st.text_area(
        "Email content",
        key="email_input",
        height=250,
        placeholder=(
            "Paste the full email here — subject, sender text, body and links.\n"
            "Example: URGENT: Your account will be closed unless you verify your password…"
        ),
        label_visibility="collapsed",
    )

    st.selectbox(
        "Or load a sample email",
        [EXAMPLE_PLACEHOLDER, *EXAMPLES.keys()],
        key="example_select",
        on_change=on_example_change,
        help="Samples are for demonstration only; choose one to fill the input box.",
    )

    button_col, clear_col = st.columns([1, 1])
    with button_col:
        analyze_clicked = st.button(
            "Analyze Email",
            type="primary",
            width="stretch",
            disabled=bundle is None,
            help="Run real inference with models/phishguard_model.pth",
        )
    with clear_col:
        st.button(
            "Clear Input",
            width="stretch",
            on_click=clear_input,
        )

    if analyze_clicked:
        text = st.session_state.get("email_input", "")
        problem = validate_email(text)
        if problem:
            st.warning(problem)
        else:
            try:
                with st.spinner("Analysing email with the saved neural network…"):
                    result = predict_email(text, bundle)
                    st.session_state.history = append_record(create_record(text, result))
                    st.session_state.last_result = result
            except FileNotFoundError as exc:
                st.error(str(exc))
            except ValueError as exc:
                st.warning(str(exc))
            except Exception as exc:
                st.error(f"Analysis failed unexpectedly: {exc}")
            else:
                st.rerun()

    result = st.session_state.get("last_result")
    if result is not None:
        st.markdown('<div style="height:22px"></div>', unsafe_allow_html=True)
        st.markdown(result_card(result), unsafe_allow_html=True)
        details = [
            ("Tokens analysed", f"{result['token_count']:,}"),
            ("Input sequence length", f"{result['sequence_length']:,}"),
            ("Truncated to limit", "Yes" if result["truncated"] else "No"),
        ]
        st.markdown(kv_items(details), unsafe_allow_html=True)
        st.markdown(
            '<div class="disclaimer">Prediction generated locally by the saved '
            'PyTorch checkpoint. Confidence is a model score, not a guarantee.</div>',
            unsafe_allow_html=True,
        )


# ==========================================
# Page: Analysis History
# ==========================================

def render_history() -> None:
    records = st.session_state.history
    stats = summarize(records)

    st.markdown(
        section_heading(
            "ANALYSIS HISTORY",
            "Analysis history",
            "A local record of the emails analysed during this session. Only a "
            "short preview is saved — the full email is never written to disk.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        stat_grid(
            [
                stat_card("Total Analyses", stats["total"], "Stored locally", "mail"),
                stat_card("Safe Emails", stats["safe"], "Real session count", "check", "accent-green"),
                stat_card("Phishing Emails", stats["phishing"], "Real session count", "alert", "accent-red"),
                stat_card(
                    "Latest Result",
                    stats["latest"]["prediction"] if stats["latest"] else "—",
                    format_time(stats["latest"]["timestamp"]) if stats["latest"] else "No analyses yet",
                    "clock",
                    "accent-purple",
                ),
            ]
        ),
        unsafe_allow_html=True,
    )

    if not records:
        st.markdown(
            empty_state(
                "No analyses yet",
                "Visit Email Analyzer to classify your first email. Results will be stored here.",
                "clock",
            ),
            unsafe_allow_html=True,
        )
        return

    chart_col, trend_col = st.columns([1, 1.25], gap="large")
    with chart_col:
        st.markdown(
            glass_html('<div class="info-title">Class distribution</div>'),
            unsafe_allow_html=True,
        )
        show_chart(distribution_chart(stats))
    with trend_col:
        st.markdown(
            glass_html('<div class="info-title">Confidence of recent analyses</div>'),
            unsafe_allow_html=True,
        )
        if len(records) >= 2:
            show_chart(confidence_chart(records))
        else:
            st.markdown(
                empty_state(
                    "More data needed",
                    "Analyse at least two emails to see the confidence trend.",
                    "chart",
                ),
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div style="margin:22px 0 10px" class="info-title">Recent results</div>',
        unsafe_allow_html=True,
    )
    rows = []
    for entry in reversed(records[-50:]):
        rows.append(
            "<tr>"
            f"<td>{esc(format_time(entry['timestamp']))}</td>"
            f"<td class='preview-cell'>{esc(entry['preview'])}</td>"
            f"<td>{badge(entry['prediction'])}</td>"
            f"<td>{float(entry['confidence']):.2f}%</td>"
            "</tr>"
        )
    st.markdown(
        '<div class="history-wrap"><table class="history-table">'
        "<thead><tr><th>Date &amp; time</th><th>Email preview</th>"
        "<th>Prediction</th><th>Confidence</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="muted" style="font-size:0.75rem;margin-top:10px">'
        "Preview-only storage. The most recent 50 entries are shown; up to 200 are kept locally."
        "</p>",
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)
    st.checkbox(
        "I understand that this permanently deletes the saved history",
        key="confirm_clear",
    )
    st.button(
        "Clear history",
        type="secondary",
        disabled=not st.session_state.confirm_clear,
        on_click=clear_all_history,
        icon=":material/delete:",
    )


# ==========================================
# Page: About
# ==========================================

def render_about() -> None:
    st.markdown(
        section_heading(
            "ABOUT THE PROJECT",
            "About PhishGuard AI",
            "A university AI / cybersecurity project that turns a trained deep "
            "learning model into a practical, explainable email triage tool.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        glass_html(
            '<div class="info-title">Our mission</div>'
            '<p class="info-body">Phishing remains one of the most effective ways to '
            'steal credentials and deliver malware. This application analyses the '
            'language of an email with a neural network trained on a labelled email '
            'dataset, then presents the result with its confidence so a user can '
            'make a faster, better-informed decision.</p>'
        ),
        unsafe_allow_html=True,
    )

    features = [
        ("Real PyTorch inference", "Predictions come from the existing saved checkpoint — never from placeholders.", "shield"),
        ("Transparent confidence", "Softmax scores for both classes are shown alongside the decision.", "chart"),
        ("Local privacy", "Only a short preview is stored; full email bodies stay in memory.", "lock"),
        ("Responsive interface", "A dark security dashboard designed for desktop, tablet and mobile.", "spark"),
    ]
    st.markdown(card_grid([info_card(title, body, ico) for title, body, ico in features]), unsafe_allow_html=True)

    st.markdown(
        glass_html(
            '<div class="info-title">Technology stack</div>'
            '<div class="tag-row">'
            + "".join(
                f'<span class="chip">{esc(tag)}</span>'
                for tag in ["Python", "Streamlit", "PyTorch", "NumPy", "Pandas", "Plotly", "HTML / CSS"]
            )
            + "</div>"
        ),
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    st.markdown(
        glass_html('<div class="info-title">Dataset overview</div>'),
        unsafe_allow_html=True,
    )
    try:
        overview = dataset_overview(str(DATASET_PATH))
        counts = overview["counts"]
        safe_count = counts.get("Safe Email", 0)
        phishing_count = counts.get("Phishing Email", 0)
        st.markdown(
            kv_items(
                [
                    ("Rows in CSV", f"{overview['rows']:,}"),
                    ("Safe Email", f"{safe_count:,}"),
                    ("Phishing Email", f"{phishing_count:,}"),
                ]
            ),
            unsafe_allow_html=True,
        )
        st.markdown(
            '<p class="muted" style="font-size:0.76rem">Source: '
            'dataset/Phishing_Email.csv. Counts are read from the file on this machine.</p>',
            unsafe_allow_html=True,
        )
    except Exception as exc:
        st.markdown(
            empty_state("Dataset unavailable", f"The dataset could not be read: {exc}", "info"),
            unsafe_allow_html=True,
        )

    st.markdown(
        glass_html(
            '<div class="info-title">Responsible use</div>'
            '<p class="info-body">This is a research prototype, not a certified security '
            'product. It analyses text only, so it cannot inspect attachments, headers, '
            'sender authentication (SPF/DKIM/DMARC) or live URLs. Use it as an aid, keep '
            'multi-factor authentication enabled, and report suspicious messages to your '
            'security team.</p>'
        ),
        unsafe_allow_html=True,
    )


# ==========================================
# Page: Model Information
# ==========================================

def render_model_info(bundle, info: dict | None) -> None:
    st.markdown(
        section_heading(
            "MODEL INFORMATION",
            "Inside the detection engine",
            "Architecture and evaluation details of the model already trained for this project.",
        ),
        unsafe_allow_html=True,
    )

    st.markdown(metric_cards(EVALUATION_METRICS), unsafe_allow_html=True)
    st.markdown(
        '<div class="disclaimer">Evaluation results from the current test dataset '
        '(reported by the project training script). They are not dashboard '
        'statistics and are not a guarantee of real-world performance.</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    if info:
        st.markdown(
            glass_html(
                '<div class="info-title">Saved checkpoint configuration</div>'
                '<p class="info-body">Read directly from models/phishguard_model.pth.</p>'
                + kv_items(
                    [
                        ("Vocabulary size", f"{info['vocab_size']:,}"),
                        ("Embedding dimension", info["embedding_dim"]),
                        ("Hidden dimension", info["hidden_dim"]),
                        ("Max sequence length", info["max_length"]),
                        ("Classes", info["num_classes"]),
                        ("Parameters", f"{info['parameters']:,}"),
                        ("Checkpoint size", f"{info['checkpoint_size_mb']} MB"),
                        ("Inference device", info["device"]),
                    ]
                )
            ),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            empty_state(
                "Checkpoint metadata unavailable",
                "The saved model could not be loaded, so its configuration is not shown.",
                "cog",
            ),
            unsafe_allow_html=True,
        )

    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    explainers = [
        (
            "What PhishGuard AI does",
            "It takes raw email text and produces one of two labels: Safe Email (0) or "
            "Phishing Email (1), together with a confidence score. The score comes from "
            "the model's output layer; it is a model signal, not a certified probability.",
        ),
        (
            "How NLP processes the text",
            "Natural language processing converts unstructured text into numbers a "
            "neural network can use. Here the text is lowercased and split into word "
            "tokens before any numeric conversion happens.",
        ),
        (
            "What tokenization means",
            "Tokenization is the step of splitting a sentence into smaller units called "
            "tokens — in this project, word-like sequences found by a regular "
            "expression. For example, 'Verify your account now' becomes "
            "['verify', 'your', 'account', 'now'].",
        ),
        (
            "What vocabulary encoding means",
            "Every token is looked up in the vocabulary saved with the model and replaced "
            "by its integer index. Words that were not seen during training are mapped to "
            "the special <UNK> token. This preserves the same input representation used "
            "during training.",
        ),
        (
            "Why padding is used",
            "A neural network expects a fixed-size input batch. Short emails are filled "
            "with the special <PAD> index up to the saved maximum length, while longer "
            "emails are truncated. The model masks these padding positions so they do "
            "not contribute to the pooled representation.",
        ),
        (
            "How the PyTorch network works",
            "An embedding layer turns each index into a learned 128-dimensional vector. "
            "The vectors are averaged (ignoring padding) into one email representation, "
            "passed through a fully connected layer with ReLU activation and dropout, "
            "and finally mapped to two output scores by the classifier layer.",
        ),
        (
            "How predictions are generated",
            "A softmax function converts the two output scores into probabilities that "
            "sum to 100%. The higher-scoring class becomes the prediction and its score "
            "is shown as confidence. Inference runs in evaluation mode with gradients "
            "disabled, using only the saved weights — no retraining takes place.",
        ),
    ]
    for index, (title, body) in enumerate(explainers, start=1):
        with st.expander(f"{index}. {title}", expanded=index == 1):
            st.markdown(body)

    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    st.markdown(
        glass_html(
            '<div class="info-title">From raw text to a prediction</div>'
            + pipeline(
                [
                    ("Raw email", "User pastes the email content.", "mail"),
                    ("Tokens", "Lowercase words are extracted.", "scan"),
                    ("Indices", "Vocabulary maps tokens to integers.", "cog"),
                    ("Padding", "Sequence is fixed to the saved length.", "chart"),
                    ("Softmax", "Network outputs both class scores.", "spark"),
                ]
            )
        ),
        unsafe_allow_html=True,
    )

    st.markdown(
        glass_html(
            '<div class="info-title">Classes and limitations</div>'
            '<p class="info-body">Label mapping: Safe Email = 0, Phishing Email = 1. '
            'The model was trained on a specific dataset, so unfamiliar wording, '
            'other languages, image-only emails and adversarial messages can reduce '
            'accuracy. Always combine this tool with email authentication, awareness '
            'training and a layered security stack.</p>'
        ),
        unsafe_allow_html=True,
    )


# ==========================================
# Application entry point
# ==========================================

def main() -> None:
    st.set_page_config(
        page_title="PhishGuard AI | Email Security",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(render_css(), unsafe_allow_html=True)
    init_state()

    try:
        bundle = cached_bundle(str(MODEL_PATH))
        model_error = ""
    except FileNotFoundError as exc:
        bundle = None
        model_error = str(exc)
    except Exception as exc:
        bundle = None
        model_error = f"Unexpected error while loading the checkpoint: {exc}"

    render_sidebar(bundle is not None, model_error)

    page = st.session_state.nav
    stats = summarize(st.session_state.history)

    if page == "Dashboard":
        render_dashboard(bundle, stats)
    elif page == "Email Analyzer":
        render_analyzer(bundle, model_error)
    elif page == "Analysis History":
        render_history()
    elif page == "About the Project":
        render_about()
    elif page == "Model Information":
        info = None
        if bundle is not None:
            try:
                info = get_model_info(bundle)
            except Exception:
                info = None
        render_model_info(bundle, info)

    st.markdown(footer(), unsafe_allow_html=True)


if __name__ == "__main__":
    main()
