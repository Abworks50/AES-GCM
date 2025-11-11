import streamlit as st
import pandas as pd
import numpy as np
from predict import Predictor


st.title("Wine Quality Data Input 🍷")

# Define features in the correct order
features = [
    "fixed acidity", "volatile acidity", "citric acid", "residual sugar",
    "chlorides", "free sulfur dioxide", "total sulfur dioxide",
    "density", "pH", "sulphates", "alcohol"
]

# Dictionary to store inputs
user_inputs = {}
dummy = [7.4, 0.70, 0.00, 1.9, 0.076, 11.0, 34.0, 0.9978, 3.51, 0.56, 9.4]

st.write("### Enter the wine characteristics:")

for i in range(len(features)):
    user_inputs[features[i]] = st.text_input(
        f"{features[i].title()}",
        placeholder=f"Enter value; eg: {dummy[i]}"
    )

# Convert inputs to list (preserving order)
input_list = [user_inputs[feature] for feature in features]

if st.button("Submit"):
    # Check for missing values
    if any(val.strip() == "" for val in input_list):
        st.warning("Please fill in all fields before submitting.")
    else:
        # Convert to float
        try:
            input_list = [float(val) for val in input_list]
            st.success("Inputs received successfully!")
            predictor = Predictor(input_list)
            score, label = predictor.predict()
            st.write("### Predictions:")
            st.write("#### Score: --->", score)
            st.write("#### Quality: --->", label[0])
            st.write("#### Comments: --->", label[1])
        except ValueError:
            st.error("Please enter only numeric values.")



