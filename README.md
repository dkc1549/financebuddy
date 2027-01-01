# Finance Buddy

Finance Buddy is a personal finance management web application built with Django. It lets users track income and expenses, set monthly spending limits, monitor budgets and trends on a dashboard, receive spending alerts and in-app notifications, export financial data in CSV/Excel/PDF formats, and review audit and activity logs.

## Features

- **Authentication & profile**: email-based login, registration with password validation, profile editing (including profile picture and date of birth), and password change.
- **Income & expense management**: add, edit, and delete income and expense records with categories and descriptions.
- **Categories**: manage expense and income categories; categories in use cannot be deleted.
- **Monthly budgets**: one spending limit per user per month, with duplicate-month protection.
- **Dashboard**: current-month income, expenses, savings, budget usage/remaining, annual income/expense/budget trends, category breakdowns, and dedicated expense/income analysis pages.
- **Spending alerts**: automatically created/updated when an expense is saved and the current month's spending crosses 90% or 100% of the monthly limit; list filtering, detail, mark-as-read, bulk actions, and delete.
- **Notifications**: per-user in-app notifications with unread counts in the dashboard navbar and mark-as-read flow.
- **Reports**: on-demand CSV, Excel (`.xlsx`), and PDF exports for expenses, income, and expense categories with optional date range filters.
- **Audit & activity logs**: login/logout/profile updates are recorded as audit logs, and income/expense create/update/delete actions are recorded as activity logs.
- **Settings & integrations**: user currency, notification frequency, and default expense categories; integration provider list/placeholder connect page/disconnect action.
- **Public landing page**: marketing page with a contact form that validates input and stores messages.

## Tech Stack

- Python 3.12 (Django 5.2)
- Django REST Framework (installed for the `api` app scaffold)
- SQLite by default; MySQL supported through environment variables
- `openpyxl` and `reportlab` for Excel/PDF report exports
- Pillow for image uploads (profile pictures)
- Bootstrap 4 / SB Admin 2 dashboard theme, Chart.js, jQuery (vendored under `financeBuddy/static/dashboard`)
- Gulp/Sass toolchain for rebuilding dashboard assets (optional)

## Project Structure

```text
financeBuddy/                       # repository root
├── README.md
├── requirements.txt
├── .env.example
└── financeBuddy/                   # Django project root (manage.py lives here)
    ├── manage.py
    ├── financeBuddy/               # project configuration
    │   ├── settings.py
    │   ├── urls.py
    │   ├── asgi.py
    │   └── wsgi.py
    ├── apps/                       # all Django apps
    │   ├── core/                   # shared context processors
    │   ├── users/                  # auth, profile, password change
    │   ├── finance/                # income, expenses, categories, monthly limits
    │   ├── dashboard/              # overview and analysis views
    │   ├── alerts/                 # monthly-limit warnings and signals
    │   ├── notifications/          # in-app notifications
    │   ├── reports/                # CSV/Excel/PDF exports
    │   ├── logs/                   # activity log and finance signals
    │   ├── audit/                  # auth/profile audit log and signals
    │   ├── settings/               # user settings
    │   ├── integrations/           # integration list/disconnect (OAuth placeholder)
    │   ├── landing/                # public landing page and contact messages
    │   └── api/                    # DRF scaffold (no endpoints wired yet)
    ├── templates/                  # centralized project templates
    │   ├── dashboard/              # base layout, partials, index, analysis pages
    │   ├── frontend/               # public/auth base layout and partials
    │   ├── finance/                # income/expense/category/limit pages
    │   ├── users/                  # login, signup, profile, change password
    │   ├── alerts/, notifications/, reports/, settings/, integrations/, logs/, audit/
    │   └── landing/index.html
    ├── static/                     # source static files
    │   ├── css/, js/, images/
    │   └── dashboard/              # vendored SB Admin 2 assets + Gulp config
    └── media/                      # uploaded files (ignored by git)
```

> Django app configuration classes point to `apps.<app>` and imports use `apps.<app>...`. Templates are centralized under `financeBuddy/templates/` and resolved via `TEMPLATES[0]['DIRS']`.

## Prerequisites

- Python 3.10+ (tested on Python 3.12)
- A virtual environment (recommended)
- Optional: Node.js + npm if you want to rebuild dashboard assets with Gulp
- Optional: MySQL server and the `mysqlclient` Python package if using MySQL

## Setup

1. Clone the repository and create/activate a virtual environment from the repository root:

   ```bash
   python -m venv .myenv
   source .myenv/bin/activate        # Windows: .myenv\Scripts\activate
   ```

2. Install Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment variables (optional for local development). The project reads OS environment variables directly:

   ```bash
   cp .env.example .env
   # edit .env as needed, then export the variables:
   set -a; source .env; set +a
   ```

   On Windows/PowerShell, set variables individually, for example `$env:DJANGO_DEBUG="1"`.

4. Apply migrations and create an admin user:

   ```bash
   cd financeBuddy
   python manage.py migrate
   python manage.py createsuperuser
   ```

5. Start the development server:

   ```bash
   python manage.py runserver
   ```

   Open `http://127.0.0.1:8000/` for the landing page, or `http://127.0.0.1:8000/users/login/` to sign in. The Django admin is at `/admin/`.

## Environment Variables

| Variable | Default | Description |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | insecure dev key | Secret key; set a strong value in non-development environments. |
| `DJANGO_DEBUG` | `1` | `1`/`true`/`yes`/`on` enables debug mode; `0` disables it. |
| `DJANGO_ALLOWED_HOSTS` | `*` | Comma-separated allowed hostnames. |
| `DB_ENGINE` | `sqlite3` | `sqlite3` or `mysql`. |
| `DB_NAME` | `finance_db` | MySQL database name. |
| `DB_USER` | `root` | MySQL user. |
| `DB_PASSWORD` | `password` | MySQL password. |
| `DB_HOST` | `localhost` | MySQL host. |
| `DB_PORT` | `3306` | MySQL port. |

### Using MySQL

1. Install the driver (not included in `requirements.txt`):

   ```bash
   pip install mysqlclient
   ```

2. Create a database and user in MySQL, then export:

   ```bash
   export DB_ENGINE=mysql
   export DB_NAME=finance_db
   export DB_USER=finance_user
   export DB_PASSWORD=your_password
   export DB_HOST=localhost
   export DB_PORT=3306
   ```

3. Run `python manage.py migrate` from `financeBuddy/`.

## Application Flows

### 1. Landing page and contact form

- `GET /` renders `templates/landing/index.html` with the public frontend layout.
- The contact form posts JSON to `/submit-message/` with the Django CSRF token in the `X-CSRFToken` header.
- The view validates required fields and the email address, then stores a `landing.Message` record and returns JSON.
- Invalid JSON or missing/invalid fields return HTTP 400; GET requests return 405.

### 2. Authentication and profile

- **Signup** (`POST /users/register/`): validates username/email uniqueness and password strength, creates the Django `User`, and a `post_save` signal creates the matching `UserProfile`.
- **Login** (`POST /users/login/`): authenticates by email via `EmailAuthBackend` (falling back to Django's `ModelBackend` for username auth), establishes the session, and redirects to `next` only if it is a safe host, otherwise to `/dashboard/overview/`.
- **Profile** (`/users/profile/`): view/edit phone number, address, date of birth, and profile picture. The profile form posts to `/users/profile/update/`.
- **Change password** (`/users/profile/change-password/`): verifies the old password, validates the new password, updates the hash, and refreshes the session.
- **Logout** (`POST /users/logout/`): POST-only logout.

### 3. Dashboard and analytics

- `/dashboard/overview/` computes:
  - current-month income, expenses, and savings;
  - current-month budget usage (`expenses / monthly_limit * 100`), progress bar, remaining budget, and over-budget amount;
  - annual monthly income/expense trends and monthly budget limits for Chart.js;
  - current-month category breakdowns for expenses and income.
- `/dashboard/expense-analysis/` and `/dashboard/income-analysis/` show current-year totals grouped by category.
- If no monthly limit exists for the current month, budget usage is 0 and the UI shows a "no monthly budget set" message.

### 4. Income, expenses, categories, and limits

- Income/expense add and edit pages use free-text category input with a datalist of existing categories; new category names are created automatically via `get_or_create`.
- Amounts must be valid decimals greater than 0; descriptions are optional.
- All income/expense/limit records are scoped to `request.user`.
- Deletes are POST-only forms with confirmation prompts (GET delete requests return 405).
- Monthly limits are unique per user per month (validated before insert/update).
- Expense categories and income categories are global; deleting a category that is referenced by existing records is blocked with an error message.

### 5. Signals and automation

- `apps.users.signals`: creates a `UserProfile` whenever a `User` is created.
- `apps.alerts.signals`: on `Expense` save, totals the current month's expenses for that user and compares them to the user's current-month `MonthlyLimit`:
  - `>= limit` -> `OVER_LIMIT`
  - `>= 90% of limit` -> `NEAR_LIMIT`
  - otherwise (with expenses > 0) -> `BELOW_LIMIT`
  - creates/updates the day's `Warning` record and resets `read` to `False`.
- `apps.logs.signals`: records `ADD`/`UPDATE`/`DELETE` `ActivityLog` entries for `Income` and `Expense`.
- `apps.audit.signals`: records `Login`, `Logout`, and `Profile Update` entries in `AuditLog`.

### 6. Alerts and notifications

- `/alerts/` lists the user's alerts with status/read filters and pagination (15 per page).
- Alert detail marks the alert as read. Mark-as-read and delete actions are POST/JSON endpoints called by the alert list's JavaScript, and bulk actions are POST-only.
- `/notifications/list/` and `/notifications/<id>/` show notifications; marking read is POST-only and updates the `Notification.read` field.
- `apps.core.context_processors.notifications` supplies unread alert/notification counts and the 5 most recent items to the dashboard navbar.

### 7. Reports

- `/reports/` shows quick exports and saved report history.
- `/reports/generate/` accepts a report type (`expense`, `income`, `category`), format (`pdf`, `csv`, `excel`), and optional start/end dates, validates them, then redirects to the download endpoint with date filters in the query string.
- `/reports/download/<file_type>/<model_type>/` returns the generated file (requires login). Excel output uses the `.xlsx` MIME type; PDF paginates rows across pages.

### 8. Settings and integrations

- `/settings/user-settings/` auto-creates a `UserSetting` for the current user (`get_or_create`) and lets the user update currency, notification frequency (`Daily`, `Weekly`, `Monthly`), and default expense categories.
- `/integrations/list/` lists the user's integrations; disconnect is POST-only and scoped to the current user. `/integrations/connect/` is a placeholder for future OAuth providers.

## URL Map

| URL | View / Include | Notes |
| --- | --- | --- |
| `/` | `apps.landing.views.landing_page` | Public landing page |
| `/submit-message/` | `apps.landing.views.submit_message` | POST JSON contact form |
| `/users/register/` | `apps.users.views.register_user` | Signup |
| `/users/login/` | `apps.users.views.login_user` | Email login |
| `/users/logout/` | `apps.users.views.logout_user` | POST logout |
| `/users/profile/` | `apps.users.views.user_profile` | Profile page |
| `/users/profile/update/` | `apps.users.views.update_profile` | POST profile update |
| `/users/profile/change-password/` | `apps.users.views.change_password` | Change password |
| `/dashboard/overview/` | `apps.dashboard.views.overview` | Main dashboard |
| `/dashboard/expense-analysis/` | `apps.dashboard.views.expense_analysis` | Expense analysis |
| `/dashboard/income-analysis/` | `apps.dashboard.views.income_analysis` | Income analysis |
| `/finance/income/...`, `/finance/expenses/...` | `apps.finance.views` | Income/expense CRUD |
| `/finance/monthly-limits/...` | `apps.finance.views` | Monthly limit CRUD |
| `/finance/expense/categories/...`, `/finance/income/categories/...` | `apps.finance.views` | Category CRUD |
| `/alerts/...` | `apps.alerts.views` | Alert list/detail/actions |
| `/notifications/...` | `apps.notifications.views` | Notification list/detail/mark-read |
| `/reports/...` | `apps.reports.views` | Report list/generate/download |
| `/settings/user-settings/`, `/settings/update-settings/` | `apps.settings.views` | User settings |
| `/integrations/list/`, `/integrations/connect/`, `/integrations/disconnect/<id>/` | `apps.integrations.views` | Integrations |
| `/audit/`, `/audit/details/<log_id>/` | `apps.audit.views` | Audit logs |
| `/logs/`, `/logs/delete-log/<log_id>/` | `apps.logs.views` | Activity logs |
| `/admin/` | Django admin | Registered core models |

## Data Model Overview

- `finance.MonthlyLimit`: user, `month_year` (first day of month), `monthly_limit`; unique per `(user, month_year)`.
- `finance.IncomeCategory` / `finance.ExpenseCategory`: global category names with timestamps.
- `finance.Income`: user, amount, category, optional description, auto date.
- `finance.Expense`: user, amount, nullable category, optional description, auto date, `is_emergency`.
- `alerts.Warning`: user, `week_start`, status (`BELOW_LIMIT`, `NEAR_LIMIT`, `OVER_LIMIT`), message, `read`, timestamp; unique per `(user, week_start)`.
- `notifications.Notification`: user, type, message, status, `read`, timestamps.
- `reports.Report`: user, report type, generated timestamp, file path.
- `logs.ActivityLog`: user, action type, table/record reference, description, timestamp.
- `audit.AuditLog`: user, action type, details, timestamp.
- `settings.UserSetting`: user, currency, notification frequency, default categories (M2M).
- `integrations.Integration`: user, provider name, access token, connected timestamp.
- `landing.Message`: name, email, message, reply status, timestamp.
- `users.UserProfile`: one-to-one with `User`, phone, address, date of birth, profile picture.
- `dashboard.ExpenseAnalysis`: cached monthly category analysis model (reserved for future pre-aggregation).

## Frontend Assets

- Dashboard assets are vendored under `financeBuddy/static/dashboard/` and committed (Bootstrap, jQuery, Font Awesome, Chart.js, DataTables, SB Admin 2).
- To rebuild Sass/JS assets:

  ```bash
  cd financeBuddy/static/dashboard
  npm install
  npx gulp build        # or: npx gulp watch
  ```

- For production, set `DJANGO_DEBUG=0`, configure a real `DJANGO_SECRET_KEY`/`DJANGO_ALLOWED_HOSTS`, run `python manage.py collectstatic`, and serve `staticfiles/` and `media/` via your web server.

## Testing

From `financeBuddy/`:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

The test suite covers authentication/profile flows, finance CRUD and validation, alerts triggered by expenses, dashboard budget calculations, exports, notifications, activity/audit logs, landing contact validation, settings, and integrations.

## Known Limitations / Notes

- Expense and income categories are shared globally rather than scoped per user.
- Report downloads are generated on demand; `reports.Report` history records are not created automatically yet.
- Notifications are in-app only; no email/SMS delivery backend is configured.
- Alerts are evaluated when expenses are saved; there is no background scheduler for recurring alert creation.
- Integrations (Google Calendar, etc.) are a UI placeholder; OAuth token exchange is not implemented.
- `apps.api` contains only the DRF scaffold and is not connected to project URLs yet.
- Forgot-password/reset-email flow is not implemented.
- MySQL support requires installing `mysqlclient` separately.
- `financeBuddy/static/dashboard/vendor` is large vendored frontend code; rebuild/replace with a package pipeline if you want to slim the repository.
