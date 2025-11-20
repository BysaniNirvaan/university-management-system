-- ===============================
-- University Management Database
-- ===============================
DROP DATABASE IF EXISTS university_mgmt;
CREATE DATABASE university_mgmt;
USE university_mgmt;

-- ---------- Core Tables ----------
CREATE TABLE university (
  university_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(150) NOT NULL,
  established_year INT,
  location VARCHAR(150)
);

CREATE TABLE department (
  department_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  building VARCHAR(80),
  hod_id INT NULL,
  university_id INT NOT NULL,
  CONSTRAINT fk_dept_univ FOREIGN KEY (university_id) REFERENCES university(university_id)
);

CREATE TABLE faculty (
  faculty_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  designation VARCHAR(120),
  email VARCHAR(160) UNIQUE,
  phone VARCHAR(20),
  dept_id INT NOT NULL,
  CONSTRAINT fk_faculty_dept FOREIGN KEY (dept_id) REFERENCES department(department_id)
);

-- HOD (head of department) reference to faculty (set after faculty rows exist)
ALTER TABLE department
  ADD CONSTRAINT fk_dept_hod
  FOREIGN KEY (hod_id) REFERENCES faculty(faculty_id);

CREATE TABLE student (
  student_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(160) UNIQUE,
  phone VARCHAR(20),
  date_of_birth DATE,
  gender ENUM('M','F','O') DEFAULT 'O',
  address VARCHAR(255),
  department_id INT,
  CONSTRAINT fk_student_dept FOREIGN KEY (department_id) REFERENCES department(department_id)
);

CREATE TABLE course (
  course_id INT PRIMARY KEY AUTO_INCREMENT,
  course_name VARCHAR(150) NOT NULL,
  credits INT DEFAULT 4,
  semester INT,
  department_id INT NOT NULL,
  CONSTRAINT fk_course_dept FOREIGN KEY (department_id) REFERENCES department(department_id)
);

CREATE TABLE subject (
  subject_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(150) NOT NULL,
  credits INT DEFAULT 3,
  course_id INT NOT NULL,
  faculty_id INT NULL,
  CONSTRAINT fk_subject_course FOREIGN KEY (course_id) REFERENCES course(course_id),
  CONSTRAINT fk_subject_faculty FOREIGN KEY (faculty_id) REFERENCES faculty(faculty_id)
);

CREATE TABLE classroom (
  classroom_id INT PRIMARY KEY AUTO_INCREMENT,
  room_number VARCHAR(20) NOT NULL,
  building VARCHAR(80),
  capacity INT DEFAULT 40
);

-- ---------- Relationship Tables ----------
-- Student enrolled in Course
CREATE TABLE enrollment (
  enrollment_id INT PRIMARY KEY AUTO_INCREMENT,
  student_id INT NOT NULL,
  course_id INT NOT NULL,
  enrolled_on DATE DEFAULT (CURRENT_DATE),
  CONSTRAINT fk_enroll_student FOREIGN KEY (student_id) REFERENCES student(student_id),
  CONSTRAINT fk_enroll_course FOREIGN KEY (course_id) REFERENCES course(course_id),
  UNIQUE (student_id, course_id)
);

-- Faculty teaches Subject
CREATE TABLE teaches (
  teach_id INT PRIMARY KEY AUTO_INCREMENT,
  faculty_id INT NOT NULL,
  subject_id INT NOT NULL,
  CONSTRAINT fk_teaches_fac FOREIGN KEY (faculty_id) REFERENCES faculty(faculty_id),
  CONSTRAINT fk_teaches_sub FOREIGN KEY (subject_id) REFERENCES subject(subject_id),
  UNIQUE (faculty_id, subject_id)
);

-- Subject scheduled in Classroom (a simple timetable mapping)
CREATE TABLE schedule (
  schedule_id INT PRIMARY KEY AUTO_INCREMENT,
  subject_id INT NOT NULL,
  classroom_id INT NOT NULL,
  day_of_week ENUM('Mon','Tue','Wed','Thu','Fri','Sat') NOT NULL,
  start_time TIME NOT NULL,
  end_time TIME NOT NULL,
  CONSTRAINT fk_sched_subject FOREIGN KEY (subject_id) REFERENCES subject(subject_id),
  CONSTRAINT fk_sched_room FOREIGN KEY (classroom_id) REFERENCES classroom(classroom_id)
);

-- ---------- Audit / Helper ----------
CREATE TABLE audit_student (
  log_id INT PRIMARY KEY AUTO_INCREMENT,
  student_id INT,
  action VARCHAR(30),
  log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ---------- Triggers ----------
DELIMITER $$


CREATE TRIGGER trg_validate_payment
BEFORE INSERT ON payment
FOR EACH ROW
BEGIN
    -- Block payment above 140000
    IF NEW.Amount > 140000 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Payment cannot exceed 140000!';
    END IF;

    -- Auto date if missing
    IF NEW.Payment_Date IS NULL THEN
        SET NEW.Payment_Date = CURRENT_DATE();
    END IF;
END$$

CREATE TRIGGER trg_subject_credits_check
BEFORE INSERT ON subject
FOR EACH ROW
BEGIN
  IF NEW.credits IS NULL OR NEW.credits <= 0 THEN
    SET NEW.credits = 1;
  END IF;
END$$


CREATE TRIGGER trg_student_prevent_duplicate_email
BEFORE INSERT ON student
FOR EACH ROW
BEGIN
    DECLARE email_count INT;

    -- Check if the email already exists
    SELECT COUNT(*) INTO email_count
    FROM student
    WHERE email = NEW.email;

    -- If email already exists, stop insertion
    IF email_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Duplicate email not allowed!';
    END IF;
END$$

DELIMITER ;

-- ---------- Functions ----------
DELIMITER $$

CREATE FUNCTION count_students(p_dept_id INT)
RETURNS INT
DETERMINISTIC
BEGIN
  DECLARE c INT;
  SELECT COUNT(*) INTO c FROM student WHERE department_id = p_dept_id;
  RETURN c;
END$$

CREATE FUNCTION faculty_info(p_faculty_id INT)
RETURNS VARCHAR(255)
DETERMINISTIC
BEGIN
  DECLARE info VARCHAR(255);
  SELECT CONCAT(f.name, ' (', d.name, ')') INTO info
  FROM faculty f JOIN department d ON f.dept_id = d.department_id
  WHERE f.faculty_id = p_faculty_id;
  RETURN info;
END$$


DELIMITER ;

-- ---------- Procedures ----------
DELIMITER $$

CREATE PROCEDURE get_students_by_department(IN p_dept_id INT)
BEGIN
  SELECT s.student_id, s.name, s.email, d.name AS department
  FROM student s
  JOIN department d ON s.department_id = d.department_id
  WHERE s.department_id = p_dept_id
  ORDER BY s.name;
END$$

CREATE PROCEDURE get_courses_by_faculty(IN p_faculty_id INT)
BEGIN
  SELECT c.course_id, c.course_name, c.semester, d.name AS department
  FROM subject sub
  JOIN course c ON sub.course_id = c.course_id
  JOIN department d ON c.department_id = d.department_id
  WHERE sub.faculty_id = p_faculty_id
  GROUP BY c.course_id, c.course_name, c.semester, d.name
  ORDER BY c.semester, c.course_name;
END$$

DELIMITER ;

-- ---------- Seed (tiny) ----------
INSERT INTO university(name, established_year, location)
VALUES ('Tech University', 1987, 'Bengaluru');

INSERT INTO department(name, building, university_id) VALUES
('CSE','A-Block',1),
('ECE','B-Block',1);

INSERT INTO faculty(name, designation, email, phone, dept_id) VALUES
('Dr. Asha Rao','Professor','ASHA.RAO@UNI.EDU','8000000011',1),
('Dr. Naveen Kumar','Associate Professor','naveen@uni.edu','8000000012',1),
('Dr. Megha Pai','Assistant Professor','megha@uni.edu','8000000013',2);

-- set HOD
UPDATE department SET hod_id = 1 WHERE department_id = 1;

INSERT INTO student(name,email,phone,date_of_birth,gender,address,department_id) VALUES
('Kiran','kiran@uni.edu','9000000001','2004-08-14','M','Bengaluru',1),
('Ananya','ananya@uni.edu','9000000002','2005-02-11','F','Mysuru',1),
('Rohit','rohit@uni.edu','9000000003','2004-12-05','M','Hubballi',2);

INSERT INTO course(course_name,credits,semester,department_id) VALUES
('B.Tech CSE', 20, 1, 1),
('B.Tech ECE', 20, 1, 2);

INSERT INTO subject(name,credits,course_id,faculty_id) VALUES
('Programming Fundamentals',4,1,2),
('Digital Systems',4,2,3);

INSERT INTO classroom(room_number,building,capacity) VALUES
('101','A-Block',60),('202','B-Block',45);

INSERT INTO enrollment(student_id, course_id) VALUES
(1,1),(2,1),(3,2);

INSERT INTO teaches(faculty_id, subject_id) VALUES
(2,1),(3,2);

INSERT INTO schedule(subject_id, classroom_id, day_of_week, start_time, end_time) VALUES
(1,1,'Mon','09:00','10:30'),
(2,2,'Tue','10:45','12:15');