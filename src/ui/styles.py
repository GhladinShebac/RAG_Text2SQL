"""
Premium dark-theme styles for the AI Data Assistant.

Call ``inject_custom_css()`` once at the top of app.py to apply the entire
design system: glassmorphism, gradients, micro-animations, custom Streamlit
overrides, and a polished dark-mode palette.
"""

import streamlit as st


def inject_custom_css() -> None:
    """Inject the full custom CSS into the Streamlit page."""
    st.markdown(_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# CSS block
# ---------------------------------------------------------------------------

_CSS = """
<style>
/* ===================================================================
   0. GOOGLE FONTS
   =================================================================== */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap');

/* ===================================================================
   1. ROOT VARIABLES
   =================================================================== */
:root {
    --bg-primary:        #0e1117;
    --bg-secondary:      #161b22;
    --bg-card:           rgba(255, 255, 255, 0.04);
    --bg-card-hover:     rgba(255, 255, 255, 0.07);
    --glass-bg:          rgba(255, 255, 255, 0.05);
    --glass-border:      rgba(255, 255, 255, 0.08);
    --glass-shadow:      0 8px 32px rgba(0, 0, 0, 0.37);

    --text-primary:      #e6edf3;
    --text-secondary:    #8b949e;
    --text-muted:        #6e7681;

    --accent-gradient:   linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    --accent-blue:       #667eea;
    --accent-purple:     #764ba2;
    --accent-teal:       #2dd4bf;
    --accent-amber:      #f59e0b;
    --accent-rose:       #f43f5e;
    --accent-emerald:    #10b981;

    --border-radius:     12px;
    --border-radius-sm:  8px;
    --border-radius-lg:  16px;

    --transition-fast:   0.15s ease;
    --transition-med:    0.25s cubic-bezier(0.4, 0, 0.2, 1);
    --transition-slow:   0.4s cubic-bezier(0.4, 0, 0.2, 1);

    --font-body:         'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono:         'JetBrains Mono', 'Fira Code', monospace;
}

/* ===================================================================
   2. GLOBAL RESETS
   =================================================================== */
html {
    scroll-behavior: smooth;
}

body, .stApp {
    font-family: var(--font-body) !important;
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}

/* Custom scrollbar */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: transparent;
}
::-webkit-scrollbar-thumb {
    background: rgba(255, 255, 255, 0.12);
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: rgba(255, 255, 255, 0.2);
}

/* ===================================================================
   3. STREAMLIT OVERRIDES — HEADER / FOOTER / MENU
   =================================================================== */
header[data-testid="stHeader"] {
    background: transparent !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--glass-border);
}

#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }

div[data-testid="stDecoration"] {
    background-image: var(--accent-gradient) !important;
}

/* ===================================================================
   4. SIDEBAR — GLASSMORPHISM
   =================================================================== */
section[data-testid="stSidebar"] {
    background: var(--glass-bg) !important;
    backdrop-filter: blur(16px) saturate(1.6);
    -webkit-backdrop-filter: blur(16px) saturate(1.6);
    border-right: 1px solid var(--glass-border) !important;
}

section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--text-primary) !important;
    font-weight: 600;
    letter-spacing: -0.02em;
}

section[data-testid="stSidebar"] .stTextInput > div > div > input,
section[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255, 255, 255, 0.06) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--border-radius-sm) !important;
    color: var(--text-primary) !important;
    transition: border-color var(--transition-fast);
}

section[data-testid="stSidebar"] .stTextInput > div > div > input:focus {
    border-color: var(--accent-blue) !important;
    box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2) !important;
}

/* ===================================================================
   5. APP TITLE — ANIMATED GRADIENT
   =================================================================== */
.app-title {
    background: linear-gradient(135deg, #667eea, #764ba2, #2dd4bf, #667eea);
    background-size: 300% 300%;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    animation: gradient-shift 6s ease infinite;
    font-size: 2.4rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em;
    margin-bottom: 0 !important;
    padding-bottom: 0 !important;
}

.app-subtitle {
    color: var(--text-secondary) !important;
    font-size: 1.05rem;
    font-weight: 400;
    margin-top: 0 !important;
    margin-bottom: 2rem !important;
}

@keyframes gradient-shift {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* ===================================================================
   6. CHAT MESSAGES
   =================================================================== */
div[data-testid="stChatMessage"] {
    animation: fadeInUp 0.35s var(--transition-med);
    border-radius: var(--border-radius) !important;
    margin-bottom: 1rem;
    padding: 1rem 1.2rem !important;
}

/* User messages */
div[data-testid="stChatMessage"]:has(img[alt="user"]),
div[data-testid="stChatMessage"][data-testid*="user"] {
    background: linear-gradient(135deg,
        rgba(102, 126, 234, 0.12) 0%,
        rgba(118, 75, 162, 0.12) 100%) !important;
    border: 1px solid rgba(102, 126, 234, 0.18) !important;
}

/* Assistant messages */
div[data-testid="stChatMessage"]:has(img[alt="assistant"]),
div[data-testid="stChatMessage"][data-testid*="assistant"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--glass-border) !important;
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(12px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* ===================================================================
   7. KPI / METRIC CARDS
   =================================================================== */
.kpi-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--border-radius);
    padding: 1.2rem 1.4rem;
    transition: transform var(--transition-med), box-shadow var(--transition-med);
    position: relative;
    overflow: hidden;
}

.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent-gradient);
    border-radius: var(--border-radius) var(--border-radius) 0 0;
}

.kpi-card:hover {
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 8px 30px rgba(102, 126, 234, 0.12);
    border-color: rgba(102, 126, 234, 0.25);
}

.kpi-card .kpi-label {
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.3rem;
}

.kpi-card .kpi-value {
    font-size: 1.65rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.02em;
}

/* Color variants */
.kpi-card.kpi-blue::before   { background: linear-gradient(90deg, #667eea, #5a67d8); }
.kpi-card.kpi-purple::before { background: linear-gradient(90deg, #764ba2, #9f7aea); }
.kpi-card.kpi-teal::before   { background: linear-gradient(90deg, #2dd4bf, #14b8a6); }
.kpi-card.kpi-amber::before  { background: linear-gradient(90deg, #f59e0b, #d97706); }
.kpi-card.kpi-rose::before   { background: linear-gradient(90deg, #f43f5e, #e11d48); }

/* ===================================================================
   8. BUTTONS
   =================================================================== */
.stButton > button {
    background: var(--accent-gradient) !important;
    color: #fff !important;
    border: none !important;
    border-radius: var(--border-radius-sm) !important;
    font-weight: 600 !important;
    font-family: var(--font-body) !important;
    padding: 0.55rem 1.6rem !important;
    transition: all var(--transition-med) !important;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.25);
}

.stButton > button:hover {
    box-shadow: 0 6px 20px rgba(102, 126, 234, 0.35) !important;
    transform: translateY(-1px);
    filter: brightness(1.08);
}

.stButton > button:active {
    transform: translateY(0);
    box-shadow: 0 2px 6px rgba(102, 126, 234, 0.2) !important;
}

/* Secondary / outline buttons */
.stButton > button[kind="secondary"],
.secondary-btn > button {
    background: transparent !important;
    border: 1px solid var(--glass-border) !important;
    color: var(--text-primary) !important;
    box-shadow: none !important;
}

.secondary-btn > button:hover {
    background: var(--bg-card-hover) !important;
    border-color: var(--accent-blue) !important;
}

/* ===================================================================
   9. CODE BLOCKS
   =================================================================== */
.stCodeBlock, pre, code {
    font-family: var(--font-mono) !important;
    font-size: 0.85rem !important;
}

pre {
    background: rgba(13, 17, 23, 0.9) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--border-radius-sm) !important;
    padding: 1rem !important;
}

/* ===================================================================
   10. EXPANDERS
   =================================================================== */
.streamlit-expanderHeader {
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    background: var(--bg-card) !important;
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--border-radius-sm) !important;
    transition: background var(--transition-fast);
}

.streamlit-expanderHeader:hover {
    background: var(--bg-card-hover) !important;
}

.streamlit-expanderContent {
    border: 1px solid var(--glass-border) !important;
    border-top: none !important;
    border-radius: 0 0 var(--border-radius-sm) var(--border-radius-sm) !important;
    background: var(--bg-card) !important;
}

/* ===================================================================
   11. DATA FRAMES / TABLES
   =================================================================== */
.stDataFrame {
    border: 1px solid var(--glass-border) !important;
    border-radius: var(--border-radius-sm) !important;
    overflow: hidden;
}

/* ===================================================================
   12. CHAT INPUT
   =================================================================== */
div[data-testid="stChatInput"] {
    border-color: var(--glass-border) !important;
}

div[data-testid="stChatInput"] textarea {
    font-family: var(--font-body) !important;
    color: var(--text-primary) !important;
}

/* ===================================================================
   13. STATUS INDICATORS
   =================================================================== */
.status-connected {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0.75rem;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 500;
    color: #10b981;
}

.status-disconnected {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    padding: 0.3rem 0.75rem;
    background: rgba(244, 63, 94, 0.1);
    border: 1px solid rgba(244, 63, 94, 0.25);
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 500;
    color: #f43f5e;
}

.status-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    display: inline-block;
}

.status-dot.green {
    background: #10b981;
    box-shadow: 0 0 6px rgba(16, 185, 129, 0.6);
    animation: pulse-green 2s ease-in-out infinite;
}

.status-dot.red {
    background: #f43f5e;
    box-shadow: 0 0 6px rgba(244, 63, 94, 0.6);
}

@keyframes pulse-green {
    0%, 100% { box-shadow: 0 0 4px rgba(16, 185, 129, 0.4); }
    50%      { box-shadow: 0 0 12px rgba(16, 185, 129, 0.7); }
}

/* ===================================================================
   14. FEATURE CARDS (Welcome page)
   =================================================================== */
.feature-card {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--border-radius);
    padding: 1.8rem 1.5rem;
    text-align: center;
    transition: transform var(--transition-med), box-shadow var(--transition-med);
    height: 100%;
}

.feature-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--glass-shadow);
    border-color: rgba(102, 126, 234, 0.2);
}

.feature-card .feature-icon {
    font-size: 2.4rem;
    margin-bottom: 0.6rem;
}

.feature-card .feature-title {
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.4rem;
}

.feature-card .feature-desc {
    font-size: 0.88rem;
    color: var(--text-secondary);
    line-height: 1.5;
}

/* ===================================================================
   15. SCHEMA BROWSER
   =================================================================== */
.schema-table-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.25rem;
    padding: 0.15rem 0.5rem;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
}

.badge-pk {
    background: rgba(102, 126, 234, 0.15);
    color: #667eea;
    border: 1px solid rgba(102, 126, 234, 0.3);
}

.badge-fk {
    background: rgba(245, 158, 11, 0.15);
    color: #f59e0b;
    border: 1px solid rgba(245, 158, 11, 0.3);
}

.badge-nullable {
    background: rgba(139, 148, 158, 0.12);
    color: #8b949e;
    border: 1px solid rgba(139, 148, 158, 0.2);
}

/* ===================================================================
   16. QUERY HISTORY
   =================================================================== */
.history-item {
    padding: 0.6rem 0.8rem;
    margin-bottom: 0.35rem;
    border-radius: var(--border-radius-sm);
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    cursor: pointer;
    transition: background var(--transition-fast), border-color var(--transition-fast);
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.4;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.history-item:hover {
    background: var(--bg-card-hover);
    border-color: var(--accent-blue);
    color: var(--text-primary);
}

/* ===================================================================
   17. FEEDBACK STARS
   =================================================================== */
.star-rating {
    display: inline-flex;
    gap: 0.25rem;
    font-size: 1.4rem;
    cursor: pointer;
}

.star-rating .star {
    transition: color var(--transition-fast), transform var(--transition-fast);
    color: var(--text-muted);
}

.star-rating .star.active {
    color: #f59e0b;
}

.star-rating .star:hover {
    transform: scale(1.15);
}

/* ===================================================================
   18. TOAST / SUCCESS MESSAGES
   =================================================================== */
.stSuccess, div[data-testid="stNotification"] {
    border-radius: var(--border-radius-sm) !important;
}

/* ===================================================================
   19. TABS
   =================================================================== */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
}

.stTabs [data-baseweb="tab"] {
    border-radius: var(--border-radius-sm) !important;
    padding: 0.5rem 1.2rem !important;
    font-weight: 500 !important;
    color: var(--text-secondary) !important;
    transition: all var(--transition-fast) !important;
}

.stTabs [data-baseweb="tab"]:hover {
    background: var(--bg-card-hover) !important;
    color: var(--text-primary) !important;
}

.stTabs [aria-selected="true"] {
    background: var(--bg-card) !important;
    color: var(--accent-blue) !important;
    border-bottom: 2px solid var(--accent-blue) !important;
}

/* ===================================================================
   20. DOWNLOAD BUTTON
   =================================================================== */
.stDownloadButton > button {
    background: transparent !important;
    border: 1px solid var(--glass-border) !important;
    color: var(--text-primary) !important;
    box-shadow: none !important;
    font-weight: 500 !important;
}

.stDownloadButton > button:hover {
    background: var(--bg-card-hover) !important;
    border-color: var(--accent-blue) !important;
    box-shadow: 0 2px 8px rgba(102, 126, 234, 0.15) !important;
}

/* ===================================================================
   21. SPINNER / LOADING
   =================================================================== */
.stSpinner > div {
    border-color: var(--accent-blue) transparent transparent transparent !important;
}

/* ===================================================================
   22. DIVIDERS
   =================================================================== */
hr, .stMarkdown hr {
    border-color: var(--glass-border) !important;
    opacity: 0.5;
}

/* ===================================================================
   23. RESPONSIVE BREAKPOINTS
   =================================================================== */
@media (max-width: 768px) {
    .app-title {
        font-size: 1.6rem !important;
    }
    .kpi-card .kpi-value {
        font-size: 1.3rem;
    }
    .feature-card {
        padding: 1.2rem 1rem;
    }
}

@media (max-width: 480px) {
    .app-title {
        font-size: 1.3rem !important;
    }
    div[data-testid="stChatMessage"] {
        padding: 0.7rem 0.9rem !important;
    }
}

/* ===================================================================
   24. MISC POLISH
   =================================================================== */
.stAlert {
    border-radius: var(--border-radius-sm) !important;
}

/* Subtle focus ring for accessibility */
*:focus-visible {
    outline: 2px solid var(--accent-blue);
    outline-offset: 2px;
}

/* Smooth image rendering */
img {
    image-rendering: -webkit-optimize-contrast;
}

/* Fix info/warning/error banners */
.stAlert > div {
    padding: 0.8rem 1rem !important;
}

/* User info badge in sidebar */
.user-badge {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    padding: 0.6rem 0.9rem;
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--border-radius-sm);
    font-size: 0.85rem;
    color: var(--text-secondary);
    margin-bottom: 0.5rem;
}

.user-badge .user-avatar {
    width: 28px; height: 28px;
    border-radius: 50%;
    background: var(--accent-gradient);
    display: flex; align-items: center; justify-content: center;
    font-size: 0.8rem;
    color: #fff;
    font-weight: 700;
}

/* SQL Details panel */
.sql-details-panel {
    background: var(--bg-card);
    border: 1px solid var(--glass-border);
    border-radius: var(--border-radius-sm);
    padding: 1rem;
    margin-top: 0.5rem;
}

.sql-detail-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.2rem;
}

/* Execution time pill */
.exec-time-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.2rem 0.6rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
    background: rgba(45, 212, 191, 0.1);
    border: 1px solid rgba(45, 212, 191, 0.25);
    color: #2dd4bf;
}
</style>
"""
