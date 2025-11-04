import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from sklearn.ensemble import IsolationForest
import plotly.express as px

# --- Page Config ---
st.set_page_config(
    page_title="Cost Intelligence System",
    page_icon="🚀",
    layout="wide"
)

# --- Database Connection ---
# Connect to the core database
@st.cache_resource
def get_db_engine():
    engine = create_engine('sqlite:///core_cost_db.db')
    return engine

# Load the data from the database
@st.cache_data
def load_data():
    engine = get_db_engine()
    df = pd.read_sql_query("SELECT * FROM Part_Cost_Analysis", engine)
    return df

data = load_data()

# --- Main Application ---
st.title("🚀 Integrated Cost Anomaly Project")
st.write("This app is a prototype that integrates data from Engineering, Manufacturing, and Purchasing to find cost reduction opportunities.")

# --- Feature 1: The "Cost Evaluation" Dashboard ---
st.header("Cost Evaluation Dashboard")
st.write("Select a Part ID to see its detailed cost breakdown.")

# Create a dropdown for part selection
part_selector = st.selectbox(
    "Select a Part ID:",
    options=data['Part_ID'].unique()
)

if part_selector:
    # Filter data for the selected part
    part_data = data[data['Part_ID'] == part_selector].iloc[0]

    st.subheader(f"Cost Breakdown for: {part_data['Part_Name']} ({part_data['Part_ID']})")
    
    # Display key metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Cost", f"${part_data['Total_Cost']:.2f}")
    col2.metric("Scrap Rate", f"{part_data['Scrap_Rate'] * 100:.1f}%")
    col3.metric("Avg. Cycle Time", f"{part_data['Avg_Cycle_Time_Seconds']:.0f} sec")
    
    # Create a Pie Chart for cost breakdown
    cost_breakdown_data = {
        'Cost_Component': ['Material Cost', 'Machine Cost', 'Scrap Cost Impact'],
        'Cost': [part_data['Material_Cost'], part_data['Machine_Cost'], part_data['Scrap_Cost_Impact']]
    }
    cost_breakdown_df = pd.DataFrame(cost_breakdown_data)
    
    fig = px.pie(
        cost_breakdown_df,
        names='Cost_Component',
        values='Cost',
        title='Cost Component Breakdown'
    )
    st.plotly_chart(fig, use_container_width=True)


# --- Feature 2: The "ML Anomaly Detector" ---
st.header("ML Anomaly Detector")
st.write("This model finds parts that are 'anomalous' based on their cost structure.")

# Define features for the model
features_to_analyze = ['Material_Cost', 'Machine_Cost', 'Scrap_Cost_Impact', 'Avg_Cycle_Time_Seconds', 'Scrap_Rate']
model_data = data[features_to_analyze]

# Train the model
model = IsolationForest(contamination=0.1, random_state=42) # 10% are anomalies
model.fit(model_data)
data['Anomaly_Score'] = model.decision_function(model_data)
data['Is_Anomaly'] = model.predict(model_data) # -1 for anomaly, 1 for normal

# Button to show anomalies
if st.button("Find Top Cost Reduction Opportunities"):
    st.subheader("Anomalous Parts (Top Opportunities)")
    
    # Get anomaly data
    anomaly_df = data[data['Is_Anomaly'] == -1].sort_values(by='Anomaly_Score')
    
    st.write("These parts have unusual cost structures (e.g., high scrap, high cycle time) compared to the others.")
    st.dataframe(anomaly_df[['Part_ID', 'Part_Name', 'Total_Cost', 'Scrap_Rate', 'Avg_Cycle_Time_Seconds', 'Anomaly_Score']])
    
    # Explain *why* one is an anomaly (example)
    if not anomaly_df.empty:
        top_anomaly = anomaly_df.iloc[0]
        st.info(f"""
        **Example Insight:**
        Part **{top_anomaly['Part_Name']} ({top_anomaly['Part_ID']})** is a top anomaly.
        - Its **Scrap Rate** is {top_anomaly['Scrap_Rate'] * 100:.1f}%.
        - Its **Total Cost** is ${top_anomaly['Total_Cost']:.2f}.
        
        This part should be investigated for manufacturing process improvements or material cost negotiation.
        """)

st.divider()
st.subheader("Full Integrated Data")
st.dataframe(data) 