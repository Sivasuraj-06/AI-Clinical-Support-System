import pickle
import streamlit as st
import joblib
import pandas as pd
import numpy as np


st.set_page_config(layout="wide")

hide_sidebar_style = """
    <style>
        section[data-testid="stSidebar"] {display: none;}
    </style>
"""
st.markdown(hide_sidebar_style, unsafe_allow_html=True)


if "active_case" not in st.session_state:
    st.switch_page("app.py")

st.title("Clinical Test Module")
st.success(f"Active Patient: {st.session_state['active_case']}")

# diabetes_model = pickle.load(open("models/db_model.sav", "rb"))
# diabetes_model = joblib.load("models/svm_diabetes_model.pkl")
diabetes_model, imputer = joblib.load("models/diabetes_model.pkl")
heart_disease_model = joblib.load(open("models/heart_model.pkl", "rb"))


test_type = st.radio(
    "Select Test Type:", ["Diabetes Risk Assessment", "Heart Disease Risk Assessment"]
)

st.session_state["selected_test"] = test_type


if test_type == "Diabetes Risk Assessment":

    st.subheader("Diabetes Risk Assessment")

    col1, col2, col3 = st.columns(3)

    with col1:
        Pregnancies = st.number_input(
            "Number of Pregnancies", min_value=0, max_value=20, step=1
        )

    with col2:
        Glucose = st.number_input(
            "Glucose Level (mg/dL)",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col3:
        BloodPressure = st.number_input(
            "Blood Pressure (mm Hg)",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col1:
        SkinThickness = st.number_input(
            "Skin Thickness (mm)",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col2:
        Insulin = st.number_input(
            "Insulin Level (mu U/ml)",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col3:
        BMI = st.number_input(
            "BMI",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col1:
        DiabetesPedigreeFunction = st.number_input(
            "Diabetes Pedigree Function",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col2:
        Age = st.number_input("Age", min_value=1, max_value=120, step=1)

    if st.button("Run Diabetes Prediction"):

        input_data = [
            Pregnancies,
            Glucose,
            BloodPressure,
            SkinThickness,
            Insulin,
            BMI,
            DiabetesPedigreeFunction,
            Age,
        ]

        # prediction = diabetes_model.predict([input_data])
        columns = [
            "Pregnancies",
            "Glucose",
            "BloodPressure",
            "SkinThickness",
            "Insulin",
            "BMI",
            "DiabetesPedigreeFunction",
            "Age",
        ]
        input_df = pd.DataFrame([input_data], columns=columns)
        input_df[["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]] = (
            input_df[
                ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]
            ].replace(0, np.nan)
        )
        input_df = imputer.transform(input_df)
        prediction = diabetes_model.predict(input_df)

        st.session_state["current_input"] = input_data
        st.session_state["prediction"] = int(prediction[0])
        st.session_state["test_type"] = "diabetes"

        if prediction[0] == 1:
            st.error("High likelihood of Diabetes detected.")
        else:
            st.success("Low likelihood of Diabetes detected.")

        st.session_state["prediction_done"] = True


elif test_type == "Heart Disease Risk Assessment":

    st.subheader("Heart Disease Risk Assessment")

    col1, col2, col3 = st.columns(3)

    with col1:
        age = st.number_input("Age", min_value=1, max_value=120, step=1)

    with col2:
        sex = st.selectbox(
            "Sex", options=[0, 1], format_func=lambda x: "Female" if x == 0 else "Male"
        )

    with col3:
        cp = st.selectbox(
            "Chest Pain Type",
            options=[0, 1, 2, 3],
            format_func=lambda x: {
                0: "Typical Angina",
                1: "Atypical Angina",
                2: "Non-anginal Pain",
                3: "Asymptomatic",
            }[x],
        )

    with col1:
        trestbps = st.number_input(
            "Resting Blood Pressure (mm Hg)",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col2:
        chol = st.number_input(
            "Serum Cholesterol (mg/dL)",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col3:
        fbs = st.selectbox(
            "Fasting Blood Sugar > 120 mg/dL",
            options=[0, 1],
            format_func=lambda x: "Yes" if x == 1 else "No",
        )

    with col1:
        restecg = st.selectbox(
            "Resting ECG Results",
            options=[0, 1, 2],
            format_func=lambda x: {
                0: "Normal",
                1: "ST-T Wave Abnormality",
                2: "Left Ventricular Hypertrophy",
            }[x],
        )

    with col2:
        thalach = st.number_input(
            "Maximum Heart Rate Achieved",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col3:
        exang = st.selectbox(
            "Exercise Induced Angina",
            options=[0, 1],
            format_func=lambda x: "Yes" if x == 1 else "No",
        )

    with col1:
        oldpeak = st.number_input(
            "ST Depression Induced by Exercise",
            min_value=0.0,
            value=None,
            placeholder="Enter value",
        )

    with col2:
        slope = st.selectbox(
            "Slope of Peak Exercise ST Segment",
            options=[0, 1, 2],
            format_func=lambda x: {
                0: "Upsloping",
                1: "Flat",
                2: "Downsloping",
            }[x],
        )

    with col3:
        ca = st.selectbox("Number of Major Vessels (0–4)", options=[0, 1, 2, 3, 4])

    with col1:
        thal = st.selectbox(
            "Thalassemia",
            options=[0, 1, 2, 3],
            format_func=lambda x: {
                0: "Unknown / Not Reported",
                1: "Normal",
                2: "Fixed Defect",
                3: "Reversible Defect",
            }[x],
        )

    if st.button("Run Heart Prediction"):

        input_data = [
            age,
            sex,
            cp,
            trestbps,
            chol,
            fbs,
            restecg,
            thalach,
            exang,
            oldpeak,
            slope,
            ca,
            thal,
        ]

        input_df = pd.DataFrame([input_data], columns=columns)
        prediction = heart_disease_model.predict(input_df)

        st.session_state["current_input"] = input_data
        st.session_state["prediction"] = int(prediction[0])
        st.session_state["test_type"] = "heart"

        if prediction[0] == 1:
            st.error("High likelihood of Heart Disease detected.")
        else:
            st.success("Low likelihood of Heart Disease detected.")

        st.session_state["prediction_done"] = True

if st.session_state.get("prediction_done"):

    st.markdown("---")

    if st.button("Generate Clinical Insights"):
        st.switch_page("pages/clinical_insights.py")
