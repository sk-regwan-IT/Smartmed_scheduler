import os
import pandas as pd
import streamlit as st

from smartmed.csv_store import (
    APPOINTMENTS_FILE,
    APPOINTMENTS_HEADERS,
    DOCTORS_FILE,
    DOCTORS_HEADERS,
    USERS_FILE,
    USERS_HEADERS,
    init_all_csvs,
    read_csv,
)
from smartmed.auth import login_user, register_user
from smartmed.booking import book_appointment, list_available_slots
from smartmed.manage import update_appointment_status
from smartmed.view import get_doctor_appointments, get_patient_appointments, list_doctors
from smartmed.seed import seed_sample_doctors, seed_patients_and_appointments
from smartmed.ai import analyze_appointments
from smartmed.availability import block_slot, unblock_slot, list_blocked_slots
from smartmed.manage import cancel_appointment_by_patient, reschedule_appointment


st.set_page_config(page_title="SmartMed Scheduler", page_icon="🗓️", layout="wide")


def _init():
    init_all_csvs()
    seed_sample_doctors()
    seed_patients_and_appointments()
    if "user" not in st.session_state:
        st.session_state.user = None


def _require_login():
    st.sidebar.header("Account")
    login_tab, register_tab = st.sidebar.tabs(["Login", "Register"])

    with login_tab:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", type="primary"):
            ok, msg, user = login_user(email, password)
            if ok:
                st.session_state.user = user
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    with register_tab:
        role = st.selectbox("Role", ["patient", "doctor"], index=0)
        name = st.text_input("Name", key="reg_name")
        email_r = st.text_input("Email", key="reg_email")
        password_r = st.text_input("Password", type="password", key="reg_password")
        specialty = ""
        location = ""
        if role == "doctor":
            specialty = st.text_input("Specialty")
            location = st.text_input("Location")
        if st.button("Register"):
            ok, msg = register_user(name, email_r, password_r, role, specialty, location)
            if ok:
                st.success(msg)
            else:
                st.error(msg)


def _patient_ui(user):
    st.sidebar.write(f"Logged in as: {user.get('name')} (Patient)")
    if st.sidebar.button("Log out"):
        st.session_state.user = None
        st.rerun()

    tabs = st.tabs(["View Doctors", "Book Appointment", "My Appointments", "Analyze"])

    with tabs[0]:
        st.subheader("Search Doctors")
        doctors = read_csv(DOCTORS_FILE, DOCTORS_HEADERS)
        specialties = sorted({d.get("specialty", "") for d in doctors if d.get("specialty")})
        locations = sorted({d.get("location", "") for d in doctors if d.get("location")})
        s = st.selectbox("Specialty", ["(Any)"] + specialties)
        l = st.selectbox("Location", ["(Any)"] + locations)
        filt_s = "" if s == "(Any)" else s
        filt_l = "" if l == "(Any)" else l
        rows = list_doctors(filt_s, filt_l)
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8"),
                file_name="doctors.csv",
                mime="text/csv",
            )

    with tabs[1]:
        st.subheader("Book an Appointment")
        doctors = list_doctors()
        doc_labels = [f"{d.get('name')} — {d.get('specialty')} ({d.get('location')}) [{d.get('availability')}]" for d in doctors]
        selected_idx = st.selectbox("Doctor", list(range(len(doctors))), format_func=lambda i: doc_labels[i] if doctors else "", disabled=(len(doctors) == 0))
        date = st.date_input("Date")
        date_str = date.strftime("%Y-%m-%d")
        chosen_time = ""
        if doctors:
            doctor_id = doctors[selected_idx].get("doctor_id", "")
            slots = list_available_slots(doctor_id, date_str)
            chosen_time = st.selectbox("Time", options=slots)
            notes = st.text_input("Notes (optional)")
            if st.button("Book", type="primary", disabled=(not slots)):
                ok, msg, _row = book_appointment(
                    patient_id=user.get("user_id", ""),
                    doctor_id=doctor_id,
                    date=date_str,
                    time_str=chosen_time,
                    notes=notes,
                )
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

    with tabs[2]:
        st.subheader("My Appointments")
        appts = get_patient_appointments(user.get("user_id", ""))
        df = pd.DataFrame(appts)
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8"),
                file_name="my_appointments.csv",
                mime="text/csv",
            )
            # Cancel and reschedule controls
            appt_labels = [f"{a.get('date')} {a.get('time')} — {a.get('status')} (id: {a.get('appointment_id')})" for a in appts]
            idx = st.selectbox("Select appointment", list(range(len(appts))) if appts else [], format_func=lambda i: appt_labels[i] if appts else "")
            if appts:
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Cancel Appointment", type="secondary"):
                        ok, msg = cancel_appointment_by_patient(user.get("user_id", ""), appts[idx].get("appointment_id", ""))
                        st.success(msg) if ok else st.error(msg)
                with col2:
                    st.write("Reschedule")
                    new_date = st.date_input("New date", key="resched_date")
                    nd = new_date.strftime("%Y-%m-%d")
                    doctor_id = appts[idx].get("doctor_id", "")
                    slots = list_available_slots(doctor_id, nd)
                    new_time = st.selectbox("New time", options=slots, key="resched_time")
                    if st.button("Confirm Reschedule", type="primary"):
                        ok, msg = reschedule_appointment(user.get("user_id", ""), "patient", appts[idx].get("appointment_id", ""), nd, new_time)
                        st.success(msg) if ok else st.error(msg)

    with tabs[3]:
        st.subheader("Analyze")
        q = st.text_input("Ask a question (e.g., 'Show me the busiest day this week')")
        if st.button("Analyze") and q.strip():
            with st.spinner("Analyzing..."):
                st.write(analyze_appointments(q))


def _doctor_ui(user):
    st.sidebar.write(f"Logged in as: {user.get('name')} (Doctor)")
    if st.sidebar.button("Log out"):
        st.session_state.user = None
        st.rerun()

    tabs = st.tabs(["My Schedule", "Manage Appointments", "Analyze"])

    with tabs[0]:
        st.subheader("My Schedule")
        appts = get_doctor_appointments(user.get("user_id", ""))
        df = pd.DataFrame(appts)
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8"),
                file_name="my_schedule.csv",
                mime="text/csv",
            )

    with tabs[1]:
        st.subheader("Manage Appointments")
        appts = get_doctor_appointments(user.get("user_id", ""))
        if not appts:
            st.info("No appointments to manage.")
        else:
            appt_labels = [f"{a.get('date')} {a.get('time')} — {a.get('status')} (id: {a.get('appointment_id')})" for a in appts]
            idx = st.selectbox("Select appointment", list(range(len(appts))), format_func=lambda i: appt_labels[i])
            new_status = st.selectbox("New status", ["Confirmed", "Completed", "Cancelled"])
            if st.button("Update Status", type="primary"):
                ok, msg = update_appointment_status(appts[idx].get("appointment_id", ""), new_status)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)
            st.divider()
            st.write("Reschedule Appointment")
            new_date = st.date_input("New date", key="doc_resched_date")
            nd = new_date.strftime("%Y-%m-%d")
            doctor_id = user.get("user_id", "")
            slots = list_available_slots(doctor_id, nd)
            new_time = st.selectbox("New time", options=slots, key="doc_resched_time")
            if st.button("Confirm Reschedule", key="doc_resched_btn"):
                ok, msg = reschedule_appointment(doctor_id, "doctor", appts[idx].get("appointment_id", ""), nd, new_time)
                st.success(msg) if ok else st.error(msg)

    with tabs[2]:
        st.subheader("Analyze")
        q = st.text_input("Ask a question (e.g., 'What is my busiest day?')")
        if st.button("Analyze", key="analyze_doc") and q.strip():
            with st.spinner("Analyzing..."):
                st.write(analyze_appointments(q))
        # Basic chart: appointments per day
        appts = get_doctor_appointments(user.get("user_id", ""))
        if appts:
            import altair as alt
            df = pd.DataFrame(appts)
            chart = alt.Chart(df).mark_bar().encode(
                x=alt.X('date:N', title='Date'),
                y=alt.Y('count()', title='Appointments'),
            )
            st.altair_chart(chart, use_container_width=True)

    # Availability management
    st.markdown("---")
    st.subheader("Manage Availability")
    date = st.date_input("Date to manage", key="avail_date")
    dstr = date.strftime("%Y-%m-%d")
    slots = list_available_slots(user.get("user_id", ""), dstr)  # currently available slots
    # Show blocked list and controls
    st.write("Blocked slots on this date:")
    blocked = list_blocked_slots(user.get("user_id", ""), dstr)
    st.write(", ".join(blocked) if blocked else "(none)")
    col1, col2 = st.columns(2)
    with col1:
        block_time = st.selectbox("Block slot", options=[s for s in slots], key="block_time")
        if st.button("Block", key="block_btn"):
            ok, msg = block_slot(user.get("user_id", ""), dstr, block_time)
            st.success(msg) if ok else st.error(msg)
    with col2:
        unblock_time = st.selectbox("Unblock slot", options=blocked if blocked else [""], key="unblock_time")
        if st.button("Unblock", key="unblock_btn") and unblock_time:
            ok, msg = unblock_slot(user.get("user_id", ""), dstr, unblock_time)
            st.success(msg) if ok else st.error(msg)


def main():
    _init()
    st.title("SmartMed Scheduler 🗓️")
    st.caption("Book and manage medical appointments using simple CSV storage.")

    if not st.session_state.user:
        _require_login()
        return

    user = st.session_state.user
    if user.get("role") == "patient":
        _patient_ui(user)
    else:
        _doctor_ui(user)


if __name__ == "__main__":
    main()


