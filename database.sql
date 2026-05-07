CREATE DATABASE IF NOT EXISTS attendance_system;
USE attendance_system;

CREATE TABLE students (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE teachers (
    id INT PRIMARY KEY AUTO_INCREMENT,
    teacher_id VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    password VARCHAR(100) NOT NULL
);

CREATE TABLE subjects (
    id INT PRIMARY KEY AUTO_INCREMENT,
    subject_name VARCHAR(100) NOT NULL,
    teacher_id INT,
    FOREIGN KEY (teacher_id) REFERENCES teachers(id)
);

CREATE TABLE attendance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    subject_id INT,
    attendance_date DATE,
    status ENUM('Present', 'Absent') NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id),
    UNIQUE(student_id, subject_id, attendance_date)
);

INSERT INTO students(student_id, name, password) VALUES
('S101', 'Karan', '1234'),
('S102', 'Rahul', '1234'),
('S103', 'Aisha', '1234'),
('S104', 'Priya', '1234'),
('S105', 'Vikram', '1234'),
('S106', 'Neha', '1234'),
('S107', 'Anil', '1234'),
('S108', 'Meera', '1234'),
('S109', 'Arjun', '1234'),
('S110', 'Sonia', '1234'),
('S111', 'Riya', '1234'),
('S112', 'Dev', '1234'),
('S113', 'Nisha', '1234'),
('S114', 'Kiran', '1234'),
('S115', 'Pooja', '1234'),
('S116', 'Amit', '1234'),
('S117', 'Tina', '1234'),
('S118', 'Rohan', '1234'),
('S119', 'Mansi', '1234'),
('S120', 'Harsh', '1234');

INSERT INTO teachers(teacher_id, name, password) VALUES
('T101', 'Ramesh', '1234'),
('T102', 'Priya', '1234'),
('T103', 'Amit', '1234'),
('T104', 'Sneha', '1234'),
('T105', 'Raj', '1234'),
('T106', 'Kavita', '1234');

INSERT INTO subjects(subject_name, teacher_id) VALUES
('Python', 1),
('Java', 2),
('Machine Learning', 3),
('DAA', 4),
('DBMS', 5),
('Data Structures', 6),
('Algorithms', 1),
('Operating Systems', 2),
('Software Engineering', 3),
('Computer Networks', 4),
('Web Development', 5),
('Cyber Security', 6);

INSERT INTO attendance(student_id, subject_id, attendance_date, status) VALUES
(1, 1, '2026-05-01', 'Present'),
(2, 1, '2026-05-01', 'Absent'),
(3, 1, '2026-05-01', 'Present'),
(4, 1, '2026-05-01', 'Present'),
(5, 1, '2026-05-01', 'Absent'),
(6, 2, '2026-05-01', 'Present'),
(7, 2, '2026-05-01', 'Present'),
(8, 2, '2026-05-01', 'Absent'),
(9, 2, '2026-05-01', 'Present'),
(10, 2, '2026-05-01', 'Present'),
(1, 3, '2026-05-02', 'Present'),
(2, 3, '2026-05-02', 'Present'),
(3, 4, '2026-05-02', 'Absent'),
(4, 5, '2026-05-02', 'Present'),
(5, 6, '2026-05-02', 'Absent'),
(11, 7, '2026-05-03', 'Present'),
(12, 7, '2026-05-03', 'Present'),
(13, 8, '2026-05-03', 'Absent'),
(14, 9, '2026-05-03', 'Present'),
(15, 10, '2026-05-03', 'Present'),
(16, 11, '2026-05-03', 'Present'),
(17, 12, '2026-05-03', 'Absent');
