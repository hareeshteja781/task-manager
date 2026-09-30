# Task Manager

Live Demo: https://task-manager-5t2o.onrender.com/login

A task management web application built with Flask and SQLite with authentication, task tracking, filtering, sorting, and dashboard functionality.

## Features
- User registration and login
- Session-based authentication
- Create, view, update, delete, and toggle tasks
- Priority levels and due dates
- Search, filter, and sort
- Dashboard statistics and pagination
- Input validation and flash messages
- JSON endpoints

## Tech Stack
- Backend: Python, Flask, Gunicorn
- Frontend: HTML, CSS, JavaScript, Bootstrap
- Database: SQLite

## Project Structure
```text
app.py
config.py
database.py
models/
routes/
templates/
static/
requirements.txt
schema.sql
```

## Local Development
```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000/

## Environment
Create a `.env` file for application settings such as the secret key and pagination configuration.

## Deployment
The application is configured to run with Gunicorn and is deployed as a web service on Render.