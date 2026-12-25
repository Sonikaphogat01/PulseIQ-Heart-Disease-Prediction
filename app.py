
import streamlit as st
import pandas as pd
import pickle
import os
from datetime import datetime
from io import StringIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from io import BytesIO
# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="PulseIQ | Heart Health Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# SESSION STATE
# =========================================================

if "page" not in st.session_state:
    st.session_state.page = "Dashboard"

if "prediction_history" not in st.session_state:
    st.session_state.prediction_history = []

if "last_prediction" not in st.session_state:
    st.session_state.last_prediction = None

DEFAULTS = {
    "age_input": 45,
    "sex_input": 0,
    "bp_input": 130,
    "chest_input": 1,
    "chol_input": 240,
    "fbs_input": 0,
    "ekg_input": 0,
    "hr_input": 150,
    "angina_input": 0,
    "st_input": 1.0,
    "slope_input": 1,
    "vessels_input": 0,
    "thallium_input": 3
}

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

/* GLOBAL */

.stApp {
    background: #F3F5F8;
    font-family: 'Manrope', sans-serif;
    color: #172638;
}

.block-container {
    max-width: 100% !important;
    padding: 2rem 3rem 3rem 3rem !important;
}

/* TYPOGRAPHY */

h1, h2, h3, h4 {
    color: #172B42 !important;
    font-family: 'Manrope', sans-serif !important;
    font-weight: 800 !important;
}

p, label, li {
    font-family: 'Manrope', sans-serif !important;
}

[data-testid="stWidgetLabel"] p {
    color: #26384D !important;
    font-weight: 700 !important;
}

/* HERO */

.hero {
    width: 100%;
    box-sizing: border-box;
    background: linear-gradient(120deg, #101D30, #263B54, #344D68);
    padding: 43px 46px;
    border-radius: 20px;
    margin-bottom: 28px;
    border: 1px solid #52677F;
    box-shadow: 0 10px 28px rgba(20, 36, 58, 0.13);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 43px !important;
    font-weight: 800 !important;
    letter-spacing: -1.3px;
    margin: 0 0 8px 0;
}

.hero p {
    color: #D8E2ED !important;
    font-size: 16px;
    line-height: 1.8;
    margin: 0;
}

.hero-tag {
    color: #B8CBE0;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #14243A;
}

section[data-testid="stSidebar"] * {
    color: #EDF3FA;
}

section[data-testid="stSidebar"] hr {
    border-color: #40536A;
}

section[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
    color: #B8C8D9 !important;
}

section[data-testid="stSidebar"] [data-testid="stMetricValue"] {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] .stButton button {
    background: #263B54;
    color: #FFFFFF !important;
    border: 1px solid #405873;
    border-radius: 9px;
    font-weight: 700;
    width: 100%;
    transition: 0.2s;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: #405B78;
    border-color: #8DA7C1;
}

/* MAIN BUTTONS */

.stButton button,
.stFormSubmitButton button {
    background: #263F5B;
    color: white !important;
    border: 1px solid #405B78;
    border-radius: 10px;
    padding: 9px 16px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #405B78;
    border-color: #647F9C;
}

/* METRICS */

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 19px;
    border: 1px solid #D8E0E9;
    border-radius: 13px;
    box-shadow: 0 3px 12px rgba(20, 36, 58, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-weight: 700 !important;
}

[data-testid="stMetricValue"] {
    color: #203A55 !important;
    font-weight: 800 !important;
}

/* CARDS */

.info-card {
    background: #FFFFFF;
    border: 1px solid #D8E0E9;
    border-radius: 14px;
    padding: 21px;
    margin-bottom: 12px;
    box-shadow: 0 3px 12px rgba(20, 36, 58, 0.04);
}

.info-card h4 {
    font-size: 16px;
    margin: 0 0 9px 0;
    color: #263F5B !important;
}

.info-card p {
    color: #64748B;
    font-size: 13px;
    line-height: 1.7;
    margin: 0;
}

.section-label {
    color: #718096;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin-bottom: 8px;
}

.small-muted {
    color: #718096;
    font-size: 13px;
}

/* INPUTS */

.stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    background: #FFFFFF;
    border-radius: 8px;
}
/* INPUT TEXT VISIBILITY FIX */

.stNumberInput input,
.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stSelectbox div[data-baseweb="select"] *,
.stNumberInput input::placeholder {
    color: #203A55 !important;
    -webkit-text-fill-color: #203A55 !important;
}

/* SELECTED VALUES */

[data-baseweb="select"] [data-testid="stMarkdownContainer"],
[data-baseweb="select"] span {
    color: #203A55 !important;
}

/* DROPDOWN OPTIONS */

[role="listbox"],
[role="option"] {
    background-color: #FFFFFF !important;
    color: #203A55 !important;
}

[role="option"]:hover {
    background-color: #E8EEF4 !important;
}

/* NUMBER INPUT BACKGROUND */

.stNumberInput input {
    background-color: #FFFFFF !important;
}

/* INPUT BORDERS */

.stNumberInput input:focus,
[data-baseweb="select"]:focus-within {
    border-color: #52718F !important;
    box-shadow: 0 0 0 1px #52718F !important;
}

[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid #D8E0E9;
    border-radius: 15px;
    padding: 22px;
}

/* TABLE */

[data-testid="stDataFrame"] {
    border: 1px solid #D8E0E9;
    border-radius: 12px;
    background: #FFFFFF;
}

/* EXPANDER */

[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #D8E0E9;
    border-radius: 11px;
}

[data-testid="stExpander"] summary {
    color: #203A55 !important;
    font-weight: 700;
}

/* PROGRESS */

.stProgress > div > div > div {
    background: #52718F;
}

/* ALERTS */

[data-testid="stAlert"] {
    border-radius: 11px;
}

/* FOOTER */

.footer {
    text-align: center;
    color: #718096;
    font-size: 12px;
    padding: 22px 5px;
    line-height: 1.8;
}

/* RESPONSIVE */

@media (max-width: 768px) {
    .block-container {
        padding: 1rem !important;
    }

    .hero {
        padding: 28px 22px;
    }

    .hero h1 {
        font-size: 30px !important;
    }
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# LOAD MODEL
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

try:
    with open(os.path.join(BASE_DIR, "heart_disease_model.pkl"), "rb") as f:
        model = pickle.load(f)

    with open(os.path.join(BASE_DIR, "feature_names.pkl"), "rb") as f:
        feature_names = pickle.load(f)

except Exception as e:
    st.error(f"Unable to load model files: {e}")
    st.stop()

# =========================================================
# HELPER FUNCTIONS
# =========================================================


def generate_patient_pdf(result):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#203A55"),
        alignment=TA_CENTER,
        spaceAfter=8
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#263F5B"),
        spaceBefore=14,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    elements = []

    elements.append(Paragraph("PulseIQ", title_style))
    elements.append(
        Paragraph("HEART HEALTH ANALYTICS | PATIENT REPORT", subtitle_style)
    )

    elements.append(Paragraph("Assessment Summary", heading_style))

    summary_data = [
        ["Assessment Date", str(result.get("Timestamp", "N/A"))],
        ["Patient Age", str(result.get("Age", "N/A"))],
        ["Model Prediction", str(result.get("Prediction", "N/A"))],
        ["Model Confidence", f'{result.get("Model Confidence", 0):.2f}%']
    ]

    summary_table = Table(
        summary_data,
        colWidths=[65 * mm, 95 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E8EEF4")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#203A55")),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8E0E9")),
        ("PADDING", (0, 0), (-1, -1), 9),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    ]))

    elements.append(summary_table)

    elements.append(Paragraph("Patient Parameters", heading_style))

    excluded = {
        "Timestamp",
        "Prediction",
        "Absence Probability",
        "Presence Probability",
        "Model Confidence"
    }

    parameter_data = [["Parameter", "Recorded Value"]]

    for key, value in result.items():
        if key not in excluded:
            parameter_data.append([str(key), str(value)])

    parameter_table = Table(
        parameter_data,
        colWidths=[80 * mm, 80 * mm],
        repeatRows=1
    )

    parameter_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263F5B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1), colors.white),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#26384D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8E0E9")),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 7)
    ]))

    elements.append(parameter_table)

    elements.append(Paragraph("Model Probability Output", heading_style))

    probability_data = [
        ["Output Class", "Model Probability"],
        [
            "Absence",
            f'{result.get("Absence Probability", 0):.2f}%'
        ],
        [
            "Presence",
            f'{result.get("Presence Probability", 0):.2f}%'
        ]
    ]

    probability_table = Table(
        probability_data,
        colWidths=[80 * mm, 80 * mm]
    )

    probability_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263F5B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D8E0E9")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTSIZE", (0, 0), (-1, -1), 9)
    ]))

    elements.append(probability_table)

    elements.append(Spacer(1, 18))

    elements.append(Paragraph("Important Medical Disclaimer", heading_style))

    disclaimer = (
        "This report is generated by an educational machine learning "
        "project. The prediction and probabilities are outputs of a "
        "trained model and are not a clinically validated diagnosis "
        "or medical risk assessment. Do not use this report to make "
        "treatment decisions. Consult a qualified healthcare professional."
    )

    elements.append(Paragraph(disclaimer, normal_style))

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "Generated by PulseIQ | Python · Scikit-learn · Streamlit",
            subtitle_style
        )
    )

    doc.build(elements)

    buffer.seek(0)

    return buffer.getvalue()


def create_history_dataframe():
    return pd.DataFrame(st.session_state.prediction_history)


def create_model_report():
    return f"""
PULSEIQ - HEART HEALTH ANALYTICS
================================

Project: Heart Disease Prediction
Algorithm: Logistic Regression
Preprocessing: StandardScaler
Architecture: Scikit-learn Pipeline
Input Features: {len(feature_names)}

Previously measured model performance:
Test Accuracy: 85.19%
5-Fold Cross-Validation Mean: 83.70%
Cross-Validation Standard Deviation: 3.59%

Technology:
Python, Pandas, Scikit-learn, Streamlit

Disclaimer:
This is an educational machine learning project.
It is not a medical diagnostic tool.
Predictions must not be used for treatment decisions.
Consult a qualified healthcare professional.

Generated: {datetime.now().strftime("%d %B %Y, %I:%M %p")}
"""

def show_footer():
    st.markdown("""
    <div class="footer">
        <b>PulseIQ | Heart Health Analytics</b><br>
        Built with Python · Scikit-learn · Streamlit<br>
        Educational Machine Learning Project
    </div>
    """, unsafe_allow_html=True)

def navigate(page):
    st.session_state.page = page
    st.rerun()

# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## PulseIQ")
    st.caption("HEART HEALTH ANALYTICS")

    st.divider()

    st.markdown("### NAVIGATION")

    pages = [
        ("Dashboard", "⌂  Dashboard"),
        ("Patient Assessment", "✚  Patient Assessment"),
        ("Model Insights", "▤  Model Insights"),
        ("Assessment History", "◷  Assessment History")
    ]

    for page_name, label in pages:
        if st.button(
            label,
            key=f"nav_{page_name}",
            use_container_width=True
        ):
            navigate(page_name)

    st.divider()

    st.markdown("### MODEL OVERVIEW")

    st.markdown("**Algorithm**")
    st.write("Logistic Regression")

    st.markdown("**Preprocessing**")
    st.write("StandardScaler")

    st.markdown("**Architecture**")
    st.write("Scikit-learn Pipeline")

    st.markdown("**Input Features**")
    st.write(f"{len(feature_names)} parameters")

    st.markdown("**Output Classes**")
    st.write("Absence / Presence")

    st.markdown("**Test Accuracy**")
    st.write("85.19%")

    st.progress(0.8519)

    st.markdown("**5-Fold CV Mean**")
    st.write("83.70%")

    st.markdown("**CV Standard Deviation**")
    st.write("3.59%")

    with st.expander("Pipeline Details"):
        st.write("1. Input feature validation")
        st.write("2. StandardScaler transformation")
        st.write("3. Logistic Regression classifier")
        st.write("4. Binary class prediction")
        st.write("5. Class probability output")

    st.divider()

    st.markdown("### QUICK ACTIONS")

    st.download_button(
        "⬇ Download Model Report",
        data=create_model_report(),
        file_name="PulseIQ_Model_Report.txt",
        mime="text/plain",
        use_container_width=True
    )

    history_df = create_history_dataframe()

    if not history_df.empty:
        csv_data = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "▤ Export Assessment Records",
            data=csv_data,
            file_name="PulseIQ_Assessment_History.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.button(
            "▤ Export Assessment Records",
            disabled=True,
            use_container_width=True
        )

    if st.button("↻ Reset Patient Form", use_container_width=True):
        for key, value in DEFAULTS.items():
            st.session_state[key] = value

        st.session_state.last_prediction = None
        st.session_state.page = "Patient Assessment"
        st.rerun()

    if st.button("Clear Assessment History", use_container_width=True):
        st.session_state.prediction_history = []
        st.session_state.last_prediction = None
        st.rerun()

    st.divider()

    st.caption("SYSTEM STATUS")
    st.success("Model loaded successfully")

    st.caption("Developed using Python, Pandas, Scikit-learn and Streamlit.")

# =========================================================
# MAIN HERO
# =========================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">HEART HEALTH ANALYTICS</div>
    <h1>PulseIQ</h1>
    <p>
        Intelligent insights from patient health parameters.<br>
        Explore machine learning predictions through a clean,
        interactive analytics workspace.
    </p>
</div>
""", unsafe_allow_html=True)

# =========================================================
# DASHBOARD
# =========================================================

if st.session_state.page == "Dashboard":

    st.markdown('<div class="section-label">OVERVIEW</div>', unsafe_allow_html=True)
    st.title("Dashboard")

    st.write(
        "Welcome to PulseIQ. Monitor the project, explore the model "
        "and generate a patient assessment."
    )

    history = st.session_state.prediction_history

    total = len(history)
    presence = sum(
        1 for item in history if item["Prediction"] == "Presence"
    )
    absence = total - presence

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Assessments", total)
    col2.metric("Presence Predictions", presence)
    col3.metric("Absence Predictions", absence)
    col4.metric("Model Accuracy", "85.19%")
    
   
    st.divider()

    st.subheader("Prediction Analytics")

    if total > 0:

        analytics_col1, analytics_col2 = st.columns(2)

        with analytics_col1:
            st.markdown("#### Prediction Distribution")

            distribution_df = pd.DataFrame({
                "Prediction": ["Presence", "Absence"],
                "Assessments": [presence, absence]
            })

            st.plotly_chart(
                __import__("plotly.express").express.pie(
                    distribution_df,
                    names="Prediction",
                    values="Assessments",
                    hole=0.55,
                    title="Presence vs Absence"
                ),
                use_container_width=True
            )

        with analytics_col2:
            st.markdown("#### Prediction Percentages")

            presence_pct = (presence / total) * 100
            absence_pct = (absence / total) * 100

            st.metric("Presence Percentage", f"{presence_pct:.1f}%")
            st.progress(presence_pct / 100)

            st.metric("Absence Percentage", f"{absence_pct:.1f}%")
            st.progress(absence_pct / 100)

    else:
        st.info("Generate your first assessment to unlock prediction analytics.")

    st.write("")

    left, right = st.columns([1.4, 1])

    with left:

        st.markdown("""
        <div class="info-card">
            <h4>✚ Patient Assessment</h4>
            <p>
                Enter 13 patient health parameters and generate a
                machine learning prediction with class probabilities.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Start New Assessment →",
            key="dashboard_assessment",
            use_container_width=True
        ):
            navigate("Patient Assessment")

        st.markdown("""
        <div class="info-card">
            <h4>▤ Model Insights</h4>
            <p>
                Understand the model architecture, preprocessing,
                evaluation metrics and input features.
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Explore Model →",
            key="dashboard_model",
            use_container_width=True
        ):
            navigate("Model Insights")

    with right:

        st.markdown("""
        <div class="info-card">
            <h4>MODEL INFORMATION</h4>
            <p><b>Algorithm:</b> Logistic Regression</p>
            <p><b>Preprocessing:</b> StandardScaler</p>
            <p><b>Architecture:</b> Scikit-learn Pipeline</p>
            <p><b>Features:</b> 13 input parameters</p>
            <p><b>Output:</b> Binary classification</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-card">
            <h4>VALIDATION SNAPSHOT</h4>
            <p><b>Test Accuracy:</b> 85.19%</p>
            <p><b>Cross-validation:</b> 5-fold</p>
            <p><b>Mean CV Accuracy:</b> 83.70%</p>
            <p><b>CV Standard Deviation:</b> 3.59%</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.divider()
    st.subheader("Assessment Activity Trend")

    if history:

        trend_df = pd.DataFrame(history)

        trend_df["Timestamp"] = pd.to_datetime(
            trend_df["Timestamp"],
            format="%d-%m-%Y %I:%M %p"
        )

        trend_df["Date"] = trend_df["Timestamp"].dt.date

        daily_trend = (
            trend_df.groupby("Date")
            .size()
            .reset_index(name="Total Assessments")
        )

        st.line_chart(
            daily_trend,
            x="Date",
            y="Total Assessments",
            use_container_width=True
        )

    else:
        st.info("Assessment activity will appear here after predictions.")
    st.subheader("Recent Assessments")

    if history:
        recent_df = pd.DataFrame(history[-5:]).iloc[::-1]
        st.dataframe(recent_df, use_container_width=True, hide_index=True)
    else:
        st.info(
            "No assessments yet. Start a patient assessment "
            "to see records here."
        )

# =========================================================
# PATIENT ASSESSMENT
# =========================================================

elif st.session_state.page == "Patient Assessment":

    st.markdown('<div class="section-label">PREDICTION WORKSPACE</div>', unsafe_allow_html=True)
    st.title("Patient Assessment")

    st.write(
        "Enter the patient's health parameters to generate "
        "a machine learning prediction."
    )

    st.info(
        "Use the same numerical category codes used in the original "
        "training dataset. Categorical codes are not descriptive medical labels."
    )

    with st.form("patient_form"):

        st.markdown("### 01 · Basic Information")

        col1, col2, col3 = st.columns(3)

        with col1:
            age = st.number_input(
                "Age (years)",
                min_value=1,
                max_value=120,
                key="age_input"
            )

        with col2:
            sex = st.selectbox(
                "Sex (dataset code)",
                [0, 1],
                key="sex_input"
            )

        with col3:
            bp = st.number_input(
                "Blood Pressure (BP)",
                min_value=0,
                max_value=300,
                key="bp_input"
            )

        st.divider()

        st.markdown("### 02 · Cardiovascular Parameters")

        col1, col2, col3 = st.columns(3)

        with col1:
            chest_pain = st.selectbox(
                "Chest Pain Type",
                [1, 2, 3, 4],
                key="chest_input"
            )

            cholesterol = st.number_input(
                "Cholesterol",
                min_value=0,
                max_value=700,
                key="chol_input"
            )

            fbs = st.selectbox(
                "FBS over 120",
                [0, 1],
                key="fbs_input"
            )

        with col2:
            ekg = st.selectbox(
                "EKG Results",
                [0, 1, 2],
                key="ekg_input"
            )

            max_hr = st.number_input(
                "Maximum Heart Rate",
                min_value=0,
                max_value=250,
                key="hr_input"
            )

            exercise_angina = st.selectbox(
                "Exercise Angina",

                [0, 1],
                key="angina_input"
            )

        with col3:
            st_depression = st.number_input(
                "ST Depression",
                min_value=0.0,
                max_value=10.0,
                step=0.1,
                key="st_input"
            )

            slope = st.selectbox(
                "Slope of ST",
                [1, 2, 3],
                key="slope_input"
            )

            vessels = st.selectbox(
                "Number of Vessels (Fluoroscopy)",
                [0, 1, 2, 3],
                key="vessels_input"
            )

        thallium = st.selectbox(
            "Thallium",
            [3, 6, 7],
            key="thallium_input"
        )

        st.divider()

        st.caption(
            "All 13 input values will be passed through the saved "
            "StandardScaler and Logistic Regression pipeline."
        )

        submitted = st.form_submit_button(
            "Generate Prediction",
            type="primary",
            use_container_width=True
        )

    if submitted:

        input_values = [[
            age,
            sex,
            chest_pain,
            bp,
            cholesterol,
            fbs,
            ekg,
            max_hr,
            exercise_angina,
            st_depression,
            slope,
            vessels,
            thallium
        ]]

        try:
            input_data = pd.DataFrame(
                input_values,
                columns=feature_names
            )

            prediction = int(model.predict(input_data)[0])

            probabilities = model.predict_proba(input_data)[0]

            class_probabilities = {
                int(cls): float(prob)
                for cls, prob in zip(model.classes_, probabilities)
            }

            absence_probability = class_probabilities.get(0, 0)
            presence_probability = class_probabilities.get(1, 0)

            prediction_confidence = class_probabilities[prediction]

            prediction_label = (
                "Presence" if prediction == 1 else "Absence"
            )

            result = {
    "Timestamp": datetime.now().strftime("%d-%m-%Y %I:%M %p"),

    "Age": age,
    "Sex": sex,
    "Chest pain type": chest_pain,
    "BP": bp,
    "Cholesterol": cholesterol,
    "FBS over 120": fbs,
    "EKG results": ekg,
    "Max HR": max_hr,
    "Exercise angina": exercise_angina,
    "ST depression": st_depression,
    "Slope of ST": slope,
    "Number of vessels fluro": vessels,
    "Thallium": thallium,

    "Prediction": prediction_label,

    "Absence Probability": round(absence_probability * 100, 2),
    "Presence Probability": round(presence_probability * 100, 2),
    "Model Confidence": round(prediction_confidence * 100, 2)
}
            st.session_state.prediction_history.append(result)
            st.session_state.last_prediction = {
                "result": result,
                "input_data": input_data.copy()
            }

        except Exception as e:
            st.error(f"Prediction failed: {e}")

    # DISPLAY RESULT

    last = st.session_state.last_prediction

    if last is not None:

        result = last["result"]

        st.divider()
        st.markdown("### 03 · Prediction Results")

        if result["Prediction"] == "Presence":
            st.error("Model Prediction: Heart Disease Presence")
        else:
            st.success("Model Prediction: Heart Disease Absence")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Absence Probability",
            f'{result["Absence Probability"]:.2f}%'
        )

        col2.metric(
            "Presence Probability",
            f'{result["Presence Probability"]:.2f}%'
        )

        col3.metric(
            "Model Confidence",
            f'{result["Model Confidence"]:.2f}%'
        )

        st.markdown("#### Probability Distribution")

        st.write("Heart Disease Absence")
        st.progress(result["Absence Probability"] / 100)

        st.write("Heart Disease Presence")
        st.progress(result["Presence Probability"] / 100)

        with st.expander("View Submitted Patient Parameters"):
            st.dataframe(
                last["input_data"],
                use_container_width=True,
                hide_index=True
            )
        st.download_button(
    label="⬇ Download Patient Report (PDF)",
    data=generate_patient_pdf(result),
    file_name=f"PulseIQ_Patient_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
    mime="application/pdf",
    use_container_width=True
)

        st.caption(
            "Probabilities represent the model's outputs, not a "
            "clinically validated risk score or medical diagnosis."
        )

# =========================================================
# MODEL INSIGHTS
# =========================================================

elif st.session_state.page == "Model Insights":

    st.markdown('<div class="section-label">TECHNICAL OVERVIEW</div>', unsafe_allow_html=True)
    st.title("Model Insights")

    st.write(
        "Explore the machine learning pipeline, model evaluation "
        "and input feature structure."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Test Accuracy", "85.19%")
    col2.metric("5-Fold CV Mean", "83.70%")
    col3.metric("CV Std. Deviation", "3.59%")

    st.divider()

    st.subheader("Model Architecture")

    st.markdown("""
    <div class="info-card">
        <h4>Machine Learning Pipeline</h4>
        <p>
            <b>Input Data</b> → StandardScaler →
            Logistic Regression → Binary Prediction
        </p>
        <p>
            The saved scikit-learn pipeline applies feature scaling
            before generating the final classification output.
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Preprocessing")

        st.markdown("""
        <div class="info-card">
            <h4>StandardScaler</h4>
            <p>
                Standardizes numerical feature values using
                statistics learned during model training.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### Classification Algorithm")

        st.markdown("""
        <div class="info-card">
            <h4>Logistic Regression</h4>
            <p>
                A supervised classification algorithm used to
                predict one of two output classes.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("#### Evaluation")

        st.markdown("""
        <div class="info-card">
            <h4>5-Fold Cross-Validation</h4>
            <p>
                Mean accuracy: 83.70%<br>
                Standard deviation: 3.59%
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### Model Output")

        st.markdown("""
        <div class="info-card">
            <h4>Binary Classification</h4>
            <p>
                Class 0: Heart Disease Absence<br>
                Class 1: Heart Disease Presence
            </p>
        </div>
        """, unsafe_allow_html=True)
        st.divider()
        st.subheader("Input Feature Reference")

    feature_descriptions = {
        "Age": "Age in years",
        "Sex": "Sex dataset code",
        "Chest pain type": "Chest pain category code",
        "BP": "Blood pressure",
        "Cholesterol": "Cholesterol measurement",
        "FBS over 120": "Fasting blood sugar category",
        "EKG results": "Electrocardiographic result code",
        "Max HR": "Maximum heart rate",
        "Exercise angina": "Exercise angina category",
        "ST depression": "ST depression measurement",
        "Slope of ST": "ST slope category",
        "Number of vessels fluro": "Number of vessels category",
        "Thallium": "Thallium category code"
    }

    feature_table = pd.DataFrame({
        "Feature": list(feature_names),
        "Description": [
            feature_descriptions.get(str(feature), "Model input parameter")
            for feature in feature_names
        ]
    })

    st.dataframe(
        feature_table,
        use_container_width=True,
        hide_index=True
    )

    with st.expander("View Model Technical Details"):
        st.write("**Estimator:**", type(model).__name__)
        st.write("**Pipeline Steps:**")

        if hasattr(model, "named_steps"):
            for step_name, step_model in model.named_steps.items():
                st.write(f"- {step_name}: {type(step_model).__name__}")

        st.write("**Number of Input Features:**", len(feature_names))
        st.write("**Prediction Method:** predict()")
        st.write("**Probability Method:** predict_proba()")

# =========================================================
# ASSESSMENT HISTORY
# =========================================================


elif st.session_state.page == "Assessment History":

    st.markdown(
        '<div class="section-label">RECORD MANAGEMENT</div>',
        unsafe_allow_html=True
    )

    st.title("Assessment History")

    st.write(
        "Review, analyze and export the assessments generated during this session."
    )

    history = st.session_state.prediction_history

    if history:

        history_df = pd.DataFrame(history)

        # =====================================================
        # HISTORY OVERVIEW
        # =====================================================

        st.subheader("History Overview")

        total_records = len(history_df)

        presence_records = (
            history_df["Prediction"] == "Presence"
        ).sum()

        absence_records = (
            history_df["Prediction"] == "Absence"
        ).sum()

        average_age = history_df["Age"].mean()

        h1, h2, h3, h4 = st.columns(4)

        h1.metric(
            "Total Assessments",
            total_records
        )

        h2.metric(
            "Presence Cases",
            int(presence_records)
        )

        h3.metric(
            "Absence Cases",
            int(absence_records)
        )

        h4.metric(
            "Average Age",
            f"{average_age:.1f} years"
        )

        st.divider()

        # =====================================================
        # SEARCH AND FILTER
        # =====================================================

        st.subheader("Search & Filter Records")

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:

            search_query = st.text_input(
                "Search by Age or Date",
                placeholder="Enter age or date..."
            )

        with filter_col2:

            prediction_filter = st.selectbox(
                "Filter by Prediction",
                ["All", "Presence", "Absence"]
            )

        with filter_col3:

            date_filter = st.date_input(
                "Filter by Assessment Date",
                value=None
            )

        filtered_df = history_df.copy()

        # Search filter

        if search_query:

            search_mask = (
                filtered_df["Age"].astype(str).str.contains(
                    search_query,
                    case=False,
                    na=False
                )
                |
                filtered_df["Timestamp"].astype(str).str.contains(
                    search_query,
                    case=False,
                    na=False
                )
            )

            filtered_df = filtered_df[search_mask]

        # Prediction filter

        if prediction_filter != "All":

            filtered_df = filtered_df[
                filtered_df["Prediction"] == prediction_filter
            ]

        # Date filter

        if date_filter:

            filtered_df = filtered_df[
                pd.to_datetime(
                    filtered_df["Timestamp"],
                    format="%d-%m-%Y %I:%M %p"
                ).dt.date == date_filter
            ]

        st.caption(
            f"Showing {len(filtered_df)} of {len(history_df)} records."
        )

        st.divider()

        # =====================================================
        # ASSESSMENT TABLE
        # =====================================================

        st.subheader("Assessment Records")

        st.dataframe(
            filtered_df.iloc[::-1],
            use_container_width=True,
            hide_index=True
        )

        # CSV DOWNLOAD

        csv_data = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="⬇ Download Assessment History (CSV)",
            data=csv_data,
            file_name="PulseIQ_Assessment_History.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.divider()

        # =====================================================
        # INDIVIDUAL ASSESSMENT DETAILS
        # =====================================================

        st.subheader("Individual Assessment Details")

        if not filtered_df.empty:

            record_options = filtered_df.index.tolist()

            selected_record = st.selectbox(
                "Select an Assessment",
                options=record_options,
                format_func=lambda idx: (
                    f"{filtered_df.loc[idx, 'Timestamp']} | "
                    f"Age: {filtered_df.loc[idx, 'Age']} | "
                    f"{filtered_df.loc[idx, 'Prediction']}"
                )
            )

            selected_data = filtered_df.loc[selected_record]

            selected_result = selected_data.to_dict()

            # PDF DOWNLOAD

            st.download_button(
                label="⬇ Download Selected Patient PDF",
                data=generate_patient_pdf(selected_result),
                file_name=(
                    f"PulseIQ_History_Report_{selected_record}.pdf"
                ),
                mime="application/pdf",
                use_container_width=True
            )

            # PATIENT DETAILS

            with st.expander(
                "View Complete Assessment",
                expanded=True
            ):

                detail_col1, detail_col2 = st.columns(2)

                with detail_col1:

                    st.markdown("#### Patient Information")

                    for field in [
                        "Age",
                        "Sex",
                        "Chest pain type",
                        "BP",
                        "Cholesterol",
                        "FBS over 120",
                        "EKG results",
                        "Max HR"
                    ]:

                        st.write(
                            f"**{field}:** {selected_data[field]}"
                        )

                with detail_col2:

                    st.markdown("#### Assessment Results")

                    for field in [
                        "Exercise angina",
                        "ST depression",
                        "Slope of ST",
                        "Number of vessels fluro",
                        "Thallium",
                        "Prediction",
                        "Absence Probability",
                        "Presence Probability",
                        "Model Confidence"
                    ]:

                        st.write(
                            f"**{field}:** {selected_data[field]}"
                        )

        else:

            st.info(
                "No assessment records match your search or filters."
            )

        st.divider()

        st.caption(
            "Assessment history is stored in the current Streamlit session. "
            "It is not permanent database storage."
        )

    else:

        st.info(
            "No assessment records are available yet. "
            "Generate a prediction to create your first record."
        )

        if st.button("Start Patient Assessment"):

            navigate("Patient Assessment")


# =========================================================
# MEDICAL DISCLAIMER
# =========================================================

st.divider()

st.warning("""
**Medical Disclaimer**

PulseIQ is an educational machine learning project.
Its predictions are based on patterns learned from a dataset.
It is not a medical diagnostic system, does not provide clinically
validated risk estimates, and must not be used to make treatment
decisions. Always consult a qualified healthcare professional
for medical advice.
""")

show_footer()
