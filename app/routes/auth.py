import os
import sqlite3
import smtplib
from email.message import EmailMessage
from app import app
from flask import render_template_string, request, redirect, url_for, session, flash

from flask import request, redirect, url_for, session

# Public pages - Login required లేదు
public_endpoints = {
    "welcome",
    "aura_welcome_poster",
    "static"
}

@app.before_request
def require_login():

    if request.endpoint in public_endpoints:
        return

    if not session.get("logged_in"):
        return redirect(url_for("welcome"))


from app import app, COLLEGE_PASSWORD
from app.database.connection import get_db_connection

@app.route('/', methods=['GET', 'POST'])
def welcome():

    error = ""

    if request.method == 'POST':

        password = request.form.get('password')

        if password == COLLEGE_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('home'))


        else:
            error = "Incorrect Password! Please Try Again."

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Welcome - College Management</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                min-height: 100vh;
                background: linear-gradient(
                    135deg, #ff69b4, #667eea, #00c6ff
                );
                display: flex;
                justify-content: center;
                align-items: center;
                overflow: hidden;
            }

            .welcome-box {
                background: rgba(255,255,255,0.95);
                width: 430px;
                padding: 45px 35px;
                border-radius: 25px;
                text-align: center;
                box-shadow: 0 15px 45px #0004;
                animation: appear 1.2s ease;
                position: relative;
                z-index: 2;
            }

            @keyframes appear {
                from {
                    opacity: 0;
                    transform: scale(0.7);
                }
                to {
                    opacity: 1;
                    transform: scale(1);
                }
            }

            .logo {
                font-size: 65px;
                margin-bottom: 15px;
            }

            h1 {
                color: #5544bb;
                font-size: 29px;
                margin-bottom: 12px;
            }

            .subtitle {
                color: #ff4f9a;
                font-weight: bold;
                margin-bottom: 25px;
            }

            .welcome-text {
                color: #555;
                line-height: 1.7;
                margin-bottom: 25px;
            }

            input {
                width: 100%;
                padding: 15px;
                border: 2px solid #aaaaff;
                border-radius: 10px;
                font-size: 16px;
                margin-bottom: 20px;
                outline: none;
            }

            input:focus {
                border-color: #ff69b4;
            }

            button {
                width: 100%;
                padding: 15px;
                border: none;
                border-radius: 30px;
                background: linear-gradient(
                    90deg, #ff69b4, #667eea
                );
                color: white;
                font-size: 17px;
                font-weight: bold;
                cursor: pointer;
                transition: 0.3s;
            }

            button:hover {
                transform: scale(1.05);
                box-shadow: 0 7px 20px #ff69b488;
            }

            .error {
                color: red;
                margin-bottom: 15px;
                font-weight: bold;
            }

            .footer {
                margin-top: 25px;
                color: #777;
                font-size: 13px;
            }

            .door-left, .door-right {
                position: fixed;
                top: 0;
                width: 50%;
                height: 100%;
                z-index: 5;
                pointer-events: none;
            }

            .door-left {
                left: 0;
                background: linear-gradient(135deg,#ff69b4,#667eea);
                animation: openLeft 1.5s forwards;
            }

            .door-right {
                right: 0;
                background: linear-gradient(135deg,#667eea,#00c6ff);
                animation: openRight 1.5s forwards;
            }

            @keyframes openLeft {
                to { transform: translateX(-100%); }
            }

            @keyframes openRight {
                to { transform: translateX(100%); }
            }

            @media(max-width:500px) {
                .welcome-box {
                    width: 90%;
                    padding: 30px 20px;
                }
            }
        </style>
    </head>

    <body>

        <div class="door-left"></div>
        <div class="door-right"></div>

        <div class="welcome-box">

            <div class="logo">🎓</div>

            <h1>Welcome to Our College</h1>

            <p class="subtitle">
                College Management System
            </p>

            <p class="welcome-text">
                Smart Education | Smart Management
                <br>
                Please enter your password to continue.
            </p>

            {% if error %}
                <p class="error">{{ error }}</p>
            {% endif %}

            <form method="POST">

                <input
                    type="password"
                    name="password"
                    placeholder="🔒 Enter Your Password"
                    required
                >

                <button type="submit">
                    🚀 Enter College Portal
                </button>

            </form>

            <div class="footer">
                © 2026 College Management System
            </div>

        </div>

    </body>
    </html>
    """, error=error)


@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('welcome'))


@app.before_request
def protect_pages():

    # QR welcome posters must be viewable without logging into the college portal.
    if request.endpoint in {'welcome', 'aura_welcome_poster'}:
        return None

    if not session.get('logged_in'):
        return redirect(url_for('welcome'))
