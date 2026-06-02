import streamlit as st
import pandas as pd
from groq import Groq
import io

from utils.resume_parser import extract_text
from modules.resume_analyzer import analyze_resume
from utils.skill_extractor import extract_skills

# ── API CONFIG ────────────────────────────────────────────────
AI_CLIENT = Groq(api_key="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")

# ── HELPER: safe extract (always resets stream) ───────────────
def safe_extract(uploaded_file):
    """Reads resume text safely — resets file pointer before every read."""
    if uploaded_file is None:
        return ""
    uploaded_file.seek(0)
    return extract_text(io.BytesIO(uploaded_file.read()))

# ── PAGE CONFIG ───────────────────────────────────────────────
st.set_page_config(
    page_title="PathfinderAI — Career Platform",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── GLOBAL CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700;900&family=Outfit:wght@300;400;500;600&display=swap');

/* ══ TOKENS ══════════════════════════════════════════════════ */
:root {
    --void:       #06080f;
    --deep:       #0a0d18;
    --surface:    #0f1220;
    --card:       #131724;
    --glass:      rgba(255,255,255,0.035);
    --glass-border: rgba(255,255,255,0.08);

    --gold:       #f5c842;
    --gold-soft:  #e8b84b;
    --gold-dim:   rgba(245,200,66,0.10);
    --gold-glow:  rgba(245,200,66,0.20);

    --rose:       #ff7eb3;
    --rose-dim:   rgba(255,126,179,0.10);

    --teal:       #4dd9c0;
    --teal-dim:   rgba(77,217,192,0.10);

    --text-1:     #f5f0e8;
    --text-2:     #9a94a8;
    --text-3:     #4a4560;

    --success:    #52e0a0;
    --danger:     #ff6b8a;
    --warn:       #ffb347;

    --font-serif: 'Playfair Display', Georgia, serif;
    --font-sans:  'Outfit', sans-serif;

    --r:   18px;
    --r-sm: 12px;
    --r-xs: 8px;

    --shadow-gold: 0 0 60px rgba(245,200,66,0.08), 0 0 120px rgba(245,200,66,0.04);
    --shadow-rose: 0 0 60px rgba(255,126,179,0.08);
    --shadow-card: 0 4px 32px rgba(0,0,0,0.4), 0 1px 0 rgba(255,255,255,0.06);
}

/* ══ BASE ════════════════════════════════════════════════════ */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, .stApp {
    background: var(--void) !important;
    color: var(--text-1) !important;
    font-family: var(--font-sans) !important;
}

/* ══ AURORA BACKGROUND ═══════════════════════════════════════ */
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 80% 50% at 15% 20%, rgba(245,200,66,0.06) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 85% 10%, rgba(255,126,179,0.05) 0%, transparent 55%),
        radial-gradient(ellipse 70% 60% at 50% 90%, rgba(77,217,192,0.04) 0%, transparent 60%),
        radial-gradient(ellipse 100% 80% at 50% 50%, rgba(10,13,24,0.98) 0%, var(--void) 100%);
    pointer-events: none;
    z-index: 0;
    animation: aurora-drift 20s ease-in-out infinite alternate;
}

@keyframes aurora-drift {
    0%   { opacity: 1; }
    50%  { opacity: 0.7; }
    100% { opacity: 1; }
}

.stApp::after {
    content: '';
    position: fixed;
    inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='300' height='300'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.75' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23g)' opacity='0.025'/%3E%3C/svg%3E");
    pointer-events: none;
    z-index: 0;
}

/* ══ SIDEBAR ════════════════════════════════════════════════ */
section[data-testid="stSidebar"] {
    background: linear-gradient(160deg, rgba(15,18,32,0.98) 0%, rgba(6,8,15,0.99) 100%) !important;
    border-right: 1px solid var(--glass-border) !important;
}

section[data-testid="stSidebar"]::before {
    content: '✦ PATHFINDER';
    display: block;
    font-family: var(--font-serif);
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 0.25em;
    color: var(--gold);
    padding: 2rem 1.5rem 1.2rem;
    border-bottom: 1px solid var(--glass-border);
    margin-bottom: 1.8rem;
    text-shadow: 0 0 30px var(--gold-glow);
}

/* ══ TYPOGRAPHY ══════════════════════════════════════════════ */
h1, h2, h3, h4 {
    font-family: var(--font-serif) !important;
    color: var(--text-1) !important;
}

/* ══ HERO ════════════════════════════════════════════════════ */
.hero {
    text-align: center;
    padding: 4rem 2rem 3rem;
    position: relative;
    z-index: 1;
}

.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: var(--font-sans);
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: var(--gold);
    background: var(--gold-dim);
    border: 1px solid rgba(245,200,66,0.25);
    border-radius: 100px;
    padding: 6px 18px;
    margin-bottom: 1.5rem;
    animation: badge-glow 4s ease-in-out infinite;
}

@keyframes badge-glow {
    0%,100% { box-shadow: 0 0 0 0 rgba(245,200,66,0.15); }
    50%      { box-shadow: 0 0 0 8px rgba(245,200,66,0); }
}

.hero-title {
    font-family: var(--font-serif);
    font-size: clamp(2.8rem, 6vw, 5rem);
    font-weight: 900;
    line-height: 1.0;
    letter-spacing: -0.02em;
    color: var(--text-1);
    margin-bottom: 0.3rem;
}

.hero-title em {
    font-style: italic;
    background: linear-gradient(120deg, var(--gold) 0%, var(--rose) 50%, var(--teal) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.hero-sub {
    font-family: var(--font-sans);
    font-weight: 300;
    font-size: 1.1rem;
    color: var(--text-2);
    max-width: 500px;
    margin: 1.2rem auto 0;
    line-height: 1.7;
    letter-spacing: 0.01em;
}

.hero-pills {
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 2.2rem;
}

.hero-pill {
    font-family: var(--font-sans);
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--text-2);
    background: var(--glass);
    border: 1px solid var(--glass-border);
    border-radius: 100px;
    padding: 8px 18px;
    letter-spacing: 0.03em;
}

.hero-pill b { color: var(--gold); font-weight: 600; }

.section-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--glass-border) 30%, var(--glass-border) 70%, transparent);
    margin: 0.5rem 0 2rem;
}

/* ══ TABS ════════════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--r) !important;
    padding: 5px !important;
    gap: 3px !important;
}

.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border-radius: var(--r-sm) !important;
    color: var(--text-3) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.83rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.05em !important;
    padding: 10px 26px !important;
    border: none !important;
    transition: all 0.3s ease !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: var(--text-2) !important;
    background: var(--glass) !important;
}

.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, var(--gold-dim), rgba(255,126,179,0.07)) !important;
    color: var(--gold) !important;
    border: 1px solid rgba(245,200,66,0.2) !important;
}

.stTabs [data-baseweb="tab-panel"] { padding-top: 2rem !important; }

/* ══ INPUTS ══════════════════════════════════════════════════ */
.stTextInput > div > div,
.stSelectbox [data-baseweb="select"] > div {
    background: var(--card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--r-sm) !important;
    color: var(--text-1) !important;
    font-family: var(--font-sans) !important;
    transition: all 0.25s !important;
}

.stTextInput > div > div:focus-within {
    border-color: rgba(245,200,66,0.4) !important;
    box-shadow: 0 0 0 3px rgba(245,200,66,0.08) !important;
}

.stTextInput input { color: var(--text-1) !important; background: transparent !important; }

.stSelectbox > div > div {
    background: var(--card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--r-sm) !important;
}

/* ══ FILE UPLOADER ═══════════════════════════════════════════ */
.stFileUploader > div {
    background: var(--card) !important;
    border: 2px dashed rgba(245,200,66,0.2) !important;
    border-radius: var(--r) !important;
    transition: all 0.3s !important;
}
.stFileUploader > div:hover {
    border-color: rgba(245,200,66,0.5) !important;
    background: var(--gold-dim) !important;
}
.stFileUploader label { color: var(--text-2) !important; font-family: var(--font-sans) !important; }

/* ══ METRICS ════════════════════════════════════════════════ */
[data-testid="stMetric"] {
    background: var(--card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--r) !important;
    padding: 1.4rem 1.6rem !important;
    position: relative !important;
    overflow: hidden !important;
    box-shadow: var(--shadow-card) !important;
}

[data-testid="stMetric"]::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, var(--gold), var(--rose), transparent);
    opacity: 0.6;
}

[data-testid="stMetric"]::after {
    content: '';
    position: absolute;
    bottom: -30px; right: -30px;
    width: 100px; height: 100px;
    background: radial-gradient(circle, var(--gold-glow) 0%, transparent 70%);
    pointer-events: none;
}

[data-testid="stMetricLabel"] {
    color: var(--text-3) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.7rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
}

[data-testid="stMetricValue"] {
    font-family: var(--font-serif) !important;
    font-size: 2.4rem !important;
    font-weight: 700 !important;
    color: var(--gold) !important;
    text-shadow: 0 0 30px var(--gold-glow) !important;
}

/* ══ PROGRESS ═══════════════════════════════════════════════ */
.stProgress > div {
    background: var(--surface) !important;
    border-radius: 100px !important;
    height: 6px !important;
    border: 1px solid var(--glass-border) !important;
    overflow: hidden !important;
}

.stProgress > div > div {
    background: linear-gradient(90deg, var(--gold), var(--rose), var(--teal)) !important;
    border-radius: 100px !important;
    box-shadow: 0 0 16px rgba(245,200,66,0.4) !important;
    transition: width 1s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
}

/* ══ SUBHEADERS ══════════════════════════════════════════════ */
.stSubheader, [data-testid="stHeadingWithActionElements"] h3 {
    font-family: var(--font-serif) !important;
    font-size: 1.05rem !important;
    color: var(--text-1) !important;
    letter-spacing: 0.02em !important;
    padding-bottom: 8px !important;
    border-bottom: 1px solid var(--glass-border) !important;
    margin-bottom: 1rem !important;
}

/* ══ TEXT AREA ══════════════════════════════════════════════ */
.stTextArea textarea {
    background: var(--card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--r) !important;
    color: var(--text-1) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.9rem !important;
    line-height: 1.7 !important;
    transition: border-color 0.25s !important;
}
.stTextArea textarea:focus {
    border-color: rgba(245,200,66,0.3) !important;
    box-shadow: 0 0 0 3px rgba(245,200,66,0.06) !important;
}

/* ══ SKILL TAGS ══════════════════════════════════════════════ */
.skill-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 0.8rem 0 1.6rem;
}

.skill-tag {
    font-family: var(--font-sans);
    font-size: 0.76rem;
    font-weight: 500;
    letter-spacing: 0.04em;
    background: var(--gold-dim);
    border: 1px solid rgba(245,200,66,0.22);
    color: var(--gold-soft);
    border-radius: 100px;
    padding: 5px 14px;
    transition: all 0.2s ease;
    cursor: default;
}

.skill-tag:hover {
    background: rgba(245,200,66,0.18);
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(245,200,66,0.15);
}

.skill-tag-miss {
    background: rgba(255,107,138,0.08);
    border: 1px solid rgba(255,107,138,0.2);
    color: var(--danger);
}

.skill-tag-miss:hover {
    background: rgba(255,107,138,0.15);
    box-shadow: 0 4px 12px rgba(255,107,138,0.15);
}

/* ══ JOB CARDS ══════════════════════════════════════════════ */
.job-card {
    background: var(--card);
    border: 1px solid var(--glass-border);
    border-radius: var(--r);
    padding: 1.5rem 1.8rem;
    margin: 0.8rem 0;
    position: relative;
    overflow: hidden;
    transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
    box-shadow: var(--shadow-card);
}

.job-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent 0%, var(--gold) 40%, var(--rose) 60%, transparent 100%);
    opacity: 0;
    transition: opacity 0.3s;
}

.job-card:hover {
    border-color: rgba(245,200,66,0.2);
    transform: translateY(-3px);
    box-shadow: var(--shadow-card), 0 12px 40px rgba(245,200,66,0.06);
}

.job-card:hover::before { opacity: 0.6; }

.job-card::after {
    content: '';
    position: absolute;
    top: -40px; right: -40px;
    width: 120px; height: 120px;
    background: radial-gradient(circle, rgba(245,200,66,0.04) 0%, transparent 70%);
    pointer-events: none;
}

.job-num {
    font-family: var(--font-sans);
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    color: var(--text-3);
    text-transform: uppercase;
    margin-bottom: 8px;
}

.job-role {
    font-family: var(--font-serif);
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text-1);
    margin-bottom: 3px;
    line-height: 1.3;
}

.job-co {
    font-size: 0.85rem;
    font-weight: 500;
    color: var(--gold-soft);
    margin-bottom: 12px;
    letter-spacing: 0.02em;
}

.job-meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin-bottom: 14px;
}

.job-meta-item {
    font-size: 0.78rem;
    color: var(--text-2);
    display: flex;
    align-items: center;
    gap: 5px;
}

.apply-link {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-family: var(--font-sans);
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--void) !important;
    background: linear-gradient(135deg, var(--gold), var(--gold-soft));
    border-radius: var(--r-xs);
    padding: 8px 20px;
    text-decoration: none !important;
    transition: all 0.25s ease;
    box-shadow: 0 4px 16px rgba(245,200,66,0.25);
}

.apply-link:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(245,200,66,0.35);
    filter: brightness(1.05);
}

/* ══ EMPTY STATE ════════════════════════════════════════════ */
.empty-state {
    background: var(--card);
    border: 1px solid var(--glass-border);
    border-radius: var(--r);
    padding: 3.5rem 2rem;
    text-align: center;
    box-shadow: var(--shadow-card);
}

.empty-icon {
    font-size: 3rem;
    margin-bottom: 1.2rem;
    display: block;
    filter: drop-shadow(0 0 20px rgba(245,200,66,0.3));
}

.empty-title {
    font-family: var(--font-serif);
    font-size: 1.3rem;
    font-weight: 700;
    color: var(--text-1);
    margin-bottom: 0.6rem;
}

.empty-sub {
    font-size: 0.88rem;
    color: var(--text-2);
    line-height: 1.65;
    max-width: 360px;
    margin: 0 auto;
}

/* ══ CHAT ════════════════════════════════════════════════════ */
.chat-header {
    display: flex;
    align-items: center;
    gap: 16px;
    padding-bottom: 1.2rem;
    border-bottom: 1px solid var(--glass-border);
    margin-bottom: 1.5rem;
}

.chat-orb {
    width: 52px; height: 52px;
    background: linear-gradient(135deg, var(--gold) 0%, var(--rose) 100%);
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.5rem;
    box-shadow: 0 0 30px rgba(245,200,66,0.25), 0 0 60px rgba(255,126,179,0.1);
    flex-shrink: 0;
    animation: orb-pulse 3s ease-in-out infinite;
    color: var(--void);
    font-family: var(--font-serif);
    font-weight: 900;
}

@keyframes orb-pulse {
    0%,100% { box-shadow: 0 0 30px rgba(245,200,66,0.25); }
    50%      { box-shadow: 0 0 50px rgba(245,200,66,0.40), 0 0 80px rgba(255,126,179,0.15); }
}

.chat-info-name {
    font-family: var(--font-serif);
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-1);
    margin-bottom: 3px;
}

.chat-status {
    font-size: 0.73rem;
    font-weight: 500;
    letter-spacing: 0.05em;
    color: var(--success);
    display: flex;
    align-items: center;
    gap: 6px;
}

.chat-status::before {
    content: '';
    width: 6px; height: 6px;
    background: var(--success);
    border-radius: 50%;
    animation: pulse-dot 1.8s ease-in-out infinite;
}

@keyframes pulse-dot {
    0%,100% { opacity: 1; transform: scale(1); }
    50%      { opacity: 0.4; transform: scale(0.8); }
}

.chat-scroll {
    display: flex;
    flex-direction: column;
    gap: 14px;
    max-height: 500px;
    overflow-y: auto;
    padding: 4px 2px;
    scroll-behavior: smooth;
}

.chat-scroll::-webkit-scrollbar { width: 3px; }
.chat-scroll::-webkit-scrollbar-track { background: transparent; }
.chat-scroll::-webkit-scrollbar-thumb { background: var(--glass-border); border-radius: 10px; }

.bubble {
    max-width: 78%;
    padding: 1rem 1.3rem;
    border-radius: var(--r);
    font-family: var(--font-sans);
    font-size: 0.88rem;
    line-height: 1.65;
    animation: bubble-pop 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes bubble-pop {
    from { opacity: 0; transform: scale(0.94) translateY(8px); }
    to   { opacity: 1; transform: scale(1) translateY(0); }
}

.bubble-user {
    align-self: flex-end;
    background: linear-gradient(135deg, rgba(245,200,66,0.16), rgba(245,200,66,0.08));
    border: 1px solid rgba(245,200,66,0.22);
    color: var(--text-1);
    border-bottom-right-radius: 4px;
}

.bubble-ai {
    align-self: flex-start;
    background: var(--card);
    border: 1px solid var(--glass-border);
    color: var(--text-2);
    border-bottom-left-radius: 4px;
}

.bubble-label {
    font-family: var(--font-sans);
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 6px;
}

.bubble-user .bubble-label { color: var(--gold); }
.bubble-ai  .bubble-label  { color: var(--rose); }

/* ══ SIDEBAR LABELS ══════════════════════════════════════════ */
.sb-label {
    font-family: var(--font-sans);
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: var(--text-3);
    margin: 2rem 0 0.6rem;
    padding-bottom: 7px;
    border-bottom: 1px solid var(--glass-border);
}

/* ══ MISC ════════════════════════════════════════════════════ */
hr { border: none !important; border-top: 1px solid var(--glass-border) !important; margin: 1.5rem 0 !important; }

label {
    color: var(--text-2) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
}

.stMarkdown p  { color: var(--text-2); line-height: 1.7; font-family: var(--font-sans); }
.stMarkdown a  { color: var(--gold); }
.stWarning     { background: rgba(255,179,71,0.07) !important; border: 1px solid rgba(255,179,71,0.2) !important; border-radius: var(--r-sm) !important; }

::-webkit-scrollbar       { width: 5px; }
::-webkit-scrollbar-track { background: var(--void); }
::-webkit-scrollbar-thumb { background: var(--glass-border); border-radius: 10px; }

/* ══ FOOTER ══════════════════════════════════════════════════ */
.footer {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    color: var(--text-3);
    font-family: var(--font-sans);
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    border-top: 1px solid var(--glass-border);
    margin-top: 4rem;
}

.footer em { color: var(--gold); font-style: normal; }
</style>
""", unsafe_allow_html=True)

# ══ HERO ══════════════════════════════════════════════════════
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">✦ AI-Powered Career Intelligence</div>
    <h1 class="hero-title">Your Career,<br><em>Reimagined.</em></h1>
    <p class="hero-sub">Precision resume analysis, real-time job matching, and an AI advisor that knows your goals.</p>
    <div class="hero-pills">
        <div class="hero-pill">📄 ATS Scoring <b>Live</b></div>
        <div class="hero-pill">🎯 Skill Gap <b>Analysis</b></div>
        <div class="hero-pill">🤖 AI Advisor <b>Always On</b></div>
        <div class="hero-pill">💼 Job Matches <b>Instant</b></div>
    </div>
</div>
<div class="section-divider"></div>
""", unsafe_allow_html=True)

# ══ LOAD DATA ═════════════════════════════════════════════════
df = pd.read_parquet("data/clean_jobs_dataset.parquet")

# ══ SIDEBAR ═══════════════════════════════════════════════════
with st.sidebar:
    st.markdown('<div class="sb-label">🔍 Job Search</div>', unsafe_allow_html=True)
    job_title = st.text_input("Job Title", placeholder="e.g. Data Scientist")
    job_type  = st.selectbox("Job Type", ["Any", "Full-time", "Internship", "Part-time", "Contract"])
    location  = st.text_input("Location", placeholder="e.g. New York, Remote")
    remote    = st.selectbox("Work Mode", ["Any", "Remote", "On-site"])

    st.markdown('<div class="sb-label">📎 Resume</div>', unsafe_allow_html=True)
    resume = st.file_uploader("Upload PDF Resume", type=["pdf"])
    if resume:
        st.success("✅ Resume uploaded successfully")

    st.markdown('<div class="sb-label">ℹ️ About</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="font-size:0.77rem; color: var(--text-3); line-height:1.75; font-family: var(--font-sans);">
    PathfinderAI cross-references your resume with thousands of live job listings to surface precise
    ATS scores, skill gaps, and tailored career guidance — all in seconds.
    </div>
    """, unsafe_allow_html=True)

# ══ TABS ══════════════════════════════════════════════════════
tab1, tab2, tab3 = st.tabs(["📄  Resume Analyzer", "🧠  JD Analyzer", "✦  AI Advisor"])

# ══════════════════════════════════════════════════════════════
# 📄 RESUME ANALYZER
# ══════════════════════════════════════════════════════════════
with tab1:
    if not resume or not job_title:
        st.markdown("""
        <div class="empty-state">
            <span class="empty-icon">✦</span>
            <div class="empty-title">Ready when you are</div>
            <div class="empty-sub">Upload your PDF resume and enter a job title in the sidebar — your full career report will appear here.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        text     = safe_extract(resume)   # ✅ stream reset handled inside
        filtered = df[df["job_title"].str.contains(job_title, case=False, na=False)]

        if job_type != "Any":
            filtered = filtered[filtered["formatted_work_type"].str.contains(job_type, case=False, na=False)]
        if location:
            filtered = filtered[filtered["location"].str.contains(location, case=False, na=False)]
        if remote == "Remote":
            filtered = filtered[filtered["remote_allowed"] == True]
        elif remote == "On-site":
            filtered = filtered[filtered["remote_allowed"] == False]

        if filtered.empty:
            st.warning("⚠️ No matching jobs found. Try broadening your search filters.")
            st.stop()

        all_text        = " ".join(filtered["description"].dropna())
        required_skills = extract_skills(all_text)
        score, user_skills, missing = analyze_resume(text, required_skills)

        c1, c2, c3 = st.columns(3)
        with c1: st.metric("ATS Score",      f"{score}%")
        with c2: st.metric("Skills Matched", len(user_skills))
        with c3: st.metric("Skill Gaps",     len(missing))

        st.progress(int(score))
        st.markdown("<br>", unsafe_allow_html=True)

        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Your Skills")
            tags = "".join([f'<span class="skill-tag">{s}</span>' for s in user_skills])
            st.markdown(f'<div class="skill-grid">{tags}</div>', unsafe_allow_html=True)

        with col_b:
            st.subheader("Skill Gaps to Fill")
            if missing:
                tags = "".join([f'<span class="skill-tag skill-tag-miss">{s}</span>' for s in missing])
                st.markdown(f'<div class="skill-grid">{tags}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<p style="color:var(--success); font-size:0.9rem;">✦ No skill gaps — you are a strong match!</p>', unsafe_allow_html=True)

        st.markdown("<hr>", unsafe_allow_html=True)
        st.subheader("Matching Opportunities")

        jobs = filtered[["company","job_title","location","final_salary","job_posting_url"]].dropna().head(5)
        for i, (_, row) in enumerate(jobs.iterrows(), 1):
            st.markdown(f"""
            <div class="job-card">
                <div class="job-num">Opportunity {i:02d}</div>
                <div class="job-role">{row['job_title']}</div>
                <div class="job-co">{row['company']}</div>
                <div class="job-meta-row">
                    <span class="job-meta-item">📍 {row['location']}</span>
                    <span class="job-meta-item">💰 {row['final_salary']}</span>
                </div>
                <a class="apply-link" href="{row['job_posting_url']}" target="_blank">Apply Now ↗</a>
            </div>
            """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# 🧠 JD ANALYZER
# ══════════════════════════════════════════════════════════════
with tab2:
    col_jd, col_up = st.columns([3, 2])
    with col_jd:
        job_desc = st.text_area("Paste Job Description", height=280,
                                placeholder="Paste the full job description here...")
    with col_up:
        st.markdown("<br>", unsafe_allow_html=True)
        resume_jd = st.file_uploader("Upload Resume", key="jd", type=["pdf"])
        if resume_jd:
            st.success("✅ Resume ready")

    if job_desc and resume_jd:
        resume_text_jd = safe_extract(resume_jd)   # ✅ stream reset handled inside
        jd_skills      = extract_skills(job_desc)
        user_skills_jd = extract_skills(resume_text_jd)

        matched    = set(user_skills_jd) & set(jd_skills)
        score_jd   = (len(matched) / len(jd_skills)) * 100 if jd_skills else 0
        missing_jd = list(set(jd_skills) - set(user_skills_jd))

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        with c1: st.metric("JD Match Score",  f"{round(score_jd, 1)}%")
        with c2: st.metric("Matching Skills", len(matched))
        with c3: st.metric("Missing Skills",  len(missing_jd))

        st.progress(int(score_jd))
        st.markdown("<br>", unsafe_allow_html=True)

        col_m, col_g = st.columns(2)
        with col_m:
            st.subheader("Matched Skills")
            tags = "".join([f'<span class="skill-tag">{s}</span>' for s in matched])
            st.markdown(f'<div class="skill-grid">{tags or "<span style=\'color:var(--text-3)\'>None detected</span>"}</div>', unsafe_allow_html=True)
        with col_g:
            st.subheader("Skill Gaps")
            if missing_jd:
                tags = "".join([f'<span class="skill-tag skill-tag-miss">{s}</span>' for s in missing_jd])
                st.markdown(f'<div class="skill-grid">{tags}</div>', unsafe_allow_html=True)
            else:
                st.markdown('<p style="color:var(--success); font-size:0.9rem;">✦ Perfect JD match!</p>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ✦ AI ADVISOR
# ══════════════════════════════════════════════════════════════
with tab3:
    st.markdown("""
    <div class="chat-header">
        <div class="chat-orb">✦</div>
        <div>
            <div class="chat-info-name">PathfinderAI Advisor</div>
            <div class="chat-status">Online · Resume-Aware · Personalised</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if "chat" not in st.session_state:
        st.session_state.chat = []

    if st.session_state.chat:
        html = '<div class="chat-scroll">'
        for role, msg in st.session_state.chat:
            if role == "You":
                html += f'<div style="display:flex;justify-content:flex-end"><div class="bubble bubble-user"><div class="bubble-label">You</div>{msg}</div></div>'
            else:
                html += f'<div class="bubble bubble-ai"><div class="bubble-label">✦ Advisor</div>{msg}</div>'
        html += '</div>'
        st.markdown(html, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding:2.5rem 1rem; color:var(--text-3); font-family:var(--font-sans);">
            <div style="font-size:2.5rem; margin-bottom:0.8rem; filter:drop-shadow(0 0 20px rgba(245,200,66,0.3));">✦</div>
            <div style="font-family:var(--font-serif); font-size:1.1rem; color:var(--text-2); margin-bottom:0.4rem;">Your AI career advisor is ready</div>
            <div style="font-size:0.83rem;">Ask about your resume, interview prep, salary negotiation, or career pivots.</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    user_input = st.text_input("", placeholder="✦  Ask anything about your career...", label_visibility="collapsed")

    if user_input:
        try:
            resume_ctx = safe_extract(resume)[:2000] if resume else ""  # ✅ stream reset handled inside

            prompt = f"""You are PathfinderAI, an expert career advisor. Be warm, specific, and actionable.

User's target role: {job_title or 'Not specified'}
Resume summary: {resume_ctx or 'Not provided'}
Question: {user_input}

Respond with:
1. Direct, personalised answer
2. Specific resume improvement tip (if relevant)
3. One concrete next step they can take today
Keep it concise and encouraging."""

            chat_completion = AI_CLIENT.chat.completions.create(messages=[{"role":"user","content":prompt}], model="llama-3.3-70b-versatile")
            response_text = chat_completion.choices[0].message.content
            st.session_state.chat.append(("You", user_input))
            st.session_state.chat.append(("AI", response_text))
            st.rerun()

        except Exception as e:
            st.error(f"⚠️ AI error: {str(e)}")

# ══ FOOTER ════════════════════════════════════════════════════
st.markdown("""
<div class="footer">
    ✦ <em>PathfinderAI</em> — Career Intelligence Platform &nbsp;·&nbsp; Built to help you land what you deserve
</div>
""", unsafe_allow_html=True)