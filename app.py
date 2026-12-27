
import streamlit as st
import pandas as pd
import joblib
import json
import re
import requests
from datetime import datetime
import plotly.graph_objects as go

# ==========================================
# PAGE CONFIG
# ==========================================



st.set_page_config(
    page_title="MindMetrics",
    page_icon="mindmetricsf.svg",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==========================================
# CUSTOM CSS (Minimal / Editorial Dark)
# ==========================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
}

.stApp {
    background-color: #0a0a0a;
    color: #ededed;
}

.block-container {
    max-width: 1180px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* Header */
.app-brand {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 1.5rem;
    border-bottom: 1px solid #1f1f1f;
    margin-bottom: 2rem;
}

.brand-name {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: -0.02em;
    color: #fafafa;
}

.brand-sub {
    font-size: 13px;
    color: #737373;
    margin-top: 2px;
}

.brand-meta {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #737373;
    border: 1px solid #262626;
    background: #111111;
    padding: 5px 10px;
    border-radius: 6px;
}

/* Section Headers */
.sec-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #737373;
    margin-bottom: 12px;
    margin-top: 8px;
}

/* Crisp Hairline Cards */
.card {
    background: #111111;
    border: 1px solid #222222;
    border-radius: 10px;
    padding: 20px;
    height: 100%;
}

.stat-label {
    font-size: 12px;
    color: #888888;
    margin-bottom: 6px;
}

.stat-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 24px;
    font-weight: 500;
    color: #fafafa;
    letter-spacing: -0.03em;
}

.stat-unit {
    font-size: 12px;
    color: #666666;
    margin-left: 2px;
}

/* Result Hero */
.score-panel {
    background: #111111;
    border: 1px solid #262626;
    border-radius: 10px;
    padding: 24px;
}

.score-title {
    font-size: 13px;
    color: #888888;
    margin-bottom: 8px;
}

.score-number {
    font-family: 'JetBrains Mono', monospace;
    font-size: 52px;
    font-weight: 600;
    color: #fafafa;
    letter-spacing: -0.04em;
    line-height: 1;
}

.score-scale {
    font-family: 'JetBrains Mono', monospace;
    font-size: 18px;
    color: #525252;
    margin-left: 4px;
}

.score-status {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    padding: 4px 8px;
    border-radius: 4px;
    margin-top: 14px;
    border: 1px solid #262626;
    background: #171717;
    color: #d4d4d4;
}

/* Form Inputs */
div[data-testid="stWidgetLabel"] p {
    color: #a3a3a3 !important;
    font-size: 12.5px !important;
    font-weight: 500 !important;
}

.stSelectbox div[data-baseweb="select"] > div,
.stNumberInput input,
.stTextInput input {
    background-color: #141414 !important;
    color: #ededed !important;
    border: 1px solid #262626 !important;
    border-radius: 6px !important;
    font-size: 13px !important;
}

.stSelectbox div[data-baseweb="select"] > div:hover,
.stNumberInput input:hover,
.stTextInput input:hover {
    border-color: #404040 !important;
}

.stSlider [role="slider"] {
    background-color: #ededed !important;
    border: 2px solid #0a0a0a !important;
}

.stSlider div[data-baseweb="slider"] > div > div > div {
    background-color: #525252 !important;
}

/* Flat High-Contrast Primary Button */
div.stButton > button {
    background: #ededed;
    color: #0a0a0a;
    border: 1px solid #ededed;
    border-radius: 6px;
    padding: 10px 18px;
    font-weight: 500;
    font-size: 13.5px;
    width: 100%;
    transition: background 0.15s ease;
}

div.stButton > button:hover {
    background: #ffffff;
    color: #000000;
    border-color: #ffffff;
}

/* Divider */
hr {
    border-color: #1f1f1f !important;
    margin: 2rem 0 !important;
}

/* Footer */
.footer-wrap {
    padding-top: 1.5rem;
    border-top: 1px solid #1f1f1f;
    margin-top: 2.5rem;
}

.footer-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    font-size: 12px;
    color: #737373;
}

.footer-author {
    color: #d4d4d4;
    font-weight: 500;
}

.footer-keywords {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: #525252;
    margin-top: 8px;
}

.footer-disclaimer {
    font-size: 11.5px;
    color: #525252;
    margin-top: 10px;
    line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# BREVO EMAIL HELPER
# ==========================================

def is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))


def build_report_html(report: dict) -> str:
    score = report["score"]
    status = report["status"]
    if score >= 7:
        badge_bg, badge_color, badge_border = "#052e16", "#4ade80", "#166534"
    elif score >= 4.5:
        badge_bg, badge_color, badge_border = "#171717", "#e5e5e5", "#404040"
    else:
        badge_bg, badge_color, badge_border = "#450a0a", "#f87171", "#991b1b"

    timestamp = datetime.now().strftime("%B %d, %Y · %I:%M %p")

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="margin:0; padding:0; background-color:#0a0a0a; font-family:Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color:#ededed;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#0a0a0a; padding:32px 16px;">
            <tr>
                <td align="center">
                    <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px; width:100%; background-color:#111111; border:1px solid #262626; border-radius:10px; overflow:hidden;">
                        <!-- Header -->
                        <tr>
                            <td style="padding:24px 28px; border-bottom:1px solid #222222;">
                                <table width="100%" cellpadding="0" cellspacing="0">
                                    <tr>
                                        <td>
                                            <div style="font-size:18px; font-weight:600; color:#fafafa; letter-spacing:-0.02em;">MindMetrics</div>
                                            <div style="font-size:12px; color:#737373; margin-top:2px;">Student Wellbeing Prediction Report</div>
                                        </td>
                                        <td align="right" style="font-size:11px; color:#737373; font-family:monospace;">
                                            {timestamp}
                                        </td>
                                    </tr>
                                </table>
                            </td>
                        </tr>

                        <!-- Greeting & Score Hero -->
                        <tr>
                            <td style="padding:28px;">
                                <p style="margin:0 0 18px 0; font-size:14px; color:#d4d4d4; line-height:1.5;">
                                    Hello <strong style="color:#fafafa;">{report['name']}</strong>,<br>
                                    Here is your complete MindMetrics wellbeing prediction summary based on the profile, digital habits, and daily routine you submitted.
                                </p>

                                <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#161616; border:1px solid #262626; border-radius:8px; padding:22px; margin-bottom:24px;">
                                    <tr>
                                        <td style="padding:20px 22px;">
                                            <div style="font-size:12px; color:#888888; text-transform:uppercase; letter-spacing:0.06em; margin-bottom:6px;">Estimated Wellbeing Score</div>
                                            <div style="font-family:monospace; font-size:44px; font-weight:600; color:#fafafa; line-height:1;">
                                                {score:.2f} <span style="font-size:18px; color:#525252;">/ 10</span>
                                            </div>
                                            <div style="margin-top:12px;">
                                                <span style="display:inline-block; font-family:monospace; font-size:11px; padding:4px 10px; border-radius:4px; background-color:{badge_bg}; color:{badge_color}; border:1px solid {badge_border};">
                                                    {status}
                                                </span>
                                            </div>
                                        </td>
                                    </tr>
                                </table>

                                <!-- 01 / Profile -->
                                <div style="font-family:monospace; font-size:11px; color:#737373; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:10px;">01 / Student Profile</div>
                                <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse; margin-bottom:22px;">
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888; width:45%;">Name</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['name']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Email</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['email']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Age</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['age']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Gender</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['gender']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Country</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['country']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Academic Level</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['academic_level']}</td>
                                    </tr>
                                </table>

                                <!-- 02 / Digital Habits -->
                                <div style="font-family:monospace; font-size:11px; color:#737373; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:10px;">02 / Digital Habits</div>
                                <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse; margin-bottom:22px;">
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888; width:45%;">Primary Platform</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['platform']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Primary Purpose</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['purpose']}</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Daily Social Media Usage</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['usage']:.1f} hrs/day</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Daily Phone Unlocks</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['unlocks']}</td>
                                    </tr>
                                </table>

                                <!-- 03 / Routine -->
                                <div style="font-family:monospace; font-size:11px; color:#737373; text-transform:uppercase; letter-spacing:0.08em; margin-bottom:10px;">03 / Daily Routine</div>
                                <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse; margin-bottom:8px;">
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888; width:45%;">Study Hours</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['study']:.1f} hrs/day</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Sleep Hours</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['sleep']:.1f} hrs/night</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Physical Activity</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['activity']:.1f} hrs/day</td>
                                    </tr>
                                    <tr>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#888888;">Stress Level</td>
                                        <td style="padding:9px 12px; border:1px solid #222222; font-size:13px; color:#fafafa;">{report['stress']}</td>
                                    </tr>
                                </table>
                            </td>
                        </tr>

                        <!-- Footer -->
                        <tr>
                            <td style="padding:20px 28px; border-top:1px solid #222222; background-color:#0e0e0e;">
                                <div style="font-size:12px; color:#737373; margin-bottom:6px;">
                                    MindMetrics · Made by <span style="color:#d4d4d4; font-weight:500;">RUDRA DEEPAK</span>
                                </div>
                                <div style="font-size:11px; color:#525252; line-height:1.5;">
                                    Disclaimer: This report is generated by an educational machine learning model (Random Forest Regressor) for academic demonstration only. It is not a medical diagnosis, clinical assessment, or substitute for professional mental health advice.
                                </div>
                            </td>
                        </tr>
                    </table>
                </td>
            </tr>
        </table>
    </body>
    </html>
    """


def send_brevo_email(
    recipient_name: str,
    recipient_email: str,
    report: dict
) -> tuple[bool, str]:

    try:
        api_key = st.secrets["BREVO_API_KEY"]
        sender_email = st.secrets["BREVO_SENDER_EMAIL"]
        sender_name = st.secrets.get(
            "BREVO_SENDER_NAME", "MindMetrics"
        )
        template_id = int(st.secrets["BREVO_TEMPLATE_ID"])

    except Exception:
        return False, "Brevo configuration missing. Check Streamlit secrets."

    # Dynamic badge colors
    score = float(report["score"])

    if score >= 7:
        badge_bg = "#052e16"
        badge_color = "#4ade80"
        badge_border = "#166534"

    elif score >= 4.5:
        badge_bg = "#171717"
        badge_color = "#e5e5e5"
        badge_border = "#404040"

    else:
        badge_bg = "#450a0a"
        badge_color = "#f87171"
        badge_border = "#991b1b"

    # Parameters matching your Brevo HTML template
    params = {
        "name": recipient_name.strip(),
        "email": recipient_email.strip(),
        "date": datetime.now().strftime("%B %d, %Y"),
        "score": round(score, 2),
        "status": report["status"],

        "badge_bg": badge_bg,
        "badge_color": badge_color,
        "badge_border": badge_border,

        "age": report["age"],
        "gender": report["gender"],
        "country": report["country"],
        "academic_level": report["academic_level"],

        "platform": report["platform"],
        "purpose": report["purpose"],
        "usage": report["usage"],
        "unlocks": report["unlocks"],

        "study": report["study"],
        "sleep": report["sleep"],
        "activity": report["activity"],
        "stress": report["stress"]
    }

    payload = {
        "sender": {
            "name": sender_name,
            "email": sender_email
        },

        "to": [
            {
                "email": recipient_email.strip(),
                "name": recipient_name.strip()
            }
        ],

        "templateId": template_id,
        "params": params
    }

    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }

    try:
        response = requests.post(
            "https://api.brevo.com/v3/smtp/email",
            headers=headers,
            json=payload,
            timeout=20
        )

        if response.status_code in (200, 201, 202):
            return True, f"MindMetrics report successfully sent to {recipient_email}."

        return False, (
            f"Brevo API Error ({response.status_code}): "
            f"{response.text}"
        )

    except requests.RequestException as e:
        return False, f"Email connection error: {e}"



# ==========================================
# LOAD MODEL & METADATA
# ==========================================

@st.cache_resource
def load_model():
    return joblib.load("Mental_Health_Model.pkl")

@st.cache_data
def load_metadata():
    with open("metadata.json", "r") as f:
        return json.load(f)

try:
    model = load_model()
    metadata = load_metadata()
except Exception as e:
    st.error(f"Could not load model or metadata: {e}")
    st.stop()


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="app-brand">
    <div>
        <div class="brand-name">MindMetrics</div>
        <div class="brand-sub">Student wellbeing regression model</div>
    </div>
    <div class="brand-meta">RF Regressor · R² 0.878</div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# MAIN LAYOUT: LEFT INPUTS / RIGHT OUTPUT
# ==========================================

left, right = st.columns([1.05, 1.35], gap="large")

with left:
    st.markdown('<div class="sec-label">01 / Profile</div>', unsafe_allow_html=True)
    n1, n2 = st.columns(2)
    with n1:
        name = st.text_input("Full Name", placeholder="e.g., Aarav Sharma")
    with n2:
        email = st.text_input("Email Address", placeholder="e.g., aarav@example.com")

    p1, p2 = st.columns(2)
    with p1:
        age = st.number_input("Age", min_value=18, max_value=24, value=20)
        country = st.selectbox("Country", metadata["top_countries"] + ["Other"])
    with p2:
        gender = st.selectbox("Gender", metadata["gender"])
        academic_level = st.selectbox("Academic Level", metadata["academic_level"])

    st.markdown('<div class="sec-label" style="margin-top:20px;">02 / Digital Habits</div>', unsafe_allow_html=True)
    d1, d2 = st.columns(2)
    with d1:
        platform = st.selectbox("Primary Platform", metadata["platform"])
        usage = st.slider("Daily Usage (hrs)", 1.0, 8.8, 5.0, 0.1)
    with d2:
        purpose = st.selectbox("Primary Purpose", metadata["purpose"])
        unlocks = st.slider("Daily Unlocks", 62, 273, 170)

    st.markdown('<div class="sec-label" style="margin-top:20px;">03 / Routine</div>', unsafe_allow_html=True)
    r1, r2 = st.columns(2)
    with r1:
        study = st.slider("Study (hrs/day)", 0.3, 8.3, 3.0, 0.1)
        activity = st.slider("Physical Activity (hrs)", 0.0, 4.1, 1.5, 0.1)
    with r2:
        sleep = st.slider("Sleep (hrs/night)", 3.6, 9.9, 7.0, 0.1)
        stress = st.selectbox("Stress Level", metadata["stress_level"])

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    predict = st.button("Run Prediction", use_container_width=True)

grouped_country = country if country in metadata["top_countries"] else "Other"

if predict:
    input_data = pd.DataFrame([{
        "Study_Hours": study,
        "Age": age,
        "Avg_Daily_Usage_Hours": usage,
        "Daily_Unlocks": unlocks,
        "Physical_Activity_Hours": activity,
        "Sleep_Hours_Per_Night": sleep,
        "Stress_Level": stress,
        "Gender": gender,
        "Academic_Level": academic_level,
        "Most_Used_Platform": platform,
        "Purpose_Of_Use": purpose,
        "Grouped_country": grouped_country
    }])
    try:
        raw = float(model.predict(input_data)[0])
        if pd.notna(raw) and 0 <= raw <= 10:
            status_text = "High range" if raw >= 7 else ("Moderate range" if raw >= 4.5 else "Lower range")
            st.session_state["last_score"] = raw
            st.session_state["last_report"] = {
                "name": name.strip() or "Student",
                "email": email.strip(),
                "age": age,
                "gender": gender,
                "country": country,
                "academic_level": academic_level,
                "platform": platform,
                "purpose": purpose,
                "usage": usage,
                "unlocks": unlocks,
                "study": study,
                "sleep": sleep,
                "activity": activity,
                "stress": stress,
                "score": raw,
                "status": status_text
            }
        else:
            st.warning("Prediction fell outside the expected 0–10 range.")
    except Exception as e:
        st.error(f"Prediction failed: {e}")

score = st.session_state.get("last_score", None)

with right:
    st.markdown('<div class="sec-label">04 / Output</div>', unsafe_allow_html=True)

    if score is not None:
        status_text = "High range" if score >= 7 else ("Moderate range" if score >= 4.5 else "Lower range")
        st.markdown(f"""
        <div class="score-panel">
            <div class="score-title">Estimated Wellbeing Score</div>
            <div>
                <span class="score-number">{score:.2f}</span>
                <span class="score-scale">/ 10</span>
            </div>
            <div class="score-status">{status_text}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="score-panel">
            <div class="score-title">Estimated Wellbeing Score</div>
            <div>
                <span class="score-number" style="color:#404040;">—.—</span>
                <span class="score-scale">/ 10</span>
            </div>
            <div class="score-status" style="color:#737373;">Adjust inputs and run prediction</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Speedometer Gauge
    st.markdown('<div class="card" style="padding:14px 16px;">', unsafe_allow_html=True)
    gauge_val = score if score is not None else 0
    if score is not None:
        bar_color = "#22c55e" if score >= 7 else ("#ffffff" if score >= 4.5 else "#ef4444")
    else:
        bar_color = "#404040"

    gauge_fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=gauge_val,
        number={"font": {"color": bar_color, "family": "JetBrains Mono", "size": 28}, "suffix": " / 10"},
        gauge={
            "axis": {
                "range": [0, 10],
                "tickwidth": 1,
                "tickcolor": "#525252",
                "tickfont": {"color": "#737373", "family": "JetBrains Mono", "size": 10}
            },
            "bar": {"color": bar_color, "thickness": 0.25},
            "bgcolor": "#1a1a1a",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 4.5], "color": "rgba(239, 68, 68, 0.22)"},
                {"range": [4.5, 7], "color": "rgba(255, 255, 255, 0.16)"},
                {"range": [7, 10], "color": "rgba(34, 197, 94, 0.22)"}
            ],
            "threshold": {
                "line": {"color": bar_color, "width": 3},
                "thickness": 0.85,
                "value": gauge_val
            }
        }
    ))

    gauge_fig.update_layout(
        height=175,
        margin=dict(l=20, r=20, t=18, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#ededed"}
    )
    st.plotly_chart(gauge_fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # 3 Compact Stat Cards
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(f"""
        <div class="card" style="padding:14px 16px;">
            <div class="stat-label">Screen Time</div>
            <div class="stat-val">{usage:.1f}<span class="stat-unit">h</span></div>
        </div>
        """, unsafe_allow_html=True)
    with s2:
        st.markdown(f"""
        <div class="card" style="padding:14px 16px;">
            <div class="stat-label">Sleep</div>
            <div class="stat-val">{sleep:.1f}<span class="stat-unit">h</span></div>
        </div>
        """, unsafe_allow_html=True)
    with s3:
        st.markdown(f"""
        <div class="card" style="padding:14px 16px;">
            <div class="stat-label">Unlocks</div>
            <div class="stat-val">{unlocks}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Horizontal Bar Chart
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="stat-label" style="margin-bottom:8px;">Daily Time Allocation (hours)</div>', unsafe_allow_html=True)

    bar_labels = ["Activity", "Study", "Screen", "Sleep"]
    bar_vals = [activity, study, usage, sleep]
    bar_colors = ["#525252", "#737373", "#a3a3a3", "#ededed"]

    fig = go.Figure(go.Bar(
        x=bar_vals,
        y=bar_labels,
        orientation="h",
        marker=dict(color=bar_colors, line=dict(width=0)),
        text=[f"{v:.1f}h" for v in bar_vals],
        textposition="outside",
        textfont=dict(color="#a3a3a3", family="JetBrains Mono", size=11)
    ))

    fig.update_layout(
        height=190,
        margin=dict(l=0, r=32, t=4, b=4),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(
            showgrid=True,
            gridcolor="#1f1f1f",
            zeroline=False,
            range=[0, max(11, max(bar_vals) + 1.5)],
            tickfont=dict(color="#525252", family="JetBrains Mono", size=10)
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(color="#a3a3a3", size=12)
        ),
        bargap=0.38
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

    # Send Report as Email Button
    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
    send_email = st.button("Send Report as Email", use_container_width=True)

    if send_email:
        last_report = st.session_state.get("last_report")
        if last_report is None:
            st.warning("Please click **Run Prediction** first to generate your report.")
        elif not name.strip():
            st.warning("Please enter your **Full Name** in Section 01.")
        elif not is_valid_email(email):
            st.warning("Please enter a valid **Email Address** in Section 01.")
        else:
            last_report["name"] = name.strip()
            last_report["email"] = email.strip()
            with st.spinner("Sending report via Brevo..."):
                ok, msg = send_brevo_email(name, email, last_report)
            if ok:
                st.success(msg)
            else:
                st.error(msg)


# ==========================================
# MODEL METRICS (COLLAPSED BY DEFAULT)
# ==========================================

st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

with st.expander("Model Evaluation & Notes"):
    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown("""
        <div class="stat-label">Test R²</div>
        <div class="stat-val" style="font-size:20px;">0.8776</div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown("""
        <div class="stat-label">MAE</div>
        <div class="stat-val" style="font-size:20px;">0.3472</div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown("""
        <div class="stat-label">RMSE</div>
        <div class="stat-val" style="font-size:20px;">0.4637</div>
        """, unsafe_allow_html=True)

    st.markdown(
        "<div style='font-size:12.5px; color:#737373; margin-top:14px; line-height:1.5;'>"
        "Random Forest Regressor trained on student lifestyle and social media usage data. "
        "This output is an educational estimate and not a clinical assessment."
        "</div>",
        unsafe_allow_html=True
    )


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="footer-wrap">
    <div class="footer-row">
        <div>MindMetrics · Made by <span class="footer-author">RUDRA DEEPAK</span></div>
        <div>Python · Streamlit · Scikit-learn · Plotly</div>
    </div>
    <div class="footer-keywords">
        Machine Learning · Prediction · Model Training · ML Project
    </div>
    <div class="footer-disclaimer">
        Disclaimer: This application is an educational ML project built solely for academic demonstration and learning purposes. 
        The predicted wellbeing score is generated by a statistical model and should not be taken as medical advice, 
        a psychological diagnosis, or a substitute for consulting a qualified doctor or mental health professional.
    </div>
</div>
""", unsafe_allow_html=True)
