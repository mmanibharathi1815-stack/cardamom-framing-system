from django.conf import settings
from django.contrib.auth.decorators import login_not_required
from django.db import DatabaseError
from django.http import JsonResponse
from django.shortcuts import render

from .health import FAIL, OVERALL_LABELS, overall_status, run_checks

# Modules from the wireframe that are not built yet. Each gets its real route
# now so the sidebar works; the page lists the screens planned for it.
MODULES = {
    "workers": {
        "path": "workers/",
        "title": "Workers",
        "icon": "users",
        "description": "Worker directory with contact, work type, salary method and rate.",
        "screens": [
            ("Worker directory", "/workers/"),
            ("Add / edit worker", "/workers/new/"),
            ("Worker profile", "/workers/<id>/"),
        ],
    },
    "attendance": {
        "path": "attendance/",
        "title": "Attendance",
        "icon": "calendar",
        "description": "Daily attendance (present, absent, half day) with calculated earnings.",
        "screens": [
            ("Attendance register", "/attendance/"),
            ("Mark / edit attendance", "/attendance/new/"),
        ],
    },
    "salary": {
        "path": "salary/",
        "title": "Salary",
        "icon": "wallet",
        "description": "Generate salary per period, record partial or full payments and keep payment history.",
        "screens": [
            ("Salary overview", "/salary/"),
            ("Generate / review salary", "/salary/generate/"),
            ("Record salary payment", "/salary/<id>/pay/"),
            ("Salary payment history", "/salary/payments/"),
        ],
    },
    "production": {
        "path": "production/",
        "title": "Production",
        "icon": "sprout",
        "description": "Harvest batches by grade and season, with saleable dry weight and cost per kg.",
        "screens": [
            ("Production register", "/production/"),
            ("Add / edit harvest", "/production/new/"),
        ],
    },
    "stock": {
        "path": "stock/",
        "title": "Stock",
        "icon": "package",
        "description": "Stock by grade, calculated from posted harvests, sales and adjustments.",
        "screens": [
            ("Stock overview", "/stock/"),
            ("Stock movement ledger", "/stock/movements/"),
            ("Opening stock / adjustment", "/stock/adjustments/new/"),
        ],
    },
    "sales": {
        "path": "sales/",
        "title": "Sales",
        "icon": "cart",
        "description": "Multi-line sales by grade, printable receipts and a buyer directory.",
        "screens": [
            ("Sales register", "/sales/"),
            ("Add / edit sale", "/sales/new/"),
            ("Sale details / receipt", "/sales/<id>/"),
            ("Buyer directory", "/buyers/"),
            ("Add / edit buyer", "/buyers/new/"),
        ],
    },
    "expenses": {
        "path": "expenses/",
        "title": "Expenses",
        "icon": "receipt",
        "description": "Production and operating expenses with editable categories.",
        "screens": [
            ("Expense register", "/expenses/"),
            ("Add / edit expense", "/expenses/new/"),
            ("Expense categories", "/expenses/categories/"),
            ("Add / edit expense category", "/expenses/categories/new/"),
        ],
    },
    "profit_loss": {
        "path": "finance/profit-loss/",
        "title": "Profit & loss",
        "icon": "trending",
        "description": "Revenue, cost of production sold, operating expenses and net profit for any period.",
        "screens": [("Profit and loss statement", "/finance/profit-loss/")],
    },
    "reports": {
        "path": "reports/",
        "title": "Reports",
        "icon": "chart",
        "description": "Production, stock, sales, attendance, salary and expense reports with CSV export and print.",
        "screens": [
            ("Reports centre", "/reports/"),
            ("Production report", "/reports/production/"),
            ("Stock report", "/reports/stock/"),
            ("Sales report", "/reports/sales/"),
            ("Attendance report", "/reports/attendance/"),
            ("Salary report", "/reports/salary/"),
            ("Expenses report", "/reports/expenses/"),
        ],
    },
    "farm_settings": {
        "path": "settings/",
        "title": "Farm settings",
        "icon": "settings",
        "description": "Farm name, owner, address, currency, financial year, default season and timezone.",
        "screens": [("Farm settings", "/settings/")],
    },
}


def home(request):
    # Sample figures from the wireframe (December 2026). Replace with real
    # queries once the Production, Sales, Salary and Expenses modules exist.
    months = [("Oct", 380, 300), ("Nov", 420, 360), ("Dec", 500, 350)]
    peak = max(max(produced, sold) for _, produced, sold in months)
    chart = [
        {
            "label": label,
            "produced": produced,
            "sold": sold,
            "produced_pct": round(produced * 100 / peak),
            "sold_pct": round(sold * 100 / peak),
        }
        for label, produced, sold in months
    ]

    context = {
        "page_title": "Dashboard",
        "kpis": [
            {"label": "Harvested", "value": 500, "unit": "kg", "icon": "sprout", "note": "Saleable dry weight"},
            {"label": "Sold", "value": 350, "unit": "kg", "icon": "cart", "note": "2 sales posted"},
            {"label": "Closing stock", "value": 150, "unit": "kg", "icon": "package", "tone": "gold", "note": "As of period end"},
            {"label": "Sales income", "value": 200000, "money": True, "icon": "rupee", "note": "Posted sales"},
            {"label": "Cost of sales + expenses", "value": 80000, "money": True, "icon": "receipt", "tone": "gold", "note": "Allocated cost + operating"},
            {"label": "Net profit", "value": 120000, "money": True, "icon": "trending", "tone": "highlight", "note": "60% margin"},
            {"label": "Salary paid", "value": 30000, "money": True, "icon": "wallet", "note": "This period"},
            {"label": "Salary pending", "value": 10000, "money": True, "icon": "clock", "tone": "danger", "note": "2 workers"},
        ],
        "chart": chart,
        "profit_loss": [
            ("Sales revenue", 200000, ""),
            ("Less: cost of production sold", 56000, "sub"),
            ("Gross profit", 144000, "strong"),
            ("Less: other operating expenses", 24000, "sub"),
        ],
        "net_profit": 120000,
        "activity": [
            {"icon": "cart", "title": "Sale S002 posted", "meta": "25 Dec · Spice Traders · 200 kg"},
            {"icon": "cart", "title": "Sale S001 posted", "meta": "22 Dec · Hill Traders · 150 kg"},
            {"icon": "sprout", "title": "Harvest H002 recorded", "meta": "20 Dec · 8 mm · 300 kg"},
            {"icon": "wallet", "title": "Salary payment recorded", "meta": "20 Dec · Anu Joseph · UPI"},
        ],
        "quick_links": [
            {"label": "Add worker", "hint": "Workers", "icon": "user-plus", "url_name": "workers"},
            {"label": "Mark attendance", "hint": "Attendance", "icon": "calendar", "url_name": "attendance"},
            {"label": "Record harvest", "hint": "Production", "icon": "sprout", "url_name": "production"},
            {"label": "New sale", "hint": "Sales", "icon": "cart", "url_name": "sales"},
        ],
    }
    return render(request, "dashboard/home.html", context)


def module_placeholder(request, key):
    module = MODULES[key]
    return render(request, "dashboard/placeholder.html", {"module": module, "page_title": module["title"]})


def _viewer_is_owner(request):
    try:
        return request.user.is_authenticated and request.user.is_owner
    except DatabaseError:
        return False


@login_not_required
def health(request):
    """Public status page. Details (versions, hints) only in DEBUG or for owners."""
    checks = run_checks()
    overall = overall_status(checks)
    show_details = settings.DEBUG or _viewer_is_owner(request)
    status_code = 503 if overall == FAIL else 200

    if request.GET.get("format") == "json":
        payload = {"status": overall, "checks": [c.as_dict(details=show_details) for c in checks]}
        return JsonResponse(payload, status=status_code)

    context = {
        "page_title": "System health",
        "checks": checks,
        "overall": overall,
        "overall_label": OVERALL_LABELS[overall],
        "show_details": show_details,
    }
    return render(request, "dashboard/health.html", context, status=status_code)
