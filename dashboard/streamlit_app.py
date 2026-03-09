import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# PAGE CONFIG

st.set_page_config(
    page_title="Smart Farming Dashboard",
    layout="wide"
)

# LOAD DATA

@st.cache_data
def load_data():
    data_path = Path(__file__).resolve().parents[1] / "data/raw/Smart_Farming_Crop_Yield_2024.csv"
    df = pd.read_csv(data_path)
    return df

df = load_data()

# TITLE

st.title("🌱 Smart Farming Sensor Dashboard")
st.markdown("Monitoring kondisi pertanian berdasarkan data sensor IoT")

st.divider()

# SIDEBAR FILTER

st.sidebar.header("Filter Data")

crop_type = st.sidebar.multiselect(
    "Crop Type",
    options=df["crop_type"].unique(),
    default=df["crop_type"].unique()
)

soil_range = st.sidebar.slider(
    "Soil Moisture Range",
    float(df["soil_moisture_%"].min()),
    float(df["soil_moisture_%"].max()),
    (float(df["soil_moisture_%"].min()), float(df["soil_moisture_%"].max()))
)

temp_range = st.sidebar.slider(
    "Temperature Range",
    float(df["temperature_C"].min()),
    float(df["temperature_C"].max()),
    (float(df["temperature_C"].min()), float(df["temperature_C"].max()))
)

# FILTER DATA

filtered_df = df[
    (df["crop_type"].isin(crop_type)) &
    (df["soil_moisture_%"].between(*soil_range)) &
    (df["temperature_C"].between(*temp_range))
]

# METRICS

st.subheader("📊 Key Metrics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", len(filtered_df))
col2.metric("Average Yield", round(filtered_df["yield_kg_per_hectare"].mean(),2))
col3.metric("Avg Soil Moisture", round(filtered_df["soil_moisture_%"].mean(),2))
col4.metric("Avg Temperature", round(filtered_df["temperature_C"].mean(),2))

# CHARTS

st.subheader("📈 Sensor Analysis")

col1, col2 = st.columns(2)

with col1:
    fig1 = px.scatter(
        filtered_df,
        x="soil_moisture_%",
        y="yield_kg_per_hectare",
        color="crop_type",
        title="Soil Moisture vs Crop Yield"
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    fig2 = px.scatter(
        filtered_df,
        x="rainfall_mm",
        y="yield_kg_per_hectare",
        color="crop_type",
        title="Rainfall vs Crop Yield"
    )
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("🧠 Sensor Correlation Analysis")

numeric_cols = [
    "soil_moisture_%",
    "temperature_C",
    "rainfall_mm",
    "NDVI_index",
    "yield_kg_per_hectare"
]

corr = filtered_df[numeric_cols].corr()

fig5 = px.imshow(
    corr,
    text_auto=True,
    aspect="auto",
    title="Sensor Correlation Heatmap"
)

st.plotly_chart(fig5, use_container_width=True)

# CROP PERFORMANCE

st.subheader("🌾 Crop Performance")

col1, col2 = st.columns(2)

with col1:
    fig3 = px.box(
        filtered_df,
        x="crop_type",
        y="yield_kg_per_hectare",
        title="Yield Distribution by Crop Type"
    )
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    fig4 = px.histogram(
        filtered_df,
        x="crop_disease_status",
        title="Crop Disease Status Distribution"
    )
    st.plotly_chart(fig4, use_container_width=True)

st.subheader("🌽 Crop Yield Comparison")

avg_yield = filtered_df.groupby("crop_type")["yield_kg_per_hectare"].mean().reset_index()

fig6 = px.bar(
    avg_yield,
    x="crop_type",
    y="yield_kg_per_hectare",
    color="crop_type",
    title="Average Yield by Crop Type"
)

st.plotly_chart(fig6, use_container_width=True)

# DATA TABLE

st.subheader("📄 Filtered Dataset")

st.dataframe(filtered_df, use_container_width=True)

st.subheader("🤖 Smart Insights")

top_crop = avg_yield.sort_values(
    "yield_kg_per_hectare",
    ascending=False
).iloc[0]

st.info(f"""
📊 **Insight Otomatis**

• Crop dengan rata-rata yield tertinggi adalah **{top_crop['crop_type']}**

• Rata-rata yield: **{round(top_crop['yield_kg_per_hectare'],2)} kg/hectare**

• NDVI index yang lebih tinggi cenderung berhubungan dengan kesehatan tanaman yang lebih baik.

• Soil moisture yang stabil membantu meningkatkan produktivitas tanaman.
""")