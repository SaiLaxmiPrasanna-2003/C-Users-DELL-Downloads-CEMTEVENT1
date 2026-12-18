import os
import sqlite3
import smtplib
from email.message import EmailMessage

from flask import render_template_string, request, redirect, url_for, session, flash

from app import app, COLLEGE_PASSWORD
from app.database.connection import get_db_connection

@app.route('/reports')
def reports():

    conn = get_db_connection()

    # TOTAL COUNTS
    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_faculty = conn.execute(
        "SELECT COUNT(*) FROM faculty"
    ).fetchone()[0]

    total_courses = conn.execute(
        "SELECT COUNT(*) FROM courses"
    ).fetchone()[0]


    # DEPARTMENT-WISE STUDENT COUNT
    student_departments = conn.execute("""
        SELECT department, COUNT(*) AS total
        FROM students
        GROUP BY department
        ORDER BY total DESC
    """).fetchall()

    # DEPARTMENT-WISE FACULTY COUNT
    faculty_departments = conn.execute("""
        SELECT department, COUNT(*) AS total
        FROM faculty
        GROUP BY department
        ORDER BY total DESC
    """).fetchall()
    

    # COURSE DETAILS
    course_details = conn.execute("""
        SELECT course_id, course_name, department,
               duration, fees
        FROM courses
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Reports Dashboard</title>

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
                padding: 25px;
            }

            h1 {
                text-align: center;
                color: white;
                margin: 25px 0;
            }

            .dashboard {
                max-width: 1100px;
                margin: auto;
            }

            .cards {
                display: flex;
                justify-content: center;
                flex-wrap: wrap;
                gap: 20px;
                margin: 35px 0;
            }

            .card {
                background: white;
                color: #333;
                width: 250px;
                padding: 30px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 8px 20px #0003;
                transition: 0.3s;
            }

            .card:hover {
                transform: translateY(-8px);
            }

            .card h2 {
                color: #5a4fcf;
                font-size: 35px;
                margin: 15px 0;
            }

            .card p {
                font-weight: bold;
                color: #666;
            }

            .report-box {
                background: white;
                color: #333;
                padding: 25px;
                margin: 25px auto;
                border-radius: 15px;
                box-shadow: 0 8px 20px #0003;
                overflow-x: auto;
            }

            .report-box h2 {
                text-align: center;
                color: #5a4fcf;
                margin-bottom: 20px;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th, td {
                padding: 13px;
                border: 1px solid #ddd;
                text-align: center;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }

            .back {
                display: block;
                width: fit-content;
                margin: 30px auto;
                background: #ffd166;
                color: #22223b;
                padding: 13px 30px;
                border-radius: 25px;
                text-decoration: none;
                font-weight: bold;
            }

            .back:hover {
                background: #06d6a0;
            }
        </style>
    </head>

    <body>

        <div class="dashboard">

            <h1>📊 College Reports Dashboard</h1>

            <!-- TOTAL COUNT CARDS -->
            <div class="cards">

                <div class="card">
                    <h1>👨‍🎓</h1>
                    <h2>{{ total_students }}</h2>
                    <p>Total Students</p>
                </div>

                <div class="card">
                    <h1>👩‍🏫</h1>
                    <h2>{{ total_faculty }}</h2>
                    <p>Total Faculty</p>
                </div>


            </div>

            <!-- STUDENT REPORT -->
            <div class="report-box">

                <h2>🎓 Department-wise Student Report</h2>

                <table>
                    <tr>
                        <th>Department</th>
                        <th>Total Students</th>
                    </tr>

                    {% for item in student_departments %}
                    <tr>
                        <td>{{ item['department'] }}</td>
                        <td>{{ item['total'] }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="2">No student records found.</td>
                    </tr>
                    {% endfor %}
                </table>

            </div>

            <!-- FACULTY REPORT -->
            <div class="report-box">

                <h2>👩‍🏫 Department-wise Faculty Report</h2>

                <table>
                    <tr>
                        <th>Department</th>
                        <th>Total Faculty</th>
                    </tr>

                    {% for item in faculty_departments %}
                    <tr>
                        <td>{{ item['department'] }}</td>
                        <td>{{ item['total'] }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="2">No faculty records found.</td>
                    </tr>
                    {% endfor %}
                </table>

            </div>

            <div style="text-align:center; margin:25px;">
    <a href="/event_report"
       style="background:#5a4fcf;
              color:white;
              padding:15px 25px;
              border-radius:10px;
              text-decoration:none;
              font-weight:bold;">
        View Event Registration Report
    </a>
</div>

            <!-- COURSE REPORT -->
            <div class="report-box">

                <h2>📚 Course Details Report</h2>

                <table>
                    <tr>
                        <th>Course ID</th>
                        <th>Course Name</th>
                        <th>Department</th>
                        <th>Duration</th>
                        <th>Fees</th>
                    </tr>

                    {% for c in course_details %}
                    <tr>
                        <td>{{ c['course_id'] }}</td>
                        <td>{{ c['course_name'] }}</td>
                        <td>{{ c['department'] }}</td>
                        <td>{{ c['duration'] }}</td>
                        <td>₹{{ c['fees'] }}</td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="5">No course records found.</td>
                    </tr>
                    {% endfor %}
                </table>

            </div>

            <a href="/home" class="back">⬅ Back to Home</a>

        </div>

    </body>
    </html>
    """,
    total_students=total_students,
    total_faculty=total_faculty,
    total_courses=total_courses,
    student_departments=student_departments,
    faculty_departments=faculty_departments,
    course_details=course_details)


@app.route('/event_report')
def event_report():

    conn = get_db_connection()

    # Total event registrations
    total_registrations = conn.execute("""
        SELECT COUNT(*) FROM event_registrations
    """).fetchone()[0]

    # Total participants
    total_participants = conn.execute("""
        SELECT COALESCE(SUM(participant_count), 0)
        FROM event_registrations
    """).fetchone()[0]

    # Event-wise report
    event_summary = conn.execute("""
        SELECT event_name,
               COUNT(*) AS total_registrations,
               SUM(participant_count) AS total_participants
        FROM event_registrations
        GROUP BY event_name
        ORDER BY total_registrations DESC
    """).fetchall()

    # All registration details
    registrations = conn.execute("""
        SELECT * FROM event_registrations
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Event Registration Report</title>
        <style>
            body {
                font-family: Arial;
                background: linear-gradient(135deg,#667eea,#764ba2);
                padding: 25px;
            }

            h1, h2 {
                text-align: center;
                color: white;
            }

            .cards {
                display: flex;
                justify-content: center;
                gap: 20px;
                flex-wrap: wrap;
                margin: 25px;
            }

            .card {
                background: white;
                padding: 25px;
                border-radius: 12px;
                text-align: center;
                min-width: 220px;
            }

            .card h2 {
                color: #5a4fcf;
            }

            .report-box {
                background: white;
                padding: 20px;
                margin: 25px auto;
                border-radius: 12px;
                max-width: 1200px;
                overflow-x: auto;
            }

            table {
                width: 100%;
                border-collapse: collapse;
            }

            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: center;
            }

            th {
                background: #5a4fcf;
                color: white;
            }

            tr:nth-child(even) {
                background: #f2f2f2;
            }

            .back {
                display: block;
                text-align: center;
                color: white;
                margin: 25px;
                font-weight: bold;
            }
        </style>
    </head>

    <body>

        <h1>Event Registration Report</h1>

        <div class="cards">
            <div class="card">
                <h2>{{ total_registrations }}</h2>
                <p>Total Registrations</p>
            </div>

            <div class="card">
                <h2>{{ total_participants }}</h2>
                <p>Total Participants</p>
            </div>
        </div>

        <div class="report-box">
            <h2 style="color:#5a4fcf;">Event-wise Summary</h2>

            <table>
                <tr>
                    <th>Event Name</th>
                    <th>Total Registrations</th>
                    <th>Total Participants</th>
                </tr>

                {% for item in event_summary %}
                <tr>
                    <td>{{ item['event_name'] }}</td>
                    <td>{{ item['total_registrations'] }}</td>
                    <td>{{ item['total_participants'] }}</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="3">No event records found.</td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <div class="report-box">
            <h2 style="color:#5a4fcf;">All Registration Details</h2>

            <table>
                <tr>
                    <th>ID</th>
                    <th>Event Name</th>
                    <th>Student Name</th>
                    <th>Student ID</th>
                    <th>Email</th>
                    <th>Mobile</th>
                    <th>Gender</th>
                    <th>Department</th>
                    <th>Event Details</th>
                    <th>Participants</th>
                </tr>

                {% for r in registrations %}
                <tr>
                    <td>{{ r['id'] }}</td>
                    <td>{{ r['event_name'] }}</td>
                    <td>{{ r['student_name'] }}</td>
                    <td>{{ r['student_id'] }}</td>
                    <td>{{ r['email'] }}</td>
                    <td>{{ r['mobile'] }}</td>
                    <td>{{ r['gender'] }}</td>
                    <td>{{ r['department'] }}</td>
                    <td>{{ r['event_details'] }}</td>
                    <td>{{ r['participant_count'] }}</td>
                </tr>
                {% else %}
                <tr>
                    <td colspan="10">No registrations found.</td>
                </tr>
                {% endfor %}
            </table>
        </div>

        <a href="/reports" class="back">Back to Reports</a>
        <a href="/home" class="back">Back to Home</a>

    </body>
    </html>
    """,
    total_registrations=total_registrations,
    total_participants=total_participants,
    event_summary=event_summary,
    registrations=registrations)
