# Smart Cardamom Farming & Financial Management System

A desktop-first, responsive web application for managing a cardamom farm: workers, attendance, salary, harvest production, stock, sales, expenses, and profit & loss.

B.Sc. Computer Science project. Version 1.0, December 2026.

## Tech Stack

- **Backend:** Python, Django
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript


## Modules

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
| Settings | Farm settings, change password, administrator accounts |

## Screens and Routes

| # | Screen | Route |
|---|---|---|
| 01 | Sign in | `/login/` |
| 02 | Dashboard | `/` |
| 03 | Worker directory | `/workers/` |
| 04 | Add / edit worker | `/workers/new/`, `/workers/<id>/edit/` |
| 05 | Worker profile | `/workers/<id>/` |
| 06 | Attendance register | `/attendance/` |
| 07 | Mark / edit attendance | `/attendance/new/` |
| 08 | Salary overview | `/salary/` |
| 09 | Generate / review salary | `/salary/generate/` |
| 10 | Record salary payment | `/salary/<id>/pay/` |
| 11 | Salary payment history | `/salary/payments/` |
| 12 | Production register | `/production/` |
| 13 | Add / edit harvest | `/production/new/` |
| 14 | Stock overview | `/stock/` |
| 15 | Stock movement ledger | `/stock/movements/` |
| 16 | Opening stock / adjustment | `/stock/adjustments/new/` |
| 17 | Sales register | `/sales/` |
| 18 | Add / edit sale | `/sales/new/` |
| 19 | Sale details / receipt | `/sales/<id>/` |
| 20 | Buyer directory | `/buyers/` |
| 21 | Add / edit buyer | `/buyers/new/` |
| 22 | Expense register | `/expenses/` |
| 23 | Add / edit expense | `/expenses/new/` |
| 24 | Expense categories | `/expenses/categories/` |
| 25 | Add / edit expense category | `/expenses/categories/new/` |
| 26 | Profit and loss statement | `/finance/profit-loss/` |
| 27 | Reports centre | `/reports/` |
| 28 | Production report | `/reports/production/` |
| 29 | Stock report | `/reports/stock/` |
| 30 | Sales report | `/reports/sales/` |
| 31 | Attendance report | `/reports/attendance/` |
| 32 | Salary report | `/reports/salary/` |
| 33 | Expenses report | `/reports/expenses/` |
| 34 | Farm settings | `/settings/` |
| 35 | Change password | `/settings/password/` |
| 36 | Administrator accounts | `/settings/users/` |
| 37 | Add / edit administrator | `/settings/users/new/` |

## Key Business Rules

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

## Sample Calculation (December 2026)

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

## Default Farm Settings

- Currency: INR
- Financial year start: April
- Default season: 2026–27
- Timezone: Asia/Kolkata

## Getting Started

```bash
git clone <repository-url>
cd cardamom-framing-system
python -m venv venv
venv\Scripts\activate        # Windows
pip install django mysqlclient
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Create a MySQL database and set its credentials in the Django `settings.py` before running migrations.

## Note

The wireframe PDF (`Cardamom_Farming_Complete_Wireframes.pdf`) is the design reference and is kept out of version control.
