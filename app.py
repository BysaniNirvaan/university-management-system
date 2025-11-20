# app.py
import streamlit as st
import mysql.connector
import pandas as pd
from datetime import date
import io

# =========================
# CONFIG: Database credentials
# =========================
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Nirvaan@2005",
    "database": "university_management",
    "auth_plugin": "mysql_native_password"
}

# =========================
# LOGIN SYSTEM
# =========================
def check_login(username, password):
    return username == "Nirvaan" and password == "Nirvaan123"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "menu" not in st.session_state:
    st.session_state.menu = "Dashboard"

# If not logged in → show login
if not st.session_state.logged_in:
    st.set_page_config(page_title="Login", layout="centered")
    st.title("🔐 Login Portal")
    st.markdown("Enter admin credentials to access the University Management System")

    c1, c2 = st.columns([1, 1])
    with c1:
        user = st.text_input("Username")
    with c2:
        pwd = st.text_input("Password", type="password")

    if st.button("Login"):
        if check_login(user, pwd):
            st.session_state.logged_in = True
            st.success("Login successful!")
        else:
            st.error("Invalid username or password")

    st.stop()

# =========================
# DB helper functions
# =========================
def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def run_query(query, params=None):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params or ())
    rows = cur.fetchall()
    conn.close()
    return pd.DataFrame(rows)

def run_cmd(query, params=None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query, params or ())
    conn.commit()
    conn.close()

def safe_int(x):
    try: return int(x)
    except: return 0

def get_departments():
    try:
        return run_query("SELECT Dept_ID, Dept_Name FROM department ORDER BY Dept_Name")
    except:
        return pd.DataFrame(columns=["Dept_ID", "Dept_Name"])

def get_faculty_list():
    try:
        return run_query("""
            SELECT f.Faculty_ID, f.Faculty_Name, f.Dept_ID, d.Dept_Name, f.Email
            FROM faculty f
            LEFT JOIN department d ON f.Dept_ID = d.Dept_ID
            ORDER BY f.Faculty_Name
        """)
    except:
        return pd.DataFrame(columns=["Faculty_ID","Faculty_Name","Dept_ID","Dept_Name","Email"])

# =========================
# SIDEBAR (NEW BUTTON MENU)
# =========================
st.sidebar.markdown("### 👤 Account")
col1, col2 = st.sidebar.columns([1, 1])
with col1:
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.menu = "Dashboard"
with col2:
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("<h3 style='text-align: center; color: #1f77b4;'>📌 Navigation</h3>", unsafe_allow_html=True)

# Organize menu into groups
menu_groups = {
    "🎓 Students": ["Add Student", "View Students"],
    "🏛️ Departments": ["Add Department", "View Departments"],
    "👩‍🏫 Faculty": ["Add Faculty", "View Faculty"],
    "📘 Courses": ["Add Subject", "View Subjects"],
    "🏫 Facilities": ["Add Classroom", "View Classrooms"],
    "💰 Finance": ["Add Payment", "View Payments"],
    "⚙️ Tools": ["Assign", "Relations", "Subject", "Run SQL"],
    "ℹ️ Info": ["About"]
}

# Display grouped navigation
for group_name, items in menu_groups.items():
    with st.sidebar.expander(group_name, expanded=False):
        for item in items:
            if st.button(item, use_container_width=True, key=f"nav_{item}"):
                st.session_state.menu = item

# =========================
# HEADER
# =========================
st.markdown("""
<style>
.header-container {
    display: flex;
    align-items: center;
    gap: 20px;
    padding: 20px 0;
    margin-bottom: 30px;
    border-bottom: 3px solid #1f77b4;
}
.header-icon {
    font-size: 50px;
}
.header-text h1 {
    font-size: 32px;
    font-weight: 700;
    margin: 0;
    color: #1f77b4;
}
.header-text p {
    font-size: 14px;
    color: #666;
    margin: 5px 0 0 0;
}
</style>
<div class='header-container'>
    <div class='header-icon'>🏫</div>
    <div class='header-text'>
        <h1>University Management System</h1>
        <p>Manage students, courses, classrooms, fees & payments</p>
    </div>
</div>
""", unsafe_allow_html=True)

# =========================
# DASHBOARD
# =========================
if st.session_state.menu == "Dashboard":
    st.markdown("""
    <style>
    .dashboard-header {
        text-align: center;
        padding: 20px;
        margin-bottom: 30px;
    }
    .dashboard-header h2 {
        font-size: 28px;
        color: #1f77b4;
        margin-bottom: 10px;
    }
    .dashboard-subtitle {
        font-size: 14px;
        color: #666;
    }
    
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 25px;
        border-radius: 12px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .stat-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    
    .stat-card.students { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
    .stat-card.departments { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }
    .stat-card.faculty { background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); }
    .stat-card.courses { background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); }
    .stat-card.classrooms { background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); }
    .stat-card.payments { background: linear-gradient(135deg, #30cfd0 0%, #330867 100%); }
    
    .stat-icon {
        font-size: 40px;
        display: block;
        margin-bottom: 10px;
    }
    
    .stat-title {
        font-size: 13px;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    
    .stat-value {
        font-size: 32px;
        font-weight: 700;
    }
    </style>
    
    <div class='dashboard-header'>
        <h2>📊 Dashboard Overview</h2>
        <div class='dashboard-subtitle'>Quick insights into your university management system</div>
    </div>
    """, unsafe_allow_html=True)

    # fetch counts
    df_stats = run_query("""
        SELECT
            (SELECT COUNT(*) FROM department) AS dept,
            (SELECT COUNT(*) FROM student)    AS stu,
            (SELECT COUNT(*) FROM faculty)    AS fac,
            (SELECT COUNT(*) FROM course)     AS cou,
            (SELECT COUNT(*) FROM classroom)  AS room,
            (SELECT COUNT(*) FROM payment)    AS pay
    """)

    stats = df_stats.iloc[0].to_dict()

    # First Row of Stats
    r1c1, r1c2, r1c3 = st.columns(3, gap="medium")
    
    with r1c1:
        st.markdown(f"""
        <div class='stat-card students'>
            <span class='stat-icon'>🎓</span>
            <div class='stat-title'>Students</div>
            <div class='stat-value'>{stats['stu']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Details", key="btn_students", use_container_width=True):
            st.session_state.menu = "View Students"

    with r1c2:
        st.markdown(f"""
        <div class='stat-card departments'>
            <span class='stat-icon'>🏛️</span>
            <div class='stat-title'>Departments</div>
            <div class='stat-value'>{stats['dept']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Details", key="btn_depts", use_container_width=True):
            st.session_state.menu = "View Departments"

    with r1c3:
        st.markdown(f"""
        <div class='stat-card faculty'>
            <span class='stat-icon'>👩‍🏫</span>
            <div class='stat-title'>Faculty</div>
            <div class='stat-value'>{stats['fac']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Details", key="btn_faculty", use_container_width=True):
            st.session_state.menu = "View Faculty"

    # Second Row of Stats
    r2c1, r2c2, r2c3 = st.columns(3, gap="medium")
    
    with r2c1:
        st.markdown(f"""
        <div class='stat-card courses'>
            <span class='stat-icon'>📘</span>
            <div class='stat-title'>Subjects</div>
            <div class='stat-value'>{stats['cou']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Details", key="btn_courses", use_container_width=True):
            st.session_state.menu = "View Subjects"

    with r2c2:
        st.markdown(f"""
        <div class='stat-card classrooms'>
            <span class='stat-icon'>🏫</span>
            <div class='stat-title'>Classrooms</div>
            <div class='stat-value'>{stats['room']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Details", key="btn_classrooms", use_container_width=True):
            st.session_state.menu = "View Classrooms"

    with r2c3:
        st.markdown(f"""
        <div class='stat-card payments'>
            <span class='stat-icon'>💰</span>
            <div class='stat-title'>Payments</div>
            <div class='stat-value'>{stats['pay']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Details", key="btn_payments", use_container_width=True):
            st.session_state.menu = "View Payments"

    # Quick Actions
    st.markdown("---")
    st.markdown("<h3 style='text-align: center; color: #1f77b4;'>⚡ Quick Actions</h3>", unsafe_allow_html=True)
    
    qa1, qa2, qa3, qa4 = st.columns(4, gap="small")
    with qa1:
        if st.button("➕ Add Student", use_container_width=True):
            st.session_state.menu = "Add Student"
    with qa2:
        if st.button("➕ Add Faculty", use_container_width=True):
            st.session_state.menu = "Add Faculty"
    with qa3:
        if st.button("📌 Assign", use_container_width=True):
            st.session_state.menu = "Assign"
    with qa4:
        if st.button("🔗 Relations", use_container_width=True):
            st.session_state.menu = "Relations"
# ========== ABOUT ==========
elif st.session_state.menu == "About":
    st.header("📘 About This Project")

    st.markdown("""
    ### 🎓 University Management System — DBMS Mini Project

    This project is a complete **Database Management System application** designed to help universities and colleges 
    manage academic and administrative data in a digital and organized way.

    It combines the power of:

    - **Python (Streamlit)** — for interactive UI  
    - **MySQL Database** — for backend data storage  
    - **SQL Triggers** — for automation  
    - **Secure Admin Login** — ensures only authorized access  

    ---
    ## ✅ Features Included

    ### 🔹 Student Module  
    - Add, view, and search students  
    - Linked with departments  

    ### 🔹 Department Module  
    - Add and manage department data  
    - Assign HOD, set location  

    ### 🔹 Course Module  
    - Create courses with credits  
    - Assign faculty and department  

    ### 🔹 Classroom Module  
    - Manage rooms, buildings & capacity  

    ### 🔹 Payment Module  
    - Add fee payments  
    - SQL trigger blocks > ₹140000  
    - Auto payment date if not entered  

    ### 🔹 Dashboard  
    - Quick clickable tiles for easy navigation  

    ### 🔹 SQL Runner  
    - Execute MySQL commands directly inside the app  

    ---
    ## 🛠 Backend Tables Used

    ```
    student
    department
    faculty
    course
    classroom
    payment
    ```

    ---
    ## 🚀 Why This Project?

    - Real-world DBMS mini project  
    - Combines Python + MySQL beautifully  
    - Demonstrates triggers + joins + UI + admin login  
    - Perfect for college submissions & portfolio  

    ---
    ### 👨‍💻 Technologies  
    - Python  
    - Streamlit  
    - MySQL  
    - SQL Triggers  
    """)

# ========== ADD STUDENT ==========
elif st.session_state.menu == "Add Student":
    st.subheader("➕ Add Student")
    depts = get_departments()
    with st.form("add_student_form"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Name")
            dob = st.date_input("DOB", min_value=date(1900, 1, 1), max_value=date.today())
            gender = st.selectbox("Gender", ["Male","Female","Other"])
        with c2:
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            addr = st.text_input("Address")

        if not depts.empty:
            opts = [f"{int(r.Dept_ID)}: {r.Dept_Name}" for _,r in depts.iterrows()]
            dept_id = int(st.selectbox("Department", opts).split(":")[0])
        else:
            dept_id = int(st.number_input("Dept_ID", min_value=1))

        # Faculty (optional advisor) selection — show only faculty from selected dept
        faculty_df = get_faculty_list()
        faculty_id = None
        if not faculty_df.empty:
            # faculty_df now includes Dept_ID; filter by selected dept_id
            try:
                filtered = faculty_df[faculty_df['Dept_ID'] == int(dept_id)]
            except Exception:
                filtered = faculty_df

            if filtered.empty:
                # fallback to all faculty if none in selected department
                filtered = faculty_df

            # Build options as (id, name) tuples and display only the name
            fac_options = [(int(r.Faculty_ID), r.Faculty_Name) for _, r in filtered.iterrows()]
            if fac_options:
                selected = st.selectbox("Advisor (Faculty)", fac_options, format_func=lambda x: x[1])
                faculty_id = int(selected[0]) if selected is not None else None
            else:
                faculty_id = None

        if st.form_submit_button("Add Student"):
            # Email validation - must contain @ and have valid format
            if email:
                if '@' not in email:
                    st.error("Please enter a valid email address. Email must contain '@' symbol (e.g., prany@gmail.com)")
                elif email.count('@') != 1:
                    st.error("Please enter a valid email address. Email must contain exactly one '@' symbol")
                elif '.' not in email.split('@')[1] if '@' in email else True:
                    st.error("Please enter a valid email address with domain (e.g., prany@gmail.com)")
                else:
                    try:
                        run_cmd("""
                            INSERT INTO student (Student_Name, DOB, Gender, Email, Phone, Address, Dept_ID, Faculty_ID)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                        """, (name, dob.strftime("%Y-%m-%d"), gender, email, phone, addr, dept_id, faculty_id))
                        st.success("Student added successfully!")
                    except Exception as e:
                        st.error(e)
            else:
                st.warning("Please enter an email address")

# ========== ADD DEPARTMENT ==========
elif st.session_state.menu == "Add Department":
    st.subheader("➕ Add Department")
    with st.form("add_department_form"):
        name = st.text_input("Dept_Name")
        hod = st.text_input("HOD_Name")
        loc = st.text_input("Location")

        if st.form_submit_button("Add Department"):
            try:
                run_cmd(
                    "INSERT INTO department (Dept_Name, HOD_Name, Location) VALUES (%s,%s,%s)",
                    (name, hod, loc)
                )
                st.success("Department added successfully!")
            except Exception as e:
                st.error(e)

# ========== ADD SUBJECT (form was previously 'Add Course') ==========
elif st.session_state.menu == "Add Subject":
    st.subheader("➕ Add Subject")
    depts = get_departments()
    faculty = get_faculty_list()

    with st.form("add_course_form"):
        cname = st.text_input("Course_Name")
        credits = int(st.number_input("Credits", min_value=1, step=1))

        dept_id = int(st.selectbox(
            "Department",
            [f"{int(r.Dept_ID)}: {r.Dept_Name}" for _,r in depts.iterrows()]
        ).split(":")[0]) if not depts.empty else int(st.number_input("Dept_ID"))

        faculty_id = int(st.selectbox(
            "Faculty",
            [f"{int(r.Faculty_ID)}: {r.Faculty_Name}" for _,r in faculty.iterrows()]
        ).split(":")[0]) if not faculty.empty else int(st.number_input("Faculty_ID"))

        if st.form_submit_button("Add Subject"):
            try:
                run_cmd("""
                    INSERT INTO course (Course_Name, Credits, Dept_ID, Faculty_ID)
                    VALUES (%s,%s,%s,%s)
                """, (cname, credits, dept_id, faculty_id))
                st.success("Subject added!")
            except Exception as e:
                st.error(e)

# (Removed duplicate Add Subject form — 'Add Course' was renamed to 'Add Subject' above.)

# ========== ADD CLASSROOM ==========
elif st.session_state.menu == "Add Classroom":
    st.subheader("➕ Add Classroom")
    with st.form("add_classroom_form"):
        room = st.text_input("Room Number")
        building = st.text_input("Building")
        capacity = int(st.number_input("Capacity", min_value=1))

        if st.form_submit_button("Add Classroom"):
            try:
                run_cmd("INSERT INTO classroom (room_number, building, capacity) VALUES (%s,%s,%s)",
                        (room, building, capacity))
                st.success("Classroom added successfully!")
            except Exception as e:
                st.error(e)

# ========== ADD FACULTY ==========
elif st.session_state.menu == "Add Faculty":
    st.subheader("➕ Add Faculty")
    depts = get_departments()
    with st.form("add_faculty_form"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Faculty Name")
            designation = st.text_input("Designation (e.g., Professor, Associate Professor)")
        with c2:
            email = st.text_input("Email")
            phone = st.text_input("Phone")

        if not depts.empty:
            opts = [f"{int(r.Dept_ID)}: {r.Dept_Name}" for _,r in depts.iterrows()]
            dept_id = int(st.selectbox("Department", opts).split(":")[0])
        else:
            dept_id = int(st.number_input("Dept_ID", min_value=1))

        if st.form_submit_button("Add Faculty"):
            # Email validation - must contain @ and have valid format
            if email:
                if '@' not in email:
                    st.error("Please enter a valid email address. Email must contain '@' symbol (e.g., prany@gmail.com)")
                elif email.count('@') != 1:
                    st.error("Please enter a valid email address. Email must contain exactly one '@' symbol")
                elif '.' not in email.split('@')[1] if '@' in email else True:
                    st.error("Please enter a valid email address with domain (e.g., prany@gmail.com)")
                else:
                    try:
                        run_cmd("""
                            INSERT INTO faculty (Faculty_Name, Designation, Email, Phone, Dept_ID)
                            VALUES (%s,%s,%s,%s,%s)
                        """, (name, designation, email, phone, dept_id))
                        st.success("Faculty added successfully!")
                    except Exception as e:
                        st.error(e)
            else:
                st.warning("Please enter an email address")

# ========== ADD PAYMENT ==========
elif st.session_state.menu == "Add Payment":
    st.subheader("➕ Add Payment")
    try:
        students = run_query("SELECT Student_ID, Student_Name FROM student ORDER BY Student_Name")
    except:
        students = pd.DataFrame(columns=["Student_ID","Student_Name"])

    with st.form("add_payment_form"):
        sid = int(st.selectbox(
            "Student",
            [f"{int(r.Student_ID)}: {r.Student_Name}" for _,r in students.iterrows()]
        ).split(":")[0]) if not students.empty else int(st.number_input("Student_ID"))

        amt = float(st.number_input("Amount (Max: 140000)", min_value=1.0, max_value=140000.0))
        dte = st.date_input("Payment Date", value=date.today())
        method = st.text_input("Method (Cash / UPI / Card)")

        if st.form_submit_button("Add Payment"):
            try:
                run_cmd("""
                    INSERT INTO payment (Student_ID, Amount, Payment_Date, Method)
                    VALUES (%s,%s,%s,%s)
                """, (sid, amt, dte.strftime("%Y-%m-%d"), method))
                st.success("Payment added!")
            except Exception as e:
                st.error(e)

# ========== VIEW STUDENTS ==========
elif st.session_state.menu == "View Students":
    st.subheader("👨‍🎓 Students")
    q = st.text_input("Search by name:")

    if q:
        df = run_query("""
            SELECT s.Student_ID, s.Student_Name, s.Email, d.Dept_Name,
                   f.Faculty_Name AS Advisor
            FROM student s
            LEFT JOIN department d ON s.Dept_ID=d.Dept_ID
            LEFT JOIN faculty f ON s.Faculty_ID = f.Faculty_ID
            WHERE s.Student_Name LIKE %s
        """, (f"%{q}%",))
    else:
        df = run_query("""
            SELECT s.Student_ID, s.Student_Name, s.Email, d.Dept_Name,
                   f.Faculty_Name AS Advisor
            FROM student s
            LEFT JOIN department d ON s.Dept_ID=d.Dept_ID
            LEFT JOIN faculty f ON s.Faculty_ID = f.Faculty_ID
        """)

    # Enrich with subjects each student is enrolled in
    if df is not None and not df.empty:
        df['Subjects'] = ''
        for idx, row in df.iterrows():
            sid = int(row.Student_ID)
            subject_names = []
            
            # Try to fetch subjects via enrollment table (multiple variants)
            # 1) Try Subject_ID join to subject table
            try:
                tmp = run_query(
                    "SELECT s.name FROM enrollment e JOIN subject s ON e.Subject_ID = s.subject_id WHERE e.Student_ID = %s",
                    (sid,)
                )
                if tmp is not None and not tmp.empty:
                    subject_names = [r['name'] for _, r in tmp.iterrows()]
            except Exception:
                subject_names = []

            # 2) If no subjects found, try Course_ID join to course table
            if not subject_names:
                try:
                    tmp = run_query(
                        "SELECT c.Course_Name FROM enrollment e JOIN course c ON e.Course_ID = c.course_id WHERE e.Student_ID = %s",
                        (sid,)
                    )
                    if tmp is not None and not tmp.empty:
                        subject_names = [r['Course_Name'] for _, r in tmp.iterrows()]
                except Exception:
                    subject_names = []

            # 3) Try lowercase column names
            if not subject_names:
                try:
                    tmp = run_query(
                        "SELECT s.name FROM enrollment e JOIN subject s ON e.subject_id = s.subject_id WHERE e.student_id = %s",
                        (sid,)
                    )
                    if tmp is not None and not tmp.empty:
                        subject_names = [r['name'] for _, r in tmp.iterrows()]
                except Exception:
                    subject_names = []

            # 4) Try lowercase course_id
            if not subject_names:
                try:
                    tmp = run_query(
                        "SELECT c.course_name FROM enrollment e JOIN course c ON e.course_id = c.course_id WHERE e.student_id = %s",
                        (sid,)
                    )
                    if tmp is not None and not tmp.empty:
                        subject_names = [r['course_name'] for _, r in tmp.iterrows()]
                except Exception:
                    subject_names = []

            df.at[idx, 'Subjects'] = ', '.join(subject_names) if subject_names else ''

    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False), "students.csv")

# ========== VIEW DEPARTMENTS ==========
elif st.session_state.menu == "View Departments":
    st.subheader("🏬 Departments")
    df = run_query("SELECT Dept_ID, Dept_Name, HOD_Name, Location FROM department")
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False), "departments.csv")

# ========== VIEW FACULTY ==========
elif st.session_state.menu == "View Faculty":
    st.subheader("👩‍🏫 Faculty")
    df = get_faculty_list()
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False), "faculty.csv")

# ========== VIEW SUBJECTS ==========
elif st.session_state.menu == "View Subjects":
    st.subheader("📘 Subjects")
    # Prefer listing real subjects if table exists, otherwise fall back to courses
    subjects_df = None
    try:
        subjects_df = run_query(
            """
            SELECT s.subject_id AS Subject_ID, s.name AS Subject_Name, c.course_id AS Course_ID, c.course_name AS Course_Name, f.Faculty_Name
            FROM subject s
            LEFT JOIN course c ON s.course_id = c.course_id
            LEFT JOIN faculty f ON s.faculty_id = f.faculty_id
            ORDER BY s.name
            """
        )
    except Exception:
        subjects_df = None

    if subjects_df is None or subjects_df.empty:
        # fallback to course table (legacy schema)
        try:
            subjects_df = run_query(
                """
                SELECT c.Course_ID, c.Course_Name, c.Credits,
                       d.Dept_Name, f.Faculty_Name
                FROM course c
                LEFT JOIN department d ON c.Dept_ID=d.Dept_ID
                LEFT JOIN faculty f ON c.Faculty_ID=f.Faculty_ID
                ORDER BY c.Course_Name
                """
            )
            st.dataframe(subjects_df, use_container_width=True)
            st.download_button("Download CSV", subjects_df.to_csv(index=False), "subjects.csv")
        except Exception as e:
            st.error(f"Could not fetch subjects/courses: {e}")
    else:
        st.dataframe(subjects_df, use_container_width=True)
        st.download_button("Download CSV", subjects_df.to_csv(index=False), "subjects.csv")

# ========== VIEW CLASSROOMS ==========
elif st.session_state.menu == "View Classrooms":
    st.subheader("🏫 Classrooms")
    df = run_query("SELECT classroom_id, room_number, building, capacity FROM classroom")
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False), "classrooms.csv")

# ========== VIEW PAYMENTS ==========
elif st.session_state.menu == "View Payments":
    st.subheader("💰 Payments")
    df = run_query("""
        SELECT p.Payment_ID, s.Student_Name, p.Amount, 
               p.Payment_Date, p.Method
        FROM payment p
        JOIN student s ON p.Student_ID=s.Student_ID
        ORDER BY p.Payment_Date DESC
    """)
    st.dataframe(df, use_container_width=True)
    st.download_button("Download CSV", df.to_csv(index=False), "payments.csv")

# ========== RUN SQL ==========
elif st.session_state.menu == "Run SQL":
    st.subheader("🧮 Run SQL (Admin Tool)")

    q = st.text_area("Enter SQL Query:")

    if st.button("Execute Query"):
        if not q.strip():
            st.warning("Please enter a query")
        else:
            low = q.lower()
            destructive = any(x in low for x in ["drop", "delete", "truncate", "alter", "insert", "update"])

            if destructive:
                confirm = st.checkbox("I understand this query will modify the database")
                if not confirm:
                    st.warning("Please check the box to continue")
                else:
                    try:
                        run_cmd(q)
                        st.success("Query executed successfully!")
                    except Exception as e:
                        st.error(e)
            else:
                try:
                    df = run_query(q)
                    st.dataframe(df, use_container_width=True)
                except Exception as e:
                    st.error(e)

    st.write("---")
    
    # Example Queries Section
    with st.expander("📚 Example Queries (Click to expand)", expanded=False):
        st.markdown("### 🔍 Basic SELECT Queries")
        
        st.markdown("**1. View all students:**")
        st.code("SELECT * FROM student;", language="sql")
        
        st.markdown("**2. View all departments:**")
        st.code("SELECT * FROM department;", language="sql")
        
        st.markdown("**3. View all faculty:**")
        st.code("SELECT * FROM faculty;", language="sql")
        
        st.markdown("### 🔗 JOIN Queries")
        
        st.markdown("**4. Students with their department names:**")
        st.code("""SELECT s.Student_ID, s.Student_Name, s.Email, d.Dept_Name
FROM student s
JOIN department d ON s.Dept_ID = d.Dept_ID;""", language="sql")
        
        st.markdown("**5. Courses with department and faculty details:**")
        st.code("""SELECT c.Course_ID, c.Course_Name, c.Credits, 
       d.Dept_Name, f.Faculty_Name
FROM course c
LEFT JOIN department d ON c.Dept_ID = d.Dept_ID
LEFT JOIN faculty f ON c.Faculty_ID = f.Faculty_ID;""", language="sql")
        
        st.markdown("**6. Payments with student names:**")
        st.code("""SELECT p.Payment_ID, s.Student_Name, p.Amount, 
       p.Payment_Date, p.Method
FROM payment p
JOIN student s ON p.Student_ID = s.Student_ID
ORDER BY p.Payment_Date DESC;""", language="sql")
        
        st.markdown("### 📊 Aggregation Queries")
        
        st.markdown("**7. Total payments per student:**")
        st.code("""SELECT s.Student_Name, SUM(p.Amount) AS Total_Paid
FROM payment p
JOIN student s ON p.Student_ID = s.Student_ID
GROUP BY s.Student_ID, s.Student_Name
ORDER BY Total_Paid DESC;""", language="sql")
        
        st.markdown("**8. Count of students per department:**")
        st.code("""SELECT d.Dept_Name, COUNT(s.Student_ID) AS Student_Count
FROM department d
LEFT JOIN student s ON d.Dept_ID = s.Dept_ID
GROUP BY d.Dept_ID, d.Dept_Name
ORDER BY Student_Count DESC;""", language="sql")
        
        st.markdown("**9. Average payment amount:**")
        st.code("""SELECT AVG(Amount) AS Average_Payment, 
       MIN(Amount) AS Min_Payment, 
       MAX(Amount) AS Max_Payment,
       COUNT(*) AS Total_Payments
FROM payment;""", language="sql")
        
        st.markdown("### 🔎 Filtering & Search Queries")
        
        st.markdown("**10. Students in a specific department:**")
        st.code("""SELECT s.*, d.Dept_Name
FROM student s
JOIN department d ON s.Dept_ID = d.Dept_ID
WHERE d.Dept_Name = 'Computer Science';""", language="sql")
        
        st.markdown("**11. Payments above a certain amount:**")
        st.code("""SELECT p.*, s.Student_Name
FROM payment p
JOIN student s ON p.Student_ID = s.Student_ID
WHERE p.Amount > 50000
ORDER BY p.Amount DESC;""", language="sql")
        
        st.markdown("**12. Courses with credits greater than 3:**")
        st.code("""SELECT c.*, d.Dept_Name, f.Faculty_Name
FROM course c
LEFT JOIN department d ON c.Dept_ID = d.Dept_ID
LEFT JOIN faculty f ON c.Faculty_ID = f.Faculty_ID
WHERE c.Credits > 3;""", language="sql")
        
        st.markdown("### ➕ INSERT/UPDATE Examples (Modify Database)")
        
        st.markdown("**13. Insert a new student:**")
        st.code("""INSERT INTO student (Student_Name, DOB, Gender, Email, Phone, Address, Dept_ID)
VALUES ('John Doe', '2000-01-15', 'Male', 'john@example.com', '1234567890', '123 Main St', 1);""", language="sql")
        
        st.markdown("**14. Update student email:**")
        st.code("""UPDATE student 
SET Email = 'newemail@example.com'
WHERE Student_ID = 1;""", language="sql")
        
        st.markdown("**15. Delete a payment (use with caution):**")
        st.code("""DELETE FROM payment 
WHERE Payment_ID = 1;""", language="sql")
        
        st.markdown("### 🔢 Complex Queries")
        
        st.markdown("**16. Top 5 students by total payments:**")
        st.code("""SELECT s.Student_Name, d.Dept_Name, 
       COALESCE(SUM(p.Amount), 0) AS Total_Paid,
       COUNT(p.Payment_ID) AS Payment_Count
FROM student s
JOIN department d ON s.Dept_ID = d.Dept_ID
LEFT JOIN payment p ON s.Student_ID = p.Student_ID
GROUP BY s.Student_ID, s.Student_Name, d.Dept_Name
ORDER BY Total_Paid DESC
LIMIT 5;""", language="sql")
        
        st.markdown("**17. Department statistics:**")
        st.code("""SELECT d.Dept_Name, d.HOD_Name, d.Location,
       COUNT(DISTINCT s.Student_ID) AS Student_Count,
       COUNT(DISTINCT f.Faculty_ID) AS Faculty_Count,
       COUNT(DISTINCT c.Course_ID) AS Course_Count
FROM department d
LEFT JOIN student s ON d.Dept_ID = s.Dept_ID
LEFT JOIN faculty f ON d.Dept_ID = f.Dept_ID
LEFT JOIN course c ON d.Dept_ID = c.Dept_ID
GROUP BY d.Dept_ID, d.Dept_Name, d.HOD_Name, d.Location;""", language="sql")
        
        st.markdown("**18. Monthly payment summary:**")
        st.code("""SELECT DATE_FORMAT(Payment_Date, '%Y-%m') AS Month,
       COUNT(*) AS Payment_Count,
       SUM(Amount) AS Total_Amount,
       AVG(Amount) AS Avg_Amount
FROM payment
GROUP BY DATE_FORMAT(Payment_Date, '%Y-%m')
ORDER BY Month DESC;""", language="sql")

# ========== ASSIGN TEACHER TO SUBJECT ==========
elif st.session_state.menu == "Assign":
    st.subheader("🧷 Assign Teacher / Student to Subject")
    st.markdown("Assign teachers to subjects **OR** assign students to subjects.")

    # Tab selection: Teacher or Student
    tab1, tab2 = st.tabs(["👩‍🏫 Assign Teacher to Subject", "🎓 Assign Student to Subject"])

    with tab1:
        st.markdown("**Assign a teacher to a subject**")
        depts = get_departments()
        if depts.empty:
            st.warning("No departments found.")
        else:
            dept_opts = [f"{int(r.Dept_ID)}: {r.Dept_Name}" for _, r in depts.iterrows()]
            dept_sel = st.selectbox("Department", dept_opts, key="assign_teacher_dept")
            dept_id = int(dept_sel.split(":")[0])

            # Subjects in department (try subject table first, then fall back to course table)
            subjects = pd.DataFrame()
            subjects_source = None
            last_err = None

            # Try subject table joined to course
            try:
                subjects = run_query(
                    "SELECT s.subject_id AS Subject_ID, s.name AS Subject_Name, c.course_id AS Course_ID, c.course_name AS Course_Name "
                    "FROM subject s JOIN course c ON s.course_id = c.course_id WHERE c.Dept_ID = %s ORDER BY s.name",
                    (dept_id,)
                )
                subjects_source = 'subject'
            except Exception as e:
                last_err = e

            # If none found in subject, try variations and finally the course table itself
            if subjects is None or subjects.empty:
                try:
                    subjects = run_query(
                        "SELECT c.course_id AS Subject_ID, c.course_name AS Subject_Name FROM course c WHERE c.Dept_ID = %s ORDER BY c.course_name",
                        (dept_id,)
                    )
                    subjects_source = 'course'
                except Exception as e:
                    last_err = e

            if subjects is None or subjects.empty:
                st.info("No subjects found for this department.")
            else:
                subj_opts = []
                for _, r in subjects.iterrows():
                    sid = int(r.iloc[0])
                    sname = r.iloc[1]
                    subj_opts.append((sid, sname))
                sel_subj = st.selectbox("Subject", subj_opts, format_func=lambda x: x[1], key="assign_teacher_subject")
                subj_id = int(sel_subj[0])

                # Teachers in department
                faculty_df = get_faculty_list()
                try:
                    teachers = faculty_df[faculty_df['Dept_ID'] == dept_id]
                except Exception:
                    teachers = faculty_df

                if teachers.empty:
                    st.info("No teachers available in this department.")
                else:
                    teacher_opts = [(int(r.Faculty_ID), r.Faculty_Name) for _, r in teachers.iterrows()]
                    sel_teacher = st.selectbox("Teacher", teacher_opts, format_func=lambda x: x[1], key="assign_teacher")
                    teacher_id = int(sel_teacher[0])

                    if st.button("Assign Teacher to Subject", key="btn_assign_teacher"):
                        # Prefer inserting into teaches table if exists, otherwise update subject.faculty_id
                        assigned = False
                        # check if mapping already exists
                        try:
                            # If teaches exists and subject table exists, prefer that mapping
                            if subjects_source == 'subject':
                                existing = run_query("SELECT * FROM teaches WHERE faculty_id = %s AND subject_id = %s", (teacher_id, subj_id))
                                if not existing.empty:
                                    st.info("This teacher is already assigned to the selected subject.")
                                    assigned = True
                                else:
                                    try:
                                        run_cmd("INSERT INTO teaches (faculty_id, subject_id) VALUES (%s,%s)", (teacher_id, subj_id))
                                        st.success("Teacher assigned to subject (teaches table)!")
                                        assigned = True
                                    except Exception:
                                        # fallback to update subject record
                                        try:
                                            run_cmd("UPDATE subject SET faculty_id = %s WHERE subject_id = %s", (teacher_id, subj_id))
                                            st.success("Teacher assigned to subject (updated subject.faculty_id)!")
                                            assigned = True
                                        except Exception as e:
                                            st.error(f"Assignment failed: {e}")
                            else:
                                # subjects_source == 'course' — update course.faculty_id (legacy schema)
                                try:
                                    run_cmd("UPDATE course SET Faculty_ID = %s WHERE course_id = %s", (teacher_id, subj_id))
                                    st.success("Teacher assigned to course (updated course.Faculty_ID)!")
                                    assigned = True
                                except Exception as e:
                                    st.error(f"Assignment failed (course update): {e}")
                        except Exception as e:
                            st.error(f"Assignment failed: {e}")

                        if assigned:
                            # show current assignment
                            try:
                                if subjects_source == 'subject':
                                    cur = run_query("SELECT s.subject_id, s.name AS subject_name, f.faculty_id, f.faculty_name FROM subject s LEFT JOIN faculty f ON s.faculty_id = f.faculty_id WHERE s.subject_id = %s", (subj_id,))
                                else:
                                    cur = run_query("SELECT c.course_id AS subject_id, c.course_name AS subject_name, f.faculty_id, f.faculty_name FROM course c LEFT JOIN faculty f ON c.Faculty_ID = f.Faculty_ID WHERE c.course_id = %s", (subj_id,))
                                st.table(cur)
                            except Exception:
                                pass

    with tab2:
        st.markdown("**Assign students to a subject**")
        depts = get_departments()
        if depts.empty:
            st.warning("No departments found.")
        else:
            dept_opts = [f"{int(r.Dept_ID)}: {r.Dept_Name}" for _, r in depts.iterrows()]
            dept_sel = st.selectbox("Department", dept_opts, key="assign_student_dept")
            dept_id = int(dept_sel.split(":")[0])

            # Subjects in department (with better error handling and display)
            subjects = pd.DataFrame()
            subjects_source = None
            
            # Try subject table first
            try:
                subjects = run_query(
                    "SELECT s.subject_id AS Subject_ID, s.name AS Subject_Name FROM subject s JOIN course c ON s.course_id = c.course_id WHERE c.Dept_ID = %s ORDER BY s.name",
                    (dept_id,)
                )
                if not subjects.empty:
                    subjects_source = 'subject'
            except Exception:
                subjects = pd.DataFrame()

            # If subject table didn't work, try course table as fallback
            if subjects.empty:
                try:
                    subjects = run_query(
                        "SELECT c.course_id AS Subject_ID, c.course_name AS Subject_Name FROM course c WHERE c.Dept_ID = %s ORDER BY c.course_name",
                        (dept_id,)
                    )
                    if not subjects.empty:
                        subjects_source = 'course'
                except Exception:
                    subjects = pd.DataFrame()

            if subjects.empty:
                st.info("No subjects found for this department.")
            else:
                # Display list of subjects for selection
                st.write(f"**Available Subjects in {dept_sel.split(':')[1]}:**")
                subj_opts = [(int(r.iloc[0]), r.iloc[1]) for _, r in subjects.iterrows()]
                sel_subj = st.selectbox("Select Subject", subj_opts, format_func=lambda x: f"{x[0]}: {x[1]}", key="assign_student_subject")
                subj_id = int(sel_subj[0])
                subj_name = sel_subj[1]

                st.markdown(f"✅ **Selected Subject:** {subj_name}")

                # Students in department
                students = pd.DataFrame()
                try:
                    students = run_query(
                        "SELECT Student_ID, Student_Name FROM student WHERE Dept_ID = %s ORDER BY Student_Name",
                        (dept_id,)
                    )
                except Exception:
                    students = pd.DataFrame()

                if students.empty:
                    st.info("No students found in this department.")
                else:
                    st.write(f"**Available Students in {dept_sel.split(':')[1]}:**")
                    student_opts = [(int(r.Student_ID), r.Student_Name) for _, r in students.iterrows()]
                    sel_student = st.selectbox("Select Student", student_opts, format_func=lambda x: f"{x[0]}: {x[1]}", key="assign_student")
                    student_id = int(sel_student[0])
                    student_name = sel_student[1]

                    st.markdown(f"✅ **Selected Student:** {student_name}")
                    st.markdown(f"📌 **Will enroll:** {student_name} → {subj_name}")

                    if st.button("✔️ Assign Student to Subject", key="btn_assign_student"):
                        enrolled = False
                        # Try multiple insertion variants
                        try:
                            run_cmd("INSERT INTO enrollment (Student_ID, Subject_ID) VALUES (%s,%s)", (student_id, subj_id))
                            enrolled = True
                        except Exception:
                            try:
                                run_cmd("INSERT INTO enrollment (Student_ID, Course_ID) VALUES (%s,%s)", (student_id, subj_id))
                                enrolled = True
                            except Exception:
                                try:
                                    run_cmd("INSERT INTO enrollment (student_id, subject_id) VALUES (%s,%s)", (student_id, subj_id))
                                    enrolled = True
                                except Exception:
                                    try:
                                        run_cmd("INSERT INTO enrollment (student_id, course_id) VALUES (%s,%s)", (student_id, subj_id))
                                        enrolled = True
                                    except Exception as e:
                                        st.error(f"❌ Could not enroll student: {e}")

                        if enrolled:
                            st.success(f"✅ Student '{student_name}' successfully enrolled in '{subj_name}'!")
                        else:
                            st.warning("❌ Student could not be enrolled (schema mismatch). Check your enrollment table structure.")
    
# ========== RELATIONS (Department / Teacher / Course) ==========
elif st.session_state.menu == "Relations":
    st.subheader("🔗 Relations Explorer")
    st.markdown("Use the controls below to select a department and explore its teachers, students and courses.")

    # Departments
    depts = get_departments()
    if depts.empty:
        st.warning("No departments available.")
    else:
        dept_opts = [f"{int(r.Dept_ID)}: {r.Dept_Name}" for _, r in depts.iterrows()]
        dept_sel = st.selectbox("Select Department", dept_opts)
        dept_id = int(dept_sel.split(":")[0])

        st.markdown("**Teachers in this department**")
        # get faculty for the dept (use existing helper then filter)
        faculty_df = get_faculty_list()
        try:
            fac_in_dept = faculty_df[faculty_df['Dept_ID'] == int(dept_id)]
        except Exception:
            fac_in_dept = faculty_df

        if fac_in_dept.empty:
            st.info("No teachers found for this department.")
        else:
            st.dataframe(fac_in_dept[['Faculty_ID','Faculty_Name','Email']].rename(columns={
                'Faculty_ID':'ID','Faculty_Name':'Name'}), use_container_width=True)

            # Allow selecting a teacher to see relations
            fac_opts = [(int(r.Faculty_ID), r.Faculty_Name) for _, r in fac_in_dept.iterrows()]
            sel_fac = st.selectbox("Select Teacher to inspect", fac_opts, format_func=lambda x: x[1])
            sel_fac_id = int(sel_fac[0])

            # Students assigned to this faculty (assigned advisor)
            st.markdown("**Students assigned to this teacher (Advisor)**")
            try:
                df_students = run_query("SELECT Student_ID, Student_Name, Email FROM student WHERE Faculty_ID = %s", (sel_fac_id,))
            except Exception:
                # try lowercase column names as a fallback
                try:
                    df_students = run_query("SELECT student_id AS Student_ID, name AS Student_Name, email AS Email FROM student WHERE faculty_id = %s", (sel_fac_id,))
                except Exception as e:
                    st.error(f"Could not fetch students for faculty: {e}")
                    df_students = None

            if df_students is not None:
                if df_students.empty:
                    st.info("No students assigned to this teacher.")
                else:
                    st.dataframe(df_students, use_container_width=True)

            # Subjects the faculty handles
            st.markdown("**Subjects handled by this teacher**")
            df_subjects = None
            try:
                # primary: mapping via teaches -> subject
                df_subjects = run_query(
                    "SELECT DISTINCT s.subject_id AS Subject_ID, s.name AS Subject_Name FROM teaches t JOIN subject s ON t.subject_id = s.subject_id WHERE t.faculty_id = %s",
                    (sel_fac_id,)
                )
            except Exception:
                df_subjects = None

            if df_subjects is None or df_subjects.empty:
                # fallback: subject.faculty_id
                try:
                    df_subjects = run_query(
                        "SELECT s.subject_id AS Subject_ID, s.name AS Subject_Name FROM subject s WHERE s.faculty_id = %s",
                        (sel_fac_id,)
                    )
                except Exception:
                    df_subjects = None

            if df_subjects is None or df_subjects.empty:
                # final fallback for legacy schema: use course table where course.Faculty_ID = faculty
                try:
                    df_subjects = run_query(
                        "SELECT c.course_id AS Subject_ID, c.course_name AS Subject_Name FROM course c WHERE c.Faculty_ID = %s",
                        (sel_fac_id,)
                    )
                except Exception as e:
                    st.error(f"Could not fetch subjects/courses for faculty: {e}")
                    df_subjects = None

            if df_subjects is None:
                st.info("No subjects/courses found for this teacher.")
            else:
                if df_subjects.empty:
                    st.info("No subjects/courses found for this teacher.")
                else:
                    st.dataframe(df_subjects, use_container_width=True)

                    # Optionally let user select a subject/course to see enrolled students
                    try:
                        opts = []
                        for _, r in df_subjects.iterrows():
                            sid = int(r.iloc[0])
                            sname = r.iloc[1]
                            opts.append((sid, sname))

                        if opts:
                            sel_item = st.selectbox("Select subject/course to view enrolled students", opts, format_func=lambda x: x[1])
                            sel_id = int(sel_item[0])

                            # Determine whether enrollment is by course_id or subject-level; try course_id first
                            df_enrolled = None
                            sel_name = sel_item[1]

                            # Try multiple enrollment mappings to handle schema differences.
                            # 1) enrollment.Subject_ID
                            # 2) enrollment.Course_ID
                            # 3) lowercase variants
                            # 4) match by course name or subject name (case-insensitive)
                            try:
                                df_enrolled = run_query(
                                    "SELECT st.Student_ID, st.Student_Name FROM enrollment e JOIN student st ON e.Student_ID = st.Student_ID WHERE e.Subject_ID = %s",
                                    (sel_id,)
                                )
                            except Exception:
                                df_enrolled = None

                            if df_enrolled is None or df_enrolled.empty:
                                try:
                                    df_enrolled = run_query(
                                        "SELECT st.Student_ID, st.Student_Name FROM enrollment e JOIN student st ON e.Student_ID = st.Student_ID WHERE e.Course_ID = %s",
                                        (sel_id,)
                                    )
                                except Exception:
                                    df_enrolled = None

                            if df_enrolled is None or df_enrolled.empty:
                                try:
                                    df_enrolled = run_query(
                                        "SELECT st.student_id AS Student_ID, st.name AS Student_Name FROM enrollment e JOIN student st ON e.student_id = st.student_id WHERE e.course_id = %s",
                                        (sel_id,)
                                    )
                                except Exception:
                                    df_enrolled = None

                            # Fallback: try matching by subject/course name (case-insensitive)
                            if df_enrolled is None or df_enrolled.empty:
                                try:
                                    df_enrolled = run_query(
                                        "SELECT st.Student_ID, st.Student_Name FROM enrollment e JOIN student st ON e.Student_ID = st.Student_ID JOIN course c ON e.Course_ID = c.course_id WHERE LOWER(c.course_name) = LOWER(%s)",
                                        (sel_name,)
                                    )
                                except Exception:
                                    df_enrolled = None

                            if df_enrolled is None or df_enrolled.empty:
                                try:
                                    df_enrolled = run_query(
                                        "SELECT st.Student_ID, st.Student_Name FROM enrollment e JOIN student st ON e.Student_ID = st.Student_ID JOIN subject sb ON e.Subject_ID = sb.subject_id WHERE LOWER(sb.name) = LOWER(%s)",
                                        (sel_name,)
                                    )
                                except Exception:
                                    df_enrolled = None

                            if df_enrolled is None or df_enrolled.empty:
                                st.info("No students enrolled for this subject/course.")
                            else:
                                st.dataframe(df_enrolled, use_container_width=True)
                    except Exception:
                        pass

# ========== SUBJECT PAGE: Teachers for a subject + their students ==========
elif st.session_state.menu == "Subject":
    st.subheader("📚 Subject Explorer")
    st.markdown("Select a subject (e.g., DSA). Shows teachers who teach it and students enrolled in that subject's course.")

    # Load subjects (try a few common variants)
    subj_df = None
    last_err = None
    subj_queries = [
        "SELECT subject_id AS Subject_ID, name AS Subject_Name, course_id FROM subject ORDER BY name",
        "SELECT subject_id AS Subject_ID, subject_name AS Subject_Name, course_id FROM subject ORDER BY subject_name",
        "SELECT s.subject_id AS Subject_ID, s.name AS Subject_Name, s.course_id FROM subject s ORDER BY s.name",
    ]
    for q in subj_queries:
        try:
            subj_df = run_query(q)
            break
        except Exception as e:
            last_err = e

    if subj_df is None or subj_df.empty:
        st.error(f"Could not load subjects: {last_err}")
    else:
        subj_opts = [(int(r.Subject_ID), r.Subject_Name, int(r.course_id) if 'course_id' in r and pd.notna(r.course_id) else None) for _, r in subj_df.iterrows()]
        # Use only id+name in selectbox display
        sel = st.selectbox("Select Subject", subj_opts, format_func=lambda x: f"{x[0]}: {x[1]}")
        subject_id = int(sel[0])
        subject_course_id = sel[2]

        # Find teachers who teach this subject
        teachers_df = None
        try:
            teachers_df = run_query(
                "SELECT f.Faculty_ID, f.Faculty_Name, f.Email FROM teaches t JOIN faculty f ON t.faculty_id = f.faculty_id WHERE t.subject_id = %s",
                (subject_id,)
            )
        except Exception:
            # fallback: subject.faculty_id
            try:
                teachers_df = run_query(
                    "SELECT f.Faculty_ID, f.Faculty_Name, f.Email FROM faculty f JOIN subject s ON s.faculty_id = f.faculty_id WHERE s.subject_id = %s",
                    (subject_id,)
                )
            except Exception as e:
                st.error(f"Could not find teachers for subject: {e}")
                teachers_df = pd.DataFrame()

        if teachers_df is None or teachers_df.empty:
            st.info("No teachers found teaching this subject.")
        else:
            st.markdown("**Teachers who teach this subject**")
            st.dataframe(teachers_df.rename(columns={"Faculty_ID":"ID","Faculty_Name":"Name"}), use_container_width=True)

            # Let user pick a teacher to see their students for this subject's course
            t_opts = [(int(r.Faculty_ID), r.Faculty_Name) for _, r in teachers_df.iterrows()]
            sel_t = st.selectbox("Select Teacher", t_opts, format_func=lambda x: x[1])
            teacher_id = int(sel_t[0])

            # We want students who have enrolled in the course that contains the selected subject
            if subject_course_id is None:
                # try to fetch course_id for the subject explicitly
                try:
                    df_cid = run_query("SELECT course_id FROM subject WHERE subject_id = %s", (subject_id,))
                    if not df_cid.empty:
                        subject_course_id = int(df_cid.iloc[0].get('course_id') or df_cid.iloc[0].get('Course_ID'))
                except Exception:
                    subject_course_id = None

            if subject_course_id is None:
                st.warning("Unable to determine the course for this subject; cannot list enrolled students.")
            else:
                # fetch students enrolled in this course
                students_df = None
                try:
                    students_df = run_query(
                        "SELECT s.Student_ID, s.Student_Name, s.Email, d.Dept_Name FROM enrollment e JOIN student s ON e.Student_ID = s.Student_ID LEFT JOIN department d ON s.Dept_ID = d.Dept_ID WHERE e.Course_ID = %s",
                        (subject_course_id,)
                    )
                except Exception:
                    try:
                        students_df = run_query(
                            "SELECT s.student_id AS Student_ID, s.name AS Student_Name, s.email AS Email FROM enrollment e JOIN student s ON e.student_id = s.student_id WHERE e.course_id = %s",
                            (subject_course_id,)
                        )
                    except Exception as e:
                        st.error(f"Could not fetch enrolled students: {e}")
                        students_df = pd.DataFrame()

                # Optionally filter students by teacher assignment if your schema records student->teacher mapping per subject
                # For now we show all students enrolled in the course containing the subject because teaching is by subject
                if students_df is None or students_df.empty:
                    st.info("No students enrolled for this subject's course.")
                else:
                    st.markdown(f"**Students enrolled in course (Course_ID={subject_course_id}) — count: {len(students_df)}**")
                    st.dataframe(students_df, use_container_width=True)
