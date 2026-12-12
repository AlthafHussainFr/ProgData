# Import libraries

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path


# Configure the dashboard page

st.set_page_config(
    page_title="Hypertension Analytics",
    layout="wide"
)

# Dashboard colour settings

DARK = "#202124"
BLUE = "#9CC7E8"
TEAL = "#A7D8CF"
ORANGE = "#F2B880"
WHITE = "#FFFFFF"

STATUS_COLOURS = {
    "Yes": ORANGE,
    "No": BLUE
}


# Category order

AGE_ORDER = [
    "18–29",
    "30–39",
    "40–49",
    "50–59",
    "60–69",
    "70+"
]

BMI_ORDER = [
    "Underweight",
    "Normal Weight",
    "Overweight",
    "Obesity"
]

# Dataset file locations

DATA_PATH = Path("data/hypertension_cleaned.csv")
RAW_DATA_PATH = Path("data/hypertension_dataset_5000.csv")


# Required dataset columns

REQUIRED_COLUMNS = [
    "Age",
    "Gender",
    "BMI",
    "Hypertension",
    "Physical_Activity",
    "Smoking_Status",
    "Alcohol_Consumption",
    "Sleep_Hours",
    "Family_History_HTN",
    "Salt_Intake",
    "Stress_Level",
    "Waist_Circumference_cm",
    "Creatinine_mg_dL",
    "Fasting_Glucose_mg_dL",
    "Cholesterol_mg_dL"
]

# Expected hypertension counts

EXPECTED_STATUS = {
    "No": 3157,
    "Yes": 1692
}


# Expected gender and hypertension counts

EXPECTED_GENDER = {
    "Male": {
        "No": 1328,
        "Yes": 1018
    },
    "Female": {
        "No": 1829,
        "Yes": 674
    }
}


#Expected total number of rows

EXPECTED_ROWS = 4849

# Dashboard styling

st.markdown("""
<style>

/* Main dashboard background */
.stApp {
    background-color: #FFFFFF;
}

/* Main page heading */
h1 {
    color: #202124;
    font-weight: 700;
}

/* Section headings */
h2, h3 {
    color: #202124;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #F5F8FA;
    border: 1px solid #E1E6EB;
    padding: 16px;
    border-radius: 10px;
}

/* Navigation buttons */
div.stButton > button {
    width: 100%;
    height: 64px;
    min-height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    white-space: normal;
    padding: 10px 14px;
    background-color: #FFFFFF;
    color: #202124;
    border: 1px solid #BFC6CE;
    border-radius: 10px;
    font-weight: 650;
    line-height: 1.3;
}

/* Navigation button hover */
div.stButton > button:hover {
    background-color: #F1F6FA;
    border-color: #6F9FBE;
}

/* Selected navigation button */
div.stButton > button[kind="primary"] {
    background-color: #EAF2F8;
    border: 2px solid #6F9FBE;
}

/* Dashboard footer */
.dashboard-footer {
    text-align: center;
    color: #777777;
    padding: 20px;
    font-size: 13px;
}

</style>
""")

