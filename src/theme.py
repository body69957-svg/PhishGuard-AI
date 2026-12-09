# ==========================================
# PhishGuard AI - Presentation Layer Helpers
# ==========================================
"""
Custom CSS and small HTML component builders for the Streamlit dashboard.

All user-controlled values are HTML-escaped before being inserted into markup.
"""

from __future__ import annotations

import html
from typing import Any, Iterable


CSS = r"""
:root {
    --bg: #060a16;
    --panel: rgba(14, 23, 44, 0.72);
    --panel-strong: rgba(11, 19, 38, 0.92);
    --border: rgba(34, 211, 238, 0.14);
    --border-hover: rgba(34, 211, 238, 0.38);
    --cyan: #22d3ee;
    --blue: #3b82f6;
    --purple: #8b5cf6;
    --green: #22c55e;
    --red: #ef4444;
    --text: #dce8f9;
    --muted: #8297b5;
}

/* ---------- Global canvas ---------- */
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(1100px 620px at 88% -12%, rgba(124, 58, 237, 0.20), transparent 60%),
        radial-gradient(900px 520px at 2% 18%, rgba(8, 145, 178, 0.14), transparent 58%),
        linear-gradient(180deg, #070c1b 0%, #050912 100%);
    background-attachment: fixed;
    color: var(--text);
}
.main .block-container {
    padding: 26px 34px 60px;
    max-width: 1440px;
}
.stApp, .stMarkdown, p, li, label, .stTextInput, .stSelectBox {
    color: var(--text) !important;
}
h1, h2, h3, h4 { font-weight: 650; letter-spacing: -0.02em; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1429 0%, #070c1b 70%, #060a14 100%) !important;
    border-right: 1px solid rgba(34, 211, 238, 0.16);
    box-shadow: 12px 0 40px rgba(0, 0, 0, 0.28);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 18px; }
[data-testid="stSidebar"] [role="radiogroup"] {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 6px;
}
[data-testid="stSidebar"] [role="radio"] {
    padding: 10px 12px !important;
    border-radius: 11px !important;
    border: 1px solid transparent !important;
    color: #9db1ce !important;
    font-size: 0.92rem !important;
    font-weight: 550 !important;
    transition: all 0.2s ease !important;
}
[data-testid="stSidebar"] [role="radio"]:hover {
    color: #e6f7ff !important;
    background: rgba(34, 211, 238, 0.07) !important;
    border-color: rgba(34, 211, 238, 0.18) !important;
}
[data-testid="stSidebar"] [role="radio"][aria-checked="true"] {
    color: #eafcff !important;
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.20), rgba(59, 130, 246, 0.05)) !important;
    border-color: rgba(34, 211, 238, 0.38) !important;
    box-shadow: inset 3px 0 0 var(--cyan), 0 6px 18px rgba(34, 211, 238, 0.08);
}
.side-label {
    margin: 26px 0 4px;
    font-size: 0.66rem;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #61789a;
    font-weight: 700;
}
.side-divider {
    height: 1px;
    margin: 24px 0 18px;
    background: linear-gradient(90deg, rgba(34, 211, 238, 0.28), transparent);
}
.side-status {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 12px;
    border-radius: 12px;
    background: rgba(15, 25, 48, 0.7);
    border: 1px solid var(--border);
    font-size: 0.76rem;
    line-height: 1.45;
    color: var(--muted);
}
.side-status strong { color: var(--text); display: block; font-size: 0.8rem; }
.side-dot {
    width: 8px; height: 8px; flex: 0 0 auto;
    margin-top: 5px; border-radius: 50%;
}
.side-dot.online {
    background: #22c55e;
    box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.55);
    animation: pulse 2s infinite;
}
.side-dot.offline { background: #ef4444; }
.side-foot {
    margin-top: 18px;
    font-size: 0.7rem;
    color: #5d7394;
    line-height: 1.5;
}

/* ---------- Brand ---------- */
.brand { display: flex; align-items: center; gap: 12px; }
.brand-mark {
    width: 42px; height: 42px;
    display: grid; place-items: center;
    border-radius: 13px;
    color: #06111f;
    background: linear-gradient(135deg, var(--cyan), var(--blue) 60%, var(--purple));
    box-shadow: 0 6px 22px rgba(34, 211, 238, 0.28);
}
.brand-name { font-size: 1.08rem; font-weight: 750; letter-spacing: -0.01em; line-height: 1.1; }
.brand-sub { font-size: 0.66rem; letter-spacing: 0.16em; text-transform: uppercase; color: #6d87a9; margin-top: 3px; }

/* ---------- Hero ---------- */
.hero {
    position: relative;
    overflow: hidden;
    padding: 38px 38px 34px;
    border-radius: 22px;
    border: 1px solid rgba(34, 211, 238, 0.20);
    background:
        radial-gradient(600px 300px at 92% 8%, rgba(139, 92, 246, 0.24), transparent 62%),
        linear-gradient(120deg, rgba(13, 26, 51, 0.94), rgba(8, 15, 31, 0.88));
    box-shadow: 0 20px 60px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.04);
    animation: fadeUp 0.5s ease both;
}
.hero::before {
    content: "";
    position: absolute; inset: 0;
    background-image:
        linear-gradient(rgba(34, 211, 238, 0.045) 1px, transparent 1px),
        linear-gradient(90deg, rgba(34, 211, 238, 0.045) 1px, transparent 1px);
    background-size: 34px 34px;
    mask-image: linear-gradient(90deg, transparent 30%, black 100%);
    pointer-events: none;
}
.hero > * { position: relative; z-index: 1; }
.hero-kicker {
    display: inline-flex; align-items: center; gap: 8px;
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.16em;
    text-transform: uppercase; color: var(--cyan);
}
.hero-title {
    margin: 14px 0 10px;
    font-size: clamp(2rem, 4.2vw, 3.15rem);
    line-height: 1.08;
    font-weight: 750;
    background: linear-gradient(92deg, #a5f3fc 0%, #93c5fd 48%, #c4b5fd 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.hero-sub { margin: 0; color: #a9bdd7; font-size: 1.02rem; max-width: 660px; line-height: 1.6; }
.hero-actions { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 24px; }

/* ---------- Status ---------- */
.status-pill {
    display: inline-flex; align-items: center; gap: 9px;
    padding: 8px 15px; border-radius: 999px;
    font-size: 0.72rem; font-weight: 700; letter-spacing: 0.11em;
    text-transform: uppercase;
}
.status-online { color: #86efac; background: rgba(34, 197, 94, 0.10); border: 1px solid rgba(34, 197, 94, 0.34); }
.status-offline { color: #fca5a5; background: rgba(239, 68, 68, 0.10); border: 1px solid rgba(239, 68, 68, 0.34); }
.dot { width: 8px; height: 8px; border-radius: 50%; background: currentColor; box-shadow: 0 0 0 0 currentColor; animation: pulse 2s infinite; }
.status-offline .dot { animation: none; }

/* ---------- Glass panels & stats ---------- */
.glass-card {
    position: relative;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid var(--border);
    background: linear-gradient(145deg, rgba(19, 32, 60, 0.78), rgba(10, 17, 34, 0.74));
    box-shadow: 0 14px 42px rgba(0, 0, 0, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.035);
    backdrop-filter: blur(14px);
    transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
    animation: fadeUp 0.45s ease both;
}
.glass-card:hover {
    transform: translateY(-3px);
    border-color: var(--border-hover);
    box-shadow: 0 18px 48px rgba(0, 0, 0, 0.38), 0 0 26px rgba(34, 211, 238, 0.06);
}
.stat-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
    gap: 16px;
    margin: 22px 0;
}
.stat-card {
    position: relative; overflow: hidden;
    padding: 20px; border-radius: 17px;
    border: 1px solid var(--border);
    background: linear-gradient(150deg, rgba(18, 30, 56, 0.85), rgba(9, 16, 33, 0.78));
    box-shadow: 0 12px 34px rgba(0, 0, 0, 0.26);
    transition: transform 0.22s ease, border-color 0.22s ease;
    animation: fadeUp 0.45s ease both;
}
.stat-card:hover { transform: translateY(-4px); border-color: var(--border-hover); }
.stat-card::after {
    content: ""; position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--cyan), transparent 75%);
}
.stat-card.accent-green::after { background: linear-gradient(90deg, var(--green), transparent 75%); }
.stat-card.accent-red::after { background: linear-gradient(90deg, var(--red), transparent 75%); }
.stat-card.accent-purple::after { background: linear-gradient(90deg, var(--purple), transparent 75%); }
.stat-top { display: flex; align-items: center; gap: 9px; color: var(--muted); }
.stat-icon { display: grid; place-items: center; color: var(--cyan); }
.accent-green .stat-icon { color: #4ade80; }
.accent-red .stat-icon { color: #f87171; }
.accent-purple .stat-icon { color: #a78bfa; }
.stat-label { font-size: 0.73rem; letter-spacing: 0.11em; text-transform: uppercase; font-weight: 700; }
.stat-value { margin-top: 14px; font-size: 2rem; font-weight: 750; letter-spacing: -0.03em; line-height: 1.1; }
.stat-hint { margin-top: 6px; font-size: 0.77rem; color: var(--muted); }

/* ---------- Section headings ---------- */
.section-heading { margin: 4px 0 24px; animation: fadeUp 0.4s ease both; }
.eyebrow {
    font-size: 0.68rem; letter-spacing: 0.18em; text-transform: uppercase;
    font-weight: 750; color: var(--cyan);
}
.section-title { margin: 8px 0 6px; font-size: clamp(1.55rem, 2.8vw, 2.15rem); }
.section-subtitle { margin: 0; color: var(--muted); font-size: 0.96rem; line-height: 1.6; max-width: 780px; }

/* ---------- Buttons & inputs ---------- */
.stButton > button {
    border-radius: 11px !important;
    border: 1px solid rgba(34, 211, 238, 0.25) !important;
    background: rgba(16, 27, 50, 0.8) !important;
    color: #d7e7fa !important;
    font-weight: 650 !important;
    padding: 0.62rem 1.1rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover:not(:disabled) {
    transform: translateY(-2px);
    border-color: rgba(34, 211, 238, 0.58) !important;
    box-shadow: 0 8px 24px rgba(34, 211, 238, 0.13);
}
.stButton > button[kind="primary"] {
    background: linear-gradient(95deg, #0e7490, #2563eb 58%, #7c3aed) !important;
    border: 1px solid rgba(165, 243, 252, 0.28) !important;
    color: #ffffff !important;
    box-shadow: 0 8px 26px rgba(37, 99, 235, 0.28) !important;
}
.stButton > button:disabled { opacity: 0.45 !important; }
[data-testid="stTextArea"] textarea {
    background: rgba(7, 13, 27, 0.78) !important;
    border: 1px solid rgba(34, 211, 238, 0.20) !important;
    border-radius: 14px !important;
    color: #dceaff !important;
    font-family: "JetBrains Mono", "SFMono-Regular", Consolas, monospace !important;
    font-size: 0.9rem !important;
    line-height: 1.65 !important;
    padding: 14px !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(34, 211, 238, 0.6) !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.09) !important;
}
[data-testid="stTextArea"] textarea::placeholder { color: #5d7596 !important; }
[data-testid="stSelectbox"] > div > div {
    background: rgba(10, 18, 36, 0.85) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}
[data-testid="stCheckbox"] label { color: var(--muted) !important; }
[data-testid="stExpander"] details {
    background: rgba(12, 21, 41, 0.62) !important;
    border: 1px solid var(--border) !important;
    border-radius: 13px !important;
}
[data-testid="stExpander"] summary { color: var(--text) !important; font-weight: 650 !important; }

/* ---------- Result card ---------- */
.result-card {
    position: relative; overflow: hidden;
    padding: 28px; border-radius: 20px;
    border: 1px solid rgba(34, 197, 94, 0.35);
    background: radial-gradient(520px 240px at 100% 0%, rgba(34, 197, 94, 0.14), transparent 65%),
                linear-gradient(145deg, rgba(13, 32, 34, 0.9), rgba(8, 18, 28, 0.88));
    box-shadow: 0 20px 54px rgba(0, 0, 0, 0.34);
    animation: fadeUp 0.45s ease both;
}
.result-card.danger {
    border-color: rgba(239, 68, 68, 0.40);
    background: radial-gradient(520px 240px at 100% 0%, rgba(239, 68, 68, 0.16), transparent 65%),
                linear-gradient(145deg, rgba(40, 17, 26, 0.9), rgba(15, 13, 26, 0.9));
}
.result-head { display: flex; align-items: center; gap: 16px; flex-wrap: wrap; }
.result-icon {
    width: 54px; height: 54px; flex: 0 0 auto;
    display: grid; place-items: center; border-radius: 15px;
    background: rgba(34, 197, 94, 0.14); color: #4ade80;
    border: 1px solid rgba(34, 197, 94, 0.32);
}
.danger .result-icon { background: rgba(239, 68, 68, 0.14); color: #f87171; border-color: rgba(239, 68, 68, 0.34); }
.result-title { font-size: 1.55rem; font-weight: 750; margin: 0; }
.result-card.safe .result-title { color: #86efac; }
.result-card.danger .result-title { color: #fca5a5; }
.result-tag { font-size: 0.68rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); margin-top: 4px; }
.result-confidence { margin-left: auto; text-align: right; }
.result-confidence .num { font-size: 2.15rem; font-weight: 750; letter-spacing: -0.04em; }
.result-card.safe .num { color: #86efac; }
.result-card.danger .num { color: #fca5a5; }
.result-confidence .cap { font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.12em; color: var(--muted); }
.result-message { margin: 20px 0 0; color: #b9cbe2; font-size: 0.94rem; line-height: 1.65; }
.prob-block { margin-top: 22px; display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; }
.prob-meta { display: flex; justify-content: space-between; font-size: 0.78rem; color: #b3c6de; margin-bottom: 7px; }
.prob-meta span:last-child { font-variant-numeric: tabular-nums; font-weight: 700; }
.prob-track { height: 7px; border-radius: 99px; background: rgba(255, 255, 255, 0.07); overflow: hidden; }
.prob-fill { height: 100%; border-radius: 99px; transition: width 0.5s ease; }
.bar-safe { background: linear-gradient(90deg, #16a34a, #4ade80); }
.bar-phishing { background: linear-gradient(90deg, #dc2626, #fb7185); }
.disclaimer {
    margin-top: 18px; padding: 10px 13px; border-radius: 10px;
    background: rgba(148, 163, 184, 0.07);
    border: 1px solid rgba(148, 163, 184, 0.13);
    color: #93a8c4; font-size: 0.75rem; line-height: 1.5;
}

/* ---------- Tables, badges, lists ---------- */
.history-wrap { overflow-x: auto; border-radius: 15px; border: 1px solid var(--border); }
.history-table { width: 100%; border-collapse: collapse; min-width: 680px; font-size: 0.84rem; }
.history-table th {
    text-align: left; padding: 13px 16px; color: #7e96b6;
    font-size: 0.67rem; letter-spacing: 0.13em; text-transform: uppercase;
    background: rgba(10, 18, 36, 0.85); border-bottom: 1px solid var(--border);
}
.history-table td { padding: 13px 16px; border-bottom: 1px solid rgba(148, 163, 184, 0.08); color: #c4d5e9; }
.history-table tr:last-child td { border-bottom: none; }
.history-table tbody tr:hover { background: rgba(34, 211, 238, 0.045); }
.preview-cell { max-width: 420px; color: #9fb4cf; }
.badge {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 5px 10px; border-radius: 999px; font-size: 0.72rem; font-weight: 700;
    white-space: nowrap;
}
.badge-safe { color: #86efac; background: rgba(34, 197, 94, 0.12); border: 1px solid rgba(34, 197, 94, 0.30); }
.badge-danger { color: #fca5a5; background: rgba(239, 68, 68, 0.12); border: 1px solid rgba(239, 68, 68, 0.30); }
.badge-neutral { color: #a5b4fc; background: rgba(99, 102, 241, 0.12); border: 1px solid rgba(99, 102, 241, 0.30); }
.badge-dot { width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.empty-state {
    padding: 34px 24px; text-align: center; border-radius: 16px;
    border: 1px dashed rgba(34, 211, 238, 0.24);
    background: rgba(10, 18, 36, 0.5); color: var(--muted);
}
.empty-state .empty-icon { color: var(--cyan); margin-bottom: 10px; }
.empty-state h3 { margin: 0 0 6px; color: var(--text); font-size: 1.02rem; }
.empty-state p { margin: 0; font-size: 0.86rem; }

/* ---------- Pipeline, grids, tips ---------- */
.pipeline { display: grid; grid-template-columns: repeat(auto-fit, minmax(158px, 1fr)); gap: 12px; margin-top: 14px; }
.pipeline-step {
    padding: 17px; border-radius: 14px; border: 1px solid var(--border);
    background: rgba(12, 21, 41, 0.66); transition: border-color 0.2s ease, transform 0.2s ease;
}
.pipeline-step:hover { border-color: var(--border-hover); transform: translateY(-3px); }
.pipeline-step .step-no { font-size: 0.65rem; letter-spacing: 0.14em; color: var(--cyan); font-weight: 750; }
.pipeline-step .step-title { margin-top: 9px; font-weight: 700; font-size: 0.9rem; }
.pipeline-step .step-desc { margin-top: 5px; color: var(--muted); font-size: 0.76rem; line-height: 1.5; }
.card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(245px, 1fr)); gap: 16px; margin-top: 16px; }
.info-title { font-size: 1rem; font-weight: 700; margin: 0 0 7px; }
.info-body { color: #a9bdd6; font-size: 0.86rem; line-height: 1.65; margin: 0; }
.tag-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.chip {
    padding: 6px 11px; border-radius: 8px; font-size: 0.73rem; font-weight: 650;
    color: #a5f3fc; background: rgba(34, 211, 238, 0.08); border: 1px solid rgba(34, 211, 238, 0.20);
}
.kv-list { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin-top: 14px; }
.kv-item { padding: 14px; border-radius: 11px; background: rgba(6, 12, 26, 0.6); border: 1px solid rgba(148, 163, 184, 0.10); }
.kv-key { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.11em; color: #7188a8; }
.kv-value { margin-top: 5px; font-size: 1.05rem; font-weight: 700; color: #dcecff; }
.metric-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(165px, 1fr)); gap: 14px; margin: 18px 0; }
.metric-card {
    padding: 18px; border-radius: 15px; text-align: center;
    background: linear-gradient(150deg, rgba(19, 33, 61, 0.85), rgba(9, 16, 33, 0.78));
    border: 1px solid var(--border);
}
.metric-card .value {
    font-size: 1.9rem; font-weight: 750; letter-spacing: -0.03em;
    background: linear-gradient(90deg, #67e8f9, #a78bfa);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.metric-card .label { margin-top: 6px; font-size: 0.75rem; color: var(--muted); }

/* ---------- Footer ---------- */
.footer {
    margin-top: 46px; padding-top: 20px;
    border-top: 1px solid rgba(148, 163, 184, 0.12);
    display: flex; justify-content: space-between; gap: 14px; flex-wrap: wrap;
    font-size: 0.74rem; color: #6f86a6;
}
.footer strong { color: #9fb6d4; }
.muted { color: var(--muted); }

/* ---------- Animations ---------- */
@keyframes fadeUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.55); }
    70% { box-shadow: 0 0 0 9px rgba(34, 197, 94, 0); }
    100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0); }
}

/* ---------- Responsive ---------- */
@media (max-width: 900px) {
    .main .block-container { padding: 18px 18px 44px; }
    .hero { padding: 26px 22px; }
    .glass-card { padding: 19px; }
    .result-card { padding: 21px; }
    .result-confidence { margin-left: 0; text-align: left; }
}
@media (max-width: 600px) {
    .main .block-container { padding: 14px 12px 36px; }
    .hero-title { font-size: 1.85rem; }
    .hero-sub { font-size: 0.92rem; }
    .stat-grid { grid-template-columns: 1fr; }
    .stat-value { font-size: 1.7rem; }
    .result-confidence .num { font-size: 1.75rem; }
    .footer { flex-direction: column; }
}
"""


ICONS: dict[str, str] = {
    "shield": "M9 12.75 11.25 15 15 9.75M21 12c0 1.268-.63 2.39-1.593 3.068a3.745 3.745 0 0 1-1.043 3.296 3.745 3.745 0 0 1-3.296 1.043A3.745 3.745 0 0 1 12 21c-1.268 0-2.39-.63-3.068-1.593a3.746 3.746 0 0 1-3.296-1.043 3.745 3.745 0 0 1-1.043-3.296A3.745 3.745 0 0 1 3 12c0-1.268.63-2.39 1.593-3.068a3.745 3.745 0 0 1 1.043-3.296 3.746 3.746 0 0 1 3.296-1.043A3.745 3.745 0 0 1 12 3c1.268 0 2.39.63 3.068 1.593a3.746 3.746 0 0 1 3.296 1.043 3.745 3.745 0 0 1 1.043 3.296A3.745 3.745 0 0 1 21 12Z",
    "alert": "M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z",
    "mail": "M21.75 6.75v10.5a2.25 2.25 0 0 1-2.25 2.25h-15a2.25 2.25 0 0 1-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0 0 19.5 4.5h-15a2.25 2.25 0 0 0-2.25 2.25m19.5 0v.243a2.25 2.25 0 0 1-1.07 1.916l-7.5 4.615a2.25 2.25 0 0 1-2.36 0L3.32 8.91a2.25 2.25 0 0 1-1.07-1.916V6.75",
    "clock": "M12 6v6h4.5m4.5 0a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z",
    "chart": "M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 0 1 3 19.875v-6.75ZM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V8.625ZM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 0 1-1.125-1.125V4.125Z",
    "cog": "M9.594 3.94c.09-.542.56-.94 1.11-.94h2.593c.55 0 1.02.398 1.11.94l.213 1.281c.063.374.313.686.645.87.074.04.147.083.22.127.325.196.72.257 1.075.124l1.217-.456a1.125 1.125 0 0 1 1.37.49l1.296 2.247a1.125 1.125 0 0 1-.26 1.431l-1.003.827c-.293.24-.438.613-.431.992a6.759 6.759 0 0 1 0 .255c-.007.378.138.75.43.99l1.005.828c.424.35.534.954.26 1.43l-1.298 2.247a1.125 1.125 0 0 1-1.369.491l-1.217-.456c-.355-.133-.75-.072-1.076.124a6.57 6.57 0 0 1-.22.128c-.331.183-.581.495-.644.869l-.213 1.28c-.09.543-.56.941-1.11.941h-2.594c-.55 0-1.019-.398-1.11-.94l-.213-1.281c-.062-.374-.312-.686-.644-.87a6.52 6.52 0 0 1-.22-.127c-.325-.196-.72-.257-1.076-.124l-1.217.456a1.125 1.125 0 0 1-1.369-.49l-1.297-2.247a1.125 1.125 0 0 1 .26-1.431l1.004-.827c.292-.24.437-.613.43-.992a6.932 6.932 0 0 1 0-.255c.007-.378-.138-.75-.43-.99l-1.004-.828a1.125 1.125 0 0 1-.26-1.43l1.297-2.247a1.125 1.125 0 0 1 1.37-.491l1.216.456c.356.133.751.072 1.076-.124.072-.044.146-.086.22-.128.332-.183.582-.495.644-.869l.214-1.281ZM15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z",
    "info": "M11.25 11.25l.041-.02a.75.75 0 0 1 1.063.852l-.708 2.836a.75.75 0 0 0 1.063.853l.041-.021M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-9-3.75h.008v.008H12V8.25Z",
    "spark": "M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.456 2.456L21.75 6l-1.035.259a3.375 3.375 0 0 0-2.456 2.456ZM16.894 20.567 16.5 21.75l-.394-1.183a2.25 2.25 0 0 0-1.423-1.423L13.5 18.75l1.183-.394a2.25 2.25 0 0 0 1.423-1.423l.394-1.183.394 1.183a2.25 2.25 0 0 0 1.423 1.423l1.183.394-1.183.394a2.25 2.25 0 0 0-1.423 1.423Z",
    "lock": "M16.5 10.5V6.75a4.5 4.5 0 1 0-9 0v3.75m-.75 11.25h10.5a2.25 2.25 0 0 0 2.25-2.25v-6.75a2.25 2.25 0 0 0-2.25-2.25H6.75a2.25 2.25 0 0 0-2.25 2.25v6.75a2.25 2.25 0 0 0 2.25 2.25Z",
    "check": "m4.5 12.75 6 6 9-13.5",
    "arrow": "M13.5 4.5 21 12m0 0-7.5 7.5M21 12H3",
    "scan": "m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z",
    "trash": "m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0",
}


def esc(value: Any) -> str:
    """Escape user-controlled text before embedding it in HTML."""

    return html.escape(str(value), quote=True)


def icon(name: str, size: int = 20) -> str:
    """Return an inline SVG icon using the current CSS text colour."""

    path = ICONS.get(name, ICONS["info"])
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
        f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>'
    )


def render_css() -> str:
    """Inject the custom theme once per Streamlit run."""

    return f"<style>{CSS}</style>"


def brand() -> str:
    return (
        '<div class="brand">'
        f'<div class="brand-mark">{icon("shield", 24)}</div>'
        '<div><div class="brand-name">PhishGuard AI</div>'
        '<div class="brand-sub">Threat Intelligence</div></div></div>'
    )


def sidebar_status(online: bool, detail: str) -> str:
    title = "Model online" if online else "Model unavailable"
    text = detail if detail else "Saved PyTorch checkpoint loaded and ready for inference."
    dot_tone = "online" if online else "offline"
    return (
        f'<div class="side-status"><span class="side-dot {dot_tone}"></span>'
        f'<div><strong>{esc(title)}</strong>{esc(text)}</div></div>'
    )


def status_pill(online: bool) -> str:
    tone = "status-online" if online else "status-offline"
    label = "Security engine active" if online else "Security engine offline"
    return f'<span class="status-pill {tone}"><span class="dot"></span>{esc(label)}</span>'


def hero(title: str, subtitle: str, online: bool) -> str:
    return (
        '<div class="hero">'
        '<div class="hero-kicker">' + icon("spark", 15) + ' AI EMAIL DEFENSE PLATFORM</div>'
        f'<h1 class="hero-title">{esc(title)}</h1>'
        f'<p class="hero-sub">{esc(subtitle)}</p>'
        f'<div style="margin-top:20px">{status_pill(online)}</div>'
        '</div>'
    )


def section_heading(eyebrow: str, title: str, subtitle: str | None = None) -> str:
    sub = f'<p class="section-subtitle">{esc(subtitle)}</p>' if subtitle else ""
    return (
        f'<div class="section-heading"><div class="eyebrow">{esc(eyebrow)}</div>'
        f'<h1 class="section-title">{esc(title)}</h1>{sub}</div>'
    )


def stat_card(label: str, value: Any, hint: str, icon_name: str, accent: str = "") -> str:
    return (
        f'<div class="stat-card {esc(accent)}">'
        f'<div class="stat-top"><span class="stat-icon">{icon(icon_name, 19)}</span>'
        f'<span class="stat-label">{esc(label)}</span></div>'
        f'<div class="stat-value">{esc(value)}</div>'
        f'<div class="stat-hint">{esc(hint)}</div></div>'
    )


def stat_grid(cards: Iterable[str]) -> str:
    return '<div class="stat-grid">' + "".join(cards) + "</div>"


def glass(content: str, extra_class: str = "") -> str:
    return f'<div class="glass-card {esc(extra_class)}">{content}</div>'


def card_grid(cards: Iterable[str]) -> str:
    return '<div class="card-grid">' + "".join(cards) + "</div>"


def info_card(title: str, body: str, icon_name: str = "info") -> str:
    return (
        '<div class="glass-card">'
        f'<div class="stat-top"><span class="stat-icon">{icon(icon_name, 19)}</span>'
        f'<div class="info-title" style="margin:0">{esc(title)}</div></div>'
        f'<p class="info-body" style="margin-top:11px">{esc(body)}</p></div>'
    )


def badge(prediction: str) -> str:
    if "phishing" in str(prediction).lower():
        tone = "badge-danger"
    elif "safe" in str(prediction).lower():
        tone = "badge-safe"
    else:
        tone = "badge-neutral"
    return f'<span class="badge {tone}"><span class="badge-dot"></span>{esc(prediction)}</span>'


def empty_state(title: str, message: str, icon_name: str = "info") -> str:
    return (
        f'<div class="empty-state"><div class="empty-icon">{icon(icon_name, 28)}</div>'
        f'<h3>{esc(title)}</h3><p>{esc(message)}</p></div>'
    )


def probability_bars(result: dict[str, Any]) -> str:
    rows: list[str] = []
    for label_name, value in result.get("probabilities", {}).items():
        bar_class = "bar-phishing" if "phishing" in label_name.lower() else "bar-safe"
        width = max(0.0, min(100.0, float(value)))
        rows.append(
            '<div>'
            f'<div class="prob-meta"><span>{esc(label_name)}</span>'
            f'<span>{width:.2f}%</span></div>'
            f'<div class="prob-track"><div class="prob-fill {bar_class}" '
            f'style="width:{width:.2f}%"></div></div></div>'
        )
    return '<div class="prob-block">' + "".join(rows) + "</div>"


def result_card(result: dict[str, Any]) -> str:
    phishing = bool(result["is_phishing"])
    tone = "danger" if phishing else "safe"
    title = "Phishing Detected" if phishing else "Safe Email"
    icon_name = "alert" if phishing else "shield"
    if phishing:
        message = (
            "The model classified this message as a phishing attempt. Do not click "
            "links, download attachments, or provide credentials or payment details. "
            "Verify the sender through a trusted channel before taking any action."
        )
    else:
        message = (
            "The model classified this message as safe. No common phishing indicators "
            "were detected in the analysed text, but always stay alert to unexpected "
            "requests for sensitive information."
        )

    return (
        f'<div class="result-card {tone}">'
        '<div class="result-head">'
        f'<div class="result-icon">{icon(icon_name, 28)}</div>'
        '<div><p class="result-title">' + esc(title) + '</p>'
        '<div class="result-tag">Model classification · saved PyTorch checkpoint</div></div>'
        '<div class="result-confidence">'
        f'<div class="num">{float(result["confidence"]):.2f}%</div>'
        '<div class="cap">Prediction confidence</div></div></div>'
        f'<p class="result-message">{esc(message)}</p>'
        + probability_bars(result)
        + '<div class="disclaimer">Confidence is the softmax score of the neural network '
        'for this prediction. It is not a guaranteed probability that the email is '
        'safe or malicious.</div>'
        '</div>'
    )


def pipeline(steps: Iterable[tuple[str, str, str]]) -> str:
    cells: list[str] = []
    for index, (title, description, icon_name) in enumerate(steps, start=1):
        cells.append(
            '<div class="pipeline-step">'
            f'<div class="step-no">STEP {index:02d}</div>'
            f'<div class="step-title">{icon(icon_name, 15)} {esc(title)}</div>'
            f'<div class="step-desc">{esc(description)}</div></div>'
        )
    return '<div class="pipeline">' + "".join(cells) + "</div>"


def kv_items(items: Iterable[tuple[str, Any]]) -> str:
    cells = [
        f'<div class="kv-item"><div class="kv-key">{esc(key)}</div>'
        f'<div class="kv-value">{esc(value)}</div></div>'
        for key, value in items
    ]
    return '<div class="kv-list">' + "".join(cells) + "</div>"


def metric_cards(items: Iterable[tuple[str, str]]) -> str:
    cells = [
        f'<div class="metric-card"><div class="value">{esc(value)}</div>'
        f'<div class="label">{esc(label)}</div></div>'
        for label, value in items
    ]
    return '<div class="metric-grid">' + "".join(cells) + "</div>"


def footer() -> str:
    return (
        '<div class="footer">'
        '<div><strong>PhishGuard AI</strong> <span class="muted">·</span> '
        'Intelligent phishing email detection</div>'
        '<div>Research prototype <span class="muted">·</span> PyTorch + Streamlit '
        '<span class="muted">·</span> Not a substitute for an enterprise security gateway</div>'
        '</div>'
    )
