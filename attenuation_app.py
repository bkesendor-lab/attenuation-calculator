import math
import pandas as pd
import streamlit as st
import io

# ITU-based attenuation function
def attenuation_cloud_fog(frequency, elevation_angle, M, temperature):
    theta = math.radians(elevation_angle)
    T_kelvin = temperature + 273.15
    k = 0.0001 * frequency  # simplified freq factor
    gamma = k * M / math.sin(theta) * (300 / T_kelvin)
    return gamma

# Floating range generator
def frange(start, stop, step):
    vals = []
    while start <= stop + 1e-9:
        vals.append(round(start, 3))
        start += step
    return vals

# Initialize session state for range results
if "range_results" not in st.session_state:
    st.session_state["range_results"] = []

# --- Web App Layout ---
st.title("🌥️ Cloud/Fog Attenuation Calculator")

tab1, tab2 = st.tabs(["🔹 Single Calculator", "🔹 Range Calculator"])

# --- Tab 1: Single Calculator ---
with tab1:
    st.header("Single Result Calculator")

    col1, col2 = st.columns(2)
    with col1:
        f_single = st.number_input("Frequency (GHz)", value=20.0, step=0.1)
        t_single = st.number_input("Temperature (°C)", value=15.0, step=0.5)
    with col2:
        M_single = st.number_input("Water density M (g/m³)", value=0.4, step=0.1)
        e_single = st.number_input("Elevation (°)", value=30.0, step=1.0)

    if st.button("Calculate Single Result"):
        att_single = attenuation_cloud_fog(f_single, e_single, M_single, t_single)
        st.success(f"Attenuation: **{att_single:.4f} dB/km**")

    if st.button("➕ Send Single Result to Range Table"):
        att_single = attenuation_cloud_fog(f_single, e_single, M_single, t_single)
        st.session_state["range_results"].append(
            [f_single, t_single, M_single, e_single, round(att_single, 4), "Single"]
        )
        st.info("✅ Single result added to Range Table (see Tab 2).")

# --- Tab 2: Range Calculator ---
with tab2:
    st.header("Range Results Calculator")

    st.subheader("Input Ranges")
    col1, col2, col3 = st.columns(3)

    with col1:
        f_min = st.number_input("Frequency min (GHz)", value=10.0)
        f_max = st.number_input("Frequency max (GHz)", value=20.0)
        f_step = st.number_input("Frequency step", value=1.0)

    with col2:
        t_min = st.number_input("Temp min (°C)", value=-15.0)
        t_max = st.number_input("Temp max (°C)", value=15.0)
        t_step = st.number_input("Temp step", value=5.0)

    with col3:
        M_min = st.number_input("M min (g/m³)", value=0.1)
        M_max = st.number_input("M max (g/m³)", value=1.0)
        M_step = st.number_input("M step", value=0.1)

    col4, col5 = st.columns(2)
    with col4:
        elev_min = st.number_input("Elevation min (°)", value=5.0)
        elev_max = st.number_input("Elevation max (°)", value=90.0)
    with col5:
        elev_step = st.number_input("Elevation step", value=5.0)

    if st.button("Calculate Range Results"):
        for f in frange(f_min, f_max, f_step):
            for t in frange(t_min, t_max, t_step):
                for M in frange(M_min, M_max, M_step):
                    for e in frange(elev_min, elev_max, elev_step):
                        att = attenuation_cloud_fog(f, e, M, t)
                        st.session_state["range_results"].append(
                            [f, t, M, e, round(att, 4), "Range"]
                        )

    # Build DataFrame
    df = pd.DataFrame(
        st.session_state["range_results"],
        columns=["Frequency (GHz)", "Temp (°C)", "M (g/m³)", "Elevation (°)", "Attenuation (dB/km)", "Source"]
    )


    # Highlight only the Source column
    def highlight_source(val):
        return "background-color: #ffd966" if val == "Single" else ""


    df["Source"] = df["Source"].apply(lambda x: "🟡 Single" if x == "Single" else "Range")
    st.dataframe(df, use_container_width=True)

    # --- Save Excel ---
    def to_excel(df):
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Results")
        return output.getvalue()

    # --- Save CSV ---
    def to_csv(df):
        return df.to_csv(index=False).encode("utf-8")

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="📥 Download Excel",
            data=to_excel(df),
            file_name="attenuation_results.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    with col2:
        st.download_button(
            label="📥 Download CSV",
            data=to_csv(df),
            file_name="attenuation_results.csv",
            mime="text/csv",
        )