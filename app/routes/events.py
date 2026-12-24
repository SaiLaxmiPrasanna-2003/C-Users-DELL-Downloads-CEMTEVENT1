import os
import io
import uuid
import base64
import smtplib
from email.message import EmailMessage

import qrcode
from flask import render_template_string, request, redirect, url_for, flash, abort
from pathlib import Path
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env", override=True)
from app import app
from app.database.connection import get_db_connection

COLLEGE_EMAIL = "prasanna.itsyntax@gmail.com"


ALLOWED_EVENTS = {
    "Freshers Day", "Farewell Party", "Annual Day",
    "Technical Fest", "Sports Day", "Guest Lecture"
}
ALLOWED_GROUPS = {"Junior", "Senior", "Faculty"}


def make_qr_data(registration_code, poster_url):
    """Return a QR image that opens this participant's personal welcome poster."""
    image = qrcode.make(poster_url)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii"), buffer.getvalue()



def send_registration_email(registration, qr_bytes):

    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")

    if not gmail_user or not gmail_password:
        raise RuntimeError(
            "Gmail environment variables are missing"
        )

    msg = EmailMessage()

    msg["Subject"] = (
        f"New Event Registration: "
        f"{registration['event_name']}"
    )

    msg["From"] = gmail_user
    msg["To"] = COLLEGE_EMAIL

    msg.set_content(
        f"""
New Event Registration Received!

Registration ID: {registration['registration_code']}
Event: {registration['event_name']}
Category: {registration['participant_type']}

Name: {registration['participant_name']}
ID: {registration['participant_id']}
Email: {registration['email']}
Mobile: {registration['mobile']}
Gender: {registration['gender']}
Department: {registration['department']}
Designation: {registration.get('designation') or 'N/A'}

Event Details: {registration['event_details']}
Event Date: {registration['event_date']}
"""
    )

    msg.add_attachment(
        qr_bytes,
        maintype="image",
        subtype="png",
        filename=f"{registration['registration_code']}.png"
    )

    with smtplib.SMTP(
        "smtp.gmail.com", 587, timeout=30
    ) as server:

        server.ehlo()
        server.starttls()
        server.ehlo()

        server.login(gmail_user, gmail_password)

        server.send_message(msg)

    app.logger.info("Registration email sent successfully")

    msg.set_content(
        "A new event registration was submitted.\n\n"
        f"Registration ID: {registration['registration_code']}\n"
        f"Event: {registration['event_name']}\n"
        f"Category: {registration['participant_type']}\n"
        f"Name: {registration['participant_name']}\n"
        f"ID: {registration['participant_id']}\n"
        f"Email: {registration['email']}\n"
        f"Mobile: {registration['mobile']}\n"
        f"Gender: {registration['gender']}\n"
        f"Department: {registration['department']}\n"
        f"Designation: {registration.get('designation') or 'N/A'}\n"
        f"Event / Activity: {registration['event_details']}\n"
        f"Number of Participants: {registration['participant_count']}\n"
        f"Event Date: {registration['event_date']}\n"
    )
    msg.add_attachment(qr_bytes, maintype="image", subtype="png",
                       filename=f"{registration['registration_code']}.png")

    with smtplib.SMTP("smtp.gmail.com", 587, timeout=25) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(gmail_user, gmail_password)
        server.send_message(msg)


@app.route('/events')
def events():
    event_name = request.args.get('event', 'College Event').strip()
    if event_name not in ALLOWED_EVENTS:
        event_name = 'College Event'
    return render_template_string("""
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ event_name }} | Registration Categories</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;font-family:Arial;background:linear-gradient(135deg,#dbeafe,#fce7f3,#ffedd5);color:#29234b}
header{padding:30px 15px;text-align:center;color:white;background:linear-gradient(110deg,#1689f5,#7544d8,#ec35a5)}
nav{padding:15px;text-align:center;background:#28266f}nav a{color:white;text-decoration:none;margin:0 12px;font-weight:bold}
h2{text-align:center;color:#6536b5;margin:38px 10px 8px}.sub{text-align:center;color:#555}
.cards{display:flex;justify-content:center;gap:24px;flex-wrap:wrap;padding:35px 15px 60px}
.card{display:block;width:285px;padding:30px 22px;text-align:center;text-decoration:none;background:white;border-radius:22px;box-shadow:0 8px 25px #3332;border-bottom:7px solid #1689f5;transition:.2s}
.card:nth-child(2){border-color:#ec35a5}.card:nth-child(3){border-color:#f59e0b}.card:hover{transform:translateY(-8px)}
.emoji{font-size:55px}.card h3{color:#6540bf;font-size:25px}.card p{color:#555;line-height:1.6}.btn{display:inline-block;margin-top:15px;padding:12px 20px;border-radius:25px;color:white;background:linear-gradient(90deg,#1689f5,#ec35a5);font-weight:bold}
footer{text-align:center;padding:20px;background:#28266f;color:white}
</style></head><body>
<header><h1>🎓 College Management System</h1><p>Event Registration Portal</p></header>
<nav><a href="{{ url_for('home') }}">Home</a><a href="{{ url_for('events', event=event_name) }}">Events</a><a href="{{ url_for('students') }}">Students</a><a href="{{ url_for('faculty') }}">Faculty</a><a href="{{ url_for('reports') }}">Reports</a></nav>
<h2>Register for {{ event_name }}</h2><p class="sub">Choose your registration category</p>
<section class="cards">
<a class="card" href="{{ url_for('register_event', event=event_name, group='Junior') }}"><div class="emoji">🧒</div><h3>Junior</h3><p>For junior students. Enter your class, student ID and contact details.</p><span class="btn">Junior Registration</span></a>
<a class="card" href="{{ url_for('register_event', event=event_name, group='Senior') }}"><div class="emoji">🎓</div><h3>Senior</h3><p>For senior / postgraduate students. Enter your course and student details.</p><span class="btn">Senior Registration</span></a>
<a class="card" href="{{ url_for('register_event', event=event_name, group='Faculty') }}"><div class="emoji">👩‍🏫</div><h3>Faculty</h3><p>For teaching staff. Enter faculty ID, department and designation.</p><span class="btn">Faculty Registration</span></a>
</section><footer>© 2026 College Management System</footer></body></html>
""", event_name=event_name)


@app.route('/register_event', methods=['GET', 'POST'])
def register_event():
    event_name = request.args.get('event', 'College Event').strip()
    participant_type = request.args.get('group', 'Junior').strip()
    if event_name not in ALLOWED_EVENTS:
        event_name = 'College Event'
    if participant_type not in ALLOWED_GROUPS:
        participant_type = 'Junior'

    if request.method == 'POST':
        event_name = request.form.get('event_name', event_name).strip()
        participant_type = request.form.get('participant_type', participant_type).strip()
        if event_name not in ALLOWED_EVENTS or participant_type not in ALLOWED_GROUPS:
            return "Invalid event or registration category.", 400

        name = request.form.get('participant_name', '').strip()
        participant_id = request.form.get('participant_id', '').strip()
        email = request.form.get('email', '').strip()
        mobile = request.form.get('mobile', '').strip()
        gender = request.form.get('gender', '').strip()
        department = request.form.get('department', '').strip()
        designation = request.form.get('designation', '').strip()
        event_details = request.form.get('event_details', '').strip()
        event_date = request.form.get('event_date', '').strip()

        if not all([name, participant_id, email, mobile, gender, department, event_details, event_date]):
            return "Please complete all required fields.", 400
        if participant_type == 'Faculty' and not designation:
            return "Please enter faculty designation.", 400

        registration_code = "SU-" + uuid.uuid4().hex[:10].upper()
        conn = get_db_connection()
        cursor = conn.execute("""
            INSERT INTO event_registrations
            (registration_code, event_name, participant_type, participant_name,
             participant_id, student_name, student_id, email, mobile, gender,
             department, designation, event_details, participant_count, event_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
        """, (registration_code, event_name, participant_type, name,
              participant_id, name, participant_id, email, mobile, gender,
              department, designation or None, event_details, event_date))
        registration_id = cursor.lastrowid
        conn.commit()
        conn.close()

        registration = {
            "id": registration_id, "registration_code": registration_code,
            "event_name": event_name, "participant_type": participant_type,
            "participant_name": name, "participant_id": participant_id,
            "email": email, "mobile": mobile, "gender": gender,
            "department": department, "designation": designation,
            "event_details": event_details, "participant_count": 1,
            "event_date": event_date
        }
        # The QR contains a web address, not plain registration text.
        # The address must be reachable by the phone scanning the QR code.
       
        # Generate poster URL
        scheme = (
            "https"
            if request.host.endswith(".onrender.com")
            else "http"
        )

        poster_url = url_for(
            "aura_welcome_poster",
            registration_code=registration_code,
            _external=True,
            _scheme=scheme
        )

        app.logger.info("Poster URL: %s", poster_url)


        # Generate QR code with poster link
        qr_data, qr_bytes = make_qr_data(
            registration_code,
            poster_url
        )

        # Send registration email
        try:
            send_registration_email(registration, qr_bytes)

            email_status = (
                "Registration successful! "
                "Email notification sent to the college email."
            )

        except Exception as exc:
            app.logger.exception(
                "Event registration email failed"
            )

            email_status = (
                "Registration saved successfully, "
                "but email could not be sent. "
                "Please check Gmail settings. "
                "Your QR code is ready below."
            )

        return render_template_string(
            RESULT_TEMPLATE,
            registration=registration,
            qr_data=qr_data,
            email_status=email_status
        )

    return render_template_string(
        FORM_TEMPLATE,
        event_name=event_name,
        participant_type=participant_type
    )

FORM_TEMPLATE = """
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ participant_type }} Registration</title><style>
*{box-sizing:border-box}body{margin:0;padding:25px 12px;min-height:100vh;font-family:Arial;background:linear-gradient(135deg,#dbeafe,#fce7f3,#ffedd5)}
.form{max-width:650px;margin:25px auto;background:white;padding:32px;border-radius:22px;box-shadow:0 10px 30px #3332}
h1{text-align:center;color:#673ab7;margin-bottom:8px}.sub{text-align:center;color:#ec4899;margin-bottom:25px}
label{display:block;margin:13px 0 6px;font-weight:bold;color:#38345b}
input,select{width:100%;padding:13px;border:1px solid #c9c5e8;border-radius:9px;font-size:15px}
button,.back{display:block;width:100%;padding:14px;margin-top:22px;border:0;border-radius:25px;text-align:center;text-decoration:none;color:white;font-size:16px;font-weight:bold;background:linear-gradient(90deg,#1689f5,#ec35a5);cursor:pointer}
.back{background:#5c5684;margin-top:12px}
</style></head><body><main class="form">
<h1>📝 {{ participant_type }} Registration</h1><p class="sub">{{ event_name }}</p>
<form method="POST">
<input type="hidden" name="event_name" value="{{ event_name }}"><input type="hidden" name="participant_type" value="{{ participant_type }}">
<label>{% if participant_type == 'Faculty' %}Faculty Name{% else %}Student Name{% endif %}</label><input name="participant_name" required placeholder="Enter full name">
<label>{% if participant_type == 'Faculty' %}Faculty ID{% else %}Student ID{% endif %}</label><input name="participant_id" required placeholder="Enter ID">
<label>Email Address</label><input type="email" name="email" required placeholder="Enter email address">
<label>Mobile Number</label><input type="tel" name="mobile" pattern="[0-9]{10}" required placeholder="10-digit mobile number">
<label>Gender</label><select name="gender" required><option value="">Select gender</option><option>Female</option><option>Male</option><option>Other</option></select>
<label>Department / Course</label><input name="department" required placeholder="e.g. MCA / MBA">
{% if participant_type == 'Faculty' %}<label>Designation</label><input name="designation" required placeholder="e.g. Assistant Professor">{% endif %}
{% if participant_type == 'Junior' %}<label>Class / Year</label><input name="event_details" required placeholder="e.g. Intermediate 1st Year">{% elif participant_type == 'Senior' %}<label>Course / Year</label><input name="event_details" required placeholder="e.g. MCA 2nd Year">{% else %}<label>Event Role / Activity</label><input name="event_details" required placeholder="e.g. Event Coordinator">{% endif %}
<label>Event Date</label><input type="date" name="event_date" required>
<button type="submit">Submit Registration & Generate QR</button></form>
<a class="back" href="{{ url_for('events', event=event_name) }}">← Back to Registration Categories</a>
</main></body></html>
"""


RESULT_TEMPLATE = """
<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Registration Successful</title><style>
*{box-sizing:border-box}body{margin:0;padding:25px 12px;min-height:100vh;font-family:Arial;background:linear-gradient(135deg,#dbeafe,#fce7f3,#ffedd5)}
.card{max-width:650px;margin:25px auto;padding:32px;background:white;border-radius:22px;text-align:center;box-shadow:0 10px 30px #3332}
h1{color:#14966b}.code{font-size:22px;color:#673ab7;font-weight:bold;margin:15px}
img{width:230px;height:230px;margin:15px auto;display:block}.status{padding:13px;background:#eef8ff;border-radius:10px;color:#334}
a{display:inline-block;margin:10px;padding:13px 20px;border-radius:24px;background:linear-gradient(90deg,#1689f5,#ec35a5);color:white;text-decoration:none;font-weight:bold}
</style></head><body><main class="card">
<h1>✅ Registration Successful!</h1><p>Your event registration has been saved.</p>
<div class="code">{{ registration['registration_code'] }}</div>
<p><b>Event:</b> {{ registration['event_name'] }}<br><b>Category:</b> {{ registration['participant_type'] }}<br><b>Name:</b> {{ registration['participant_name'] }}</p>
<img src="{{ qr_data }}" alt="Registration QR Code"><p>Show this QR code at the event check-in desk.</p>
<p class="status">{{ email_status }}</p>
<a href="{{ qr_data }}" download="{{ registration['registration_code'] }}.png">Download QR Code</a>
<a href="{{ url_for('home') }}">Back to Home</a>
</main></body></html>
"""

@app.route('/aura-welcome/<registration_code>')
def aura_welcome_poster(registration_code):
    """Public, personalized AURA poster opened by scanning the QR code."""
    conn = get_db_connection()
    registration = conn.execute(
        "SELECT registration_code, event_name, participant_name, participant_type "
        "FROM event_registrations WHERE registration_code = ?",
        (registration_code,)
    ).fetchone()
    conn.close()

    if registration is None:
        abort(404)

    # Use Indian Standard Time for the scan timestamp.
    scanned_at = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%d %B %Y | %I:%M:%S %p IST")
    return render_template_string(AURA_POSTER_TEMPLATE,
                                  registration=registration,
                                  scanned_at=scanned_at)


AURA_POSTER_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#160d2b">
<title>Welcome to AURA</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;padding:22px 12px;display:flex;align-items:center;justify-content:center;
font-family:Georgia,'Times New Roman',serif;color:#fff8e8;
background:radial-gradient(circle at 50% 0%,#65408d 0,#24143e 42%,#10091e 100%)}
.poster{position:relative;overflow:hidden;width:min(100%,650px);min-height:780px;padding:38px 25px;
text-align:center;border:2px solid #d8b66b;border-radius:28px;
background:linear-gradient(160deg,#35204fdd,#160d2bee),radial-gradient(circle,#8c5aa0,#160d2b);
box-shadow:0 20px 65px #0009}
.poster:before,.poster:after{content:'✦   ✧       ✦       ✧   ✦';position:absolute;left:0;right:0;color:#e6c77c;opacity:.7;letter-spacing:15px;font-size:20px}
.poster:before{top:18px}.poster:after{bottom:18px}
.logo{width:126px;height:126px;margin:14px auto 24px;border:2px solid #e5c77f;border-radius:50%;
display:flex;align-items:center;justify-content:center;color:#f8dda0;font-family:Arial,sans-serif;font-size:29px;
font-weight:800;letter-spacing:5px;box-shadow:0 0 28px #e5c77f55,inset 0 0 20px #e5c77f22}
.kicker{font: bold 13px Arial,sans-serif;letter-spacing:6px;color:#e8cb8a;text-transform:uppercase}
h1{font-size:clamp(36px,8vw,62px);line-height:1.05;margin:18px 0 8px;color:#f7d990;letter-spacing:3px}
.event{font:600 16px Arial,sans-serif;letter-spacing:3px;color:#fff1ce;text-transform:uppercase}
.rule{width:75%;height:1px;margin:30px auto;background:linear-gradient(90deg,transparent,#e7c77d,transparent)}
.welcome{font:14px Arial,sans-serif;letter-spacing:4px;color:#e8cb8a;text-transform:uppercase}
.name{font-size:clamp(30px,7vw,48px);line-height:1.15;margin:16px 0;color:#fff}
.message{max-width:440px;margin:0 auto;color:#f1e6d3;font:16px/1.7 Arial,sans-serif}
.timestamp{margin:42px auto 0;padding:15px 12px;border-top:1px solid #d9b96c88;border-bottom:1px solid #d9b96c88;
font:12px/1.7 Arial,sans-serif;letter-spacing:1px;color:#e8d6b2}
.footer{margin-top:26px;color:#e8cb8a;font:11px Arial,sans-serif;letter-spacing:4px}
@media(max-width:480px){.poster{min-height:700px;padding:34px 18px}.logo{width:108px;height:108px}.timestamp{margin-top:32px}}
</style>
</head>
<body>
<main class="poster">
  <div class="logo" aria-label="AURA logo">AURA</div>
  <div class="kicker">You are invited</div>
  <h1>WELCOME</h1>
  <div class="event">AURA · {{ registration['event_name'] }}</div>
  <div class="rule"></div>
  <div class="welcome">A special welcome for</div>
  <div class="name">{{ registration['participant_name'] }}</div>
  <p class="message">We are delighted to have you with us. Get ready to celebrate, make memories and enjoy the moment!</p>
  <div class="timestamp">YOUR QR WAS SCANNED<br>{{ scanned_at }}</div>
  <div class="footer">AURA · CELEBRATE THE MOMENT</div>
</main>
</body>
</html>
"""


@app.route('/event_registrations')
def event_registrations():
    conn = get_db_connection()
    registrations = conn.execute(
        "SELECT * FROM event_registrations ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template_string("""
    <h1>Event Registrations</h1>
    <table border="1" cellpadding="8"><tr><th>Code</th><th>Event</th><th>Category</th><th>Name</th><th>ID</th><th>Email</th><th>Mobile</th><th>Department</th><th>Date</th></tr>
    {% for r in registrations %}<tr><td>{{ r['registration_code'] or r['id'] }}</td><td>{{ r['event_name'] }}</td><td>{{ r['participant_type'] }}</td><td>{{ r['participant_name'] or r['student_name'] }}</td><td>{{ r['participant_id'] or r['student_id'] }}</td><td>{{ r['email'] }}</td><td>{{ r['mobile'] }}</td><td>{{ r['department'] }}</td><td>{{ r['event_date'] }}</td></tr>{% else %}<tr><td colspan="9">No registrations yet.</td></tr>{% endfor %}</table>
    <p><a href="{{ url_for('home') }}">Back to Home</a></p>
    """, registrations=registrations)
