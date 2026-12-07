import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

from database import get_connection, initialize_database

st.set_page_config(
    page_title="Executive Relationship Intelligence CRM",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Your cyberpunk CSS starts AFTER this point
# ============================================================
# FUTURISTIC CYBERPUNK DESIGN SYSTEM
# ============================================================

st.markdown("""
<style>

/* GLOBAL BACKGROUND */
.stApp {
    background:
        radial-gradient(ellipse at 10% 5%, rgba(0, 229, 255, 0.13), transparent 35%),
        radial-gradient(ellipse at 90% 10%, rgba(168, 85, 247, 0.15), transparent 35%),
        linear-gradient(135deg, #050816 0%, #090d20 50%, #10091e 100%);
    color: #F4F7FF;
}

/* GLOBAL TEXT VISIBILITY */
html, body, [class*="css"] {
    color: #F4F7FF;
}

p, label, li, span {
    color: #DCE7FF;
}

/* MAIN HEADINGS */
h1, h2, h3,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3 {
    color: #FFFFFF !important;
    font-weight: 850 !important;
    letter-spacing: 0.5px;
    text-shadow: 0 0 12px rgba(0, 229, 255, 0.28);
}

/* GRADIENT HEADING TEXT */
.main-title {
    font-size: 36px;
    font-weight: 900;
    background: linear-gradient(90deg, #00E5FF, #A855F7, #FF4FD8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
    letter-spacing: 1px;
}

.sub-title {
    color: #A9B9D8 !important;
    font-size: 16px;
    font-weight: 500;
    letter-spacing: 0.4px;
}

/* STREAMLIT SUBHEADINGS */
[data-testid="stSubheader"] {
    color: #00E5FF !important;
    font-weight: 800 !important;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #090D20, #130C27);
    border-right: 1px solid rgba(0, 229, 255, 0.35);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #00E5FF !important;
    text-shadow: 0 0 12px rgba(0, 229, 255, 0.5);
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #D6E4FF !important;
}

/* METRIC CARDS */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #111A35, #17102D);
    border: 1px solid rgba(0, 229, 255, 0.4);
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 0 18px rgba(0, 229, 255, 0.08);
}

[data-testid="stMetricLabel"] {
    color: #AFC4E8 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #00E5FF !important;
    font-weight: 900 !important;
    text-shadow: 0 0 12px rgba(0, 229, 255, 0.35);
}

/* BUTTONS */
div.stButton > button,
div.stFormSubmitButton > button {
    background: linear-gradient(90deg, #006DFF, #8B35F5) !important;
    color: #FFFFFF !important;
    border: 1px solid #00E5FF !important;
    border-radius: 10px !important;
    font-weight: 800 !important;
    box-shadow: 0 0 14px rgba(0, 229, 255, 0.18);
    transition: 0.25s ease;
}

div.stButton > button:hover,
div.stFormSubmitButton > button:hover {
    background: linear-gradient(90deg, #00BFEF, #C026D3) !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 24px rgba(0, 229, 255, 0.4);
    border-color: #FFFFFF !important;
}

/* INPUT FIELDS */
div[data-baseweb="input"],
div[data-baseweb="select"],
div[data-baseweb="textarea"] {
    background-color: #101A32 !important;
    border: 1px solid rgba(0, 229, 255, 0.35) !important;
    border-radius: 9px !important;
}

input, textarea {
    color: #FFFFFF !important;
    background-color: #101A32 !important;
}

div[data-baseweb="select"] * {
    color: #FFFFFF !important;
}

/* FORMS AND EXPANDERS */
div[data-testid="stForm"] {
    background: rgba(15, 24, 48, 0.9);
    border: 1px solid rgba(168, 85, 247, 0.4);
    padding: 22px;
    border-radius: 16px;
    box-shadow: 0 0 18px rgba(168, 85, 247, 0.08);
}

div[data-testid="stExpander"] {
    background: rgba(13, 21, 43, 0.8);
    border: 1px solid rgba(0, 229, 255, 0.25);
    border-radius: 12px;
}

/* DATA TABLES */
[data-testid="stDataFrame"] {
    border: 1px solid rgba(0, 229, 255, 0.3);
    border-radius: 12px;
}

/* DIVIDERS */
hr {
    border-color: rgba(0, 229, 255, 0.3) !important;
}

/* ALERTS */
[data-testid="stAlert"] {
    border-radius: 12px;
}

/* RADIO NAVIGATION */
section[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #E5EFFF !important;
    font-weight: 650;
}

/* CAPTIONS */
[data-testid="stCaptionContainer"] {
    color: #A9B9D8 !important;
}

/* LINKS */
a {
    color: #00E5FF !important;
}

/* CHECKBOXES */
[data-testid="stCheckbox"] label {
    color: #E5EFFF !important;
}

</style>
""", unsafe_allow_html=True)
