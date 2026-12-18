import os
import sqlite3
import smtplib
from email.message import EmailMessage

from flask import render_template_string, request, redirect, url_for, session, flash

from app import app, COLLEGE_PASSWORD
from app.database.connection import get_db_connection

@app.route('/faculty', methods=['GET', 'POST'])
def faculty():

    message = ""

    if request.method == 'POST':

        faculty_id = request.form['faculty_id'].strip()
        name = request.form['name'].strip()
        email = request.form['email'].strip()
        mobile = request.form['mobile'].strip()
        gender = request.form['gender']
        department = request.form['department'].strip()
        designation = request.form['designation'].strip()

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO faculty
                (faculty_id, name, email, mobile,
                 gender, department, designation)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                faculty_id, name, email, mobile,
                gender, department, designation
            ))

            conn.commit()
            conn.close()

            return redirect(url_for('events'))

        except sqlite3.IntegrityError:
            conn.close()
            message = "Faculty ID already exists!"

    conn = get_db_connection()

    faculty_list = conn.execute(
        "SELECT * FROM faculty ORDER BY id DESC"
    ).fetchall()

    conn.close()

    if request.args.get('saved') == '1':
        message = "Faculty details saved successfully!"

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Faculty Management</title>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 25px;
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

            .message {
                text-align: center;
                color: green;
                font-weight: bold;
                margin-bottom: 15px;
            }

            .error {
                color: red;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .table-box {
                background: white;
                max-width: 1200px;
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

            <h1>👩‍🏫 Faculty Registration</h1>

            {% if message %}
                <p class="message {% if 'already exists' in message %}error{% endif %}">
                    {{ message }}
                </p>
            {% endif %}

            <form method="POST">

                <input type="text" name="faculty_id"
                    placeholder="Faculty ID" required>

                <input type="text" name="name"
                    placeholder="Faculty Name" required>

                <input type="email" name="email"
                    placeholder="Email Address" required>

                <input type="tel" name="mobile"
                    placeholder="Mobile Number" required>

                <select name="gender" required>
                    <option value="">Select Gender</option>
                    <option value="Male">Male</option>
                    <option value="Female">Female</option>
                    <option value="Other">Other</option>
                </select>

               

                <input type="text" name="designation"
                    placeholder="Designation" required>

                <input type="text"
                name="Event"
                placeholder="Event details"
                required>
                                     
                                            <input type="number"
                                             name="count"
                                            placeholder="Number of Participants"
                                            min="1"
                                            required>
                    

                <button type="submit">
                    Save Faculty
                </button>

            </form>

            <a href="/home" class="back">⬅ Back to Home</a>


        </div>

        <div class="table-box">

            <h2>📋 Registered Faculty</h2>

            <table>
                <tr>
                    <th>ID</th>
                    <th>Faculty ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Mobile</th>
                    <th>Gender</th>
                    <th>Department</th>
                    <th>Designation</th>
                    <th>Actions</th>
                </tr>

                {% for f in faculty_list %}
                <tr>
                    <td>{{ f['id'] }}</td>
                    <td>{{ f['faculty_id'] }}</td>
                    <td>{{ f['name'] }}</td>
                    <td>{{ f['email'] }}</td>
                    <td>{{ f['mobile'] }}</td>
                    <td>{{ f['gender'] }}</td>
                    <td>{{ f['department'] }}</td>
                    <td>{{ f['designation'] }}</td>
                   
                 <td>
    <a href="{{ url_for('edit_faculty', faculty_db_id=f['id']) }}">
        ✏️ Edit
    </a>

    <form method="POST"
          action="{{ url_for('delete_faculty', faculty_db_id=f['id']) }}"
          onsubmit="return confirm('Are you sure you want to delete this faculty?')">

        <button type="submit">🗑 Delete</button>
    </form>
</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="9">No faculty registered yet.</td>
                </tr>
                {% endfor %}
            </table>

        </div>

    </body>
    </html>
    """, faculty_list=faculty_list, message=message)


@app.route('/edit_faculty/<int:faculty_db_id>', methods=['GET', 'POST'])
def edit_faculty(faculty_db_id):

    conn = get_db_connection()

    faculty = conn.execute(
        "SELECT * FROM faculty WHERE id=?",
        (faculty_db_id,)
    ).fetchone()

    if faculty is None:
        conn.close()
        return "Faculty not found", 404

    message = ""

    if request.method == 'POST':

        values = (
            request.form['faculty_id'].strip(),
            request.form['name'].strip(),
            request.form['email'].strip(),
            request.form['mobile'].strip(),
            request.form['gender'],
            request.form['department'].strip(),
            request.form['designation'].strip()
        )

        try:
            conn.execute("""
                UPDATE faculty
                SET faculty_id=?, name=?, email=?,
                    mobile=?, gender=?, department=?, designation=?,
                WHERE id=?
            """, values + (faculty_db_id,))

            conn.commit()
            conn.close()

            return redirect(url_for('events'))

        except sqlite3.IntegrityError:
            conn.rollback()
            message = "Faculty ID already exists!"

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Edit Faculty</title>
        <style>
            body {
                font-family: Arial;
                background: linear-gradient(135deg, #667eea, #764ba2);
                min-height: 100vh;
                padding: 30px;
            }

            .box {
                background: white;
                max-width: 500px;
                margin: 30px auto;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
            }

            h1 {
                text-align: center;
                color: #5a4fcf;
            }

            input, select {
                width: 100%;
                padding: 12px;
                margin: 9px 0;
                box-sizing: border-box;
                border: 1px solid #ccc;
                border-radius: 7px;
            }

            button {
                width: 100%;
                padding: 14px;
                background: #5a4fcf;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                margin-top: 15px;
            }

            .message {
                color: red;
                text-align: center;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 20px;
                color: #5a4fcf;
                text-decoration: none;
            }
        </style>
    </head>

    <body>
        <div class="box">

            <h1>✏️ Edit Faculty</h1>

            {% if message %}
                <p class="message">{{ message }}</p>
            {% endif %}

            <form method="POST">

                <input name="faculty_id"
                    value="{{ faculty['faculty_id'] }}" required>

                <input name="name"
                    value="{{ faculty['name'] }}" required>

                <input type="email" name="email"
                    value="{{ faculty['email'] }}" required>

                <input name="mobile"
                    value="{{ faculty['mobile'] }}" required>

                <select name="gender" required>
                    <option value="Male"
                    {% if faculty['gender']=='Male' %}selected{% endif %}>Male</option>

                    <option value="Female"
                    {% if faculty['gender']=='Female' %}selected{% endif %}>Female</option>

                    <option value="Other"
                    {% if faculty['gender']=='Other' %}selected{% endif %}>Other</option>
                </select>

                <input name="department"
                    value="{{ faculty['department'] }}" required>

                <input name="designation"
                    value="{{ faculty['designation'] }}" required>

                <button type="submit">💾 Update Faculty</button>

            </form>

            <a href="{{ url_for('faculty') }}" class="back">
                ⬅ Back to Faculty
            </a>

        </div>
    </body>
    </html>
    """, faculty=faculty, message=message)


@app.route('/delete_faculty/<int:faculty_db_id>', methods=['POST'])
def delete_faculty(faculty_db_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM faculty WHERE id=?",
        (faculty_db_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('faculty'))
