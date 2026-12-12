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

# Load and clean the dataset

@st.cache_data
def load_data(file_path, is_raw=False):

    # Read the CSV file
    data = pd.read_csv(file_path)

    # Clean column names
    data.columns = data.columns.str.strip()

    # Remove extra spaces from text values
    for column in data.select_dtypes(include="object").columns:
        data[column] = data[column].str.strip()

    # Check required columns
    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Standardise gender values
    data["Gender"] = data["Gender"].str.title()

    # Standardise hypertension values
    data["Hypertension"] = (
        data["Hypertension"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({
            "yes": "Yes",
            "no": "No",
            "1": "Yes",
            "0": "No"
        })
    )

    # Keep valid hypertension records
    data = data[
        data["Hypertension"].isin(["Yes", "No"])
    ].copy()

    # Handle missing values in the original dataset
    if is_raw:

        data["Alcohol_Consumption"] = (
            data["Alcohol_Consumption"].fillna("Unknown")
        )

        data["Sleep_Hours"] = pd.to_numeric(
            data["Sleep_Hours"],
            errors="coerce"
        )

        data["Sleep_Hours"] = data["Sleep_Hours"].fillna(
            data["Sleep_Hours"].median()
        )

        # Remove rows with missing salt and stress values
        data = data.dropna(
            subset=["Salt_Intake", "Stress_Level"]
        ).copy()

        # Fill remaining numeric missing values with the median
        numeric_columns = [
            "Waist_Circumference_cm",
            "Creatinine_mg_dL",
            "Fasting_Glucose_mg_dL",
            "Cholesterol_mg_dL"
        ]

        for column in numeric_columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )

            data[column] = data[column].fillna(
                data[column].median()
            )

    return data


# Prepare dataset columns

def prepare_data(data):

    # Convert numerical columns
    numeric_columns = [
        "Age",
        "BMI",
        "Sleep_Hours",
        "Waist_Circumference_cm",
        "Creatinine_mg_dL",
        "Fasting_Glucose_mg_dL",
        "Cholesterol_mg_dL"
    ]

    for column in numeric_columns:
        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Create age groups
    data["Age_Group"] = pd.cut(
        data["Age"],
        bins=[18, 30, 40, 50, 60, 70, np.inf],
        labels=AGE_ORDER,
        right=False
    )

    # Create BMI categories
    data["BMI_Category"] = pd.cut(
        data["BMI"],
        bins=[-np.inf, 18.5, 25, 30, np.inf],
        labels=BMI_ORDER,
        right=False
    )

    return data

# Select the dataset

if DATA_PATH.exists():
    selected_file = DATA_PATH
    is_raw = False

elif RAW_DATA_PATH.exists():
    selected_file = RAW_DATA_PATH
    is_raw = True

else:
    st.error("Dataset not found. Please check your data folder.")
    st.stop()


# Load and prepare the data

try:
    df = load_data(selected_file, is_raw)
    df = prepare_data(df)

except Exception as error:
    st.error(f"Unable to load the dataset: {error}")
    st.stop()


# Check the total number of records

if len(df) != EXPECTED_ROWS:
    st.error(
        f"Expected {EXPECTED_ROWS} rows, but found {len(df)} rows."
    )
    st.stop()


# Check hypertension counts

actual_status = df["Hypertension"].value_counts().to_dict()

if actual_status != EXPECTED_STATUS:
    st.error("Hypertension counts do not match the expected values.")
    st.write("Actual counts:", actual_status)
    st.stop()

# Check gender counts

actual_gender = pd.crosstab(
    df["Gender"],
    df["Hypertension"]
).to_dict(orient="index")

for gender, expected_counts in EXPECTED_GENDER.items():
    actual_counts = actual_gender.get(gender, {})

    for status, expected_count in expected_counts.items():
        if actual_counts.get(status, 0) != expected_count:
            st.error(
                f"Gender validation failed: {gender} - {status}"
            )
            st.stop()

# Calculate hypertension rate

def calculate_rate(data, group_column):

    result = (
        data.groupby(group_column, observed=False)["Hypertension"]
        .apply(lambda values: (values == "Yes").mean() * 100)
        .reset_index(name="Hypertension Rate")
    )

    return result


# Apply chart styling

def style_chart(fig, title):

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=420,
        margin=dict(l=30, r=30, t=60, b=30),
        font=dict(color=DARK)
    )

    return fig


# Display metric cards

def show_metric(label, value):

    st.metric(
        label=label,
        value=value
    )


# Apply dashboard filters

def apply_filters(data, filters, exclude_status=False):

    filtered_data = data.copy()

    for column, selected_values in filters.items():

        if column == "Hypertension" and exclude_status:
            continue

        if selected_values and "All" not in selected_values:
            filtered_data = filtered_data[
                filtered_data[column].astype(str).isin(selected_values)
            ]

    return filtered_data

