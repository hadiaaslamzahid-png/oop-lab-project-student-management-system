import streamlit as st
import json
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Student Search & Filter",
    page_icon="🔍",
    layout="wide"
)

# ---------------- DATA FILE ----------------
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "students.json"


# ---------------- LOAD STUDENTS ----------------
def load_students():

    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            st.error("Invalid student data format.")
            return None

        return data

    except json.JSONDecodeError:
        st.error("Student JSON file is corrupted.")
        return None

    except OSError as error:
        st.error(f"Unable to read file: {error}")
        return None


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
div[data-baseweb="input"] input,
div[data-baseweb="select"] > div {
    background: white !important;
    color: #172b4d !important;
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
🔍 Search & Filter Students
</h1>
<p style="color:white !important;">
Find student records quickly and easily.
</p>
</div>
""", unsafe_allow_html=True)


# ---------------- GET RECORDS ----------------
students = load_students()

if students is None:
    st.stop()

if not students:
    st.info("No student records found. Add students first.")
    st.stop()


# ---------------- SEARCH AND FILTER ----------------
st.subheader("Search Student Records")

col1, col2, col3 = st.columns(3)

with col1:
    keyword = st.text_input(
        "Search by Name or Roll Number",
        placeholder="Enter name or roll number"
    )

with col2:
    department_list = sorted(set(
        str(s.get("department", ""))
        for s in students
        if s.get("department")
    ))

    selected_department = st.selectbox(
        "Select Department",
        ["All Departments"] + department_list
    )

with col3:
    semester_list = sorted(set(
        str(s.get("semester", ""))
        for s in students
        if s.get("semester") is not None
    ))

    selected_semester = st.selectbox(
        "Select Semester",
        ["All Semesters"] + semester_list
    )


# ---------------- APPLY SEARCH ----------------
results = []

for student in students:

    name = str(student.get("name", "")).casefold()
    roll = str(student.get("roll_no", "")).casefold()
    department = str(student.get("department", ""))
    semester = str(student.get("semester", ""))

    matches_keyword = (
        not keyword.strip()
        or keyword.strip().casefold() in name
        or keyword.strip().casefold() in roll
    )

    matches_department = (
        selected_department == "All Departments"
        or department == selected_department
    )

    matches_semester = (
        selected_semester == "All Semesters"
        or semester == selected_semester
    )

    if (
        matches_keyword
        and matches_department
        and matches_semester
    ):
        results.append(student)


# ---------------- DISPLAY RESULTS ----------------
st.divider()

col1, col2 = st.columns(2)

with col1:
    st.metric("Total Students", len(students))

with col2:
    st.metric("Matching Students", len(results))

st.subheader("Search Results")

if results:

    st.success(f"{len(results)} student record(s) found.")

    st.dataframe(
        results,
        use_container_width=True,
        hide_index=True
    )

else:
    st.warning("No matching student records found.")


# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Student Management System | "
    "Search & Filter Module | Python | Streamlit | JSON"
)