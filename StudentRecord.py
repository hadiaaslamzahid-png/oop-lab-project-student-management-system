import streamlit as st
import json
import re
from pathlib import Path

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Student Record Management System",
    page_icon="🎓",
    layout="wide"
)

# ---------------- FILE STORAGE ----------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_FILE = DATA_DIR / "students.json"

DATA_DIR.mkdir(parents=True, exist_ok=True)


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
div[data-baseweb="input"] input {
    background: white !important;
    color: #172b4d !important;
}
div[data-baseweb="select"] > div {
    background: white !important;
    color: #172b4d !important;
}
[data-testid="stForm"] {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #dce4ef;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #dce4ef;
}
div.stButton > button,
div.stFormSubmitButton > button,
div.stDownloadButton > button {
    background: #17365d !important;
    color: white !important;
    border-radius: 8px;
    font-weight: bold;
}
div.stButton > button:hover {
    background: #c99a2e !important;
}
[data-testid="stRadio"] label {
    color: #172b4d !important;
}
</style>
""", unsafe_allow_html=True)


# ---------------- STUDENT MANAGER ----------------
class StudentManager:

    def __init__(self):
        if not DATA_FILE.exists():
            self.save_students([])

    # Normalize roll numbers for reliable comparison
    def normalize_roll(self, roll_no):
        return str(roll_no).strip().casefold()

    # Load student records
    def load_students(self):

        if not DATA_FILE.exists():
            return []

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                students = json.load(file)

            if not isinstance(students, list):
                raise ValueError("JSON data must be a list.")

            for student in students:
                if not isinstance(student, dict):
                    raise ValueError("Invalid student record found.")

            return students

        except json.JSONDecodeError:
            st.error(
                "Student data file is corrupted. "
                "Please check students.json."
            )
            return None

        except (OSError, ValueError) as error:
            st.error(f"Unable to load records: {error}")
            return None

    # Save records safely
    def save_students(self, students):

        temp_file = DATA_DIR / "students.tmp"

        try:
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(
                    students,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            temp_file.replace(DATA_FILE)
            return True

        except OSError as error:
            st.error(f"Unable to save records: {error}")
            return False

    # Find duplicate roll number
    def find_duplicate(self, students, roll_no):

        new_roll = self.normalize_roll(roll_no)

        for student in students:

            old_roll = self.normalize_roll(
                student.get("roll_no", "")
            )

            if old_roll == new_roll:
                return student

        return None

    # Add student
    def add_student(self, student):

        students = self.load_students()

        if students is None:
            return False, "Unable to read student records."

        duplicate = self.find_duplicate(
            students,
            student["roll_no"]
        )

        if duplicate:
            return False, (
                f"Roll Number {student['roll_no']} already exists "
                f"for {duplicate.get('name', 'Unknown Student')}."
            )

        students.append(student)

        if self.save_students(students):
            return True, "Student added successfully."

        return False, "Unable to save student."

    # Update student
    def update_student(self, roll_no, updated_data):

        students = self.load_students()

        if students is None:
            return False, "Unable to read student records."

        target_roll = self.normalize_roll(roll_no)

        for student in students:

            if self.normalize_roll(
                student.get("roll_no", "")
            ) == target_roll:

                student.update(updated_data)

                if self.save_students(students):
                    return True, "Student updated successfully."

                return False, "Unable to update record."

        return False, "Student not found."

    # Delete student
    def delete_student(self, roll_no):

        students = self.load_students()

        if students is None:
            return False, "Unable to read student records."

        target_roll = self.normalize_roll(roll_no)

        updated_students = [
            student for student in students
            if self.normalize_roll(
                student.get("roll_no", "")
            ) != target_roll
        ]

        if len(updated_students) == len(students):
            return False, "Student not found."

        if self.save_students(updated_students):
            return True, "Student deleted successfully."

        return False, "Unable to delete record."

    # Search student
    def search_student(self, keyword):

        students = self.load_students()

        if students is None:
            return None

        keyword = keyword.strip().casefold()

        return [
            student for student in students
            if keyword in str(
                student.get("roll_no", "")
            ).casefold()
            or keyword in str(
                student.get("name", "")
            ).casefold()
        ]


# ---------------- INITIALIZE ----------------
manager = StudentManager()

DEPARTMENTS = [
    "Artificial Intelligence",
    "Computer Science",
    "Software Engineering",
    "Information Technology"
]


# ---------------- VALIDATION ----------------
def valid_email(email):
    return (
        not email or
        re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ) is not None
    )


def valid_phone(phone):
    return (
        not phone or
        re.fullmatch(
            r"[0-9+\-\s]{7,20}",
            phone
        ) is not None
    )


# ---------------- HEADER ----------------
st.markdown("""
<div style="
background:linear-gradient(110deg,#17365d,#244f7d);
padding:25px;
border-radius:15px;
margin-bottom:20px;">
<h1 style="color:white !important;">
🎓 Student Record Management System
</h1>
<p style="color:white !important;">
Manage student information efficiently and professionally.
</p>
</div>
""", unsafe_allow_html=True)


# ---------------- STORAGE INFORMATION ----------------
with st.expander("Storage Information"):

    st.write("**Current JSON file location:**")
    st.code(str(DATA_FILE.resolve()))

    st.write("**Storage file exists:**", DATA_FILE.exists())


# ---------------- LOAD DASHBOARD DATA ----------------
students = manager.load_students()

if students is None:
    st.error("Application stopped to protect existing student data.")
    st.stop()


# ---------------- DASHBOARD ----------------
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Students", len(students))

with col2:
    departments = set(
        s.get("department", "") for s in students
    )
    st.metric("Departments", len(departments))

with col3:
    semesters = set(
        s.get("semester") for s in students
    )
    st.metric("Active Semesters", len(semesters))


st.divider()


# ---------------- NAVIGATION ----------------
st.subheader("Manage Student Records")

page = st.radio(
    "Select Operation",
    [
        "Add Student",
        "View Students",
        "Search Student",
        "Update Student",
        "Delete Student"
    ],
    horizontal=True
)

st.divider()


# ---------------- ADD STUDENT ----------------
if page == "Add Student":

    st.subheader("➕ Add New Student")

    with st.form("add_student_form"):

        col1, col2 = st.columns(2)

        with col1:
            roll_no = st.text_input("Roll Number *")
            name = st.text_input("Student Name *")
            email = st.text_input("Email Address")

        with col2:
            phone = st.text_input("Phone Number")

            department = st.selectbox(
                "Department",
                DEPARTMENTS
            )

            semester = st.selectbox(
                "Semester",
                range(1, 9)
            )

        submit = st.form_submit_button(
            "Save Student",
            use_container_width=True
        )

        if submit:

            roll_no = roll_no.strip()
            name = name.strip()
            email = email.strip()
            phone = phone.strip()

            if not roll_no or not name:
                st.error(
                    "Roll number and student name are required."
                )

            elif not valid_email(email):
                st.error("Enter a valid email address.")

            elif not valid_phone(phone):
                st.error("Enter a valid phone number.")

            else:

                student = {
                    "roll_no": roll_no,
                    "name": name,
                    "email": email,
                    "phone": phone,
                    "department": department,
                    "semester": semester
                }

                success, message = manager.add_student(student)

                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)


# ---------------- VIEW STUDENTS ----------------
elif page == "View Students":

    st.subheader("📋 All Student Records")

    students = manager.load_students()

    if students is None:
        st.error("Unable to display records.")

    elif students:

        st.dataframe(
            students,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Student Records",
            data=json.dumps(
                students,
                indent=4,
                ensure_ascii=False
            ),
            file_name="student_records.json",
            mime="application/json"
        )

    else:
        st.info("No student records available.")


# ---------------- SEARCH STUDENT ----------------
elif page == "Search Student":

    st.subheader("🔍 Search Student")

    keyword = st.text_input(
        "Enter name or roll number"
    )

    if keyword.strip():

        results = manager.search_student(keyword)

        if results is None:
            st.error("Unable to search records.")

        elif results:
            st.success(
                f"{len(results)} record(s) found."
            )

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.warning("No matching student found.")


# ---------------- UPDATE STUDENT ----------------
elif page == "Update Student":

    st.subheader("✏️ Update Student Record")

    students = manager.load_students()

    if students is None:
        st.error("Unable to load records.")

    elif students:

        roll_numbers = [
            str(s.get("roll_no", ""))
            for s in students
        ]

        selected_roll = st.selectbox(
            "Select Roll Number",
            roll_numbers
        )

        selected = next(
            s for s in students
            if str(s.get("roll_no", "")) == selected_roll
        )

        with st.form("update_form"):

            col1, col2 = st.columns(2)

            with col1:

                new_name = st.text_input(
                    "Student Name",
                    value=selected.get("name", "")
                )

                new_email = st.text_input(
                    "Email",
                    value=selected.get("email", "")
                )

                new_phone = st.text_input(
                    "Phone",
                    value=selected.get("phone", "")
                )

            with col2:

                old_department = selected.get(
                    "department",
                    DEPARTMENTS[0]
                )

                department_index = (
                    DEPARTMENTS.index(old_department)
                    if old_department in DEPARTMENTS
                    else 0
                )

                new_department = st.selectbox(
                    "Department",
                    DEPARTMENTS,
                    index=department_index
                )

                try:
                    semester_index = max(
                        0,
                        min(
                            7,
                            int(selected.get("semester", 1)) - 1
                        )
                    )
                except (TypeError, ValueError):
                    semester_index = 0

                new_semester = st.selectbox(
                    "Semester",
                    range(1, 9),
                    index=semester_index
                )

            update = st.form_submit_button(
                "Update Student",
                use_container_width=True
            )

            if update:

                if not new_name.strip():
                    st.error("Name cannot be empty.")

                elif not valid_email(new_email.strip()):
                    st.error("Enter a valid email.")

                elif not valid_phone(new_phone.strip()):
                    st.error("Enter a valid phone number.")

                else:

                    updated_data = {
                        "name": new_name.strip(),
                        "email": new_email.strip(),
                        "phone": new_phone.strip(),
                        "department": new_department,
                        "semester": new_semester
                    }

                    success, message = manager.update_student(
                        selected_roll,
                        updated_data
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    else:
        st.info("No records available to update.")


# ---------------- DELETE STUDENT ----------------
elif page == "Delete Student":

    st.subheader("🗑️ Delete Student Record")

    students = manager.load_students()

    if students is None:
        st.error("Unable to load records.")

    elif students:

        roll_numbers = [
            str(s.get("roll_no", ""))
            for s in students
        ]

        selected_roll = st.selectbox(
            "Select Roll Number",
            roll_numbers
        )

        selected = next(
            s for s in students
            if str(s.get("roll_no", "")) == selected_roll
        )

        st.warning(
            f"Selected Student: {selected.get('name', '')} "
            f"({selected_roll})"
        )

        confirm = st.checkbox(
            "Confirm deletion of this student record."
        )

        if st.button(
            "Delete Student",
            disabled=not confirm
        ):

            success, message = manager.delete_student(
                selected_roll
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    else:
        st.info("No records available to delete.")


# ---------------- FOOTER ----------------
st.divider()

st.caption(
    "Student Record Management System | "
    "Python OOP | Streamlit | JSON Storage"
)