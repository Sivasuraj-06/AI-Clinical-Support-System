from datetime import datetime
import streamlit as st
from db_config import get_connection

st.set_page_config(page_title="Contextual Clinical Decision Support", layout="wide")

# -----------------------------
# HIDE SIDEBAR
# -----------------------------

st.markdown(
    """
<style>
section[data-testid="stSidebar"] {display: none;}
.value-box{
    font-size:28px;
    font-weight:600;
    word-wrap: break-word;
}
.label-box{
    font-size:14px;
    color:grey;
    margin-bottom:2px;
}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------
# HEADER
# -----------------------------

st.markdown(
    """
<h1 style='text-align: center; margin-bottom: 0;'>
Patient-Context Clinical Decision Support System
</h1>
<p style='text-align: center; font-size:18px; color: grey;'>
Integrated SVM + Retrieval-Augmented Clinical Support System
</p>
""",
    unsafe_allow_html=True,
)

st.markdown("---")

# -----------------------------
# CENTERED PATIENT LOOKUP
# -----------------------------

col1, col2, col3 = st.columns([1, 2, 1])

with col2:

    st.markdown("### Patient Case Identification")

    case_id_input = st.text_input("Enter Case ID", placeholder="Example: SYN-D-002")

    case_id = case_id_input.strip().upper()

    if case_id:

        conn = get_connection()
        cursor = conn.cursor()

        # -----------------------------
        # CHECK PATIENT EXISTS
        # -----------------------------

        cursor.execute(
            """
            SELECT patient_name, age, gender
            FROM patients
            WHERE case_id = %s
            """,
            (case_id,),
        )

        patient = cursor.fetchone()

        if patient:

            name, age, gender = patient

            st.success("Patient record located.")
            st.session_state["active_case"] = case_id

            # -----------------------------
            # LOAD LAST VISIT
            # -----------------------------

            cursor.execute(
                """
                SELECT visit_timestamp, model_risk_assessment
                FROM visits
                WHERE case_id = %s
                ORDER BY visit_timestamp DESC
                LIMIT 1
                """,
                (case_id,),
            )

            visit = cursor.fetchone()

            if visit:
                last_visit = visit[0]
                last_risk = visit[1]
            else:
                last_visit = "No previous visits"
                last_risk = "-"

            cursor.close()
            conn.close()

            if isinstance(last_visit, datetime):
                last_visit = last_visit.strftime("%Y-%m-%d %H:%M")

            # -----------------------------
            # PATIENT OVERVIEW
            # -----------------------------

            st.markdown("### Patient Overview")

            colA, colB, colC, colD = st.columns([2, 1, 1, 2])

            with colA:
                st.markdown(
                    '<div class="label-box">Patient Name</div>', unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="value-box">{name}</div>', unsafe_allow_html=True
                )

            with colB:
                st.markdown('<div class="label-box">Age</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="value-box">{age}</div>', unsafe_allow_html=True
                )

            with colC:
                st.markdown(
                    '<div class="label-box">Gender</div>', unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="value-box">{gender}</div>', unsafe_allow_html=True
                )

            with colD:
                st.markdown(
                    '<div class="label-box">Last Visit</div>', unsafe_allow_html=True
                )
                st.markdown(
                    f'<div class="value-box">{last_visit}</div>', unsafe_allow_html=True
                )

            st.caption(f"Last Recorded Risk Assessment: {last_risk}")

            st.markdown("")

            if st.button("Proceed to Clinical Test Module", use_container_width=True):
                st.switch_page("pages/test_module.py")

        else:
            cursor.close()
            conn.close()
            st.error("Patient record not found in database.")

st.markdown("---")

# -----------------------------
# FOOTER
# -----------------------------

st.markdown(
    "<p style='text-align:center; font-size:12px; color:grey;'>"
    "Confidential Clinical Decision Support System | "
    "For Authorized Medical Use Only"
    "</p>",
    unsafe_allow_html=True,
)
