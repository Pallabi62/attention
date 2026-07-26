import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="Attention Analytics Dashboard",
    page_icon="👁️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for classical, professional look
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    h1, h2, h3 {
        color: #2c3e50;
        font-family: 'Georgia', serif;
        text-align: center;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
        border-top: 4px solid #e74c3c;
    }
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        color: #2c3e50;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 1rem;
        color: #7f8c8d;
        font-weight: bold;
    }
    hr {
        border-top: 2px solid #bdc3c7;
    }
</style>
""", unsafe_allow_html=True)

# Title and Subtitle
st.markdown("<h1>AI-BASED HUMAN ATTENTION ANALYTICS</h1>", unsafe_allow_html=True)
st.markdown("<h3>Eye-Gaze & Context-Aware Attention Prediction Dashboard</h3>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

import os

# Load data
@st.cache_data
def load_data():
    # Attempt to load from relative path in repo, fallback to uploader if not present
    data_path = './report_ai/analytics_data_2026-07-26.csv'
    if os.path.exists(data_path):
        df = pd.read_csv(data_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    else:
        return None

df = load_data()

if df is None:
    st.warning("Data file not found at `./report_ai/analytics_data_2026-07-26.csv`.")
    uploaded_file = st.file_uploader("Please upload your analytics data CSV file:", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    else:
        st.stop()

# Calculate metrics
total_records = len(df)
avg_attention_score = df['attention_score'].mean()
if pd.isna(avg_attention_score):
    avg_attention_score = 0.0

attention_percentage = avg_attention_score * 100

# Top metrics row
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(label="TOTAL OBSERVATIONS", value=f"{total_records:,}")

with col2:
    st.metric(label="AVG. ATTENTION SCORE", value=f"{avg_attention_score:.2f}")

with col3:
    st.metric(label="ATTENTION PERCENTAGE", value=f"{attention_percentage:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

# Main Dashboard Content
col_left, col_right = st.columns(2)

with col_left:
    # Time Series of Attention Score
    st.markdown("<h3>Attention Trend Over Time</h3>", unsafe_allow_html=True)
    df_sorted = df.sort_values('timestamp')
    fig_time = px.line(
        df_sorted,
        x='timestamp',
        y='attention_score',
        labels={'timestamp': 'Time', 'attention_score': 'Attention Score'},
        color_discrete_sequence=['#2980b9']
    )
    fig_time.update_layout(plot_bgcolor='white', paper_bgcolor='white', margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_time, use_container_width=True)

    # Head Pose Distribution
    st.markdown("<h3>Head Pose Distribution</h3>", unsafe_allow_html=True)
    head_pose_counts = df['head_pose'].value_counts().reset_index()
    head_pose_counts.columns = ['Head Pose', 'Count']
    fig_pie = px.pie(
        head_pose_counts,
        names='Head Pose',
        values='Count',
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_pie.update_layout(margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_pie, use_container_width=True)

with col_right:
    # Gaze Scatter Plot
    st.markdown("<h3>Gaze Distribution (X vs Y)</h3>", unsafe_allow_html=True)
    fig_scatter = px.scatter(
        df,
        x='gaze_x',
        y='gaze_y',
        color='attention_score',
        color_continuous_scale='Viridis',
        labels={'gaze_x': 'Gaze X', 'gaze_y': 'Gaze Y'}
    )
    fig_scatter.update_layout(plot_bgcolor='white', paper_bgcolor='white', margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_scatter, use_container_width=True)

    # Distraction Types
    st.markdown("<h3>Distraction Analysis</h3>", unsafe_allow_html=True)
    distraction_counts = df['distraction'].value_counts().reset_index()
    distraction_counts.columns = ['Distraction', 'Count']
    fig_bar = px.bar(
        distraction_counts,
        x='Distraction',
        y='Count',
        color='Distraction',
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig_bar.update_layout(plot_bgcolor='white', paper_bgcolor='white', margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig_bar, use_container_width=True)
