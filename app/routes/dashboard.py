import os
import sqlite3
import smtplib
from email.message import EmailMessage

from flask import render_template_string, request, redirect, url_for, session, flash

from app import app, COLLEGE_PASSWORD
from app.database.connection import get_db_connection

@app.route('/home')
def home():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>College Events</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial;
                background: linear-gradient(135deg,
                    #ede9fe, #fce7f3, #dbeafe);
                min-height: 100vh;
            }

            nav {
                background: linear-gradient(90deg,
                    #7c3aed, #ec4899, #0ea5e9);
                padding: 20px;
                text-align: center;
            }

            nav a {
                color: white;
                text-decoration: none;
                margin: 15px;
                font-weight: bold;
            }

            h1 {
                text-align: center;
                color: #7c3aed;
                margin: 30px;
                font-size: 35px;
            }

            .slider {
                width: 85%;
                margin: auto;
                overflow: hidden;
                border-radius: 20px;
                background: linear-gradient(90deg,
                    #7c3aed, #ec4899, #0ea5e9);
                color: white;
                padding: 55px 20px;
                text-align: center;
            }

            .slide {
                display: none;
            }

            .slide.active {
                display: block;
            }

            .slide h2 {
                font-size: 35px;
                margin-bottom: 15px;
            }

            .slide p {
                font-size: 18px;
            }

            .container {
                display: grid;
                grid-template-columns:
                    repeat(auto-fit, minmax(230px, 1fr));
                gap: 25px;
                padding: 35px;
            }

            .card {
                background: white;
                padding: 25px;
                border-radius: 18px;
                text-align: center;
                box-shadow: 0 5px 18px #9995;
                transition: 0.3s;
            }

            .card:hover {
                transform: translateY(-10px);
            }

            .card h2 {
                margin: 15px;
                color: #7c3aed;
            }

            .card p {
                color: #555;
            }

            .card button {
                margin-top: 20px;
                padding: 12px 25px;
                background: linear-gradient(90deg,
                    #ec4899, #7c3aed);
                color: white;
                border: none;
                border-radius: 25px;
                cursor: pointer;
            }
        </style>
    </head>

    <body>

    <h1>🎉 College Events & Celebrations 🎉</h1>

    <div class="slider">

        <div class="slide active">
            <h2>🎭 Annual College Fest</h2>
            <p>Celebrate Talent, Culture and Creativity!</p>
        </div>

        <div class="slide">
            <h2>💻 Technical Hackathon</h2>
            <p>Show Your Coding Skills and Innovation!</p>
        </div>

        <div class="slide">
            <h2>🏆 Sports Meet</h2>
            <p>Play Together and Win Together!</p>
        </div>

        <div class="slide">
            <h2>🎤 Guest Lectures</h2>
            <p>Learn From Industry Experts!</p>
        </div>

        <div class="slide">
            <h2>🎓 Freshers Day</h2>
            <p>Welcome New Beginnings!</p>
        </div>

    </div>
   
<div class="container">
<div class="card" onclick="location.href='/events?event=Annual%20Day'" style="cursor:pointer;">
        <h2>Annual Day</h2>
        <p>Cultural performances and celebrations.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/events?event=Technical%20Fest'" style="cursor:pointer;">     
   <h2>Technical Fest</h2>
        <p>Technical competitions and coding.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/events?event=Sports%20Day'" style="cursor:pointer;">
        <h2>Sports Day</h2>
        <p>Indoor and outdoor sports activities.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/events?event=Guest%20Lecture'" style="cursor:pointer;">
        <h2>Guest Lecture</h2>
        <p>Expert sessions and career guidance.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/events?event=Freshers%20Day'" style="cursor:pointer;">
        <h2>Freshers Day</h2>
        <p>Welcome celebration for new students.</p>
        <button type="button">Open For Register</button>
    </div>

<div class="card" onclick="location.href='/events?event=Farewell%20Party'" style="cursor:pointer;">
        <h2>Farewell Party</h2>
        <p>Memorable moments and celebrations.</p>
        <button type="button">Open For Register</button>
    </div>

</div>
    <script>
        let currentSlide = 0;
        let slides = document.querySelectorAll(".slide");

        function showSlide() {
            slides.forEach(slide =>
                slide.classList.remove("active")
            );

            slides[currentSlide].classList.add("active");

            currentSlide = (currentSlide + 1) % slides.length;
        }

        setInterval(showSlide, 3000);
    </script>

    </body>
    </html>
    """)
