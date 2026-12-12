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
