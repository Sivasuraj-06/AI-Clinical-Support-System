import json
from datetime import datetime
import streamlit as st
from psycopg2.extras import Json
from rag.med_chat import ask_question
from db_config import get_connection
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(layout="wide")

# -----------------------------
# HIDE SIDEBAR
# -----------------------------

st.markdown(
    """
<style>
section[data-testid="stSidebar"] {display: none;}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------
# VALIDATION
# -----------------------------

if "active_case" not in st.session_state:
    st.switch_page("app.py")

if "prediction_done" not in st.session_state:
    st.switch_page("app.py")

st.title("Clinical Insights")

patient_id = st.session_state["active_case"]
current_input = st.session_state.get("current_input", {})
prediction = st.session_state.get("prediction", None)
test_type = st.session_state.get("test_type", "")

# -----------------------------
# INTERPRET MODEL PREDICTION
# -----------------------------

if test_type == "diabetes":
    prediction_label = (
        "High likelihood of Diabetes"
        if prediction == 1
        else "Low likelihood of Diabetes"
    )

elif test_type == "heart":
    prediction_label = (
        "High likelihood of Heart Disease"
        if prediction == 1
        else "Low likelihood of Heart Disease"
    )

else:
    prediction_label = "Prediction unavailable"

# -----------------------------
# CHAT STATE INIT
# -----------------------------

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

if "initial_generated" not in st.session_state:

    structured_prompt = f"""
You are a clinical decision support assistant.

Generate a structured clinical report with EXACTLY the following sections:

1. Clinical Interpretation
2. Risk Explanation
3. Trend Analysis (if previous visits exist)
4. Preventive Recommendations
5. Follow-Up Plan
6. Final Impression (MAX 3–4 sentences, concise and clinically precise)

Do NOT repeat raw numeric predictions.
Do NOT exceed 250 words total.

Test Type: {test_type}
Current Test Values: {current_input}
Model Risk Assessment: {prediction_label}
"""

    with st.spinner("Analyzing patient data..."):

        answer, _, ai_msg = ask_question(
            structured_prompt,
            patient_id,
            st.session_state["chat_history"],
        )

    # Only store AI response (no fake user message)
    st.session_state["chat_history"].append(ai_msg)

    st.session_state["initial_generated"] = True

# -----------------------------
# DISPLAY CHAT HISTORY
# -----------------------------

for msg in st.session_state["chat_history"]:

    if isinstance(msg, AIMessage):
        role = "assistant"
    elif isinstance(msg, HumanMessage):
        role = "user"
    else:
        continue

    with st.chat_message(role):
        st.write(msg.content)

# -----------------------------
# FOLLOW-UP CHAT
# -----------------------------

user_input = st.chat_input("Ask a follow-up clinical question...")

if user_input:

    # show doctor message immediately
    with st.chat_message("user"):
        st.write(user_input)

    # show loading while model runs
    with st.spinner("Generating clinical insight..."):

        answer, human_msg, ai_msg = ask_question(
            user_input,
            patient_id,
            st.session_state["chat_history"],
        )

    # store messages
    st.session_state["chat_history"].append(human_msg)
    st.session_state["chat_history"].append(ai_msg)

    # show response
    with st.chat_message("assistant"):
        st.write(answer)

# -----------------------------
# SAVE VISIT
# -----------------------------

st.markdown("---")

if st.button("Approve & Save Visit"):

    full_response = ""

    for msg in reversed(st.session_state["chat_history"]):
        if isinstance(msg, AIMessage):
            full_response = msg.content
            break

    if "Final Impression" in full_response:
        final_impression = full_response.split("Final Impression")[-1].strip()
    else:
        final_impression = full_response[:300]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO visits(
            case_id,
            visit_timestamp,
            test_type,
            input_values,
            model_risk_assessment,
            final_clinical_impression
        )
        VALUES (%s,%s,%s,%s,%s,%s)
        """,
        (
            patient_id,
            datetime.now(),
            test_type,
            Json(current_input),
            prediction_label,
            final_impression,
        ),
    )

    conn.commit()
    cursor.close()
    conn.close()

    st.success("Visit successfully saved.")

    # reset session
    st.session_state.pop("prediction_done", None)
    st.session_state.pop("chat_history", None)
    st.session_state.pop("initial_generated", None)
