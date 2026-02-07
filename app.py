import streamlit as st
import pandas as pd

from src.pipeline import run_pipeline

st.set_page_config(page_title="Green Infrastructure Planner", layout="wide")
st.title("🌿 Green Infrastructure Planner — Cairo (MVP)")

with st.sidebar:
    st.header("Weights")
    wH = st.slider("Heat weight", 0.0, 1.0, 0.33, 0.01)
    wF = st.slider("Flood weight", 0.0, 1.0, 0.33, 0.01)
    wP = st.slider("Pollution weight", 0.0, 1.0, 0.34, 0.01)

    # normalize weights to sum to 1
    s = wH + wF + wP
    if s == 0:
        wH, wF, wP = 1/3, 1/3, 1/3
    else:
        wH, wF, wP = wH/s, wF/s, wP/s

    step_deg = st.select_slider(
        "Grid spacing (deg)", options=[0.02, 0.015, 0.01, 0.005], value=0.01
    )
    run = st.button("Generate Plan")

if run:
    df = run_pipeline(wH=wH, wF=wF, wP=wP, step_deg=step_deg)

    st.subheader("Sampled layers (sanity check)")
    c1, c2, c3 = st.columns(3)
    c1.metric("Heat NaN %", f"{df['heat'].isna().mean()*100:.1f}%")
    c2.metric("Heat min/max (°C)", f"{df['heat'].min():.1f} / {df['heat'].max():.1f}")
    c3.metric("Rows", f"{len(df)}")

    st.subheader("Top recommendations (by score)")
    tab1, tab2, tab3 = st.tabs(["Trees", "Green Roofs", "Rain Gardens"])

    with tab1:
        st.dataframe(df.nlargest(30, "tree_score")[["cell_id","lat","lon","heat","need","tree_score","H","F","P"]],
                     use_container_width=True)

    with tab2:
        st.dataframe(df.nlargest(30, "roof_score")[["cell_id","lat","lon","heat","need","roof_score","H","F","P"]],
                     use_container_width=True)

    with tab3:
        st.dataframe(df.nlargest(30, "rain_score")[["cell_id","lat","lon","heat","need","rain_score","H","F","P"]],
                     use_container_width=True)

else:
    st.info("Set weights and click **Generate Plan**.")