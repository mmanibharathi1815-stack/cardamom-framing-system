# Smart Cardamom Farming & Financial Management System

A responsive web application for managing a cardamom farm: workers, attendance, salary, harvest production, stock, sales, expenses, and profit & loss.

B.Sc. Computer Science project. Version 1.0, December 2026.

---

## Contents

1. [Project status](#project-status)
2. [Tech stack](#tech-stack)
3. [Quick start](#quick-start)
4. [Install step by step (Windows)](#install-step-by-step-windows)
5. [How to run](#how-to-run)
6. [Default super admin login](#default-super-admin-login)
7. [Check the system before running](#check-the-system-before-running)
8. [Configuration](#configuration)
9. [User roles](#user-roles)
10. [Common tasks](#common-tasks)
11. [Troubleshooting](#troubleshooting)
12. [Project structure](#project-structure)
13. [Modules, screens and routes](#modules-screens-and-routes)
14. [Business rules](#business-rules)

---

## Project status

| Area | Status |
|---|---|
| Sign in / sign out | Working |
| Dashboard | Working layout. Figures are sample data from the design until the modules below are built. |
| Sidebar with all menus | Working, desktop and mobile (slide-in drawer) |
| Administrator accounts (list, search, add, edit, activate/deactivate) | Working, owner only |
| Change password | Working |
| System health page and `check_system` command | Working |
| One-command setup with seeding (`setup_system`) | Working |
| Workers, Attendance, Salary, Production, Stock, Sales, Expenses, Profit & loss, Reports, Farm settings | Routes and menu entries exist. Each page lists its planned screens. Not built yet. |

## Tech stack

- **Backend:** Python 3.10+, Django 5.1 or 6.x
- **Database:** MySQL 8 or MariaDB (XAMPP's MariaDB 10.4 works, see [MariaDB 10.4 note](#mariadb-104-note-xampp))
- **Frontend:** HTML, CSS, JavaScript. No CSS framework; icons are inline SVG, so the UI works offline.

---

## Quick start

For someone who already has Python, Git and XAMPP installed:

```powershell
git clone https://github.com/mmanibharathi1815-stack/cardamom-framing-system.git
cd cardamom-framing-system
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Start MySQL in the XAMPP Control Panel, then:
python manage.py setup_system
python manage.py runserver
```

Open http://127.0.0.1:8000 and sign in as **owner** / **Cardamom@123**.

---

## Install step by step (Windows)

### 1. Install Python

1. Download Python 3.12 or 3.13 (64-bit) from https://www.python.org/downloads/.
2. In the installer, tick **Add python.exe to PATH**.
3. Check it in a new terminal:

   ```powershell
   python --version
   ```

### 2. Install Git

Download from https://git-scm.com/download/win and install with the default options.

### 3. Install MySQL (using XAMPP)

XAMPP is the easiest way to get MySQL (MariaDB) on Windows.

1. Download XAMPP from https://www.apachefriends.org/download.html and install it (for example to `C:\xampp`).
2. Open the **XAMPP Control Panel**.
3. Click **Start** next to **MySQL**. It should turn green and show port **3306**.
4. Optional: also start **Apache** to use phpMyAdmin at http://localhost/phpmyadmin.

XAMPP's default MySQL login is user `root` with **no password**. This project uses those defaults, so nothing needs to change.

> **Using MySQL Community Server instead of XAMPP?** Install it from https://dev.mysql.com/downloads/installer/, note the root password you set, and pass it with the `DB_PASSWORD` variable (see [Configuration](#configuration)).

You do **not** need to create the database by hand. `setup_system` creates `db_cardamom` for you.

### 4. Get the code

```powershell
git clone https://github.com/mmanibharathi1815-stack/cardamom-framing-system.git
cd cardamom-framing-system
```

### 5. Create a virtual environment and install packages

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell says running scripts is disabled, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

(In Command Prompt use `venv\Scripts\activate.bat` instead.)

### 6. Run setup (creates the database, tables and super admin)

Make sure MySQL is running in XAMPP, then:

```powershell
python manage.py setup_system
```

This command is safe to run again. It:

1. Creates the MySQL database `db_cardamom` (utf8mb4) if it does not exist.
2. Applies all migrations (creates the tables).
3. Seeds the owner (super admin) account if no owner exists yet.
4. Runs the system check and prints the result.

Expected end of the output:

```
[3/4] Owner (super admin) account
  Owner account created.
    Username: owner
    Password: Cardamom@123
[4/4] System check
  [  OK   ] Python                  3.13.7
  [  OK   ] Django                  5.1.7
  [  OK   ] MySQL driver            mysqlclient 2.3.2
  [  OK   ] Database server         MariaDB 10.4.32 at 127.0.0.1:3306
  [  OK   ] Database                'db_cardamom' connected (utf8mb4)
  [WARNING] Server version support  MariaDB 10.4.32 is older than Django 5.1.7's minimum (MariaDB 10.5). Running in compatibility mode.
  [  OK   ] Migrations              All migrations applied
  [  OK   ] Owner account           1 active owner account
  [  OK   ] Static files            CSS and JavaScript found
Running with warnings
Setup complete. Start the app with: python manage.py runserver
```

The single warning is expected on XAMPP. See the [MariaDB 10.4 note](#mariadb-104-note-xampp).

### 7. Start the app

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000. You will be sent to the sign-in page.

---

## How to run

Do the [installation](#install-step-by-step-windows) once. After that, these are the only steps you need each time.

### Every time you start working

1. **Start MySQL.** Open the XAMPP Control Panel and click **Start** next to **MySQL**.
2. **Open a terminal in the project folder.** In VS Code or Kiro, use **Terminal → New Terminal**. Or in PowerShell:

   ```powershell
   cd D:\XammpV2\htdocs\cardamom-framing-system   # or wherever you cloned it
   ```

3. **Activate the virtual environment.** The prompt then starts with `(venv)`.

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

4. **Optional: check everything is ready.**

   ```powershell
   python manage.py check_system
   ```

5. **Start the server.**

   ```powershell
   python manage.py runserver
   ```

   Leave this terminal open. You should see:

   ```
   Starting development server at http://127.0.0.1:8000/
   Quit the server with CTRL-BREAK.
   ```

6. **Open the app** at http://127.0.0.1:8000 and sign in (default: `owner` / `Cardamom@123`).

### Stop the app

- Press **Ctrl + C** in the terminal that runs the server.
- Optionally click **Stop** next to MySQL in XAMPP.

### After pulling new code from GitHub

```powershell
git pull
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Useful pages once it is running

| Page | URL |
|---|---|
| Sign in | http://127.0.0.1:8000/login/ |
| Dashboard | http://127.0.0.1:8000/ |
| Administrator accounts (owner only) | http://127.0.0.1:8000/settings/users/ |
| Add administrator (owner only) | http://127.0.0.1:8000/settings/users/new/ |
| Change password | http://127.0.0.1:8000/settings/password/ |
| System health | http://127.0.0.1:8000/health/ |
| Django admin | http://127.0.0.1:8000/admin/ |

### Run variations

| Need | Command |
|---|---|
| Port 8000 is busy | `python manage.py runserver 8080`, then open http://127.0.0.1:8080 |
| Run without activating the venv | `.\venv\Scripts\python.exe manage.py runserver` |
| MySQL root has a password | `$env:DB_PASSWORD = "your-password"` before `runserver` (same terminal) |

### Open it on your phone (same Wi-Fi)

1. Find your PC's IP address with `ipconfig` (look for **IPv4 Address**, for example `192.168.1.20`).
2. In `config/settings.py`, set `ALLOWED_HOSTS = ['127.0.0.1', 'localhost', '192.168.1.20']` using your IP.
3. Start the server on all network interfaces:

   ```powershell
   python manage.py runserver 0.0.0.0:8000
   ```

4. On the phone, open `http://192.168.1.20:8000`. If Windows Firewall asks, allow Python on **Private networks**.

Don't commit your local IP in `ALLOWED_HOSTS`. Undo that change before you push.

---

## Default super admin login

| Field | Value |
|---|---|
| URL | http://127.0.0.1:8000/login/ |
| Username | `owner` |
| Password | `Cardamom@123` |
| Role | Owner (Django superuser) |

**Change this password after the first sign-in:** account menu (top right) → **Change password**, or **Settings → Change password** in the sidebar.

To seed a different username or password on a new install, pass them to setup:

```powershell
python manage.py setup_system --username farmowner --password "Your#Strong1Pass" --full-name "Farm Owner" --email owner@example.com
```

or set `OWNER_USERNAME`, `OWNER_PASSWORD`, `OWNER_FULL_NAME`, `OWNER_EMAIL` as environment variables before running it. Setup only creates the owner when no owner exists, so it never overwrites an existing account.

---

## Check the system before running

### Terminal check

```powershell
python manage.py check_system
```

It checks, in order:

| Check | What it verifies |
|---|---|
| Python | Version 3.10 or newer |
| Django | Installed version |
| MySQL driver | `mysqlclient` is installed |
| Database server | MySQL/MariaDB is reachable with the configured host, port, user and password |
| Database | `db_cardamom` exists and uses utf8mb4 |
| Server version support | Server version against Django's minimum (warning on XAMPP 10.4) |
| Migrations | No unapplied migrations |
| Owner account | At least one active owner (super admin) |
| Static files | `static/css/app.css` and `static/js/app.js` exist |

Each failed check prints a hint, for example `-> Run: python manage.py setup_system`. The command exits with code `1` if anything fails, so it can be used in scripts.

### Health page

- **Page:** http://127.0.0.1:8000/health/ (also in **Settings → System health**)
- **JSON:** http://127.0.0.1:8000/health/?format=json returns HTTP `200` when healthy and `503` when a check fails.

The page is reachable without signing in, so you can open it on a fresh install. Versions, hosts and hints are shown only when `DEBUG = True` or when the owner is signed in. Other visitors see only pass/fail.

---

## Configuration

Database settings live in `config/settings.py` and can be overridden with environment variables. The defaults match XAMPP.

| Variable | Default | Purpose |
|---|---|---|
| `DB_NAME` | `db_cardamom` | Database name |
| `DB_USER` | `root` | MySQL user |
| `DB_PASSWORD` | *(empty)* | MySQL password |
| `DB_HOST` | `127.0.0.1` | MySQL host |
| `DB_PORT` | `3306` | MySQL port |

Example (PowerShell, current terminal only):

```powershell
$env:DB_PASSWORD = "my-mysql-password"
python manage.py setup_system
python manage.py runserver
```

### MariaDB 10.4 note (XAMPP)

Django 5.1 needs MariaDB 10.5+ and Django 6.1 needs 10.11+, but XAMPP ships MariaDB 10.4. The project uses a small database backend wrapper (`config/mysql_backend/`) that:

- logs a warning instead of refusing to start, and
- turns off `INSERT ... RETURNING`, which MariaDB 10.4 does not support.

On MySQL 8 or a newer MariaDB it behaves exactly like Django's normal MySQL backend. Sign-in, account management and migrations have been tested on MariaDB 10.4.32 with both Django 5.1.7 and 6.1.4. Upgrading the database server later removes the warning; no code change is needed.

---

## User roles

| Role | Can do |
|---|---|
| **Owner** | Everything, including **Settings → Administrator accounts** (add, edit, deactivate users). |
| **Administrator** | Everything except account management. The menu item is hidden, and opening the URL returns *Access denied* (HTTP 403). |

Security behaviour:

- Every page requires sign-in, except `/login/` and `/health/`.
- A wrong username and a wrong password show the same message ("Invalid username or password."), so the form doesn't reveal which accounts exist. Inactive accounts get the same message.
- Passwords are hashed by Django and checked with its password validators (minimum length, common passwords, numeric-only, similarity to username).
- An owner cannot deactivate their own account or remove their own owner role.
- Sign out uses POST with a CSRF token.

---

## Common tasks

| Task | Command / place |
|---|---|
| First-time setup or repair | `python manage.py setup_system` |
| Check everything | `python manage.py check_system` |
| Start the app | `python manage.py runserver` |
| Use another port | `python manage.py runserver 8080` |
| Reset a forgotten password | `python manage.py changepassword owner` |
| Create an extra superuser from the terminal | `python manage.py createsuperuser` |
| Add an administrator in the app | Sign in as owner → **Settings → Administrator accounts → Add administrator** |
| Django admin site | http://127.0.0.1:8000/admin/ (superusers only) |
| Apply new migrations after `git pull` | `python manage.py migrate` |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `Cannot connect to MySQL ... (2003)` | MySQL is not running. Start it in the XAMPP Control Panel. Check that port 3306 is not used by another MySQL. |
| `Access denied for user 'root'@'localhost' (1045)` | Your MySQL root has a password. Set `$env:DB_PASSWORD = "..."` before running commands. |
| `Database 'db_cardamom' does not exist` | Run `python manage.py setup_system`. |
| `Migrations: N pending` | Run `python manage.py setup_system` (or `python manage.py migrate`). |
| `No active owner account` | Run `python manage.py setup_system`, or `python manage.py createsuperuser`. |
| `pip install mysqlclient` fails | Use 64-bit Python 3.10–3.13 (prebuilt wheels exist for these). Otherwise install "Microsoft C++ Build Tools" and retry. |
| `Activate.ps1 cannot be loaded` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. |
| Pages show without styling | Make sure `DEBUG = True` in `config/settings.py` for local runs, and that the `static/` folder exists. `check_system` reports missing files. |
| `Continuing in compatibility mode: MariaDB 10.5 or later is required` in the terminal | Expected on XAMPP. See the [MariaDB 10.4 note](#mariadb-104-note-xampp). |

---

## Project structure

```
cardamom-framing-system/
├── accounts/                  # Sign-in, users and roles
│   ├── models.py              # Custom User (full_name, role: owner / admin)
│   ├── forms.py               # Login, user create/edit, change password
│   ├── views.py               # Login, account list/create/edit, password change
│   ├── urls.py                # /login/, /logout/, /settings/users/, /settings/password/
│   └── templates/accounts/
├── dashboard/                 # Dashboard, module pages, health
│   ├── views.py               # Dashboard, module placeholders, /health/
│   ├── health.py              # Checks shared by /health/ and check_system
│   ├── context_processors.py  # Sidebar menu definition
│   ├── templatetags/farm_extras.py   # inr filter: 200000 -> ₹2,00,000
│   ├── management/commands/
│   │   ├── setup_system.py    # Create DB, migrate, seed owner, check
│   │   └── check_system.py    # Pre-run system check
│   └── templates/dashboard/
├── config/
│   ├── settings.py            # MySQL settings, auth, static files
│   ├── urls.py
│   └── mysql_backend/         # MariaDB 10.4 compatibility wrapper
├── templates/                 # base.html, sidebar, icons, 403 page
├── static/                    # css/app.css, js/app.js, img/favicon.svg
├── requirements.txt
└── manage.py
```

---

## Modules, screens and routes

| Module | Purpose |
|---|---|
| Login | Secure sign-in for the farm owner and administrators |
| Dashboard | Harvested, sold and closing stock (kg), sales income, expenses, net profit, salary paid/pending, recent activity |
| Workers | Worker directory, add/edit worker, worker profile |
| Attendance | Daily attendance (Present / Absent / Half day) with calculated earnings |
| Salary | Generate salary per period, record partial/full payments, payment history |
| Production | Harvest batches by grade, saleable dry weight, cost per kg |
| Stock | Stock by grade, movement ledger, opening stock and adjustments |
| Sales | Sales register, multi-line sales by grade, printable receipts, buyer directory |
| Expenses | Expense register and categories (Production / Operating cost types) |
| Profit & Loss | Revenue, cost of production sold, operating expenses, net profit |
| Reports | Production, stock, sales, attendance, salary and expense reports with CSV export / print |
| Settings | Farm settings, change password, administrator accounts, system health |

| # | Screen | Route | Status |
|---|---|---|---|
| 01 | Sign in | `/login/` | Built |
| 02 | Dashboard | `/` | Built (sample figures) |
| 03 | Worker directory | `/workers/` | Planned |
| 04 | Add / edit worker | `/workers/new/`, `/workers/<id>/edit/` | Planned |
| 05 | Worker profile | `/workers/<id>/` | Planned |
| 06 | Attendance register | `/attendance/` | Planned |
| 07 | Mark / edit attendance | `/attendance/new/` | Planned |
| 08 | Salary overview | `/salary/` | Planned |
| 09 | Generate / review salary | `/salary/generate/` | Planned |
| 10 | Record salary payment | `/salary/<id>/pay/` | Planned |
| 11 | Salary payment history | `/salary/payments/` | Planned |
| 12 | Production register | `/production/` | Planned |
| 13 | Add / edit harvest | `/production/new/` | Planned |
| 14 | Stock overview | `/stock/` | Planned |
| 15 | Stock movement ledger | `/stock/movements/` | Planned |
| 16 | Opening stock / adjustment | `/stock/adjustments/new/` | Planned |
| 17 | Sales register | `/sales/` | Planned |
| 18 | Add / edit sale | `/sales/new/` | Planned |
| 19 | Sale details / receipt | `/sales/<id>/` | Planned |
| 20 | Buyer directory | `/buyers/` | Planned |
| 21 | Add / edit buyer | `/buyers/new/` | Planned |
| 22 | Expense register | `/expenses/` | Planned |
| 23 | Add / edit expense | `/expenses/new/` | Planned |
| 24 | Expense categories | `/expenses/categories/` | Planned |
| 25 | Add / edit expense category | `/expenses/categories/new/` | Planned |
| 26 | Profit and loss statement | `/finance/profit-loss/` | Planned |
| 27 | Reports centre | `/reports/` | Planned |
| 28 | Production report | `/reports/production/` | Planned |
| 29 | Stock report | `/reports/stock/` | Planned |
| 30 | Sales report | `/reports/sales/` | Planned |
| 31 | Attendance report | `/reports/attendance/` | Planned |
| 32 | Salary report | `/reports/salary/` | Planned |
| 33 | Expenses report | `/reports/expenses/` | Planned |
| 34 | Farm settings | `/settings/` | Planned |
| 35 | Change password | `/settings/password/` | Built |
| 36 | Administrator accounts | `/settings/users/` | Built |
| 37 | Add / edit administrator | `/settings/users/new/`, `/settings/users/<id>/edit/` | Built |
| – | System health | `/health/` | Built |

---

## Business rules

- **Login:** Invalid credentials must not reveal whether an account exists.
- **Workers:** Validate contact number and non-negative salary rate. Keep historical salary rates.
- **Attendance:** One entry per worker per date. Daily workers earn approved workdays × daily rate (half day = 0.5). Monthly workers follow the monthly salary policy.
- **Salary:** No duplicate payroll for the same worker and period. Partial payments allowed. A payment cannot exceed the outstanding balance. Corrections keep an audit trail.
- **Production:** Record saleable dry cardamom weight by grade (e.g. 7–8 mm, 8 mm) and season. Posting a harvest increases stock.
- **Stock:** Closing stock is calculated from posted movements and cannot be edited directly. Negative stock is not allowed. Opening stock, loss and gain use separate movement types.
- **Sales:** Quantity must be positive and within available grade stock. The sale and its stock movement are posted atomically.
- **Expenses:** Each expense is either a Production cost (allocated to inventory) or an Operating cost (charged to the period). Payroll is linked, not re-entered as an expense. Duplicate category names are not allowed, and categories in use cannot be deleted.
- **Profit & Loss:** Net profit = Sales revenue − Cost of production sold − Operating expenses. Closing inventory value is shown separately and is not an expense.
- **Reports:** Daily, monthly, seasonal or custom periods, using posted records only. Export to CSV or print.
- **Security:** Use Django authentication and password validation. Never display stored passwords. Only the owner manages administrator accounts.

### Sample calculation (December 2026)

| Item | Value |
|---|---|
| Harvested | 500 kg |
| Sold | 350 kg |
| Closing stock | 150 kg |
| Sales revenue | ₹2,00,000 |
| Cost of production sold (350 kg × ₹160) | ₹56,000 |
| Gross profit | ₹1,44,000 |
| Other operating expenses | ₹24,000 |
| **Net profit** | **₹1,20,000** |

### Default farm settings

- Currency: INR
- Financial year start: April
- Default season: 2026–27
- Timezone: Asia/Kolkata

---

The wireframe PDF (`Cardamom_Farming_Complete_Wireframes.pdf`) is the design reference and is kept out of version control.
