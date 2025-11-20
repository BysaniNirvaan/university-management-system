# 🏫 University Management System

A complete **Database Management System (DBMS)** application for managing university operations including students, departments, faculty, courses, classrooms, and payments.

## 📋 Features

### 🎓 **Student Management**
- Add and manage student records
- Assign students to departments and advisors
- View student details including enrolled subjects
- Search students by name
- Download student data as CSV

### 🏛️ **Department Management**
- Create and manage departments
- Assign HOD (Head of Department)
- Track department locations

### 👩‍🏫 **Faculty Management**
- Add faculty members
- Assign faculty to departments
- Track faculty designations and contact info
- Assign teachers to subjects

### 📘 **Course & Subject Management**
- Create subjects with credit hours
- Assign faculty to subjects
- View course details with faculty assignments
- Subject explorer with enrolled students

### 🏫 **Classroom Management**
- Manage classroom rooms
- Track building and capacity information

### 💰 **Payment Management**
- Record student payments
- Track payment methods and dates
- View payment history
- SQL trigger prevents payments > ₹140,000

### 🔗 **Relations Explorer**
- Explore relationships between departments, teachers, and students
- View which students are assigned to which faculty
- See teacher-subject mappings
- Track enrolled students per subject

### 📊 **Dashboard**
- Real-time statistics
- Quick access to all modules
- Interactive stat cards with gradients

### 🧮 **SQL Admin Tool**
- Execute custom SQL queries
- Pre-built example queries for common operations
- Safe execution with destructive query confirmation

## 🛠️ Tech Stack

- **Frontend:** Python + Streamlit
- **Database:** MySQL
- **Language:** Python 3.x
- **Libraries:**
  - `streamlit` - UI framework
  - `mysql-connector-python` - Database connection
  - `pandas` - Data manipulation

## 📊 Database Schema

```sql
-- Core Tables
- department (Dept_ID, Dept_Name, HOD_Name, Location)
- student (Student_ID, Student_Name, DOB, Gender, Email, Phone, Address, Dept_ID, Faculty_ID)
- faculty (Faculty_ID, Faculty_Name, Designation, Email, Phone, Dept_ID)
- course (Course_ID, Course_Name, Credits, Dept_ID, Faculty_ID)
- classroom (classroom_id, room_number, building, capacity)
- payment (Payment_ID, Student_ID, Amount, Payment_Date, Method)
- enrollment (Student_ID, Course_ID/Subject_ID) - for student enrollments
- subject (subject_id, name, course_id, faculty_id) - optional advanced schema
- teaches (faculty_id, subject_id) - optional teacher-subject mapping
```

## 🚀 Getting Started

### Prerequisites
- Python 3.7 or higher
- MySQL Server running locally
- MySQL database with schema initialized

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/university-management-system.git
   cd university-management-system
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize database**
   - Import `schema.sql` into your MySQL database:
   ```bash
   mysql -u root -p university_management < schema.sql
   ```

5. **Configure database credentials**
   - Update `DB_CONFIG` in `app.py` with your MySQL credentials:
   ```python
   DB_CONFIG = {
       "host": "localhost",
       "user": "root",
       "password": "your_password",
       "database": "university_management"
   }
   ```

6. **Update login credentials** (Optional)
   - Change default credentials in `check_login()` function:
   ```python
   def check_login(username, password):
       return username == "YourUsername" and password == "YourPassword"
   ```

7. **Run the application**
   ```bash
   streamlit run app.py
   ```

The app will open at `http://localhost:8501`

## 📱 Usage

### Login
- **Default Username:** `Nirvaan`
- **Default Password:** `Nirvaan123`
- ⚠️ **Change these credentials before production use!**

### Navigation
- Use the sidebar to access different modules
- Organized menu with collapsible sections:
  - 🎓 Students
  - 🏛️ Departments
  - 👩‍🏫 Faculty
  - 📘 Courses
  - 🏫 Facilities
  - 💰 Finance
  - ⚙️ Tools
  - ℹ️ Info

### Dashboard
- View real-time statistics
- Access quick action buttons
- Click on stat cards for detailed views

### Adding Records
- Use the "Add" pages to insert new records
- Form validation ensures data integrity
- Email validation for all email fields

### Viewing Records
- Browse all records with search/filter options
- Download data as CSV
- Left joins show related information (departments, advisors, etc.)

### Assigning
- **Teachers to Subjects:** Assign faculty to teach specific subjects
- **Students to Subjects:** Enroll students in courses
- **Faculty as Advisors:** Assign advisor to students

## 🔐 Security Features

- Admin login authentication
- SQL injection prevention via parameterized queries
- Email validation
- Payment amount limits (max ₹140,000)
- Destructive query confirmation in SQL tool

## 📝 Example Workflows

### Adding a Student
1. Navigate to "Add Student"
2. Enter basic info (name, DOB, email, etc.)
3. Select department
4. Choose an advisor (faculty member)
5. Submit form

### Enrolling Student in Subject
1. Go to "Assign" → "Assign Student to Subject" tab
2. Select department
3. Select subject
4. Select student
5. Click "Assign Student to Subject"
6. Verify in "View Students" page

### Creating and Assigning a Subject
1. Go to "Add Subject"
2. Enter course name and credits
3. Select department and faculty
4. Submit
5. Use "Assign" page to map students to subjects

## 🐛 Troubleshooting

### Database Connection Error
- Verify MySQL server is running
- Check credentials in `DB_CONFIG`
- Ensure `university_management` database exists

### Schema Compatibility
- App handles multiple schema variations with fallback queries
- Supports both `course` and `subject` tables
- Handles different column name casing

### Login Portal Not Loading
- Check for Python syntax errors
- Verify all imports are installed
- Review `check_login()` function

## 📦 Project Structure

```
university-management-system/
├── app.py              # Main Streamlit application
├── schema.sql          # Database schema creation script
├── requirements.txt    # Python dependencies
├── .gitignore         # Git ignore patterns
└── README.md          # This file
```

## 🔄 SQL Triggers

### Payment Trigger (blocks payments > ₹140,000)
```sql
CREATE TRIGGER check_payment_amount
BEFORE INSERT ON payment
FOR EACH ROW
BEGIN
    IF NEW.Amount > 140000 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Payment amount cannot exceed ₹140,000';
    END IF;
END;
```

### Auto Payment Date Trigger
```sql
CREATE TRIGGER set_payment_date
BEFORE INSERT ON payment
FOR EACH ROW
BEGIN
    IF NEW.Payment_Date IS NULL THEN
        SET NEW.Payment_Date = CURDATE();
    END IF;
END;
```

## 📊 Admin SQL Queries

The app includes pre-built example queries for:
- Basic student/department/faculty lookup
- Complex JOINs with multiple tables
- Aggregation and grouping
- Date filtering
- Department statistics
- Payment summaries

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

Created as a **DBMS Mini Project** for college submission.

## 🎓 Learning Outcomes

This project demonstrates:
- Database design and normalization
- SQL query optimization
- Python database connectivity
- Streamlit UI development
- SQL triggers and automation
- User authentication
- Data validation and error handling
- REST-like operations (CRUD)

## 📧 Support

For issues or questions:
- Check existing GitHub issues
- Review troubleshooting section
- Verify database schema is properly initialized

---

**Happy Learning! 🚀**
