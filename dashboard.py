import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

st.set_page_config(page_title="Server Log Monitor", page_icon="🖥️", layout="wide")

st.markdown("""
    <style>
    div[data-testid="stMetric"] {
        background-color: #1E2530;
        border: 1px solid #2E3848;
        padding: 15px 20px;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# Replace YOUR_MYSQL_PASSWORD before running locally
engine = create_engine('mysql+mysqlconnector://root:2s3k4m5s@localhost:3306/server_logs_db')

@st.cache_data
def load_data(query):
    return pd.read_sql(query, engine)

# --- Sidebar Filter ---
st.sidebar.header("⚙️ Node Filter")
nodes = load_data("SELECT DISTINCT server_node FROM server_logs ORDER BY server_node")['server_node'].tolist()
selected_nodes = st.sidebar.multiselect("Select Server Nodes", options=nodes, default=nodes)

if not selected_nodes:
    st.warning("Select at least one server node from the sidebar.")
    st.stop()

node_filter = "', '".join(selected_nodes)

# --- Header ---
st.title("🖥️ Multi-Threaded Server Log & Latency Monitor")
st.caption("Ingested via Java ExecutorService + JDBC Batch Processing • Stored in MySQL")

# --- Top KPI Metrics ---
kpi_df = load_data(f"""
    SELECT 
        COUNT(*) AS total_logs,
        SUM(CASE WHEN log_level = 'ERROR' THEN 1 ELSE 0 END) AS error_count,
        ROUND(AVG(latency_ms), 1) AS avg_latency,
        COUNT(DISTINCT server_node) AS active_nodes
    FROM server_logs
    WHERE server_node IN ('{node_filter}')
""")

total = int(kpi_df['total_logs'][0])
errors = int(kpi_df['error_count'][0])
latency = float(kpi_df['avg_latency'][0])
active = int(kpi_df['active_nodes'][0])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Aggregated Logs", f"{total:,}", "JDBC Batch Loaded")
c2.metric("Critical Errors (ERROR)", f"{errors:,}", f"{round(100*errors/total, 1)}% Error Rate", delta_color="inverse")
c3.metric("Average Response Latency", f"{latency} ms", "Across Selected Nodes")
c4.metric("Active Server Nodes", f"{active}", "Concurrent Threads")

st.divider()

# --- Charts Row ---
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("Log Severity Distribution (INFO vs WARN vs ERROR)")
    level_df = load_data(f"""
        SELECT log_level, COUNT(*) AS count
        FROM server_logs
        WHERE server_node IN ('{node_filter}')
        GROUP BY log_level
    """)
    fig_pie = px.pie(
        level_df, values='count', names='log_level', hole=0.5,
        color='log_level',
        color_discrete_map={'INFO': '#2ECC71', 'WARN': '#F1C40F', 'ERROR': '#E74C3C'}
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(margin=dict(t=20, b=20, l=20, r=20), showlegend=False)
    st.plotly_chart(fig_pie, use_container_width=True)

with right_col:
    st.subheader("Average Latency (ms) by Server Node")
    node_df = load_data(f"""
        SELECT 
            server_node, 
            ROUND(AVG(latency_ms), 1) AS avg_latency,
            SUM(CASE WHEN log_level = 'ERROR' THEN 1 ELSE 0 END) AS errors
        FROM server_logs
        WHERE server_node IN ('{node_filter}')
        GROUP BY server_node
        ORDER BY avg_latency DESC
    """)
    fig_bar = px.bar(
        node_df, x='server_node', y='avg_latency', color='errors',
        color_continuous_scale='Reds', text_auto=True,
        labels={'server_node': 'Server Node', 'avg_latency': 'Avg Latency (ms)', 'errors': 'Errors'}
    )
    fig_bar.update_layout(margin=dict(t=20, b=20, l=20, r=20))
    st.plotly_chart(fig_bar, use_container_width=True)

# --- Recent Critical Errors Table ---
st.subheader("🚨 Recent High-Latency Critical Errors")
err_df = load_data(f"""
    SELECT 
        log_timestamp AS `Timestamp`,
        server_node AS `Server Node`,
        log_level AS `Severity`,
        latency_ms AS `Latency (ms)`,
        message AS `Error Message`
    FROM server_logs
    WHERE log_level = 'ERROR' AND server_node IN ('{node_filter}')
    ORDER BY latency_ms DESC
    LIMIT 15
""")
st.dataframe(
    err_df.style.background_gradient(subset=['Latency (ms)'], cmap='Reds'),
    use_container_width=True,
    hide_index=True
)
