import streamlit as st
import numpy as np
import pandas as pd

st.set_page_config(page_title="NoiseHunter AE Analyzer", layout="wide")

st.title("🔊 NoiseHunter – Acoustic Emission Analysis Agent")

st.markdown("""
Upload AE sensor event data or simulate inputs to perform:
- TDOA-based source localization
- Event classification
- Severity assessment
- Fault reporting
""")

# -----------------------------
# Input Section
# -----------------------------
st.sidebar.header("Sensor Configuration")

num_sensors = st.sidebar.slider("Number of Sensors", 3, 6, 4)

st.sidebar.subheader("Sensor Coordinates (meters)")
sensor_coords = []
for i in range(num_sensors):
    col1, col2, col3 = st.sidebar.columns(3)
    x = col1.number_input(f"S{i+1} X", value=float(i*2))
    y = col2.number_input(f"S{i+1} Y", value=0.0)
    z = col3.number_input(f"S{i+1} Z", value=0.0)
    sensor_coords.append([x, y, z])

sensor_coords = np.array(sensor_coords)

st.sidebar.subheader("Hit Times (ms)")
hit_times = []
for i in range(num_sensors):
    hit_times.append(st.sidebar.number_input(f"S{i+1} Time", value=float(i * 0.5)))

hit_times = np.array(hit_times)

st.sidebar.subheader("Waveform Parameters")
amplitude = st.sidebar.number_input("Peak Amplitude (dB)", 0.0, 120.0, 75.0)
rise_time = st.sidebar.number_input("Rise Time (ms)", 0.0, 10.0, 0.2)
duration = st.sidebar.number_input("Duration (ms)", 0.0, 1000.0, 120.0)
counts = st.sidebar.number_input("Counts", 0, 10000, 800)
energy = st.sidebar.number_input("Energy (aJ)", 0.0, 10000.0, 500.0)

# -----------------------------
# TDOA Localization (Simplified)
# -----------------------------
def estimate_source(sensor_coords, hit_times):
    ref = sensor_coords[0]
    t0 = hit_times[0]

    # pseudo velocity assumption (steel-like)
    v = 5000  # m/s simplified

    deltas = (hit_times - t0) / 1000.0
    distances = v * deltas

    # weighted centroid approximation
    weights = 1 / (np.abs(deltas) + 1e-6)
    weights /= weights.sum()

    estimated = np.sum(sensor_coords * weights[:, None], axis=0)
    return estimated

source = estimate_source(sensor_coords, hit_times)

# -----------------------------
# Classification
# -----------------------------
def classify_event(a, r, d, c):
    if r < 0.3 and d < 50:
        return "Electrical discharge"
    elif a > 80 and d > 200 and c > 1000:
        return "Crack growth"
    elif a < 60 and d > 300:
        return "Friction/rubbing"
    elif a < 50:
        return "Corrosion"
    else:
        return "Leak"

event_type = classify_event(amplitude, rise_time, duration, counts)

# -----------------------------
# Severity
# -----------------------------
def severity(a, d, c):
    score = (a * 0.4) + (d * 0.3) + (c / 1000 * 0.3)

    if score < 30:
        return "NEGLIGIBLE"
    elif score < 60:
        return "NOTABLE"
    elif score < 90:
        return "SIGNIFICANT"
    else:
        return "CRITICAL"

sev = severity(amplitude, duration, counts)

# -----------------------------
# Kaiser Effect (simplified)
# -----------------------------
def kaiser(amplitude, previous_max=70):
    return "COMPLIANT (load-related)" if amplitude > previous_max else "NON-COMPLIANT (structural memory detected)"

kaiser_status = kaiser(amplitude)

# -----------------------------
# Output
# -----------------------------
st.subheader("📍 Source Localization (TDOA Approx.)")
st.write(f"Estimated Source Coordinates (m): **X={source[0]:.2f}, Y={source[1]:.2f}, Z={source[2]:.2f}**")

st.subheader("📊 Event Classification")
st.write(f"**Type:** {event_type}")

st.subheader("⚠️ Severity Assessment")
st.write(f"**Severity:** {sev}")

st.subheader("🧠 Kaiser Effect Check")
st.write(kaiser_status)

st.subheader("🧾 Fault Location Report")

report = pd.DataFrame({
    "Parameter": [
        "X Coordinate", "Y Coordinate", "Z Coordinate",
        "Event Type", "Severity", "Kaiser Status",
        "Recommended NDT", "Urgency"
    ],
    "Value": [
        f"{source[0]:.2f}", f"{source[1]:.2f}", f"{source[2]:.2f}",
        event_type,
        sev,
        kaiser_status,
        "UT / AE mapping follow-up",
        "Immediate stop" if sev == "CRITICAL" else "Inspect next outage"
    ]
})

st.table(report)

# -----------------------------
# Trend placeholder
# -----------------------------
st.subheader("📈 Emission Trend (Simulated)")
trend = np.cumsum(np.random.randn(20) + 1)
st.line_chart(trend)