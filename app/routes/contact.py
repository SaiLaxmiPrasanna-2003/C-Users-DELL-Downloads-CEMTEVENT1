import os
import sqlite3
import smtplib
from email.message import EmailMessage

from flask import render_template_string, request, redirect, url_for, session, flash

from app import app, COLLEGE_PASSWORD
from app.database.connection import get_db_connection

@app.route('/contact', methods=['GET', 'POST'])
def contact():

    message = ""
    error = False

    if request.method == 'POST':

        name = request.form['name'].strip()
        email = request.form['email'].strip()
        msg = request.form['message'].strip()

        try:
            mail = EmailMessage()

            mail['Subject'] = "New College Website Message"
            mail['From'] = os.environ.get('GMAIL_USER')
            mail['To'] = "prasanna.itsyntax@gmail.com"
            mail['Reply-To'] = email

            mail.set_content(f"""
New Message Received!

Student Name: {name}
Student Email: {email}

Message:
{msg}
""")

            with smtplib.SMTP('smtp.gmail.com', 587, timeout=30) as smtp:
              
                 smtp.ehlo()
                 smtp.starttls()
                 smtp.ehlo() 
                 smtp.login(
                    os.environ.get('GMAIL_USER'),
                    os.environ.get('GMAIL_APP_PASSWORD')
                )

                 smtp.send_message(mail)

            message = "Thank you! Your message has been sent successfully!"

        except Exception as e:
            print("Email Error:", e)
            message = "Email could not be sent. Please try again."
            error = True

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Contact Us - College Management</title>

        <meta name="viewport" content="width=device-width, initial-scale=1.0">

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

            .container {
                max-width: 1050px;
                margin: 30px auto;
                background: white;
                padding: 35px;
                border-radius: 20px;
                box-shadow: 0 10px 35px rgba(0,0,0,0.2);
            }

            h1 {
                text-align: center;
                color: #5a4fcf;
                font-size: 35px;
                margin-bottom: 30px;
            }

            .content {
                display: flex;
                gap: 30px;
                flex-wrap: wrap;
            }

            .details, .form-box {
                flex: 1;
                min-width: 280px;
                padding: 25px;
                border-radius: 15px;
            }

            .details {
                background: #f1f0ff;
                line-height: 2.5;
            }

            .details h2, .form-box h2 {
                color: #5a4fcf;
                margin-bottom: 20px;
                font-size: 23px;
            }

            .details p {
                color: #444;
                font-size: 15px;
            }

            .form-box {
                background: #fafaff;
            }

            input, textarea {
                width: 100%;
                padding: 14px;
                margin: 10px 0;
                border: 1px solid #d5d2f5;
                border-radius: 8px;
                font-size: 15px;
                font-family: Arial, sans-serif;
            }

            input:focus, textarea:focus {
                outline: none;
                border-color: #667eea;
                box-shadow: 0 0 5px #667eea;
            }

            textarea {
                resize: vertical;
            }

            button {
                width: 100%;
                padding: 14px;
                background: linear-gradient(135deg, #667eea, #764ba2);
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                margin-top: 10px;
            }

            button:hover {
                background: #06a88b;
            }

            .success {
                color: green;
                text-align: center;
                margin-top: 15px;
                font-weight: bold;
            }

            .error {
                color: red;
            }

            .back {
                display: block;
                text-align: center;
                margin-top: 25px;
                color: #5a4fcf;
                text-decoration: none;
                font-weight: bold;
            }

            .back:hover {
                color: #06a88b;
            }

            .map-link {
                color: #5a4fcf;
                font-weight: bold;
                text-decoration: none;
            }

            .map-link:hover {
                text-decoration: underline;
            }

            @media(max-width: 600px) {
                body {
                    padding: 12px;
                }

                .container {
                    padding: 20px;
                }

                .content {
                    flex-direction: column;
                }

                h1 {
                    font-size: 27px;
                }
            }
        </style>
    </head>

    <body>

        <div class="container">

            <h1>📞 Contact Us</h1>

            <div class="content">

                <div class="details">

                    <h2>🎓 College Details</h2>

                    <p>🏛️ <b>College:</b>
                    University Post Graduate College</p>

                    <p>🎓 <b>University:</b>
                    Satavahana University</p>

                    <p>📚 <b>Courses:</b> MCA & MBA & MCOM</p>

                    <p>📍 <b>Location:</b>
                    Godavarikhani, Telangana</p>

                    <p>📮 <b>PIN Code:</b> 505209</p>

                    <p>📧 <b>Email:</b>
                    <a href="mailto:prasanna.itsyntax@gmail.com">
                    prasanna.itsyntax@gmail.com</a></p>

                    <p>
                    📍 <a class="map-link"
                    href="https://www.google.com/maps/search/?api=1&query=University+Post+Graduate+College+Godavarikhani"
                    target="_blank">
                    View College Location
                    </a>
                    </p>

                </div>

                <div class="form-box">

                    <h2>✉️ Send Us a Message</h2>

                    <form method="POST">

                        <input type="text"
                        name="name"
                        placeholder="Your Name"
                        required>

                        <input type="email"
                        name="email"
                        placeholder="Your Email"
                        required>

                        <textarea name="message"
                        placeholder="Your Message"
                        rows="6" required></textarea>

                        <button type="submit">
                        📩 Submit Message
                        </button>

                    </form>

                    {% if message %}
                        <p class="success {% if error %}error{% endif %}">
                            {{ message }}
                        </p>
                    {% endif %}

                </div>

            </div>

            <a href="/" class="back">
                ⬅ Back to Home
            </a>

        </div>

    </body>
    </html>
    """, message=message, error=error)
