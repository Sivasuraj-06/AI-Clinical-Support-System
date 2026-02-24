"""import pickle
import streamlit as st
from streamlit_option_menu import option_menu

diabetes_model = pickle.load(open("models/db_model.sav", "rb"))
heart_disease_model = pickle.load(open("models/hd_model.sav", "rb"))

with st.sidebar:
    selected = option_menu(
        "AI-Powered Clinical Decision Intelligence System",
        ["Diabetes Prediction", "Heart Disease Prediction"],
        default_index=0,
    )

if selected == "Diabetes Prediction":
    st.title("Diabetes Risk Assessment (SVM-Based Model)")

    col1, col2, col3 = st.columns(3)

    with col1:
        Pregnancies = st.text_input("Number of Pregnancies")
    with col2:
        Glucose = st.text_input("Glucose Level")
    with col3:
        BloodPressure = st.text_input("Blood Pressure Value")
    with col1:
        SkinThickness = st.text_input("Skin Thickness Value")
    with col2:
        Insulin = st.text_input("Insulin Level")
    with col3:
        BMI = st.text_input("BMI Value")
    with col1:
        DiabetesPedigreeFunction = st.text_input("Diabetes Pedigree Function Value")
    with col2:
        Age = st.text_input("Age of the Person")

    diab_diagnosis = ""

    if st.button("Diabetes Test Result"):
        diab_prediction = diabetes_model.predict(
            [
                [
                    Pregnancies,
                    Glucose,
                    BloodPressure,
                    SkinThickness,
                    Insulin,
                    BMI,
                    DiabetesPedigreeFunction,
                    Age,
                ]
            ]
        )

        if diab_prediction[0] == 1:
            diab_diagnosis = "The person is diabetic."
        else:
            diab_diagnosis = "The person is not diabetic."
    st.success(diab_diagnosis)

if selected == "Heart Disease Prediction":
    st.title("Heart Disease Risk Assessment (SVM-Based Model)")
    col1, col2, col3 = st.columns(3)

    with col1:
        age = st.text_input("Age")

    with col2:
        sex = st.text_input("Sex")

    with col3:
        cp = st.text_input("Chest Pain types")

    with col1:
        trestbps = st.text_input("Resting Blood Pressure")

    with col2:
        chol = st.text_input("Serum Cholestoral in mg/dl")

    with col3:
        fbs = st.text_input("Fasting Blood Sugar > 120 mg/dl")

    with col1:
        restecg = st.text_input("Resting Electrocardiographic results")

    with col2:
        thalach = st.text_input("Maximum Heart Rate achieved")

    with col3:
        exang = st.text_input("Exercise Induced Angina")

    with col1:
        oldpeak = st.text_input("ST depression induced by exercise")

    with col2:
        slope = st.text_input("Slope of the peak exercise ST segment")

    with col3:
        ca = st.text_input("Major vessels colored by flourosopy")

    with col1:
        thal = st.text_input(
            "thal: 0 = normal; 1 = fixed defect; 2 = reversable defect"
        )

    heart_diagnosis = ""

    if st.button("Heart Disease Test Result"):

        user_input = [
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

        user_input = [float(x) for x in user_input]

        heart_prediction = heart_disease_model.predict([user_input])

        if heart_prediction[0] == 1:
            heart_diagnosis = "The person is having heart disease"
        else:
            heart_diagnosis = "The person does not have any heart disease"

    st.success(heart_diagnosis)
"""

import pickle
import streamlit as st
from streamlit_option_menu import option_menu

# Load models
diabetes_model = pickle.load(open("models/db_model.sav", "rb"))
heart_disease_model = pickle.load(open("models/hd_model.sav", "rb"))

with st.sidebar:
    selected = option_menu(
        "AI-Powered Clinical Decision Intelligence System",
        ["Diabetes Prediction", "Heart Disease Prediction"],
        default_index=0,
    )

# ============================
# DIABETES SECTION
# ============================

if selected == "Diabetes Prediction":
    st.title("Diabetes Risk Assessment (SVM-Based Model)")

    col1, col2, col3 = st.columns(3)

    with col1:
        Pregnancies = st.number_input(
            "Number of Pregnancies", min_value=0, max_value=20, step=1
        )

    with col2:
        Glucose = st.number_input("Glucose Level (mg/dL)", min_value=0.0)

    with col3:
        BloodPressure = st.number_input("Blood Pressure (mm Hg)", min_value=0.0)

    with col1:
        SkinThickness = st.number_input("Skin Thickness (mm)", min_value=0.0)

    with col2:
        Insulin = st.number_input("Insulin Level (mu U/ml)", min_value=0.0)

    with col3:
        BMI = st.number_input("BMI", min_value=0.0)

    with col1:
        DiabetesPedigreeFunction = st.number_input(
            "Diabetes Pedigree Function", min_value=0.0
        )

    with col2:
        Age = st.number_input("Age", min_value=1, max_value=120, step=1)

    if st.button("Diabetes Test Result"):

        diab_prediction = diabetes_model.predict(
            [
                [
                    Pregnancies,
                    Glucose,
                    BloodPressure,
                    SkinThickness,
                    Insulin,
                    BMI,
                    DiabetesPedigreeFunction,
                    Age,
                ]
            ]
        )

        if diab_prediction[0] == 1:
            st.error("High likelihood of Diabetes detected.")
        else:
            st.success("Low likelihood of Diabetes detected.")

# ============================
# HEART DISEASE SECTION
# ============================

if selected == "Heart Disease Prediction":
    st.title("Heart Disease Risk Assessment (SVM-Based Model)")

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
        trestbps = st.number_input("Resting Blood Pressure (mm Hg)", min_value=0.0)

    with col2:
        chol = st.number_input("Serum Cholesterol (mg/dL)", min_value=0.0)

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
        thalach = st.number_input("Maximum Heart Rate Achieved", min_value=0.0)

    with col3:
        exang = st.selectbox(
            "Exercise Induced Angina",
            options=[0, 1],
            format_func=lambda x: "Yes" if x == 1 else "No",
        )

    with col1:
        oldpeak = st.number_input("ST Depression Induced by Exercise", min_value=0.0)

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

    if st.button("Heart Disease Test Result"):

        user_input = [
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

        heart_prediction = heart_disease_model.predict([user_input])

        if heart_prediction[0] == 1:
            st.error("High likelihood of Heart Disease detected.")
        else:
            st.success("Low likelihood of Heart Disease detected.")
