import streamlit as st
import requests
import time
import os
import socket  
from datetime import datetime
import pandas as pd
import plotly.graph_objects as go
import psutil
import config

try:
    from pynvml import *
    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False


def get_hardware_sensors():
    """Reads directly from physical sensors across ANY laptop."""
    metrics = {
        "cpu_percent": None, 
        "cpu_freq": None, 
        "gpu_w": None, 
        "compute_name": "UNIVERSAL CPU NODE"
    }
    
    try:
        metrics["cpu_percent"] = psutil.cpu_percent(interval=0.2)
        freq = psutil.cpu_freq()
        if freq:
            metrics["cpu_freq"] = freq.current # True clock speed in MHz
            metrics["compute_name"] = f"CPU Compute ({freq.max:.0f}MHz Max)"
    except:
        pass
        
    if NVML_AVAILABLE:
        try:
            nvmlInit()
            handle = nvmlDeviceGetHandleByIndex(0)
            metrics["compute_name"] = nvmlDeviceGetName(handle)
            metrics["gpu_w"] = nvmlDeviceGetPowerUsage(handle) / 1000.0 # True Watts
        except:
            pass 
            
    return metrics

MODEL_ZOO = {
    "YOLOv12-X": "Heavy Compute Architecture",
    "YOLOv12-L": "Standard Compute Architecture",
    "YOLOv12-M": "Medium Compute Architecture",
    "YOLOv12-S": "Light Compute Architecture",
    "YOLOv12-N": "Nano/Edge Compute Architecture"
}


@st.cache_data(ttl=300)
def fetch_ci(zone, api_key):
    """Fetches carbon intensity for a specific zone with caching."""
    try:
        headers = {"auth-token": api_key.strip()}
        r = requests.get(f"https://api.electricitymaps.com/v3/carbon-intensity/latest?zone={zone}", headers=headers, timeout=5)
        if r.status_code == 200:
            return r.json().get('carbonIntensity')
    except:
        pass
    return None


st.set_page_config(page_title="GREEN SENTINEL AI", layout="wide")
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syncopate:wght@400;700&family=Inter:wght@300;600&display=swap');
    .main { background-color: #040806; color: #e0e0e0; font-family: 'Inter', sans-serif; }
    .brand-box { display: flex; align-items: center; justify-content: center; margin-bottom: 5px; }
    .logo-leaf { width: 55px; height: 55px; background: linear-gradient(135deg, #00ff9d 0%, #004d2c 100%); 
                  border-radius: 50% 0 50% 50%; margin-right: 20px; box-shadow: 0 0 20px #00ff9d; border: 1.5px solid #fff; }
    .grand-title { font-family: 'Syncopate', sans-serif; font-size: 50px; color: #00ff9d; letter-spacing: 5px; margin: 0; }
    .grand-subtitle { text-align: center; color: #4e7a65; font-size: 13px; letter-spacing: 7px; margin-bottom: 40px; font-weight: 700; border-top: 1px solid #1a2e24; padding-top: 10px; display: inline-block; width: 100%; }
    .api-note-box { background: rgba(0, 255, 157, 0.05); border: 1px solid #1a2e24; padding: 15px; border-radius: 8px; color: #bbb; font-size: 0.8em; margin-top: 10px; line-height: 1.4; }
    .rec-box { background: rgba(0, 255, 157, 0.05); border: 1px solid #00ff9d; padding: 20px; border-radius: 12px; color: #00ff9d; font-family: 'Syncopate'; font-size: 0.9em; letter-spacing: 2px; text-align: center; margin-bottom: 30px; }
    .impact-card { background: linear-gradient(145deg, #0a120e, #13241a); padding: 25px; border-radius: 15px; border-left: 5px solid #00ff9d; min-height: 240px; }
    .terminal-sop { background-color: #000; color: #00ff9d; padding: 20px; border-radius: 8px; font-family: 'Courier New', monospace; border: 1px solid #1a2e24; margin-top:15px; }
    .greeting-text { font-family: 'Syncopate'; color: #00ff9d; font-size: 1.5em; margin-bottom: 25px; border-bottom: 2px solid #1a2e24; padding-bottom: 10px; }
    .safety-note { background: rgba(255, 165, 0, 0.1); border: 1px solid orange; padding: 15px; border-radius: 8px; color: #ffcc00; font-size: 0.85em; margin-top: 15px; }
    .deploy-footer { text-align: center; font-size: 0.75em; color: #444; margin-top: 50px; border-top: 1px solid #111; padding-top: 20px; }
    .report-text { color: #ccc; line-height: 1.6; font-size: 0.95em; text-align: justify; }
    .report-header { color: #00ff9d; font-family: 'Syncopate'; margin-top: 25px; }
    </style>
    """, unsafe_allow_html=True)


if 'setup_complete' not in st.session_state:
    st.session_state.total_saved = 0.0
    st.session_state.action_log = [] 
    st.session_state.last_update_time = None
    st.session_state.current_w = 0.0
    st.session_state.current_ci = 0.0
    st.session_state.baseline_w = 0.0
    st.session_state.baseline_freq = 0.0
    # Capture the Origin IP to verify migration later
    st.session_state.origin_ip = socket.gethostbyname(socket.gethostname())

# PHASE 1: ACTIVATION TERMINAL
if not st.session_state.get('setup_complete', False):
    st.markdown("<div class='brand-box'><div class='logo-leaf'></div><h1 class='grand-title'>GREEN SENTINEL AI</h1></div>", unsafe_allow_html=True)
    st.markdown("<div class='grand-subtitle'>HARDWARE-AWARE EMISSIONS TRACKING & SUSTAINABILITY AUDIT</div>", unsafe_allow_html=True)
    
    tab_login, tab_report = st.tabs([" SYSTEM ACCESS", " DATA ANALYSIS & PROOFS"])

    with tab_login:
        with st.container():
            st.markdown("<div style='background: #0a120e; padding: 40px; border-radius: 20px; border: 1px solid #1a2e24;'>", unsafe_allow_html=True)
            st.subheader("SYSTEM REGISTRATION")
            c_p1, c_p2 = st.columns(2)
            with c_p1:
                st.session_state.u_name = st.text_input("RESEARCHER NAME", placeholder="Enter Name")
                st.session_state.u_model = st.selectbox("ACTIVE MODEL", list(MODEL_ZOO.keys()))
                st.session_state.u_urgency = st.select_slider("OPERATIONAL PRIORITY", options=["LOW", "MEDIUM", "HIGH"])
            with c_p2:
                st.session_state.u_zone = st.selectbox("LOCAL ZONE", ["IN", "US", "DE", "FR"])
                st.session_state.u_key = st.text_input("ELECTRICITY MAPS AUTH TOKEN", type="password")
                st.markdown("<div class='api-note-box'><b>OPEN SOURCE AUDITING:</b><br>1. Visit electricitymaps.com/free-tier for a Personal Token.<br>2. Paste the 32-character hex key above to enable live grid polling.<br>3. <b>Universal Deploy:</b> Compatible with NVIDIA, Intel, and AMD hardware.</div>", unsafe_allow_html=True)

            if st.button("INITIALIZE ENVIRONMENTAL AUDITOR", use_container_width=True):
                if not st.session_state.u_key: 
                    st.error("MANDATORY: ENTER API KEY TO ENABLE LIVE TELEMETRY")
                elif not st.session_state.u_name: 
                    st.error("IDENTIFICATION REQUIRED FOR AUDIT LOGGING")
                else:
                    sensors = get_hardware_sensors()
                    st.session_state.compute_name = sensors["compute_name"]
                    st.session_state.baseline_freq = sensors["cpu_freq"] if sensors["cpu_freq"] else 0.0
                    st.session_state.baseline_w = sensors["gpu_w"] if sensors["gpu_w"] else config.calculate_fallback_baseline(sensors["cpu_percent"])
                    st.session_state.current_w = st.session_state.baseline_w
                    st.session_state.setup_complete = True
                    st.rerun()

    with tab_report:
        st.markdown("<div class='report-text'>", unsafe_allow_html=True)
        st.markdown("<h2 class='report-header'>Data Analysis & Results Report</h2>", unsafe_allow_html=True)
        st.write("**Optimizing AI Training Workloads via Model-Based Rational Agent and Multi-Scale Carbon Intelligence**")
        st.write("*Sources: Ember Global | CSEP India | NITI Aayog ICED | CEA Coal Reports*")
        
        st.markdown("<h3 class='report-header'>1. Project Goal</h3>", unsafe_allow_html=True)
        st.write("The Green-AI Sentinel project started from a single observation: the carbon footprint of an AI training run is not fixed. It is shaped by when and where you run that training. Two identical jobs can produce carbon emissions that differ by as much as ninety-four percent based on grid conditions.")
        
        st.markdown("<h3 class='report-header'>2. The Duck Curve Effect</h3>", unsafe_allow_html=True)
        st.write("India's carbon intensity follows a daily cycle called the Duck Curve. During solar peaks (12pm-2pm), intensity drops to ~510 gCO2/kWh. During evening peaks (7pm-9pm), it spikes to ~745 gCO2/kWh. Moving a job to the Green Window reduces intensity by 32% with zero hardware changes.")
        
        st.markdown("<h3 class='report-header'>3. Global Carbon Gap</h3>", unsafe_allow_html=True)
        st.write("India's national mean (685.82 gCO2/kWh) is 38% more intensive than the global average. In contrast, Sweden (25.30 gCO2/kWh) and France (50.61 gCO2/kWh) produce electricity with less than a tenth of the carbon cost. This gap justifies our Spatial Shifting logic.")
        
        st.markdown("<h3 class='report-header'>4. Full Research Report</h3>", unsafe_allow_html=True)
        st.write("Download the complete Green-AI Sentinel Data Analysis Report below for the full statistical modeling and grid analysis.")
        
        try:
            with open("data/Data Analysis report.docx", "rb") as file:
                btn = st.download_button(
                    label=" DOWNLOAD FULL REPORT (DOCX)",
                    data=file,
                    file_name="Data Analysis report.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
        except FileNotFoundError:
            st.warning("'Data Analysis report.docx' not found in the data/ directory. Please place the file there to enable downloads.")
            
        st.markdown("<br><hr>", unsafe_allow_html=True)
        st.info("Use the System Access tab to login and start the real-time orchestrator.")
        st.markdown("</div>", unsafe_allow_html=True)

# PHASE 2: COMMAND HUB & TRUE TELEMETRY
else:
    live_ci = fetch_ci(st.session_state.u_zone, st.session_state.u_key)
    
    if live_ci is None:
        st.error("API CONNECTION LOST. Cannot audit without true grid data.")
        st.stop()

    if st.session_state.last_update_time is None:
        st.session_state.baseline_ci = live_ci
        st.session_state.current_ci = live_ci
        st.session_state.last_update_time = time.time()
        st.session_state.action_log.append({
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Action": "Baseline Initialized",
            "Watts": st.session_state.baseline_w,
            "Rate (g/hr)": (st.session_state.baseline_w / 1000) * st.session_state.baseline_ci * config.CARBON_MULTIPLIER,
            "Intensity (g/kWh)": st.session_state.baseline_ci,
            "Node": st.session_state.u_zone
        })

    base_emissions_rate = (st.session_state.baseline_w / 1000) * st.session_state.baseline_ci * config.CARBON_MULTIPLIER

    def sync_telemetry_ledger():
        now = time.time()
        elapsed_hours = (now - st.session_state.last_update_time) / 3600.0
        current_emissions_rate = (st.session_state.current_w / 1000) * st.session_state.current_ci * config.CARBON_MULTIPLIER
        saved_in_this_period = (base_emissions_rate - current_emissions_rate) * elapsed_hours
        
        if saved_in_this_period > 0:
            st.session_state.total_saved += saved_in_this_period
        st.session_state.last_update_time = now
        return current_emissions_rate

    current_em_rate = sync_telemetry_ledger()

    with st.sidebar:
        st.markdown("<h3 style='color:#00ff9d; font-family:Syncopate;'>DASHBOARD</h3>", unsafe_allow_html=True)
        st.write(f"Researcher: {st.session_state.u_name.upper()}")
        st.markdown("---")
        
        live_sensors = get_hardware_sensors()
        current_node_ip = socket.gethostbyname(socket.gethostname())
        st.markdown("**LIVE TELEMETRY**")
        st.write(f" Node IP: `{current_node_ip}`")
        if live_sensors['cpu_percent'] is not None:
            st.write(f" CPU Load: `{live_sensors['cpu_percent']}%`")
        if live_sensors['cpu_freq'] is not None:
            st.write(f" CPU Clock: `{live_sensors['cpu_freq']:.0f} MHz`")
        if live_sensors['gpu_w'] is not None:
            st.write(f" GPU Draw: `{live_sensors['gpu_w']:.1f} W`")
        
        st.markdown("---")
        st.metric("TOTAL CO2 SAVED", f"{st.session_state.total_saved:.6f} g")

        st.markdown("---")
        st.markdown("**GRID MONITOR**")
        green_nodes = {"SE": "Sweden", "FR": "France", "DE": "Germany", "CA": "Canada", "NO": "Norway"}
        
        if 'node_data' not in st.session_state:
            with st.spinner(" Global Grids..."):
                discovery = []
                for zone_id, name in green_nodes.items():
                    val = fetch_ci(zone_id, st.session_state.u_key)
                    if val: discovery.append({"Zone": zone_id, "Country": name, "Intensity": val})
                st.session_state.node_data = discovery

        df_nodes = pd.DataFrame(st.session_state.node_data)
        st.dataframe(df_nodes, hide_index=True, use_container_width=True)

        if st.button(" REFRESH MOTHERBOARD & GRIDS"):
            del st.session_state.node_data
            st.rerun()

        st.markdown("---")
        if st.button("LOGOUT", use_container_width=True):
            del st.session_state.setup_complete
            st.rerun()

        if st.button(" SEND FEEDBACK"):
            with st.expander("Write your feedback"):
                with st.form("feedback_form"):
                    user_msg = st.text_area("How can we improve the Sentinel?")
                    st.write(f"Metadata: {st.session_state.total_saved:.4f}g saved | Node: {st.session_state.u_zone}")
            
                    submit_feedback = st.form_submit_button("SUBMIT TO TEAM")
                    if submit_feedback:
                        # Create data frame to save
                        fb_data = pd.DataFrame([{
                            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "User": st.session_state.u_name,
                            "Node": st.session_state.u_zone,
                            "CO2_Saved": round(st.session_state.total_saved, 4),
                            "Message": user_msg
                        }])
                        # Append to local file
                        fb_file = "sentinel_feedback_logs.csv"
                        fb_data.to_csv(fb_file, mode='a', header=not os.path.exists(fb_file), index=False)
                        st.success(" Feedback saved securely to local logs (sentinel_feedback_logs.csv)!")

    def get_sentinel_demand():
        if live_ci > 450 and st.session_state.u_urgency != "HIGH": 
            return "SPATIAL SHIFTING: IMMEDIATE RELOCATION TO GREEN NODE REQUIRED"
        return "HARDWARE DIMMER: LOCAL POWER LIMIT ENFORCEMENT RECOMMENDED"

    sentinel_rec = get_sentinel_demand()

    st.markdown(f"<div class='greeting-text'>WELCOME, {st.session_state.u_name.upper()}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='rec-box'>SENTINEL DEMAND: {sentinel_rec}</div>", unsafe_allow_html=True)

    st.header("1. Environmental Baseline")
    m1, m2, m3 = st.columns(3)
    with m1: st.metric("GRID INTENSITY", f"{st.session_state.baseline_ci} g/kWh", f"Origin: {st.session_state.u_zone}")
    with m2: st.metric("BASELINE COMPUTE", f"{st.session_state.baseline_w:.1f} W", st.session_state.compute_name)
    with m3: st.metric("CARBON RATE", f"{base_emissions_rate:.2f} g/hr")

    services = {
        "Temporal Shifting": {
            "Info": "Shift to Renewable Peaks. Delays tasks until the grid reach renewable peaks by scheduling tasks.",
            "Steps": ["Export state to last.pt", "Monitor watchdog"],
            "Cmd": "python train.py --resume last.pt"
        },
        "Hardware Dimmer": {
            "Info": "Electronic Efficiency Capping. Reduce clock speed to lower wattage.",
            "Steps": ["Apply Power Saver Plan", "Verify Physical Throttle"],
            "Cmd": "control powercfg.cpl"
        },
        "Spatial Shifting": {
            "Info": "Geographic Carbon Migration. Relocates to renewable energy grids.",
            "Steps": ["Select Green Node from Discovery", "Verify Remote IP/Path"],
            "Cmd": "scp last.pt sentinel@green-node-01:/models/"
        },
        "Hardware Distillation": {
            "Info": "Swap heavy models for efficient versions.",
            "Steps": ["Evaluate Carbon Matrix", "Initialize YOLO-Nano"],
            "Cmd": "yolo train model=yolov12n.pt"
        }
    }

    cols = st.columns(4)
    for i, (name, det) in enumerate(services.items()):
        with cols[i]:
            st.markdown(f"<div class='impact-card'><b style='color:#00ff9d; font-family:Syncopate; font-size:0.85em;'>{name.upper()}</b><br><p style='font-size:0.85em; color:#bbb; margin-top:10px;'>{det['Info']}</p></div>", unsafe_allow_html=True)
            if st.button("SELECT", key=name, use_container_width=True):
                st.session_state.active = name
                st.session_state.det = det

    if 'active' in st.session_state:
        st.divider()
        st.header("3. Implementation & Real-Time Verification")
        c_sop, c_data = st.columns([1.5, 1])
        with c_sop:
            st.markdown(f"<p style='color:#00ff9d; font-family:Syncopate;'>PROTOCOL: {st.session_state.active.upper()}</p>", unsafe_allow_html=True)
            
            selected_node = st.session_state.u_zone
            if "Spatial" in st.session_state.active:
                st.write("SELECT TARGET GREEN NODE:")
                target_node = st.selectbox("Available Nodes", options=df_nodes['Country'].tolist())
                selected_node = df_nodes[df_nodes['Country'] == target_node]['Zone'].values[0]

            for step in st.session_state.det['Steps']: st.markdown(f"* {step}")
            st.markdown(f"<div class='terminal-sop'>$ {st.session_state.det['Cmd']}</div>", unsafe_allow_html=True)
            
            if st.button("APPROVE & SYNC", use_container_width=True):
                with st.spinner("Auditing..."):
                    time.sleep(1.2) 
                    live_sensors = get_hardware_sensors()
                    current_node_ip = socket.gethostbyname(socket.gethostname())
                    current_path = os.getcwd().lower()
                    verified = False
                    
                    if "Spatial" in st.session_state.active:
                        if current_node_ip == st.session_state.origin_ip and "sweden" not in current_path and "remote" not in current_path:
                            st.error(f"AUDIT REJECTED: DATA RESIDENCY VIOLATION")
                        else:
                            st.session_state.current_ci = fetch_ci(selected_node, st.session_state.u_key)
                            st.session_state.current_w = live_sensors["gpu_w"] if live_sensors["gpu_w"] else st.session_state.baseline_w
                            verified = True
                            st.success(f"MIGRATION VERIFIED TO {selected_node}")

                    elif "Distillation" in st.session_state.active:
                        if (live_sensors["gpu_w"] and live_sensors["gpu_w"] < st.session_state.baseline_w - 0.1) or \
                           (live_sensors["cpu_freq"] and live_sensors["cpu_freq"] < st.session_state.baseline_freq - 50) or \
                           (st.session_state.u_model != "YOLOv12-N"):
                            st.session_state.current_w = live_sensors["gpu_w"] if live_sensors["gpu_w"] else (st.session_state.baseline_w * config.DISTILLATION_SCALE)
                            verified = True
                        else:
                            st.error("AUDIT REJECTED: ARCHITECTURE SWITCH NOT DETECTED")

                    elif "Hardware" in st.session_state.active:
                        if (live_sensors["gpu_w"] and live_sensors["gpu_w"] < st.session_state.baseline_w - 0.5) or \
                           (live_sensors["cpu_freq"] and live_sensors["cpu_freq"] < st.session_state.baseline_freq - 100):
                            st.session_state.current_w = live_sensors["gpu_w"] if live_sensors["gpu_w"] else (st.session_state.baseline_w * config.HARDWARE_DIMMER_SCALE)
                            verified = True
                        else:
                            st.error(" AUDIT REJECTED: NO POWER DROP DETECTED")

                    if verified:
                        sync_telemetry_ledger()
                        current_rate = (st.session_state.current_w / 1000) * st.session_state.current_ci * config.CARBON_MULTIPLIER
                        st.session_state.action_log.append({
                            "Time": datetime.now().strftime("%H:%M:%S"),
                            "Action": f"{st.session_state.active} ({selected_node})",
                            "Watts": st.session_state.current_w,
                            "Rate (g/hr)": round(current_rate, 3),
                            "Intensity (g/kWh)": st.session_state.current_ci,
                            "Node": selected_node
                        })
                        st.rerun()

        with c_data:
            st.markdown("""<div class='safety-note'><b>AUDIT INTEGRITY:</b> The Sentinel verifies location via machine IP and path residency. Live grid data is polled directly from the selected country code.</div>""", unsafe_allow_html=True)

    if len(st.session_state.action_log) > 0:
        st.divider()
        st.header("4. Telemetry Graph & Audit Log")
        
        df_plot = pd.DataFrame(st.session_state.action_log)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=df_plot['Time'], y=[base_emissions_rate]*len(df_plot), name="BASELINE", line=dict(color='#ff4b4b', dash='dash')))
        fig.add_trace(go.Scatter(x=df_plot['Time'], y=df_plot['Rate (g/hr)'], name="Active", line=dict(color='#00ff9d', width=4, shape='hv'), fill='tozeroy'))
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("Global Ledger")
        st.dataframe(df_plot[["Time", "Action", "Node", "Watts", "Rate (g/hr)"]], use_container_width=True, hide_index=True)

    st.markdown("<div class='deploy-footer'><b>GREEN SENTINEL | Framework for Carbon-Aware Computing</div>", unsafe_allow_html=True)