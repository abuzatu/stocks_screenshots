"""Module for streamlit example of a simulation.

Taken from https://calmcode.io/streamlit/sliders.html
"""

# python modules
import requests
import streamlit as st
from typing import Any, Dict


# writes a title
st.title("Streamlit app hello world calling FastAPI.")

user_inputs: Dict[str, Any] = {}

# User inputs are given on the sidebar to the left
st.sidebar.markdown("## Controls")
st.sidebar.markdown("You can **change** the values to change the *charts*.")
# azimuth - and plot it on a circle
user_inputs["x"] = st.sidebar.slider("x", -10, +10, 2)
user_inputs["y"] = st.sidebar.slider("y", -10, +10, 4)
user_inputs["factor"] = st.sidebar.slider("factor", -3, +3, 2)
st.write(f"Chosen user inputs: {user_inputs}")

# Replace with your FastAPI server URL
fastapi_url = (
    "http://localhost:8016"
    "/multiply?"
    f"x={user_inputs['x']}"
    f"&y={user_inputs['y']}"
    f"&factor={user_inputs['factor']}"
)
st.write(f"fastapi_url={fastapi_url}")
response = requests.get(fastapi_url)
if response.status_code == 200:
    st.success(
        "The result is where x and y are multiplied each with the factor, "
        "with the help of FastAPI backend, is: "
        f"Response: {response.json()}"
    )
else:
    st.error("Failed to call FastAPI endpoint. " f"Status code: {response.status_code}")

st.stop()
