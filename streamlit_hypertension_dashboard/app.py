
# 1. Import libraries
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path


# 2. Page settings
st.set_page_config(
    page_title="Hypertension Analytics",
    layout="wide"
)


# 3. Colours and categories
DARK = "#202124"
BLUE = "#9CC7E8"
TEAL = "#A7D8CF"
ORANGE = "#F2B880"
WHITE = "#FFFFFF"

STATUS_COLOURS = {"Yes": ORANGE, "No": BLUE}

AGE_ORDER = ["18–29", "30–39", "40–49", "50–59", "60–69", "70+"]

BMI_ORDER = [
    "Underweight",
    "Normal Weight",
    "Overweight",
    "Obesity"
]

PAGES = [
    "Overview",
    "Population Profile",
    "Health Indicators",
    "Lifestyle Insights",
    "Risk Patterns",
    "Dataset Information"
]


# 4. Dataset settings
DATA_PATH = Path("data/hypertension_cleaned.csv")
RAW_DATA_PATH = Path("data/hypertension_dataset_5000.csv")

REQUIRED_COLUMNS = [
    "Age", "Gender", "BMI", "Hypertension",
    "Physical_Activity", "Smoking_Status",
    "Alcohol_Consumption", "Sleep_Hours",
    "Family_History_HTN", "Salt_Intake",
    "Stress_Level", "Waist_Circumference_cm",
    "Creatinine_mg_dL", "Fasting_Glucose_mg_dL",
    "Cholesterol_mg_dL"
]

EXPECTED_STATUS = {
    "No": 3157,
    "Yes": 1692
}

EXPECTED_GENDER = {
    "Male": {"No": 1328, "Yes": 1018},
    "Female": {"No": 1829, "Yes": 674}
}


# 5. Dashboard design
st.markdown("""
<style>
:root {
    color-scheme: light;
}

html, body, .stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: #FFFFFF !important;
    color: #202124 !important;
}

.block-container {
    max-width: 1500px;
    padding-top: 1.3rem;
    padding-bottom: 2rem;
}

h1, h2, h3, h4, p, label {
    color: #202124;
}

.dashboard-header {
    background: #FFFFFF;
    border: 1px solid #D5D9DE;
    border-left: 5px solid #8DB9D8;
    padding: 24px 28px;
    border-radius: 12px;
    margin-bottom: 20px;
}

.dashboard-header h1 {
    color: #202124;
    margin: 0;
    font-size: 30px;
}

.dashboard-header p {
    color: #333333;
    margin-top: 8px;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #D5D9DE;
    border-radius: 12px;
    padding: 19px;
    min-height: 112px;
}

.metric-label {
    font-size: 13px;
    font-weight: 650;
}

.metric-value {
    font-size: 28px;
    font-weight: 750;
    margin-top: 8px;
}

.metric-note {
    color: #4B5563;
    font-size: 11px;
    margin-top: 4px;
}

.section-title {
    font-size: 21px;
    font-weight: 750;
    margin: 15px 0 5px;
}

div.stButton > button {
    width: 100%;
    height: 64px !important;
    min-height: 64px !important;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    white-space: normal;
    padding: 10px 14px;
    background: #FFFFFF !important;
    color: #202124 !important;
    border: 1px solid #BFC6CE !important;
    border-radius: 10px;
    font-weight: 650;
    box-shadow: none !important;
    line-height: 1.3;
}

div.stButton > button:hover {
    background: #F1F6FA !important;
    border-color: #6F9FBE !important;
}

div.stButton > button[kind="primary"] {
    background: #EAF2F8 !important;
    border: 2px solid #6F9FBE !important;
}

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFFFF !important;
    border: 1px solid #D5D9DE;
    border-radius: 9px;
}

input, textarea {
    background: #FFFFFF !important;
    color: #202124 !important;
}

div.stDownloadButton > button {
    background: #FFFFFF !important;
    color: #202124 !important;
    border: 1px solid #8A949E !important;
    border-radius: 9px;
}

div[data-testid="stPlotlyChart"] {
    background: #FFFFFF !important;
    border: 1px solid #D5D9DE;
    border-radius: 12px;
    padding: 6px;
}

.dashboard-footer {
    text-align: center;
    color: #333333;
    padding: 18px;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)


# 6. Load and prepare the dataset
@st.cache_data
def load_data(file_path):

    data = pd.read_csv(file_path)
    data.columns = data.columns.str.strip()

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing columns: " + ", ".join(missing_columns)
        )

    text_columns = data.select_dtypes(
        include=["object", "category", "string"]
    ).columns

    for column in text_columns:
        data[column] = data[column].astype("string").str.strip()

    data["Gender"] = data["Gender"].str.title()

    data["Hypertension"] = (
        data["Hypertension"]
        .astype("string")
        .str.lower()
        .map({
            "yes": "Yes",
            "no": "No",
            "1": "Yes",
            "0": "No"
        })
    )

    data = data[data["Hypertension"].isin(["Yes", "No"])].copy()

    # Handle missing values in the raw dataset
    if Path(file_path).name == RAW_DATA_PATH.name:

        data["Alcohol_Consumption"] = (
            data["Alcohol_Consumption"].fillna("Unknown")
        )

        data["Sleep_Hours"] = pd.to_numeric(
            data["Sleep_Hours"], errors="coerce"
        )

        data["Sleep_Hours"] = data["Sleep_Hours"].fillna(
            data["Sleep_Hours"].median()
        )

        data = data.dropna(
            subset=["Salt_Intake", "Stress_Level"]
        ).copy()

        columns_to_fill = [
            "Waist_Circumference_cm",
            "Creatinine_mg_dL",
            "Fasting_Glucose_mg_dL",
            "Cholesterol_mg_dL"
        ]

        for column in columns_to_fill:
            data[column] = pd.to_numeric(
                data[column], errors="coerce"
            )

            data[column] = data[column].fillna(
                data[column].median()
            )

    # Convert columns into numbers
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
            data[column], errors="coerce"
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

    # Check dataset records
    status_counts = (
        data["Hypertension"]
        .value_counts()
        .reindex(["No", "Yes"], fill_value=0)
        .to_dict()
    )

    gender_table = pd.crosstab(
        data["Gender"], data["Hypertension"]
    ).reindex(
        index=["Male", "Female"],
        columns=["No", "Yes"],
        fill_value=0
    )

    gender_counts = {
        gender: {
            "No": int(gender_table.loc[gender, "No"]),
            "Yes": int(gender_table.loc[gender, "Yes"])
        }
        for gender in ["Male", "Female"]
    }

    if (
        len(data) != 4849
        or status_counts != EXPECTED_STATUS
        or gender_counts != EXPECTED_GENDER
    ):
        raise ValueError(
            "Dataset verification failed. "
            "Please check the correct cleaned CSV file."
        )

    return data


# Select the dataset
if DATA_PATH.is_file():
    selected_data_path = DATA_PATH

elif RAW_DATA_PATH.is_file():
    selected_data_path = RAW_DATA_PATH

else:
    st.error(
        "Dataset not found. Add the CSV file inside the data folder."
    )
    st.stop()


try:
    df = load_data(str(selected_data_path))

except Exception as error:
    st.error(f"Could not load dataset: {error}")
    st.stop()


# 7. Reusable functions
def calculate_rate(data, column):

    result = data.dropna(subset=[column])

    result = result.groupby(
        column, observed=True
    )["Hypertension"].apply(
        lambda values: (values == "Yes").mean() * 100
    )

    return result.reset_index(name="Hypertension Rate")


def style_chart(figure, height=410):

    figure.update_layout(
        template="plotly_white",
        height=height,
        font=dict(family="Arial", color=DARK, size=12),
        title=dict(font=dict(size=17, color=DARK), x=0.03),
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        margin=dict(l=45, r=30, t=65, b=45)
    )

    figure.update_xaxes(showgrid=False, color=DARK)
    figure.update_yaxes(gridcolor="#E6E8EB", color=DARK)

    return figure


def show_metric(label, value, note=""):

    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def add_heatmap_labels(figure, matrix):

    for row in matrix.index:
        for column in matrix.columns:

            value = matrix.loc[row, column]

            if pd.notna(value):
                figure.add_annotation(
                    x=column,
                    y=row,
                    text=f"{value:.1f}%",
                    showarrow=False,
                    font=dict(color=DARK, size=12)
                )

    return figure


def apply_filters(data, selections, exclude_status=False):

    result = data.copy()

    for column, values in selections.items():

        if values and not (
            exclude_status and column == "Hypertension"
        ):
            result = result[
                result[column].astype(str).isin(values)
            ]

    return result


# 8. Dashboard header
st.markdown(
    """
    <div class="dashboard-header">
        <h1>Hypertension Risk Analysis</h1>
        <p>Interactive demographic, health and lifestyle analytics dashboard</p>
    </div>
    """,
    unsafe_allow_html=True
)


# 9. Page navigation
if "page" not in st.session_state:
    st.session_state.page = "Overview"

for row_start in (0, 3):

    columns = st.columns(3, gap="medium")

    for offset, column in enumerate(columns):

        page_index = row_start + offset
        page_name = PAGES[page_index]

        with column:

            if st.button(
                page_name,
                key=f"navigation_{page_index}",
                type=(
                    "primary"
                    if st.session_state.page == page_name
                    else "secondary"
                ),
                use_container_width=True
            ):
                st.session_state.page = page_name
                st.rerun()

current_page = st.session_state.page


# 10. Dashboard filters
with st.expander("Dashboard Filters"):

    row_one = st.columns(3)

    with row_one[0]:
        selected_gender = st.multiselect(
            "Gender",
            sorted(df["Gender"].dropna().astype(str).unique())
        )

    with row_one[1]:
        selected_age = st.multiselect(
            "Age Group", AGE_ORDER
        )

    with row_one[2]:
        selected_status = st.multiselect(
            "Hypertension Status", ["Yes", "No"]
        )

    row_two = st.columns(3)

    with row_two[0]:
        selected_activity = st.multiselect(
            "Physical Activity",
            sorted(df["Physical_Activity"].dropna().astype(str).unique())
        )

    with row_two[1]:
        selected_smoking = st.multiselect(
            "Smoking Status",
            sorted(df["Smoking_Status"].dropna().astype(str).unique())
        )

    with row_two[2]:
        selected_family = st.multiselect(
            "Family History",
            sorted(df["Family_History_HTN"].dropna().astype(str).unique())
        )

    row_three = st.columns(2)

    with row_three[0]:
        selected_alcohol = st.multiselect(
            "Alcohol Consumption",
            sorted(df["Alcohol_Consumption"].dropna().astype(str).unique())
        )

    with row_three[1]:
        selected_bmi = st.multiselect(
            "BMI Category", BMI_ORDER
        )


FILTERS = {
    "Gender": selected_gender,
    "Age_Group": selected_age,
    "Hypertension": selected_status,
    "Physical_Activity": selected_activity,
    "Smoking_Status": selected_smoking,
    "Family_History_HTN": selected_family,
    "Alcohol_Consumption": selected_alcohol,
    "BMI_Category": selected_bmi
}

filtered = apply_filters(df, FILTERS)

rate_data = apply_filters(
    df, FILTERS, exclude_status=True
)

if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()

st.caption(f"Showing {len(filtered):,} of {len(df):,} records")

st.caption(
    "Percentage comparisons include both hypertension statuses. "
    "The status filter does not change prevalence calculations."
)
# 11. Overview page
if current_page == "Overview":

    st.markdown(
        '<div class="section-title">Dashboard Overview</div>',
        unsafe_allow_html=True
    )

    total = len(filtered)
    yes_count = int((filtered["Hypertension"] == "Yes").sum())
    no_count = int((filtered["Hypertension"] == "No").sum())
    prevalence = yes_count / total * 100

    columns = st.columns(4)

    metrics = [
        ("Total Participants", f"{total:,}", "Filtered records"),
        ("Hypertension Cases", f"{yes_count:,}", "Status: Yes"),
        ("Without Hypertension", f"{no_count:,}", "Status: No"),
        ("Hypertension Rate", f"{prevalence:.1f}%", "Selected population")
    ]

    for column, metric in zip(columns, metrics):
        with column:
            show_metric(*metric)

    status_counts = (
        filtered["Hypertension"]
        .value_counts()
        .reindex(["Yes", "No"], fill_value=0)
        .rename_axis("Status")
        .reset_index(name="Participants")
    )

    columns = st.columns(2)

    with columns[0]:

        figure = px.pie(
            status_counts,
            names="Status",
            values="Participants",
            hole=0.6,
            color="Status",
            color_discrete_map=STATUS_COLOURS,
            title="Hypertension Distribution"
        )

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    with columns[1]:

        figure = px.bar(
            status_counts,
            x="Status",
            y="Participants",
            color="Status",
            text="Participants",
            color_discrete_map=STATUS_COLOURS,
            title="Participant Count"
        )

        figure.update_traces(textposition="outside")

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    age_rates = calculate_rate(
        rate_data, "Age_Group"
    ).sort_values("Age_Group")

    figure = px.line(
        age_rates,
        x="Age_Group",
        y="Hypertension Rate",
        markers=True,
        color_discrete_sequence=[BLUE],
        title="Hypertension Prevalence Across Age Groups"
    )

    figure.update_traces(
        line=dict(width=4),
        marker=dict(size=10, color=TEAL)
    )

    figure.update_yaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(figure, 440),
        use_container_width=True
    )
# 12. Population profile page
elif current_page == "Population Profile":

    st.markdown(
        '<div class="section-title">Population Profile</div>',
        unsafe_allow_html=True
    )

    columns = st.columns(2)

    age_counts = (
        filtered["Age_Group"]
        .value_counts()
        .reindex(AGE_ORDER, fill_value=0)
        .rename_axis("Age Group")
        .reset_index(name="Participants")
    )

    with columns[0]:

        figure = px.bar(
            age_counts,
            x="Age Group",
            y="Participants",
            text="Participants",
            color_discrete_sequence=[BLUE],
            title="Participants by Age Group"
        )

        figure.update_traces(textposition="outside")

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    gender_counts = (
        filtered["Gender"]
        .value_counts()
        .rename_axis("Gender")
        .reset_index(name="Participants")
    )

    with columns[1]:

        figure = px.pie(
            gender_counts,
            names="Gender",
            values="Participants",
            hole=0.55,
            color_discrete_sequence=[BLUE, TEAL],
            title="Gender Distribution"
        )

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    bmi_counts = (
        filtered["BMI_Category"]
        .value_counts()
        .reindex(BMI_ORDER, fill_value=0)
        .rename_axis("BMI Category")
        .reset_index(name="Participants")
    )

    figure = px.bar(
        bmi_counts,
        x="BMI Category",
        y="Participants",
        text="Participants",
        color_discrete_sequence=[BLUE],
        title="BMI Category Distribution"
    )

    figure.update_traces(textposition="outside")

    st.plotly_chart(
        style_chart(figure),
        use_container_width=True
    )

    age_rates = calculate_rate(
        rate_data, "Age_Group"
    ).sort_values("Age_Group")

    figure = px.line(
        age_rates,
        x="Age_Group",
        y="Hypertension Rate",
        markers=True,
        color_discrete_sequence=[TEAL],
        title="Hypertension Rate by Age Group"
    )

    figure.update_yaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(figure),
        use_container_width=True
    )


# 13. Health indicators page
elif current_page == "Health Indicators":

    st.markdown(
        '<div class="section-title">Health Indicators</div>',
        unsafe_allow_html=True
    )

    measurements = [
        "BMI",
        "Waist_Circumference_cm",
        "Creatinine_mg_dL",
        "Fasting_Glucose_mg_dL",
        "Cholesterol_mg_dL",
        "Sleep_Hours"
    ]

    selected_measurement = st.selectbox(
        "Select measurement",
        measurements,
        format_func=lambda value: value.replace("_", " ")
    )

    columns = st.columns(2)

    with columns[0]:

        figure = px.histogram(
            filtered,
            x=selected_measurement,
            color="Hypertension",
            barmode="overlay",
            opacity=0.75,
            color_discrete_map=STATUS_COLOURS,
            title=f"{selected_measurement.replace('_', ' ')} Distribution"
        )

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    with columns[1]:

        figure = px.box(
            filtered,
            x="Hypertension",
            y=selected_measurement,
            color="Hypertension",
            color_discrete_map=STATUS_COLOURS,
            category_orders={"Hypertension": ["No", "Yes"]},
            title=f"{selected_measurement.replace('_', ' ')} by Status"
        )

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    summary = (
        filtered.groupby("Hypertension")[selected_measurement]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .round(2)
        .reset_index()
    )

    st.markdown("### Measurement Summary")

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

    figure = px.scatter(
        filtered,
        x="Waist_Circumference_cm",
        y="BMI",
        color="Hypertension",
        color_discrete_map=STATUS_COLOURS,
        hover_data=["Age", "Gender"],
        title="BMI and Waist Circumference"
    )

    st.plotly_chart(
        style_chart(figure),
        use_container_width=True
    )


# 14. Lifestyle insights page
elif current_page == "Lifestyle Insights":

    st.markdown(
        '<div class="section-title">Lifestyle Insights</div>',
        unsafe_allow_html=True
    )

    lifestyle_factors = [
        "Physical_Activity",
        "Smoking_Status",
        "Alcohol_Consumption",
        "Salt_Intake",
        "Stress_Level"
    ]

    selected_factor = st.selectbox(
        "Select lifestyle factor",
        lifestyle_factors,
        format_func=lambda value: value.replace("_", " ")
    )

    factor_rates = calculate_rate(
        rate_data, selected_factor
    )

    figure = px.bar(
        factor_rates,
        x=selected_factor,
        y="Hypertension Rate",
        text=factor_rates["Hypertension Rate"].map(
            lambda value: f"{value:.1f}%"
        ),
        color_discrete_sequence=[BLUE],
        title=f"Hypertension Rate by {selected_factor.replace('_', ' ')}"
    )

    figure.update_traces(textposition="outside")
    figure.update_yaxes(ticksuffix="%")

    st.plotly_chart(
        style_chart(figure),
        use_container_width=True
    )

    figure = px.box(
        filtered,
        x="Hypertension",
        y="Sleep_Hours",
        color="Hypertension",
        color_discrete_map=STATUS_COLOURS,
        category_orders={"Hypertension": ["No", "Yes"]},
        points="outliers",
        title="Sleep Duration by Hypertension Status"
    )

    figure.update_xaxes(title="Hypertension status")
    figure.update_yaxes(title="Sleep duration (hours)")

    st.plotly_chart(
        style_chart(figure, 440),
        use_container_width=True
    )

    smoking_alcohol = (
        rate_data.groupby(
            ["Smoking_Status", "Alcohol_Consumption"],
            observed=True
        )["Hypertension"]
        .apply(lambda values: (values == "Yes").mean() * 100)
        .unstack()
    )

    if not smoking_alcohol.empty:

        figure = px.imshow(
            smoking_alcohol,
            aspect="auto",
            zmin=0,
            zmax=100,
            color_continuous_scale=[
                "#F7FBFF",
                "#DCEAF4",
                "#A9CDE3",
                "#F2D2B2"
            ],
            labels={
                "x": "Alcohol consumption",
                "y": "Smoking status",
                "color": "Hypertension (%)"
            },
            title="Hypertension Rate by Smoking and Alcohol Patterns"
        )

        figure = add_heatmap_labels(
            figure, smoking_alcohol
        )

        st.plotly_chart(
            style_chart(figure, 450),
            use_container_width=True
        )
# 15. Risk patterns page
elif current_page == "Risk Patterns":

    st.markdown(
        '<div class="section-title">Risk Patterns</div>',
        unsafe_allow_html=True
    )

    columns = st.columns(2)

    family_rates = calculate_rate(
        rate_data, "Family_History_HTN"
    )

    with columns[0]:

        figure = px.bar(
            family_rates,
            x="Family_History_HTN",
            y="Hypertension Rate",
            text=family_rates["Hypertension Rate"].map(
                lambda value: f"{value:.2f}%"
            ),
            color_discrete_sequence=[BLUE],
            title="Hypertension Rate by Family History"
        )

        figure.update_traces(textposition="outside")
        figure.update_yaxes(ticksuffix="%")

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    gender_counts = pd.crosstab(
        rate_data["Gender"],
        rate_data["Hypertension"]
    ).reindex(
        index=["Male", "Female"],
        columns=["No", "Yes"],
        fill_value=0
    )

    gender_summary = gender_counts.copy()

    gender_summary["Total Participants"] = (
        gender_counts["No"] + gender_counts["Yes"]
    )

    gender_summary["Hypertension Rate (%)"] = (
        gender_counts["Yes"]
        / gender_summary["Total Participants"]
        * 100
    ).round(2)

    total_cases = int(gender_counts["Yes"].sum())

    if total_cases:
        gender_summary["Share of Hypertension Cases (%)"] = (
            gender_counts["Yes"] / total_cases * 100
        ).round(2)
    else:
        gender_summary["Share of Hypertension Cases (%)"] = np.nan

    gender_summary = gender_summary.reset_index()

    with columns[1]:

        figure = px.bar(
            gender_summary,
            x="Gender",
            y="Hypertension Rate (%)",
            text=gender_summary["Hypertension Rate (%)"].map(
                lambda value: f"{value:.2f}%"
            ),
            color_discrete_sequence=[BLUE],
            title="Hypertension Rate by Gender"
        )

        figure.update_traces(textposition="outside")
        figure.update_yaxes(ticksuffix="%")

        st.plotly_chart(
            style_chart(figure),
            use_container_width=True
        )

    st.markdown("### Gender Breakdown")

    gender_display = gender_summary[
        [
            "Gender",
            "Total Participants",
            "No",
            "Yes",
            "Hypertension Rate (%)",
            "Share of Hypertension Cases (%)"
        ]
    ].rename(
        columns={
            "No": "Without Hypertension",
            "Yes": "With Hypertension"
        }
    )

    st.dataframe(
        gender_display,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Hypertension rate is calculated within each gender. "
        "Share of cases is calculated from all hypertension cases."
    )

    age_activity = (
        rate_data.groupby(
            ["Age_Group", "Physical_Activity"],
            observed=True
        )["Hypertension"]
        .apply(lambda values: (values == "Yes").mean() * 100)
        .unstack()
    )

    if not age_activity.empty:

        figure = px.imshow(
            age_activity,
            aspect="auto",
            zmin=0,
            zmax=100,
            color_continuous_scale=[
                "#F7FBFF",
                "#DCEAF4",
                "#A9CDE3",
                "#F2D2B2"
            ],
            labels={
                "x": "Physical activity",
                "y": "Age group",
                "color": "Hypertension (%)"
            },
            title="Hypertension Rate by Age and Activity"
        )

        figure = add_heatmap_labels(
            figure, age_activity
        )

        st.plotly_chart(
            style_chart(figure, 450),
            use_container_width=True
        )
# 16. Dataset information page
elif current_page == "Dataset Information":

    st.markdown(
        '<div class="section-title">Explore Your Dataset</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Search, filter, sort and download the records currently displayed."
    )

    data_view = filtered.copy()

    # Search records
    search_text = st.text_input(
        "Search across all columns",
        placeholder="Type a value to search..."
    )

    if search_text:

        search_mask = data_view.astype(str).apply(
            lambda column: column.str.contains(
                search_text,
                case=False,
                na=False,
                regex=False
            )
        ).any(axis=1)

        data_view = data_view[search_mask]

    # Numeric filter
    with st.expander("Numeric filters"):

        numeric_columns = data_view.select_dtypes(
            include=np.number
        ).columns.tolist()

        if numeric_columns and not data_view.empty:

            numeric_column = st.selectbox(
                "Choose numeric variable",
                numeric_columns
            )

            values = data_view[numeric_column].dropna()

            if not values.empty:

                minimum = float(values.min())
                maximum = float(values.max())

                if minimum < maximum:

                    lower, upper = st.slider(
                        f"Select {numeric_column} range",
                        min_value=minimum,
                        max_value=maximum,
                        value=(minimum, maximum)
                    )

                    data_view = data_view[
                        data_view[numeric_column].between(lower, upper)
                    ]

    # Category filter
    with st.expander("Additional category filter"):

        category_columns = data_view.select_dtypes(
            include=["object", "category", "string"]
        ).columns.tolist()

        if category_columns and not data_view.empty:

            category_column = st.selectbox(
                "Choose category variable",
                category_columns
            )

            category_options = sorted(
                data_view[category_column]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_categories = st.multiselect(
                f"Select {category_column} values",
                category_options
            )

            if selected_categories:

                data_view = data_view[
                    data_view[category_column]
                    .astype(str)
                    .isin(selected_categories)
                ]

    st.markdown("### Filtered Records")

    st.caption(f"{len(data_view):,} records displayed")

    # Sort and display records
    if data_view.empty:

        st.info("No records match the current search and filters.")

    else:

        columns = st.columns(2)

        with columns[0]:
            sort_column = st.selectbox(
                "Sort by",
                data_view.columns.tolist()
            )

        with columns[1]:
            sort_order = st.selectbox(
                "Sort order",
                ["Ascending", "Descending"]
            )

        data_view = data_view.sort_values(
            sort_column,
            ascending=(sort_order == "Ascending"),
            na_position="last"
        )

        st.dataframe(
            data_view,
            use_container_width=True,
            hide_index=True,
            height=470
        )

    # Download filtered records
    csv_data = data_view.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Filtered Data (CSV)",
        data=csv_data,
        file_name="hypertension_filtered_data.csv",
        mime="text/csv",
        use_container_width=True
    )

# 17. Dashboard footer
st.markdown("---")

st.markdown(
    """
    <div class="dashboard-footer">
        <b>Hypertension Risk Analysis Dashboard</b><br>
        &copy; 2026 Althaf Hussain. All rights reserved.
    </div>
    """,
    unsafe_allow_html=True
)