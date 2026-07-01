# Connectly

A full-stack Personal CRM platform built with HTML, CSS, JavaScript, Python, Flask, and PostgreSQL.

## Internship Submission Details

| Field | Details |
| --- | --- |
| Intern ID | CITS3447 |
| Full Name | Naveen Kumar R V |
| No. of Weeks | 4 |
| Project Name | Connectly - Personal CRM System |
| Project Scope | A Personal CRM helps users manage people, relationships, follow-ups, notes, reminders, birthdays, meetings, communication history, leads, and networking tasks. Connectly focuses on relationship management for students, freelancers, recruiters, clients, business contacts, Fiverr clients, friends, family, and professional networks. |

## Submission Includes

- Source Code: `app.py`, `server.py`, `api/`, `static/`, `templates/`, `scripts/`, `requirements.txt`, and `vercel.json`
- README File: `README.md`
- Documentation: setup instructions, Neon/PostgreSQL configuration, API endpoints, and Vercel deployment steps
- Screenshots / Output Images: project visual assets are included in the repository where applicable, including `static/img/personal-crm-hero.png` and `static/img/connectly-favicon.svg`
- Deployed website link: Add the Vercel URL after deployment

## Backend

For production hosting, this project uses **PostgreSQL** through the `DATABASE_URL` environment variable. Neon PostgreSQL is supported and is the recommended hosted database for deployment because it gives persistent user accounts, hosted backups, SSL connections, and production-ready data storage.

For local development, the app automatically falls back to SQLite when `DATABASE_URL` is not set. That keeps local setup easy while keeping the hosted version production-ready.

## Features

- Public landing page for Connectly
- Customer register/login pages
- Protected internal dashboard after login
- Neon PostgreSQL support with SQLite fallback
- User account storage with hashed passwords
- Contact dashboard with total contacts, follow-ups, important people, and relationship health score
- Smart card for people not contacted in 30 days
- Contact list with profile image, phone, email, company/college, role, relationship type, tags, status, and priority
- Add, edit, delete, search, filter, and sort contacts
- Contact details page with social links, birthday, notes, reminders, and timeline sections
- Expanded contact fields: first met at, common interests, preferred communication, important personal details, and how you met
- Follow-up / reminder page with today, upcoming, missed, and completed reminder sections
- Follow-up message template suggestions
- Notes page with browser-saved Markdown-style note editor
- Tasks page with due dates, priority, and status
- Calendar page with monthly, weekly, and daily view toggle
- Communication history page for calls, emails, meetings, WhatsApp notes, LinkedIn notes, and next actions
- Leads / Clients page with mini sales pipeline
- Analytics page with category and networking growth chart-style panels
- Settings page with theme toggle, notification setting, backup, CSV export, CSV import, privacy mode, and reset data
- Dark/light dashboard theme toggle
- Export contacts as CSV
- Import contacts from CSV
- Download JSON backup
- Responsive layout for desktop, tablet, and mobile
- Aesthetic Connectly favicon/logo
- Python REST API backend

## Project Structure

```text
.
|-- api
|   `-- index.py
|-- app.py
|-- requirements.txt
|-- scripts
|   `-- check_neon.py
|-- server.py
|-- vercel.json
|-- crm.db
|-- static
|   |-- css
|   |   `-- styles.css
|   |-- img
|   |   |-- connectly-favicon.svg
|   |   `-- personal-crm-hero.png
|   `-- js
|       `-- app.js
`-- templates
    |-- app_page.html
    |-- auth.html
    |-- index.html
    |-- partials
    |   `-- contact_form.html
    `-- workspace.html
```

`crm.db` is created automatically only for local development when `DATABASE_URL` is not set. It is ignored by Git and should not be used as the production database.

## Setup

1. Create a virtual environment:

```bash
python -m venv .venv
```

2. Activate it on Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the app locally:

```bash
.venv\Scripts\python.exe app.py
```

5. Open the website:

```text
http://127.0.0.1:5000
```

Login page:

```text
http://127.0.0.1:5000/login
```

Register page:

```text
http://127.0.0.1:5000/signup
```

Internal dashboard after login:

```text
http://127.0.0.1:5000/dashboard
```

Health check:

```text
http://127.0.0.1:5000/api/health
```

Important: use `.venv\Scripts\python.exe app.py` instead of `python app.py` if your system Python does not have the project dependencies installed.

## PostgreSQL / Neon Setup

For production, create a hosted PostgreSQL database with a provider such as Neon, Supabase, Railway, Render, or Vercel Marketplace integrations.

Recommended provider: **Neon**.

After creating the database, copy its pooled PostgreSQL connection string. It usually looks like this:

```text
postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require
```

Create a private `.env` file from `.env.example`:

```text
DATABASE_URL=postgresql://USER:PASSWORD@HOST/neondb?sslmode=require
SECRET_KEY=replace-with-a-long-random-secret
```

Verify Neon and create the tables:

```bash
.venv\Scripts\python.exe scripts\check_neon.py
```

The app creates these tables automatically on startup:

- `users`
- `contacts`

The Neon checker also applies missing contact columns, seeds starter contacts if the database is empty, and prints row counts.

## API Endpoints

The contact API requires a logged-in user session.

### Health check

```http
GET /api/health
```

### Get contacts

```http
GET /api/contacts
```

Optional query parameters:

```text
q=search text
relationship=Client
status=Important
sort=recent | name | priority | followup
```

### Get one contact

```http
GET /api/contacts/1
```

### Create contact

```http
POST /api/contacts
Content-Type: application/json

{
  "name": "Jane Cooper",
  "email": "jane@example.com",
  "phone": "+1 555 0100",
  "company": "Acme Inc.",
  "role": "Recruiter",
  "location": "Bengaluru",
  "birthday": "2000-01-01",
  "relationship": "Recruiters",
  "priority": "High",
  "status": "Important",
  "tags": "career, priority",
  "notes": "Send resume and portfolio.",
  "last_contacted": "2026-07-01",
  "next_follow_up": "2026-07-07",
  "social_linkedin": "https://linkedin.com/in/example",
  "social_instagram": "https://instagram.com/example",
  "social_github": "https://github.com/example",
  "first_met_at": "LinkedIn",
  "common_interests": "Hiring, portfolio projects",
  "preferred_communication": "Email",
  "important_details": "Prefers short project summaries.",
  "how_met": "Connected through a LinkedIn post."
}
```

### Update contact

```http
PUT /api/contacts/1
Content-Type: application/json

{
  "name": "Jane Cooper",
  "email": "jane@example.com",
  "relationship": "Recruiters",
  "priority": "High",
  "status": "Active"
}
```

### Delete contact

```http
DELETE /api/contacts/1
```

### Reset all contacts

```http
DELETE /api/contacts
```

This endpoint is used by the Settings page reset action and requires a logged-in session.

## Website Pages

- `GET /` - public landing page
- `GET /login` - login page
- `GET /signup` - register page
- `GET /workspace` - redirects to dashboard after login
- `GET /dashboard` - protected dashboard
- `GET /contacts` - contact list
- `GET /contacts/new` - add or edit contact form
- `GET /contacts/<id>` - contact details
- `GET /follow-ups` - follow-ups and reminder suggestions
- `GET /tasks` - tasks
- `GET /notes` - notes
- `GET /calendar` - calendar
- `GET /communication` - communication history
- `GET /leads` - leads / clients pipeline
- `GET /analytics` - analytics
- `GET /settings` - settings

## Deploying on Vercel

This project includes `vercel.json`, so Vercel can run the Flask app through the Python runtime.

1. Push this repository to GitHub.
2. Open [Vercel](https://vercel.com/).
3. Choose **Add New Project**.
4. Import the GitHub repository:

```text
NAVXXN0611/Personal-CRM-System-Connectly-
```

5. Keep the default project settings.
6. Add these environment variables in Vercel:

```text
SECRET_KEY=replace-with-a-long-random-secret
DATABASE_URL=your-neon-postgresql-connection-string
```

7. Deploy.

Important: Do not use SQLite for the Vercel production database. Use the hosted PostgreSQL `DATABASE_URL` so user accounts and contacts persist correctly.

After deployment, open:

```text
https://your-vercel-domain.vercel.app/api/health
```

It should show:

```json
{
  "database": "postgresql",
  "host": "your-neon-host",
  "ok": true
}
```
