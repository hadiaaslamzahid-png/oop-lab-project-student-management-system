
import streamlit as st
import json
from pathlib import Path
from datetime import date

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Attendance Management System",
    page_icon="📅",
    layout="wide"
)

# ---------------- PATH CONFIGURATION ----------------
BASE_DIR = Path(__file__).resolve().parent

# Look for the existing student database in this folder
# and its parent folders.
def find_student_file():

    current = BASE_DIR

    for _ in range(4):
        candidate = current / "data" / "students.json"

        if candidate.exists():
            try:
                with open(candidate, "r", encoding="utf-8") as file:
                    data = json.load(file)

                if isinstance(data, list) and len(data) > 0:
                    return candidate

            except (OSError, json.JSONDecodeError):
                pass

        current = current.parent

    # Default location if no populated file is found
    return BASE_DIR / "data" / "students.json"


STUDENT_FILE = find_student_file()
DATA_DIR = BASE_DIR / "data"
ATTENDANCE_FILE = DATA_DIR / "attendance.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)


# ---------------- JSON FUNCTIONS ----------------
def load_json(file_path):

    if not file_path.exists():
        return []

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if isinstance(data, list):
            return data

        return None

    except (json.JSONDecodeError, OSError):
        return None


def save_json(file_path, data):

    temp_file = file_path.with_name(file_path.name + ".tmp")

    try:
        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        temp_file.replace(file_path)
        return True

    except OSError as error:
        st.error(f"Unable to save: {error}")
        return False


# ---------------- STUDENT RECORDS ----------------
def load_students():

    if not STUDENT_FILE.exists():
        return None

    data = load_json(STUDENT_FILE)

    if data is None:
        return None

    valid_students = []

    for student in data:

        if not isinstance(student, dict):
            continue

        roll = str(student.get("roll_no", "")).strip()
        name = str(student.get("name", "")).strip()

        if roll and name:
            valid_students.append({
                "roll_no": roll,
                "name": name,
                "department": student.get("department", ""),
                "semester": student.get("semester", "")
            })

    return valid_students


# ---------------- ATTENDANCE CLASS ----------------
class AttendanceManager:

    def load_attendance(self):
        return load_json(ATTENDANCE_FILE)

    def mark_attendance(self, student, attendance_date, status):

        records = self.load_attendance()

        if records is None:
            return False, "Attendance file is invalid."

        roll = str(student["roll_no"]).strip().casefold()
        date_value = attendance_date.isoformat()

        # Update existing attendance for the same student and date
        for record in records:

            old_roll = str(
                record.get("roll_no", "")
            ).strip().casefold()

            if (
                old_roll == roll
                and record.get("date") == date_value
            ):

                record["name"] = student["name"]
                record["status"] = status

                if save_json(ATTENDANCE_FILE, records):
                    return True, "Attendance updated successfully."

                return False, "Unable to update attendance."

        # Save new attendance
        records.append({
            "roll_no": student["roll_no"],
            "name": student["name"],
            "date": date_value,
            "status": status
        })

        if save_json(ATTENDANCE_FILE, records):
            return True, "Attendance marked successfully."

        return False, "Unable to save attendance."

    def summary(self, roll_no):

        records = self.load_attendance()

        if records is None:
            return None

        roll = str(roll_no).strip().casefold()

        student_records = [
            record for record in records
            if str(record.get("roll_no", "")).strip().casefold() == roll
        ]

        total = len(student_records)

        present = sum(
            record.get("status") == "Present"
            for record in student_records
        )

        absent = sum(
            record.get("status") == "Absent"
            for record in student_records
        )

        percentage = (
            present / total * 100 if total else 0
        )

        return {
            "total": total,
            "present": present,
            "absent": absent,
            "percentage": percentage
        }


# ---------------- DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background-color: #f4f7fb;
    color: #172b4d;
}
h1, h2, h3, p, label {
    color: #172b4d !important;
}
[data-testid="stWidgetLabel"] p {
    color: #172b4d !important;
    font-weight: 600 !important;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #dce4ef;
}
[data-testid="stForm"] {
    background: white;
    padding: 20px;
    border-radius: 12px;
}
div[data-baseweb="input"] input,
div[data-baseweb="select"] > div {
    background: white !important;
    color: #172b4d !important;
}
div.stButton > button,
div.stFormSubmitButton > button {
    background: #17365d !important;
    color: white !important;
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown("""
<div style="
background:linear-gradient(110deg,#17365d,#244f7d);
padding:25px;
border-radius:15px;
margin-bottom:20px;">
<h1 style="color:white !important;">
📅 Attendance Management System
</h1>
<p style="color:white !important;">
Manage student attendance efficiently.
</p>
</div>
""", unsafe_allow_html=True)


# ---------------- LOAD STUDENTS ----------------
students = load_students()

# Show actual database path for verification
with st.expander("Database Connection Information"):
    st.write("Student Database:")
    st.code(str(STUDENT_FILE))
    st.write("Database Exists:", STUDENT_FILE.exists())
    st.write("Attendance Database:")
    st.code(str(ATTENDANCE_FILE))


if students is None:
    st.error(
        "Student database could not be read. "
        "Please check the students.json file."
    )
    st.stop()

if not students:
    st.warning(
        "No students found in the connected database. "
        "Check the database path above."
    )
    st.stop()


# ---------------- INITIALIZE ----------------
manager = AttendanceManager()

student_options = {
    f'{s["roll_no"]} - {s["name"]}': s
    for s in students
}


# ---------------- DASHBOARD ----------------
records = manager.load_attendance()

if records is None:
    st.error("Attendance database is invalid.")
    st.stop()

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Students", len(students))

with col2:
    st.metric("Attendance Records", len(records))

with col3:
    present_count = sum(
        r.get("status") == "Present" for r in records
    )
    st.metric("Present Entries", present_count)

st.divider()


# ---------------- NAVIGATION ----------------
page = st.radio(
    "Select Operation",
    [
        "Mark Attendance",
        "View Attendance",
        "Attendance Summary"
    ],
    horizontal=True
)

st.divider()


# ---------------- MARK ATTENDANCE ----------------
if page == "Mark Attendance":

    st.subheader("📝 Mark Student Attendance")

    with st.form("attendance_form"):

        selected = st.selectbox(
            "Select Student",
            list(student_options.keys())
        )

        attendance_date = st.date_input(
            "Attendance Date",
            value=date.today(),
            max_value=date.today()
        )

        status = st.radio(
            "Attendance Status",
            ["Present", "Absent"],
            horizontal=True
        )

        submit = st.form_submit_button(
            "Save Attendance",
            use_container_width=True
        )

        if submit:

            student = student_options[selected]

            success, message = manager.mark_attendance(
                student,
                attendance_date,
                status
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


# ---------------- VIEW ATTENDANCE ----------------
elif page == "View Attendance":

    st.subheader("📋 All Attendance Records")

    records = manager.load_attendance()

    if records:

        keyword = st.text_input(
            "Search by Roll Number or Name"
        )

        selected_date = st.date_input(
            "Filter by Date",
            value=None
        )

        results = records.copy()

        if keyword.strip():

            term = keyword.strip().casefold()

            results = [
                r for r in results
                if term in str(r.get("roll_no", "")).casefold()
                or term in str(r.get("name", "")).casefold()
            ]

        if selected_date is not None:

            results = [
                r for r in results
                if r.get("date") == selected_date.isoformat()
            ]

        st.metric("Matching Records", len(results))

        if results:
            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Attendance",
                data=json.dumps(results, indent=4),
                file_name="attendance_records.json",
                mime="application/json"
            )
        else:
            st.warning("No matching attendance found.")

    else:
        st.info("No attendance has been marked yet.")


# ---------------- ATTENDANCE SUMMARY ----------------
elif page == "Attendance Summary":

    st.subheader("📊 Attendance Summary")

    selected = st.selectbox(
        "Select Student",
        list(student_options.keys())
    )

    student = student_options[selected]

    result = manager.summary(student["roll_no"])

    if result is None:
        st.error("Unable to calculate summary.")

    elif result["total"] == 0:
        st.info("No attendance records for this student.")

    else:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Classes", result["total"])

        with col2:
            st.metric("Present", result["present"])

        with col3:
            st.metric("Absent", result["absent"])

        with col4:
            st.metric(
                "Attendance Percentage",
                f'{result["percentage"]:.2f}%'
            )

        st.progress(result["percentage"] / 100)


# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Student Management System | Attendance Management | "
    "Python OOP | Streamlit | JSON Storage"
)