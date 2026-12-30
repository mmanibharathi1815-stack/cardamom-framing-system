from django.db import DatabaseError
from django.urls import reverse

# Sidebar menu, in the order shown in the wireframe.
# "exact" items are active only on their own URL; others also match sub-pages.
MENU = [
    {"label": "Dashboard", "icon": "dashboard", "url_name": "home", "exact": True},
    {"label": "Workers", "icon": "users", "url_name": "workers"},
    {"label": "Attendance", "icon": "calendar", "url_name": "attendance"},
    {"label": "Salary", "icon": "wallet", "url_name": "salary"},
    {"label": "Production", "icon": "sprout", "url_name": "production"},
    {"label": "Stock", "icon": "package", "url_name": "stock"},
    {"label": "Sales", "icon": "cart", "url_name": "sales"},
    {"label": "Expenses", "icon": "receipt", "url_name": "expenses"},
    {"label": "Profit & loss", "icon": "trending", "url_name": "profit_loss"},
    {"label": "Reports", "icon": "chart", "url_name": "reports"},
    {
        "label": "Settings",
        "icon": "settings",
        "children": [
            {"label": "Farm settings", "url_name": "farm_settings", "exact": True},
            {"label": "Change password", "url_name": "password_change"},
            {"label": "Administrator accounts", "url_name": "user_list", "owner_only": True},
            {"label": "System health", "url_name": "health"},
        ],
    },
]


def _build(item, path, user):
    if item.get("owner_only") and not user.is_owner:
        return None
    entry = {"label": item["label"], "icon": item.get("icon", "")}
    if "children" in item:
        entry["children"] = [c for c in (_build(c, path, user) for c in item["children"]) if c]
        entry["active"] = any(c["active"] for c in entry["children"])
        return entry
    url = reverse(item["url_name"])
    entry["url"] = url
    entry["active"] = path == url if item.get("exact") else path.startswith(url)
    return entry


def navigation(request):
    try:
        user = request.user
        if not user.is_authenticated:
            return {}
    except (AttributeError, DatabaseError):
        # No auth middleware, or the database is down (e.g. on the health page).
        return {}
    return {"nav_menu": [m for m in (_build(item, request.path, user) for item in MENU) if m]}
