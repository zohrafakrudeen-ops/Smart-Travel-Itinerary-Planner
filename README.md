# Smart Travel Itinerary Planner (STIP)

## Overview

Smart Travel Itinerary Planner (STIP) is a Flask-based web application that helps users create customized travel itineraries across multiple Indian cities.

## Features

* User Authentication

  * Login
  * Create Account
  * Forgot Password with Security Questions

* Travel Planning

  * Select destination city
  * Browse attractions
  * Build day-wise itineraries
  * View attraction details

* PDF Export

  * Download itineraries as PDF

* Ratings System

  * Submit user ratings
  * Store rating statistics

* Dashboard Analytics

  * Ratings distribution charts
  * Destination popularity charts

## Technologies Used

* Python
* Flask
* Pandas
* ReportLab
* HTML
* CSS
* JavaScript
* Chart.js

## Project Structure

STIP/
│
├── app.py
├── requirements.txt
├── README.md
│
├── data/
│ ├── LOGIN.csv
│ ├── PREFERENCE.csv
│ ├── GRAPHH.csv
│ └── CITIES/
│
├── templates/
│ ├── index.html
│ ├── login.html
│ ├── dashboard.html
│ ├── itinerary.html
│ └── rating.html
│
└── static/
├── style.css
├── login.css
└── script.js

## Running the Project

pip install -r requirements.txt

python app.py


Open:

http://127.0.0.1:5000


Note: When running locally, HTML files should be placed in a `templates/` folder, CSS/JS files in a `static/` folder, and CSV files inside the `data/` directory as referenced by `app.py`.
