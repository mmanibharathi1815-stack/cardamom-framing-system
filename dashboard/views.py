from django.shortcuts import render


def home(request):
    system_name = "Smart Cardamom Farming & Financial Management System"
    farm_name = "Green Valley Cardamom Farm"

    worker_count = 12
    harvested_quantity = 500  # kg
    rate = 400  # INR per kg

    estimated_sales = harvested_quantity * rate

    future_modules = [
        "Workers",
        "Attendance",
        "Salary",
        "Production",
        "Stock",
        "Sales",
        "Expenses",
        "Reports",
    ]

    context = {
        "system_name": system_name,
        "farm_name": farm_name,
        "worker_count": worker_count,
        "harvested_quantity": harvested_quantity,
        "rate": rate,
        "estimated_sales": estimated_sales,
        "future_modules": future_modules,
    }
    return render(request, "dashboard/home.html", context)
