import os
import sqlite3
import smtplib
from email.message import EmailMessage

from flask import render_template_string, request, redirect, url_for, session, flash

from app import app, COLLEGE_PASSWORD
from app.database.connection import get_db_connection

@app.route('/students', methods=['GET', 'POST'])
def students():

    message = ""

    if request.method == 'POST':


        student_id = request.form['student_id'].strip()
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        mobile = request.form['mobile'].strip()
        gender = request.form['gender']
        department = request.form['department'].strip()

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO students
                (student_id, name, email, mobile, gender, department)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (student_id, name, email, mobile, gender, department))

            conn.commit()
            conn.close()

            return redirect(url_for('students', saved=1))


        except sqlite3.IntegrityError:
            conn.close()
            message = "Student ID already exists! Please enter another ID."

    conn = get_db_connection()
    student_list = conn.execute(
        "SELECT * FROM students ORDER BY id DESC"
    ).fetchall()
    conn.close()

    if request.args.get('saved') == '1':
        message = "Student details saved successfully!"

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Management</title>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px 15px;
            }

            .box {
                background: white;
                color: #333;
                max-width: 550px;
                margin: 20px auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
            }

            h1, h2 {
                color: #5a4fcf;
                text-align: center;
                margin-bottom: 20px;
            }

            input, select {
                width: 100%;
                padding: 13px;
                margin: 9px 0;
                border: 1px solid #ccc;
                border-radius: 7px;
            }

            button {
                width: 100%;
                background: #5a4fcf;
                color: white;
                padding: 14px;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                margin-top: 15px;
            }

            button:hover {
                background: #06a88b;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .message {
                text-align: center;
                color: green;
                font-weight: bold;
                margin-bottom: 15px;
            }

            .error {
                color: red;
            }

            .table-box {
                background: white;
                max-width: 1100px;
                margin: 25px auto;
                padding: 20px;
                border-radius: 15px;
                overflow-x: auto;
            }

            table {
                width: 100%;
                border-collapse: collapse;
                color: #333;
            }

            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: left;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }
        </style>
    </head>

    <body>

        <div class="box">

            <h1>🎓 Student Registration</h1>

            {% if message %}
                <p class="message {% if 'already exists' in message %}error{% endif %}">
                    {{ message }}
                </p>
            {% endif %}

            <form method="POST">

                <input type="text"
                       name="student_id"
                       placeholder="Student ID"
                       required>

                <input type="text"
                       name="name"
                       placeholder="Student Name"
                       required>

                <input type="email"
                       name="email"
                       placeholder="Email Address"
                       required>

                <input type="tel"
                       name="mobile"
                       placeholder="Mobile Number"
                       required>

                <select name="gender" required>
                    <option value="">Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                </select>
                <input type="text"
                name="department"
                placeholder="Department"
                required>
                <input type="text"
                       name="Event"
                       placeholder="Event details"
                       required>
                <input type="number"
                       name="count"
                       placeholder="Number of Participants"
                       min="1"
                       required>
                <button type="submit">Save Student</button>
            </form>

          <a href="/home" class="back"> Back to Home</a>

        </div>

        <div class="table-box">

            <h2>Registered Students</h2>

       <table>
    <tr>
        <th>ID</th>
        <th>Student ID</th>
        <th>Name</th>
        <th>Email</th>
        <th>Mobile</th>
        <th>Gender</th>
        <th>Department</th>
        <th>Actions</th>
    </tr>

    {% for student in student_list %}
    <tr>
        <td>{{ student['id'] }}</td>
        <td>{{ student['student_id'] }}</td>
        <td>{{ student['name'] }}</td>
        <td>{{ student['email'] }}</td>
        <td>{{ student['mobile'] }}</td>
        <td>{{ student['gender'] }}</td>
        <td>{{ student['department'] }}</td>

        <td>
            <a href="{{ url_for('edit_student', student_db_id=student['id']) }}">
                Edit
            </a>

            <form method="POST"
                  action="{{ url_for('delete_student', student_db_id=student['id']) }}"
                  onsubmit="return confirm('Are you sure?')">

                <button type="submit">Delete</button>
            </form>
        </td>
    </tr>

    {% else %}
    <tr>
        <td colspan="8">No students registered yet.</td>   
    </tr>
    {% endfor %}
</table>

        </div>

    </body>
    </html>
    """, student_list=student_list, message=message)


@app.route('/edit/<int:student_db_id>', methods=['GET', 'POST'])
def edit_student(student_db_id):

    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student_db_id,)
    ).fetchone()

    if student is None:
        conn.close()
        return "Student not found", 404

    # FIX: Define message before using it
    message = ""

    if request.method == 'POST':

        values = (
            request.form['student_id'].strip(),
            request.form['name'].strip(),
            request.form['email'].strip(),
            request.form['mobile'].strip(),
            request.form['gender'],
            request.form['department'].strip()
        )

        try:
            conn.execute("""
                UPDATE students
                SET student_id=?, name=?, email=?,
                    mobile=?, gender=?, department=?
                WHERE id=?
            """, values + (student_db_id,))

            conn.commit()
            conn.close()

            return redirect(url_for('students', saved=1))

        except sqlite3.IntegrityError:
            conn.rollback()
            message = "Student ID already exists! Please enter another ID."

    # Get latest student details
    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student_db_id,)
    ).fetchone()

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Edit Student</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px 15px;
            }

            .edit-box {
                background: white;
                max-width: 550px;
                margin: 30px auto;
                padding: 35px;
                border-radius: 18px;
                box-shadow: 0 8px 25px #0003;
            }

            h1 {
                text-align: center;
                color: #5a4fcf;
                margin-bottom: 12px;
            }

            .subtitle {
                text-align: center;
                color: #777;
                margin-bottom: 25px;
            }

            label {
                display: block;
                color: #444;
                font-weight: bold;
                margin-top: 13px;
            }

            input, select {
                width: 100%;
                padding: 13px;
                margin-top: 7px;
                border: 1px solid #ccc;
                border-radius: 8px;
                font-size: 15px;
            }

            input:focus, select:focus {
                outline: none;
                border-color: #5a4fcf;
            }

            .update-btn {
                width: 100%;
                padding: 14px;
                margin-top: 25px;
                background: #5a4fcf;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
            }

            .update-btn:hover {
                background: #06a88b;
            }

            .back-btn {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .message {
                text-align: center;
                color: red;
                font-weight: bold;
                margin-bottom: 15px;
            }
        </style>
    </head>

    <body>

        <div class="edit-box">

            <h1>✏️ Edit Student</h1>

            <p class="subtitle">
                Update Student Information
            </p>

            {% if message %}
                <p class="message">{{ message }}</p>
            {% endif %}

            <form method="POST">

                <label>Student ID</label>
                <input type="text" name="student_id"
                    value="{{ student['student_id'] }}" required>

                <label>Student Name</label>
                <input type="text" name="name"
                    value="{{ student['name'] }}" required>

                <label>Email Address</label>
                <input type="email" name="email"
                    value="{{ student['email'] }}" required>

                <label>Mobile Number</label>
                <input type="tel" name="mobile"
                    value="{{ student['mobile'] }}" required>

                <label>Gender</label>
                <select name="gender" required>
                    <option value="Male"
                    {% if student['gender']=='Male' %}selected{% endif %}>
                    Male</option>

                    <option value="Female"
                    {% if student['gender']=='Female' %}selected{% endif %}>
                    Female</option>

                    <option value="Other"
                    {% if student['gender']=='Other' %}selected{% endif %}>
                    Other</option>
                </select>

                <label>Department</label>
                <input type="text" name="department"
                    value="{{ student['department'] }}" required>

                <button type="submit" class="update-btn">
                    💾 Update Student
                </button>

            </form>

            <a href="{{ url_for('students') }}" class="back-btn">
                ⬅ Back to Students
            </a>

        </div>

    </body>
    </html>
    """, student=student, message=message)


@app.route('/delete/<int:student_db_id>', methods=['POST'])
def delete_student(student_db_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id=?",
        (student_db_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('events'))
