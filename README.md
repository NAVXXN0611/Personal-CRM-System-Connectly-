# Connectly - Personal CRM System

A responsive full-stack Personal CRM for tracking contacts, relationships, notes, reminders, birthdays, meetings, leads, tasks, and communication history. The project includes an elegant public landing page, login/signup pages, and a protected internal Connectly workspace. The frontend is built with HTML, CSS, and JavaScript. The backend is a Flask API that uses PostgreSQL in production and SQLite for local development.

## Features

- Contact dashboard with searchable and filterable directory
- Polished landing page with hero image, feature sections, workflow, roadmap, and CRM positioning
- Separate login and signup pages
- Protected internal workspace, redirected from `/workspace` to `/dashboard`
- Dashboard, Contacts, Add Contact, Contact Details, Follow-Ups, Tasks, Notes, Calendar, Communication History, Leads / Clients, Analytics, and Settings pages
- Expanded contact profile fields: image URL, phone, email, company/college, role, location, birthday, relationship category, priority, tags, notes, social links, next follow-up, first met at, common interests, preferred communication, important personal details, and how you met
- Relationship health score, people to reconnect with, mini calendar, recent activity, reminder cards, lead pipeline, dashboard charts, and CSV/import/export settings placeholders
- Footer contact links and social platform links for Instagram, Google, LinkedIn, and GitHub
- Add, edit, and delete contacts
- Relationship type, company, notes, tags, and last-contacted tracking
- Summary metrics for total contacts, active clients, priority contacts, and recent touchpoints
- Responsive layout for desktop, tablet, and mobile
- PostgreSQL-ready backend with local SQLite fallback
- Vercel deployment configuration included

## Tech Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python, Flask
- Database: PostgreSQL via `DATABASE_URL`, SQLite locally by default
- Deployment: Vercel

## Project Structure

```text
.
|-- api/
|   `-- index.py
|-- static/
|   |-- css/
|   |   `-- styles.css
|   |-- img/
|   |   `-- personal-crm-hero.png
|   `-- js/
|       `-- app.js
|-- templates/
|   |-- auth.html
|   |-- app_page.html
|   |-- index.html
|   |-- partials/
|   |   `-- contact_form.html
|   `-- workspace.html
|-- app.py
|-- server.py
|-- scripts/
|   `-- check_neon.py
|-- .env.example
|-- requirements.txt
|-- vercel.json
`-- README.md
```

## Local Setup

1. Create and activate a virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Run the app.

```bash
python app.py
```

4. Open the local URL shown by Flask, usually `http://127.0.0.1:5000`.

The app creates `crm.db` automatically for local development and seeds a few starter contacts.

## PostgreSQL Setup

Set `DATABASE_URL` before running the app or deploying it. For local development, the app also reads a private `.env` file automatically.

```bash
set DATABASE_URL=postgresql://USER:PASSWORD@HOST:PORT/DATABASE
python app.py
```

On Vercel, add `DATABASE_URL` in Project Settings under Environment Variables. You can use Vercel Postgres, Neon, Supabase, Railway, or any hosted PostgreSQL provider.

## Neon Database Setup

1. Create a Neon project at `https://neon.tech`.
2. Open the Neon dashboard and copy the pooled PostgreSQL connection string.
3. Copy `.env.example` to `.env`.
4. Paste the Neon URL into `.env`.

```text
DATABASE_URL=postgresql://USER:PASSWORD@HOST/neondb?sslmode=require
SECRET_KEY=replace-with-a-long-random-secret
```

5. Verify the connection and create the database tables.

```bash
.venv\Scripts\python.exe scripts\check_neon.py
```

The script initializes the `contacts` and `users` tables, applies missing contact columns, seeds starter contacts if the database is empty, and prints row counts.

6. Run the app with Neon.

```bash
python app.py
```

7. Open `http://127.0.0.1:5000/api/health`. It should report `database: postgresql` and your Neon host.

For Vercel deployment, add these environment variables in Vercel Project Settings:

- `DATABASE_URL` - your Neon pooled connection string
- `SECRET_KEY` - a long random production secret

## Deploying To Vercel

1. Push this project to GitHub.
2. Import the repository in Vercel.
3. Add the `DATABASE_URL` environment variable.
4. Deploy.

The included `vercel.json` routes all app traffic through the Flask serverless function at `api/index.py` and serves static assets from `static/`.

## GitHub Workflow

```bash
git init
git add .
git commit -m "Initial personal CRM system"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

## API Endpoints

- `GET /api/health` - check backend and database mode
- `GET /workspace` - redirects to the private dashboard after login
- `GET /dashboard` - dashboard
- `GET /contacts` - contact list
- `GET /contacts/new` - add contact
- `GET /contacts/<id>` - contact details
- `GET /follow-ups` - reminders and follow-up suggestions
- `GET /tasks` - tasks
- `GET /notes` - notes
- `GET /calendar` - calendar
- `GET /communication` - communication history
- `GET /leads` - leads and clients pipeline
- `GET /analytics` - analytics
- `GET /settings` - settings
- `GET /login` - login page
- `GET /signup` - signup page
- `GET /api/contacts` - list contacts, requires login
- `POST /api/contacts` - create a contact, requires login
- `PUT /api/contacts/<id>` - update a contact, requires login
- `DELETE /api/contacts/<id>` - delete a contact, requires login
