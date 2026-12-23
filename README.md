# Expense Tracker

A simple Expense Tracker web application built using Flask and SQLite.

## Features
- Add new expenses
- View all expenses
- Edit existing expenses
- Delete expenses
- Calculate total expenses
- Store expense data using SQLite

## Technologies Used
- Python
- Flask
- SQLite
- HTML
- CSS
- Docker
- Git & GitHub

## Run Locally

1. Clone the repository:

   git clone https://github.com/kavya-17920/mini-project-.git

2. Navigate to the project folder:

   cd mini-project-

3. Install dependencies:

   pip install -r requirement.txt

4. Run the application:

   python app.py

5. Open in browser:

   http://localhost:5000

## Run Using Docker

Build the Docker image:

    docker build -t expense-tracker:v3 .

Run the container:

    docker run -d --name expense-tracker-container -p 5000:5000 expense-tracker:v3

Open:

    http://localhost:5000