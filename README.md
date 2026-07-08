Live Demo:- https://task-manager-5t2o.onrender.com/login

# Flask Task Manager

A production-ready task management web application built with Flask, SQLite, Bootstrap, HTML, CSS, and JavaScript.

## Features
- User registration and login
- Session-based authentication
- Create, view, update, delete, and toggle tasks
- Priority levels and due dates
- Search, filter, and sort tasks
- Dashboard statistics and pagination
- Flash messages and input validation
- REST-friendly JSON endpoints
- SQLite database with automatic table creation

## Project Structure
```text
task_manager/
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── Procfile
├── render.yaml
├── runtime.txt
├── README.md
├── schema.sql
├── .env.example
├── .gitignore
├── models/
├── routes/
├── templates/
└── static/
```

## Local Development

1. Create and activate a virtual environment.
2. Install dependencies.
3. Run the application.

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run locally
```bash
python app.py
```

Open http://127.0.0.1:5000/

## SQLite Setup
The app uses a local SQLite database file named task_manager.db. The database and tables are created automatically on first run.

## Environment Variables
Copy [.env.example](.env.example) to .env and update the values if needed.

Example:
```env
SECRET_KEY=replace-with-a-strong-secret
PER_PAGE=6
```

## Deployment on Render

1. Push the project to GitHub.
2. Create a new Web Service on Render.
3. Connect the GitHub repository.
4. Use the following settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
5. Deploy the service.

## Notes
- The app is configured to run with Gunicorn in production.
- SQLite is suitable for lightweight deployments and demos.
- For production-scale multi-instance deployments, consider PostgreSQL.
