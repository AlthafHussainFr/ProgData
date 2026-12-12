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
