import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import random
from datetime import datetime
import base64

# Set page config
st.set_page_config(
    page_title="Advanced BMS Dashboard",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for dark theme with improved download buttons
st.markdown("""
    <style>
    :root {
        --primary-color: #2196F3;
        --primary-hover: #0b7dda;
        --secondary-color: #4CAF50;
        --secondary-hover: #45a049;
        --background-dark: #000000;
        --background-light: #1a1a1a;
        --text-color: #ffffff;
    }
    
    .main {
        background-color: var(--background-dark);
        color: var(--text-color);
    }
    
    .st-bb, .st-b7 {
        background-color: var(--background-dark);
    }
    
    .st-at, .st-eb, .st-dh {
        background-color: var(--background-light);
    }
    
    .stTextInput>div>div>input, 
    .stNumberInput>div>div>input, 
    .stSelectbox>div>div>select {
        color: var(--text-color);
        background-color: var(--background-light);
    }
    
    .css-1aumxhk {
        background-color: #121212;
        background-image: none;
        color: var(--text-color);
    }
    
    .stProgress > div > div > div > div {
        background-color: var(--secondary-color);
    }
    
    .stButton>button {
        background-color: var(--secondary-color);
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        border: none;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        background-color: var(--secondary-hover);
        transform: translateY(-1px);
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
    }
    
    .download-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0.5rem 1.5rem;
        background-color: var(--primary-color);
        color: white !important;
        text-decoration: none;
        border-radius: 5px;
        font-weight: 500;
        margin: 0.5rem 0;
        border: none;
        cursor: pointer;
        transition: all 0.3s ease;
        width: fit-content;
    }
    
    .download-btn:hover {
        background-color: var(--primary-hover);
        color: white !important;
        transform: translateY(-1px);
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
    }
    
    .download-btn i {
        margin-right: 8px;
    }
    
    .download-section {
        background-color: var(--background-light);
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1.5rem 0;
    }
    
    .download-section h3 {
        margin-top: 0;
        margin-bottom: 1rem;
        color: var(--text-color);
    }
    
    .metric-card {
        background-color: var(--background-light);
        border-radius: 8px;
        padding: 1rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)

# Function to create download link with improved styling
def get_table_download_link(df, filename="data.csv", button_label="Download CSV"):
    """Generates a styled download link for a DataFrame"""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'''
    <div class="download-section">
        <h3>Data Export</h3>
        <a class="download-btn" href="data:file/csv;base64,{b64}" download="{filename}">
            <i>📥</i>{button_label}
        </a>
    </div>
    '''
    return href

# App title
st.title("🔋 Advanced Battery Management System Dashboard")
st.markdown("---")

# Initialize session state
if 'cells_data' not in st.session_state:
    st.session_state.cells_data = {}
if 'task_dict' not in st.session_state:
    st.session_state.task_dict = {}
if 'task_list' not in st.session_state:
    st.session_state.task_list = []
if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False
if 'simulation_data' not in st.session_state:
    st.session_state.simulation_data = pd.DataFrame()

# Sidebar for input
with st.sidebar:
    st.header("System Configuration")
    
    # Cell Configuration
    with st.expander("🔋 Cell Configuration", expanded=True):
        number_of_cell = st.number_input("Number of cells", min_value=1, max_value=100, value=4, step=1)
        
        list_of_cell = []
        cols = st.columns(2)
        for i in range(number_of_cell):
            with cols[i%2]:
                cell_type = st.selectbox(f"Cell {i+1} type", ["lfp", "ncm", "lto"], key=f"cell_type_{i}")
                list_of_cell.append(cell_type)
        
        if st.button("Configure Cells", key="configure_cells"):
            cells_data = {}
            for idx, cell_type in enumerate(list_of_cell, start=1):
                cell_key = f"cell_{idx}_{cell_type}"
                
                voltage = 3.2 if cell_type == "lfp" else (3.6 if cell_type == "ncm" else 2.4)
                min_voltage = 2.8 if cell_type == "lfp" else (3.2 if cell_type == "ncm" else 1.8)
                max_voltage = 3.6 if cell_type == "lfp" else (4.0 if cell_type == "ncm" else 2.8)
                current = 0.0
                temp = round(random.uniform(25, 40), 1)
                capacity = round(voltage * current, 2)
                
                cells_data[cell_key] = {
                    "voltage": voltage,
                    "current": current,
                    "temp": temp,
                    "capacity": capacity,
                    "min_voltage": min_voltage,
                    "max_voltage": max_voltage,
                    "soc": 50,  # Initial SOC
                    "soh": 100,  # Initial SOH
                    "impedance": round(random.uniform(0.01, 0.05), 4)
                }
            
            st.session_state.cells_data = cells_data
            st.success("Cells configured successfully!")
    
    # Task Configuration
    with st.expander("⚡ Task Configuration", expanded=True):
        task_number = st.number_input("Number of tasks", min_value=1, max_value=10, value=1, step=1)
        
        task_dict = {}
        list_task = []
        
        for i in range(task_number):
            with st.expander(f"Task {i+1}", expanded=(i==0)):
                task_type = st.selectbox(
                    "Task type",
                    ["CC_CV", "IDLE", "CC_CD"],
                    key=f"task_type_{i}"
                )
                
                task_key = f"task_{i+1}"
                task_data = {"task_type": task_type}
                
                if task_type == "CC_CV":
                    cc_cp = st.text_input("CC value (A) or CP value (W)", "5A", key=f"cc_cp_{i}")
                    cv_voltage = st.number_input("CV voltage (V)", min_value=2.0, max_value=4.5, value=3.7, step=0.1, key=f"cv_voltage_{i}")
                    current = st.number_input("Current (A)", min_value=0.0, max_value=50.0, value=5.0, step=0.1, key=f"current_{i}")
                    capacity = st.number_input("Capacity (Ah)", min_value=0.0, max_value=1000.0, value=50.0, step=1.0, key=f"capacity_{i}")
                    time_seconds = st.number_input("Time (seconds)", min_value=1, max_value=86400, value=3600, step=1, key=f"time_seconds_{i}")
                    
                    task_data.update({
                        "cc_cp": cc_cp,
                        "cv_voltage": cv_voltage,
                        "current": current,
                        "capacity": capacity,
                        "time_seconds": time_seconds
                    })
                
                elif task_type == "IDLE":
                    time_seconds = st.number_input("Time (seconds)", min_value=1, max_value=86400, value=600, step=1, key=f"time_seconds_{i}")
                    task_data.update({"time_seconds": time_seconds})
                
                elif task_type == "CC_CD":
                    cc_cp = st.text_input("CC value (A) or CP value (W)", "5A", key=f"cc_cp_{i}")
                    voltage = st.number_input("Voltage (V)", min_value=2.0, max_value=4.5, value=3.7, step=0.1, key=f"voltage_{i}")
                    capacity = st.number_input("Capacity (Ah)", min_value=0.0, max_value=1000.0, value=50.0, step=1.0, key=f"capacity_{i}")
                    time_seconds = st.number_input("Time (seconds)", min_value=1, max_value=86400, value=3600, step=1, key=f"time_seconds_{i}")
                    
                    task_data.update({
                        "cc_cp": cc_cp,
                        "voltage": voltage,
                        "capacity": capacity,
                        "time_seconds": time_seconds
                    })
                
                task_dict[task_key] = task_data
                list_task.append(task_type)
        
        if st.button("Configure Tasks", key="configure_tasks"):
            st.session_state.task_dict = task_dict
            st.session_state.task_list = list_task
            st.success("Tasks configured successfully!")
    
    # Simulation Control
    with st.expander("🔄 Simulation Control"):
        if st.button("▶️ Start Simulation", key="start_sim"):
            st.session_state.simulation_running = True
            st.session_state.simulation_start_time = datetime.now()
            
            # Generate simulation data
            time_points = 100
            sim_data = []
            for i in range(time_points):
                for cell_key, cell_data in st.session_state.cells_data.items():
                    # Simulate changing values
                    new_voltage = max(cell_data["min_voltage"], 
                                    min(cell_data["max_voltage"], 
                                        cell_data["voltage"] + random.uniform(-0.1, 0.1)))
                    new_current = max(0, min(10, cell_data["current"] + random.uniform(-0.5, 0.5)))
                    new_temp = max(25, min(50, cell_data["temp"] + random.uniform(-0.5, 0.5)))
                    new_soc = max(0, min(100, cell_data["soc"] + random.uniform(-1, 1)))
                    
                    sim_data.append({
                        "time": i,
                        "cell": cell_key,
                        "voltage": new_voltage,
                        "current": new_current,
                        "temp": new_temp,
                        "soc": new_soc,
                        "capacity": new_voltage * new_current,
                        "impedance": cell_data["impedance"] * (1 + random.uniform(-0.01, 0.01))
                    })
            
            st.session_state.simulation_data = pd.DataFrame(sim_data)
            st.success("Simulation started!")
        
        if st.button("⏹️ Stop Simulation", key="stop_sim"):
            st.session_state.simulation_running = False
            st.warning("Simulation stopped!")

# Main dashboard layout
tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🔋 Cell Details", "📈 Simulation Analysis"])

with tab1:
    # KPI Cards
    st.subheader("System Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Total Cells", len(st.session_state.cells_data))
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            avg_voltage = np.mean([cell["voltage"] for cell in st.session_state.cells_data.values()]) if st.session_state.cells_data else 0
            st.metric("Avg Voltage (V)", f"{avg_voltage:.2f}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            avg_temp = np.mean([cell["temp"] for cell in st.session_state.cells_data.values()]) if st.session_state.cells_data else 0
            st.metric("Avg Temp (°C)", f"{avg_temp:.1f}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            total_capacity = sum([cell["capacity"] for cell in st.session_state.cells_data.values()]) if st.session_state.cells_data else 0
            st.metric("Total Capacity (Wh)", f"{total_capacity:.1f}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 3D Visualization
    if st.session_state.cells_data:
        st.subheader("3D Cell Status Visualization")
        
        # Prepare data for 3D plot
        cell_names = list(st.session_state.cells_data.keys())
        voltages = [cell["voltage"] for cell in st.session_state.cells_data.values()]
        temps = [cell["temp"] for cell in st.session_state.cells_data.values()]
        socs = [cell["soc"] for cell in st.session_state.cells_data.values()]
        sizes = [cell["capacity"]*10 for cell in st.session_state.cells_data.values()]  # Scale for visibility
        
        fig_3d = go.Figure(data=[go.Scatter3d(
            x=voltages,
            y=temps,
            z=socs,
            mode='markers',
            marker=dict(
                size=sizes,
                color=socs,
                colorscale='Viridis',
                opacity=0.8,
                colorbar=dict(title='SOC %')
            ),
            text=cell_names,
            hoverinfo='text+x+y+z'
        )])
        
        fig_3d.update_layout(
            scene=dict(
                xaxis_title='Voltage (V)',
                yaxis_title='Temperature (°C)',
                zaxis_title='State of Charge (%)',
                bgcolor='rgba(0,0,0,0)'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            margin=dict(l=0, r=0, b=0, t=0),
            height=600
        )
        
        st.plotly_chart(fig_3d, use_container_width=True)
    
    # Real-time charts
    if st.session_state.simulation_running and not st.session_state.simulation_data.empty:
        st.subheader("Real-time Monitoring")
        
        # Voltage and Current over time
        fig_voltage = px.line(
            st.session_state.simulation_data,
            x="time",
            y="voltage",
            color="cell",
            title="Cell Voltage Over Time",
            template="plotly_dark"
        )
        fig_voltage.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_voltage, use_container_width=True)
        
        # Temperature and SOC
        col1, col2 = st.columns(2)
        with col1:
            fig_temp = px.line(
                st.session_state.simulation_data,
                x="time",
                y="temp",
                color="cell",
                title="Cell Temperature Over Time",
                template="plotly_dark"
            )
            fig_temp.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_temp, use_container_width=True)
        
        with col2:
            fig_soc = px.line(
                st.session_state.simulation_data,
                x="time",
                y="soc",
                color="cell",
                title="State of Charge Over Time",
                template="plotly_dark"
            )
            fig_soc.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_soc, use_container_width=True)
        
        # Add download button
        st.markdown(get_table_download_link(
            st.session_state.simulation_data,
            "simulation_data.csv",
            "Download Simulation Data"
        ), unsafe_allow_html=True)

with tab2:
    if st.session_state.cells_data:
        st.subheader("Detailed Cell Information")
        
        # Cell status table
        cell_data_list = []
        for cell_key, cell_data in st.session_state.cells_data.items():
            row = {
                "Cell ID": cell_key,
                "Type": cell_key.split('_')[2],
                "Voltage (V)": cell_data["voltage"],
                "Current (A)": cell_data["current"],
                "Temp (°C)": cell_data["temp"],
                "Capacity (Wh)": cell_data["capacity"],
                "SOC (%)": cell_data["soc"],
                "SOH (%)": cell_data["soh"],
                "Impedance (Ω)": cell_data["impedance"]
            }
            cell_data_list.append(row)
        
        df_cells = pd.DataFrame(cell_data_list)
        st.dataframe(df_cells, use_container_width=True)
        
        # Add download button for cell data
        st.markdown(get_table_download_link(
            df_cells,
            "cell_configuration.csv",
            "Download Cell Configuration Data"
        ), unsafe_allow_html=True)
        
        # Individual cell charts
        selected_cell = st.selectbox("Select cell for detailed analysis", list(st.session_state.cells_data.keys()))
        
        if selected_cell:
            cell_data = st.session_state.cells_data[selected_cell]
            
            col1, col2 = st.columns(2)
            with col1:
                # Voltage gauge
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = cell_data["voltage"],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Voltage (V)"},
                    gauge = {
                        'axis': {'range': [cell_data["min_voltage"], cell_data["max_voltage"]]},
                        'bar': {'color': "cyan"},
                        'steps': [
                            {'range': [cell_data["min_voltage"], cell_data["min_voltage"]*1.1], 'color': "red"},
                            {'range': [cell_data["min_voltage"]*1.1, cell_data["max_voltage"]*0.9], 'color': "yellow"},
                            {'range': [cell_data["max_voltage"]*0.9, cell_data["max_voltage"]], 'color': "green"}
                        ],
                        'threshold': {
                            'line': {'color': "white", 'width': 4},
                            'thickness': 0.75,
                            'value': cell_data["voltage"]}
                    }
                ))
                fig_gauge.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    font={'color': "white"},
                    height=300
                )
                st.plotly_chart(fig_gauge, use_container_width=True)
            
            with col2:
                # SOC gauge
                fig_soc_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = cell_data["soc"],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "State of Charge (%)"},
                    gauge = {
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "magenta"},
                        'steps': [
                            {'range': [0, 20], 'color': "red"},
                            {'range': [20, 80], 'color': "yellow"},
                            {'range': [80, 100], 'color': "green"}
                        ],
                        'threshold': {
                            'line': {'color': "white", 'width': 4},
                            'thickness': 0.75,
                            'value': cell_data["soc"]}
                    }
                ))
                fig_soc_gauge.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    font={'color': "white"},
                    height=300
                )
                st.plotly_chart(fig_soc_gauge, use_container_width=True)
            
            # Polar plot for cell characteristics
            fig_polar = go.Figure()
            
            fig_polar.add_trace(go.Scatterpolar(
                r=[cell_data["voltage"], cell_data["current"], cell_data["temp"], cell_data["soc"], cell_data["soh"], cell_data["voltage"]],
                theta=['Voltage', 'Current', 'Temperature', 'SOC', 'SOH', 'Voltage'],
                fill='toself',
                name='Cell Status',
                line_color='lime'
            ))
            
            fig_polar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )),
                showlegend=True,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'color': "white"},
                height=400
            )
            
            st.plotly_chart(fig_polar, use_container_width=True)

with tab3:
    if st.session_state.simulation_running and not st.session_state.simulation_data.empty:
        st.subheader("Advanced Simulation Analysis")
        
        # Correlation heatmap
        st.subheader("Parameter Correlations")
        numeric_cols = st.session_state.simulation_data.select_dtypes(include=[np.number]).columns
        corr_matrix = st.session_state.simulation_data[numeric_cols].corr()
        
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=corr_matrix,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='Viridis',
            hoverongaps=False
        ))
        fig_heatmap.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': "white"},
            height=600
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        # Parallel coordinates plot
        st.subheader("Multivariate Analysis")
        fig_parallel = px.parallel_coordinates(
            st.session_state.simulation_data,
            color="voltage",
            dimensions=["voltage", "current", "temp", "soc", "impedance"],
            color_continuous_scale=px.colors.diverging.Tealrose,
            template="plotly_dark"
        )
        fig_parallel.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_parallel, use_container_width=True)
        
        # Statistical summary
        st.subheader("Statistical Summary")
        st.dataframe(st.session_state.simulation_data.describe(), use_container_width=True)
        
        # Add download button for simulation data
        st.markdown(get_table_download_link(
            st.session_state.simulation_data,
            "full_simulation_data.csv",
            "Download Complete Simulation Data"
        ), unsafe_allow_html=True)
    else:
        st.warning("No simulation data available. Start a simulation first.")

# Footer
st.markdown("---")
st.markdown("""
    <div style="text-align: center; color: #888; padding: 1rem;">
        <p>Advanced Battery Management System Dashboard • Powered by Streamlit</p>
        <p>Real-time monitoring and analytics for battery systems</p>
    </div>
    """, unsafe_allow_html=True)