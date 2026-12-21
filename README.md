# Smart Expense Tracker

A Python-based CLI application for recording, managing,
analyzing and visualizing personal expenses.

## Features

- Add, view, edit and delete expenses
- Persistent JSON storage
- Input validation
- Expense statistics
- Monthly and category-wise reports
- Expense search and filtering
- Monthly budget management
- CSV export
- Pandas-based analysis
- Matplotlib visualizations
- Pytest unit tests

## Technologies

- Python
- JSON
- Pandas
- Matplotlib
- CSV
- Pytest

## Installation

Clone the repository:

    git clone YOUR_REPOSITORY_URL

Move into the project:

    cd smart-expense-tracker

Create a virtual environment:

    python -m venv venv

Activate it on Windows:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

Run the application:

    python main.py

Run tests:

    pytest -v

## Project Structure

    smart-expense-tracker/
    ├── main.py
    ├── requirements.txt
    ├── README.md
    ├── data/
    ├── exports/
    ├── charts/
    └── tests/
        └── test_tracker.py
