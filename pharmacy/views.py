from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta,date
import json
# ensure these are imported (put near other imports)
from django.db.models.functions import TruncDay, TruncWeek, TruncMonth

from .forms import LoginForm, RegisterForm, SaleForm, StockAdjustmentForm
from .models import Sale, StockAdjustment, AuditLog, MedicineName
from django.utils.timezone import localtime

# ---------------- LOGIN / REGISTER ----------------
def login_register(request):
    if request.method == "POST":
        form_type = request.POST.get("form_type")

        if form_type == "login":
            form = LoginForm(request, data=request.POST)
            if form.is_valid():
                user = form.get_user()
                login(request, user)
                return redirect("pharmacy:base")
            else:
                messages.error(request, "Invalid username or password.")

        elif form_type == "register":
            form = RegisterForm(request.POST)
            if form.is_valid():
                user = form.save()
                login(request, user)
                return redirect("pharmacy:base")

    return render(request, "login_register.html", {"register_form": RegisterForm()})


def logout_view(request):
    logout(request)
    return redirect("pharmacy:login_register")


#-------------dashboard-------
@login_required
def dashboard(request):
    """
    Provide three aggregated datasets for Chart.js:
    - daily: last 30 days (labels yyyy-mm-dd)
    - weekly: last 12 weeks (labels YYYY-MM-DD (week start))
    - monthly: last 12 months (labels YYYY-MM)
    """
    now = timezone.now()
    today_date = now.date()

    # --- DAILY: last 30 days ---
    days_back = 30
    start_day = today_date - timedelta(days=days_back - 1)  # inclusive start
    # Perform aggregation grouped by day
    daily_qs = (
        Sale.objects
        .filter(created_at__date__gte=start_day)
        .annotate(day=TruncDay("created_at"))
        .values("day")
        .annotate(total=Sum("total"))
        .order_by("day")
    )
    # map day -> total
    daily_map = {row["day"].date(): float(row["total"] or 0) for row in daily_qs}

    daily_labels = []
    daily_data = []
    for i in range(days_back):
        d = start_day + timedelta(days=i)
        daily_labels.append(d.strftime("%Y-%m-%d"))
        daily_data.append(daily_map.get(d, 0.0))

    # --- WEEKLY: last 12 weeks (week start = Monday) ---
    weeks_count = 12
    # find current week start (Monday)
    current_week_start = today_date - timedelta(days=today_date.weekday())
    # earliest week start we want
    earliest_week_start = current_week_start - timedelta(weeks=weeks_count - 1)
    weekly_qs = (
        Sale.objects
        .filter(created_at__date__gte=earliest_week_start)
        .annotate(week=TruncWeek("created_at"))
        .values("week")
        .annotate(total=Sum("total"))
        .order_by("week")
    )
    weekly_map = {}
    for row in weekly_qs:
        wk = row["week"].date()  # TruncWeek returns a datetime; .date() gives week start
        weekly_map[wk] = float(row["total"] or 0)

    weekly_labels = []
    weekly_data = []
    for i in range(weeks_count):
        wk_start = earliest_week_start + timedelta(weeks=i)
        weekly_labels.append(wk_start.strftime("%Y-%m-%d"))  # label = week start
        weekly_data.append(weekly_map.get(wk_start, 0.0))

    # --- MONTHLY: last 12 months (label = YYYY-MM) ---
    months_count = 12
    # compute first day of current month
    first_of_current_month = today_date.replace(day=1)
    # earliest month first day
    # To go back N-1 months, build months by subtracting months smartly
    def month_shift(date_obj, shift):
        # shift can be negative; returns first day of shifted month
        year = date_obj.year + ((date_obj.month - 1 + shift) // 12)
        month = (date_obj.month - 1 + shift) % 12 + 1
        return date(year, month, 1)

    earliest_month_start = month_shift(first_of_current_month, -(months_count - 1))

    monthly_qs = (
        Sale.objects
        .filter(created_at__date__gte=earliest_month_start)
        .annotate(month=TruncMonth("created_at"))
        .values("month")
        .annotate(total=Sum("total"))
        .order_by("month")
    )
    monthly_map = {}
    for row in monthly_qs:
        m = row["month"].date().replace(day=1)
        monthly_map[m] = float(row["total"] or 0)

    monthly_labels = []
    monthly_data = []
    for i in range(months_count):
        m_start = month_shift(first_of_current_month, -(months_count - 1) + i)
        monthly_labels.append(m_start.strftime("%Y-%m"))
        monthly_data.append(monthly_map.get(m_start, 0.0))

    # JSON encode for safe injection into JS
    context = {
        "daily_labels_json": json.dumps(daily_labels),
        "daily_data_json": json.dumps(daily_data),
        "weekly_labels_json": json.dumps(weekly_labels),
        "weekly_data_json": json.dumps(weekly_data),
        "monthly_labels_json": json.dumps(monthly_labels),
        "monthly_data_json": json.dumps(monthly_data),
    }

    return render(request, "dashboard.html", context)



# ---------------- BASE / STOCK DASHBOARD ----------------
@login_required
def base(request):
    # Aggregate total stock per medicine
    stock_data = (
        StockAdjustment.objects
        .values("medicine_name__name")
        .annotate(total_stock=Sum("change"))
    )

    # Calculate low stock items safely
    low_stock_items = []
    for item in stock_data:
        total_sold = Sale.objects.filter(
            medicine_name__name=item["medicine_name__name"]
        ).aggregate(total_sold=Sum('quantity'))['total_sold'] or 0  # None → 0

        current_stock = item.get("total_stock", 0) - total_sold
        if current_stock <= 5:
            low_stock_items.append(item)

    # Render template
    return render(
        request,
        "base.html",
        {
            "low_stock_items": low_stock_items,
            "show_hero": True,
        },
    )


# ---------------- SALES PAGE (both forms) ----------------
@login_required
def sales_new(request):
    sale_form = SaleForm()
    stock_form = StockAdjustmentForm()

    if request.method == "POST":
        # Handle new sale
        if "add_sale" in request.POST:
            sale_form = SaleForm(request.POST)
            if sale_form.is_valid():
                sale = sale_form.save(commit=False)
                sale.cashier = request.user
                sale.save()
                messages.success(request, "✅ Sale recorded and stock updated successfully.")
                return redirect("pharmacy:sales_new")

        # Handle stock adjustment
        elif "add_stock" in request.POST:
            stock_form = StockAdjustmentForm(request.POST)
            if stock_form.is_valid():
                new_name = stock_form.cleaned_data.get("new_medicine_name")

                # If new medicine entered, create and assign it
                if new_name:
                    medicine, created = MedicineName.objects.get_or_create(name=new_name)
                    stock_form.instance.medicine_name = medicine
                adjustment = stock_form.save(commit=False)
                adjustment.admin = request.user
                adjustment.save()
                messages.success(request, "✅ Stock adjusted successfully.")
                return redirect("pharmacy:sales_new")

    return render(
        request,
        "sales_create.html",
        {"sale_form": sale_form, "stock_form": stock_form},
    )


@login_required
def sales_list(request):
    sales = Sale.objects.all().order_by("-created_at")
    #today = timezone.now().date()
    today = localtime(timezone.now()).date()
    total_profit_today = (
        Sale.objects.filter(created_at__date=today)
        .aggregate(total_profit=Sum("profit"))
        .get("total_profit") or 0
    )
    # ✅ Add this line (get stock data safely)
    stock_items = (
        StockAdjustment.objects
        .values("medicine_name__name")
        .annotate(stock=Sum("change"))
        .order_by("medicine_name__name")
    )
     # ✅ Add this line
    stocks = StockAdjustment.objects.select_related("medicine_name").order_by("-created_at")
    return render(
        request,
        "sales_list.html",
        {"sales": sales,"stock_items": stock_items, "total_profit_today": total_profit_today},
    )
