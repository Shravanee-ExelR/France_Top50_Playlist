# Import Library
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings("ignore")

# Page Configuration
st.set_page_config(
    page_title="France Top 50 Playlist Dashboard",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)
import base64

def get_base64(image_file):
    with open(image_file, "rb") as f:
        return base64.b64encode(f.read()).decode()

img = get_base64("France_Concert.jpg")

st.markdown(f"""
<div style="
background-image:url('data:image/jpg;base64,{img}');
background-size:cover;
background-position:center;
height:280px;
border-radius:22px;
display:flex;
align-items:center;
justify-content:center;
box-shadow:0 0 30px rgba(160,20,60,0.45);
margin-bottom:25px;
">

<div style="
background:rgba(0,0,0,0.55);
width:100%;
height:100%;
border-radius:22px;
display:flex;
flex-direction:column;
justify-content:center;
align-items:center;
text-align:center;
backdrop-filter:blur(1px);
">

<h1 style="
width:100%;
text-align:center;
font-size:56px;
font-weight:900;
color:white;
margin:0;
font-family:'Trebuchet MS', sans-serif;
letter-spacing:2px;
text-shadow:4px 4px 10px rgba(0,0,0,0.8);
">
🎵 France Top 50 Playlist Analytics Dashboard
</h1>

</div>
</div>
""", unsafe_allow_html=True)

# Custom CSS (FIRST)
st.markdown("""
<style>

/* Main App Background */
.stApp{
    background: linear-gradient(135deg,#0b0b0b,#25000d,#4b0018);
    color: white;
}

/* Sidebar */
section[data-testid="stSidebar"]{
    background: #170006;
}

/* Titles */
h1, h2, h3{
    color:#ffffff;
    font-weight:bold;
}

/* Metric Cards */
div[data-testid="metric-container"]{
    background:#111111;
    border:1px solid #d6336c;
    border-radius:15px;
    padding:15px;
    box-shadow:0 0 20px rgba(214,51,108,0.35);
}

/* Metric Labels */
div[data-testid="metric-container"] label{
    color:white !important;
}

/* Metric Values */
div[data-testid="metric-container"] div{
    color:#ffd6e7 !important;
    font-weight:bold;
}

/* Charts */
div[data-testid="stPlotlyChart"]{
    background: rgba(255,255,255,0.05);
    border-radius:15px;
    padding:10px;
}

/* Dataframe */
div[data-testid="stDataFrame"]{
    background: rgba(255,255,255,0.05);
    border-radius:15px;
}

/* Buttons */
.stButton>button{
    background:#a3001e;
    color:white;
}

.stButton>button:hover{
    background:#cf1135;
}

</style>
""", unsafe_allow_html=True)

# Load Dataset
df = pd.read_csv("Atlantic_France.csv")

# Convert date column
df["date"] = pd.to_datetime(df["date"])

# Create duration in minutes
df["duration_min"] = df["duration_ms"] / 60000
st.sidebar.header("🎵 Filters")

# Date Range Selector
min_date = df["date"].min()
max_date = df["date"].max()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Filter dataframe
if len(date_range) == 2:
    start_date, end_date = date_range
    df = df[
        (df["date"] >= pd.to_datetime(start_date)) &
        (df["date"] <= pd.to_datetime(end_date))
    ]

# Rank Tier
rank_tier = st.sidebar.selectbox(
    "Rank Tier",
    ["Top 10","Top 25","Top 50"]
)

if rank_tier=="Top 10":
    df=df[df["position"]<=10]

elif rank_tier=="Top 25":
    df=df[df["position"]<=25]

# Explicit Toggle
explicit_filter = st.sidebar.selectbox(
    "Explicit Content",
    ["All","Explicit","Clean"]
)

if explicit_filter=="Explicit":
    df=df[df["is_explicit"]==1]

elif explicit_filter=="Clean":
    df=df[df["is_explicit"]==0]

# Album Type
album_filter = st.sidebar.multiselect(
    "Album Type",
    options=df["album_type"].unique(),
    default=df["album_type"].unique()
)

df=df[df["album_type"].isin(album_filter)]

# KPI Metrics Summary Section
st.markdown("""
<style>
.summary-kpi{
    background:#0D1B2A;
    padding:20px;
    border-radius:12px;
    margin-bottom:20px;
    box-shadow:0px 4px 10px rgba(0,0,0,0.15);
}
div[data-testid="stMetricLabel"]{
    font-size:15px;
    font-weight:bold;
}
div[data-testid="stMetricValue"]{
    font-size:26px;
    font-weight:700;
}
</style>
""", unsafe_allow_html=True)


# ---------- Row 1 ----------
col1, col2,col3 =st.columns(3)

# Explicit Content Share
explicit_share = df["is_explicit"].mean()*100
col1.metric("Explicit Content Share", f"{explicit_share:.1f}%")

# Clean Content Ratio
clean_share = (1-df["is_explicit"].mean())*100
col2.metric("Clean Content Ratio", f"{clean_share:.1f}%")

# Single vs Album Ratio
single_count = (df["album_type"].str.lower()=="single").sum()
album_count = (df["album_type"].str.lower()=="album").sum()

ratio = single_count/album_count if album_count!=0 else single_count

col3.metric("Single vs Album Ratio", f"{ratio:.2f}")

st.markdown("</div>", unsafe_allow_html=True)

# ---------- Row 2 ----------

st.markdown('<div class="summary-kpi">', unsafe_allow_html=True)

col4,col5,col6 = st.columns(3)

# Average Song Duration
df["duration_min"] = df["duration_ms"]/60000

avg_duration = df["duration_min"].mean()

col4.metric("Average Song Duration", f"{avg_duration:.2f} min")

# Album Size Impact Index
album_size_index = df["total_tracks"].mean()

col5.metric("Album Size Impact", f"{album_size_index:.1f} Tracks")

# Content Acceptance Score
acceptance_score = df["popularity"].mean()

col6.metric("Content Acceptance Score", f"{acceptance_score:.1f}")

#VISUALIZATIONS

#1. Explicit vs Clean Content
st.markdown("---")
st.subheader("Explicit vs Clean Content")

content = (
    df["is_explicit"]
    .replace({0: "Clean", 1: "Explicit", False: "Clean", True: "Explicit"})
    .value_counts()
    .reset_index()
)

content.columns = ["Content", "Count"]

fig = px.pie(
    content,
    names="Content",
    values="Count",
    hole=0.45,
    color="Content",
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white"
)

st.plotly_chart(fig, use_container_width=True, key="pie1")

#2. Album Format Distribution
st.markdown("---")
st.subheader("Album Format Distribution")

album = df["album_type"].value_counts().reset_index()
album.columns = ["Album Type", "Tracks"]

fig = px.bar(
    album,
    x="Album Type",
    y="Tracks",
    color="Album Type",
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white"
)

st.plotly_chart(fig, use_container_width=True, key="bar1")

#3. Song Duration Distribution
st.markdown("---")
st.subheader("Song Duration Distribution")

fig = px.histogram(
    df,
    x="duration_min",
    nbins=20,
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white",
    xaxis_title="Duration (Minutes)",
    yaxis_title="Number of Songs"
)

st.plotly_chart(fig, use_container_width=True, key="hist1")

#4. Rank-wise Explicit Distribution
st.markdown("---")
st.subheader("Rank-wise Explicit Distribution")

fig = px.histogram(
    df,
    x="position",
    color="is_explicit",
    barmode="group",
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white",
    xaxis_title="Playlist Rank",
    yaxis_title="Songs"
)

st.plotly_chart(fig, use_container_width=True, key="hist2")

#5. Popularity by Album Type
st.markdown("---")
st.subheader("Popularity by Album Type")

fig = px.box(
    df,
    x="album_type",
    y="popularity",
    color="album_type",
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white",
    xaxis_title="Album Type",
    yaxis_title="Popularity"
)

st.plotly_chart(fig, use_container_width=True, key="box1")

#6. Album Size Distribution
st.markdown("---")
st.subheader("Album Size Distribution")

fig = px.histogram(
    df,
    x="total_tracks",
    nbins=20,
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white",
    xaxis_title="Total Tracks in Album",
    yaxis_title="Frequency"
)

st.plotly_chart(fig, use_container_width=True, key="hist3")

#7. Album Size vs Popularity
st.markdown("---")
st.subheader("Album Size vs Popularity")

fig = px.scatter(
    df,
    x="total_tracks",
    y="popularity",
    color="album_type",
    size="duration_min",
)

fig.update_layout(
    paper_bgcolor="#111111",
    plot_bgcolor="#111111",
    font_color="white",
    xaxis_title="Album Size",
    yaxis_title="Popularity"
)

st.plotly_chart(fig, use_container_width=True, key="scatter1")

st.subheader("Content Compliance Summary")

total=len(df)

explicit=(df["is_explicit"]==1).sum()

clean=(df["is_explicit"]==0).sum()

st.success(f"""
Total Songs : {total}

Explicit Songs : {explicit}

Clean Songs : {clean}

Compliance Rate : {(clean/total)*100:.1f}%
""")

summary=pd.DataFrame({

"Metric":[
"Average Popularity",
"Average Duration",
"Explicit %",
"Average Album Size"
],

"Value":[

df["popularity"].mean(),

df["duration_min"].mean(),

df["is_explicit"].mean()*100,

df["total_tracks"].mean()

]

})

st.subheader("Preferred Content Profile")

st.dataframe(summary,use_container_width=True)
