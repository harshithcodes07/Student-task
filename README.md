# 📚 Student Task Manager

A simple full-stack web app to help students plan assignments, track deadlines and stay organised.

**Author:** Nitin YS

## Features

- Add tasks with subject, priority (High / Medium / Low) and due date
- Mark tasks as complete, or delete them
- Filter by All / Pending / Completed
- Live stats: total, pending, completed, overdue, plus a progress bar
- Tasks sorted by priority and nearest deadline
- Responsive design that works on phones

## Tech Stack

| Layer    | Technology                  |
|----------|-----------------------------|
| Backend  | Python, Flask (REST API)    |
| Database | SQLite                      |
| Frontend | HTML, CSS, vanilla JavaScript |
| Deploy   | Gunicorn + Render           |

## Project Structure

```
student-task-manager/
├── app.py              # Flask backend + database + API
├── templates/
│   └── index.html      # Frontend (HTML, CSS, JS)
├── requirements.txt    # Python dependencies
├── render.yaml         # Render deployment config
├── .gitignore
└── README.md
```

## Run Locally

```bash
git clone https://github.com/<your-username>/student-task-manager.git
cd student-task-manager

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Open http://localhost:5000

## API Endpoints

| Method | Endpoint                  | Description          |
|--------|---------------------------|----------------------|
| GET    | `/api/tasks?status=all`   | List tasks (`all`, `pending`, `completed`) |
| POST   | `/api/tasks`              | Create a task        |
| PATCH  | `/api/tasks/<id>/toggle`  | Toggle done / undone |
| DELETE | `/api/tasks/<id>`         | Delete a task        |
| GET    | `/api/stats`              | Dashboard statistics |
| GET    | `/health`                 | Health check         |

## Deploy on Render

1. Push this project to GitHub.
2. On [render.com](https://render.com), click **New → Web Service** and connect the repo.
3. Use these settings (or let `render.yaml` fill them in):
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
4. Click **Create Web Service**. Your live URL appears in a couple of minutes.

> Note: on Render's free plan the disk is temporary, so SQLite data resets when the service restarts. For permanent storage, move to Render PostgreSQL.

## Future Improvements

- User login and personal task lists
- Edit tasks
- Email or browser reminders
- PostgreSQL for persistent storage

---
Made with ❤️ by **Nitin YS**
